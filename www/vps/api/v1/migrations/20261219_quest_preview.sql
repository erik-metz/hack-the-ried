-- HackTheRied Quest: preview participant for the owner and database-backed
-- abuse brakes (all requests arrive via Vercel, so nginx sees few IPs). Idempotent.

-- Only vorschau@hack-the-ried.invalid gets is_preview; it sees every quest early
-- and is left out of all admin statistics.
ALTER TABLE quest_participants ADD COLUMN IF NOT EXISTS is_preview BOOLEAN NOT NULL DEFAULT false;

-- Global limit on new participants per hour.
CREATE INDEX IF NOT EXISTS idx_quest_participants_created
    ON quest_participants (created_at DESC);

-- One row per successful login; survives logout so the per-email limit holds.
CREATE TABLE IF NOT EXISTS quest_logins (
    participant_id BIGINT NOT NULL REFERENCES quest_participants(id) ON DELETE CASCADE,
    logged_in_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_quest_logins_participant
    ON quest_logins (participant_id, logged_in_at DESC);

-- Global limit on new hackathon registrations per hour.
CREATE INDEX IF NOT EXISTS idx_hackathon_registrations_created
    ON hackathon_registrations (created_at DESC);
