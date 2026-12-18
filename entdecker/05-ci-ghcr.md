# Station 5: Automatik – GitHub Actions und GHCR

Wenn jemand im Projekt etwas ändert, passiert danach eine Menge **automatisch**. Das
nennt man **CI/CD**: *Continuous Integration* (jede Änderung wird sofort geprüft) und
*Continuous Delivery* (geprüfte Software wird fertig verpackt).

## Workflows

Die Automatik steckt im Ordner
[`.github/workflows/`](https://github.com/erik-metz/hack-the-ried/tree/entdecker-2026/.github/workflows).
Jede Datei darin ist ein **Workflow** im Format YAML. Ein Workflow sagt:

- `on:` – **wann** er startet, z. B. bei einem `push` auf den Branch `main`,
  oft nur, wenn bestimmte Pfade betroffen sind (`paths:`),
- `jobs:` – **was** passieren soll, aufgeteilt in Aufgaben,
- `runs-on:` – **auf welchem Rechner** eine Aufgabe läuft. GitHub stellt dafür
  frische virtuelle Maschinen bereit, sogenannte **Runner**,
- `steps:` – die einzelnen Schritte: Code holen, Tests starten, Container bauen.

## GHCR: das Lager für Container

Erinnerst du dich an die Container aus Station 3? Ihre fertigen Abbilder (Images)
werden in der **GitHub Container Registry (GHCR)** unter `ghcr.io/…` abgelegt. Der
Server lädt sie von dort. Wichtig: Ein neues Image im Lager heißt noch **nicht**,
dass es auf dem Server läuft. Auf dem VPS wird bei HackTheRied bewusst
kontrolliert und von Hand aktualisiert.

## Rechner-Architekturen

Die meisten Runner sind normale PCs mit **x86**-Prozessoren. Das HackTheRied-Gateway
ist aber ein **Raspberry Pi** mit einem **ARM**-Prozessor, wie in Handys. Damit das
Gateway-Image garantiert auf dem Pi läuft, wird es auf einem passenden ARM-Runner
gebaut und getestet.

## Deine Spur

Öffne den Workflow für das Gateway beim Tag `entdecker-2026`:

<https://github.com/erik-metz/hack-the-ried/blob/entdecker-2026/.github/workflows/gateway.yml>

Lies zuerst `on:` – bei welchen Änderungen startet er? Suche dann den Job unter
`jobs:` und die Zeile **`runs-on:`**. Auf welchem Runner läuft der Gateway-Workflow?
Schreib den Namen genau so ab, wie er dasteht.

[← Station 4](04-sammler.md) · [Weiter zu Station 6: Gateway →](06-gateway.md)
