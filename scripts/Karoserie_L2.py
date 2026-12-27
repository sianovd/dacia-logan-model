"""Level 2: body, glass, lighting and interior of the Dacia Logan MCV II estate (K52), refined.

Systems built here: Karoserie, Skla, Osvetleni, Interier (common.GROUPS["Karoserie"]).
Object names are the same as in Karoserie_L1.py so references and assemble.py keep working.

Run:  blender -b --factory-startup --python scripts/Karoserie_L2.py
Out:  parts/Karoserie_L2.blend, renders/Karoserie_L2*.png

Sources (every value with its URL in reference/Karoserie.csv):
- Dacia handbook Sandero/Logan/Logan MCV (NU 993-8, FR), "Dimensions (3/3)" p. 6.8, Logan MCV:
  front overhang 0.818, wheelbase 2.634, rear overhang 1.042, length 4.494, width with mirrors
  1.994, height 1.519 without roof bars / 1.550 with roof bars (empty), track 1.497 / 1.486;
  driving-position legend (LPG control between handbrake and gear lever, fuse flap, bonnet release).
- auto-data.net Logan II MCV 1.2 75hp: length 4492, width 1733, width with mirrors 1994,
  height 1550 (with rails), overhangs 813 / 1046, boot 573 l.
- klavkarr.com: OBD socket of the Logan 2 (2012-2016) at the bottom of the glove box,
  passenger side, behind a cover.
- wiperblades.co.uk: front wiper blades 560 mm (driver) and 510 mm (passenger);
  halfords.ie Bosch H840: rear blade 290 mm, listed for Logan MCV II [K8] 03.13->.
The body shape (beltline, door cuts, glass outlines, pillar positions, tailgate, lamps) has no
drawing: it is an estimate of the Logan MCV II silhouette from photos, fitted to those
dimensions, so those parts stay level 1 and say so.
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
SRC = "L1 odhad tvaru Logan MCV II (kombi) podle fotografii, napasovany na rozmery z prirucky Dacia (reference/Karoserie.csv)"
SRC2 = f"L2 prirucka Dacia Sandero/Logan/Logan MCV NU 993-8, Dimensions (3/3) s. 6.8, Logan MCV ({HANDBOOK}); viz reference/Karoserie.csv"
SRC_AD = "L2 https://www.auto-data.net/en/dacia-logan-ii-mcv-1.2-75hp-18335 (sirka 1733, se zrcatky 1994)"
SRC_OBD = "L2 https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1 (dno odkladaci schranky, strana spolujezdce)"
SRC_LPG = f"L2 prirucka Dacia NU 993-8, Poste de conduite: 26 Commande GPL mezi 25 Frein a main a 27 Levier ({HANDBOOK})"
SRC_WIPER = "L2 https://www.wiperblades.co.uk/collections/dacia-logan-2012-to-2015-windscreen-wiper-blades (560 / 510 mm)"
SRC_RWIPER = ("L2 https://www.halfords.ie/motoring/wiper-blades/bosch-h840-wiper-blade---single-238183.html "
              "(Bosch H840 290 mm, Logan MCV II [K8] 03.13-02.15 a 03.15->)")
SRC_ROOF = (f"L2 prirucka Dacia NU 993-8 s. 6.8, Logan MCV: vyska 1,519 bez stresnich nosicu, 1,550 s nosici "
            f"({HANDBOOK})")
SIDES = ((1, "L"), (-1, "P"))   # L = +Y (strana ridice, LHD), P = -Y

c.reset_scene()
GROUP = ("Karoserie", "Skla", "Osvetleni", "Interier")
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}

# --- Main dimensions (handbook) -------------------------------------------------
FX = c.FRONT_OVERHANG                           # 0.818 (handbook p. 6.8)
RX = -(c.WHEELBASE + c.REAR_OVERHANG)           # rear end -3.676 (handbook rear overhang 1.042)
HW = c.WIDTH / 2                                # body half-width without mirrors (auto-data 1733)
MIRROR_HW = 1.994 / 2                           # half-width over mirrors (handbook)
ROOF_TOP = c.HEIGHT                             # 1.519 roof without bars (handbook)
RAIL_TOP = c.HEIGHT_RAILS                       # 1.550 over the roof bars (handbook)
WELL = (-3.20, 0.0)                             # spare-wheel well centre (ROZHRANI.md)
REAR_AXLE = -c.WHEELBASE
ARCH_R = 0.375                  # wheel-arch cut radius round the 0.311 m tyre (estimate)
FIREWALL_X = -0.58              # ROZHRANI.md
SHELL = 0.004                   # panel thickness for display (real steel ~0.7 mm)
FLOOR_BOT = 0.220               # floor pan underside (estimate); ground clearance 155 (auto-data) is to the exhaust


# --- Body surfaces --------------------------------------------------------------
def W(x, z):
    """Half-width of the lower body side at (x, z): 0.8665 at the shoulder (z 0.72), tucked
    in towards the sill; rounded in plan into the nose (front face line xf) and the tail (xr)."""
    w = HW - 0.30 * (z - 0.72) ** 2
    if x > FX - 0.24:
        w = min(w, HW * math.sqrt(max(0.0, (FX - x) / 0.24)))
    if x < RX + 0.20:
        w = min(w, HW * math.sqrt(max(0.0, (x - RX) / 0.20)))
    return w


def xf(y):
    """Plan line of the front face (bumper nose, headlamps): FX in the middle, 0.24 back at the corner."""
    return FX - 0.24 * min(1.0, abs(y) / HW) ** 2


def xr(y):
    """Plan line of the rear face."""
    return RX + 0.20 * min(1.0, abs(y) / HW) ** 2


def WG(x, z):
    """Half-width of the greenhouse surface above the beltline (tumblehome): 0.80 at z 0.98,
    0.60 at the roof; narrower at the A-pillar base and a little at the D-pillars (estate: the
    greenhouse runs full width to the tailgate)."""
    w = 0.80 - 0.42 * (z - 0.98)
    if x > -0.90:
        w -= 0.05 * min(1.0, (x + 0.90) / 0.25)
    if x < -3.20:
        w -= 0.03 * min(1.0, (-3.20 - x) / 0.25)
    return w


# Estate roof: peak 1.519 behind the windscreen, nearly flat, slight drop to the tailgate hinge.
ROOF_END = -3.46
ROOF = [(-1.48, 1.468), (-1.75, 1.505), (-2.05, ROOF_TOP), (-2.60, 1.516), (-3.10, 1.506), (-3.38, 1.492),
        (ROOF_END, 1.480)]


def interp(pts, x):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if x1 <= x <= x0:
            return z0 + (z1 - z0) * (x0 - x) / (x0 - x1)
    return pts[0][1] if x > pts[0][0] else pts[-1][1]


def roof_z(x, y=0.0):
    return interp(ROOF, x) - 0.035 * (y / 0.62) ** 2


# --- bmesh building blocks ---------------------------------------------------------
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


def add_box(bm, center, size, tilt_deg=0.0):
    m = (Matrix.Translation(center) @ Matrix.Rotation(math.radians(tilt_deg), 4, "Y")
         @ Matrix.Diagonal((*size, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_rod(bm, p0, p1, r, segments=16, r2=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    m = Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r,
                          radius2=r if r2 is None else r2, depth=d.length, matrix=m)


def add_torus(bm, centre, normal, R, r, seg=40, seg2=10):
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


def add_grid(bm, outer, inner):
    """Closed thin shell from two matching grids of points (outer skin, inner skin)."""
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
    """Surface f(u, v) -> Vector, u, v in 0..1, thickened by the constant vector off."""
    outer = [[f(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
    add_grid(bm, outer, [[p + Vector(off) for p in row] for row in outer])


def side_patch(bm, x0, x1, z0, z1, s, wf, out=0.0, t=SHELL, nu=50, nv=24):
    """Rectangle x0..x1 x z0..z1 (side view) lying on y = s * (wf(x, z) + out); trimmed later."""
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
    """Band along a plan polyline (x, y) spanning z0..z1, pushed out (away from the car centre)
    by bulge(z); t = thickness inwards."""
    P = resample(plan, nu + 1)
    normals = []
    for i in range(nu + 1):
        a, b = P[max(0, i - 1)], P[min(nu, i + 1)]
        tng = (b - a).normalized()
        nrm = Vector((tng.y, -tng.x))
        if nrm.dot(P[i] - Vector(BODY_CENTRE)) < 0:     # always point away from the car centre
            nrm = -nrm
        normals.append(nrm)
    outer, inner = [], []
    for i in range(nu + 1):
        o_row, i_row = [], []
        for j in range(nv + 1):
            z = z0 + (z1 - z0) * j / nv
            q = P[i] + normals[i] * bulge(z)
            o_row.append(Vector((q.x, q.y, z)))
            i_row.append(Vector((q.x - normals[i].x * t, q.y - normals[i].y * t, z)))
        outer.append(o_row)
        inner.append(i_row)
    add_grid(bm, outer, inner)


def make(name, bm, system, note="", poruchy="", source=SRC, level=1):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mats[system])
    c.tag(obj, system, level, source, note, poruchy)
    return obj


def part(name, system, builder, note="", poruchy="", source=SRC, level=1):
    bm = bmesh.new()
    builder(bm)
    return make(name, bm, system, note, poruchy, source, level)


def bool_with(obj, builder, op="DIFFERENCE"):
    bm = bmesh.new()
    builder(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("_rez")
    bm.to_mesh(me)
    bm.free()
    tool = bpy.data.objects.new("_rez", me)
    cols["Karoserie"].objects.link(tool)
    mod = obj.modifiers.new("Bool", "BOOLEAN")
    mod.object = tool
    mod.operation = op
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool)
    bpy.data.meshes.remove(me)


def trim(obj, outline_xz, s):
    """Keep only the part of obj inside the side-view outline (extruded across one side)."""
    bool_with(obj, lambda bm: add_prism(bm, outline_xz, *sorted((s * 0.10, s * 1.20))), "INTERSECT")


def cut_arch(obj, x, r=ARCH_R):
    bool_with(obj, lambda bm: add_rod(bm, (x, -1.3, c.WHEEL_RADIUS), (x, 1.3, c.WHEEL_RADIUS), r, 64))


def skin(name, system, outline, s, wf, out=0.0, t=SHELL, note="", poruchy="", source=SRC, level=1):
    """Panel on a body surface, cut to a side-view outline."""
    xs, zs = [p[0] for p in outline], [p[1] for p in outline]
    obj = part(name, system, lambda bm: side_patch(bm, min(xs) - 0.01, max(xs) + 0.01, min(zs) - 0.01,
                                                     max(zs) + 0.01, s, wf, out, t),
               note, poruchy, source, level)
    trim(obj, outline, s)
    return obj


def tilted_box(name, system, center, size, tilt_deg, note="", poruchy="", bevel=0.0, source=SRC, level=1):
    obj = c.box(name, (0, 0, 0), size, cols[system], mats[system], bevel=bevel)
    obj.location = center
    obj.rotation_euler = (0, math.radians(tilt_deg), 0)
    c.tag(obj, system, level, source, note, poruchy)
    return obj


WATER = ("Kudy teče voda k elektrice: ucpané odtoky vodního kanálu pod čelním sklem (voda přeteče "
         "do sání topení a k pojistkám a konektorům pod palubní deskou), netěsné lepení čelního skla, "
         "těsnění dveří a protržená fólie pod čalouněním dveří (voda na koberci, pod ním svazky a konektory).")

# =============================================================================
# KAROSERIE - skeleton (floor, tunnel, firewall, plenum, side members, towers)
# =============================================================================
FLOOR_TOP = FLOOR_BOT + 0.02
STEP_X = -1.80          # heel kick under the rear seat; petrol tank (Pohon_L1, X -1.82..-2.38) behind it
RAISED = 0.445          # underside of the raised floor over the tank and the axle
TUN_HW, TUN_TOP = 0.15, 0.40

part("Podlaha_predni", "Karoserie",
     lambda bm: [add_box(bm, ((-0.80 + STEP_X) / 2, s * (TUN_HW + 0.80) / 2, FLOOR_BOT + 0.01),
                         (-0.80 - STEP_X, 0.80 - TUN_HW, 0.02)) for s in (1, -1)],
     f"predni podlaha od paty prepazky (X -0.80) po schod pod zadni lavici (X {STEP_X}); spodek Z 0.22 (odhad; "
     "svetla vyska 155 mm podle auto-data se meri k nejnizsimu bodu, tj. k vyfuku); uprostred vyrez pro tunel",
     "Rez pod koberci u prahů a kolem gumových zátek; mokrý koberec = zatéká. " + WATER)


def rear_floor(bm):
    add_box(bm, (STEP_X - 0.008, 0, (FLOOR_TOP + RAISED + 0.02) / 2), (0.016, 1.58, RAISED + 0.02 - FLOOR_TOP))
    # full width in front of the rear wheels, narrower between them (tyres Podvozek_L2 Y +-0.646 from X -2.323)
    add_box(bm, ((STEP_X - 2.30) / 2, 0, RAISED + 0.01), (STEP_X + 2.30, 1.58, 0.02))
    add_box(bm, (-2.50, 0, RAISED + 0.01), (0.40, 2 * 0.625, 0.02))



RF = part("Podlaha_zadni", "Karoserie", rear_floor,
     f"schod X {STEP_X} a zvysena podlaha pod zadni lavici (spodni strana Z {RAISED}) nad palivovou "
     "nadrzi (Pohon) a nad zadni napravou, mezi koly zuzena na Y +-0.625, nad zadnimi pruzinami kopule "
     "(horni sedla pruzin z Podvozek_L2); misto pro nadrz pod ni X -1.80..-2.45 (pred kopulemi pruzin)",
     "Rez kolem uchycení nádrže a průchodek lan ruční brzdy.")
# spring pockets hollow, holes for the rear shock top mounts (Podvozek_L2 Tlumic_zadni, X -2.694, Y +-0.5875)
SHOCK_HOLES = lambda bm: [add_rod(bm, (-2.694, s * 0.5875, 0.40), (-2.694, s * 0.5875, 0.62), 0.045, 16) for s in (1, -1)]  # noqa: E731
bool_with(RF, lambda bm: [add_rod(bm, (-2.585, s * 0.50, RAISED - 0.02), (-2.585, s * 0.50, 0.585), 0.07, 24)
                          for s in (1, -1)])
bool_with(RF, SHOCK_HOLES)


def merge_into(target, obj):
    """Append obj's mesh to target and delete obj."""
    bm = bmesh.new()
    bm.from_mesh(target.data)
    bm.from_mesh(obj.data)
    bm.to_mesh(target.data)
    bm.free()
    me = obj.data
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(me)


