# Halterproben für alle Sensorplatinen

Diese Proben ersetzen die R7-Halter. Deren Rastnasen hatten waagerechte
Unterseiten. Beim SPS30 war der Federarm außerdem mit dem Befestigungsring
verschmolzen und konnte nicht federn.

## Teststand für R8

| Halter | Stand |
| --- | --- |
| RAK: gemeinsamer Haltertyp mit Ø-12-Ösen (früher RayDIY-Probe, [raydiy-trials](../raydiy-trials/README.md)) | passt (V6), ohne Stiftleisten geprüft; Fassung mit Platz für Stiftleisten noch nicht gedruckt |
| SPS30 (Grundplatte + 4 Clips) | passt, für R8 übernehmen |
| N-Panel-Probe | passt |
| TPU-Niet (groß), Dichtungen, Kabelverschraubung, Siebring | passt (V5/V6) |
| Quarzglas-Fenster (verschraubt) mit LTR im Schraubring | passt (V5, kleines Gewinde) |
| Alle Platinenhalter mit Ø-12-Ösen auf Nietsockeln | passt (V6) |
| Mikrofon, LTR-Kassette und -Führung, SCD41 | passt (V3); LTR in R8 im Quarz-Schraubring |
| SHT41/SGP41 (gleiche Platine, ein Halter) | passt (V6-Nachdruck: gedreht, nur Randauflage) |
| BME688 | passt (V4) |
| INA226 | passt (V6-Nachdruck: gedreht, Quersteg) |
| Busplatine (Lochraster, ca. 33 × 24 × 1,5) | kein Halter: Tasche im R8-Gehäuse, eingeklebt |
| Mikrofon-Schallweg | kein eigenes Teil: Halter liegt direkt an der Wand, Schallöffnung zur Wand, Loch in der Wand |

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
| SHT41, SGP41 | 13 × 10,5 (Stiftleiste an der Stirnseite) | 0,75–1,45 |
| BME688 | 18,5 (Stiftleiste → Sensorlasche) × 16,5 | 1,35–2,05 |
| SCD41 | 13,7 × 21,5 | 1,25–1,95 |
| INA226 | 21 × 20,2 (Stiftleiste an der Stirnseite) | 1,25–1,95 |

Die Maße stammen aus der Fusion-Referenz, der Mikrofondurchmesser ist
gemessen. Bei SHT41, SGP41, SCD41 und LTR390 hat der Druck sie bestätigt.

### BME688, SHT41 und INA226

- **BME688:** Die Federarme laufen von der Stiftleiste zur Sensorlasche. Die
  Ecken neben der Lasche sind ausgeklinkt, deshalb sitzt der Anschlag dort
  mittig an der Lasche. Die TPU-Öse liegt 0,5 mm vor der Lasche.
- **Freistellung BME688:** Auflagering und Boden sind an beiden Stirnseiten
  offen. Die Platine liegt nur an den Längskanten auf, die Lötstellen hängen frei.
- **Stiftleiste SHT41 und INA226 (Testdruck V6):** Die Stiftleiste lag an einer
  Kante mit Federarm. Ihre Lötstellen saßen auf dem Auflagering, und der
  Kunststoff der Leiste war der Rastnase im Weg, deshalb rastete die Platine
  dort nicht ein. Beide Halter sind jetzt um 90° gedreht: Die Arme laufen zur
  Stiftleiste hin, die Leiste liegt an der Stirnseite (+X). Darunter sind
  Auflage und Boden auf 3,4 mm Breite offen, sodass Lötstellen und Stiftenden
  bis zum Gehäuseboden frei hängen (2,4 mm). Die Endanschläge sitzen an den
  Ecken neben der Leiste.
- **SHT41, zweiter Druck:** Auf der Unterseite sitzen Bauteile; sie lagen auf
  den Bodenzungen neben dem Fenster. Jetzt ist unter der Platine gar nichts
  mehr: Sie liegt nur auf 0,4 mm breiten Leisten am Fuß der Federarme (bis
  vor den Stiftleisten-Schlitz) und wird von den Nasen niedergehalten.
  Bauteile bis 2 mm Höhe, ab 0,5 mm vom Rand, hängen frei.
