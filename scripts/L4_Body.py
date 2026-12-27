"""L4 Body, Lighting, Glass, Wheels, Rear_axle, Interior: check against photos of the car (2026-12-20).

Run by Photos_L4.apply() after the other adjustments. Finds objects by name, skips missing ones.
Results and reasons: status/L4_Body.md. Cameras of the outdoor photos 00, 04, 05, 07 are computed by
`verify.py pose` from body points (hubcap centres, tyre tops, door handles, mirror), error 10-30 px.
Points from the photos: cameras/verification/Body/plane.py (ray-plane intersection) and `verify.py tri`.

The body around the engine bay (towers, wings, end panel, scuttle) is not changed: it is the camera reference.

1. Transverse roof bars: front one 41 cm rearwards, rear one 15 cm rearwards, length 1.06 -> 1.30 m (photos 00, 04, 06).
2. Hubcaps 8 % larger (diameter 0.368 -> 0.40 m; ratio to the tyre from photo 04).
3. Filler flap and neck bowl: centre from (-2.95, 0.78) to (-2.68, 0.975), flap 0.22 x 0.185 m (photos 00, 07).
4. Towbar: ball to (-3.89, 0, 0.51) (triangulated from photos 05 and 07), neck rebuilt.
"""
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

DATE = "2026-12-20"
PH = {
    0: "IMG_20261220_121035348_HDR.jpg", 1: "IMG_20261220_121042454_HDR.jpg", 4: "IMG_20261220_121101195_HDR.jpg",
    5: "IMG_20261220_121108573_HDR.jpg", 6: "IMG_20261220_121115698_HDR.jpg", 7: "IMG_20261220_121122065.jpg",
    32: "IMG_20261220_121328688.jpg", 33: "IMG_20261220_121331008_HDR.jpg", 35: "IMG_20261220_121336570_HDR.jpg",
    37: "IMG_20261220_121351646_HDR.jpg", 38: "IMG_20261220_121402369_HDR.jpg", 39: "IMG_20261220_121408789_HDR.jpg",
}


def src(*ids):
    return "photo " + ", ".join(f"photos/{PH[i]}" for i in ids) + f" ({DATE})"


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def mark(o, source, what):
    o["level"] = 4
    o["source"] = source
    o["Photo_L4"] = what


def transform(o, M):
    o.matrix_world = M @ o.matrix_world


def scale_about(center, sx, sy, sz):
    C = Matrix.Translation(Vector(center))
    S = Matrix.Diagonal((sx, sy, sz, 1.0))
    return C @ S @ C.inverted()


# ------------------------------------------------------------------ 1. roof cross bars
BAR_X = {1: -1.96, 2: -2.60}   # tower centres: photo 04 (y=+0.52) -1.94 / -2.62, photo 00 (y=-0.52) -1.99 / -2.57
BAR_LEN = 1.30                  # photo 06: bar 745 px vs towers on the rails 595 px apart (rails 1.04 m)


def roof_bars():
    s = src(0, 4, 6)
    for i, x in BAR_X.items():
        bar = bpy.data.objects.get(f"Cross_rod_{i}")
        if not bar:
            continue
        lo, hi = bbox(bar)
        cx = (lo.x + hi.x) / 2
        dx = x - cx
        T = Matrix.Translation((dx, 0, 0))
        k = BAR_LEN / (hi.y - lo.y)
        transform(bar, T @ scale_about((cx, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2), 1.0, k, 1.0))
        mark(bar, s, f"roof cross bar moved {dx * 100:+.0f} cm in X (centre x {x:.2f}), length {hi.y - lo.y:.2f} "
                     f"-> {BAR_LEN:.2f} m; feet on the rails triangulated from photos 00 and 04 (+-5 cm)")
        for side in ("L", "R"):
            f = bpy.data.objects.get(f"Cross_rod_{i}_foot_{side}")
            if f:
                transform(f, T)
                mark(f, s, f"roof cross bar foot moved {dx * 100:+.0f} cm in X together with the bar")


# ------------------------------------------------------------------ 2. hubcaps
HUBCAP_D = 0.40   # photo 04: hubcap radius / tyre radius = 196/309 (front), 189/287 (rear) -> 0.634-0.66 x 0.622 m


def hubcaps():
    for w in ("FL", "FR", "RL", "RR"):
        o = bpy.data.objects.get(f"Hubcap_{w}")
        if not o:
            continue
        lo, hi = bbox(o)
        d0 = hi.z - lo.z
        k = HUBCAP_D / d0
        transform(o, scale_about((lo + hi) / 2, k, 1.0, k))
        mark(o, src(4, 0), f"hubcap enlarged from diameter {d0:.3f} to {HUBCAP_D:.2f} m (ratio to the tyre from "
                           "photo 04); R15 tyre confirmed by the sidewall lettering (photo 04), width and profile "
                           "illegible")


