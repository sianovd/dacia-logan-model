"""Level 3: body shell (Karoserie) and glass (Skla) of the Dacia Logan MCV II estate (K52, 2013-2016).

Work package KaroserieSkla (common.PACKAGES): builds only the Karoserie and Skla collections.
Self-contained: what was kept from scripts/Karoserie_L2.py is copied and refined here.
Object names of parts that existed in L2 are unchanged; new parts carry new, unique names.

Run:  blender -b --factory-startup --python scripts/KaroserieSkla_L3.py [-- --no-render]
Out:  parts/KaroserieSkla_L3.blend, renders/KaroserieSkla_L3*.png

Sources (every value with its URL in reference/L3_KaroserieSkla.csv):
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
Interface points (ROZHRANI.md) are kept: firewall front face X -0.58, steering column hole, clutch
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
          "(stejny vykres https://the-blueprints.com/blueprints/cars/dacia/58097/view/dacia_logan_mcv_2013)")
GAPS_URL = "https://www.renaultbook.ru/en/Logan/2/body/exterior/regulirovochnye-znacheniya-kuzovnyh-zazorov"
RB_HOOD = "https://www.renaultbook.ru/en/Logan/2/body/exterior/perednie-krylya-i-kapot"
RB_DOOR = "https://www.renaultbook.ru/en/Logan/2/body/exterior/perednie-dveri"
RB_RDOOR = "https://www.renaultbook.ru/en/Logan/2/body/exterior/zadnie-dveri"
RB_GATE = "https://www.renaultbook.ru/en/Logan/2/body/exterior/dver-bagazhnika-universal"
CARSDATA = "https://cars-data.com/en/dacia/logan/2013/mcv-dci-90-prestige-75467--75467/specs"

SRC_EST = "L1 odhad (bez zdroje); poloha navazana na rozhrani ROZHRANI.md a na sousedni dily"
SRC_BP = (f"L2 bokorys Logan MCV 2013 ({BP_URL}), meritko z rozvoru 2634 (prirucka s. 6.8), presnost "
          "vykresu cca +-30 mm; viz reference/L3_KaroserieSkla.csv")
SRC_BP_GAP = SRC_BP + f"; spary renaultbook ({GAPS_URL})"
SRC_HB = f"L2 prirucka Dacia NU 993-8, Dimensions (3/3) s. 6.8, Logan MCV ({HANDBOOK})"
SRC_WIPER = "L2 https://www.wiperblades.co.uk/collections/dacia-logan-2012-to-2015-windscreen-wiper-blades (560 / 510 mm)"
SRC_RWIPER = ("L2 https://www.halfords.ie/motoring/wiper-blades/bosch-h840-wiper-blade---single-238183.html "
              "(Bosch H840 290 mm, Logan MCV II [K8] 03.13-02.15 a 03.15->)")
SIDES = ((1, "L"), (-1, "P"))   # L = +Y (driver side, LHD), P = -Y

c.reset_scene()
GROUP = ("Karoserie", "Skla")
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
M_RUBBER = c.material("Karoserie_guma", (0.05, 0.05, 0.05, 1.0), roughness=0.9)
M_STEEL = c.material("Karoserie_ocel", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.4)
M_DRAIN = c.material("Karoserie_odtok", (0.10, 0.75, 1.00, 1.0))     # drains and grommets: where water goes
M_BLACK = c.material("Karoserie_plast", (0.08, 0.08, 0.09, 1.0), roughness=0.7)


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
WELL = (-3.20, 0.0)                             # ROZHRANI.md
REAR_AXLE = -c.WHEELBASE
ARCH_R = 0.40                   # arch lip radius: blueprint 154 px = 0.385 + lip; tyre 0.311
FIREWALL_X = -0.58              # ROZHRANI.md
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


def make(name, bm, system, note="", poruchy="", source=SRC_EST, level=1, mat=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])
    c.tag(obj, system, level, source, note, poruchy)
    return obj


def part(name, system, builder, note="", poruchy="", source=SRC_EST, level=1, mat=None):
    bm = bmesh.new()
    builder(bm)
    return make(name, bm, system, note, poruchy, source, level, mat)


def bool_with(obj, builder, op="DIFFERENCE"):
    bm = bmesh.new()
    builder(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("_rez")
    bm.to_mesh(me)
    bm.free()
    tool = bpy.data.objects.new("_rez", me)
    cols["Karoserie"].objects.link(tool)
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


def skin(name, system, outline, s, wf, out=0.0, t=SHELL, note="", poruchy="", source=SRC_EST, level=1, mat=None):
    xs, zs = [p[0] for p in outline], [p[1] for p in outline]
    obj = part(name, system, lambda bm: side_patch(bm, min(xs) - 0.01, max(xs) + 0.01, min(zs) - 0.01,
                                                     max(zs) + 0.01, s, wf, out, t),
               note, poruchy, source, level, mat)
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


def tube(name, system, pts, r, note, poruchy="", source=SRC_EST, level=1, mat=None, smooth=True):
    obj = c.tube(name, pts, r, cols[system], mat or mats[system], smooth=smooth)
    c.tag(obj, system, level, source, note, poruchy)
    return obj


WATER = ("Kudy tece voda k elektrice: ucpane odtoky vodniho kanalu pod celnim sklem (voda pretece do sani "
         "topeni a na svazky a konektory u prepazky; po krytu motoru stece na civku), netesne lepeni celniho "
         "skla, tesneni dveri a protrzena folie pod calounenim dveri (voda na koberci, pod nim svazky).")

# Headlamp opening: the lamp sits between the grille (Y +-0.37) and the wing, above the bumper top
# (Z 0.68) and under the bonnet edge; side-view outline from the blueprint (px 1605..1750, y 270..350:
# X 0.35..0.72, Z 0.685..0.88). The lamp itself is InterierSvetla's (Osvetleni).
HL_Y0, HL_Y1 = 0.385, 0.855
HL_OUTLINE = bp([(1605, 268), (1610, 292), (1650, 332), (1700, 347), (1760, 352), (1760, 262), (1700, 256)])


def headlamp_openings(bm):
    for s in (1, -1):
        add_prism(bm, HL_OUTLINE, *sorted((s * HL_Y0, s * HL_Y1)))


# =============================================================================
# KAROSERIE - skeleton: floor, tunnel, firewall with grommets, plenum, members, towers
# =============================================================================
FLOOR_TOP = FLOOR_BOT + 0.02
STEP_X = -1.80
RAISED = 0.445
TUN_HW, TUN_TOP = 0.15, 0.40

pf = part("Podlaha_predni", "Karoserie",
          lambda bm: [add_box(bm, ((-0.80 + STEP_X) / 2, s * (TUN_HW + 0.80) / 2, FLOOR_BOT + 0.01),
                              (-0.80 - STEP_X, 0.80 - TUN_HW, 0.02)) for s in (1, -1)],
          f"predni podlaha od paty prepazky (X -0.80) po schod pod zadni lavici (X {STEP_X}); spodek Z 0.22 "
          "(ROZHRANI.md); uprostred tunel; v kazde polovine dve gumove zatky (Zatky_podlahy)",
          "Rez pod koberci u prahu a kolem gumovych zatek; mokry koberec = zateka. " + WATER)
bool_with(pf, lambda bm: [add_rod(bm, (x, s * 0.45, FLOOR_BOT - 0.01), (x, s * 0.45, FLOOR_TOP + 0.01), 0.018)
                          for x in (-1.05, -1.55) for s in (1, -1)])
part("Zatky_podlahy", "Karoserie",
     lambda bm: [add_ring(bm, (x, s * 0.45, FLOOR_BOT - 0.002), (0, 0, 1), 0.024, 0.0, 0.006)
                 for x in (-1.05, -1.55) for s in (1, -1)],
     "gumove zatky montaznich/odtokovych otvoru predni podlahy (2 na stranu, pod koberci); pocet a poloha "
     "odhad - typicke reseni lisovane podlahy",
     "Vypadla nebo ztvrdla zatka = voda od kol na koberec a ke svazkum pod nim. Kontrola zespodu auta; "
     "vymena za novou zatku (vtlacit rukou).", mat=M_DRAIN)


def rear_floor(bm):
    add_box(bm, (STEP_X - 0.008, 0, (FLOOR_TOP + RAISED + 0.02) / 2), (0.016, 1.58, RAISED + 0.02 - FLOOR_TOP))
    add_box(bm, ((STEP_X - 2.30) / 2, 0, RAISED + 0.01), (STEP_X + 2.30, 1.58, 0.02))
    add_box(bm, (-2.50, 0, RAISED + 0.01), (0.40, 2 * 0.625, 0.02))


RF = part("Podlaha_zadni", "Karoserie", rear_floor,
          f"schod X {STEP_X} a zvysena podlaha pod zadni lavici (spodni strana Z {RAISED}) nad palivovou nadrzi "
          "(Pohon) a nad zadni napravou, mezi koly zuzena na Y +-0.625, kopule nad zadnimi pruzinami "
          "(ROZHRANI.md, Podvozek_L2)",
          "Rez kolem uchyceni nadrze a pruchodek lan rucni brzdy. Otvor nad palivovym cerpadlem pod zadni "
          "lavici s vikem (Palivo_Sani), ve schodu pruchodky lan rucni brzdy (Y +-0.12) a svazku cerpadla.")
# rear damper tops (ZadekBrzdyKola_L3: Matice_tlumice_horni at X -2.709, Y +-0.60, nut on Z 0.70)
RD_TOP = (-2.709, 0.60, 0.700)
SHOCK_HOLES = lambda bm: [add_rod(bm, (RD_TOP[0], s * RD_TOP[1], 0.40), (RD_TOP[0], s * RD_TOP[1], 0.62), 0.052, 20) for s in (1, -1)]  # noqa: E731
bool_with(RF, lambda bm: [add_rod(bm, (-2.585, s * 0.50, RAISED - 0.02), (-2.585, s * 0.50, 0.585), 0.07, 24)
                          for s in (1, -1)])
bool_with(RF, SHOCK_HOLES)
# fuel-pump access hatch (Palivo_Sani Poklop_cerpadla), hand-brake cables and pump harness through the step
bool_with(RF, lambda bm: (add_box(bm, (-2.05, 0.15, RAISED + 0.01), (0.19, 0.19, 0.06)),
                          [add_rod(bm, (STEP_X + 0.03, s * 0.137, 0.353), (STEP_X - 0.05, s * 0.137, 0.353), 0.020, 12)
                           for s in (1, -1)],
                          add_rod(bm, (STEP_X + 0.03, 0.60, 0.335), (STEP_X - 0.05, 0.60, 0.335), 0.040, 16)))
for s in (1, -1):
    dome = part("_kopule", "Karoserie", lambda bm, s=s: add_rod(bm, (-2.585, s * 0.50, RAISED), (-2.585, s * 0.50, 0.60), 0.08, 24))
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


bf = part("Podlaha_kufru", "Karoserie", boot_floor,
          "podlaha zavazadloveho prostoru Z 0.50 od zadni lavice (X -2.70) po zadni celo, mezi podbehy Y +-0.62; "
          "otvor jamky rezervy; zatezova hrana 0.10 m nad ni (vyska hrany 600 mm, cars-data); kufr 573 l",
          "Rez v rozich za naraznikem a pod tesnenim patych dveri; mokry koberec v kufru = zateka tesnenim "
          "patych dveri nebo zadnimi svitilnami.")
bool_with(bf, lambda bm: add_rod(bm, (WELL[0], 0, 0.45), (WELL[0], 0, 0.56), 0.36, 48))
bool_with(bf, SHOCK_HOLES)
for s, sd in ((1, "L"), (-1, "P")):
    c0 = Vector((RD_TOP[0], s * RD_TOP[1], 0.0))
    dome = part(f"Uchyceni_tlumice_zadni_{sd}", "Karoserie",
                lambda bm, c0=c0: (add_rod(bm, c0 + Vector((0, 0, 0.50)), c0 + Vector((0, 0, RD_TOP[2] - 0.001)), 0.040, 24),),
                "horni uchyceni zadniho tlumice: plechova vezicka r 0.04 z podlahy kufru (Z 0.50) v rohu u "
                "vnitrniho podbehu, horni deska Z 0.687..0.699 s otvorem pro pistnici, matice shora (ZadekBrzdyKola_L3: X -2.709, "
                "Y +-0.60, Z 0.70); vysku a tvar krytu v kufru overit na aute",
                "Rez desky a vytrzeni uchyceni (klepani vzadu na nerovnostech); matice se povoluje z kufru po "
                "sundani bocniho oblozeni.",
                "L2 poloha z ZadekBrzdyKola_L3 (horni matice tlumice); tvar odhad", 2)
    bool_with(dome, lambda bm, c0=c0: add_rod(bm, c0 + Vector((0, 0, 0.49)), c0 + Vector((0, 0, RD_TOP[2] - 0.013)), 0.034, 24))
    bool_with(dome, lambda bm, c0=c0: add_rod(bm, c0 + Vector((0, 0, RD_TOP[2] - 0.02)), c0 + Vector((0, 0, RD_TOP[2] + 0.01)), 0.008, 12))


def well(bm):
    add_rod(bm, (WELL[0], 0, 0.215), (WELL[0], 0, 0.23), 0.33, 48)
    add_rod(bm, (WELL[0], 0, 0.215), (WELL[0], 0, 0.515), 0.36, 48, 0.36)


wl = part("Jamka_rezervy", "Karoserie", well,
          "jamka rezervy, stred (-3.20, 0) (ROZHRANI.md), vnitrni prumer 0.71 m, dno Z 0.215..0.23; lezi v ni "
          "toroidni nadrz LPG (PalivoLPG, Ø 0.60 x 0.21, stred -3.20/0/0.36), mezi nadrzi a stenou 55 mm; "
          "ve dne odtokova zatka (Zatka_jamky_rezervy), 4 otvory pro srouby pasu nadrze a otvor pruchodky LPG "
          "vedeni (PalivoLPG). Rozmer odhad z pneu 185/65 R15.",
          "Voda v jamce (tesneni patych dveri, zadni svitilny, bocni okna, vypadla zatka) – rez dna a koroze "
          "multiventilu a konektoru cidla hladiny na nadrzi LPG; po desti zvednout podlahu kufru a zkontrolovat, "
          "zda je jamka sucha.")
bool_with(wl, lambda bm: add_rod(bm, (WELL[0], 0, 0.23), (WELL[0], 0, 0.55), 0.355, 48))
bool_with(wl, lambda bm: add_rod(bm, (WELL[0] - 0.20, 0.0, 0.20), (WELL[0] - 0.20, 0.0, 0.24), 0.015))
# holes for the 4 tank-strap bolts and the floor pass-through of the LPG lines (PalivoLPG_L3:
# LPG_nadrz_sroub_1..4 at X -3.06 / -3.34, Y +-0.14; LPG_pruchodka_podlahy at (-3.23, 0))
bool_with(wl, lambda bm: ([add_rod(bm, (x, y, 0.19), (x, y, 0.25), 0.010, 12) for x in (-3.0585, -3.3415)
                           for y in (0.1415, -0.1415)],
                          add_box(bm, (-3.205, 0.0, 0.22), (0.17, 0.22, 0.05))))
part("Zatka_jamky_rezervy", "Karoserie",
     lambda bm: add_ring(bm, (WELL[0] - 0.20, 0.0, 0.212), (0, 0, 1), 0.022, 0.0, 0.008),
     "gumova zatka v nejnizsim miste dna jamky (pred nadrzi LPG); poloha odhad",
     "Kdyz v jamce stoji voda: zatku zespodu vytahnout, vodu vypustit, vysusit, najit zdroj (tesneni patych "
     "dveri, svitilny, bocni okna) a zatku vratit. Chybejici zatka pousti dovnitr vodu od kol.", mat=M_DRAIN)


def tunnel(bm):
    for s in (1, -1):
        add_box(bm, ((-0.80 + STEP_X) / 2, s * (TUN_HW + 0.0075), (FLOOR_BOT + TUN_TOP) / 2),
                (-0.80 - STEP_X, 0.015, TUN_TOP - FLOOR_BOT))
    add_box(bm, ((-0.80 + STEP_X) / 2, 0, TUN_TOP + 0.0075), (-0.80 - STEP_X, 2 * TUN_HW + 0.03, 0.015))


tn = part("Tunel", "Karoserie", tunnel,
     "stredovy tunel (obraceny U, vnitrek Y +-0.15, strop Z 0.40, ROZHRANI.md) pro vyfuk a lanka radeni; "
     "ve stropu otvor radici packy (X -1.13..-0.93) a otvor packy a lan rucni brzdy (X -1.86..-1.38)",
     "Rez a propaleni nad katalyzatorem; uvolneny tepelny stit drnci.")
# hand-brake lever base and its two cables (Brzdy: Lanko_rucni_brzdy_L/P leave the lever at X -1.57, Y +-0.03
# and spread to Y +-0.11 inside the tunnel); gear lever opening over the two shift cables (PrevodovkaVyfuk:
# Lanko_razeni_1/2 rise to the lever at X -1.10..-0.95); the exhaust (Stredni_trubka, Z <= 0.31) runs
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
COL_PASS = Vector((FIREWALL_X - 0.01, 0.32, 0.53))   # Podvozek_L2 Kardan_rizeni_horni
PASSES = [
    ("Prepazka_pruchodka_sloupku", COL_PASS, 0.040, 0.060,
     "manzeta (gumova) otvoru sloupku rizeni (-0.59, 0.32, 0.53, ROZHRANI.md); mezihridel = Podvozek",
     "Roztrzena nebo sesmeknuta manzeta: hluk a voda z motoroveho prostoru u pedalu."),
    ("Prepazka_pruchodka_topeni", Vector((FIREWALL_X, -0.075, 0.59)), 0.052, 0.066,
     "pruchodka dvou hadic topeni k vymeniku za palubni deskou (privod a odvod chladici kapaliny) tam, kde je "
     "vede MotorChlazeni_L3 (Hadice_topeni_*_vymenik, Y -0.08..0.01, Z 0.57..0.63)",
     "Mokry koberec u spolujezdce s nasladlym zapachem = netesny vymenik nebo spoj trubek; ubytek "
     "chladici kapaliny."),
    ("Prepazka_pruchodka_kapoty", Vector((FIREWALL_X, 0.66, 0.62)), 0.006, 0.014,
     "pruchodka lanka odjisteni kapoty od packy u nohou ridice k zamku na celu; poloha odhad",
     "Natazene lanko nebo vytrzena pruchodka: kapota se neodjisti, voda u nohou ridice."),
]
fw = part("Stena_motoroveho_prostoru", "Karoserie", firewall,
          "prepazka motor/kabina: svisla cast s predni plochou X -0.58 (ROZHRANI.md) Z 0.52..0.85, nahore sikma "
          "cast k vodnimu kanalu (X -0.30, Z 0.875), dole sikma podlahova cast k podlaze X -0.80; otvory: "
          "hlavni svazek (pruchodka Prochodka_prepazky = RizeniMotoru_L3, Y 0.64 Z 0.75), sloupek rizeni, lanko "
          "spojky (pruchodka Spojka_pruchodka_lanka = PrevodovkaVyfuk, Y 0.45 Z 0.62), svazek k prepinaci LPG "
          "(pruchodka LPG_pruchodka_prepazky = PalivoLPG, Y -0.27 Z 0.62), trubky topeni, lanko kapoty, 4 svorniky a tahlo posilovace brzd (Y 0.36 Z 0.72)",
          "Netesna pruchodka hlavniho svazku nebo lanka spojky: voda a hluk v kabine u pedalu. " + WATER)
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
    r_in = r * (0.9 if "topeni" in nm else 0.6)    # heater pass: plate with two hose holes -> modelled as a rim
    part(nm, "Karoserie", lambda bm, p=p, r_in=r_in, ro=ro: add_ring(bm, p, (1, 0, 0), ro, r_in, 0.02),
         note, fault, SRC_EST if "odhad" in note else "L2 poloha z ROZHRANI.md / z dilu jine skupiny, ktery ji "
         "prochazi (parts/*_L3.blend 2026-12-13)", 1 if "odhad" in note else 2, mat=M_DRAIN)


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


tp = part("Torpedo_vodni_kanal", "Karoserie", plenum,
          "vodni kanal (torpedo) pod mrizkou mezi zadni hranou kapoty (X -0.10) a spodkem celniho skla (X -0.215), "
          "dno Z 0.86..0.875 klesa ke koncum k odtokum (Odtok_torpeda_L/P); vpravo v zadni stene otvor sani "
          "vzduchu do topeni (Sani_vzduchu_topeni); uvnitr motorek a tahla steracu (Skla). Poloha podle bokorysu "
          "(pata sloupku A X -0.19), tvar odhad.",
          "HLAVNI PODEZRELY PRI ZATEKANI: listi ucpe odtoky, kanal se naplni a voda pretece sanim topeni do kabiny "
          "(mokry koberec u spolujezdce) nebo pres predni stenu na motor - na blok civky a konektory pod "
          "skrini filtru. Sundat ramena steracu (matice 13 mm pod krytkou) a mrizku, kanal "
          "vycistit a propichnout odtoky; zkontrolovat tesneni mrizky ke sklu a tesneni kapoty.",
          SRC_BP, 2)
bool_with(tp, lambda bm: add_box(bm, (PLEN_REAR, -0.42, 0.945), (0.05, 0.26, 0.07)))
for s, sd in SIDES:
    tube(f"Odtok_torpeda_{sd}", "Karoserie",
         [(-0.22, s * 0.70, PLEN_FLOOR - 0.02), (-0.25, s * 0.73, 0.78), (-0.34, s * 0.75, 0.62),
          (-0.36, s * 0.76, 0.55)], 0.012,
         "odtok vodniho kanalu: hrdlo na konci kanalu za vezi tlumice, gumova chlopen ustici do dutiny mezi "
         "blatnikem a sloupkem A, voda vytece za predni kolo nad prahem; poloha odhad (typicke reseni)",
         "Ucpany listim nebo slepenou chlopni: kanal se plni a voda tece do sani topeni a na motor. "
         "Kontrola: po sundani mrizky nalit do kanalu sklenici vody - musi rychle odtect za kolem; "
         "chlopen promacknout, ucpane hrdlo propichnout dratem.", mat=M_DRAIN)
part("Sani_vzduchu_topeni", "Karoserie",
     lambda bm: add_box(bm, (PLEN_REAR - 0.06, -0.42, 0.945), (0.10, 0.26, 0.07)),
     "vstup cerstveho vzduchu z vodniho kanalu do skrine topeni (strana spolujezdce); za nim ventilator a u "
     "vybav s klimatizaci pylovy filtr; poloha odhad",
     "Voda z ucpaneho kanalu pretece sem: mokry koberec u spolujezdce, zamlzena okna, ventilator vrci nebo "
     "nejde (voda v motoru ventilatoru / rezistoru).", mat=M_DRAIN)
part("Mrizka_torpeda", "Karoserie",
     lambda bm: add_plate(bm, [(PLEN_FRONT + 0.005, 0.72, 0.995), (PLEN_FRONT + 0.005, -0.72, 0.995),
                               (-0.225, -0.70, 1.045), (-0.225, 0.70, 1.045)], 0.008),
     "plastova mrizka vodniho kanalu mezi kapotou a celnim sklem, prochazi ji osy steracu; po stranach "
     "postranni kryty (sroub 6) a spony 9 (renaultbook: sundani horni mrizky); poloha podle bokorysu",
     "Praskla mrizka nebo odlepene tesneni ke sklu – do kanalu pada listi, voda tece mimo odtoky. "
     f"Sundani: ramena steracu, tesneni kapoty, hadicky ostrikovace, kryty po stranach, spony ({RB_HOOD}).",
     f"L2 {RB_HOOD} (postup sundani mrizky); poloha {SRC_BP}", 2, mat=M_BLACK)
part("Tesneni_kapoty", "Karoserie",
     lambda bm: add_box(bm, (PLEN_FRONT + 0.01, 0, 0.995), (0.02, 1.40, 0.02)),
     "pryzove tesneni na predni hrane vodniho kanalu, na ktere dosedne kapota (renaultbook: Engine "
     "compartment seal 1); oddeluje kanal od motoroveho prostoru",
     "Ztvrdle nebo utrzene tesneni: voda z kapoty a kanalu tece na zadni cast motoru (civka, konektory).",
     f"L2 {RB_HOOD} (tesneni motoroveho prostoru pod horni mrizkou); poloha odhad", 2, mat=M_RUBBER)

for s, sd in SIDES:
    part(f"Podelnik_predni_{sd}", "Karoserie",
         lambda bm, s=s: (add_box(bm, (0.15, s * 0.515, 0.44), (1.00, 0.09, 0.10)),
                          add_prism(bm, [(-0.35, 0.49), (-0.80, FLOOR_BOT), (-1.30, FLOOR_BOT),
                                         (-1.30, FLOOR_BOT - 0.08), (-0.80, FLOOR_BOT - 0.08), (-0.35, 0.39)],
                                    *sorted((s * 0.47, s * 0.56)))),
         "predni podelnik Y 0.47..0.56, Z 0.39..0.49 od predniho cela, za kolem klesa pod podlahu (Z 0.14..0.22, "
         "pod plechem podlahy) (nese pomocny "
         "ram, naraznik, uchyceni motoru); prurez odhad",
         "Rez a deformace po narazu; zkontrolovat u predni pricky a v miste zvedaku.")
    # Strut tower: cup round the strut and spring (PredniNaprava_L3: top mount Horni_ulozeni centre
    # Y +-0.561, top Z 0.879; spring Y 0.49..0.66 up to Z 0.82), opening down into the wheelhouse.
    TOP_Z = 0.879
    tw = part(f"Vez_tlumice_predni_{sd}", "Karoserie",
              lambda bm, s=s: add_rod(bm, (0.0, s * 0.561, 0.64), (0.0, s * 0.561, TOP_Z + 0.008), 0.115, 40),
              "vez predniho tlumice: misa r 0.115 kolem pruziny a tlumice, dole otevrena do podbehu, horni deska "
              "Z 0.879..0.887 na horni opere vzpery (PredniNaprava_L3: stred Y +-0.561, ROZHRANI.md), otvor "
              "pro pistnici a tri otvory pro svorniky opery; prumer misy odhad",
              "Rez kolem sroubu horni opery (voda z vodniho kanalu a kapoty stece po vezi), praskliny; "
              "tlumic se po povoleni matic opery vytahuje zespodu (PredniNaprava).",
              "L2 poloha z ROZHRANI.md a PredniNaprava_L3 (Horni_ulozeni); tvar odhad", 2)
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
    iw = part(f"Vnitrni_blatnik_{sd}", "Karoserie", arch_shell,
              "vnitrni blatnik = podbeh predniho kola: oblouk r 0.41 kolem stredu kola (Y 0.585..0.80), vnitrni "
              "stena Y 0.585 od podelniku (Z 0.49) k oblouku, nahore horni podelnik blatniku (Y 0.68..0.75, "
              "Z 0.78..0.84, X 0.34..-0.38); vez tlumice prochazi obloukem; tvar odhad kolem vzpery a pneu "
              "z PredniNaprava_L3 / ZadekBrzdyKola_L3",
              "Rez na hornim podelniku a u veze; tudy vedou svazky ke svetlometum – zkorodovane konektory; "
              "proderavely podbeh pousti vodu a sul do motoroveho prostoru.")
    bool_with(iw, TOWER_HOLE)
    wall = part("_stena_podbehu", "Karoserie", inner_wall)
    bool_with(wall, TOWER_HOLE)
    merge_into(iw, wall)
    merge_into(iw, part("_horni_podelnik", "Karoserie",
                        lambda bm, s=s: add_box(bm, (-0.02, s * 0.715, 0.81), (0.72, 0.07, 0.06))))
    part(f"Prah_{sd}", "Karoserie",
         lambda bm, s=s: add_prism(bm, [(-0.40, SILL_Z), (-2.25, SILL_Z), (-2.25, 0.42), (-0.40, 0.42)],
                                   *sorted((s * 0.70, s * (W(-1.3, 0.30) - 0.002)))),
         "prah (uzavreny profil) Z 0.268 (spodek boku v bokorysu)..0.42 (prah dveri), venku pod dvermi spara 5 mm "
         "(renaultbook); dvere spodni hranou Z 0.336 prekryvaji jeho horni cast; zespodu odtokove otvory",
         "Rez prahu zevnitr (ucpane odtoky dveri a prahu), diry u zvedakovych bodu; kontrolovat zespodu.",
         SRC_BP_GAP, 2)
    part(f"Podbeh_zadni_vnitrni_{sd}", "Karoserie",
         lambda bm, s=s: (add_box(bm, (REAR_AXLE, s * 0.632, 0.58), (0.80, 0.014, 0.27)),
                          add_box(bm, (REAR_AXLE, s * 0.735, 0.715), (0.80, 0.22, 0.02))),
         "vnitrni zadni podbeh (stena Y 0.625..0.64 mezi pneu a tlumicem, strop Z 0.715 pod lemem podbehu); odhad",
         "Rez na spoji vnitrniho a vnejsiho podbehu; voda pak tece do kufru a do jamky rezervy.")


def front_panel(bm):
    # frame round the radiator (MotorChlazeni_L3 Chladic: X 0.664..0.694, Y +-0.29, Z 0.258..0.682)
    add_box(bm, (0.665, 0, 0.80), (0.06, 2 * (HL_Y0 - 0.01), 0.05))     # upper cross member between the lamps
    add_box(bm, (0.665, 0, 0.221), (0.06, 1.00, 0.04))                  # lower cross member, radiator rubbers sit on it
    for s in (1, -1):
        add_box(bm, (0.665, s * 0.33, 0.50), (0.06, 0.05, 0.55))        # side posts beside the radiator tanks
        add_box(bm, (0.60, s * 0.71, 0.625), (0.10, 0.18, 0.02))        # lamp carrier under the headlamp (outboard of the battery)
        add_box(bm, (0.665, s * (HL_Y0 - 0.02), 0.72), (0.04, 0.04, 0.17))   # lamp mounting post (upper screws)


pc = part("Predni_celo", "Karoserie", front_panel,
     "predni celo (ram chladice) X ~0.665: horni pricka se zamkem kapoty jen mezi svetlomety (Y +-0.375), "
     "spodni pricka, bocni sloupky vedle chladice, nosice svetlometu pod nimi (Z 0.615..0.635) a sloupky "
     "s hornimi srouby svetlometu; svetlomety sedi v otvoru mezi mrizkou a blatnikem; odhad",
     "Rez nebo praskle uchyty po narazu; ohnute celo = netesna kapota a krive svetlomety.")
bool_with(pc, lambda bm: add_box(bm, (0.665, -0.11, 0.785), (0.10, 0.11, 0.14)))
bool_with(pc, lambda bm: add_box(bm, (0.665, -0.33, 0.72), (0.10, 0.07, 0.07)))    # radiator bleed hose (Chlazeni)   # air intake snorkel (PalivoLPG Sani_snorchl)
part("Zamek_kapoty", "Karoserie",
     lambda bm: (add_box(bm, (0.665, 0.0, 0.84), (0.07, 0.10, 0.04)), add_rod(bm, (0.70, 0, 0.845), (0.70, 0, 0.875), 0.008),
                 [add_rod(bm, (0.70, y, 0.84), (0.63, y, 0.84), 0.004, 8) for y in (0.035, -0.035)]),
     "zamek kapoty uprostred horni pricky cela, 2 matice (utahovaci moment 21 Nm, renaultbook), lanko od packy "
     "vlevo u nohou ridice",
     "Zarezly zamek nebo natazene lanko – kapota nejde otevrit; mazat zamek a pojistny hacek. Po vymene "
     "matice zamku 21 Nm (klic 10 mm - odhad).", f"L3 {RB_HOOD} (matice zamku 21 Nm, lanko); poloha odhad", 2)

# =============================================================================
# KAROSERIE - outer skin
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


part("Kapota", "Karoserie", lambda bm: sheet(bm, bonnet_pt, 36, 18, (0, 0, -0.012)),
     "kapota: podelny profil podle horni obrysove cary bokorysu (predni hrana X 0.70 / Z 0.88, zadni hrana "
     "u vodniho kanalu X -0.10 / Z 1.03), pricne prohnuta, sirka 1.40 m; spara k blatniku 3.5 mm, k mrizce "
     "19 mm, ke svetlometu 5.5 mm (renaultbook); 2 panty vzadu (Pant_kapoty_L/P), zamek vpredu",
     "Natazene lanko nebo zarezly zamek (nejde otevrit), rez na predni hrane od kaminku; netesne tesneni "
     "kapoty u kanalu = voda na vezich a na civce a konektorech vzadu v motorovem prostoru.",
     SRC_BP_GAP, 3)
for s, sd in SIDES:
    part(f"Pant_kapoty_{sd}", "Karoserie",
         lambda bm, s=s: (add_box(bm, (BON_REAR + 0.06, s * 0.64, bonnet_z(-0.04, 0.64) - 0.04), (0.10, 0.012, 0.05)),
                          [add_rod(bm, (BON_REAR + 0.02 + 0.05 * k, s * 0.60, bonnet_z(-0.04, 0.64) - 0.035),
                                   (BON_REAR + 0.02 + 0.05 * k, s * 0.68, bonnet_z(-0.04, 0.64) - 0.035), 0.004, 8)
                           for k in (0, 1)]),
         "pant kapoty na hornim lemu blatniku u vodniho kanalu: srouby 4 k kapote, srouby 5 ke karoserii "
         "(renaultbook); velikost sroubu a poloha odhad",
         "Zarezly pant - kapota jde ztuha; po povoleni sroubu 4 se kapota sundava ve dvou (renaultbook).",
         f"L2 {RB_HOOD} (srouby panty-kapota / panty-karoserie); poloha odhad", 1, mat=M_STEEL)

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
    w = skin(f"Blatnik_predni_{sd}", "Karoserie", WING, s, W,
             note="predni blatnik (sroubovany srouby 1 a maticemi 2, renaultbook): od svetlometu a narazniku po "
                  "spáru predních dveri X -0.411 (spara 4 mm), nahore k hrane kapoty (spara 3.5 mm); podbeh "
                  "r 0.40; obrys podle bokorysu",
             poruchy="Rez na hrane podbehu a ve spodnim rohu za kolem (blato a sul); za blatnikem odtok vodniho "
                     "kanalu – ucpany = voda stoji u prahu. Sundani: podbehova vlozka, naraznik, svetlomet, "
                     "opakovac, pak srouby 1 a matice 2.",
             source=SRC_BP_GAP + f"; upevneni {RB_HOOD}", level=2)
    cut_arch(w, 0.0)
    part(f"Lem_blatniku_{sd}", "Karoserie",
         lambda bm, s=s: sheet(bm, lambda u, v: Vector((
             0.34 + (-0.19 - 0.34) * u, s * (W(0.34 + (-0.19 - 0.34) * u, 0.90) * (1 - v) + (BON_HW + 0.0035) * v),
             bonnet_z(0.34 + (-0.19 - 0.34) * u, BON_HW) - 0.004)), 20, 2, (0, 0, -SHELL)),
         "horni lem blatniku od boku ke spare kapoty (3.5 mm, renaultbook); nese pant kapoty",
         source=SRC_BP_GAP, level=2)
    q = skin(f"Bocnice_zadni_{sd}", "Karoserie", QUARTER, s, W,
             note="zadni bocnice kombi (privarena) od zadnich dveri (spara 4 mm) pod zadnim bocnim oknem po "
                  "prední hranu zadni svitilny (X -3.27..-3.33, Z 0.81..1.16), dole k zadnimu narazniku "
                  "(Z 0.655); podbeh r 0.40; obrys podle bokorysu",
             poruchy="Rez zadniho podbehu a u spoje s prahem; prorezlym lemem tece voda do kufru a do jamky "
                     "s nadrzi LPG.", source=SRC_BP_GAP, level=2)
    cut_arch(q, REAR_AXLE)
    d = skin(f"Dvere_predni_{sd}", "Karoserie", DOOR_F, s, W,
             note="predni dvere: panel od X -0.415 do -1.457 (bokorys), spodni hrana Z 0.336, okenni linie "
                  "Z 0.99..1.03, ramecek okna; spary 4 mm k blatniku a dverim, 17.5 mm ke strese, 5 mm k prahu "
                  "(renaultbook); panty na sloupku A, omezovac sroubovany ke sloupku A, zamek a klika vzadu, "
                  "odtoky ve spodni hrane, gumova manzeta svazku vpredu",
             poruchy="Tesneni dveri a protrzena folie pod calounenim propousti vodu na koberec (konektory pod nim); "
                     "ucpane odtoky ve spodni hrane = rez zevnitr; vazne zamek nebo stahovani okna; prerusene "
                     "vodice v manzete mezi sloupkem A a dvermi (okna, zrcatka, zamek). Sundani: konektor svazku "
                     "(pod manzetou), sroub omezovace na sloupku A, pak panty (renaultbook).",
             source=SRC_BP_GAP + f"; dvere {RB_DOOR}", level=3)
    d2 = skin(f"Dvere_zadni_{sd}", "Karoserie", DOOR_R, s, W,
              note="zadni dvere: panel od X -1.461 po -2.41..-2.49, spodni hrana Z 0.351, vzadu vykrojeni pro "
                   "podbeh, ramecek okna se svislou zadni hranou ke strese; panty na sloupku B, zamek vzadu na "
                   "sloupku C; obrys podle bokorysu, spary renaultbook",
              poruchy="Netesne tesneni a folie – voda na zadnim koberci; rez spodni hrany; detska pojistka, zamek.",
              source=SRC_BP_GAP + f"; dvere {RB_RDOOR}", level=3)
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
    for which, outline in (("predni", FRAME_F), ("zadni", FRAME_R)):
        door = bpy.data.objects[f"Dvere_{which}_{sd}"]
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
HANDLES = {"predni": bp([(932, 277)])[0], "zadni": bp([(562, 262)])[0]}
for s, sd in SIDES:
    for which, (hx, hz) in HANDLES.items():
        part(f"Klika_dveri_{which}_{sd}", "Karoserie",
             lambda bm, s=s, hx=hx, hz=hz: (
                 add_box(bm, (hx, s * (W(hx, hz) + 0.012), hz), (0.165, 0.022, 0.035)),
                 [add_box(bm, (hx + d, s * (W(hx, hz) + 0.004), hz), (0.02, 0.012, 0.025)) for d in (-0.06, 0.06)]),
             f"vnejsi klika {which}ch dveri (vytahovaci), poloha podle bokorysu; tahlo k zamku uvnitr dveri; "
             "na dverich ridice valecek zamku",
             "Utrzene tahlo nebo zamrzly zamek - dvere nejdou otevrit zvenku; po vyjmuti calouneni pristupne "
             "tahlo a sroub kliky.", SRC_BP, 2, mat=M_BLACK)
        hinge_x = DOOR_F0 - 0.005 if which == "predni" else RD0 - 0.005
        part(f"Panty_dveri_{which}_{sd}", "Karoserie",
             lambda bm, s=s, hinge_x=hinge_x: [
                 (add_box(bm, (hinge_x + 0.015, s * (W(hinge_x, z) - 0.035), z), (0.05, 0.05, 0.06)),
                  [add_rod(bm, (hinge_x + 0.03, s * (W(hinge_x, z) - 0.035) + dz, z + dz2),
                           (hinge_x + 0.06, s * (W(hinge_x, z) - 0.035) + dz, z + dz2), 0.005, 8)
                   for dz in (-0.012, 0.012) for dz2 in (-0.015, 0.015)])
                 for z in (0.53, 0.86)],
             f"dva panty {which}ch dveri na {'sloupku A' if which == 'predni' else 'sloupku B'}, kazdy 2 srouby "
             "s maticemi do sloupku; panty jsou k dverim pripevnene lepenymi deskami (renaultbook: pri serizeni "
             "uvolnit dreveným spalikem); vysky pantu odhad",
             "Povysle dvere (opotrebeny cep) drhnou o prah a netesni - voda dovnitr; serizeni povolenim sroubu "
             "pantu na sloupku, pri montazi tmel na panty.", f"L2 {RB_DOOR} (panty, serizeni); vysky odhad", 1,
             mat=M_STEEL)
        part(f"Omezovac_dveri_{which}_{sd}", "Karoserie",
             lambda bm, s=s, hinge_x=hinge_x: add_box(bm, (hinge_x - 0.08, s * (W(hinge_x, 0.70) - 0.06), 0.70),
                                                      (0.20, 0.012, 0.025)),
             "omezovac otevreni dveri (paska) mezi sloupkem a dvermi, sroub do sloupku (renaultbook: pri "
             "sundani dveri povolit a odsunout); vyska odhad",
             "Cvakani pri otevirani, dvere nedrzi v poloze - vymenit omezovac.", f"L2 {RB_DOOR}; poloha odhad", 1,
             mat=M_STEEL)
        striker_x = DOOR_B - 0.01 if which == "predni" else bp_x(504) - 0.01
        part(f"Zamek_dveri_{which}_{sd}", "Karoserie",
             lambda bm, s=s, striker_x=striker_x: (
                 add_box(bm, (striker_x + 0.03, s * (W(striker_x, 0.80) - 0.03), 0.80), (0.04, 0.04, 0.09)),
                 add_rod(bm, (striker_x - 0.005, s * (W(striker_x, 0.80) - 0.05), 0.80),
                         (striker_x - 0.03, s * (W(striker_x, 0.80) - 0.05), 0.80), 0.006, 8)),
             f"zamek {which}ch dveri v zadni hrane dveri (Torx srouby) a protikus - cep na "
             f"{'sloupku B' if which == 'predni' else 'sloupku C'}; vyska odhad (stejna jako klika)",
             "Zamek vazne nebo nezamyka centralem: vlhkost v motorku zamku, zkorodovany konektor ve dverich; "
             "cep zamku se seri posunutim (Torx).", f"L2 {RB_DOOR} (zamek, serizeni); poloha odhad", 1, mat=M_STEEL)
        x0d, x1d = (DOOR_F0 - 0.06, DOOR_B + 0.06) if which == "predni" else (RD0 - 0.06, -2.15)
        zb = DOOR_BOT_F if which == "predni" else DOOR_BOT_R
        part(f"Odtoky_dveri_{which}_{sd}", "Karoserie",
             lambda bm, s=s, x0d=x0d, x1d=x1d, zb=zb: [
                 add_box(bm, (x, s * (W(x, zb) - 0.03), zb - 0.002), (0.03, 0.008, 0.006))
                 for x in (x0d - 0.05, (x0d + x1d) / 2, x1d + 0.05)],
             f"odtokove stěrbiny ve spodni hrane {which}ch dveri (3 na dvere, typicke reseni); poloha odhad",
             "Ucpane odtoky: voda zustane ve dverich, rezne spodni hrana zevnitr a kapky se dostanou k "
             "motorku stahovani a zamku. Kontrola: drátem nebo slamkou propichnout zespodu.", mat=M_DRAIN)
    # door harness boots (front: A-pillar, renaultbook "protective boot"; rear: B-pillar)
    for which, xb in (("predni", DOOR_F0), ("zadni", RD0)):
        tube(f"Manzeta_svazku_dveri_{which}_{sd}", "Karoserie",
             [(xb + 0.02, s * (W(xb, 0.72) - 0.08), 0.72), (xb - 0.02, s * (W(xb, 0.72) - 0.05), 0.72),
              (xb - 0.07, s * (W(xb, 0.72) - 0.05), 0.72)], 0.014,
             f"gumova manzeta svazku mezi {'sloupkem A' if which == 'predni' else 'sloupkem B'} a dvermi, pod ni "
             "konektor svazku dveri (renaultbook: Protective boot / connector); vyska odhad",
             "Zalomene vodice v manzete (stovky otevreni): nejde okno, zrcatko, centralni zamek nebo "
             "reproduktor; po stazeni manzety hledat prasknuti izolace, konektor ocistit.",
             f"L2 {RB_DOOR}; poloha odhad", 1, mat=M_RUBBER)
    for which, outline in (("predni", DOOR_F + [DOOR_F[0]]), ("zadni", [(RD0, DOOR_BOT_R), (-2.20, DOOR_BOT_R)]
                                                             + DOOR_R[2:] + [DOOR_R[0]])):
        pts = [(x, s * (W(x, z) - 0.02), z) for x, z in resample([(a, b) for a, b in outline], 40)]
        tube(f"Tesneni_dveri_{which}_{sd}", "Karoserie", [tuple(p) for p in pts], 0.008,
             f"tesneni otvoru {which}ch dveri (pryzovy profil na prirube otvoru po obvodu dveri); prubeh podle "
             "obrysu dveri",
             "Ztvrdle nebo odtrzene tesneni: voda na koberec, piskani; u prahu se nejcasteji odlepi.",
             SRC_BP, 2, mat=M_RUBBER, smooth=False)

# --- Greenhouse: roof, pillars, roof bars ----------------------------------------------
part("Strecha", "Karoserie",
     lambda bm: sheet(bm, lambda u, v: Vector((-1.00 + (ROOF_END + 1.00) * u, (2 * v - 1) * 0.585,
                                               roof_z(-1.00 + (ROOF_END + 1.00) * u, (2 * v - 1) * 0.585))),
                      44, 14, (0, 0, -0.008)),
     "strecha kombi: predni hrana X -1.00 nad celnim sklem, nejvyssi bod Z 1.519 (prirucka: vyska bez nosicu) "
     "u X -1.7..-2.0, k pantum patych dveri X -3.075 / Z 1.46; profil = horni obrys bokorysu minus 31 mm "
     "(nosice 1550 - strecha 1519); spara ke spojleru patych dveri 5 mm (renaultbook)",
     "Netesna antena, okapova lista nebo srouby stresnich nosicu – voda na stropnici, po sloupcich "
     "k pojistkam a konektorum a do zavazadloveho prostoru.", SRC_HB + "; profil " + SRC_BP_GAP, 2)

A_PIL = [(-0.19, bonnet_z(-0.10) + 0.02)] + bp([(1220, 120), (1050, 41)]) + [(-1.165, 1.45)] + bp(
    [(1000, 62), (1180, 160)]) + [(-0.49, 0.995), (-0.30, 1.02)]
B_PIL = [(DOOR_B + 0.003, belt_z(DOOR_B)), (DOOR_B + 0.003, 1.46), (DOOR_B - 0.024, 1.46), (DOOR_B - 0.024, belt_z(DOOR_B))]
C_PIL = bp([(472, 197), (472, 50), (450, 55), (448, 185)])
QWIN = bp([(445, 186), (447, 64), (300, 62), (217, 150), (227, 178)])
D_PIL = bp([(250, 35), (300, 58), (215, 150), (225, 180), (172, 163), (60, 200), (170, 58)])
RAIL_SIDE = ([(x, roof_z(x, 0.585) + 0.002) for x in [-1.05 - 0.2 * k for k in range(11)]] + [(ROOF_END, 1.43)]
             + bp([(300, 58), (472, 48), (560, 41), (700, 40), (873, 43), (1000, 58)]))
for s, sd in SIDES:
    skin(f"Sloupek_A_{sd}", "Karoserie", A_PIL, s, WG, t=0.02,
         note="sloupek A podel bocni hrany celniho skla od paty X -0.19 / Z 1.06 (nad zadni casti predniho kola) "
              "ke strese X -1.04 / Z 1.47 (bokorys)",
         poruchy="Rez u paty sloupku pod tesnenim celniho skla; svazek do dveri prochazi manzetou mezi sloupkem "
                 "a dvermi – zalomene vodice.", source=SRC_BP, level=2)
    skin(f"Sloupek_B_{sd}", "Karoserie", B_PIL, s, WG, t=0.03,
         note="sloupek B mezi dvermi X -1.46 (bokorys: predni dvere konci px 882, zadni zacinaji px 873)",
         poruchy="Rez kolem pantu zadnich dveri.", source=SRC_BP, level=2)
    skin(f"Sloupek_C_{sd}", "Karoserie", C_PIL, s, WG, t=0.02,
         note="sloupek C kombi: uzky sloupek za zadnimi dvermi (X -2.49..-2.54) pred zadnim bocnim oknem (bokorys)",
         poruchy="Rez pod tesnenim dveri a bocniho okna.", source=SRC_BP, level=2)
    skin(f"Sloupek_D_{sd}", "Karoserie", D_PIL, s, WG, t=0.02,
         note="sloupek D kombi mezi zadnim bocnim oknem a patymi dvermi, sikmy (sklon patych dveri), pod nim "
              "zadni svitilna; zevnitr na nem plynova vzpera (bokorys)",
         poruchy="Rez pod tesnenim bocniho okna a patych dveri; voda stece dutinou sloupku k objimkam "
                 "zadni svitilny a do kufru.", source=SRC_BP, level=2)
    skin(f"Ram_strechy_{sd}", "Karoserie", RAIL_SIDE, s, WG, t=0.03,
         note="bocni ram strechy (okapovy ram) od sloupku A k pantum patych dveri nad ramecky dveri (spara "
              "dvere/strecha 17.5 mm, renaultbook)",
         poruchy="Netesny svar pod listou nebo u uchytu stresnich nosicu – voda na stropnici a do sloupku.",
         source=SRC_BP_GAP, level=2)

RAIL_Y, RAIL_R = 0.52, 0.016
for s, sd in SIDES:
    y = s * RAIL_Y
    pts = ([(-1.10, y, roof_z(-1.10, y) + 0.004)]
           + [(x, y, z - RAIL_R) for x, z in RAIL_PROFILE if -3.02 < x < -1.25]
           + [(-3.05, y, roof_z(-3.05, y) + 0.004)])
    rr = tube(f"Stresni_nosic_{sd}", "Karoserie", pts, RAIL_R,
              "podelny stresni nosic (ligna) od sloupku A ke spojleru, horni hrana Z 1.550 (prirucka: vyska "
              "s nosici); prubeh = horni obrys bokorysu; Y +-0.52 "
              "a patky odhad", "Uvolnene srouby patek nebo praskle tesneni pod patkou – voda na stropnici "
              "(mokry strop u zadnich sloupku); hvizdani ve vetru. Max. zatizeni nosicu 80 kg (prirucka).",
              SRC_HB + "; prubeh " + SRC_BP, 2, mat=M_BLACK)
    part(f"Patky_nosice_{sd}", "Karoserie",
         lambda bm, y=y: [add_box(bm, (x, y, roof_z(x, y) + 0.012), (0.09, 0.035, 0.024)) for x in (-1.16, -2.15, -3.00)],
         "patky stresniho nosice (predni, stredni, zadni) se srouby do strechy pod pryzovym tesnenim; pocet a "
         "poloha odhad", "Prasklé tesneni pod patkou = mokra stropnice.", mat=M_BLACK)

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


tg = part("Vyklopne_dvere", "Karoserie", tailgate,
          "pate (vyklopne) dvere: dva panty na zadni hrane strechy (X -3.09, Z 1.47), spojler nahore (spara ke "
          "strese 5 mm), sklo Z 1.06..1.42 sklonene cca 41 st., spodni cast svisla X -3.625 az k zatezove hrane "
          "(Z 0.606, spara k narazniku 6 mm), mezi svitilnami (spara 4 mm); profil podle bokorysu, spary "
          "renaultbook. Ve dverich: motorek zadniho sterace, zamek s tahlem, osvetleni SPZ, treti brzdove, "
          "vyhrivani skla - jejich konektory se rozpojuji pri sundani dveri (renaultbook). Otvory: 2 svitilny SPZ "
          "v horni stene prohlubne SPZ (Y +-0.14), treti brzdove v odtokove hrane spojleru (stred X -3.24, "
          "Z 1.445); svitilny patri InterierSvetla",
          "Netesne tesneni patych dveri nebo ucpane odtoky – voda v kufru a v jamce rezervy, kde je multiventil "
          "nadrze LPG. Svazek v pruchodce u pantu (sterac, vyhrivani skla, treti brzdove, SPZ, zamek) se "
          "otevíranim lame: nefunguje zadni sterac nebo vyhrivani, nesviti SPZ – ohnout pruchodku a hledat "
          "prerusene vodice. Slabe plynove vzpery: dvere samy padaji. Zamek: dvere nejdou otevrit.",
          SRC_BP_GAP + f"; obsah dveri {RB_GATE}", 3)
bool_with(tg, lambda bm: add_box(bm, (gate_x(0, 0.785), 0, (PLATE[1] + PLATE[2]) / 2),
                                 (0.10, 2 * PLATE[0], PLATE[2] - PLATE[1])))
# openings for the two plate lamps in the top wall of the plate recess and for the third brake light in
# the trailing edge of the spoiler (lamps = InterierSvetla, Osvetleni); cut on the separate pieces before
# merging, because the exact boolean on the whole open-sheet tailgate drops its lower panel
rec = part("_prohlubne_spz", "Karoserie", plate_recess)
bool_with(rec, lambda bm: [add_box(bm, (gate_x(y, PLATE[2]) + 0.012, y, PLATE[2]), (0.04, 0.05, 0.03))
                           for y in (0.14, -0.14)])
merge_into(tg, rec)
STOP3 = Vector((bp_x(175) + 0.025, 0.0, GLASS_TOP_Z + 0.022))
spl = part("_spojler", "Karoserie", lambda bm: add_prism(bm, SPOILER, -0.56, 0.56))
bool_with(spl, lambda bm: add_box(bm, STOP3, (0.05, 0.31, 0.03)))
merge_into(tg, spl)
part("Madlo_vyklopnych_dveri", "Karoserie",
     lambda bm: add_box(bm, (gate_x(0, 0.89) - 0.008, 0, 0.892), (0.02, 0.36, 0.035)),
     "madlo patych dveri nad prohlubni SPZ se spinacem/zamkem; zpusob odemykani NEOVEREN; odhad",
     "Vadny mikrospinac nebo zamek v madle, zkorodovany konektor – pate dvere nejdou otevrit; nouzove "
     "odjisteni zevnitr kufru.", mat=M_BLACK)
part("Zamek_vyklopnych_dveri", "Karoserie",
     lambda bm: (add_box(bm, (GATE_REAR + 0.04, 0, GATE_BOT + 0.04), (0.05, 0.10, 0.06)),
                 add_rod(bm, (GATE_REAR + 0.04, 0, GATE_BOT + 0.04), (GATE_REAR + 0.04, 0, 0.88), 0.003, 6),
                 add_box(bm, (GATE_REAR + 0.03, 0, SILL_TOP - 0.01), (0.03, 0.04, 0.02))),
     "zamek patych dveri dole uprostred (sroub zamku), tahlo k madlu (renaultbook: Tailgate release rod), "
     "protikus na zadnim cele; serizeni posunutim protikusu (srouby 3, po sundani obkladu zatezove hrany)",
     "Dvere nejdou otevrit: utrzene tahlo, vadny motorek centralu nebo zkorodovany konektor zamku.",
     f"L2 {RB_GATE} (zamek, tahlo, serizeni); poloha odhad", 2, mat=M_STEEL)
for s, sd in SIDES:
    part(f"Plynova_vzpera_{sd}", "Karoserie",
         lambda bm, s=s: (add_rod(bm, (-3.42, s * 0.61, 1.10), (-3.335, s * 0.575, 1.25), 0.011, 12),
                          add_rod(bm, (-3.335, s * 0.575, 1.25), (-3.25, s * 0.54, 1.38), 0.007, 12)),
         "plynova vzpera patych dveri (v zavrene poloze) mezi sloupkem D nad roletou kufru (dole) a bokem dveri "
         "(nahore); "
         "kulove cepy, sundava se odjistenim pojistky; poloha odhad",
         "Ztrata tlaku (stari, mraz): pate dvere nedrzi nahore a padaji – vymenit obe vzpery najednou.",
         f"L2 {RB_GATE} (pneumaticke vzpery); poloha odhad", 1, mat=M_STEEL)
part("Panty_vyklopnych_dveri", "Karoserie",
     lambda bm: [(add_box(bm, (HINGE_X, y, HINGE_Z), (0.06, 0.05, 0.015)),
                  [add_rod(bm, (HINGE_X + dx, y, HINGE_Z - 0.03), (HINGE_X + dx, y, HINGE_Z + 0.01), 0.004, 8)
                   for dx in (-0.015, 0.015)]) for y in (0.42, -0.42)],
     "dva panty patych dveri na zadni hrane strechy; ke strese matice 2 (pristup po castecnem stazeni "
     "stropnice), k dverim srouby 1 (renaultbook); Y +-0.42 odhad",
     "Rez a netesnost pod pantem (voda na stropnici vzadu); svazek v pruchodce u pantu se lame.",
     f"L2 {RB_GATE} (srouby 1, matice 2); poloha odhad", 2, mat=M_STEEL)
tube("Pruchodka_svazku_vyklopnych_dveri", "Karoserie",
     [(HINGE_X + 0.05, 0.30, HINGE_Z - 0.03), (HINGE_X - 0.02, 0.30, HINGE_Z + 0.01), (HINGE_X - 0.10, 0.30, 1.43)],
     0.012,
     "gumova pruchodka svazku a hadicky ostrikovace ze stropu do patych dveri vedle leveho pantu; poloha odhad",
     "Svazek se otevíranim lame: nefunguje zadni sterac, vyhrivani skla, SPZ, treti brzdove nebo zamek. "
     "Stahnout pruchodku a hledat prasknute vodice.", f"L2 {RB_GATE} (svazek dveri); poloha odhad", 1,
     mat=M_RUBBER)
tube("Tesneni_vyklopnych_dveri", "Karoserie",
     [(gate_x(y, z) + 0.03, y, z) for y, z in
      [(-0.50, SILL_TOP + 0.01), (0.0, SILL_TOP + 0.01), (0.50, SILL_TOP + 0.01), (0.60, 0.70), (0.61, 1.0),
       (0.56, 1.40), (0.30, 1.43), (-0.30, 1.43), (-0.56, 1.40), (-0.61, 1.0), (-0.60, 0.70),
       (-0.50, SILL_TOP + 0.01)]], 0.009,
     "tesneni otvoru patych dveri po obvodu (zatezova hrana, sloupky D, strecha); prubeh odhad podle dveri",
     "Ztvrdle nebo odtrzene tesneni: voda v kufru a v jamce s nadrzi LPG (multiventil). Kontrola: papir "
     "privreny dvermi musi jit ztuha vytahnout po celem obvodu.", SRC_EST, 1, mat=M_RUBBER, smooth=False)
part("Odtoky_vyklopnych_dveri", "Karoserie",
     lambda bm: [add_box(bm, (GATE_REAR + 0.02, y, GATE_BOT + 0.002), (0.012, 0.03, 0.006)) for y in (0.45, -0.45)],
     "odtokove sterbiny ve spodni hrane patych dveri; poloha odhad",
     "Ucpane: voda zustane ve dverich, rez spodni hrany, voda k motorku sterace a zamku.", mat=M_DRAIN)
part("Zadni_celo", "Karoserie",
     lambda bm: plan_band(bm, [(max(xr(y) + 0.07, GATE_REAR + 0.02), y) for y in [0.80 - 1.60 * k / 20 for k in range(21)]],
                          0.42, SILL_TOP - 0.005, 0.012, nu=20, nv=4),
     "zadni celo (panel za naraznikem pod zatezovou hranou) s protikusem zamku patych dveri; vyska odhad",
     "Rez za naraznikem (blato), netesnost tesneni patych dveri na zatezove hrane.")
part("Zatezova_hrana", "Karoserie",
     lambda bm: add_plate(bm, [(GATE_REAR - 0.005, 0.60, SILL_TOP - 0.004), (GATE_REAR - 0.005, -0.60, SILL_TOP - 0.004),
                               (GATE_REAR + 0.10, -0.60, BOOT_Z + 0.06), (GATE_REAR + 0.10, 0.60, BOOT_Z + 0.06)],
                          0.004, (0, 0, 1)),
     "plastovy oblozeni zatezove hrany kufru, horni hrana Z 0.600 (vyska zatezove hrany 600 mm, cars-data); "
     "pod nim srouby protikusu zamku patych dveri",
     "Ulomene spony; pod obkladem se drzi voda z tesneni patych dveri.", f"L2 {CARSDATA} (Boot sill height 600)",
     2, mat=M_BLACK)

FB_PLAN = ([(0.38, HW - 0.01)] + [(xf(y) - 0.002, y) for y in
           [HW - 0.02 - (2 * HW - 0.04) * k / 24 for k in range(25)]] + [(0.38, -HW + 0.01)])
FB_BOT, FB_TOP = bp_z(537), bp_z(352)     # 0.212 / 0.680
fb = part("Naraznik_predni", "Karoserie",
          lambda bm: plan_band(bm, FB_PLAN, FB_BOT, FB_TOP, 0.006,
                               bulge=lambda z: -0.05 * ((z - 0.45) / 0.26) ** 2, nu=48, nv=12),
          "plastovy predni naraznik obtaceny k podbehu (X 0.38); nejprednejsi bod X 0.818 (prirucka), spodek "
          "Z 0.21, horni hrana pod svetlomety Z 0.68 (bokorys); kulate otvory mlhovek (stred Y +-0.66, Z 0.31, "
          "r 50 mm - mlhovky InterierSvetla, jen vybava Laureate) a dolni vstup vzduchu",
          "Praskle uchyty a utrzeny spodni spoiler (obrubniky); za naraznikem mlhovky s konektory vystavenymi "
          "vode a soli.", SRC_HB + "; vyska " + SRC_BP, 2)
cut_arch(fb, 0.0)
bool_with(fb, lambda bm: (add_box(bm, (FX, 0, 0.40), (0.20, 0.80, 0.16)),
                          [add_rod(bm, (xf(s * 0.66) + 0.06, s * 0.66, 0.31), (xf(s * 0.66) - 0.16, s * 0.66, 0.31), 0.05, 24)
                           for s in (1, -1)]))
RB_PLAN = ([(-3.02, HW - 0.01)] + [(xr(y) + 0.002, y) for y in
           [HW - 0.02 - (2 * HW - 0.04) * k / 24 for k in range(25)]] + [(-3.02, -HW + 0.01)])
rb = part("Naraznik_zadni", "Karoserie",
          lambda bm: plan_band(bm, RB_PLAN, lambda p: bp_z(484) if p.x < -3.30 else bp_z(484) - 0.03,
                               lambda p: SILL_TOP + 0.055 * min(1.0, abs(p.y) / HW) ** 2,
                               0.006, bulge=lambda z: -0.04 * ((z - 0.47) / 0.20) ** 2, nu=48, nv=12),
          "plastovy zadni naraznik obtaceny k podbehum; nejzadnejsi bod X -3.676 (prirucka 2634 + 1042); horni "
          "hrana = zatezova hrana Z 0.600 uprostred (cars-data), v rozich 0.655, spodek Z 0.35 (bokorys); spara "
          "k patym dverim 6 mm (renaultbook)",
          "Praskle uchyty; za naraznikem se drzi blato a rezavi zadni celo a podlaha kufru.",
          SRC_HB + f"; vysky {SRC_BP_GAP}; {CARSDATA}", 2)
cut_arch(rb, REAR_AXLE)
part("Mrizka_chladice", "Karoserie",
     lambda bm: plan_band(bm, [(xf(y) - 0.04, y) for y in [0.37 - 0.74 * k / 10 for k in range(11)]],
                          FB_TOP + 0.005, bonnet_z(xf(0.0) - 0.04) - 0.02, 0.02, nu=10, nv=3),
     "mrizka chladice mezi svetlomety nad naraznikem Z 0.685..0.86, spara 19 mm ke kapote, 2.5 mm ke svetlometum "
     "(renaultbook)", source=SRC_BP_GAP, level=2, mat=M_BLACK)

MIRROR = bp([(1215, 192)])[0]
for s, sd in SIDES:
    def mirror(bm, s=s):
        add_box(bm, (MIRROR[0] - 0.02, s * (MIRROR_HW - 0.07), MIRROR[1]), (0.11, 0.14, 0.13), rot_z=s * 8)
        add_box(bm, (MIRROR[0] + 0.03, s * (HW - 0.03), MIRROR[1] - 0.04), (0.08, 0.10, 0.05))
    part(f"Zrcatko_{sd}", "Karoserie", mirror,
         "vnejsi zrcatko na predním rohu dveri (bokorys px 1180..1250, X -0.72..-0.54, Z 1.0..1.17); vnejsi okraj "
         "Y +-0.997 (prirucka: sirka se zrcatky 1994); 3 srouby zevnitr pod krytkou rohu dveri",
         "Vadny motorek nebo konektor elektrickeho nastaveni (vlhkost), praskle skličko, nefunkcni vyhrivani.",
         SRC_HB + "; poloha " + SRC_BP, 2, mat=M_BLACK)
FLAP = (-3.015, -2.885, 0.72, 0.84)
for nm in ("Bocnice_zadni_P",):
    bool_with(bpy.data.objects[nm], lambda bm: add_box(bm, ((FLAP[0] + FLAP[1]) / 2, -0.84, (FLAP[2] + FLAP[3]) / 2),
                                                       (FLAP[1] - FLAP[0] - 0.01, 0.10, FLAP[3] - FLAP[2] - 0.01)))
bool_with(bpy.data.objects["Podbeh_zadni_vnitrni_P"], lambda bm: add_box(bm, (-2.99, -0.73, 0.62), (0.17, 0.26, 0.30)))
bowl = part("Miska_plniciho_hrdla", "Karoserie",
     lambda bm: (add_box(bm, ((FLAP[0] + FLAP[1]) / 2, -0.802, (FLAP[2] + FLAP[3]) / 2), (0.12, 0.004, 0.11)),
                 *[add_box(bm, (x, -0.834, (FLAP[2] + FLAP[3]) / 2), (0.004, 0.064, 0.11)) for x in (FLAP[0] + 0.005, FLAP[1] - 0.005)],
                 *[add_box(bm, ((FLAP[0] + FLAP[1]) / 2, -0.834, z), (0.12, 0.064, 0.004)) for z in (FLAP[2] + 0.005, FLAP[3] - 0.005)]),
     "miska plniciho hrdla za dvirky nadrze (vpravo vzadu) - v ni hrdlo benzinu a plnici ventil LPG "
     "(PalivoLPG); zadni stena Y -0.80 s otvory pro hrdlo a plnici vedeni LPG, odtok z misky dole; hloubka odhad",
     "Rez misky a ucpany odtok misky (voda stoji u hrdla a plniciho ventilu LPG); netesne tesneni hrdla.",
     mat=M_DRAIN)
# back-wall holes: petrol filler neck with its vent (Palivo_Sani) and the LPG filler line (PalivoLPG)
bool_with(bowl, lambda bm: (add_box(bm, (-3.00, -0.80, 0.775), (0.07, 0.06, 0.07)),
                            add_rod(bm, (-2.925, -0.77, 0.768), (-2.925, -0.83, 0.768), 0.016, 12)))
part("Dvirka_nadrze", "Karoserie",
     lambda bm: add_plate(bm, [(-2.885, -W(-2.885, 0.72) - 0.001, 0.72), (-3.015, -W(-3.015, 0.72) - 0.001, 0.72),
                               (-3.015, -W(-3.015, 0.84) - 0.001, 0.84), (-2.885, -W(-2.885, 0.84) - 0.001, 0.84)],
                          0.004, (0, -1, 0)),
     "dvirka nadrze vpravo vzadu (spara 3.5 mm, renaultbook), lanko odjisteni (renaultbook); pod nimi benzinove "
     "hrdlo i plnici ventil LPG (PalivoLPG); poloha drzena podle plniciho hrdla",
     "Zasekla dvirka nebo lanko odjisteni; rez v misce hrdla; netesny plnici ventil LPG = zapach plynu po "
     "tankovani.", f"L2 spara {GAPS_URL}; poloha podle Plnici_trubka_benzin (PalivoLPG)", 2)

# =============================================================================
# SKLA
# =============================================================================
GT = 0.005


def glass_sheet(name, f, note, poruchy="", nu=12, nv=12, source=SRC_EST, level=1):
    return part(name, "Skla", lambda bm: sheet(bm, f, nu, nv, (0, 0, -GT)), note, poruchy, source, level)


WS_BOT = (-0.215, 1.040)        # centre of the bottom edge (on the cowl, behind the plenum grille)
WS_TOP = (-1.005, 1.450)        # centre of the top edge (roof header)


def windscreen(u, v):
    hw = 0.70 + (0.595 - 0.70) * u
    y = (2 * v - 1) * hw
    x = WS_BOT[0] + (WS_TOP[0] - WS_BOT[0]) * u - 0.04 * (y / 0.70) ** 2
    z = WS_BOT[1] + (WS_TOP[1] - WS_BOT[1]) * u + 0.02 * (y / 0.70) ** 2 * (1 - u) - 0.02 * (y / 0.70) ** 2 * u
    return Vector((x, y, z))


glass_sheet("Sklo_celni", windscreen,
            "celni sklo vlepene, prohnute; spodni hrana X -0.215 / Z 1.04 na vodnim kanalu, horni X -1.005 / Z 1.45; "
            "sklon cca 27 st. od vodorovne; boky podle sloupku A z bokorysu (pata X -0.19, vrch X -1.04)",
            "Netesne lepeni skla (po vymene nebo rezavy ram): voda stece za palubni desku na pojistky a konektory "
            "a na koberec; prasklina od kaminku se siri.", nu=16, nv=16, source=SRC_BP, level=2)


def rear_glass(u, v):
    z = GLASS_BOT_Z + 0.01 + (GLASS_TOP_Z - GLASS_BOT_Z - 0.02) * u
    y = (2 * v - 1) * (GLASS_HW + 0.01)
    return Vector((gate_x(y, z) + 0.003, y, z))


glass_sheet("Sklo_zadni", rear_glass,
            "zadni sklo ve vyklopnych dverich s vyhrivanim, Z 1.07..1.41, sklonene cca 41 st. (bokorys)",
            "Prerusene topne vlakno nebo uvolneny konektor na okraji skla (vodice jdou pruchodkou u pantu patych "
            "dveri); netesne lepeni = voda v kufru.", source=SRC_BP, level=2)
WIN_F = [(-0.54, 1.00), (-0.72, 1.15)] + bp([(1000, 74)]) + [(DOOR_B + 0.025, 1.42), (DOOR_B + 0.025, belt_z(DOOR_B))]
WIN_R = [(RD0 - 0.05, belt_z(RD0 - 0.05)), (RD0 - 0.05, 1.432)] + bp([(505, 55), (505, 195)])
for s, sd in SIDES:
    for which, win in (("predni", WIN_F), ("zadni", WIN_R)):
        skin(f"Sklo_dveri_{which}_{sd}", "Skla", win, s, WG, out=0.002, t=GT,
             note=f"stahovaci sklo {which}ch dveri na plose s tumblehome; obrys podle bokorysu",
             poruchy="Sklo drhne, pada nebo jde pomalu: voditka, lanko stahovacky, motorek a jeho konektor.",
             source=SRC_BP, level=2)
    skin(f"Sklo_bocni_zadni_{sd}", "Skla", QWIN, s, WG, out=0.002, t=GT,
         note="pevne zadni bocni okno kombi za sloupkem C (lepene), zadni hrana sikma; obrys podle bokorysu",
         poruchy="Netesne lepeni nebo tesneni – voda za oblozenim kufru, stece k zadni svitilne a do jamky rezervy.",
         source=SRC_BP, level=2)

# Wipers: blades parked along the bottom of the windscreen (lengths sourced), pivots in the plenum grille
PIV = {"ridic": Vector((-0.175, 0.62, 1.035)), "spolujezdec": Vector((-0.175, 0.02, 1.035))}
BLADES = {"ridic": ("Stirka_ridic", 0.56), "spolujezdec": ("Stirka_spolujezdec", 0.51)}
for nm, (bname, ln) in BLADES.items():
    p0 = windscreen(0.07, 0.5)
    y_end = PIV[nm].y - 0.06
    part(bname, "Skla", lambda bm, y_end=y_end, ln=ln, p0=p0: add_box(
        bm, (p0.x - 0.004, y_end - ln / 2, p0.z + 0.014), (0.016, ln, 0.012)),
         f"lista sterace {'ridice 560 mm (22 palcu)' if nm == 'ridic' else 'spolujezdce 510 mm (20 palcu)'} "
         "v parkovaci poloze u spodni hrany skla; smer parkovani odhad",
         "Opotrebena guma – smouhy; zablokovane rameno nebo rezavy kloub tahel pod mrizkou kanalu.",
         SRC_WIPER, 2, mat=M_BLACK)
    part(f"Rameno_sterace_{nm}", "Skla",
         lambda bm, nm=nm, y_end=y_end, ln=ln, p0=p0: (
             add_rod(bm, PIV[nm] - Vector((0, 0, 0.03)), PIV[nm] + Vector((0, 0, 0.015)), 0.015),
             add_rod(bm, PIV[nm] + Vector((-0.005, 0, 0.01)), (p0.x - 0.01, y_end - ln / 2, p0.z + 0.03), 0.006)),
         "rameno sterace s osou v mrizce vodniho kanalu (matice osy pod krytkou); poloha odhad",
         "Netesna pruchodka osy sterace mrizkou – voda do kanalu; uvolnena matice ramene (rameno prokluzuje).",
         mat=M_BLACK)
MOTOR = Vector((-0.20, 0.30, PLEN_FLOOR + 0.045))
part("Motorek_steracu_predni", "Skla",
     lambda bm: (add_rod(bm, MOTOR - Vector((0, 0, 0.03)), MOTOR + Vector((0, 0, 0.03)), 0.04, 20),
                 add_rod(bm, MOTOR + Vector((0, 0.04, 0)), MOTOR + Vector((0, 0.13, 0)), 0.03, 16),
                 add_box(bm, MOTOR + Vector((0.03, 0.14, -0.02)), (0.03, 0.03, 0.025))),
     "motorek prednich steracu s prevodovkou a konektorem ve vodnim kanalu pod mrizkou; strana a poloha odhad",
     "Steraci nejedou nebo nestoji v parkovaci poloze: voda v kanalu zalije motorek a konektor (ucpane "
     "odtoky), zarezle klouby tahel pretizi motorek, pojistka steracu.", mat=M_STEEL)
part("Tahla_steracu", "Skla",
     lambda bm: (add_rod(bm, MOTOR + Vector((0.0, 0, 0.035)), PIV["ridic"] - Vector((0, 0, 0.04)), 0.006, 8),
                 add_rod(bm, MOTOR + Vector((0.0, 0, 0.035)), PIV["spolujezdec"] - Vector((0, 0, 0.04)), 0.006, 8),
                 add_rod(bm, PIV["ridic"] - Vector((0, 0, 0.045)), PIV["spolujezdec"] - Vector((0, 0, 0.045)), 0.010, 8)),
     "tahla steracu z motorku k osam a nosna trubka mezi osami (pod mrizkou kanalu); odhad",
     "Vypadly kulovy cep tahla: steraci se zastavi v pulce skla. Rez kloubu = pomale, trhave sterani.", mat=M_STEEL)
RW_PIVOT = Vector((gate_x(0, GLASS_BOT_Z - 0.025) - 0.006, 0.0, GLASS_BOT_Z - 0.025))
part("Stirka_zadni", "Skla",
     lambda bm: add_box(bm, (gate_x(0.16, GLASS_BOT_Z + 0.03) - 0.012, -0.165, GLASS_BOT_Z + 0.03), (0.012, 0.29, 0.012)),
     "lista zadniho sterace 290 mm (Bosch H840 pro Logan MCV II) v parkovaci poloze podel spodni hrany zadniho "
     "skla; poloha odhad", "Opotrebena guma – smouhy; zamrzla lista pretizi motorek.", SRC_RWIPER, 2, mat=M_BLACK)
part("Rameno_sterace_zadni", "Skla",
     lambda bm: (add_rod(bm, RW_PIVOT, RW_PIVOT + Vector((-0.025, 0, 0)), 0.012),
                 add_rod(bm, RW_PIVOT + Vector((-0.02, 0, 0)),
                         Vector((gate_x(0.30, GLASS_BOT_Z + 0.03) - 0.02, -0.31, GLASS_BOT_Z + 0.03)), 0.006)),
     "rameno zadniho sterace s osou ve vyklopnych dverich pod sklem; poloha odhad",
     "Netesna pruchodka osy – voda do patych dveri k motorku; uvolnena matice ramene.", mat=M_BLACK)
part("Motorek_sterace_zadniho", "Skla",
     lambda bm: add_box(bm, (RW_PIVOT.x + 0.06, 0.04, RW_PIVOT.z - 0.03), (0.07, 0.14, 0.08)),
     "motorek zadniho sterace uvnitr patych dveri pod oblozenim, konektor se rozpojuje pri sundani dveri "
     "(renaultbook); poloha odhad",
     "Nestira: preruseny vodic ve svazku u pantu patych dveri, zkorodovany konektor nebo zadrena osa (voda "
     "pruchodkou osy); pojistka steracu.", f"L2 {RB_GATE} (motorek a jeho konektor ve dverich); poloha odhad", 1,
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
c.save(os.path.join(ROOT, "parts", "KaroserieSkla_L3.blend"))
levels = {}
for o in bpy.data.objects:
    if o.get("system"):
        levels.setdefault(o["system"], {}).setdefault(o["level"], 0)
        levels[o["system"]][o["level"]] += 1
print("KaroserieSkla_L3 OK", {n: len(cols[n].objects) for n in GROUP}, levels)

if "--no-render" not in sys.argv:
    R = lambda n: os.path.join(ROOT, "renders", n)  # noqa: E731
    c.preview(R("KaroserieSkla_L3.png"))
    c.preview(R("KaroserieSkla_L3_bok.png"), view=(0.0, -1.0, 0.0))
    c.preview(R("KaroserieSkla_L3_zadek_34.png"), view=(-1.0, -0.9, 0.35))
    c.preview(R("KaroserieSkla_L3_predek.png"), view=(1.0, 0.35, 0.3))
    c.preview(R("KaroserieSkla_L3_shora.png"), view=(0.0, -0.001, 1.0), distance=3.0)
    c.preview(R("KaroserieSkla_L3_spodek.png"), view=(0.35, -0.45, -1.0))
    closeup(R("KaroserieSkla_L3_torpedo.png"), (-0.25, 0.1, 0.92), 1.6, (0.8, -0.6, 1.0),
            hide_objs=["Kapota", "Mrizka_torpeda", "Sklo_celni", "Blatnik_predni_P", "Lem_blatniku_P"])
    closeup(R("KaroserieSkla_L3_prepazka.png"), (-0.58, 0.15, 0.70), 1.5, (1.0, -0.25, 0.45),
            hide_objs=["Kapota", "Mrizka_torpeda", "Sklo_celni", "Blatnik_predni_P", "Lem_blatniku_P",
                       "Vnitrni_blatnik_P", "Vez_tlumice_predni_P", "Predni_celo", "Naraznik_predni",
                       "Torpedo_vodni_kanal", "Tesneni_kapoty", "Motorek_steracu_predni", "Tahla_steracu"])
    closeup(R("KaroserieSkla_L3_dvere.png"), (-1.45, -0.85, 0.75), 2.2, (0.1, -1.0, 0.15),
            hide_objs=["Dvere_predni_P", "Dvere_zadni_P", "Sklo_dveri_predni_P", "Sklo_dveri_zadni_P"])
    closeup(R("KaroserieSkla_L3_kufr.png"), (-3.15, 0.0, 0.70), 3.0, (-0.9, -0.6, 1.1),
            hide=("Skla",), hide_objs=["Vyklopne_dvere", "Strecha", "Stresni_nosic_L", "Stresni_nosic_P",
                                       "Ram_strechy_P", "Sloupek_D_P", "Bocnice_zadni_P", "Naraznik_zadni",
                                       "Zadni_celo", "Patky_nosice_P", "Tesneni_vyklopnych_dveri"])
