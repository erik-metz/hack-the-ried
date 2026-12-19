import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import ts from "typescript";

function load(file, mocks = {}, globals = {}) {
  const source = fs.readFileSync(new URL(`../${file}`, import.meta.url), "utf8");
  const code = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } }).outputText;
  const context = { exports: {}, URL, Response, AbortSignal, process: { env: {} }, require(name) {
    if (!(name in mocks)) throw new Error(`Unexpected import: ${name}`);
    return mocks[name];
  }, ...globals };
  vm.runInNewContext(code, context);
  return context.exports;
}

const schedule = load("lib/questSchedule.ts");
const input = load("lib/questInput.ts");
const at = iso => Date.parse(iso);
const MINUTE = 60_000;

test("quest n unlocks at 24.12.2026 14:00 CET plus 2(n-1) days", () => {
  assert.equal(new Date(schedule.questUnlockMs(1)).toISOString(), "2026-12-24T13:00:00.000Z");
  assert.equal(new Date(schedule.questUnlockMs(2)).toISOString(), "2026-12-26T13:00:00.000Z");
  assert.equal(new Date(schedule.questUnlockMs(5)).toISOString(), "2027-01-01T13:00:00.000Z");
  assert.equal(schedule.questUnlockMs(29), at("2027-02-18T14:00:00+01:00"));
  assert.throws(() => schedule.questUnlockMs(0));
  assert.throws(() => schedule.questUnlockMs(30));
});

test("open quest count switches exactly at 14:00", () => {
  assert.equal(schedule.openQuestCount(at("2026-12-18T12:00:00+01:00")), 0);
  assert.equal(schedule.openQuestCount(schedule.questUnlockMs(1) - 1), 0);
  assert.equal(schedule.openQuestCount(schedule.questUnlockMs(1)), 1);
  assert.equal(schedule.openQuestCount(at("2026-12-26T13:59:59+01:00")), 1);
  assert.equal(schedule.openQuestCount(at("2026-12-26T14:00:00+01:00")), 2);
  assert.equal(schedule.openQuestCount(schedule.questUnlockMs(29) - 1), 28);
  assert.equal(schedule.openQuestCount(schedule.questUnlockMs(29)), 29);
  assert.equal(schedule.openQuestCount(at("2027-06-01T12:00:00+02:00")), 29);
  assert.equal(schedule.isQuestUnlocked(3, schedule.questUnlockMs(3)), true);
  assert.equal(schedule.isQuestUnlocked(3, schedule.questUnlockMs(3) - 1), false);
});

test("next unlock and countdown", () => {
  const before = schedule.nextQuestUnlock(at("2026-12-24T13:00:00+01:00"));
  assert.deepEqual({ ...before }, { number: 1, at: schedule.questUnlockMs(1) });
  assert.equal(schedule.nextQuestUnlock(schedule.questUnlockMs(1)).number, 2);
  assert.equal(schedule.nextQuestUnlock(schedule.questUnlockMs(28) + MINUTE).number, 29);
  assert.equal(schedule.nextQuestUnlock(schedule.questUnlockMs(29)), null);
  assert.equal(schedule.formatCountdown(2 * 86400_000 + 3 * 3600_000 + 4 * MINUTE + 5000), "2 Tage, 03:04:05");
  assert.equal(schedule.formatCountdown(86400_000 + 10_000), "1 Tag, 00:00:10");
  assert.equal(schedule.formatCountdown(3599_000), "00:59:59");
  assert.equal(schedule.formatCountdown(-5), "00:00:00");
  assert.equal(schedule.formatCountdown(1), "00:00:01");
  assert.equal(schedule.formatWait(45), "45 Sekunden");
  assert.equal(schedule.formatWait(300), "5:00 Minuten");
});

