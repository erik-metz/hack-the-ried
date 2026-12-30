import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import ts from "typescript";

function load(file, mocks, globals = {}) {
  const source = fs.readFileSync(new URL(`../${file}`, import.meta.url), "utf8");
  const code = ts.transpileModule(source, { compilerOptions: {
    module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022,
  } }).outputText;
  const context = { exports: {}, URL, URLSearchParams, AbortSignal, BigInt,
    require(name) {
      if (!(name in mocks)) throw new Error(`Unexpected import: ${name}`);
      return mocks[name];
    }, ...globals };
  vm.runInNewContext(code, context);
  return context.exports;
}
const server = { NextResponse: { json: (body, init) => Response.json(body, init) } };
const qrScans = load("lib/qrScans.ts", {});
const request = query => ({ nextUrl: new URL(`https://app.test/api?${query}`) });

test("scan cache cannot bypass authentication; invalid filters never reach backend", async () => {
  let authenticated = false;
  const calls = [];
  const route = load("app/api/admin/qr-scans/route.ts", {
    "@/lib/adminAuth": { isAuthenticated: async () => authenticated },
    "@/lib/adminOverview": { getScanList: async (...args) => { calls.push(args); return { items: [], next_cursor: null }; } },
    "@/lib/qrScans": qrScans,
    "next/server": server,
  });
  assert.equal((await route.GET(request(""))).status, 401);
  authenticated = true;
  for (const query of ["kind=human", "before=0", "before=-1", "before=9223372036854775808", "before=1%27", "qr_id=11", "days=-1", "days=garbage"]) {
    assert.equal((await route.GET(request(query))).status, 400, query);
  }
  assert.equal(calls.length, 0);
  const response = await route.GET(request(""));
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("cache-control"), "private, no-store");
  assert.deepEqual(Array.from(calls[0]), ["", "", 0, ""]);
  await route.GET(request("before=9007199254740993&qr_id=10&days=365&kind=bot"));
  assert.deepEqual(Array.from(calls[1]), ["9007199254740993", "10", 365, "bot"]);
});

test("admin data caches results for 60 seconds and forwards cursor and filters exactly", async () => {
  const configurations = [];
  const calls = [];
  const overview = load("lib/adminOverview.ts", {
    "@/env": { env: { BACKEND_API_URL: "https://backend.test", BACKEND_ADMIN_API_KEY: "test-key" } },
    "@/lib/qrScans": qrScans,
    "next/cache": { unstable_cache: (callback, keys, options) => { configurations.push({ keys, options }); return callback; } },
  }, { fetch: async (url, options) => {
    calls.push({ url, options });
    return Response.json(url.pathname.endsWith("/subscribers") ? [] : { items: [], next_cursor: null });
  } });
  assert.equal(configurations.length, 2);
  for (const config of configurations) assert.equal(config.options.revalidate, 60);
  assert.notDeepEqual(configurations[0].keys, configurations[1].keys);
  assert.equal(configurations[0].options.tags[0], overview.SUBSCRIBERS_CACHE_TAG);
  assert.deepEqual((await overview.getSubscribers()).items, []);
  await overview.getScanPage("9007199254740993", "10", 0);
  assert.equal(calls[1].url.searchParams.get("before"), "9007199254740993");
  assert.equal(calls[1].url.searchParams.get("qr_id"), "10");
  assert.equal(calls[1].url.searchParams.get("days"), "0");
  assert.equal(calls[1].options.headers.Authorization, "Bearer test-key");
  await overview.getScanActivity(90);
  assert.equal(calls[2].url.pathname, "/api/v1/admin/qr/scans");
  assert.equal(calls[2].url.searchParams.get("days"), "90");
});