for s in (1, -1):   # pockets over the rear spring tops (Podvozek_L2 Horni_sedlo_pruziny_zadni, top Z 0.575)
    dome = part("_kopule", "Karoserie", lambda bm, s=s: add_rod(bm, (-2.585, s * 0.50, RAISED), (-2.585, s * 0.50, 0.60), 0.08, 24))
    bool_with(dome, lambda bm, s=s: add_rod(bm, (-2.585, s * 0.50, RAISED - 0.02), (-2.585, s * 0.50, 0.585), 0.07, 24))
    merge_into(RF, dome)


def boot_floor(bm):
    # flat load floor from the rear seat to the rear panel; between the inner wheel arches Y +-0.62,
    # behind them (X < -3.04) full width to the D-pillars; opening for the spare-wheel well
    plan = [(-2.70, 0.62), (-2.70, -0.62), (-3.04, -0.62), (-3.08, -0.80)] + [
        (xr(y) + 0.06, y) for y in (-0.80, -0.60, -0.40, -0.20, 0.0, 0.20, 0.40, 0.60, 0.80)] + [
        (-3.08, 0.80), (-3.04, 0.62)]
    add_plate(bm, [(x, y, 0.50) for x, y in plan], 0.015, (0, 0, 1))


bf = part("Podlaha_kufru", "Karoserie", boot_floor,
          "podlaha zavazadloveho prostoru kombi Z 0.50 od zadni lavice (X -2.70) po zadni celo (X ~-3.62), "
          "mezi podbehy Y +-0.62, za nimi do sirky; otvor jamky rezervy; zatezova hrana pod vyklopnymi dvermi; "
          "objem kufru 573 l (Top Gear, auto-data), tvar odhad",
          "Rez v rozích za nárazníkem a pod těsněním pátých dveří; mokrý koberec v kufru = zatéká těsněním "
          "pátých dveří nebo zadními svítilnami.")
bool_with(bf, lambda bm: add_rod(bm, (WELL[0], 0, 0.45), (WELL[0], 0, 0.56), 0.36, 48))
bool_with(bf, SHOCK_HOLES)


def well(bm):
    add_rod(bm, (WELL[0], 0, 0.215), (WELL[0], 0, 0.23), 0.33, 48)          # dno
    add_rod(bm, (WELL[0], 0, 0.215), (WELL[0], 0, 0.515), 0.36, 48, 0.36)   # stena (vyrezana dutina)


wl = part("Jamka_rezervy", "Karoserie", well,
          "jamka rezervy uprostred podlahy kufru, stred (-3.20, 0) (ROZHRANI.md, MCV: o 0.15 m dal nez sedan), "
          "vnitrni prumer 0.71 m, dno Z 0.215..0.23 pro kolo 185/65 R15 (prumer 0.62 m); u verze LPG v ni misto "
          "rezervy lezi toroidni nadrz LPG (Pohon, stred -3.20/0/0.36); misto rezervy je sada na opravu pneu. "
          "Rozmer odhad z rozmeru pneu.",
          "Voda v jamce (netěsné těsnění pátých dveří, zadní svítilny, vypadlá gumová zátka) – rez dna a koroze "
          "multiventilu a konektoru čidla hladiny na nádrži LPG; po dešti zvednout podlahu kufru a zkontrolovat, "
          "zda je jamka suchá.")
bool_with(wl, lambda bm: add_rod(bm, (WELL[0], 0, 0.23), (WELL[0], 0, 0.55), 0.355, 48))


def tunnel(bm):
    for s in (1, -1):
        add_box(bm, ((-0.80 + STEP_X) / 2, s * (TUN_HW + 0.0075), (FLOOR_BOT + TUN_TOP) / 2),
                (-0.80 - STEP_X, 0.015, TUN_TOP - FLOOR_BOT))
    add_box(bm, ((-0.80 + STEP_X) / 2, 0, TUN_TOP + 0.0075), (-0.80 - STEP_X, 2 * TUN_HW + 0.03, 0.015))


part("Tunel", "Karoserie", tunnel,
     "stredovy tunel (obraceny U, vnitrek Y +-0.15, strop Z 0.40) pro vyfuk a lanka radeni",
     "Rez a propálení nad katalyzátorem; uvolněný tepelný štít drnčí.")


def firewall(bm):
    # vertical part, front face X -0.58 (interface), from the toe board up to the plenum
    add_plate(bm, [(FIREWALL_X, 0.74, 0.52), (FIREWALL_X, -0.74, 0.52), (FIREWALL_X, -0.74, 0.92),
                   (FIREWALL_X, 0.74, 0.92)], 0.015, (-1, 0, 0))
    # toe board sloping back to the floor at X -0.80
    add_plate(bm, [(FIREWALL_X - 0.015, 0.74, 0.52), (-0.80, 0.74, FLOOR_TOP), (-0.80, TUN_HW, FLOOR_TOP),
                   (-0.69, TUN_HW, TUN_TOP), (-0.69, -TUN_HW, TUN_TOP), (-0.80, -TUN_HW, FLOOR_TOP),
                   (-0.80, -0.74, FLOOR_TOP), (FIREWALL_X - 0.015, -0.74, 0.52)], 0.015, (-1, 0, -1))