test("banner state before and after the start", () => {
  assert.equal(schedule.questBannerState(schedule.questUnlockMs(1) - 1).phase, "upcoming");
  assert.deepEqual({ ...schedule.questBannerState(schedule.questUnlockMs(1)) }, { phase: "running", openCount: 1, total: 29 });
  assert.equal(schedule.questBannerState(schedule.questUnlockMs(29)).openCount, 29);
});

test("quest and hackathon links stay hidden until 24.12. 14:00", () => {
  assert.equal(schedule.isQuestLaunched(at("2026-12-24T12:59:59.999Z")), false);
  assert.equal(schedule.isQuestLaunched(at("2026-12-24T13:00:00Z")), true);
  assert.equal(schedule.isQuestLaunched(at("2027-02-18T13:00:00Z")), true);
});

test("unlock dates are formatted in German for Berlin", () => {
  assert.equal(schedule.formatUnlockShort(schedule.questUnlockMs(1)), "Do., 24.12.");
  assert.equal(schedule.formatUnlockShort(schedule.questUnlockMs(29)), "Do., 18.02.");
  assert.equal(schedule.formatUnlockLong(schedule.questUnlockMs(29)), "Donnerstag, 18. Februar 2027");
});

test("quest numbers from URLs are strict", () => {
  assert.equal(schedule.parseQuestNumber("1"), 1);
  assert.equal(schedule.parseQuestNumber("29"), 29);
  for (const value of ["0", "30", "01", "-1", "1.5", "1a", "", null, undefined, 3]) assert.equal(schedule.parseQuestNumber(value), null);
});

test("quest login and answer validation", () => {
  assert.deepEqual({ ...input.validateQuestLogin({ email: " Max@Example.DE ", age_confirmed: true }).data }, { email: "max@example.de", age_confirmed: true });
  assert.equal(input.validateQuestLogin({ email: "max@example.de", age_confirmed: "true" }).ok, false);
  assert.equal(input.validateQuestLogin({ email: "no-at-sign", age_confirmed: true }).ok, false);
  assert.equal(input.validateQuestLogin(null).ok, false);
  assert.equal(input.validateQuestAnswer({ answer: "  42 " }).data.answer, "42");
  assert.equal(input.validateQuestAnswer({ answer: "   " }).ok, false);
  assert.equal(input.validateQuestAnswer({ answer: "x".repeat(201) }).ok, false);
  assert.equal(input.validateQuestAnswer({ answer: 42 }).ok, false);
  assert.equal(input.isSessionToken("a".repeat(43)), true);
  assert.equal(input.isSessionToken("abc;def"), false);
});

test("hackathon registration validation", () => {
  const base = { name: " Erika ", email: "erika@example.de", age: 17, days: "both", parent_consent: true, consent: true };
  const ok = input.validateHackathonRegistration(base);
  assert.equal(ok.ok, true);
  assert.equal(ok.data.name, "Erika");
  assert.equal(ok.data.school, null);
  assert.equal(input.validateHackathonRegistration({ ...base, parent_consent: false }).ok, false, "minors need parental consent");
  assert.equal(input.validateHackathonRegistration({ ...base, age: 18, parent_consent: false }).ok, true);
  assert.equal(input.validateHackathonRegistration({ ...base, age: "16" }).data.age, 16);
  for (const age of [7, 100, 16.5, "abc", null]) assert.equal(input.validateHackathonRegistration({ ...base, age }).ok, false);
  assert.equal(input.validateHackathonRegistration({ ...base, days: "20" }).ok, false);
  assert.equal(input.validateHackathonRegistration({ ...base, consent: false }).ok, false);
  assert.equal(input.validateHackathonRegistration({ ...base, name: "" }).ok, false);
  assert.equal(input.validateHackathonRegistration({ ...base, school: "x".repeat(151) }).ok, false);
  assert.equal(input.validateHackathonRegistration({ ...base, diet: "x".repeat(301) }).ok, false);
});

