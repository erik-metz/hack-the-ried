"""E-mail companion of the HackTheRied Quest (Resend).

Usage inside the backend container (the image keeps all modules in /app and
sets PYTHONPATH=/app, so this works from any working directory):

    python -m quest_mailer run
    python -m quest_mailer preview <mail_key> [--email person@example.org]
    python -m quest_mailer test <mail_key> --to me@example.org [--segment s]

``run`` is started hourly by the systemd timer hack-the-ried-quest-mailer and
sends everything that is due. The send mode lives in quest_mail_settings
('off' | 'dry-run' | 'live'); without RESEND_API_KEY 'live' acts like 'dry-run'.

Idempotency: every live mail first claims a row in quest_mail_log
(UNIQUE(participant_id, mail_key), status 'sending'), then becomes 'sent' or
'failed'. Dry runs never touch quest_mail_log; they note what would have been
sent in quest_mail_dry_runs, so they never block a later live send.
A session advisory lock keeps two runs from working at the same time.
"""

import argparse
import asyncio
import hashlib
import json
import logging
import os
import sys
import urllib.error
import urllib.request
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from urllib.parse import quote
from zoneinfo import ZoneInfo

from quest_mail_templates import MailContext, QuestRef, Release, render, segments_for

logger = logging.getLogger("quest_mailer")

BERLIN = ZoneInfo("Europe/Berlin")
MODES = ("off", "dry-run", "live")
DEFAULT_MODE = "dry-run"
DEFAULT_FROM = "Lora von HackTheRied <noreply@hack-the-ried.de>"
DEFAULT_SITE_URL = "https://www.hack-the-ried.de"
DEFAULT_API_URL = "https://hack-the-ried.duckdns.org"
RESEND_BASE_URL = "https://api.resend.com"
CONTACT_MAILTO = "mailto:info@kamue.me?subject=Abmelden"

# Weekly mails are at least four days apart (26.12.→30.12., 16.02.→20.02.).
CAP_WINDOW = timedelta(days=3)
DUE_WINDOW = timedelta(hours=12)
BATCH_SIZE = 100
MAX_SEND_ATTEMPTS = 3
WELCOME_START = datetime(2026, 12, 24, 14, 0, tzinfo=BERLIN)
WELCOME_MIN_AGE = timedelta(minutes=30)
WELCOME_MAX_AGE = timedelta(days=3)
EARLY_WELCOME_WINDOW = timedelta(days=1)
# Help, comeback and welcome mails stop with the finale quest.
TRIGGERED_END = datetime(2027, 2, 18, 14, 0, tzinfo=BERLIN)
HELP_MIN_WRONG = 5
HELP_QUIET = timedelta(hours=24)
COMEBACK_IDLE = timedelta(days=10)
COMEBACK_MIN_OPEN = 3
COMEBACK_GAP = timedelta(days=14)
# Quests whose success text hands out a building block ("Baustein") for the finale.
BAUSTEIN_QUESTS = (2, 4, 6, 8, 10, 13, 16, 19, 22, 25, 27)
# pg_advisory_lock(class, id); class shared with endpoints.quest.
LOCK_CLASS = 20261219
MAILER_LOCK = 3
BLOCKING = ("sent", "sending", "skipped_cap")
COUNTING = ("sent", "sending")


def utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class Campaign:
    key: str
    title: str
    send_at: datetime


def berlin(year, month, day, hour, minute) -> datetime:
    return datetime(year, month, day, hour, minute, tzinfo=BERLIN)


CAMPAIGNS = (
    Campaign("w1-share", "Gefällt's dir? Sag's weiter!", berlin(2026, 12, 26, 14, 5)),
    Campaign("w2-firstweek", "Erste Woche", berlin(2026, 12, 30, 14, 5)),
    Campaign("w3-website", "Weiter geht's", berlin(2027, 1, 7, 14, 5)),
    Campaign("w4-halftime", "Halbzeit!", berlin(2027, 1, 13, 14, 5)),
    Campaign("w5-backstage", "Blick hinter die Kulissen", berlin(2027, 1, 21, 14, 5)),
    Campaign("w6-hackathon", "Hackathon-Einladung", berlin(2027, 1, 27, 14, 5)),
    Campaign("w7-team", "Teams", berlin(2027, 2, 4, 14, 5)),
    Campaign("w8-endspurt", "Endspurt", berlin(2027, 2, 10, 14, 5)),
    Campaign("w9-finale", "Übermorgen ist Finale", berlin(2027, 2, 16, 14, 5)),
    Campaign("w10-thanks", "Danke!", berlin(2027, 2, 20, 11, 0)),
)
CAMPAIGN_BY_KEY = {campaign.key: campaign for campaign in CAMPAIGNS}
TRIGGERED_KEYS = ("welcome", "help", "comeback-1", "comeback-2")


