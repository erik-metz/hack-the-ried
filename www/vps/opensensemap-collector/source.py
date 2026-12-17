"""HTTP source client for the openSenseMap / senseBox API.

openSenseMap replaced its API on 2026-12-07. `GET /boxes` now ignores
`full=true`, returns at most 20 devices (default 5) without sensors and offers
no paging. `GET /boxes/{id}` still returns the legacy document with `_id`,
`currentLocation` and `sensors[].lastMeasurement`.

The client therefore discovers every box in the bounding box by splitting it
into tiles until no tile reaches the listing cap, and reads the latest values
from the per-box documents. A full listing that already carries sensors (old
API, or the upstream fix once deployed) is used directly for the boxes it
covers, so the detail requests disappear again without a code change.
"""

import asyncio
import hashlib
import json
import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from time import monotonic

LOG = logging.getLogger("opensensemap-collector.source")

MAX_BYTES = 30 * 1024 * 1024
FETCH_TIMEOUT_SECONDS = 150
REQUEST_TIMEOUT_SECONDS = 45
LIST_LIMIT = 20  # Upper bound accepted by the current /boxes endpoint.
MAX_TILE_DEPTH = 10
# The provider uses ST_Contains, which excludes points on a tile border.
TILE_OVERLAP_DEGREES = 1e-6
DISCOVERY_TTL_SECONDS = 3600
DETAIL_CONCURRENCY = 6
# Boxes without a recent value are re-read rarely instead of every cycle.
DORMANT_AFTER = timedelta(days=30)
DORMANT_RECHECK_SECONDS = 3600


class SourceError(RuntimeError):
    """The provider answered, but not with a usable box inventory."""


@dataclass
class SourceState:
    """Survives cycles inside one collector process."""

    discovered_at: float | None = None
    box_ids: list[str] = field(default_factory=list)
    dormant_until: dict[str, float] = field(default_factory=dict)


STATE = SourceState()


@dataclass(frozen=True)
class FetchResult:
    payload: list[dict]
    raw_bytes: bytes
    sha256: str
    mode: str
    discovered: int
    detail_requests: int
    detail_failures: int
    dormant_skipped: int


async def _get_json(client, url, params=None):
    async with client.stream(
        "GET", url, params=params, timeout=REQUEST_TIMEOUT_SECONDS
    ) as response:
        response.raise_for_status()
        body = bytearray()
        async for part in response.aiter_bytes():
            body.extend(part)
            if len(body) > MAX_BYTES:
                raise ValueError("Source response exceeds 30 MiB")
    return json.loads(bytes(body))


def box_id_of(box):
    if not isinstance(box, dict):
        return ""
    return str(box.get("_id") or box.get("id") or "").strip()


def bbox_param(west, south, east, north):
    return f"{west:.7f},{south:.7f},{east:.7f},{north:.7f}"


async def discover_box_ids(client, settings):
    """Return every box ID inside the configured bounding box."""
    found = {}
    requests = 0

    async def tile(west, south, east, north, depth):
        nonlocal requests
        requests += 1
        listing = await _get_json(
            client,
            settings.opensensemap_url,
            {
                "bbox": bbox_param(
                    west - TILE_OVERLAP_DEGREES,
                    south - TILE_OVERLAP_DEGREES,
                    east + TILE_OVERLAP_DEGREES,
                    north + TILE_OVERLAP_DEGREES,
                ),
                "limit": str(LIST_LIMIT),
            },
        )
        if not isinstance(listing, list):
            raise SourceError("openSenseMap box listing is not a JSON array")
        for box in listing:
            box_id = box_id_of(box)
            if box_id:
                found[box_id] = True
        if len(listing) < LIST_LIMIT:
            return
        if depth >= MAX_TILE_DEPTH:
            raise SourceError("openSenseMap box listing stays capped at maximum tile depth")
        mid_lon = (west + east) / 2
        mid_lat = (south + north) / 2
        for quadrant in (
            (west, south, mid_lon, mid_lat),
            (mid_lon, south, east, mid_lat),
            (west, mid_lat, mid_lon, north),
            (mid_lon, mid_lat, east, north),
        ):
            await tile(*quadrant, depth + 1)

    await tile(settings.min_lon, settings.min_lat, settings.max_lon, settings.max_lat, 0)
    LOG.info("Discovered %d openSenseMap boxes with %d listing requests", len(found), requests)
    return sorted(found)


