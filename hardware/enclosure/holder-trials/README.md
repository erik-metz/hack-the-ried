# Halterproben für alle Sensorplatinen

Diese Proben ersetzen die R7-Halter. Deren Rastnasen hatten waagerechte
Unterseiten. Beim SPS30 war der Federarm außerdem mit dem Befestigungsring
verschmolzen und konnte nicht federn.

## Teststand für R8

| Halter | Stand |
| --- | --- |
| RAK (RayDIY, [raydiy-trials](../raydiy-trials/README.md), Variante 40) | passt, für R8 übernehmen |
| SPS30 (Grundplatte + 4 Clips) | passt, für R8 übernehmen |
| N-Panel-Probe | passt |
| TPU-Niet (groß), Dichtungen, Kabelverschraubung, Siebring, Quarzglas-Fenster (verschraubt) | Testdruck V5 offen |
| Mikrofon, LTR-Kassette und -Führung, SCD41 | passt (V3) |
| SHT41/SGP41 (gleiche Platine, ein Halter) | passt (V3) |
| BME688 | passt (V4) |
| INA226 | passt (V4) |
| Busplatine (Lochraster, ca. 33 × 24 × 1,5) | kein Halter: Tasche im R8-Gehäuse, eingeklebt |

## Gemeinsamer Haltertyp

Mikrofon, LTR-Kassette, SHT41, SGP41, BME688, SCD41 und INA226 nutzen einen
gemeinsamen Haltertyp:

- **Federarme:** Zwei Arme laufen an den Längskanten der Platine entlang und
  federn in der Druckebene. Außen bleiben 1,2 mm Federweg frei.
- **Rastnasen:** Die Unterseite ist eine 45°-Schräge durch die Oberkante der
  Platine. Die dünnste angegebene Platine sitzt spielfrei. Dickere Platinen
  bis 0,7 mm mehr drücken die Arme nach außen und werden dadurch
  niedergehalten.
- **Längsanschläge:** Niedrige Anschläge an den Platinenenden mit 0,3 mm
  Spiel. Sie reichen nicht über die Platinenoberseite.
- **Einbau:** Grundfläche, Platinenhöhe (2,4 mm) und TPU-Clip-Ringe
  entsprechen R7. Die Halter passen damit in die R7-Aufnahmen.

| Platine | Maße (mm) | Platinendicke (mm) |
| --- | --- | --- |
| Mikrofon | Ø 12,85 (gemessen) | 1,2–1,9 |
| LTR390 | 18,4 × 14 | 1,0–1,7 |
| SHT41, SGP41 | 10,5 × 13 | 0,75–1,45 |
| BME688 | 18,5 (Stiftleiste → Sensorlasche) × 16,5 | 1,35–2,05 |
| SCD41 | 13,7 × 21,5 | 1,25–1,95 |
| INA226 | 20,2 × 21 | 1,25–1,95 |

Die Maße stammen aus der Fusion-Referenz, der Mikrofondurchmesser ist
gemessen. Bei SHT41, SGP41, SCD41 und LTR390 hat der Druck sie bestätigt.

### BME688 und INA226

- **BME688:** Die Federarme laufen von der Stiftleiste zur Sensorlasche. Die
  Ecken neben der Lasche sind ausgeklinkt, deshalb sitzt der Anschlag dort
  mittig an der Lasche. Die TPU-Öse liegt 0,5 mm vor der Lasche.
- **Freistellung:** Bei BME688 und INA226 sind Auflagering und Boden an beiden
  Stirnseiten offen. Die Platine liegt nur an den Längskanten auf. Lötstellen
  und die Adress-Lötbrücke des INA226 hängen frei.

### LTR-Kassette

- **Rastnasen:** Sie sitzen jetzt an den Längskanten, 3,5 mm zur Stiftseite
  hin versetzt. Der UV-Sensor an der einen Stirnseite und die Stiftleiste an
  der anderen bleiben frei.
- **Raste:** Der Federbalken ist 1,6 statt 1,2 mm dick. Der Riegel in der
  Führung ist 2,0 statt 1,1 mm breit und greift 1,6 statt 1,0 mm tief.
- **Spiel:** Zwei Noppen an der Stirnseite begrenzen das Längsspiel auf
  etwa 0,4 mm.
