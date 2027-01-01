"""Import past train runs prepared by ops/prepare_train_history.py.

  python train_history.py runs 2026-11.jsonl.gz [...]   positions, in month order
  python train_history.py barriers                      barrier states afterwards

Uses the same calculation as reconstruction.py with planned and reported times from
Deutsche Bahn. All results are additional series under their own source IDs; nothing
existing is changed. Both steps continue where they stopped and can be repeated.
"""

import argparse
import asyncio
import gzip
import json
import logging
import time
from datetime import UTC, date, datetime, timedelta
from itertools import pairwise
from pathlib import Path

import psycopg
from config import Settings
from crossings import barrier_sites
from gtfs import leg_via
from psycopg.types.json import Jsonb
from rail_geometry import load_geometry
from reconstruction import (
    MODEL_VERSION,
    NEIGHBOUR_SECONDS,
    actual_stops,
    actual_trajectory,
    barrier_changes,
    barrier_window,
    regional_plan,
    site_passages,
    store_run,
)

LOG = logging.getLogger(__name__)
SOURCE = "deutsche-bahn-data"
CROSSING_SOURCE = "rail-barrier-history"
ATTRIBUTION = "Deutsche Bahn, piebro/deutsche-bahn-data, CC BY 4.0"
STATE = "train-history"


def manifest():
    sources = json.loads((Path(__file__).resolve().parent / "sources.json").read_text())["sources"]
    return next(s for s in sources if s.get("through_legs"))


def service_day(run):
    """The run ID ends with its planned start, for example -2611302312."""
    digits = run["id"].rsplit("-", 1)[1]
    return date(2000 + int(digits[:2]), int(digits[2:4]), int(digits[4:6]))


def prepare_run(run, bbox, through_legs):
    """Returns (plan, reports) in the layout of movement_runs, or None outside the region."""
    stops = []
    reports = {}
    for index, (name, lat, lon, arrival, departure, late_in, late_out, skipped) in enumerate(run["stops"]):
        stops.append({"sequence": index, "name": name, "lat": lat, "lon": lon,
                      "arrival": arrival, "departure": departure})
        if late_out is None:
            late_out = late_in  # the last stop has no departure
        if skipped or late_out is not None:
            reports[str(index)] = [late_in, late_out, skipped]
    for left, right in pairwise(stops):
        via = leg_via([left["name"], right["name"]], (right["arrival"] - left["departure"]) / 60, through_legs)
        if via:
            left["via"] = via
    plan = regional_plan({"line": run["line"], "destination": run["destination"],
                          "display_bbox": bbox, "stop_times": stops})
    if not plan:
        return None
    known = {str(s["sequence"]) for s in plan["stops"]}
    return plan, {k: v for k, v in reports.items() if k in known}


async def import_run(conn, run, bbox, through_legs, geometry):
    prepared = prepare_run(run, bbox, through_legs)
    if not prepared:
        return False
    plan, reports = prepared
    day = service_day(run)
    anchors, status = actual_stops(plan, reports)
    if status == "reported" and not run["complete"]:
        status = "partly_reported"
    now = datetime.now(UTC)
    inserted = await (await conn.execute(
        """INSERT INTO movement_runs(source_id,service_date,run_key,trip_id,starts_at,ends_at,plan,
            reports,cancelled,reported_at,actual_ends_at,reconstructed_at)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,NULL,%s,%s) ON CONFLICT DO NOTHING RETURNING 1""",
        (SOURCE, day, run["id"], run["id"],
         datetime.fromtimestamp(plan["stops"][0]["departure"], UTC),
         datetime.fromtimestamp(plan["stops"][-1]["arrival"], UTC),
         Jsonb({**plan, "complete": run["complete"]}), Jsonb(reports), not anchors,
         datetime.fromtimestamp(anchors[-1]["actual"][0], UTC) if anchors else None, now),
    )).fetchone()
    if not inserted:
        return False
    await store_run(conn, SOURCE, day, run["id"], plan, anchors, status, geometry,
                    {"train_number": run["number"], "attribution": ATTRIBUTION})
    return True


