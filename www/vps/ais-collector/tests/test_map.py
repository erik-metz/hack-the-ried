import io
import json
import os
import tempfile
import time
import unittest
from contextlib import asynccontextmanager, redirect_stdout
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault('RHINE_MAP_PROVIDER', 'example')

import map_collector
import map_health
from collector import persist, persist_sample
from db_support import DatabaseCase
from map_protocol import SOURCE, MarkerGone, ProtocolChanged, map_vessels, position
from test_ais import event

# Golden excerpts of actual public headed-browser responses, 2026-12-17 (protocol mp3/click3).
HEADER = '43000c500000004700042b8d'
SELECTED_ROW = bytes.fromhex('9f001af50e9aaa01c6d54b004c7c720db300600014010a564f4552454e4441414c6b23af64')
NEAR_ROW = bytes.fromhex('80404d4003b36501c6e5fa004c7ecc01')
FAR_ROW = bytes.fromhex('8a60087b98325501c9edd00047c39c00')  # Bingen, outside the corridor.
DISCOVERY = bytes.fromhex(HEADER+'0000000000') + NEAR_ROW + FAR_ROW
SELECTED = bytes.fromhex(HEADER+'1af50e9aaa') + SELECTED_ROW + NEAR_ROW + FAR_ROW
IDENT = '730596707994'
DETAIL = (b'{"country":"Netherlands","mmsi":244650611,"imo":0,"dest":"ZELZATE","ss":9.6,'
          b'"al":110,"cu":350.7,"aw":14,"name":"VOERENDAAL","ts":1797500772}')
STAMP = datetime.fromtimestamp(1797500772, UTC)
# Retired 2026-10-05 mp2 frame: four-byte MMSI markers.
OLD_FRAME = bytes.fromhex('43000c500000004700046ef70c97d1f860300c97d1f801c785d9004d90ad0e100000000b010648454c454e456ac3e7e3')


def detail(**changes):
    body = json.loads(DETAIL)
    body.update(changes)
    return json.dumps(body).encode()


class ProtocolTests(unittest.TestCase):
    def test_real_map_discovery_and_paired_position(self):
        rows = map_vessels(DISCOVERY)
        self.assertEqual([r['id'] for r in rows], ['435087737779'])
        self.assertEqual([r['id'] for r in map_vessels(SELECTED)], [IDENT, '435087737779'])
        sample, marker = position(SELECTED, DETAIL, IDENT, STAMP+timedelta(minutes=1))
        self.assertEqual(marker['raw'], SELECTED_ROW)
        self.assertEqual(sample['mmsi'], '244650611')
        self.assertAlmostEqual(sample['latitude'], 49.6799116667)
        self.assertAlmostEqual(sample['longitude'], 8.3543233333)
        self.assertEqual(sample['timestamp'], STAMP)
        self.assertEqual(sample['motion'], {'speed_kmh': 17.78, 'course_deg': 350.7})
        self.assertEqual(sample['details'], {'name': 'VOERENDAAL', 'length_m': 110, 'beam_m': 14,
                                             'destination': 'ZELZATE'})
        self.assertIsNone(position(SELECTED, DETAIL, IDENT, STAMP+timedelta(minutes=11))[0])
        self.assertIsNone(position(SELECTED, detail(mmsi=2442000), IDENT, STAMP)[0])  # Not a ship MMSI.

    def test_format_changes_and_mismatched_times_fail_closed(self):
        for body in [b'', SELECTED[:-1], DISCOVERY[:-1], b'<html>Forbidden</html>', b'X'+DISCOVERY[1:], OLD_FRAME]:
            with self.assertRaises(ProtocolChanged):
                map_vessels(body)
        with self.assertRaises(ProtocolChanged):
            map_vessels(DISCOVERY, zoom=14)  # Labelled high-zoom layout is not decoded.
        with self.assertRaises(ValueError):
            position(SELECTED, detail(ts=1797500773), IDENT, STAMP)
        with self.assertRaises(ProtocolChanged):
            position(SELECTED, b'{"ts":1797500772}', IDENT, STAMP)
        with self.assertRaises(ProtocolChanged):
            position(DISCOVERY, DETAIL, IDENT, STAMP)  # The frame ignored the selection.
        with self.assertRaises(MarkerGone):
            position(bytes.fromhex(HEADER+'1af50e9aaa') + NEAR_ROW, DETAIL, IDENT, STAMP)