- **R8:** Die Gehäuseaufnahme muss den neuen Riegel übernehmen.

## Wandproben in Gehäuse-Drucklage

Eine Wandprobe muss so gedruckt werden wie die Wand im Gehäuse, sonst prüft
sie den falschen Druck. Das R7-Gehäuse liegt mit dem Boden (Rückseite) auf
dem Bett. Die Seitenwände stehen senkrecht, die Dachschräge hat 35,5°.

- **Siebe** sitzen in der unteren Seitenwand (−Y), die **Kabelverschraubung**
  kommt in R8 ebenfalls dorthin, nahe am Boden. Beide Proben sind
  Gehäuseausschnitte: ein Streifen Boden mit der senkrechten Wand darauf.
  Ihre Löcher laufen waagerecht.
- **Waagerechte Löcher** bekommen oben ein 45°-Dach (Tropfenform).
  45°-Kegel und Gewinde mit 45°-Flanken drucken auch waagerecht ohne Stützen.
  Nur die Zahnspitzen ganz oben im Innengewinde hängen frei, deshalb ist das
  Gewinde dort auf das 45°-Dach gekürzt. Es greift trotzdem fast rundum.
- **Niet-Aufnahmen** liegen im Boden. Die Probe ist schon so ausgerichtet.
- **Quarzglas** sitzt in R7 in der 35,5°-Schräge. Dort lässt sich der
  Gewindedom nicht ohne Stützen drucken, denn eine Flanke wird fast
  waagerecht. Die Lage des Fensters ist für R8 noch offen; bis dahin prüft
  die Probe nur Glas, Dichtung und Gewinde.

## Kabelverschraubung

Die gedruckte TPU-Kabeldurchführung ließ sich nicht durch das Wandloch
drücken, weil das harte TPU nicht nachgibt. Jetzt trägt die Wand selbst das
Gewinde. Außer der Wand gibt es nur zwei Teile, beide werden von Hand ohne
Werkzeug montiert.

- **Wand (PETG):** Innen steht ein waagerechter Gewindedom (Ø 18,4, ragt
  14,4 mm ins Gehäuse) auf dem Boden, Achse 12,5 mm über der Bodenaußenseite.
  Das Innengewinde hat 1,5 mm Steigung, darüber folgen ein 45°-Dach, eine
  Tropfenbohrung mit Ø 8,2 und ein 45°-Sitz für die Hülse.
- **Dichthülse (TPU):** Tropfenform Ø 8 × 6 mm mit 45°-Spitze, Bohrung
  Ø 4,4. Sie gleitet leicht über das Kabel (Ø 4) und kann sich in der
  Tropfenbohrung nicht mitdrehen.
- **Druckkappe (PETG):** Hat ein Griffrad (Ø 22) und einen Drücker mit Ø 8.
  Sie wird von außen eingedreht, bis das Griffrad an der Wand anliegt.
  Dabei drückt sie die Hülse 1 mm kürzer. Weil die Bohrung die Hülse
  einschließt, weicht sie nach innen aus. Ihre Bohrung schließt sich
  rechnerisch auf Ø 3,7 und klemmt das Kabel.
- **R8:** In der unteren Seitenwand (−Y) nahe am Boden, das Kabel hängt im
  Einsatz nach unten. Außen braucht das Griffrad Ø 22 freie, ebene Fläche.

## Quarzglas-Fenster (verschraubt)

Der einteilige TPU-Dichtring funktionierte nicht. Leer ließ er sich in die
Wand drücken, aber das Glas (Ø 20 × 2) ging danach nicht über die Lippe,
und mit eingelegtem Glas ging der Ring nicht mehr durchs Loch. Das harte TPU
müsste sich am Lippenrand um etwa 6 % dehnen. Ein breiterer Ring ändert daran
nichts, denn die Dehnung hängt nur vom Überstand über dem Glas ab.

- **Aufbau:** Auf der Wandinnenseite steht ein Gewindedom. Darin liegen
  TPU-Dichtung, Glas und TPU-Dichtung (je 0,8 mm). Ein PETG-Schraubring
  presst sie gegen die Wand um die Öffnung (Ø 17).
- **Gewinde:** 1,5 mm Steigung, 45°-Flanken, 0,25 mm Spiel pro Seite. Dom
  und Ring drucken sich ohne Stützen.
