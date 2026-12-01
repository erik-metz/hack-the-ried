# EWR Trinkwasser (Wasserwerk Bürstadt)

Quelle `ewr-drinking-water`, Adapter `ewr-drinking-water` (`drinking_water.py`).

Die Seite https://www.ewr-netz.de/unternehmen/ueber-uns/standorte/wasserwerk/ wird alle sechs Stunden abgerufen. Veröffentlicht werden:

| Datensatz | Inhalt | Gültigkeit |
| --- | --- | --- |
| `environment/drinking-water/status` | Trinkwasser-Ampel (`green`/`yellow`/`red`) für das Wasserwerk Bürstadt (Bürstadt, Lampertheim, Worms ohne die über Osthofen versorgten Stadtteile), Härtebereich und Verweis auf die aktuelle Analyse | `max_age_seconds` (2 Tage) ab Abruf |
| `environment/drinking-water/analysis` | Parameterzeilen der verlinkten Kundenanalyse Worms (PDF): Parameternummer, Einheit, Messwert, Kennzeichen „unter Bestimmungsgrenze“, Grenzwert und Probenahmemonat | `analysis_max_age_seconds` (400 Tage) ab Veröffentlichungsdatum im Dateinamen |

Regeln:

- Die Ampel wird nur aus dem Satz „steht die EWR-Trinkwasser-Ampel auf GRÜN|GELB|ROT“ gelesen. Fehlt er, schlägt der Lauf fehl und der letzte Stand bleibt bis zum Ablauf sichtbar.
- Die Analyse muss mindestens Nitrat, pH-Wert, Leitfähigkeit und Gesamthärte enthalten, sonst wird nichts veröffentlicht. Werte mit `<` stehen für die Bestimmungsgrenze, nicht für einen Messwert (`below_detection_limit: true`).
- Die Ampel beschreibt die Versorgungslage, keine Grundwasserstände. Die Analyse für Ibersheim (andere Herkunft, außerhalb der Region) wird nicht übernommen.
