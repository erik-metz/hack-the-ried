"""Collect source-timestamped dashboard observations."""

import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path
from time import monotonic
from urllib.parse import urlsplit

import httpx
import psycopg
from config import Settings
from health import write_json
from normalize import normalize
from runtime import cli
from runtime import run as run_loop
from source import fetch_dashboards
from storage import ingest, record_attempt

LOG = logging.getLogger(__name__)
SOURCE_ID = "smartcity"
# Proven-in-telemetry observations, kept across cycles of this process.
ARCHIVED = {}


def dashboard_id(url):
    return urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1]


def freshness(observations, now, stale_seconds, ignored_dashboards=frozenset()):
    """Return (newest per dashboard, partial message or None).

    Dashboards in ``ignored_dashboards`` count for the overall newest
    observation but are not reported as stale on their own.
    """
    newest = {}
    for item in observations:
        dashboard = dashboard_id(item.source_url)
        if dashboard not in newest or item.observed_at > newest[dashboard]:
            newest[dashboard] = item.observed_at
    if not observations:
        return newest, "no_accepted_observations"
    if not stale_seconds:
        return newest, None
    limit = timedelta(seconds=stale_seconds)
    latest = max(newest.values())
    if now - latest > limit:
        return newest, f"upstream_stale: newest observation {latest.isoformat()}"
    stale = [
        f"dashboard {dashboard} newest observation {observed.isoformat()}"
        for dashboard, observed in sorted(newest.items())
        if now - observed > limit and dashboard not in ignored_dashboards
    ]
    return newest, ("upstream_stale: " + "; ".join(stale)) if stale else None


def error_stage(error):
    if isinstance(error, httpx.HTTPError):
        return "acquisition"
    if isinstance(error, psycopg.Error):
        return "storage"
    return "processing"


async def record_failure(settings, error):
    response = getattr(error, "response", None)
    attempt = {
        "source_id": SOURCE_ID,
        "http_status": response.status_code
        if isinstance(error, httpx.HTTPStatusError)
        else None,
        "status": "failed",
        "error": type(error).__name__,
        "error_stage": error_stage(error),
    }
    try:
        async with (
            await psycopg.AsyncConnection.connect(**settings.db) as conn,
            conn.transaction(),
            conn.cursor() as cur,
        ):
            await record_attempt(cur, attempt)
    except (OSError, psycopg.Error):
        LOG.warning("Cannot record Smart City collection attempt")


def report(result, now):
    return {
        "fetched_at": now.isoformat(),
        "entities_seen": result.entity_count,
        "observations": len(result.observations),
        "sensors": len({r.sensor_id for r in result.observations}),
        "skipped": dict(result.skipped),
        "source_observations": [
            {
                "sensor_id": r.sensor_id,
                "entity_id": r.entity_id,
                "metric": r.metric,
                "value": r.value,
                "unit": r.unit,
                "observed_at": r.observed_at.isoformat(),
                "age_seconds": max(0, int((now - r.observed_at).total_seconds())),
            }
            for r in result.observations
        ],
    }


async def poll_cycle(client, settings, *, raw=None, dry_run=False):
    try:
        return await collect(client, settings, raw=raw, dry_run=dry_run)
    except Exception as error:
        if not dry_run:
            await record_failure(settings, error)
        raise


async def collect(client, settings, *, raw=None, dry_run=False):
    started = monotonic()
    payload = await fetch_dashboards(client, settings) if raw is None else raw
    now = datetime.now(UTC)
    fetched = monotonic()
    result = normalize(
        payload,
        settings.tenant,
        settings.dashboard_url,
        now,
        settings.entity_ids,
        settings.metrics,
    )
    summary = report(result, now)
    normalized = monotonic()
    newest, problem = freshness(
        result.observations,
        now,
        settings.stale_seconds,
        settings.stale_ignored_dashboards,
    )
    summary.update(
        outcome="partial" if problem else "success",
        outcome_detail=problem,
        dashboard_latest_observed_at={k: v.isoformat() for k, v in newest.items()},
        accepted=len(result.observations),
        complete=True,
        source_coverage=[settings.dashboard_url, *settings.additional_dashboard_urls],
        latest_observed_at=max(
            (r.observed_at for r in result.observations), default=None
        ),
    )
    if dry_run:
        return summary
    # Diagnostic persistence is independent of ingestion success.
    try:
        write_json(Path(settings.state_dir) / "latest-dashboard.json", payload)
    except OSError:
        LOG.exception("Could not write diagnostic snapshot")
    async with await psycopg.AsyncConnection.connect(**settings.db) as conn:
        summary["ingestion"] = dict(
            await ingest(
                conn,
                result.observations,
                attempt={
                    "source_id": SOURCE_ID,
                    "http_status": 200 if raw is None else None,
                    "status": summary["outcome"],
                    "error": problem,
                    "error_stage": (
                        None
                        if problem is None
                        else "processing"
                        if not result.observations
                        else "acquisition"
                    ),
                    "item_count": len(result.observations),
                    "item_count_unit": "observations",
                },
                archived=ARCHIVED,
            )
        )
    summary["durations_seconds"] = {
        "fetch": fetched - started,
        "normalize": normalized - fetched,
        "persist": monotonic() - normalized,
    }
    if not result.observations:
        LOG.warning(
            "No accepted observations; check source schema, timestamps and filters"
        )
    elif problem:
        LOG.warning("Cycle reported as partial: %s", problem)
    return summary


async def run(settings, once=False, dry_run=False, input_file=None):
    await run_loop(
        settings,
        poll_cycle,
        "SmartCityCollector",
        once=once,
        dry_run=dry_run,
        input_file=input_file,
    )


if __name__ == "__main__":
    cli(Settings.from_env, run)