- **INA226:** Die Adress-Lötbrücke liegt nach dem Drehen unter der Mitte der
  Arm-Kanten, deshalb ist die Auflage dort ebenfalls offen. Ein Quersteg direkt
  hinter den Lötstellen der Stiftleiste trägt die Platine, wenn der Stecker
  aufgesteckt wird.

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
- **Waagerechte Löcher** bekommen oben ein 45°-Dach (Tropfenform). Nur das
  Siebloch (Ø 18,4) bleibt rund, der Drucker überbrückt die flache Kuppe.
- **Gewinde (Testdruck V5):** Die 45°-Flanken scheiterten oben im liegenden
  Dom. Die oben gekürzten Zähne liefen dünn aus, die Domwand (1,6 mm) bog
  sich auf, und der Ring rutschte durch. Neu:
  - 1,5 mm Steigung, 0,9 mm tief, unsymmetrisch, sechs Gänge. Die Flanke,
    die beim stehend gedruckten Gegenstück (Ring, Kappe) zum Bett zeigt,
    steht 52° zur Achse (38° zum Bett). Jede Flanke im liegenden Dom steht
    im Druck 52° oder steiler.
  - An der Decke des liegenden Doms (±20° um oben) fehlen die Zähne, dort
    hängen sie frei und lassen sich nicht drucken. Der Kreis des
    Gewindegrunds läuft oben weiter, der Drucker überbrückt ihn wie jedes
    runde Loch. Die Zähne enden bei ±20° stumpf auf radialen Flächen, die
    nach oben schauen, nicht in dünnen Spitzen. Es greifen
    also 320° von 360°, bei 6 Gängen etwa so viel wie 5,3 volle Gänge.
  - Kabel (Achse waagerecht): Kappe 52°/70°, der Dom spiegelbildlich.
  - Quarz (Achse fällt nach innen 5°): Die +z-Flanke im Dom würde im Druck
    um diese Neigung flacher. Dieses Flankenpaar trägt aber nicht, denn die
    Dichtungen drücken den Ring nach innen. Es braucht nur Spiel: Ring 52°,
    Dom 70° (im Druck 65°). Das ginge bis etwa 18° Dachneigung. Das tragende Paar steht auf beiden Seiten 70°, das
    drückt den Dom auch weniger auseinander.
  - Die Domwand um das Gewinde ist 3 mm (Kabel) bzw. 3,5 mm (Quarz) dick.
- **Niet-Aufnahmen:** Die Sensorhalter sitzen auf Sockeln am Boden, dafür
  ist `Niet_Aufnahme` richtig ausgerichtet. Der Mikrofonhalter hängt an
  einer Seitenwand, dafür gibt es `Niet_Wandaufnahme`: Hals und Hinterschnitt
  als Tropfen, das Polster mit einer 45°-Schräge zur Wand.
- **Quarzglas** sitzt oben im Dach. In Version 8 fällt das Dach 5° nach
  vorn ab: Das Wasser läuft ab, und das UV-Fenster schaut fast senkrecht in
  den Himmel. Im Gehäusedruck steht diese Wand deshalb 5° schräg, die
  Domachse fällt nach innen. In Version 7 lag das Fenster in der
  35,5°-Schräge und schaute 54,5° von der Senkrechten weg, eher nach vorn
  als in den Himmel. Dort ließe sich der Gewindedom auch nicht ohne Stützen
  drucken.

## Kabelverschraubung

Die gedruckte TPU-Kabeldurchführung ließ sich nicht durch das Wandloch
drücken, weil das harte TPU nicht nachgibt. Jetzt trägt die Wand selbst das
Gewinde. Außer der Wand gibt es nur zwei Teile, beide werden von Hand ohne
Werkzeug montiert.

