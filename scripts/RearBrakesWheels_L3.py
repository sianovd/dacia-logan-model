"""Level 3, work package RearBrakesWheels: rear axle, brakes and wheels of the Logan MCV II (K52).

Self-contained (helpers copied from Chassis_L2.py, which built these systems at L2). Builds only
the collections Rear_axle, Brakes and Wheels. What changed against L2 and why is in
status/L3_RearBrakesWheels.md; the dimension rows are in reference/L3_RearBrakesWheels.csv.

Main findings that change the model (all for the MCV II = K52 with D4F 732/734):
- front discs are 258 x 22 ventilated, height 44 (TRW DF6534, Meyle 16-15 521 0034/PD list the
  MCV II 1.2 D4F 732/734 from 02.2013; the sedan 1.2 lists 259 x 12 solid, ABS 17619);
- rear drums are 9 inch: inner 228.6 (renaultbook spec K52: 227.6, wear limit 229.5), outer 261,
  height 89, wheel cylinder 19 mm, shoes 228 x 42 (Brembo MCV II pages, Blue Print ADBP470023);
- the rear dampers of the MCV II are not the sedan's (TRW JGT1340T does not list MCV II; Meyle
  16-26 725 0008 with OE 8200742812... does), springs differ too (MCV II rear 315 x 104 x 12.2
  for heavier engines, KYB RA5380; the D4F part was not found);
- handbrake: two cables straight from the lever, adjusting nut at the lever under the console
  (renaultbook "parking brake cables"), no under-floor equaliser.

Run:  blender -b --factory-startup --python scripts/RearBrakesWheels_L3.py
Out:  parts/RearBrakesWheels_L3.blend, renders/RearBrakesWheels_L3*.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Euler, Vector, geometry  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
PACKAGE = "RearBrakesWheels"
GROUP = tuple(c.PACKAGES[PACKAGE])          # ("Rear_axle", "Brakes", "Wheels")

# --- sources --------------------------------------------------------------------------------------
RB = "https://www.renaultbook.ru/en/Logan/2/chassis/brake"
S_EST = "estimate based on the layout of the Renault/Dacia B0 platform and catalogue part photos"
S_CAR = ("https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/12+16v+75ch-1106475.html: "
         "track 1493/1476, H-type torsion beam rear axle with coil springs, steel wheels")
S_WHEEL = ("https://koleso.ee/en/valuveljed/dacia/logan-mcv/953/l52-k52-2013-2017/1887: Logan MCV II (L52/K52) "
           "2013-2017 OE 185/65R15 88T on 6Jx15 ET40, 4x100, DIA 60.1, M12x1.5 bolts, 105 Nm; "
           "https://www.auto-data.net/en/x-23637: MCV II 1.2 75 rim 6J x 15")
S_BOLT = (S_WHEEL + "; 17 mm spanner: Logan II wheel bolt catalogues (autopartspro, FEBI) - not verified on the "
                    "car")
S_DISC = ("258 x 22 ventilated, height 44, min. 19.8, centring 61, 2 holes 8.5 for retaining screws: TRW DF6534 "
          "https://www.winparts.co.uk/brake-system/brake-discs/c632/brake-disc-df6534-trw/p445355.html (LOGAN MCV "
          "II 1.2 D4F 732/734 from 02.2013) and Meyle 16-15 521 0034/PD "
          "https://www.winparts.co.uk/brake-system/brake-discs/c632/brake-disc-meyle-pd-quality-16-15-521-0034-pd/p1193090.html; "
          "Brembo MCV II 1.2 lists only 258x22 (dated from 06/2016) "
          "https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2/000059714-1; the sedan 1.2 has "
          "259x12 solid (ABS 17619, winparts p92734) - not listed for the MCV")
S_PAD = ("Brembo P 68 059: 140 x 18 (height 40-42), Teves, no indicator, until 04/2015; ATE floating caliper 1 "
         "piston 48 (F 68 130/131 until 03/2015) - "
         "https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1")
S_CALIPER = S_PAD + "; caliper make-up (guide pins, bleed nipple, bolts): " + RB + "/peredniy-diskovyy-tormoznoy-mehanizm"
S_FHOSE = ("front hose 476 mm F10x1/M10x1 (Brembo T 68 091), hose-pipe 14 Nm (" + RB +
           "/specifikaciya-tormoznoy-sistemy) - https://www.bremboparts.com/europe/en/catalogue/"
           "dacia-logan-mcv-ii-1-2/000059714-1")
S_RHOSE = ("rear hose 330 mm F10x1/F10x1 (Brembo T 68 060), pipe held on the arm by clips, joints 14 Nm (" + RB + "/snyatie-i-ustanovka-tormoznyh-truboprovodov-s-balki-zadnego-mosta)")
S_DRUM = ("K52 (MCV II): drum inner 227.6 (limit 229.5), wheel cylinder 19, lining 4.85 - " + RB +
          "/specifikaciya-tormoznoy-sistemy; Brembo 14.E312.60 (with ABS): 228.6, inner height 52.3, overall 89, "
          "with bearing - https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2/000059714-1; "
          "outer diameter 261: Blue Print ADBP470023 "
          "https://spareto.com/products/blue-print-brake-drum/adbp470023")
S_SHOE = ("shoes 228 x 42 Bosch (Brembo K 68 077, MCV II) / 230 x 43 (S 68 546), wheel cylinder 19 (" + RB +
          "/specifikaciya-tormoznoy-sistemy; Brembo A 12 B80 19,05); mechanism components: " + RB +
          "/zadniy-barabannyy-tormoznoy-mehanizm")
S_RSHOCK = ("the MCV II has a different rear damper from the sedan: TRW JGT1340T (sedan) does not list the MCV II "
            "(https://www.winparts.co.uk/drivetrain-suspension/shock-absorbers-coil-springs/shock-absorbers/c10/shock-absorber-trw-twin-jgt1340t/p626070.html), "
            "Meyle 16-26 725 0008 with OE 8200742812 lists MCV II 1.2 D4F 732/734 "
            "(https://www.winparts.co.uk/drivetrain-suspension/shock-absorbers-coil-springs/shock-absorbers/c10/shock-absorber-meyle-original-quality-16-26-725-0008/p1234626.html); "
            "KYB 343418 with the same OE: length 365, pin at top, eye at bottom "
            "(https://spareto.com/products/kyb-shock-absorber/343418); piston rod 11 (Monroe G1137, Logan MCV) "
            "https://spareto.com/products/monroe-shock-absorber/g1137")
S_RSPRING = ("MCV II rear spring (heavier engines): length 315, outer diameter 103-104, wire 12.2 - KYB RA5380 "
             "https://spareto.com/products/kyb-coil-spring/ra5380 (D4F not on the list: "
             "https://www.winparts.eu/drivetrain-suspension/shock-absorbers-coil-springs/coil-spring-leaf-springs/c470/chassis-spring-ra5380-kayaba/p1561825.html); "
             "spring for the D4F not found")
S_HYD = (RB + "/specifikaciya-tormoznoy-sistemy: master cylinder 22.2, stroke 36; ABS unit bracket 8 Nm, body 21 "
              "Nm, pipes into the unit 14 Nm, joints under the body 10 Nm; diagonal circuits: " + RB +
         "/tormoznaya-sistema-obschie-svedeniya; 4.75 mm pipes: " + RB + "/remont-tormoznyh-truboprovodov")
S_ABS = (RB + "/snyatie-i-ustanovka-gidroelektronnogo-bloka-upravleniya: connector (1), pipe unions (2), after "
              "fitting bleed and verify with a diagnostic tool; torques see S_HYD. POSITION without a source")
S_SERVO = (RB + "/snyatie-i-ustanovka-vakuumnogo-usilitelya-tormozov: non-return valve in the booster, booster "
                "nuts are undone from the cabin (they also hold the pedal bracket), pushrod dimension X1 155.55 "
                "mm; centre and diameter 230: INTERFACES.md")
S_SENS = ("the sensor connector is in the wheel arch behind the arch liner, cable in holders (" + RB +
          "/snyatie-i-ustanovka-perednego-kolesnogo-datchika, " + RB +
          "/snyatie-i-ustanovka-zadnego-kolesnogo-datchika); exact position of sensor and connector estimated")
S_HB = (RB + "/tormoznaya-sistema-stoyanochnyy-tormoz: cables run from the lever in the cabin to the levers in "
             "the drums, outer sheath held in the backplate, in holders on the body; adjusting nut at the lever "
             "under the centre console; route under the car estimated")
S_IF = "INTERFACES.md (fixed interface point between groups)"

# --- key positions (m) ----------------------------------------------------------------------------
R = c.WHEEL_RADIUS
FY = c.TRACK_FRONT / 2              # 0.7465
RY = c.TRACK_REAR / 2               # 0.738
RX = -c.WHEELBASE
ET = 0.040
HUB_F = FY + ET                     # front wheel mounting face = outer face of the disc hat
HUB_R = RY + ET                     # rear wheel mounting face = outer face of the drum
SIDES = ((1, "L"), (-1, "R"))       # +Y = left = driver side (LHD)
STRUT_A = (0.0, 0.622, 0.390)       # front strut axis (FrontAxle owns the strut; used for the hose clip)
STRUT_B = (0.0, 0.560, 0.850)
K9 = 0.1143 / 0.1015                # 9-inch drum against the L2 8-inch mechanism

ACC_R = ("After an accident check: ")

c.reset_scene()
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
mats["tyre"] = c.material("Wheel_tyre", (0.04, 0.04, 0.04, 1.0), roughness=0.8)
mats["rim"] = c.material("Wheel_rim", (0.42, 0.43, 0.45, 1.0), metallic=0.6, roughness=0.4)
mats["hubcap"] = c.material("Wheel_hubcap", (0.62, 0.63, 0.66, 1.0), metallic=0.2, roughness=0.5)
mats["spring"] = c.material("Spring", (0.75, 0.80, 0.30, 1.0))
mats["rubber"] = c.material("Rubber", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mats["piping"] = c.material("Brake_piping", (0.95, 0.55, 0.20, 1.0), metallic=0.5)
mats["hand_cable"] = c.material("Cable_handbrake", (0.95, 0.85, 0.15, 1.0))
mats["steel"] = c.material("Steel_light", (0.70, 0.72, 0.75, 1.0), metallic=0.7, roughness=0.35)
mats["bolt"] = c.material("Bolt", (0.85, 0.80, 0.55, 1.0), metallic=0.8, roughness=0.3)
mats["spring"] = c.material("Spring_brake_shoe", (0.20, 0.45, 0.95, 1.0))
mats["cable"] = c.material("Cable_ABS", (0.05, 0.05, 0.05, 1.0))
mats["connector"] = c.material("Connector", (0.70, 0.15, 0.75, 1.0))     # connectors purple, as in Powertrain
mats["reservoir"] = c.material("Reservoir", (0.92, 0.90, 0.80, 1.0))
mats["aluminium"] = c.material("Aluminium", (0.80, 0.80, 0.82, 1.0), metallic=0.6, roughness=0.4)


def put(obj, system, source=S_EST, note="", faults="", level=1):
    c.tag(obj, system, level, source, note, faults)
    return obj


# --- geometry helpers (from Chassis_L2.py) ---------------------------------------------------------
def flat_caps(obj, smooth=True):
    for p in obj.data.polygons:
        p.use_smooth = smooth and len(p.vertices) == 4
    return obj


def _finish(name, bm, system, mat, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])
    return flat_caps(obj, smooth)


def rod(name, p1, p2, r, system, mat=None, seg=16, r2=None):
    """Cylinder (or cone with r2) from point p1 to point p2; seg=6 gives a hex head or nut."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2,
                          depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    for v in bm.verts:
        v.co = rot @ v.co + (p1 + p2) / 2
    return _finish(name, bm, system, mat, smooth=seg > 8)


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