@dataclass
class Settings:
    api_key: str | None = None
    webhook_secret: str | None = None
    mail_from: str = DEFAULT_FROM
    site_url: str = DEFAULT_SITE_URL
    api_url: str = DEFAULT_API_URL

    @classmethod
    def from_env(cls) -> "Settings":
        def env(name, default=None):
            value = os.getenv(name, "").strip()
            return value or default
        return cls(
            api_key=env("RESEND_API_KEY"),
            webhook_secret=env("RESEND_WEBHOOK_SECRET"),
            mail_from=env("QUEST_MAIL_FROM", DEFAULT_FROM),
            site_url=env("PUBLIC_SITE_URL", DEFAULT_SITE_URL).rstrip("/"),
            api_url=env("PUBLIC_API_URL", DEFAULT_API_URL).rstrip("/"),
        )


# --- snapshot ---------------------------------------------------------------

@dataclass
class Quest:
    number: int
    title: str
    unlock_at: datetime


@dataclass
class LogEntry:
    status: str
    segment: str
    at: datetime
    attempts: int = 1


@dataclass
class Person:
    id: int
    email: str
    created_at: datetime
    last_seen_at: datetime
    mail_token: str
    referral_code: str
    is_preview: bool = False
    unsubscribed: bool = False
    suppressed: bool = False
    referred_count: int = 0
    registered: bool = False
    team_status: str | None = None
    team_name: str | None = None
    solved: set[int] = field(default_factory=set)
    # quest number → (wrong attempts, last attempt of any kind)
    attempts: dict[int, tuple[int, datetime]] = field(default_factory=dict)

    @property
    def mailable(self) -> bool:
        return not (self.is_preview or self.unsubscribed or self.suppressed)

    @property
    def last_activity(self) -> datetime:
        moments = [self.last_seen_at, *(last for _, last in self.attempts.values())]
        return max(moments)


@dataclass
class Snapshot:
    now: datetime
    quests: list[Quest]
    people: list[Person]
    log: dict[int, dict[str, LogEntry]] = field(default_factory=dict)

    def unlocked(self) -> list[Quest]:
        return [quest for quest in self.quests if quest.unlock_at <= self.now]

    def entries(self, person: Person) -> dict[str, LogEntry]:
        return self.log.get(person.id, {})

    @property
    def participants_all(self) -> int:
        return sum(1 for person in self.people if not person.is_preview)

    @property
    def total_solves_all(self) -> int:
        return sum(len(person.solved) for person in self.people if not person.is_preview)


@dataclass(frozen=True)
class Planned:
    person: Person
    mail_key: str
    segment: str
    action: str  # 'send' | 'skip_cap'


# --- pure decision logic ----------------------------------------------------

def campaign_window(campaign: Campaign, now: datetime) -> str:
    """'upcoming', 'due' (send_at <= now < send_at + 12 h) or 'past'."""
    if now < campaign.send_at:
        return "upcoming"
    if now < campaign.send_at + DUE_WINDOW:
        return "due"
    return "past"


def solved_open(person: Person, snap: Snapshot) -> int:
    return sum(1 for quest in snap.unlocked() if quest.number in person.solved)


def progress_segment(person: Person, snap: Snapshot) -> str:
    if not person.solved:
        return "none"
    if solved_open(person, snap) >= len(snap.unlocked()) - 1:
        return "ontrack"
    return "behind"


def registered_segment(person: Person) -> str:
    return "registered" if person.registered else "not_registered"


def segment_for(key: str, person: Person, snap: Snapshot) -> str | None:
    """Segment of a campaign for one person; None means no mail."""
    if key == "w1-share":
        return "share" if person.solved else None
    if key == "w2-firstweek":
        open_count = len(snap.unlocked())
        if not person.solved:
            return "none"
        if open_count and solved_open(person, snap) >= open_count:
            return "all"
        return "some"
    if key in ("w3-website", "w4-halftime", "w5-backstage"):
        return progress_segment(person, snap)
    if key in ("w6-hackathon", "w8-endspurt", "w9-finale"):
        return registered_segment(person)
    if key == "w7-team":
        if not person.registered:
            return "not_registered"
        return {"has_team": "team_has", "looking": "team_looking",
                "solo": "team_solo"}.get(person.team_status or "", "team_unknown")
    if key == "w10-thanks":
        return "active" if person.solved else "none"
    raise KeyError(key)


def blocked(entry: LogEntry | None) -> bool:
    """True when a log row stops (re)sending this mail."""
    if entry is None:
        return False
    if entry.status in BLOCKING:
        return True
    return entry.status == "failed" and entry.attempts >= MAX_SEND_ATTEMPTS


