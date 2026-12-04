# Halterproben SPS30, Mikrofon und LTR390

Diese Proben ersetzen die R7-Halter. Deren Rastnasen hatten waagerechte
Unterseiten. Beim SPS30 war der Federarm außerdem mit dem Befestigungsring
verschmolzen und konnte nicht federn. Die übrigen R7-Träger mit Ringen bei
`w / 2 + 4` nutzen dieselbe Konstruktion und werden nicht mehr gedruckt.

- **SPS30:** Grundplatte und vier liegend gedruckte Clips im Schwalbenschwanz.
- **Mikrofon und LTR-Kassette:** freie Federarme, Nasen mit 45°-Unterseite.
- **LTR-Führung:** R7-Schienen ohne Gehäuse, aufrecht gedruckt. Die Raste ist
  eine rund 4 mm lange, beidseitig aufliegende Brücke.

```sh
python build.py /pfad/zum/R7-paket /pfad/ausgabe
```

Das Skript prüft freie Überhänge je Schicht, Kollisionen, Halt beim Anheben und
den Einschubweg der Kassette. Federkraft und Passung zeigt erst der Druck.