- **Werkzeuglos:** Über dem Gewinde sitzt ein Griffrad (Ø 34, 6 mm hoch,
  neun Fingermulden, Kanten 1 mm gefast). Gedruckt wird der Ring mit dem
  Griffrad auf dem Bett.
- **Anschlag:** Nach 0,4 mm Zusammendrücken liegt das Griffrad auf dem Dom
  auf und der Ring auf der Stufe im Dom. Das begrenzt die Kraft auf das Glas.
- **Platz in R8:** Rund um das Fenster braucht das Griffrad innen Ø 34 frei
  und genug Raum für zwei Finger.
- **R8:** Lage offen, siehe [Wandproben in Gehäuse-Drucklage](#wandproben-in-gehäuse-drucklage).

## TPU-Niet

Jeder Halter sitzt mit zwei TPU-Nieten im Gehäuse. Der erste geschlitzte
Niet (Kopf Ø 4,7, Schlitzhälften 0,9 mm) war zu fein und ließ sich nicht
sauber drucken. Der neue ist für TPU bemessen:

- **Niet:** Kopf Ø 10 × 1,2, Schaft Ø 5,2, Widerhaken Ø 6,2 mit 2 mm Schlitz
  und 1,4 mm langer Einführschräge. Jede Wand ist mindestens 1,6 mm dick.
  Der Widerhaken greift pro Seite 0,35 mm und kann 1 mm einfedern. Mit
  Ø 6,5 (0,5 mm Griff) passte er, ging aber zu stramm hinein. Gedruckt wird er mit dem Kopf nach unten,
  vier Stück zusammen.
- **Löcher:** Öse und Aufnahme haben Ø 5,5 mm, die Öse eine 0,5-mm-Senkung
  für die Fase am Kopf.
- **Ösen:** Ø 12, jetzt 6,5 mm vor der Platinenkante (Mikrofon 13,5 mm von
  der Mitte, SPS30 30 mm), damit der größere Kopf die Endanschläge nicht
  berührt. Die Halter selbst bleiben gleich.
- **Aufnahme:** Sackloch mit 1,6 mm Hals und 45°-Decke, ohne Stützen
  druckbar. Der Widerhaken zieht den Kopf leicht an.

## Siebring

Die zwei runden Lüftungsöffnungen haben ein Gitter (Ø 20 × 0,3) in einem
TPU-Ring, Form wie R7 `mesh_bezel`. Der Ring sitzt in einem Loch mit
Ø 18,4 mm in der 2,4 mm dicken senkrechten Wand und rastet innen in einer
45°-Senkung ein. Das Loch hat oben ein 45°-Dach bis r 13, deshalb ist der
äußere Kragen Ø 28 statt Ø 24. `Sieb_Wandprobe` ist dieses Wandstück mit
einem Streifen Boden, Lochmitte 14,5 mm über der Bodenaußenseite wie in R7.

## Für R8 entfallen

- **Antennendichtung (`antenna_bulkhead_seal`):** Die N-Buchse bringt ihren
  eigenen Dichtring mit. Das Gehäuse braucht dort nur eine ebene Dichtfläche.
- **Mikrofon-Dichtring (`microphone_acoustic_gasket`):** Der harte TPU-Ring
  (Ø 7/3,4 × 2) beruhte auf der groben Fusion-Hülle. Er liegt lose im
  Halterfenster, sitzt halb auf dem Mikrofongehäuse und lässt sich nicht
  zusammendrücken. Für R8 wird die Schallführung neu geplant, sobald die
  echte Platine vermessen ist.

## SPS30

Grundplatte und vier liegend gedruckte Clips im Schwalbenschwanz.

## LTR-Führung

R7-Schienen ohne Gehäuse, aufrecht gedruckt. Der Riegel ist eine rund 4 mm
lange, beidseitig aufliegende Brücke.

```sh
python build.py /pfad/zum/R7-paket /pfad/ausgabe
```

Das Skript prüft in `checks.json`:

- freie Überhänge je Schicht
- Kollisionen
- Platinenhalt mit der dünnsten Platine: frei im Sitz, gefangen beim Anheben
  um 0,3 mm
- Einschubweg und Raste der LTR-Kassette

Federkraft und Passung zeigt erst der Druck.
