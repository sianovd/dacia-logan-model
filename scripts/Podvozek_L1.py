"""Level 1: chassis group of the Dacia Logan II - front axle, rear axle, brakes, steering, wheels.

Builds only the collections Predni_naprava, Zadni_naprava, Brzdy, Rizeni, Kola.
Every part is its own object with the right outline and an estimated size, split
into its main sub-parts; sizes are generic small-car estimates (no catalogue yet),
positions follow ROZHRANI.md (wheel centres, servo, power-steering pump, tank,
exhaust). Every object carries system/level/source/note and Czech "poruchy".

Run:  blender -b --factory-startup --python scripts/Podvozek_L1.py
Out:  parts/Podvozek_L1.blend, renders/Podvozek_L1.png, renders/Podvozek_L1_spodek.png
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
GROUP = ("Predni_naprava", "Zadni_naprava", "Brzdy", "Rizeni", "Kola")
S_EST = ("L1 odhad: obvykle usporadani maleho auta s McPhersonem vpredu a torzni prickou "
         "vzadu (Renault/Dacia platforma B0), rozmery bez katalogu")
S_IF = "ROZHRANI.md (pevny bod rozhrani mezi skupinami)"

R = c.WHEEL_RADIUS
FY = c.TRACK_FRONT / 2
RY = c.TRACK_REAR / 2
RX = -c.WHEELBASE
ET = 0.040                      # rim offset from the task brief (5.0-6.0Jx15 ET40)
HUB_F = FY + ET                 # wheel mounting face |y|
HUB_R = RY + ET
SIDES = ((1, "L"), (-1, "P"))   # +Y = left = driver side (LHD)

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


def put(obj, system, note="", poruchy="", source=S_EST):
    c.tag(obj, system, 1, source, note, poruchy)
    return obj


def rod(name, p1, p2, r, system, mat=None, seg=16):
    """Cylinder from point p1 to point p2."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    for v in bm.verts:
        v.co = rot @ v.co + (p1 + p2) / 2
    return c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])


def box(name, center, size, system, mat=None):
    return c.box(name, center, size, cols[system], mat or mats[system])


def cyl(name, center, r, depth, system, mat=None, axis="Y"):
    return c.cylinder(name, center, r, depth, cols[system], mat or mats[system], axis=axis)


def tube(name, pts, r, system, mat=None):
    return c.tube(name, pts, r, cols[system], mat or mats[system], smooth=False)


def ys(s, y):
    return s * y


# --- Kola -------------------------------------------------------------------------------
for x, yc, tg in ((0.0, FY, "P"), (RX, RY, "Z")):
    for s, sn in SIDES:
        n = tg + sn
        put(cyl(f"Pneu_{n}", (x, s * yc, R), R, c.TYRE_WIDTH, "Kola", mats["pneu"]), "Kola",
            "pneu 185/65 R15 jako valec (rozměr vozu)",
            "Stáří pneu (DOT na boku), praskliny boku, sjetí na hraně = geometrie.")
        put(cyl(f"Disk_kola_{n}", (x, s * (yc + 0.005), R), c.RIM_DIAMETER / 2, 0.16, "Kola", mats["disk"]),
            "Kola", "ocelovy disk 15\" jako valec",
            "Ohnutý disk: vibrace volantu v určité rychlosti.")

# --- Predni naprava -----------------------------------------------------------------------
put(box("Pomocny_ram", (-0.05, 0.0, 0.19), (0.50, 0.84, 0.06), "Predni_naprava"), "Predni_naprava",
    "pomocny ram (nosnik) pod motorem nese ramena, stabilizator a hreben",
    "Ohnutý rám po nárazu zespodu: nesedí geometrie.")
put(tube("Stabilizator", [(-0.26, 0.55, 0.22), (-0.28, 0.30, 0.22), (-0.28, -0.30, 0.22),
                          (-0.26, -0.55, 0.22)], 0.010, "Predni_naprava"), "Predni_naprava",
    "zkrutny stabilizator za pomocnym ramem", "Vydřené podušky: vrzání, klepání.")
