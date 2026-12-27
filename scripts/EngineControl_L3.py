"""Level 3: work package EngineControl = system Engine_control (ECU, sensors, engine harness,
connectors, earth points) of the Dacia Logan MCV II 1.2 16V (D4F 732/734, factory LPG).

Self-contained: builds only the Engine_control collection, refined from scripts/Powertrain_L2.py
(same object names for the same parts, new objects prefixed RM_). The wet/snow stalling fault
makes connectors and the crank (TDC) sensor the focus: every connector is its own object with
its interface seal and rear wire seal (rubber material), locking tab and visible pins where the
pin count is known, plus custom properties `pins` (pin count, "?" = unknown) and `water`
(how water/snow reaches it). Sources per part: status/L3_EngineControl.md, reference/L3_EngineControl.csv.

Run:  blender -b --factory-startup --python scripts/EngineControl_L3.py
Out:  parts/EngineControl_L3.blend, renders/EngineControl_L3*.png,
      measurements/L3_EngineControl/collisions.txt (clash check against dacia-logan.blend)

Layout (unchanged interfaces, INTERFACES.md): crankshaft axis X=0.22, Z=0.40 along Y; flywheel,
clutch and JH3 gearbox at +Y (left), timing belt at -Y; intake manifold faces the radiator (+X),
exhaust manifold faces the firewall (-X). Cylinder 1 at the flywheel end.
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
S = "Engine_control"
ESTIMATE = "estimate"
POLOHA = "; exact position estimated"

# --- sources (what each gave: status/L3_EngineControl.md, "Sources") ------------------------
RB = "https://www.renaultbook.ru/en/Logan/2/"
RB_COMP = RB + "power/fuel/komponenty-sistemy-upravleniya-dvigatelem-d4f-1-2-l"
RB_ECU = RB + "power/fuel/block-upravleniya-dvigatelem"
RB_CKP = RB + "power/fuel/datchik-polozheniya-kolenchatogo-vala"
RB_CTS = RB + "power/fuel/datchik-temperatury-ohlazhdayuschey-zhidkosti"
RB_KNOCK = RB + "power/fuel/datchik-detonacii"
RB_THROTTLE = RB + "power/exhaust/drosselnaya-zaslonka"
RB_INTAKE = RB + "power/exhaust/vpusknoy-kollektor"
RB_EXHMAN = RB + "power/exhaust/vypusknoy-kollektor-dvigatelya-d4f-1-2-l"
RB_TANK = RB + "power/fuel/toplivnyy-bak-i-toplivoprovody"
RB_GND = RB + "electrics/device/perechen-soedineniy-s-massoy"
FUSE = "https://fuseandrelay.com/?p=2606"
PIERBURG = ("https://www.winparts.co.uk/engine-parts-accessories/valves-regulators/throttle-body/c1186/"
            "throttle-body-7-03703-00-0-pierburg/p270697.html")
HELLA_CKP = ("https://www.winparts.co.uk/sensors-electronics/sensors/crankshaft-sensor/c1658/"
             "sensor-crankshaft-pulse-6pu-009-110-871-hella/p1075205.html")
CKP_POS = "https://cliosport.net/goto/post?id=7655170"
HELLA_PEDAL = ("https://www.winparts.co.uk/sensors-electronics/pedals/accelerator-pedal-positioning-sensor/c1649/"
               "sensor-accelerator-pedal-position/p1075505.html")
MAP_CAT = "https://www.autopartspro.co.uk/dacia-carparts/logan-mcv-ii/59714/15024/sensor-intake-manifold-pressure"
KNOCK_CAT = "https://www.autodoc.parts/car-parts/knock-sensor-15025/dacia/logan/logan-mcv-ii/114212-1-2"
LAMBDA_CAT = "https://autodily-novotny.cz/autodily/dacia/logan-ii-2012/1.2-55kw/priprava-fuel-priprava-smesi-lambda-probe"
ECU_TYPE = ("https://www.ecubackup.com/dacia/sandero/ (Sandero 1.2 237107314R / 237105337R = EMS3125); "
            "https://ms-group.pl/wp-content/uploads/2023/07/MD-Flasher-List.pdf (EMS3125: Logan, Sandero, Logan "
            "2, Sandero 2); alternative "
            "https://arabdiag-training.com/2022/09/14/lambda-o2-removal-renault-dacia-valeo-v42-electronics-cars-automotive-software/ "
            "(Logan/Logan MCV 1.2 16v = Valeo V42)")
KLAVKARR = "https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1"

c.reset_scene()
col = c.collection(S)
M_SYS = c.material(S)
mat_conn = c.material("Connector", (0.90, 0.20, 0.60, 1.0))       # magenta: every connector stands out
mat_seal = c.material("Seal", (0.15, 0.30, 0.95, 1.0), roughness=0.9)  # blue: seals, so they are visible
mat_pin = c.material("Metal", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
mat_harness = c.material("Harness", (0.02, 0.02, 0.02, 1.0), roughness=0.7)
mat_rubber = c.material("Rubber", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mat_ground = c.material("Ground", (0.20, 0.75, 0.20, 1.0))        # green: earth points
mat_alu = c.material("Aluminium_ECU", (0.70, 0.72, 0.75, 1.0), metallic=0.6, roughness=0.4)
mat_relay = c.material("Relay", (0.10, 0.85, 0.95, 1.0))

CONN_FAULTS = ("Corroded or loose contacts, moisture: intermittent signal, the engine jerks or dies, warning "
                "light. Check: unplug (press the latch, do not pull on the wires), inspect the pins (green "
                "deposit, bent or pushed-back pin, water), integrity of the blue seal on the face and of the "
                "rubber wire grommets at the back; clean with contact spray, let dry, click together until you "
                "hear it. Against water: dielectric grease on the seal, not into the pins.")


# =============================================================================
# geometry helpers (all coordinates in world space, objects keep identity transforms)
# =============================================================================
def frame(d, xhint=(0.0, 0.0, 1.0)):
    """Rotation whose local Z is direction d and local X lies as close as possible to xhint."""
    z = Vector(d).normalized()
    for h in (Vector(xhint), Vector((1, 0, 0)), Vector((0, 1, 0))):
        x = h - h.dot(z) * z
        if x.length > 1e-6:
            break
    x.normalize()
    y = z.cross(x)
    return Matrix((x, y, z)).transposed()


def add_lathe(bm, prof, loc, R, seg=24, mi=0, rot=0.0, caps=True):
    """Surface of revolution of profile [(r, z), ...] around local Z (a lathe/revolve)."""
    loc = Vector(loc)
    rings = []
    for r, z in prof:
        if r <= 1e-9:
            rings.append([bm.verts.new(loc + R @ Vector((0, 0, z)))])
        else:
            rings.append([bm.verts.new(loc + R @ Vector((r * math.cos(rot + 2 * math.pi * k / seg),
                                                          r * math.sin(rot + 2 * math.pi * k / seg), z)))
                          for k in range(seg)])
    for A, B in zip(rings, rings[1:]):
        if len(A) == 1 and len(B) == 1:
            continue
        for k in range(seg):
            k1 = (k + 1) % seg
            if len(A) == 1:
                f = bm.faces.new((A[0], B[k], B[k1]))
            elif len(B) == 1:
                f = bm.faces.new((A[k], A[k1], B[0]))
            else:
                f = bm.faces.new((A[k], A[k1], B[k1], B[k]))
            f.material_index = mi
    if caps:
        for ring in (rings[0], rings[-1]):
            if len(ring) > 1:
                bm.faces.new(ring).material_index = mi


def add_box(bm, lo, hi, loc, R, mi=0):
    loc = Vector(loc)
    vs = [bm.verts.new(loc + R @ Vector((x, y, z)))
          for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in f]).material_index = mi


def add_ring(bm, r_in, r_out, z0, z1, loc, R, seg=24, mi=0):
    """Closed annulus (O-ring, gasket, harness clip) around local Z."""
    add_lathe(bm, [(r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1), (r_in, z0 + 1e-5)], loc, R, seg, mi,
              caps=False)


def finish(name, bm, mats, level, source, note="", faults="", **props):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    for m in mats:
        me.materials.append(m)
    c.tag(o, S, level, source, note, faults)
    for k, v in props.items():
        o[k] = v
    return o


def tube(name, pts, r, level=1, source=ESTIMATE, note="", faults="", mat=None, **props):
    o = c.tube(name, pts, r, col, mat or mat_harness)
    c.tag(o, S, level, source, note, faults)
    for k, v in props.items():
        o[k] = v
    return o


def bspline(pts, t):
    """Point on the clamped quadratic B-spline Blender draws for c.tube (NURBS order 3, endpoint)."""
    n = len(pts)
    if n < 3:
        a, b = Vector(pts[0]), Vector(pts[-1])
        return a.lerp(b, t)
    knots = [0, 0, 0] + list(range(1, n - 2)) + [n - 2] * 3
    u = t * (n - 2)
    k = min(max(int(u), 0), n - 3) + 2
    d = [Vector(pts[j]) for j in range(k - 2, k + 1)]
    for r in (1, 2):
        for j in range(2, r - 1, -1):
            i = j + k - 2
            den = knots[i + 3 - r] - knots[i]
            a = 0.0 if den == 0 else (u - knots[i]) / den
            d[j] = d[j - 1].lerp(d[j], a)
    return d[2]


def connector(name, loc, mate, w, h, l, pins, xhint=(0, 0, 1), level=1, source=ESTIMATE, note="",
              faults=CONN_FAULTS, water="", lever=False, pin_rows=1):
    """Harness-side connector: housing, interface seal lip at the mating face (local +Z = mate),
    rear wire seal, locking tab on local +Y, pins as short stubs when the count is known."""
    R = frame(mate, xhint)
    bm = bmesh.new()
    add_box(bm, (-w / 2, -h / 2, -l / 2), (w / 2, h / 2, l / 2), loc, R, 0)
    add_box(bm, (-w / 2 - 0.0012, -h / 2 - 0.0012, l / 2 - 0.0035), (w / 2 + 0.0012, h / 2 + 0.0012, l / 2 - 0.0012),
            loc, R, 1)                                                     # interface seal lip
    add_box(bm, (-w * 0.38, -h * 0.32, -l / 2 - 0.004), (w * 0.38, h * 0.32, -l / 2), loc, R, 1)  # wire seal
    add_box(bm, (-w * 0.2, h / 2, -l * 0.15), (w * 0.2, h / 2 + 0.0025, l * 0.42), loc, R, 0)      # locking tab
    if lever:
        add_box(bm, (-w / 2 + 0.002, h / 2, -l / 2), (w / 2 - 0.002, h / 2 + 0.005, -l / 2 + 0.007), loc, R, 0)
    if isinstance(pins, int) and pins > 0:
        per_row = math.ceil(pins / pin_rows)
        dx = (w * 0.7) / max(per_row, 1)
        k = 0
        for rrow in range(pin_rows):
            yy = 0.0 if pin_rows == 1 else (-h * 0.18 if rrow == 0 else h * 0.18)
            for j in range(per_row):
                if k >= pins:
                    break
                xx = -dx * (per_row - 1) / 2 + j * dx
                add_box(bm, (xx - 0.0006, yy - 0.0006, l / 2), (xx + 0.0006, yy + 0.0006, l / 2 + 0.003), loc, R, 2)
                k += 1
    pin_txt = f"{pins} pins" if isinstance(pins, int) else "pin count not verified"
    return finish(name, bm, [mat_conn, mat_seal, mat_pin], level, source,
                  (note + "; " if note else "") + pin_txt + "; blue = seals (face seal and wire grommet)",
                  faults, pins=str(pins), water=water)


def hex_bolt(name, loc, out_dir, af=0.010, head=0.005, shank_r=0.003, shank=0.012, washer=True, xhint=(0, 0, 1),
             level=1, source=ESTIMATE, note="", mat=None):
    """Hex bolt: head outside (along out_dir), shank into the part; af = across flats."""
    R = frame(out_dir, xhint)
    bm = bmesh.new()
    rc = af / math.sqrt(3)
    add_lathe(bm, [(0, -shank), (shank_r, -shank), (shank_r, 0.0005), (0, 0.0005)], loc, R, 12, 0)
    z0 = 0.0
    if washer:
        add_lathe(bm, [(0, 0), (rc * 1.15, 0), (rc * 1.15, 0.0012), (0, 0.0012)], loc, R, 24, 0)
        z0 = 0.0012
    add_lathe(bm, [(0, z0), (rc, z0), (rc, z0 + head), (0, z0 + head)], loc, R, 6, 0, rot=math.pi / 6)
    return finish(name, bm, [mat or mat_pin], level, source, note)


def clip(name, centre, tangent, r, level=1, note="plastic harness clip (do not break it on removal, replace with "
                                                 "a new one)"):
    bm = bmesh.new()
    R = frame(tangent)
    add_ring(bm, r, r + 0.002, -0.004, 0.004, centre, R, 16, 0)
    add_box(bm, (r, -0.003, -0.004), (r + 0.010, 0.003, 0.004), centre, R, 0)   # tab with the push-in anchor
    return finish(name, bm, [mat_rubber], level, ESTIMATE, note)


def clips_along(prefix, pts, ts, r):
    out = []
    for k, t in enumerate(ts, 1):
        p = bspline(pts, t)
        tan = bspline(pts, min(t + 0.01, 1.0)) - bspline(pts, max(t - 0.01, 0.0))
        out.append(clip(f"{prefix}_{k}", p, tan, r))
    return out


# =============================================================================
# ECU (engine control unit) with bracket, nuts and two connectors
# =============================================================================
ECU_NOTE = ("engine control unit; type most likely Continental EMS3125 (Renault 2371xxxxxR), for some 1.2 16V "
            "Valeo V42 is stated - the label on the unit decides. Removal (renaultbook): prepare with "
            "diagnostics, battery negative off, unplug the connectors (1), nuts (2) 8 Nm, after replacement "
            "calibrate with diagnostics. The location front left between the strut tower and the fuse box ahead "
            "of the inner wing is an ESTIMATE (no source gives the location)")
bm = bmesh.new()
I3 = Matrix.Identity(3)
add_box(bm, (0.118, 0.500, 0.61), (0.27, 0.538, 0.79), (0, 0, 0), I3, 0)              # cast aluminium housing
for k in range(6):                                                                    # cooling fins toward the wing
    x = 0.13 + k * 0.025
    add_box(bm, (x, 0.538, 0.63), (x + 0.004, 0.543, 0.77), (0, 0, 0), I3, 0)
for x0 in (0.120, 0.250):                                                             # mounting ears (wing side)
    add_box(bm, (x0, 0.538, 0.615), (x0 + 0.018, 0.543, 0.637), (0, 0, 0), I3, 0)
ecu = finish("ECU", bm, [mat_alu], 1, f"{RB_ECU} (procedure, 8 Nm); type: {ECU_TYPE}; position estimate", ECU_NOTE,
             "Water or salt in the connectors, bad earth: random cutting out, nonsensical faults, no "
             "communication via OBD. Check: connectors dry, free of corrosion, levers locked; earthing points "
             "MAS/MHD tight. A faulty unit is rare - first rule out connectors, ground and supply (Er5, Ef11, "
             "Ef13).",
             water="front left behind the headlight: splash from the left wheel arch and water getting through the "
                  "grille; the connectors point up under the edge of the bonnet - melted snow from the bonnet "
                  "drips straight onto them (position estimate)")
bm = bmesh.new()
add_box(bm, (0.118, 0.543, 0.60), (0.276, 0.547, 0.80), (0, 0, 0), I3, 0)              # plate on the inner wing
finish("EC_ECU_bracket", bm, [mat_pin], 1, ESTIMATE,
       "sheet-metal ECU bracket on the inner wing with two studs (shape and position estimate)")
for k, x in enumerate((0.129, 0.259), 1):
    hex_bolt(f"EC_ECU_nut_{k}", (x, 0.538, 0.626), (0, -1, 0), af=0.010, head=0.006, shank_r=0.003, shank=0.006,
             source=f"{RB_ECU} (ECU nuts 8 Nm)",
             note="ECU bracket nuts, tighten to 8 Nm (renaultbook); 10 mm spanner size estimate (M6)")
ECU_WATER = "ECU connectors point up under the bonnet gap; water from the bonnet and splash from the wheel arch (position estimate)"
connector("Connector_ECU_A", (0.155, 0.519, 0.805), (0, 0, -1), 0.065, 0.034, 0.030, "?", xhint=(1, 0, 0),
          lever=True, source=RB_ECU, water=ECU_WATER,
          note="ECU connector, engine side, with locking lever (renaultbook: connectors (1)); number and layout "
               "of connectors not verified")
connector("Connector_ECU_B", (0.235, 0.519, 0.805), (0, 0, -1), 0.065, 0.034, 0.030, "?", xhint=(1, 0, 0),
          lever=True, source=RB_ECU, water=ECU_WATER,
          note="ECU connector, vehicle side (pedal, OBD, immobiliser, relays)")

# =============================================================================
# Throttle body (Pierburg 7.03703.00.0, 40 mm, electric) with flange, gasket, bolts, connector
# =============================================================================
TB = Vector((0.43, 0.100, 0.60))     # flange face y .067 on FuelLPG Intake_seal_flap
bm = bmesh.new()
RY = frame((0, 1, 0), (1, 0, 0))
add_lathe(bm, [(0.035, -0.027), (0.035, 0.030), (0.031, 0.030)], TB, RY, 32, 0, caps=False)
add_lathe(bm, [(0.031, 0.030), (0.031, -0.027)], TB, RY, 32, 0, caps=False)
add_box(bm, (-0.038, -0.038, -0.033), (0.038, 0.038, -0.025), TB, RY, 0)            # manifold-side flange
tbody = finish("Throttle_body", bm, [M_SYS], 3, f"{RB_THROTTLE}; {PIERBURG}",
               "motorised throttle body Pierburg 7.03703.00.0 (OE 8200285017 / 8200568712 / 161202859R), for D4F "
               "732 and 734 LPG, at the left end of the intake manifold; access: battery negative off, filter "
               "housing, connector, 4 flange bolts (1) 9 Nm, new seal; after fitting initialise with diagnostics "
               "(renaultbook)",
               "Carboned-up throttle body (oil vapour from the breather - the car burns oil): fluctuating idle "
               "speed, stalling when stopping, loss of power, warning light P0120-P0123/P2135; faulty motor or "
               "position sensor = limp-home mode (~1500 rpm). Check: with the filter housing off shine a light "
               "into the throttle body - black deposit; clean with the ignition off, do not force the flap; then "
               "adaptation with diagnostics.")
c_h = c.cylinder("Throttle_body_neck", tuple(TB), 0.020, 0.062, col, mat_pin, axis="Y", segments=32)
c.tag(c_h, S, 3, PIERBURG, "throttle bore 40 mm (Pierburg); the flap inside may be moved only by the motor")
bm = bmesh.new()
add_box(bm, (0.455, 0.075, 0.62), (0.49, 0.125, 0.66), (0, 0, 0), I3, 0)
add_box(bm, (0.462, 0.089, 0.66), (0.483, 0.111, 0.664), (0, 0, 0), I3, 0)          # connector socket rim
finish("Throttle_body_motor", bm, [M_SYS], 2, PIERBURG,
       "housing of the throttle motor and two position sensors (potentiometers); connector socket on top" + POLOHA)
# The flange gasket is FuelLPG's Intake_seal_flap (renew on every removal).
for k, (dx, dz) in enumerate(((0.029, 0.029), (-0.029, 0.029), (0.029, -0.029), (-0.029, -0.029)), 1):
    hex_bolt(f"EC_Bolt_throttle_body_{k}", (TB.x + dx, TB.y - 0.025, TB.z + dz), (0, 1, 0), af=0.010, head=0.005,
             shank_r=0.003, shank=0.02, washer=False, source=RB_THROTTLE,
             note="throttle body flange bolt (1), tighten to 9 Nm (renaultbook); quantity 4 and M6 estimated")
connector("Connector_throttle_body", (0.4725, 0.100, 0.673), (0, 0, -1), 0.030, 0.016, 0.016, 6, xhint=(0, 1, 0),
          level=2, source=f"{RB_INTAKE} (the throttle body connector is unplugged together with the intake "
                          f"manifold); {PIERBURG}",
          water="under the filter housing, covered from above; snow sucked in by the snorkel goes through the "
               "inside of the throttle body, not onto the connector",
          note="throttle body connector: motor (2) + two position sensors (supply, ground, 2 signals) = 6 wires "
               "(usual arrangement, pin count not verified in a catalogue)")
tube("Harness_to_throttle_body", [(0.49, 0.12, 0.52), (0.50, 0.11, 0.60), (0.497, 0.105, 0.672), (0.476, 0.100, 0.686)],
     0.004, note="branch to the throttle body along the right side of the throttle motor")

# =============================================================================
# Crank / TDC sensor (Hella 6PU 009 110-871, OE 8200772182: inductive, 2 pins, bolted)
# on top-front of the bell housing at the flywheel (left) end of the block.
# =============================================================================
BELL_C, BELL_R = Vector((0.22, 0.12, 0.40)), 0.155     # bell housing outer radius at y=0.12 (cone 0.16 -> 0.13)
D_CKP = Vector((1, 0, 1)).normalized()                  # radial, 45 deg up toward the radiator
TIP = BELL_C + D_CKP * 0.145                            # 5 mm air gap above the flywheel ring (r 0.14)
R_CKP = frame(D_CKP, (0, 1, 0))
SURF = BELL_R - 0.145                                   # housing surface along the sensor axis
bm = bmesh.new()
add_lathe(bm, [(0, 0), (0.0085, 0), (0.0085, SURF + 0.004), (0.0105, SURF + 0.004), (0.0105, SURF + 0.022),
               (0.0080, SURF + 0.026), (0.0040, SURF + 0.030), (0, SURF + 0.030)], TIP, R_CKP, 24, 0)
add_box(bm, (-0.024, -0.009, SURF), (0.024, 0.009, SURF + 0.004), TIP, R_CKP, 0)        # flange with two lugs
add_ring(bm, 0.0085, 0.0098, SURF - 0.005, SURF - 0.002, TIP, R_CKP, 24, 1)              # O-ring in the bore
CKP_NOTE = ("engine speed and TDC sensor (inductive, 2 pins) Hella 6PU 009 110-871 / OE 8200772182, catalogue for "
            "Logan MCV II 1.2 D4F 732; reads the flywheel teeth through an opening in the clutch bell housing. "
            "Position on top of the bell housing at the left end of the block: description 'on the top of the "
            "transmission bellhousing at the left-hand end of the cylinder block' (cliosport, 1.2 16V - from "
            "search results only) and access from above after removing the filter housing (renaultbook); "
            "GoodMecano places it at the timing end - a photo will decide. Removal (renaultbook): filter housing, "
            "harness out of the bracket (1), connector (2), bolts (3); after replacement, initialise with a "
            "diagnostic tool")
ckp = finish("Sensor_TDC", bm, [M_SYS, mat_seal], 2, f"{HELLA_CKP}; {RB_CKP}; position: {CKP_POS}", CKP_NOTE,
             "Faulty sensor (cracks in the plastic, moisture in the winding), play in the bracket or metal "
             "filings on the tip: the engine cuts out suddenly while driving and will not restart, the rev "
             "counter stays at zero while cranking, P0335/P0336; typically when hot or in the wet, runs again "
             "after cooling down/drying. Check: connector and cable along the bell housing (chafing, oil), "
             "O-ring, sensor tip clean, bolts tight; with an ohmmeter, winding resistance across the sensor pins "
             "(compare with a new part, ~200-1000 Ohm typical for inductive sensors - not verified for this "
             "part), insulation to ground infinite.",
             pins="2", water="on the bell housing below the filter housing outlet: water from the grille and from "
                            "the fan runs down the engine, when driving on snow it is sprayed from below through "
                            "the gap between engine and radiator")
for k, s in enumerate((-1, 1), 1):
    p = TIP + R_CKP @ Vector((s * 0.017, 0, SURF + 0.004))
    hex_bolt(f"EC_Bolt_sensor_TDC_{k}", p, D_CKP, af=0.008, head=0.004, shank_r=0.0025, shank=0.012,
             washer=False, xhint=(0, 1, 0), source=RB_CKP,
             note="TDC sensor bolt (3) (renaultbook 'bolts'); quantity 2, M5 and 8 mm spanner estimated")
HEAD_END = TIP + D_CKP * (SURF + 0.030)
CKP_CONN = Vector((0.310, 0.158, 0.580))
tube("Cable_sensor_TDC", [tuple(HEAD_END), tuple(HEAD_END + Vector((0.004, 0.006, 0.014))),
                           (0.327, 0.15, 0.578), tuple(CKP_CONN + Vector((0.012, 0, 0)))], 0.003,
     source=HELLA_CKP, note="TDC sensor lead to the connector (on Hella 6PU 009 110-871 the connector is "
                            "direct/on a short cable - not verified)")
connector("Connector_sensor_TDC", tuple(CKP_CONN), (1, 0, 0), 0.016, 0.014, 0.020, 2, level=2,
          source=f"{RB_CKP}; {HELLA_CKP} (2 pins)",
          note="TDC sensor connector (2) - renaultbook; clipped into a bracket on the bell housing",
          water="on the bell housing below the filter housing; spray from below and running water - the most "
               "exposed connector for a wet-weather fault")
bm = bmesh.new()
add_box(bm, (0.304, 0.151, 0.556), (0.316, 0.165, 0.570), (0, 0, 0), I3, 0)
add_box(bm, (0.300, 0.149, 0.569), (0.320, 0.167, 0.572), (0, 0, 0), I3, 0)
finish("EC_Bracket_harness_TDC", bm, [mat_rubber], 1, RB_CKP,
       "bracket (1) from which the harness is unclipped when replacing the TDC sensor (renaultbook); shape and "
       "location estimated")
tube("Harness_to_sensor_TDC", [(0.30, 0.32, 0.57), (0.31, 0.22, 0.585), (0.30, 0.175, 0.585), (0.298, 0.158, 0.580)],
     0.004, source=RB_CKP, note="branch to the TDC sensor routed under the coolant hose, unclipped from the "
                                "bracket (1) (renaultbook)",
     faults="Chafed next to the edge of the bell housing or under the hose: intermittent TDC signal = stalling.")

# =============================================================================
# Intake manifold sensors: MAP (3 pins) and air temperature (separate, own connector)
# =============================================================================
MAPC = Vector((0.475, -0.058, 0.600))     # plenum front face (FuelLPG Intake_plenum x .475)
RMAP = frame((1, 0, 0), (0, 0, 1))
bm = bmesh.new()
add_lathe(bm, [(0, -0.020), (0.0055, -0.020), (0.0055, 0.0), (0, 0.0)], MAPC, RMAP, 16, 0)   # spigot into plenum
add_ring(bm, 0.0055, 0.0072, -0.007, -0.003, MAPC, RMAP, 16, 1)                          # O-ring
add_box(bm, (-0.015, -0.015, 0.0), (0.020, 0.015, 0.004), MAPC, RMAP, 0)                  # base with screw ear
add_box(bm, (-0.011, -0.011, 0.004), (0.011, 0.011, 0.018), MAPC, RMAP, 0)                # body
add_box(bm, (-0.009, -0.006, 0.018), (0.009, 0.006, 0.024), MAPC, RMAP, 0)                # connector socket
finish("Sensor_pressure_intake", bm, [M_SYS, mat_seal], 2, f"{RB_INTAKE}; {RB_COMP}; 3 pins: {MAP_CAT}",
       "manifold absolute pressure sensor (MAP, 3 pins: 5 V, ground, signal; OE 8200719629 per catalogue) on the "
       "front wall of the intake manifold, held by one bolt, sealed with an O-ring; access: filter housing" + POLOHA,
       "Faulty MAP, cracked O-ring or ice/water in the intake (snow sucked in by the snorkel): engine has no "
       "power or runs rich (black smoke), stalls, P0105-P0108. Check: connector, bolt, O-ring intact; with a "
       "diagnostic tool, engine off ~ ambient pressure (~100 kPa), at idle ~30-40 kPa.",
       water="the sensor is inside the manifold behind the throttle body; snow/ice sucked in by the front snorkel "
            "(inlet behind the grille) can freeze in the intake and in the MAP port")
hex_bolt("EC_Bolt_MAP", tuple(MAPC + RMAP @ Vector((0.016, 0.0, 0.004))), (1, 0, 0), af=0.007, head=0.003, shank_r=0.002,
         shank=0.010, washer=False, source=RB_INTAKE, note="MAP bolt (Torx/spanner estimated)")
connector("Connector_MAP", (0.5075, -0.058, 0.600), (-1, 0, 0), 0.020, 0.014, 0.016, 3, xhint=(0, 0, 1), level=2,
          source=f"{RB_INTAKE}; {MAP_CAT}", note="MAP connector ('intake manifold vacuum sensor connector' (5), "
                                                 "renaultbook)",
          water="under the filter housing, covered; moisture mostly from condensation")
tube("Harness_to_MAP", [(0.49, 0.08, 0.52), (0.512, 0.0, 0.56), (0.528, -0.058, 0.60), (0.517, -0.058, 0.60)],
     0.0035, note="branch to the MAP from below along the front wall of the intake manifold")
IAT = Vector((0.475, 0.012, 0.600))
bm = bmesh.new()
add_lathe(bm, [(0, -0.026), (0.003, -0.026), (0.004, -0.006), (0.0055, -0.006), (0.0055, 0.0), (0, 0.0)],
          IAT, I3, 16, 0)
add_ring(bm, 0.0055, 0.0070, -0.005, -0.002, IAT, RMAP, 16, 1)
add_lathe(bm, [(0, 0.0), (0.0085, 0.0), (0.0085, 0.003), (0.0065, 0.003), (0.0065, 0.014), (0, 0.014)],
          IAT, I3, 24, 0)
add_box(bm, (-0.007, -0.005, 0.014), (0.007, 0.005, 0.020), IAT, RMAP, 0)
finish("Sensor_temperature_air", bm, [M_SYS, mat_seal], 2, f"{RB_INTAKE}; {RB_COMP}",
       "intake air temperature sensor, separate, on the intake manifold with its own connector (6) (renaultbook); "
       "push-fit with an O-ring" + POLOHA,
       "Faulty: harder starting and running in frost, wrong mixture. Check: connector; after a cold night the "
       "diagnostic tool should show air temperature ≈ coolant temperature ≈ outside.", pins="2")
connector("Connector_temperature_air", (0.5025, 0.012, 0.600), (-1, 0, 0), 0.016, 0.012, 0.015, 2, xhint=(0, 0, 1),
          source=RB_INTAKE, note="air temperature connector (6) (renaultbook); 2 pins (NTC) estimated",
          water="under the filter housing, covered")
tube("Harness_to_temperature_air", [(0.49, 0.10, 0.52), (0.515, 0.05, 0.56), (0.522, 0.012, 0.60), (0.511, 0.012, 0.60)],
     0.003, note="branch to the air temperature sensor")

# =============================================================================
# Coolant temperature sensor: screwed in with a gasket (renaultbook); moved from the front of the water
# outlet (where it cut through the upper radiator hose) to its gearbox-side end face.
# =============================================================================
CTS = Vector((0.215, 0.126, 0.616))     # boss on top of EngineCooling Water_chamber_thermostat
RYp = frame((0, 0, 1), (1, 0, 0))
bm = bmesh.new()
add_lathe(bm, [(0, -0.012), (0.0055, -0.012), (0.0055, 0.0), (0, 0.0)], CTS, RYp, 16, 0)    # thread in the housing
add_lathe(bm, [(0, 0.0015), (0.0110, 0.0015), (0.0110, 0.0095), (0, 0.0095)], CTS, RYp, 6, 0, rot=math.pi / 6)
add_lathe(bm, [(0, 0.0095), (0.0085, 0.0095), (0.0085, 0.019), (0, 0.019)], CTS, RYp, 24, 0)
add_box(bm, (-0.008, -0.006, 0.019), (0.008, 0.006, 0.027), CTS, RYp, 0)
add_ring(bm, 0.0058, 0.0095, 0.0, 0.0015, CTS, RYp, 24, 1)                                     # gasket
finish("Sensor_temperature_fluid", bm, [M_SYS, mat_seal], 1, f"{RB_CTS}; {RB_COMP}",
       "coolant temperature sensor screwed in with a seal (renaultbook: 'seating face on the block'); in the "
       "model in a boss on top of the water chamber below the ignition coil (boss per EngineCooling L3) - "
       "location ESTIMATE. Removal: battery negative, filter housing, connector; always a new seal, clean the "
       "seating face, then top up and bleed the cooling system. Spanner size (19 mm) estimated",
       "Reads wrong (e.g. permanently cold): rich mixture, black smoke, high consumption, stalls when warm and "
       "starts badly; reads hot: will not start from cold; fan runs all the time. Check: connector; with a "
       "diagnostic tool, temperature after a night ≈ outdoor, after a drive ~90 °C and rising smoothly.", pins="?",
       water="under the filter housing by the gearbox, covered")
connector("Connector_temperature_fluid", (0.215, 0.126, 0.651), (0, 0, -1), 0.018, 0.014, 0.016, "?", level=1,
          source=RB_CTS, note="coolant temperature sensor connector (1) (renaultbook); pin count (2 or 3) not "
                              "verified",
          water="under the filter housing, covered")
tube("Harness_to_temperature_fluid", [(0.30, 0.32, 0.57), (0.26, 0.22, 0.64), (0.22, 0.15, 0.668), (0.215, 0.13, 0.666)],
     0.0035, note="branch to the coolant temperature sensor above the clutch fork and the coolant hose")

# =============================================================================
# Knock sensor (screw-in, 24 mm hex, 20 Nm, 2 pins) on the front of the block behind the dipstick
# =============================================================================
KS = Vector((0.325, -0.02, 0.47))
RX = frame((1, 0, 0), (0, 0, 1))
bm = bmesh.new()
add_lathe(bm, [(0, -0.012), (0.005, -0.012), (0.005, 0.0), (0, 0.0)], KS, RX, 16, 0)            # thread in the block
add_lathe(bm, [(0, 0.0), (0.024 / math.sqrt(3), 0.0), (0.024 / math.sqrt(3), 0.012), (0, 0.012)], KS, RX, 6, 0,
          rot=math.pi / 6)                                                                       # 24 mm across flats
add_lathe(bm, [(0, 0.012), (0.0115, 0.012), (0.0115, 0.025), (0.0060, 0.028), (0, 0.028)], KS, RX, 24, 0)
add_box(bm, (-0.006, -0.007, 0.025), (0.006, 0.007, 0.035), KS, RX, 0)                            # axial socket
finish("Sensor_knock", bm, [M_SYS], 3, f"{RB_KNOCK}; {RB_COMP}; 2 pins: {KNOCK_CAT} (Delphi AS10236)",
       "knock sensor screwed into the front wall of the block behind the oil dipstick, 24 mm hexagon; removal "
       "(renaultbook): disconnect the breather from the filter housing and the front panel, pull out the "
       "dipstick, connector (4), undo with a 24 mm socket (Emb. 1797, slotted for the cable), tighten to 20 Nm. "
       "Exactly between which cylinders - estimate",
       "Faulty or loose (not 20 Nm): the ECU retards ignition = less power, higher consumption, warning light "
       "P0325-P0330; heavy knocking on LPG under load. Check: tightening 20 Nm, connector, cable not chafed on "
       "the oil filter.",
       pins="2", water="at the front of the block behind the oil filter; water getting through the grille and from "
                      "the fan")
connector("Connector_knock", (0.368, -0.02, 0.47), (-1, 0, 0), 0.014, 0.012, 0.016, 2, level=2,
          source=f"{RB_KNOCK}; {KNOCK_CAT}", note="knock sensor connector (4) (renaultbook)",
          water="low at the front of the block: running water and spray from the grille")
tube("Harness_to_knock", [(0.380, -0.02, 0.47), (0.45, -0.035, 0.474), (0.49, -0.065, 0.49), (0.49, -0.08, 0.50)],
     0.0035, note="branch to the knock sensor under the intake manifold")

# --- oil pressure switch ------------------------------------------------------------------
OP = Vector((0.114, -0.155, 0.479))     # rear face of the block above the oil filter, beside the catalyst
RXr = frame((-1, 0, 0))
bm = bmesh.new()
add_lathe(bm, [(0, -0.011), (0.006, -0.011), (0.006, 0.0), (0, 0.0)], OP, RXr, 16, 0)
add_lathe(bm, [(0, 0.0), (0.0127, 0.0), (0.0127, 0.008), (0, 0.008)], OP, RXr, 6, 0, rot=math.pi / 6)
add_lathe(bm, [(0, 0.008), (0.010, 0.008), (0.010, 0.019), (0.004, 0.022), (0, 0.022)], OP, RXr, 24, 0)
add_box(bm, (-0.0015, -0.003, 0.020), (0.0015, 0.003, 0.027), OP, RXr, 0)
finish("Sensor_pressure_oil", bm, [M_SYS], 1, RB_COMP,
       "oil pressure switch at the rear of the block above the oil filter next to the catalytic converter, under "
       "the exhaust manifold (renaultbook per EngineCooling L3; exact location estimated); 22 mm hexagon "
       "estimated" + POLOHA,
       "Oil pressure warning light on: stop IMMEDIATELY - low oil (the car burns oil). Faulty switch or damp "
       "connector: light flickers with full oil level. Leaking switch: oil on the block.", pins="1")
connector("Connector_pressure_oil", (0.079, -0.155, 0.479), (1, 0, 0), 0.012, 0.012, 0.016, 1,
          note="oil pressure switch connector (1 wire, ground through the block) estimated",
          water="low at the rear of the block by the filter: spray from below off the front wheel, oil from the "
               "filter")
tube("Harness_to_pressure_oil", [(0.09, -0.15, 0.71), (0.0, -0.15, 0.70), (0.0, -0.155, 0.49), (0.05, -0.155, 0.479), (0.069, -0.155, 0.479)],
     0.003, note="branch to the oil pressure switch from the rear harness down behind the exhaust manifold and "
                 "catalytic converter")

# =============================================================================
# Lambda sensors: M18x1.5, 22 mm hex; upstream 4 wires, cable 450 mm (catalogue)
# =============================================================================
def lambda_sensor(name, tip, outward, level, source, note, faults, water):
    D = Vector(outward).normalized()
    R = frame(D)
    bm = bmesh.new()
    add_lathe(bm, [(0, 0), (0.006, 0), (0.006, 0.020), (0.009, 0.020), (0.009, 0.032), (0.0127, 0.032),
                   (0.0127, 0.042), (0.0085, 0.042), (0.0080, 0.062), (0.0045, 0.064), (0.0045, 0.074),
                   (0, 0.074)], tip, R, 24, 0)
    add_lathe(bm, [(0, 0.0315), (0.0127, 0.0315), (0.0127, 0.042), (0, 0.042)], tip, R, 6, 0, rot=math.pi / 6)
    add_ring(bm, 0.009, 0.0115, 0.0305, 0.032, tip, R, 24, 1)          # sealing ring under the hex
    o = finish(name, bm, [M_SYS, mat_seal], level, source, note, faults, pins="4", water=water)
    return o, Vector(tip) + D * 0.074


LH_TIP, LH_DIR = (0.075, -0.10, 0.49), (0.015, -0.03, 0.05)
_, LH_TOP = lambda_sensor(
    "Lambda_upper", LH_TIP, LH_DIR, 2, f"{RB_EXHMAN}; {RB_COMP}; 4 wires, 450 mm cable: {LAMBDA_CAT} (EPS "
                                       "1.998.095)",
    "upper (control) lambda sensor in the exhaust manifold outlet before the catalytic converter, M18x1.5, 22 mm "
    "spanner (slotted socket for the cable), 4 wires (2 heater + 2 signal), cable ~450 mm runs along the head to "
    "connector (4) (renaultbook); new sensor: high-temperature paste on the thread only" + POLOHA,
    "Slow or dead sensor, faulty heater: worse consumption and running, warning light (P0130-P0141); usually does "
    "not cause stalling by itself. Unmetered air upstream of the sensor (cracked manifold) fools it. Burning oil "
    "= the sensor gets fouled. Check: cable not melted on the exhaust manifold, connector; with a diagnostic "
    "tool, voltage oscillates 0.1-0.9 V on a warm engine.",
    "thread in the exhaust manifold at the rear; the cable runs under the water drain from the wiper area")
tube("Cable_lambda_upper", [tuple(LH_TOP), (0.085, -0.185, 0.60), (0.08, -0.198, 0.69), (0.082, -0.19, 0.725),
                            (0.085, -0.16, 0.735), (0.090, -0.142, 0.718)], 0.003,
     source=LAMBDA_CAT, note="upper lambda cable ~450 mm routed in loops along the back of the head to the "
                             "connector (renaultbook: the cable is unclipped from the head when removing the "
                             "exhaust manifold)")
clip("EC_Clamp_cable_lambda_upper", (0.08, -0.198, 0.69), (0, 0.2, 1), 0.003,
     note="lambda cable clamp on the back of the head (renaultbook: unclip the lambda cable from the head)")
connector("Connector_lambda_upper", (0.09, -0.13, 0.715), (0, -1, 0), 0.018, 0.014, 0.022, 4, xhint=(0, 0, 1),
          level=2, source=f"{RB_EXHMAN}; {LAMBDA_CAT}",
          note="upper lambda connector (4) on the back of the head (renaultbook)",
          water="at the back on the head directly under the water drain from the windscreen (wiper area): water "
               "drips onto it in rain and snowmelt; in addition, heat from the exhaust manifold dries it and it "
               "gets wet again = pin corrosion")
bm = bmesh.new()
add_box(bm, (0.098, -0.142, 0.704), (0.122, -0.118, 0.709), (0, 0, 0), I3, 0)
add_box(bm, (0.118, -0.142, 0.690), (0.122, -0.118, 0.709), (0, 0, 0), I3, 0)
finish("EC_Bracket_connector_lambda_upper", bm, [mat_rubber], 1, RB_EXHMAN,
       "upper lambda connector bracket on the back of the head (shape estimated)")
tube("Harness_to_lambda_upper", [(0.09, -0.15, 0.712), (0.092, -0.145, 0.722), (0.09, -0.142, 0.715)], 0.003,
     note="rear harness branch to the upper lambda connector")

LD_TIP, LD_DIR = (0.030, -0.060, 0.352), (-0.035, 0.040, 0.035)
_, LD_TOP = lambda_sensor(
    "Lambda_lower", LD_TIP, LD_DIR, 1, f"{RB_COMP} (a lower lambda exists); location estimated",
    "lower (diagnostic) lambda in the front pipe just behind the catalytic converter, M18x1.5, 22 mm spanner, 4 "
    "wires; exact location estimated",
    "Monitors the catalytic converter (P0420). If misfiring destroys the catalytic converter, the engine chokes "
    "and has no power - the lower sensor reveals it (oscillates the same as the upper one). Check: cable, "
    "connector.",
    "under the engine behind the catalytic converter: road spray, salt")
LD_CONN = Vector((0.0, 0.24, 0.560))
tube("Cable_lambda_lower", [tuple(LD_TOP), (-0.03, 0.02, 0.44), (-0.04, 0.12, 0.53), (-0.02, 0.21, 0.565),
                            tuple(LD_CONN + Vector((0, -0.012, 0)))], 0.003,
     note="lower lambda cable behind the engine up to the gearbox (route estimated)")
connector("Connector_lambda_lower", tuple(LD_CONN), (0, -1, 0), 0.018, 0.014, 0.022, 4, xhint=(0, 0, 1),
          note="lower lambda connector clipped into a bracket on top of the gearbox (position estimated)",
          water="on top of the gearbox behind the engine: covered, but under the drain from the wiper area")
bm = bmesh.new()
add_box(bm, (-0.012, 0.226, 0.540), (0.012, 0.250, 0.552), (0, 0, 0), I3, 0)
finish("EC_Bracket_connector_lambda_lower", bm, [mat_rubber], 1, ESTIMATE, "lower lambda connector bracket on the "
                                                                      "gearbox (estimate)")
tube("Harness_to_lambda_lower", [(0.10, 0.20, 0.71), (0.04, 0.24, 0.66), (0.0, 0.26, 0.60), (0.0, 0.252, 0.565)],
     0.003, note="rear harness branch to the lower lambda connector")

# =============================================================================
# Vehicle speed sensor (gearbox) - existence on an ABS car unverified
# =============================================================================
VS = Vector((0.20, 0.40, 0.505))     # top of GearboxExhaust Gearbox_JH3
bm = bmesh.new()
RXm = frame((0, 0, 1), (1, 0, 0))
add_lathe(bm, [(0, -0.02), (0.009, -0.02), (0.009, 0.0), (0.016, 0.0), (0.016, 0.004), (0.011, 0.004),
               (0.011, 0.030), (0, 0.030)], VS, RXm, 24, 0)
finish("Sensor_speed", bm, [M_SYS], 1, ESTIMATE,
       "speed sensor on the JH3 gearbox with flange; on a car with ABS the speed may be taken from the ABS - "
       "existence not verified",
       "No speed signal: speedometer stays still, worse idle when coasting.", pins="?")
connector("Connector_speed", (0.20, 0.40, 0.543), (0, 0, -1), 0.016, 0.014, 0.016, "?", water="on top of the gearbox")
tube("Harness_to_speed", [(0.24, 0.42, 0.63), (0.215, 0.41, 0.59), (0.20, 0.40, 0.558)],
     0.003, note="branch to the speed sensor")

# =============================================================================
# Injector connectors (positions kept on the injectors, FuelLPG owns the injectors)
# =============================================================================
CX, YC, PITCH = 0.22, (-0.215 + 0.10) / 2, 0.0755
CYL_Y = [YC + PITCH * k for k in (1.5, 0.5, -0.5, -1.5)]     # cylinder 1 at the flywheel end, as Powertrain_L2
ZY = (0.086, 0.011, -0.064, -0.140)     # centres of FuelLPG Injector_N_socket
for i, y in enumerate(CYL_Y, 1):
    connector(f"Connector_injector_{i}", (0.381, ZY[i - 1], 0.6635), (-1, 0, 0), 0.018, 0.012, 0.016, 2,
              xhint=(0, 0, 1), level=2, source=f"{RB_INTAKE} (injector connectors); position = Injector_{i}",
              note=f"petrol injector connector of cylinder {i} with wire clip; on factory LPG the signal runs "
                   "through the LPG ECU (interception harness) - for a fault on petrol only, look there too",
              faults="Loose or corroded: the cylinder misfires on petrol. Check: at idle, unplug one at a time - "
                      "revs must drop equally each time; pins free of green deposit.",
              water="under the filter housing, covered")
INJ = [(0.49, 0.12, 0.52), (0.495, 0.045, 0.60), (0.48, 0.035, 0.735), (0.40, 0.03, 0.735), (0.372, 0.0, 0.724),
       (0.372, -0.10, 0.722), (0.372, -0.19, 0.722)]
tube("Harness_injector", INJ, 0.0045, note="injector branch along the fuel rail above the connectors")
for i, y in enumerate(CYL_Y, 1):
    start = (0.372, 0.0, 0.724) if i == 1 else (0.372, ZY[i - 1], 0.722)
    mid = [(0.378, 0.05, 0.715)] if i == 1 else []
    tube(f"EC_Branch_injector_{i}", [start] + mid + [(0.385, ZY[i - 1], 0.70), (0.393, ZY[i - 1], 0.68),
                                       (0.393, ZY[i - 1], 0.6635)], 0.0025,
         note=f"short branch to the connector of injector {i}")
connector("Connector_valve_canister", (0.464, -0.176, 0.669), (0, 0, 1), 0.014, 0.012, 0.012, 2, xhint=(1, 0, 0),
          note="canister purge valve connector 2 pins estimated", water="front right under the filter housing")
tube("Harness_to_valve_canister", [(0.495, -0.20, 0.50), (0.50, -0.20, 0.62), (0.488, -0.176, 0.657), (0.464, -0.176, 0.659)], 0.003, note="branch to the canister purge valve")

# =============================================================================
# Main harness, rear branch, coil branch, clips, firewall grommet, cabin branches
# =============================================================================
TRUNK = [(0.155, 0.519, 0.822), (0.15, 0.47, 0.80), (0.18, 0.45, 0.72), (0.21, 0.43, 0.66), (0.24, 0.42, 0.63), (0.33, 0.27, 0.56), (0.40, 0.20, 0.56), (0.47, 0.14, 0.53),
         (0.49, 0.10, 0.50), (0.49, -0.08, 0.50), (0.49, -0.20, 0.50)]
tube("Harness_engine", TRUNK, 0.012,
     note="main trunk of the engine harness in a protective conduit: ECU -> over the gearbox -> in front of the "
          "intake manifold; branches to sensors and connectors; clamps on the trunk EC_Clamp_harness_*",
     faults="Insulation chafed on an edge or on the engine, which rocks on its mounting bushings: intermittent "
             "contact, stalling on bumps. Check: run a hand along the whole route, look for chafed spots, cracked "
             "wires and broken clips.")
clips_along("EC_Clamp_harness", TRUNK, (0.12, 0.30, 0.48, 0.66, 0.84), 0.012)
REAR = [(0.24, 0.42, 0.62), (0.21, 0.34, 0.74), (0.15, 0.26, 0.765), (0.10, 0.20, 0.73), (0.065, 0.08, 0.72), (0.09, -0.15, 0.71)]
tube("Harness_engine_rear", REAR, 0.008,
     note="rear branch along the head (coil, lambda sensors); the lambda leads run along the head (renaultbook)",
     faults="Leads above the exhaust manifold: insulation burnt by heat.")
tube("Harness_to_coil", [(0.10, 0.20, 0.73), (0.20, 0.20, 0.748), (0.26, 0.16, 0.745), (0.258, 0.128, 0.746),
                        (0.258, 0.1235, 0.737)], 0.004,
     note="branch to the coil connector (Connector_coil = Ignition, stands vertically on the coil); approaches "
          "from +Y clear of the towers and HT leads")

# Earth points of the harness on the front side members (renaultbook list: MAS left, MAR right).
for nm, p, path, side in (
        ("MAS", (0.60, 0.47, 0.44), [(0.24, 0.42, 0.63), (0.42, 0.38, 0.56), (0.55, 0.385, 0.47), (0.598, 0.462, 0.44)],
         "left"),
        ("MAR", (0.60, -0.47, 0.44), [(0.49, -0.20, 0.50), (0.55, -0.35, 0.47), (0.598, -0.462, 0.44)], "right")):
    sgn = 1 if p[1] > 0 else -1
    R = frame((0, -sgn, 0), (0, 0, 1))
    bm = bmesh.new()
    add_ring(bm, 0.0035, 0.009, 0.0, 0.0012, p, R, 16, 0)                      # ring terminal
    add_box(bm, (-0.003, 0.006, 0.0), (0.003, 0.018, 0.0012), p, R, 0)         # terminal tongue
    add_lathe(bm, [(0, -0.010), (0.003, -0.010), (0.003, 0.0012), (0.0058, 0.0012), (0.0058, 0.0062),
                   (0, 0.0062)], p, R, 6, 0, rot=math.pi / 6)                  # M6 bolt, 10 mm head
    finish(f"EC_Ground_point_{nm}", bm, [mat_ground], 2, RB_GND,
           f"ground point {nm} on the {side} front longitudinal member (renaultbook list of ground points); what "
           "exactly terminates there and the location on the member estimated; M6 bolt / 10 mm spanner estimated",
           "Corroded eyelet or loose bolt: sensors measure against a bad ground = nonsense values, jerking, "
           "stalling, mainly in the wet and in frost. Check: undo, clean eyelet and sheet metal bright, tighten, "
           "coat with petroleum jelly; with a voltmeter, drop between battery negative and the point while "
           "cranking below ~0.2 V.",
           water="low on the longitudinal member behind the grille: road spray and water from the grille - "
                "corrosion")
    tube(f"EC_Ground_wire_{nm}", path, 0.003, mat=mat_ground, level=1, source=RB_GND,
         note=f"harness ground wire to point {nm} (route estimated)")

# Main relay, pump relay and fuses (engine compartment fuse box left next to the battery; fuseandrelay).
for nm, xy, txt, por in (
        ("Relay_main_Er5", (0.30, 0.46), "engine management main relay Er5 (35 A); protected by fuse Ef11 25 A",
         "Faulty main relay: engine cuts out suddenly, warning light, everything comes back after a while; ECU "
         "without power. Check: swap with the same type from another position and try; socket contacts free of "
         "corrosion."),
        ("Relay_pump_Er3", (0.34, 0.46), "fuel pump relay Er3 (20 A)",
         "Faulty pump relay: on petrol the engine cuts out or will not run, on LPG it may run. Check: after "
         "switching on the ignition, listen for the pump buzzing for 1-2 s; swap the relay.")):
    bm = bmesh.new()
    add_box(bm, (xy[0], xy[1], 0.68), (xy[0] + 0.03, xy[1] + 0.03, 0.71), (0, 0, 0), I3, 0)
    add_box(bm, (xy[0] + 0.012, xy[1] - 0.002, 0.700), (xy[0] + 0.018, xy[1], 0.708), (0, 0, 0), I3, 0)  # pull tab
    finish(nm, bm, [mat_relay], 2, FUSE,
           txt + "; in the engine bay fuse box on the left next to the battery under a plastic cover "
                 "(fuseandrelay)"
           + POLOHA, por, water="under the fuse box cover front left: water under the cover during washing and in "
                               "snow")
for nm, x, txt in (("Fuse_Ef11", 0.38, "25 A main relay fuse (Ef11)"),
                   ("Fuse_Ef13", 0.39, "15 A engine management system fuse (Ef13)")):
    bm = bmesh.new()
    add_box(bm, (x, 0.50, 0.68), (x + 0.006, 0.52, 0.70), (0, 0, 0), I3, 0)
    finish(nm, bm, [mat_pin], 2, FUSE, txt + POLOHA,
           "Blown fuse: engine will not run or cuts out. Check: pull it out with the pliers from the cover and "
           "look at the wire.")

# Firewall grommet: lathe along X through the bulkhead (front face X = -0.58).
GR = Vector((-0.58, 0.64, 0.75))
bm = bmesh.new()
add_lathe(bm, [(0, -0.020), (0.030, -0.020), (0.030, -0.012), (0.022, -0.012), (0.022, 0.0), (0.031, 0.0),
               (0.031, 0.006), (0.022, 0.006), (0.013, 0.034), (0, 0.034)], GR, frame((1, 0, 0)), 24, 0)
finish("Grommet_bulkhead", bm, [mat_rubber], 1, ESTIMATE,
       "rubber harness grommet through the bulkhead into the cabin with a boot on the engine side" + POLOHA,
       "Water leaking around the grommet (slipped or perished boot) onto the connectors under the dashboard and "
       "wet carpet on the passenger side. Check: boot seated all round, carpet dry.",
       water="on the bulkhead below the wiper area: water from the windscreen runs here")
tube("Harness_to_cabin", [(0.235, 0.519, 0.822), (0.20, 0.46, 0.79), (0.17, 0.42, 0.76), (0.15, 0.40, 0.745), (0.0, 0.38, 0.76),
                          (-0.25, 0.50, 0.78), (-0.45, 0.60, 0.76), (-0.56, 0.64, 0.75), (-0.60, 0.64, 0.75)], 0.010, note="harness ECU -> bulkhead -> cabin (pedal, "
                                                                                                                           "OBD, immobiliser, interior fuses)")
# Accelerator pedal module (OE 180022703R): connector on top of the module near the firewall (InteriorLights L3).
tube("Harness_pedal_accelerator", [(-0.60, 0.64, 0.75), (-0.65, 0.60, 0.86), (-0.665, 0.45, 0.865), (-0.70, 0.28, 0.82),
                            (-0.69, 0.28, 0.71), (-0.65, 0.285, 0.69), (-0.638, 0.29, 0.688)], 0.004,
     note="to the accelerator pedal module (Interior Pedal_accelerator): over the pedal box and pedals, then down "
          "to the connector on the top side of the module; two pedal position potentiometers",
     faults="Faulty pedal potentiometer or connector: throttle does not respond, limp mode, faults P2135/P2138. "
             "Check: connector on the pedal module; with a diagnostic tool, both pedal tracks smooth.")
connector("Connector_pedal_accelerator", (-0.63, 0.29, 0.672), (0, 0, -1), 0.022, 0.014, 0.016, 6, xhint=(1, 0, 0), level=2,
          source=f"{HELLA_PEDAL} (Hella 6PV 009 978-821, Logan II, 6 pins); position on the pedal module OE "
                 "180022703R per InteriorLights L3 (catalogue)",
          note="accelerator pedal module connector on top of the module by the bulkhead (2 potentiometers: 2 x "
               "supply, 2 x ground, 2 x signal = 6 pins)",
          faults=CONN_FAULTS, water="in the cabin high up by the bulkhead: water that leaked in through the "
                                     "grommet or from the ventilation runs down the bulkhead")
tube("Harness_OBD", [(-0.60, 0.64, 0.75), (-0.65, 0.60, 0.85), (-0.70, 0.40, 0.875), (-0.70, 0.0, 0.862),
                    (-0.71, -0.26, 0.76), (-0.74, -0.30, 0.60), (-0.95, -0.30, 0.56), (-1.04, -0.30, 0.565),
                    (-1.06, -0.30, 0.575)], 0.004, source=f"OBD point: {KLAVKARR}; route estimated",
     note="to OBD_socket (Interior, 16 pins SAE J1962) low in the passenger stowage compartment under a flap "
          "(klavkarr); runs behind the dashboard above the pedals between bulkhead and dashboard, into the socket "
          "from below; the harness carries +12 V (pin 16), grounds (4, 5) and diagnostic lines (CAN 6/14, "
          "possibly K 7) - EOBD standard, pin assignment on this car not verified; route estimated",
     faults="Adapter does not communicate: blown socket fuse (in the cabin), wires torn out behind the socket. "
             "Check: there should be 12 V on pin 16 against 4.")
tube("Harness_fuel_pump", [(-0.60, 0.64, 0.75), (-0.63, 0.67, 0.70), (-0.75, 0.67, 0.40), (-1.0, 0.675, 0.246),
                                  (-1.75, 0.675, 0.246), (-1.84, 0.55, 0.40), (-1.95, 0.35, 0.41), (-2.05, 0.205, 0.405)],
     0.004, note="pump supply from relay Er3: under the carpet along the left sill beside the seat runner, under "
                 "the seat to the module in the tank (route estimated)")
connector("Connector_fuel_pump", (-2.05, 0.19, 0.396), (0, 0, -1), 0.028, 0.016, 0.014, 4, xhint=(1, 0, 0),
          source=RB_TANK, note="pump module connector under the seat (renaultbook: unplugged when removing the "
                               "tank); 4 pins (pump + float) estimated",
          faults=CONN_FAULTS + " Also at the pump: corroded connector = pump runs slower, engine without power.",
          water="under the rear bench seat: dry, unless it leaks through the floor")

# =============================================================================
# checks, save, clash check against the assembled car, renders
# =============================================================================
objs = list(col.objects)
counts = {}
for o in objs:
    counts[o["level"]] = counts.get(o["level"], 0) + 1
print("ENGINE_CONTROL L3 objects", len(objs), "by level", dict(sorted(counts.items())))

c.save(os.path.join(ROOT, "parts", "EngineControl_L3.blend"))
OWN = {o.name for o in objs}

# --- append the rest of the car (only for the clash check and render context; nothing is saved) ---
CAR = os.path.join(ROOT, "dacia-logan.blend")
with bpy.data.libraries.load(CAR) as (src, dst):
    dst.objects = [n for n in src.objects if n not in OWN]
import glob  # noqa: E402
for f in sorted(glob.glob(os.path.join(ROOT, "parts", "*_L3.blend"))):
    if os.path.basename(f) == "EngineControl_L3.blend":
        continue
    with bpy.data.libraries.load(f) as (src2, dst2):
        dst2.objects = list(src2.objects)
    newer = [o for o in dst2.objects if o is not None and o.type in {"MESH", "CURVE"} and o.get("system") != S]
    systems = {o.get("system") for o in newer}
    dst.objects = [o for o in dst.objects if o is not None and o.get("system") not in systems] + newer
    print("CONTEXT from", os.path.basename(f), sorted(s for s in systems if s))
ctx = c.collection("Context")
grey = c.material("Context_grey", (0.62, 0.62, 0.62, 1.0))
others = []
for o in dst.objects:
    if o is None or o.type not in {"MESH", "CURVE"}:
        continue
    if o.get("system") == S:           # the old L2 copies of this system
        continue
    ctx.objects.link(o)
    others.append(o)

dg = bpy.context.evaluated_depsgraph_get()


def world_bvh(o):
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world
    vs = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    if not vs or not polys:
        return None, None
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    return BVHTree.FromPolygons(vs, polys), (lo, hi)


mine = {o.name: world_bvh(o) for o in objs}
theirs = {o.name: world_bvh(o) for o in others}
lines = []
for a, (ta, ba) in sorted(mine.items()):
    if ta is None:
        continue
    for b, (tb, bb) in theirs.items():
        if tb is None or any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
            continue
        hits = ta.overlap(tb)
        if hits:
            lines.append(f"{a} x {b} ({bpy.data.objects[b].get('system', '?')}): {len(hits)} intersection(s)")
own_lines = []
names = sorted(n for n in mine if mine[n][0] is not None)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        (ta, ba), (tb, bb) = mine[a], mine[b]
        if any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
            continue
        if ta.overlap(tb):
            own_lines.append(f"{a} x {b}")
out_dir = os.path.join(ROOT, "measurements", "L3_EngineControl")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "collisions.txt"), "w", encoding="utf-8") as f:
    f.write("# Collisions of Engine_control L3 with other systems (BVH, dacia-logan.blend)\n")
    f.write("\n".join(lines) + "\n\n# Within the package (intentional: connector in socket, cable in sensor)\n")
    f.write("\n".join(own_lines) + "\n")
print("COLLISION with others:", len(lines))
for ln in lines:
    print("COLLISIONS", ln)

# --- renders: own parts in colour, the rest of the car grey ---------------------------------
for o in others:
    if o.data is not None:
        o.data.materials.clear()
        o.data.materials.append(grey)
scene = bpy.context.scene
try:
    scene.render.engine = "BLENDER_WORKBENCH"
except TypeError:
    pass
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_cavity = True


def render_view(fname, centre, dist, view, lens=35, size=1200, hide_sys=(), hide_names=(), show_only=None,
                hide_own=()):
    hidden = []
    for o in objs:
        if o.name.startswith(tuple(hide_own)) and not o.hide_render:
            o.hide_render = True
            hidden.append(o)
    for o in others:
        hide = (o.get("system") in hide_sys or o.name in hide_names
                or (show_only is not None and o.name not in show_only))
        if hide and not o.hide_render:
            o.hide_render = True
            hidden.append(o)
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
    scene.render.filepath = os.path.join(ROOT, "renders", fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for o in hidden:
        o.hide_render = False


BODY = ("Body", "Glass", "Lighting", "Wheels", "Front_axle", "Brakes", "Steering")
AIR = {"Air_filter_housing", "Air_filter_element", "Intake_snorkel", "Air_filter_outlet", "Bonnet",
       "Intake_inlet_grille", "Dashboard"}
render_view("EngineControl_L3.png", (0.15, 0.15, 0.58), 1.9, (1.0, -0.7, 1.0), hide_sys=BODY, hide_names=AIR)
render_view("EngineControl_L3_TDC.png", (0.32, 0.13, 0.53), 0.40, (0.55, 0.9, 0.75), hide_sys=BODY,
            hide_names=AIR | {"Gearbox_JH3", "Mount_gearbox_left", "Battery", "Battery_bracket",
                              "Fusebox_engine", "Fusebox_engine_cover", "Ground_strap_gearbox",
                              "Ground_strap_engine", "Ignition_coil", "Cable_clutch", "Release_fork_clutch",
                              "Hose_upper"},
            hide_own=("Throttle_body", "EC_Seal_throttle", "EC_Bolt_throttle", "Connector_throttle",
                      "Harness_to_throttle", "ECU", "EC_ECU", "Connector_ECU", "Relay_", "Fuse_", "Harness_to_cabin",
                      "EC_Ground_wire_MAS", "Harness_to_speed"))
render_view("EngineControl_L3_knock.png", (0.35, -0.03, 0.45), 0.40, (1.0, 0.15, 0.25), hide_sys=BODY,
            hide_names=AIR | {"Intake_plenum", "Radiator", "Fan", "Fan_cover", "Alternator",
                              "Accessory_belt"} | {f"Intake_runner_{i}" for i in range(1, 5)})
render_view("EngineControl_L3_intake.png", (0.43, 0.02, 0.66), 0.45, (0.8, -0.6, 1.0), hide_sys=BODY, hide_names=AIR)
render_view("EngineControl_L3_ECU.png", (0.20, 0.52, 0.66), 0.75, (0.7, -0.5, 0.8), hide_sys=BODY, hide_names=AIR)
render_view("EngineControl_L3_lambda.png", (0.06, -0.06, 0.55), 0.55, (-1.0, -0.45, 0.55), hide_sys=BODY,
            hide_names=AIR | {"Heat_shield_manifold", "Hose_heater_supply", "Hose_heater_outlet",
                              "Hose_vacuum_booster", "Link_engine_rear"})
render_view("EngineControl_L3_cabin.png", (-0.82, 0.12, 0.64), 1.25, (-0.55, -0.75, 0.9), hide_sys=BODY,
            hide_names=AIR | {"Centre_console"},
            show_only={o.name for o in others if o.get("system") == "Interior"
                       and o.name.split(".")[0] not in {"Centre_console", "Dashboard", "Steering_wheel", "Steering_column"}})
print("ENGINE_CONTROL L3 OK")