fw = part("Stena_motoroveho_prostoru", "Karoserie", firewall,
          "prepazka motor/kabina: svisla cast s predni plochou X -0.58 (ROZHRANI.md) Z 0.52..0.92, "
          "sikma podlahova cast k podlaze X -0.80; otvor pro sloupek rizeni a pruchodku svazku",
          "Netěsná průchodka hlavního svazku nebo lanka spojky: voda a hluk v kabině u pedálů. " + WATER)
COL_PASS = Vector((FIREWALL_X - 0.01, 0.32, 0.53))   # Podvozek_L2 Kardan_rizeni_horni
bool_with(fw, lambda bm: add_rod(bm, COL_PASS + Vector((0.05, 0, 0)), COL_PASS - Vector((0.05, 0, 0)), 0.04, 24))


def plenum(bm):
    # water channel: floor sloping to both ends, rear wall up to the windscreen base, front lip
    add_plate(bm, [(FIREWALL_X, 0.74, 0.90), (FIREWALL_X, -0.74, 0.90), (-0.70, -0.74, 0.90),
                   (-0.70, 0.74, 0.90)], 0.012, (0, 0, -1))
    add_plate(bm, [(-0.70, 0.74, 0.90), (-0.70, -0.74, 0.90), (-0.70, -0.74, 1.00), (-0.70, 0.74, 1.00)],
              0.012, (-1, 0, 0))
    add_plate(bm, [(FIREWALL_X, 0.74, 0.90), (FIREWALL_X, -0.74, 0.90), (FIREWALL_X, -0.74, 0.95),
                   (FIREWALL_X, 0.74, 0.95)], 0.012, (1, 0, 0))
    for s in (1, -1):   # drain spouts at the ends, into the wheel-arch area behind the strut towers
        add_rod(bm, (-0.64, s * 0.74, 0.90), (-0.60, s * 0.78, 0.82), 0.015, 12)


part("Torpedo_vodni_kanal", "Karoserie", plenum,
     "vodni kanal (torpedo) mezi prepazkou a spodkem celniho skla X -0.58..-0.70, dno Z 0.90; voda z celniho "
     "skla tece do koncu a odtoky (gumove chlopne) ven za predni kola; uprostred sani vzduchu do topeni "
     "(pylovy filtr). Tvar odhad.",
     "HLAVNÍ PODEZŘELÝ PŘI ZATÉKÁNÍ: listí ucpe odtoky, kanál se naplní a voda přeteče sáním topení "
     "do kabiny (mokrý koberec u spolujezdce) nebo na svazky a konektory u přepážky – motor po dešti "
     "zlobí. Čistit kanál pod plastovou mřížkou a průchodnost odtoků; zkontrolovat těsnění mřížky.")
part("Mrizka_torpeda", "Karoserie",
     lambda bm: add_plate(bm, [(FIREWALL_X + 0.03, 0.72, 0.965), (FIREWALL_X + 0.03, -0.72, 0.965),
                               (-0.72, -0.72, 1.005), (-0.72, 0.72, 1.005)], 0.008),
     "plastova mrizka (kryt) vodniho kanalu pod celnim sklem s ramenem steracu; odhad",
     "Prasklá mřížka nebo odlepené těsnění ke sklu – do kanálu padá listí, voda teče mimo odtoky.")

for s, sd in SIDES:
    part(f"Podelnik_predni_{sd}", "Karoserie",
         lambda bm, s=s: (add_box(bm, (0.15, s * 0.515, 0.44), (1.00, 0.09, 0.10)),
                          add_prism(bm, [(-0.35, 0.49), (-0.80, FLOOR_TOP + 0.06), (-1.30, FLOOR_TOP + 0.06),
                                         (-1.30, FLOOR_BOT - 0.04), (-0.80, FLOOR_BOT - 0.04), (-0.35, 0.39)],
                                    *sorted((s * 0.47, s * 0.56)))),
         "predni podelnik Y 0.47..0.56, Z 0.39..0.49 od predniho cela nad poloosou a tyci rizeni, za kolem "
         "klesa pod podlahu (nese pomocny ram, naraznik, uchyceni motoru); odhad",
         "Rez a deformace po nárazu; zkontrolovat u přední příčky a v místě zvedáku.")
    # strut tower: cup over the strut top mount of Podvozek_L2 (Horni_ulozeni: centre (0, +-0.561), top Z 0.877)
    tw = part(f"Vez_tlumice_predni_{sd}", "Karoserie",
              lambda bm, s=s: add_rod(bm, (0.0, s * 0.561, 0.66), (0.0, s * 0.561, 0.885), 0.115, 32),
              "vez predniho tlumice (miska ve vnitrnim blatniku), horni deska Z 0.877..0.885 na horni opere "
              "vzpery z Podvozek_L2, otvor pro pistnici; prumer misky odhad",
              "Rez kolem šroubů horní opěry (voda z vodního kanálu stéká po věži), praskliny.")
    bool_with(tw, lambda bm, s=s: add_rod(bm, (0.0, s * 0.561, 0.65), (0.0, s * 0.561, 0.877), 0.109, 32))
    bool_with(tw, lambda bm, s=s: add_rod(bm, (0.0, s * 0.561, 0.87), (0.0, s * 0.561, 0.90), 0.025, 16))
    iw = part(f"Vnitrni_blatnik_{sd}", "Karoserie",
              lambda bm, s=s: add_prism(bm, [(0.60, 0.42), (0.60, 0.80), (FIREWALL_X, 0.90), (FIREWALL_X, 0.42),
                                             (-0.40, 0.42), (-0.40, 0.68), (0.40, 0.68), (0.40, 0.42)],
                                        *sorted((s * 0.665, s * 0.68))),
              "vnitrni blatnik (bocni stena motoroveho prostoru) Y 0.665..0.68 od cela k prepazce, horni hrana "
              "pod kapotou, nad kolem vyrez; odhad",
              "Rez na horní hraně a u věže; tudy vedou svazky ke světlometům – zkorodované konektory.")
    bool_with(iw, lambda bm, s=s: add_rod(bm, (0.0, s * 0.62, 0.68), (0.0, s * 0.72, 0.68), 0.10, 24))
    part(f"Prah_{sd}", "Karoserie",
         lambda bm, s=s: add_prism(bm, [(-0.36, 0.20), (-2.25, 0.20), (-2.25, 0.31), (-0.36, 0.31)],
                                   *sorted((s * 0.70, s * W(-1.3, 0.25)))),
         "prah (uzavreny profil) pod dvermi Z 0.20..0.31 mezi podbehy; odhad",
         "Rez prahů zevnitř (ucpané odtoky dveří a prahů), díry u zvedákových bodů; kontrolovat zespodu.")
    part(f"Podbeh_zadni_vnitrni_{sd}", "Karoserie",
         lambda bm, s=s: (add_box(bm, (REAR_AXLE, s * 0.632, 0.58), (0.78, 0.014, 0.27)),
                          add_box(bm, (REAR_AXLE, s * 0.735, 0.705), (0.78, 0.22, 0.02))),
         "vnitrni zadni podbeh (stena Y 0.625..0.64 mezi pneu a tlumicem z Podvozek_L2, strop Z 0.70 nad kolem); "
         "horni uchyceni tlumice u nej; odhad",
         "Rez na spoji vnitřního a vnějšího podběhu; voda pak teče do kufru a do jamky rezervy.")


def front_panel(bm):
    add_box(bm, (0.665, 0, 0.775), (0.06, 1.00, 0.05))                 # horni pricka (zamek)
    add_box(bm, (0.665, 0, 0.255), (0.06, 1.00, 0.05))                 # spodni pricka pod chladicem
    for s in (1, -1):
        add_box(bm, (0.665, s * 0.31, 0.53), (0.06, 0.05, 0.50))        # bocni sloupky vedle chladice
        add_box(bm, (0.60, s * 0.56, 0.72), (0.12, 0.20, 0.03))         # drzak svetlometu


part("Predni_celo", "Karoserie", front_panel,
     "predni celo (ram chladice) X ~0.665: horni pricka se zamkem kapoty, spodni pricka, bocni sloupky "
     "na podelnicich, drzaky svetlometu; chladic (Pohon) za nim; odhad",
     "Rez nebo prasklé úchyty po nárazu; ohnuté čelo = netěsná kapota.")
part("Zamek_kapoty", "Karoserie",
     lambda bm: (add_box(bm, (0.665, 0.0, 0.815), (0.07, 0.10, 0.04)), add_rod(bm, (0.70, 0, 0.82), (0.70, 0, 0.86), 0.008)),
     "zamek kapoty uprostred horni pricky cela, lanko od packy vlevo u nohou ridice (prirucka: ovladac odjisteni "
     "kapoty na palubce vlevo)",
     "Zarezlý zámek nebo natažené lanko – kapota nejde otevřít; mazat zámek a pojistný háček.")

# =============================================================================
# KAROSERIE - outer skin
# =============================================================================
BELT = [(-0.70, 0.975), (-1.72, 0.995), (-2.50, 1.02), (-3.30, 1.06), (RX + 0.15, 1.075)]


def belt_z(x):
    return interp(BELT, x)


BONNET_FRONT = (0.715, 0.835)        # (x, z) of the bonnet front edge in the middle, estimate
BONNET_REAR = (-0.575, 0.985)


def bonnet_pt(u, v):
    """u 0 = front edge .. 1 = rear edge, v 0..1 across."""
    y = (2 * v - 1) * 0.76
    x0 = BONNET_FRONT[0] - 0.12 * (y / 0.76) ** 2
    x = x0 + (BONNET_REAR[0] - x0) * u
    z = BONNET_FRONT[1] + (BONNET_REAR[1] - BONNET_FRONT[1]) * u - 0.03 * (y / 0.76) ** 2 + 0.025 * math.sin(math.pi * u)
    return Vector((x, y, z))


part("Kapota", "Karoserie", lambda bm: sheet(bm, bonnet_pt, 30, 16, (0, 0, -0.012)),
     "kapota prohnuta podelne i pricne, predni hrana X 0.715 / Z 0.835, zadni hrana u vodniho kanalu "
     "X -0.575 / Z 0.985, sirka 1.52 m; odhad",
     "Natažené lanko nebo zarezlý zámek (nejde otevřít), rez na přední hraně od kamínků; "
     "netěsné těsnění kapoty u kanálu = voda na věžích a konektorech vzadu v motorovém prostoru.")