for s, sn in SIDES:
    n = "P" + sn
    put(rod(f"Tlumic_predni_{n}", (0.0, s * 0.615, 0.35), (0.0, s * 0.585, 0.66), 0.028,
            "Predni_naprava"), "Predni_naprava", "pouzdro stojky McPherson",
        "Vyteklý tlumič: houpání, ťukání, delší brzdná dráha.")
    put(rod(f"Pistnice_predni_{n}", (0.0, s * 0.585, 0.66), (0.0, s * 0.565, 0.84), 0.011,
            "Predni_naprava"), "Predni_naprava", "pistnice")
    put(cyl(f"Pruzina_predni_{n}", (0.0, s * 0.577, 0.735), 0.075, 0.19, "Predni_naprava",
            mats["pruzina"], axis="Z"), "Predni_naprava", "pruzina jako valec",
        "Prasklý konec pružiny: klepání, auto na jedné straně níž.")
    put(rod(f"Miska_pruziny_predni_{n}", (0.0, s * 0.587, 0.63), (0.0, s * 0.586, 0.64), 0.080,
            "Predni_naprava"), "Predni_naprava", "spodni miska pruziny")
    put(rod(f"Horni_ulozeni_{n}", (0.0, s * 0.565, 0.84), (0.0, s * 0.563, 0.87), 0.065,
            "Predni_naprava", mats["pryz"]), "Predni_naprava", "horni opora s loziskem",
        "Klepání nahoře, cvakání při točení volantem.")
    put(box(f"Tehlice_{n}", (-0.01, s * 0.68, 0.30), (0.10, 0.06, 0.30), "Predni_naprava"),
        "Predni_naprava", "tehlice jako kvadr", "Ohnutá těhlice po nárazu do kola.")
    put(cyl(f"Lozisko_predni_{n}", (0.0, s * 0.715, R), 0.036, 0.037, "Predni_naprava"),
        "Predni_naprava", "lozisko kola v tehlici", "Hučení rostoucí s rychlostí.")
    put(cyl(f"Naboj_predni_{n}", (0.0, s * 0.745, R), 0.030, 0.04, "Predni_naprava"),
        "Predni_naprava", "naboj")
    put(cyl(f"Priruba_naboje_{n}", (0.0, s * (HUB_F - 0.012), R), 0.060, 0.012, "Predni_naprava"),
        "Predni_naprava", "priruba naboje")
    put(rod(f"Spodni_rameno_{n}", (0.0, s * 0.68, 0.15), (-0.05, s * 0.37, 0.19), 0.025,
            "Predni_naprava"), "Predni_naprava", "spodni rameno jako tyc",
        "Opotřebované silentbloky: klepání, ujíždění při brždění.")
    put(rod(f"Silentblok_ramene_predni_{n}", (0.13, s * 0.37, 0.19), (0.07, s * 0.37, 0.19), 0.025,
            "Predni_naprava", mats["pryz"]), "Predni_naprava", "predni silentblok ramene")
    put(rod(f"Silentblok_ramene_zadni_{n}", (-0.22, s * 0.38, 0.17), (-0.22, s * 0.38, 0.22), 0.030,
            "Predni_naprava", mats["pryz"]), "Predni_naprava", "zadni silentblok ramene")
    put(cyl(f"Kulovy_cep_{n}", (0.0, s * 0.68, 0.15), 0.022, 0.04, "Predni_naprava", axis="Z"),
        "Predni_naprava", "spodni kulovy cep", "Klepání zespodu, vůle kola.")
    put(rod(f"Tycka_stabilizatoru_{n}", (-0.20, s * 0.55, 0.17), (-0.26, s * 0.55, 0.22), 0.008,
            "Predni_naprava"), "Predni_naprava", "tycka stabilizatoru", "Drobné klepání na nerovnostech.")
    put(box(f"Poduska_stabilizatoru_{sn}", (-0.28, s * 0.25, 0.22), (0.04, 0.04, 0.04), "Predni_naprava",
            mats["pryz"]), "Predni_naprava", "pryzova poduska stabilizatoru")

    # --- front brakes
    put(cyl(f"Brzdovy_kotouc_{n}", (0.0, s * (HUB_F - 0.015), R), 0.120, 0.030, "Brzdy"), "Brzdy",
        "kotouc odhad 240 mm", "Házivý kotouč: tlukot ve volantu při brždění.")
    put(box(f"Trmen_{n}", (-0.10, s * 0.74, R + 0.06), (0.10, 0.08, 0.06), "Brzdy"), "Brzdy",
        "plovouci trmen za osou", "Zapečený třmen: kolo se hřeje, auto táhne.")
    put(box(f"Drzak_trmenu_{n}", (-0.09, s * 0.72, R + 0.055), (0.13, 0.01, 0.04), "Brzdy"), "Brzdy",
        "drzak trmenu")
    for dy, lbl in ((-0.025, "vnitrni"), (0.005, "vnejsi")):
        put(box(f"Desticka_{lbl}_{n}", (-0.095, s * (HUB_F - 0.015 + dy), R + 0.055),
                (0.11, 0.015, 0.05), "Brzdy", mats["pryz"]), "Brzdy", "desticka",
            "Sjeté destičky: pískání, skřípání.")
    put(tube(f"Brzdova_hadice_{n}", [(-0.05, s * 0.56, 0.58), (-0.08, s * 0.65, 0.45),
                                     (-0.10, s * 0.71, R + 0.08)], 0.005, "Brzdy", mats["pryz"]),
        "Brzdy", "pruzna hadice k trmenu", "Popraskaná hadice: měkký pedál.")
    put(box(f"Snimac_ABS_{n}", (-0.06, s * 0.66, 0.36), (0.02, 0.02, 0.05), "Brzdy"), "Brzdy",
        "snimac otacek kola", "Kontrolka ABS.")

    # --- steering
    put(rod(f"Spojovaci_tyc_{n}", (-0.20, s * 0.37, 0.30), (-0.18, s * 0.56, 0.31), 0.008, "Rizeni"),
        "Rizeni", "spojovaci tyc", "Vůle volantu.")
    put(rod(f"Konec_tyce_{n}", (-0.18, s * 0.56, 0.31), (-0.13, s * 0.64, 0.33), 0.012, "Rizeni"),
        "Rizeni", "koncovka tyce s kulovym cepem", "Klepání, auto bloudí.")
    put(rod(f"Manzeta_hrebene_{sn}", (-0.20, s * 0.29, 0.30), (-0.20, s * 0.37, 0.30), 0.025, "Rizeni",
            mats["pryz"]), "Rizeni", "mech hrebene", "Roztržený měch: voda do hřebenu.")
    put(box(f"Prichytka_hrebene_{sn}", (-0.20, s * 0.20, 0.27), (0.05, 0.05, 0.04), "Rizeni"), "Rizeni",
        "uchyceni hrebene")