test("CSV export neutralises spreadsheet formulas", () => {
  assert.equal(input.csvCell("=SUM(A1)"), `"'=SUM(A1)"`);
  assert.equal(input.csvCell("@cmd"), `"'@cmd"`);
  assert.equal(input.csvCell('Sag "Hallo"'), `"Sag ""Hallo"""`);
  assert.equal(input.csvCell(null), `""`);
  assert.equal(input.csvDocument(["A", "B"], [[1, "-2"]]), `﻿"A";"B"\r\n"1";"'-2"`);
});

function routeHarness(backend) {
  const calls = [];
  class FakeResponse {
    constructor(body, init = {}) { this.body = body; this.status = init.status ?? 200; this.headers = new Headers(init.headers); this.cookieOps = []; }
    get cookies() { return { set: value => this.cookieOps.push(value) }; }
    static json(body, init) { return new FakeResponse(body, init); }
  }
  const server = { NextResponse: FakeResponse };
  const env = { env: { BACKEND_API_URL: "https://backend.test" } };
  const fetch = async (url, init) => {
    calls.push({ url: String(url), init });
    const { status = 200, body = {}, headers = {} } = backend(String(url), init);
    return new Response(JSON.stringify(body), { status, headers });
  };
  const questBackend = load("lib/questBackend.ts", { "@/env": env, "@/lib/questInput": input, "next/server": server }, { fetch, Headers });
  const mocks = { "@/env": env, "@/lib/questBackend": questBackend, "@/lib/questInput": input, "@/lib/questSchedule": schedule, "next/server": server };
  return { calls, load: file => load(file, mocks, { fetch, Headers }) };
}

const token = "t".repeat(43);
const request = (cookie, body) => ({
  cookies: { get: name => (name === "htr_quest" && cookie ? { value: cookie } : undefined), has: name => name === "htr_quest" && !!cookie },
  json: async () => body,
});
const params = nr => ({ params: Promise.resolve({ nr }) });

test("answer route forwards the session header and passes 429 retry_after through", async () => {
  const harness = routeHarness(() => ({ status: 429, body: { detail: { retry_after: 57 } } }));
  const { POST } = harness.load("app/api/quest/[nr]/answer/route.ts");
  const response = await POST(request(token, { answer: "42" }), params("3"));
  assert.equal(response.status, 429);
  assert.equal(response.body.retry_after, 57);
  assert.equal(response.headers.get("Retry-After"), "57");
  assert.match(response.headers.get("Cache-Control"), /no-store/);
  assert.equal(harness.calls[0].url, "https://backend.test/api/v1/quest/3/answer");
  assert.equal(harness.calls[0].init.headers["X-Quest-Session"], token);
  assert.equal(harness.calls[0].init.cache, "no-store");
});

test("answer route rejects bad input without calling the backend and clears the cookie on 401", async () => {
  const harness = routeHarness(() => ({ status: 401, body: { detail: "invalid session" } }));
  const { POST } = harness.load("app/api/quest/[nr]/answer/route.ts");
  assert.equal((await POST(request(null, { answer: "42" }), params("3"))).status, 401);
  assert.equal((await POST(request(token, { answer: "42" }), params("30"))).status, 404);
  assert.equal((await POST(request(token, { answer: "" }), params("3"))).status, 400);
  assert.equal(harness.calls.length, 0);
  const response = await POST(request(token, { answer: "42" }), params("3"));
  assert.equal(response.status, 401);
  assert.equal(response.cookieOps[0].name, "htr_quest");
  assert.equal(response.cookieOps[0].maxAge, 0);
});

test("quest route passes 403 with unlock_at", async () => {
  const harness = routeHarness(() => ({ status: 403, body: { detail: "locked", unlock_at: "2027-01-01T13:00:00Z" } }));
  const { GET } = harness.load("app/api/quest/[nr]/route.ts");
  const response = await GET(request(null), params("5"));
  assert.equal(response.status, 403);
  assert.equal(response.body.unlock_at, "2027-01-01T13:00:00Z");
  assert.equal(harness.calls[0].init.headers["X-Quest-Session"], undefined);
});