- **Wand (PETG):** Innen steht ein waagerechter Gewindedom (Ø 21,5, ragt
  19,9 mm ins Gehäuse) auf dem Boden, Achse 12,5 mm über der Bodenaußenseite.
  Das Innengewinde hat sechs Gänge (9 mm), siehe Gewinde oben. Danach
  folgen ein Auslaufkegel mit 60° zur Achse, eine Tropfenbohrung mit Ø 8,2
  und ein 45°-Sitz für die Hülse.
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
- **Gewinde kaum größer als das Glas:** Die Zahnspitzen im Dom (Ø 20,9)
  zentrieren Dichtung (Ø 20,3), Glas (Ø 20) und Dichtung. Der Stapel liegt
  0,6 mm in der Wand vertieft direkt im Gewinde, es gibt keine Tasche und
  keinen Rand. Der Ring (außen Ø 22,2) drückt mit seiner flachen Stirn
  immer auf die obere Dichtung und kann nirgends anders aufsitzen. Das
  Domgewinde läuft von der Wand an, die sechs Gänge des Rings greifen alle
  über dem Stapel.
- **Verlauf:** Version 5 hatte eine Tasche mit Rand als Anschlag. Wäre sie
  etwas zu tief gedruckt, säße der Ring auf dem Rand statt auf den
  Dichtungen. Der Topf-Ring danach brauchte ein Gewinde mit Ø 26, darin
  lagen Glas und Dichtungen lose.
- **Gewinde:** Sechs Gänge (9 mm), 0,25 mm Spiel pro Seite radial und
  0,2 mm pro Flanke axial wie bei der Kabelverschraubung (Version 5 hatte
  nur 0,08/0,14 mm und hakte nach drei Gängen), Domwand 3,5 mm
  (Dom Ø 29,7), Flanken siehe oben. Dom und Ring drucken sich ohne
  Stützen.
- **Werkzeuglos:** Über dem Gewinde sitzt ein Griffrad (Ø 34, neun
  Fingermulden). Es weitet sich unter 45° aus dem Gewindekern und bleibt
  1,5 mm über dem Dom. Gedruckt wird der Ring auf seiner Druckfläche.
- **Kein Anschlag:** Der Ring wird von Hand angezogen, bis er fest sitzt.
  Die Prüfungen rechnen mit 0,4 mm Zusammendrücken der Dichtungen.
- **LTR390 im Ring:** Die Kassette und die Führung aus R7 passen hinter dem
  Dom nicht mehr. Der Chip läge mitten im Dom. Deshalb trägt der Ring die
  Platine selbst:
  - Die Platine liegt mit der Sensorseite zum Glas in einer Tasche oben im
    Ring. Der UV-Chip (7 mm aus der Plattenmitte) sitzt auf der Achse, 15,5 mm
    hinter der Außenfläche.
  - Die Bohrung ist erst gerade (Ø 17), dann ein 45°-Kegel. Der Chip sieht
    die Öffnung unter ±30°, und
    der Ring ragt nicht in diesen Kegel.
  - Unter der Platine bleiben 1,5 mm frei für Bauteile und die Lötstellen der
    Stiftleiste. Sie liegt nur an den Längskanten und am Chipende auf.
  - Das Stiftleistenende ragt durch einen Schlitz im Griffrad nach außen.
    Stecker und Kabel gehen nach hinten ins Gehäuse und sind frei
    (geprüft mit 2,6 × 14 × 20 mm für Stiftleiste und Stecker).
  - Zwei aufrechte Federarme mit 45°-Rastnasen halten die Längskanten. Sie
    wachsen aus dem Innenkegel und ragen nicht in ihn hinein. Sie sitzen
    etwas neben der Achse (x −6 bis −1), etwa 5,8 mm federnd und 1 mm dick.
    Die Nase greift 0,6 mm über, die Dehnung liegt bei etwa 2,2 %.
    Die Taschenwand am Chipende ist der Anschlag.
  - **Einbau:** Ring festdrehen, Platine einrasten, Stecker aufstecken. Zum
    Ausbau zuerst den Stecker abziehen. Beim Abziehen die Platine festhalten,
    sie wird nur von den Rastnasen gehalten.
  - Wohin der Schlitz zeigt, hängt davon ab, wo der Ring anschlägt. In R8
    wird die Gewindephase so gelegt, dass der Stecker zur Kabelseite zeigt.
