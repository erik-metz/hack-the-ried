# Workshop-Blatt für die Leitung

Gehört zur [Aufbauanleitung](README.md). Die Zeiten sind Schätzungen. Vor dem ersten
Termin eine Box komplett nach der Anleitung bauen und die Zeiten stoppen.

## Zwei Abläufe

Zielgruppe: etwa 16 Jahre, 5 Boxen, am besten zu zweit an einer Box.

| Etappe | 2 Stunden | Ganzer Tag (Bau etwa 5 Stunden) |
| --- | --- | --- |
| Teile prüfen, Sicherheit | 10 min | 20 min |
| Löten | 20 min: Übung und eine Leiste (SHT41) | 75 min: Übung, Busplatine, alle Platinen |
| Programm und TTN | 20 min, parallel zu den Sensoren | 40 min |
| Gehäuse | vorbereitet | 35 min |
| Sensoren einsetzen | 20 min, parallel zum Programm | 35 min |
| Kabel | 35 min | 50 min |
| Test | 15 min | 20 min |
| Schließen, Aufräumen | 15 min | 25 min |

Für 2 Stunden muss vorher fertig sein: Muttern, Siebe, N-Buchse, Membran und Fenster im
Gehäuse, Busplatine, alle Stiftleisten außer SHT41, Kapton am SPS30, TTN-Zugang.
Jede Person spielt das Programm auf ihre Box selbst auf. Zu zweit: eine Person klickt,
die andere liest die Werte vor.

## Vorher prüfen

- **Funk:** In der Schule muss ein LoRaWAN-Gateway erreichbar sein. Sonst eins mitbringen.
  Ohne Gateway gibt es kein „Join erfolgreich“.
- **Laptops:** `arduino-cli` mit ESP32-Paket, dieses Repository, `build.sh` einmal komplett
  gelaufen (der erste Durchlauf dauert deutlich länger).
- **TTN:** Decoder `rak3112/v15/payload-formatter.js` ist installiert. Zugang nur für die
  Anwendung des Workshops. Schlüssel nie in Git, Fotos oder Videos.
- **RAK-Stifte:** Pin 1 liegt laut Schaltplan auf der USB-Seite. Einmal nachmessen: RAK mit
  kleiner Antenne an USB, zwischen „innen 1“ und „innen 3“ müssen 5 V liegen, zwischen
  „innen 8“ und „innen 3“ 3,3 V.
- **RAK-Halter:** Die äußere Stiftreihe sitzt 1,9 mm vom Rand. Darunter hat der Halter laut
  3D-Modell nur 0,8 mm Luft. Lötstellen und Stiftenden brauchen etwa 1,5 mm. Mit einer
  gelöteten Platine testen. Falls es klemmt, braucht der Halter dort eine Aussparung wie
  beim INA226.

## Stromweg

```text
USB-C-Kabel +  -> INA226 IN+ -> IN- -> RAK innen 1 (5 V) -> RAK innen 2 -> SPS30 VDD
USB-C-Kabel -  -> RAK innen 3 (GND)
RAK innen 8 (3,3 V) -> Bus rot -> alle anderen Sensoren
```

- So läuft der ganze Strom durch den INA226. IN− und VBS sind mit Zinn verbunden, damit er
  auch die Spannung misst.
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
