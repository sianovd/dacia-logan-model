"""Level 2: powertrain group of the Dacia Logan II 1.2 16V (D4F 732/734, factory LPG),
refined against references (reference/Powertrain.csv, status/Powertrain.md "Sources").

Same collections and object names as Powertrain_L1.py; parts a reference fixes carry level=2 and
name it in `source`, the rest stay level 1. The stalling suspects (ignition, crank sensor,
throttle body, MAP, temperature sensors, lambdas, injectors, fuel pump and relays, ECU, earth
straps, LPG reducer/solenoid/filter/ECU) are drawn with their connectors and harness branches,
each with `faults` (symptom -> what can be checked at home) and `note` (how to reach it).

Run:  blender -b --factory-startup --python scripts/Powertrain_L2.py
Out:  parts/Powertrain_L2.blend, renders/Powertrain_L2*.png

Layout: transverse D4F (SOHC, 16 valves, one camshaft driven by the timing belt), crankshaft
axis X=0.22, Z=0.40 (INTERFACES.md); timing belt at the right end (-Y), flywheel, clutch and JH3
gearbox at the left (+Y); intake manifold faces the radiator (+X), exhaust manifold faces the
firewall (-X) - derived from the renaultbook procedures quoted in status/Powertrain.md. Cylinder 1 is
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
ESTIMATE = "estimate (L1, outline and position from the usual transverse D4F layout)"

# --- sources (what each says: status/Powertrain.md, section "Sources") -----------------
RB = "https://www.renaultbook.ru/en/Logan/2/"
RB_COIL = RB + "power/electrics/snyatie-i-ustanovka-katushki-zazhiganiya-dvigatelya-d4f-1-2-l"
RB_PLUGS = RB + "power/electrics/snyatie-i-ustanovka-svechey-zazhiganiya-dvigatel-d4f-1-2-l"
RB_STARTER = RB + "power/electrics/snyatie-i-ustanovka-startera-dvigatel-d4f-1-2-l"
RB_COMP = RB + "power/fuel/komponenty-sistemy-upravleniya-dvigatelem-d4f-1-2-l"
RB_FUEL = RB + "power/fuel/sistema-pitaniya-dvigatelya-d4f-1-2-l"
RB_ECU = RB + "power/fuel/block-upravleniya-dvigatelem"
RB_CKP = RB + "power/fuel/datchik-polozheniya-kolenchatogo-vala"
RB_CTS = RB + "power/fuel/datchik-temperatury-ohlazhdayuschey-zhidkosti"
RB_KNOCK = RB + "power/fuel/datchik-detonacii"
RB_EVAP = RB + "power/fuel/sistema-ulavlivaniya-parov-topliva"
RB_TANK = RB + "power/fuel/toplivnyy-bak-i-toplivoprovody"
RB_AIRBOX = RB + "power/exhaust/block-vozdushnogo-filtra-dvigatel-d4f-1-2-l"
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
BATT = "https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/and3and1f8731c.pdf"
LANDI = "https://www.automarket.ro/stiri/oficial-dacia-logan-12-16v-cu-gpl-costa-8300-de-euro-in-romania-38046.html"
OSCARO = "https://tutoriels.oscaro.com/Guide/Changing+the+ignition+coil+and+harness+on+Renault+Twingo+1/4425?lang=fr"
MR = "https://www.motorreviewer.com/engine.php?engine_id=47"
LR_HB = "https://lpgtech.ua/assets/uploads/files/42296-Instruktsiya-po-oborudovaniyu-propan-3,4-tsilindra.pdf"
LARGUS_GPL = "https://www.largus.fr/actualite-automobile/prix-de-la-gamme-dacia-gpl-10218397.html"
POLOHA = "; exact position estimated"

c.reset_scene()
GROUP = c.GROUPS["Powertrain"]
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
mat_hose = c.material("Hose_rubber", (0.05, 0.05, 0.06, 1.0), roughness=0.8)
mat_rubber = c.material("Rubber", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mat_wire = c.material("HT_lead", (0.15, 0.15, 0.15, 1.0))
mat_metal = c.material("Metal", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
mat_conn = c.material("Connector", (0.90, 0.20, 0.60, 1.0))      # magenta: every connector stands out
mat_harness = c.material("Harness", (0.02, 0.02, 0.02, 1.0), roughness=0.7)
mat_ground = c.material("Ground", (0.20, 0.75, 0.20, 1.0))       # green: earth straps and earth points
mat_copper = c.material("Copper", (0.85, 0.45, 0.20, 1.0), metallic=0.8, roughness=0.3)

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


def put(obj, system, source, note, faults, mat, level):
    c.tag(obj, system, level, source, note, faults)
    if mat is not None:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    return obj


def box(name, system, lo, hi, source=ESTIMATE, note="", faults="", mat=None, bevel=0.0, level=1):
    centre = [(a + b) / 2 for a, b in zip(lo, hi)]
    size = [b - a for a, b in zip(lo, hi)]
    o = c.box(name, centre, size, cols[system], mats[system], bevel=bevel)
    return put(o, system, source, note, faults, mat, level)


def cyl(name, system, centre, r, depth, axis, source=ESTIMATE, note="", faults="", mat=None, seg=24, level=1):
    o = c.cylinder(name, centre, r, depth, cols[system], mats[system], axis=axis, segments=seg)
    return put(o, system, source, note, faults, mat, level)


def tube(name, system, pts, r, source=ESTIMATE, note="", faults="", mat=None, smooth=True, level=1):
    o = c.tube(name, pts, r, cols[system], mat or mats[system], smooth=smooth)
    return put(o, system, source, note, faults, None, level)


def rod(name, system, a, b, r, **kw):
    """Straight cylinder between two points (for parts that sit at an angle)."""
    return tube(name, system, [a, b], r, smooth=False, **kw)


def conn(name, centre, size=(0.025, 0.02, 0.02), source=ESTIMATE, note="", faults="", level=1, system="Engine_control"):
    return box(name, system, [p - s / 2 for p, s in zip(centre, size)], [p + s / 2 for p, s in zip(centre, size)],
               source=source, note=note, faults=faults, mat=mat_conn, level=level)


def branch(name, a, b, r=0.004, system="Engine_control", note="harness branch to the connector", faults="", level=1,
           source=ESTIMATE):
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(a[2], b[2]) + 0.01)
    return tube(name, system, [a, mid, b], r, mat=mat_harness, note=note, faults=faults, level=level,
                source=source)


CONN_FAULTS = ("Corroded or loose contacts, moisture: intermittent signal, the engine jerks or dies, warning "
                "light. Check: disconnect, inspect the pins (green deposit, bent pin, water), whether the latch "
                "holds; clean with contact spray, click it home audibly.")

# =============================================================================
# MOTOR
# =============================================================================
S = "Engine"
box("Cylinder_block", S, (CX - 0.105, BLOCK_Y[0], CZ - 0.06), (CX + 0.105, BLOCK_Y[1], DECK_Z),
    source=f"{MR} (cast-iron block, SOHC 16V); {AD} (bore 69, stroke 76.8); block dimensions estimated", level=1,
    note="D4F cast-iron block, 4 cylinders in line, transverse; cylinder 1 at the flywheel (left, +Y). The engine "
         "label is on the block under the intake manifold (renaultbook).",
    faults="Leaking head gasket: coolant loss without a trace, white smoke, oil in the coolant (mayonnaise under "
            "the cap). Oil consumption 'by the litre' is more likely rings and valve stem seals (blue smoke after "
            "starting and on lifting off) or crankcase ventilation.", bevel=0.008)
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Cylinder_bore_{i}", S, (CX, y, 0.53), BORE / 2, 0.12, "Z", mat=mat_metal, level=2,
        source=f"bore 69 mm: {AD}; cylinder spacing estimated",
        note=f"bore of cylinder {i} (hidden in the block); cylinder 1 is at the flywheel ({OSCARO})",
        faults="Worn piston rings: oil consumption, blue smoke, low compression. Check: compression test (all "
                "cylinders similar, difference up to ~10 %), oil deposits on that cylinder's spark plug.")
box("Cylinder_head", S, (CX - 0.10, BLOCK_Y[0] + 0.005, DECK_Z), (CX + 0.10, BLOCK_Y[1] - 0.005, HEAD_TOP),
    source=MR, note="aluminium 16V head with a single camshaft (SOHC) and rockers; no hydraulic tappets - valve "
                    "clearance is adjusted manually (mechanism not verified)",
    faults="Too little valve clearance (more common on LPG, the seats wear): the valve does not seat, burns, low "
            "compression, misfiring mainly when cold. Check: compression, set clearance per the workshop manual. "
            "A broken timing belt bends the valves (interference engine).", bevel=0.008)
box("Rocker_cover", S, (CX - 0.09, BLOCK_Y[0] + 0.01, HEAD_TOP), (CX + 0.09, BLOCK_Y[1] - 0.01, COVER_TOP),
    source=RB_AIRBOX, note="head cover (rocker cover); the air filter housing sits on it (prised off the cover on "
                           "removal, renaultbook); spark plugs in wells in the middle",
    faults="Weeping cover gasket: oil runs into the spark plug wells, HT lead ends in oil = spark jumping, "
            "jerking, worse in damp weather. Check: after removing the filter, pull out the lead ends and see "
            "whether they are oily.",
    bevel=0.012, level=2)
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Spark_plug_well_{i}", S, (CX, y, COVER_TOP - 0.004), 0.016, 0.01, "Z", mat=mat_rubber,
        note=f"spark plug well of cylinder {i} (cylinder 1 at the flywheel)",
        faults="Water or oil in the well: this cylinder misfires, engine warning light, typically after rain, a "
                "car wash, driving through snow. Check: pull out the lead end, shine a torch into the well, dry "
                "with compressed air.")
box("Oil_filler_neck", S, (CX + 0.04, -0.17, COVER_TOP - 0.01), (CX + 0.08, -0.13, COVER_TOP + 0.03),
    source=RB_INTAKE, note="oil filler neck held by a bolt (removed when removing the intake manifold, "
                           "renaultbook)"
                           + POLOHA, mat=mats["Ignition"],
    faults="Missing cap or seal: oil sprays over the engine, unmetered air, fluctuating revs.")
tube("Breather_crankcase", S, [(CX + 0.02, 0.08, COVER_TOP), (CX + 0.04, 0.09, 0.75), (CX + 0.08, 0.05, AIRBOX_Z[0])],
     0.008, mat=mat_hose, source=RB_COIL, level=2,
     note="crankcase breather hose (oil vapour) from the cover to the filter housing; it has to be moved aside at "
          "the coil (renaultbook)" + POLOHA,
     faults="Blocked or cracked breather: crankcase pressure pushes oil out and into the intake (oil "
             "consumption, oily filter), cracked hose = unmetered air, fluctuating revs. Check: hose flexible, no "
             "cracks, no sludge or ice inside (may freeze in frost).")
box("Oil_sump", S, (CX - 0.085, BLOCK_Y[0] + 0.015, 0.26), (CX + 0.09, BLOCK_Y[1] - 0.02, CZ - 0.06),
    note="oil sump; below it the engine undertray (removed for the exhaust manifold and thermostat, renaultbook)",
    faults="Oil leak at the sump or drain plug.", bevel=0.006)
cyl("Drain_bolt", S, (CX + 0.03, -0.06, 0.255), 0.009, 0.012, "Z", mat=mat_metal, note="oil drain plug" + POLOHA)
box("Cover_timing", S, (CX - 0.11, BLOCK_Y[0] - 0.035, CZ - 0.07), (CX + 0.11, BLOCK_Y[0], HEAD_TOP + 0.02),
    source=MR, note="timing belt cover on the right; the belt drives the single camshaft and the water pump",
    faults="Timing belt under the cover: jumped tooth = the engine will not run, stalls or has no power, unusual "
            "noise; broken = bent valves (interference engine). Replacement by both km and age (Dacia). Check: "
            "date of last replacement in the service book.", bevel=0.01)
cyl("Water_pump", "Cooling", (CX - 0.05, BLOCK_Y[0] - 0.02, CZ + 0.10), 0.04, 0.025, "Y",
    note="water pump under the timing cover" + POLOHA,
    faults="Leak or bearing play; a seized pump tears the timing belt.")
cyl("Pulley_crankshaft", S, (CX, BLOCK_Y[0] - 0.05, CZ), 0.06, 0.02, "Y", mat=mat_metal,
    note="crankshaft pulley (accessory belt)", faults="Delaminated damper rubber: noise, "
                                                                     "vibration.")
cyl("Flywheel", S, (CX, 0.115, CZ), 0.14, 0.02, "Y", mat=mat_metal,
    note="flywheel in the clutch bell housing; its teeth are read by the speed (TDC) sensor",
    faults="Damaged teeth or magnetised swarf at the sensor: faulty speed signal, stalling.")
tube("Accessory_belt", S, [(CX, -0.27, CZ - 0.06), (0.43, -0.27, 0.40), (0.30, -0.27, 0.60),
                                (CX - 0.06, -0.27, CZ), (CX, -0.27, CZ - 0.06)], 0.005, mat=mat_hose,
     note="poly-V belt crankshaft -> alternator and power steering pump (pump = Chassis)",
     faults="Squealing in the wet or in frost (slipping), snapped belt = no charging and heavy steering.")
cyl("Oil_filter", S, (CX + 0.145, -0.08, 0.45), 0.038, 0.08, "X", mat=mats["Electrics"],
    note="oil filter on the front side of the block" + POLOHA, faults="Leaking O-ring after replacement.")
tube("Dipstick_oil", S, [(CX + 0.11, -0.13, 0.40), (CX + 0.13, -0.13, 0.62), (CX + 0.16, -0.15, 0.72),
                        (CX + 0.23, -0.16, 0.765)], 0.005,
     source=RB_KNOCK, level=2,
     note="dipstick guide tube at the front, attached to the intake manifold; the knock sensor is reached through "
          "it (renaultbook)"
          + POLOHA,
     faults="Check the oil at every refuelling: the car burns it (D4F normally up to 0.5 l / 10 000 km). Between "
             "the min and max marks is about 1 l.")
cyl("Dipstick_oil_grip", S, (CX + 0.235, -0.16, 0.775), 0.014, 0.02, "Z", mat=mats["Ignition"], note="yellow dipstick handle")
box("Label_engine", S, (CX + 0.105, 0.0, 0.47), (CX + 0.108, 0.05, 0.49), mat=mat_metal, source=RB_ENGINE, level=2,
    note="engine label on the block under the intake manifold: type (D4F 732/734), letter B = LPG (renaultbook)" + POLOHA)
box("Mount_engine_right", S, (CX - 0.01, -0.36, 0.62), (CX + 0.07, -0.28, 0.68), mat=mat_rubber,
    note="right mounting (bracket on the head by the timing gear, renaultbook 'cylinder head mounting support')" + POLOHA,
    faults="Worn-out bushing: thumps when pulling away and changing gear, the engine rocks more and strains the "
            "wiring and connectors.")
box("Mount_gearbox_left", S, (0.11, 0.42, 0.54), (0.19, 0.50, 0.60), mat=mat_rubber,
    note="left mount on the gearbox" + POLOHA, faults="Worn-out bushing: thumps when changing gear.")
tube("Link_engine_rear", S, [(0.12, 0.08, 0.28), (-0.14, 0.08, 0.22)], 0.015, smooth=False, mat=mat_rubber,
     note="rear torque rod engine -> subframe" + POLOHA,
     faults="Worn-out bush: tapping when pulling away, the engine rocks more (strains cables, grounds).")

# =============================================================================
# COOLING
# =============================================================================
S = "Cooling"
box("Radiator", S, (0.672, -0.255, 0.271), (0.688, 0.255, 0.669), level=2,
    source=f"core 510 x 398 x 16 mm, necks 35 mm: {NISSENS} (Logan II 1.2 from 10.2012)",
    note="aluminium radiator core; access: front bumper",
    faults="Blocked fins (insects, snow, mud), cracked plastic tank: overheating.")
box("Radiator_chamber_left", S, (0.665, 0.255, 0.26), (0.695, 0.29, 0.68), mat=mat_rubber, note="plastic tank on the left")
box("Radiator_chamber_right", S, (0.665, -0.29, 0.26), (0.695, -0.255, 0.68), mat=mat_rubber, note="plastic tank on the right")
cyl("Fan", S, (0.63, 0.0, 0.47), 0.16, 0.04, "X", note="electric fan behind the radiator (fuse Ef12 40 A)",
    faults="Does not switch on (relay, fuse, temperature sensor): overheating in queues.")
box("Fan_cover", S, (0.645, -0.25, 0.28), (0.665, 0.25, 0.66), mat=mat_rubber, note="fan shroud")
box("Water_chamber_thermostat", S, (0.19, 0.10, 0.565), (0.29, 0.15, 0.615), source=RB_THERMO,
    note="water chamber with thermostat; the thermostat is in the water chamber (renaultbook), side and position "
         "estimated; access: engine undertray, filter housing, drain the coolant",
    faults="Thermostat stuck open: the engine does not warm up in winter, the ECU keeps a rich mixture and the "
            "LPG reducer gets cold water = it may freeze and the car jerks on LPG. Check: after 10 km of driving "
            "in winter the temperature needle does not reach the middle, the top radiator hose is warm right from "
            "the start.")
box("Expansion_tank", S, (0.38, -0.60, 0.55), (0.52, -0.44, 0.72), note="expansion tank at the right front" + POLOHA,
    faults="Cracked tank or faulty cap: coolant loss, air in the system (cold heating, cold LPG reducer).")
cyl("Cap_expansion_tank", S, (0.45, -0.52, 0.73), 0.025, 0.02, "Z", mat=mat_rubber, note="cap (do not unscrew on a hot engine)")
tube("Hose_upper", S, [(0.29, 0.13, 0.59), (0.38, 0.20, 0.56), (0.55, 0.24, 0.60), (0.665, 0.24, 0.62)], 0.0175,
     mat=mat_hose, note="top hose: water chamber -> radiator (neck 35 mm per Nissens)",
     faults="Cracked hose or loose clip: coolant leak, steam from under the bonnet.")
tube("Hose_lower", S, [(0.665, -0.24, 0.30), (0.45, -0.24, 0.30), (0.25, -0.22, 0.32), (0.10, -0.20, 0.40)], 0.0175,
     mat=mat_hose, note="bottom hose: radiator -> pump inlet at the right rear (route estimated)",
     faults="Cracked hose: coolant leak.")
tube("Hose_expansion", S, [(0.45, -0.44, 0.56), (0.45, -0.30, 0.42), (0.45, -0.24, 0.31)], 0.006, mat=mat_hose,
     note="hose from the expansion tank to the bottom hose (route estimated)")
tube("Hose_heater_supply", S, [(0.19, 0.14, 0.60), (0.0, 0.12, 0.66), (-0.30, 0.0, 0.62), (-0.58, -0.05, 0.60)],
     0.009, mat=mat_hose, note="hose to the heater matrix; a branch from it to the LPG reducer",
     faults="Leak: coolant loss, sweet smell in the cabin, misted windows.")
tube("Hose_heater_outlet", S, [(0.19, 0.11, 0.58), (0.0, 0.08, 0.64), (-0.30, -0.06, 0.60), (-0.58, -0.10, 0.58)],
     0.009, mat=mat_hose, note="hose from the heater matrix back to the engine; into it the return from the LPG "
                               "reducer")

# =============================================================================
# FUEL AND INTAKE
# =============================================================================
S = "Fuel_Intake"
box("Air_filter_housing", S, (0.10, -0.22, AIRBOX_Z[0]), (0.42, 0.06, AIRBOX_Z[1]), source=RB_AIRBOX, level=2,
    note="the air filter housing sits on the head cover (prised off the cover, then pushed to the right to "
         "release it from the throttle body; renaultbook). Below it: coil, spark plugs, TDC sensor, starter, "
         "throttle. Element under a lid held by bolts; housing size estimated",
    faults="Wet or snow-clogged element: the engine chokes, loss of power, warning light (intake pressure out of "
            "range). Check: undo the lid bolts, pull out the element - dry, free of snow and ice, not black.", bevel=0.01)
box("Air_filter_element", S, (0.14, -0.20, AIRBOX_Z[0] + 0.03), (0.38, 0.04, AIRBOX_Z[0] + 0.07), mat=mat_rubber,
    note="filter element (replace every 15 000 km)", faults="Clogged: less power; damp from snow: chokes the engine.")
tube("Air_filter_outlet", S, [(0.38, 0.05, AIRBOX_Z[0]), (0.43, 0.165, 0.72), (0.43, 0.165, 0.62), (0.43, 0.13, 0.60)],
     0.028, mat=mat_hose, source=RB_AIRBOX, level=1,
     note="outlet from the housing onto the throttle body, secured by a clip (renaultbook); shape estimated",
     faults="Loose clip or cracked rubber: unmetered air after the filter.")
tube("Intake_snorkel", S, [(0.42, -0.10, 0.81), (0.58, -0.11, 0.80), (0.72, -0.12, 0.76)], 0.03, mat=mat_hose,
     source=RB_AIRBOX, level=2,
     note="intake 'breather' from the filter housing to the front panel (renaultbook); so air is drawn from the "
          "front behind the grille above the radiator - when driving in snow, snow goes in here" + POLOHA,
     faults="Ingested snow: when driving through snow, snow may clog and wet the element = the car loses power, "
             "recovers after standing. Check: right after the event open the filter housing, look for snow, "
             "water, ice.")
box("Intake_inlet_grille", S, (0.71, -0.16, 0.74), (0.73, -0.08, 0.78), mat=mat_rubber, source=RB_AIRBOX,
    note="intake inlet in the front panel" + POLOHA)
box("Intake_plenum", S, (0.40, -0.20, 0.50), (0.47, 0.06, 0.66), source=RB_INTAKE, level=2,
    note="plastic intake manifold at the front (towards the radiator): bolted to the head and to the head cover, "
         "carries the MAP and air temperature sensors, the fuel rail, the dipstick and HT leads (renaultbook). "
         "Side derived: knock sensor at the front behind the dipstick, exhaust manifold at the rear by the brake "
         "booster",
    faults="Leaking intake gasket or cracked manifold: unmetered air, fluctuating idle speed, stalling when "
            "lifting off the throttle. Check: listen for hissing with the engine running.", bevel=0.01)
for i, y in enumerate(CYL_Y, 1):
    tube(f"Intake_runner_{i}", S, [(0.44, y, 0.55), (0.40, y, 0.665), (0.34, y, 0.645), (0.322, y, 0.625)], 0.017,
         note=f"intake runner of cylinder {i}; it holds the LPG gas nozzle and the petrol injector")
tube("Fuel_rail", S, [(0.355, -0.20, 0.685), (0.355, 0.08, 0.685)], 0.009, smooth=False, mat=mat_metal,
     source=RB_FUEL, level=2,
     note="fuel rail on the intake manifold; pressure 3.5 bar when running, flow 80-120 l/h (renaultbook); "
          "access: filter housing, intake manifold",
     faults="Low pressure (weak pump, clogged filter): the engine has no power under load and uphill, jerks on "
             "petrol. Check: at a workshop with a pressure gauge on the supply - it should be 3.5 bar and steady.")
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Injector_{i}", S, (0.35, y, 0.665), 0.008, 0.05, "Z", source=RB_FUEL, level=2,
        note=f"petrol injector of cylinder {i}, held in the rail by a clip; always fit new O-rings and clips after "
             "removal (renaultbook). Do not test with 12 V directly.",
        faults="Clogged or leaking injector: one cylinder misfires on petrol (it may run well on LPG). Check: at "
                "idle, with a stethoscope/screwdriver on the body - a regular ticking on all four.")
# 50 l: two boxes stacked (main body + raised part under the seat), 1 mm overlap.
box("Fuel_tank", S, (-2.42, -0.25, 0.215), (-1.78, 0.47, 0.315), source=f"capacity 50 l: {AD}; shape estimated",
    level=2, note="steel/plastic tank under the rear bench; removal needs two people, via the right rear wheel "
                  "(renaultbook)",
    faults="Rust or leak. Dirt on the bottom: clogs the pump strainer.", bevel=0.02)
box("Fuel_tank_dome", S, (-2.30, -0.10, 0.314), (-1.90, 0.40, 0.334), source=f"capacity 50 l: {AD}; shape estimated",
    level=2, note="upper part of the tank with the pump module", bevel=0.02)
cyl("Fuel_pump_module", S, (-2.05, 0.15, 0.355), 0.06, 0.05, "Z", source=RB_TANK, level=2,
    note="pump module with float; access from the cabin: remove the rear bench cushion, fold back the carpet, "
         "service opening (renaultbook)" + POLOHA,
    faults="Weakening pump or clogged strainer: no power under load on petrol, jerks uphill, stalls; runs on LPG "
            "(petrol is not needed on LPG). Check: after turning the key it should buzz for 1-2 s; connector on "
            "the module (corrosion); fuse and relay Er3 in the engine bay fuse box.")
box("Hatch_pump", S, (-2.13, 0.07, 0.38), (-1.97, 0.23, 0.385), mat=mat_metal, source=RB_TANK,
    note="service hatch in the floor under the seat")
cyl("Fuel_filter", S, (-1.60, -0.45, 0.22), 0.03, 0.12, "X", note="fuel filter in the line under the floor "
                                                                     "(position estimate; on some versions it is "
                                                                     "only in the module)", faults="Clogged filter: loss of power on petrol under load.")
tube("Fuel_line", S, [(-2.05, 0.15, 0.38), (-1.76, -0.45, 0.23), (-0.55, -0.45, 0.22),
                            (-0.10, -0.32, 0.70), (0.36, -0.30, 0.70), (0.355, -0.21, 0.685)], 0.004, mat=mat_metal,
     source=RB_FUEL, note="fuel feed to the rail (renaultbook mentions only a feed, no return); route estimate",
     faults="Pinched, rusted-through or leaking quick couplings: loss of pressure, smell of petrol.")
tube("Filler_pipe_petrol", S, [(-2.36, -0.22, 0.29), (-2.70, -0.60, 0.50), (-2.95, -0.82, 0.78)], 0.02,
     source=RB_TANK, level=2, note="filler pipe on the right (removal via the right rear wheel, renaultbook)")
cyl("Filler_neck_petrol", S, (-2.95, -0.84, 0.78), 0.025, 0.04, "Y", source=RB_TANK, note="neck under the cap at the right rear")
cyl("Canister_vapour", S, (0.55, -0.66, 0.45), 0.05, 0.18, "Z", source=RB_EVAP, level=2,
    note="activated charcoal canister behind the right front wing (removal: take off the right front wing, "
         "renaultbook)"
         + POLOHA, faults="Soaked with petrol (overfilling the tank): smell, rich mixture.")
cyl("Valve_breather_canister", S, (0.47, -0.18, 0.69), 0.015, 0.04, "X", source=RB_EVAP,
    note="canister purge solenoid valve (switched by the ECU), hose to the intake" + POLOHA,
    faults="Stuck open: rich mixture, hard starting after refuelling, fluctuating idle.")
tube("Hose_breather_tank", S, [(-2.10, -0.20, 0.33), (-1.0, -0.42, 0.24), (0.40, -0.62, 0.30), (0.55, -0.66, 0.36)],
     0.004, mat=mat_hose, note="vapour line from the tank to the canister (route estimate)")
tube("Hose_purge", S, [(0.55, -0.66, 0.54), (0.50, -0.40, 0.66), (0.47, -0.20, 0.69), (0.46, -0.15, 0.66)], 0.004,
     mat=mat_hose, source=RB_INTAKE, note="canister -> valve -> intake manifold (renaultbook: 'gasoline vapor "
                                          "ventilation pipe' on the intake)")
tube("Hose_vacuum_booster", S, [(0.44, 0.05, 0.665), (0.30, 0.20, 0.72), (0.0, 0.30, 0.74), (-0.20, 0.33, 0.75),
                                     (-0.33, 0.30, 0.76)], 0.007, mat=mat_hose, source=RB_EXHMAN,
     note="vacuum from the intake to the brake booster (Chassis); runs round the exhaust manifold (renaultbook)",
     faults="Cracked hose: hard brake pedal and unmetered air = high/fluctuating revs, stalling.")

# =============================================================================
# LPG (factory Landi Renzo; component rules from the Landi Renzo OMEGAS handbook)
# =============================================================================
S = "LPG"
bpy.ops.mesh.primitive_torus_add(major_radius=0.195, minor_radius=0.105, location=(-3.20, 0.0, 0.36),
                                 major_segments=48, minor_segments=16)
t = bpy.context.active_object
t.name = "LPG_tank"
c.link(t, cols[S])
t.data.materials.append(mats[S])
put(t, S, f"32 l (usable volume): {AD_LPG}; in place of the spare wheel: {LARGUS_GPL}, INTERFACES.md; size "
          "estimate",
    "toroidal steel tank in the spare wheel well; geometrically ~42 l, filled to 80 % = ~34 l",
    "Corrosion (the Logan I had a recall), leak. Check: smell of gas by the boot.", None, 2)
box("LPG_multivalve", S, (-3.13, -0.04, 0.44), (-3.05, 0.04, 0.48), mat=mat_metal, source=LR_HB,
    note="multivalve on the tank: filling, outlet, level gauge, relief valve, outlet solenoid (the Landi Renzo "
         "manual states two solenoids: in the tank and at the reducer); access: boot, floor, cover" + POLOHA,
    faults="Faulty solenoid coil or connector (damp in the spare wheel well, snow, water): no gas flows, the car "
            "jerks on LPG and switches to petrol. Check: connector on the multivalve dry; no water in the well; "
            "level gauge reads.")
box("LPG_cover_multivalve", S, (-3.15, -0.06, 0.43), (-3.03, 0.06, 0.50), mat=mat_rubber,
    note="gas-tight multivalve cover vented to the outside under the car")
tube("LPG_breather_cover", S, [(-3.09, 0.06, 0.45), (-3.05, 0.10, 0.30), (-3.05, 0.10, 0.20)], 0.012, mat=mat_hose,
     note="cover vent hose under the floor")
tube("LPG_filler_line", S, [(-3.09, -0.06, 0.45), (-2.95, -0.50, 0.45), (-2.95, -0.80, 0.72)], 0.004, mat=mat_copper,
     note="filling line from the neck to the multivalve (route estimate)")
cyl("LPG_filler_neck", S, (-2.95, -0.84, 0.72), 0.018, 0.04, "Y", mat=mat_metal,
    note="LPG filler neck; assumption: under the fuel flap next to the petrol neck (not verified)")
tube("LPG_line", S, [(-3.09, 0.0, 0.44), (-2.80, -0.50, 0.24), (-0.55, -0.50, 0.24), (-0.30, -0.50, 0.45),
                       (-0.22, -0.48, 0.52)], 0.004, mat=mat_copper, note="liquid gas line under the floor on the "
                                                                          "right to the engine bay (route estimate)", faults="Dented or corroded line: too little gas, jerking.")
box("LPG_solenoid_valve", S, (-0.26, -0.51, 0.50), (-0.20, -0.46, 0.56), mat=mat_metal, source=LR_HB,
    note="solenoid valve with liquid-phase filter before the reducer (second valve, Landi Renzo manual)"
         + POLOHA,
    faults="Coil without voltage or clogged liquid-phase filter (insert in the valve): the car jerks on LPG "
            "under load and switches to petrol. Check: with LPG switched on the coil clicks and is magnetic (a "
            "screwdriver sticks to it); connector dry.")
box("LPG_reducer", S, (-0.18, -0.50, 0.52), (-0.06, -0.38, 0.64), source=LR_HB,
    note="Landi Renzo reducer (vaporiser) heated by engine coolant; connected to the heater circuit" + POLOHA,
    faults="When it gets no hot water (air in the circuit, thermostat stuck open, clogged hose), the gas does "
            "not evaporate and the reducer freezes: jerking on LPG, mainly in winter and in the wet. Worn "
            "diaphragm: fluctuating pressure, jerking. Check: running on LPG, both water hoses to the reducer "
            "must be warm; the reducer must not be sweating or frosted; drain the oily deposits (tar) per the "
            "service schedule.")
cyl("LPG_reducer_sensor_temperature", S, (-0.12, -0.38, 0.62), 0.007, 0.03, "Y", mat=mats["Engine_control"],
    note="reducer temperature sensor (the LPG ECU uses it to switch from petrol to gas)" + POLOHA,
    faults="Faulty sensor: does not switch to LPG or switches too early when cold = jerking.")
tube("LPG_hose_cooling_supply", S, [(-0.30, 0.0, 0.62), (-0.25, -0.30, 0.62), (-0.12, -0.44, 0.645)], 0.007,
     mat=mat_hose, source=LR_HB, note="branch from the heater hose to the reducer")
tube("LPG_hose_cooling_outlet", S, [(-0.12, -0.44, 0.515), (-0.25, -0.30, 0.56), (-0.30, -0.06, 0.60)], 0.007,
     mat=mat_hose, source=LR_HB, note="back from the reducer to the heater return hose")
tube("LPG_hose_reducer_filter", S, [(-0.06, -0.44, 0.60), (0.20, -0.40, 0.72), (0.44, -0.30, 0.72)], 0.008,
     mat=mat_hose, source=LR_HB, note="gas phase from the reducer to the filter (max 70 cm per the manual)")
cyl("LPG_filter", S, (0.47, -0.30, 0.72), 0.025, 0.07, "X", source=LR_HB,
    note="gas-phase filter between the reducer and the rail (close to the rail, max 25 cm)" + POLOHA,
    faults="Clogged filter: jerks on LPG under load and at higher revs, runs on petrol. Check: date of "
            "replacement (usually at every LPG service inspection); replace the insert.")
box("LPG_sensor_pressure", S, (0.50, -0.27, 0.70), (0.53, -0.24, 0.73), mat=mats["Engine_control"], source=LR_HB,
    note="gas pressure and intake vacuum sensor (for the LPG ECU)" + POLOHA,
    faults="Faulty sensor or cracked vacuum hose: wrong gas metering, jerking.")
tube("LPG_hose_filter_rail", S, [(0.505, -0.30, 0.72), (0.50, -0.20, 0.66), (0.49, -0.15, 0.62)], 0.008, mat=mat_hose,
     note="filter -> injector rail")
box("LPG_rail_injectors", S, (0.47, -0.15, 0.60), (0.51, 0.01, 0.64), source=LR_HB,
    note="Landi Renzo rail of 4 gas injectors on the intake manifold" + POLOHA,
    faults="Worn or gummed-up injectors (tar from the gas): jerking, uneven running on LPG, worse when cold. "
            "Check: regular ticking at idle on LPG; a workshop cleans or replaces them.")
for i, y in enumerate(CYL_Y, 1):
    cyl(f"LPG_nozzle_{i}", S, (0.40, y, 0.69), 0.005, 0.02, "Z", mat=mat_metal,
        note=f"gas nozzle in the intake runner of cylinder {i}" + POLOHA)
    tube(f"LPG_small_hose_{i}", S, [(0.49, -0.07 + 0.03 * (2 - i), 0.64), (0.45, y, 0.71), (0.40, y, 0.70)], 0.003,
         mat=mat_hose, note=f"hose from injector to nozzle of cylinder {i}",
         faults="Cracked or slipped-off hose: one cylinder misfires on LPG.")
box("LPG_ECU", S, (0.20, -0.60, 0.62), (0.32, -0.57, 0.74), source=LR_HB,
    note="Landi Renzo LPG control unit; per the manual in the engine bay away from heat and water, mounted "
         "vertically on the body" + POLOHA,
    faults="Moisture in the connector, bad earth: LPG cut-outs, switching to petrol. Check: connector, ground.")
conn("LPG_connector_ECU", (0.26, -0.585, 0.755), size=(0.06, 0.02, 0.02), system=S, faults=CONN_FAULTS,
     note="main LPG ECU connector")
tube("LPG_harness", S, [(0.26, -0.585, 0.765), (0.30, -0.40, 0.76), (0.49, -0.07, 0.66)], 0.006, mat=mat_harness,
     note="harness LPG ECU -> injectors, sensors; the LPG ECU disconnects the petrol injectors and sends their "
          "signal",
     faults="Chafed harness or injector connectors: misfiring on one fuel.")
tube("LPG_harness_multivalve", S, [(0.26, -0.585, 0.62), (-0.20, -0.55, 0.45), (-0.55, -0.52, 0.26),
                                   (-2.80, -0.52, 0.26), (-3.09, -0.02, 0.48)], 0.004, mat=mat_harness,
     note="wire to the multivalve solenoid along the gas line", faults=CONN_FAULTS)
tube("LPG_harness_switch", S, [(0.26, -0.585, 0.74), (-0.20, -0.30, 0.82), (-0.58, -0.10, 0.82),
                                (-0.90, -0.02, 0.62), (-1.30, 0.045, 0.49)], 0.004, mat=mat_harness,
     note="wire into the cabin to the LPG_switch changeover switch (Body, centre tunnel between the gear lever "
          "and the handbrake per the Dacia manual); route estimate")

# =============================================================================
# IGNITION (one coil block, 4 HT leads, 4 plugs)
# =============================================================================
S = "Ignition"
box("Ignition_coil", S, (0.17, 0.10, 0.62), (0.27, 0.14, 0.72), source=RB_COIL,
    note="coil pack with 4 HT outputs (OE 8200702693), on the head under the filter housing by the breather hose "
         "(renaultbook); end of the head estimate. Access: battery negative off, remove the filter housing, pull "
         "off the HT leads BY THEIR END FITTINGS, unplug the connector (1), move the breather hose (2) aside, "
         "undo the screws (3); on the Twingo D4F there are 3 Torx T30 screws (oscaro)",
    faults="Cracked body or moisture: the spark jumps elsewhere, jerking under load and uphill, worse in the "
            "wet, flashing warning light (misfire). Check: in the dark with the engine running spray the coil and "
            "leads with water mist - visible sparking = faulty; look for cracks and brown/white tracking marks; "
            "connector free of corrosion.")
for k, z in enumerate((0.64, 0.66, 0.68, 0.70)):
    cyl(f"Coil_outlet_{k + 1}", S, (0.22, 0.095, z), 0.008, 0.012, "Y", mat=mat_rubber,
        note="coil HT output (tower for the lead)")
conn("Connector_coil", (0.25, 0.12, 0.73), size=(0.03, 0.02, 0.02), system=S, source=RB_COIL,
     note="coil connector (1) per renaultbook", faults=CONN_FAULTS)
LEAD_ORDER = {1: 0.64, 2: 0.66, 4: 0.68, 3: 0.70}   # OSCARO: lead 1 -> cyl 1, 2 -> 2, 3 -> 4, 4 -> 3
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Spark_plug_{i}", S, (CX, y, 0.645), 0.006, 0.09, "Z", mat=mat_metal, source=RB_PLUGS,
        note=f"spark plug of cylinder {i}: 14 mm spanner (Ele. 1382-01), tighten to 23 Nm, NGK gap 0.65 +-0.05 mm "
             "(renaultbook); access: filter housing cover with the intake, pull off the HT end fittings",
        faults="Worn or oil-fouled spark plug: misfiring under load, on LPG sooner (gas needs a stronger spark). "
                "Check: unscrew, compare all 4 - oily black = that cylinder burns oil, burnt white = lean "
                "mixture; gap with a feeler gauge.")
    cyl(f"HT_boot_{i}", S, (CX, y, 0.722), 0.011, 0.046, "Z", mat=mat_rubber, source=RB_PLUGS,
        note=f"HT lead end fitting of cylinder {i}; on fitting apply a 2 mm bead of fluorine grease 82 00 168 855",
        faults="Damp or cracked end fitting: spark jumps to the head, misfiring in the wet.")
    zc = LEAD_ORDER[i]
    tube(f"HT_lead_{i}", S, [(0.22, 0.095, zc), (0.20 + 0.01 * i, 0.07, 0.745), (0.20 + 0.01 * i, (0.07 + y) / 2, 0.75),
                              (CX, y, 0.748)], 0.0035, mat=mat_wire, source=OSCARO,
         note=f"HT lead to cylinder {i}; order on the coil (D4F Twingo): lead 1 -> cyl. 1, 2 -> cyl. 2 (red ring), "
              "3 -> cyl. 4 (green), 4 -> cyl. 3 (yellow); route over the cover estimate",
         faults="Insulation breakdown in the wet, increased resistance: misfiring of this cylinder, warning "
                 "light. Check: cracks, grease, lead resistance with an ohmmeter (compare with each other); "
                 "replace as a full set.")
box("Bracket_HT_lead", S, (0.19, -0.10, 0.74), (0.25, -0.08, 0.755), mat=mat_rubber, note="HT lead holder on the cover" + POLOHA)

# =============================================================================
# ENGINE CONTROL (ECU, sensors, actuators, harness, connectors)
# =============================================================================
S = "Engine_control"
SENSORS_SRC = f"D4F parts list: {RB_COMP}"
box("ECU", S, (0.08, 0.56, 0.55), (0.25, 0.60, 0.73), source=f"{RB_ECU}; position estimate",
    note="engine control unit; removal: prepare it for repair with diagnostics, battery negative off, unplug the "
         "connectors (1), tighten the nuts (2) to 8 Nm (renaultbook); after replacement calibrate with "
         "diagnostics. Position on the left by the battery is an estimate",
    faults="Water or salt in the connectors (front left, where snow is thrown), bad earth: random cutting out, "
            "nonsensical faults. Check: connectors dry, free of corrosion; engine and battery ground tight.")
conn("Connector_ECU_A", (0.125, 0.58, 0.745), size=(0.06, 0.035, 0.03), source=RB_ECU, faults=CONN_FAULTS,
     note="ECU connector, engine side (number and layout of connectors estimate)")
conn("Connector_ECU_B", (0.205, 0.58, 0.745), size=(0.06, 0.035, 0.03), source=RB_ECU, faults=CONN_FAULTS,
     note="ECU connector, vehicle side (pedal, OBD, immobiliser, relays)")
TRUNK = [(0.125, 0.58, 0.76), (0.24, 0.42, 0.62), (0.34, 0.22, 0.58), (0.49, 0.12, 0.52), (0.49, -0.08, 0.50),
         (0.49, -0.20, 0.50)]
tube("Harness_engine", S, TRUNK, 0.012, mat=mat_harness,
     note="main trunk of the engine harness: ECU -> in front of the intake manifold; branches to sensors and "
          "connectors",
     faults="Insulation chafed on an edge or on the engine, which rocks on its bushings: intermittent contact, "
             "cutting out over bumps. Check: run your hand along the whole route, look for chafed spots and "
             "partly broken wires.")
REAR = [(0.24, 0.42, 0.62), (0.10, 0.20, 0.71), (0.09, -0.15, 0.71)]
tube("Harness_engine_rear", S, REAR, 0.008, mat=mat_harness,
     note="rear branch along the head (coil, lambda sensors); the lambda leads run along the head (renaultbook)",
     faults="Leads above the exhaust manifold: insulation burnt by heat.")

cyl("Throttle_body", S, (0.43, 0.095, 0.60), 0.035, 0.06, "Y", source=f"{RB_THROTTLE}; {PIERBURG}", level=2,
    note="motorised throttle body (Pierburg 7.03703.00.0, OE 8200285017 / 161202859R) at the left end of the "
         "intake manifold; access: battery negative off, filter housing, connector, screws (1) - tighten to 9 Nm; "
         "after fitting calibrate and initialise with diagnostics (renaultbook)",
    faults="Carboned-up throttle body (oil vapour from the breather): fluctuating idle speed, stalling when "
            "stopping, loss of power, warning light; faulty motor or position sensor = limp-home mode (the car "
            "only does ~1500 rpm). Check: with the filter housing off shine a light into the throttle body - "
            "black deposit; clean with carburettor cleaner with the ignition off, do not force the flap by hand; "
            "then adaptation with diagnostics.")
cyl("Throttle_body_neck", S, (0.43, 0.095, 0.60), 0.020, 0.062, "Y", mat=mat_metal, source=PIERBURG, level=2,
    note="throttle bore 40 mm (Pierburg)")
box("Throttle_body_motor", S, (0.455, 0.07, 0.62), (0.49, 0.12, 0.66), source=PIERBURG, level=2,
    note="housing of the throttle motor and position sensor (two potentiometers)" + POLOHA)
conn("Connector_throttle_body", (0.475, 0.095, 0.675), source=RB_THROTTLE, level=1, faults=CONN_FAULTS,
     note="throttle body connector (6 wires: motor + 2 position sensors, count estimated)")
branch("Harness_to_throttle_body", (0.49, 0.12, 0.52), (0.475, 0.095, 0.665))

# Crank / TDC sensor on top-front of the bell housing, reading the flywheel teeth.
P0, P1 = (0.333, 0.12, 0.513), (0.355, 0.12, 0.535)
rod("Sensor_TDC", S, P0, P1, 0.009, source=f"{RB_CKP}; {SENSORS_SRC}",
    note="engine speed and top dead centre sensor (inductive), reads the flywheel teeth; position on top at the "
         "front of the clutch bell housing is an estimate (renaultbook only: access after removing the filter "
         "housing, unclip the harness from the holder (1), connector (2), screws (3); after replacement "
         "initialise with diagnostics). Caution: one service website places it by the timing belt on the D4F",
    faults="Faulty sensor, play in the holder or metal filings on the face: the engine suddenly dies while "
            "driving and does not restart, the rev counter stays at zero when cranking; often it runs again after "
            "warming up and cooling down. Check: connector and cable along the bell housing (chafing, oil), "
            "sensor face clean, screws tight; winding resistance with an ohmmeter (compare with a new part).")
conn("Connector_sensor_TDC", (0.37, 0.12, 0.56), size=(0.02, 0.02, 0.02), source=RB_CKP, faults=CONN_FAULTS,
     note="TDC sensor connector (2) - renaultbook")
tube("Cable_sensor_TDC", S, [(0.355, 0.12, 0.535), (0.37, 0.12, 0.55), (0.37, 0.12, 0.55)], 0.003, smooth=False,
     mat=mat_harness, note="short sensor lead")
branch("Harness_to_sensor_TDC", (0.34, 0.22, 0.58), (0.37, 0.12, 0.57), source=RB_CKP,
       note="branch to the TDC sensor unclipped from the holder (1) (renaultbook)")

box("Sensor_pressure_intake", S, (0.42, -0.04, 0.66), (0.45, -0.01, 0.68), source=f"{RB_INTAKE}; {SENSORS_SRC}", level=2,
    note="manifold absolute pressure sensor (MAP) on the intake manifold; access: filter housing" + POLOHA,
    faults="Faulty MAP, cracked seal or ice/water in the intake: the engine has no power or runs over-rich "
            "(black smoke), stalls, warning light (P0105-P0108). Check: connector, sensor firmly seated in the "
            "manifold, O-ring intact.")
conn("Connector_MAP", (0.435, -0.025, 0.69), size=(0.02, 0.015, 0.015), source=RB_INTAKE, faults=CONN_FAULTS,
     note="MAP connector ('intake manifold vacuum sensor connector', renaultbook)")
branch("Harness_to_MAP", (0.49, -0.08, 0.50), (0.435, -0.025, 0.69))
cyl("Sensor_temperature_air", S, (0.44, 0.04, 0.665), 0.008, 0.03, "Z", source=f"{RB_INTAKE}; {SENSORS_SRC}", level=2,
    note="intake air temperature sensor, separate on the intake manifold (renaultbook has a separate connector)" + POLOHA,
    faults="Faulty: harder starting and running in frost, wrong mixture. Check: connector; after a cold night "
            "diagnostics should show air temperature ≈ coolant temperature.")
conn("Connector_temperature_air", (0.44, 0.04, 0.69), size=(0.018, 0.015, 0.015), source=RB_INTAKE, faults=CONN_FAULTS)
branch("Harness_to_temperature_air", (0.49, 0.12, 0.52), (0.44, 0.04, 0.69))

cyl("Sensor_temperature_fluid", S, (0.30, 0.12, 0.58), 0.008, 0.03, "X", source=f"{RB_CTS}; {SENSORS_SRC}",
    note="coolant temperature sensor screwed into the block (renaultbook), by the water housing (position "
         "estimate); access: battery negative off, filter housing, connector; new seal, then bleed the cooling "
         "system",
    faults="Reads wrong (e.g. always cold): rich mixture, black smoke, consumption, stalls and starts badly when "
            "warm; reads hot: will not start when cold. Check: connector; with diagnostics the temperature after "
            "a night ≈ outside, after a drive ~90 °C.")
conn("Connector_temperature_fluid", (0.32, 0.12, 0.58), size=(0.015, 0.02, 0.02), source=RB_CTS, faults=CONN_FAULTS)
branch("Harness_to_temperature_fluid", (0.34, 0.22, 0.58), (0.32, 0.12, 0.59))

cyl("Sensor_knock", S, (0.335, -0.02, 0.47), 0.015, 0.02, "X", source=f"{RB_KNOCK}; {SENSORS_SRC}", level=2,
    note="knock sensor on the front of the block behind the oil dipstick; access: disconnect the intake from the "
         "front panel, pull out the dipstick, connector; undo with a 24 mm socket (Emb. 1797), tighten to 20 Nm "
         "(renaultbook)" + POLOHA,
    faults="Faulty or loose: the ECU retards the ignition = less power, higher consumption, warning light "
            "(P0325-P0330). Check: tightened to 20 Nm, connector.")
conn("Connector_knock", (0.35, -0.02, 0.50), size=(0.015, 0.02, 0.02), source=RB_KNOCK, faults=CONN_FAULTS)
branch("Harness_to_knock", (0.49, -0.08, 0.50), (0.35, -0.02, 0.51))

cyl("Sensor_pressure_oil", S, (0.335, -0.02, 0.40), 0.012, 0.03, "X", source=SENSORS_SRC,
    note="oil pressure switch (0.9 bar) on the block at the front" + POLOHA,
    faults="Oil pressure warning light on: stop IMMEDIATELY - low oil (the car burns oil). Faulty switch: the "
            "light flashes with the oil full.")
conn("Connector_pressure_oil", (0.357, -0.02, 0.40), size=(0.012, 0.015, 0.015), faults=CONN_FAULTS)
branch("Harness_to_pressure_oil", (0.49, -0.20, 0.50), (0.36, -0.02, 0.41))

# Lambda sensors: upstream in the manifold outlet above the catalyst, downstream after it.
rod("Lambda_upper", S, (0.075, -0.10, 0.49), (0.09, -0.13, 0.54), 0.009, source=f"{RB_EXHMAN}; {SENSORS_SRC}",
    note="upper (control) lambda sensor at the manifold outlet before the catalytic converter; the cable runs "
         "along the head to connector (4) (renaultbook); lambda spanner 22 mm",
    faults="Slow or dead sensor, faulty heater: worse consumption and running, warning light (P0130-P0141); on "
            "its own it usually does not cause stalling. Unmetered air before the sensor (cracked manifold) fools "
            "it. Check: cable not burnt on the manifold, connector; with diagnostics the voltage swings 0.1-0.9 V "
            "on a warm engine.")
conn("Connector_lambda_upper", (0.09, -0.13, 0.715), source=RB_EXHMAN, faults=CONN_FAULTS,
     note="upper lambda connector on the head (renaultbook)")
tube("Cable_lambda_upper", S, [(0.09, -0.13, 0.54), (0.11, -0.14, 0.62), (0.09, -0.13, 0.705)], 0.003, mat=mat_harness,
     note="lambda cable along the head (renaultbook)")
rod("Lambda_lower", S, (0.035, -0.06, 0.345), (0.0, -0.02, 0.38), 0.009, source=SENSORS_SRC,
    note="lower (diagnostic) lambda after the catalytic converter; Euro 5 has it; exact location estimate",
    faults="Reports the catalytic converter (P0420). When ignition misfiring destroys the converter, the engine "
            "chokes and has no power - the lower sensor reveals it. Check: cable, connector.")
conn("Connector_lambda_lower", (-0.04, 0.12, 0.56), faults=CONN_FAULTS, note="lower lambda connector (position "
                                                                              "estimate)")
tube("Cable_lambda_lower", S, [(0.0, -0.02, 0.38), (-0.04, 0.05, 0.50), (-0.04, 0.12, 0.55)], 0.003, mat=mat_harness,
     note="lower lambda cable")
branch("Harness_to_lambda_lower", (0.10, 0.20, 0.71), (-0.04, 0.12, 0.57))

cyl("Sensor_speed", S, (0.10, 0.40, 0.36), 0.012, 0.04, "X", source=ESTIMATE,
    note="speed sensor on the gearbox (on an ABS car the speed may be taken from the ABS - not verified)",
    faults="No speed signal: speedometer stays still, worse idle when coasting.")
conn("Connector_speed", (0.075, 0.40, 0.36), size=(0.015, 0.02, 0.02), faults=CONN_FAULTS)
branch("Harness_to_speed", (0.24, 0.42, 0.62), (0.075, 0.40, 0.37))

for i, y in enumerate(CYL_Y, 1):
    conn(f"Connector_injector_{i}", (0.35, y + 0.015, 0.70), size=(0.02, 0.02, 0.015), source=RB_INTAKE,
         note=f"petrol injector connector of cylinder {i}; runs via the LPG ECU",
         faults="Loose or corroded: the cylinder misfires on petrol. Check: at idle unplug one at a time - the "
                 "revs must drop equally each time.")
branch("Harness_injector", (0.49, 0.12, 0.52), (0.36, -0.20, 0.71), note="injector branch along the rail")
conn("Connector_valve_canister", (0.49, -0.18, 0.69), size=(0.012, 0.015, 0.015), faults=CONN_FAULTS)
branch("Harness_to_valve_canister", (0.49, -0.20, 0.50), (0.49, -0.18, 0.68))
branch("Harness_to_coil", (0.10, 0.20, 0.71), (0.25, 0.12, 0.74))
branch("Harness_to_lambda_upper", (0.09, -0.15, 0.71), (0.09, -0.13, 0.725))

# Main relays sit in the engine-compartment fuse box left next to the battery.
for nm, xy, txt, por in (
        ("Relay_main_Er5", (0.30, 0.46), "main engine management relay Er5 (35 A) and fuse Ef11 25 A",
         "Faulty main relay: the engine suddenly dies, warning light, everything returns after a while; ECU "
         "without power. Check: swap with an identical relay from another position (e.g. Er3/Er4 only if the same "
         "type) and try."),
        ("Relay_pump_Er3", (0.34, 0.46), "fuel pump relay Er3 (20 A)",
         "Faulty pump relay: on petrol the engine dies or will not start, on LPG it may run. Check: after "
         "switching the key on listen for the pump buzzing; swap the relay.")):
    box(nm, S, (xy[0], xy[1], 0.68), (xy[0] + 0.03, xy[1] + 0.03, 0.71), source=FUSE, level=2, mat=mats[S],
        note=txt + "; in the engine bay fuse box on the left next to the battery (fuseandrelay)" + POLOHA,
        faults=por)
for nm, x, txt in (("Fuse_Ef11", 0.38, "25 A main relay fuse"),
                   ("Fuse_Ef13", 0.39, "15 A engine management system fuse")):
    box(nm, S, (x, 0.50, 0.68), (x + 0.006, 0.52, 0.70), source=FUSE, level=2, mat=mat_metal, note=txt,
        faults="Blown fuse: the engine will not run or dies. Check: pull it out and look at the wire.")

box("Grommet_bulkhead", S, (-0.60, 0.50, 0.78), (-0.56, 0.56, 0.84), mat=mat_rubber,
    note="harness grommet through the bulkhead into the cabin" + POLOHA,
    faults="Water leaking round the grommet onto the connectors under the dashboard.")
tube("Harness_to_cabin", S, [(0.205, 0.58, 0.76), (0.0, 0.58, 0.82), (-0.58, 0.53, 0.81)], 0.010, mat=mat_harness,
     note="harness ECU -> bulkhead -> cabin (pedal, OBD, immobiliser, interior fuses)")
tube("Harness_pedal_accelerator", S, [(-0.60, 0.53, 0.81), (-0.80, 0.40, 0.65), (-0.92, 0.30, 0.50)], 0.004, mat=mat_harness,
     note="to Pedal_accelerator (Body): two pedal position potentiometers",
     faults="Faulty pedal potentiometer or connector: no throttle response, limp-home mode, faults P2135/P2138. "
             "Check: connector on the pedal; with diagnostics both pedal tracks smooth.")
conn("Connector_pedal_accelerator", (-0.93, 0.30, 0.49), size=(0.02, 0.025, 0.015), faults=CONN_FAULTS,
     note="throttle pedal sensor connector (end point = interface to Pedal_accelerator)")
tube("Harness_OBD", S, [(-0.60, 0.53, 0.81), (-0.85, 0.20, 0.75), (-1.00, -0.20, 0.66), (-1.05, -0.30, 0.62)], 0.004, mat=mat_harness,
     note="to OBD_socket (Body): at the bottom of the passenger glovebox under a cap (klavkarr.com, Logan 2 "
          "2012-2016); route under the dashboard estimate")
tube("Harness_fuel_pump", S, [(-0.60, 0.53, 0.81), (-0.90, 0.60, 0.40), (-1.50, 0.62, 0.32),
                                     (-1.95, 0.40, 0.40), (-2.05, 0.19, 0.39)], 0.004, mat=mat_harness,
     note="pump supply from relay Er3 under the carpet to the module in the tank (route estimate)")
conn("Connector_fuel_pump", (-2.05, 0.19, 0.39), size=(0.025, 0.02, 0.012), source=RB_TANK,
     faults=CONN_FAULTS + " Also at the pump: corroded connector = pump runs slower, engine without power.",
     note="pump module connector under the seat (renaultbook: unplugged when removing the tank)")

# =============================================================================
# ELECTRICS
# =============================================================================
S = "Electrics"
box("Battery", S, (0.42, 0.4125, 0.50), (0.627, 0.5875, 0.69), level=2,
    source=f"50 Ah / 420 A, 207 x 175 x 190 mm (L1): {BATT} (figure from a search result; the S&S version is 60 Ah "
           f"242 mm); on the left next to the fuse box: {FUSE}",
    note="battery front left; length along X estimate",
    faults="Weak battery in frost: slow cranking, the voltage drops during starting and the ECU reports "
            "nonsense. Check: voltmeter - 12.5 V or more at rest, not below 10 V when cranking, 13.8-14.5 V with "
            "the engine running.")
cyl("Terminal_plus", S, (0.45, 0.45, 0.70), 0.012, 0.02, "Z", mat=mats["Brakes"] if "Brakes" in mats else mat_metal,
    note="positive terminal")
cyl("Terminal_minus", S, (0.45, 0.55, 0.70), 0.012, 0.02, "Z", mat=mat_ground, note="negative terminal (10 mm nut)",
    faults="Loose or oxidised terminal: the car sometimes does not start, the electronics play up. Check: pull "
            "by hand - it must not turn; clean off the white coating.")
tube("Cable_battery_minus", S, [(0.45, 0.55, 0.71), (0.40, 0.60, 0.65), (0.42, 0.62, 0.52)], 0.006, mat=mat_ground,
     source=RB_GND, level=2, note="battery ground ML on the body (renaultbook list of earthing points)" + POLOHA,
     faults="Corroded earthing point: everything electrical weaker, sensor faults. Check: voltage drop between "
             "the negative post and the body during cranking (below ~0.2 V).")
tube("Ground_strap_engine", S, [(0.30, 0.20, 0.50), (0.40, 0.45, 0.47), (0.48, 0.60, 0.45)], 0.006, mat=mat_ground,
     source=RB_GND, level=2,
     note="engine ground MHD on the left front chassis rail (renaultbook); strap engine/gearbox -> chassis rail "
          "under the battery"
          + POLOHA,
     faults="Corroded or cracked engine earth strap: sensors (TDC, temperature, MAP) measure against a bad "
             "ground = nonsensical values, jerking, cutting out, weak cranking; worse in the wet and in frost. "
             "Check: with a voltmeter between battery negative and the engine block during cranking - above ~0.3 "
             "V the ground is bad; clean the contact faces and tighten.")
tube("Ground_strap_gearbox", S, [(0.10, 0.45, 0.50), (0.08, 0.52, 0.52), (0.06, 0.59, 0.50)], 0.006,
     mat=mat_ground, note="earth strap gearbox -> body" + POLOHA,
     faults="Same as the engine ground; a cracked strap shows mainly when starting.")
box("Ground_point_MHD", S, (0.47, 0.595, 0.43), (0.50, 0.605, 0.47), mat=mat_ground, source=RB_GND, level=2,
    note="earthing point MHD on the left front chassis rail (renaultbook)" + POLOHA)
tube("Cable_starter", S, [(0.45, 0.45, 0.71), (0.45, 0.30, 0.55), (0.41, 0.10, 0.42), (0.37, 0.07, 0.405)], 0.007,
     mat=mats["Electrics"], source=RB_STARTER, note="power cable battery -> starter (nut 8 Nm)")
tube("Cable_alternator", S, [(0.395, -0.16, 0.49), (0.40, 0.05, 0.50), (0.41, 0.10, 0.42)], 0.005,
     mat=mats["Electrics"], note="alternator charging cable to the starter terminal (route estimate)")
box("Fusebox_engine", S, (0.28, 0.42, 0.58), (0.41, 0.58, 0.68), source=FUSE, level=2,
    note="fuse and relay box in the engine bay on the left next to the battery under a plastic cover "
         "(fuseandrelay); Er3 pump, Er5 main relay, Ef11, Ef13, Ef12 fan" + POLOHA,
    faults="Water under the cover (snow, car wash): corrosion of fuses and relays, random failures. Check: open "
            "the cover, it must be dry.")
box("Fusebox_cabin", S, (-0.90, 0.50, 0.55), (-0.84, 0.66, 0.70), note="fuses in the cabin on the left under the "
                                                                                 "dashboard" + POLOHA)
cyl("Alternator", S, (0.395, -0.19, 0.42), 0.065, 0.13, "Y", note="alternator at the front right, low down "
                                                                  "(estimate)",
    faults="Faulty regulator or brushes: charging warning light, low voltage - the ECU and coil then produce "
            "faults.")
cyl("Starter", S, (0.37, 0.03, 0.33), 0.04, 0.14, "Y", source=RB_STARTER,
    note="starter on the clutch bell housing at the front under the intake manifold; access from above after "
         "removing the filter housing, bolts 44 Nm (renaultbook); exact position estimate",
    faults="Worn starter: clicks, turns slowly.")
cyl("Starter_solenoid", S, (0.37, 0.065, 0.385), 0.022, 0.07, "Y", note="starter solenoid with terminals")

# =============================================================================
# CLUTCH AND GEARBOX
# =============================================================================
S = "Clutch_Gearbox"
bell = bpy.data.meshes.new("Housing_clutch")
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.16, radius2=0.13, depth=0.10)
for v in bm.verts:
    v.co = Vector((v.co.x + CX, v.co.z + 0.15, v.co.y + CZ))
bm.to_mesh(bell)
bm.free()
o = bpy.data.objects.new("Housing_clutch", bell)
cols[S].objects.link(o)
o.data.materials.append(mats[S])
put(o, S, ESTIMATE, "clutch housing (bell housing) between the engine and the JH3 gearbox; TDC sensor on top at the "
                 "front", "", None, 1)
cyl("Friction_disc_clutch", S, (CX, 0.135, CZ), 0.09, 0.008, "Y", mat=mat_rubber, note="clutch friction plate (diameter estimate "
                                                                                "180 mm)",
    faults="Worn: slips under acceleration (revs rise, the car does not speed up).")
cyl("Pressure_plate", S, (CX, 0.15, CZ), 0.10, 0.02, "Y", mat=mat_metal, note="pressure plate")
box("Gearbox_JH3", S, (-0.02, 0.20, 0.24), (0.32, 0.46, 0.54), note="5-speed gearbox JH3", bevel=0.03,
    faults="Low oil, worn synchromesh.")
cyl("Differential", S, (0.04, 0.30, 0.30), 0.10, 0.18, "Y", note="differential (interface 0.04/0.30)")
box("Release_fork_clutch", S, (0.23, 0.21, 0.54), (0.27, 0.23, 0.58), mat=mat_metal, note="clutch fork lever" + POLOHA)
tube("Cable_clutch", S, [(0.25, 0.22, 0.58), (0.0, 0.50, 0.58), (-0.58, 0.45, 0.62)], 0.004, mat=mat_harness,
     note="clutch cable to the pedal (point on the bulkhead per INTERFACES)")
tube("Breather_gearbox", S, [(0.15, 0.30, 0.54), (0.20, 0.20, 0.70), (0.25, 0.05, AIRBOX_Z[0])], 0.004,
     mat=mat_hose, source=RB_AIRBOX, level=2, note="gearbox breather leads into the filter housing (renaultbook)" + POLOHA)
for k, dy in enumerate((0.0, 0.03), 1):
    tube(f"Cable_shift_{k}", S, [(0.0, 0.30 + dy, 0.50), (-0.30, 0.20 + dy, 0.32), (-0.90, 0.02 + dy, 0.30)], 0.005,
         mat=mat_harness, note="gear-change cable to the gear lever (end estimate)")
for side, ys, ye in (("left", 0.40, 0.68), ("right", 0.20, -0.68)):
    tube(f"Driveshaft_{side}", S, [(0.04, ys, 0.30), (0.0, ye, 0.311)], 0.013, smooth=False, mat=mat_metal,
         note=f"{side} driveshaft to the hub (hub = Chassis)", faults="Torn boot: clicking in corners.")
    sgn = 1 if ye > 0 else -1
    cyl(f"Joint_inner_{side}", S, (0.04, ys + sgn * 0.04, 0.30), 0.042, 0.08, "Y", mat=mat_rubber,
        note="inner joint with boot")
    cyl(f"Joint_outer_{side}", S, (0.0, ye - sgn * 0.04, 0.311), 0.042, 0.08, "Y", mat=mat_rubber,
        note="outer constant-velocity joint with boot", faults="Clicking when turning on full lock.")

# =============================================================================
# EXHAUST
# =============================================================================
S = "Exhaust"
box("Exhaust_manifold", S, (0.05, -0.19, 0.50), (0.12, 0.07, 0.62), source=RB_EXHMAN, level=2,
    note="exhaust manifold at the rear (towards the bulkhead): during removal the brake booster vacuum and the "
         "lambda cable from the head are disconnected, the catalytic converter is unbolted from below "
         "(renaultbook); nuts 10 and then 25 Nm",
    faults="Cracked manifold or burnt-through gasket: hissing, unmetered air before the lambda = wrong mixture, "
            "warning light.")
box("Heat_shield_manifold", S, (0.03, -0.20, 0.49), (0.045, 0.08, 0.64), mat=mat_metal, source=RB_EXHMAN,
    note="manifold heat shield (5 bolts)")
cyl("Flange_catalyst", S, (0.065, -0.06, 0.492), 0.06, 0.014, "Z", mat=mat_metal, source=RB_EXHMAN,
    note="manifold / catalytic converter joint with bolts (1) and sealing ring")
cyl("Catalyst", S, (0.06, -0.06, 0.43), 0.055, 0.12, "Z", source=RB_EXH,
    note="catalytic converter close under the manifold behind the engine (renaultbook: bolted to the manifold; in "
         "the pipe assembly: sealing ring, catalytic converter, expansion chamber, silencer, rubber mounting); OE "
         "200288788R; dimensions estimate",
    faults="Clogged or melted monolith (after prolonged misfiring unburnt fuel burns in the converter): the "
            "engine chokes, has no power, especially uphill; rattling inside. Check: tap it - rattles; "
            "back-pressure measurement at a workshop.")
tube("Front_pipe", S, [(0.06, -0.06, 0.37), (0.02, -0.06, 0.36), (-0.08, -0.06, 0.33), (-0.14, -0.05, 0.27),
                          (-0.34, -0.03, 0.255), (-0.50, -0.02, 0.21), (-1.10, -0.02, 0.20)], 0.024, smooth=False,
     note="front pipe behind the catalytic converter, down behind the driveshaft, above the subframe rear "
          "crossmember (Chassis: x -0.29..-0.20, z up to 0.215) and rearwards through the tunnel (route estimate)")
cyl("Expansion_chamber", S, (-1.30, -0.02, 0.20), 0.055, 0.40, "X", source=RB_EXH,
    note="expansion chamber (middle silencer) under the floor (renaultbook mentions it; length and location "
         "estimate)")
tube("Middle_pipe", S, [(-1.50, -0.02, 0.20), (-1.70, -0.05, 0.20), (-1.85, -0.38, 0.20), (-2.40, -0.38, 0.195),
                           (-2.80, -0.45, 0.25), (-3.07, -0.48, 0.27)], 0.022, smooth=False,
     note="intermediate pipe on the right next to the tank, under the rear axle, to the rear silencer (route "
          "estimate)")
cyl("Rear_silencer", S, (-3.30, -0.48, 0.27), 0.09, 0.45, "X", source=RB_EXH,
    note="rear silencer at the back right next to the LPG tank", faults="Rusted-through shell: noise.")
tube("Tailpipe", S, [(-3.52, -0.48, 0.22), (-3.64, -0.48, 0.22)], 0.02, smooth=False, note="tailpipe; ends under the rear bumper, "
                                                                                           "does not protrude beyond it (MCV: rear "
                                                                                           "end X -3.676, length 4494 mm; position "
                                                                                           "estimate)")
for k, (x, y, z) in enumerate(((-0.80, -0.02, 0.26), (-1.60, -0.03, 0.26), (-3.10, -0.48, 0.38), (-3.48, -0.48, 0.38)), 1):
    cyl(f"Hanger_{k}", S, (x, y, z), 0.02, 0.012, "Y", mat=mat_rubber, source=RB_EXH,
        note="rubber hanger (Mot. 1857 on the silencer); positions estimate", faults="Torn-off hanger: the exhaust knocks.")


# --- checks --------------------------------------------------------------------
def mesh_volume(obj):
    bm2 = bmesh.new()
    bm2.from_mesh(obj.data)
    v = bm2.calc_volume()
    bm2.free()
    return v


tank = sum(mesh_volume(bpy.data.objects[n]) for n in ("Fuel_tank", "Fuel_tank_dome")) * 1000
print(f"TANK volume {tank:.1f} l (auto-data: 50 l)")
print(f"LPG volume {mesh_volume(bpy.data.objects['LPG_tank']) * 1000:.1f} l geometric (32 l usable, 80 % fill)")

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
            print(f"OVERLAP {a} x {b} {[round(v, 3) for v in ov]}")

# --- save and renders --------------------------------------------------------------
c.save(os.path.join(ROOT, "parts", "Powertrain_L2.blend"))
c.preview(os.path.join(ROOT, "renders", "Powertrain_L2.png"))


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
render_view(os.path.join(ROOT, "renders", "Powertrain_L2_engine_bay.png"), BAY, 1.5, (1.0, -0.9, 0.9))
render_view(os.path.join(ROOT, "renders", "Powertrain_L2_from_left.png"), BAY, 1.5, (1.0, 0.9, 0.9))
render_view(os.path.join(ROOT, "renders", "Powertrain_L2_from_behind.png"), BAY, 1.5, (-1.0, -0.3, 0.9))
no_air = {o.name for o in bpy.data.objects if not o.name.startswith(("Air_filter", "Intake_snorkel"))}
render_view(os.path.join(ROOT, "renders", "Powertrain_L2_without_filter.png"), (0.25, 0.0, 0.62), 1.0, (0.7, -0.5, 1.2),
            only=no_air)
lpg = {o.name for o in cols["LPG"].objects} | {"Fuel_tank", "Fuel_tank_dome", "Intake_plenum",
                                               "Cylinder_block", "Cylinder_head", "Rocker_cover"}
render_view(os.path.join(ROOT, "renders", "Powertrain_L2_LPG.png"), (-1.25, -0.15, 0.45), 4.6, (0.25, -1.0, 1.1), lens=30,
            only=lpg)

lpg_bay = lpg | {"Hose_heater_supply", "Hose_heater_outlet", "Intake_runner_1", "Intake_runner_2", "Intake_runner_3",
                 "Intake_runner_4", "Expansion_tank"}
render_view(os.path.join(ROOT, "renders", "Powertrain_L2_LPG_engine_bay.png"), (0.15, -0.30, 0.62), 1.3,
            (0.5, -1.0, 0.9), only=lpg_bay)

counts = {n: len(cols[n].objects) for n in GROUP}
lv2 = sum(1 for o in bpy.data.objects if o.get("level") == 2)
print("POWERTRAIN L2 OK", counts, "total", sum(counts.values()), "level2", lv2)
