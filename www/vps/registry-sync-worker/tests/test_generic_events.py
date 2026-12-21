"""Manifest-driven calendars: explicit venues only, archived and replayable."""

import json
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import generic_events as g
import httpx
import pytest
import runner
from db_support import DatabaseCase

FIXTURES = Path(__file__).parent / "fixtures/events/generic"
NOW = datetime(2026, 11, 30, 12, tzinfo=UTC)
SOURCES = {s["id"]: s for s in runner.sources()}
REGION = {"Lampertheim", "Bürstadt", "Biblis", "Groß-Rohrheim"}


def text(name):
    return (FIXTURES / name).read_text()


def assert_publishable(events):
    assert events
    assert all(e["municipality"] in REGION for e in events)
    assert all(e["venue_name"] for e in events)
    assert len({e["id"] for e in events}) == len(events)
    assert all(datetime.fromisoformat(e["start_time"]).tzinfo for e in events)


def test_manifest_registers_every_new_calendar_adapter():
    for source_id in (
        "pbc-buerstadt-calendar",
        "ekhn-dekanat-bergstrasse-termine",
        "riedbogen-gottesdienste",
        "pfarrei-suedliches-ried-gottesdienste",
        "pfarrei-suedliches-ried-termine",
        "drk-blutspende-termine",
        "biblis-council-meetings",
        "lampertheim-council-meetings",
        "gross-rohrheim-council-meetings",
        "kreis-bergstrasse-council-meetings",
        "heimatverein-nordheim-events",
        "filminsel-biblis-events",
        "bv-lampertheim-events",
        "sf-buerstadt-events",
    ):
        source = SOURCES[source_id]
        assert source["enabled"] and source["adapter"] in runner.ADAPTERS


def test_ical_feed_keeps_local_and_reviewed_venues_only():
    source = SOURCES["pbc-buerstadt-calendar"]
    events = g.ical_feed_events((FIXTURES / "pbc-google.ics").read_bytes(), source, NOW)
    assert_publishable(events)
    assert {e["municipality"] for e in events} == {"Bürstadt"}
    assert all(e["event_url"] == "https://pbcbuerstadt.de/" for e in events)


def test_ical_feed_defers_unbounded_series_without_dropping_the_feed():
    body = (
        b"BEGIN:VCALENDAR\r\nVERSION:2.0\r\n"
        b"BEGIN:VEVENT\r\nUID:a\r\nDTSTART:20261205T100000\r\nDTEND:20261205T120000\r\n"
        b"SUMMARY:Training\r\nLOCATION:PBC Halle\r\nRRULE:FREQ=WEEKLY\r\nEND:VEVENT\r\n"
        b"BEGIN:VEVENT\r\nUID:b\r\nDTSTART:20261206T100000\r\nDTEND:20261206T120000\r\n"
        b"SUMMARY:Vereinsmeisterschaft\r\nLOCATION:PBC Halle\r\nEND:VEVENT\r\n"
        b"BEGIN:VEVENT\r\nUID:c\r\nDTSTART:20261207T100000\r\nDTEND:20261207T120000\r\n"
        b"SUMMARY:Turnier\r\nLOCATION:63263 Neu-Isenburg\r\nEND:VEVENT\r\n"
        b"END:VCALENDAR\r\n"
    )
    events = g.ical_feed_events(body, SOURCES["pbc-buerstadt-calendar"], NOW)
    assert [e["title"] for e in events] == ["Vereinsmeisterschaft"]
    assert events[0]["venue_name"].startswith("Bogensporthalle PBC Bürstadt")


def test_ekhn_export_filters_to_region_by_postcode_and_city():
    items = json.loads(text("ekhn-dekanat.json"))
    events = g.ekhn_termine_events(items, SOURCES["ekhn-dekanat-bergstrasse-termine"], NOW)
    assert_publishable(events)
    assert {e["municipality"] for e in events} == {"Biblis", "Bürstadt"}
    assert all(e["event_url"].startswith("https://termine.ekhn.de/d-") for e in events)
    assert all(e["category"] in {"concert", "civic", "festival", "theater", "market", "workshop", "exhibition", "sports"} for e in events)


