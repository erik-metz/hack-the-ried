// Inhalt der bebilderten Aufbauanleitung (/sensor-bauen/aufbau). Die Bilder erzeugt
// hardware/sensor-node/v2/aufbau/render.mjs aus dem 3D-Modell der Sensorbox.
import farben from "./aufbauFarben.json";

export type Ader = "rot" | "blau" | "weiss" | "gruen" | "orange" | "gelb" | "lila" | "frei";
export type IconName = "brille" | "kolben" | "zinn" | "seitenschneider" | "abisolierer" | "inbus" | "kleber" | "multimeter" | "stift" | "schluessel" | "matte" | "lueften" | "heiss" | "antenne" | "hand" | "klick" | "auge" | "drehen" | "pause" | "team" | "laptop" | "usb" | "karte" | "schrauben" | "wasser" | "schloss";

export interface Karte { bild?: string; icon?: IconName; titel: string; unter?: string; anzahl?: number; art?: "gut" | "schlecht"; pfeilNr?: number }
export interface Hinweis { icon: IconName; text: string; art?: "achtung" | "offen" }
export interface Seite {
  kapitel: KapitelId;
  titel: string;
  /** Bauschritt: bekommt eine laufende Nummer. */
  schritt?: boolean;
  bild?: string;
  bildText?: string;
  /** Teilekasten oben links wie bei Klemmbausteinen. */
  teile?: Karte[];
  karten?: Karte[];
  spalten?: number;
  haken?: boolean;
  pins?: { links: string; rechts: string; reihen: [pin: string, ader: Ader, ziel: string][] };
  /** Befehl für das Terminal, steht groß unter den Karten. */
  befehl?: string;
  hinweise?: Hinweis[];
}

export type KapitelId = keyof typeof KAPITEL;
export const KAPITEL = {
  start: { name: "Start", farbe: "#475569" },
  loeten: { name: "Löten", farbe: "#c2410c" },
  programm: { name: "Programm", farbe: "#0369a1" },
  kiste: { name: "Gehäuse", farbe: "#0f766e" },
  sensoren: { name: "Sensoren", farbe: "#1d4ed8" },
  kabel: { name: "Kabel", farbe: "#7e22ce" },
  test: { name: "Test", farbe: "#a16207" },
  zu: { name: "Schließen", farbe: "#be123c" },
  draussen: { name: "Aufhängen", farbe: "#15803d" },
} as const;

const TEILFARBEN = farben.teile as Record<string, { farbe: string; name: string }>;
export const FARBEN_VORLAEUFIG = farben.vorlaeufig;
const f = (teil: string) => TEILFARBEN[teil].name;

export const ADERFARBE: Record<Ader, string> = { rot: "#e5383b", blau: "#2f6fed", weiss: "#ffffff", gruen: "#1fa35c", orange: "#ff8c42", gelb: "#ffd23f", lila: "#9b6dd6", frei: "transparent" };

const halter = (n: string): Karte => ({ bild: `teil-halter-${n}`, titel: `Halter ${n}`, unter: f(`Halter ${n}`), anzahl: 1 });
const BUS = { plus: "Bus rot · 3,3 V", minus: "Bus blau · GND", sda: "Bus weiß · SDA", scl: "Bus grün · SCL" };

const kabelSeite = (titel: string, bild: string, reihen: [string, Ader, string][], hinweise?: Hinweis[], rechts = "Busplatine"): Seite =>
  ({ kapitel: "kabel", schritt: true, titel: `${titel} anschließen`, bild: `kabel-${bild}`, bildText: `Kabelweg von ${titel} im Gehäuse`, pins: { links: titel, rechts, reihen }, hinweise });

// Messkarten: überall gleich aufgebaut (einstellen, Spitzen anlegen, Ergebnis)
const PIEPEN: Karte = { bild: "mess-piep", titel: "1 · Auf Piepen stellen", unter: "Strom ist ab" };
const KEIN_PIEP: Karte = { bild: "mess-piep", titel: "Kein Piep", unter: "Anzeige 1 oder OL", art: "gut" };
const PIEP = (unter: string): Karte => ({ bild: "mess-verbunden", titel: "Piep!", unter, art: "schlecht" });

