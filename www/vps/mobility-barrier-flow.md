# Persisted mobility and barrier estimates

The registry sync worker is the single shared predictor. Every ten seconds it
interpolates collected GTFS/ZAKB trajectories and stores positions. If the
canonical measurement core is installed, `store_position` writes latitude,
longitude, speed and delay through `write_movement_position`, even without shadow
triggers. Existing enabled shadow triggers remain the writer on shadow deployments.
Values are in `entities`, `measurement_definitions`, `readings`; `latest_readings`
is their current-value cache. The legacy position compatibility tables remain.

The same tick estimates barrier states from the persisted train trajectories
used for these positions. OSM railway nodes qualify only with a documented
`crossing:barrier=yes/full/half/double_half`. Nearby (at most 30 m) nodes with the
same name and barrier type represent one site, preserving their OSM member IDs.
Unbarriered and undocumented crossings are excluded. Distinct nearby sites are
clustered at smaller map scales and can be expanded.

The train shape must either be supplied by the provider or routed on connected
OSM passenger railway edges, and pass within 25 m of a site. Missing provider
shapes use the regional OSM extract: station endpoints must be within 250 m of
the network and the connected path must not exceed 1.8 times the direct distance
plus 500 m. Sidings are excluded. The same routed segments drive vehicle GPS
interpolation and barrier passages. Unsupported segments, stop-to-stop chords,
bus trajectories and waste tours never drive barrier states.
The estimate uses the projected passage time plus collected delay: warning from
120 seconds before passage, closed from 60 seconds before until 30 seconds after.
Overlapping train windows keep the barrier closed. Fresh, uncancelled stored
train schedules within two hours either side of the tick supply the model inputs,
so a site can be estimated open between services. Missing applicable route input
produces a NULL/missing reading, not an open state. Freight and other unscheduled
services, actual barrier control lead times and train lengths are not fully covered.
These are visibly labelled estimates, never operational clearance information.

Each site has a canonical `crossing:osm-node-…` entity. `crossing_state` is a state
measurement with basis `model`: 0=open, 1=closing soon, 2=closed. Every ten-second
sample records model version, source payload checksums, nearby train inputs and a
30-second validity deadline. Unknown samples remain in history as missing values.
No separate crossing-value table is introduced. The predictor requires the
existing explicit measurement-core installation; it does not migrate the schema
at worker startup. Without that core, vehicle compatibility output still works
and the API reports `crossings_available=false`.

`GET /api/v1/movements/stream` sends one SSE snapshot every ten seconds, containing
vehicles and barrier estimates read from the database. The Next.js stream proxy
passes it through without caching, and nginx disables buffering for this endpoint.
The browser reconnects automatically and falls back to the existing batch poll
when the stream fails/stalls. Vehicle animation only interpolates received points.
Expired vehicles disappear; expired barriers become unknown.

Clicking a barrier, train, bus or waste-tour marker selects its canonical entity
in the shared chart. `GET /api/v1/movements/telemetry?entity_id=…` reads its current
scalar values and 24-hour history. Barrier history retains both sides of changes
and gaps as a step chart, without fractional averages; vehicle metrics use
five-minute averages, including speed, delay and coordinates. Observed values
win over predictions at the same timestamp. The old browser-generated barrier
telemetry fallback is removed. Current model samples refresh every ten seconds;
selected expired entities retain accessible history but have no current reading.

Deployment: update backend API, registry sync worker, frontend and nginx together.
No new schema migration is needed on an existing canonical-core installation.
The OSM collector refreshes an older crossing inventory once (inventory version 3),
then resumes its normal cadence. Check `/api/v1/movements/latest`, the SSE endpoint,
`crossings_available`, and the canonical telemetry endpoint after deployment.
CI/GHCR publication alone does not demonstrate that the VPS/frontend have restarted.

## Corrected history after each train run

The live tick only knows one delay per trip. `reconstruction.py` recalculates the
past every five minutes once the trains have finished:

1. `gtfsde-realtime` reads the GTFS.de realtime feed every two minutes. It matches
   the regional and long-distance timetables of GTFS.de by trip ID. Omitted stops
   inherit the previous delay, as defined by GTFS-RT.
2. `movement_runs` keeps the planned stops of each regional run and the last
   reported delay per stop. It survives the timetable import. Rows are not deleted
   automatically (about 1 KB each, roughly 500 runs per day).