def prism(name, poly_xz, y0, y1, system, mat=None):
    """Profile in the XZ plane extruded along Y from y0 to y1 (open beam sections)."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in poly_xz]
    b = [bm.verts.new((x, y1, z)) for x, z in poly_xz]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(poly_xz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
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


def curve_length(obj):
    """Length of a tube's centre line (Bezier sampled), to compare hoses with catalogue lengths."""
    sp = obj.data.splines[0]
    if sp.type != "BEZIER":
        pts = [Vector(p.co[:3]) for p in sp.points]
        return sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
    total = 0.0
    bps = sp.bezier_points
    for i in range(len(bps) - 1):
        seg = geometry.interpolate_bezier(bps[i].co, bps[i].handle_right, bps[i + 1].handle_left, bps[i + 1].co, 64)
        total += sum((seg[k + 1] - seg[k]).length for k in range(len(seg) - 1))
    return total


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


def bolt(name, head_c, tip, head_r, shank_r, head_len, system, mat=None):
    """Hex-head bolt: head centred at head_c, shank to tip (helper for the repair detail)."""
    head_c, tip = Vector(head_c), Vector(tip)
    d = (tip - head_c).normalized()
    h = rod(name, tuple(head_c - d * head_len / 2), tuple(head_c + d * head_len / 2), head_r, system,
            mat or mats["bolt"], seg=6)
    return merge(h, [rod("_sh" + name, tuple(head_c), tuple(tip), shank_r, system, mat or mats["bolt"], seg=10)])


def along(p1, p2, f):
    p1, p2 = Vector(p1), Vector(p2)
    return tuple(p1 + (p2 - p1) * f)


def strut_at(s, z):
    a, b = Vector(STRUT_A), Vector(STRUT_B)
    p = a + (b - a) * ((z - a.z) / (b.z - a.z))
    return (p.x, s * p.y, p.z)


def mirror(p, s):
    return (p[0], s * p[1], p[2])


def polar(x0, z0, th, r, t):
    """Point at radius r and tangential offset t around a transverse axis at (x0, z0), angle th."""
    return (x0 + r * math.cos(th) - t * math.sin(th), z0 + r * math.sin(th) + t * math.cos(th))


def lbox(name, x0, s, th, r, t, y0, y1, dr, dt, system, mat=None):
    """Box in the wheel plane: radial size dr, tangential dt, from |y| y0 to y1 (caliper parts)."""
    x, z = polar(x0, R, th, r, t)
    return obox(name, (x, s * (y0 + y1) / 2, z), (dr, abs(y1 - y0), dt), system, mat, rot=(0, -th, 0))


def lpt(x0, s, th, r, t, y):
    x, z = polar(x0, R, th, r, t)
    return (x, s * y, z)


# =================================================================================================
# WHEELS: 185/65 R15 88T on 6J x 15 ET40 steel rims, 4 x M12x1.5 bolts, hub caps
# =================================================================================================
TYRE = [(0.1905, -0.076), (0.215, -0.088), (0.250, -0.0925), (0.285, -0.088), (0.304, -0.072),
        (0.3108, -0.050), (0.3108, 0.050), (0.304, 0.072), (0.285, 0.088), (0.250, 0.0925),
        (0.215, 0.088), (0.1905, 0.076)]
RIM_OUT = [(0.2075, -0.086), (0.1905, -0.079), (0.1905, -0.052), (0.172, -0.036), (0.172, 0.012),
           (0.1905, 0.030), (0.1905, 0.079), (0.2075, 0.086)]
RIM = RIM_OUT + [(r - 0.004, d) for r, d in reversed(RIM_OUT)]
BOLT_ANG = [math.pi / 4 + k * math.pi / 2 for k in range(4)]     # bolt holes on PCD 100


def rim(name, x, yc, s):
    """Steel rim 6J x 15 ET40: barrel + dished centre (bore 60.1, 4 holes on PCD 100)."""
    barrel = lathe(name + "_rim", [(r, yc + d) for r, d in RIM], x, R, s, "Wheels", mats["rim"])
    hub = yc + ET
    prof = [(0.0301, hub + 0.004), (0.072, hub + 0.004), (0.092, hub + 0.024), (0.150, hub + 0.024),
            (0.172, hub - 0.026), (0.172, hub - 0.030), (0.148, hub + 0.020), (0.094, hub + 0.020),
            (0.074, hub), (0.0301, hub)]
    disc = lathe(name, prof, x, R, s, "Wheels", mats["rim"], seg=64)
    cutters = []
    for k, a in enumerate(BOLT_ANG):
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
        hub = yc + ET
        t = lathe(f"Tyre_{n}", [(r, yc + d) for r, d in TYRE], x, R, s, "Wheels", mats["tyre"], smooth=True)
        acc = (ACC_R + "tyre sidewalls (bulge, cut from an obstacle) and wear on the inner edge = bent axle part. ") if sn == "R" else ""
        put(t, "Wheels", S_WHEEL, "185/65 R15 88T (OE for Logan MCV II per koleso.ee); simplified profile, no "
                                "tread; centre = half of the track",
            acc + "Tyre age (DOT on the sidewall, hardens after 6–8 years), sidewall cracks. Wear on one edge = "
                  "alignment or play in the ball joints; scalloped patches = dampers; in the middle = "
                  "overinflated. Pressure 2.0 bar (koleso.ee) – exactly per the label in the driver's door; LPG "
                  "tank and full boot = the higher value for load.", level=2)
        d = rim(f"Wheel_rim_{n}", x, yc, s)
        acc = (ACC_R + "rim run-out (lip bent after hitting an obstacle) – steering wheel or body vibration "
                       "around 80–110 km/h. ") if sn == "R" else ""
        put(d, "Wheels", S_WHEEL, "pressed steel wheel 6J x 15 ET40 (koleso.ee: OE, ET38-42 permitted); rim + "
                                "pressed centre, bore 60.1, 4 holes on 100 PCD; 6 vent windows (number and shape "
                                "estimated). Permissible 5.0-6.0J. Bolts, valve and wheel trim are separate "
                                "objects",
            acc + "Bent wheel: vibration at a certain speed, slow deflation. Corrosion of the rim flange: tyre "
                  "leaks. When swapping tyres, clean the seating face on the drum/disc with a wire brush.", level=3)
        # 4 wheel bolts M12x1.5, hex 17, cone seat, into the hub flange (front) / the drum (rear)
        bolts = []
        for k, a in enumerate(BOLT_ANG):
            bx, bz = x + 0.050 * math.cos(a), R + 0.050 * math.sin(a)
            b = bolt(f"_wb{n}{k}", (bx, s * (hub + 0.010), bz), (bx, s * (hub - 0.024), bz),
                     0.0098, 0.006, 0.012, "Wheels")
            b = merge(b, [rod(f"_wbc{n}{k}", (bx, s * (hub + 0.004), bz), (bx, s * (hub + 0.0035), bz), 0.0095,
                              "Wheels", mats["bolt"], r2=0.0065)])
            bolts.append(b)
        wb = bolts[0]
        merge(wb, bolts[1:])
        wb.name = f"Wheel_bolts_{n}"
        put(wb, "Wheels", S_BOLT, "4 wheel bolts M12x1.5 with conical seat, 17 mm hexagon head; at the front they "
                                "screw into the hub flange through the disc hat, at the rear straight into the "
                                "drum; 105 Nm",
            "Rusted or overtightened bolts (with an impact gun) – to undo use a 17 mm spanner with a long bar, "
            "tighten with a torque wrench to 105 Nm crosswise and retighten after 50 km. Damaged thread in the "
            "drum = replace the drum (the thread is in it). Locking wheel bolt with key, if the car has one: keep "
            "the key in the car.",
            level=3)
        # tyre valve in the rim well (position estimate)
        va = math.radians(100)
        put(rod(f"Inflation_valve_{n}", (x + 0.170 * math.cos(va), s * (hub - 0.028), R + 0.170 * math.sin(va)),
                (x + 0.158 * math.cos(va), s * (hub + 0.040), R + 0.158 * math.sin(va)), 0.0055, "Wheels",
                mats["rubber"], seg=12),
            "Wheels", S_EST, "rubber valve in the rim recess (on cars without TPMS - the 2014 Logan has no TPMS); "
                           "position estimated",
            "Cracked rubber valve: slow deflation (soapy water test); replaced when changing tyres.")
        # plastic hub cap (enjoliveur) over the steel rim - trim level of the real car unverified
        cap = [(0.032, hub + 0.032), (0.140, hub + 0.036), (0.176, hub + 0.047), (0.184, hub + 0.050),
               (0.184, hub + 0.053), (0.175, hub + 0.050), (0.140, hub + 0.039), (0.032, hub + 0.035)]
        put(lathe(f"Hubcap_{n}", cap, x, R, s, "Wheels", mats["hubcap"], seg=64, smooth=True),
            "Wheels", "estimate; must be verified with a photo of the wheel (steel wheel with trim, or alloy wheel)",
            "plastic 15\" wheel trim over the steel wheel, held by a wire ring behind the rim flange; shape "
            "estimated. If the car has alloy wheels, there is no trim",
            "Lost or cracked wheel trim (kerb strike) – cosmetic; when removing, lever evenly, it is held by a "
            "wire ring.")

