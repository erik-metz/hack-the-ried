"""HackTheRied Quest: a puzzle series with one typed answer per quest.

Quest content is only served once ``unlock_at`` has passed. Solutions are kept
as keyed hashes (see quest_answers), session tokens as SHA-256 digests. Neither
plain answers nor tokens are ever logged or echoed in error messages.

Preview: logging in with QUEST_PREVIEW_KEY (an e-mail-shaped secret) instead of
an e-mail address opens a session for the fixed preview participant, which sees
every quest before ``unlock_at`` and is left out of all admin statistics. The
key itself is never stored or logged.

Abuse brakes live in the database (not in nginx), because every request arrives
through the Vercel servers and several API workers share the counters.
"""

import hashlib
import hmac
import math
import os
import re
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal

from dependencies import get_db_pool, verify_admin_key
from endpoints.newsletter import EMAIL_PATTERN
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
from quest_answers import answer_hash, answer_secret, matches, normalize

router = APIRouter(tags=["Quest"])

NEWSLETTER_CONSENT_VERSION = "quest-2026-12-v1"
SESSION_HEADER = "X-Quest-Session"
SESSION_MAX_AGE = timedelta(days=180)
MAX_QUEST_NUMBER = 99
MAX_ANSWER_LENGTH = 200
# (wrong answers, window, wait) – strictest rule first.
BRAKE_RULES = (
    (6, timedelta(minutes=30), timedelta(seconds=300)),
    (3, timedelta(minutes=10), timedelta(seconds=60)),
)
BRAKE_WINDOW = max(rule[1] for rule in BRAKE_RULES)
# Database-backed limits per sliding window.
LOGIN_LIMIT_PER_EMAIL = 20
NEW_PARTICIPANT_LIMIT = 300
RATE_WINDOW = timedelta(hours=1)
# pg_advisory_xact_lock(class, id) keys serializing the global limits.
LOCK_CLASS = 20261219
NEW_PARTICIPANT_LOCK = 1
PREVIEW_KEY_ENV = "QUEST_PREVIEW_KEY"
PREVIEW_EMAIL = "vorschau@hack-the-ried.invalid"
# Referral codes from invitation links (?von=<code>); stored ones are 7 characters.
REFERRAL_PATTERN = re.compile(r"[a-z0-9]{1,12}")

SessionHeader = Annotated[str | None, Header(alias=SESSION_HEADER)]


def utc_now() -> datetime:
    """Single clock for unlock checks and attempt timestamps (patched in tests)."""
    return datetime.now(UTC)


def email_value(value: str) -> str:
    normalized = value.strip().lower()
    if not EMAIL_PATTERN.fullmatch(normalized):
        raise ValueError("Bitte gib eine gültige E-Mail-Adresse ein.")
    return normalized


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def preview_key() -> str | None:
    """The configured preview key, normalized like an e-mail; None disables preview."""
    key = os.getenv(PREVIEW_KEY_ENV, "").strip().lower()
    return key or None


def is_preview_key(email: str) -> bool:
    key = preview_key()
    return key is not None and hmac.compare_digest(email.encode(), key.encode())


def wait_text(seconds: int) -> str:
    if seconds == 1:
        return "1 Sekunde"
    if seconds < 120:
        return f"{seconds} Sekunden"
    return f"{math.ceil(seconds / 60)} Minuten"


def rate_limited(reason: str, retry_after: int) -> JSONResponse:
    """429 in the style of the answer brake: friendly text, retry_after, Retry-After."""
    return JSONResponse(
        status_code=429,
        headers={"Retry-After": str(retry_after)},
        content={
            "detail": f"{reason} Bitte warte {wait_text(retry_after)} "
                      f"und probiere es dann noch einmal.",
            "retry_after": retry_after,
        },
    )


