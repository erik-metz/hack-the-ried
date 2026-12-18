# Station 1: Überblick – ein Monorepo für alles

Ein **Repository** (kurz *Repo*) ist ein Projektordner mit Gedächtnis: Git merkt sich
jede Änderung, wer sie gemacht hat und warum. HackTheRied ist ein **Monorepo**. Alles
liegt in **einem** Repository, von der Website bis zur Firmware der Sensorbox.

## Die wichtigsten Ordner

| Ordner | Inhalt |
| --- | --- |
| `www/hack-the-ried/` | die Website (Frontend) |
| `www/vps/` | der Server: API, Datenbank, Datensammler (Backend) |
| `hardware/` | Firmware, Gateway, Gehäuse-Konstruktion |
| `3d-parts/` | fertige Druckdateien für den 3D-Drucker |
| `docs/` | Dokumentation: Architektur, API, Datenquellen |
| `.github/workflows/` | Automatik: Tests und Veröffentlichung bei jeder Änderung |

Ganz oben im Repository liegt die `README.md`. GitHub zeigt sie automatisch unter der
Dateiliste an. Sie ist die Visitenkarte des Projekts.

## Architektur in einem Bild

In der Projektübersicht gibt es eine kleine Zeichnung aus Textzeichen. Sie zeigt den
Weg der Daten: **Sensoren und externe Quellen → VPS (Server) → Website und
öffentliche API**. Diese Kette wirst du in den nächsten Stationen Glied für Glied
kennenlernen.

## Deine Spur

Öffne die Projektübersicht beim Tag `entdecker-2026`:

<https://github.com/erik-metz/hack-the-ried/blob/entdecker-2026/docs/project-overview.md>

Im Abschnitt **„Zweck und aktueller Umfang“** steht, was eine Abfrage der
Datenbank an einem bestimmten Tag im Oktober 2026 ergeben hat: wie viele sichtbare
Sensoren, wie viele **unterschiedliche Messgrößen** und wie viele Kombinationen. Lies
genau. Die Quest fragt nach einer dieser Zahlen.

Schau dir außerdem den Abschnitt **„Architektur und Betrieb“** an. Er ist die
Landkarte für die nächsten Stationen.

[← Zurück zur Übersicht](README.md) · [Weiter zu Station 2: Frontend →](02-frontend.md)
