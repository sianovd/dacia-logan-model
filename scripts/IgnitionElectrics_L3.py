"""Level 3, work package IgnitionElectrics: systems Ignition (ignition) and Electrics
(battery, fuse/relay box, earths, alternator, starter) of the Dacia Logan MCV II 1.2 16V
(D4F 732/734, factory LPG). Self-contained: builds only these two
systems (copied from Powertrain_L2.py and refined) and writes parts/IgnitionElectrics_L3.blend.

Run:  blender -b --factory-startup --python scripts/IgnitionElectrics_L3.py
Out:  parts/IgnitionElectrics_L3.blend, renders/IgnitionElectrics_L3*.png

Sources per part are in `source`; summary in status/L3_IgnitionElectrics.md, dimensions in
reference/L3_IgnitionElectrics.csv. Layout constants (crankshaft axis, cylinder positions,
head and cover heights) are the ones Powertrain_L2.py uses, so the parts still fit the L2 engine.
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
PKG = "IgnitionElectrics"
ESTIMATE = "estimate"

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
BATT = "https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/and3and1f8731c.pdf"
OSCARO = ("https://tutoriels.oscaro.com/Guide/Changing+the+ignition+coil+and+harness+on+Renault+Twingo+1/"
          "4425?lang=fr")
COIL_OE = ("https://www.winparts.co.uk/engine-parts-accessories/ignition/ignition-coil/c612/"
           "ignition-coil-245195-valeo/p921166.html")
LEADS = ("https://www.winparts.co.uk/engine-parts-accessories/ignition/ignition-leads/c1180/"
         "ignition-cable-kit-zef1604-beru/p269769.html")
PLUG = ("https://www.winparts.co.uk/engine-parts-accessories/ignition/spark-plugs/c53/"
        "spark-plug-lzkar7b-ngk/p157054.html")
POLOHA = "; exact position estimated"

c.reset_scene()
SYSTEMS = c.PACKAGES[PKG]
cols = {n: c.collection(n) for n in SYSTEMS}
mats = {n: c.material(n) for n in SYSTEMS}
mat_rubber = c.material("Rubber", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mat_wire = c.material("HT_lead", (0.15, 0.15, 0.15, 1.0))
mat_metal = c.material("Metal", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
mat_conn = c.material("Connector", (0.90, 0.20, 0.60, 1.0))      # magenta: every connector stands out
mat_harness = c.material("Harness", (0.02, 0.02, 0.02, 1.0), roughness=0.7)
mat_ground = c.material("Ground", (0.20, 0.75, 0.20, 1.0))       # green: earth straps and earth points
mat_ceramic = c.material("Ceramic", (0.92, 0.92, 0.88, 1.0), roughness=0.3)
mat_plus = c.material("Plus_red", (0.80, 0.08, 0.06, 1.0))
mat_plastic = c.material("Plastic_black", (0.06, 0.06, 0.07, 1.0), roughness=0.6)
mat_coil = c.material("Coil_body", (0.12, 0.12, 0.13, 1.0), roughness=0.5)

# --- engine layout shared with Powertrain_L2.py (interface: crank axis X 0.22, Z 0.40) ---------------
CX, CZ = 0.22, 0.40
BLOCK_Y = (-0.215, 0.10)
PITCH = 0.0755
YC = sum(BLOCK_Y) / 2
CYL_Y = [YC + PITCH * k for k in (1.5, 0.5, -0.5, -1.5)]   # cylinder 1 at the flywheel end (+Y)
HEAD_END_Y = 0.095          # gearbox-end face of Cylinder_head
COVER_TOP = 0.74            # top of Rocker_cover
AIRBOX_BOTTOM = 0.76        # underside of Air_filter_housing

# Spark plug (NGK LZKAR7B, OE 8200662185 / 224019202R, listed for D4F 732/734): M12x1.25, reach
# 26.5 mm, 14 mm hex, flat seat with gasket.
PLUG_THREAD_R = 0.006
PLUG_REACH = 0.0265
PLUG_SEAT_Z = 0.625         # gasket seat in the head (estimate: tip just above the chamber roof)
WELL_DEPTH = COVER_TOP - PLUG_SEAT_Z     # 115 mm from the cover top to the seat (estimate)

CONN_FAULTS = ("Corroded or loose contacts, moisture: intermittent signal, the engine jerks or dies, warning "
                "light. Check: disconnect, inspect the pins (green deposit, bent pin, water), whether the latch "
                "holds; clean with contact spray, click it home audibly.")


# --- builders -------------------------------------------------------------------------------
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


def conn(name, system, centre, size, source=ESTIMATE, note="", faults=CONN_FAULTS, level=1):
    return box(name, system, [p - s / 2 for p, s in zip(centre, size)], [p + s / 2 for p, s in zip(centre, size)],
               source=source, note=note, faults=faults, mat=mat_conn, level=level)


def lathe(name, system, x, y, rings, source=ESTIMATE, note="", faults="", mat=None, level=1):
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
    return put(o, system, source, note, faults, None, level)


def blocks(name, system, parts, source=ESTIMATE, note="", faults="", mat=None, level=1, bevel=0.0):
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
    return put(o, system, source, note, faults, None, level)


def shell(name, system, lo, hi, wall, source=ESTIMATE, note="", faults="", mat=None, level=1):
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
    return put(o, system, source, note, faults, None, level)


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
# IGNITION: one coil block (4 HT towers), 4 HT leads with boots, 4 plugs
# =============================================================================================
S = "Ignition"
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
blocks("Ignition_coil", S, [((CO_X[0], CO_Y[0], CO_Z[0]), (CO_X[1], CO_Y[1], CO_Z[1]))] + ribs + ears,
       mat=mat_coil, level=1, bevel=0.002,
       source=f"OE 8200702693 = Valeo 245195, 4 HT outputs, 0.69 kg: {COIL_OE}; procedure: {RB_COIL}; 3 Torx T30 "
              f"bolts, cylinder 1 at the flywheel (Twingo D4F): {OSCARO}; size and end of the head estimated",
       note="coil pack (two double coils in one body, 4 HT outputs on top, wasted spark) bolted to the face of "
            "the head on the gearbox side, under the air filter housing, next to the crankcase breather hose. "
            "Removal (renaultbook): battery negative, remove the filter housing, pull off the HT leads BY THE "
            "BOOTS, unplug the connector (1), push aside the breather hose (2), undo the bolts (3) - on the "
            "Twingo D4F 3x Torx T30 (oscaro). END OF THE HEAD NOT VERIFIED (photo). Cover over the coil: on the "
            "Twingo a plastic cover on a hook, on the Logan II it is covered by the filter housing - a separate "
            "cover not verified.",
       faults="Cracked body or moisture on the towers: the spark jumps to ground instead of to the plug - "
               "jerking under load and uphill, on LPG sooner than on petrol, worse in the wet and after a car "
               "wash, flashing warning light (P0300-P0304). Double coil: a faulty half always misfires on TWO "
               "cylinders (1+4 or 2+3). Check (DIY): in the dark with the engine running, spray the coil and "
               "leads with a water mist - sparking = faulty; look for hairline cracks, brown/white flashover "
               "tracks and damp in the towers; connector free of corrosion. With an ohmmeter, secondary between "
               "towers 1-4 and 2-3 (compare both halves). Torx T30 key.")
TOWER_X = [0.185, 0.205, 0.225, 0.245]       # tower k carries lead k
TOWER_Y = 0.1235
TOWER_TOP = CO_Z[1] + 0.020
LEAD_TO_CYL = {1: 1, 2: 2, 3: 4, 4: 3}       # oscaro (Twingo D4F): lead 1 -> c.1, 2 -> c.2, 3 -> c.4, 4 -> c.3
CYL_TO_LEAD = {v: k for k, v in LEAD_TO_CYL.items()}
for k, x in enumerate(TOWER_X, 1):
    cyl(f"Coil_outlet_{k}", S, (x, TOWER_Y, CO_Z[1] + 0.010), 0.0075, 0.020, "Z", mat=mat_coil, level=1,
        source=f"{COIL_OE} (4 outputs); arrangement estimated",
        note=f"HT output (tower) {k} of the coil -> cylinder {LEAD_TO_CYL[k]} (oscaro, Twingo D4F); pairs 1+4 and "
             "2+3 spark simultaneously",
        faults="Corrosion or damp inside the tower: flashover, misfiring. Check: shine a light into the tower "
                "after pulling off the boot, it should be dry and clean.")
for k, (x, z) in enumerate(((0.170, 0.631), (0.270, 0.631), (0.170, 0.691)), 1):
    cyl(f"Coil_bolt_{k}", S, (x, 0.113, z), 0.0055, 0.008, "Y", mat=mat_metal, level=2, seg=12,
        source=f"3 Torx T30 bolts (Twingo D4F): {OSCARO}; renaultbook 'bolts (3)': {RB_COIL}; position estimated",
        note=f"coil bolt {k}/3, Torx T30 (head; threaded into the face of the head, thread size estimated M6)",
        faults="Loose bolt: the coil vibrates, the body or connector cracks. Check: tighten gently (plastic).")
conn("Connector_coil", S, (0.258, TOWER_Y, 0.718), (0.014, 0.022, 0.030), level=1,
     source=f"connector (1): {RB_COIL}; vertical elongated primary connector: description of a replacement coil "
            "(ebay, Beru) ; position on the coil estimated",
     note="primary connector of the coil (vertical, elongated, 4 pins: supply from main relay Er5 + 2 trigger "
          "signals from the ECU + ground/suppression - pin layout estimated); end of branch Harness_to_coil "
          "(Engine_control)",
     faults=CONN_FAULTS + " At the coil: without supply nothing works, with one signal lost two cylinders "
                            "misfire.")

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
    lathe(f"Spark_plug_{i}", S, CX, y, rings, mat=mat_ceramic, level=3,
          source="NGK LZKAR7B (OE 8200662185, D4F 732/734): M12x1.25, thread 26.5 mm, 14 mm spanner, gasket seat: "
                 f"{PLUG}; 14 mm spanner Ele. 1382-01, 23 Nm, gap 0.65 +-0.05: {RB_PLUGS}; seat depth in the well "
                 "estimated",
          note=f"spark plug of cylinder {i} in the middle of the cover in a well (well depth from the top face of "
               f"the cover to the seat ~{WELL_DEPTH * 1000:.0f} mm, estimate). Replacement (DIY): remove the "
               "filter housing cover with the intake duct (renaultbook), pull off the HT boot by the boot, blow "
               "out the well with compressed air BEFORE unscrewing, 14 mm plug socket with rubber insert and ~150 "
               "mm extension, tighten to 23 Nm (without a torque wrench: by hand until seated + 1/2 turn for a "
               "new plug with flat gasket). Gap 0.65 mm.",
          faults="Worn or oil-fouled plug: misfiring under load, on LPG sooner (gas needs a higher ignition "
                  "voltage). This car burns oil: a black greasy plug shows which cylinder. Check: unscrew, "
                  "compare all 4 side by side (oily black = oil, white = lean mixture or overheating, cracked "
                  "insulator = replace), gap with a feeler gauge; damp in the well = leaking cover.")
    cyl(f"Spark_plug_thread_{i}", S, (CX, y, PLUG_SEAT_Z - PLUG_REACH / 2), PLUG_THREAD_R, PLUG_REACH, "Z", mat=mat_metal,
        level=2, seg=24, source=PLUG, note=f"spark plug thread of cylinder {i}: M12 x 1.25, length 26.5 mm (into "
                                           "the head)",
        faults="Stripped thread in the aluminium head (overtightening, cross-threading): plug does not seal, "
                "hisses. Always screw the plug in by hand first.")
    # Plug boot: long rubber boot down the well, sealing collar at the cover top.
    lathe(f"HT_boot_{i}", S, CX, y,
          [(0.0095, PLUG_SEAT_Z + 0.047, COVER_TOP - 0.004, 20), (0.0125, COVER_TOP - 0.004, COVER_TOP + 0.008, 20)],
          mat=mat_rubber, level=1,
          source=f"fluorine grease 82 00 168 855, 2 mm bead: {RB_PLUGS}; boot length from the well depth "
                 "(estimate)",
          note=f"HT lead boot of cylinder {i}: long rubber boot down to the plug, at the top a collar sealing the "
               "well. On fitting, a 2 mm bead of fluorine grease around the inner edge (renaultbook). Pull off by "
               "twisting and pulling BY THE BOOT, never by the lead.",
          faults="Damp, greasy or cracked boot: the spark jumps along the well wall to the head - misfiring of "
                  "this cylinder in the wet, the typical start of \"jerks on LPG in the wet\". Check (DIY): pull "
                  "out, look inside for white/brown flashover marks and water, bend the rubber - cracks; clean, "
                  "new grease.")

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
    if i == 4:   # around the oil filler neck that stands over cylinder 4 (Oil_filler_neck, X 0.26-0.30)
        pts[5:8] = [(lane, -0.176, LEAD_Z), (0.305, -0.189, LEAD_Z), (0.255, -0.189, LEAD_Z), (CX + 0.012, y, LEAD_Z)]
    o = tube(f"HT_lead_{i}", S, pts, 0.0035, mat=mat_wire, level=1,
             source=f"order on the coil (Twingo D4F): {OSCARO}; attachment to the intake manifold: {RB_INTAKE}; "
                    f"lengths of Beru set ZEF1604 (OE 8200713680, 22440659R) 540/490/490/492 mm: {LEADS}; route "
                    "estimated",
             note=f"HT lead of cylinder {i} from coil tower {k} (oscaro: lead 1 -> t.1, 2 -> t.2 red ring, 3 -> "
                  "t.4 green, 4 -> t.3 yellow - the rings are the guide author's marks, not factory ones). The "
                  "leads are clipped into a holder on the intake manifold (renaultbook). When replacing, change "
                  "one at a time so the order is not swapped.",
             faults="Insulation breakdown in the wet, increased resistance (carbon core), grease from a leaking "
                     "cover: misfiring of this cylinder, warning light, jerking on LPG in the wet. Check (DIY): "
                     "in the dark with the engine running, mist from a spray bottle - sparks along the lead; "
                     "cracks and hardened rubber; with an ohmmeter the resistance of each lead (compare with each "
                     "other, typically a few kΩ per metre); replace the whole set.")
    cyl(f"HT_boot_coil_{k}", S, (tx, TOWER_Y, TOWER_TOP + 0.006), 0.0085, 0.024, "Z", mat=mat_rubber, level=1,
        source=f"{LEADS} ('saw tooth' boot at the coil); size estimated",
        note=f"boot of lead {k} on the coil tower (for cylinder {LEAD_TO_CYL[k]})",
        faults="Damp or corrosion in the tower: flashover to the coil body. Check: pull off, shine a light in, "
                "dry.")
    lead_lengths[i] = (k, curve_length(o))

box("Bracket_HT_lead", S, (HOLDER_X - 0.008, -0.192, HOLDER_Z - 0.007), (HOLDER_X + 0.008, 0.098, HOLDER_Z + 0.007),
    mat=mat_plastic, level=2, source=f"HT leads are unclipped from the intake manifold: {RB_INTAKE}; shape "
                                     "estimated",
    note="plastic comb holding the 4 HT leads above the intake manifold (when the intake manifold is removed, the "
         "leads and dipstick are unclipped, renaultbook)" + POLOHA,
    faults="Broken holder: the leads lie on the cover and chafe, or touch metal - insulation breakdown.")
for k, y in enumerate((0.018, -0.130), 1):
    cyl(f"Bracket_HT_lead_leg_{k}", S, (HOLDER_X, y, 0.718), 0.004, 0.040, "Z", mat=mat_plastic, level=1,
        note="holder foot clipped into the intake manifold" + POLOHA)

# =============================================================================================
# ELECTRICS
# =============================================================================================
S = "Electrics"
BX, BY, BZ = (0.42, 0.627), (0.4125, 0.5875), (0.50, 0.69)
blocks("Battery", S, [((BX[0], BY[0], BZ[0]), (BX[1], BY[1], BZ[1] - 0.012)),
                      ((BX[0] + 0.004, BY[0] + 0.004, BZ[1] - 0.012), (BX[1] - 0.004, BY[1] - 0.004, BZ[1] - 0.004)),
                      ((BX[0] + 0.03, BY[0] + 0.004, BZ[1] - 0.004), (BX[0] + 0.06, BY[1] - 0.004, BZ[1]))],
       level=3, bevel=0.003,
       source=f"L1 50 Ah / 420 A, 207 x 175 x 190 mm: {BATT} (figure from search results; S&S version 60 Ah 242 "
              f"mm); on the left next to the fuse box: {FUSE}; clamp 12 Nm, terminals 8 Nm, plates 6 Nm: {RB_BATT}",
       note="battery front left on a tray above the left longitudinal member, posts at the rear (towards the "
            "bulkhead); length along X and pole side estimated. Replacement (renaultbook): negative first, remove "
            "the positive cover, positive, undo the bolt (4) of the clamp (5), lift out; refit 12 Nm clamp, 8 Nm "
            "terminals. Only a battery of the same type (low, otherwise it hits the bonnet).",
       faults="Weak battery in frost: slow cranking, voltage drops at start and the ECU reports nonsense, LPG "
               "switches off. Check (DIY, voltmeter): at rest 12.5 V or more, when cranking not below 10 V, "
               "running 13.8-14.5 V; label: Ah and date of manufacture.")
blocks("Battery_bracket", S, [((0.405, 0.40, 0.490), (0.650, 0.600, 0.500)),
                            ((0.405, 0.40, 0.500), (0.412, 0.600, 0.520))],
       mat=mat_plastic, level=1, note="battery tray (base) on the left longitudinal member; stop at the rear" + POLOHA,
       faults="Etched or rusted tray (acid, salt): the battery moves, terminals work loose.")
blocks("Battery_foot", S, [((0.627, 0.455, 0.500), (0.645, 0.545, 0.512)),
                            ((0.638, 0.485, 0.490), (0.652, 0.515, 0.520))],
       mat=mat_metal, level=1, source=f"hold-down clamp (5) and tray bolt (4), 12 Nm: {RB_BATT}; shape and "
                                      "position estimated",
       note="clamp holding the battery by the bottom ledge (Renault), at the front end of the battery" + POLOHA,
       faults="Loose clamp: the battery shifts under braking, loosens the terminals, may touch the bonnet.")
cyl("Battery_bolt_feet", S, (0.645, 0.50, 0.518), 0.0055, 0.016, "Z", mat=mat_metal, level=1, seg=6,
    source=f"clamp bolt (4) 12 Nm: {RB_BATT}; spanner size estimated 10 mm",
    note="battery clamp bolt (4), tighten to 12 Nm (spanner estimated 10 mm)")

for nm, y, txt, m in (("Terminal_plus", 0.450, "positive terminal; under the red cap", mat_plus),
                      ("Terminal_minus", 0.550, "negative terminal (disconnect negative first)", mat_ground)):
    blocks(nm, S, [((0.436, y - 0.012, BZ[1]), (0.464, y + 0.012, BZ[1] + 0.018)),
                   ((0.464, y - 0.008, BZ[1] + 0.004), (0.486, y + 0.008, BZ[1] + 0.014))],
           mat=m, level=2, source=f"terminals 8 Nm, connecting plates 6 Nm: {RB_BATT}; size estimated",
           note=txt + "; terminal nut 8 Nm (spanner estimated 10 mm), cable connecting plate 6 Nm (renaultbook)" + POLOHA,
           faults="Loose or oxidised terminal: the car sometimes will not start, electronics play up, the coil "
                   "gets less voltage. Check (DIY): pull by hand - it must not turn; clean white/green deposit "
                   "with a wire brush, grease with terminal grease.")
    cyl(nm + "_nut", S, (0.475, y, BZ[1] + 0.017), 0.005, 0.006, "Z", mat=mat_metal, seg=6, level=1,
        note="terminal clamp nut (estimated 10 mm)")
shell("Cover_terminal_plus", S, (0.432, 0.432, BZ[1] - 0.002), (0.492, 0.468, BZ[1] + 0.024), 0.002, mat=mat_plus,
      level=2, source=f"'remove the cover from the positive terminal': {RB_BATT}; shape estimated",
      note="red cap of the positive terminal (remove before disconnecting)")

tube("Cable_battery_minus", S, [(0.486, 0.55, 0.700), (0.50, 0.555, 0.70), (0.52, 0.62, 0.62), (0.52, 0.585, 0.50),
                                (0.52, 0.574, 0.47)], 0.006, mat=mat_ground, level=2,
     source=f"ML = battery ground: {RB_GND}; MAS = ground on the left front longitudinal member: {RB_GND}; "
            "position estimated",
     note="battery negative cable to ground point ML on the outer side of the left longitudinal member (below the "
          "battery)" + POLOHA,
     faults="Corroded ground point: everything electrical weaker, sensor faults, weaker coil spark. Check (DIY, "
             "voltmeter): while cranking, between negative post and body below ~0.2 V.")
box("Ground_point_ML", S, (0.505, 0.560, 0.455), (0.535, 0.567, 0.485), mat=mat_ground, level=2,
    source=f"ML 'battery mass' and MAS 'left front side member': {RB_GND}; studs on the left longitudinal member: "
           f"{RB_BODYGND}",
    note="ML/MAS ground stud on the left front longitudinal member below the battery (nut estimated 10 mm)" + POLOHA,
    faults="Rust under the cable eyelet: contact resistance. Check: undo, clean to bare metal, tighten, spray "
            "over.")

# Engine earth MHD: braided strap from the bell housing to the inner face of the left front side member.
tube("Ground_strap_engine", S, [(0.382, 0.185, 0.470), (0.43, 0.30, 0.462), (0.45, 0.40, 0.455), (0.45, 0.462, 0.455)],
     0.006, mat=mat_ground, level=2,
     source=f"MHD 'engine electrical ground, left front side member': {RB_GND}; location on the engine estimated",
     note="engine ground strap (MHD): eyelet on the clutch bell housing bolt at the front -> stud on the inner "
          "side of the left longitudinal member below the battery" + POLOHA,
     faults="Corroded or cracked engine ground strap: sensors (TDC, temperature, MAP) measure against a bad "
             "ground = nonsense values, jerking, stalling, weak cranking; weaker ignition spark; worse in the wet "
             "and in frost. Check (DIY): voltmeter between battery negative and engine block while cranking - "
             "above ~0.3 V the ground is bad; undo both ends, clean to bare metal, tighten (spanner estimated 13 "
             "mm).")
box("Ground_point_MHD", S, (0.435, 0.462, 0.440), (0.465, 0.470, 0.470), mat=mat_ground, level=2, source=RB_GND,
    note="MHD ground stud on the inner side of the left front longitudinal member (renaultbook)" + POLOHA)
box("Ground_strap_engine_eye", S, (0.372, 0.178, 0.460), (0.392, 0.192, 0.480), mat=mat_metal, level=1,
    note="strap eyelet on the engine (clutch bell housing bolt)" + POLOHA)
tube("Ground_strap_gearbox", S, [(0.27, 0.430, 0.548), (0.262, 0.48, 0.532), (0.25, 0.512, 0.505),
                                      (0.245, 0.515, 0.497)], 0.006, mat=mat_ground, level=1,
     source=f"{RB_GND} (NBA/NBB are only on the automated gearbox); on the JH3 manual estimated",
     note="ground strap gearbox -> top of the left longitudinal member (on the manual gearbox existence and "
          "location not verified)" + POLOHA,
     faults="Same as the engine ground; a cracked strap shows mainly when starting.")

# Engine fuse/relay box left next to the battery, under a plastic lid (fuseandrelay). Inside: maxi
# fuses Ef1-Ef7, Ef12; mini fuses Ef8-Ef11, Ef13; relays Er1-Er5. Layout inside is an estimate;
# Er3, Er5, Ef11, Ef13 themselves are Engine_control objects - the sockets here sit under them.
FB_LO, FB_HI = (0.28, 0.42, 0.58), (0.41, 0.58, 0.68)
box("Fusebox_engine", S, FB_LO, FB_HI, level=2, mat=mat_plastic, bevel=0.004,
    source=FUSE,
    note="fuse and relay box in the engine bay on the left next to the battery under a plastic cover "
         "(fuseandrelay): Ef1-Ef13 (Ef11 25 A main relay, Ef12 40 A fan, Ef13 15 A engine management), Er1-Er5 "
         "(Er3 20 A pump, Er5 35 A engine management). Internal layout estimated - the moulding on the cover "
         "takes precedence." + POLOHA,
    faults="Water under the cover (snow, car wash): corrosion of fuses and relays, random failures, stalling. "
            "Check (DIY): open the cover, it must be dry; pull the fuses with the pliers from the cover and look "
            "at the wire; try swapping relay Er5 or Er3 with one of the same type (Er1/Er2 35 A, Er4 20 A).")
shell("Fusebox_engine_cover", S, (FB_LO[0] - 0.003, FB_LO[1] - 0.003, FB_HI[2] - 0.010),
      (FB_HI[0] + 0.003, FB_HI[1] + 0.003, FB_HI[2] + 0.045), 0.0025, mat=mat_plastic, level=2, source=FUSE,
      note="plastic box cover (clipped on); the underside usually has a moulded fuse and relay layout",
      faults="Cover not fully closed or cracked: water gets in.")
RELAYS = {"Er5": (0.300, 0.460), "Er3": (0.340, 0.460), "Er4": (0.375, 0.460), "Er1": (0.300, 0.425),
          "Er2": (0.340, 0.425)}
RELAY_TXT = {"Er5": "engine management main relay 35 A", "Er3": "fuel pump relay 20 A",
             "Er4": "A/C compressor / fan 1st speed relay 20 A",
             "Er1": "left window heating relay 35 A", "Er2": "right window heating relay 35 A"}
for nm, (x, y) in RELAYS.items():
    box(f"Socket_relay_{nm}", S, (x, y, FB_HI[2] - 0.001), (x + 0.03, y + 0.03, FB_HI[2] + 0.002), mat=mat_metal,
        level=1, source=f"{FUSE} (function); position in the box estimated",
        note=f"relay socket {nm}: {RELAY_TXT[nm]}" + POLOHA)
MINI = {"Ef8": 0.350, "Ef9": 0.360, "Ef10": 0.370, "Ef11": 0.380, "Ef13": 0.390}
MINI_TXT = {"Ef8": "15 A fog lamps", "Ef9": "15 A heated seats", "Ef10": "15/25 A air conditioning / fan",
            "Ef11": "25 A engine management main relay", "Ef13": "15 A engine management"}
for nm, x in MINI.items():
    box(f"Socket_fuse_{nm}", S, (x, 0.50, FB_HI[2] - 0.001), (x + 0.006, 0.52, FB_HI[2] + 0.002), mat=mat_metal,
        level=1, source=f"{FUSE} (values); position estimated", note=f"fuse socket {nm} ({MINI_TXT[nm]})" + POLOHA)
MAXI = {"Ef1": "40 A right window heating", "Ef2": "40 A left window heating", "Ef3": "50 A ABS/ESP",
        "Ef4": "60 A immobiliser and fuses F28-F31", "Ef5": "60 A cabin fuses", "Ef6": "30 A ABS/ESP",
        "Ef7": "30 A rear window and mirror heating", "Ef12": "40 A radiator fan"}
for n, (nm, txt) in enumerate(MAXI.items()):
    x = 0.290 + 0.0135 * n
    box(f"Fuse_maxi_{nm}", S, (x, 0.535, FB_HI[2] - 0.001), (x + 0.010, 0.560, FB_HI[2] + 0.025), mat=mats[S],
        level=1, source=f"{FUSE} (values); position estimated", note=f"maxi fuse {nm} {txt}" + POLOHA,
        faults="Blown maxi fuse: the whole circuit dead (Ef4/Ef5 = half the cabin). Check: the wire through the "
                "window.")
tube("Cable_plus_fusebox", S, [(0.450, 0.450, 0.712), (0.43, 0.445, 0.70), (0.418, 0.440, 0.66),
                                        (0.405, 0.440, 0.640)], 0.0065, mat=mat_plus, level=1, source=ESTIMATE,
     note="main supply from the positive terminal to the fuse box" + POLOHA,
     faults="Loose eyelet on the terminal: everything goes out at once (dashboard, engine).")
box("Fusebox_cabin", S, (-0.90, 0.50, 0.55), (-0.84, 0.66, 0.70), mat=mat_plastic, level=1,
    source=f"F1-F39 in the cabin: {FUSE}; position estimated",
    note="cabin fuses on the left under the dashboard (F1-F39, R1-R2)" + POLOHA)

# Starter on the front of the bell housing under the intake manifold; reached from above after the
# air box is removed (renaultbook: + terminal nut (1) 8 Nm, excitation nut (2) 5 Nm, bolts (3) 44 Nm,
# dowel pin in the block).
cyl("Starter", S, (0.37, 0.03, 0.33), 0.040, 0.14, "Y", level=2,
    source=f"{RB_STARTER} (access from above after removing the filter housing, dowel in the block); size "
           "estimated",
    note="starter on the clutch bell housing at the front under the intake manifold, pinion to the flywheel ring "
         "gear; removal: battery negative, filter housing, nut (1) of the positive terminal, nut (2) of the "
         "solenoid terminal, bolts (3); refit 44 Nm, terminals 8 / 5 Nm; check the dowel in the block "
         "(renaultbook)",
    faults="Worn starter or brushes: clicks, cranks slowly, sometimes does not engage. Check: voltage at the "
            "terminal while cranking (above 9.5 V); corroded solenoid terminal = just a click.")
cyl("Starter_solenoid", S, (0.37, 0.065, 0.385), 0.022, 0.07, "Y", level=1, source=RB_STARTER,
    note="starter solenoid with terminals on the rear face")
cyl("Starter_terminal_plus", S, (0.385, 0.026, 0.392), 0.0055, 0.012, "Y", mat=mat_metal, seg=6, level=2,
    source=RB_STARTER, note="starter positive terminal (1): nut 8 Nm (spanner estimated 13 mm)" + POLOHA,
    faults="Corroded or loose: starter cranks slowly or only clicks.")
cyl("Starter_terminal_excitation", S, (0.356, 0.026, 0.392), 0.0040, 0.012, "Y", mat=mat_metal, seg=6, level=2,
    source=RB_STARTER, note="starter solenoid terminal (2): nut 5 Nm (spanner estimated 8 mm)" + POLOHA,
    faults="Loose solenoid wire: turning the key does nothing.")
for k, (x, z) in enumerate(((0.340, 0.300), (0.400, 0.300), (0.400, 0.360)), 1):
    cyl(f"Starter_bolt_{k}", S, (x, 0.108, z), 0.005, 0.03, "Y", mat=mat_metal, seg=6, level=1,
        source=f"bolts (3) 44 Nm: {RB_STARTER}; number and position estimated",
        note=f"starter bolt {k} into the bell housing flange, 44 Nm" + POLOHA)
tube("Cable_starter", S, [(0.450, 0.450, 0.712), (0.44, 0.41, 0.66), (0.425, 0.30, 0.55), (0.405, 0.14, 0.44),
                           (0.390, 0.05, 0.40), (0.385, 0.032, 0.392)], 0.007, mat=mat_plus, level=2,
     source=f"{RB_STARTER} (positive terminal 8 Nm); {RB_INTAKE} (power terminal (11) is also disconnected when "
            "removing the intake); route estimated",
     note="heavy positive cable battery -> starter positive terminal")
tube("Cable_excitation_starter", S, [(0.356, 0.032, 0.392), (0.37, 0.05, 0.44), (0.41, 0.14, 0.485), (0.44, 0.30, 0.575),
                                  (0.416, 0.43, 0.62)], 0.0025, mat=mat_harness, level=1,
     note="starter solenoid wire (from the cabin via the fuse box)" + POLOHA)

# Alternator low on the timing-belt (right) side; removed from below via the right wheel arch
# (renaultbook: under-tray, right wheel, liner, belt; connector (1), B+ nut (2) 21 Nm, bolts (3) 25 Nm).
cyl("Alternator", S, (0.395, -0.1975, 0.42), 0.065, 0.115, "Y", level=2,
    source=f"{RB_ALT} (access from below through the right wheel arch = low on the right by the belt); size "
           "estimated",
    note="alternator low on the right on the accessory belt side; removal from below: undertray, right front "
         "wheel and arch liner, belt, connector (1), B+ nut (2), bolts (3); refit bolts 25 Nm, B+ nut 21 Nm; "
         "compress the bushes (4) with pliers (renaultbook)",
    faults="Faulty regulator or brushes: charge warning light, low voltage - ECU and coil then make errors, the "
            "LPG unit switches off. Check (DIY): running, 13.8-14.5 V at the battery, with lights and heater on "
            "it does not drop below 13.5 V.")
cyl("Alternator_pulley", S, (0.395, -0.268, 0.42), 0.028, 0.022, "Y", mat=mat_metal, level=1,
    note="alternator pulley (poly-V)")
cyl("Alternator_terminal_B", S, (0.445, -0.133, 0.455), 0.006, 0.014, "Y", mat=mat_plus, seg=6, level=2, source=RB_ALT,
    note="alternator B+ terminal (2), nut 21 Nm (spanner estimated 13 mm)" + POLOHA,
    faults="Loose B+ nut: alternator does not charge, the terminal burns.")
conn("Alternator_connector", S, (0.435, -0.133, 0.395), (0.020, 0.014, 0.016), source=RB_ALT, level=2,
     note="alternator connector (1): regulator, charge warning light" + POLOHA)
for k, z in enumerate((0.489, 0.351), 1):
    cyl(f"Alternator_bolt_{k}", S, (0.395, -0.19, z), 0.005, 0.15, "Y", mat=mat_metal, seg=6, level=2,
        source=f"bolts (3) 25 Nm, bushes (4): {RB_ALT}; position estimated",
        note=f"alternator through bolt {k}/2 into the bracket on the block, 25 Nm")
tube("Cable_alternator", S, [(0.445, -0.126, 0.455), (0.445, -0.04, 0.445), (0.42, 0.01, 0.42),
                              (0.39, 0.032, 0.392)], 0.005, mat=mat_plus, level=1,
     note="alternator B+ charging cable to the starter positive terminal (route estimated)")


# --- checks --------------------------------------------------------------------------------
print("HT leads (model vs Beru ZEF1604 540/490/490/492 mm, order to cylinders not stated):")
for i, (k, ln) in sorted(lead_lengths.items()):
    print(f"  HT_lead_{i} (tower {k}): {ln * 1000:.0f} mm")
print(f"WELL depth from the cover to the spark plug seat {WELL_DEPTH * 1000:.0f} mm (estimate)")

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


render_view(os.path.join(ROOT, "renders", f"{PKG}_L3_coil.png"), (0.24, 0.0, 0.70), 0.55, (0.8, 0.9, 1.0))
render_view(os.path.join(ROOT, "renders", f"{PKG}_L3_battery.png"), (0.45, 0.48, 0.60), 0.75, (0.9, 0.6, 0.9))
render_view(os.path.join(ROOT, "renders", f"{PKG}_L3_starter_alternator.png"), (0.39, -0.05, 0.42), 0.75,
            (1.0, 0.2, 0.35))

counts = {n: len(cols[n].objects) for n in SYSTEMS}
levels = {}
for o in bpy.data.objects:
    if o.get("system") in SYSTEMS:
        levels.setdefault(o["system"], {}).setdefault(o["level"], 0)
        levels[o["system"]][o["level"]] += 1
print(f"{PKG} L3 OK", counts, "total", sum(counts.values()), "levels", levels)
