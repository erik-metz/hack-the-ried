# Station 6: Gateway – die Funkstation

Sensorboxen wie Lora funken mit **LoRa** (*Long Range*): sehr sparsam, über mehrere
Kilometer, aber mit wenig Daten pro Paket. Das Funkverfahren heißt **LoRaWAN**, das
Frequenzband in Europa **EU868** (um 868 MHz). Damit die Pakete ins Internet kommen,
braucht es ein **Gateway**: eine Empfangsstation, die alles hört, was in ihrer Nähe
funkt, und es an einen Netzwerkserver weiterreicht.

## Das HackTheRied-Gateway

Die Bauanleitung liegt in
[`hardware/gateway/`](https://github.com/erik-metz/hack-the-ried/tree/entdecker-2026/hardware/gateway):

- Hardware: ein **Raspberry Pi 4** mit einem **RAK2287**-Funkmodul (Konzentrator),
  das viele Kanäle gleichzeitig abhören kann.
- Software: **Basics Station**, ein bewährtes Programm, das die Funkpakete an
  **The Things Network (TTN)** weiterleitet. Es läuft in einem Docker-Container,
  den GitHub Actions baut (Station 5).
- Ein Zusatzprogramm puffert empfangene Pakete, falls das Internet kurz ausfällt.

## Wie das Gateway mit TTN spricht

Das Gateway hält eine dauerhafte, verschlüsselte Verbindung zum TTN-Server, eine
**WebSocket**-Verbindung. Ihre Adresse beginnt deshalb mit `wss://` (WebSocket
Secure). Hinter dem Rechnernamen folgt nach einem Doppelpunkt die **Portnummer**.
Ein Port ist wie eine Zimmernummer in einem großen Haus: Der Rechner ist das Haus,
der Port sagt, welcher Dienst darin gemeint ist. Webseiten nutzen zum Beispiel
Port 443.

Zugangsschlüssel stehen übrigens **nicht** im Repository, sondern nur in einer
lokalen Datei `.env` auf dem Pi. Im Repo liegt nur eine Vorlage mit Platzhaltern.

## Deine Spur

Öffne die Anleitung des Gateways beim Tag `entdecker-2026`:

<https://github.com/erik-metz/hack-the-ried/blob/entdecker-2026/hardware/gateway/README.md>

Im Abschnitt **„Vorbereitung auf dem Pi“** steht, welcher **Default-Endpunkt** für
die Verbindung zu TTN vorgesehen ist. Welche **Portnummer** steht darin? Zur
Gegenprobe: Dieselbe Adresse findest du auch in
[`hardware/gateway/compose.yml`](https://github.com/erik-metz/hack-the-ried/blob/entdecker-2026/hardware/gateway/compose.yml)
bei `TC_URI`.

[← Station 5](05-ci-ghcr.md) · [Weiter zu Station 7: Sensoren →](07-sensoren.md)