test("quest route reports an unreachable backend as 503", async () => {
  const harness = routeHarness(() => { throw new Error("offline"); });
  const { GET } = harness.load("app/api/quest/[nr]/route.ts");
  const response = await GET(request(null), params("1"));
  assert.equal(response.status, 503);
});

test("login sets an httpOnly htr_quest cookie with the backend token", async () => {
  const harness = routeHarness(() => ({ status: 201, body: { token, email: "max@example.de" } }));
  const { POST } = harness.load("app/api/quest/login/route.ts");
  assert.equal((await POST({ json: async () => ({ email: "max@example.de" }) })).status, 400);
  assert.equal(harness.calls.length, 0);
  const response = await POST({ json: async () => ({ email: "Max@Example.de", age_confirmed: true }) });
  assert.equal(response.status, 201);
  assert.deepEqual({ ...response.body }, { email: "max@example.de", preview: false, referral_code: null, referred_count: 0 });
  assert.equal(JSON.parse(harness.calls[0].init.body).email, "max@example.de");
  const cookie = response.cookieOps[0];
  assert.equal(cookie.name, "htr_quest");
  assert.equal(cookie.value, token);
  assert.equal(cookie.httpOnly, true);
  assert.equal(cookie.sameSite, "lax");
  assert.equal(cookie.maxAge, 180 * 24 * 60 * 60);
});

test("login and me pass the preview flag through and default it to false", async () => {
  let preview = true;
  const harness = routeHarness(url => url.endsWith("/quest/login")
    ? { status: 201, body: { token, email: "vorschau-xyz@hack-the-ried.de", preview } }
    : { body: { email: "vorschau-xyz@hack-the-ried.de", solved: [], preview } });
  const { POST } = harness.load("app/api/quest/login/route.ts");
  const { GET } = harness.load("app/api/quest/me/route.ts");
  const login = await POST({ json: async () => ({ email: "vorschau-xyz@hack-the-ried.de", age_confirmed: true }) });
  assert.equal(login.status, 201);
  assert.equal(login.body.email, "vorschau-xyz@hack-the-ried.de");
  assert.equal(login.body.preview, true);
  assert.equal((await GET(request(token))).body.preview, true);
  preview = undefined;
  assert.equal((await POST({ json: async () => ({ email: "max@example.de", age_confirmed: true }) })).body.preview, false);
  assert.equal((await GET(request(token))).body.preview, false);
  preview = "yes";
  assert.equal((await GET(request(token))).body.preview, false, "only a real boolean true enables the preview");
});

test("login and hackathon registration show a friendly wait message on backend 429", async () => {
  const harness = routeHarness(url => url.endsWith("/quest/login")
    ? { status: 429, body: { detail: "Too many logins", retry_after: 1200 } }
    : { status: 429, body: { detail: "Too many registrations" }, headers: { "Retry-After": "45" } });
  const { POST: login } = harness.load("app/api/quest/login/route.ts");
  const loginReply = await login({ json: async () => ({ email: "max@example.de", age_confirmed: true }) });
  assert.equal(loginReply.status, 429);
  assert.equal(loginReply.body.retry_after, 1200);
  assert.equal(loginReply.headers.get("Retry-After"), "1200");
  assert.match(loginReply.body.error, /etwa 20 Minuten/);
  assert.equal(loginReply.cookieOps.length, 0, "no session cookie without a token");
  const { POST: register } = harness.load("app/api/hackathon-registration/route.ts");
  const registration = { name: "Erika", email: "erika@example.de", age: 17, days: "both", parent_consent: true, consent: true };
  const registerReply = await register({ json: async () => registration });
  assert.equal(registerReply.status, 429);
  assert.match(registerReply.body.error, /45 Sekunden/);
  assert.equal(harness.calls[1].url, "https://backend.test/api/v1/hackathon/registrations");
});

