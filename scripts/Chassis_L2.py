"""Level 2: chassis group of the Dacia Logan II - front axle, rear axle, brakes, steering, wheels.

Same collections and object names as Chassis_L1.py (assemble.py takes the highest
level per collection, reference/Chassis.csv names objects). Parts whose size, shape or
position a source fixes are tagged level=2 with that source; the rest stay level 1
with the shape refined. New in L2: the drum-brake mechanism (handbrake lever, adjuster
strut, return and hold-down springs, shoe anchor, cable end), ABS sensor cables, the
rear brake pipes on the trailing arms, damper brackets and rear spring top seats.

Sources: reference/Chassis.csv and status/Chassis.md.

Run:  blender -b --factory-startup --python scripts/Chassis_L2.py
Out:  parts/Chassis_L2.blend, renders/Chassis_L2*.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
GROUP = ("Front_axle", "Rear_axle", "Brakes", "Steering", "Wheels")

# --- sources (full URLs; reference/Chassis.csv holds the dimension rows) -------------------
S_EST = ("estimate from the layout of the Renault/Dacia B0 platform (pseudo McPherson with a triangular arm at "
         "the front, deformable H axle at the rear: largus.fr fiche technique Logan II 2014)")
S_CAR = ("https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/12+16v+75ch-1106475.html: "
         "track 1493/1476, pseudo McPherson with a triangular arm, deformable H axle with coil springs at the "
         "rear, hydraulic power steering, turning radius 10.8 m, ground clearance 155, spare wheel only as an "
         "extra (standard repair kit)")
S_WHEEL = ("185/65 R15 88T (the car's size); wheel 15x6 ET40, 4x100, DIA 60.1, bolt M12x1.5: "
           "https://tirewheelguide.com/sizes/dacia/logan/2014/; track: " + S_CAR.split(":")[0])
S_DISC = ("Brembo 09.5802.21: 259 x 20.6, height 41, min. 17.7, vented, centring 61, 105 Nm - "
          "https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1 (from 06/2016 the "
          "catalogue gives 258 x 22)")
S_PAD = ("Brembo P 68 059/069: 140 x 18, Teves (up to 04/2015); ATE floating caliper, 1 piston 48 - "
         "https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1")
S_FHOSE = ("front hose 476 mm Brembo T 68 091, rear 330 mm T 68 060 - "
           "https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1")
S_DRUM = ("drum Delphi BFR624: inner 203, outer 234, height 76, with bearing, 4x100 - "
          "https://spareto.com/products/delphi-brake-drum/bfr624")
S_SHOE = ("shoes 203 x 38 Bosch with handbrake lever (Brembo S 68 525), wheel cylinder 19.05/20.6 - "
          "https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000114211-1")
S_FSHOCK = ("front damper TRW JGM1152T: diameter 45, length 350/503, piston rod 20, stud at top - "
            "https://spareto.com/products/trw-shock-absorber/jgm1152t")
S_RSHOCK = ("rear damper TRW JGT1340T: diameter 38, length 362/607, piston rod 11, stud at top, eye at bottom - "
            "https://spareto.com/products/trw-shock-absorber/jgt1340t")
S_TIE = ("axial joint MOOG RE-AX-13417: 211 mm, M14x1.5, Logan from 2012 - "
         "https://spareto.com/products/moog-tie-rod-axle-joint/re-ax-13417")
S_IF = "INTERFACES.md (fixed interface point between groups)"

# --- key positions (m) ------------------------------------------------------------------------
R = c.WHEEL_RADIUS
FY = c.TRACK_FRONT / 2              # 0.7465, largus.fr
RY = c.TRACK_REAR / 2               # 0.738
RX = -c.WHEELBASE
ET = 0.040
HUB_F = FY + ET                     # wheel mounting face = outer face of the disc hat
HUB_R = RY + ET                     # wheel mounting face = outer face of the drum
SIDES = ((1, "L"), (-1, "R"))       # +Y = left = driver side (LHD)
RACK_X, RACK_Z = -0.200, 0.300      # rack on the rear of the subframe (estimate)
STRUT_A = (0.0, 0.622, 0.390)       # strut axis bottom (in the knuckle clamp), |y|
STRUT_B = (0.0, 0.560, 0.850)       # strut axis top (top mount); 460 mm, catalogue 350-503

ACC_R = ("After an accident check: ")
ACC_FR = (ACC_R + "wheel alignment (toe, camber, caster) – if the steering wheel sits crooked or the car pulls to "
                  "the right, something on the right side is bent; ")

c.reset_scene()
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
mats["tyre"] = c.material("Wheel_tyre", (0.04, 0.04, 0.04, 1.0), roughness=0.8)
mats["rim"] = c.material("Wheel_rim", (0.42, 0.43, 0.45, 1.0), metallic=0.6, roughness=0.4)
mats["spring"] = c.material("Spring", (0.75, 0.80, 0.30, 1.0))
mats["rubber"] = c.material("Rubber", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mats["piping"] = c.material("Brake_piping", (0.95, 0.55, 0.20, 1.0), metallic=0.5)
mats["hand_cable"] = c.material("Cable_handbrake", (0.95, 0.85, 0.15, 1.0))
mats["hose_ps"] = c.material("Power_steering_hose", (0.15, 0.15, 0.35, 1.0))
mats["steel"] = c.material("Steel_light", (0.70, 0.72, 0.75, 1.0), metallic=0.7, roughness=0.35)
mats["spring"] = c.material("Spring_brake_shoe", (0.20, 0.45, 0.95, 1.0))
mats["cable"] = c.material("Cable_ABS", (0.05, 0.05, 0.05, 1.0))
mats["reservoir"] = c.material("Reservoir", (0.92, 0.90, 0.80, 1.0))


def put(obj, system, source=S_EST, note="", faults="", level=1):
    c.tag(obj, system, level, source, note, faults)
    return obj


# --- geometry helpers (same as the Lada sibling's Chassis_L2.py) ------------------------------
def flat_caps(obj, smooth=True):
    for p in obj.data.polygons:
        p.use_smooth = smooth and len(p.vertices) == 4
    return obj


def _finish(name, bm, system, mat, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])
    return flat_caps(obj, smooth)


def rod(name, p1, p2, r, system, mat=None, seg=16, r2=None):
    """Cylinder (or cone with r2) from point p1 to point p2."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2,
                          depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    for v in bm.verts:
        v.co = rot @ v.co + (p1 + p2) / 2
    return _finish(name, bm, system, mat)


