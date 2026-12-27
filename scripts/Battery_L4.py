"""Exact model of the car's battery: Bosch S5 A08 (AGM, 12 V 70 Ah 760 A EN, Bosch 0 092 S5A 080, DIN 570 901 076).

Sources (2026-12-20):
- 278 x 175 x 190 mm (height with poles), 20.1 kg, "reverse" polarity (= layout 0, plus on the right when the poles
  face you): https://www.21vek.by/car_batteries/s5092s5a080_bosch.html ; 278x175x190 also galaxus/digitec listings.
- Layout on the car, lid design (two labels BOSCH / S5 A08, handles, red plus cover, poles on the rear long edge):
  the photos photos/IMG_20261220_121205514_HDR.jpg, 121328688.jpg (32), 121331008_HDR.jpg (33).
- Pole positions, lid split height, ledge size: EN L3 box drawings, estimated (not from Bosch).

Battery frame: length along the car's Y axis, poles on the rear long edge (toward the bulkhead), plus at the -Y end
(engine side), minus at the +Y end. build() places it by the centre of its top and the yaw about Z.
"""
import math

import bpy
from mathutils import Matrix, Vector

import common as c

L, W, H_BOX, H_ALL = 0.278, 0.175, 0.175, 0.190
LID_SPLIT = 0.160           # case / lid joint
LEDGE = (0.010, 0.008)      # B13 base ledge on the long sides: height, outstand
POLE_U, POLE_W = 0.100, 0.0665   # pole centres from the middle (along, toward rear); along: photo 32 (minus ~50 mm from the end)
SRC = ("Bosch S5 A08 0 092 S5A 080: 278 x 175 x 190 mm, 20.1 kg, reverse polarity (plus on the right) - 21vek.by; "
       "layout on the car from photos/IMG_20261220_121328688.jpg and 121331008_HDR.jpg (2026-12-20)")

OLD = ("Battery", "Terminal_plus", "Terminal_minus", "Terminal_plus_nut", "Terminal_minus_nut", "Cover_terminal_plus")


def _mat(name, rgba, metallic=0.0):
    return c.material(name, rgba, metallic)