test("calendar passes backend unlock state and titles of a preview session through", async () => {
  const quests = [{ number: 29, unlock_at: "2027-02-18T13:00:00Z", unlocked: true, title: "Finale", solved: false }];
  const harness = routeHarness(() => ({ body: { server_time: "2026-12-18T12:00:00Z", quests } }));
  const { GET } = harness.load("app/api/quest/calendar/route.ts");
  const response = await GET(request(token));
  assert.equal(response.status, 200);
  assert.equal(response.body.quests[0].unlocked, true);
  assert.equal(response.body.quests[0].title, "Finale");
  assert.equal(harness.calls[0].init.headers["X-Quest-Session"], token);
});

test("quest and answer routes leave locks to the backend, even before the scheduled unlock", async () => {
  // Quest 29 opens on the hackathon day; a preview session still gets it from the backend.
  const harness = routeHarness(url => url.endsWith("/answer")
    ? { body: { correct: true, already_solved: false, success_md: "Super!", retry_after: null } }
    : { body: { number: 29, title: "Finale", unlock_at: "2027-02-18T13:00:00Z", body_md: "Text", hint_md: null, answer_label: "Zahl", solved: false } });
  const { GET } = harness.load("app/api/quest/[nr]/route.ts");
  const { POST } = harness.load("app/api/quest/[nr]/answer/route.ts");
  const quest = await GET(request(token), params("29"));
  assert.equal(quest.status, 200);
  assert.equal(quest.body.title, "Finale");
  assert.equal(quest.body.body_md, "Text");
  const answer = await POST(request(token, { answer: "42" }), params("29"));
  assert.equal(answer.status, 200);
  assert.equal(answer.body.correct, true);
  assert.equal(answer.body.success_md, "Super!");
  assert.deepEqual(harness.calls.map(call => call.url), [
    "https://backend.test/api/v1/quest/29",
    "https://backend.test/api/v1/quest/29/answer",
  ]);
  assert.ok(harness.calls.every(call => call.init.headers["X-Quest-Session"] === token));
});

test("referral codes from ?von= links are strict", () => {
  assert.equal(input.normalizeReferralCode("abc123"), "abc123");
  assert.equal(input.normalizeReferralCode(" AbC9 "), "abc9");
  assert.equal(input.normalizeReferralCode("a".repeat(12)), "a".repeat(12));
  for (const value of ["a".repeat(13), "", "ab-12", "ab 12", "äbc", "<x>", null, undefined, 42]) {
    assert.equal(input.normalizeReferralCode(value), null, String(value));
  }
  const login = { email: "max@example.de", age_confirmed: true };
  assert.equal(input.validateQuestLogin({ ...login, ref: "Kx7p2m" }).data.ref, "kx7p2m");
  const invalid = input.validateQuestLogin({ ...login, ref: "../etc" });
  assert.equal(invalid.ok, true, "an invalid code never blocks the login");
  assert.equal("ref" in invalid.data, false);
});

test("login forwards ref to the backend and passes referral fields through login and me", async () => {
  const harness = routeHarness(url => url.endsWith("/quest/login")
    ? { status: 201, body: { token, email: "max@example.de", referral_code: "kx7p2m", referred_count: 3 } }
    : { body: { email: "max@example.de", solved: [], referral_code: "kx7p2m", referred_count: 3 } });
  const { POST } = harness.load("app/api/quest/login/route.ts");
  const { GET } = harness.load("app/api/quest/me/route.ts");
  const login = await POST({ json: async () => ({ email: "max@example.de", age_confirmed: true, ref: "AbC123" }) });
  assert.equal(login.status, 201);
  assert.equal(JSON.parse(harness.calls[0].init.body).ref, "abc123");
  assert.equal(login.body.referral_code, "kx7p2m");
  assert.equal(login.body.referred_count, 3);
  const me = await GET(request(token));
  assert.equal(me.body.referral_code, "kx7p2m");
  assert.equal(me.body.referred_count, 3);

  await POST({ json: async () => ({ email: "max@example.de", age_confirmed: true, ref: "bad code!" }) });
  assert.equal("ref" in JSON.parse(harness.calls[2].init.body), false, "invalid codes are not forwarded");
  // Without a body field, the htr_ref cookie set by the ?von= capture is used.
  await POST({ headers: new Headers({ cookie: "other=1; htr_ref=zz99" }), json: async () => ({ email: "max@example.de", age_confirmed: true }) });
  assert.equal(JSON.parse(harness.calls[3].init.body).ref, "zz99");
});