# ------------------------------------------------------------------ 3. fuel flap
FLAP_C = (-2.68, 0.975)     # x, z: photo 00 (-2.654, 0.973), photo 07 (-2.70, 0.98), plane y = -0.871
FLAP_SIZE = (0.22, 0.185)   # photo 00: 0.23 x 0.19, photo 07: 0.21 x 0.18


def fuel_flap():
    d = bpy.data.objects.get("Flap_tank")
    if not d:
        return
    lo, hi = bbox(d)
    c0 = (lo + hi) / 2
    sx, sz = FLAP_SIZE[0] / (hi.x - lo.x), FLAP_SIZE[1] / (hi.z - lo.z)
    T = Matrix.Translation((FLAP_C[0] - c0.x, 0, FLAP_C[1] - c0.z))
    M = T @ scale_about(c0, sx, 1.0, sz)
    s = src(0, 7)
    for n in ("Flap_tank", "Cup_filler_neck"):
        o = bpy.data.objects.get(n)
        if o:
            transform(o, M)
            mark(o, s, "filler flap (with LPG sticker) above the rear wheel just behind the rear door: centre "
                       f"moved {(FLAP_C[0] - c0.x) * 100:+.0f} cm in X and {(FLAP_C[1] - c0.z) * 100:+.0f} cm in "
                       f"Z, size {FLAP_SIZE[0]:.2f} x {FLAP_SIZE[1]:.2f} m (+-3 cm)")


# ------------------------------------------------------------------ 4. tow hitch
BALL = (-3.89, 0.0, 0.51)   # tri 05:2644,1974 07:941,2074 -> (-3.906, -0.046, 0.52), ray miss 2 cm; poses +-6 cm


def tow_hitch():
    b = bpy.data.objects.get("Tow_bar_ball")
    if not b:
        return
    lo, hi = bbox(b)
    c0 = (lo + hi) / 2
    transform(b, Matrix.Translation(Vector(BALL) - c0))
    s = src(5, 7, 6)
    mark(b, s, f"ball moved {(BALL[0] - c0.x) * 100:+.0f} cm in X and {(BALL[2] - c0.z) * 100:+.0f} cm in Z "
               "(triangulated from photos 05 and 07, +-6 cm)")
    old = bpy.data.objects.get("Tow_bar_neck")
    col = old.users_collection[0] if old else bpy.data.collections["Body"]
    mat = old.data.materials[0] if old and old.data.materials else None
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    k = c.tube("Tow_bar_neck", [(-3.62, 0.0, 0.335), (-3.76, 0.0, 0.345), (-3.86, 0.0, 0.40),
                                      (BALL[0], 0.0, BALL[2] - 0.03)], 0.014, col, mat)
    c.tag(k, "Body", 4, s, "towbar neck from the crossbeam under the bumper to the ball; shape estimated")
    mark(k, s, "neck rebuilt to the ball in its new position (end at the crossbeam unchanged)")


# ------------------------------------------------------------------ notes (no change)
NOTES = {
    "Headlamp_L": (src(32, 33, 35), "housing depth confirmed: posts on top of the housing triangulated (0.39, "
                                     "0.59, 0.81) and (0.42, 0.55, 0.81), bracket bolt on the end panel (0.37, "
                                     "0.53, 0.83); rear end x 0.37-0.38 fits (+-2 cm), 8 cm from the battery (x "
                                     "0.30). The housing has a moulded original marking (not TYC). The inner rear "
                                     "part of the housing is in reality about 6-8 cm wider towards the centre "
                                     "line (y 0.53-0.55), not changed: it lies under the body end panel (camera "
                                     "reference)."),
    "Headlamp_R": (src(37, 33), "REPLACEMENT TYC: label TYC H4, E4 24082, 20-E611 R (R = right) on top of the "
                                 "right headlamp housing (photo 33 on the left by the expansion tank, detail "
                                 "photo 37). Position mirrors the left one (+-3 cm)."),
    "Instrument_cluster": (src(38, 39), "three dials: rev counter on the left, speedometer 0-210 km/h in the "
                                      "middle, LCD with fuel gauge on the right; neither position nor size can be "
                                      "determined from the photos without a camera and scale"),
}


def notes():
    for n, (s, t) in NOTES.items():
        o = bpy.data.objects.get(n)
        if o:
            # Photos_L4.notes() rewrites Photo_L4 of Headlamp_R after the L4 modules: keep our finding separately
            o["Photo_L4_body"] = t
            o["Photo_L4_body_source"] = s
            o["Photo_L4"] = t


def apply():
    roof_bars()
    hubcaps()
    fuel_flap()
    tow_hitch()
    notes()
    print("L4_Body done")


if __name__ == "__main__":
    apply()
