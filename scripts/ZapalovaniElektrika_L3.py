"""Level 3, work package ZapalovaniElektrika: systems Zapalovani (ignition) and Elektrika
(battery, fuse/relay box, earths, alternator, starter) of the Dacia Logan MCV II 1.2 16V
(D4F 732/734, factory LPG). Self-contained: builds only these two
systems (copied from Pohon_L2.py and refined) and writes parts/ZapalovaniElektrika_L3.blend.

Run:  blender -b --factory-startup --python scripts/ZapalovaniElektrika_L3.py
Out:  parts/ZapalovaniElektrika_L3.blend, renders/ZapalovaniElektrika_L3*.png

Sources per part are in `source`; summary in stav/L3_ZapalovaniElektrika.md, dimensions in
reference/L3_ZapalovaniElektrika.csv. Layout constants (crankshaft axis, cylinder positions,
head and cover heights) are the ones Pohon_L2.py uses, so the parts still fit the L2 engine.
Cylinder 1 is at the flywheel end (+Y).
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
PKG = "ZapalovaniElektrika"
ODHAD = "odhad"

# --- sources --------------------------------------------------------------------------------
RB = "https://www.renaultbook.ru/en/Logan/2/"
RB_COIL = RB + "power/electrics/snyatie-i-ustanovka-katushki-zazhiganiya-dvigatelya-d4f-1-2-l"
RB_PLUGS = RB + "power/electrics/snyatie-i-ustanovka-svechey-zazhiganiya-dvigatel-d4f-1-2-l"
RB_STARTER = RB + "power/electrics/snyatie-i-ustanovka-startera-dvigatel-d4f-1-2-l"
RB_ALT = RB + "power/electrics/snyatie-i-ustanovka-generatora-dvigatel-d4f-1-2-l"
RB_BATT = RB + "power/electrics/akkumulyatornaya-batareya-sistema-zaryadki"
RB_INTAKE = RB + "power/exhaust/vpusknoy-kollektor"
RB_GND = RB + "electrics/device/perechen-soedineniy-s-massoy"
RB_BODYGND = RB + "electrics/device/kuzovnye-tochki-massy"
FUSE = "https://fuseandrelay.com/?p=2606"
BATT = "https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf"
OSCARO = ("https://tutoriels.oscaro.com/Guide/Changing+the+ignition+coil+and+harness+on+Renault+Twingo+1/"
          "4425?lang=fr")
COIL_OE = ("https://www.winparts.co.uk/engine-parts-accessories/ignition/ignition-coil/c612/"
           "ignition-coil-245195-valeo/p921166.html")
LEADS = ("https://www.winparts.co.uk/engine-parts-accessories/ignition/ignition-leads/c1180/"
         "ignition-cable-kit-zef1604-beru/p269769.html")
PLUG = ("https://www.winparts.co.uk/engine-parts-accessories/ignition/spark-plugs/c53/"
        "spark-plug-lzkar7b-ngk/p157054.html")
POLOHA = "; presna poloha odhad"

c.reset_scene()
SYSTEMS = c.PACKAGES[PKG]
cols = {n: c.collection(n) for n in SYSTEMS}
mats = {n: c.material(n) for n in SYSTEMS}
mat_rubber = c.material("Pryz", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mat_wire = c.material("Kabel_VN", (0.15, 0.15, 0.15, 1.0))
mat_metal = c.material("Kov", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
mat_conn = c.material("Konektor", (0.90, 0.20, 0.60, 1.0))      # magenta: every connector stands out
mat_harness = c.material("Svazek", (0.02, 0.02, 0.02, 1.0), roughness=0.7)
mat_ground = c.material("Kostra", (0.20, 0.75, 0.20, 1.0))       # green: earth straps and earth points
mat_ceramic = c.material("Keramika", (0.92, 0.92, 0.88, 1.0), roughness=0.3)
mat_plus = c.material("Plus_cerveny", (0.80, 0.08, 0.06, 1.0))
mat_plastic = c.material("Plast_cerny", (0.06, 0.06, 0.07, 1.0), roughness=0.6)
mat_coil = c.material("Civka_teleso", (0.12, 0.12, 0.13, 1.0), roughness=0.5)

# --- engine layout shared with Pohon_L2.py (interface: crank axis X 0.22, Z 0.40) ---------------
CX, CZ = 0.22, 0.40
BLOCK_Y = (-0.215, 0.10)
PITCH = 0.0755
YC = sum(BLOCK_Y) / 2
CYL_Y = [YC + PITCH * k for k in (1.5, 0.5, -0.5, -1.5)]   # cylinder 1 at the flywheel end (+Y)
HEAD_END_Y = 0.095          # gearbox-end face of Hlava_valcu
COVER_TOP = 0.74            # top of Kryt_vahadel
AIRBOX_BOTTOM = 0.76        # underside of Vzduchovy_filtr_skrin

# Spark plug (NGK LZKAR7B, OE 8200662185 / 224019202R, listed for D4F 732/734): M12x1.25, reach
# 26.5 mm, 14 mm hex, flat seat with gasket.
PLUG_THREAD_R = 0.006
PLUG_REACH = 0.0265
PLUG_SEAT_Z = 0.625         # gasket seat in the head (estimate: tip just above the chamber roof)
WELL_DEPTH = COVER_TOP - PLUG_SEAT_Z     # 115 mm from the cover top to the seat (estimate)

CONN_PORUCHY = ("Zkorodované nebo uvolněné kontakty, vlhkost: přerušovaný signál, motor škube nebo zhasne, "
                "kontrolka. Zkontrolovat: rozpojit, prohlédnout piny (zelený povlak, ohnutý pin, voda), "
                "zda drží západka; vyčistit sprejem na kontakty, zacvaknout až slyšitelně.")


# --- builders -------------------------------------------------------------------------------
def put(obj, system, source, note, poruchy, mat, level):
    c.tag(obj, system, level, source, note, poruchy)
    if mat is not None:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    return obj


def box(name, system, lo, hi, source=ODHAD, note="", poruchy="", mat=None, bevel=0.0, level=1):
    centre = [(a + b) / 2 for a, b in zip(lo, hi)]
    size = [b - a for a, b in zip(lo, hi)]
    o = c.box(name, centre, size, cols[system], mats[system], bevel=bevel)
    return put(o, system, source, note, poruchy, mat, level)


def cyl(name, system, centre, r, depth, axis, source=ODHAD, note="", poruchy="", mat=None, seg=24, level=1):
    o = c.cylinder(name, centre, r, depth, cols[system], mats[system], axis=axis, segments=seg)
    return put(o, system, source, note, poruchy, mat, level)


def tube(name, system, pts, r, source=ODHAD, note="", poruchy="", mat=None, smooth=True, level=1):
    o = c.tube(name, pts, r, cols[system], mat or mats[system], smooth=smooth)
    return put(o, system, source, note, poruchy, None, level)


def conn(name, system, centre, size, source=ODHAD, note="", poruchy=CONN_PORUCHY, level=1):
    return box(name, system, [p - s / 2 for p, s in zip(centre, size)], [p + s / 2 for p, s in zip(centre, size)],
               source=source, note=note, poruchy=poruchy, mat=mat_conn, level=level)


def lathe(name, system, x, y, rings, source=ODHAD, note="", poruchy="", mat=None, level=1):
    """Turned part along +Z from stacked rings (radius, z0, z1, segments); segments=6 is a hex
    whose radius is the across-corners radius."""
    bm = bmesh.new()
    for r, z0, z1, seg in rings:
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=z1 - z0)
        for v in res["verts"]:
            v.co += Vector((x, y, (z0 + z1) / 2))
    o = c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])
    for p in o.data.polygons:
        p.use_smooth = False
    return put(o, system, source, note, poruchy, None, level)


def blocks(name, system, parts, source=ODHAD, note="", poruchy="", mat=None, level=1, bevel=0.0):
    """One object from several axis-aligned boxes (lo, hi) - for bodies with ears and ribs."""
    bm = bmesh.new()
    for lo, hi in parts:
        res = bmesh.ops.create_cube(bm, size=1.0)
        for v in res["verts"]:
            v.co = Vector([(a + b) / 2 + v.co[i] * (b - a) for i, (a, b) in enumerate(zip(lo, hi))])
    o = c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])
    if bevel:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 2
    return put(o, system, source, note, poruchy, None, level)


def shell(name, system, lo, hi, wall, source=ODHAD, note="", poruchy="", mat=None, level=1):
    """Open-bottom lid (five faces, solidified inward): covers parts that sit inside it."""
    bm = bmesh.new()
    res = bmesh.ops.create_cube(bm, size=1.0)
    for v in res["verts"]:
        v.co = Vector([(a + b) / 2 + v.co[i] * (b - a) for i, (a, b) in enumerate(zip(lo, hi))])
    bottom = [f for f in bm.faces if f.normal.z < -0.5]
    bmesh.ops.delete(bm, geom=bottom, context="FACES_ONLY")
    o = c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])
    m = o.modifiers.new("Solidify", "SOLIDIFY")
    m.thickness = wall
    m.offset = -1.0
    return put(o, system, source, note, poruchy, None, level)


def curve_length(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    sp = obj.data.splines[0]
    # length of the evaluated centre line: sample the NURBS through a temporary zero-bevel copy
    cu = obj.data.copy()
    cu.bevel_depth = 0.0
    tmp = bpy.data.objects.new("tmp_len", cu)
    bpy.context.scene.collection.objects.link(tmp)
    dg.update()
    me = tmp.evaluated_get(dg).to_mesh()
    vs = [v.co.copy() for v in me.vertices]
    tmp.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    del sp
    return sum((vs[i + 1] - vs[i]).length for i in range(len(vs) - 1))


# =============================================================================================
# ZAPALOVANI: one coil block (4 HT towers), 4 HT leads with boots, 4 plugs
# =============================================================================================
S = "Zapalovani"
# Coil block bolted to the gearbox-end face of the head (Y 0.095), under the air box, next to the
# crankcase breather hose (renaultbook: unplug connector (1), move breather (2), bolts (3)).
# Which end of the head is NOT verified: kept at the flywheel end as in L2 (lead 1 -> cylinder 1,
# the cylinder next to the flywheel, oscaro). Body size estimate from the 0.69 kg weight (Valeo
# 245195 = OE 8200702693) and photos of the sister D4F coil.
CO_X = (0.175, 0.265)
CO_Y = (0.102, 0.145)
CO_Z = (0.620, 0.703)
ribs = [((CO_X[0] + 0.012 + 0.016 * k, CO_Y[1], CO_Z[0] + 0.008), (CO_X[0] + 0.016 + 0.016 * k, CO_Y[1] + 0.004,
                                                                    CO_Z[1] - 0.008)) for k in range(5)]
ears = [((0.163, 0.100, 0.622), (0.177, 0.110, 0.640)),        # bottom ear, -X
        ((0.263, 0.100, 0.622), (0.277, 0.110, 0.640)),        # bottom ear, +X
        ((0.163, 0.100, 0.682), (0.177, 0.110, 0.700))]        # top ear, -X
blocks("Zapalovaci_civka", S, [((CO_X[0], CO_Y[0], CO_Z[0]), (CO_X[1], CO_Y[1], CO_Z[1]))] + ribs + ears,
       mat=mat_coil, level=1, bevel=0.002,
       source=f"OE 8200702693 = Valeo 245195, 4 VN vystupy, 0,69 kg: {COIL_OE}; postup: {RB_COIL}; "
              f"3 srouby Torx T30, valec 1 u setrvacniku (Twingo D4F): {OSCARO}; rozmer a konec hlavy odhad",
       note="blok civek (dve dvojite civky v jednom telese, 4 VN vystupy nahore, wasted spark) prisroubovany na cele "
            "hlavy na strane prevodovky, pod skrini vzduchoveho filtru, vedle hadice odvetrani klikove skrine. "
            "Demontaz (renaultbook): minus baterie, sundat skrin filtru, VN kabely stahnout ZA KONCOVKY, odpojit "
            "konektor (1), odsunout hadici odvetrani (2), povolit srouby (3) - na Twingu D4F 3x Torx T30 (oscaro). "
            "KONEC HLAVY NEOVERENY (fotka). Kryt nad civkou: u Twinga plastovy kryt na hacku, u Loganu II ji "
            "kryje skrin filtru - samostatny kryt neovereny.",
       poruchy="Prasklé těleso nebo vlhkost na věžičkách: jiskra přeskočí na kostru místo do svíčky - škubání pod "
               "zátěží a do kopce, na LPG dřív než na benzín, horší za mokra a po myčce, blikající kontrolka "
               "(P0300-P0304). Dvojitá cívka: vadná půlka vynechává vždy DVA válce (1+4 nebo 2+3). Kontrola "
               "(sám): ve tmě za běhu postříkat cívku a kabely vodní mlhou - jiskření = vadné; hledat vlasové "
               "praskliny, hnědé/bílé cestičky přeskoku a vlhko ve věžičkách; konektor bez koroze. Ohmmetrem "
               "sekundár mezi věžičkami 1-4 a 2-3 (porovnat obě půlky). Klíč Torx T30.")
TOWER_X = [0.185, 0.205, 0.225, 0.245]       # tower k carries lead k
TOWER_Y = 0.1235
TOWER_TOP = CO_Z[1] + 0.020
LEAD_TO_CYL = {1: 1, 2: 2, 3: 4, 4: 3}       # oscaro (Twingo D4F): lead 1 -> c.1, 2 -> c.2, 3 -> c.4, 4 -> c.3
CYL_TO_LEAD = {v: k for k, v in LEAD_TO_CYL.items()}
for k, x in enumerate(TOWER_X, 1):
    cyl(f"Civka_vystup_{k}", S, (x, TOWER_Y, CO_Z[1] + 0.010), 0.0075, 0.020, "Z", mat=mat_coil, level=1,
        source=f"{COIL_OE} (4 vystupy); usporadani odhad",
        note=f"VN vystup (vezicka) {k} civky -> valec {LEAD_TO_CYL[k]} (oscaro, Twingo D4F); dvojice 1+4 a 2+3 "
             "jiskri soucasne",
        poruchy="Uvnitř věžičky koroze nebo vlhko: přeskok, vynechávání. Kontrola: posvítit do věžičky po stažení "
                "koncovky, má být suchá a čistá.")
for k, (x, z) in enumerate(((0.170, 0.631), (0.270, 0.631), (0.170, 0.691)), 1):
    cyl(f"Civka_sroub_{k}", S, (x, 0.113, z), 0.0055, 0.008, "Y", mat=mat_metal, level=2, seg=12,
        source=f"3 srouby Torx T30 (Twingo D4F): {OSCARO}; renaultbook 'bolts (3)': {RB_COIL}; poloha odhad",
        note=f"sroub civky {k}/3, Torx T30 (hlava; zavit do cela hlavy, rozmer zavitu odhad M6)",
        poruchy="Povolený šroub: cívka vibruje, praskne těleso nebo konektor. Kontrola: dotáhnout citlivě (plast).")
conn("Konektor_civky", S, (0.258, TOWER_Y, 0.718), (0.014, 0.022, 0.030), level=1,
     source=f"konektor (1): {RB_COIL}; svisly protahly primarni konektor: popis nahradni civky (ebay, Beru) ; "
            "pozice na civce odhad",
     note="primarni konektor civky (svisly, protahly, 4 piny: napajeni z hlavniho rele Er5 + 2 spinaci signaly z "
          "ECU + kostra/odruseni - rozlozeni pinu odhad); konec vetve Svazek_k_civce (Rizeni_motoru)",
     poruchy=CONN_PORUCHY + " U cívky: bez napájení nejde nic, při ztrátě jednoho signálu vynechávají dva válce.")

# Spark plugs in the centre of the cover (renaultbook: 14 mm plug wrench Ele. 1382-01, 23 Nm, gap
# NGK 0.65 +-0.05 mm), NGK LZKAR7B M12x1.25 reach 26.5 mm hex 14 mm gasket seat.
for i, y in enumerate(CYL_Y, 1):
    z0 = PLUG_SEAT_Z
    rings = [(0.0010, z0 - PLUG_REACH - 0.0015, z0 - PLUG_REACH, 8),         # centre electrode
             (0.0085, z0, z0 + 0.0015, 24),                                 # gasket
             (0.0081, z0 + 0.0015, z0 + 0.0135, 6),                         # 14 mm hex (across corners 16.2)
             (0.0060, z0 + 0.0135, z0 + 0.0175, 24),                        # crimp
             (0.0052, z0 + 0.0175, z0 + 0.0520, 24),                        # ceramic insulator
             (0.0030, z0 + 0.0520, z0 + 0.0600, 12)]                        # terminal nut
    lathe(f"Svicka_{i}", S, CX, y, rings, mat=mat_ceramic, level=3,
          source=f"NGK LZKAR7B (OE 8200662185, D4F 732/734): M12x1,25, zavit 26,5 mm, klic 14 mm, plocha s "
                 f"tesnenim: {PLUG}; klic 14 mm Ele. 1382-01, 23 Nm, mezera 0,65 +-0,05: {RB_PLUGS}; hloubka "
                 "sedla ve studni odhad",
          note=f"svicka valce {i} uprostred viku ve studni (hloubka studny od horni plochy viku k sedlu ~{WELL_DEPTH * 1000:.0f} "
               "mm, odhad). Vymena (sam): sundat viko skrine filtru s nasavanim (renaultbook), stahnout koncovku "
               "VN za koncovku, vyfoukat studnu stlacenym vzduchem PRED vysroubovanim, svickovy klic 14 mm s "
               "gumou a prodlouzenim ~150 mm, utahnout 23 Nm (bez momentoveho klice: rukou do dosednuti + 1/2 "
               "otacky u nove svicky s plochym tesnenim). Mezera 0,65 mm.",
          poruchy="Opotřebená nebo zaolejovaná svíčka: vynechávání pod zátěží, na LPG dřív (plyn potřebuje vyšší "
                  "zapalovací napětí). Toto auto pálí olej: černá mastná svíčka ukáže, který válec. Kontrola: "
                  "vyšroubovat, porovnat všechny 4 vedle sebe (olejová černá = olej, bílá = chudá směs nebo "
                  "přehřátí, prasklý izolátor = vyměnit), mezera spárovou měrkou; vlhko ve studni = netěsné víko.")
    cyl(f"Svicka_zavit_{i}", S, (CX, y, PLUG_SEAT_Z - PLUG_REACH / 2), PLUG_THREAD_R, PLUG_REACH, "Z", mat=mat_metal,
        level=2, seg=24, source=PLUG, note=f"zavit svicky valce {i}: M12 x 1,25, delka 26,5 mm (do hlavy)",
        poruchy="Stržený závit v hliníkové hlavě (přetažení, šroubování nakřivo): svíčka netěsní, syčí. Svíčku "
                "vždy nejdřív zašroubovat rukou.")
    # Plug boot: long rubber boot down the well, sealing collar at the cover top.
    lathe(f"Koncovka_VN_{i}", S, CX, y,
          [(0.0095, PLUG_SEAT_Z + 0.047, COVER_TOP - 0.004, 20), (0.0125, COVER_TOP - 0.004, COVER_TOP + 0.008, 20)],
          mat=mat_rubber, level=1,
          source=f"fluorova vazelina 82 00 168 855, housenka 2 mm: {RB_PLUGS}; delka koncovky z hloubky studny (odhad)",
          note=f"koncovka VN kabelu valce {i}: dlouha pryzova koncovka az na svicku, nahore manzeta tesnici studnu. "
               "Pri montazi 2 mm housenka fluorove vazeliny po vnitrnim okraji (renaultbook). Stahovat otacenim a "
               "tahem ZA KONCOVKU, nikdy za kabel.",
          poruchy="Navlhlá, mastná nebo prasklá koncovka: jiskra přeskočí po stěně studny na hlavu - vynechávání "
                  "tohoto válce za mokra, typický začátek „na LPG za mokra cuká“. Kontrola (sám): vytáhnout, "
                  "uvnitř hledat bílé/hnědé stopy přeskoku a vodu, gumu ohnout - praskliny; vyčistit, nová vazelina.")

# HT leads: from the coil towers forward to the holder clipped on the intake manifold
# (renaultbook: "disconnect the spark plug HT wires and the dipstick from the intake manifold"),
# along it, and back over the cover into each plug well.
HOLDER_X, HOLDER_Z = 0.335, 0.745
LEAD_Z = 0.751
LEAD_LEN = {1: 0.540, 2: 0.490, 3: 0.490, 4: 0.492}    # Beru ZEF1604 "Length 1..4" (cylinder mapping unknown)
lead_lengths = {}
for i, y in enumerate(CYL_Y, 1):
    k = CYL_TO_LEAD[i]
    tx = TOWER_X[k - 1]
    lane = HOLDER_X - 0.004 + 0.0027 * (k - 1)          # each lead in its own slot of the holder
    zc = TOWER_TOP + 0.022
    pts = [(tx, TOWER_Y, TOWER_TOP + 0.004), (tx, TOWER_Y, zc), (tx + 0.03, TOWER_Y - 0.004, LEAD_Z),
           (lane, 0.098, LEAD_Z), (lane, (0.098 + y) / 2, LEAD_Z), (lane, y + 0.012, LEAD_Z),
           (0.275, y, LEAD_Z), (CX + 0.012, y, LEAD_Z), (CX, y, COVER_TOP + 0.008)]
    if i == 4:   # around the oil filler neck that stands over cylinder 4 (Plnici_hrdlo_oleje, X 0.26-0.30)
        pts[5:8] = [(lane, -0.176, LEAD_Z), (0.305, -0.189, LEAD_Z), (0.255, -0.189, LEAD_Z), (CX + 0.012, y, LEAD_Z)]
    o = tube(f"Kabel_VN_{i}", S, pts, 0.0035, mat=mat_wire, level=1,
             source=f"poradi na civce (Twingo D4F): {OSCARO}; prichyceni k sacimu potrubi: {RB_INTAKE}; delky sady "
                    f"Beru ZEF1604 (OE 8200713680, 22440659R) 540/490/490/492 mm: {LEADS}; trasa odhad",
             note=f"VN kabel valce {i} z vezicky {k} civky (oscaro: kabel 1 -> v.1, 2 -> v.2 cerveny krouzek, "
                  "3 -> v.4 zeleny, 4 -> v.3 zluty - krouzky jsou znacky autora navodu, ne tovarni). Kabely jsou "
                  "zacvaknute v drzaku na sacim potrubi (renaultbook). Pri vymene menit po jednom, aby se poradi "
                  "neprehodilo.",
             poruchy="Prorážení izolace za mokra, zvýšený odpor (uhlíkové jádro), mastnota z prosakujícího víka: "
                     "vynechávání tohoto válce, kontrolka, cukání na LPG za mokra. Kontrola (sám): ve tmě za běhu "
                     "mlha z rozprašovače - jiskry po kabelu; praskliny a ztvrdlá guma; ohmmetrem odpor každého "
                     "kabelu (porovnat mezi sebou, typicky jednotky kΩ na metr); sadu měnit celou.")
    cyl(f"Koncovka_VN_civka_{k}", S, (tx, TOWER_Y, TOWER_TOP + 0.006), 0.0085, 0.024, "Z", mat=mat_rubber, level=1,
        source=f"{LEADS} (koncovka u civky 'saw tooth'); rozmer odhad",
        note=f"koncovka kabelu {k} na vezicce civky (pro valec {LEAD_TO_CYL[k]})",
        poruchy="Vlhko nebo koroze ve věžičce: přeskok na tělo cívky. Kontrola: stáhnout, posvítit, vysušit.")
    lead_lengths[i] = (k, curve_length(o))

box("Drzak_kabelu_VN", S, (HOLDER_X - 0.008, -0.192, HOLDER_Z - 0.007), (HOLDER_X + 0.008, 0.098, HOLDER_Z + 0.007),
    mat=mat_plastic, level=2, source=f"kabely VN se odepinaji ze saciho potrubi: {RB_INTAKE}; tvar odhad",
    note="plastovy hreben drzici 4 VN kabely nad sacim potrubim (pri sundani saciho potrubi se kabely i merka "
         "odepnou, renaultbook)" + POLOHA,
    poruchy="Ulomený držák: kabely leží na víku a dřou se, nebo se dotýkají kovu - průraz izolace.")
for k, y in enumerate((0.018, -0.130), 1):
    cyl(f"Drzak_kabelu_VN_noha_{k}", S, (HOLDER_X, y, 0.718), 0.004, 0.040, "Z", mat=mat_plastic, level=1,
        note="nozka drzaku zacvaknuta do saciho potrubi" + POLOHA)

# =============================================================================================
# ELEKTRIKA
# =============================================================================================
S = "Elektrika"
BX, BY, BZ = (0.42, 0.627), (0.4125, 0.5875), (0.50, 0.69)
blocks("Baterie", S, [((BX[0], BY[0], BZ[0]), (BX[1], BY[1], BZ[1] - 0.012)),
                      ((BX[0] + 0.004, BY[0] + 0.004, BZ[1] - 0.012), (BX[1] - 0.004, BY[1] - 0.004, BZ[1] - 0.004)),
                      ((BX[0] + 0.03, BY[0] + 0.004, BZ[1] - 0.004), (BX[0] + 0.06, BY[1] - 0.004, BZ[1]))],
       level=3, bevel=0.003,
       source=f"L1 50 Ah / 420 A, 207 x 175 x 190 mm: {BATT} (udaj z vysledku vyhledavani; verze S&S 60 Ah 242 mm); "
              f"vlevo vedle pojistkove skrine: {FUSE}; patka 12 Nm, svorky 8 Nm, desticky 6 Nm: {RB_BATT}",
       note="baterie vlevo vpredu na drzaku nad levym podelnikem, poly vzadu (k prepazce); delka podel X a strana "
            "polu odhad. Vymena (renaultbook): nejdriv minus, sundat kryt plus, plus, povolit sroub (4) patky (5), "
            "vyndat; zpet 12 Nm patka, 8 Nm svorky. Jen baterie stejneho typu (nizka, jinak narazi do kapoty).",
       poruchy="Slabá baterie v mrazu: pomalé startování, při startu klesne napětí a ECU hlásí nesmysly, LPG se "
               "vypne. Kontrola (sám, voltmetr): v klidu 12,5 V a víc, při startu ne pod 10 V, za běhu 13,8-14,5 V; "
               "štítek: Ah a datum výroby.")
blocks("Baterie_drzak", S, [((0.405, 0.40, 0.490), (0.650, 0.600, 0.500)),
                            ((0.405, 0.40, 0.500), (0.412, 0.600, 0.520))],
       mat=mat_plastic, level=1, note="drzak (podlozka) baterie na levem podelniku; vzadu doraz" + POLOHA,
       poruchy="Rozleptaný nebo zrezivělý držák (kyselina, sůl): baterie se hýbe, uvolní se svorky.")
blocks("Baterie_patka", S, [((0.627, 0.455, 0.500), (0.645, 0.545, 0.512)),
                            ((0.638, 0.485, 0.490), (0.652, 0.515, 0.520))],
       mat=mat_metal, level=1, source=f"patka uchytu (5) a sroub drzaku (4), 12 Nm: {RB_BATT}; tvar a poloha odhad",
       note="patka drzici baterii za spodni lem (Renault), na prednim konci baterie" + POLOHA,
       poruchy="Povolená patka: baterie se při brzdění posune, uvolní svorky, může se dotknout kapoty.")
cyl("Baterie_sroub_patky", S, (0.645, 0.50, 0.518), 0.0055, 0.016, "Z", mat=mat_metal, level=1, seg=6,
    source=f"sroub (4) patky 12 Nm: {RB_BATT}; velikost klice odhad 10 mm",
    note="sroub patky baterie (4), utahnout 12 Nm (klic odhad 10 mm)")

for nm, y, txt, m in (("Svorka_plus", 0.450, "kladna svorka; pod cervenou krytkou", mat_plus),
                      ("Svorka_minus", 0.550, "zaporna svorka (minus odpojovat prvni)", mat_ground)):
    blocks(nm, S, [((0.436, y - 0.012, BZ[1]), (0.464, y + 0.012, BZ[1] + 0.018)),
                   ((0.464, y - 0.008, BZ[1] + 0.004), (0.486, y + 0.008, BZ[1] + 0.014))],
           mat=m, level=2, source=f"svorky 8 Nm, spojovaci desticky 6 Nm: {RB_BATT}; rozmer odhad",
           note=txt + "; matice svorky 8 Nm (klic odhad 10 mm), spojovaci desticka kabelu 6 Nm (renaultbook)" + POLOHA,
           poruchy="Povolená nebo zoxidovaná svorka: auto občas nenastartuje, elektronika blbne, cívka dostane "
                   "méně napětí. Kontrola (sám): zatáhnout rukou - nesmí se otočit; bílý/zelený povlak očistit "
                   "drátěným kartáčkem, namazat vazelínou na póly.")
    cyl(nm + "_matice", S, (0.475, y, BZ[1] + 0.017), 0.005, 0.006, "Z", mat=mat_metal, seg=6, level=1,
        note="matice stahovaci svorky (odhad 10 mm)")
shell("Kryt_svorky_plus", S, (0.432, 0.432, BZ[1] - 0.002), (0.492, 0.468, BZ[1] + 0.024), 0.002, mat=mat_plus,
      level=2, source=f"'remove the cover from the positive terminal': {RB_BATT}; tvar odhad",
      note="cervena krytka plus svorky (pred odpojenim sundat)")

tube("Kabel_baterie_minus", S, [(0.486, 0.55, 0.700), (0.50, 0.555, 0.70), (0.52, 0.62, 0.62), (0.52, 0.585, 0.50),
                                (0.52, 0.574, 0.47)], 0.006, mat=mat_ground, level=2,
     source=f"ML = kostra baterie: {RB_GND}; MAS = kostra na levem prednim podelniku: {RB_GND}; poloha odhad",
     note="kabel minus baterie na kostrici bod ML na vnejsi strane leveho podelniku (pod baterii)" + POLOHA,
     poruchy="Zkorodovaný kostřicí bod: všechno elektrické slabší, chyby snímačů, cívka slabší jiskra. "
             "Kontrola (sám, voltmetr): při startování mezi mínus pólem a karoserií pod ~0,2 V.")
box("Kostrici_bod_ML", S, (0.505, 0.560, 0.455), (0.535, 0.567, 0.485), mat=mat_ground, level=2,
    source=f"ML 'battery mass' a MAS 'left front side member': {RB_GND}; svorniky na levem podelniku: {RB_BODYGND}",
    note="kostrici svornik ML/MAS na levem prednim podelniku pod baterii (matice odhad 10 mm)" + POLOHA,
    poruchy="Rez pod okem kabelu: přechodový odpor. Kontrola: povolit, očistit do kovu, dotáhnout, přestříkat.")

# Engine earth MHD: braided strap from the bell housing to the inner face of the left front side member.
tube("Kostrici_pasek_motor", S, [(0.382, 0.185, 0.470), (0.43, 0.30, 0.462), (0.45, 0.40, 0.455), (0.45, 0.462, 0.455)],
     0.006, mat=mat_ground, level=2,
     source=f"MHD 'engine electrical ground, left front side member': {RB_GND}; misto na motoru odhad",
     note="kostrici pasek motoru (MHD): oko na sroubu zvonu spojky vpredu -> svornik na vnitrni strane leveho "
          "podelniku pod baterii" + POLOHA,
     poruchy="Zkorodovaný nebo prasklý kostřicí pásek motoru: snímače (PMH, teplota, MAP) měří proti špatné "
             "kostře = nesmyslné hodnoty, škubání, zhasínání, slabé startování; zapalování slabší jiskra; horší "
             "za mokra a v mrazu. Kontrola (sám): voltmetr mezi mínus baterie a blok motoru při startování - nad "
             "~0,3 V je kostra špatná; povolit oba konce, očistit do kovu, dotáhnout (klíč odhad 13 mm).")
box("Kostrici_bod_MHD", S, (0.435, 0.462, 0.440), (0.465, 0.470, 0.470), mat=mat_ground, level=2, source=RB_GND,
    note="kostrici svornik MHD na vnitrni strane leveho predniho podelniku (renaultbook)" + POLOHA)
box("Kostrici_pasek_motor_oko", S, (0.372, 0.178, 0.460), (0.392, 0.192, 0.480), mat=mat_metal, level=1,
    note="oko pasku na motoru (sroub zvonu spojky)" + POLOHA)
tube("Kostrici_pasek_prevodovka", S, [(0.27, 0.430, 0.548), (0.262, 0.48, 0.532), (0.25, 0.512, 0.505),
                                      (0.245, 0.515, 0.497)], 0.006, mat=mat_ground, level=1,
     source=f"{RB_GND} (NBA/NBB jsou jen u robotizovane prevodovky); u manualu JH3 odhad",
     note="kostrici pasek prevodovka -> horni strana leveho podelniku (u rucni prevodovky existence a misto "
          "neovereny)" + POLOHA,
     poruchy="Stejně jako kostra motoru; prasklý pásek se projeví hlavně při startu.")

# Engine fuse/relay box left next to the battery, under a plastic lid (fuseandrelay). Inside: maxi
# fuses Ef1-Ef7, Ef12; mini fuses Ef8-Ef11, Ef13; relays Er1-Er5. Layout inside is an estimate;
# Er3, Er5, Ef11, Ef13 themselves are Rizeni_motoru objects - the sockets here sit under them.
FB_LO, FB_HI = (0.28, 0.42, 0.58), (0.41, 0.58, 0.68)
box("Pojistkova_skrin_motor", S, FB_LO, FB_HI, level=2, mat=mat_plastic, bevel=0.004,
    source=FUSE,
    note="pojistkova a releova skrin v motorovem prostoru vlevo vedle baterie pod plastovym vikem (fuseandrelay): "
         "Ef1-Ef13 (Ef11 25 A hlavni rele, Ef12 40 A ventilator, Ef13 15 A rizeni motoru), Er1-Er5 (Er3 20 A "
         "cerpadlo, Er5 35 A rizeni motoru). Rozlozeni uvnitr odhad - plati vylisek na viku." + POLOHA,
    poruchy="Voda pod víkem (sníh, myčka): koroze pojistek a relé, náhodné výpadky, zhasínání. Kontrola (sám): "
            "otevřít víko, musí být sucho; pojistky vytáhnout kleštičkami z víka a podívat se na drátek; relé "
            "Er5 nebo Er3 zkusit prohodit se stejným typem (Er1/Er2 35 A, Er4 20 A).")
shell("Pojistkova_skrin_motor_viko", S, (FB_LO[0] - 0.003, FB_LO[1] - 0.003, FB_HI[2] - 0.010),
      (FB_HI[0] + 0.003, FB_HI[1] + 0.003, FB_HI[2] + 0.045), 0.0025, mat=mat_plastic, level=2, source=FUSE,
      note="plastove viko skrine (zacvaknute); na spodni strane byva vylisek s rozlozenim pojistek a rele",
      poruchy="Nedovřené nebo prasklé víko: dovnitř teče voda.")
RELAYS = {"Er5": (0.300, 0.460), "Er3": (0.340, 0.460), "Er4": (0.375, 0.460), "Er1": (0.300, 0.425),
          "Er2": (0.340, 0.425)}
RELAY_TXT = {"Er5": "hlavni rele rizeni motoru 35 A", "Er3": "rele palivoveho cerpadla 20 A",
             "Er4": "rele kompresoru klimatizace / 1. rychlosti ventilatoru 20 A",
             "Er1": "rele vyhrivani leveho skla 35 A", "Er2": "rele vyhrivani praveho skla 35 A"}
for nm, (x, y) in RELAYS.items():
    box(f"Patice_rele_{nm}", S, (x, y, FB_HI[2] - 0.001), (x + 0.03, y + 0.03, FB_HI[2] + 0.002), mat=mat_metal,
        level=1, source=f"{FUSE} (funkce); pozice v skrini odhad",
        note=f"patice rele {nm}: {RELAY_TXT[nm]}" + POLOHA)
MINI = {"Ef8": 0.350, "Ef9": 0.360, "Ef10": 0.370, "Ef11": 0.380, "Ef13": 0.390}
MINI_TXT = {"Ef8": "15 A mlhovky", "Ef9": "15 A vyhrivani sedadel", "Ef10": "15/25 A klimatizace / ventilator",
            "Ef11": "25 A hlavni rele rizeni motoru", "Ef13": "15 A rizeni motoru"}
for nm, x in MINI.items():
    box(f"Patice_pojistky_{nm}", S, (x, 0.50, FB_HI[2] - 0.001), (x + 0.006, 0.52, FB_HI[2] + 0.002), mat=mat_metal,
        level=1, source=f"{FUSE} (hodnoty); pozice odhad", note=f"patice pojistky {nm} ({MINI_TXT[nm]})" + POLOHA)
MAXI = {"Ef1": "40 A vyhrivani praveho skla", "Ef2": "40 A vyhrivani leveho skla", "Ef3": "50 A ABS/ESP",
        "Ef4": "60 A imobilizer a pojistky F28-F31", "Ef5": "60 A pojistky v kabine", "Ef6": "30 A ABS/ESP",
        "Ef7": "30 A vyhrivani zadniho okna a zrcatek", "Ef12": "40 A ventilator chladice"}
for n, (nm, txt) in enumerate(MAXI.items()):
    x = 0.290 + 0.0135 * n
    box(f"Pojistka_maxi_{nm}", S, (x, 0.535, FB_HI[2] - 0.001), (x + 0.010, 0.560, FB_HI[2] + 0.025), mat=mats[S],
        level=1, source=f"{FUSE} (hodnoty); pozice odhad", note=f"maxi pojistka {nm} {txt}" + POLOHA,
        poruchy="Spálená maxi pojistka: celý okruh mrtvý (Ef4/Ef5 = půl kabiny). Kontrola: průhledem drátek.")
tube("Kabel_plus_pojistkova_skrin", S, [(0.450, 0.450, 0.712), (0.43, 0.445, 0.70), (0.418, 0.440, 0.66),
                                        (0.405, 0.440, 0.640)], 0.0065, mat=mat_plus, level=1, source=ODHAD,
     note="hlavni napajeni z plus svorky do pojistkove skrine" + POLOHA,
     poruchy="Uvolněné oko na svorce: všechno najednou zhasne (palubní deska, motor).")
box("Pojistkova_skrin_kabina", S, (-0.90, 0.50, 0.55), (-0.84, 0.66, 0.70), mat=mat_plastic, level=1,
    source=f"F1-F39 v kabine: {FUSE}; poloha odhad",
    note="pojistky v kabine vlevo pod deskou (F1-F39, R1-R2)" + POLOHA)

# Starter on the front of the bell housing under the intake manifold; reached from above after the
# air box is removed (renaultbook: + terminal nut (1) 8 Nm, excitation nut (2) 5 Nm, bolts (3) 44 Nm,
# dowel pin in the block).
cyl("Starter", S, (0.37, 0.03, 0.33), 0.040, 0.14, "Y", level=2,
    source=f"{RB_STARTER} (pristup shora po sundani skrine filtru, kolik v bloku); rozmer odhad",
    note="starter na zvonu spojky vpredu pod sacim potrubim, pastorek k vencu setrvacniku; demontaz: minus baterie, "
         "skrin filtru, matice (1) plus svorky, matice (2) budici svorky, srouby (3); zpet 44 Nm, svorky 8 / 5 Nm; "
         "zkontrolovat kolik v bloku (renaultbook)",
    poruchy="Opotřebený startér nebo uhlíky: cvaká, točí pomalu, občas nechytne. Kontrola: napětí na svorce při "
            "startu (nad 9,5 V); zkorodovaná budicí svorka = jen cvaknutí.")
cyl("Starter_solenoid", S, (0.37, 0.065, 0.385), 0.022, 0.07, "Y", level=1, source=RB_STARTER,
    note="elektromagnet (solenoid) starteru se svorkami na zadnim cele")
cyl("Starter_svorka_plus", S, (0.385, 0.026, 0.392), 0.0055, 0.012, "Y", mat=mat_metal, seg=6, level=2,
    source=RB_STARTER, note="plus svorka starteru (1): matice 8 Nm (klic odhad 13 mm)" + POLOHA,
    poruchy="Zkorodovaná nebo povolená: startér točí pomalu nebo jen cvakne.")
cyl("Starter_svorka_buzeni", S, (0.356, 0.026, 0.392), 0.0040, 0.012, "Y", mat=mat_metal, seg=6, level=2,
    source=RB_STARTER, note="budici svorka starteru (2): matice 5 Nm (klic odhad 8 mm)" + POLOHA,
    poruchy="Uvolněný budicí vodič: otočení klíčem nic neudělá.")
for k, (x, z) in enumerate(((0.340, 0.300), (0.400, 0.300), (0.400, 0.360)), 1):
    cyl(f"Starter_sroub_{k}", S, (x, 0.108, z), 0.005, 0.03, "Y", mat=mat_metal, seg=6, level=1,
        source=f"srouby (3) 44 Nm: {RB_STARTER}; pocet a poloha odhad",
        note=f"sroub starteru {k} do priruby zvonu, 44 Nm" + POLOHA)
tube("Kabel_starteru", S, [(0.450, 0.450, 0.712), (0.44, 0.41, 0.66), (0.425, 0.30, 0.55), (0.405, 0.14, 0.44),
                           (0.390, 0.05, 0.40), (0.385, 0.032, 0.392)], 0.007, mat=mat_plus, level=2,
     source=f"{RB_STARTER} (plus svorka 8 Nm); {RB_INTAKE} (power terminal (11) se odpojuje i pri sundani sani); "
            "trasa odhad",
     note="silovy kabel plus baterie -> plus svorka starteru")
tube("Kabel_buzeni_starteru", S, [(0.356, 0.032, 0.392), (0.37, 0.05, 0.44), (0.41, 0.14, 0.485), (0.44, 0.30, 0.575),
                                  (0.416, 0.43, 0.62)], 0.0025, mat=mat_harness, level=1,
     note="budici vodic starteru (z kabiny pres skrin pojistek)" + POLOHA)

# Alternator low on the timing-belt (right) side; removed from below via the right wheel arch
# (renaultbook: under-tray, right wheel, liner, belt; connector (1), B+ nut (2) 21 Nm, bolts (3) 25 Nm).
cyl("Alternator", S, (0.395, -0.1975, 0.42), 0.065, 0.115, "Y", level=2,
    source=f"{RB_ALT} (pristup zespodu pres pravy podbeh = vpravo dole u remene); rozmer odhad",
    note="alternator vpravo dole na strane remenu prislusenstvi; demontaz zespodu: spodni kryt, pravy predni kolo "
         "a podbeh, remen, konektor (1), matice B+ (2), srouby (3); zpet srouby 25 Nm, matice B+ 21 Nm; pouzdra "
         "(4) stlacit kleštěmi (renaultbook)",
    poruchy="Vadný regulátor nebo uhlíky: kontrolka dobíjení, nízké napětí - ECU a cívka pak dělají chyby, LPG "
            "jednotka se vypíná. Kontrola (sám): za běhu na baterii 13,8-14,5 V, se zapnutými světly a topením "
            "neklesne pod 13,5 V.")
cyl("Alternator_remenice", S, (0.395, -0.268, 0.42), 0.028, 0.022, "Y", mat=mat_metal, level=1,
    note="remenice alternatoru (poly-V)")
cyl("Alternator_svorka_B", S, (0.445, -0.133, 0.455), 0.006, 0.014, "Y", mat=mat_plus, seg=6, level=2, source=RB_ALT,
    note="svorka B+ alternatoru (2), matice 21 Nm (klic odhad 13 mm)" + POLOHA,
    poruchy="Povolená matice B+: alternátor nedobíjí, svorka se pálí.")
conn("Alternator_konektor", S, (0.435, -0.133, 0.395), (0.020, 0.014, 0.016), source=RB_ALT, level=2,
     note="konektor alternatoru (1): regulator, kontrolka dobijeni" + POLOHA)
for k, z in enumerate((0.489, 0.351), 1):
    cyl(f"Alternator_sroub_{k}", S, (0.395, -0.19, z), 0.005, 0.15, "Y", mat=mat_metal, seg=6, level=2,
        source=f"srouby (3) 25 Nm, pouzdra (4): {RB_ALT}; poloha odhad",
        note=f"prubezny sroub alternatoru {k}/2 do drzaku na bloku, 25 Nm")
tube("Kabel_alternatoru", S, [(0.445, -0.126, 0.455), (0.445, -0.04, 0.445), (0.42, 0.01, 0.42),
                              (0.39, 0.032, 0.392)], 0.005, mat=mat_plus, level=1,
     note="nabijeci kabel B+ alternatoru na plus svorku starteru (trasa odhad)")


# --- checks --------------------------------------------------------------------------------
print("VN kabely (model vs Beru ZEF1604 540/490/490/492 mm, poradi k valcum neuvedeno):")
for i, (k, ln) in sorted(lead_lengths.items()):
    print(f"  Kabel_VN_{i} (vezicka {k}): {ln * 1000:.0f} mm")
print(f"STUDNA hloubka od viku k sedlu svicky {WELL_DEPTH * 1000:.0f} mm (odhad)")

# --- save and renders ------------------------------------------------------------------------
c.save(os.path.join(ROOT, "parts", f"{PKG}_L3.blend"))
c.preview(os.path.join(ROOT, "renders", f"{PKG}_L3.png"))


def render_view(path, centre, dist, view, lens=35, size=1100, only=None):
    scene = bpy.context.scene
    hidden = []
    if only is not None:
        for ob in scene.objects:
            if ob.type in {"MESH", "CURVE"} and ob.name not in only and not ob.hide_render:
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
    scene.render.resolution_y = int(size * 0.7)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for ob in hidden:
        ob.hide_render = False


render_view(os.path.join(ROOT, "renders", f"{PKG}_L3_civka.png"), (0.24, 0.0, 0.70), 0.55, (0.8, 0.9, 1.0))
render_view(os.path.join(ROOT, "renders", f"{PKG}_L3_baterie.png"), (0.45, 0.48, 0.60), 0.75, (0.9, 0.6, 0.9))
render_view(os.path.join(ROOT, "renders", f"{PKG}_L3_starter_alternator.png"), (0.39, -0.05, 0.42), 0.75,
            (1.0, 0.2, 0.35))

counts = {n: len(cols[n].objects) for n in SYSTEMS}
levels = {}
for o in bpy.data.objects:
    if o.get("system") in SYSTEMS:
        levels.setdefault(o["system"], {}).setdefault(o["level"], 0)
        levels[o["system"]][o["level"]] += 1
print(f"{PKG} L3 OK", counts, "celkem", sum(counts.values()), "urovne", levels)