def obox(name, center, size, system, mat=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    m = Euler(rot).to_matrix()
    for v in bm.verts:
        v.co = m @ Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(center)
    obj = _finish(name, bm, system, mat)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def plate(name, p1, p2, width, thick, system, mat=None):
    """Flat bar in an XZ plane from p1 to p2 (same y): levers, struts."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    theta = math.atan2(d.x, d.z)
    return obox(name, tuple((p1 + p2) / 2), (width, thick, d.length), system, mat, rot=(0, theta, 0))


def ball(name, center, r, system, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=r)
    for v in bm.verts:
        v.co += Vector(center)
    return _finish(name, bm, system, mat)


def lathe(name, profile, cx, cz, side, system, mat=None, seg=48, a0=0.0, a1=2 * math.pi, smooth=False):
    """Revolve a closed (radius, |y|) profile around the transverse axis at (cx, cz)."""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    steps = seg if full else max(4, int(seg * (a1 - a0) / (2 * math.pi)))
    bm = bmesh.new()
    rings = []
    for i in range(steps + (0 if full else 1)):
        t = a0 + (a1 - a0) * i / steps
        rings.append([bm.verts.new((cx + r * math.cos(t), side * y, cz + r * math.sin(t))) for r, y in profile])
    n = len(profile)
    pairs = len(rings) if full else len(rings) - 1
    for i in range(pairs):
        a, b = rings[i], rings[(i + 1) % len(rings)]
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new((a[j], a[k], b[k], b[j]))
    if not full:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    return _finish(name, bm, system, mat, smooth)


def slab(name, outline, z_of, thick, system, mat=None):
    """Plate from an (x, y) outline, top surface at z_of(x, y), thickness down."""
    bm = bmesh.new()
    top = [bm.verts.new((x, y, z_of(x, y))) for x, y in outline]
    bot = [bm.verts.new((x, y, z_of(x, y) - thick)) for x, y in outline]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((top[i], bot[i], bot[j], top[j]))
    obj = _finish(name, bm, system, mat, smooth=False)
    return obj


def merge(target, others):
    bm = bmesh.new()
    bm.from_mesh(target.data)
    for o in others:
        me = o.data.copy()
        me.transform(o.matrix_world)
        if me.materials and me.materials[0]:
            mat = me.materials[0]
            if mat.name not in target.data.materials:
                target.data.materials.append(mat)
            idx = list(target.data.materials).index(mat)
            for p in me.polygons:
                p.material_index = idx
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        bpy.data.objects.remove(o)
    bm.to_mesh(target.data)
    bm.free()
    return target


def boolean_cut(obj, cutters):
    for i, cut in enumerate(cutters):
        mod = obj.modifiers.new(f"Cut{i}", "BOOLEAN")
        mod.object = cut
        mod.operation = "DIFFERENCE"
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut)
    return obj


def tube(name, pts, r, system, mat=None, smooth=True):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    if smooth:
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(len(pts) - 1)
        for bp, co in zip(sp.bezier_points, pts):
            bp.co = co
            bp.handle_left_type = bp.handle_right_type = "AUTO"
    else:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, co in zip(sp.points, pts):
            p.co = (*co, 1)
    obj = bpy.data.objects.new(name, cu)
    cols[system].objects.link(obj)
    obj.data.materials.append(mat or mats[system])
    return obj


def spring(name, p1, p2, mean_r, wire_r, turns, system, mat=None):
    p1, p2 = Vector(p1), Vector(p2)
    ax = p2 - p1
    u = Vector((1, 0, 0)) if abs(ax.normalized().x) < 0.9 else Vector((0, 1, 0))
    u = (u - ax.normalized() * u.dot(ax.normalized())).normalized()
    w = ax.normalized().cross(u)
    steps = int(turns * 16)
    pts = [tuple(p1 + ax * (i / steps) + (u * math.cos(2 * math.pi * turns * i / steps)
                                          + w * math.sin(2 * math.pi * turns * i / steps)) * mean_r)
           for i in range(steps + 1)]
    return tube(name, pts, wire_r, system, mat or mats["spring"], smooth=False)


def along(p1, p2, f):
    p1, p2 = Vector(p1), Vector(p2)
    return tuple(p1 + (p2 - p1) * f)


def strut_at(s, z):
    """Point on the front strut axis at height z (side s)."""
    a, b = Vector(STRUT_A), Vector(STRUT_B)
    p = a + (b - a) * ((z - a.z) / (b.z - a.z))
    return (p.x, s * p.y, p.z)


def mirror(p, s):
    return (p[0], s * p[1], p[2])


# =================================================================================================
# WHEELS: 185/65 R15 on 15x6 ET40 steel rims, 4x100
# =================================================================================================
TYRE = [(0.1905, -0.076), (0.215, -0.088), (0.250, -0.0925), (0.285, -0.088), (0.304, -0.072),
        (0.3108, -0.050), (0.3108, 0.050), (0.304, 0.072), (0.285, 0.088), (0.250, 0.0925),
        (0.215, 0.088), (0.1905, 0.076)]
RIM_OUT = [(0.200, -0.086), (0.1905, -0.079), (0.1905, -0.052), (0.172, -0.036), (0.172, 0.012),
           (0.1905, 0.030), (0.1905, 0.079), (0.200, 0.086)]
RIM = RIM_OUT + [(r - 0.004, d) for r, d in reversed(RIM_OUT)]


def rim(name, x, yc, s):
    """Steel rim 15x6 ET40: barrel + dished centre (bore 60.1, 4 holes on PCD 100)."""
    barrel = lathe(name + "_rim", [(r, yc + d) for r, d in RIM], x, R, s, "Wheels", mats["rim"])
    hub = yc + ET
    prof = [(0.0301, hub + 0.004), (0.072, hub + 0.004), (0.092, hub + 0.024), (0.150, hub + 0.024),
            (0.172, hub - 0.026), (0.172, hub - 0.030), (0.148, hub + 0.020), (0.094, hub + 0.020),
            (0.074, hub), (0.0301, hub)]
    disc = lathe(name, prof, x, R, s, "Wheels", mats["rim"], seg=64)
    cutters = []
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        cutters.append(c.cylinder(f"_cut{k}", (x + 0.050 * math.cos(a), s * (hub + 0.010), R + 0.050 * math.sin(a)),
                                  0.0068, 0.06, cols["Wheels"], axis="Y", segments=20))
    for k in range(6):          # ventilation windows (count and shape estimated)
        a = k * math.pi / 3
        cutters.append(c.cylinder(f"_win{k}", (x + 0.121 * math.cos(a), s * (hub + 0.020), R + 0.121 * math.sin(a)),
                                  0.018, 0.04, cols["Wheels"], axis="Y", segments=20))
    boolean_cut(disc, cutters)
    merge(disc, [barrel])
    return flat_caps(disc, smooth=False)


for x, yc, tg in ((0.0, FY, "F"), (RX, RY, "R")):
    for s, sn in SIDES:
        n = tg + sn
        t = lathe(f"Tyre_{n}", [(r, yc + d) for r, d in TYRE], x, R, s, "Wheels", mats["tyre"], smooth=True)
        acc = (ACC_R + "tyre sidewalls (bulge, cut from an obstacle) and wear on the inner edge = bent axle part. ") if sn == "R" else ""
        put(t, "Wheels", S_WHEEL, "185/65 R15 88T; simplified profile, no tread; centre = half the track",
            acc + "Tyre age (DOT on the sidewall, hardens after 6–8 years), sidewall cracks. Wear on one edge = "
                  "bad alignment or play in the joints; scalloped patches = dampers; in the middle = "
                  "overinflated. Pressure per the label in the door (approx. 2.0–2.2 bar).", level=2)
        d = rim(f"Wheel_rim_{n}", x, yc, s)
        acc = (ACC_R + "rim run-out (lip bent after hitting an obstacle) – steering wheel or body vibration "
                       "around 80–110 km/h. ") if sn == "R" else ""
        put(d, "Wheels", S_WHEEL, "pressed steel wheel 15x6 ET40: rim + pressed centre with a 60.1 bore, 4 holes "
                                "for M12x1.5 bolts on a 100 pitch circle, 6 vent windows (shape of windows and "
                                "pressing estimated); this car has no spare - in its place is the toroidal LPG "
                                "tank",
            acc + "Bent wheel: vibration at a certain speed, slow deflation. Corroded lip: the tyre loses air. "
                  "Tighten wheel bolts to 105 Nm crosswise; bolts rust in over the years – have a spanner and the "
                  "locking adapter, if fitted.", level=2)

# =================================================================================================
# FRONT AXLE: subframe, struts, triangular lower arms, knuckles, hubs, anti-roll bar
# =================================================================================================
sub = obox("Subframe", (-0.240, 0.0, 0.190), (0.090, 0.900, 0.050), "Front_axle")
parts = []
for s in (1, -1):
    parts.append(obox(f"_rail{s}", (-0.040, s * 0.330, 0.190), (0.420, 0.060, 0.050), "Front_axle"))
    parts.append(obox(f"_fbr{s}", (0.120, s * 0.345, 0.190), (0.060, 0.050, 0.060), "Front_axle"))
    for xm in (0.150, -0.260):   # body mounting towers (4 bolts to the body side members)
        parts.append(rod(f"_tow{s}{xm}", (xm, s * 0.400, 0.165), (xm, s * 0.400, 0.275), 0.022, "Front_axle"))
merge(sub, parts)
put(sub, "Front_axle", S_EST, "subframe (berceau) under the engine: rear crossmember + 2 longitudinal "
                                  "members, 4 bolted joints to the body; carries the lower arms, anti-roll bar "
                                  "and steering rack. Shape and dimensions estimated, exact mounting position "
                                  "missing",
    ACC_R + "subframe bent from below (rollover, hitting a stone/kerb) – alignment is off and cannot be adjusted; "
            "look for dents and scraped paint on the subframe. Corrosion of the body mountings. When replacing "
            "arm bushings the subframe is not fully undone, only the arms.")

for s, sn in SIDES:
    n = "F" + sn
    right = sn == "R"
    # --- strut, spring, top mount ----------------------------------------------------------------
    put(rod(f"Damper_front_{n}", strut_at(s, 0.390), strut_at(s, 0.650), 0.0225, "Front_axle", seg=24),
        "Front_axle", S_FSHOCK, "McPherson strut tube diameter 45 (TRW JGM1152T); clamped at the bottom in "
                                    "the steering knuckle by two bolts; strut length in the model 460 mm "
                                    "(catalogue 350-503)",
        (ACC_FR + "bent strut (tube at the knuckle) – after a side impact to the wheel it bends right here. "
         if right else "") + "Leaked or tired damper: bouncing, tapping over bumps, the car 'floats', scalloped "
                             "patches on the tyre, longer braking distance. Replace in pairs.", level=2)
    put(rod(f"Damper_rod_front_{n}", strut_at(s, 0.650), strut_at(s, 0.850), 0.010, "Front_axle", mats["steel"]),
        "Front_axle", S_FSHOCK, "20 mm piston rod with bump stop and dust cover (simplified)",
        "A rusty or scratched piston rod destroys the seal – the damper starts leaking.", level=2)
    put(rod(f"Cup_spring_front_{n}", strut_at(s, 0.635), strut_at(s, 0.645), 0.082, "Front_axle"),
        "Front_axle", S_EST, "lower spring seat welded to the strut (above the tyre)",
        "Corroded seat – the spring may break off at the end.")
    put(spring(f"Spring_front_{n}", strut_at(s, 0.650), strut_at(s, 0.815), 0.069, 0.006, 4.0, "Front_axle"),
        "Front_axle", S_EST, "coil spring; diameter ~150, wire ~12 and number of coils estimated - I did not "
                                 "find a catalogue value for the Logan II 1.2",
        "Broken lower spring end: knocking when cornering, the car sits lower on one side, the tyre may get cut "
        "by the spring. Sagged spring: lower ride height.")
    put(rod(f"Upper_mount_{n}", strut_at(s, 0.818), strut_at(s, 0.868), 0.068, "Front_axle", mats["rubber"]),
        "Front_axle", S_EST, "top mount (rubber bushing + axial bearing) in the strut tower, 3 nuts to the "
                                 "body",
        "Worn rubber or seized top mount bearing: knocking at the top over bumps, clicking and creaking when "
        "turning the steering wheel at a standstill, the wheel does not return. A common fault on Logans.")

    # --- knuckle, bearing, hub ------------------------------------------------------------------
    kn = rod(f"Steering_knuckle_{n}", (0, s * 0.684, R), (0, s * 0.733, R), 0.056, "Front_axle", seg=24)
    kparts = [
        plate(f"_ku{n}", (0.0, s * 0.690, R + 0.040), (0.0, s * 0.690, 0.395), 0.060, 0.020, "Front_axle"),
        rod(f"_kc{n}", strut_at(s, 0.385), strut_at(s, 0.470), 0.031, "Front_axle"),
        obox(f"_kb{n}", (0.0, s * 0.660, 0.420), (0.050, 0.050, 0.070), "Front_axle"),
        plate(f"_kl{n}", (0.0, s * 0.685, R - 0.040), (0.0, s * 0.680, 0.165), 0.050, 0.022, "Front_axle"),
        rod(f"_ka{n}", (-0.040, s * 0.680, R + 0.010), (-0.130, s * 0.648, 0.330), 0.013, "Front_axle"),
    ]
    merge(kn, kparts)
    put(kn, "Front_axle", S_EST, "steering knuckle: bearing housing, strut clamp at the top (2 bolts), ball "
                                     "joint eye at the bottom, steering arm at the rear, lugs for the caliper "
                                     "carrier; shape simplified",
        (ACC_FR + "bent steering arm or knuckle – the wheel is then out of toe even after adjusting the tie rods; "
                  "compare angles left and right. " if right else "") + "Loose strut clamp bolts: knocking, camber "
                                                                    "changes.")
    put(rod(f"Bearing_front_{n}", (0, s * 0.690, R), (0, s * 0.727, R), 0.036, "Front_axle", mats["steel"], seg=24),
        "Front_axle", S_EST, "double-row ball bearing pressed into the steering knuckle (size ~37x72x37 "
                                 "estimated); some versions have a magnetic ABS ring in the seal",
        (ACC_R + "bearing after a hard impact to the wheel (play, humming). " if right else "")
        + "Worn bearing: humming rising with speed, changes in corners (louder when the bearing is loaded), wheel "
          "play top/bottom. Replacement = press out of the knuckle.")
    put(rod(f"Hub_front_{n}", (0, s * 0.700, R), (0, s * (HUB_F - 0.016), R), 0.027, "Front_axle", seg=24),
        "Front_axle", S_EST, "hub with splines for the driveshaft (the driveshaft and its nut belong to the "
                                 "Powertrain group)",
        "Loose driveshaft nut: knocking, destroys the bearing. The nut is tightened to the specified torque and "
        "not reused.")
    put(rod(f"Flange_hub_{n}", (0, s * (HUB_F - 0.016), R), (0, s * (HUB_F - 0.006), R), 0.058,
            "Front_axle", seg=32),
        "Front_axle", S_WHEEL, "hub flange with 4 bolts on a 100 pitch circle; the disc bell goes between it "
                                   "and the wheel", "Rust on the seating face: the disc does not sit flat – run-out, pulsing when braking.")

    # --- lower arm (triangular), bushes, ball joint ------------------------------------------------
    BJ = (0.0, s * 0.672, 0.150)
    outline = [(0.025, 0.660), (0.135, 0.380), (0.105, 0.335), (0.060, 0.385), (-0.100, 0.400),
               (-0.200, 0.360), (-0.250, 0.400), (-0.170, 0.580), (-0.030, 0.670)]
    arm = slab(f"Lower_arm_{n}", [(x, s * y) for x, y in outline],
               lambda x, y: 0.170 + 0.030 * (0.672 - abs(y)) / 0.31, 0.018, "Front_axle")
    put(arm, "Front_axle", S_CAR, "lower triangular arm (pressed sheet): ball joint at the outer end, front "
                                      "bushing horizontal, rear vertical; shape and dimensions estimated",
        (ACC_FR + "bent arm (right wheel hitting an obstacle or kerb) – caster and wheelbase off on the right, "
                  "the car pulls. " if right else "") + "Worn arm bushings: knocking, the wheel wanders under "
                                                           "braking, steering wheel tugging, uneven tyre wear.")
    put(rod(f"Bushing_arm_front_{n}", (0.150, s * 0.360, 0.192), (0.090, s * 0.360, 0.192), 0.026,
            "Front_axle", mats["rubber"]),
        "Front_axle", S_EST, "front bushing of the arm, longitudinal axis",
        "Torn rubber: knocking when pulling away and braking.")
    put(rod(f"Bushing_arm_rear_{n}", (-0.220, s * 0.385, 0.160), (-0.220, s * 0.385, 0.215), 0.034,
            "Front_axle", mats["rubber"]),
        "Front_axle", S_EST, "rear (large) bushing of the arm, vertical axis",
        "Worn rear bushing: the wheel 'wanders' under braking, the car does not hold a straight line, knocking.")
    put(merge(ball(f"Ball_joint_{n}", BJ, 0.021, "Front_axle"),
              [rod(f"_bjs{n}", (0.0, s * 0.672, 0.150), (0.0, s * 0.680, 0.195), 0.010, "Front_axle")]),
        "Front_axle", S_EST, "lower ball joint (on the Logan part of the arm, clamped in the knuckle eye)",
        (ACC_FR + "ball joint after an impact (play). " if right else "") + "Worn-out ball joint: knocking from below, "
                                                                    "wheel play when rocking; a torn-off joint = "
                                                                    "the wheel drops out of the arch. Torn boot – "
                                                                    "water, rapid wear.")

    # --- anti-roll bar link and cushion -------------------------------------------------------
    put(rod(f"Link_rod_anti_roll_bar_{n}", (-0.150, s * 0.560, 0.178), (-0.150, s * 0.560, 0.238), 0.007,
            "Front_axle"),
        "Front_axle", S_EST, "short anti-roll bar link to the rear part of the arm (estimate)",
        "Worn link rubbers or joints: light knocking over bumps at low speed.")
    put(obox(f"Bush_anti_roll_bar_{sn}", (-0.330, s * 0.250, 0.220), (0.040, 0.040, 0.036),
             "Front_axle", mats["rubber"]),
        "Front_axle", S_EST, "rubber mounting and clamp of the anti-roll bar on the subframe",
        "Worn mounting rubbers: creaking and dull knocking over bumps, mainly in winter.")

    # --- front brake: ventilated disc 259 x 20.6, height 41 ---------------------------------------
    H = HUB_F
    dprof = [(0.0305, H), (0.070, H), (0.070, H - 0.0204), (0.1295, H - 0.0204), (0.1295, H - 0.0269),
             (0.083, H - 0.0269), (0.083, H - 0.0345), (0.1295, H - 0.0345), (0.1295, H - 0.041),
             (0.064, H - 0.041), (0.064, H - 0.006), (0.0305, H - 0.006)]
    disc = lathe(f"Brake_disc_{n}", dprof, 0.0, R, s, "Brakes", seg=64)
    vanes = []
    for k in range(30):
        a = 2 * math.pi * k / 30
        vanes.append(obox(f"_vane{k}", (0.106 * math.cos(a), s * (H - 0.0307), R + 0.106 * math.sin(a)),
                          (0.044, 0.0076, 0.004), "Brakes", rot=(0, -a, 0)))
    merge(disc, vanes)
    put(disc, "Brakes", S_DISC, "vented disc 259 x 20.6 (min. 17.7), height 41, centring 61; two friction rings "
                               "with 30 ribs. Verify on the car by measuring: from 06/2016 a 258 x 22 was fitted.",
        "Disc below 17.7 mm or run-out: pulsing in the steering wheel and pedal when braking (often after "
        "overheating and splashing with water, or uneven wheel tightening). Rusty rim after standing, grooves. "
        "Replace in pairs together with the pads.", level=2)
    th = math.radians(160)       # caliper behind the axle, slightly up (estimate)
    rot = (0, -(th + math.pi / 2), 0)
    rc = 0.115
    yin, yout = H - 0.089, H + 0.003
    cal = obox(f"Caliper_{n}", (rc * math.cos(th), s * (yin + yout) / 2, R + rc * math.sin(th)),
               (0.130, yout - yin, 0.055), "Brakes", rot=rot)
    merge(cal, [rod(f"_piston{n}", (0.112 * math.cos(th), s * (yin - 0.012), R + 0.112 * math.sin(th)),
                    (0.112 * math.cos(th), s * yin, R + 0.112 * math.sin(th)), 0.030, "Brakes")])
    put(cal, "Brakes", S_PAD, "ATE/Teves floating caliper, 1 piston 48 mm on the inner side, 2 guide pins; "
                             "position behind the axle estimated",
        "Seized piston or guide pins: the brake does not release, the wheel heats up and smells, the car pulls to "
        "one side, pads worn unevenly (at an angle). Torn piston boot = rust. Clean and grease the guide pins at "
        "every pad change.")
    put(obox(f"Bracket_caliper_{n}", (0.090 * math.cos(th), s * (H - 0.055), R + 0.090 * math.sin(th)),
             (0.150, 0.012, 0.030), "Brakes", rot=rot),
        "Brakes", S_PAD, "pad carrier (2 bolts into the knuckle), carries the caliper guide pins",
        "Rust under the pads in the carrier: the pads stick, squealing.")
    for y0, lbl in ((H - 0.041 - 0.018, "inner"), (H - 0.0204, "outer")):
        pp = (0.104 * math.cos(th), s * (y0 + 0.009), R + 0.104 * math.sin(th))
        put(obox(f"Brake_pad_{lbl}_{n}", pp, (0.120, 0.018, 0.042), "Brakes", mats["rubber"], rot=rot),
            "Brakes", S_PAD, "brake pad 140 x 18 (with backing plate), Teves, no wear indicator (check by eye)",
            "Worn pads: metal-on-metal grinding, longer braking distance, brake fluid level drops. The Logan has "
            "no electric indicator – check thickness when changing tyres.", level=2)
    cal_in = (rc * math.cos(th) + 0.02, s * (yin + 0.005), R + rc * math.sin(th) + 0.035)
    put(tube(f"Brake_hose_{n}", [(-0.060, s * 0.560, 0.600), (-0.045, s * 0.600, 0.530),
                                     (-0.070, s * 0.650, 0.470), (-0.100, s * 0.690, 0.420), cal_in],
             0.005, "Brakes", mats["rubber"]),
        "Brakes", S_FHOSE, "flexible hose 476 mm from the bracket on the inner wing via the bracket on the strut "
                          "to the caliper; route estimated",
        (ACC_R + "the hose and its bracket on the strut (may get pinched in a rollover). " if right else "")
        + "Cracked or internally swollen hose: soft pedal, leak, the caliper does not release.")
    put(rod(f"Sensor_ABS_{n}", (-0.055, s * 0.668, R + 0.050), (-0.070, s * 0.668, R + 0.095), 0.009, "Brakes"),
        "Brakes", S_EST, "inductive/active wheel speed sensor in the knuckle, reads a toothed or magnetic ring "
                        "(position estimated)",
        "Faulty sensor, rust under it or dirt on the ring: ABS warning light on (ABS off, brakes work normally), "
        "a fault in diagnostics with the wheel number. Often it is enough to remove and clean the sensor.")
    put(tube(f"Cable_sensor_ABS_{n}", [(-0.070, s * 0.668, R + 0.095), (-0.060, s * 0.640, 0.480),
                                        (-0.050, s * 0.600, 0.560), (-0.080, s * 0.560, 0.640)],
             0.003, "Brakes", mats["cable"]),
        "Brakes", S_EST, "sensor cable along the strut to the connector in the wheel arch",
        "Broken or chafed cable (wheel movement, tyre): ABS warning light, sometimes only on suspension travel.")

    # --- steering: inner axial joint 211 mm + outer tie-rod end ------------------------------------
    t_in = Vector((RACK_X, s * 0.340, RACK_Z))
    t_out = Vector((-0.130, s * 0.648, 0.330))
    t_mid = t_in + (t_out - t_in).normalized() * 0.211
    put(merge(rod(f"Tie_rod_{n}", tuple(t_in), tuple(t_mid), 0.0085, "Steering"),
              [ball(f"_ij{n}", tuple(t_in), 0.017, "Steering")]),
        "Steering", S_TIE, "axial joint (inner rod) 211 mm, M14x1.5, with a ball joint at the end of the rack under "
                         "the bellows",
        (ACC_FR + "bent tie rod (a right wheel hitting an obstacle easily bends the rod; the steering wheel then "
                  "sits crooked and toe cannot be set symmetrically – do not straighten a bent rod, replace it). "
         if right else "") + "Play in the inner joint: knocking from the steering wheel, the car wanders.", level=2)
    put(merge(rod(f"Rod_end_{n}", tuple(t_mid), tuple(t_out), 0.011, "Steering"),
              [ball(f"_oj{n}", tuple(t_out), 0.016, "Steering")]),
        "Steering", S_EST, "tie rod end with ball joint in the steering arm of the knuckle and a locknut - thread = "
                         "toe adjustment; length estimated",
        (ACC_FR + "tie rod end and locknut (often twisted after an impact). " if right else "")
        + "Worn-out ball joint: knocking, play in the steering wheel, uneven tyre wear. Always set toe after "
          "replacement. Rusted locknut = toe cannot be adjusted.")
    put(rod(f"Boot_seal_rack_{sn}", (RACK_X, s * 0.270, RACK_Z), (RACK_X, s * 0.375, RACK_Z), 0.024,
            "Steering", mats["rubber"], r2=0.013),
        "Steering", S_EST, "bellows (boot) over the inner joint",
        "Torn bellows: sand and water into the inner joint and rack – play, rust, oil leak.")

# --- anti-roll bar --------------------------------------------------------------------------------
ARB = [(-0.150, 0.560, 0.238), (-0.240, 0.540, 0.232), (-0.320, 0.420, 0.222), (-0.335, 0.250, 0.220),
       (-0.335, -0.250, 0.220), (-0.320, -0.420, 0.222), (-0.240, -0.540, 0.232), (-0.150, -0.560, 0.238)]
put(tube("Anti_roll_bar", ARB, 0.0095, "Front_axle"),
    "Front_axle", S_EST, "torsional anti-roll bar behind the rear crossmember of the subframe, ends on links "
                             "to the arms; diameter (~19) and route estimated",
    "Broken anti-roll bar (rare): more body roll in corners. Worn mounting rubbers and links: knocking.")

# --- steering rack, pinion/valve, intermediate shaft, power steering ------------------------------
rack = rod("Rack_steering", (RACK_X, -0.270, RACK_Z), (RACK_X, 0.270, RACK_Z), 0.024, "Steering")
merge(rack, [rod("_pwr", (RACK_X, -0.250, RACK_Z), (RACK_X, 0.020, RACK_Z), 0.031, "Steering")])
put(rack, "Steering", S_CAR, "rack housing with hydraulic working cylinder (thick part on the right), on the "
                           "subframe; housing length estimated, turning radius 10.8 m",
    ACC_R + "tightness and straightness of the rack after an impact through the wheel (oil leak at the bellows). "
            "Worn rack: knocking from the steering wheel over bumps, oil leak (wet bellows, level in the "
            "reservoir drops), heavy steering to one side.")
pin_bot = (RACK_X, 0.230, RACK_Z - 0.020)
pin_top = (RACK_X - 0.035, 0.258, RACK_Z + 0.095)
put(merge(rod("Pinion_steering", pin_bot, pin_top, 0.030, "Steering"),
          [obox("_valve", (RACK_X - 0.020, 0.240, RACK_Z + 0.050), (0.070, 0.060, 0.050), "Steering")]),
    "Steering", S_CAR, "pinion housing with the rotary power steering valve on the driver's side (left); pressure "
                     "and return hose connections",
    "Leaking valve: oil on the pinion, the assistance 'bites' unevenly, the steering wheel tugs.")
for sn, yb in (("L", 0.180), ("R", -0.200)):
    put(obox(f"Clip_rack_{sn}", (RACK_X - 0.020, yb, RACK_Z - 0.045), (0.060, 0.045, 0.060),
             "Steering", mats["rubber"]),
        "Steering", S_EST, "clamp with rubber bush - rack to the subframe (estimate)",
        "Loose bolts or worn mounting rubber: the rack moves, knocking, imprecise steering.")
cpl_a = Vector(pin_top)
FW = Vector((-0.580, 0.320, 0.530))     # firewall pass-through (Body owns the upper column)
sdir = (FW - cpl_a).normalized()
cpl_b = cpl_a + sdir * 0.035
put(rod("Universal_joint_steering_lower", tuple(cpl_a), tuple(cpl_b), 0.020, "Steering", mats["steel"]),
    "Steering", S_EST, "lower universal joint of the intermediate shaft on the pinion (bolt with notch)",
    "Play in the joint: knocking from the steering wheel, clicking when turning at a standstill.")
put(rod("Intermediate_shaft_steering", tuple(cpl_b), tuple(FW - sdir * 0.020), 0.010, "Steering"),
    "Steering", S_EST, "intermediate shaft from the pinion to the bulkhead (sliding for safety)",
    "Seized sliding part: rattling, play.")
put(ball("Universal_joint_steering_upper", tuple(FW), 0.020, "Steering", mats["steel"]),
    "Steering", S_EST, "upper joint by the bulkhead; beyond it the column and steering wheel (Body group)",
    "Play in the joint: knocking in the steering wheel.")

PUMP = (0.300, -0.300, 0.550)
put(merge(c.cylinder("Power_steering_pump", PUMP, 0.050, 0.090, cols["Steering"], mats["Steering"], axis="Y"),
          [c.cylinder("_pul", (PUMP[0], PUMP[1] - 0.060, PUMP[2]), 0.062, 0.018, cols["Steering"],
                      mats["steel"], axis="Y")]),
    "Steering", S_IF + "; hydraulic power steering: " + S_CAR.split(":")[0],
    "power steering vane pump with pulley, driven by the engine's ribbed accessory belt",
    "Pump whining/squealing when turning (mainly on full lock or when cold) = low fluid, air in the system or a "
    "worn pump. Belt squealing when turning = loose/worn belt. Do not hold the steering on full lock for more "
    "than a few seconds (overheats the pump).")
RES = (0.200, -0.550, 0.720)
put(c.cylinder("Power_steering_reservoir", RES, 0.045, 0.100, cols["Steering"], mats["reservoir"], axis="Z"),
    "Steering", S_EST, "power steering fluid reservoir with MIN/MAX marks (position estimated)",
    "Dropping level = leak (hose, rack, pump). Foamy fluid = drawn-in air.")
put(tube("Power_steering_hose_intake", [(RES[0], RES[1], RES[2] - 0.050), (0.240, -0.470, 0.620),
                                    (0.290, -0.380, 0.580), (PUMP[0], PUMP[1] - 0.030, PUMP[2] + 0.050)],
         0.009, "Steering", mats["hose_ps"]),
    "Steering", S_EST, "suction hose from the reservoir to the pump",
    "Leaking suction hose: the pump draws in air – foam, whining.")
put(tube("Power_steering_hose_pressure", [(PUMP[0], PUMP[1] + 0.040, PUMP[2] - 0.030), (0.120, -0.220, 0.420),
                                       (-0.100, -0.190, 0.370), (-0.160, 0.050, 0.370),
                                       (RACK_X - 0.010, 0.215, RACK_Z + 0.055)],
         0.008, "Steering", mats["hose_ps"]),
    "Steering", S_EST, "high-pressure hose pump -> valve at the pinion (route estimated)",
    "Cracked or weeping pressure hose at the crimped joint: oil on the engine and under the car, suddenly heavy "
    "steering.")
put(tube("Power_steering_hose_return", [(RACK_X - 0.030, 0.265, RACK_Z + 0.060), (-0.200, 0.050, 0.420),
                                      (-0.120, -0.300, 0.460), (0.050, -0.500, 0.600),
                                      (RES[0] - 0.040, RES[1], RES[2] - 0.020)],
         0.007, "Steering", mats["hose_ps"]),
    "Steering", S_EST, "return hose valve -> reservoir (possibly via a cooling loop, not verified)",
    "Weeping return hose clips: slow fluid loss.")

# =================================================================================================
# REAR AXLE: twist beam (H), trailing arms, springs, dampers, stub axles
# =================================================================================================
PIV_X = -2.170
BEAM_X = -2.520
put(obox("Rear_beam", (BEAM_X, 0.0, 0.300), (0.080, 1.160, 0.080), "Rear_axle",
         rot=(0, math.radians(45), 0)),
    "Rear_axle", S_CAR, "V-section torsion beam welded to the arms (deformable H axle); ahead of it is the "
                            "petrol tank (Powertrain, x to -2.45); position and section estimated",
    ACC_R + "whether the axle is twisted (rear tyre wear, the car 'crabs' – rear wheels do not follow the front). "
            "Rear alignment is not adjustable on the Logan – a bent axle is replaced. Crack at the arm weld "
            "(rare).")
for s, sn in SIDES:
    n = "R" + sn
    right = sn == "R"
    piv = (PIV_X, s * 0.600, 0.330)
    put(rod(f"Bushing_arm_{sn}", (PIV_X, s * 0.565, 0.330), (PIV_X, s * 0.635, 0.330), 0.035,
            "Rear_axle", mats["rubber"]),
        "Rear_axle", S_EST, "front arm mounting - bushing in a body bracket",
        (ACC_R + "right bushing and bracket after a side impact into an obstacle. " if right else "")
        + "Torn bushing: the rear 'floats' and steers itself over bumps, knocking, worn rear tyres.")
    put(obox(f"Mount_arm_rear_{sn}", (PIV_X, s * 0.600, 0.385), (0.090, 0.100, 0.060), "Rear_axle"),
        "Rear_axle", S_EST, "bracket on the body floor, 2-3 bolts",
        "Corrosion of the bracket and its welds to the floor (check at the MOT).")
    arm_end = (RX + 0.020, s * 0.605, 0.300)
    put(rod(f"Arm_rear_{sn}", piv, arm_end, 0.030, "Rear_axle"),
        "Rear_axle", S_CAR, "trailing arm (part of the welded H axle)",
        (ACC_R + "bent right arm – after a side impact of the wheel into an obstacle it bends and the right rear "
                 "wheel has different camber/toe (wears the tyre on the edge). Measured during alignment. " if right else "")
        + "Corrosion of the arm and welds.")
    put(obox(f"Flange_arm_{sn}", (RX, s * 0.650, R), (0.120, 0.090, 0.120), "Rear_axle"),
        "Rear_axle", S_EST, "flange at the end of the arm: 4 bolts hold the stub axle and brake backing plate",
        (ACC_R + "right rear wheel run-out = bent flange/stub axle after an impact. " if right else "")
        + "Rusted flange bolts when replacing the backing plate.")
    put(obox(f"Bracket_damper_{sn}", (RX - 0.060, s * 0.615, 0.270), (0.050, 0.040, 0.090), "Rear_axle"),
        "Rear_axle", S_RSHOCK, "eye for the lower damper mounting on the arm behind the axle",
        "Rusted damper eye bolt – when replacing the damper it often has to be cut off.")
    put(rod(f"Pin_hub_{n}", (RX, s * 0.690, R), (RX, s * 0.774, R), 0.0125, "Rear_axle", mats["steel"]),
        "Rear_axle", S_DRUM, "stub axle; the bearing is part of the drum (drum with bearing, with magnetic "
                                 "ABS ring)",
        "Worn rear wheel bearing (in the drum – replace the whole drum or the bearing): humming, play. The stub "
        "axle nut is torqued and not reused.")

    # spring (separate from the damper on this axle), seats
    SPX, SPY = -2.585, 0.500
    put(rod(f"Cup_spring_rear_{sn}", (SPX, s * SPY, 0.315), (SPX, s * SPY, 0.325), 0.066, "Rear_axle"),
        "Rear_axle", S_EST, "lower spring seat on the axle (at the joint of arm and beam)",
        "Rusted-through seat: the spring sits crooked, creaking; check when replacing springs.")
    put(spring(f"Spring_rear_{sn}", (SPX, s * SPY, 0.325), (SPX, s * SPY, 0.555), 0.054, 0.0055, 5.0,
               "Rear_axle"),
        "Rear_axle", S_CAR, "coil spring separate from the damper (largus: essieu en H a ressorts "
                                "helicoidaux); diameter ~120, wire ~11, height and number of coils estimated",
        "Broken lower spring coil (common fault on older Logans): knocking at the rear, the rear sits lower on "
        "one side. Load (LPG + full boot) fatigues the springs.")
    put(rod(f"Upper_seat_spring_rear_{sn}", (SPX, s * SPY, 0.555), (SPX, s * SPY, 0.575), 0.060,
            "Rear_axle", mats["rubber"]),
        "Rear_axle", S_EST, "upper rubber spring seat in the body with a bump stop inside the spring",
        "Disintegrated rubber seat: creaking and knocking at the rear.")
    # damper behind the axle, leaned inward only (dx = body diameter)
    db = (RX - 0.060, s * 0.600, 0.250)
    dt = (RX - 0.060, s * 0.560, 0.740)
    put(rod(f"Damper_rear_{sn}", db, along(db, dt, 0.62), 0.019, "Rear_axle", seg=24),
        "Rear_axle", S_RSHOCK, "damper body 38 mm, eye at bottom; eye-to-stud length in the model 492 mm "
                                   "(catalogue 362-607)",
        "Leaked damper: the rear end bounces, knocking, wheels hop over bumps. Replace in pairs.", level=2)
    put(rod(f"Damper_rod_rear_{sn}", along(db, dt, 0.62), dt, 0.0055, "Rear_axle", mats["steel"]),
        "Rear_axle", S_RSHOCK, "11 mm piston rod, stud at top with rubbers in the body",
        "Worn top damper rubbers: knocking at the rear over small bumps.", level=2)

    # --- rear drum brake 203 / 234 x 76 ---------------------------------------------------------
    DO = HUB_R - 0.076               # drum open edge |y| = 0.702
    drum = lathe(f"Brake_drum_{n}", [(0.1015, DO), (0.117, DO), (0.117, DO + 0.046), (0.106, DO + 0.060),
                                        (0.080, DO + 0.064), (0.075, HUB_R), (0.030, HUB_R), (0.030, DO + 0.023),
                                        (0.042, DO + 0.023), (0.042, DO + 0.054), (0.1015, DO + 0.050)],
                 RX, R, s, "Brakes", seg=64)
    put(drum, "Brakes", S_DRUM, "drum with integrated bearing: inner 203, outer 234, height 76; inside a magnetic "
                               "ring for the ABS sensor",
        (ACC_R + "right rear drum/bearing run-out after a wheel impact. " if right else "")
        + "Worn drum (over max. diameter) or oval: pedal pulsing, weak handbrake. A rusted drum is hard to get "
          "off – release the handbrake, push the self-adjuster back through the hole. Humming = bearing in the "
          "drum.", level=2)
    SH = DO - 0.005                  # backing plate outer face
    put(rod(f"Shield_brake_{n}", (RX, s * (SH - 0.004), R), (RX, s * SH, R), 0.118, "Brakes", seg=48),
        "Brakes", S_SHOE, "brake backing plate (4 bolts with the stub axle to the arm flange), carries the wheel "
                         "cylinder, shoe anchor, cable grommet and ABS sensor",
        "Rusted-through backing plate: water and dirt into the brake.")
    SHOE_Y = DO + 0.024
    cz = R + 0.082
    put(rod(f"Brake_wheel_cylinder_{n}", (RX - 0.030, s * (SH + 0.016), cz), (RX + 0.030, s * (SH + 0.016), cz),
            0.0135, "Brakes"),
        "Brakes", S_SHOE, "wheel cylinder at the top of the backing plate, two pistons (19.05 or 20.6 by version)",
        "Stiff pistons or a leak: the wheel does not brake, greasy shoes (then replace), wet patch on the inner "
        "side of the wheel. Rusted pistons = rear brakes 'grab' or do not release.")
    for a0, a1, lbl in ((-70, 70, "front"), (110, 250, "rear")):
        a0r, a1r = math.radians(a0), math.radians(a1)
        lining = lathe(f"Brake_shoe_{lbl}_{n}", [(0.0965, SHOE_Y - 0.019), (0.1015, SHOE_Y - 0.019),
                                            (0.1015, SHOE_Y + 0.019), (0.0965, SHOE_Y + 0.019)],
                       RX, R, s, "Brakes", mats["rubber"], seg=64, a0=a0r, a1=a1r)
        web = lathe(f"_web{lbl}{n}", [(0.062, SHOE_Y - 0.002), (0.0965, SHOE_Y - 0.002),
                                      (0.0965, SHOE_Y + 0.002), (0.062, SHOE_Y + 0.002)],
                    RX, R, s, "Brakes", mats["steel"], seg=64, a0=a0r + 0.05, a1=a1r - 0.05)
        merge(lining, [web])
        put(lining, "Brakes", S_SHOE, "shoe 203 x 38 (Bosch): lining on a sheet-metal platform with a web; "
            + ("the handbrake lever pivots on the web of the rear shoe" if lbl == "rear"
               else "on the web of the front shoe is the toothed segment of the self-adjuster"),
            "Worn or greasy linings: weak handbrake, long lever travel. After replacing the shoes refit the lever "
            "and self-adjuster strut and adjust the cables.", level=2)
    y_lev = s * (SHOE_Y - 0.006)
    lev_top = (RX - 0.020, y_lev, R + 0.062)
    lev_bot = (RX - 0.042, y_lev, R - 0.058)
    put(plate(f"Lever_handbrake_{n}", lev_top, lev_bot, 0.016, 0.004, "Brakes", mats["steel"]),
        "Brakes", S_SHOE, "handbrake lever pivoting on the web of the rear shoe; cable eye at the bottom; when "
                         "applied, it pushes the front shoe through the strut and the rear shoe itself against "
                         "the drum (dimensions estimated)",
        "Rusted lever pivot: the handbrake does not hold or does not release; lever fitted wrongly after a shoe "
        "change.")
    put(plate(f"Spacer_adjuster_{n}", (RX + 0.050, y_lev, R + 0.048), (RX - 0.024, y_lev, R + 0.048),
              0.012, 0.006, "Brakes", mats["steel"]),
        "Brakes", S_SHOE, "strut with self-adjuster (toothed segment / pawl on the front shoe) under the wheel "
                         "cylinder; transfers the lever force and takes up the shoes (shape estimated)",
        "Rusted self-adjuster: the shoes do not take up, pedal travel and handbrake lever travel grow.")
    y_spr = s * (SHOE_Y + 0.008)
    put(spring(f"Spring_brake_shoe_upper_{n}", (RX + 0.040, y_spr, R + 0.062), (RX - 0.040, y_spr, R + 0.062),
               0.0045, 0.0011, 14, "Brakes", mats["spring"]),
        "Brakes", S_SHOE, "upper shoe return spring",
        "Broken return spring: the brake drags, the wheel heats up, or knocks in the drum.")
    put(spring(f"Spring_brake_shoe_lower_{n}", (RX + 0.040, y_spr, R - 0.070), (RX - 0.040, y_spr, R - 0.070),
               0.0045, 0.0011, 14, "Brakes", mats["spring"]),
        "Brakes", S_SHOE, "lower return spring by the shoe anchor",
        "Broken lower spring: the shoe comes loose and drags.")
    put(obox(f"Support_brake_shoe_{n}", (RX, s * (SH + 0.014), R - 0.086), (0.034, 0.028, 0.016), "Brakes"),
        "Brakes", S_SHOE, "anchor of the lower shoe ends on the backing plate",
        "Worn anchor: the shoes knock when changing direction of travel.")
    for sx, lbl in ((1, "front"), (-1, "rear")):
        hx = RX + sx * 0.072
        put(spring(f"Hold_down_spring_{lbl}_{n}", (hx, s * SH, R), (hx, s * (SHOE_Y + 0.004), R),
                   0.006, 0.0010, 5, "Brakes", mats["spring"]),
            "Brakes", S_SHOE, "hold-down spring with pin through the backing plate",
            "Missing hold-down spring: the shoe twists, drags.")
    entry = (RX - 0.040, s * SH, R - 0.050)
    put(tube(f"End_cable_{n}", [entry, (RX - 0.041, s * (SH + 0.012), R - 0.055), lev_bot],
             0.002, "Brakes", mats["hand_cable"], smooth=False),
        "Brakes", S_EST, "handbrake cable end in the drum: the outer sheath ends in the backing plate, the cable "
                        "with its nipple in the lever eye (grommet position estimated)",
        "Cable rusted in the backing plate grommet: the handbrake does not hold or the wheel stays partly braked.")
    put(rod(f"Sensor_ABS_{n}", (RX - 0.030, s * 0.672, R + 0.040), (RX - 0.030, s * 0.700, R + 0.040), 0.009, "Brakes"),
        "Brakes", S_DRUM + " (drum with ABS ring)", "rear wheel speed sensor in the backing plate/stub axle, "
                                                     "reads the magnetic ring of the bearing in the drum "
                                                     "(position estimated)",
        "Faulty sensor or damaged magnetic ring (when replacing the drum choose one 'with ABS'): ABS warning "
        "light.")
    put(tube(f"Cable_sensor_ABS_{n}", [(RX - 0.030, s * 0.672, R + 0.040), (RX - 0.010, s * 0.620, 0.330),
                                        (-2.400, s * 0.580, 0.340), (-2.300, s * 0.520, 0.380)],
             0.003, "Brakes", mats["cable"]),
        "Brakes", S_EST, "sensor cable along the arm to the connector under the body",
        "Chafed cable at the arm: intermittent ABS warning light.")
    # hose body -> arm, rigid pipe on the arm -> wheel cylinder
    hb = (-2.440, s * 0.470, 0.370)
    ha = (-2.470, s * 0.590, 0.345)
    put(tube(f"Brake_hose_{n}", [hb, (-2.450, s * 0.530, 0.375), ha], 0.005, "Brakes", mats["rubber"]),
        "Brakes", S_FHOSE, "rear flexible hose 330 mm from the body to the arm; route estimated",
        "Cracked hose: leak, soft pedal.")
    put(tube(f"Brake_piping_arm_{n}", [ha, (-2.560, s * 0.615, 0.335), (RX + 0.040, s * 0.640, R + 0.060),
                                            (RX + 0.010, s * (SH - 0.006), cz)], 0.003, "Brakes", mats["piping"]),
        "Brakes", S_EST, "steel pipe along the arm to the wheel cylinder",
        "Corroded pipe on the arm: fluid leak – check at the MOT.")

# =================================================================================================
# BRAKES: servo, master cylinder, ABS unit, lines, handbrake
# =================================================================================================
SERVO = (-0.450, 0.360, 0.720)
put(flat_caps(c.cylinder("Brake_booster", SERVO, 0.115, 0.170, cols["Brakes"], mats["Brakes"], axis="X", segments=48)),
    "Brakes", S_IF, "vacuum booster on the bulkhead on the driver's side, Ø 230 (interface); depth estimated; "
                   "vacuum from the intake (hose = Powertrain)",
    "Leaking diaphragm or vacuum hose/non-return valve: hard pedal, hissing at the pedal, drawn-in air may upset "
    "the engine idle.")
put(rod("Brake_master_cylinder", (-0.365, 0.360, 0.720), (-0.200, 0.360, 0.720), 0.022, "Brakes"),
    "Brakes", S_EST, "tandem master cylinder, two diagonal circuits (front left+rear right, front right+rear "
                    "left); length estimated",
    "Worn seals: the pedal slowly sinks when held, fluid is lost without a visible leak.")
put(obox("Reservoir_brake_fluid", (-0.270, 0.360, 0.790), (0.110, 0.080, 0.070), "Brakes", mats["reservoir"]),
    "Brakes", S_EST, "reservoir with level sensor (brake warning light)",
    "Dropping level = worn pads or a leak. Change the fluid every 2 years (absorbs moisture, boils).")
ABS = (-0.300, 0.560, 0.560)
abs_u = obox("ABS_unit", ABS, (0.130, 0.110, 0.100), "Brakes")
merge(abs_u, [obox("_abs_ecu", (ABS[0], ABS[1] - 0.070, ABS[2]), (0.110, 0.030, 0.090), "Brakes", mats["cable"]),
              c.cylinder("_abs_engine", (ABS[0], ABS[1] + 0.080, ABS[2]), 0.035, 0.050, cols["Brakes"],
                         mats["steel"], axis="Y")])
put(abs_u, "Brakes", S_EST, "ABS hydraulic unit (valves + pump with motor) with attached control unit; brake force "
                           "distribution (EBD) is electronic - there is no mechanical regulator. POSITION "
                           "ESTIMATED, verify on the car (I found no source with the position)",
    "ABS warning light: most often a wheel sensor or its cable, then the unit connector (corrosion), rarely the "
    "control unit (dry joints). Bleeding after replacing the unit needs diagnostics.")
for k, y in ((1, 0.345), (2, 0.375)):
    put(tube(f"Brake_piping_HV_ABS_{k}", [(-0.260 - 0.03 * k, y, 0.700), (-0.280 - 0.01 * k, 0.450, 0.640),
                                            (ABS[0] - 0.02 * k, ABS[1] - 0.055, ABS[2] + 0.040)],
             0.003, "Brakes", mats["piping"]),
        "Brakes", S_EST, f"circuit {k}: master cylinder -> ABS unit",
        "Corrosion or leaking union nuts: fluid leak.")
LPF = (-0.060, 0.560, 0.600)       # front hose body bracket (|y|)
put(tube("Brake_piping_FL", [(ABS[0] + 0.065, ABS[1], ABS[2] + 0.020), (-0.180, 0.580, 0.600), LPF],
         0.003, "Brakes", mats["piping"]),
    "Brakes", S_EST, "ABS -> front left (to the hose)", "Corrosion, leak.")
put(tube("Brake_piping_FR", [(ABS[0], ABS[1] - 0.050, ABS[2] + 0.050), (-0.420, 0.400, 0.585),
                                (-0.520, 0.250, 0.580), (-0.530, -0.250, 0.580), (-0.300, -0.540, 0.600),
                                mirror(LPF, -1)], 0.003, "Brakes", mats["piping"]),
    "Brakes", S_EST, "ABS -> front right, across the bulkhead below the booster (route estimated)",
    "Corrosion, leak.")
for sn, s in (("L", 1), ("R", -1)):
    yrun = 0.500 if s > 0 else 0.520
    pts = [(ABS[0] - 0.060, ABS[1] - 0.030, ABS[2] - 0.050), (-0.500, 0.540, 0.400), (-0.650, yrun, 0.205),
           (-1.650, yrun, 0.200), (-2.380, yrun, 0.200)]
    if s < 0:
        pts += [(-2.420, 0.300, 0.195), (-2.420, -0.300, 0.195)]
    pts += [(-2.430, s * 0.470, 0.300), (-2.440, s * 0.470, 0.370)]
    put(tube(f"Brake_piping_R{sn}", pts, 0.003, "Brakes", mats["piping"]),
        "Brakes", S_EST, "ABS -> rear " + ("left" if s > 0 else "right (across below the tank)")
        + " under the floor on the left, from ~0.20; route estimated",
        "Corrosion of the steel pipes under the floor (salt): leak, sinking pedal. Check at the MOT.")

# handbrake: lever = Body (Interior); here the primary cable, equaliser and two rear cables
put(tube("Cable_handbrake_primarni", [(-1.300, 0.000, 0.300), (-1.340, 0.060, 0.220), (-1.420, 0.100, 0.195),
                                        (-1.550, 0.100, 0.190)], 0.004, "Brakes", mats["hand_cable"]),
    "Brakes", S_EST, "primary rod/cable from the lever (under the tunnel) to the equaliser; lever position "
                    "estimated",
    "Snapped or rusted primary cable: the lever goes up with no resistance.")
EQ = (-1.565, 0.100, 0.190)
put(obox("Equaliser_handbrake", EQ, (0.030, 0.080, 0.020), "Brakes"),
    "Brakes", S_EST, "equaliser with adjusting nut (adjusts the handbrake; on the Logan also accessible from the "
                    "lever inside the cabin - not verified)",
    "Rusted adjusting nut: the handbrake cannot be adjusted. Many lever clicks = stretched cables or shoes not "
    "taken up.")
for sn, s in (("L", 1), ("R", -1)):
    put(tube(f"Cable_handbrake_{sn}", [(EQ[0] - 0.015, EQ[1] + s * 0.035, EQ[2]), (-1.680, s * 0.450, 0.200),
                                         (-2.100, s * 0.560, 0.260), (-2.400, s * 0.640, 0.290),
                                         (RX - 0.040, s * (HUB_R - 0.081 - 0.010), R - 0.050)],
             0.004, "Brakes", mats["hand_cable"]),
        "Brakes", S_EST, "rear cable in its sheath from the equaliser along the arm into the drum backing plate; "
                        "length without a source",
        "Cable rusted in its sheath (at the arm and in the backing plate): the handbrake does not brake or the "
        "wheel stays partly braked (rear wheel heats up). Stretched cable: long lever travel.")

# =================================================================================================
for o in list(bpy.data.objects):
    if o.name.startswith("_"):
        bpy.data.objects.remove(o)
c.save(os.path.join(ROOT, "parts", "Chassis_L2.blend"))
counts = {n: len(cols[n].objects) for n in GROUP}
lvl2 = sum(1 for o in bpy.data.objects if o.get("level") == 2)
print("Chassis L2 OK", counts, "total", sum(counts.values()), "at L2", lvl2)
print("UNTAGGED", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and "system" not in o])
print("NO FAULTS", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and not o.get("faults")])
ln = (Vector(STRUT_B) - Vector(STRUT_A)).length
print(f"LENGTHS strut {ln*1000:.0f} mm, rear damper {(Vector(db)-Vector(dt)).length*1000:.0f} mm")

c.preview(os.path.join(ROOT, "renders", "Chassis_L2.png"))
c.preview(os.path.join(ROOT, "renders", "Chassis_L2_underside.png"), view=(0.6, -1.0, -0.6))


def closeup(path, names_hidden, frame_prefixes, view, distance=3.6):
    hid = [bpy.data.objects[nm] for nm in names_hidden]
    for o in hid:
        o.hide_render = True
    only = [o for o in bpy.data.objects if o.type in {"MESH", "CURVE"} and not o.hide_render
            and any(o.name.endswith(p) for p in frame_prefixes)
            and not o.name.startswith(("Brake_piping_F", "Brake_piping_R"))]
    c.preview(path, view=view, only=only, distance=distance)
    for o in hid:
        o.hide_render = False


# right front corner (the side that hit the guard rail), seen from outside right, wheel removed
closeup(os.path.join(ROOT, "renders", "Chassis_L2_front_corner.png"), ["Tyre_FR", "Wheel_rim_FR"],
        ["_FR"], view=(0.35, -1.0, 0.35))
# left rear drum mechanism, drum and wheel removed, seen from outside left
closeup(os.path.join(ROOT, "renders", "Chassis_L2_rear_drum.png"),
        ["Tyre_RL", "Wheel_rim_RL", "Brake_drum_RL"], ["_RL"], view=(0.05, 1.0, 0.05), distance=3.0)
