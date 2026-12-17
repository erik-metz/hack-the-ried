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
- Mounting tabs: screw holes for a wall, slots for cable ties.
- Bus board glued into a pocket. Cables cross the partition in slots open
  towards the lid, sealed with hot glue.
- Lid sealed as on the LoRa-Pi gateway: TPU cord in a groove, screws
  outside it in heat-set inserts, lid lands hard on the rim.
- No overhang needs support: the rim and the partition land have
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
# Lid seal as on the LoRa-Pi gateway (3d-parts/gateway/v1): TPU cord
# 2.4 x 1.8 in a 2.8 x 1.4 groove, 0.4 mm squeeze, the lid lands hard on
# the rim; M3 screws in heat-set inserts OUTSIDE the cord, so they need no
# seals; a lip on the lid centres it. The gateway's rim is an outer flange.
# Here the rim lies inside the walls: an outer flange along the top would
# dam the water running off the 5-degree roof (and shade the UV window).
# Insets are measured from the outer face.
SCREW_IN = 4.5  # screw axis
SEAL_IN = 9.3  # cord centre line
GROOVE_W, GROOVE_D = 2.8, 1.4
CORD_W, CORD_H = 2.4, 1.8
RIM_IN = 12.3  # inner edge of the rim
RIM_Z = DEPTH - 3.0  # rim straight from here to the lid face
CH_Z0 = RIM_Z - 11.5  # 45-degree rim underside starts at the wall here
LIP_IN, LIP_T, LIP_H = RIM_IN + 0.5, 1.6, 2.0  # centring lip on the lid
INSERT_R, INSERT_DEPTH = 1.9, 7.5  # M3 x 5 heat-set insert (gateway: Ø 3.8)
LID_T = 4.0
PART_Y = -12.0  # partition between the vented lower and the dry upper room
PART_LAND = 6.0  # partition land at the lid face, with the cord's cross bar
# Three screws hold the lid down on the partition too. The cord loops round
# each in an eye, so the screw hole lies in a sealed island, outside both
# rooms - the same rule as at the rim: screws never inside the seal.
PART_SCREWS_X = (-36.0, 0.0, 36.0)  # about 36 mm apart, as from the rims
EYE_R = INSERT_R + 1.5 + GROOVE_W / 2  # cord centre line round the screw
EYE_BOSS_R = EYE_R + GROOVE_W / 2 + 1.6
PART_TOP = DEPTH
SOCKET_TOP = 6.4  # rivet socket face = holder underside (as Nietsockel)
# Mounting tabs in the rear plane (printed on the bed): one on top in the
# middle, two below beside the gland knob, clear of the vents. Each has a
# Ø 5.5 screw hole (wall: top hole + one below) and a cable-tie slot
# (around a pipe, downpipe or railing behind the case). The top tab sits at
# the rear edge of the roof, so roof water still runs off at the front.
TAB_OUT, TAB_T, TAB_HOLE = 16.0, 5.0, 2.75
TIE_SLOT = (2.5, 5.5)  # x, y: ties up to 4.8 mm wide
TABS = [  # (x0, x1, side, hole x, slot xs, rib xs)
    (-25.0, 25.0, 1, [0.0], [-16.0, 16.0], [(-25.0, -23.0), (23.0, 25.0)]),
    (18.0, 40.0, -1, [32.0], [21.5], [(38.0, 40.0)]),
    (-40.0, -18.0, -1, [-32.0], [-21.5], [(-40.0, -38.0)]),
]


def top_y(z, inset=0.0):
    """Outer top face (inset 0) or a parallel face inset mm inside it."""
    return HALF - inset / COS - z * TAN


def screws():
    xs, yb = HALF - SCREW_IN, -(HALF - SCREW_IN)
    yt = top_y(DEPTH, SCREW_IN)
    pts = [(sx * xs, y) for sx in (-1, 1) for y in (yb, -38.0, 4.0, 44.0, yt)]
    pts += [(x, y) for x in (-27.0, 27.0) for y in (yb, yt)]
    return pts + [(x, PART_Y) for x in PART_SCREWS_X]


def outline(inset, z0, h, r):
    """Rounded rectangle prism at the lid face, inset from the outer faces
    (top edge from the sloped top face at z = DEPTH)."""
    xh, yb, yt = HALF - inset, -(HALF - inset), top_y(DEPTH, inset)
    return rr(2 * xh, yt - yb, h, (0, (yt + yb) / 2, z0 + h / 2), r)


