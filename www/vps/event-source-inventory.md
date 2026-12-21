# Inventar der Terminquellen (Stand 30.11.2026)

Vollständige Prüfung aller Vereine und Organisationen aus den Vereinsverzeichnissen der vier Kommunen
(Lampertheim über Wayback-Archiv, Bürstadt und Groß-Rohrheim über die Cross-7-Geodatenbank, Biblis über
das strukturierte Vereinsverzeichnis) sowie übergreifender Anbieter. Jede Webseite wurde automatisiert auf
The-Events-Calendar-REST, iCal/webcal, Google-Kalender, WordPress-Event-Plugins, schema.org-Events und
Terminseiten mit künftigen Daten geprüft. Veröffentlicht werden nur Termine mit ausdrücklichem Ort in
Lampertheim, Bürstadt, Biblis oder Groß-Rohrheim; Vereinsadressen ersetzen nie einen Veranstaltungsort.

## Aktive Terminquellen im Manifest

| Quelle | Adapter | Beschreibung |
|---|---|---|
| `lampertheim-district-christmas-markets` | `verified-christmas-markets` | Dynamische Weihnachtsmarkt-Abschnitte mit veröffentlichten täglichen Öffnungszeiten; ersetzt die drei geprüften widersprüchlichen Einträge von 2026. |
| `hcv-buerstadt-campaign` | `verified-hcv-campaign` | Dynamische öffentliche HCV-Termine aus dem veröffentlichten Kalender; keine feste Termin- oder Jahresliste. |
| `lampertheim-wanderung-festival-notice` | `municipal-festival-notice` |  |
| `lampertheim-spargelfest-festival-notice` | `municipal-festival-notice` |  |
| `lampertheim-howwemer-festival-notice` | `municipal-festival-notice` |  |
| `lampertheim-kerwe-festival-notice` | `municipal-festival-notice` |  |
| `tv-gross-rohrheim-gymnastik` | `tv-gymnastik` |  |
| `rompin-stompin-regular-offers` | `rompin-stompin-offers` |  |
| `tv-buerstadt-lauftreff` | `buerstadt-lauftreff` |  |
| `tv-gross-rohrheim-lauftreff` | `tv-lauftreff` |  |
| `zakb-calendar` | `zakb` | One actual OSM address per street; no claim of complete address coverage. |
| `cross7-buerstadt` | `cross7` |  |
| `cross7-gross-rohrheim` | `cross7` |  |
| `lampertheim-events` | `lampertheim-events` |  |
| `buergerstiftung-biblis-events` | `biblis-events` | Bürgerstiftung Biblis: Vereinsveranstaltungen und offene Angebote mit geprüften Veranstaltungsorten im Ried. |
| `tv-buerstadt-events` | `club-events` | Öffentliche Vereins-/Ortsteiltermine: TV 1891 Bürstadt; tatsächlicher Veranstaltungsort im Ried. |
| `kkm-buerstadt-events` | `club-events` | Öffentliche Vereins-/Ortsteiltermine: KKM Bürstadt; tatsächlicher Veranstaltungsort im Ried. |
| `sg-huettenfeld-events` | `club-events` | Öffentliche Vereins-/Ortsteiltermine: SG 1946 Hüttenfeld; tatsächlicher Veranstaltungsort im Ried. |
| `project4-events` | `project4-events` | Project4 Events (JSON-API): eigene Veranstaltungen und Catering-Einsätze, nur mit eindeutigem Ort in den vier Kommunen; seit 17.12.2026 wieder im Repository-Manifest (zuvor nur im lokalen VPS-Image vom 05.11.). |
| `dlrg-lampertheim-events` | `club-events` | Öffentliche Vereins-/Ortsteiltermine: DLRG Ortsverband Lampertheim; tatsächlicher Veranstaltungsort im Ried. |
| `tv-hofheim-events` | `club-events` | Öffentliche Vereins-/Ortsteiltermine: TV 1896 Hofheim/Ried; tatsächlicher Veranstaltungsort im Ried. |
| `hofheimer-volkslauf` | `club-events` | Öffentliche Vereins-/Ortsteiltermine: TV 1896 Hofheim/Ried; tatsächlicher Veranstaltungsort im Ried. |
| `neuschloss-events` | `tribe-events` | Veranstaltungskalender Lampertheim-Neuschloß mit einzeln geprüften Veranstaltungsorten. |
| `musikkiste-gross-rohrheim-events` | `tribe-events` | Öffentlicher Musikkiste-Kalender mit einzeln geprüften Veranstaltungsorten im Ried; keine Ortszuordnung aus dem Vereinssitz. |
| `heimatverein-nordheim-events` | `tribe-events` | Öffentlicher Veranstaltungskalender des Heimatvereins Nordheim (The Events Calendar); nur Termine mit Ort in den vier Kommunen. |
| `filminsel-biblis-events` | `tribe-events` | Programm der Filminsel – Kommunales Kino Biblis (The Events Calendar); nur Termine mit Ort in den vier Kommunen. |
| `bv-lampertheim-events` | `tribe-events` | Spiel- und Vereinstermine des Badmintonvereins Lampertheim; Auswärtsspiele außerhalb der vier Kommunen werden verworfen. |
| `sf-buerstadt-events` | `tribe-events` | Termine der Schachfreunde Bürstadt; nur Termine mit ausdrücklichem Ort in den vier Kommunen. |
| `pbc-buerstadt-calendar` | `ical-feed` | Öffentlicher Google-Kalender des PBC Bürstadt (auf pbcbuerstadt.de eingebettet); Turniere außerhalb der vier Kommunen werden verworfen. |
| `ekhn-dekanat-bergstrasse-termine` | `ekhn-termine` | Exportschnittstelle von termine.ekhn.de für das Ev. Dekanat Bergstraße; nur Orte mit PLZ/Ort in den vier Kommunen. |
| `riedbogen-gottesdienste` | `ekd-text-events` | Gottesdienste und Termine der ev. Gemeinden im Riedbogen (Biblis, Nordheim, Groß-Rohrheim, Hofheim, Bürstadt); nur Einträge mit genau einem vollständigen Datum und Ortsangabe. |
| `pfarrei-suedliches-ried-gottesdienste` | `mercury-events` | Gottesdienstliste der Pfarrei Alfred Delp Südliches Ried; Ort aus dem Kirchennamen der Liste, nur Kirchen in den vier Kommunen. |
| `pfarrei-suedliches-ried-termine` | `mercury-events` | Termine und Veranstaltungen der Pfarrei Alfred Delp Südliches Ried; Ort aus der strukturierten Adresse der Detailseite. |
| `drk-blutspende-termine` | `blood-donation` | Öffentliche Blutspendetermine des DRK-Blutspendedienstes (RSS) für die Postleitzahlen der vier Kommunen. |
| `biblis-council-meetings` | `council-meetings` | Öffentliche Sitzungen der Gemeindevertretung, Ausschüsse und Ortsbeiräte (OParl); Gemeindevorstand ausgenommen. |
| `lampertheim-council-meetings` | `council-meetings` | Öffentliche Sitzungen aus dem Ratsinformationssystem der Stadt Lampertheim; Magistrat ausgenommen. |
| `gross-rohrheim-council-meetings` | `council-meetings` | Öffentliche Sitzungen aus dem Ratsinformationssystem der Gemeinde Groß-Rohrheim; Gemeindevorstand ausgenommen. |
| `kreis-bergstrasse-council-meetings` | `council-meetings` | Öffentliche Kreistags- und Ausschusssitzungen aus SessionNet des Kreises Bergstraße, nur mit Sitzungsort in den vier Kommunen (z. B. Kreistag im Bürgerhaus Bürstadt); Kreisausschuss, Präsidium, Fraktionen und Umlaufverfahren ausgenommen. |
| `gross-rohrheim-community-notice-events` | `municipal-notice-events` | Zwei ausdrücklich datierte Gemeindetermine aus der offiziellen Mitteilung; einzeln belegte lokale Veranstaltungsorte. |
| `gross-rohrheim-long-term-events` | `long-term-events` | Alle ausdrücklich veröffentlichten kommenden Maimarkt- und Kirchweihtermine der Gemeinde. |
| `tc74-saisonabschluss-2026` | `verified-club-notice` | Einzelne Einladung mit manuell geprüftem Originalplakat und konkretem Veranstaltungsort; Änderungen erfordern erneute Prüfung. |
| `gross-rohrheim-news-events` | `municipal-news-events` | Dynamische Entdeckung öffentlicher Gemeindemitteilungen mit expliziten Datums- und Ortsangaben. |

