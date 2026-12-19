"""Copy one legacy sensor's history into the canonical tables. Default: dry run.

For a sensor whose `sensor_data` rows were never transferred (for example
`ttn-rak3112-002` in October 2026). It uses the same convention as the storage
consolidation transfer (`legacy-sensor:<id>`, basis `unknown`), so a later
`consolidate_core_storage.py --retire` finds these keys covered.

Nothing is deleted, overwritten or guessed. Keys that already have an equal
canonical value are skipped. Conflicting legacy duplicates, canonical values that
disagree, and invalid numbers stop `--apply` for review. After writing, the same
classification runs inside the transaction; anything left uncovered rolls back.
`--sync-visibility` copies the legacy public/hidden flag to the canonical entity
(the TTN writer creates new canonical sensors hidden until an admin verifies them).

Run in the API image (DB_* environment), e.g.:
    python transfer_sensor_history.py ttn-rak3112-002 \
        --start 2026-10-01T00:00:00+00:00 --end 2026-11-01T00:00:00+00:00
"""

import argparse
import asyncio
import json
import os
from datetime import datetime

import psycopg

LOCK = 2026093001  # Shared with consolidate_core_storage.py transfers/retirement.
CLASSIFIED = """WITH legacy AS MATERIALIZED (
    SELECT metric,unit,timestamp AS observed_at,count(*) AS source_rows,
        count(DISTINCT value) AS variants,min(legacy_numeric(value)) AS value
    FROM sensor_data WHERE sensor_id=%(sensor)s AND timestamp>=%(start)s AND timestamp<%(end)s
        AND value IS NOT NULL
    GROUP BY metric,unit,timestamp
), native AS MATERIALIZED (
    -- TTN interval min/max are separate quantities; the legacy store held the mean.
    SELECT d.metric,d.unit,r.observed_at,r.value FROM measurement_definitions d
    JOIN readings r ON r.measurement_id=d.id
    WHERE d.entity_id='sensor:'||%(sensor)s AND r.observed_at>=%(start)s AND r.observed_at<%(end)s
        AND r.quality='valid' AND COALESCE(d.dimensions->>'statistic','mean')='mean'
), classified AS (
    SELECT l.*,CASE
        WHEN l.variants>1 THEN 'conflicting'
        WHEN EXISTS(SELECT 1 FROM native n WHERE n.metric=l.metric AND n.unit=l.unit
            AND n.observed_at=l.observed_at AND n.value=l.value) THEN 'covered'
        WHEN EXISTS(SELECT 1 FROM native n WHERE n.metric=l.metric AND n.unit=l.unit
            AND n.observed_at=l.observed_at) THEN 'disagreeing'
        WHEN l.value::text IN ('NaN','Infinity','-Infinity') THEN 'invalid'
        ELSE 'missing' END AS status
    FROM legacy l)
"""
BLOCKING = ('conflicting', 'disagreeing', 'invalid')


async def classify(conn, params):
    summary = await (await conn.execute(CLASSIFIED + """SELECT status,metric,unit,count(*) AS keys,
        sum(source_rows) AS source_rows,min(observed_at) AS first,max(observed_at) AS last
        FROM classified GROUP BY status,metric,unit ORDER BY status,metric,unit""", params)).fetchall()
    samples = await (await conn.execute(CLASSIFIED + """SELECT status,metric,unit,observed_at
        FROM classified WHERE status IN ('conflicting','disagreeing','invalid')
        ORDER BY observed_at,metric LIMIT 10""", params)).fetchall()
    totals = {}
    for row in summary:
        totals[row[0]] = totals.get(row[0], 0) + row[3]
    return {'totals': totals,
            'by_metric': [{'status': s, 'metric': m, 'unit': u, 'keys': k, 'source_rows': int(r),
                           'first': f.isoformat(), 'last': last.isoformat()}
                          for s, m, u, k, r, f, last in summary],
            'blocking_samples': [{'status': s, 'metric': m, 'unit': u, 'observed_at': t.isoformat()}
                                 for s, m, u, t in samples]}


async def visibility(conn, sensor):
    row = await (await conn.execute("""SELECT
        (SELECT is_hidden FROM sensor_metadata WHERE id=%s),
        (SELECT is_hidden FROM entities WHERE id='sensor:'||%s),
        (SELECT metadata->>'legacy_deleted' FROM entities WHERE id='sensor:'||%s)""",
        (sensor, sensor, sensor))).fetchone()
    return {'legacy_hidden': row[0], 'canonical_entity_hidden': row[1],
            'canonical_entity_exists': row[1] is not None, 'canonical_legacy_deleted': row[2] == 'true'}