class CapTracker:
    """At most one counted mail per person within CAP_WINDOW (welcome is free)."""

    def __init__(self, snap: Snapshot):
        self.snap = snap
        self.planned: set[int] = set()

    def capped(self, person: Person) -> bool:
        if person.id in self.planned:
            return True
        since = self.snap.now - CAP_WINDOW
        return any(key != "welcome" and entry.status in COUNTING and entry.at > since
                   for key, entry in self.snap.entries(person).items())

    def take(self, person: Person) -> None:
        self.planned.add(person.id)


def campaign_candidates(campaign: Campaign, snap: Snapshot):
    """(person, segment) for everyone a campaign addresses, before cap/idempotency."""
    for person in snap.people:
        if not person.mailable or person.created_at > campaign.send_at:
            continue
        segment = segment_for(campaign.key, person, snap)
        if segment is not None:
            yield person, segment


def help_keys(person: Person, snap: Snapshot) -> list[tuple[str, int]]:
    keys = []
    known = {quest.number for quest in snap.unlocked()}
    for number, (wrong, last) in sorted(person.attempts.items()):
        if (number in known and number not in person.solved and wrong >= HELP_MIN_WRONG
                and last <= snap.now - HELP_QUIET):
            keys.append((f"help-q{number}", number))
    return keys


def comeback_key(person: Person, snap: Snapshot) -> str | None:
    if person.last_activity > snap.now - COMEBACK_IDLE:
        return None
    waiting = [q for q in snap.unlocked() if q.number not in person.solved]
    if len(waiting) < COMEBACK_MIN_OPEN:
        return None
    entries = snap.entries(person)
    first = entries.get("comeback-1")
    if not blocked(first):
        return "comeback-1"
    if (first.status == "sent" and first.at <= snap.now - COMEBACK_GAP
            and not blocked(entries.get("comeback-2"))):
        return "comeback-2"
    return None


def welcome_due(person: Person, snap: Snapshot) -> bool:
    now = snap.now
    return (WELCOME_START <= now < TRIGGERED_END
            and (now - WELCOME_MAX_AGE < person.created_at
                 # Sign-ups before the mail start are welcomed on the first day.
                 or (person.created_at < WELCOME_START <= now < WELCOME_START + EARLY_WELCOME_WINDOW))
            and person.created_at <= now - WELCOME_MIN_AGE
            and not blocked(snap.entries(person).get("welcome")))


def plan(snap: Snapshot) -> list[Planned]:
    """Everything due now. Priority on collisions: campaign > help > comeback."""
    result: list[Planned] = []
    cap = CapTracker(snap)
    for campaign in CAMPAIGNS:
        if campaign_window(campaign, snap.now) != "due":
            continue
        for person, segment in campaign_candidates(campaign, snap):
            if blocked(snap.entries(person).get(campaign.key)):
                continue
            if cap.capped(person):
                result.append(Planned(person, campaign.key, segment, "skip_cap"))
                continue
            cap.take(person)
            result.append(Planned(person, campaign.key, segment, "send"))
    triggered = WELCOME_START <= snap.now < TRIGGERED_END
    mailable = [person for person in snap.people if person.mailable]
    for person in mailable:
        if welcome_due(person, snap):
            result.append(Planned(person, "welcome", "welcome", "send"))
    if not triggered:
        return result
    # A capped help or comeback mail is not recorded and may follow later.
    for person in mailable:
        for key, _ in help_keys(person, snap):
            if blocked(snap.entries(person).get(key)) or cap.capped(person):
                continue
            cap.take(person)
            result.append(Planned(person, key, "help", "send"))
    for person in mailable:
        key = comeback_key(person, snap)
        if key is None or cap.capped(person):
            continue
        cap.take(person)
        result.append(Planned(person, key, "comeback", "send"))
    return result


# --- per-person context -----------------------------------------------------

def unsubscribe_page(settings: Settings, token: str) -> str:
    return f"{settings.site_url}/quest/abmelden?token={quote(token, safe='')}"


def one_click_url(settings: Settings, token: str) -> str:
    return f"{settings.api_url}/api/v1/quest/mail/unsubscribe/{quote(token, safe='')}"