3. Twenty minutes after the actual arrival, positions are recalculated every ten
   seconds. Each leg uses its own departure and arrival delay, the OSM track, and an
   assumed acceleration of 0.6 m/s². Cancelled runs and skipped sections get no positions.
4. Barrier states are recalculated for each full hour once all its trains are
   complete, usually two to three hours later. Only state changes and both limits of
   the hour are stored, to the second.

Corrected values are separate series and never overwrite the live estimates:

| Values | `source_id` | `basis` | Marker |
|---|---|---|---|
| Positions, speed, delay | timetable source | `model` | dimension `reconstruction=reported-stop-times` |
| `crossing_state` | `rail-barrier-reconstruction` | `model` | `model_version=reported-stop-times-v2` |

`provenance.status` is `reported`, `partly_reported`, `schedule_only` or `no_train`.
The entity metadata of a finished run contains `reconstruction`, including
`cancelled`. The telemetry endpoint prefers corrected values and returns
`correctedUntil` for barriers. An unknown period is stored as missing, not as open.

**Long-distance trains:** `through_legs` in `sources.json` adds waypoints for trains
running non-stop between Mannheim and Frankfurt over the Riedbahn. Their share of the
running time was calculated from OSM track lengths and speed limits (160 km/h on the
Riedbahn). Legs longer than 45 minutes may be diversions and are ignored.

**Limits:** Reported times are rounded to full minutes. Positions between stops are
calculated, not measured. Freight and other unlisted trains are missing. The 60-second
closing lead and 30-second clearance are assumptions; only a sensor at the barrier can
verify them. The barrier near Worms has no result, because the OSM extract covers Hessen only.

**Deployment:** apply `api/v1/migrations/20261231_movement_runs.sql` with `psql`, then
update the registry sync worker, API and frontend. Without the table, the worker
skips the correction and everything else keeps running.

## Imported history before the realtime feed

`train_history.py` calculates positions and barrier states from November 2025 with the
same model. Its input are planned and last known times per stop from Deutsche Bahn,
published monthly as [deutsche-bahn-data](https://huggingface.co/datasets/piebro/deutsche-bahn-data)
(CC BY 4.0). These results are additional series as well:

| Values | `source_id` | Entity |
|---|---|---|
| Positions, speed, delay | `deutsche-bahn-data` (dimension `reconstruction=reported-stop-times`) | `movement:deutsche-bahn-data:<service day>:<ride ID>` |
| `crossing_state` | `rail-barrier-history` | `crossing:osm-node-…` |

- The ride IDs differ from the GTFS trip IDs. Since October 2026 the same train can
  therefore exist twice: as the former live estimate and as an imported run. Select one
  `source_id` instead of adding both.
- A stop counts as reported only if the change feed contained a time for it. Otherwise
  the delay of the nearest reported stop applies, and the status is `partly_reported`.
- Diverted trains have added stops. Their cancelled stops are not treated as passed.
- An hour with less than 70 % of the nationwide stops of the quietest usual day type was
  not collected. All
  barriers are then unknown (`status=data_gap`), never open. Trains stored for the
  neighbouring hours can be incomplete.
- Track geometry, barriers and through legs are today's state, also for past months.
- The telemetry endpoint only returns the last 24 hours. Use the data export, MCP or SQL
  for this history. Published monthly archives need `--refresh` to include it.

**Import:** download both monthly files completely (and those of the
following month, if published), then on any computer:

```sh
python ops/prepare_train_history.py --month 2026-10 \
    --processed data-2026-10.parquet data-2026-11.parquet \
    --change change-2026-10.parquet change-2026-11.parquet \
    --gtfs rv.zip fv.zip --out 2026-10.jsonl.gz
```

Copy the result into the worker's `/data` volume and run inside the worker container:

```sh
python train_history.py runs /data/2026-10.jsonl.gz
python train_history.py barriers
```

One month takes about one hour and 2 GB of temporary disk space. Afterwards its weekly
chunks are compressed and emptied with `VACUUM FULL`; about 0.1 GB of readings remain.
Import months in order. Both steps skip finished work, so they can be repeated after an
interruption. Progress and known gaps are in `measurement_migration_state`, name
`train-history`. The plans remain in `movement_runs` for a later recalculation.
