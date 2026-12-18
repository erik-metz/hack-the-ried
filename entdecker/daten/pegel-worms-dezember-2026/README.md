# Übungsdaten: Wasserstände 1.–17. Dezember 2026

Diese drei **Parquet-Dateien** sind eine unveränderte Kopie eines Downloads von der
HackTheRied-Datenseite. Sie liegen hier, damit alle mit **genau denselben Daten**
üben können, auch in ein paar Monaten noch.

| Einstellung | Wert |
| --- | --- |
| Quelle | <https://hack-the-ried.de/daten> → „Thema & Zeitraum wählen“ |
| Thema | Wasserstände & Abfluss (`topic=water`) |
| Zeitraum | 01.12.2026 bis 17.12.2026 (UTC-Tage, einschließlich) |
| Format | Parquet (ZIP) |
| API-Adresse | `https://hack-the-ried.duckdns.org/api/v1/downloads?topic=water&start=2026-12-01&end=2026-12-17&format=parquet` |
| Erzeugt | 18.12.2026, 21:39 UTC (siehe `manifest.json`) |

## Die drei Tabellen

| Datei | Inhalt |
| --- | --- |
| `entities.parquet` | **Objekte**: Pegel und Sensoren mit Name und Typ |
| `measurement_definitions.parquet` | **Messgrößen**: was an welchem Objekt gemessen wird, mit Einheit |
| `readings.parquet` | **Messwerte**: Zeitpunkt (UTC) und Wert |

Verknüpft sind sie über Kennungen:
`readings.measurement_id` → `measurement_definitions.id`, und
`measurement_definitions.entity_id` → `entities.id`.

Messwerte stehen als **Text** in der Spalte `value`, damit keine Nachkommastelle
verloren geht. Zum Rechnen wandelst du sie um, zum Beispiel mit `value::DOUBLE`.

## Direkt im Browser öffnen

In der DuckDB-Shell im Browser (<https://shell.duckdb.org>) kannst du die Dateien
ohne Download direkt über ihre Adresse lesen:

```sql
SELECT * FROM 'https://raw.githubusercontent.com/erik-metz/hack-the-ried/entdecker-2026/entdecker/daten/pegel-worms-dezember-2026/readings.parquet' LIMIT 10;
```

Für die anderen beiden Tabellen tauschst du nur den Dateinamen am Ende aus.

Lizenzen und Namensnennung der einzelnen Datenquellen stehen auf
<https://hack-the-ried.de/quellen>.

[← Zurück zur Übersicht](../../README.md)
