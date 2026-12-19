"""Quest mail planning, sending, Resend client and templates (no network, no DB)."""

import copy
import re
import unittest
from datetime import timedelta
from unittest.mock import patch
from urllib.parse import unquote

import quest_mail_templates as templates
import quest_mailer as qm
from quest_mailer import (
    BERLIN,
    CAMPAIGN_BY_KEY,
    LogEntry,
    Person,
    Quest,
    ResendClient,
    ResendError,
    Settings,
    Snapshot,
)

START = qm.berlin(2026, 12, 24, 14, 0)
QUESTS = [Quest(n, f"Titel {n}", START + timedelta(days=2 * (n - 1))) for n in range(1, 30)]
SETTINGS = Settings(api_key="re_secret_key_123")


def at(key, delta=timedelta(0)):
    return CAMPAIGN_BY_KEY[key].send_at + delta


def person(pid=1, **overrides):
    data = {"id": pid, "email": f"p{pid}@example.org", "created_at": START - timedelta(days=5),
            "last_seen_at": START, "mail_token": f"token{pid}", "referral_code": f"code{pid}"}
    data.update(overrides)
    return Person(**data)


def snapshot(now, people, log=None):
    return Snapshot(now=now, quests=QUESTS, people=people, log=log or {})


def planned(snap):
    return [(item.person.id, item.mail_key, item.segment, item.action) for item in qm.plan(snap)]


class MemoryStore:
    """In-memory stand-in for PgMailStore with the same claim semantics."""

    def __init__(self, base: Snapshot, mode="live"):
        self.base = base
        self.mode = mode
        self.log: dict[int, dict[str, dict]] = {}
        self.dry_runs: set[tuple[int, str]] = set()
        self.rows: dict[int, tuple[int, str]] = {}
        self.locked = False

    async def get_mode(self):
        return self.mode

    async def try_lock(self):
        if self.locked:
            return False
        self.locked = True
        return True

    async def unlock(self):
        self.locked = False

    async def load_snapshot(self, now):
        snap = copy.deepcopy(self.base)
        snap.now = now
        snap.log = {pid: {key: LogEntry(row["status"], row["segment"], row["at"], row["attempts"])
                          for key, row in keys.items()} for pid, keys in self.log.items()}
        return snap

    async def claim(self, pid, key, segment):
        row = self.log.setdefault(pid, {}).get(key)
        if row is None:
            row = {"status": "sending", "segment": segment, "at": self.base.now,
                   "attempts": 1, "resend_id": None, "error": None}
        elif row["status"] == "failed" and row["attempts"] < qm.MAX_SEND_ATTEMPTS:
            row = {**row, "status": "sending", "attempts": row["attempts"] + 1}
        else:
            return None
        self.log[pid][key] = row
        row_id = len(self.rows) + 1
        self.rows[row_id] = (pid, key)
        return row_id, row["attempts"]

    def _row(self, row_id):
        pid, key = self.rows[row_id]
        return self.log[pid][key]

    async def mark_sent(self, row_id, resend_id):
        self._row(row_id).update(status="sent", resend_id=resend_id)

    async def mark_failed(self, row_id, error):
        self._row(row_id).update(status="failed", error=error)

    async def record_skip(self, pid, key, segment):
        self.log.setdefault(pid, {}).setdefault(
            key, {"status": "skipped_cap", "segment": segment, "at": self.base.now,
                  "attempts": 1, "resend_id": None, "error": None})

    async def record_dry_run(self, pid, key, segment):
        self.dry_runs.add((pid, key))

    def statuses(self):
        return {(pid, key): row["status"] for pid, keys in self.log.items()
                for key, row in keys.items()}


class FakeResend:
    def __init__(self, fail=False):
        self.fail = fail
        self.batches = []
        self.single = []

    async def send_batch(self, emails, idempotency_key):
        self.batches.append((emails, idempotency_key))
        if self.fail:
            raise ResendError("HTTP 500: kaputt")
        return [f"re_{len(self.batches)}_{i}" for i in range(len(emails))]

    async def send(self, email):
        self.single.append(email)
        return "re_test"