async def compress(conn, start, end):
    """Pack weeks that lie completely before `end`, so the import needs little space."""
    rows = await (await conn.execute(
        """SELECT format('%%I.%%I',chunk_schema,chunk_name) FROM timescaledb_information.chunks
        WHERE hypertable_schema=current_schema() AND hypertable_name='readings'
        AND range_end>%s AND range_end<=%s ORDER BY range_start""", (start, end))).fetchall()
    for (chunk,) in rows:
        await conn.execute("SELECT compress_chunk(%s::regclass,if_not_compressed=>TRUE)", (chunk,))
        # Compression leaves the emptied rows and indexes behind, about 20 times the
        # compressed size. The name is quoted by format() above.
        try:
            await conn.execute("SET lock_timeout='30s'")
            await conn.execute(f"VACUUM (FULL) {chunk}")
        except psycopg.errors.LockNotAvailable:
            LOG.warning("Space of %s not released, it was in use", chunk)
        finally:
            await conn.execute("RESET lock_timeout")
        LOG.info("Compressed %s", chunk)


async def load_state(conn):
    row = await (await conn.execute(
        "SELECT state FROM measurement_migration_state WHERE name=%s", (STATE,))).fetchone()
    return row[0] if row else {"months": {}, "gaps": [], "until": None}


async def save_state(conn, state):
    await conn.execute(
        """INSERT INTO measurement_migration_state(name,state) VALUES(%s,%s)
        ON CONFLICT(name) DO UPDATE SET state=EXCLUDED.state,updated_at=NOW()""", (STATE, Jsonb(state)))


async def import_runs(conn, path, pack=True, batch=50, pause=0.0):
    source = manifest()
    geometry = await load_geometry(conn, datetime.now(UTC))
    if not geometry:
        raise RuntimeError("No current track geometry")
    imported = 0
    with gzip.open(path, "rt", encoding="utf-8") as lines:
        header = json.loads(next(lines))
        finished = False
        while not finished:
            async with conn.transaction():
                for _ in range(batch):
                    line = next(lines, None)
                    if line is None:
                        finished = True
                        break
                    imported += await import_run(
                        conn, json.loads(line), source["bbox"], source["through_legs"], geometry)
            await asyncio.sleep(pause)
    async with conn.transaction():
        state = await load_state(conn)
        state["months"][header["month"]] = [header["from"], header["to"]]
        known = [g for g in state["gaps"] if not header["from"] <= g[0] < header["to"]]
        state["gaps"] = sorted(known + header["gaps"])
        await save_state(conn, state)
    if pack:
        now = datetime.now(UTC)
        await compress(conn, datetime.fromtimestamp(header["from"], UTC) - timedelta(days=1),
                       min(datetime.fromtimestamp(header["to"], UTC), now - timedelta(days=8)))
    return imported


def hour_changes(site_id, runs, start, gaps):
    """One hour of one barrier; an hour without collected data is unknown, not open."""
    end = start + 3600
    if any(begin < end and finish > start for begin, finish in gaps):
        return [(start, None)], "data_gap"
    changes, status = barrier_window(site_id, runs, start, end)
    if changes is None:
        changes = barrier_changes([], start, end)
    return changes[:-1], status  # the next hour supplies the value at its start