# =================================================================================================
# REAR AXLE: H-section twist beam (open V profile), trailing arms, springs, dampers, stub axles
# =================================================================================================
PIV_X = -2.170
BEAM_X = -2.505
V = [(BEAM_X, 0.338), (BEAM_X + 0.040, 0.266), (BEAM_X + 0.035, 0.266), (BEAM_X, 0.330),
     (BEAM_X - 0.035, 0.266), (BEAM_X - 0.040, 0.266)]
put(prism("Rear_beam", V, -0.575, 0.575, "Rear_axle"),
    "Rear_axle", S_CAR, "open V-section torsion crossmember (apex up) welded to the arms - H-type torsion "
                            "beam axle; behind the fuel tank (Powertrain, x to -2.42); sheet thickness ~5 and "
                            "position estimated",
    ACC_R + "whether the axle is twisted (rear tyre wear, the car \"crabs\" – rear wheels do not follow the "
            "front). Rear geometry is not adjustable on the Logan – a bent axle is replaced complete. Crack at "
            "the arm weld (rare).")
for s, sn in SIDES:
    n = "R" + sn
    right = sn == "R"
    piv = (PIV_X, s * 0.600, 0.330)
    put(merge(rod(f"Bushing_arm_{sn}", (PIV_X, s * 0.565, 0.330), (PIV_X, s * 0.635, 0.330), 0.035,
                  "Rear_axle", mats["rubber"]),
              [rod(f"_sbb{sn}", (PIV_X, s * 0.545, 0.330), (PIV_X, s * 0.655, 0.330), 0.006, "Rear_axle",
                   mats["bolt"])]),
        "Rear_axle", S_EST, "front arm mounting - bushing in a body bracket, transverse bolt",
        (ACC_R + "right bushing and bracket after a side impact into an obstacle. " if right else "")
        + "Torn bushing: the rear end \"floats\" and steers over bumps, knocking, worn rear tyres. Tighten the "
          "bushing bolt only with the car on its wheels (otherwise the rubber is preloaded).")
    put(obox(f"Mount_arm_rear_{sn}", (PIV_X, s * 0.600, 0.385), (0.090, 0.100, 0.060), "Rear_axle"),
        "Rear_axle", S_EST, "bracket on the body floor",
        "Corrosion of the bracket and its welds to the floor (check at the MOT).")
    put(merge(bolt(f"Bolts_mount_arm_{sn}", (PIV_X + 0.030, s * 0.600, 0.410), (PIV_X + 0.030, s * 0.600, 0.445),
                   0.008, 0.005, 0.008, "Rear_axle"),
              [bolt(f"_kb2{sn}", (PIV_X - 0.030, s * 0.600, 0.410), (PIV_X - 0.030, s * 0.600, 0.445), 0.008, 0.005,
                    0.008, "Rear_axle")]),
        "Rear_axle", S_EST, "2 bracket bolts into the floor (number and size estimated)",
        "Rusted bracket bolts – spray with penetrant before undoing, heads often rounded.")
    arm_end = (RX + 0.030, s * 0.605, 0.300)
    put(rod(f"Arm_rear_{sn}", piv, arm_end, 0.030, "Rear_axle", seg=8),
        "Rear_axle", S_CAR, "trailing arm (part of the welded H-type axle), closed section; cross-section "
                                "estimated",
        (ACC_R + "bent right arm – after a side impact of the wheel into an obstacle it bends and the right rear "
                 "wheel has different camber/toe (wears the tyre on the edge). Measured during alignment. " if right else "")
        + "Corrosion of the arm and welds.")
    put(obox(f"Flange_arm_{sn}", (RX, s * 0.653, R), (0.120, 0.046, 0.120), "Rear_axle"),
        "Rear_axle", S_EST, "flange at the end of the arm: 4 bolts hold the stub axle with the brake "
                                "backplate",
        (ACC_R + "right rear wheel run-out = bent flange/stub axle after an impact. " if right else "")
        + "Rusted flange bolts when replacing the backing plate.")
    put(obox(f"Bracket_damper_{sn}", (RX - 0.075, s * 0.615, 0.255), (0.040, 0.040, 0.070), "Rear_axle"),
        "Rear_axle", S_RSHOCK, "lug for the lower damper eye behind the wheel axis (welded to the arm flange)",
        "Rusted damper eye bolt – when replacing the damper it often has to be cut off.")
    put(rod(f"Pin_hub_{n}", (RX, s * 0.630, R), (RX, s * 0.756, R), 0.0125, "Rear_axle", mats["steel"]),
        "Rear_axle", S_DRUM, "stub axle with flange; the bearing is in the drum (drum with bearing and ABS "
                                 "magnetic ring)",
        "Worn bearing (in the drum): humming that rises with speed, wheel play. Replace the drum with bearing.")
    put(rod(f"Nut_hub_{n}", (RX, s * 0.756, R), (RX, s * 0.771, R), 0.016, "Rear_axle", mats["bolt"], seg=6),
        "Rear_axle", S_EST, "stub axle nut (holds the drum with bearing); spanner size and torque not "
                                "verified (on Renaults usually 30 mm and ~175 Nm - verify in the workshop manual)",
        "The nut is not reused after undoing (self-locking). Without the correct torque it destroys the bearing.")
    put(rod(f"Cap_hub_{n}", (RX, s * 0.771, R), (RX, s * 0.792, R), 0.0255, "Rear_axle", mats["steel"]),
        "Rear_axle", S_EST, "sheet metal hub cap pressed into the drum (protrudes into the centre bore of the "
                                "wheel)",
        "Lost cap: water and salt into the bearing. When removing the drum, the cap is levered out and a new one "
        "fitted.")
    put(merge(bolt(f"Bolts_pin_{n}", (RX + 0.045, s * 0.624, R), (RX + 0.045, s * 0.690, R), 0.008, 0.005, 0.010,
                   "Rear_axle"),
              [bolt(f"_cb{n}{k}", (RX + px, s * 0.624, R + pz), (RX + px, s * 0.690, R + pz), 0.008, 0.005, 0.010,
                    "Rear_axle") for k, (px, pz) in enumerate(((-0.045, 0), (0, 0.045), (0, -0.045)))]),
        "Rear_axle", S_EST, "4 bolts: stub axle + brake backplate to the arm flange (spacing estimated)",
        "Rusted bolts when replacing the backplate or stub axle – penetrant, long bar.")

    # spring: on a cup welded between beam and arm, top under the raised floor (Body Z 0.445)
    SPX, SPY = -2.600, 0.500
    cup = rod(f"Cup_spring_rear_{sn}", (SPX, s * SPY, 0.213), (SPX, s * SPY, 0.225), 0.058, "Rear_axle")
    merge(cup, [obox(f"_cupw{sn}", (-2.560, s * SPY, 0.244), (0.040, 0.090, 0.040), "Rear_axle")])
    put(cup, "Rear_axle", S_EST, "lower spring seat on a console at the arm/crossmember joint; height "
                                     "estimated",
        "Rusted-through seat: spring sits crooked, creaking; check when replacing springs.")
    put(spring(f"Spring_rear_{sn}", (SPX, s * SPY, 0.225), (SPX, s * SPY, 0.435), 0.0459, 0.0061, 5.5,
               "Rear_axle"),
        "Rear_axle", S_RSPRING, "coil spring separate from the damper; outer diameter 104, wire 12.2 per the "
                                    "MCV II spring for heavier engines (D4F part not found - possibly thinner "
                                    "wire); free length 315, in the model compressed to 210 under the loaded car",
        "Broken lower spring coil (a common Logan fault): knocking at the rear, rear end lower on one side. An "
        "MCV with an LPG tank and a full boot fatigues the springs. Replace in pairs; spring compressors needed.")
    put(rod(f"Upper_seat_spring_rear_{sn}", (SPX, s * SPY, 0.435), (SPX, s * SPY, 0.445), 0.055,
            "Rear_axle", mats["rubber"]),
        "Rear_axle", S_EST, "upper rubber spring seat under the body floor",
        "Disintegrated rubber seat: creaking and knocking at the rear.")
    put(rod(f"Bump_stop_rear_{sn}", (SPX, s * SPY, 0.445), (SPX, s * SPY, 0.365), 0.024, "Rear_axle",
            mats["rubber"], r2=0.016),
        "Rear_axle", S_EST, "rubber/PU bump stop inside the spring (on the body); shape estimated",
        "Disintegrated bump stop: hard thumps when compressing under load.")
    # damper behind the axle; MCV II part (not the sedan's)
    db = (RX - 0.075, s * 0.600, 0.245)
    dt = (RX - 0.075, s * 0.600, 0.700)
    put(rod(f"Damper_rear_{sn}", db, along(db, dt, 0.60), 0.019, "Rear_axle", seg=24),
        "Rear_axle", S_RSHOCK, "damper body (diameter 38 as on the sedan - not found for the MCV part), eye "
                                   "at bottom; eye-to-pin length in the model 455 mm (KYB 343418 = 365 "
                                   "compressed). The MCV II uses a different part from the sedan",
        "Leaking damper: rear end bounces, knocking, wheels hop. Replace in pairs, when ordering specify MCV "
        "(estate), the sedan part does not fit.", level=2)
    put(rod(f"Damper_rod_rear_{sn}", along(db, dt, 0.60), dt, 0.0055, "Rear_axle", mats["steel"]),
        "Rear_axle", S_RSHOCK, "11 mm piston rod, pin with rubbers into the body at the top (tower in the "
                                   "corner of the boot floor)",
        "Worn top damper rubbers: knocking at the rear over small bumps.", level=2)
    put(bolt(f"Bolt_damper_lower_{sn}", (RX - 0.075, s * 0.580, 0.245), (RX - 0.075, s * 0.640, 0.245),
             0.009, 0.006, 0.010, "Rear_axle"),
        "Rear_axle", S_RSHOCK + "; bolt size estimated", "lower damper eye bolt through the arm lugs",
        "Rusted into the eye sleeve – often it can only be cut off. Tighten with the car on its wheels.", level=2)
    put(rod(f"Nut_damper_upper_{sn}", (RX - 0.075, s * 0.600, 0.700), (RX - 0.075, s * 0.600, 0.712), 0.0095,
            "Rear_axle", mats["bolt"], seg=6),
        "Rear_axle", S_RSHOCK + "; access from the boot (estimate)", "upper damper pin nut with washer and rubbers",
        "When undoing, hold the piston rod by the flats; replace the rubbers with the damper.", level=2)