class SegmentTests(unittest.TestCase):
    def seg(self, key, someone, now=None):
        now = now or at(key)
        return qm.segment_for(key, someone, snapshot(now, [someone]))

    def test_w1_share_only_with_a_solve(self):
        self.assertEqual(self.seg("w1-share", person(solved={1})), "share")
        self.assertIsNone(self.seg("w1-share", person()))

    def test_w2_all_some_none(self):
        # 30.12. 14:05: quests 1-4 are open.
        self.assertEqual(self.seg("w2-firstweek", person(solved={1, 2, 3, 4})), "all")
        self.assertEqual(self.seg("w2-firstweek", person(solved={1, 3})), "some")
        self.assertEqual(self.seg("w2-firstweek", person()), "none")

    def test_progress_campaigns(self):
        for key in ("w3-website", "w4-halftime", "w5-backstage"):
            open_count = len(snapshot(at(key), []).unlocked())
            with self.subTest(key=key):
                self.assertEqual(self.seg(key, person(solved=set(range(1, open_count)))),
                                 "ontrack")
                self.assertEqual(self.seg(key, person(solved={1})), "behind")
                self.assertEqual(self.seg(key, person()), "none")

    def test_registered_campaigns(self):
        for key in ("w6-hackathon", "w8-endspurt", "w9-finale"):
            with self.subTest(key=key):
                self.assertEqual(self.seg(key, person(registered=True)), "registered")
                self.assertEqual(self.seg(key, person()), "not_registered")

    def test_w7_team_segments(self):
        cases = {"has_team": "team_has", "looking": "team_looking", "solo": "team_solo",
                 None: "team_unknown"}
        for status, segment in cases.items():
            self.assertEqual(self.seg("w7-team", person(registered=True, team_status=status)),
                             segment)
        self.assertEqual(self.seg("w7-team", person(team_status="solo")), "not_registered")

    def test_w10_thanks(self):
        self.assertEqual(self.seg("w10-thanks", person(solved={3})), "active")
        self.assertEqual(self.seg("w10-thanks", person()), "none")

    def test_every_segment_has_a_template(self):
        for key in CAMPAIGN_BY_KEY:
            self.assertTrue(templates.segments_for(key), key)


class DueWindowTests(unittest.TestCase):
    def test_window_boundaries(self):
        campaign = CAMPAIGN_BY_KEY["w3-website"]
        send_at = campaign.send_at
        self.assertEqual(qm.campaign_window(campaign, send_at - timedelta(seconds=1)), "upcoming")
        self.assertEqual(qm.campaign_window(campaign, send_at), "due")
        self.assertEqual(qm.campaign_window(campaign, send_at + timedelta(hours=11, minutes=59)),
                         "due")
        self.assertEqual(qm.campaign_window(campaign, send_at + timedelta(hours=12)), "past")

    def test_expired_campaign_is_not_sent_later(self):
        someone = person(solved={1})
        self.assertEqual(planned(snapshot(at("w1-share", timedelta(hours=13)), [someone])), [])
        self.assertEqual(planned(snapshot(at("w1-share", timedelta(hours=1)), [someone])),
                         [(1, "w1-share", "share", "send")])

    def test_campaign_times_are_berlin(self):
        self.assertEqual(CAMPAIGN_BY_KEY["w10-thanks"].send_at.tzinfo, BERLIN)
        self.assertEqual(CAMPAIGN_BY_KEY["w1-share"].send_at.utcoffset(), timedelta(hours=1))