WING = [(-0.70, 0.31), (-0.70, 0.975), (-0.575, 0.985), (0.30, 0.90), (0.56, 0.845), (0.59, 0.66),
        (0.56, 0.40), (0.45, 0.31)]
DOOR_F = [(-0.705, 0.30), (-1.715, 0.30), (-1.715, 0.995), (-0.705, 0.975)]
DOOR_R = [(-1.725, 0.30), (-2.30, 0.30), (-2.50, 0.62), (-2.50, 1.02), (-1.725, 0.995)]
# estate rear quarter: from the rear door along the rising beltline to the vertical lamp (X ~-3.50),
# down the lamp's front edge to the bumper top (Z 0.64)
LAMP_FX = -3.50
QUARTER = [(-2.30, 0.30), (-2.505, 0.62), (-2.505, 1.02), (-3.30, 1.06), (LAMP_FX, 1.07), (LAMP_FX, 0.64),
           (-3.10, 0.64), (-3.02, 0.40), (-3.02, 0.30)]
FRAME_F = [(-0.80, 0.995), (-1.40, 1.432), (-1.705, 1.44), (-1.705, 0.995)]
FRAME_R = [(-1.735, 1.00), (-1.735, 1.45), (-2.475, 1.455), (-2.49, 1.03)]

for s, sd in SIDES:
    w = skin(f"Blatnik_predni_{sd}", "Karoserie", WING, s, W,
             note="predni blatnik (sroubovany): od svetlometu a narazniku po spáru prednich dveri X -0.705, "
                  "nahore k hrane kapoty; podbeh r 0.375; tvar odhad, sirka 1733 (auto-data)",
             poruchy="Rez na hraně podběhu a ve spodním rohu za kolem (bláto a sůl); za blatníkem odtok "
                     "vodního kanálu – ucpaný = voda stojí u prahu.")
    cut_arch(w, 0.0)
    part(f"Lem_blatniku_{sd}", "Karoserie",
         lambda bm, s=s: sheet(bm, lambda u, v: Vector((
             0.56 + (-0.575 - 0.56) * u, s * (W(0.56 + (-0.575 - 0.56) * u, 0.86) * (1 - v) + 0.755 * v),
             interp([(0.56, 0.845), (0.30, 0.90), (-0.575, 0.985)], 0.56 + (-0.575 - 0.56) * u))), 20, 2,
             (0, 0, -SHELL)),
         "horni lem blatniku od boku ke spare kapoty (Y 0.755); odhad")
    q = skin(f"Bocnice_zadni_{sd}", "Karoserie", QUARTER, s, W,
             note="zadni bocnice kombi (privarena) od zadnich dveri pod zadnim bocnim oknem po svislou zadni "
                  "svitilnu (X -3.50), dole k zadnimu narazniku; podbeh r 0.375; tvar odhad podle fotografii",
             poruchy="Rez zadního podběhu a u spoje s prahem; prorezlým lemem teče voda do kufru a do jamky "
                     "s nádrží LPG.")
    cut_arch(q, REAR_AXLE)
    d = skin(f"Dvere_predni_{sd}", "Karoserie", DOOR_F, s, W,
             note="predni dvere: vnejsi panel pod okenni linii Z 0.975..0.995, spary X -0.705 / -1.715, spodek "
                  "Z 0.30; ramecek okna (Logan II ma dvere s ramem); tvar odhad, sirka 1733 (auto-data)",
             poruchy="Těsnění dveří a protržená fólie pod čalouněním propouští vodu na koberec (konektory "
                     "pod ním); ucpané odtoky ve spodní hraně = rez zevnitř; vázne zámek nebo stahování okna; "
                     "přetržené vodiče v průchodce mezi sloupkem A a dveřmi (okna, zrcátka, zámek).",
             source=SRC_AD, level=2)
    d2 = skin(f"Dvere_zadni_{sd}", "Karoserie", DOOR_R, s, W,
              note="zadni dvere kombi: panel pod okenni linii s vykrojenim pro podbeh, ramecek okna se svislou "
                   "zadni hranou az ke strese (MCV: okno delsi a vyssi nez u sedanu, bez sikmeho sloupku C); tvar odhad",
              poruchy="Netěsné těsnění a fólie – voda na zadním koberci; rez spodní hrany; dětská pojistka, zámek.")
    cut_arch(d2, REAR_AXLE, ARCH_R + 0.01)


def window_frame(bm, s, outline, w=0.035):
    """Door window frame: bars along the window outline on the greenhouse surface."""
    for (x0, z0), (x1, z1) in zip(outline, outline[1:]):
        for k in range(4):
            a = Vector((x0, 0, z0)).lerp(Vector((x1, 0, z1)), k / 4)
            b = Vector((x0, 0, z0)).lerp(Vector((x1, 0, z1)), (k + 1) / 4)
            pa = Vector((a.x, s * (WG(a.x, a.z) + 0.006), a.z))
            pb = Vector((b.x, s * (WG(b.x, b.z) + 0.006), b.z))
            n = Vector((0, s, 0))
            sd_ = n.cross(pb - pa).normalized() * (w / 2)
            add_plate(bm, (pa - sd_, pb - sd_, pb + sd_, pa + sd_), 0.012, n)


# door window frames go into the door objects (join by building a frame object and merging)
for s, sd in SIDES:
    for which, outline in (("predni", FRAME_F), ("zadni", FRAME_R)):
        door = bpy.data.objects[f"Dvere_{which}_{sd}"]
        bm = bmesh.new()
        bm.from_mesh(door.data)
        window_frame(bm, s, outline)
        # window sill flange from the body side (W) in to the glass (WG) along the beltline
        x0, x1 = outline[0][0], outline[-1][0]
        sheet(bm, lambda u, v, x0=x0, x1=x1, s=s: Vector((
            x0 + (x1 - x0) * u, s * (W(x0 + (x1 - x0) * u, belt_z(x0 + (x1 - x0) * u)) * (1 - v)
                                     + (WG(x0 + (x1 - x0) * u, 0.98) + 0.004) * v),
            belt_z(x0 + (x1 - x0) * u))), 16, 2, (0, 0, -SHELL))
        bm.to_mesh(door.data)
        bm.free()

# --- Greenhouse: roof, pillars, roof rails ----------------------------------------------
part("Strecha", "Karoserie",
     lambda bm: sheet(bm, lambda u, v: Vector((-1.48 + (ROOF_END + 1.48) * u, (2 * v - 1) * 0.585,
                                               roof_z(-1.48 + (ROOF_END + 1.48) * u, (2 * v - 1) * 0.585))),
                      40, 14, (0, 0, -0.008)),
     "strecha kombi prohnuta podelne i pricne; nejvyssi bod Z 1.519 (prirucka: vyska bez stresnich nosicu) "
     "u X -2.05, odtud temer rovne s mirnym poklesem k pantum patych dveri X -3.46 / Z 1.48; predni hrana "
     "X -1.48 nad celnim sklem; tvar odhad",
     "Netěsná anténa, okapová lišta nebo šrouby střešních nosičů – voda na stropnici, po sloupcích "
     "k pojistkám a konektorům a do zavazadlového prostoru.",
     SRC_ROOF, 2)

A_PIL = [(-0.66, 0.975), (-1.46, 1.468), (-1.42, 1.440), (-0.80, 0.995)]
B_PIL = [(-1.705, 0.995), (-1.705, 1.46), (-1.735, 1.46), (-1.735, 1.00)]
C_PIL = [(-2.49, 1.03), (-2.475, 1.458), (-2.60, 1.462), (-2.60, 1.035)]
QWIN = [(-2.62, 1.04), (-3.28, 1.062), (-3.36, 1.435), (-2.62, 1.448)]   # rear quarter (side) window
D_PIL = [(-3.28, 1.060), (LAMP_FX - 0.01, 1.072), (-3.445, 1.44), (-3.36, 1.445)]
RAIL = [(-1.40, 1.44), (-1.46, 1.468), (ROOF_END + 0.02, 1.468), (-3.40, 1.445), (-1.705, 1.44)]
for s, sd in SIDES:
    skin(f"Sloupek_A_{sd}", "Karoserie", A_PIL, s, WG, t=0.02,
         note="sloupek A podel bocni hrany celniho skla; odhad",
         poruchy="Rez u paty sloupku pod těsněním čelního skla; svazek do dveří prochází průchodkou "
                 "mezi sloupkem a dveřmi – zalomené vodiče.")
    skin(f"Sloupek_B_{sd}", "Karoserie", B_PIL, s, WG, t=0.03,
         note="sloupek B mezi dvermi (zamek prednich, panty zadnich); odhad", poruchy="Rez kolem pantů.")
    skin(f"Sloupek_C_{sd}", "Karoserie", C_PIL, s, WG, t=0.02,
         note="sloupek C kombi: uzky sloupek za zadnimi dvermi (zamek zadnich dveri) pred zadnim bocnim oknem; "
              "odhad podle fotografii",
         poruchy="Rez pod těsněním dveří a bočního okna.")
    skin(f"Sloupek_D_{sd}", "Karoserie", D_PIL, s, WG, t=0.02,
         note="sloupek D kombi mezi zadnim bocnim oknem a patymi dvermi; pod nim svisla zadni svitilna; "
              "zevnitr na nem plynova vzpera patych dveri; odhad podle fotografii",
         poruchy="Rez pod těsněním bočního okna a pátých dveří; voda stéká dutinou sloupku k objímkám "
                 "zadní svítilny a do kufru.")
    skin(f"Ram_strechy_{sd}", "Karoserie", RAIL, s, WG, t=0.03,
         note="okapovy ram strechy od sloupku A az k pantum patych dveri; odhad",
         poruchy="Netěsný svar pod lištou nebo u úchytů střešních nosičů – voda na stropnici a do sloupků.")

