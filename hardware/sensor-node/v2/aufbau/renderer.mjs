// Zeichnet die Aufbau-Bilder im Stil einer Klemmbaustein-Anleitung: matte Flächen,
// schwarze Kanten, neue Teile orange umrandet. Läuft im Browser (siehe render.mjs).
import * as THREE from "three";
import { STLLoader } from "three/addons/loaders/STLLoader.js";
import { toCreasedNormals } from "three/addons/utils/BufferGeometryUtils.js";
import { SZENEN } from "./szenen.mjs";
import { eigeneTeile } from "./teile.mjs";

const SS = 2; // Supersampling
const AKZENT = new THREE.Color("#ff7a00");

const farben = (await (await fetch("/www/hack-the-ried/lib/aufbauFarben.json")).json()).teile;
const html = await (await fetch("/3d-parts/sensor/v1/sensorbox-v1-3d.html")).text();
const json = html.slice(html.indexOf("const DATA=") + 11, html.indexOf(", GROUPS="));
const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer;

// Diese Hüllen ersetzt teile.mjs durch ausgearbeitete Platinen.
const ERSETZT = ["BME688", "INA226", "SCD41", "SGP41", "SHT41", "LTR390", "Mikrofon", "Busplatine", "Quarzglas mit Dichtungen", "SPS30", "N-Buchse"];
const UMBENANNT = { "Gehäuse": "Gehaeuse", "Quarz-Schraubring mit LTR": "Quarz-Schraubring", "Kabelverschraubung Kappe": "Kabelkappe", "Kabelverschraubung Hülse": "Kabelhülse", "Deckeldichtung (Schnur 2,4 × 1,8)": "Deckeldichtung" };

function farbeFuer(name, gruppe) {
  if (name.startsWith("SPS30 Clip")) return farben["SPS30 Clip"].farbe;
  if (farben[name]) return farben[name].farbe;
  if (gruppe === "seal" || gruppe === "rivet") return farben.TPU.farbe;
  return { RAK: "#2b3138" }[name] ?? "#999999";
}

const TEILE = {}; // Name -> THREE.Group in Gehäusekoordinaten
for (const s of JSON.parse(json)) {
  const name = UMBENANNT[s.name] ?? s.name;
  if (ERSETZT.includes(name)) continue;
  const q = new Int32Array(bytes(s.v)), pos = new Float32Array(q.length);
  for (let i = 0; i < q.length; i++) pos[i] = q[i] / 100;
  let g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(bytes(s.f)), 1));
  g = toCreasedNormals(g, 0.6);
  const gruppe = new THREE.Group();
  gruppe.add(new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: farbeFuer(name, s.group), side: THREE.DoubleSide })));
  TEILE[name] = gruppe;
}
{ // Der Deckel ist in der 3D-Ansicht stark vereinfacht. Hier zählt der Schriftzug, deshalb die Druckdatei.
  const g = toCreasedNormals(await new STLLoader().loadAsync("/3d-parts/sensor/v1/1_PETG/Deckel.stl"), .6), alt = new THREE.Box3().setFromObject(TEILE.Deckel);
  g.rotateX(Math.PI); g.computeBoundingBox(); g.translate(...alt.min.clone().sub(g.boundingBox.min).toArray());
  TEILE.Deckel.children[0].geometry = g;
}
Object.assign(TEILE, eigeneTeile(THREE, farben));
for (const [name, g] of Object.entries(TEILE)) g.name = name;
TEILE.RAK.add(...TEILE["RAK Extra"].children); delete TEILE["RAK Extra"];
TEILE["RAK lose"] = TEILE.RAK.clone(true); TEILE.RAK.add(TEILE["RAK Leisten"].clone(true)); // mit eingelöteten Stiftleisten
window.TEILE = TEILE;