class CapAndExclusionTests(unittest.TestCase):
    def test_three_day_cap_skips_weekly_mail(self):
        now = at("w2-firstweek")
        recent = {1: {"w1-share": LogEntry("sent", "share", now - timedelta(days=2))}}
        self.assertEqual(planned(snapshot(now, [person(solved={1})], recent)),
                         [(1, "w2-firstweek", "some", "skip_cap")])
        old = {1: {"w1-share": LogEntry("sent", "share", now - timedelta(days=3, minutes=1))}}
        self.assertEqual(planned(snapshot(now, [person(solved={1})], old)),
                         [(1, "w2-firstweek", "some", "send")])

    def test_welcome_does_not_count_and_failed_does_not_count(self):
        now = at("w2-firstweek")
        log = {1: {"welcome": LogEntry("sent", "welcome", now - timedelta(hours=2)),
                   "help-q1": LogEntry("failed", "help", now - timedelta(days=1), 3)}}
        self.assertEqual(planned(snapshot(now, [person()], log)),
                         [(1, "w2-firstweek", "none", "send")])

    def test_skipped_weekly_mail_is_not_retried(self):
        now = at("w2-firstweek", timedelta(hours=1))
        log = {1: {"w2-firstweek": LogEntry("skipped_cap", "none", now)}}
        self.assertEqual(planned(snapshot(now, [person()], log)), [])

    def test_preview_unsubscribed_suppressed_and_late_signups_are_excluded(self):
        now = at("w2-firstweek")
        people = [person(1, is_preview=True), person(2, unsubscribed=True),
                  person(3, suppressed=True), person(4, created_at=now + timedelta(minutes=1)),
                  person(5)]
        self.assertEqual(planned(snapshot(now + timedelta(minutes=5), people)),
                         [(5, "w2-firstweek", "none", "send")])

    def test_excluded_people_get_no_triggered_mails(self):
        now = qm.berlin(2027, 1, 20, 15, 0)
        idle = {"last_seen_at": now - timedelta(days=20)}
        people = [person(1, is_preview=True, **idle), person(2, unsubscribed=True, **idle),
                  person(3, suppressed=True, **idle), person(4, **idle)]
        self.assertEqual(planned(snapshot(now, people)), [(4, "comeback-1", "comeback", "send")])