def build_context(person: Person, snap: Snapshot, settings: Settings,
                  mail_key: str = "") -> MailContext:
    unlocked = snap.unlocked()
    unlocked_numbers = {quest.number for quest in unlocked}
    unsolved = [quest for quest in unlocked if quest.number not in person.solved]
    upcoming = [quest for quest in snap.quests if quest.unlock_at > snap.now]
    bausteine_open = [n for n in BAUSTEIN_QUESTS if n in unlocked_numbers]
    next_unsolved = None
    if unsolved:
        first = unsolved[0]
        next_unsolved = QuestRef(first.number, first.title,
                                 f"{settings.site_url}/quest/{first.number}")
    next_release = None
    if upcoming:
        soonest = min(upcoming, key=lambda quest: (quest.unlock_at, quest.number))
        next_release = Release(soonest.number, soonest.unlock_at)
    final_release = None
    if snap.quests:
        last = max(snap.quests, key=lambda quest: quest.number)
        final_release = Release(last.number, last.unlock_at)
    help_quest = None
    if mail_key.startswith("help-q"):
        number = int(mail_key.removeprefix("help-q"))
        quest = next((q for q in snap.quests if q.number == number), None)
        if quest is not None:
            help_quest = QuestRef(number, quest.title, f"{settings.site_url}/quest/{number}")
    return MailContext(
        site_url=settings.site_url,
        unsubscribe_url=unsubscribe_page(settings, person.mail_token),
        solved_count=len(person.solved),
        open_count=len(unlocked),
        unsolved_open_numbers=[quest.number for quest in unsolved],
        next_unsolved=next_unsolved,
        next_release=next_release,
        final_release=final_release,
        bausteine_open=len(bausteine_open),
        bausteine_found=sum(1 for n in bausteine_open if n in person.solved),
        missing_bausteine=[n for n in bausteine_open if n not in person.solved],
        bausteine_locked=sum(1 for n in BAUSTEIN_QUESTS if n not in unlocked_numbers),
        referral_link=f"{settings.site_url}/quest?von={quote(person.referral_code, safe='')}",
        referred_count=person.referred_count,
        hackathon_registered=person.registered,
        team_status=person.team_status,
        team_name=person.team_name,
        total_solves_all=snap.total_solves_all,
        participants_all=snap.participants_all,
        help_quest=help_quest,
        comeback_round=2 if mail_key == "comeback-2" else 1,
    )


def sample_snapshot(now: datetime | None = None) -> tuple[Person, Snapshot]:
    """Example data for admin previews and test mails (no real person)."""
    now = now or berlin(2027, 1, 13, 14, 5)
    start = berlin(2026, 12, 24, 14, 0)
    quests = [Quest(n, f"Beispiel-Quest {n}", start + timedelta(days=2 * (n - 1)))
              for n in range(1, 30)]
    person = Person(
        id=0, email="beispiel@example.org", created_at=start, last_seen_at=now,
        mail_token="beispiel-token", referral_code="ab3cd7e", referred_count=2,
        registered=True, team_status="has_team", team_name="Riedfüchse <&>",
        solved={1, 2, 3, 5, 6},
        attempts={4: (6, now - timedelta(days=2))},
    )
    others = [Person(id=n, email=f"p{n}@example.org", created_at=start, last_seen_at=now,
                     mail_token=f"t{n}", referral_code=f"c{n}", solved={1, 2})
              for n in range(1, 20)]
    return person, Snapshot(now=now, quests=quests, people=[person, *others])


def sample_mail(key: str, segment: str | None, settings: Settings) -> tuple[str, dict]:
    if key not in known_keys() and not key.startswith(("help-q", "comeback-")):
        raise KeyError(key)
    segments = segments_for(key)
    if not segments:
        raise KeyError(key)
    segment = segment or segments[0]
    if segment not in segments:
        raise KeyError(segment)
    person, snap = sample_snapshot()
    if key == "help":
        key = "help-q4"
    return segment, render(key, segment, build_context(person, snap, settings, key))


def known_keys() -> list[str]:
    return ["welcome", *CAMPAIGN_BY_KEY, "help", "comeback-1", "comeback-2"]


# --- Resend -----------------------------------------------------------------

class ResendError(Exception):
    pass


