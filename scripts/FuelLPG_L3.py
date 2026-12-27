"""Level 3, work package FuelLPG: systems Fuel_Intake (air intake, petrol supply, EVAP) and LPG of the
Dacia Logan MCV II 1.2 16V (D4F 734, factory petrol + LPG, 2014).

Self-contained: rebuilds every object of the two systems (refined from scripts/Powertrain_L2.py, which is not
loaded) with the repair detail - clamps, bolts, quick connectors, solenoid coils, sockets, hoses with their
sourced inner diameters - and writes parts/FuelLPG_L3.blend (collections Fuel_Intake and LPG only) plus
renders/FuelLPG_L3*.png. When dacia-logan.blend exists it is read afterwards (without saving) to check
clashes against the other systems and to render the parts in context.

Run:  blender -b --factory-startup --python scripts/FuelLPG_L3.py
Status per part: status/L3_FuelLPG.md; sourced dimensions: reference/L3_FuelLPG.csv.

Fixed interfaces kept (INTERFACES.md and the Engine_control objects the harness package owns): throttle body
(Engine_control) at (0.43, 0.065..0.125, 0.60) axis Y - the air-box duct ends on its +Y face; petrol injector
plugs Connector_injector_i; fuel pump plug Connector_fuel_pump (-2.05, 0.19, 0.39); LPG tank centre
(-3.20, 0, 0.36) in the body's spare-wheel well; petrol tank X -2.42..-1.78; LPG_harness_switch ends at
LPG_switch (-1.30, 0.045, 0.47); heater hoses Hose_heater_* (Cooling) where the reducer water T-pieces sit.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
PKG = "FuelLPG"
SYSTEMS = c.PACKAGES[PKG]

# --- sources (what each says: status/L3_FuelLPG.md, "Sources") ------------------------------------
RB = "https://www.renaultbook.ru/en/Logan/2/"
RB_AIRBOX = RB + "power/exhaust/block-vozdushnogo-filtra-dvigatel-d4f-1-2-l"
RB_INTAKE = RB + "power/exhaust/vpusknoy-kollektor"
RB_THROTTLE = RB + "power/exhaust/drosselnaya-zaslonka"
RB_FUEL = RB + "power/fuel/sistema-pitaniya-dvigatelya-d4f-1-2-l"
RB_TANK = RB + "power/fuel/toplivnyy-bak-i-toplivoprovody"
RB_LINES = RB + "power/fuel/toplivoprovody-sistemy-topliva"
RB_EVAP = RB + "power/fuel/sistema-ulavlivaniya-parov-topliva"
RB_EXHMAN = RB + "power/exhaust/vypusknoy-kollektor-dvigatelya-d4f-1-2-l"
AD = "https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608"
AD_LPG = "https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-lpg-17987"
MM_MODULE = ("https://www.winparts.co.uk/engine-parts-accessories/fuelsystem/fuel-pump/c721/fuel-supply-module/"
             "p1374436.html")
OMEGAS = "https://hybridsupply.de/wp-content/uploads/hsd_9462.pdf"
LR_LI10 = "https://www.agsiedlik.pl/filter-fazy-cieklej-reduktora-lr-li10-dacia-renault-i2995.html"
FLONE = "https://www.piecesgpl.fr/filtres-gpl/77-filtre-gpl-gazeux-male-14mm.html"
RS = "https://roulez-serein.fr/probleme-dacia-sandero-gpl-pannes-injecteurs-voyant/"
SE = ("https://www.se.pl/auto/testy/dacia-sandero-12-16v-lpg-test-opinie-zdjecia-dziennik-dzien-6-podsumowanie-"
      "wszystko-o-sandero-aa-gMHs-Rb1Z-hkrB.html")
STAKO = "https://nagaz24.com/stako-zbiornik-wewn-600-200-42-ztw"
AT02 = ("https://www.agsiedlik.pl/en/tomasetto-at02-sprint-multivalve-toroidal-height-20020430-standard-6-"
        "i4699.html")
LARGUS_GPL = "https://www.largus.fr/actualite-automobile/corrosion-du-reservoir-gpl-dacia-et-renault-assument-8617390.html"
ESTIMATE = "estimate"
POLOHA = "; exact position estimated"

# --- scene ---------------------------------------------------------------------------------------
c.reset_scene()
cols = {n: c.collection(n) for n in SYSTEMS}
mats = {n: c.material(n) for n in SYSTEMS}
mat_hose = c.material("Hose_rubber", (0.05, 0.05, 0.06, 1.0), roughness=0.8)
mat_rubber = c.material("Rubber", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mat_metal = c.material("Metal", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
mat_conn = c.material("Connector", (0.90, 0.20, 0.60, 1.0))      # magenta: every connector stands out
mat_harness = c.material("Harness", (0.02, 0.02, 0.02, 1.0), roughness=0.7)
mat_copper = c.material("Copper", (0.85, 0.45, 0.20, 1.0), metallic=0.8, roughness=0.3)
mat_plastic = c.material("Plastic_black", (0.12, 0.12, 0.13, 1.0), roughness=0.6)
mat_fuelline = c.material("Fuel_line_plastic", (0.85, 0.85, 0.80, 1.0), roughness=0.5)
mat_coil = c.material("Coil_valve", (0.15, 0.15, 0.55, 1.0), roughness=0.5)   # blue: solenoid coils
mat_filter = c.material("Filter_paper", (0.92, 0.88, 0.70, 1.0), roughness=0.9)
mat_sensor = c.material("Engine_control")    # same cyan as the sensor system, so sensors read as sensors

CONN_FAULTS = ("Corroded or loose contacts, moisture: intermittent signal, the engine jerks or switches to "
                "petrol. Check: disconnect, inspect the pins (green deposit, bent pin, water), whether the latch "
                "holds; clean with contact spray, click it home audibly.")

CYL_Y = [0.0745, -0.0010, -0.0765, -0.1520]   # cylinder 1 at the flywheel end (+Y), as Powertrain_L2
AIRBOX_Z = (0.765, 0.86)


def put(o, system, level, source, note="", faults="", mat=None):
    c.tag(o, system, level, source, note, faults)
    if mat is not None:
        o.data.materials.clear()
        o.data.materials.append(mat)
    elif not o.data.materials:
        o.data.materials.append(mats[system])
    return o


def _obj(name, bm, system):
    return c.mesh_from_bmesh(name, bm, cols[system])


def box(name, system, lo, hi, level=1, source=ESTIMATE, note="", faults="", mat=None, bevel=0.0):
    centre = [(a + b) / 2 for a, b in zip(lo, hi)]
    size = [b - a for a, b in zip(lo, hi)]
    o = c.box(name, centre, size, cols[system], None, bevel=bevel)
    return put(o, system, level, source, note, faults, mat)


def cyl(name, system, centre, r, depth, axis, level=1, source=ESTIMATE, note="", faults="", mat=None, seg=24):
    o = c.cylinder(name, centre, r, depth, cols[system], None, axis=axis, segments=seg)
    return put(o, system, level, source, note, faults, mat)


def tube(name, system, pts, r, level=1, source=ESTIMATE, note="", faults="", mat=None, smooth=True):
    o = c.tube(name, pts, r, cols[system], None, smooth=smooth)
    return put(o, system, level, source, note, faults, mat)


AXIS_ROT = {"Z": Matrix.Identity(3),
            "X": Matrix.Rotation(math.radians(90), 3, "Y"),
            "-X": Matrix.Rotation(math.radians(-90), 3, "Y"),
            "Y": Matrix.Rotation(math.radians(-90), 3, "X"),
            "-Y": Matrix.Rotation(math.radians(90), 3, "X"),
            "-Z": Matrix.Rotation(math.radians(180), 3, "X")}


def lathe(name, system, profile, base, axis="Z", seg=24, level=1, source=ESTIMATE, note="", faults="", mat=None):
    """Body of revolution: profile [(radius, height)] along the axis, starting at `base`.

    A profile that starts and ends on the axis (radius 0) gives a closed solid; a closed loop of points
    (first == last) gives a ring (hose clamp, gasket).
    """
    bm = bmesh.new()
    verts = [bm.verts.new((r, 0.0, h)) for r, h in profile]
    edges = [bm.edges.new((a, b)) for a, b in zip(verts, verts[1:]) if a is not b]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg,
                   use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    rot = AXIS_ROT[axis]
    for v in bm.verts:
        v.co = rot @ v.co + Vector(base)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _obj(name, bm, system)
    for p in o.data.polygons:
        p.use_smooth = True
    return put(o, system, level, source, note, faults, mat)


def ring(name, system, centre, r_in, width, thick, axis, **kw):
    """Hose clamp / sealing ring around an axis, centred on `centre`."""
    rot = AXIS_ROT[axis]
    base = Vector(centre) - rot @ Vector((0, 0, width / 2))
    prof = [(r_in, 0), (r_in + thick, 0), (r_in + thick, width), (r_in, width), (r_in, 0)]
    kw.setdefault("mat", mat_metal)
    return lathe(name, system, prof, base, axis=axis, seg=28, **kw)


def bolt(name, system, head, axis, d, length, af=None, **kw):
    """Hex bolt: head at `head`, shank going along `axis` (e.g. '-Z' = screwed downwards)."""
    af = af or d * 1.6
    rh = af / math.sqrt(3)
    hh = d * 0.7
    rot = AXIS_ROT[axis]
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=rh, radius2=rh, depth=hh)
    for v in bm.verts:
        v.co = v.co + Vector((0, 0, -hh / 2))
    shank = bmesh.new()
    bmesh.ops.create_cone(shank, cap_ends=True, segments=12, radius1=d / 2, radius2=d / 2, depth=length)
    for v in shank.verts:
        bm.verts.new(v.co + Vector((0, 0, length / 2)))
    # rebuild shank faces in bm
    off = len(bm.verts) - len(shank.verts)
    bm.verts.ensure_lookup_table()
    shank.verts.index_update()
    for f in shank.faces:
        bm.faces.new([bm.verts[off + v.index] for v in f.verts])
    shank.free()
    for v in bm.verts:
        v.co = rot @ v.co + Vector(head)
    kw.setdefault("mat", mat_metal)
    o = _obj(name, bm, system)
    return put(o, system, kw.pop("level", 1), kw.pop("source", ESTIMATE), kw.pop("note", ""), kw.pop("faults", ""),
               kw.pop("mat"))


def conn(name, system, centre, size=(0.025, 0.02, 0.02), level=1, source=ESTIMATE, note="", faults=CONN_FAULTS):
    return box(name, system, [p - s / 2 for p, s in zip(centre, size)], [p + s / 2 for p, s in zip(centre, size)],
               level=level, source=source, note=note, faults=faults, mat=mat_conn, bevel=0.002)


def pleats(name, system, x0, x1, y0, y1, z0, z1, n, **kw):
    """Pleated paper element: zig-zag along X, pleat depth along Z, extruded along Y."""
    bm = bmesh.new()
    pts = []
    for i in range(2 * n + 1):
        x = x0 + (x1 - x0) * i / (2 * n)
        pts.append((x, z0 if i % 2 == 0 else z1))
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    for i in range(len(pts) - 1):
        bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    o = _obj(name, bm, system)
    m = o.modifiers.new("Thickness", "SOLIDIFY")
    m.thickness = 0.0015
    return put(o, system, kw.pop("level", 1), kw.pop("source", ESTIMATE), kw.pop("note", ""), kw.pop("faults", ""),
               kw.pop("mat", mat_filter))


def torus(name, system, centre, R, r, **kw):
    bm = bmesh.new()
    nu, nv = 48, 20
    grid = []
    for i in range(nu):
        u = 2 * math.pi * i / nu
        row = []
        for j in range(nv):
            v = 2 * math.pi * j / nv
            row.append(bm.verts.new((centre[0] + (R + r * math.cos(v)) * math.cos(u),
                                     centre[1] + (R + r * math.cos(v)) * math.sin(u),
                                     centre[2] + r * math.sin(v))))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[(i + 1) % nu][j], grid[(i + 1) % nu][(j + 1) % nv],
                          grid[i][(j + 1) % nv]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _obj(name, bm, system)
    for p in o.data.polygons:
        p.use_smooth = True
    return put(o, system, kw.pop("level", 1), kw.pop("source", ESTIMATE), kw.pop("note", ""), kw.pop("faults", ""),
               kw.pop("mat", None))


# =================================================================================================
# FUEL AND INTAKE - air path: front-panel inlet -> snorkel -> air box on the rocker cover -> duct ->
# throttle body (Engine_control) -> plenum ("accumulation chamber") -> 4 runners -> head
# =================================================================================================
S = "Fuel_Intake"
SNOW = ("Ingested snow: when driving through snow, snow goes through the grille straight into this inlet, clogs "
        "and wets the element = the car loses power, warning light (P0106 MAP out of range), recovers after "
        "standing. Check right after the event: open the bonnet, look into the inlet above the radiator and into "
        "the filter housing (snow, water, ice).")

# Inlet mouth behind the grille, between the radiator top and the front-panel cross member
# (renaultbook: breather (3) plugged into the front panel (2)).
lathe("Intake_inlet_grille", S, [(0.0, 0.0), (0.040, 0.0), (0.040, 0.004), (0.031, 0.012), (0.028, 0.040),
                               (0.0, 0.040)], (0.714, -0.11, 0.716), axis="-X", seg=24, level=2, source=RB_AIRBOX,
      mat=mat_plastic,
      note="intake inlet funnel just behind the grille, between the radiator top edge and the upper front-end "
           "crossmember; the snorkel just pulls out of it (renaultbook: disconnect the 'breather' (3) from the "
           "front panel (2))" + POLOHA,
      faults=SNOW)
tube("Intake_snorkel", S, [(0.676, -0.11, 0.716), (0.64, -0.11, 0.716), (0.605, -0.105, 0.735),
                         (0.585, -0.10, 0.790), (0.52, -0.095, 0.812), (0.445, -0.09, 0.815)], 0.026, level=2,
     source=RB_AIRBOX, mat=mat_hose,
     note="intake hose (breather) from the front end to the filter housing: below the upper front-end "
          "crossmember, behind it up and back; push-fitted at both ends - disconnect both ends (renaultbook step "
          "1). Diameter and shape estimated",
     faults="Slipped off or cracked: draws warm engine air (less power), or snow and water. Check: both ends "
             "fitted, dry inside.")

# Air box: lower shell pried onto the rocker cover, cover held by screws (renaultbook: bolts (1) of the cover).
AB0 = AIRBOX_Z[0]
box("Air_filter_housing", S, (0.10, -0.22, AB0), (0.42, 0.06, 0.815), level=3, source=RB_AIRBOX,
    mat=mats[S], bevel=0.012,
    note="lower part of the filter housing: seated on the head cover (prised off), at the left (+Y) end a neck "
         "onto the throttle body secured by a clip (4); the oil breather (5) and gearbox breather (6) lead into "
         "the housing (renaultbook). Removal: disconnect the snorkel (1), clip (4), hoses (5) and (6), prise off "
         "the cover, slide right (−Y) off the throttle. Fitting: slide left onto the throttle, down onto the "
         "cover. Housing size estimated",
    faults="Wet or snow-clogged element: the engine chokes, loss of power, warning light (intake pressure). "
            "Cracked housing or badly seated element: unfiltered air = cylinder wear.")
box("Air_filter_cover", S, (0.10, -0.22, 0.815), (0.42, 0.06, AIRBOX_Z[1]), level=3, source=RB_AIRBOX,
    mat=mats[S], bevel=0.012,
    note="filter housing lid, held by bolts (1) (renaultbook; number and size estimated). Element replacement: "
         "remove the housing, undo the lid bolts, clean the housing, insert a new element")
for k, (x, y) in enumerate(((0.115, -0.205), (0.26, -0.205), (0.405, -0.205), (0.115, 0.045), (0.26, 0.045),
                            (0.405, 0.045)), 1):
    bolt(f"Air_filter_bolt_{k}", S, (x, y, AIRBOX_Z[1] + 0.003), "-Z", 0.005, 0.04, af=0.009,
         level=2, source=RB_AIRBOX, note="filter lid bolt (1) (renaultbook); number and size estimated")
for k, x in enumerate((0.16, 0.36), 1):
    cyl(f"Air_filter_clip_{k}", S, (x, -0.10, (0.74 + AB0) / 2 + 0.002), 0.010, AB0 - 0.74, "Z",
        mat=mat_rubber, level=2, source=RB_AIRBOX,
        note="rubber filter housing stud pushed into the head cover - the housing is prised off it (renaultbook); "
             "number and position estimated", faults="Hardened rubber: the housing rattles and sits crooked, the clip at the "
                                     "throttle leaks.")
pleats("Air_filter_element", S, 0.135, 0.385, -0.195, 0.035, 0.788, 0.826, 22, level=1, source=RB_AIRBOX,
       note="pleated paper element under the lid (replace every 15 000 km); size estimated - catalogue size for "
            "the D4F Logan II not found",
       faults="Clogged: less power. Damp from snow or water: chokes the engine, P0106/P0171. Check: pull it out "
               "- dry, grey, light shows through; replace a wet or black one.")
box("Air_filter_element_frame", S, (0.13, -0.20, 0.812), (0.39, 0.04, 0.818), mat=mat_rubber, level=1,
    note="rubber sealing frame of the element (clamped between housing and lid)",
    faults="Element not seating in the frame: unfiltered air bypasses the element.")
cyl("Air_filter_neck_snorkel", S, (0.43, -0.09, 0.815), 0.029, 0.03, "X", mat=mats[S], level=2,
    source=RB_AIRBOX, note="housing neck for the intake snorkel (front)")
cyl("Air_filter_neck_breather_oil", S, (0.25, 0.064, AB0 + 0.009), 0.009, 0.014, "Y", mat=mats[S],
    level=2, source=RB_AIRBOX,
    note="connection of the crankcase breather hose (5) (Engine, Breather_crankcase) on the left (+Y) housing "
         "wall, where the hose from EngineCooling L3 ends" + POLOHA)
cyl("Air_filter_neck_gearbox", S, (0.117, 0.054, AB0 - 0.006), 0.005, 0.014, "Z", mat=mats[S], level=2,
    source=RB_AIRBOX,
    note="gearbox breather connection (6) (Clutch_Gearbox, Breather_gearbox) on the underside of the housing by "
         "the left rear corner, where the hose from GearboxExhaust L3 ends" + POLOHA)
tube("Air_filter_outlet", S, [(0.385, 0.035, AB0), (0.40, 0.08, 0.750), (0.43, 0.15, 0.715),
                                   (0.43, 0.158, 0.65), (0.43, 0.145, 0.60), (0.43, 0.128, 0.60)], 0.026,
     level=2, source=RB_AIRBOX, mat=mat_hose,
     note="rubber elbow from the bottom of the housing down to the throttle body neck (Pierburg, Engine_control), "
          "secured by a clip (4); the housing slides off the throttle to the right (renaultbook). Shape estimated",
     faults="Cracked rubber or loose clip: unmetered air after the filter = the MAP sees a different pressure, "
             "fluctuating idle, lean mixture (P0171). Check: bend the rubber and look for cracks in the folds.")
ring("Air_filter_clamp_flap", S, (0.43, 0.136, 0.60), 0.027, 0.012, 0.002, "Y", level=3,
     source=f"{RB_AIRBOX}; {RB_THROTTLE}",
     note="clip (4) holding the filter housing on the throttle body: unfasten (renaultbook). Clip type not "
          "verified",
     faults="Clip not seated after removing the filter = unmetered air, the engine runs worse after the repair. "
             "Check: the clip goes round the throttle neck behind its lip.")

# Plenum + runners + flange (renaultbook intake manifold: throttle with accumulation chamber, gasket,
# bolts (12) to the rocker cover and (13) to the head, 6 Nm then 10 Nm, Loctite Frenetanch on the head bolts).
box("Intake_plenum", S, (0.40, -0.205, 0.50), (0.475, 0.062, 0.655), level=3, source=RB_INTAKE, mat=mats[S],
    bevel=0.022,
    note="plastic intake manifold with a chamber (accumulation chamber) at the front by the radiator; throttle "
         "body at the left end (9 Nm, new seal), MAP and air temperature on top, carries the fuel rail, dipstick "
         "and HT leads. Removal (renaultbook): battery negative, filter housing, oil neck, oil breather, booster "
         "and petrol vapour hoses, MAP, air temperature, injector and throttle connectors, fuel supply, HT leads, "
         "rail, dipstick, starter terminal, bolts to the cover (12) and to the head (13); fit with a new seal, 6 "
         "Nm then 10 Nm in sequence, head bolts with Loctite Frenetanch. Shape estimated",
    faults="Leaking intake gasket or cracked manifold: unmetered air, fluctuating revs, stalling on lifting off "
            "the throttle, P0171. Check: listen for hissing with the engine running, carefully spray brake "
            "cleaner on the joint - revs change = leak.")
for i, y in enumerate(CYL_Y, 1):
    # runner 1 leaves the plenum inboard of the throttle body (Y >= 0.065) and only turns to its port behind it
    mid = [(0.40, 0.028, 0.620), (0.37, 0.048, 0.634), (0.348, y, 0.632)] if i == 1 else \
          [(0.40, y, 0.622), (0.365, y, 0.634)]
    tube(f"Intake_runner_{i}", S, [(0.44, min(y, 0.025), 0.575)] + mid + [(0.336, y, 0.628)], 0.017,
         level=1, source=RB_INTAKE, mat=mats[S],
         note=f"intake runner of cylinder {i}: in it the LPG nozzle (LPG_nozzle_{i}) and above the entry into the "
              "head the petrol injector; shape estimated")
box("Intake_flange_head", S, (0.3225, -0.205, 0.600), (0.3375, 0.105, 0.655), level=2, source=RB_INTAKE,
    mat=mats[S], bevel=0.003, note="intake manifold flange on the head (bolts 13)")
box("Intake_seal", S, (0.3205, -0.205, 0.602), (0.3225, 0.105, 0.653), level=2, source=RB_INTAKE,
    mat=mat_rubber, note="intake manifold gasket - a new one after every removal; degrease the faces "
                         "(renaultbook)",
    faults="Old or damaged gasket: unmetered air, P0171, fluctuating idle.")
for k, y in enumerate((-0.19, -0.115, -0.04, 0.035, 0.095), 1):
    bolt(f"Intake_bolt_head_{k}", S, (0.3405, y, 0.645), "-X", 0.006, 0.03, af=0.010, level=2, source=RB_INTAKE,
         note="intake manifold to head bolt (13): 6 Nm, then 10 Nm in sequence, Loctite Frenetanch (renaultbook); "
              "number and M6/10 mm spanner estimated")
for k, y in enumerate((-0.14, -0.06, 0.01), 1):
    bolt(f"Intake_bolt_cover_{k}", S, (0.40, y, 0.718), "-Z", 0.006, 0.03, af=0.010, level=2, source=RB_INTAKE,
         note="intake manifold to head cover bolt (12): 6 Nm, then 10 Nm (renaultbook); number estimated")
tube("Intake_tongue_cover", S, [(0.40, -0.15, 0.712), (0.40, 0.018, 0.712)], 0.006, smooth=False, mat=mats[S],
     level=2, source=RB_INTAKE, note="manifold lug with bolts (12) to the head cover")
ring("Intake_seal_flap", S, (0.43, 0.0635, 0.60), 0.024, 0.003, 0.006, "Y", level=2, source=RB_THROTTLE,
     mat=mat_rubber, note="seal between the intake chamber and the throttle body: a new one after every removal "
                          "(renaultbook)",
     faults="Leaking: unmetered air after the throttle = high/fluctuating revs, throttle adaptation fails.")

# Fuel rail, injectors, supply quick connector (renaultbook: rail bolts (1) to the manifold, clamps (2),
# injectors (3), new seals and clips every time, 3.5 bar constant, 80-120 l/h, calibrate after refit).
tube("Fuel_rail", S, [(0.355, -0.205, 0.686), (0.355, 0.085, 0.686)], 0.009, smooth=False, mat=mat_metal,
     level=3, source=RB_FUEL,
     note="fuel rail, bolted to the intake manifold (1); pressure 3.5 bar constant, flow 80-120 l/h "
          "(renaultbook). Removal: battery negative, filter housing, disconnect the fuel supply (careful, petrol "
          "will run out), connectors, bolts (1), pull out the rail with the injectors",
     faults="Low pressure (weak pump, clogged strainer): no power under load on petrol. Check: workshop test "
             "with gauge Mot. 1311-01 on T-piece Mot. 1311-08 - 3.5 bar and steady.")
for k, y in enumerate((-0.185, 0.040), 1):
    bolt(f"Fuel_rail_bolt_{k}", S, (0.355, y, 0.708), "-Z", 0.006, 0.04, af=0.010, level=2, source=RB_FUEL,
         note="rail bolt (1) to the intake manifold (renaultbook); M6 and 10 mm spanner estimated")
    box(f"Fuel_rail_bracket_{k}", S, (0.345, y - 0.010, 0.676), (0.365, y + 0.010, 0.700), mat=mat_metal,
        level=1, note="rail eye for the bolt")
lathe("Fuel_rail_fitting", S, [(0.0, 0.0), (0.009, 0.0), (0.009, 0.022), (0.0055, 0.022), (0.0055, 0.04),
                                     (0.0, 0.04)], (0.355, -0.205, 0.686), axis="-Y", level=3, source=RB_FUEL,
      mat=mat_plastic,
      note="fuel supply quick connector on the rail (renaultbook: disconnect the supply from the rail (7)); "
           "squeeze the tabs and pull off, petrol comes out under pressure - rag, no naked flame",
      faults="Leaking or not fully clicked quick connector: smell of petrol, pressure drop. Check: dry, latched "
              "(pull back).")
for i, y in enumerate(CYL_Y, 1):
    lathe(f"Injector_{i}", S, [(0.0, 0.0), (0.0035, 0.0), (0.0035, 0.008), (0.0065, 0.010), (0.0065, 0.030),
                                 (0.0085, 0.032), (0.0085, 0.050), (0.0065, 0.052), (0.0065, 0.064),
                                 (0.0, 0.064)], (0.350, y, 0.616), axis="Z", level=3, source=RB_FUEL,
          note=f"petrol injector of cylinder {i}: tip in the intake port, top O-ring in the rail, held by a clip "
               "(2); on removal always new rings and clips, do not test directly on 12 V, after fitting calibrate "
               "with diagnostics (renaultbook). On LPG the LPG ECU switches it off (the signal goes through the "
               "Landi Renzo harness)",
          faults="Clogged or leaking: one cylinder misfires on petrol (may run well on LPG). Check: at idle put "
                  "a screwdriver/stethoscope on the body - the same clicking on all four; swap with another "
                  "cylinder and see whether the fault (P0301-4) goes with it.")
    ring(f"Injector_{i}_clamp", S, (0.350, y, 0.672), 0.0085, 0.004, 0.0012, "Z", level=2, source=RB_FUEL,
         note=f"retaining clip of injector {i} in the rail (2) - always new")
    box(f"Injector_{i}_socket", S, (0.358, y + 0.003, 0.652), (0.372, y + 0.017, 0.668), mat=mat_plastic,
        level=1, source=RB_FUEL,
        note=f"electrical socket on the body of injector {i}; the plug is Connector_injector_{i} (Engine_control)",
        faults=CONN_FAULTS)

# Petrol tank under the rear seat behind the floor step (Body STEP_X -1.80), above the exhaust.
box("Fuel_tank", S, (-2.43, -0.25, 0.235), (-1.83, 0.47, 0.345), level=2, bevel=0.02,
    source=f"capacity 50 l: {AD}; removal: {RB_TANK}; shape estimated",
    note="tank under the rear bench behind the floor step; removal from below by two people: right rear wheel, "
         "heat shield, filler neck bolts, tank nuts and bolts, lower it (renaultbook)",
    faults="Dirt and water at the bottom: clog the pump strainer = no power on petrol, especially with little "
            "petrol (the car still runs on LPG, petrol ages in the tank).")
box("Fuel_tank_dome", S, (-2.30, -0.10, 0.344), (-1.90, 0.235, 0.366), level=2, bevel=0.008,
    source=f"capacity 50 l: {AD}; shape estimated", note="upper part of the tank with the pump module neck")
for k, x in enumerate((-2.37, -1.89), 1):
    box(f"Fuel_tank_strap_{k}", S, (x - 0.015, -0.27, 0.228), (x + 0.015, 0.49, 0.234), mat=mat_metal, level=1,
        source=RB_TANK, note="tank strap (renaultbook: tank nuts and bolts; strap/bracket estimated)")
    for side, y in (("R", -0.27), ("L", 0.49)):
        bolt(f"Fuel_tank_bolt_{k}{side}", S, (x, y, 0.222), "Z", 0.008, 0.03, af=0.013, level=1,
             source=RB_TANK, note="tank retaining bolt/nut; size estimated (M8, 13 mm spanner)")
box("Fuel_tank_heat_shield", S, (-2.43, -0.30, 0.226), (-1.86, -0.24, 0.229), mat=mat_metal, level=2,
    source=RB_TANK, note="tank heat shield above the exhaust (renaultbook removes it when removing the tank)" + POLOHA)
# Filler pipe: from the flap down behind the right rear tyre (between the boot trim / wheel arch and the
# outer panel), then under the boot and rear floor above the axle to the tank (renaultbook: removal through
# the right rear wheel arch).
FILL = [(-2.975, -0.835, 0.79), (-3.035, -0.785, 0.765), (-3.05, -0.765, 0.70), (-3.05, -0.75, 0.42),
        (-2.95, -0.55, 0.405),
        (-2.78, -0.42, 0.405), (-2.45, -0.40, 0.400), (-2.40, -0.32, 0.33), (-2.39, -0.26, 0.30)]
tube("Filler_pipe_petrol", S, FILL, 0.018, level=2, source=RB_TANK, mat=mat_hose,
     note="filler pipe on the right: from the neck down behind the right rear wheel (between the wheel arch and "
          "the outer panel, behind the boot trim), under the boot floor and over the rear axle to the tank; held "
          "by the neck bolts, removal via the right rear wheel (renaultbook). Route estimated",
     faults="Rusted-through pipe or loose hose at the tank: smell of petrol after refuelling.")
tube("Breather_filler_pipes", S, [(-2.25, -0.10, 0.366), (-2.30, -0.30, 0.40), (-2.45, -0.36, 0.425),
                                    (-2.80, -0.38, 0.43), (-2.98, -0.60, 0.43), (-3.035, -0.712, 0.43),
                                    (-3.035, -0.712, 0.745), (-3.03, -0.76, 0.775), (-2.99, -0.80, 0.78)], 0.004, mat=mat_hose,
     level=1, smooth=False,
     source=RB_TANK, note="vapour line (2) from the tank to the neck along the filler pipe (renaultbook picture); "
                          "route estimated")
cyl("Filler_neck_petrol", S, (-2.975, -0.84, 0.79), 0.025, 0.04, "Y", level=2, source=RB_TANK,
    mat=mat_metal, note="petrol neck under the fuel flap at the right rear, next to the LPG filling valve")
cyl("Filler_neck_cap", S, (-2.975, -0.853, 0.79), 0.028, 0.012, "Y", level=1, source=RB_TANK,
    mat=mat_plastic, note="petrol cap (8)")

# Pump module (renaultbook: under the rear seat cushion, service hole plug (Car. 1363), connector, supply and
# return quick connectors, ring nut Mot. 1397, marks 9/10/11; Magneti Marelli MAM00157M = OE 172022377R,
# 3 bar, 80 l/h, Logan MCV II 1.2 LPG D4F 734).
cyl("Fuel_pump_module", S, (-2.05, 0.15, 0.30), 0.058, 0.14, "Z", level=3,
    source=f"{RB_TANK}; {MM_MODULE}",
    note="pump module with float and strainer (OE 172022377R, Magneti Marelli MAM00157M: 3 bar, 80 l/h). Access: "
         "prepare with diagnostics, battery negative, rear bench cushion, fold back the carpet, cover (Car. "
         "1363), connector, supply and return, nut Mot. 1397, pull out carefully (float); mark 9 opposite 11, "
         "tighten the nut until 10 is opposite 11 (renaultbook)" + POLOHA,
    faults="Weakening pump or clogged strainer: on petrol no power under load and uphill, stalls; runs on LPG. "
            "Check: buzzes for 1-2 s after turning the key; fuse and relay Er3; connector on the module; float "
            "with an ohmmeter (resistance changes with position).")
lathe("Fuel_pump_nut", S, [(0.058, 0.0), (0.085, 0.0), (0.085, 0.012), (0.058, 0.012),
                                      (0.058, 0.0)], (-2.05, 0.15, 0.366), axis="Z", seg=32, level=3,
      source=RB_TANK, mat=mat_plastic,
      note="plastic module union nut (8): undo/tighten with tool Mot. 1397 (or carefully with a drift); put it "
           "back on the tank right after removing the module (renaultbook)")
lathe("Fuel_pump_seal", S, [(0.058, 0.0), (0.066, 0.0), (0.066, 0.005), (0.058, 0.005),
                                       (0.058, 0.0)], (-2.05, 0.15, 0.361), axis="Z", seg=32, level=2,
      source=RB_TANK, mat=mat_rubber, note="module seal (3/7) in the tank neck",
      faults="Hardened seal: smell of petrol in the cabin under the rear bench.")
box("Fuel_pump_socket", S, (-2.065, 0.175, 0.378), (-2.035, 0.205, 0.3835), mat=mat_plastic, level=2,
    source=RB_TANK, note="module socket; plug = Connector_fuel_pump (Engine_control)",
    faults=CONN_FAULTS)
for nm, y, txt in (("supply", 0.12, "supply (5) to the engine"),
                   ("return", 0.09, "return (6) according to the renaultbook picture; where it goes is not "
                                      "verified")):
    lathe(f"Fuel_pump_fitting_{nm}", S, [(0.0, 0.0), (0.008, 0.0), (0.008, 0.02), (0.005, 0.02),
                                                  (0.005, 0.03), (0.0, 0.03)], (-2.05, y, 0.378), axis="Z",
          level=3, source=RB_TANK, mat=mat_plastic,
          note=f"quick connector {txt}; release by squeezing (renaultbook: disconnect the line connectors)",
          faults="Leaking: smell of petrol, hard starting after standing (pressure drops).")
box("Hatch_pump", S, (-2.14, 0.06, 0.437), (-1.96, 0.24, 0.449), mat=mat_metal, level=2, source=RB_TANK,
    note="service cover (plug) in the floor under the rear bench cushion (prise off with Car. 1363)")
cyl("Fuel_filter", S, (-2.05, 0.15, 0.25), 0.045, 0.03, "Z", mat=mat_filter, level=1,
    source=f"{RB_FUEL}; {RB_TANK}",
    note="strainer/filter on the pump intake in the module. renaultbook does not list an external fuel filter for "
         "the D4F, and the available 'Logan II filter replacement' guides (Wix) describe the diesel filter in the "
         "right wheel arch - so on the petrol D4F it is probably only in the module (verify by looking under the "
         "car)",
    faults="Clogged strainer (rust, dirt): loss of power on petrol under load. Replaced with the module or "
            "separately.")
# Under-floor corridor on the right, outboard of the front side member (Y -0.47..-0.56) and inboard of the
# sill (Y -0.70): petrol Y -0.585, EVAP Y -0.600, LPG Y -0.620, LPG wires Y -0.645; under the front floor at
# Z 0.205 (floor underside 0.22), under the step wall (bottom Z 0.24), then up under the raised floor.
tube("Fuel_line", S, [(-2.05, 0.12, 0.408), (-2.05, -0.05, 0.415), (-1.97, -0.30, 0.415),
                            (-1.91, -0.50, 0.35), (-1.87, -0.585, 0.25), (-1.83, -0.585, 0.205),
                            (-0.72, -0.585, 0.205), (-0.53, -0.585, 0.30), (-0.49, -0.585, 0.51), (-0.44, -0.45, 0.53),
                            (-0.36, -0.37, 0.55), (-0.10, -0.33, 0.62), (0.08, -0.30, 0.66), (0.25, -0.27, 0.668),
                            (0.33, -0.25, 0.684), (0.345, -0.245, 0.686)], 0.004, level=2, source=f"{RB_LINES}; {RB_FUEL}",
     mat=mat_fuelline, smooth=False,
     note="plastic line, 8 mm diameter (renaultbook: 8 or 10 mm), from the module under the rear floor above the "
          "exhaust, under the front sill on the right next to the side member, up in the corner by the bulkhead "
          "and along the right side of the engine to the rail quick connector; joint at least 50 cm from the "
          "catalytic converter; Legris/Raymond quick connectors are released with 8/10 mm pliers (renaultbook). "
          "Route estimated",
     faults="Pinched, chafed on the body or leaking quick connector: pressure loss, smell of petrol.")

# EVAP: canister behind the right front wing (renaultbook: remove the right front wing), purge valve, hoses.
cyl("Canister_vapour", S, (0.46, -0.745, 0.50), 0.05, 0.18, "Z", level=2, source=RB_EVAP,
    note="activated carbon canister between the inner and outer right front wing ahead of the wheel (removal: "
         "take off the right front wing, renaultbook)" + POLOHA,
    faults="Soaked with petrol (overfilling the tank): smell, rich mixture, hard starting after refuelling.")
cyl("Valve_breather_canister", S, (0.467, -0.18, 0.69), 0.015, 0.034, "X", level=1, source=RB_EVAP,
    note="canister purge solenoid valve (switched by the ECU), hose to the intake; plug = "
         "Connector_valve_canister (Engine_control)" + POLOHA,
    faults="Stuck open: rich mixture, hard starting after refuelling, fluctuating idle.")
tube("Hose_breather_tank", S, [(-2.12, -0.20, 0.366), (-2.12, -0.22, 0.40), (-1.97, -0.32, 0.40),
                                    (-1.92, -0.52, 0.33), (-1.88, -0.60, 0.24), (-1.84, -0.60, 0.205),
                                    (-0.72, -0.60, 0.205), (-0.53, -0.60, 0.30), (-0.48, -0.60, 0.51),
                                    (-0.44, -0.44, 0.505), (0.38, -0.44, 0.505), (0.42, -0.575, 0.505),
                                    (0.43, -0.62, 0.40), (0.45, -0.70, 0.395), (0.46, -0.745, 0.395),
                                    (0.46, -0.745, 0.41)], 0.004, mat=mat_hose, level=1, source=RB_EVAP,
     smooth=False, note="vapour line from the tank to the canister: under the floor on the right, in the engine "
                        "bay above the side member and under the inner wing from below into the canister (route "
                        "estimated)")
tube("Hose_purge", S, [(0.44, -0.745, 0.59), (0.36, -0.70, 0.625), (0.34, -0.55, 0.645), (0.35, -0.42, 0.705),
                         (0.42, -0.24, 0.715), (0.45, -0.19, 0.70)], 0.004, mat=mat_hose, level=1,
     source=RB_EVAP, note="canister -> valve, over the wheel and ahead of the strut tower into the engine bay "
                          "(route estimated)")
tube("Hose_purge_intake", S, [(0.452, -0.18, 0.69), (0.448, -0.16, 0.668), (0.455, -0.14, 0.655)],
     0.004, mat=mat_hose, level=2, source=RB_INTAKE,
     note="valve -> intake chamber ('gasoline vapor ventilation pipe (4)' is disconnected when removing the "
          "intake)")
tube("Hose_vacuum_booster", S, [(0.425, 0.012, 0.652), (0.41, 0.02, 0.705), (0.375, 0.06, 0.73), (0.35, 0.115, 0.735),
                                     (0.30, 0.20, 0.765),
                                     (0.0, 0.30, 0.71), (-0.20, 0.31, 0.70), (-0.33, 0.30, 0.72)], 0.007,
     mat=mat_hose, level=2, source=f"{RB_INTAKE}; {RB_EXHMAN}",
     note="vacuum from the intake chamber to the brake booster (Chassis); disconnected when removing the intake "
          "(3) and the exhaust manifold",
     faults="Cracked hose or non-return valve: hard brake pedal and unmetered air = fluctuating revs, stalling. "
             "Check: hissing at the hose with the engine running.")

# =================================================================================================
# LPG - factory Landi Renzo (Omegas generation): toroidal tank + multivalve in the spare-wheel well,
# filler under the fuel flap, 8/6 mm copper lines under the floor, reducer with solenoid on the body,
# 14 mm gas hose -> FL-ONE gas filter -> injector rail with pressure/temperature sensor -> 6 mm hoses ->
# nozzles M8 in the runners; LPG ECU with 56-way connector; switch on the console (Body).
# =================================================================================================
S = "LPG"
TANK = (-3.20, 0.0, 0.36)
TR, Tr = 0.200, 0.100            # 600 x 200 mm toroid (STAKO 600/200/42: 42 l water, 33.6 l usable)
torus("LPG_tank", S, TANK, TR, Tr, level=2,
      source=f"size 600 x 200, 42 l / 33.6 l usable: {STAKO} (type of tank, OE not verified); 32 l usable: "
             f"{AD_LPG}; 34 l under the boot: {SE}; position: INTERFACES.md",
      note="toroidal steel tank in the spare-wheel well (under the boot floor); filled to 80 % (multivalve); held "
           "by bolts through the bottom of the well",
      faults="Corrosion from outside (water and salt in the well): Dacia replaced tanks on the Logan I at its "
              "own expense; cracks = gas leak. Check: lift the boot floor, well dry, tank without rust blisters; "
              "tank label - service life 10 years from manufacture (then replacement or inspection per "
              "regulations).")
box("LPG_tank_label", S, (-3.43, -0.04, 0.42), (-3.42, 0.04, 0.45), mat=mat_metal, level=1,
    note="tank label: manufacturer, type approval, date of manufacture, capacity - on a ten-year-old car check "
         "the date")
for k, ang in enumerate((45, 135, 225, 315), 1):
    a = math.radians(ang)
    x, y = TANK[0] + 0.20 * math.cos(a), 0.20 * math.sin(a)
    box(f"LPG_tank_console_{k}", S, (x - 0.02, y - 0.02, 0.231), (x + 0.02, y + 0.02, 0.262), mat=mat_metal,
        level=1, source=STAKO, note="tank foot on the bottom of the well (kit: bolts with washers and nuts)")
    bolt(f"LPG_tank_bolt_{k}", S, (x, y, 0.268), "-Z", 0.010, 0.07, af=0.017, level=1, source=STAKO,
         note="tank bolt through the bottom of the well with a large washer underneath; M10/17 mm spanner "
              "estimated",
         faults="Loose: the tank shifts in the well and chafes the lines. Check: tightness, rust under the "
                 "washers.")

# Multivalve in the hole of the toroid (internal type, flange on the inner wall), coil, level sender,
# gas-tight box over it with two vent hoses through the well floor.
MV = (TANK[0] + 0.07, 0.0, 0.395)
box("LPG_multivalve", S, (MV[0] - 0.035, -0.035, 0.36), (MV[0] + 0.035, 0.035, 0.43), mat=mat_metal, level=2,
    bevel=0.005, source=f"{AT02}; {OMEGAS}",
    note="multivalve on a flange in the tank opening (6 bolts): fill Ø8 (M12x1) with non-return valve and 80 % "
         "fill float stem, outlet Ø6 (M10x1) with solenoid and excess-flow valve, level gauge, pressure relief "
         "valve; type (Landi Renzo/Tomasetto) not verified. Access: boot, floor, cover" + POLOHA,
    faults="Does not switch to LPG or jerks and switches to petrol: outlet coil without voltage (connector in "
            "the damp of the well), blocked excess-flow valve. Cannot refuel / takes little: 80 % float stem or "
            "non-return valve. Check: well dry, connectors dry, the coil clicks when LPG is on. Only an LPG "
            "workshop may go into the valve itself.")
cyl("LPG_multivalve_coil", S, (MV[0] - 0.005, 0.0, 0.45), 0.016, 0.04, "Z", mat=mat_coil, level=2,
    source=AT02, note="outlet solenoid coil 12 V, 11 W (AT02); pulls off after undoing the nut on top",
    faults="Broken coil or corroded connector: no gas flow, the LPG ECU reports a pressure fault and switches to "
            "petrol. Check: ohmmeter on the coil ~13 Ω (12 V / 11 W, calculated), when LPG is switched on it is "
            "magnetic.")
conn("LPG_connector_multivalve", S, (MV[0] - 0.005, 0.0, 0.482), size=(0.022, 0.016, 0.014), level=2,
     source=AT02, note="multivalve coil connector (AMP Superseal on toroidal versions, AT02)")
cyl("LPG_sensor_level", S, (MV[0] + 0.022, 0.025, 0.44), 0.012, 0.02, "Z", mat=mat_sensor, level=1,
    source=AT02, note="level sensor (0-90 Ω) on the multivalve, signal to the LED gauge at the switch",
    faults="Level gauge lies or the reserve flashes: sensor or connector. The car keeps running.")
conn("LPG_connector_level", S, (MV[0] + 0.022, 0.025, 0.462), size=(0.016, 0.014, 0.012), level=1)
lathe("LPG_cover_multivalve", S, [(0.0, 0.0), (0.105, 0.0), (0.105, 0.003), (0.098, 0.003), (0.098, 0.135),
                                   (0.0, 0.135)], (TANK[0], 0.0, 0.36), axis="Z", seg=32, level=1, source=STAKO,
      mat=mat_plastic,
      note="gas-tight cover (vapour box) over the multivalve in the tank opening; connectors and fittings "
           "underneath. The cover comes off after folding up the boot floor",
      faults="Leaking cover or a fallen-off vent hose: gas would get into the boot. Smell of gas = switch to "
              "petrol, ventilate, LPG workshop.")
PX = TANK[0] + 0.03               # floor pass-through inside the hole of the toroid
box("LPG_grommet_floor", S, (PX - 0.03, -0.08, 0.210), (PX + 0.03, 0.08, 0.235), mat=mat_rubber, level=1,
    source=STAKO, note="grommet (ventilation sleeve) in the bottom of the well: venting of the cover, fill and "
                       "outlet lines, wires")
for k, y in enumerate((-0.05, 0.05), 1):
    tube(f"LPG_breather_cover_{k}", S, [(PX - 0.015, y, 0.37), (PX - 0.015, y, 0.30), (PX - 0.015, y, 0.18)],
         0.010, mat=mat_hose, level=1, smooth=False, source=STAKO,
         note="cover vent hose through the grommet in the bottom of the well to under the car",
         faults="Blocked with snow/mud from below: the cover does not vent. Check: hose ends under the car "
                 "clear.")

# Filler valve next to the petrol neck under the fuel flap (Sandero 1.2 16V factory: se.pl). Its 8 mm line
# runs down behind the right rear wheel arch, outside the boot trim, then under the boot floor and the well.
lathe("LPG_filler_neck", S, [(0.0, 0.0), (0.020, 0.0), (0.020, 0.010), (0.013, 0.012), (0.013, 0.045),
                              (0.0, 0.045)], (-2.918, -0.856, 0.775), axis="Y", level=2,
      source=f"{SE}; Flap_tank (Body)", mat=mat_metal,
      note="LPG filling valve under the fuel flap next to the petrol neck, with a plastic plug (se.pl, Sandero "
           "1.2 16V factory LPG); refuelled via an adapter depending on the country" + POLOHA,
      faults="Dirt or ice in the valve: leaks during refuelling, the nozzle cannot be fitted. Check: plug in "
              "place, valve clean.")
cyl("LPG_filler_neck_plug", S, (-2.918, -0.859, 0.775), 0.016, 0.006, "Y", mat=mat_plastic, level=1, source=SE,
    note="plastic plug of the filling valve")
tube("LPG_filler_line", S, [(-2.918, -0.811, 0.775), (-2.93, -0.792, 0.765), (-3.048, -0.792, 0.745),
                              (-3.048, -0.792, 0.43), (-2.99, -0.50, 0.43), (-2.89, -0.34, 0.43),
                              (-2.89, -0.34, 0.20), (-2.93, -0.29, 0.20), (-3.10, -0.10, 0.20), (PX, -0.03, 0.20), (PX, -0.03, 0.30),
                              (MV[0] - 0.035, -0.02, 0.38)], 0.004, mat=mat_copper, level=2, smooth=False,
     source=AT02,
     note="Ø8 filling line (M12x1 on the multivalve, AT02) from the filling valve behind the boot trim between "
          "the wheel arch and the outer panel downwards, under the boot floor, under the bottom of the well and "
          "through the grommet into the cover; route estimated",
     faults="Rusted through or chafed: gas leak during refuelling.")
# Liquid-phase supply line Ø6 from the multivalve under the floor, right side, to the reducer.
LPG_LINE = [(MV[0] - 0.035, 0.02, 0.38), (PX, 0.03, 0.30), (PX, 0.03, 0.20), (-3.05, 0.0, 0.20),
            (-2.93, -0.27, 0.20), (-2.90, -0.32, 0.20), (-2.90, -0.32, 0.43), (-2.80, -0.30, 0.43), (-2.05, -0.30, 0.43),
            (-1.93, -0.62, 0.43), (-1.89, -0.62, 0.205), (-0.72, -0.62, 0.205), (-0.53, -0.62, 0.30),
            (-0.43, -0.62, 0.50), (-0.40, -0.52, 0.70), (-0.335, -0.45, 0.68)]
tube("LPG_line", S, LPG_LINE, 0.003, mat=mat_copper, level=1, smooth=False, source=OMEGAS,
     note="Ø6 copper liquid LPG line (multivalve outlet M10x1): from the well under the boot floor, under the "
          "raised rear floor above the exhaust and the petrol tank, under the front sill on the right next to the "
          "side member and up in the corner by the bulkhead to the reducer valve; at least 150 mm from the "
          "exhaust (Landi Renzo). Route estimated",
     faults="Dented, rusted through (salt) or chafed on the body: too little gas, jerking at high revs; leak = "
             "smell. Check from below: line in its clips, no rust or chafing.")
for k, (x, y, z) in enumerate(((-2.40, -0.30, 0.437), (-2.10, -0.30, 0.437), (-1.40, -0.62, 0.211),
                               (-1.00, -0.62, 0.211)), 1):
    box(f"LPG_line_clip_{k}", S, (x - 0.01, y - 0.008, z - 0.005), (x + 0.01, y + 0.008, z + 0.005),
        mat=mat_plastic, level=1, note="plastic clip of the line on the body (positions estimated)")

# Reducer on the body behind the right strut tower (inboard of the brake line along the inner wing): Landi
# Renzo vaporizer with solenoid valve and liquid-phase filter, water heated, MAP compensation. Model LI10
# (filter OE 169198413R fits Logan/Sandero 1.2) or IG1 (Omegas handbook) - read the label.
RED = (-0.22, -0.45, 0.60)       # base centre, standing on the Z axis
lathe("LPG_reducer", S, [(0.0, 0.0), (0.060, 0.0), (0.062, 0.010), (0.062, 0.050), (0.055, 0.062),
                          (0.045, 0.085), (0.0, 0.085)], RED, axis="Z", seg=32, level=1,
      source=f"{OMEGAS}; {LR_LI10}",
      note="Landi Renzo reducer-vaporiser (probably LI10, single-stage; Omegas manual: IG1 1870 g, 0.95 bar above "
           "intake, pressure relief valve 3.5 bar). Screwed to the body (never to the engine) below the level of "
           "the radiator top edge, heated by coolant in parallel with the heater. Verify type and location from "
           "the label" + POLOHA,
      faults="When it gets no warm water (air in the circuit, low coolant, blocked hose), the gas does not "
              "vaporise and the reducer freezes: jerking on LPG, mainly in winter and in wet weather. Worn "
              "diaphragm: fluctuating pressure. Check: with the engine running on LPG both water hoses warm, "
              "reducer not sweating or iced; coolant level.")
box("LPG_reducer_bracket", S, (RED[0] + 0.050, RED[1] - 0.028, 0.662), (-0.07, RED[1] - 0.008, 0.672),
    mat=mat_metal, level=1, source=OMEGAS, note="sheet-metal reducer bracket on the strut tower (body)")
for k, x in enumerate((RED[0] + 0.058, -0.085), 1):
    bolt(f"LPG_reducer_bolt_{k}", S, (x, RED[1] - 0.018, 0.678), "-Z", 0.006, 0.025, af=0.010, level=1,
         source=OMEGAS, note=("reducer to bracket bolt" if k == 1 else "bracket to strut tower bolt") +
         " (M6/10 mm spanner estimated)")
cyl("LPG_solenoid_valve", S, (RED[0] - 0.08, RED[1], RED[2] + 0.08), 0.018, 0.036, "X",
    mat=mat_metal, level=2, source=f"{OMEGAS}; {LR_LI10}",
    note="solenoid valve at the reducer inlet with a liquid-phase filter inside (element Ø34.7 x 20.6 mm, OE "
         "169198413R, for Logan/Sandero 1.2 Omegas); coil 12 V 11 W",
    faults="Clogged liquid-phase filter: on LPG jerks under load, cuts out, switches to petrol. Filter change 60 "
            "000 km (roulez-serein) - LPG workshop only (gas side).")
cyl("LPG_solenoid_valve_coil", S, (RED[0] - 0.08, RED[1], RED[2] + 0.115), 0.016, 0.035, "Z",
    mat=mat_coil, level=2, source=OMEGAS,
    note="reducer valve coil 12 V 11 W (Omegas IG1); the LPG ECU switches it together with the multivalve coil",
    faults="Coil without voltage (connector, wire): no gas flow = switches to petrol. Check: with LPG on, a "
            "screwdriver sticks to the coil nut; connector dry; resistance ~13 Ω.")
conn("LPG_connector_valve", S, (RED[0] - 0.08, RED[1], RED[2] + 0.142), size=(0.020, 0.016, 0.012),
     note="valve coil connector")
cyl("LPG_reducer_sensor_temperature", S, (RED[0] + 0.02, RED[1] + 0.03, RED[2] + 0.095), 0.007, 0.025, "Z",
    mat=mat_sensor, level=2, source=OMEGAS,
    note="reducer water temperature sensor (Omegas: 4.7 kΩ NTC, SICMA 2 connector); the LPG ECU uses it to switch "
         "to gas after warm-up" + POLOHA,
    faults="Faulty sensor or connector: does not switch to LPG, or switches when cold = jerking and freezing.")
conn("LPG_connector_temperature_reducer", S, (RED[0] + 0.02, RED[1] + 0.03, RED[2] + 0.115),
     size=(0.014, 0.012, 0.010), level=2, source=OMEGAS, note="SICMA 2 connector (Omegas)")
for nm, z, pts, txt in (
        ("supply", RED[2] + 0.065, [(-0.30, 0.0, 0.62), (-0.29, -0.20, 0.67), (-0.24, -0.36, 0.67)],
         "branch (T-piece) from the heater supply to the reducer"),
        ("outlet", RED[2] + 0.025, [(-0.30, -0.06, 0.60), (-0.26, -0.22, 0.62), (-0.20, -0.36, 0.625)],
         "from the reducer back to the heater return hose (T-piece)")):
    port = (RED[0] + (-0.02 if nm == "supply" else 0.02), RED[1] + 0.062, z)
    tube(f"LPG_hose_cooling_{nm}", S, pts + [(port[0], port[1] + 0.03, z), port], 0.0115, mat=mat_hose,
         level=2, source=OMEGAS, note=txt + "; 15/23 mm hoses with clips, in parallel with the heater (Omegas)",
         faults="Blocked, kinked or air-locked: reducer cold, freezes, jerks on LPG. Check: both hoses warm with "
                 "the engine running.")
    ring(f"LPG_clamp_cooling_{nm}", S, (port[0], port[1] + 0.012, z), 0.0115, 0.008, 0.0015, "Y", level=1,
         source=OMEGAS, note="reducer water hose clip")
tube("LPG_small_hose_compensation", S, [(RED[0] - 0.02, RED[1] - 0.02, RED[2] + 0.085), (-0.12, -0.42, 0.72),
                                   (0.10, -0.43, 0.69), (0.30, -0.43, 0.69), (0.43, -0.25, 0.75),
                                   (0.425, -0.17, 0.752), (0.42, -0.13, 0.71), (0.42, -0.12, 0.66)], 0.005, mat=mat_hose, level=2, source=OMEGAS,
     note="compensation (MAP) hose 5/10 mm reducer -> intake chamber (Omegas, pipe M)",
     faults="Cracked or slipped off: the reducer does not hold pressure above intake = lean mixture on LPG, "
             "unmetered air.")

# Gas phase: reducer -> 14 mm hose (<= 70 cm) -> FL-ONE filter -> 14 mm hose (<= 25 cm) -> rail.
# Mounted at increasing heights (reducer < filter < rail) so oil from the LPG does not settle in the rail.
FILT = (0.40, -0.33, 0.665)
tube("LPG_hose_reducer_filter", S, [(RED[0] + 0.062, RED[1] + 0.01, RED[2] + 0.04), (-0.05, -0.415, 0.665),
                                      (0.10, -0.40, 0.70), (0.25, -0.375, 0.71), (0.315, -0.345, 0.70),
                                      (FILT[0] - 0.045, FILT[1], FILT[2])], 0.011,
     mat=mat_hose, level=2, source=OMEGAS,
     note="gas phase, 14/22 mm hose with Clic-R clips, round the inside of the strut tower (Omegas: max 70 cm "
          "reducer-filter)", faults="Leaking clip: smell of gas in the engine bay.")
lathe("LPG_filter", S, [(0.0, 0.0), (0.008, 0.0), (0.008, 0.012), (0.026, 0.016), (0.026, 0.074), (0.008, 0.078),
                       (0.008, 0.090), (0.0, 0.090)], (FILT[0] - 0.045, FILT[1], FILT[2]), axis="X", level=2,
      source=f"{OMEGAS}; {FLONE}; {RS}",
      note="Landi Renzo FL-ONE gas-phase filter (factory-fitted at Dacia, OE 169191877R / 169193708R), inlet and "
           "outlet Ø14, element 80 µm; flow from outside to inside. Between the reducer and the rail, max 25 cm "
           "from the rail (Omegas). Body size estimated" + POLOHA,
      faults="Clogged with oil and dirt from the gas: on LPG jerks under load and at higher revs, the LPG ECU "
              "reports pressure and switches to petrol, amber 'Contrôler injection' warning light. Replace every "
              "20 000 km / yearly (roulez-serein; piecesgpl gives 60 000) - cheap part, LPG workshop.")
for k, dx in enumerate((-0.040, 0.040), 1):
    ring(f"LPG_clamp_filter_{k}", S, (FILT[0] + dx, FILT[1], FILT[2]), 0.008, 0.006, 0.0015, "X", level=2,
         source=OMEGAS, note="Clic-R clip of the filter hose (tightened with pliers)")
RAIL_Y = (-0.120, 0.030)
RAIL = (0.495, 0.700)          # x, z of the rail axis
tube("LPG_hose_filter_rail", S, [(FILT[0] + 0.045, FILT[1], FILT[2]), (0.50, -0.31, 0.672),
                                   (0.528, -0.24, 0.69), (0.525, -0.175, 0.70), (0.505, RAIL_Y[0] - 0.04, 0.70)],
     0.011, mat=mat_hose, level=2, source=OMEGAS, note="filter -> rail, 14/22 mm hose (max 25 cm)")
box("LPG_rail_injectors", S, (RAIL[0] - 0.018, RAIL_Y[0] - 0.04, RAIL[1] - 0.017),
    (RAIL[0] + 0.018, RAIL_Y[1], RAIL[1] + 0.017), level=2, bevel=0.004, source=f"{OMEGAS}; {RS}",
    note="rail of 4 Landi Renzo gas injectors (~850 g, max 3 bar, peak & hold) on a bracket by the intake "
         "chamber, above the filter; gas inlet from the right end" + POLOHA,
    faults="Gummed-up injectors (tar from the gas, Landi Renzo sensitive to gas quality): violent jerking on "
            "LPG, runs perfectly on petrol; uneven running when cold. Check: regular clicking at idle on LPG; a "
            "workshop will clean or replace the rail.")
for k, y in enumerate((RAIL_Y[0] - 0.02, RAIL_Y[1] - 0.02), 1):
    bolt(f"LPG_rail_bolt_{k}", S, (RAIL[0], y, RAIL[1] - 0.023), "Z", 0.006, 0.02, af=0.010, level=2,
         source=OMEGAS, note="M6 bolt of the rail into the bracket (Omegas: the rail has 2 M6 threads)")
box("LPG_rail_bracket", S, (RAIL[0] - 0.02, RAIL_Y[0] - 0.035, RAIL[1] - 0.023),
    (RAIL[0] + 0.02, RAIL_Y[1] - 0.005, RAIL[1] - 0.017), mat=mat_metal, level=1, source=OMEGAS,
    note="sheet-metal rail bracket (from the kit) - mounting on the intake manifold estimated")
cyl("LPG_sensor_pressure", S, (RAIL[0] + 0.029, RAIL_Y[0] - 0.025, RAIL[1]), 0.011, 0.022, "X", mat=mat_sensor,
    level=2, source=f"{OMEGAS}; {RS}",
    note="gas pressure and temperature sensor on the rail ('capteur MAP' on the rail, roulez-serein; Omegas fig. "
         "7 C)",
    faults="Faulty: the switch beeps, does not switch to gas, or jerks. Cheap part. Check: connector dry.")
conn("LPG_connector_sensor_pressure", S, (RAIL[0] + 0.047, RAIL_Y[0] - 0.025, RAIL[1]), size=(0.014, 0.018, 0.014),
     level=2, source=OMEGAS)
inj_y = [RAIL_Y[0] + 0.02 + 0.04 * k for k in range(4)]     # injector positions A..D along the rail
for i, y in enumerate(CYL_Y, 1):
    yi = inj_y[4 - i]                                         # rail order 4-3-2-1 from the gas inlet end
    cyl(f"LPG_injector_{i}", S, (RAIL[0], yi, RAIL[1] + 0.032), 0.011, 0.030, "Z", mat=mats[S], level=2,
        source=OMEGAS, note=f"gas injector of cylinder {i} in the rail (marked A-D on the injector; A = cylinder "
                            "with the blue petrol interrupt wires)" + POLOHA,
        faults="Gummed up or worn: the cylinder misfires on LPG; faulty coil - the LPG ECU reports a fault.")
    conn(f"LPG_connector_injector_{i}", S, (RAIL[0], yi, RAIL[1] + 0.055), size=(0.016, 0.014, 0.012),
         level=2, source=OMEGAS, note=f"connector of gas injector {i} (Omegas harness)")
    noz = (0.410, y - 0.012, 0.640)
    tube(f"LPG_small_hose_{i}", S, [(RAIL[0] - 0.018, yi, RAIL[1] - 0.008), (0.46, (yi + y) / 2, 0.712),
                                 (noz[0], noz[1], 0.712), (noz[0], noz[1], noz[2] + 0.016)], 0.0065, mat=mat_hose, level=2,
         source=OMEGAS, note=f"6/13 mm hose injector -> nozzle of cylinder {i}; max 18 cm, length difference max 2 "
                             "cm",
         faults="Cracked, hardened or slipped off: one cylinder misfires on LPG (P0301-4 only on gas).")
    cyl(f"LPG_nozzle_{i}", S, noz, 0.004, 0.024, "Z", mat=mat_metal, level=2, source=OMEGAS,
        note=f"gas nozzle in the intake runner of cylinder {i}: M8x1 thread into the plastic manifold with an Al "
             "washer, Ø4 hole, Ø6 barb for the hose (Omegas)" + POLOHA,
        faults="Loose nozzle in the plastic: unmetered air; blocked: the cylinder misfires on LPG.")

# LPG ECU (Omegas: vertical on the body, away from heat and water, 56-way SICMA connector with lever).
box("LPG_ECU", S, (0.39, -0.66, 0.60), (0.42, -0.54, 0.72), level=1, bevel=0.004, source=OMEGAS,
    note="Landi Renzo Omegas LPG control unit (630-680 g, 8-16 V) upright on the body at the right front between "
         "the wheel arch and the radiator (Omegas: upright, away from heat and water)" + POLOHA,
    faults="Water in the connector or a bad ground: LPG dropouts, beeping and switching to petrol (three beeps = "
            "safety mode). Diagnostics are read only by Landi Renzo software (LPG workshop).")
conn("LPG_connector_ECU", S, (0.405, -0.60, 0.735), size=(0.025, 0.07, 0.03), level=2, source=OMEGAS,
     note="56-pin SICMA 2 connector with a locking lever: pull the lever fully out, plug in, snap the lever shut "
          "(Omegas)")
box("LPG_fuse", S, (0.395, -0.535, 0.735), (0.415, -0.515, 0.755), mat=mat_plastic, level=2, source=OMEGAS,
    note="fuse holder of the LPG harness with a 20 A blade fuse (Omegas)" + POLOHA,
    faults="Blown or corroded fuse: LPG cannot be switched on, the switch does not light. Check: pull it out, "
            "inspect, measure.")
HUB = [(0.405, -0.60, 0.752), (0.39, -0.52, 0.81), (0.25, -0.47, 0.815), (0.10, -0.43, 0.80),
       (0.0, -0.405, 0.76), (-0.12, -0.42, 0.72)]          # common path of the ECU branches inboard of the strut tower
tube("LPG_harness", S, [(0.405, -0.60, 0.752), (0.43, -0.50, 0.775), (0.50, -0.30, 0.775), (0.525, -0.16, 0.77),
                       (0.525, 0.02, 0.77)], 0.006, mat=mat_harness, level=1, source=OMEGAS, smooth=False,
     note="Omegas harness: ECU -> gas injectors, sensor on the rail; branches to the petrol injectors (petrol "
          "interrupt)",
     faults="Chafed harness or connectors: misfiring on one fuel.")
tube("LPG_harness_injector_petrol", S, [(0.525, 0.02, 0.77), (0.46, 0.0, 0.745), (0.40, -0.03, 0.74),
                                          (0.385, -0.11, 0.735)], 0.004, mat=mat_harness, level=1,
     source=OMEGAS,
     note="petrol injector interrupt branch (colours yellow/green/red/blue with black by cylinder)")
tube("LPG_harness_reducer", S, HUB + [(RED[0] - 0.08, RED[1] + 0.01, RED[2] + 0.155)], 0.004, mat=mat_harness,
     level=1, source=OMEGAS, smooth=False, note="branch to the valve coil and the reducer temperature sensor")
tube("LPG_harness_multivalve", S, HUB + [(-0.30, -0.47, 0.70), (-0.46, -0.60, 0.55), (-0.53, -0.645, 0.30),
                                         (-0.72, -0.645, 0.205), (-1.89, -0.645, 0.205), (-1.95, -0.645, 0.425),
                                         (-2.05, -0.32, 0.425), (-2.80, -0.32, 0.425), (-2.91, -0.30, 0.42),
                                         (-2.91, -0.30, 0.195), (-2.95, -0.25, 0.195), (-3.10, -0.12, 0.195), (PX, -0.065, 0.195),
                                         (PX, -0.065, 0.36), (MV[0] - 0.005, -0.02, 0.482)], 0.004,
     mat=mat_harness, level=1, source=OMEGAS, smooth=False,
     note="wires to the multivalve coil and level sensor along the gas line (route estimated)", faults=CONN_FAULTS)
box("LPG_grommet_bulkhead", S, (-0.60, -0.29, 0.60), (-0.565, -0.25, 0.64), mat=mat_rubber, level=1,
    note="rubber grommet of the LPG harness in the bulkhead (position estimated)",
    faults="Grommet fallen out: water from the engine bay into the cabin along the harness.")
tube("LPG_harness_switch", S, HUB + [(-0.35, -0.30, 0.67), (-0.55, -0.27, 0.62), (-0.62, -0.27, 0.58),
                                      (-0.80, -0.175, 0.27), (-0.85, -0.175, 0.27), (-0.85, -0.175, 0.425),
                                      (-0.86, -0.10, 0.425), (-1.30, -0.10, 0.425), (-1.30, 0.04, 0.425)], 0.004,
     mat=mat_harness, level=1, source=OMEGAS, smooth=False,
     note="wire to the LPG_switch (Body/Interior) with level LEDs: through a grommet in the bulkhead, along the "
          "floor under the carpet to the tunnel, over the tunnel under the centre console back to the switch; "
          "route estimated")

# --- checks inside the package --------------------------------------------------------------------
dg = bpy.context.evaluated_depsgraph_get()


def mesh_volume(name):
    o = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_object(o, dg)
    v = bm.calc_volume()
    bm.free()
    return v


tank_l = (mesh_volume("Fuel_tank") + mesh_volume("Fuel_tank_dome")) * 1000
lpg_l = mesh_volume("LPG_tank") * 1000
print(f"TANK capacity {tank_l:.1f} l (auto-data 50 l); LPG {lpg_l:.1f} l geometrically (STAKO 42 l water, 33.6 l "
      "usable; auto-data 32 l)")


def curve_len(name):
    sp = bpy.data.objects[name].data.splines[0]
    pts = [Vector(p.co[:3]) for p in sp.points]
    return sum((a - b).length for a, b in zip(pts, pts[1:]))


for nm, lim in (("LPG_hose_reducer_filter", 0.70), ("LPG_hose_filter_rail", 0.25)):
    print(f"LENGTH {nm} {curve_len(nm):.2f} m (Omegas max {lim} m, control polygon)")
for i in range(1, 5):
    print(f"LENGTH LPG_small_hose_{i} {curve_len(f'LPG_small_hose_{i}'):.3f} m (max 0.18)")

ours = [o for o in bpy.data.objects if o.type in {"MESH", "CURVE"}]
counts = {n: len(cols[n].all_objects) for n in SYSTEMS}
levels = {n: {lv: sum(1 for o in cols[n].all_objects if o.get("level") == lv) for lv in (1, 2, 3)}
          for n in SYSTEMS}
print("FUELLPG L3", counts, levels)

# --- save ------------------------------------------------------------------------------------------
c.save(os.path.join(ROOT, "parts", f"{PKG}_L3.blend"))


def render_view(path, centre, dist, view, lens=35, size=1100, only=None):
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
    cam.data.clip_start = 0.01
    scene.camera = cam
    scene.render.resolution_x = size
    scene.render.resolution_y = int(size * 0.7)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for ob in hidden:
        ob.hide_render = False


R = os.path.join(ROOT, "renders")
render_view(os.path.join(R, f"{PKG}_L3.png"), (-1.4, -0.2, 0.45), 4.8, (0.35, -1.0, 0.9), lens=30)
render_view(os.path.join(R, f"{PKG}_L3_intake.png"), (0.40, -0.05, 0.70), 0.85, (0.8, -0.9, 0.8))
no_box = lambda o: not o.name.startswith(("Air_filter", "Intake_snorkel"))  # noqa: E731
render_view(os.path.join(R, f"{PKG}_L3_fuel_rail_LPG_rail.png"), (0.41, -0.07, 0.67), 0.55, (0.9, -0.5, 0.9),
            only=no_box)
render_view(os.path.join(R, f"{PKG}_L3_filter_open.png"), (0.26, -0.08, 0.80), 0.75, (0.4, -0.6, 1.0),
            only=lambda o: o.name != "Air_filter_cover" and not o.name.startswith("Air_filter_bolt"))
render_view(os.path.join(R, f"{PKG}_L3_reducer.png"), (-0.20, -0.46, 0.65), 0.6, (0.35, 0.25, 1.0))
render_view(os.path.join(R, f"{PKG}_L3_tank_LPG.png"), (-3.15, -0.05, 0.38), 0.95, (0.3, -0.8, 1.0),
            only=lambda o: o.name != "LPG_cover_multivalve")
render_view(os.path.join(R, f"{PKG}_L3_tank_petrol.png"), (-2.05, 0.05, 0.32), 1.3, (0.4, -0.8, 0.8))

# =================================================================================================
# Context: load the whole car (other systems) next to our parts - clash check and context renders.
# Nothing is saved after this point.
# =================================================================================================
CAR = os.path.join(ROOT, "dacia-logan.blend")
if os.path.exists(CAR):
    mine = {o.name for o in ours}
    with bpy.data.libraries.load(CAR, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n not in mine]
    ctx = bpy.data.collections.new("Context")
    bpy.context.scene.collection.children.link(ctx)
    others = []
    for o in dst.objects:
        if o is None or o.type not in {"MESH", "CURVE"}:
            continue
        if o.get("system") in SYSTEMS:
            continue
        ctx.objects.link(o)
        others.append(o)
    dg = bpy.context.evaluated_depsgraph_get()

    def bvh(o):
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        verts = [mw @ v.co for v in me.vertices]
        polys = [list(p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
        if not polys:
            return None, None
        lo = Vector((min(v.x for v in verts), min(v.y for v in verts), min(v.z for v in verts)))
        hi = Vector((max(v.x for v in verts), max(v.y for v in verts), max(v.z for v in verts)))
        return BVHTree.FromPolygons(verts, polys), (lo, hi)

    ob = {o.name: bvh(o) for o in ours}
    ot = {o.name: bvh(o) for o in others}
    sysof = {o.name: o.get("system", "?") for o in others}
    clashes = []
    for a, (ta, ba) in ob.items():
        if ta is None:
            continue
        for b, (tb, bb) in ot.items():
            if tb is None:
                continue
            if any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
                continue
            if ta.overlap(tb):
                clashes.append((a, b, sysof[b]))
    for a, b, s in sorted(clashes):
        print(f"CLASH {a} x {b} ({s})")
    print(f"CLASHES total {len(clashes)}")
    hide = lambda o: o.get("system") not in ("Body", "Glass", "Interior", "Lighting")  # noqa: E731
    render_view(os.path.join(R, f"{PKG}_L3_context_engine.png"), (0.25, -0.15, 0.62), 1.35, (0.9, -0.9, 0.9),
                only=hide)
    render_view(os.path.join(R, f"{PKG}_L3_context_underside.png"), (-1.6, -0.25, 0.30), 3.2, (0.25, -0.6, -0.7),
                lens=30, only=hide)
    render_view(os.path.join(R, f"{PKG}_L3_context_boot.png"), (-3.15, -0.1, 0.40), 1.6, (-0.4, -0.7, 1.0),
                only=lambda o: o.get("system") not in ("Glass", "Interior") and o.name not in (
                    "Floor_boot", "Tailgate", "Trim_boot", "Roof"))
