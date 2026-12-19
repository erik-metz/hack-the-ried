"""Compact storage: one accepted value, no revision or compatibility history."""

import sys
import unittest
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from psycopg.errors import CheckViolation, RaiseException
from psycopg.types.json import Jsonb

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tests'))
from db_support import DatabaseCase
from measurement_migration import install

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'ops'))
from consolidate_core_storage import (
    compact_reading_chunk,
    configure_maintenance,
    consolidate_traffic,
    deduplicate,
    maintain,
    reclaim_operational_tables,
    retire,
    sensor_window,
    transfer,
    transfer_publications,
    verify_movement_window,
    verify_sensor_window,
    windows,
)

MIGRATIONS=Path(__file__).resolve().parents[1]/'migrations'


class CoreStorageTests(DatabaseCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        await install(self.conn)
        await self.conn.execute((MIGRATIONS/'20261103_core_storage.sql').read_text())
        await self.conn.execute((MIGRATIONS/'20261203_observation_cache_expiry.sql').read_text())
        self.now=datetime(2026,11,2,tzinfo=UTC)
        await self.conn.execute("INSERT INTO sensor_metadata(id,friendly_name) VALUES('test','Test')")
        await self.conn.execute("INSERT INTO entities(id,name,entity_type) VALUES('sensor:test','Test','sensor')")

    async def write(self,value,details=None,channel='one'):
        return await self.scalar("""SELECT write_measurement('sensor:test','temperature','C','test','observed',
            %s,%s,%s,%s,%s)""",(Jsonb({'sensor_id':channel}),self.now,value,self.now,Jsonb(details or {})))

    async def cutover(self):
        async with self.conn.transaction():
            await self.conn.execute("SET LOCAL ried.core_retirement_verified='yes'")
            await self.conn.execute((MIGRATIONS/'20261103_core_retirement.sql').read_text())

    async def test_point_write_uses_targeted_plans_and_restores_caller_setting(self):
        await self.conn.execute("SET plan_cache_mode='force_generic_plan'")
        config=await self.scalar("SELECT proconfig FROM pg_proc WHERE proname='write_measurement' AND pronamespace=current_schema()::regnamespace")
        self.assertIn('plan_cache_mode=force_custom_plan',config)
        for value in range(8):
            await self.write(value)
        self.assertEqual(await self.scalar('SELECT value FROM readings'),7)
        self.assertEqual(await self.scalar('SELECT count(*) FROM reading_revisions'),0)
        self.assertEqual(await self.scalar('SHOW plan_cache_mode'),'force_generic_plan')

    async def test_corrections_replace_value_without_receipts_or_revisions(self):
        await self.write(1,{'payload_sha256':'a'*64,'collection_attempt_id':123,'sample_count':4})
        await self.write(2,{'payload_sha256':'b'*64,'collection_attempt_id':456,'sample_count':4})
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),1)
        self.assertEqual(await self.scalar('SELECT value FROM readings'),2)
        self.assertEqual(await self.scalar('SELECT provenance FROM readings'),{'sample_count':4})
        self.assertEqual(await self.scalar('SELECT count(*) FROM reading_revisions'),0)
        with self.assertRaises(CheckViolation):
            await self.conn.execute(
                "SELECT write_measurement('sensor:test','latitude','degrees','test','observed','{}',%s,100,%s)",(self.now,self.now))

    async def test_unchanged_confirmation_never_attempts_physical_insert(self):
        await self.write(1)
        await self.conn.execute("""CREATE FUNCTION pg_temp.reject_redundant_insert() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN RAISE EXCEPTION 'Physical insert attempted'; END $$;
            CREATE TRIGGER reject_redundant_insert BEFORE INSERT ON readings
            FOR EACH ROW EXECUTE FUNCTION pg_temp.reject_redundant_insert()""")
        for normalized in (False,True):
            if normalized:
                await self.cutover()
                await self.conn.execute((MIGRATIONS/'20261103_snapshot_identity.sql').read_text())
            await self.write(1,{'payload_sha256':'b'*64})
            self.assertEqual(await self.scalar('SELECT value FROM readings'),1)
            with self.assertRaisesRegex(RaiseException,'Physical insert attempted'):
                await self.write(2)
            with self.assertRaisesRegex(RaiseException,'Physical insert attempted'):
                await self.write(1,{'sample_count':4})

    async def test_deduplication_uses_bounded_exact_native_proof_and_preserves_other_channels(self):
        await self.cutover()
        for source,basis,dimensions,stamp,value in [
            ('environment-weather','model',{'model':'one'},self.now-timedelta(days=1),11),
            ('environment-weather','model',{'model':'one'},self.now,7),
            ('environment-weather','model',{'model':'two'},self.now,8),
            ('environment-weather','model',{'model':'one'},self.now+timedelta(hours=1),10),
            ('legacy-sensor:test','unknown',{},self.now-timedelta(days=1),11),
            ('legacy-sensor:test','unknown',{},self.now,7),
            ('legacy-sensor:test','unknown',{},self.now+timedelta(hours=1),9),
        ]:
            await self.conn.execute("""SELECT write_measurement('sensor:test','temperature','C',%s,%s,%s,%s,%s,%s)""",
                (source,basis,Jsonb(dimensions),stamp,value,self.now))
        for _ in range(2):
            await deduplicate(self.conn)
            self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),5)
            self.assertEqual(await self.scalar("SELECT count(*) FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.basis='model'"),4)
            self.assertEqual(await self.scalar("SELECT value FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.basis='unknown'"),9)

    async def test_invalid_inputs_neither_persist_nor_replace_accepted_values(self):
        query="""SELECT write_measurement('sensor:test','temperature','C','test','observed',
            '{"sensor_id":"one"}',%s,%s,%s,'{}',%s)"""
        await self.conn.execute(query,(self.now,None,self.now,'invalid'))
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),0)
        await self.write(7)
        await self.conn.execute(query,(self.now,None,self.now+timedelta(seconds=1),'invalid'))
        self.assertEqual(await self.scalar('SELECT value FROM readings'),7)
        await self.conn.execute("UPDATE readings SET quality='invalid',value=NULL")
        self.assertEqual(await self.scalar('SELECT value FROM readings'),7)
        self.assertEqual(await self.scalar('SELECT quality FROM readings'),'valid')

    async def test_missing_legacy_history_copied_once_without_native_channel_duplicates(self):
        await self.write(7,channel='one')
        await self.write(8,channel='two')
        await self.conn.execute("""INSERT INTO sensor_data(timestamp,sensor_id,value,unit,metric)
            VALUES(%s,'test',7,'C','temperature'),(%s,'test',7,'C','temperature'),
                (%s,'test',9,'C','temperature')""",(self.now,self.now,self.now+timedelta(hours=1)))
        self.assertEqual(await sensor_window(self.conn,self.now,self.now+timedelta(hours=2)),1)
        await verify_sensor_window(self.conn,self.now,self.now+timedelta(hours=2))
        self.assertEqual(await sensor_window(self.conn,self.now,self.now+timedelta(hours=2)),0)
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),3)
        await self.cutover()
        self.assertEqual(await self.scalar("SELECT relkind FROM pg_class WHERE oid='sensor_data'::regclass"),'v')
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),3)
        self.assertEqual(await self.scalar('SELECT count(*) FROM sensor_data'),2)
        await self.conn.execute("""INSERT INTO sensor_data(timestamp,sensor_id,value,unit,metric)
            VALUES(%s,'test',9,'C','temperature') ON CONFLICT DO NOTHING""",(self.now+timedelta(hours=1),))
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),3)

    async def test_disagreement_prevents_retirement_transfer(self):
        await self.write(1)
        await self.conn.execute("INSERT INTO sensor_data VALUES(%s,'test',2,'C','temperature')",(self.now,))
        with self.assertRaisesRegex(ValueError,'disagreement'):
            await sensor_window(self.conn,self.now,self.now+timedelta(hours=1))
        self.assertEqual(await self.scalar('SELECT value FROM readings'),1)
        self.assertEqual(await self.scalar('SELECT count(*) FROM sensor_data'),1)

    async def test_current_key_vacuum_keeps_concurrent_ingestion_locks_online(self):
        import psycopg

        await self.write(7)
        await self.cutover()
        await self.conn.execute((MIGRATIONS/'20261103_measurement_heads.sql').read_text())
        await configure_maintenance(self.conn)
        await self.conn.execute("SET lock_timeout='250ms'")
        async with (
            await psycopg.AsyncConnection.connect(**self.db,autocommit=True) as locked,
            locked.transaction(),
        ):
            await locked.execute('SELECT 1 FROM measurement_heads FOR UPDATE')
            await reclaim_operational_tables(self.conn)
        self.assertEqual(await self.scalar('SELECT value FROM latest_readings'),7)
        self.assertEqual(await self.scalar('SELECT count(*) FROM measurement_heads'),1)

    async def test_container_maintenance_has_explicit_memory_and_parallelism_limits(self):
        await self.conn.execute("SET maintenance_work_mem='1GB'")
        await self.conn.execute('SET max_parallel_maintenance_workers=2')
        await configure_maintenance(self.conn)
        self.assertEqual(await self.scalar('SHOW maintenance_work_mem'),'64MB')
        self.assertEqual(await self.scalar('SHOW work_mem'),'64MB')
        self.assertEqual(await self.scalar('SHOW max_parallel_maintenance_workers'),'0')
        self.assertEqual(await self.scalar('SHOW max_parallel_workers_per_gather'),'0')

    async def test_metadata_compaction_is_bounded_preserves_values_and_skips_empty_rows(self):
        await self.cutover()
        await self.write(7)
        mid=await self.scalar('SELECT id FROM measurement_definitions LIMIT 1')
        old=self.now-timedelta(hours=4)
        async with self.conn.transaction():
            await self.conn.execute("SET LOCAL session_replication_role='replica'")
            await self.conn.execute("""INSERT INTO readings(measurement_id,observed_at,value,provenance,revision)
                VALUES(%s,%s,3.1234567890123456789,'{"payload_sha256":"old","model":"retained","unexpected_nested":{"field":[1,2]},"Sample_Count":null}',3)""",(mid,old))
            await self.conn.execute("""INSERT INTO readings(measurement_id,observed_at,value,quality)
                VALUES(%s,%s,NULL,'invalid')""",(mid,old+timedelta(hours=2)))
        await self.conn.execute("""INSERT INTO readings(measurement_id,observed_at,value,provenance)
            VALUES(%s,%s,8,'{"sample_count":3,"issues":["retained"],"model":null}')""",(mid,old+timedelta(hours=1)))
        expected=await (await self.conn.execute("SELECT observed_at,compact_reading_details(provenance) FROM readings WHERE quality='valid' ORDER BY observed_at")).fetchall()
        before=await (await self.conn.execute("SELECT measurement_id,observed_at,value FROM readings WHERE quality='valid' ORDER BY observed_at")).fetchall()
        schema=await self.scalar('SELECT current_schema()')
        self.assertEqual(await compact_reading_chunk(self.conn,schema,'readings'),(1,1))
        self.assertEqual(await (await self.conn.execute("SELECT measurement_id,observed_at,value FROM readings WHERE quality='valid' ORDER BY observed_at")).fetchall(),before)
        self.assertEqual(await self.scalar('SELECT provenance FROM readings WHERE observed_at=%s',(old,)),{'model':'retained'})
        self.assertEqual(await (await self.conn.execute("SELECT observed_at,provenance FROM readings ORDER BY observed_at")).fetchall(),expected)
        self.assertEqual(await self.scalar('SELECT sum(revision) FROM readings'),0)
        self.assertEqual(await self.scalar("SELECT count(*) FROM readings WHERE quality='invalid'"),0)

    async def test_scheduled_retention_expires_receipts_without_archive_network_work(self):
        await self.write(7)
        await self.cutover()
        await self.conn.execute("INSERT INTO telemetry_ingest_batches(batch_id,payload_hash,committed_at) VALUES('scheduled-old','hash',NOW()-interval '30 days')")
        await self.conn.execute("SELECT core_storage_retention_job(0,'{}')")
        self.assertEqual(await self.scalar('SELECT count(*) FROM telemetry_ingest_batches'),0)
        self.assertEqual(await self.scalar('SELECT value FROM readings'),7)
        config=await self.scalar("SELECT proconfig FROM pg_proc WHERE proname='core_storage_retention_job' AND pronamespace=current_schema()::regnamespace")
        self.assertIn('max_parallel_workers_per_gather=0',config)
        self.assertIn('work_mem=64MB',config)
        if not await self.scalar("SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname='timescaledb')"):
            self.assertIsNone(await self.scalar('SELECT ensure_core_storage_retention_job()'))

    async def test_expiring_receipts_and_retry_do_not_duplicate_data(self):
        await self.cutover()
        old=self.now-timedelta(days=30)
        await self.conn.execute("INSERT INTO telemetry_ingest_batches(batch_id,payload_hash,committed_at) VALUES('old','hash',%s)",(old,))
        await self.conn.execute('SELECT maintain_core_storage()')
        self.assertEqual(await self.scalar('SELECT count(*) FROM telemetry_ingest_batches'),0)
        for _ in range(2):
            await self.conn.execute("INSERT INTO sensor_data(timestamp,sensor_id,value,unit,metric) VALUES(%s,'test',2,'C','temperature')",(self.now,))
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),1)
        self.assertEqual(await self.scalar('SELECT count(*) FROM sensor_latest'),1)
        await self.conn.execute("INSERT INTO collected_dataset_versions VALUES('test','hash',%s,'{}') ON CONFLICT DO NOTHING",(self.now,))
        self.assertEqual(await self.scalar('SELECT count(*) FROM collected_dataset_versions'),0)

    async def test_retained_receipt_foreign_keys_have_lookup_indexes(self):
        await self.cutover()
        missing=await (await self.conn.execute("""SELECT c.conrelid::regclass::text,a.attname
            FROM pg_constraint c JOIN pg_attribute a ON a.attrelid=c.conrelid AND a.attnum=c.conkey[1]
            WHERE c.contype='f' AND c.confrelid='collected_payloads'::regclass
              AND NOT EXISTS(SELECT 1 FROM pg_index i WHERE i.indrelid=c.conrelid
                AND i.indisvalid AND i.indkey[0]=c.conkey[1])""")).fetchall()
        self.assertEqual(missing,[])

    async def test_cache_expiry_is_bounded_preserves_head_and_requires_exact_coverage(self):
        import psycopg

        await self.cutover()
        await self.write(7)
        old=self.now-timedelta(days=400)
        await self.conn.execute("""INSERT INTO readings(measurement_id,observed_at,value)
            SELECT d.id,%s+i*interval '1 hour',7 FROM measurement_definitions d
            CROSS JOIN generate_series(0,5001) i WHERE d.metric='temperature'""",(old,))
        await self.conn.execute("""INSERT INTO nextbike_observations(sensor_id,metric,observed_at,value,first_fetched_at)
            SELECT 'test','temperature',%s+i*interval '1 hour',7,%s
            FROM generate_series(0,5001) i""",(old,self.now))
        await self.conn.execute("SET lock_timeout='250ms'")
        async with (
            await psycopg.AsyncConnection.connect(**self.db,autocommit=True) as locked,
            locked.transaction(),
        ):
            await locked.execute("SELECT 1 FROM nextbike_observations WHERE observed_at=%s FOR UPDATE",(old,))
            # A row in use takes a slot of the bounded batch; the next run continues.
            self.assertEqual(await self.scalar("SELECT expire_observation_cache('nextbike_observations',true)"),4999)
            self.assertEqual(await self.scalar("SELECT expire_observation_cache('nextbike_observations',true)"),1)
            self.assertEqual(await self.scalar('SELECT count(*) FROM nextbike_observations'),2)
            self.assertEqual(await self.scalar("SELECT expire_observation_cache('nextbike_observations',true)"),0)
        await self.conn.execute('SET lock_timeout=DEFAULT')
        self.assertEqual(await self.scalar("SELECT expire_observation_cache('nextbike_observations',true)"),1)
        self.assertEqual(await self.scalar('SELECT count(*) FROM nextbike_observations'),1)
        await self.conn.execute("""INSERT INTO nextbike_observations(sensor_id,metric,observed_at,value,first_fetched_at)
            VALUES('test','temperature',%s,9,%s)""",(old-timedelta(seconds=1),self.now))
        self.assertEqual(await self.scalar("SELECT expire_observation_cache('nextbike_observations',true)"),0)
        self.assertEqual(await self.scalar('SELECT count(*) FROM nextbike_observations'),2)
        result=await self.scalar('SELECT maintain_core_storage()')
        self.assertIn('expired_smartcity_cache',result)
        self.assertIn('expired_nextbike_cache',result)

    async def test_smartcity_expiry_keeps_one_current_cache_row_per_metric(self):
        await self.cutover()
        old=self.now-timedelta(days=30)
        await self.conn.execute("""INSERT INTO smartcity_sources(sensor_id,tenant,entity_id,entity_type,source_url,source_name,last_fetched_at)
            VALUES('test','fixture','fixture','Sensor','https://example.org','Fixture',%s)""",(self.now,))
        await self.conn.execute("INSERT INTO smartcity_metrics VALUES('test','temperature','temperature','C')")
        for stamp,value in [(old,7),(old+timedelta(hours=1),8)]:
            await self.conn.execute("""SELECT write_measurement('sensor:test','temperature','C','test','observed',
                '{}',%s,%s,%s)""",(stamp,value,self.now))
            await self.conn.execute("""INSERT INTO smartcity_observations(sensor_id,metric,observed_at,value,payload_hash,first_fetched_at,last_fetched_at,query_ids)
                VALUES('test','temperature',%s,%s,'fixture',%s,%s,ARRAY['fixture'])""",(stamp,value,self.now,self.now))
        result=await self.scalar('SELECT maintain_core_storage()')
        self.assertEqual(result['expired_smartcity_cache'],1)
        self.assertEqual(await self.scalar('SELECT value FROM smartcity_observations'),8)
        self.assertEqual((await self.scalar('SELECT maintain_core_storage()'))['expired_smartcity_cache'],0)

    async def test_smartcity_collector_does_not_recreate_expired_cache_rows(self):
        from dataclasses import replace
        from importlib.util import module_from_spec, spec_from_file_location

        modules={}
        for name in ('normalize','storage'):
            spec=spec_from_file_location(f'core_test_smartcity_{name}',
                Path(__file__).resolve().parents[3]/f'smartcity-collector/{name}.py')
            modules[name]=module_from_spec(spec)
            spec.loader.exec_module(modules[name])
        ingest=modules['storage'].ingest
        await self.cutover()
        now=datetime.now(UTC)
        item=modules['normalize'].Observation('fixture','urn:test','WeatherObserved','temperature',
            'temperature','°C',12.3,now-timedelta(days=30),now,None,'Fixture',None,None,
            'https://example.org/dashboards/one',{'q'})
        head=replace(item,observed_at=now-timedelta(days=29),value=13.0)
        self.assertEqual((await ingest(self.conn,[item,head]))['inserted'],2)
        self.assertEqual(await self.scalar("SELECT expire_observation_cache('smartcity_observations',true)"),1)
        memo={}
        counts=await ingest(self.conn,[replace(item,fetched_at=now+timedelta(minutes=1)),head],archived=memo)
        self.assertEqual((counts['archived'],counts['duplicate'],counts['inserted']),(1,1,0))
        self.assertEqual(await self.scalar('SELECT count(*) FROM smartcity_observations'),1)
        self.assertEqual(await self.scalar("SELECT expire_observation_cache('smartcity_observations',true)"),0)
        # A real change of the expired value still reaches the readings.
        changed=replace(item,value=14.5,fetched_at=now+timedelta(minutes=2))
        self.assertEqual((await ingest(self.conn,[changed,head],archived=memo))['revised'],1)
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),2)
        self.assertEqual(await self.scalar('SELECT min(value) FROM readings'),13)
        self.assertEqual(await self.scalar('SELECT max(value) FROM readings'),14.5)
        self.assertEqual(await self.scalar("SELECT expire_observation_cache('smartcity_observations',true)"),1)
        counts=await ingest(self.conn,[replace(changed,fetched_at=now+timedelta(minutes=3)),head])
        self.assertEqual((counts['archived'],counts['inserted'],counts['revised']),(1,0,0))

    async def test_unchanged_compatibility_update_keeps_native_row_untouched(self):
        await self.write(1)
        await self.cutover()
        await self.conn.execute("""CREATE FUNCTION pg_temp.reject_redundant_update() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN RAISE EXCEPTION 'Physical update attempted'; END $$;
            CREATE TRIGGER reject_redundant_update BEFORE UPDATE ON readings
            FOR EACH ROW EXECUTE FUNCTION pg_temp.reject_redundant_update()""")
        result=await self.conn.execute("UPDATE sensor_data SET value=1 WHERE sensor_id='test' AND timestamp=%s",(self.now,))
        self.assertEqual(result.rowcount,1)
        self.assertEqual(await self.scalar('SELECT value FROM readings'),1)
        with self.assertRaisesRegex(RaiseException,'Physical update attempted'):
            await self.conn.execute("UPDATE sensor_data SET value=2 WHERE sensor_id='test' AND timestamp=%s",(self.now,))

    async def test_civic_dashboard_reuses_native_counter_without_deleting_it(self):
        from importlib.util import module_from_spec, spec_from_file_location

        spec=spec_from_file_location('core_test_civic_measurements',Path(__file__).resolve().parents[3]/'registry-sync-worker/civic_measurements.py')
        civic=module_from_spec(spec)
        spec.loader.exec_module(civic)
        await self.conn.execute("INSERT INTO entities(id,name,entity_type) VALUES('civic:maengelmelder:region','Region','civic_area')")
        await self.conn.execute("""SELECT write_measurement('civic:maengelmelder:region','reported_items','reports',
            'maengelmelder-ried','reported','{"coverage":"worms-darmstadt"}',%s,3,%s,'{}',
            'valid',NULL,NULL,'state')""",(self.now,self.now))
        await self.cutover()
        for _ in range(2):
            await civic.write_dashboard_snapshot(self.conn,sensor_id='civic-maengelmelder-ried',
                name='Reports',description='Reports in region',readings=[('reported_items',3,'reports')],timestamp=self.now)
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),1)
        self.assertEqual(await self.scalar("SELECT entity_id FROM measurement_definitions"),'civic:maengelmelder:region')
        self.assertEqual(await self.scalar("SELECT value FROM sensor_data WHERE sensor_id='civic-maengelmelder-ried'"),3)
        self.assertEqual(await self.scalar("SELECT value FROM sensor_latest WHERE sensor_id='civic-maengelmelder-ried'"),3)
        # Republishing the dashboard station also republishes its canonical entity.
        await self.conn.execute("""UPDATE sensor_metadata SET is_hidden=TRUE WHERE id='civic-maengelmelder-ried';
            INSERT INTO entities(id,name,entity_type,is_hidden) VALUES('sensor:civic-maengelmelder-ried','Reports','sensor',TRUE)
            ON CONFLICT(id) DO UPDATE SET is_hidden=TRUE""")
        await civic.write_dashboard_snapshot(self.conn,sensor_id='civic-maengelmelder-ried',
            name='Reports',description='Reports in region',readings=[('reported_items',3,'reports')],timestamp=self.now)
        self.assertFalse(await self.scalar("SELECT is_hidden FROM entities WHERE id='sensor:civic-maengelmelder-ried'"))
        self.assertFalse(await self.scalar("SELECT is_hidden FROM sensor_metadata WHERE id='civic-maengelmelder-ried'"))

    async def test_movement_writes_only_core_and_current_entity_context(self):
        await self.cutover()
        data={'entity_id':'bus-one','timestamp':self.now.isoformat(),'kind':'bus',
            'basis':'schedule_prediction','source_id':'schedule','latitude':49.5,'longitude':8.4,
            'payload_sha256':'a'*64,'model_version':'one',
            'metadata':{'line':'42','speed_kmh':21,'delay_seconds':30}}
        for _ in range(2):
            await self.conn.execute('SELECT write_movement_position(%s)',(Jsonb(data),))
        self.assertEqual(await self.scalar("SELECT count(*) FROM readings"),4)
        self.assertEqual(await self.scalar("SELECT count(*) FROM readings WHERE provenance<>'{}'"),0)
        self.assertEqual(await self.scalar("SELECT metadata->>'line' FROM entities WHERE id='movement:bus-one'"),'42')
        self.assertIsNone(await self.scalar("SELECT to_regclass('movement_contexts')"))
        self.assertEqual(await self.scalar('SELECT count(*) FROM movement_positions'),1)
        self.assertEqual(await self.scalar("SELECT (metadata->>'speed_kmh')::numeric FROM movement_positions"),21)
        await self.conn.execute("""INSERT INTO movement_positions(timestamp,entity_id,kind,latitude,longitude,basis,source_id,payload_sha256,metadata)
            VALUES(%s,'bus-one','bus',49.5,8.4,'schedule_prediction','schedule',NULL,'{"line":"42","speed_kmh":21,"delay_seconds":30}')
            ON CONFLICT DO NOTHING RETURNING entity_id""",(self.now,))
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),4)

    async def test_publication_replay_preserves_exact_decimals_and_current_accepted_value(self):
        await self.conn.execute("INSERT INTO collected_payloads(sha256,content_type) VALUES(%s,'application/json')",('a'*64,))
        data='[{"id":"gauge","name":"Gauge","water_body":"Rhine","source_station_id":"42","latitude":49.1,"longitude":8.1,"current_level_m":1.1234567890123456789012345,"updated_at":"2026-11-02T00:00:00Z"}]'
        await self.conn.execute("""INSERT INTO collected_datasets(dataset,source_id,source_url,source_updated_at,fetched_at,expires_at,payload_sha256,data)
            VALUES('environment/flood/gauges','environment-pegel','https://example.org',%s,%s,%s,%s,%s::jsonb)""",
            (self.now,self.now,self.now+timedelta(days=1),'a'*64,data))
        await self.conn.execute("""INSERT INTO collected_dataset_versions(dataset,payload_sha256,source_updated_at,data)
            VALUES('environment/flood/gauges',%s,%s,%s::jsonb)""",('a'*64,self.now-timedelta(hours=1),data.replace('1.1234567890123456789012345','1.0')))
        await transfer_publications(self.conn)
        self.assertEqual(await self.scalar("SELECT r.value::text FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.metric='water_level'"),'1.1234567890123456789012345')
        self.assertTrue(await self.scalar("SELECT d.data=read_gauge_publication(d.dataset) FROM collected_datasets d WHERE dataset='environment/flood/gauges'"))
        self.assertEqual(await self.scalar('SELECT count(*) FROM reading_revisions'),0)

    async def test_timescale_compression_preserves_values_and_allows_corrections(self):
        if not await self.scalar("SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname='timescaledb')"):
            self.skipTest('Timescale compression is covered by the dedicated CI database')
        await self.write(1)
        await self.cutover()
        await self.conn.execute((MIGRATIONS/'20261103_measurement_heads.sql').read_text())
        await self.conn.execute("SELECT compress_chunk(chunk) FROM show_chunks('readings') AS c(chunk)")
        self.assertEqual(await self.scalar('SELECT value FROM readings'),1)
        await self.write(2)
        self.assertEqual(await self.scalar('SELECT value FROM readings'),2)
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),1)
        self.assertEqual(await self.scalar('SELECT count(*) FROM reading_revisions'),0)

    async def test_response_hashes_do_not_create_duplicate_measurements(self):
        from unittest.mock import patch

        from normalize_snapshot_identity import normalize

        await self.cutover()
        await self.conn.execute((MIGRATIONS/'20261103_measurement_heads.sql').read_text())
        for i in (1,2):
            digest=str(i)*64
            await self.conn.execute("INSERT INTO collected_payloads(sha256,content_type) VALUES(%s,'application/json')",(digest,))
            await self.conn.execute("""INSERT INTO collection_attempts(source_id,payload_sha256,status,received_at)
                VALUES('test',%s,'success',%s)""",(digest,self.now+timedelta(minutes=i)))
            await self.conn.execute("""SELECT write_measurement('sensor:test','temperature','C','test','observed',
                %s,%s,%s,%s)""",(Jsonb({'snapshot_sha256':digest}),self.now,i,self.now+timedelta(minutes=i)))
        with patch('normalize_snapshot_identity.MIGRATIONS',MIGRATIONS):
            await normalize(self.conn)
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),1)
        self.assertEqual(await self.scalar('SELECT value FROM readings'),2)
        self.assertEqual(await self.scalar('SELECT value FROM latest_readings'),2)
        self.assertEqual(await self.scalar('SELECT count(*) FROM measurement_heads'),1)
        self.assertEqual(await self.scalar("SELECT count(*) FROM measurement_definitions WHERE dimensions ? 'snapshot_sha256'"),0)
        self.assertTrue(await self.scalar("SELECT current_snapshot_matches(measurement_id,observed_at,'unused') FROM readings"))
        await self.conn.execute("""SELECT write_measurement('sensor:test','temperature','C','test','observed',
            %s,%s,3,%s)""",(Jsonb({'snapshot_sha256':'3'*64}),self.now,self.now+timedelta(minutes=3)))
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),1)
        self.assertEqual(await self.scalar('SELECT value FROM readings'),3)
        with patch('normalize_snapshot_identity.MIGRATIONS',MIGRATIONS):
            await normalize(self.conn)
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),1)

    async def test_current_snapshot_keys_track_unchanged_values_without_copying_history(self):
        await self.cutover()
        await self.conn.execute((MIGRATIONS/'20261103_snapshot_identity.sql').read_text())
        for batch,times in [(1,[0,1]),(2,[0,2])]:
            digest=str(batch)*64
            await self.conn.execute("INSERT INTO collected_payloads(sha256,content_type) VALUES(%s,'application/json')",(digest,))
            attempt=await self.scalar("""INSERT INTO collection_attempts(source_id,payload_sha256,status,http_status)
                VALUES('environment-pollen-cams',%s,'success',200) RETURNING id""",(digest,))
            async with self.conn.transaction():
                for hour in times:
                    await self.conn.execute("""SELECT write_environment_measurement('sensor:test','pollen','grains/m3',
                        'environment-pollen-cams','model',%s,%s,1,%s,%s)""",
                        (Jsonb({'species':'grass','snapshot_sha256':digest}),self.now+timedelta(hours=hour),attempt,
                         Jsonb({'license':'CC0','spatial_reference':'EPSG:4326','model':'test-model'})))
        self.assertEqual(await self.scalar('SELECT count(*) FROM measurement_definitions'),1)
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),3)
        self.assertEqual(await self.scalar("SELECT count(*) FROM readings WHERE current_snapshot_matches(measurement_id,observed_at,'ignored')"),2)
        self.assertEqual(await self.scalar("SELECT count(*) FROM measurement_definitions WHERE dimensions ? 'snapshot_sha256'"),0)

    async def test_latest_values_are_read_from_core_without_numeric_cache_copy(self):
        await self.write(1)
        await self.cutover()
        await self.conn.execute((MIGRATIONS/'20261103_measurement_heads.sql').read_text())
        self.assertEqual(await self.scalar("SELECT relkind FROM pg_class WHERE oid='latest_readings'::regclass"),'v')
        self.assertEqual(await self.scalar('SELECT value FROM latest_readings'),1)
        self.assertEqual(await self.scalar('SELECT count(*) FROM measurement_heads'),1)
        await self.write(2)
        self.assertEqual(await self.scalar('SELECT value FROM latest_readings'),2)
        self.assertEqual(await self.scalar('SELECT count(*) FROM measurement_heads'),1)
        self.assertIsNone(await self.scalar("SELECT to_regclass('retired_latest_readings_cache')"))
        await self.conn.execute('DELETE FROM readings')
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),0)
        self.assertEqual(await self.scalar('SELECT count(*) FROM measurement_heads'),0)
        await self.write(3)
        self.assertEqual(await self.scalar('SELECT value FROM latest_readings'),3)
        await self.conn.execute((MIGRATIONS/'20261103_measurement_heads.sql').read_text())
        self.assertEqual(await self.scalar('SELECT value FROM latest_readings'),3)

    async def test_inventory_coordinates_keep_exact_values_with_lightweight_context(self):
        await self.conn.execute("INSERT INTO collected_payloads(sha256,content_type) VALUES(%s,'application/json')",('a'*64,))
        data='[{"id":"one","latitude":49.123456789012345678901,"longitude":8.1,"description":"Original"}]'
        await self.conn.execute("""INSERT INTO collected_datasets(dataset,source_id,source_url,source_updated_at,fetched_at,expires_at,payload_sha256,data)
            VALUES('waste/address-inventory','inventory-test','https://example.org',%s,%s,%s,%s,%s::jsonb)""",
            (self.now,self.now,self.now+timedelta(days=1),'a'*64,data))
        await self.conn.execute("SELECT mirror_coordinate_publication(d) FROM collected_datasets d WHERE dataset='waste/address-inventory'")
        self.assertTrue(await self.scalar("SELECT d.data=read_coordinate_publication(d.dataset) FROM collected_datasets d WHERE dataset='waste/address-inventory'"))
        self.assertEqual(await self.scalar("SELECT value::text FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.metric='latitude'"),'49.123456789012345678901')
        await self.conn.execute("UPDATE collected_datasets SET source_updated_at=source_updated_at+interval '1 hour'")
        await self.conn.execute("SELECT mirror_coordinate_publication(d) FROM collected_datasets d WHERE dataset='waste/address-inventory'")
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),2)

    async def test_waste_calendar_resolves_each_address_once_and_restores_exactly(self):
        async def publish():
            await self.conn.execute("SELECT mirror_coordinate_publication(d) FROM collected_datasets d WHERE dataset='waste/calendar'")
            cells=await (await self.conn.execute("SELECT path,measurement_id,observed_at FROM measurement_publication_cells ORDER BY path")).fetchall()
            return cells,await self.scalar("SELECT template FROM measurement_publications WHERE dataset='waste/calendar'")
        await self.cutover()
        await self.conn.execute("INSERT INTO collected_payloads(sha256,content_type) VALUES(%s,'application/json')",('a'*64,))
        data=[{'date':f'2026-12-{day:02}','municipality':'Biblis','street':street,'house_number':'1',
               'latitude':latitude,'longitude':8.1,'fraction':'Papier'}
              for day in range(1,8) for street,latitude in (('A',49.123456789),('B',None))]
        await self.conn.execute("""INSERT INTO collected_datasets(dataset,source_id,source_url,source_updated_at,fetched_at,expires_at,payload_sha256,data)
            VALUES('waste/calendar','zakb-calendar','https://example.org',%s,%s,%s,%s,%s)""",
            (self.now,self.now,self.now+timedelta(days=1),'a'*64,Jsonb(data)))
        expected=await publish()
        await self.conn.execute((MIGRATIONS/'20261203_waste_calendar_coordinates.sql').read_text())
        self.assertEqual(await publish(),expected)
        self.assertEqual(len(expected[0]),28)
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),4)
        self.assertTrue(await self.scalar("SELECT d.data=read_coordinate_publication(d.dataset) FROM collected_datasets d WHERE dataset='waste/calendar'"))

    async def test_ship_heading_and_navigation_state_remain_numeric_measurements(self):
        await self.cutover()
        data={'entity_id':'ship-one','timestamp':self.now.isoformat(),'kind':'ship','basis':'observed',
            'source_id':'ais','latitude':49.5,'longitude':8.4,
            'metadata':{'heading_deg':120,'navigation_status':3,'name':'Ship','realtime_input_sha256':'a'*64}}
        await self.conn.execute('SELECT write_movement_position(%s)',(Jsonb(data),))
        self.assertEqual(await self.scalar("SELECT value FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.metric='heading'"),120)
        self.assertEqual(await self.scalar("SELECT value FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.metric='navigation_status'"),3)
        self.assertEqual(await self.scalar("SELECT semantics FROM measurement_definitions WHERE metric='navigation_status'"),'state')
        self.assertEqual(await self.scalar("SELECT (metadata->>'heading_deg')::numeric FROM movement_positions"),120)
        metadata=await self.scalar("SELECT metadata FROM entities WHERE id='movement:ship-one'")
        self.assertNotIn('heading_deg',metadata)
        self.assertNotIn('navigation_status',metadata)
        self.assertNotIn('realtime_input_sha256',metadata)

    async def test_movement_retirement_checks_heading_and_navigation_too(self):
        await self.conn.execute("INSERT INTO collected_payloads(sha256,content_type) VALUES(%s,'application/json')",('a'*64,))
        await self.conn.execute("""INSERT INTO movement_positions(timestamp,entity_id,kind,latitude,longitude,basis,source_id,payload_sha256,metadata)
            VALUES(%s,'ship-one','ship',49.5,8.4,'observed','ais',%s,'{"heading_deg":120,"navigation_status":3}')""",(self.now,'a'*64))
        await self.conn.execute("SELECT backfill_measurement_window('movements',%s,%s)",(self.now,self.now+timedelta(minutes=15)))
        await verify_movement_window(self.conn,self.now,self.now+timedelta(minutes=15))
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),4)
        await self.conn.execute("DELETE FROM readings WHERE measurement_id IN(SELECT id FROM measurement_definitions WHERE metric='navigation_status')")
        with self.assertRaisesRegex(ValueError,'navigation_status'):
            await verify_movement_window(self.conn,self.now,self.now+timedelta(minutes=15))

    async def test_movement_proof_accepts_only_documented_superseded_values(self):
        await self.conn.execute("INSERT INTO collected_payloads(sha256,content_type) VALUES(%s,'application/json')",('a'*64,))
        await self.conn.execute("""INSERT INTO movement_positions(timestamp,entity_id,kind,latitude,longitude,basis,source_id,payload_sha256,metadata)
            VALUES(%s,'bus-one','bus',49.5,8.4,'schedule_prediction','vrn',%s,'{"delay_seconds":174}')""",(self.now,'a'*64))
        await self.conn.execute("SELECT backfill_measurement_window('movements',%s,%s)",(self.now,self.now+timedelta(minutes=15)))
        await self.conn.execute("UPDATE readings SET value=0 WHERE measurement_id IN(SELECT id FROM measurement_definitions WHERE metric='delay')")
        with self.assertRaisesRegex(ValueError,'delay'):
            await verify_movement_window(self.conn,self.now,self.now+timedelta(minutes=15))
        await self.conn.execute("""INSERT INTO reading_revisions(measurement_id,observed_at,revision,previous_record,replaced_at)
            SELECT measurement_id,observed_at,1,'{"value":174,"quality":"valid"}',collected_at
            FROM readings WHERE measurement_id IN(SELECT id FROM measurement_definitions WHERE metric='delay')""")
        await verify_movement_window(self.conn,self.now,self.now+timedelta(minutes=15))
        self.assertEqual(await self.scalar("SELECT value FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.metric='delay'"),0)
        await self.conn.execute("UPDATE reading_revisions SET previous_record=%s",(Jsonb({'value':173,'quality':'valid'}),))
        with self.assertRaisesRegex(ValueError,'delay'):
            await verify_movement_window(self.conn,self.now,self.now+timedelta(minutes=15))

    async def test_traffic_quantities_use_core_without_history_copy(self):
        from unittest.mock import patch

        await self.cutover()
        await self.conn.execute("""INSERT INTO traffic_corridor_snapshots VALUES
            (%s,'corridor:A5','A5','congestion',120,2,700,'reported')""",(self.now,))
        with patch('consolidate_core_storage.MIGRATIONS',MIGRATIONS):
            await consolidate_traffic(self.conn)
        self.assertEqual(await self.scalar("SELECT relkind FROM pg_class WHERE oid='traffic_corridor_snapshots'::regclass"),'v')
        row=await (await self.conn.execute('SELECT status,delay_seconds,active_incidents_count,max_length_meters,delay_kind FROM traffic_corridor_snapshots')).fetchone()
        self.assertEqual(row,('congestion',120,2,700,'reported'))
        await self.conn.execute("""INSERT INTO traffic_corridor_snapshots VALUES
            (%s,'corridor:A5','A5','clear',0,0,0,'unknown')""",(self.now+timedelta(minutes=15),))
        self.assertEqual(await self.scalar('SELECT count(*) FROM traffic_corridor_snapshots'),2)
        self.assertEqual(await self.scalar("SELECT count(*) FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.metric='delay'"),1)

    async def test_batch_sensor_transfer_validates_bounds_before_inserting(self):
        await self.conn.execute("INSERT INTO sensor_data VALUES(%s,'test',100,'degrees','latitude')",(self.now,))
        with self.assertRaisesRegex(ValueError,'Invalid historical'):
            await sensor_window(self.conn,self.now,self.now+timedelta(minutes=15))
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),0)
        self.assertEqual(await self.scalar("SHOW session_replication_role"),'origin')

    async def test_window_cache_expires_only_after_exact_core_coverage(self):
        await self.conn.execute((MIGRATIONS/'20261020_sensor_window_statistics.sql').read_text())
        await self.cutover()
        old=self.now-timedelta(days=30)
        start=old-timedelta(minutes=15)
        await self.conn.execute("""INSERT INTO sensor_measurement_windows
            VALUES('test',%s,%s,900,'event-one')""",(old,start))
        await self.conn.execute("INSERT INTO sensor_window_metrics VALUES('test',%s,'temperature','C',1,2,3,4)",(old,))
        for statistic,value in [('min',1),('mean',2)]:
            await self.conn.execute("""SELECT write_measurement('sensor:test','temperature','C','ttn:test','observed',
                %s,%s,%s,%s,'{"sample_count":4}','valid',%s,%s,'interval_statistic')""",
                (Jsonb({'statistic':statistic}),old,value,self.now,start,old))
        await self.conn.execute('SELECT maintain_core_storage()')
        self.assertEqual(await self.scalar('SELECT count(*) FROM sensor_measurement_windows'),1)
        await self.conn.execute("""SELECT write_measurement('sensor:test','temperature','C','ttn:test','observed',
            '{"statistic":"max"}',%s,3,%s,'{"sample_count":4}','valid',%s,%s,'interval_statistic')""",(old,self.now,start,old))
        await self.conn.execute('SELECT maintain_core_storage()')
        self.assertEqual(await self.scalar('SELECT count(*) FROM sensor_measurement_windows'),0)
        self.assertEqual(await self.scalar('SELECT count(*) FROM sensor_window_metrics'),0)
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),3)

    async def test_only_unresolvable_weather_keys_are_secured_outside_database(self):
        import gzip
        import tempfile

        from quarantine_ambiguous_weather import quarantine

        await self.conn.execute("INSERT INTO sensor_metadata(id,friendly_name) VALUES('weather-dwd-ried','Weather')")
        await self.conn.execute("""INSERT INTO sensor_data VALUES(%s,'weather-dwd-ried',6.5,'C','temperature'),
            (%s,'weather-dwd-ried',6.6,'C','temperature'),(%s,'test',2,'C','temperature')""",(self.now,self.now,self.now))
        later=self.now+timedelta(minutes=15)
        await self.conn.execute("INSERT INTO entities(id,name,entity_type) VALUES('sensor:weather-dwd-ried','Weather','weather_model')")
        await self.conn.execute("""SELECT write_measurement('sensor:weather-dwd-ried','temperature','C',
            'environment-weather','model','{}',%s,7,%s)""",(later,later))
        await self.conn.execute("""INSERT INTO sensor_data VALUES(%s,'weather-dwd-ried',7,'C','temperature'),
            (%s,'weather-dwd-ried',8,'C','temperature')""",(later,later))
        with tempfile.TemporaryDirectory() as directory:
            result=await quarantine(self.conn,directory)
            self.assertEqual(result['quarantined_keys'],1)
            self.assertEqual(result['quarantined_rows'],2)
            self.assertTrue(gzip.decompress(Path(result['backup']).read_bytes()).startswith(b'PGCOPY'))
            self.assertEqual(await self.scalar('SELECT count(*) FROM sensor_data'),3)
            self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),1)
            self.assertEqual((await quarantine(self.conn,directory))['quarantined_rows'],0)

    async def test_distinct_physical_channel_values_are_not_legacy_conflicts(self):
        await self.write(7,channel='one')
        await self.write(8,channel='two')
        await self.conn.execute("""INSERT INTO sensor_data VALUES(%s,'test',7,'C','temperature'),
            (%s,'test',8,'C','temperature')""",(self.now,self.now))
        self.assertEqual(await sensor_window(self.conn,self.now,self.now+timedelta(minutes=15)),0)
        await verify_sensor_window(self.conn,self.now,self.now+timedelta(minutes=15))
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),2)

    async def test_movement_windows_split_by_scalar_count_without_sampling(self):
        from unittest.mock import patch

        await self.conn.execute("INSERT INTO collected_payloads(sha256,content_type) VALUES(%s,'application/json')",('a'*64,))
        for i in (0,1):
            await self.conn.execute("""INSERT INTO movement_positions(timestamp,entity_id,kind,latitude,longitude,basis,source_id,payload_sha256,metadata)
                VALUES(%s,%s,'bus',49.5,8.4,'observed','gps',%s,'{"speed_kmh":20}')""",
                (self.now+timedelta(minutes=30*i),'bus-'+str(i),'a'*64))
        with patch('consolidate_core_storage.MAX_TRANSFER_VALUES',5):
            spans=[span async for span in windows(self.conn,'movements')]
        self.assertEqual(len(spans),2)
        for i in (0,1):
            time=self.now+timedelta(minutes=30*i)
            self.assertEqual(sum(start<=time<end for start,end in spans),1)

    async def test_retirement_checks_coverage_atomically_in_bounded_windows(self):
        from unittest.mock import patch

        await self.write(1)
        await self.conn.execute("INSERT INTO sensor_data VALUES(%s,'test',2,'C','temperature')",(self.now,))
        with patch('consolidate_core_storage.MIGRATIONS',MIGRATIONS):
            with self.assertRaisesRegex(ValueError,'Native/legacy disagreement'):
                await retire(self.conn)
            self.assertEqual(await self.scalar("SELECT relkind FROM pg_class WHERE oid='sensor_data'::regclass"),'r')
            await self.conn.execute('UPDATE sensor_data SET value=1')
            await retire(self.conn)
            await retire(self.conn)
            await transfer(self.conn)
        self.assertEqual(await self.scalar("SELECT relkind FROM pg_class WHERE oid='sensor_data'::regclass"),'v')
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),1)

    async def test_bulk_float_conversion_remains_exact_with_short_client_format(self):
        await self.conn.execute('SET extra_float_digits=0')
        await self.conn.execute("INSERT INTO collected_payloads(sha256,content_type) VALUES(%s,'application/json')",('a'*64,))
        await self.conn.execute("""INSERT INTO movement_positions(timestamp,entity_id,kind,latitude,longitude,basis,source_id,payload_sha256,metadata)
            VALUES(%s,'precise','ship',49.123456789012344,8.123456789012346,'observed','gps',%s,'{}')""",(self.now,'a'*64))
        expected=await self.scalar("SELECT legacy_numeric(latitude) FROM movement_positions WHERE entity_id='precise'")
        await self.conn.execute("SELECT backfill_measurement_window('movements',%s,%s)",(self.now,self.now+timedelta(hours=1)))
        await verify_movement_window(self.conn,self.now,self.now+timedelta(hours=1))
        self.assertEqual(await self.scalar("SELECT value FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.metric='latitude'"),expected)
        self.assertEqual(await self.scalar('SHOW extra_float_digits'),'0')
        await self.conn.execute("INSERT INTO sensor_data VALUES(%s,'test',1.2345678901234567,'C','temperature')",(self.now,))
        expected=await self.scalar("SELECT legacy_numeric(value) FROM sensor_data")
        await sensor_window(self.conn,self.now,self.now+timedelta(hours=1))
        await verify_sensor_window(self.conn,self.now,self.now+timedelta(hours=1))
        self.assertEqual(await self.scalar("SELECT value FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.metric='temperature'"),expected)
        self.assertEqual(await self.scalar('SHOW extra_float_digits'),'0')

    async def test_retirement_recovers_late_values_behind_transfer_checkpoint(self):
        from unittest.mock import patch

        await self.conn.execute("INSERT INTO sensor_data VALUES(%s,'test',2,'C','temperature')",(self.now,))
        await sensor_window(self.conn,self.now,self.now+timedelta(hours=1))
        await self.conn.execute("INSERT INTO sensor_data VALUES(%s,'test',3,'C','temperature')",(self.now+timedelta(minutes=5),))
        await self.conn.execute("INSERT INTO collected_payloads(sha256,content_type) VALUES(%s,'application/json')",('a'*64,))
        for hour in (0,2):
            await self.conn.execute("""INSERT INTO movement_positions(timestamp,entity_id,kind,latitude,longitude,basis,source_id,payload_sha256,metadata)
                VALUES(%s,'late-ship','ship',49.5,8.4,'observed','gps',%s,'{}')""",(self.now+timedelta(hours=hour),'a'*64))
        with patch('consolidate_core_storage.MIGRATIONS',MIGRATIONS):
            await retire(self.conn)
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),6)
        self.assertEqual(await self.scalar("SELECT count(*) FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.entity_id='movement:late-ship'"),4)
        self.assertEqual(await self.scalar("SELECT relkind FROM pg_class WHERE oid='sensor_data'::regclass"),'v')

    async def ttn_sensor(self):
        """Legacy-only October history plus one TTN window already written canonically."""
        await self.conn.execute("INSERT INTO sensor_metadata(id,friendly_name,is_hidden) VALUES('ttn-rak','RAK',FALSE)")
        # The TTN writer creates new canonical devices hidden.
        await self.conn.execute("INSERT INTO entities(id,name,entity_type,is_hidden) VALUES('sensor:ttn-rak','rak','sensor',TRUE)")
        oct10,oct25=datetime(2026,10,10,12,tzinfo=UTC),datetime(2026,10,25,12,tzinfo=UTC)
        await self.conn.execute("""INSERT INTO sensor_data(timestamp,sensor_id,value,unit,metric) VALUES
            (%s,'ttn-rak',17.7,'°C','temperature'),(%s,'ttn-rak',17.7,'°C','temperature'),
            (%s,'ttn-rak',63.16,'%%','humidity'),(%s,'ttn-rak',20.15,'°C','temperature')""",
            (oct10,oct10,oct10+timedelta(minutes=5),oct25))
        for statistic,value in (('min','19.0'),('mean','20.15'),('max','21.0')):
            await self.conn.execute("""SELECT write_measurement('sensor:ttn-rak','temperature','°C','ttn:app','observed',
                %s,%s,%s::numeric,%s,'{}','valid',%s,%s,'interval_statistic')""",
                (Jsonb({'statistic':statistic}),oct25,value,oct25,oct25-timedelta(minutes=5),oct25))
        return datetime(2026,10,1,tzinfo=UTC),datetime(2026,11,1,tzinfo=UTC)

    async def test_sensor_history_transfer_dry_run_apply_and_retired_view_keep_raw_values(self):
        from transfer_sensor_history import run

        start,end=await self.ttn_sensor()
        raw="SELECT timestamp,value FROM sensor_data WHERE sensor_id='ttn-rak' AND metric=%s ORDER BY timestamp"
        hourly="""SELECT date_trunc('hour',timestamp),avg(value),min(value),max(value),count(*) FROM sensor_data
            WHERE sensor_id='ttn-rak' GROUP BY 1,metric ORDER BY 1,metric"""
        legacy=[await (await self.conn.execute(raw,(metric,))).fetchall() for metric in ('temperature','humidity')]
        legacy_hourly=await (await self.conn.execute(hourly)).fetchall()
        self.assertEqual(len(legacy[0]),3)
        readings=await self.scalar('SELECT count(*) FROM readings')
        plan=await run(self.conn,'ttn-rak',start,end)
        self.assertEqual(plan['before']['totals'],{'covered':1,'missing':2})
        self.assertEqual((plan['would_insert'],plan['would_stop']),(2,False))
        self.assertTrue(plan['visibility']['canonical_entity_hidden'])
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),readings)
        result=await run(self.conn,'ttn-rak',start,end,apply=True,sync_visibility=True)
        self.assertEqual((result['inserted'],result['after']['totals']),(2,{'covered':3}))
        self.assertFalse(result['visibility_after']['canonical_entity_hidden'])
        self.assertEqual((await run(self.conn,'ttn-rak',start,end,apply=True))['inserted'],0)
        self.assertEqual(await self.scalar("""SELECT value FROM readings r JOIN measurement_definitions d ON d.id=r.measurement_id
            WHERE d.source_id='legacy-sensor:ttn-rak' AND d.metric='humidity'"""),Decimal('63.16'))
        await verify_sensor_window(self.conn,start,end)
        await self.cutover()
        # Raw and aggregate reads now come from the canonical view: same values, TTN mean not max.
        self.assertEqual([await (await self.conn.execute(raw,(metric,))).fetchall() for metric in ('temperature','humidity')],
                         [legacy[0][:1]+legacy[0][2:],legacy[1]])
        self.assertEqual(await (await self.conn.execute(hourly)).fetchall(),
                         [row if row[4]==1 else (*row[:4],1) for row in legacy_hourly])
        with self.assertRaisesRegex(RuntimeError,'no legacy store'):
            await run(self.conn,'ttn-rak',start,end)

    async def test_sensor_history_transfer_stops_on_conflicts_without_writing(self):
        from transfer_sensor_history import run

        start,end=await self.ttn_sensor()
        await self.conn.execute("INSERT INTO sensor_data VALUES(%s,'ttn-rak',18.1,'°C','temperature')",
                                (datetime(2026,10,10,12,tzinfo=UTC),))
        readings=await self.scalar('SELECT count(*) FROM readings')
        plan=await run(self.conn,'ttn-rak',start,end)
        self.assertTrue(plan['would_stop'])
        self.assertEqual(plan['before']['blocking_samples'][0]['status'],'conflicting')
        with self.assertRaisesRegex(RuntimeError,'Review required'):
            await run(self.conn,'ttn-rak',start,end,apply=True,sync_visibility=True)
        self.assertEqual(await self.scalar('SELECT count(*) FROM readings'),readings)
        self.assertTrue(await self.scalar("SELECT is_hidden FROM entities WHERE id='sensor:ttn-rak'"))
        await self.conn.execute("UPDATE sensor_data SET value=20.0 WHERE sensor_id='ttn-rak' AND timestamp=%s",
                                (datetime(2026,10,25,12,tzinfo=UTC),))
        await self.conn.execute("DELETE FROM sensor_data WHERE value=18.1")
        plan=await run(self.conn,'ttn-rak',start,end)
        self.assertEqual(plan['before']['totals'].get('disagreeing'),1)