class ResendClient:
    """Minimal Resend client on the standard library (no extra package)."""

    def __init__(self, api_key: str, base_url: str = RESEND_BASE_URL,
                 sleep: Callable[[float], Awaitable] = asyncio.sleep,
                 max_attempts: int = 4, timeout: float = 30):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.sleep = sleep
        self.max_attempts = max_attempts
        self.timeout = timeout

    def _redact(self, text: str) -> str:
        return text.replace(self.api_key, "***") if self.api_key else text

    def _request(self, path: str, payload, idempotency_key: str | None):
        headers = {"Authorization": f"Bearer {self.api_key}",
                   "Content-Type": "application/json",
                   "User-Agent": "hack-the-ried-quest-mailer"}
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        request = urllib.request.Request(
            self.base_url + path, data=json.dumps(payload).encode(), headers=headers,
            method="POST")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return response.status, response.read().decode(), {}
        except urllib.error.HTTPError as error:
            body = error.read().decode(errors="replace")
            return error.code, body, dict(error.headers or {})

    async def post(self, path: str, payload, idempotency_key: str | None = None):
        last_error = "unbekannter Fehler"
        for attempt in range(1, self.max_attempts + 1):
            try:
                status, body, headers = await asyncio.to_thread(
                    self._request, path, payload, idempotency_key)
            except (urllib.error.URLError, TimeoutError, OSError) as error:
                status, body, headers = None, str(error), {}
            if status is not None and 200 <= status < 300:
                return json.loads(body) if body else {}
            last_error = self._redact(
                f"HTTP {status}: {body[:300]}" if status else f"Netzwerkfehler: {body[:300]}")
            retryable = status is None or status == 429 or status >= 500
            logger.warning("Resend %s fehlgeschlagen (Versuch %s/%s): %s",
                           path, attempt, self.max_attempts, last_error)
            if not retryable or attempt == self.max_attempts:
                break
            wait = 2 ** (attempt - 1)
            retry_after = headers.get("Retry-After") or headers.get("retry-after")
            if retry_after and str(retry_after).isdigit():
                wait = min(int(retry_after), 30)
            await self.sleep(wait)
        raise ResendError(last_error)

    async def send_batch(self, emails: list[dict], idempotency_key: str) -> list[str | None]:
        result = await self.post("/emails/batch", emails, idempotency_key)
        data = result.get("data") if isinstance(result, dict) else result
        ids = [item.get("id") if isinstance(item, dict) else None for item in (data or [])]
        return ids + [None] * (len(emails) - len(ids))

    async def send(self, email: dict) -> str | None:
        result = await self.post("/emails", email)
        return result.get("id") if isinstance(result, dict) else None


def email_payload(settings: Settings, to: str, token: str, mail: dict, tag: str) -> dict:
    return {
        "from": settings.mail_from,
        "to": [to],
        "subject": mail["subject"],
        "html": mail["html"],
        "text": mail["text"],
        "headers": {
            "List-Unsubscribe": f"<{one_click_url(settings, token)}>, <{CONTACT_MAILTO}>",
            "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
        },
        "tags": [{"name": "mail", "value": tag.replace("-", "_")}],
    }


# --- storage ----------------------------------------------------------------

