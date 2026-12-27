"""Level 3, work package EngineCooling: systems Motor and Cooling of the Dacia Logan MCV II
1.2 16V (Renault D4F 732/734, factory LPG), built self-contained (nothing loaded from Powertrain_L2).

Run:  blender -b --factory-startup --python scripts/EngineCooling_L3.py
Out:  parts/EngineCooling_L3.blend (collections Motor, Cooling), renders/EngineCooling_L3*.png

What L3 adds over Powertrain_L2 (repair detail, sources in status/L3_EngineCooling.md):
- valve gear for the manual valve clearance check: SOHC, forked roller rockers on two rails with
  one adjusting screw + nut per valve (no hydraulic tappets, no shims), rocker cover shell with gasket;
- head gasket, cylinder head with 10 head bolts, pistons, crankshaft;
- timing belt drive: crank sprocket, cam pulley (2:1), toothed water pump, eccentric tension roller
  (no idler), upper and lower timing covers, oil pump housing with the timing mark;
- oil paths: filler neck, dipstick, oil filter with its boss, sump with drain plug, both crankcase
  ventilation hoses and the oil separator, flywheel bottom cover;
- cooling: radiator with tanks, necks and rubber mounts, fan motor, water chamber with thermostat,
  gasket, 3 bolts and bleed screw, pump inlet pipe, expansion tank with neck/cap, air bleed hose,
  heater hoses split at the two T-pieces where the LPG reducer hoses (FuelLPG) connect,
  spring clamps on every hose end;
- engine mounts with their bolts: right mount (timing end), left gearbox mount, rear torque rod,
  multifunction accessory bracket.

Layout is the one of Powertrain_L2 / INTERFACES.md: crankshaft axis X=0.22, Z=0.40 along Y; timing belt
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
PACKAGE = "EngineCooling"
SYSTEMS = c.PACKAGES[PACKAGE]          # ["Engine", "Cooling"]

# --- sources --------------------------------------------------------------------------------
ESTIMATE = "estimate"
RB = "https://www.renaultbook.ru/en/Logan/2/"
RB12 = RB + "power/petrol-1-2/"
RB_VALVES = RB12 + "regulirovka-zazora-v-klapanah"            # valve clearance order, grooved camshaft
RB_COVER = RB12 + "kryshka-koromysel-snyatie-i-ustanovka"     # rocker cover: 10 Nm, sealant, removal
RB_TIMING = RB12 + "supply-gazoraspredelitelnogo-mehanizma"   # belt, tension roller, mount 62 Nm
RB_HEAD_OFF = RB12 + "snyatie-golovki-bloka-cilindrov"
RB_HEAD_ON = RB12 + "ustanovka-golovki-bloka-cilindrov"       # 20 Nm + 230 deg, new bolts
RB_MFMOUNT = RB12 + "snyatie-i-ustanovka-mnogofunkcionalnoy-mount-dvigatelya"  # 50 Nm
RB_COMPR = RB12 + "proverka-kompressii"
RB_OIL = RB + "power/lubrication/sliv-i-zapravka-motornogo-masla"     # filler, dipstick, plug, filter 66 mm
RB_SUMP = RB + "power/lubrication/maslyanyy-poddon-dvigatelya"         # 10 Nm, sealant, flywheel cover 1 bolt
RB_OILP = RB + "power/lubrication/proverka-davleniya-motornogo-masla"  # 1.5 bar idle, 3.9 bar 3000 rpm
RB_COOL = RB + "power/cooling/obschie-svedeniya-o-sisteme-ohlazhdeniya"  # D4F circuit, items 1-11
RB_WCH = RB + "power/cooling/vodyanaya-camera-thermostat-i-truboprovody-sistemy-ohlazhdeniya"
RB_THERMO = RB + "power/cooling/snyatie-i-ustanovka-termostata"
RB_PUMP = RB + "power/cooling/vodyanoy-nasos"
RB_INLET = RB + "power/cooling/snyatie-i-ustanovka-vpusknogo-patrubka-vodyanogo-nasosa"
RB_RAD = RB + "power/cooling/radiator-sistemy-ohlazhdeniya"
RB_FILL = RB + "power/cooling/sliv-i-zapravka-sistemy-ohlazhdeniya"
RB_EXHMAN = RB + "power/exhaust/vypusknoy-kollektor-dvigatelya-d4f-1-2-l"   # oil vapour pipe (2)
RB_INTAKE = RB + "power/exhaust/vpusknoy-kollektor"
RB_KNOCK = RB + "power/fuel/datchik-detonacii"
RB_AIRBOX = RB + "power/exhaust/block-vozdushnogo-filtra-dvigatel-d4f-1-2-l"
RB_COIL = RB + "power/electrics/snyatie-i-ustanovka-katushki-zazhiganiya-dvigatelya-d4f-1-2-l"
RB_ENGINE = RB12 + "obschie-svedeniya-o-benzinovom-dvigatele-1-2-l"
TN = ("https://pdfcoffee.com/12-l-renault-d4f-i4-engine-manual-pdf-free.html (Renault Technical Note 6004A, "
      "D4D/D4F, 77 11 328 182, 07/2004)")
GH = ("https://github.com/vladbranianu/mechanical-presentations/pull/2 (Sandero 1.2 16V D4F: SOHC, forked roller "
      "rockers with adjusting screws, no hydraulic tappets; the belt drives the crankshaft, a camshaft with 2x "
      "more teeth, the water pump and tensioner)")
MR = "https://www.motorreviewer.com/engine.php?engine_id=47"
AD = "https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608"
NISSENS = "https://spareto.com/products/nissens-radiator-engine-cooling/637627"
OILF = ("https://carparts247.co.uk/hengst-filter-121648390.html (Hengst H97W12 for 1.2 16V: O 65 x 64 mm) + Mot. "
        "1330 wrench O 66 mm (renaultbook)")
CLIO_OILF = "https://cliosport.net/threads/oil-filter-location-1-2-16v.50915/ (Clio II D4F: filter at the rear of the block above the subframe / above the right driveshaft)"
POLOHA = "; exact position estimated"

# --- scene ------------------------------------------------------------------------------------
c.reset_scene()
cols = {n: c.collection(n) for n in SYSTEMS}
mats = {n: c.material(n) for n in SYSTEMS}
M_HOSE = c.material("Hose_rubber", (0.05, 0.05, 0.06, 1.0), roughness=0.8)
M_RUB = c.material("Rubber", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
M_MET = c.material("Metal", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
M_ALU = c.material("Aluminium", (0.72, 0.73, 0.75, 1.0), metallic=0.7, roughness=0.4)
M_STEEL = c.material("Steel_dark", (0.25, 0.25, 0.27, 1.0), metallic=0.8, roughness=0.4)
M_GASKET = c.material("Seal", (0.80, 0.55, 0.25, 1.0), metallic=0.3, roughness=0.5)
M_BELT = c.material("Belt", (0.03, 0.03, 0.03, 1.0), roughness=0.85)
M_YEL = c.material("Yellow_grip", (0.95, 0.80, 0.10, 1.0))
M_PLASTIC = c.material("Plastic_black", (0.08, 0.08, 0.09, 1.0), roughness=0.6)
M_TANK = c.material("Plastic_tank", (0.85, 0.85, 0.80, 0.85), roughness=0.4)
M_FILTER = c.material("Oil_filter_blue", (0.10, 0.25, 0.60, 1.0))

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
def put(obj, system, level, source, note, faults, mat):
    c.tag(obj, system, level, source, note, faults)
    obj.data.materials.clear()
    obj.data.materials.append(mat or mats[system])
    return obj


def part(name, system, build, mat=None, level=1, source=ESTIMATE, note="", faults="", smooth=False):
    bm = bmesh.new()
    build(bm)
    obj = c.mesh_from_bmesh(name, bm, cols[system])
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    return put(obj, system, level, source, note, faults, mat)


def box(name, system, lo, hi, **kw):
    return part(name, system, lambda bm: add_box(bm, lo, hi), **kw)


def cyl(name, system, centre, r, depth, direction, seg=24, **kw):
    kw.setdefault("smooth", True)
    return part(name, system, lambda bm: add_cyl(bm, centre, r, depth, direction, seg), **kw)


def hose(name, system, pts, r, mat=None, level=1, source=ESTIMATE, note="", faults=""):
    o = c.tube(name, pts, r, cols[system], mat or M_HOSE, smooth=True)
    c.tag(o, system, level, source, note, faults)
    return o


CLAMPS = []


def clamp(name, system, at, toward, r_hose, source=ESTIMATE, note="spring clamp (removed with Mot. 1448 pliers)"):
    """Spring hose clamp at a hose end: torus around the hose, oriented along the hose."""
    d = Vector(toward) - Vector(at)
    ctr = Vector(at) + d.normalized() * 0.012
    o = part(name, system, lambda bm: add_torus(bm, ctr, d, r_hose + 0.0025, 0.0022, 20, 6), mat=M_MET,
             level=1, source=source, note=note,
             faults="Slack or corroded clamp: a drop of coolant at the spigot, white crusts. Check: with the "
                     "engine warm, check the spigot is dry; pull the spring clamp off with pliers, never "
                     "overtighten a screw clamp.",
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
S = "Engine"

# --- cylinder block: cross-section (X,Z) extruded along Y; skirt below the crank axis ------------
BLOCK_PROFILE = [(0.118, 0.34), (0.322, 0.34), (0.326, 0.40), (0.322, 0.47), (0.318, DECK_Z),
                 (0.122, DECK_Z), (0.118, 0.47), (0.114, 0.40)]
part("Cylinder_block", S, lambda bm: add_prism(bm, BLOCK_PROFILE, BLOCK_Y[0], BLOCK_Y[1]), level=1,
     source=f"{MR} (cast-iron block); {AD} (bore 69, stroke 76.8); {TN} (block flatness max 0.03 mm); outline "
            "estimated",
     note="cast-iron D4F block, 4 cylinders in line, transverse; cylinder 1 at the flywheel end (+Y). Engine "
          "label under the intake manifold. On the block at the rear: oil filter bracket (the filter side also "
          "carries the head gasket position mark, TN). At the timing end: oil pump housing with the timing mark "
          "and the water pump behind the belt.",
     faults="Failed head gasket (between block and head): coolant loss with no trace, white sweet-smelling "
             "smoke, beige \"mayonnaise\" oil under the cap, bubbles in the expansion tank. Oil consumption \"by "
             "the litre\" is more likely piston rings and valve stem seals (blue smoke after starting and on "
             "lifting off) or a blocked crankcase breather. Check: compression test (renaultbook: remove the "
             "plugs, disable injection with diagnostic VP036, full throttle), CO2 test in the expansion tank.")

for i, y in enumerate(CYL_Y, 1):
    cyl(f"Cylinder_bore_{i}", S, (CX, y, 0.53), BORE / 2, 0.12, "Z", mat=M_MET, level=2,
        source=f"bore 69 mm: {AD}; {TN} (D4F bore classes A/B 68.976/68.989 mm); cylinder spacing estimated",
        note=f"bore of cylinder {i} (hidden in the block); cylinder 1 at the flywheel end ({TN}, 10A-12); firing "
             "order 1-3-4-2",
        faults="Worn piston rings or scored cylinder: oil consumption, blue smoke, low compression. Check: "
                "compression dry and then with a teaspoon of oil in the cylinder - if it rises, it is the rings.")
    cyl(f"Piston_{i}", S, (CX, y, 0.545), BORE / 2 - 0.0002, 0.045, "Z", mat=M_ALU, level=2,
        source=f"diameter from the 69 mm bore ({AD}, {TN}); piston height and position estimated (at mid-stroke)",
        note=f"piston of cylinder {i} with three rings (2 compression, 1 oil control) - position at mid-stroke, as "
             "set when fitting the head (renaultbook: pistons to mid-stroke so they do not hit the valves)",
        faults="Gummed oil control rings (short trips, LPG, extended oil changes): oil gets into the combustion "
                "chamber = oil burning, oily spark plug on that cylinder. Check: wet/dry compression, borescope "
                "through the plug hole (carbon on the piston crown, scoring).")
cyl("Crankshaft", S, (CX, (BLOCK_Y[0] - 0.012 + BLOCK_Y[1]) / 2, CZ), 0.022, BLOCK_Y[1] - BLOCK_Y[0] + 0.012, "Y",
    mat=M_STEEL, level=2, source=f"{TN} (main journals O 44 mm, big-end journals 40 mm; caps 20 Nm + 76 deg)",
    note="crankshaft (main journals O 44 mm); front end carries the timing sprocket and pulley, rear end the "
         "flywheel",
    faults="Worn bearings: knocking from below, low oil pressure (renaultbook: 1.5 bar at idle, min. 3.9 bar at "
            "3000 rpm).")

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


part("Head_gasket", S, build_gasket, mat=M_GASKET, level=3,
     source=f"{TN} (thickness 0.49 +- 0.04 mm, 2 locating dowels in the block, always new); {RB_HEAD_ON} (cleaning "
            "the faces)",
     note="head gasket (multi-layer metal), thickness 0.49 mm; fits on 2 locating dowels in the block, position "
          "mark on the oil filter side (TN). When fitting: clean the faces only chemically and with a "
          "wooden/plastic spatula, do not scratch the aluminium; pistons to mid-stroke; new head bolts.",
     faults="Blown gasket: (a) between a cylinder and a water passage - bubbles in the expansion tank, pressure "
             "in the cooling system, coolant loss, white smoke; (b) between cylinders - two adjacent cylinders "
             "have low compression, misfire; (c) into an oil passage - beige oil. More common on LPG and with "
             "overheating (low coolant, stuck thermostat). Check: compression (two adjacent cylinders low), CO2 "
             "test on the tank vapours, look for oil in the coolant and coolant in the oil.")

# --- cylinder head (aluminium), 99 mm high ------------------------------------------------------
HEAD_PROFILE = [(0.122, HEAD_Z0), (0.318, HEAD_Z0), (0.320, HEAD_Z0 + 0.06), (0.316, HEAD_TOP),
                (0.124, HEAD_TOP), (0.120, HEAD_Z0 + 0.06)]
part("Cylinder_head", S, lambda bm: add_prism(bm, HEAD_PROFILE, HEAD_Y[0], HEAD_Y[1]), mat=M_ALU, level=3,
     source=f"{TN} (head height 99 +- 0.05 mm, max. warp 0.05 mm, 10 bolts); {MR}; {GH}",
     note="aluminium 16V head, one camshaft (SOHC), forked roller rockers with adjusting screws; NO hydraulic "
          "tappets and no shims - clearance is set with the screw and nut on the rocker. Intake at the front, "
          "exhaust at the rear, spark plugs in the middle. Removal (renaultbook): battery negative, rocker cover, "
          "lambda and coolant temperature connectors, hoses from the water chamber, exhaust flange, 10 head "
          "bolts.",
     faults="Head warped after overheating (more than 0.05 mm): blown gasket, coolant loss. Worn valve seats on "
             "LPG: valve clearance shrinks to zero, the valve does not seat and burns = low compression, misfire "
             "mainly when cold and on LPG. Hardened valve stem seals: blue smoke after starting and on engine "
             "braking = oil burning.")

HEAD_BOLT_Y = [YC + PITCH * k for k in (1.93, 1.0, 0.0, -1.0, -1.93)]
for n, (x, y) in enumerate([(xx, yy) for yy in HEAD_BOLT_Y for xx in (0.143, 0.297)], 1):
    part(f"Bolt_head_{n:02d}", S,
         lambda bm, x=x, y=y: (add_cyl(bm, (x, y, HEAD_TOP + 0.0015), 0.0085, 0.003, "Z", 20),
                               add_cyl(bm, (x, y, HEAD_TOP + 0.0085), 0.0065, 0.011, "Z", 12),
                               add_cyl(bm, (x, y, HEAD_TOP - 0.06), 0.0045, 0.12, "Z", 10)),
         mat=M_STEEL, level=2,
         source=f"{TN} (10 bolts; 20 Nm, slacken, 20 Nm + 230 +- 6 deg; always new, do not oil); {RB_HEAD_ON}; "
                "positions estimated (5 on each side, between the cylinders)",
         note="head bolt (always new, do not oil, clean oil out of the hole). Tightening: all 20 Nm in sequence, "
              "then one by one slacken and again 20 Nm + 230 +- 6 deg with an angle gauge; do not retighten "
              "afterwards.",
         faults="A reused (stretched) bolt or oil in the hole: the head is not clamped down, the gasket blows.")

# --- valve gear (under the rocker cover) ----------------------------------------------------------
VALVE_SRC = (f"{GH}; {TN} (cold clearance: intake 0.10 +- 0.05, exhaust 0.15 +- 0.05 mm (10A); elsewhere 0.05-0.15 "
             f"/ 0.10-0.20 mm; adjusting screw nut 10 Nm); {RB_VALVES} (adjustment order); layout estimated")
VALVE_NOTE = ("Cold adjustment (renaultbook): TDC pin Mot. 1054 into the flywheel = cylinder 1 at TDC, angle "
              "gauge to zero, then turn the crankshaft clockwise (from the timing side): +20 deg -> exhaust E1 "
              "and E3; +240 deg -> intake A1 and A3; +120 deg -> exhaust E2 and E4; +240 deg -> intake A2 and A4. "
              "Feeler gauge between screw and valve stem, slacken the nut, set with the screw, hold the screw and "
              "tighten the nut 10 Nm, recheck. Values: TN 6004A intake 0.10 +- 0.05 and exhaust 0.15 +- 0.05 mm; "
              "renaultbook distinguishes a camshaft with and without a groove (different values) - before "
              "adjusting, verify the groove (I) on the camshaft and the value in the workshop manual.")
cam_lobes = []


def build_camshaft(bm):
    add_cyl(bm, (CAM_X, (HEAD_Y[0] - 0.012 + HEAD_Y[1]) / 2, CAM_Z), 0.012, HEAD_Y[1] - HEAD_Y[0] + 0.012, "Y", 20)
    for i, y in enumerate(CYL_Y):
        for k, dy in enumerate((0.0, 0.03)):          # inlet lobe under the inlet rocker roller, exhaust beside
            a = math.radians(90 * i + 45 * k)
            off = Vector((math.cos(a), 0, math.sin(a))) * 0.004
            add_cyl(bm, Vector((CAM_X, y + dy, CAM_Z)) + off, 0.016, 0.010, "Y", 20)


part("Camshaft", S, build_camshaft, mat=M_STEEL, level=1, smooth=True,
     source=f"{GH} (1 camshaft, 16 valves, forked rockers: 8 cams); {TN} (end float 0.08-0.178 mm; bearing caps 5 "
            f"and 9 Nm); {RB_VALVES} (version with groove (I)); position estimated",
     note="camshaft: 8 cams (1 intake + 1 exhaust per cylinder, each pushes a forked rocker on 2 valves); mark on "
          "the cam pulley against the mark on the rocker cover (renaultbook). The groove (I) on the camshaft "
          "identifies the version and thus the clearance value.",
     faults="Worn cams (low oil, old lubricant): ticking, less power. Check: under the cover look for worn-down "
             "cams and sludgy oil deposits.")
for name, x in (("Shaft_rocker_intake", 0.255), ("Shaft_rocker_exhaust", 0.155)):
    cyl(name, S, (x, (HEAD_Y[0] + HEAD_Y[1]) / 2, HEAD_TOP + 0.024), 0.0075, HEAD_Y[1] - HEAD_Y[0] - 0.01, "Y",
        mat=M_STEEL, level=1, source=f"{TN} ('rampes de culbuteurs' are bolted on); {GH}; position estimated",
        note="rocker shaft (rail) bolted to the head", faults="Worn rocker bush: valve ticking.")

INL_X, EXH_X = 0.300, 0.140             # valve-tip rows (inlet front, exhaust rear)
VZ = HEAD_TOP + 0.016                   # valve tip height
for i, y in enumerate(CYL_Y, 1):
    def inlet_rocker(bm, y=y):
        for s_ in (-1, 1):              # two side plates straddle the plug well (forked rocker)
            add_box(bm, (CAM_X - 0.006, y + s_ * 0.0205 - 0.0025, HEAD_TOP + 0.017),
                    (INL_X + 0.006, y + s_ * 0.0205 + 0.0025, HEAD_TOP + 0.031))
        add_cyl(bm, (CAM_X, y, HEAD_TOP + 0.020), 0.0055, 0.036, "Y", 16)        # roller + axle
        add_cyl(bm, (0.255, y, HEAD_TOP + 0.024), 0.0105, 0.04, "Y", 16)         # pivot boss
    part(f"Rocker_intake_{i}", S, inlet_rocker, mat=M_MET, level=1, source=VALVE_SRC,
         note=f"forked intake rocker of cylinder {i}: roller on the cam, fork with 2 adjusting screws over 2 "
              "intake valves, both arms pass round the spark plug well. " + VALVE_NOTE,
         faults="Large clearance: ticking (noisy, but not immediately harmful). Small or zero clearance (seats "
                 "recede on LPG): valve does not seat, burns, low compression, misfire. Measure with a feeler "
                 "gauge when cold.")

    def exhaust_rocker(bm, y=y):
        add_box(bm, (CAM_X - 0.006, y + 0.026, HEAD_TOP + 0.017), (0.160, y + 0.034, HEAD_TOP + 0.031))
        add_box(bm, (EXH_X - 0.006, y - 0.0215, HEAD_TOP + 0.022), (0.160, y + 0.034, HEAD_TOP + 0.031))
        add_cyl(bm, (CAM_X, y + 0.03, HEAD_TOP + 0.020), 0.0055, 0.010, "Y", 16)
        add_cyl(bm, (0.155, y + 0.03, HEAD_TOP + 0.024), 0.0105, 0.012, "Y", 16)
    part(f"Rocker_exhaust_{i}", S, exhaust_rocker, mat=M_MET, level=1, source=VALVE_SRC,
         note=f"forked exhaust rocker of cylinder {i}: roller on the cam, fork with 2 adjusting screws over 2 "
              "exhaust valves. " + VALVE_NOTE,
         faults="The exhaust valves are the most thermally stressed on LPG: reduced clearance = burnt valve, "
                 "cylinder with no compression.")
    for kind, x in (("intake", INL_X), ("exhaust", EXH_X)):
        def screws(bm, x=x, y=y):
            for s_ in (-1, 1):
                add_cyl(bm, (x, y + s_ * 0.017, VZ + 0.012), 0.003, 0.024, "Z", 10)        # screw
                add_hex(bm, (x, y + s_ * 0.017, HEAD_TOP + 0.034), 0.010, 0.005, "Z")      # lock nut
        part(f"Adjusting_bolts_{kind}_{i}", S, screws, mat=M_STEEL, level=1, source=VALVE_SRC,
             note=f"2 adjusting screws with lock nut (10 Nm) over the {kind} valves of cylinder {i}; a feeler "
                  "gauge goes between the screw and valve stem. " + VALVE_NOTE,
             faults="Loose lock nut: clearance drifts, ticking or a valve not seating.")

        def valves(bm, x=x, y=y):
            for s_ in (-1, 1):
                add_cyl(bm, (x, y + s_ * 0.017, HEAD_TOP - 0.045), 0.0028, 0.122, "Z", 10)         # stem
                add_cyl(bm, (x, y + s_ * 0.017, HEAD_Z0 + 0.003), 0.0135, 0.004, "Z", 20)          # head
                add_lathe(bm, [(0.0095, -0.02), (0.0095, 0.0)], (x, y + s_ * 0.017, HEAD_TOP + 0.004), "Z", 14)
        part(f"Valves_{kind}_{i}", S, valves, mat=M_MET, level=1, smooth=True,
             source=f"{GH} (4 valves per cylinder); {TN} (stem seals always new)",
             note=f"2 {kind} valves of cylinder {i} with spring, cup and stem seal",
             faults="Hardened stem seals: oil runs down the stem into the cylinder = blue smoke after starting "
                     "and on engine braking, oily spark plug. Repair: replace the stem seals (the head can stay "
                     "on the engine with compressed air in the cylinder) or at a garage.")

# --- rocker cover: aluminium shell with gasket and bolts ---------------------------------------
COVER_Y = (HEAD_Y[0] + 0.005, HEAD_Y[1] - 0.005)
COVER_PROFILE = [(0.13, HEAD_TOP + 0.0015), (0.31, HEAD_TOP + 0.0015), (0.31, 0.718), (0.29, COVER_TOP),
                 (0.15, COVER_TOP), (0.13, 0.718)]


def build_cover(bm):
    add_prism(bm, COVER_PROFILE, COVER_Y[0], COVER_Y[1])
    bottom = [f for f in bm.faces if f.normal.z < -0.9]
    bmesh.ops.delete(bm, geom=bottom, context="FACES_ONLY")


cover = part("Rocker_cover", S, build_cover, mat=M_ALU, level=2,
             source=f"{RB_COVER} (10 Nm in sequence, silicone on camshaft bearings No. 1 and 5 and round the 4 "
                    f"rear holes, new gasket); {TN} (12 Nm); {RB_AIRBOX} (the filter box is prised off it); "
                    f"{RB_TIMING} (camshaft mark on the cover); shape estimated",
             note="aluminium rocker cover (head cover); the air filter box sits on it, the intake manifold is "
                  "also bolted to it (8 Nm). Removal for clearance adjustment: battery negative, filter box, "
                  "intake manifold, coil, leads from the cover, screws. Refitting: new gasket, silicone on "
                  "camshaft bearings 1 and 5 and round the 4 rear holes, tighten in sequence to 10 Nm (TN gives "
                  "12 Nm). Do not scratch the aluminium faces.",
             faults="Weeping cover gasket: oil runs into the plug wells, HT lead terminals in oil = spark "
                     "tracking, jerking, worse in damp weather; oil on the exhaust manifold = smell and smoke "
                     "from under the bonnet. Check: after removing the filter box pull out the terminals and see "
                     "whether they are oily; go round the cover joint.")
sol = cover.modifiers.new("Shell", "SOLIDIFY")
sol.thickness = 0.004
sol.offset = -1.0


def build_cover_gasket(bm):
    x0, x1, y0, y1, w = 0.13, 0.31, COVER_Y[0], COVER_Y[1], 0.005
    add_box(bm, (x0, y0, HEAD_TOP), (x1, y0 + w, HEAD_TOP + 0.0015))
    add_box(bm, (x0, y1 - w, HEAD_TOP), (x1, y1, HEAD_TOP + 0.0015))
    add_box(bm, (x0, y0, HEAD_TOP), (x0 + w, y1, HEAD_TOP + 0.0015))
    add_box(bm, (x1 - w, y0, HEAD_TOP), (x1, y1, HEAD_TOP + 0.0015))


part("Seal_rocker_cover", S, build_cover_gasket, mat=M_RUB, level=2, source=RB_COVER,
     note="rubber rocker cover gasket (always new) + silicone in the corners at the camshaft bearings",
     faults="Hardened gasket: oil in the plug wells and on the manifold (see Rocker_cover).")


def build_cover_bolts(bm):
    ys = [COVER_Y[0] + 0.012 + k * (COVER_Y[1] - COVER_Y[0] - 0.024) / 4 for k in range(5)]
    for y in ys:
        for x in (0.137, 0.303):
            add_hex(bm, (x, y, 0.7275), 0.010, 0.006, "Z")


part("Bolts_rocker_cover", S, build_cover_bolts, mat=M_STEEL, level=1,
     source=f"{RB_COVER} (10 Nm, order per the figure); number and positions estimated",
     note="rocker cover screws round the perimeter (number 10 estimated); tighten in sequence from the centre, 10 "
          "Nm")
# --- spark plug wells: 30 mm bores from the cover top down to the plug seat (Z 0.625, 115 mm) ------
PLUG_SEAT_Z = 0.625                      # agreed with IgnitionElectrics_L3 (NGK LZKAR7B, reach 26.5 mm)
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
    cutter = c.mesh_from_bmesh("_rezac_studni", bm, cols["Engine"])
    for m in list(obj.modifiers):
        apply_mod(obj, m)
    b = obj.modifiers.new("Wells", "BOOLEAN")
    b.operation = "DIFFERENCE"
    b.solver = "EXACT"
    b.object = cutter
    apply_mod(obj, b)
    bpy.data.objects.remove(cutter)


cut_wells(bpy.data.objects["Cylinder_head"])
cut_wells(cover)
for i, y in enumerate(CYL_Y, 1):
    part(f"Spark_plug_well_{i}", S, lambda bm, y=y: (
        add_lathe(bm, [(WELL_R, PLUG_SEAT_Z), (WELL_R + 0.0025, PLUG_SEAT_Z), (WELL_R + 0.0025, COVER_TOP - 0.006),
                       (WELL_R + 0.004, COVER_TOP - 0.006), (WELL_R + 0.004, COVER_TOP + 0.002),
                       (WELL_R, COVER_TOP + 0.002)], (CX, y, 0.0), "Z", 32, closed=True),
        add_lathe(bm, [(0.006, PLUG_SEAT_Z - 0.0015), (WELL_R, PLUG_SEAT_Z - 0.0015), (WELL_R, PLUG_SEAT_Z),
                       (0.006, PLUG_SEAT_Z)], (CX, y, 0.0), "Z", 32, closed=True)),
        mat=M_ALU, level=2, smooth=True,
        source=f"{RB_COIL}; depth 115 mm and O 30 mm harmonised with IgnitionElectrics_L3 (NGK LZKAR7B plug, "
               "thread 26.5 mm, seat Z 0.625); wall and seal ring at the top estimated",
        note=f"spark plug well of cylinder {i}: O 30 mm bore through the rocker cover and head, 115 mm deep to the "
             "plug seat; at the top a seal ring in the rocker cover (cylinder 1 at the flywheel end)",
        faults="Water or oil in the well: misfire of that cylinder, engine warning lamp, typically after rain, a "
                "car wash, driving through snow. Check: pull the terminal, shine a light into the well, dry with "
                "compressed air; oil in the well = replace the rocker cover gasket (the well rings are part of "
                "it).")

# --- crankcase ventilation (oil vapour) ----------------------------------------------------------
box("Separator_oil", S, (0.150, 0.045, COVER_TOP), (0.195, 0.083, COVER_TOP + 0.012), mat=M_PLASTIC, level=1,
    source=f"{RB_COIL} (breather hose by the coil); "
           "https://www.autopartspro.co.uk/carparts-online/crankcase-breather/renault-logan/logan-i-ls (Logan I: "
           "hose 'from the head cover to the oil separator'); shape and position estimated",
    note="oil vapour separator on the rocker cover; a hose runs from it to the air filter box",
    faults="Clogged separator (sludge, in winter ice from condensate on short trips): pressure in the crankcase "
            "pushes oil past the seals and carries oil mist into the intake = oil consumption, oily filter "
            "element and throttle body. Check: after stopping the engine / with it running remove the oil cap - a "
            "strong stream of vapour = pressure (blow-by, rings).")
hose_with_clamps("Breather_crankcase", S, [(0.172, 0.064, COVER_TOP + 0.012), (0.20, 0.068, 0.763),
                                                  (0.25, 0.066, 0.768)], 0.008, level=2,
                 clamp_names=("Clamp_breather_separator", None),
                 source=f"{RB_COIL} (crankcase breather hose, moved aside when removing the coil); {RB_AIRBOX}",
                 note="oil vapour hose from the separator on the cover to the air filter box (before the "
                      "throttle)" + POLOHA,
                 faults="Blocked or cracked hose: pressure in the crankcase pushes oil out and into the intake "
                         "(oil consumption, oily filter), a cracked hose = unmetered air, fluctuating revs. "
                         "Check: hose supple, without cracks, free of sludge and ice inside (can freeze in "
                         "frost). The hose lies across the HT lead of cylinder 1 (which is why it is moved aside "
                         "when removing the coil, renaultbook): oil mist or chafing on the lead = spark tracking "
                         "on cylinder 1; also check the lead under the hose.")
cyl("Breather_neck_block", S, (0.111, 0.096, 0.50), 0.010, 0.016, "X", mat=M_MET, level=1,
    source=f"{RB_EXHMAN} (when removing the exhaust manifold the 'oil vapour breather pipe (2)' is disconnected); "
           "position estimated",
    note="crankcase breather spigot on the rear side of the block (by the exhaust manifold)")
hose_with_clamps("Hose_breather_block", S, [(0.103, 0.096, 0.50), (0.095, 0.097, 0.58), (0.110, 0.097, 0.660),
                                              (0.133, 0.083, 0.690)], 0.0075, level=2,  # under the rear engine harness
                 clamp_names=("Clamp_breather_block", "Clamp_breather_cover"),
                 source=f"{RB_EXHMAN} (oil vapour pipe (2) is disconnected when removing the manifold); route "
                        "estimated",
                 note="oil vapour pipe from the crankcase (rear side of the block) up behind the exhaust manifold "
                      "into the rocker cover / separator; disconnected when removing the manifold (renaultbook)",
                 faults="Next to the hot manifold: hardens and cracks = unmetered air, oil mist on the manifold "
                         "(smell of burnt oil). Blocked with sludge: pressure in the engine, oil escapes past the "
                         "seals and goes into the intake.")

# --- oil filler, dipstick ------------------------------------------------------------------------
hose("Oil_filler_neck", S, [(0.300, -0.198, 0.722), (0.330, -0.228, 0.745), (0.345, -0.250, 0.772)], 0.016,
     mat=M_PLASTIC, level=1,
     source=f"{RB_INTAKE} (filler neck held by a screw, removed with the intake manifold); {RB_OIL} (cap (1)); "
            "position at the timing end outside the filter box estimated",
     note="oil filler neck from the rocker cover forward and up at the timing end (outside the filter box), held "
          "by a screw. Top up in small amounts, then wait 10 min and measure (renaultbook); do not exceed MAX.",
     faults="Missing cap or seal: oil sprays over the engine, unmetered air, fluctuating revs. Beige froth under "
             "the cap: in winter condensate from short trips, persistently = suspect head gasket.")
cyl("Cap_oil_filler_neck", S, (0.345, -0.252, 0.784), 0.022, 0.022, "Z", mat=M_YEL, level=1,
    source=RB_OIL, note="oil filler cap (1) - yellow/black, quarter turn",
    faults="Cracked cap seal: oil mist around it, unmetered air.")
DIP = [(0.316, -0.185, 0.40), (0.321, -0.185, 0.55), (0.37, -0.186, 0.655), (0.40, -0.188, 0.70),
       (0.44, -0.19, 0.735)]   # tube along the block face, inboard of the alternator
hose("Dipstick_oil", S, DIP, 0.005, mat=M_MET, level=2,
     source=f"{RB_KNOCK} (dipstick at the front, the knock sensor is reached past it); {RB_INTAKE} (clipped to the "
            f"intake manifold); {RB_OIL} (dipstick (2))" + POLOHA,
     note="dipstick guide tube at the front from the block upwards, clipped to the intake manifold. Measuring: "
          "car level, engine cold or 10 min after switching off; between MIN and MAX is about 1 l.",
     faults="Check the oil at every refuelling: the car burns it (D4F normally up to 0.5 l / 10 000 km). Oil "
             "below MIN: do not start, top up. Cracked tube O-rings: unmetered air from the crankcase.")
cyl("Dipstick_oil_grip", S, (0.45, -0.19, 0.743), 0.014, 0.02, "Z", mat=M_YEL, level=1, source=RB_OIL,
    note="yellow dipstick handle (2) at the front ahead of the filter box")

# --- oil sump, drain plug, flywheel cover --------------------------------------------------------
SUMP_PROFILE = [(0.135, 0.34), (0.31, 0.34), (0.305, 0.30), (0.29, 0.265), (0.17, 0.262), (0.14, 0.29)]
part("Oil_sump", S, lambda bm: add_prism(bm, SUMP_PROFILE, BLOCK_Y[0] + 0.012, BLOCK_Y[1] - 0.016),
     mat=M_ALU, level=1,
     source=f"{RB_SUMP} (bolts 10 Nm in sequence, silicone sealant, cut off with knife Mot. 1716; before removal "
            "the flywheel cover on 1 screw); shape estimated",
     note="oil sump (aluminium) sealed with silicone; below it the engine undershield (removed for an oil and "
          "filter change). Refitting: clean the faces, sealant as specified, bolts 10 Nm in sequence.",
     faults="Oil leak at the sump (old sealant) or at the drain plug: drips under the car, oil on the "
             "undershield. Dented sump (impact): the oil pickup may draw air = pressure warning lamp.")
part("Drain_bolt", S, lambda bm: (add_cyl(bm, (CX + 0.03, -0.06, 0.258), 0.009, 0.010, "Z", 20),
                                      add_box(bm, (CX + 0.026, -0.064, 0.248), (CX + 0.034, -0.056, 0.253)),
                                      add_cyl(bm, (CX + 0.03, -0.06, 0.2615), 0.011, 0.0015, "Z", 20)),
     mat=M_MET, level=1,
     source=f"{RB_OIL} (special wrench, new seal with the groove facing the plug); {TN} (20 Nm)" + POLOHA,
     note="oil drain plug in the sump floor: Renault 8 mm square (special key), always a new seal ring with the "
          "groove towards the plug, tighten to 20 Nm",
     faults="Old seal ring or stripped thread in the aluminium sump: dripping oil. Check: plug dry after a "
             "drive.")
box("Cover_flywheel_lower", S, (0.15, 0.09, 0.244), (0.29, 0.123, 0.249), mat=M_STEEL, level=1,
    source=f"{RB_SUMP} (flywheel cover on 1 screw is removed before the sump)" + POLOHA,
    note="lower sheet-metal flywheel cover (1 screw) between the sump and the clutch bell housing")

# --- oil filter (rear of the block, under the exhaust side) --------------------------------------
OF_Y, OF_Z = -0.155, 0.43
part("Bracket_oil_filter", S, lambda bm: (add_box(bm, (0.105, OF_Y - 0.035, OF_Z - 0.035), (0.118, OF_Y + 0.035, OF_Z + 0.035)),
                                               add_cyl(bm, (0.100, OF_Y, OF_Z), 0.012, 0.012, "X", 12)),
     mat=M_MET, level=1, source=f"{TN} (filter adapter 15 Nm); {CLIO_OILF}" + POLOHA,
     note="machined seating face and threaded filter adapter (15 Nm) on the rear side of the block",
     faults="An old seal ring stuck to the block with the new one over it: the filter then leaks (renaultbook "
             "warns).")
cyl("Oil_filter", S, (0.105 - 0.032, OF_Y, OF_Z), 0.0325, 0.064, "X", mat=M_FILTER, level=2,
    source=f"{OILF}; {RB_OIL} (wrench Mot. 1330 O 66 mm); position: {CLIO_OILF}; renaultbook: oil pressure is "
           "measured after removing the heat shield (exhaust side)",
    note="oil filter (O 65 x 64 mm) at the rear of the block under the exhaust side, above the right driveshaft; "
         "access from below after removing the engine undershield (renaultbook: lift, O 66 mm wrench Mot. 1330). "
         "New filter: oil the seal, hand-tighten until it seats, then tighten (TN: 10 Nm, recyclable element 20 "
         "Nm). Change at every oil change. SIDE (rear) derived from Clio II D4F and from the heat shield - verify "
         "on the car.",
     faults="Clogged filter (extended changes, oil diluted with fuel from LPG/petrol): the bypass valve lets "
             "unfiltered oil through, wear. Leaking after replacement (double seal): rapid oil loss = pressure "
             "warning lamp!")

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
part("Timing_belt", S, lambda bm: build_belt(bm, BELT_CIRCLES, BELT_Y, 0.018, 0.003), mat=M_BELT, level=1,
     source=f"{GH} (the belt drives the crankshaft, camshaft, water pump and tensioner); {RB_TIMING} (procedure); "
            f"{TN}; width and length estimated",
     note="toothed timing belt: crank sprocket -> (at the front) cam pulley -> tensioner roller (from outside) -> "
          "water pump -> crank sprocket. Replacement (renaultbook): right front wheel, arch liner, engine "
          "undershield, torque rod, support the engine with Mot. 1367-02, right mount, auxiliary belts, crank "
          "pulley (hold the flywheel), covers; TDC pin Mot. 1054 into the flywheel; marks crank sprocket / oil "
          "pump housing and cam pulley / rocker cover; always a new belt, roller and pulley bolt. Replace the "
          "water pump together with the belt.",
     faults="Jumped tooth: engine does not run, or stalls and has no power, unusual noise; snapped: bent valves "
             "(interference engine) - the car stops at once. Oil or coolant from the pump on the belt shortens "
             "its life. Check: date and km of the last replacement in the service book (earlier with LPG); after "
             "removing the upper cover look for cracks on the back, frayed edges, damp from the pump.")
cyl("Timing_gear_crank", S, (CX, BELT_Y, CZ), CRANK_R, 0.022, "Y", mat=M_STEEL, level=1,
    source=f"{RB_TIMING} (mark (8) against mark (9) on the oil pump housing); {GH}; diameter estimated",
    note="crankshaft sprocket; its mark must lie against the mark on the oil pump housing")
cyl("Pulley_cam", S, (CAM_X, BELT_Y, CAM_Z), CAM_R, 0.022, "Y", mat=M_STEEL, level=1,
    source=f"{GH} (2x more teeth than the crank sprocket); {RB_TIMING} (mark (10) against (11) on the rocker "
           f"cover); {TN} (cam pulley bolt 30 Nm + 45 deg, always new)",
    note="toothed cam pulley (2x larger than the crank sprocket); mark against the mark on the rocker cover; bolt "
         "30 Nm + 45 deg (new)")


def build_tensioner(bm):
    add_cyl(bm, (TR_C[0], BELT_Y, TR_C[1]), TR_R, 0.020, "Y", 24)
    add_hex(bm, (TR_C[0] + 0.004, BELT_Y - 0.013, TR_C[1]), 0.013, 0.006, "Y")          # nut 24 Nm
    add_box(bm, (TR_C[0] - 0.003, BELT_Y - 0.012, TR_C[1] + 0.010), (TR_C[0] + 0.003, BELT_Y - 0.010, TR_C[1] + 0.022))


part("Tensioner_pulley_timing", S, build_tensioner, mat=M_MET, level=2, smooth=True,
     source=f"{RB_TIMING} (eccentric tensioner roller, 6 mm Allen key, nut 24 Nm, pointer into the window, must "
            f"not touch the head at point (15)); {TN} (roller - head edge gap about 5 mm; nut 24 Nm, stud 10 Nm); "
            "the sources give no idler roller",
     note="eccentric timing tensioner roller (the only roller, there is no idler). Tensioning: with a 6 mm Allen "
          "key anticlockwise until the pointer is at the mark, nut 24 Nm, 6 turns of the crankshaft clockwise, "
          "TDC pin back in, slacken the nut max. 1 turn, pointer to the middle of the window, 24 Nm. The roller "
          "must not touch the head (gap about 5 mm).",
     faults="Worn roller bearing: droning or whining from the timing drive that rises with revs; a seized roller "
             "destroys the belt. Always replace with the belt.")
box("Body_oil_pump", S, (CX - 0.075, BLOCK_Y[0] - 0.008, 0.335), (CX + 0.075, BLOCK_Y[0], 0.462),
    mat=M_ALU, level=1,
    source=f"{TN} (pump cannot be repaired, bolts 9 Nm; mark for the crank sprocket); {RB_TIMING} (mark (9))" + POLOHA,
    note="oil pump housing on the timing end of the block, driven directly by the crankshaft; carries the fixed "
         "mark for setting the timing and the crankshaft seal",
    faults="Leaking crankshaft oil seal at the timing end: oil on the belt = the belt disintegrates. Check: oil "
            "mist under the lower timing cover.")


def build_timing_upper(bm):
    pts = rounded_rect(0.07, 0.262, 0.46, 0.758, 0.03)
    add_prism(bm, pts, BLOCK_Y[0] - 0.040, BLOCK_Y[0] - 0.001)


def build_timing_lower(bm):
    pts = rounded_rect(0.175, 0.268, 0.355, 0.46, 0.02)
    add_prism(bm, pts, BLOCK_Y[0] - 0.040, BLOCK_Y[0] - 0.001)


part("Cover_timing", S, build_timing_upper, mat=M_PLASTIC, level=2,
     source=f"{RB_TIMING} (covers (1) and (2); upper bolts 33 Nm in sequence, intermediate cover 10 Nm); {TN}; "
            "shape estimated",
     note="upper timing belt cover (plastic/sheet metal) by the right wheel arch; under it the cam pulley, "
          "tensioner roller and water pump. Bolts 33 Nm in sequence.",
     faults="Cracked or missing cover: snow, water and grit get into the belt - the belt jumps or snaps.")
part("Cover_timing_lower", S, build_timing_lower, mat=M_PLASTIC, level=1, source=f"{RB_TIMING}; {TN} (10 Nm); shape "
                                                                               "estimated",
     note="lower (intermediate) timing cover round the crank sprocket; behind the auxiliary pulley")
cyl("Pulley_crankshaft", S, (CX, BLOCK_Y[0] - 0.05, CZ), 0.06, 0.02, "Y", mat=M_MET, level=2,
    source=f"{RB_TIMING} (bolt 40 Nm + 150 +- 6 deg, always new; hold the flywheel when slackening); {TN} (40 Nm + "
           "70 deg on the older version)",
    note="crankshaft pulley for the auxiliary belt; bolt always new, 40 Nm + 150 deg (Logan 2)",
    faults="Delaminated damper rubber: noise, vibration, auxiliary belt wobbles.")
cyl("Flywheel", S, (CX, 0.115, CZ), 0.14, 0.02, "Y", mat=M_MET, level=2,
    source=f"{TN} (bolts 18 Nm + 110 deg); {RB_VALVES} (hole for TDC pin Mot. 1054 in the flywheel)",
    note="flywheel in the clutch bell housing; its teeth are read by the crank speed sensor (TDC); hole for TDC "
         "pin Mot. 1054 when adjusting valves and timing",
    faults="Damaged teeth or magnetised swarf at the sensor: faulty speed signal, stalling.")
cyl("Plug_hole_pin_TDC", S, (0.115, 0.085, 0.32), 0.008, 0.012, "X", mat=M_STEEL, level=1,
    source=f"{RB_VALVES} (TDC pin Mot. 1054 into the hole in the flywheel); {RB_TIMING}; plug position estimated",
    note="plug of the TDC pin hole (Mot. 1054) on the rear side of the block by the flywheel; the pin drops into "
         "the hole in the flywheel = cylinder 1 at top dead centre. Needed for both valve clearance and timing "
         "adjustment.")
# crank pulley, alternator pulley and PS pump pulley (centres from IgnitionElectrics_L3 / FrontAxle_L3)
ACC_CIRCLES = [(CX, CZ, 0.0605), (0.395, 0.420, 0.0285), (0.390, 0.565, 0.0585)]
part("Accessory_belt", S, lambda bm: build_belt(bm, ACC_CIRCLES, -0.270, 0.018, 0.004), mat=M_BELT, level=1,
     source=f"{TN} (tension: alternator 260 +- 5 Hz, power steering pump / air conditioning 210 +- 5 Hz); pulleys "
            "per IgnitionElectrics_L3 and FrontAxle_L3; route estimated",
     note="poly-V belt crankshaft -> alternator and power steering pump (pump = Chassis); tension is measured "
          "with a frequency meter (TN)",
     faults="Squealing in the wet or in frost (slipping), snapped belt = no charging and heavy steering.")
box("Label_engine", S, (0.326, 0.0, 0.47), (0.329, 0.05, 0.49), mat=M_MET, level=2, source=RB_ENGINE,
    note="engine label on the block under the intake manifold: type (D4F 732/734), letter B = LPG (renaultbook)" + POLOHA)

# --- mounts -------------------------------------------------------------------------------------
MNT_SRC = f"{RB_TIMING} (right mount: bolts 62 Nm; torque rod 105 Nm, rod bracket on the subframe 62 Nm)"
part("Bracket_mount_right", S, lambda bm: (add_box(bm, (0.205, -0.330, 0.760), (0.285, -0.258, 0.784)),
                                            add_box(bm, (0.205, -0.268, 0.700), (0.285, -0.258, 0.784)),
                                            add_box(bm, (0.205, -0.258, 0.700), (0.285, -0.205, 0.712))),
     mat=M_ALU, level=1, source=f"{MNT_SRC}; shape and position estimated",
     note="engine bracket of the right mount bolted to the head above the timing drive (removed when replacing "
          "the timing belt)")
part("Mount_engine_right", S, lambda bm: (add_box(bm, (0.200, -0.400, 0.735), (0.290, -0.330, 0.790)),
                                             add_box(bm, (0.190, -0.440, 0.725), (0.300, -0.400, 0.735))),
     mat=M_RUB, level=2, source=f"{MNT_SRC}; timing side (the engine is supported when replacing the belt); "
                                "position estimated",
     note="right (upper) engine mount at the timing end: rubber block in a bracket on the right side member/wing, "
          "bracket on the head; bolts 62 Nm. Before removal support the engine (Mot. 1367-02) and mark the "
          "position.",
     faults="Worn-out bushing: thumps when pulling away and changing gear, engine rocks more, strains the "
             "exhaust, hoses and wiring (sensor connectors!). Check: with the brake pressed, apply throttle in D "
             "and R (on a manual, with a second person, pull away against the brake) - the engine must not lift "
             "more than a few mm; cracks in the rubber.")
part("Bolts_mount_right", S, lambda bm: [add_hex(bm, (x, y, 0.792), 0.013, 0.008, "Z")
                                             for x in (0.215, 0.275) for y in (-0.300, -0.365)],
     mat=M_STEEL, level=2, source=MNT_SRC, note="right mount bolts/nuts, 62 Nm")
box("Mount_gearbox_left", S, (0.11, 0.42, 0.54), (0.19, 0.50, 0.60), mat=M_RUB, level=1, source=ESTIMATE,
    note="left mount on the gearbox (bushing in a bracket on the left side member under the battery)" + POLOHA,
    faults="Worn-out bushing: thumps when changing gear, gear lever rattles.")
part("Bolts_mount_left", S, lambda bm: [add_hex(bm, (x, y, 0.604), 0.013, 0.008, "Z")
                                            for x in (0.125, 0.175) for y in (0.435, 0.485)],
     mat=M_STEEL, level=1, source=ESTIMATE, note="left mount bolts (tightening torque not found)")
part("Link_engine_rear", S, lambda bm: (add_rod(bm, (0.115, 0.077, 0.232), (-0.165, 0.077, 0.232), 0.012),
                                           add_cyl(bm, (0.115, 0.077, 0.232), 0.022, 0.035, "Y", 20),
                                           add_cyl(bm, (-0.165, 0.077, 0.232), 0.020, 0.035, "Y", 20)),
     mat=M_RUB, level=2, source=f"{MNT_SRC}; {RB_SUMP} (lower torque rod); position estimated",
     note="lower torque rod engine/gearbox -> subframe (two rubber bushes). Bolt on the engine 105 Nm, bracket on "
          "the subframe 62 Nm. Removed when replacing the timing belt and the sump.",
     faults="Worn-out bush: knocking when pulling away and changing gear, engine rocks more (strains cables, "
             "ground strap, exhaust). Check: with a lever between rod and subframe - the rubber must not be torn.")
part("Bolts_linkage", S, lambda bm: (add_rod(bm, (0.115, 0.052, 0.232), (0.115, 0.102, 0.232), 0.006),
                                     add_hex(bm, (0.115, 0.105, 0.232), 0.016, 0.009, "Y"),
                                     add_rod(bm, (-0.165, 0.035, 0.232), (-0.165, 0.119, 0.232), 0.006),
                                     add_hex(bm, (-0.165, 0.122, 0.232), 0.016, 0.009, "Y")),
     mat=M_STEEL, level=2, source=MNT_SRC, note="torque rod bolt on the engine 105 Nm, on the subframe bracket 62 "
                                                "Nm")
box("Accessory_bracket", S, (0.3245, -0.205, 0.35), (0.3295, -0.12, 0.495), mat=M_ALU, level=1,
    source=f"{RB_MFMOUNT} (multifunction support: bolts 50 Nm; before it the alternator, air conditioning "
           "compressor 25 Nm)" + POLOHA,
    note="multifunction accessory bracket on the front side of the block at the timing end: carries the "
         "alternator (and air conditioning compressor, power steering pump); bolts 50 Nm. Remove the alternator "
         "first to take it off.")

# =============================================================================================
# COOLING
# =============================================================================================
S = "Cooling"
COOL_NOTE = ("D4F circuit (renaultbook): 1 radiator, 2 radiator outlet, 3 bleed to the expansion tank, 4 "
             "expansion tank, 5 pump inlet pipe, 6 radiator inlet, 7-8 water chamber bolts, 9 water chamber, 10 "
             "heater pipes, 11 water pump.")
RX0, RX1 = 0.672, 0.688                  # radiator core (Nissens)
box("Radiator", S, (RX0, -0.255, 0.271), (RX1, 0.255, 0.669), mat=mats[S], level=3,
    source=f"core 510 x 398 x 16 mm, spigots 35 mm: {NISSENS} (Logan II 1.2 from 10.2012); {RB_RAD} (removal "
           "downwards under the car, hoses with Mot. 1448 pliers, before that bumper, fan, air conditioning "
           "condenser)",
    note="aluminium radiator core. Removal (renaultbook): engine undershield, front bumper, fan, (air "
         "conditioning: evacuate and remove the condenser), drain the coolant, disconnect the hoses, radiator out "
         "downwards. " + COOL_NOTE,
    faults="Blocked fins (insects, snow, mud) or a cracked plastic tank: overheating in queues and uphill, then "
            "risk of a blown head gasket. Check: fins against the light, wet traces and white crusts at the tanks "
            "and spigots.")
for side, s_ in (("left", 1), ("right", -1)):
    y0, y1 = (0.255, 0.29) if s_ > 0 else (-0.29, -0.255)
    part(f"Radiator_chamber_{side}", S, lambda bm, y0=y0, y1=y1: add_prism(
        bm, rounded_rect(0.664, 0.694, 0.258, 0.682, 0.008), y0, y1), mat=M_PLASTIC, level=1, source=NISSENS,
        note=f"plastic radiator tank {side}; " + ("at the top the inlet spigot from the water chamber" if s_ > 0
                                                       else "at the bottom the outlet spigot to the pump, at the "
                                                            "top the bleed"),
        faults="Cracked plastic tank or leaking crimp: coolant leak, sweet smell.")
cyl("Radiator_neck_inlet", S, (0.652, 0.272, 0.635), 0.0175, 0.026, "X", mat=M_PLASTIC, level=2, source=NISSENS,
    note="radiator inlet spigot O 35 mm (item 6) on the left tank at the top")
cyl("Radiator_neck_outlet", S, (0.652, -0.272, 0.300), 0.0175, 0.026, "X", mat=M_PLASTIC, level=2, source=NISSENS,
    note="radiator outlet spigot O 35 mm (item 2) on the right tank at the bottom; coolant is drained via the "
         "bottom hose (renaultbook)")
cyl("Radiator_neck_bleed", S, (0.679, -0.272, 0.688), 0.004, 0.014, "Z", mat=M_PLASTIC, level=1, source=ESTIMATE,
    note="thin radiator bleed spigot to the expansion tank (item 3)")
for side, y in (("left", 0.272), ("right", -0.272)):
    cyl(f"Radiator_bushing_upper_{side}", S, (0.679, y, 0.690), 0.009, 0.014, "Z", mat=M_RUB, level=1,
        source=f"{RB_RAD} (the radiator comes out downwards)" + POLOHA, note="upper rubber radiator mount (bracket = Body)")
    cyl(f"Radiator_bushing_lower_{side}", S, (0.679, y, 0.250), 0.009, 0.016, "Z", mat=M_RUB, level=1,
        source=f"{RB_RAD}" + POLOHA, note="lower radiator peg in a rubber bush on the lower crossmember")
cyl("Fan", S, (0.63, 0.0, 0.47), 0.16, 0.04, "X", mat=M_PLASTIC, level=1, source=ESTIMATE,
    note="electric fan behind the radiator (fuse Ef12 40 A); can start at any time even with the engine off",
    faults="Does not switch on (relay, fuse, temperature sensor): overheating in queues - watch the temperature "
            "gauge.")
cyl("Fan_motor", S, (0.595, 0.0, 0.47), 0.042, 0.035, "X", mat=M_STEEL, level=1, source=ESTIMATE,
    note="fan electric motor on the shroud",
    faults="Seized motor: fan does not turn, blows the fuse. Check: it must start with the air conditioning on "
            "or via diagnostics.")
box("Fan_cover", S, (0.645, -0.25, 0.28), (0.665, 0.25, 0.66), mat=M_PLASTIC, level=1, source=ESTIMATE,
    note="fan shroud on the rear side of the radiator")

# --- water chamber (thermostat housing) at the gearbox end of the head ---------------------------
WC_Y = (0.100, 0.124)                    # in front of the clutch bell face (GearboxExhaust_L3: bell from Y 0.125)
WC_PROFILE = rounded_rect(0.192, 0.288, 0.555, 0.618, 0.012)
WCH_SRC = (f"{RB_WCH} (3 bolts (3) 10 Nm, new gasket, when removing cover the TDC sensor with a rag so coolant "
           f"does not run onto the gearbox -> the chamber is at the gearbox end); {RB_THERMO} (thermostat in the "
           f"water chamber); {RB_COOL}")
part("Water_chamber_thermostat", S, lambda bm: (add_prism(bm, WC_PROFILE, WC_Y[0], WC_Y[1]),
                                               add_cyl(bm, (0.215, 0.126, 0.610), 0.011, 0.012, "Z", 16)),   # boss for the coolant temperature sensor (EngineControl_L3)
     mat=M_PLASTIC, level=3, source=WCH_SRC,
     note="water chamber (item 9) on the gearbox end of the head; the thermostat is in it. Spigots: at the front "
          "the top hose to the radiator, at the rear the heater flow and return, at the front top the bleed "
          "screw, at the top by the block the port for the coolant temperature sensor (Engine_control). Lies just "
          "ahead of the face of the clutch bell housing, under the coil pack. Removal: engine undershield, (for "
          "the thermostat also the filter box), drain the coolant, clamps with Mot. 1448 pliers, cover the TDC "
          "sensor with a rag, 3 bolts. Refitting: new gasket, 10 Nm, fill and bleed.",
     faults="Cracked plastic chamber or leaking seal: a drop of coolant at the bottom of the gearbox and at the "
             "TDC sensor, sweet smell, coolant loss - and coolant on the TDC connector can cause dropouts. Check: "
             "when hot, inspect around the chamber with a torch, look for white/pink crusts.")
part("Thermostat", S, lambda bm: (add_cyl(bm, (0.240, 0.103, 0.588), 0.026, 0.004, "Y", 24),
                                  add_cyl(bm, (0.240, 0.113, 0.588), 0.012, 0.016, "Y", 16)),
     mat=M_MET, level=2, source=f"{RB_THERMO} (spring latch (1), clip (2), thermostat (3), always a new seal)",
     note="thermostat in the water chamber: push in the latch (1), turn the clip (2), remove (3). Opening "
          "temperature for the D4F not found (catalogues give 83 or 89 deg C without linking it to the engine) - "
          "verify from the part.",
     faults="Stuck open: the engine does not warm up in winter (needle below the middle), the ECU keeps a rich "
             "mixture, weak heating, the LPG reducer gets cold water = freezes, the car jerks on LPG. Stuck "
             "closed: rapid overheating. Check: the top radiator hose should stay cold until the engine reaches "
             "temperature; with diagnostics, coolant temperature after 10 min of driving ~85-100 deg C.")
part("Seal_water_chamber", S, lambda bm: add_prism(bm, rounded_rect(0.194, 0.286, 0.567, 0.614, 0.010),
                                                       WC_Y[0] - 0.001, WC_Y[0]),
     mat=M_RUB, level=2, source=RB_WCH, note="water chamber seal (always new)")
for n, (x, z) in enumerate(((0.202, 0.610), (0.278, 0.610), (0.240, 0.612)), 1):
    part(f"Bolt_water_chamber_{n}", S, lambda bm, x=x, z=z: add_hex(bm, (x, WC_Y[1] + 0.004, z), 0.010, 0.007, "Y"),
         mat=M_STEEL, level=2, source=RB_WCH, note="water chamber bolt (3 pcs), 10 Nm")
cyl("Bleed_bolt_1", S, (0.293, 0.106, 0.607), 0.0055, 0.010, "X", mat=M_YEL, level=1,
    source=f"{RB_FILL} (bleed screw, D4F version - 2 pcs)" + POLOHA,
    note="bleed screw on the water chamber: open it when filling, fill the expansion tank up to the neck, close "
         "it when coolant flows without bubbles; then warm up and top up to MAX")

# --- water pump behind the timing belt, inlet pipe at the rear ------------------------------------
part("Water_pump", S, lambda bm: (add_cyl(bm, (WP_C[0], BLOCK_Y[0] - 0.004, WP_C[1]), 0.042, 0.008, "Y", 24),
                                       add_cyl(bm, (WP_C[0], BLOCK_Y[0] - 0.010, WP_C[1]), 0.012, 0.010, "Y", 16)),
     mat=M_ALU, level=2, smooth=True,
     source=f"{GH} (timing belt drive); {RB_PUMP} (D4F: self-tapping bolts 12 Nm, new ones supplied with the "
            f"pump); {TN} (9 Nm); {RB_COOL} (item 11)" + POLOHA,
     note="water pump at the end of the block behind the timing belt, driven by the toothed side of the belt. "
          "Replacement = removing the timing gear (TDC peg, new tensioner and belt); the holes are cut by new "
          "self-tapping bolts (12 Nm).",
     faults="Leaking seals: drips from the weep hole, coolant on the timing belt (the belt disintegrates); "
             "bearing play: humming; a seized pump tears the timing belt = bent valves. Replace with every belt.")
cyl("Pulley_water_pump", S, (WP_C[0], BELT_Y, WP_C[1]), WP_R, 0.020, "Y", mat=M_STEEL, level=1,
    source=GH, note="water pump toothed wheel in the plane of the timing belt")
INLET = [(0.125, -0.198, 0.505), (0.095, -0.200, 0.48), (0.080, -0.225, 0.445), (0.072, -0.250, 0.425)]
hose("Inlet_pipe_pump", S, INLET, 0.016, mat=M_MET, level=2,
     source=f"{RB_INLET} (1 bolt (2) 12 Nm, new sealing ring; access from below after removing the engine "
            f"undertray); {RB_COOL} (item 5); route estimated",
     note="metal water pump inlet pipe from the rear (access from below): carries the bottom hose from the "
          "radiator and the hose from the expansion tank; 1 bolt 12 Nm, always a new O-ring",
     faults="Weeping O-ring: coolant drops at the back under the engine by the timing gear, coolant loss.")
cyl("Inlet_pipe_neck_expansion", S, (0.085, -0.222, 0.465), 0.006, 0.02, (0, -1, 0.3), mat=M_MET, level=1,
    source=ESTIMATE, note="thin neck on the inlet pipe for the hose from the expansion tank")

# --- hoses --------------------------------------------------------------------------------------
HOSE_SRC = f"O 35 mm to match the radiator necks ({NISSENS}); {RB_WCH} (clips with Mot. 1448 pliers); route estimated"
hose_with_clamps("Hose_upper", S, [(0.288, 0.112, 0.600), (0.33, 0.13, 0.615), (0.38, 0.205, 0.60), (0.50, 0.235, 0.600),
                                    (0.590, 0.270, 0.630), (0.639, 0.272, 0.635)], 0.0175, level=3, source=HOSE_SRC,
                 clamp_names=("Clamp_hose_upper_chamber", "Clamp_hose_upper_radiator"),
                 note="top hose: water chamber (thermostat) -> radiator inlet (item 6); hot when warm",
                 faults="Cracked hose or loose clip: coolant leak, steam from under the bonnet. Thermostat test: "
                         "cold until warmed up, then suddenly warm.")
hose_with_clamps("Hose_lower", S, [(0.639, -0.272, 0.300), (0.55, -0.285, 0.300), (0.40, -0.300, 0.305),
                                    (0.25, -0.300, 0.330), (0.13, -0.280, 0.380), (0.072, -0.250, 0.425)], 0.0175,
                 level=3, source=HOSE_SRC, clamp_names=("Clamp_hose_lower_radiator", "Clamp_hose_lower_pump"),
                 note="bottom hose: radiator outlet (item 2) -> under the alternator -> pump inlet pipe at the "
                      "back. To drain the coolant, pull it off the radiator (renaultbook)",
                 faults="Cracked hose: coolant leak; soft, collapses at idle: blocked radiator.")
TANK = (0.225, 0.330, -0.545, -0.445, 0.645, 0.745)  # above the PS suction hose, inboard of the wing and purge hose
part("Expansion_tank", S, lambda bm: (add_prism(bm, rounded_rect(TANK[0], TANK[1], TANK[4], TANK[5], 0.025),
                                                  TANK[2], TANK[3]),
                                        add_cyl(bm, (0.275, -0.495, TANK[5] + 0.008), 0.020, 0.016, "Z", 24),
                                        add_cyl(bm, (0.240, TANK[3] + 0.008, TANK[4] + 0.012), 0.006, 0.016, "Y", 12),
                                        add_cyl(bm, (TANK[1] + 0.005, -0.495, TANK[5] - 0.02), 0.004, 0.02, (1, 0, 0), 12)),
     mat=M_TANK, level=1, source=f"{RB_COOL} (item 4); {RB_FILL} (fill to the top edge of the neck, to MAX after "
                                 "warming up); side and shape estimated",
     note="translucent expansion tank with MIN/MAX marks; hose to the pump at the bottom on the engine side, "
          "bleed line from the radiator at the top. Check the level on a cold engine.",
     faults="Cracked tank or faulty cap (pressure relief valve): coolant loss, air in the system = cold heating "
             "and cold LPG reducer (jerking on LPG). Bubbles while running or coolant being pushed out = suspect "
             "the head gasket. Check: level on a cold engine between MIN and MAX, oil on the surface?")
cyl("Cap_expansion_tank", S, (0.275, -0.495, TANK[5] + 0.025), 0.026, 0.02, "Z", mat=M_PLASTIC, level=1,
    source=RB_FILL, note="cap with pressure relief valve - do NOT open on a hot engine",
    faults="Leaking pressure relief valve: coolant boils sooner, loss, air in the circuit.")
hose_with_clamps("Hose_expansion", S, [(0.240, TANK[3] + 0.016, TANK[4] + 0.012), (0.22, -0.40, 0.65), (0.17, -0.32, 0.56),
                                       (0.12, -0.265, 0.50), (0.090, -0.240, 0.470)], 0.006, level=1,
                 source=f"{RB_COOL} (expansion tank -> pump inlet); route estimated",
                 clamp_names=("Clamp_hose_expansion_tank", "Clamp_hose_expansion_pump"),
                 note="hose from the bottom of the expansion tank to the water pump inlet pipe (topping up the "
                      "circuit)",
                 faults="Blocked or kinked: the circuit does not fill, air in the head, overheating.")
hose_with_clamps("Hose_bleed", S, [(0.679, -0.272, 0.695), (0.645, -0.285, 0.700), (0.56, -0.36, 0.745), (0.45, -0.45, 0.755), (0.36, -0.495, 0.745),
                                          (TANK[1] + 0.015, -0.495, TANK[5] - 0.02)], 0.004, level=1,
                 source=f"{RB_COOL} (item 3 'bleed to expansion tank'); starting point and route estimated",
                 clamp_names=(None, None),
                 note="thin bleed hose from the upper radiator chamber to the expansion tank",
                 faults="Blocked: air stays in the radiator and head, overheating, gurgling in the heater.")

# heater hoses split at the LPG reducer T-pieces (points fixed by Powertrain_L2 / FuelLPG)
T_IN, T_OUT = (-0.30, 0.0, 0.62), (-0.30, -0.06, 0.60)
HEATER_SRC = f"{RB_COOL} (item 10 'heater pipes'); route estimated; LPG T-pieces at points from Powertrain_L2 (FuelLPG interface)"
hose_with_clamps("Hose_heater_supply", S, [(0.192, 0.112, 0.600), (0.150, 0.135, 0.600), (0.10, 0.140, 0.645), (-0.05, 0.12, 0.670),
                                            (-0.20, 0.03, 0.640), (T_IN[0] + 0.012, T_IN[1], T_IN[2])], 0.009,
                 level=1, source=HEATER_SRC, clamp_names=("Clamp_heater_supply_engine", "Clamp_heater_supply_T"),
                 note="heater hose: water chamber -> branch T-piece to the LPG reducer (hot water)",
                 faults="Leak: coolant loss, sweet smell in the cabin, misted windows.")
hose_with_clamps("Hose_heater_supply_heater_core", S, [(T_IN[0] - 0.012, T_IN[1], T_IN[2]), (-0.45, -0.03, 0.615),
                                                    (-0.58, -0.05, 0.600)], 0.009, level=1, source=HEATER_SRC,
                 clamp_names=("Clamp_heater_supply_T2", "Clamp_heater_supply_bulkhead"),
                 note="heater hose: T-piece -> heater matrix pipe in the bulkhead")
hose_with_clamps("Hose_heater_outlet_heater_core", S, [(-0.58, -0.10, 0.580), (-0.45, -0.085, 0.590),
                                                   (T_OUT[0] - 0.012, T_OUT[1], T_OUT[2])], 0.009, level=1,
                 source=HEATER_SRC, clamp_names=("Clamp_heater_outlet_bulkhead", "Clamp_heater_outlet_T2"),
                 note="return hose from the heater matrix to the T-piece of the return from the LPG reducer")
hose_with_clamps("Hose_heater_outlet", S, [(T_OUT[0] + 0.012, T_OUT[1], T_OUT[2]), (-0.20, 0.00, 0.620),
                                           (0.03, 0.098, 0.640), (0.10, 0.112, 0.610), (0.192, 0.112, 0.572)], 0.009,
                 level=1, source=HEATER_SRC + "; point of reconnection to the engine estimated (may be at the "
                                              "pump inlet)",
                 clamp_names=("Clamp_heater_outlet_T", "Clamp_heater_outlet_engine"),
                 note="heater return hose (+ return from the reducer) back to the engine",
                 faults="Leak: coolant loss; air in the circuit = cold LPG reducer.")
for name, p, txt in (("T_piece_LPG_supply", T_IN, "hot water supply to the LPG reducer"),
                     ("T_piece_LPG_outlet", T_OUT, "water return from the LPG reducer")):
    part(name, S, lambda bm, p=p: (add_cyl(bm, p, 0.012, 0.03, "X", 16),
                                   add_cyl(bm, (p[0], p[1] - 0.012, p[2]), 0.0085, 0.024, "Y", 16)),
         mat=M_PLASTIC, level=1, source=f"{HEATER_SRC}; Landi Renzo: reducer heated by engine coolant",
         note=f"plastic T-piece in the heater hose: {txt}; the neck to the reducer points to -Y, the LPG hose "
              f"(FuelLPG) starts at point {p}",
         faults="Cracked T-piece (embrittled plastic): coolant leak under the bonnet; blocked: cold reducer = "
                 "jerking on LPG.")
cyl("Bleed_bolt_2", S, (-0.45, -0.03, 0.627), 0.005, 0.012, "Z", mat=M_YEL, level=1,
    source=f"{RB_FILL} (second bleed screw, D4F version)" + "; position on the heater hose estimated",
    note="bleed screw on the heater hose by the bulkhead (highest point of the heater circuit)")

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


for nm in ("Cylinder_head", "Head_gasket", "Oil_filter", "Radiator"):
    lo, hi = ev_box(bpy.data.objects[nm])
    print("DIMENSION", nm, [round((hi[i] - lo[i]) * 1000, 2) for i in range(3)])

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
covers = {"Rocker_cover", "Bolts_rocker_cover", "Seal_rocker_cover", "Separator_oil",
          "Breather_crankcase", "Clamp_breather_separator", "Oil_filler_neck", "Cap_oil_filler_neck",
          "Bracket_mount_right", "Mount_engine_right", "Bolts_mount_right", "Spark_plug_well_1", "Spark_plug_well_2",
          "Spark_plug_well_3", "Spark_plug_well_4"}
render_view(os.path.join(R, f"{PACKAGE}_L3_valve_clearance.png"), (0.22, -0.06, 0.70), 0.55, (0.55, -0.45, 1.0),
            hide=covers)
render_view(os.path.join(R, f"{PACKAGE}_L3_timing.png"), (0.17, -0.23, 0.55), 0.75, (0.15, -1.0, 0.15),
            hide={"Cover_timing", "Cover_timing_lower", "Pulley_crankshaft", "Accessory_belt",
                  "Expansion_tank", "Cap_expansion_tank", "Hose_expansion", "Hose_bleed",
                  "Clamp_hose_expansion_tank", "Clamp_hose_expansion_pump",
                  "Bracket_mount_right", "Mount_engine_right", "Bolts_mount_right"})
render_view(os.path.join(R, f"{PACKAGE}_L3_cooling.png"), (0.20, -0.05, 0.55), 1.7, (0.8, -0.7, 0.9))
render_view(os.path.join(R, f"{PACKAGE}_L3_oil_from_behind.png"), (0.15, -0.05, 0.45), 0.9, (-1.0, -0.55, -0.25))
render_view(os.path.join(R, f"{PACKAGE}_L3_water_chamber.png"), (0.24, 0.13, 0.59), 0.45, (0.6, 1.0, 0.5),
            hide={"Hose_upper", "Hose_heater_supply", "Hose_heater_outlet"})

counts = {}
for s_ in SYSTEMS:
    lv = {}
    for o in cols[s_].objects:
        lv[o["level"]] = lv.get(o["level"], 0) + 1
    counts[s_] = (len(cols[s_].objects), dict(sorted(lv.items())))
print(f"{PACKAGE} L3 OK", counts)
