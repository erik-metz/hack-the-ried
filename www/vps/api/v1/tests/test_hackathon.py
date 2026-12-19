import json
import unittest
from decimal import Decimal

from endpoints import hackathon
from endpoints.hackathon import (
    HackathonRegistration,
    RegistrationRemoval,
    list_registrations,
    register,
    remove_registration,
)
from endpoints.quest import LOCK_CLASS
from fastapi import HTTPException
from pydantic import ValidationError
from quest_fakes import FakeConnection, FakePool


def registration(**overrides):
    data = {"email": " Kim@Example.org ", "name": " Kim ", "age": 16, "school": "  ",
            "diet": "vegetarisch", "days": "both", "parent_consent": True, "consent": True}
    data.update(overrides)
    return HackathonRegistration(**data)


class HackathonValidationTests(unittest.TestCase):
    def test_fields_are_normalized(self):
        item = registration()
        self.assertEqual(item.email, "kim@example.org")
        self.assertEqual(item.name, "Kim")
        self.assertIsNone(item.school)
        self.assertEqual(item.diet, "vegetarisch")

    def test_invalid_values_are_rejected(self):
        for override in ({"days": "20"}, {"age": 7}, {"age": 100}, {"email": "kim"},
                         {"name": "   "}, {"name": "x" * 101}, {"school": "s" * 151},
                         {"diet": "d" * 301}):
            with self.subTest(override=override), self.assertRaises(ValidationError):
                registration(**override)

    def test_consent_is_required_field(self):
        with self.assertRaises(ValidationError):
            HackathonRegistration(email="kim@example.org", name="Kim", age=20, days="18")


class HackathonEndpointTests(unittest.IsolatedAsyncioTestCase):
    async def test_consent_must_be_given(self):
        conn = FakeConnection()
        with self.assertRaises(HTTPException) as error:
            await register(registration(consent=False), FakePool(conn))
        self.assertEqual(error.exception.status_code, 400)
        self.assertEqual(conn.calls, [])

    async def test_minors_need_parent_consent(self):
        conn = FakeConnection()
        with self.assertRaises(HTTPException) as error:
            await register(registration(age=17, parent_consent=False), FakePool(conn))
        self.assertEqual(error.exception.status_code, 400)
        self.assertIn("Eltern", error.exception.detail)
        self.assertEqual(conn.calls, [])

    async def test_adults_do_not_need_parent_consent(self):
        conn = FakeConnection()
        result = await register(registration(age=18, parent_consent=False), FakePool(conn))
        self.assertEqual(result, {"success": True})

    async def test_registration_upserts_and_subscribes_newsletter(self):
        conn = FakeConnection()
        await register(registration(), FakePool(conn))
        query, params = conn.queries("INSERT INTO hackathon_registrations")[0]
        self.assertIn("ON CONFLICT (email) DO UPDATE", query)
        self.assertIn("updated_at = now()", query)
        self.assertEqual(params, ("kim@example.org", "Kim", 16, None, "vegetarisch", "both", True,
                                  None, None))
        self.assertIn("team_status = EXCLUDED.team_status", query)
        query, params = conn.queries("INSERT INTO newsletter_subscribers")[0]
        self.assertIn("ON CONFLICT (email, category) DO NOTHING", query)
        self.assertIn("'newsletter'", query)
        self.assertEqual(params, ("kim@example.org", "hackathon-2027-v1"))

    async def test_hundred_new_registrations_per_hour(self):
        def handler(query, params):
            if "OFFSET" in query:
                return [{"retry_after": Decimal("600.1")}]
            return []

        conn = FakeConnection(handler)
        response = await register(registration(), FakePool(conn))
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.headers["retry-after"], "601")
        body = json.loads(response.body)
        self.assertEqual(body["retry_after"], 601)
        self.assertIn("11 Minuten", body["detail"])
        _, params = conn.queries("pg_advisory_xact_lock")[0]
        self.assertEqual(params, (LOCK_CLASS, hackathon.NEW_REGISTRATION_LOCK))
        query, params = conn.queries("OFFSET")[0]
        self.assertIn("FROM hackathon_registrations", query)
        self.assertEqual(params[-1], 99)
        self.assertEqual(hackathon.NEW_REGISTRATION_LIMIT, 100)
        self.assertEqual(conn.queries("INSERT INTO hackathon_registrations"), [])
        self.assertEqual(conn.queries("INSERT INTO newsletter_subscribers"), [])

    async def test_updates_of_existing_registrations_are_not_limited(self):
        def handler(query, params):
            if "SELECT 1 FROM hackathon_registrations" in query:
                return [{"?column?": 1}]
            if "OFFSET" in query:
                return [{"retry_after": Decimal(600)}]
            return []

        conn = FakeConnection(handler)
        self.assertEqual(await register(registration(), FakePool(conn)), {"success": True})
        self.assertEqual(conn.queries("OFFSET"), [])
        self.assertEqual(len(conn.queries("INSERT INTO hackathon_registrations")), 1)

    async def test_admin_list_and_delete(self):
        row = {"email": "kim@example.org", "name": "Kim"}
        conn = FakeConnection(lambda q, p: [row])
        self.assertEqual(await list_registrations("admin", FakePool(conn)), [row])
        await remove_registration(RegistrationRemoval(email="KIM@example.org"), "admin",
                                  FakePool(conn))
        query, params = conn.calls[-1]
        self.assertIn("DELETE FROM hackathon_registrations", query)
        self.assertEqual(params, ("kim@example.org",))


if __name__ == "__main__":
    unittest.main()
