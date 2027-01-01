import hashlib
import json
import sys
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock

import httpx
from db_support import DatabaseCase
from google.transit import gtfs_realtime_pb2
from prediction import predict_tick
from psycopg.rows import dict_row, tuple_row
from psycopg.types.json import Jsonb
from publications import publish
from realtime import import_realtime
from reconstruction import reconstruction_tick

SOURCE = {"id": "rt", "url": "https://example.org/rt.pb", "schedule_sources": ["other", "rail"],
          "reconstruct": True, "interval_seconds": 120, "bbox": [49.55, 8.3, 49.8, 8.65]}
CORRECTED = "d.source_id='rail-barrier-reconstruction'"


class ReconstructionDatabaseTests(DatabaseCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "api/v1"))
        from measurement_migration import install

        await install(self.conn, shadow=False)
        self.now = datetime.now(UTC).replace(microsecond=0)
        self.digest = hashlib.sha256(b"x").hexdigest()
        await self.conn.execute(
            "INSERT INTO collected_payloads(sha256,size_bytes,content_type) VALUES(%s,1,'x')", (self.digest,))
        await publish(self.conn, {"id": "osm", "url": "https://example.org/", "max_age_seconds": 864000},
                      "map/layers/crossings", {
            "features": [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [8.45, 49.6]},
                          "properties": {"id": "gate", "name": "Gate", "barrier": "full"}}],
            "rail_edges": [[1, 2, [8.40, 49.6], [8.45, 49.6]], [2, 3, [8.45, 49.6], [8.50, 49.6]]],
        }, self.digest, self.now)

    async def add_trip(self, trip, start, minutes=10):
        begin = start.timestamp()
        end = begin + minutes * 60
        stops = [{"stop_id": "a", "sequence": 0, "arrival": begin, "departure": begin, "lat": 49.6, "lon": 8.40},
                 {"stop_id": "b", "sequence": 1, "arrival": end, "departure": end, "lat": 49.6, "lon": 8.50}]
        await self.conn.execute(
            """INSERT INTO movement_schedules(source_id,trip_id,service_date,kind,starts_at,ends_at,
            payload_sha256,fetched_at,trajectory,metadata) VALUES('rail',%s,%s,'train',%s,to_timestamp(%s),%s,%s,%s,%s)""",
            (trip, self.now.date(), start, end, self.digest, self.now,
             Jsonb([[begin, 49.6, 8.40], [end, 49.6, 8.50]]),
             Jsonb({"line": "RB", "destination": "B", "geometry_basis": "stop_to_stop",
                    "display_bbox": SOURCE["bbox"], "stop_times": stops})))

    async def report(self, *trips):
        feed = gtfs_realtime_pb2.FeedMessage()
        feed.header.gtfs_realtime_version = "2.0"
        feed.header.timestamp = int(self.now.timestamp())
        for number, (trip, delays) in enumerate(trips):
            update = feed.entity.add(id=str(number)).trip_update
            update.trip.trip_id = trip
            update.trip.start_date = self.now.strftime("%Y%m%d")
            for sequence, delay in enumerate(delays):
                item = update.stop_time_update.add(stop_sequence=sequence)
                if delay is None:
                    item.schedule_relationship = 1
                else:
                    item.arrival.delay = item.departure.delay = delay
        transport = httpx.MockTransport(lambda request: httpx.Response(200, content=feed.SerializeToString()))
        async with httpx.AsyncClient(transport=transport) as client:
            await import_realtime(self.conn, client, SOURCE)

    async def test_reported_delays_correct_history_without_changing_originals(self):
        start = (self.now + timedelta(hours=1)).replace(minute=20, second=0)
        await self.add_trip("late", start)
        await self.add_trip("gone", start + timedelta(minutes=2))
        await self.add_trip("quiet", start + timedelta(hours=1))
        self.assertEqual(await reconstruction_tick(self.conn, ["rail"], self.now), {"runs": 0, "barrier_hours": 0})
        self.assertEqual(await self.scalar("SELECT count(*) FROM movement_runs"), 3)
        # A live estimate from before the delay was known remains stored.
        await predict_tick(self.conn, start + timedelta(minutes=5))
        original = await self.scalar("SELECT count(*) FROM readings")
        await self.report(("late", [600, 1200]), ("gone", [None, None]), ("unknown", [0]))
        self.assertTrue(await self.scalar("SELECT cancelled FROM movement_runs WHERE trip_id='gone'"))
        # A new timetable gives the same train another trip id and removes the old plan.
        await self.conn.execute("DELETE FROM movement_schedules WHERE trip_id='late'")
        await self.add_trip("renamed", start)
        await reconstruction_tick(self.conn, ["rail"], self.now)
        self.assertEqual(await self.scalar("SELECT count(*) FROM movement_runs"), 3)
        self.assertEqual(await self.scalar("SELECT reports FROM movement_runs WHERE trip_id='renamed'"),
                         {"0": [600, 600, False], "1": [1200, 1200, False]})
        # Planned end is over, but the delayed train is still running.
        result = await reconstruction_tick(self.conn, ["rail"], start + timedelta(minutes=33))
        self.assertEqual(result["runs"], 1)
        result = await reconstruction_tick(self.conn, ["rail"], start + timedelta(hours=4))
        self.assertEqual(result["runs"], 2)
        self.assertGreater(result["barrier_hours"], 0)
        self.assertEqual(await self.scalar(
            "SELECT count(*) FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id "
            "WHERE NOT d.dimensions ? 'reconstruction' AND d.source_id<>'rail-barrier-reconstruction'"), original)
        entity = f"movement:rail:{self.now.date()}:renamed"
        first, last = await (await self.conn.execute(
            """SELECT min(r.observed_at),max(r.observed_at) FROM readings r JOIN measurement_definitions d
            ON d.id=r.measurement_id WHERE d.entity_id=%s AND d.basis='model' AND d.metric='latitude'""",
            (entity,))).fetchone()
        self.assertEqual(first, start + timedelta(minutes=10))
        self.assertEqual(last, start + timedelta(minutes=29, seconds=50))
        # Halfway of a 20 minute run that started 10 minutes late.
        passage = start + timedelta(minutes=20)
        changes = dict(await (await self.conn.execute(
            f"""SELECT r.observed_at,r.value::int FROM readings r JOIN measurement_definitions d
            ON d.id=r.measurement_id WHERE {CORRECTED} AND r.observed_at BETWEEN %s AND %s""",
            (start, start + timedelta(minutes=35)))).fetchall())
        self.assertEqual(changes, {passage - timedelta(seconds=120): 1, passage - timedelta(seconds=60): 2,
                                   passage + timedelta(seconds=30): 0})
        self.assertEqual(await self.scalar(
            f"SELECT count(DISTINCT r.provenance->>'status') FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE {CORRECTED}"), 3)
        # A repeated tick neither duplicates nor recalculates anything.
        count = await self.scalar("SELECT count(*) FROM readings")
        self.assertEqual((await reconstruction_tick(self.conn, ["rail"], start + timedelta(hours=4)))["runs"], 0)
        self.assertEqual(await self.scalar("SELECT count(*) FROM readings"), count)

    async def test_long_outage_is_unknown_and_does_not_block_later_hours(self):
        first = (self.now + timedelta(hours=1)).replace(minute=20, second=0)
        await self.add_trip("a", first)
        await reconstruction_tick(self.conn, ["rail"], self.now)
        later = first + timedelta(hours=30)
        await self.conn.execute("UPDATE collected_datasets SET expires_at=%s", (later + timedelta(days=9),))
        for _ in range(8):
            await reconstruction_tick(self.conn, ["rail"], later)
        until = await self.scalar("SELECT (state->>'until')::timestamptz FROM measurement_migration_state WHERE name='rail-barrier-reconstruction'")
        self.assertGreater(until, later - timedelta(hours=2))
        self.assertEqual(await self.scalar(
            f"SELECT r.quality FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE {CORRECTED} ORDER BY r.observed_at DESC LIMIT 1"), "missing")

    async def test_history_api_prefers_corrected_values(self):
        from endpoints.collected import movement_telemetry
        from starlette.requests import Request

        start = (self.now - timedelta(hours=5)).replace(minute=20, second=0)
        await self.conn.execute("UPDATE collected_datasets SET fetched_at=%s", (start,))
        await self.add_trip("late", start)
        await reconstruction_tick(self.conn, ["rail"], start - timedelta(minutes=30))
        await self.conn.execute("UPDATE movement_runs SET created_at=%s", (start - timedelta(hours=1),))
        await predict_tick(self.conn, start + timedelta(minutes=5))
        await self.conn.execute("UPDATE movement_runs SET reports=%s,reported_at=NOW()",
                                (Jsonb({"0": [600, 600, False], "1": [600, 600, False]}),))
        await reconstruction_tick(self.conn, ["rail"], start + timedelta(hours=3))

        @asynccontextmanager
        async def connection():
            yield self.conn

        pool = MagicMock()
        pool.connection = connection
        request = Request({"type": "http", "method": "GET", "path": "/", "headers": [], "query_string": b""})
        self.conn.row_factory = dict_row
        barrier = json.loads((await movement_telemetry("crossing:gate", request, pool)).body)
        train = json.loads((await movement_telemetry(f"movement:rail:{self.now.date()}:late", request, pool)).body)
        self.conn.row_factory = tuple_row
        self.assertIsNotNone(barrier["correctedUntil"])
        closed = [datetime.fromisoformat(h["bucket"]) for h in barrier["history"] if h["avg_value"] == 2]
        self.assertEqual(min(closed), start + timedelta(minutes=14))
        self.assertLess(max(closed), start + timedelta(minutes=15, seconds=31))
        delays = [h["avg_value"] for h in train["history"] if h["metric"] == "delay"]
        self.assertEqual(set(delays), {600})