put(rod("Hreben_rizeni", (-0.20, -0.29, 0.30), (-0.20, 0.29, 0.30), 0.025, "Rizeni"), "Rizeni",
    "skrin hrebene s hydraulickym valcem", "Únik oleje, klepání.")
put(rod("Pastorek_rizeni", (-0.20, 0.27, 0.30), (-0.24, 0.29, 0.40), 0.030, "Rizeni"), "Rizeni",
    "skrin pastorku s rozvadecem posilovace (ridic vlevo)")
put(rod("Mezihridel_rizeni", (-0.25, 0.29, 0.42), (-0.58, 0.33, 0.52), 0.010, "Rizeni"), "Rizeni",
    "mezihridel od prepazky k pastorku")
put(cyl("Kardan_rizeni_dolni", (-0.245, 0.29, 0.41), 0.02, 0.03, "Rizeni", axis="Z"), "Rizeni", "dolni kloub")
put(cyl("Kardan_rizeni_horni", (-0.57, 0.33, 0.52), 0.02, 0.03, "Rizeni", axis="X"), "Rizeni", "horni kloub")
put(cyl("Cerpadlo_posilovace", (0.30, -0.30, 0.55), 0.055, 0.10, "Rizeni"), "Rizeni",
    "hydraulicke cerpadlo posilovace na motoru", "Pískání/vytí při točení.", S_IF)
put(cyl("Nadobka_posilovace", (0.05, -0.55, 0.72), 0.045, 0.10, "Rizeni", axis="Z"), "Rizeni",
    "nadobka oleje posilovace", "Klesající hladina = únik.")
put(tube("Hadice_posilovace_tlakova", [(0.30, -0.24, 0.55), (0.10, -0.20, 0.35), (-0.15, -0.10, 0.33),
                                       (-0.18, 0.20, 0.33), (-0.22, 0.29, 0.38)], 0.008, "Rizeni",
         mats["hadice_ps"]), "Rizeni", "tlakova hadice", "Únik oleje na spoji.")
