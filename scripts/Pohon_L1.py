"""Level 1: powertrain group of the Dacia Logan II 1.2 16V (D4F 732/734, factory LPG).

Every main sub-part is a separate object with an estimated outline and size; positions are
estimates from the general layout of a transverse Renault D4F (see stav/Pohon.md). Pohon_L2.py
refines them against references with the same object names.

Run:  blender -b --factory-startup --python scripts/Pohon_L1.py
Out:  parts/Pohon_L1.blend, renders/Pohon_L1.png, renders/Pohon_L1_motorovy_prostor.png

Layout: transverse engine in front of the front axle, crankshaft axis X=0.22, Z=0.40
(ROZHRANI.md); timing belt at the right end (-Y), flywheel, clutch and JH3 gearbox at the
left (+Y); intake manifold faces the radiator (+X), exhaust manifold faces the firewall (-X).
Cylinder 1 is at the flywheel end (Renault numbering).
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
ODHAD = "odhad (L1, obrys a poloha podle bezneho usporadani D4F napric)"
LEVEL = 1

c.reset_scene()
GROUP = c.GROUPS["Pohon"]
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
mat_hose = c.material("Hadice_pryz", (0.05, 0.05, 0.06, 1.0), roughness=0.8)
mat_rubber = c.material("Pryz", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mat_wire = c.material("Kabel_VN", (0.15, 0.15, 0.15, 1.0))
mat_metal = c.material("Kov", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
mat_conn = c.material("Konektor", (0.15, 0.15, 0.17, 1.0))
mat_harness = c.material("Svazek", (0.02, 0.02, 0.02, 1.0), roughness=0.7)

CX, CZ = 0.22, 0.40                    # crankshaft axis (interface)
BLOCK_Y = (-0.215, 0.10)
BORE = 0.070                           # L1 estimate
PITCH = 0.0755
YC = sum(BLOCK_Y) / 2
CYL_Y = [YC + PITCH * k for k in (1.5, 0.5, -0.5, -1.5)]   # cylinder 1 at the flywheel end (+Y)
DECK_Z = 0.59
HEAD_TOP = 0.69
COVER_TOP = 0.74


def put(obj, system, source, note, poruchy, mat, level):
    c.tag(obj, system, level, source, note, poruchy)
    if mat is not None:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    return obj


def box(name, system, lo, hi, source=ODHAD, note="", poruchy="", mat=None, bevel=0.0, level=LEVEL):
    centre = [(a + b) / 2 for a, b in zip(lo, hi)]
    size = [b - a for a, b in zip(lo, hi)]
    o = c.box(name, centre, size, cols[system], mats[system], bevel=bevel)
    return put(o, system, source, note, poruchy, mat, level)


def cyl(name, system, centre, r, depth, axis, source=ODHAD, note="", poruchy="", mat=None, seg=24, level=LEVEL):
    o = c.cylinder(name, centre, r, depth, cols[system], mats[system], axis=axis, segments=seg)
    return put(o, system, source, note, poruchy, mat, level)


def tube(name, system, pts, r, source=ODHAD, note="", poruchy="", mat=None, smooth=True, level=LEVEL):
    o = c.tube(name, pts, r, cols[system], mat or mats[system], smooth=smooth)
    return put(o, system, source, note, poruchy, None, level)


# =============================================================================
# MOTOR
# =============================================================================
S = "Motor"
box("Blok_valcu", S, (CX - 0.105, BLOCK_Y[0], CZ - 0.06), (CX + 0.105, BLOCK_Y[1], DECK_Z),
    note="blok D4F, 4 valce v rade, napric; valec 1 u setrvacniku (vlevo, +Y)",
    poruchy="Netěsné těsnění pod hlavou: úbytek chladicí kapaliny, bílý dým, olej v kapalině.", bevel=0.008)
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Valec_{i}", S, (CX, y, 0.53), BORE / 2, 0.12, "Z", mat=mat_metal,
        note=f"vrtani valce {i} (skryte v bloku)",
        poruchy="Opotřebené kroužky: spotřeba oleje, modrý dým, nízká komprese.")
box("Hlava_valcu", S, (CX - 0.10, BLOCK_Y[0] + 0.005, DECK_Z), (CX + 0.10, BLOCK_Y[1] - 0.005, HEAD_TOP),
    note="hlava valcu 16V", poruchy="Propálený ventil: nízká komprese na jednom válci, vynechávání.", bevel=0.008)
box("Kryt_vahadel", S, (CX - 0.09, BLOCK_Y[0] + 0.01, HEAD_TOP), (CX + 0.09, BLOCK_Y[1] - 0.01, COVER_TOP),
    note="viko hlavy", poruchy="Prosakující těsnění víka: olej ve studních svíček, vynechávání.", bevel=0.012)
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Studna_svicky_{i}", S, (CX, y, COVER_TOP - 0.004), 0.016, 0.01, "Z", mat=mat_rubber,
        note=f"studna svicky valce {i}",
        poruchy="Voda nebo olej ve studni: vynechávání válce, kontrolka motoru.")
box("Olejova_vana", S, (CX - 0.085, BLOCK_Y[0] + 0.015, 0.26), (CX + 0.09, BLOCK_Y[1] - 0.02, CZ - 0.06),
    note="olejova vana", poruchy="Únik oleje u vany nebo výpustného šroubu.", bevel=0.006)
box("Kryt_rozvodu", S, (CX - 0.11, BLOCK_Y[0] - 0.035, CZ - 0.07), (CX + 0.11, BLOCK_Y[0], HEAD_TOP + 0.02),
    note="kryt rozvodoveho remene vpravo", poruchy="Pod krytem řemen rozvodů: přeskočený zub = motor nejde nebo chcípe.",
    bevel=0.01)
cyl("Remenice_klikoveho_hridele", S, (CX, BLOCK_Y[0] - 0.05, CZ), 0.06, 0.02, "Y", mat=mat_metal,
    note="remenice klikoveho hridele", poruchy="Rozvrstvená pryž tlumiče: hluk, vibrace.")
tube("Remen_prislusenstvi", S, [(CX, -0.27, CZ - 0.06), (0.43, -0.27, 0.40), (0.30, -0.27, 0.60),
                                (CX - 0.06, -0.27, CZ), (CX, -0.27, CZ - 0.06)], 0.005, mat=mat_hose,
     note="remen kliky -> alternator a cerpadlo posilovace", poruchy="Pískání za mokra, prasklý řemen = nedobíjí.")
cyl("Olejovy_filtr", S, (CX + 0.145, -0.08, 0.45), 0.038, 0.08, "X", mat=mats["Elektrika"],
    note="olejovy filtr vpredu", poruchy="Netěsnost kroužku po výměně.")
tube("Merka_oleje", S, [(CX + 0.11, -0.12, 0.40), (CX + 0.115, -0.12, 0.62), (CX + 0.12, -0.12, 0.76)], 0.005,
     note="merka oleje vpredu", poruchy="Olej kontrolovat při každém tankování (spotřeba).")
cyl("Merka_oleje_rukojet", S, (CX + 0.12, -0.12, 0.77), 0.014, 0.02, "Z", mat=mats["Zapalovani"],
    note="rukojet merky")
box("Ulozeni_motoru_prave", S, (CX - 0.01, -0.36, 0.62), (CX + 0.07, -0.28, 0.68), mat=mat_rubber,
    note="prave ulozeni u rozvodu", poruchy="Vytlučený silentblok: rány při rozjezdu, namáhání kabeláže.")
box("Ulozeni_prevodovky_leve", S, (0.11, 0.42, 0.54), (0.19, 0.50, 0.60), mat=mat_rubber,
    note="leve ulozeni na prevodovce", poruchy="Vytlučený silentblok: rány při řazení.")
tube("Tahlo_motoru_zadni", S, [(0.12, 0.08, 0.28), (-0.14, 0.08, 0.22)], 0.015, smooth=False, mat=mat_rubber,
     note="zadni reakcni tahlo motor -> pomocny ram", poruchy="Vytlučené pouzdro: ťukání při rozjezdu.")

# =============================================================================
# CHLAZENI
# =============================================================================
S = "Chlazeni"
box("Chladic", S, (0.665, -0.27, 0.29), (0.695, 0.27, 0.64),
    note="jadro chladice 540 x 350 x 30 odhad", poruchy="Ucpané lamely, prasklá komora: přehřívání.")
cyl("Ventilator", S, (0.63, 0.0, 0.46), 0.16, 0.04, "X", note="elektricky ventilator za chladicem",
    poruchy="Nespíná (relé, pojistka): přehřívání v koloně.")
box("Vodni_komora_termostat", S, (0.19, 0.10, 0.565), (0.29, 0.15, 0.615),
    note="vodni komora s termostatem na leve strane hlavy (odhad)",
    poruchy="Zaseknutý otevřený termostat: motor se nezahřeje, bohatá směs, vyšší spotřeba.")
box("Expanzni_nadrzka", S, (0.38, -0.60, 0.55), (0.52, -0.44, 0.72), note="expanzni nadrzka vpravo vpredu (odhad)",
    poruchy="Prasklá nádržka nebo vadné víčko: úbytek kapaliny.")
tube("Hadice_horni", S, [(0.29, 0.13, 0.59), (0.38, 0.20, 0.56), (0.55, 0.24, 0.60), (0.665, 0.24, 0.62)], 0.016,
     mat=mat_hose, note="horni hadice chladice", poruchy="Prasklá hadice: únik kapaliny.")
tube("Hadice_dolni", S, [(0.665, -0.24, 0.30), (0.45, -0.24, 0.30), (0.25, -0.22, 0.32), (0.10, -0.20, 0.40)], 0.016,
     mat=mat_hose, note="dolni hadice chladice k cerpadlu", poruchy="Prasklá hadice: únik kapaliny.")
tube("Hadice_topeni_privod", S, [(0.19, 0.14, 0.60), (0.0, 0.12, 0.66), (-0.30, 0.0, 0.62), (-0.58, -0.05, 0.60)],
     0.009, mat=mat_hose, note="hadice k topeni", poruchy="Netěsnost: úbytek kapaliny, pach v kabině.")
tube("Hadice_topeni_odvod", S, [(0.19, 0.11, 0.58), (0.0, 0.08, 0.64), (-0.30, -0.06, 0.60), (-0.58, -0.10, 0.58)],
     0.009, mat=mat_hose, note="hadice z topeni")

# =============================================================================
# PALIVO A SANI
# =============================================================================
S = "Palivo_Sani"
box("Vzduchovy_filtr_skrin", S, (0.10, -0.22, 0.755), (0.42, 0.06, 0.855),
    note="skrin vzduchoveho filtru nahore na motoru", poruchy="Zanesená vložka: menší výkon.", bevel=0.01)
tube("Sani_snorchl", S, [(0.42, -0.10, 0.80), (0.58, -0.11, 0.79), (0.72, -0.12, 0.76)], 0.03, mat=mat_hose,
     note="nasavani od predniho panelu", poruchy="Nasátý sníh nebo voda: dusí se, ztráta výkonu (možná).")
box("Sani_plenum", S, (0.40, -0.20, 0.50), (0.47, 0.06, 0.66), note="sací potrubi vpredu (plast)",
    poruchy="Netěsnost: falešný vzduch, kolísavé otáčky.", bevel=0.01)
for i, y in enumerate(CYL_Y, 1):
    tube(f"Sani_rameno_{i}", S, [(0.44, y, 0.55), (0.40, y, 0.665), (0.34, y, 0.645), (0.322, y, 0.625)], 0.017,
         note=f"saci rameno valce {i}")
tube("Palivova_lista", S, [(0.355, -0.20, 0.685), (0.355, 0.08, 0.685)], 0.009, smooth=False, mat=mat_metal,
     note="palivova lista", poruchy="Netěsnost: zápach benzínu.")
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Vstrikovac_{i}", S, (0.35, y, 0.665), 0.008, 0.05, "Z", note=f"vstrikovac valce {i}",
        poruchy="Ucpaný vstřikovač: vynechávání válce.")
box("Palivova_nadrz", S, (-2.38, -0.25, 0.17), (-1.82, 0.45, 0.29), note="nadrz pod zadni lavici (odhad tvaru)",
    poruchy="Rez, netěsnost.", bevel=0.02)
cyl("Palivove_cerpadlo_modul", S, (-2.05, 0.15, 0.31), 0.06, 0.06, "Z", note="modul cerpadla v nadrzi",
    poruchy="Slábnoucí čerpadlo: ztráta výkonu pod zátěží.")
tube("Palivove_vedeni", S, [(-2.05, 0.15, 0.34), (-1.80, -0.45, 0.22), (-0.55, -0.45, 0.22),
                            (-0.10, -0.32, 0.70), (0.36, -0.30, 0.70), (0.355, -0.21, 0.685)], 0.004, mat=mat_metal,
     note="privod paliva", poruchy="Prorezlé nebo přiskřípnuté vedení.")
cyl("Absorber_par", S, (0.55, -0.66, 0.45), 0.05, 0.18, "Z", note="nadobka s aktivnim uhlim (odhad)")
cyl("Plnici_hrdlo_benzin", S, (-2.95, -0.84, 0.78), 0.025, 0.04, "Y", note="hrdlo pod vickem vpravo vzadu")

# =============================================================================
# LPG
# =============================================================================
S = "LPG"
bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.11, location=(-3.20, 0.0, 0.36))
t = bpy.context.active_object
t.name = "LPG_nadrz"
c.link(t, cols[S])
t.data.materials.append(mats[S])
put(t, S, ODHAD, "toroidni nadrz v miste rezervy", "Koroze, netěsný multiventil.", None, LEVEL)
box("LPG_multiventil", S, (-2.98, -0.04, 0.44), (-2.90, 0.04, 0.48), mat=mat_metal, note="multiventil na nadrzi",
    poruchy="Vadný elektromagnet multiventilu: auto na LPG škube nebo přepne na benzín.")
tube("LPG_vedeni", S, [(-2.94, 0.0, 0.44), (-2.70, -0.50, 0.24), (-0.55, -0.50, 0.24), (-0.20, -0.48, 0.50),
                       (-0.12, -0.44, 0.52)], 0.004, mat=mat_metal, note="vedeni plynu k reduktoru")
box("LPG_reduktor", S, (-0.18, -0.50, 0.52), (-0.06, -0.38, 0.64), note="reduktor (odparovac) vpravo vzadu",
    poruchy="Zamrzání reduktoru za mokra a zimy, opotřebená membrána: škubání na LPG.")
box("LPG_filtr", S, (0.44, -0.33, 0.69), (0.50, -0.27, 0.75), note="filtr plynne faze", poruchy="Ucpaný filtr: škubání.")
box("LPG_rampa_vstrikovacu", S, (0.47, -0.15, 0.60), (0.51, 0.01, 0.64), note="rampa plynovych vstrikovacu na sani",
    poruchy="Opotřebené vstřikovače: škubání, nerovnoměrný chod na LPG.")
box("LPG_ECU", S, (0.20, -0.60, 0.62), (0.32, -0.57, 0.74), note="ridici jednotka LPG (odhad)",
    poruchy="Vlhkost v konektoru: výpadky LPG.")

# =============================================================================
# ZAPALOVANI
# =============================================================================
S = "Zapalovani"
box("Zapalovaci_civka", S, (0.17, 0.10, 0.62), (0.27, 0.14, 0.72), note="civkovy blok na levem konci hlavy (odhad)",
    poruchy="Prasklá izolace, vlhkost: vynechávání pod zátěží, za mokra.")
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Svicka_{i}", S, (CX, y, 0.645), 0.006, 0.09, "Z", mat=mat_metal, note=f"svicka valce {i}",
        poruchy="Opotřebená svíčka: vynechávání.")
    tube(f"Kabel_VN_{i}", S, [(0.22, 0.12, 0.72), (0.22, (0.12 + y) / 2, 0.75), (CX, y, 0.748)], 0.0035,
         mat=mat_wire, note=f"VN kabel k valci {i}", poruchy="Prorážení izolace: vynechávání za mokra.")

# =============================================================================
# RIZENI MOTORU
# =============================================================================
S = "Rizeni_motoru"
box("ECU", S, (0.08, 0.56, 0.55), (0.25, 0.60, 0.73), note="ridici jednotka motoru (poloha odhad)",
    poruchy="Vlhkost nebo koroze v konektoru: výpadky, chcípání.")
cyl("Skrtici_klapka", S, (0.43, 0.095, 0.60), 0.035, 0.06, "Y", note="skrtici klapka na levem konci sani",
    poruchy="Zakarbonovaná klapka: kolísavé volnoběžné otáčky, chcípání.")
cyl("Snimac_PMH", S, (0.345, 0.12, 0.525), 0.009, 0.05, "Z", note="snimac otacek/PMH",
    poruchy="Vadný snímač: motor chcípne a nenaskočí, otáčkoměr nehybný při startu.")
box("Snimac_tlaku_sani", S, (0.42, -0.04, 0.66), (0.45, -0.01, 0.68), note="MAP snimac na sani")
cyl("Snimac_teploty_kapaliny", S, (0.30, 0.12, 0.58), 0.008, 0.03, "X", note="snimac teploty kapaliny")
cyl("Snimac_klepani", S, (0.335, -0.02, 0.47), 0.015, 0.02, "X", note="snimac klepani na bloku vpredu")
cyl("Lambda_horni", S, (0.09, -0.06, 0.50), 0.009, 0.06, "Z", note="lambda pred katalyzatorem")
cyl("Lambda_dolni", S, (-0.02, -0.06, 0.38), 0.009, 0.06, "Z", note="lambda za katalyzatorem")
tube("Svazek_motoru", S, [(0.16, 0.56, 0.62), (0.30, 0.30, 0.58), (0.49, 0.10, 0.52), (0.49, -0.20, 0.52)], 0.012,
     mat=mat_harness, note="hlavni svazek motoru", poruchy="Prodřená izolace, zkorodované konektory.")

# =============================================================================
# ELEKTRIKA
# =============================================================================
S = "Elektrika"
box("Baterie", S, (0.40, 0.40, 0.50), (0.642, 0.575, 0.69), note="baterie vlevo vpredu (odhad 242x175x190)",
    poruchy="Slabá baterie: pomalé startování, výpadky elektroniky.")
box("Pojistkova_skrin_motor", S, (0.28, 0.42, 0.58), (0.40, 0.58, 0.68), note="pojistkova skrin v motorovem prostoru")
cyl("Alternator", S, (0.395, -0.19, 0.42), 0.065, 0.13, "Y", note="alternator vpredu vpravo dole",
    poruchy="Vadný regulátor: kontrolka dobíjení, nízké napětí.")
cyl("Starter", S, (0.37, 0.03, 0.33), 0.04, 0.14, "Y", note="starter vpredu na skrini spojky",
    poruchy="Opotřebený startér: cvaká, netočí.")
tube("Kostrici_pasek_motor", S, [(0.30, 0.20, 0.50), (0.40, 0.45, 0.48), (0.45, 0.62, 0.45)], 0.006,
     mat=mat_harness, note="ukostreni motor - karoserie", poruchy="Zkorodovaný pásek: nesmyslné hodnoty snímačů.")

# =============================================================================
# SPOJKA A PREVODOVKA
# =============================================================================
S = "Spojka_Prevodovka"
bell = bpy.data.meshes.new("Skrin_spojky")
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.16, radius2=0.13, depth=0.10)
for v in bm.verts:
    v.co = Vector((v.co.x + CX, v.co.z + 0.15, v.co.y + CZ))
bm.to_mesh(bell)
bm.free()
o = bpy.data.objects.new("Skrin_spojky", bell)
cols[S].objects.link(o)
o.data.materials.append(mats[S])
put(o, S, ODHAD, "skrin spojky (zvon)", "", None, LEVEL)
box("Prevodovka_JH3", S, (-0.02, 0.20, 0.24), (0.32, 0.46, 0.54), note="prevodovka JH3", bevel=0.03,
    poruchy="Málo oleje, opotřebená synchronizace.")
tube("Lanko_spojky", S, [(0.25, 0.22, 0.56), (0.0, 0.50, 0.58), (-0.58, 0.45, 0.62)], 0.004, mat=mat_harness,
     note="lanko spojky k pedalu")
for side, ys, ye in (("leva", 0.40, 0.68), ("prava", 0.20, -0.68)):
    tube(f"Poloosa_{side}", S, [(0.04, ys, 0.30), (0.0, ye, 0.311)], 0.013, smooth=False, mat=mat_metal,
         note=f"{side} poloosa", poruchy="Roztržená manžeta: cvakání v zatáčce.")

# =============================================================================
# VYFUK
# =============================================================================
S = "Vyfuk"
box("Vyfukove_svody", S, (0.05, -0.19, 0.50), (0.12, 0.07, 0.62), note="vyfukove svody vzadu (k prepazce)")
cyl("Katalyzator", S, (0.06, -0.06, 0.43), 0.055, 0.12, "Z", note="katalyzator pod svody",
    poruchy="Ucpaný katalyzátor: motor se dusí, nemá výkon.")
tube("Predni_trubka", S, [(0.06, -0.06, 0.37), (0.02, -0.06, 0.36), (-0.08, -0.06, 0.33), (-0.12, -0.05, 0.22),
                          (-0.40, -0.02, 0.20), (-1.10, -0.02, 0.20)], 0.024, smooth=False, note="predni trubka")
cyl("Expanzni_komora", S, (-1.30, -0.02, 0.20), 0.055, 0.40, "X", note="stredni tlumic")
tube("Stredni_trubka", S, [(-1.50, -0.02, 0.20), (-1.70, -0.05, 0.20), (-1.85, -0.38, 0.20), (-2.40, -0.38, 0.195),
                           (-2.80, -0.45, 0.25), (-2.95, -0.48, 0.27)], 0.022, smooth=False, note="stredni trubka")
cyl("Koncovy_tlumic", S, (-3.30, -0.48, 0.27), 0.09, 0.45, "X", note="koncovy tlumic vpravo vzadu")
tube("Koncovka", S, [(-3.52, -0.48, 0.22), (-3.64, -0.48, 0.22)], 0.02, smooth=False, note="koncovka")

# --- save and render -------------------------------------------------------------
c.save(os.path.join(ROOT, "parts", "Pohon_L1.blend"))
c.preview(os.path.join(ROOT, "renders", "Pohon_L1.png"))


def render_view(path, centre, dist, view, lens=35, size=1000):
    scene = bpy.context.scene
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


render_view(os.path.join(ROOT, "renders", "Pohon_L1_motorovy_prostor.png"), (0.20, 0.0, 0.55), 1.8, (0.9, -1.0, 1.0))
counts = {n: len(cols[n].objects) for n in GROUP}
print("POHON L1 OK", counts, "celkem", sum(counts.values()))
