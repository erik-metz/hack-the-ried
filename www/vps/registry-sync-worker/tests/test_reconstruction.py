from itertools import pairwise

import pytest
from google.transit import gtfs_realtime_pb2
from gtfs import through_vias, trajectory
from rail_geometry import RailGeometry
from realtime import is_cancelled, reported_delay, stop_reports
from reconstruction import (
    actual_stops,
    actual_trajectory,
    barrier_changes,
    regional_plan,
    run_key,
    running_times,
    samples,
)

STOPS = [
    {"stop_id": str(i), "sequence": i, "arrival": 1000 * i, "departure": 1000 * i + 60,
     "lat": 49.6, "lon": 8.40 + 0.05 * i}
    for i in range(1, 5)
]
PLAN = {"line": "RB", "destination": "Ziel", "bbox": [49.5, 8.3, 49.7, 8.7], "stops": STOPS}


def trip_update(*items, relation=0):
    update = gtfs_realtime_pb2.TripUpdate()
    update.trip.schedule_relationship = relation
    for sequence, arrival, departure, relationship in items:
        item = update.stop_time_update.add(stop_sequence=sequence)
        item.schedule_relationship = relationship
        if arrival is not None:
            item.arrival.delay = arrival
        if departure is not None:
            item.departure.delay = departure
    return update


def test_omitted_stops_inherit_the_previous_delay_but_earlier_stops_stay_unknown():
    reports = stop_reports(trip_update((2, None, 120, 0), (4, 60, None, 0)), STOPS)
    assert reports == {2: [120, 120, False], 3: [120, 120, False], 4: [60, 60, False]}
    # NO_DATA ends the propagation; an implausible value is not a delay.
    assert stop_reports(trip_update((1, 0, 60, 0), (2, None, None, 2)), STOPS) == {1: [0, 60, False]}
    assert stop_reports(trip_update((1, None, 10**6, 0)), STOPS) == {}


def test_live_delay_uses_next_stop_and_does_not_fall_back_to_zero_after_the_last():
    update = trip_update((1, None, 60, 0), (3, 300, 300, 0))
    assert reported_delay(update, {"stop_times": STOPS}, 1500)[0] == 60
    assert reported_delay(update, {"stop_times": STOPS}, 2500)[0] == 300
    assert reported_delay(update, {"stop_times": STOPS}, 9000)[0] == 300


def test_trip_with_only_skipped_stops_is_cancelled():
    metadata = {"stop_times": STOPS}
    everything = trip_update(*[(i, None, None, 1) for i in range(1, 5)])
    assert is_cancelled(everything, metadata, stop_reports(everything, STOPS))
    partial = trip_update((4, None, None, 1))
    assert not is_cancelled(partial, metadata, stop_reports(partial, STOPS))
    assert is_cancelled(trip_update(relation=3), metadata, {})
    assert actual_stops(PLAN, stop_reports(everything, STOPS)) == ([], "cancelled")


def test_delay_changes_along_the_route_and_unreported_stops_use_the_nearest_report():
    anchors, status = actual_stops(PLAN, {"2": [300, 360, False], "3": [120, 120, False]})
    assert status == "partly_reported"
    assert [a["actual"] for a in anchors] == [[1360, 1360], [2300, 2420], [3120, 3180], [4120, 4120]]
    points, _ = actual_trajectory(anchors, None)
    middle = min(points, key=lambda p: abs(p[0] - 2770))
    assert 120 < middle[3] < 360  # recovers part of the delay on the way
    assert actual_stops(PLAN, {})[1] == "schedule_only"


def test_partly_cancelled_run_ends_early_and_skipped_middle_stop_is_passed():
    anchors, status = actual_stops(PLAN, {"1": [0, 0, False], "2": [None, None, True],
                                          "3": [60, 60, False], "4": [None, None, True]})
    assert status == "reported"
    assert len(anchors) == 3
    assert not anchors[1]["stopped"] and anchors[1]["actual"][0] == anchors[1]["actual"][1]
    assert anchors[-1]["actual"][0] == 3060


def test_contradictory_rounded_reports_never_run_backwards():
    anchors, _ = actual_stops(PLAN, {"1": [0, 1500, False], "2": [0, 0, False], "3": [0, 0, False], "4": [0, 0, False]})
    times = [t for a in anchors for t in a["actual"]]
    assert times == sorted(times)
    points, _ = actual_trajectory(anchors, None)
    assert all(a[0] < b[0] for a, b in pairwise(points))


def test_trains_accelerate_and_brake_only_at_halts():
    lengths = [0, 100, 1000, 1900, 2000]
    times = running_times(lengths, 120, True, True)
    assert times[0] == 0 and times[-1] == pytest.approx(120)
    assert times[1] > 120 * 100 / 2000  # slower than average just after starting
    assert times[2] == pytest.approx(60)
    assert times == sorted(times)
    assert running_times(lengths, 120, False, False) == [6 * x / 100 for x in lengths]
    # Too short for this acceleration: constant speed instead of invalid times.
    assert running_times(lengths, 60, True, True)[2] == pytest.approx(30)


