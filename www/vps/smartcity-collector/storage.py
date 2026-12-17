"""Atomically mirror accepted observations into the existing telemetry table."""

import hashlib
import json
from collections import Counter
from datetime import timedelta

from psycopg.rows import dict_row

# maintain_core_storage() removes ledger rows older than seven days once the
# same value is proven in the canonical readings (expire_observation_cache).
# Without the ledger row an unchanged upstream snapshot looks new again, so
# older observations are first checked against the stored telemetry. One day
# of margin keeps the check independent of small clock and timing differences.
ARCHIVE_CHECK_AGE = timedelta(days=6)
ARCHIVE_MEMO_LIMIT = 100_000


def value_hash(value, unit):
    return hashlib.sha256(json.dumps([value, unit]).encode()).hexdigest()


async def record_attempt(cur, attempt):
    await cur.execute(
        """INSERT INTO collection_attempts
           (source_id,http_status,status,error,error_stage,item_count,item_count_unit)
           VALUES (%s,%s,%s,%s,%s,%s,%s)""",
        (
            attempt["source_id"],
            attempt.get("http_status"),
            attempt["status"],
            attempt.get("error"),
            attempt.get("error_stage"),
            attempt.get("item_count"),
            attempt.get("item_count_unit"),
        ),
    )


async def stored_value(cur, item):
    # Constant predicates on the view's DISTINCT ON keys reach the indexed
    # canonical rows; prepare=False keeps per-call plans with chunk exclusion.
    await cur.execute(
        """SELECT value FROM sensor_data
           WHERE sensor_id=%s AND metric=%s AND unit=%s AND timestamp=%s LIMIT 1""",
        (item.sensor_id, item.metric, item.unit, item.observed_at),
        prepare=False,
    )
    row = await cur.fetchone()
    return None if row is None else float(row["value"])


