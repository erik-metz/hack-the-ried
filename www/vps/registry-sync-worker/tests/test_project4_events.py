import copy
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from project4_events import period, project4_events

SOURCE = {"id": "project4-events"}
NOW = datetime(2026, 11, 5, tzinfo=UTC)


def fixture():
    return json.loads((Path(__file__).parent / "fixtures/project4/events.json").read_text())


def test_published_calendar_filters_venues_and_splits_real_days():
    events = project4_events(fixture(), SOURCE, NOW)
    upcoming = [event for event in events if event["status"] == "scheduled"]
    assert len(upcoming) == 2
    assert [event["start_time"] for event in upcoming] == [
        "2026-11-06T00:00:00+01:00", "2026-11-07T00:00:00+01:00"
    ]
    assert all(event["municipality"] == "Bürstadt" for event in events)
    assert all(event["ticket_url"] and not event["is_free"] for event in upcoming)
    assert all("18:00 Uhr" in event["description"] for event in upcoming)
    assert all("Beginnzeit" in event["description"] for event in upcoming)
    assert len(events) == 4  # Includes the published Stadtfest and Kerb archive.
    assert all("Worms" not in event["venue_name"] for event in events)
    assert all("Spargelwanderung" not in event["title"] for event in events)


def test_stable_ids_update_event_instead_of_duplicating_it():
    payload = fixture()
    before = project4_events(payload, SOURCE, NOW)
    payload["own"][-1]["days"][0]["lineup"] = "Geänderte Band"
    after = project4_events(payload, SOURCE, NOW)
    assert [event["id"] for event in before] == [event["id"] for event in after]
    assert "Geänderte Band" in after[0]["description"]


def test_individual_days_do_not_invent_sessions_in_gaps():
    payload = fixture()
    payload["own"][-1]["date"] = "06.11. - 14.11.2026"
    payload["own"][-1]["days"][1]["date"] = "Sa 14.11."
    events = [event for event in project4_events(payload, SOURCE, NOW) if event["status"] == "scheduled"]
    assert [event["start_time"][:10] for event in events] == ["2026-11-06", "2026-11-14"]


def test_malformed_calendar_fails_before_reconciliation():
    for payload in ({}, {"own": [], "catering": None}):
        with pytest.raises(ValueError):
            project4_events(payload, SOURCE, NOW)
    payload = fixture()
    payload["own"][-1]["days"][0]["date"] = "Fr 20.11."
    with pytest.raises(ValueError):
        project4_events(payload, SOURCE, NOW)


def test_date_ranges_and_unknown_year_are_not_guessed():
    assert tuple(str(value) for value in period("06.11. - 07.11.2026")) == ("2026-11-06", "2026-11-07")
    assert tuple(str(value) for value in period("31.12.2026 - 01.01.2027")) == ("2026-12-31", "2027-01-01")
    with pytest.raises(ValueError):
        period("06.11.")
    with pytest.raises(ValueError):
        period("07.11. - 06.11.2026")


def test_catering_does_not_claim_project4_is_organizer():
    events = project4_events(fixture(), SOURCE, NOW)
    assert all(event["organizer"] == "" for event in events if "Catering" in event["description"])
    assert all(event["event_url"].startswith("https://") for event in events)


def test_manifest_registers_project4_with_its_adapter():
    # The adapter once lived only in a VPS-local image; a later worker image
    # built from the repository silently stopped collecting the source.
    from runner import ADAPTERS, sources

    source = {s["id"]: s for s in sources()}["project4-events"]
    assert source["enabled"] is True
    assert ADAPTERS[source["adapter"]].__name__ == "import_project4_events"
    assert source["url"] == "https://project4-events.de/api/events"