def test_samples_use_the_live_grid_and_stay_inside_the_region():
    anchors, _ = actual_stops(PLAN, {})
    points, _ = actual_trajectory(anchors, None)
    rows = samples(points, [49.5, 8.3, 49.7, 8.52])
    assert rows and all(t % 10 == 0 and lon <= 8.52 for t, _, lon, _, _ in rows)
    assert {speed for t, _, _, speed, _ in rows if 2000 <= t < 2060} == {0}
    assert max(speed for *_, speed, _ in rows) < 20


def test_barrier_changes_cover_the_window_and_mark_missing_trains():
    assert barrier_changes([1000], 0, 3600) == [(0, 0), (880, 1), (940, 2), (1030, 0), (3600, 0)]
    # A second train keeps the barrier closed; after two hours nothing is known.
    assert barrier_changes([1000, 1080], 900, 1200) == [(900, 1), (940, 2), (1110, 0), (1200, 0)]
    # Opening for a few seconds between two trains is not plausible.
    assert barrier_changes([1000, 1140], 900, 1300) == [(900, 1), (940, 2), (1170, 0), (1300, 0)]
    assert barrier_changes([1000], 7200, 10800) == [(7200, 0), (8200, None), (10800, None)]
    assert barrier_changes([], 0, 3600) == [(0, None), (3600, None)]


def test_through_train_gets_waypoints_in_both_directions_unless_diverted():
    stops = {"m": {"stop_name": "M"}, "f": {"stop_name": "F"}}
    def rows(first, second, end):
        return [{"stop_id": first, "stop_sequence": "0", "arrival_time": "10:00:00", "departure_time": "10:00:00"},
                {"stop_id": second, "stop_sequence": "1", "arrival_time": end, "departure_time": end}]
    legs = [{"between": ["M", "F"], "max_minutes": 45, "via": [[49.6, 8.4, 0.25], [49.7, 8.4, 0.5]]}]
    vias = through_vias(stops, {"up": rows("m", "f", "10:40:00"), "down": rows("f", "m", "10:40:00"),
                                "diverted": rows("m", "f", "11:10:00")}, legs)
    assert vias == {("up", "0"): legs[0]["via"], ("down", "0"): [[49.7, 8.4, 0.5], [49.6, 8.4, 0.75]]}
    points = trajectory([
        {"lat": 49.4, "lon": 8.4, "arrival_time": "00:00:00", "departure_time": "00:00:00", "via": legs[0]["via"]},
        {"lat": 50.0, "lon": 8.4, "arrival_time": "00:40:00", "departure_time": "00:40:00"}], [], 0)
    assert [p[0] for p in points] == [0, 600, 1200, 2400]


def test_plan_is_trimmed_to_the_region_and_recognised_after_renumbering():
    metadata = {"line": "S9", "display_bbox": [49.5, 8.48, 49.7, 8.52], "stop_times": STOPS}
    plan = regional_plan(metadata)
    assert [s["sequence"] for s in plan["stops"]] == [1, 2, 3]
    renumbered = {**metadata, "stop_times": [{**s, "sequence": s["sequence"] + 5, "stop_id": "x"} for s in STOPS]}
    assert run_key(regional_plan(renumbered)) == run_key(plan)
    assert regional_plan({**metadata, "display_bbox": [0, 0, 1, 1]}) is None
    # Schedules imported before stop coordinates were stored are skipped.
    assert regional_plan({**metadata, "stop_times": [{"sequence": 1}, {"sequence": 2}]}) is None


def test_waypoints_follow_the_delay_and_the_track():
    geometry = RailGeometry([[1, 2, [8.41, 49.6], [8.43, 49.601]], [2, 3, [8.43, 49.601], [8.45, 49.6]]])
    stops = [{"sequence": 0, "lat": 49.5, "lon": 8.4, "arrival": 0, "departure": 0,
              "via": [[49.6, 8.41, 0.25], [49.6, 8.45, 0.5]]},
             {"sequence": 1, "lat": 49.9, "lon": 8.5, "arrival": 2400, "departure": 2400}]
    anchors, status = actual_stops({**PLAN, "stops": stops}, {"0": [None, 600, False], "1": [600, 600, False]})
    assert status == "reported"
    assert [a["actual"][0] for a in anchors] == [600, 1200, 1800, 3000]
    _, supported = actual_trajectory(anchors, geometry)
    assert len(supported) == 1 and (49.601, 8.43) in {tuple(p[1:3]) for p in supported[0]}