# Roof bars (longitudinal): tube on two feet, top Z 1.550 = handbook height "with roof bars".
RAIL_Y, RAIL_R = 0.50, 0.015
for s, sd in SIDES:
    y = s * RAIL_Y
    pts = [(-1.62, y, roof_z(-1.62, y) + 0.004), (-1.74, y, RAIL_TOP - RAIL_R), (-3.24, y, RAIL_TOP - RAIL_R),
           (-3.38, y, roof_z(-3.38, y) + 0.004)]
    rr = c.tube(f"Stresni_nosic_{sd}", pts, RAIL_R, cols["Karoserie"], mats["Karoserie"], smooth=False)
    c.tag(rr, "Karoserie", 2, SRC_ROOF,
          "podelny stresni nosic (ligna) na dvou patkach, horni hrana Z 1.550 (prirucka: vyska s nosici); "
          "modelovane auto je ma; poloha Y +-0.50 a patky odhad",
          "Uvolněné šrouby patek nebo prasklé těsnění pod patkou – voda na stropnici (mokrý strop u zadních "
          "sloupků); hvízdání ve větru.")

# --- Tailgate (fifth door), rear panel, bumpers, grille, mirrors, fuel flap --------------------
GATE_BOT, GATE_TOP = 0.64, 1.465     # tailgate closes onto the bumper top (load sill) and hangs on the roof
GLASS_BOT, GLASS_TOP = 1.085, 1.425
PLATE = (0.28, 0.705, 0.865)         # number-plate recess half-width, bottom, top (EU plate 520 x 110 mm)


def gate_x(y, z):
    """Outer surface of the tailgate: upright below Z 0.90, leaning forward above it to the roof hinge
    (X -3.46 at Z 1.465); plan curvature of the rear face, flattened towards the roof."""
    t = min(1.0, max(0.0, (z - 0.90) / (GATE_TOP - 0.90)))
    return RX + 0.045 + 0.17 * t ** 1.4 + (1 - 0.7 * t) * 0.20 * min(1.0, abs(y) / HW) ** 2


def gate_hw(z):
    """Tailgate half-width: 0.645 between the vertical lamps, 0.565 at the roof."""
    return 0.645 - 0.08 * min(1.0, max(0.0, (z - 1.0) / (GATE_TOP - 1.0)))


def gate_patch(bm, z0, z1, y0f, y1f, nu=8, nv=16):
    """Piece of the tailgate skin between heights z0..z1 and y0f(z)..y1f(z), thickened inwards (+X)."""
    sheet(bm, lambda u, v: Vector((gate_x(y0f(z0 + (z1 - z0) * u) + (y1f(z0 + (z1 - z0) * u)
                                                                       - y0f(z0 + (z1 - z0) * u)) * v,
                                          z0 + (z1 - z0) * u),
                                   y0f(z0 + (z1 - z0) * u) + (y1f(z0 + (z1 - z0) * u) - y0f(z0 + (z1 - z0) * u)) * v,
                                   z0 + (z1 - z0) * u)), nu, nv, (SHELL, 0, 0))


GLASS_HW = 0.55


def tailgate(bm):
    gate_patch(bm, GATE_BOT, GLASS_BOT, lambda z: -gate_hw(z), gate_hw, 10, 24)          # lower panel
    gate_patch(bm, GLASS_TOP, GATE_TOP, lambda z: -gate_hw(z), gate_hw, 2, 24)           # top rail
    for s in (1, -1):                                                                    # glass side frames
        gate_patch(bm, GLASS_BOT, GLASS_TOP, lambda z, s=s: s * GLASS_HW, lambda z, s=s: s * gate_hw(z), 8, 2)
    # roof spoiler over the glass carrying the third brake light
    zs = GATE_TOP - 0.01
    add_plate(bm, [(gate_x(0, zs) + 0.01, 0.56, zs), (gate_x(0, zs) + 0.01, -0.56, zs),
                   (gate_x(0, zs) - 0.07, -0.54, zs - 0.02), (gate_x(0, zs) - 0.07, 0.54, zs - 0.02)],
              0.012, (0, 0, 1))


def plate_recess(bm, depth=0.03):
    """Number-plate recess: back wall 30 mm inside the tailgate skin plus its four side walls."""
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
          "pate (vyklopne) dvere kombi zavesene na dvou pantech u zadni hrany strechy (X -3.46, Z 1.465), dole "
          "dosedaji na zatezovou hranu nad zadnim naraznikem (Z 0.64); zadni sklo Z 1.085..1.425, spojler se "
          "tretim brzdovym svetlem, prohlubne SPZ s osvetlenim, madlo, sterac zadniho skla; dvere drzi dve "
          "plynove vzpery; tvar a sklon odhad podle fotografii",
          "Netěsné těsnění pátých dveří nebo ucpané odtoky – voda v kufru a v jamce rezervy, kde je multiventil "
          "nádrže LPG. Svazek v gumové průchodce u pantu (stěrač, vyhřívání skla, třetí brzdové, osvětlení SPZ, "
          "zámek) se otevíráním láme: nefunguje zadní stěrač nebo vyhřívání, nesvítí SPZ – ohnout průchodku a "
          "hledat přerušené vodiče. Slabé plynové vzpěry: dveře samy padají. Zámek a mikrospínač v madle: dveře "
          "nejdou otevřít.")
bool_with(tg, lambda bm: add_box(bm, (gate_x(0, 0.785), 0, (PLATE[1] + PLATE[2]) / 2),
                                 (0.10, 2 * PLATE[0], PLATE[2] - PLATE[1])))
merge_into(tg, part("_prohlubne_spz", "Karoserie", plate_recess))
part("Madlo_vyklopnych_dveri", "Karoserie",
     lambda bm: add_box(bm, (gate_x(0, 0.89) - 0.008, 0, 0.892), (0.02, 0.36, 0.035)),
     "madlo patych dveri nad prohlubni SPZ se spinacem/zamkem odemykani; zpusob odemykani (tlacitko "
     "pod madlem, centralni zamek) NEOVEREN; odhad",
     "Vadný mikrospínač nebo zámek v madle, zkorodovaný konektor – páté dveře nejdou otevřít; "
     "nouzové odjištění zevnitř kufru.")
for s, sd in SIDES:
    part(f"Plynova_vzpera_{sd}", "Karoserie",
         lambda bm, s=s: (add_rod(bm, (-3.30, s * 0.60, 1.02), (-3.40, s * 0.585, 1.22), 0.011, 12),
                          add_rod(bm, (-3.40, s * 0.585, 1.22), (-3.425, s * 0.575, 1.38), 0.007, 12)),
         "plynova vzpera patych dveri (v zavrene poloze) mezi sloupkem D a bokem dveri; poloha odhad",
         "Ztráta tlaku (stáří, mráz): páté dveře nedrží nahoře a padají – vyměnit obě vzpěry najednou.")
part("Panty_vyklopnych_dveri", "Karoserie",
     lambda bm: [add_box(bm, (ROOF_END + 0.01, y, GATE_TOP + 0.004), (0.06, 0.05, 0.015)) for y in (0.42, -0.42)],
     "dva panty patych dveri na zadni hrane strechy; vedle nich gumova pruchodka svazku do dveri; poloha odhad",
     "Rez a netěsnost pod pantem (voda na stropnici vzadu); svazek v průchodce u pantu se láme.")
part("Zadni_celo", "Karoserie",
     lambda bm: plan_band(bm, [(xr(y) + 0.07, y) for y in [0.80 - 1.60 * k / 20 for k in range(21)]],
                          0.42, GATE_BOT, 0.012, nu=20, nv=4),
     "zadni celo (panel za naraznikem pod zatezovou hranou) se zamkem patych dveri; odhad",
     "Rez za nárazníkem (bláto), netěsnost těsnění pátých dveří na zatěžové hraně.")

FB_PLAN = ([(0.30, HW - 0.005)] + [(xf(y) - 0.002, y) for y in
           [HW - 0.02 - (2 * HW - 0.04) * k / 24 for k in range(25)]] + [(0.30, -HW + 0.005)])
fb = part("Naraznik_predni", "Karoserie",
          lambda bm: plan_band(bm, FB_PLAN, 0.19, 0.64, 0.006,
                               bulge=lambda z: -0.05 * ((z - 0.45) / 0.26) ** 2, nu=48, nv=10),
          "plastovy predni naraznik obtaceny okolo rohu az k podbehu; nejprednejsi bod X 0.818 (prirucka), "
          "spodek Z 0.19, horni hrana pod svetlomety Z 0.64; vyska odhad",
          "Prasklé úchyty a utržený spodní spoiler (obrubníky); za nárazníkem mlhovky s konektory "
          "vystavenými vodě a soli.", SRC2, 2)
cut_arch(fb, 0.0)
bool_with(fb, lambda bm: add_box(bm, (FX, 0, 0.42), (0.20, 0.80, 0.16)))  # spodni vstup vzduchu
RB_PLAN = ([(-3.02, HW - 0.005)] + [(xr(y) + 0.002, y) for y in
           [HW - 0.02 - (2 * HW - 0.04) * k / 24 for k in range(25)]] + [(-3.02, -HW + 0.005)])
rb = part("Naraznik_zadni", "Karoserie",
          lambda bm: plan_band(bm, RB_PLAN, 0.24, GATE_BOT, 0.006,
                               bulge=lambda z: -0.04 * ((z - 0.45) / 0.22) ** 2, nu=48, nv=10),
          "plastovy zadni naraznik kombi obtaceny k zadnim podbehum, horni hrana = zatezova hrana pod patymi "
          "dvermi; nejzadnejsi bod X -3.676 (prirucka s. 6.8, Logan MCV: rozvor 2634 + zadni previs 1042); "
          "vyska Z 0.24..0.64 odhad",
          "Prasklé úchyty; za nárazníkem se drží bláto a rezaví zadní čelo a podlaha kufru.", SRC2, 2)
cut_arch(rb, REAR_AXLE)
part("Mrizka_chladice", "Karoserie",
     lambda bm: plan_band(bm, [(xf(y) - 0.03, y) for y in [0.40 - 0.80 * k / 10 for k in range(11)]],
                          0.66, 0.80, 0.02, nu=10, nv=3),
     "mrizka chladice mezi svetlomety nad naraznikem Z 0.66..0.80; odhad")

