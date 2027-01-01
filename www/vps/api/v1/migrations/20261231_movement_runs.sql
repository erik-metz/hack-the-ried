-- Planned regional train runs with the last reported delay per stop. This is the
-- evidence for corrected positions and barrier times; it survives the daily
-- timetable replacement and allows a later recalculation with a better model.
-- Additive: no existing table or reading is changed.
CREATE TABLE IF NOT EXISTS movement_runs (
    source_id TEXT NOT NULL,
    service_date DATE NOT NULL,
    run_key TEXT NOT NULL,
    trip_id TEXT NOT NULL,
    starts_at TIMESTAMPTZ NOT NULL,
    ends_at TIMESTAMPTZ NOT NULL,
    plan JSONB NOT NULL,
    reports JSONB NOT NULL DEFAULT '{}',
    cancelled BOOLEAN NOT NULL DEFAULT FALSE,
    reported_at TIMESTAMPTZ,
    actual_ends_at TIMESTAMPTZ,
    reconstructed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY(source_id,service_date,run_key)
);
CREATE INDEX IF NOT EXISTS movement_runs_trip ON movement_runs(source_id,trip_id,service_date);
CREATE INDEX IF NOT EXISTS movement_runs_time ON movement_runs(starts_at,ends_at);
CREATE INDEX IF NOT EXISTS movement_runs_pending ON movement_runs(starts_at) WHERE reconstructed_at IS NULL;
INSERT INTO collector_schema_versions(version) VALUES(20261231) ON CONFLICT DO NOTHING;
