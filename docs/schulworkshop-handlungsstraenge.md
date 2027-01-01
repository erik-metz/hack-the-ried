# Tagesworkshop an der Schule: Was machen die, die keinen Sensor bauen?

Stand: 1. Januar 2027, dritte Fassung nach Rückmeldung. **Ideen zum Auswählen, noch nicht erprobt.**
Für eine normale Klasse: 20–30 Jugendliche, etwa 16 Jahre, ein ganzer Schultag.

Die Boxen bleiben nicht an der Schule. Standortsuche ist deshalb kein Thema.

## 1. Der Tag in einem Satz

**Nach einer Stunde die erste Messung, morgens noch graue Kisten, nachmittags eine Show:** mit fünf lackierten Einzelstücken, eigenem Film, eigenem Sound und Spielen, bei denen die Sensoren live mitmachen.

| Crew | Macht | Am Ende gibt es |
| --- | --- | --- |
| **Bau-Crew** | Löten, schrauben, Programm aufspielen | Fünf Sensorboxen |
| **Lack-Werkstatt** | Sprühen, Schablonen, Pinsel, Lackstifte | Fünf Boxen, die keiner mehr grau nennt |
| **Film-Crew** | Drehen, interviewen, schneiden | Ein Kurzfilm und ein Pannen-Clip |
| **Show-Crew** | Spiele mit dem Sensor erfinden, moderieren | Eine Live-Show mit der ganzen Klasse |
| **Sound-Crew** | Beat aus Werkstattgeräuschen, vielleicht Rap | Der Track für Film und Show |
| **Merch-Crew** | Sticker, Beutel, Shirts bedrucken | Jede Person nimmt etwas mit |
| **Waffel-Labor** | Backen und dabei Luft messen | Waffeln und die wohl leckerste Messkurve |

**Meine Empfehlung für das erste Mal:** Bau, Lack, Film und Show. Ab etwa 25 Personen kommt Sound dazu. Merch und Waffeln sind die Extras.

## 2. Der Start: nach einer Stunde die erste echte Messung

Bevor es Crews, Lack und Gehäuse gibt, misst die ganze Klasse schon live. Nötig sind nur ein RAK3112, ein CO₂-Sensor, vier Steckkabel und ein Laptop. **Die Frage: Müssen wir lüften?**

Die Klasse teilt sich in **fünf gemischte Gruppen** mit 4–6 Personen. Jede Gruppe hat ein eigenes Set. So gibt es fünf Messpunkte im Raum: Fenster, Tür, Mitte, hinten, Lehrerpult.

| Zeit | Was passiert |
| --- | --- |
| 8:00–8:10 | Begrüßung. Alle schreiben einen Tipp auf: Wie viel CO₂ ist gerade im Raum? |
| 8:10–8:25 | **Theorie in 15 Minuten:** Was ist CO₂? Wie misst der Sensor? Was macht der kleine Computer? Was ist Firmware? Immer mit dem Teil in der Hand. |
| 8:25–8:45 | Vier Kabel stecken, zu zweit prüfen, Programm aufspielen |
| 8:45–8:55 | Alle Sensoren liegen zuerst nebeneinander. Zeigen sie das Gleiche? Dann verteilen und messen. Fünf Werte an die Tafel. |
| 8:55–9:05 | **Fenster auf!** Welche Gruppe sieht den Wert zuerst fallen? Wer lag mit dem Tipp am nächsten? |

**So wird gesteckt** (Farben wie in der Aufbauanleitung, immer den Aufdruck lesen):

| CO₂-Sensor SCD41 | RAK3112 |
| --- | --- |
| VCC | 3V3 |
| GND | GND |
| SDA | GPIO14 |
| SCL | GPIO13 |

Erst stecken und prüfen, dann die kleine Antenne anklicken, zuletzt USB an den Laptop. Beim Umstecken immer USB ab.