const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
const idMat = (id, neu) => new THREE.ShaderMaterial({
  side: THREE.DoubleSide, uniforms: { id: { value: id }, neu: { value: neu } },
  vertexShader: "varying vec3 n;varying float z;void main(){n=normalMatrix*normal;vec4 p=modelViewMatrix*vec4(position,1.);z=p.z;gl_Position=projectionMatrix*p;}",
  fragmentShader: "uniform float id;uniform float neu;varying vec3 n;varying float z;void main(){vec3 m=normalize(n);if(!gl_FrontFacing)m=-m;gl_FragColor=vec4(m.x*.5+.5+2.*floor(id),m.y,z,neu);}",
});
const post = new THREE.ShaderMaterial({
  uniforms: { farbe: { value: null }, info: { value: null }, px: { value: new THREE.Vector2() }, akzent: { value: AKZENT }, lw: { value: 1.6 }, skala: { value: 1 }, rand: { value: 16 } },
  vertexShader: "varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}",
  fragmentShader: `varying vec2 u;uniform sampler2D farbe,info;uniform vec2 px;uniform vec3 akzent;uniform float lw,skala,rand;
  float id(vec4 a){return floor(a.x/2.);} vec3 nor(vec4 a){float x=(a.x-2.*floor(a.x/2.))*2.-1.;return vec3(x,a.y,sqrt(max(0.,1.-x*x-a.y*a.y)));}
  void main(){vec4 c=texture2D(info,u);vec3 col=texture2D(farbe,u).rgb;float e=0.;
   for(int i=0;i<4;i++){vec2 d=(i==0?vec2(1,0):i==1?vec2(0,1):i==2?vec2(.7,.7):vec2(.7,-.7))*px*lw;
    vec4 a=texture2D(info,u+d),b=texture2D(info,u-d);
    if(id(a)!=id(c)||id(b)!=id(c))e=1.;
    else if(id(c)>0.){ if(dot(nor(a),nor(c))<.82||dot(nor(b),nor(c))<.82)e=max(e,.8); if(abs(a.z+b.z-2.*c.z)>.35+skala*1.5)e=max(e,.9);}
   }
   col=mix(col,vec3(.006,.008,.011),e);
   if(c.w<.5){float h=0.;for(int i=0;i<40;i++){float t=float(i)*.15708;for(int k=1;k<=6;k++)if(texture2D(info,u+vec2(cos(t),sin(t))*px*rand*float(k)/6.).w>.5)h=1.;}if(h>.5)col=akzent;}
   gl_FragColor=vec4(mix(col*12.92,1.055*pow(col,vec3(1./2.4))-.055,step(vec3(.0031),col)),1.);}`,
});
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), post), quadScene = new THREE.Scene().add(quad), quadCam = new THREE.Camera();

function waehle(muster) {
  const treffer = Object.keys(TEILE).filter((n) => n === muster || (muster.endsWith("*") && n.startsWith(muster.slice(0, -1))));
  if (!treffer.length) throw new Error("Unbekanntes Teil: " + muster);
  return treffer;
}

