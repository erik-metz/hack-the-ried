"""Quest mail endpoints: unsubscribe, Svix-verified webhook, admin, referral, teams."""

import base64
import hashlib
import hmac
import json
import os
import time
import unittest
from typing import ClassVar
from unittest.mock import AsyncMock, patch

from dependencies import get_db_pool, verify_admin_key
from endpoints import quest_mail
from endpoints.hackathon import HackathonRegistration, register
from endpoints.quest import QuestLogin, login, me
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError
from quest_fakes import FakeConnection, FakePool

KEY = b"0123456789abcdef0123456789abcdef"
SECRET = "whsec_" + base64.b64encode(KEY).decode()


def sign(body: bytes, msg_id="msg_1", timestamp=None, key=KEY):
    timestamp = str(int(time.time() if timestamp is None else timestamp))
    digest = hmac.new(key, f"{msg_id}.{timestamp}.".encode() + body, hashlib.sha256).digest()
    return {"svix-id": msg_id, "svix-timestamp": timestamp,
            "svix-signature": "v1," + base64.b64encode(digest).decode()}


def client_for(conn):
    app = FastAPI()
    app.include_router(quest_mail.router, prefix="/api/v1")
    app.dependency_overrides[get_db_pool] = lambda: FakePool(conn)
    app.dependency_overrides[verify_admin_key] = lambda: "admin"
    return TestClient(app)


class SvixTests(unittest.TestCase):
    BODY = b'{"type":"email.delivered"}'

    def test_valid_signature(self):
        self.assertTrue(quest_mail.verify_svix(SECRET, sign(self.BODY), self.BODY))

    def test_any_of_several_signatures(self):
        headers = sign(self.BODY)
        headers["svix-signature"] = "v1,AAAA " + headers["svix-signature"]
        self.assertTrue(quest_mail.verify_svix(SECRET, headers, self.BODY))

    def test_invalid_signature_or_body(self):
        self.assertFalse(quest_mail.verify_svix(SECRET, sign(self.BODY, key=b"x" * 32),
                                                self.BODY))
        self.assertFalse(quest_mail.verify_svix(SECRET, sign(self.BODY), self.BODY + b" "))
        headers = sign(self.BODY)
        headers["svix-signature"] = headers["svix-signature"].replace("v1,", "v2,")
        self.assertFalse(quest_mail.verify_svix(SECRET, headers, self.BODY))

    def test_too_old_or_from_the_future(self):
        now = time.time()
        self.assertFalse(quest_mail.verify_svix(SECRET, sign(self.BODY, timestamp=now - 301),
                                                self.BODY, now=now))
        self.assertFalse(quest_mail.verify_svix(SECRET, sign(self.BODY, timestamp=now + 301),
                                                self.BODY, now=now))
        self.assertTrue(quest_mail.verify_svix(SECRET, sign(self.BODY, timestamp=now - 290),
                                               self.BODY, now=now))

    def test_missing_headers_and_broken_secret(self):
        headers = sign(self.BODY)
        for name in headers:
            partial = {k: v for k, v in headers.items() if k != name}
            self.assertFalse(quest_mail.verify_svix(SECRET, partial, self.BODY))
        with self.assertLogs("endpoints.quest_mail", "ERROR"):
            self.assertFalse(quest_mail.verify_svix("whsec_***", headers, self.BODY))


