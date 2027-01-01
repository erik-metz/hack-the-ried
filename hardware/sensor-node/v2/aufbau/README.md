# Aufbauanleitung Sensorbox

Bebilderte Anleitung für den Sensorworkshop, im Stil einer Klemmbaustein-Anleitung.
**Stand: Entwurf.** Gelb umrandete Hinweise („Noch offen“) sind noch nicht bestätigt.

- Slideshow: `/sensor-bauen/aufbau` (noch nicht verlinkt, nicht für Suchmaschinen)
- Für die Leitung: [`WORKSHOP.md`](WORKSHOP.md) mit Zeitplänen, Vorbereitung, Stromweg und Korrosionsschutz
- PDF, A4 quer: [`HackTheRied-Sensorbox-Aufbauanleitung.pdf`](../../../../www/hack-the-ried/public/sensor-bauen/HackTheRied-Sensorbox-Aufbauanleitung.pdf)

## Woher die Bilder kommen

Alle Zeichnungen entstehen automatisch aus dem 3D-Modell
`3d-parts/sensor/v1/sensorbox-v1-3d.html`. Platinen, Schrauben, Kabel und Werkzeug
ergänzt `teile.mjs`; ihre Form und Pin-Reihenfolge folgt den Fotos der echten Platinen.

| Was ändern? | Wo? |
| --- | --- |
| Druckfarben | `www/hack-the-ried/lib/aufbauFarben.json` (danach `vorlaeufig` auf `false`) |
| Texte, Reihenfolge, Pinpläne | `www/hack-the-ried/lib/aufbauData.ts` |
| Blickwinkel, Pfeile, Explosionsabstand | `szenen.mjs` |
| Platinen und Kleinteile | `teile.mjs` |

## Neu erzeugen

Braucht Node 22, Internet (three.js) und einen Headless-Chromium von Playwright
(anderer Pfad über die Umgebungsvariable `CHROME`).

```sh
cd hardware/sensor-node/v2/aufbau
node render.mjs              # alle Bilder; node render.mjs kabel  nur die Kabelbilder
(cd ../../../../www/hack-the-ried && npm run dev)   # in einem zweiten Terminal
node pdf.mjs                 # PDF aus /sensor-bauen/aufbau/druck
```
