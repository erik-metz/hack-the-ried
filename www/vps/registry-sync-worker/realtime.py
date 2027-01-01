"""GTFS-RT observations and cancellation/delay inputs for the shared predictor."""

from datetime import UTC, datetime, timedelta

from google.transit import gtfs_realtime_pb2
from prediction import store_position
from publications import acquire
from reconstruction import installed, store_reports


MAX_DELAY_SECONDS = 6 * 3600


def stop_reports(update, stops):
    """Delays per planned stop as {sequence: [arrival, departure, skipped]}.

    GTFS-RT only lists stops where the delay changes: an omitted stop inherits the
    delay of the stop before it. Stops before the first listed one stay unreported.
    """
    items = {}
    for item in update.stop_time_update:
        matches = [
            s["sequence"]
            for s in stops
            if (item.HasField("stop_sequence") and s["sequence"] == item.stop_sequence)
            or (not item.HasField("stop_sequence") and s["stop_id"] == item.stop_id)
        ]
        if len(matches) == 1:
            items[matches[0]] = item

    def reported(item, stop, field):
        if not item.HasField(field):
            return None
        event = getattr(item, field)
        if event.HasField("delay"):
            delay = event.delay
        elif event.HasField("time"):
            delay = int(event.time - stop[field])
        else:
            return None
        return delay if abs(delay) <= MAX_DELAY_SECONDS else None

    result = {}
    current = None
    for stop in sorted(stops, key=lambda s: s["sequence"]):
        item = items.get(stop["sequence"])
        skipped = False
        arrival = departure = current
        if item is not None:
            if item.schedule_relationship == 1:  # SKIPPED
                skipped = True
            elif item.schedule_relationship == 2:  # NO_DATA does not imply on-time.
                arrival = departure = current = None
            else:
                arrival = reported(item, stop, "arrival")
                departure = reported(item, stop, "departure")
                if arrival is None:
                    arrival = current if current is not None else departure
                if departure is None:
                    departure = arrival
                current = departure
        if skipped or departure is not None:
            result[stop["sequence"]] = [arrival, departure, skipped]
    return result


def reported_delay(update, metadata, timestamp):
    """Use a provider delay; next-stop delay is explicitly a whole-trip approximation."""
    if update.HasField("delay"):
        return update.delay, "trip"
    stops = metadata.get("stop_times", [])
    reports = stop_reports(update, stops)
    last = None
    for stop in sorted(stops, key=lambda s: s["sequence"]):
        _, delay, skipped = reports.get(stop["sequence"], (None, None, True))
        if skipped or delay is None:
            continue
        last = delay
        if stop["departure"] + delay >= timestamp:
            break
    if last is None:
        return 0, "schedule_only"
    return last, "next_reported_stop_approximation"


def is_cancelled(update, metadata, reports):
    """Cancelled as a trip, or because every single planned stop is skipped."""
    if update.trip.schedule_relationship in (3, 6):  # CANCELED / DELETED
        return True
    stops = metadata.get("stop_times", [])
    return bool(stops) and all(
        reports.get(s["sequence"], (None, None, False))[2] for s in stops
    )