class TriggeredTests(unittest.TestCase):
    NOW = qm.berlin(2027, 1, 2, 18, 0)  # no campaign due, quests 1-5 open

    def test_help_after_five_wrong_answers_and_a_quiet_day(self):
        wrong = {3: (5, self.NOW - timedelta(hours=25))}
        someone = person(attempts=wrong, last_seen_at=self.NOW, solved={1, 2})
        self.assertEqual(planned(snapshot(self.NOW, [someone])), [(1, "help-q3", "help", "send")])

    def test_no_help_too_early_too_few_solved_or_already_sent(self):
        cases = [
            person(attempts={3: (4, self.NOW - timedelta(days=2))}, last_seen_at=self.NOW),
            person(attempts={3: (6, self.NOW - timedelta(hours=23))}, last_seen_at=self.NOW),
            person(attempts={3: (6, self.NOW - timedelta(days=2))}, solved={3},
                   last_seen_at=self.NOW),
        ]
        for someone in cases:
            self.assertEqual(planned(snapshot(self.NOW, [someone])), [])
        log = {1: {"help-q3": LogEntry("sent", "help", self.NOW - timedelta(days=6))}}
        someone = person(attempts={3: (9, self.NOW - timedelta(days=2))}, last_seen_at=self.NOW)
        self.assertEqual(planned(snapshot(self.NOW, [someone], log)), [])

    def test_only_one_help_mail_per_run(self):
        attempts = {2: (5, self.NOW - timedelta(days=2)), 3: (5, self.NOW - timedelta(days=2))}
        someone = person(attempts=attempts, last_seen_at=self.NOW)
        self.assertEqual(planned(snapshot(self.NOW, [someone])), [(1, "help-q2", "help", "send")])

    def test_weekly_mail_wins_and_capped_help_is_not_recorded(self):
        now = at("w3-website")
        someone = person(attempts={3: (5, now - timedelta(days=2))}, last_seen_at=now,
                         solved={1})
        self.assertEqual(planned(snapshot(now, [someone])),
                         [(1, "w3-website", "behind", "send")])

    def test_comeback_one_and_two(self):
        now = qm.berlin(2027, 1, 20, 15, 0)
        idle = person(last_seen_at=now - timedelta(days=10, minutes=1))
        self.assertEqual(planned(snapshot(now, [idle])), [(1, "comeback-1", "comeback", "send")])
        first = {1: {"comeback-1": LogEntry("sent", "comeback", now - timedelta(days=15))}}
        self.assertEqual(planned(snapshot(now, [idle], first)),
                         [(1, "comeback-2", "comeback", "send")])
        recent = {1: {"comeback-1": LogEntry("sent", "comeback", now - timedelta(days=13))}}
        self.assertEqual(planned(snapshot(now, [idle], recent)), [])
        done = {1: {"comeback-1": LogEntry("sent", "comeback", now - timedelta(days=40)),
                    "comeback-2": LogEntry("sent", "comeback", now - timedelta(days=20))}}
        self.assertEqual(planned(snapshot(now, [idle], done)), [])

    def test_no_comeback_when_active_or_few_open_quests(self):
        now = qm.berlin(2027, 1, 20, 15, 0)
        active = person(last_seen_at=now - timedelta(days=9))
        recent_attempt = person(last_seen_at=now - timedelta(days=30),
                                attempts={4: (1, now - timedelta(days=2))})
        almost_done = person(last_seen_at=now - timedelta(days=30), solved=set(range(1, 13)))
        for someone in (active, recent_attempt, almost_done):
            self.assertEqual(planned(snapshot(now, [someone])), [])

    def test_welcome_window(self):
        now = qm.berlin(2026, 12, 25, 10, 0)
        people = [person(1, created_at=now - timedelta(minutes=31)),
                  person(2, created_at=now - timedelta(minutes=29)),
                  person(3, created_at=now - timedelta(days=3, minutes=1))]
        # Person 3 signed up before the mail start and is welcomed on the first day.
        self.assertEqual(planned(snapshot(now, people)),
                         [(1, "welcome", "welcome", "send"), (3, "welcome", "welcome", "send")])
        later = now + timedelta(days=1)
        people = [person(1, created_at=later - timedelta(minutes=31)),
                  person(3, created_at=later - timedelta(days=3, minutes=1))]
        self.assertEqual(planned(snapshot(later, people)), [(1, "welcome", "welcome", "send")])

    def test_early_sign_ups_get_a_welcome_after_the_start(self):
        now = qm.WELCOME_START + timedelta(hours=1)
        early = person(1, created_at=qm.WELCOME_START - timedelta(days=10))
        self.assertEqual(planned(snapshot(now, [early])), [(1, "welcome", "welcome", "send")])
        later = qm.WELCOME_START + timedelta(days=1, hours=1)
        self.assertEqual(planned(snapshot(later, [early])), [])

    def test_no_welcome_before_start_or_twice(self):
        before = qm.WELCOME_START - timedelta(minutes=1)
        self.assertEqual(planned(snapshot(before, [person(created_at=before - timedelta(hours=1))])),
                         [])
        now = qm.WELCOME_START + timedelta(hours=1)
        log = {1: {"welcome": LogEntry("sent", "welcome", now - timedelta(minutes=5))}}
        self.assertEqual(planned(snapshot(now, [person(created_at=now - timedelta(hours=2))],
                                          log)), [])

    def test_welcome_comes_on_top_of_a_weekly_mail(self):
        now = at("w2-firstweek")
        newbie = person(created_at=now - timedelta(hours=1) - timedelta(days=0))
        newbie.created_at = CAMPAIGN_BY_KEY["w2-firstweek"].send_at - timedelta(hours=1)
        self.assertEqual(sorted(planned(snapshot(now + timedelta(minutes=1), [newbie]))),
                         [(1, "w2-firstweek", "none", "send"), (1, "welcome", "welcome", "send")])