## Zahlen

- Geprüfte Einträge in Vereinsverzeichnissen: 416
- Davon automatisiert gescannte Webseiten: 240 (inkl. Parteien und Institutionen)
- ohne Webseite: 238
- kein öffentlicher Terminkalender gefunden: 99
- nicht erreichbar / veraltet: 38
- HTML-Terminseite: 14
- nicht gescannt: 4
- The Events Calendar: 4
- HTML-Tabelle: 3
- The Events Calendar, derzeit 0 Termine: 2
- OpenCms-Mercury-Listen: 2
- Eventin-Plugin: 2
- HTML-Terminplan: 1
- Eventseiten: 1
- maschinenlesbarer Kalender: 1
- Google-Kalender: 1
- The Events Calendar, Orte ohne Adresse: 1
- My Calendar: 1
- Kursseite: 1
- Modern Events Calendar, JSON-LD ohne Ort: 1
- Events Manager, kreisweit, derzeit leer: 1
- EKD-Typo3 Textelemente: 1

## Übergreifende Anbieter

| Anbieter | Befund | Plan |
|---|---|---|
| Ratsinformationssystem Biblis (OParl) | maschinenlesbar | **umgesetzt** `biblis-council-meetings` |
| Ratsinformationssystem Lampertheim (SD.NET RIM) | HTML-Terminliste | **umgesetzt** `lampertheim-council-meetings` (Magistrat ausgenommen) |
| Ratsinformationssystem Groß-Rohrheim (SD.NET RIM) | HTML-Terminliste | **umgesetzt** `gross-rohrheim-council-meetings` |
| Bürgerinformationssystem Kreis Bergstraße (SessionNet, sessionnet.owl-it.de) | HTML-Monatskalender, keine OParl-Schnittstelle; `robots.txt` sperrt automatisierte Abrufe, Zugriff laut Projekt vom Betreiber freigegeben (21.12.2026) | **umgesetzt** `kreis-bergstrasse-council-meetings`; Sitzungen meist im Landratsamt Heppenheim (außerhalb, verworfen). Zusätzlich **umgesetzt** `kreis-bergstrasse-council-information` (Dataset `civic/county-council/kreis-bergstrasse`): Gremien, öffentliche Tagesordnungen mit Beschlüssen und Abstimmungen der letzten 6 Monate, Vorlagen, Dokumentlinks (PDFs nicht gespiegelt), Sitzverteilung des Kreistags (nur Name, Partei, Fraktion, Funktion; keine Personenseiten), Kreisrecht; Nennungen der vier Kommunen markiert. |
| Ratsinformationssystem Bürstadt (ALLRIS net) | nur zustandsbehaftete Wicket-Ajax-Oberfläche, OParl liefert HTTP 500 | Blockiert: Stadt/Anbieter um aktivierte OParl-Schnittstelle bitten → `council-meetings` Format `oparl`. |
| DRK-Blutspendedienst | RSS je Postleitzahl | **umgesetzt** `drk-blutspende-termine` |
| termine.ekhn.de (Ev. Dekanat Bergstraße) | JSON-Export | **umgesetzt** `ekhn-dekanat-bergstrasse-termine`; ID-Bereich 1–2600 geprüft, keine weiteren Veranstalter aus der Region |
| Kath. Pfarrei Alfred Delp Südliches Ried | OpenCms-Listen + schema.org-Detail | **umgesetzt** (Gottesdienste, Termine) |
| Ev. Riedbogen-Gemeinden | EKD-Typo3 | **umgesetzt** `riedbogen-gottesdienste` |
| Cross-7 „Bürstadt im Advent“ (Geodatenbank) | Titel mit Tag ohne Jahr/Uhrzeit, teils Vorjahr | Zurückgestellt: keine vollständigen Datumsangaben (Projektregel: kein Standardjahr). |
| fussball.de / handball.net / nuLiga | Spielpläne mit Heimspielstätte | Nicht umgesetzt: Nutzungsbedingungen untersagen automatisierte Abfragen bzw. keine offene Schnittstelle; nur mit Lizenz/offizieller API. |
| eventim, regioactive, eventfinder, meinestadt, riednetz, hallo-bergstrasse | kommerzielle Aggregatoren | Nicht umgesetzt: Drittverwertung fremder Inhalte; Primärquellen werden direkt angebunden. |
| SPD-Ortsvereine Bürstadt / Groß-Rohrheim | The Events Calendar hinter WAF | Blockiert (s. o.). |
| Kreisvolkshochschule Bergstraße | Kursprogramm | Plan: Kurse mit Ort in den vier Kommunen als regelmäßige Angebote. |

