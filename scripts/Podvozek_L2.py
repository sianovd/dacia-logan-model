"""Level 2: chassis group of the Dacia Logan II - front axle, rear axle, brakes, steering, wheels.

Same collections and object names as Podvozek_L1.py (assemble.py takes the highest
level per collection, reference/Podvozek.csv names objects). Parts whose size, shape or
position a source fixes are tagged level=2 with that source; the rest stay level 1
with the shape refined. New in L2: the drum-brake mechanism (handbrake lever, adjuster
strut, return and hold-down springs, shoe anchor, cable end), ABS sensor cables, the
rear brake pipes on the trailing arms, damper brackets and rear spring top seats.

Sources: reference/Podvozek.csv and stav/Podvozek.md.

Run:  blender -b --factory-startup --python scripts/Podvozek_L2.py
Out:  parts/Podvozek_L2.blend, renders/Podvozek_L2*.png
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
GROUP = ("Predni_naprava", "Zadni_naprava", "Brzdy", "Rizeni", "Kola")

# --- sources (full URLs; reference/Podvozek.csv holds the dimension rows) -------------------
S_EST = ("odhad podle usporadani platformy Renault/Dacia B0 (pseudo McPherson s trojuhelnikovym "
         "ramenem vpredu, deformovatelna naprava H vzadu: largus.fr fiche technique Logan II 2014)")
S_CAR = ("https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/"
         "12+16v+75ch-1106475.html: rozchod 1493/1476, pseudo McPherson s trojuhelnikovym "
         "ramenem, vzadu deformovatelna naprava H s vinutymi pruzinami, posilovac hydraulicky, "
         "polomer otaceni 10,8 m, svetla vyska 155, rezerva jen za priplatek (standard sada na "
         "opravu)")
S_WHEEL = ("185/65 R15 88T (rozměr vozu); disk 15x6 ET40, 4x100, DIA 60,1, sroub M12x1,5: "
           "https://tirewheelguide.com/sizes/dacia/logan/2014/; rozchod: " + S_CAR.split(":")[0])
S_DISC = ("Brembo 09.5802.21: 259 x 20,6, vyska 41, min. 17,7, vetrany, stredeni 61, 105 Nm - "
          "https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1 "
          "(od 06/2016 katalog uvadi 258 x 22)")
S_PAD = ("Brembo P 68 059/069: 140 x 18, Teves (do 04/2015); trmen ATE plovouci, 1 pist 48 - "
         "https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1")
S_FHOSE = ("predni hadice 476 mm Brembo T 68 091, zadni 330 mm T 68 060 - "
           "https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1")
S_DRUM = ("buben Delphi BFR624: vnitrni 203, vnejsi 234, vyska 76, s loziskem, 4x100 - "
          "https://spareto.com/products/delphi-brake-drum/bfr624")
S_SHOE = ("celisti 203 x 38 Bosch s packou rucni brzdy (Brembo S 68 525), kolovy valecek "
          "19,05/20,6 - https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000114211-1")
S_FSHOCK = ("predni tlumic TRW JGM1152T: prumer 45, delka 350/503, pistnice 20, nahore cep - "
            "https://spareto.com/products/trw-shock-absorber/jgm1152t")
S_RSHOCK = ("zadni tlumic TRW JGT1340T: prumer 38, delka 362/607, pistnice 11, nahore cep, dole "
            "oko - https://spareto.com/products/trw-shock-absorber/jgt1340t")
S_TIE = ("axialni kloub MOOG RE-AX-13417: 211 mm, M14x1,5, Logan od 2012 - "
         "https://spareto.com/products/moog-tie-rod-axle-joint/re-ax-13417")
S_IF = "ROZHRANI.md (pevny bod rozhrani mezi skupinami)"

# --- key positions (m) ------------------------------------------------------------------------
R = c.WHEEL_RADIUS
FY = c.TRACK_FRONT / 2              # 0.7465, largus.fr
RY = c.TRACK_REAR / 2               # 0.738
RX = -c.WHEELBASE
ET = 0.040
HUB_F = FY + ET                     # wheel mounting face = outer face of the disc hat
HUB_R = RY + ET                     # wheel mounting face = outer face of the drum
SIDES = ((1, "L"), (-1, "P"))       # +Y = left = driver side (LHD)
RACK_X, RACK_Z = -0.200, 0.300      # rack on the rear of the subframe (odhad)
STRUT_A = (0.0, 0.622, 0.390)       # strut axis bottom (in the knuckle clamp), |y|
STRUT_B = (0.0, 0.560, 0.850)       # strut axis top (top mount); 460 mm, catalogue 350-503

ACC_R = ("Po nehodě zkontrolovat: ")
ACC_FR = (ACC_R + "geometrii (sbíhavost, odklon, záklon) – když volant stojí šikmo nebo auto "
          "táhne doprava, je něco na pravé straně ohnuté; ")

c.reset_scene()
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
mats["pneu"] = c.material("Kola_pneu", (0.04, 0.04, 0.04, 1.0), roughness=0.8)
mats["disk"] = c.material("Kola_disk", (0.42, 0.43, 0.45, 1.0), metallic=0.6, roughness=0.4)
mats["pruzina"] = c.material("Pruzina", (0.75, 0.80, 0.30, 1.0))
mats["pryz"] = c.material("Pryz", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mats["potrubi"] = c.material("Brzdove_potrubi", (0.95, 0.55, 0.20, 1.0), metallic=0.5)
mats["lanko"] = c.material("Lanko_rucni", (0.95, 0.85, 0.15, 1.0))
mats["hadice_ps"] = c.material("Hadice_posilovace", (0.15, 0.15, 0.35, 1.0))
mats["ocel"] = c.material("Ocel_svetla", (0.70, 0.72, 0.75, 1.0), metallic=0.7, roughness=0.35)
mats["pruzinka"] = c.material("Pruzinka_celisti", (0.20, 0.45, 0.95, 1.0))
mats["kabel"] = c.material("Kabel_ABS", (0.05, 0.05, 0.05, 1.0))
mats["nadobka"] = c.material("Nadobka", (0.92, 0.90, 0.80, 1.0))


def put(obj, system, source=S_EST, note="", poruchy="", level=1):
    c.tag(obj, system, level, source, note, poruchy)
    return obj


# --- geometry helpers (same as the Lada sibling's Podvozek_L2.py) ------------------------------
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
    return tube(name, pts, wire_r, system, mat or mats["pruzina"], smooth=False)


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
# KOLA: 185/65 R15 on 15x6 ET40 steel rims, 4x100
# =================================================================================================
TYRE = [(0.1905, -0.076), (0.215, -0.088), (0.250, -0.0925), (0.285, -0.088), (0.304, -0.072),
        (0.3108, -0.050), (0.3108, 0.050), (0.304, 0.072), (0.285, 0.088), (0.250, 0.0925),
        (0.215, 0.088), (0.1905, 0.076)]
RIM_OUT = [(0.200, -0.086), (0.1905, -0.079), (0.1905, -0.052), (0.172, -0.036), (0.172, 0.012),
           (0.1905, 0.030), (0.1905, 0.079), (0.200, 0.086)]
RIM = RIM_OUT + [(r - 0.004, d) for r, d in reversed(RIM_OUT)]


def rim(name, x, yc, s):
    """Steel rim 15x6 ET40: barrel + dished centre (bore 60.1, 4 holes on PCD 100)."""
    barrel = lathe(name + "_rafek", [(r, yc + d) for r, d in RIM], x, R, s, "Kola", mats["disk"])
    hub = yc + ET
    prof = [(0.0301, hub + 0.004), (0.072, hub + 0.004), (0.092, hub + 0.024), (0.150, hub + 0.024),
            (0.172, hub - 0.026), (0.172, hub - 0.030), (0.148, hub + 0.020), (0.094, hub + 0.020),
            (0.074, hub), (0.0301, hub)]
    disc = lathe(name, prof, x, R, s, "Kola", mats["disk"], seg=64)
    cutters = []
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        cutters.append(c.cylinder(f"_cut{k}", (x + 0.050 * math.cos(a), s * (hub + 0.010), R + 0.050 * math.sin(a)),
                                  0.0068, 0.06, cols["Kola"], axis="Y", segments=20))
    for k in range(6):          # ventilation windows (count and shape estimated)
        a = k * math.pi / 3
        cutters.append(c.cylinder(f"_win{k}", (x + 0.121 * math.cos(a), s * (hub + 0.020), R + 0.121 * math.sin(a)),
                                  0.018, 0.04, cols["Kola"], axis="Y", segments=20))
    boolean_cut(disc, cutters)
    merge(disc, [barrel])
    return flat_caps(disc, smooth=False)


for x, yc, tg in ((0.0, FY, "P"), (RX, RY, "Z")):
    for s, sn in SIDES:
        n = tg + sn
        t = lathe(f"Pneu_{n}", [(r, yc + d) for r, d in TYRE], x, R, s, "Kola", mats["pneu"], smooth=True)
        acc = (ACC_R + "boky pneu (boule, říznutí od překážky) a sjetí na vnitřní hraně = ohnutý "
               "díl nápravy. ") if sn == "P" else ""
        put(t, "Kola", S_WHEEL, "185/65 R15 88T; profil zjednoduseny, bez dezenu; stred = polovina rozchodu",
            acc + "Stáří pneu (DOT na boku, po 6–8 letech tvrdne), praskliny boku. Sjetí na jedné hraně = "
            "špatná geometrie nebo vůle v čepech; vybrané plošky = tlumiče; uprostřed = přehuštěno. "
            "Tlak dle štítku ve dveřích (cca 2,0–2,2 bar).", level=2)
        d = rim(f"Disk_kola_{n}", x, yc, s)
        acc = (ACC_R + "házení ráfku (ohnutý lem po nárazu do překážky) – vibrace volantu nebo "
               "karoserie kolem 80–110 km/h. ") if sn == "P" else ""
        put(d, "Kola", S_WHEEL, "lisovany ocelovy disk 15x6 ET40: rafek + prolisovany stred s otvorem 60,1, "
            "4 otvory pro sroub M12x1,5 na rozteci 100, 6 vetracich oken (tvar oken a prolisu odhad); "
            "rezervu toto auto nema - v jejim miste je toroidni nadrz LPG",
            acc + "Ohnutý disk: vibrace v určité rychlosti, pomalé upouštění. Koroze lemu: pneu upouští. "
            "Kolové šrouby dotahovat 105 Nm křížem; zarezlé šrouby po letech – mít klíč a bezpečnostní "
            "adaptér, pokud jsou.", level=2)

# =================================================================================================
# PREDNI NAPRAVA: subframe, struts, triangular lower arms, knuckles, hubs, anti-roll bar
# =================================================================================================
sub = obox("Pomocny_ram", (-0.240, 0.0, 0.190), (0.090, 0.900, 0.050), "Predni_naprava")
parts = []
for s in (1, -1):
    parts.append(obox(f"_rail{s}", (-0.040, s * 0.330, 0.190), (0.420, 0.060, 0.050), "Predni_naprava"))
    parts.append(obox(f"_fbr{s}", (0.120, s * 0.345, 0.190), (0.060, 0.050, 0.060), "Predni_naprava"))
    for xm in (0.150, -0.260):   # body mounting towers (4 bolts to the body side members)
        parts.append(rod(f"_tow{s}{xm}", (xm, s * 0.400, 0.165), (xm, s * 0.400, 0.275), 0.022, "Predni_naprava"))
merge(sub, parts)
put(sub, "Predni_naprava", S_EST, "pomocny ram (berceau) pod motorem: zadni pricnik + 2 podelne nosniky, "
    "4 sroubove veze ke karoserii; nese spodni ramena, stabilizator a hreben rizeni. Tvar a rozmery "
    "odhad, chybi presna poloha uchyceni",
    ACC_R + "ohnutí rámu zespodu (převrácení, náraz na kámen/obrubník) – nesedí geometrie a nejde "
    "seřídit; na rámu hledat promáčknutí a odřený lak. Koroze uchycení ke karoserii. Při výměně "
    "silentblokú ramen se rám nepovoluje celý, jen ramena.")

for s, sn in SIDES:
    n = "P" + sn
    right = sn == "P"
    # --- strut, spring, top mount ----------------------------------------------------------------
    put(rod(f"Tlumic_predni_{n}", strut_at(s, 0.390), strut_at(s, 0.650), 0.0225, "Predni_naprava", seg=24),
        "Predni_naprava", S_FSHOCK, "pouzdro stojky McPherson prumer 45 (TRW JGM1152T); dole sevreno v "
        "tehlici dvema srouby; delka stojky v modelu 460 mm (katalog 350-503)",
        (ACC_FR + "ohnutou stojku (pouzdro u těhlice) – po bočním nárazu do kola se ohne právě tady. "
         if right else "") + "Vyteklý nebo unavený tlumič: houpání, ťukání přes nerovnosti, auto "
        "„plave“, vybrané plošky na pneu, delší brzdná dráha. Měnit v páru.", level=2)
    put(rod(f"Pistnice_predni_{n}", strut_at(s, 0.650), strut_at(s, 0.850), 0.010, "Predni_naprava", mats["ocel"]),
        "Predni_naprava", S_FSHOCK, "pistnice 20 mm s dorazem a prachovkou (zjednoduseno)",
        "Rezavá nebo poškrábaná pístnice zničí těsnění – tlumič začne téct.", level=2)
    put(rod(f"Miska_pruziny_predni_{n}", strut_at(s, 0.635), strut_at(s, 0.645), 0.082, "Predni_naprava"),
        "Predni_naprava", S_EST, "spodni miska pruziny privarena ke stojce (nad pneu)",
        "Koroze misky – pružina se může ulomit u konce.")
    put(spring(f"Pruzina_predni_{n}", strut_at(s, 0.650), strut_at(s, 0.815), 0.069, 0.006, 4.0, "Predni_naprava"),
        "Predni_naprava", S_EST, "vinuta pruzina; prumer ~150, drat ~12 a pocet zavitu odhad - "
        "katalogovou hodnotu pro Logan II 1.2 jsem nenasel",
        "Prasklý spodní konec pružiny: klepání při zatáčení, auto na jedné straně níž, pneu se může "
        "o pružinu proříznout. Sednutá pružina: menší světlá výška.")
    put(rod(f"Horni_ulozeni_{n}", strut_at(s, 0.818), strut_at(s, 0.868), 0.068, "Predni_naprava", mats["pryz"]),
        "Predni_naprava", S_EST, "horni opora (pryzovy silentblok + axialni lozisko) ve vezi tlumice, "
        "ke karoserii 3 matice",
        "Opotřebovaná pryž nebo zadřené ložisko horní opory: klepání nahoře přes nerovnosti, cvakání "
        "a vrzání při točení volantem na místě, volant se nevrací. Na Loganech častá závada.")

    # --- knuckle, bearing, hub ------------------------------------------------------------------
    kn = rod(f"Tehlice_{n}", (0, s * 0.684, R), (0, s * 0.733, R), 0.056, "Predni_naprava", seg=24)
    kparts = [
        plate(f"_ku{n}", (0.0, s * 0.690, R + 0.040), (0.0, s * 0.690, 0.395), 0.060, 0.020, "Predni_naprava"),
        rod(f"_kc{n}", strut_at(s, 0.385), strut_at(s, 0.470), 0.031, "Predni_naprava"),
        obox(f"_kb{n}", (0.0, s * 0.660, 0.420), (0.050, 0.050, 0.070), "Predni_naprava"),
        plate(f"_kl{n}", (0.0, s * 0.685, R - 0.040), (0.0, s * 0.680, 0.165), 0.050, 0.022, "Predni_naprava"),
        rod(f"_ka{n}", (-0.040, s * 0.680, R + 0.010), (-0.130, s * 0.648, 0.330), 0.013, "Predni_naprava"),
    ]
    merge(kn, kparts)
    put(kn, "Predni_naprava", S_EST, "tehlice: skrin loziska, nahore svorka stojky (2 srouby), dole oko "
        "kuloveho cepu, vzadu otocna paka rizeni, uchy pro drzak trmenu; tvar zjednoduseny",
        (ACC_FR + "ohnutou otočnou páku nebo těhlici – kolo je pak mimo sbíhavost i po seřízení "
         "tyčí; porovnat úhly vlevo a vpravo. " if right else "") + "Povolené šrouby svorky stojky: "
        "klepání, mění se odklon.")
    put(rod(f"Lozisko_predni_{n}", (0, s * 0.690, R), (0, s * 0.727, R), 0.036, "Predni_naprava", mats["ocel"], seg=24),
        "Predni_naprava", S_EST, "dvourade kulickove lozisko nalisovane v tehlici (rozmer ~37x72x37 odhad); "
        "v tesneni je u nekterych provedeni magneticky krouzek ABS",
        (ACC_R + "ložisko po tvrdém nárazu do kola (vůle, hučení). " if right else "")
        + "Opotřebované ložisko: hučení rostoucí s rychlostí, mění se při zatáčení (hlasitější, když "
        "je ložisko zatížené), vůle kola nahoře/dole. Výměna = vylisovat z těhlice.")
    put(rod(f"Naboj_predni_{n}", (0, s * 0.700, R), (0, s * (HUB_F - 0.016), R), 0.027, "Predni_naprava", seg=24),
        "Predni_naprava", S_EST, "naboj s drazkovanim pro poloosu (poloosa a jeji matice patri skupine Pohon)",
        "Povolená matice poloosy: klepání, zničí ložisko. Matice se dotahuje na předepsaný moment a "
        "nepoužívá se znovu.")
    put(rod(f"Priruba_naboje_{n}", (0, s * (HUB_F - 0.016), R), (0, s * (HUB_F - 0.006), R), 0.058,
            "Predni_naprava", seg=32),
        "Predni_naprava", S_WHEEL, "priruba naboje se 4 sroubu na rozteci 100; mezi ni a kolo se vklada "
        "klobouk kotouce", "Rez na dosedací ploše: kotouč nesedí rovně – házení, tlukot při brždění.")

    # --- lower arm (triangular), bushes, ball joint ------------------------------------------------
    BJ = (0.0, s * 0.672, 0.150)
    outline = [(0.025, 0.660), (0.135, 0.380), (0.105, 0.335), (0.060, 0.385), (-0.100, 0.400),
               (-0.200, 0.360), (-0.250, 0.400), (-0.170, 0.580), (-0.030, 0.670)]
    arm = slab(f"Spodni_rameno_{n}", [(x, s * y) for x, y in outline],
               lambda x, y: 0.170 + 0.030 * (0.672 - abs(y)) / 0.31, 0.018, "Predni_naprava")
    put(arm, "Predni_naprava", S_CAR, "spodni trojuhelnikove rameno (lisovany plech): vnejsi konec kulovy cep, "
        "predni silentblok vodorovne, zadni svisle; tvar a rozmery odhad",
        (ACC_FR + "ohnuté rameno (náraz pravým kolem do překážky nebo obrubníku) – rozjetý záklon a "
         "rozvor vpravo, auto táhne. " if right else "") + "Opotřebované silentbloky ramene: klepání, "
        "kolo ujíždí při brždění, cukání volantu, nerovnoměrné sjetí pneu.")
    put(rod(f"Silentblok_ramene_predni_{n}", (0.150, s * 0.360, 0.192), (0.090, s * 0.360, 0.192), 0.026,
            "Predni_naprava", mats["pryz"]),
        "Predni_naprava", S_EST, "predni silentblok ramene, osa podelna",
        "Natržená pryž: klepání při rozjezdu a brždění.")
    put(rod(f"Silentblok_ramene_zadni_{n}", (-0.220, s * 0.385, 0.160), (-0.220, s * 0.385, 0.215), 0.034,
            "Predni_naprava", mats["pryz"]),
        "Predni_naprava", S_EST, "zadni (velky) silentblok ramene, osa svisla",
        "Vydřený zadní silentblok: kolo „ujíždí“ při brždění, auto nedrží přímý směr, klepání.")
    put(merge(ball(f"Kulovy_cep_{n}", BJ, 0.021, "Predni_naprava"),
              [rod(f"_bjs{n}", (0.0, s * 0.672, 0.150), (0.0, s * 0.680, 0.195), 0.010, "Predni_naprava")]),
        "Predni_naprava", S_EST, "spodni kulovy cep (u Loganu soucast ramene, sevreny v oku tehlice)",
        (ACC_FR + "kulový čep po rázu (vůle). " if right else "") + "Vytlučený kulový čep: klepání "
        "zespodu, vůle kola při kývání; utržený čep = kolo vypadne z podběhu. Roztržená manžeta – "
        "voda, rychlé opotřebení.")

    # --- anti-roll bar link and cushion -------------------------------------------------------
    put(rod(f"Tycka_stabilizatoru_{n}", (-0.150, s * 0.560, 0.178), (-0.150, s * 0.560, 0.238), 0.007,
            "Predni_naprava"),
        "Predni_naprava", S_EST, "kratka spojovaci tycka stabilizatoru k zadni casti ramene (odhad)",
        "Vytlučené pryže nebo čepy tyčky: drobné klepání při malé rychlosti na nerovnostech.")
    put(obox(f"Poduska_stabilizatoru_{sn}", (-0.330, s * 0.250, 0.220), (0.040, 0.040, 0.036),
             "Predni_naprava", mats["pryz"]),
        "Predni_naprava", S_EST, "pryzova poduska a trmen stabilizatoru na pomocnem ramu",
        "Vydřené podušky: vrzání a tupé klepání přes nerovnosti, hlavně v zimě.")

    # --- front brake: ventilated disc 259 x 20.6, height 41 ---------------------------------------
    H = HUB_F
    dprof = [(0.0305, H), (0.070, H), (0.070, H - 0.0204), (0.1295, H - 0.0204), (0.1295, H - 0.0269),
             (0.083, H - 0.0269), (0.083, H - 0.0345), (0.1295, H - 0.0345), (0.1295, H - 0.041),
             (0.064, H - 0.041), (0.064, H - 0.006), (0.0305, H - 0.006)]
    disc = lathe(f"Brzdovy_kotouc_{n}", dprof, 0.0, R, s, "Brzdy", seg=64)
    vanes = []
    for k in range(30):
        a = 2 * math.pi * k / 30
        vanes.append(obox(f"_vane{k}", (0.106 * math.cos(a), s * (H - 0.0307), R + 0.106 * math.sin(a)),
                          (0.044, 0.0076, 0.004), "Brzdy", rot=(0, -a, 0)))
    merge(disc, vanes)
    put(disc, "Brzdy", S_DISC, "vetrany kotouc 259 x 20,6 (min. 17,7), vyska 41, stredeni 61; dve trecni "
        "mezikruzi s 30 zebry. Na aute overit merenim: od 06/2016 se montoval 258 x 22.",
        "Kotouč pod 17,7 mm nebo házivý: tlukot ve volantu a pedálu při brždění (často po přehřátí a "
        "polití vodou nebo nerovném dotažení kola). Rezavý okraj po stání, rýhy. Měnit v páru i s "
        "destičkami.", level=2)
    th = math.radians(160)       # caliper behind the axle, slightly up (odhad)
    rot = (0, -(th + math.pi / 2), 0)
    rc = 0.115
    yin, yout = H - 0.089, H + 0.003
    cal = obox(f"Trmen_{n}", (rc * math.cos(th), s * (yin + yout) / 2, R + rc * math.sin(th)),
               (0.130, yout - yin, 0.055), "Brzdy", rot=rot)
    merge(cal, [rod(f"_pist{n}", (0.112 * math.cos(th), s * (yin - 0.012), R + 0.112 * math.sin(th)),
                    (0.112 * math.cos(th), s * yin, R + 0.112 * math.sin(th)), 0.030, "Brzdy")])
    put(cal, "Brzdy", S_PAD, "plovouci trmen ATE/Teves, 1 pist 48 mm na vnitrni strane, 2 vodici cepy; "
        "poloha za osou odhad",
        "Zapečený píst nebo vodicí čepy: brzda neodbrzďuje, kolo se hřeje a smrdí, auto táhne do "
        "strany, destičky sjeté nerovně (šikmo). Roztržená manžeta pístu = rez. Vodicí čepy čistit "
        "a mazat při každé výměně destiček.")
    put(obox(f"Drzak_trmenu_{n}", (0.090 * math.cos(th), s * (H - 0.055), R + 0.090 * math.sin(th)),
             (0.150, 0.012, 0.030), "Brzdy", rot=rot),
        "Brzdy", S_PAD, "drzak desticek (2 srouby do tehlice), nese vodici cepy trmenu",
        "Rez pod destičkami v držáku: destičky se zasekávají, pískání.")
    for y0, lbl in ((H - 0.041 - 0.018, "vnitrni"), (H - 0.0204, "vnejsi")):
        pp = (0.104 * math.cos(th), s * (y0 + 0.009), R + 0.104 * math.sin(th))
        put(obox(f"Desticka_{lbl}_{n}", pp, (0.120, 0.018, 0.042), "Brzdy", mats["pryz"], rot=rot),
            "Brzdy", S_PAD, "brzdova desticka 140 x 18 (s nosnou deskou), Teves, bez indikatoru "
            "opotrebeni (kontrolovat okem)",
            "Sjeté destičky: skřípání kov na kov, delší brzdná dráha, klesá hladina brzdové kapaliny. "
            "Logan nemá elektrický indikátor – kontrolovat tloušťku při přezouvání.", level=2)
    cal_in = (rc * math.cos(th) + 0.02, s * (yin + 0.005), R + rc * math.sin(th) + 0.035)
    put(tube(f"Brzdova_hadice_{n}", [(-0.060, s * 0.560, 0.600), (-0.045, s * 0.600, 0.530),
                                     (-0.070, s * 0.650, 0.470), (-0.100, s * 0.690, 0.420), cal_in],
             0.005, "Brzdy", mats["pryz"]),
        "Brzdy", S_FHOSE, "pruzna hadice 476 mm od drzaku na vnitrnim blatniku pres drzak na stojce k "
        "trmenu; trasa odhad",
        (ACC_R + "hadici a její držák na stojce (při převrácení se může přiskřípnout). " if right else "")
        + "Popraskaná nebo uvnitř nabobtnalá hadice: měkký pedál, únik, třmen neodbrzďuje.")
    put(rod(f"Snimac_ABS_{n}", (-0.055, s * 0.668, R + 0.050), (-0.070, s * 0.668, R + 0.095), 0.009, "Brzdy"),
        "Brzdy", S_EST, "indukcni/aktivni snimac otacek kola v tehlici, cte ozubeny nebo magneticky "
        "krouzek (poloha odhad)",
        "Vadný snímač, rez pod ním nebo nečistota na kroužku: svítí kontrolka ABS (ABS vypnuté, brzdy "
        "fungují normálně), chyba v diagnostice s číslem kola. Často stačí snímač vyndat a vyčistit.")
    put(tube(f"Kabel_snimace_ABS_{n}", [(-0.070, s * 0.668, R + 0.095), (-0.060, s * 0.640, 0.480),
                                        (-0.050, s * 0.600, 0.560), (-0.080, s * 0.560, 0.640)],
             0.003, "Brzdy", mats["kabel"]),
        "Brzdy", S_EST, "kabel snimace podel stojky ke konektoru v podbehu",
        "Přetržený nebo prodřený kabel (pohyb kola, pneu): kontrolka ABS, občas jen při propružení.")

    # --- steering: inner axial joint 211 mm + outer tie-rod end ------------------------------------
    t_in = Vector((RACK_X, s * 0.340, RACK_Z))
    t_out = Vector((-0.130, s * 0.648, 0.330))
    t_mid = t_in + (t_out - t_in).normalized() * 0.211
    put(merge(rod(f"Spojovaci_tyc_{n}", tuple(t_in), tuple(t_mid), 0.0085, "Rizeni"),
              [ball(f"_ij{n}", tuple(t_in), 0.017, "Rizeni")]),
        "Rizeni", S_TIE, "axialni kloub (vnitrni tyc) 211 mm, M14x1,5, s kulovym kloubem na konci hrebene "
        "pod mechem",
        (ACC_FR + "ohnutou spojovací tyč (náraz pravým kolem do překážky tyč snadno ohne; volant pak "
         "stojí nakřivo a sbíhavost nejde seřídit souměrně – ohnutou tyč nerovnat, vyměnit). "
         if right else "") + "Vůle ve vnitřním kloubu: klepání z volantu, auto bloudí.", level=2)
    put(merge(rod(f"Konec_tyce_{n}", tuple(t_mid), tuple(t_out), 0.011, "Rizeni"),
              [ball(f"_oj{n}", tuple(t_out), 0.016, "Rizeni")]),
        "Rizeni", S_EST, "koncovka s kulovym cepem v otocne pace tehlice a kontramatici - zavit = "
        "nastaveni sbihavosti; delka odhad",
        (ACC_FR + "koncovku a kontramatici (po nárazu bývá zkroucená). " if right else "")
        + "Vytlučený kulový čep: klepání, vůle ve volantu, nerovnoměrné sjetí pneu. Po výměně vždy "
        "seřídit sbíhavost. Zarezlá kontramatice = sbíhavost nejde seřídit.")
    put(rod(f"Manzeta_hrebene_{sn}", (RACK_X, s * 0.270, RACK_Z), (RACK_X, s * 0.375, RACK_Z), 0.024,
            "Rizeni", mats["pryz"], r2=0.013),
        "Rizeni", S_EST, "mech (manzeta) nad vnitrnim kloubem",
        "Roztržený měch: písek a voda do vnitřního kloubu a hřebenu – vůle, rez, únik oleje.")

# --- anti-roll bar --------------------------------------------------------------------------------
ARB = [(-0.150, 0.560, 0.238), (-0.240, 0.540, 0.232), (-0.320, 0.420, 0.222), (-0.335, 0.250, 0.220),
       (-0.335, -0.250, 0.220), (-0.320, -0.420, 0.222), (-0.240, -0.540, 0.232), (-0.150, -0.560, 0.238)]
put(tube("Stabilizator", ARB, 0.0095, "Predni_naprava"),
    "Predni_naprava", S_EST, "zkrutny stabilizator za zadnim pricnikem pomocneho ramu, konce tyckami k "
    "ramenum; prumer (~19) a trasa odhad",
    "Prasklý stabilizátor (vzácné): víc se naklání v zatáčce. Vydřené podušky a tyčky: klepání.")

# --- steering rack, pinion/valve, intermediate shaft, power steering ------------------------------
rack = rod("Hreben_rizeni", (RACK_X, -0.270, RACK_Z), (RACK_X, 0.270, RACK_Z), 0.024, "Rizeni")
merge(rack, [rod("_pwr", (RACK_X, -0.250, RACK_Z), (RACK_X, 0.020, RACK_Z), 0.031, "Rizeni")])
put(rack, "Rizeni", S_CAR, "skrin hrebene s hydraulickym pracovnim valcem (tlusta cast vpravo), na "
    "pomocnem ramu; delka skrine odhad, polomer otaceni 10,8 m",
    ACC_R + "těsnost a rovnost hřebenu po rázu přes kolo (únik oleje u měchů). Opotřebovaný hřeben: "
    "klepání z volantu na nerovnostech, únik oleje (vlhké měchy, klesá hladina v nádobce), těžké "
    "řízení na jednu stranu.")
pin_bot = (RACK_X, 0.230, RACK_Z - 0.020)
pin_top = (RACK_X - 0.035, 0.258, RACK_Z + 0.095)
put(merge(rod("Pastorek_rizeni", pin_bot, pin_top, 0.030, "Rizeni"),
          [obox("_valve", (RACK_X - 0.020, 0.240, RACK_Z + 0.050), (0.070, 0.060, 0.050), "Rizeni")]),
    "Rizeni", S_CAR, "skrin pastorku s rotacnim rozvadecem posilovace na strane ridice (vlevo); "
    "pripojky tlakove a vratne hadice",
    "Netěsný rozvaděč: olej na pastorku, posilovač „zabírá“ nerovnoměrně, volant cuká.")
for sn, yb in (("L", 0.180), ("P", -0.200)):
    put(obox(f"Prichytka_hrebene_{sn}", (RACK_X - 0.020, yb, RACK_Z - 0.045), (0.060, 0.045, 0.060),
             "Rizeni", mats["pryz"]),
        "Rizeni", S_EST, "trmen s pryzovym pouzdrem - hreben ke pomocnemu ramu (odhad)",
        "Povolené šrouby nebo vydřená pryž uchycení: hřeben se posouvá, klepání, nepřesné řízení.")
cpl_a = Vector(pin_top)
FW = Vector((-0.580, 0.320, 0.530))     # firewall pass-through (Karoserie owns the upper column)
sdir = (FW - cpl_a).normalized()
cpl_b = cpl_a + sdir * 0.035
put(rod("Kardan_rizeni_dolni", tuple(cpl_a), tuple(cpl_b), 0.020, "Rizeni", mats["ocel"]),
    "Rizeni", S_EST, "dolni kardanovy kloub mezihridele na pastorku (sroub se zarezem)",
    "Vůle v kloubu: klepání z volantu, cvakání při točení na místě.")
put(rod("Mezihridel_rizeni", tuple(cpl_b), tuple(FW - sdir * 0.020), 0.010, "Rizeni"),
    "Rizeni", S_EST, "mezihridel od pastorku k prepazce (posuvna kvuli bezpecnosti)",
    "Zadřená posuvná část: drnčení, vůle.")
put(ball("Kardan_rizeni_horni", tuple(FW), 0.020, "Rizeni", mats["ocel"]),
    "Rizeni", S_EST, "horni kloub u prepazky; dal sloupek a volant (skupina Karoserie)",
    "Vůle v kloubu: klepání ve volantu.")

PUMP = (0.300, -0.300, 0.550)
put(merge(c.cylinder("Cerpadlo_posilovace", PUMP, 0.050, 0.090, cols["Rizeni"], mats["Rizeni"], axis="Y"),
          [c.cylinder("_pul", (PUMP[0], PUMP[1] - 0.060, PUMP[2]), 0.062, 0.018, cols["Rizeni"],
                      mats["ocel"], axis="Y")]),
    "Rizeni", S_IF + "; hydraulicky posilovac: " + S_CAR.split(":")[0],
    "lamelove cerpadlo posilovace s remenici, pohani ho drazkovy remen prislusenstvi motoru",
    "Vytí/pískání čerpadla při točení (hlavně na doraz nebo za studena) = málo oleje, vzduch v "
    "systému nebo opotřebené čerpadlo. Pískání řemene při točení = povolený/sjetý řemen. Na doraz "
    "volant nedržet déle než pár sekund (přehřívá čerpadlo).")
RES = (0.200, -0.550, 0.720)
put(c.cylinder("Nadobka_posilovace", RES, 0.045, 0.100, cols["Rizeni"], mats["nadobka"], axis="Z"),
    "Rizeni", S_EST, "nadobka oleje posilovace s ryskami MIN/MAX (poloha odhad)",
    "Klesající hladina = únik (hadice, hřeben, čerpadlo). Pěnivý olej = nasávaný vzduch.")
put(tube("Hadice_posilovace_sani", [(RES[0], RES[1], RES[2] - 0.050), (0.240, -0.470, 0.620),
                                    (0.290, -0.380, 0.580), (PUMP[0], PUMP[1] - 0.030, PUMP[2] + 0.050)],
         0.009, "Rizeni", mats["hadice_ps"]),
    "Rizeni", S_EST, "sani hadice z nadobky do cerpadla",
    "Netěsná sací hadice: čerpadlo nasává vzduch – pěna, vytí.")
put(tube("Hadice_posilovace_tlakova", [(PUMP[0], PUMP[1] + 0.040, PUMP[2] - 0.030), (0.120, -0.220, 0.420),
                                       (-0.100, -0.190, 0.370), (-0.160, 0.050, 0.370),
                                       (RACK_X - 0.010, 0.215, RACK_Z + 0.055)],
         0.008, "Rizeni", mats["hadice_ps"]),
    "Rizeni", S_EST, "vysokotlaka hadice cerpadlo -> rozvadec u pastorku (trasa odhad)",
    "Prasklá nebo prosakující tlaková hadice na zalisovaném spoji: olej na motoru a pod autem, "
    "náhle těžké řízení.")
put(tube("Hadice_posilovace_vratna", [(RACK_X - 0.030, 0.265, RACK_Z + 0.060), (-0.200, 0.050, 0.420),
                                      (-0.120, -0.300, 0.460), (0.050, -0.500, 0.600),
                                      (RES[0] - 0.040, RES[1], RES[2] - 0.020)],
         0.007, "Rizeni", mats["hadice_ps"]),
    "Rizeni", S_EST, "vratna hadice rozvadec -> nadobka (pripadne pres chladici smycku, neovereno)",
    "Prosakující spony vratné hadice: pomalý úbytek oleje.")

# =================================================================================================
# ZADNI NAPRAVA: twist beam (H), trailing arms, springs, dampers, stub axles
# =================================================================================================
PIV_X = -2.170
BEAM_X = -2.520
put(obox("Zadni_pricka", (BEAM_X, 0.0, 0.300), (0.080, 1.160, 0.080), "Zadni_naprava",
         rot=(0, math.radians(45), 0)),
    "Zadni_naprava", S_CAR, "torzni pricka profilu V svarena s rameny (deformovatelna naprava H); "
    "pred ni je benzinova nadrz (Pohon, x do -2,45); poloha a profil odhad",
    ACC_R + "zda není náprava zkroucená (sjetí zadních pneu, auto „jede bokem“ – zadní kola "
    "nesledují přední). Zadní geometrie se na Loganu neseřizuje – ohnutá náprava se mění. "
    "Prasklina u svaru ramene (vzácné).")
for s, sn in SIDES:
    n = "Z" + sn
    right = sn == "P"
    piv = (PIV_X, s * 0.600, 0.330)
    put(rod(f"Silentblok_ramene_{sn}", (PIV_X, s * 0.565, 0.330), (PIV_X, s * 0.635, 0.330), 0.035,
            "Zadni_naprava", mats["pryz"]),
        "Zadni_naprava", S_EST, "predni uchyceni ramene - silentblok v kronstejnu karoserie",
        (ACC_R + "pravý silentblok a kronštejn po nárazu bokem do překážky. " if right else "")
        + "Natržený silentblok: zadek „plave“ a natáčí se při přejezdu nerovností, klepání, sjeté "
        "zadní pneu.")
    put(obox(f"Kronstejn_ramene_zadni_{sn}", (PIV_X, s * 0.600, 0.385), (0.090, 0.100, 0.060), "Zadni_naprava"),
        "Zadni_naprava", S_EST, "kronstejn na podlaze karoserie, 2-3 srouby",
        "Koroze kronštejnu a jeho svarů s podlahou (kontrola při STK).")
    arm_end = (RX + 0.020, s * 0.605, 0.300)
    put(rod(f"Rameno_zadni_{sn}", piv, arm_end, 0.030, "Zadni_naprava"),
        "Zadni_naprava", S_CAR, "podelne rameno (soucast svarene napravy H)",
        (ACC_R + "ohnuté pravé rameno – po nárazu bokem kola do překážky se ohne a pravé zadní kolo "
         "má jiný odklon/sbíhavost (sjíždí pneu na hraně). Měří se při geometrii. " if right else "")
        + "Koroze ramene a svarů.")
    put(obox(f"Priruba_ramene_{sn}", (RX, s * 0.650, R), (0.120, 0.090, 0.120), "Zadni_naprava"),
        "Zadni_naprava", S_EST, "priruba na konci ramene: 4 srouby drzi cep kola a stit brzdy",
        (ACC_R + "házení pravého zadního kola = ohnutá příruba/čep po nárazu. " if right else "")
        + "Zarezlé šrouby příruby při výměně štítu.")
    put(obox(f"Drzak_tlumice_{sn}", (RX - 0.060, s * 0.615, 0.270), (0.050, 0.040, 0.090), "Zadni_naprava"),
        "Zadni_naprava", S_RSHOCK, "oko pro dolni uchyceni tlumice na rameni za osou",
        "Zarezlý šroub oka tlumiče – při výměně tlumiče se často musí uříznout.")
    put(rod(f"Cep_naboje_{n}", (RX, s * 0.690, R), (RX, s * 0.774, R), 0.0125, "Zadni_naprava", mats["ocel"]),
        "Zadni_naprava", S_DRUM, "cep kola; lozisko je soucasti bubnu (buben s loziskem, s magnetickym "
        "krouzkem ABS)",
        "Opotřebované ložisko zadního kola (v bubnu – mění se celý buben nebo ložisko): hučení, vůle. "
        "Matice čepu se dotahuje na moment a nepoužívá znovu.")

    # spring (separate from the damper on this axle), seats
    SPX, SPY = -2.585, 0.500
    put(rod(f"Miska_pruziny_zadni_{sn}", (SPX, s * SPY, 0.315), (SPX, s * SPY, 0.325), 0.066, "Zadni_naprava"),
        "Zadni_naprava", S_EST, "spodni sedlo pruziny na naprave (u spoje ramene a pricky)",
        "Prorezlé sedlo: pružina sedí šikmo, vrzání; při výměně pružin kontrolovat.")
    put(spring(f"Pruzina_zadni_{sn}", (SPX, s * SPY, 0.325), (SPX, s * SPY, 0.555), 0.054, 0.0055, 5.0,
               "Zadni_naprava"),
        "Zadni_naprava", S_CAR, "vinuta pruzina zvlast od tlumice (largus: essieu en H a ressorts "
        "helicoidaux); prumer ~120, drat ~11, vyska a pocet zavitu odhad",
        "Prasklý spodní závit pružiny (častá závada starších Loganů): klepání vzadu, zadek na jedné "
        "straně níž. Náklad (LPG + plný kufr) pružiny unavuje.")
    put(rod(f"Horni_sedlo_pruziny_zadni_{sn}", (SPX, s * SPY, 0.555), (SPX, s * SPY, 0.575), 0.060,
            "Zadni_naprava", mats["pryz"]),
        "Zadni_naprava", S_EST, "horni pryzove sedlo pruziny v karoserii s dorazem uvnitr pruziny",
        "Rozpadlé pryžové sedlo: vrzání a klepání vzadu.")
    # damper behind the axle, leaned inward only (dx = body diameter)
    db = (RX - 0.060, s * 0.600, 0.250)
    dt = (RX - 0.060, s * 0.560, 0.740)
    put(rod(f"Tlumic_zadni_{sn}", db, along(db, dt, 0.62), 0.019, "Zadni_naprava", seg=24),
        "Zadni_naprava", S_RSHOCK, "teleso tlumice 38 mm, dole oko; delka oko-cep v modelu 492 mm "
        "(katalog 362-607)",
        "Vyteklý tlumič: zadek se houpe, klepání, kola poskakují na nerovnostech. Měnit v páru.", level=2)
    put(rod(f"Pistnice_zadni_{sn}", along(db, dt, 0.62), dt, 0.0055, "Zadni_naprava", mats["ocel"]),
        "Zadni_naprava", S_RSHOCK, "pistnice 11 mm, nahore cep s pryzemi v karoserii",
        "Vydřené horní pryže tlumiče: klepání vzadu přes malé nerovnosti.", level=2)

    # --- rear drum brake 203 / 234 x 76 ---------------------------------------------------------
    DO = HUB_R - 0.076               # drum open edge |y| = 0.702
    drum = lathe(f"Brzdovy_buben_{n}", [(0.1015, DO), (0.117, DO), (0.117, DO + 0.046), (0.106, DO + 0.060),
                                        (0.080, DO + 0.064), (0.075, HUB_R), (0.030, HUB_R), (0.030, DO + 0.023),
                                        (0.042, DO + 0.023), (0.042, DO + 0.054), (0.1015, DO + 0.050)],
                 RX, R, s, "Brzdy", seg=64)
    put(drum, "Brzdy", S_DRUM, "buben s integrovanym loziskem: vnitrni 203, vnejsi 234, vyska 76; uvnitr "
        "magneticky krouzek pro snimac ABS",
        (ACC_R + "házení pravého zadního bubnu/ložiska po nárazu kola. " if right else "")
        + "Vydřený buben (nad max. průměr) nebo oválný: pulzování pedálu, slabá ruční. Zarezlý buben "
        "jde těžko dolů – povolit ruční, zatlačit samostavěč otvorem. Hučení = ložisko v bubnu.", level=2)
    SH = DO - 0.005                  # backing plate outer face
    put(rod(f"Stit_brzdy_{n}", (RX, s * (SH - 0.004), R), (RX, s * SH, R), 0.118, "Brzdy", seg=48),
        "Brzdy", S_SHOE, "stit brzdy (4 srouby s cepem na prirubu ramene), nese valecek, operu celisti, "
        "pruchodku lanka a snimac ABS",
        "Prorezlý štít: voda a špína do brzdy.")
    SHOE_Y = DO + 0.024
    cz = R + 0.082
    put(rod(f"Brzdovy_valecek_{n}", (RX - 0.030, s * (SH + 0.016), cz), (RX + 0.030, s * (SH + 0.016), cz),
            0.0135, "Brzdy"),
        "Brzdy", S_SHOE, "kolovy valecek nahore na stitu, dva pisty (19,05 nebo 20,6 podle provedeni)",
        "Zatuhlé pístky nebo únik: kolo nebrzdí, čelisti mastné (pak vyměnit), na vnitřní straně kola "
        "mokrá skvrna. Zarezlé pístky = zadní brzdy „chytají“ nebo neodbrzďují.")
    for a0, a1, lbl in ((-70, 70, "predni"), (110, 250, "zadni")):
        a0r, a1r = math.radians(a0), math.radians(a1)
        lining = lathe(f"Celist_{lbl}_{n}", [(0.0965, SHOE_Y - 0.019), (0.1015, SHOE_Y - 0.019),
                                            (0.1015, SHOE_Y + 0.019), (0.0965, SHOE_Y + 0.019)],
                       RX, R, s, "Brzdy", mats["pryz"], seg=64, a0=a0r, a1=a1r)
        web = lathe(f"_web{lbl}{n}", [(0.062, SHOE_Y - 0.002), (0.0965, SHOE_Y - 0.002),
                                      (0.0965, SHOE_Y + 0.002), (0.062, SHOE_Y + 0.002)],
                    RX, R, s, "Brzdy", mats["ocel"], seg=64, a0=a0r + 0.05, a1=a1r - 0.05)
        merge(lining, [web])
        put(lining, "Brzdy", S_SHOE, "celist 203 x 38 (Bosch): oblozeni na plechove patce se zebrem; "
            + ("na zebru zadni celisti je otocne packa rucni brzdy" if lbl == "zadni"
               else "na zebru predni celisti je ozubeny segment samostavece"),
            "Sjeté nebo mastné obložení: slabá ruční, dlouhý zdvih páky. Po výměně čelistí znovu "
            "nasadit páčku a rozpěrku samostavěče a seřídit lanka.", level=2)
    y_lev = s * (SHOE_Y - 0.006)
    lev_top = (RX - 0.020, y_lev, R + 0.062)
    lev_bot = (RX - 0.042, y_lev, R - 0.058)
    put(plate(f"Packa_rucni_brzdy_{n}", lev_top, lev_bot, 0.016, 0.004, "Brzdy", mats["ocel"]),
        "Brzdy", S_SHOE, "packa rucni brzdy otocne na zebru zadni celisti; dole oko lanka; pri zatazeni "
        "tlaci pres rozperku predni celist a sama zadni celist k bubnu (rozmery odhad)",
        "Zarezlý čep páčky: ruční nebrzdí nebo neodbrzdí; po výměně čelistí páčka špatně nasazená.")
    put(plate(f"Rozperka_samostavece_{n}", (RX + 0.050, y_lev, R + 0.048), (RX - 0.024, y_lev, R + 0.048),
              0.012, 0.006, "Brzdy", mats["ocel"]),
        "Brzdy", S_SHOE, "rozperka se samostavecem (ozubeny segment / zapadka na predni celisti) pod "
        "valeckem; prenasi silu packy a dostavuje celisti (tvar odhad)",
        "Zarezlý samostavěč: čelisti se nedostavují, roste zdvih pedálu i páky ruční brzdy.")
    y_spr = s * (SHOE_Y + 0.008)
    put(spring(f"Pruzina_celisti_horni_{n}", (RX + 0.040, y_spr, R + 0.062), (RX - 0.040, y_spr, R + 0.062),
               0.0045, 0.0011, 14, "Brzdy", mats["pruzinka"]),
        "Brzdy", S_SHOE, "horni vratna pruzina celisti",
        "Prasklá vratná pružina: brzda drhne, kolo se hřeje, nebo klepe v bubnu.")
    put(spring(f"Pruzina_celisti_dolni_{n}", (RX + 0.040, y_spr, R - 0.070), (RX - 0.040, y_spr, R - 0.070),
               0.0045, 0.0011, 14, "Brzdy", mats["pruzinka"]),
        "Brzdy", S_SHOE, "dolni vratna pruzina u opery celisti",
        "Prasklá dolní pružina: čelist se uvolní a drhne.")
    put(obox(f"Opora_celisti_{n}", (RX, s * (SH + 0.014), R - 0.086), (0.034, 0.028, 0.016), "Brzdy"),
        "Brzdy", S_SHOE, "opora dolnich koncu celisti na stitu",
        "Vydřená opora: čelisti klepou při změně směru jízdy.")
    for sx, lbl in ((1, "predni"), (-1, "zadni")):
        hx = RX + sx * 0.072
        put(spring(f"Pridrzna_pruzina_{lbl}_{n}", (hx, s * SH, R), (hx, s * (SHOE_Y + 0.004), R),
                   0.006, 0.0010, 5, "Brzdy", mats["pruzinka"]),
            "Brzdy", S_SHOE, "pridrzna pruzina s kolikem pres stit",
            "Chybějící přídržná pružina: čelist se kroutí, drhne.")
    entry = (RX - 0.040, s * SH, R - 0.050)
    put(tube(f"Konec_lanka_{n}", [entry, (RX - 0.041, s * (SH + 0.012), R - 0.055), lev_bot],
             0.002, "Brzdy", mats["lanko"], smooth=False),
        "Brzdy", S_EST, "konec lanka ruc. brzdy v bubnu: bovden konci ve stitu, lanko s hlavickou v oku "
        "packy (poloha pruchodky odhad)",
        "Lanko zarezlé v průchodce štítem: ruční nedrží nebo kolo zůstane přibrzděné.")
    put(rod(f"Snimac_ABS_{n}", (RX - 0.030, s * 0.672, R + 0.040), (RX - 0.030, s * 0.700, R + 0.040), 0.009, "Brzdy"),
        "Brzdy", S_DRUM + " (buben s krouzkem ABS)", "snimac otacek zadniho kola ve stitu/cepu, cte "
        "magneticky krouzek loziska v bubnu (poloha odhad)",
        "Vadný snímač nebo poškozený magnetický kroužek (při výměně bubnu zvolit buben „s ABS“): "
        "kontrolka ABS.")
    put(tube(f"Kabel_snimace_ABS_{n}", [(RX - 0.030, s * 0.672, R + 0.040), (RX - 0.010, s * 0.620, 0.330),
                                        (-2.400, s * 0.580, 0.340), (-2.300, s * 0.520, 0.380)],
             0.003, "Brzdy", mats["kabel"]),
        "Brzdy", S_EST, "kabel snimace podel ramene ke konektoru pod karoserii",
        "Prodřený kabel u ramene: přerušovaná kontrolka ABS.")
    # hose body -> arm, rigid pipe on the arm -> wheel cylinder
    hb = (-2.440, s * 0.470, 0.370)
    ha = (-2.470, s * 0.590, 0.345)
    put(tube(f"Brzdova_hadice_{n}", [hb, (-2.450, s * 0.530, 0.375), ha], 0.005, "Brzdy", mats["pryz"]),
        "Brzdy", S_FHOSE, "zadni pruzna hadice 330 mm od karoserie k rameni; trasa odhad",
        "Popraskaná hadice: únik, měkký pedál.")
    put(tube(f"Brzdove_potrubi_ramene_{n}", [ha, (-2.560, s * 0.615, 0.335), (RX + 0.040, s * 0.640, R + 0.060),
                                            (RX + 0.010, s * (SH - 0.006), cz)], 0.003, "Brzdy", mats["potrubi"]),
        "Brzdy", S_EST, "ocelova trubka po rameni ke kolovemu valecku",
        "Koroze trubky na rameni: únik kapaliny – kontrolovat při STK.")

# =================================================================================================
# BRZDY: servo, master cylinder, ABS unit, lines, handbrake
# =================================================================================================
SERVO = (-0.450, 0.360, 0.720)
put(flat_caps(c.cylinder("Posilovac_brzd", SERVO, 0.115, 0.170, cols["Brzdy"], mats["Brzdy"], axis="X", segments=48)),
    "Brzdy", S_IF, "podtlakovy posilovac na prepazce na strane ridice, Ø 230 (rozhrani); hloubka odhad; "
    "podtlak ze sani (hadice = Pohon)",
    "Netěsná membrána nebo podtlaková hadice/zpětný ventil: tvrdý pedál, syčení u pedálu, "
    "přisávaný vzduch může rozhodit volnoběh motoru.")
put(rod("Hlavni_brzdovy_valec", (-0.365, 0.360, 0.720), (-0.200, 0.360, 0.720), 0.022, "Brzdy"),
    "Brzdy", S_EST, "tandemovy hlavni valec, dva okruhy do kriz (PL+ZP, PP+ZL); delka odhad",
    "Opotřebené manžety: pedál pomalu propadá při držení, kapalina ubývá bez viditelného úniku.")
put(obox("Nadobka_brzdove_kapaliny", (-0.270, 0.360, 0.790), (0.110, 0.080, 0.070), "Brzdy", mats["nadobka"]),
    "Brzdy", S_EST, "nadobka s cidlem hladiny (kontrolka brzd)",
    "Klesající hladina = sjeté destičky nebo únik. Kapalinu měnit po 2 letech (navlhá, vaří).")
ABS = (-0.300, 0.560, 0.560)
abs_u = obox("ABS_jednotka", ABS, (0.130, 0.110, 0.100), "Brzdy")
merge(abs_u, [obox("_abs_ecu", (ABS[0], ABS[1] - 0.070, ABS[2]), (0.110, 0.030, 0.090), "Brzdy", mats["kabel"]),
              c.cylinder("_abs_motor", (ABS[0], ABS[1] + 0.080, ABS[2]), 0.035, 0.050, cols["Brzdy"],
                         mats["ocel"], axis="Y")])
put(abs_u, "Brzdy", S_EST, "hydraulicka jednotka ABS (ventily + cerpadlo s motorem) s pripojenou ridici "
    "jednotkou; rozdeleni brzdne sily (EBD) elektronicky - mechanicky regulator neni. POLOHA ODHAD, "
    "na aute overit (zdroj s polohou jsem nenasel)",
    "Kontrolka ABS: nejčastěji snímač kola nebo jeho kabel, pak konektor jednotky (koroze), "
    "vzácně řídicí jednotka (studené spoje). Při odvzdušnění po výměně jednotky je potřeba "
    "diagnostika.")
for k, y in ((1, 0.345), (2, 0.375)):
    put(tube(f"Brzdove_potrubi_HV_ABS_{k}", [(-0.260 - 0.03 * k, y, 0.700), (-0.280 - 0.01 * k, 0.450, 0.640),
                                            (ABS[0] - 0.02 * k, ABS[1] - 0.055, ABS[2] + 0.040)],
             0.003, "Brzdy", mats["potrubi"]),
        "Brzdy", S_EST, f"okruh {k}: hlavni valec -> jednotka ABS",
        "Koroze nebo netěsné převlečné matice: únik kapaliny.")
LPF = (-0.060, 0.560, 0.600)       # front hose body bracket (|y|)
put(tube("Brzdove_potrubi_PL", [(ABS[0] + 0.065, ABS[1], ABS[2] + 0.020), (-0.180, 0.580, 0.600), LPF],
         0.003, "Brzdy", mats["potrubi"]),
    "Brzdy", S_EST, "ABS -> levy predni (k hadici)", "Koroze, únik.")
put(tube("Brzdove_potrubi_PP", [(ABS[0], ABS[1] - 0.050, ABS[2] + 0.050), (-0.420, 0.400, 0.585),
                                (-0.520, 0.250, 0.580), (-0.530, -0.250, 0.580), (-0.300, -0.540, 0.600),
                                mirror(LPF, -1)], 0.003, "Brzdy", mats["potrubi"]),
    "Brzdy", S_EST, "ABS -> pravy predni, napric po prepazce pod posilovacem (trasa odhad)",
    "Koroze, únik.")
for sn, s in (("L", 1), ("P", -1)):
    yrun = 0.500 if s > 0 else 0.520
    pts = [(ABS[0] - 0.060, ABS[1] - 0.030, ABS[2] - 0.050), (-0.500, 0.540, 0.400), (-0.650, yrun, 0.205),
           (-1.650, yrun, 0.200), (-2.380, yrun, 0.200)]
    if s < 0:
        pts += [(-2.420, 0.300, 0.195), (-2.420, -0.300, 0.195)]
    pts += [(-2.430, s * 0.470, 0.300), (-2.440, s * 0.470, 0.370)]
    put(tube(f"Brzdove_potrubi_Z{sn}", pts, 0.003, "Brzdy", mats["potrubi"]),
        "Brzdy", S_EST, "ABS -> zadni " + ("levy" if s > 0 else "pravy (napric pod nadrzi)")
        + " pod podlahou vlevo, z ~0,20; trasa odhad",
        "Koroze ocelového potrubí pod podlahou (sůl): únik, propadající pedál. Kontrola při STK.")

# handbrake: lever = Karoserie (Interier); here the primary cable, equaliser and two rear cables
put(tube("Lanko_rucni_brzdy_primarni", [(-1.300, 0.000, 0.300), (-1.340, 0.060, 0.220), (-1.420, 0.100, 0.195),
                                        (-1.550, 0.100, 0.190)], 0.004, "Brzdy", mats["lanko"]),
    "Brzdy", S_EST, "primarni tahlo/lanko od paky (pod tunelem) k vyrovnavaci; poloha paky odhad",
    "Utržené nebo zarezlé primární lanko: páka jde nahoru bez odporu.")
EQ = (-1.565, 0.100, 0.190)
put(obox("Vyrovnavac_rucni_brzdy", EQ, (0.030, 0.080, 0.020), "Brzdy"),
    "Brzdy", S_EST, "vyrovnavac se serizovaci matici (seridi se ruc. brzda; u Loganu pristup i od paky "
    "v interieru - neovereno)",
    "Zarezlá seřizovací matice: ruční nejde seřídit. Mnoho zubů páky = natažená lanka nebo "
    "nedostavené čelisti.")
for sn, s in (("L", 1), ("P", -1)):
    put(tube(f"Lanko_rucni_brzdy_{sn}", [(EQ[0] - 0.015, EQ[1] + s * 0.035, EQ[2]), (-1.680, s * 0.450, 0.200),
                                         (-2.100, s * 0.560, 0.260), (-2.400, s * 0.640, 0.290),
                                         (RX - 0.040, s * (HUB_R - 0.081 - 0.010), R - 0.050)],
             0.004, "Brzdy", mats["lanko"]),
        "Brzdy", S_EST, "zadni lanko v bovdenu od vyrovnavace podel ramene do stitu bubnu; delka bez zdroje",
        "Zarezlé lanko v bovdenu (u ramene a ve štítu): ruční nebrzdí nebo kolo zůstane přibrzděné "
        "(zadní kolo se hřeje). Natažené lanko: dlouhý zdvih páky.")

# =================================================================================================
for o in list(bpy.data.objects):
    if o.name.startswith("_"):
        bpy.data.objects.remove(o)
c.save(os.path.join(ROOT, "parts", "Podvozek_L2.blend"))
counts = {n: len(cols[n].objects) for n in GROUP}
lvl2 = sum(1 for o in bpy.data.objects if o.get("level") == 2)
print("Podvozek L2 OK", counts, "celkem", sum(counts.values()), "na L2", lvl2)
print("NEOZNACENO", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and "system" not in o])
print("BEZ PORUCH", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and not o.get("poruchy")])
ln = (Vector(STRUT_B) - Vector(STRUT_A)).length
print(f"DELKY stojka {ln*1000:.0f} mm, zadni tlumic {(Vector(db)-Vector(dt)).length*1000:.0f} mm")

c.preview(os.path.join(ROOT, "renders", "Podvozek_L2.png"))
c.preview(os.path.join(ROOT, "renders", "Podvozek_L2_spodek.png"), view=(0.6, -1.0, -0.6))


def closeup(path, names_hidden, frame_prefixes, view, distance=3.6):
    hid = [bpy.data.objects[nm] for nm in names_hidden]
    for o in hid:
        o.hide_render = True
    only = [o for o in bpy.data.objects if o.type in {"MESH", "CURVE"} and not o.hide_render
            and any(o.name.endswith(p) for p in frame_prefixes)
            and not o.name.startswith(("Brzdove_potrubi_P", "Brzdove_potrubi_Z"))]
    c.preview(path, view=view, only=only, distance=distance)
    for o in hid:
        o.hide_render = False


# right front corner (the side that hit the guard rail), seen from outside right, wheel removed
closeup(os.path.join(ROOT, "renders", "Podvozek_L2_predni_roh.png"), ["Pneu_PP", "Disk_kola_PP"],
        ["_PP"], view=(0.35, -1.0, 0.35))
# left rear drum mechanism, drum and wheel removed, seen from outside left
closeup(os.path.join(ROOT, "renders", "Podvozek_L2_zadni_buben.png"),
        ["Pneu_ZL", "Disk_kola_ZL", "Brzdovy_buben_ZL"], ["_ZL"], view=(0.05, 1.0, 0.05), distance=3.0)
