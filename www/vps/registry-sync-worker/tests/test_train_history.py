import gzip
import hashlib
import json
import sys
import tempfile
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from db_support import DatabaseCase
from psycopg.types.json import Jsonb
from publications import publish
from reconstruction import reconstruction_tick
from train_history import (
    CROSSING_SOURCE,
    SOURCE,
    hour_changes,
    import_barriers,
    import_runs,
    manifest,
    prepare_run,
    service_day,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ops"))
from prepare_train_history import convert, epoch, gaps, line_name

BBOX = [49.55, 8.3, 49.8, 8.65]


def run(stops, key="77-2611302312", complete=True):
    return {"id": key, "line": "RB63", "number": "1", "destination": "B", "complete": complete, "stops": stops}


def stop(name, lat, lon, arrival, departure, late_in=0, late_out=0, skipped=False):
    return [name, lat, lon, arrival, departure, late_in, late_out, skipped]


def test_service_day_comes_from_the_negative_or_positive_run_id():
    assert service_day({"id": "-1317050770330864957-2611010001"}) == date(2026, 11, 1)


def test_through_train_gets_waypoints_but_a_train_outside_is_ignored():
    legs = manifest()["through_legs"]
    ma = stop("Mannheim Hbf", 49.479, 8.469, 0, 100, 60, 120)
    ffm = stop("Frankfurt(Main)Hbf", 50.107, 8.663, 2300, 2300, 180, None)
    unknown = [*ffm[:5], None, None, False]
    plan, reports = prepare_run(run([ma, ffm]), BBOX, legs)
    assert len(plan["stops"][0]["via"]) == 4
    assert reports == {"0": [60, 120, False], "1": [180, 180, False]}
    # No report is not the same as on time.
    assert prepare_run(run([ma, unknown]), BBOX, legs)[1] == {"0": [60, 120, False]}
    # A stop in between shows another route; a slow leg may be a diversion.
    assert prepare_run(run([ma, stop("Darmstadt Hbf", 49.87, 8.63, 1500, 1560), ffm]), BBOX, legs) is None
    assert prepare_run(run([ma, [*ffm[:3], 4000, 4000, 0, 0, False]]), BBOX, legs) is None


def test_hour_without_collected_data_is_unknown_instead_of_open():
    runs = [({"gate": [1000, 9000]}, "reported")]
    assert hour_changes("gate", runs, 3600, [[3600, 7200]]) == ([(3600, None)], "data_gap")
    changes, status = hour_changes("gate", runs, 0, [[3600, 7200]])
    assert status == "reported" and changes == [(0, 0), (880, 1), (940, 2), (1030, 0)]
    assert hour_changes("gate", runs, 7200, [])[0][0] == (7200, 0)


def source_row(number, name, planned, **values):
    return {"num": number, "name": name, "ap": planned, "dp": planned, "a2": planned, "d2": planned,
            "ac": False, "dc": False, "acr": False, "dcr": False, **values}


def test_preparation_orders_added_stops_and_drops_cancelled_stops_of_a_diversion():
    places = {n: (49.6, 8.4) for n in "ABCD"}
    at = lambda minute: datetime(2026, 11, 2, 12, minute)
    rows = [source_row(1, "A", at(0), acr=True, a2=at(5)), source_row(2, "B", at(10), ac=True, dc=True),
            source_row(3, "C", at(30)), source_row(100, "D", at(15)), source_row(4, "?", at(40))]
    stops, complete = convert(rows, places)
    assert [s[0] for s in stops] == ["A", "D", "C"]
    assert stops[0][5:] == [300, None, False]
    assert complete  # a cancelled stop is known, not missing
    stops, _ = convert(rows[:3], places)
    assert [s[7] for s in stops] == [False, True, False]


def test_repeated_autumn_hour_keeps_the_stop_order():
    places = {"A": (49.6, 8.4), "B": (49.6, 8.5)}
    rows = [source_row(1, "A", datetime(2026, 10, 25, 2, 50)), source_row(2, "B", datetime(2026, 10, 25, 2, 10))]
    rows[1]["ap"] = rows[1]["dp"] = datetime(2026, 10, 25, 3, 5)
    stops, _ = convert(rows, places)
    assert stops[1][3] - stops[0][3] == 75 * 60
    assert epoch(datetime(2026, 10, 25, 2, 10), stops[0][3]) - stops[0][3] == 20 * 60


def test_quiet_sunday_is_not_a_gap_but_a_failed_hour_is():
    start = datetime(2026, 11, 1)
    counts = {start + timedelta(hours=h): 30 if (start + timedelta(hours=h)).weekday() == 6 else 100 for h in range(672)}
    counts[datetime(2026, 11, 3, 12)] = 2
    del counts[datetime(2026, 11, 3, 13)]
    missing = gaps(counts, start, start + timedelta(hours=672))
    assert [(b - a) / 3600 for a, b in missing] == [2]


def test_line_names_are_the_same_in_every_month():
    assert line_name({"line_number": "63", "train_type": "RB"}, {}) == "RB63"
    assert line_name({"line_number": "35", "train_type": "vlx"}, {"35": "RB"}) == "RB35"
    assert line_name({"line_number": "RB 63", "train_type": None}, {}) == "RB63"
    assert line_name({"line_number": "22", "train_type": "ICE", "train_number": "1272"}, {"22": "RB"}) == "ICE 1272"


class TrainHistoryDatabaseTests(DatabaseCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "api/v1"))
        from measurement_migration import install

        await install(self.conn, shadow=False)
        digest = hashlib.sha256(b"x").hexdigest()
        await self.conn.execute(
            "INSERT INTO collected_payloads(sha256,size_bytes,content_type) VALUES(%s,1,'x')", (digest,))
        await publish(self.conn, {"id": "osm", "url": "https://example.org/", "max_age_seconds": 864000},
                      "map/layers/crossings", {
            "features": [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [8.45, 49.6]},
                          "properties": {"id": "gate", "name": "Gate", "barrier": "full"}}],
            "rail_edges": [[1, 2, [8.40, 49.6], [8.45, 49.6]], [2, 3, [8.45, 49.6], [8.50, 49.6]]],
        }, digest, datetime.now(UTC))

    def write(self, directory, start, runs, gaps=()):
        path = Path(directory) / "month.jsonl.gz"
        header = {"month": "2026-11", "from": start, "to": start + 86400, "gaps": list(gaps)}
        with gzip.open(path, "wt") as output:
            output.writelines(json.dumps(x) + "\n" for x in [header, *runs])
        return path

    async def test_import_is_additional_repeatable_and_invisible_to_the_live_correction(self):
        start = datetime(2026, 11, 2, tzinfo=UTC).timestamp()
        begin = start + 5 * 3600 + 1200
        ends = [("A", 49.6, 8.40), ("B", 49.6, 8.50)]
        late = run([stop(*ends[0], begin, begin, None, 600), stop(*ends[1], begin + 600, begin + 600, 1200, None)],
                   "1-2611020620")
        gone = run([stop(*ends[0], begin, begin, skipped=True), stop(*ends[1], begin + 600, begin + 600, skipped=True)],
                   "2-2611020620")
        # An unfinished live run and its entity must stay untouched.
        now = datetime.now(UTC)
        await self.conn.execute(
            """INSERT INTO movement_runs(source_id,service_date,run_key,trip_id,starts_at,ends_at,plan)
            VALUES('rail',%s,'k','t',%s,%s,%s)""",
            (now.date(), now, now + timedelta(hours=1), Jsonb({"line": "x"})))
        with tempfile.TemporaryDirectory() as directory:
            path = self.write(directory, start, [late, gone], [[start + 9 * 3600, start + 10 * 3600]])
            self.assertEqual(await import_runs(self.conn, path, pack=False), 2)
            self.assertEqual(await import_runs(self.conn, path, pack=False), 0)
        self.assertGreater(await import_barriers(self.conn), 0)
        self.assertEqual(await import_barriers(self.conn), 0)
        entity = f"movement:{SOURCE}:2026-11-02:1-2611020620"
        first, last, count = await (await self.conn.execute(
            """SELECT min(r.observed_at),max(r.observed_at),count(*) FROM readings r JOIN measurement_definitions d
            ON d.id=r.measurement_id WHERE d.entity_id=%s AND d.metric='latitude' AND d.basis='model'""",
            (entity,))).fetchone()
        self.assertEqual((first.timestamp(), last.timestamp()), (begin + 600, begin + 1790))
        self.assertEqual(count, 120)
        self.assertEqual(await self.scalar("SELECT metadata->>'reconstruction' FROM entities WHERE id LIKE %s",
                                           (f"movement:{SOURCE}:%:2-%",)), "cancelled")
        rows = dict(await (await self.conn.execute(
            """SELECT extract(epoch FROM r.observed_at)::int-%s,r.value::int FROM readings r
            JOIN measurement_definitions d ON d.id=r.measurement_id WHERE d.source_id=%s""",
            (round(begin), CROSSING_SOURCE))).fetchall())
        passage = 600 + 600 // 2 + 300  # left ten minutes late, twenty-minute run
        self.assertEqual({t: rows[t] for t in (passage - 120, passage - 60, passage + 30)},
                         {passage - 120: 1, passage - 60: 2, passage + 30: 0})
        self.assertIsNone(rows[round(start + 9 * 3600 - begin)])
        # Imported runs neither feed nor block the correction of current trains.
        await self.conn.execute("DELETE FROM movement_runs WHERE source_id='rail'")
        self.assertEqual(await reconstruction_tick(self.conn, ["rail"], now), {"runs": 0, "barrier_hours": 0})
        self.assertEqual(await self.scalar("SELECT count(*) FROM movement_runs WHERE source_id=%s", (SOURCE,)), 2)
