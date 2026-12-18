-- HackTheRied Quest (puzzle series) and hackathon registrations. Idempotent.

CREATE TABLE IF NOT EXISTS quest_participants (
    id BIGSERIAL PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_seen_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    age_confirmed BOOLEAN NOT NULL,
    CHECK (email = lower(btrim(email))),
    CHECK (length(email) BETWEEN 3 AND 254)
);

-- Only the SHA-256 hex digest of a session token is stored.
CREATE TABLE IF NOT EXISTS quest_sessions (
    token_hash TEXT PRIMARY KEY CHECK (token_hash ~ '^[0-9a-f]{64}$'),
    participant_id BIGINT NOT NULL REFERENCES quest_participants(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_used_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_quest_sessions_participant
    ON quest_sessions (participant_id);

-- answer_hashes holds HMAC-SHA256(QUEST_ANSWER_SECRET, normalized answer) in hex.
CREATE TABLE IF NOT EXISTS quest_definitions (
    number INT PRIMARY KEY CHECK (number BETWEEN 1 AND 99),
    title TEXT NOT NULL,
    unlock_at TIMESTAMPTZ NOT NULL,
    body_md TEXT NOT NULL,
    hint_md TEXT,
    answer_label TEXT NOT NULL,
    answer_kind TEXT NOT NULL CHECK (answer_kind IN ('text', 'number')),
    answer_hashes TEXT[] NOT NULL CHECK (cardinality(answer_hashes) > 0),
    success_md TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS quest_attempts (
    id BIGSERIAL PRIMARY KEY,
    participant_id BIGINT NOT NULL REFERENCES quest_participants(id) ON DELETE CASCADE,
    quest_number INT NOT NULL REFERENCES quest_definitions(number) ON DELETE CASCADE,
    attempted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    correct BOOLEAN NOT NULL,
    answer_normalized TEXT,
    CHECK (answer_normalized IS NULL OR length(answer_normalized) <= 200),
    CHECK (NOT correct OR answer_normalized IS NULL)
);

CREATE INDEX IF NOT EXISTS idx_quest_attempts_participant_quest
    ON quest_attempts (participant_id, quest_number, attempted_at DESC);

CREATE INDEX IF NOT EXISTS idx_quest_attempts_wrong
    ON quest_attempts (quest_number)
    WHERE NOT correct;

CREATE TABLE IF NOT EXISTS quest_solves (
    participant_id BIGINT NOT NULL REFERENCES quest_participants(id) ON DELETE CASCADE,
    quest_number INT NOT NULL REFERENCES quest_definitions(number) ON DELETE CASCADE,
    solved_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    attempts INT NOT NULL CHECK (attempts >= 1),
    PRIMARY KEY (participant_id, quest_number)
);

CREATE INDEX IF NOT EXISTS idx_quest_solves_solved_at
    ON quest_solves (solved_at DESC);

CREATE INDEX IF NOT EXISTS idx_quest_solves_quest
    ON quest_solves (quest_number);

CREATE TABLE IF NOT EXISTS hackathon_registrations (
    id BIGSERIAL PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 100),
    age INT NOT NULL CHECK (age BETWEEN 8 AND 99),
    school TEXT CHECK (school IS NULL OR length(school) <= 150),
    diet TEXT CHECK (diet IS NULL OR length(diet) <= 300),
    days TEXT NOT NULL CHECK (days IN ('18', '19', 'both')),
    parent_consent BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (email = lower(btrim(email))),
    CHECK (length(email) BETWEEN 3 AND 254),
    CHECK (age >= 18 OR parent_consent)
);