## Vereine und Organisationen nach Kommune

### Lampertheim (227 Einträge im kommunalen Vereinsverzeichnis)

| Verein / Organisation | Webseite | Befund | Plan |
|---|---|---|---|
| 1. Boxclub "Punching" Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| 1. Carneval-Club „Rot-Weiß“ Lampertheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| 1. FCC "dumm gelaufen" Lampertheim | http://www.fccdummgelaufen.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| A. S. Azzurri Italia Lampertheim e.V. | http://www.Azzurri-Lampertheim.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Agenda-Arbeitsgruppe Aktive Bürgerbeteiligung | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Agenda-Arbeitsgruppe Naturschutz, Landwirtschaft und Ressourcen | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Aktionsgruppe „Die Meute“ e.V. | http://www.diemeuteev.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Altlasten Neuschloß e.V. | http://www.altlast-neuschloss.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Angelsportclub Hofheim 1966 | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Angelsportverein 1920 e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Angelsportverein Fischfreunde Rosengarten (1974) e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Angelsportverein Rotfeder 1964 Hofheim-Ried e.V | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Angelsportverein, Hofheim/Ried 1934 e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Angelverein Fischerfreunde Rosengarten | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Angler-Club Freundschaft 1964 Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Arbeiterwohlfahrt -Ortsverein Hüttenfeld | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Arbeiterwohlfahrt Ortsverein Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Arbeitskreis Seniorenbeirat der Stadt Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Arbeitskreis Suchtkrankenhilfe Bensheim/Bergstraße e.V. Gruppe Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| ASV Rotfeder Hofheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Asylkreis der Martin-Luther-Gemeinde Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Athletiksportverein 1904 Lampertheim e.V. | http://www.rsl2000.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| AZ Ortsgruppe Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Badmintonverein Lampertheim 88 e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Balkan Göcmenleri e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Bauernverband Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| BdV Kreisverband Bergstraße e. V., Ortsverband Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| BdV Ortsverband Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Behindertensportgemeinschaft Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Bewegungssportgemeinschaft Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Bienenzuchtverein Lampertheim und Umgebung | http://www.riedimker.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Boots-Club Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Brieftaubenverein "Gut Flug" Hofheim/Ried | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Brieftaubenverein Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Brother´s Loge e.V. | http://www.brothers-loge.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Bund der Polizei- und Militärschützen Schießleistungsgruppe Hofheim Ried e.V. | http://www.BDMP.de | HTML-Terminseite (https://www.bdmp.de/sport/termine/) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Bürgergemeinschaft Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Camping- und Anglerfreunde Worms-Lampertheim 1971 e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Carpe Noctem Corporation | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Centro-Infantil-Alfredo-Delp- Freundeskreis Lima-Projekt der Alfred-Delp Schule Lampertheim e.V. | http://www.ads-lampertheim.com | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Chorisma Frauenchor e. V. | https://www.chorisma-frauenchor.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| CPD Stamm Kurfürst Friedrich III. von der Pfalz | http://www.kf3.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| DEHOGA Hessen e.V. -Ortsverband Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Deutsche Lebens-Rettungs Gesellschaft Ortsverband Lampertheim e.V. | http://www.lampertheim.dlrg.de | Fremd-/Verbandsseite | nicht vereinsspezifisch; kein eigener Kalender. |
| Deutsche Pfadfinderschaft "St. Georg" | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Deutscher Gewerkschaftsbund Ortsverband Lampertheim-Bürstadt | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Deutscher Pudelclub Bezirksgemeinschaft Hofheim - Worms | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Deutscher Teckelclub e. V. Gruppe Bergstraße Ried | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Deutsches Rotes Kreuz Ortsvereinigung Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Deutsches Rotes Kreuz Ortsvereinigung Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Diabetiker Selbsthilfegruppe Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| EDC Flying Roses`92 e.V. Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| EDC Kameradschaft Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Egerländer Gmoi Hofheim/Ried | http://www.egerlaender-gmoi-hofheim.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Elterninitiative Nachwuchsförderung e.V Forderverein des Wassersportvereins Lampertheim 1929 e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Ev. Kirchenchor Hüttenfeld | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Ev. Kirchenchor Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Ev. Posaunenchor Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Ev. Posaunenchor Neuschloß | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Evangelischer Kirchenchor Hofheim/Ried | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Evangelischer Krankenhausverein Lampetheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Evangelischer Posaunenchor Hofheim/Ried | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| F.C. Waldesruh Lampertheim e.V. 1975 | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Fan-Club FC Bayern / Hofheim | http://www.fcbayernpower.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| FC Olympia 09 e.V. Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Feuerwehrverein Lampertheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Feuerwehrverein Lampertheim-Hofheim | http://www.florian-hofheim.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Feuerwehrverein Lampertheim-Hüttenfeld e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Feuerwehrverein Lampertheim-Rosengarten e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Flugscheibensport Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Freizeitfußballer „Ciba“ | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Freizeitfußballer „FC Wühlmäuse“ | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Freizeitfußballer „Moskitos“ | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Freizeitfußballer „Pool Players“ | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Freizeitfußballer „The Wanderers“ | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Freunde Historischer Fahrzeuge Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| FSV Nibelungengrund 1980 Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Fußball-Club Waldhorn Lampertheim e.V. | http://www.1fcwaldhorn.de.tl | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Fußballverein Hofheim 1911 e.V. | http://www.FVHofheim.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Fährverein Nibelungenland e.V. | http://www.fvnl.la.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Förderverein Biedensand Bäder | https://www.hessischer-familientag.de/ | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Förderverein Biedensand Bäder Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Förderverein der Alfred-Delp-Schule 1993 Lampertheim | http://ads-lampertheim.com/mitwirkung/foerderverein/ | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Förderverein der Martin-Luther-Gemeinde | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Förderverein der Nibelungenschule Hofheim e.V. | http://www.nibelungenschule-hofheim.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Förderverein der Schillerschule Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Förderverein des „Lessing-Gymnasium“ Lampertheim e.V. | http://www.LGL.de | HTML-Terminseite (https://www.lgl.de/aktuelles/) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Förderverein Domkirche Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Förderverein für die Begegnungsstätte "Haus Billau" | http://www.hausbillau.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Förderverein für die ökumenische Diakoniestation Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Förderverein Schülerbetreuung Pestalozzischule e.V. | http://www.betreuung-pestalozzischule.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Förderverein St. Michael Hofheim (Ried) e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Förderverein Turnen Lampertheim e.V. | https://www.hessischer-familientag.de/ | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Förderverein „Grundschule Hüttenfeld“ | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| GALA Gesundheitsnetz Der Ärzteschaft Lampertheim e.V. | http://www.GALA-Lampertheim.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Geflügelzuchtverein "Phönix" Lampertheim 1903 e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Gesangsverein Cäcilia 1873/Sängerrose 1898 Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Gesangverein Sängerquartett "Liederkranz" Hofheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Gesundheitssportverein GALA | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Gospelchor Ephata e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Harmonika Club 1934 e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Heimat-, Kultur- und Museumsverein Lampertheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Hilfe zur Selbsthilfe „Menschen helfen Menschen“ | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Hofheimer Carneval Verein 1988 (HCV) e. V. | http://www.hofheimer-carneval.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Hofheimer CB-Funk-Freunde | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Hofheimer Theatergruppe „Die Krautstorze“ e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Howwemer Kerbeborsch und -mädels e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Hummel-Club | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| I Selbsthilfegruppe und Helfergem. für Suchtkranke, Kreuzbund e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| II Selbsthilfegruppe und Helfergem. für Suchtkranke, Kreuzbund e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Im Entenbad e.V. | http://www.Entenbadfest.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Interessengemeinschaft Rosengarten e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| IV Selbsthilfegruppe und Helfergem. für Suchtkranke, Kreuzbund e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Jungbauernverein Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kajak-Team Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kaninchenzuchtverein H. 65 Lampertheim e. V. | http://kzv-h65.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Kanu-Club Lampertheim 1952 e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kath. Kirchenchor "St. Andreas" 1873 Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kath. Kirchenchor -Herz Jesu -Hüttenfeld | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kath. Kirchenchor und Gesangverein "Cäcilia" Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kath. Kirchenmusikverein Lampertheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Katholische Frauengemeinschaft Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kegelclub KC 1964 Hüttenfeld | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kerweborsch "Howwemer Garde" | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kiwanisclub Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kleingärtnerverein Hüttenfeld e. V. | http://www.kleingaertner-starkenburg.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Kleingärtnerverein Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kleintierzuchtverein 1906 Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kolpingsfamilie | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Krankenpflege-Verein Hüttenfeld e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kunst im Amtsgericht | http://www.kunstimamtsgericht.de/index2.html | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Kuratorium des Litauischen Gymnasium e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Lampertheim Classics e.V. | http://www.la-classics.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Lampertheimer Amateur Radio Club (LARC) e.V. | http://www.dl0ww.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Lampertheimer Karneval Verein 2008 e.V. "Die Spaßmacher" | http://www.lakave.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Landesverband Dt. Sportfischer Hessen e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Landfrauenverband Hessen e. V. Ortsvereinigung Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Landfrauenverein Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Lebenshilfe für Menschen mit Behinderung OV Lampertheim und Ried e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Liebenzeller Gemeinde Hofheim | http://hofheim.lgv.org | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Lions-Club Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Litauische Volksgemeinschaft in der Bundesrepublik Deutschland e.V. | http://www.vokLb.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| MEWOLA Mehrgenerationenwohnen in Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Modell-Racing-Club Rhein-Neckar Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Modellsportverein Hofheim e.V. | http://www.MSV-Hofheim.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Mondhexen e.V. Ludwigshafen/Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Motorboot-Club Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Musikschule Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Männergesangverein "Liedertafel" e. V. Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Männergesangverein 1840 Lampertheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Männergesangverein CÄCILIA 1873 Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Männergesangverein Sängerbund 1892 Hüttenfeld e.V. | http://www.saengerbund-huettenfeld.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Männerkochclub "Spargelrunde" Lampertheim e.V. | http://www.spargelrunde.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Nachbarschaft der Siebenbürger Sachsen in Lampertheim und Umgebung e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Naturschutzbund Deutschland e. V. Ortsgruppe Lampertheim im Landesverband Hessen | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Odenwaldklub e.V. Ortsgruppe Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Ortsgewerbeverein Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Pool-Billard-Club "Freundschaft 77" Lampertheim e. V | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Pool-Billard-Club „L.A. Breakers“ e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Pro Hüttenfeld e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| ProCat Katzenhilfe Lampertheim e.V. | http://www.procat-katzenhilfe.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| PSV RSC Rosenhof Rosengarten e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Radsportverein RKB Solidarität Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Regatta-Gemeinschaft Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Reit- und Fahrverein Lampertheim 1932 e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Reittherapie- Villakunterbund e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Reitverein Hofheim e.V. | http://www.reitverein-hofheim.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Rotary Lampertheim -Gemeindienst- | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Schachclub `87 Hofheim/Ried | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Schachclub Lampertheim 1924 e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Schwimmgemeinschaft "Neptun" Lampertheim e. V. | http://www.SGNL.de | HTML-Terminplan | Plan: eigener Parser mit Ortsprüfung. |
| Schülerpatenschaft Räuberleiter e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Schützengesellschaft 1971 e.V. Hofheim/Ried | http://www.sg-hofheim1971.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Schützenverein 1923 - Hubertus Lampertheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Selbsthilfegruppe Schlafapnoe /Atemstillstand Kreis Bergstraße, Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Selbstverteidigungsverein Mash-ti | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Seniorenarbeitskreis Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Seniorenbeirat Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Siedlergemeinschaft Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Siedlergemeinschaft St. Michael Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Skatclub "Spargelbuben 84" e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Skatclub 2004 Hüttenfeld | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Skatclub „Spargelbuben 84“ e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Ski- und Freizeit Club Lampertheim 1983 e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| SOS 86 - Kinder von Tschernobyl Worms-Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| SPD-Ortsverein Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Sport-Club Kurpfalz 1987 Neuschloß e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Sportangler-Club 1986 Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Sportgemeinde Hüttenfeld 1946 e. V. | http://www.sg1946huettenfeld.de | Eventseiten | **bereits aktiv** `sg-huettenfeld-events` |
| Sängervereinigung 07/20 Hofheim (Ried) e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Taekwondo Black Tigers Lampertheim e.V. | http://www.black-tigers.org | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Tanz- und Gymnastikverein Rosengarten e. V. | http://www.tgv-rosengarten.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Tanzsportverein "Petticoat" 1983 e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Tauchclub Lampertheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| TC Rot-Weiß Lampertheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Techn. Hilfswerk Ortsvereinigung Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Tennis-Club 1983 Hofheim e. V. | http://www.tc-hofheim-ried.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Tennis-Club Hüttenfeld e.V. | http://www.tc-huettenfeld.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Theaterverein "Zwibur" | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Tierschutzverein Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Tischtennisclub 1957 e. V. Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Touristenverein "Die Naturfreunde", e.V. Ortsgruppe Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Turnverein 1883 e.V. Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Turnverein 1896 Hofheim/Ried e. V. | http://www.tv1896hofheim.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| VCP Siedlung AGUIA Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| VdK Ortsgruppe Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| VdK Sozialverband Hessen-Thüringen | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verband der Reservisten der Deutschen Bundeswehr e.V. RAG Ried Schießsport | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein der Freunde und Förderer der Hüttenfelder Grundschule e.V. | http://gimnazija.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Verein der Freunde und Förderer des Litauischen Gymnasiums in Hüttenfeld e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein der Freunde und Förderer des Litauischen Gymnasiums in Lampertheim-Hüttenfeld e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein der Hundefreunde SV Ortsgruppe Lampertheim 1931 e.V. | http://www.lampertheim1931.de/ | HTML-Terminseite (http://www.lampertheim1931.de/og_termine.html) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Verein der Vogelfreunde 1955 | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein der Vogelfreunde Hüttenfeld 1970 e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein für Bewegungsspiele (VFB) 1948 Lampertheim e. V. | http://www.vfb-Lampertheim.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Verein für Deutsche Schäferhunde e. V. Ortsgr. Lampertheim "Nord" | https://sv-og-lampertheim-nord.jimdo.com/ | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Verein für Deutsche Schäferhunde e.V. Ortsgruppe Lampertheim Nord | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein für Deutsche Schäferhunde Ortsgruppe Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein Lampertheimer Kegler e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein zur Förderung des Technischen Hilfswerks OV. Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Vogelverein 1951 Hofheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Volksbühne Lampertheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Wassersportverein Bergstraße e.V. | http://www.wassersportverein-bergstrasse.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Wassersportverein Lampertheim 1929 e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Wirtschafts- und Verkehrsverein Lampertheim e. V. | http://www.wuvv-net.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Wormser Ruderclub Blau-Weiß e.V. | http://www.WRCBW.de | HTML-Terminseite (https://wormser-ruderclub.de/termine/) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Ökumenischer Förderverein Hofheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |

### Bürstadt (90 Einträge im kommunalen Vereinsverzeichnis)

| Verein / Organisation | Webseite | Befund | Plan |
|---|---|---|---|
| 1. Judo-Club Bürstadt 1978 e.V. | http://www.1jcb.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| 1. Riedroder Fastnachtsclub 2010 | http://www.rfc2010.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Angelsportverein 1933 e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Anglerclub Rheinlust Bürstadt 1952 e.V. | https://acr-buerstadt.de | The Events Calendar, derzeit 0 Termine | Manifest-Eintrag `tribe-events` anlegen, sobald Termine erscheinen (Re-Scan). |
| Arbeiterwohlfahrt Ortsgruppe Bobstadt | http://www.awo-bergstrasse.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Arbeiterwohlfahrt Ortsverein Bürstadt | http://www.awo-bergstrasse.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Arbeitsgemeinschaft der Bürstädter Vereine | http://www.vereinsag.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Bewegungs- und Rehasportgemeinschaft | http://www.brsg-buerstadt.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Boxer Klub Gruppe Bergstraße | http://www.boxer-klub-bergstrasse.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Boxring Bürstadt | http://www.boxring-bürstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Brieftaubenverein "Heimatliebe" | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Brieftaubenverein "Sturmfalke" | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Brieftaubenverein "Wiederkehr" | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Bulldog- und Landmaschinen-Club | http://www.bulldogclub-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Bund der Katholischen Jugend "St. Michael" | http://www.stmichael-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Bürstädter Fastnachts Club 1978 e.V. | http://www.bfc-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Bürstädter Stenografenverein 1977 e.V. | http://www.stenografenverein-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Club der alten Säcke | www.club-der-alten-saecke-ev.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Deutsche Pfadfinderschaft St. Georg e.V. | http://www.dpsgbuerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Deutsches Rotes Kreuz - OV Bürstadt | http://www.drk-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| DGB Ortskartell | http://www.suedhessen.dgb.de | HTML-Terminseite (https://www.dgb.de/mitmachen/termine-und-aktionen/) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Diabetiker-Selbsthilfegruppe - Bürstadt | http://www.selbsthilfe-bergstrasse.de/startseite/selbsthilfegruppen/krankheit-behinderung/diabetiker-selbsthilfe-buerstadt | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Evangelische Kirchengemeinde | http://www.buerstadt-evangelisch.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Fotoclub Bürstadt | http://www.fotoclub-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Frauenselbsthilfe nach Krebs | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Freiwillige Feuerwehr Bobstadt | http://www.feuerwehr-bobstadt.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Freiwillige Feuerwehr Bürstadt | http://www.ffw-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Freiwillige Feuerwehr Riedrode | http://www.feuerwehr-riedrode.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Fußball Sport Gemeinschaft Riedrode | https://www.fsg-riedrode.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Förderverein Schillerschule Bürstadt 1997 e.V. | http://www.schillerschule-bürstadt.de/?page_id=25 | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Garten- und Naturfreunde | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Geflügelfreunde 1960 e.V. Bürstadt | http://www.gefluegelfreunde-1960-buerstadt.webnode.com | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Gesangverein "Liederkranz" 07 Bobstadt | https://bundesmusikverband.de/zelter/gesangverein-liederkranz-07-bobstadt/ | maschinenlesbarer Kalender | Prüfen und als `tribe-events`/`ical-feed` aufnehmen. |
| Gesangverein "Volkschor" | https://www.mgv-saengerlust-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Gewerbevereinigung Bürstadt-Bobstadt | http://www.gabo-online.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Heimat- und Carnevalverein 1959 e.V. Bürstadt | http://www.hcv-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Hernie Selbsthilfegruppe | https://www.hernie-buerstadt-hessen.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| IG - Saubere Umwelt | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Interessengemeinschaft Ultraleichtfliegen Bürstadt e.V. | http://www.igulb.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| JFV Bürstadt e. V. | http://www.jfv-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Judoverein "Samurai" Bürstadt | http://www.samurai-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Kaninchenzuchtverein H 18 | http://www.kzv-h18.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Kartagener Syndrom und Primäre Ciliäre Dyskinesie e.V. | http://www.kartagener-Syndrom.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Katholischer Kirchenchor "St. Josef" | http://www.stjosef-bobstadt.de | OpenCms-Mercury-Listen | **umgesetzt** `pfarrei-suedliches-ried-gottesdienste`, `pfarrei-suedliches-ried-termine` |
| Katholischer Kirchenchor "St. Michael" | https://www.kkm-buerstadt.de/ | HTML-Tabelle | **bereits aktiv** `kkm-buerstadt-events` |
| KC "Goldene 9" | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| KKM Bürstadt | http://www.kkm-buerstadt.de | HTML-Tabelle | **bereits aktiv** `kkm-buerstadt-events` |
| Kleintierzuchtverein Bobstadt 1906 e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Krabbelkäfer Bürstadt e. V. | http://www.krabbelkaefer-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Künstlerverein Bürstadt 1994 e.V. | www.kuenstlerverein-buerstadt.de | HTML-Terminseite (https://kuenstlerverein-buerstadt.de/kuenstlertreff-kvb-termine/) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Landfrauen Riedrode | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Landfrauen Verband - Ortsvereinigung Bürstadt- | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| MGV "Harmonie" 1899 Bürstadt e.V. | http://www.harmonie-buerstadt.de | HTML-Terminseite (https://www.harmonie-buerstadt.de/termine-proben) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| MGV "Sängerlust" 1894 e. V. Bürstadt | http://www.saengerlust-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Männergesangverein 1902 e.V. Bürstadt | http://www.mgv1902buerstadt.de | HTML-Terminseite (https://mgv-1902.de/veranstaltungen/) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Naturschutzbund Deutschland NABU | http://www.nabu-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Obst- und Gartenbauverein e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Ortsverband der Gehörlosen | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Palliativ- und Hospiz-Initiative im Ried e. V. | http://www.hospiz-ried.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Pfeil- und Bogen-Club Bürstadt 1995 e.V. | http://www.bogenschuetzen-buerstadt.de | Google-Kalender (iCal) | **umgesetzt** `pbc-buerstadt-calendar` |
| Pferdesportverein Bürstadt | www.pferdesportvereinbuerstadt.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Phenylketonurie | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Pro Bono Liberi | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Radfahrer Vereinigung 03 Bürstadt e.V. | http://www.rv03-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Reit- und Fahrverein Riedrode e.V. | http://www.ruf-riedrode.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Rheuma Liga | https://www.rheuma-liga-hessen.de/buerstadt | HTML-Terminseite (https://www.rheuma-liga-hessen.de/aktuelles) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Sackschdoahogger | www.ssh04.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Sainäwwel | http://www.sainaewwel.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Schachfreunde 1931 Bürstadt e.V. | http://www.sf-buerstadt.de | The Events Calendar (REST) | **umgesetzt** `sf-buerstadt-events` (nur Termine mit Ort) |
| Schlaganfall Selbsthilfe Kreis Bergstraße | https://www.schlaganfall-Selbsthilfe.org | HTML-Terminseite (https://schlaganfall-selbsthilfe.info/termine/) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Schützenverein | https://schuetzenvereinsvbuerstadt1923.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Siedlergemeinschaft II e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| SKC 1953 Bahn-frei Bürstadt e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Sozialverband Hessen-Thüringen, VdK | http://www.vdk.de/ov-buerstadt | Fremd-/Verbandsseite | nicht vereinsspezifisch; kein eigener Kalender. |
| Spiel- und Kulturkreis 50 e.V. Bürstadt | http://www.skk50-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Sportverein "Vorwärts" Bobstadt | http://www.svbobstadt.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| SV DJK Eintracht Bürstadt e.V. | http://www.eintrachtbuerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Tennisclub Bürstadt 1949 e.V. | http://www.tc-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| TG Bobstadt 1925 e.V. | http://www.tg-bobstadt.de | HTML-Terminseite (https://www.tg-bobstadt.de/veranstaltungen/) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Trommel Gruppe Bürstadt | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Turn- und Schwimmgemeinde 1955 e.V. | http://www.tsg-buerstadt.de | The Events Calendar, Orte ohne Adresse | Zurückgestellt: Orte „TSG Halle“/„Jugendraum“ ohne Adresse; nur Impressum-Adresse (Projektregel: keine Vereinsadresse als Ort). Umsetzen, sobald der Verein Ortsadressen pflegt (`tribe-events`). |
| Turnverein 1891 e. V. | http://www.tvbuerstadt.de | HTML-Tabelle | **bereits aktiv** `tv-buerstadt-events` |
| Verein für Deutsche Schäferhunde "Favorit" | https://og-buerstadt1925.wixsite.com/og-buerstadt1925 | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Verein für Deutsche Schäferhunde SV/ 1925 | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein für Heimatgeschichte Bürstadt e.V. | http://vfhg-buerstadt.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Verein für Rasensport 1910 Bürstadt e. V. | http://www.vfr-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Vereinigte Geflügel- und Farbentaubenzüchter e.V. 1903 Bürstadt | https://gzv03-buerstadt.clubdesk.com | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| VfB Bürstadt e.V. - Boulefreunde Bürstadt - "Ran an die Sau" | http://www.ran-an-die-sau.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Wanderfreunde IG | https://www.wanderfreunde-buerstadt.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Wirtschafts- und Gewerbevereinigung | http://www.wugv-buerstadt.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |

