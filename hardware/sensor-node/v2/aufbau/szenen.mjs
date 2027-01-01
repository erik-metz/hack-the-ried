// Jede Szene wird ein Bild. da = schon eingebaut, neu = neue Teile (orange umrandet).
// um = Versatz in mm, pfeile/strich in Gehäusekoordinaten, blick = Richtung zur Kamera.
import { SCHRAUBEN } from "./teile.mjs";

const TISCH = [-.14, -.42, 1], KISTE = [[-84, -100, 0], [84, 104, 50]], HOCH = [[-84, -100, 0], [84, 104, 100]];
const Q = [1250, 1000]; // Bildformat für die ganze Kiste
const verteile = (namen, um) => namen.map((teil) => ({ teil, um }));
const nr = (i) => String(i + 1).padStart(2, "0");

// Bauzustände: jeder baut auf dem vorigen auf
const Z1 = ["Gehaeuse", "Mutter 0*", "Mutter 1*"];
const Z2 = [...Z1, "Siebring*", "Sieb +58", "Sieb -58"];
const Z3 = [...Z2, "N-Buchse", "N-Dichtring", "N-Mutter", "Antennenkabel lose"];
const ohneLose = (z) => z.filter((n) => n !== "Antennenkabel lose");
const Z4 = [...Z3, "Membran", "Quarzdichtung außen", "Quarzglas", "Quarzdichtung innen", "Quarz-Schraubring"];
const Z5 = [...Z4, "LTR390"];
const bau = (n) => [`Halter ${n}`, n, `Niet ${n} a`, `Niet ${n} b`];
const SPS = ["Halter SPS30", "SPS30", "SPS30 Kapton", "SPS30 Clip*"];
const Z6 = [...Z5, ...SPS, "Niet SPS30*"];
const Z7 = [...Z6, ...bau("BME688"), ...bau("SCD41"), ...bau("SGP41")];
const Z8 = [...Z7, ...bau("RAK"), ...bau("INA226"), ...bau("SHT41")];
const Z9 = [...Z8, "Mikrofon Halter", "Mikrofon", "Niet Mikrofon*"];
const Z10 = [...Z9, "Busplatine"];
const ADERN = ["RAK", "SHT41", "INA226", "LTR390", "SCD41", "SGP41", "BME688", "SPS30", "Mikrofon", "Strom"].map((n) => `Adern ${n}`);
const Z11 = [...ohneLose(Z10), ...ADERN, "Antennenkabel", "Stromkabel", "Kabelhülse", "Kabelkappe"];
const ZU = ["Gehaeuse", "Siebring*", "Sieb +58", "Sieb -58", "N-Buchse", "N-Dichtring", "N-Mutter", "Membran", "Quarzdichtung außen", "Quarzglas", "Kabelkappe", "Stromkabel", "Deckel", "Schraube 0*", "Schraube 1*"];

const einbau = (da, namen, hoehe = 48, extra = {}) => ({
  groesse: Q, rahmen: [[-84, -100, 0], [84, 104, 70]],
  da, neu: namen.flatMap((n) => [{ teil: `Halter ${n}`, um: [0, 0, hoehe] }, { teil: n === "SPS30" ? "SPS30*" : n, um: [0, 0, hoehe] }, { teil: `Niet ${n}*`, um: [0, 0, hoehe + 26] }]), blick: TISCH, ...extra,
});
const NIET = { SPS30: [[-74, -49], [-14, -49]], BME688: [[-1.75, -30.5], [29.8, -30.5]], SCD41: [[45.2, -31], [71.8, -31]], SGP41: [[27, -64], [53, -64]], RAK: [[-48, -2.5], [-48, 50.5]], INA226: [[-17, 14], [17, 14]], SHT41: [[-13, 45], [13, 45]] };
const nietStriche = (namen, h) => namen.flatMap((n) => NIET[n].map(([x, y]) => [[x, y, h + 30], [x, y, 9]]));

