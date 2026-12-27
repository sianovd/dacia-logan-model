"""Level 1: powertrain group of the Dacia Logan II 1.2 16V (D4F 732/734, factory LPG).

Every main sub-part is a separate object with an estimated outline and size; positions are
estimates from the general layout of a transverse Renault D4F (see status/Powertrain.md). Powertrain_L2.py
refines them against references with the same object names.

Run:  blender -b --factory-startup --python scripts/Powertrain_L1.py
Out:  parts/Powertrain_L1.blend, renders/Powertrain_L1.png, renders/Powertrain_L1_engine_bay.png

Layout: transverse engine in front of the front axle, crankshaft axis X=0.22, Z=0.40
(INTERFACES.md); timing belt at the right end (-Y), flywheel, clutch and JH3 gearbox at the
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
ESTIMATE = "estimate (L1, outline and position from the usual transverse D4F layout)"
LEVEL = 1

c.reset_scene()
GROUP = c.GROUPS["Powertrain"]
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
mat_hose = c.material("Hose_rubber", (0.05, 0.05, 0.06, 1.0), roughness=0.8)
mat_rubber = c.material("Rubber", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mat_wire = c.material("HT_lead", (0.15, 0.15, 0.15, 1.0))
mat_metal = c.material("Metal", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
mat_conn = c.material("Connector", (0.15, 0.15, 0.17, 1.0))
mat_harness = c.material("Harness", (0.02, 0.02, 0.02, 1.0), roughness=0.7)

CX, CZ = 0.22, 0.40                    # crankshaft axis (interface)
BLOCK_Y = (-0.215, 0.10)
BORE = 0.070                           # L1 estimate
PITCH = 0.0755
YC = sum(BLOCK_Y) / 2
CYL_Y = [YC + PITCH * k for k in (1.5, 0.5, -0.5, -1.5)]   # cylinder 1 at the flywheel end (+Y)
DECK_Z = 0.59
HEAD_TOP = 0.69
COVER_TOP = 0.74


def put(obj, system, source, note, faults, mat, level):
    c.tag(obj, system, level, source, note, faults)
    if mat is not None:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    return obj


def box(name, system, lo, hi, source=ESTIMATE, note="", faults="", mat=None, bevel=0.0, level=LEVEL):
    centre = [(a + b) / 2 for a, b in zip(lo, hi)]
    size = [b - a for a, b in zip(lo, hi)]
    o = c.box(name, centre, size, cols[system], mats[system], bevel=bevel)
    return put(o, system, source, note, faults, mat, level)


def cyl(name, system, centre, r, depth, axis, source=ESTIMATE, note="", faults="", mat=None, seg=24, level=LEVEL):
    o = c.cylinder(name, centre, r, depth, cols[system], mats[system], axis=axis, segments=seg)
    return put(o, system, source, note, faults, mat, level)


def tube(name, system, pts, r, source=ESTIMATE, note="", faults="", mat=None, smooth=True, level=LEVEL):
    o = c.tube(name, pts, r, cols[system], mat or mats[system], smooth=smooth)
    return put(o, system, source, note, faults, None, level)


# =============================================================================
# MOTOR
# =============================================================================
S = "Engine"
box("Cylinder_block", S, (CX - 0.105, BLOCK_Y[0], CZ - 0.06), (CX + 0.105, BLOCK_Y[1], DECK_Z),
    note="D4F block, 4 cylinders in line, transverse; cylinder 1 at the flywheel (left, +Y)",
    faults="Leaking head gasket: coolant loss, white smoke, oil in the coolant.", bevel=0.008)
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Cylinder_bore_{i}", S, (CX, y, 0.53), BORE / 2, 0.12, "Z", mat=mat_metal,
        note=f"bore of cylinder {i} (hidden in the block)",
        faults="Worn rings: oil consumption, blue smoke, low compression.")
box("Cylinder_head", S, (CX - 0.10, BLOCK_Y[0] + 0.005, DECK_Z), (CX + 0.10, BLOCK_Y[1] - 0.005, HEAD_TOP),
    note="16V cylinder head", faults="Burnt valve: low compression on one cylinder, misfiring.", bevel=0.008)
box("Rocker_cover", S, (CX - 0.09, BLOCK_Y[0] + 0.01, HEAD_TOP), (CX + 0.09, BLOCK_Y[1] - 0.01, COVER_TOP),
    note="head cover", faults="Weeping cover gasket: oil in the spark plug wells, misfiring.", bevel=0.012)
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Spark_plug_well_{i}", S, (CX, y, COVER_TOP - 0.004), 0.016, 0.01, "Z", mat=mat_rubber,
        note=f"spark plug well of cylinder {i}",
        faults="Water or oil in the well: cylinder misfire, engine warning light.")
box("Oil_sump", S, (CX - 0.085, BLOCK_Y[0] + 0.015, 0.26), (CX + 0.09, BLOCK_Y[1] - 0.02, CZ - 0.06),
    note="oil sump", faults="Oil leak at the sump or drain plug.", bevel=0.006)
box("Cover_timing", S, (CX - 0.11, BLOCK_Y[0] - 0.035, CZ - 0.07), (CX + 0.11, BLOCK_Y[0], HEAD_TOP + 0.02),
    note="timing belt cover on the right", faults="Timing belt under the cover: jumped tooth = the engine will "
                                                   "not run or stalls.",
    bevel=0.01)
cyl("Pulley_crankshaft", S, (CX, BLOCK_Y[0] - 0.05, CZ), 0.06, 0.02, "Y", mat=mat_metal,
    note="crankshaft pulley", faults="Delaminated damper rubber: noise, vibration.")
tube("Accessory_belt", S, [(CX, -0.27, CZ - 0.06), (0.43, -0.27, 0.40), (0.30, -0.27, 0.60),
                                (CX - 0.06, -0.27, CZ), (CX, -0.27, CZ - 0.06)], 0.005, mat=mat_hose,
     note="belt crankshaft -> alternator and power steering pump", faults="Squealing in the wet, broken belt = no "
                                                                     "charging.")
cyl("Oil_filter", S, (CX + 0.145, -0.08, 0.45), 0.038, 0.08, "X", mat=mats["Electrics"],
    note="oil filter at the front", faults="Leaking O-ring after replacement.")
tube("Dipstick_oil", S, [(CX + 0.11, -0.12, 0.40), (CX + 0.115, -0.12, 0.62), (CX + 0.12, -0.12, 0.76)], 0.005,
     note="oil dipstick at the front", faults="Check the oil at every refuelling (consumption).")
cyl("Dipstick_oil_grip", S, (CX + 0.12, -0.12, 0.77), 0.014, 0.02, "Z", mat=mats["Ignition"],
    note="dipstick handle")
box("Mount_engine_right", S, (CX - 0.01, -0.36, 0.62), (CX + 0.07, -0.28, 0.68), mat=mat_rubber,
    note="right mounting by the timing gear", faults="Worn-out bushing: thumps when pulling away, strain on the wiring.")
box("Mount_gearbox_left", S, (0.11, 0.42, 0.54), (0.19, 0.50, 0.60), mat=mat_rubber,
    note="left mount on the gearbox", faults="Worn-out bushing: thumps when changing gear.")
tube("Link_engine_rear", S, [(0.12, 0.08, 0.28), (-0.14, 0.08, 0.22)], 0.015, smooth=False, mat=mat_rubber,
     note="rear torque rod engine -> subframe", faults="Worn-out bush: tapping when pulling away.")

# =============================================================================
# COOLING
# =============================================================================
S = "Cooling"
box("Radiator", S, (0.665, -0.27, 0.29), (0.695, 0.27, 0.64),
    note="radiator core 540 x 350 x 30, estimated", faults="Blocked fins, cracked tank: overheating.")
cyl("Fan", S, (0.63, 0.0, 0.46), 0.16, 0.04, "X", note="electric fan behind the radiator",
    faults="Does not switch on (relay, fuse): overheating in queues.")
box("Water_chamber_thermostat", S, (0.19, 0.10, 0.565), (0.29, 0.15, 0.615),
    note="water chamber with thermostat on the left side of the head (estimate)",
    faults="Thermostat stuck open: the engine does not warm up, rich mixture, higher consumption.")
box("Expansion_tank", S, (0.38, -0.60, 0.55), (0.52, -0.44, 0.72), note="expansion tank at the right front "
                                                                          "(estimate)",
    faults="Cracked tank or faulty cap: coolant loss.")
tube("Hose_upper", S, [(0.29, 0.13, 0.59), (0.38, 0.20, 0.56), (0.55, 0.24, 0.60), (0.665, 0.24, 0.62)], 0.016,
     mat=mat_hose, note="top radiator hose", faults="Cracked hose: coolant leak.")
tube("Hose_lower", S, [(0.665, -0.24, 0.30), (0.45, -0.24, 0.30), (0.25, -0.22, 0.32), (0.10, -0.20, 0.40)], 0.016,
     mat=mat_hose, note="bottom radiator hose to the pump", faults="Cracked hose: coolant leak.")
tube("Hose_heater_supply", S, [(0.19, 0.14, 0.60), (0.0, 0.12, 0.66), (-0.30, 0.0, 0.62), (-0.58, -0.05, 0.60)],
     0.009, mat=mat_hose, note="hose to the heater", faults="Leak: coolant loss, smell in the cabin.")
tube("Hose_heater_outlet", S, [(0.19, 0.11, 0.58), (0.0, 0.08, 0.64), (-0.30, -0.06, 0.60), (-0.58, -0.10, 0.58)],
     0.009, mat=mat_hose, note="hose from the heater")

# =============================================================================
# FUEL AND INTAKE
# =============================================================================
S = "Fuel_Intake"
box("Air_filter_housing", S, (0.10, -0.22, 0.755), (0.42, 0.06, 0.855),
    note="air filter housing on top of the engine", faults="Clogged element: less power.", bevel=0.01)
tube("Intake_snorkel", S, [(0.42, -0.10, 0.80), (0.58, -0.11, 0.79), (0.72, -0.12, 0.76)], 0.03, mat=mat_hose,
     note="intake from the front panel", faults="Ingested snow or water: chokes, loss of power (possible).")
box("Intake_plenum", S, (0.40, -0.20, 0.50), (0.47, 0.06, 0.66), note="intake manifold at the front (plastic)",
    faults="Leak: unmetered air, fluctuating revs.", bevel=0.01)
for i, y in enumerate(CYL_Y, 1):
    tube(f"Intake_runner_{i}", S, [(0.44, y, 0.55), (0.40, y, 0.665), (0.34, y, 0.645), (0.322, y, 0.625)], 0.017,
         note=f"intake runner of cylinder {i}")
tube("Fuel_rail", S, [(0.355, -0.20, 0.685), (0.355, 0.08, 0.685)], 0.009, smooth=False, mat=mat_metal,
     note="fuel rail", faults="Leak: smell of petrol.")
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Injector_{i}", S, (0.35, y, 0.665), 0.008, 0.05, "Z", note=f"injector of cylinder {i}",
        faults="Clogged injector: cylinder misfire.")
box("Fuel_tank", S, (-2.38, -0.25, 0.17), (-1.82, 0.45, 0.29), note="tank under the rear bench (shape "
                                                                         "estimated)",
    faults="Rust, leak.", bevel=0.02)
cyl("Fuel_pump_module", S, (-2.05, 0.15, 0.31), 0.06, 0.06, "Z", note="pump module in the tank",
    faults="Weakening pump: loss of power under load.")
tube("Fuel_line", S, [(-2.05, 0.15, 0.34), (-1.80, -0.45, 0.22), (-0.55, -0.45, 0.22),
                            (-0.10, -0.32, 0.70), (0.36, -0.30, 0.70), (0.355, -0.21, 0.685)], 0.004, mat=mat_metal,
     note="fuel supply", faults="Rusted-through or pinched line.")
cyl("Canister_vapour", S, (0.55, -0.66, 0.45), 0.05, 0.18, "Z", note="activated carbon canister (estimate)")
cyl("Filler_neck_petrol", S, (-2.95, -0.84, 0.78), 0.025, 0.04, "Y", note="neck under the cap at the right rear")

# =============================================================================
# LPG
# =============================================================================
S = "LPG"
bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.11, location=(-3.20, 0.0, 0.36))
t = bpy.context.active_object
t.name = "LPG_tank"
c.link(t, cols[S])
t.data.materials.append(mats[S])
put(t, S, ESTIMATE, "toroidal tank in place of the spare wheel", "Corrosion, leaking multivalve.", None, LEVEL)
box("LPG_multivalve", S, (-2.98, -0.04, 0.44), (-2.90, 0.04, 0.48), mat=mat_metal, note="multivalve on the tank",
    faults="Faulty multivalve solenoid: the car jerks on LPG or switches to petrol.")
tube("LPG_line", S, [(-2.94, 0.0, 0.44), (-2.70, -0.50, 0.24), (-0.55, -0.50, 0.24), (-0.20, -0.48, 0.50),
                       (-0.12, -0.44, 0.52)], 0.004, mat=mat_metal, note="gas line to the reducer")
box("LPG_reducer", S, (-0.18, -0.50, 0.52), (-0.06, -0.38, 0.64), note="reducer (vaporiser) at the right rear",
    faults="Reducer freezing in wet and cold weather, worn diaphragm: jerking on LPG.")
box("LPG_filter", S, (0.44, -0.33, 0.69), (0.50, -0.27, 0.75), note="gas-phase filter", faults="Clogged filter: jerking.")
box("LPG_rail_injectors", S, (0.47, -0.15, 0.60), (0.51, 0.01, 0.64), note="gas injector rail on the intake",
    faults="Worn injectors: jerking, uneven running on LPG.")
box("LPG_ECU", S, (0.20, -0.60, 0.62), (0.32, -0.57, 0.74), note="LPG control unit (estimate)",
    faults="Moisture in the connector: LPG dropouts.")

# =============================================================================
# IGNITION
# =============================================================================
S = "Ignition"
box("Ignition_coil", S, (0.17, 0.10, 0.62), (0.27, 0.14, 0.72), note="coil pack at the left end of the head "
                                                                        "(estimate)",
    faults="Cracked insulation, moisture: misfiring under load, in the wet.")
for i, y in enumerate(CYL_Y, 1):
    cyl(f"Spark_plug_{i}", S, (CX, y, 0.645), 0.006, 0.09, "Z", mat=mat_metal, note=f"spark plug of cylinder {i}",
        faults="Worn spark plug: misfiring.")
    tube(f"HT_lead_{i}", S, [(0.22, 0.12, 0.72), (0.22, (0.12 + y) / 2, 0.75), (CX, y, 0.748)], 0.0035,
         mat=mat_wire, note=f"HT lead to cylinder {i}", faults="Insulation breakdown: misfiring in the wet.")

# =============================================================================
# ENGINE CONTROL
# =============================================================================
S = "Engine_control"
box("ECU", S, (0.08, 0.56, 0.55), (0.25, 0.60, 0.73), note="engine control unit (position estimated)",
    faults="Moisture or corrosion in the connector: dropouts, stalling.")
cyl("Throttle_body", S, (0.43, 0.095, 0.60), 0.035, 0.06, "Y", note="throttle body at the left end of the intake",
    faults="Carboned-up throttle: fluctuating idle speed, stalling.")
cyl("Sensor_TDC", S, (0.345, 0.12, 0.525), 0.009, 0.05, "Z", note="speed/TDC sensor",
    faults="Faulty sensor: the engine cuts out and will not restart, the rev counter does not move during "
            "cranking.")
box("Sensor_pressure_intake", S, (0.42, -0.04, 0.66), (0.45, -0.01, 0.68), note="MAP sensor on the intake")
cyl("Sensor_temperature_fluid", S, (0.30, 0.12, 0.58), 0.008, 0.03, "X", note="coolant temperature sensor")
cyl("Sensor_knock", S, (0.335, -0.02, 0.47), 0.015, 0.02, "X", note="knock sensor on the front of the block")
cyl("Lambda_upper", S, (0.09, -0.06, 0.50), 0.009, 0.06, "Z", note="lambda sensor before the catalytic converter")
cyl("Lambda_lower", S, (-0.02, -0.06, 0.38), 0.009, 0.06, "Z", note="lambda sensor after the catalytic converter")
tube("Harness_engine", S, [(0.16, 0.56, 0.62), (0.30, 0.30, 0.58), (0.49, 0.10, 0.52), (0.49, -0.20, 0.52)], 0.012,
     mat=mat_harness, note="main engine harness", faults="Chafed insulation, corroded connectors.")

# =============================================================================
# ELECTRICS
# =============================================================================
S = "Electrics"
box("Battery", S, (0.40, 0.40, 0.50), (0.642, 0.575, 0.69), note="battery at the left front (estimate "
                                                                 "242x175x190)",
    faults="Weak battery: slow cranking, electronic dropouts.")
box("Fusebox_engine", S, (0.28, 0.42, 0.58), (0.40, 0.58, 0.68), note="fuse box in the engine bay")
cyl("Alternator", S, (0.395, -0.19, 0.42), 0.065, 0.13, "Y", note="alternator at the lower right front",
    faults="Faulty regulator: charging warning light, low voltage.")
cyl("Starter", S, (0.37, 0.03, 0.33), 0.04, 0.14, "Y", note="starter at the front of the clutch housing",
    faults="Worn starter: clicks, does not turn.")
tube("Ground_strap_engine", S, [(0.30, 0.20, 0.50), (0.40, 0.45, 0.48), (0.45, 0.62, 0.45)], 0.006,
     mat=mat_harness, note="ground strap engine - body", faults="Corroded strap: nonsensical sensor values.")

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
put(o, S, ESTIMATE, "clutch housing (bell housing)", "", None, LEVEL)
box("Gearbox_JH3", S, (-0.02, 0.20, 0.24), (0.32, 0.46, 0.54), note="JH3 gearbox", bevel=0.03,
    faults="Low oil, worn synchromesh.")
tube("Cable_clutch", S, [(0.25, 0.22, 0.56), (0.0, 0.50, 0.58), (-0.58, 0.45, 0.62)], 0.004, mat=mat_harness,
     note="clutch cable to the pedal")
for side, ys, ye in (("left", 0.40, 0.68), ("right", 0.20, -0.68)):
    tube(f"Driveshaft_{side}", S, [(0.04, ys, 0.30), (0.0, ye, 0.311)], 0.013, smooth=False, mat=mat_metal,
         note=f"{side} driveshaft", faults="Torn boot: clicking in corners.")

# =============================================================================
# EXHAUST
# =============================================================================
S = "Exhaust"
box("Exhaust_manifold", S, (0.05, -0.19, 0.50), (0.12, 0.07, 0.62), note="exhaust manifold at the rear (towards the "
                                                                       "bulkhead)")
cyl("Catalyst", S, (0.06, -0.06, 0.43), 0.055, 0.12, "Z", note="catalytic converter below the manifold",
    faults="Clogged catalytic converter: the engine chokes, has no power.")
tube("Front_pipe", S, [(0.06, -0.06, 0.37), (0.02, -0.06, 0.36), (-0.08, -0.06, 0.33), (-0.12, -0.05, 0.22),
                          (-0.40, -0.02, 0.20), (-1.10, -0.02, 0.20)], 0.024, smooth=False, note="front pipe")
cyl("Expansion_chamber", S, (-1.30, -0.02, 0.20), 0.055, 0.40, "X", note="middle silencer")
tube("Middle_pipe", S, [(-1.50, -0.02, 0.20), (-1.70, -0.05, 0.20), (-1.85, -0.38, 0.20), (-2.40, -0.38, 0.195),
                           (-2.80, -0.45, 0.25), (-2.95, -0.48, 0.27)], 0.022, smooth=False, note="middle pipe")
cyl("Rear_silencer", S, (-3.30, -0.48, 0.27), 0.09, 0.45, "X", note="rear silencer at the right rear")
tube("Tailpipe", S, [(-3.52, -0.48, 0.22), (-3.64, -0.48, 0.22)], 0.02, smooth=False, note="tailpipe")

# --- save and render -------------------------------------------------------------
c.save(os.path.join(ROOT, "parts", "Powertrain_L1.blend"))
c.preview(os.path.join(ROOT, "renders", "Powertrain_L1.png"))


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


render_view(os.path.join(ROOT, "renders", "Powertrain_L1_engine_bay.png"), (0.20, 0.0, 0.55), 1.8, (0.9, -1.0, 1.0))
counts = {n: len(cols[n].objects) for n in GROUP}
print("POWERTRAIN L1 OK", counts, "total", sum(counts.values()))
