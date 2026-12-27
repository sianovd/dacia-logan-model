"""Level 3: work package FrontAxle - systems Front_axle (front McPherson axle) and Steering
(hydraulic power steering) of the Dacia Logan MCV II 1.2 16V (D4F 732/734), 2014.

Self-contained: builds only these two systems (refined from scripts/Chassis_L2.py, which is
not loaded) and writes parts/FrontAxle_L3.blend with one collection per system plus
previews renders/FrontAxle_L3*.png.

Level rule: 3 = repair detail modelled AND key dimension/position sourced,
2 = sourced dimension/position, 1 = estimate. Sources per part in its `source` property,
dimension rows in reference/L3_FrontAxle.csv, part-by-part status in status/L3_FrontAxle.md.

Run:  blender -b --factory-startup --python scripts/FrontAxle_L3.py
Out:  parts/FrontAxle_L3.blend, renders/FrontAxle_L3*.png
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
GROUP = ("Front_axle", "Steering")

# --- sources ------------------------------------------------------------------------------------
S_EST = ("estimate from the layout of the Renault/Dacia B0 platform (pseudo McPherson with a triangular arm: "
         "largus.fr technical data sheet Logan II 2014)")
S_CAR = ("https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/12+16v+75ch-1106475.html: "
         "track 1493/1476, pseudo McPherson with a triangular arm, hydraulic power steering, turning radius 10.8 "
         "m")
S_IF = "INTERFACES.md (fixed interface point between groups)"
S_RB_SUB = ("https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-perednego-podramnika: "
            "the subframe carries the lower ball joints (clamped in the steering knuckles), the frame braces "
            "(upper bolts), the power unit mounting (torque rod), the steering rack (rack-to-frame bolts), the "
            "power steering pressure pipe; before lowering the frame undo the steering universal joint bolt; the "
            "frame comes down ~20 cm on threaded rods Tav. 1747 fitted in place of 4 bolts; set the wheel "
            "geometry after refitting")
S_RB_STRUT = ("https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-stoyki-peredney-podveski: "
              "the strut is held in the steering knuckle by bolts at the bottom of the damper (mark the position "
              "with a felt-tip), brake hose bracket bolted to the strut, cover nuts at the top (top mount), "
              "piston rod with a nut undone with a special spanner with the spring compressed")
S_RB_BEAR = ("https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-perednego-kolesnogo-podshipnika: "
             "hub pressed into the bearing, bearing in the steering knuckle with a circlip, ABS impulse ring on "
             "the inner side (towards the body), tubes 36.5 / 50 / 65 / 70 mm for pressing; do not undo or "
             "tighten the driveshaft nut with the car on its wheels")
S_BEAR = ("bearing kit SKF/FAG VKBA 3637: 37 x 72 x 37 ABS, for LOGAN MCV II 1.2 and 1.2 LPG - "
          "https://shop.rolling.hu/catalog-item/SCHAEFFLER/passenger-cars-wheel-hub/18580; " + S_RB_BEAR)
S_FSHOCK = ("front damper TRW JGM1152T: diameter 45, length 350/503, piston rod 20, pin mounting at the top - "
            "https://spareto.com/products/trw-shock-absorber/jgm1152t; " + S_RB_STRUT)
S_ARM = ("lower arm Delphi TC3920/TC3921 (OE 545010294R, 545017081R): length 371, width 234, height 92, sheet "
         "steel, with ball joint and bushings, Logan from 2010/2012 - "
         "https://spareto.com/products/delphi-track-control-arm/tc3920; same OE numbers for FAG 821 1058 10 "
         "(Logan 2012-) - https://spareto.com/products/fag-track-control-arm/821-1058-10; " + S_RB_SUB)
S_SPRING = ("estimate from the sister model Sandero II (same platform, not confirmed for Logan II): GSP 36000151 "
            "(OE 540100658R) length 313, outer diameter 155, wire 12 - "
            "https://spareto.com/products/gsp-suspension-spring/36000151")
S_LINK = ("anti-roll bar link Logan II 1.2 16V: length 74-80 mm (most often 78), thread M8x1.25 - oscaro.com / "
          "piecesauto.fr listings found by a search engine (the pages themselves not loaded, 403)")
S_ARBB = ("anti-roll bar bush Logan (OE 6001547140): inner diameter 23 mm - SASIC 4005153 / MAPCO 33127 found by "
          "a search engine; whether it applies to Logan II 1.2 is not verified")
S_AXIAL = ("inner tie rod joint (OE 485211105R / 485213172R, Logan 2012-): Delphi TA2890 outline 210 x 36 x 36 - "
           "https://spareto.com/products/delphi-tie-rod-axle-joint/ta2890; MOOG RE-AX-13417 length 211, M14x1.5 / "
           "M14x1.5 - https://spareto.com/products/moog-tie-rod-axle-joint/re-ax-13417. The same part is listed "
           "by TRW JAR754 as 193 mm (https://www.autoersatzteile.de/13677987-trw) and by Febi 103018 as 185 mm "
           "with internal thread M14x1.5 (https://spareto.com/products/febi-bilstein-tie-rod-axle-joint/103018): "
           "different measuring methods; 210/211 is the overall length including the joint housing (Delphi "
           "outline)")
S_TRE = ("tie rod end (OE 485202867R, Logan 2004-): taper 12.2 mm, thread M14x1.5 - "
         "https://spareto.com/products/fag-tie-rod-end/840-1020-10; procedure (locknut, pin nut, puller Tav. "
         "476): https://www.renaultbook.ru/en/Logan/2/chassis/steering")
S_RACK = ("rack Elstock 11-1882 (JTEKT, OE 490011431R / 490014306R, Logan 2012-, left-hand drive): length 1011, "
          "hydraulic, 3.2 turns of the steering wheel, inlet 11 / outlet 12 mm, mounting holes 12 mm, input shaft "
          "height 85 - https://spareto.com/products/elstock-steering-gear/11-1882")
S_PUMP = ("pump TRW JPR1039 (OE 491101451R / 491108936R; Logan II and Logan MCV II 1.2 16V and LPG, 2012-): "
          "hydraulic (ZF), 100 bar, mounting hole spacing 80 mm, suction connection 16 mm - "
          "https://www.onlinecarparts.co.uk/trw-12856308.html (data from a search engine, page 403)")
S_RES = ("Dacia manual NU 993-8 p. 4.11 "
         "(https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf): power steering fluid "
         "reservoir 4 or 5 depending on the engine, MINI/MAXI marks, check when cold; position in the engine bay "
         "estimate")

# --- key positions (m) ------------------------------------------------------------------------
R = c.WHEEL_RADIUS                  # 0.311
FY = c.TRACK_FRONT / 2              # 0.7465
ET = 0.040
HUB_F = FY + ET                     # wheel face = outer face of the disc hat (Brakes keeps it)
HUB_FL = HUB_F - 0.0062             # hub flange face 0.2 mm inside the 6 mm disc hat (Brakes hat 0.7805..0.7865); gap avoids a coplanar clash
SIDES = ((1, "L"), (-1, "R"))       # +Y = left = driver side (LHD)
STRUT_A = (0.0, 0.622, 0.390)       # strut axis bottom (in the clevis), |y|
STRUT_B = (0.0, 0.560, 0.850)       # strut axis top; mount top Z 0.877 = INTERFACES
BJ = (0.0, 0.672, 0.165)            # lower ball joint centre, |y|
RACK_X, RACK_Z = -0.180, 0.300      # rack axis on top of the subframe crossmember (estimate)
RACK_HALF = 1.011 / 2               # Elstock 11-1882: 1011 mm between axial-joint thread ends
AX_LEN = 0.210                      # axial joint overall length (Delphi TA2890 210, MOOG 211)
AX_IN = RACK_HALF - AX_LEN          # 0.2955: inner face of the axial-joint housing
TRE_BALL = (RACK_X, 0.590, 0.318)   # outer tie-rod ball (|y|), under the steering-arm eye
FW = Vector((-0.590, 0.320, 0.530))  # steering column joint (INTERFACES)
PUMP = (0.390, -0.237, 0.565)       # moved from INTERFACES (0.30, -0.30, 0.55): see status, out of the engine block
BELT_Y = -0.270                     # accessory belt plane (Powertrain Accessory_belt y -0.275..-0.265)
RES = (0.170, -0.500, 0.660)        # power-steering reservoir (estimate), clear of the LPG harness

ACC_R = ("After an accident check: ")
ACC_FR = (ACC_R + "wheel alignment (toe, camber, caster) – if the steering wheel sits crooked or the car pulls to "
                  "the right, something on the right side is bent; ")

c.reset_scene()
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
mats["spring"] = c.material("Spring", (0.75, 0.80, 0.30, 1.0))
mats["rubber"] = c.material("Rubber", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mats["hose_ps"] = c.material("Power_steering_hose", (0.15, 0.15, 0.35, 1.0))
mats["steel"] = c.material("Steel_light", (0.70, 0.72, 0.75, 1.0), metallic=0.7, roughness=0.35)
mats["bolt"] = c.material("Bolt_zinc", (0.85, 0.80, 0.45, 1.0), metallic=0.8, roughness=0.3)
mats["reservoir"] = c.material("Reservoir", (0.92, 0.90, 0.80, 1.0))
mats["cast_iron"] = c.material("Cast_iron_steering_knuckle", (0.32, 0.34, 0.36, 1.0), metallic=0.4, roughness=0.6)


def put(obj, system, source=S_EST, note="", faults="", level=1):
    c.tag(obj, system, level, source, note, faults)
    return obj


# --- geometry helpers ---------------------------------------------------------------------------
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


def hexnut(name, p1, p2, af, system, mat=None):
    """Hex nut or bolt head between p1 and p2; af = width across flats."""
    return rod(name, p1, p2, af / math.sqrt(3), system, mat or mats["bolt"], seg=6)


def bolt(name, head, tip, d, af, head_h, system, nut_at=None):
    """Bolt: hex head at `head`, shank to `tip`, optional nut centred at fraction nut_at."""
    head, tip = Vector(head), Vector(tip)
    ax = (tip - head).normalized()
    parts = [rod(f"_sh{name}", tuple(head), tuple(tip), d / 2, system, mats["bolt"], seg=10)]
    obj = hexnut(name, tuple(head - ax * head_h), tuple(head), af, system)
    if nut_at is not None:
        n0 = head + (tip - head) * nut_at
        parts.append(hexnut(f"_nt{name}", tuple(n0), tuple(n0 + ax * d * 0.8), af, system))
    return merge(obj, parts)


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


def ball(name, center, r, system, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=r)
    for v in bm.verts:
        v.co += Vector(center)
    return _finish(name, bm, system, mat)


def lathe_axis(name, profile, base, axis, system, mat=None, seg=32, smooth=True):
    """Revolve a closed (radius, t) profile around the line base + t*axis."""
    base, axis = Vector(base), Vector(axis).normalized()
    u = Vector((1, 0, 0)) if abs(axis.x) < 0.9 else Vector((0, 1, 0))
    u = (u - axis * u.dot(axis)).normalized()
    w = axis.cross(u)
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        d = u * math.cos(a) + w * math.sin(a)
        rings.append([bm.verts.new(base + axis * t + d * r) for r, t in profile])
    n = len(profile)
    for i in range(seg):
        a, b = rings[i], rings[(i + 1) % seg]
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new((a[j], a[k], b[k], b[j]))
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
    return _finish(name, bm, system, mat, smooth=False)


def sweep(name, pts, w, h, system, mat=None, h_end=None):
    """Box section w x h (h along the local 'up') swept along a polyline: pressed rails, arms."""
    pts = [Vector(p) for p in pts]
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-6 else Vector((0, 1, 0))
        up = side.cross(t).normalized()
        hh = h if h_end is None else h + (h_end - h) * i / (len(pts) - 1)
        rings.append([bm.verts.new(p + side * sx * w / 2 + up * sz * hh / 2)
                      for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for a, b in zip(rings, rings[1:]):
        for j in range(4):
            k = (j + 1) % 4
            bm.faces.new((a[j], a[k], b[k], b[j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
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


def spring(name, p1, p2, mean_r, wire_r, turns, system, mat=None, closed=0.6):
    """Coil spring with closed (flat) end coils: `closed` turns at each end without pitch."""
    p1, p2 = Vector(p1), Vector(p2)
    ax = p2 - p1
    L = ax.length
    a = ax.normalized()
    u = Vector((1, 0, 0)) if abs(a.x) < 0.9 else Vector((0, 1, 0))
    u = (u - a * u.dot(a)).normalized()
    w = a.cross(u)
    steps = int(turns * 20)
    active = turns - 2 * closed
    pts = []
    for i in range(steps + 1):
        tt = turns * i / steps
        if tt < closed:
            h = wire_r + 2 * wire_r * tt / closed * 0.5
        elif tt > turns - closed:
            h = L - wire_r - 2 * wire_r * (turns - tt) / closed * 0.5
        else:
            h0, h1 = 2 * wire_r, L - 2 * wire_r
            h = h0 + (h1 - h0) * (tt - closed) / active
        ang = 2 * math.pi * tt
        pts.append(tuple(p1 + a * h + (u * math.cos(ang) + w * math.sin(ang)) * mean_r))
    return tube(name, pts, wire_r, system, mat or mats["spring"], smooth=False)


def strut_at(s, z):
    a, b = Vector(STRUT_A), Vector(STRUT_B)
    p = a + (b - a) * ((z - a.z) / (b.z - a.z))
    return (p.x, s * p.y, p.z)


def m(p, s):
    return (p[0], s * p[1], p[2])


# =================================================================================================
# FRONT AXLE - subframe
# =================================================================================================
SUB_Z = 0.175
sub = sweep("Subframe", [(-0.215, 0.300, 0.180), (-0.215, -0.300, 0.180)], 0.080, 0.050, "Front_axle")
parts = []
for s in (1, -1):
    rail = [(0.150, s * 0.500, 0.168), (0.070, s * 0.335, SUB_Z), (-0.020, s * 0.290, SUB_Z),
            (-0.150, s * 0.295, SUB_Z), (-0.205, s * 0.360, SUB_Z), (-0.240, s * 0.470, 0.168)]
    parts.append(sweep(f"_rail{s}", rail, 0.060, 0.042, "Front_axle"))
    for x0, y0 in ((0.150, 0.500), (-0.240, 0.470)):          # body mounting pads (4 bolts)
        parts.append(rod(f"_pad{s}{x0}", (x0, s * y0, 0.150), (x0, s * y0, 0.179), 0.030, "Front_axle"))
    for xc in (0.036, -0.036):                                # front-bush fork (bolt along X)
        parts.append(obox(f"_fork{s}{xc}", (xc, s * 0.318, 0.176), (0.006, 0.070, 0.048), "Front_axle"))
    for zc in (0.141, 0.247):                                 # rear-bush bracket plates (vertical bolt)
        parts.append(slab(f"_rbp{s}{zc}", [(-0.235, s * 0.360), (-0.150, s * 0.330), (-0.140, s * 0.420),
                                            (-0.170, s * 0.462), (-0.215, s * 0.445)][::s],
                          lambda x, y, zc=zc: zc + 0.003, 0.006, "Front_axle"))
    parts.append(obox(f"_arbf{s}", (-0.290, s * 0.250, 0.169), (0.090, 0.060, 0.006), "Front_axle"))
    parts.append(obox(f"_rbw{s}", (-0.195, s * 0.350, 0.194), (0.030, 0.006, 0.112), "Front_axle"))
merge(sub, parts)
put(sub, "Front_axle", S_RB_SUB,
    "subframe (berceau): rear crossmember (carries the rack and the engine torque rod) + 2 pressed side members "
    "with 4 washers for the bolts to the body, fork of the arm's front bushing (bolt lengthwise) and bracket of "
    "the rear vertical bushing. What belongs on the frame comes from a source; shape and dimensions estimate.",
    ACC_R + "bending of the frame from below (rollover, hitting a stone/kerb) – the geometry is out and cannot be "
            "set; look for dents and scraped paint. Corrosion of the bolt washers. The frame is lowered only when "
            "replacing the rack or clutch: first undo the steering universal joint bolt, support the engine, fit "
            "threaded rods (Tav. 1747) in place of 4 bolts, lower by ~20 cm; set the geometry after refitting.", level=1)

for s, sn in SIDES:
    for x0, y0, pn in ((0.150, 0.500, "F"), (-0.240, 0.470, "R")):
        put(bolt(f"Bolt_subframe_{pn}{sn}", (x0, s * y0, 0.150), (x0, s * y0, 0.232), 0.012, 0.018,
                 0.010, "Front_axle"),
            "Front_axle", S_RB_SUB, "subframe bolt into the body chassis rail (from below); diameter M12 and "
                                        "spanner size estimate",
            "Rusted subframe bolt in the welded nut of the chassis rail – soak with WD-40 before undoing, if it "
            "shears the nut in the rail must be drilled out/rewelded. Always tighten to the specified torque.")
    put(sweep(f"Strut_subframe_{sn}", [(-0.245, s * 0.475, 0.172), (-0.400, s * 0.500, 0.185),
                                              (-0.520, s * 0.505, 0.200)], 0.040, 0.006, "Front_axle"),
        "Front_axle", S_RB_SUB, "flat brace from the rear corner of the frame rearwards to the body (upper "
                                    "bolt into the floor); shape, length and position estimate",
        "Bent brace (impact from below) or rusted upper bolt; the brace holds the frame against lengthwise "
        "movement – without it knocking when braking.")
# engine rear mount (torque rod, Powertrain) bracket on the crossmember front
br = obox("Console_linkage_engine", (-0.155, 0.058, 0.232), (0.040, 0.006, 0.054), "Front_axle")
merge(br, [obox("_kt2", (-0.155, 0.102, 0.232), (0.040, 0.006, 0.054), "Front_axle"),
           obox("_kt3", (-0.165, 0.080, 0.208), (0.060, 0.050, 0.006), "Front_axle"),
           bolt("_ktb", (-0.143, 0.050, 0.250), (-0.143, 0.112, 0.250), 0.010, 0.016, 0.008, "Front_axle")])
put(br, "Front_axle", S_RB_SUB, "fork on the front side of the rear crossmember for the rear engine torque "
                                    "rod (rod = Powertrain) with a bolt across; position from the end of the "
                                    "Powertrain rod, shape estimate",
    "A worn-out engine torque rod bush (Powertrain) shows as a jolt when pulling away/changing gear; check that "
    "the bolt in the fork has not come loose.")

# =================================================================================================
# per side: strut, spring, top mount, knuckle, bearing, hub, lower arm, anti-roll bar link
# =================================================================================================
for s, sn in SIDES:
    n = "F" + sn
    right = sn == "R"
    rp = ACC_FR if right else ""

    # --- strut (TRW JGM1152T: body 45, rod 20) ------------------------------------------------------
    body = rod(f"Damper_front_{n}", strut_at(s, 0.470), strut_at(s, 0.660), 0.0225, "Front_axle", seg=24)
    cl0, cl1 = strut_at(s, 0.390), strut_at(s, 0.475)
    clev = rod(f"Fork_damper_{n}", cl0, cl1, 0.0265, "Front_axle", seg=24)
    merge(clev, [obox(f"_clv{n}{k}", (k * 0.026, strut_at(s, 0.43)[1] - s * 0.020, 0.430), (0.006, 0.050, 0.085),
                      "Front_axle") for k in (1, -1)])
    put(clev, "Front_axle", S_RB_STRUT, "fork welded to the bottom of the damper body (part of the strut): "
                                            "collar + 2 cheeks with two holes, the upper lug of the steering "
                                            "knuckle goes into it; shape estimate",
        rp + "Cracked fork weld or worn-out holes: knocking, the wheel changes camber – the whole strut is "
             "replaced.",
        level=1)
    put(body, "Front_axle", S_FSHOCK,
        "damper body diameter 45 (TRW JGM1152T), fork at the bottom (Fork_damper), 2 bolts lengthwise into the "
        "steering knuckle; strut length in the model 460 mm (catalogue 350-503)",
        rp + ("bent strut (tube at the knuckle) – after a side impact to the wheel it bends right here. "
              if right else "") + "Leaking or tired damper: bouncing, tapping over bumps, the car 'floats', "
                                  "scalloped patches on the tyre, longer braking distance. Replace in pairs. "
                                  "Before undoing the fork bolts mark the position with a felt-tip (it holds the "
                                  "camber).", level=3)
    for k, zb in ((1, 0.410), (2, 0.452)):
        y0 = strut_at(s, zb)[1] - s * 0.022
        put(bolt(f"Bolt_fork_damper_{n}_{k}", (0.040, y0, zb), (-0.045, y0, zb), 0.014, 0.021, 0.010,
                 "Front_axle", nut_at=0.86),
            "Front_axle", S_RB_STRUT, "damper-to-knuckle fork bolt (2 pcs), lengthwise with the nut at the "
                                          "rear; M14 and 21 mm spanner estimate",
            "Loose fork bolts: knocking and a change of camber; rusted: soak, when replacing the strut use new "
            "bolts and nuts.")
    put(obox(f"Bracket_hose_on_strut_{n}", (-0.028, strut_at(s, 0.540)[1], 0.540), (0.030, 0.004, 0.024),
             "Front_axle"),
        "Front_axle", S_RB_STRUT, "sheet-metal tab with a hole on the strut for the brake hose bracket (1 "
                                      "bolt); hose = Brakes; position on the strut estimate",
        "Hose in the bracket: when replacing the strut undo only the bracket bolt, do not disconnect the hose.")
    put(rod(f"Damper_rod_front_{n}", strut_at(s, 0.660), strut_at(s, 0.872), 0.010, "Front_axle", mats["steel"]),
        "Front_axle", S_FSHOCK, "piston rod 20 mm; thread with nut at the top (undone with a special spanner "
                                    "while holding the hexagon on the piston rod)",
        "A rusty or scratched piston rod destroys the seal – the damper starts to leak. Undo the piston rod nut "
        "only with the spring compressed (spring compressor), otherwise the spring shoots out.", level=2)
    put(merge(rod(f"Bump_stop_dust_boot_{n}", strut_at(s, 0.670), strut_at(s, 0.800), 0.018, "Front_axle",
                  mats["rubber"], r2=0.016),
              [rod(f"_dor{n}", strut_at(s, 0.760), strut_at(s, 0.805), 0.024, "Front_axle", mats["rubber"])]),
        "Front_axle", S_RB_STRUT, "piston rod dust cover and rubber bump stop (under the upper seat); shape "
                                      "estimate",
        "Torn dust cover: sand on the piston rod – destroys the damper seal. Disintegrated bump stop: hard knock "
        "on full compression. Replace together with the damper (dust cover + bump stop kit).")
    put(rod(f"Cup_spring_front_{n}", strut_at(s, 0.638), strut_at(s, 0.646), 0.079, "Front_axle"),
        "Front_axle", S_EST, "lower spring seat welded to the strut (above the tyre)",
        "Corroded seat – the spring may break off at the end.")
    put(spring(f"Spring_front_{n}", strut_at(s, 0.646), strut_at(s, 0.812), 0.0715, 0.006, 4.5,
               "Front_axle"),
        "Front_axle", S_SPRING, "coil spring outer diameter 155, wire 12 (Sandero II, not confirmed for Logan "
                                    "II); free length 313, in the model compressed under the weight of the car to "
                                    "~166 (estimate), 4.5 coils",
        "Broken lower end of the spring: knocking when turning, car lower on one side, the tyre can be cut on the "
        "spring. Sagged spring: lower ride height. Replace only with a spring compressor.")
    top = rod(f"Upper_mount_{n}", strut_at(s, 0.812), strut_at(s, 0.822), 0.080, "Front_axle", mats["steel"])
    merge(top, [rod(f"_tmr{n}", strut_at(s, 0.822), strut_at(s, 0.858), 0.060, "Front_axle", mats["rubber"]),
                rod(f"_tmc{n}", strut_at(s, 0.858), strut_at(s, 0.862), 0.075, "Front_axle", mats["steel"]),
                hexnut(f"_tmn{n}", strut_at(s, 0.862), strut_at(s, 0.877), 0.022, "Front_axle")])
    put(top, "Front_axle", S_IF + "; " + S_RB_STRUT,
        "top mount: upper spring seat, rubber bushing in the strut tower, cover with the piston rod nut on top "
        "(top point Z 0.877 and Y +-0.561 = interface); nut spanner 22 estimate",
        "Worn rubber of the top mount: knocking at the top over bumps, the steering wheel does not return. A "
        "common fault on Logans. The whole strut taken out of the car is dismantled with a spring compressor to "
        "replace it.", level=2)
    put(lathe_axis(f"Bearing_upper_mount_{n}", [(0.030, 0.0), (0.058, 0.0), (0.058, 0.012), (0.030, 0.012)],
                   strut_at(s, 0.822), Vector(strut_at(s, 0.9)) - Vector(strut_at(s, 0.8)), "Front_axle",
                   mats["steel"]),
        "Front_axle", S_EST, "axial bearing under the top mount (turns with the strut when steering)",
        "Seized or rusty top mount bearing: clicking and creaking when turning the steering wheel on the spot, "
        "the spring 'jumps', the wheel does not return. Replaced together with the top mount.")

    # --- knuckle (cast) ---------------------------------------------------------------------------
    hz = R
    kn = lathe_axis(f"Steering_knuckle_{n}", [(0.036, 0.0), (0.050, 0.0), (0.050, 0.044), (0.036, 0.044)],
                    (0, s * 0.690, hz), (0, s, 0), "Front_axle", mats["cast_iron"])
    ear = strut_at(s, 0.430)
    kparts = [
        sweep(f"_kup{n}", [(0.0, s * 0.712, hz + 0.058), (0.0, s * 0.684, 0.375),
                           (0.0, ear[1] - s * 0.020, 0.400)], 0.046, 0.020, "Front_axle", h_end=0.016),
        obox(f"_kear{n}", (0.0, ear[1] - s * 0.020, 0.432), (0.046, 0.016, 0.070), "Front_axle"),
        sweep(f"_klo{n}", [(0.0, s * 0.712, hz - 0.050), (0.0, s * 0.700, 0.240), (0.0, s * 0.674, 0.205)],
              0.044, 0.020, "Front_axle"),
        rod(f"_kbj{n}", (0.0, s * 0.672, 0.180), (0.0, s * 0.672, 0.220), 0.019, "Front_axle"),
        obox(f"_kbp{n}", (0.0, s * 0.652, 0.200), (0.040, 0.026, 0.030), "Front_axle"),
        sweep(f"_karm{n}", [(-0.054, s * 0.680, hz + 0.012), (-0.072, s * 0.655, 0.326), (-0.120, s * 0.625, 0.332),
                            (TRE_BALL[0], s * TRE_BALL[1], TRE_BALL[2] + 0.018)], 0.026, 0.014, "Front_axle"),
        rod(f"_keye{n}", (TRE_BALL[0], s * TRE_BALL[1], TRE_BALL[2] + 0.012),
            (TRE_BALL[0], s * TRE_BALL[1], TRE_BALL[2] + 0.036), 0.016, "Front_axle"),
        rod(f"_kabs{n}", (-0.062, s * 0.672, hz + 0.055), (-0.062, s * 0.692, hz + 0.055), 0.012, "Front_axle"),
    ]
    for ang in (math.radians(125), math.radians(195)):          # caliper-bracket lugs behind the axle
        kparts.append(obox(f"_klug{n}{ang:.1f}", (0.078 * math.cos(ang), s * 0.712, hz + 0.078 * math.sin(ang)),
                           (0.030, 0.026, 0.026), "Front_axle"))
    for o in kparts:
        o.data.materials.clear()
        o.data.materials.append(mats["cast_iron"])
    merge(kn, kparts)
    put(kn, "Front_axle", S_RB_BEAR + "; " + S_RB_STRUT,
        "cast steering knuckle: bearing housing (bore 72), lug at the top into the damper fork, ball joint eye "
        "with pinch bolt at the bottom, steering arm with the track rod end eye at the rear, 2 lugs for the "
        "caliper bracket, ABS sensor hole; shape simplified, bearing bore dimension from the source",
        rp + ("bent steering arm or knuckle – the wheel is then out of toe even after adjusting the tie rods; "
              "compare angles left and right. " if right else "") + "Loose fork bolts: knocking, the camber "
                                                                   "changes. Bearing replacement = take the "
                                                                   "steering knuckle out and press (press, tubes "
                                                                   "36.5/50/65/70 mm).", level=2)
    put(bolt(f"Bolt_ball_joint_{n}", (0.030, s * 0.652, 0.200), (-0.030, s * 0.652, 0.200), 0.010, 0.016,
             0.008, "Front_axle", nut_at=0.85),
        "Front_axle", S_RB_SUB, "the pinch bolt of the knuckle eye holds the lower arm pin (the pin is "
                                    "knocked out with a pry bar, not with a puller); the bolt runs in the groove "
                                    "of the pin - the pin will not come out unless it is removed. Size M10 "
                                    "estimate",
        "Rusted pinch bolt or pin in the eye: soak, knock out the bolt, open the eye slightly with a wedge; "
        "replace the bolt with a new one.")

    # --- bearing, circlip, ABS ring, hub ------------------------------------------------------------
    put(lathe_axis(f"Bearing_front_{n}", [(0.0185, 0.0), (0.036, 0.0), (0.036, 0.037), (0.0185, 0.037)],
                   (0, s * 0.692, hz), (0, s, 0), "Front_axle", mats["steel"], seg=48),
        "Front_axle", S_BEAR, "double-row ball bearing 37 x 72 x 37 (VKBA 3637, ABS version) pressed into the "
                                  "steering knuckle",
        (ACC_R + "bearing after a hard impact to the wheel (play, humming). " if right else "")
        + "Worn bearing: humming that grows with speed, changes when turning, wheel play. Replacement: press out "
          "the hub (tube 36.5), remove the circlip, press the bearing on the outer race (70 mm), the hub on the "
          "inner (50 mm). Undo the driveshaft nut only with the car on the lift.", level=3)
    put(lathe_axis(f"Circlip_bearing_{n}", [(0.034, 0.0), (0.039, 0.0), (0.039, 0.0015), (0.034, 0.0015)],
                   (0, s * 0.6885, hz), (0, s, 0), "Front_axle", mats["steel"]),
        "Front_axle", S_RB_BEAR, "bearing circlip in the groove of the steering knuckle (inner side)",
        "Forgotten or not fully seated circlip: the bearing 'wanders' and hums. Circlip pliers.", level=1)
    put(lathe_axis(f"Reluctor_ring_ABS_{n}", [(0.022, 0.0), (0.032, 0.0), (0.032, 0.002), (0.022, 0.002)],
                   (0, s * 0.690, hz), (0, s, 0), "Front_axle", mats["rubber"]),
        "Front_axle", S_RB_BEAR, "magnetic ABS impulse ring on the inner side of the bearing (the ABS sensor "
                                     "in the knuckle reads against it; sensor = Brakes)",
        "The ring must not be damaged or magnetised (no marking on the bearing); press the bearing in with the "
        "ring inwards, otherwise the ABS light comes on.", level=1)
    hub = rod(f"Hub_front_{n}", (0, s * 0.694, hz), (0, s * (HUB_FL - 0.0095), hz), 0.0184, "Front_axle", seg=24)
    put(hub, "Front_axle", S_RB_BEAR, "hub with splines for the driveshaft, pressed into the inner race of "
                                          "the bearing (driveshaft and its nut = Powertrain)",
        "Loose driveshaft nut: knocking, destroys the bearing. The nut is tightened to torque and not reused.", level=2)
    fl = lathe_axis(f"Flange_hub_{n}", [(0.0185, 0.0), (0.060, 0.0), (0.060, 0.0095), (0.0295, 0.0095),
                                           (0.0295, 0.0155), (0.0185, 0.0155)],
                    (0, s * (HUB_FL - 0.0095), hz), (0, s, 0), "Front_axle", seg=48, smooth=False)
    boolean_cut(fl, [c.cylinder(f"_flh{n}{k}", (0.050 * math.cos(math.pi / 4 + k * math.pi / 2), s * (HUB_F - 0.011),
                                                hz + 0.050 * math.sin(math.pi / 4 + k * math.pi / 2)),
                                0.006, 0.03, cols["Front_axle"], axis="Y", segments=12) for k in range(4)])
    put(fl, "Front_axle", "4x100, stud M12x1.5: https://tirewheelguide.com/sizes/dacia/logan/2014/",
        "hub flange with 4 M12x1.5 threads on a 100 pitch circle and a 60 centring spigot for the disc/wheel; the "
        "disc hat goes between the flange and the wheel",
        "Rust on the contact face: the disc does not sit flat – run-out, pulsing when braking. When replacing the "
        "disc clean the face with a wire brush. Wheel bolts 105 Nm crosswise.", level=3)

    # --- lower arm (Delphi TC3920: 371 x 234 x 92) -----------------------------------------------
    outline = [(0.018, 0.680), (0.024, 0.600), (0.022, 0.372), (-0.024, 0.372), (-0.060, 0.418),
               (-0.140, 0.408), (-0.190, 0.398), (-0.204, 0.420), (-0.196, 0.448), (-0.150, 0.466),
               (-0.070, 0.600), (-0.018, 0.680)]
    pts = [(x, s * y) for x, y in outline]
    if s < 0:
        pts = pts[::-1]
    arm = slab(f"Lower_arm_{n}", pts, lambda x, y: 0.190 - 0.012 * (abs(y) - 0.372) / 0.31, 0.020,
               "Front_axle")
    merge(arm, [rod(f"_ajh{n}", (BJ[0], s * BJ[1], 0.150), (BJ[0], s * BJ[1], 0.180), 0.020, "Front_axle"),
                rod(f"_afs{n}", (-0.030, s * 0.345, 0.176), (0.030, s * 0.345, 0.176), 0.024, "Front_axle"),
                rod(f"_ars{n}", (-0.170, s * 0.420, 0.148), (-0.170, s * 0.420, 0.240), 0.034, "Front_axle")])
    put(arm, "Front_axle", S_ARM,
        "lower triangular arm (pressed sheet) with a pressed-in ball joint, front bushing horizontal (axis "
        "lengthwise), large rear bushing vertical; outline 371 x 234 x 92 from the source, pressings simplified",
        rp + ("bent arm (right wheel hitting an obstacle or kerb) – caster and wheelbase off on the right, the "
              "car pulls. " if right else "") + "Worn arm bushings: knocking, the wheel moves "
                                                                "when braking, steering wheel jerking. The arm is "
                                                                "replaced complete with joint and bushings: "
                                                                "remove the pin pinch bolt in the steering "
                                                                "knuckle, lever out the pin, undo the front "
                                                                "(lengthwise) and rear (vertical) bolt. Tighten "
                                                                "the bushing bolts only with the car on its "
                                                                "wheels (otherwise the rubber twists).", level=3)
    put(rod(f"Bushing_arm_front_{n}", (-0.032, s * 0.345, 0.176), (0.032, s * 0.345, 0.176), 0.020,
            "Front_axle", mats["rubber"]),
        "Front_axle", S_ARM, "front arm bushing, axis lengthwise, in the subframe fork",
        "Torn rubber: knocking when pulling away and braking.", level=2)
    put(rod(f"Bushing_arm_rear_{n}", (-0.170, s * 0.420, 0.146), (-0.170, s * 0.420, 0.242), 0.028,
            "Front_axle", mats["rubber"]),
        "Front_axle", S_ARM, "rear (large) arm bushing, axis vertical, between two plates of the frame",
        "Worn rear bushing: the wheel 'moves away' when braking, the car does not hold a straight line, knocking. "
        "Powerflex and others sell it separately; it can be pressed out only with a tool.", level=2)
    put(bolt(f"Bolt_arm_front_{n}", (0.050, s * 0.345, 0.176), (-0.050, s * 0.345, 0.176), 0.012, 0.018,
             0.010, "Front_axle", nut_at=0.88),
        "Front_axle", S_RB_SUB, "lengthwise bolt of the front bushing in the frame fork; M12 estimate",
        "Tighten with the car on its wheels. Rusted bolt in the bushing sleeve: often has to be cut off.")
    put(bolt(f"Bolt_arm_rear_{n}", (-0.170, s * 0.420, 0.128), (-0.170, s * 0.420, 0.268), 0.012, 0.018,
             0.010, "Front_axle", nut_at=0.86),
        "Front_axle", S_RB_SUB, "vertical bolt of the rear bushing between the frame plates; M12 estimate",
        "Tighten with the car on its wheels.")
    put(merge(ball(f"Ball_joint_{n}", (BJ[0], s * BJ[1], BJ[2]), 0.016, "Front_axle", mats["steel"]),
              [rod(f"_bjs{n}", (0.0, s * 0.672, BJ[2]), (0.0, s * 0.672, 0.222), 0.009, "Front_axle",
                   mats["steel"], r2=0.008),
               rod(f"_bjb{n}", (0.0, s * 0.672, 0.180), (0.0, s * 0.672, 0.192), 0.019, "Front_axle",
                   mats["rubber"], r2=0.012)]),
        "Front_axle", S_ARM + "; pin diameter 18 (SASIC 7474018, older Logan OE) - "
                                  "https://spareto.com/products/sasic-track-control-arm/7474018",
        "lower ball joint pressed into the arm (cannot be replaced separately), cylindrical 18 pin with a groove "
        "for the pinch bolt in the knuckle eye, rubber boot",
        (ACC_FR + "ball joint after an impact (play). " if right else "") + "Worn-out ball joint: knocking from below, "
                                                                    "wheel play when rocking (lever between the "
                                                                    "arm and the knuckle); broken-off pin = the "
                                                                    "wheel drops out. Torn boot – water, rapid "
                                                                    "wear. The whole arm is replaced.", level=2)

    # --- anti-roll bar link (78 mm) and bush ------------------------------------------------------
    lx, ly = -0.130, s * 0.540
    link = rod(f"Link_rod_anti_roll_bar_{n}", (lx, ly, 0.172), (lx, ly, 0.250), 0.004, "Front_axle", mats["steel"])
    merge(link, [rod(f"_lkp{n}{k}", (lx, ly, zc - 0.009), (lx, ly, zc + 0.009), 0.014, "Front_axle", mats["rubber"])
                 for k, zc in enumerate((0.195, 0.222))]
          + [hexnut(f"_lkn{n}{k}", (lx, ly, z0), (lx, ly, z0 + 0.007), 0.013, "Front_axle")
             for k, z0 in enumerate((0.172, 0.243))])
    put(link, "Front_axle", S_LINK, "short vertical link between the rear part of the arm and the end of the "
                                        "anti-roll bar, rubber washers and M8 nuts (13 mm spanner) at both ends; "
                                        "length 78 from the source, position on the arm estimate",
        "Worn-out link rubbers: light knocking at low speed over bumps. Simple replacement: 2 M8 nuts (13 mm "
        "spanner), cut/burn off rusted nuts.", level=2)
    put(merge(obox(f"Bush_anti_roll_bar_{sn}", (-0.300, s * 0.250, 0.195), (0.040, 0.034, 0.042),
                   "Front_axle", mats["rubber"]),
              []),
        "Front_axle", S_ARBB, "rubber bush of the anti-roll bar (inner diameter 23)",
        "Worn bushes: creaking and dull knocking over bumps, mainly in winter. Replacement: undo the 2 clamp "
        "bolts, slit the bush open/fit it on.", level=1)
    tr = lathe_axis(f"Caliper_bush_anti_roll_bar_{sn}",
                    [(0.022, -0.017), (0.025, -0.017), (0.025, 0.017), (0.022, 0.017)],
                    (-0.300, s * 0.250, 0.195), (0, 1, 0), "Front_axle", mats["steel"])
    merge(tr, [obox(f"_trf{sn}{k}", (-0.300 + k * 0.034, s * 0.250, 0.174), (0.022, 0.034, 0.004),
                    "Front_axle", mats["steel"]) for k in (1, -1)]
          + [bolt(f"_trb{sn}{k}", (-0.300 + k * 0.034, s * 0.250, 0.181), (-0.300 + k * 0.034, s * 0.250, 0.150),
                  0.008, 0.013, 0.006, "Front_axle") for k in (1, -1)])
    put(tr, "Front_axle", S_EST, "sheet-metal bush clamp with 2 bolts into the subframe (M8 estimate)",
        "Rusted clamp bolts; soak first when replacing the bushes.")

# --- anti-roll bar ------------------------------------------------------------------------------
ARB = [(-0.130, 0.540, 0.236), (-0.200, 0.540, 0.232), (-0.285, 0.440, 0.215), (-0.300, 0.300, 0.195),
       (-0.300, -0.300, 0.195), (-0.285, -0.440, 0.215), (-0.200, -0.540, 0.232), (-0.130, -0.540, 0.236)]
put(tube("Anti_roll_bar", ARB, 0.0115, "Front_axle", mats["Front_axle"]),
    "Front_axle", S_ARBB, "torsion anti-roll bar behind the rear crossmember of the subframe, ends linked to "
                              "the arms; diameter 23 per the bush (Logan, not verified for II), route estimate",
    "Broken anti-roll bar (rare): more body roll in corners. Worn mounting rubbers and links: knocking.")

# =================================================================================================
# STEERING
# =================================================================================================
# --- rack housing: main tube, power cylinder (right), pinion/valve housing (left), mounts ----------
rack = rod("Rack_steering", (RACK_X, -0.235, RACK_Z), (RACK_X, 0.235, RACK_Z), 0.022, "Steering")
merge(rack, [rod("_pwr", (RACK_X, -0.225, RACK_Z), (RACK_X, 0.000, RACK_Z), 0.030, "Steering"),
             rod("_pw1", (RACK_X, -0.200, RACK_Z + 0.026), (RACK_X, -0.200, RACK_Z + 0.038), 0.008, "Steering"),
             rod("_pw2", (RACK_X, -0.010, RACK_Z + 0.026), (RACK_X, -0.010, RACK_Z + 0.038), 0.008, "Steering")]
      + [rod(f"_mnt{y}", (RACK_X, y - 0.022, RACK_Z), (RACK_X, y + 0.022, RACK_Z), 0.027, "Steering")
         for y in (0.180, -0.200)])
put(rack, "Steering", S_RACK + "; " + S_RB_SUB,
    "JTEKT rack housing with hydraulic power cylinder (the thick part on the right, 2 connections), on the rear "
    "crossmember of the subframe with 2 clamps; overall length 1011 between the ends of the inner tie rod joints "
    "(source), position on the frame estimate, turning radius 10.8 m",
    ACC_R + "tightness and straightness of the rack after an impact through the wheel (oil leak at the bellows). "
            "Worn rack: knocking felt in the steering wheel over bumps, oil leak (wet bellows, the level in the "
            "reservoir falls), heavy steering to one side. Rack replacement = lower the subframe (see Subframe).", level=3)
put(tube("Pipes_rack", [(RACK_X - 0.012, 0.200, RACK_Z + 0.040), (RACK_X - 0.012, 0.100, RACK_Z + 0.040),
                            (RACK_X - 0.012, -0.010, RACK_Z + 0.040)], 0.003, "Steering", mats["steel"]),
    "Steering", S_RACK, "steel pipes from the valve to both sides of the power cylinder (simplified)",
    "Corroded pipes and union nuts on the rack: oil leak, drops under the middle of the car.")
pin_bot = Vector((RACK_X, 0.215, RACK_Z - 0.028))
pin_top = Vector((RACK_X - 0.030, 0.232, RACK_Z + 0.085))
pin = rod("Pinion_steering", tuple(pin_bot), tuple(pin_top - (pin_top - pin_bot).normalized() * 0.025), 0.028, "Steering")
merge(pin, [obox("_valve", (RACK_X - 0.012, 0.222, RACK_Z + 0.048), (0.066, 0.056, 0.046), "Steering"),
            rod("_inp", tuple(pin_top - (pin_top - pin_bot).normalized() * 0.026), tuple(pin_top), 0.009,
                "Steering", mats["steel"])])
put(pin, "Steering", S_RACK, "pinion housing with rotary valve on the driver's side (left); input shaft with "
                           "splines 85 above the rack axis (source), inclination estimate",
    "Leaking valve: oil on the pinion, the assistance 'bites' unevenly, the steering wheel tugs.", level=2)
for nm, dy, d, af in (("Fitting_pressure_rack", -0.012, 0.011, 0.017), ("Fitting_return_rack", 0.016, 0.012, 0.019)):
    p0 = (RACK_X - 0.045, 0.222 + dy, RACK_Z + 0.052)
    put(hexnut(nm, p0, (RACK_X - 0.062, 0.222 + dy, RACK_Z + 0.058), af, "Steering"),
        "Steering", S_RACK, f"union nut of the hose on the valve (connection {d * 1000:.0f} mm per the source, "
                          f"spanner {af * 1000:.0f} estimate)",
        "Seeping union nut (copper/O-rings): oil down the pinion. Clean around it before undoing so that dirt "
        "does not get into the valve.", level=2)
for sn, yb in (("L", 0.180), ("R", -0.200)):
    cl = lathe_axis(f"Clip_rack_{sn}", [(0.027, -0.020), (0.032, -0.020), (0.032, 0.020), (0.027, 0.020)],
                    (RACK_X, yb, RACK_Z), (0, 1, 0), "Steering", mats["steel"])
    merge(cl, [obox(f"_clf{sn}{k}", (RACK_X + k * 0.046, yb, RACK_Z - 0.030), (0.030, 0.040, 0.006), "Steering",
                    mats["steel"]) for k in (1, -1)]
          + [rod(f"_cls{sn}", (RACK_X, yb, 0.205), (RACK_X, yb, RACK_Z - 0.030), 0.018, "Steering", mats["rubber"])])
    put(cl, "Steering", S_RACK + "; " + S_RB_SUB, "clamp with rubber sleeve holds the rack on the frame crossmember "
                                                "(2 bolts, holes 12 mm per the source); shape estimate",
        "Loose bolts or worn mounting rubber: the rack moves, knocking, imprecise steering.", level=2)
    for k in (1, -1):
        put(bolt(f"Bolt_clip_rack_{sn}_{1 if k > 0 else 2}", (RACK_X + k * 0.046, yb, RACK_Z - 0.020),
                 (RACK_X + k * 0.046, yb, 0.180), 0.010, 0.016, 0.008, "Steering"),
            "Steering", S_RACK + "; " + S_RB_SUB, "rack clamp bolt into the crossmember (M10 into a 12 hole, "
                                                "estimate)",
            "Loose bolt: the rack shifts, knocking. When lowering the frame these bolts are undone and the rack "
            "is tied to the body.")

# --- tie rods: axial joint 210 (housing 36) + tie-rod end; boots -----------------------------------
for s, sn in SIDES:
    n = "F" + sn
    right = sn == "R"
    a0 = Vector((RACK_X, s * AX_IN, RACK_Z))
    a1 = Vector((RACK_X, s * RACK_HALF, RACK_Z + 0.015))
    ax = (a1 - a0).normalized()
    axj = rod(f"Tie_rod_{n}", tuple(a0), tuple(a0 + ax * 0.040), 0.018, "Steering", seg=24)
    merge(axj, [rod(f"_axn{n}", tuple(a0 + ax * 0.040), tuple(a0 + ax * 0.055), 0.011, "Steering", r2=0.0085),
                rod(f"_axr{n}", tuple(a0 + ax * 0.055), tuple(a1), 0.0075, "Steering")])
    put(axj, "Steering", S_AXIAL,
        "inner tie rod joint (inner rod): ball joint housing diameter 36 with internal thread M14x1.5 on the end "
        "of the rack, rod with M14x1.5 thread for the track rod end; overall length 210 (Delphi outline 210 x 36 "
        "x 36, MOOG 211). Different catalogues state 185/193/211 - see the status.",
        (ACC_FR + "bent tie rod (a right wheel hitting an obstacle easily bends the rod; the steering wheel then "
                  "sits crooked and toe cannot be set symmetrically – do not straighten a bent rod, replace it). "
         if right else "") + "Play in the inner joint: knocking in the steering wheel, the car wanders. "
                             "Replacement: remove the track rod end (count the turns/measure the length), remove "
                             "the bellows, unscrew the joint from the rack with a special or large spanner on the "
                             "housing; then set the toe.", level=3)
    kn0 = a1 - ax * 0.032
    put(hexnut(f"Lock_nut_rod_{n}", tuple(kn0 - ax * 0.010), tuple(kn0), 0.022, "Steering"),
        "Steering", S_AXIAL + "; " + S_TRE, "M14x1.5 locknut of the track rod end on the inner tie rod joint (22 mm "
                                          "spanner estimate); the toe is set by loosening it and turning the rod",
        "Rusted locknut = toe cannot be set; soak a day ahead, hold the rod with a spanner on the flat when "
        "loosening so that the bellows does not twist.", level=3)
    tb = Vector(m(TRE_BALL, s))
    te = tube(f"Rod_end_{n}", [tuple(kn0), tuple(kn0 + ax * 0.040), tuple(tb + Vector((0, -s * 0.018, -0.004)))],
              0.011, "Steering", smooth=False)
    put(te, "Steering", S_TRE, "track rod end with internal thread M14x1.5 on the inner joint and a ball pin with a "
                             "12.2 taper (source) from below in the steering arm eye; length and position "
                             "estimate",
        (ACC_FR + "tie rod end and locknut (often twisted after an impact). " if right else "")
        + "Worn-out ball joint: knocking, play in the steering wheel, uneven tyre wear. Replacement: loosen the "
          "locknut and the pin nut, press out the taper with a puller (Tav. 476), screw on the new end by the "
          "same number of turns; then always set the toe.", level=2)
    put(merge(ball(f"Ball_joint_end_{n}", tuple(tb), 0.016, "Steering", mats["steel"]),
              [rod(f"_tes{n}", tuple(tb), tuple(tb + Vector((0, 0, 0.040))), 0.0061, "Steering", mats["steel"], r2=0.005)]),
        "Steering", S_TRE, "ball pin of the track rod end, taper 12.2 into the eye of the knuckle's steering arm",
        "Torn pin boot: rust and play. The taper holds firmly in the eye – free it with a puller, not with a "
        "hammer on the thread.", level=2)
    put(hexnut(f"Nut_pin_end_{n}", tuple(tb + Vector((0, 0, 0.038))), tuple(tb + Vector((0, 0, 0.046))),
               0.016, "Steering"),
        "Steering", S_TRE, "self-locking pin nut M10x1.25 above the arm eye (thread and 16 mm spanner estimate)",
        "Replace the self-locking nut with a new one; if the pin spins, hold it with an Allen/Torx key in the "
        "pin.")
    boot = [(0.009, AX_IN + 0.085)]
    for k in range(6):
        y = AX_IN + 0.075 - k * 0.019
        boot += [(0.024, y), (0.030, y - 0.009)]
    boot += [(0.028, 0.236), (0.024, 0.236)]
    boot += [(r - 0.002, y) for r, y in reversed(boot[1:-1])] + [(0.007, AX_IN + 0.085)]
    put(lathe_axis(f"Boot_seal_rack_{sn}", [(r, s * y) for r, y in boot], (RACK_X, 0, RACK_Z), (0, 1, 0), "Steering",
                   mats["rubber"], seg=24),
        "Steering", S_RB_SUB.split(":")[0] + " (steering: the bellows is removed before replacing the rod)",
        "concertina bellows (boot) over the inner joint, tightened by a clamp on the housing and on the rod",
        "Torn bellows: sand and water into the inner joint and rack – play, rust, oil leak. New clamps (clamp "
        "pliers) and the bellows is replaced with the rod or separately.", level=1)

# --- intermediate shaft from the pinion to the firewall (column joint = INTERFACES) ------------------
sdir = (FW - pin_top).normalized()
uj0 = pin_top + sdir * 0.020
uj = merge(rod("Universal_joint_steering_lower", tuple(pin_top), tuple(pin_top + sdir * 0.030), 0.018, "Steering", mats["steel"]),
           [ball("_ujx", tuple(uj0), 0.014, "Steering", mats["steel"]),
            rod("_ujy", tuple(uj0), tuple(uj0 + sdir * 0.030), 0.016, "Steering", mats["steel"])])
put(uj, "Steering", S_RB_SUB, "lower universal joint of the intermediate shaft slid onto the pinion splines, held "
                            "by a pinch bolt (source: undo before lowering the frame); dimensions estimate",
    "Play in the joint: knocking in the steering wheel, clicking when turning on the spot. Before undoing the "
    "universal joint bolt lock the steering wheel straight – otherwise the airbag clock spring gets out of "
    "position.")
pb = pin_top + sdir * 0.010
side_v = sdir.cross(Vector((0, 0, 1))).normalized()
put(bolt("Bolt_universal_joint_steering", tuple(pb + side_v * 0.030), tuple(pb - side_v * 0.030), 0.008, 0.013, 0.006,
         "Steering", nut_at=0.82),
    "Steering", S_RB_SUB, "pinch bolt of the universal joint on the pinion splines (M8, 13 mm spanner estimate); "
                        "the bolt passes through a notch in the splines",
    "Always use a new bolt, tightened; loose bolt = the universal joint slides off the pinion = loss of steering.")
put(rod("Intermediate_shaft_steering", tuple(uj0 + sdir * 0.030), tuple(FW - sdir * 0.020), 0.010, "Steering", mats["steel"]),
    "Steering", S_IF, "intermediate shaft from the lower universal joint to the bulkhead, sliding (telescopic) for "
                    "safety; upper end = column interface point (Body)",
    "Seized sliding part: rattling, play.")
put(merge(ball("Universal_joint_steering_upper", tuple(FW), 0.018, "Steering", mats["steel"]),
          [rod("_ujh", tuple(FW - sdir * 0.030), tuple(FW), 0.016, "Steering", mats["steel"])]),
    "Steering", S_IF, "upper joint at the bulkhead at the interface point (-0.59; 0.32; 0.53); beyond it the column "
                    "and steering wheel (Body)", "Play in the joint: knocking in the steering wheel.", level=2)
pp = FW - sdir * 0.065
put(lathe_axis("Grommet_intermediate_shaft", [(0.012, -0.015), (0.040, -0.008), (0.040, 0.008), (0.012, 0.015)],
               tuple(pp), tuple(sdir), "Steering", mats["rubber"]),
    "Steering", S_EST, "rubber grommet (gaiter) of the intermediate shaft in the bulkhead; position at the "
                     "interface point, shape estimate",
    "Torn grommet: noise and water get into the cabin (wet carpet by the pedals).")

# --- power steering pump (TRW JPR1039), bracket, pulley, reservoir, hoses -------------------------
px, py, pz = PUMP
pump = c.cylinder("Power_steering_pump", (px, -0.237, pz), 0.045, 0.050, cols["Steering"], mats["Steering"], axis="Y")
merge(pump, [c.cylinder("_pin", (px, -0.237, pz + 0.050), 0.011, 0.020, cols["Steering"], mats["Steering"], axis="Z"),
             c.cylinder("_pout", (px, -0.237, pz - 0.050), 0.009, 0.016, cols["Steering"], mats["Steering"], axis="Z"),
             c.cylinder("_pshaft", (px, -0.266, pz), 0.010, 0.010, cols["Steering"], mats["steel"], axis="Y")])
put(flat_caps(pump), "Steering", S_PUMP + "; " + S_RB_SUB.split(":")[0],
    "ZF 100 bar vane pump with a 16 suction connection on top and pressure connection at the bottom; position on "
    "the front side of the engine above the alternator estimate (moved from the interface point out of the engine "
    "block)",
    "Pump whine/squeal when turning (mainly at full lock or when cold) = low oil, air in the system or a worn "
    "pump. Belt squeal when turning = loose/worn belt (manual: heavy steering = broken belt or low oil). Do not "
    "hold the wheel at full lock longer than a few seconds.",
    level=2)
put(lathe_axis("Pulley_power_steering_pump", [(0.010, -0.011), (0.055, -0.011), (0.058, -0.008), (0.058, 0.008),
                                                (0.055, 0.011), (0.010, 0.011)],
               (px, BELT_Y, pz), (0, 1, 0), "Steering", mats["steel"], seg=48),
    "Steering", S_EST, "grooved pump pulley in the plane of the accessory belt (belt = Powertrain); diameter "
                     "estimate",
    "Belt slipping on the pulley: squeal when turning the steering wheel; check belt tension and cracks.")
brk = obox("Bracket_power_steering_pump", (0.381, -0.209, pz - 0.010), (0.110, 0.006, 0.110), "Steering", mats["steel"])
merge(brk, [bolt(f"_pbb{k}", (px - 0.050, -0.212, pz - 0.050 + k * 0.080), (px - 0.050, -0.245, pz - 0.050 + k * 0.080),
                 0.008, 0.013, 0.006, "Steering") for k in (0, 1)]
      + [bolt(f"_pbp{k}", (px + 0.028 * (1 - 2 * k), -0.212, pz + 0.028 * (2 * k - 1)),
              (px + 0.028 * (1 - 2 * k), -0.245, pz + 0.028 * (2 * k - 1)), 0.008, 0.013, 0.006, "Steering")
         for k in (0, 1)])
put(brk, "Steering", S_PUMP, "pump bracket on the engine block; pump on it with 2 bolts at 80 spacing (source), "
                           "bracket with 2 bolts to the engine; shape and M8 bolt estimate",
    "Loose bracket bolts: the belt runs skewed, squeals, wears quickly.")
put(merge(c.cylinder("Power_steering_reservoir", RES, 0.042, 0.090, cols["Steering"], mats["reservoir"], axis="Z"),
          [c.cylinder("_resc", (RES[0], RES[1], RES[2] + 0.052), 0.030, 0.016, cols["Steering"], mats["rubber"], axis="Z"),
           c.cylinder("_reso", (RES[0], RES[1], RES[2] - 0.050), 0.009, 0.014, cols["Steering"], mats["reservoir"], axis="Z"),
           c.cylinder("_resi", (RES[0], RES[1] + 0.045, RES[2] - 0.010), 0.007, 0.014, cols["Steering"],
                      mats["reservoir"], axis="Y")]),
    "Steering", S_RES, "fluid reservoir with cap (MIN/MAX marks), outlet to the pump suction at the bottom, return "
                     "hose inlet on the side; position estimate (the manual shows 2 designs depending on the "
                     "engine)",
    "Falling level = leak (hoses, rack, pump). Frothy oil = air being drawn in. Check when cold, engine off, "
    "wheels straight.")
# crosses the belt plane above the belt top run (belt z max 0.627 by the pump)
SUCT = [(RES[0], RES[1], RES[2] - 0.057), (0.240, -0.460, 0.615), (0.320, -0.360, 0.665), (0.370, -0.262, 0.672),
        (px, -0.240, 0.665), (px, -0.237, pz + 0.060)]
put(tube("Power_steering_hose_intake", SUCT, 0.010, "Steering", mats["hose_ps"]),
    "Steering", S_PUMP + "; " + S_RB_SUB.split(":")[0], "suction hose reservoir -> pump (connection 16, source); "
                                                      "clamp at both ends; route estimate",
    "Leaking suction hose or clamp: the pump draws in air – froth, whine.")
for k, p in enumerate((SUCT[0], SUCT[-1])):
    d = Vector(SUCT[1]) - Vector(SUCT[0]) if k == 0 else Vector(SUCT[-1]) - Vector(SUCT[-2])
    put(lathe_axis(f"Clamp_hose_intake_{k + 1}", [(0.010, -0.005), (0.013, -0.005), (0.013, 0.005), (0.010, 0.005)],
                   tuple(Vector(p) + d.normalized() * (0.012 if k == 0 else -0.012)), tuple(d), "Steering",
                   mats["bolt"]),
        "Steering", S_RB_SUB.split(":")[0] + " (hose clamps: pliers Ms. 583)", "suction hose clamp",
        "Loose clamp: air in the system. Open spring clamps with pliers.")
PRESS = [(px, -0.237, pz - 0.058), (0.416, -0.276, 0.495), (0.418, -0.325, 0.420), (0.360, -0.328, 0.360),
         (0.150, -0.325, 0.360), (-0.050, -0.300, 0.360), (-0.130, -0.200, 0.400), (-0.200, -0.080, 0.375),
         (-0.245, 0.050, 0.360), (-0.262, 0.170, 0.356), (RACK_X - 0.062, 0.210, RACK_Z + 0.058)]
put(tube("Power_steering_hose_pressure", PRESS, 0.0085, "Steering", mats["hose_ps"]),
    "Steering", S_RB_SUB, "high-pressure hose pump -> valve at the pinion (the source lists it on the subframe as a "
                        "pressure pipe); crimped end fittings, route estimate",
    "Cracked pressure hose or seeping at the crimped joint: oil on the engine and under the car, suddenly heavy "
    "steering. Oil on the hot exhaust is a fire risk.")
RET = [(RACK_X - 0.062, 0.238, RACK_Z + 0.058), (-0.272, 0.190, 0.335), (-0.262, 0.050, 0.335),
       (-0.215, -0.080, 0.345), (-0.150, -0.200, 0.370), (-0.060, -0.330, 0.390), (0.020, -0.420, 0.460),
       (0.100, -0.420, 0.620), (RES[0], RES[1] + 0.052, RES[2] - 0.010)]
put(tube("Power_steering_hose_return", RET, 0.0075, "Steering", mats["hose_ps"]),
    "Steering", S_EST, "return hose valve -> reservoir (a possible cooling loop not verified); route estimate",
    "Weeping return hose clips: slow fluid loss.")
put(lathe_axis("Clamp_hose_return", [(0.0075, -0.005), (0.0105, -0.005), (0.0105, 0.005), (0.0075, 0.005)],
               (RES[0], RES[1] + 0.066, RES[2] - 0.010), (0, 1, 0), "Steering", mats["bolt"]),
    "Steering", S_EST, "return hose clamp on the reservoir", "Loose clamp: dripping oil.")

# =================================================================================================
for o in list(bpy.data.objects):
    if o.name.startswith("_"):
        bpy.data.objects.remove(o)
c.save(os.path.join(ROOT, "parts", "FrontAxle_L3.blend"))
counts = {n: len(cols[n].objects) for n in GROUP}
lv = {}
for o in bpy.data.objects:
    if o.get("system"):
        key = (o["system"], o["level"])
        lv[key] = lv.get(key, 0) + 1
print("FrontAxle L3 OK", counts, "total", sum(counts.values()), "levels", sorted(lv.items()))
print("UNTAGGED", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and "system" not in o])
print("NO FAULTS", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and not o.get("faults")])

if "--no-render" not in sys.argv:
    R_ = os.path.join(ROOT, "renders")
    c.preview(os.path.join(R_, "FrontAxle_L3.png"))
    c.preview(os.path.join(R_, "FrontAxle_L3_underside.png"), view=(0.5, -0.8, -0.7))
    c.preview(os.path.join(R_, "FrontAxle_L3_from_behind.png"), view=(-1.0, -0.35, 0.55))

    def only(pred):
        return [o for o in bpy.data.objects if o.type in {"MESH", "CURVE"} and pred(o)]

    def box_pred(lo, hi):
        def f(o):
            ps = [o.matrix_world @ Vector(b) for b in o.bound_box]
            cc = sum(ps, Vector()) / 8
            return all(lo[i] <= cc[i] <= hi[i] for i in range(3))
        return f

    c.preview(os.path.join(R_, "FrontAxle_L3_right_corner.png"),
              only=only(box_pred((-0.25, -0.80, 0.0), (0.2, -0.40, 0.95))), view=(0.45, -1.0, 0.25), distance=2.4)
    c.preview(os.path.join(R_, "FrontAxle_L3_rack.png"),
              only=only(box_pred((-0.40, -0.65, 0.10), (0.05, 0.65, 0.45))), view=(-0.6, -0.3, 1.0), distance=2.2)
    c.preview(os.path.join(R_, "FrontAxle_L3_pump.png"),
              only=only(lambda o: o.name.startswith(("Power_steering_pump", "Pulley", "Bracket_power", "Power_steering_res",
                                                     "Power_steering_hose_intake", "Clamp"))),
              view=(1.0, -0.8, 0.6), distance=2.6)