def outline_wire(xh, yb, yt, r, z):
    return cq.Workplane(obj=rr(2 * xh, yt - yb, 0.2, (0, (yt + yb) / 2, z - 0.1), r)).faces(">Z").wires().val()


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
    "SGP41": (40.0, -64.0, 0),  # gas sensor: vented room
    "RAK": (-48.0, 24.0, 90),
    "INA226": (0.0, 14.0, 0),
    "SHT41": (0.0, 45.0, 0),  # humidity/temperature: dry room as Version 7, away from RAK
}
# SHT41 and SGP41 are two boards of the same size: one holder, printed twice.
BOARD_OF = {"SHT41": "SHT41_SGP41", "SGP41": "SHT41_SGP41"}
GLAND_X = 0.0
VENTS_X = (-58.0, 58.0)
QUARTZ = (50.0, 22.5)  # x, z on the top wall; knob clears rear wall and rim underside
ANTENNA = (-44.5, 19.0)
MIC = (55.0, 20.0)  # y, z on the -X wall; ears along y, below the rim underside
BUS = (45.0, 6.0)
BUS_BOARD = (33.0, 24.0, 1.5)  # hand-sawn: +-1 mm
# Cables cross the partition in closed round holes below the land (filled
# with hot glue), so the cord runs on unbroken across the partition.
CABLE_HOLES_X = (-55.0, 55.0)  # between the outer screws and the rims
CABLE_HOLE_R, CABLE_HOLE_Z = 6.0, 36.0  # Ø 12: a Dupont plug fits through


def holder_part(name):
    if name == "SPS30":
        return T.sps_base(), 30.0
    w, h, t, opts = T.BOARDS[BOARD_OF.get(name, name)]
    return T.holder(w, h, t, **opts), w / 2 + 6.5


def cavity():
    """Inner space incl. the lid opening. Below the rim a 45-degree
    underside leads from the walls to the rim's inner edge."""
    inner = 2 * (HALF - WALL)
    low = rr(inner, inner, CH_Z0 - WALL + 0.01, (0, 0, (CH_Z0 + WALL + 0.01) / 2), 1.6).intersect(under_top(WALL))
    mid = cq.Solid.makeLoft([
        outline_wire(HALF - WALL, -(HALF - WALL), top_y(CH_Z0, WALL), 1.6, CH_Z0),
        outline_wire(HALF - RIM_IN, -(HALF - RIM_IN), top_y(DEPTH, RIM_IN), 1.6, RIM_Z)], True)
    return fuse(low, mid, outline(RIM_IN, RIM_Z - 0.01, 20, 1.6))


def outer():
    return rr(2 * HALF, 2 * HALF, DEPTH, (0, 0, DEPTH / 2), 4).intersect(under_top())


def partition():
    """Wall at PART_Y with a 6 mm land at the lid face (cord groove),
    45-degree flanks below, and closed round cable holes."""
    span = 2 * (HALF - WALL) + 0.2
    zl = PART_TOP - 1 - (PART_LAND - WALL) / 2
    prof = [(-WALL / 2, WALL - 0.1), (WALL / 2, WALL - 0.1), (WALL / 2, zl), (PART_LAND / 2, PART_TOP - 1),
            (PART_LAND / 2, PART_TOP), (-PART_LAND / 2, PART_TOP), (-PART_LAND / 2, PART_TOP - 1), (-WALL / 2, zl)]
    wall = (cq.Workplane("YZ", origin=(-span / 2, 0, 0)).polyline([(PART_Y + y, z) for y, z in prof])
            .close().extrude(span).val())
    for x in PART_SCREWS_X:  # round boss for the eye, 45-degree cone below
        fall = EYE_BOSS_R - WALL / 2
        wall = fuse(wall, cyl(EYE_BOSS_R, 3, (x, PART_Y, PART_TOP - 3)),
                    cone(WALL / 2, EYE_BOSS_R, fall, PART_TOP - 3 - fall).translate((x, PART_Y, 0)))
    for x in CABLE_HOLES_X:
        wall = wall.cut(cyl(CABLE_HOLE_R, PART_LAND + 2, (x, PART_Y - PART_LAND / 2 - 1, CABLE_HOLE_Z), (0, 1, 0)))
    return wall