### Biblis (54 Einträge im kommunalen Vereinsverzeichnis)

| Verein / Organisation | Webseite | Befund | Plan |
|---|---|---|---|
| Angelfreunde Wattenheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| ASV "Rheinmöve" Nordheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| ASV Wasserrose Biblis e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Biblis ist Bunt e.V. | http://www.biblis-ist-bunt.de/ | My Calendar (REST), kein iCal öffentlich | Prüfen: REST `my-calendar/v1` liefert Orte? Dann eigener kleiner Adapter. |
| Brass Band Biblis e.V. | http://www.brassbandbiblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Bunte Hundepfoten Biblis e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Deutsches Rotes Kreuz, Ortsverein Biblis | http://www.drk-biblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| DFC unner uns e.V. | https://www.dfc-unner-uns.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Die Filminsel - Kommunales Kino Biblis e.V. | http://www.filminsel-biblis.de/ | The Events Calendar (REST) | **umgesetzt** `filminsel-biblis-events` |
| DLRG Ortsverband Biblis e.V. | https://www.dlrg.de/ | Fremd-/Verbandsseite | nicht vereinsspezifisch; kein eigener Kalender. |
| Eisenbahnfreunde Biblis und Umgebung e. V. | http://www.eisenbahnfreunde-biblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Freiwillige Feuerwehr Biblis | http://www.feuerwehren-biblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Freiwillige Feuerwehr Nordheim | http://www.feuerwehren-biblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Freiwillige Feuerwehr Wattenheim | http://www.feuerwehren-biblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Fußballverein Biblis 1919 e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Förderverein der Schule in den Weschnitzauen Biblis e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Förderverein KiTa "Glückskäfer" Wattenheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Förderverein KiTa "Sonnenschein e. V." | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Geflügelzuchtverein 1903 Biblis e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Gesangverein 1861-1924 e.V. Volkschor Nordheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| GV "Frohsinn" 1894 Biblis e. V. | http://www.gvfrohsinn-biblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Haus & Grund Biblis und Umgebung e.V. | http://www.hausundgrundbiblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| JFV BiNoWa 2014 e.V. | https://www.jfv-binowa.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| KAB Ortsverein Biblis e.V. | http://www.kab-biblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Kath. Kirchenmusikverein Biblis e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| KC Biwwelser Babbel Dasche 1992 e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kommunales Jugendcafe "Na Sowas" Biblis e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Landfrauenverein Nordheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| MGV Liederkranz 1920 Biblis e. V. | http://www.liederkranz-biblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| NABU Ortsgruppe und Vogelfreunde Nordheim e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Obst- und Gartenbauverein  Biblis e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Radfahrer-Verein "Vorwärts" Biblis 1923 e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Reit- und Fahrverein Biblis e. V. | http://www.ruf-biblis.de/ | HTML-Terminseite (https://www.ruf-biblis.de/termine/) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Reit- und Fahrverein Jägerhof Biblis e. V. | http://www.rfv-jaegerhof-biblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Reit- und Fahrverein Nordheim / Wattenheim e.V. | https://www.ruf-nordheim-wattenheim.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Rompin Stompin Line Dancer Biblis e. V. | https://www.rompinstompin.de/ | Kursseite | **bereits aktiv** `rompin-stompin-regular-offers` |
| Schachverein Biblis 1981 | http://www.schachverein-biblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Segelverein Biblis e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Selbsthilfegruppe LiLy`s aus ‘m Ried e.V. | http://www.shg-lilys-ausm-ried.de/ | HTML-Terminseite (https://shg-lilys-ausm-ried.de/aktuelles/) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| SG Nordheim Wattenheim 1948 e.V. | http://www.sgnowa.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| SOS Meerschweinchen e. V. | http://www.sos-meerschweinchen.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Sportschützen Biblis e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Stadtgarde Biblis 2019 e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Tennisclub Biblis 1973 e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Theater AG "Kleiner Bär & Company" e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Turngemeinde 1906 Biblis e. V. | http://www.tg-biblis.de/ | Modern Events Calendar, JSON-LD ohne Ort | Zurückgestellt: Termine ohne Ortsangabe; umsetzen (`ical-feed` über MEC-iCal), sobald Orte gepflegt werden. |
| VdK, OV Biblis | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| VdK, OV Nordheim-Wattenheim | http://www.vdk.de/ov-nordheim-wattenheim | Fremd-/Verbandsseite | nicht vereinsspezifisch; kein eigener Kalender. |
| Verein für Briefmarken und Münzkunde Biblis | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein für Heimatgeschichte Nordheim e.V. | http://www.heimatverein-nordheim.de/ | The Events Calendar (REST) | **umgesetzt** `heimatverein-nordheim-events` |
| Verein für Schäferhunde / OG Eintracht Biblis | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein für Vogel- und Naturschutz e. V. - NABU Biblis | http://www.vogelschutz-nabu-biblis.de/ | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Vogel- und Naturschutzverein Wattenheim e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Wirtschafts- und Verkehrsverein Biblis e. V. | http://www.wv-biblis.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |

