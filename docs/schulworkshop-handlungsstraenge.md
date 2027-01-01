# Tagesworkshop an der Schule: Bauen, Lackieren, Filmen

Stand: 1. Januar 2027, fünfte Fassung: kurz gehalten, mit einer Theoriestunde für alle. **Noch nicht erprobt.**
Für eine normale Klasse: 20–30 Jugendliche, etwa 16 Jahre, ein ganzer Schultag.

## 1. Kurzfassung

1. **Alle zusammen:** Nach einer guten Stunde steht die erste CO₂-Messung. Müssen wir lüften?
2. **Alle zusammen:** eine Schulstunde Theorie. Wie misst der Sensor, was ist ein Datenbus, wie kommt der Wert auf die Karte?
3. **Dann drei Gruppen:** Sensor bauen, Gehäuse lackieren, Film drehen.
4. **Alle zusammen:** Boxen enthüllen, Film schauen, fertig.

Mehr Gruppen gibt es nicht. Jede weitere bräuchte eigenes Material, Vorbereitung und eine erwachsene Person. Lackieren und Filmen kosten wenig und liefern etwas, das wir wirklich brauchen: schöne Boxen und Werbung für das Projekt.

| Gruppe | 20 Personen | 25 Personen | 30 Personen | Erwachsene |
| --- | ---: | ---: | ---: | ---: |
| **Sensor bauen** | 10 | 10 | 10 | 2 |
| **Lack-Werkstatt** | 6 | 10 | 12 | 1 |
| **Film** | 4 | 5 | 8 (zwei Teams) | 1 |

**Vier Erwachsene** reichen nach diesem Plan. Die Schule bestätigt die Aufsicht.

## 2. Der Start: nach einer Stunde die erste echte Messung

Bevor es Crews, Lack und Gehäuse gibt, misst die ganze Klasse schon live. Nötig sind nur ein RAK3112, ein CO₂-Sensor, vier Steckkabel und **ein einziger Laptop**. **Die Frage: Müssen wir lüften?**

Die Klasse teilt sich in **fünf gemischte Gruppen** mit 4–6 Personen. Jede Gruppe hat ein eigenes Set aus RAK und Sensor. Der Laptop wandert von Gruppe zu Gruppe. So gibt es fünf Messpunkte im Raum: Fenster, Tür, Mitte, hinten, Lehrerpult.

| Zeit | Was passiert |
| --- | --- |
| 8:00–8:10 | Begrüßung. Alle schreiben einen Tipp auf: Wie viel CO₂ ist gerade im Raum? |
| 8:10–8:15 | Nur das Nötigste: Das ist der Sensor, das ist der kleine Computer, so steckt man die Kabel. |
| 8:15–8:25 | Vier Kabel stecken, zu zweit prüfen |
| 8:25–8:45 | **Der Laptop geht herum,** etwa vier Minuten je Gruppe: anstecken, Programm aufspielen, Wert ablesen, an die Tafel schreiben |
| 8:45–8:55 | **Fenster auf!** Ein Set bleibt am Laptop, wenn möglich am Beamer. Alle sehen zu, wie der Wert fällt. Wer lag mit dem Tipp am nächsten? |

Während eine Gruppe dran ist, prüfen die anderen ihre Kabel oder geben Tipps für ihren Platz ab. Die fünf Werte entstehen nacheinander. Kleine Unterschiede können also auch an der Zeit liegen.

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

**Vorher vorbereiten:** An fünf RAKs und fünf CO₂-Sensoren sind die Stiftleisten schon angelötet. Die Firmware ohne Schlüssel ist auf dem Laptop vorab einmal kompiliert. Morgens wird sie nur noch hochgeladen. Das normale Build-Skript kompiliert jedes Mal neu und wäre dafür zu langsam. Wir brauchen also einen fertigen Hochlade-Befehl. Die vier Minuten je Gruppe vorher einmal stoppen. Dauert es länger, bespielen wir zwei Sets live und drei vorher.

**Warum das gut ist:**

- Alle haben nach einer Stunde ein Erfolgserlebnis, auch wer später nicht baut.
- Jede Gruppe hat ein Gerät programmiert. Beim Bauen ist damit schon ein Teil geschafft.
- Dieselben Teile wandern später in die Boxen. Nichts ist nur Übung.
- Geht später am Gehäuse etwas schief, gab es trotzdem eine echte Messung.