for s, sd in SIDES:
    def mirror(bm, s=s):
        add_box(bm, (-0.84, s * (MIRROR_HW - 0.065), 1.075), (0.11, 0.13, 0.13))
        add_box(bm, (-0.80, s * (HW - 0.015), 1.05), (0.07, 0.05, 0.06))
    part(f"Zrcatko_{sd}", "Karoserie", mirror,
         "vnejsi zrcatko na predni casti dveri; vnejsi okraj Y +-0.997 (prirucka: sirka se zrcatky 1994), "
         "vyska a poloha X odhad",
         "Vadný motorek nebo konektor elektrického nastavení (vlhkost), prasklé sklíčko, "
         "nefunkční vyhřívání.", SRC2, 2)
part("Dvirka_nadrze", "Karoserie",
     lambda bm: add_plate(bm, [(-2.885, -W(-2.885, 0.72) - 0.001, 0.72), (-3.015, -W(-3.015, 0.72) - 0.001, 0.72),
                               (-3.015, -W(-3.015, 0.84) - 0.001, 0.84), (-2.885, -W(-2.885, 0.84) - 0.001, 0.84)],
                          0.004, (0, -1, 0)),
     "dvirka nadrze vpravo vzadu; pod nimi benzinove hrdlo i plnici ventil LPG (prirucka: plneni LPG); "
     "poloha odhad",
     "Zaseklá dvířka nebo zámek; rez v misce hrdla; netěsný plnicí ventil LPG = zápach plynu po tankování.")

# =============================================================================
# SKLA
# =============================================================================
GT = 0.005


def glass_sheet(name, f, note, poruchy="", nu=12, nv=12, source=SRC, level=1):
    return part(name, "Skla", lambda bm: sheet(bm, f, nu, nv, (0, 0, -GT)), note, poruchy, source, level)


WS_BOT, WS_TOP = (-0.70, 1.000), (-1.465, 1.462)


def windscreen(u, v):
    hw = 0.72 + (0.60 - 0.72) * u
    y = (2 * v - 1) * hw
    x = WS_BOT[0] + (WS_TOP[0] - WS_BOT[0]) * u + 0.045 * (1 - (y / 0.72) ** 2)
    z = WS_BOT[1] + (WS_TOP[1] - WS_BOT[1]) * u - 0.03 * (y / 0.72) ** 2 * u
    return Vector((x, y, z))


glass_sheet("Sklo_celni", windscreen,
            "celni sklo vlepene, prohnute; spodni hrana X -0.70 / Z 1.00 na vodnim kanalu, horni X -1.465 / "
            "Z 1.462; sklon cca 31 st. od vodorovne; odhad",
            "Netěsné lepení skla (po výměně nebo rezavý rám): voda stéká za palubní desku na pojistky "
            "a konektory a na koberec; prasklina od kamínku se šíří.")


def rear_glass(u, v):
    z = GLASS_BOT + (GLASS_TOP - GLASS_BOT) * u
    y = (2 * v - 1) * (GLASS_HW + 0.01)
    return Vector((gate_x(y, z) + 0.003, y, z))


glass_sheet("Sklo_zadni", rear_glass,
            "zadni sklo ve vyklopnych (patych) dverich s vyhrivanim, Z 1.085..1.425, sklonene dopredu; odhad",
            "Přerušené topné vlákno nebo uvolněný konektor na okraji skla (vodiče jdou průchodkou u pantu "
            "pátých dveří); netěsné lepení = voda v kufru.")
WIN_F = [(-0.83, 1.00), (-1.69, 1.00), (-1.69, 1.425), (-1.41, 1.42)]
WIN_R = [(-1.75, 1.005), (-2.465, 1.035), (-2.46, 1.44), (-1.75, 1.44)]
for s, sd in SIDES:
    for which, win in (("predni", WIN_F), ("zadni", WIN_R)):
        g = skin(f"Sklo_dveri_{which}_{sd}", "Skla", win, s, WG, out=0.002, t=GT,
                 note=f"stahovaci sklo {which}ch dveri na plose s tumblehome; obrys odhad",
                 poruchy="Sklo drhne, padá nebo jde pomalu: vodítka, lanko stahovačky, motorek a jeho konektor.")
        g.data.materials.clear()
        g.data.materials.append(mats["Skla"])
    skin(f"Sklo_bocni_zadni_{sd}", "Skla", QWIN, s, WG, out=0.002, t=GT,
         note="pevne zadni bocni okno kombi za sloupkem C (lepene); obrys odhad podle fotografii",
         poruchy="Netěsné lepení nebo těsnění – voda za obložením kufru, stéká k zadní svítilně a do jamky rezervy.")


def blade(bm, y0, ln):
    # parked blade lying across the bottom of the windscreen (along Y), on the glass
    for k in range(1):
        u = 0.06
        p0 = windscreen(u, 0.5)
        add_box(bm, (p0.x - 0.002, y0 + ln / 2, p0.z + 0.012), (0.015, ln, 0.012))


part("Stirka_ridic", "Skla", lambda bm: blade(bm, -0.02, 0.56),
     "lista sterace ridice 560 mm (22 palcu) v parkovaci poloze u spodni hrany skla",
     "Opotřebená guma – šmouhy; zablokované rameno nebo rezavý kloub táhla stěračů pod mřížkou kanálu.",
     SRC_WIPER, 2)
part("Stirka_spolujezdec", "Skla", lambda bm: blade(bm, -0.60, 0.51),
     "lista sterace spolujezdce 510 mm (20 palcu)", "Opotřebená guma.", SRC_WIPER, 2)
# Rear wiper on the tailgate glass: spindle under the glass in the middle, blade parked along the
# bottom edge of the glass (spindle position estimate; blade 290 mm sourced).
RW_PIVOT = Vector((gate_x(0, GLASS_BOT - 0.025) - 0.006, 0.0, GLASS_BOT - 0.025))
part("Stirka_zadni", "Skla",
     lambda bm: add_box(bm, (gate_x(0.16, GLASS_BOT + 0.03) - 0.012, -0.165, GLASS_BOT + 0.03), (0.012, 0.29, 0.012)),
     "lista zadniho sterace 290 mm (Bosch H840 pro Logan MCV II) v parkovaci poloze podel spodni hrany zadniho "
     "skla; poloha odhad",
     "Opotřebená guma – šmouhy; zamrzlá lišta přetíží motorek.", SRC_RWIPER, 2)
part("Rameno_sterace_zadni", "Skla",
     lambda bm: (add_rod(bm, RW_PIVOT, RW_PIVOT + Vector((-0.025, 0, 0)), 0.012),
                 add_rod(bm, RW_PIVOT + Vector((-0.02, 0, 0)),
                         Vector((gate_x(0.30, GLASS_BOT + 0.03) - 0.02, -0.31, GLASS_BOT + 0.03)), 0.006)),
     "rameno zadniho sterace s osou ve vyklopnych dverich pod sklem; poloha odhad",
     "Netěsná průchodka osy – voda do pátých dveří k motorku; uvolněná matice ramene.")
part("Motorek_sterace_zadniho", "Skla",
     lambda bm: add_box(bm, (RW_PIVOT.x + 0.06, 0.04, RW_PIVOT.z - 0.03), (0.07, 0.14, 0.08)),
     "motorek zadniho sterace uvnitr patych dveri pod obloženim; poloha odhad",
     "Nestírá: přerušený vodič ve svazku u pantu pátých dveří, zkorodovaný konektor nebo zadřená osa "
     "(voda průchodkou osy); pojistka stěračů.")
for s_, nm, yb in ((1, "Rameno_sterace_ridic", 0.05), (-1, "Rameno_sterace_spolujezdec", -0.38)):
    part(nm, "Skla",
         lambda bm, yb=yb: (add_rod(bm, (-0.66, yb, 0.985), (-0.66, yb, 1.01), 0.015),
                            add_rod(bm, (-0.66, yb, 1.005), (-0.725, yb + 0.30, 1.03), 0.006)),
         "rameno sterace s osou v mrizce vodniho kanalu; poloha odhad",
         "Netěsná průchodka osy stěrače mřížkou – voda do kanálu; uvolněná matice ramene.")

# =============================================================================
# OSVETLENI
# =============================================================================
for s, sd in SIDES:
    ys = [s * (0.40 + 0.44 * k / 10) for k in range(11)]
    part(f"Svetlomet_{sd}", "Osvetleni",
         lambda bm, ys=ys: plan_band(bm, [(xf(y) - 0.02, y) for y in ys], 0.645, 0.805, 0.10,
                                     bulge=lambda z: 0.01 * (1 - ((z - 0.725) / 0.08) ** 2), nu=10, nv=4),
         "svetlomet (potkavaci, dalkove, obrysove a smerovka v jednom pouzdru) od mrizky Y 0.40 k boku, "
         "Z 0.645..0.805 sleduje pudorys predku; rozmer odhad",
         "Vlhkost uvnitř (prasklé pouzdro, chybějící víčko vzadu) – zamlžené sklo, zkorodovaný konektor; "
         "spálená žárovka H4.")
    part(f"Opakovac_smerovky_{sd}", "Osvetleni",
         lambda bm, s=s: add_box(bm, (-0.42, s * (W(-0.42, 0.80) + 0.003), 0.80), (0.05, 0.008, 0.022)),
         "bocni opakovac smerovky na prednim blatniku za kolem; poloha odhad",
         "Prasklé sklíčko – voda v objímce.")
    part(f"Mlhovka_predni_{sd}", "Osvetleni",
         lambda bm, s=s: add_rod(bm, (xf(s * 0.66) - 0.01, s * 0.66, 0.31), (xf(s * 0.66) - 0.07, s * 0.66, 0.31), 0.045, 20),
         "predni mlhovka ve spodku narazniku (jen u nekterych vybav, overit na aute); odhad",
         "Zkorodovaný konektor (sedí nízko, stříká na ni voda), prasklé sklo.")
    ys = [s * (0.655 + (HW - 0.03 - 0.655) * k / 10) for k in range(11)]
    part(f"Svetlo_zadni_{sd}", "Osvetleni",
         lambda bm, ys=ys: plan_band(bm, [(xr(y) + 0.003, y) for y in ys], 0.66, 1.13, 0.10,
                                     bulge=lambda z: 0.008, nu=10, nv=8),
         "svisla zadni sdruzena svitilna kombi v rohu karoserie pod sloupkem D vedle patych dveri (obrys, "
         "brzda, smerovka, couvani/mlhovka), Z 0.66..1.13; MCV II ma svisle svitilny, rozmer odhad podle fotografii",
         "Netěsné těsnění svítilny – voda v kufru a v jamce rezervy (multiventil LPG), zkorodovaná deska "
         "s objímkami nebo konektor: svítí slabě, nesvítí brzdovka/směrovka; zkontrolovat objímky zevnitř kufru.")