window.SZENEN = Object.keys(SZENEN);
window.zeichne = (key) => {
  const s = SZENEN[key], W = (s.groesse?.[0] ?? 1600), H = (s.groesse?.[1] ?? 1000), w = W * SS, h = H * SS;
  const scene = new THREE.Scene(), klone = [];
  const setze = (liste, neu) => {
    for (const eintrag of liste ?? []) {
      const e = typeof eintrag === "string" ? { teil: eintrag } : eintrag;
      for (const n of waehle(e.teil)) {
        const k = TEILE[n].clone(true);
        if (e.dreh) { // um den eigenen Mittelpunkt drehen (Grad)
          const m = new THREE.Box3().setFromObject(k).getCenter(new THREE.Vector3()), p = new THREE.Group();
          k.position.sub(m); p.add(k); p.rotation.set(...e.dreh.map((d) => d * Math.PI / 180)); p.position.copy(m);
          const a = new THREE.Group(); a.add(p); a.position.set(...(e.um ?? [0, 0, 0])); scene.add(a); klone.push({ k: a, neu, blass: e.blass, name: n });
        } else { k.position.add(new THREE.Vector3(...(e.um ?? [0, 0, 0]))); scene.add(k); klone.push({ k, neu, blass: e.blass, name: n }); }
      }
    }
  };
  setze(s.da, false); setze(s.neu, !s.ohneRand);
  for (const { k, blass } of klone) if (blass) k.traverse((o) => { if (o.isMesh) { o.material = o.material.clone(); o.material.color.lerp(new THREE.Color("#ffffff"), .72); } });
  // Blick
  const hoch = new THREE.Vector3(...(s.hoch ?? [0, 0, 1])), dir = new THREE.Vector3(...(s.blick ?? [-.35, -1, 1.25])).normalize();
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 4000);
  cam.up.copy(hoch); scene.updateMatrixWorld(true);
  const box = new THREE.Box3();
  if (s.rahmen) box.set(new THREE.Vector3(...s.rahmen[0]), new THREE.Vector3(...s.rahmen[1])); else for (const { k } of klone) box.expandByObject(k);
  const c = box.getCenter(new THREE.Vector3());
  cam.position.copy(c).addScaledVector(dir, 1500); cam.lookAt(c); cam.updateMatrixWorld(true);
  const inv = cam.matrixWorldInverse, b2 = new THREE.Box2();
  for (let i = 0; i < 8; i++) { const p = new THREE.Vector3(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z).applyMatrix4(inv); b2.expandByPoint(new THREE.Vector2(p.x, p.y)); }
  const rand = s.rand ?? 1.08, bw = (b2.max.x - b2.min.x) * rand, bh = (b2.max.y - b2.min.y) * rand, mx = (b2.max.x + b2.min.x) / 2, my = (b2.max.y + b2.min.y) / 2;
  const hh = Math.max(bh, bw * H / W) / 2, hw = hh * W / H;
  Object.assign(cam, { left: mx - hw, right: mx + hw, top: my + hh, bottom: my - hh }); cam.updateProjectionMatrix();
  // Licht hängt an der Kamera, damit jede Ansicht gleich hell ist.
  scene.add(new THREE.HemisphereLight(0xffffff, 0xb8bec6, 2.1));
  const sonne = new THREE.DirectionalLight(0xffffff, 1.5); sonne.position.copy(cam.position).add(new THREE.Vector3(-500, 300, 900)); sonne.target.position.copy(c); scene.add(sonne, sonne.target);
  scene.background = new THREE.Color("#ffffff");
  renderer.setSize(w, h, false);
  const tf = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType }), ti = new THREE.WebGLRenderTarget(w, h, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.setRenderTarget(tf); renderer.render(scene, cam);
  let id = 1; const alt = [], weg = [];
  for (const { k, neu } of klone) k.traverse((o) => {
    if (!o.isMesh) return;
    if (o.userData.text) { if (o.visible) { o.visible = false; weg.push(o); } return; }
    alt.push([o, o.material]); o.material = idMat(id++, neu ? 1 : 0);
  });
  scene.background = null; renderer.setClearColor(0x000000, 0); renderer.setRenderTarget(ti); renderer.clear(); renderer.render(scene, cam);
  alt.forEach(([o, m]) => { o.material.dispose(); o.material = m; }); weg.forEach((o) => { o.visible = true; });
  renderer.setRenderTarget(null);
  post.uniforms.farbe.value = tf.texture; post.uniforms.info.value = ti.texture; post.uniforms.px.value.set(1 / w, 1 / h); post.uniforms.skala.value = 2 * hw / w * 1.6;
  post.uniforms.rand.value = (6 + W / 400) * SS; // Breite der orangen Umrandung: 8 px bei kleinen, 10 px bei großen Bildern
  renderer.render(quadScene, quadCam);
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const x = cv.getContext("2d"); x.imageSmoothingQuality = "high"; x.drawImage(renderer.domElement, 0, 0, W, H);
  tf.dispose(); ti.dispose();
  // Ebene für Pfeile und Beschriftung
  const P = (p) => { const v = new THREE.Vector3(...p).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; };
  x.lineJoin = x.lineCap = "round";
  for (const [a, b] of s.strich ?? []) { const [ax, ay] = P(a), [bx, by] = P(b); x.setLineDash([14, 12]); x.lineWidth = 4; x.strokeStyle = "#5b6670"; x.beginPath(); x.moveTo(ax, ay); x.lineTo(bx, by); x.stroke(); x.setLineDash([]); }
  for (const [a, b, art] of s.pfeile ?? []) pfeil(x, P(a), P(b), art);
  for (const d of s.dreh ?? []) drehpfeil(x, P(d.um), d.r ?? 80, d.flach ?? .5, d.links);
  for (const l of s.text ?? []) schild(x, P(l.an), l);
  return cv.toDataURL("image/webp", .9);
};

