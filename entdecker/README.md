# Entdeckertour durch das HackTheRied-Repository

Willkommen! Diese Dateien gehören zur **HackTheRied Quest**, einer Entdeckertour vom
24. Dezember 2026 bis zum Hackathon am 18. Februar 2027. Sie führen dich Station für
Station durch dieses Repository und erklären dabei, wie HackTheRied von innen
funktioniert: von der Website über den Server und die Datensammler bis zur
Sensorbox mit Funkmodul.

Du brauchst **kein GitHub-Konto**. Alles hier kannst du im Browser lesen.

## Ein fester Stand: der Tag `entdecker-2026`

Software verändert sich ständig. Damit die Hinweise und Antworten der Quest
dauerhaft gleich bleiben, zeigen alle Links auf einen festen Stand des
Repositorys: den **Tag** `entdecker-2026`. Ein Tag ist wie ein Lesezeichen auf
einen bestimmten Zeitpunkt in der Geschichte des Codes.

- Startpunkt dieser Tour beim Tag:
  <https://github.com/erik-metz/hack-the-ried/tree/entdecker-2026/entdecker>
- Oben links auf GitHub siehst du, welcher Stand gerade angezeigt wird
  (Branch `main` oder Tag `entdecker-2026`). Bleib für die Quest beim Tag.

## So liest du ein Repository

- **Ordner** klickst du an wie im Datei-Explorer.
- **Markdown-Dateien** (`.md`) zeigt GitHub als formatierten Text an.
- In **Programmdateien** helfen dir die Zeilennummern links. Mit der Taste `t`
  öffnet GitHub eine Dateisuche, mit Strg+F (Cmd+F) suchst du im Browser.
- Über „Raw“ siehst du eine Datei als reinen Text.
- Du darfst eine KI um Hilfe bitten: Kopiere einen Dateiausschnitt hinein und frag,
  was er bedeutet.

## Die Stationen

| Nr. | Station | Thema |
| --- | --- | --- |
| 1 | [Überblick](01-ueberblick.md) | Was steckt in diesem Repository? |
| 2 | [Frontend](02-frontend.md) | Die Website: Next.js auf Vercel |
| 3 | [Server](03-server.md) | Der VPS: Docker Compose, FastAPI, TimescaleDB, Nginx |
| 4 | [Sammler](04-sammler.md) | Wie Daten aus aller Welt ins Ried kommen |
| 5 | [Automatik](05-ci-ghcr.md) | GitHub Actions und die Container-Registry GHCR |
| 6 | [Gateway](06-gateway.md) | Die LoRaWAN-Funkstation auf dem Dach |
| 7 | [Sensoren](07-sensoren.md) | Was in der Sensorbox misst |
| 8 | [Vom Funk zur Datenbank](08-funk-zur-datenbank.md) | Der Weg eines Funkpakets |
| 9 | [Gehäuse](09-gehaeuse.md) | 3D-Druck für draußen |
| – | [Daten zum Üben](daten/pegel-worms-dezember-2026/README.md) | Parquet-Dateien für die ersten SQL-Abfragen |

Jede Station erklärt ein Stück Technik und schickt dich dann in eine **echte
Projektdatei**. Dort findest du, was die Quest von dir wissen will. Die Antworten
stehen nicht in diesen Hinweisdateien, sondern im Projekt selbst.

Viel Spaß beim Entdecken – und bis zum Hackathon im KAMÜ in Bürstadt!
