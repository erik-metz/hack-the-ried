"""Rotatable 3D view of Version 8 as one HTML file (three.js, WebGL).

Reads the STEP files written by build.py (<out>/step) and writes
<out>/KAMUE-Version8-3D.html. Meshes are simplified and stored as 0.01 mm
integers; the page needs internet access only to load three.js.
"""

import argparse
import base64
import json
from pathlib import Path

import cadquery as cq
import fast_simplification
import numpy as np

GROUPS = [
    ("case", "Gehäuse", "#b9c2c9"),
    ("lid", "Deckel", "#8fa3b3"),
    ("seal", "Dichtungen (TPU)", "#2f7de1"),
    ("rivet", "Niete (TPU)", "#1fa3c7"),
    ("holder", "Halter (PETG)", "#f28c28"),
    ("board", "Platinen und Kaufteile", "#2e9e5b"),
]


def group(name):
    if name == "Gehaeuse":
        return "case"
    if name == "Deckel":
        return "lid"
    if name.startswith("Niet_"):
        return "rivet"
    if name.startswith(("Deckeldichtung", "Trennwand_Dichtung", "Siebring", "Kabel_Huelse", "Quarzglas_Stapel")):
        return "seal"
    if name.startswith(("Halter_", "Mikrofon_Halter", "SPS30_Clip", "Quarzglas_Schraubring", "Kabel_Kappe")):
        return "holder"
    return "board"


LABEL = {
    "Gehaeuse": "Gehäuse", "Deckel": "Deckel", "Deckeldichtung": "Deckeldichtung (Schnur 2,4 × 1,8)",
    "Trennwand_Dichtung": "Trennwand-Dichtstreifen", "Quarzglas_Schraubring": "Quarz-Schraubring mit LTR",
    "Quarzglas_Stapel": "Quarzglas mit Dichtungen", "Kabel_Kappe": "Kabelverschraubung Kappe",
    "Kabel_Huelse": "Kabelverschraubung Hülse", "N_Durchfuehrung": "N-Buchse", "Busplatine": "Busplatine",
}


