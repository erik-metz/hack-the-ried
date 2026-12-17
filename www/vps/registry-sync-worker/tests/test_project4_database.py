"""Project4 acquisition through publication with real foreign keys."""

from datetime import UTC, datetime
from unittest.mock import patch

import httpx
from db_support import DatabaseCase
from project4_events import import_project4_events
from test_project4_events import fixture

SOURCE = {"id": "project4-events", "url": "https://project4-events.de/api/events",
          "interval_seconds": 21600, "max_age_seconds": 172800, "group": "social"}


class FixedClock(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime(2026, 11, 5, tzinfo=UTC)


class Project4DatabaseTests(DatabaseCase):
    async def test_import_publishes_ried_events_and_completes_receipt(self):
        def provider(request):
            assert request.url.path == "/api/events"
            return httpx.Response(200, json=fixture())

        async with httpx.AsyncClient(transport=httpx.MockTransport(provider)) as client:
            with patch("project4_events.datetime", FixedClock):
                await import_project4_events(self.conn, client, SOURCE)
                await import_project4_events(self.conn, client, SOURCE)
        self.assertEqual(await self.scalar(
            "SELECT count(*) FROM cultural_events WHERE source='project4-events'"), 4)
        row = await (await self.conn.execute(
            "SELECT status,http_status,processed_at IS NOT NULL FROM collection_attempts "
            "WHERE source_id='project4-events' ORDER BY id DESC LIMIT 1")).fetchone()
        self.assertEqual(row, ("success", 200, True))
        self.assertEqual(await self.scalar(
            "SELECT count(*) FROM collection_attempts WHERE source_id='project4-events' AND status<>'success'"), 0)

    async def test_changed_response_shape_fails_without_publication(self):
        async with httpx.AsyncClient(transport=httpx.MockTransport(
                lambda request: httpx.Response(200, json={"events": []}))) as client:
            try:
                await import_project4_events(self.conn, client, SOURCE)
            except ValueError:
                pass
            else:
                self.fail("changed shape must not be accepted")
        self.assertEqual(await self.scalar("SELECT count(*) FROM cultural_events"), 0)