# =================================================================================================
# BRAKES - front: ventilated 258 x 22 discs, ATE floating caliper, pads 140 x 18
# =================================================================================================
TH = math.radians(160)        # caliper behind the axle, slightly up (estimate)
for s, sn in SIDES:
    n = "F" + sn
    right = sn == "R"
    H = HUB_F
    # disc: hat + two friction plates 7.5 mm + 7 mm vane gap; 30 vanes; holes for 4 bolts + 2 screws
    dprof = [(0.0305, H), (0.072, H), (0.072, H - 0.022), (0.129, H - 0.022), (0.129, H - 0.0295),
             (0.086, H - 0.0295), (0.086, H - 0.0365), (0.129, H - 0.0365), (0.129, H - 0.044),
             (0.066, H - 0.044), (0.066, H - 0.006), (0.0305, H - 0.006)]
    disc = lathe(f"Brake_disc_{n}", dprof, 0.0, R, s, "Brakes", seg=64)
    cutters = [c.cylinder(f"_dh{k}", (0.050 * math.cos(a), s * (H - 0.003), R + 0.050 * math.sin(a)), 0.0068,
                          0.02, cols["Brakes"], axis="Y", segments=16) for k, a in enumerate(BOLT_ANG)]
    cutters += [c.cylinder(f"_ds{k}", (0.050 * math.cos(a), s * (H - 0.003), R + 0.050 * math.sin(a)), 0.0043,
                           0.02, cols["Brakes"], axis="Y", segments=12) for k, a in enumerate((0.0, math.pi))]
    boolean_cut(disc, cutters)
    vanes = [obox(f"_vane{k}", (0.1075 * math.cos(2 * math.pi * k / 30), s * (H - 0.033),
                                R + 0.1075 * math.sin(2 * math.pi * k / 30)),
                  (0.043, 0.0072, 0.004), "Brakes", rot=(0, -2 * math.pi * k / 30, 0)) for k in range(30)]
    merge(disc, vanes)
    put(disc, "Brakes", S_DISC, "ventilated disc 258 x 22 (min. 19.8), height 44, centring 61; two friction annuli "
                               "with 30 vanes; in the hat 4 holes for wheel bolts and 2 holes 8.5 for retaining "
                               "screws. Catalogues assign the 259 x 20.6 (ventilated) and 259 x 12 (solid) "
                               "variants to the sedan - verify on the car with a calliper (22 mm = this disc)",
        "Disc below 19.8 mm or running out: judder in the steering wheel and pedal when braking. Must not be "
        "machined, only replaced (renaultbook). Rusty rim after standing, scoring. Replace in pairs together with "
        "the pads; when ordering specify 258 × 22 (measure thickness with a calliper, ideally by VIN).", level=3)
    put(merge(bolt(f"Screws_disc_{n}", (0.050, s * (H + 0.002), R), (0.050, s * (H - 0.010), R), 0.0065,
                   0.0035, 0.004, "Brakes"),
              [bolt(f"_ds2{n}", (-0.050, s * (H + 0.002), R), (-0.050, s * (H - 0.010), R), 0.0065, 0.0035, 0.004,
                    "Brakes")]),
        "Brakes", S_DISC + "; head type (Torx) and torque not verified", "2 disc retaining screws into the hub flange "
                                                                   "(hold the disc when changing wheels)",
        "Rusted screws: the head strips – impact screwdriver; after replacing the disc, clean and grease the "
        "thread.")
    # ATE floating caliper (housing with 48 mm piston, bridge, outer fingers, pin ears)
    cal = rod(f"Caliper_{n}", lpt(0.0, s, TH, 0.108, 0.0, H - 0.100), lpt(0.0, s, TH, 0.108, 0.0, H - 0.062),
              0.031, "Brakes", seg=24)
    merge(cal, [lbox(f"_br{n}", 0.0, s, TH, 0.1365, 0.0, H - 0.090, H + 0.003, 0.013, 0.090, "Brakes"),
                lbox(f"_f1{n}", 0.0, s, TH, 0.115, 0.032, H - 0.004, H + 0.003, 0.030, 0.034, "Brakes"),
                lbox(f"_f2{n}", 0.0, s, TH, 0.115, -0.032, H - 0.004, H + 0.003, 0.030, 0.034, "Brakes"),
                lbox(f"_e1{n}", 0.0, s, TH, 0.095, 0.075, H - 0.098, H - 0.076, 0.020, 0.040, "Brakes"),
                lbox(f"_e2{n}", 0.0, s, TH, 0.095, -0.075, H - 0.098, H - 0.076, 0.020, 0.040, "Brakes")])
    put(cal, "Brakes", S_CALIPER, "ATE/Teves floating caliper, 1 piston 48 mm on the inboard side, fingers over "
                                 "the outer pad, 2 ears for guide pins; position behind the wheel axis estimated",
        "Seized piston or guide pins: brake does not release, wheel gets hot and smells, car pulls to one side, "
        "pads worn at an angle. Torn piston boot = rust. The piston is pushed back with a tool (renaultbook Fre. "
        "1842), on refitting screw the hose in by hand first.", level=2)
    pins = [bolt(f"_gp{n}{k}", lpt(0.0, s, TH, 0.095, t, H - 0.104), lpt(0.0, s, TH, 0.095, t, H - 0.066),
                 0.008, 0.0045, 0.008, "Brakes") for k, t in enumerate((0.090, -0.090))]
    gp = merge(pins[0], pins[1:])
    gp.name = f"Guide_pins_caliper_{n}"
    put(gp, "Brakes", S_CALIPER + "; spanner size not verified",
        "2 caliper guide pin bolts (pins in rubber boots in the carrier); once undone the caliper comes down",
        "Rusted guide pins: caliper does not float, pad wears at an angle. When replacing pads, clean the pins "
        "and grease them with brake grease (not ordinary petroleum jelly – the rubber swells). Replace pin bolts "
        "with new ones (renaultbook: new part after removal).")
    put(rod(f"Bleed_bolt_caliper_{n}", lpt(0.0, s, TH, 0.134, 0.012, H - 0.088),
            lpt(0.0, s, TH, 0.152, 0.012, H - 0.092), 0.0045, "Brakes", mats["bolt"], seg=6),
        "Brakes", S_CALIPER, "bleed nipple with dust cap on top of the caliper",
        "Rusted bleed nipple – breaks off when undone; use a ring spanner (not open-ended), penetrant beforehand. "
        "Bleed starting from the farthest wheel (renaultbook: bleeding procedure).", level=2)
    # bracket: plate behind the disc + two inner legs at the pad ends; 2 bolts into the knuckle
    br = lbox(f"Bracket_caliper_{n}", 0.0, s, TH, 0.074, 0.0, H - 0.064, H - 0.054, 0.028, 0.150, "Brakes")
    merge(br, [lbox(f"_bl1{n}", 0.0, s, TH, 0.110, 0.077, H - 0.064, H - 0.046, 0.044, 0.012, "Brakes"),
               lbox(f"_bl2{n}", 0.0, s, TH, 0.110, -0.077, H - 0.064, H - 0.046, 0.044, 0.012, "Brakes")])
    put(br, "Brakes", S_CALIPER, "pad carrier (2 bolts into the steering knuckle), carries the caliper guide pins "
                                "and pad guides",
        "Rust under the pads in the carrier: pads stick, squealing – clean the guides with a brush (renaultbook: "
        "wire brush and brake cleaner).", level=2)
    bb = [bolt(f"_bb{n}{k}", lpt(0.0, s, TH, 0.070, t, H - 0.108), lpt(0.0, s, TH, 0.070, t, H - 0.054),
               0.0095, 0.006, 0.009, "Brakes") for k, t in enumerate((0.045, -0.045))]
    merge(bb[0], bb[1:])
    bb[0].name = f"Bolts_bracket_caliper_{n}"
    put(bb[0], "Brakes", S_CALIPER + "; size and torque not verified", "2 caliper carrier bolts from behind through "
                                                                     "the knuckle",
        "Rusted carrier bolts (the disc will not come off without removing the carrier): penetrant, socket with a "
        "long bar; on refitting secure with thread-locking compound per the manual.", level=1)
    for y0, lbl in ((H - 0.0625, "inner"), (H - 0.0215, "outer")):
        put(lbox(f"Brake_pad_{lbl}_{n}", 0.0, s, TH, 0.1085, 0.0, y0, y0 + 0.018, 0.041, 0.140, "Brakes", mats["rubber"]),
            "Brakes", S_PAD, "brake pad 140 x 18 (with backing plate), Teves, no wear indicator; from 04/2015 155 "
                            "x 17 was fitted",
            "Worn pads: metal-on-metal grinding, longer braking distance, brake fluid level drops. The Logan has "
            "no electric indicator – check thickness when changing tyres.", level=2)
    # dust shield behind the disc, cut away at the caliper
    put(lathe(f"Cover_disc_{n}", [(0.062, H - 0.052), (0.126, H - 0.052), (0.126, H - 0.050), (0.062, H - 0.050)],
              0.0, R, s, "Brakes", mats["steel"], seg=64, a0=TH + math.radians(45), a1=TH + math.radians(315)),
        "Brakes", "renaultbook: disc splash shield (" + RB + "/peredniy-diskovyy-tormoznoy-mehanizm); shape "
                                                                "estimated",
        "sheet metal disc shield on the knuckle, with a cut-out at the caliper",
        "Bent or rusted-through shield rubs on the disc – scraping noise when driving; just bend it back.")
    # flexible hose 476 mm: body bracket -> clip on the strut -> caliper
    cal_in = lpt(0.0, s, TH, 0.110, -0.012, H - 0.101)
    body = (-0.060, s * 0.560, 0.600)
    clip = (-0.035, s * 0.602, 0.540)      # hole in the strut tab Bracket_hose_on_strut (FrontAxle L3)
    hose = tube(f"Brake_hose_{n}", [body, (-0.045, s * 0.585, 0.580), clip,
                                        (-0.050, s * 0.655, 0.470), (-0.115, s * 0.662, 0.475),
                                        (-0.150, s * 0.668, 0.400), cal_in], 0.005, "Brakes", mats["rubber"])
    put(hose, "Brakes", S_FHOSE, "flexible hose from the bracket on the body through the clip on the strut to the "
                                f"caliper; centreline length in the model {curve_length(hose) * 1000:.0f} mm "
                                "(catalogue 476); route estimated",
        (ACC_R + "the hose and its bracket on the strut (may get pinched in a rollover). " if right else "")
        + "Cracked or internally swollen hose: soft pedal, leak, caliper does not release. Replace after 10 "
          "years; hose–pipe joint 14 Nm.", level=2)
    put(merge(obox(f"Bracket_hose_front_{n}", (body[0], body[1], body[2] + 0.010), (0.030, 0.008, 0.025), "Brakes",
                   mats["steel"]),
              [rod(f"_hf{n}", body, (body[0], body[1], body[2] + 0.025), 0.0065, "Brakes", mats["bolt"], seg=6)]),
        "Brakes", S_FHOSE, "hose bracket on the body with pipe-to-hose transition (pipe hexagon + retaining clip)", "Rusted pipe union nut: undo with a brake pipe spanner (not open-ended), otherwise it "
                           "rounds off.", level=1)
    put(rod(f"Clamp_hose_strut_{n}", tuple(Vector(clip) + Vector((0, 0, -0.016))),
            tuple(Vector(clip) + Vector((0, 0, -0.012))), 0.008, "Brakes", mats["steel"]),
        "Brakes", S_FHOSE + "; clip shape estimated",
        "hose retaining clip under the bracket plate on the strut (plate = FrontAxle Bracket_hose_on_strut); "
        "the ABS sensor cable also passes through the bracket",
        "Torn-off bracket or lost clip: the hose chafes on the tyre.")
    # wheel speed sensor in the knuckle, cable up the strut, connector behind the arch liner
    sa = math.radians(60)
    sx, sz = 0.052 * math.cos(sa), R + 0.052 * math.sin(sa)
    fx, fz = 0.070 * math.cos(sa), R + 0.070 * math.sin(sa)
    put(merge(rod(f"Sensor_ABS_{n}", (sx, s * 0.650, sz), (sx, s * 0.689, sz), 0.009, "Brakes"),
              [obox(f"_sf{n}", ((sx + fx) / 2, s * 0.656, (sz + fz) / 2), (0.034, 0.006, 0.014), "Brakes",
                    rot=(0, -sa, 0))]),
        "Brakes", S_SENS, "wheel speed sensor inserted from behind into the knuckle axially against the magnetic "
                         "impulse ring on the inboard side of the bearing (FrontAxle Reluctor_ring_ABS); "
                         "flange with 1 bolt; angle and radius estimated (clear of the driveshaft joint)",
        "Faulty sensor, rust under it or dirt on the ring: ABS light comes on (brakes work without ABS), fault "
        "with the wheel number. Often it is enough to take the sensor out, clean the hole and refit. Do not "
        "stretch or twist the cable (renaultbook).")
    put(bolt(f"Bolt_sensor_ABS_{n}", (fx, s * 0.648, fz), (fx, s * 0.672, fz), 0.0055, 0.0030, 0.005, "Brakes"),
        "Brakes", S_EST, "sensor flange bolt (size estimated)",
        "Bolt rusted into the aluminium/steel of the knuckle – penetrant, small ratchet.")
    con = (-0.130, s * 0.620, 0.620)
    put(tube(f"Cable_sensor_ABS_{n}", [(sx, s * 0.650, sz), (sx + 0.012, s * 0.655, sz + 0.035), (0.042, s * 0.656, 0.430),
                                        (0.034, s * 0.656, 0.485), (0.000, s * 0.648, 0.515), (-0.034, s * 0.638, 0.532),
                                        (-0.040, s * 0.612, 0.546), (-0.065, s * 0.604, 0.580),
                                        (-0.100, s * 0.610, 0.612), con],
             0.003, "Brakes", mats["cable"]),
        "Brakes", S_SENS, "sensor cable in front of the damper upwards and with the hose through the bracket on "
                         "the strut to the connector behind the arch liner",
        "Broken or chafed cable (wheel movement, tyre): ABS warning light, sometimes only on suspension travel.")
    put(obox(f"Connector_sensor_ABS_{n}", con, (0.030, 0.016, 0.018), "Brakes", mats["connector"]),
        "Brakes", S_SENS, "sensor connector in the wheel arch; access after removing the arch liner (renaultbook)",
        "Corroded connector (salt from the arch): intermittent ABS light. Unplug, clean, contact spray; with an "
        "ohmmeter measure the sensor from the other side.", level=2)

