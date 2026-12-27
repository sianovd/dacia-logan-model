"""Level 2: powertrain group of the Dacia Logan II 1.2 16V (D4F 732/734, factory LPG),
refined against references (reference/Pohon.csv, stav/Pohon.md "Zdroje").

Same collections and object names as Pohon_L1.py; parts a reference fixes carry level=2 and
name it in `source`, the rest stay level 1. The stalling suspects (ignition, crank sensor,
throttle body, MAP, temperature sensors, lambdas, injectors, fuel pump and relays, ECU, earth
straps, LPG reducer/solenoid/filter/ECU) are drawn with their connectors and harness branches,
each with `poruchy` (symptom -> what can be checked at home) and `note` (how to reach it).

Run:  blender -b --factory-startup --python scripts/Pohon_L2.py
Out:  parts/Pohon_L2.blend, renders/Pohon_L2*.png

Layout: transverse D4F (SOHC, 16 valves, one camshaft driven by the timing belt), crankshaft
axis X=0.22, Z=0.40 (ROZHRANI.md); timing belt at the right end (-Y), flywheel, clutch and JH3
gearbox at the left (+Y); intake manifold faces the radiator (+X), exhaust manifold faces the
firewall (-X) - derived from the renaultbook procedures quoted in stav/Pohon.md. Cylinder 1 is
at the flywheel end (Renault numbering).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
ODHAD = "odhad (L1, obrys a poloha podle bezneho usporadani D4F napric)"

# --- sources (what each says: stav/Pohon.md, section "Zdroje") -----------------
RB = "https://www.renaultbook.ru/en/Logan/2/"
RB_COIL = RB + "power/electrics/snyatie-i-ustanovka-katushki-zazhiganiya-dvigatelya-d4f-1-2-l"
RB_PLUGS = RB + "power/electrics/snyatie-i-ustanovka-svechey-zazhiganiya-dvigatel-d4f-1-2-l"
RB_STARTER = RB + "power/electrics/snyatie-i-ustanovka-startera-dvigatel-d4f-1-2-l"
RB_COMP = RB + "power/fuel/komponenty-sistemy-upravleniya-dvigatelem-d4f-1-2-l"
RB_FUEL = RB + "power/fuel/sistema-pitaniya-dvigatelya-d4f-1-2-l"
RB_ECU = RB + "power/fuel/blok-upravleniya-dvigatelem"
RB_CKP = RB + "power/fuel/datchik-polozheniya-kolenchatogo-vala"
RB_CTS = RB + "power/fuel/datchik-temperatury-ohlazhdayuschey-zhidkosti"
RB_KNOCK = RB + "power/fuel/datchik-detonacii"
RB_EVAP = RB + "power/fuel/sistema-ulavlivaniya-parov-topliva"
RB_TANK = RB + "power/fuel/toplivnyy-bak-i-toplivoprovody"
RB_AIRBOX = RB + "power/exhaust/blok-vozdushnogo-filtra-dvigatel-d4f-1-2-l"
RB_THROTTLE = RB + "power/exhaust/drosselnaya-zaslonka"
RB_INTAKE = RB + "power/exhaust/vpusknoy-kollektor"
RB_EXHMAN = RB + "power/exhaust/vypusknoy-kollektor-dvigatelya-d4f-1-2-l"
RB_EXH = RB + "power/exhaust/vyhlopnoy-truboprovod"
RB_THERMO = RB + "power/cooling/snyatie-i-ustanovka-termostata"
RB_GND = RB + "electrics/device/perechen-soedineniy-s-massoy"
RB_ENGINE = RB + "power/petrol-1-2/obschie-svedeniya-o-benzinovom-dvigatele-1-2-l"
FUSE = "https://fuseandrelay.com/?p=2606"
AD = "https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608"
AD_LPG = "https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-lpg-17987"
PIERBURG = ("https://www.winparts.co.uk/engine-parts-accessories/valves-regulators/throttle-body/c1186/"
            "throttle-body-7-03703-00-0-pierburg/p270697.html")
NISSENS = "https://spareto.com/products/nissens-radiator-engine-cooling/637627"
BATT = "https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf"
LANDI = "https://www.automarket.ro/stiri/oficial-dacia-logan-12-16v-cu-gpl-costa-8300-de-euro-in-romania-38046.html"
OSCARO = "https://tutoriels.oscaro.com/Guide/Changing+the+ignition+coil+and+harness+on+Renault+Twingo+1/4425?lang=fr"
MR = "https://www.motorreviewer.com/engine.php?engine_id=47"
LR_HB = "https://lpgtech.ua/assets/uploads/files/42296-Instruktsiya-po-oborudovaniyu-propan-3,4-tsilindra.pdf"
LARGUS_GPL = "https://www.largus.fr/actualite-automobile/prix-de-la-gamme-dacia-gpl-10218397.html"
POLOHA = "; presna poloha odhad"

c.reset_scene()
GROUP = c.GROUPS["Pohon"]
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
mat_hose = c.material("Hadice_pryz", (0.05, 0.05, 0.06, 1.0), roughness=0.8)
mat_rubber = c.material("Pryz", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mat_wire = c.material("Kabel_VN", (0.15, 0.15, 0.15, 1.0))
mat_metal = c.material("Kov", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
mat_conn = c.material("Konektor", (0.90, 0.20, 0.60, 1.0))      # magenta: every connector stands out
mat_harness = c.material("Svazek", (0.02, 0.02, 0.02, 1.0), roughness=0.7)
mat_ground = c.material("Kostra", (0.20, 0.75, 0.20, 1.0))       # green: earth straps and earth points
mat_copper = c.material("Med", (0.85, 0.45, 0.20, 1.0), metallic=0.8, roughness=0.3)

CX, CZ = 0.22, 0.40                    # crankshaft axis (interface, unchanged)
BLOCK_Y = (-0.215, 0.10)               # block length estimate
BORE = 0.069                           # auto-data: bore 69 mm, stroke 76.8 mm
PITCH = 0.0755                         # cylinder pitch estimate
YC = sum(BLOCK_Y) / 2
CYL_Y = [YC + PITCH * k for k in (1.5, 0.5, -0.5, -1.5)]   # cylinder 1 at the flywheel end (+Y), OSCARO
DECK_Z = 0.59
HEAD_TOP = 0.69
COVER_TOP = 0.74
AIRBOX_Z = (0.76, 0.86)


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


def rod(name, system, a, b, r, **kw):
    """Straight cylinder between two points (for parts that sit at an angle)."""
    return tube(name, system, [a, b], r, smooth=False, **kw)


def conn(name, centre, size=(0.025, 0.02, 0.02), source=ODHAD, note="", poruchy="", level=1, system="Rizeni_motoru"):
    return box(name, system, [p - s / 2 for p, s in zip(centre, size)], [p + s / 2 for p, s in zip(centre, size)],
               source=source, note=note, poruchy=poruchy, mat=mat_conn, level=level)


def branch(name, a, b, r=0.004, system="Rizeni_motoru", note="vetev svazku ke konektoru", poruchy="", level=1,
           source=ODHAD):
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(a[2], b[2]) + 0.01)
    return tube(name, system, [a, mid, b], r, mat=mat_harness, note=note, poruchy=poruchy, level=level,
                source=source)


CONN_PORUCHY = ("Zkorodované nebo uvolněné kontakty, vlhkost: přerušovaný signál, motor škube nebo zhasne, "
                "kontrolka. Zkontrolovat: rozpojit, prohlédnout piny (zelený povlak, ohnutý pin, voda), "
                "zda drží západka; vyčistit sprejem na kontakty, zacvaknout až slyšitelně.")

# =============================================================================
# MOTOR
# =============================================================================
S = "Motor"
box("Blok_valcu", S, (CX - 0.105, BLOCK_Y[0], CZ - 0.06), (CX + 0.105, BLOCK_Y[1], DECK_Z),
    source=f"{MR} (litinovy blok, SOHC 16V); {AD} (vrtani 69, zdvih 76.8); rozmery bloku odhad", level=1,
    note="litinovy blok D4F, 4 valce v rade, napric; valec 1 u setrvacniku (vlevo, +Y). Stitek motoru je na bloku "
         "pod sacim potrubim (renaultbook).",
    poruchy="Netěsné těsnění pod hlavou: úbytek chladicí kapaliny bez stopy, bílý dým, olej v kapalině "
            "(majonéza pod víčkem). Spotřeba oleje „po litrech“ je spíš kroužky a těsnění dříků ventilů (modrý dým "
            "po startu a při ubrání plynu) nebo odvětrání klikové skříně.", bevel=0.008)
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Valec_{i}", S, (CX, y, 0.53), BORE / 2, 0.12, "Z", mat=mat_metal, level=2,
        source=f"vrtani 69 mm: {AD}; roztec valcu odhad",
        note=f"vrtani valce {i} (skryte v bloku); valec 1 je u setrvacniku ({OSCARO})",
        poruchy="Opotřebené pístní kroužky: spotřeba oleje, modrý dým, nízká komprese. Kontrola: měření "
                "komprese (všechny válce podobně, rozdíl do ~10 %), olejové usazeniny na svíčce tohoto válce.")
box("Hlava_valcu", S, (CX - 0.10, BLOCK_Y[0] + 0.005, DECK_Z), (CX + 0.10, BLOCK_Y[1] - 0.005, HEAD_TOP),
    source=MR, note="hlinikova hlava 16V s jednim vackovym hridelem (SOHC) a vahadly; bez hydraulickych zdvihatek "
                    "- vule ventilu se serizuje rucne (mechanismus neovereny)",
    poruchy="Málo vůle ventilů (častější na LPG, sedla se opotřebí): ventil nedosedá, propálí se, nízká komprese, "
            "vynechávání hlavně za studena. Kontrola: komprese, seřízení vůle podle dílenské příručky. Prasklý "
            "řemen rozvodů ohne ventily (kolizní motor).", bevel=0.008)
box("Kryt_vahadel", S, (CX - 0.09, BLOCK_Y[0] + 0.01, HEAD_TOP), (CX + 0.09, BLOCK_Y[1] - 0.01, COVER_TOP),
    source=RB_AIRBOX, note="viko hlavy (kryt vahadel); na nem sedi skrin vzduchoveho filtru (pri demontazi se z vika "
                           "vypaci, renaultbook); svicky ve studnich uprostred",
    poruchy="Prosakující těsnění víka: olej stéká do studní svíček, koncovky VN kabelů v oleji = přeskakování jiskry, "
            "škubání, horší za vlhka. Kontrola: po sundání filtru vytáhnout koncovky, zda nejsou mastné.",
    bevel=0.012, level=2)
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Studna_svicky_{i}", S, (CX, y, COVER_TOP - 0.004), 0.016, 0.01, "Z", mat=mat_rubber,
        note=f"studna svicky valce {i} (valec 1 u setrvacniku)",
        poruchy="Voda nebo olej ve studni: vynechávání tohoto válce, kontrolka motoru, typicky po dešti, myčce, "
                "jízdě sněhem. Kontrola: vytáhnout koncovku, posvítit do studny, vysušit stlačeným vzduchem.")
box("Plnici_hrdlo_oleje", S, (CX + 0.04, -0.17, COVER_TOP - 0.01), (CX + 0.08, -0.13, COVER_TOP + 0.03),
    source=RB_INTAKE, note="plnici hrdlo oleje drzene sroubem (pri demontazi saciho potrubi se sundava, renaultbook)"
                           + POLOHA, mat=mats["Zapalovani"],
    poruchy="Chybí víčko nebo těsnění: olej stříká po motoru, falešný vzduch, kolísavé otáčky.")
tube("Odvetrani_klikove_skrine", S, [(CX + 0.02, 0.08, COVER_TOP), (CX + 0.04, 0.09, 0.75), (CX + 0.08, 0.05, AIRBOX_Z[0])],
     0.008, mat=mat_hose, source=RB_COIL, level=2,
     note="hadice odvetrani klikove skrine (olejove pary) z vika do skrine filtru; u civky ji je treba odsunout "
          "(renaultbook)" + POLOHA,
     poruchy="Ucpané nebo prasklé odvětrání: přetlak v klikové skříni tlačí olej ven a do sání (spotřeba oleje, "
             "zaolejovaný filtr), prasklá hadice = falešný vzduch, kolísavé otáčky. Kontrola: hadice pružná, bez "
             "trhlin, uvnitř bez kalu a ledu (v mrazu může zamrznout).")
box("Olejova_vana", S, (CX - 0.085, BLOCK_Y[0] + 0.015, 0.26), (CX + 0.09, BLOCK_Y[1] - 0.02, CZ - 0.06),
    note="olejova vana; pod ni ochranny kryt motoru (sundava se pro vyfukove svody a termostat, renaultbook)",
    poruchy="Únik oleje u vany nebo výpustného šroubu.", bevel=0.006)
cyl("Vypustny_sroub", S, (CX + 0.03, -0.06, 0.255), 0.009, 0.012, "Z", mat=mat_metal, note="vypustny sroub oleje" + POLOHA)
box("Kryt_rozvodu", S, (CX - 0.11, BLOCK_Y[0] - 0.035, CZ - 0.07), (CX + 0.11, BLOCK_Y[0], HEAD_TOP + 0.02),
    source=MR, note="kryt rozvodoveho remene vpravo; remen pohani jeden vackovy hridel a vodni cerpadlo",
    poruchy="Pod krytem řemen rozvodů: přeskočený zub = motor nejde, chcípe nebo nemá výkon, nezvyklý zvuk; "
            "prasklý = ohnuté ventily (kolizní motor). Výměna podle km i stáří (Dacia). Kontrola: datum poslední "
            "výměny v servisní knížce.", bevel=0.01)
cyl("Vodni_cerpadlo", "Chlazeni", (CX - 0.05, BLOCK_Y[0] - 0.02, CZ + 0.10), 0.04, 0.025, "Y",
    note="vodni cerpadlo pod krytem rozvodu" + POLOHA,
    poruchy="Netěsnost nebo vůle ložiska; zadřené čerpadlo strhne řemen rozvodů.")
cyl("Remenice_klikoveho_hridele", S, (CX, BLOCK_Y[0] - 0.05, CZ), 0.06, 0.02, "Y", mat=mat_metal,
    note="remenice klikoveho hridele (remen prislusenstvi)", poruchy="Rozvrstvená pryž tlumiče: hluk, vibrace.")
cyl("Setrvacnik", S, (CX, 0.115, CZ), 0.14, 0.02, "Y", mat=mat_metal,
    note="setrvacnik ve zvonu spojky; jeho zuby cte snimac otacek (PMH)",
    poruchy="Poškozené zuby nebo zmagnetované piliny u snímače: chybný signál otáček, chcípání.")
tube("Remen_prislusenstvi", S, [(CX, -0.27, CZ - 0.06), (0.43, -0.27, 0.40), (0.30, -0.27, 0.60),
                                (CX - 0.06, -0.27, CZ), (CX, -0.27, CZ - 0.06)], 0.005, mat=mat_hose,
     note="poly-V remen kliky -> alternator a cerpadlo posilovace (cerpadlo = Podvozek)",
     poruchy="Pískání za mokra nebo v mrazu (prokluzuje), prasklý řemen = nedobíjí a těžké řízení.")
cyl("Olejovy_filtr", S, (CX + 0.145, -0.08, 0.45), 0.038, 0.08, "X", mat=mats["Elektrika"],
    note="olejovy filtr na predni strane bloku" + POLOHA, poruchy="Netěsnost kroužku po výměně.")
tube("Merka_oleje", S, [(CX + 0.11, -0.13, 0.40), (CX + 0.13, -0.13, 0.62), (CX + 0.16, -0.15, 0.72),
                        (CX + 0.23, -0.16, 0.765)], 0.005,
     source=RB_KNOCK, level=2,
     note="vodici trubka merky vpredu, prichycena k sacimu potrubi; pres ni se jde ke snimaci klepani (renaultbook)"
          + POLOHA,
     poruchy="Olej kontrolovat při každém tankování: auto ho pálí (D4F normálně do 0,5 l / 10 000 km). Mezi "
             "ryskami min a max je asi 1 l.")
cyl("Merka_oleje_rukojet", S, (CX + 0.235, -0.16, 0.775), 0.014, 0.02, "Z", mat=mats["Zapalovani"], note="zluta rukojet merky")
box("Stitek_motoru", S, (CX + 0.105, 0.0, 0.47), (CX + 0.108, 0.05, 0.49), mat=mat_metal, source=RB_ENGINE, level=2,
    note="stitek motoru na bloku pod sacim potrubim: typ (D4F 732/734), pismeno B = LPG (renaultbook)" + POLOHA)
box("Ulozeni_motoru_prave", S, (CX - 0.01, -0.36, 0.62), (CX + 0.07, -0.28, 0.68), mat=mat_rubber,
    note="prave ulozeni (drzak na hlave u rozvodu, renaultbook 'cylinder head mounting support')" + POLOHA,
    poruchy="Vytlučený silentblok: rány při rozjezdu a řazení, motor se víc kýve a namáhá kabeláž a konektory.")
box("Ulozeni_prevodovky_leve", S, (0.11, 0.42, 0.54), (0.19, 0.50, 0.60), mat=mat_rubber,
    note="leve ulozeni na prevodovce" + POLOHA, poruchy="Vytlučený silentblok: rány při řazení.")
tube("Tahlo_motoru_zadni", S, [(0.12, 0.08, 0.28), (-0.14, 0.08, 0.22)], 0.015, smooth=False, mat=mat_rubber,
     note="zadni reakcni tahlo motor -> pomocny ram" + POLOHA,
     poruchy="Vytlučené pouzdro: ťukání při rozjezdu, motor se víc kýve (namáhá kabely, uzemnění).")

# =============================================================================
# CHLAZENI
# =============================================================================
S = "Chlazeni"
box("Chladic", S, (0.672, -0.255, 0.271), (0.688, 0.255, 0.669), level=2,
    source=f"jadro 510 x 398 x 16 mm, hrdla 35 mm: {NISSENS} (Logan II 1.2 od 10.2012)",
    note="hlinikove jadro chladice; prijezd: predni naraznik",
    poruchy="Ucpané lamely (hmyz, sníh, bláto), prasklá plastová komora: přehřívání.")
box("Chladic_komora_leva", S, (0.665, 0.255, 0.26), (0.695, 0.29, 0.68), mat=mat_rubber, note="plastova komora vlevo")
box("Chladic_komora_prava", S, (0.665, -0.29, 0.26), (0.695, -0.255, 0.68), mat=mat_rubber, note="plastova komora vpravo")
cyl("Ventilator", S, (0.63, 0.0, 0.47), 0.16, 0.04, "X", note="elektricky ventilator za chladicem (pojistka Ef12 40 A)",
    poruchy="Nespíná (relé, pojistka, snímač teploty): přehřívání v koloně.")
box("Ventilator_kryt", S, (0.645, -0.25, 0.28), (0.665, 0.25, 0.66), mat=mat_rubber, note="difuzor ventilatoru")
box("Vodni_komora_termostat", S, (0.19, 0.10, 0.565), (0.29, 0.15, 0.615), source=RB_THERMO,
    note="vodni komora s termostatem; termostat je ve vodni komore (renaultbook), strana a poloha odhad; pristup: "
         "spodni kryt motoru, skrin filtru, vypustit kapalinu",
    poruchy="Termostat zaseknutý otevřený: motor se v zimě nezahřeje, ECU drží bohatou směs a LPG reduktor dostává "
            "studenou vodu = může zamrzat a auto na LPG škube. Kontrola: ručička teploty po 10 km jízdy v zimě "
            "nedosáhne středu, horní hadice chladiče je teplá hned od začátku.")
box("Expanzni_nadrzka", S, (0.38, -0.60, 0.55), (0.52, -0.44, 0.72), note="expanzni nadrzka vpravo vpredu" + POLOHA,
    poruchy="Prasklá nádržka nebo vadné víčko: úbytek kapaliny, vzduch v systému (studené topení, studený reduktor LPG).")
cyl("Vicko_expanzni_nadrzky", S, (0.45, -0.52, 0.73), 0.025, 0.02, "Z", mat=mat_rubber, note="vicko (netocit na teplem motoru)")
tube("Hadice_horni", S, [(0.29, 0.13, 0.59), (0.38, 0.20, 0.56), (0.55, 0.24, 0.60), (0.665, 0.24, 0.62)], 0.0175,
     mat=mat_hose, note="horni hadice: vodni komora -> chladic (hrdlo 35 mm podle Nissens)",
     poruchy="Prasklá hadice nebo povolená spona: únik kapaliny, pára zpod kapoty.")
tube("Hadice_dolni", S, [(0.665, -0.24, 0.30), (0.45, -0.24, 0.30), (0.25, -0.22, 0.32), (0.10, -0.20, 0.40)], 0.0175,
     mat=mat_hose, note="dolni hadice: chladic -> vstup cerpadla vzadu vpravo (trasa odhad)",
     poruchy="Prasklá hadice: únik kapaliny.")
tube("Hadice_expanzni", S, [(0.45, -0.44, 0.56), (0.45, -0.30, 0.42), (0.45, -0.24, 0.31)], 0.006, mat=mat_hose,
     note="hadice z expanzni nadrzky do dolni hadice (trasa odhad)")
tube("Hadice_topeni_privod", S, [(0.19, 0.14, 0.60), (0.0, 0.12, 0.66), (-0.30, 0.0, 0.62), (-0.58, -0.05, 0.60)],
     0.009, mat=mat_hose, note="hadice k vymeniku topeni; z ni odbocka k reduktoru LPG",
     poruchy="Netěsnost: úbytek kapaliny, sladký pach v kabině, zamlžená okna.")
tube("Hadice_topeni_odvod", S, [(0.19, 0.11, 0.58), (0.0, 0.08, 0.64), (-0.30, -0.06, 0.60), (-0.58, -0.10, 0.58)],
     0.009, mat=mat_hose, note="hadice z vymeniku topeni zpet do motoru; z ni zpatecka od reduktoru LPG")

# =============================================================================
# PALIVO A SANI
# =============================================================================
S = "Palivo_Sani"
box("Vzduchovy_filtr_skrin", S, (0.10, -0.22, AIRBOX_Z[0]), (0.42, 0.06, AIRBOX_Z[1]), source=RB_AIRBOX, level=2,
    note="skrin vzduchoveho filtru sedi na viku hlavy (vypaci se z vika, pak se tlaci doprava, aby se uvolnila ze "
         "skrtici klapky; renaultbook). Pod ni: civka, svicky, snimac PMH, startér, klapka. Vlozka pod vikem "
         "drzenym srouby; rozmer skrine odhad",
    poruchy="Mokrá nebo sněhem ucpaná vložka: motor se dusí, ztráta výkonu, kontrolka (tlak v sání mimo). "
            "Kontrola: povolit šrouby víka, vytáhnout vložku - suchá, bez sněhu a ledu, ne černá.", bevel=0.01)
box("Vzduchovy_filtr_vlozka", S, (0.14, -0.20, AIRBOX_Z[0] + 0.03), (0.38, 0.04, AIRBOX_Z[0] + 0.07), mat=mat_rubber,
    note="vlozka filtru (vymena po 15 000 km)", poruchy="Zanesená: menší výkon; navlhlá sněhem: dusí motor.")
tube("Vzduchovy_filtr_vystup", S, [(0.38, 0.05, AIRBOX_Z[0]), (0.43, 0.165, 0.72), (0.43, 0.165, 0.62), (0.43, 0.13, 0.60)],
     0.028, mat=mat_hose, source=RB_AIRBOX, level=1,
     note="vystup ze skrine na skrtici klapku, sepnuty sponou (renaultbook); tvar odhad",
     poruchy="Povolená spona nebo prasklá pryž: falešný vzduch za filtrem.")
tube("Sani_snorchl", S, [(0.42, -0.10, 0.81), (0.58, -0.11, 0.80), (0.72, -0.12, 0.76)], 0.03, mat=mat_hose,
     source=RB_AIRBOX, level=2,
     note="nasavaci 'breather' ze skrine filtru do predniho panelu (renaultbook); vzduch se tedy bere zpredu "
          "za maskou nad chladicem - pri jizde snehem sem jde snih" + POLOHA,
     poruchy="Nasátý sníh: při jízdě sněhem může sníh ucpat a provlhčit vložku = auto ztratí "
             "výkon, po odstátí se zotaví. Kontrola: hned po příhodě otevřít skříň filtru, hledat sníh, vodu, led.")
box("Sani_vstup_mrizka", S, (0.71, -0.16, 0.74), (0.73, -0.08, 0.78), mat=mat_rubber, source=RB_AIRBOX,
    note="vstup nasavani v prednim panelu" + POLOHA)
box("Sani_plenum", S, (0.40, -0.20, 0.50), (0.47, 0.06, 0.66), source=RB_INTAKE, level=2,
    note="plastove saci potrubi vpredu (k chladici): sroubovane k hlave i k viku hlavy, nese MAP a snimac teploty "
         "vzduchu, lisu paliva, merku a VN kabely (renaultbook). Strana odvozena: snimac klepani vpredu za merkou, "
         "vyfukove svody vzadu u posilovace brzd",
    poruchy="Netěsné těsnění sání nebo prasklé potrubí: falešný vzduch, kolísavé volnoběžné otáčky, chcípání při "
            "ubrání plynu. Kontrola: za běhu poslouchat syčení.", bevel=0.01)
for i, y in enumerate(CYL_Y, 1):
    tube(f"Sani_rameno_{i}", S, [(0.44, y, 0.55), (0.40, y, 0.665), (0.34, y, 0.645), (0.322, y, 0.625)], 0.017,
         note=f"saci rameno valce {i}; je v nem plynova tryska LPG a vstrikovac benzinu")
tube("Palivova_lista", S, [(0.355, -0.20, 0.685), (0.355, 0.08, 0.685)], 0.009, smooth=False, mat=mat_metal,
     source=RB_FUEL, level=2,
     note="palivova lista na sacim potrubi; tlak 3,5 bar za behu, prutok 80-120 l/h (renaultbook); pristup: "
          "skrin filtru, saci potrubi",
     poruchy="Nízký tlak (slabé čerpadlo, ucpaný filtr): motor nemá výkon pod zátěží a do kopce, na benzín cuká. "
             "Kontrola: v servisu tlakoměr na přívod - má být 3,5 bar a stálý.")
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Vstrikovac_{i}", S, (0.35, y, 0.665), 0.008, 0.05, "Z", source=RB_FUEL, level=2,
        note=f"vstrikovac benzinu valce {i}, drzeny sponou v liste; pri demontazi vzdy nove krouzky a spony "
             "(renaultbook). Nezkouset primo 12 V.",
        poruchy="Ucpaný nebo netěsný vstřikovač: vynechávání jednoho válce na benzín (na LPG může jet dobře). "
                "Kontrola: za volnoběhu stetoskopem/šroubovákem na tělo - pravidelné cvakání u všech čtyř.")
# 50 l: two boxes stacked (main body + raised part under the seat), 1 mm overlap.
box("Palivova_nadrz", S, (-2.42, -0.25, 0.215), (-1.78, 0.47, 0.315), source=f"objem 50 l: {AD}; tvar odhad",
    level=2, note="ocelova/plastova nadrz pod zadni lavici; demontaz ve dvou, pres prave zadni kolo (renaultbook)",
    poruchy="Rez nebo netěsnost. Nečistoty na dně: ucpávají sítko čerpadla.", bevel=0.02)
box("Palivova_nadrz_kopule", S, (-2.30, -0.10, 0.314), (-1.90, 0.40, 0.334), source=f"objem 50 l: {AD}; tvar odhad",
    level=2, note="horni cast nadrze s modulem cerpadla", bevel=0.02)
cyl("Palivove_cerpadlo_modul", S, (-2.05, 0.15, 0.355), 0.06, 0.05, "Z", source=RB_TANK, level=2,
    note="modul cerpadla s plovakem; pristup z kabiny: sundat sedak zadni lavice, odhrnout koberec, servisni "
         "otvor (renaultbook)" + POLOHA,
    poruchy="Slábnoucí čerpadlo nebo ucpané sítko: na benzín nemá výkon pod zátěží, cuká do kopce, chcípá; na LPG "
            "jede (benzín se při LPG nepotřebuje). Kontrola: po otočení klíčem má 1-2 s bzučet; konektor na "
            "modulu (koroze); pojistka a relé Er3 v motorové skříni pojistek.")
box("Poklop_cerpadla", S, (-2.13, 0.07, 0.38), (-1.97, 0.23, 0.385), mat=mat_metal, source=RB_TANK,
    note="servisni poklop v podlaze pod sedakem")
cyl("Palivovy_filtr", S, (-1.60, -0.45, 0.22), 0.03, 0.12, "X", note="palivovy filtr ve vedeni pod podlahou (poloha odhad; "
    "u nekterych verzi je jen v modulu)", poruchy="Ucpaný filtr: ztráta výkonu na benzín pod zátěží.")
tube("Palivove_vedeni", S, [(-2.05, 0.15, 0.38), (-1.76, -0.45, 0.23), (-0.55, -0.45, 0.22),
                            (-0.10, -0.32, 0.70), (0.36, -0.30, 0.70), (0.355, -0.21, 0.685)], 0.004, mat=mat_metal,
     source=RB_FUEL, note="privod paliva k liste (renaultbook uvadi jen privod, zpatecku ne); trasa odhad",
     poruchy="Přiskřípnuté, prorezlé nebo netěsné rychlospojky: ztráta tlaku, zápach benzínu.")
tube("Plnici_trubka_benzin", S, [(-2.36, -0.22, 0.29), (-2.70, -0.60, 0.50), (-2.95, -0.82, 0.78)], 0.02,
     source=RB_TANK, level=2, note="plnici trubka vpravo (demontaz pres prave zadni kolo, renaultbook)")
cyl("Plnici_hrdlo_benzin", S, (-2.95, -0.84, 0.78), 0.025, 0.04, "Y", source=RB_TANK, note="hrdlo pod vickem vpravo vzadu")
cyl("Absorber_par", S, (0.55, -0.66, 0.45), 0.05, 0.18, "Z", source=RB_EVAP, level=2,
    note="nadobka s aktivnim uhlim za pravym prednim blatnikem (demontaz: sundat pravy predni blatnik, renaultbook)"
         + POLOHA, poruchy="Nasáklá benzínem (přeplňování nádrže): zápach, bohatá směs.")
cyl("Ventil_odvetrani_absorberu", S, (0.47, -0.18, 0.69), 0.015, 0.04, "X", source=RB_EVAP,
    note="elektromagneticky ventil odvetrani absorberu (spina ECU), hadice do sani" + POLOHA,
    poruchy="Zaseknutý otevřený: bohatá směs, těžký start po tankování, kolísavý volnoběh.")
tube("Hadice_odvetrani_nadrze", S, [(-2.10, -0.20, 0.33), (-1.0, -0.42, 0.24), (0.40, -0.62, 0.30), (0.55, -0.66, 0.36)],
     0.004, mat=mat_hose, note="vedeni par z nadrze do absorberu (trasa odhad)")
tube("Hadice_purge", S, [(0.55, -0.66, 0.54), (0.50, -0.40, 0.66), (0.47, -0.20, 0.69), (0.46, -0.15, 0.66)], 0.004,
     mat=mat_hose, source=RB_INTAKE, note="absorber -> ventil -> saci potrubi (renaultbook: 'gasoline vapor "
     "ventilation pipe' na sani)")
tube("Hadice_podtlak_posilovac", S, [(0.44, 0.05, 0.665), (0.30, 0.20, 0.72), (0.0, 0.30, 0.74), (-0.20, 0.33, 0.75),
                                     (-0.33, 0.30, 0.76)], 0.007, mat=mat_hose, source=RB_EXHMAN,
     note="podtlak ze sani do posilovace brzd (Podvozek); vede kolem vyfukovych svodu (renaultbook)",
     poruchy="Prasklá hadice: tvrdý brzdový pedál a falešný vzduch = vysoké/kolísavé otáčky, chcípání.")

# =============================================================================
# LPG (factory Landi Renzo; component rules from the Landi Renzo OMEGAS handbook)
# =============================================================================
S = "LPG"
bpy.ops.mesh.primitive_torus_add(major_radius=0.195, minor_radius=0.105, location=(-3.20, 0.0, 0.36),
                                 major_segments=48, minor_segments=16)
t = bpy.context.active_object
t.name = "LPG_nadrz"
c.link(t, cols[S])
t.data.materials.append(mats[S])
put(t, S, f"32 l (uzitny objem): {AD_LPG}; v miste rezervy: {LARGUS_GPL}, ROZHRANI.md; rozmer odhad",
    "toroidni ocelova nadrz v jamce rezervy; geometricky ~42 l, plni se do 80 % = ~34 l",
    "Koroze (Logan I měl svolávací akci), netěsnost. Kontrola: zápach plynu u kufru.", None, 2)
box("LPG_multiventil", S, (-3.13, -0.04, 0.44), (-3.05, 0.04, 0.48), mat=mat_metal, source=LR_HB,
    note="multiventil na nadrzi: plneni, odber, ukazatel hladiny, pojistny ventil, elektromagnet odberu (Landi "
         "Renzo prirucka uvadi dva elektromagnety: v nadrzi a u reduktoru); pristup: kufr, podlaha, kryt" + POLOHA,
    poruchy="Vadná cívka elektromagnetu nebo konektor (vlhko v jamce rezervy, sníh, voda): plyn neteče, auto na "
            "LPG škube, přepne na benzín. Kontrola: konektor na multiventilu suchý; v jamce není voda; ukazatel "
            "hladiny ukazuje.")
box("LPG_kryt_multiventilu", S, (-3.15, -0.06, 0.43), (-3.03, 0.06, 0.50), mat=mat_rubber,
    note="plynotesny kryt multiventilu s odvetranim pod vuz")
tube("LPG_odvetrani_krytu", S, [(-3.09, 0.06, 0.45), (-3.05, 0.10, 0.30), (-3.05, 0.10, 0.20)], 0.012, mat=mat_hose,
     note="odvetraci hadice krytu pod podlahu")
tube("LPG_plnici_vedeni", S, [(-3.09, -0.06, 0.45), (-2.95, -0.50, 0.45), (-2.95, -0.80, 0.72)], 0.004, mat=mat_copper,
     note="plnici vedeni od hrdla k multiventilu (trasa odhad)")
cyl("LPG_plnici_hrdlo", S, (-2.95, -0.84, 0.72), 0.018, 0.04, "Y", mat=mat_metal,
    note="plnici hrdlo LPG; predpoklad: pod klapkou paliva vedle benzinoveho hrdla (neovereno)")
tube("LPG_vedeni", S, [(-3.09, 0.0, 0.44), (-2.80, -0.50, 0.24), (-0.55, -0.50, 0.24), (-0.30, -0.50, 0.45),
                       (-0.22, -0.48, 0.52)], 0.004, mat=mat_copper, note="vedeni kapalneho plynu pod podlahou vpravo "
     "do motoroveho prostoru (trasa odhad)", poruchy="Promáčknuté nebo zkorodované vedení: málo plynu, škubání.")
box("LPG_elektromagneticky_ventil", S, (-0.26, -0.51, 0.50), (-0.20, -0.46, 0.56), mat=mat_metal, source=LR_HB,
    note="elektromagneticky ventil s filtrem kapalne faze pred reduktorem (druhy ventil, Landi Renzo prirucka)"
         + POLOHA,
    poruchy="Cívka bez napětí nebo ucpaný filtr kapalné fáze (vložka ve ventilu): auto na LPG škube pod zátěží, "
            "přepne na benzín. Kontrola: při zapnutém LPG cívka cvakne a je magnetická (šroubovák se přichytí); "
            "konektor suchý.")
box("LPG_reduktor", S, (-0.18, -0.50, 0.52), (-0.06, -0.38, 0.64), source=LR_HB,
    note="reduktor (odparovac) Landi Renzo ohrivany chladici kapalinou motoru; pripojen na okruh topeni" + POLOHA,
    poruchy="Když nedostává teplou vodu (vzduch v okruhu, termostat otevřený, ucpaná hadice), plyn se neodpaří a "
            "reduktor zamrzá: škubání na LPG, hlavně v zimě a za mokra. Opotřebená membrána: kolísavý tlak, "
            "škubání. Kontrola: za běhu na LPG musí být obě vodní hadice k reduktoru teplé; reduktor nesmí být "
            "orosený ani namrzlý; vypustit olejové usazeniny (dehet) podle servisu.")
cyl("LPG_reduktor_snimac_teploty", S, (-0.12, -0.38, 0.62), 0.007, 0.03, "Y", mat=mats["Rizeni_motoru"],
    note="snimac teploty reduktoru (podle nej LPG ECU prepina z benzinu na plyn)" + POLOHA,
    poruchy="Vadný snímač: nepřepne na LPG nebo přepne moc brzy za studena = škubání.")
tube("LPG_hadice_chlazeni_privod", S, [(-0.30, 0.0, 0.62), (-0.25, -0.30, 0.62), (-0.12, -0.44, 0.645)], 0.007,
     mat=mat_hose, source=LR_HB, note="odbocka z hadice topeni do reduktoru")
tube("LPG_hadice_chlazeni_odvod", S, [(-0.12, -0.44, 0.515), (-0.25, -0.30, 0.56), (-0.30, -0.06, 0.60)], 0.007,
     mat=mat_hose, source=LR_HB, note="zpet z reduktoru do vratne hadice topeni")
tube("LPG_hadice_reduktor_filtr", S, [(-0.06, -0.44, 0.60), (0.20, -0.40, 0.72), (0.44, -0.30, 0.72)], 0.008,
     mat=mat_hose, source=LR_HB, note="plynna faze z reduktoru k filtru (podle prirucky max 70 cm)")
cyl("LPG_filtr", S, (0.47, -0.30, 0.72), 0.025, 0.07, "X", source=LR_HB,
    note="filtr plynne faze mezi reduktorem a rampou (blizko rampy, max 25 cm)" + POLOHA,
    poruchy="Ucpaný filtr: na LPG škube pod zátěží a ve vyšších otáčkách, na benzín jede. Kontrola: datum "
            "výměny (obvykle každá servisní prohlídka LPG); vložku vyměnit.")
box("LPG_snimac_tlaku", S, (0.50, -0.27, 0.70), (0.53, -0.24, 0.73), mat=mats["Rizeni_motoru"], source=LR_HB,
    note="snimac tlaku plynu a podtlaku v sani (pro LPG ECU)" + POLOHA,
    poruchy="Vadný snímač nebo prasklá podtlaková hadička: špatné dávkování plynu, škubání.")
tube("LPG_hadice_filtr_rampa", S, [(0.505, -0.30, 0.72), (0.50, -0.20, 0.66), (0.49, -0.15, 0.62)], 0.008, mat=mat_hose,
     note="filtr -> rampa vstrikovacu")
box("LPG_rampa_vstrikovacu", S, (0.47, -0.15, 0.60), (0.51, 0.01, 0.64), source=LR_HB,
    note="rampa 4 plynovych vstrikovacu Landi Renzo na sacim potrubi" + POLOHA,
    poruchy="Opotřebené nebo zalepené vstřikovače (dehet z plynu): škubání, nerovnoměrný chod na LPG, horší za "
            "studena. Kontrola: na LPG za volnoběhu pravidelné cvakání; servis je vyčistí nebo vymění.")
for i, y in enumerate(CYL_Y, 1):
    cyl(f"LPG_tryska_{i}", S, (0.40, y, 0.69), 0.005, 0.02, "Z", mat=mat_metal,
        note=f"tryska plynu v sacim ramenu valce {i}" + POLOHA)
    tube(f"LPG_hadicka_{i}", S, [(0.49, -0.07 + 0.03 * (2 - i), 0.64), (0.45, y, 0.71), (0.40, y, 0.70)], 0.003,
         mat=mat_hose, note=f"hadicka vstrikovac -> tryska valce {i}",
         poruchy="Prasklá nebo sesmeklá hadička: jeden válec na LPG vynechává.")
box("LPG_ECU", S, (0.20, -0.60, 0.62), (0.32, -0.57, 0.74), source=LR_HB,
    note="ridici jednotka LPG Landi Renzo; podle prirucky v motorovem prostoru mimo teplo a vodu, svisle na "
         "karoserii" + POLOHA,
    poruchy="Vlhkost v konektoru, špatné uzemnění: výpadky LPG, přepínání na benzín. Kontrola: konektor, kostra.")
conn("LPG_konektor_ECU", (0.26, -0.585, 0.755), size=(0.06, 0.02, 0.02), system=S, poruchy=CONN_PORUCHY,
     note="hlavni konektor LPG ECU")
tube("LPG_svazek", S, [(0.26, -0.585, 0.765), (0.30, -0.40, 0.76), (0.49, -0.07, 0.66)], 0.006, mat=mat_harness,
     note="svazek LPG ECU -> vstrikovace, snimace; LPG ECU odpojuje benzinove vstrikovace a posila jejich signal",
     poruchy="Prodřený svazek nebo konektory vstřikovačů: vynechávání na jednom palivu.")
tube("LPG_svazek_multiventil", S, [(0.26, -0.585, 0.62), (-0.20, -0.55, 0.45), (-0.55, -0.52, 0.26),
                                   (-2.80, -0.52, 0.26), (-3.09, -0.02, 0.48)], 0.004, mat=mat_harness,
     note="vodic k elektromagnetu multiventilu podel vedeni plynu", poruchy=CONN_PORUCHY)
tube("LPG_svazek_prepinac", S, [(0.26, -0.585, 0.74), (-0.20, -0.30, 0.82), (-0.58, -0.10, 0.82),
                                (-0.90, -0.02, 0.62), (-1.30, 0.045, 0.49)], 0.004, mat=mat_harness,
     note="vodic do kabiny k prepinaci LPG_prepinac (Karoserie, stredovy tunel mezi radici a rucni brzdou podle prirucky Dacia); trasa odhad")

# =============================================================================
# ZAPALOVANI (one coil block, 4 HT leads, 4 plugs)
# =============================================================================
S = "Zapalovani"
box("Zapalovaci_civka", S, (0.17, 0.10, 0.62), (0.27, 0.14, 0.72), source=RB_COIL,
    note="blok civek se 4 VN vystupy (OE 8200702693), na hlave pod skrini filtru u hadice odvetrani (renaultbook); "
         "konec hlavy odhad. Pristup: minus baterie, sundat skrin filtru, stahnout VN kabely ZA KONCOVKY, odpojit "
         "konektor (1), odsunout hadici odvetrani (2), povolit srouby (3); na Twingu D4F jsou 3 srouby Torx T30 "
         "(oscaro)",
    poruchy="Prasklé těleso nebo vlhkost: jiskra přeskočí jinam, škubání pod zátěží a do kopce, horší za mokra, "
            "blikající kontrolka (vynechávání). Kontrola: ve tmě za běhu postříkat cívku a kabely vodní mlhou - "
            "vidět jiskření = vadné; hledat praskliny a hnědé/bílé stopy přeskoku; konektor bez koroze.")
for k, z in enumerate((0.64, 0.66, 0.68, 0.70)):
    cyl(f"Civka_vystup_{k + 1}", S, (0.22, 0.095, z), 0.008, 0.012, "Y", mat=mat_rubber,
        note="VN vystup civky (vyvod pro kabel)")
conn("Konektor_civky", (0.25, 0.12, 0.73), size=(0.03, 0.02, 0.02), system=S, source=RB_COIL,
     note="konektor civky (1) podle renaultbook", poruchy=CONN_PORUCHY)
LEAD_ORDER = {1: 0.64, 2: 0.66, 4: 0.68, 3: 0.70}   # OSCARO: lead 1 -> cyl 1, 2 -> 2, 3 -> 4, 4 -> 3
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Svicka_{i}", S, (CX, y, 0.645), 0.006, 0.09, "Z", mat=mat_metal, source=RB_PLUGS,
        note=f"svicka valce {i}: klic 14 mm (Ele. 1382-01), utahnout 23 Nm, mezera NGK 0,65 +-0,05 mm "
             "(renaultbook); pristup: viko skrine filtru s nasavanim, stahnout VN koncovky",
        poruchy="Opotřebená nebo zaolejovaná svíčka: vynechávání pod zátěží, na LPG dřív (plyn potřebuje silnější "
                "jiskru). Kontrola: vyšroubovat, porovnat všechny 4 - olejová černá = pálí olej ten válec, bílá "
                "spálená = chudá směs; mezera spárovou měrkou.")
    cyl(f"Koncovka_VN_{i}", S, (CX, y, 0.722), 0.011, 0.046, "Z", mat=mat_rubber, source=RB_PLUGS,
        note=f"koncovka VN kabelu valce {i}; pri montazi 2 mm housenka fluorove vazeliny 82 00 168 855",
        poruchy="Navlhlá nebo prasklá koncovka: přeskok jiskry na hlavu, vynechávání za mokra.")
    zc = LEAD_ORDER[i]
    tube(f"Kabel_VN_{i}", S, [(0.22, 0.095, zc), (0.20 + 0.01 * i, 0.07, 0.745), (0.20 + 0.01 * i, (0.07 + y) / 2, 0.75),
                              (CX, y, 0.748)], 0.0035, mat=mat_wire, source=OSCARO,
         note=f"VN kabel k valci {i}; poradi na civce (D4F Twingo): kabel 1 -> v.1, 2 -> v.2 (cerveny krouzek), "
              "3 -> v.4 (zeleny), 4 -> v.3 (zluty); trasa po viku odhad",
         poruchy="Prorážení izolace za mokra, zvýšený odpor: vynechávání tohoto válce, kontrolka. Kontrola: "
                 "praskliny, mastnota, ohmmetrem odpor kabelu (porovnat mezi sebou); sadu měnit celou.")
box("Drzak_kabelu_VN", S, (0.19, -0.10, 0.74), (0.25, -0.08, 0.755), mat=mat_rubber, note="drzak VN kabelu na viku" + POLOHA)

# =============================================================================
# RIZENI MOTORU (ECU, sensors, actuators, harness, connectors)
# =============================================================================
S = "Rizeni_motoru"
SENSORS_SRC = f"seznam soucasti D4F: {RB_COMP}"
box("ECU", S, (0.08, 0.56, 0.55), (0.25, 0.60, 0.73), source=f"{RB_ECU}; poloha odhad",
    note="ridici jednotka motoru; demontaz: diagnostikou pripravit na opravu, minus baterie, odpojit konektory (1), "
         "matice (2) utahovat 8 Nm (renaultbook); po vymene kalibrace diagnostikou. Poloha vlevo u baterie odhad",
    poruchy="Voda nebo sůl v konektorech (vlevo vpředu, kam stříká sníh), špatná kostra: náhodné zhasínání, "
            "nesmyslné chyby. Kontrola: konektory suché, bez koroze; kostra motoru a baterie dotažená.")
conn("Konektor_ECU_A", (0.125, 0.58, 0.745), size=(0.06, 0.035, 0.03), source=RB_ECU, poruchy=CONN_PORUCHY,
     note="konektor ECU strany motoru (pocet a rozlozeni konektoru odhad)")
conn("Konektor_ECU_B", (0.205, 0.58, 0.745), size=(0.06, 0.035, 0.03), source=RB_ECU, poruchy=CONN_PORUCHY,
     note="konektor ECU strany vozu (pedal, OBD, imobilizer, rele)")
TRUNK = [(0.125, 0.58, 0.76), (0.24, 0.42, 0.62), (0.34, 0.22, 0.58), (0.49, 0.12, 0.52), (0.49, -0.08, 0.50),
         (0.49, -0.20, 0.50)]
tube("Svazek_motoru", S, TRUNK, 0.012, mat=mat_harness,
     note="hlavni kmen svazku motoru: ECU -> pred saci potrubi; vetve ke snimacum a konektorum",
     poruchy="Prodřená izolace o hranu nebo o motor, který se kýve na silentblocích: přerušovaný kontakt, "
             "zhasínání na nerovnostech. Kontrola: projít rukou celou trasu, hledat odřená místa a nalámané vodiče.")
REAR = [(0.24, 0.42, 0.62), (0.10, 0.20, 0.71), (0.09, -0.15, 0.71)]
tube("Svazek_motoru_zadni", S, REAR, 0.008, mat=mat_harness,
     note="zadni vetev po hlave (civka, lambda sondy); kabely lambda vedou po hlave (renaultbook)",
     poruchy="Kabely nad výfukovými svody: přepálená izolace teplem.")

cyl("Skrtici_klapka", S, (0.43, 0.095, 0.60), 0.035, 0.06, "Y", source=f"{RB_THROTTLE}; {PIERBURG}", level=2,
    note="motorizovana skrtici klapka (Pierburg 7.03703.00.0, OE 8200285017 / 161202859R) na levem konci saciho "
         "potrubi; pristup: minus baterie, skrin filtru, konektor, srouby (1) - utahovat 9 Nm; po montazi "
         "kalibrace a inicializace diagnostikou (renaultbook)",
    poruchy="Zakarbonovaná klapka (olejové páry z odvětrání): kolísavé volnoběžné otáčky, chcípání při zastavení, "
            "ztráta výkonu, kontrolka; vadný motorek nebo snímač polohy = nouzový režim (auto jede jen ~1500 ot.). "
            "Kontrola: po sundání skříně filtru posvítit do klapky - černý nános; vyčistit čističem karburátorů "
            "při vypnutém zapalování, klapku nepřetlačovat rukou; potom adaptace diagnostikou.")
cyl("Skrtici_klapka_hrdlo", S, (0.43, 0.095, 0.60), 0.020, 0.062, "Y", mat=mat_metal, source=PIERBURG, level=2,
    note="pruchozi otvor klapky 40 mm (Pierburg)")
box("Skrtici_klapka_motor", S, (0.455, 0.07, 0.62), (0.49, 0.12, 0.66), source=PIERBURG, level=2,
    note="skrin elektromotoru klapky a snimace polohy (dva potenciometry)" + POLOHA)
conn("Konektor_skrtici_klapky", (0.475, 0.095, 0.675), source=RB_THROTTLE, level=1, poruchy=CONN_PORUCHY,
     note="konektor klapky (6 vodicu: motor + 2 snimace polohy, odhad poctu)")
branch("Svazek_k_skrtici_klapce", (0.49, 0.12, 0.52), (0.475, 0.095, 0.665))

# Crank / TDC sensor on top-front of the bell housing, reading the flywheel teeth.
P0, P1 = (0.333, 0.12, 0.513), (0.355, 0.12, 0.535)
rod("Snimac_PMH", S, P0, P1, 0.009, source=f"{RB_CKP}; {SENSORS_SRC}",
    note="snimac otacek a horni uvrati (indukcni), cte zuby setrvacniku; poloha na zvonu spojky vpredu nahore je "
         "odhad (renaultbook jen: pristup po sundani skrine filtru, svazek odepnout z drzaku (1), konektor (2), "
         "srouby (3); po vymene inicializace diagnostikou). Pozor: jeden servisni web ho u D4F klade k remenu rozvodu",
    poruchy="Vadný snímač, vůle v držáku nebo kovové piliny na čele: motor náhle zhasne v jízdě a nenaskočí, "
            "otáčkoměr při startování stojí na nule; často po zahřátí a po vychladnutí zase jede. Kontrola: "
            "konektor a kabel podél zvonu (prodření, olej), čelo snímače čisté, šrouby dotažené; ohmmetrem odpor "
            "vinutí (porovnat s novým kusem).")
conn("Konektor_snimace_PMH", (0.37, 0.12, 0.56), size=(0.02, 0.02, 0.02), source=RB_CKP, poruchy=CONN_PORUCHY,
     note="konektor snimace PMH (2) - renaultbook")
tube("Kabel_snimace_PMH", S, [(0.355, 0.12, 0.535), (0.37, 0.12, 0.55), (0.37, 0.12, 0.55)], 0.003, smooth=False,
     mat=mat_harness, note="kratky vyvod snimace")
branch("Svazek_k_snimaci_PMH", (0.34, 0.22, 0.58), (0.37, 0.12, 0.57), source=RB_CKP,
       note="vetev k PMH odepinana z drzaku (1) (renaultbook)")

box("Snimac_tlaku_sani", S, (0.42, -0.04, 0.66), (0.45, -0.01, 0.68), source=f"{RB_INTAKE}; {SENSORS_SRC}", level=2,
    note="snimac absolutniho tlaku v sani (MAP) na sacim potrubi; pristup: skrin filtru" + POLOHA,
    poruchy="Vadný MAP, prasklé těsnění nebo led/voda v sání: motor nemá výkon nebo je přebohacený (černý kouř), "
            "chcípá, kontrolka (P0105-P0108). Kontrola: konektor, snímač pevně v potrubí, O-kroužek celý.")
conn("Konektor_MAP", (0.435, -0.025, 0.69), size=(0.02, 0.015, 0.015), source=RB_INTAKE, poruchy=CONN_PORUCHY,
     note="konektor MAP ('intake manifold vacuum sensor connector', renaultbook)")
branch("Svazek_k_MAP", (0.49, -0.08, 0.50), (0.435, -0.025, 0.69))
cyl("Snimac_teploty_vzduchu", S, (0.44, 0.04, 0.665), 0.008, 0.03, "Z", source=f"{RB_INTAKE}; {SENSORS_SRC}", level=2,
    note="snimac teploty nasavaneho vzduchu, samostatny na sacim potrubi (renaultbook ma zvlast konektor)" + POLOHA,
    poruchy="Vadný: horší start a chod za mrazu, chybná směs. Kontrola: konektor; po studené noci by diagnostika "
            "měla ukázat teplotu vzduchu ≈ teplotě kapaliny.")
conn("Konektor_teploty_vzduchu", (0.44, 0.04, 0.69), size=(0.018, 0.015, 0.015), source=RB_INTAKE, poruchy=CONN_PORUCHY)
branch("Svazek_k_teplote_vzduchu", (0.49, 0.12, 0.52), (0.44, 0.04, 0.69))

cyl("Snimac_teploty_kapaliny", S, (0.30, 0.12, 0.58), 0.008, 0.03, "X", source=f"{RB_CTS}; {SENSORS_SRC}",
    note="snimac teploty chladici kapaliny zasroubovany v bloku (renaultbook), u vodni komory (poloha odhad); "
         "pristup: minus baterie, skrin filtru, konektor; nove tesneni, pak odvzdusnit chlazeni",
    poruchy="Ukazuje špatně (např. pořád studený): bohatá směs, černý kouř, spotřeba, za tepla chcípá a špatně "
            "startuje; ukazuje horký: za studena nejde nastartovat. Kontrola: konektor; diagnostikou teplota po "
            "noci ≈ venkovní, po jízdě ~90 °C.")
conn("Konektor_teploty_kapaliny", (0.32, 0.12, 0.58), size=(0.015, 0.02, 0.02), source=RB_CTS, poruchy=CONN_PORUCHY)
branch("Svazek_k_teplote_kapaliny", (0.34, 0.22, 0.58), (0.32, 0.12, 0.59))

cyl("Snimac_klepani", S, (0.335, -0.02, 0.47), 0.015, 0.02, "X", source=f"{RB_KNOCK}; {SENSORS_SRC}", level=2,
    note="snimac klepani na predni strane bloku za merkou oleje; pristup: odpojit nasavani od predniho panelu, "
         "vytahnout merku, konektor; povolit hlavici 24 mm (Emb. 1797), utahnout 20 Nm (renaultbook)" + POLOHA,
    poruchy="Vadný nebo povolený: ECU ubírá předstih = slabší výkon, vyšší spotřeba, kontrolka (P0325-P0330). "
            "Kontrola: dotažení 20 Nm, konektor.")
conn("Konektor_klepani", (0.35, -0.02, 0.50), size=(0.015, 0.02, 0.02), source=RB_KNOCK, poruchy=CONN_PORUCHY)
branch("Svazek_k_klepani", (0.49, -0.08, 0.50), (0.35, -0.02, 0.51))

cyl("Snimac_tlaku_oleje", S, (0.335, -0.02, 0.40), 0.012, 0.03, "X", source=SENSORS_SRC,
    note="spinac tlaku oleje (0,9 bar) na bloku vpredu" + POLOHA,
    poruchy="Kontrolka tlaku oleje svítí: IHNED zastavit - málo oleje (auto pálí olej). Vadný spínač: bliká "
            "kontrolka při plném oleji.")
conn("Konektor_tlaku_oleje", (0.357, -0.02, 0.40), size=(0.012, 0.015, 0.015), poruchy=CONN_PORUCHY)
branch("Svazek_k_tlaku_oleje", (0.49, -0.20, 0.50), (0.36, -0.02, 0.41))

# Lambda sensors: upstream in the manifold outlet above the catalyst, downstream after it.
rod("Lambda_horni", S, (0.075, -0.10, 0.49), (0.09, -0.13, 0.54), 0.009, source=f"{RB_EXHMAN}; {SENSORS_SRC}",
    note="horni (ridici) lambda sonda na vystupu svodu pred katalyzatorem; kabel vede po hlave ke konektoru (4) "
         "(renaultbook); klic na lambdu 22 mm",
    poruchy="Pomalá nebo mrtvá sonda, vadné topení: horší spotřeba a chod, kontrolka (P0130-P0141); chcípání "
            "sama obvykle nezpůsobí. Falešný vzduch před sondou (prasklý svod) ji klame. Kontrola: kabel "
            "nepřepálený o svod, konektor; diagnostikou napětí kmitá 0,1-0,9 V na zahřátém motoru.")
conn("Konektor_lambda_horni", (0.09, -0.13, 0.715), source=RB_EXHMAN, poruchy=CONN_PORUCHY,
     note="konektor horni lambdy na hlave (renaultbook)")
tube("Kabel_lambda_horni", S, [(0.09, -0.13, 0.54), (0.11, -0.14, 0.62), (0.09, -0.13, 0.705)], 0.003, mat=mat_harness,
     note="kabel lambdy podel hlavy (renaultbook)")
rod("Lambda_dolni", S, (0.035, -0.06, 0.345), (0.0, -0.02, 0.38), 0.009, source=SENSORS_SRC,
    note="dolni (diagnosticka) lambda za katalyzatorem; Euro 5 ji ma; presne misto odhad",
    poruchy="Hlásí katalyzátor (P0420). Když po vynechávání zapalování katalyzátor zničí, motor se dusí a nemá "
            "výkon - dolní sonda to prozradí. Kontrola: kabel, konektor.")
conn("Konektor_lambda_dolni", (-0.04, 0.12, 0.56), poruchy=CONN_PORUCHY, note="konektor dolni lambdy (poloha odhad)")
tube("Kabel_lambda_dolni", S, [(0.0, -0.02, 0.38), (-0.04, 0.05, 0.50), (-0.04, 0.12, 0.55)], 0.003, mat=mat_harness,
     note="kabel dolni lambdy")
branch("Svazek_k_lambda_dolni", (0.10, 0.20, 0.71), (-0.04, 0.12, 0.57))

cyl("Snimac_rychlosti", S, (0.10, 0.40, 0.36), 0.012, 0.04, "X", source=ODHAD,
    note="snimac rychlosti na prevodovce (u ABS vozu muze rychlost brat z ABS - neovereno)",
    poruchy="Bez signálu rychlosti: tachometr stojí, horší volnoběh při dojíždění.")
conn("Konektor_rychlosti", (0.075, 0.40, 0.36), size=(0.015, 0.02, 0.02), poruchy=CONN_PORUCHY)
branch("Svazek_k_rychlosti", (0.24, 0.42, 0.62), (0.075, 0.40, 0.37))

for i, y in enumerate(CYL_Y, 1):
    conn(f"Konektor_vstrikovace_{i}", (0.35, y + 0.015, 0.70), size=(0.02, 0.02, 0.015), source=RB_INTAKE,
         note=f"konektor benzinoveho vstrikovace valce {i}; vede pres LPG ECU",
         poruchy="Uvolněný nebo zkorodovaný: válec na benzín vynechává. Kontrola: za volnoběhu postupně odpojovat - "
                 "otáčky musí pokaždé klesnout stejně.")
branch("Svazek_vstrikovace", (0.49, 0.12, 0.52), (0.36, -0.20, 0.71), note="vetev vstrikovacu podel listy")
conn("Konektor_ventilu_absorberu", (0.49, -0.18, 0.69), size=(0.012, 0.015, 0.015), poruchy=CONN_PORUCHY)
branch("Svazek_k_ventilu_absorberu", (0.49, -0.20, 0.50), (0.49, -0.18, 0.68))
branch("Svazek_k_civce", (0.10, 0.20, 0.71), (0.25, 0.12, 0.74))
branch("Svazek_k_lambda_horni", (0.09, -0.15, 0.71), (0.09, -0.13, 0.725))

# Main relays sit in the engine-compartment fuse box left next to the battery.
for nm, xy, txt, por in (
        ("Rele_hlavni_Er5", (0.30, 0.46), "hlavni rele rizeni motoru Er5 (35 A) a pojistka Ef11 25 A",
         "Vadné hlavní relé: motor náhle zhasne, kontrolka, vše se vrátí po chvíli; ECU bez napájení. Kontrola: "
         "vyměnit za stejné relé z jiné pozice (např. Er3/Er4 jen pokud je stejný typ) a zkusit."),
        ("Rele_cerpadla_Er3", (0.34, 0.46), "rele palivoveho cerpadla Er3 (20 A)",
         "Vadné relé čerpadla: na benzín motor zhasne nebo nejde, na LPG může jet. Kontrola: po zapnutí "
         "klíčku poslouchat bzučení čerpadla; prohodit relé.")):
    box(nm, S, (xy[0], xy[1], 0.68), (xy[0] + 0.03, xy[1] + 0.03, 0.71), source=FUSE, level=2, mat=mats[S],
        note=txt + "; v pojistkove skrini v motorovem prostoru vlevo vedle baterie (fuseandrelay)" + POLOHA,
        poruchy=por)
for nm, x, txt in (("Pojistka_Ef11", 0.38, "pojistka 25 A hlavniho rele"),
                   ("Pojistka_Ef13", 0.39, "pojistka 15 A systemu rizeni motoru")):
    box(nm, S, (x, 0.50, 0.68), (x + 0.006, 0.52, 0.70), source=FUSE, level=2, mat=mat_metal, note=txt,
        poruchy="Spálená pojistka: motor nejde nebo zhasne. Kontrola: vytáhnout a podívat se na drátek.")

box("Prochodka_prepazky", S, (-0.60, 0.50, 0.78), (-0.56, 0.56, 0.84), mat=mat_rubber,
    note="pruchodka svazku prepazkou do kabiny" + POLOHA,
    poruchy="Zatékání vody kolem průchodky na konektory pod palubní deskou.")
tube("Svazek_do_kabiny", S, [(0.205, 0.58, 0.76), (0.0, 0.58, 0.82), (-0.58, 0.53, 0.81)], 0.010, mat=mat_harness,
     note="svazek ECU -> prepazka -> kabina (pedal, OBD, imobilizer, palubni pojistky)")
tube("Svazek_pedal_plynu", S, [(-0.60, 0.53, 0.81), (-0.80, 0.40, 0.65), (-0.92, 0.30, 0.50)], 0.004, mat=mat_harness,
     note="k Pedal_plynu (Karoserie): dva potenciometry polohy pedalu",
     poruchy="Vadný potenciometr pedálu nebo konektor: plyn nereaguje, nouzový režim, chyby P2135/P2138. "
             "Kontrola: konektor na pedálu; diagnostikou obě dráhy pedálu plynule.")
conn("Konektor_pedal_plynu", (-0.93, 0.30, 0.49), size=(0.02, 0.025, 0.015), poruchy=CONN_PORUCHY,
     note="konektor snimace pedalu plynu (koncovy bod = rozhrani Pedal_plynu)")
tube("Svazek_OBD", S, [(-0.60, 0.53, 0.81), (-0.85, 0.20, 0.75), (-1.00, -0.20, 0.66), (-1.05, -0.30, 0.62)], 0.004, mat=mat_harness,
     note="k OBD_zasuvka (Karoserie): dole v odkladaci schrance spolujezdce pod krytkou (klavkarr.com, Logan 2 2012-2016); trasa pod palubni deskou odhad")
tube("Svazek_palivove_cerpadlo", S, [(-0.60, 0.53, 0.81), (-0.90, 0.60, 0.40), (-1.50, 0.62, 0.32),
                                     (-1.95, 0.40, 0.40), (-2.05, 0.19, 0.39)], 0.004, mat=mat_harness,
     note="napajeni cerpadla z rele Er3 pod kobercem k modulu v nadrzi (trasa odhad)")
conn("Konektor_palivove_cerpadlo", (-2.05, 0.19, 0.39), size=(0.025, 0.02, 0.012), source=RB_TANK,
     poruchy=CONN_PORUCHY + " U čerpadla navíc: zkorodovaný konektor = čerpadlo běží pomaleji, motor bez výkonu.",
     note="konektor modulu cerpadla pod sedakem (renaultbook: pri demontazi nadrze se odpojuje)")

# =============================================================================
# ELEKTRIKA
# =============================================================================
S = "Elektrika"
box("Baterie", S, (0.42, 0.4125, 0.50), (0.627, 0.5875, 0.69), level=2,
    source=f"50 Ah / 420 A, 207 x 175 x 190 mm (L1): {BATT} (udaj z vysledku vyhledavani; verze se S&S 60 Ah 242 mm); "
           f"vlevo vedle pojistkove skrine: {FUSE}",
    note="baterie vlevo vpredu; delka podel X odhad",
    poruchy="Slabá baterie v mrazu: pomalé startování, při startu klesne napětí a ECU hlásí nesmysly. Kontrola: "
            "voltmetr - v klidu 12,5 V a víc, při startu ne pod 10 V, za běhu 13,8-14,5 V.")
cyl("Svorka_plus", S, (0.45, 0.45, 0.70), 0.012, 0.02, "Z", mat=mats["Brzdy"] if "Brzdy" in mats else mat_metal,
    note="kladna svorka")
cyl("Svorka_minus", S, (0.45, 0.55, 0.70), 0.012, 0.02, "Z", mat=mat_ground, note="zaporna svorka (10 mm matice)",
    poruchy="Povolená nebo zoxidovaná svorka: auto občas nenastartuje, elektronika blbne. Kontrola: zatáhnout "
            "rukou - nesmí se otočit; bílý povlak očistit.")
tube("Kabel_baterie_minus", S, [(0.45, 0.55, 0.71), (0.40, 0.60, 0.65), (0.42, 0.62, 0.52)], 0.006, mat=mat_ground,
     source=RB_GND, level=2, note="kostra baterie ML na karoserii (renaultbook seznam kostricich bodu)" + POLOHA,
     poruchy="Zkorodovaný kostřicí bod: všechno elektrické slabší, chyby snímačů. Kontrola: úbytek napětí mezi "
             "mínus pólem a karoserií při startu (pod ~0,2 V).")
tube("Kostrici_pasek_motor", S, [(0.30, 0.20, 0.50), (0.40, 0.45, 0.47), (0.48, 0.60, 0.45)], 0.006, mat=mat_ground,
     source=RB_GND, level=2,
     note="kostra motoru MHD na levem prednim podelniku (renaultbook); pasek motor/prevodovka -> podelnik pod baterii"
          + POLOHA,
     poruchy="Zkorodovaný nebo prasklý kostřicí pásek motoru: snímače (PMH, teplota, MAP) měří proti špatné "
             "kostře = nesmyslné hodnoty, škubání, zhasínání, slabé startování; horší za mokra a v mrazu. "
             "Kontrola: voltmetrem mezi mínus baterie a blokem motoru při startování - nad ~0,3 V je kostra "
             "špatná; očistit dosedací plochy a dotáhnout.")
tube("Kostrici_pasek_prevodovka", S, [(0.10, 0.45, 0.50), (0.08, 0.52, 0.52), (0.06, 0.59, 0.50)], 0.006,
     mat=mat_ground, note="kostrici pasek prevodovka -> karoserie" + POLOHA,
     poruchy="Stejně jako kostra motoru; prasklý pásek se projeví hlavně při startu.")
box("Kostrici_bod_MHD", S, (0.47, 0.595, 0.43), (0.50, 0.605, 0.47), mat=mat_ground, source=RB_GND, level=2,
    note="kostrici bod MHD na levem prednim podelniku (renaultbook)" + POLOHA)
tube("Kabel_starteru", S, [(0.45, 0.45, 0.71), (0.45, 0.30, 0.55), (0.41, 0.10, 0.42), (0.37, 0.07, 0.405)], 0.007,
     mat=mats["Elektrika"], source=RB_STARTER, note="silovy kabel baterie -> startér (matice 8 Nm)")
tube("Kabel_alternatoru", S, [(0.395, -0.16, 0.49), (0.40, 0.05, 0.50), (0.41, 0.10, 0.42)], 0.005,
     mat=mats["Elektrika"], note="nabijeci kabel alternatoru na svorku starteru (trasa odhad)")
box("Pojistkova_skrin_motor", S, (0.28, 0.42, 0.58), (0.41, 0.58, 0.68), source=FUSE, level=2,
    note="pojistkova a reléova skrin v motorovem prostoru vlevo vedle baterie pod plastovym vikem (fuseandrelay); "
         "Er3 cerpadlo, Er5 hlavni rele, Ef11, Ef13, Ef12 ventilator" + POLOHA,
    poruchy="Voda pod víkem (sníh, myčka): koroze pojistek a relé, náhodné výpadky. Kontrola: otevřít víko, "
            "musí být sucho.")
box("Pojistkova_skrin_kabina", S, (-0.90, 0.50, 0.55), (-0.84, 0.66, 0.70), note="pojistky v kabine vlevo pod deskou" + POLOHA)
cyl("Alternator", S, (0.395, -0.19, 0.42), 0.065, 0.13, "Y", note="alternator vpredu vpravo dole (odhad)",
    poruchy="Vadný regulátor nebo uhlíky: kontrolka dobíjení, nízké napětí - ECU a cívka pak dělají chyby.")
cyl("Starter", S, (0.37, 0.03, 0.33), 0.04, 0.14, "Y", source=RB_STARTER,
    note="starter na zvonu spojky vpredu pod sacim potrubim; pristup shora po sundani skrine filtru, srouby 44 Nm "
         "(renaultbook); presna poloha odhad",
    poruchy="Opotřebený startér: cvaká, točí pomalu.")
cyl("Starter_solenoid", S, (0.37, 0.065, 0.385), 0.022, 0.07, "Y", note="elektromagnet starteru se svorkami")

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
put(o, S, ODHAD, "skrin spojky (zvon) mezi motorem a prevodovkou JH3; nahore vpredu snimac PMH", "", None, 1)
cyl("Lamela_spojky", S, (CX, 0.135, CZ), 0.09, 0.008, "Y", mat=mat_rubber, note="lamela spojky (prumer odhad 180 mm)",
    poruchy="Opotřebená: prokluz při akceleraci (otáčky rostou, auto ne).")
cyl("Pritlacny_talir", S, (CX, 0.15, CZ), 0.10, 0.02, "Y", mat=mat_metal, note="pritlacny talir")
box("Prevodovka_JH3", S, (-0.02, 0.20, 0.24), (0.32, 0.46, 0.54), note="5st. prevodovka JH3", bevel=0.03,
    poruchy="Málo oleje, opotřebená synchronizace.")
cyl("Diferencial", S, (0.04, 0.30, 0.30), 0.10, 0.18, "Y", note="diferencial (rozhrani 0.04/0.30)")
box("Vidlicka_spojky", S, (0.23, 0.21, 0.54), (0.27, 0.23, 0.58), mat=mat_metal, note="paka vidlicky spojky" + POLOHA)
tube("Lanko_spojky", S, [(0.25, 0.22, 0.58), (0.0, 0.50, 0.58), (-0.58, 0.45, 0.62)], 0.004, mat=mat_harness,
     note="lanko spojky k pedalu (bod na prepazce podle ROZHRANI)")
tube("Odvetrani_prevodovky", S, [(0.15, 0.30, 0.54), (0.20, 0.20, 0.70), (0.25, 0.05, AIRBOX_Z[0])], 0.004,
     mat=mat_hose, source=RB_AIRBOX, level=2, note="odvetrani prevodovky vede do skrine filtru (renaultbook)" + POLOHA)
for k, dy in enumerate((0.0, 0.03), 1):
    tube(f"Lanko_razeni_{k}", S, [(0.0, 0.30 + dy, 0.50), (-0.30, 0.20 + dy, 0.32), (-0.90, 0.02 + dy, 0.30)], 0.005,
         mat=mat_harness, note="lanko razeni k radici pace (konec odhad)")
for side, ys, ye in (("leva", 0.40, 0.68), ("prava", 0.20, -0.68)):
    tube(f"Poloosa_{side}", S, [(0.04, ys, 0.30), (0.0, ye, 0.311)], 0.013, smooth=False, mat=mat_metal,
         note=f"{side} poloosa k naboji (naboj = Podvozek)", poruchy="Roztržená manžeta: cvakání v zatáčce.")
    sgn = 1 if ye > 0 else -1
    cyl(f"Kloub_vnitrni_{side}", S, (0.04, ys + sgn * 0.04, 0.30), 0.042, 0.08, "Y", mat=mat_rubber,
        note="vnitrni kloub s manzetou")
    cyl(f"Kloub_vnejsi_{side}", S, (0.0, ye - sgn * 0.04, 0.311), 0.042, 0.08, "Y", mat=mat_rubber,
        note="vnejsi homokineticky kloub s manzetou", poruchy="Cvakání při zatáčení na plný rejd.")

# =============================================================================
# VYFUK
# =============================================================================
S = "Vyfuk"
box("Vyfukove_svody", S, (0.05, -0.19, 0.50), (0.12, 0.07, 0.62), source=RB_EXHMAN, level=2,
    note="vyfukove svody vzadu (k prepazce): pri demontazi se odpojuje podtlak posilovace brzd a kabel lambdy "
         "z hlavy, katalyzator se odsroubuje zespodu (renaultbook); matice 10 a pak 25 Nm",
    poruchy="Prasklý svod nebo propálené těsnění: syčení, falešný vzduch před lambdou = chybná směs, kontrolka.")
box("Tepelny_stit_svodu", S, (0.03, -0.20, 0.49), (0.045, 0.08, 0.64), mat=mat_metal, source=RB_EXHMAN,
    note="tepelny stit svodu (srouby 5)")
cyl("Priruba_katalyzatoru", S, (0.065, -0.06, 0.492), 0.06, 0.014, "Z", mat=mat_metal, source=RB_EXHMAN,
    note="spoj svod / katalyzator se srouby (1) a tesnicim krouzkem")
cyl("Katalyzator", S, (0.06, -0.06, 0.43), 0.055, 0.12, "Z", source=RB_EXH,
    note="katalyzator tesne pod svody za motorem (renaultbook: sroubovany na svod; v sestave trubky: tesnici "
         "krouzek, katalyzator, expanzni komora, tlumic, pryzove zaveseni); OE 200288788R; rozmery odhad",
    poruchy="Ucpaný nebo roztavený monolit (po dlouhém vynechávání zapalování nespálené palivo shoří v "
            "katalyzátoru): motor se dusí, nemá výkon, zvlášť do kopce; chrastění uvnitř. Kontrola: poklepat - "
            "chrastí; měření protitlaku v servisu.")
tube("Predni_trubka", S, [(0.06, -0.06, 0.37), (0.02, -0.06, 0.36), (-0.08, -0.06, 0.33), (-0.14, -0.05, 0.27),
                          (-0.34, -0.03, 0.255), (-0.50, -0.02, 0.21), (-1.10, -0.02, 0.20)], 0.024, smooth=False,
     note="predni trubka za katalyzatorem dolu za poloosou, nad zadni prickou pomocneho ramu (Podvozek: x -0.29..-0.20, "
          "z do 0.215) a tunelem dozadu (trasa odhad)")
cyl("Expanzni_komora", S, (-1.30, -0.02, 0.20), 0.055, 0.40, "X", source=RB_EXH,
    note="expanzni komora (stredni tlumic) pod podlahou (renaultbook ji uvadi; delka a misto odhad)")
tube("Stredni_trubka", S, [(-1.50, -0.02, 0.20), (-1.70, -0.05, 0.20), (-1.85, -0.38, 0.20), (-2.40, -0.38, 0.195),
                           (-2.80, -0.45, 0.25), (-3.07, -0.48, 0.27)], 0.022, smooth=False,
     note="stredni trubka vpravo vedle nadrze, pod zadni naprava, ke koncovemu tlumici (trasa odhad)")
cyl("Koncovy_tlumic", S, (-3.30, -0.48, 0.27), 0.09, 0.45, "X", source=RB_EXH,
    note="koncovy tlumic vpravo vzadu vedle nadrze LPG", poruchy="Prorezlý plášť: hluk.")
tube("Koncovka", S, [(-3.52, -0.48, 0.22), (-3.64, -0.48, 0.22)], 0.02, smooth=False, note="koncovka; konci pod zadnim naraznikem, nepresahuje ho (MCV: zadni konec X -3.676, delka 4494 mm; poloha odhad)")
for k, (x, y, z) in enumerate(((-0.80, -0.02, 0.26), (-1.60, -0.03, 0.26), (-3.10, -0.48, 0.38), (-3.48, -0.48, 0.38)), 1):
    cyl(f"Zaveseni_{k}", S, (x, y, z), 0.02, 0.012, "Y", mat=mat_rubber, source=RB_EXH,
        note="pryzovy zaves (Mot. 1857 na tlumici); polohy odhad", poruchy="Utržený závěs: výfuk klepe.")


# --- checks --------------------------------------------------------------------
def mesh_volume(obj):
    bm2 = bmesh.new()
    bm2.from_mesh(obj.data)
    v = bm2.calc_volume()
    bm2.free()
    return v


tank = sum(mesh_volume(bpy.data.objects[n]) for n in ("Palivova_nadrz", "Palivova_nadrz_kopule")) * 1000
print(f"NADRZ objem {tank:.1f} l (auto-data: 50 l)")
print(f"LPG objem {mesh_volume(bpy.data.objects['LPG_nadrz']) * 1000:.1f} l geometricky (32 l uzitny, plneni 80 %)")

# Box overlaps between solid parts of this group (curves and connectors skipped).
dg = bpy.context.evaluated_depsgraph_get()
solids = [o for o in bpy.data.objects if o.type == "MESH" and o.active_material is not mat_conn]


def wbox(o):
    pts = [o.matrix_world @ Vector(b) for b in o.bound_box]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


boxes = {o.name: wbox(o) for o in solids}
names = sorted(boxes)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        (alo, ahi), (blo, bhi) = boxes[a], boxes[b]
        ov = [min(ahi[k], bhi[k]) - max(alo[k], blo[k]) for k in range(3)]
        if all(v > 0.01 for v in ov):
            print(f"PREKRYV {a} x {b} {[round(v, 3) for v in ov]}")

# --- save and renders --------------------------------------------------------------
c.save(os.path.join(ROOT, "parts", "Pohon_L2.blend"))
c.preview(os.path.join(ROOT, "renders", "Pohon_L2.png"))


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


BAY = (0.22, 0.0, 0.58)
render_view(os.path.join(ROOT, "renders", "Pohon_L2_motorovy_prostor.png"), BAY, 1.5, (1.0, -0.9, 0.9))
render_view(os.path.join(ROOT, "renders", "Pohon_L2_zleva.png"), BAY, 1.5, (1.0, 0.9, 0.9))
render_view(os.path.join(ROOT, "renders", "Pohon_L2_zezadu.png"), BAY, 1.5, (-1.0, -0.3, 0.9))
no_air = {o.name for o in bpy.data.objects if not o.name.startswith(("Vzduchovy_filtr", "Sani_snorchl"))}
render_view(os.path.join(ROOT, "renders", "Pohon_L2_bez_filtru.png"), (0.25, 0.0, 0.62), 1.0, (0.7, -0.5, 1.2),
            only=no_air)
lpg = {o.name for o in cols["LPG"].objects} | {"Palivova_nadrz", "Palivova_nadrz_kopule", "Sani_plenum",
                                               "Blok_valcu", "Hlava_valcu", "Kryt_vahadel"}
render_view(os.path.join(ROOT, "renders", "Pohon_L2_LPG.png"), (-1.25, -0.15, 0.45), 4.6, (0.25, -1.0, 1.1), lens=30,
            only=lpg)

lpg_bay = lpg | {"Hadice_topeni_privod", "Hadice_topeni_odvod", "Sani_rameno_1", "Sani_rameno_2", "Sani_rameno_3",
                 "Sani_rameno_4", "Expanzni_nadrzka"}
render_view(os.path.join(ROOT, "renders", "Pohon_L2_LPG_motorovy_prostor.png"), (0.15, -0.30, 0.62), 1.3,
            (0.5, -1.0, 0.9), only=lpg_bay)

counts = {n: len(cols[n].objects) for n in GROUP}
lv2 = sum(1 for o in bpy.data.objects if o.get("level") == 2)
print("POHON L2 OK", counts, "celkem", sum(counts.values()), "level2", lv2)
