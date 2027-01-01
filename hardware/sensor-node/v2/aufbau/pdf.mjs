// Aufruf: node pdf.mjs [http://localhost:3000]   Die Website muss laufen (npm run dev oder npm start).
import { writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { browser } from "./browser.mjs";

const ziel = resolve(dirname(fileURLToPath(import.meta.url)), "../../../../www/hack-the-ried/public/sensor-bauen/HackTheRied-Sensorbox-Aufbauanleitung.pdf");
const b = await browser();
try {
  await b.oeffne(`${process.argv[2] ?? "http://localhost:3000"}/sensor-bauen/aufbau/druck`);
  await b.warte("document.readyState === 'complete' && document.querySelectorAll('.aufbau-blatt').length > 1");
  await b.js("document.querySelectorAll('.aufbau-blatt img').forEach(i => { i.loading = 'eager' }); Promise.all([...document.images].map(i => i.decode()))");
  // Chromium bettet WebP verlustfrei ein (25 MB). JPEG übernimmt es direkt.
  await b.js(`Promise.all([...document.images].map((i) => { const c = document.createElement("canvas"); c.width = i.naturalWidth; c.height = i.naturalHeight; const x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height); x.drawImage(i, 0, 0); i.srcset = ""; i.src = c.toDataURL("image/jpeg", .86); return i.decode(); })).then(() => true)`);
  const { data } = await b.cdp("Page.printToPDF", { printBackground: true, preferCSSPageSize: true, displayHeaderFooter: false });
  writeFileSync(ziel, Buffer.from(data, "base64"));
  console.log(ziel);
} finally { b.zu(); }