# =================================================================================================
# BRAKES - rear: 9-inch drums (228.6), shoes 228 x 42, wheel cylinder 19
# =================================================================================================
for s, sn in SIDES:
    n = "R" + sn
    right = sn == "R"
    DO = HUB_R - 0.089               # drum open edge |y| = 0.689
    drum = lathe(f"Brake_drum_{n}", [(0.1143, DO), (0.1305, DO), (0.1305, DO + 0.060), (0.118, DO + 0.070),
                                        (0.080, DO + 0.072), (0.070, HUB_R), (0.031, HUB_R), (0.031, DO + 0.030),
                                        (0.045, DO + 0.030), (0.045, DO + 0.056), (0.1143, DO + 0.0523)],
                 RX, R, s, "Brakes", seg=64)
    boolean_cut(drum, [c.cylinder(f"_dbh{k}", (RX + 0.050 * math.cos(a), s * (HUB_R - 0.010), R + 0.050 * math.sin(a)),
                                  0.0060, 0.03, cols["Brakes"], axis="Y", segments=16) for k, a in enumerate(BOLT_ANG)])
    put(drum, "Brakes", S_DRUM, "9\" drum with integrated bearing and ABS magnetic ring: inner 228.6 (limit "
                               "229.5), outer 261, overall height 89, friction surface 52.3; 4 M12x1.5 threads "
                               "for wheel bolts. The sedan has 203 mm (Delphi BFR624) - for the MCV (K52) 9\" "
                               "applies",
        (ACC_R + "right rear drum/bearing run-out after a wheel impact. " if right else "")
        + "Worn drum (over 229.5) or oval: pedal pulsing, weak handbrake. A rusted drum is hard to get off – "
          "release the handbrake, push the self-adjuster back through the hole. Humming = bearing (the drum is "
          "replaced). When ordering, drum \"with ABS\" and 228 mm (estate), not the sedan's 203 mm.", level=3)
    SH = DO - 0.005                  # backing plate outer face
    put(rod(f"Shield_brake_{n}", (RX, s * (SH - 0.004), R), (RX, s * SH, R), 0.133, "Brakes", seg=48),
        "Brakes", S_SHOE, "brake backplate (held by the 4 stub axle bolts on the arm flange), carries the wheel "
                         "cylinder, shoe anchor, cable grommet and ABS sensor; diameter estimated from the drum",
        "Rusted-through backing plate: water and dirt into the brake.")
    SHOE_Y = DO + 0.026
    cz = R + 0.098
    cyl = rod(f"Brake_wheel_cylinder_{n}", (RX - 0.030, s * SHOE_Y, cz), (RX + 0.030, s * SHOE_Y, cz), 0.0125, "Brakes")
    merge(cyl, [obox(f"_cb{n}", (RX, s * (SH + 0.010), cz), (0.030, 0.020, 0.020), "Brakes")])
    put(cyl, "Brakes", S_SHOE, "wheel cylinder at the top of the backplate, two 19 mm pistons (K52; sedan 17.5), "
                              "held by 2 bolts from behind the backplate", "Seized pistons or leak: wheel does not brake, shoes greasy (then replace), wet "
                                  "patch on the inner side of the wheel. Rusted pistons = rear brakes \"grab\" or "
                                  "do not release.",
        level=2)
    put(merge(bolt(f"Bolts_wheel_cylinder_{n}", (RX + 0.018, s * (SH - 0.010), cz), (RX + 0.018, s * (SH + 0.010), cz),
                   0.0065, 0.004, 0.006, "Brakes"),
              [bolt(f"_vb{n}", (RX - 0.018, s * (SH - 0.010), cz), (RX - 0.018, s * (SH + 0.010), cz), 0.0065, 0.004,
                    0.006, "Brakes")]),
        "Brakes", S_SHOE + "; size estimated", "2 wheel cylinder bolts from the back of the backplate",
        "Rusted wheel cylinder screws – small, strip easily; penetrant a day in advance.")
    put(rod(f"Bleed_bolt_wheel_cylinder_{n}", (RX - 0.012, s * (SH - 0.002), cz + 0.006),
            (RX - 0.012, s * (SH - 0.020), cz + 0.012), 0.004, "Brakes", mats["bolt"], seg=6),
        "Brakes", S_SHOE, "wheel cylinder bleed nipple (from behind the backplate, at the top)",
        "Broken-off bleed nipple = new wheel cylinder. Rear wheels are bled first (farthest from the master "
        "cylinder).",
        level=2)
    for a0, a1, lbl in ((-76, 76, "front"), (104, 256, "rear")):
        a0r, a1r = math.radians(a0), math.radians(a1)
        lining = lathe(f"Brake_shoe_{lbl}_{n}", [(0.1094, SHOE_Y - 0.021), (0.1138, SHOE_Y - 0.021),
                                            (0.1138, SHOE_Y + 0.021), (0.1094, SHOE_Y + 0.021)],
                       RX, R, s, "Brakes", mats["rubber"], seg=72, a0=a0r, a1=a1r)
        table = lathe(f"_tab{lbl}{n}", [(0.1064, SHOE_Y - 0.021), (0.1094, SHOE_Y - 0.021),
                                        (0.1094, SHOE_Y + 0.021), (0.1064, SHOE_Y + 0.021)],
                      RX, R, s, "Brakes", mats["steel"], seg=72, a0=a0r, a1=a1r)
        web = lathe(f"_web{lbl}{n}", [(0.072, SHOE_Y - 0.002), (0.1064, SHOE_Y - 0.002),
                                      (0.1064, SHOE_Y + 0.002), (0.072, SHOE_Y + 0.002)],
                    RX, R, s, "Brakes", mats["steel"], seg=72, a0=a0r + 0.06, a1=a1r - 0.06)
        merge(lining, [table, web])
        put(lining, "Brakes", S_SHOE, "shoe 228 x 42 (Bosch, lining 4.85): lining on a sheet metal platform with a "
                                     "web; " + ("the handbrake lever pivots on the web of the rear shoe" if lbl == "rear"
                          else "the self-adjuster works with the front shoe"),
            "Worn (below ~1 mm) or greasy lining: weak handbrake, long lever travel. After replacing the shoes, "
            "refit the lever and self-adjuster strut, adjust the handbrake at the lever (renaultbook).", level=2)
    y_lev = s * (SHOE_Y - 0.008)
    lev_top = (RX - 0.022, y_lev, R + 0.070)
    lev_bot = (RX - 0.047, y_lev, R - 0.065)
    put(plate(f"Lever_handbrake_{n}", lev_top, lev_bot, 0.018, 0.004, "Brakes", mats["steel"]),
        "Brakes", S_SHOE, "handbrake lever pivoting on the web of the rear shoe; cable eye at the bottom "
                         "(dimensions estimated)",
        "Rusted lever pivot: the handbrake does not hold or does not release; lever fitted wrongly after a shoe "
        "change.")
    put(plate(f"Spacer_adjuster_{n}", (RX + 0.058, y_lev, R + 0.054), (RX - 0.027, y_lev, R + 0.054),
              0.013, 0.006, "Brakes", mats["steel"]),
        "Brakes", S_SHOE, "strut with automatic self-adjuster below the wheel cylinder (renaultbook: shoe "
                         "clearance self-adjuster); transmits the lever force and adjusts the shoes (shape "
                         "estimated)",
        "Rusted self-adjuster: shoes do not take up, pedal and handbrake lever travel increases. A badly adjusted "
        "handbrake disables the self-adjuster (renaultbook).")
    y_spr = s * (SHOE_Y + 0.008)
    put(spring(f"Spring_brake_shoe_upper_{n}", (RX + 0.045, y_spr, R + 0.072), (RX - 0.045, y_spr, R + 0.072),
               0.005, 0.0012, 15, "Brakes", mats["spring"]),
        "Brakes", S_SHOE, "upper shoe return spring", "Broken return spring: brake drags, wheel gets hot.")
    put(spring(f"Spring_brake_shoe_lower_{n}", (RX + 0.045, y_spr, R - 0.080), (RX - 0.045, y_spr, R - 0.080),
               0.005, 0.0012, 15, "Brakes", mats["spring"]),
        "Brakes", S_SHOE, "lower return spring by the shoe anchor", "Broken lower spring: the shoe comes loose and "
                                                                 "drags.")
    put(obox(f"Support_brake_shoe_{n}", (RX, s * (SH + 0.014), R - 0.097), (0.038, 0.028, 0.016), "Brakes"),
        "Brakes", S_SHOE, "anchor of the lower shoe ends on the backing plate", "Worn anchor: shoes knock on change of "
                                                                 "direction.")
    for sx, lbl in ((1, "front"), (-1, "rear")):
        hx = RX + sx * 0.081
        put(spring(f"Hold_down_spring_{lbl}_{n}", (hx, s * SH, R), (hx, s * (SHOE_Y + 0.004), R),
                   0.006, 0.0010, 5, "Brakes", mats["spring"]),
            "Brakes", S_SHOE, "hold-down spring with pin through the backplate (renaultbook: hold-down spring, "
                             "pin, cup)",
            "Missing hold-down spring: the shoe twists, drags.")
    entry = (RX - 0.045, s * SH, R - 0.056)
    put(tube(f"End_cable_{n}", [entry, (RX - 0.046, s * (SH + 0.012), R - 0.060), lev_bot],
             0.002, "Brakes", mats["hand_cable"], smooth=False),
        "Brakes", S_HB, "cable end in the drum: sheath held in the backplate, cable nipple in the lever eye",
        "Cable rusted in the backplate grommet: handbrake does not hold or the wheel stays partly braked. The "
        "nipple is unhooked from the lever with pliers and a screwdriver (renaultbook).")
    sens = (RX - 0.034, s * 0.668, R + 0.045)
    put(rod(f"Sensor_ABS_{n}", sens, (RX - 0.034, s * 0.697, R + 0.045), 0.009, "Brakes"),
        "Brakes", S_SENS + "; " + S_DRUM.split(";")[1], "rear wheel speed sensor in the backplate, reads the "
                                                       "magnetic ring of the bearing in the drum (position "
                                                       "estimated)",
        "Faulty sensor or damaged magnetic ring (when replacing the drum choose one 'with ABS'): ABS warning "
        "light.")
    con = (-2.280, s * 0.648, 0.425)
    put(tube(f"Cable_sensor_ABS_{n}", [sens, (RX - 0.010, s * 0.648, 0.380), (-2.500, s * 0.648, 0.392),
                                        (-2.380, s * 0.648, 0.412), con], 0.003, "Brakes", mats["cable"]),
        "Brakes", S_SENS, "sensor cable along the arm to the connector under the body in front of the rear wheel "
                         "arch",
        "Chafed cable at the arm: intermittent ABS warning light.")
    put(obox(f"Connector_sensor_ABS_{n}", con, (0.030, 0.016, 0.018), "Brakes", mats["connector"]),
        "Brakes", S_SENS, "rear sensor connector (renaultbook: access after removing the rear arch liner)",
        "Corroded connector: intermittent ABS light – clean, contact spray.", level=2)
    # hose 330 mm body -> arm, rigid pipe on the arm -> wheel cylinder
    hb = (-2.300, s * 0.520, 0.425)
    ha = (-2.470, s * 0.600, 0.352)
    hose = tube(f"Brake_hose_{n}", [hb, (-2.300, s * 0.525, 0.355), (-2.360, s * 0.535, 0.305),
                                        (-2.440, s * 0.550, 0.300), (-2.475, s * 0.580, 0.360), ha],
                0.005, "Brakes", mats["rubber"])
    put(hose, "Brakes", S_RHOSE, "rear flexible hose from the bracket on the body to the bracket on the arm; "
                                f"centreline length in the model {curve_length(hose) * 1000:.0f} mm (catalogue "
                                "330); route estimated",
        "Cracked hose: leak, soft pedal. Hose-pipe 14 Nm.", level=2)
    put(obox(f"Bracket_hose_rear_{sn}", (ha[0], ha[1], ha[2] - 0.004), (0.030, 0.030, 0.008), "Brakes", mats["steel"]),
        "Brakes", S_RHOSE, "hose-pipe joint bracket on the axle arm",
        "Rusted union nut in the bracket – brake pipe spanner.")
    put(tube(f"Brake_piping_arm_{n}", [ha, (-2.560, s * 0.612, 0.345), (RX + 0.040, s * 0.640, 0.390),
                                            (RX + 0.012, s * 0.676, cz + 0.002), (RX + 0.012, s * (SH - 0.001), cz + 0.002)],
             0.0024, "Brakes", mats["piping"]),
        "Brakes", S_RHOSE, "4.75 steel pipe along the arm to the wheel cylinder, in holders on the axle",
        "Pipe corrosion on the arm: fluid leak – check at the roadworthiness test. Pipe holders are replaced with "
        "new ones after removal (renaultbook).", level=2)