class RunTests(unittest.IsolatedAsyncioTestCase):
    def store(self, mode="live", people=None, now=None):
        now = now or at("w1-share", timedelta(minutes=10))
        people = people or [person(1, solved={1}), person(2, solved={1, 2}), person(3)]
        return MemoryStore(snapshot(now, people), mode), now

    async def test_run_twice_sends_once(self):
        store, now = self.store()
        client = FakeResend()
        first = await qm.run(store, SETTINGS, client=client, now=lambda: now)
        second = await qm.run(store, SETTINGS, client=client,
                              now=lambda: now + timedelta(hours=1))
        self.assertEqual((first["sent"], second["sent"]), (2, 0))
        self.assertEqual(len(client.batches), 1)
        self.assertEqual(store.statuses(), {(1, "w1-share"): "sent", (2, "w1-share"): "sent"})
        self.assertEqual(store.log[1]["w1-share"]["resend_id"], "re_1_0")
        emails, key = client.batches[0]
        self.assertTrue(key.startswith("quest-w1-share-"))
        self.assertEqual([e["to"] for e in emails], [["p1@example.org"], ["p2@example.org"]])
        self.assertFalse(store.locked)

    async def test_dry_run_records_separately_and_blocks_nothing(self):
        store, now = self.store(mode="dry-run")
        client = FakeResend()
        report = await qm.run(store, SETTINGS, client=client, now=lambda: now)
        self.assertEqual((report["effective"], report["dry_run"], report["sent"]),
                         ("dry-run", 2, 0))
        self.assertEqual(store.dry_runs, {(1, "w1-share"), (2, "w1-share")})
        self.assertEqual(store.log, {})
        self.assertEqual(client.batches, [])
        store.mode = "live"
        report = await qm.run(store, SETTINGS, client=client, now=lambda: now)
        self.assertEqual(report["sent"], 2)

    async def test_live_without_api_key_behaves_like_dry_run(self):
        store, now = self.store()
        with self.assertLogs("quest_mailer", "WARNING"):
            report = await qm.run(store, Settings(), client=FakeResend(), now=lambda: now)
        self.assertEqual((report["effective"], report["dry_run"]), ("dry-run", 2))
        self.assertEqual(store.log, {})

    async def test_off_does_nothing(self):
        store, now = self.store(mode="off")
        report = await qm.run(store, SETTINGS, client=FakeResend(), now=lambda: now)
        self.assertEqual(report["effective"], "off")
        self.assertEqual((store.log, store.dry_runs), ({}, set()))

    async def test_parallel_run_is_refused(self):
        store, now = self.store()
        store.locked = True
        client = FakeResend()
        report = await qm.run(store, SETTINGS, client=client, now=lambda: now)
        self.assertTrue(report["locked"])
        self.assertEqual(client.batches, [])

    async def test_cap_skip_is_recorded_in_live_mode(self):
        now = at("w2-firstweek", timedelta(minutes=5))
        store, _ = self.store(people=[person(1, solved={1})], now=now)
        store.log = {1: {"w1-share": {"status": "sent", "segment": "share",
                                      "at": now - timedelta(days=2), "attempts": 1}}}
        report = await qm.run(store, SETTINGS, client=FakeResend(), now=lambda: now)
        self.assertEqual(report["skipped_cap"], 1)
        self.assertEqual(store.statuses()[(1, "w2-firstweek")], "skipped_cap")

    async def test_failed_batch_is_retried_up_to_three_times(self):
        store, now = self.store(people=[person(1, solved={1})])
        failing = FakeResend(fail=True)
        with self.assertLogs("quest_mailer", "ERROR"):
            for _ in range(4):
                await qm.run(store, SETTINGS, client=failing, now=lambda: now)
        self.assertEqual(len(failing.batches), 3)
        row = store.log[1]["w1-share"]
        self.assertEqual((row["status"], row["attempts"]), ("failed", 3))
        self.assertNotIn(SETTINGS.api_key, row["error"])

    async def test_batches_hold_at_most_one_hundred_mails(self):
        people = [person(n, solved={1}) for n in range(1, 251)]
        store, now = self.store(people=people)
        client = FakeResend()
        report = await qm.run(store, SETTINGS, client=client, now=lambda: now)
        self.assertEqual([len(emails) for emails, _ in client.batches], [100, 100, 50])
        self.assertEqual(len({key for _, key in client.batches}), 3)
        self.assertEqual(report["sent"], 250)

    async def test_mail_payload_has_unsubscribe_headers_and_both_bodies(self):
        store, now = self.store(people=[person(1, solved={1})])
        client = FakeResend()
        await qm.run(store, SETTINGS, client=client, now=lambda: now)
        email = client.batches[0][0][0]
        self.assertEqual(email["from"], qm.DEFAULT_FROM)
        self.assertEqual(
            email["headers"]["List-Unsubscribe"],
            "<https://hack-the-ried.duckdns.org/api/v1/quest/mail/unsubscribe/token1>, "
            "<mailto:info@kamue.me?subject=Abmelden>")
        self.assertEqual(email["headers"]["List-Unsubscribe-Post"], "List-Unsubscribe=One-Click")
        self.assertIn("https://www.hack-the-ried.de/quest/abmelden?token=token1", email["text"])
        self.assertIn("<html", email["html"])

    async def test_preview_lists_recipients_without_sending(self):
        store, now = self.store(now=at("w1-share", -timedelta(days=1)))
        rows = await qm.preview(store, SETTINGS, "w1-share", now=lambda: now)
        self.assertEqual([(r["email"], r["segment"], r["action"]) for r in rows],
                         [("p1@example.org", "share", "send"), ("p2@example.org", "share", "send")])
        one = await qm.preview(store, SETTINGS, "w1-share", email="P2@example.org",
                               now=lambda: now)
        self.assertEqual(one[0]["mail"]["subject"], "Gefällt's dir? Sag's weiter!")
        self.assertEqual(store.log, {})
        with self.assertRaises(KeyError):
            await qm.preview(store, SETTINGS, "w99", now=lambda: now)

    async def test_send_test_prefixes_subject_and_needs_key(self):
        client = FakeResend()
        result = await qm.send_test(SETTINGS, "w7-team", "me@example.org", "team_has",
                                    client=client)
        self.assertEqual(result["resend_id"], "re_test")
        self.assertTrue(client.single[0]["subject"].startswith("[TEST] "))
        with self.assertRaises(ResendError):
            await qm.send_test(Settings(), "w7-team", "me@example.org")
        with self.assertRaises(KeyError):
            await qm.send_test(SETTINGS, "w7-team", "me@example.org", "nope", client=client)


