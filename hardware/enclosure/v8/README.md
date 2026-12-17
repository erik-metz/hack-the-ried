# Sensorgehäuse Version 8

Version 8 setzt das Gehäuse aus den Teilen zusammen, die in den
[Halterproben](../holder-trials/README.md) bestanden haben. Halter, Niete,
Quarzglas, Kabelverschraubung und Sieb kommen unverändert aus
`holder-trials/build.py`. Dieses Skript zeichnet nur das Gehäuse, den Deckel und die
Dichtung und prüft, wie alles zusammenpasst.

Koordinaten wie in Version 7: X nach rechts, Y nach oben (Antenne), Z von der
Rückwand (z = 0, beim Druck auf dem Bett) zum Deckel.

## Was sich gegenüber Version 7 ändert

| Bereich | Version 8 |
| --- | --- |
| Dach | fällt 5° nach vorn statt der 35,5°-Schräge; der Deckel deckt die ganze Front ab |
| Quarzfenster | verschraubter Dom aus der Wandprobe bei x = 50, z = 22,5; LTR im Schraubring |
| Kabel | Kabelverschraubung unten (−Y), x = 0 |
| Siebe | unten (−Y), x = ±58, wie Version 7 |
| Halter | je zwei Bodensockel mit TPU-Niet, wie die Nietsockel aus V6 |
| Mikrofon | linke Wand, zwei aufrechte Sockel wie `Niet_Wandaufnahme`, Schallöffnung zur Wand, Loch Ø 3 |
| SHT41, SGP41 | zwei Platinen gleicher Größe, derselbe Halter zweimal: SGP41 im belüfteten unteren Raum, SHT41 wie in Version 7 im trockenen oberen Raum über dem INA226 |
| Trennwand | oben geschlossen, Dichtschnur läuft als Quersteg ohne Unterbrechung darüber; 3 Deckelschrauben auf der Trennwand, die Schnur läuft in einer Öse um jede herum; Kabel durch 2 runde Löcher Ø 12 darunter, mit Heißkleber gefüllt |
| Befestigung | angedruckte Laschen in der Rückwandebene: oben 1, unten 2; je Loch Ø 5,5 (Wand, 2 Schrauben) und Kabelbinder-Schlitz (Rohr, Fallrohr, Geländer); keine Wandplatte, keine Mastsättel |
| Schriftzug | „HackTheRied“ 0,8 mm vertieft auf dem Deckel (20 mm) und auf beiden Seitenwänden (16 mm, von unten nach oben lesbar), zum Ausmalen mit Edding |
| Busplatine | Tasche, 1 mm Spiel je Seite, vier Eckauflagen, eingeklebt |
| Deckel | wie LoRa-Pi-Gateway: TPU-Schnur 2,4 × 1,8 in Nut 2,8 × 1,4 (0,4 mm gepresst), 17 Schrauben M3 außerhalb der Schnur (3 davon auf der Trennwand), Deckel liegt hart auf, Zentrierrand; Rand innen statt Außenflansch (kein Wasserstau am Dach) |
| Druck | ohne Stützen: Deckelrand und Trennwand mit 45°-Unterseite; Deckel Außenseite aufs Bett |

## Prüfungen (`checks.json`)

- Keine Kollision zwischen Gehäuse, Haltern, Platinen-Hüllen, Quarzring,
  Kabelverschraubung, Sieben, Mikrofon, N-Buchse, Deckel und Dichtung.
- Bei den Paaren, die Druck aufbauen sollen, sind die Werte dieselben wie in den
  Tests: Quarzdichtung, Kabelhülse und die Vorspannung der Niete.
- Die Überhangprüfung meldet nur runde Bohrungskronen (Siebe, Gewinde,
  Mikrofon- und N-Loch). Die bestandenen Wandproben haben dieselben Meldungen.

```sh
python build.py /pfad/KAMUE-Sensorgehaeuse-R7-2026-11-13 /pfad/ausgabe
python viewer.py /pfad/ausgabe   # drehbare 3D-Ansicht KAMUE-Version8-3D.html
```

Umgebung wie für `holder-trials` (cadquery 2.8, trimesh, shapely, manifold3d), für die Ansicht zusätzlich fast-simplification.
