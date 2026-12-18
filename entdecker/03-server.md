# Station 3: Server – der VPS

Die API, die du in den Quests abgefragt hast, läuft auf einem gemieteten Server im
Internet, einem **VPS** (*Virtual Private Server*). Der Code dafür liegt in
[`www/vps/`](https://github.com/erik-metz/hack-the-ried/tree/entdecker-2026/www/vps).

## Container: Programme in Kisten

Auf dem VPS laufen viele Programme gleichzeitig: die API, die Datenbank, ein
Webserver und rund zwanzig Datensammler. Damit sie sich nicht in die Quere kommen,
steckt jedes in einem eigenen **Container**. Ein Container ist wie eine
Umzugskiste, in der ein Programm samt allem, was es braucht, verpackt ist. Die
Technik dafür heißt **Docker**.

Welche Container zusammen laufen, beschreibt eine einzige Datei:
**`docker-compose.yml`**. Jeder Eintrag unter `services:` ist ein Container. Wichtige
Zeilen darin:

- `image:` – aus welchem fertigen Abbild der Container entsteht,
  geschrieben als `name:version`,
- `environment:` – Einstellungen, z. B. wie oft ein Sammler Daten abholt,
- `depends_on:` – welche anderen Container vorher laufen müssen.

## Die wichtigsten Dienste

| Dienst | Aufgabe |
| --- | --- |
| `timescaledb` | die **Datenbank**: PostgreSQL mit der Erweiterung TimescaleDB für Zeitreihen |
| `backend-api` | die **API**, geschrieben in Python mit **FastAPI** |
| `nginx` | der **Türsteher**: nimmt Anfragen aus dem Internet über HTTPS an und leitet sie weiter |
| `…-collector` | die **Datensammler** (nächste Station) |

Die Datenbank ist von außen **nicht** erreichbar. Nur die API und die Sammler
dürfen mit ihr sprechen. Das ist ein wichtiges Sicherheitsprinzip.

## Deine Spur

Öffne die Compose-Datei beim Tag `entdecker-2026`:

<https://github.com/erik-metz/hack-the-ried/blob/entdecker-2026/www/vps/docker-compose.yml>

Suche den Dienst **`timescaledb`** und dort die Zeile `image:`. Hinter dem
Doppelpunkt steht ein Versions-Tag, das aus zwei Teilen besteht: der Version von
TimescaleDB und, nach einem Bindestrich, der PostgreSQL-Version (`pg…`). Die Quest
fragt nach der **TimescaleDB-Version** – das ist der Teil **vor** dem Bindestrich.
(Den langen Teil ab `@sha256:` brauchst du nicht. Er ist ein Fingerabdruck, der
garantiert, dass immer genau dasselbe Abbild geladen wird.)

[← Station 2](02-frontend.md) · [Weiter zu Station 4: Sammler →](04-sammler.md)
