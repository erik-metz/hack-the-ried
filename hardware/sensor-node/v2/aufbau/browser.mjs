// Kleiner Helfer: statischer Server und Headless-Chromium per DevTools-Protokoll.
import { spawn } from "node:child_process";
import { createReadStream, existsSync, mkdtempSync, readdirSync, rmSync, statSync } from "node:fs";
import { createServer } from "node:http";
import { homedir, tmpdir } from "node:os";
import { extname, join, resolve, sep } from "node:path";

const MIME = { ".html": "text/html; charset=utf-8", ".mjs": "text/javascript", ".js": "text/javascript", ".json": "application/json", ".webp": "image/webp", ".png": "image/png" };

export function server(wurzel) {
  return new Promise((ok) => {
    const s = createServer((q, r) => {
      const p = resolve(join(wurzel, decodeURIComponent(new URL(q.url, "http://x").pathname)));
      if (!p.startsWith(wurzel + sep) || !existsSync(p) || !statSync(p).isFile()) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { "content-type": MIME[extname(p)] ?? "application/octet-stream", "cache-control": "no-store" });
      createReadStream(p).pipe(r);
    });
    s.listen(0, "127.0.0.1", () => ok({ url: `http://127.0.0.1:${s.address().port}`, zu: () => s.close() }));
  });
}

function finde() {
  if (process.env.CHROME) return process.env.CHROME;
  const basis = join(homedir(), "Library/Caches/ms-playwright");
  for (const d of existsSync(basis) ? readdirSync(basis).filter((n) => n.startsWith("chromium_headless_shell")).sort().reverse() : [])
    for (const u of readdirSync(join(basis, d))) { const p = join(basis, d, u, "chrome-headless-shell"); if (existsSync(p)) return p; }
  throw new Error("Kein Headless-Chromium gefunden. Pfad in CHROME angeben.");
}

export async function browser() {
  const profil = mkdtempSync(join(tmpdir(), "aufbau-"));
  const kind = spawn(finde(), ["--remote-debugging-port=0", `--user-data-dir=${profil}`, "--use-angle=metal", "--enable-webgl", "--ignore-gpu-blocklist", "--hide-scrollbars", "about:blank"]);
  const ws = await new Promise((ok, nein) => { let t = ""; kind.stderr.on("data", (d) => { t += d; const m = t.match(/ws:\/\/\S+/); if (m) ok(m[0]); }); kind.on("exit", () => nein(new Error(t))); });
  const sock = new WebSocket(ws); await new Promise((ok) => { sock.onopen = ok; });
  let nr = 0; const offen = new Map();
  let sitzung;
  sock.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id) { const [ok, nein] = offen.get(m.id); offen.delete(m.id); return m.error ? nein(new Error(m.error.message)) : ok(m.result); }
    if (m.method === "Runtime.exceptionThrown") console.error("Seite:", m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
    if (m.method === "Runtime.consoleAPICalled" && m.params.type === "error") console.error("Seite:", ...m.params.args.map((a) => a.value ?? a.description));
  };
  const cdp = (method, params = {}) => new Promise((ok, nein) => { offen.set(++nr, [ok, nein]); sock.send(JSON.stringify({ id: nr, method, params, sessionId: sitzung })); });
  const { targetId } = await cdp("Target.createTarget", { url: "about:blank" });
  sitzung = (await cdp("Target.attachToTarget", { targetId, flatten: true })).sessionId;
  await cdp("Runtime.enable"); await cdp("Page.enable");
  const js = async (ausdruck) => {
    const r = await cdp("Runtime.evaluate", { expression: ausdruck, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
    return r.result.value;
  };
  return {
    cdp, js, oeffne: (url) => cdp("Page.navigate", { url }),
    async warte(bedingung, ms = 60000) { const ende = Date.now() + ms; while (!(await js(bedingung).catch(() => false))) { if (Date.now() > ende) throw new Error("Zeit abgelaufen: " + bedingung); await new Promise((r) => setTimeout(r, 200)); } },
    zu() { sock.close(); kind.kill(); setTimeout(() => rmSync(profil, { recursive: true, force: true }), 300); },
  };
}