def cross_bar(width, z0, h):
    """Cord or groove along the partition, looping round each screw."""
    bar = box(2 * (HALF - SEAL_IN), width, h, (0, PART_Y, z0 + h / 2))
    for x in PART_SCREWS_X:
        bar = bar.cut(cyl(EYE_R - width / 2, h + 2, (x, PART_Y, z0 - 1)))
        bar = fuse(bar, ring(EYE_R + width / 2, EYE_R - width / 2, h, z0).translate((x, PART_Y, 0)))
    return bar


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
    body = fuse(body, partition())
    # Cord groove and screw inserts in the rim (inserts outside the cord).
    rc = 3.0  # cord centre line corner radius
    hw = GROOVE_W / 2
    groove = outline(SEAL_IN - hw, DEPTH - GROOVE_D, GROOVE_D + 1, rc + hw).cut(
        outline(SEAL_IN + hw, DEPTH - GROOVE_D - 1, GROOVE_D + 3, rc - hw))
    body = body.cut(groove)
    body = body.cut(cross_bar(GROOVE_W, DEPTH - GROOVE_D, GROOVE_D + 1))  # joins the ring
    for x, y in screws():
        z0 = DEPTH - INSERT_DEPTH
        body = body.cut(cyl(INSERT_R, INSERT_DEPTH + 1, (x, y, z0)))
        body = body.cut(cone(INSERT_R, 0.01, INSERT_R - 0.01, z0 - INSERT_R + 0.01).translate((x, y, 0)))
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
    for name, ref, turn in (("BME688", "BME688", 0), ("SCD41", "SCD41", 0), ("SGP41", "SGP41", 0), ("SHT41", "SHT41", 0)):
        x, y, rz = HOLDERS[name]
        w, h = T.BOARDS[BOARD_OF.get(name, name)][:2]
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
    for dy in (-13.5, 13.5):
        body = fuse(body, side_frame(pad, my + dy, mz).intersect(outer()))
        body = body.cut(side_frame(T.rivet_socket_upright(SOCKET_TOP), my + dy, mz))
    body = body.cut(side_frame(cyl(1.5, WALL + 2, (0, 0, -1)), my, mz))
    body = body.cut(side_frame(cyl(10.1, 0.2, (0, 0, -0.01)), my, mz))  # membrane recess outside
    mic = T.microphone()
    parts["Mikrofon_Halter"] = side_frame(mic.rotate((0, 0, 0), (0, 0, 1), 90).translate((0, 0, SOCKET_TOP)), my, mz)
    for dy in (-13.5, 13.5):
        tpu[f"Niet_Mikrofon_{dy:+.0f}"] = side_frame(T.push_rivet().translate((0, 0, SOCKET_TOP)), my + dy, mz)
    # Version 7 envelope: acoustic face on the board seat, parts behind it.
    refs_out["Mikrofon"] = side_frame(refs["IN43434"].rotate((0, 0, 0), (1, 0, 0), 180)
                                      .translate((0, 0, SOCKET_TOP + T.SEAT)), my, mz)

    # N bulkhead through the top wall, axis normal to it, flats left and right.
    ax, az = ANTENNA
    n_cut = cyl(8.1, WALL + 2, (0, 0, -1)).intersect(box(20, 13.7, 20))
    body = body.cut(top_frame(n_cut, ax, az))
    bulk = refs["ANTENNA_BULKHEAD"].cut(cyl(1.501, 20.1, (0, -6.5, 0), (0, -1, 0)))
    # Reference: bulkhead axis +Y, flange face at local y = 5.4 below the outside.
    place = lambda s: frame(s.translate((0, -5.4, 0)), (ax, top_y(az), az), (1, 0, 0), (0, COS, SIN), (0, -SIN, COS))
    refs_out["N_Durchfuehrung"] = place(bulk)

    body = fuse(body, *mount_tabs())
    for x0, x1, side, holes, slots, ribs in TABS:
        yc = side * (HALF + TAB_OUT / 2 + 1)
        for x in holes:
            body = body.cut(cyl(TAB_HOLE, TAB_T + 2, (x, yc, -1)))
        for x in slots:
            body = body.cut(box(*TIE_SLOT, TAB_T + 2, (x, yc, TAB_T / 2)))

    # Lid: flat plate on the rim, centring lip inside the rim, plain screw holes.
    lid = rr(2 * HALF, 2 * HALF, LID_T, (0, 0, DEPTH + LID_T / 2), 4).intersect(under_top())
    lip = outline(LIP_IN, DEPTH - LIP_H, LIP_H + 0.01, 1.6).cut(outline(LIP_IN + LIP_T, DEPTH - LIP_H - 1, LIP_H + 2, 1.0))
    lip = lip.cut(box(2 * HALF, PART_LAND + 3, 10, (0, PART_Y, DEPTH)))  # gap at the partition
    lid = fuse(lid, lip)
    for x, y in screws():
        lid = lid.cut(cyl(1.7, LID_T + 2, (x, y, DEPTH - 1)))
    parts["Deckel"] = lid.cut(lettering(cq.Plane(origin=(0, LABEL_LID_Y, DEPTH + LID_T + 0.2),
                                                 xDir=(1, 0, 0), normal=(0, 0, 1)), LABEL_LID_SIZE))
    tpu["Deckeldichtung"] = cord().translate((0, 0, DEPTH - GROOVE_D))

    # Name on both side walls, reading upwards (bottom to top in use).
    for side in (-1, 1):
        pl = cq.Plane(origin=(side * (HALF + 0.2), LABEL_SIDE_Y, DEPTH / 2), xDir=(0, 1, 0), normal=(side, 0, 0))
        body = body.cut(lettering(pl, LABEL_SIDE_SIZE))
    parts["Gehaeuse"] = body
    return parts, tpu, refs_out