async def import_barrier_day(conn, start, end, sites, gaps, geometry):
    cursor = await conn.execute(
        """SELECT plan,reports FROM movement_runs WHERE source_id=%s AND NOT cancelled
        AND starts_at<to_timestamp(%s) AND COALESCE(actual_ends_at,ends_at)>to_timestamp(%s)""",
        (SOURCE, end + NEIGHBOUR_SECONDS, start - NEIGHBOUR_SECONDS))
    runs = []
    for plan, reports in await cursor.fetchall():
        anchors, status = actual_stops(plan, reports)
        if anchors:
            if status == "reported" and not plan["complete"]:
                status = "partly_reported"
            runs.append((site_passages(actual_trajectory(anchors, geometry)[1], sites), status))
    used = {key for by_site, _ in runs for key in by_site}
    total = 0
    for site in sites:
        entity = "crossing:" + site["id"]
        if site["id"] not in used and not (await (await conn.execute(
            "SELECT EXISTS(SELECT 1 FROM measurement_definitions WHERE entity_id=%s AND source_id=%s)",
            (entity, CROSSING_SOURCE))).fetchone())[0]:
            continue
        rows = []
        for hour in range(round(start), round(end), 3600):
            changes, status = hour_changes(site["id"], runs, hour, gaps)
            rows.extend((t, state, status) for t, state in changes)
        await conn.execute(
            """INSERT INTO entities(id,name,entity_type,metadata) VALUES(%s,%s,'rail_crossing',%s)
            ON CONFLICT(id) DO NOTHING""", (entity, site["name"], Jsonb(site)))
        last = rows[-1]
        cursor = await conn.execute(
            """SELECT write_measurement(%s,'crossing_state','state',%s,'model','{}'::jsonb,
            to_timestamp(%s),%s,NOW(),%s,%s,NULL,NULL,'state')""",
            (entity, CROSSING_SOURCE, round(last[0]), last[1],
             Jsonb({"model_version": MODEL_VERSION, "status": last[2]}),
             "missing" if last[1] is None else "valid"))
        definition = (await cursor.fetchone())[0]
        await conn.execute(
            """INSERT INTO readings(measurement_id,observed_at,value,quality,collected_at,provenance)
            SELECT %s,to_timestamp(t),v,CASE WHEN v IS NULL THEN 'missing' ELSE 'valid' END,NOW(),
                jsonb_build_object('model_version',%s::text,'status',s)
            FROM unnest(%s::float8[],%s::numeric[],%s::text[]) x(t,v,s) ON CONFLICT DO NOTHING""",
            (definition, MODEL_VERSION, [float(round(r[0])) for r in rows],
             [r[1] for r in rows], [r[2] for r in rows]))
        total += len(rows)
    return total


async def import_barriers(conn, pause=0.0, days=None):
    """Day by day from the first imported month to the last one without a break."""
    now = datetime.now(UTC)
    geometry = await load_geometry(conn, now)
    inventory = await (await conn.execute(
        """SELECT data FROM collected_datasets WHERE dataset='map/layers/crossings'
        AND expires_at>%s ORDER BY fetched_at DESC LIMIT 1""", (now,))).fetchone()
    if not geometry or not inventory:
        raise RuntimeError("No current track geometry")
    sites = barrier_sites(inventory[0].get("features", []))
    state = await load_state(conn)
    months = sorted(state["months"].values())
    if not months:
        return 0
    limit = months[0][0]
    for begin, finish in months:
        if begin != limit:
            break
        limit = finish
    start = state["until"] or months[0][0]
    total = 0
    while start < limit and days != 0:
        end = min(start + 86400, limit)
        async with conn.transaction():
            total += await import_barrier_day(conn, start, end, sites, state["gaps"], geometry)
            state["until"] = end
            await save_state(conn, state)
        start = end
        days = None if days is None else days - 1
        await asyncio.sleep(pause)
    return total


async def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=["runs", "barriers"])
    parser.add_argument("files", nargs="*")
    parser.add_argument("--pause", type=float, default=0.2, help="seconds between transactions")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    async with await psycopg.AsyncConnection.connect(**Settings.from_env().db, autocommit=True) as conn:
        begin = time.monotonic()
        if args.step == "runs":
            for path in args.files:
                count = await import_runs(conn, path, pause=args.pause)
                LOG.info("%s: %s runs imported (%.0f s)", path, count, time.monotonic() - begin)
        else:
            LOG.info("%s barrier values (%.0f s)", await import_barriers(conn, args.pause), time.monotonic() - begin)


if __name__ == "__main__":
    asyncio.run(main())