async def run(conn, sensor, start, end, apply=False, sync_visibility=False):
    if start.tzinfo is None or end.tzinfo is None or not start < end:
        raise ValueError('Use timezone-aware increasing --start/--end timestamps')
    kind = (await (await conn.execute("SELECT relkind FROM pg_class WHERE oid=to_regclass('sensor_data')")).fetchone())
    if kind is None or kind[0] == 'v':
        raise RuntimeError('sensor_data is already a canonical view; there is no legacy store to transfer')
    params = {'sensor': sensor, 'start': start, 'end': end}
    async with conn.transaction():
        await conn.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ' + ('' if apply else ' READ ONLY'))
        await conn.execute("SET LOCAL statement_timeout='120s'")
        await conn.execute("SET LOCAL lock_timeout='10s'")
        if apply:
            await conn.execute('SELECT pg_advisory_xact_lock(%s)', (LOCK,))
        before = await classify(conn, params)
        result = {'sensor_id': sensor, 'start_inclusive': start.isoformat(), 'end_exclusive': end.isoformat(),
                  'mode': 'apply' if apply else 'dry-run', 'before': before,
                  'visibility': await visibility(conn, sensor)}
        if not apply:
            result['would_insert'] = before['totals'].get('missing', 0)
            result['would_stop'] = any(before['totals'].get(s) for s in BLOCKING)
            return result
        if any(before['totals'].get(s) for s in BLOCKING):
            raise RuntimeError('Review required; nothing written: ' + json.dumps(before['blocking_samples']))
        if result['visibility']['canonical_legacy_deleted']:
            raise RuntimeError('The canonical entity is marked deleted; nothing written')
        await conn.execute("""INSERT INTO entities(id,name,entity_type,metadata,is_hidden)
            SELECT 'sensor:'||s.id,s.friendly_name,'sensor',jsonb_strip_nulls(jsonb_build_object(
                'latitude',s.latitude,'longitude',s.longitude,'description',s.description)),s.is_hidden
            FROM sensor_metadata s WHERE s.id=%s ON CONFLICT(id) DO NOTHING""", (sensor,))
        if before['totals'].get('missing'):
            inserted = (await (await conn.execute(CLASSIFIED + """SELECT count(write_measurement(
                'sensor:'||%(sensor)s,metric,unit,'legacy-sensor:'||%(sensor)s,'unknown','{}'::jsonb,
                observed_at,value,NOW(),'{}'::jsonb,'valid',NULL,NULL,'unknown'))
                FROM classified WHERE status='missing'""", params)).fetchone())[0]
        else:
            inserted = 0
        if sync_visibility:
            await conn.execute("""UPDATE entities e SET is_hidden=s.is_hidden,updated_at=NOW()
                FROM sensor_metadata s WHERE s.id=%s AND e.id='sensor:'||s.id
                    AND e.is_hidden IS DISTINCT FROM s.is_hidden""", (sensor,))
        after = await classify(conn, params)
        if set(after['totals']) - {'covered'}:
            raise RuntimeError('Verification failed; transaction rolled back: ' + json.dumps(after['totals']))
        result.update(inserted=inserted, after=after, visibility_after=await visibility(conn, sensor))
        return result


async def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sensor_id')
    parser.add_argument('--start', required=True, type=datetime.fromisoformat)
    parser.add_argument('--end', required=True, type=datetime.fromisoformat)
    parser.add_argument('--apply', action='store_true', help='Write; otherwise a read-only dry run')
    parser.add_argument('--sync-visibility', action='store_true',
                        help='With --apply: copy sensor_metadata.is_hidden to the canonical entity')
    args = parser.parse_args()
    if args.sync_visibility and not args.apply:
        parser.error('--sync-visibility requires --apply')
    async with await psycopg.AsyncConnection.connect(host=os.environ['DB_HOST'], port=os.getenv('DB_PORT', '5432'),
            dbname=os.environ['DB_NAME'], user=os.environ['DB_USER'], password=os.environ['DB_PASSWORD'],
            autocommit=True, application_name='sensor_history_transfer') as conn:
        result = await run(conn, args.sensor_id, args.start, args.end, args.apply, args.sync_visibility)
    print(json.dumps(result, indent=2, default=str), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
