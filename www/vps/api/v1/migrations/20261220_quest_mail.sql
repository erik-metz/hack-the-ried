-- HackTheRied Quest: e-mail companion (Resend), referral codes and hackathon
-- team fields. Idempotent; requires PostgreSQL 13+ (core gen_random_uuid()).

-- Referral codes: 7 characters a-z/2-9 without look-alikes (0 o 1 l i).
CREATE OR REPLACE FUNCTION quest_new_referral_code() RETURNS TEXT
LANGUAGE plpgsql VOLATILE AS $$
DECLARE
    alphabet CONSTANT TEXT := 'abcdefghjkmnpqrstuvwxyz23456789';
    raw BYTEA := uuid_send(gen_random_uuid());
    code TEXT := '';
BEGIN
    FOR idx IN 0..6 LOOP
        code := code || substr(alphabet, get_byte(raw, idx) % 31 + 1, 1);
    END LOOP;
    RETURN code;
END;
$$;

-- Unsubscribe token: 64 hex characters from two random UUIDs (244 random bits).
-- The volatile defaults fill every existing row with its own value.
ALTER TABLE quest_participants
    ADD COLUMN IF NOT EXISTS mail_token TEXT
        DEFAULT replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', ''),
    ADD COLUMN IF NOT EXISTS mail_unsubscribed_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS mail_suppressed_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS mail_suppressed_reason TEXT,
    ADD COLUMN IF NOT EXISTS referral_code TEXT DEFAULT quest_new_referral_code(),
    ADD COLUMN IF NOT EXISTS referred_by BIGINT
        REFERENCES quest_participants(id) ON DELETE SET NULL;

UPDATE quest_participants
SET mail_token = replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', '')
WHERE mail_token IS NULL;
UPDATE quest_participants SET referral_code = quest_new_referral_code()
WHERE referral_code IS NULL;

CREATE UNIQUE INDEX IF NOT EXISTS idx_quest_participants_mail_token
    ON quest_participants (mail_token);
CREATE UNIQUE INDEX IF NOT EXISTS idx_quest_participants_referral_code
    ON quest_participants (referral_code);
CREATE INDEX IF NOT EXISTS idx_quest_participants_referred_by
    ON quest_participants (referred_by) WHERE referred_by IS NOT NULL;

ALTER TABLE hackathon_registrations
    ADD COLUMN IF NOT EXISTS team_status TEXT
        CHECK (team_status IS NULL OR team_status IN ('has_team', 'looking', 'solo')),
    ADD COLUMN IF NOT EXISTS team_name TEXT
        CHECK (team_name IS NULL OR length(team_name) <= 100);

-- One row per person and mail; claimed with status 'sending' before the call.
-- Dry runs never write here (see quest_mail_dry_runs), so they block nothing.
CREATE TABLE IF NOT EXISTS quest_mail_log (
    id BIGSERIAL PRIMARY KEY,
    participant_id BIGINT NOT NULL REFERENCES quest_participants(id) ON DELETE CASCADE,
    mail_key TEXT NOT NULL,
    segment TEXT NOT NULL,
    status TEXT NOT NULL
        CHECK (status IN ('sending', 'sent', 'failed', 'skipped_cap', 'dry_run')),
    resend_id TEXT,
    error TEXT CHECK (error IS NULL OR length(error) <= 500),
    attempts INT NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (participant_id, mail_key)
);

CREATE INDEX IF NOT EXISTS idx_quest_mail_log_created ON quest_mail_log (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_quest_mail_log_resend
    ON quest_mail_log (resend_id) WHERE resend_id IS NOT NULL;

-- What a dry run would have sent (first occurrence per person and mail).
CREATE TABLE IF NOT EXISTS quest_mail_dry_runs (
    participant_id BIGINT NOT NULL REFERENCES quest_participants(id) ON DELETE CASCADE,
    mail_key TEXT NOT NULL,
    segment TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (participant_id, mail_key)
);

-- Resend webhook events; svix_id makes redelivered events idempotent.
CREATE TABLE IF NOT EXISTS quest_mail_events (
    id BIGSERIAL PRIMARY KEY,
    svix_id TEXT UNIQUE,
    resend_id TEXT,
    type TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    payload_summary TEXT
);

CREATE INDEX IF NOT EXISTS idx_quest_mail_events_resend ON quest_mail_events (resend_id);

CREATE TABLE IF NOT EXISTS quest_mail_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO quest_mail_settings (key, value) VALUES ('mode', 'dry-run')
ON CONFLICT (key) DO NOTHING;