class PgMailStore:
    """quest_mail_* tables on an autocommit psycopg connection with dict rows."""

    def __init__(self, conn):
        self.conn = conn

    async def _rows(self, query, params=None):
        cursor = await self.conn.execute(query, params)
        return await cursor.fetchall()

    async def get_mode(self) -> str:
        rows = await self._rows("SELECT value FROM quest_mail_settings WHERE key = 'mode'")
        mode = rows[0]["value"] if rows else DEFAULT_MODE
        return mode if mode in MODES else DEFAULT_MODE

    async def set_mode(self, mode: str) -> None:
        await self.conn.execute(
            """INSERT INTO quest_mail_settings (key, value) VALUES ('mode', %s)
               ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = now()""",
            (mode,))

    async def try_lock(self) -> bool:
        rows = await self._rows("SELECT pg_try_advisory_lock(%s, %s) AS locked",
                                (LOCK_CLASS, MAILER_LOCK))
        return bool(rows[0]["locked"])

    async def unlock(self) -> None:
        await self.conn.execute("SELECT pg_advisory_unlock(%s, %s)", (LOCK_CLASS, MAILER_LOCK))

    async def load_snapshot(self, now: datetime) -> Snapshot:
        quests = [Quest(r["number"], r["title"], r["unlock_at"]) for r in await self._rows(
            "SELECT number, title, unlock_at FROM quest_definitions ORDER BY number")]
        people = {}
        for r in await self._rows(
            """SELECT p.id, p.email, p.created_at, p.last_seen_at, p.is_preview,
                      p.mail_token, p.referral_code,
                      p.mail_unsubscribed_at IS NOT NULL AS unsubscribed,
                      p.mail_suppressed_at IS NOT NULL AS suppressed,
                      (SELECT count(*) FROM quest_participants r
                       WHERE r.referred_by = p.id) AS referred_count,
                      h.id IS NOT NULL AS registered, h.team_status, h.team_name
               FROM quest_participants p
               LEFT JOIN hackathon_registrations h ON h.email = p.email
               ORDER BY p.id"""):
            people[r["id"]] = Person(
                id=r["id"], email=r["email"], created_at=r["created_at"],
                last_seen_at=r["last_seen_at"], mail_token=r["mail_token"] or "",
                referral_code=r["referral_code"] or "", is_preview=r["is_preview"],
                unsubscribed=r["unsubscribed"], suppressed=r["suppressed"],
                referred_count=int(r["referred_count"]), registered=r["registered"],
                team_status=r["team_status"], team_name=r["team_name"])
        for r in await self._rows("SELECT participant_id, quest_number FROM quest_solves"):
            if r["participant_id"] in people:
                people[r["participant_id"]].solved.add(r["quest_number"])
        for r in await self._rows(
            """SELECT participant_id, quest_number,
                      count(*) FILTER (WHERE NOT correct) AS wrong,
                      max(attempted_at) AS last_attempt
               FROM quest_attempts GROUP BY participant_id, quest_number"""):
            if r["participant_id"] in people:
                people[r["participant_id"]].attempts[r["quest_number"]] = (
                    int(r["wrong"]), r["last_attempt"])
        log: dict[int, dict[str, LogEntry]] = {}
        for r in await self._rows(
            "SELECT participant_id, mail_key, segment, status, attempts, updated_at "
            "FROM quest_mail_log"):
            log.setdefault(r["participant_id"], {})[r["mail_key"]] = LogEntry(
                r["status"], r["segment"], r["updated_at"], r["attempts"])
        return Snapshot(now=now, quests=quests, people=list(people.values()), log=log)

    async def claim(self, participant_id: int, mail_key: str, segment: str):
        """Row id when this run may send now; None when someone else owns it."""
        rows = await self._rows(
            """INSERT INTO quest_mail_log (participant_id, mail_key, segment, status)
               VALUES (%s, %s, %s, 'sending')
               ON CONFLICT (participant_id, mail_key) DO UPDATE SET
                   status = 'sending', segment = EXCLUDED.segment, error = NULL,
                   attempts = quest_mail_log.attempts + 1, updated_at = now()
               WHERE quest_mail_log.status = 'failed'
                 AND quest_mail_log.attempts < %s
               RETURNING id, attempts""",
            (participant_id, mail_key, segment, MAX_SEND_ATTEMPTS))
        return (rows[0]["id"], rows[0]["attempts"]) if rows else None

    async def mark_sent(self, row_id: int, resend_id: str | None) -> None:
        await self.conn.execute(
            """UPDATE quest_mail_log SET status = 'sent', resend_id = %s, error = NULL,
                   updated_at = now() WHERE id = %s""", (resend_id, row_id))

    async def mark_failed(self, row_id: int, error: str) -> None:
        await self.conn.execute(
            """UPDATE quest_mail_log SET status = 'failed', error = %s, updated_at = now()
               WHERE id = %s""", (error[:500], row_id))

    async def record_skip(self, participant_id: int, mail_key: str, segment: str) -> None:
        await self.conn.execute(
            """INSERT INTO quest_mail_log (participant_id, mail_key, segment, status)
               VALUES (%s, %s, %s, 'skipped_cap')
               ON CONFLICT (participant_id, mail_key) DO NOTHING""",
            (participant_id, mail_key, segment))

    async def record_dry_run(self, participant_id: int, mail_key: str, segment: str) -> None:
        await self.conn.execute(
            """INSERT INTO quest_mail_dry_runs (participant_id, mail_key, segment)
               VALUES (%s, %s, %s) ON CONFLICT (participant_id, mail_key) DO NOTHING""",
            (participant_id, mail_key, segment))


# --- run --------------------------------------------------------------------

def batch_key(mail_key: str, claims: list[tuple[int, int]]) -> str:
    digest = hashlib.sha256(",".join(f"{i}:{a}" for i, a in claims).encode()).hexdigest()
    return f"quest-{mail_key}-{digest[:40]}"


async def run(store, settings: Settings, *, client=None,
              now: Callable[[], datetime] = utc_now) -> dict:
    """Send (or dry-run) everything due; returns a summary for logs and tests."""
    mode = await store.get_mode()
    report: dict = {"mode": mode, "effective": mode, "sent": 0, "failed": 0,
                    "skipped_cap": 0, "dry_run": 0, "mails": {}}
    if mode == "off":
        logger.info("Quest-Mails: Modus off, nichts zu tun")
        return report
    live = mode == "live"
    if live and not settings.api_key:
        logger.warning("Quest-Mails: Modus live ohne RESEND_API_KEY – verhalte mich wie dry-run")
        live = False
    report["effective"] = "live" if live else "dry-run"
    if live and client is None:
        client = ResendClient(settings.api_key)
    if not await store.try_lock():
        logger.warning("Quest-Mails: ein anderer Lauf ist aktiv, breche ab")
        report["locked"] = True
        return report
    try:
        snap = await store.load_snapshot(now())
        planned = plan(snap)
        if not planned:
            logger.info("Quest-Mails: nichts fällig (alle Kampagnen erledigt oder keine fällig)")
        for key in dict.fromkeys(item.mail_key for item in planned):
            items = [item for item in planned if item.mail_key == key]
            counts = report["mails"].setdefault(key, {})
            await process_key(store, settings, client, snap, key, items, live, counts)
            for status, count in counts.items():
                report[status] = report.get(status, 0) + count
    finally:
        await store.unlock()
    logger.info("Quest-Mails: %s", json.dumps(report, ensure_ascii=False))
    return report


