"""Level 3, work package MotorChlazeni: systems Motor and Chlazeni of the Dacia Logan MCV II
1.2 16V (Renault D4F 732/734, factory LPG), built self-contained (nothing loaded from Pohon_L2).

Run:  blender -b --factory-startup --python scripts/MotorChlazeni_L3.py
Out:  parts/MotorChlazeni_L3.blend (collections Motor, Chlazeni), renders/MotorChlazeni_L3*.png

What L3 adds over Pohon_L2 (repair detail, sources in stav/L3_MotorChlazeni.md):
- valve gear for the manual valve clearance check: SOHC, forked roller rockers on two rails with
  one adjusting screw + nut per valve (no hydraulic tappets, no shims), rocker cover shell with gasket;
- head gasket, cylinder head with 10 head bolts, pistons, crankshaft;
- timing belt drive: crank sprocket, cam pulley (2:1), toothed water pump, eccentric tension roller
  (no idler), upper and lower timing covers, oil pump housing with the timing mark;
- oil paths: filler neck, dipstick, oil filter with its boss, sump with drain plug, both crankcase
  ventilation hoses and the oil separator, flywheel bottom cover;
- cooling: radiator with tanks, necks and rubber mounts, fan motor, water chamber with thermostat,
  gasket, 3 bolts and bleed screw, pump inlet pipe, expansion tank with neck/cap, air bleed hose,
  heater hoses split at the two T-pieces where the LPG reducer hoses (PalivoLPG) connect,
  spring clamps on every hose end;
- engine mounts with their bolts: right mount (timing end), left gearbox mount, rear torque rod,
  multifunction accessory bracket.

Layout is the one of Pohon_L2 / ROZHRANI.md: crankshaft axis X=0.22, Z=0.40 along Y; timing belt
at -Y, flywheel and gearbox at +Y; intake manifold at the front (+X), exhaust at the rear (-X);
cylinder 1 at the flywheel end. Coordinates: metres, X forward, Y left, Z up.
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
PACKAGE = "MotorChlazeni"
SYSTEMS = c.PACKAGES[PACKAGE]          # ["Motor", "Chlazeni"]

# --- sources --------------------------------------------------------------------------------
ODHAD = "odhad"
RB = "https://www.renaultbook.ru/en/Logan/2/"
RB12 = RB + "power/petrol-1-2/"
RB_VALVES = RB12 + "regulirovka-zazora-v-klapanah"            # valve clearance order, grooved camshaft
RB_COVER = RB12 + "kryshka-koromysel-snyatie-i-ustanovka"     # rocker cover: 10 Nm, sealant, removal
RB_TIMING = RB12 + "privod-gazoraspredelitelnogo-mehanizma"   # belt, tension roller, mount 62 Nm
RB_HEAD_OFF = RB12 + "snyatie-golovki-bloka-cilindrov"
RB_HEAD_ON = RB12 + "ustanovka-golovki-bloka-cilindrov"       # 20 Nm + 230 deg, new bolts
RB_MFMOUNT = RB12 + "snyatie-i-ustanovka-mnogofunkcionalnoy-opory-dvigatelya"  # 50 Nm
RB_COMPR = RB12 + "proverka-kompressii"
RB_OIL = RB + "power/lubrication/sliv-i-zapravka-motornogo-masla"     # filler, dipstick, plug, filter 66 mm
RB_SUMP = RB + "power/lubrication/maslyanyy-poddon-dvigatelya"         # 10 Nm, sealant, flywheel cover 1 bolt
RB_OILP = RB + "power/lubrication/proverka-davleniya-motornogo-masla"  # 1.5 bar idle, 3.9 bar 3000 rpm
RB_COOL = RB + "power/cooling/obschie-svedeniya-o-sisteme-ohlazhdeniya"  # D4F circuit, items 1-11
RB_WCH = RB + "power/cooling/vodyanaya-kamera-termostat-i-truboprovody-sistemy-ohlazhdeniya"
RB_THERMO = RB + "power/cooling/snyatie-i-ustanovka-termostata"
RB_PUMP = RB + "power/cooling/vodyanoy-nasos"
RB_INLET = RB + "power/cooling/snyatie-i-ustanovka-vpusknogo-patrubka-vodyanogo-nasosa"
RB_RAD = RB + "power/cooling/radiator-sistemy-ohlazhdeniya"
RB_FILL = RB + "power/cooling/sliv-i-zapravka-sistemy-ohlazhdeniya"
RB_EXHMAN = RB + "power/exhaust/vypusknoy-kollektor-dvigatelya-d4f-1-2-l"   # oil vapour pipe (2)
RB_INTAKE = RB + "power/exhaust/vpusknoy-kollektor"
RB_KNOCK = RB + "power/fuel/datchik-detonacii"
RB_AIRBOX = RB + "power/exhaust/blok-vozdushnogo-filtra-dvigatel-d4f-1-2-l"
RB_COIL = RB + "power/electrics/snyatie-i-ustanovka-katushki-zazhiganiya-dvigatelya-d4f-1-2-l"
RB_ENGINE = RB12 + "obschie-svedeniya-o-benzinovom-dvigatele-1-2-l"
TN = ("https://pdfcoffee.com/12-l-renault-d4f-i4-engine-manual-pdf-free.html (Renault Technical Note 6004A, "
      "D4D/D4F, 77 11 328 182, 07/2004)")
GH = ("https://github.com/vladbranianu/mechanical-presentations/pull/2 (Sandero 1.2 16V D4F: SOHC, vidlicova "
      "vahadla s kladkou a serizovacimi srouby, bez hydr. zdvihatek; remen pohani kliku, vacku s 2x vic zuby, "
      "vodni cerpadlo a napinak)")
MR = "https://www.motorreviewer.com/engine.php?engine_id=47"
AD = "https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608"
NISSENS = "https://spareto.com/products/nissens-radiator-engine-cooling/637627"
OILF = ("https://carparts247.co.uk/hengst-filter-121648390.html (Hengst H97W12 pro 1.2 16V: O 65 x 64 mm) + "
        "klic Mot. 1330 O 66 mm (renaultbook)")
CLIO_OILF = "https://cliosport.net/threads/oil-filter-location-1-2-16v.50915/ (Clio II D4F: filtr vzadu na bloku nad pomocnym ramem / nad pravou poloosou)"
POLOHA = "; presna poloha odhad"

# --- scene ------------------------------------------------------------------------------------
c.reset_scene()
cols = {n: c.collection(n) for n in SYSTEMS}
mats = {n: c.material(n) for n in SYSTEMS}
M_HOSE = c.material("Hadice_pryz", (0.05, 0.05, 0.06, 1.0), roughness=0.8)
M_RUB = c.material("Pryz", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
M_MET = c.material("Kov", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
M_ALU = c.material("Hlinik", (0.72, 0.73, 0.75, 1.0), metallic=0.7, roughness=0.4)
M_STEEL = c.material("Ocel_tmava", (0.25, 0.25, 0.27, 1.0), metallic=0.8, roughness=0.4)
M_GASKET = c.material("Tesneni", (0.80, 0.55, 0.25, 1.0), metallic=0.3, roughness=0.5)
M_BELT = c.material("Remen", (0.03, 0.03, 0.03, 1.0), roughness=0.85)
M_YEL = c.material("Zluta_rukojet", (0.95, 0.80, 0.10, 1.0))
M_PLAST = c.material("Plast_cerny", (0.08, 0.08, 0.09, 1.0), roughness=0.6)
M_TANK = c.material("Plast_nadrzky", (0.85, 0.85, 0.80, 0.85), roughness=0.4)
M_FILTER = c.material("Olejovy_filtr_modry", (0.10, 0.25, 0.60, 1.0))

CX, CZ = 0.22, 0.40                       # crankshaft axis (interface)
BLOCK_Y = (-0.215, 0.10)
BORE = 0.069                              # auto-data, TN 6004A
PITCH = 0.0755                            # cylinder pitch: estimate
YC = sum(BLOCK_Y) / 2
CYL_Y = [YC + PITCH * k for k in (1.5, 0.5, -0.5, -1.5)]   # cylinder 1 at the flywheel end (TN 10A-12)
DECK_Z = 0.59
GASKET_T = 0.00049                        # TN 6004A: 0.49 +- 0.04 mm
HEAD_Z0 = DECK_Z + GASKET_T
HEAD_H = 0.099                            # TN 6004A: head height 99 +- 0.05 mm
HEAD_TOP = HEAD_Z0 + HEAD_H               # 0.6895
COVER_TOP = 0.74
HEAD_Y = (BLOCK_Y[0] + 0.005, BLOCK_Y[1] - 0.005)
BELT_Y = BLOCK_Y[0] - 0.017              # timing belt plane (outside the block end face)
CAM_X, CAM_Z = 0.185, HEAD_TOP           # camshaft axis: offset to the exhaust side (plugs are central)


# =============================================================================================
# bmesh helpers
# =============================================================================================
AXES = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}


def _rot_to(direction):
    d = Vector(AXES.get(direction, direction) if isinstance(direction, str) else direction).normalized()
    return Vector((0, 0, 1)).rotation_difference(d).to_matrix()


def add_box(bm, lo, hi):
    r = bmesh.ops.create_cube(bm, size=1.0)
    ctr = [(a + b) / 2 for a, b in zip(lo, hi)]
    sz = [b - a for a, b in zip(lo, hi)]
    for v in r["verts"]:
        v.co = Vector((ctr[0] + v.co.x * sz[0], ctr[1] + v.co.y * sz[1], ctr[2] + v.co.z * sz[2]))


def add_lathe(bm, profile, centre, direction, seg=24, closed=False):
    """Revolve profile [(radius, height)] about the axis through centre along direction."""
    rot = _rot_to(direction)
    ctr = Vector(centre)
    rings = []
    for r, h in profile:
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            ring.append(bm.verts.new(ctr + rot @ Vector((r * math.cos(a), r * math.sin(a), h))))
        rings.append(ring)
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for r0, r1 in pairs:
        for k in range(seg):
            k2 = (k + 1) % seg
            try:
                bm.faces.new((r0[k], r0[k2], r1[k2], r1[k]))
            except ValueError:
                pass
    for ring, flip in (() if closed else ((rings[0], True), (rings[-1], False))):
        try:
            bm.faces.new(list(reversed(ring)) if flip else ring)
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=[v for r in rings for v in r], dist=1e-7)


def add_cyl(bm, centre, r, depth, direction, seg=24, r2=None):
    r2 = r if r2 is None else r2
    add_lathe(bm, [(r, -depth / 2), (r2, depth / 2)], centre, direction, seg)


def add_rod(bm, a, b, r, seg=16):
    a, b = Vector(a), Vector(b)
    add_cyl(bm, (a + b) / 2, r, (b - a).length, b - a, seg)


def add_hex(bm, centre, across_flats, depth, direction):
    add_cyl(bm, centre, across_flats / 2 / math.cos(math.pi / 6), depth, direction, seg=6)


def add_torus(bm, centre, direction, R, r, seg=24, seg2=8):
    rot = _rot_to(direction)
    ctr = Vector(centre)
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for j in range(seg2):
            b = 2 * math.pi * j / seg2
            rr = R + r * math.cos(b)
            ring.append(bm.verts.new(ctr + rot @ Vector((rr * math.cos(a), rr * math.sin(a), r * math.sin(b)))))
        rings.append(ring)
    for i in range(seg):
        r0, r1 = rings[i], rings[(i + 1) % seg]
        for j in range(seg2):
            j2 = (j + 1) % seg2
            bm.faces.new((r0[j], r1[j], r1[j2], r0[j2]))


def add_prism(bm, pts, a0, a1, axis="Y"):
    """Extrude a closed 2D outline along an axis. pts: (x,z) for Y, (y,z) for X, (x,y) for Z."""
    def p3(u, v, w):
        return {"Y": (u, w, v), "X": (w, u, v), "Z": (u, v, w)}[axis]
    lo = [bm.verts.new(p3(u, v, a0)) for u, v in pts]
    hi = [bm.verts.new(p3(u, v, a1)) for u, v in pts]
    n = len(pts)
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new((lo[k], lo[k2], hi[k2], hi[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


def rounded_rect(x0, x1, z0, z1, r, n=4):
    """Outline of a rectangle with rounded corners (2D), counter-clockwise."""
    pts = []
    for cx_, cz_, a0 in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx_ + r * math.cos(a), cz_ + r * math.sin(a)))
    return pts


# =============================================================================================
# object helpers
# =============================================================================================
def put(obj, system, level, source, note, poruchy, mat):
    c.tag(obj, system, level, source, note, poruchy)
    obj.data.materials.clear()
    obj.data.materials.append(mat or mats[system])
    return obj


def part(name, system, build, mat=None, level=1, source=ODHAD, note="", poruchy="", smooth=False):
    bm = bmesh.new()
    build(bm)
    obj = c.mesh_from_bmesh(name, bm, cols[system])
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    return put(obj, system, level, source, note, poruchy, mat)


def box(name, system, lo, hi, **kw):
    return part(name, system, lambda bm: add_box(bm, lo, hi), **kw)


def cyl(name, system, centre, r, depth, direction, seg=24, **kw):
    kw.setdefault("smooth", True)
    return part(name, system, lambda bm: add_cyl(bm, centre, r, depth, direction, seg), **kw)


def hose(name, system, pts, r, mat=None, level=1, source=ODHAD, note="", poruchy=""):
    o = c.tube(name, pts, r, cols[system], mat or M_HOSE, smooth=True)
    c.tag(o, system, level, source, note, poruchy)
    return o


CLAMPS = []


def clamp(name, system, at, toward, r_hose, source=ODHAD, note="pruzinova spona (sundava se klestemi Mot. 1448)"):
    """Spring hose clamp at a hose end: torus around the hose, oriented along the hose."""
    d = Vector(toward) - Vector(at)
    ctr = Vector(at) + d.normalized() * 0.012
    o = part(name, system, lambda bm: add_torus(bm, ctr, d, r_hose + 0.0025, 0.0022, 20, 6), mat=M_MET,
             level=1, source=source, note=note,
             poruchy="Povolená nebo zkorodovaná spona: kapka kapaliny u hrdla, bílé krusty. Kontrola: za tepla "
                     "zkontrolovat suchost hrdla; pružinovou sponu stáhnout kleštěmi, nikdy nepřetahovat šroubovou.",
             smooth=True)
    CLAMPS.append(o.name)
    return o


def hose_with_clamps(name, system, pts, r, clamp_names=(None, None), **kw):
    o = hose(name, system, pts, r, **kw)
    if clamp_names[0]:
        clamp(clamp_names[0], system, pts[0], pts[1], r)
    if clamp_names[1]:
        clamp(clamp_names[1], system, pts[-1], pts[-2], r)
    return o


# =============================================================================================
# MOTOR
# =============================================================================================
S = "Motor"

# --- cylinder block: cross-section (X,Z) extruded along Y; skirt below the crank axis ------------
BLOCK_PROFILE = [(0.118, 0.34), (0.322, 0.34), (0.326, 0.40), (0.322, 0.47), (0.318, DECK_Z),
                 (0.122, DECK_Z), (0.118, 0.47), (0.114, 0.40)]
part("Blok_valcu", S, lambda bm: add_prism(bm, BLOCK_PROFILE, BLOCK_Y[0], BLOCK_Y[1]), level=1,
     source=f"{MR} (litinovy blok); {AD} (vrtani 69, zdvih 76.8); {TN} (rovinnost bloku max 0.03 mm); obrys odhad",
     note="litinovy blok D4F, 4 valce v rade, napric; valec 1 u setrvacniku (+Y). Stitek motoru pod sacim "
          "potrubim. Na bloku vzadu: drzak olejoveho filtru (strana filtru nese i znacku polohy tesneni hlavy, TN). "
          "Na konci u rozvodu: teleso olejoveho cerpadla se znackou rozvodu a vodni cerpadlo za remenem.",
     poruchy="Netěsné těsnění pod hlavou (mezi blokem a hlavou): úbytek chladicí kapaliny bez stopy, bílý sladký "
             "dým, olej béžový „majonéza“ pod víčkem, bublinky v expanzní nádržce. Spotřeba oleje „po litrech“ je "
             "spíš kroužky pístů a těsnění dříků ventilů (modrý dým po startu a při ubrání plynu) nebo ucpané "
             "odvětrání klikové skříně. Kontrola: měření komprese (renaultbook: vyšroubovat svíčky, diagnostikou "
             "VP036 zakázat vstřik, plný plyn), test CO2 v expanzní nádržce.")

for i, y in enumerate(CYL_Y, 1):
    cyl(f"Valec_{i}", S, (CX, y, 0.53), BORE / 2, 0.12, "Z", mat=M_MET, level=2,
        source=f"vrtani 69 mm: {AD}; {TN} (tridy vrtani D4F A/B 68.976/68.989 mm); roztec valcu odhad",
        note=f"vrtani valce {i} (skryte v bloku); valec 1 u setrvacniku ({TN}, 10A-12); poradi zapalovani 1-3-4-2",
        poruchy="Opotřebené pístní kroužky nebo rýhy ve válci: spotřeba oleje, modrý dým, nízká komprese. "
                "Kontrola: komprese suchá a pak s lžičkou oleje ve válci - když stoupne, jsou to kroužky.")
    cyl(f"Pist_{i}", S, (CX, y, 0.545), BORE / 2 - 0.0002, 0.045, "Z", mat=M_ALU, level=2,
        source=f"prumer podle vrtani 69 mm ({AD}, {TN}); vyska pistu a poloha odhad (v polovine zdvihu)",
        note=f"pist valce {i} se tremi krouzky (2 tesnici, 1 stiraci) - poloha v polovine zdvihu, tak jak se "
             "nastavuje pri montazi hlavy (renaultbook: pisty do poloviny zdvihu, aby nenarazily do ventilu)",
        poruchy="Zapečené stírací kroužky (krátké jízdy, LPG, prodloužené výměny oleje): olej se dostává do "
                "spalovacího prostoru = pálení oleje, olejová svíčka toho válce. Kontrola: komprese mokrá/suchá, "
                "endoskop svíčkovým otvorem (karbon na dně pístu, rýhy).")
cyl("Klikovy_hridel", S, (CX, (BLOCK_Y[0] - 0.012 + BLOCK_Y[1]) / 2, CZ), 0.022, BLOCK_Y[1] - BLOCK_Y[0] + 0.012, "Y",
    mat=M_STEEL, level=2, source=f"{TN} (hlavni capy O 44 mm, ojnicni 40 mm; vika 20 Nm + 76 st.)",
    note="klikovy hridel (hlavni capy O 44 mm); predni konec nese rozvodove kolo a remenici, zadni setrvacnik",
    poruchy="Opotřebená ložiska: klepání zespodu, nízký tlak oleje (renaultbook: 1,5 bar volnoběh, min. 3,9 bar "
            "při 3000 ot./min).")

# --- head gasket: 0.49 mm plate with 4 bore holes -----------------------------------------------
def build_gasket(bm):
    x0, x1, y0, y1 = 0.122, 0.318, HEAD_Y[0], HEAD_Y[1]
    outer = [bm.verts.new(p) for p in ((x0, y0, DECK_Z), (x1, y0, DECK_Z), (x1, y1, DECK_Z), (x0, y1, DECK_Z))]
    edges = [bm.edges.new((outer[k], outer[(k + 1) % 4])) for k in range(4)]
    for y in CYL_Y:
        ring = [bm.verts.new((CX + (BORE / 2 + 0.002) * math.cos(2 * math.pi * k / 32),
                              y + (BORE / 2 + 0.002) * math.sin(2 * math.pi * k / 32), DECK_Z)) for k in range(32)]
        edges += [bm.edges.new((ring[k], ring[(k + 1) % 32])) for k in range(32)]
    res = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=True, edges=edges)
    faces = [f for f in res["geom"] if isinstance(f, bmesh.types.BMFace)]
    ext = bmesh.ops.extrude_face_region(bm, geom=faces)
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += GASKET_T
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


part("Tesneni_pod_hlavou", S, build_gasket, mat=M_GASKET, level=3,
     source=f"{TN} (tloustka 0.49 +- 0.04 mm, 2 stredici kolicky v bloku, vzdy nove); {RB_HEAD_ON} (cisteni ploch)",
     note="tesneni pod hlavou (vicevrstve kovove), tloustka 0.49 mm; nasazuje se na 2 stredici kolicky v bloku, "
          "znacka polohy na strane olejoveho filtru (TN). Pri montazi: plochy jen chemicky a drevenou/plastovou "
          "spachtli, nepoškrabat hlinik; pisty do poloviny zdvihu; nove srouby hlavy.",
     poruchy="Propálené těsnění: (a) mezi válcem a vodním kanálem - bublinky v expanzní nádržce, přetlak v "
             "chlazení, úbytek kapaliny, bílý dým; (b) mezi válci - dva sousední válce mají nízkou kompresi, "
             "vynechávání; (c) do olejového kanálu - béžový olej. Na LPG a při přehřátí (málo kapaliny, "
             "zaseknutý termostat) častější. Kontrola: komprese (dva sousední válce nízko), test CO2 ve "
             "výparech nádržky, hledat olej v kapalině a kapalinu v oleji.")

# --- cylinder head (aluminium), 99 mm high ------------------------------------------------------
HEAD_PROFILE = [(0.122, HEAD_Z0), (0.318, HEAD_Z0), (0.320, HEAD_Z0 + 0.06), (0.316, HEAD_TOP),
                (0.124, HEAD_TOP), (0.120, HEAD_Z0 + 0.06)]
part("Hlava_valcu", S, lambda bm: add_prism(bm, HEAD_PROFILE, HEAD_Y[0], HEAD_Y[1]), mat=M_ALU, level=3,
     source=f"{TN} (vyska hlavy 99 +- 0.05 mm, max. prohnuti 0.05 mm, 10 sroubu); {MR}; {GH}",
     note="hlinikova hlava 16V, jeden vackovy hridel (SOHC), vidlicova vahadla s kladkou a serizovacimi srouby; "
          "BEZ hydraulickych zdvihatek a bez podlozek - vule se seriduje sroubem a matici na vahadle. Sani vpredu, "
          "vyfuk vzadu, svicky uprostred. Demontaz (renaultbook): minus baterie, kryt vahadel, konektory lambdy a "
          "teploty kapaliny, hadice z vodni komory, priruba vyfuku, 10 sroubu hlavy.",
     poruchy="Prohnutá hlava po přehřátí (víc než 0,05 mm): propálené těsnění, úbytek kapaliny. Opotřebená sedla "
             "ventilů na LPG: vůle ventilů se zmenšuje až na nulu, ventil nedosedá, propálí se = nízká komprese, "
             "vynechávání hlavně za studena a na LPG. Těsnění dříků ventilů ztvrdlá: modrý dým po startu a "
             "při brzdění motorem = pálení oleje.")

HEAD_BOLT_Y = [YC + PITCH * k for k in (1.93, 1.0, 0.0, -1.0, -1.93)]
for n, (x, y) in enumerate([(xx, yy) for yy in HEAD_BOLT_Y for xx in (0.143, 0.297)], 1):
    part(f"Sroub_hlavy_{n:02d}", S,
         lambda bm, x=x, y=y: (add_cyl(bm, (x, y, HEAD_TOP + 0.0015), 0.0085, 0.003, "Z", 20),
                               add_cyl(bm, (x, y, HEAD_TOP + 0.0085), 0.0065, 0.011, "Z", 12),
                               add_cyl(bm, (x, y, HEAD_TOP - 0.06), 0.0045, 0.12, "Z", 10)),
         mat=M_STEEL, level=2,
         source=f"{TN} (10 sroubu; 20 Nm, povolit, 20 Nm + 230 +- 6 st.; vzdy nove, neolejovat); {RB_HEAD_ON}; "
                "polohy odhad (5 na kazde strane, mezi valci)",
         note="sroub hlavy (vzdy novy, neolejovat, vycistit olej z otvoru). Utahovani: vsechny 20 Nm v poradi, "
              "pak po jednom povolit a znovu 20 Nm + 230 +- 6 st. uhlomerem; dodatecne nedotahovat.",
         poruchy="Znovu použitý (vytažený) šroub nebo olej v otvoru: hlava není dotažená, těsnění propálí.")

# --- valve gear (under the rocker cover) ----------------------------------------------------------
VALVE_SRC = (f"{GH}; {TN} (vule za studena: sani 0.10 +- 0.05, vyfuk 0.15 +- 0.05 mm (10A); jinde 0.05-0.15 / "
             f"0.10-0.20 mm; matice serizovaciho sroubu 10 Nm); {RB_VALVES} (poradi serizeni); usporadani odhad")
VALVE_NOTE = ("Seřízení za studena (renaultbook): kolík PMH Mot. 1054 do setrvačníku = válec 1 v HÚ, úhloměr na "
              "nulu, pak kliku po směru hodin (ze strany rozvodů): +20 st. -> výfuk E1 a E3; +240 st. -> sání A1 a "
              "A3; +120 st. -> výfuk E2 a E4; +240 st. -> sání A2 a A4. Měrka mezi šroub a dřík ventilu, povolit "
              "matici, šroubem nastavit, držet šroub a dotáhnout matici 10 Nm, přeměřit. Hodnoty: TN 6004A sání "
              "0,10 +- 0,05 a výfuk 0,15 +- 0,05 mm; renaultbook rozlišuje vačku s drážkou a bez (jiné hodnoty) - "
              "před seřízením ověřit drážku (I) na vačce a hodnotu v dílenské příručce.")
cam_lobes = []


def build_camshaft(bm):
    add_cyl(bm, (CAM_X, (HEAD_Y[0] - 0.012 + HEAD_Y[1]) / 2, CAM_Z), 0.012, HEAD_Y[1] - HEAD_Y[0] + 0.012, "Y", 20)
    for i, y in enumerate(CYL_Y):
        for k, dy in enumerate((0.0, 0.03)):          # inlet lobe under the inlet rocker roller, exhaust beside
            a = math.radians(90 * i + 45 * k)
            off = Vector((math.cos(a), 0, math.sin(a))) * 0.004
            add_cyl(bm, Vector((CAM_X, y + dy, CAM_Z)) + off, 0.016, 0.010, "Y", 20)


part("Vackovy_hridel", S, build_camshaft, mat=M_STEEL, level=1, smooth=True,
     source=f"{GH} (1 vacka, 16 ventilu, vidlicova vahadla: 8 vacek); {TN} (axialni vule 0.08-0.178 mm; vika "
            f"lozisek 5 a 9 Nm); {RB_VALVES} (verze s drazkou (I)); poloha odhad",
     note="vackovy hridel: 8 vacek (1 sani + 1 vyfuk na valec, kazda tlaci vidlicove vahadlo na 2 ventily); "
          "znacka na remenici vacky proti znacce na krytu vahadel (renaultbook). Drazka (I) na vacce urcuje "
          "verzi a tedy hodnotu vule.",
     poruchy="Opotřebené vačky (málo oleje, staré mazivo): ťukání, menší výkon. Kontrola: pod víkem hledat "
             "vybroušené vačky a kalné olejové usazeniny.")
for name, x in (("Osa_vahadel_sani", 0.255), ("Osa_vahadel_vyfuk", 0.155)):
    cyl(name, S, (x, (HEAD_Y[0] + HEAD_Y[1]) / 2, HEAD_TOP + 0.024), 0.0075, HEAD_Y[1] - HEAD_Y[0] - 0.01, "Y",
        mat=M_STEEL, level=1, source=f"{TN} ('rampes de culbuteurs' se sroubuji); {GH}; poloha odhad",
        note="osa (rampa) vahadel prisroubovana k hlave", poruchy="Opotřebené pouzdro vahadla: ťukání ventilů.")

INL_X, EXH_X = 0.300, 0.140             # valve-tip rows (inlet front, exhaust rear)
VZ = HEAD_TOP + 0.016                   # valve tip height
for i, y in enumerate(CYL_Y, 1):
    def inlet_rocker(bm, y=y):
        for s_ in (-1, 1):              # two side plates straddle the plug well (forked rocker)
            add_box(bm, (CAM_X - 0.006, y + s_ * 0.0205 - 0.0025, HEAD_TOP + 0.017),
                    (INL_X + 0.006, y + s_ * 0.0205 + 0.0025, HEAD_TOP + 0.031))
        add_cyl(bm, (CAM_X, y, HEAD_TOP + 0.020), 0.0055, 0.036, "Y", 16)        # roller + axle
        add_cyl(bm, (0.255, y, HEAD_TOP + 0.024), 0.0105, 0.04, "Y", 16)         # pivot boss
    part(f"Vahadlo_sani_{i}", S, inlet_rocker, mat=M_MET, level=1, source=VALVE_SRC,
         note=f"vidlicove vahadlo sani valce {i}: kladka na vacce, vidlice se 2 serizovacimi srouby nad 2 sacimi "
              "ventily, obe ramena obchazi studnu svicky. " + VALVE_NOTE,
         poruchy="Velká vůle: ťukání (hlučné, ale neškodí hned). Malá nebo nulová vůle (sedla se na LPG zapadají): "
                 "ventil nedosedne, propálí se, nízká komprese, vynechávání. Měřit spárovou měrkou za studena.")

    def exhaust_rocker(bm, y=y):
        add_box(bm, (CAM_X - 0.006, y + 0.026, HEAD_TOP + 0.017), (0.160, y + 0.034, HEAD_TOP + 0.031))
        add_box(bm, (EXH_X - 0.006, y - 0.0215, HEAD_TOP + 0.022), (0.160, y + 0.034, HEAD_TOP + 0.031))
        add_cyl(bm, (CAM_X, y + 0.03, HEAD_TOP + 0.020), 0.0055, 0.010, "Y", 16)
        add_cyl(bm, (0.155, y + 0.03, HEAD_TOP + 0.024), 0.0105, 0.012, "Y", 16)
    part(f"Vahadlo_vyfuk_{i}", S, exhaust_rocker, mat=M_MET, level=1, source=VALVE_SRC,
         note=f"vidlicove vahadlo vyfuku valce {i}: kladka na vacce, vidlice se 2 serizovacimi srouby nad 2 "
              "vyfukovymi ventily. " + VALVE_NOTE,
         poruchy="Výfukové ventily jsou na LPG nejvíc tepelně namáhané: zmenšená vůle = propálený ventil, válec "
                 "bez komprese.")
    for kind, x in (("sani", INL_X), ("vyfuk", EXH_X)):
        def screws(bm, x=x, y=y):
            for s_ in (-1, 1):
                add_cyl(bm, (x, y + s_ * 0.017, VZ + 0.012), 0.003, 0.024, "Z", 10)        # screw
                add_hex(bm, (x, y + s_ * 0.017, HEAD_TOP + 0.034), 0.010, 0.005, "Z")      # lock nut
        part(f"Serizovaci_srouby_{kind}_{i}", S, screws, mat=M_STEEL, level=1, source=VALVE_SRC,
             note=f"2 serizovaci srouby s pojistnou matici (10 Nm) nad ventily {kind} valce {i}; mezi sroub a drik "
                  "ventilu se vklada spárová měrka. " + VALVE_NOTE,
             poruchy="Povolená pojistná matice: vůle se rozjede, ťukání nebo nedosedající ventil.")

        def valves(bm, x=x, y=y):
            for s_ in (-1, 1):
                add_cyl(bm, (x, y + s_ * 0.017, HEAD_TOP - 0.045), 0.0028, 0.122, "Z", 10)         # stem
                add_cyl(bm, (x, y + s_ * 0.017, HEAD_Z0 + 0.003), 0.0135, 0.004, "Z", 20)          # head
                add_lathe(bm, [(0.0095, -0.02), (0.0095, 0.0)], (x, y + s_ * 0.017, HEAD_TOP + 0.004), "Z", 14)
        part(f"Ventily_{kind}_{i}", S, valves, mat=M_MET, level=1, smooth=True,
             source=f"{GH} (4 ventily na valec); {TN} (tesneni driku vzdy nova)",
             note=f"2 ventily {kind} valce {i} s pruzinou, miskou a tesnenim driku",
             poruchy="Ztvrdlá těsnění dříků: olej stéká po dříku do válce = modrý dým po startu a při brzdění "
                     "motorem, olejová svíčka. Oprava: výměna těsnění dříků (hlava může zůstat na motoru se "
                     "stlačeným vzduchem ve válci) nebo v servisu.")

# --- rocker cover: aluminium shell with gasket and bolts ---------------------------------------
COVER_Y = (HEAD_Y[0] + 0.005, HEAD_Y[1] - 0.005)
COVER_PROFILE = [(0.13, HEAD_TOP + 0.0015), (0.31, HEAD_TOP + 0.0015), (0.31, 0.718), (0.29, COVER_TOP),
                 (0.15, COVER_TOP), (0.13, 0.718)]


def build_cover(bm):
    add_prism(bm, COVER_PROFILE, COVER_Y[0], COVER_Y[1])
    bottom = [f for f in bm.faces if f.normal.z < -0.9]
    bmesh.ops.delete(bm, geom=bottom, context="FACES_ONLY")


cover = part("Kryt_vahadel", S, build_cover, mat=M_ALU, level=2,
             source=f"{RB_COVER} (10 Nm v poradi, silikon na loziska vacky c. 1 a 5 a kolem 4 zadnich otvoru, nove "
                    f"tesneni); {TN} (12 Nm); {RB_AIRBOX} (skrin filtru se z nej vypaci); {RB_TIMING} (znacka "
                    "vacky na krytu); tvar odhad",
             note="hlinikovy kryt vahadel (viko hlavy); na nem sedi skrin vzduchoveho filtru, je k nemu prisroubovano "
                  "i saci potrubi (8 Nm). Demontaz pro serizeni vule: minus baterie, skrin filtru, saci potrubi, "
                  "civka, kabely z krytu, srouby. Montaz: nove tesneni, silikon na loziska vacky 1 a 5 a kolem 4 "
                  "zadnich otvoru, utahovat v poradi na 10 Nm (TN uvadi 12 Nm). Nepoškrabat hliníkové plochy.",
             poruchy="Prosakující těsnění víka: olej stéká do studní svíček, koncovky VN kabelů v oleji = přeskakování "
                     "jiskry, škubání, horší za vlhka; olej na výfukových svodech = zápach a kouř zpod kapoty. "
                     "Kontrola: po sundání skříně filtru vytáhnout koncovky, zda nejsou mastné; obejít spáru víka.")
sol = cover.modifiers.new("Skorepina", "SOLIDIFY")
sol.thickness = 0.004
sol.offset = -1.0


def build_cover_gasket(bm):
    x0, x1, y0, y1, w = 0.13, 0.31, COVER_Y[0], COVER_Y[1], 0.005
    add_box(bm, (x0, y0, HEAD_TOP), (x1, y0 + w, HEAD_TOP + 0.0015))
    add_box(bm, (x0, y1 - w, HEAD_TOP), (x1, y1, HEAD_TOP + 0.0015))
    add_box(bm, (x0, y0, HEAD_TOP), (x0 + w, y1, HEAD_TOP + 0.0015))
    add_box(bm, (x1 - w, y0, HEAD_TOP), (x1, y1, HEAD_TOP + 0.0015))


part("Tesneni_krytu_vahadel", S, build_cover_gasket, mat=M_RUB, level=2, source=RB_COVER,
     note="pryzove tesneni krytu vahadel (vzdy nove) + silikon v rozich u lozisek vacky",
     poruchy="Ztvrdlé těsnění: olej ve studních svíček a na svodech (viz Kryt_vahadel).")


def build_cover_bolts(bm):
    ys = [COVER_Y[0] + 0.012 + k * (COVER_Y[1] - COVER_Y[0] - 0.024) / 4 for k in range(5)]
    for y in ys:
        for x in (0.137, 0.303):
            add_hex(bm, (x, y, 0.7275), 0.010, 0.006, "Z")


part("Srouby_krytu_vahadel", S, build_cover_bolts, mat=M_STEEL, level=1,
     source=f"{RB_COVER} (10 Nm, poradi podle obrazku); pocet a polohy odhad",
     note="srouby krytu vahadel po obvodu (pocet 10 odhad); utahovat v poradi od stredu, 10 Nm")
# --- spark plug wells: 30 mm bores from the cover top down to the plug seat (Z 0.625, 115 mm) ------
PLUG_SEAT_Z = 0.625                      # agreed with ZapalovaniElektrika_L3 (NGK LZKAR7B, reach 26.5 mm)
WELL_R = 0.015


def apply_mod(obj, mod):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def cut_wells(obj):
    """Bore the plug wells (and the M12 plug thread holes) out of a solid part."""
    bm = bmesh.new()
    for y in CYL_Y:
        add_cyl(bm, (CX, y, (PLUG_SEAT_Z + COVER_TOP + 0.02) / 2), WELL_R, COVER_TOP + 0.02 - PLUG_SEAT_Z, "Z", 32)
        add_cyl(bm, (CX, y, (HEAD_Z0 - 0.005 + PLUG_SEAT_Z) / 2), 0.006, PLUG_SEAT_Z - HEAD_Z0 + 0.005, "Z", 16)
    cutter = c.mesh_from_bmesh("_rezac_studni", bm, cols["Motor"])
    for m in list(obj.modifiers):
        apply_mod(obj, m)
    b = obj.modifiers.new("Studny", "BOOLEAN")
    b.operation = "DIFFERENCE"
    b.solver = "EXACT"
    b.object = cutter
    apply_mod(obj, b)
    bpy.data.objects.remove(cutter)


cut_wells(bpy.data.objects["Hlava_valcu"])
cut_wells(cover)
for i, y in enumerate(CYL_Y, 1):
    part(f"Studna_svicky_{i}", S, lambda bm, y=y: (
        add_lathe(bm, [(WELL_R, PLUG_SEAT_Z), (WELL_R + 0.0025, PLUG_SEAT_Z), (WELL_R + 0.0025, COVER_TOP - 0.006),
                       (WELL_R + 0.004, COVER_TOP - 0.006), (WELL_R + 0.004, COVER_TOP + 0.002),
                       (WELL_R, COVER_TOP + 0.002)], (CX, y, 0.0), "Z", 32, closed=True),
        add_lathe(bm, [(0.006, PLUG_SEAT_Z - 0.0015), (WELL_R, PLUG_SEAT_Z - 0.0015), (WELL_R, PLUG_SEAT_Z),
                       (0.006, PLUG_SEAT_Z)], (CX, y, 0.0), "Z", 32, closed=True)),
        mat=M_ALU, level=2, smooth=True,
        source=f"{RB_COIL}; hloubka 115 mm a O 30 mm sjednoceno se ZapalovaniElektrika_L3 (svicka NGK LZKAR7B, "
               "zavit 26.5 mm, sedlo Z 0.625); stena a tesnici krouzek nahore odhad",
        note=f"studna svicky valce {i}: vrtani O 30 mm skrz kryt vahadel a hlavu, 115 mm hluboko k sedlu svicky; "
             "nahore tesnici krouzek v krytu vahadel (valec 1 u setrvacniku)",
        poruchy="Voda nebo olej ve studni: vynechávání tohoto válce, kontrolka motoru, typicky po dešti, myčce, "
                "jízdě sněhem. Kontrola: vytáhnout koncovku, posvítit do studny, vysušit stlačeným vzduchem; olej "
                "ve studni = vyměnit těsnění krytu vahadel (kroužky studní jsou jeho součástí).")

# --- crankcase ventilation (oil vapour) ----------------------------------------------------------
box("Odlucovac_oleje", S, (0.150, 0.045, COVER_TOP), (0.195, 0.083, COVER_TOP + 0.012), mat=M_PLAST, level=1,
    source=f"{RB_COIL} (hadice odvetrani u civky); https://www.autopartspro.co.uk/carparts-online/crankcase-breather/"
           "renault-logan/logan-i-ls (Logan I: hadice 'od krytu hlavy k odlucovaci oleje'); tvar a poloha odhad",
    note="odlucovac olejovych par na krytu vahadel; z nej hadice do skrine vzduchoveho filtru",
    poruchy="Zanesený odlučovač (kal, v zimě led z kondenzátu při krátkých jízdách): přetlak v klikové skříni "
            "vytlačuje olej těsněními a strhává olejovou mlhu do sání = spotřeba oleje, zaolejovaná vložka "
            "filtru a škrticí klapka. Kontrola: po zastavení motoru sundat víčko oleje za běhu - silný proud par "
            "= přetlak (blow-by, kroužky).")
hose_with_clamps("Odvetrani_klikove_skrine", S, [(0.172, 0.064, COVER_TOP + 0.012), (0.20, 0.068, 0.763),
                                                  (0.25, 0.066, 0.768)], 0.008, level=2,
                 clamp_names=("Spona_odvetrani_odlucovac", None),
                 source=f"{RB_COIL} (hadice odvetrani klikove skrine, odsouva se pri demontazi civky); {RB_AIRBOX}",
                 note="hadice olejovych par z odlucovace na krytu do skrine vzduchoveho filtru (pred klapku)" + POLOHA,
                 poruchy="Ucpaná nebo prasklá hadice: přetlak v klikové skříni tlačí olej ven a do sání (spotřeba "
                         "oleje, zaolejovaný filtr), prasklá hadice = falešný vzduch, kolísavé otáčky. Kontrola: "
                         "hadice pružná, bez trhlin, uvnitř bez kalu a ledu (v mrazu může zamrznout). Hadice leží "
                         "přes VN kabel válce 1 (proto se při sundání cívky odsouvá, renaultbook): olejová mlha nebo "
                         "tření na kabelu = přeskok jiskry na válci 1; zkontrolovat i kabel pod hadicí.")
cyl("Odvetrani_hrdlo_bloku", S, (0.111, 0.096, 0.50), 0.010, 0.016, "X", mat=M_MET, level=1,
    source=f"{RB_EXHMAN} (pri demontazi vyfukoveho svodu se odpojuje 'trubka odvetrani olejovych par (2)'); poloha odhad",
    note="hrdlo odvetrani klikove skrine na zadni strane bloku (u vyfukoveho svodu)")
hose_with_clamps("Hadice_odvetrani_bloku", S, [(0.103, 0.096, 0.50), (0.095, 0.097, 0.58), (0.110, 0.097, 0.660),
                                              (0.133, 0.083, 0.690)], 0.0075, level=2,  # under the rear engine harness
                 clamp_names=("Spona_odvetrani_blok", "Spona_odvetrani_kryt"),
                 source=f"{RB_EXHMAN} (trubka olejovych par (2) se odpojuje pri sundani svodu); trasa odhad",
                 note="trubka olejovych par z klikove skrine (zadni strana bloku) nahoru za vyfukovym svodem do krytu "
                      "vahadel / odlucovace; pri demontazi svodu se odpojuje (renaultbook)",
                 poruchy="Vedle horkého svodu: ztvrdne a praskne = falešný vzduch, olejová mlha na svodu (zápach "
                         "spáleného oleje). Ucpaná kalem: přetlak v motoru, olej uniká těsněními a jde do sání.")

# --- oil filler, dipstick ------------------------------------------------------------------------
hose("Plnici_hrdlo_oleje", S, [(0.300, -0.198, 0.722), (0.330, -0.228, 0.745), (0.345, -0.250, 0.772)], 0.016,
     mat=M_PLAST, level=1,
     source=f"{RB_INTAKE} (plnici hrdlo drzene sroubem, sundava se se sacim potrubim); {RB_OIL} (vicko (1)); "
            "poloha u konce rozvodu mimo skrin filtru odhad",
     note="plnici hrdlo oleje z krytu vahadel dopredu nahoru u konce rozvodu (mimo skrin filtru), drzene sroubem. "
          "Dolevat po malych davkach, pak 10 min pockat a merit (renaultbook); nepresahnout MAX.",
     poruchy="Chybí víčko nebo těsnění: olej stříká po motoru, falešný vzduch, kolísavé otáčky. Béžová pěna pod "
             "víčkem: v zimě kondenzát při krátkých jízdách, trvale = podezření na těsnění pod hlavou.")
cyl("Vicko_plniciho_hrdla_oleje", S, (0.345, -0.252, 0.784), 0.022, 0.022, "Z", mat=M_YEL, level=1,
    source=RB_OIL, note="vicko plniciho hrdla oleje (1) - zlute/cerne, na 1/4 otacky",
    poruchy="Prasklé těsnění víčka: olejová mlha kolem, falešný vzduch.")
DIP = [(0.316, -0.185, 0.40), (0.321, -0.185, 0.55), (0.37, -0.186, 0.655), (0.40, -0.188, 0.70),
       (0.44, -0.19, 0.735)]   # tube along the block face, inboard of the alternator
hose("Merka_oleje", S, DIP, 0.005, mat=M_MET, level=2,
     source=f"{RB_KNOCK} (merka vpredu, pres ni se jde ke snimaci klepani); {RB_INTAKE} (prichycena k sacimu "
            f"potrubi); {RB_OIL} (merka (2))" + POLOHA,
     note="vodici trubka merky vpredu z bloku nahoru, prichycena k sacimu potrubi. Mereni: auto na rovine, studeny "
          "motor nebo 10 min po vypnuti; mezi MIN a MAX je asi 1 l.",
     poruchy="Olej kontrolovat při každém tankování: auto ho pálí (D4F normálně do 0,5 l / 10 000 km). Olej "
             "pod MIN: nestartovat, dolít. Prasklé O-kroužky trubky: falešný vzduch z klikové skříně.")
cyl("Merka_oleje_rukojet", S, (0.45, -0.19, 0.743), 0.014, 0.02, "Z", mat=M_YEL, level=1, source=RB_OIL,
    note="zluta rukojet merky (2) vpredu pred skrini filtru")

# --- oil sump, drain plug, flywheel cover --------------------------------------------------------
SUMP_PROFILE = [(0.135, 0.34), (0.31, 0.34), (0.305, 0.30), (0.29, 0.265), (0.17, 0.262), (0.14, 0.29)]
part("Olejova_vana", S, lambda bm: add_prism(bm, SUMP_PROFILE, BLOCK_Y[0] + 0.012, BLOCK_Y[1] - 0.016),
     mat=M_ALU, level=1,
     source=f"{RB_SUMP} (srouby 10 Nm v poradi, silikonovy tmel, odrezava se nozem Mot. 1716; pred sundanim kryt "
            "setrvacniku na 1 sroub); tvar odhad",
     note="olejova vana (hlinik) tmelena silikonem; pod ni ochranny kryt motoru (sundava se pro vymenu oleje i "
          "filtru). Montaz: plochy ocistit, tmel podle predpisu, srouby 10 Nm v poradi.",
     poruchy="Únik oleje u vany (starý tmel) nebo u výpustného šroubu: kapky pod autem, olej na krytu motoru. "
             "Promáčknutá vana (náraz): sání oleje může nasávat vzduch = kontrolka tlaku.")
part("Vypustny_sroub", S, lambda bm: (add_cyl(bm, (CX + 0.03, -0.06, 0.258), 0.009, 0.010, "Z", 20),
                                      add_box(bm, (CX + 0.026, -0.064, 0.248), (CX + 0.034, -0.056, 0.253)),
                                      add_cyl(bm, (CX + 0.03, -0.06, 0.2615), 0.011, 0.0015, "Z", 20)),
     mat=M_MET, level=1,
     source=f"{RB_OIL} (zvlastni klic, nove tesneni drazkou k zatce); {TN} (20 Nm)" + POLOHA,
     note="vypustny sroub oleje ve dne vany: Renault ctyrhran 8 mm (specialni klic), vzdy novy tesnici krouzek "
          "drazkou ke sroubu, utahnout 20 Nm",
     poruchy="Starý kroužek nebo přetažený závit v hliníkové vaně: kapající olej. Kontrola: suchý šroub po jízdě.")
box("Kryt_setrvacniku_spodni", S, (0.15, 0.09, 0.244), (0.29, 0.123, 0.249), mat=M_STEEL, level=1,
    source=f"{RB_SUMP} (ochranny kryt setrvacniku na 1 sroub se sundava pred vanou)" + POLOHA,
    note="spodni plechovy kryt setrvacniku (1 sroub) mezi vanou a zvonem spojky")

# --- oil filter (rear of the block, under the exhaust side) --------------------------------------
OF_Y, OF_Z = -0.155, 0.43
part("Drzak_olejoveho_filtru", S, lambda bm: (add_box(bm, (0.105, OF_Y - 0.035, OF_Z - 0.035), (0.118, OF_Y + 0.035, OF_Z + 0.035)),
                                               add_cyl(bm, (0.100, OF_Y, OF_Z), 0.012, 0.012, "X", 12)),
     mat=M_MET, level=1, source=f"{TN} (prechodka filtru 15 Nm); {CLIO_OILF}" + POLOHA,
     note="obrobena dosedaci plocha a zavitova prechodka filtru (15 Nm) na zadni strane bloku",
     poruchy="Starý těsnicí kroužek přilepený na bloku a nový přes něj: filtr pak vyteče (renaultbook varuje).")
cyl("Olejovy_filtr", S, (0.105 - 0.032, OF_Y, OF_Z), 0.0325, 0.064, "X", mat=M_FILTER, level=2,
    source=f"{OILF}; {RB_OIL} (klic Mot. 1330 O 66 mm); poloha: {CLIO_OILF}; renaultbook: tlak oleje se meri po "
           "sundani tepelneho stitu (strana vyfuku)",
    note="olejovy filtr (O 65 x 64 mm) vzadu na bloku pod vyfukovou stranou, nad pravou poloosou; pristup zespodu "
         "po sundani ochranneho krytu motoru (renaultbook: zvedak, klic O 66 mm Mot. 1330). Novy filtr: tesneni "
         "potrit olejem, rukou az dosedne, pak dotahnout (TN: 10 Nm, recyklovatelna vlozka 20 Nm). Menit pri "
         "kazde vymene oleje. STRANA (vzadu) odvozena z Clio II D4F a z tepelneho stitu - overit na aute.",
     poruchy="Ucpaný filtr (prodloužené výměny, olej s palivem z LPG/benzínu): obtokový ventil pustí nefiltrovaný "
             "olej, opotřebení. Netěsný po výměně (dvojité těsnění): rychlá ztráta oleje = kontrolka tlaku!")

# --- timing drive (right end, -Y): crank sprocket, cam pulley 2:1, water pump, tension roller ------
CRANK_R = 0.030
CAM_R = 2 * CRANK_R                     # GH: cam pulley has twice the teeth
WP_C, WP_R = (0.150, 0.505), 0.029
TR_C, TR_R = (0.111, 0.600), 0.019      # tension roller pressing on the belt back from outside


def belt_path(circles, steps=10):
    """Closed belt around circles [(u, v, signed r)], listed counter-clockwise; r<0: belt on the back side."""
    n = len(circles)
    tang = []
    for k in range(n):
        (ua, va, ra), (ub, vb, rb) = circles[k], circles[(k + 1) % n]
        d = Vector((ub - ua, vb - va))
        L = d.length
        dh = d / L
        right = Vector((dh.y, -dh.x))
        cs = (ra - rb) / L
        sn = math.sqrt(max(0.0, 1 - cs * cs))
        nrm = dh * cs + right * sn
        tang.append((Vector((ua, va)) + nrm * ra, Vector((ub, vb)) + nrm * rb))
    pts = []
    for k in range(n):
        u, v, r = circles[k]
        ctr = Vector((u, v))
        p_in, p_out = tang[k - 1][1], tang[k][0]
        a0 = math.atan2(*(reversed(list(p_in - ctr))))
        a1 = math.atan2(*(reversed(list(p_out - ctr))))
        if r > 0:                         # CCW around a pulley inside the loop
            while a1 < a0:
                a1 += 2 * math.pi
        else:
            while a1 > a0:
                a1 -= 2 * math.pi
        for s_ in range(steps + 1):
            a = a0 + (a1 - a0) * s_ / steps
            pts.append(ctr + Vector((math.cos(a), math.sin(a))) * abs(r))
    return pts


def build_belt(bm, circles, y, width, thick):
    pts = belt_path(circles, 14)
    n = len(pts)
    rows = []
    for k in range(n):
        p0, p1 = pts[k - 1], pts[(k + 1) % n]
        t = (p1 - p0)
        t = t.normalized() if t.length > 1e-9 else Vector((1, 0))
        out = Vector((t.y, -t.x))         # outward for a counter-clockwise loop
        p = pts[k]
        q = p + out * thick
        rows.append([bm.verts.new((a.x, yy, a.y)) for a, yy in ((p, y - width / 2), (p, y + width / 2),
                                                                (q, y + width / 2), (q, y - width / 2))])
    for k in range(n):
        r0, r1 = rows[k], rows[(k + 1) % n]
        for j in range(4):
            j2 = (j + 1) % 4
            try:
                bm.faces.new((r0[j], r1[j], r1[j2], r0[j2]))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


BELT_CIRCLES = [(CX, CZ, CRANK_R), (CAM_X, CAM_Z, CAM_R), (TR_C[0], TR_C[1], -TR_R), (WP_C[0], WP_C[1], WP_R)]
part("Remen_rozvodu", S, lambda bm: build_belt(bm, BELT_CIRCLES, BELT_Y, 0.018, 0.003), mat=M_BELT, level=1,
     source=f"{GH} (remen pohani kliku, vacku, vodni cerpadlo a napinak); {RB_TIMING} (postup); {TN}; sirka a "
            "delka odhad",
     note="ozubeny remen rozvodu: kolo kliky -> (vpredu) remenice vacky -> napinaci kladka (zvenku) -> vodni "
          "cerpadlo -> kolo kliky. Vymena (renaultbook): prave predni kolo, podbeh, kryt motoru, reakcni tahlo, "
          "podepreni motoru Mot. 1367-02, prave uloženi, remeny prislusenstvi, remenice kliky (drzet setrvacnik), "
          "kryty; kolik PMH Mot. 1054 do setrvacniku; znacky kolo kliky / teleso olejoveho cerpadla a remenice "
          "vacky / kryt vahadel; vzdy novy remen, kladka a sroub remenice. Vodni cerpadlo menit spolu s remenem.",
     poruchy="Přeskočený zub: motor nejde, nebo chcípá a nemá výkon, nezvyklý zvuk; prasklý: ohnuté ventily "
             "(kolizní motor) - auto se rázem zastaví. Olej nebo kapalina z čerpadla na řemenu zkracuje životnost. "
             "Kontrola: datum a km poslední výměny v servisní knížce (s LPG radši dřív); po sundání horního krytu "
             "hledat praskliny na zadní straně, roztřepené boky, vlhko z čerpadla.")
cyl("Rozvodove_kolo_kliky", S, (CX, BELT_Y, CZ), CRANK_R, 0.022, "Y", mat=M_STEEL, level=1,
    source=f"{RB_TIMING} (znacka (8) proti znacce (9) na telese olejoveho cerpadla); {GH}; prumer odhad",
    note="ozubene kolo klikoveho hridele; jeho znacka musi lezet proti znacce na telese olejoveho cerpadla")
cyl("Remenice_vacky", S, (CAM_X, BELT_Y, CAM_Z), CAM_R, 0.022, "Y", mat=M_STEEL, level=1,
    source=f"{GH} (2x vic zubu nez kolo kliky); {RB_TIMING} (znacka (10) proti (11) na krytu vahadel); {TN} "
           "(sroub remenice vacky 30 Nm + 45 st., vzdy novy)",
    note="ozubena remenice vacky (2x vetsi nez kolo kliky); znacka proti znacce na krytu vahadel; sroub 30 Nm + "
         "45 st. (novy)")


def build_tensioner(bm):
    add_cyl(bm, (TR_C[0], BELT_Y, TR_C[1]), TR_R, 0.020, "Y", 24)
    add_hex(bm, (TR_C[0] + 0.004, BELT_Y - 0.013, TR_C[1]), 0.013, 0.006, "Y")          # nut 24 Nm
    add_box(bm, (TR_C[0] - 0.003, BELT_Y - 0.012, TR_C[1] + 0.010), (TR_C[0] + 0.003, BELT_Y - 0.010, TR_C[1] + 0.022))


part("Napinaci_kladka_rozvodu", S, build_tensioner, mat=M_MET, level=2, smooth=True,
     source=f"{RB_TIMING} (excentricka napinaci kladka, imbus 6 mm, matice 24 Nm, ukazatel do okenka, nesmi se "
            f"dotknout hlavy v bode (15)); {TN} (mezera kladka - hrana hlavy asi 5 mm; matice 24 Nm, svornik 10 Nm); "
            "vodici kladku zdroje neuvadeji",
     note="excentricka napinaci kladka rozvodu (jedina kladka, vodici neni). Napnuti: imbusem 6 mm proti smeru "
          "hodin az ukazatel na znacku, matice 24 Nm, 6 otacek klikou po smeru, kolik PMH zpet, matici povolit "
          "max. o 1 otacku, ukazatel doprostred okenka, 24 Nm. Kladka nesmi sahat na hlavu (mezera asi 5 mm).",
     poruchy="Opotřebené ložisko kladky: hučení nebo pískání od rozvodů, které roste s otáčkami; zadřená kladka "
             "zničí řemen. Měnit vždy s řemenem.")
box("Teleso_olejoveho_cerpadla", S, (CX - 0.075, BLOCK_Y[0] - 0.008, 0.335), (CX + 0.075, BLOCK_Y[0], 0.462),
    mat=M_ALU, level=1,
    source=f"{TN} (cerpadlo nelze opravit, srouby 9 Nm; znacka pro kolo kliky); {RB_TIMING} (znacka (9))" + POLOHA,
    note="teleso olejoveho cerpadla na konci bloku u rozvodu, pohanene primo klikovym hridelem; nese pevnou znacku "
         "pro nastaveni rozvodu a tesneni kliky",
    poruchy="Netěsné těsnění kliky (gufero) u rozvodů: olej na řemenu = řemen se rozpadá. Kontrola: pod spodním "
            "krytem rozvodů olejová mlha.")


def build_timing_upper(bm):
    pts = rounded_rect(0.07, 0.262, 0.46, 0.758, 0.03)
    add_prism(bm, pts, BLOCK_Y[0] - 0.040, BLOCK_Y[0] - 0.001)


def build_timing_lower(bm):
    pts = rounded_rect(0.175, 0.268, 0.355, 0.46, 0.02)
    add_prism(bm, pts, BLOCK_Y[0] - 0.040, BLOCK_Y[0] - 0.001)


part("Kryt_rozvodu", S, build_timing_upper, mat=M_PLAST, level=2,
     source=f"{RB_TIMING} (kryty (1) a (2); horni srouby 33 Nm v poradi, mezikryt 10 Nm); {TN}; tvar odhad",
     note="horni kryt rozvodoveho remene (plast/plech) u prave podbehu; pod nim remenice vacky, napinaci kladka a "
          "vodni cerpadlo. Srouby 33 Nm v poradi.",
     poruchy="Prasklý nebo chybějící kryt: do řemenu se dostane sníh, voda, kamínky - řemen přeskočí nebo praskne.")
part("Kryt_rozvodu_dolni", S, build_timing_lower, mat=M_PLAST, level=1, source=f"{RB_TIMING}; {TN} (10 Nm); tvar odhad",
     note="spodni (mezi)kryt rozvodu kolem kola kliky; za remenici prislusenstvi")
cyl("Remenice_klikoveho_hridele", S, (CX, BLOCK_Y[0] - 0.05, CZ), 0.06, 0.02, "Y", mat=M_MET, level=2,
    source=f"{RB_TIMING} (sroub 40 Nm + 150 +- 6 st., vzdy novy; pri povolovani drzet setrvacnik); {TN} (40 Nm + 70 st. "
           "u starsi verze)",
    note="remenice klikoveho hridele pro remen prislusenstvi; sroub vzdy novy, 40 Nm + 150 st. (Logan 2)",
    poruchy="Rozvrstvená pryž tlumiče: hluk, vibrace, řemen příslušenství hází.")
cyl("Setrvacnik", S, (CX, 0.115, CZ), 0.14, 0.02, "Y", mat=M_MET, level=2,
    source=f"{TN} (srouby 18 Nm + 110 st.); {RB_VALVES} (otvor pro kolik PMH Mot. 1054 v setrvacniku)",
    note="setrvacnik ve zvonu spojky; jeho zuby cte snimac otacek (PMH); otvor pro kolik PMH Mot. 1054 pri "
         "serizovani ventilu a rozvodu",
    poruchy="Poškozené zuby nebo zmagnetované piliny u snímače: chybný signál otáček, chcípání.")
cyl("Zatka_otvoru_koliku_PMH", S, (0.115, 0.085, 0.32), 0.008, 0.012, "X", mat=M_STEEL, level=1,
    source=f"{RB_VALVES} (kolik PMH Mot. 1054 do otvoru v setrvacniku); {RB_TIMING}; poloha zatky odhad",
    note="zatka otvoru pro kolik PMH (Mot. 1054) na zadni strane bloku u setrvacniku; kolik zapadne do otvoru "
         "v setrvacniku = valec 1 v horni uvrati. Potrebne pro serizeni vule ventilu i rozvodu.")
# crank pulley, alternator pulley and PS pump pulley (centres from ZapalovaniElektrika_L3 / PredniNaprava_L3)
ACC_CIRCLES = [(CX, CZ, 0.0605), (0.395, 0.420, 0.0285), (0.390, 0.565, 0.0585)]
part("Remen_prislusenstvi", S, lambda bm: build_belt(bm, ACC_CIRCLES, -0.270, 0.018, 0.004), mat=M_BELT, level=1,
     source=f"{TN} (napnuti: alternator 260 +- 5 Hz, cerpadlo posilovace / klimatizace 210 +- 5 Hz); "
            "remenice podle ZapalovaniElektrika_L3 a PredniNaprava_L3; trasa odhad",
     note="poly-V remen kliky -> alternator a cerpadlo posilovace (cerpadlo = Podvozek); napnuti se meri "
          "frekvencnim pristrojem (TN)",
     poruchy="Pískání za mokra nebo v mrazu (prokluzuje), prasklý řemen = nedobíjí a těžké řízení.")
box("Stitek_motoru", S, (0.326, 0.0, 0.47), (0.329, 0.05, 0.49), mat=M_MET, level=2, source=RB_ENGINE,
    note="stitek motoru na bloku pod sacim potrubim: typ (D4F 732/734), pismeno B = LPG (renaultbook)" + POLOHA)

# --- mounts -------------------------------------------------------------------------------------
MNT_SRC = f"{RB_TIMING} (prave uloženi: srouby 62 Nm; reakcni tahlo 105 Nm, drzak tahla na ramu 62 Nm)"
part("Drzak_ulozeni_prave", S, lambda bm: (add_box(bm, (0.205, -0.330, 0.760), (0.285, -0.258, 0.784)),
                                            add_box(bm, (0.205, -0.268, 0.700), (0.285, -0.258, 0.784)),
                                            add_box(bm, (0.205, -0.258, 0.700), (0.285, -0.205, 0.712))),
     mat=M_ALU, level=1, source=f"{MNT_SRC}; tvar a poloha odhad",
     note="motorova konzola praveho uloženi prisroubovana k hlave nad rozvody (snima se pri vymene rozvodu)")
part("Ulozeni_motoru_prave", S, lambda bm: (add_box(bm, (0.200, -0.400, 0.735), (0.290, -0.330, 0.790)),
                                             add_box(bm, (0.190, -0.440, 0.725), (0.300, -0.400, 0.735))),
     mat=M_RUB, level=2, source=f"{MNT_SRC}; strana u rozvodu (motor se pri vymene remene podpira); poloha odhad",
     note="prave (horni) uloženi motoru u rozvodu: pryzovy blok v drzaku na pravem podelniku/blatniku, konzola na "
          "hlave; srouby 62 Nm. Pred demontazi podeprit motor (Mot. 1367-02) a oznacit polohu.",
     poruchy="Vytlučený silentblok: rány při rozjezdu a řazení, motor se víc kýve, namáhá výfuk, hadice a "
             "kabeláž (konektory snímačů!). Kontrola: při sešlápnuté brzdě přidat plyn na D a R (u manuálu "
             "s druhou osobou rozjezd s brzdou) - motor se nesmí zvedat víc než pár mm; trhliny v pryži.")
part("Srouby_ulozeni_prave", S, lambda bm: [add_hex(bm, (x, y, 0.792), 0.013, 0.008, "Z")
                                             for x in (0.215, 0.275) for y in (-0.300, -0.365)],
     mat=M_STEEL, level=2, source=MNT_SRC, note="srouby/matice praveho uloženi, 62 Nm")
box("Ulozeni_prevodovky_leve", S, (0.11, 0.42, 0.54), (0.19, 0.50, 0.60), mat=M_RUB, level=1, source=ODHAD,
    note="leve uloženi na prevodovce (silentblok v drzaku na levem podelniku pod baterii)" + POLOHA,
    poruchy="Vytlučený silentblok: rány při řazení, drnčení řadicí páky.")
part("Srouby_ulozeni_leve", S, lambda bm: [add_hex(bm, (x, y, 0.604), 0.013, 0.008, "Z")
                                            for x in (0.125, 0.175) for y in (0.435, 0.485)],
     mat=M_STEEL, level=1, source=ODHAD, note="srouby leveho uloženi (utahovaci moment nenalezen)")
part("Tahlo_motoru_zadni", S, lambda bm: (add_rod(bm, (0.115, 0.077, 0.232), (-0.165, 0.077, 0.232), 0.012),
                                           add_cyl(bm, (0.115, 0.077, 0.232), 0.022, 0.035, "Y", 20),
                                           add_cyl(bm, (-0.165, 0.077, 0.232), 0.020, 0.035, "Y", 20)),
     mat=M_RUB, level=2, source=f"{MNT_SRC}; {RB_SUMP} (spodni reakcni tahlo); poloha odhad",
     note="spodni reakcni tahlo motor/prevodovka -> pomocny ram (dve pryzova pouzdra). Sroub na motoru 105 Nm, "
          "drzak na ramu 62 Nm. Snima se pri vymene rozvodu i vany.",
     poruchy="Vytlučené pouzdro: ťukání při rozjezdu a přeřazení, motor se víc kýve (namáhá kabely, uzemnění, "
             "výfuk). Kontrola: páčidlem mezi táhlo a rám - pryž nesmí být roztržená.")
part("Srouby_tahla", S, lambda bm: (add_rod(bm, (0.115, 0.052, 0.232), (0.115, 0.102, 0.232), 0.006),
                                     add_hex(bm, (0.115, 0.105, 0.232), 0.016, 0.009, "Y"),
                                     add_rod(bm, (-0.165, 0.035, 0.232), (-0.165, 0.119, 0.232), 0.006),
                                     add_hex(bm, (-0.165, 0.122, 0.232), 0.016, 0.009, "Y")),
     mat=M_STEEL, level=2, source=MNT_SRC, note="sroub tahla na motoru 105 Nm, na drzaku ramu 62 Nm")
box("Multifunkcni_drzak", S, (0.3245, -0.205, 0.35), (0.3295, -0.12, 0.495), mat=M_ALU, level=1,
    source=f"{RB_MFMOUNT} (multifunkcni opera: srouby 50 Nm; pred ni alternator, kompresor klimatizace 25 Nm)" + POLOHA,
    note="multifunkcni drzak prislusenstvi na predni strane bloku u rozvodu: nese alternator (a kompresor "
         "klimatizace, cerpadlo posilovace); srouby 50 Nm. Pro demontaz nejdriv sundat alternator.")

# =============================================================================================
# CHLAZENI
# =============================================================================================
S = "Chlazeni"
COOL_NOTE = ("Okruh D4F (renaultbook): 1 chladic, 2 vystup chladice, 3 odvzdusneni do expanzni nadrzky, 4 expanzni "
             "nadrzka, 5 vstupni trubka cerpadla, 6 vstup chladice, 7-8 srouby vodni komory, 9 vodni komora, "
             "10 trubky topeni, 11 vodni cerpadlo.")
RX0, RX1 = 0.672, 0.688                  # radiator core (Nissens)
box("Chladic", S, (RX0, -0.255, 0.271), (RX1, 0.255, 0.669), mat=mats[S], level=3,
    source=f"jadro 510 x 398 x 16 mm, hrdla 35 mm: {NISSENS} (Logan II 1.2 od 10.2012); {RB_RAD} (demontaz dolu "
           "pod auto, hadice klestemi Mot. 1448, pred tim naraznik, ventilator, kondenzator klimatizace)",
    note="hlinikove jadro chladice. Demontaz (renaultbook): kryt motoru, predni naraznik, ventilator, (klimatizace: "
         "odsat a sundat kondenzator), vypustit kapalinu, odpojit hadice, chladic ven smerem dolu. " + COOL_NOTE,
    poruchy="Ucpané lamely (hmyz, sníh, bláto) nebo prasklá plastová komora: přehřívání v koloně a do kopce, "
            "pak hrozí propálené těsnění pod hlavou. Kontrola: lamely proti světlu, mokré stopy a bílé krusty u "
            "komor a hrdel.")
for side, s_ in (("leva", 1), ("prava", -1)):
    y0, y1 = (0.255, 0.29) if s_ > 0 else (-0.29, -0.255)
    part(f"Chladic_komora_{side}", S, lambda bm, y0=y0, y1=y1: add_prism(
        bm, rounded_rect(0.664, 0.694, 0.258, 0.682, 0.008), y0, y1), mat=M_PLAST, level=1, source=NISSENS,
        note=f"plastova komora chladice {side}; " + ("nahore hrdlo vstupu od vodni komory" if s_ > 0
                                                       else "dole hrdlo vystupu k cerpadlu, nahore odvzdusneni"),
        poruchy="Prasklá plastová komora nebo netěsné zalisování: únik kapaliny, sladký pach.")
cyl("Chladic_hrdlo_vstup", S, (0.652, 0.272, 0.635), 0.0175, 0.026, "X", mat=M_PLAST, level=2, source=NISSENS,
    note="hrdlo vstupu chladice O 35 mm (polozka 6) na leve komore nahore")
cyl("Chladic_hrdlo_vystup", S, (0.652, -0.272, 0.300), 0.0175, 0.026, "X", mat=M_PLAST, level=2, source=NISSENS,
    note="hrdlo vystupu chladice O 35 mm (polozka 2) na prave komore dole; pres dolni hadici se vypousti kapalina "
         "(renaultbook)")
cyl("Chladic_hrdlo_odvzdusneni", S, (0.679, -0.272, 0.688), 0.004, 0.014, "Z", mat=M_PLAST, level=1, source=ODHAD,
    note="tenke hrdlo odvzdusneni chladice do expanzni nadrzky (polozka 3)")
for side, y in (("leve", 0.272), ("prave", -0.272)):
    cyl(f"Chladic_silentblok_horni_{side}", S, (0.679, y, 0.690), 0.009, 0.014, "Z", mat=M_RUB, level=1,
        source=f"{RB_RAD} (chladic se vyjima dolu)" + POLOHA, note="horni pryzove uloženi chladice (drzak = Karoserie)")
    cyl(f"Chladic_silentblok_dolni_{side}", S, (0.679, y, 0.250), 0.009, 0.016, "Z", mat=M_RUB, level=1,
        source=f"{RB_RAD}" + POLOHA, note="dolni cep chladice v pryzovem pouzdru na spodni pricce")
cyl("Ventilator", S, (0.63, 0.0, 0.47), 0.16, 0.04, "X", mat=M_PLAST, level=1, source=ODHAD,
    note="elektricky ventilator za chladicem (pojistka Ef12 40 A); muze se kdykoli roztocit i pri vypnutem motoru",
    poruchy="Nespíná (relé, pojistka, snímač teploty): přehřívání v koloně - hlídat ručičku teploty.")
cyl("Ventilator_motor", S, (0.595, 0.0, 0.47), 0.042, 0.035, "X", mat=M_STEEL, level=1, source=ODHAD,
    note="elektromotor ventilatoru na difuzoru",
    poruchy="Zadřený motor: ventilátor se netočí, spálí pojistku. Kontrola: při zapnuté klimatizaci nebo přes "
            "diagnostiku musí naskočit.")
box("Ventilator_kryt", S, (0.645, -0.25, 0.28), (0.665, 0.25, 0.66), mat=M_PLAST, level=1, source=ODHAD,
    note="difuzor ventilatoru na zadni strane chladice")

# --- water chamber (thermostat housing) at the gearbox end of the head ---------------------------
WC_Y = (0.100, 0.124)                    # in front of the clutch bell face (PrevodovkaVyfuk_L3: bell from Y 0.125)
WC_PROFILE = rounded_rect(0.192, 0.288, 0.555, 0.618, 0.012)
WCH_SRC = (f"{RB_WCH} (3 srouby (3) 10 Nm, nove tesneni, pri demontazi zakryt hadrem snimac PMH, aby kapalina "
           f"nestekla na prevodovku -> komora je u prevodovky); {RB_THERMO} (termostat ve vodni komore); {RB_COOL}")
part("Vodni_komora_termostat", S, lambda bm: (add_prism(bm, WC_PROFILE, WC_Y[0], WC_Y[1]),
                                               add_cyl(bm, (0.215, 0.126, 0.610), 0.011, 0.012, "Z", 16)),   # boss for the coolant temperature sensor (RizeniMotoru_L3)
     mat=M_PLAST, level=3, source=WCH_SRC,
     note="vodni komora (polozka 9) na konci hlavy u prevodovky; v ni termostat. Hrdla: vpredu horni hadice k "
          "chladici, vzadu privod a zpatecka topeni, vpredu nahore odvzdusnovaci sroub, nahore u bloku vyvod pro "
          "snimac teploty kapaliny (Rizeni_motoru). Lezi tesne pred celem zvonu spojky, pod blokem civky. Demontaz: kryt motoru, (pro termostat i skrin filtru), vypustit kapalinu, spony klestemi "
          "Mot. 1448, zakryt snimac PMH hadrem, 3 srouby. Montaz: nove tesneni, 10 Nm, naplnit a odvzdusnit.",
     poruchy="Prasklá plastová komora nebo netěsné těsnění: kapka kapaliny dole na převodovce a u snímače PMH, "
             "sladký pach, úbytek kapaliny - a kapalina na konektoru PMH umí dělat výpadky. Kontrola: za tepla "
             "obejít komoru baterkou, hledat bílé/růžové krusty.")
part("Termostat", S, lambda bm: (add_cyl(bm, (0.240, 0.103, 0.588), 0.026, 0.004, "Y", 24),
                                  add_cyl(bm, (0.240, 0.113, 0.588), 0.012, 0.016, "Y", 16)),
     mat=M_MET, level=2, source=f"{RB_THERMO} (pruzinova zapadka (1), spona (2), termostat (3), vzdy nove tesneni)",
     note="termostat ve vodni komore: zatlacit zapadku (1), pootocit sponu (2), vyndat (3). Teplota otevirani "
          "pro D4F nenalezena (katalogy uvadi 83 nebo 89 st. C bez vazby na motor) - overit podle dilu.",
     poruchy="Zaseknutý otevřený: motor se v zimě nezahřeje (ručička pod středem), ECU drží bohatou směs, topení "
             "slabé, LPG reduktor dostává studenou vodu = zamrzá, auto na LPG škube. Zaseknutý zavřený: rychlé "
             "přehřátí. Kontrola: horní hadice chladiče má zůstat studená, dokud motor nedosáhne teploty; "
             "diagnostikou teplota kapaliny po 10 min jízdy ~85-100 st. C.")
part("Tesneni_vodni_komory", S, lambda bm: add_prism(bm, rounded_rect(0.194, 0.286, 0.567, 0.614, 0.010),
                                                       WC_Y[0] - 0.001, WC_Y[0]),
     mat=M_RUB, level=2, source=RB_WCH, note="tesneni vodni komory (vzdy nove)")
for n, (x, z) in enumerate(((0.202, 0.610), (0.278, 0.610), (0.240, 0.612)), 1):
    part(f"Sroub_vodni_komory_{n}", S, lambda bm, x=x, z=z: add_hex(bm, (x, WC_Y[1] + 0.004, z), 0.010, 0.007, "Y"),
         mat=M_STEEL, level=2, source=RB_WCH, note="sroub vodni komory (3 ks), 10 Nm")
cyl("Odvzdusnovaci_sroub_1", S, (0.293, 0.106, 0.607), 0.0055, 0.010, "X", mat=M_YEL, level=1,
    source=f"{RB_FILL} (odvzdusnovaci sroub, verze D4F - 2 kusy)" + POLOHA,
    note="odvzdusnovaci sroub na vodni komore: pri plneni otevrit, plnit expanzni nadrzku az po hrdlo, zavrit "
         "kdyz tece kapalina bez bublin; pak zahrat a doplnit na MAX")

# --- water pump behind the timing belt, inlet pipe at the rear ------------------------------------
part("Vodni_cerpadlo", S, lambda bm: (add_cyl(bm, (WP_C[0], BLOCK_Y[0] - 0.004, WP_C[1]), 0.042, 0.008, "Y", 24),
                                       add_cyl(bm, (WP_C[0], BLOCK_Y[0] - 0.010, WP_C[1]), 0.012, 0.010, "Y", 16)),
     mat=M_ALU, level=2, smooth=True,
     source=f"{GH} (pohon remenem rozvodu); {RB_PUMP} (D4F: samorezne srouby 12 Nm, nove dodane s cerpadlem); "
            f"{TN} (9 Nm); {RB_COOL} (polozka 11)" + POLOHA,
     note="vodni cerpadlo na konci bloku za remenem rozvodu, pohanene zubovou stranou remene. Vymena = demontaz "
          "rozvodu (kolik PMH, nova kladka a remen); otvory se rezou novymi samoreznymi srouby (12 Nm).",
     poruchy="Netěsné ucpávky: kapky z odlehčovacího otvoru, kapalina na řemenu rozvodů (řemen se rozpadá); vůle "
             "ložiska: hučení; zadřené čerpadlo strhne řemen rozvodů = ohnuté ventily. Měnit s každým řemenem.")
cyl("Remenice_vodniho_cerpadla", S, (WP_C[0], BELT_Y, WP_C[1]), WP_R, 0.020, "Y", mat=M_STEEL, level=1,
    source=GH, note="ozubene kolo vodniho cerpadla v rovine remene rozvodu")
INLET = [(0.125, -0.198, 0.505), (0.095, -0.200, 0.48), (0.080, -0.225, 0.445), (0.072, -0.250, 0.425)]
hose("Vstupni_trubka_cerpadla", S, INLET, 0.016, mat=M_MET, level=2,
     source=f"{RB_INLET} (1 sroub (2) 12 Nm, novy tesnici krouzek; pristup zespodu po sundani krytu motoru); "
            f"{RB_COOL} (polozka 5); trasa odhad",
     note="kovova vstupni trubka vodniho cerpadla zezadu (pristup zespodu): na ni dolni hadice od chladice a hadice "
          "z expanzni nadrzky; 1 sroub 12 Nm, vzdy novy O-krouzek",
     poruchy="Prosakující O-kroužek: kapky kapaliny vzadu pod motorem u rozvodů, úbytek kapaliny.")
cyl("Vstupni_trubka_hrdlo_expanzni", S, (0.085, -0.222, 0.465), 0.006, 0.02, (0, -1, 0.3), mat=M_MET, level=1,
    source=ODHAD, note="tenke hrdlo na vstupni trubce pro hadici z expanzni nadrzky")

# --- hoses --------------------------------------------------------------------------------------
HOSE_SRC = f"O 35 mm podle hrdel chladice ({NISSENS}); {RB_WCH} (spony klestemi Mot. 1448); trasa odhad"
hose_with_clamps("Hadice_horni", S, [(0.288, 0.112, 0.600), (0.33, 0.13, 0.615), (0.38, 0.205, 0.60), (0.50, 0.235, 0.600),
                                    (0.590, 0.270, 0.630), (0.639, 0.272, 0.635)], 0.0175, level=3, source=HOSE_SRC,
                 clamp_names=("Spona_hadice_horni_komora", "Spona_hadice_horni_chladic"),
                 note="horni hadice: vodni komora (termostat) -> vstup chladice (polozka 6); za tepla horka",
                 poruchy="Prasklá hadice nebo povolená spona: únik kapaliny, pára zpod kapoty. Zkouška termostatu: "
                         "studená do zahřátí, pak náhle teplá.")
hose_with_clamps("Hadice_dolni", S, [(0.639, -0.272, 0.300), (0.55, -0.285, 0.300), (0.40, -0.300, 0.305),
                                    (0.25, -0.300, 0.330), (0.13, -0.280, 0.380), (0.072, -0.250, 0.425)], 0.0175,
                 level=3, source=HOSE_SRC, clamp_names=("Spona_hadice_dolni_chladic", "Spona_hadice_dolni_cerpadlo"),
                 note="dolni hadice: vystup chladice (polozka 2) -> pod alternatorem -> vstupni trubka cerpadla vzadu. "
                      "Vypousteni kapaliny = stahnout ji z chladice (renaultbook)",
                 poruchy="Prasklá hadice: únik kapaliny; měkká, při volnoběhu se smršťuje: ucpaný chladič.")
TANK = (0.225, 0.330, -0.545, -0.445, 0.645, 0.745)  # above the PS suction hose, inboard of the wing and purge hose
part("Expanzni_nadrzka", S, lambda bm: (add_prism(bm, rounded_rect(TANK[0], TANK[1], TANK[4], TANK[5], 0.025),
                                                  TANK[2], TANK[3]),
                                        add_cyl(bm, (0.275, -0.495, TANK[5] + 0.008), 0.020, 0.016, "Z", 24),
                                        add_cyl(bm, (0.240, TANK[3] + 0.008, TANK[4] + 0.012), 0.006, 0.016, "Y", 12),
                                        add_cyl(bm, (TANK[1] + 0.005, -0.495, TANK[5] - 0.02), 0.004, 0.02, (1, 0, 0), 12)),
     mat=M_TANK, level=1, source=f"{RB_COOL} (polozka 4); {RB_FILL} (plnit po horni okraj hrdla, po zahrati na MAX)"
                                  "; strana a tvar odhad",
     note="pruhledna expanzni nadrzka se znackami MIN/MAX; dole na strane k motoru hadice k cerpadlu, nahore odvzdusneni od chladice. "
          "Hladinu kontrolovat na studenem motoru.",
     poruchy="Prasklá nádržka nebo vadné víčko (pojistný ventil): úbytek kapaliny, vzduch v systému = studené "
             "topení a studený LPG reduktor (škubání na LPG). Bublinky za běhu nebo kapalina vytlačovaná ven = "
             "podezření na těsnění pod hlavou. Kontrola: hladina na studeném motoru mezi MIN a MAX, olej na hladině?")
cyl("Vicko_expanzni_nadrzky", S, (0.275, -0.495, TANK[5] + 0.025), 0.026, 0.02, "Z", mat=M_PLAST, level=1,
    source=RB_FILL, note="vicko s pretlakovym ventilem - NEotvirat na teplem motoru",
    poruchy="Netěsný přetlakový ventil: kapalina se vaří dřív, úbytek, vzduch v okruhu.")
hose_with_clamps("Hadice_expanzni", S, [(0.240, TANK[3] + 0.016, TANK[4] + 0.012), (0.22, -0.40, 0.65), (0.17, -0.32, 0.56),
                                       (0.12, -0.265, 0.50), (0.090, -0.240, 0.470)], 0.006, level=1,
                 source=f"{RB_COOL} (expanzni nadrzka -> vstup cerpadla); trasa odhad",
                 clamp_names=("Spona_hadice_expanzni_nadrzka", "Spona_hadice_expanzni_cerpadlo"),
                 note="hadice ze dna expanzni nadrzky ke vstupni trubce vodniho cerpadla (doplnovani okruhu)",
                 poruchy="Ucpaná nebo zalomená: okruh se neplní, vzduch v hlavě, přehřívání.")
hose_with_clamps("Hadice_odvzdusneni", S, [(0.679, -0.272, 0.695), (0.645, -0.285, 0.700), (0.56, -0.36, 0.745), (0.45, -0.45, 0.755), (0.36, -0.495, 0.745),
                                          (TANK[1] + 0.015, -0.495, TANK[5] - 0.02)], 0.004, level=1,
                 source=f"{RB_COOL} (polozka 3 'odvzdusneni do expanzni nadrzky'); vychozi bod a trasa odhad",
                 clamp_names=(None, None),
                 note="tenka hadicka odvzdusneni z horni komory chladice do expanzni nadrzky",
                 poruchy="Ucpaná: vzduch zůstává v chladiči a hlavě, přehřívání, bublání v topení.")

# heater hoses split at the LPG reducer T-pieces (points fixed by Pohon_L2 / PalivoLPG)
T_IN, T_OUT = (-0.30, 0.0, 0.62), (-0.30, -0.06, 0.60)
HEATER_SRC = f"{RB_COOL} (polozka 10 'trubky topeni'); trasa odhad; T-kusy LPG v bodech z Pohon_L2 (rozhrani PalivoLPG)"
hose_with_clamps("Hadice_topeni_privod", S, [(0.192, 0.112, 0.600), (0.150, 0.135, 0.600), (0.10, 0.140, 0.645), (-0.05, 0.12, 0.670),
                                            (-0.20, 0.03, 0.640), (T_IN[0] + 0.012, T_IN[1], T_IN[2])], 0.009,
                 level=1, source=HEATER_SRC, clamp_names=("Spona_topeni_privod_motor", "Spona_topeni_privod_T"),
                 note="hadice topeni: vodni komora -> T-kus odbocky k LPG reduktoru (horka voda)",
                 poruchy="Netěsnost: úbytek kapaliny, sladký pach v kabině, zamlžená okna.")
hose_with_clamps("Hadice_topeni_privod_vymenik", S, [(T_IN[0] - 0.012, T_IN[1], T_IN[2]), (-0.45, -0.03, 0.615),
                                                    (-0.58, -0.05, 0.600)], 0.009, level=1, source=HEATER_SRC,
                 clamp_names=("Spona_topeni_privod_T2", "Spona_topeni_privod_prepazka"),
                 note="hadice topeni: T-kus -> trubka vymeniku topeni v prepazce")
hose_with_clamps("Hadice_topeni_odvod_vymenik", S, [(-0.58, -0.10, 0.580), (-0.45, -0.085, 0.590),
                                                   (T_OUT[0] - 0.012, T_OUT[1], T_OUT[2])], 0.009, level=1,
                 source=HEATER_SRC, clamp_names=("Spona_topeni_odvod_prepazka", "Spona_topeni_odvod_T2"),
                 note="vratna hadice z vymeniku topeni k T-kusu vratky z LPG reduktoru")
hose_with_clamps("Hadice_topeni_odvod", S, [(T_OUT[0] + 0.012, T_OUT[1], T_OUT[2]), (-0.20, 0.00, 0.620),
                                           (0.03, 0.098, 0.640), (0.10, 0.112, 0.610), (0.192, 0.112, 0.572)], 0.009,
                 level=1, source=HEATER_SRC + "; misto napojeni zpet do motoru odhad (muze byt na vstupu cerpadla)",
                 clamp_names=("Spona_topeni_odvod_T", "Spona_topeni_odvod_motor"),
                 note="vratna hadice topeni (+ vratka z reduktoru) zpet do motoru",
                 poruchy="Netěsnost: úbytek kapaliny; vzduch v okruhu = studený reduktor LPG.")
for name, p, txt in (("T_kus_LPG_privod", T_IN, "privod horke vody do LPG reduktoru"),
                     ("T_kus_LPG_odvod", T_OUT, "vratka vody z LPG reduktoru")):
    part(name, S, lambda bm, p=p: (add_cyl(bm, p, 0.012, 0.03, "X", 16),
                                   add_cyl(bm, (p[0], p[1] - 0.012, p[2]), 0.0085, 0.024, "Y", 16)),
         mat=M_PLAST, level=1, source=f"{HEATER_SRC}; Landi Renzo: reduktor ohrivany kapalinou motoru",
         note=f"plastovy T-kus v hadici topeni: {txt}; hrdlo k reduktoru miri k -Y, hadice LPG (PalivoLPG) zacina "
              f"v bode {p}",
         poruchy="Prasklý T-kus (zkřehlý plast): únik kapaliny pod kapotou; ucpaný: studený reduktor = škubání na LPG.")
cyl("Odvzdusnovaci_sroub_2", S, (-0.45, -0.03, 0.627), 0.005, 0.012, "Z", mat=M_YEL, level=1,
    source=f"{RB_FILL} (druhy odvzdusnovaci sroub, verze D4F)" + "; poloha na hadici topeni odhad",
    note="odvzdusnovaci sroub na hadici topeni u prepazky (nejvyssi misto okruhu topeni)")

# =============================================================================================
# checks, save, renders
# =============================================================================================
for o in bpy.data.objects:
    assert o.get("system") in SYSTEMS, o.name
dg = bpy.context.evaluated_depsgraph_get()


def ev_box(o):
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    pts = [ev.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])


for nm in ("Hlava_valcu", "Tesneni_pod_hlavou", "Olejovy_filtr", "Chladic"):
    lo, hi = ev_box(bpy.data.objects[nm])
    print("ROZMER", nm, [round((hi[i] - lo[i]) * 1000, 2) for i in range(3)])

os.makedirs(os.path.join(ROOT, "parts"), exist_ok=True)
c.save(os.path.join(ROOT, "parts", f"{PACKAGE}_L3.blend"))

R = os.path.join(ROOT, "renders")


def render_view(path, centre, dist, view, lens=35, size=1100, hide=(), only=None):
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_WORKBENCH"
    except TypeError:
        pass
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    hidden = []
    for ob in scene.objects:
        if ob.type in {"MESH", "CURVE"} and (ob.name in hide or (only is not None and ob.name not in only)):
            if not ob.hide_render:
                ob.hide_render = True
                hidden.append(ob)
    cam = bpy.data.objects.new("ViewCam", bpy.data.cameras.new("ViewCam"))
    scene.collection.objects.link(cam)
    d = Vector(view).normalized()
    cam.location = Vector(centre) + d * dist
    cam.rotation_euler = (Vector(centre) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.01
    scene.camera = cam
    scene.render.resolution_x = size
    scene.render.resolution_y = int(size * 0.7)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for ob in hidden:
        ob.hide_render = False


c.preview(os.path.join(R, f"{PACKAGE}_L3.png"), view=(1.0, -1.1, 0.8))
covers = {"Kryt_vahadel", "Srouby_krytu_vahadel", "Tesneni_krytu_vahadel", "Odlucovac_oleje",
          "Odvetrani_klikove_skrine", "Spona_odvetrani_odlucovac", "Plnici_hrdlo_oleje", "Vicko_plniciho_hrdla_oleje",
          "Drzak_ulozeni_prave", "Ulozeni_motoru_prave", "Srouby_ulozeni_prave", "Studna_svicky_1", "Studna_svicky_2",
          "Studna_svicky_3", "Studna_svicky_4"}
render_view(os.path.join(R, f"{PACKAGE}_L3_vule_ventilu.png"), (0.22, -0.06, 0.70), 0.55, (0.55, -0.45, 1.0),
            hide=covers)
render_view(os.path.join(R, f"{PACKAGE}_L3_rozvody.png"), (0.17, -0.23, 0.55), 0.75, (0.15, -1.0, 0.15),
            hide={"Kryt_rozvodu", "Kryt_rozvodu_dolni", "Remenice_klikoveho_hridele", "Remen_prislusenstvi",
                  "Expanzni_nadrzka", "Vicko_expanzni_nadrzky", "Hadice_expanzni", "Hadice_odvzdusneni",
                  "Spona_hadice_expanzni_nadrzka", "Spona_hadice_expanzni_cerpadlo",
                  "Drzak_ulozeni_prave", "Ulozeni_motoru_prave", "Srouby_ulozeni_prave"})
render_view(os.path.join(R, f"{PACKAGE}_L3_chlazeni.png"), (0.20, -0.05, 0.55), 1.7, (0.8, -0.7, 0.9))
render_view(os.path.join(R, f"{PACKAGE}_L3_olej_zezadu.png"), (0.15, -0.05, 0.45), 0.9, (-1.0, -0.55, -0.25))
render_view(os.path.join(R, f"{PACKAGE}_L3_vodni_komora.png"), (0.24, 0.13, 0.59), 0.45, (0.6, 1.0, 0.5),
            hide={"Hadice_horni", "Hadice_topeni_privod", "Hadice_topeni_odvod"})

counts = {}
for s_ in SYSTEMS:
    lv = {}
    for o in cols[s_].objects:
        lv[o["level"]] = lv.get(o["level"], 0) + 1
    counts[s_] = (len(cols[s_].objects), dict(sorted(lv.items())))
print(f"{PACKAGE} L3 OK", counts)
