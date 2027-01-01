# Workshop-Blatt für die Leitung

Gehört zur [Aufbauanleitung](README.md). Die Zeiten sind Schätzungen. Vor dem ersten
Termin eine Box komplett nach der Anleitung bauen und die Zeiten stoppen.

## Zwei Abläufe

Zielgruppe: etwa 16 Jahre, 5 Boxen, am besten zu zweit an einer Box.

| Etappe | 2 Stunden | Ganzer Tag (Bau etwa 5½ Stunden) |
| --- | --- | --- |
| Teile prüfen, Sicherheit | 10 min | 20 min |
| Löten | 20 min: Übung und eine Leiste (SHT41) | 100 min: Übung, Busplatine, alle Platinen, Stromkabel |
| Programm und TTN | 20 min, parallel zu den Sensoren | 40 min |
| Gehäuse | vorbereitet | 35 min |
| Sensoren einsetzen | 20 min, parallel zum Programm | 35 min |
| Kabel | 35 min | 50 min |
| Test | 15 min | 20 min |
| Schließen, Aufräumen | 15 min | 25 min |

Für 2 Stunden muss vorher fertig sein: Muttern, Siebe, N-Buchse, Membran und Fenster im
Gehäuse, Busplatine, alle Stiftleisten außer SHT41, Adressbrücke am INA226, Stromkabel mit
USB-C-Buchse, Kapton am SPS30, TTN-Zugang.
Jede Person spielt das Programm auf ihre Box selbst auf. Zu zweit: eine Person klickt,
die andere liest die Werte vor.

**Lackieren:** Der Schriftzug wird in der Lack-Werkstatt ausgemalt, nicht mehr beim Bau. Der
Deckel kommt erst ganz trocken auf die Box. Dichtfläche und Schraublöcher vorher abkleben,
nie in der Nähe der Sensoren sprühen.

**Reihenfolge beim Einsetzen:** Niete in die leeren Halter, Halter ins Gehäuse, erst dann die
Platinen. So drückt niemand mit Kraft auf eine Platine. Beim SPS30 kommen die vier Clips
zuerst seitlich in die Grundplatte, der Sensor ganz zum Schluss von oben.

## Vorher prüfen

- **Funk:** In der Schule muss ein LoRaWAN-Gateway erreichbar sein. Sonst eins mitbringen.
  Ohne Gateway gibt es kein „Join erfolgreich“.
- **Laptops:** `arduino-cli` mit ESP32-Paket, dieses Repository, `build.sh` einmal komplett
  gelaufen (der erste Durchlauf dauert deutlich länger).
- **TTN:** Decoder `rak3112/v15/payload-formatter.js` ist installiert. Zugang nur für die
  Anwendung des Workshops. Schlüssel nie in Git, Fotos oder Videos.
- **RAK-Stifte:** Pin 1 liegt laut Schaltplan auf der USB-Seite. Einmal nachmessen: kleine Antenne
  auf LoRa, dann RAK an USB. Multimeter auf 20 V Gleichspannung, schwarze Spitze an einen Stift GND.
  Rote Spitze an 5V: etwa 5 V. Rote Spitze an 3V3: etwa 3,3 V. Namen wie im Bild „Stifte am RAK
  finden“. Die Spitze nicht zwischen zwei Stifte rutschen lassen.
- **USB-C-Buchse:** Eine Ausführung mit zwei 5,1-kΩ-Widerständen an CC1 und CC2 kaufen. Ohne sie
  liefert ein Netzteil mit USB-C-Ausgang keinen Strom. Prüfen, ob Kappe und Hülse vom offenen
  Kabelende her aufs Kabel passen, denn über die Buchse gehen sie nicht mehr.
- **INA226, VBS (noch offen):** Lose Platine ohne Strom, Multimeter auf Piepen. Eine Spitze an den
  Stift IN−, die andere an den Nachbarstift VBS. Piept es, sind sie verbunden und es ist nichts zu
  tun. Piept es nicht, misst der INA226 den Strom, aber nicht die Spannung und die Leistung. Dann
  müssen die beiden Stifte verbunden werden.
- **RAK-Halter:** Nur die Fassung mit „USB“ auf der Platte verwenden. Die ältere hat keinen
  Platz für die Lötstellen. Zuerst einen drucken und mit einem gelöteten RAK testen.

## Stromweg

```text
USB-C-Kabel +  -> INA226 IN+ -> IN- -> RAK 5V (1. Stift) -> RAK 5V (2. Stift) -> SPS30 VDD
USB-C-Kabel -  -> RAK GND
RAK 3V3 -> Bus rot -> alle anderen Sensoren
```

- So läuft der ganze Strom durch den INA226. Für die Spannung zählt VBS, siehe oben.
- Der Lötpunkt auf der Rückseite des INA226 (A0 und VCC, am Rand) stellt nur seine Adresse ein.
- SDA und SCL gibt es am RAK nur einmal. Der SPS30 bekommt sie deshalb vom Bus.
- Die 5-V-Stifte sind am RAK direkt mit seiner USB-Buchse verbunden, ohne Schutzdiode.
  **Nie USB am RAK und das Boxkabel zugleich anschließen.**
- Die kleine Steckbrücke neben der USB-Buchse verbindet den 3,3-V-Wandler. Sie bleibt drauf.

## Schutz vor Korrosion

| Mittel | Einsatz | Warum |
| --- | --- | --- |
| Kapton | Metallseiten des SPS30 | Das Metall ist innen mit GND verbunden und soll nichts Leitendes berühren. Luftschlitze und Stecker frei lassen. |
| Plastik 70 | im Workshop nicht | Lösemittel und Lack können die Öffnungen von BME688, SGP41, SCD41 und SHT41 verderben. |
| Polfett | nicht in der Box | Fett kann in die Sensoröffnungen wandern und ausgasen. |
| Heißkleber | Kabellöcher, Busplatine | Gast nach dem Abkühlen kaum aus. |
| Silikon, Sikaflex | nicht in der Box | Dämpfe beim Aushärten können Gassensoren vergiften. Sikaflex höchstens außen bei einem Leck. |
| Butylband | außen um die Antennenverschraubung | Hält Regen vom Gewinde fern. |

Wenn sich später draußen Korrosion zeigt: Nur die Lötstellen der drei Platinen im unteren
Raum mit dem Pinsel lackieren, nie sprühen. Sensoröffnung und Stifte vorher abdecken, mehrere
Tage offen trocknen lassen. Zuerst an einer Box testen und die Gaswerte vergleichen.

Quellen: [SPS30-Datenblatt](https://cdn.sparkfun.com/assets/4/e/e/f/8/Sensirion_PM_Sensors_Datasheet_SPS30.pdf),
[Sensirion SHTxx](https://www.mouser.com/pdfDocs/Handling_Instructions_SHTxx_1.pdf),
[Bosch BME680](https://www.mouser.lt/pdfDocs/bst-bme680-hs000.pdf),
[RAK3212](https://docs.rakwireless.com/product-categories/wisduo/rak3212-breakout-board/datasheet/).