class ResendClientTests(unittest.IsolatedAsyncioTestCase):
    def client(self, responses):
        sleeps = []

        async def sleep(seconds):
            sleeps.append(seconds)

        client = ResendClient("re_secret_key_123", sleep=sleep)
        calls = []

        def fake_request(path, payload, key):
            calls.append((path, key))
            item = responses.pop(0)
            if isinstance(item, Exception):
                raise item
            return item

        client._request = fake_request
        return client, calls, sleeps

    async def test_retries_429_and_5xx_with_backoff(self):
        client, calls, sleeps = self.client([
            (429, '{"message":"slow down"}', {"Retry-After": "7"}),
            (503, "unavailable", {}),
            (200, '{"data":[{"id":"a"},{"id":"b"}]}', {}),
        ])
        ids = await client.send_batch([{}, {}], "key-1")
        self.assertEqual(ids, ["a", "b"])
        self.assertEqual(sleeps, [7, 2])
        self.assertEqual(calls, [("/emails/batch", "key-1")] * 3)

    async def test_network_errors_are_retried(self):
        client, _, sleeps = self.client([OSError("reset"), (200, '{"id":"x"}', {})])
        self.assertEqual(await client.send({}), "x")
        self.assertEqual(sleeps, [1])

    async def test_client_errors_are_not_retried_and_hide_the_key(self):
        client, calls, _ = self.client([(422, '{"message":"bad re_secret_key_123"}', {})])
        with self.assertLogs("quest_mailer", "WARNING"), self.assertRaises(ResendError) as error:
            await client.send({})
        self.assertEqual(len(calls), 1)
        self.assertNotIn("re_secret_key_123", str(error.exception))
        self.assertIn("HTTP 422", str(error.exception))

    async def test_gives_up_after_four_attempts(self):
        client, calls, sleeps = self.client([(500, "x", {})] * 4)
        with self.assertLogs("quest_mailer", "WARNING"), self.assertRaises(ResendError):
            await client.send({})
        self.assertEqual((len(calls), sleeps), (4, [1, 2, 4]))

    def test_request_sends_auth_and_idempotency_headers(self):
        client = ResendClient("re_k")
        captured = {}

        class Response:
            status = 200

            def read(self):
                return b'{"id":"1"}'

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        def urlopen(request, timeout):
            captured["request"] = request
            return Response()

        with patch("quest_mailer.urllib.request.urlopen", urlopen):
            status, _, _ = client._request("/emails", {"a": 1}, "idem")
        request = captured["request"]
        self.assertEqual((status, request.full_url), (200, "https://api.resend.com/emails"))
        self.assertEqual(request.get_header("Authorization"), "Bearer re_k")
        self.assertEqual(request.get_header("Idempotency-key"), "idem")