test("referral fields default safely when the backend omits or garbles them", async () => {
  const harness = routeHarness(() => ({ body: { email: "max@example.de", solved: [], referral_code: "<script>", referred_count: -2 } }));
  const { GET } = harness.load("app/api/quest/me/route.ts");
  const me = await GET(request(token));
  assert.equal(me.body.referral_code, null);
  assert.equal(me.body.referred_count, 0);
});

test("unsubscribe route only accepts POST with a well-formed token and forwards it", async () => {
  const harness = routeHarness(() => ({ body: { success: true } }));
  const route = harness.load("app/api/quest/mail/unsubscribe/route.ts");
  assert.equal(route.GET, undefined, "no GET handler: link scanners must not unsubscribe");
  for (const token of ["x", "abc;def".repeat(4), null, 42]) {
    assert.equal((await route.POST({ json: async () => ({ token }) })).status, 400);
  }
  assert.equal(harness.calls.length, 0);
  const mailToken = "M".repeat(43);
  const reply = await route.POST({ json: async () => ({ token: mailToken }) });
  assert.equal(reply.status, 200);
  assert.equal(reply.body.success, true);
  assert.match(reply.headers.get("Cache-Control"), /no-store/);
  assert.equal(harness.calls[0].url, "https://backend.test/api/v1/quest/mail/unsubscribe");
  assert.equal(harness.calls[0].init.method, "POST");
  assert.deepEqual(JSON.parse(harness.calls[0].init.body), { token: mailToken });
  assert.equal(harness.calls[0].init.headers["X-Quest-Session"], undefined);
});

test("unsubscribe route reports backend failures as 503", async () => {
  const harness = routeHarness(() => ({ status: 500, body: {} }));
  const { POST } = harness.load("app/api/quest/mail/unsubscribe/route.ts");
  assert.equal((await POST({ json: async () => ({ token: "M".repeat(43) }) })).status, 503);
  const offline = routeHarness(() => { throw new Error("offline"); });
  assert.equal((await offline.load("app/api/quest/mail/unsubscribe/route.ts").POST({ json: async () => ({ token: "M".repeat(43) }) })).status, 503);
});

test("hackathon team field is optional and validated", () => {
  const base = { name: "Erika", email: "erika@example.de", age: 19, days: "18", consent: true };
  const none = input.validateHackathonRegistration(base).data;
  assert.equal(none.team_status, null);
  assert.equal(none.team_name, null);
  assert.equal(input.validateHackathonRegistration({ ...base, team_status: "" }).data.team_status, null);
  const team = input.validateHackathonRegistration({ ...base, team_status: "has_team", team_name: "  Ried-Hacker " }).data;
  assert.equal(team.team_status, "has_team");
  assert.equal(team.team_name, "Ried-Hacker");
  assert.equal(input.validateHackathonRegistration({ ...base, team_status: "has_team" }).data.team_name, null, "team name stays optional");
  const looking = input.validateHackathonRegistration({ ...base, team_status: "looking", team_name: "ignoriert" }).data;
  assert.equal(looking.team_status, "looking");
  assert.equal(looking.team_name, null, "team name only counts with has_team");
  assert.equal(input.validateHackathonRegistration({ ...base, team_status: "solo" }).data.team_status, "solo");
  for (const team_status of ["team", "HAS_TEAM", 1, true]) assert.equal(input.validateHackathonRegistration({ ...base, team_status }).ok, false);
  assert.equal(input.validateHackathonRegistration({ ...base, team_status: "has_team", team_name: "x".repeat(101) }).ok, false);
  assert.equal(input.validateHackathonRegistration({ ...base, team_status: "has_team", team_name: 5 }).ok, false);
});

