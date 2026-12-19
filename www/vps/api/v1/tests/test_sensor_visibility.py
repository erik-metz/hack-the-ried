"""Admin visibility of a station reaches its canonical sensor entity atomically."""

import sys
import unittest
from contextlib import asynccontextmanager
from pathlib import Path

import psycopg
from endpoints.sensors import (
    admin_create_sensor,
    admin_delete_sensor,
    admin_toggle_visibility,
    admin_update_sensor,
)
from fastapi import HTTPException
from psycopg.rows import dict_row
from schemas import SensorMetadataCreate, SensorMetadataUpdate, SensorVisibilityUpdate
from sensor_visibility import (
    INHERITED_VISIBILITY,
    SYNC_ENTITY_VISIBILITY,
    sync_entity_visibility,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
from db_support import DatabaseCase

MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"


class SyncStatementTests(unittest.IsolatedAsyncioTestCase):
    async def test_sync_targets_only_the_sensor_entity_and_skips_unchanged_rows(self):
        calls = []

        class Connection:
            async def execute(self, query, params):
                calls.append((query, params))

        await sync_entity_visibility(Connection(), "ttn-rak3112-001", False)
        self.assertEqual(calls, [(SYNC_ENTITY_VISIBILITY, (False, "ttn-rak3112-001", False))])
        self.assertIn("id='sensor:'||%s", SYNC_ENTITY_VISIBILITY)
        self.assertIn("is_hidden IS DISTINCT FROM %s", SYNC_ENTITY_VISIBILITY)
        self.assertNotIn("INSERT", SYNC_ENTITY_VISIBILITY.upper())

    async def test_gateway_projections_are_never_published(self):
        calls = []

        class Connection:
            async def execute(self, query, params=None):
                calls.append((query, params))

        await sync_entity_visibility(Connection(), "ttn-gw-wallstadt-rak7246", False)
        self.assertEqual(calls, [])

    def test_new_entities_without_metadata_default_to_hidden(self):
        self.assertIn("FROM sensor_metadata WHERE id=%s", INHERITED_VISIBILITY)
        self.assertTrue(INHERITED_VISIBILITY.endswith(", TRUE)"))


class AdminVisibilityDatabaseTests(DatabaseCase):
    def pool(self):
        db = self.db

        class Pool:
            @asynccontextmanager
            async def connection(self):
                async with await psycopg.AsyncConnection.connect(**db, row_factory=dict_row) as conn:
                    yield conn

        return Pool()

    async def asyncSetUp(self):
        await super().asyncSetUp()
        await self.conn.execute((MIGRATIONS / "20260930_measurements.sql").read_text())
        await self.conn.execute("""INSERT INTO sensor_metadata(id,friendly_name,is_hidden)
            VALUES ('ttn-rak3112-001','RAK 1',TRUE),('ttn-rak3112-002','RAK 2',TRUE);
            INSERT INTO entities(id,name,entity_type,is_hidden) VALUES
            ('sensor:ttn-rak3112-001','RAK 1','sensor',TRUE),('sensor:ttn-rak3112-002','RAK 2','sensor',TRUE),
            ('sensor:orphan','Orphan','sensor',TRUE),('lora:gateway:ttn-rak3112-001','Gateway','lora_gateway',TRUE)""")

    async def hidden(self, entity_id):
        return await self.scalar("SELECT is_hidden FROM entities WHERE id=%s", (entity_id,))

    async def test_toggle_and_update_move_both_flags_together(self):
        row = await admin_toggle_visibility("ttn-rak3112-001", SensorVisibilityUpdate(is_hidden=False), self.pool())
        self.assertFalse(row["is_hidden"])
        self.assertFalse(await self.hidden("sensor:ttn-rak3112-001"))
        self.assertTrue(await self.hidden("sensor:ttn-rak3112-002"))
        self.assertTrue(await self.hidden("lora:gateway:ttn-rak3112-001"), "Only sensor:<id> follows the station")

        await admin_update_sensor("ttn-rak3112-002", SensorMetadataUpdate(is_hidden=False), self.pool())
        self.assertFalse(await self.hidden("sensor:ttn-rak3112-002"))
        # Editing other fields keeps the current visibility on both sides.
        await admin_update_sensor("ttn-rak3112-002", SensorMetadataUpdate(friendly_name="Neu"), self.pool())
        self.assertFalse(await self.hidden("sensor:ttn-rak3112-002"))
        await admin_update_sensor("ttn-rak3112-002", SensorMetadataUpdate(is_hidden=True), self.pool())
        self.assertTrue(await self.hidden("sensor:ttn-rak3112-002"))

    async def test_soft_delete_and_purge_hide_the_entity(self):
        await admin_toggle_visibility("ttn-rak3112-001", SensorVisibilityUpdate(is_hidden=False), self.pool())
        await admin_toggle_visibility("ttn-rak3112-002", SensorVisibilityUpdate(is_hidden=False), self.pool())
        await admin_delete_sensor("ttn-rak3112-001", self.pool(), purge_telemetry=False)
        self.assertTrue(await self.hidden("sensor:ttn-rak3112-001"))
        await admin_delete_sensor("ttn-rak3112-002", self.pool(), purge_telemetry=True)
        self.assertTrue(await self.hidden("sensor:ttn-rak3112-002"))

    async def test_entity_without_metadata_is_unchanged_and_missing_entity_is_not_created(self):
        with self.assertRaises(HTTPException):
            await admin_toggle_visibility("orphan", SensorVisibilityUpdate(is_hidden=False), self.pool())
        with self.assertRaises(HTTPException):
            await admin_update_sensor("orphan", SensorMetadataUpdate(is_hidden=False), self.pool())
        self.assertTrue(await self.hidden("sensor:orphan"))
        await admin_create_sensor(SensorMetadataCreate(sensor_id="fresh", friendly_name="Fresh"), self.pool())
        self.assertEqual(await self.scalar("SELECT count(*) FROM entities WHERE id='sensor:fresh'"), 0)

    async def test_registration_aligns_an_existing_entity_with_the_stored_flag(self):
        # preserve_existing never changes the admin flag; the entity follows it.
        await self.conn.execute("UPDATE sensor_metadata SET is_hidden=FALSE WHERE id='ttn-rak3112-001'")
        row = await admin_create_sensor(SensorMetadataCreate(sensor_id="ttn-rak3112-001", friendly_name="Src",
            is_hidden=True, preserve_existing=True), self.pool())
        self.assertFalse(row["is_hidden"])
        self.assertFalse(await self.hidden("sensor:ttn-rak3112-001"))

    async def test_failed_entity_sync_rolls_back_the_metadata_change(self):
        await self.conn.execute("""CREATE FUNCTION reject_entity_update() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN RAISE EXCEPTION 'entity update rejected'; END $$;
            CREATE TRIGGER reject_entity_update BEFORE UPDATE ON entities
            FOR EACH ROW EXECUTE FUNCTION reject_entity_update()""")
        with self.assertRaises(psycopg.errors.RaiseException):
            await admin_toggle_visibility("ttn-rak3112-001", SensorVisibilityUpdate(is_hidden=False), self.pool())
        self.assertTrue(await self.scalar("SELECT is_hidden FROM sensor_metadata WHERE id='ttn-rak3112-001'"))


if __name__ == "__main__":
    unittest.main()