async def import_realtime(conn, client, source):
    response, digest, attempt = await acquire(conn, client, source)
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(response.content)
    now = datetime.now(UTC)
    if not feed.header.HasField("timestamp"):
        raise ValueError("GTFS-RT timestamp missing")
    timestamp = datetime.fromtimestamp(feed.header.timestamp, UTC)
    if timestamp < now - timedelta(minutes=5) or timestamp > now + timedelta(minutes=1):
        raise ValueError("GTFS-RT feed is stale or in the future")
    # A national feed holds tens of thousands of trips; only look up regional ones.
    schedule_sources = source.get("schedule_sources") or [source["schedule_source"]]
    cursor = await conn.execute(
        "SELECT trip_id,service_date,source_id FROM movement_schedules WHERE source_id=ANY(%s)",
        (schedule_sources,),
    )
    known = {(trip_id, day): key for trip_id, day, key in await cursor.fetchall()}
    keep_reports = source.get("reconstruct") and await installed(conn)
    validity = timedelta(seconds=max(180, 2.5 * source.get("interval_seconds", 30)))
    async with conn.transaction():
        for entity in feed.entity:
            if entity.is_deleted:
                continue
            update = entity.trip_update if entity.HasField("trip_update") else None
            vehicle = entity.vehicle if entity.HasField("vehicle") else None
            trip = update.trip if update else vehicle.trip if vehicle else None
            if not trip or not trip.trip_id or not trip.start_date:
                continue
            day = (
                datetime.strptime(trip.start_date, "%Y%m%d").replace(tzinfo=UTC).date()
            )
            schedule_source = known.get((trip.trip_id, day))
            if not schedule_source:
                continue
            cursor = await conn.execute(
                "SELECT kind,metadata FROM movement_schedules WHERE source_id=%s AND trip_id=%s AND service_date=%s",
                (schedule_source, trip.trip_id, day),
            )
            schedule = await cursor.fetchone()
            if not schedule:
                continue
            if update:
                reports = stop_reports(update, schedule[1].get("stop_times", []))
                cancelled = is_cancelled(update, schedule[1], reports)
                delay, delay_basis = reported_delay(
                    update, schedule[1], timestamp.timestamp()
                )
                applied = await conn.execute(
                    """INSERT INTO movement_trip_updates(source_id,trip_id,service_date,observed_at,
                    valid_until,cancelled,delay_seconds,payload_sha256,delay_basis) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    ON CONFLICT(source_id,trip_id,service_date) DO UPDATE SET observed_at=EXCLUDED.observed_at,
                    valid_until=EXCLUDED.valid_until,cancelled=EXCLUDED.cancelled,delay_seconds=EXCLUDED.delay_seconds,
                    payload_sha256=EXCLUDED.payload_sha256,delay_basis=EXCLUDED.delay_basis WHERE EXCLUDED.observed_at >= movement_trip_updates.observed_at""",
                    (
                        schedule_source,
                        trip.trip_id,
                        day,
                        timestamp,
                        timestamp + timedelta(hours=36)
                        if cancelled
                        else timestamp + validity,
                        cancelled,
                        delay,
                        digest,
                        delay_basis,
                    ),
                )
                if keep_reports:
                    await store_reports(
                        conn, schedule_source, trip.trip_id, day, reports, cancelled, timestamp
                    )
                if cancelled and applied.rowcount:
                    await conn.execute(
                        "DELETE FROM movement_latest WHERE entity_id=%s",
                        (f"{schedule_source}:{day}:{trip.trip_id}",),
                    )
            if (
                vehicle
                and vehicle.HasField("position")
                and vehicle.HasField("timestamp")
            ):
                observed = datetime.fromtimestamp(vehicle.timestamp, UTC)
                if (
                    not now - timedelta(minutes=2)
                    <= observed
                    <= now + timedelta(minutes=1)
                ):
                    continue
                lat, lon = vehicle.position.latitude, vehicle.position.longitude
                south, west, north, east = source["bbox"]
                if not south <= lat <= north or not west <= lon <= east:
                    continue
                await store_position(
                    conn,
                    timestamp=observed,
                    entity_id=f"{schedule_source}:{day}:{trip.trip_id}",
                    kind=schedule[0],
                    lat=lat,
                    lon=lon,
                    basis="observed",
                    source_id=source["id"],
                    digest=digest,
                    metadata={
                        "line": schedule[1].get("line", ""),
                        "destination": schedule[1].get("destination", ""),
                    },
                    valid_until=observed + timedelta(minutes=2),
                )
        await conn.execute(
            "UPDATE collection_attempts SET status='success' WHERE id=%s", (attempt,)
        )
    await conn.commit()