part("Osvetleni_SPZ", "Osvetleni",
     lambda bm: [add_box(bm, (gate_x(0, PLATE[2]) + 0.015, y, PLATE[2] - 0.004), (0.02, 0.05, 0.012))
                 for y in (0.14, -0.14)],
     "osvetleni SPZ v horni hrane prohlubne SPZ v patych dverich; odhad",
     "Nesvítí: zalomený vodič ve svazku u pantu pátých dveří nebo zkorodovaná objímka.")
part("Mlhovka_zadni", "Osvetleni",
     lambda bm: add_box(bm, (xr(0.55) - 0.001, 0.55, 0.34), (0.02, 0.09, 0.04)),
     "zadni mlhovka ve spodku narazniku na strane ridice; odhad")
part("Treti_brzdove", "Osvetleni",
     lambda bm: add_box(bm, (gate_x(0, GATE_TOP) - 0.04, 0, GATE_TOP - 0.016), (0.04, 0.30, 0.022)),
     "treti brzdove svetlo ve spojleru nad zadnim sklem patych dveri; odhad",
     "Nesvítí: přerušený vodič ve svazku u pantu pátých dveří, voda ve svítilně.")
part("Ovladac_sklonu_svetel", "Osvetleni",
     lambda bm: add_rod(bm, (-1.12, 0.66, 0.78), (-1.14, 0.66, 0.78), 0.016),
     "kolecko sklonu svetlometu na palubce vlevo od volantu (prirucka: 33 Commande de reglage de la hauteur "
     "des faisceaux); presna poloha odhad",
     "Poloha 0 = nezatížené auto; vadný motorek ve světlometu nechá světla nízko.")

# =============================================================================
# INTERIER
# =============================================================================
SEAT = "Zaseklé kolejnice, ulomená páčka sklonu opěradla, prosezený sedák; pod sedadlem konektor airbagu (u výbav s bočními airbagy) – vlhkost = kontrolka airbagu."
for nm, y in (("ridic", 0.37), ("spolujezdec", -0.37)):
    o = tilted_box(f"Sedadlo_{nm}_sedak", "Interier", (-1.58, y, 0.46), (0.50, 0.50, 0.12), 6, "sedak na kolejnicich; odhad",
                   SEAT, bevel=0.03)
    tilted_box(f"Sedadlo_{nm}_operadlo", "Interier", (-1.90, y, 0.80), (0.10, 0.50, 0.62), -16,
               "operadlo sklonene cca 16 st.; odhad", bevel=0.03)
    tilted_box(f"Sedadlo_{nm}_oprerka", "Interier", (-2.01, y, 1.21), (0.08, 0.26, 0.18), -10, "opierka hlavy; odhad",
               bevel=0.02)
    part(f"Sedadlo_{nm}_kolejnice", "Interier",
         lambda bm, y=y: [add_box(bm, (-1.56, y + d, (FLOOR_TOP + 0.40) / 2), (0.50, 0.03, 0.40 - FLOOR_TOP))
                          for d in (-0.18, 0.18)],
         "kolejnice podelneho posuvu se stojany; odhad", SEAT)
tilted_box("Zadni_lavice_sedak", "Interier", (-2.25, 0, RAISED + 0.10), (0.48, 1.22, 0.14), 6,
           "zadni sedak na zvysene podlaze nad nadrzi; odhad", bevel=0.03)
tilted_box("Zadni_lavice_operadlo", "Interier", (-2.62, 0, 0.89), (0.10, 1.22, 0.58), -20,
           "operadlo zadni lavice, sklopne (u kombi deleni 1/3-2/3 podle vybavy) = predni stena zavazadloveho "
           "prostoru; odhad", bevel=0.03)
part("Zadni_lavice_oprerky", "Interier",
     lambda bm: [add_box(bm, (-2.75, y, 1.24), (0.07, 0.24, 0.14)) for y in (0.42, -0.42)],
     "zadni opierky hlavy; odhad")
part("Kryt_zavazadloveho_prostoru", "Interier",
     lambda bm: (add_box(bm, (-2.80, 0, 1.05), (0.07, 1.10, 0.07)),
                 add_plate(bm, [(-2.84, 0.55, 1.06), (-2.84, -0.55, 1.06), (-3.40, -0.55, 1.07), (-3.40, 0.55, 1.07)],
                           0.004, (0, 0, -1))),
     "rolovaci kryt zavazadloveho prostoru (kazeta za operadlem zadni lavice, roleta natazena k sloupkum D); "
     "kombi nema odkladaci polici sedanu; modelovane auto ji ma; odhad")
part("Oblozeni_kufru", "Interier",
     lambda bm: [add_box(bm, (-3.205, s * 0.70, 0.78), (0.33, 0.02, 0.52)) for s in (1, -1)],
     "bocni obloženi zavazadloveho prostoru (za nim objimky zadnich svitilen a vzpery); odhad",
     "Pod obložením se drží voda z netěsné svítilny nebo bočního okna.")


def dash(bm):
    add_prism(bm, [(-0.70, 1.005), (-0.92, 1.035), (-1.10, 0.99), (-1.16, 0.90), (-1.13, 0.73), (-0.97, 0.69),
                   (-0.80, 0.80), (-0.70, 0.92)], -0.75, 0.75)


dk = part("Palubni_deska", "Interier", dash,
          "palubni deska pres celou sirku od spodku celniho skla po kolena; vyrez pro schranku; odhad",
          "Pod ní jsou pojistková skříň v kabině (dvířka vlevo u nohou řidiče, příručka: 38 Trappe à fusibles), "
          "řídicí jednotky a konektory: při zatékání čelním sklem nebo kanálem na ně kape voda.")
bool_with(dk, lambda bm: add_box(bm, (-1.10, -0.42, 0.715), (0.14, 0.40, 0.17)))
part("Pristrojovy_stit", "Interier",
     lambda bm: (add_box(bm, (-1.06, 0.37, 0.96), (0.06, 0.32, 0.14)),
                 add_plate(bm, [(-0.96, 0.55, 1.045), (-0.96, 0.19, 1.045), (-1.10, 0.19, 1.04), (-1.10, 0.55, 1.04)],
                           0.01, (0, 0, 1))),
     "pristrojovy stit pred ridicem se stitkem; u verze LPG ukazatel hladiny LPG je na prepinaci; odhad",
     "Svítí kontrolka motoru – číst chyby přes OBD (adaptér Vgate do zásuvky ve schránce).")
part("Odkladaci_schranka", "Interier",
     lambda bm: (add_box(bm, (-1.06, -0.42, 0.62), (0.16, 0.38, 0.012)),
                 add_box(bm, (-1.13, -0.42, 0.715), (0.012, 0.38, 0.18)),
                 *[add_box(bm, (-1.06, -0.42 + d, 0.715), (0.16, 0.012, 0.18)) for d in (0.19, -0.19)],
                 add_box(bm, (-0.98, -0.42, 0.715), (0.012, 0.38, 0.18))),
     "odkladaci schranka spolujezdce (prirucka: 13 Boite a gants), dno Z 0.62; v jejim dne kryt OBD zasuvky; "
     "rozmer odhad",
     "Ulomený zámek víka.")
part("Stredova_konzola", "Interier",
     lambda bm: (add_prism(bm, [(-0.90, 0.95), (-1.12, 0.95), (-1.12, 0.40), (-0.85, TUN_TOP + 0.02),
                                (-0.80, 0.60)], -0.13, 0.13),
                 add_box(bm, (-1.42, 0, TUN_TOP + 0.04), (0.60, 0.20, 0.05))),
     "stredova konzola: radio, ovladani topeni, pod ni prodlouzeni na tunelu k rucni brzde se spinaci "
     "oken a prepinacem LPG; odhad",
     "Uvolněné konektory za rádiem a ovládáním topení.")

WHEEL = Vector((-1.30, 0.37, 0.93))
JOINT = COL_PASS     # column ends in the upper joint of the intermediate shaft (Podvozek_L2), at the firewall
CD = (JOINT - WHEEL).normalized()
part("Volant", "Interier",
     lambda bm: (add_torus(bm, WHEEL, CD, 0.185, 0.016),
                 add_rod(bm, WHEEL - CD * 0.03, WHEEL + CD * 0.06, 0.075, 24),
                 *[add_rod(bm, WHEEL, WHEEL + CD.cross(Vector(v)).normalized() * 0.18, 0.012, 8)
                   for v in ((0, 0, 1), (0, 1, 0), (0, -1, 0))]),
     "volant prumer cca 370 mm s airbagem, kolmy ke sloupku; prumer a poloha odhad",
     "Svítí kontrolka airbagu: opotřebený spirálový kabel pod volantem.")
part("Sloupek_rizeni", "Interier",
     lambda bm: (add_rod(bm, WHEEL + CD * 0.06, JOINT, 0.03),
                 add_box(bm, WHEEL + CD * 0.16, (0.12, 0.13, 0.11))),
     "horni sloupek rizeni s krytem prepinacu (svetla, sterace) a spinaci skrinkou; konci u prepazky "
     "v hornim kloubu mezihridele (-0.59, 0.32, 0.53) z Podvozek_L2, odtud dolu = Rizeni; sklon odhad",
     "Vůle ve sloupku nebo kloubu, vadný spínač světel/stěračů, opotřebená spínací skříňka (auto nenaskočí, "
     "vypadávají spotřebiče).")