async def ingest(conn, observations, *, attempt=None, archived=None):
    """Store one cycle atomically; `attempt` is committed with the data.

    `archived` is an optional dict kept by the caller across cycles. It remembers
    observations already proven in telemetry so they are not looked up again.
    """
    counts = Counter(inserted=0, duplicate=0, revised=0, superseded=0, archived=0)
    if archived is None:
        archived = {}
    if not observations:
        if attempt:
            async with conn.transaction(), conn.cursor() as cur:
                await record_attempt(cur, attempt)
        return counts
    async with conn.transaction(), conn.cursor(row_factory=dict_row) as cur:
        await cur.execute("SET LOCAL statement_timeout = '30s'")
        await cur.execute("SET LOCAL lock_timeout = '10s'")
        await cur.execute(
            "SELECT version FROM collector_schema_versions WHERE version=20260916"
        )
        if await cur.fetchone() is None:
            raise RuntimeError(
                "Apply API schema migration 20260916 before starting collectors"
            )
        # Serialize this collector's transactions, including concurrent initial
        # inserts. The lock is released on commit/rollback, not process lifetime.
        await cur.execute("SELECT pg_advisory_xact_lock(734219, 1)")
        sources = {}
        positions = {}
        for item in observations:
            if item.latitude is not None and item.longitude is not None:
                positions[item.sensor_id] = (item.latitude, item.longitude)
            if (
                item.sensor_id not in sources
                or item.fetched_at > sources[item.sensor_id].fetched_at
            ):
                sources[item.sensor_id] = item
        for item in sources.values():
            sid = item.sensor_id
            await cur.execute(
                """INSERT INTO sensor_metadata
                   (id, friendly_name, latitude, longitude, description)
                   VALUES (%s, %s, %s, %s, %s) ON CONFLICT (id) DO NOTHING""",
                (
                    sid,
                    item.name,
                    item.latitude,
                    item.longitude,
                    (
                        f"Smart City {item.tenant}; {item.entity_id}; {item.source_url}. "
                        "Polled source observations; timestamps reflect measurement time. "
                        "Parking counts may describe a group; temperature may include soil sensors."
                    ),
                ),
            )
            # Repair previously missing source positions, but preserve existing admin values.
            if sid in positions:
                await cur.execute(
                    """UPDATE sensor_metadata SET latitude=%s, longitude=%s
                       WHERE id=%s AND latitude IS NULL AND longitude IS NULL""",
                    (*positions[sid], sid),
                )
            # Never reset visibility or overwrite names/coordinates edited by admins.
            await cur.execute(
                """INSERT INTO smartcity_sources
                   (sensor_id, tenant, entity_id, entity_type, source_url, source_name, last_fetched_at)
                   VALUES (%s,%s,%s,%s,%s,%s,%s)
                   ON CONFLICT (sensor_id) DO UPDATE SET
                     source_url = EXCLUDED.source_url, source_name = EXCLUDED.source_name,
                     last_fetched_at = EXCLUDED.last_fetched_at
                   WHERE smartcity_sources.last_fetched_at <= EXCLUDED.last_fetched_at""",
                (
                    sid,
                    item.tenant,
                    item.entity_id,
                    item.entity_type,
                    item.source_url,
                    item.name,
                    item.fetched_at,
                ),
            )
        for item in observations:
            sid = item.sensor_id
            await cur.execute(
                """INSERT INTO smartcity_metrics (sensor_id,metric,attribute,unit)
                   VALUES (%s,%s,%s,%s) ON CONFLICT (sensor_id,metric) DO NOTHING""",
                (sid, item.metric, item.attribute, item.unit),
            )
            await cur.execute(
                "SELECT attribute,unit FROM smartcity_metrics WHERE sensor_id=%s AND metric=%s",
                (sid, item.metric),
            )
            mapping = await cur.fetchone()
            if mapping != {"attribute": item.attribute, "unit": item.unit}:
                raise ValueError(
                    f"Metric mapping changed for {sid}/{item.metric}; migration required"
                )
            key = (sid, item.metric, item.observed_at)
            await cur.execute(
                """SELECT * FROM smartcity_observations
                   WHERE sensor_id=%s AND metric=%s AND observed_at=%s FOR UPDATE""",
                key,
            )
            old = await cur.fetchone()
            if old:
                stale_version = old["source_updated_at"] and (
                    item.source_updated_at is None
                    or item.source_updated_at < old["source_updated_at"]
                )
                if item.fetched_at < old["last_fetched_at"] or stale_version:
                    counts["superseded"] += 1
                    continue
                revision = old["revision"]
                if old["payload_hash"] != item.payload_hash:
                    revision += 1
                    await cur.execute(
                        """INSERT INTO smartcity_revisions
                           (sensor_id,metric,observed_at,revision,previous_value,previous_payload_hash,revised_at)
                           VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                        (
                            *key,
                            revision,
                            old["value"],
                            old["payload_hash"],
                            item.fetched_at,
                        ),
                    )
                    await cur.execute(
                        """UPDATE sensor_data SET value=%s
                           WHERE sensor_id=%s AND metric=%s AND timestamp=%s AND unit=%s""",
                        (item.value, *key, item.unit),
                    )
                    if cur.rowcount != 1:
                        raise RuntimeError(
                            "Smart City ledger/telemetry mismatch; repair before retrying"
                        )
                    counts["revised"] += 1
                else:
                    counts["duplicate"] += 1
                await cur.execute(
                    """UPDATE smartcity_observations SET value=%s,payload_hash=%s,
                       last_fetched_at=%s,source_updated_at=%s,query_ids=%s,revision=%s
                       WHERE sensor_id=%s AND metric=%s AND observed_at=%s""",
                    (
                        item.value,
                        item.payload_hash,
                        item.fetched_at,
                        item.source_updated_at,
                        sorted(set(old["query_ids"]) | item.query_ids),
                        revision,
                        *key,
                    ),
                )
            else:
                revision = 0
                previous = None
                if item.observed_at < item.fetched_at - ARCHIVE_CHECK_AGE:
                    if archived.get(key) == item.payload_hash:
                        counts["archived"] += 1
                        continue
                    previous = await stored_value(cur, item)
                    if previous == item.value:
                        # Already stored and expired from the ledger: do not
                        # recreate the ledger row only for it to expire again.
                        if len(archived) >= ARCHIVE_MEMO_LIMIT:
                            archived.clear()
                        archived[key] = item.payload_hash
                        counts["archived"] += 1
                        continue
                    if previous is not None:
                        revision = 1
                await cur.execute(
                    """INSERT INTO smartcity_observations
                       (sensor_id,metric,observed_at,value,payload_hash,first_fetched_at,
                        last_fetched_at,source_updated_at,query_ids,revision)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (
                        *key,
                        item.value,
                        item.payload_hash,
                        item.fetched_at,
                        item.fetched_at,
                        item.source_updated_at,
                        sorted(item.query_ids),
                        revision,
                    ),
                )
                if previous is not None:
                    # A real change of an already expired value: keep the
                    # correction semantics of the ledger path.
                    archived.pop(key, None)
                    await cur.execute(
                        """INSERT INTO smartcity_revisions
                           (sensor_id,metric,observed_at,revision,previous_value,previous_payload_hash,revised_at)
                           VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                        (
                            *key,
                            revision,
                            previous,
                            value_hash(previous, item.unit),
                            item.fetched_at,
                        ),
                    )
                    await cur.execute(
                        """UPDATE sensor_data SET value=%s
                           WHERE sensor_id=%s AND metric=%s AND timestamp=%s AND unit=%s""",
                        (item.value, *key, item.unit),
                        prepare=False,
                    )
                    if cur.rowcount != 1:
                        raise RuntimeError(
                            "Smart City telemetry changed during revision; retry"
                        )
                    counts["revised"] += 1
                    continue
                await cur.execute(
                    """INSERT INTO sensor_data (sensor_id,metric,timestamp,value,unit)
                       VALUES (%s,%s,%s,%s,%s)""",
                    (*key, item.value, item.unit),
                )
                counts["inserted"] += 1
        if attempt:
            await record_attempt(cur, attempt)
    return counts
