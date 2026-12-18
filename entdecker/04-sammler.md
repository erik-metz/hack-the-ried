# Station 4: Sammler – Daten aus aller Welt

Woher kennt HackTheRied den Spritpreis in Bürstadt, den Wasserstand in Worms oder
die Luftqualität in Lampertheim? Von den **Datensammlern** (englisch *collectors*).

## Was ein Sammler tut

Ein Sammler ist ein kleines Python-Programm in einem eigenen Container. Es läuft in
einer Endlosschleife:

1. **Abrufen**: Daten bei einer Quelle anfragen, z. B. bei Tankerkönig oder PEGELONLINE.
2. **Prüfen und umwandeln**: Sind die Werte plausibel? Stimmen die Einheiten?
3. **Speichern**: die Werte in die Datenbank schreiben.
4. **Warten**: eine festgelegte Zeit schlafen, dann von vorn.

Jeder Sammler hat seinen eigenen Ordner unter
[`www/vps/`](https://github.com/erik-metz/hack-the-ried/tree/entdecker-2026/www/vps),
zum Beispiel `fuel-collector/`, `uba-collector/` oder `environment-collector/`. In
fast jedem gibt es dieselben Dateien:

| Datei | Aufgabe |
| --- | --- |
| `config.py` | Einstellungen lesen (z. B. aus Umgebungsvariablen) |
| `source.py` | bei der Quelle abrufen |
| `normalize.py` | prüfen und in ein einheitliches Format bringen |
| `storage.py` | in die Datenbank schreiben |
| `main.py` | die Schleife, die alles zusammenhält |

## Umgebungsvariablen und Standardwerte

Einstellungen stehen nicht fest im Code, sondern kommen aus **Umgebungsvariablen**.
In Python sieht das so aus:

```python
wert = os.getenv("NAME_DER_VARIABLE", "standardwert")
```

Ist die Variable gesetzt, gilt ihr Wert. Sonst gilt der **Standardwert** hinter dem
Komma. So kann man denselben Code mit anderen Einstellungen betreiben, ohne ihn zu
ändern. Geheimnisse wie API-Schlüssel kommen ebenfalls über Umgebungsvariablen und
stehen **nie** im Repository.

## Deine Spur

In Quest 11 hast du Spritpreise abgefragt. Jetzt siehst du, wie sie geholt werden.
Öffne die Einstellungen des Tankstellen-Sammlers beim Tag `entdecker-2026`:

<https://github.com/erik-metz/hack-the-ried/blob/entdecker-2026/www/vps/fuel-collector/config.py>

Der Sammler fragt Tankstellen in einem **Umkreis** um einen Mittelpunkt im Ried ab.
Suche die Umgebungsvariable für den Suchradius (Tipp: Sie enthält `RADIUS`). Welcher
**Standardwert in Kilometern** steht dort? Schau dir gleich auch an, wie oft der
Sammler standardmäßig abfragt (`POLL_SECONDS`).

[← Station 3](03-server.md) · [Weiter zu Station 5: Automatik →](05-ci-ghcr.md)
