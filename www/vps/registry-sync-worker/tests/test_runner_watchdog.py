"""A hung source run is stopped, recorded as failed and releases its lock."""

import asyncio
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
import runner
from db_support import DatabaseCase

SOURCE = {"id": "hung-source", "adapter": "json", "enabled": True,
          "url": "https://example.org/data.json", "interval_seconds": 60,
          "run_timeout_seconds": 0.2}


def test_run_timeout_prefers_explicit_then_budget_then_default():
    assert runner.run_timeout_seconds({"run_timeout_seconds": 45}) == 45
    assert runner.run_timeout_seconds({"run_budget_seconds": 900}) == 900 + runner.RUN_BUDGET_GRACE_SECONDS
    assert runner.run_timeout_seconds({}) == runner.DEFAULT_RUN_TIMEOUT_SECONDS


def test_error_stage_separates_watchdog_from_storage_timeouts():
    assert runner.error_stage(runner.RunTimeout()) == "processing"
    assert runner.error_stage(TimeoutError()) == "storage"


@pytest.mark.parametrize("value", [0, 5, "60", True])
def test_manifest_rejects_invalid_run_timeout(value):
    with tempfile.TemporaryDirectory() as root:
        path = Path(root) / "sources.json"
        path.write_text(json.dumps({"sources": [{**SOURCE, "run_timeout_seconds": value}]}))
        with patch.dict("os.environ", {"SOURCE_MANIFEST": str(path)}), pytest.raises(ValueError):
            runner.sources()


def test_production_manifest_bounds_zakb_runs():
    zakb = next(s for s in runner.sources() if s["adapter"] == "zakb")
    assert runner.run_timeout_seconds(zakb) < runner.DEFAULT_RUN_TIMEOUT_SECONDS


class WatchdogDatabaseTests(DatabaseCase):
    async def test_hung_adapter_is_recorded_failed_and_source_runs_again(self):
        from config import Settings

        calls = []

        async def hang(conn, client, source):
            calls.append(source["id"])
            if len(calls) == 1:
                await asyncio.sleep(30)
            return "success"

        settings = Settings(db=self.db, state_dir=tempfile.mkdtemp())
        with patch.dict(runner.ADAPTERS, {"json": hang}):
            first = await asyncio.wait_for(runner.collect(SOURCE, settings), 5)
            second = await asyncio.wait_for(runner.collect(SOURCE, settings), 5)
        self.assertEqual(first["status"], "failed")
        self.assertEqual(second["status"], "success")
        self.assertEqual(
            await self.scalar(
                "SELECT error || '/' || error_stage FROM collection_attempts WHERE source_id=%s AND status='failed'",
                (SOURCE["id"],),
            ),
            "RunTimeout/processing",
        )
