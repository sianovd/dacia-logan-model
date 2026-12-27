"""Level 3, work package GearboxExhaust: systems Clutch_Gearbox and Exhaust of the Dacia Logan MCV II
1.2 16V (D4F 732/734, factory LPG), self-contained (does not load the L2 file).

Builds the JH3 gearbox casing (clutch housing with the differential, mechanism casing, fifth-gear
housing), the clutch (disc, cover, release bearing, fork, cable), the two gear-change cables, drain and
filler plugs, both driveshafts with their joints, boots and nuts, and the exhaust from the manifold to
the tailpipe (catalyst, flexible joint, middle silencer, rear silencer, clamps, hangers, heat shields,
lambda bosses). Sources per part are in each object's `source`; dimensions in
reference/L3_GearboxExhaust.csv; per-part state in status/L3_GearboxExhaust.md.

Run:  blender -b --factory-startup --python scripts/GearboxExhaust_L3.py
Out:  parts/GearboxExhaust_L3.blend, renders/GearboxExhaust_L3*.png

Fixed points kept from INTERFACES.md and the other packages: crankshaft axis X 0.22 Z 0.40 (Motor),
differential (0.04, 0.30, 0.30) with the inner joints at Y 0.40 (left) and 0.20 (right), front hubs
(0, +-TRACK_FRONT/2, WHEEL_RADIUS) (FrontAxle), clutch cable end on the firewall (-0.58, 0.45, 0.62),
lambda sensor tips of Engine_control (upstream (0.075, -0.10, 0.49), downstream (0.035, -0.06, 0.345)),
rear end of the car X -3.676.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
PACKAGE = "GearboxExhaust"
SYSTEMS = c.PACKAGES[PACKAGE]
ESTIMATE = "estimate"

# --- sources --------------------------------------------------------------------------------------
RB = "https://www.renaultbook.ru/en/Logan/2/"
RB_EXHMAN = RB + "power/exhaust/vypusknoy-kollektor-dvigatelya-d4f-1-2-l"
RB_EXH = RB + "power/exhaust/vyhlopnoy-truboprovod"
RB_CUT = RB + "power/exhaust/remont-nerazemnogo-vyhlopnogo-truboprovoda"
RB_AIRBOX = RB + "power/exhaust/block-vozdushnogo-filtra-dvigatel-d4f-1-2-l"
RB_GB_PARTS = RB + "transmission/gearbox/komponenty-korobki-peredach"
RB_GB_SPEC = RB + "transmission/gearbox/specifikaciya-korobki-peredach"
RB_GB_OIL = RB + "transmission/gearbox/zamena-masla-v-korobke-peredach"
RB_GB_ID = RB + "transmission/gearbox/identifikacionnye-dannye-korobki-peredach"
RB_CL = RB + "transmission/clutch/sceplenie-obschie-svedeniya"
RB_CL_CABLE = RB + "transmission/clutch/trosovyy-supply-scepleniya"
RB_SH_L = RB + "transmission/shaft/peredniy-levyy-privodnoy-val"
RB_SH_R = RB + "transmission/shaft/peredniy-pravyy-privodnoy-val"
CL_KIT = ("https://www.winparts.co.uk/drivetrain-suspension/clutches/clutch-plate-clutch-kits/c843/"
          "clutch-kit-adr163024-blue-print/p1086187.html (Blue Print ADR163024 180 mm); "
          "https://www.winparts.co.uk/drivetrain-suspension/clutches/clutch-plate-clutch-kits/c843/"
          "clutch-kit-luk-repset-pro-618-3086-34/p409647.html (LuK 618 3086 34, 180 mm, 26 teeth)")
SHIFT_CABLE = ("https://www.winparts.co.uk/drivetrain-suspension/transmission/clutch-rod/c712/cable-gear/p1655653.html "
               "(Linex 10.44.04 = OE 349017122R, 2 cables 1004 / 941 mm, Logan MCV II D4F 732/734)")
CLUTCH_CABLE = ("https://www.autodoc.co.uk/abs/12877567 (A.B.S. K27640, OE 6001546867 / 8200215961, 1133 mm; "
                "listed mainly for Logan I - not verified for MCV II)")
JH3_D4F = ("https://www.der-ersatzteile-profi.de/artikel/kupplungssatz-a4960168 (criterion Getriebetyp JH3.0## "
           "for Logan II 1.2 D4F 732)")
CAT_790 = ("https://www.autodoc.co.uk/as/14937328 (AS 30226, OE 200288788R, length 790 mm, Logan II 1.2 16V); "
           "https://www.autoteileprofi.de/dacia-ersatzteile/logan-mcv-ii/133887/10147/katalysator (AS 30226 790 "
           "mm for Logan MCV II 1.2 LPG); "
           "https://www.winparts.co.uk/exhaust-system/exhaust/catalytic-converter/c19/catalyst/p1998479.html (AS "
           "30808, OE 200289190R Euro 6, 800 mm); against it https://shop.dpf-fixer.co.uk/products/eec-da6007t "
           "(EEC DA6007T 990 mm)")
REAR_1400 = ("https://www.winparts.co.uk/exhaust-system/exhaust/exhaust-backbox/c1744/end-silencer-easy2fit-kit-set-with-mounting-parts/p1575320.html "
             "(Hella 8LD366034-551, OE 200104223R, Logan II and Logan MCV II D4F 732/734; equivalent Walker "
             "24549); Walker 24549 length 1400 mm (carparts247.co.uk/walker-310229950.html, seller's figure)")
SHAFT_LEN = ("https://www.autodoc.co.uk/gsp/9379616 (left 662-664 mm, seller's figure); "
             "https://spareto.com/products/gsp-drive-shaft/250489 (GSP 250489, 910 mm, OE 391000262R, side not "
             "stated)")

c.reset_scene()
cols = {n: c.collection(n) for n in SYSTEMS}
mats = {n: c.material(n) for n in SYSTEMS}
m_steel = c.material("PV_Steel", (0.50, 0.50, 0.53, 1.0), metallic=0.8, roughness=0.35)
m_alu = c.material("PV_Aluminium", (0.70, 0.71, 0.73, 1.0), metallic=0.6, roughness=0.45)
m_rubber = c.material("PV_Rubber", (0.06, 0.06, 0.06, 1.0), roughness=0.9)
m_inox = c.material("PV_Stainless", (0.62, 0.60, 0.56, 1.0), metallic=0.85, roughness=0.3)
m_cat = c.material("PV_Catalyst", (0.55, 0.45, 0.35, 1.0), metallic=0.7, roughness=0.4)
m_hot = c.material("PV_Manifold", (0.35, 0.25, 0.20, 1.0), metallic=0.6, roughness=0.6)
m_cable = c.material("PV_Cable", (0.03, 0.03, 0.03, 1.0), roughness=0.6)
m_plug = c.material("PV_Plug", (0.95, 0.75, 0.10, 1.0), metallic=0.5)   # yellow: plugs turned during home service
m_lining = c.material("PV_Trim", (0.35, 0.25, 0.18, 1.0), roughness=0.9)
m_mark = c.material("PV_Badge", (0.95, 0.10, 0.10, 1.0))
m_seal = c.material("PV_Seal", (0.30, 0.30, 0.32, 1.0), metallic=0.3)

CX, CZ = 0.22, 0.40                 # crankshaft = gearbox input shaft axis (INTERFACES)
DIFF = Vector((0.04, 0.30, 0.30))   # differential axis point (INTERFACES)
SEC = (0.125, 0.31)                 # secondary shaft axis (X, Z), estimate
HUB_L = Vector((0.0, c.TRACK_FRONT / 2, c.WHEEL_RADIUS))
HUB_R = Vector((0.0, -c.TRACK_FRONT / 2, c.WHEEL_RADIUS))


# =================================================================================================
# mesh helpers (all parts are meshes, so measurement and the clash check see real geometry)
# =================================================================================================
def frame(d):
    d = Vector(d).normalized()
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = d.cross(ref).normalized()
    v = d.cross(u).normalized()
    return d, u, v


def add_lathe(bm, a, b, profile, seg=32, su=1.0, sv=1.0, up=None):
    """Solid of revolution along a->b. profile: [(t, r)], t in metres from a. su/sv scale the section
    (oval). up: optional vector giving the direction of the sv axis."""
    a, b = Vector(a), Vector(b)
    d, u, v = frame(b - a)
    if up is not None:
        v = (Vector(up) - d * Vector(up).dot(d)).normalized()
        u = d.cross(v).normalized()
    rings = []
    for t, r in profile:
        o = a + d * t
        if r <= 1e-6:
            rings.append([bm.verts.new(o)])
            continue
        rings.append([bm.verts.new(o + u * (r * su * math.cos(2 * math.pi * k / seg))
                                   + v * (r * sv * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
    for r0, r1 in zip(rings, rings[1:]):
        if len(r0) == 1 and len(r1) == 1:
            continue
        if len(r0) == 1:
            for k in range(seg):
                bm.faces.new((r0[0], r1[k], r1[(k + 1) % seg]))
        elif len(r1) == 1:
            for k in range(seg):
                bm.faces.new((r0[(k + 1) % seg], r0[k], r1[0]))
        else:
            for k in range(seg):
                bm.faces.new((r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]))
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])


def add_cyl(bm, a, b, r, seg=24):
    add_lathe(bm, a, b, [(0, r), ((Vector(b) - Vector(a)).length, r)], seg)


def add_box(bm, lo, hi):
    res = bmesh.ops.create_cube(bm, size=1.0)
    ctr = [(p + q) / 2 for p, q in zip(lo, hi)]
    for vv in res["verts"]:
        vv.co = Vector((vv.co.x * (hi[0] - lo[0]) + ctr[0], vv.co.y * (hi[1] - lo[1]) + ctr[1],
                        vv.co.z * (hi[2] - lo[2]) + ctr[2]))


def add_hull(bm, pts):
    tmp = bmesh.new()
    vs = [tmp.verts.new(p) for p in pts]
    bmesh.ops.convex_hull(tmp, input=vs)
    me = bpy.data.meshes.new("_hull")
    tmp.to_mesh(me)
    tmp.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def circle_pts(cx, cz, r, y, n=28):
    return [(cx + r * math.cos(2 * math.pi * k / n), y, cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def smooth_path(pts, n=8):
    """Catmull-Rom through the control points; returns a dense polyline."""
    P = [Vector(p) for p in pts]
    if len(P) < 3:
        return P
    ext = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    out.append(P[-1])
    return out


def path_len(poly):
    return sum((b - a).length for a, b in zip(poly, poly[1:]))


def cut_path(poly, s0, s1):
    """Sub-polyline between arc lengths s0 and s1."""
    out, s = [], 0.0
    for a, b in zip(poly, poly[1:]):
        L = (b - a).length
        for sx in (s0, s1):
            if s <= sx <= s + L and L > 0:
                out.append(a.lerp(b, (sx - s) / L))
        if s0 < s + L and s + L < s1:
            out.append(b)
        s += L
    out = sorted(set((round(p.x, 6), round(p.y, 6), round(p.z, 6)) for p in out),
                 key=lambda q: _arc(poly, Vector(q)))
    return [Vector(q) for q in out]


def _arc(poly, q):
    best, s, bs = 1e9, 0.0, 0.0
    for a, b in zip(poly, poly[1:]):
        L = (b - a).length
        if L == 0:
            continue
        t = max(0.0, min(1.0, (q - a).dot(b - a) / (L * L)))
        dist = (a.lerp(b, t) - q).length
        if dist < best:
            best, bs = dist, s + t * L
        s += L
    return bs


def at_arc(poly, sx):
    s = 0.0
    for a, b in zip(poly, poly[1:]):
        L = (b - a).length
        if s + L >= sx:
            return a.lerp(b, (sx - s) / L if L else 0), (b - a).normalized()
        s += L
    return poly[-1], (poly[-1] - poly[-2]).normalized()


def add_sweep(bm, poly, r, seg=16):
    """Round tube along a polyline (parallel-transport frames), capped."""
    poly = [Vector(p) for p in poly]
    tangents = []
    for i in range(len(poly)):
        a = poly[max(0, i - 1)]
        b = poly[min(len(poly) - 1, i + 1)]
        tangents.append((b - a).normalized())
    _, u, _ = frame(tangents[0])
    rings = []
    for p, t in zip(poly, tangents):
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        rings.append([bm.verts.new(p + u * r * math.cos(2 * math.pi * k / seg) + v * r * math.sin(2 * math.pi * k / seg))
                      for k in range(seg)])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def make(name, system, build, mat=None, level=1, source=ESTIMATE, note="", faults="", smooth=True):
    bm = bmesh.new()
    build(bm)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    cols[system].objects.link(o)
    o.data.materials.append(mat or mats[system])
    c.tag(o, system, level, source, note, faults)
    return o


def bellows(length, r_big, r_small, folds, small_first=False):
    """Boot profile: folds shrinking from the big end to the small end."""
    prof, n = [], folds * 2
    for i in range(n + 1):
        t = i / n
        base = r_big + (r_small - r_big) * t
        rr = base * (1.0 if i % 2 == 0 else 0.86)
        prof.append((length * t, rr))
    if small_first:
        prof = [(length - t, r) for t, r in reversed(prof)]
    head = [(0.0, prof[0][1] * 0.97)]
    tail = [(length, prof[-1][1] * 0.97)]
    return head + prof[1:-1] + tail


# =================================================================================================
# CLUTCH AND GEARBOX
# =================================================================================================
S = "Clutch_Gearbox"
GB_NOTE = ("JH3 gearbox (5-speed, transverse, to the left of the engine); type JH3 for the D4F per the catalogue "
           "criterion; case in two parts: clutch housing (with half of the differential, item 70 renaultbook) + "
           "mechanism casing and 5th gear cover (item 67); outline estimate from JH photos (Clio/Logan)")


def bell(bm):
    # clutch housing: wide bell at the engine face narrowing to the gearbox joint face (Y 0.20)
    # flywheel radius 0.14 (Motor) + wall; top flattened under the top hose / sensor connectors (Z 0.552),
    # front flattened for the starter cables (X 0.372)
    # and sloped down at the front-top for the TDC sensor connector, bottom left open for the flywheel cover
    clip = lambda q: (min(q[0], 0.368), q[1], max(0.252, min(q[2], 0.552 - max(0.0, q[0] - 0.26))))  # noqa: E731
    pts = circle_pts(CX, CZ, 0.170, 0.127, 40) + circle_pts(CX, CZ, 0.170, 0.137, 40)
    pts += circle_pts(CX, CZ, 0.150, 0.200, 32) + circle_pts(SEC[0] + 0.01, SEC[1] + 0.01, 0.06, 0.200, 16)
    add_hull(bm, [clip(q) for q in pts])
    # bolt flange lugs around the engine face (below the flattened top)
    for ang in (15, 140, 200, 340):
        a = math.radians(ang)
        p = clip((CX + 0.176 * math.cos(a), 0.130, CZ + 0.176 * math.sin(a)))
        add_cyl(bm, (p[0], 0.127, p[2]), (p[0], 0.150, p[2]), 0.011, 12)


make("Housing_clutch", S, bell, m_alu, 1, f"{RB_GB_PARTS} (clutch housing 70); {ESTIMATE} of shape",
     GB_NOTE + "; bell round the flywheel and clutch, bolted to the block (bolts round the flange, size not "
               "verified); opening for the fork shaft on top, starter mounting face at the front",
     "Cracked bell housing bolt lug (after an impact or loosening): knocking when pulling away, oil leak between "
     "engine and gearbox. Oil dripping from the bell housing joint = leaking crankshaft or input shaft oil seal - "
     "oil on the friction plate = clutch slip.")


def case(bm):
    a = circle_pts(CX, CZ, 0.100, 0.200, 28) + circle_pts(CX, CZ, 0.095, 0.420, 28)
    a += circle_pts(SEC[0], SEC[1], 0.085, 0.200, 24) + circle_pts(SEC[0], SEC[1], 0.080, 0.420, 24)
    add_hull(bm, a)
    # differential half: bottom flattened at Z 0.222 above the subframe and the lower-arm bushes
    flat = lambda q: (q[0], q[1], max(q[2], 0.222))   # noqa: E731
    d = circle_pts(DIFF.x, DIFF.z, 0.100, 0.200, 32) + circle_pts(DIFF.x, DIFF.z, 0.095, 0.400, 32)
    d += circle_pts(SEC[0], SEC[1], 0.080, 0.200, 16) + circle_pts(SEC[0], SEC[1], 0.080, 0.400, 16)
    add_hull(bm, [flat(q) for q in d])
    # stiffening ribs on the outside of the differential half
    for k in range(5):
        y = 0.23 + k * 0.04
        add_box(bm, (DIFF.x - 0.115, y - 0.004, DIFF.z - 0.03), (DIFF.x - 0.095, y + 0.004, DIFF.z + 0.05))
    # boss for the gearbox mount studs (the mount itself = Motor, Mount_gearbox_left)
    add_box(bm, (0.12, 0.418, 0.47), (0.18, 0.465, 0.505))


make("Gearbox_JH3", S, case, m_alu, 1, f"{JH3_D4F}; {RB_GB_PARTS}; {RB_GB_SPEC} (JH3 ratios); shape {ESTIMATE}",
     GB_NOTE + "; input shaft on the crankshaft axis, secondary shaft behind it and lower, differential at the "
               "rear bottom (axis 0.04/0.30 per INTERFACES); oil TRJ 75W-80 (renaultbook for JH), quantity not "
               "verified (2.35-3.26 l per cararac); label with type and suffix on the case",
     "Low oil (leak round the driveshaft oil seals, drain plug): whine, stiff gear change, finally seized "
     "bearings. Check: inspect the case from below for oil, the level at the filler plug (oil should reach the "
     "opening). Worn synchromesh: second/third gear grates when cold.")


make("Gearbox_cover_5_gear", S,
     lambda bm: add_hull(bm, circle_pts(CX, CZ, 0.075, 0.418, 24) + circle_pts(CX, CZ, 0.060, 0.468, 24)
                         + circle_pts(SEC[0], SEC[1], 0.068, 0.418, 20) + circle_pts(SEC[0], SEC[1], 0.055, 0.465, 20)),
     m_alu, 1, f"{RB_GB_PARTS} (5th gear cover 67, bolts 69); {ESTIMATE}",
     "5th gear cover at the left end of the gearbox (behind the left wheel arch)",
     "Leaking cover gasket: oil at the left end of the gearbox. Under the cover is 5th gear (on the JH, fifth "
     "jumping out after wear is known).")


def diff(bm):
    # crown wheel and cage inside the casing (visible with the casing hidden)
    add_lathe(bm, (DIFF.x, 0.21, DIFF.z), (DIFF.x, 0.39, DIFF.z),
              [(0, 0.04), (0.04, 0.06), (0.06, 0.078), (0.085, 0.078), (0.10, 0.06), (0.18, 0.04)], 36)


make("Differential", S, diff, m_steel, 1, "INTERFACES.md (axis 0.04/0.30); dimensions " + ESTIMATE,
     "differential with crown wheel inside the clutch/gearbox case; left output with side gear for the tripod (Y "
     "0.40), right with splined output and oil seal (Y 0.20)",
     "Worn-out differential bearings: humming that changes when turning. Leaking output seals: oil on the "
     "driveshaft joints.")

# --- plugs, switch, plate, studs -------------------------------------------------------------------
make("Gearbox_drain_bolt", S,
     lambda bm: (add_cyl(bm, (DIFF.x - 0.090, 0.33, 0.245), (DIFF.x - 0.105, 0.33, 0.245), 0.012, 16),
                 add_box(bm, (DIFF.x - 0.110, 0.326, 0.241), (DIFF.x - 0.105, 0.334, 0.249))),
     m_plug, 1, f"{RB_GB_PARTS} (drain plug 71 with magnet 72); {RB_GB_OIL} (8 mm square, Mot. 1018, 25 Nm); "
                "position at the rear bottom of the differential housing estimate",
     "gearbox oil drain plug with magnet, low on the rear side of the differential housing (towards the "
     "bulkhead); 8 mm square (spanner Mot. 1018 or 8 mm square bit), tighten to 25 Nm; before draining undo the "
     "filler plug first",
     "Metal filings on the magnet = worn bearings/synchros. Leaking plug: drops of oil under the gearbox. Clean "
     "the magnet when changing the oil.")
make("Gearbox_filler_bolt", S,
     lambda bm: (add_cyl(bm, (SEC[0] + 0.083, 0.36, SEC[1] - 0.01), (SEC[0] + 0.098, 0.36, SEC[1] - 0.01), 0.013, 16),
                 add_box(bm, (SEC[0] + 0.098, 0.356, SEC[1] - 0.014), (SEC[0] + 0.104, 0.364, SEC[1] - 0.006))),
     m_plug, 1, f"{RB_GB_PARTS} (filler plug 61); {RB_GB_OIL} (fill until oil runs out of the filler hole); "
                "position estimate",
     "combined oil filler and level plug on the front side of the mechanism casing (towards the radiator); level "
     "= lower edge of the hole (renaultbook: fill until oil starts to run out)",
     "Level check: car level, loosen the plug - a few drops should come out. Nothing = top up with TRJ 75W-80 "
     "oil.")
make("Gearbox_switch_reversing", S,
     lambda bm: (add_cyl(bm, (0.205, 0.435, 0.465), (0.205, 0.435, 0.492), 0.011, 6),
                 add_cyl(bm, (0.205, 0.435, 0.492), (0.205, 0.435, 0.512), 0.009, 16)),
     m_steel, 1, f"{RB_GB_PARTS} (reversing light switch 65 with sealing ring 66); position {ESTIMATE}",
     "reversing light switch in the gearbox case; connector and cable belong to the harness (Electrics)",
     "Reversing lights do not work: faulty switch or corroded connector; the switch unscrews (~22 mm spanner, not "
     "verified) - beware of oil running out.")
make("Gearbox_label", S, lambda bm: add_box(bm, (0.255, 0.33, 0.488), (0.300, 0.39, 0.4905)), m_steel, 1,
     f"{RB_GB_ID} (label with type, suffix, manufacturer and number); position {ESTIMATE}",
     "gearbox identification label: type (JH3), suffix (e.g. JH3 1xx), manufacturer, serial number - parts are "
     "ordered and ratios determined by the suffix",
     "Label rusty or smeared with oil - clean it, photograph it for ordering parts.")
make("Gearbox_studs_mount", S,
     lambda bm: [add_cyl(bm, (x, y, 0.505), (x, y, 0.538), 0.005, 10) for x, y in ((0.135, 0.432), (0.165, 0.455))],
     m_steel, 1, ESTIMATE,
     "studs on the case under the left power unit mounting (mounting = Engine, Mount_gearbox_left)",
     "Broken or loose mounting bracket: the gearbox rocks when pulling away, the gear change clicks.")
make("Breather_gearbox", S,
     lambda bm: add_sweep(bm, smooth_path([(0.17, 0.30, 0.490), (0.12, 0.26, 0.60), (0.10, 0.18, 0.69),
                                           (0.105, 0.12, 0.745), (0.12, 0.05, 0.757)]), 0.004, 10),
     m_rubber, 2, f"{RB_GB_PARTS} (breather 64); {RB_AIRBOX} (gearbox breather hose to the filter housing)",
     "gearbox breather: hose from the top of the case to the air filter housing; runs behind the ignition coil (X "
     "< 0.16, not across the coil and HT leads); position of the end at the filter estimate",
     "Blocked or kinked breather: pressure in the case pushes oil out through the seals. When removing the filter "
     "housing do not forget to refit the hose.")

# --- clutch ------------------------------------------------------------------------------------------
def disc(bm):
    add_lathe(bm, (CX, 0.131, CZ), (CX, 0.139, CZ), [(0, 0.0), (0, 0.090), (0.008, 0.090), (0.008, 0.0)], 48)
    add_lathe(bm, (CX, 0.126, CZ), (CX, 0.150, CZ), [(0, 0.0), (0, 0.028), (0.024, 0.028), (0.024, 0.0)], 26)
    for k in range(6):   # torsion damper springs
        a = 2 * math.pi * k / 6
        p = Vector((CX + 0.045 * math.cos(a), 0.142, CZ + 0.045 * math.sin(a)))
        t = Vector((-math.sin(a), 0, math.cos(a)))
        add_cyl(bm, p - t * 0.014, p + t * 0.014, 0.007, 10)


make("Friction_disc_clutch", S, disc, m_lining, 2, f"{CL_KIT}; {RB_CL} (dry single-plate)",
     "clutch friction plate diameter 180 mm, hub with 26 splines onto the input shaft, torsion springs; sits "
     "between the flywheel (Engine) and the pressure plate",
     "Worn or oil-contaminated friction plate: slips under acceleration in the higher gears (revs rise, the car "
     "does not accelerate), smell of burnt lining. Replacement = remove the gearbox; replace the whole kit "
     "(friction plate, pressure plate, bearing).")


def cover(bm):
    add_lathe(bm, (CX, 0.139, CZ), (CX, 0.168, CZ),
              [(0, 0.0), (0, 0.108), (0.006, 0.108), (0.018, 0.100), (0.020, 0.06), (0.029, 0.03), (0.029, 0.0)], 48)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.26
        p = (CX + 0.103 * math.cos(a), 0.139, CZ + 0.103 * math.sin(a))
        add_cyl(bm, p, (p[0], 0.131, p[2]), 0.005, 8)


make("Pressure_plate", S, cover, m_steel, 1, f"{RB_CL}; cover diameter {ESTIMATE} (for the 180 mm plate)",
     "pressure plate (clutch cover) with diaphragm spring, 6 bolts into the flywheel (size and torque not "
     "verified, undo crosswise gradually)",
     "Weak diaphragm spring or worn fingers: the clutch slips or does not disengage (gears grate).")
make("Clutch_release_bearing", S,
     lambda bm: add_lathe(bm, (CX, 0.168, CZ), (CX, 0.192, CZ),
                          [(0, 0.0), (0, 0.032), (0.012, 0.034), (0.024, 0.026), (0.024, 0.0)], 32),
     m_steel, 1, f"{RB_CL} (release bearing on the guide sleeve, operated by the fork)",
     "release bearing slides on the guide tube, presses on the fingers of the diaphragm spring",
     "Humming or squealing with the pedal pressed = bearing; replaced with the clutch.")
make("Clutch_guide_tube", S,
     lambda bm: add_lathe(bm, (CX, 0.165, CZ), (CX, 0.215, CZ), [(0, 0.0), (0, 0.022), (0.05, 0.022), (0.05, 0.0)], 24),
     m_alu, 1, ESTIMATE, "release bearing guide tube on the gearbox case (round the input shaft)",
     "Seized bearing on the guide tube: stiff pedal, the clutch does not return fully.")


def fork(bm):
    add_cyl(bm, (0.262, 0.200, 0.440), (0.262, 0.200, 0.568), 0.008, 12)     # vertical fork shaft
    add_hull(bm, [(0.262, 0.19, 0.44), (0.262, 0.21, 0.44), (0.235, 0.175, 0.41), (0.235, 0.18, 0.39),
                  (0.250, 0.180, 0.43)])                                      # fork finger on the bearing
    add_box(bm, (0.255, 0.200, 0.555), (0.270, 0.282, 0.566))                 # lever on top
    add_cyl(bm, (0.262, 0.278, 0.555), (0.262, 0.278, 0.570), 0.007, 12)      # cable end eye


make("Release_fork_clutch", S, fork, m_steel, 1, f"{RB_CL} (fork operated by the cable); {ESTIMATE} of position and "
                                             "shape",
     "clutch fork on a vertical shaft in the bell housing; lever on top, cable eye at its end",
     "Worn fork shaft bush: the pedal drags, the clutch does not fully disengage. Cracked fork: the pedal drops "
     "to the floor.")
make("Clutch_bracket_cable", S,
     lambda bm: (add_box(bm, (0.140, 0.268, 0.465), (0.152, 0.290, 0.572)),
                 add_cyl(bm, (0.152, 0.279, 0.562), (0.132, 0.279, 0.562), 0.008, 12)),
     m_steel, 1, f"{RB_CL_CABLE} (cable bracket 2/3 and outer cable stop); position {ESTIMATE}",
     "bracket and outer cable stop of the clutch cable on the gearbox",
     "Cracked bracket: the pedal has no resistance, the clutch does not disengage.")

CL_PTS = [(0.262, 0.279, 0.562), (0.140, 0.279, 0.562), (0.02, 0.33, 0.575), (-0.15, 0.41, 0.53),
          (-0.40, 0.415, 0.50), (-0.53, 0.418, 0.56), (-0.58, 0.45, 0.62)]
CL_POLY = smooth_path(CL_PTS)
make("Cable_clutch", S, lambda bm: add_sweep(bm, CL_POLY, 0.0045, 10), m_cable, 1,
     f"{RB_CL_CABLE} (cable from the cabin through the bulkhead to the fork, holders along the way); "
     f"{CLUTCH_CABLE}; end at the bulkhead INTERFACES; route estimate",
     "clutch cable (Bowden) from the pedal through the bulkhead grommet, under the brake booster and round the "
     "ABS to the bracket on the gearbox and to the fork lever; route length in the model ~{:.2f} m".format(path_len(CL_POLY)),
     "Frayed or binding cable: stiff, jerky pedal, then it snaps and the clutch cannot be disengaged (the car "
     "drives only by starting in gear). Check: the pedal moves smoothly and returns by itself; cable at the fork "
     "not frayed.")
# --- gear change cables --------------------------------------------------------------------------------
make("Gearbox_levers_shift", S,
     lambda bm: (add_cyl(bm, (0.060, 0.330, 0.390), (0.060, 0.330, 0.505), 0.012, 14),
                 add_box(bm, (0.015, 0.324, 0.495), (0.063, 0.336, 0.505)),
                 add_box(bm, (0.054, 0.330, 0.470), (0.066, 0.370, 0.480))),
     m_steel, 1, f"{RB_GB_PARTS} (shaft and detent of the selector mechanism 47/48); {ESTIMATE}",
     "selector mechanism levers on the gearbox: select (choosing the gate) and shift (engaging the gear), the "
     "cable end fittings clip onto them",
     "Worn ball joint end or bush on the lever: play in the gear lever, cannot find the gear. The end fitting "
     "clips on/is levered off with a screwdriver.")
make("Gearbox_bracket_cables_shift", S,
     lambda bm: (add_box(bm, (-0.020, 0.310, 0.385), (-0.008, 0.380, 0.500)),
                 add_box(bm, (-0.020, 0.310, 0.385), (0.040, 0.380, 0.392))),
     m_steel, 1, ESTIMATE, "outer cable stop bracket of the gear-change cables on the gearbox case (retaining clips)",
     "Fallen-out outer cable clip: gears cannot be engaged or are shifted out of place.")

SH_PTS = [[(0.015, 0.335 + dy, 0.497), (-0.014, 0.335 + dy, 0.480), (-0.10, 0.22 + dy, 0.43),
           (-0.20, 0.11 + dy, 0.388), (-0.30, 0.10 + dy, 0.382), (-0.45, 0.09 + dy, 0.35), (-0.62, 0.085 + dy, 0.335), (-0.80, 0.08 + dy, 0.34),
           (-1.00, 0.06 + dy, 0.35), (-1.10, 0.02 + dy, 0.40)] for dy in (0.0, 0.025)]
SH_POLY = [smooth_path(p) for p in SH_PTS]
for k, poly in enumerate(SH_POLY, 1):
    role = "selector (gate)" if k == 1 else "shift (engagement)"
    make(f"Cable_shift_{k}", S, lambda bm, poly=poly: add_sweep(bm, poly, 0.0055, 10), m_cable, 2,
         f"{SHIFT_CABLE}; route {ESTIMATE}",
         f"gear-change cable {role} from the levers on the gearbox above the steering rack, under the sloping "
         "bulkhead into the tunnel to the gear lever (Interior). Catalogue: 2 cables 1004 and 941 mm; route in "
         f"the model ~{path_len(poly):.2f} m (above the steering rack, under the steering shaft joints) - longer, "
         "i.e. the lever is probably closer (X ~ -0.95) or the catalogue measures only the inner cable; verify",
         "Stretched or seized cable: gears grate, cannot be engaged, the lever is loose. The cables are adjusted "
         "at the gearbox end (adjustment lock), not by tightening.")

# --- driveshafts ---------------------------------------------------------------------------------------
L_IN = Vector((DIFF.x, 0.40, DIFF.z))
R_IN = Vector((DIFF.x, 0.20, DIFF.z))


def on(a, b, y):
    t = (y - a.y) / (b.y - a.y)
    return a.lerp(b, t)


SH_SRC = f"{SHAFT_LEN}; inner points INTERFACES, hubs FrontAxle"


def shaft_parts(side):
    left = side == "left"
    a, hub = (L_IN, HUB_L) if left else (R_IN, HUB_R)
    sg = 1 if left else -1
    sfx = "left" if left else "right"
    y = lambda v: a.y + sg * v   # noqa: E731  distance outward from the inner joint face
    if left:
        make("Joint_inner_left", S,
             lambda bm: (add_cyl(bm, on(a, hub, y(-0.035)), on(a, hub, y(0.0)), 0.016, 16),
                         [add_cyl(bm, on(a, hub, y(-0.02)) + Vector((0.028 * math.cos(t), 0, 0.028 * math.sin(t))),
                                  on(a, hub, y(-0.02)) + Vector((0.045 * math.cos(t), 0, 0.045 * math.sin(t))), 0.011, 12)
                          for t in (0.3, 0.3 + 2.094, 0.3 + 4.189)]),
             m_steel, 1, f"{RB_SH_L} (the driveshaft slides into the side gear with the tripod); {SH_SRC}",
             "left inner joint: tripod on the end of the driveshaft inserted in the differential side gear inside "
             "the case; from outside only the boot flange is visible",
             "Worn tripod: vibration when pulling away and accelerating (not only when turning).")
        make("Flange_boot_seal_left", S,
             lambda bm: (add_lathe(bm, on(a, hub, y(0.0)), on(a, hub, y(0.012)),
                                   [(0, 0.0), (0, 0.062), (0.006, 0.062), (0.012, 0.05), (0.012, 0.0)], 36),
                         [add_cyl(bm, on(a, hub, y(0.012)) + Vector((0.052 * math.cos(t), 0, 0.052 * math.sin(t))),
                                  on(a, hub, y(0.022)) + Vector((0.052 * math.cos(t), 0, 0.052 * math.sin(t))), 0.006, 6)
                          for t in (0.5, 0.5 + 2.094, 0.5 + 4.189)]),
             m_steel, 1, f"{RB_SH_L} (boot bolts to the gearbox, 21 Nm)",
             "boot flange of the left inner joint, 3 bolts into the gearbox case, tighten to 21 Nm; drain the "
             "gearbox oil before pulling out the left driveshaft",
             "Leaking flange or boot: gearbox oil runs out onto the left driveshaft. Bolts 21 Nm.")
        boot_in = (0.012, 0.105, 0.058)
    else:
        make("Joint_inner_right", S,
             lambda bm: add_lathe(bm, on(a, hub, y(-0.010)), on(a, hub, y(0.085)),
                                  [(0, 0.0), (0, 0.020), (0.012, 0.020), (0.012, 0.042), (0.075, 0.043),
                                   (0.095, 0.030), (0.095, 0.0)], 36),
             m_steel, 1, f"{RB_SH_R} (right driveshaft slid by its splines into the differential, oil seal); "
                         f"{SH_SRC}",
             "right inner joint (tulip with tripod), splined stub inserted into the differential; sealed by the "
             "differential oil seal, which is replaced at every removal",
             "Worn joint: vibration when accelerating. When pulling the driveshaft out always fit a new "
             "differential oil seal, otherwise oil leaks.")
        make("Seal_differential_right", S,
             lambda bm: add_lathe(bm, on(a, hub, y(-0.012)), on(a, hub, y(0.0)),
                                  [(0, 0.0), (0, 0.032), (0.012, 0.032), (0.012, 0.0)], 32),
             m_seal, 1, f"{RB_SH_R} (replace the differential oil seal at every removal)",
             "right differential oil seal (output of the right driveshaft)",
             "Oil on the right inner joint and under the gearbox = oil seal.")
        boot_in = (0.085, 0.175, 0.045)
    t0, t1, r0 = boot_in
    make(f"Boot_seal_inner_{sfx}", S,
         lambda bm: add_lathe(bm, on(a, hub, y(t0)), on(a, hub, y(t1)), bellows(abs(t1 - t0) * (hub - a).length /
                                                                                abs(hub.y - a.y), r0, 0.017, 4), 32),
         m_rubber, 1, f"{ESTIMATE} (boot with two clamps)",
         f"inner joint boot ({sfx}) with two clamps (band ties)",
         "Torn boot: grease escapes, the joint fills with sand and starts to vibrate. Check: with the car raised "
         "turn the wheel and inspect the boots (cracks in the folds, grease around).")
    span = abs(hub.y - a.y)
    make(f"Driveshaft_{sfx}", S,
         lambda bm: add_cyl(bm, on(a, hub, y(t1 - 0.01)), on(a, hub, y(span - 0.170)), 0.0125, 20),
         m_steel, 1, SH_SRC,
         f"{sfx} driveshaft (shaft) between the joints; length between the INTERFACES points and the hub "
         f"{span * 1000:.0f} mm along the Y axis - the catalogue lengths (left 662, 910 mm side not stated) do not "
         "match the differential position (open discrepancy)",
         "Bent driveshaft after an impact: vibration proportional to speed.")
    make(f"Boot_seal_outer_{sfx}", S,
         lambda bm: add_lathe(bm, on(a, hub, y(span - 0.180)), on(a, hub, y(span - 0.100)),
                              bellows(0.08 * (hub - a).length / span, 0.044, 0.016, 5, small_first=True), 32),
         m_rubber, 1, ESTIMATE, f"outer joint boot ({sfx}) with two clamps",
         "The most common driveshaft fault: torn outer boot - the joint starts clicking when turning on full "
         "lock. The boot can be replaced separately (kit with grease and clamps) while the joint does not click "
         "yet.")
    make(f"Joint_outer_{sfx}", S,
         lambda bm: (add_lathe(bm, on(a, hub, y(span - 0.105)), on(a, hub, y(span - 0.060)),
                               [(0, 0.0), (0, 0.030), (0.010, 0.045), (0.035, 0.045), (0.045, 0.028), (0.045, 0.0)], 32),
                     add_cyl(bm, on(a, hub, y(span - 0.065)), on(a, hub, y(span + 0.046)), 0.0115, 20)),
         m_steel, 1, f"{SH_SRC}; {RB_SH_L if left else RB_SH_R} (pressing out of the steering knuckle with a "
                     "puller)",
         f"outer constant-velocity joint ({sfx}) with splined stub in the hub (hub = FrontAxle)",
         "Clicking when turning on full lock = outer joint. Check: in an empty car park, full lock and pull away "
         "slowly, both ways.")
    make(f"Nut_driveshaft_{sfx}", S,
         lambda bm: add_cyl(bm, on(a, hub, y(span + 0.046)), on(a, hub, y(span + 0.064)), 0.017, 6),
         m_steel, 1, f"{RB_SH_L if left else RB_SH_R} (undo only with the wheel raised); size {ESTIMATE}",
         "driveshaft nut on the outer joint stub (hub centre); size and tightening torque not verified (on "
         "Renault often 30 mm) - lock the disc before undoing",
         "Loose nut: knocking and play in the wheel bearing. Undo and tighten only with the wheel off the ground "
         "(renaultbook).", smooth=False)


shaft_parts("left")
shaft_parts("right")

# =================================================================================================
# EXHAUST
# =================================================================================================
S = "Exhaust"
YC = (-0.215 + 0.10) / 2
CYL_Y = [YC + 0.0755 * k for k in (1.5, 0.5, -0.5, -1.5)]       # as Motor (cylinder 1 at +Y)
COLL = Vector((0.065, -0.06, 0.0))                              # manifold outlet axis (X, Y)
FLANGE_Z = 0.492                                                 # manifold / catalyst joint
LAMBDA_UP = (Vector((0.075, -0.10, 0.49)), Vector((0.09, -0.13, 0.54)))   # Engine_control Lambda_upper
LAMBDA_DN = (Vector((0.035, -0.06, 0.345)), Vector((0.0, -0.02, 0.38)))   # Engine_control Lambda_lower
EXH_R = 0.021


def manifold(bm):
    add_box(bm, (0.110, -0.205, 0.600), (0.1195, 0.074, 0.660))         # head flange
    for y in CYL_Y:
        add_sweep(bm, smooth_path([(0.116, y, 0.630), (0.095, y, 0.625), (0.080, y * 0.6 - 0.024, 0.600),
                                   (COLL.x, COLL.y + (y - COLL.y) * 0.25, 0.565)], 6), 0.017, 14)
    add_lathe(bm, (COLL.x, COLL.y, 0.575), (COLL.x, COLL.y, FLANGE_Z + 0.008),
              [(0, 0.040), (0.03, 0.044), (0.075, 0.042), (0.075, 0.0)], 28)
    add_lathe(bm, (COLL.x, COLL.y, FLANGE_Z + 0.008), (COLL.x, COLL.y, FLANGE_Z),
              [(0, 0.0), (0, 0.058), (0.008, 0.058), (0.008, 0.0)], 28, su=0.82, up=(0, 1, 0))  # outlet flange, oval


make("Exhaust_manifold", S, manifold, m_hot, 3,
     f"{RB_EXHMAN} (manifold at the rear by the bulkhead, catalytic converter bolted from below, nuts 10 then 25 "
     "Nm in sequence)",
     "cast iron 4-1 exhaust manifold on the rear side of the head (towards the bulkhead), catalytic converter "
     "flange at the bottom; removal: remove the filter housing, disconnect the crankcase breather, booster "
     "vacuum, upper lambda cable and connector from the head, heat shield (bolts), manifold nuts; new gasket; "
     "tighten in sequence to 10 Nm and then 25 Nm; after fitting check that the exhaust does not knock against "
     "the underbody anywhere",
     "Cracked manifold or burnt-through gasket: hissing/tapping when cold, unmetered air before the lambda = "
     "wrong mixture and warning light. Check: listen by the bulkhead when cold, black soot around the flange.")
make("Exhaust_nut_manifold", S,
     lambda bm: [add_cyl(bm, (0.122, y + dy, 0.630 + dz), (0.130, y + dy, 0.630 + dz), 0.0065, 6)
                 for y in CYL_Y for dy, dz in ((0.026, 0.022), (-0.026, -0.022))],
     m_steel, 2, f"{RB_EXHMAN} (manifold nuts 10 Nm, then 25 Nm in the prescribed sequence); number and layout "
                 f"{ESTIMATE}",
     "manifold nuts on the head studs; tighten in two steps, 10 and 25 Nm",
     "Loose nuts: the manifold gasket blows (tapping). Soak rusted studs, undo carefully.",
     smooth=False)


def shield(bm):
    # stays below the heater hose (Cooling) that runs behind the head at Z 0.57+
    add_box(bm, (0.030, -0.195, 0.500), (0.036, 0.085, 0.560))
    for y in (-0.18, 0.07):
        add_cyl(bm, (0.036, y, 0.550), (0.044, y, 0.550), 0.006, 6)


make("Heat_shield_manifold", S, shield, m_inox, 2, f"{RB_EXHMAN} (heat shield on 5 bolts)",
     "manifold heat shield on the bulkhead side (height and shape estimate), bolts on top; removed before the "
     "manifold",
     "Loose or rusted-through shield: buzzing at idle and certain revs. Check: tap by hand.")


def boss(bm, tip, back, depth=0.016):
    d = (back - tip).normalized()
    add_lathe(bm, tip - d * 0.006, tip + d * (depth - 0.006),
              [(0, 0.0), (0, 0.013), (depth, 0.013), (depth, 0.0)], 6)   # hex boss, M18x1.5 thread inside


make("Exhaust_bung_lambda_upper", S, lambda bm: boss(bm, *LAMBDA_UP), m_hot, 2,
     f"{RB_EXHMAN} (upper lambda at the manifold outlet, connector on the head); position = Engine_control "
     "Lambda_upper",
     "boss (M18x1.5 thread) of the upper lambda sensor in the manifold outlet just above the catalytic converter; "
     "sensor = Engine_control",
     "Baked-in sensor: undo on a warm exhaust with a 22 mm spanner (slotted lambda socket); a damaged thread in "
     "the boss is repaired with an M18x1.5 tap.", smooth=False)
make("Exhaust_bung_lambda_lower", S, lambda bm: boss(bm, *LAMBDA_DN), m_inox, 1,
     "position = Engine_control Lambda_lower (estimate); Euro 5 has the sensor after the catalytic converter",
     "boss of the lower (diagnostic) lambda sensor right after the catalytic converter on the outlet pipe",
     "Same as the upper one: 22 mm spanner, soak a baked-in thread and undo it warm.", smooth=False)

# --- exhaust centreline ---------------------------------------------------------------------------------
EXH_PTS = [
    (COLL.x, COLL.y, 0.485), (COLL.x, COLL.y, 0.360), (0.068, -0.058, 0.325),
    (0.085, -0.050, 0.288),               # down in front of the right driveshaft
    (0.072, -0.030, 0.250), (0.030, -0.010, 0.243),   # under the right driveshaft
    (-0.10, 0.000, 0.240), (-0.22, 0.000, 0.237),       # between subframe cross-member and rack
    (-0.31, -0.008, 0.228),               # over the anti-roll bar
    (-0.50, -0.020, 0.225), (-0.80, -0.045, 0.265),     # under the sloping firewall into the tunnel
    (-1.00, -0.075, 0.285), (-1.42, -0.080, 0.285),     # middle silencer in the tunnel
    (-1.60, -0.100, 0.270),               # over the handbrake cable while still in the tunnel
    (-1.64, -0.115, 0.235), (-1.68, -0.140, 0.195), (-1.72, -0.250, 0.188), (-1.77, -0.370, 0.190),
    (-1.92, -0.400, 0.200), (-2.30, -0.405, 0.205), (-2.55, -0.400, 0.205),  # beside the tank, under the axle
    (-2.72, -0.420, 0.212), (-2.94, -0.475, 0.218), (-3.06, -0.505, 0.255),  # under the LPG filler line
]
EXH = smooth_path(EXH_PTS, 10)
L_EXH = path_len(EXH)
CAT_IN, CAT_OUT = 0.0, 0.125          # catalyst body along the path from the flange
CAT_ASSY = 0.790                       # catalyst assembly length (AS 30226) -> front clamp
FLEX = (0.260, 0.380)                  # flexible joint along the path (under the driveshaft)
MID = (-1.03, -1.40)                   # middle silencer X range
RS_X = (-3.09, -3.51)                  # rear silencer X range, centre -3.30 as before
RS_C = Vector((-3.30, -0.505, 0.290))
TAIL = [Vector((-3.495, -0.45, 0.228)), Vector((-3.645, -0.45, 0.212))]
REAR_ASSY = 1.400                      # rear silencer assembly length (Walker 24549)
tail_len = (TAIL[1] - TAIL[0]).length + (RS_C.x - RS_X[1]) + (RS_X[0] - RS_C.x)
s_rear_clamp = L_EXH - (REAR_ASSY - tail_len)


def s_of_x(x):
    s = 0.0
    for a, b in zip(EXH, EXH[1:]):
        if (a.x - x) * (b.x - x) <= 0 and a.x != b.x:
            return s + (b - a).length * (a.x - x) / (a.x - b.x)
        s += (b - a).length
    return s


s_mid0, s_mid1 = s_of_x(MID[0]), s_of_x(MID[1])
pipe = lambda s0, s1: cut_path(EXH, s0, s1)   # noqa: E731

make("Flange_catalyst", S,
     lambda bm: (add_lathe(bm, (COLL.x, COLL.y, FLANGE_Z), (COLL.x, COLL.y, FLANGE_Z - 0.010),
                           [(0, 0.0), (0, 0.058), (0.010, 0.058), (0.010, 0.0)], 28, su=0.82, up=(0, 1, 0)),
                 [add_cyl(bm, (COLL.x + 0.048 * math.cos(t), COLL.y + 0.048 * math.sin(t), FLANGE_Z + 0.018),
                          (COLL.x + 0.048 * math.cos(t), COLL.y + 0.048 * math.sin(t), FLANGE_Z - 0.022), 0.005, 6)
                  for t in (0.4, 0.4 + 2.094, 0.4 + 4.189)]),
     m_steel, 2, f"{RB_EXHMAN} (catalytic converter bolted to the manifold with bolts 1, new clamp/gasket); "
                 f"{RB_EXH}",
     "catalytic converter flange on the manifold with bolts (number 3 and size estimate) and sealing ring; undone "
     "from below after removing the engine undertray",
     "Blowing joint (cracked sealing ring): tapping, unmetered air to the upper lambda. Bolts rusted - soak with "
     "penetrating fluid a day ahead.", smooth=False)
make("Exhaust_sealing_ring_catalyst", S,
     lambda bm: add_lathe(bm, (COLL.x, COLL.y, FLANGE_Z - 0.010), (COLL.x, COLL.y, FLANGE_Z - 0.016),
                          [(0, 0.0), (0, 0.036), (0.006, 0.033), (0.006, 0.0)], 28),
     m_seal, 2, f"{RB_EXH} (sealing ring; a new one after every removal)",
     "sealing ring between the manifold and catalytic converter (a new one at every removal)",
     "Do not reuse the old ring - it will blow.")


def cat(bm):
    p0, d = at_arc(EXH, CAT_IN)
    add_lathe(bm, p0 - d * 0.004, p0 + d * CAT_OUT,
              [(0, 0.0), (0, 0.024), (0.004, 0.024), (0.022, 0.054), (0.095, 0.054), (0.120, 0.024),
               (0.129, 0.022), (0.129, 0.0)], 36, su=0.82, sv=1.0, up=(0, 1, 0))


make("Catalyst", S, cat, m_cat, 2,
     f"{RB_EXHMAN} (bolted directly under the manifold); {RB_EXH}; {CAT_790}; OE 200288788R; body dimensions "
     f"{ESTIMATE}",
     "catalytic converter vertical close under the manifold behind the engine (by the bulkhead), oval body ~ 90 x "
     "108 x 85 mm (estimate); the whole part catalytic converter + downpipe + flexible joint measures 790 mm (AS "
     "30226, 200288788R; EEC DA6007T states 990 mm - perhaps a different version/Euro 6, the model keeps 790); "
     "upper lambda before it, lower after it",
     "Clogged or melted monolith after misfiring and oil burning: the engine chokes, will not pull uphill, the "
     "exhaust blows weakly, rattling inside when tapped; P0420 is reported by the lower lambda. A new catalytic "
     "converter only after the misfire and oil consumption are fixed, otherwise it is destroyed again. Workshop: "
     "back-pressure measurement (at the upper lambda location).")

s_dn = _arc(EXH, LAMBDA_DN[0] + Vector((0.03, 0, 0)))
make("Front_pipe", S,
     lambda bm: (add_sweep(bm, pipe(CAT_OUT - 0.002, FLEX[0] + 0.01), EXH_R, 16),
                 add_sweep(bm, pipe(FLEX[1] - 0.01, CAT_ASSY), EXH_R, 16)),
     m_inox, 2, f"{CAT_790}; route {ESTIMATE}",
     "downpipe after the catalytic converter (part of the catalytic converter assembly): vertically down in front "
     "of the right driveshaft, under it rearwards, above the subframe rear crossmember and under the steering "
     "rack (clearance only ~6 mm, route estimate), over the anti-roll bar under the bulkhead; ends with a clamp "
     "~790 mm from the flange",
     "Rusted-through or cracked pipe: noise, exhaust gases under the car. Scraped on the rack/frame: look for "
     "shiny spots (exhaust knocking = loose hanger).")


def flex(bm):
    p0, d = at_arc(EXH, FLEX[0])
    p1, _ = at_arc(EXH, FLEX[1])
    L = (p1 - p0).length
    prof = [(0, 0.0), (0, EXH_R), (0.012, EXH_R), (0.016, 0.027)]
    n = 14
    for i in range(n + 1):
        prof.append((0.016 + (L - 0.032) * i / n, 0.027 if i % 2 == 0 else 0.0285))
    prof += [(L - 0.012, EXH_R), (L, EXH_R), (L, 0.0)]
    add_lathe(bm, p0, p1, prof, 24)


make("Exhaust_flexible_joint", S, flex, m_inox, 1, f"{ESTIMATE} (usual with a transverse engine; not in the "
                                                  "renaultbook list)",
     "flexible joint (braid/bellows) in the downpipe after the catalytic converter, under the right driveshaft - "
     "damps engine rocking",
     "Cracked braid: hissing/burbling from under the car at the front, mainly on throttle; cannot be repaired, "
     "the insert is replaced (welded in) or the whole catalytic converter assembly.")


def clamp(bm, s, w=0.05, marks=False):
    p, d = at_arc(EXH, s)
    add_lathe(bm, p - d * w / 2, p + d * w / 2, [(0, 0.0), (0, EXH_R + 0.004), (w, EXH_R + 0.004), (w, 0.0)], 24)
    _, u, v = frame(d)
    for k in (-1, 1):   # two-bolt saddle clamp
        q = p + d * (k * w / 4) + v * (EXH_R + 0.012)
        add_cyl(bm, q - u * 0.02, q + u * 0.02, 0.0045, 6)
    if marks:           # cut marks P1/P2, 80 mm apart (renaultbook)
        for k in (-0.040, 0.040):
            q = at_arc(EXH, s + k)[0]
            add_lathe(bm, q - d * 0.002, q + d * 0.002, [(0, 0.0), (0, EXH_R + 0.0015), (0.004, EXH_R + 0.0015),
                                                          (0.004, 0.0)], 16)


make("Exhaust_clamp_front", S, lambda bm: clamp(bm, CAT_ASSY), m_steel, 3,
     f"{RB_CUT} (new clamp; 1 bolt 25 Nm, 2 bolts 18 Nm; push the pipes up to the inner lip of the clamp); "
     f"position from the length of the catalytic converter assembly: {CAT_790}",
     "clamp (sleeve) between the catalytic converter assembly and the middle section, ~790 mm from the flange; "
     "undone here when replacing the catalytic converter; always a new clamp",
     "Blowing clamp: burbling under the floor at the front; do not reuse the old clamp (renaultbook), if it leaks "
     "use exhaust paste.", smooth=False)
make("Middle_pipe", S,
     lambda bm: (add_sweep(bm, pipe(CAT_ASSY - 0.02, s_mid0 + 0.01), EXH_R, 16),
                 add_sweep(bm, pipe(s_mid1 - 0.01, s_rear_clamp + 0.02), EXH_R, 16)),
     m_inox, 1, f"{RB_EXH} (whole exhaust stainless, one piece from the factory); route {ESTIMATE}",
     "intermediate pipe: through the tunnel via the middle silencer, behind it out of the tunnel to the right "
     "under the floor, past the fuel tank and under the rear axle (~2 cm between pipe and beam; route estimate); "
     "leaves the tunnel only behind the handbrake cable",
     "Rusted-through pipe: noise; check for contact with the tank or fuel/LPG line - there must be a gap and a "
     "heat shield.")


def mid(bm):
    p0, d = at_arc(EXH, s_mid0)
    p1, _ = at_arc(EXH, s_mid1)
    L = (p1 - p0).length
    add_lathe(bm, p0, p1, [(0, 0.0), (0, EXH_R), (0.015, EXH_R), (0.05, 0.060), (L - 0.05, 0.060),
                           (L - 0.015, EXH_R), (L, EXH_R), (L, 0.0)], 32, su=1.0, sv=0.92, up=(0, 0, 1))


make("Expansion_chamber", S, mid, m_inox, 1, f"{RB_EXH} (D4F: expansion chamber after the catalytic converter); "
                                           f"dimensions and position {ESTIMATE}",
     "middle silencer (expansion chamber) in the tunnel under the gear lever, oval ~120 x 110 mm, length "
     f"{abs(MID[1] - MID[0]) * 1000:.0f} mm (estimate); renaultbook also lists a 'damper' behind it - unclear what "
     "exactly",
     "Rusted-through shell: louder exhaust, buzzing in the tunnel.")
make("Exhaust_clamp_rear", S, lambda bm: clamp(bm, s_rear_clamp, 0.06, marks=True), m_steel, 3,
     f"{RB_CUT} (cut between marks P1/P2 80 mm apart with cutter Mot. 1199-01, new clamp 25/18 Nm); position from "
     f"the length of the rear section 1400 mm: {REAR_1400}",
     "cut point and clamp for replacing the rear silencer: from the factory the pipe is one piece, on replacement "
     "it is cut between two stamped dots (P1, P2; red circles) and the new part is joined with a clamp; ahead of "
     "the rear axle",
     "When replacing the rear silencer: cut exactly between the dots, file off the burrs, new clamp; clamp bolts "
     "clear of the heat shields.", smooth=False)
make("Exhaust_rear_pipe", S,
     lambda bm: add_sweep(bm, pipe(s_rear_clamp - 0.02, L_EXH) + [Vector((RS_X[0] - 0.02, RS_C.y, RS_C.z - 0.032))],
                          EXH_R, 16),
     m_inox, 2, REAR_1400 + "; route " + ESTIMATE,
     "inlet pipe of the rear section (part of the rear silencer): under the rear axle and up to the silencer; the "
     "whole rear section (pipe + silencer + tailpipe) 1400 mm",
     "Rusted-through pipe by the axle (salt, water): noise from the rear.")
make("Rear_silencer", S,
     lambda bm: add_lathe(bm, (RS_X[0], RS_C.y, RS_C.z), (RS_X[1], RS_C.y, RS_C.z),
                          [(0, 0.0), (0, EXH_R), (0.006, EXH_R), (0.012, 0.085), (0.408, 0.085), (0.414, 0.06),
                           (0.42, 0.0)], 40, su=1.45, sv=0.9, up=(0, 0, 1)),
     m_inox, 2, f"{REAR_1400}; position X -3.30 on the right as in L2; body dimensions {ESTIMATE}",
     "rear silencer at the back right next to the spare wheel well (LPG tank in it), oval ~250 x 150 x 420 mm "
     "(estimate), OE 200104223R (same for Logan II and MCV II with D4F)",
     "Rusted-through shell or joint with the pipe: loud exhaust, exhaust gases at the tailgate. Condensate from "
     "short journeys eats the silencer from inside (small hole at the bottom).")
make("Tailpipe", S, lambda bm: add_sweep(bm, TAIL, 0.019, 16), m_inox, 1,
     "rear end of the car X -3.676 (Dacia manual p. 6.8); tailpipe position " + ESTIMATE,
     "the tailpipe points rearwards and down, ends under the rear bumper (X -3.645, does not protrude beyond it)",
     "Black greasy soot on the tailpipe = burning oil or rich mixture.")

# --- hangers and heat shield ------------------------------------------------------------------------------
HANG = [("Hanger_1", -0.90, (0, -1, 0), 0.075, "in the tunnel behind the bulkhead"),
        ("Hanger_2", -1.47, (0, -1, 0), 0.060, "in the tunnel behind the middle silencer"),
        ("Hanger_3", -2.20, (0, 0, 1), 0.130, "next to the fuel tank before the joint"),
        ("Hanger_4", -3.13, (0, 0, 1), 0.045, "at the front of the rear silencer"),
        ("Hanger_5", -3.47, (0, 0, 1), 0.045, "at the back of the rear silencer")]
for name, x, updir, reach, where in HANG:
    if x < -3.0:
        p = Vector((x, RS_C.y - 0.03, RS_C.z + 0.070))
    else:
        p = at_arc(EXH, s_of_x(x))[0] + Vector((0, 0, EXH_R))
    up = Vector(updir).normalized()

    def hanger(bm, p=p, up=up, reach=reach):
        r0 = p + Vector((0, 0, 0.035))
        add_cyl(bm, p - Vector((0, 0, 0.005)), r0, 0.005, 10)                         # rod welded to the pipe
        add_box(bm, r0 - Vector((0.012, 0.025, 0.0)), r0 + Vector((0.012, 0.025, 0.045)))   # rubber block
        top = r0 + Vector((0, 0, 0.045))
        add_cyl(bm, top, top + up * reach, 0.005, 10)                                # bracket to the body

    make(name, S, hanger, m_rubber, 1, f"{RB_EXH} (rubber hangers, poss. Mot. 1857); positions and number "
                                       f"{ESTIMATE}",
         f"rubber exhaust hanger {where}: wire welded to the exhaust, rubber block, bracket on the body",
         "Torn-off or stretched hanger: the exhaust knocks against the floor/axle, the pipe cracks. Check: push "
         "on the exhaust - it may move only elastically. Pull the rubber off/fit it with a pry bar and rubber "
         "spray.", smooth=False)
make("Exhaust_heat_shield_tunnel", S,
     lambda bm: (add_box(bm, (-1.44, -0.135, 0.372), (-0.95, 0.020, 0.376)),
                 add_box(bm, (-1.44, -0.135, 0.330), (-0.95, -0.131, 0.376))),
     m_inox, 1, ESTIMATE, "heat shield under the tunnel floor above the exhaust and middle silencer (bolted to the "
                       "body)",
     "Loose shield (rusted-through washers): buzzing from the tunnel at certain revs.")

# =================================================================================================
# checks
# =================================================================================================
cat_assy = (CAT_ASSY, sum((b - a).length for a, b in zip(pipe(0, CAT_ASSY), pipe(0, CAT_ASSY)[1:])))
rear = L_EXH - s_rear_clamp + tail_len
print(f"PV length of the catalytic converter assembly along the route {cat_assy[1] * 1000:.0f} mm (source 790)")
print(f"PV length of the rear section (clamp -> end of tailpipe) {rear * 1000:.0f} mm (source 1400)")
print(f"PV clutch cable length {path_len(CL_POLY) * 1000:.0f} mm, gear-change cables "
      f"{[round(path_len(p) * 1000) for p in SH_POLY]} mm (source 1004/941)")
print(f"PV rear clamp X {at_arc(EXH, s_rear_clamp)[0].x:.3f}, front clamp X {at_arc(EXH, CAT_ASSY)[0].x:.3f}")
lowest = min(min((o.matrix_world @ v.co).z for v in o.data.vertices) for o in bpy.data.objects if o.type == "MESH")
print(f"PV lowest point of the package Z {lowest:.3f} (ground clearance 0.155)")

# --- save and renders ---------------------------------------------------------------------------------------
c.save(os.path.join(ROOT, "parts", f"{PACKAGE}_L3.blend"))


def render_view(path, centre, dist, view, lens=35, size=1200, only=None):
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_WORKBENCH"
    except TypeError:
        pass
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    hidden = []
    if only is not None:
        for ob in scene.objects:
            if ob.type in {"MESH", "CURVE"} and not only(ob) and not ob.hide_render:
                ob.hide_render = True
                hidden.append(ob)
    cam = bpy.data.objects.new("ViewCam", bpy.data.cameras.new("ViewCam"))
    scene.collection.objects.link(cam)
    d = Vector(view).normalized()
    cam.location = Vector(centre) + d * dist
    cam.rotation_euler = (Vector(centre) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    scene.camera = cam
    scene.render.resolution_x = size
    scene.render.resolution_y = int(size * 0.62)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for ob in hidden:
        ob.hide_render = False


R = os.path.join(ROOT, "renders", f"{PACKAGE}_L3")
render_view(R + ".png", (-1.6, -0.1, 0.30), 4.2, (0.35, -1.0, -0.55), lens=30)
render_view(R + "_underside.png", (-1.6, -0.1, 0.25), 4.6, (0.0, -0.05, -1.0), lens=30)
render_view(R + "_gearbox.png", (0.15, 0.30, 0.40), 1.0, (0.6, 1.0, 0.5))
render_view(R + "_gearbox_from_behind.png", (0.10, 0.25, 0.35), 1.1, (-1.0, 0.5, -0.4))
no_case = lambda ob: ob.name not in ("Housing_clutch", "Gearbox_JH3", "Gearbox_cover_5_gear")  # noqa: E731
render_view(R + "_clutch.png", (0.20, 0.22, 0.40), 0.75, (0.4, 1.0, 0.45), only=no_case)
render_view(R + "_catalyst.png", (0.04, -0.05, 0.42), 0.75, (-1.0, -0.6, 0.35))
render_view(R + "_driveshaft.png", (0.02, 0.0, 0.30), 1.9, (0.15, -0.3, -1.0))
render_view(R + "_rear_silencer.png", (-3.20, -0.45, 0.27), 1.2, (-0.6, -1.0, -0.5))
counts = {n: len(cols[n].objects) for n in SYSTEMS}
lv = {}
for o in bpy.data.objects:
    if o.get("level") is not None:
        lv[o["level"]] = lv.get(o["level"], 0) + 1
print("GEARBOXEXHAUST L3 OK", counts, "levels", lv)