def test_mercury_service_list_uses_exact_instances_and_church_names():
    source = SOURCES["pfarrei-suedliches-ried-gottesdienste"]
    events = g.mercury_events(text("bistum-gottesdienste-1.html"), source["url"], source, NOW)
    assert_publishable(events)
    first = events[0]
    assert first["venue_name"] == "St. Andreas Lampertheim"
    assert first["start_time"] == "2026-11-30T18:00:00+01:00"
    assert first["end_time"] is None


def test_mercury_rejects_inconsistent_instance_time():
    html = text("bistum-gottesdienste-1.html").replace('<span class="time">18:00', '<span class="time">19:00', 1)
    source = SOURCES["pfarrei-suedliches-ried-gottesdienste"]
    with pytest.raises(ValueError):
        g.mercury_events(html, source["url"], source, NOW)


def test_mercury_detail_page_supplies_structured_address():
    venue = g.jsonld_place(text("bistum-event-detail.html"))
    assert venue == "St. Andreasheim Lampertheim, Römerstraße 73 A, 68623 Lampertheim"
    rows = g.mercury_rows(text("bistum-termine-1.html"), SOURCES["pfarrei-suedliches-ried-termine"]["url"], SOURCES["pfarrei-suedliches-ried-termine"])
    kleider = rows[0]
    assert (kleider["start"].hour, kleider["end"].hour) == (15, 17)
    assert not kleider["venue"]


def test_ekd_text_elements_need_one_full_date_and_explicit_place():
    source = SOURCES["riedbogen-gottesdienste"]
    events = g.ekd_text_events(text("riedbogen-gottesdienste.html"), source["url"], source, NOW)
    assert_publishable(events)
    titles = {e["title"] for e in events}
    assert "Gottesdienst 2. Advent" in titles
    # "XX.00 Uhr" placeholders and undated notices are not published.
    assert not any("Feierstunde" in e["title"] for e in events)
    hofheim = next(e for e in events if "Hofheim" in e["venue_name"])
    assert hofheim["municipality"] == "Lampertheim"


def test_blood_donation_requires_regional_postcode_and_exact_format():
    source = SOURCES["drk-blutspende-termine"]
    events = g.blood_donation_events((FIXTURES / "blutspende-68623.rss").read_bytes(), source, NOW)
    assert_publishable(events)
    assert {e["postal_code"] for e in events} <= {"68623", "68642", "68647", "68649"}
    assert all(e["end_time"] > e["start_time"] for e in events)
    changed = (FIXTURES / "blutspende-68623.rss").read_bytes().replace(b" Uhr bis ", b" Uhr - ")
    with pytest.raises(ValueError):
        g.blood_donation_events(changed, source, NOW)


def test_council_meetings_exclude_non_public_executive_sessions():
    source = SOURCES["lampertheim-council-meetings"]
    events = g.rim_meetings(text("rim-lampertheim.html"), source, NOW)
    assert_publishable(events)
    assert not any(e["title"].startswith("Magistrat") for e in events)
    assert any(e["title"].startswith("Stadtverordnetenversammlung") for e in events)
    gr = g.rim_meetings(text("rim-gross-rohrheim.html"), SOURCES["gross-rohrheim-council-meetings"], NOW)
    assert_publishable(gr)
    biblis = g.oparl_meetings(json.loads(text("oparl-biblis-last.json")), SOURCES["biblis-council-meetings"], NOW)
    assert_publishable(biblis)
    assert not any(e["title"].startswith("Gemeindevorstand") for e in biblis)


def test_sessionnet_keeps_only_public_sessions_held_in_the_region():
    source = SOURCES["kreis-bergstrasse-council-meetings"]
    now = datetime(2025, 12, 20, 12, tzinfo=UTC)
    events = g.sessionnet_meetings(text("sessionnet-kreis-bergstrasse-2025-12.html"), source, now, 2025, 12)
    assert_publishable(events)
    assert [(e["title"], e["municipality"]) for e in events] == [("Kreistag", "Bürstadt")]
    meeting = events[0]
    assert meeting["start_time"] == "2025-12-08T14:07:00+01:00"
    assert meeting["end_time"] == "2025-12-08T18:25:00+01:00"
    assert "Bürgerhauses in Bürstadt" in meeting["venue_name"]
    assert meeting["event_url"] == "https://sessionnet.owl-it.de/kreis-bergstrasse/bi/si0057.asp?__ksinr=5751"
    assert meeting["status"] == "past"