# =================================================================================================
# BRAKES - hydraulics: servo, master cylinder, reservoir, ABS unit, pipes
# =================================================================================================
SERVO = (-0.450, 0.360, 0.720)
put(flat_caps(c.cylinder("Brake_booster", SERVO, 0.115, 0.170, cols["Brakes"], mats["Brakes"], axis="X", segments=48)),
    "Brakes", S_SERVO, "vacuum booster on the bulkhead on the driver's side, diameter 230 (interface); depth "
                      "estimated; nuts from inside the cabin (they also hold the pedal bracket)",
    "Leaking diaphragm or non-return valve: hard pedal, hissing at the pedal, sucked-in air upsets the engine "
    "idle (may contribute to jerking/stalling!). Test: engine off, press the pedal 5×, hold and start – the pedal "
    "should sink slightly.", level=2)
put(merge(rod("Check_valve_booster", (-0.370, 0.300, 0.760), (-0.335, 0.300, 0.760), 0.009, "Brakes",
              mats["reservoir"]),
          [rod("_gr", (-0.368, 0.300, 0.760), (-0.362, 0.300, 0.760), 0.016, "Brakes", mats["rubber"])]),
    "Brakes", S_SERVO, "non-return valve in a rubber grommet in the booster front face; the vacuum hose from the "
                      "intake is fitted onto it (Powertrain: Hose_vacuum_booster)",
    "Cracked grommet or faulty non-return valve: unmetered air into the intake – fluctuating revs, stalling at "
    "idle, hard pedal. Test: take the valve out, blow through it – it should pass in one direction only.", level=2)