class TemplateTests(unittest.TestCase):
    def render_all(self):
        for family, segment in templates.TEMPLATES:
            key = {"help": "help-q4", "comeback": "comeback-1"}.get(family, family)
            yield family, segment, qm.sample_mail(key, segment, SETTINGS)[1]

    def test_every_template_renders_completely(self):
        count = 0
        for family, segment, mail in self.render_all():
            count += 1
            with self.subTest(family=family, segment=segment):
                self.assertTrue(mail["subject"])
                for part in (mail["subject"], mail["text"]):
                    self.assertNotRegex(part, r"\{[a-z_]+\}|None|\{\}|\[\]")
                self.assertIn("Lora & Erik vom HackTheRied-Team", mail["text"])
                self.assertIn("Lora &amp; Erik vom HackTheRied-Team", mail["html"])
                self.assertIn("weil du bei der HackTheRied Quest mitmachst", mail["text"])
                self.assertIn("https://www.hack-the-ried.de/quest/abmelden?token=", mail["text"])
                self.assertIn("https://www.hack-the-ried.de/impressum", mail["html"])
                self.assertIn("info@kamue.me", mail["text"])
                self.assertNotIn("<script", mail["html"])
                images = re.findall(r'<img src="([^"]+)"', mail["html"])
                self.assertEqual(images, [templates.LOGO_URL])
                words = len(mail["text"].split("\n-- \n")[0].split())
                self.assertTrue(80 <= words <= 200, (family, segment, words))
        self.assertEqual(count, 29)

    def test_values_are_html_escaped(self):
        person_, snap = qm.sample_snapshot()
        person_.team_name = '<b onclick="x">Füchse & Co</b>'
        ctx = qm.build_context(person_, snap, SETTINGS, "w7-team")
        mail = templates.render("w7-team", "team_has", ctx)
        self.assertIn("&lt;b onclick=&quot;x&quot;&gt;Füchse &amp; Co&lt;/b&gt;", mail["html"])
        self.assertNotIn("<b onclick", mail["html"])
        self.assertIn('<b onclick="x">Füchse & Co</b>', mail["text"])

    def test_no_titles_of_locked_quests(self):
        _, snap = qm.sample_snapshot()
        locked = [q.title for q in snap.quests if q.unlock_at > snap.now]
        for _, _, mail in self.render_all():
            for title in locked:
                self.assertNotIn(title + " ", mail["text"] + " ")
                self.assertNotIn(f"„{title}“", mail["text"])

    def test_whatsapp_text_is_url_encoded(self):
        mail = qm.sample_mail("w1-share", "share", SETTINGS)[1]
        url = re.search(r'href="(https://wa\.me/\?text=[^"]+)"', mail["html"]).group(1)
        encoded = url.removeprefix("https://wa.me/?text=")
        self.assertNotRegex(encoded, r"[ :/?&]")
        self.assertIn("https://www.hack-the-ried.de/quest?von=ab3cd7e", unquote(encoded))

    def test_context_values(self):
        now = qm.berlin(2027, 1, 13, 14, 5)  # quests 1-11 open
        someone = person(solved={1, 2, 4, 5}, referred_count=3)
        ctx = qm.build_context(someone, snapshot(now, [someone]), SETTINGS)
        self.assertEqual((ctx.solved_count, ctx.open_count), (4, 11))
        self.assertEqual(ctx.unsolved_open_numbers, [3, 6, 7, 8, 9, 10, 11])
        self.assertEqual(ctx.next_unsolved.url, "https://www.hack-the-ried.de/quest/3")
        self.assertEqual(ctx.next_release.number, 12)
        self.assertEqual((ctx.bausteine_open, ctx.bausteine_found), (5, 2))
        self.assertEqual((ctx.missing_bausteine, ctx.bausteine_locked), ([6, 8, 10], 6))
        self.assertEqual(ctx.referral_link, "https://www.hack-the-ried.de/quest?von=code1")
        self.assertEqual(ctx.final_release.number, 29)

    def test_berlin_dates_in_german(self):
        self.assertEqual(templates.berlin_date(QUESTS[1].unlock_at),
                         "Samstag, 26. Dezember, um 14 Uhr")

    def test_unknown_template(self):
        with self.assertRaises(KeyError):
            qm.sample_mail("w2-firstweek", "share", SETTINGS)
        with self.assertRaises(KeyError):
            qm.sample_mail("nope", None, SETTINGS)


if __name__ == "__main__":
    unittest.main()
