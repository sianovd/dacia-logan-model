"""Level 0: the whole Dacia Logan MCV II estate as coarse blocks, one collection per system.

Run:  blender -b --factory-startup --python scripts/L0_rough.py
Out:  parts/L0_rough.blend, renders/L0_rough.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
SRC = "L0 estimate from the overall Logan II dimensions (reference/whole.csv)"

c.reset_scene()
cols = {name: c.collection(name) for name in c.SYSTEMS}
mats = {name: c.material(name) for name in c.SYSTEMS}


def put(obj, system, note="", faults=""):
    c.tag(obj, system, 0, SRC, note, faults)
    return obj


def box(name, system, center, size, note="", faults="", bevel=0.0):
    return put(c.box(name, center, size, cols[system], mats[system], bevel=bevel), system, note, faults)


def extruded_profile(name, pts, half_width, col, mat):
    """Side profile (x, z) extruded symmetrically across Y."""
    bm = bmesh.new()
    left = [bm.verts.new((x, half_width, z)) for x, z in pts]
    right = [bm.verts.new((x, -half_width, z)) for x, z in pts]
    bm.faces.new(left)
    bm.faces.new(list(reversed(right)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((left[i], left[j], right[j], right[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return c.mesh_from_bmesh(name, bm, col, mat)


# --- Body: estate (MCV) = lower body + long greenhouse to the tailgate -------------------------
fx = c.FRONT_OVERHANG
rx = -(c.WHEELBASE + c.REAR_OVERHANG)
lower = [(fx, 0.25), (fx + 0.01, 0.55), (fx - 0.10, 0.78), (-0.55, 0.95),
         (-2.85, 1.00), (rx + 0.06, 1.02), (rx, 0.60), (rx + 0.05, 0.28)]
body = extruded_profile("Body_underside", lower, c.WIDTH / 2, cols["Body"], mats["Body"])
cabin = [(-0.55, 0.95), (-1.30, 1.47), (-2.45, c.HEIGHT), (-3.50, 1.47), (rx + 0.06, 1.02)]
greenhouse = extruded_profile("Body_cabin", cabin, 0.68, cols["Glass"], mats["Glass"])
for i, x in enumerate((0.0, -c.WHEELBASE)):
    cutter = c.cylinder(f"_arch{i}", (x, 0, c.WHEEL_RADIUS), c.WHEEL_RADIUS + 0.05,
                        c.WIDTH + 0.2, cols["Body"], axis="Y")
    mod = body.modifiers.new(f"Wheel_arch{i}", "BOOLEAN")
    mod.object = cutter
    mod.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter)
put(body, "Body", "single block without doors and panels")
put(greenhouse, "Glass", "cabin as a single transparent wedge")

# --- Wheels and brakes -----------------------------------------------------------------
for name, x, track in (("FL", 0.0, c.TRACK_FRONT), ("FR", 0.0, -c.TRACK_FRONT),
                       ("RL", -c.WHEELBASE, c.TRACK_REAR), ("RR", -c.WHEELBASE, -c.TRACK_REAR)):
    y = track / 2
    w = c.cylinder(f"Wheel_{name}", (x, y, c.WHEEL_RADIUS), c.WHEEL_RADIUS, c.TYRE_WIDTH,
                   cols["Wheels"], mats["Wheels"], axis="Y")
    put(w, "Wheels", "185/65 R15; cylinder without rim")
    br = c.cylinder(f"Brake_{name}", (x, y - (0.06 if y > 0 else -0.06), c.WHEEL_RADIUS),
                    0.13 if x == 0 else 0.11, 0.03, cols["Brakes"], mats["Brakes"], axis="Y")
    put(br, "Brakes", "front disc / rear drum as a cylinder")

# --- Powertrain: D4F 1.2 16V transverse, timing drive on the right (-Y), gearbox on the left (+Y) -------
box("Engine_block_head", "Engine", (0.30, -0.12, 0.55), (0.30, 0.44, 0.50),
    "D4F 1.2 16V as a block", bevel=0.02)
box("Gearbox", "Clutch_Gearbox", (0.22, 0.30, 0.45), (0.30, 0.32, 0.32),
    "JH3 5-speed to the left of the engine", bevel=0.02)
box("Radiator", "Cooling", (0.72, 0.0, 0.50), (0.04, 0.62, 0.40))
box("Air_filter", "Fuel_Intake", (0.30, -0.05, 0.88), (0.30, 0.40, 0.10),
    "filter box above the engine")
box("Fuel_tank", "Fuel_Intake", (-2.05, 0.0, 0.32), (0.45, 0.85, 0.22),
    "under the rear seats, 50 l (Powertrain to verify)", bevel=0.03)
lpg = c.cylinder("LPG_tank", (-3.20, 0.0, 0.42), 0.30, 0.24, cols["LPG"], mats["LPG"], axis="Z")
put(lpg, "LPG", "toroidal tank in place of the spare wheel in the boot")
box("LPG_reducer", "LPG", (0.45, -0.45, 0.70), (0.12, 0.10, 0.10), "vaporiser/reducer in the engine bay")
box("Ignition_coil", "Ignition", (0.30, -0.40, 0.85), (0.08, 0.10, 0.10),
    "coil pack on the head, leads to the spark plugs",
    "Moisture and cracked insulation: misfire under load, engine warning lamp, worse in the wet.")
box("ECU", "Engine_control", (0.35, 0.55, 0.70), (0.20, 0.05, 0.15), "engine control unit, position estimated")
box("Battery", "Electrics", (0.40, 0.55, 0.62), (0.24, 0.18, 0.19), "on the left in the engine bay")
path = [Vector(p) for p in ((0.50, -0.10, 0.45), (0.50, -0.05, 0.22), (0.10, 0.0, 0.18),
                            (-1.50, 0.05, 0.18), (-3.20, 0.30, 0.22), (-3.45, 0.40, 0.25))]
vy = c.tube("Exhaust_path", path, 0.025, cols["Exhaust"], mats["Exhaust"], smooth=False)
put(vy, "Exhaust", "route as a pipe")
for nm, x, ln, r in (("Catalyst", 0.05, 0.30, 0.07), ("Rear_silencer", -3.10, 0.45, 0.10)):
    y = 0.0 if x > 0 else 0.28
    put(c.cylinder(nm, (x, y, 0.20), r, ln, cols["Exhaust"], mats["Exhaust"], axis="X"), "Exhaust")

# --- Chassis -------------------------------------------------------------------
for s in (1, -1):
    st = c.cylinder(f"Damper_front_{'L' if s > 0 else 'R'}", (0.0, s * 0.62, 0.55), 0.05, 0.55,
                    cols["Front_axle"], mats["Front_axle"], axis="Z")
    put(st, "Front_axle", "McPherson as a cylinder")
box("Rear_axle_beam", "Rear_axle", (-2.45, 0.0, 0.28), (0.08, 1.25, 0.10),
    "torsion beam (trailing arms missing)")
box("Rack_steering", "Steering", (-0.12, 0.0, 0.42), (0.07, 0.80, 0.07), "rack-and-pinion steering with power "
                                                                       "assistance")

# --- Interior ------------------------------------------------------------------
for nm, y in (("Seat_driver", 0.38), ("Seat_passenger", -0.38)):
    box(nm, "Interior", (-1.50, y, 0.55), (0.50, 0.50, 0.12))
    box(nm + "_backrest", "Interior", (-1.75, y, 0.85), (0.10, 0.50, 0.60))
box("Rear_bench", "Interior", (-2.45, 0.0, 0.55), (0.48, 1.30, 0.12))
box("Dashboard", "Interior", (-0.75, 0.0, 0.88), (0.35, 1.40, 0.24))

# --- Lighting -----------------------------------------------------------------
for s in (1, -1):
    box(f"Headlamp_{'L' if s > 0 else 'R'}", "Lighting", (fx - 0.07, s * 0.58, 0.68), (0.12, 0.40, 0.14))
    box(f"Rear_light_{'L' if s > 0 else 'R'}", "Lighting", (rx + 0.05, s * 0.62, 0.88), (0.08, 0.30, 0.14))

c.save(os.path.join(ROOT, "parts", "L0_rough.blend"))
c.preview(os.path.join(ROOT, "renders", "L0_rough.png"))
print("L0 OK", len(bpy.data.objects), "objects")
