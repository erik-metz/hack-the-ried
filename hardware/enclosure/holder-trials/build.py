"""Support-free holder trials for SPS30, IN43434 and LTR390.

Replaces the R7 catches, whose flat noses and fused spring arms do not print
or flex. Reads the released R7 STEP files; writes STLs in printing pose.
"""

import argparse
import json
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
from shapely.affinity import affine_transform
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v7"))
from build import box, clip_holder, cone, cyl, extrude_xz, fuse, ltr_local, rr  # noqa: E402

ARM = 1.3  # spring arm thickness
GAP = 0.75  # free travel outside the arm


def load(path):
    return cq.importers.importStep(str(path)).val()


def overlap(a, b):
    return sum(x.intersect(y).Volume() for x in a.Solids() for y in b.Solids())


def renew_catches(tray, w, h, t):
    """Thicker, really free arms with 45-degree nose undersides."""
    front, root = 2.4 + t, -h / 2 - 5
    inner, outer = w / 2 + 0.25, w / 2 + 0.25 + ARM
    for sign in (-1, 1):
        # Remove the old arm and its nose, then keep the travel gap open.
        tray = tray.cut(
            box(GAP + ARM + 0.6, h / 2 + 8, 12,
                (sign * (w / 2 - 0.35 + (GAP + ARM + 0.6) / 2), -h / 4 + 1, 5))
        ).cut(
            # Thin remains of the old side ledge; the board rests on the others.
            box(1.2, h / 2 + 8, 3, (sign * (w / 2 - 0.3), -h / 4 + 1, 3.1))
        ).cut(box(2.4, 6, 4, (sign * (w / 2 + 0.2), 0, front + 2.05)))
        arm = box(ARM, 2 - root, front - 0.2,
                  (sign * (inner + outer) / 2, (root + 2) / 2, (front - 0.2) / 2))
        nose = [
            (outer, front - 0.3), (inner, front - 0.3), (inner, front - 0.2),
            (w / 2 - 0.45, front + 0.5), (w / 2 - 0.45, front + 0.6),
            (w / 2 + 0.15, front + 1.2), (outer, front + 1.2),
        ]
        tray = fuse(tray, arm, extrude_xz([(sign * x, z) for x, z in nose], 4))
    return tray


def microphone():
    tray, _ = clip_holder(13, 13, 1.8, round_board=True)
    for x in (-12, 12):
        tray = tray.cut(cone(2.4, 1.6, 0.8).translate((x, 0, 0)))
    return renew_catches(tray, 13, 13, 1.8)


def ltr_rails():
    """R7 cassette rails on a plate, printed upright on the end stop."""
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
    # The catch becomes a short bridge between the plate and this rib.
    parts += [
        box(1.1, 2.3, 4.8, (1.05, -15.15, 0.4)),
        box(15.6, 3.3, 1.2, (8.3, -15.65, 3.4)),
        box(15.6, 3.3, 0.6, (8.3, -15.65, -2.2)),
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
        base = base.cut(cyl(1.6, 4, (sx * 24.1, 0, -1)))
        base = base.cut(cone(1.6, 2.4, 0.8, 0.8).translate((sx * 24.1, 0, 0)))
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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("r7", type=Path, help="released R7 package")
    ap.add_argument("out", type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    sps = load(a.r7 / "references/SPS30.step").translate((0, 0, 2.4))
    mic_ref = load(a.r7 / "references/IN43434.step").translate((0, 0, 4.2))
    ltr_ref = ltr_local(load(a.r7 / "parts/ref_LTR390.step"))
    mic = microphone()
    ltr = renew_catches(ltr_local(load(a.r7 / "parts/tray_LTR390.step")), 18.4, 14, 2.5)
    rails, base, clip = ltr_rails(), sps_base(), sps_clip()
    clips = [clip.translate((0, y, 0)) for y in (-10, 10)]
    clips += [c.rotate((0, 0, 0), (0, 0, 1), 180) for c in clips]
    lifted = lambda ref: ref.translate((0, 0, 0.8))  # noqa: E731
    # Slide-in path; the latch region flexes and is therefore left out.
    stiff = ltr.cut(box(60, 30, 20, (0, -29, 0)))
    path = max(
        overlap(rails, part.translate((-float(d), 0, 0)))
        for d in np.arange(0, 36.1, 1)
        for part in (stiff, ltr_ref)
    )
    report = {
        "parts": {
            "Mikrofon_Halter": export(mic, a.out / "Mikrofon_Halter.stl"),
            "LTR_Kassette": export(ltr, a.out / "LTR_Kassette.stl"),
            "LTR_Fuehrung": export(rails, a.out / "LTR_Fuehrung.stl", ((0, 1, 0), 90)),
            "SPS30_Grundplatte": export(base, a.out / "SPS30_Grundplatte.stl"),
            "SPS30_Clip": export(clip, a.out / "SPS30_Clips_4x.stl", ((1, 0, 0), 90), 4),
        },
        "collisions_mm3": {
            "mic": overlap(mic, mic_ref),
            "ltr": overlap(ltr, ltr_ref),
            "ltr_in_rails": overlap(rails, ltr) + overlap(rails, ltr_ref),
            "sps_base": overlap(base, sps),
            "sps_clips": sum(overlap(c, sps) for c in clips),
            "sps_clip_in_base": sum(overlap(c, base) for c in clips),
        },
        "holds_when_lifted_0p8_mm3": {
            "mic": overlap(mic, lifted(mic_ref)),
            "ltr": overlap(ltr, lifted(ltr_ref)),
            "sps": sum(overlap(c, lifted(sps)) for c in clips),
            "sps_clip_in_base": overlap(clips[0].translate((0, 0, 0.8)), base),
        },
        "ltr_insertion_path_mm3": path,
        "ltr_latch_holds_mm3": overlap(rails, ltr.translate((-1, 0, 0))),
    }
    (a.out / "checks.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
