import hashlib
import json
import os
import unittest
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import quest_answers
from endpoints import quest
from endpoints.quest import (
    ParticipantRemoval,
    QuestAnswer,
    QuestDefinitions,
    QuestLogin,
    answer,
    calendar,
    login,
    logout,
    me,
    quest_detail,
    remove_participant,
    retry_after_seconds,
    upsert_definitions,
    wrong_answers,
)
from fastapi import HTTPException
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from quest_answers import answer_hash, matches, normalize
from quest_fakes import FakeConnection, FakePool

SECRET = "test-secret-for-quest"
NOW = datetime(2026, 12, 24, 14, 0, tzinfo=UTC)
TOKEN = "session-token-value"


class NormalizeNumberTests(unittest.TestCase):
    def test_canonical_decimal_forms(self):
        cases = {
            "12,50": "12.5",
            "12.50": "12.5",
            " 007 ": "7",
            "-0": "0",
            "0,000": "0",
            "100": "100",
            "1'000": "1000",
            "1’000": "1000",
            "1 000": "1000",
            "+5": "5",
            "1e3": "1000",
            "-3,140": "-3.14",
            "\"42\"": "42",
            "„42“": "42",
            "０４２": "42",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(normalize(raw, "number"), expected)

    def test_unparseable_numbers_fall_back_to_text(self):
        self.assertEqual(normalize("  5   KG ", "number"), "5 kg")
        self.assertEqual(normalize("NaN", "number"), "nan")
        self.assertEqual(normalize("Infinity", "number"), "infinity")
        self.assertEqual(normalize("1e999999", "number"), "1e999999")
        self.assertEqual(normalize("1.234,5", "number"), "1.234,5")


class NormalizeTextTests(unittest.TestCase):
    def test_case_whitespace_and_quotes(self):
        cases = {
            "  Bürstadt ": "bürstadt",
            "HACK  the\t\nRied": "hack the ried",
            "\"Rhein\"": "rhein",
            "'Rhein'": "rhein",
            "„ Lampertheim “": "lampertheim",
            "«Ried»": "ried",
            "ﬁsch": "fisch",
            "ＡＢＣ": "abc",
            "it's": "it's",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(normalize(raw, "text"), expected)

    def test_text_kind_keeps_commas(self):
        self.assertEqual(normalize("12,50", "text"), "12,50")

    def test_unknown_kind_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize("x", "date")


class AnswerHashTests(unittest.TestCase):
    def test_hmac_matches_any_accepted_answer(self):
        hashes = [answer_hash(SECRET, "rhein"), answer_hash(SECRET, "der rhein")]
        self.assertTrue(matches(SECRET, "der rhein", hashes))
        self.assertTrue(matches(SECRET, "rhein", hashes))
        self.assertFalse(matches(SECRET, "main", hashes))
        self.assertFalse(matches("other-secret", "rhein", hashes))

    def test_every_stored_hash_is_compared_in_constant_time(self):
        hashes = [answer_hash(SECRET, str(n)) for n in range(3)]
        with patch("quest_answers.hmac.compare_digest", return_value=False) as compare:
            matches(SECRET, "0", hashes)
        self.assertEqual(compare.call_count, 3)

    def test_hash_is_hex_sha256_hmac(self):
        digest = answer_hash(SECRET, "42")
        self.assertRegex(digest, "^[0-9a-f]{64}$")

    def test_missing_secret_is_none(self):
        with patch.dict(os.environ, {"QUEST_ANSWER_SECRET": "  "}):
            self.assertIsNone(quest_answers.answer_secret())


class BrakeRuleTests(unittest.TestCase):
    def test_no_wait_for_fewer_than_three_wrong_answers(self):
        self.assertIsNone(retry_after_seconds([NOW, NOW - timedelta(seconds=5)], NOW))

    def test_three_wrong_in_ten_minutes_wait_sixty_seconds(self):
        wrong = [NOW - timedelta(seconds=s) for s in (10, 100, 400)]
        self.assertEqual(retry_after_seconds(wrong, NOW), 50)

    def test_wait_is_over_after_sixty_seconds(self):
        wrong = [NOW - timedelta(seconds=s) for s in (61, 100, 400)]
        self.assertIsNone(retry_after_seconds(wrong, NOW))

    def test_six_wrong_in_thirty_minutes_wait_five_minutes(self):
        wrong = [NOW - timedelta(minutes=m) for m in (1, 12, 14, 16, 20, 25)]
        self.assertEqual(retry_after_seconds(wrong, NOW), 240)

    def test_old_attempts_do_not_count(self):
        wrong = [NOW - timedelta(minutes=m) for m in (11, 12, 31, 32, 33, 34)]
        self.assertIsNone(retry_after_seconds(wrong, NOW))


def quest_row(number=1, unlock_at=NOW - timedelta(hours=1), kind="number", answers=("42",)):
    return {
        "number": number,
        "title": "Der Pegel",
        "unlock_at": unlock_at,
        "body_md": "Wie hoch ist der Pegel?",
        "hint_md": "Schau auf die Karte.",
        "answer_label": "Zahl, ohne Einheit",
        "answer_kind": kind,
        "answer_hashes": [answer_hash(SECRET, a) for a in answers],
        "success_md": "Super gemacht!",
    }


def scripted(quest=None, solved=False, wrong_times=(), participant=True, extra=None):
    def handler(query, params):
        if "UPDATE quest_sessions" in query:
            return [{"id": 7, "email": "person@example.org"}] if participant else []
        if "FROM quest_definitions WHERE number" in query:
            return [quest] if quest else []
        if "SELECT 1 FROM quest_solves" in query:
            return [{"?column?": 1}] if solved else []
        if "SELECT attempted_at FROM quest_attempts" in query:
            return [{"attempted_at": t} for t in wrong_times]
        if "INSERT INTO quest_participants" in query:
            return [{"id": 7}]
        if extra:
            return extra(query, params)
        return []
    return FakeConnection(handler)


@patch.object(quest, "utc_now", lambda: NOW)
class QuestEndpointTests(unittest.IsolatedAsyncioTestCase):
    async def test_login_requires_age_confirmation(self):
        conn = scripted()
        with self.assertRaises(HTTPException) as error:
            await login(QuestLogin(email="person@example.org", age_confirmed=False), FakePool(conn))
        self.assertEqual(error.exception.status_code, 400)
        self.assertEqual(conn.calls, [])

    async def test_login_rejects_invalid_email(self):
        with self.assertRaises(ValidationError):
            QuestLogin(email="kein-at-zeichen", age_confirmed=True)

    async def test_login_creates_participant_newsletter_entry_and_hashed_session(self):
        conn = scripted()
        result = await login(QuestLogin(email="  Person@Example.org ", age_confirmed=True), FakePool(conn))
        self.assertEqual(result["email"], "person@example.org")
        token = result["token"]
        self.assertGreaterEqual(len(token), 43)

        participant_query, params = conn.queries("INSERT INTO quest_participants")[0]
        self.assertIn("age_confirmed", participant_query)
        self.assertIn("VALUES (%s, true)", participant_query)
        self.assertEqual(params, ("person@example.org",))

        newsletter_query, params = conn.queries("INSERT INTO newsletter_subscribers")[0]
        self.assertIn("ON CONFLICT (email, category) DO NOTHING", newsletter_query)
        self.assertIn("'newsletter'", newsletter_query)
        self.assertEqual(params, ("person@example.org", "quest-2026-12-v1"))

        _, params = conn.queries("INSERT INTO quest_sessions")[0]
        self.assertEqual(params, (hashlib.sha256(token.encode()).hexdigest(), 7))
        self.assertFalse(any(token in json.dumps(p, default=str) for _, p in conn.calls))

    async def test_logout_deletes_hashed_session(self):
        conn = scripted()
        self.assertEqual(await logout(TOKEN, FakePool(conn)), {"success": True})
        _, params = conn.queries("DELETE FROM quest_sessions")[0]
        self.assertEqual(params, (hashlib.sha256(TOKEN.encode()).hexdigest(),))

    async def test_me_requires_valid_session(self):
        for token in (None, TOKEN):
            with self.subTest(token=token), self.assertRaises(HTTPException) as error:
                await me(token, FakePool(scripted(participant=False)))
            self.assertEqual(error.exception.status_code, 401)

    async def test_me_lists_solves_and_refreshes_session(self):
        solved_at = NOW - timedelta(minutes=3)

        def extra(query, params):
            if "SELECT quest_number, solved_at FROM quest_solves" in query:
                return [{"quest_number": 2, "solved_at": solved_at}]
            return []

        conn = scripted(extra=extra)
        result = await me(TOKEN, FakePool(conn))
        self.assertEqual(result, {"email": "person@example.org",
                                  "solved": [{"number": 2, "solved_at": solved_at}]})
        session_query, params = conn.calls[0]
        self.assertIn("last_used_at = now()", session_query)
        self.assertIn("last_seen_at = now()", session_query)
        self.assertEqual(params[0], hashlib.sha256(TOKEN.encode()).hexdigest())

    async def test_calendar_hides_titles_of_locked_quests(self):
        def extra(query, params):
            if "FROM quest_definitions ORDER BY number" in query:
                return [
                    {"number": 1, "title": "Offen", "unlock_at": NOW},
                    {"number": 2, "title": "Geheim", "unlock_at": NOW + timedelta(days=2)},
                ]
            return []

        result = await calendar(None, FakePool(scripted(extra=extra)))
        self.assertEqual(result["server_time"], NOW)
        self.assertEqual(result["quests"][0]["title"], "Offen")
        self.assertTrue(result["quests"][0]["unlocked"])
        self.assertIsNone(result["quests"][1]["title"])
        self.assertFalse(result["quests"][1]["unlocked"])
        self.assertNotIn("Geheim", json.dumps(result, default=str))

    async def test_unknown_quest_is_404(self):
        for number in (5, 0, 100, 10**12):
            with self.subTest(number=number), self.assertRaises(HTTPException) as error:
                await quest_detail(number, None, FakePool(scripted()))
            self.assertEqual(error.exception.status_code, 404)

    async def test_locked_quest_is_403_without_content(self):
        row = quest_row(unlock_at=NOW + timedelta(seconds=1))
        response = await quest_detail(1, TOKEN, FakePool(scripted(quest=row)))
        self.assertIsInstance(response, JSONResponse)
        self.assertEqual(response.status_code, 403)
        body = json.loads(response.body)
        self.assertEqual(set(body), {"detail", "unlock_at"})
        self.assertEqual(datetime.fromisoformat(body["unlock_at"]), row["unlock_at"])
        self.assertNotIn("Pegel", response.body.decode())

    async def test_quest_unlocks_exactly_at_unlock_time(self):
        row = quest_row(unlock_at=NOW)
        result = await quest_detail(1, None, FakePool(scripted(quest=row)))
        self.assertEqual(result["body_md"], row["body_md"])
        self.assertFalse(result["solved"])
        self.assertIsNone(result["success_md"])
        self.assertNotIn("answer_hashes", result)

    async def test_solved_quest_shows_success_text(self):
        result = await quest_detail(1, TOKEN, FakePool(scripted(quest=quest_row(), solved=True)))
        self.assertTrue(result["solved"])
        self.assertEqual(result["success_md"], "Super gemacht!")


@patch.object(quest, "utc_now", lambda: NOW)
@patch.dict(os.environ, {"QUEST_ANSWER_SECRET": SECRET})
class AnswerTests(unittest.IsolatedAsyncioTestCase):
    async def test_answer_requires_session(self):
        with self.assertRaises(HTTPException) as error:
            await answer(1, QuestAnswer(answer="42"), None, FakePool(scripted(quest=quest_row())))
        self.assertEqual(error.exception.status_code, 401)

    async def test_answer_without_secret_is_503(self):
        with patch.dict(os.environ, {"QUEST_ANSWER_SECRET": ""}), \
                self.assertRaises(HTTPException) as error:
            await answer(1, QuestAnswer(answer="42"), TOKEN, FakePool(scripted(quest=quest_row())))
        self.assertEqual(error.exception.status_code, 503)

    async def test_answer_to_locked_quest_is_403(self):
        row = quest_row(unlock_at=NOW + timedelta(minutes=1))
        conn = scripted(quest=row)
        response = await answer(1, QuestAnswer(answer="42"), TOKEN, FakePool(conn))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(conn.queries("INSERT INTO quest_attempts"), [])

    async def test_correct_answer_records_solve_without_plain_answer(self):
        conn = scripted(quest=quest_row())
        result = await answer(1, QuestAnswer(answer=" 42,0 "), TOKEN, FakePool(conn))
        self.assertEqual(result, {"correct": True, "already_solved": False,
                                  "success_md": "Super gemacht!", "retry_after": None})
        _, params = conn.queries("INSERT INTO quest_attempts")[0]
        self.assertEqual(params, (7, 1, NOW, True, None))
        solve_query, params = conn.queries("INSERT INTO quest_solves")[0]
        self.assertIn("count(*)", solve_query)
        self.assertEqual(params[:3], (7, 1, NOW))

    async def test_wrong_answer_stores_normalized_text_only(self):
        conn = scripted(quest=quest_row(kind="text", answers=("rhein",)))
        result = await answer(1, QuestAnswer(answer="  Der   MAIN "), TOKEN, FakePool(conn))
        self.assertEqual(result, {"correct": False, "already_solved": False,
                                  "success_md": None, "retry_after": None})
        _, params = conn.queries("INSERT INTO quest_attempts")[0]
        self.assertEqual(params, (7, 1, NOW, False, "der main"))
        self.assertEqual(conn.queries("INSERT INTO quest_solves"), [])

    async def test_third_wrong_answer_returns_wait_time(self):
        wrong = [NOW - timedelta(seconds=30), NOW - timedelta(seconds=90)]
        conn = scripted(quest=quest_row(), wrong_times=wrong)
        result = await answer(1, QuestAnswer(answer="41"), TOKEN, FakePool(conn))
        self.assertFalse(result["correct"])
        self.assertEqual(result["retry_after"], 60)

    async def test_answer_during_wait_is_429_and_not_recorded(self):
        wrong = [NOW - timedelta(seconds=s) for s in (20, 40, 60)]
        conn = scripted(quest=quest_row(), wrong_times=wrong)
        response = await answer(1, QuestAnswer(answer="42"), TOKEN, FakePool(conn))
        self.assertEqual(response.status_code, 429)
        self.assertEqual(json.loads(response.body)["retry_after"], 40)
        self.assertEqual(response.headers["retry-after"], "40")
        self.assertEqual(conn.queries("INSERT INTO quest_attempts"), [])

    async def test_six_wrong_answers_in_thirty_minutes_wait_five_minutes(self):
        wrong = [NOW - timedelta(minutes=m) for m in (2, 15, 16, 17, 18, 19)]
        conn = scripted(quest=quest_row(), wrong_times=wrong)
        response = await answer(1, QuestAnswer(answer="42"), TOKEN, FakePool(conn))
        self.assertEqual(response.status_code, 429)
        self.assertEqual(json.loads(response.body)["retry_after"], 180)

    async def test_already_solved_checks_but_does_not_count(self):
        conn = scripted(quest=quest_row(), solved=True,
                        wrong_times=[NOW - timedelta(seconds=s) for s in (1, 2, 3)])
        for given, correct in (("42", True), ("1", False)):
            result = await answer(1, QuestAnswer(answer=given), TOKEN, FakePool(conn))
            self.assertEqual(result["correct"], correct)
            self.assertTrue(result["already_solved"])
            self.assertIsNone(result["retry_after"])
        self.assertEqual(conn.queries("INSERT INTO quest_attempts"), [])
        self.assertEqual(conn.queries("INSERT INTO quest_solves"), [])

    async def test_answers_longer_than_200_characters_are_rejected(self):
        with self.assertRaises(ValidationError):
            QuestAnswer(answer="x" * 201)


def definition(**overrides):
    item = {
        "number": 1,
        "title": "Der Pegel",
        "unlock_at": "2026-12-24T14:00:00+01:00",
        "body_md": "Text",
        "answer_label": "Zahl",
        "answer_kind": "number",
        "answers": ["12,50", "12.5"],
    }
    item.update(overrides)
    return item


@patch.dict(os.environ, {"QUEST_ANSWER_SECRET": SECRET})
class AdminTests(unittest.IsolatedAsyncioTestCase):
    async def test_upsert_hashes_answers_and_never_stores_plain_text(self):
        conn = FakeConnection()
        payload = QuestDefinitions(quests=[definition(answers=["12,50", "12.5", "Zwölf Komma Fünf"]),
                                           definition(number=2, answer_kind="text", answers=["Rhein"])])
        self.assertEqual(await upsert_definitions(payload, "admin", FakePool(conn)), {"updated": 2})
        statements = conn.queries("INSERT INTO quest_definitions")
        self.assertEqual(len(statements), 2)
        self.assertIn("ON CONFLICT (number) DO UPDATE", statements[0][0])
        first, second = statements[0][1], statements[1][1]
        self.assertEqual(first[7], [answer_hash(SECRET, "12.5"),
                                    answer_hash(SECRET, "zwölf komma fünf")])
        self.assertEqual(second[7], [answer_hash(SECRET, "rhein")])
        dumped = json.dumps([p for _, p in conn.calls], default=str).lower()
        for plain in ("12,50", "zwölf", "rhein"):
            self.assertNotIn(plain, dumped)

    async def test_upsert_without_secret_is_503(self):
        with patch.dict(os.environ, {"QUEST_ANSWER_SECRET": ""}), \
                self.assertRaises(HTTPException) as error:
            await upsert_definitions(QuestDefinitions(quests=[definition()]), "admin",
                                     FakePool(FakeConnection()))
        self.assertEqual(error.exception.status_code, 503)

    async def test_upsert_rejects_duplicate_numbers_and_empty_answers(self):
        for quests in ([definition(), definition()], [definition(answers=["  \"\" "])]):
            conn = FakeConnection()
            with self.subTest(quests=quests), self.assertRaises(HTTPException) as error:
                await upsert_definitions(QuestDefinitions(quests=quests), "admin", FakePool(conn))
            self.assertEqual(error.exception.status_code, 400)
            self.assertEqual(conn.calls, [])

    async def test_definitions_require_timezone_and_known_kind(self):
        for override in ({"unlock_at": "2026-12-24T14:00:00"}, {"answer_kind": "date"},
                         {"answers": []}, {"number": 100}):
            with self.subTest(override=override), self.assertRaises(ValidationError):
                QuestDefinitions(quests=[definition(**override)])

    async def test_wrong_answers_are_grouped_for_one_quest(self):
        conn = FakeConnection(lambda q, p: [{"answer_normalized": "41", "count": 3}])
        result = await wrong_answers("admin", 4, FakePool(conn))
        self.assertEqual(result, [{"answer_normalized": "41", "count": 3}])
        query, params = conn.calls[0]
        self.assertIn("LIMIT 50", query)
        self.assertIn("NOT correct", query)
        self.assertEqual(params, (4,))

    async def test_remove_participant_by_normalized_email(self):
        conn = FakeConnection()
        await remove_participant(ParticipantRemoval(email=" Person@Example.org"), "admin",
                                 FakePool(conn))
        query, params = conn.calls[0]
        self.assertIn("DELETE FROM quest_participants", query)
        self.assertEqual(params, ("person@example.org",))

    async def test_participants_combine_solves(self):
        solved = datetime(2026, 12, 25, tzinfo=UTC)

        def handler(query, params):
            if "FROM quest_participants" in query:
                return [{"id": 1, "email": "a@example.org", "created_at": NOW, "last_seen_at": NOW},
                        {"id": 2, "email": "b@example.org", "created_at": NOW, "last_seen_at": NOW}]
            return [{"participant_id": 1, "number": 1, "solved_at": solved, "attempts": 2}]

        result = await quest.participants("admin", FakePool(FakeConnection(handler)))
        self.assertEqual(result[0]["solved_count"], 1)
        self.assertEqual(result[0]["last_solved_at"], solved)
        self.assertEqual(result[0]["solves"], [{"number": 1, "solved_at": solved, "attempts": 2}])
        self.assertEqual(result[1]["solved_count"], 0)
        self.assertIsNone(result[1]["last_solved_at"])


class RoutingTests(unittest.TestCase):
    def test_static_routes_are_registered_before_quest_number(self):
        paths = [route.path for route in quest.router.routes]
        detail = paths.index("/quest/{number}")
        for static in ("/quest/login", "/quest/logout", "/quest/me", "/quest/calendar"):
            self.assertLess(paths.index(static), detail)


if __name__ == "__main__":
    unittest.main()