part("Pedalovy_blok", "Interier",
     lambda bm: (add_box(bm, (FIREWALL_X - 0.06, 0.42, 0.70), (0.10, 0.30, 0.12)),
                 add_rod(bm, (-0.66, 0.30, 0.70), (-0.66, 0.56, 0.70), 0.008)),
     "konzola pedalu spojky a brzdy na prepazce za posilovacem brzd (Podvozek, Y 0.36) a koncem lanka "
     "spojky (Pohon, Y 0.45); odhad")
for nm, y, top, pad, fault, note in (
        ("Pedal_spojky", 0.50, (-0.66, 0.70), (-0.90, 0.40),
         "Vytahané nebo přetržené lanko spojky (Pohon), opotřebený čep – pedál vrže.",
         "zaveseny pedal spojky, lanko od prepazky (-0.58, 0.45, 0.62)"),
        ("Pedal_brzdy", 0.37, (-0.66, 0.70), (-0.90, 0.40),
         "Spínač brzdových světel na konzole pedálu: nesvítí brzdovky nebo nefunguje tempomat; "
         "řídicí jednotka motoru spínač také čte.",
         "zaveseny pedal brzdy v ose posilovace (Y 0.36)")):
    part(nm, "Interier",
         lambda bm, y=y, top=top, pad=pad: (
             add_rod(bm, (top[0], y, top[1]), (pad[0], y, pad[1] + 0.03), 0.01),
             add_box(bm, (pad[0] - 0.01, y, pad[1]), (0.02, 0.08, 0.07), -20)),
         note + "; odhad", fault)
part("Pedal_plynu", "Interier",
     lambda bm: (add_box(bm, (-0.70, 0.28, 0.55), (0.06, 0.08, 0.12)),            # modul se snimacem
                 add_rod(bm, (-0.71, 0.28, 0.50), (-0.92, 0.29, 0.43), 0.007),
                 add_box(bm, (-0.94, 0.29, 0.40), (0.02, 0.06, 0.10), -25)),
     "elektronicky pedal plynu: modul se snimacem polohy (2 potenciometry) na sikme casti prepazky, rameno "
     "a slapka u (-0.95, 0.30, 0.40) podle ROZHRANI.md; svazek ke snimaci = Pohon (Rizeni_motoru)",
     "Vadný snímač polohy pedálu nebo vlhký/zkorodovaný konektor: motor nereaguje na plyn, nouzový režim "
     "s volnoběhem, kontrolka motoru (chyba čidla pedálu). Při chcípání po dešti zkontrolovat konektor.")
part("Radici_paka", "Interier",
     lambda bm: (add_rod(bm, (-1.08, 0, TUN_TOP + 0.04), (-1.20, 0, 0.72), 0.008),
                 add_rod(bm, (-1.19, 0, 0.69), (-1.21, 0, 0.76), 0.026),
                 add_rod(bm, (-1.09, 0, TUN_TOP + 0.06), (-1.12, 0, 0.47), 0.05, 16, 0.02)),
     "radici paka s manzetou na tunelu za stredovou konzolou (prirucka: 27 Levier de vitesses); pata X -1.08; "
     "lanka k prevodovce (Pohon); poloha odhad",
     "Vůle a nepřesné řazení (opotřebená kulisa, vytahaná lanka), roztržená manžeta.")
part("Paka_rucni_brzdy", "Interier",
     lambda bm: (add_box(bm, (-1.52, 0, TUN_TOP + 0.08), (0.10, 0.06, 0.04)),
                 add_rod(bm, (-1.50, 0, TUN_TOP + 0.09), (-1.80, 0, 0.53), 0.014),
                 add_rod(bm, (-1.70, 0, 0.505), (-1.83, 0, 0.54), 0.022)),
     "paka rucni brzdy na tunelu mezi prednimi sedadly (prirucka: 25 Frein a main), cep vpredu; odhad",
     "Vytahaná lanka – páka jde moc vysoko, ruční brzda nedrží; zarezlá lanka u zadních bubnů.")
part("Packa_otevirani_kapoty", "Interier",
     lambda bm: add_box(bm, (-1.00, 0.70, 0.50), (0.05, 0.03, 0.09)),
     "packa odjisteni kapoty vlevo u nohou ridice (prirucka: 34 Commande de deverrouillage du capot); "
     "presna poloha odhad",
     "Natažené nebo zarezlé lanko – kapota se neodjistí.")
part("OBD_zasuvka", "Interier",
     lambda bm: (add_box(bm, (-1.06, -0.30, 0.605), (0.045, 0.05, 0.025)),
                 add_box(bm, (-1.06, -0.30, 0.628), (0.08, 0.09, 0.004))),
     "diagnosticka zasuvka OBD-II (J1962, 16 pinu) na dne odkladaci schranky spolujezdce za krytem "
     "(klavkarr: Logan 2 2012-2016); otvor smeruje nahoru do schranky - adapter Vgate se zasune shora a "
     "schranka zustane zavrena; poloha ve schrance odhad",
     "Adaptér se nepřipojí: spálená pojistka napájení zásuvky (pin 16), zkorodované piny, chybí kostra "
     "(piny 4/5). Adaptér nechaný v zásuvce trvale vybíjí baterii – po jízdě vytáhnout.", SRC_OBD, 2)
part("LPG_prepinac", "Interier",
     lambda bm: (add_box(bm, (-1.30, 0.045, TUN_TOP + 0.075), (0.07, 0.035, 0.012)),
                 *[add_box(bm, (-1.30 + 0.012 * (k - 2), 0.045, TUN_TOP + 0.082), (0.006, 0.008, 0.003))
                   for k in range(5)]),
     "prepinac benzin/LPG s ukazatelem hladiny LPG (4 zelene + 1 cervena LED) a kontrolkami rezimu "
     "(zluta = benzin, zelena = LPG) na stredove konzole mezi radici pakou a pakou rucni brzdy "
     "(prirucka: 26 Commande GPL); strana a presna poloha odhad - overit na aute",
     "Nepřepne na LPG: motor ještě studený (zelená bliká a čeká), prázdná nádrž LPG, spálená pojistka "
     "okruhu LPG v motorovém prostoru (příručka: boîtier B), vadný ventil/reduktor; při poruše přepne "
     "sám na benzin. Svítí žlutá a bliká zelená s pípáním = porucha systému LPG, do servisu.",
     SRC_LPG, 2)

# Two often-needed parts get a signal colour so they stand out in the renders.
HIGHLIGHT = c.material("Interier_hledany_dil", (0.95, 0.15, 0.55, 1.0))
for nm in ("OBD_zasuvka", "LPG_prepinac"):
    bpy.data.objects[nm].data.materials.clear()
    bpy.data.objects[nm].data.materials.append(HIGHLIGHT)


def closeup(path, centre, dist, view, hide=("Karoserie", "Skla"), hide_objs=()):
    """Render like c.preview, but aimed at one region instead of framing everything."""
    scene = bpy.context.scene
    hidden = [o for n in hide for o in bpy.data.collections[n].all_objects if not o.hide_render]
    hidden += [bpy.data.objects[n] for n in hide_objs if not bpy.data.objects[n].hide_render]
    for o in hidden:
        o.hide_render = True
    cam = bpy.data.objects.new("CloseCam", bpy.data.cameras.new("CloseCam"))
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
c.save(os.path.join(ROOT, "parts", "Karoserie_L2.blend"))
print("Karoserie_L2 OK", {n: len(cols[n].objects) for n in GROUP},
      "L2:", sum(1 for o in bpy.data.objects if o.get("level") == 2))

if "--no-render" not in sys.argv:
    R = lambda n: os.path.join(ROOT, "renders", n)  # noqa: E731
    c.preview(R("Karoserie_L2.png"))
    c.preview(R("Karoserie_L2_bok.png"), view=(0.0, -1.0, 0.02))
    c.preview(R("Karoserie_L2_zadek.png"), view=(-1.0, 1.1, 0.5))
    c.preview(R("Karoserie_L2_zadek_34.png"), view=(-1.0, -0.9, 0.35))
    c.preview(R("Karoserie_L2_zadek_primo.png"), view=(-1.0, 0.0, 0.08))
    c.preview(R("Karoserie_L2_predek.png"), view=(1.0, 0.25, 0.25))
    c.preview(R("Karoserie_L2_shora.png"), view=(0.0, -0.001, 1.0), distance=3.0)
    c.preview(R("Karoserie_L2_spodek.png"), view=(0.35, -0.45, -1.0))
    c.preview(R("Karoserie_L2_pruhled.png"), view=(0.6, -0.8, 1.0), hide=("Karoserie", "Skla"))
    seats = [f"Sedadlo_{n}_{p}" for n in ("ridic", "spolujezdec") for p in ("sedak", "operadlo", "oprerka", "kolejnice")]
    closeup(R("Karoserie_L2_ridic.png"), (-0.95, 0.30, 0.62), 1.7, (-0.45, -1.0, 0.35), hide_objs=seats)
    closeup(R("Karoserie_L2_lpg.png"), (-1.15, -0.12, 0.55), 1.5, (-0.9, -0.7, 1.0),
            hide_objs=seats + ["Palubni_deska", "Pristrojovy_stit"])
    closeup(R("Karoserie_L2_kufr.png"), (-3.10, 0.0, 0.70), 3.2, (-0.9, -0.6, 1.1),
            hide=("Skla",), hide_objs=["Vyklopne_dvere", "Strecha", "Kryt_zavazadloveho_prostoru",
                                       "Stresni_nosic_L", "Stresni_nosic_P", "Ram_strechy_P",
                                       "Sloupek_D_P", "Bocnice_zadni_P", "Naraznik_zadni", "Zadni_celo"])
    closeup(R("Karoserie_L2_obd.png"), (-1.06, -0.42, 0.62), 0.9, (-0.4, -0.1, 1.0),
            hide_objs=seats + ["Palubni_deska", "Pristrojovy_stit"])
