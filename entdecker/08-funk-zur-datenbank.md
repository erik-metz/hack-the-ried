# Station 8: Vom Funk zur Datenbank

Jetzt setzen wir alles zusammen. So reist ein Messwert von der Sensorbox bis auf die
Karte:

```text
Sensor ──I²C──► RAK3112 ──LoRa-Funk──► Gateway ──Internet──► The Things Network
                                                                 │ Webhook (HTTPS)
                                                                 ▼
          Karte ◄── Website ◄── API ◄── Datenbank ◄── HackTheRied-API (VPS)
```

## Schritt für Schritt

1. **Messen**: Die Firmware liest die Sensoren aus.
2. **Packen**: Alle Werte werden in ein möglichst kleines Paket aus Bytes gepackt.
   Funkzeit ist kostbar. Jedes Byte zählt.
3. **Funken**: Der RAK3112 sendet das Paket als **Uplink**. Jedes Gateway in
   Reichweite empfängt es.
4. **Weiterleiten**: The Things Network (TTN) prüft, entschlüsselt und **dekodiert**
   das Paket mit einem kleinen JavaScript-Programm, dem *Payload Formatter*. Aus Bytes
   werden lesbare Werte wie `{"metric": "temperature", "value": 18.5}`.
5. **Abliefern**: TTN schickt das Ergebnis per **Webhook** an die HackTheRied-API.
   Ein Webhook ist eine automatische HTTP-Anfrage: „Hallo API, hier ist ein neues
   Paket!“
6. **Speichern**: Die API prüft Absender und Inhalt und schreibt die Werte in die
   Datenbank. Ab jetzt kannst du sie über `/api/v1/telemetry/raw` abfragen.

## Ports im Funk: FPort

Ein LoRaWAN-Paket trägt eine kleine Nummer, den **FPort** (*Frame Port*). Er sagt dem
Empfänger, **welche Art** von Paket ankommt, ähnlich wie ein Betreff in einer E-Mail.
So kann dieselbe Webhook-Adresse Messwerte, GPS-Positionen und Rückmeldungen von
Firmware-Updates auseinanderhalten.

## Deine Spur

Öffne die Beschreibung des TTN-Empfangs beim Tag `entdecker-2026`:

<https://github.com/erik-metz/hack-the-ried/blob/entdecker-2026/www/vps/ttn-sensor-ingestion.md>

Ganz oben steht die Adresse, an die TTN die Pakete schickt. Etwas weiter unten
steht, welcher **FPort** zur **Speicherung von Sensormesswerten** geleitet wird.
Welche Nummer ist es?

[← Station 7](07-sensoren.md) · [Weiter zu Station 9: Gehäuse →](09-gehaeuse.md)