put(tube("Hadice_posilovace_vratna", [(-0.24, 0.31, 0.40), (-0.25, 0.0, 0.40), (0.0, -0.45, 0.55),
                                      (0.05, -0.55, 0.68)], 0.007, "Rizeni", mats["hadice_ps"]),
    "Rizeni", "vratna hadice")
put(tube("Hadice_posilovace_sani", [(0.05, -0.55, 0.67), (0.20, -0.40, 0.60), (0.30, -0.35, 0.55)],
         0.008, "Rizeni", mats["hadice_ps"]), "Rizeni", "sani hadice z nadobky")

# --- Zadni naprava + zadni brzdy ------------------------------------------------------------
PIV_X = -2.17
BEAM_X = -2.50
put(box("Zadni_pricka", (BEAM_X, 0.0, 0.28), (0.08, 1.16, 0.09), "Zadni_naprava"), "Zadni_naprava",
    "torzni pricka (H naprava)", "Prasklina u svaru (vzácné).")
for s, sn in SIDES:
    n = "Z" + sn
    put(rod(f"Rameno_zadni_{sn}", (PIV_X, s * 0.60, 0.33), (RX, s * 0.62, 0.30), 0.03, "Zadni_naprava"),
        "Zadni_naprava", "podelne rameno", "Ohnuté rameno po nárazu do kola.")
    put(rod(f"Silentblok_ramene_{sn}", (PIV_X, s * 0.56, 0.33), (PIV_X, s * 0.64, 0.33), 0.035,
            "Zadni_naprava", mats["pryz"]), "Zadni_naprava", "silentblok ramene", "Zadek plave.")
    put(box(f"Kronstejn_ramene_zadni_{sn}", (PIV_X, s * 0.60, 0.38), (0.09, 0.10, 0.06), "Zadni_naprava"),
        "Zadni_naprava", "kronstejn na karoserii")
    put(cyl(f"Cep_naboje_{n}", (RX, s * 0.735, R), 0.018, 0.08, "Zadni_naprava"), "Zadni_naprava",
        "cep zadniho kola")
    put(cyl(f"Pruzina_zadni_{sn}", (-2.58, s * 0.52, 0.385), 0.060, 0.23, "Zadni_naprava",
            mats["pruzina"], axis="Z"), "Zadni_naprava", "pruzina jako valec", "Prasklá pružina.")
    put(cyl(f"Miska_pruziny_zadni_{sn}", (-2.58, s * 0.52, 0.265), 0.065, 0.01, "Zadni_naprava",
            axis="Z"), "Zadni_naprava", "spodni sedlo pruziny na naprave")
    put(rod(f"Tlumic_zadni_{sn}", (-2.72, s * 0.60, 0.24), (-2.72, s * 0.58, 0.52), 0.022,
            "Zadni_naprava"), "Zadni_naprava", "zadni tlumic", "Zadek se houpe.")
    put(rod(f"Pistnice_zadni_{sn}", (-2.72, s * 0.58, 0.52), (-2.72, s * 0.57, 0.72), 0.008,
            "Zadni_naprava"), "Zadni_naprava", "pistnice")

    put(cyl(f"Brzdovy_buben_{n}", (RX, s * (HUB_R - 0.03), R), 0.115, 0.06, "Brzdy"), "Brzdy",
        "buben odhad 230 x 60", "Zarezlý buben, slabá ruční brzda.")
    put(cyl(f"Stit_brzdy_{n}", (RX, s * (HUB_R - 0.065), R), 0.115, 0.004, "Brzdy"), "Brzdy",
        "stit brzdy")
    put(cyl(f"Brzdovy_valecek_{n}", (RX, s * (HUB_R - 0.05), R + 0.08), 0.012, 0.06, "Brzdy", axis="X"),
        "Brzdy", "kolovy valecek", "Únik kapaliny, mastné čelisti.")
    for z0, lbl in ((0.04, "predni"), (-0.04, "zadni")):
        put(box(f"Celist_{lbl}_{n}", (RX + z0 * 2, s * (HUB_R - 0.04), R), (0.02, 0.04, 0.17), "Brzdy",
                mats["pryz"]), "Brzdy", "celist", "Sjeté obložení: slabá ruční.")
    put(tube(f"Brzdova_hadice_{n}", [(-2.40, s * 0.45, 0.36), (-2.46, s * 0.55, 0.32),
                                     (-2.50, s * 0.60, 0.30)], 0.005, "Brzdy", mats["pryz"]),
        "Brzdy", "zadni hadice", "Popraskaná hadice.")
    put(box(f"Snimac_ABS_{n}", (RX - 0.05, s * 0.70, R + 0.06), (0.02, 0.02, 0.04), "Brzdy"), "Brzdy",
        "snimac otacek zadniho kola", "Kontrolka ABS.")