async def window_wait(conn, table: str, column: str, limit: int,
                      where: str = "", params: tuple = ()) -> int | None:
    """Seconds until fewer than ``limit`` rows of the last RATE_WINDOW remain.

    The ``limit``-th newest row inside the window is the one whose expiry frees
    a slot; without it the limit is not reached. ``table``, ``column`` and
    ``where`` are fixed identifiers from this module, never user input.
    """
    cursor = await conn.execute(
        f"""SELECT extract(epoch FROM {column} + %s - now()) AS retry_after
            FROM {table}
            WHERE {column} > now() - %s {where}
            ORDER BY {column} DESC OFFSET %s LIMIT 1""",
        (RATE_WINDOW, RATE_WINDOW, *params, limit - 1),
    )
    row = await cursor.fetchone()
    if row is None:
        return None
    return max(1, math.ceil(row["retry_after"]))


def referral_value(value: str | None) -> str | None:
    """A well-formed referral code or None; a broken one never blocks the login."""
    if value is None:
        return None
    value = value.strip().lower()
    return value if REFERRAL_PATTERN.fullmatch(value) else None


class QuestLogin(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    age_confirmed: bool
    ref: str | None = Field(default=None, max_length=64)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return email_value(value)

    @field_validator("ref")
    @classmethod
    def normalize_ref(cls, value: str | None) -> str | None:
        return referral_value(value)


class QuestAnswer(BaseModel):
    answer: str = Field(min_length=1, max_length=MAX_ANSWER_LENGTH)


class QuestDefinitionInput(BaseModel):
    number: int = Field(ge=1, le=MAX_QUEST_NUMBER)
    title: str = Field(min_length=1, max_length=200)
    unlock_at: datetime
    body_md: str = Field(min_length=1)
    hint_md: str | None = None
    answer_label: str = Field(min_length=1, max_length=200)
    answer_kind: Literal["text", "number"]
    answers: list[str] = Field(min_length=1, max_length=50)
    success_md: str | None = None

    @field_validator("unlock_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("unlock_at braucht eine Zeitzone, z.B. +01:00.")
        return value

    @field_validator("answers")
    @classmethod
    def require_answers(cls, value: list[str]) -> list[str]:
        if any(len(answer) > MAX_ANSWER_LENGTH for answer in value):
            raise ValueError("Eine Antwort ist länger als 200 Zeichen.")
        return value


class QuestDefinitions(BaseModel):
    quests: list[QuestDefinitionInput] = Field(min_length=1, max_length=MAX_QUEST_NUMBER)


class ParticipantRemoval(BaseModel):
    email: str = Field(min_length=3, max_length=254)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return email_value(value)


def require_secret() -> str:
    secret = answer_secret()
    if secret is None:
        raise HTTPException(503, "Die Antwortprüfung ist gerade nicht verfügbar. "
                                 "Bitte versuche es später noch einmal.")
    return secret


def invalid_login_email() -> HTTPException:
    # Same wording as the e-mail validation; the preview address is reserved.
    return HTTPException(400, "Bitte gib eine gültige E-Mail-Adresse ein.")


def unauthorized() -> HTTPException:
    return HTTPException(401, "Bitte melde dich zuerst mit deiner E-Mail-Adresse an.")


async def session_participant(conn, token: str | None):
    """Resolve a session token and refresh last_used_at / last_seen_at."""
    if not token or len(token) > 256:
        return None
    cursor = await conn.execute(
        """WITH session AS (
               UPDATE quest_sessions SET last_used_at = now()
               WHERE token_hash = %s AND last_used_at > now() - %s
               RETURNING participant_id)
           UPDATE quest_participants p SET last_seen_at = now()
           FROM session WHERE p.id = session.participant_id
           RETURNING p.id, p.email, p.is_preview, p.referral_code""",
        (token_digest(token), SESSION_MAX_AGE),
    )
    return await cursor.fetchone()


async def referred_count(conn, participant_id) -> int:
    cursor = await conn.execute(
        "SELECT count(*) AS referred FROM quest_participants WHERE referred_by = %s",
        (participant_id,),
    )
    row = await cursor.fetchone()
    return int(row["referred"]) if row else 0


async def solved_numbers(conn, participant_id) -> dict[int, datetime]:
    cursor = await conn.execute(
        "SELECT quest_number, solved_at FROM quest_solves WHERE participant_id = %s",
        (participant_id,),
    )
    return {row["quest_number"]: row["solved_at"] for row in await cursor.fetchall()}


def retry_after_seconds(wrong_times: list[datetime], now: datetime) -> int | None:
    """Seconds to wait after recent wrong answers, or None when free to answer."""
    if not wrong_times:
        return None
    latest = max(wrong_times)
    for count, window, wait in BRAKE_RULES:
        recent = [moment for moment in wrong_times if moment > now - window]
        if len(recent) >= count:
            remaining = (latest + wait - now).total_seconds()
            if remaining > 0:
                return math.ceil(remaining)
            return None
    return None


async def recent_wrong_attempts(conn, participant_id, number, now) -> list[datetime]:
    cursor = await conn.execute(
        """SELECT attempted_at FROM quest_attempts
           WHERE participant_id = %s AND quest_number = %s AND NOT correct
             AND attempted_at > %s
           ORDER BY attempted_at DESC""",
        (participant_id, number, now - BRAKE_WINDOW),
    )
    return [row["attempted_at"] for row in await cursor.fetchall()]


def unknown_quest() -> HTTPException:
    return HTTPException(404, "Diese Quest gibt es nicht.")


def locked_response(unlock_at: datetime) -> JSONResponse:
    return JSONResponse(
        status_code=403,
        content=jsonable_encoder({
            "detail": "Diese Quest ist noch nicht freigeschaltet. Schau später wieder vorbei!",
            "unlock_at": unlock_at,
        }),
    )


@router.post("/quest/login", status_code=201)
async def login(payload: QuestLogin, pool=Depends(get_db_pool)):
    if payload.age_confirmed is not True:
        raise HTTPException(400, "Bitte bestätige, dass du mindestens 16 Jahre alt bist "
                                 "oder deine Eltern einverstanden sind.")
    preview = is_preview_key(payload.email)
    email = PREVIEW_EMAIL if preview else payload.email
    if not preview and email == PREVIEW_EMAIL:
        raise invalid_login_email()
    token = secrets.token_urlsafe(32)
    async with pool.connection() as conn, conn.transaction():
        # Row lock: concurrent logins of one e-mail are counted one after another.
        cursor = await conn.execute(
            "SELECT id FROM quest_participants WHERE email = %s FOR UPDATE", (email,)
        )
        existing = await cursor.fetchone()
        if existing is not None:
            waiting = await window_wait(conn, "quest_logins", "logged_in_at",
                                        LOGIN_LIMIT_PER_EMAIL, "AND participant_id = %s",
                                        (existing["id"],))
            if waiting is not None:
                return rate_limited("Mit dieser E-Mail-Adresse gab es in der letzten Stunde "
                                    "sehr viele Anmeldungen.", waiting)
        else:
            await conn.execute("SELECT pg_advisory_xact_lock(%s, %s)",
                               (LOCK_CLASS, NEW_PARTICIPANT_LOCK))
            waiting = await window_wait(conn, "quest_participants", "created_at",
                                        NEW_PARTICIPANT_LIMIT)
            if waiting is not None:
                return rate_limited("Gerade melden sich sehr viele Leute neu an.", waiting)
        # Only a newly created participant is linked to the inviting one; the
        # own code cannot match because the new row does not exist yet.
        ref = payload.ref if existing is None and not preview else None
        cursor = await conn.execute(
            """INSERT INTO quest_participants (email, age_confirmed, is_preview, referred_by)
               VALUES (%s, true, %s, (SELECT id FROM quest_participants
                                      WHERE referral_code = %s AND NOT is_preview))
               ON CONFLICT (email) DO UPDATE SET
                   age_confirmed = true, last_seen_at = now()
               WHERE quest_participants.is_preview = EXCLUDED.is_preview
               RETURNING id, referral_code""",
            (email, preview, ref),
        )
        participant = await cursor.fetchone()
        if participant is None:
            raise invalid_login_email()
        if not preview:
            await conn.execute(
                """INSERT INTO newsletter_subscribers (email, consent_text_version, category)
                   VALUES (%s, %s, 'newsletter')
                   ON CONFLICT (email, category) DO NOTHING""",
                (email, NEWSLETTER_CONSENT_VERSION),
            )
        await conn.execute(
            "INSERT INTO quest_sessions (token_hash, participant_id) VALUES (%s, %s)",
            (token_digest(token), participant["id"]),
        )
        await conn.execute(
            "DELETE FROM quest_logins WHERE participant_id = %s AND logged_in_at <= now() - %s",
            (participant["id"], RATE_WINDOW),
        )
        await conn.execute(
            "INSERT INTO quest_logins (participant_id) VALUES (%s)", (participant["id"],)
        )
        referred = await referred_count(conn, participant["id"])
    return {"token": token, "email": email, "preview": preview,
            "referral_code": participant.get("referral_code"), "referred_count": referred}


@router.post("/quest/logout")
async def logout(session: SessionHeader = None, pool=Depends(get_db_pool)):
    if not session or len(session) > 256:
        raise unauthorized()
    async with pool.connection() as conn:
        await conn.execute(
            "DELETE FROM quest_sessions WHERE token_hash = %s", (token_digest(session),)
        )
    return {"success": True}


@router.get("/quest/me")
async def me(session: SessionHeader = None, pool=Depends(get_db_pool)):
    async with pool.connection() as conn:
        participant = await session_participant(conn, session)
        if participant is None:
            raise unauthorized()
        solved = await solved_numbers(conn, participant["id"])
        referred = await referred_count(conn, participant["id"])
    return {
        "email": participant["email"],
        "preview": participant["is_preview"],
        "solved": [{"number": n, "solved_at": at} for n, at in sorted(solved.items())],
        "referral_code": participant.get("referral_code"),
        "referred_count": referred,
    }


@router.get("/quest/calendar")
async def calendar(session: SessionHeader = None, pool=Depends(get_db_pool)):
    now = utc_now()
    async with pool.connection() as conn:
        participant = await session_participant(conn, session)
        solved = await solved_numbers(conn, participant["id"]) if participant else {}
        preview = participant is not None and participant["is_preview"]
        cursor = await conn.execute(
            "SELECT number, title, unlock_at FROM quest_definitions ORDER BY number"
        )
        rows = await cursor.fetchall()
    quests = []
    for row in rows:
        unlocked = preview or row["unlock_at"] <= now
        quests.append({
            "number": row["number"],
            "unlock_at": row["unlock_at"],
            "unlocked": unlocked,
            "title": row["title"] if unlocked else None,
            "solved": row["number"] in solved,
        })
    return {"server_time": now, "quests": quests}


async def load_quest(conn, number: int):
    if not 1 <= number <= MAX_QUEST_NUMBER:
        raise unknown_quest()
    cursor = await conn.execute(
        """SELECT number, title, unlock_at, body_md, hint_md, answer_label,
                  answer_kind, answer_hashes, success_md
           FROM quest_definitions WHERE number = %s""",
        (number,),
    )
    quest = await cursor.fetchone()
    if quest is None:
        raise unknown_quest()
    return quest


@router.get("/quest/{number}")
async def quest_detail(number: int, session: SessionHeader = None, pool=Depends(get_db_pool)):
    now = utc_now()
    async with pool.connection() as conn:
        quest = await load_quest(conn, number)
        participant = await session_participant(conn, session)
        if quest["unlock_at"] > now and not (participant and participant["is_preview"]):
            return locked_response(quest["unlock_at"])
        solved = False
        if participant is not None:
            cursor = await conn.execute(
                "SELECT 1 FROM quest_solves WHERE participant_id = %s AND quest_number = %s",
                (participant["id"], number),
            )
            solved = await cursor.fetchone() is not None
    return {
        "number": quest["number"],
        "title": quest["title"],
        "unlock_at": quest["unlock_at"],
        "body_md": quest["body_md"],
        "hint_md": quest["hint_md"],
        "answer_label": quest["answer_label"],
        "solved": solved,
        "success_md": quest["success_md"] if solved else None,
    }


def too_many_attempts(retry_after: int) -> JSONResponse:
    return JSONResponse(
        status_code=429,
        headers={"Retry-After": str(retry_after)},
        content={
            "detail": f"Das waren einige falsche Antworten hintereinander. "
                      f"Bitte warte {retry_after} Sekunden und probiere es dann noch einmal.",
            "retry_after": retry_after,
        },
    )


@router.post("/quest/{number}/answer")
async def answer(
    number: int,
    payload: QuestAnswer,
    session: SessionHeader = None,
    pool=Depends(get_db_pool),
):
    async with pool.connection() as conn:
        participant = await session_participant(conn, session)
        if participant is None:
            raise unauthorized()
        secret = require_secret()
        now = utc_now()
        quest = await load_quest(conn, number)
        if quest["unlock_at"] > now and not participant["is_preview"]:
            return locked_response(quest["unlock_at"])
        normalized = normalize(payload.answer, quest["answer_kind"])
        correct = matches(secret, normalized, quest["answer_hashes"])
        success_md = quest["success_md"] if correct else None
        async with conn.transaction():
            # Serialize answers of one participant across API workers.
            await conn.execute(
                "SELECT pg_advisory_xact_lock(20261218, (%s::bigint %% 2147483647)::int)",
                (participant["id"],),
            )
            cursor = await conn.execute(
                "SELECT 1 FROM quest_solves WHERE participant_id = %s AND quest_number = %s",
                (participant["id"], number),
            )
            if await cursor.fetchone() is not None:
                return {"correct": correct, "already_solved": True,
                        "success_md": success_md, "retry_after": None}
            wrong = await recent_wrong_attempts(conn, participant["id"], number, now)
            waiting = retry_after_seconds(wrong, now)
            if waiting is not None:
                return too_many_attempts(waiting)
            await conn.execute(
                """INSERT INTO quest_attempts
                       (participant_id, quest_number, attempted_at, correct, answer_normalized)
                   VALUES (%s, %s, %s, %s, %s)""",
                (participant["id"], number, now, correct,
                 None if correct else normalized[:MAX_ANSWER_LENGTH]),
            )
            if correct:
                await conn.execute(
                    """INSERT INTO quest_solves (participant_id, quest_number, solved_at, attempts)
                       SELECT %s, %s, %s, count(*) FROM quest_attempts
                       WHERE participant_id = %s AND quest_number = %s
                       ON CONFLICT (participant_id, quest_number) DO NOTHING""",
                    (participant["id"], number, now, participant["id"], number),
                )
                return {"correct": True, "already_solved": False,
                        "success_md": success_md, "retry_after": None}
            retry_after = retry_after_seconds([now, *wrong], now)
    return {"correct": False, "already_solved": False,
            "success_md": None, "retry_after": retry_after}


@router.put("/admin/quest/definitions")
async def upsert_definitions(
    payload: QuestDefinitions,
    _admin: Annotated[str, Depends(verify_admin_key)],
    pool=Depends(get_db_pool),
):
    secret = require_secret()
    rows = []
    for quest in payload.quests:
        normalized = [normalize(item, quest.answer_kind) for item in quest.answers]
        if any(not item for item in normalized):
            raise HTTPException(400, f"Quest {quest.number}: Eine Antwort ist leer.")
        hashes = list(dict.fromkeys(answer_hash(secret, item) for item in normalized))
        rows.append((quest.number, quest.title, quest.unlock_at, quest.body_md,
                     quest.hint_md, quest.answer_label, quest.answer_kind, hashes,
                     quest.success_md))
    if len({row[0] for row in rows}) != len(rows):
        raise HTTPException(400, "Jede Quest-Nummer darf nur einmal vorkommen.")
    async with pool.connection() as conn, conn.transaction():
        for row in rows:
            await conn.execute(
                """INSERT INTO quest_definitions
                           (number, title, unlock_at, body_md, hint_md, answer_label,
                            answer_kind, answer_hashes, success_md)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                       ON CONFLICT (number) DO UPDATE SET
                           title = EXCLUDED.title,
                           unlock_at = EXCLUDED.unlock_at,
                           body_md = EXCLUDED.body_md,
                           hint_md = EXCLUDED.hint_md,
                           answer_label = EXCLUDED.answer_label,
                           answer_kind = EXCLUDED.answer_kind,
                           answer_hashes = EXCLUDED.answer_hashes,
                           success_md = EXCLUDED.success_md,
                           updated_at = now()""",
                row,
            )
    return {"updated": len(rows)}


@router.get("/admin/quest/overview")
async def overview(
    _admin: Annotated[str, Depends(verify_admin_key)], pool=Depends(get_db_pool)
):
    async with pool.connection() as conn:
        cursor = await conn.execute(
            "SELECT count(*) AS participants FROM quest_participants WHERE NOT is_preview"
        )
        participants = (await cursor.fetchone())["participants"]
        cursor = await conn.execute(
            """SELECT d.number, d.title, d.unlock_at,
                      coalesce(s.solves, 0) AS solves,
                      coalesce(a.attempts, 0) AS attempts,
                      s.first_solved_at
               FROM quest_definitions d
               LEFT JOIN (SELECT quest_number, count(*) AS solves,
                                 min(solved_at) AS first_solved_at
                          FROM quest_solves
                          JOIN quest_participants p ON p.id = participant_id
                          WHERE NOT p.is_preview
                          GROUP BY quest_number) s
                      ON s.quest_number = d.number
               LEFT JOIN (SELECT quest_number, count(*) AS attempts
                          FROM quest_attempts
                          JOIN quest_participants p ON p.id = participant_id
                          WHERE NOT p.is_preview
                          GROUP BY quest_number) a
                      ON a.quest_number = d.number
               ORDER BY d.number"""
        )
        quests = [dict(row) for row in await cursor.fetchall()]
        cursor = await conn.execute(
            """SELECT p.email, s.quest_number AS number, s.solved_at, s.attempts
               FROM quest_solves s JOIN quest_participants p ON p.id = s.participant_id
               WHERE NOT p.is_preview
               ORDER BY s.solved_at DESC LIMIT 50"""
        )
        recent = [dict(row) for row in await cursor.fetchall()]
    return {"participants": participants, "quests": quests, "recent_solves": recent}


@router.get("/admin/quest/participants")
async def participants(
    _admin: Annotated[str, Depends(verify_admin_key)], pool=Depends(get_db_pool)
):
    async with pool.connection() as conn:
        cursor = await conn.execute(
            """SELECT id, email, created_at, last_seen_at
               FROM quest_participants WHERE NOT is_preview ORDER BY created_at"""
        )
        people = await cursor.fetchall()
        cursor = await conn.execute(
            """SELECT s.participant_id, s.quest_number AS number, s.solved_at, s.attempts
               FROM quest_solves s JOIN quest_participants p ON p.id = s.participant_id
               WHERE NOT p.is_preview ORDER BY s.quest_number"""
        )
        solves: dict[int, list[dict]] = {}
        for row in await cursor.fetchall():
            solves.setdefault(row["participant_id"], []).append(
                {"number": row["number"], "solved_at": row["solved_at"],
                 "attempts": row["attempts"]}
            )
    result = []
    for person in people:
        own = solves.get(person["id"], [])
        result.append({
            "email": person["email"],
            "created_at": person["created_at"],
            "last_seen_at": person["last_seen_at"],
            "solved_count": len(own),
            "last_solved_at": max((item["solved_at"] for item in own), default=None),
            "solves": own,
        })
    return result


@router.get("/admin/quest/wrong-answers")
async def wrong_answers(
    _admin: Annotated[str, Depends(verify_admin_key)],
    number: Annotated[int, Query(ge=1, le=MAX_QUEST_NUMBER)],
    pool=Depends(get_db_pool),
):
    async with pool.connection() as conn:
        cursor = await conn.execute(
            """SELECT a.answer_normalized, count(*) AS count
               FROM quest_attempts a JOIN quest_participants p ON p.id = a.participant_id
               WHERE a.quest_number = %s AND NOT a.correct AND a.answer_normalized IS NOT NULL
                 AND NOT p.is_preview
               GROUP BY a.answer_normalized
               ORDER BY count DESC, a.answer_normalized
               LIMIT 50""",
            (number,),
        )
        rows = await cursor.fetchall()
    return [dict(row) for row in rows]


@router.delete("/admin/quest/participants")
async def remove_participant(
    payload: ParticipantRemoval,
    _admin: Annotated[str, Depends(verify_admin_key)],
    pool=Depends(get_db_pool),
):
    async with pool.connection() as conn:
        await conn.execute(
            "DELETE FROM quest_participants WHERE email = %s", (payload.email,)
        )
    return {"success": True}