async def fetch_full_listing(client, settings):
    """Legacy one-request listing; returns boxes that carry their sensors."""
    bbox = f"{settings.min_lon},{settings.min_lat},{settings.max_lon},{settings.max_lat}"
    try:
        listing = await _get_json(
            client, settings.opensensemap_url, {"bbox": bbox, "full": "true"}
        )
    except Exception as error:  # noqa: BLE001 - details below are the fallback
        LOG.warning("Full openSenseMap listing failed: %s", type(error).__name__)
        return {}
    if not isinstance(listing, list):
        return {}
    return {
        box_id_of(box): box
        for box in listing
        if box_id_of(box) and isinstance(box.get("sensors"), list)
    }


def latest_measurement_at(box):
    latest = None
    for sensor in box.get("sensors") or []:
        if not isinstance(sensor, dict):
            continue
        measurement = sensor.get("lastMeasurement")
        if not isinstance(measurement, dict):
            continue
        try:
            stamp = datetime.fromisoformat(str(measurement.get("createdAt")))
        except ValueError:
            continue
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=UTC)
        latest = stamp if latest is None or stamp > latest else latest
    return latest


async def collect(client, settings, state=STATE):
    now = monotonic()
    full = await fetch_full_listing(client, settings)

    if state.discovered_at is None or now - state.discovered_at >= DISCOVERY_TTL_SECONDS:
        state.box_ids = await discover_box_ids(client, settings)
        state.discovered_at = now
        known = set(state.box_ids)
        state.dormant_until = {k: v for k, v in state.dormant_until.items() if k in known}
    if not state.box_ids and not full:
        raise SourceError("openSenseMap returned no boxes for the configured bounding box")

    wanted = [box_id for box_id in state.box_ids if box_id not in full]
    due = [box_id for box_id in wanted if state.dormant_until.get(box_id, 0) <= now]
    semaphore = asyncio.Semaphore(DETAIL_CONCURRENCY)
    base = settings.opensensemap_url.rstrip("/")

    async def detail(box_id):
        async with semaphore:
            try:
                box = await _get_json(client, f"{base}/{box_id}")
            except Exception as error:  # noqa: BLE001 - one box must not drop the cycle
                LOG.warning("openSenseMap box %s failed: %s", box_id, type(error).__name__)
                return None
        if not isinstance(box, dict) or box_id_of(box) != box_id:
            LOG.warning("openSenseMap box %s returned an unexpected document", box_id)
            return None
        return box

    details = await asyncio.gather(*(detail(box_id) for box_id in due))
    failures = sum(box is None for box in details)
    if due and failures == len(due) and not full:
        raise SourceError(f"All {failures} openSenseMap box requests failed")

    cutoff = datetime.now(UTC) - DORMANT_AFTER
    for box_id, box in zip(due, details, strict=True):
        if box is None:
            continue
        latest = latest_measurement_at(box)
        if latest is None or latest < cutoff:
            state.dormant_until[box_id] = now + DORMANT_RECHECK_SECONDS
        else:
            state.dormant_until.pop(box_id, None)

    payload = list(full.values()) + [box for box in details if box is not None]
    raw_bytes = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
    if len(raw_bytes) > MAX_BYTES:
        raise ValueError("Source response exceeds 30 MiB")
    return FetchResult(
        payload=payload,
        raw_bytes=raw_bytes,
        sha256=hashlib.sha256(raw_bytes).hexdigest(),
        mode="listing" if not due else "listing+details" if full else "details",
        discovered=len(set(state.box_ids) | set(full)),
        detail_requests=len(due),
        detail_failures=failures,
        dormant_skipped=len(wanted) - len(due),
    )


async def fetch(client, settings):
    async with asyncio.timeout(FETCH_TIMEOUT_SECONDS):
        return await collect(client, settings)
