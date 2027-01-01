"""Recalculate train positions and barrier states after the trains have run.

The live predictor only knows one delay per trip at the time of each tick. Once a
run is over, the last reported delay of every stop is known. This module combines
them with the timetable and the track geometry. Results are stored as separate
model series: the original live estimates are never changed or deleted. Positions
remain calculated between stops, they are not GPS measurements.
"""

import bisect
import hashlib
import json
import logging
import math
from datetime import UTC, datetime, timedelta
from itertools import pairwise

from crossings import (
    CLEARANCE_SECONDS,
    CLOSURE_LEAD_SECONDS,
    WARNING_SECONDS,
    barrier_sites,
    passage_times,
)
from psycopg.types.json import Jsonb
from rail_geometry import distance, load_geometry

LOG = logging.getLogger(__name__)
# v2: regional trains are limited to their own top speed instead of the one of an ICE.
MODEL_VERSION = "reported-stop-times-v2"
DIMENSION = {"reconstruction": "reported-stop-times"}
CROSSING_SOURCE = "rail-barrier-reconstruction"
ACCELERATION = 0.6  # m/s², assumed for starting and braking
# m/s along a straight line, only corrects impossible combinations of rounded times.
MAX_SPEED, MAX_SPEED_LONG_DISTANCE = 42, 70
LONG_DISTANCE = ("ICE", "IC", "EC", "TGV", "RJ", "NJ", "EN", "FLX")
STEP_METERS = 100
SETTLE = timedelta(minutes=20)  # the feed still completes passed stops for a while
SNAPSHOT_AHEAD = timedelta(hours=3)
SNAPSHOT_BACK = timedelta(hours=24)
NEIGHBOUR_SECONDS = 7200
WINDOW = timedelta(hours=1)


def regional_plan(metadata):
    """The planned stops from one before to one after the displayed region."""
    stops = sorted(metadata.get("stop_times", []), key=lambda s: s["sequence"])
    box = metadata.get("display_bbox")
    if not box or len(stops) < 2 or any("lat" not in s for s in stops):
        return None
    south, west, north, east = box
    inside = [
        i for i, s in enumerate(stops)
        if (south <= s["lat"] <= north and west <= s["lon"] <= east) or s.get("via")
    ]
    if not inside:
        return None
    # A leg with waypoints starts at its left stop and also needs the right one.
    selected = stops[max(0, inside[0] - 1) : inside[-1] + 2]
    if len(selected) < 2:
        return None
    return {
        "line": metadata.get("line", ""),
        "destination": metadata.get("destination", ""),
        "bbox": box,
        "stops": [
            {k: s[k] for k in ("sequence", "lat", "lon", "arrival", "departure", "via") if k in s}
            for s in selected
        ],
    }


def run_key(plan):
    """Identify the physical train, because a new timetable may renumber its trip."""
    identity = [plan["line"]] + [
        [s["arrival"], s["departure"], round(s["lat"], 3), round(s["lon"], 3)]
        for s in plan["stops"]
    ]
    return hashlib.sha256(json.dumps(identity).encode()).hexdigest()[:32]


