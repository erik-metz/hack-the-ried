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
                     "20261218_quest.sql", "20261218_quest.sql"):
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

    async def scalar(self, query, params=None):
        row = await (await self.conn.execute(query, params)).fetchone()
        return next(iter(row.values())) if isinstance(row, dict) else row[0]