function pfeil(x, [ax, ay], [bx, by]) {
  const L = Math.hypot(bx - ax, by - ay), k = Math.min(56, L * .55), b = 15;
  x.save(); x.translate(ax, ay); x.rotate(Math.atan2(by - ay, bx - ax)); x.beginPath();
  x.moveTo(0, -b); x.lineTo(L - k, -b); x.lineTo(L - k, -b * 2.3); x.lineTo(L, 0); x.lineTo(L - k, b * 2.3); x.lineTo(L - k, b); x.lineTo(0, b); x.closePath();
  x.fillStyle = "#ff7a00"; x.fill(); x.lineWidth = 4; x.strokeStyle = "#12171c"; x.stroke(); x.restore();
}
function drehpfeil(x, [cx, cy], r, flach, links) {
  x.save(); x.translate(cx, cy); x.scale(links ? -1 : 1, 1);
  const bogen = (b, f) => { x.beginPath(); x.ellipse(0, 0, r, r * flach, 0, Math.PI * .95, Math.PI * 2.15); x.lineWidth = b; x.strokeStyle = f; x.stroke(); };
  x.lineCap = "butt"; bogen(32, "#12171c"); bogen(24, "#ff7a00");
  const t = Math.PI * 2.15, px = r * Math.cos(t), py = r * flach * Math.sin(t);
  x.translate(px, py); x.rotate(Math.atan2(r * flach * Math.cos(t), -r * Math.sin(t))); x.beginPath(); x.moveTo(-4, -34); x.lineTo(46, 0); x.lineTo(-4, 34); x.closePath();
  x.fillStyle = "#ff7a00"; x.fill(); x.lineWidth = 4; x.strokeStyle = "#12171c"; x.stroke(); x.restore();
}
function schild(x, [ax, ay], l) {
  const f = l.gross ?? 34, tx = ax + (l.dx ?? 0), ty = ay + (l.dy ?? 0);
  x.font = `700 ${f}px "Helvetica Neue", Arial, sans-serif`; x.textAlign = "center"; x.textBaseline = "middle";
  const b = l.rund ? f * 1.7 : x.measureText(l.t).width + f * .9, h = f * 1.7;
  if (l.dx || l.dy) { x.lineWidth = 4; x.strokeStyle = "#12171c"; x.beginPath(); x.moveTo(ax, ay); x.lineTo(tx, ty); x.stroke(); x.beginPath(); x.arc(ax, ay, 7, 0, 7); x.fillStyle = "#12171c"; x.fill(); }
  x.beginPath(); x.roundRect(tx - b / 2, ty - h / 2, b, h, l.rund ? h / 2 : 10); x.fillStyle = l.bg ?? "#fff"; x.fill(); x.lineWidth = 4; x.strokeStyle = "#12171c"; x.stroke();
  x.fillStyle = l.fg ?? "#12171c"; x.fillText(l.t, tx, ty + 2);
}
window.fertig = true;