put(rod("Brake_master_cylinder", (-0.365, 0.360, 0.720), (-0.200, 0.360, 0.720), 0.022, "Brakes"),
    "Brakes", S_HYD, "tandem master cylinder, bore 22.2, stroke 36; two diagonal circuits (FL+RR, FR+RL); length "
                    "estimated", "Worn seals: the pedal slowly sinks when held, fluid drops with no visible leak (runs into the "
                   "booster – damp below the cylinder).", level=2)
put(merge(obox("Nut_master_cylinder", (-0.356, 0.360, 0.720), (0.010, 0.120, 0.044), "Brakes", mats["aluminium"]),
          [rod(f"_mn{k}", (-0.351, 0.360 + dy, 0.720), (-0.341, 0.360 + dy, 0.720), 0.0075, "Brakes", mats["bolt"], seg=6)
           for k, dy in enumerate((0.045, -0.045))]),
    "Brakes", S_SERVO, "master cylinder flange and 2 nuts on the booster studs (spanner 13 estimated)",
    "When replacing the cylinder, undo the pipe union nuts first (pipe spanner), then the 2 flange nuts; prop "
    "under the pedal so the reservoir does not drain (renaultbook).", level=1)
put(obox("Reservoir_brake_fluid", (-0.270, 0.385, 0.790), (0.110, 0.080, 0.070), "Brakes", mats["reservoir"]),
    "Brakes", S_EST, "reservoir on the master cylinder with MIN/MAX marks",
    "Falling level = worn pads or a leak. Replace DOT4 fluid every 2 years (absorbs moisture, boils).")
put(rod("Cap_reservoir_brake_fluid", (-0.285, 0.385, 0.825), (-0.285, 0.385, 0.843), 0.027, "Brakes",
        mats["rubber"], seg=24),
    "Brakes", S_EST, "screw cap with level sensor float", "Lost cap seal: the fluid absorbs moisture.")
put(obox("Connector_level_brake_fluid", (-0.225, 0.430, 0.800), (0.020, 0.018, 0.016), "Brakes", mats["connector"]),
    "Brakes", S_EST, "level sensor connector (brake warning light on the instrument cluster)",
    "Brake warning light on and level OK: corroded connector or faulty sensor.")

ABS = (-0.280, 0.510, 0.566)
abs_u = obox("ABS_unit", ABS, (0.090, 0.080, 0.075), "Brakes", mats["aluminium"])
merge(abs_u, [c.cylinder("_abs_engine", (ABS[0] + 0.062, ABS[1], ABS[2]), 0.033, 0.050, cols["Brakes"],
                         mats["steel"], axis="X"),
              obox("_abs_ecu", (ABS[0] - 0.060, ABS[1], ABS[2]), (0.030, 0.085, 0.080), "Brakes", mats["cable"])]
      + [rod(f"_port{k}", (px, ABS[1] + py, ABS[2] + 0.0375), (px, ABS[1] + py, ABS[2] + 0.047), 0.006, "Brakes",
             mats["bolt"], seg=6)
         for k, (px, py) in enumerate(((-0.300, -0.020), (-0.260, -0.020), (-0.310, 0.020), (-0.290, 0.020),
                                       (-0.270, 0.020), (-0.250, 0.020)))])
put(abs_u, "Brakes", S_ABS, "ABS hydraulic unit (aluminium block with valves, pump with motor, control unit "
                           "attached); 6 ports on top: 2 from the master cylinder, 4 to the wheels; EBD "
                           "electronic. POSITION AND SIZE ESTIMATED (left below the master cylinder) - verify by "
                           "looking into the engine bay",
    "ABS warning light: most often a wheel sensor or its cable, then the unit connector (corrosion), rarely the "
    "control unit (cold solder joints). After replacing the unit, bleed and verify with a diagnostic tool "
    "(renaultbook). Torques: pipes 14 Nm, body 21 Nm, bracket 8 Nm.")
put(obox("Connector_ABS_unit", (ABS[0] - 0.083, ABS[1], ABS[2]), (0.016, 0.060, 0.040), "Brakes", mats["connector"]),
    "Brakes", S_ABS, "large ABS control unit connector (unplug when replacing, battery negative first)",
    "Corrosion in the connector: ABS light, faults on all four wheels at once. Release the connector with the "
    "lever.")
put(merge(obox("Bracket_ABS_unit", (ABS[0], ABS[1], 0.4985), (0.080, 0.080, 0.010), "Brakes", mats["steel"]),
          [rod(f"_ab{k}", (ABS[0] + dx, ABS[1] + dy, 0.5035), (ABS[0] + dx, ABS[1] + dy, ABS[2] - 0.0375),
               0.009, "Brakes", mats["rubber"]) for k, (dx, dy) in enumerate(((-0.025, 0.025), (0.025, 0.025),
                                                                            (0.0, -0.025)))]),
    "Brakes", S_HYD + "; shape and mounting estimated", "ABS unit bracket with rubber bushings (3), on the left "
                                                "longitudinal member", "Cracked bracket rubbers: the unit rattles, noise when the pump runs.")

for k, (px, y) in enumerate(((-0.300, 0.345), (-0.260, 0.375))):
    put(tube(f"Brake_piping_HV_ABS_{k + 1}", [(-0.240 - 0.04 * k, y, 0.700), (-0.270 - 0.02 * k, 0.440, 0.640),
                                                (px, ABS[1] - 0.020, ABS[2] + 0.047)],
             0.0024, "Brakes", mats["piping"]),
        "Brakes", S_HYD, f"circuit {k + 1}: master cylinder -> ABS unit", "Corrosion or leaking union nuts: leak.")