def actual_stops(plan, reports):
    """Apply reported delays; returns (anchors, status) or ([], status) if not run.

    Anchors are dicts with position, actual arrival/departure, planned times and
    `stopped`. Skipped stops inside the run become passages without a halt.
    """
    stops = plan["stops"]
    known = {int(k): v for k, v in reports.items()}
    served = [i for i, s in enumerate(stops) if not (known.get(s["sequence"]) or [0, 0, False])[2]]
    if len(served) < 2:
        return [], "cancelled"
    first, last = served[0], served[-1]
    delays = {
        i: known[stops[i]["sequence"]][:2]
        for i in served
        if known.get(stops[i]["sequence"]) and known[stops[i]["sequence"]][1] is not None
    }
    status = (
        "schedule_only" if not delays
        else "reported" if len(delays) == len(served)
        else "partly_reported"
    )
    anchors = []
    for i in range(first, last + 1):
        stop = stops[i]
        if i in served:
            if i in delays:
                arrival, departure = delays[i]
                arrival = departure if arrival is None else arrival
            elif delays:
                # The closest reported stop is a better guess than being on time.
                nearest = min(delays, key=lambda j: abs(j - i))
                arrival = departure = delays[nearest][1 if nearest < i else 0]
                if arrival is None:
                    arrival = departure = delays[nearest][1]
            else:
                arrival = departure = 0
            anchors.append({
                "lat": stop["lat"], "lon": stop["lon"], "stopped": True,
                "planned": (stop["arrival"], stop["departure"]),
                "actual": [stop["arrival"] + arrival, stop["departure"] + departure],
            })
        else:
            anchors.append({"lat": stop["lat"], "lon": stop["lon"], "stopped": False,
                            "planned": (stop["arrival"], stop["departure"])})
        if stop.get("via") and i < last:
            duration = stops[i + 1]["arrival"] - stop["departure"]
            for lat, lon, fraction in stop["via"]:
                time = stop["departure"] + duration * fraction
                anchors.append({"lat": lat, "lon": lon, "stopped": False, "planned": (time, time)})
    # Reported minutes are rounded. Keep halts and running times physically ordered.
    halts = [a for a in anchors if a["stopped"]]
    halts[0]["actual"][0] = halts[0]["actual"][1]
    top_speed = MAX_SPEED_LONG_DISTANCE if plan["line"].startswith(LONG_DISTANCE) else MAX_SPEED
    for left, right in pairwise(halts):
        travel = max(1, distance((left["lat"], left["lon"]), (right["lat"], right["lon"])) / top_speed)
        right["actual"][0] = max(right["actual"][0], left["actual"][1] + travel)
        right["actual"][1] = max(right["actual"])
    halts[-1]["actual"][1] = halts[-1]["actual"][0]
    # Passages keep their planned share of the running time between two halts.
    halt = None
    for i, anchor in enumerate(anchors):
        if anchor["stopped"]:
            halt = anchor
            continue
        following = next(a for a in anchors[i:] if a["stopped"])
        planned = following["planned"][0] - halt["planned"][1]
        share = (sum(anchor["planned"]) / 2 - halt["planned"][1]) / planned if planned > 0 else 0.5
        time = halt["actual"][1] + (following["actual"][0] - halt["actual"][1]) * min(1, max(0, share))
        anchor["actual"] = [time, time]
    return anchors, status


def running_times(lengths, duration, stops_at_start, stops_at_end):
    """Elapsed time at each distance: accelerate, constant speed, brake.

    Falls back to constant speed if the running time is too short for the assumed
    acceleration, which happens with times rounded to full minutes.
    """
    total = lengths[-1]
    ends = stops_at_start + stops_at_end
    root = duration**2 - 2 * ends * total / ACCELERATION
    if not ends or root < 0:
        return [duration * x / total for x in lengths]
    speed = (duration - math.sqrt(root)) * ACCELERATION / ends
    ramp = speed**2 / (2 * ACCELERATION)
    start = ramp if stops_at_start else 0
    end = total - (ramp if stops_at_end else 0)
    result = []
    for x in lengths:
        if x < start:
            time = math.sqrt(2 * x / ACCELERATION)
        elif x <= end:
            time = (start / speed + x / speed)
        else:
            time = duration - math.sqrt(2 * max(0, total - x) / ACCELERATION)
        result.append(time)
    return result


def actual_trajectory(anchors, geometry):
    """Returns ([time, lat, lon, delay, speed] points, segments on real track).

    `speed` in m/s applies to the step that ends at the point.
    """
    points = []
    supported = []

    def append(time, lat, lon, delay, speed=0.0):
        if not points or time > points[-1][0]:
            points.append([time, lat, lon, delay, speed])

    for left, right in pairwise(anchors):
        delays = [
            left["actual"][1] - left["planned"][1],
            right["actual"][0] - right["planned"][0],
        ]
        append(left["actual"][0], left["lat"], left["lon"], left["actual"][0] - left["planned"][0])
        append(left["actual"][1], left["lat"], left["lon"], delays[0])
        begin, duration = left["actual"][1], right["actual"][0] - left["actual"][1]
        a, b = (left["lat"], left["lon"]), (right["lat"], right["lon"])
        if duration <= 0 or distance(a, b) < 20:
            continue
        routed = geometry.route(a, b) if geometry else None
        line = [routed[0]] if routed else [a]
        for p, q in pairwise(routed or [a, b]):
            parts = max(1, math.ceil(distance(p, q) / STEP_METERS))
            line.extend(
                (p[0] + (q[0] - p[0]) * k / parts, p[1] + (q[1] - p[1]) * k / parts)
                for k in range(1, parts + 1)
            )
        lengths = [0.0]
        for p, q in pairwise(line):
            lengths.append(lengths[-1] + distance(p, q))
        times = running_times(lengths, duration, left["stopped"], right["stopped"])
        speeds = [0.0] + [
            (x2 - x1) / (t2 - t1) if t2 > t1 else 0.0
            for (x1, t1), (x2, t2) in pairwise(zip(lengths, times))
        ]
        segment = [
            [begin + t, *p, delays[0] + (delays[1] - delays[0]) * t / duration, speed]
            for t, p, speed in zip(times, line, speeds)
        ]
        for point in segment:
            append(*point)
        if routed:
            supported.append(segment)
    if anchors:
        end = anchors[-1]
        append(end["actual"][0], end["lat"], end["lon"], end["actual"][0] - end["planned"][0])
    return points, supported