def test_sessionnet_rejects_unexpected_month_and_excludes_non_public_bodies():
    source = SOURCES["kreis-bergstrasse-council-meetings"]
    html = text("sessionnet-kreis-bergstrasse-2025-12.html")
    with pytest.raises(ValueError):
        g.sessionnet_meetings(html, source, NOW, 2025, 11)
    march = '<h1 class="smc_h1">Kalender 2026 M&auml;rz</h1>'
    assert g.sessionnet_meetings(march, source, NOW, 2026, 3) == []
    moved = html.replace("Heppenheim", "Lampertheim")
    titles = {e["title"] for e in g.sessionnet_meetings(moved, source, datetime(2025, 12, 20, tzinfo=UTC), 2025, 12)}
    assert "Ausschuss für Schule und Soziales" in titles
    assert not any(g.SESSIONNET_NON_PUBLIC.search(t) for t in titles)
    assert "Kreisausschuss" not in titles


def test_sessionnet_month_range_is_bounded():
    source = SOURCES["kreis-bergstrasse-council-meetings"]
    months = list(g.sessionnet_months(source, NOW))
    assert months[0] == (2026, 1) and months[-1] == (2028, 2)
    with pytest.raises(ValueError):
        list(g.sessionnet_months(dict(source, months_ahead=99), NOW))


class GenericCalendarDatabaseTests(DatabaseCase):
    async def test_ical_import_archives_publishes_and_replaces_only_own_future_rows(self):
        source = SOURCES["pbc-buerstadt-calendar"]
        body = (FIXTURES / "pbc-google.ics").read_bytes()
        transport = httpx.MockTransport(lambda request: httpx.Response(200, content=body))
        with patch("generic_events.current_time", return_value=NOW):
            async with httpx.AsyncClient(transport=transport) as client:
                await g.import_ical_feed(self.conn, client, source)
                await g.import_ical_feed(self.conn, client, source)
        count = await self.scalar("SELECT count(*) FROM cultural_events WHERE source=%s", (source["id"],))
        self.assertGreater(count, 0)
        data = await self.scalar("SELECT data FROM collected_datasets WHERE dataset='social/events'")
        self.assertEqual(len([e for e in data if e["source_events"][0]["source"] == source["id"]]), count)
        self.assertEqual(
            await self.scalar("SELECT count(*) FROM collection_attempts WHERE source_id=%s AND status='success'", (source["id"],)),
            2,
        )

    async def test_council_import_reads_every_sessionnet_month(self):
        source = dict(SOURCES["kreis-bergstrasse-council-meetings"], request_spacing_seconds=0)
        december = text("sessionnet-kreis-bergstrasse-2025-12.html").replace("2025", "2026")
        requested = []

        def handler(request):
            year, month = int(request.url.params["__cjahr"]), int(request.url.params["__cmonat"])
            requested.append((year, month))
            if (year, month) == (2026, 12):
                return httpx.Response(200, text=december)
            name = g.SESSIONNET_MONTHS[month - 1]
            return httpx.Response(200, text=f'<h1 class="smc_h1">Kalender {year} {name}</h1>')

        with patch("generic_events.current_time", return_value=NOW):
            async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
                await g.import_council_meetings(self.conn, client, source)
        self.assertEqual(requested, list(g.sessionnet_months(source, NOW)))
        self.assertEqual(
            await self.scalar("SELECT count(*) FROM cultural_events WHERE source=%s", (source["id"],)), 1
        )

    async def test_council_import_follows_bounded_oparl_pagination(self):
        source = SOURCES["biblis-council-meetings"]
        last = json.loads(text("oparl-biblis-last.json"))
        first = dict(last, links={"next": source["url"] + "?page=26"})
        first["data"] = []

        def handler(request):
            return httpx.Response(200, json=last if "page=26" in str(request.url) else first)

        with patch("generic_events.current_time", return_value=NOW):
            async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
                await g.import_council_meetings(self.conn, client, source)
        self.assertGreater(
            await self.scalar("SELECT count(*) FROM cultural_events WHERE source=%s", (source["id"],)), 0
        )