export const SEITEN: Seite[] = [
  { kapitel: "start", titel: "Sensorbox", bild: "titel", bildText: "Fertige Sensorbox mit Antenne" },
  { kapitel: "start", titel: "So liest du die Bilder", spalten: 4, karten: [
    { bild: "teil-niet", titel: "Teilekasten", unter: "Das brauchst du jetzt", anzahl: 2 },
    { bild: "niet-SCD41", titel: "Orange Linie", unter: "Dieses Teil ist neu" },
    { icon: "klick", titel: "Klick", unter: "Drücken, bis es einrastet" },
    { icon: "drehen", titel: "Drehen", unter: "Nur mit der Hand" },
    { icon: "auge", titel: "Prüfen", unter: "Erst schauen, dann weiter" },
    { icon: "heiss", titel: "Heiß", unter: "Nicht anfassen" },
    { icon: "pause", titel: "Warten", unter: "Abkühlen oder trocknen" },
    { icon: "team", titel: "Hilfe holen", unter: "Fragen ist immer gut" },
  ] },
  { kapitel: "start", titel: "In acht Etappen zur Box", spalten: 4, karten: [
    { bild: "loet-2", titel: "1 · Löten" }, { bild: "rak-usb", titel: "2 · Programm" }, { bild: "muttern", titel: "3 · Gehäuse" }, { bild: "klick-INA226", titel: "4 · Sensoren" },
    { bild: "innen-fertig", titel: "5 · Kabel" }, { icon: "laptop", titel: "6 · Test" }, { bild: "deckel", titel: "7 · Schließen" }, { bild: "antenne", titel: "8 · Aufhängen" },
  ] },
  { kapitel: "start", titel: "Dein Arbeitsplatz", spalten: 4, karten: [
    { icon: "matte", titel: "Hitzefeste Unterlage" }, { icon: "brille", titel: "Schutzbrille" }, { icon: "kolben", titel: "Lötkolben" }, { icon: "zinn", titel: "Lötzinn" },
    { icon: "seitenschneider", titel: "Seitenschneider" }, { icon: "abisolierer", titel: "Abisolierzange" }, { icon: "inbus", titel: "Inbus 2,5 mm", unter: "für M3-Schrauben" }, { icon: "schluessel", titel: "Maulschlüssel", unter: "für die N-Mutter" },
    { icon: "kleber", titel: "Heißkleber" }, { icon: "multimeter", titel: "Multimeter" }, { icon: "heiss", titel: "Heißluft", unter: "für Schrumpfschlauch" }, { icon: "laptop", titel: "Laptop + USB-C", unter: "fürs Programm" },
  ] },
  { kapitel: "start", titel: "Sicher arbeiten", spalten: 4, karten: [
    { icon: "brille", titel: "Brille auf", art: "gut" }, { icon: "lueften", titel: "Fenster auf", art: "gut" }, { icon: "hand", titel: "Nach dem Löten: Hände waschen", art: "gut" }, { icon: "kolben", titel: "Kolben immer in den Ständer", art: "gut" },
    { icon: "heiss", titel: "Spitze anfassen", unter: "über 300 °C", art: "schlecht" }, { icon: "usb", titel: "Löten, wenn Strom dran ist", art: "schlecht" }, { icon: "antenne", titel: "Strom ohne Antenne", unter: "kann das Funkmodul beschädigen", art: "schlecht" },
  ] },
  { kapitel: "start", titel: "Teile prüfen: 3D-Druck, hart (PETG)", haken: true, spalten: 5, karten: [
    { bild: "teil-gehaeuse", titel: "Gehäuse", unter: f("Gehaeuse"), anzahl: 1 }, { bild: "teil-deckel", titel: "Deckel", unter: f("Deckel"), anzahl: 1 },
    halter("SHT41"), halter("SGP41"), halter("BME688"), halter("SCD41"), halter("INA226"), halter("RAK"),
    { bild: "teil-halter-mikrofon", titel: "Halter Mikrofon", unter: f("Mikrofon Halter"), anzahl: 1 }, halter("SPS30"), { bild: "teil-clip", titel: "Clip SPS30", unter: f("SPS30 Clip"), anzahl: 4 },
    { bild: "teil-schraubring", titel: "Schraubring", unter: f("Quarz-Schraubring"), anzahl: 1 }, { bild: "teil-kappe", titel: "Kabelkappe", unter: f("Kabelkappe"), anzahl: 1 },
  ] },
  { kapitel: "start", titel: "Teile prüfen: 3D-Druck, weich (TPU)", haken: true, spalten: 3, karten: [
    { bild: "teil-niet", titel: "Niet", unter: "16 + 4 Reserve", anzahl: 20 }, { bild: "teil-dichtung", titel: "Deckeldichtung", anzahl: 1 }, { bild: "teil-quarzdichtung", titel: "Glasdichtung", anzahl: 2 },
    { bild: "teil-siebring", titel: "Siebring", anzahl: 2 }, { bild: "teil-huelse", titel: "Dichthülse", anzahl: 1 },
  ] },
  { kapitel: "start", titel: "Teile prüfen: Elektronik", haken: true, spalten: 5, karten: [
    { bild: "teil-RAK", titel: "RAK3112", unter: "Gehirn + Funk", anzahl: 1 }, { bild: "teil-SPS30", titel: "SPS30", unter: "Feinstaub", anzahl: 1 }, { bild: "teil-SCD41", titel: "SCD41", unter: "CO₂", anzahl: 1 }, { bild: "teil-BME688", titel: "BME688", unter: "Luftdruck, Gase", anzahl: 1 }, { bild: "teil-SGP41", titel: "SGP41", unter: "VOC, NOx", anzahl: 1 },
    { bild: "teil-SHT41", titel: "SHT41", unter: "Temperatur, Feuchte", anzahl: 1 }, { bild: "teil-LTR390", titel: "LTR390", unter: "UV, Licht", anzahl: 1 }, { bild: "teil-INA226", titel: "INA226", unter: "Strom, Spannung", anzahl: 1 }, { bild: "teil-mikrofon", titel: "ICS-43434", unter: "Mikrofon", anzahl: 1 }, { bild: "teil-bus", titel: "Lochraster", unter: "33 × 24 mm", anzahl: 1 },
  ], hinweise: [{ icon: "auge", text: "SHT41 und SGP41 sehen fast gleich aus. Lies den Aufdruck und lege sie getrennt." }] },
  { kapitel: "start", titel: "Teile prüfen: Kleinteile", haken: true, spalten: 5, karten: [
    { bild: "teil-schraube", titel: "Schraube M3 × 10", anzahl: 17 }, { bild: "teil-mutter", titel: "Mutter M3", unter: "zum Einschmelzen", anzahl: 17 }, { bild: "teil-glas", titel: "Quarzglas", unter: "Ø 20 × 2 mm", anzahl: 1 }, { bild: "teil-sieb", titel: "Siebgewebe", unter: "Ø 20 mm", anzahl: 2 }, { bild: "teil-membran", titel: "Membran", unter: "Ø 20 mm", anzahl: 1 },
    { bild: "teil-nbuchse", titel: "N-Buchse", unter: "mit Kabel, Ring, Mutter", anzahl: 1 }, { bild: "teil-antenne", titel: "Antenne 868 MHz", anzahl: 1 }, { bild: "teil-leitung", titel: "Leitung", unter: "2 Adern", anzahl: 1 }, { bild: "teil-usbbuchse", titel: "USB-C-Buchse", unter: "zum Anlöten", anzahl: 1 }, { bild: "teil-schrumpf", titel: "Schrumpfschlauch", unter: "1 dick, 2 dünn" }, { bild: "teil-silicagel", titel: "Silicagel", anzahl: 1 },
    { bild: "teil-busleisten", titel: "Stiftleisten, farbig", unter: "je 10 Stifte", anzahl: 4 }, { bild: "teil-leiste", titel: "Stiftleisten", unter: "3·3·4·4·4·5·6·8·9·9 Stifte", anzahl: 10 },
    { bild: "teil-steckkabel", titel: "Steckkabel", unter: "Buchse auf Buchse", anzahl: 37 }, { bild: "teil-spskabel", titel: "SPS30-Kabel", unter: "5 Adern", anzahl: 1 }, { bild: "teil-kapton", titel: "Kapton-Band" }, { bild: "teil-butyl", titel: "Butylband" },
  ] },

  { kapitel: "loeten", titel: "Übung: So geht Löten", spalten: 4, karten: [
    { bild: "loet-1", titel: "1 · Heiß machen", unter: "Stift UND Lötauge, 2 Sekunden" }, { bild: "loet-2", titel: "2 · Zinn dazu", unter: "an den Stift, nicht an die Spitze" }, { bild: "loet-3", titel: "3 · Zinn weg" }, { bild: "loet-4", titel: "4 · Kolben weg", unter: "nicht wackeln" },
  ], hinweise: [{ icon: "pause", text: "Zusammen höchstens 4 Sekunden." }] },
  { kapitel: "loeten", titel: "Gut oder nicht gut?", spalten: 5, karten: [
    { bild: "stelle-gut", titel: "Gut", unter: "glänzt, wie ein Vulkan", art: "gut" }, { bild: "stelle-wenig", titel: "Zu wenig", unter: "mehr Zinn", art: "schlecht" }, { bild: "stelle-viel", titel: "Zu viel", unter: "Zinn absaugen", art: "schlecht" }, { bild: "stelle-kalt", titel: "Kalt", unter: "matt: noch mal heiß machen", art: "schlecht" }, { bild: "stelle-bruecke", titel: "Brücke", unter: "Kurzschluss! Trennen", art: "schlecht" },
  ] },
  { kapitel: "loeten", titel: "Probestück löten", spalten: 3, karten: [
    { bild: "teil-bus", titel: "Rest-Lochraster", anzahl: 1 }, { bild: "teil-leiste", titel: "Rest-Stiftleiste", anzahl: 1 }, { icon: "team", titel: "Zeigen", unter: "5 gute Punkte? Dann geht's los!" },
  ] },
  { kapitel: "loeten", schritt: true, titel: "Busplatine: vier Farben einstecken", bild: "bus-1", bildText: "Vier farbige Stiftleisten von oben in das Lochraster stecken", teile: [{ bild: "teil-bus", titel: "Lochraster", anzahl: 1 }, { bild: "teil-busleisten", titel: "farbig", anzahl: 4 }], hinweise: [{ icon: "auge", text: "Blau, Weiß, Grün, Rot. Die Kupferstreifen sind unten und laufen längs." }] },
  { kapitel: "loeten", schritt: true, titel: "Busplatine: jede Reihe verbinden", bild: "bus-2", bildText: "Unterseite: vier getrennte Lötbahnen", hinweise: [{ icon: "kolben", text: "Umdrehen. Jede Farbe wird eine durchgehende Zinnbahn." }, { icon: "auge", text: "Zwischen den Bahnen bleibt ein Spalt frei.", art: "achtung" }] },
  { kapitel: "loeten", titel: "So geht Messen", spalten: 4, karten: [
    { bild: "mess-piep", titel: "Piepen", unter: "Sind zwei Punkte verbunden? Immer ohne Strom" }, { bild: "mess-test", titel: "Erst testen", unter: "Spitzen zusammen: Es muss piepen" }, { bild: "mess-volt", titel: "20 V Gleichspannung", unter: "Wie viel Volt liegen an?" }, { icon: "team", titel: "Zu zweit", unter: "Eine Person hält, eine liest ab" },
  ], hinweise: [{ icon: "multimeter", text: "Schwarzes Kabel in COM, rotes in VΩ. Nie in die Buchse 10 A!", art: "achtung" }, { icon: "auge", text: "Dein Gerät sieht anders aus? Suche die gleichen Zeichen." }] },
  { kapitel: "loeten", schritt: true, titel: "Busplatine messen", spalten: 4, karten: [
    PIEPEN, { bild: "mess-bahnen", titel: "2 · Zwei Nachbarbahnen", unter: "je eine Spitze auf jede Bahn" }, KEIN_PIEP, PIEP("Zinn zwischen den Bahnen entfernen"),
  ], hinweise: [{ icon: "multimeter", text: "Dreimal messen: Blau und Weiß, Weiß und Grün, Grün und Rot." }, { icon: "auge", text: "Gegenprobe: Anfang und Ende derselben Bahn. Hier muss es piepen." }] },
  { kapitel: "loeten", schritt: true, titel: "Stifte auf die Seite MIT Bauteilen", spalten: 4, karten: [
    { bild: "leiste-INA226", titel: "INA226", unter: "8 Stifte" }, { bild: "leiste-BME688", titel: "BME688", unter: "6 Stifte" }, { bild: "leiste-SCD41", titel: "SCD41", unter: "4 Stifte" }, { bild: "leiste-mikrofon", titel: "Mikrofon", unter: "2 × 3 Stifte" },
  ], hinweise: [{ icon: "auge", text: "Lange Stifte und Bauteile schauen beide nach oben." }] },
  { kapitel: "loeten", schritt: true, titel: "Stifte auf die LEERE Seite", spalten: 3, karten: [
    { bild: "leiste-SHT41", titel: "SHT41", unter: "4 Stifte" }, { bild: "leiste-SGP41", titel: "SGP41", unter: "4 Stifte" }, { bild: "leiste-LTR390", titel: "LTR390", unter: "5 Stifte" },
  ], hinweise: [{ icon: "auge", text: "Andersherum! Die Bauteile schauen nach unten, die langen Stifte nach oben.", art: "achtung" }] },
  { kapitel: "loeten", schritt: true, titel: "RAK: zwei Reihen auf die BOOT-Seite", bild: "leiste-RAK", bildText: "Zwei Stiftleisten mit je 9 Stiften auf der BOOT-Seite des RAK3112", teile: [{ bild: "teil-leiste", titel: "9 Stifte", anzahl: 2 }], hinweise: [{ icon: "auge", text: "Lange Stifte nach oben. Die Seite mit RESET bleibt leer." }, { icon: "klick", text: "Die schwarze Steckbrücke bleibt drauf.", art: "achtung" }] },
  { kapitel: "loeten", schritt: true, titel: "Umdrehen und festlöten", bild: "leiste-unten", bildText: "Platine umgedreht, der Lötkolben berührt den ersten Stift", hinweise: [{ icon: "kolben", text: "Erst einen Stift. Sitzt die Leiste gerade? Dann den Rest." }, { icon: "auge", text: "Alle 8 Platinen zeigen und prüfen lassen." }] },
  { kapitel: "loeten", schritt: true, titel: "INA226: A0 und VCC verbinden", bild: "ina-bruecke", bildText: "Rückseite des INA226: ein Lötpunkt verbindet die Pads A0 und VCC am Rand, A1 bleibt frei", hinweise: [{ icon: "kolben", text: "Hier ist die Brücke Absicht: ein Tropfen Zinn über A0 und VCC am Rand." }, { icon: "auge", text: "A1 bleibt frei. Zwischen den Stiften kommt kein Zinn hin.", art: "achtung" }] },
  { kapitel: "loeten", schritt: true, titel: "USB-C-Buchse ans Kabel löten", spalten: 3, karten: [
    { bild: "usb-1", titel: "1 · Dicker Schlauch aufs Kabel", unter: "zuerst, danach passt er nicht mehr" }, { bild: "usb-2", titel: "2 · Anlöten", unter: "Rot an Plus, Blau an Minus" }, { bild: "usb-3", titel: "3 · Schlauch darüber", unter: "mit Heißluft schrumpfen" },
  ], hinweise: [{ icon: "heiss", text: "Heißluft: Finger weg, kurz abkühlen lassen.", art: "achtung" }] },
  { kapitel: "loeten", schritt: true, titel: "Aufs Kabel: erst Kappe, dann Hülse", bild: "kabel-kappe", bildText: "Kabelkappe und Dichthülse vom offenen Ende aus auf das Kabel schieben", teile: [{ bild: "teil-kappe", titel: "Kappe", anzahl: 1 }, { bild: "teil-huelse", titel: "Hülse", anzahl: 1 }], hinweise: [{ icon: "auge", text: "Jetzt, nicht später! Das Gewinde der Kappe zeigt zum offenen Ende.", art: "achtung" }] },
  { kapitel: "loeten", schritt: true, titel: "Stecker ans offene Ende löten", spalten: 2, karten: [
    { bild: "ende-1", titel: "1 · Steckkabel halbieren", unter: "ein rotes, ein blaues; Enden abisolieren" }, { bild: "ende-2", titel: "2 · Dünner Schlauch", unter: "einer auf jede Ader" }, { bild: "ende-3", titel: "3 · Anlöten", unter: "Rot an Rot, Blau an Blau" }, { bild: "ende-4", titel: "4 · Schlauch darüber", unter: "mit Heißluft schrumpfen" },
  ], hinweise: [{ icon: "auge", text: "Kein blankes Metall mehr zu sehen? Rot und Blau dürfen sich nie berühren.", art: "achtung" }] },
  { kapitel: "loeten", schritt: true, titel: "Kabel messen: kein Kurzschluss?", spalten: 4, karten: [
    PIEPEN, { bild: "mess-kabel", titel: "2 · In die zwei Steckbuchsen", unter: "eine Spitze in Rot, eine in Blau" }, KEIN_PIEP, PIEP("Kurzschluss! Lötstellen prüfen"),
  ], hinweise: [{ icon: "usb", text: "Das Netzteil ist noch nicht angesteckt. Erst bei „Kein Piep“ weiter!", art: "achtung" }] },
  { kapitel: "loeten", schritt: true, titel: "Kabel messen: 5 Volt richtig herum?", spalten: 4, karten: [
    { bild: "mess-volt", titel: "1 · Auf 20 V stellen", unter: "Gleichspannung" }, { bild: "mess-kabel", titel: "2 · Rot in Rot, Schwarz in Blau", unter: "dann Netzteil an die USB-C-Buchse" }, { bild: "mess-5v", titel: "Etwa 5 V", unter: "4,8 bis 5,3 ist gut", art: "gut" }, { bild: "mess-minus5v", titel: "Minus davor", unter: "Rot und Blau sind vertauscht: umlöten", art: "schlecht" },
  ], hinweise: [{ icon: "auge", text: "Die Spitzen dürfen sich nicht berühren. Danach Netzteil abziehen.", art: "achtung" }, { icon: "team", text: "Anzeige 0? Netzteil und Lötstellen prüfen." }] },

  { kapitel: "programm", schritt: true, titel: "RAK an den Laptop", bild: "rak-usb", bildText: "Zuerst kleine Antenne auf die LoRa-Buchse, dann USB-Kabel", hinweise: [{ icon: "antenne", text: "1. Kleine Antenne auf LoRa klicken. 2. Dann erst USB.", art: "achtung" }, { icon: "pause", text: "Jetzt ist die Zeit dafür: In der Box ist kein Platz mehr für den USB-Stecker." }] },
  { kapitel: "programm", schritt: true, titel: "Sensor bei TTN anmelden", spalten: 3, karten: [
    { icon: "team", titel: "1 · Anwendung öffnen", unter: "mit Lehrkraft oder Team" }, { icon: "laptop", titel: "2 · Register end device", unter: "von Hand eingeben" }, { icon: "antenne", titel: "3 · Europa 868 MHz", unter: "LoRaWAN 1.1.0, wie die Beispielbox" },
    { icon: "stift", titel: "4 · JoinEUI", unter: "16 Nullen" }, { icon: "schloss", titel: "5 · Generate", unter: "DevEUI, AppKey, NwkKey" }, { icon: "karte", titel: "6 · Name der Box", unter: "zum Beispiel sensorbox-01" },
  ], hinweise: [{ icon: "schloss", text: "Schlüssel sind geheim: nicht fotografieren, nicht filmen, nicht posten.", art: "achtung" }] },
  { kapitel: "programm", schritt: true, titel: "Schlüssel ins Programm kopieren", spalten: 4, karten: [
    { icon: "laptop", titel: "1 · Vorlage kopieren", unter: "device-profile.example.h" }, { icon: "stift", titel: "2 · Umbenennen", unter: "profiles/sensorbox-01.h" }, { icon: "schloss", titel: "3 · Vier Werte einfügen", unter: "JoinEUI, DevEUI, AppKey, NwkKey" }, { icon: "auge", titel: "4 · Speichern", unter: "Name genau wie bei TTN" },
  ] },
  { kapitel: "programm", schritt: true, titel: "Programm aufspielen", spalten: 3, karten: [
    { icon: "usb", titel: "1 · Anschluss finden", unter: "arduino-cli board list" }, { icon: "laptop", titel: "2 · Befehl starten", unter: "mit deinem Namen und Anschluss" }, { icon: "pause", titel: "3 · Warten", unter: "Kabel nicht abziehen" },
  ], befehl: "./hardware/sensor-node/rak3112/build.sh v15 sensorbox-01 --port ANSCHLUSS", hinweise: [{ icon: "team", text: "Klappt es nicht? BOOT halten, RESET drücken, BOOT loslassen. Neu starten." }] },
  { kapitel: "programm", schritt: true, titel: "Spricht der RAK mit TTN?", spalten: 3, haken: true, karten: [
    { icon: "auge", titel: "DevEUI stimmt", unter: "gleich wie bei TTN" }, { icon: "antenne", titel: "„Join erfolgreich“", unter: "steht im Textfenster" }, { icon: "usb", titel: "USB abziehen", unter: "dann die kleine Antenne" },
  ], befehl: "arduino-cli monitor -p ANSCHLUSS -c baudrate=115200", hinweise: [{ icon: "auge", text: "Meldungen über fehlende Sensoren sind jetzt normal." }, { icon: "usb", text: "Nie USB am RAK und das Boxkabel zugleich anschließen!", art: "achtung" }] },


  { kapitel: "kiste", schritt: true, titel: "17 Muttern auf die Löcher setzen", bild: "muttern", bildText: "Einschmelzmuttern über den 17 Schraublöchern", teile: [{ bild: "teil-mutter", titel: "M3", anzahl: 17 }] },
  { kapitel: "kiste", schritt: true, titel: "Muttern einschmelzen", bild: "mutter-nah", bildText: "Lötkolben drückt die Mutter gerade in den Rand", hinweise: [{ icon: "heiss", text: "Gerade halten und langsam drücken, bis die Mutter bündig ist.", art: "achtung" }, { icon: "pause", text: "Abkühlen lassen." }] },
  { kapitel: "kiste", schritt: true, titel: "Siebe in die Lüftungslöcher", bild: "sieb", bildText: "Siebgewebe in den Siebring, Siebring von außen in die Wand", teile: [{ bild: "teil-siebring", titel: "Siebring", anzahl: 2 }, { bild: "teil-sieb", titel: "Sieb", anzahl: 2 }], hinweise: [{ icon: "klick", text: "Erst das Sieb in den Ring, dann den Ring von außen eindrücken." }] },
  { kapitel: "kiste", schritt: true, titel: "N-Buchse für die Antenne", bild: "nbuchse", bildText: "Buchse mit Kabel und rotem Dichtring von innen, Mutter von außen", teile: [{ bild: "teil-nbuchse", titel: "N-Buchse", anzahl: 1 }], hinweise: [{ icon: "schluessel", text: "Buchse von innen. Der rote Ring bleibt innen. Mutter von außen." }] },
  { kapitel: "kiste", schritt: true, titel: "Membran aufs Mikrofonloch", bild: "membran", bildText: "Membran außen auf die linke Seitenwand kleben", teile: [{ bild: "teil-membran", titel: "Membran", anzahl: 1 }], hinweise: [{ icon: "auge", text: "Außen, links. Mitte nicht berühren." }] },
  { kapitel: "kiste", schritt: true, titel: "Fenster: Dichtung, Glas, Dichtung", bild: "quarz-1", bildText: "Dichtung, Quarzglas und zweite Dichtung von innen in den Gewindedom legen", teile: [{ bild: "teil-quarzdichtung", titel: "Dichtung", anzahl: 2 }, { bild: "teil-glas", titel: "Quarzglas", anzahl: 1 }], hinweise: [{ icon: "hand", text: "Glas nur am Rand anfassen. Fett bremst UV-Licht." }] },
  { kapitel: "kiste", schritt: true, titel: "Fenster: Ring eindrehen", bild: "quarz-2", bildText: "Schraubring von innen eindrehen", teile: [{ bild: "teil-schraubring", titel: "Ring", anzahl: 1 }], hinweise: [{ icon: "drehen", text: "Handfest. Der Schlitz zeigt am Ende nach oben zum Deckel." }] },

  { kapitel: "sensoren", schritt: true, titel: "UV-Sensor in den Ring klicken", bild: "quarz-3", bildText: "LTR390 mit den Bauteilen zum Glas in den Schraubring drücken", teile: [{ bild: "teil-LTR390", titel: "LTR390", anzahl: 1 }], hinweise: [{ icon: "klick", text: "Bauteile zum Glas, Stifte zu dir." }] },
  { kapitel: "sensoren", schritt: true, titel: "SPS30-Halter: vier Clips einschieben", bild: "sps-2", bildText: "Vier Clips seitlich in die leere Grundplatte schieben", teile: [halter("SPS30"), { bild: "teil-clip", titel: "Clip", anzahl: 4 }], hinweise: [{ icon: "klick", text: "Von der Seite in die Nut schieben, bis zum Anschlag. Der Sensor kommt erst später." }] },
  { kapitel: "sensoren", schritt: true, titel: "Niete in die leeren Halter", spalten: 4, karten: [
    ...["SPS30", "BME688", "SCD41", "SGP41", "RAK", "INA226", "SHT41"].map((n): Karte => ({ bild: `niet-${n}`, titel: n, unter: f(`Halter ${n}`) })), { bild: "niet-mikrofon", titel: "Mikrofon", unter: f("Mikrofon Halter") },
  ], hinweise: [{ icon: "klick", text: "Je zwei Niete von oben. Noch keine Platinen!" }] },
  { kapitel: "sensoren", schritt: true, titel: "Vier Halter in den unteren Raum", bild: "einbau-1", bildText: "Leere Halter für SPS30, BME688, SCD41 und SGP41 auf die Sockel drücken", hinweise: [{ icon: "klick", text: "Jetzt darfst du fest drücken: Es ist noch keine Platine drin." }, { icon: "auge", text: `BME688 ${f("Halter BME688")}, SCD41 ${f("Halter SCD41")}, SGP41 ${f("Halter SGP41")}.` }] },
  { kapitel: "sensoren", schritt: true, titel: "Drei Halter in den oberen Raum", bild: "einbau-2", bildText: "Leere Halter für RAK3112, INA226 und SHT41 auf die Sockel drücken", hinweise: [{ icon: "usb", text: "RAK-Halter: Die Schrift „USB“ zeigt zur Trennwand." }] },
  { kapitel: "sensoren", schritt: true, titel: "Mikrofon-Halter an die linke Wand", bild: "einbau-4", bildText: "Leeren Mikrofonhalter mit zwei Nieten an die linke Innenwand drücken" },
  { kapitel: "sensoren", schritt: true, titel: "Busplatine einkleben", bild: "einbau-5", bildText: "Busplatine in die Tasche rechts oben setzen", teile: [{ bild: "bus-3", titel: "Bus", anzahl: 1 }], hinweise: [{ icon: "kleber", text: "Je ein Tropfen in die vier Ecken. Blau ist oben." }] },
  { kapitel: "sensoren", schritt: true, titel: "Kapton auf das blanke Metall", bild: "sps-kapton", bildText: "Kapton-Band auf die Metallseiten des SPS30 kleben", teile: [{ bild: "teil-kapton", titel: "Kapton", anzahl: 1 }], hinweise: [{ icon: "auge", text: "Das Metall ist mit GND verbunden. Kapton isoliert es." }, { icon: "lueften", text: "Luftschlitze und Stecker bleiben frei!", art: "achtung" }] },
  { kapitel: "sensoren", schritt: true, titel: "SPS30 zwischen die Clips drücken", bild: "einbau-sps", bildText: "SPS30 von oben zwischen die vier Clips drücken", teile: [{ bild: "teil-SPS30", titel: "SPS30", anzahl: 1 }], hinweise: [{ icon: "auge", text: "Der Stecker zeigt zur Trennwand." }, { icon: "klick", text: "Gerade nach unten, bis alle vier Clips greifen." }] },
  { kapitel: "sensoren", schritt: true, titel: "Unten: drei Platinen einklicken", bild: "einbau-unten", bildText: "BME688, SCD41 und SGP41 von oben in ihre Halter klicken", teile: ["BME688", "SCD41", "SGP41"].map((n) => ({ bild: `klick-${n}`, titel: n, anzahl: 1 })), hinweise: [{ icon: "klick", text: "Sanft am Rand drücken, nie auf den Sensor. Stifte nach oben." }] },
  { kapitel: "sensoren", schritt: true, titel: "Oben: drei Platinen einklicken", bild: "einbau-oben", bildText: "RAK3112, INA226 und SHT41 von oben in ihre Halter klicken", teile: ["RAK", "INA226", "SHT41"].map((n) => ({ bild: `klick-${n}`, titel: n, anzahl: 1 })), hinweise: [{ icon: "usb", text: "USB-Buchse vom RAK zur Trennwand." }, { icon: "klick", text: "Sanft am Rand drücken. Beide Rastnasen müssen halten." }] },
  { kapitel: "sensoren", schritt: true, titel: "Mikrofon einklicken", bild: "einbau-mikrofon", bildText: "Mikrofonplatine in den Halter an der linken Wand klicken", teile: [{ bild: "klick-mikrofon", titel: "Mikrofon", anzahl: 1 }], hinweise: [{ icon: "klick", text: "Die Stifte zeigen von der Wand weg." }] },
  { kapitel: "sensoren", titel: "Alles am richtigen Platz?", bild: "einbau-plan", bildText: "Lageplan aller Bauteile von oben", hinweise: [{ icon: "auge", text: "Vergleiche Name, Farbe und Richtung der Stifte." }] },

  { kapitel: "kabel", titel: "Vier Farben, vier Aufgaben", bild: "bus-3", bildText: "Busplatine mit blauer, weißer, grüner und roter Stiftreihe", pins: { links: "Farbe", rechts: "Aufgabe", reihen: [["rot", "rot", "3,3 V · Plus"], ["blau", "blau", "GND · Minus"], ["weiß", "weiss", "SDA · Daten"], ["grün", "gruen", "SCL · Takt"]] }, hinweise: [{ icon: "usb", text: "Beim Verkabeln ist kein Strom an der Box.", art: "achtung" }, { icon: "team", text: "Farbzuordnung bitte noch bestätigen.", art: "offen" }] },
  { kapitel: "kabel", titel: "Stifte am RAK finden", bild: "rak-plan", bildText: "RAK3112 von oben, jeder Stift der beiden Reihen mit seinem Namen", pins: { links: "Stift", rechts: "Aufgabe", reihen: [["5V", "orange", "Strom, SPS30"], ["GND", "blau", "Minus"], ["3V3", "rot", "Bus rot"], ["GPIO10 · 11 · 12", "gelb", "Mikrofon"], ["GPIO13", "gruen", "SCL"], ["GPIO14", "weiss", "SDA"]] }, hinweise: [{ icon: "auge", text: "Von der USB-Seite aus abzählen. Falsch gesteckt kann den RAK zerstören!", art: "achtung" }, { icon: "klick", text: "Gleicher Name, gleiche Aufgabe: Jeder GND passt. Grau bleibt frei." }] },
  kabelSeite("RAK3112", "RAK", [["3V3", "rot", BUS.plus], ["GND", "blau", BUS.minus], ["GPIO14 · SDA", "weiss", BUS.sda], ["GPIO13 · SCL", "gruen", BUS.scl]]),
  kabelSeite("SHT41", "SHT41", [["VIN", "rot", BUS.plus], ["GND", "blau", BUS.minus], ["SCL", "gruen", BUS.scl], ["SDA", "weiss", BUS.sda]]),
  kabelSeite("INA226", "INA226", [["VCC", "rot", BUS.plus], ["GND", "blau", BUS.minus], ["SDA", "weiss", BUS.sda], ["SCL", "gruen", BUS.scl], ["ALE · VBS", "frei", "bleibt frei"], ["IN− · IN+", "frei", "kommt beim Strom"]]),
  kabelSeite("LTR390", "LTR390", [["VCC", "rot", BUS.plus], ["SDA", "weiss", BUS.sda], ["SCL", "gruen", BUS.scl], ["INT", "frei", "bleibt frei"], ["GND", "blau", BUS.minus]]),
  { kapitel: "kabel", titel: "Zwei Löcher in der Trennwand", bild: "kabel-loecher", bildText: "Kabelwege durch die beiden runden Löcher der Trennwand", hinweise: [{ icon: "auge", text: "Erst durchstecken, dann anschließen. Noch nicht kleben!" }] },
  kabelSeite("SCD41", "SCD41", [["GND", "blau", BUS.minus], ["VCC", "rot", BUS.plus], ["SCL", "gruen", BUS.scl], ["SDA", "weiss", BUS.sda]], [{ icon: "auge", text: "Hier steht GND außen. Aufdruck lesen!", art: "achtung" }]),
  kabelSeite("SGP41", "SGP41", [["VIN", "rot", BUS.plus], ["GND", "blau", BUS.minus], ["SCL", "gruen", BUS.scl], ["SDA", "weiss", BUS.sda]]),
  kabelSeite("BME688", "BME688", [["VCC", "rot", BUS.plus], ["GND", "blau", BUS.minus], ["SCL", "gruen", BUS.scl], ["SDA", "weiss", BUS.sda], ["SDO", "frei", "bleibt frei"], ["CS", "frei", "bleibt frei"]]),
  kabelSeite("SPS30", "SPS30", [["1 · VDD", "orange", "RAK 5V"], ["2 · SDA", "weiss", BUS.sda], ["3 · SCL", "gruen", BUS.scl], ["4 · SEL", "blau", "RAK GND"], ["5 · GND", "blau", "RAK GND"]], [{ icon: "usb", text: "Der SPS30 braucht 5 V, direkt vom RAK. Nicht an Bus rot!", art: "achtung" }], "RAK / Busplatine"),
  kabelSeite("Mikrofon", "Mikrofon", [["SD", "gelb", "RAK GPIO10"], ["SCK", "orange", "RAK GPIO11"], ["WS", "lila", "RAK GPIO12"], ["L/R", "rot", BUS.plus], ["VDD", "rot", BUS.plus], ["GND", "blau", BUS.minus]], undefined, "RAK / Busplatine"),
  { kapitel: "kabel", schritt: true, titel: "Antennenkabel aufs RAK klicken", bild: "kabel-antenne", bildText: "Antennenkabel von der N-Buchse zur LoRa-Buchse des RAK3112", hinweise: [{ icon: "antenne", text: "Die Buchse heißt LoRa, nicht WiFi/BLE.", art: "achtung" }, { icon: "klick", text: "Senkrecht drücken." }] },
  { kapitel: "kabel", schritt: true, titel: "Stromkabel in die Box", bild: "strom", bildText: "Stromkabel durch Kappe und Dichthülse in das Gehäuse", teile: [{ bild: "teil-kabel", titel: "Dein Kabel", anzahl: 1 }], hinweise: [{ icon: "drehen", text: "Kabel durchstecken, Hülse ins Loch, Kappe handfest." }] },
  { kapitel: "kabel", schritt: true, titel: "Strom anschließen", bild: "kabel-Strom", bildText: "Stromkabel über den INA226 zum RAK3112", pins: { links: "Von", rechts: "Nach", reihen: [["Kabel Plus", "rot", "INA226 IN+"], ["INA226 IN−", "orange", "RAK 5V"], ["Kabel Minus", "blau", "RAK GND"]] }, hinweise: [{ icon: "usb", text: "Kein Netzteil am Kabel! Rot ist Plus, Blau ist Minus.", art: "achtung" }, { icon: "auge", text: "Der ganze Strom fließt durch den INA226. So misst er den Verbrauch." }, { icon: "team", text: "Leitung misst einmal ohne Strom: Piept es zwischen IN− und VBS?", art: "offen" }] },
  { kapitel: "kabel", titel: "So sieht es fertig aus", bild: "innen-fertig", bildText: "Fertig verkabelte Box von oben", hinweise: [{ icon: "auge", text: "Die Kabel dürfen anders liegen. Wichtig ist, wo sie stecken." }] },

  { kapitel: "test", schritt: true, titel: "Fertige Box messen: kein Kurzschluss?", spalten: 4, karten: [
    PIEPEN, { bild: "mess-bus", titel: "2 · Bus rot und Bus blau", unter: "auf zwei freie Stifte, 3,3 V" }, { bild: "mess-inplus", titel: "3 · Loch IN+ und Bus blau", unter: "INA226, großes Loch, 5 V" }, { bild: "mess-piep", titel: "Beide Male kein Piep", unter: "Ein kurzer Piep am Anfang ist okay", art: "gut" },
  ], hinweise: [{ icon: "usb", text: "Das Netzteil ist ab. Die Kabel bleiben stecken, im Bild fehlen sie nur.", art: "achtung" }, { icon: "team", text: "Piept es dauernd? Kurzschluss! Kein Strom, Hilfe holen.", art: "achtung" }] },
  { kapitel: "test", titel: "Vor dem ersten Strom", haken: true, spalten: 4, karten: [
    { icon: "auge", titel: "Jedes Kabel verglichen" }, { icon: "multimeter", titel: "Gemessen: kein Kurzschluss" }, { bild: "antenne", titel: "Antenne dran", unter: "nur für den Test" }, { icon: "team", titel: "Workshop-Leitung hat geschaut" },
  ], hinweise: [{ icon: "usb", text: "Am RAK steckt kein USB-Kabel mehr.", art: "achtung" }] },
  { kapitel: "test", schritt: true, titel: "Strom an: Kommen alle Werte bei TTN an?", haken: true, spalten: 4, karten: [
    { bild: "teil-SHT41", titel: "SHT41", unter: "Temperatur, Feuchte" }, { bild: "teil-INA226", titel: "INA226", unter: "Spannung, Strom" }, { bild: "teil-LTR390", titel: "LTR390", unter: "Licht, UV" }, { bild: "teil-SCD41", titel: "SCD41", unter: "CO₂" },
    { bild: "teil-SGP41", titel: "SGP41", unter: "VOC, NOx" }, { bild: "teil-BME688", titel: "BME688", unter: "Luftdruck, Gas" }, { bild: "teil-SPS30", titel: "SPS30", unter: "Feinstaub" }, { bild: "teil-mikrofon", titel: "Mikrofon", unter: "Lautstärke" },
  ], hinweise: [{ icon: "pause", text: "Die Box sendet alle 5 Minuten." }, { icon: "laptop", text: "Alle acht da? Erst dann wird geklebt und geschlossen." }] },

  { kapitel: "zu", schritt: true, titel: "Kabellöcher zukleben", bild: "kleber", bildText: "Beide Kabellöcher in der Trennwand mit Heißkleber füllen", hinweise: [{ icon: "kleber", text: "Von beiden Seiten ganz füllen. Nur Heißkleber: Dämpfe von Silikon und Lack stören die Gassensoren." }, { icon: "usb", text: "Vorher: erst Strom ab, dann Antenne ab.", art: "achtung" }] },
  { kapitel: "zu", schritt: true, titel: "Trockenbeutel hinein", bild: "silicagel", bildText: "Silicagel-Beutel in den oberen Raum legen", teile: [{ bild: "teil-silicagel", titel: "Silicagel", anzahl: 1 }] },
  { kapitel: "zu", schritt: true, titel: "Dichtung in die Nut", bild: "dichtung", bildText: "Deckeldichtung in die Nut am Rand und auf der Trennwand legen", teile: [{ bild: "teil-dichtung", titel: "Dichtung", anzahl: 1 }], hinweise: [{ icon: "auge", text: "Rundum in die Nut, auch um die drei Schraublöcher in der Mitte." }] },
  { kapitel: "zu", schritt: true, titel: "Deckel auflegen", bild: "deckel", bildText: "Deckel von oben aufsetzen", teile: [{ bild: "teil-deckel", titel: "Deckel", anzahl: 1 }], hinweise: [{ icon: "pause", text: "Der Deckel kommt aus der Lack-Werkstatt. Ist er ganz trocken?" }, { icon: "auge", text: "Kein Kabel eingeklemmt?" }] },
  { kapitel: "zu", schritt: true, titel: "17 Schrauben, in dieser Reihenfolge", bild: "schrauben", bildText: "Reihenfolge der 17 Deckelschrauben, zuerst die drei auf der Trennwand", teile: [{ bild: "teil-schraube", titel: "M3 × 10", anzahl: 17 }], hinweise: [{ icon: "inbus", text: "Erst alle locker, dann in derselben Reihenfolge festziehen." }] },

  { kapitel: "draussen", schritt: true, titel: "Box befestigen", bild: "rueckseite", bildText: "Befestigungslaschen oben und unten mit Schraublöchern und Schlitzen für Kabelbinder", hinweise: [{ icon: "schrauben", text: "Wand: 2 Schrauben, 4–5 mm, oben und unten." }, { icon: "klick", text: "Rohr: 2 Kabelbinder durch die Schlitze." }, { icon: "wasser", text: "Kabel und Siebe nach unten, UV-Fenster zum Himmel." }] },
  { kapitel: "draussen", schritt: true, titel: "Antenne aufschrauben", bild: "antenne", bildText: "Antenne oben auf die N-Buchse schrauben", teile: [{ bild: "teil-antenne", titel: "Antenne", anzahl: 1 }], hinweise: [{ icon: "antenne", text: "Erst Antenne, dann Strom!", art: "achtung" }, { icon: "wasser", text: "Butylband fest um die Verschraubung wickeln." }] },
  { kapitel: "draussen", titel: "Geschafft!", spalten: 3, karten: [
    { icon: "usb", titel: "Strom an" }, { icon: "antenne", titel: "Box funkt" }, { icon: "karte", titel: "Auf der Karte", unter: "hack-the-ried.de/karte" },
  ], hinweise: [{ icon: "team", text: "Neue Boxen schaltet das Team für die Karte frei." }] },
];

let nummer = 0;
export const SCHRITTNUMMER = SEITEN.map((s) => (s.schritt ? ++nummer : undefined));
export const SCHRITTE = nummer;