def samples(points, box, step=10):
    """Positions inside the region on the same ten-second grid as the live model."""
    south, west, north, east = box
    times = [p[0] for p in points]
    result = []
    for time in range(math.ceil(times[0] / step) * step, math.ceil(times[-1]), step):
        index = bisect.bisect_right(times, time) - 1
        left, right = points[index : index + 2]
        duration = right[0] - left[0]
        fraction = (time - left[0]) / duration
        lat, lon, delay = (left[i] + (right[i] - left[i]) * fraction for i in (1, 2, 3))
        if south <= lat <= north and west <= lon <= east:
            result.append((time, round(lat, 6), round(lon, 6), round(right[4] * 3.6, 1), round(delay)))
    return result


def barrier_changes(passages, start, end):
    """[(time, state)] from start to end; None if no train is known near a moment.

    `passages` are the passage times at one barrier. States as in the live model:
    0 open, 1 closing soon, 2 closed. Both limits are always included. If the next
    train would already announce itself while opening, the barrier stays closed.
    """
    closed = []
    for t in sorted(passages):
        if closed and t - WARNING_SECONDS <= closed[-1][1]:
            closed[-1][1] = t + CLEARANCE_SECONDS
        else:
            closed.append([t - CLOSURE_LEAD_SECONDS, t + CLEARANCE_SECONDS])
    notice = WARNING_SECONDS - CLOSURE_LEAD_SECONDS
    edges = {start, end}
    for t in passages:
        edges.update((t - NEIGHBOUR_SECONDS, t + NEIGHBOUR_SECONDS))
    for begin, finish in closed:
        edges.update((begin - notice, begin, finish))
    result = []
    for time in sorted(e for e in edges if start <= e <= end):
        if any(begin <= time < finish for begin, finish in closed):
            state = 2
        elif any(begin - notice <= time < begin for begin, _ in closed):
            state = 1
        elif any(-NEIGHBOUR_SECONDS <= time - t < NEIGHBOUR_SECONDS for t in passages):
            state = 0
        else:
            state = None
        if not result or state != result[-1][1] or time == end:
            result.append((time, state))
    return result


def site_passages(segments, sites):
    """Passage times of one run per barrier; skips barriers away from its track."""
    result = {}
    for segment in segments:
        lats = [p[1] for p in segment]
        lons = [p[2] for p in segment]
        south, north = min(lats) - 0.001, max(lats) + 0.001
        west, east = min(lons) - 0.001, max(lons) + 0.001
        for site in sites:
            if south <= site["latitude"] <= north and west <= site["longitude"] <= east:
                times = passage_times(segment, site)
                if times:
                    result.setdefault(site["id"], []).extend(times)
    return result


def barrier_window(site_id, runs, start, end):
    """(changes, status) for one barrier; `runs` are (site_passages, status) pairs."""
    passages = []
    statuses = set()
    for by_site, status in runs:
        times = by_site.get(site_id, [])
        passages.extend(times)
        if any(start - CLEARANCE_SECONDS <= t <= end + WARNING_SECONDS for t in times):
            statuses.add(status)
    status = statuses.pop() if len(statuses) == 1 else "partly_reported" if statuses else "no_train"
    return barrier_changes(passages, start, end) if passages else None, status


async def installed(conn):
    row = await (await conn.execute(
        """SELECT to_regclass('movement_runs') IS NOT NULL AND to_regprocedure(
        'write_measurement(text,text,text,text,text,jsonb,timestamp with time zone,numeric,timestamp with time zone,jsonb,text,timestamp with time zone,timestamp with time zone,text,boolean)') IS NOT NULL"""
    )).fetchone()
    return row[0]


