"""Apply the quest migration to a disposable database and play one quest."""

import os
import sys
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))

import psycopg
from db_support import DatabaseCase
from endpoints import quest
from endpoints.hackathon import HackathonRegistration, register
from endpoints.quest import QuestAnswer, QuestDefinitions, QuestLogin
from fastapi import HTTPException
from psycopg.rows import dict_row
from quest_answers import answer_hash

MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"
NOW = datetime(2026, 12, 24, 14, 0, tzinfo=UTC)


class Pool:
    def __init__(self, connection):
        self.conn = connection

    @asynccontextmanager
    async def connection(self):
        yield self.conn


@patch.dict(os.environ, {"QUEST_ANSWER_SECRET": "integration-secret"})
@patch.object(quest, "utc_now", lambda: NOW)
class QuestDatabaseTests(DatabaseCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        for name in ("20261027_newsletter_subscribers.sql",
                     "20261029_registration_categories.sql",
                     "20261218_quest.sql", "20261218_quest.sql",
                     "20261219_quest_preview.sql", "20261219_quest_preview.sql",
                     "20261220_quest_mail.sql"):
            await self.conn.execute((MIGRATIONS / name).read_text())
        self.conn.row_factory = dict_row
        self.pool = Pool(self.conn)

    async def seed(self):
        payload = QuestDefinitions(quests=[
            {"number": 1, "title": "Pegel", "unlock_at": NOW - timedelta(hours=1),
             "body_md": "Wie hoch?", "answer_label": "Zahl", "answer_kind": "number",
             "answers": ["12,50"], "success_md": "Richtig!"},
            {"number": 2, "title": "Später", "unlock_at": NOW + timedelta(days=2),
             "body_md": "Geheim", "answer_label": "Wort", "answer_kind": "text",
             "answers": ["Rhein"]},
        ])
        self.assertEqual(await quest.upsert_definitions(payload, "admin", self.pool), {"updated": 2})
        # A second seed run updates in place.
        self.assertEqual(await quest.upsert_definitions(payload, "admin", self.pool), {"updated": 2})

    async def test_login_answer_and_solve(self):
        await self.seed()
        stored = await self.scalar("SELECT answer_hashes::text FROM quest_definitions WHERE number=1")
        self.assertEqual(stored, "{" + answer_hash("integration-secret", "12.5") + "}")

        login = await quest.login(QuestLogin(email="Kim@Example.org", age_confirmed=True), self.pool)
        token = login["token"]
        self.assertEqual(await self.scalar("SELECT count(*) FROM quest_sessions WHERE token_hash=%s",
                                           (token,)), 0)
        self.assertEqual(await self.scalar(
            "SELECT consent_text_version FROM newsletter_subscribers WHERE email='kim@example.org'"),
            "quest-2026-12-v1")

        locked = await quest.quest_detail(2, token, self.pool)
        self.assertEqual(locked.status_code, 403)

        wrong = await quest.answer(1, QuestAnswer(answer="13"), token, self.pool)
        self.assertEqual((wrong["correct"], wrong["retry_after"]), (False, None))
        right = await quest.answer(1, QuestAnswer(answer=" 12.5 "), token, self.pool)
        self.assertTrue(right["correct"])
        self.assertEqual(right["success_md"], "Richtig!")
        again = await quest.answer(1, QuestAnswer(answer="12.50"), token, self.pool)
        self.assertTrue(again["already_solved"])

        self.assertEqual(await self.scalar("SELECT attempts FROM quest_solves"), 2)
        self.assertEqual(await self.scalar("SELECT count(*) FROM quest_attempts"), 2)
        self.assertEqual(await self.scalar(
            "SELECT answer_normalized FROM quest_attempts WHERE NOT correct"), "13")

        me = await quest.me(token, self.pool)
        self.assertEqual([item["number"] for item in me["solved"]], [1])
        calendar = await quest.calendar(token, self.pool)
        self.assertEqual([(q["title"], q["solved"]) for q in calendar["quests"]],
                         [("Pegel", True), (None, False)])

        overview = await quest.overview("admin", self.pool)
        self.assertEqual(overview["participants"], 1)
        self.assertEqual(overview["quests"][0]["solves"], 1)
        self.assertEqual(overview["quests"][0]["attempts"], 2)
        self.assertEqual(overview["recent_solves"][0]["email"], "kim@example.org")
        people = await quest.participants("admin", self.pool)
        self.assertEqual(people[0]["solved_count"], 1)
        self.assertEqual(await quest.wrong_answers("admin", 1, self.pool),
                         [{"answer_normalized": "13", "count": 1}])

        # Logging in again keeps an earlier newsletter opt-out.
        await self.conn.execute("UPDATE newsletter_subscribers SET unsubscribed_at=now()")
        await quest.login(QuestLogin(email="kim@example.org", age_confirmed=True), self.pool)
        self.assertEqual(await self.scalar(
            "SELECT count(*) FROM newsletter_subscribers WHERE unsubscribed_at IS NULL"), 0)

        await quest.logout(token, self.pool)
        with self.assertRaises(HTTPException):
            await quest.me(token, self.pool)

        await quest.remove_participant(quest.ParticipantRemoval(email="kim@example.org"),
                                       "admin", self.pool)
        for table in ("quest_participants", "quest_sessions", "quest_attempts", "quest_solves"):
            self.assertEqual(await self.scalar(f"SELECT count(*) FROM {table}"), 0)

    async def test_brake_counts_wrong_answers_in_the_database(self):
        await self.seed()
        token = (await quest.login(QuestLogin(email="a@example.org", age_confirmed=True),
                                   self.pool))["token"]
        results = [await quest.answer(1, QuestAnswer(answer=str(n)), token, self.pool)
                   for n in range(3)]
        self.assertEqual(results[-1]["retry_after"], 60)
        blocked = await quest.answer(1, QuestAnswer(answer="12.5"), token, self.pool)
        self.assertEqual(blocked.status_code, 429)

    async def test_hackathon_registration_upserts(self):
        data = {"email": "kim@example.org", "name": "Kim", "age": 16, "days": "18",
                "parent_consent": True, "consent": True}
        await register(HackathonRegistration(**data), self.pool)
        await register(HackathonRegistration(**{**data, "days": "both", "age": 17}), self.pool)
        row = await (await self.conn.execute("SELECT * FROM hackathon_registrations")).fetchall()
        self.assertEqual(len(row), 1)
        self.assertEqual((row[0]["days"], row[0]["age"]), ("both", 17))
        self.assertEqual(await self.scalar(
            "SELECT consent_text_version FROM newsletter_subscribers"), "hackathon-2027-v1")
        with self.assertRaises(psycopg.errors.CheckViolation):
            await self.conn.execute("""INSERT INTO hackathon_registrations
                (email, name, age, days, parent_consent) VALUES ('x@y.de','X',12,'18',false)""")

    async def test_preview_sees_everything_and_stays_out_of_statistics(self):
        await self.seed()
        key = "vorschau-geheim42@hack-the-ried.de"
        with patch.dict(os.environ, {"QUEST_PREVIEW_KEY": key}):
            preview = await quest.login(QuestLogin(email=key.upper(), age_confirmed=True),
                                        self.pool)
            again = await quest.login(QuestLogin(email=key, age_confirmed=True), self.pool)
            with self.assertRaises(HTTPException) as error:
                await quest.login(QuestLogin(email=quest.PREVIEW_EMAIL, age_confirmed=True),
                                  self.pool)
            self.assertEqual(error.exception.status_code, 400)
            normal = await quest.login(QuestLogin(email="kim@example.org", age_confirmed=True),
                                       self.pool)
        self.assertEqual((preview["email"], preview["preview"]), (quest.PREVIEW_EMAIL, True))
        self.assertFalse(normal["preview"])
        rows = await (await self.conn.execute(
            "SELECT email, is_preview FROM quest_participants ORDER BY id")).fetchall()
        self.assertEqual([(r["email"], r["is_preview"]) for r in rows],
                         [(quest.PREVIEW_EMAIL, True), ("kim@example.org", False)])
        self.assertEqual(await self.scalar(
            "SELECT array_agg(email ORDER BY email)::text FROM newsletter_subscribers"),
            "{kim@example.org}")
        dump = await self.scalar(
            """SELECT concat_ws(' ', (SELECT string_agg(p::text, ' ') FROM quest_participants p),
                                     (SELECT string_agg(s::text, ' ') FROM quest_sessions s),
                                     (SELECT string_agg(n::text, ' ') FROM newsletter_subscribers n))""")
        self.assertNotIn("geheim42", dump)

        token, other = preview["token"], normal["token"]
        self.assertNotEqual(token, again["token"])
        self.assertTrue((await quest.me(token, self.pool))["preview"])
        self.assertFalse((await quest.me(other, self.pool))["preview"])
        calendar = await quest.calendar(token, self.pool)
        self.assertEqual([(q["unlocked"], q["title"]) for q in calendar["quests"]],
                         [(True, "Pegel"), (True, "Später")])
        calendar = await quest.calendar(other, self.pool)
        self.assertEqual([(q["unlocked"], q["title"]) for q in calendar["quests"]],
                         [(True, "Pegel"), (False, None)])
        self.assertEqual((await quest.quest_detail(2, token, self.pool))["body_md"], "Geheim")
        self.assertEqual((await quest.quest_detail(2, other, self.pool)).status_code, 403)
        self.assertEqual((await quest.answer(2, QuestAnswer(answer="Main"), other,
                                             self.pool)).status_code, 403)

        await quest.answer(2, QuestAnswer(answer="Main"), token, self.pool)
        self.assertTrue((await quest.answer(2, QuestAnswer(answer="rhein"), token,
                                            self.pool))["correct"])
        await quest.answer(1, QuestAnswer(answer="1"), token, self.pool)
        await quest.answer(1, QuestAnswer(answer="12,5"), token, self.pool)
        await quest.answer(1, QuestAnswer(answer="7"), other, self.pool)

        overview = await quest.overview("admin", self.pool)
        self.assertEqual(overview["participants"], 1)
        self.assertEqual([(q["solves"], q["attempts"], q["first_solved_at"])
                          for q in overview["quests"]], [(0, 1, None), (0, 0, None)])
        self.assertEqual(overview["recent_solves"], [])
        people = await quest.participants("admin", self.pool)
        self.assertEqual([p["email"] for p in people], ["kim@example.org"])
        self.assertEqual(await quest.wrong_answers("admin", 1, self.pool),
                         [{"answer_normalized": "7", "count": 1}])
        self.assertEqual(await quest.wrong_answers("admin", 2, self.pool), [])

    async def test_twenty_logins_per_email_and_hour_survive_logout(self):
        form = QuestLogin(email="kim@example.org", age_confirmed=True)
        for _ in range(quest.LOGIN_LIMIT_PER_EMAIL):
            await quest.logout((await quest.login(form, self.pool))["token"], self.pool)
        blocked = await quest.login(form, self.pool)
        self.assertEqual(blocked.status_code, 429)
        self.assertTrue(3590 <= int(blocked.headers["retry-after"]) <= 3600)
        self.assertEqual(await self.scalar("SELECT count(*) FROM quest_sessions"), 0)
        # Another address is not affected.
        other = await quest.login(QuestLogin(email="lea@example.org", age_confirmed=True),
                                  self.pool)
        self.assertIn("token", other)
        # Once the oldest login leaves the window, one more is allowed.
        await self.conn.execute(
            """UPDATE quest_logins SET logged_in_at = now() - interval '61 minutes'
               WHERE ctid = (SELECT ctid FROM quest_logins ORDER BY logged_in_at LIMIT 1)""")
        self.assertIn("token", await quest.login(form, self.pool))
        self.assertEqual(await self.scalar(
            """SELECT count(*) FROM quest_logins l JOIN quest_participants p
               ON p.id = l.participant_id WHERE p.email = 'kim@example.org'"""), 20)

    async def test_three_hundred_new_participants_per_hour(self):
        await quest.login(QuestLogin(email="kim@example.org", age_confirmed=True), self.pool)
        await self.conn.execute(
            """INSERT INTO quest_participants (email, age_confirmed, created_at)
               SELECT 'p' || n || '@example.org', true, now() - interval '30 minutes'
               FROM generate_series(1, 299) n""")
        blocked = await quest.login(QuestLogin(email="neu@example.org", age_confirmed=True),
                                    self.pool)
        self.assertEqual(blocked.status_code, 429)
        retry = int(blocked.headers["retry-after"])
        self.assertTrue(1790 <= retry <= 1800, retry)
        self.assertEqual(await self.scalar(
            "SELECT count(*) FROM quest_participants WHERE email = 'neu@example.org'"), 0)
        self.assertEqual(await self.scalar(
            "SELECT count(*) FROM newsletter_subscribers WHERE email = 'neu@example.org'"), 0)
        # Known participants still get in.
        known = await quest.login(QuestLogin(email="p1@example.org", age_confirmed=True),
                                  self.pool)
        self.assertIn("token", known)
        await self.conn.execute(
            "UPDATE quest_participants SET created_at = now() - interval '2 hours' "
            "WHERE email = 'p1@example.org'")
        self.assertIn("token", await quest.login(
            QuestLogin(email="neu@example.org", age_confirmed=True), self.pool))

    async def test_hundred_new_hackathon_registrations_per_hour(self):
        await self.conn.execute(
            """INSERT INTO hackathon_registrations (email, name, age, days, created_at)
               SELECT 'h' || n || '@example.org', 'H', 30, 'both', now() - interval '10 minutes'
               FROM generate_series(1, 100) n""")
        data = {"email": "kim@example.org", "name": "Kim", "age": 20, "days": "18",
                "consent": True}
        blocked = await register(HackathonRegistration(**data), self.pool)
        self.assertEqual(blocked.status_code, 429)
        retry = int(blocked.headers["retry-after"])
        self.assertTrue(2990 <= retry <= 3000, retry)
        self.assertEqual(await self.scalar(
            "SELECT count(*) FROM hackathon_registrations WHERE email = 'kim@example.org'"), 0)
        update = await register(HackathonRegistration(**{**data, "email": "h1@example.org"}),
                                self.pool)
        self.assertEqual(update, {"success": True})
        self.assertEqual(await self.scalar(
            "SELECT days FROM hackathon_registrations WHERE email = 'h1@example.org'"), "18")

    async def scalar(self, query, params=None):
        row = await (await self.conn.execute(query, params)).fetchone()
        return next(iter(row.values())) if isinstance(row, dict) else row[0]
