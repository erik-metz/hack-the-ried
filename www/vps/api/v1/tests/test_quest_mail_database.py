"""Quest mail migration and a live run with a fake Resend against real PostgreSQL."""

import re
import sys
from contextlib import asynccontextmanager
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))

import quest_mailer as qm
from db_support import DatabaseCase
from endpoints import quest_mail
from endpoints.hackathon import HackathonRegistration, list_registrations, register
from endpoints.quest import QuestLogin, login, me
from psycopg.rows import dict_row

MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"
START = qm.berlin(2026, 12, 24, 14, 0)
W1 = qm.CAMPAIGN_BY_KEY["w1-share"].send_at
SETTINGS = qm.Settings(api_key="re_integration")


class Pool:
    def __init__(self, connection):
        self.conn = connection

    @asynccontextmanager
    async def connection(self):
        yield self.conn


class FakeResend:
    def __init__(self):
        self.batches = []

    async def send_batch(self, emails, idempotency_key):
        self.batches.append((emails, idempotency_key))
        return [f"re_{len(self.batches)}_{i}" for i in range(len(emails))]


class QuestMailDatabaseTests(DatabaseCase):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        for name in ("20261027_newsletter_subscribers.sql",
                     "20261029_registration_categories.sql",
                     "20261218_quest.sql", "20261219_quest_preview.sql"):
            await self.conn.execute((MIGRATIONS / name).read_text())
        # A participant from before the mail migration gets token and code.
        await self.conn.execute(
            "INSERT INTO quest_participants (email, age_confirmed) VALUES ('alt@example.org', true)")
        for _ in range(2):
            await self.conn.execute((MIGRATIONS / "20261220_quest_mail.sql").read_text())
        self.conn.row_factory = dict_row
        self.pool = Pool(self.conn)

    async def scalar(self, query, params=None):
        row = await (await self.conn.execute(query, params)).fetchone()
        return next(iter(row.values())) if isinstance(row, dict) else row[0]

    async def seed_quests(self):
        for n in range(1, 30):
            await self.conn.execute(
                """INSERT INTO quest_definitions (number, title, unlock_at, body_md,
                       answer_label, answer_kind, answer_hashes)
                   VALUES (%s, %s, %s, 'x', 'Zahl', 'number', ARRAY['00'])""",
                (n, f"Titel {n}", START + timedelta(days=2 * (n - 1))))

    async def test_migration_fills_tokens_and_codes(self):
        row = await (await self.conn.execute(
            "SELECT mail_token, referral_code FROM quest_participants")).fetchone()
        self.assertRegex(row["mail_token"], r"^[0-9a-f]{64}$")
        self.assertRegex(row["referral_code"], r"^[a-hjkmnp-z2-9]{7}$")
        self.assertEqual(await self.scalar(
            "SELECT value FROM quest_mail_settings WHERE key = 'mode'"), "dry-run")
        codes = await (await self.conn.execute(
            "SELECT quest_new_referral_code() AS c FROM generate_series(1, 200)")).fetchall()
        self.assertTrue(all(re.fullmatch(r"[a-hjkmnp-z2-9]{7}", r["c"]) for r in codes))

    async def test_referral_login_and_live_run(self):
        await self.seed_quests()
        inviter = await login(QuestLogin(email="lea@example.org", age_confirmed=True), self.pool)
        code = inviter["referral_code"]
        self.assertEqual(inviter["referred_count"], 0)
        kim = await login(QuestLogin(email="kim@example.org", age_confirmed=True,
                                     ref=code.upper()), self.pool)
        # A later login with another code does not change the referrer.
        await login(QuestLogin(email="kim@example.org", age_confirmed=True,
                               ref=kim["referral_code"]), self.pool)
        own = await login(QuestLogin(email="ole@example.org", age_confirmed=True,
                                     ref="unbekannt"), self.pool)
        self.assertEqual((await me(inviter["token"], self.pool))["referred_count"], 1)
        self.assertEqual(own["referred_count"], 0)
        self.assertEqual(await quest_mail.referrals("admin", self.pool), [
            {"email": "lea@example.org", "referral_code": code, "referred_count": 1},
            {"email": "alt@example.org", "referral_code": await self.scalar(
                "SELECT referral_code FROM quest_participants WHERE email='alt@example.org'"),
             "referred_count": 0},
            {"email": "kim@example.org", "referral_code": kim["referral_code"],
             "referred_count": 0},
            {"email": "ole@example.org", "referral_code": own["referral_code"],
             "referred_count": 0},
        ])

        await self.conn.execute(
            "UPDATE quest_participants SET created_at = %s, last_seen_at = %s",
            (START - timedelta(days=3), W1))
        await self.conn.execute(
            """INSERT INTO quest_solves (participant_id, quest_number, solved_at, attempts)
               SELECT id, 1, %s, 1 FROM quest_participants
               WHERE email IN ('lea@example.org', 'kim@example.org', 'alt@example.org')""",
            (START + timedelta(hours=1),))
        await self.conn.execute(
            "UPDATE quest_participants SET mail_unsubscribed_at = now() "
            "WHERE email = 'alt@example.org'")

        client = FakeResend()
        store = qm.PgMailStore(self.conn)
        now = W1 + timedelta(minutes=1)
        dry = await qm.run(store, SETTINGS, client=client, now=lambda: now)
        self.assertEqual((dry["effective"], dry["dry_run"]), ("dry-run", 2))
        self.assertEqual(await self.scalar("SELECT count(*) FROM quest_mail_dry_runs"), 2)
        self.assertEqual(await self.scalar("SELECT count(*) FROM quest_mail_log"), 0)

        await quest_mail.set_mail_mode(quest_mail.ModeUpdate(mode="live"), "admin", self.pool)
        first = await qm.run(store, SETTINGS, client=client, now=lambda: now)
        second = await qm.run(store, SETTINGS, client=client, now=lambda: now + timedelta(hours=1))
        self.assertEqual((first["sent"], second["sent"]), (2, 0))
        self.assertEqual(len(client.batches), 1)
        rows = await (await self.conn.execute(
            """SELECT p.email, l.mail_key, l.segment, l.status, l.resend_id, l.attempts
               FROM quest_mail_log l JOIN quest_participants p ON p.id = l.participant_id
               ORDER BY p.email""")).fetchall()
        self.assertEqual([(r["email"], r["mail_key"], r["segment"], r["status"], r["attempts"])
                          for r in rows],
                         [("kim@example.org", "w1-share", "share", "sent", 1),
                          ("lea@example.org", "w1-share", "share", "sent", 1)])
        self.assertTrue(all(r["resend_id"].startswith("re_1_") for r in rows))
        sent_to = {email["to"][0] for email in client.batches[0][0]}
        self.assertEqual(sent_to, {"kim@example.org", "lea@example.org"})
        lea_mail = next(e for e in client.batches[0][0] if e["to"] == ["lea@example.org"])
        self.assertIn(f"quest?von={code}", lea_mail["text"])

        overview = await qm.overview(store, SETTINGS, now=lambda: now + timedelta(hours=1))
        self.assertEqual(overview["mode"], "live")
        w1 = overview["campaigns"][0]
        self.assertEqual((w1["key"], w1["status"], w1["sent"]), ("w1-share", "done", 2))
        self.assertEqual(overview["campaigns"][1]["status"], "upcoming")
        self.assertEqual(len(overview["recent"]), 2)

        # Webhook bounce suppresses via resend_id; one-click unsubscribe works.
        await self.conn.execute(
            """UPDATE quest_participants SET mail_suppressed_at = now(),
                   mail_suppressed_reason = 'bounced'
               WHERE id IN (SELECT participant_id FROM quest_mail_log WHERE resend_id = %s)""",
            (rows[0]["resend_id"],))
        token = await self.scalar(
            "SELECT mail_token FROM quest_participants WHERE email = 'lea@example.org'")
        await quest_mail.unsubscribe_one_click(token, self.pool)
        await quest_mail.unsubscribe_one_click("unbekannt", self.pool)
        self.assertEqual(await self.scalar(
            "SELECT count(*) FROM quest_participants WHERE mail_unsubscribed_at IS NOT NULL"), 2)

        # Nobody is left for w2: kim is suppressed, lea and alt unsubscribed.
        w2 = qm.CAMPAIGN_BY_KEY["w2-firstweek"].send_at + timedelta(minutes=1)
        report = await qm.run(store, SETTINGS, client=client, now=lambda: w2)
        self.assertEqual(report["mails"].get("w2-firstweek", {}).get("sent", 0), 1)
        self.assertEqual(client.batches[-1][0][0]["to"], ["ole@example.org"])

    async def test_two_runs_cannot_hold_the_lock(self):
        store = qm.PgMailStore(self.conn)
        self.assertTrue(await store.try_lock())
        import psycopg
        other = await psycopg.AsyncConnection.connect(**self.db, autocommit=True,
                                                      row_factory=dict_row)
        try:
            self.assertFalse(await qm.PgMailStore(other).try_lock())
        finally:
            await other.close()
            await store.unlock()

    async def test_hackathon_team_fields(self):
        data = {"email": "kim@example.org", "name": "Kim", "age": 20, "days": "18",
                "consent": True, "team_status": "has_team", "team_name": "Riedfüchse"}
        await register(HackathonRegistration(**data), self.pool)
        await register(HackathonRegistration(**{**data, "team_status": "looking"}), self.pool)
        rows = await list_registrations("admin", self.pool)
        self.assertEqual((rows[0]["team_status"], rows[0]["team_name"]), ("looking", None))
