"""Extract regional train runs from the public "deutsche-bahn-data" monthly files.

Runs on any computer, not on the VPS. Needs `pip install duckdb tzdata`. Download the
monthly files completely first; many small remote reads hit the host's rate limit:

  https://huggingface.co/datasets/piebro/deutsche-bahn-data (CC BY 4.0, Deutsche Bahn)
  monthly_processed_data/data-YYYY-MM.parquet         planned and last known times
  monthly_processed_data_change/data-YYYY-MM.parquet  tells a report from a mere plan

  python prepare_train_history.py --month 2026-10 --processed P-10 P-11 \
      --change C-10 C-11 --gtfs rv.zip fv.zip --out 2026-10.jsonl.gz

Also pass the following month if it exists: trains running at midnight are split.
The GTFS.de archives only supply station coordinates. The result is the input of
registry-sync-worker/train_history.py.
"""

import argparse
import csv
import gzip
import io
import json
import statistics
import zipfile
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta
from itertools import groupby
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
BBOX = (49.55, 8.3, 49.8, 8.65)
# Long-distance trains pass the region between these stops without halting.
LEG_STOPS = {"Mannheim Hbf", "Frankfurt(Main)Hbf", "Frankfurt(M) Flughafen Fernbf"}
REGIONAL = {"RB", "RE", "S", "IRE", "MEX"}
LONG_DISTANCE = {"ICE", "IC", "EC", "ECE", "TGV", "RJ", "RJX", "NJ", "EN", "FLX"}
GAP_SHARE = 0.7  # of the quietest usual day type at the same hour