class CollectorTests(unittest.IsolatedAsyncioTestCase):
    async def harvest(self, responses):
        requested = []
        async def get(path):
            requested.append(path)
            answer = responses(path)
            if isinstance(answer, Exception):
                raise answer
            return answer
        vessels = [{'id': IDENT, 'age_code': 1}, {'id': '435087737779', 'age_code': -125}]
        counts = await map_collector.harvest(vessels, get, '/api/pub/mp3', {'zoom': '10', 'mmsi': '0'}, 10, pause=0)
        return counts, requested

    async def test_selects_fresh_markers_like_a_click(self):
        now = datetime.now(UTC)
        fresh = int(now.timestamp()) - 60
        frame = SELECTED[:-len(SELECTED_ROW+NEAR_ROW+FAR_ROW)] + SELECTED_ROW[:-4] + fresh.to_bytes(4, 'big')
        counts, requested = await self.harvest(lambda path: detail(ts=fresh) if 'click3' in path else frame)
        self.assertEqual(counts, (2, 1))
        self.assertEqual(requested, ['/api/pub/click3/'+IDENT, '/api/pub/mp3?zoom=10&mmsi='+IDENT])

    async def test_all_rejected_is_a_failure_not_an_empty_river(self):
        with self.assertRaisesRegex(ProtocolChanged, r'All 1 map observations rejected'):
            await self.harvest(lambda path: detail(ts=1) if 'click3' in path else SELECTED)
        counts, _ = await self.harvest(lambda path: map_collector.MissingVessel())
        self.assertEqual(counts, (2, 0))  # Vanished ships are not a format change.

    def test_errors_are_readable(self):
        self.assertEqual(map_collector.describe(TimeoutError()), 'Cycle exceeded 240 s')
        error = map_collector.SourceUnavailable('No map frame request within 45 s\nCall log: ...')
        self.assertEqual(map_collector.describe(error), 'SourceUnavailable: No map frame request within 45 s')
        with self.assertRaisesRegex(map_collector.SourceUnavailable, 'HTTP 403'):
            map_collector.checked(403, b'')
        with self.assertRaises(map_collector.MissingVessel):
            map_collector.checked(410, b'')

    def test_health_reports_reason(self):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(out):
            status = Path(folder, 'status.json')
            with patch.object(map_collector, 'STATUS', status), patch.object(map_collector, 'HEARTBEAT', Path(folder, 'hb')):
                self.assertEqual(map_health.main(str(status)), 1)
                map_collector.write_status(True, discovered=31, fresh=16)
                self.assertEqual(map_health.main(str(status)), 0)
                map_collector.write_status(False, error='SourceUnavailable: blocked')
                self.assertEqual(map_health.main(str(status)), 0)  # Within the grace period.
                self.assertEqual(map_health.main(str(status), time.time()+700), 1)
        self.assertIn('SourceUnavailable: blocked', out.getvalue())


class CrossProviderTests(DatabaseCase):
    async def test_shared_mmsi_latest_timestamp_and_duplicate_history(self):
        from measurement_migration import install
        await install(self.conn)
        now = datetime.now(UTC)
        await persist(self.conn, event(now-timedelta(minutes=2)), now)
        sample = position(SELECTED, detail(mmsi=211276280), IDENT, STAMP)[0]  # Shared with the AIS fixture.
        sample['timestamp'] = now-timedelta(minutes=1)
        raw = b'golden-map-test'
        await persist_sample(self.conn, sample, raw, SOURCE)
        await persist_sample(self.conn, sample, raw, SOURCE)
        row = await (await self.conn.execute("SELECT data FROM movement_latest WHERE entity_id='ais:211276280'")).fetchone()
        self.assertEqual(row[0]['source_id'], SOURCE)
        self.assertNotIn('source_url', row[0])
        await persist(self.conn, event(now-timedelta(minutes=3)), now)
        row = await (await self.conn.execute("SELECT data FROM movement_latest WHERE entity_id='ais:211276280'")).fetchone()
        self.assertEqual(row[0]['source_id'], SOURCE)
        self.assertEqual(await self.scalar("SELECT COUNT(*) FROM movement_positions WHERE entity_id='ais:211276280'"), 3)
        await persist(self.conn, event(now), now)
        row = await (await self.conn.execute("SELECT data FROM movement_latest WHERE entity_id='ais:211276280'")).fetchone()
        self.assertEqual(row[0]['source_id'], 'aisstream-rhein')
        # A healthy five-minute map poll remains available despite a newer AIS failure.
        await self.conn.execute("INSERT INTO collection_attempts(source_id,status,received_at) VALUES ('rhein-map','success',NOW()-INTERVAL '5 minutes'),('aisstream-rhein','failed',NOW())")
        from endpoints.collected import mobility_snapshot
        from psycopg.rows import dict_row, tuple_row
        self.conn.row_factory = dict_row
        class Pool:
            @asynccontextmanager
            async def connection(inner):
                yield self.conn
        self.assertEqual((await mobility_snapshot(Pool()))['ship_source']['status'], 'connected')
        await self.conn.execute("UPDATE collection_attempts SET received_at=NOW()-INTERVAL '12 minutes' WHERE source_id='rhein-map'")
        self.assertEqual((await mobility_snapshot(Pool()))['ship_source']['status'], 'unavailable')
        self.conn.row_factory = tuple_row