### Groß-Rohrheim (45 Einträge im kommunalen Vereinsverzeichnis)

| Verein / Organisation | Webseite | Befund | Plan |
|---|---|---|---|
| Allee Boule Club "nah dran" 98 | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Angelsportclub (ASC) Eisenbahn | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Angelsportverein "Früh Auf" | http://www.asv-gross-rohrheim.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Bürger für Groß-Rohrheim e.V. | http://www.bfgr-gross-rohrheim.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| CDU-Ortsverband | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| DRK Ortsvereinigung Groß-Rohrheim | http://www.drk-bergstrasse.de | Events Manager, kreisweit, derzeit leer | Beobachten; Blutspenden laufen über `drk-blutspende-termine`. |
| Evangelische Kirchengemeinde | https://evangelisch-rohrheim.ekhn.de/ | EKD-Typo3 Textelemente | **umgesetzt** `riedbogen-gottesdienste` |
| Evangelischer Kirchenchor | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| F.C. Alemannia 1911 e.V. | http://www.fca-gross-rohrheim.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Feuerwehrverein Groß-Rohrheim e.V. | http://www.feuerwehr-gross-rohrheim.de | Eventin-Plugin (REST) | Prüfen: Eventin-REST mit Ort; dann eigener kleiner Adapter. |
| Freiwillige Feuerwehr Groß-Rohrheim | http://www.feuerwehr-gross-rohrheim.de | Eventin-Plugin (REST) | Prüfen: Eventin-REST mit Ort; dann eigener kleiner Adapter. |
| Freundeskreis der Bücherei Groß-Rohrheim e.V. | https://buecherei-freunde.de/ | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Förderverein zur Erhaltung der evangelischen Kirche e. V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Geflügelzuchtverein | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Gesangverein "Liederkranz" Groß-Rohrheim e.V. | http://www.GVLiederkranzRohrheim.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Handball-Förderverein e.V. | http://www.handball-gross-rohrheim.com | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Handharmonika-Club | http://www.hhc-akkordeon.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Heimat- und Geschichtsverein | www.rohrheimer-geschichte.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Katholische Kirchengemeinde | www.pfarrei-alfred-delp.de | OpenCms-Mercury-Listen | **umgesetzt** `pfarrei-suedliches-ried-gottesdienste`, `pfarrei-suedliches-ried-termine` |
| Katholische Kirchengemeinde Pfarrgemeinderat | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Kerwe- und Traditionsverein Rara 1987 e.V. | http://www.rohremerkerb.de | HTML-Terminseite (https://www.rohremerkerb.de/?page=aktuelles) | Eigener Parser mit Datum/Jahr/Ortsprüfung nötig; Aufwand je Seite, nur bei vollständigen Angaben. |
| Kleintierzuchtverein | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Landfrauen-Ortsverband | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| LiGR - Leben in Groß-Rohrheim e.V. | www.lebeningrossrohrheim.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Musikkiste Groß-Rohrheim e.V. | http://www.musikkiste.net | The Events Calendar (REST) | **bereits aktiv** `musikkiste-gross-rohrheim-events` |
| Obst- und Gartenbauverein | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Ortsbauernverband | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Reit- und Fahrverein | http://www.ruf-grossrohrheim.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| Rohrheimer Blasmusik e.V. | http://www.rohrheimer-blasmusik.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Schulelternbeirat Lindenhofschule Groß-Rohrheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Schulförderverein der Lindenhofschule Groß-Rohrheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Schützenverein | http://www.schuetzenverein1972@outlook.de | kein öffentlicher Terminkalender gefunden | Kein Kalender; quartalsweise neu scannen. Termine laufen ggf. über kommunale Kalender. |
| SPD-Ortsverein | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Sportfischerclub Groß-Rohrheim 1983 e.V. | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Tauchclub 07 Groß-Rohrheim | http://www.tc-gross-rohrheim.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Tennis-Club | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Tisch-Tennis-Förderverein | http://www.ttc.rohrem.de | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| TTC EWR Groß-Rohrheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Turnverein 1906 Groß-Rohrheim e.V. | http://www.tv-grossrohrheim.de | The Events Calendar, derzeit 0 Termine | Manifest-Eintrag `tribe-events` anlegen, sobald Termine erscheinen (Re-Scan). |
| VdK Hessen Ortsgruppe Groß-Rohrheim | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein der Hundefreunde Groß-Rohrheim e.V. | https://vdh-gross-rohrheim.jimdo.com | nicht erreichbar / veraltet | Aktuelle Adresse ermitteln (Verzeichnis veraltet), dann neu scannen. |
| Verein für Bewegungsförderung und Sport 1963 e.V. (VfB Groß-Rohrheim) | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Verein zur Förderung der kirchenmusikalischen Arbeit in der Evangelischen Kirchengemeinde | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Vogelschutz- und Zuchtverein | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
| Wirtschaftsvereinigung | – | keine Webseite im Verzeichnis | Termine ggf. über kommunale Kalender (bereits erfasst). |