test("hackathon registration forwards team fields; admin CSV contains them", async () => {
  const harness = routeHarness(() => ({ status: 201, body: { success: true } }));
  const { POST } = harness.load("app/api/hackathon-registration/route.ts");
  const reply = await POST({ json: async () => ({ name: "Erika", email: "erika@example.de", age: 19, days: "both", consent: true, team_status: "has_team", team_name: "Ried-Hacker" }) });
  assert.equal(reply.status, 201);
  const sent = JSON.parse(harness.calls[0].init.body);
  assert.equal(sent.team_status, "has_team");
  assert.equal(sent.team_name, "Ried-Hacker");

  const admin = adminHarness(() => ({ body: [{ email: "erika@example.de", name: "Erika", age: 19, school: null, diet: null, days: "both", parent_consent: false, team_status: "looking", team_name: null, created_at: "2027-01-02T10:00:00Z", updated_at: null }] }));
  const { GET } = admin.load("app/api/admin/hackathon/route.ts");
  admin.auth.ok = true;
  const csv = await GET(adminRequest("format=csv"));
  const text = csv.body;
  assert.match(text, /"Team";"Teamname"/);
  assert.match(text, /"Sucht ein Team";""/);
});

function adminHarness(backend) {
  const calls = [];
  const auth = { ok: false };
  class FakeResponse {
    constructor(body, init = {}) { this.body = body; this.status = init.status ?? 200; this.headers = new Headers(init.headers); }
    static json(body, init) { return new FakeResponse(body, init); }
  }
  const env = { env: { BACKEND_API_URL: "https://backend.test", BACKEND_ADMIN_API_KEY: "admin-secret" } };
  const fetch = async (url, init) => {
    calls.push({ url: String(url), init });
    const { status = 200, body = {} } = backend(String(url), init);
    return new Response(JSON.stringify(body), { status });
  };
  const adminQuest = load("lib/adminQuest.ts", { "@/env": env }, { fetch });
  const mocks = {
    "@/lib/adminAuth": { isAuthenticated: async () => auth.ok },
    "@/lib/adminQuest": adminQuest,
    "@/lib/questInput": input,
    "@/lib/questSchedule": schedule,
    "next/server": { NextResponse: FakeResponse },
  };
  return { calls, auth, load: file => load(file, mocks, { fetch, Headers, URLSearchParams }) };
}

const adminRequest = (query = "", body) => ({ nextUrl: new URL(`https://app.test/api?${query}`), json: async () => body });

test("admin mail routes require the admin session and never reach the backend without it", async () => {
  const admin = adminHarness(() => ({ body: {} }));
  const overview = admin.load("app/api/admin/quest/mail/overview/route.ts");
  const mode = admin.load("app/api/admin/quest/mail/mode/route.ts");
  const preview = admin.load("app/api/admin/quest/mail/preview/route.ts");
  const testMail = admin.load("app/api/admin/quest/mail/test/route.ts");
  const referrals = admin.load("app/api/admin/quest/referrals/route.ts");
  const replies = [
    await overview.GET(),
    await mode.PUT(adminRequest("", { mode: "live" })),
    await preview.GET(adminRequest("key=w1-share&segment=share")),
    await testMail.POST(adminRequest("", { key: "w1-share", segment: "share", to: "a@example.de" })),
    await referrals.GET(),
  ];
  for (const reply of replies) {
    assert.equal(reply.status, 401);
    assert.match(reply.headers.get("Cache-Control"), /no-store/);
  }
  assert.equal(admin.calls.length, 0);
});