const klick = (n, extra = {}) => ({ groesse: [800, 640], da: [`Halter ${n}`], neu: [{ teil: n, um: [0, 0, 20] }], blick: [-.45, -.8, .8], rand: 1.12, ...extra });
const kabel = (n, extra = {}) => ({ groesse: [1000, 1000], ohneRand: true, // Ringsum blass, damit die Aderfarben zählen
  da: ohneLose(Z10).map((teil) => ({ teil, blass: ![n, ...(n === "Strom" ? ["INA226"] : ["Busplatine"]), ...(["Mikrofon", "SPS30", "Strom"].includes(n) ? ["RAK"] : [])].includes(teil) })), neu: [`Adern ${n}`, ...(n === "Strom" ? ["Stromkabel"] : [])], blick: [0, -.22, 1], rahmen: [[-84, -84, 0], [84, 84, 50]], rand: 1.03, ...extra });

export const SZENEN = {
  // Titel und Überblick
  titel: { da: [...ZU, "Antenne"], hoch: [0, 1, 0], blick: [-.55, .3, 1], rahmen: [[-84, -100, 0], [84, 200, 54]], groesse: [1100, 1200] },
  "box-zu": { groesse: [1000, 1000], da: ZU, hoch: [0, 1, 0], blick: [-.55, .3, 1], rahmen: [[-84, -104, 0], [84, 110, 54]] },
  innen: { groesse: Q, rahmen: KISTE, da: Z11, blick: TISCH },

  // Löten üben
  "loet-1": { groesse: [800, 800], da: ["Lötstelle leer"], neu: ["Kolben schräg"], blick: [.5, -1, .6], rahmen: [[-8, -7, -2], [8, 7, 13]] },
  "loet-2": { groesse: [800, 800], da: ["Lötstelle leer", "Kolben schräg"], neu: ["Lötzinn"], blick: [.5, -1, .6], rahmen: [[-8, -7, -2], [8, 7, 13]] },
  "loet-3": { groesse: [800, 800], da: ["Lötstelle gut", "Kolben schräg"], neu: [{ teil: "Lötzinn", um: [5, 1.5, 4] }], ohneRand: true, blick: [.5, -1, .6], rahmen: [[-8, -7, -2], [8, 7, 13]], pfeile: [[[7, 2, 6], [13, 4, 11]]] },
  "loet-4": { groesse: [800, 800], da: ["Lötstelle gut"], neu: [{ teil: "Kolben schräg", um: [-4, -1, 4.5] }], ohneRand: true, blick: [.5, -1, .6], rahmen: [[-8, -7, -2], [8, 7, 13]], pfeile: [[[-2, 0, 6], [-2, 0, 12]]] },
  ...Object.fromEntries([["gut", "Lötstelle gut"], ["wenig", "Lötstelle wenig"], ["viel", "Lötstelle viel"], ["kalt", "Lötstelle kalt"], ["bruecke", "Lötbrücke"]].map(([k, t]) => [`stelle-${k}`, { groesse: [500, 500], da: [t], blick: [.4, -1, .6], rahmen: [[-8, -7, -2], [8, 7, 8]] }])),

  // Stiftleisten
  ...Object.fromEntries(["INA226", "BME688", "SCD41"].map((n) => [`leiste-${n}`, { groesse: [640, 560], da: [`${n} lose`], neu: [{ teil: `${n} Leiste`, um: [0, 0, 11] }], blick: [-.6, -.9, .9], rand: 1.15 }])),
  ...Object.fromEntries(["SHT41", "SGP41", "LTR390"].map((n) => [`leiste-${n}`, { groesse: [640, 560], da: [{ teil: `${n} lose`, dreh: [180, 0, 0] }], neu: [{ teil: `${n} Leiste`, um: [0, 0, 11] }], blick: [-.6, -.9, .9], rand: 1.15 }])),
  "leiste-RAK": { groesse: [1100, 900], da: ["RAK lose"], neu: [{ teil: "RAK Leisten", um: [0, 0, 16] }], blick: [.5, -.8, .9], rand: 1.15, strich: [[[-35.4, 17.8, 24], [-35.4, 17.8, 10]], [[-35.4, 38.1, 24], [-35.4, 38.1, 10]]], text: [{ t: "BOOT-Seite", an: [-35.4, 9, 11], dx: 130, dy: 70, bg: "#ffd23f" }] },
  "rak-kuerzen": { groesse: [1100, 900], da: [{ teil: "RAK", dreh: [180, 0, 0] }], blick: [.5, -.8, .9], rand: 1.2, text: [{ t: "kurz!", an: [-35.4, 23, 18], dx: 110, dy: -190, bg: "#ffd23f" }] },
  "ina-bruecke": { groesse: [1000, 800], da: [{ teil: "INA226 Brücke", dreh: [180, 0, 0] }], blick: [.3, -.8, 1], rand: 1.25, text: [{ t: "IN\u2212 + VBS", an: [9, 2 * 2.54, 11.5], dx: 20, dy: -190, bg: "#ffd23f" }] },
  "rak-plan": { groesse: [1000, 1000], da: ["RAK"], blick: [0, 0, 1], hoch: [0, 1, 0], rahmen: [[-63, 1, 0], [-19, 45, 30]], rand: 1.02,
    text: [...Array.from({ length: 9 }, (_, i) => [{ t: String(i + 1), an: [-37.9, 17.8 + i * 2.54, 20], dx: -62, gross: 25, rund: true, bg: [1, 2].includes(i + 1) ? "#ff8c42" : [8].includes(i + 1) ? "#ff8a8f" : [3, 4, 5, 7].includes(i + 1) ? "#9dbdff" : "#e2e8f0", fg: [6, 9].includes(i + 1) ? "#94a3b8" : "#12171c" }, { t: String(i + 1), an: [-35.4, 17.8 + i * 2.54, 20], dx: 62, gross: 25, rund: true, bg: { 4: "#ffd23f", 5: "#ffb27d", 6: "#c9b0ee", 7: "#7fd6a6", 8: "#fff" }[i + 1] ?? "#e2e8f0", fg: i > 2 && i < 8 ? "#12171c" : "#94a3b8" }]).flat(),
      { t: "innen", an: [-40.4, 43.4, 20], gross: 28 }, { t: "außen", an: [-32.6, 43.4, 20], gross: 28 }] },
  "rak-usb": { groesse: [1200, 900], da: ["RAK"], neu: ["Testantenne", "USB-Stecker"], blick: [.12, -.8, 1], rahmen: [[-62, -40, 8], [-14, 50, 20]], rand: 1.02, text: [{ t: "1", an: [-18, 36, 10], rund: true, dx: 90, dy: 0, gross: 44, bg: "#ff7a00" }, { t: "2", an: [-48, -14, 15], rund: true, dx: 130, dy: 0, gross: 44, bg: "#ff7a00" }] },
  "leiste-mikrofon": { groesse: [640, 560], da: ["Mikrofon Tisch"], blick: [-.6, -.9, .9], rand: 1.5 },
  "leiste-unten": { groesse: [1000, 800], da: [{ teil: "INA226 Tisch", dreh: [180, 0, 0] }], neu: [{ teil: "Kolben schräg", um: [9.9, 1.8, 7.4] }], ohneRand: true, blick: [.3, -1, .8], rahmen: [[-12, -11, -1], [14, 11, 20]] },

  // Busplatine
  "bus-1": { groesse: [1000, 900], da: ["Lochraster"], neu: [1, 2, 3, 4].map((i) => ({ teil: `Busleiste ${i}`, um: [0, 0, 16] })), blick: [-.4, -.9, .9], pfeile: [[[-15, -13, 16], [-15, -13, 5]]] },
  "bus-2": { groesse: [1000, 900], da: [{ teil: "Bus gelötet", dreh: [180, 0, 0] }], blick: [-.4, -.9, .9], rand: 1.15 },
  "bus-3": { groesse: [1000, 900], da: ["Bus gelötet"], blick: [-.3, -.7, 1], rand: 1.15 },

  // Gehäuse vorbereiten
  muttern: { groesse: Q, da: ["Gehaeuse"], neu: SCHRAUBEN.map((_, i) => ({ teil: `Mutter ${nr(i)}`, um: [0, 0, 20] })), blick: TISCH, strich: SCHRAUBEN.map(([x, y]) => [[x, y, 64], [x, y, 50]]) },
  "mutter-nah": { groesse: [900, 1000], da: ["Gehaeuse"], neu: ["Mutter 07", { teil: "Kolben senkrecht", um: [0, 0, 0] }], ohneRand: true, blick: [.35, -.8, .8], rahmen: [[62, -56, 36], [88, -22, 76]] },
  sieb: { da: [...Z1], neu: [{ teil: "Siebring*", um: [0, -30, 0] }, { teil: "Sieb +58", um: [0, -62, 0] }, { teil: "Sieb -58", um: [0, -62, 0] }], blick: [-.35, -1, .55], rahmen: [[-84, -160, 0], [84, 40, 50]], pfeile: [[[-82, -140, 14.5], [-82, -100, 14.5]], [[82, -140, 14.5], [82, -100, 14.5]]] },
  nbuchse: { da: Z2, neu: [{ teil: "N-Buchse", um: [0, -28, 0] }, { teil: "Antennenkabel lose", um: [0, -28, 0] }, { teil: "N-Dichtring", um: [0, -16, 0] }, { teil: "N-Mutter", um: [0, 34, 0] }], blick: [-.5, -.55, 1], rahmen: [[-84, 20, 0], [0, 132, 50]], strich: [[[-44.5, 79, 20], [-44.5, 124, 16]]] },
  membran: { da: [...Z3], neu: [{ teil: "Membran", um: [-34, 0, 0] }], blick: [-1, -.25, .5], rahmen: [[-118, -10, 0], [-60, 90, 50]], pfeile: [[[-112, 40, 20], [-90, 40, 20]]], strich: [[[-117, 55, 20], [-85, 55, 20]]] },
  "quarz-1": { da: [...Z3, "Membran"], neu: [{ teil: "Quarzdichtung außen", um: [0, -28, 0] }, { teil: "Quarzglas", um: [0, -38, 0] }, { teil: "Quarzdichtung innen", um: [0, -48, 0] }], blick: [-.55, -.75, 1], rahmen: [[8, 10, 0], [84, 84, 50]], strich: [[[50, 78, 22.5], [50, 24, 20]]] },
  "quarz-2": { da: [...Z3, "Membran", "Quarzdichtung außen", "Quarzglas", "Quarzdichtung innen"], neu: [{ teil: "Quarz-Schraubring", um: [0, -36, 0] }], blick: [-.55, -.75, 1], rahmen: [[8, 10, 0], [84, 84, 50]], strich: [[[50, 78, 22.5], [50, 40, 20]]], dreh: [{ um: [50, 22, 22], r: 120, flach: .55 }] },
  "quarz-3": { da: Z4, neu: [{ teil: "LTR390", um: [0, -26, 0] }], blick: [-.55, -.75, 1], rahmen: [[8, 10, 0], [84, 84, 50]], pfeile: [[[74, 34, 30], [74, 52, 30]]] },

  // Platinen in die Halter
  "klick-SHT41": klick("SHT41"), "klick-SGP41": klick("SGP41"), "klick-BME688": klick("BME688"), "klick-SCD41": klick("SCD41"), "klick-INA226": klick("INA226"), "klick-RAK": klick("RAK"),
  "klick-mikrofon": { groesse: [800, 640], da: ["Mikrofon Halter"], neu: [{ teil: "Mikrofon", um: [20, 0, 0] }], blick: [.8, -.9, .55], rand: 1.15 },
  "sps-kapton": { groesse: [1000, 900], da: ["SPS30"], neu: ["SPS30 Kapton"], ohneRand: true, blick: [.75, .8, .7], rand: 1.25, text: [{ t: "Kapton", an: [-23.4, -49, 14], dx: -60, dy: 190, bg: "#ffd23f" }, { t: "Stecker frei", an: [-35.5, -28, 16], dx: 170, dy: 190 }] },
  "sps-1": { groesse: [1000, 900], da: ["Halter SPS30"], neu: [{ teil: "SPS30", um: [0, 0, 24] }, { teil: "SPS30 Kapton", um: [0, 0, 24] }], blick: [-.45, -.8, .8], pfeile: [[[-84, -70, 34], [-84, -70, 16]]] },
  "sps-2": { groesse: [1000, 900], da: ["Halter SPS30", "SPS30", "SPS30 Kapton"], neu: [0, 1].map((i) => ({ teil: `SPS30 Clip ${i}`, um: [20, 0, 0] })).concat([2, 3].map((i) => ({ teil: `SPS30 Clip ${i}`, um: [-20, 0, 0] }))), blick: [-.3, -.8, .9], pfeile: [[[-104, -49, 14], [-86, -49, 14]], [[16, -49, 14], [-2, -49, 14]]] },

  // Einbau ins Gehäuse
  "einbau-1": einbau(Z5, ["SPS30"], 50, { strich: nietStriche(["SPS30"], 50) }),
  "einbau-2": einbau(Z6, ["BME688", "SCD41", "SGP41"], 50, { strich: nietStriche(["BME688", "SCD41", "SGP41"], 50) }),
  "einbau-3": einbau(Z7, ["RAK", "INA226", "SHT41"], 50, { strich: nietStriche(["RAK", "INA226", "SHT41"], 50) }),
  "einbau-4": { da: Z8, neu: [{ teil: "Mikrofon Halter", um: [34, 0, 0] }, { teil: "Mikrofon", um: [34, 0, 0] }, { teil: "Niet Mikrofon*", um: [58, 0, 0] }], blick: [.8, -.55, 1], rahmen: [[-84, 0, 0], [10, 84, 50]], strich: [[[-20, 68.5, 20], [-77, 68.5, 20]], [[-20, 41.5, 20], [-77, 41.5, 20]]] },
  "einbau-5": { da: Z9, neu: [{ teil: "Busplatine", um: [0, 0, 44] }], blick: TISCH, rahmen: [[-20, -30, 0], [84, 84, 56]], strich: [[[28.5, -6, 46], [28.5, -6, 6]], [[61.5, -6, 46], [61.5, -6, 6]], [[61.5, 18, 46], [61.5, 18, 6]]] },
  "einbau-plan": { groesse: [1200, 1200], da: Z10, blick: [0, 0, 1], hoch: [0, 1, 0], rahmen: [[-84, -100, 0], [84, 108, 50]], rand: 1.02,
    text: [["RAK3112", -48, 24], ["SHT41", 0, 57], ["INA226", 0, 31], ["Bus", 45, 24], ["LTR390", 50, 50], ["Mikrofon", -62, 75], ["SPS30", -44, -49], ["BME688", 14, -46], ["SCD41", 58, -49], ["SGP41", 40, -78]].map(([t, x, y]) => ({ t, an: [x, y, 50], gross: 30 })) },

  // Verkabeln
  ...Object.fromEntries(["RAK", "SHT41", "INA226", "LTR390", "SCD41", "SGP41", "BME688", "SPS30", "Mikrofon", "Strom"].map((n) => [`kabel-${n}`, kabel(n)])),
  "kabel-loecher": { da: Z10, neu: ["Adern BME688", "Adern SCD41", "Adern SGP41", "Adern SPS30"], ohneRand: true, blick: [0, -1, .9], rahmen: [[-84, -40, 0], [84, 30, 50]], text: [{ t: "links: SPS30 + Strom", an: [-55, -14, 38], dx: 60, dy: 190 }, { t: "rechts: BME688 · SCD41 · SGP41", an: [55, -14, 38], dx: -120, dy: 250 }] },
  "kabel-antenne": { da: ohneLose(Z10), neu: ["Antennenkabel"], blick: [.1, -.45, 1], rahmen: [[-84, 14, 0], [-4, 84, 40]], text: [{ t: "Klick!", an: [-41.5, 40, 12], dx: 210, dy: 40, bg: "#ff7a00" }] },
  strom: { da: ohneLose(Z10), neu: ["Stromkabel", { teil: "Kabelhülse", um: [0, -28, 0] }, { teil: "Kabelkappe", um: [0, -30, 0] }], blick: [-.25, -.75, 1], rahmen: [[-60, -140, 0], [60, 20, 50]], dreh: [{ um: [0, -119, 12.5], r: 90, flach: .6 }] },
  "innen-fertig": { groesse: [1200, 1200], da: Z11, blick: [0, -.22, 1], rahmen: [[-84, -110, 0], [84, 108, 50]] },

  // Schließen
  kleber: { da: Z11, neu: ["Kleber links", "Kleber rechts"], blick: [0, -1, .9], rahmen: [[-84, -40, 0], [84, 30, 50]] },
  silicagel: { groesse: Q, rahmen: HOCH, da: [...Z11, "Kleber links", "Kleber rechts"], neu: [{ teil: "Silicagel", um: [-12, 0, 52] }], blick: TISCH, pfeile: [[[33, 44, 52], [33, 44, 22]]] },
  dichtung: { groesse: Q, rahmen: HOCH, da: [...Z11, "Kleber links", "Kleber rechts"], neu: [{ teil: "Deckeldichtung", um: [0, 0, 34] }], blick: TISCH, pfeile: [[[-98, -60, 84], [-98, -60, 52]], [[98, 40, 84], [98, 40, 52]]] },
  deckel: { groesse: Q, rahmen: HOCH, da: [...Z11, "Deckeldichtung"], neu: [{ teil: "Deckel", um: [0, 0, 46] }], blick: TISCH, pfeile: [[[-98, -60, 98], [-98, -60, 62]], [[98, 40, 98], [98, 40, 62]]] },
  schrauben: { groesse: [1200, 1250], da: ["Gehaeuse", "Deckel", "N-Buchse", "N-Dichtring", "N-Mutter", "Siebring*", "Kabelkappe", "Schraube 0*", "Schraube 1*"], blick: [0, 0, 1], hoch: [0, 1, 0],
    // erst Trennwand, dann über Kreuz von der Mitte nach außen
    text: [15, 14, 16, 2, 7, 3, 8, 10, 13, 12, 11, 1, 6, 0, 9, 5, 4].map((i, k) => ({ t: String(k + 1), an: [...SCHRAUBEN[i], 57], rund: true, gross: 30, bg: k < 3 ? "#ff7a00" : "#fff" })) },

  // Anbringen
  antenne: { groesse: [900, 1300], da: ZU, neu: [{ teil: "Antenne", um: [0, 34, 0] }], hoch: [0, 1, 0], blick: [-.4, .2, 1], rahmen: [[-84, -100, 0], [84, 250, 54]], strich: [[[-44.5, 140, 24], [-44.5, 104, 21]]], dreh: [{ um: [-44.5, 150, 24], r: 90, flach: .35 }] },
  rueckseite: { groesse: [1100, 1200], da: ZU, hoch: [0, 1, 0], blick: [0, 0, 1], rahmen: [[-84, -104, 0], [84, 110, 54]], text: [{ t: "Schraube", an: [0, 92, 6], dx: 0, dy: -70 }, { t: "Schraube", an: [32, -92, 6], dx: 150, dy: 50 }, { t: "Kabelbinder", an: [-21.5, -92, 6], dx: -190, dy: 50 }] },
};