class WebhookTests(unittest.TestCase):
    def post(self, event, conn=None, secret=SECRET, headers=None):
        conn = conn or FakeConnection(lambda q, p: [{"id": 1}] if "RETURNING id" in q else [])
        body = json.dumps(event).encode()
        env = {"RESEND_WEBHOOK_SECRET": secret} if secret else {}
        with patch.dict(os.environ, env, clear=False):
            if not secret:
                os.environ.pop("RESEND_WEBHOOK_SECRET", None)
            response = client_for(conn).post("/api/v1/quest/mail/resend-webhook", content=body,
                                             headers=headers or sign(body))
        return response, conn

    def test_without_secret_503(self):
        response, conn = self.post({"type": "email.bounced"}, secret=None)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(conn.calls, [])

    def test_bad_signature_400(self):
        response, conn = self.post({"type": "email.bounced"},
                                   headers={"svix-id": "a", "svix-timestamp": "1",
                                            "svix-signature": "v1,x"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(conn.calls, [])

    def test_hard_bounce_suppresses_and_is_stored(self):
        event = {"type": "email.bounced", "data": {
            "email_id": "re_1", "to": ["Kim@Example.org"],
            "bounce": {"type": "Permanent", "subType": "General", "message": "no"}}}
        response, conn = self.post(event)
        self.assertEqual(response.json(), {"success": True})
        _, params = conn.queries("INSERT INTO quest_mail_events")[0]
        self.assertEqual(params[:3], ("msg_1", "re_1", "email.bounced"))
        self.assertIn("Permanent", params[3])
        self.assertNotIn("kim@", params[3].lower())
        query, params = conn.queries("UPDATE quest_participants")[0]
        self.assertIn("mail_suppressed_at", query)
        self.assertEqual(params, ("bounced", "re_1", ["kim@example.org"]))

    def test_complaint_suppresses(self):
        _, conn = self.post({"type": "email.complained", "data": {"email_id": "re_2"}})
        self.assertEqual(conn.queries("UPDATE quest_participants")[0][1][0], "complained")

    def test_transient_bounce_and_delivery_do_not_suppress(self):
        for event in ({"type": "email.bounced", "data": {"bounce": {"type": "Transient"}}},
                      {"type": "email.delivered", "data": {"email_id": "re_3"}}):
            response, conn = self.post(event)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(conn.queries("INSERT INTO quest_mail_events")), 1)
            self.assertEqual(conn.queries("UPDATE quest_participants"), [])

    def test_redelivered_event_is_ignored(self):
        conn = FakeConnection(lambda q, p: [])
        response, conn = self.post({"type": "email.complained", "data": {}}, conn=conn)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(conn.queries("UPDATE quest_participants"), [])


class UnsubscribeTests(unittest.TestCase):
    def test_one_click_and_json_variant(self):
        conn = FakeConnection()
        client = client_for(conn)
        one = client.post("/api/v1/quest/mail/unsubscribe/tok123",
                          content="List-Unsubscribe=One-Click",
                          headers={"Content-Type": "application/x-www-form-urlencoded"})
        two = client.post("/api/v1/quest/mail/unsubscribe", json={"token": "tok456"})
        self.assertEqual((one.status_code, one.json()), (200, {"success": True}))
        self.assertEqual((two.status_code, two.json()), (200, {"success": True}))
        updates = conn.queries("UPDATE quest_participants")
        self.assertEqual([params for _, params in updates], [("tok123",), ("tok456",)])
        self.assertIn("coalesce(mail_unsubscribed_at, now())", updates[0][0])
        self.assertNotIn("newsletter", updates[0][0])

    def test_unknown_or_overlong_token_still_200(self):
        conn = FakeConnection()
        response = client_for(conn).post("/api/v1/quest/mail/unsubscribe/" + "x" * 300)
        self.assertEqual(response.json(), {"success": True})
        self.assertEqual(conn.calls, [])


class AdminTests(unittest.IsolatedAsyncioTestCase):
    async def test_mode_is_validated_and_stored(self):
        conn = FakeConnection()
        result = await quest_mail.set_mail_mode(quest_mail.ModeUpdate(mode="live"), "admin",
                                                FakePool(conn))
        self.assertEqual(result, {"mode": "live"})
        self.assertEqual(conn.queries("quest_mail_settings")[0][1], ("live",))
        with self.assertRaises(ValidationError):
            quest_mail.ModeUpdate(mode="loud")

    async def test_preview_with_example_data(self):
        result = await quest_mail.mail_preview("admin", "w6-hackathon", "not_registered")
        self.assertEqual(result["subject"], "Komm zum HackTheRied-Hackathon!")
        self.assertIn("<html", result["html"])
        self.assertIn("/hackathon", result["text"])
        default = await quest_mail.mail_preview("admin", "help", None)
        self.assertEqual(default["segment"], "help")
        with self.assertRaises(HTTPException) as error:
            await quest_mail.mail_preview("admin", "w6-hackathon", "share")
        self.assertEqual(error.exception.status_code, 404)

    async def test_test_mail_needs_key_and_uses_test_prefix(self):
        payload = quest_mail.TestMailRequest(key="w1-share", to=" Me@Example.org ")
        self.assertEqual(payload.to, "me@example.org")
        with patch.dict(os.environ, {"RESEND_API_KEY": ""}), \
                self.assertRaises(HTTPException) as error:
            await quest_mail.mail_test(payload, "admin")
        self.assertEqual(error.exception.status_code, 503)
        sender = AsyncMock(return_value={"resend_id": "re_9"})
        with patch.dict(os.environ, {"RESEND_API_KEY": "re_k"}), \
                patch("quest_mailer.send_test", sender):
            self.assertEqual(await quest_mail.mail_test(payload, "admin"), {"resend_id": "re_9"})
        self.assertEqual(sender.call_args.args[1:], ("w1-share", "me@example.org", None))

    async def test_referrals_sorted_without_preview(self):
        rows = [{"email": "a@example.org", "referral_code": "abc2345", "referred_count": 3}]
        conn = FakeConnection(lambda q, p: rows)
        self.assertEqual(await quest_mail.referrals("admin", FakePool(conn)), rows)
        query = conn.calls[0][0]
        self.assertIn("NOT p.is_preview", query)
        self.assertIn("ORDER BY referred_count DESC", query)


def login_conn(existing=None):
    def handler(query, params):
        if "SELECT id FROM quest_participants WHERE email" in query:
            return [{"id": existing}] if existing else []
        if "INSERT INTO quest_participants" in query:
            return [{"id": existing or 7, "referral_code": "abc2345"}]
        if "referred_by = %s" in query:
            return [{"referred": 2}]
        return []
    return FakeConnection(handler)


class ReferralTests(unittest.IsolatedAsyncioTestCase):
    def test_ref_is_normalized_or_dropped(self):
        def ref(value):
            return QuestLogin(email="a@example.org", age_confirmed=True, ref=value).ref
        self.assertEqual(ref(" AbC2345 "), "abc2345")
        for broken in ("abc-123", "x" * 13, "", "<script>"):
            self.assertIsNone(ref(broken))
        self.assertIsNone(QuestLogin(email="a@example.org", age_confirmed=True).ref)

    async def test_new_participant_is_linked_and_sees_own_code(self):
        conn = login_conn()
        result = await login(QuestLogin(email="a@example.org", age_confirmed=True,
                                        ref="Zz9yx87"), FakePool(conn))
        query, params = conn.queries("INSERT INTO quest_participants")[0]
        self.assertIn("WHERE referral_code = %s AND NOT is_preview", query)
        self.assertNotIn("referred_by", query.split("ON CONFLICT")[1])
        self.assertEqual(params, ("a@example.org", False, "zz9yx87"))
        self.assertEqual((result["referral_code"], result["referred_count"]), ("abc2345", 2))

    async def test_existing_participant_keeps_referrer(self):
        conn = login_conn(existing=5)
        await login(QuestLogin(email="a@example.org", age_confirmed=True, ref="zz9yx87"),
                    FakePool(conn))
        self.assertIsNone(conn.queries("INSERT INTO quest_participants")[0][1][2])

    async def test_me_reports_referrals(self):
        def handler(query, params):
            if "UPDATE quest_sessions" in query:
                return [{"id": 7, "email": "a@example.org", "is_preview": False,
                         "referral_code": "abc2345"}]
            if "referred_by = %s" in query:
                return [{"referred": 4}]
            return []
        result = await me("token", FakePool(FakeConnection(handler)))
        self.assertEqual((result["referral_code"], result["referred_count"]), ("abc2345", 4))


class TeamFieldTests(unittest.IsolatedAsyncioTestCase):
    BASE: ClassVar[dict] = {"email": "kim@example.org", "name": "Kim", "age": 20, "days": "both",
            "consent": True}

    def test_team_fields(self):
        item = HackathonRegistration(**self.BASE, team_status="has_team", team_name=" Füchse ")
        self.assertEqual((item.team_status, item.team_name), ("has_team", "Füchse"))
        looking = HackathonRegistration(**self.BASE, team_status="looking", team_name="X")
        self.assertIsNone(looking.team_name)
        empty = HackathonRegistration(**self.BASE)
        self.assertEqual((empty.team_status, empty.team_name), (None, None))
        for bad in ({"team_status": "duo"}, {"team_status": "has_team", "team_name": "x" * 101}):
            with self.assertRaises(ValidationError):
                HackathonRegistration(**self.BASE, **bad)

    async def test_team_fields_are_stored(self):
        conn = FakeConnection()
        await register(HackathonRegistration(**self.BASE, team_status="has_team",
                                             team_name="Füchse"), FakePool(conn))
        query, params = conn.queries("INSERT INTO hackathon_registrations")[0]
        self.assertEqual(params[-2:], ("has_team", "Füchse"))
        self.assertIn("team_name = EXCLUDED.team_name", query)


if __name__ == "__main__":
    unittest.main()
