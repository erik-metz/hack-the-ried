# Tagesworkshop an der Schule: Die Reise einer Zahl

Stand: 2. Januar 2027, sechste Fassung: ein roter Faden für den ganzen Tag. **Noch nicht erprobt.**
Für eine normale Klasse: 20–30 Jugendliche, etwa 16 Jahre, ein ganzer Schultag.

## 1. Kurzfassung

**Der rote Faden:** Morgens misst die Klasse eine einzige Zahl, den CO₂-Wert im Raum. Den ganzen Tag begleiten wir diese Zahl: vom Sensor bis ins Internet. Jeder Schritt löst ein Problem und wirft das nächste auf.

| Schritt | Was wir tun | Welches Problem bleibt |
| --- | --- | --- |
| **1. Messen** | CO₂-Sensor anstecken, Zahl ablesen, lüften | Woher kommt die Zahl überhaupt? |
| **2. Verstehen** | Theoriestunde: vom Sensor bis zur Karte | Unser Aufbau hängt am Laptop. Draußen hält er keinen Tag. |
| **3. Bauen** | Löten, Gehäuse, Lack. Der Film hält alles fest. | Funktioniert es auch ohne Kabel? |
| **4. Senden** | Boxen einschalten. Die Zahl kommt per Funk. | Keins. Ziel erreicht. |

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

**Übergang zur Theorie:** Der Wert vom Morgen kommt groß auf einen Zettel, zum Beispiel „1240 ppm“. Dieser Zettel geht durch den ganzen Tag mit. Die erste Frage lautet: Woher kennt das kleine Ding diese Zahl?

## 3. Die Theoriestunde (45 Minuten, alle zusammen)

Sie kommt direkt nach der ersten Messung. Wir erklären nicht fünf einzelne Themen. Wir folgen dem Zettel mit der Zahl. **Jede Antwort führt zur nächsten Frage.**

Vorne wächst dabei eine **Menschenkette**. Bei jedem Schritt kommen Leute mit einer Karte dazu. Der Zettel wandert mit.

