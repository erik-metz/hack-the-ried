"""SessionNet records: public agenda data only, every link stays on the portal."""

from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import httpx
import pytest
import runner
import sessionnet as sn
from db_support import DatabaseCase

FIXTURES = Path(__file__).parent / "fixtures/sessionnet"
SOURCE = {s["id"]: s for s in runner.sources()}["kreis-bergstrasse-council-information"]
PORTAL = "https://sessionnet.owl-it.de/kreis-bergstrasse/bi/"
NOW = datetime(2026, 12, 21, 12, tzinfo=UTC)


def text(name):
    return (FIXTURES / name).read_text()


def links(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key in {"url", "portal_url"} and item:
                yield item
            yield from links(item)
    elif isinstance(value, list):
        for item in value:
            yield from links(item)


def test_manifest_registers_council_information():
    assert SOURCE["enabled"] and SOURCE["adapter"] in runner.ADAPTERS
    assert SOURCE["dataset"].startswith("civic/")


def test_committees_skip_parliamentary_groups_and_flag_closed_bodies():
    committees = sn.bodies(text("gr0040.html"), SOURCE)
    names = {c["name"]: c for c in committees}
    assert names["Kreistag"]["next_session"] == "2027-04-26"
    assert names["Kreistag"]["last_session"] == "2026-12-14"
    assert not names["Kreisausschuss"]["public"]
    assert not any("Fraktion" in name for name in names)


def test_council_members_carry_only_public_role_data():
    seats = sn.members(text("kp0040-kreistag.html"))
    assert len(seats) == 78
    assert all(set(seat) == {"name", "party", "group", "function"} for seat in seats)
    assert {"name": "Moritz Bischof", "party": "CDU", "group": "CDU-Fraktion", "function": "Fraktionsvorsitzender"} in seats


def test_agenda_keeps_public_items_decisions_proposals_and_documents():
    detail = sn.agenda(text("si0057-5871.html"), SOURCE)
    assert [d["kind"] for d in detail["documents"]] == ["Einladung", "Öffentliche Bekanntmachung"]
    items = {item["number"]: item for item in detail["agenda"]}
    assert items["2"]["decision"] == "einstimmig ungeändert beschlossen"
    assert items["2"]["proposal"]["number"] == "20-0303"
    assert items["2"]["documents"][0] == {
        "title": "Vorlage", "kind": "Vorlage", "url": PORTAL + "getfile.asp?id=138899&type=do",
    }
    assert items["8.1"]["vote"] == "Ja: 0, Nein: 0, Enthaltung: 3"
    assert all(not item["number"].startswith("N") for item in detail["agenda"])


def test_current_proposals_and_county_law():
    proposals = sn.current_proposals(text("vo0042.html"), SOURCE)
    assert len(proposals) == 12 and proposals[0]["id"] == "28030"
    law = sn.county_law(text("info.html"), SOURCE)
    assert [doc["title"].split(" - ")[0] for doc in law][:2] == ["Hauptsatzung", "Entschädigungssatzung"]


def test_mentions_find_the_four_municipalities_and_districts():
    assert sn.mentions("Sanierung der Lampertheimer Schule und Bürstadt-Riedrode") == ["Bürstadt", "Lampertheim"]
    assert sn.mentions("Kreisstraße bei Nordheim") == ["Biblis"]
    assert sn.mentions("Heppenheim, Bensheim") == []


def test_unexpected_pages_and_external_links_are_rejected():
    with pytest.raises(ValueError):
        sn.bodies(text("info.html"), SOURCE)
    with pytest.raises(ValueError):
        sn.agenda(text("gr0040.html"), SOURCE)
    with pytest.raises(ValueError):
        sn.site_url(SOURCE, "https://example.org/getfile.asp?id=1&type=do")


class CouncilInformationDatabaseTests(DatabaseCase):
    async def test_import_publishes_one_dataset_with_agendas_of_held_sessions(self):
        source = dict(SOURCE, request_spacing_seconds=0, months_back=0, months_ahead=0)
        requested = []

        def handler(request):
            path, params = request.url.path.rsplit("/", 1)[-1], request.url.params
            requested.append(path)
            if path == "si0040.asp":
                return httpx.Response(200, text=text("si0040-2026-12.html"))
            if path == "si0057.asp":
                return httpx.Response(200, text=text("si0057-5871.html"))
            if path == "kp0040.asp":
                assert params["__kgrnr"] == "2"
                return httpx.Response(200, text=text("kp0040-kreistag.html"))
            name = {"gr0040.asp": "gr0040.html", "info.asp": "info.html", "vo0042.asp": "vo0042.html"}[path]
            return httpx.Response(200, text=text(name))

        with patch("sessionnet.datetime") as clock:
            clock.now.return_value = NOW
            clock.side_effect = datetime
            async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
                await sn.import_council_information(self.conn, client, source)
        data = await self.scalar("SELECT data FROM collected_datasets WHERE dataset=%s", (source["dataset"],))
        assert data["council"]["seats"] == 78
        held = [s for s in data["sessions"] if s["agenda"]]
        assert held and all(s["status"] == "held" and s["public"] for s in held)
        assert not any(s["agenda"] for s in data["sessions"] if not s["public"])
        assert all(url.startswith(PORTAL) for url in links(data))
        assert "pe0051.asp" not in requested