LABEL = "HackTheRied"
LABEL_DEPTH = 0.8  # engraved: marker ink sits protected in the letters
LABEL_LID_SIZE, LABEL_LID_Y = 20.0, 25.0  # clear of the partition screws
LABEL_SIDE_SIZE, LABEL_SIDE_Y = 16.0, -12.0  # left wall: clear of the mic membrane
FONT = Path("/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf")


def lettering(plane, size):
    """Text solid from 0.2 mm outside the face to LABEL_DEPTH into it."""
    wp = cq.Workplane(plane)
    kw = {"fontPath": str(FONT)} if FONT.exists() else {"font": "Arial", "kind": "bold"}
    return wp.text(LABEL, size, -(LABEL_DEPTH + 0.2), combine=False, halign="center", valign="center", **kw).val()


def cord():
    """TPU cord, 2.4 x 1.8, one piece: ring on the groove centre line plus
    the cross bar over the partition (z from 0)."""
    hw, rc = CORD_W / 2, 3.0
    ring_ = outline(SEAL_IN - hw, 0, CORD_H, rc + hw).cut(outline(SEAL_IN + hw, -1, CORD_H + 2, rc - hw))
    return fuse(ring_, cross_bar(CORD_W, 0, CORD_H))


def mount_tabs():
    """Flat tabs beyond the top and bottom walls with 45-degree ribs."""
    out = []
    for x0, x1, side, holes, slots, ribs in TABS:
        y0, y1 = side * (HALF - 2), side * (HALF + TAB_OUT)
        tab = rr(x1 - x0, abs(y1 - y0), TAB_T, ((x0 + x1) / 2, (y0 + y1) / 2, TAB_T / 2), 3)
        out.append(tab)
        for a, b in ribs:
            h = TAB_OUT - 4
            prof = [(side * (HALF - 2), TAB_T - 0.1), (side * (HALF - 2), TAB_T + h + 2),
                    (side * (HALF + h), TAB_T - 0.1)]
            out.append(cq.Workplane("YZ", origin=(a, 0, 0)).polyline(prof).close().extrude(b - a).val())
    return out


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
    report["parts"]["Gehaeuse"] = T.export(parts["Gehaeuse"], a.out / "Gehaeuse.stl")
    report["parts"]["Deckel"] = T.export(parts["Deckel"], a.out / "Deckel.stl", ((1, 0, 0), 180))  # outer face on the bed
    report["parts"]["Deckeldichtung"] = T.export(cord(), a.out / "TPU_Deckeldichtung.stl")
    report["seal"] = {
        "cord_squeeze_mm3": round(overlap(tpu["Deckeldichtung"], parts["Deckel"]), 2),
        "cord_squeeze_mm": round(CORD_H - GROOVE_D, 2),
        "cord_in_groove_mm3": round(overlap(tpu["Deckeldichtung"], body), 4),
        "screws": len(screws()),
        "screw_to_cord_clear_mm": round(SEAL_IN - GROOVE_W / 2 - SCREW_IN - INSERT_R, 2),
        "lid_face_on_rim": True,
    }
    (a.out / "checks.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