def build(top_center, yaw_deg=0.0):
    col = bpy.data.collections["Electrics"]
    old_props = {}
    b = bpy.data.objects.get("Battery")
    if b:
        old_props = {k: b[k] for k in b.keys() if k == "faults"}
    for n in OLD:
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)

    grey = _mat("Battery_plastic", (0.70, 0.72, 0.74, 1))
    lid_grey = _mat("Battery_lids", (0.78, 0.80, 0.82, 1))
    black = _mat("Battery_label", (0.06, 0.06, 0.07, 1))
    white = _mat("Battery_label_white", (0.92, 0.92, 0.90, 1))
    lead = _mat("Battery_lead", (0.55, 0.55, 0.57, 1), 0.6)
    red = _mat("Battery_cover_plus", (0.80, 0.08, 0.08, 1))
    clamp = _mat("Battery_terminal", (0.62, 0.58, 0.45, 1), 0.7)

    tc = Vector(top_center)
    z0 = tc.z - H_BOX
    M = Matrix.Translation((tc.x, tc.y, z0)) @ Matrix.Rotation(math.radians(yaw_deg), 4, "Z")
    made = []

    def B(name, cu, cw, cz, su, sw, sz, mat, bevel=0.0):
        # u along the length (car Y), w across (car X, + toward the front), z up from the battery bottom
        o = c.box(name, (cw, cu, cz), (sw, su, sz), col, mat, bevel)
        made.append(o)
        return o

    def C(name, cu, cw, z_a, z_b, r, mat, seg=32):
        o = c.cylinder(name, (cw, cu, (z_a + z_b) / 2), r, z_b - z_a, col, mat, axis="Z", segments=seg)
        made.append(o)
        return o

    # case and lid
    B("Battery", 0, 0, LID_SPLIT / 2, L, W, LID_SPLIT, grey, 0.003)
    for i, (lo_w, hi_w) in enumerate(((-W / 2 + 0.042, W / 2), (-W / 2, -W / 2 + 0.042))):
        if i == 0:
            B("Battery_lids", 0, (lo_w + hi_w) / 2, (LID_SPLIT + H_BOX) / 2, L, hi_w - lo_w, H_BOX - LID_SPLIT, lid_grey, 0.002)
        else:   # rear strip between the pole pockets
            B("Battery_lids_rear", 0, (lo_w + hi_w) / 2, (LID_SPLIT + H_BOX) / 2, L - 2 * 0.052, hi_w - lo_w,
              H_BOX - LID_SPLIT, lid_grey, 0.002)
    for s in (-1, 1):   # B13 ledges along both long sides
        B(f"Battery_strip_{'rear' if s < 0 else 'front'}", 0, s * (W / 2 + LEDGE[1] / 2), LEDGE[0] / 2,
          L, LEDGE[1], LEDGE[0], grey)
    # labels on the lid (front part): BOSCH on the -Y half, S5 A08 on the +Y half; white stickers at the rear
    B("Battery_label_BOSCH", -0.070, 0.012, H_BOX + 0.0005, 0.120, 0.110, 0.001, black)
    B("Battery_label_S5A08", 0.070, 0.012, H_BOX + 0.0005, 0.120, 0.110, 0.001, black)
    B("Battery_label_warnings", 0.0, -0.060, H_BOX + 0.0005, 0.140, 0.030, 0.001, white)
    # handle lying on the front edge, with two pivots
    for s in (-1, 1):
        C(f"Battery_pin_grab_handle_{1 if s < 0 else 2}", s * 0.050, W / 2 - 0.012, H_BOX, H_BOX + 0.006, 0.008, lid_grey)
    B("Battery_grab_handle", 0, W / 2 - 0.006, H_BOX + 0.004, 0.110, 0.010, 0.006, lid_grey, 0.002)
    # poles in the rear corner pockets (EN conical: plus 19.5 mm, minus 17.9 mm at the base)
    pw = -POLE_W
    for name, u, r in (("Battery_terminal_plus", -POLE_U, 0.0097), ("Battery_terminal_minus", POLE_U, 0.0090)):
        C(name + "_foot", u, pw, LID_SPLIT, LID_SPLIT + 0.004, 0.016, lid_grey)
        C(name, u, pw, LID_SPLIT + 0.004, H_ALL - 0.002, r, lead)
    # clamps, nuts, red cover
    for name, u in (("Terminal_plus", -POLE_U), ("Terminal_minus", POLE_U)):
        B(name, u, pw, H_ALL - 0.012, 0.030, 0.026, 0.014, clamp)
        B(name + "_nut", u, pw - 0.018, H_ALL - 0.010, 0.010, 0.010, 0.010, clamp)
    B("Cover_terminal_plus", -POLE_U + 0.004, pw - 0.006, H_ALL - 0.006, 0.050, 0.058, 0.034, red, 0.004)

    for o in made:
        o.matrix_world = M @ o.matrix_world
        o["system"] = "Electrics"
        o["level"] = 4
        o["source"] = SRC
    bb = bpy.data.objects["Battery"]
    bb["note"] = ("Bosch S5 A08 AGM 12 V 70 Ah 760 A, 278 x 175 x 190 mm, 20.1 kg. Lies with its long side across "
                  "the car, poles on the rear edge (towards the bulkhead), plus with a red cap on the engine "
                  "side. Position from triangulation of 8 photos (cameras/ba.json).")
    bb["faults"] = old_props.get("faults", (
        "AGM battery: with weak starting, measure the resting voltage (12.6 V full, below 12.2 V discharged). "
        "Charge only with a charger that has an AGM mode (max 14.7 V). Terminals: plus 10 mm spanner, minus 10 "
        "mm; disconnect minus first."))
    return made