test("newsletter JSON and CSV stay protected; writes invalidate the shared cache", async () => {
  let authenticated = false;
  let reads = 0;
  const invalidations = [];
  const route = load("app/api/newsletter/route.ts", {
    "@/env": { env: { BACKEND_API_URL: "https://backend.test", BACKEND_ADMIN_API_KEY: "test-key" } },
    "@/lib/adminAuth": { isAuthenticated: async () => authenticated },
    "@/lib/adminOverview": { SUBSCRIBERS_CACHE_TAG: "subscribers-test", getSubscribers: async () => {
      reads++;
      return { items: [{ email: "=formula@example.org", category: "newsletter", consented_at: "2026-01-01T12:00:00Z" }], fetched_at: "2026-11-10T12:00:00Z" };
    } },
    "next/cache": { revalidateTag: (...args) => invalidations.push(args) },
    "next/server": { NextResponse: Response },
  }, { fetch: async () => Response.json({ success: true }) });
  for (const query of ["", "format=json"]) assert.equal((await route.GET(request(query))).status, 401);
  assert.equal(reads, 0);
  authenticated = true;
  const json = await route.GET(request("format=json"));
  assert.equal((await json.json()).items[0].email, "=formula@example.org");
  assert.equal(json.headers.get("cache-control"), "private, no-store");
  const csv = await route.GET(request(""));
  assert.match(await csv.text(), /"'=formula@example.org"/);
  await route.DELETE({ json: async () => ({ email: "user@example.org" }) });
  await route.POST({ json: async () => ({ email: "user@example.org", consent: true }) });
  assert.equal(invalidations.length, 2);
  for (const [tag, options] of invalidations) {
    assert.equal(tag, "subscribers-test");
    assert.equal(options.expire, 0);
  }
});


test("QR activity route authenticates and restricts aggregate intervals", async () => {
  let authenticated = false;
  const calls = [];
  const route = load("app/api/admin/qr-activity/route.ts", {
    "@/lib/adminAuth": { isAuthenticated: async () => authenticated },
    "@/lib/adminOverview": { getScanActivity: async days => { calls.push(days); return { items: [] }; } },
    "next/server": server,
  });
  assert.equal((await route.GET(request(""))).status, 401);
  assert.equal(calls.length, 0);
  authenticated = true;
  for (const days of ["0", "-1", "366", "garbage"]) assert.equal((await route.GET(request(`days=${days}`))).status, 400);
  const response = await route.GET(request("days=90"));
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("cache-control"), "private, no-store");
  assert.deepEqual(calls, [90]);
});

test("activity charts fill gaps, combine QR codes and separate workshop signups", () => {
  const { subscriberActivity, scanActivity } = load("lib/adminCharts.ts", {});
  const now = new Date("2026-01-03T12:00:00Z");
  const months = subscriberActivity([
    { consented_at: "2025-12-31T23:00:00Z", category: "newsletter" },
    { consented_at: "2026-01-01T00:00:00Z", category: "sensor-workshop" },
    { consented_at: "2024-01-01T00:00:00Z", category: "newsletter" },
    { consented_at: "invalid", category: "newsletter" },
  ], now);
  assert.equal(months.length, 12);
  assert.equal(months[10].date, "2025-12");
  assert.equal(months[10].primary, 1);
  assert.equal(months[11].secondary, 1);
  assert.equal(months.reduce((sum, month) => sum + month.primary + month.secondary, 0), 2);
  const rows = [
    { day: "2026-01-01", qr_id: "1", person: 4, unclear: 1, bot: 3 },
    { day: "2026-01-01", qr_id: "2", person: 7, unclear: 0, bot: 2 },
    { day: "2026-01-03", qr_id: "1", person: 2, unclear: 0, bot: 0 },
  ];
  const days = scanActivity(rows, 2, "", now);
  assert.equal(days.length, 3);
  assert.equal(days[0].primary, 11);
  assert.equal(days[0].secondary, 1);
  assert.equal(days[0].tertiary, 5);
  assert.equal(days[1].primary, 0);
  assert.equal(days[2].primary, 2);
  assert.equal(scanActivity(rows, 2, "2", now)[0].primary, 7);
});

const IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/27.2 Mobile/15E148 Safari/604.1";
const DESKTOP = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";
const scan = (id, qr_id, user_agent, time, referrer_host = null) => ({ id: String(id), qr_id, user_agent, referrer_host, scanned_at: `2026-12-19T${time}Z`, campaign: {} });

test("bots are recognised by name while real phone browsers are not", () => {
  const cases = [
    ["Mozilla/5.0 (compatible; MJ12bot/v1.4.8; http://mj12bot.com/)", "MJ12bot"],
    ["Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.4; +https://openai.com/gptbot)", "GPTBot"],
    ["Mozilla/5.0 (Macintosh) Version/17.4 Safari/605.1.15 (Applebot/0.1; +http://www.apple.com/go/applebot)", "Applebot"],
    ["DE-Domain-Archive/2.0", "DE-Domain-Archive"],
    ["WhatsApp/2.24", "WhatsApp"],
    [null, "Ohne Browserkennung"],
    [IPHONE, null], [DESKTOP, null],
    ["Mozilla/5.0 (iPhone) Version/27.0.1 Mobile/15E148 Safari/604.1 (Ecosia ios@12.7.0.3425)", null],
    ["Mozilla/5.0 (Linux; Android 10; CUBOT NOTE 20) Chrome/120.0 Mobile Safari/537.36", null],
  ];
  for (const [agent, name] of cases) assert.equal(qrScans.declaredBot(agent), name, agent);
});

test("disguised crawlers are found by bursts across codes; phone scans stay people", () => {
  const kinds = qrScans.classifyScans([
    scan(1, "1", DESKTOP, "02:19:01"), scan(2, "2", DESKTOP, "02:19:20"), scan(3, "3", `${DESKTOP} Edg/1`, "02:20:10"),
    scan(4, "1", DESKTOP, "09:00:00"), scan(5, "2", DESKTOP, "09:30:00"), scan(6, "3", DESKTOP, "10:00:00"),
    scan(7, "1", IPHONE, "12:00:00"), scan(8, "2", IPHONE, "12:00:30"), scan(9, "3", IPHONE, "12:00:50"),
    scan(10, "1", IPHONE, "13:00:00", "hack-the-ried.de"),
  ]).map(({ kind }) => kind);
  assert.deepEqual([...kinds], ["bot", "bot", "bot", "unclear", "unclear", "unclear", "person", "person", "person", "unclear"]);
});

test("aggregates cover every backend page and the filtered list keeps burst context", async () => {
  const pages = {
    "": { items: [scan(9, "1", IPHONE, "12:00:00"), scan(8, "3", DESKTOP, "02:19:30")], next_cursor: "8" },
    8: { items: [scan(7, "2", DESKTOP, "02:19:20"), scan(6, "1", DESKTOP, "02:19:10")], next_cursor: null },
  };
  const overview = load("lib/adminOverview.ts", {
    "@/env": { env: { BACKEND_API_URL: "https://backend.test", BACKEND_ADMIN_API_KEY: "test-key" } },
    "@/lib/qrScans": qrScans,
    "next/cache": { unstable_cache: callback => callback },
  }, { fetch: async url => Response.json(pages[url.searchParams.get("before") ?? ""]) });
  const activity = await overview.getScanActivity(30);
  assert.deepEqual({ ...qrScans.sumScans(activity.items) }, { person: 1, unclear: 0, bot: 3 });
  assert.equal(activity.bots.reduce((sum, bot) => sum + bot.scans, 0), 3);
  const list = async (...args) => (await overview.getScanList(...args)).items.map(({ id }) => id).join();
  assert.equal(await list("", "2", 30, "bot"), "7");
  assert.equal(await list("8", "", 30, ""), "7,6");
  assert.equal(await list("", "", 30, "person"), "9");
});
