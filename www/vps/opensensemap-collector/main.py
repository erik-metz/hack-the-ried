"""Collect complete openSenseMap sensor snapshots and persist them atomically."""

from dataclasses import asdict
from datetime import UTC, datetime
from time import monotonic

import psycopg
from config import Settings
from normalize import normalize
from runtime import cli
from runtime import run as run_loop
from source import fetch
from storage import persist_boxes


def cycle_outcome(observations, detail_failures):
    """Collection status of a cycle whose source was reachable.

    Zero observations is never a success: the source answered, but nothing
    usable was stored (see collection-status-contract.md).
    """
    if not observations:
        return {
            "status": "partial",
            "item_count": 0,
            "error": "No usable openSenseMap observations produced"
            + (f"; {detail_failures} box requests failed" if detail_failures else ""),
            "error_stage": "acquisition" if detail_failures else "processing",
        }
    if detail_failures:
        return {
            "status": "partial",
            "item_count": observations,
            "error": f"{detail_failures} openSenseMap box requests failed",
            "error_stage": "acquisition",
        }
    return {"status": "success", "item_count": observations, "error": None, "error_stage": None}


async def poll_cycle(client, settings, *, raw=None, dry_run=False):
    started = monotonic()
    source = None
    if raw is None:
        source = await fetch(client, settings)
        payload, raw_bytes, sha256 = source.payload, source.raw_bytes, source.sha256
    else:
        payload = raw
        raw_bytes = None
        sha256 = None
    fetched_at = datetime.now(UTC)
    fetched = monotonic()
    boxes, skipped = normalize(payload, settings)
    normalized = monotonic()
    total_measurements = sum(len(b.measurements) for b in boxes)
    summary = {
        "fetched_at": fetched_at.isoformat(),
        "accepted": len(boxes),
        "total_measurements": total_measurements,
        "skipped": skipped,
        "bbox": [settings.min_lon, settings.min_lat, settings.max_lon, settings.max_lat],
        "complete": True,
    }
    if source is not None:
        summary["source"] = {
            "mode": source.mode,
            "discovered": source.discovered,
            "detail_requests": source.detail_requests,
            "detail_failures": source.detail_failures,
            "dormant_skipped": source.dormant_skipped,
        }
    failures = source.detail_failures if source is not None else 0
    outcome = cycle_outcome(total_measurements, failures)
    summary["collection"] = outcome
    if dry_run:
        return {
            **summary,
            "records": [asdict(b) for b in boxes],
        }
    async with await psycopg.AsyncConnection.connect(**settings.db) as conn:
        summary["ingestion"] = await persist_boxes(
            conn,
            boxes,
            settings,
            fetched_at,
            payload_bytes=raw_bytes,
            payload_sha256=sha256,
            outcome=outcome,
        )
    summary["durations_seconds"] = {
        "fetch": fetched - started,
        "normalize": normalized - fetched,
        "persist": monotonic() - normalized,
    }
    return summary


async def run(settings, **options):
    await run_loop(settings, poll_cycle, "OpenSenseMapCollector", **options)


if __name__ == "__main__":
    cli(Settings.from_env, run)