async def snapshot_runs(conn, sources, now):
    """Keep the plan of current trains before the next timetable import replaces it."""
    cursor = await conn.execute(
        """SELECT s.source_id,s.trip_id,s.service_date,s.metadata FROM movement_schedules s
        WHERE s.source_id=ANY(%s) AND s.kind='train' AND s.starts_at<%s AND s.ends_at>%s
        AND NOT EXISTS(SELECT 1 FROM movement_runs r WHERE r.source_id=s.source_id
            AND r.trip_id=s.trip_id AND r.service_date=s.service_date)""",
        (sources, now + SNAPSHOT_AHEAD, now - SNAPSHOT_BACK),
    )
    for source, trip, day, metadata in await cursor.fetchall():
        plan = regional_plan(metadata)
        if not plan:
            continue
        await conn.execute(
            """INSERT INTO movement_runs(source_id,service_date,run_key,trip_id,starts_at,ends_at,plan)
            VALUES(%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(source_id,service_date,run_key)
            DO UPDATE SET trip_id=EXCLUDED.trip_id WHERE movement_runs.reconstructed_at IS NULL
                AND NOT EXISTS(SELECT 1 FROM movement_schedules s WHERE s.source_id=movement_runs.source_id
                AND s.trip_id=movement_runs.trip_id AND s.service_date=movement_runs.service_date)""",
            (source, day, run_key(plan), trip,
             datetime.fromtimestamp(plan["stops"][0]["departure"], UTC),
             datetime.fromtimestamp(plan["stops"][-1]["arrival"], UTC), Jsonb(plan)),
        )


async def store_reports(conn, source, trip, day, reports, cancelled, observed):
    """Merge one feed update; stops missing from it keep their earlier report."""
    await conn.execute(
        """UPDATE movement_runs SET reports=reports||%s,cancelled=%s,reported_at=%s
        WHERE source_id=%s AND trip_id=%s AND service_date=%s AND reconstructed_at IS NULL
            AND (reported_at IS NULL OR reported_at<=%s)""",
        (Jsonb({str(k): v for k, v in reports.items()}), cancelled, observed,
         source, trip, day, observed),
    )


async def write_positions(conn, source, entity, rows, status):
    provenance = Jsonb({"model_version": MODEL_VERSION, "status": status})
    times = [r[0] for r in rows]
    for column, metric, unit, dimensions in (
        (1, "latitude", "degrees", {"crs": "EPSG:4326", **DIMENSION}),
        (2, "longitude", "degrees", {"crs": "EPSG:4326", **DIMENSION}),
        (3, "speed", "km/h", DIMENSION),
        (4, "delay", "s", DIMENSION),
    ):
        values = [float(r[column]) for r in rows]
        cursor = await conn.execute(
            "SELECT write_measurement(%s,%s,%s,%s,'model',%s,to_timestamp(%s),legacy_numeric(%s::float8),NOW(),%s)",
            (entity, metric, unit, source, Jsonb(dimensions), times[-1], values[-1], provenance),
        )
        definition = (await cursor.fetchone())[0]
        await conn.execute(
            """INSERT INTO readings(measurement_id,observed_at,value,quality,collected_at,provenance)
            SELECT %s,to_timestamp(t),legacy_numeric(v),'valid',NOW(),%s
            FROM unnest(%s::float8[],%s::float8[]) x(t,v) ON CONFLICT DO NOTHING""",
            (definition, provenance, times, values),
        )


async def store_run(conn, source, day, trip, plan, anchors, status, geometry, extra=None):
    """Store the entity and calculated positions of a finished run; returns its end."""
    entity = f"movement:{source}:{day}:{trip}"
    await conn.execute(
        """INSERT INTO entities(id,name,entity_type,metadata) VALUES(%s,%s,'service_trip',%s)
        ON CONFLICT(id) DO UPDATE SET metadata=entities.metadata||%s,updated_at=NOW()""",
        (entity, entity.removeprefix("movement:"),
         Jsonb({"legacy_movement_id": entity.removeprefix("movement:"), "kind": "train",
                "line": plan["line"], "destination": plan["destination"], "trip_id": trip,
                **(extra or {}), "reconstruction": status}),
         Jsonb({"reconstruction": status})),
    )
    if not anchors:
        return None
    points, _ = actual_trajectory(anchors, geometry)
    rows = samples(points, plan["bbox"])
    if rows:
        await write_positions(conn, source, entity, rows, status)
    return datetime.fromtimestamp(anchors[-1]["actual"][0], UTC)


async def reconstruct_runs(conn, sources, now, geometry, limit=100):
    cursor = await conn.execute(
        """SELECT source_id,service_date,run_key,trip_id,plan,reports,cancelled FROM movement_runs
        WHERE source_id=ANY(%s) AND reconstructed_at IS NULL AND ends_at<%s ORDER BY ends_at""",
        (sources, now - SETTLE),
    )
    done = 0
    for source, day, key, trip, plan, reports, cancelled in await cursor.fetchall():
        anchors, status = ([], "cancelled") if cancelled else actual_stops(plan, reports)
        if anchors and anchors[-1]["actual"][0] > (now - SETTLE).timestamp():
            continue  # still running with its reported delay
        end = await store_run(conn, source, day, trip, plan, anchors, status, geometry)
        await conn.execute(
            """UPDATE movement_runs SET reconstructed_at=%s,actual_ends_at=%s,cancelled=%s
            WHERE source_id=%s AND service_date=%s AND run_key=%s""",
            (now, end, not anchors, source, day, key),
        )
        done += 1
        if done == limit:
            break
    return done


