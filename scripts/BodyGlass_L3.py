"""Level 3: body shell (Body) and glass (Glass) of the Dacia Logan MCV II estate (K52, 2013-2016).

Work package BodyGlass (common.PACKAGES): builds only the Body and Glass collections.
Self-contained: what was kept from scripts/Body_L2.py is copied and refined here.
Object names of parts that existed in L2 are unchanged; new parts carry new, unique names.

Run:  blender -b --factory-startup --python scripts/BodyGlass_L3.py [-- --no-render]
Out:  parts/BodyGlass_L3.blend, renders/BodyGlass_L3*.png

Sources (every value with its URL in reference/L3_BodyGlass.csv):
- Dacia handbook NU 993-8 (FR), "Dimensions (3/3)" p. 6.8, Logan MCV: overhangs 0.818 / 1.042,
  wheelbase 2.634, length 4.494, width over mirrors 1.994, height 1.519 / 1.550 with roof bars.
- Side-view blueprint "Dacia Logan MCV 2013" (getoutlines.com 24254, CC BY 4.0; the same drawing
  is the-blueprints.com 58097), captioned "Laenge 4494 mm / Radstand 2634 mm". Read pixel by pixel:
  wheel centres at px 413 / 1466 (1053 px = 2634 mm, 2.501 mm/px), ground line y 621, top of the
  roof bars y 8. Mapping: bp_x() / bp_z() below. The drawing is an illustration: its overhangs come
  out 2 % (front) and 5 % (rear) short and its tyres 4 % large, so the overhangs are stretched to
  the handbook and heights are scaled ground -> roof bars (1.550); expect +-30 mm.
- renaultbook.ru Logan 2 "Adjustment values of body clearances" (L52 + K52): panel gaps.
- renaultbook.ru Logan 2 front wings and bonnet (lock nuts 21 Nm), front doors (hinges, check
  strap bolted to the A-pillar, protective boot of the door harness), MCV tailgate (connectors of
  wiper motor, third brake light, lock, heated glass, plate light; gas struts; hinge nuts under the
  headlining).
- cars-data.com Logan MCV 2013: boot sill height 600 mm, step-in height 560 mm.
- wiperblades.co.uk (560 / 510 mm front blades), halfords.ie Bosch H840 (290 mm rear blade).
Interface points (INTERFACES.md) are kept: firewall front face X -0.58, steering column hole, clutch
cable end, servo, strut tops, spare-wheel well (-3.20, 0), floor heights.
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
HANDBOOK = "https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf"
BP_URL = ("https://getoutlines.com/blueprints/24254/2013-dacia-logan-mcv-tag-blueprints "
          "(same drawing https://the-blueprints.com/blueprints/cars/dacia/58097/view/dacia_logan_mcv_2013)")
GAPS_URL = "https://www.renaultbook.ru/en/Logan/2/body/exterior/regulirovochnye-znacheniya-kuzovnyh-zazorov"
RB_HOOD = "https://www.renaultbook.ru/en/Logan/2/body/exterior/perednie-krylya-i-kapot"
RB_DOOR = "https://www.renaultbook.ru/en/Logan/2/body/exterior/perednie-door"
RB_RDOOR = "https://www.renaultbook.ru/en/Logan/2/body/exterior/zadnie-door"
RB_GATE = "https://www.renaultbook.ru/en/Logan/2/body/exterior/dver-bagazhnika-universal"
CARSDATA = "https://cars-data.com/en/dacia/logan/2013/mcv-dci-90-prestige-75467--75467/specs"

SRC_EST = "L1 estimate (no source); position tied to the INTERFACES.md interfaces and to neighbouring parts"
SRC_BP = (f"L2 side view Logan MCV 2013 ({BP_URL}), scale from the 2634 wheelbase (handbook p. 6.8), drawing "
          "accuracy about +-30 mm; see reference/L3_BodyGlass.csv")
SRC_BP_GAP = SRC_BP + f"; spary renaultbook ({GAPS_URL})"
SRC_HB = f"L2 Dacia handbook NU 993-8, Dimensions (3/3) p. 6.8, Logan MCV ({HANDBOOK})"
SRC_WIPER = "L2 https://www.wiperblades.co.uk/collections/dacia-logan-2012-to-2015-windscreen-wiper-blades (560 / 510 mm)"
SRC_RWIPER = ("L2 https://www.halfords.ie/motoring/wiper-blades/bosch-h840-wiper-blade---single-238183.html "
              "(Bosch H840 290 mm, Logan MCV II [K8] 03.13-02.15 a 03.15->)")
SIDES = ((1, "L"), (-1, "R"))   # L = +Y (driver side, LHD), R = -Y

c.reset_scene()
GROUP = ("Body", "Glass")
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
M_RUBBER = c.material("Body_rubber", (0.05, 0.05, 0.05, 1.0), roughness=0.9)
M_STEEL = c.material("Body_steel", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.4)
M_DRAIN = c.material("Body_drain", (0.10, 0.75, 1.00, 1.0))     # drains and grommets: where water goes
M_BLACK = c.material("Body_plastic", (0.08, 0.08, 0.09, 1.0), roughness=0.7)


# --- Blueprint mapping --------------------------------------------------------------
def bp_x(px):
    """Blueprint pixel column -> model X. Between the wheel centres 2.501 mm/px; the overhangs are
    stretched so the drawing's ends land on the handbook's 0.818 / 1.042."""
    if px >= 1466:
        return (px - 1466) * 0.818 / 321
    if px >= 413:
        return (px - 1466) * 2.634 / 1053
    return -2.634 + (px - 413) * 1.042 / 395


def bp_z(py):
    """Blueprint pixel row -> model Z: ground line y 621 -> 0, top of the roof bars y 8 -> 1.550."""
    return (621 - py) * 1.550 / 613


def bp(pts):
    return [(bp_x(a), bp_z(b)) for a, b in pts]


# --- Main dimensions --------------------------------------------------------------
FX = c.FRONT_OVERHANG                           # 0.818 (handbook)
RX = -(c.WHEELBASE + c.REAR_OVERHANG)           # -3.676 (handbook)
HW = c.WIDTH / 2                                # 0.8665 (auto-data 1733)
MIRROR_HW = 1.994 / 2                           # handbook
ROOF_TOP = c.HEIGHT                             # 1.519
RAIL_TOP = c.HEIGHT_RAILS                       # 1.550
WELL = (-3.20, 0.0)                             # INTERFACES.md
REAR_AXLE = -c.WHEELBASE
ARCH_R = 0.40                   # arch lip radius: blueprint 154 px = 0.385 + lip; tyre 0.311
FIREWALL_X = -0.58              # INTERFACES.md
SHELL = 0.004
FLOOR_BOT = 0.220
GAP = 0.004                     # door/door, wing/door, door/quarter 4 +-1.2 mm (renaultbook)

# Door and pillar lines read from the blueprint (model coordinates)
DOOR_F0 = bp_x(1300)            # -0.415 front door front edge
DOOR_B = -1.459                 # front door rear edge / rear door front edge (px 873..887)
SILL_Z = bp_z(515)              # 0.268 bottom of the side sill
DOOR_BOT_F = bp_z(488)          # 0.336
DOOR_BOT_R = bp_z(482)          # 0.351


def W(x, z):
    """Half-width of the lower body side (shoulder 0.8665 at z 0.75), tucked in to the sill and
    rounded in plan into the nose and tail."""
    w = HW - 0.30 * (z - 0.75) ** 2
    if x > FX - 0.24:
        w = min(w, HW * math.sqrt(max(0.0, (FX - x) / 0.24)))
    if x < RX + 0.22:
        w = min(w, HW * math.sqrt(max(0.0, (x - RX) / 0.22)))
    return w


def xf(y):
    return FX - 0.24 * min(1.0, abs(y) / HW) ** 2


def xr(y):
    return RX + 0.22 * min(1.0, abs(y) / HW) ** 2


def WG(x, z):
    """Half-width of the greenhouse (tumblehome) - narrower at the A-pillar foot and strongly
    drawn in behind the quarter window towards the tailgate (D-pillar wraps round)."""
    w = 0.80 - 0.42 * (z - 0.98)
    if x > -0.45:
        w -= 0.05 * min(1.0, (x + 0.45) / 0.25)
    if x < -3.0:
        w -= 0.17 * min(1.0, (-3.0 - x) / 0.60) ** 1.5
    return w


def interp(pts, x):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if x1 <= x <= x0:
            return z0 + (z1 - z0) * (x0 - x) / (x0 - x1) if x0 != x1 else z0
    return pts[0][1] if x > pts[0][0] else pts[-1][1]


# Beltline (lower, thicker blueprint line under the side glass), from the A-pillar foot to the lamp
BELT = bp([(1280, 231), (1200, 231), (1000, 218), (882, 212), (700, 200), (560, 192), (470, 196),
           (300, 175), (172, 163)])


def belt_z(x):
    return interp(BELT, x)


# Roof bars: top silhouette of the blueprint (y 8 = 1.550 at px 650..800)
RAIL_PROFILE = bp([(1000, 29), (950, 20), (900, 14), (800, 8), (650, 8), (500, 12), (400, 16), (300, 23),
                   (250, 31)])
# Roof centre line: 31 mm under the bars (bar top 1.550 - roof 1.519, handbook), header over the
# windscreen at X -1.00, end at the tailgate hinges
ROOF_END = -3.075
ROOF = [(-1.00, 1.452), (-1.165, 1.466)] + [(x, min(ROOF_TOP, z - 0.031)) for x, z in RAIL_PROFILE[1:]] + [
    (ROOF_END, 1.462)]


def roof_z(x, y=0.0):
    return interp(ROOF, x) - 0.035 * (y / 0.585) ** 2


# --- bmesh building blocks (from L2) ------------------------------------------------------
def add_plate(bm, pts, t, n=None):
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
    add_plate(bm, [(x, y0, z) for x, z in pts_xz], y1 - y0, (0, 1, 0))


def add_box(bm, center, size, tilt_deg=0.0, rot_z=0.0):
    m = (Matrix.Translation(center) @ Matrix.Rotation(math.radians(rot_z), 4, "Z")
         @ Matrix.Rotation(math.radians(tilt_deg), 4, "Y") @ Matrix.Diagonal((*size, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_rod(bm, p0, p1, r, segments=16, r2=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    m = Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r,
                          radius2=r if r2 is None else r2, depth=d.length, matrix=m)


def add_ring(bm, centre, normal, r_out, r_in, depth, seg=24):
    """Grommet / washer: flat ring with a hole, axis along normal."""
    q = Vector(normal).normalized().to_track_quat("Z", "Y")
    rows = []
    for zz in (-depth / 2, depth / 2):
        for r in (r_out, r_in):
            rows.append([bm.verts.new(Vector(centre) + q @ Vector((r * math.cos(2 * math.pi * i / seg),
                                                                     r * math.sin(2 * math.pi * i / seg), zz)))
                         for i in range(seg)])
    oa, ia, ob, ib = rows
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((oa[i], oa[j], ob[j], ob[i]))
        bm.faces.new((ia[j], ia[i], ib[i], ib[j]))
        bm.faces.new((oa[j], oa[i], ia[i], ia[j]))
        bm.faces.new((ob[i], ob[j], ib[j], ib[i]))


def add_grid(bm, outer, inner):
    nu, nv = len(outer) - 1, len(outer[0]) - 1
    o = [[bm.verts.new(p) for p in row] for row in outer]
    n = [[bm.verts.new(p) for p in row] for row in inner]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((o[i][j], o[i + 1][j], o[i + 1][j + 1], o[i][j + 1]))
            bm.faces.new((n[i][j + 1], n[i + 1][j + 1], n[i + 1][j], n[i][j]))
    for i in range(nu):
        for j in (0, nv):
            bm.faces.new((o[i][j], n[i][j], n[i + 1][j], o[i + 1][j]))
    for j in range(nv):
        for i in (0, nu):
            bm.faces.new((o[i][j], o[i][j + 1], n[i][j + 1], n[i][j]))


def sheet(bm, f, nu, nv, off):
    outer = [[f(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
    add_grid(bm, outer, [[p + Vector(off) for p in row] for row in outer])


def side_patch(bm, x0, x1, z0, z1, s, wf, out=0.0, t=SHELL, nu=60, nv=30):
    outer, inner = [], []
    for i in range(nu + 1):
        x = x0 + (x1 - x0) * i / nu
        o_row, i_row = [], []
        for j in range(nv + 1):
            z = z0 + (z1 - z0) * j / nv
            y = s * (wf(x, z) + out)
            o_row.append(Vector((x, y, z)))
            i_row.append(Vector((x, y - s * t, z)))
        outer.append(o_row)
        inner.append(i_row)
    add_grid(bm, outer, inner)


def resample(poly, n):
    pts = [Vector(p) for p in poly]
    seg = [(b - a).length for a, b in zip(pts, pts[1:])]
    total = sum(seg)
    out = []
    for k in range(n):
        d = total * k / (n - 1)
        for a, b, s in zip(pts, pts[1:], seg):
            if d <= s or b is pts[-1]:
                out.append(a.lerp(b, min(1.0, d / s) if s else 0.0))
                break
            d -= s
    return out


BODY_CENTRE = ((FX + RX) / 2, 0.0)


def plan_band(bm, plan, z0, z1, t, bulge=lambda z: 0.0, nu=40, nv=8):
    """Band along a plan polyline spanning z0..z1 (numbers or functions of the plan point)."""
    P = resample(plan, nu + 1)
    z0f = z0 if callable(z0) else (lambda p, v=z0: v)
    z1f = z1 if callable(z1) else (lambda p, v=z1: v)
    normals = []
    for i in range(nu + 1):
        a, b = P[max(0, i - 1)], P[min(nu, i + 1)]
        tng = (b - a).normalized()
        nrm = Vector((tng.y, -tng.x))
        if nrm.dot(P[i] - Vector(BODY_CENTRE)) < 0:
            nrm = -nrm
        normals.append(nrm)
    outer, inner = [], []
    for i in range(nu + 1):
        o_row, i_row = [], []
        za, zb = z0f(P[i]), z1f(P[i])
        for j in range(nv + 1):
            z = za + (zb - za) * j / nv
            q = P[i] + normals[i] * bulge(z)
            o_row.append(Vector((q.x, q.y, z)))
            i_row.append(Vector((q.x - normals[i].x * t, q.y - normals[i].y * t, z)))
        outer.append(o_row)
        inner.append(i_row)
    add_grid(bm, outer, inner)


def make(name, bm, system, note="", faults="", source=SRC_EST, level=1, mat=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])
    c.tag(obj, system, level, source, note, faults)
    return obj


def part(name, system, builder, note="", faults="", source=SRC_EST, level=1, mat=None):
    bm = bmesh.new()
    builder(bm)
    return make(name, bm, system, note, faults, source, level, mat)


def bool_with(obj, builder, op="DIFFERENCE"):
    bm = bmesh.new()
    builder(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("_rust")
    bm.to_mesh(me)
    bm.free()
    tool = bpy.data.objects.new("_rust", me)
    cols["Body"].objects.link(tool)
    backup = obj.data.copy()
    bb0 = [(min(v.co[i] for v in obj.data.vertices), max(v.co[i] for v in obj.data.vertices)) for i in range(3)]
    for solver in ("EXACT", "FLOAT"):
        mod = obj.modifiers.new("Bool", "BOOLEAN")
        mod.object = tool
        mod.operation = op
        try:
            mod.solver = solver
        except TypeError:
            pass
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
        if len(obj.data.vertices):
            break
        # the exact solver gives up on overlapping pieces in one mesh: retry with the float solver
        print("BOOL FALLBACK", obj.name)
        empty = obj.data
        obj.data = backup.copy()
        bpy.data.meshes.remove(empty)
    if not len(obj.data.vertices):
        raise RuntimeError(f"boolean emptied {obj.name}")
    bpy.data.meshes.remove(backup)
    bb1 = [(min(v.co[i] for v in obj.data.vertices), max(v.co[i] for v in obj.data.vertices)) for i in range(3)]
    if op == "DIFFERENCE" and any(abs(a[0] - b[0]) > 0.002 or abs(a[1] - b[1]) > 0.002 for a, b in zip(bb0, bb1)):
        print("BOOL BBOX", obj.name, [tuple(round(x, 3) for x in a) for a in bb0], [tuple(round(x, 3) for x in b) for b in bb1])
    bpy.data.objects.remove(tool)
    bpy.data.meshes.remove(me)


def trim(obj, outline_xz, s):
    bool_with(obj, lambda bm: add_prism(bm, outline_xz, *sorted((s * 0.10, s * 1.20))), "INTERSECT")


def cut_arch(obj, x, r=ARCH_R):
    bool_with(obj, lambda bm: add_rod(bm, (x, -1.3, c.WHEEL_RADIUS), (x, 1.3, c.WHEEL_RADIUS), r, 72))


def skin(name, system, outline, s, wf, out=0.0, t=SHELL, note="", faults="", source=SRC_EST, level=1, mat=None):
    xs, zs = [p[0] for p in outline], [p[1] for p in outline]
    obj = part(name, system, lambda bm: side_patch(bm, min(xs) - 0.01, max(xs) + 0.01, min(zs) - 0.01,
                                                     max(zs) + 0.01, s, wf, out, t),
               note, faults, source, level, mat)
    trim(obj, outline, s)
    return obj


def merge_into(target, obj):
    bm = bmesh.new()
    bm.from_mesh(target.data)
    bm.from_mesh(obj.data)
    bm.to_mesh(target.data)
    bm.free()
    me = obj.data
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(me)


def tube(name, system, pts, r, note, faults="", source=SRC_EST, level=1, mat=None, smooth=True):
    obj = c.tube(name, pts, r, cols[system], mat or mats[system], smooth=smooth)
    c.tag(obj, system, level, source, note, faults)
    return obj


WATER = ("How water gets to the electrics: blocked drains of the scuttle channel under the windscreen (water "
         "overflows into the heater intake and onto the harnesses and connectors at the bulkhead; off the engine "
         "cover it runs onto the coil), leaking windscreen bonding, door seals and torn membrane under the door "
         "trim (water on the carpet, harnesses under it).")

# Headlamp opening: the lamp sits between the grille (Y +-0.37) and the wing, above the bumper top
# (Z 0.68) and under the bonnet edge; side-view outline from the blueprint (px 1605..1750, y 270..350:
# X 0.35..0.72, Z 0.685..0.88). The lamp itself is InteriorLights's (Lighting).
HL_Y0, HL_Y1 = 0.385, 0.855
HL_OUTLINE = bp([(1605, 268), (1610, 292), (1650, 332), (1700, 347), (1760, 352), (1760, 262), (1700, 256)])


def headlamp_openings(bm):
    for s in (1, -1):
        add_prism(bm, HL_OUTLINE, *sorted((s * HL_Y0, s * HL_Y1)))


# =============================================================================
# BODY - skeleton: floor, tunnel, firewall with grommets, plenum, members, towers
# =============================================================================
FLOOR_TOP = FLOOR_BOT + 0.02
STEP_X = -1.80
RAISED = 0.445
TUN_HW, TUN_TOP = 0.15, 0.40

pf = part("Floor_front", "Body",
          lambda bm: [add_box(bm, ((-0.80 + STEP_X) / 2, s * (TUN_HW + 0.80) / 2, FLOOR_BOT + 0.01),
                              (-0.80 - STEP_X, 0.80 - TUN_HW, 0.02)) for s in (1, -1)],
          f"front floor from the foot of the bulkhead (X -0.80) to the step under the rear bench (X {STEP_X}); "
          "underside Z 0.22 (INTERFACES.md); tunnel in the middle; two rubber plugs in each half (Plugs_floor)",
          "Rust under the carpets at the sills and around the rubber plugs; wet carpet = a leak. " + WATER)
bool_with(pf, lambda bm: [add_rod(bm, (x, s * 0.45, FLOOR_BOT - 0.01), (x, s * 0.45, FLOOR_TOP + 0.01), 0.018)
                          for x in (-1.05, -1.55) for s in (1, -1)])
part("Plugs_floor", "Body",
     lambda bm: [add_ring(bm, (x, s * 0.45, FLOOR_BOT - 0.002), (0, 0, 1), 0.024, 0.0, 0.006)
                 for x in (-1.05, -1.55) for s in (1, -1)],
     "rubber plugs of the assembly/drain holes of the front floor (2 per side, under the carpets); number and "
     "position estimated - typical solution for a pressed floor",
     "A fallen-out or hardened plug = water from the wheels onto the carpet and to the harnesses under it. Check "
     "from under the car; replace with a new plug (push in by hand).", mat=M_DRAIN)


def rear_floor(bm):
    add_box(bm, (STEP_X - 0.008, 0, (FLOOR_TOP + RAISED + 0.02) / 2), (0.016, 1.58, RAISED + 0.02 - FLOOR_TOP))
    add_box(bm, ((STEP_X - 2.30) / 2, 0, RAISED + 0.01), (STEP_X + 2.30, 1.58, 0.02))
    add_box(bm, (-2.50, 0, RAISED + 0.01), (0.40, 2 * 0.625, 0.02))


RF = part("Floor_rear", "Body", rear_floor,
          f"step X {STEP_X} and raised floor under the rear bench (underside Z {RAISED}) above the fuel tank "
          "(Powertrain) and above the rear axle, narrowed between the wheels to Y +-0.625, domes above the rear "
          "springs (INTERFACES.md, Chassis_L2)",
          "Rust around the tank mountings and handbrake cable grommets. Opening above the fuel pump under the "
          "rear bench with a cover (Fuel_Intake), in the step the grommets of the handbrake cables (Y +-0.12) and "
          "of the pump harness.")
# rear damper tops (RearBrakesWheels_L3: Nut_damper_upper at X -2.709, Y +-0.60, nut on Z 0.70)
RD_TOP = (-2.709, 0.60, 0.700)
SHOCK_HOLES = lambda bm: [add_rod(bm, (RD_TOP[0], s * RD_TOP[1], 0.40), (RD_TOP[0], s * RD_TOP[1], 0.62), 0.052, 20) for s in (1, -1)]  # noqa: E731
bool_with(RF, lambda bm: [add_rod(bm, (-2.585, s * 0.50, RAISED - 0.02), (-2.585, s * 0.50, 0.585), 0.07, 24)
                          for s in (1, -1)])
bool_with(RF, SHOCK_HOLES)
# fuel-pump access hatch (Fuel_Intake Hatch_pump), hand-brake cables and pump harness through the step
bool_with(RF, lambda bm: (add_box(bm, (-2.05, 0.15, RAISED + 0.01), (0.19, 0.19, 0.06)),
                          [add_rod(bm, (STEP_X + 0.03, s * 0.137, 0.353), (STEP_X - 0.05, s * 0.137, 0.353), 0.020, 12)
                           for s in (1, -1)],
                          add_rod(bm, (STEP_X + 0.03, 0.60, 0.335), (STEP_X - 0.05, 0.60, 0.335), 0.040, 16)))
for s in (1, -1):
    dome = part("_dome", "Body", lambda bm, s=s: add_rod(bm, (-2.585, s * 0.50, RAISED), (-2.585, s * 0.50, 0.60), 0.08, 24))
    bool_with(dome, lambda bm, s=s: add_rod(bm, (-2.585, s * 0.50, RAISED - 0.02), (-2.585, s * 0.50, 0.585), 0.07, 24))
    merge_into(RF, dome)

BOOT_Z = 0.50
SILL_TOP = 0.600                # cars-data: boot sill height 600 mm
GATE_REAR = -3.625              # lower tailgate in the middle (blueprint px 40..47)


def boot_floor(bm):
    plan = [(-2.70, 0.62), (-2.70, -0.62), (-3.04, -0.62), (-3.08, -0.78)] + [
        (min(xr(y) + 0.07, GATE_REAR + 0.03), y) for y in (-0.78, -0.60, -0.40, -0.20, 0.0, 0.20, 0.40, 0.60, 0.78)] + [
        (-3.08, 0.78), (-3.04, 0.62)]
    add_plate(bm, [(x, y, BOOT_Z) for x, y in plan], 0.015, (0, 0, 1))


bf = part("Floor_boot", "Body", boot_floor,
          "luggage compartment floor Z 0.50 from the rear bench (X -2.70) to the rear end panel, between the "
          "wheel arches Y +-0.62; spare-wheel well opening; loading lip 0.10 m above it (lip height 600 mm, "
          "cars-data); boot 573 l",
          "Rust in the corners behind the bumper and under the tailgate seal; wet carpet in the boot = leak "
          "through the tailgate seal or rear lamps.")
bool_with(bf, lambda bm: add_rod(bm, (WELL[0], 0, 0.45), (WELL[0], 0, 0.56), 0.36, 48))
bool_with(bf, SHOCK_HOLES)
for s, sd in ((1, "L"), (-1, "R")):
    c0 = Vector((RD_TOP[0], s * RD_TOP[1], 0.0))
    dome = part(f"Mounting_damper_rear_{sd}", "Body",
                lambda bm, c0=c0: (add_rod(bm, c0 + Vector((0, 0, 0.50)), c0 + Vector((0, 0, RD_TOP[2] - 0.001)), 0.040, 24),),
                "rear damper top mount: sheet-metal turret r 0.04 from the boot floor (Z 0.50) in the corner by "
                "the inner wheel arch, top plate Z 0.687..0.699 with a hole for the piston rod, nut from above "
                "(RearBrakesWheels_L3: X -2.709, Y +-0.60, Z 0.70); verify the height and shape of the cover in "
                "the boot on the car",
                "Rust of the plate and torn-out mounting (knocking at the rear over bumps); the nut is undone "
                "from the boot after removing the side trim.",
                "L2 position from RearBrakesWheels_L3 (damper top nut); shape estimated", 2)
    bool_with(dome, lambda bm, c0=c0: add_rod(bm, c0 + Vector((0, 0, 0.49)), c0 + Vector((0, 0, RD_TOP[2] - 0.013)), 0.034, 24))
    bool_with(dome, lambda bm, c0=c0: add_rod(bm, c0 + Vector((0, 0, RD_TOP[2] - 0.02)), c0 + Vector((0, 0, RD_TOP[2] + 0.01)), 0.008, 12))


def well(bm):
    add_rod(bm, (WELL[0], 0, 0.215), (WELL[0], 0, 0.23), 0.33, 48)
    add_rod(bm, (WELL[0], 0, 0.215), (WELL[0], 0, 0.515), 0.36, 48, 0.36)


wl = part("Well_spare_wheel", "Body", well,
          "spare-wheel well, centre (-3.20, 0) (INTERFACES.md), inner diameter 0.71 m, bottom Z 0.215..0.23; the "
          "toroidal LPG tank lies in it (FuelLPG, Ø 0.60 x 0.21, centre -3.20/0/0.36), 55 mm between tank and "
          "wall; in the bottom a drain plug (Plug_well_spare_wheel), 4 holes for the tank strap bolts and the "
          "hole for the LPG line grommet (FuelLPG). Dimension estimated from the 185/65 R15 tyre.",
          "Water in the well (tailgate seal, rear lamps, side windows, fallen-out plug) – rusting bottom and "
          "corrosion of the multivalve and the level sensor connector on the LPG tank; after rain lift the boot "
          "floor and check that the well is dry.")
bool_with(wl, lambda bm: add_rod(bm, (WELL[0], 0, 0.23), (WELL[0], 0, 0.55), 0.355, 48))
bool_with(wl, lambda bm: add_rod(bm, (WELL[0] - 0.20, 0.0, 0.20), (WELL[0] - 0.20, 0.0, 0.24), 0.015))
# holes for the 4 tank-strap bolts and the floor pass-through of the LPG lines (FuelLPG_L3:
# LPG_tank_bolt_1..4 at X -3.06 / -3.34, Y +-0.14; LPG_grommet_floor at (-3.23, 0))
bool_with(wl, lambda bm: ([add_rod(bm, (x, y, 0.19), (x, y, 0.25), 0.010, 12) for x in (-3.0585, -3.3415)
                           for y in (0.1415, -0.1415)],
                          add_box(bm, (-3.205, 0.0, 0.22), (0.17, 0.22, 0.05))))
part("Plug_well_spare_wheel", "Body",
     lambda bm: add_ring(bm, (WELL[0] - 0.20, 0.0, 0.212), (0, 0, 1), 0.022, 0.0, 0.008),
     "rubber plug at the lowest point of the well bottom (in front of the LPG tank); position estimated",
     "If water stands in the well: pull the plug out from below, drain the water, dry it, find the source "
     "(tailgate seal, lamps, side windows) and refit the plug. A missing plug lets in water from the wheels.", mat=M_DRAIN)


def tunnel(bm):
    for s in (1, -1):
        add_box(bm, ((-0.80 + STEP_X) / 2, s * (TUN_HW + 0.0075), (FLOOR_BOT + TUN_TOP) / 2),
                (-0.80 - STEP_X, 0.015, TUN_TOP - FLOOR_BOT))
    add_box(bm, ((-0.80 + STEP_X) / 2, 0, TUN_TOP + 0.0075), (-0.80 - STEP_X, 2 * TUN_HW + 0.03, 0.015))


tn = part("Tunnel", "Body", tunnel,
     "centre tunnel (inverted U, inside Y +-0.15, roof Z 0.40, INTERFACES.md) for the exhaust and gearchange "
     "cables; in the roof the gear lever opening (X -1.13..-0.93) and the opening for the handbrake lever and "
     "cables (X -1.86..-1.38)",
     "Rust and burn-through above the catalytic converter; a loose heat shield rattles.")
# hand-brake lever base and its two cables (Brakes: Cable_handbrake_L/R leave the lever at X -1.57, Y +-0.03
# and spread to Y +-0.11 inside the tunnel); gear lever opening over the two shift cables (GearboxExhaust:
# Cable_shift_1/2 rise to the lever at X -1.10..-0.95); the exhaust (Middle_pipe, Z <= 0.31) runs
# inside the tunnel under its roof Z 0.40
bool_with(tn, lambda bm: (add_box(bm, (-1.62, 0.0, TUN_TOP + 0.008), (0.48, 0.22, 0.04)),
                          add_box(bm, (-1.03, 0.02, TUN_TOP + 0.008), (0.20, 0.16, 0.04))))

# --- Firewall and its pass-throughs --------------------------------------------------
FW_TOP = 0.85                   # vertical part up to here, then the upper firewall leans forward to the plenum
PLEN_REAR, PLEN_FRONT, PLEN_FLOOR = -0.30, -0.10, 0.875


def firewall(bm):
    add_plate(bm, [(FIREWALL_X, 0.74, 0.52), (FIREWALL_X, -0.74, 0.52), (FIREWALL_X, -0.74, FW_TOP),
                   (FIREWALL_X, 0.74, FW_TOP)], 0.015, (-1, 0, 0))
    add_plate(bm, [(FIREWALL_X - 0.015, 0.74, 0.52), (-0.80, 0.74, FLOOR_TOP), (-0.80, TUN_HW, FLOOR_TOP),
                   (-0.69, TUN_HW, TUN_TOP), (-0.69, -TUN_HW, TUN_TOP), (-0.80, -TUN_HW, FLOOR_TOP),
                   (-0.80, -0.74, FLOOR_TOP), (FIREWALL_X - 0.015, -0.74, 0.52)], 0.015, (-1, 0, -1))
    # upper firewall (scuttle) from the top of the vertical part to the plenum floor
    add_plate(bm, [(FIREWALL_X, 0.74, FW_TOP), (FIREWALL_X, -0.74, FW_TOP), (PLEN_REAR, -0.74, PLEN_FLOOR),
                   (PLEN_REAR, 0.74, PLEN_FLOOR)], 0.012, (-0.1, 0, 1))


# pass-throughs: (name, centre, hole radius, grommet outer radius, what passes, faults)
COL_PASS = Vector((FIREWALL_X - 0.01, 0.32, 0.53))   # Chassis_L2 Universal_joint_steering_upper
PASSES = [
    ("Bulkhead_grommet_pillar", COL_PASS, 0.040, 0.060,
     "boot (rubber) of the steering column opening (-0.59, 0.32, 0.53, INTERFACES.md); intermediate shaft = "
     "Chassis",
     "Torn or slipped boot: noise and water from the engine bay by the pedals."),
    ("Bulkhead_grommet_heater", Vector((FIREWALL_X, -0.075, 0.59)), 0.052, 0.066,
     "grommet for the two heater hoses to the heater matrix behind the dashboard (coolant feed and return) where "
     "EngineCooling_L3 routes them (Hose_heater_*_heater_core, Y -0.08..0.01, Z 0.57..0.63)",
     "Wet carpet on the passenger side with a sweetish smell = leaking heater matrix or pipe joint; coolant loss."),
    ("Bulkhead_grommet_bonnet", Vector((FIREWALL_X, 0.66, 0.62)), 0.006, 0.014,
     "grommet for the bonnet release cable from the lever by the driver's feet to the lock on the front panel; "
     "position estimated",
     "Stretched cable or torn-out grommet: the bonnet will not release, water by the driver's feet."),
]
fw = part("Wall_engine_bay", "Body", firewall,
          "engine/cabin bulkhead: vertical part with front face X -0.58 (INTERFACES.md) Z 0.52..0.85, at the top "
          "a sloping part to the scuttle channel (X -0.30, Z 0.875), at the bottom a sloping floor part to the "
          "floor X -0.80; openings: main harness (grommet Grommet_bulkhead = EngineControl_L3, Y 0.64 Z 0.75), "
          "steering column, clutch cable (grommet Clutch_grommet_cable = GearboxExhaust, Y 0.45 Z 0.62), harness "
          "to the LPG switch (grommet LPG_grommet_bulkhead = FuelLPG, Y -0.27 Z 0.62), heater pipes, bonnet "
          "cable, 4 studs and pushrod of the brake booster (Y 0.36 Z 0.72)",
          "Leaking grommet of the main harness or clutch cable: water and noise in the cabin by the pedals. " + WATER)
SERVO = Vector((FIREWALL_X, 0.36, 0.72))
bool_with(fw, lambda bm: (
    [add_rod(bm, p + Vector((0.05, 0, 0)), p - Vector((0.05, 0, 0)), r, 20) for _, p, r, *_ in PASSES],
    add_rod(bm, (FIREWALL_X + 0.05, 0.64, 0.75), (FIREWALL_X - 0.05, 0.64, 0.75), 0.034, 20),
    add_rod(bm, (FIREWALL_X + 0.05, -0.27, 0.612), (FIREWALL_X - 0.05, -0.27, 0.612), 0.040, 20),
    add_rod(bm, (FIREWALL_X + 0.05, 0.45, 0.62), (FIREWALL_X - 0.05, 0.45, 0.62), 0.014, 16),
    add_rod(bm, SERVO + Vector((0.05, 0, 0)), SERVO - Vector((0.05, 0, 0)), 0.030, 20),
    [add_rod(bm, SERVO + Vector((0.05, dy, dz)), SERVO + Vector((-0.05, dy, dz)), 0.005, 8)
     for dy in (-0.05, 0.05) for dz in (-0.05, 0.05)]))
for nm, p, r, ro, note, fault in PASSES:
    r_in = r * (0.9 if "heater" in nm else 0.6)    # heater pass: plate with two hose holes -> modelled as a rim
    part(nm, "Body", lambda bm, p=p, r_in=r_in, ro=ro: add_ring(bm, p, (1, 0, 0), ro, r_in, 0.02),
         note, fault, SRC_EST if "estimate" in note else "L2 position from INTERFACES.md / from the other group's "
                                                      "part that passes through it (parts/*_L3.blend 2026-12-13)", 1 if "estimate" in note else 2, mat=M_DRAIN)


def plenum(bm):
    y0 = 0.72
    # floor falling 15 mm from the middle to both ends where the drains are
    for s in (1, -1):
        add_plate(bm, [(PLEN_REAR, 0, PLEN_FLOOR), (PLEN_FRONT, 0, PLEN_FLOOR),
                       (PLEN_FRONT, s * y0, PLEN_FLOOR - 0.015), (PLEN_REAR, s * y0, PLEN_FLOOR - 0.015)],
                  0.012, (0, 0, -1))
    # rear wall up to the cowl panel under the windscreen; front wall up to the bonnet seal
    add_plate(bm, [(PLEN_REAR, y0, PLEN_FLOOR - 0.015), (PLEN_REAR, -y0, PLEN_FLOOR - 0.015),
                   (PLEN_REAR, -y0, 1.00), (PLEN_REAR, y0, 1.00)], 0.012, (-1, 0, 0))
    add_plate(bm, [(PLEN_REAR, y0, 1.00), (PLEN_REAR, -y0, 1.00), (-0.215, -y0, 1.035), (-0.215, y0, 1.035)],
              0.010, (0, 0, 1))
    add_plate(bm, [(PLEN_FRONT, y0, PLEN_FLOOR - 0.015), (PLEN_FRONT, -y0, PLEN_FLOOR - 0.015),
                   (PLEN_FRONT, -y0, 0.985), (PLEN_FRONT, y0, 0.985)], 0.012, (1, 0, 0))
    for s in (1, -1):    # end walls
        add_plate(bm, [(PLEN_REAR, s * y0, PLEN_FLOOR - 0.015), (PLEN_FRONT, s * y0, PLEN_FLOOR - 0.015),
                       (PLEN_FRONT, s * y0, 0.985), (PLEN_REAR, s * y0, 1.00)], 0.010, (0, s, 0))


tp = part("Scuttle_water_channel", "Body", plenum,
          "scuttle channel under the grille between the rear edge of the bonnet (X -0.10) and the bottom of the "
          "windscreen (X -0.215), bottom Z 0.86..0.875 falling towards the ends to the drains "
          "(Drain_scuttle_L/R); on the right in the rear wall the heater air intake opening (Air_intake_heater); "
          "inside, the wiper motor and linkage (Glass). Position from the side view (A-pillar foot X -0.19), "
          "shape estimated.",
          "PRIME SUSPECT FOR WATER LEAKS: leaves block the drains, the channel fills and water overflows through "
          "the heater intake into the cabin (wet carpet on the passenger side) or over the front wall onto the "
          "engine - onto the coil block and the connectors under the filter housing. Remove the wiper arms (13 mm "
          "nuts under the cap) and the grille, clean the channel and pierce the drains; check the seal of the "
          "grille to the glass and the bonnet seal.",
          SRC_BP, 2)
bool_with(tp, lambda bm: add_box(bm, (PLEN_REAR, -0.42, 0.945), (0.05, 0.26, 0.07)))
for s, sd in SIDES:
    tube(f"Drain_scuttle_{sd}", "Body",
         [(-0.22, s * 0.70, PLEN_FLOOR - 0.02), (-0.25, s * 0.73, 0.78), (-0.34, s * 0.75, 0.62),
          (-0.36, s * 0.76, 0.55)], 0.012,
         "scuttle channel drain: neck at the end of the channel behind the damper turret, rubber flap opening "
         "into the cavity between the wing and the A-pillar, water flows out behind the front wheel above the "
         "sill; position estimated (typical solution)",
         "Blockage by leaves or a stuck flap: the channel fills and water runs into the heater intake and onto "
         "the engine. Check: with the grille removed pour a glass of water into the channel - it must drain "
         "quickly behind the wheel; squeeze the flap, pierce a blocked neck with wire.", mat=M_DRAIN)
part("Air_intake_heater", "Body",
     lambda bm: add_box(bm, (PLEN_REAR - 0.06, -0.42, 0.945), (0.10, 0.26, 0.07)),
     "fresh air inlet from the scuttle channel into the heater box (passenger side); behind it the blower and, on "
     "versions with air conditioning, the pollen filter; position estimated",
     "Water from a blocked channel overflows here: wet carpet on the passenger side, misted windows, the blower "
     "hums or does not run (water in the blower motor / resistor).", mat=M_DRAIN)
part("Grille_scuttle", "Body",
     lambda bm: add_plate(bm, [(PLEN_FRONT + 0.005, 0.72, 0.995), (PLEN_FRONT + 0.005, -0.72, 0.995),
                               (-0.225, -0.70, 1.045), (-0.225, 0.70, 1.045)], 0.008),
     "plastic scuttle grille between the bonnet and the windscreen, the wiper spindles pass through it; side "
     "covers at the sides (screw 6) and clips 9 (renaultbook: removal of the upper grille); position from the "
     "side view",
     "Cracked grille or unstuck seal to the glass – leaves fall into the channel, water runs past the drains. "
     f"Removal: wiper arms, bonnet seal, washer hoses, side covers, clips ({RB_HOOD}).",
     f"L2 {RB_HOOD} (grille removal procedure); position {SRC_BP}", 2, mat=M_BLACK)
part("Seal_bonnet", "Body",
     lambda bm: add_box(bm, (PLEN_FRONT + 0.01, 0, 0.995), (0.02, 1.40, 0.02)),
     "rubber seal on the front edge of the scuttle channel on which the bonnet rests (renaultbook: Engine "
     "compartment seal 1); separates the channel from the engine bay",
     "Hardened or torn seal: water from the bonnet and channel runs onto the rear of the engine (coil, "
     "connectors).",
     f"L2 {RB_HOOD} (engine compartment seal under the upper grille); position estimated", 2, mat=M_RUBBER)

for s, sd in SIDES:
    part(f"Side_member_front_{sd}", "Body",
         lambda bm, s=s: (add_box(bm, (0.15, s * 0.515, 0.44), (1.00, 0.09, 0.10)),
                          add_prism(bm, [(-0.35, 0.49), (-0.80, FLOOR_BOT), (-1.30, FLOOR_BOT),
                                         (-1.30, FLOOR_BOT - 0.08), (-0.80, FLOOR_BOT - 0.08), (-0.35, 0.39)],
                                    *sorted((s * 0.47, s * 0.56)))),
         "front longitudinal member Y 0.47..0.56, Z 0.39..0.49 from the front panel, behind the wheel drops under "
         "the floor (Z 0.14..0.22, under the floor panel) (carries the subframe, bumper, engine mounting); "
         "cross-section estimated",
         "Rust and deformation after an impact; check at the front crossmember and at the jacking point.")
    # Strut tower: cup round the strut and spring (FrontAxle_L3: top mount Upper_mount centre
    # Y +-0.561, top Z 0.879; spring Y 0.49..0.66 up to Z 0.82), opening down into the wheelhouse.
    TOP_Z = 0.879
    tw = part(f"Tower_damper_front_{sd}", "Body",
              lambda bm, s=s: add_rod(bm, (0.0, s * 0.561, 0.64), (0.0, s * 0.561, TOP_Z + 0.008), 0.115, 40),
              "front damper turret: cup r 0.115 round the spring and damper, open at the bottom into the wheel "
              "arch, top plate Z 0.879..0.887 on the strut top mount (FrontAxle_L3: centre Y +-0.561, "
              "INTERFACES.md), hole for the piston rod and three holes for the mount studs; cup diameter "
              "estimated",
              "Rust around the top mount bolts (water from the scuttle channel and bonnet runs down the turret), "
              "cracks; after loosening the mount nuts the damper is pulled out from below (Front_axle).",
              "L2 position from INTERFACES.md and FrontAxle_L3 (Upper_mount); shape estimated", 2)
    bool_with(tw, lambda bm, s=s: add_rod(bm, (0.0, s * 0.561, 0.63), (0.0, s * 0.561, TOP_Z), 0.107, 40))
    bool_with(tw, lambda bm, s=s: (add_rod(bm, (0.0, s * 0.561, 0.87), (0.0, s * 0.561, 0.90), 0.025, 16),
                                   [add_rod(bm, (0.055 * math.cos(a), s * 0.561 + 0.055 * math.sin(a), 0.87),
                                            (0.055 * math.cos(a), s * 0.561 + 0.055 * math.sin(a), 0.90), 0.005, 8)
                                    for a in (math.radians(90), math.radians(210), math.radians(330))]))
    # Wheelhouse: arch shell over the wheel (radius 0.41 round the wheel centre, Y 0.56..0.80), inner
    # wall at Y 0.56 down to the side member, upper rail (apron) above it; tower hole through all.
    R_WH, Y_IN, Y_OUT = 0.41, 0.585, 0.80
    a0 = math.asin((0.49 - c.WHEEL_RADIUS) / R_WH)

    def arch_shell(bm, s=s):
        nu, nv = 40, 4
        outer, inner = [], []
        for i in range(nu + 1):
            a = a0 + (math.pi - 2 * a0) * i / nu
            o_row, i_row = [], []
            for j in range(nv + 1):
                y = s * (Y_IN + (Y_OUT - Y_IN) * j / nv)
                o_row.append(Vector(((R_WH + 0.006) * math.cos(a), y, c.WHEEL_RADIUS + (R_WH + 0.006) * math.sin(a))))
                i_row.append(Vector((R_WH * math.cos(a), y, c.WHEEL_RADIUS + R_WH * math.sin(a))))
            outer.append(o_row)
            inner.append(i_row)
        add_grid(bm, outer, inner)

    def inner_wall(bm, s=s):
        pts = [(R_WH * math.cos(a0 + (math.pi - 2 * a0) * k / 30), c.WHEEL_RADIUS + R_WH * math.sin(a0 + (math.pi - 2 * a0) * k / 30))
               for k in range(31)]
        add_prism(bm, pts, *sorted((s * Y_IN, s * (Y_IN + 0.012))))

    TOWER_HOLE = lambda bm, s=s: add_rod(bm, (0.0, s * 0.561, 0.37), (0.0, s * 0.561, 0.95), 0.107, 40)  # noqa: E731
    iw = part(f"Inner_wing_{sd}", "Body", arch_shell,
              "inner wing = front wheel arch: arc r 0.41 round the wheel centre (Y 0.585..0.80), inner wall Y "
              "0.585 from the member (Z 0.49) to the arc, at the top the upper wing member (Y 0.68..0.75, Z "
              "0.78..0.84, X 0.34..-0.38); the damper turret passes through the arc; shape estimated around the "
              "strut and tyre from FrontAxle_L3 / RearBrakesWheels_L3",
              "Rust on the upper member and at the turret; the headlamp harnesses run here – corroded connectors; "
              "a holed wheel arch lets water and salt into the engine bay.")
    bool_with(iw, TOWER_HOLE)
    wall = part("_wall_podbehu", "Body", inner_wall)
    bool_with(wall, TOWER_HOLE)
    merge_into(iw, wall)
    merge_into(iw, part("_upper_side_member", "Body",
                        lambda bm, s=s: add_box(bm, (-0.02, s * 0.715, 0.81), (0.72, 0.07, 0.06))))
    part(f"Sill_{sd}", "Body",
         lambda bm, s=s: add_prism(bm, [(-0.40, SILL_Z), (-2.25, SILL_Z), (-2.25, 0.42), (-0.40, 0.42)],
                                   *sorted((s * 0.70, s * (W(-1.3, 0.30) - 0.002)))),
         "sill (closed section) Z 0.268 (bottom of the side in the side view)..0.42 (door sill), 5 mm gap on the "
         "outside under the doors (renaultbook); the doors overlap its top with their lower edge Z 0.336; drain "
         "holes underneath",
         "Sill rust from inside (blocked door and sill drains), holes at the jacking points; check from below.",
         SRC_BP_GAP, 2)
    part(f"Wheel_arch_rear_inner_{sd}", "Body",
         lambda bm, s=s: (add_box(bm, (REAR_AXLE, s * 0.632, 0.58), (0.80, 0.014, 0.27)),
                          add_box(bm, (REAR_AXLE, s * 0.735, 0.715), (0.80, 0.22, 0.02))),
         "inner rear wheel arch (wall Y 0.625..0.64 between tyre and damper, roof Z 0.715 under the arch flange); "
         "estimate",
         "Rust at the joint of the inner and outer wheel arch; water then runs into the boot and the spare-wheel "
         "well.")


def front_panel(bm):
    # frame round the radiator (EngineCooling_L3 Radiator: X 0.664..0.694, Y +-0.29, Z 0.258..0.682)
    add_box(bm, (0.665, 0, 0.80), (0.06, 2 * (HL_Y0 - 0.01), 0.05))     # upper cross member between the lamps
    add_box(bm, (0.665, 0, 0.221), (0.06, 1.00, 0.04))                  # lower cross member, radiator rubbers sit on it
    for s in (1, -1):
        add_box(bm, (0.665, s * 0.33, 0.50), (0.06, 0.05, 0.55))        # side posts beside the radiator tanks
        add_box(bm, (0.60, s * 0.71, 0.625), (0.10, 0.18, 0.02))        # lamp carrier under the headlamp (outboard of the battery)
        add_box(bm, (0.665, s * (HL_Y0 - 0.02), 0.72), (0.04, 0.04, 0.17))   # lamp mounting post (upper screws)


pc = part("Front_panel", "Body", front_panel,
     "front panel (radiator frame) X ~0.665: upper crossmember with the bonnet lock only between the headlamps (Y "
     "+-0.375), lower crossmember, side posts beside the radiator, headlamp carriers under them (Z 0.615..0.635) "
     "and posts with the upper headlamp bolts; the headlamps sit in the opening between grille and wing; estimate",
     "Rust or cracked mountings after an impact; bent front panel = leaking bonnet seal and crooked headlamps.")
bool_with(pc, lambda bm: add_box(bm, (0.665, -0.11, 0.785), (0.10, 0.11, 0.14)))
bool_with(pc, lambda bm: add_box(bm, (0.665, -0.33, 0.72), (0.10, 0.07, 0.07)))    # radiator bleed hose (Cooling)   # air intake snorkel (FuelLPG Intake_snorkel)
part("Lock_bonnet", "Body",
     lambda bm: (add_box(bm, (0.665, 0.0, 0.84), (0.07, 0.10, 0.04)), add_rod(bm, (0.70, 0, 0.845), (0.70, 0, 0.875), 0.008),
                 [add_rod(bm, (0.70, y, 0.84), (0.63, y, 0.84), 0.004, 8) for y in (0.035, -0.035)]),
     "bonnet lock in the middle of the upper front crossmember, 2 nuts (tightening torque 21 Nm, renaultbook), "
     "cable from the lever on the left by the driver's feet",
     "Rusty lock or stretched cable – the bonnet cannot be opened; lubricate the lock and safety catch. After "
     "replacement the lock nuts 21 Nm (10 mm spanner - estimate).", f"L3 {RB_HOOD} (lock nuts 21 Nm, cable); position estimated", 2)

# =============================================================================
# BODY - outer skin
# =============================================================================
# Bonnet: centre line read from the blueprint top silhouette (px 1430..1720)
BON = sorted(bp([(1430, 205), (1500, 210), (1600, 232), (1700, 260), (1722, 274)]), reverse=True)  # front first
BON_HW, BON_REAR = 0.70, PLEN_FRONT


def bonnet_z(x, y=0.0):
    return interp(BON, x) - 0.03 * (y / BON_HW) ** 2


def bonnet_front_x(y):
    return BON[0][0] - 0.10 * (y / BON_HW) ** 2


def bonnet_pt(u, v):
    y = (2 * v - 1) * BON_HW
    x = bonnet_front_x(y) + (BON_REAR - bonnet_front_x(y)) * u
    return Vector((x, y, bonnet_z(x, y)))


part("Bonnet", "Body", lambda bm: sheet(bm, bonnet_pt, 36, 18, (0, 0, -0.012)),
     "bonnet: longitudinal profile following the upper outline of the side view (front edge X 0.70 / Z 0.88, rear "
     "edge at the scuttle channel X -0.10 / Z 1.03), curved across, width 1.40 m; gap to the wing 3.5 mm, to the "
     "grille 19 mm, to the headlamp 5.5 mm (renaultbook); 2 hinges at the rear (Hinge_bonnet_L/R), lock at the "
     "front",
     "Stretched cable or rusty lock (will not open), rust on the front edge from stone chips; leaking bonnet seal "
     "at the channel = water on the turrets and on the coil and connectors at the rear of the engine bay.",
     SRC_BP_GAP, 3)
for s, sd in SIDES:
    part(f"Hinge_bonnet_{sd}", "Body",
         lambda bm, s=s: (add_box(bm, (BON_REAR + 0.06, s * 0.64, bonnet_z(-0.04, 0.64) - 0.04), (0.10, 0.012, 0.05)),
                          [add_rod(bm, (BON_REAR + 0.02 + 0.05 * k, s * 0.60, bonnet_z(-0.04, 0.64) - 0.035),
                                   (BON_REAR + 0.02 + 0.05 * k, s * 0.68, bonnet_z(-0.04, 0.64) - 0.035), 0.004, 8)
                           for k in (0, 1)]),
         "bonnet hinge on the upper wing flange by the scuttle channel: bolts 4 to the bonnet, bolts 5 to the "
         "body (renaultbook); bolt size and position estimated",
         "Rusty hinge - the bonnet moves stiffly; after loosening bolts 4 the bonnet is removed by two people "
         "(renaultbook).",
         f"L2 {RB_HOOD} (hinge-to-bonnet / hinge-to-body bolts); position estimated", 1, mat=M_STEEL)

WING = ([(DOOR_F0 + GAP, 0.40), (DOOR_F0 + GAP, 0.990), (-0.19, bonnet_z(-0.10) - 0.01),
         (-0.10, bonnet_z(-0.10) - 0.03), (0.085, bonnet_z(0.085) - 0.03), (0.34, bonnet_z(0.34) - 0.03)]
        + bp([(1610, 290), (1625, 330)]) + [(0.40, 0.69), (0.40, 0.40)])
DOOR_F = [(DOOR_F0, DOOR_BOT_F), (DOOR_B + GAP / 2, DOOR_BOT_F), (DOOR_B + GAP / 2, belt_z(DOOR_B)),
          (-0.465, belt_z(-0.465)), (DOOR_F0, 0.990)]
RD0 = DOOR_B - GAP / 2
DOOR_R = ([(RD0, DOOR_BOT_R), (-2.20, DOOR_BOT_R)]
          + [(REAR_AXLE + (ARCH_R + GAP) * math.cos(a), c.WHEEL_RADIUS + (ARCH_R + GAP) * math.sin(a))
             for a in [math.radians(d) for d in range(10, 80, 10)]]
          + bp([(507, 340), (502, 300), (472, 197)]) + [(RD0, belt_z(RD0))])
QUARTER = (bp([(468, 197), (300, 175), (172, 163), (165, 200), (152, 250), (148, 300), (50, 300), (45, 352),
               (258, 362)]) + [(-2.90, 0.40), (-2.20, 0.40)]
           + bp([(505, 340), (500, 300)]))
FRAME_F = [(-0.49, 0.995)] + bp([(1180, 160), (1000, 62), (882, 50)]) + [(DOOR_B + GAP / 2, belt_z(DOOR_B))]
FRAME_R = [(RD0, belt_z(RD0))] + bp([(873, 45), (700, 42), (560, 43), (472, 50), (472, 197)])

for s, sd in SIDES:
    w = skin(f"Wing_front_{sd}", "Body", WING, s, W,
             note="front wing (bolted with bolts 1 and nuts 2, renaultbook): from the headlamp and bumper to the "
                  "front door gap X -0.411 (4 mm gap), up to the bonnet edge (3.5 mm gap); wheel arch r 0.40; "
                  "outline from the side view",
             faults="Rust on the wheel arch edge and in the lower corner behind the wheel (mud and salt); behind "
                     "the wing the scuttle channel drain – blocked = water stands at the sill. Removal: wheel "
                     "arch liner, bumper, headlamp, repeater, then bolts 1 and nuts 2.",
             source=SRC_BP_GAP + f"; mounting {RB_HOOD}", level=2)
    cut_arch(w, 0.0)
    part(f"Lip_wing_{sd}", "Body",
         lambda bm, s=s: sheet(bm, lambda u, v: Vector((
             0.34 + (-0.19 - 0.34) * u, s * (W(0.34 + (-0.19 - 0.34) * u, 0.90) * (1 - v) + (BON_HW + 0.0035) * v),
             bonnet_z(0.34 + (-0.19 - 0.34) * u, BON_HW) - 0.004)), 20, 2, (0, 0, -SHELL)),
         "upper wing flange from the side to the bonnet gap (3.5 mm, renaultbook); carries the bonnet hinge",
         source=SRC_BP_GAP, level=2)
    q = skin(f"Side_panel_rear_{sd}", "Body", QUARTER, s, W,
             note="estate rear quarter panel (welded) from the rear door (4 mm gap) under the rear side window to "
                  "the front edge of the rear lamp (X -3.27..-3.33, Z 0.81..1.16), down to the rear bumper (Z "
                  "0.655); wheel arch r 0.40; outline from the side view",
             faults="Rust of the rear wheel arch and at the joint with the sill; water runs through the "
                     "rusted-through seam into the boot and into the LPG tank well.", source=SRC_BP_GAP, level=2)
    cut_arch(q, REAR_AXLE)
    d = skin(f"Door_front_{sd}", "Body", DOOR_F, s, W,
             note="front door: panel from X -0.415 to -1.457 (side view), bottom edge Z 0.336, waistline Z "
                  "0.99..1.03, window frame; gaps 4 mm to wing and door, 17.5 mm to the roof, 5 mm to the sill "
                  "(renaultbook); hinges on the A-pillar, check strap bolted to the A-pillar, lock and handle at "
                  "the rear, drains in the bottom edge, rubber harness boot at the front",
             faults="Door seals and a torn membrane under the trim let water onto the carpet (connectors under "
                     "it); blocked drains in the bottom edge = rust from inside; sticking lock or window winder; "
                     "broken wires in the boot between A-pillar and door (windows, mirrors, lock). Removal: "
                     "harness connector (under the boot), check strap bolt on the A-pillar, then the hinges "
                     "(renaultbook).",
             source=SRC_BP_GAP + f"; door {RB_DOOR}", level=3)
    d2 = skin(f"Door_rear_{sd}", "Body", DOOR_R, s, W,
              note="rear door: panel from X -1.461 to -2.41..-2.49, bottom edge Z 0.351, cut-out at the rear for "
                   "the wheel arch, window frame with a vertical rear edge to the roof; hinges on the B-pillar, "
                   "lock at the rear on the C-pillar; outline from the side view, gaps renaultbook",
              faults="Leaking seal and membrane – water on the rear carpet; rust of the bottom edge; child lock, "
                      "lock.",
              source=SRC_BP_GAP + f"; door {RB_RDOOR}", level=3)
    cut_arch(d2, REAR_AXLE, ARCH_R + GAP)


def window_frame(bm, s, outline, w=0.035):
    for (x0, z0), (x1, z1) in zip(outline, outline[1:]):
        for k in range(4):
            a = Vector((x0, 0, z0)).lerp(Vector((x1, 0, z1)), k / 4)
            b = Vector((x0, 0, z0)).lerp(Vector((x1, 0, z1)), (k + 1) / 4)
            pa = Vector((a.x, s * (WG(a.x, a.z) + 0.006), a.z))
            pb = Vector((b.x, s * (WG(b.x, b.z) + 0.006), b.z))
            n = Vector((0, s, 0))
            sd_ = n.cross(pb - pa).normalized() * (w / 2)
            add_plate(bm, (pa - sd_, pb - sd_, pb + sd_, pa + sd_), 0.012, n)


for s, sd in SIDES:
    for which, outline in (("front", FRAME_F), ("rear", FRAME_R)):
        door = bpy.data.objects[f"Door_{which}_{sd}"]
        bm = bmesh.new()
        bm.from_mesh(door.data)
        window_frame(bm, s, outline)
        x0, x1 = outline[0][0], outline[-1][0]
        sheet(bm, lambda u, v, x0=x0, x1=x1, s=s: Vector((
            x0 + (x1 - x0) * u, s * (W(x0 + (x1 - x0) * u, belt_z(x0 + (x1 - x0) * u)) * (1 - v)
                                     + (WG(x0 + (x1 - x0) * u, 0.98) + 0.004) * v),
            belt_z(x0 + (x1 - x0) * u))), 16, 2, (0, 0, -SHELL))
        bm.to_mesh(door.data)
        bm.free()

# --- Door hardware: handles, hinges, check straps, strikers, drains, seals, harness boots ---------
HANDLES = {"front": bp([(932, 277)])[0], "rear": bp([(562, 262)])[0]}
for s, sd in SIDES:
    for which, (hx, hz) in HANDLES.items():
        part(f"Handle_door_{which}_{sd}", "Body",
             lambda bm, s=s, hx=hx, hz=hz: (
                 add_box(bm, (hx, s * (W(hx, hz) + 0.012), hz), (0.165, 0.022, 0.035)),
                 [add_box(bm, (hx + d, s * (W(hx, hz) + 0.004), hz), (0.02, 0.012, 0.025)) for d in (-0.06, 0.06)]),
             f"outer handle of the {which} door (pull type), position from the side view; rod to the lock inside "
             "the door; on the driver's door the lock cylinder",
             "Broken-off rod or frozen lock - the door cannot be opened from outside; with the trim removed the "
             "rod and handle screw are accessible.", SRC_BP, 2, mat=M_BLACK)
        hinge_x = DOOR_F0 - 0.005 if which == "front" else RD0 - 0.005
        part(f"Hinges_door_{which}_{sd}", "Body",
             lambda bm, s=s, hinge_x=hinge_x: [
                 (add_box(bm, (hinge_x + 0.015, s * (W(hinge_x, z) - 0.035), z), (0.05, 0.05, 0.06)),
                  [add_rod(bm, (hinge_x + 0.03, s * (W(hinge_x, z) - 0.035) + dz, z + dz2),
                           (hinge_x + 0.06, s * (W(hinge_x, z) - 0.035) + dz, z + dz2), 0.005, 8)
                   for dz in (-0.012, 0.012) for dz2 in (-0.015, 0.015)])
                 for z in (0.53, 0.86)],
             f"two hinges of the {which} door on the {'pillar A' if which == 'front' else 'pillar B'}, each 2 "
             "bolts with nuts into the pillar; the hinges are fixed to the door with bonded plates (renaultbook: "
             "for adjustment free them with a wooden block); hinge heights estimated",
             "A sagging door (worn pin) drags on the sill and leaks - water inside; adjust by loosening the hinge "
             "bolts on the pillar, sealant on the hinges when fitting.", f"L2 {RB_DOOR} (hinges, adjustment); heights "
                                                             "estimated", 1,
             mat=M_STEEL)
        part(f"Check_strap_door_{which}_{sd}", "Body",
             lambda bm, s=s, hinge_x=hinge_x: add_box(bm, (hinge_x - 0.08, s * (W(hinge_x, 0.70) - 0.06), 0.70),
                                                      (0.20, 0.012, 0.025)),
             "door check strap between pillar and door, bolt into the pillar (renaultbook: when removing the door "
             "loosen and slide aside); height estimated",
             "Clicking when opening, the door does not hold its position - replace the check strap.", f"L2 {RB_DOOR}; position estimated", 1,
             mat=M_STEEL)
        striker_x = DOOR_B - 0.01 if which == "front" else bp_x(504) - 0.01
        part(f"Lock_door_{which}_{sd}", "Body",
             lambda bm, s=s, striker_x=striker_x: (
                 add_box(bm, (striker_x + 0.03, s * (W(striker_x, 0.80) - 0.03), 0.80), (0.04, 0.04, 0.09)),
                 add_rod(bm, (striker_x - 0.005, s * (W(striker_x, 0.80) - 0.05), 0.80),
                         (striker_x - 0.03, s * (W(striker_x, 0.80) - 0.05), 0.80), 0.006, 8)),
             f"lock of the {which} door in the rear door edge (Torx screws) and the striker - pin on the "
             f"{'pillar B' if which == 'front' else 'pillar C'}; height estimated (same as the handle)",
             "The lock sticks or does not lock by central locking: damp in the lock motor, corroded connector in "
             "the door; the striker pin is adjusted by moving it (Torx).", f"L2 {RB_DOOR} (lock, adjustment); position estimated", 1, mat=M_STEEL)
        x0d, x1d = (DOOR_F0 - 0.06, DOOR_B + 0.06) if which == "front" else (RD0 - 0.06, -2.15)
        zb = DOOR_BOT_F if which == "front" else DOOR_BOT_R
        part(f"Drains_door_{which}_{sd}", "Body",
             lambda bm, s=s, x0d=x0d, x1d=x1d, zb=zb: [
                 add_box(bm, (x, s * (W(x, zb) - 0.03), zb - 0.002), (0.03, 0.008, 0.006))
                 for x in (x0d - 0.05, (x0d + x1d) / 2, x1d + 0.05)],
             f"drain slots in the bottom edge of the {which} door (3 per door, typical solution); position "
             "estimated",
             "Blocked drains: water stays in the door, the bottom edge rusts from inside and drips reach the "
             "window and lock motors. Check: pierce from below with wire or a straw.", mat=M_DRAIN)
    # door harness boots (front: A-pillar, renaultbook "protective boot"; rear: B-pillar)
    for which, xb in (("front", DOOR_F0), ("rear", RD0)):
        tube(f"Boot_seal_harness_door_{which}_{sd}", "Body",
             [(xb + 0.02, s * (W(xb, 0.72) - 0.08), 0.72), (xb - 0.02, s * (W(xb, 0.72) - 0.05), 0.72),
              (xb - 0.07, s * (W(xb, 0.72) - 0.05), 0.72)], 0.014,
             f"rubber harness boot between {'the A-pillar' if which == 'front' else 'the B-pillar'} and the door, "
             "under it the door harness connector (renaultbook: Protective boot / connector); height estimated",
             "Kinked wires in the boot (hundreds of openings): window, mirror, central locking or speaker does "
             "not work; after pulling back the boot look for cracked insulation, clean the connector.",
             f"L2 {RB_DOOR}; position estimated", 1, mat=M_RUBBER)
    for which, outline in (("front", DOOR_F + [DOOR_F[0]]), ("rear", [(RD0, DOOR_BOT_R), (-2.20, DOOR_BOT_R)]
                                                             + DOOR_R[2:] + [DOOR_R[0]])):
        pts = [(x, s * (W(x, z) - 0.02), z) for x, z in resample([(a, b) for a, b in outline], 40)]
        tube(f"Seal_door_{which}_{sd}", "Body", [tuple(p) for p in pts], 0.008,
             f"seal of the {which} door opening (rubber profile on the opening flange round the door); route "
             "following the door outline",
             "Hardened or torn-off seal: water on the carpet, whistling; most often comes unstuck at the sill.",
             SRC_BP, 2, mat=M_RUBBER, smooth=False)

# --- Greenhouse: roof, pillars, roof bars ----------------------------------------------
part("Roof", "Body",
     lambda bm: sheet(bm, lambda u, v: Vector((-1.00 + (ROOF_END + 1.00) * u, (2 * v - 1) * 0.585,
                                               roof_z(-1.00 + (ROOF_END + 1.00) * u, (2 * v - 1) * 0.585))),
                      44, 14, (0, 0, -0.008)),
     "estate roof: front edge X -1.00 above the windscreen, highest point Z 1.519 (handbook: height without roof "
     "bars) at X -1.7..-2.0, to the tailgate hinges X -3.075 / Z 1.46; profile = upper side-view outline minus 31 "
     "mm (roof bars 1550 - roof 1519); gap to the tailgate spoiler 5 mm (renaultbook)",
     "Leaking aerial, gutter trim or roof bar bolts – water on the headlining, down the pillars to the fuses and "
     "connectors and into the boot.", SRC_HB + "; profil " + SRC_BP_GAP, 2)

A_PIL = [(-0.19, bonnet_z(-0.10) + 0.02)] + bp([(1220, 120), (1050, 41)]) + [(-1.165, 1.45)] + bp(
    [(1000, 62), (1180, 160)]) + [(-0.49, 0.995), (-0.30, 1.02)]
B_PIL = [(DOOR_B + 0.003, belt_z(DOOR_B)), (DOOR_B + 0.003, 1.46), (DOOR_B - 0.024, 1.46), (DOOR_B - 0.024, belt_z(DOOR_B))]
C_PIL = bp([(472, 197), (472, 50), (450, 55), (448, 185)])
QWIN = bp([(445, 186), (447, 64), (300, 62), (217, 150), (227, 178)])
D_PIL = bp([(250, 35), (300, 58), (215, 150), (225, 180), (172, 163), (60, 200), (170, 58)])
RAIL_SIDE = ([(x, roof_z(x, 0.585) + 0.002) for x in [-1.05 - 0.2 * k for k in range(11)]] + [(ROOF_END, 1.43)]
             + bp([(300, 58), (472, 48), (560, 41), (700, 40), (873, 43), (1000, 58)]))
for s, sd in SIDES:
    skin(f"Pillar_A_{sd}", "Body", A_PIL, s, WG, t=0.02,
         note="A-pillar along the side edge of the windscreen from the foot X -0.19 / Z 1.06 (above the rear part "
              "of the front wheel) to the roof X -1.04 / Z 1.47 (side view)",
         faults="Rust at the pillar foot under the windscreen seal; the door harness passes through the boot "
                 "between pillar and door – kinked wires.", source=SRC_BP, level=2)
    skin(f"Pillar_B_{sd}", "Body", B_PIL, s, WG, t=0.03,
         note="B-pillar between the doors X -1.46 (side view: front door ends at px 882, rear begins at px 873)",
         faults="Rust around the rear door hinges.", source=SRC_BP, level=2)
    skin(f"Pillar_C_{sd}", "Body", C_PIL, s, WG, t=0.02,
         note="estate C-pillar: narrow pillar behind the rear door (X -2.49..-2.54) in front of the rear side "
              "window (side view)",
         faults="Rust under the door and side window seals.", source=SRC_BP, level=2)
    skin(f"Pillar_D_{sd}", "Body", D_PIL, s, WG, t=0.02,
         note="estate D-pillar between the rear side window and the tailgate, slanted (tailgate rake), rear lamp "
              "below it; gas strut on it inside (side view)",
         faults="Rust under the side window and tailgate seals; water runs down the pillar cavity to the rear "
                 "lamp sockets and into the boot.", source=SRC_BP, level=2)
    skin(f"Frame_roof_{sd}", "Body", RAIL_SIDE, s, WG, t=0.03,
         note="side roof rail (gutter frame) from the A-pillar to the tailgate hinges above the door frames "
              "(door/roof gap 17.5 mm, renaultbook)",
         faults="Leaking weld under the trim or at the roof bar mountings – water on the headlining and into the "
                 "pillars.",
         source=SRC_BP_GAP, level=2)

RAIL_Y, RAIL_R = 0.52, 0.016
for s, sd in SIDES:
    y = s * RAIL_Y
    pts = ([(-1.10, y, roof_z(-1.10, y) + 0.004)]
           + [(x, y, z - RAIL_R) for x, z in RAIL_PROFILE if -3.02 < x < -1.25]
           + [(-3.05, y, roof_z(-3.05, y) + 0.004)])
    rr = tube(f"Roof_carrier_{sd}", "Body", pts, RAIL_R,
              "longitudinal roof bar (rail) from the A-pillar to the spoiler, top edge Z 1.550 (handbook: height "
              "with roof bars); route = upper side-view outline; Y +-0.52 and feet estimated", "Loose foot bolts or cracked seal under the foot – water on the headlining (wet "
                               "roof lining at the rear pillars); whistling in the wind. Max. roof bar load 80 kg "
                               "(handbook).",
              SRC_HB + "; route " + SRC_BP, 2, mat=M_BLACK)
    part(f"Feet_carrier_{sd}", "Body",
         lambda bm, y=y: [add_box(bm, (x, y, roof_z(x, y) + 0.012), (0.09, 0.035, 0.024)) for x in (-1.16, -2.15, -3.00)],
         "roof bar feet (front, middle, rear) with bolts into the roof under a rubber seal; number and position "
         "estimated", "Cracked seal under the foot = wet headlining.", mat=M_BLACK)

# --- Tailgate (fifth door), spoiler, rear panel, bumpers, grille, mirrors, fuel flap ----------
HINGE_X, HINGE_Z = ROOF_END - 0.015, 1.468
GLASS_TOP_Z, GLASS_BOT_Z = bp_z(58), bp_z(202)       # 1.423 / 1.059
PLATE = (0.28, 0.705, 0.865)


def gate_xc(z):
    """Centre line of the tailgate skin from the blueprint silhouette: lower panel upright at X -3.625,
    glass leaning 41 deg forward from Z 1.06 to the spoiler at Z 1.42."""
    if z <= 0.98:
        return GATE_REAR
    if z <= GLASS_BOT_Z:
        return GATE_REAR + (bp_x(50) - GATE_REAR) * (z - 0.98) / (GLASS_BOT_Z - 0.98)
    return bp_x(50) + (bp_x(170) - bp_x(50)) * (z - GLASS_BOT_Z) / (GLASS_TOP_Z - GLASS_BOT_Z)


def gate_x(y, z):
    t = min(1.0, max(0.0, (z - 1.0) / 0.45))
    return gate_xc(z) + (0.16 - 0.06 * t) * min(1.0, abs(y) / HW) ** 2


def gate_hw(z):
    """Half-width: 0.62 between the lamps, 0.56 at the top."""
    return 0.62 - 0.06 * min(1.0, max(0.0, (z - 1.06) / 0.40))


def gate_patch(bm, z0, z1, y0f, y1f, nu=8, nv=16):
    def f(u, v):
        z = z0 + (z1 - z0) * u
        y = y0f(z) + (y1f(z) - y0f(z)) * v
        return Vector((gate_x(y, z), y, z))
    sheet(bm, f, nu, nv, (SHELL, 0, 0))


GLASS_HW = 0.53
GATE_BOT = SILL_TOP + 0.006      # tailgate / bumper gap 6 mm (renaultbook)


SPOILER = [(HINGE_X - 0.005, 1.475), (bp_x(250), bp_z(31)), (bp_x(175), bp_z(35)), (bp_x(172), GLASS_TOP_Z),
           (HINGE_X - 0.02, 1.455)]   # spoiler from the roof end (5 mm gap) back over the glass, blueprint


def tailgate(bm):
    gate_patch(bm, GATE_BOT, GLASS_BOT_Z, lambda z: -gate_hw(z), gate_hw, 12, 24)
    gate_patch(bm, GLASS_TOP_Z, GLASS_TOP_Z + 0.015, lambda z: -gate_hw(z), gate_hw, 1, 24)
    for s in (1, -1):
        gate_patch(bm, GLASS_BOT_Z, GLASS_TOP_Z, lambda z, s=s: s * GLASS_HW, lambda z, s=s: s * gate_hw(z), 10, 2)
    # spoiler from the roof end (5 mm gap) back over the glass (blueprint px 250..175, top Z 1.49)


def plate_recess(bm, depth=0.03):
    hw, zb, zt = PLATE
    sheet(bm, lambda u, v: Vector((gate_x((2 * v - 1) * hw, zb + (zt - zb) * u) + depth, (2 * v - 1) * hw,
                                   zb + (zt - zb) * u)), 2, 12, (SHELL, 0, 0))
    for z in (zb, zt):
        sheet(bm, lambda u, v, z=z: Vector((gate_x((2 * u - 1) * hw, z) + depth * v, (2 * u - 1) * hw, z)),
              12, 1, (0, 0, SHELL))
    for y in (hw, -hw):
        sheet(bm, lambda u, v, y=y: Vector((gate_x(y, zb + (zt - zb) * u) + depth * v, y, zb + (zt - zb) * u)),
              2, 1, (0, SHELL, 0))


tg = part("Tailgate", "Body", tailgate,
          "tailgate (lifting): two hinges on the rear roof edge (X -3.09, Z 1.47), spoiler at the top (gap to "
          "roof 5 mm), glass Z 1.06..1.42 raked about 41 deg, lower part vertical X -3.625 down to the loading "
          "edge (Z 0.606, gap to bumper 6 mm), between the lamps (4 mm gap); profile from the side view, gaps "
          "renaultbook. In the door: rear wiper motor, lock with rod, number plate lighting, third brake light, "
          "heated glass - their connectors are disconnected when the door is removed (renaultbook). Openings: 2 "
          "number plate lamps in the upper wall of the plate recess (Y +-0.14), third brake light in the spoiler "
          "trailing edge (centre X -3.24, Z 1.445); the lamps belong to InteriorLights",
          "Leaking tailgate seal or blocked drains – water in the boot and in the spare-wheel well, where the LPG "
          "tank multivalve is. The harness in the grommet at the hinge (wiper, heated glass, third brake light, "
          "plate lamps, lock) breaks with opening: rear wiper or heating not working, plate lamps out – bend the "
          "grommet and look for broken wires. Weak gas struts: the door falls by itself. Lock: the door cannot be "
          "opened.",
          SRC_BP_GAP + f"; tailgate contents {RB_GATE}", 3)
bool_with(tg, lambda bm: add_box(bm, (gate_x(0, 0.785), 0, (PLATE[1] + PLATE[2]) / 2),
                                 (0.10, 2 * PLATE[0], PLATE[2] - PLATE[1])))
# openings for the two plate lamps in the top wall of the plate recess and for the third brake light in
# the trailing edge of the spoiler (lamps = InteriorLights, Lighting); cut on the separate pieces before
# merging, because the exact boolean on the whole open-sheet tailgate drops its lower panel
rec = part("_prohlubne_licence_plate", "Body", plate_recess)
bool_with(rec, lambda bm: [add_box(bm, (gate_x(y, PLATE[2]) + 0.012, y, PLATE[2]), (0.04, 0.05, 0.03))
                           for y in (0.14, -0.14)])
merge_into(tg, rec)
STOP3 = Vector((bp_x(175) + 0.025, 0.0, GLASS_TOP_Z + 0.022))
spl = part("_spojler", "Body", lambda bm: add_prism(bm, SPOILER, -0.56, 0.56))
bool_with(spl, lambda bm: add_box(bm, STOP3, (0.05, 0.31, 0.03)))
merge_into(tg, spl)
part("Grab_handle_tailgate", "Body",
     lambda bm: add_box(bm, (gate_x(0, 0.89) - 0.008, 0, 0.892), (0.02, 0.36, 0.035)),
     "tailgate handle above the plate recess with switch/lock; method of unlocking NOT VERIFIED; estimate",
     "Faulty microswitch or lock in the handle, corroded connector – the tailgate cannot be opened; emergency "
     "release from inside the boot.", mat=M_BLACK)
part("Lock_tailgate", "Body",
     lambda bm: (add_box(bm, (GATE_REAR + 0.04, 0, GATE_BOT + 0.04), (0.05, 0.10, 0.06)),
                 add_rod(bm, (GATE_REAR + 0.04, 0, GATE_BOT + 0.04), (GATE_REAR + 0.04, 0, 0.88), 0.003, 6),
                 add_box(bm, (GATE_REAR + 0.03, 0, SILL_TOP - 0.01), (0.03, 0.04, 0.02))),
     "tailgate lock at the bottom centre (lock bolt), rod to the handle (renaultbook: Tailgate release rod), "
     "striker on the rear end panel; adjust by moving the striker (bolts 3, after removing the loading edge trim)",
     "The door cannot be opened: broken-off rod, faulty central locking motor or corroded lock connector.",
     f"L2 {RB_GATE} (lock, rod, adjustment); position estimated", 2, mat=M_STEEL)
for s, sd in SIDES:
    part(f"Gas_strut_{sd}", "Body",
         lambda bm, s=s: (add_rod(bm, (-3.42, s * 0.61, 1.10), (-3.335, s * 0.575, 1.25), 0.011, 12),
                          add_rod(bm, (-3.335, s * 0.575, 1.25), (-3.25, s * 0.54, 1.38), 0.007, 12)),
         "tailgate gas strut (in closed position) between the D-pillar above the boot blind (bottom) and the side "
         "of the door (top); ball joints, removed by releasing the locking clip; position estimated",
         "Loss of pressure (age, frost): the tailgate does not stay up and falls – replace both struts at once.",
         f"L2 {RB_GATE} (gas struts); position estimated", 1, mat=M_STEEL)
part("Hinges_tailgate", "Body",
     lambda bm: [(add_box(bm, (HINGE_X, y, HINGE_Z), (0.06, 0.05, 0.015)),
                  [add_rod(bm, (HINGE_X + dx, y, HINGE_Z - 0.03), (HINGE_X + dx, y, HINGE_Z + 0.01), 0.004, 8)
                   for dx in (-0.015, 0.015)]) for y in (0.42, -0.42)],
     "two tailgate hinges on the rear roof edge; to the roof nuts 2 (access after partly pulling down the "
     "headlining), to the door bolts 1 (renaultbook); Y +-0.42 estimated",
     "Rust and leak under the hinge (water on the headlining at the rear); the harness in the grommet at the "
     "hinge breaks.",
     f"L2 {RB_GATE} (bolts 1, nuts 2); position estimated", 2, mat=M_STEEL)
tube("Grommet_harness_tailgate", "Body",
     [(HINGE_X + 0.05, 0.30, HINGE_Z - 0.03), (HINGE_X - 0.02, 0.30, HINGE_Z + 0.01), (HINGE_X - 0.10, 0.30, 1.43)],
     0.012,
     "rubber grommet of the harness and washer hose from the roof into the tailgate next to the left hinge; "
     "position estimated",
     "The harness breaks with opening: rear wiper, heated glass, plate lamps, third brake light or lock not "
     "working. Pull back the grommet and look for cracked wires.", f"L2 {RB_GATE} (door harness); position estimated", 1,
     mat=M_RUBBER)
tube("Seal_tailgate", "Body",
     [(gate_x(y, z) + 0.03, y, z) for y, z in
      [(-0.50, SILL_TOP + 0.01), (0.0, SILL_TOP + 0.01), (0.50, SILL_TOP + 0.01), (0.60, 0.70), (0.61, 1.0),
       (0.56, 1.40), (0.30, 1.43), (-0.30, 1.43), (-0.56, 1.40), (-0.61, 1.0), (-0.60, 0.70),
       (-0.50, SILL_TOP + 0.01)]], 0.009,
     "seal of the tailgate opening around the perimeter (loading edge, D-pillars, roof); route estimated from the "
     "door",
     "Hardened or torn-off seal: water in the boot and in the LPG tank well (multivalve). Check: paper shut in "
     "the door must be stiff to pull out round the whole perimeter.", SRC_EST, 1, mat=M_RUBBER, smooth=False)
part("Drains_tailgate", "Body",
     lambda bm: [add_box(bm, (GATE_REAR + 0.02, y, GATE_BOT + 0.002), (0.012, 0.03, 0.006)) for y in (0.45, -0.45)],
     "drain slots in the bottom edge of the tailgate; position estimated",
     "Blocked: water stays in the door, rust of the bottom edge, water to the wiper motor and lock.", mat=M_DRAIN)
part("Rear_panel", "Body",
     lambda bm: plan_band(bm, [(max(xr(y) + 0.07, GATE_REAR + 0.02), y) for y in [0.80 - 1.60 * k / 20 for k in range(21)]],
                          0.42, SILL_TOP - 0.005, 0.012, nu=20, nv=4),
     "rear end panel (panel behind the bumper below the loading edge) with the tailgate lock striker; height "
     "estimated",
     "Rust behind the bumper (mud), leaking tailgate seal at the loading edge.")
part("Load_sill", "Body",
     lambda bm: add_plate(bm, [(GATE_REAR - 0.005, 0.60, SILL_TOP - 0.004), (GATE_REAR - 0.005, -0.60, SILL_TOP - 0.004),
                               (GATE_REAR + 0.10, -0.60, BOOT_Z + 0.06), (GATE_REAR + 0.10, 0.60, BOOT_Z + 0.06)],
                          0.004, (0, 0, 1)),
     "plastic trim of the boot loading edge, top edge Z 0.600 (loading edge height 600 mm, cars-data); under it "
     "the tailgate lock striker bolts",
     "Broken-off clips; water from the tailgate seal collects under the trim.", f"L2 {CARSDATA} (Boot sill height 600)",
     2, mat=M_BLACK)

FB_PLAN = ([(0.38, HW - 0.01)] + [(xf(y) - 0.002, y) for y in
           [HW - 0.02 - (2 * HW - 0.04) * k / 24 for k in range(25)]] + [(0.38, -HW + 0.01)])
FB_BOT, FB_TOP = bp_z(537), bp_z(352)     # 0.212 / 0.680
fb = part("Bumper_front", "Body",
          lambda bm: plan_band(bm, FB_PLAN, FB_BOT, FB_TOP, 0.006,
                               bulge=lambda z: -0.05 * ((z - 0.45) / 0.26) ** 2, nu=48, nv=12),
          "plastic front bumper wrapped round to the wheel arches (X 0.38); foremost point X 0.818 (handbook), "
          "bottom Z 0.21, upper edge under the headlamps Z 0.68 (side view); round fog lamp openings (centre Y "
          "+-0.66, Z 0.31, r 50 mm - fog lamps InteriorLights, Laureate trim only) and lower air intake",
          "Cracked mountings and torn-off lower spoiler (kerbs); behind the bumper the fog lamps with connectors "
          "exposed to water and salt.", SRC_HB + "; height " + SRC_BP, 2)
cut_arch(fb, 0.0)
bool_with(fb, lambda bm: (add_box(bm, (FX, 0, 0.40), (0.20, 0.80, 0.16)),
                          [add_rod(bm, (xf(s * 0.66) + 0.06, s * 0.66, 0.31), (xf(s * 0.66) - 0.16, s * 0.66, 0.31), 0.05, 24)
                           for s in (1, -1)]))
RB_PLAN = ([(-3.02, HW - 0.01)] + [(xr(y) + 0.002, y) for y in
           [HW - 0.02 - (2 * HW - 0.04) * k / 24 for k in range(25)]] + [(-3.02, -HW + 0.01)])
rb = part("Bumper_rear", "Body",
          lambda bm: plan_band(bm, RB_PLAN, lambda p: bp_z(484) if p.x < -3.30 else bp_z(484) - 0.03,
                               lambda p: SILL_TOP + 0.055 * min(1.0, abs(p.y) / HW) ** 2,
                               0.006, bulge=lambda z: -0.04 * ((z - 0.47) / 0.20) ** 2, nu=48, nv=12),
          "plastic rear bumper wrapped round to the wheel arches; rearmost point X -3.676 (handbook 2634 + 1042); "
          "upper edge = loading edge Z 0.600 in the middle (cars-data), 0.655 at the corners, bottom Z 0.35 (side "
          "view); gap to the tailgate 6 mm (renaultbook)",
          "Cracked mountings; mud collects behind the bumper and the rear end panel and boot floor rust.",
          SRC_HB + f"; heights {SRC_BP_GAP}; {CARSDATA}", 2)
cut_arch(rb, REAR_AXLE)
part("Grille_radiator", "Body",
     lambda bm: plan_band(bm, [(xf(y) - 0.04, y) for y in [0.37 - 0.74 * k / 10 for k in range(11)]],
                          FB_TOP + 0.005, bonnet_z(xf(0.0) - 0.04) - 0.02, 0.02, nu=10, nv=3),
     "radiator grille between the headlamps above the bumper Z 0.685..0.86, gap 19 mm to the bonnet, 2.5 mm to "
     "the headlamps (renaultbook)", source=SRC_BP_GAP, level=2, mat=M_BLACK)

MIRROR = bp([(1215, 192)])[0]
for s, sd in SIDES:
    def mirror(bm, s=s):
        add_box(bm, (MIRROR[0] - 0.02, s * (MIRROR_HW - 0.07), MIRROR[1]), (0.11, 0.14, 0.13), rot_z=s * 8)
        add_box(bm, (MIRROR[0] + 0.03, s * (HW - 0.03), MIRROR[1] - 0.04), (0.08, 0.10, 0.05))
    part(f"Mirror_{sd}", "Body", mirror,
         "door mirror on the front corner of the door (side view px 1180..1250, X -0.72..-0.54, Z 1.0..1.17); "
         "outer edge Y +-0.997 (handbook: width with mirrors 1994); 3 screws from inside under the door corner "
         "cover",
         "Faulty electric adjustment motor or connector (damp), cracked mirror glass, heating not working.",
         SRC_HB + "; position " + SRC_BP, 2, mat=M_BLACK)
FLAP = (-3.015, -2.885, 0.72, 0.84)
for nm in ("Side_panel_rear_R",):
    bool_with(bpy.data.objects[nm], lambda bm: add_box(bm, ((FLAP[0] + FLAP[1]) / 2, -0.84, (FLAP[2] + FLAP[3]) / 2),
                                                       (FLAP[1] - FLAP[0] - 0.01, 0.10, FLAP[3] - FLAP[2] - 0.01)))
bool_with(bpy.data.objects["Wheel_arch_rear_inner_R"], lambda bm: add_box(bm, (-2.99, -0.73, 0.62), (0.17, 0.26, 0.30)))
bowl = part("Cup_filler_neck", "Body",
     lambda bm: (add_box(bm, ((FLAP[0] + FLAP[1]) / 2, -0.802, (FLAP[2] + FLAP[3]) / 2), (0.12, 0.004, 0.11)),
                 *[add_box(bm, (x, -0.834, (FLAP[2] + FLAP[3]) / 2), (0.004, 0.064, 0.11)) for x in (FLAP[0] + 0.005, FLAP[1] - 0.005)],
                 *[add_box(bm, ((FLAP[0] + FLAP[1]) / 2, -0.834, z), (0.12, 0.064, 0.004)) for z in (FLAP[2] + 0.005, FLAP[3] - 0.005)]),
     "filler neck recess behind the fuel flap (right rear) - in it the petrol neck and the LPG filling valve "
     "(FuelLPG); rear wall Y -0.80 with holes for the neck and the LPG filling line, drain from the recess at the "
     "bottom; depth estimated",
     "Rust of the recess and blocked recess drain (water stands by the neck and LPG filling valve); leaking neck "
     "seal.",
     mat=M_DRAIN)
# back-wall holes: petrol filler neck with its vent (Fuel_Intake) and the LPG filler line (FuelLPG)
bool_with(bowl, lambda bm: (add_box(bm, (-3.00, -0.80, 0.775), (0.07, 0.06, 0.07)),
                            add_rod(bm, (-2.925, -0.77, 0.768), (-2.925, -0.83, 0.768), 0.016, 12)))
part("Flap_tank", "Body",
     lambda bm: add_plate(bm, [(-2.885, -W(-2.885, 0.72) - 0.001, 0.72), (-3.015, -W(-3.015, 0.72) - 0.001, 0.72),
                               (-3.015, -W(-3.015, 0.84) - 0.001, 0.84), (-2.885, -W(-2.885, 0.84) - 0.001, 0.84)],
                          0.004, (0, -1, 0)),
     "fuel flap right rear (gap 3.5 mm, renaultbook), release cable (renaultbook); under it the petrol neck and "
     "the LPG filling valve (FuelLPG); position kept according to the filler neck",
     "Stuck flap or release cable; rust in the neck recess; leaking LPG filling valve = smell of gas after "
     "refuelling.", f"L2 gap {GAPS_URL}; position per Filler_pipe_petrol (FuelLPG)", 2)

# =============================================================================
# GLASS
# =============================================================================
GT = 0.005


def glass_sheet(name, f, note, faults="", nu=12, nv=12, source=SRC_EST, level=1):
    return part(name, "Glass", lambda bm: sheet(bm, f, nu, nv, (0, 0, -GT)), note, faults, source, level)


WS_BOT = (-0.215, 1.040)        # centre of the bottom edge (on the cowl, behind the plenum grille)
WS_TOP = (-1.005, 1.450)        # centre of the top edge (roof header)


def windscreen(u, v):
    hw = 0.70 + (0.595 - 0.70) * u
    y = (2 * v - 1) * hw
    x = WS_BOT[0] + (WS_TOP[0] - WS_BOT[0]) * u - 0.04 * (y / 0.70) ** 2
    z = WS_BOT[1] + (WS_TOP[1] - WS_BOT[1]) * u + 0.02 * (y / 0.70) ** 2 * (1 - u) - 0.02 * (y / 0.70) ** 2 * u
    return Vector((x, y, z))


glass_sheet("Glass_windscreen", windscreen,
            "bonded windscreen, curved; bottom edge X -0.215 / Z 1.04 on the scuttle channel, top X -1.005 / Z "
            "1.45; rake about 27 deg from horizontal; sides following the A-pillars from the side view (foot X "
            "-0.19, top X -1.04)",
            "Leaking glass bonding (after replacement or a rusty frame): water runs behind the dashboard onto the "
            "fuses and connectors and onto the carpet; a stone chip crack spreads.", nu=16, nv=16, source=SRC_BP, level=2)


def rear_glass(u, v):
    z = GLASS_BOT_Z + 0.01 + (GLASS_TOP_Z - GLASS_BOT_Z - 0.02) * u
    y = (2 * v - 1) * (GLASS_HW + 0.01)
    return Vector((gate_x(y, z) + 0.003, y, z))


glass_sheet("Glass_rear", rear_glass,
            "heated rear window in the tailgate, Z 1.07..1.41, raked about 41 deg (side view)",
            "Broken heating filament or loose connector at the glass edge (wires go through the grommet at the "
            "tailgate hinge); leaking bonding = water in the boot.", source=SRC_BP, level=2)
WIN_F = [(-0.54, 1.00), (-0.72, 1.15)] + bp([(1000, 74)]) + [(DOOR_B + 0.025, 1.42), (DOOR_B + 0.025, belt_z(DOOR_B))]
WIN_R = [(RD0 - 0.05, belt_z(RD0 - 0.05)), (RD0 - 0.05, 1.432)] + bp([(505, 55), (505, 195)])
for s, sd in SIDES:
    for which, win in (("front", WIN_F), ("rear", WIN_R)):
        skin(f"Glass_door_{which}_{sd}", "Glass", win, s, WG, out=0.002, t=GT,
             note=f"drop glass of the {which} door on the surface with tumblehome; outline from the side view",
             faults="The glass drags, drops or moves slowly: guides, regulator cable, motor and its connector.",
             source=SRC_BP, level=2)
    skin(f"Glass_side_rear_{sd}", "Glass", QWIN, s, WG, out=0.002, t=GT,
         note="fixed estate rear side window behind the C-pillar (bonded), slanted rear edge; outline from the "
              "side view",
         faults="Leaking bonding or seal – water behind the boot trim, runs down to the rear lamp and into the "
                 "spare-wheel well.",
         source=SRC_BP, level=2)

# Wipers: blades parked along the bottom of the windscreen (lengths sourced), pivots in the plenum grille
PIV = {"driver": Vector((-0.175, 0.62, 1.035)), "passenger": Vector((-0.175, 0.02, 1.035))}
BLADES = {"driver": ("Wiper_blade_driver", 0.56), "passenger": ("Wiper_blade_passenger", 0.51)}
for nm, (bname, ln) in BLADES.items():
    p0 = windscreen(0.07, 0.5)
    y_end = PIV[nm].y - 0.06
    part(bname, "Glass", lambda bm, y_end=y_end, ln=ln, p0=p0: add_box(
        bm, (p0.x - 0.004, y_end - ln / 2, p0.z + 0.014), (0.016, ln, 0.012)),
         f"{'driver' if nm == 'driver' else 'passenger'} wiper blade {'560 mm (22 inches)' if nm == 'driver' else '510 mm (20 inches)'} in "
         "parked position at the bottom edge of the glass; parking direction estimated",
         "Worn rubber – streaks; blocked arm or rusty linkage joint under the channel grille.",
         SRC_WIPER, 2, mat=M_BLACK)
    part(f"Wiper_arm_{nm}", "Glass",
         lambda bm, nm=nm, y_end=y_end, ln=ln, p0=p0: (
             add_rod(bm, PIV[nm] - Vector((0, 0, 0.03)), PIV[nm] + Vector((0, 0, 0.015)), 0.015),
             add_rod(bm, PIV[nm] + Vector((-0.005, 0, 0.01)), (p0.x - 0.01, y_end - ln / 2, p0.z + 0.03), 0.006)),
         "wiper arm with spindle in the scuttle channel grille (spindle nut under the cap); position estimated",
         "Leaking wiper spindle grommet in the grille – water into the channel; loose arm nut (arm slips).",
         mat=M_BLACK)
MOTOR = Vector((-0.20, 0.30, PLEN_FLOOR + 0.045))
part("Motor_wipers_front", "Glass",
     lambda bm: (add_rod(bm, MOTOR - Vector((0, 0, 0.03)), MOTOR + Vector((0, 0, 0.03)), 0.04, 20),
                 add_rod(bm, MOTOR + Vector((0, 0.04, 0)), MOTOR + Vector((0, 0.13, 0)), 0.03, 16),
                 add_box(bm, MOTOR + Vector((0.03, 0.14, -0.02)), (0.03, 0.03, 0.025))),
     "front wiper motor with gearbox and connector in the scuttle channel under the grille; side and position "
     "estimated",
     "Wipers do not run or do not stop in the parked position: water in the channel floods the motor and "
     "connector (blocked drains), seized linkage joints overload the motor, wiper fuse.", mat=M_STEEL)
part("Linkage_wipers", "Glass",
     lambda bm: (add_rod(bm, MOTOR + Vector((0.0, 0, 0.035)), PIV["driver"] - Vector((0, 0, 0.04)), 0.006, 8),
                 add_rod(bm, MOTOR + Vector((0.0, 0, 0.035)), PIV["passenger"] - Vector((0, 0, 0.04)), 0.006, 8),
                 add_rod(bm, PIV["driver"] - Vector((0, 0, 0.045)), PIV["passenger"] - Vector((0, 0, 0.045)), 0.010, 8)),
     "wiper linkage from the motor to the spindles and the carrier tube between the spindles (under the channel "
     "grille); estimate",
     "Linkage ball pin popped out: the wipers stop halfway across the glass. Rusty joint = slow, jerky wiping.", mat=M_STEEL)
RW_PIVOT = Vector((gate_x(0, GLASS_BOT_Z - 0.025) - 0.006, 0.0, GLASS_BOT_Z - 0.025))
part("Wiper_blade_rear", "Glass",
     lambda bm: add_box(bm, (gate_x(0.16, GLASS_BOT_Z + 0.03) - 0.012, -0.165, GLASS_BOT_Z + 0.03), (0.012, 0.29, 0.012)),
     "rear wiper blade 290 mm (Bosch H840 for Logan MCV II) in parked position along the bottom edge of the rear "
     "window; position estimated", "Worn rubber – streaks; a frozen blade overloads the motor.", SRC_RWIPER, 2, mat=M_BLACK)
part("Wiper_arm_rear", "Glass",
     lambda bm: (add_rod(bm, RW_PIVOT, RW_PIVOT + Vector((-0.025, 0, 0)), 0.012),
                 add_rod(bm, RW_PIVOT + Vector((-0.02, 0, 0)),
                         Vector((gate_x(0.30, GLASS_BOT_Z + 0.03) - 0.02, -0.31, GLASS_BOT_Z + 0.03)), 0.006)),
     "rear wiper arm with spindle in the tailgate below the glass; position estimated",
     "Leaking spindle grommet – water into the tailgate to the motor; loose arm nut.", mat=M_BLACK)
part("Motor_wiper_rear", "Glass",
     lambda bm: add_box(bm, (RW_PIVOT.x + 0.06, 0.04, RW_PIVOT.z - 0.03), (0.07, 0.14, 0.08)),
     "rear wiper motor inside the tailgate under the trim, connector is disconnected when the door is removed "
     "(renaultbook); position estimated",
     "Does not wipe: broken wire in the harness at the tailgate hinge, corroded connector or seized spindle "
     "(water through the spindle grommet); wiper fuse.", f"L2 {RB_GATE} (motor and its connector in the door); position "
                                           "estimated", 1,
     mat=M_STEEL)


def closeup(path, centre, dist, view, hide=(), hide_objs=(), lens=50):
    scene = bpy.context.scene
    hidden = [o for n in hide for o in bpy.data.collections[n].all_objects if not o.hide_render]
    hidden += [bpy.data.objects[n] for n in hide_objs if not bpy.data.objects[n].hide_render]
    for o in hidden:
        o.hide_render = True
    cam = bpy.data.objects.new("CloseCam", bpy.data.cameras.new("CloseCam"))
    cam.data.lens = lens
    scene.collection.objects.link(cam)
    centre = Vector(centre)
    cam.location = centre + Vector(view).normalized() * dist
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for o in hidden:
        o.hide_render = False


# =============================================================================
c.save(os.path.join(ROOT, "parts", "BodyGlass_L3.blend"))
levels = {}
for o in bpy.data.objects:
    if o.get("system"):
        levels.setdefault(o["system"], {}).setdefault(o["level"], 0)
        levels[o["system"]][o["level"]] += 1
print("BodyGlass_L3 OK", {n: len(cols[n].objects) for n in GROUP}, levels)

if "--no-render" not in sys.argv:
    R = lambda n: os.path.join(ROOT, "renders", n)  # noqa: E731
    c.preview(R("BodyGlass_L3.png"))
    c.preview(R("BodyGlass_L3_side.png"), view=(0.0, -1.0, 0.0))
    c.preview(R("BodyGlass_L3_rear_34.png"), view=(-1.0, -0.9, 0.35))
    c.preview(R("BodyGlass_L3_front.png"), view=(1.0, 0.35, 0.3))
    c.preview(R("BodyGlass_L3_top.png"), view=(0.0, -0.001, 1.0), distance=3.0)
    c.preview(R("BodyGlass_L3_underside.png"), view=(0.35, -0.45, -1.0))
    closeup(R("BodyGlass_L3_scuttle.png"), (-0.25, 0.1, 0.92), 1.6, (0.8, -0.6, 1.0),
            hide_objs=["Bonnet", "Grille_scuttle", "Glass_windscreen", "Wing_front_R", "Lip_wing_R"])
    closeup(R("BodyGlass_L3_bulkhead.png"), (-0.58, 0.15, 0.70), 1.5, (1.0, -0.25, 0.45),
            hide_objs=["Bonnet", "Grille_scuttle", "Glass_windscreen", "Wing_front_R", "Lip_wing_R",
                       "Inner_wing_R", "Tower_damper_front_R", "Front_panel", "Bumper_front",
                       "Scuttle_water_channel", "Seal_bonnet", "Motor_wipers_front", "Linkage_wipers"])
    closeup(R("BodyGlass_L3_door.png"), (-1.45, -0.85, 0.75), 2.2, (0.1, -1.0, 0.15),
            hide_objs=["Door_front_R", "Door_rear_R", "Glass_door_front_R", "Glass_door_rear_R"])
    closeup(R("BodyGlass_L3_boot.png"), (-3.15, 0.0, 0.70), 3.0, (-0.9, -0.6, 1.1),
            hide=("Glass",), hide_objs=["Tailgate", "Roof", "Roof_carrier_L", "Roof_carrier_R",
                                       "Frame_roof_R", "Pillar_D_R", "Side_panel_rear_R", "Bumper_rear",
                                       "Rear_panel", "Feet_carrier_R", "Seal_tailgate"])