| Zeit | Frage | Antwort | Was man sieht oder tut | Das führt weiter |
| --- | --- | --- | --- | --- |
| 8 min | **1. Woher kommt die Zahl?** | CO₂ schluckt bestimmtes Infrarotlicht. Dabei entstehen winzige Druckwellen. Der Sensor „hört“ sie. | Kurve vom Lüften ansehen. In der Kette stehen **CO₂-Sensor** und **RAK**. | Der Laptop zeigt noch zwei Werte: Temperatur und Feuchte. Wie geht das? |
| 10 min | **2. Wie misst man Temperatur und Feuchte?** | Feuchte: Eine dünne Schicht nimmt Wasser aus der Luft auf. Dadurch ändert sich ihre elektrische Kapazität. Temperatur: Ein Bauteil im Chip ändert seine Spannung, wenn es wärmer wird. | Sanft in Richtung Sensor hauchen. Vorher tippen: Was steigt schneller? **Temperatursensor** kommt dazu. | Der CO₂-Sensor wärmt sich selbst etwas auf. Deshalb hat die Box einen eigenen Temperatursensor. Aber wo stecken wir ihn an? |
| 10 min | **3. Wie reden viele Sensoren mit einem RAK?** | Über einen Datenbus. Alle teilen sich zwei Leitungen: eine für Daten, eine für den Takt. Jeder Sensor hat eine Adresse. | **Menschen-Bus,** siehe unten. Dann den zweiten Sensor wirklich dazustecken. Drei weitere **Sensoren** kommen in die Kette. | Alle Werte sind im RAK. Aber er hängt noch am USB-Kabel. Wie kommt die Zahl ohne Kabel weg? |
| 7 min | **4. Wie kommt die Zahl aus der Box?** | Per Funk mit LoRa: weit, sparsam, aber nur winzige Pakete. Ein Gateway empfängt sie und gibt sie ins Internet. | Den Zettel so kurz wie möglich machen: aus „Wir haben 1240 ppm CO₂“ wird „1240“. **Gateway** kommt dazu. | Die Zahl ist im Internet. Aber wer weiß, von welcher Box sie kommt? |
| 7 min | **5. Wie kommt sie auf die Karte?** | The Things Network erkennt die Box. Unser Server prüft den Wert und speichert ihn in der Datenbank. Die Website zeigt ihn. | **TTN, Server, Datenbank, Website** kommen dazu. Der Zettel wandert einmal durch die ganze Kette. Danach die echte [Karte](https://www.hack-the-ried.de/karte) öffnen. | Die Kette steht. Was fehlt unserem Aufbau noch, damit er draußen arbeiten kann? |
| 3 min | **6. Was fehlt noch?** | Die Klasse antwortet selbst. | Den Steckaufbau hochhalten und leicht schütteln. | **Die Antworten sind die Gruppen für heute,** siehe unten. |

**Menschen-Bus (Schritt 3):** Jeder Sensor hat eine Karte mit Name, Adresse und Messwert, etwa „SHT41, 0x44, 21,5 °C“. Der RAK ruft nur Adressen: „0x62, dein Wert?“ Nur diese Person antwortet. Dann bekommen zwei Leute dieselbe Adresse und reden gleichzeitig. So merkt jeder, warum Adressen eindeutig sein müssen.

**Danach in echt:** USB ab. Den Temperatursensor SHT41 über ein kleines Steckbrett an dieselben vier Leitungen stecken. USB wieder an. Beim Start sucht der RAK den Bus ab. Jetzt sollte er zwei Adressen melden: `0x62` und `0x44`.

**Von der Theorie zu den Gruppen (Schritt 6):**

| Was fehlt | Wer löst es |
| --- | --- |
| Die Steckkabel wackeln. | **Bau-Crew:** löten |
| Regen und Staub kommen hinein. | **Bau-Crew:** Gehäuse und Dichtung |
| Die Box ist ein grauer Kasten. Niemand weiß, was sie ist. | **Lack-Werkstatt:** Design, Name, Schriftzug |
| Niemand außer uns weiß davon. | **Film:** die Reise der Zahl in 60 Sekunden |

**Die Karten der Kette hängen danach an der Wand.** Sobald eine echte Box eine Station geschafft hat, kommt dort ein Haken hin: Sensor misst, Bus läuft, Funk geht raus, Wert ist angekommen. So sehen alle, wie weit wir sind.

**Typische Fragen:**

- *Warum kein WLAN?* LoRa reicht viel weiter und braucht wenig Strom. Wie weit genau, hängt von Gebäuden und Antenne ab.
- *Warum nur alle fünf Minuten?* Die Funkzeit ist begrenzt, und alle teilen sich die Frequenz. Die Box fasst deshalb fünf Minuten zusammen.
- *Kann jemand mithören?* Die Messwerte sind verschlüsselt. Darum bleiben die TTN-Schlüssel geheim.

**Aufwand:** 11 Papierkarten, ein Zettel, ein kleines Steckbrett. Keine Folien. Es spricht jemand aus dem Team, die Lehrkraft kann Physik ergänzen.

**Für die andere Schule mit zwei Stunden:** Messen und Verstehen dauern zusammen 100 Minuten. Der Faden endet dort bei der Karte.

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

**Aufgabe:** Ein Hochformat-Film von etwa 60 Sekunden. Er erzählt **die Reise der Zahl:** erste Messung am Morgen, Löten, Lack vorher und nachher, und am Ende der Wert per Funk. Dazu kommen drei kurze Interviews und eine Panne. Wie ein Kinotrailer oder ganz locker, das entscheidet das Team.

1. **Block 1:** Idee festlegen, sechs Bilder skizzieren, sofort die grauen Gehäuse filmen.
2. **Block 2:** Drehen und interviewen. Frage für alle: „Was ging heute schief?“
3. **Block 3:** Um 13:00 Uhr ist Drehschluss. Schneiden und den Gezeigten vorspielen. Das echte Ende, der Wert per Funk, kommt erst beim Abschluss. Im Film steht dort zuerst „Kommt die Zahl an?“. Die Auflösung passiert live im Raum und wird später angehängt.

**Mitbringen:** ein Handy oder Tablet je Team mit Schnitt-App. Ein Ansteckmikro ist gut, aber kein Muss. Der Laptop wird für den Film nicht gebraucht.
**Betreuung:** eine Person.

## 5. Tagesplan

| Zeit | Sensor bauen | Lack-Werkstatt | Film |
| --- | --- | --- | --- |
| 8:00–8:55 | **Alle, Schritt 1:** messen | | |
| 8:55–9:40 | **Alle, Schritt 2:** verstehen (Theoriestunde) | | |
| 9:40–10:00 | **Pause** | | |
| 10:00–11:00 (Schritt 3, Block 1) | Üben und löten | Entwurf, Schablone, Probe | Idee, erste Bilder |
| 11:00–12:00 (Block 2) | Löten, nacheinander TTN am Laptop, Gehäuse, Sensoren | Lackieren in Schichten | Drehen, Interviews |
| 12:00–12:45 | **Mittagspause** | | |
| 12:45–14:15 (Block 3) | Kabel, Test, Deckel drauf | Details, Name, Schriftzug | Schneiden, zeigen, ändern |
| 14:15–14:30 | **Boxen einschalten, dann Pause** | | |
| 14:30–14:55 | **Alle, Schritt 4:** Film schauen, Boxen enthüllen, Werte per Funk ablesen | | |
| 14:55–15:15 | **Alle:** aufräumen | | |

**So schließt sich der Kreis:** Um 14:15 Uhr gehen die fertigen Boxen an. Sie fassen immer fünf Minuten zusammen, darum läuft das in der Pause. Dann kommt der Film. Er endet mit der Frage: „Kommt die Zahl an?“ Danach fallen die Tücher, und am Laptop lesen wir die Werte ab, die per Funk angekommen sind. Sie kommen an die Tafel neben die Zahlen vom Morgen. Jedes Duo sagt zwei Sätze zu seiner Box.

**Dafür nötig:** Empfang durch ein TTN-Gateway im Raum. Das vorher in der Schule testen oder ein eigenes Gateway mitbringen. Klappt der Funk nicht, lesen wir die Werte per USB ab und sagen ehrlich, an welcher Station die Zahl hängen blieb.

Der Plan gilt für 20, 25 und 30 Personen. Die echten Pausen gibt die Schule vor.

**Wählen:** Jede Person nennt vorher zwei Wünsche. Sind zu viele in einer Gruppe, entscheidet das Los.
**Wechseln:** nach dem Mittagessen, eins zu eins. An jeder Box bleibt eine Person vom Morgen. Wer neu lötet oder sprüht, wird eingewiesen.

**Ein Laptop reicht auch beim Bauen.** Ab 11:00 Uhr kommen die Duos nacheinander für TTN an den Laptop. Jede Box bekommt eigene Schlüssel, und das Programm wird damit noch einmal kompiliert und aufgespielt. Das passiert, bevor der RAK ins Gehäuse kommt. Die anderen löten so lange weiter. Wie lange das je Box dauert, vorher stoppen.

**Knackpunkt Bauzeit:** Nach Messung und Theorie bleiben rund dreieinhalb Stunden. Das ist knapp. Ob es reicht, zeigt nur ein Testbau mit Stoppuhr. Reicht es nicht, löten wir die Stiftleisten der übrigen Sensoren vorher an. Wird eine Box nicht fertig, gibt es trotzdem die Messung vom Morgen und einen lackierten Deckel.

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
5. Haben wir ein Gateway zum Mitbringen, falls die Schule keinen Empfang hat?

**An die Schule**

1. Wo darf gesprüht und gelötet werden?
2. Welche Lehrkräfte sind den ganzen Tag dabei?
3. Wer gibt den Film frei, und gibt es ein eigenes Einwilligungsformular?
4. Dürfen wir vorab den TTN-Empfang im Raum testen?
5. Gibt es Allergien oder anderes, das wir wissen müssen?