**Was die Zahl bedeutet:** Das Umweltbundesamt nennt bis 1000 ppm unbedenklich, 1000–2000 ppm auffällig und über 2000 ppm inakzeptabel. Ab 1000 ppm heißt es also: lüften. ([Quelle](https://www.umweltbundesamt.de/richtig-lueften-in-schulen)) CO₂ zeigt verbrauchte Luft an, aber keine Viren oder Schadstoffe. Die Sensoren können etwas voneinander abweichen.

**Passt das zur Technik?** Nach dem Programmcode ja: Die Firmware v15 läuft auch, wenn nur der CO₂-Sensor dransteckt. Sie zeigt etwa alle fünf Sekunden einen Wert am Laptop. Ohne TTN-Schlüssel funkt sie nicht, misst aber trotzdem. TTN kommt erst später am Tag. Mit echten Teilen haben wir diesen Start noch nicht ausprobiert.

**Vorher vorbereiten:** An fünf RAKs und fünf CO₂-Sensoren sind die Stiftleisten schon angelötet. Die Firmware ist auf fünf Laptops vorab einmal kompiliert. Ein sechstes Set liegt als Reserve bereit.

**Warum das gut ist:**

- Alle haben nach einer Stunde ein Erfolgserlebnis, auch wer später nicht baut.
- Jede Gruppe hat ein Gerät programmiert. Beim Bauen ist damit schon ein Teil geschafft.
- Dieselben Teile wandern später in die Boxen. Nichts ist nur Übung.
- Geht später am Gehäuse etwas schief, gab es trotzdem eine echte Messung.
- Ein Set misst bis zur Pause weiter. Dann sieht man die Kurve einer ganzen Stunde Unterricht.

**Statt einer ganzen Stunde Theorie:** lieber diese 15 Minuten und danach sofort messen. Die restliche Theorie kommt dann, wenn jemand fragt. Der Start taugt auch als Kern für die andere Schule mit nur zwei Stunden.

## 3. Die Crews

### Lack-Werkstatt: „Pimp die Box“

**Für:** Leute, die zeichnen, sprayen, basteln oder Style haben. **Größe:** 4–6.

Der Deckel ist etwa 17 × 20 cm groß, fast glatt und wird erst ganz zum Schluss aufgeschraubt. Er ist die Leinwand. Während die Bau-Crew lötet, wird lackiert.

**So läuft es:**

1. **Auftrag holen (20 min).** Jede Box hat zwei „Kunden“, nämlich ihr Bau-Duo. Was passt zu ihnen? Graffiti, Retro-Konsole, Fußball, Anime, Ried mit Störchen und Spargel, Glitch, Tattoo-Style, ganz minimal?
2. **Entwurf (30 min).** Auf Papier in Originalgröße. Schablone aus Folie oder Karton schneiden.
3. **Probe (20 min).** Auf einem Fehldruck testen: Hält die Farbe? Läuft sie?
4. **Lackieren (Block 1 und 2).** Leicht anschleifen, abwischen, Haftgrund, dünne Schichten. Erst Fläche, dann Schablone, dann Details mit Pinsel und Lackstift.
5. **Finish (Block 3).** Trocknen, Details, den vertieften Schriftzug „HackTheRied“ farbig ausmalen, Name der Box drauf.
6. **Enthüllung.** Die Boxen stehen in der Show unter Tüchern.

**Mitbringen:** wasserbasierter Acryl-Sprühlack, Haftgrund für Kunststoff, Acrylfarben, Lackstifte, feines Schleifpapier, Malerkrepp, Folie, Cutter mit Unterlage, Handschuhe, Masken, alte Shirts, Pappkartons als Sprühkabine, **5–8 Ersatzdeckel oder Fehldrucke** zum Üben.
**Betreuung:** eine Person, die beim Sprühen immer dabei ist.

**Was die Technik verlangt:**

- Erst lackieren, dann montieren. **Nie in der Nähe der Sensoren sprühen.** Zwei davon messen Gase und können durch Lösemittel gestört werden.
- Nur außen lackieren. Dichtfläche unten am Deckel und Schraublöcher abkleben.
- Am Gehäuse frei lassen: UV-Fenster oben, weiße Mikrofon-Membran links, Lüftungslöcher unten, Gewinde der Antenne. Die Seiten lieber mit Pinsel oder Lackstift gestalten.
- Große Flächen besser hell. Dunkle Boxen werden in der Sonne heißer und können die Temperatur verfälschen.
- Keine Metallic-Farben auf dem Gehäuse und nichts auf die Antenne.
- Gesprüht wird nur draußen oder in einem dafür geeigneten Raum. Bei Regen oder Kälte: Pinsel, Schwämmchen und Lackstifte.
- Trockenzeit steht auf der Dose. Ist ein Deckel nicht trocken, kommt er später drauf. Haftung und Trockenzeit vorher an einem PETG-Druck testen.

### Film-Crew: „Ein Tag in 60 Sekunden“

**Für:** Leute, die gern filmen, schneiden, fragen oder vor der Kamera stehen. **Größe:** 3–5.

**Such dir ein Format aus:**

- **Kinotrailer:** Dunkle Stimme: „Fünf Kisten. Ein Lötkolben. Keine Ahnung.“ Der Workshop als Actionfilm.
- **Eine Frage, zehn Leute:** zum Beispiel „Was hast du heute kaputt gemacht?“ oder „Erklär den Sensor deiner Oma in zehn Sekunden.“
- **Die Box erzählt:** Die Box ist die Hauptfigur und lästert als Stimme aus dem Off über alle.
- **Vorher / Nachher:** Ein harter Schnitt von der grauen Kiste zur lackierten Box, genau auf den Beat.
- **Stop-Motion:** 60 Teile bauen sich von selbst zusammen.
- **Pannen-Reel:** schiefe Lötstellen, Farbnasen, Versprecher. Nur wenn die Gezeigten es auch lustig finden.

**So läuft es:**

1. **Block 1:** Format wählen, sechs Bilder skizzieren, Test drehen. Sofort mit Zeitraffer und Vorher-Bildern anfangen.
2. **Block 2:** Interviews und die guten Momente: erster Lötpunkt, erster Sprühstoß, erster Messwert.
3. **Block 3:** Um 13:00 Uhr ist Drehschluss. Schneiden, Text, Sound, den Gezeigten vorspielen.

**Mitbringen:** zwei Schul- oder Projekthandys, Stativ, Ansteckmikro, Licht, Laptop oder Tablet mit Schnitt-App.
**Betreuung:** eine Person. Regeln für Aufnahmen stehen in Abschnitt 6.

### Show-Crew: „Schlag den Sensor“

**Für:** Leute, die gern zocken, quatschen, wetten und Quatsch erfinden. **Größe:** 3–5.

Die Crew bekommt eine **fertige Demo-Box am Laptop**. Gibt es keine, reicht das Reserve-Set vom Start für alle CO₂-Spiele. Sie findet heraus, was der Sensor kann, und baut daraus Spiele für die ganze Klasse. Der aktuelle Firmware-Stand zeigt Messwerte über USB direkt am Laptop an. Man muss also nicht auf den Funk warten.

**Ideen für Spiele:**

- **CO₂-Battle:** Zwei Teams atmen nacheinander in die Nähe der Box. Wer bringt den Wert in einer Minute höher? Dazwischen lüften.
- **Applaus-o-Meter:** Der lauteste Klatscher gewinnt. Damit wählt die Klasse auch die schönste Box.
- **Leise wie Ninja:** Ein Team muss Bonbons auspacken, ohne dass der Schallwert springt.
- **Schnüffelnase:** Orangenschale, Kaffee, Zwiebel. Reagiert der Gassensor? Erst tippen, dann messen.
- **Staubteufel:** Turnmatte, Tafelschwamm oder Pulli ausschütteln. Was macht am meisten Feinstaub?
- **Mensch gegen Maschine:** Alle schätzen Temperatur und Luftfeuchte. Wer ist näher dran?
- **Wahr oder Quatsch:** Drei Behauptungen über Technik und Luft, eine ist erfunden.

**So läuft es:** In Block 1 alles ausprobieren. In Block 2 drei Spiele auswählen, Regeln schreiben und an Leuten testen. In Block 3 Ablauf, Moderation, Punkte und Bühne. Die Crew führt durch die ganze Abschluss-Show.

**Mitbringen:** Demo-Box mit Antenne, Laptop, Beamer, Alltagsdinge, Klebeband, Stoppuhr, kleine Preise.
**Betreuung:** eine Person, die die Demo-Box kennt.
**Grenzen:** Kein Deo, Feuerzeuggas oder Lösemittel an den Sensor. Kein Atemanhalten und keine Mutproben. Gerüche nur mit Blick auf Allergien. Die Spiele sind Unterhaltung, keine exakten Messungen.
**Vorher testen:** welche Werte schnell genug reagieren und ob man sie am Beamer gut sieht. Eventuell braucht es eine einfache große Anzeige. Die gibt es noch nicht.

### Sound-Crew: „Der Lötkolben-Beat“

**Für:** Leute, die Musik machen, rappen, beatboxen oder gern am Sound schrauben. **Größe:** 3–4.

Alles in der Werkstatt klingt: Schrauben im Becher, Klicks beim Einrasten, Sprühdose schütteln, Klebeband, Zange. Die Crew nimmt diese Geräusche auf und baut daraus einen Beat. Wer will, schreibt acht Zeilen Rap über das Ried oder über den Tag.

1. **Block 1:** 20 Geräusche sammeln, die besten acht auswählen.
2. **Block 2:** Beat bauen. Um 11:30 Uhr bekommt die Film-Crew eine erste Fassung.
3. **Block 3:** Fertig mischen. Dazu kurze Jingles für die Show: Start, Gewonnen, Verloren.

**Mitbringen:** Aufnahmegerät oder Handy, Laptop oder Tablet mit Musikprogramm ohne Kontozwang, Kopfhörer, Lautsprecher.
**Betreuung:** teilt sich eine Person mit der Film-Crew, wenn die Räume nebeneinander liegen.
**Bonus:** Der Film hat eigene Musik. Fremde Songs braucht er nicht.

### Merch-Crew: „Drop des Tages“ (Extra)

**Für:** Leute, die Mode, Logos oder Basteln mögen. **Größe:** 3–5.

Ein Motiv für alle entwerfen und vervielfältigen: Schablonendruck auf Beutel oder mitgebrachte Shirts, selbst geschnittene Stempel, Sticker oder Buttons. Sehr limitiert, genau ein Stück pro Person. Jedes bekommt eine Nummer.

**Mitbringen:** Stoffbeutel, Textilfarbe, Schwämme, Folie, Bügeleisen, Stickerpapier. Button-Maschine oder Schneideplotter, falls jemand sie leihen kann.
**Betreuung:** zusammen mit der Lack-Werkstatt möglich, aber nicht dieselbe Person, solange gesprüht wird.
Die [Logos und Farben](https://www.hack-the-ried.de/branding) gibt es schon. Besser wird es mit einem eigenen Motiv der Klasse.

### Waffel-Labor: „Feinstaub mit Puderzucker“ (Extra)

**Für:** Leute, die gern kochen, und alle, die danach Hunger haben. **Größe:** 3–4.

Die Crew backt Waffeln für alle. Mit etwas Abstand steht eine Demo-Box und misst mit. Was passiert mit Feinstaub, Feuchte und CO₂? Ist die zweite Waffel schlimmer als die erste? Was bringt ein offenes Fenster? Vorher gibt jede Person einen Tipp ab, am Ende gibt es die Kurve und Waffeln.

**Mitbringen:** Waffeleisen, Zutaten mit Liste der Allergene, Demo-Box, Laptop.
**Betreuung:** eine Person. Die Schule muss Küche, Hygiene, Stromkreis und Rauchmelder klären.
Eine zweite Demo-Box ist nötig, wenn die Show-Crew gleichzeitig arbeitet.

### Noch mehr Ideen, falls etwas davon besser passt

- **Riesen-Banner:** Ein großes Graffiti auf Stoff oder Holzplatten für den Hackathon im KAMÜ.
- **Comic:** Die Box als Superheldin gegen den Feinstaub, vier Bilder, für alle kopiert.
- **Escape-Koffer:** Eine kleine Rätselkiste, die nur aufgeht, wenn man Messwerte richtig liest. Die Klasse spielt sie am Ende.
- **Mini-Game:** In Scratch ein Spiel bauen, in dem man Staubteilchen ausweicht.

## 4. Wie alles zusammenhängt

- **Lack** macht aus jeder Box ein Einzelstück. Die **Bau-Crew** ist der Kunde und schraubt den Deckel am Ende vor allen auf.
- **Sound** liefert die Musik für **Film** und **Show**.
- **Film** zeigt die Arbeit aller Crews. Jede Crew liefert mindestens eine gute Szene.
- **Show** bringt alles auf die Bühne. Mit ihren Spielen zeigen die neuen Boxen auch gleich, dass die Sensoren wirken.
- **Werkstatt-Runde** um 11:40 Uhr: Alle laufen einmal durch alle Crews. Jede Crew zeigt zwei Minuten etwas und lässt andere kurz ran: ein Sprühstoß auf Karton, ein Geräusch, ein Klick-Bauteil, ein Spieltest.

### Die Abschluss-Show (40 Minuten)

1. Intro mit eigenem Beat und Moderation (3 min)
2. Filmpremiere (4 min)
3. Die fünf Boxen werden enthüllt. Bau-Duo und Lack-Crew sagen je einen Satz dazu (10 min)
4. „Schlag den Sensor“: drei Spiele gegen die Klasse (15 min)
5. Applaus-o-Meter: Welche Box holt den Publikumspreis? (4 min)
6. Merch oder Waffeln, falls gewählt. Gemeinsames Foto der Boxen (4 min)

Funkt eine neue Box noch nicht, läuft die Show mit der Demo-Box. Auf die Bühne muss nur, wer will. Licht, Ton, Punkte und Requisiten brauchen auch Leute.

## 5. Einteilung und Tagesplan

| Klasse | Bau | Lack | Film | Show | Sound |
| --- | ---: | ---: | ---: | ---: | ---: |
| **20** | 10 | 4 | 3 | 3 | – |
| **25** | 10 | 5 | 4 | 3 | 3 |
| **30** | 10 | 6 | 5 | 5 | 4 |

Merch oder Waffel-Labor ersetzen eine andere Crew oder kommen bei 30 Personen dazu. Dann werden Lack, Film und Show je eine Person kleiner.

**Wählen:** Etwa eine Woche vorher nennt jede Person zwei Wünsche. Sind zu viele bei einer Crew, entscheidet das Los. Freundesgruppen dürfen zusammenbleiben, wenn Platz ist.
**Wechseln:** Nach der Mittagspause, eins zu eins. An jeder Box bleibt mindestens eine Person vom Morgen. Neue Leute werden erst an Lötkolben oder Sprühdose eingewiesen.

| Zeit | Bau-Crew | Andere Crews |
| --- | --- | --- |
| 8:00–9:05 | **Alle:** Erste Messung in fünf Gruppen. Müssen wir lüften? | |
| 9:05–10:00 | Üben und löten | Ideen, Entwürfe, erste Aufnahmen, erste Farbe |
| 10:00–10:20 | **Pause** | |
| 10:20–11:40 | Fertig löten, Gehäuse, Sensoren | Lackieren, drehen, Spiele testen, Beat bauen |
| 11:40–12:00 | **Alle:** Werkstatt-Runde | |
| 12:00–12:45 | **Mittagspause** | |
| 12:45–14:00 | Kabel, TTN, Test | Finish, Schnitt, Showprobe |
| 14:00–14:20 | **Pause und Bühne aufbauen** | |
| 14:20–15:00 | **Alle:** Abschluss-Show | |
| 15:00–15:15 | **Alle:** Aufräumen | |

Die Zeiten passen für alle drei Klassengrößen. Die echten Pausen gibt die Schule vor.

**Erwachsene:** zwei beim Löten, eine beim Lack, eine bei Film und Sound, eine bei der Show. Das sind **fünf**. Merch oder Waffeln brauchen eine weitere Person.

**Knackpunkt Bauzeit:** Nach dem gemeinsamen Start bleiben rund dreieinhalb Stunden zum Bauen, mit TTN. Dafür sind RAK und CO₂-Sensor schon gelötet und das Programm ist einmal aufgespielt. Das ist nicht erprobt. Vorher einmal mit zwei Anfänger/innen und Stoppuhr bauen. Notfalls Muttern schon vorher einschmelzen und TTN nur an einer Box zusammen machen.

**Sicherheit:** Die Schule prüft vorab Löten, Sprühen, Cutter und gegebenenfalls Küche und legt die Aufsicht fest.

## 6. Filmen: kurz und klar

Arbeitsvorschlag, **keine Rechtsberatung**. Die Schule muss ihn bestätigen.

1. **Zettel vorher.** Bei 14- bis 17-Jährigen unterschreiben laut Kultusministerium als Orientierung Eltern **und** Jugendliche. Getrennt ankreuzen: Aufnahme, Zeigen in der Klasse, Website, jeder genannte Social-Media-Kanal. Kein Zettel heißt Nein. ([Quelle](https://kultus.hessen.de/digitalisierung/datenschutz-an-schulen/datenschutzrechtliche-begriffe/einwilligung))
2. **Vor jeder Aufnahme fragen.** „Stopp“ gilt sofort, dann wird gelöscht.
3. **Wer nicht ins Bild will, kann trotzdem alles mitmachen,** auch in der Film-Crew. Hände, Boxen, Farbe und Stop-Motion sehen sowieso gut aus. Niemand wird dafür markiert oder nach Gründen gefragt.
4. **Pausen sind drehfrei.** Keine Adressen, Klassenlisten oder TTN-Schlüssel im Bild.
5. **Zwei Fassungen:** In der Show läuft der Film mit allen, die dafür zugestimmt haben. Online kommen nur Personen vor, die auch dazu Ja gesagt haben.
6. **Nichts geht am selben Tag online.** Die Gezeigten sehen ihre Stelle. Danach gibt die Schule schriftlich frei. Wer später Nein sagt, wird herausgenommen. Kopien bei anderen lassen sich aber nicht sicher zurückholen.
7. **Geräte:** Am besten Schul- oder Projektgeräte. Private Handys sind für schulische Zwecke möglich, wenn die Lehrkraft es ausdrücklich erlaubt. ([Quelle](https://kultus.hessen.de/smartphone-schutzzonen)) Nichts über private Konten posten.
8. **Kanal:** Gedacht ist ein Hochformat-Clip für Instagram, TikTok oder YouTube. Einen Kanal von HackTheRied habe ich nicht gefunden. Gibt es keinen, passt ein Kanal der Schule oder des KAMÜ, wenn beide zustimmen.

**Bestätigen müssen:** Schulleitung (Kanal, Freigabe, Schulname), Datenschutzbeauftragte Person der Schule oder Schulamt (Einwilligungstext, Speicherort, Löschfrist). Unsere eigene Datenschutzerklärung nennt noch keine Filmaufnahmen und müsste vorher ergänzt werden.

## 7. Was du entscheiden müsstest

1. Welche Crews gefallen dir? Mein Vorschlag: Bau, Lack, Film, Show, dazu Sound ab etwa 25 Personen.
2. Haben wir sechs RAKs, sechs CO₂-Sensoren und fünf Laptops für den Start? Gibt es dazu eine fertige Demo-Box?
3. Können wir 5–8 Übungsdeckel drucken und den Lack an einem davon testen?
4. Wer aus dem Team kann was: sprayen, schneiden, Musik, moderieren? Kennst du jemanden aus dem KAMÜ, der einen Crew-Platz betreut?
5. Zehn Leute bauen fünf Boxen. Wer darf sie mitnehmen: Los, Duo teilt sich eine, oder geht eine an den Publikumspreis?
6. Auf welchem Kanal soll der Film laufen?

**An die Schule:** Wo darf gesprüht werden? Welche Räume, Geräte und Erwachsenen gibt es? Wer gibt Filme frei? Gibt es Allergien oder anderes, das wir wissen müssen?

Nach deiner Auswahl kommen Einkaufsliste und je Crew eine Auftragskarte.
