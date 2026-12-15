"""Version 8: main enclosure built from the parts confirmed in the holder trials.

Frame as Version 7: X right, Y up (antenna), Z from the rear wall (z = 0,
on the bed when printing) to the service lid. Millimetres.

Changes against Version 7 (all features below passed their print tests):
- The top wall falls 5 degrees towards the front instead of the 35.5-degree
  bevel; the lid covers the whole front.
- Screwed quartz window with the LTR390 in its retaining ring (trial boss).
- Cable gland and both screened vents in the bottom wall (-Y).
- Every board holder sits on two TPU push rivets in floor sockets; the
  microphone holder on two upright sockets in the -X wall, port to the wall.
- Bus board glued into a pocket. Cables cross the partition in slots open
  towards the lid, sealed with hot glue.
- No overhang needs support: the lid land and the partition land have
  45-degree undersides.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("trials", HERE.parent / "holder-trials" / "build.py")
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
box, cone, cyl, fuse, ring, rr = T.box, T.cone, T.cyl, T.fuse, T.ring, T.rr

HALF = 84.0  # outer half width / height
DEPTH = 50.0  # rear outer face to lid land
WALL = T.WALL_T  # 2.4, same as every wall coupon
TILT = math.radians(T.TOP_TILT)  # top wall falls 5 degrees towards the front
TAN, COS, SIN = math.tan(TILT), math.cos(TILT), math.sin(TILT)
LAND = 6.0  # gasket land width from the outer edge
CH_DZ = (LAND - WALL) / (1 - TAN)  # 45-degree land underside on the top wall
Z_CH = DEPTH - 3 - CH_DZ  # land underside starts here (land itself z 47..50)
PART_Y = -12.0  # partition between the vented lower and the dry upper room
SOCKET_TOP = 6.4  # rivet socket face = holder underside (as Nietsockel)
SCREWS = [(x, y) for x in (-77, 77) for y in (-70, -30, 10, 40)]
MOUNTS = [(-66, 66), (66, 66), (-76, -76), (76, -76)]  # rear wall-plate inserts


def top_y(z, inset=0.0):
    """Outer top face (inset 0) or a parallel face inset mm inside it."""
    return HALF - inset / COS - z * TAN


def halfspace(point, normal, size=1000):
    """Solid on the side of the plane opposite to normal."""
    n = cq.Vector(*normal).normalized()
    pl = cq.Plane(origin=point, xDir=n.cross(cq.Vector(1, 0, 0) if abs(n.x) < 0.9 else cq.Vector(0, 1, 0)), normal=n)
    return cq.Workplane(pl).rect(size, size).extrude(-size / 2).val()


def under_top(inset=0.0):
    return halfspace((0, top_y(0, inset), 0), (0, COS, SIN))


def frame(shape, origin, ex, ey, ez):
    """Place a local part: local x, y, z axes become ex, ey, ez at origin."""
    pl = cq.Plane(origin=origin, xDir=ex, normal=ez)
    assert (pl.yDir - cq.Vector(*ey)).Length < 1e-9, "left-handed frame"
    return shape.moved(cq.Location(pl))


def top_frame(shape, x, z):
    """Trial frame of the top wall: z = 0 outer face, z into the case,
    +x up the wall in print (towards the front, downhill in use)."""
    return frame(shape, (x, top_y(z), z), (0, -SIN, COS), (-1, 0, 0), (0, -COS, -SIN))


def bottom_frame(shape, x, z):
    """Trial frame of the -Y wall: z into the case, +x up in print (+Z)."""
    return frame(shape, (x, -HALF, z), (0, 0, 1), (1, 0, 0), (0, 1, 0))


def side_frame(shape, y, z):
    """Trial frame of the -X wall: z into the case, +x up in print (+Z)."""
    return frame(shape, (-HALF, y, z), (0, 0, 1), (0, -1, 0), (1, 0, 0))


def floor(shape, x, y, rz=0):
    return shape.rotate((0, 0, 0), (0, 0, 1), rz).translate((x, y, 0))


# Layout: centre (x, y) and turn of each holder's local x axis. Ears and
# sockets lie on that axis at +-pegx. Lower room: vented sensors; upper
# room: dry electronics.
HOLDERS = {
    "SPS30": (-44.0, -49.0, 0),
    "BME688": (14.0, -30.5, 0),
    "SCD41": (58.5, -31.0, 0),
    "SHT41_SGP41": (40.0, -64.0, 0),
    "RAK": (-51.0, 24.0, 90),
    "INA226": (-4.0, 14.0, 0),
}
GLAND_X = 0.0
VENTS_X = (-58.0, 58.0)
QUARTZ = (50.0, 26.0)  # x, z on the top wall
ANTENNA = (-44.5, 26.0)
MIC = (60.0, 24.0)  # y, z on the -X wall; ears along z
BUS = (45.0, 6.0)
BUS_BOARD = (33.0, 24.0, 1.5)  # hand-sawn: +-1 mm
SLOTS_X = (-40.0, 35.0)
SLOT_W, SLOT_DEPTH = 8.0, 14.0


def holder_part(name):
    if name == "SPS30":
        return T.sps_base(), 30.0
    w, h, t, opts = T.BOARDS[name]
    return T.holder(w, h, t, **opts), w / 2 + 6.5


def cavity():
    """Inner space incl. the lid opening, with 45-degree land undersides."""
    inner = 2 * (HALF - WALL)
    low = rr(inner, inner, Z_CH - WALL, (0, 0, (Z_CH + WALL) / 2), 1.6).intersect(under_top(WALL))
    taper = cq.Solid.makeLoft([
        cq.Workplane(obj=rr(inner, inner, 0.2, (0, 0, Z_CH - 0.1), 1.6)).faces(">Z").wires().val(),
        cq.Workplane(obj=rr(2 * (HALF - LAND), 2 * (HALF - LAND), 0.2, (0, 0, DEPTH - 3 + 0.1), 1.6))
        .faces("<Z").wires().val()], True)
    # Exact plane through the land edges: inset WALL at Z_CH, LAND at z 47.
    p0 = cq.Vector(0, top_y(Z_CH, WALL), Z_CH)
    p1 = cq.Vector(0, top_y(DEPTH - 3, LAND), DEPTH - 3)
    d = p1 - p0
    mid = taper.intersect(halfspace(p0, (0, d.z, -d.y)))
    top = rr(2 * (HALF - LAND), 2 * (HALF - LAND), 10, (0, 0, DEPTH - 3 + 5), 1.6).intersect(under_top(LAND))
    return fuse(low, mid, top)


def outer():
    return rr(2 * HALF, 2 * HALF, DEPTH, (0, 0, DEPTH / 2), 4).intersect(under_top())


def partition():
    """Wall at PART_Y with a 6 mm land at the lid, 45-degree flanks below,
    and cable slots open towards the lid."""
    span = 2 * (HALF - WALL) + 0.2
    zl = DEPTH - 3 - (LAND - WALL) / 2
    prof = [(-WALL / 2, WALL - 0.1), (WALL / 2, WALL - 0.1), (WALL / 2, zl), (LAND / 2, DEPTH - 3),
            (LAND / 2, DEPTH), (-LAND / 2, DEPTH), (-LAND / 2, DEPTH - 3), (-WALL / 2, zl)]
    wall = (cq.Workplane("YZ", origin=(-span / 2, 0, 0)).polyline([(PART_Y + y, z) for y, z in prof])
            .close().extrude(span).val())
    for x in SLOTS_X:
        wall = wall.cut(box(SLOT_W, LAND + 2, SLOT_DEPTH + 1, (x, PART_Y, DEPTH - SLOT_DEPTH + (SLOT_DEPTH + 1) / 2)))
    return wall


def screw_boss(x, y):
    sign = 1 if x > 0 else -1
    bottom = cq.Workplane(obj=rr(2.4, 8.6, 0.2, (sign * 82.8, y, 35.0), 0.6)).faces(">Z").wires().val()
    top = cq.Workplane(obj=rr(11.3, 8.6, 0.2, (sign * 78.35, y, 43.9), 0.6)).faces(">Z").wires().val()
    brace = cq.Solid.makeLoft([bottom, top], True)
    return fuse(brace, cyl(4.3, 6, (x, y, 44)), box(4, 8.6, 6, (sign * 82, y, 47)), cyl(2.5, 1, (x, y, DEPTH)))


def bus_pocket():
    """Hand-sawn strip board 33 x 24 (+-1) x 1.5, glued in. Its solder rails
    (1.5 mm) hang free; it rests on four corner pads (outer rows are bare)."""
    bw, bh, bt = BUS_BOARD
    iw, ih = bw + 2, bh + 2
    pad_h = 2.0
    frame_top = WALL + pad_h + bt + 1.0
    part = rr(iw + 3.2, ih + 3.2, frame_top, (0, 0, frame_top / 2), 2).cut(
        rr(iw, ih, frame_top, (0, 0, frame_top / 2 + WALL), 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            part = fuse(part, box(3, 3, pad_h, (sx * (iw / 2 - 1.5), sy * (ih / 2 - 1.5), WALL + pad_h / 2)))
    return part.translate((*BUS, 0))


def build(refdir):
    refs = {f.stem: cq.importers.importStep(str(f)).val() for f in refdir.glob("*.step")}
    body = outer().cut(cavity())
    body = fuse(body, partition(), *(screw_boss(x, y) for x, y in SCREWS))
    for x, y in SCREWS:
        body = body.cut(cyl(1.8, 6.6, (x, y, 44.4))).cut(cone(1.8, 2.1, 0.3, DEPTH + 0.7).translate((x, y, 0)))
    parts, refs_out, tpu, checks = {}, {}, {}, {}

    # Board holders on floor sockets (exactly the Nietsockel blocks).
    for name, (x, y, rz) in HOLDERS.items():
        part, pegx = holder_part(name)
        for px in (-pegx, pegx):
            body = fuse(body, floor(rr(14, 14, SOCKET_TOP, (px, 0, SOCKET_TOP / 2), 2), x, y, rz))
        for px in (-pegx, pegx):
            body = body.cut(floor(T.rivet_socket(SOCKET_TOP).translate((px, 0, 0)), x, y, rz))
            tpu[f"Niet_{name}_{'ab'[px > 0]}"] = floor(T.push_rivet().translate((px, 0, SOCKET_TOP)), x, y, rz)
        parts[f"Halter_{name}"] = floor(part.translate((0, 0, SOCKET_TOP)), x, y, rz)
    # Board envelopes (Version 7 references) on their holders.
    seat = SOCKET_TOP + T.SEAT
    for name, ref, turn in (("BME688", "BME688", 0), ("SCD41", "SCD41", 0), ("SHT41_SGP41", "SHT41", 0)):
        x, y, rz = HOLDERS[name]
        w, h = T.BOARDS[name][:2]
        r = refs[ref]
        b = r.BoundingBox()
        if (b.xlen > b.ylen) != (w > h):
            r = r.rotate((0, 0, 0), (0, 0, 1), 90)
        refs_out[name] = floor(r.translate((0, 0, seat)), x, y, rz)
    x, y, rz = HOLDERS["INA226"]
    refs_out["INA226"] = floor(refs["INA226"].rotate((0, 0, 0), (0, 0, 1), 90).translate((0, 0, seat)), x, y, rz)
    x, y, rz = HOLDERS["RAK"]
    refs_out["RAK"] = refs["RAK_BASE"].translate((x, y, seat))
    x, y, rz = HOLDERS["SPS30"]
    refs_out["SPS30"] = refs["SPS30"].translate((x, y, SOCKET_TOP + 2.4))
    clip = T.sps_clip()
    clips = [clip.translate((0, yy, 0)) for yy in (-10, 10)]
    clips += [c.rotate((0, 0, 0), (0, 0, 1), 180) for c in clips]
    for i, c in enumerate(clips):
        parts[f"SPS30_Clip_{i}"] = c.translate((x, y, SOCKET_TOP))

    # Bus board pocket and its board.
    body = fuse(body, bus_pocket())
    bw, bh, bt = BUS_BOARD
    refs_out["Busplatine"] = fuse(box(bw, bh, bt, (*BUS, WALL + 2 + bt / 2)),
                                  *(box(bw - 4, 1.0, 1.5, (BUS[0], BUS[1] + yy, WALL + 2 - 0.75)) for yy in (-4.5, -1.5, 1.5, 4.5)))

    # Quartz window: the trial boss, as is, in the top wall.
    qx, qz = QUARTZ
    qw = T.quartz_wall()
    reach = T.BOSS_R + 0.01
    disc = qw.intersect(cyl(reach, 40, (0, 0, -1)))
    chin = qw.cut(cyl(reach, 40, (0, 0, -1))).cut(box(200, 200, T.WALL_T + 0.01, (0, 0, (T.WALL_T + 0.01) / 2 - 0.005)))
    body = body.cut(top_frame(cyl(reach, T.WALL_T + 0.2, (0, 0, -0.1)), qx, qz))
    body = fuse(body, top_frame(disc, qx, qz), top_frame(chin, qx, qz).intersect(outer()))
    stack_local = fuse(T.quartz_gasket().translate((0, 0, T.GLASS_FLOOR)),
                       cyl(T.GLASS_R, T.GLASS_T, (0, 0, T.GLASS_FLOOR + T.GASKET_T)),
                       T.quartz_gasket().translate((0, 0, T.GLASS_FLOOR + T.GASKET_T + T.GLASS_T)))
    qring = T.quartz_ring().rotate((0, 0, 0), (0, 0, 1), 180).translate((0, 0, T.RING_Z))
    parts["Quarzglas_Schraubring"] = top_frame(qring, qx, qz)
    tpu["Quarzglas_Stapel"] = top_frame(stack_local, qx, qz)
    refs_out["LTR390"] = top_frame(T.ltr_in_ring().rotate((0, 0, 0), (0, 0, 1), 180).translate((0, 0, T.RING_Z)), qx, qz)

    # Cable gland in the bottom wall: the trial boss within its own footprint.
    gw = T.gland_wall()
    keep = box(T.G_AXIS_Z + T.G_BOSS_R + 0.5, 2 * T.G_BOSS_R + 1, T.G_BOSS_TOP + 0.5,
               ((T.G_BOSS_R + 0.5 - T.G_AXIS_Z) / 2, 0, (T.G_BOSS_TOP + 0.5) / 2))
    body = body.cut(bottom_frame(keep, GLAND_X, T.G_AXIS_Z)).fuse(bottom_frame(gw.intersect(keep), GLAND_X, T.G_AXIS_Z))
    cap = T.gland_cap().rotate((0, 0, 0), (0, 0, 1), 180)  # thread phase in the boss
    parts["Kabel_Kappe"] = bottom_frame(cap, GLAND_X, T.G_AXIS_Z)
    tpu["Kabel_Huelse"] = bottom_frame(T.gland_sleeve(), GLAND_X, T.G_AXIS_Z)

    # Screened vents in the bottom wall (bezel coordinates, wall at 2.8..5.2).
    for x in VENTS_X:
        hole = fuse(cyl(9.2, 5, (0, 0, 2)), cone(9.2, 10.05, 0.85, 4.35), cyl(10.05, 1, (0, 0, 5.199)))
        body = body.cut(bottom_frame(hole.translate((0, 0, -2.8)), x, T.MESH_AXIS_Z))
        tpu[f"Siebring_{x:+.0f}"] = bottom_frame(T.mesh_bezel().translate((0, 0, -2.8)), x, T.MESH_AXIS_Z)

    # Microphone on the -X wall: two upright sockets, port hole to the wall.
    my, mz = MIC
    # The pad of Niet_Wandaufnahme: 18 x 18 face at 6.4, 45-degree chin
    # below it (towards the rear wall in print), upright teardrop socket.
    pad_h = SOCKET_TOP - WALL
    chin = (cq.Workplane("XZ").polyline([(-9, WALL), (-9, SOCKET_TOP), (-9 - pad_h, WALL)]).close()
            .extrude(18).translate((0, 9, 0)).val())
    pad = fuse(box(18, 18, pad_h + 0.1, (0, 0, WALL - 0.1 + (pad_h + 0.1) / 2)), chin)
    for dz in (-13.5, 13.5):
        body = fuse(body, side_frame(pad, my, mz + dz).intersect(outer()))
        body = body.cut(side_frame(T.rivet_socket_upright(SOCKET_TOP), my, mz + dz))
    body = body.cut(side_frame(cyl(1.5, WALL + 2, (0, 0, -1)), my, mz))
    body = body.cut(side_frame(cyl(10.1, 0.2, (0, 0, -0.01)), my, mz))  # membrane recess outside
    mic = T.microphone()
    parts["Mikrofon_Halter"] = side_frame(mic.translate((0, 0, SOCKET_TOP)), my, mz)
    for dz in (-13.5, 13.5):
        tpu[f"Niet_Mikrofon_{dz:+.0f}"] = side_frame(T.push_rivet().translate((0, 0, SOCKET_TOP)), my, mz + dz)
    refs_out["Mikrofon"] = side_frame(cyl(T.MIC_D / 2, T.MIC_T, (0, 0, SOCKET_TOP + T.SEAT)), my, mz)

    # N bulkhead through the top wall, axis normal to it, flats left and right.
    ax, az = ANTENNA
    n_cut = cyl(8.1, WALL + 2, (0, 0, -1)).intersect(box(20, 13.7, 20))
    body = body.cut(top_frame(n_cut, ax, az))
    bulk = refs["ANTENNA_BULKHEAD"].cut(cyl(1.501, 20.1, (0, -6.5, 0), (0, -1, 0)))
    # Reference: bulkhead axis +Y, flange face at local y = 5.4 below the outside.
    place = lambda s: frame(s.translate((0, -5.4, 0)), (ax, top_y(az), az), (1, 0, 0), (0, COS, SIN), (0, -SIN, COS))
    refs_out["N_Durchfuehrung"] = place(bulk)

    # Rear inserts for the wall plate: local pads, blind Ø 3.6 bores.
    # 5 mm inserts; the bore ends in a 45-degree point, not a flat ceiling.
    for x, y in MOUNTS:
        body = fuse(body, cyl(5, 8.4, (x, y, 0))).cut(cyl(1.8, 5.6, (x, y, -0.01)))
        body = body.cut(cone(1.8, 0.01, 1.79, 5.59).translate((x, y, 0)))
        body = body.cut(cone(2.1, 1.8, 0.3).translate((x, y, 0)))

    # Lid and gasket over the whole front.
    lid = rr(2 * HALF, 2 * HALF, 3, (0, 0, DEPTH + 2.5), 4).intersect(under_top())
    for x, y in SCREWS:
        lid = lid.cut(cyl(1.7, 5, (x, y, DEPTH))).cut(cyl(3.7, 0.6, (x, y, DEPTH + 3.4)))
    parts["Deckel"] = lid
    gasket = gasket_shape(1.0)
    tpu["Deckeldichtung"] = gasket

    parts["Gehaeuse"] = body
    return parts, tpu, refs_out


def gasket_shape(height):
    """Flat TPU gasket in place (z from DEPTH): outer edge, partition strip."""
    z = DEPTH + height / 2
    g = rr(2 * HALF, 2 * HALF, height, (0, 0, z), 4).intersect(under_top())
    yt = top_y(DEPTH, LAND)
    lo_a, lo_b = -HALF + LAND, PART_Y - LAND / 2
    up_a, up_b = PART_Y + LAND / 2, yt
    w = 2 * (HALF - LAND)
    g = g.cut(rr(w, lo_b - lo_a, height + 2, (0, (lo_a + lo_b) / 2, z), 1.5))
    g = g.cut(rr(w, up_b - up_a + 10, height + 2, (0, (up_a + up_b + 10) / 2, z), 1.5).intersect(
        under_top(LAND)))
    for x, y in SCREWS:
        g = g.cut(cyl(2.6, height + 2, (x, y, DEPTH - 1)))
    return g


def mount_plate():
    plate = rr(162, 162, 3, (0, 0, 1.5), 3)
    for x, y in MOUNTS:
        plate = plate.cut(cyl(1.7, 5, (x, y, -1)))
    for x in (-50, 50):
        for y in (-50, 50):
            plate = plate.cut(cyl(2.7, 5, (x, y, -1)))
    for x in (-32, 32):
        for y in (-30, 30):
            plate = plate.cut(box(4, 14, 5, (x, y, 1.5)))
    return plate


def overlap(a, b):
    return T.overlap(a, b)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("r7", type=Path, help="released Version 7 package (references)")
    ap.add_argument("out", type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    parts, tpu, refs = build(a.r7 / "references")
    body = parts["Gehaeuse"]
    (a.out / "step").mkdir(exist_ok=True)
    report = {"parts": {}, "collisions_mm3": {}, "rivet_preload_mm3": {}}
    for group in (parts, tpu, refs):
        for n, s in group.items():
            cq.exporters.export(s, str(a.out / "step" / f"{n}.step"))
    # Everything placed must clear the case and each other (rivets aside).
    placed = {**{n: s for n, s in parts.items() if n != "Gehaeuse"}, **refs,
              **{n: s for n, s in tpu.items() if not n.startswith("Niet_")}}
    for n, s in placed.items():
        v = overlap(s, body)
        report["collisions_mm3"][f"{n}|Gehaeuse"] = round(v, 4)
    names = list(placed)
    for i, n in enumerate(names):
        for m in names[i + 1:]:
            bn, bm = placed[n].BoundingBox(), placed[m].BoundingBox()
            if (bn.xmax < bm.xmin or bm.xmax < bn.xmin or bn.ymax < bm.ymin or bm.ymax < bn.ymin
                    or bn.zmax < bm.zmin or bm.zmax < bn.zmin):
                continue
            v = overlap(placed[n], placed[m])
            if v > 0:
                report["collisions_mm3"][f"{n}|{m}"] = round(v, 4)
    for n, s in tpu.items():
        if n.startswith("Niet_"):
            report["rivet_preload_mm3"][n] = round(overlap(s, body) + sum(
                overlap(s, p) for k, p in parts.items() if k.startswith(("Halter_", "Mikrofon"))), 3)
    lay = {"Gehaeuse": None, "Deckel": None}
    for n in lay:
        path = a.out / f"{n}.stl"
        report["parts"][n] = T.export(parts[n], path)
    report["parts"]["Deckeldichtung"] = T.export(gasket_shape(1.2), a.out / "TPU_Deckeldichtung.stl")
    report["parts"]["Wandplatte"] = T.export(mount_plate(), a.out / "Wandplatte.stl")
    (a.out / "checks.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
