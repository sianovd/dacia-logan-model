"""Level 1: body, glass, lighting and interior of the Dacia Logan MCV II estate (K52), split into main parts.

Systems built here: Body, Glass, Lighting, Interior (collection names from
common.SYSTEMS, owner list common.GROUPS["Body"]). Every other system stays with its
own group's file.

Run:  blender -b --factory-startup --python scripts/Body_L1.py
Out:  parts/Body_L1.blend, renders/Body_L1*.png

Outline and positions are estimates from the overall dimensions in common.py (MCV: length
4.494, rear overhang 1.042, roof 1.519 / 1.550 with roof bars) and the Logan MCV II estate
shape from photos; no drawing was used (status/Body.md). Interface points from
INTERFACES.md are honoured: firewall front face X -0.58, accelerator pedal near
(-0.95, 0.30, 0.40), OBD socket at the estimate (-1.00, 0.62, 0.55), spare wheel well
round the LPG tank centre (-3.20, 0, 0.36).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
SRC = "L1 estimate from the overall dimensions of the Logan MCV II (common.py) and the estate shape from photos, no drawing"
SIDES = ((1, "L"), (-1, "R"))   # L = +Y (driver's side, the car is LHD), R = -Y

c.reset_scene()
GROUP = ("Body", "Glass", "Lighting", "Interior")
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}

FX = c.FRONT_OVERHANG                       # front end
RX = -(c.WHEELBASE + c.REAR_OVERHANG)       # rear end
REAR_AXLE = -c.WHEELBASE
ARCH_R = c.WHEEL_RADIUS + 0.06
HW = c.WIDTH / 2
FIREWALL_X = -0.58                          # INTERFACES.md: front face of the bulkhead


# --- bmesh building blocks ---------------------------------------------------
def add_plate(bm, pts, t, n=None):
    """Flat n-gon from 3D points, thickened by t along its normal (or along n)."""
    pts = [Vector(p) for p in pts]
    if n is None:
        n = Vector((0, 0, 0))
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            n += Vector(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
    n = Vector(n).normalized() * t
    a = [bm.verts.new(p) for p in pts]
    b = [bm.verts.new(p + n) for p in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], a[j], b[j], b[i]))


def add_prism(bm, pts_xz, y0, y1):
    """Side profile (x, z) extruded from y0 to y1."""
    add_plate(bm, [(x, y0, z) for x, z in pts_xz], y1 - y0, (0, 1, 0))


def add_box(bm, center, size, tilt_deg=0.0):
    m = (Matrix.Translation(center) @ Matrix.Rotation(math.radians(tilt_deg), 4, "Y")
         @ Matrix.Diagonal((*size, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_rod(bm, p0, p1, r, segments=16):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    m = Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r, radius2=r,
                          depth=d.length, matrix=m)


def add_torus(bm, centre, normal, R, r, seg=32, seg2=8):
    q = Vector(normal).to_track_quat("Z", "Y")
    rows = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rows.append([bm.verts.new(Vector(centre) + q @ Vector((
            (R + r * math.cos(2 * math.pi * j / seg2)) * math.cos(a),
            (R + r * math.cos(2 * math.pi * j / seg2)) * math.sin(a),
            r * math.sin(2 * math.pi * j / seg2)))) for j in range(seg2)])
    for i in range(seg):
        for j in range(seg2):
            i2, j2 = (i + 1) % seg, (j + 1) % seg2
            bm.faces.new((rows[i][j], rows[i2][j], rows[i2][j2], rows[i][j2]))


def part(name, system, builder, note="", faults="", source=SRC, level=1):
    bm = bmesh.new()
    builder(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mats[system])
    c.tag(obj, system, level, source, note, faults)
    return obj


def cut_arch(obj, x):
    cutter = c.cylinder("_wheel_arch", (x, 0, c.WHEEL_RADIUS), ARCH_R, c.WIDTH + 0.4,
                        cols["Body"], axis="Y", segments=48)
    mod = obj.modifiers.new("Wheel_arch", "BOOLEAN")
    mod.object = cutter
    mod.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter)


# =============================================================================
# BODY
# =============================================================================
# Side-view key points (x, z), all estimates: bumper nose FX at z 0.45, bonnet 0.70/0.84 ->
# -0.58/1.00, windscreen -0.68/1.00 -> -1.48/1.47, roof peak 1.519 at -2.0, nearly flat to the
# tailgate hinge -3.46/1.48, tailgate down to the load sill RX+0.05/0.64, beltline 0.98..1.07,
# sills 0.20..0.31.
WELL_X = -3.20                              # INTERFACES.md: spare-wheel well centre
WATER = ("Water in the cabin: look for a blocked scuttle channel drain under the windscreen, leaking door seals "
         "and membrane under the door trim; harnesses and connectors run under the carpet.")

part("Floor_front", "Body",
     lambda bm: add_box(bm, ((-0.80 - 1.95) / 2, 0, 0.185), (1.15, 1.56, 0.03)),
     "front floor from the foot of the bulkhead to the step under the rear seats (X -1.95)",
     "Rust under the carpets at the sills; wet carpet = a leak (windscreen, scuttle channel, doors). " + WATER)
part("Floor_rear", "Body",
     lambda bm: (add_box(bm, (-1.95, 0, 0.32), (0.03, 1.56, 0.27)),
                 add_box(bm, (-2.12, 0, 0.455), (0.34, 1.56, 0.03)),
                 add_box(bm, (-2.52, 0, 0.455), (0.46, 1.24, 0.03))),   # narrower between the rear wheels
     "step and raised floor under the rear bench above the fuel tank and rear axle",
     "Rust around the tank mountings and handbrake cables.")
part("Floor_boot", "Body",
     lambda bm: (add_box(bm, (-2.83, 0, 0.50), (0.26, 1.24, 0.03)),       # between the rear wheels
                 add_box(bm, ((-2.96 + RX + 0.06) / 2, 0, 0.50), (-2.96 - RX - 0.06, 1.40, 0.03))),
     "estate luggage compartment floor from the rear bench to the rear end panel (without the well, which is "
     "separate)",
     "Wet carpet in the boot: tailgate seal or rear lamps.")
part("Well_spare_wheel", "Body",
     lambda bm: (add_rod(bm, (WELL_X, 0, 0.215), (WELL_X, 0, 0.23), 0.34, 32),
                 add_rod(bm, (WELL_X, 0, 0.23), (WELL_X, 0, 0.50), 0.355, 32)),
     "spare-wheel well in the middle of the boot floor (INTERFACES.md: centre -3.20/0, inner diameter 0.71, "
     "bottom Z 0.23); on the LPG version the toroidal LPG tank lies in it (Powertrain, centre -3.20/0/0.36)",
     "Water in the well (leaking tailgate seal, rear lamps, rubber plugs in the floor) – rust of the well bottom "
     "and corrosion of the LPG tank multivalve and its connectors.")
part("Tunnel", "Body",
     lambda bm: add_prism(bm, [(-0.70, 0.20), (-1.95, 0.20), (-1.95, 0.34), (-0.70, 0.40)], -0.14, 0.14),
     "centre tunnel above the exhaust and gearchange cables",
     "Rust and burn-through above the catalytic converter.")
part("Wall_engine_bay", "Body",
     lambda bm: add_box(bm, (FIREWALL_X - 0.01, 0, 0.58), (0.02, 1.40, 0.76)),
     "engine/cabin bulkhead, front face X -0.58 (INTERFACES.md)",
     "Leaking wiring and clutch cable grommets – water and noise in the cabin.")
part("Scuttle_water_channel", "Body",
     lambda bm: add_box(bm, (-0.65, 0, 0.95), (0.14, 1.40, 0.06)),
     "scuttle channel under the windscreen, drains at the ends",
     "Drain blocked by leaves: water overflows into the heater intake and into the cabin, drips onto connectors "
     "and fuses. " + WATER)
for s, sd in SIDES:
    part(f"Side_member_front_{sd}", "Body",
         lambda bm, s=s: add_box(bm, (0.0, s * 0.50, 0.30), (1.40, 0.10, 0.12)),
         "front longitudinal member (estimate)", "Rust, deformation after an impact.")
    part(f"Tower_damper_front_{sd}", "Body",
         lambda bm, s=s: add_rod(bm, (0.0, s * 0.57, 0.62), (0.0, s * 0.57, 0.82), 0.10, 24),
         "front damper turret (estimate)", "Rust around the top mount.")
    part(f"Inner_wing_{sd}", "Body",
         lambda bm, s=s: add_box(bm, (0.05, s * 0.68, 0.72), (1.10, 0.02, 0.16)),
         "engine bay inner wing (estimate)")
    part(f"Sill_{sd}", "Body",
         lambda bm, s=s: add_box(bm, (-1.33, s * (HW - 0.05), 0.255), (1.80, 0.10, 0.11)),
         "sill between the wheel arches", "Sill rust from inside and at the jacking points.")
    part(f"Wheel_arch_rear_inner_{sd}", "Body",
         lambda bm, s=s: add_box(bm, (REAR_AXLE, s * 0.632, 0.58), (0.78, 0.014, 0.27)),
         "inner rear wheel arch", "Rust at the joint of the inner and outer wheel arch; leaks into the boot.")

roof = [(-1.48, 1.47), (-2.00, c.HEIGHT), (-3.10, 1.505), (-3.46, 1.48)]
part("Roof", "Body",
     lambda bm: add_prism(bm, roof + [(x, z - 0.02) for x, z in reversed(roof)], -0.62, 0.62),
     "estate roof, almost flat up to the tailgate hinges", "Rust around the aerial, leaking aerial or roof bar "
                                                            "feet = water on the headlining.")
for s, sd in SIDES:
    part(f"Roof_carrier_{sd}", "Body",
         lambda bm, s=s: (add_box(bm, (-2.49, s * 0.50, c.HEIGHT_RAILS - 0.015), (1.50, 0.03, 0.03)),
                          add_box(bm, (-1.70, s * 0.50, 1.51), (0.12, 0.03, 0.05)),
                          add_box(bm, (-3.30, s * 0.50, 1.505), (0.12, 0.03, 0.06))),
         "longitudinal roof bar, top edge Z 1.550 (handbook: height with roof bars); whether the car has them is "
         "not verified",
         "Loose feet – water on the headlining, whistling.")
for s, sd in SIDES:
    yb = s * 0.74
    part(f"Pillar_A_{sd}", "Body",
         lambda bm, yb=yb: add_prism(bm, [(-0.66, 0.98), (-1.46, 1.47), (-1.40, 1.47), (-0.74, 0.98)],
                                     *sorted((yb, yb + 0.03 * (1 if yb > 0 else -1)))),
         "A-pillar")
    part(f"Pillar_B_{sd}", "Body",
         lambda bm, yb=yb: add_box(bm, (-1.73, yb, 1.22), (0.07, 0.03, 0.50)),
         "B-pillar (front door lock, rear door hinges)")
    part(f"Pillar_C_{sd}", "Body",
         lambda bm, yb=yb: add_prism(bm, [(-2.49, 1.02), (-2.48, 1.46), (-2.60, 1.46), (-2.60, 1.03)],
                                     *sorted((yb, yb + 0.03 * (1 if yb > 0 else -1)))),
         "estate C-pillar: narrow, behind the rear door in front of the rear side window")
    part(f"Pillar_D_{sd}", "Body",
         lambda bm, yb=yb: add_prism(bm, [(-3.28, 1.06), (-3.50, 1.07), (-3.45, 1.46), (-3.36, 1.46)],
                                     *sorted((yb, yb + 0.03 * (1 if yb > 0 else -1)))),
         "estate D-pillar between the rear side window and the tailgate, vertical lamp below it",
         "Water runs down the pillar cavity to the rear lamp sockets and into the boot.")
    part(f"Frame_roof_{sd}", "Body",
         lambda bm, s=s: add_box(bm, (-2.47, s * 0.64, 1.47), (1.98, 0.05, 0.05)),
         "roof gutter frame above the doors", "Leaking weld/gutter = water on the headlining and into the pillars.")
    w = part(f"Wing_front_{sd}", "Body",
             lambda bm, s=s: add_prism(bm, [(FX - 0.20, 0.40), (FX - 0.22, 0.80), (-0.60, 0.98),
                                           (-0.70, 0.98), (-0.70, 0.30), (FX - 0.20, 0.30)],
                                       *sorted((s * (HW - 0.03), s * HW))),
             "front wing, bolted", "Rust on the wheel arch edge and at the lower end behind the wheel.")
    cut_arch(w, 0.0)
    q = part(f"Side_panel_rear_{sd}", "Body",
             lambda bm, s=s: add_prism(bm, [(-2.30, 0.30), (-2.50, 0.60), (-2.50, 1.02), (-3.30, 1.06),
                                           (-3.50, 1.07), (-3.50, 0.64), (-3.10, 0.64), (-3.02, 0.30)],
                                       *sorted((s * (HW - 0.03), s * HW))),
             "estate rear quarter panel (welded) under the rear side window up to the vertical lamp",
             "Rust of the rear wheel arch; through the holes water gets into the boot and into the LPG tank well.")
    cut_arch(q, REAR_AXLE)

DOORS = {
    "front": ([(-0.70, 0.30), (-1.72, 0.30), (-1.72, 0.99), (-0.72, 0.98)],
               [(-0.76, 0.98), (-1.42, 1.44), (-1.72, 1.44), (-1.72, 0.99)]),
    "rear": ([(-1.74, 0.30), (-2.30, 0.30), (-2.50, 0.60), (-2.50, 1.02), (-1.74, 1.00)],
              [(-1.74, 1.00), (-1.74, 1.45), (-2.48, 1.45), (-2.50, 1.02)]),
}
for which, (panel, frame) in DOORS.items():
    for s, sd in SIDES:
        def door(bm, s=s, panel=panel, frame=frame):
            add_prism(bm, panel, *sorted((s * (HW - 0.04), s * HW)))
            for (x0, z0), (x1, z1) in zip(frame, frame[1:]):
                add_prism(bm, [(x0, z0), (x1, z1), (x1, z1 + 0.03), (x0, z0 + 0.03)],
                          *sorted((s * 0.76, s * 0.79)))
        d = part(f"Door_{which}_{sd}", "Body", door,
                 f"{which} door: panel below the waistline + window frame",
                 "Leaking door seals or torn membrane under the trim – water on the carpet; blocked drain holes "
                 "in the bottom edge of the door – rust from inside; sticking lock, window winder.")
        if which == "rear":
            cut_arch(d, REAR_AXLE)

part("Bonnet", "Body",
     lambda bm: add_plate(bm, ((FX - 0.12, 0.74, 0.84), (FX - 0.12, -0.74, 0.84),
                               (-0.58, -0.78, 1.00), (-0.58, 0.78, 1.00)), 0.02),
     "bonnet as a slanted plate",
     "Stuck lock or release cable; rust on the front edge from stone chips.")
part("Front_panel", "Body",
     lambda bm: (add_box(bm, (0.66, 0, 0.76), (0.06, 1.10, 0.05)), add_box(bm, (0.66, 0, 0.30), (0.06, 1.10, 0.05)),
                 *[add_box(bm, (0.66, s * 0.45, 0.53), (0.06, 0.05, 0.46)) for s in (1, -1)]),
     "front panel (radiator frame) with the bonnet lock", "Rust and cracks of the plastic/sheet-metal front panel after "
                                                    "an impact.")
part("Lock_bonnet", "Body",
     lambda bm: add_box(bm, (0.66, 0, 0.80), (0.06, 0.10, 0.05)),
     "bonnet lock in the middle of the upper front panel", "Rusty lock, stretched cable – the bonnet cannot be opened; "
                                            "lubricate.")
part("Grille_radiator", "Body",
     lambda bm: add_box(bm, (FX - 0.06, 0, 0.71), (0.04, 0.70, 0.12)),
     "grille between the headlamps")
part("Tailgate", "Body",
     lambda bm: add_prism(bm, [(-3.46, 1.47), (RX + 0.05, 0.90), (RX + 0.05, 0.64), (RX + 0.08, 0.64),
                               (RX + 0.08, 0.90), (-3.43, 1.44)], -0.64, 0.64),
     "estate tailgate (lifting) hung at the rear roof edge, at the bottom on the loading edge Z 0.64",
     "Leaking tailgate seal – water in the boot and in the spare-wheel well (LPG multivalve); the harness in the "
     "grommet at the hinge (wiper, heating, plate lamps, third brake light) breaks; weak gas struts.")
part("Rear_panel", "Body",
     lambda bm: add_box(bm, (RX + 0.08, 0, 0.53), (0.03, 1.50, 0.22)),
     "rear end panel below the loading edge behind the bumper")
fb = part("Bumper_front", "Body",
          lambda bm: (add_box(bm, (FX - 0.07, 0, 0.42), (0.14, 1.66, 0.44)),
                      *[add_box(bm, (FX - 0.30, s * (HW - 0.05), 0.42), (0.34, 0.06, 0.40)) for s in (1, -1)]),
          "plastic bumper", "Cracked mountings, torn-off lower spoiler.")
cut_arch(fb, 0.0)
rb = part("Bumper_rear", "Body",
          lambda bm: (add_box(bm, (RX + 0.07, 0, 0.44), (0.14, 1.66, 0.40)),
                      *[add_box(bm, (RX + 0.30, s * (HW - 0.05), 0.44), (0.34, 0.06, 0.38)) for s in (1, -1)]),
          "plastic bumper", "Cracked mountings; mud and rust behind the bumper.")
cut_arch(rb, REAR_AXLE)
for s, sd in SIDES:
    part(f"Mirror_{sd}", "Body",
         lambda bm, s=s: add_box(bm, (-0.82, s * (HW + 0.06), 1.07), (0.10, 0.12, 0.13)),
         "door mirror", "Faulty adjustment motor/cable, cracked glass.")
part("Flap_tank", "Body",
     lambda bm: add_box(bm, (-2.95, -HW, 0.85), (0.12, 0.01, 0.12)),
     "fuel flap right rear (petrol and LPG filling necks under it)",
     "Stuck flap, rust in the neck recess.")

# =============================================================================
# GLASS
# =============================================================================
def glass(name, pts, note, faults=""):
    return part(name, "Glass", lambda bm: add_plate(bm, pts, 0.005), note, faults)


glass("Glass_windscreen", ((-0.68, 0.72, 1.00), (-0.68, -0.72, 1.00), (-1.46, -0.60, 1.46), (-1.46, 0.60, 1.46)),
      "bonded windscreen", "Leaking bonding: water by the feet and on connectors under the dashboard.")
glass("Glass_rear", ((-3.475, 0.55, 1.43), (-3.475, -0.55, 1.43), (-3.58, -0.58, 1.09), (-3.58, 0.58, 1.09)),
      "heated rear window in the tailgate", "Broken heating filament (wires via the tailgate hinge).")
for s, sd in SIDES:
    for which, pts in (("front", [(-0.78, 1.00), (-1.70, 1.00), (-1.70, 1.42), (-1.42, 1.42)]),
                       ("rear", [(-1.76, 1.01), (-2.47, 1.03), (-2.47, 1.43), (-1.76, 1.43)])):
        glass(f"Glass_door_{which}_{sd}", [(x, s * 0.775, z) for x, z in pts],
              f"drop glass of the {which} door", "Drags or drops – guides/regulator.")
    glass(f"Glass_side_rear_{sd}", [(x, s * 0.775, z) for x, z in
                                     [(-2.62, 1.04), (-3.28, 1.06), (-3.36, 1.43), (-2.62, 1.44)]],
          "fixed estate rear side window", "Leaking bonding – water behind the boot trim.")
for nm, y0, ln in (("Wiper_blade_driver", 0.02, 0.56), ("Wiper_blade_passenger", -0.56, 0.51)):
    glass(nm, ((-0.72, y0 + ln, 1.03), (-0.72, y0, 1.03), (-0.74, y0, 1.04), (-0.74, y0 + ln, 1.04)),
          "wiper blade (length estimated)", "Worn rubber – streaks.")
glass("Wiper_blade_rear", ((-3.585, 0.0, 1.11), (-3.585, -0.29, 1.11), (-3.59, -0.29, 1.12), (-3.59, 0.0, 1.12)),
      "rear wiper blade (290 mm per Bosch H840) at the bottom edge of the rear window",
      "Does not wipe: broken wire at the tailgate hinge, motor.")

# =============================================================================
# LIGHTING
# =============================================================================
for s, sd in SIDES:
    part(f"Headlamp_{sd}", "Lighting",
         lambda bm, s=s: add_box(bm, (FX - 0.12, s * 0.62, 0.72), (0.18, 0.40, 0.16)),
         "headlamp with indicator", "Misted headlamp (damp), corroded connector.")
    part(f"Side_repeater_indicator_{sd}", "Lighting",
         lambda bm, s=s: add_box(bm, (-0.40, s * HW, 0.82), (0.05, 0.01, 0.02)),
         "side repeater on the wing")
    part(f"Fog_lamp_front_{sd}", "Lighting",
         lambda bm, s=s: add_box(bm, (FX - 0.05, s * 0.62, 0.30), (0.06, 0.10, 0.07)),
         "front fog lamp in the bumper (depending on trim)")
    part(f"Light_rear_{sd}", "Lighting",
         lambda bm, s=s: add_box(bm, (RX + 0.15, s * 0.75, 0.895), (0.12, 0.18, 0.47)),
         "vertical estate rear light cluster under the D-pillar", "Leaks into the lamp and the boot, burnt "
                                                                "contacts.")
part("Licence_plate_light", "Lighting",
     lambda bm: add_box(bm, (RX + 0.04, 0, 0.87), (0.02, 0.10, 0.02)), "number plate lighting in the tailgate")
part("Fog_lamp_rear", "Lighting",
     lambda bm: add_box(bm, (RX + 0.01, 0.55, 0.35), (0.02, 0.08, 0.04)), "rear fog lamp in the bumper")
part("Third_brake_light", "Lighting",
     lambda bm: add_box(bm, (-3.48, 0, 1.455), (0.05, 0.25, 0.03)), "third brake light above the rear window "
                                                                    "(estimate)")
part("Switch_tilt_lights", "Lighting",
     lambda bm: add_rod(bm, (-1.10, 0.62, 0.80), (-1.12, 0.62, 0.80), 0.015), "headlamp levelling control (estimate)")

# =============================================================================
# INTERIOR
# =============================================================================
SEAT = "Jammed runners, broken backrest rake lever, sagging cushion."
for nm, y in (("driver", 0.37), ("passenger", -0.37)):
    part(f"Seat_{nm}_cushion", "Interior", lambda bm, y=y: add_box(bm, (-1.60, y, 0.48), (0.50, 0.50, 0.12)),
         "cushion", SEAT)
    part(f"Seat_{nm}_backrest", "Interior", lambda bm, y=y: add_box(bm, (-1.90, y, 0.82), (0.10, 0.50, 0.60), -15),
         "backrest")
    part(f"Seat_{nm}_headrest", "Interior", lambda bm, y=y: add_box(bm, (-2.00, y, 1.22), (0.08, 0.26, 0.18), -10),
         "head restraint")
    part(f"Seat_{nm}_rail", "Interior",
         lambda bm, y=y: [add_box(bm, (-1.58, y + d, 0.30), (0.50, 0.03, 0.20)) for d in (-0.18, 0.18)],
         "rail", SEAT)
part("Rear_bench_cushion", "Interior", lambda bm: add_box(bm, (-2.25, 0, 0.55), (0.48, 1.22, 0.14)), "rear seat")
part("Rear_bench_backrest", "Interior", lambda bm: add_box(bm, (-2.62, 0, 0.89), (0.10, 1.22, 0.58), -20),
     "folding backrest = front wall of the estate luggage compartment")
part("Cover_luggage_space", "Interior", lambda bm: add_box(bm, (-3.12, 0, 1.06), (0.60, 1.10, 0.02)),
     "roller cover of the luggage compartment (depending on trim, not verified)")
part("Dashboard", "Interior",
     lambda bm: add_prism(bm, [(-0.70, 1.00), (-0.95, 1.02), (-1.15, 0.92), (-1.15, 0.70), (-0.85, 0.65)], -0.72, 0.72),
     "dashboard", "Squeaking; connectors below it (damp from the windscreen and scuttle channel).")
part("Instrument_cluster", "Interior", lambda bm: add_box(bm, (-1.05, 0.37, 0.95), (0.06, 0.30, 0.12)),
     "instrument cluster", "Engine warning lamp lit – read the faults via OBD.")
part("Glove_box", "Interior", lambda bm: add_box(bm, (-1.05, -0.40, 0.70), (0.20, 0.40, 0.16)),
     "passenger glove box")
part("Centre_console", "Interior", lambda bm: add_box(bm, (-1.05, 0, 0.55), (0.30, 0.24, 0.40)),
     "centre console (radio, heating)")
WHEEL = Vector((-1.25, 0.37, 0.92))
JOINT = Vector((-0.70, 0.37, 0.58))
CD = (JOINT - WHEEL).normalized()
part("Steering_wheel", "Interior",
     lambda bm: (add_torus(bm, WHEEL, CD, 0.185, 0.015), add_rod(bm, WHEEL, WHEEL + CD * 0.06, 0.06)),
     "steering wheel (diameter estimated 370 mm)")
part("Steering_column", "Interior",
     lambda bm: add_rod(bm, WHEEL + CD * 0.06, JOINT, 0.03),
     "upper steering column to the intermediate shaft joint (Chassis)", "Play in the column, faulty switch under the "
                                                              "steering wheel.")
part("Pedal_block", "Interior", lambda bm: add_box(bm, (-0.65, 0.40, 0.68), (0.12, 0.30, 0.10)),
     "pedal bracket on the bulkhead")
for nm, y, pad, fault in (
        ("Pedal_clutch", 0.52, (-0.88, 0.40), "Stretched clutch cable, squeaking pin."),
        ("Pedal_brake", 0.38, (-0.88, 0.40), "Brake light switch at the pedal."),
        ("Pedal_accelerator", 0.28, (-0.95, 0.40), "Electronic pedal: faulty position sensor = engine does not respond, "
                                             "limp mode.")):
    part(nm, "Interior",
         lambda bm, y=y, pad=pad: (add_rod(bm, (-0.66, y, 0.66), (pad[0], y, pad[1]), 0.01),
                                   add_box(bm, (pad[0] - 0.01, y, pad[1] - 0.03), (0.02, 0.07, 0.08))),
         "suspended pedal (estimate)" + (" + position sensor" if "accelerator" in nm else ""), fault)
part("Gear_lever", "Interior",
     lambda bm: (add_rod(bm, (-1.10, 0, 0.40), (-1.20, 0, 0.70), 0.008), add_rod(bm, (-1.19, 0, 0.68), (-1.21, 0, 0.74), 0.025)),
     "gear lever", "Play and imprecise gear changes (cables/linkage).")
part("Lever_handbrake", "Interior",
     lambda bm: add_rod(bm, (-1.45, 0, 0.40), (-1.72, 0, 0.50), 0.015),
     "handbrake lever", "Stretched cables – the lever travels high.")
part("Lever_release_bonnet", "Interior", lambda bm: add_box(bm, (-1.05, 0.72, 0.55), (0.04, 0.03, 0.08)),
     "bonnet release lever (estimate)")
part("OBD_socket", "Interior", lambda bm: add_box(bm, (-1.00, 0.62, 0.55), (0.04, 0.05, 0.03)),
     "OBD diagnostic socket (J1962, 16 pins); position = estimate from INTERFACES.md",
     "Adapter will not connect: blown power supply fuse (pin 16), corroded pins, missing ground (pins 4/5).")
part("LPG_switch", "Interior", lambda bm: add_box(bm, (-1.10, 0.20, 0.80), (0.02, 0.04, 0.04)),
     "petrol/LPG switch (estimate)", "Will not switch to LPG: waiting for engine temperature, empty LPG tank, LPG "
                                    "fuse.")

# =============================================================================
c.save(os.path.join(ROOT, "parts", "Body_L1.blend"))
print("Body_L1 OK", {n: len(cols[n].objects) for n in GROUP})
c.preview(os.path.join(ROOT, "renders", "Body_L1.png"))
c.preview(os.path.join(ROOT, "renders", "Body_L1_see_through.png"), hide=("Body", "Glass"), view=(0.6, -0.8, 1.0))
