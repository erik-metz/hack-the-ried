import asyncio
import json
import unittest
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import httpx
import source
from config import Settings
from main import cycle_outcome
from source import LIST_LIMIT, SourceError, SourceState, collect

BASE = "https://api.opensensemap.org/boxes"


def settings():
    return Settings(poll_seconds=300, state_dir="/tmp", db={}, opensensemap_url=BASE,
                    min_lon=8.0, min_lat=49.0, max_lon=9.0, max_lat=50.0)


def box_id(n):
    return f"{n:024x}"


def detail(n, *, age=timedelta(minutes=5)):
    stamp = (datetime.now(UTC) - age).isoformat().replace("+00:00", "Z")
    return {
        "_id": box_id(n), "name": f"Box {n}", "exposure": "outdoor", "model": "custom",
        "currentLocation": {"type": "Point", "coordinates": [8.5, 49.5]},
        "updatedAt": "2022-01-01T00:00:00Z",
        "sensors": [{"_id": f"s{n}", "title": "Temperatur", "unit": "°C",
                     "sensorType": "BME280",
                     "lastMeasurement": {"createdAt": stamp, "value": "4.2"}}],
    }


class FakeProvider:
    """Current openSenseMap: capped listing without sensors, legacy detail documents."""

    def __init__(self, positions, *, full_listing=None, failing=(), old=()):
        self.positions = positions  # id number -> (lon, lat)
        self.full_listing = full_listing
        self.failing = set(failing)
        self.old = set(old)
        self.listing_requests = 0
        self.detail_requests = []

    def __call__(self, request):
        path = request.url.path
        params = request.url.params
        if path == "/boxes":
            if params.get("full") == "true":
                if self.full_listing is not None:
                    return httpx.Response(200, json=self.full_listing)
                return httpx.Response(200, json=[{"id": box_id(n)} for n in list(self.positions)[:5]])
            self.listing_requests += 1
            west, south, east, north = map(float, params["bbox"].split(","))
            limit = int(params.get("limit", "5"))
            if limit > 20:
                return httpx.Response(422, json={"code": "Unprocessable Content"})
            inside = [n for n, (lon, lat) in self.positions.items()
                      if west < lon < east and south < lat < north]
            return httpx.Response(200, json=[
                {"id": box_id(n), "longitude": self.positions[n][0],
                 "latitude": self.positions[n][1]} for n in inside[:limit]
            ])
        n = int(path.rsplit("/", 1)[1], 16)
        self.detail_requests.append(n)
        if n in self.failing:
            return httpx.Response(503)
        return httpx.Response(200, json=detail(n, age=timedelta(days=90) if n in self.old else timedelta(minutes=5)))


def run(provider, state):
    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(provider)) as client:
            return await collect(client, settings(), state)
    return asyncio.run(go())


def grid(count):
    # Includes points exactly on the first split lines (8.5 / 49.5).
    return {n: (8.0 + (n % 10) * 0.1 + 0.05 * (n % 3 == 0), 49.0 + (n // 10) * 0.05 + 0.0001)
            for n in range(count)} | {count: (8.5, 49.5)}


class SourceTests(unittest.TestCase):
    def test_tiled_discovery_finds_every_box_despite_listing_cap(self):
        positions = grid(120)
        provider = FakeProvider(positions)
        result = run(provider, SourceState())
        self.assertEqual(result.discovered, len(positions))
        self.assertGreater(provider.listing_requests, 1)
        self.assertEqual({b["_id"] for b in result.payload}, {box_id(n) for n in positions})
        self.assertEqual(result.mode, "details")
        self.assertEqual(result.detail_failures, 0)
        self.assertEqual(json.loads(result.raw_bytes), result.payload)
        self.assertGreaterEqual(len(positions), LIST_LIMIT)

    def test_full_listing_with_sensors_replaces_detail_requests(self):
        positions = {1: (8.4, 49.6), 2: (8.6, 49.7)}
        provider = FakeProvider(positions, full_listing=[detail(1), detail(2)])
        result = run(provider, SourceState())
        self.assertEqual(provider.detail_requests, [])
        self.assertEqual(result.mode, "listing")
        self.assertEqual(len(result.payload), 2)

    def test_dormant_boxes_are_rechecked_rarely_and_failures_are_counted(self):
        positions = {1: (8.4, 49.6), 2: (8.6, 49.7), 3: (8.7, 49.8)}
        provider = FakeProvider(positions, failing={3}, old={2})
        state = SourceState()
        first = run(provider, state)
        self.assertEqual(first.detail_failures, 1)
        self.assertEqual(len(first.payload), 2)
        provider.detail_requests.clear()
        second = run(provider, state)
        self.assertEqual(sorted(provider.detail_requests), [1, 3])
        self.assertEqual(second.dormant_skipped, 1)
        listing_requests = provider.listing_requests
        with patch.object(source, "monotonic", return_value=10**9):
            run(provider, state)
        self.assertGreater(provider.listing_requests, listing_requests)
        self.assertIn(2, provider.detail_requests)

    def test_all_box_requests_failing_is_an_error(self):
        provider = FakeProvider({1: (8.4, 49.6)}, failing={1})
        with self.assertRaises(SourceError):
            run(provider, SourceState())

    def test_unreachable_listing_is_an_error(self):
        def down(request):
            return httpx.Response(502)
        with self.assertRaises(httpx.HTTPStatusError):
            run(down, SourceState())


class OutcomeTests(unittest.TestCase):
    def test_zero_observations_are_never_success(self):
        self.assertEqual(cycle_outcome(0, 0), {
            "status": "partial", "item_count": 0,
            "error": "No usable openSenseMap observations produced", "error_stage": "processing",
        })
        self.assertEqual(cycle_outcome(0, 4)["error_stage"], "acquisition")
        self.assertEqual(cycle_outcome(12, 2)["status"], "partial")
        self.assertEqual(cycle_outcome(12, 0), {
            "status": "success", "item_count": 12, "error": None, "error_stage": None,
        })