## 3. Die Theoriestunde (45 Minuten, alle zusammen)

Sie kommt **direkt nach der ersten Messung**. Dann haben alle den Sensor schon in der Hand gehabt und wollen wissen, warum das geht. Das CO₂-Set vom Morgen bleibt als Vorführgerät am Laptop, am besten mit Beamer.

| Zeit | Frage | Erklärung in einem Satz | Zum Mitmachen |
| --- | --- | --- | --- |
| 10 min | **Wie misst ein Sensor Temperatur und Feuchte?** | Feuchte: Eine dünne Kunststoffschicht nimmt Wasser aus der Luft auf, dadurch ändert sich ihre elektrische Kapazität. Temperatur: Ein Bauteil im Chip ändert seine Spannung, wenn es wärmer wird. | Sanft in Richtung Sensor hauchen. Erst tippen: Was steigt schneller, Temperatur oder Feuchte? |
| 5 min | **Und CO₂?** | CO₂ schluckt bestimmtes Infrarotlicht, erwärmt sich im Takt und macht dabei winzige Druckwellen. Der Sensor hört das CO₂ sozusagen. | Kurve vom Lüften noch einmal ansehen |
| 10 min | **Was ist ein Datenbus?** | Viele Sensoren teilen sich dieselben zwei Leitungen: SDA für Daten, SCL für den Takt. Jeder Sensor hat eine Adresse und antwortet nur, wenn er gerufen wird. | **Menschen-Bus,** siehe unten |
| 15 min | **Wie kommt der Wert auf die Karte?** | Box → Funk (LoRa) → Gateway → Internet → The Things Network → unser Server mit Datenbank → Website | **Wert weitergeben,** siehe unten |
| 5 min | **Fragen und Quiz** | Drei Fragen, Abstimmen mit Aufstehen | Zum Beispiel: Warum sendet die Box kein Video? |

**Menschen-Bus:** Fünf Leute sind Sensoren und bekommen eine Karte mit Name, Adresse und Messwert, etwa „SHT41, 0x44, 21,5 °C“. Eine Person ist der RAK und ruft nur Adressen: „0x62, dein Wert?“ Nur diese Person antwortet. Danach bekommen zwei Leute dieselbe Adresse und reden gleichzeitig. So merkt jeder, warum Adressen eindeutig sein müssen.
Danach am Laptop: RESET drücken. Der RAK sucht den Bus ab und zeigt `0x62 (SCD41)`.