async def reconstruct_crossings(conn, sources, now, geometry, limit=6):
    """Recalculate barrier states for each past hour whose trains are all complete."""
    inventory = await (await conn.execute(
        """SELECT data FROM collected_datasets WHERE dataset='map/layers/crossings'
        AND expires_at>%s ORDER BY fetched_at DESC LIMIT 1""", (now,),
    )).fetchone()
    if not inventory or not geometry:
        return 0
    row = await (await conn.execute(
        """SELECT COALESCE((SELECT (state->>'until')::timestamptz FROM measurement_migration_state
            WHERE name=%s),
            (SELECT date_trunc('hour',min(created_at))+INTERVAL '1 hour' FROM movement_runs
            WHERE source_id=ANY(%s)))""",
        (CROSSING_SOURCE, sources),
    )).fetchone()
    start = row[0]
    sites = barrier_sites(inventory[0].get("features", []))
    windows = 0
    while start and sites and windows < limit and start + WINDOW < now - timedelta(minutes=30):
        end = start + WINDOW
        pending = await (await conn.execute(
            """SELECT EXISTS(SELECT 1 FROM movement_runs WHERE reconstructed_at IS NULL
            AND source_id=ANY(%s) AND starts_at<%s)""", (sources, end + timedelta(minutes=5)),
        )).fetchone()
        if pending[0]:
            break
        margin = timedelta(seconds=NEIGHBOUR_SECONDS)
        cursor = await conn.execute(
            """SELECT plan,reports FROM movement_runs WHERE source_id=ANY(%s) AND NOT cancelled
            AND starts_at<%s AND COALESCE(actual_ends_at,ends_at)>%s""",
            (sources, end + margin, start - margin),
        )
        runs = []
        for plan, reports in await cursor.fetchall():
            anchors, status = actual_stops(plan, reports)
            if anchors:
                runs.append((site_passages(actual_trajectory(anchors, geometry)[1], sites), status))
        for site in sites:
            changes, status = barrier_window(site["id"], runs, start.timestamp(), end.timestamp())
            entity = "crossing:" + site["id"]
            if changes is None and not (await (await conn.execute(
                "SELECT EXISTS(SELECT 1 FROM measurement_definitions WHERE entity_id=%s AND source_id=%s)",
                (entity, CROSSING_SOURCE),
            )).fetchone())[0]:
                continue  # no imported train ever uses this barrier
            await conn.execute(
                """INSERT INTO entities(id,name,entity_type,metadata) VALUES(%s,%s,'rail_crossing',%s)
                ON CONFLICT(id) DO NOTHING""", (entity, site["name"], Jsonb(site)),
            )
            for time, state in changes or barrier_changes([], start.timestamp(), end.timestamp()):
                await conn.execute(
                    """SELECT write_measurement(%s,'crossing_state','state',%s,'model','{}'::jsonb,
                    to_timestamp(%s),%s,NOW(),%s,%s,NULL,NULL,'state')""",
                    (entity, CROSSING_SOURCE, round(time), state,
                     Jsonb({"model_version": MODEL_VERSION, "status": status}),
                     "missing" if state is None else "valid"),
                )
        await conn.execute(
            """INSERT INTO measurement_migration_state(name,state) VALUES(%s,%s)
            ON CONFLICT(name) DO UPDATE SET state=EXCLUDED.state,updated_at=NOW()""",
            (CROSSING_SOURCE, Jsonb({"until": end.isoformat()})),
        )
        start = end
        windows += 1
    return windows


async def reconstruction_tick(conn, sources, now=None):
    now = now or datetime.now(UTC)
    async with conn.transaction():
        if not sources or not await installed(conn):
            return None
        lock = await conn.execute("SELECT pg_try_advisory_xact_lock(2026123101)")
        if not (await lock.fetchone())[0]:
            return None
        await snapshot_runs(conn, sources, now)
        geometry = await load_geometry(conn, now)
        # Without track geometry only straight lines would be stored: wait for it.
        runs = await reconstruct_runs(conn, sources, now, geometry) if geometry else 0
        windows = await reconstruct_crossings(conn, sources, now, geometry)
    await conn.commit()
    return {"runs": runs, "barrier_hours": windows}
