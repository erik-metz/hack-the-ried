# Sensorbox Version 1 – Druckdateien

**Status: Testphase.** Alle Einzelteile (Halter, Niete, Quarzfenster,
Kabelverschraubung, Siebe) haben eigene Testdrucke bestanden. Das komplette
Gehäuse wird gerade zum ersten Mal gedruckt und zusammengebaut. Änderungen sind
noch möglich.

Die Dateien entsprechen der internen Konstruktionsstufe „Version 8“. Sie werden
erzeugt von [`hardware/enclosure/v8/build.py`](../../../hardware/enclosure/v8/build.py);
dort stehen auch die Konstruktionsdetails.

- 3D-Ansicht zum Drehen: `sensorbox-v1-3d.html` herunterladen und im Browser
  öffnen (braucht Internet für die 3D-Bibliothek).
- Standbilder: `vorschau_vorn.png` (Deckel ab), `vorschau_unten_seite.png`.
- Modellprüfung (Kollisionen, Überhänge, Dichtung): `checks.json`.

![Sensorbox von vorn, Deckel ab](vorschau_vorn.png)

## Drucken

Alles ohne Stützen. Getestet auf einem Prusa MK3S.

### `1_PETG`

| Datei | Anzahl | Hinweis |
| --- | --- | --- |
| `Gehaeuse.stl` | 1 | 168 × 200 × 50 mm mit Befestigungslaschen, Rückwand aufs Bett, 200 mm in X-Richtung |
| `Deckel.stl` | 1 | Außenseite aufs Bett, Zentrierrand zeigt nach oben |
| `Halter_SHT41_SGP41_2x.stl` | 2 | SHT41 und SGP41 sind zwei Platinen gleicher Größe |
| `Halter_BME688.stl`, `Halter_SCD41.stl`, `Halter_INA226.stl`, `Halter_RAK.stl` | je 1 | |
| `Mikrofon_Halter.stl` | 1 | |
| `SPS30_Grundplatte.stl` | 1 | |
| `SPS30_Clips_4x.stl` | 1 | enthält 4 Clips |
| `Quarzglas_Schraubring.stl` | 1 | mit LTR390-Halter |
| `Kabelverschraubung_Kappe.stl` | 1 | |
| `Nachruesten_Nietsockel_SHT41.stl` | 0–1 | nur für Gehäuse, die vor dem 17.12.2026 gedruckt wurden (siehe unten) |

### `2_TPU`

| Datei | Anzahl | Hinweis |
| --- | --- | --- |
| `Deckeldichtung.stl` | 1 | Dichtschnur 2,4 × 1,8 in einem Stück, Ring plus Quersteg über der Trennwand |
| `Niet_4x.stl` | 5 | 16 Niete (7 Halter + Mikrofon je 2), 4 Reserve |
| `Quarzglas_Dichtung_2x.stl` | 1 | |
| `Kabelverschraubung_Dichthuelse.stl` | 1 | |
| `Siebring.stl` | 2 | |

`3_STEP` enthält Gehäuse, Deckel und Dichtung als STEP zum Weiterbearbeiten.

## Kaufteile

- 17 × Zylinderkopfschraube M3 × 10 und 17 × Einschmelzmutter M3 × 5 (Bohrung Ø 3,8)
- Quarzglas Ø 20 × 2 mm
- 2 × Siebgewebe Ø 20 mm
- N-Einbaubuchse
- Klebemembran Ø 20 außen über dem Mikrofonloch

## Aufbau

- **Unterer Raum** (belüftet über die 2 Siebe unten): SPS30, BME688, SCD41, SGP41,
  Kabelverschraubung unten in der Mitte.
- **Oberer Raum** (trocken): RAK, INA226, SHT41 über dem INA226, Busplatine,
  Quarzfenster mit LTR390 im Dach, Mikrofon an der linken Wand, N-Buchse im Dach.
- **Trennwand:** oben geschlossen, die Deckeldichtung läuft darüber. 3 Deckelschrauben
  ziehen den Deckel auch auf die Trennwand. Kabel durch die 2 runden Löcher Ø 12
  stecken (ein Dupont-Stecker passt durch), dann die Löcher von beiden Seiten mit
  Heißkleber füllen. Kein Silikon: Seine Dämpfe können die Gassensoren stören.
- **Halter:** auf die zwei Sockel legen, Niete von oben eindrücken. Der RAK-Halter hat seit
  1. Januar 2027 Platz für eingelötete Stiftleisten: USB-Buchse zur Seite mit „USB“.
  Diese Fassung ist gerechnet, aber noch nicht gedruckt getestet.
- **Busplatine** (Lochraster 33 × 24 mm): in die Tasche kleben.
- **Quarzglas:** Dichtung, Glas, Dichtung in den Dom legen, Ring von innen handfest eindrehen.
- **Deckel:** Dichtschnur in die Nut legen, Deckel mit 17 Schrauben M3 anziehen.

## Befestigen

Drei angedruckte Laschen in der Ebene der Rückwand: oben eine in der Mitte, unten
zwei neben der Kabelverschraubung. Jede hat ein Loch Ø 5,5 und einen Schlitz für
Kabelbinder bis 4,8 mm Breite.

- **An der Wand:** 2 Schrauben (4–5 mm), oben in der Mitte und unten in einer Lasche.
- **An Rohr, Fallrohr oder Geländer:** je ein Kabelbinder oben und unten durch die Schlitze.

## Schriftzug

„HackTheRied“ ist 0,8 mm tief auf dem Deckel und auf beiden Seitenwänden. Zum
besseren Lesen die Buchstaben mit einem feinen Edding ausmalen.

## Nachrüsten: SHT41-Sockel

Gehäuse, die vor dem 17.12.2026 gedruckt wurden, haben keinen Sockel für den SHT41.
Dafür `Nachruesten_Nietsockel_SHT41.stl` drucken und im oberen Raum auf den Boden kleben:

- quer (parallel zur Trennwand) und links/rechts mittig im Gehäuse,
- Mitte der Leiste 56 mm über der oberen Fläche der Trennwand (±2 mm),
- Klebefläche anschleifen, Sekundenkleber oder 2K-Kleber nur auf die Unterseite.

Der Halter sitzt dann 2,4 mm höher als im neuen Gehäuse. Das ist im Modell geprüft.