test("admin mail routes validate input and forward with the server-side admin key", async () => {
  const overviewBody = { mode: "dry-run", api_key_configured: true, webhook_configured: false, campaigns: [], triggered: [], recent: [] };
  const admin = adminHarness(url => {
    if (url.includes("/mail/overview")) return { body: overviewBody };
    if (url.includes("/mail/preview")) return { body: { subject: "Hallo", html: "<p>Hi</p>", text: "Hi" } };
    if (url.includes("/mail/test")) return { body: { resend_id: "re_1" } };
    if (url.includes("/referrals")) return { body: [{ email: "a@x.de", referral_code: "aa", referred_count: 1 }, { email: "b@x.de", referral_code: "bb", referred_count: 4 }] };
    return { body: { success: true } };
  });
  admin.auth.ok = true;
  const overview = await admin.load("app/api/admin/quest/mail/overview/route.ts").GET();
  assert.equal(overview.status, 200);
  assert.equal(overview.body.mode, "dry-run");
  assert.equal(admin.calls[0].url, "https://backend.test/api/v1/admin/quest/mail/overview");
  assert.equal(admin.calls[0].init.headers.Authorization, "Bearer admin-secret");

  const { PUT } = admin.load("app/api/admin/quest/mail/mode/route.ts");
  for (const value of ["LIVE", "dry_run", "", null]) assert.equal((await PUT(adminRequest("", { mode: value }))).status, 400);
  assert.equal(admin.calls.length, 1);
  assert.equal((await PUT(adminRequest("", { mode: "live" }))).status, 200);
  assert.equal(admin.calls[1].init.method, "PUT");
  assert.deepEqual(JSON.parse(admin.calls[1].init.body), { mode: "live" });

  const preview = admin.load("app/api/admin/quest/mail/preview/route.ts");
  for (const query of ["", "key=../x", "key=w1-share&segment=a%20b", `key=${"a".repeat(70)}`]) assert.equal((await preview.GET(adminRequest(query))).status, 400, query);
  assert.equal(admin.calls.length, 2);
  const shown = await preview.GET(adminRequest("key=w1-share&segment=share"));
  assert.equal(shown.status, 200);
  assert.deepEqual({ ...shown.body }, { subject: "Hallo", html: "<p>Hi</p>", text: "Hi" });
  assert.equal(admin.calls[2].url, "https://backend.test/api/v1/admin/quest/mail/preview?key=w1-share&segment=share");

  const testMail = admin.load("app/api/admin/quest/mail/test/route.ts");
  assert.equal((await testMail.POST(adminRequest("", { key: "w1-share", to: "kein-at" }))).status, 400);
  assert.equal((await testMail.POST(adminRequest("", { key: "W1 share", to: "a@example.de" }))).status, 400);
  assert.equal(admin.calls.length, 3);
  const sent = await testMail.POST(adminRequest("", { key: "w1-share", segment: "share", to: " A@Example.de " }));
  assert.equal(sent.status, 200);
  assert.deepEqual(JSON.parse(admin.calls[3].init.body), { key: "w1-share", segment: "share", to: "a@example.de" });

  const referrals = await admin.load("app/api/admin/quest/referrals/route.ts").GET();
  assert.deepEqual(Array.from(referrals.body.items, item => item.referred_count), [4, 1]);
});

test("admin test mail passes backend rejections through as readable errors", async () => {
  const admin = adminHarness(() => ({ status: 503, body: { detail: "RESEND_API_KEY fehlt" } }));
  admin.auth.ok = true;
  const reply = await admin.load("app/api/admin/quest/mail/test/route.ts").POST(adminRequest("", { key: "welcome", to: "a@example.de" }));
  assert.equal(reply.status, 503);
  assert.match(reply.body.error, /RESEND_API_KEY fehlt/);
  const overview = await admin.load("app/api/admin/quest/mail/overview/route.ts").GET();
  assert.equal(overview.status, 503);
});
