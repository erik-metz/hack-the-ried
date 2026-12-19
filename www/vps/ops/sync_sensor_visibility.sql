-- Align canonical sensor visibility (entities.is_hidden of sensor:<id>, read by MCP
-- and downloads) with the admin-managed map flag (sensor_metadata.is_hidden).
--
-- Idempotent. Without -v apply=1 this is a read-only dry run:
--   psql "$DATABASE_URL" -f sync_sensor_visibility.sql
--   psql "$DATABASE_URL" -v apply=1 -f sync_sensor_visibility.sql
-- Entities without station metadata, entities marked legacy_deleted and TTN gateway
-- projections (sensor:ttn-gw-*, canonical copy is lora:gateway:*) stay untouched.
\set ON_ERROR_STOP on

-- Dry run: every mismatch, with the value the update would write.
SELECT e.id AS entity_id, s.id AS sensor_id,
       e.is_hidden AS entity_hidden, s.is_hidden AS metadata_hidden,
       e.metadata->>'legacy_deleted' = 'true' AS legacy_deleted,
       CASE WHEN e.metadata->>'legacy_deleted' = 'true' THEN 'skip: legacy_deleted'
            ELSE 'set entities.is_hidden=' || s.is_hidden END AS action
FROM entities e
JOIN sensor_metadata s ON e.id = 'sensor:' || s.id
WHERE e.is_hidden IS DISTINCT FROM s.is_hidden
  AND s.id NOT LIKE 'ttn-gw-%'
ORDER BY e.id;

\if :{?apply}
BEGIN;
-- Serialize with admin visibility changes for the duration of the update.
LOCK TABLE sensor_metadata IN SHARE ROW EXCLUSIVE MODE;
UPDATE entities e SET is_hidden = s.is_hidden, updated_at = NOW()
FROM sensor_metadata s
WHERE e.id = 'sensor:' || s.id
  AND e.is_hidden IS DISTINCT FROM s.is_hidden
  AND e.metadata->>'legacy_deleted' IS DISTINCT FROM 'true'
  AND s.id NOT LIKE 'ttn-gw-%'
RETURNING e.id, e.is_hidden;
-- Verification: must return 0 before the commit.
SELECT count(*) AS remaining_mismatches
FROM entities e JOIN sensor_metadata s ON e.id = 'sensor:' || s.id
WHERE e.is_hidden IS DISTINCT FROM s.is_hidden
  AND e.metadata->>'legacy_deleted' IS DISTINCT FROM 'true'
  AND s.id NOT LIKE 'ttn-gw-%';
COMMIT;
\else
\echo 'Dry run only; rerun with -v apply=1 to update the rows listed above.'
\endif