def mesh(path, target):
    s = cq.importers.importStep(str(path)).val()
    v, f = s.tessellate(0.05, 0.2)
    v = np.array([(p.x, p.y, p.z) for p in v], dtype=np.float32)
    f = np.array(f, dtype=np.int64)
    if len(f) > target:
        v, f = fast_simplification.simplify(v, f, target_reduction=1 - target / len(f))
    return v, f


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path, help="build.py output folder")
    a = ap.parse_args()
    shapes = []
    for p in sorted((a.out / "step").glob("*.step")):
        n = p.stem
        g = group(n)
        v, f = mesh(p, 90000 if g == "case" else 30000 if n == "Halter_RAK" else 6000)  # engraved text
        q = np.round(v * 100).astype(np.int32)
        assert np.abs(q).max() < 2 ** 31
        shapes.append({
            "name": LABEL.get(n, n.replace("_", " ")), "group": g,
            "v": base64.b64encode(q.astype("<i4").tobytes()).decode(),
            "f": base64.b64encode(f.astype("<u4").tobytes()).decode(),
        })
    html = TEMPLATE.replace("__DATA__", json.dumps(shapes)).replace("__GROUPS__", json.dumps(GROUPS))
    (a.out / "KAMUE-Version8-3D.html").write_text(html)
    print("faces:", sum(len(base64.b64decode(s["f"])) // 12 for s in shapes))


TEMPLATE = """<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>KAMUE Version 8</title>
<style>
:root{--bg:#f4f5f7;--panel:#fff;--fg:#1d232a;--muted:#5d6873;--line:#d8dde2}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#15191d;--panel:#1f252b;--fg:#e6e9ec;--muted:#9aa5af;--line:#333c45}}
:root[data-theme="dark"]{--bg:#15191d;--panel:#1f252b;--fg:#e6e9ec;--muted:#9aa5af;--line:#333c45}
html,body{margin:0;height:100%;background:var(--bg);color:var(--fg);font:14px/1.4 system-ui,-apple-system,Segoe UI,sans-serif}
#app{display:flex;height:100%}
#side{width:270px;flex:none;padding:16px;background:var(--panel);border-right:1px solid var(--line);overflow:auto;box-sizing:border-box}
#side h1{font-size:17px;margin:0 0 4px}#side p{color:var(--muted);margin:0 0 14px;font-size:12.5px}
#side h2{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:16px 0 6px}
label{display:flex;align-items:center;gap:8px;margin:5px 0;cursor:pointer}
.sw{width:12px;height:12px;border-radius:3px;flex:none}
input[type=range]{width:100%}
button{font:inherit;padding:5px 9px;border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:6px;cursor:pointer;margin:2px 4px 2px 0}
#view{flex:1;position:relative;min-width:0}canvas{display:block;width:100%;height:100%}
#tip{position:absolute;left:12px;bottom:10px;color:var(--muted);font-size:12px;pointer-events:none}
#hover{position:absolute;right:12px;top:10px;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:4px 8px;font-size:12.5px;display:none}
@media (max-width:700px){#app{flex-direction:column}#side{width:auto;height:auto;max-height:42%;border-right:0;border-bottom:1px solid var(--line)}}
</style></head><body><div id="app"><div id="side">
<h1>KAMUE Version 8</h1><p>Sensorgehäuse mit Deckel wie beim LoRa-Pi-Gateway: Dichtschnur in der Nut, Schrauben außerhalb.</p>
<h2>Anzeigen</h2><div id="groups"></div>
<h2>Deckel abheben</h2><input id="explode" type="range" min="0" max="60" value="0">
<h2>Schnitt</h2>
<label><input type="radio" name="cut" value="none" checked>kein Schnitt</label>
<label><input type="radio" name="cut" value="x">senkrecht (links/rechts)</label>
<label><input type="radio" name="cut" value="y">waagerecht (oben/unten)</label>
<label><input type="radio" name="cut" value="z">parallel zum Deckel</label>
<input id="cutpos" type="range" min="-100" max="100" value="0" step="0.5">
<h2>Ansicht</h2>
<button data-v="front">Vorn</button><button data-v="iso">Schräg</button><button data-v="top">Oben</button><button data-v="bottom">Unten</button><button data-v="left">Links</button>
</div><div id="view"><canvas id="c"></canvas><div id="hover"></div><div id="tip">Ziehen: drehen · Rechtsklick/Shift: verschieben · Mausrad: zoomen · Teil antippen: Name</div></div></div>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const DATA=__DATA__, GROUPS=__GROUPS__;
const canvas=document.getElementById('c'), view=document.getElementById('view');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.localClippingEnabled=true;
renderer.setClearColor(new THREE.Color(getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()||'#f4f5f7'));
const scene=new THREE.Scene();
const camera=new THREE.PerspectiveCamera(35,1,1,5000);
const controls=new OrbitControls(camera,canvas);controls.enableDamping=true;
scene.add(new THREE.HemisphereLight(0xffffff,0x667080,1.6));
const sun=new THREE.DirectionalLight(0xffffff,1.6);sun.position.set(200,300,400);scene.add(sun);
const sun2=new THREE.DirectionalLight(0xffffff,.6);sun2.position.set(-300,-100,-200);scene.add(sun2);
// Case frame: X right, Y up (antenna), Z towards the lid. The scene uses Y up too.
const root=new THREE.Group();scene.add(root);
const clip=new THREE.Plane(new THREE.Vector3(0,0,-1),1e4);
const meshes=[], byGroup={};
function b64(s,T){const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new T(u.buffer)}
for(const s of DATA){
  const q=b64(s.v,Int32Array),pos=new Float32Array(q.length);for(let i=0;i<q.length;i++)pos[i]=q[i]/100;
  let g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setIndex(new THREE.BufferAttribute(b64(s.f,Uint32Array),1));
  g=g.toNonIndexed();g.computeVertexNormals();
  const col=GROUPS.find(x=>x[0]===s.group)[2];
  const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:col,roughness:.65,metalness:.05,side:THREE.DoubleSide,clippingPlanes:[clip],
    transparent:false}));
  m.userData={name:s.name,group:s.group};root.add(m);meshes.push(m);(byGroup[s.group]=byGroup[s.group]||[]).push(m);
}
const box=new THREE.Box3().setFromObject(root),ctr=box.getCenter(new THREE.Vector3());
controls.target.copy(ctr);
const R=box.getSize(new THREE.Vector3()).length();
const VIEWS={front:[0,0,1],iso:[.8,.55,1],top:[0,1,.02],bottom:[0,-1,.02],left:[-1,0,.02]};
function setView(k){const d=new THREE.Vector3(...VIEWS[k]).normalize();camera.position.copy(ctr).addScaledVector(d,R*1.25);camera.up.set(0,1,0);controls.update()}
setView('iso');
const gdiv=document.getElementById('groups');
for(const [k,label,col] of GROUPS){if(!byGroup[k])continue;const l=document.createElement('label');
  l.innerHTML=`<input type="checkbox" ${k==='lid'?'':'checked'}><span class="sw" style="background:${col}"></span>${label}`;
  const cb=l.querySelector('input');cb.onchange=()=>byGroup[k].forEach(m=>m.visible=cb.checked);gdiv.append(l);
  if(k==='lid')byGroup[k].forEach(m=>m.visible=false);}
const ex=document.getElementById('explode');ex.oninput=()=>{for(const g of ['lid'])(byGroup[g]||[]).forEach(m=>m.position.z=+ex.value)};
const cutpos=document.getElementById('cutpos');
function setCut(){const mode=document.querySelector('input[name=cut]:checked').value,v=+cutpos.value;
  if(mode==='none'){clip.constant=1e4;return}
  const n={x:[-1,0,0],y:[0,-1,0],z:[0,0,-1]}[mode];clip.normal.set(...n);
  const lo={x:box.min.x,y:box.min.y,z:box.min.z}[mode],hi={x:box.max.x,y:box.max.y,z:box.max.z}[mode];
  clip.constant=lo+(hi-lo)*(v+100)/200;}
document.querySelectorAll('input[name=cut]').forEach(r=>r.onchange=setCut);cutpos.oninput=setCut;
document.querySelectorAll('button[data-v]').forEach(b=>b.onclick=()=>setView(b.dataset.v));
const ray=new THREE.Raycaster(),hover=document.getElementById('hover');
canvas.addEventListener('pointerup',e=>{const r=canvas.getBoundingClientRect();
  ray.setFromCamera(new THREE.Vector2((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1),camera);
  const hit=ray.intersectObjects(meshes.filter(m=>m.visible)).find(h=>clip.distanceToPoint(h.point)>=0);
  if(hit){hover.textContent=hit.object.userData.name;hover.style.display='block'}else hover.style.display='none';});
function resize(){const w=view.clientWidth,h=view.clientHeight;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()}
addEventListener('resize',resize);resize();
renderer.setAnimationLoop(()=>{controls.update();renderer.render(scene,camera)});
</script></body></html>
"""

if __name__ == "__main__":
    main()
