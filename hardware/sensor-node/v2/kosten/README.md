# Kostenübersicht Sensorbox v1

[`HackTheRied-Sensorbox-Kosten.pdf`](HackTheRied-Sensorbox-Kosten.pdf) zeigt die
Kosten pro Sensor für eine Sensorbox v1 mit RAK3112, allen Sensoren, INA226,
Gehäuse und Verbrauchsmaterial. Stand: 20.12.2026.

- **152,03 € pro Sensor mit 2 m Kabel**, inkl. Versand und Zoll
- 150,03 € ohne Kabel, dazu 1 € je Meter zweiadrige Leitung

Grundlage sind echte Bestellpreise einer Sammelbestellung (Gesamtbetrag inkl.
Versand und Zoll, geteilt durch die Stückzahl). Gehäusedruck mit Prusament PETG
(≈ 470 g) und TPU. Nicht enthalten: USB-Netzteil, Werkzeug und Arbeitszeit.

## PDF neu erzeugen

Die Quelle ist [`sensorbox-kosten.html`](sensorbox-kosten.html). Das Logo wird
aus `www/hack-the-ried/app/icon.png` geladen. Mit einem Chromium-Headless-Browser:

```sh
cd hardware/sensor-node/v2/kosten
chrome-headless-shell --no-pdf-header-footer \
  --print-to-pdf=HackTheRied-Sensorbox-Kosten.pdf "file://$PWD/sensorbox-kosten.html"
```

Das Ergebnis muss auf eine A4-Seite passen.