// Einzelbilder für Teileliste und Teilekästen
const einzeln = (teil, extra = {}) => ({ groesse: [420, 340], da: [typeof teil === "string" ? { teil } : teil].flat(), blick: [-.5, -.8, .8], rand: 1.12, ...extra });
Object.assign(SZENEN, {
  "teil-gehaeuse": einzeln("Gehaeuse"), "teil-deckel": einzeln("Deckel"),
  ...Object.fromEntries(["SHT41", "SGP41", "BME688", "SCD41", "INA226", "RAK", "SPS30"].map((n) => [`teil-halter-${n}`, einzeln(`Halter ${n}`)])),
  "teil-halter-mikrofon": einzeln("Mikrofon Halter", { blick: [.9, -.7, .6] }),
  "teil-clip": einzeln("SPS30 Clip 3", { blick: [-.9, -.8, .5] }),
  "teil-schraubring": einzeln("Quarz-Schraubring", { blick: [-.6, -1, .7] }),
  "teil-kappe": einzeln("Kabelkappe", { blick: [-.9, .8, .6] }),
  "teil-dichtung": einzeln("Deckeldichtung"), "teil-niet": einzeln("Niet BME688 a", { blick: [-.5, -.8, .35] }),
  "teil-quarzdichtung": einzeln("Quarzdichtung Tisch"), "teil-huelse": einzeln("Kabelhülse", { blick: [-.9, -.8, .6] }), "teil-siebring": einzeln("Siebring +58", { blick: [-.6, -1, .5] }),
  ...Object.fromEntries(["SHT41", "SGP41", "BME688", "SCD41", "INA226", "LTR390"].map((n) => [`teil-${n}`, einzeln(`${n} lose`, { blick: [-.3, -.6, 1] })])),
  "teil-mikrofon": einzeln("Mikrofon Tisch", { blick: [-.3, -.6, 1] }), "teil-RAK": einzeln("RAK lose", { blick: [-.3, -.6, 1] }), "teil-SPS30": einzeln("SPS30", { blick: [-.3, .7, 1] }),
  "teil-bus": einzeln("Lochraster"), "teil-busleisten": einzeln([1, 2, 3, 4].map((i) => ({ teil: `Busleiste ${i}`, um: [0, -i * 4, 0] }))),
  "teil-leiste": einzeln("INA226 Leiste", { blick: [-1, -.5, .6] }),
  "teil-schraube": einzeln("Schraube Tisch", { blick: [-.5, -.8, .5] }), "teil-mutter": einzeln("Mutter Tisch", { blick: [-.5, -.8, .6] }),
  "teil-glas": einzeln("Glas Tisch"), "teil-sieb": einzeln("Sieb Tisch"), "teil-membran": einzeln("Membran Tisch"),
  "teil-nbuchse": einzeln([{ teil: "N-Buchse" }, { teil: "Antennenkabel lose" }, { teil: "N-Dichtring", um: [0, 8, 0] }, { teil: "N-Mutter", um: [0, 34, 0] }], { blick: [-.5, -.7, .8] }),
  "teil-steckkabel": einzeln("Steckkabel"), "teil-spskabel": einzeln("Kabel SPS30"), "teil-kapton": einzeln("Kapton Rolle"), "teil-butyl": einzeln("Butyl Rolle"), "teil-kabel": einzeln("Kabel Tisch"), "teil-silicagel": einzeln("Silicagel"),
  "teil-antenne": einzeln("Antenne", { blick: [-.4, .2, 1], hoch: [1, .55, 0] }),
});
