# Station 9: Gehäuse – 3D-Druck für draußen

Elektronik und Regen vertragen sich nicht. Gleichzeitig müssen Luftsensoren **Luft**
bekommen und der UV-Sensor **Sonne**. Das Gehäuse der Sensorbox ist deshalb ein
kleines Ingenieursrätsel.

## Zwei Räume in einer Box

- **Unten** ein **belüfteter** Raum mit feinen Sieben: Hier sitzen die Luftsensoren.
- **Oben** ein **trockener** Raum: Hier sitzen Funkmodul und Elektronik. Unter einem
  kleinen **Quarzglasfenster** im Dach liegt der UV-Sensor, denn normales Glas und
  viele Kunststoffe schlucken einen großen Teil des UV-Lichts.
- Eine **Dichtung** aus weichem Kunststoff zwischen Gehäuse und Deckel hält das
  Wasser draußen.

## Gedruckt, nicht gekauft

Alle Kunststoffteile kommen aus dem 3D-Drucker. Nur Schrauben, Glas und ein paar Kleinteile werden gekauft. Gedruckt wird mit zwei Kunststoffen:

- **PETG**: fest und wetterbeständig, für Gehäuse, Deckel und Halter.
- **TPU**: gummiartig und flexibel, für Dichtungen und kleine Niete, mit denen die
  Platinen einfach eingeklickt werden.

Die Konstruktion ist **Code**: Ein Python-Programm in
[`hardware/enclosure/`](https://github.com/erik-metz/hack-the-ried/tree/entdecker-2026/hardware/enclosure)
berechnet die Formen. Ändert man eine Zahl, entsteht ein neues Gehäuse. Die fertigen
Druckdateien (STL) liegen in
[`3d-parts/sensor/v1/`](https://github.com/erik-metz/hack-the-ried/tree/entdecker-2026/3d-parts/sensor/v1).
Dort gibt es sogar eine 3D-Ansicht zum Drehen.

## Deine Spur

Öffne die Anleitung zu den Druckdateien beim Tag `entdecker-2026`:

<https://github.com/erik-metz/hack-the-ried/blob/entdecker-2026/3d-parts/sensor/v1/README.md>

Lies die Abschnitte **„Kaufteile“** und **„Aufbau“**. Mit wie vielen
**M3-Schrauben** wird der **Deckel** angezogen?

[← Station 8](08-funk-zur-datenbank.md) · [Zurück zur Übersicht](README.md)