# --- Brzdy: hydraulika a rucni brzda ----------------------------------------------------------
put(cyl("Posilovac_brzd", (-0.45, 0.36, 0.72), 0.115, 0.18, "Brzdy", axis="X"), "Brzdy",
    "podtlakovy posilovac, stred a prumer z rozhrani", "Syčení, tvrdý pedál.", S_IF)
put(rod("Hlavni_brzdovy_valec", (-0.36, 0.36, 0.72), (-0.20, 0.36, 0.72), 0.022, "Brzdy"), "Brzdy",
    "tandemovy hlavni valec", "Propadající pedál.")
put(box("Nadobka_brzdove_kapaliny", (-0.28, 0.36, 0.80), (0.10, 0.08, 0.07), "Brzdy"), "Brzdy",
    "nadobka brzdove kapaliny", "Klesající hladina = destičky nebo únik.")
put(box("ABS_jednotka", (-0.25, 0.55, 0.55), (0.12, 0.12, 0.12), "Brzdy"), "Brzdy",
    "hydraulicka jednotka ABS s ridici jednotkou", "Kontrolka ABS.")
for k, y in ((1, 0.35), (2, 0.37)):
    put(tube(f"Brzdove_potrubi_HV_ABS_{k}", [(-0.25, y, 0.71), (-0.25, 0.50, 0.60)], 0.003, "Brzdy",
             mats["potrubi"]), "Brzdy", "potrubi hlavni valec - ABS")
put(tube("Brzdove_potrubi_PL", [(-0.22, 0.58, 0.58), (-0.05, 0.58, 0.58)], 0.003, "Brzdy",
         mats["potrubi"]), "Brzdy", "potrubi k levemu prednimu")
put(tube("Brzdove_potrubi_PP", [(-0.26, 0.52, 0.52), (-0.35, 0.0, 0.50), (-0.25, -0.56, 0.58),
                                (-0.05, -0.56, 0.58)], 0.003, "Brzdy", mats["potrubi"]), "Brzdy",
    "potrubi k pravemu prednimu")
for sn, s in (("L", 1), ("P", -1)):
    put(tube(f"Brzdove_potrubi_Z{sn}", [(-0.28, 0.54, 0.52), (-0.50, 0.48, 0.20), (-2.30, 0.48, 0.22),
                                        (-2.40, s * 0.45, 0.36)], 0.003, "Brzdy", mats["potrubi"]),
        "Brzdy", "potrubi dozadu pod podlahou", "Koroze potrubí pod podlahou.")
put(tube("Lanko_rucni_brzdy_primarni", [(-1.30, 0.0, 0.30), (-1.35, 0.10, 0.20), (-1.55, 0.10, 0.19)],
         0.004, "Brzdy", mats["lanko"]), "Brzdy", "lanko/tahlo od paky k vyrovnavaci")
put(box("Vyrovnavac_rucni_brzdy", (-1.56, 0.10, 0.19), (0.03, 0.08, 0.02), "Brzdy"), "Brzdy",
    "vyrovnavac se serizovaci matici")
for sn, s in (("L", 1), ("P", -1)):
    put(tube(f"Lanko_rucni_brzdy_{sn}", [(-1.58, 0.10 + s * 0.03, 0.19), (-1.68, s * 0.45, 0.20),
                                         (-2.10, s * 0.56, 0.25), (RX - 0.05, s * 0.69, R - 0.08)],
             0.004, "Brzdy", mats["lanko"]), "Brzdy", "zadni lanko ruc. brzdy", "Zarezlé lanko.")

for o in list(bpy.data.objects):
    if o.name.startswith("_"):
        bpy.data.objects.remove(o)
c.save(os.path.join(ROOT, "parts", "Podvozek_L1.blend"))
counts = {n: len(cols[n].objects) for n in GROUP}
print("Podvozek L1 OK", counts, "celkem", sum(counts.values()))
c.preview(os.path.join(ROOT, "renders", "Podvozek_L1.png"))
c.preview(os.path.join(ROOT, "renders", "Podvozek_L1_spodek.png"), view=(0.6, -1.0, -0.6))