- **Platz in R8:** Innen braucht das Griffrad Ø 34 frei und Raum für zwei
  Finger. Es reicht 21,4 mm tief ins Gehäuse.
- **Lage in Version 8:** Oben im Dach, das 5° nach vorn abfällt. Weil die
  Wand im Druck 5° schräg steht, gilt für die Probe:
  - Die Domflanken stehen im Druck 65° und 75°, an der Decke fehlen die
    Zähne (siehe oben).
  - Der Dom ist rund. Darunter läuft eine 50°-Stütze zur Wand, die im Druck
    45° steil ist. Die Wand reicht unter der Stütze bis
    zum Bodenstreifen.
  - Die Öffnung ist unten ein Halbkreis (Ø 17), oben ein 45°-Dach, das
    innerhalb der Dichtung bleibt. Außen ist sie 45° angefast und lässt einen
    0,8 mm dünnen Rand stehen.
- **Wasser:** Das Glas liegt hinter der Wand, rund 3 mm unter der
  Außenfläche (die äußere Fase steigt auch an der tiefen Seite an). Bei 5°
  bleibt nach Regen über dem Fenster Wasser stehen, bis es verdunstet. UV
  geht durch wenige Millimeter klares Wasser fast ungehindert; es können
  aber Schmutz- oder Kalkränder bleiben. Ganz bündig ginge es nur mit außen
  eingeklebtem Glas; das Gewinde bleibt aber, weil es werkzeuglos tauschbar
  ist.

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
- **Nietsockel:** Für jeden Halter zwei Bodenaufnahmen im Abstand seiner
  Ösen, verbunden durch einen 2 mm hohen Steg (`Nietsockel/`). Damit wird
  jeder Halter mit seinen zwei Nieten so geprüft, wie er auf dem
  Gehäuseboden sitzt. Der Halter liegt kollisionsfrei auf, die Niete haben
  dieselbe leichte Vorspannung wie in `Niet_Aufnahme`.
- **RAK:** Jetzt der gemeinsame Haltertyp wie bei den anderen Platinen
  (29 × 40 × 1, gedreht): Rastarme an den Längskanten, Endanschläge nur an
  den Ecken, die Mitte der Schmalseiten bleibt für Stecker frei. Ösen
  26,5 mm von der Mitte. Die R7-Referenz `RAK_BASE` liegt kollisionsfrei im
  Halter. Er ersetzt die RayDIY-Grundplatte mit Clips A/B.
- **RAK mit Stiftleisten (Januar 2027):** Die äußere Stiftreihe liegt nur
  1,89 mm vom Rand. Ihre Lötstellen saßen auf Auflage und Boden, und die Nasen
  in der Mitte trafen den Kunststoff der Leiste. Jetzt ist unter beiden
  Stiftreihen alles offen (`pins`), die Nasen sitzen am USB-Ende neben den
  Leisten. Ein Mittelsteg trägt die Platine beim Stecken, 0,2 mm tiefer als die
  Auflage. Die Seite ist mit „USB“ markiert. Geprüft mit Leisten, Steckern und
  2 mm langen Lötstellen auf beiden Seiten: kein Kontakt, mindestens 0,78 mm
  Abstand (vorher 43 mm³ Überschneidung).
- **Aufnahme:** Sackloch mit 1,6 mm Hals und 45°-Decke, ohne Stützen
  druckbar. Der Widerhaken zieht den Kopf leicht an.

## Siebring

Die zwei runden Lüftungsöffnungen haben ein Gitter (Ø 20 × 0,3) in einem
TPU-Ring, Form wie R7 `mesh_bezel`. Der Ring sitzt in einem Loch mit
Ø 18,4 mm in der 2,4 mm dicken senkrechten Wand und rastet innen in einer
45°-Senkung ein. Das Loch ist rund. Das 45°-Dach der vorigen Probe reichte
bis r 13 und schaute unter dem Kragen hervor, das gab ein Loch nach außen.
Der Kragen bleibt Ø 28, der Siebring muss nicht neu gedruckt werden. `Sieb_Wandprobe` ist dieses Wandstück mit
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
