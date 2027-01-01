"""Support-free holder trials for SPS30, IN43434 and LTR390.

Replaces the R7 catches, whose flat noses and fused spring arms do not print
or flex. Reads the released R7 STEP files; writes STLs in printing pose.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
from shapely.affinity import affine_transform
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v7"))
from build import box, cone, cyl, extrude_xz, fuse, ring, rr  # noqa: E402

SEAT = 2.4  # PCB underside above the carrier bottom, as in R7
ARM = 1.2  # spring arm thickness
CLEAR = 0.15  # arm inner face to PCB edge
REACH = 0.7  # nose overlap over the PCB edge
TRAVEL = 1.2  # free gap outside the arm, > REACH + CLEAR
STOP_GAP = 0.3  # end stops to PCB edge

# Board sizes (w along the arms, h across) and the thinnest PCB that is held
# without play. Thicker boards push the 45-degree noses outward and are
# pressed down; up to t_min + REACH still snaps in.
# BME688: arms along header -> sensor tab, end relief for the solder joints;
# its sensor tab needs a centre stop because the corners beside it are notched.
# SHT41 and INA226 (V6 print): the pin header lay along an arm edge, so its
# solder joints sat on the seat and the plastic blocked the nose. Turned 90
# degrees: arms along the header, header row at the +X end over a slot
# ("header"). The INA226 address jumper is then under the middle of the arm
# edges, so the seat there is open too ("sides"); the board rests on the
# corners.
# SHT41 (second V6 print): parts on the underside sat on the floor tongues
# beside the window. It now rests only on 0.4 mm ledges at the arm edges
# ("edge_only"); nothing else is under the board.
BOARDS = {
    "SHT41_SGP41": (13, 10.5, 0.75, {"header": True, "edge_only": True}),
    "BME688": (18.5, 16.5, 1.35, {"relief": "ends", "tab_stop": True}),
    "SCD41": (13.7, 21.5, 1.25, {}),
    "INA226": (21, 20.2, 1.25, {"relief": "sides", "header": True}),
    # RAK base board 29 x 40 x 1 turned so the arms hold the long edges; the
    # end stops sit at the corners, so the middle of both short edges
    # (connectors) stays free. Workshop build: pin headers 2 x 9 along the long
    # edges, outer row only 1.89 mm from the edge (RAKwireless drawing). Their
    # solder joints sat on the seat and floor, and the noses in the middle hit
    # the header body. "pins": free strip under the rows, noses at the USB end.
    "RAK": (40, 29, 1.0, {"pins": (-8.2, 16.2)}),
}
RAK_ROWS = (1.89, 4.43)  # header rows from the long edge
RAK_PIN1 = -6.2  # first pin from the board centre, USB at -X; 9 pins at 2.54
MIC_D, MIC_T = 12.85, 1.2  # measured diameter; thickness range 1.2-1.9
LTR_W, LTR_H, LTR_T = 18.4, 14, 1.0  # thickness range 1.0-1.7


def load(path):
    return cq.importers.importStep(str(path)).val()


def overlap(a, b):
    return sum(x.intersect(y).Volume() for x in a.Solids() for y in b.Solids())


def extrude_yz(points, x0, length):
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(points).close().extrude(length).val()


def catches(part, ex, ey, t_min, nose_x, root_x):
    """Arms along X beside both PCB edges y = +-ey, flexing in the print plane.

    The nose underside is a 45-degree wedge through the PCB top edge. It holds
    the thinnest board without play and presses thicker ones down.
    """
    a, b = ey + CLEAR, ey + CLEAR + ARM
    zr = SEAT + t_min
    za, tip = zr - CLEAR, ey - REACH
    top = zr + REACH + 0.15 + (a - tip)
    x0 = nose_x - 1.5
    for sign in (-1, 1):
        part = part.cut(box(root_x - x0 + 0.8, b + TRAVEL - ey + 0.45, 10,
                            ((x0 - 0.8 + root_x) / 2, sign * (ey - 0.45 + b + TRAVEL) / 2, 0)))
        arm = box(root_x + 1 - x0, ARM, za, ((x0 + root_x + 1) / 2, sign * (a + b) / 2, za / 2))
        nose = [(b, za), (a, za), (tip, zr + REACH), (tip, zr + REACH + 0.15), (a, top), (b, top)]
        part = fuse(part, arm, extrude_yz([(sign * y, z) for y, z in nose], x0, 3))
    return part


# TPU push rivet, sized for TPU. The Ø 4.2 version (0.9 mm slot halves, tiny
# layers) did not print. Now Ø 5.5 holes, Ø 6.5 barb, 2 mm slot: every wall is
# >= 1.6 mm (4 perimeters) and the head is a Ø 10 disc on the bed. Socket top
# at z = 0, ear 0..1.6. All steps are 45-degree cones, printed head down.
RIVET_HOLE = 2.75  # hole radius in ear and socket throat
SHANK = 2.6
BARB = 3.1  # 0.35 mm grip per side (0.5 was hard to push in)
SLOT = 2.0  # 1.0 mm collapse per side
HEAD = 5.0
THROAT = 1.6  # case wall above the socket undercut
EAR = 6.0  # ear radius


def rivet_hole(part, x, y=0):
    """Through hole with a 0.5 mm 45-degree seat for the head chamfer."""
    part = part.cut(cyl(RIVET_HOLE, 4, (x, y, -1)))
    part = part.cut(cone(RIVET_HOLE, RIVET_HOLE + 0.5, 0.5, 1.1).translate((x, y, 0)))
    return part.cut(cyl(RIVET_HOLE + 0.5, 1, (x, y, 1.599)))


def push_rivet():
    lead = 1.4  # long, steep lead-in so the barb closes gradually
    tip = -THROAT - 1.65 - lead
    back = -THROAT + 0.2 - (BARB - SHANK)  # barb shoulder, 45 degrees, light preload
    body = fuse(
        cone(BARB - 0.95, BARB, lead, tip),
        cyl(BARB, back - tip - lead, (0, 0, tip + lead)),
        cone(BARB, SHANK, BARB - SHANK, back),
        cyl(SHANK, THROAT + 1.6 - 0.2, (0, 0, -THROAT + 0.2)),
        cone(SHANK, SHANK + 0.5, 0.5, 1.1),
        cyl(HEAD, 1.2, (0, 0, 1.6)),
    )
    slot_h = -0.3 - (tip - 0.1)
    return body.cut(box(SLOT, 2 * BARB + 1, slot_h, (0, 0, tip - 0.1 + slot_h / 2)))


def rivet_socket(top=0):
    """Blind socket cut: throat, 45-degree ceiling, undercut for the barb."""
    z = top
    cav = BARB + 0.15
    return fuse(
        cyl(RIVET_HOLE, THROAT + 0.01, (0, 0, z - THROAT)),
        cone(cav, RIVET_HOLE, cav - RIVET_HOLE, z - THROAT - (cav - RIVET_HOLE)),
        cyl(cav, 3.2, (0, 0, z - THROAT - (cav - RIVET_HOLE) - 3.2 + 0.01)),
    )


def socket_coupon():
    return rr(18, 18, 6.4, (0, 0, 3.2), 2).cut(rivet_socket(6.4))


def rivet_strip(pegx):
    """Two floor sockets at a holder's rivet spacing, joined by a low bar:
    tests each holder with its rivets as it will sit on the case floor."""
    part = fuse(box(2 * pegx, 6, 2, (0, 0, 1)),
                *(rr(14, 14, 6.4, (x, 0, 3.2), 2) for x in (-pegx, pegx)))
    for x in (-pegx, pegx):
        part = part.cut(rivet_socket(6.4).translate((x, 0, 0)))
    return part


PEGS = {"Mikrofon": 13.5, "SPS30": 30.0}  # board holders: half width + 6.5


def ear_coupon():
    """Holder ear on its own, to test the rivet before reprinting holders."""
    return rivet_hole(rr(16, 14, 1.6, (0, 0, 0.8), 2), 0)


def rivet_ears(part, pegx):
    for x in (-pegx, pegx):
        part = fuse(part, cyl(EAR, 1.6, (x, 0, 0)))
        part = rivet_hole(part, x)
    return part


HEADER_SLOT = 3.4  # free strip under the header row from the +X edge


EDGE_LEDGE = 0.4  # how far the edge_only ledges reach under the PCB


def holder(w, h, t_min, relief=None, tab_stop=False, header=False, edge_only=False, pins=None):
    """Rectangular PCB holder on the R7 carrier footprint and rivet positions.

    relief "ends": no seat or floor under the middle of the X ends
    (|y| < h/2 - 2.6), so solder joints there hang free; "sides": the same
    under the middle of the arm edges (|x| < w/2 - 2.6).
    header: no seat or floor under the pin header row along the +X end, so
    its solder joints and pin tails hang free down to the case floor.
    tab_stop: +X end stop in the middle instead of at the corners.
    edge_only: parts on the underside; no seat or floor under the board at
    all, it rests on narrow ledges at the foot of the spring arms (up to the
    header slot) and is held from above by the noses.
    pins (x0, x1): header rows along both arm edges between x0 and x1; no seat
    or floor there. The noses move to the -X (USB) end beyond the headers, a
    bar on the centre line takes the push when cables are plugged in.
    """
    ex, ey = w / 2, h / 2
    part = fuse(
        rr(w + 12, h + 12, 1.6, (0, 0, 0.8), 2),
        box(w + 0.2, h - 0.9, 0.8, (0, 0, 2)).cut(box(w - 1.6, h - 2.4, 2, (0, 0, 2))),
    ).cut(box(w - 4, h - 4, 5))
    if relief == "ends":
        part = part.cut(box(w + 0.4, h - 5.2, 5))
    if relief == "sides":
        part = part.cut(box(w - 5.2, h + 0.2, 5))
    if header:
        part = part.cut(box(HEADER_SLOT + 0.25, h - 0.8, 5, (ex - HEADER_SLOT / 2 + 0.125, 0, 0)))
    if header and relief == "sides":
        # Nothing else is left under the header end, and plugging the
        # connector pushes it down: a cross bar right behind the solder
        # joints, tied by a floor strip to the far end of the plate.
        xb = ex - HEADER_SLOT - 0.6
        part = fuse(part, box(1.2, h - 5.2, SEAT, (xb, 0, SEAT / 2)),
                    box(xb + ex - 1.5, 2, 1.6, ((xb - ex + 1.5) / 2, 0, 0.8)))
    if edge_only:
        part = part.cut(box(w + 0.5, h + 0.2, 5))
    if pins:
        x0, x1 = pins
        part = part.cut(box(x1 - x0, h + 0.2, 5, ((x0 + x1) / 2, 0, 0)))
        nose_x, root_x = x0 - 2.8, x0 + 19.7  # arm as long as on the other holders
        part = catches(part, ex, ey, t_min, nose_x, root_x)
        for sign in (-1, 1):  # the arm root meets the plate beside the free strip
            part = fuse(part, box(5, ARM, SEAT + t_min - CLEAR,
                                  (root_x + 2.5, sign * (ey + CLEAR + ARM / 2), (SEAT + t_min - CLEAR) / 2)))
        # 0.2 mm below the board, so the corners seat first; low at the ends
        # (USB shell legs).
        part = fuse(part, box(w - 2, 3, 1.6, (0, 0, 0.8)), box(22, 3, SEAT - 0.2, (0, 0, (SEAT - 0.2) / 2)))
        for y in (-11, 11):
            part = part.cut(cq.Workplane("XY", origin=(-ex - 3.4, y, 1.1)).transformed(rotate=(0, 0, -90))
                            .text("USB", 4, 1, combine=False, kind="bold").val())
    else:
        part = catches(part, ex, ey, t_min, 0, ex + 2.5)
    if edge_only:
        x1 = ex - HEADER_SLOT if header else ex - 0.5
        for sign in (-1, 1):
            y0, y1 = ey - EDGE_LEDGE, ey + CLEAR + 0.3
            part = fuse(part, box(x1 + 1.5, y1 - y0, SEAT,
                                  ((x1 - 1.5) / 2, sign * (y0 + y1) / 2, SEAT / 2)))
    top = SEAT + t_min - 0.3
    for sx in (-1, 1):
        if tab_stop and sx > 0:
            part = fuse(part, box(1, 3, top, (ex + STOP_GAP + 0.5, 0, top / 2)))
            continue
        for sy in (-1, 1):
            part = fuse(part, box(1, 1.6, top, (sx * (ex + STOP_GAP + 0.5), sy * (ey - 1.4), top / 2)))
    return rivet_ears(part, ex + 6.5)  # head clears the end stops


def rak_headers(rows=2):
    """Envelope of the soldered 2 x 9 headers on both long edges, board frame
    as in holder(): bodies with plugs on top, solder joints and tails below."""
    w, h, t, _ = BOARDS["RAK"]
    span, xc = 9 * 2.54, RAK_PIN1 + 4 * 2.54
    out = []
    for sign in (-1, 1):
        for d in RAK_ROWS[:rows]:
            y = sign * (h / 2 - d)
            out.append(box(span, 2.54, 17, (xc, y, SEAT + t + 8.5)))
            out += [cyl(1.0, 2.0, (RAK_PIN1 + i * 2.54, y, SEAT - 2.0)) for i in range(9)]
    return fuse(*out)


def microphone():
    r = MIC_D / 2
    part = fuse(
        rr(25, 25, 1.6, (0, 0, 0.8), 2),
        cyl(r - 0.45, 0.8, (0, 0, 1.6)),
    ).cut(cyl(r - 1.1, 5, (0, 0, -1)))
    part = catches(part, r, r, MIC_T, 0, r + 2.5)
    top = SEAT + MIC_T - 0.3
    for sx in (-1, 1):
        part = fuse(part, box(1, 2, top, (sx * (r + STOP_GAP + 0.5), 0, top / 2)))
    return rivet_ears(part, 13.5)


def ltr_cassette():
    """R7 cassette footprint; catches on the long edges, away from the UV chip
    (+X edge) and the header (-X edge). Stronger latch than R7."""
    w, h = LTR_W, LTR_H
    part = fuse(
        rr(w + 12, h + 12, 1.6, (0, 0, 0.8), 2),
        box(w + 0.2, h - 0.9, 0.8, (0, 0, 2)).cut(box(w - 1.6, h - 2.4, 2, (0, 0, 2))),
    ).cut(box(w - 4, h - 4, 5))
    part = catches(part, w / 2, h / 2, LTR_T, -3.5, w / 2 + 2.5)
    # Header solder side: rear-facing channel as in R7.
    part = part.cut(box(4, h + 1, 2.41, (-w / 2 + 1, 0, 1.195)))
    ramp = (
        cq.Workplane("XY", origin=(-w / 2 + 1, 0, 2.4)).rect(4, h + 1)
        .workplane(offset=0.9).center(0.45, 0).rect(3.1, h + 1).loft().val()
    )
    part = part.cut(ramp)
    top = SEAT + LTR_T - 0.3
    stops = [box(1, 2, top, (w / 2 + STOP_GAP + 0.5, sy * 4.5, top / 2)) for sy in (-1, 1)]
    # Header end: corner stops beside the pins, joined to the plate past the channel.
    stops += [box(2.2, 1.8, top, (-w / 2 - STOP_GAP - 1.1, sy * 7.1, top / 2)) for sy in (-1, 1)]
    root = rr(5, 8, 2.4, (-18.3, -15, 1.2), 1)
    neck = box(7, 2, 1.6, (-17.3, -11, 0.8))
    beam = box(23, 1.6, 2.4, (-6.5, -18.3, 1.2))
    hook = (
        cq.Workplane("XY")
        .polyline([(1.85, -19.1), (1.85, -15.3), (3.6, -15.3), (7, -18.0), (7, -19.1)])
        .close().extrude(2.4).val()
    )
    pad = rr(6, 11, 2.4, (4, -24, 1.2), 1.5)
    # Nubs leave 0.15 mm to the end stop: about 0.4 mm play with the hook.
    nubs = [box(0.45, 4, 1.6, (w / 2 + 6.225, sy * 8, 0.8)) for sy in (-1, 1)]
    return fuse(part, *stops, *nubs, neck, root, beam, hook, pad)


def ltr_rails():
    """Cassette rails on a plate, printed upright on the end stop."""
    parts = [
        box(31.3, 33, 1.6, (0.15, -1.2, -2.7)).cut(box(16, 18, 5, (-8, 0, -2.7))),
        box(2.4, 33, 7.5, (17, -1.2, 0.25)),
    ]
    for sign in (-1, 1):
        parts += [
            box(31.3, 3, 1.75, (0.15, sign * 13.8, -1.125)),
            box(31.3, 2, 3.75, (0.15, sign * 14.3, 1.625)),
            box(31.3, 3, 1.3, (0.15, sign * 13.8, 2.55)),
        ]
    # Catch 2 x 2.9 mm, 1.6 mm deep; a short bridge between the plate and a rib.
    parts += [
        box(2.0, 2.9, 4.8, (0.6, -15.45, 0.4)),
        box(16.5, 3.3, 1.2, (7.85, -15.65, 3.4)),
        box(16.5, 3.3, 0.6, (7.85, -15.65, -2.2)),
    ]
    return fuse(*parts)


def sps_base():
    plate = rr(54.6, 53, 1.6, (0, 0, 0.8), 2).cut(rr(32, 32, 5, (0, 0, 0), 3))
    parts = [plate]
    for sy in (-1, 1):
        parts.append(box(36, 2.5, 1, (0, sy * 18.2, 1.9)))
        for sx in (-1, 1):
            parts.append(box(3, 1.6, 4.4, (sx * 18.8, sy * 21.6, 2.2)))
            parts.append(box(5.6, 9, 1.35, (sx * 23.6, sy * 10, 2.275)))
    base = fuse(*parts)
    for sx in (-1, 1):
        base = rivet_hole(fuse(base, cyl(EAR, 1.6, (sx * 30, 0, 0))), sx * 30)
        for sy in (-1, 1):
            slot = extrude_xz([(-2, 1.65), (2, 1.65), (0.725, 3.25), (-0.725, 3.25)], 9)
            # Open towards the outside, 1 mm stop towards the middle.
            base = base.cut(slot.translate((sx * 23.6, sy * 11, 0)))
    return base


def sps_clip():
    body = [
        (20.8, 3.05), (26.4, 3.05), (26.4, 4.4), (23.2, 4.4), (22.0, 5.6),
        (22.0, 15.4), (23.4, 16.8), (23.4, 17.4), (21.6, 17.4),
        (19.3, 15.2), (19.3, 14.75), (20.8, 14.75),
    ]
    shoe = [(21.8, 1.8), (25.4, 1.8), (24.2, 3.2), (23.0, 3.2)]
    return fuse(extrude_xz(body, 7), extrude_xz(shoe, 7))


# Quartz window, screwed. Hard TPU cannot stretch over the glass edge
# (R7 lip: 0.55 mm per side, about 6 % hoop strain), so a PETG ring screws
# into a boss on the inside of the wall and presses the glass (Ø 20 x 2)
# between two flat TPU gaskets onto the wall around the Ø 17 aperture.
# Coordinates: z = 0 outer wall face (on the bed), wall up to WALL_T.
WALL_T = 2.4
GLASS_R, GLASS_T = 10.0, 2.0
GASKET_T = 0.8
POCKET_R = 10.3  # sets the gasket size (Ø 20.3)
GLASS_SINK = 0.6  # pocket floor this far into the wall
GLASS_FLOOR = WALL_T - GLASS_SINK
APERTURE_R = 8.5
# Threads: 1.5 mm pitch, 0.9 mm deep, asymmetric, all the way round. The
# 45-degree threads failed where the case boss lies on its side: tooth tips
# at the top of the bore sagged, and the trimmed teeth were too thin. The
# external parts (ring, cap) print standing on the face that points to -z,
# so their -z flank leans at most 52 degrees from the axis (38 degrees from
# the bed); their +z flank faces up and may be steep. Every flank in a lying
# boss must stand 52 degrees or more in print.
# Cable gland (boss axis level): cap 52/70, boss the mirror image.
# Quartz (boss axis falls 5 degrees going in, up to 18 would work): the
# boss's +z flank prints that much flatter, so it does not mirror the
# ring's 52-degree flank. That
# pair carries no load (the gaskets push the ring towards +z), so it only
# needs clearance: ring -z 52, boss +z 70 (65 in print). The loaded pair
# (ring +z, boss -z) is 70 degrees on both, which also spreads the boss
# less than a flatter flank.
PITCH = 1.5
T_DEPTH = 0.9
FLANK_LO, FLANK_HI = 52.0, 70.0  # external thread: -z flank, +z flank (to the axis)
RUN_LO = T_DEPTH / math.tan(math.radians(FLANK_LO))
RUN_HI = T_DEPTH / math.tan(math.radians(FLANK_HI))
TIP_W = (PITCH - 0.1 - RUN_LO - RUN_HI) / 2  # tooth tip flat; teeth interleave with 0.1 mm
Q_RING = (RUN_LO, RUN_HI, 0.2, 0.0)  # quartz ring: -z run, +z run, tip, shift
Q_BOSS = (RUN_HI, RUN_HI, 0.2, 0.63 - PITCH / 2)  # 0.2 mm axial play per flank, as the gland
# (V5 had 0.08 / 0.14 and bound after three turns)
THREAD_GAP = 0.25  # radial clearance per side
# The thread is barely wider than the glass: its tooth tips (Ø 20.9) centre
# gasket, glass and gasket, which lie on the wall inside the boss thread.
# The ring's flat face presses straight on the upper gasket; there is no
# rim it could land on instead, it is tightened by hand. The boss thread
# runs from the wall, the ring's 6 turns all engage above the stack.
# (Version 5: a pocket rim as the stop, but a pocket printed a little deep
# would let the ring stop on the rim without pressing the gaskets.)
SQUEEZE = 0.4
LEDGE_Z = GLASS_FLOOR + 2 * GASKET_T + GLASS_T - SQUEEZE  # upper gasket face after squeeze
RING_Z = LEDGE_Z  # ring face on the gasket squeezed 0.4 mm = ring z 0
RING_MINOR = 10.2  # boss tooth tips at r 10.45 clear the gaskets (r 10.15)
RING_MAJOR = RING_MINOR + T_DEPTH
THREAD_LEN = 6 * PITCH  # V5 had 3 turns, of which about 2 carried
BOSS_WALL = 3.5  # around the thread; 1.6 mm spread open and let the ring slip
BOSS_R = RING_MAJOR + THREAD_GAP + BOSS_WALL


def thread(r_base, r_tip, z0, length, prof=None):
    """Helical tooth from r_base to r_tip, trimmed to z0..z0+length.
    prof = (run on the -z side, run on the +z side, tip width, shift); by
    default the 52/70 tooth, and for an internal thread its mirror image,
    shifted so that the external part, turned 180 degrees, sits centred."""
    sgn = 1 if r_tip > r_base else -1
    if prof is None:
        prof = (RUN_LO, RUN_HI, TIP_W, 0.0) if sgn > 0 else (RUN_HI, RUN_LO, TIP_W, (RUN_HI - RUN_LO) / 2)
    lo, hi, tw, shift = prof
    rb = r_base - sgn * 0.1  # overlap into the core
    w = tw / 2
    prof = (cq.Workplane("XZ").polyline([(rb, -w - lo), (r_tip, -w), (r_tip, w), (rb, w + hi)]).close()
            .wire().val().translate((0, 0, z0 - PITCH + shift)))
    helix = cq.Wire.makeHelix(PITCH, length + 2 * PITCH, r_base, center=cq.Vector(0, 0, z0 - PITCH))
    tooth = cq.Solid.sweep(prof, [], helix, isFrenet=True)
    lo, hi = min(r_base, r_tip) - 0.3, max(r_base, r_tip) + 0.3
    return tooth.intersect(cyl(hi, length, (0, 0, z0)).cut(cyl(lo, length + 2, (0, 0, z0 - 1))))


# The ring also carries the LTR390 (R7 needed a cassette and rails; with
# the boss and knob inside the wall there is no room for them).
LTR_CHIP = 7.0  # UV chip from the board centre, away from the header
FRONT_CLEAR = 1.5  # front parts and header solder joints above the boss rim
GRIP_R = 17.0
GRIP_TOP = THREAD_LEN + 10.0  # knob top; about 2 mm straight grip above the flare
ARM_X = (-6.0, -1.0)  # spring arms beside the long board edges; off the axis, so
# their slots meet the cone lowest at the outer end (no mid-air start)
BORE_APEX = 11.8  # ring bore: Ø 17 straight, then a 45-degree cone that would close here
# (the chip's view of the aperture just passes it)
ARM_FOOT = BORE_APEX - 7.6  # the arm gaps start here; below, the arms join the bore cone
RING_ARM = 1.0  # arm thickness: about 6 mm long
RING_REACH = 0.6  # nose overlap; with the short arms about 3.3 % strain


def ltr_in_ring(t=LTR_T):
    return box(LTR_W, LTR_H, t, (-LTR_CHIP, 0, THREAD_LEN + FRONT_CLEAR + t / 2))


def quartz_ring():
    """PETG retaining ring and LTR390 holder in one, printed on its flat
    face (z = 0, presses the gasket) and turned by
    hand at the knob.

    The board lies face down in a pocket on top, its UV chip on the axis,
    1.5 mm above the boss rim. The header end reaches out through a slot in
    the knob, so the plug goes on from behind. The knob flares from the
    thread core at 45 degrees, clear of the boss rim; the bore is a
    45-degree cone and stays outside the chip's view of the aperture. Two
    upright spring arms beside the long edges hold the board; the pocket's
    far wall is the end stop. The thread is whole pitches inside a core of
    equal height: OCC drops helix sweeps that a face cuts part-way."""
    h = THREAD_LEN
    zs = h + FRONT_CLEAR
    cx, ex, ey = -LTR_CHIP, LTR_W / 2, LTR_H / 2
    flare = GRIP_R - RING_MINOR
    knob = fuse(cyl(RING_MINOR, FRONT_CLEAR, (0, 0, h)), cone(RING_MINOR, GRIP_R, flare, zs),
                cyl(GRIP_R, GRIP_TOP - 1 - zs - flare, (0, 0, zs + flare)),
                cone(GRIP_R, GRIP_R - 1, 1, GRIP_TOP - 1))
    for i in range(9):  # finger flutes
        knob = knob.cut(cyl(3, GRIP_TOP, (GRIP_R + 1.5, 0, zs)).rotate((0, 0, 0), (0, 0, 1), 20 + i * 40))
    part = fuse(fuse(cyl(RING_MINOR, h), thread(RING_MINOR, RING_MAJOR, 0, h, Q_RING)), knob)
    cz = BORE_APEX - APERTURE_R
    bore = fuse(cyl(APERTURE_R, cz + 1.01, (0, 0, -1)), cone(APERTURE_R, 0.01, APERTURE_R - 0.01, cz))
    part = part.cut(bore)
    far = cx + ex + STOP_GAP
    near = -GRIP_R - 2
    # Pocket and slot to the outside, then the front relief inside the seat.
    part = part.cut(box(far - near, LTR_H + 2 * CLEAR, GRIP_TOP, ((far + near) / 2, 0, zs + GRIP_TOP / 2)))
    inner = cx + ex - 0.8
    part = part.cut(box(inner - near, LTR_H - 1.6, GRIP_TOP, ((inner + near) / 2, 0, h + GRIP_TOP / 2)))
    a, b = ey + CLEAR, ey + CLEAR + RING_ARM
    zr = zs + LTR_T
    za, tip = zr - CLEAR, ey - RING_REACH
    top = zr + RING_REACH + 0.15 + (a - tip)
    x0, x1 = ARM_X
    for sign in (-1, 1):
        lo, hi = ey - 0.6, b + TRAVEL
        part = part.cut(box(x1 - x0 + 0.6, hi - lo, GRIP_TOP,
                            ((x0 + x1) / 2, sign * (lo + hi) / 2, ARM_FOOT + GRIP_TOP / 2)))
        arm = box(x1 - x0, RING_ARM, za, ((x0 + x1) / 2, sign * (a + b) / 2, za / 2))
        nose = [(b, za), (a, za), (tip, zr + RING_REACH), (tip, zr + RING_REACH + 0.15), (a, top), (b, top)]
        part = fuse(part, arm, extrude_yz([(sign * y, z) for y, z in nose], x0, x1 - x0))
    # The arms grow out of the cone, not into it.
    return part.cut(bore)


def ltr_ring_check(qw):
    """LTR390 in the ring: fit, plug, front parts, view of the aperture, and
    the board and knob against the case wall (ring at its stop)."""
    r = quartz_ring()
    zs = THREAD_LEN + FRONT_CLEAR
    end = -LTR_CHIP - LTR_W / 2 + 1.3
    plug = box(2.6, LTR_H, 20, (end, 0, zs + LTR_T + 10))  # header and plug, behind
    joints = box(2.6, LTR_H, 1.4, (end, 0, zs - 0.7))  # header solder joints, front
    front = box(LTR_W - 1.6, LTR_H - 1.6, 1.4, (-LTR_CHIP, 0, zs - 0.7))
    z_ap = GLASS_FLOOR - Q_LIP - RING_Z  # narrowest aperture, ring coordinates
    view = cq.Solid.makeCone(APERTURE_R, 1.0, zs - z_ap, cq.Vector(0, 0, z_ap))
    knob = r.intersect(box(60, 60, 20, (0, 0, THREAD_LEN + 10)))

    def place(s, turn=180):
        return s.rotate((0, 0, 0), (0, 0, 1), turn).translate((0, 0, RING_Z))

    arm_len = zs + LTR_T - CLEAR - ARM_FOOT
    return {
        "seated_mm3": round(overlap(r, ltr_in_ring()), 4),
        "lifted_0p3_mm3": round(overlap(r, ltr_in_ring().translate((0, 0, 0.3))), 3),
        "thickest_preload_mm3": round(overlap(r, ltr_in_ring(LTR_T + RING_REACH)), 2),
        "plug_and_joints_mm3": round(overlap(r, plug) + overlap(r, joints) + overlap(r, front), 4),
        "chip_view_of_aperture_mm3": round(overlap(r, view), 4),
        "view_half_angle_deg": round(math.degrees(math.atan(APERTURE_R / (zs - z_ap))), 1),
        "chip_depth_below_outer_face_mm": round(RING_Z + zs, 2),
        "board_parts_in_wall_mm3": round(sum(overlap(place(s), qw) for s in (
            ltr_in_ring(LTR_T + RING_REACH), plug, joints, front)), 4),
        "knob_turning_in_wall_mm3": round(max(overlap(place(knob, t), qw) for t in range(0, 360, 30)), 4),
        "arm_strain": round(1.5 * RING_ARM * (RING_REACH + CLEAR) / arm_len ** 2, 3),
    }


def quartz_gasket():
    return ring(POCKET_R - 0.15, APERTURE_R + 0.1, GASKET_T)


TOP_TILT = 5.0  # top face falls this much towards the front: water runs off, the UV window faces the sky
Q_LIP = 0.8  # wall left at the aperture; outside it a 45-degree chamfer


def dshape_wire(r, z):
    """Lower half circle, upper half a 45-degree roof with its apex at r."""
    return (cq.Workplane("XY", origin=(0, 0, z)).moveTo(0, r).threePointArc((-r, 0), (0, -r))
            .lineTo(r, 0).close().wire().val())


def quartz_wall():
    """Top wall section in local coordinates: z = 0 outer face, z into the
    case, +x up the wall in print (= towards the front, downhill in use).
    The top wall stands 5 degrees off vertical in the case print and the
    boss axis falls 5 degrees going in: the thread starts above the glass pocket
    (boss flanks 65 and 75 degrees in print) and leaves out the ceiling
    (no teeth within +-20 degrees of the top; the root circle stays), the
    boss is round with a chin down to the wall (45 degrees in print), and
    the aperture is a half circle with a 45-degree roof inside the gasket."""
    top = RING_Z + THREAD_LEN
    minor_b, major_b = RING_MINOR + THREAD_GAP, RING_MAJOR + THREAD_GAP
    run = (top - WALL_T) * math.tan(math.radians(45 + TOP_TILT))
    chin = (cq.Workplane("XZ").polyline([(0, WALL_T), (0, top), (-BOSS_R, top), (-BOSS_R - run, WALL_T)])
            .close().extrude(2 * BOSS_R).translate((0, BOSS_R, 0)).val())
    x_lo = -BOSS_R - run - 4  # the wall reaches below the chin: it stands on the floor strip
    part = fuse(box(26 - x_lo, 40, WALL_T, ((26 + x_lo) / 2, 0, WALL_T / 2)),
                cyl(BOSS_R, top - WALL_T, (0, 0, WALL_T)), chin)
    part = part.cut(cq.Solid.extrudeLinear(dshape_wire(APERTURE_R, -1), [], cq.Vector(0, 0, WALL_T + 2)))
    grow = GLASS_FLOOR - Q_LIP + 0.5
    part = part.cut(cq.Solid.makeLoft([dshape_wire(APERTURE_R + grow, -0.5),
                                       dshape_wire(APERTURE_R, GLASS_FLOOR - Q_LIP)], True))
    part = part.cut(cyl(major_b, top - GLASS_FLOOR + 1, (0, 0, GLASS_FLOOR)))
    # Whole pitches from the ring's phase; the part below the floor merges into the wall.
    z0 = RING_Z - math.ceil((RING_Z - GLASS_FLOOR) / PITCH) * PITCH
    part = fuse(part, thread(major_b, minor_b, z0, top - z0, Q_BOSS))
    return part.cut(ceiling_relief(major_b, GLASS_FLOOR, top - GLASS_FLOOR + 0.01))


def quartz_case(local):
    """Printing pose: the wall leans TOP_TILT degrees, its foot on a floor strip."""
    t = math.radians(TOP_TILT)
    part = local.rotate((0, 0, 0), (0, 1, 0), -90 - TOP_TILT)
    zcut = part.BoundingBox().zmin + 2
    part = part.intersect(box(200, 200, 100, (0, 0, zcut + 50)))
    xo = -math.tan(t) * zcut  # outer wall face at the floor
    return fuse(part, box(16, 40, WALL_T, (xo - 8 + 0.01, 0, zcut - WALL_T / 2 + 0.01)))


# Cable gland in two parts. Hard TPU would not squeeze through a wall hole,
# so the wall itself carries a boss with an internal thread (1.5 mm pitch,
# 45-degree flanks) on its inside. A TPU sleeve (Ø 4.4 bore, slides over
# the Ø 4 cable) sits in the boss on a 45-degree seat; the fluted PETG cap
# screws in from outside until its knob lands on the wall. Its pusher
# (shoulder, then Ø 8) presses the sleeve 1 mm shorter in the
# Ø 8.2 bore, which closes the sleeve bore to about Ø 3.7.
# Coordinates: z = 0 outer wall face (on the bed), z up = into the case.
CABLE_D = 4.0
CABLE_HOLE = CABLE_D / 2 + 0.3
G_MINOR = 6.6  # cap thread
G_MAJOR = G_MINOR + T_DEPTH
G_THREAD = 6 * PITCH  # whole pitches only; 3 were too few
G_STEEP = math.tan(math.radians(30))  # thread run-out cones: 60 degrees to the axis
G_BORE_R = 4.1
G_SQUEEZE = 1.0
SLEEVE_RO, SLEEVE_RI, SLEEVE_CYL = 4.0, 2.2, 6.0
G_PUSH_END = G_THREAD + (G_MAJOR + THREAD_GAP - G_BORE_R) * G_STEEP + 0.5  # cap pusher tip
SEAT_Z = G_PUSH_END - G_SQUEEZE + SLEEVE_CYL  # start of the 45-degree seat
G_BOSS_TOP = SEAT_Z + (G_BORE_R - CABLE_HOLE) + 1.5
G_BOSS_R = G_MAJOR + THREAD_GAP + 3.0
G_KNOB_R, G_KNOB_H = 11.0, 5.0


def fluted(r, h, z=0, n=9):
    """Hand knob with finger flutes and 1 mm chamfers on both edges."""
    k = fuse(cone(r - 1, r, 1, z), cyl(r, h - 2, (0, 0, z + 1)), cone(r, r - 1, 1, z + h - 1))
    for i in range(n):
        k = k.cut(cyl(r * 0.18, h + 2, (r * 1.09, 0, z - 1)).rotate((0, 0, 0), (0, 0, 1), i * 360 / n))
    return k


# Wall coupons are case sections in the case's printing pose: floor on the
# bed, side walls upright, so holes through a side wall run horizontally.
# Local frame of a wall feature: z = axis into the case, +x = up in print;
# LAY turns it into the printing pose.
LAY = ((0, 1, 0), -90)


def teardrop_wire(r, z):
    a = r / 2 ** 0.5
    return (cq.Workplane("XY", origin=(0, 0, z)).moveTo(a, a).lineTo(r * 2 ** 0.5, 0)
            .lineTo(a, -a).threePointArc((-r, 0), (a, a)).wire().val())


def teardrop(r, length, z=0):
    """Horizontal hole: circle with a 45-degree roof towards +x (print up)."""
    return cq.Solid.extrudeLinear(teardrop_wire(r, z), [], cq.Vector(0, 0, length))


def teardrop_cone(r0, r1, h, z):
    return cq.Solid.makeLoft([teardrop_wire(r0, z), teardrop_wire(r1, z + h)], True)


CEIL_HALF = 20.0  # internal threads in lying bosses end this far from the top


def ceiling_relief(r_root, z0, length):
    """Cut for a lying internal thread: no teeth within +-CEIL_HALF degrees
    of the top (+x), where they would hang in mid-air. The root circle
    stays round, and the teeth end bluntly on radial planes whose faces
    look upwards, not in thin slivers."""
    r, a = r_root + 0.01, math.radians(CEIL_HALF)
    sector = (cq.Workplane("XY", origin=(0, 0, z0)).moveTo(0, 0)
              .lineTo(r * math.cos(a), -r * math.sin(a)).threePointArc((r, 0), (r * math.cos(a), r * math.sin(a)))
              .close().extrude(length).val())
    return sector


def floor_and_wall(axis_z, height, depth, width=34):
    """Side wall (outer face z = 0) standing on a strip of floor; the case's
    outer floor face lies axis_z below the feature axis."""
    fl = -axis_z
    return fuse(box(height, width, WALL_T, (fl + height / 2, 0, WALL_T / 2)),
                box(WALL_T, width, depth, (fl + WALL_T / 2, 0, depth / 2)))


G_AXIS_Z = 12.5  # above the outer floor face; the Ø 22 knob clears it by 1.5


def gland_wall():
    """Case section, cable axis horizontal. The boss stands on the floor
    (no overhang below it); the plain bores are teardrops, the thread has
    52/70-degree flanks and no teeth within +-20 degrees of the top (the
    root circle stays round), and the run-out cone behind it stands 60
    degrees to the axis."""
    minor_b, major_b = G_MINOR + THREAD_GAP, G_MAJOR + THREAD_GAP
    fl = -G_AXIS_Z
    part = fuse(floor_and_wall(G_AXIS_Z, 30, G_BOSS_TOP + 4),
                cyl(G_BOSS_R, G_BOSS_TOP - WALL_T, (0, 0, WALL_T)),
                box(G_AXIS_Z - WALL_T, 2 * G_BOSS_R, G_BOSS_TOP - WALL_T,
                    ((fl + WALL_T) / 2, 0, (G_BOSS_TOP + WALL_T) / 2)))
    part = part.cut(teardrop(CABLE_HOLE, G_BOSS_TOP + 2, -1))
    part = part.cut(teardrop(G_BORE_R, SEAT_Z + 1, -1))
    part = part.cut(teardrop_cone(G_BORE_R, CABLE_HOLE, G_BORE_R - CABLE_HOLE, SEAT_Z))
    part = part.cut(cyl(major_b, G_THREAD + 1, (0, 0, -1)))
    part = part.cut(cone(major_b, G_BORE_R, (major_b - G_BORE_R) * G_STEEP, G_THREAD))
    part = fuse(part, thread(major_b, minor_b, 0, G_THREAD))
    return part.cut(ceiling_relief(major_b, -1, G_THREAD + 1))


def gland_cap():
    """Knob outside (z < 0), threaded shank z 0..G_THREAD; printed knob down."""
    push_r = SLEEVE_RO
    shoulder = (G_MINOR - push_r) * G_STEEP
    part = fuse(fuse(cyl(G_MINOR, G_THREAD), thread(G_MINOR, G_MAJOR, 0, G_THREAD)),
                fluted(G_KNOB_R, G_KNOB_H, -G_KNOB_H),
                cone(G_MINOR, push_r, shoulder, G_THREAD),
                cyl(push_r, G_PUSH_END - G_THREAD - shoulder, (0, 0, G_THREAD + shoulder)))
    return part.cut(cyl(CABLE_HOLE, G_PUSH_END + G_KNOB_H + 2, (0, 0, -G_KNOB_H - 1)))


def gland_sleeve():
    """Assembled pose (before squeeze): teardrop prism matching the bore, then
    a 45-degree tip that sits 0.1 mm inside the seat. The roof keys it, so it
    cannot turn with the cap. Printed tip up."""
    z0 = G_PUSH_END - G_SQUEEZE
    tip = SLEEVE_RO - SLEEVE_RI
    return fuse(teardrop(SLEEVE_RO, SLEEVE_CYL, z0),
                teardrop_cone(SLEEVE_RO, SLEEVE_RI + 0.01, tip, z0 + SLEEVE_CYL)).cut(
        cyl(SLEEVE_RI, SLEEVE_CYL + tip + 2, (0, 0, z0 - 1)))


RIVET_AXIS_Z = 18.0  # wall socket axis above the outer floor face (coupon)


def rivet_socket_upright(top):
    """rivet_socket for a horizontal rivet in an upright wall: the throat and
    the undercut become teardrops, the step between them a teardrop cone."""
    cav = BARB + 0.15
    step = cav - RIVET_HOLE
    return fuse(teardrop(RIVET_HOLE, THROAT + 0.01, top - THROAT),
                teardrop_cone(cav, RIVET_HOLE, step, top - THROAT - step),
                teardrop(cav, 3.2, top - THROAT - step - 3.2 + 0.01))


def rivet_wall():
    """Case section for a wall-mounted holder (R7: microphone on the -X wall).
    z = 0 outer wall face, pad face at 6.4 like Niet_Aufnahme; the pad's
    underside runs down to the wall at 45 degrees."""
    fl, pad = -RIVET_AXIS_Z, 6.4 - WALL_T
    chin = (cq.Workplane("XZ").polyline([(-9, WALL_T), (-9, 6.4), (-9 - pad, WALL_T)]).close()
            .extrude(18).translate((0, 9, 0)).val())
    part = fuse(floor_and_wall(RIVET_AXIS_Z, 32, 10, 20),
                box(18, 18, pad, (0, 0, WALL_T + pad / 2)), chin)
    assert fl < -9 - pad
    return part.cut(rivet_socket_upright(6.4))


# Screened vent (R7 mesh_bezel): Ø 20 x 0.3 mesh in a TPU bezel, snapped
# into a Ø 18.4 wall hole with a 45-degree countersink on the inside.
# Bezel z = 0 is the outside face; the wall sits at z 2.8..5.2. In the
# upright side wall the hole stays round (the printer bridges its top); the
# Ø 28 flange from the teardrop trial stays, so the bezel need not change.
MESH_AXIS_Z = 14.5  # R7 vent height above the outer floor face


def mesh_bezel():
    bezel = fuse(
        ring(14, 8.5, 2.8),
        ring(9.15, 8.5, 1.55, 2.8),
        cone(9.15, 10, 0.85, 4.35).cut(cyl(8.5, 1, (0, 0, 4.3))),
        ring(10, 8.5, 0.8, 5.2),
    )
    return (bezel.cut(cyl(10.1, 0.3, (0, 0, 0.5))).cut(cyl(9.6, 0.5, (0, 0, 0)))
            .cut(cone(10.1, 8.5, 1.6, 0.8)))


def mesh_wall():
    """Case section in bezel coordinates (+x up in print)."""
    # Round hole: the teardrop's peak reached past the bezel and left a hole
    # to the outside; the printer bridges the flat top of the circle.
    part = floor_and_wall(MESH_AXIS_Z, 32, 12).translate((0, 0, 2.8)).cut(cyl(9.2, 5, (0, 0, 2)))
    return part.cut(cone(9.2, 10.05, 0.85, 4.35)).cut(cyl(10.05, 1, (0, 0, 5.199)))


def layer_check(mesh, height=0.2):
    """Return unsupported area that starts in mid-air or hangs out > 0.3 mm."""
    previous, worst = None, []
    for z in np.arange(height / 2, mesh.extents[2], height):
        section = mesh.section(plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
        flat, m = section.to_2D()
        area = affine_transform(
            unary_union(flat.polygons_full),
            [m[0, 0], m[0, 1], m[1, 0], m[1, 1], m[0, 3], m[1, 3]])
        if previous is not None:
            loose = area.difference(previous.buffer(0.3))
            for g in getattr(loose, "geoms", [loose]):
                if g.area > 0.1:
                    worst.append([round(float(z), 1), round(g.area, 2),
                                  [round(v, 1) for v in g.bounds]])
        previous = area
    return worst


def export(shape, path, rotation=None, copies=1):
    if len(shape.Solids()) != 1 or not shape.isValid():
        raise ValueError(f"Invalid part {path.name}: {len(shape.Solids())} solids")
    if rotation:
        shape = shape.rotate((0, 0, 0), *rotation)
    b = shape.BoundingBox()
    shape = shape.translate((-(b.xmin + b.xmax) / 2, -(b.ymin + b.ymax) / 2, -b.zmin))
    cq.exporters.export(cq.Workplane(shape), str(path), tolerance=0.03, angularTolerance=0.1)
    mesh = trimesh.load(path)
    if copies > 1:
        pitch = mesh.extents[0] + 5
        trimesh.util.concatenate(
            [mesh.copy().apply_translation((i * pitch, 0, 0)) for i in range(copies)]
        ).export(path)
    return {"volume": bool(mesh.is_volume), "size": mesh.extents.round(1).tolist(),
            "unsupported": layer_check(mesh)}


def board(w, h, t, round_board=False):
    if round_board:
        return cyl(w / 2, t, (0, 0, SEAT))
    return box(w, h, t, (0, 0, SEAT + t / 2))


def fit(part, w, h, t_min, round_board=False):
    """Thinnest board: free when seated, caught when lifted 0.3 mm.
    Thickest board (t_min + REACH): only the noses overlap it (preload)."""
    thin = board(w, h, t_min, round_board)
    return {
        "seated_mm3": round(overlap(part, thin), 4),
        "lifted_0p3_mm3": round(overlap(part, thin.translate((0, 0, 0.3))), 3),
        "thickest_mm": round(t_min + REACH, 2),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("r7", type=Path, help="released R7 package")
    ap.add_argument("out", type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    sps = load(a.r7 / "references/SPS30.step").translate((0, 0, 2.4))
    mic, ltr = microphone(), ltr_cassette()
    rails, base, clip = ltr_rails(), sps_base(), sps_clip()
    clips = [clip.translate((0, y, 0)) for y in (-10, 10)]
    clips += [c.rotate((0, 0, 0), (0, 0, 1), 180) for c in clips]
    seated = ltr
    ltr_board = board(LTR_W, LTR_H, LTR_T)
    # Slide-in path; the latch region flexes and is therefore left out.
    stiff = seated.cut(box(80, 30, 20, (0, -29, 0)))
    path = max(
        overlap(rails, part.translate((-float(d), 0, 0)))
        for d in np.arange(0, 36.1, 1)
        for part in (stiff, ltr_board)
    )
    parts = {
        "Mikrofon_Halter": export(mic, a.out / "Mikrofon_Halter.stl"),
        "LTR_Kassette": export(ltr, a.out / "LTR_Kassette.stl"),
        "LTR_Fuehrung": export(rails, a.out / "LTR_Fuehrung.stl", ((0, 1, 0), 90)),
        "SPS30_Grundplatte": export(base, a.out / "SPS30_Grundplatte.stl"),
        "SPS30_Clip": export(clip, a.out / "SPS30_Clips_4x.stl", ((1, 0, 0), 90), 4),
    }
    tpu = a.out / "TPU"
    tpu.mkdir(exist_ok=True)
    rivet, sock = push_rivet(), socket_coupon()
    ear = rivet_hole(box(14, 14, 1.6, (0, 0, 0.8)), 0)
    seat = sock.translate((0, 0, -6.4))
    parts |= {
        "TPU/Niet": export(rivet, tpu / "Niet_4x.stl", ((1, 0, 0), 180), 4),
        "Niet_Aufnahme": export(sock, a.out / "Niet_Aufnahme.stl"),
        "Niet_Oese": export(ear_coupon(), a.out / "Niet_Oese.stl"),
    }
    rw = rivet_wall()
    rivet_check = {
        "in_ear_mm3": round(overlap(rivet, ear), 4),
        "barb_preload_in_socket_mm3": round(overlap(rivet, seat), 3),
        "pull_out_0p5_mm3": round(overlap(rivet.translate((0, 0, 0.5)), seat), 3),
        "barb_grip_per_side_mm": round(BARB - RIVET_HOLE, 2),
        "slot_collapse_per_side_mm": SLOT / 2,
        "thinnest_wall_mm": round(SHANK - SLOT / 2, 2),
        "upright_in_ear_and_pad_mm3": round(overlap(rivet, rw.translate((0, 0, -6.4))), 3),
        "upright_pull_out_0p5_mm3": round(overlap(rivet.translate((0, 0, 0.5)), rw.translate((0, 0, -6.4))), 3),
    }
    parts["Niet_Wandaufnahme"] = export(rw, a.out / "Niet_Wandaufnahme.stl", LAY)
    qw = quartz_wall()
    gc, gs, gw = gland_cap(), gland_sleeve(), gland_wall()
    g_cap = gc.rotate((0, 0, 0), (0, 0, 1), 180)  # thread phase in the boss
    gland_check = {
        "cap_in_wall": round(overlap(g_cap, gw), 4),
        "cap_wrong_phase_collides": round(overlap(gc, gw), 2),
        "sleeve_in_wall": round(overlap(gs, gw), 4),
        "sleeve_squeeze_mm3": round(overlap(g_cap, gs), 2),
        "sleeve_squeeze_mm": G_SQUEEZE,
    }
    bezel, mw = mesh_bezel(), mesh_wall()
    g = quartz_gasket()
    stack = fuse(g.translate((0, 0, GLASS_FLOOR)), cyl(GLASS_R, GLASS_T, (0, 0, GLASS_FLOOR + GASKET_T)),
                 g.translate((0, 0, GLASS_FLOOR + GASKET_T + GLASS_T)))
    qring = quartz_ring().rotate((0, 0, 0), (0, 0, 1), 180).translate((0, 0, RING_Z))
    parts |= {
        "Kabelverschraubung_Kappe": export(gc, a.out / "Kabelverschraubung_Kappe.stl"),
        "Kabelverschraubung_Wandprobe": export(gw, a.out / "Kabelverschraubung_Wandprobe.stl", LAY),
        "TPU/Kabelverschraubung_Dichthuelse": export(gs, tpu / "Kabelverschraubung_Dichthuelse.stl"),
        "TPU/Quarzglas_Dichtung": export(quartz_gasket(), tpu / "Quarzglas_Dichtung_2x.stl", copies=2),
        "Quarzglas_Schraubring": export(quartz_ring(), a.out / "Quarzglas_Schraubring.stl"),
        "Quarzglas_Wandprobe": export(quartz_case(qw), a.out / "Quarzglas_Wandprobe.stl"),
        "TPU/Siebring": export(bezel, tpu / "Siebring.stl"),
        "Sieb_Wandprobe": export(mw, a.out / "Sieb_Wandprobe.stl", LAY),
    }
    mesh_check = {
        "bezel_in_wall_mm3": round(overlap(bezel, mw), 4),
        "snap_holds_lifted_0p4_mm3": round(overlap(bezel.translate((0, 0, -0.4)), mw), 3),
        "mesh_in_bezel_mm3": round(overlap(bezel, ring(10, 8.5, 0.3, 0.5)), 4),
    }
    fits = {
        "Mikrofon": fit(mic, MIC_D, MIC_D, MIC_T, True),
        "LTR": fit(ltr, LTR_W, LTR_H, LTR_T),
    }
    for name, (w, h, t, opts) in BOARDS.items():
        part = holder(w, h, t, **opts)
        parts[f"Halter_{name}"] = export(part, a.out / f"Halter_{name}.stl")
        PEGS[name] = w / 2 + 6.5
        fits[name] = fit(part, w, h, t)
        if opts.get("header"):
            # Solder joints Ø 2 under the header row, pin tails 2 mm long.
            joints = box(2.2, h - 1.0, 2.0, (w / 2 - 1.27, 0, SEAT - 1.0))
            fits[name]["header_joints_in_holder_mm3"] = round(overlap(part, joints), 4)
        if opts.get("edge_only"):
            # Underside parts up to 2 mm high anywhere 0.5 mm inside the edge.
            under = box(w - 1.0, h - 1.0, 2.0, (0, 0, SEAT - 1.0))
            fits[name]["underside_parts_in_holder_mm3"] = round(overlap(part, under), 4)
    strips = a.out / "Nietsockel"
    strips.mkdir(exist_ok=True)
    rivet_fit = {}
    for name, pegx in PEGS.items():
        strip = rivet_strip(pegx)
        parts[f"Nietsockel/{name}"] = export(strip, strips / f"Nietsockel_{name}.stl")
        held = {"Mikrofon": mic, "SPS30": base}.get(name) or holder(*BOARDS[name][:3], **BOARDS[name][3])
        pins = fuse(*(push_rivet().translate((x, 0, 6.4)) for x in (-pegx, pegx)))
        rivet_fit[name] = {
            "holder_on_strip_mm3": round(overlap(held.translate((0, 0, 6.4)), strip), 4),
            "rivets_in_ears_and_strip_mm3": round(overlap(pins, strip) + overlap(pins, held.translate((0, 0, 6.4))), 3),
        }
    report = {
        "parts": parts,
        "pcb_fit": fits,
        "collisions_mm3": {
            "ltr_in_rails": round(overlap(rails, seated) + overlap(rails, ltr_board), 4),
            "sps_base": overlap(base, sps),
            "sps_clips": sum(overlap(c, sps) for c in clips),
            "sps_clip_in_base": sum(overlap(c, base) for c in clips),
        },
        "sps_holds_when_lifted_0p8_mm3": {
            "sensor": sum(overlap(c, sps.translate((0, 0, 0.8))) for c in clips),
            "clip_in_base": overlap(clips[0].translate((0, 0, 0.8)), base),
        },
        "rivet_strips": rivet_fit,
        "rak_reference_in_holder_mm3": round(overlap(
            holder(*BOARDS["RAK"][:3], **BOARDS["RAK"][3]),
            load(a.r7 / "references/RAK_BASE.step").rotate((0, 0, 0), (0, 0, 1), 90).translate((0, 0, SEAT))), 4),
        "rak_headers_in_holder_mm3": round(overlap(holder(*BOARDS["RAK"][:3], **BOARDS["RAK"][3]), rak_headers()), 4),
        "ltr_insertion_path_mm3": round(path, 4),
        "ltr_latch_holds_mm3": round(overlap(rails, seated.translate((-0.4, 0, 0))), 3),
        "ltr_latch_engagement_mm": 1.6,
        "rivet": rivet_check,
        "mesh": mesh_check,
        "gland": gland_check,
        "tpu_in_wall_mm3": {
            "quartz_stack_in_wall": round(overlap(stack, qw), 4),
            # The ring's thread phase is 180 degrees from the boss's.
            "ring_at_stop_in_wall": round(overlap(qring, qw), 4),
            "ring_one_turn_out_in_wall": round(overlap(qring.translate((0, 0, PITCH)), qw), 4),
            "ring_wrong_phase_collides": round(overlap(quartz_ring().translate((0, 0, RING_Z)), qw), 2),
            "gasket_squeeze_at_stop_mm3": round(overlap(qring, stack), 2),
            "ring_on_glass_mm3": round(overlap(qring, cyl(GLASS_R, GLASS_T, (0, 0, GLASS_FLOOR + GASKET_T))), 4),
            "gasket_squeeze_at_stop_mm": SQUEEZE,
        },
    }
    report["ltr_in_quartz_ring"] = ltr_ring_check(qw)
    (a.out / "checks.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
