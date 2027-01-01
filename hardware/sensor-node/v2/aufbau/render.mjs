// Aufruf: node render.mjs [Szene ...]   Ohne Namen werden alle Bilder erzeugt.
// Steuert einen Chromium-Headless-Browser direkt per DevTools-Protokoll, ohne npm-Pakete.
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { browser, server } from "./browser.mjs";

const hier = dirname(fileURLToPath(import.meta.url)), repo = resolve(hier, "../../../..");
const ziel = join(repo, "www/hack-the-ried/public/sensor-bauen/aufbau");
mkdirSync(ziel, { recursive: true });
const web = await server(repo), b = await browser();
try {
  await b.oeffne(`${web.url}/hardware/sensor-node/v2/aufbau/render.html`);
  await b.warte("window.fertig === true");
  const alle = await b.js("window.SZENEN"), wahl = process.argv.slice(2);
  for (const s of wahl.length ? alle.filter((n) => wahl.some((w) => n.startsWith(w))) : alle) {
    const url = await b.js(`window.zeichne(${JSON.stringify(s)})`);
    writeFileSync(join(ziel, `${s}.webp`), Buffer.from(url.split(",")[1], "base64"));
    console.log(s);
  }
} finally { b.zu(); web.zu(); }