async def process_key(store, settings, client, snap, key, items, live, counts):
    def bump(status, n=1):
        counts[status] = counts.get(status, 0) + n

    if not live:
        for item in items:
            if item.action == "send":
                await store.record_dry_run(item.person.id, key, item.segment)
                bump("dry_run")
            else:
                bump("skipped_cap")
        return
    claimed = []
    for item in items:
        if item.action == "skip_cap":
            await store.record_skip(item.person.id, key, item.segment)
            bump("skipped_cap")
            continue
        claim = await store.claim(item.person.id, key, item.segment)
        if claim is None:
            continue
        claimed.append((item, claim))
    for start in range(0, len(claimed), BATCH_SIZE):
        chunk = claimed[start:start + BATCH_SIZE]
        emails = []
        for item, _ in chunk:
            mail = render(key, item.segment, build_context(item.person, snap, settings, key))
            emails.append(email_payload(settings, item.person.email, item.person.mail_token,
                                        mail, key))
        try:
            ids = await client.send_batch(emails, batch_key(key, [c for _, c in chunk]))
        except ResendError as error:
            logger.error("Quest-Mails: Versand %s fehlgeschlagen: %s", key, error)
            for _, (row_id, _) in chunk:
                await store.mark_failed(row_id, str(error))
            bump("failed", len(chunk))
            continue
        for (_, (row_id, _)), resend_id in zip(chunk, ids, strict=False):
            await store.mark_sent(row_id, resend_id)
        bump("sent", len(chunk))


# --- preview, test and overview ---------------------------------------------

async def preview(store, settings: Settings, key: str, email: str | None = None,
                  now: Callable[[], datetime] = utc_now) -> list[dict]:
    """Recipients, segments and the would-be action for one mail key, ignoring time."""
    snap = await store.load_snapshot(now())
    rows = []
    cap = CapTracker(snap)
    if key in CAMPAIGN_BY_KEY:
        candidates = campaign_candidates(CAMPAIGN_BY_KEY[key], snap)
    elif key == "welcome":
        candidates = ((p, "welcome") for p in snap.people if p.mailable and welcome_due(p, snap))
    elif key.startswith("help-q") or key == "help":
        candidates = ((p, "help") for p in snap.people if p.mailable
                      for k, _ in help_keys(p, snap) if key in ("help", k))
    elif key in ("comeback-1", "comeback-2"):
        candidates = ((p, "comeback") for p in snap.people
                      if p.mailable and comeback_key(p, snap) == key)
    else:
        raise KeyError(key)
    for person, segment in candidates:
        if email and person.email != email.strip().lower():
            continue
        entry = snap.entries(person).get(key)
        if blocked(entry):
            action = f"bereits {entry.status}"
        elif cap.capped(person) and key != "welcome":
            action = "skip_cap"
        else:
            action = "send"
        row = {"email": person.email, "segment": segment, "action": action}
        if email:
            mail_key = key if key != "help" else next(
                (k for k, _ in help_keys(person, snap)), "help-q1")
            row["mail"] = render(mail_key, segment, build_context(person, snap, settings,
                                                                   mail_key))
        rows.append(row)
    return rows


async def send_test(settings: Settings, key: str, to: str, segment: str | None = None,
                    client=None) -> dict:
    """One test mail with example data to ``to`` (works in dry-run, needs the API key)."""
    if not settings.api_key and client is None:
        raise ResendError("RESEND_API_KEY ist nicht gesetzt")
    segment, mail = sample_mail(key, segment, settings)
    mail = {**mail, "subject": "[TEST] " + mail["subject"]}
    client = client or ResendClient(settings.api_key)
    resend_id = await client.send(email_payload(settings, to, "test", mail, f"test-{key}"))
    return {"key": key, "segment": segment, "to": to, "resend_id": resend_id}


