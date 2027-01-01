// Teile, die im CAD-Export fehlen oder dort nur Hüllen sind: Platinen mit
// Stiftleisten, Schrauben, Einschmelzmuttern, Glas, Kabel und Werkzeug.
// Alles in Gehäusekoordinaten (X rechts, Y oben, Z zum Deckel), Millimeter.
export const SCHRAUBEN = [
  ...[-79.5, 79.5].flatMap((x) => [-79.5, -38, 4, 44, 75.1].map((y) => [x, y])),
  ...[-27, 27].flatMap((x) => [-79.5, 75.1].map((y) => [x, y])),
  ...[-36, 0, 36].map((x) => [x, -12]),
];
export const BUS = { blau: "#2f6fed", weiss: "#ffffff", gruen: "#1fa35c", rot: "#e5383b" };
const R = 2.54;

export function eigeneTeile(THREE, farben) {
  const T = {};
  const mat = (c, o = {}) => new THREE.MeshLambertMaterial({ color: c, side: THREE.DoubleSide, ...o });
  const M = (g, c, p = [0, 0, 0], r = [0, 0, 0]) => { const m = new THREE.Mesh(g, typeof c === "string" ? mat(c) : c); m.position.set(...p); m.rotation.set(...r); return m; };
  const quader = (w, h, d, c, p, r) => M(new THREE.BoxGeometry(w, h, d), c, p, r);
  const zyl = (r1, r2, h, c, p, r = [Math.PI / 2, 0, 0], n = 48) => M(new THREE.CylinderGeometry(r1, r2, h, n), c, p, r); // Achse Z, r1 oben
  const dreh = (pts, c, p, r = [Math.PI / 2, 0, 0], n = 48) => M(new THREE.LatheGeometry(pts.map((q) => new THREE.Vector2(...q)), n), c, p, r);
  const G = (...k) => { const g = new THREE.Group(); g.add(...k.flat()); return g; };
  const rohr = (pts, r, c) => M(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), false, "centripetal"), 80, r, 12), c);
  const text = (w, h, malen, p, r) => {
    const cv = document.createElement("canvas"); cv.width = w * 24; cv.height = h * 24; const x = cv.getContext("2d"); x.scale(24, 24); malen(x, w, h);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    const m = M(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, polygonOffset: true, polygonOffsetFactor: -2 }), p, r); m.userData.text = true; return m;
  };
  // Stiftleiste: n Stifte entlang Y, Kunststoff auf z = 0, lange Stifte nach +Z.
  const leiste = (n, c = "#20262c") => G(
    quader(2.5, n * R, 2.5, c, [0, 0, 1.25]),
    Array.from({ length: n }, (_, i) => quader(.64, .64, 11.5, "#d9b44a", [0, (i - (n - 1) / 2) * R, 3])),
  );
  // Platine: Bauteilseite +Z, Stiftleiste am Rand +X. umgedreht: Bauteile unten, Stifte trotzdem oben.
  function platine({ w, h, t = 1.6, c, pins, umgedreht, teile = () => [], lasche, loecher = [], ohneStifte }) {
    const s = new THREE.Shape(); const x0 = -w / 2, y0 = -h / 2;
    if (lasche) { const a = lasche.b / 2, k = x0 + lasche.l; s.moveTo(k, y0); s.lineTo(-x0, y0); s.lineTo(-x0, -y0); s.lineTo(k, -y0); s.lineTo(k - 1.5, -y0 - 2); s.lineTo(k - 1.5, a); s.lineTo(x0, a); s.lineTo(x0, -a); s.lineTo(k - 1.5, -a); s.lineTo(k - 1.5, y0 + 2); s.closePath(); }
    else { s.moveTo(x0, y0); s.lineTo(-x0, y0); s.lineTo(-x0, -y0); s.lineTo(x0, -y0); s.closePath(); }
    for (const [x, y, r] of loecher) { const l = new THREE.Path(); l.absarc(x, y, r, 0, Math.PI * 2, true); s.holes.push(l); }
    const px = w / 2 - 1.5, n = pins.length;
    const brett = G(M(new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false, curveSegments: 24 }), c));
    const ober = G(teile(t),
      pins.map((_, i) => zyl(.85, .85, .12, "#d9b44a", [px, (i - (n - 1) / 2) * R, t + .03])),
      pins.map((_, i) => zyl(.85, .85, .12, "#d9b44a", [px, (i - (n - 1) / 2) * R, -.03])),
      text(w, h, (x, W, H) => { x.fillStyle = "#fff"; x.font = "700 1.35px Arial"; x.textAlign = "right"; x.textBaseline = "middle"; pins.forEach((l, i) => x.fillText(l, W - 2.7, H / 2 - (i - (n - 1) / 2) * R)); }, [0, 0, t + .06]));
    const g = new THREE.Group(); const k = G(brett, ober);
    if (umgedreht) { k.rotation.x = Math.PI; k.position.z = t; }
    g.add(k);
    if (!ohneStifte) { const l = leiste(n); l.position.set(px, 0, t); g.add(l); g.add(...Array.from({ length: n }, (_, i) => dreh([[0, .1], [.35, 0], [.9, -0.9].map(Math.abs)], "#c8ced4", [px, (i - (n - 1) / 2) * R, 0], [-Math.PI / 2, 0, 0], 16))); }
    return g;
  }
  const setz = (g, p, rz = 0) => { const a = new THREE.Group(); a.add(g); a.rotation.z = rz; a.position.set(...p); const b = new THREE.Group(); b.add(a); return b; };
  const chip = (w, h, d, c, x, y) => (t) => quader(w, h, d, c, [x, y, t + d / 2]);
  const alle = (...f) => (t) => f.map((q) => q(t));
  const klein = (x, y) => chip(1.6, .9, .6, "#c9b79a", x, y);

  // Reihenfolge der Pins von unten (-Y) nach oben (+Y), Stiftleiste rechts, Blick auf die Bauteile.
  const I2C4 = ["VIN", "GND", "SCL", "SDA"];
  const P = {
    SHT41: { w: 13, h: 10.5, t: 1.2, c: "#6b3fa0", pins: I2C4, umgedreht: true, loecher: [[-3.6, -2.4, 1.5]], teile: alle(chip(1.6, 1.6, .7, "#222", -4, 2.6), klein(0, 2.4), klein(0, 0), klein(0, -2.4)) },
    SGP41: { w: 13, h: 10.5, t: 1.2, c: "#6b3fa0", pins: I2C4, umgedreht: true, loecher: [[-3.6, -2.4, 1.5]], teile: alle(chip(2.5, 2.5, .9, "#222", -3.6, 2.4), (t) => zyl(.5, .5, .1, "#eee", [-3.6, 2.4, t + .95]), klein(0, 1.5), klein(0, -1.5)) },
    BME688: { w: 18.5, h: 16.5, t: 1.6, c: "#22282e", pins: ["VCC", "GND", "SCL", "SDA", "SDO", "CS"], lasche: { l: 5, b: 5 }, loecher: [[-2, 5.6, 1.5], [-2, -5.6, 1.5]], teile: alle(chip(3, 3, .9, "#dfe3e6", -7.2, 0), chip(2.2, 3, .8, "#111", 0, 0), klein(-3, 0), klein(2.8, 5), klein(2.8, -5)) },
    INA226: { w: 21, h: 20.2, t: 1.6, c: "#1b56b0", pins: ["IN+", "IN-", "VBS", "ALE", "SCL", "SDA", "GND", "VCC"], loecher: [[-7.5, 7.3, 1.9], [-7.5, 2.45, 1.5], [-7.5, -2.45, 1.5], [-7.5, -7.3, 1.9]], teile: alle(chip(3.2, 6.4, .8, "#20262c", -2.2, 0), chip(3, 3, 1, "#111", 2.2, -5.5), klein(2.5, 2), klein(2.5, 5)) },
    SCD41: { w: 21.5, h: 13.7, t: 1.6, c: "#15599c", pins: ["GND", "VCC", "SCL", "SDA"], teile: alle(chip(10.1, 10.1, 1, "#c9a227", -4.2, 0), chip(8.6, 8.6, 5.5, "#cfd5da", -4.2, 0), chip(4.5, 4.8, 5.55, "#ffffff", -4.2, 0), klein(4.5, 3.5), klein(4.5, 0), klein(4.5, -3.5)) },
    LTR390: { w: 18.4, h: 14, t: 1.2, c: "#d62839", pins: ["GND", "INT", "SCL", "SDA", "VCC"], umgedreht: true, loecher: [[2.6, 0, 1.6]], teile: alle(chip(2, 2, .8, "#f4f4f4", -7, 0), chip(2.6, 3, .9, "#111", -3.6, 0), klein(-3, 4.5), klein(-3, -4.5), klein(0, 4.5)) },
  };
  for (const [n, p] of Object.entries(P)) {
    T[`${n} lose`] = setz(platine({ ...p, ohneStifte: true, umgedreht: false }), [0, 0, 0]);
    T[`${n} Tisch`] = setz(platine(p), [0, 0, 0]);
    T[`${n} Leiste`] = setz(leiste(p.pins.length), [p.w / 2 - 1.5, 0, p.t]);
  }
  T.SHT41 = setz(platine(P.SHT41), [0, 45, 8.8]);
  T.SGP41 = setz(platine(P.SGP41), [40, -64, 8.8]);
  T.INA226 = setz(platine(P.INA226), [0, 14, 8.8]);
  T.BME688 = setz(platine(P.BME688), [14, -30.5, 8.8], Math.PI);
  T.SCD41 = setz(platine(P.SCD41), [58.5, -31, 8.8], Math.PI / 2);
  { // LTR im Schraubring: Chip auf der Achse (x = 50, z = 22,5), Bauteile zum Dach, Stifte ins Gehäuse
    const g = platine(P.LTR390), a = new THREE.Group(), m = new THREE.Matrix4(), k = Math.PI / 36;
    const ex = new THREE.Vector3(0, -Math.sin(k), Math.cos(k)), ez = new THREE.Vector3(0, -Math.cos(k), -Math.sin(k)), ey = ez.clone().cross(ex);
    m.makeBasis(ex, ey, ez); g.applyMatrix4(m); a.add(g); a.position.set(50, 66.1, 28.1); T.LTR390 = G(a);
  }
  const mikro = () => G(zyl(6.4, 6.4, 1.6, "#22282e", [0, 0, .8]), quader(2.8, 3.8, 1, "#c9a227", [0, -2, 2.1]), quader(3, 1.4, .8, "#c9b79a", [0, 1.8, 2]),
    [-1, 1].map((s) => { const l = leiste(3); l.position.set(s * 3.81, 0, 1.6); return l; }));
  { const g = mikro(); T["Mikrofon Tisch"] = setz(mikro(), [0, 0, 0]); g.rotation.y = Math.PI / 2; const a = new THREE.Group(); a.add(g); a.position.set(-75.2, 55, 20); T.Mikrofon = G(a); }

  // RAK3112: Abschirmblech und USB-C-Buchse auf die CAD-Platine setzen (Name wird in renderer.mjs ergänzt)
  T["RAK Extra"] = G(quader(14, 20, .5, "#e3e8eb", [-47.5, 31, 11.8]), text(14, 20, (x) => { x.fillStyle = "#20262c"; x.textAlign = "center"; x.font = "800 3px Arial"; x.fillText("RAK", 7, 8); x.font = "700 2.2px Arial"; x.fillText("3112", 7, 11.5); }, [-47.5, 31, 12.1]), quader(9, 7.4, 3.2, "#c3cad0", [-48, 6.6, 11.5]));

  // Busplatine: 33 × 24, vier Reihen mit je 10 Stiften
  const reihen = [BUS.blau, BUS.weiss, BUS.gruen, BUS.rot];
  const lochraster = (w, h, unten) => text(w, h, (x, W, H) => {
    if (unten) { x.fillStyle = "#c77b43"; for (let j = 0; j < 9; j++) x.fillRect(0, H / 2 + (j - 4) * R - 1, W, 2); }
    x.fillStyle = "#3b2a1c"; for (let i = 0; i < 12; i++) for (let j = 0; j < 9; j++) { x.beginPath(); x.arc(W / 2 + (i - 5.5) * R, H / 2 + (j - 4) * R, .55, 0, 7); x.fill(); }
  }, [0, 0, unten ? -.02 : 1.52], unten ? [Math.PI, 0, 0] : [0, 0, 0]);
  const bus = (stifte = true, schienen = true) => {
    const g = G(quader(33, 24, 1.5, "#c98d5a", [0, 0, .75]), lochraster(33, 24), lochraster(33, 24, true));
    reihen.forEach((c, j) => {
      const y = (1 - j) * R + (j < 2 ? 0 : 0);
      if (stifte) { const l = leiste(10, c); l.rotation.z = Math.PI / 2; l.position.set(0, y, 1.5); g.add(l); }
      if (schienen) g.add(M(new THREE.CapsuleGeometry(.95, 22, 6, 16), "#c8ced4", [0, y, -.35], [0, 0, Math.PI / 2]));
    });
    return g;
  };
  T.Busplatine = setz(bus(), [45, 6, 4.4]);
  T["Bus Tisch"] = setz(bus(true, false), [0, 0, 0]);
  T["Bus gelötet"] = setz(bus(true, true), [0, 0, 0]);
  T["Lochraster"] = setz(bus(false, false), [0, 0, 0]);
  reihen.forEach((c, j) => { const l = leiste(10, c); l.rotation.z = Math.PI / 2; T[`Busleiste ${j + 1}`] = setz(l, [0, (1 - j) * R, 1.5]); });

  // Verschraubung
  const schraube = () => G(dreh([[0, 0], [2.75, 0], [2.75, 3], [1.5, 3], [1.5, 1], [0, 1]], "#8b949c", [0, 0, 0]), zyl(1.5, 1.5, 10, "#a9b1b8", [0, 0, -5]));
  const mutter = () => dreh([[1.35, 0], [2.2, 0], [2.2, 1.8], [1.9, 1.9], [1.9, 2.8], [2.2, 2.9], [2.2, 5], [1.35, 5], [1.35, 0]], "#d8a431", [0, 0, 0]);
  SCHRAUBEN.forEach(([x, y], i) => { const n = String(i + 1).padStart(2, "0"); T[`Schraube ${n}`] = setz(schraube(), [x, y, 54]); T[`Mutter ${n}`] = setz(mutter(), [x, y, 45]); });
  T["Schraube Tisch"] = setz(schraube(), [0, 0, 0]); T["Mutter Tisch"] = setz(mutter(), [0, 0, 0]);

  // Quarzfenster: Dichtung, Glas, Dichtung auf der Dachachse
  const dachachse = (teil, tief) => { const g = G(teil); const k = Math.PI / 36, a = new THREE.Group(); g.rotation.x = Math.PI / 2 + k; a.add(g); a.position.set(50, 82.03 - tief * Math.cos(k), 22.5 - tief * Math.sin(k)); return G(a); };
  const scheibe = (r, r2, d, c) => dreh([[r2, 0], [r, 0], [r, d], [r2, d], [r2, 0]], c, [0, 0, 0]);
  const glas = () => zyl(10, 10, 2, mat("#a9dcf5", { transparent: true, opacity: .85 }), [0, 0, 1]);
  T["Quarzdichtung außen"] = dachachse(scheibe(10.15, 8.5, .8, farben.TPU.farbe), 1.8);
  T["Quarzglas"] = dachachse(glas(), 2.6);
  T["Quarzdichtung innen"] = dachachse(scheibe(10.15, 8.5, .8, farben.TPU.farbe), 4.6);
  T["Glas Tisch"] = setz(glas(), [0, 0, 0]); T["Quarzdichtung Tisch"] = setz(scheibe(10.15, 8.5, .8, farben.TPU.farbe), [0, 0, 0]);

  // Siebgewebe Ø 20 und Membran Ø 20
  const sieb = () => G(zyl(10, 10, .3, "#b9c1c8", [0, 0, .15]), ...[.32, -.02].map((z, i) => text(20, 20, (x) => { x.beginPath(); x.arc(10, 10, 9.8, 0, 7); x.clip(); x.strokeStyle = "#4d565e"; x.lineWidth = .22; for (let q = 0; q <= 20; q += 1) { x.beginPath(); x.moveTo(q, 0); x.lineTo(q, 20); x.moveTo(0, q); x.lineTo(20, q); x.stroke(); } }, [0, 0, z], i ? [Math.PI, 0, 0] : [0, 0, 0])));
  T["Sieb Tisch"] = setz(sieb(), [0, 0, 0]);
  for (const x of [-58, 58]) { const g = sieb(); g.rotation.x = Math.PI / 2; const a = new THREE.Group(); a.add(g); a.position.set(x, -86, 14.5); T[`Sieb ${x > 0 ? "+" : "-"}58`] = G(a); }
  { const g = zyl(10, 10, .3, "#ffffff", [-84.1, 55, 20], [0, 0, Math.PI / 2]); T.Membran = G(g); T["Membran Tisch"] = setz(G(zyl(10, 10, .3, "#ffffff", [0, 0, .15])), [0, 0, 0]); }

  // Antenne, Antennenkabel, Stromkabel
  T.Antennenkabel = G(rohr([[-44.5, 71, 20], [-44.5, 63, 20], [-38, 56, 20], [-34, 47, 18], [-37, 41, 15], [-41.5, 40, 12.5]], .9, "#8a5a2b"), zyl(1.6, 1.6, 1.6, "#d9b44a", [-41.5, 40, 12]));
  T.Antenne = G(M(new THREE.CylinderGeometry(9, 9, 24, 48), "#b9c1c8", [-44.5, 116, 24]), M(new THREE.CylinderGeometry(7.5, 8, 230, 48), "#eef1f3", [-44.5, 243, 24]), M(new THREE.SphereGeometry(7.5, 32, 16), "#eef1f3", [-44.5, 358, 24]));
  T.Stromkabel = G(rohr([[0, -160, 12.5], [0, -110, 12.5], [0, -62, 12.5], [-3, -42, 26], [-25, -20, 35], [-50, -15, 36], [-55, -5, 36], [-40, 1, 36], [-14, 1, 32], [4, 3, 29], [9, 5.5, 22]], 2, "#2a3036"));
  // SPS30: 41 × 41 × 12, Stecker an der Seite zur Trennwand
  T.SPS30 = G(quader(40.6, 40.6, 12.2, "#6cc24a", [-44, -49, 14.9]), quader(14, 20, .3, "#20262c", [-57, -58.5, 21]), quader(11, 11, .3, "#ffffff", [-57.5, -60, 21.15]),
    text(24, 8, (x) => { x.fillStyle = "#2f6d17"; x.font = "800 4.6px Arial"; x.textAlign = "center"; x.fillText("SPS30", 12, 6); }, [-36, -49, 21.1]),
    quader(11, 1.2, 5, "#f4f4f4", [-35.5, -28.4, 15.5]), Array.from({ length: 5 }, (_, i) => quader(.6, 1.6, .6, "#d9b44a", [-38.5 + i * 1.5, -28.2, 15.5])));
  // N-Buchse: Flansch innen, Gewinde durch das Dach, Dichtring und Mutter außen
  const nachse = (teil, y0) => { const g = G(teil); const k = Math.PI / 36; g.rotation.x = -(Math.PI / 2) + k; const a = new THREE.Group(); a.add(g); a.position.set(-44.5, y0, 19 + (84 - 1.66 - y0) * -Math.tan(k)); return G(a); };
  const riefen = (r, z0, z1) => { const q = [[0, z0]]; for (let z = z0; z < z1; z += 1.5) q.push([r - .7, z], [r, z + .75]); q.push([r - .7, z1], [r - 2.2, z1], [r - 2.2, z1 - 6], [0, z1 - 6]); return q; };
  T["N-Buchse"] = nachse(G(zyl(10.8, 10.8, 3.2, "#c8a135", [0, 0, 1.6]), zyl(5, 5, 6.5, "#c8a135", [0, 0, -3]), dreh(riefen(8, 3, 27), "#d2ab3d", [0, 0, 0]), zyl(1.4, 1.4, 6, "#d9b44a", [0, 0, 23])), 75.9);
  T["N-Dichtring"] = nachse(dreh([[8.2, 0], [10.4, 0], [10.4, 1.6], [8.2, 1.6], [8.2, 0]], "#20262c", [0, 0, 0]), 82.6);
  T["N-Mutter"] = nachse(G(dreh([[8.1, 0], [11.5, 0], [11.5, 4], [8.1, 4], [8.1, 0]], "#d8dde1", [0, 0, 0], undefined, 6)), 84.3);
  const buchse = (p, r) => { const g = G(quader(13, 20, 7.5, "#2a3036", [0, 0, 0]), quader(9, 6, 3.2, "#c3cad0", [0, -12, 0])); g.position.set(...p); if (r) g.rotation.set(...r); return G(g); };
  T["USB-C"] = buchse([0, -168, 12.5]);
  T["Kabel Tisch"] = G(rohr([[0, -6, 2], [0, 14, 2], [14, 26, 2], [30, 14, 2], [14, 2, 2], [-4, 16, 2], [4, 38, 2], [22, 46, 2]], 2, "#2a3036"), buchse([0, -14, 3]));

  // Silicagel-Beutel
  T.Silicagel = G(quader(26, 20, 5, "#f4f7f9", [45, 44, 10]), text(26, 20, (x) => { x.fillStyle = "#2878b8"; x.font = "700 4px Arial"; x.textAlign = "center"; x.fillText("SILICA", 13, 9); x.fillText("GEL", 13, 14); }, [45, 44, 12.6]));

  // Kleber in den Kabellöchern der Trennwand
  for (const x of [-55, 55]) T[`Kleber ${x > 0 ? "rechts" : "links"}`] = G(M(new THREE.SphereGeometry(7.5, 32, 20), mat("#ffe9a8"), [x, -12, 36]));

  // Werkzeug
  const kolben = (p, r) => { // Spitze im Ursprung, Achse +Z
    const g = G(dreh([[0, 0], [.5, .3], [1.9, 9], [1.9, 14], [0, 14]], "#b87333", [0, 0, 0]), zyl(2.6, 2.6, 26, "#c3cad0", [0, 0, 27]), zyl(6.5, 5.5, 8, "#20262c", [0, 0, 44]), zyl(6, 5, 46, "#1d7bd8", [0, 0, 71]));
    g.position.set(...p); g.rotation.set(...r); return G(g);
  };
  T["Kolben schräg"] = kolben([-.9, -.5, 2.1], [.25, -.85, 0]);
  T["Kolben senkrecht"] = kolben([79.5, -38, 50], [0, 0, 0]);
  T["Lötzinn"] = G(rohr([[1.0, .3, 2.4], [9, 2, 8], [22, 5, 17], [40, 9, 26]], .5, "#dfe5ea"));

  // Lötstellen groß: Lötauge mit Stift, verschiedene Zinnmengen
  const stelle = (profil, c = "#d3dae0") => G(quader(16, 14, 1.6, "#2e8b57", [0, 0, -.8]), dreh([[.5, .06], [2.1, .06], [2.1, .12], [.5, .12]], "#d9a441", [0, 0, 0]), quader(.9, .9, 7, "#d9b44a", [0, 0, 1]), profil ? dreh(profil, c, [0, 0, .1]) : []);
  T["Lötstelle leer"] = stelle(null);
  T["Lötstelle gut"] = stelle([[2.1, 0], [1.5, .35], [1, 1], [.78, 2], [.68, 2.8], [0, 2.85]]);
  T["Lötstelle wenig"] = stelle([[1.2, 0], [.9, .25], [.7, .6], [0, .6]]);
  T["Lötstelle viel"] = stelle([[2.2, 0], [3, .9], [3.1, 2], [2.5, 3.2], [1.4, 4], [0, 4.2]]);
  { const g = stelle([[1.5, 0], [2.4, .5], [1.7, 1.1], [2, 1.7], [1, 2.1], [.9, 2.7], [0, 2.7]], "#8d969e"); T["Lötstelle kalt"] = g; }
  T["Lötbrücke"] = G(quader(16, 14, 1.6, "#2e8b57", [0, 0, -.8]), [-2.4, 2.4].map((x) => [dreh([[.5, .06], [1.9, .06], [1.9, .12], [.5, .12]], "#d9a441", [x, 0, 0]), quader(.9, .9, 7, "#d9b44a", [x, 0, 1]), dreh([[1.9, 0], [1.6, .9], [.9, 1.8], [0, 2.3]], "#d3dae0", [x, 0, .1])]).flat(), M(new THREE.CapsuleGeometry(1, 3, 8, 20), "#d3dae0", [0, 0, .9], [0, 0, Math.PI / 2]));

  // Kabelbündel (vier Adern) von den Platinen zur Busplatine
  const buendel = (pts, quer = [0, 1, 0], farb = reihen, d = 1.5) => G(farb.map((c, i) => rohr(pts.map((p) => p.map((v, k) => v + quer[k] * (i - (farb.length - 1) / 2) * d)), .65, c)));
  T["Adern SHT41"] = buendel([[5, 45, 21], [6, 45, 27], [16, 43, 31], [30, 28, 27], [36, 10, 24], [37, 6, 17]]);
  T["Adern INA226"] = buendel([[9, 14, 21], [10, 14, 27], [20, 13, 29], [33, 9, 25], [39.5, 6, 17]]);
  T["Adern LTR390"] = buendel([[50, 52, 34], [50, 46, 34], [49, 36, 34], [47, 16, 28], [47, 6, 17]], [1, 0, 0]);
  T["Adern RAK"] = buendel([[-36, 24, 12], [-34, 24, 24], [-20, 27, 34], [10, 30, 36], [32, 20, 32], [42, 6, 17]]);
  T["Adern SCD41"] = buendel([[58, -22, 22], [58, -20, 30], [56, -12, 36], [55, 0, 34], [51, 6, 17]], [1, 0, 0], reihen, 1.3);
  T["Adern SGP41"] = buendel([[44.5, -64, 22], [48, -63, 30], [60, -50, 38], [56, -24, 37], [54, -12, 35], [53, 0, 31], [49, 6, 17]], [1, 0, .4], reihen, 1.2);
  T["Adern BME688"] = buendel([[6.5, -30.5, 22], [8, -31, 32], [28, -34, 38], [48, -24, 38], [53, -12, 37], [51, 0, 32], [45, 6, 17]], [0, .7, .7], reihen, 1.2);
  T["Adern SPS30"] = buendel([[-35.5, -27.5, 15.5], [-38, -22, 20], [-50, -17, 32], [-55, -12, 36], [-52, -2, 37], [-20, 0, 38], [20, 0, 36], [34, 4, 28], [40, 6, 17]], [0, .7, .7], reihen, 1.2);
  T["Adern Mikrofon"] = G(buendel([[-64, 51, 20], [-58, 51, 25], [-54, 46, 27], [-57, 38, 24], [-58.5, 30, 13]], [0, .6, .8], ["#ffd23f", "#ff8c42", "#9b6dd6"], 1.3),
    buendel([[-64, 59, 20], [-56, 60, 27], [-30, 62, 36], [10, 62, 36], [30, 40, 33], [44, 6, 17]], [0, .6, .8], [BUS.rot, BUS.rot, BUS.blau], 1.3));
  return T;
}