def stations(archives):
    """Name -> coordinates; the median ignores a distant stop with the same name."""
    found = defaultdict(list)
    for path in archives:
        with zipfile.ZipFile(path) as archive, archive.open("stops.txt") as raw:
            for row in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")):
                if row["stop_lat"] and row["stop_lon"]:
                    found[row["stop_name"]].append((float(row["stop_lat"]), float(row["stop_lon"])))
    return {n: sorted(p)[len(p) // 2] for n, p in found.items()}


def epoch(value, after=None):
    """German local time; the repeated autumn hour follows from the stop order."""
    time = value.replace(tzinfo=BERLIN).timestamp()
    if after is not None and time < after:
        later = value.replace(tzinfo=BERLIN, fold=1).timestamp()
        return later if later >= after else time
    return time


def line_name(row, prefixes):
    """"RB63" in every month: older files only contain "63" and vlexx trains "vlx"."""
    line = (row["line_number"] or "").replace(" ", "")
    kind = row["train_type"] or ""
    if not line or kind in LONG_DISTANCE:
        return f"{kind} {row['train_number'] or ''}".strip()
    if line.isdigit():
        return (kind if kind in REGIONAL else prefixes.get(line, "")) + line
    return line


def delay(planned, changed, reported):
    """Seconds, or None without a report. Wall-clock times of one stop share the offset."""
    if not reported or planned is None or changed is None:
        return None
    value = round((changed - planned).total_seconds())
    return value if -1800 <= value <= 43200 else None


def convert(rows, places):
    """Stops of one run in planned order; added stops are numbered from 100."""
    rows = [r for r in rows if r["ap"] or r["dp"]]
    rows.sort(key=lambda r: (r["ap"] or r["dp"], r["dp"] or r["ap"], r["num"]))
    stops = []
    numbers = []
    previous = None
    for row in rows:
        if row["name"] not in places:
            continue
        arrival = epoch(row["ap"] or row["dp"], previous)
        departure = max(arrival, epoch(row["dp"] or row["ap"], arrival))
        previous = departure
        skipped = (row["ac"] or row["ap"] is None) and (row["dc"] or row["dp"] is None)
        lat, lon = places[row["name"]]
        stops.append([row["name"], round(lat, 6), round(lon, 6), arrival, departure,
                      delay(row["ap"], row["a2"], row["acr"]),
                      delay(row["dp"], row["d2"], row["dcr"]), bool(skipped)])
        numbers.append(row["num"])
    if any(n >= 100 and not s[7] for n, s in zip(numbers, stops)):
        # Diverted: the train did not pass its cancelled stops.
        stops = [s for s in stops if not s[7]]
    regular = sorted(n for n in numbers if n < 100)
    complete = not regular or regular[-1] - regular[0] + 1 == len(regular)
    return stops, complete


def day_type(time):
    return max(4, time.weekday())  # Monday to Friday, Saturday, Sunday


def gaps(counts, start, end):
    """Hours in which the nationwide collection failed, as [start, end] epochs.

    Few trains run on Sunday mornings and holidays. So every hour is compared with
    the quietest type of day instead of the average.
    """
    usual = {
        h: min(statistics.median([n for t, n in counts.items() if (t.hour, day_type(t)) == (h, kind)] or [0])
               for kind in (4, 5, 6))
        for h in range(24)
    }
    result = []
    hour = start
    while hour < end:
        if counts.get(hour, 0) < GAP_SHARE * usual[hour.hour]:
            begin = hour.replace(tzinfo=BERLIN).timestamp()
            finish = (hour + timedelta(hours=1)).replace(tzinfo=BERLIN).timestamp()
            if result and result[-1][1] == begin:
                result[-1][1] = finish
            else:
                result.append([begin, finish])
        hour += timedelta(hours=1)
    return result


def main():
    import duckdb  # only this step needs it

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--month", required=True)
    parser.add_argument("--processed", nargs="+", required=True)
    parser.add_argument("--change", nargs="+", required=True)
    parser.add_argument("--gtfs", nargs="+", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    start = datetime.strptime(args.month, "%Y-%m")
    end = (start + timedelta(days=32)).replace(day=1)
    places = stations(args.gtfs)
    south, west, north, east = BBOX
    region = [n for n, (lat, lon) in places.items() if south <= lat <= north and west <= lon <= east]
    db = duckdb.connect()
    db.execute("CREATE TABLE places AS SELECT unnest(?::text[]) AS name", [region])
    db.execute("CREATE TABLE legs AS SELECT unnest(?::text[]) AS name", [sorted(LEG_STOPS)])
    run = "regexp_replace(id,'-[0-9]+$','')"
    # The run ID ends with its planned start, which assigns every run to one month.
    db.execute(f"""CREATE TABLE stops AS WITH source AS (
            SELECT *,{run} AS run FROM read_parquet(?)
            WHERE COALESCE(train_type,'')<>'Bus' AND regexp_extract(id,'-([0-9]{{4}})[0-9]{{6}}-[0-9]+$',1)=?
        ), chosen AS (
            SELECT run FROM source WHERE xml_station_name IN (SELECT name FROM places)
            UNION SELECT run FROM source WHERE train_type=ANY(?)
            GROUP BY run HAVING count(DISTINCT xml_station_name) FILTER (
                WHERE xml_station_name IN (SELECT name FROM legs))>1
        ) SELECT DISTINCT ON(id) * FROM source WHERE run IN (SELECT run FROM chosen) ORDER BY id,time DESC""", [args.processed, f"{start:%y%m}", sorted(LONG_DISTANCE)])
    db.execute(f"""CREATE TABLE reported AS SELECT id,bool_or(arrival_change_time IS NOT NULL) AS acr,
        bool_or(departure_change_time IS NOT NULL) AS dcr FROM read_parquet(?)
        WHERE {run} IN (SELECT run FROM stops) GROUP BY id""", [args.change])
    counts = dict(db.execute("""SELECT date_trunc('hour',COALESCE(arrival_planned_time,departure_planned_time)) AS h,
        count(*) FROM read_parquet(?) WHERE COALESCE(train_type,'')<>'Bus' AND h>=? AND h<?
        GROUP BY h""", [args.processed, start, end]).fetchall())
    missing = gaps(counts, start, end)
    cursor = db.execute("""SELECT s.run,train_line_station_num AS num,xml_station_name AS name,
        train_type,train_number,line_number,final_destination_station AS destination,
        arrival_is_canceled AS ac,departure_is_canceled AS dc,arrival_planned_time AS ap,
        arrival_change_time AS a2,departure_planned_time AS dp,departure_change_time AS d2,
        COALESCE(acr,FALSE) AS acr,COALESCE(dcr,FALSE) AS dcr
        FROM stops s LEFT JOIN reported r USING(id) ORDER BY s.run,num""")
    columns = [c[0] for c in cursor.description]
    rows = [dict(zip(columns, r)) for r in cursor.fetchall()]
    kinds = defaultdict(Counter)
    for row in rows:
        if row["train_type"] in REGIONAL and row["line_number"]:
            kinds[row["line_number"]][row["train_type"]] += 1
    prefixes = {line: counter.most_common(1)[0][0] for line, counter in kinds.items()}
    written = 0
    runs = []
    for key, group in groupby(rows, lambda r: r["run"]):
        group = list(group)
        stops, complete = convert(group, places)
        if len(stops) < 2:
            continue
        # A missing hour may have cut off the beginning or end.
        if any(begin < stops[-1][4] + 3600 and finish > stops[0][3] - 3600 for begin, finish in missing):
            complete = False
        first = group[0]
        runs.append({"id": key, "line": line_name(first, prefixes), "number": first["train_number"],
                     "destination": next((r["destination"] for r in group if r["destination"]), stops[-1][0]),
                     "complete": complete, "stops": stops})
    runs.sort(key=lambda r: r["stops"][0][3])
    with gzip.open(args.out, "wt", encoding="utf-8") as output:
        json.dump({"month": args.month, "from": epoch(start), "to": epoch(end), "gaps": missing,
                   "created_at": datetime.now(UTC).isoformat()}, output)
        output.write("\n")
        for item in runs:
            json.dump(item, output, ensure_ascii=False, separators=(",", ":"))
            output.write("\n")
            written += 1
    print(args.month, written, "runs,", round(sum(b - a for a, b in missing) / 3600), "missing hours")


if __name__ == "__main__":
    main()