LPF = (-0.060, 0.560, 0.600)       # front hose body bracket (|y|)
P = {"FL": (-0.270, 0.020), "FR": (-0.250, 0.020), "RL": (-0.290, 0.020), "RR": (-0.310, 0.020)}


def port(key):
    px, py = P[key]
    return (px, ABS[1] + py, ABS[2] + 0.047)


put(tube("Brake_piping_FL", [port("FL"), (-0.240, 0.540, 0.600), (-0.150, 0.575, 0.610), LPF],
         0.0024, "Brakes", mats["piping"]),
    "Brakes", S_HYD, "ABS -> front left (to the hose)", "Corrosion, leak.")
put(tube("Brake_piping_FR", [port("FR"), (-0.250, 0.460, 0.650), (-0.350, 0.400, 0.650),
                                (-0.350, 0.200, 0.650), (-0.340, -0.250, 0.640), (-0.250, -0.520, 0.620),
                                mirror(LPF, -1)], 0.0024, "Brakes", mats["piping"]),
    "Brakes", S_HYD, "ABS -> front right, across in front of the booster and along the bulkhead (route estimated)", "Corrosion, leak.")
for key, s in (("RL", 1), ("RR", -1)):
    pts = [port(key), (-0.330 - (0.0 if s > 0 else 0.015), 0.530, 0.640)]
    if s < 0:
        pts += [(-0.360, 0.400, 0.665), (-0.360, 0.200, 0.665), (-0.350, -0.250, 0.655)]
    pts += [(-0.460, s * 0.445, 0.520), (-0.530, s * 0.440, 0.300), (-0.620, s * 0.440, 0.205),
            (-1.300, s * 0.440, 0.203), (-1.450, s * 0.520, 0.203), (-2.250, s * 0.520, 0.205),
            (-2.300, s * 0.520, 0.300), (-2.300, s * 0.520, 0.415)]
    put(tube(f"Brake_piping_{key}", pts, 0.0024, "Brakes", mats["piping"]),
        "Brakes", S_HYD, "ABS -> rear " + ("left" if s > 0 else "right (across the engine bay)")
        + ": down by the bulkhead and under the floor from ~0.20 to the hose bracket; route estimated",
        "Corrosion of the steel pipes under the floor (salt): leak, sinking pedal. Check at the roadworthiness "
        "test; joints under the body 10 Nm.")

# =================================================================================================
# BRAKES - handbrake: adjusting nut and balancer at the lever (Body owns the lever), 2 cables
# =================================================================================================
EQ = (-1.560, 0.000, 0.432)
put(merge(obox("Equaliser_handbrake", EQ, (0.020, 0.070, 0.014), "Brakes", mats["steel"]),
          [rod("_eqr", (EQ[0] + 0.010, 0, EQ[2]), (EQ[0] + 0.060, 0, EQ[2] + 0.010), 0.004, "Brakes", mats["steel"])]),
    "Brakes", S_HB, "equaliser (compensator) with threaded rod under the handbrake lever on the tunnel; both "
                   "cables end in it; access after removing the centre console",
    "The equaliser balances both cables – when one wheel brakes harder, the cable on that side is rusted.")
put(rod("Adjuster_nut_handbrake", (EQ[0] + 0.012, 0, EQ[2] + 0.002), (EQ[0] + 0.022, 0, EQ[2] + 0.004), 0.0065,
        "Brakes", mats["bolt"], seg=6),
    "Brakes", S_HB, "adjusting nut on the lever rod (renaultbook: undo nut (1) to slacken the cables)",
    "Adjustment (renaultbook): pull the lever 5×, release, remove the console, lever at 2 clicks, tighten the nut "
    "until the drum cannot be turned by hand, then pull the lever several times and verify the wheels turn "
    "freely. Too tight = the self-adjuster does not work and the wheels drag.", level=2)
for sn, s in (("L", 1), ("R", -1)):
    pts = [(EQ[0] - 0.008, s * 0.030, EQ[2]), (-1.640, s * 0.080, 0.420), (-1.700, s * 0.110, 0.370),
           (-1.790, s * 0.120, 0.355), (-1.900, s * 0.250, 0.352), (-2.050, s * 0.450, 0.370),
           (-2.300, s * 0.548, 0.400), (-2.450, s * 0.566, 0.392), (-2.560, s * 0.585, 0.357),
           (-2.620, s * 0.645, 0.390), (RX - 0.080, s * 0.665, 0.330), (RX - 0.075, s * 0.672, 0.245),
           (RX - 0.045, s * (HUB_R - 0.094 - 0.004), R - 0.056)]
    put(tube(f"Cable_handbrake_{sn}", pts, 0.004, "Brakes", mats["hand_cable"]),
        "Brakes", S_HB, "cable in outer sheath from the equaliser under the lever: rearwards through the tunnel, "
                       "above the tank and along the arm into the drum backplate; passages through the tunnel and "
                       "floor step have rubber grommets (Body); length and route estimated",
        "Cable rusted in its sheath (at the arm and in the backing plate): the handbrake does not brake or the "
        "wheel stays partly braked (rear wheel heats up). Stretched cable: long lever travel.")

# =================================================================================================
for o in list(bpy.data.objects):
    if o.name.startswith("_"):
        bpy.data.objects.remove(o)
c.save(os.path.join(ROOT, "parts", f"{PACKAGE}_L3.blend"))
counts = {n: len(cols[n].objects) for n in GROUP}
levels = {}
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVE"):
        key = (o["system"], o["level"])
        levels[key] = levels.get(key, 0) + 1
print("RearBrakesWheels L3 OK", counts, "total", sum(counts.values()))
print("LEVELS", sorted(levels.items()))
print("UNTAGGED", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and "system" not in o])
print("NO FAULTS", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and not o.get("faults")])
for nm in ("Brake_hose_FL", "Brake_hose_RL"):
    print(f"LENGTH {nm} {curve_length(bpy.data.objects[nm]) * 1000:.0f} mm")
print(f"LENGTH rear damper {(Vector(db) - Vector(dt)).length * 1000:.0f} mm")

R_ = os.path.join(ROOT, "renders")
c.preview(os.path.join(R_, f"{PACKAGE}_L3.png"))
c.preview(os.path.join(R_, f"{PACKAGE}_L3_underside.png"), view=(0.6, -1.0, -0.6))


def closeup(path, hidden, keep, view, distance=3.6):
    hid = [o for o in bpy.data.objects if o.name in hidden]
    for o in hid:
        o.hide_render = True
    only = [o for o in bpy.data.objects if o.type in {"MESH", "CURVE"} and not o.hide_render and keep(o)]
    for o in bpy.data.objects:
        if o.type in {"MESH", "CURVE"} and o not in only:
            o["_was"] = o.hide_render
            o.hide_render = True
    c.preview(path, view=view, only=only, distance=distance)
    for o in bpy.data.objects:
        if "_was" in o:
            o.hide_render = o["_was"]
            del o["_was"]
    for o in hid:
        o.hide_render = False


def near(o, centre, rad):
    p = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
    return (p - Vector(centre)).length < rad


# left rear drum, drum + wheel removed, from outside left
closeup(os.path.join(R_, f"{PACKAGE}_L3_rear_drum.png"),
        {"Tyre_RL", "Wheel_rim_RL", "Brake_drum_RL", "Hubcap_RL", "Wheel_bolts_RL", "Inflation_valve_RL",
         "Nut_hub_RL", "Cap_hub_RL"},
        lambda o: near(o, (RX, 0.70, R), 0.15) and not o.name.startswith(("Damper_rod", "Damper")), view=(0.05, 1.0, 0.08), distance=3.6)
# left front brake, wheel removed, from outside left behind
closeup(os.path.join(R_, f"{PACKAGE}_L3_front_brake.png"),
        {"Tyre_FL", "Wheel_rim_FL", "Hubcap_FL", "Wheel_bolts_FL", "Inflation_valve_FL"},
        lambda o: near(o, (0.0, 0.70, R + 0.05), 0.25), view=(-0.55, 1.0, 0.35), distance=3.8)
# left rear corner from below/inside: spring, damper, hose, cable, sensor
closeup(os.path.join(R_, f"{PACKAGE}_L3_rear_axle.png"), {"Tyre_RL", "Wheel_rim_RL", "Hubcap_RL"},
        lambda o: near(o, (-2.45, 0.45, 0.33), 0.45), view=(0.7, -0.5, -0.45), distance=3.4)
# servo, master cylinder, ABS unit and pipes
closeup(os.path.join(R_, f"{PACKAGE}_L3_booster_ABS.png"), set(),
        lambda o: near(o, (-0.30, 0.40, 0.62), 0.33), view=(1.0, -0.6, 0.7), distance=3.6)
# handbrake: balancer and cables from below
closeup(os.path.join(R_, f"{PACKAGE}_L3_handbrake.png"), set(),
        lambda o: o.name.startswith(("Cable_handbrake", "Equaliser", "Adjuster_nut", "Arm_rear", "Rear_beam",
                                     "Shield_brake_R", "End_cable")),
        view=(0.3, -0.6, -1.0), distance=3.0)
# front wheel with hub cap and bolts, from outside left
closeup(os.path.join(R_, f"{PACKAGE}_L3_wheel.png"), {"Hubcap_FL"},
        lambda o: o.name.endswith("_FL") and o.users_collection[0].name == "Wheels", view=(0.0, 1.0, 0.1), distance=3.4)
