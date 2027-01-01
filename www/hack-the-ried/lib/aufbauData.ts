// Inhalt der bebilderten Aufbauanleitung (/sensor-bauen/aufbau). Die Bilder erzeugt
// hardware/sensor-node/v2/aufbau/render.mjs aus dem 3D-Modell der Sensorbox.
import farben from "./aufbauFarben.json";

export type Ader = "rot" | "blau" | "weiss" | "gruen" | "orange" | "gelb" | "lila" | "frei";
export type IconName = "brille" | "kolben" | "zinn" | "seitenschneider" | "abisolierer" | "inbus" | "kleber" | "multimeter" | "stift" | "schluessel" | "matte" | "lueften" | "heiss" | "antenne" | "hand" | "klick" | "auge" | "drehen" | "pause" | "team" | "laptop" | "usb" | "karte" | "schrauben" | "wasser";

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
  neben?: string;
  hinweise?: Hinweis[];
}

export type KapitelId = keyof typeof KAPITEL;
export const KAPITEL = {
  start: { name: "Start", farbe: "#475569" },
  loeten: { name: "Löten", farbe: "#c2410c" },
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

const niete = (anzahl: number): Karte => ({ bild: "teil-niet", titel: "Niet", anzahl });
const halter = (n: string): Karte => ({ bild: `teil-halter-${n}`, titel: `Halter ${n}`, unter: f(`Halter ${n}`), anzahl: 1 });
const BUS = { plus: "Bus rot · 3,3 V", minus: "Bus blau · GND", sda: "Bus weiß · SDA", scl: "Bus grün · SCL" };

const kabelSeite = (titel: string, bild: string, reihen: [string, Ader, string][], hinweise?: Hinweis[], rechts = "Busplatine"): Seite =>
  ({ kapitel: "kabel", schritt: true, titel: `${titel} anschließen`, bild: `kabel-${bild}`, bildText: `Kabelweg von ${titel} im Gehäuse`, pins: { links: titel, rechts, reihen }, hinweise });

export const SEITEN: Seite[] = [
  { kapitel: "start", titel: "Sensorbox", bild: "titel", bildText: "Fertige Sensorbox mit Antenne" },
  { kapitel: "start", titel: "So liest du die Bilder", spalten: 4, karten: [
    { bild: "teil-niet", titel: "Teilekasten", unter: "Das brauchst du jetzt", anzahl: 2 },
    { bild: "klick-SCD41", titel: "Orange Linie", unter: "Dieses Teil ist neu" },
    { icon: "klick", titel: "Klick", unter: "Drücken, bis es einrastet" },
    { icon: "drehen", titel: "Drehen", unter: "Nur mit der Hand" },
    { icon: "auge", titel: "Prüfen", unter: "Erst schauen, dann weiter" },
    { icon: "heiss", titel: "Heiß", unter: "Nicht anfassen" },
    { icon: "pause", titel: "Warten", unter: "Abkühlen oder trocknen" },
    { icon: "team", titel: "Hilfe holen", unter: "Fragen ist immer gut" },
  ] },
  { kapitel: "start", titel: "In sieben Etappen zur Box", spalten: 4, karten: [
    { bild: "loet-2", titel: "1 · Löten" }, { bild: "muttern", titel: "2 · Gehäuse" }, { bild: "klick-INA226", titel: "3 · Sensoren" }, { bild: "innen-fertig", titel: "4 · Kabel" },
    { icon: "laptop", titel: "5 · Test" }, { bild: "deckel", titel: "6 · Schließen" }, { bild: "antenne", titel: "7 · Aufhängen" },
  ] },
  { kapitel: "start", titel: "Dein Arbeitsplatz", spalten: 4, karten: [
    { icon: "matte", titel: "Hitzefeste Unterlage" }, { icon: "brille", titel: "Schutzbrille" }, { icon: "kolben", titel: "Lötkolben" }, { icon: "zinn", titel: "Lötzinn" },
    { icon: "seitenschneider", titel: "Seitenschneider" }, { icon: "abisolierer", titel: "Abisolierzange" }, { icon: "inbus", titel: "Inbus 2,5 mm", unter: "für M3-Schrauben" }, { icon: "schluessel", titel: "Maulschlüssel", unter: "für die N-Mutter" },
    { icon: "kleber", titel: "Heißkleber" }, { icon: "multimeter", titel: "Multimeter" }, { icon: "stift", titel: "Edding, fein" }, { icon: "laptop", titel: "Laptop + USB-C", unter: "für den Test" },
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
    { bild: "teil-nbuchse", titel: "N-Buchse", unter: "mit Dichtring + Mutter", anzahl: 1 }, { bild: "teil-antennenkabel", titel: "Antennenkabel", anzahl: 1 }, { bild: "teil-antenne", titel: "Antenne 868 MHz", anzahl: 1 }, { bild: "teil-kabel", titel: "Stromkabel", unter: "USB-C", anzahl: 1 }, { bild: "teil-silicagel", titel: "Silicagel", anzahl: 1 },
    { bild: "teil-busleisten", titel: "Stiftleisten, farbig", unter: "je 10 Stifte", anzahl: 4 }, { bild: "teil-leiste", titel: "Stiftleisten", unter: "4 · 4 · 4 · 5 · 6 · 8 · 3 · 3 Stifte", anzahl: 8 },
  ] },
  { kapitel: "start", titel: "So sehen sie in echt aus", bild: "/sensor-bauen/sensoren-und-rak3112.webp", bildText: "Foto der echten Sensorplatinen mit ihren Stiftleisten" },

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
  { kapitel: "loeten", schritt: true, titel: "Busplatine: jede Reihe verbinden", bild: "bus-2", bildText: "Unterseite: vier getrennte Lötbahnen", hinweise: [{ icon: "kolben", text: "Umdrehen. Jede Farbe wird eine durchgehende Zinnbahn." }, { icon: "multimeter", text: "Zwischen zwei Bahnen darf es nicht piepen!", art: "achtung" }] },
  { kapitel: "loeten", schritt: true, titel: "Stifte auf die Seite MIT Bauteilen", spalten: 4, karten: [
    { bild: "leiste-INA226", titel: "INA226", unter: "8 Stifte" }, { bild: "leiste-BME688", titel: "BME688", unter: "6 Stifte" }, { bild: "leiste-SCD41", titel: "SCD41", unter: "4 Stifte" }, { bild: "leiste-mikrofon", titel: "Mikrofon", unter: "2 × 3 Stifte" },
  ], hinweise: [{ icon: "auge", text: "Lange Stifte und Bauteile schauen beide nach oben." }] },
  { kapitel: "loeten", schritt: true, titel: "Stifte auf die LEERE Seite", spalten: 3, karten: [
    { bild: "leiste-SHT41", titel: "SHT41", unter: "4 Stifte" }, { bild: "leiste-SGP41", titel: "SGP41", unter: "4 Stifte" }, { bild: "leiste-LTR390", titel: "LTR390", unter: "5 Stifte" },
  ], hinweise: [{ icon: "auge", text: "Andersherum! Die Bauteile schauen nach unten, die langen Stifte nach oben.", art: "achtung" }, { icon: "team", text: "Gilt das auch für den SGP41?", art: "offen" }] },
  { kapitel: "loeten", schritt: true, titel: "Umdrehen und festlöten", bild: "leiste-unten", bildText: "Platine umgedreht, der Lötkolben berührt den ersten Stift", hinweise: [{ icon: "kolben", text: "Erst einen Stift. Sitzt die Leiste gerade? Dann den Rest." }, { icon: "auge", text: "Alle 7 Platinen zeigen und prüfen lassen." }] },

  { kapitel: "kiste", schritt: true, titel: "17 Muttern auf die Löcher setzen", bild: "muttern", bildText: "Einschmelzmuttern über den 17 Schraublöchern", teile: [{ bild: "teil-mutter", titel: "M3", anzahl: 17 }] },
  { kapitel: "kiste", schritt: true, titel: "Muttern einschmelzen", bild: "mutter-nah", bildText: "Lötkolben drückt die Mutter gerade in den Rand", hinweise: [{ icon: "heiss", text: "Gerade halten und langsam drücken, bis die Mutter bündig ist.", art: "achtung" }, { icon: "pause", text: "Abkühlen lassen." }] },
  { kapitel: "kiste", schritt: true, titel: "Siebe in die Lüftungslöcher", bild: "sieb", bildText: "Siebgewebe in den Siebring, Siebring von außen in die Wand", teile: [{ bild: "teil-siebring", titel: "Siebring", anzahl: 2 }, { bild: "teil-sieb", titel: "Sieb", anzahl: 2 }], hinweise: [{ icon: "klick", text: "Erst das Sieb in den Ring, dann den Ring von außen eindrücken." }] },
  { kapitel: "kiste", schritt: true, titel: "N-Buchse für die Antenne", bild: "nbuchse", bildText: "Buchse von innen, Dichtring und Mutter von außen", teile: [{ bild: "teil-nbuchse", titel: "N-Buchse", anzahl: 1 }], hinweise: [{ icon: "schluessel", text: "Buchse von innen. Dichtring und Mutter von außen." }] },
  { kapitel: "kiste", schritt: true, titel: "Membran aufs Mikrofonloch", bild: "membran", bildText: "Membran außen auf die linke Seitenwand kleben", teile: [{ bild: "teil-membran", titel: "Membran", anzahl: 1 }], hinweise: [{ icon: "auge", text: "Außen, links. Mitte nicht berühren." }] },
  { kapitel: "kiste", schritt: true, titel: "Fenster: Dichtung, Glas, Dichtung", bild: "quarz-1", bildText: "Dichtung, Quarzglas und zweite Dichtung von innen in den Gewindedom legen", teile: [{ bild: "teil-quarzdichtung", titel: "Dichtung", anzahl: 2 }, { bild: "teil-glas", titel: "Quarzglas", anzahl: 1 }], hinweise: [{ icon: "hand", text: "Glas nur am Rand anfassen. Fett bremst UV-Licht." }] },
  { kapitel: "kiste", schritt: true, titel: "Fenster: Ring eindrehen", bild: "quarz-2", bildText: "Schraubring von innen eindrehen", teile: [{ bild: "teil-schraubring", titel: "Ring", anzahl: 1 }], hinweise: [{ icon: "drehen", text: "Handfest. Der Schlitz zeigt am Ende nach oben zum Deckel." }] },

  { kapitel: "sensoren", schritt: true, titel: "UV-Sensor in den Ring klicken", bild: "quarz-3", bildText: "LTR390 mit den Bauteilen zum Glas in den Schraubring drücken", teile: [{ bild: "teil-LTR390", titel: "LTR390", anzahl: 1 }], hinweise: [{ icon: "klick", text: "Bauteile zum Glas, Stifte zu dir." }] },
  { kapitel: "sensoren", schritt: true, titel: "Platinen in ihre Halter klicken", spalten: 3, karten: [
    { bild: "klick-SHT41", titel: "SHT41", unter: f("Halter SHT41") }, { bild: "klick-SGP41", titel: "SGP41", unter: f("Halter SGP41") }, { bild: "klick-BME688", titel: "BME688", unter: f("Halter BME688") },
    { bild: "klick-SCD41", titel: "SCD41", unter: f("Halter SCD41") }, { bild: "klick-INA226", titel: "INA226", unter: f("Halter INA226") }, { bild: "klick-RAK", titel: "RAK3112", unter: f("Halter RAK") },
  ], hinweise: [{ icon: "klick", text: "Stifte immer nach oben. Beide Rastnasen müssen halten." }] },
  { kapitel: "sensoren", schritt: true, titel: "Mikrofon in den Halter klicken", bild: "klick-mikrofon", bildText: "Mikrofonplatine in den runden Halter drücken", teile: [{ bild: "teil-mikrofon", titel: "Mikrofon", anzahl: 1 }, { bild: "teil-halter-mikrofon", titel: f("Mikrofon Halter"), anzahl: 1 }], hinweise: [{ icon: "klick", text: "Die Stifte zeigen vom Halter weg." }] },
  { kapitel: "sensoren", schritt: true, titel: "Feinstaubsensor auflegen", bild: "sps-1", bildText: "SPS30 von oben auf die Grundplatte legen", teile: [{ bild: "teil-SPS30", titel: "SPS30", anzahl: 1 }, halter("SPS30")] },
  { kapitel: "sensoren", schritt: true, titel: "Vier Clips einschieben", bild: "sps-2", bildText: "Vier Clips seitlich in die Grundplatte schieben", teile: [{ bild: "teil-clip", titel: "Clip", anzahl: 4 }], hinweise: [{ icon: "klick", text: "Von außen einschieben, bis sie oben greifen." }] },
  { kapitel: "sensoren", schritt: true, titel: "Unten links: SPS30", bild: "einbau-1", bildText: "SPS30 mit zwei Nieten in den unteren Raum setzen", teile: [niete(2)], hinweise: [{ icon: "auge", text: "Der Stecker zeigt zur Trennwand." }, { icon: "klick", text: "Halter auf die Sockel legen, Niete eindrücken." }] },
  { kapitel: "sensoren", schritt: true, titel: "Unten rechts: drei Luftsensoren", bild: "einbau-2", bildText: "BME688, SCD41 und SGP41 mit je zwei Nieten einsetzen", teile: [niete(6)], hinweise: [{ icon: "auge", text: `BME688 ${f("Halter BME688")}, SCD41 ${f("Halter SCD41")}, SGP41 ${f("Halter SGP41")}.` }] },
  { kapitel: "sensoren", schritt: true, titel: "Oben: RAK, INA226, SHT41", bild: "einbau-3", bildText: "RAK3112, INA226 und SHT41 mit je zwei Nieten einsetzen", teile: [niete(6)], hinweise: [{ icon: "auge", text: "USB-Buchse vom RAK zeigt zur Trennwand." }] },
  { kapitel: "sensoren", schritt: true, titel: "Mikrofon an die linke Wand", bild: "einbau-4", bildText: "Mikrofonhalter mit zwei Nieten an die linke Innenwand drücken", teile: [niete(2)] },
  { kapitel: "sensoren", schritt: true, titel: "Busplatine einkleben", bild: "einbau-5", bildText: "Busplatine in die Tasche rechts oben setzen", teile: [{ bild: "bus-3", titel: "Bus", anzahl: 1 }], hinweise: [{ icon: "kleber", text: "Je ein Tropfen in die vier Ecken. Blau ist oben." }] },
  { kapitel: "sensoren", titel: "Alles am richtigen Platz?", bild: "einbau-plan", bildText: "Lageplan aller Bauteile von oben", hinweise: [{ icon: "auge", text: "Vergleiche Name, Farbe und Richtung der Stifte." }] },

  { kapitel: "kabel", titel: "Vier Farben, vier Aufgaben", bild: "bus-3", bildText: "Busplatine mit blauer, weißer, grüner und roter Stiftreihe", pins: { links: "Farbe", rechts: "Aufgabe", reihen: [["rot", "rot", "3,3 V · Plus"], ["blau", "blau", "GND · Minus"], ["weiß", "weiss", "SDA · Daten"], ["grün", "gruen", "SCL · Takt"]] }, hinweise: [{ icon: "usb", text: "Beim Verkabeln ist kein Strom an der Box.", art: "achtung" }, { icon: "team", text: "Farbzuordnung bitte noch bestätigen.", art: "offen" }] },
  kabelSeite("RAK3112", "RAK", [["3V3", "rot", BUS.plus], ["GND", "blau", BUS.minus], ["GPIO14", "weiss", BUS.sda], ["GPIO13", "gruen", BUS.scl]], [{ icon: "team", text: "Adern ans RAK löten oder stecken?", art: "offen" }]),
  kabelSeite("SHT41", "SHT41", [["VIN", "rot", BUS.plus], ["GND", "blau", BUS.minus], ["SCL", "gruen", BUS.scl], ["SDA", "weiss", BUS.sda]]),
  kabelSeite("INA226", "INA226", [["VCC", "rot", BUS.plus], ["GND", "blau", BUS.minus], ["SDA", "weiss", BUS.sda], ["SCL", "gruen", BUS.scl], ["ALE", "frei", "bleibt frei"], ["VBS · IN− · IN+", "frei", "kommt beim Strom"]]),
  kabelSeite("LTR390", "LTR390", [["VCC", "rot", BUS.plus], ["SDA", "weiss", BUS.sda], ["SCL", "gruen", BUS.scl], ["INT", "frei", "bleibt frei"], ["GND", "blau", BUS.minus]]),
  { kapitel: "kabel", titel: "Zwei Löcher in der Trennwand", bild: "kabel-loecher", bildText: "Kabelwege durch die beiden runden Löcher der Trennwand", hinweise: [{ icon: "auge", text: "Erst durchstecken, dann anschließen. Noch nicht kleben!" }] },
  kabelSeite("SCD41", "SCD41", [["GND", "blau", BUS.minus], ["VCC", "rot", BUS.plus], ["SCL", "gruen", BUS.scl], ["SDA", "weiss", BUS.sda]], [{ icon: "auge", text: "Hier steht GND außen. Aufdruck lesen!", art: "achtung" }]),
  kabelSeite("SGP41", "SGP41", [["VIN", "rot", BUS.plus], ["GND", "blau", BUS.minus], ["SCL", "gruen", BUS.scl], ["SDA", "weiss", BUS.sda]]),
  kabelSeite("BME688", "BME688", [["VCC", "rot", BUS.plus], ["GND", "blau", BUS.minus], ["SCL", "gruen", BUS.scl], ["SDA", "weiss", BUS.sda], ["SDO", "frei", "bleibt frei"], ["CS", "frei", "bleibt frei"]]),
  kabelSeite("SPS30", "SPS30", [["1 · VDD", "orange", "5 V, nicht Bus rot!"], ["2 · SDA", "weiss", BUS.sda], ["3 · SCL", "gruen", BUS.scl], ["4 · SEL", "blau", BUS.minus], ["5 · GND", "blau", BUS.minus]], [{ icon: "usb", text: "Der SPS30 braucht 5 V. Alle anderen Sensoren bekommen 3,3 V.", art: "achtung" }], "Busplatine / 5 V"),
  kabelSeite("Mikrofon", "Mikrofon", [["SD", "gelb", "RAK GPIO10"], ["SCK", "orange", "RAK GPIO11"], ["WS", "lila", "RAK GPIO12"], ["L/R", "rot", BUS.plus], ["VDD", "rot", BUS.plus], ["GND", "blau", BUS.minus]], undefined, "RAK / Busplatine"),
  { kapitel: "kabel", schritt: true, titel: "Antennenkabel aufs RAK klicken", bild: "kabel-antenne", bildText: "Antennenkabel von der N-Buchse zur LoRa-Buchse des RAK3112", teile: [{ bild: "teil-antennenkabel", titel: "Kabel", anzahl: 1 }], hinweise: [{ icon: "antenne", text: "Die Buchse heißt LoRa, nicht WiFi/BLE.", art: "achtung" }, { icon: "klick", text: "Senkrecht drücken." }] },
  { kapitel: "kabel", schritt: true, titel: "Stromkabel durch die Kappe", bild: "strom", bildText: "Stromkabel durch Kappe und Dichthülse in das Gehäuse", teile: [{ bild: "teil-kappe", titel: "Kappe", anzahl: 1 }, { bild: "teil-huelse", titel: "Hülse", anzahl: 1 }, { bild: "teil-kabel", titel: "Kabel", anzahl: 1 }], hinweise: [{ icon: "drehen", text: "Kappe und Hülse aufs Kabel, durchstecken, Kappe handfest." }] },
  { kapitel: "kabel", schritt: true, titel: "Strom anschließen", bild: "innen-fertig", bildText: "Fertig verkabelte Box von oben", pins: { links: "Stromkabel", rechts: "INA226 / Box", reihen: [["Plus 5 V", "rot", "INA226 IN+"], ["INA226 IN−", "orange", "5 V: RAK + SPS30"], ["INA226 VBS", "orange", "INA226 IN−"], ["Minus", "blau", BUS.minus]] }, hinweise: [{ icon: "multimeter", text: "Plus und Minus messen, bevor du anschließt.", art: "achtung" }, { icon: "team", text: "Vorschlag. Der 5-V-Anschluss am RAK ist noch zu klären.", art: "offen" }] },

  { kapitel: "test", titel: "Vor dem ersten Strom", haken: true, spalten: 4, karten: [
    { icon: "auge", titel: "Jedes Kabel verglichen" }, { icon: "multimeter", titel: "Rot und Blau piepen nicht" }, { bild: "antenne", titel: "Antenne dran", unter: "nur für den Test" }, { icon: "team", titel: "Workshop-Leitung hat geschaut" },
  ] },
  { kapitel: "test", schritt: true, titel: "Anstecken und testen", haken: true, spalten: 5, karten: [
    { bild: "teil-SHT41", titel: "SHT41", unter: "0x44" }, { bild: "teil-INA226", titel: "INA226", unter: "0x40" }, { bild: "teil-LTR390", titel: "LTR390", unter: "0x53" }, { bild: "teil-SCD41", titel: "SCD41", unter: "0x62" }, { bild: "teil-SGP41", titel: "SGP41", unter: "0x59" },
    { bild: "teil-BME688", titel: "BME688", unter: "0x76 oder 0x77" }, { bild: "teil-SPS30", titel: "SPS30", unter: "0x69" }, { bild: "teil-mikrofon", titel: "Mikrofon", unter: "Klatsch mal!" }, { icon: "antenne", titel: "Funk", unter: "Paket kommt an" },
  ], hinweise: [{ icon: "laptop", text: "Alle neun da? Erst dann wird geklebt und geschlossen." }] },

  { kapitel: "zu", schritt: true, titel: "Kabellöcher zukleben", bild: "kleber", bildText: "Beide Kabellöcher in der Trennwand mit Heißkleber füllen", hinweise: [{ icon: "kleber", text: "Von beiden Seiten ganz füllen. Keine Lücke." }, { icon: "usb", text: "Vorher: erst Strom ab, dann Antenne ab.", art: "achtung" }] },
  { kapitel: "zu", schritt: true, titel: "Trockenbeutel hinein", bild: "silicagel", bildText: "Silicagel-Beutel in den oberen Raum legen", teile: [{ bild: "teil-silicagel", titel: "Silicagel", anzahl: 1 }] },
  { kapitel: "zu", schritt: true, titel: "Dichtung in die Nut", bild: "dichtung", bildText: "Deckeldichtung in die Nut am Rand und auf der Trennwand legen", teile: [{ bild: "teil-dichtung", titel: "Dichtung", anzahl: 1 }], hinweise: [{ icon: "auge", text: "Rundum in die Nut, auch um die drei Schraublöcher in der Mitte." }] },
  { kapitel: "zu", schritt: true, titel: "Deckel auflegen", bild: "deckel", bildText: "Deckel von oben aufsetzen", teile: [{ bild: "teil-deckel", titel: "Deckel", anzahl: 1 }], hinweise: [{ icon: "auge", text: "Kein Kabel eingeklemmt?" }] },
  { kapitel: "zu", schritt: true, titel: "17 Schrauben, in dieser Reihenfolge", bild: "schrauben", bildText: "Reihenfolge der 17 Deckelschrauben, zuerst die drei auf der Trennwand", teile: [{ bild: "teil-schraube", titel: "M3 × 10", anzahl: 17 }], hinweise: [{ icon: "inbus", text: "Erst alle locker, dann in derselben Reihenfolge festziehen." }] },
  { kapitel: "zu", schritt: true, titel: "Schriftzug ausmalen", bild: "box-zu", bildText: "Sensorbox mit vertieftem Schriftzug HackTheRied", hinweise: [{ icon: "stift", text: "Mit feinem Edding. Deckel und beide Seiten." }] },

  { kapitel: "draussen", schritt: true, titel: "Box befestigen", bild: "rueckseite", bildText: "Befestigungslaschen oben und unten mit Schraublöchern und Schlitzen für Kabelbinder", hinweise: [{ icon: "schrauben", text: "Wand: 2 Schrauben, 4–5 mm, oben und unten." }, { icon: "klick", text: "Rohr: 2 Kabelbinder durch die Schlitze." }, { icon: "wasser", text: "Kabel und Siebe nach unten, UV-Fenster zum Himmel." }] },
  { kapitel: "draussen", schritt: true, titel: "Antenne aufschrauben", bild: "antenne", bildText: "Antenne oben auf die N-Buchse schrauben", teile: [{ bild: "teil-antenne", titel: "Antenne", anzahl: 1 }], hinweise: [{ icon: "antenne", text: "Erst Antenne, dann Strom!", art: "achtung" }] },
  { kapitel: "draussen", titel: "Geschafft!", spalten: 3, karten: [
    { icon: "usb", titel: "Strom an" }, { icon: "antenne", titel: "Box funkt" }, { icon: "karte", titel: "Auf der Karte", unter: "hack-the-ried.de/karte" },
  ], hinweise: [{ icon: "team", text: "Neue Boxen schaltet das Team für die Karte frei." }] },
];

let nummer = 0;
export const SCHRITTNUMMER = SEITEN.map((s) => (s.schritt ? ++nummer : undefined));
export const SCHRITTE = nummer;