async def overview(store, settings: Settings, now: Callable[[], datetime] = utc_now) -> dict:
    snap = await store.load_snapshot(now())
    conn = store.conn
    cursor = await conn.execute(
        """SELECT mail_key, segment, status, count(*) AS n FROM quest_mail_log
           GROUP BY mail_key, segment, status""")
    stats: dict[str, dict] = {}
    for r in await cursor.fetchall():
        entry = stats.setdefault(r["mail_key"], {"status": {}, "segments": {}})
        entry["status"][r["status"]] = entry["status"].get(r["status"], 0) + r["n"]
        if r["status"] == "sent":
            entry["segments"][r["segment"]] = entry["segments"].get(r["segment"], 0) + r["n"]
    campaigns = []
    for campaign in CAMPAIGNS:
        window = campaign_window(campaign, snap.now)
        own = stats.get(campaign.key, {"status": {}, "segments": {}})
        sent = own["status"].get("sent", 0)
        failed = own["status"].get("failed", 0)
        skipped = own["status"].get("skipped_cap", 0)
        if window == "past":
            status = "done" if own["status"] else "expired"
            segments = own["segments"]
        else:
            counts: dict[str, int] = {}
            open_left = 0
            for person, segment in campaign_candidates(campaign, snap):
                counts[segment] = counts.get(segment, 0) + 1
                if not blocked(snap.entries(person).get(campaign.key)):
                    open_left += 1
            segments = counts
            status = window
            if window == "due" and open_left == 0 and own["status"]:
                status = "done"
        campaigns.append({
            "key": campaign.key, "title": campaign.title, "send_at": campaign.send_at,
            "status": status,
            "segments": [{"segment": s, "count": c} for s, c in segments.items()],
            "sent": sent, "failed": failed, "skipped": skipped,
        })
    triggered = []
    for key in TRIGGERED_KEYS:
        total = sum(value["status"].get("sent", 0) for k, value in stats.items()
                    if k == key or (key == "help" and k.startswith("help-q")))
        triggered.append({"key": key, "sent_total": total})
    cursor = await conn.execute(
        """SELECT p.email, l.mail_key, l.segment, l.status, l.created_at
           FROM quest_mail_log l JOIN quest_participants p ON p.id = l.participant_id
           ORDER BY l.updated_at DESC, l.id DESC LIMIT 50""")
    recent = [dict(r) for r in await cursor.fetchall()]
    return {
        "mode": await store.get_mode(),
        "api_key_configured": bool(settings.api_key),
        "webhook_configured": bool(settings.webhook_secret),
        "campaigns": campaigns,
        "triggered": triggered,
        "recent": recent,
    }


# --- CLI --------------------------------------------------------------------

async def connect():
    from urllib.parse import quote_plus

    import psycopg
    from psycopg.rows import dict_row
    conninfo = "postgresql://{}:{}@{}:{}/{}".format(
        quote_plus(os.getenv("DB_USER", "")), quote_plus(os.getenv("DB_PASSWORD", "")),
        os.getenv("DB_HOST", "timescaledb"), os.getenv("DB_PORT", "5432"),
        os.getenv("DB_NAME", ""))
    return await psycopg.AsyncConnection.connect(conninfo, autocommit=True,
                                                 row_factory=dict_row)


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="python -m quest_mailer",
                                   description="E-Mails der HackTheRied Quest")
    commands = root.add_subparsers(dest="command", required=True)
    commands.add_parser("run", help="alles Fällige senden (Modus aus der Datenbank)")
    show = commands.add_parser("preview", help="Empfänger und Segmente zeigen, nichts senden")
    show.add_argument("mail_key")
    show.add_argument("--email")
    test = commands.add_parser("test", help="Testmail mit Beispieldaten an eine Adresse")
    test.add_argument("mail_key")
    test.add_argument("--to", required=True)
    test.add_argument("--segment")
    return root


async def main_async(argv: list[str]) -> int:
    args = parser().parse_args(argv)
    settings = Settings.from_env()
    if args.command == "test":
        try:
            result = await send_test(settings, args.mail_key, args.to, args.segment)
        except (KeyError, ResendError) as error:
            print(f"Fehler: {error}", file=sys.stderr)
            return 1
        print(json.dumps(result, ensure_ascii=False))
        return 0
    conn = await connect()
    try:
        store = PgMailStore(conn)
        if args.command == "run":
            print(json.dumps(await run(store, settings), ensure_ascii=False, default=str))
            return 0
        try:
            rows = await preview(store, settings, args.mail_key, args.email)
        except KeyError:
            print(f"Unbekannter Mail-Key: {args.mail_key}", file=sys.stderr)
            return 1
        for row in rows:
            print(f"{row['email']}\t{row['segment']}\t{row['action']}")
            if "mail" in row:
                print(f"\nBetreff: {row['mail']['subject']}\n\n{row['mail']['text']}")
        print(f"{len(rows)} Empfänger", file=sys.stderr)
        return 0
    finally:
        await conn.close()


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    return asyncio.run(main_async(sys.argv[1:]))


if __name__ == "__main__":
    sys.exit(main())
