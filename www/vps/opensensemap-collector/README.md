# openSenseMap collector

## Source access since the openSenseMap API change (2026-12-07)

The rewritten openSenseMap API ignores `full=true` on `GET /boxes`, returns at
most 20 devices (default 5) without sensors and has no paging. The collector
therefore:

1. requests the old full bbox listing once per cycle and uses every box in it
   that still carries `sensors` (works again without a code change once the
   upstream fix openSenseMap/openSenseMap#1243 is deployed),
2. discovers all box IDs in the bbox by splitting it into tiles until no tile
   reaches the 20-device cap (cached for one hour, ~40 requests for Ried),
3. reads `GET /boxes/{id}`, which still returns the legacy document with `_id`,
   `currentLocation` and `sensors[].lastMeasurement`. Boxes without a value in
   the last 30 days are re-read only hourly.

Box and sensor IDs are unchanged, so `osem-<boxId>` entities continue. The
stored receipt is the composed JSON array of box documents of the cycle.

## Collection status

`collection_attempts` gets `item_count` (stored observations, unit
`observations`). A reachable source without stored observations is `partial`
with count 0 and a processing message; failed box requests make a cycle
`partial` (`error_stage=acquisition`). Such zero-observation cycles do not
refresh `last_success` in `/data/status.json`, so the container healthcheck
turns unhealthy after 15 minutes without data.

# Physical sensor identities

One senseBox can contain several physical sensors measuring the same metric at
the same instant (e.g. BME280 and DHT22). Their original openSenseMap sensor IDs
belong in the existing `measurement_definitions.dimensions.sensor_id` field.
The collector writes every channel separately and links each reading to its
checked source receipt. Existing value/unit normalization is unchanged.

The box-level legacy UI projection still uses the last reported channel, as
before. It now stores one row per key and audits replaced rows; it is not the
complete multi-channel dataset. The archive reads all canonical channels and
suppresses only exact copies in the compatibility projection.

Apply `api/v1/migrations/20261101_opensensemap_sensor_identity.sql` before
deploying this collector. It is also included in `measurement_migration.install`.

## Historical collisions

Stop the old collector before applying a repair; do not run the new collector
until repair is complete. Use the new image for a separate audit process:

```sh
docker compose run --rm opensensemap-collector python repair_history.py --month 2026-10
```

The default is read only. Every old native revision must match a unique original
SHA256-verified receipt, every legacy value must be explained, and at least two
physical sensor IDs must be present. Missing/unknown data stops the entire repair.
After reviewing the audit, repeat with `--apply`. Before replacing a collapsed
key, one transaction saves all original legacy rows, native readings and native
revisions in `opensensemap_legacy_repairs`. It reconstructs the channels from the
receipts with their original observation/collection times and retains provider
corrections through the normal native revision mechanism. Concurrent changes or
already-reconstructed native history stop the repair. Source receipts are not
modified. The audit tables are operational backups, never additional archive
tables. Afterwards deploy the new collector and restart the archive worker.