class RetentionRunnerTests(unittest.IsolatedAsyncioTestCase):
    async def test_live_expiry_does_not_keep_bulk_runner_alive(self):
        cursor=SimpleNamespace(fetchone=AsyncMock(return_value=({'expired_batch_receipts':7,'expired_attempts':2},)))
        conn=SimpleNamespace(execute=AsyncMock(return_value=cursor))
        with patch('builtins.print'):
            await maintain(conn)
        self.assertEqual(conn.execute.await_count,1)

    async def test_full_batches_continue_until_all_categories_are_partial(self):
        for key in ('expired_batch_receipts','expired_attempts','unused_receipts',
                    'expired_ttn_receipts','expired_window_caches','expired_smartcity_cache','expired_nextbike_cache'):
            with self.subTest(category=key):
                limit=10000 if key=='expired_batch_receipts' else 5000
                cursor=SimpleNamespace(fetchone=AsyncMock(side_effect=[({key:limit},),({key:limit-1},)]))
                conn=SimpleNamespace(execute=AsyncMock(return_value=cursor))
                with patch('builtins.print'):
                    await maintain(conn)
                self.assertEqual(conn.execute.await_count,2)

    async def test_pending_cutover_is_not_treated_as_a_partial_batch(self):
        cursor=SimpleNamespace(fetchone=AsyncMock(return_value=({'pending_cutover':True},)))
        conn=SimpleNamespace(execute=AsyncMock(return_value=cursor))
        with patch('builtins.print'),self.assertRaises(RuntimeError):
            await maintain(conn)
