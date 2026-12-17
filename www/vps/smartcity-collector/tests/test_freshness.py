import sys
import unittest
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import freshness
from normalize import normalize
from test_normalize import NOW, URL, dashboard

OTHER = "https://dashboard-service.smartcity-system.de/dashboards/traffic?x=1"


class FreshnessTests(unittest.TestCase):
    def setUp(self):
        self.item = normalize(dashboard(), "buerstadt", URL, NOW).observations[0]

    def test_recent_observations_are_success(self):
        newest, problem = freshness([self.item], NOW + timedelta(hours=5), 21600)
        self.assertIsNone(problem)
        self.assertEqual(newest, {"overview": NOW})

    def test_frozen_upstream_is_partial_with_newest_timestamp(self):
        _, problem = freshness([self.item], NOW + timedelta(days=15), 21600)
        self.assertEqual(
            problem, f"upstream_stale: newest observation {NOW.isoformat()}"
        )

    def test_one_frozen_dashboard_is_partial_and_named(self):
        old = replace(self.item, source_url=OTHER)
        fresh = replace(self.item, observed_at=NOW + timedelta(days=2))
        _, problem = freshness([old, fresh], NOW + timedelta(days=2, hours=1), 21600)
        self.assertEqual(
            problem,
            f"upstream_stale: dashboard traffic newest observation {NOW.isoformat()}",
        )

    def test_ignored_dashboard_is_not_reported_alone(self):
        old = replace(self.item, source_url=OTHER)
        fresh = replace(self.item, observed_at=NOW + timedelta(days=2))
        later = NOW + timedelta(days=2, hours=1)
        self.assertIsNone(
            freshness([old, fresh], later, 21600, frozenset({"traffic"}))[1]
        )
        # An ignored dashboard still cannot hide a frozen provider overall.
        _, problem = freshness(
            [old], NOW + timedelta(days=15), 21600, frozenset({"traffic"})
        )
        self.assertTrue(problem.startswith("upstream_stale: newest observation"))

    def test_newest_per_dashboard_not_oldest_counts(self):
        older = replace(self.item, observed_at=NOW - timedelta(days=30))
        _, problem = freshness([older, self.item], NOW + timedelta(hours=1), 21600)
        self.assertIsNone(problem)

    def test_disabled_check_and_empty_cycles(self):
        self.assertIsNone(freshness([self.item], NOW + timedelta(days=99), 0)[1])
        self.assertEqual(freshness([], NOW, 21600)[1], "no_accepted_observations")


if __name__ == "__main__":
    unittest.main()