**Wert weitergeben:** Sieben Leute stellen sich als Kette auf: Sensor, RAK, Gateway, The Things Network, Server, Datenbank, Website. Ein Zettel mit dem CO₂-Wert vom Morgen wandert durch. Jede Station sagt einen Satz: messen, klein verpacken und funken, weiterleiten, auspacken, prüfen, speichern, anzeigen. Zum Schluss öffnen wir die echte [Karte](https://www.hack-the-ried.de/karte).

**Typische Fragen:**

- *Warum kein WLAN?* LoRa reicht viel weiter und braucht wenig Strom. Dafür passen nur sehr kleine Datenpakete hindurch. Wie weit genau, hängt von Gebäuden und Antenne ab.
- *Warum nur alle fünf Minuten?* Die Funkzeit ist begrenzt, und alle teilen sich die Frequenz. Die Box fasst deshalb fünf Minuten zusammen.
- *Kann jemand mithören?* Die Messwerte sind verschlüsselt. Darum bleiben die TTN-Schlüssel geheim.

**Aufwand:** 12 Papierkarten und ein Bild der Kette an der Tafel. Keine Folien nötig. Es spricht jemand aus dem Team, die Lehrkraft kann Physik ergänzen.

**Alternative:** Die Lehrkraft macht die Theoriestunde schon in der Woche davor. Dann bleiben am Workshoptag 45 Minuten mehr zum Bauen.

**Für die andere Schule mit zwei Stunden:** Erste Messung (55 Minuten) und Theoriestunde (45 Minuten) passen zusammen genau in so einen Termin.

## 4. Die zwei Gruppen neben dem Sensorbau

### Lack-Werkstatt: „Pimp die Box“

**Für:** Leute, die zeichnen, sprayen, basteln oder Style haben. **Größe:** 6–12. Bei 10 Personen gestalten je zwei Leute einen Deckel. Bei 6 Personen machen alle die fünf Deckel zusammen. Wer übrig ist, malt ein gemeinsames Banner auf Pappe oder Stoff.

Der Deckel ist etwa 17 × 20 cm groß, fast glatt und wird erst ganz zum Schluss aufgeschraubt. Er ist die Leinwand. Während die Bau-Crew lötet, wird lackiert.

**So läuft es:**

1. **Auftrag holen (20 min).** Jede Box hat zwei „Kunden“, nämlich ihr Bau-Duo. Was passt zu ihnen? Graffiti, Retro-Konsole, Fußball, Anime, Ried mit Störchen und Spargel, Glitch, Tattoo-Style, ganz minimal?
2. **Entwurf (30 min).** Auf Papier in Originalgröße. Schablone aus Folie oder Karton schneiden.
3. **Probe (20 min).** Auf einem Fehldruck testen: Hält die Farbe? Läuft sie?
4. **Lackieren (Block 1 und 2).** Leicht anschleifen, abwischen, Haftgrund, dünne Schichten. Erst Fläche, dann Schablone, dann Details mit Pinsel und Lackstift.
5. **Finish (Block 3).** Trocknen, Details, den vertieften Schriftzug „HackTheRied“ farbig ausmalen, Name der Box drauf.
6. **Enthüllung.** Beim Abschluss liegen die Boxen unter einem Tuch.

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

### Film: „Ein Tag in 60 Sekunden“

**Für:** Leute, die gern filmen, fragen oder schneiden. **Größe:** 4–5 je Team. Bei 30 Personen drehen zwei Teams je einen eigenen Film.

**Aufgabe:** Ein Hochformat-Film von etwa 60 Sekunden. Drin sind die erste Messung, drei kurze Interviews, Lack vorher und nachher, und eine Panne. Wie ein Kinotrailer oder ganz locker, das entscheidet das Team.

1. **Block 1:** Idee festlegen, sechs Bilder skizzieren, sofort die grauen Gehäuse filmen.
2. **Block 2:** Drehen und interviewen. Frage für alle: „Was ging heute schief?“
3. **Block 3:** Um 13:00 Uhr ist Drehschluss. Schneiden und den Gezeigten vorspielen.

**Mitbringen:** ein Handy oder Tablet je Team mit Schnitt-App. Ein Ansteckmikro ist gut, aber kein Muss. Der Laptop wird für den Film nicht gebraucht.
**Betreuung:** eine Person.

## 5. Tagesplan

| Zeit | Sensor bauen | Lack-Werkstatt | Film |
| --- | --- | --- | --- |
| 8:00–8:55 | **Alle:** erste Messung | | |
| 8:55–9:40 | **Alle:** Theoriestunde | | |
| 9:40–10:00 | **Pause** | | |
| 10:00–11:00 (Block 1) | Üben und löten | Entwurf, Schablone, Probe | Idee, erste Bilder |
| 11:00–12:00 (Block 2) | Löten, nacheinander TTN am Laptop, Gehäuse, Sensoren | Lackieren in Schichten | Drehen, Interviews |
| 12:00–12:45 | **Mittagspause** | | |
| 12:45–14:15 (Block 3) | Kabel, Test, Deckel drauf | Details, Name, Schriftzug | Schneiden, zeigen, ändern |
| 14:15–14:30 | **Pause** | | |
| 14:30–14:55 | **Alle:** Boxen enthüllen, jedes Duo sagt zwei Sätze, Film schauen, Applaus für die schönste Box | | |
| 14:55–15:15 | **Alle:** aufräumen | | |

Der Plan gilt für 20, 25 und 30 Personen. Die echten Pausen gibt die Schule vor.

**Wählen:** Jede Person nennt vorher zwei Wünsche. Sind zu viele in einer Gruppe, entscheidet das Los.
**Wechseln:** nach dem Mittagessen, eins zu eins. An jeder Box bleibt eine Person vom Morgen. Wer neu lötet oder sprüht, wird eingewiesen.

**Ein Laptop reicht auch beim Bauen.** Ab 11:00 Uhr kommen die Duos nacheinander für TTN an den Laptop. Jede Box bekommt eigene Schlüssel, und das Programm wird damit noch einmal kompiliert und aufgespielt. Das passiert, bevor der RAK ins Gehäuse kommt. Die anderen löten so lange weiter. Wie lange das je Box dauert, vorher stoppen.

**Knackpunkt Bauzeit:** Nach Messung und Theorie bleiben rund dreieinhalb Stunden. Das ist knapp. Liegt die Theorie in der Woche davor, sind es gut vier. Ob das reicht, zeigt nur ein Testbau mit Stoppuhr. Wird eine Box nicht fertig, gibt es trotzdem die Messung vom Morgen und einen lackierten Deckel.

**Sicherheit:** Die Schule prüft vorab Löten, Sprühen und Cutter und legt die Aufsicht fest.

## 6. Filmen: kurz und klar

Arbeitsvorschlag, **keine Rechtsberatung**. Die Schule muss ihn bestätigen.

1. **Zettel vorher.** Bei 14- bis 17-Jährigen unterschreiben laut Kultusministerium als Orientierung Eltern **und** Jugendliche. Getrennt ankreuzen: Aufnahme, Zeigen in der Klasse, Website, jeder genannte Social-Media-Kanal. Kein Zettel heißt Nein. ([Quelle](https://kultus.hessen.de/digitalisierung/datenschutz-an-schulen/datenschutzrechtliche-begriffe/einwilligung))
2. **Vor jeder Aufnahme fragen.** „Stopp“ gilt sofort, dann wird gelöscht.
3. **Wer nicht ins Bild will, kann trotzdem alles mitmachen,** auch in der Film-Crew. Hände, Boxen, Farbe und Stop-Motion sehen sowieso gut aus. Niemand wird dafür markiert oder nach Gründen gefragt.
4. **Pausen sind drehfrei.** Keine Adressen, Klassenlisten oder TTN-Schlüssel im Bild.
5. **Zwei Fassungen:** Beim Abschluss läuft der Film mit allen, die dafür zugestimmt haben. Online kommen nur Personen vor, die auch dazu Ja gesagt haben.
6. **Nichts geht am selben Tag online.** Die Gezeigten sehen ihre Stelle. Danach gibt die Schule schriftlich frei. Wer später Nein sagt, wird herausgenommen. Kopien bei anderen lassen sich aber nicht sicher zurückholen.
7. **Geräte:** Am besten Schul- oder Projektgeräte. Private Handys sind für schulische Zwecke möglich, wenn die Lehrkraft es ausdrücklich erlaubt. ([Quelle](https://kultus.hessen.de/smartphone-schutzzonen)) Nichts über private Konten posten.
8. **Kanal:** Gedacht ist ein Hochformat-Clip für Instagram, TikTok oder YouTube. Einen Kanal von HackTheRied habe ich nicht gefunden. Gibt es keinen, passt ein Kanal der Schule oder des KAMÜ, wenn beide zustimmen.

**Bestätigen müssen:** Schulleitung (Kanal, Freigabe, Schulname), Datenschutzbeauftragte Person der Schule oder Schulamt (Einwilligungstext, Speicherort, Löschfrist). Unsere eigene Datenschutzerklärung nennt noch keine Filmaufnahmen und müsste vorher ergänzt werden.

## 7. Offene Fragen

**An dich**

1. Können wir 5–8 Übungsdeckel drucken und den Lack an einem davon testen?
2. Wer aus dem Team betreut die Lack-Werkstatt?
3. Zehn Leute bauen fünf Boxen. Wer darf sie mitnehmen?
4. Auf welchem Kanal soll der Film laufen?

**An die Schule**

1. Wo darf gesprüht und gelötet werden?
2. Welche Lehrkräfte sind den ganzen Tag dabei? Kann jemand die Theoriestunde vorher im Unterricht machen?
3. Wer gibt den Film frei, und gibt es ein eigenes Einwilligungsformular?
4. Gibt es Allergien oder anderes, das wir wissen müssen?
