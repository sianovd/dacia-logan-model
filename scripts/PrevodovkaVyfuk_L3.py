"""Level 3, work package PrevodovkaVyfuk: systems Spojka_Prevodovka and Vyfuk of the Dacia Logan MCV II
1.2 16V (D4F 732/734, factory LPG), self-contained (does not load the L2 file).

Builds the JH3 gearbox casing (clutch housing with the differential, mechanism casing, fifth-gear
housing), the clutch (disc, cover, release bearing, fork, cable), the two gear-change cables, drain and
filler plugs, both driveshafts with their joints, boots and nuts, and the exhaust from the manifold to
the tailpipe (catalyst, flexible joint, middle silencer, rear silencer, clamps, hangers, heat shields,
lambda bosses). Sources per part are in each object's `source`; dimensions in
reference/L3_PrevodovkaVyfuk.csv; per-part state in stav/L3_PrevodovkaVyfuk.md.

Run:  blender -b --factory-startup --python scripts/PrevodovkaVyfuk_L3.py
Out:  parts/PrevodovkaVyfuk_L3.blend, renders/PrevodovkaVyfuk_L3*.png

Fixed points kept from ROZHRANI.md and the other packages: crankshaft axis X 0.22 Z 0.40 (Motor),
differential (0.04, 0.30, 0.30) with the inner joints at Y 0.40 (left) and 0.20 (right), front hubs
(0, +-TRACK_FRONT/2, WHEEL_RADIUS) (PredniNaprava), clutch cable end on the firewall (-0.58, 0.45, 0.62),
lambda sensor tips of Rizeni_motoru (upstream (0.075, -0.10, 0.49), downstream (0.035, -0.06, 0.345)),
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
PACKAGE = "PrevodovkaVyfuk"
SYSTEMS = c.PACKAGES[PACKAGE]
ODHAD = "odhad"

# --- sources --------------------------------------------------------------------------------------
RB = "https://www.renaultbook.ru/en/Logan/2/"
RB_EXHMAN = RB + "power/exhaust/vypusknoy-kollektor-dvigatelya-d4f-1-2-l"
RB_EXH = RB + "power/exhaust/vyhlopnoy-truboprovod"
RB_CUT = RB + "power/exhaust/remont-nerazemnogo-vyhlopnogo-truboprovoda"
RB_AIRBOX = RB + "power/exhaust/blok-vozdushnogo-filtra-dvigatel-d4f-1-2-l"
RB_GB_PARTS = RB + "transmission/gearbox/komponenty-korobki-peredach"
RB_GB_SPEC = RB + "transmission/gearbox/specifikaciya-korobki-peredach"
RB_GB_OIL = RB + "transmission/gearbox/zamena-masla-v-korobke-peredach"
RB_GB_ID = RB + "transmission/gearbox/identifikacionnye-dannye-korobki-peredach"
RB_CL = RB + "transmission/clutch/sceplenie-obschie-svedeniya"
RB_CL_CABLE = RB + "transmission/clutch/trosovyy-privod-scepleniya"
RB_SH_L = RB + "transmission/shaft/peredniy-levyy-privodnoy-val"
RB_SH_R = RB + "transmission/shaft/peredniy-pravyy-privodnoy-val"
CL_KIT = ("https://www.winparts.co.uk/drivetrain-suspension/clutches/clutch-plate-clutch-kits/c843/"
          "clutch-kit-adr163024-blue-print/p1086187.html (Blue Print ADR163024 180 mm); "
          "https://www.winparts.co.uk/drivetrain-suspension/clutches/clutch-plate-clutch-kits/c843/"
          "clutch-kit-luk-repset-pro-618-3086-34/p409647.html (LuK 618 3086 34, 180 mm, 26 zubu)")
SHIFT_CABLE = ("https://www.winparts.co.uk/drivetrain-suspension/transmission/clutch-rod/c712/cable-gear/"
               "p1655653.html (Linex 10.44.04 = OE 349017122R, 2 lanka 1004 / 941 mm, Logan MCV II D4F 732/734)")
CLUTCH_CABLE = ("https://www.autodoc.co.uk/abs/12877567 (A.B.S. K27640, OE 6001546867 / 8200215961, 1133 mm; "
                "uvedeno hlavne pro Logan I - pro MCV II neovereno)")
JH3_D4F = ("https://www.der-ersatzteile-profi.de/artikel/kupplungssatz-a4960168 (kriterium Getriebetyp "
           "JH3.0## pro Logan II 1.2 D4F 732)")
CAT_790 = ("https://www.autodoc.co.uk/as/14937328 (AS 30226, OE 200288788R, delka 790 mm, Logan II 1.2 16V); "
           "https://www.autoteileprofi.de/dacia-ersatzteile/logan-mcv-ii/133887/10147/katalysator "
           "(AS 30226 790 mm pro Logan MCV II 1.2 LPG); "
           "https://www.winparts.co.uk/exhaust-system/exhaust/catalytic-converter/c19/catalyst/p1998479.html "
           "(AS 30808, OE 200289190R Euro 6, 800 mm); proti tomu "
           "https://shop.dpf-fixer.co.uk/products/eec-da6007t (EEC DA6007T 990 mm)")
REAR_1400 = ("https://www.winparts.co.uk/exhaust-system/exhaust/exhaust-backbox/c1744/"
             "end-silencer-easy2fit-kit-set-with-mounting-parts/p1575320.html (Hella 8LD366034-551, OE 200104223R, "
             "Logan II i Logan MCV II D4F 732/734; ekvivalent Walker 24549); Walker 24549 delka 1400 mm "
             "(carparts247.co.uk/walker-310229950.html, udaj prodejce)")
SHAFT_LEN = ("https://www.autodoc.co.uk/gsp/9379616 (levy 662-664 mm, udaj prodejce); "
             "https://spareto.com/products/gsp-drive-shaft/250489 (GSP 250489, 910 mm, OE 391000262R, strana neuvedena)")

c.reset_scene()
cols = {n: c.collection(n) for n in SYSTEMS}
mats = {n: c.material(n) for n in SYSTEMS}
m_steel = c.material("PV_Ocel", (0.50, 0.50, 0.53, 1.0), metallic=0.8, roughness=0.35)
m_alu = c.material("PV_Hlinik", (0.70, 0.71, 0.73, 1.0), metallic=0.6, roughness=0.45)
m_rubber = c.material("PV_Pryz", (0.06, 0.06, 0.06, 1.0), roughness=0.9)
m_inox = c.material("PV_Nerez", (0.62, 0.60, 0.56, 1.0), metallic=0.85, roughness=0.3)
m_cat = c.material("PV_Katalyzator", (0.55, 0.45, 0.35, 1.0), metallic=0.7, roughness=0.4)
m_hot = c.material("PV_Svody", (0.35, 0.25, 0.20, 1.0), metallic=0.6, roughness=0.6)
m_cable = c.material("PV_Lanko", (0.03, 0.03, 0.03, 1.0), roughness=0.6)
m_plug = c.material("PV_Zatka", (0.95, 0.75, 0.10, 1.0), metallic=0.5)   # yellow: plugs turned during home service
m_lining = c.material("PV_Oblozeni", (0.35, 0.25, 0.18, 1.0), roughness=0.9)
m_mark = c.material("PV_Znacka", (0.95, 0.10, 0.10, 1.0))
m_seal = c.material("PV_Tesneni", (0.30, 0.30, 0.32, 1.0), metallic=0.3)

CX, CZ = 0.22, 0.40                 # crankshaft = gearbox input shaft axis (ROZHRANI)
DIFF = Vector((0.04, 0.30, 0.30))   # differential axis point (ROZHRANI)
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


def make(name, system, build, mat=None, level=1, source=ODHAD, note="", poruchy="", smooth=True):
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
    c.tag(o, system, level, source, note, poruchy)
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
# SPOJKA A PREVODOVKA
# =================================================================================================
S = "Spojka_Prevodovka"
GB_NOTE = ("prevodovka JH3 (5 st., napric, vlevo od motoru); typ JH3 pro D4F podle kriteria katalogu; "
           "skrin ze dvou dilu: skrin spojky (s pulkou diferencialu, poz. 70 renaultbook) + skrin mechanismu "
           "a kryt 5. stupne (poz. 67); obrys odhad podle fotek JH (Clio/Logan)")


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


make("Skrin_spojky", S, bell, m_alu, 1, f"{RB_GB_PARTS} (skrin spojky 70); {ODHAD} tvaru",
     GB_NOTE + "; zvon kolem setrvacniku a spojky, prisroubovany k bloku (srouby po obvodu priruby, velikost "
               "neovereno); nahore otvor pro hridel vidlicky, vpredu dosedaci plocha starteru",
     "Prasklé oko šroubu zvonu (po nárazu nebo povolení): klepání při rozjezdu, únik oleje mezi motorem a "
     "převodovkou. Olej kapající ze spáry zvonu = netěsné gufero klikové hřídele nebo vstupní hřídele - "
     "olej na lamele = prokluz spojky.")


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
    # boss for the gearbox mount studs (the mount itself = Motor, Ulozeni_prevodovky_leve)
    add_box(bm, (0.12, 0.418, 0.47), (0.18, 0.465, 0.505))


make("Prevodovka_JH3", S, case, m_alu, 1, f"{JH3_D4F}; {RB_GB_PARTS}; {RB_GB_SPEC} (prevody JH3); tvar {ODHAD}",
     GB_NOTE + "; vstupni hridel v ose kliky, sekundarni hridel za ni niz, diferencial vzadu dole (osa "
               "0.04/0.30 podle ROZHRANI); olej TRJ 75W-80 (renaultbook pro JH), mnozstvi neovereno (2.35-3.26 l "
               "podle cararac); stitek s typem a sufixem na skrini",
     "Málo oleje (únik kolem gufer poloos, výpustné zátky): vytí, těžké řazení, nakonec zadřená ložiska. "
     "Kontrola: prohlédnout skříň zespodu na olej, hladinu u plnicí zátky (olej má sahat k otvoru). "
     "Opotřebená synchronizace: drhne řazení dvojky/trojky za studena.")


make("Prevodovka_kryt_5_stupne", S,
     lambda bm: add_hull(bm, circle_pts(CX, CZ, 0.075, 0.418, 24) + circle_pts(CX, CZ, 0.060, 0.468, 24)
                         + circle_pts(SEC[0], SEC[1], 0.068, 0.418, 20) + circle_pts(SEC[0], SEC[1], 0.055, 0.465, 20)),
     m_alu, 1, f"{RB_GB_PARTS} (kryt 5. stupne 67, srouby 69); {ODHAD}",
     "kryt 5. rychlostniho stupne na levem konci prevodovky (za levym podbehem)",
     "Netěsné těsnění krytu: olej na levém konci převodovky. Pod krytem je 5. stupeň (na JH známé "
     "vyskakování pětky po opotřebení).")


def diff(bm):
    # crown wheel and cage inside the casing (visible with the casing hidden)
    add_lathe(bm, (DIFF.x, 0.21, DIFF.z), (DIFF.x, 0.39, DIFF.z),
              [(0, 0.04), (0.04, 0.06), (0.06, 0.078), (0.085, 0.078), (0.10, 0.06), (0.18, 0.04)], 36)


make("Diferencial", S, diff, m_steel, 1, "ROZHRANI.md (osa 0.04/0.30); rozmery " + ODHAD,
     "diferencial s talirovym kolem uvnitr skrine spojky/prevodovky; levy vystup se satelitem pro trojcep "
     "(Y 0.40), pravy s drazkovanym vystupem a guferem (Y 0.20)",
     "Vytlučená ložiska diferenciálu: hučení měnící se se zatáčením. Netěsná gufera výstupů: olej na "
     "kloubech poloos.")

# --- plugs, switch, plate, studs -------------------------------------------------------------------
make("Prevodovka_vypustny_sroub", S,
     lambda bm: (add_cyl(bm, (DIFF.x - 0.090, 0.33, 0.245), (DIFF.x - 0.105, 0.33, 0.245), 0.012, 16),
                 add_box(bm, (DIFF.x - 0.110, 0.326, 0.241), (DIFF.x - 0.105, 0.334, 0.249))),
     m_plug, 1, f"{RB_GB_PARTS} (vypustna zatka 71 s magnetem 72); {RB_GB_OIL} (ctyrhran 8 mm, Mot. 1018, 25 Nm); "
                "poloha dole vzadu na skrini diferencialu odhad",
     "vypustna zatka oleje prevodovky s magnetem, dole na zadni strane skrine diferencialu (k prepazce); ctyrhran 8 mm (klic Mot. 1018 "
     "nebo bit 8 mm ctyrhran), utahnout 25 Nm; pred vypustenim nejdriv povolit plnici zatku",
     "Kovové piliny na magnetu = opotřebená ložiska/synchrony. Netěsná zátka: kapky oleje pod převodovkou. "
     "Při výměně oleje vyčistit magnet.")
make("Prevodovka_plnici_sroub", S,
     lambda bm: (add_cyl(bm, (SEC[0] + 0.083, 0.36, SEC[1] - 0.01), (SEC[0] + 0.098, 0.36, SEC[1] - 0.01), 0.013, 16),
                 add_box(bm, (SEC[0] + 0.098, 0.356, SEC[1] - 0.014), (SEC[0] + 0.104, 0.364, SEC[1] - 0.006))),
     m_plug, 1, f"{RB_GB_PARTS} (plnici zatka 61); {RB_GB_OIL} (plnit az olej vytece plnicim otvorem); poloha odhad",
     "plnici a zaroven kontrolni zatka oleje na predni strane skrine mechanismu (k chladici); hladina = spodni "
     "hrana otvoru (renaultbook: plnit, dokud olej nezacne vytekat)",
     "Kontrola hladiny: auto vodorovně, povolit zátku - má vytéct pár kapek. Nic = doplnit olejem TRJ 75W-80.")
make("Prevodovka_spinac_couvani", S,
     lambda bm: (add_cyl(bm, (0.205, 0.435, 0.465), (0.205, 0.435, 0.492), 0.011, 6),
                 add_cyl(bm, (0.205, 0.435, 0.492), (0.205, 0.435, 0.512), 0.009, 16)),
     m_steel, 1, f"{RB_GB_PARTS} (spinac couvacich svetel 65 s tesnicim krouzkem 66); poloha {ODHAD}",
     "spinac couvacich svetel ve skrini prevodovky; konektor a kabel patri svazku (Elektrika)",
     "Nesvítí couvací světla: vadný spínač nebo zkorodovaný konektor; spínač se vyšroubuje (klíč ~22, "
     "neověřeno) - pozor na vytečení oleje.")
make("Prevodovka_stitek", S, lambda bm: add_box(bm, (0.255, 0.33, 0.488), (0.300, 0.39, 0.4905)), m_steel, 1,
     f"{RB_GB_ID} (stitek s typem, sufixem, vyrobcem a cislem); poloha {ODHAD}",
     "identifikacni stitek prevodovky: typ (JH3), sufix (napr. JH3 1xx), vyrobce, vyrobni cislo - "
     "podle sufixu se objednavaji dily a urci prevody",
     "Štítek zarezlý nebo zamazaný olejem - očistit, vyfotit pro objednávání dílů.")
make("Prevodovka_svorniky_ulozeni", S,
     lambda bm: [add_cyl(bm, (x, y, 0.505), (x, y, 0.538), 0.005, 10) for x, y in ((0.135, 0.432), (0.165, 0.455))],
     m_steel, 1, ODHAD,
     "svorniky na skrini pod levym ulozenim pohonne jednotky (ulozeni = Motor, Ulozeni_prevodovky_leve)",
     "Utržený nebo povolený držák uložení: převodovka se při rozjezdu houpe, cvaká řazení.")
make("Odvetrani_prevodovky", S,
     lambda bm: add_sweep(bm, smooth_path([(0.17, 0.30, 0.490), (0.12, 0.26, 0.60), (0.10, 0.18, 0.69),
                                           (0.105, 0.12, 0.745), (0.12, 0.05, 0.757)]), 0.004, 10),
     m_rubber, 2, f"{RB_GB_PARTS} (odvetrani 64); {RB_AIRBOX} (hadicka odvetrani prevodovky do skrine filtru)",
     "odvetrani prevodovky: hadicka z vrchu skrine do skrine vzduchoveho filtru; vede za civkou zapalovani (X < 0.16, ne pres civku a kabely VN); poloha konce u filtru odhad",
     "Ucpané nebo zalomené odvětrání: tlak ve skříni vytlačuje olej gufery. Při sundání skříně filtru "
     "hadičku nezapomenout znovu nasadit.")

# --- clutch ------------------------------------------------------------------------------------------
def disc(bm):
    add_lathe(bm, (CX, 0.131, CZ), (CX, 0.139, CZ), [(0, 0.0), (0, 0.090), (0.008, 0.090), (0.008, 0.0)], 48)
    add_lathe(bm, (CX, 0.126, CZ), (CX, 0.150, CZ), [(0, 0.0), (0, 0.028), (0.024, 0.028), (0.024, 0.0)], 26)
    for k in range(6):   # torsion damper springs
        a = 2 * math.pi * k / 6
        p = Vector((CX + 0.045 * math.cos(a), 0.142, CZ + 0.045 * math.sin(a)))
        t = Vector((-math.sin(a), 0, math.cos(a)))
        add_cyl(bm, p - t * 0.014, p + t * 0.014, 0.007, 10)


make("Lamela_spojky", S, disc, m_lining, 2, f"{CL_KIT}; {RB_CL} (suchá jednokotoučová)",
     "lamela spojky prumer 180 mm, naboj s 26 drazkami na vstupni hridel, torzni pruziny; sedi mezi "
     "setrvacnikem (Motor) a pritlacnym talirem",
     "Opotřebená nebo olejem zamaštěná lamela: prokluz při akceleraci na vyšší rychlostní stupeň (otáčky "
     "rostou, auto nezrychluje), smrad spáleného obložení. Výměna = sundat převodovku; měnit celou sadu "
     "(lamela, talíř, ložisko).")


def cover(bm):
    add_lathe(bm, (CX, 0.139, CZ), (CX, 0.168, CZ),
              [(0, 0.0), (0, 0.108), (0.006, 0.108), (0.018, 0.100), (0.020, 0.06), (0.029, 0.03), (0.029, 0.0)], 48)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.26
        p = (CX + 0.103 * math.cos(a), 0.139, CZ + 0.103 * math.sin(a))
        add_cyl(bm, p, (p[0], 0.131, p[2]), 0.005, 8)


make("Pritlacny_talir", S, cover, m_steel, 1, f"{RB_CL}; prumer krytu {ODHAD} (k lamele 180 mm)",
     "pritlacny talir (kryt spojky) s talirovou pruzinou, 6 sroubu do setrvacniku (velikost a moment neovereno, "
     "povolovat do kriz postupne)",
     "Slabá talířová pružina nebo opotřebené prsty: spojka prokluzuje nebo nerozpojuje (drhne řazení).")
make("Spojka_vypinaci_lozisko", S,
     lambda bm: add_lathe(bm, (CX, 0.168, CZ), (CX, 0.192, CZ),
                          [(0, 0.0), (0, 0.032), (0.012, 0.034), (0.024, 0.026), (0.024, 0.0)], 32),
     m_steel, 1, f"{RB_CL} (axialni lozisko na vodicim pouzdru, ovladane vidlici)",
     "vypinaci (axialni) lozisko klouze po vodici trubce, tlaci na prsty talirove pruziny",
     "Hučení nebo pískání při sešlápnutém pedálu = ložisko; mění se se spojkou.")
make("Spojka_vodici_trubka", S,
     lambda bm: add_lathe(bm, (CX, 0.165, CZ), (CX, 0.215, CZ), [(0, 0.0), (0, 0.022), (0.05, 0.022), (0.05, 0.0)], 24),
     m_alu, 1, ODHAD, "vodici trubka vypinaciho loziska na skrini prevodovky (kolem vstupni hridele)",
     "Zadřené ložisko na vodicí trubce: tuhý pedál, spojka nedojíždí.")


def fork(bm):
    add_cyl(bm, (0.262, 0.200, 0.440), (0.262, 0.200, 0.568), 0.008, 12)     # vertical fork shaft
    add_hull(bm, [(0.262, 0.19, 0.44), (0.262, 0.21, 0.44), (0.235, 0.175, 0.41), (0.235, 0.18, 0.39),
                  (0.250, 0.180, 0.43)])                                      # fork finger on the bearing
    add_box(bm, (0.255, 0.200, 0.555), (0.270, 0.282, 0.566))                 # lever on top
    add_cyl(bm, (0.262, 0.278, 0.555), (0.262, 0.278, 0.570), 0.007, 12)      # cable end eye


make("Vidlicka_spojky", S, fork, m_steel, 1, f"{RB_CL} (vidlice ovladana lankem); {ODHAD} polohy a tvaru",
     "vidlice spojky na svisle hridelce v zvonu; nahore paka, na jejim konci oko lanka",
     "Vydřené pouzdro hřídelky vidlice: pedál drhne, spojka nerozpojuje úplně. Prasklá vidlice: pedál "
     "propadne.")
make("Spojka_drzak_lanka", S,
     lambda bm: (add_box(bm, (0.140, 0.268, 0.465), (0.152, 0.290, 0.572)),
                 add_cyl(bm, (0.152, 0.279, 0.562), (0.132, 0.279, 0.562), 0.008, 12)),
     m_steel, 1, f"{RB_CL_CABLE} (drzak lanka 2/3 a doraz bowdenu); poloha {ODHAD}",
     "drzak a doraz bowdenu lanka spojky na prevodovce",
     "Prasklý držák: pedál nemá odpor, spojka nevypíná.")

CL_PTS = [(0.262, 0.279, 0.562), (0.140, 0.279, 0.562), (0.02, 0.33, 0.575), (-0.15, 0.41, 0.53),
          (-0.40, 0.415, 0.50), (-0.53, 0.418, 0.56), (-0.58, 0.45, 0.62)]
CL_POLY = smooth_path(CL_PTS)
make("Lanko_spojky", S, lambda bm: add_sweep(bm, CL_POLY, 0.0045, 10), m_cable, 1,
     f"{RB_CL_CABLE} (lanko z kabiny pres prepazku na vidlici, drziky po ceste); {CLUTCH_CABLE}; konec na prepazce "
     "ROZHRANI; trasa odhad",
     "lanko spojky (bowden) od pedalu pres pruchodku v prepazce, pod posilovacem brzd a kolem ABS k drzaku "
     "na prevodovce a k pace vidlice; delka trasy v modelu ~{:.2f} m".format(path_len(CL_POLY)),
     "Roztřepené nebo zadírající lanko: tuhý, trhaný pedál, pak praskne a spojka nejde vypnout (auto jede jen "
     "se startem na rychlost). Kontrola: pedál jde plynule a vrací se sám; lanko u vidlice bez roztřepení.")
# --- gear change cables --------------------------------------------------------------------------------
make("Prevodovka_paky_razeni", S,
     lambda bm: (add_cyl(bm, (0.060, 0.330, 0.390), (0.060, 0.330, 0.505), 0.012, 14),
                 add_box(bm, (0.015, 0.324, 0.495), (0.063, 0.336, 0.505)),
                 add_box(bm, (0.054, 0.330, 0.470), (0.066, 0.370, 0.480))),
     m_steel, 1, f"{RB_GB_PARTS} (hridel a zapadka radiciho mechanismu 47/48); {ODHAD}",
     "paky radiciho mechanismu na prevodovce: volici (vyber rady) a radici (zarazeni), na ne se nacvakavaji "
     "koncovky lanek",
     "Vydřená kulová koncovka nebo pouzdro na páce: vůle v řadicí páce, nejde najít rychlost. Koncovka se "
     "nacvakává/vypáčí šroubovákem.")
make("Prevodovka_drzak_lanek_razeni", S,
     lambda bm: (add_box(bm, (-0.020, 0.310, 0.385), (-0.008, 0.380, 0.500)),
                 add_box(bm, (-0.020, 0.310, 0.385), (0.040, 0.380, 0.392))),
     m_steel, 1, ODHAD, "drzak dorazu bowdenu lanek razeni na skrini prevodovky (pojistne spony)",
     "Vypadlá spona bowdenu: rychlosti nejdou zařadit nebo jsou posunuté.")

SH_PTS = [[(0.015, 0.335 + dy, 0.497), (-0.014, 0.335 + dy, 0.480), (-0.10, 0.22 + dy, 0.43),
           (-0.20, 0.11 + dy, 0.388), (-0.30, 0.10 + dy, 0.382), (-0.45, 0.09 + dy, 0.35), (-0.62, 0.085 + dy, 0.335), (-0.80, 0.08 + dy, 0.34),
           (-1.00, 0.06 + dy, 0.35), (-1.10, 0.02 + dy, 0.40)] for dy in (0.0, 0.025)]
SH_POLY = [smooth_path(p) for p in SH_PTS]
for k, poly in enumerate(SH_POLY, 1):
    role = "volici (vyber rady)" if k == 1 else "radici (zarazeni)"
    make(f"Lanko_razeni_{k}", S, lambda bm, poly=poly: add_sweep(bm, poly, 0.0055, 10), m_cable, 2,
         f"{SHIFT_CABLE}; trasa {ODHAD}",
         f"lanko razeni {role} od pak na prevodovce nad hrebenem rizeni, pod sikmou prepazkou do tunelu k "
         f"radici pace (Interier). Katalog: 2 lanka 1004 a 941 mm; trasa v modelu ~{path_len(poly):.2f} m (nad hrebenem rizeni, pod klouby hridele rizeni) - "
         "delsi, tj. paka je nejspis bliz (X ~ -0.95) nebo katalog meri jen dusi; overit",
         "Natažené nebo zadřené lanko: rychlosti drhnou, nejdou zařadit, páka je volná. Lanka se seřizují na "
         "konci u převodovky (pojistka seřízení), ne utahováním.")

# --- driveshafts ---------------------------------------------------------------------------------------
L_IN = Vector((DIFF.x, 0.40, DIFF.z))
R_IN = Vector((DIFF.x, 0.20, DIFF.z))


def on(a, b, y):
    t = (y - a.y) / (b.y - a.y)
    return a.lerp(b, t)


SH_SRC = f"{SHAFT_LEN}; vnitrni body ROZHRANI, naboje PredniNaprava"


def shaft_parts(side):
    left = side == "leva"
    a, hub = (L_IN, HUB_L) if left else (R_IN, HUB_R)
    sg = 1 if left else -1
    sfx = "leva" if left else "prava"
    y = lambda v: a.y + sg * v   # noqa: E731  distance outward from the inner joint face
    if left:
        make("Kloub_vnitrni_leva", S,
             lambda bm: (add_cyl(bm, on(a, hub, y(-0.035)), on(a, hub, y(0.0)), 0.016, 16),
                         [add_cyl(bm, on(a, hub, y(-0.02)) + Vector((0.028 * math.cos(t), 0, 0.028 * math.sin(t))),
                                  on(a, hub, y(-0.02)) + Vector((0.045 * math.cos(t), 0, 0.045 * math.sin(t))), 0.011, 12)
                          for t in (0.3, 0.3 + 2.094, 0.3 + 4.189)]),
             m_steel, 1, f"{RB_SH_L} (poloosa se zasouva do satelitu s trojcepem); {SH_SRC}",
             "levy vnitrni kloub: trojcep (tripoda) na konci poloosy zasunuty v satelitu diferencialu uvnitr "
             "skrine; zvenku je videt jen priruba manzety",
             "Opotřebený trojčep: vibrace při rozjezdu a zrychlování (nejen v zatáčce).")
        make("Priruba_manzety_leva", S,
             lambda bm: (add_lathe(bm, on(a, hub, y(0.0)), on(a, hub, y(0.012)),
                                   [(0, 0.0), (0, 0.062), (0.006, 0.062), (0.012, 0.05), (0.012, 0.0)], 36),
                         [add_cyl(bm, on(a, hub, y(0.012)) + Vector((0.052 * math.cos(t), 0, 0.052 * math.sin(t))),
                                  on(a, hub, y(0.022)) + Vector((0.052 * math.cos(t), 0, 0.052 * math.sin(t))), 0.006, 6)
                          for t in (0.5, 0.5 + 2.094, 0.5 + 4.189)]),
             m_steel, 1, f"{RB_SH_L} (srouby manzety do prevodovky, 21 Nm)",
             "priruba manzety leveho vnitrniho kloubu, 3 srouby do skrine prevodovky, utahovat 21 Nm; pred "
             "vytazenim leve poloosy vypustit olej prevodovky",
             "Netěsná příruba nebo manžeta: olej převodovky vytéká na levou poloosu. Šrouby 21 Nm.")
        boot_in = (0.012, 0.105, 0.058)
    else:
        make("Kloub_vnitrni_prava", S,
             lambda bm: add_lathe(bm, on(a, hub, y(-0.010)), on(a, hub, y(0.085)),
                                  [(0, 0.0), (0, 0.020), (0.012, 0.020), (0.012, 0.042), (0.075, 0.043),
                                   (0.095, 0.030), (0.095, 0.0)], 36),
             m_steel, 1, f"{RB_SH_R} (prava poloosa nasunuta drazkovanim do diferencialu, gufero); {SH_SRC}",
             "pravy vnitrni kloub (tulipan s trojcepem), drazkovany cep zasunuty do diferencialu; tesni ho "
             "gufero diferencialu, ktere se pri kazde demontazi meni",
             "Opotřebený kloub: vibrace při zrychlování. Při vytažení poloosy vždy nové gufero diferenciálu, "
             "jinak teče olej.")
        make("Tesneni_diferencialu_prave", S,
             lambda bm: add_lathe(bm, on(a, hub, y(-0.012)), on(a, hub, y(0.0)),
                                  [(0, 0.0), (0, 0.032), (0.012, 0.032), (0.012, 0.0)], 32),
             m_seal, 1, f"{RB_SH_R} (gufero diferencialu vymenit pri kazde demontazi)",
             "prave gufero diferencialu (vystup prave poloosy)",
             "Olej na pravém vnitřním kloubu a pod převodovkou = gufero.")
        boot_in = (0.085, 0.175, 0.045)
    t0, t1, r0 = boot_in
    make(f"Manzeta_vnitrni_{sfx}", S,
         lambda bm: add_lathe(bm, on(a, hub, y(t0)), on(a, hub, y(t1)), bellows(abs(t1 - t0) * (hub - a).length /
                                                                                abs(hub.y - a.y), r0, 0.017, 4), 32),
         m_rubber, 1, f"{ODHAD} (manzeta se dvema sponami)",
         f"manzeta vnitrniho kloubu ({sfx}) se dvema sponami (stahovaci pasky)",
         "Roztržená manžeta: vytéká vazelína, kloub se zanese pískem a začne vibrovat. Kontrola: na zvednutém "
         "autě protáčet kolo a prohlédnout manžety (praskliny v záhybech, mastnota kolem).")
    span = abs(hub.y - a.y)
    make(f"Poloosa_{sfx}", S,
         lambda bm: add_cyl(bm, on(a, hub, y(t1 - 0.01)), on(a, hub, y(span - 0.170)), 0.0125, 20),
         m_steel, 1, SH_SRC,
         f"{sfx} poloosa (hridel) mezi klouby; delka mezi body ROZHRANI a nabojem {span * 1000:.0f} mm v ose Y - "
         "katalogove delky (levy 662, 910 mm strana neuvedena) nesedi s polohou diferencialu (otevreny rozpor)",
         "Ohnutá poloosa po nárazu: vibrace úměrné rychlosti.")
    make(f"Manzeta_vnejsi_{sfx}", S,
         lambda bm: add_lathe(bm, on(a, hub, y(span - 0.180)), on(a, hub, y(span - 0.100)),
                              bellows(0.08 * (hub - a).length / span, 0.044, 0.016, 5, small_first=True), 32),
         m_rubber, 1, ODHAD, f"manzeta vnejsiho kloubu ({sfx}) se dvema sponami",
         "Nejčastější závada poloos: roztržená vnější manžeta - kloub začne cvakat při zatáčení na plný rejd. "
         "Manžeta se dá vyměnit samostatně (sada s vazelínou a sponami), když kloub ještě necvaká.")
    make(f"Kloub_vnejsi_{sfx}", S,
         lambda bm: (add_lathe(bm, on(a, hub, y(span - 0.105)), on(a, hub, y(span - 0.060)),
                               [(0, 0.0), (0, 0.030), (0.010, 0.045), (0.035, 0.045), (0.045, 0.028), (0.045, 0.0)], 32),
                     add_cyl(bm, on(a, hub, y(span - 0.065)), on(a, hub, y(span + 0.046)), 0.0115, 20)),
         m_steel, 1, f"{SH_SRC}; {RB_SH_L if left else RB_SH_R} (vytlaceni z tehlice stahovakem)",
         f"vnejsi homokineticky kloub ({sfx}) s drazkovanym cepem v naboji (naboj = PredniNaprava)",
         "Cvakání při zatáčení na plný rejd = vnější kloub. Kontrola: na prázdném parkovišti plný rejd a "
         "pomalý rozjezd na obě strany.")
    make(f"Matice_poloosy_{sfx}", S,
         lambda bm: add_cyl(bm, on(a, hub, y(span + 0.046)), on(a, hub, y(span + 0.064)), 0.017, 6),
         m_steel, 1, f"{RB_SH_L if left else RB_SH_R} (povolovat jen se zvednutym kolem); velikost {ODHAD}",
         "matice poloosy na cepu vnejsiho kloubu (stred naboje); velikost a utahovaci moment neovereny "
         "(u Renault casto 30 mm) - pred povolenim zajistit kotouc",
         "Povolená matice: klepání a vůle v ložisku kola. Povolovat a utahovat jen s kolem ve vzduchu "
         "(renaultbook).", smooth=False)


shaft_parts("leva")
shaft_parts("prava")

# =================================================================================================
# VYFUK
# =================================================================================================
S = "Vyfuk"
YC = (-0.215 + 0.10) / 2
CYL_Y = [YC + 0.0755 * k for k in (1.5, 0.5, -0.5, -1.5)]       # as Motor (cylinder 1 at +Y)
COLL = Vector((0.065, -0.06, 0.0))                              # manifold outlet axis (X, Y)
FLANGE_Z = 0.492                                                 # manifold / catalyst joint
LAMBDA_UP = (Vector((0.075, -0.10, 0.49)), Vector((0.09, -0.13, 0.54)))   # Rizeni_motoru Lambda_horni
LAMBDA_DN = (Vector((0.035, -0.06, 0.345)), Vector((0.0, -0.02, 0.38)))   # Rizeni_motoru Lambda_dolni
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


make("Vyfukove_svody", S, manifold, m_hot, 3,
     f"{RB_EXHMAN} (svody vzadu u prepazky, katalyzator prisroubovany zespodu, matice 10 pak 25 Nm v poradi)",
     "litinove vyfukove svody 4-1 na zadni strane hlavy (k prepazce), dole priruba katalyzatoru; demontaz: "
     "sundat skrin filtru, odpojit odvetrani klikove skrine, podtlak posilovace, kabel a konektor horni lambdy "
     "z hlavy, tepelny stit (srouby), matice svodu; nove tesneni; utahovat v poradi 10 Nm a pak 25 Nm; po "
     "montazi zkontrolovat, ze vyfuk nikde nebije o spodek",
     "Prasklý svod nebo propálené těsnění: syčení/ťukání za studena, falešný vzduch před lambdou = chybná "
     "směs a kontrolka. Kontrola: za studena poslouchat u přepážky, černé saze kolem příruby.")
make("Vyfuk_matice_svodu", S,
     lambda bm: [add_cyl(bm, (0.122, y + dy, 0.630 + dz), (0.130, y + dy, 0.630 + dz), 0.0065, 6)
                 for y in CYL_Y for dy, dz in ((0.026, 0.022), (-0.026, -0.022))],
     m_steel, 2, f"{RB_EXHMAN} (matice svodu 10 Nm, pak 25 Nm v predepsanem poradi); pocet a rozmisteni {ODHAD}",
     "matice svodu na svornicich hlavy; utahovat ve dvou krocich 10 a 25 Nm",
     "Povolené matice: profukuje těsnění svodu (ťukání). Zarezlé svorníky namáčet, povolovat opatrně.",
     smooth=False)


def shield(bm):
    # stays below the heater hose (Chlazeni) that runs behind the head at Z 0.57+
    add_box(bm, (0.030, -0.195, 0.500), (0.036, 0.085, 0.560))
    for y in (-0.18, 0.07):
        add_cyl(bm, (0.036, y, 0.550), (0.044, y, 0.550), 0.006, 6)


make("Tepelny_stit_svodu", S, shield, m_inox, 2, f"{RB_EXHMAN} (tepelny stit na sroubech 5)",
     "tepelny stit svodu ze strany prepazky (vyska a tvar odhad), srouby nahore; sundava se pred svody",
     "Uvolněný nebo prorezlý štít: drnčení při volnoběhu a určitých otáčkách. Kontrola: zaklepat rukou.")


def boss(bm, tip, back, depth=0.016):
    d = (back - tip).normalized()
    add_lathe(bm, tip - d * 0.006, tip + d * (depth - 0.006),
              [(0, 0.0), (0, 0.013), (depth, 0.013), (depth, 0.0)], 6)   # hex boss, M18x1.5 thread inside


make("Vyfuk_navarek_lambda_horni", S, lambda bm: boss(bm, *LAMBDA_UP), m_hot, 2,
     f"{RB_EXHMAN} (horni lambda na vystupu svodu, konektor na hlave); poloha = Rizeni_motoru Lambda_horni",
     "navarek (zavit M18x1,5) horni lambda sondy ve vystupu svodu tesne nad katalyzatorem; sonda = Rizeni_motoru",
     "Zapečená sonda: povolovat na teplém výfuku klíčem 22 mm (prořezávaný nástrčný klíč na lambdu); "
     "poškozený závit v návarku se opraví závitníkem M18x1,5.", smooth=False)
make("Vyfuk_navarek_lambda_dolni", S, lambda bm: boss(bm, *LAMBDA_DN), m_inox, 1,
     "poloha = Rizeni_motoru Lambda_dolni (odhad); Euro 5 ma sondu za katalyzatorem",
     "navarek dolni (diagnosticke) lambda sondy hned za katalyzatorem na vystupni trubce",
     "Stejně jako horní: klíč 22 mm, zapečený závit namočit a povolovat zahřátý.", smooth=False)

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

make("Priruba_katalyzatoru", S,
     lambda bm: (add_lathe(bm, (COLL.x, COLL.y, FLANGE_Z), (COLL.x, COLL.y, FLANGE_Z - 0.010),
                           [(0, 0.0), (0, 0.058), (0.010, 0.058), (0.010, 0.0)], 28, su=0.82, up=(0, 1, 0)),
                 [add_cyl(bm, (COLL.x + 0.048 * math.cos(t), COLL.y + 0.048 * math.sin(t), FLANGE_Z + 0.018),
                          (COLL.x + 0.048 * math.cos(t), COLL.y + 0.048 * math.sin(t), FLANGE_Z - 0.022), 0.005, 6)
                  for t in (0.4, 0.4 + 2.094, 0.4 + 4.189)]),
     m_steel, 2, f"{RB_EXHMAN} (katalyzator prisroubovany ke svodu srouby 1, nova svorka/tesneni); {RB_EXH}",
     "priruba katalyzatoru na svodu se srouby (pocet 3 a velikost odhad) a tesnicim krouzkem; povoluje se "
     "zespodu po sundani spodniho krytu motoru",
     "Profukující spoj (prasklý těsnicí kroužek): ťukání, falešný vzduch k horní lambdě. Šrouby zarezlé - "
     "namočit odrezovačem den předem.", smooth=False)
make("Vyfuk_tesnici_krouzek_katalyzatoru", S,
     lambda bm: add_lathe(bm, (COLL.x, COLL.y, FLANGE_Z - 0.010), (COLL.x, COLL.y, FLANGE_Z - 0.016),
                          [(0, 0.0), (0, 0.036), (0.006, 0.033), (0.006, 0.0)], 28),
     m_seal, 2, f"{RB_EXH} (tesnici krouzek; po kazde demontazi novy)",
     "tesnici krouzek mezi svodem a katalyzatorem (pri kazde demontazi novy)",
     "Starý kroužek znovu nepoužívat - profoukne.")


def cat(bm):
    p0, d = at_arc(EXH, CAT_IN)
    add_lathe(bm, p0 - d * 0.004, p0 + d * CAT_OUT,
              [(0, 0.0), (0, 0.024), (0.004, 0.024), (0.022, 0.054), (0.095, 0.054), (0.120, 0.024),
               (0.129, 0.022), (0.129, 0.0)], 36, su=0.82, sv=1.0, up=(0, 1, 0))


make("Katalyzator", S, cat, m_cat, 2,
     f"{RB_EXHMAN} (prisroubovany primo pod svodem); {RB_EXH}; {CAT_790}; OE 200288788R; rozmery telesa {ODHAD}",
     "katalyzator svisle tesne pod svody za motorem (u prepazky), ovalne teleso ~ 90 x 108 x 85 mm (odhad); "
     "celý díl katalyzator + svod dolu + flexibilni spoj meri 790 mm (AS 30226, 200288788R; EEC DA6007T udava "
     "990 mm - mozna jina verze/Euro 6, model drzi 790); pred nim horni, za nim dolni lambda",
     "Ucpaný nebo roztavený monolit po vynechávání zapalování a pálení oleje: motor se dusí, do kopce nejede, "
     "výfuk slabě fouká, chrastění uvnitř po poklepání; P0420 hlásí dolní lambda. Nový katalyzátor až po "
     "opravě vynechávání a spotřeby oleje, jinak se zničí znovu. Servis: měření protitlaku (místo horní lambdy).")

s_dn = _arc(EXH, LAMBDA_DN[0] + Vector((0.03, 0, 0)))
make("Predni_trubka", S,
     lambda bm: (add_sweep(bm, pipe(CAT_OUT - 0.002, FLEX[0] + 0.01), EXH_R, 16),
                 add_sweep(bm, pipe(FLEX[1] - 0.01, CAT_ASSY), EXH_R, 16)),
     m_inox, 2, f"{CAT_790}; trasa {ODHAD}",
     "svod dolu za katalyzatorem (soucast dilu katalyzatoru): svisle dolu pred pravou poloosou, pod ni dozadu, "
     "nad zadni prickou pomocneho ramu a pod hrebenem rizeni (vule jen ~6 mm, trasa odhad), nad stabilizatorem "
     "pod prepazku; konci sponou ~790 mm od priruby",
     "Prorezlá nebo prasklá trubka: hluk, výfukové plyny pod autem. Odřená o hřeben/rám: podívat se na lesklá "
     "místa (výfuk bije = povolený závěs).")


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


make("Vyfuk_flexibilni_spoj", S, flex, m_inox, 1, f"{ODHAD} (u napric ulozeneho motoru bezne; ve vycte renaultbook neni)",
     "flexibilni spoj (pletenec/vlnovec) ve svodu za katalyzatorem, pod pravou poloosou - tlumi kyvani motoru",
     "Prasklý pletenec: syčení/brblání zpod auta vpředu, hlavně při plynu; nedá se opravit, mění se vložka "
     "(navaření) nebo celý díl katalyzátoru.")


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


make("Vyfuk_spona_predni", S, lambda bm: clamp(bm, CAT_ASSY), m_steel, 3,
     f"{RB_CUT} (nova spona; 1 sroub 25 Nm, 2 srouby 18 Nm; trubky dorazit na vnitrni vystupek spony); "
     f"poloha z delky dilu katalyzatoru: {CAT_790}",
     "spona (prechodka) mezi dilem katalyzatoru a strednim dilem, ~790 mm od priruby; pri vymene katalyzatoru "
     "se povoluje tady; vzdy nova spona",
     "Profukující spona: brblání pod podlahou vpředu; starou sponu znovu nepoužívat (renaultbook), při "
     "netěsnosti tmel na výfuky.", smooth=False)
make("Stredni_trubka", S,
     lambda bm: (add_sweep(bm, pipe(CAT_ASSY - 0.02, s_mid0 + 0.01), EXH_R, 16),
                 add_sweep(bm, pipe(s_mid1 - 0.01, s_rear_clamp + 0.02), EXH_R, 16)),
     m_inox, 1, f"{RB_EXH} (cely vyfuk nerezovy, z vyroby nedelitelny); trasa {ODHAD}",
     "stredni trubka: tunelem pres stredni tlumic, za nim ven z tunelu vpravo pod podlahu, vedle palivove "
     "nadrze a pod zadni naprava (mezi trubkou a nosnikem ~2 cm; trasa odhad); z tunelu vychazi az za lankem rucni brzdy",
     "Prorezlá trubka: hluk; kontakt s nádrží nebo vedením paliva/LPG kontrolovat - musí být mezera a "
     "tepelný štít.")


def mid(bm):
    p0, d = at_arc(EXH, s_mid0)
    p1, _ = at_arc(EXH, s_mid1)
    L = (p1 - p0).length
    add_lathe(bm, p0, p1, [(0, 0.0), (0, EXH_R), (0.015, EXH_R), (0.05, 0.060), (L - 0.05, 0.060),
                           (L - 0.015, EXH_R), (L, EXH_R), (L, 0.0)], 32, su=1.0, sv=0.92, up=(0, 0, 1))


make("Expanzni_komora", S, mid, m_inox, 1, f"{RB_EXH} (D4F: expanzni komora za katalyzatorem); rozmery a poloha {ODHAD}",
     f"stredni tlumic (expanzni komora) v tunelu pod radici pakou, ovalny ~120 x 110 mm, delka "
     f"{abs(MID[1] - MID[0]) * 1000:.0f} mm (odhad); renaultbook uvadi za ni jeste 'damper' - nejasne co presne",
     "Prorezlý plášť: hlasitější výfuk, drnčení v tunelu.")
make("Vyfuk_spona_zadni", S, lambda bm: clamp(bm, s_rear_clamp, 0.06, marks=True), m_steel, 3,
     f"{RB_CUT} (rez mezi znackami P1/P2 80 mm od sebe rezakem Mot. 1199-01, nova spona 25/18 Nm); poloha z "
     f"delky zadniho dilu 1400 mm: {REAR_1400}",
     "misto rezu a spona pro vymenu zadniho tlumice: z vyroby je trubka v celku, pri vymene se rizne mezi dvema "
     "vyrazenymi teckami (P1, P2; cervene krouzky) a novy dil se spoji sponou; pred zadni naprava",
     "Při výměně koncového tlumiče: řezat přesně mezi tečkami, otřepy zapilovat, nová spona; šrouby spony "
     "mimo tepelné štíty.", smooth=False)
make("Vyfuk_zadni_trubka", S,
     lambda bm: add_sweep(bm, pipe(s_rear_clamp - 0.02, L_EXH) + [Vector((RS_X[0] - 0.02, RS_C.y, RS_C.z - 0.032))],
                          EXH_R, 16),
     m_inox, 2, REAR_1400 + "; trasa " + ODHAD,
     "vstupni trubka zadniho dilu (soucast koncoveho tlumice): pod zadni naprava a nahoru k tlumici; "
     "cely zadni dil (trubka + tlumic + koncovka) 1400 mm",
     "Prorezlá trubka u nápravy (sůl, voda): hluk zezadu.")
make("Koncovy_tlumic", S,
     lambda bm: add_lathe(bm, (RS_X[0], RS_C.y, RS_C.z), (RS_X[1], RS_C.y, RS_C.z),
                          [(0, 0.0), (0, EXH_R), (0.006, EXH_R), (0.012, 0.085), (0.408, 0.085), (0.414, 0.06),
                           (0.42, 0.0)], 40, su=1.45, sv=0.9, up=(0, 0, 1)),
     m_inox, 2, f"{REAR_1400}; poloha X -3.30 vpravo jako v L2; rozmery telesa {ODHAD}",
     "koncovy tlumic vpravo vzadu vedle jamky rezervy (v ni nadrz LPG), ovalny ~250 x 150 x 420 mm (odhad), "
     "OE 200104223R (stejny pro Logan II i MCV II s D4F)",
     "Prorezlý plášť nebo spoj s trubkou: hlučný výfuk, výfukové plyny u pátých dveří. Kondenzát v krátkých "
     "jízdách tlumič vyžírá zevnitř (dírka dole).")
make("Koncovka", S, lambda bm: add_sweep(bm, TAIL, 0.019, 16), m_inox, 1,
     "zadni konec auta X -3.676 (prirucka Dacia s. 6.8); poloha koncovky " + ODHAD,
     "koncovka smeruje dozadu dolu, konci pod zadnim naraznikem (X -3.645, nepresahuje ho)",
     "Černé mastné saze na koncovce = pálení oleje nebo bohatá směs.")

# --- hangers and heat shield ------------------------------------------------------------------------------
HANG = [("Zaveseni_1", -0.90, (0, -1, 0), 0.075, "v tunelu za prepazkou"),
        ("Zaveseni_2", -1.47, (0, -1, 0), 0.060, "v tunelu za strednim tlumicem"),
        ("Zaveseni_3", -2.20, (0, 0, 1), 0.130, "vedle palivove nadrze pred spojem"),
        ("Zaveseni_4", -3.13, (0, 0, 1), 0.045, "na predni casti koncoveho tlumice"),
        ("Zaveseni_5", -3.47, (0, 0, 1), 0.045, "na zadni casti koncoveho tlumice")]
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

    make(name, S, hanger, m_rubber, 1, f"{RB_EXH} (pryzove zavesy, prip. Mot. 1857); polohy a pocet {ODHAD}",
         f"pryzovy zaves vyfuku {where}: drat privareny k vyfuku, pryzovy blok, drzak na karoserii",
         "Utržený nebo protažený závěs: výfuk klepe o podlahu/nápravu, prasknutí trubky. Kontrola: zatlačit na "
         "výfuk - smí se pohnout jen pružně. Gumu stáhnout/nasadit páčidlem a sprejem na gumu.", smooth=False)
make("Vyfuk_tepelny_stit_tunelu", S,
     lambda bm: (add_box(bm, (-1.44, -0.135, 0.372), (-0.95, 0.020, 0.376)),
                 add_box(bm, (-1.44, -0.135, 0.330), (-0.95, -0.131, 0.376))),
     m_inox, 1, ODHAD, "tepelny stit pod podlahou tunelu nad vyfukem a strednim tlumicem (prisroubovany ke karoserii)",
     "Uvolněný štít (prorezlé podložky): drnčení při určitých otáčkách z tunelu.")

# =================================================================================================
# checks
# =================================================================================================
cat_assy = (CAT_ASSY, sum((b - a).length for a, b in zip(pipe(0, CAT_ASSY), pipe(0, CAT_ASSY)[1:])))
rear = L_EXH - s_rear_clamp + tail_len
print(f"PV delka dilu katalyzatoru podle trasy {cat_assy[1] * 1000:.0f} mm (zdroj 790)")
print(f"PV delka zadniho dilu (spona -> konec koncovky) {rear * 1000:.0f} mm (zdroj 1400)")
print(f"PV delka lanka spojky {path_len(CL_POLY) * 1000:.0f} mm, lanka razeni "
      f"{[round(path_len(p) * 1000) for p in SH_POLY]} mm (zdroj 1004/941)")
print(f"PV zadni spona X {at_arc(EXH, s_rear_clamp)[0].x:.3f}, predni spona X {at_arc(EXH, CAT_ASSY)[0].x:.3f}")
lowest = min(min((o.matrix_world @ v.co).z for v in o.data.vertices) for o in bpy.data.objects if o.type == "MESH")
print(f"PV nejnizsi bod baliku Z {lowest:.3f} (svetla vyska 0.155)")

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
render_view(R + "_spodek.png", (-1.6, -0.1, 0.25), 4.6, (0.0, -0.05, -1.0), lens=30)
render_view(R + "_prevodovka.png", (0.15, 0.30, 0.40), 1.0, (0.6, 1.0, 0.5))
render_view(R + "_prevodovka_zezadu.png", (0.10, 0.25, 0.35), 1.1, (-1.0, 0.5, -0.4))
no_case = lambda ob: ob.name not in ("Skrin_spojky", "Prevodovka_JH3", "Prevodovka_kryt_5_stupne")  # noqa: E731
render_view(R + "_spojka.png", (0.20, 0.22, 0.40), 0.75, (0.4, 1.0, 0.45), only=no_case)
render_view(R + "_katalyzator.png", (0.04, -0.05, 0.42), 0.75, (-1.0, -0.6, 0.35))
render_view(R + "_poloosy.png", (0.02, 0.0, 0.30), 1.9, (0.15, -0.3, -1.0))
render_view(R + "_koncovy_tlumic.png", (-3.20, -0.45, 0.27), 1.2, (-0.6, -1.0, -0.5))
counts = {n: len(cols[n].objects) for n in SYSTEMS}
lv = {}
for o in bpy.data.objects:
    if o.get("level") is not None:
        lv[o["level"]] = lv.get(o["level"], 0) + 1
print("PV L3 OK", counts, "urovne", lv)
