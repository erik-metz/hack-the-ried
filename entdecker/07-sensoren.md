# Station 7: Sensoren – was in der Box misst

Eine HackTheRied-Sensorbox besteht aus einem **Mikrocontroller mit Funkmodul** und
mehreren kleinen **Sensorplatinen**. Die Firmware, also das Programm auf dem
Mikrocontroller, liegt in
[`hardware/sensor-node/rak3112/`](https://github.com/erik-metz/hack-the-ried/tree/entdecker-2026/hardware/sensor-node/rak3112).

## Die Hauptdarsteller

| Bauteil | Aufgabe |
| --- | --- |
| **RAK3112** | Mikrocontroller (ESP32-S3) mit LoRa-Funkchip (SX1262), das Gehirn der Box |
| **SHT41** | Temperatur und relative Luftfeuchtigkeit |
| **LTR390** | UV-Strahlung (daraus der UV-Index) und Umgebungslicht in Lux |
| **INA226** | Strom- und Spannungsmessung: Wie viel Energie verbraucht die Box? |

Größere Testboxen hatten noch mehr an Bord: CO₂ (SCD41), Feinstaub (SPS30),
Gassensoren (SGP41, BME688) und ein Mikrofon.

## I²C: ein Bus für viele Sensoren

Die Sensoren hängen alle an denselben zwei Leitungen: **SDA** (Daten) und **SCL**
(Takt). Dieses System heißt **I²C** (sprich „I-Quadrat-C“). Damit der Mikrocontroller
weiß, mit wem er gerade spricht, hat jeder Sensor eine feste **Adresse**. Adressen
werden meist **hexadezimal** geschrieben, mit `0x` davor, zum Beispiel `0x10`. Wie
bei Hausnummern in einer Straße dürfen zwei Sensoren am selben Bus nicht dieselbe
Adresse haben.

## Versionen

Jede Firmware-Version liegt in einem eigenen Ordner (`v1/`, `v2/`, … `v15/`). Die
Versionsnummer wird sogar in jedem Funkpaket mitgeschickt. Das README im Ordner
`rak3112/` erzählt die Geschichte: Mit welcher Version kam welcher Sensor dazu?

## Deine Spur

Öffne das README der Firmware beim Tag `entdecker-2026`:

<https://github.com/erik-metz/hack-the-ried/blob/entdecker-2026/hardware/sensor-node/rak3112/README.md>

Im Abschnitt **„Build and flash“** wird beschrieben, welche Firmware-Version welchen
Sensor an welcher **I²C-Adresse** ausliest. Finde die Stelle, an der der **LTR390**
dazukommt. Welche Adresse hat er? Schreib sie mit `0x` davor.

Zur Gegenprobe zeigt auch die Stückliste auf <https://hack-the-ried.de/sensor-bauen>
die I²C-Adressen an.

[← Station 6](06-gateway.md) · [Weiter zu Station 8: Vom Funk zur Datenbank →](08-funk-zur-datenbank.md)
