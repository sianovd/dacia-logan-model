"""Level 3: interior and lighting of the Dacia Logan MCV II estate (K52, 2014, LHD), repair detail.

Systems built here: Interior, Lighting (common.PACKAGES["InteriorLights"]).
Self-contained: the body surface helpers (plan lines of the front and rear faces, tailgate surface,
floor heights) are copied from Body_L2.py so the lamps and seats sit where the L2 body has them;
nothing is loaded from the L2 .blend. Object names of the L2 parts are kept; new parts are named after
the part they belong to (Headlamp_L_cap_H4, Light_rear_R_bracket_bulbs, ...).

Run:  blender -b --factory-startup --python scripts/InteriorLights_L3.py
Out:  parts/InteriorLights_L3.blend, renders/InteriorLights_L3*.png

Sources (with what each gave; also reference/L3_InteriorLights.csv, status/L3_InteriorLights.md):
- Dacia handbook Sandero/Logan/Logan MCV NU 993-8 (FR), HANDBOOK below:
  p. 1.42-1.43 driving-position legend LHD (25 handbrake, 26 LPG control, 27 gear lever, 13 glove box,
  33 beam-height control, 34 bonnet release, 38 fuse flap = last item, at the driver's outer end);
  p. 1.13 steering wheel height adjustment by lever 1; p. 3.24-3.25 rear bench: cushion A tilts forward,
  backrest B or C folds (split by version); p. 3.31 luggage cover of the estate: rigid shelf A + soft
  roll B with handle 1; p. 5.15-5.24 bulbs: headlamp H4 anti-UV, indicator PY21W (holder 1/4 turn),
  front fog H16LL, estate rear lamp: lift trim flap 17, screw 19, press tab 20, lamp out from outside,
  bulbs 22 P21/5W (tail/stop), 23 PY21W, 24 P21W (reverse), 25 P21W (fog); third brake light P21W
  through the boot (tabs 27); plate lamps W5W (unclip with flat screwdriver); side repeaters W5W;
  p. 5.25 courtesy light W5W, boot light W5W; p. 5.27-5.31 cabin fuse box behind flap A (fuse puller on
  its back), fuse A = LPG cut-off, 19 injection/instrument panel, 34 diagnostic socket + radio, 33 lighter.
  The handbook edition is 2016+ (phase 2): the headlamp of a 2014 phase-1 car has no DRL bulb, so the
  side light is taken as W5W (bulb catalogues for Logan II 2012-2020); front fog bulb type is phase-2.
- klavkarr.com: OBD socket of the Logan 2 (2012-2016) at the bottom of the passenger glove box.
- SAE J1962: OBD-II socket, 16 pins in two rows of 8, D-shaped shroud.
- winparts.co.uk Meat & Doria 83700 = OE 180022703R accelerator pedal set for Logan II D4F 732/734:
  2 mounting bores, oval 6-pin connector, LHD.
- winparts.ie Depo 553-1902R-UE = OE 265502081R rear lamp Logan MCV II 02.2013->: P21W, PY21W, P21/5W.
- Serbian/Dutch Logan MCV brochures (cdn.group.renault.com): front fog lamps come with Laureate, not
  Ambiance - the car's trim is unknown, so the fog lamps are modelled and flagged as open.
Where no drawing exists, shape and position are estimates fitted to the L2 body, and the tags say so.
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
PKG = "InteriorLights"
HANDBOOK = "https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf"
EST = "estimate from photographs of the Logan II, fitted to the Body_L2 body"
S_POSTE = f"{HANDBOOK} pp. 1.42-1.43 (Poste de conduite direction a gauche, legend 1-38)"
S_BULB_F = f"{HANDBOOK} p. 5.15-5.16 (feux avant: H4 anti U.V., PY21W holder 1/4 turn, bulb cover)"
S_BULB_R = (f"{HANDBOOK} p. 5.21-5.22 (version break: tapis 17, vis 19, languette 20, P21/5W, PY21W, P21W, P21W; "
            "3e feu stop P21W through the boot)")
S_REAR_OE = ("https://www.winparts.ie/car-lights/lighting/car-lighting/tail-light/c29/combination-rearlight-553-1902r-ue-depo/"
             "p1327273.html (OE 265502081R, Logan MCV II od 02.2013, P21W/PY21W/P21/5W)")
S_PEDAL = ("https://winparts.co.uk/sensors-electronics/pedals/accelelator-pedal/c1647/accelerator-pedal-set/p1764482.html "
           "(Meat&Doria 83700 = OE 180022703R, Logan II D4F 732/734: 2 mounting holes, oval 6-pin connector, LHD)")
S_OBD = "https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1 (bottom of the passenger glove box)"
S_J1962 = "SAE J1962 (OBD-II socket: 16 pins in two rows of 8, D shape)"
S_FUSE = (f"{HANDBOOK} p. 1.43 (38 Trappe a fusibles = last item of the legend, outer end of the dashboard by the "
          "driver) and p. 5.27-5.31 (trappe A, fuse puller on its back, fuses A LPG, 19 injection, 34 diagnostic "
          "socket)")
S_FOG = ("https://cdn.group.renault.com/dac/rs/katalog/logan_mcv_i_mcv_stepway.pdf.asset.pdf/23eb8d2990.pdf (fog "
         "lamps only on Laureate); type H16LL: " + HANDBOOK + " p. 5.17 (2016+ edition)")
SIDES = ((1, "L"), (-1, "R"))   # L = +Y (driver side, LHD), R = -Y

c.reset_scene()
GROUP = ("Interior", "Lighting")
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
M_METAL = c.material("L3_metal", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
M_RUBBER = c.material("L3_rubber", (0.04, 0.04, 0.04, 1.0), roughness=0.9)
M_CONN = c.material("L3_connector", (0.55, 0.10, 0.65, 1.0), roughness=0.5)
M_BULB = c.material("L3_bulb", (1.0, 0.90, 0.55, 1.0), roughness=0.2)
M_LENS_CLEAR = c.material("L3_glass_svetla", (0.85, 0.90, 0.95, 1.0), roughness=0.1)
M_LENS_RED = c.material("L3_glass_red", (0.75, 0.05, 0.05, 1.0), roughness=0.2)
M_LENS_AMBER = c.material("L3_glass_orange", (0.95, 0.50, 0.05, 1.0), roughness=0.2)
M_TRIM = c.material("L3_cal_ouneni", (0.30, 0.30, 0.32, 1.0), roughness=0.8)
M_SEAT = c.material("L3_upholstery_seats", (0.12, 0.12, 0.14, 1.0), roughness=0.9)
HIGHLIGHT = c.material("Interior_highlighted_part", (0.95, 0.15, 0.55, 1.0))
M_WARN = c.material("L3_warning_light", (1.0, 0.65, 0.0, 1.0), roughness=0.2)

# --- Body geometry copied from BodyGlass_L3.py (same values, so the parts fit that body) -----------
def bp_x(px):
    """Blueprint pixel column -> model X (BodyGlass_L3: Logan MCV 2013 side view, scaled by the wheelbase)."""
    if px >= 1466:
        return (px - 1466) * 0.818 / 321
    if px >= 413:
        return (px - 1466) * 2.634 / 1053
    return -2.634 + (px - 413) * 1.042 / 395


def bp_z(py):
    return (621 - py) * 1.550 / 613


def bp(pts):
    return [(bp_x(a), bp_z(b)) for a, b in pts]


FX = c.FRONT_OVERHANG
RX = -(c.WHEELBASE + c.REAR_OVERHANG)
HW = c.WIDTH / 2
FIREWALL_X = -0.58               # firewall front face; the plate is 15 mm thick towards the cabin
FIREWALL_IN = FIREWALL_X - 0.015
FLOOR_TOP = 0.24
RAISED = 0.445
TUN_HW, TUN_TOP = 0.15, 0.40
BOOT_FLOOR = 0.515
SCREEN_BASE = (-0.215, 1.040)    # windscreen bottom edge (BodyGlass_L3, blueprint)
SCREEN_TOP = (-1.005, 1.450)
DOOR_B = -1.459                  # B-pillar / front door rear edge
GATE_REAR = -3.625
GLASS_TOP_Z, GLASS_BOT_Z = bp_z(58), bp_z(202)
PLATE = (0.28, 0.705, 0.865)
STOP3 = Vector((bp_x(175) + 0.025, 0.0, GLASS_TOP_Z + 0.022))   # spoiler opening of the third brake light
HL_OUTLINE = bp([(1605, 268), (1610, 292), (1650, 332), (1700, 347), (1760, 352), (1760, 262), (1700, 256)])
HL_Y0, HL_Y1 = 0.385, 0.855      # headlamp opening (BodyGlass_L3)
RL_Z0, RL_Z1, RL_XF = 0.811, 1.158, -3.33   # rear lamp opening in the quarter panel (BodyGlass_L3)
RAIL_PROFILE = bp([(1000, 29), (950, 20), (900, 14), (800, 8), (650, 8), (500, 12), (400, 16), (300, 23),
                   (250, 31)])
ROOF = [(-1.00, 1.452), (-1.165, 1.466)] + [(x, min(c.HEIGHT, z - 0.031)) for x, z in RAIL_PROFILE[1:]] + [
    (-3.075, 1.462)]
RD_TOP = (-2.709, 0.60, 0.700)   # rear damper top mount (RearBrakesWheels_L3 / BodyGlass_L3 tower)
COL_JOINT = Vector((-0.59, 0.32, 0.53))       # INTERFACES.md: upper column meets Chassis intermediate shaft
OBD_POS = Vector((-1.06, -0.30, 0.61))        # INTERFACES.md
LPG_POS = Vector((-1.30, 0.045, 0.47))        # INTERFACES.md
PEDAL_PAD = Vector((-0.95, 0.30, 0.40))       # INTERFACES.md
ACC_CONN = Vector((-0.63, 0.29, 0.672))       # EngineControl_L3 Connector_pedal_accelerator (plugs in from above)


def interp(pts, x):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if x1 <= x <= x0:
            return z0 + (z1 - z0) * (x0 - x) / (x0 - x1) if x0 != x1 else z0
    return pts[0][1] if x > pts[0][0] else pts[-1][1]


def W(x, z):
    w = HW - 0.30 * (z - 0.75) ** 2
    if x > FX - 0.24:
        w = min(w, HW * math.sqrt(max(0.0, (FX - x) / 0.24)))
    if x < RX + 0.22:
        w = min(w, HW * math.sqrt(max(0.0, (x - RX) / 0.22)))
    return w


def xf(y):
    return FX - 0.24 * min(1.0, abs(y) / HW) ** 2


def xr(y):
    return RX + 0.22 * min(1.0, abs(y) / HW) ** 2


def gate_xc(z):
    if z <= 0.98:
        return GATE_REAR
    if z <= GLASS_BOT_Z:
        return GATE_REAR + (bp_x(50) - GATE_REAR) * (z - 0.98) / (GLASS_BOT_Z - 0.98)
    return bp_x(50) + (bp_x(170) - bp_x(50)) * (z - GLASS_BOT_Z) / (GLASS_TOP_Z - GLASS_BOT_Z)


def gate_x(y, z):
    t = min(1.0, max(0.0, (z - 1.0) / 0.45))
    return gate_xc(z) + (0.16 - 0.06 * t) * min(1.0, abs(y) / HW) ** 2


def roof_z(x, y=0.0):
    return interp(ROOF, x) - 0.035 * (y / 0.585) ** 2


# --- bmesh building blocks ---------------------------------------------------------------------
def add_plate(bm, pts, t, n=None):
    pts = [Vector(p) for p in pts]
    if n is None:
        n = Vector((0, 0, 0))
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            n += Vector(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
    n = Vector(n).normalized() * t
    a = [bm.verts.new(p) for p in pts]
    b = [bm.verts.new(p + n) for p in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], a[j], b[j], b[i]))


def add_prism(bm, pts_xz, y0, y1):
    """Side-view (X, Z) profile extruded across Y."""
    add_plate(bm, [(x, y0, z) for x, z in pts_xz], y1 - y0, (0, 1, 0))


def add_prism_x(bm, pts_yz, x0, x1):
    """Front-view (Y, Z) profile extruded along X."""
    add_plate(bm, [(x0, y, z) for y, z in pts_yz], x1 - x0, (1, 0, 0))


def add_box(bm, center, size, tilt_deg=0.0, axis="Y"):
    m = (Matrix.Translation(center) @ Matrix.Rotation(math.radians(tilt_deg), 4, axis)
         @ Matrix.Diagonal((*size, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_rod(bm, p0, p1, r, segments=16, r2=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    m = Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r,
                          radius2=r if r2 is None else r2, depth=d.length, matrix=m)


def add_bolt(bm, p, direction, d=0.006, head=0.010, length=0.02):
    """Hex bolt: head across flats `head` sitting at p, shank of diameter d going along direction."""
    p, n = Vector(p), Vector(direction).normalized()
    add_rod(bm, p, p + n * 0.6 * d, head / math.sqrt(3), 6)
    add_rod(bm, p + n * 0.6 * d, p + n * length, d / 2, 8)


def add_lathe(bm, prof, origin, axis, seg=24):
    """Solid of revolution: prof = [(t along axis, r)], closed with caps at both ends."""
    o, a = Vector(origin), Vector(axis).normalized()
    q = a.to_track_quat("Z", "Y")
    rings = []
    for t, r in prof:
        rings.append([bm.verts.new(o + a * t + q @ Vector((r * math.cos(2 * math.pi * i / seg),
                                                            r * math.sin(2 * math.pi * i / seg), 0)))
                      for i in range(seg)])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def add_torus(bm, centre, normal, R, r, seg=40, seg2=10):
    q = Vector(normal).to_track_quat("Z", "Y")
    rows = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rows.append([bm.verts.new(Vector(centre) + q @ Vector((
            (R + r * math.cos(2 * math.pi * j / seg2)) * math.cos(a),
            (R + r * math.cos(2 * math.pi * j / seg2)) * math.sin(a),
            r * math.sin(2 * math.pi * j / seg2)))) for j in range(seg2)])
    for i in range(seg):
        for j in range(seg2):
            i2, j2 = (i + 1) % seg, (j + 1) % seg2
            bm.faces.new((rows[i][j], rows[i2][j], rows[i2][j2], rows[i][j2]))


def add_loft(bm, sections):
    """Closed solid through a list of closed cross-sections (same point count), capped at both ends."""
    rings = [[bm.verts.new(Vector(p)) for p in sec] for sec in sections]
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def rrect(cu, cv, hu, hv, r, n=3):
    """Rounded rectangle outline (u, v) centred at (cu, cv), half sizes hu, hv, corner radius r."""
    pts = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        a0 = math.pi / 2 * k
        for i in range(n + 1):
            a = a0 + math.pi / 2 * i / n
            pts.append((cu + sx * (hu - r) + r * math.cos(a), cv + sy * (hv - r) + r * math.sin(a)))
    return pts


def make(name, bm, system, note="", faults="", source=EST, level=1, mat=None, bevel=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])
    if bevel:
        m = obj.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 3
        m.limit_method = "ANGLE"
    c.tag(obj, system, level, source, note, faults)
    return obj


def part(name, system, builder, note="", faults="", source=EST, level=1, mat=None, bevel=0.0):
    bm = bmesh.new()
    builder(bm)
    return make(name, bm, system, note, faults, source, level, mat, bevel)


def add_to(obj, builder):
    """Append more geometry to obj's mesh (after its boolean cuts, so the cuts stay on one closed solid)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    builder(bm)
    bm.to_mesh(obj.data)
    bm.free()


def bool_with(obj, builder, op="DIFFERENCE"):
    bm = bmesh.new()
    builder(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("_rust")
    bm.to_mesh(me)
    bm.free()
    tool = bpy.data.objects.new("_rust", me)
    bpy.context.scene.collection.objects.link(tool)
    mod = obj.modifiers.new("Bool", "BOOLEAN")
    mod.object = tool
    mod.operation = op
    obj.modifiers.move(obj.modifiers.find(mod.name), 0)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool)
    bpy.data.meshes.remove(me)


WATER = ("How water gets to the electrics in the cabin: blocked drains of the water channel under the windscreen, "
         "leaking windscreen bonding or bulkhead grommet – water drips under the dashboard onto the fuse box and "
         "connectors.")

# =============================================================================================
# INTERIOR - dashboard, cluster, glove box, fuse flap
# =============================================================================================
# Side profile: the top runs forward under the windscreen to just behind the plenum cover (BodyGlass_L3:
# glass base (-0.215, 1.040), plenum up to X -0.312), staying under the glass line and over the heater air
# intake (Air_intake_heater, top Z 0.98); the lower front edge
# stays above the harness that Engine_control routes behind the dash (Z ~0.87 at X -0.70).
DASH = [(-0.325, 1.06), (-0.60, 1.075), (-0.92, 1.075), (-1.10, 1.00), (-1.16, 0.90), (-1.13, 0.73), (-0.97, 0.69),
        (-0.80, 0.79), (-0.72, 0.905), (-0.60, 0.93), (-0.43, 0.99), (-0.325, 1.00)]
DASH_HW = 0.60                   # ends at the inner door trims (front doors from Y 0.611, BodyGlass_L3)


def dash(bm):
    add_prism(bm, DASH, -DASH_HW, DASH_HW)


def vents(bm):
    # side air vents (handbook 1, 11) and centre vents (7): round outer, rectangular centre
    for s in (1, -1):
        add_lathe(bm, [(0, 0.035), (0.02, 0.035)], (-1.12, s * 0.56, 0.94), (-1, 0, 0), 20)
    add_box(bm, (-1.12, 0, 0.94), (0.03, 0.20, 0.06))


dk = part("Dashboard", "Interior", dash,
          "dashboard across the full width (profile from the bottom of the windscreen to the knees), cut-outs for "
          "the instrument cluster, glove box and centre panel; side and centre vents (handbook 1, 7, 11); shape "
          "estimated. Under it from the left: fuse box behind a flap (38), pedals, harness from the bulkhead "
          "grommet; on the right the glove box with the OBD socket. Removing the whole dashboard is a day's work "
          "(airbag, column) - not needed for the OBD or the fuses.",
          "Under it are the cabin fuse box (flap at the outer end on the left, handbook 38), harness connectors "
          "and control units. " + WATER, source=EST + "; vents and items according to " + S_POSTE, mat=M_TRIM)
bool_with(dk, lambda bm: add_box(bm, (-1.10, -0.41, 0.715), (0.14, 0.36, 0.17)))   # glove-box opening
bool_with(dk, lambda bm: add_box(bm, (-1.10, 0.37, 0.95), (0.12, 0.34, 0.14)))     # cluster recess
bool_with(dk, lambda bm: add_box(bm, (-1.13, 0.0, 0.80), (0.10, 0.22, 0.13)))      # centre panel (radio, heater)
bool_with(dk, lambda bm: add_box(bm, (-1.10, 0.53, 0.78), (0.12, 0.13, 0.11)))     # fuse-box opening
add_to(dk, vents)

CLUSTER_X = -1.065


def cluster(bm):
    add_box(bm, (CLUSTER_X + 0.03, 0.37, 0.95), (0.06, 0.32, 0.13))                 # housing
    for y, r in ((0.45, 0.050), (0.31, 0.050)):                                       # rev counter, speedo
        add_lathe(bm, [(0, r), (0.008, r)], (CLUSTER_X, y, 0.955), (-1, 0, 0), 32)
    add_box(bm, (CLUSTER_X - 0.002, 0.37, 0.92), (0.004, 0.05, 0.025))               # LCD (fuel, trip)
    add_box(bm, (CLUSTER_X + 0.07, 0.37, 0.905), (0.03, 0.04, 0.02))                  # connector at the back


part("Instrument_cluster", "Interior", cluster,
     "instrument cluster (handbook 4 Tableau de bord): rev counter on the left, speedometer on the right, in the "
     "middle the LCD of the trip computer and petrol level; warning lamps in the ring and between the gauges; one "
     "connector at the back; held by 2 Torx screws behind a cover (estimate). On the LPG version the LPG level is "
     "shown only by the switch on the console. Gauge layout estimated.",
     "Engine warning lamp on – read the faults via OBD (Vgate adapter into the socket in the glove box). Cluster "
     "not lit: fuse 19 (injection, dashboard) or 31 in the cabin.", source=EST + "; fuses " + S_FUSE)
part("Engine_warning_light", "Interior",
     lambda bm: add_lathe(bm, [(0, 0.006), (0.003, 0.006)], (CLUSTER_X - 0.003, 0.37, 0.985), (-1, 0, 0), 12),
     "engine fault warning lamp (orange engine symbol, EOBD/MIL) in the instrument cluster between the gauges; "
     "exact position in the cluster estimated. It should light when the ignition is switched on and go out after "
     "starting.",
     "Lit permanently = the ECU has stored an emissions fault (e.g. with stalling or loss of power): Vgate "
     "adapter into the OBD socket in the glove box and read the codes. Flashing = misfiring, which destroys the "
     "catalytic converter – do not drive hard. Not lit at all when the ignition is switched on = faulty "
     "bulb/cluster, the check does not work.",
     source=EST, mat=M_WARN)

# fuse box flap (handbook 38, last legend item = outer driver-side end of the dashboard)
FUSE_C = Vector((-1.125, 0.53, 0.78))
part("Flap_fusebox", "Interior",
     lambda bm: (add_plate(bm, [(FUSE_C.x, 0.47, 0.735), (FUSE_C.x, 0.59, 0.735), (FUSE_C.x, 0.59, 0.83),
                                (FUSE_C.x, 0.47, 0.83)], 0.006, (-1, 0, 0)),
                 add_box(bm, (FUSE_C.x - 0.004, 0.475, 0.78), (0.004, 0.012, 0.03)),      # notch 1 to lever
                 add_box(bm, (FUSE_C.x + 0.012, 0.53, 0.79), (0.012, 0.03, 0.06))),       # fuse puller on its back
     "cabin fuse box flap (handbook: 38 Trappe a fusibles, p. 5.27 trappe A) at the outer end of the dashboard by "
     "the driver's feet; prise off at notch 1, there is a fuse puller on the back of the flap. Behind it the fuse "
     "box (Electrics system): A cut-off of the LPG circuit / LPG+petrol, 19 injection and dashboard, 34 "
     "diagnostic socket and radio, 33 lighter, 18 brake lights. Side according to the order of the legend; exact "
     "position estimated.",
     "OBD adapter not working (Vgate not lit): fuse 34. Car does not run on LPG: fuse A (and the LPG fuse in the "
     "engine compartment, box B). Brake lights not lit: fuse 18. Pull it out with the puller from the back of the "
     "flap, a broken wire = blown; replace only with the same rating. " + WATER, source=S_FUSE, level=2, mat=M_TRIM)


def glove_bin(bm):
    # floor Z 0.614..0.626 in pieces round the opening for the OBD cover
    add_box(bm, (-1.1175, -0.41, 0.62), (0.045, 0.34, 0.012))
    add_box(bm, (-1.0025, -0.41, 0.62), (0.045, 0.34, 0.012))
    add_box(bm, (-1.06, -0.4575, 0.62), (0.07, 0.245, 0.012))
    add_box(bm, (-1.06, -0.2525, 0.62), (0.07, 0.025, 0.012))
    add_box(bm, (-0.98, -0.41, 0.715), (0.012, 0.34, 0.18))                 # front wall
    for d in (0.17, -0.17):
        add_box(bm, (-1.06, -0.41 + d, 0.715), (0.16, 0.012, 0.18))


ob = part("Glove_box", "Interior", glove_bin,
          "passenger's glove box (handbook 13 Boite a gants), bottom Z 0.62; in its bottom the OBD socket cover "
          "(klavkarr); the tub is held by screws from under the dashboard (estimate); size estimated",
          "Broken lid lock; the lid is held only by two pins.", source=S_OBD + "; size " + EST, mat=M_TRIM)
part("Lids_glove_box", "Interior",
     lambda bm: (add_plate(bm, [(-1.152, -0.235, 0.635), (-1.152, -0.585, 0.635), (-1.168, -0.585, 0.80),
                                (-1.168, -0.235, 0.80)], 0.012, (-1, 0, 0)),
                 add_box(bm, (-1.172, -0.41, 0.785), (0.012, 0.08, 0.02))),
     "glove box lid with handle and lock; opens downwards on two pins; estimate",
     "Broken lock or pin – the lid opens by itself.", mat=M_TRIM)

# OBD socket (J1962) under a cover in the glove-box floor, opening facing up into the box
OBD_TOP = 0.611


def obd(bm):
    shroud = [(-1.06 + u, -0.30 + v) for u, v in
              ((0.0115, 0.022), (-0.0115, 0.020), (-0.0115, -0.020), (0.0115, -0.022))]
    add_plate(bm, [(x, y, OBD_TOP - 0.030) for x, y in shroud], 0.030, (0, 0, 1))      # D-shaped shroud
    add_box(bm, (-1.06, -0.30, OBD_TOP - 0.035), (0.03, 0.06, 0.012))                 # flange with 2 screws
    for k in range(8):                                                                  # 2 x 8 pin cavities
        for row in (-0.005, 0.005):
            add_box(bm, (-1.06 + row, -0.30 + (k - 3.5) * 0.0045, OBD_TOP + 0.0005), (0.003, 0.003, 0.002))
    add_rod(bm, (-1.06, -0.30, OBD_TOP - 0.035), (-1.06, -0.29, OBD_TOP - 0.06), 0.006)   # cable tail down


part("OBD_socket", "Interior", obd,
     "OBD-II diagnostic socket (SAE J1962: 16 pins in two rows of 8 in a D-shaped housing) in the bottom of the "
     "passenger's glove box behind a cover (klavkarr, Logan 2 2012-2016); the opening points up into the glove "
     "box, the socket is screwed with two screws to a bracket under the floor; the Harness_OBD harness enters it "
     "from below (Powertrain). The Vgate adapter is pushed in from above after removing the cover. Pin 16 +12 V "
     "(fuse 34), pins 4/5 ground, 6/14 CAN. Position in the glove box estimated.",
     "Adapter does not connect or does not light up: blown fuse 34 (diagnostic socket and radio) in the fuse box "
     "behind the flap on the left by the driver's feet, corroded pins, missing ground (pins 4/5). An adapter left "
     "in the socket drains the battery continuously – pull it out after reading.",
     source=f"{S_OBD}; shape {S_J1962}; fuse {S_FUSE}", level=3, mat=HIGHLIGHT)
part("Cover_OBD_socket", "Interior",
     lambda bm: (add_box(bm, (-1.06, -0.30, 0.6285), (0.066, 0.066, 0.005)),
                 add_box(bm, (-1.06, -0.268, 0.632), (0.03, 0.004, 0.004))),
     "OBD socket cover in the bottom of the glove box, prised off at the recess by the edge (with a finger or a "
     "flat screwdriver); estimate",
     "The cover gets lost – without it small items from the glove box fall into the socket.", source=S_OBD, mat=M_TRIM)

# =============================================================================================
# INTERIOR - centre console, gear lever, handbrake, LPG switch
# =============================================================================================
def console(bm):
    add_prism(bm, [(-0.90, 0.95), (-1.12, 0.95), (-1.12, 0.417), (-0.85, 0.425), (-0.80, 0.60)],
              -0.13, 0.13)


def tunnel_console(bm):
    # tunnel console from the stack back past the handbrake: two side walls and a top cover with
    # openings for the gear-lever gaiter, the LPG switch and the handbrake slot (left as gaps)
    for s in (1, -1):
        add_prism(bm, [(-1.12, 0.417), (-1.12, 0.50), (-1.20, 0.465), (-1.75, 0.465), (-1.78, 0.417)],
                  s * 0.10 - 0.008, s * 0.10 + 0.008)
    T = 0.458
    add_box(bm, (-1.2325, 0, T), (0.065, 0.19, 0.012))
    add_box(bm, (-1.39, 0, T), (0.11, 0.19, 0.012))
    add_box(bm, (-1.30, -0.04, T), (0.07, 0.11, 0.012))
    for s in (1, -1):
        add_box(bm, (-1.60, s * 0.065, T), (0.30, 0.06, 0.012))
    add_box(bm, (-1.76, 0, T - 0.01), (0.03, 0.19, 0.03))


con = part("Centre_console", "Interior", console,
           "centre panel under the dashboard (radio 16, heater controls 17, lighter 23, switches) and the tunnel "
           "console with the gear lever gaiter, LPG switch and handbrake slot; the tunnel console is held by 2-3 "
           "self-tapping screws front and rear (estimate); under it the handbrake adjusting nut and the harness "
           "to the LPG switch. Shape estimated.",
           "Loose connectors behind the radio and heater controls; under the console, water from a spilt drink "
           "stays on the LPG switch connector.", source=EST + "; items " + S_POSTE, mat=M_TRIM)
bool_with(con, lambda bm: add_box(bm, (-1.13, 0, 0.86), (0.04, 0.18, 0.05)))     # radio slot
add_to(con, tunnel_console)


def heater(bm):
    for y in (0.065, 0.0, -0.065):
        add_lathe(bm, [(0, 0.022), (0.012, 0.022), (0.022, 0.012)], (-1.125, y, 0.72), (-1, 0, 0), 20)
    add_lathe(bm, [(0, 0.012), (0.01, 0.012)], (-1.12, 0.09, 0.64), (-1, 0, 0), 16)   # cigarette lighter


part("Controls_heater", "Interior", heater,
     "three rotary heating/ventilation controls (handbook 17) and lighter (23, fuse 33) on the centre panel; "
     "estimate",
     "Fan not working on the lower speeds = faulty series resistor at the fan (under the dashboard on the right); "
     "lighter: fuse 33.", source=EST + "; " + S_FUSE)

GEAR_BASE = Vector((-1.12, 0, TUN_TOP + 0.02))
GEAR_KNOB = Vector((-1.20, 0, 0.73))


def gear(bm):
    add_rod(bm, GEAR_BASE, GEAR_KNOB - Vector((0, 0, 0.02)), 0.008)
    add_lathe(bm, [(0, 0.012), (0.01, 0.026), (0.04, 0.028), (0.06, 0.020), (0.065, 0.0)],
              GEAR_KNOB - Vector((0, 0, 0.02)), (GEAR_KNOB - GEAR_BASE), 20)     # knob
    add_lathe(bm, [(0, 0.05), (0.03, 0.04), (0.06, 0.028), (0.09, 0.016), (0.11, 0.010)],
              Vector((-1.15, 0, 0.48)), (GEAR_KNOB - GEAR_BASE), 16)             # gaiter


part("Gear_lever", "Interior", gear,
     "5-speed gear lever with knob and gaiter (handbook 27) at the front of the tunnel console; under the console "
     "the mechanism with cables to the JH3 gearbox (Powertrain); position estimated",
     "Play and imprecise gear changes (worn shift linkage, stretched cables), torn gaiter – under it two nuts of "
     "the shift linkage (estimate 10 mm).", source=EST + "; order " + S_POSTE)

HB_PIVOT = Vector((-1.50, 0, TUN_TOP + 0.04))


def handbrake(bm):
    add_box(bm, (-1.52, 0, TUN_TOP + 0.031), (0.14, 0.06, 0.03))                      # bracket on tunnel
    for y in (0.035, -0.035):
        add_bolt(bm, (-1.47 if y > 0 else -1.57, y, TUN_TOP + 0.035), (0, 0, -1), 0.008, 0.013, 0.03)
    add_rod(bm, HB_PIVOT, (-1.78, 0, 0.53), 0.014)
    add_lathe(bm, [(0, 0.020), (0.13, 0.024), (0.15, 0.010)], (-1.70, 0, 0.505), (-0.95, 0, 0.30), 16)  # grip
    add_rod(bm, (-1.84, 0, 0.545), (-1.86, 0, 0.55), 0.008)                           # release button
    add_rod(bm, (-1.47, 0, TUN_TOP + 0.03), (-1.42, 0, TUN_TOP + 0.03), 0.004)        # adjusting rod
    add_rod(bm, (-1.415, 0, TUN_TOP + 0.03), (-1.405, 0, TUN_TOP + 0.03), 0.007, 6)  # adjusting nut


part("Lever_handbrake", "Interior", handbrake,
     "handbrake lever (handbook 25) on the tunnel between the front seats behind the LPG switch; bracket on the "
     "tunnel on 2 bolts (estimate M8); at the front under the console a pull rod with equaliser and adjusting nut "
     "(estimate 10 mm), from there two cables to the rear drums (Brakes). Access to the nut: prise off/ unscrew "
     "the tunnel console.",
     "The lever travels high and the brake does not hold: tighten the adjusting nut under the console (adjust the "
     "rear drums first). Seized cables at the drums – the brake stays applied. Handbrake warning lamp switch at "
     "the lever.",
     source=EST + "; order " + S_POSTE)


def lpg_switch(bm):
    x, y, z = LPG_POS
    add_plate(bm, [(x + u, y + v, z - 0.035) for u, v in rrect(0, 0, 0.034, 0.016, 0.006)], 0.040, (0, 0, 1))
    add_box(bm, (x, y, z + 0.007), (0.074, 0.038, 0.004))                              # bezel
    for k in range(5):                                                                 # gauge LEDs
        add_lathe(bm, [(0, 0.0025), (0.002, 0.0025)], (x - 0.024 + 0.008 * k, y + 0.008, z + 0.009), (0, 0, 1), 8)
    add_box(bm, (x + 0.012, y - 0.008, z + 0.010), (0.03, 0.012, 0.004))             # push button
    add_box(bm, (x, y, z - 0.045), (0.03, 0.02, 0.012))                                # connector at the bottom


part("LPG_switch", "Interior", lpg_switch,
     "petrol/LPG switch with LPG level indicator (4 green + 1 red LED) and mode warning lamps (yellow = petrol, "
     "green = LPG) on the console between the gear lever and the handbrake lever (handbook 26 Commande GPL); "
     "clipped into the console, LPG_harness_switch harness connector underneath (Powertrain); removed by prising "
     "upwards. Console side and exact X position estimated - verify on the car.",
     "Will not switch to LPG: engine still cold (green flashes and waits), empty LPG tank, blown fuse A in the "
     "cabin or LPG fuse in the engine bay (box B), faulty valve/reducer; on a fault it switches back to petrol by "
     "itself. Yellow lit, green flashing and beeping = LPG system fault. Indicator shows nonsense: connector "
     "under the switch or the level sensor on the multivalve in the spare-wheel well (water).",
     source=f"{S_POSTE}; fuses {S_FUSE}", level=2, mat=HIGHLIGHT)

# =============================================================================================
# INTERIOR - steering wheel and upper column
# =============================================================================================
WHEEL = Vector((-1.30, 0.37, 0.93))
CD = (COL_JOINT - WHEEL).normalized()           # from the wheel down to the joint
UP = CD.cross(Vector((0, 1, 0))).normalized()   # wheel plane "up"
if UP.z < 0:
    UP = -UP
SIDE = CD.cross(UP).normalized()


def steering_wheel(bm):
    add_torus(bm, WHEEL, CD, 0.185, 0.016, 48, 10)
    add_lathe(bm, [(-0.04, 0.0), (-0.035, 0.07), (0.0, 0.08), (0.06, 0.05), (0.07, 0.0)], WHEEL, CD, 24)  # hub/airbag
    for v in (SIDE, -SIDE, -UP):
        add_rod(bm, WHEEL + v * 0.07, WHEEL + v * 0.175, 0.012, 8)


part("Steering_wheel", "Interior", steering_wheel,
     "steering wheel about 370 mm diameter (outer), driver's airbag in the middle (handbook 5), three spokes; "
     "held by one nut on the splined shaft under the airbag (estimate M16); only a service workshop may remove it "
     "(airbag). Diameter: steering-wheel covers sold for the Logan II are 37-38 cm (indirect source); position "
     "estimated.",
     "Airbag warning lamp lit: worn clock spring (rotary contact) under the steering wheel or the connector under "
     "the seat.", source="estimate; indirectly https://www.ebay.com/itm/267536701482 (37-38 cm cover)")


def column(bm):
    add_rod(bm, WHEEL + CD * 0.07, COL_JOINT, 0.011)                                   # shaft
    add_rod(bm, WHEEL + CD * 0.08, WHEEL + CD * 0.45, 0.026)                            # column tube
    c0 = WHEEL + CD * 0.20
    add_loft(bm, [[c0 + CD * t + SIDE * u + UP * v for u, v in rrect(0, -0.01, 0.065, 0.06, 0.02)]
                  for t in (-0.12, 0.10)])                                             # shroud
    br = WHEEL + CD * 0.40
    add_box(bm, br + UP * 0.03, (0.10, 0.12, 0.02))                                     # mounting bracket
    for s in (1, -1):
        add_bolt(bm, br + UP * 0.04 + Vector((0, s * 0.05, 0)), (0, 0, 1), 0.008, 0.013, 0.03)
    add_rod(bm, br - UP * 0.035, br - UP * 0.035 - CD * 0.10 - UP * 0.03, 0.006)       # rake adjust lever


part("Steering_column", "Interior", column,
     "upper steering column: shaft in a tube, plastic shroud with ignition switch and stalks, bracket under the "
     "dashboard on 2 bolts (estimate M8, 13 mm) and the steering-wheel height adjustment lever (handbook p. 1.13: "
     "lever 1); ends at the upper joint of the intermediate shaft (-0.59, 0.32, 0.53) at the bulkhead "
     "(INTERFACES.md), from there down = Steering. Rake estimated.",
     "Play in the column or joint, height lever does not hold. The column collapses in a crash – replace after an "
     "accident.",
     source=EST + f"; adjustment {HANDBOOK} p. 1.13; interfaces INTERFACES.md")
part("Ignition_switch", "Interior",
     lambda bm: (add_lathe(bm, [(0, 0.022), (0.05, 0.020)], WHEEL + CD * 0.17 - SIDE * 0.06, -SIDE, 20),
                 add_box(bm, WHEEL + CD * 0.17 - SIDE * 0.115 - UP * 0.01, (0.02, 0.02, 0.012))),
     "ignition switch with key on the right side of the column shroud (handbook 30 Contacteur de demarrage), "
     "immobiliser antenna around the lock; connector at the rear; estimate",
     "Worn ignition switch: the car will not start or the ignition drops out while driving (like stalling, but "
     "the dashboard goes out too). Immobiliser warning lamp flashing = key not recognised.", source=EST + "; " + S_POSTE)
for nm, s, note, fault in (
        ("Lever_switch_lights", 1, "left stalk: indicators, lights, fog lamps, horn (handbook 3)",
         "Faulty light switch: dipped or main beam out on both sides – check the cabin fuses first."),
        ("Lever_switch_wipers", -1, "right stalk: front and rear wipers and washers, trip computer (handbook "
                                       "6)",
         "Rear wiper not working: more likely a kinked harness in the tailgate grommet than the stalk.")):
    part(nm, "Interior",
         lambda bm, s=s: add_rod(bm, WHEEL + CD * 0.12 + SIDE * s * 0.06, WHEEL + CD * 0.10 + SIDE * s * 0.20
                                 + UP * 0.02, 0.007, 10),
         note + "; both stalks in one unit under the steering wheel (column switch with airbag rotary contact); "
                "estimate",
         fault, source=EST + "; " + S_POSTE)

# =============================================================================================
# INTERIOR - pedals
# =============================================================================================
PIVOT_Z, PIVOT_X = 0.82, -0.66


def pedal_box(bm):
    # bracket against the cabin face of the firewall (FIREWALL_IN), on the 4 servo studs that come through the
    # body's holes at SERVO (Y 0.36, Z 0.72) +-0.05 (BodyGlass_L3)
    add_box(bm, (FIREWALL_IN - 0.041, 0.40, 0.73), (0.08, 0.18, 0.14))
    for y in (0.31, 0.41):
        for z in (0.67, 0.77):
            add_bolt(bm, (FIREWALL_IN - 0.088, y, z), (1, 0, 0), 0.008, 0.013, 0.085)  # nuts on the servo studs
    add_rod(bm, (PIVOT_X, 0.30, PIVOT_Z), (PIVOT_X, 0.54, PIVOT_Z), 0.008)               # pivot shaft


part("Pedal_block", "Interior", pedal_box,
     "clutch and brake pedal bracket on the bulkhead; held on the same 4 studs as the brake booster (Chassis, "
     "centre Y 0.36), M8 13 mm nuts from inside the cabin under the dashboard; common pedal pivot; estimate",
     "Squeaking pedals: dry bush on the pivot. Loose nuts on the booster studs – the brake pedal is springy.")


def hanging_pedal(bm, y, pad_y, pad_z=0.40, pad_x=-0.90, clevis=None):
    add_box(bm, (PIVOT_X, y, PIVOT_Z), (0.03, 0.03, 0.04))
    knee = Vector((PIVOT_X - 0.10, (y + pad_y) / 2, PIVOT_Z - 0.18))
    add_rod(bm, (PIVOT_X, y, PIVOT_Z), knee, 0.009)
    add_rod(bm, knee, (pad_x + 0.01, pad_y, pad_z + 0.04), 0.009)
    add_plate(bm, [(pad_x, pad_y + u, pad_z + v) for u, v in rrect(0, 0, 0.04, 0.035, 0.01)], 0.012, (-1, 0, 0.3))
    if clevis:
        add_rod(bm, (PIVOT_X - 0.01, y, clevis), (FIREWALL_IN - 0.005, y, clevis), 0.005)  # pushrod/cable hook


part("Pedal_clutch", "Interior", lambda bm: hanging_pedal(bm, 0.45, 0.55, clevis=0.74),
     "suspended clutch pedal on the common pivot; at the top the hook for the clutch cable from the bulkhead "
     "(-0.58, 0.45, 0.62) (Powertrain); cable with automatic adjustment (estimate); position estimated",
     "Stretched or snapped clutch cable (Powertrain), worn pin – the pedal creaks, the clutch bites high.")
part("Pedal_brake", "Interior", lambda bm: hanging_pedal(bm, 0.36, 0.43, clevis=0.72),
     "suspended brake pedal; booster pushrod clevis on the booster axis (Y 0.36, Z 0.72; Chassis); estimate",
     "Pedal sinks or is hard: booster or master cylinder (Chassis). Creaks: pedal pin.")
part("Switch_brake_lights", "Interior",
     lambda bm: (add_lathe(bm, [(0, 0.010), (0.035, 0.010)], (-0.625, 0.33, 0.78), (-1, 0, 0), 12),
                 add_rod(bm, (-0.66, 0.33, 0.78), (-0.67, 0.33, 0.78), 0.004),
                 add_box(bm, (-0.62, 0.33, 0.795), (0.02, 0.018, 0.015))),
     "brake light switch in the pedal bracket, plunger rests on the brake pedal arm; connector at the back; "
     "locked by a 1/4 turn (estimate); position estimated",
     "Brake lights do not come on or stay on (fuse 18 in the cabin); the ECU reads the switch – a faulty switch "
     "can cause pedal sensor faults and a non-working cruise control. Check: brake lights from behind, connector "
     "on the switch.",
     source=EST + "; " + S_FUSE)

ACC_MOD = Vector((-0.63, 0.27, 0.612))


def accel(bm):
    # base plate above the steering-column grommet (Bulkhead_grommet_pillar, top Z 0.59) and inboard of the
    # pedal box
    add_box(bm, (FIREWALL_IN - 0.009, 0.255, 0.648), (0.016, 0.07, 0.11))                   # base plate
    for z in (0.612, 0.684):
        add_bolt(bm, (FIREWALL_IN - 0.032, 0.255 + (0.02 if z > 0.65 else -0.02), z), (1, 0, 0), 0.006, 0.010, 0.03)
    add_lathe(bm, [(0, 0.03), (0.05, 0.03)], ACC_MOD + Vector((0, -0.025, 0)), (0, 1, 0), 20)  # sensor drum
    # oval 6-pin socket on top, open upwards; its mouth (Z 0.659) takes Engine_control's Connector_pedal_accelerator
    add_plate(bm, [(ACC_CONN.x + u, ACC_CONN.y + v, 0.638) for u, v in rrect(0, 0, 0.012, 0.007, 0.006)],
              0.021, (0, 0, 1))
    add_rod(bm, ACC_MOD, PEDAL_PAD + Vector((0.015, 0, 0.06)), 0.007)                       # arm
    add_plate(bm, [(PEDAL_PAD.x, PEDAL_PAD.y + u, PEDAL_PAD.z + v) for u, v in rrect(0, 0, 0.03, 0.06, 0.01)],
              0.012, (-1, 0, 0.35))                                                          # pad


part("Pedal_accelerator", "Interior", accel,
     "electronic accelerator pedal (OE 180022703R, Meat&Doria 83700: 2 mounting holes, oval 6-pin connector = two "
     "potentiometers): suspended module on the vertical part of the bulkhead left of the tunnel, position sensor "
     "in the drum at the pivot, arm with pad at (-0.95, 0.30, 0.40) (INTERFACES.md); the connector is on top of "
     "the module, Harness_pedal_accelerator harness (Powertrain). Fixed with 2 bolts/nuts (estimate M6, 10 mm). "
     "Module position estimated.",
     "Faulty pedal position sensor or damp/corroded connector: engine does not respond to the accelerator, limp "
     "mode at idle, engine warning lamp, codes P2135/P2138/P2122-P2128. If it stalls after rain, disconnect and "
     "inspect the connector on top of the module (greenish pins = water from the bulkhead grommet).",
     source=S_PEDAL + "; pedal pad position INTERFACES.md; module " + EST, level=2)
part("Lever_release_bonnet", "Interior",
     lambda bm: (add_box(bm, (-0.95, 0.58, 0.52), (0.05, 0.03, 0.09)),
                 add_rod(bm, (-0.93, 0.58, 0.55), (-0.87, 0.60, 0.53), 0.003),     # under the cabin fuse box
                 add_rod(bm, (-0.87, 0.60, 0.53), (FIREWALL_IN - 0.005, 0.66, 0.62), 0.003)),
     "bonnet release lever on the left by the driver's feet (handbook 34) with a cable through the bulkhead to "
     "the lock; position estimated",
     "Stretched or seized cable – the bonnet will not release; in an emergency lever the lock through the grille.",
     source=EST + "; " + S_POSTE)

# =============================================================================================
# INTERIOR - seats
# =============================================================================================
SEAT = ("Jammed runners, broken backrest rake lever, sagging cushion; under the seat the connector of the seat "
        "belt pretensioner and side airbag (depending on trim, yellow) – damp or a connector pulled out by moving "
        "the seat = airbag warning lamp.")
# Cushion centre at mid-travel: hip point SEAT_X - 0.25 = -1.63, i.e. 17 cm behind the B-pillar (-1.46),
# so the shoulder sits under the belt anchor on the pillar; front edge -1.11 leaves 0.68 m to the pedal pads.
SEAT_X = -1.38


def seat_cushion(bm, y):
    prof = [(SEAT_X + 0.27, 0.48), (SEAT_X + 0.25, 0.56), (SEAT_X + 0.05, 0.54), (SEAT_X - 0.22, 0.50),
            (SEAT_X - 0.26, 0.43), (SEAT_X + 0.22, 0.425)]
    add_prism(bm, prof, y - 0.225, y + 0.225)
    for s in (1, -1):                                                                  # side bolsters
        add_prism(bm, [(x, z + 0.02) for x, z in prof[1:4]] + [(SEAT_X - 0.22, 0.47), (SEAT_X + 0.22, 0.50)],
                  y + s * 0.185 - 0.04, y + s * 0.185 + 0.04)


def seat_back(bm, y):
    hip = Vector((SEAT_X - 0.25, 0, 0.49))
    d = Vector((-math.sin(math.radians(18)), 0, math.cos(math.radians(18))))      # 18 deg recline
    nrm = Vector((d.z, 0, -d.x))
    prof = [hip + d * t + nrm * w for t, w in ((0.0, 0.05), (0.25, 0.08), (0.60, 0.04), (0.64, 0.0))]
    prof += [hip + d * t - nrm * w for t, w in ((0.64, 0.06), (0.0, 0.07))]
    add_prism(bm, [(p.x, p.z) for p in prof], y - 0.22, y + 0.22)


for nm, y in (("driver", 0.37), ("passenger", -0.37)):
    part(f"Seat_{nm}_cushion", "Interior", lambda bm, y=y: seat_cushion(bm, y),
         "front seat cushion with side bolsters on a frame with runners; height adjustment on the driver's side "
         "(depending on trim); dimensions and H-point estimated", SEAT, mat=M_SEAT, bevel=0.015)
    part(f"Seat_{nm}_backrest", "Interior", lambda bm, y=y: seat_back(bm, y),
         "backrest raked about 18 deg, lumbar bulge; hinge with rake wheel/lever on the outer side; estimate",
         SEAT, mat=M_SEAT, bevel=0.015)
    hp = Vector((SEAT_X - 0.25 - 0.64 * math.sin(math.radians(18)), y, 0.49 + 0.64 * math.cos(math.radians(18))))
    part(f"Seat_{nm}_headrest", "Interior",
         lambda bm, hp=hp: (add_box(bm, hp + Vector((-0.03, 0, 0.12)), (0.08, 0.26, 0.17), -10),
                            *[add_rod(bm, hp + Vector((0.01, d, -0.04)), hp + Vector((-0.02, d, 0.06)), 0.006, 8)
                              for d in (0.07, -0.07)]),
         "head restraint on two rods, lock button in the guide sleeve (handbook p. 3.23); estimate", mat=M_SEAT, bevel=0.01)

    def rails(bm, y=y):
        out = 1 if y > 0 else -1
        for d in (-0.18, 0.18):
            add_box(bm, (SEAT_X, y + d, FLOOR_TOP + 0.023), (0.50, 0.035, 0.04))           # fixed rail
            add_box(bm, (SEAT_X, y + d, FLOOR_TOP + 0.06), (0.42, 0.025, 0.04))           # slide
            for x in (SEAT_X + 0.22, SEAT_X - 0.22):
                add_bolt(bm, (x, y + d, FLOOR_TOP + 0.045), (0, 0, -1), 0.010, 0.016, 0.04)
            add_box(bm, (SEAT_X, y + d, (FLOOR_TOP + 0.08 + 0.41) / 2), (0.30, 0.02, 0.41 - FLOOR_TOP - 0.08))
        add_rod(bm, (SEAT_X + 0.24, y - 0.12, FLOOR_TOP + 0.09), (SEAT_X + 0.30, y + 0.12, FLOOR_TOP + 0.09), 0.006)
        add_box(bm, (SEAT_X - 0.24, y + out * 0.225, 0.48), (0.08, 0.016, 0.04))          # recline lever
        add_box(bm, (SEAT_X - 0.05, y - out * 0.15, FLOOR_TOP + 0.10), (0.03, 0.02, 0.015))  # airbag connector
    part(f"Seat_{nm}_rail", "Interior", rails,
         "two fore-and-aft seat runners with stands, each on 2 bolts into the floor (4 bolts per seat, estimate "
         "M10, 16 mm head or Torx); adjustment bar at the front, backrest rake lever on the outer side, "
         "pretensioner/airbag connector under the cushion; estimate", SEAT, mat=M_METAL)

# rear bench: cushion tips forward (A), backrest split (B/C) depending on version (handbook 3.24)
BENCH_X0, BENCH_X1 = -2.04, -2.49
BENCH_SPLIT = 1.22 / 2 - 1.22 / 3     # 1/3 part on the driver side, 2/3 on the passenger side (estimate)
part("Rear_bench_cushion", "Interior",
     lambda bm: (add_prism(bm, [(BENCH_X0, 0.56), (BENCH_X0 - 0.02, 0.62), (BENCH_X1 + 0.04, 0.60),
                                (BENCH_X1, 0.54), (BENCH_X1, RAISED + 0.035), (BENCH_X0, RAISED + 0.035)], -0.61, 0.61),
                 *[add_box(bm, (BENCH_X0 + 0.02, s * 0.45, RAISED + 0.045), (0.04, 0.04, 0.02)) for s in (1, -1)]),
     "rear bench seat cushion on the raised floor above the fuel tank; two hinges at the front, the cushion tips "
     "forward towards the front seats (handbook p. 3.24: assise A); under it the fuel pump module cover "
     "(Powertrain). Dimensions estimated.",
     "Under the cushion is the access cover for the fuel pump and its connector (Powertrain) – if it stalls on "
     "petrol, check the connector there; make sure the locks engage after folding back.",
     source=EST + f"; functions {HANDBOOK} pp. 3.24-3.25", mat=M_SEAT, bevel=0.015)


def bench_back(bm):
    hip = Vector((BENCH_X1 - 0.03, 0, 0.625))
    d = Vector((-math.sin(math.radians(20)), 0, math.cos(math.radians(20))))
    nrm = Vector((d.z, 0, -d.x))
    prof = [hip + d * t + nrm * w for t, w in ((0.0, 0.04), (0.30, 0.06), (0.58, 0.03), (0.60, 0.0))]
    prof += [hip + d * t - nrm * w for t, w in ((0.60, 0.05), (0.0, 0.05))]
    pxz = [(p.x, p.z) for p in prof]
    add_prism(bm, pxz, BENCH_SPLIT + 0.005, 0.61)          # 1/3 (driver side)
    add_prism(bm, pxz, -0.61, BENCH_SPLIT - 0.005)         # 2/3
    top = hip + d * 0.58
    for s in (1, -1):                                      # locks at the C-pillar side
        add_box(bm, (top.x - 0.03, s * 0.60, top.z - 0.02), (0.03, 0.02, 0.03))


part("Rear_bench_backrest", "Interior", bench_back,
     "estate rear bench backrest, split 1/3-2/3 (parts B and C, handbook p. 3.24 'suivant vehicule'); folds after "
     "placing the belt buckles in holder 1 and pressing button 2 / pulling rod 3; locks at the top by the sides; "
     "which side is the 1/3 and whether the backrest is split at all is open. Dimensions estimated.",
     "The backrest lock does not engage (mud, belt webbing in the lock) – the backrest folds under braking. Stuck "
     "lock button: pull the rod from above, do not lever.", source=EST + f"; {HANDBOOK} pp. 3.24-3.25",
     mat=M_SEAT, bevel=0.015)
part("Rear_bench_headrests", "Interior",
     lambda bm: [(add_box(bm, (-2.78, y, 1.22), (0.07, 0.24, 0.14), -20),
                  *[add_rod(bm, (-2.75, y + d, 1.10), (-2.77, y + d, 1.17), 0.006, 8) for d in (0.06, -0.06)])
                 for y in (0.42, -0.42)],
     "rear head restraints on rods with button 1 (handbook p. 3.23); centre head restraint depending on trim - "
     "unknown; estimate", mat=M_SEAT, bevel=0.01)

# =============================================================================================
# INTERIOR - boot
# =============================================================================================
COVER_Z = 1.03            # under the D-pillar foot (BodyGlass_L3: Pillar_D from Z 1.065)


def luggage_cover(bm):
    add_plate(bm, [(-2.74, 0.56, COVER_Z), (-2.74, -0.56, COVER_Z), (-2.98, -0.60, COVER_Z),
                   (-2.98, 0.60, COVER_Z)], 0.012, (0, 0, -1))                           # rigid shelf A
    add_rod(bm, (-2.95, 0.56, COVER_Z - 0.03), (-2.95, -0.56, COVER_Z - 0.03), 0.025, 16)  # roller drum
    add_plate(bm, [(-2.97, 0.55, COVER_Z - 0.01), (-2.97, -0.55, COVER_Z - 0.01), (-3.40, -0.58, COVER_Z + 0.02),
                   (-3.40, 0.58, COVER_Z + 0.02)], 0.003, (0, 0, -1))                    # soft part B pulled out
    add_rod(bm, (-3.40, 0.40, COVER_Z + 0.02), (-3.40, -0.40, COVER_Z + 0.02), 0.008, 8)   # handle 1 bar
    for s in (1, -1):
        add_box(bm, (-3.40, s * 0.59, COVER_Z + 0.02), (0.03, 0.03, 0.02))              # pegs to the D-pillar


part("Cover_luggage_space", "Interior", luggage_cover,
     "estate luggage compartment cover (handbook p. 3.31 Cache-bagages): rigid board A behind the rear backrest "
     "with the roller, soft blind B pulled rearwards and hooked by its end with handle 1 into holders on the "
     "D-pillars; removal: roll up the blind, lift board A and pull it out. The modelled car has it. Dimensions "
     "and height estimated.",
     "The return spring loses tension or the blind slips out of its guide – it will not roll up; the blind ends "
     "break out of the holders on the D-pillars.", source=f"{HANDBOOK} p. 3.31; dimension " + EST, level=1)

TRIM_Y = 0.665
TRIM_IN = 0.535            # inner face of the arch/damper cover


def boot_trim(bm):
    z0 = BOOT_FLOOR + 0.003
    for s in (1, -1):
        y = s * TRIM_Y
        # upper panel over the full length, lower panel behind the wheel arch at full width
        # upper panel ends in front of the rear lamp (lamp from X -3.334, BodyGlass_L3 opening)
        add_prism(bm, [(-2.65, 0.80), (-3.32, 0.80), (-3.32, 1.045), (-3.25, 1.055), (-2.65, 1.02)],
                  y - 0.01, y + 0.01)
        add_prism(bm, [(-3.06, z0), (-3.42, z0), (-3.42, 0.80), (-3.06, 0.80)], y - 0.01, y + 0.01)
        # wheel-arch and damper cover inboard of the inner arch (Wheel_arch_rear_inner from Y 0.625) and of the
        # rear damper top-mount tower (BodyGlass_L3: X -2.749..-2.669, Y 0.56..0.64, top Z 0.699)
        ya = s * (TRIM_IN + 0.01)
        add_prism(bm, [(-2.65, 0.635), (-2.705, 0.635), (-2.705, z0), (-3.06, z0), (-3.06, 0.80), (-2.65, 0.80)],
                  ya - 0.01, ya + 0.01)
        add_box(bm, (-2.855, s * (TRIM_IN + TRIM_Y) / 2, 0.806), (0.41, TRIM_Y - TRIM_IN + 0.02, 0.012))
        add_box(bm, (-3.06, s * (TRIM_IN + TRIM_Y) / 2, (z0 + 0.80) / 2), (0.012, TRIM_Y - TRIM_IN, 0.80 - z0))
        add_box(bm, (-2.65, s * (TRIM_IN + 0.615) / 2, 0.7175), (0.012, 0.615 - TRIM_IN, 0.165))   # front, over the kick-up
        for x, yy in ((-2.80, 0.48), (-3.38, TRIM_Y - 0.04)):                   # lashing eyes (handbook 3.27)
            add_rod(bm, (x, s * yy, z0 + 0.01), (x, s * yy, z0 + 0.04), 0.01, 8)


trim = part("Trim_boot", "Interior", boot_trim,
            "luggage compartment side trim with the cover of the wheel arch and of the rear damper top mount "
            "(turret X -2.709, Y +-0.60, Z 0.70 - with the cover removed the damper nut is accessible) and "
            "lashing eyes (handbook p. 3.27); at its rear an access flap to the rear lamp (handbook: tapis 17); "
            "behind the trim the reinforcements, lamp harnesses, on the left the boot lighting; held by plastic "
            "clips (estimate); shape estimated",
            "Water from a leaking lamp, side window or tailgate seal collects behind the trim – it runs into the "
            "spare-wheel well to the LPG multivalve.", source=EST + f"; {HANDBOOK} s. 3.27, 5.21", mat=M_TRIM)
for s, sd in SIDES:
    part(f"Trim_boot_flap_{sd}", "Interior",
         lambda bm, s=s: (add_box(bm, (-3.28, s * (TRIM_Y - 0.012), 0.95), (0.065, 0.004, 0.19)),
                          add_box(bm, (-3.28, s * (TRIM_Y - 0.016), 1.035), (0.03, 0.004, 0.01))),
         "flap (tapis 17) in the boot side trim opposite the rear lamp; once opened you can see the bulb holder, "
         "cables 18 and lamp screw 19 (handbook p. 5.21); position estimated",
         "It is often wet behind the flap (leaking lamp) – green contacts in the sockets.",
         source=S_BULB_R, mat=M_TRIM)

# =============================================================================================
# LIGHTING - headlamps
# =============================================================================================
# The lamp fills the body's headlamp opening (BodyGlass_L3: side outline HL_OUTLINE from the blueprint, X 0.35..0.75,
# Z 0.685..0.92, Y 0.385..0.855) with 4 mm clearance: front face follows the nose in plan, the top stays under the
# bonnet where the bonnet covers it, the housing reaches 0.30 back from the lens. Its bottom (>= 0.69 behind
# X 0.63) clears the battery (IgnitionElectrics_L3: X <= 0.627, Z <= 0.69) and the bumper top (0.68).
HL_CLR = 0.004
HL_LOW = sorted([p for p in HL_OUTLINE if p[1] < 0.85 or p[0] < 0.36], reverse=True)   # lower edge, front first
HL_TOP = [(HL_OUTLINE[-2][0], HL_OUTLINE[-2][1]), HL_OUTLINE[-1], HL_OUTLINE[0]]       # upper edge, front first
BON = sorted(bp([(1430, 205), (1500, 210), (1600, 232), (1700, 260), (1722, 274)]), reverse=True)


def bonnet_under(x, y):
    """Underside of the bonnet (BodyGlass_L3: 12 mm skin), or None where the bonnet does not cover."""
    yy = min(abs(y), 0.70)
    if abs(y) > 0.76 or x > BON[0][0] - 0.10 * (yy / 0.70) ** 2 + 0.05:
        return None
    return interp(BON, x) - 0.03 * (yy / 0.70) ** 2 - 0.012


def hl_front(y):
    return min(HL_OUTLINE[-2][0] - HL_CLR, xf(y) - 0.006)


def hl_back(y):
    # shallow on the inboard side, where the radiator bleed hose (Cooling) and the LPG harness pass behind
    # the right lamp (X 0.42..0.53 at Y 0.39..0.50)
    depth = 0.19 + 0.11 * min(1.0, max(0.0, (abs(y) - HL_Y0) / 0.215))
    return max(0.38, hl_front(y) - depth)


def hl_z(x, y):
    lo = interp(HL_LOW, x) + HL_CLR
    hi = interp(HL_TOP, x) - HL_CLR
    bu = bonnet_under(x, y)
    if bu is not None:
        hi = min(hi, bu - 0.008)
    return lo, hi


def headlamp(bm, s):
    secs = []
    n = 10
    for k in range(9):
        y = s * (HL_Y0 + HL_CLR + (HL_Y1 - HL_Y0 - 2 * HL_CLR - 0.004) * k / 8)
        xs = [hl_front(y) + (hl_back(y) - hl_front(y)) * i / n for i in range(n + 1)]
        zz = [hl_z(x, y) for x in xs]
        secs.append([(x, y, lo) for x, (lo, hi) in zip(xs, zz)] +
                    [(x, y, hi) for x, (lo, hi) in reversed(list(zip(xs, zz)))])
    add_loft(bm, secs)
    # 3 mounting points: inner top to the post of the front panel (Y 0.345..0.385), bottom outer onto the
    # lamp carrier (Z 0.615..0.635), top outer under the wing edge
    add_box(bm, (0.665, s * 0.392, 0.80), (0.03, 0.014, 0.03))
    add_box(bm, (0.565, s * 0.70, 0.668), (0.03, 0.03, 0.064))
    add_box(bm, (0.43, s * 0.80, hl_z(0.43, s * 0.80)[1] - 0.012), (0.03, 0.03, 0.008))


for s, sd in SIDES:
    yc = s * 0.52                                    # H4 bulb axis
    xb = hl_back(yc)
    zc = sum(hl_z(xb + 0.01, yc)) / 2
    lamp = part(f"Headlamp_{sd}", "Lighting", lambda bm, s=s: headlamp(bm, s),
                "Logan II phase 1 headlamp (2013-2016): one housing with H4 reflector (dipped + main beam), W5W "
                "sidelight and PY21W indicator; fills the body opening (side view: X 0.35..0.75, Z 0.685..0.92, Y "
                "0.385..0.855), extends rearwards along the wing (depth 0.19 at the grille, 0.30 outboard); held "
                "on 3 bolts (2 at the top under the bonnet, 1 at the bottom behind the bumper; estimate 10 mm "
                "head); replacing the headlamp requires removing the front bumper. Outline from the side-view "
                "opening, housing depth estimated; bulbs per the handbook.",
                "Moisture inside (cracked housing, badly fitted cap) – misted lens and corroded contacts; dulled "
                "plastic lens (polish). Aiming: two screws at the top rear (estimate).",
                source="L2 outline = BodyGlass_L3 opening from the side view of the Logan MCV 2013; depth " + EST + "; bulbs " + S_BULB_F,
                level=2, mat=M_LENS_CLEAR)
    part(f"Headlamp_{sd}_cap_H4", "Lighting",
         lambda bm, xb=xb, yc=yc: add_lathe(bm, [(0, 0.045), (0.02, 0.042), (0.03, 0.03), (0.034, 0.0)],
                                            (xb, yc, zc), (-1, 0, 0), 24),
         "rubber cap (cache A/D) on the back of the headlamp over the H4 60/55 W anti-UV bulb; under it the "
         "connector and spring 5/9 holding the bulb. Access from the engine bay: on the left the battery and fuse "
         "box (Electrics) are in the way, on the right the washer reservoir; position estimated",
         "Blown H4 (dipped or main beam out on one side): remove the cap, pull off the connector, unhook the "
         "spring, do not touch the bulb glass. Badly fitted cap = water in the headlamp.",
         source=S_BULB_F, mat=M_RUBBER)
    part(f"Headlamp_{sd}_connector", "Lighting",
         lambda bm, xb=xb, yc=yc, zc=zc: (add_box(bm, (xb - 0.04, yc, zc), (0.025, 0.03, 0.02)),
                                          add_rod(bm, (xb - 0.052, yc, zc), (xb - 0.07, yc - s * 0.10, zc), 0.004)),
         "H4 connector (3 pins) on the bulb behind the cap and the headlamp harness lead; estimate",
         "Corroded or overheated (brown) H4 connector – the light flickers or is dim.", mat=M_CONN)
    yi = s * 0.76
    part(f"Headlamp_{sd}_holder_indicator", "Lighting",
         lambda bm, yi=yi: add_lathe(bm, [(0, 0.016), (0.02, 0.014), (0.03, 0.006)], (hl_back(yi), yi, hl_z(hl_back(yi) + 0.01, yi)[0] + 0.045),
                                     (-1, 0, 0), 16),
         "PY21W indicator bulb holder (amber bulb) on the outer side of the housing, removed by a 1/4 turn "
         "(handbook p. 5.15); position estimated",
         "Indicator flashes fast = blown PY21W on that side (or the side repeater).", source=S_BULB_F, mat=M_RUBBER)
    yp = s * 0.46
    part(f"Headlamp_{sd}_holder_sidelight", "Lighting",
         lambda bm, yp=yp: add_lathe(bm, [(0, 0.011), (0.025, 0.010)], (hl_back(yp), yp, sum(hl_z(hl_back(yp) + 0.01, yp)) / 2), (-1, 0, 0), 12),
         "W5W sidelight bulb holder on the inner side of the housing (phase 1 without daytime running light in "
         "the housing; on phase 2 W21/5W); position estimated",
         "Sidelights out: W5W; fuses 6/7 in the cabin (left/right sidelights).",
         source="Logan II 2012-2020 bulb catalogues (W5W); " + S_FUSE, mat=M_RUBBER)
    ym = s * 0.42
    part(f"Headlamp_{sd}_motor_tilt", "Lighting",
         lambda bm, ym=ym, zm=0.0: (add_lathe(bm, [(0, 0.014), (0.04, 0.014)],
                                             (hl_back(ym) + 0.01, ym, hl_z(hl_back(ym) + 0.01, ym)[0] + 0.02), (-1, 0, 0), 16),
                                   add_box(bm, (hl_back(ym) - 0.035, ym, hl_z(hl_back(ym) + 0.01, ym)[0] + 0.02),
                                           (0.012, 0.02, 0.015))),
         "electric headlamp levelling motor (control 33 on the dashboard) on the back of the housing near the "
         "inner end with connector; removed by turning and unclipping the ball head (estimate); position "
         "estimated",
         "Lights do not respond to the levelling wheel: motor or connector (water), both at once = control.")
    lamp["faults"] += " Blown H4 bulb: see the H4 cap."

REP_X = -0.30     # on the wing behind the arch, clear of the wing/door gap at -0.415 (BodyGlass_L3)
for s, sd in SIDES:
    part(f"Side_repeater_indicator_{sd}", "Lighting",
         lambda bm, s=s: (add_plate(bm, [(REP_X + u, s * (W(REP_X, 0.80) + 0.001), 0.80 + v)
                                         for u, v in rrect(0, 0, 0.027, 0.011, 0.008)], 0.006, (0, s, 0)),
                          add_lathe(bm, [(0, 0.008), (0.02, 0.008)], (REP_X, s * (W(REP_X, 0.80) - 0.005), 0.80),
                                    (0, -s, 0), 10)),
         "side indicator repeater on the front wing behind the wheel; unclip with a flat screwdriver (from rear "
         "to front, handbook p. 5.24), bulb holder 1/4 turn, W5W bulb (amber lens); position estimated",
         "Cracked lens – water in the holder; indicator flashes fast.", source=f"{HANDBOOK} p. 5.24; position " + EST,
         mat=M_LENS_AMBER)
    part(f"Fog_lamp_front_{sd}", "Lighting",
         lambda bm, s=s: (add_lathe(bm, [(0, 0.046), (0.05, 0.044), (0.075, 0.03), (0.08, 0.0)],
                                    (xf(s * 0.66) - 0.005, s * 0.66, 0.31), (-1, 0, 0), 24),
                          add_box(bm, (xf(s * 0.66) - 0.10, s * 0.66, 0.31), (0.02, 0.02, 0.015))),
         "round front fog lamp low in the bumper (Laureate trim only; whether the modelled car has it is OPEN), "
         "H16 bulb (handbook 2016+ edition, not verified for phase 1), access from below through a flap in the "
         "wheel arch liner or from behind the bumper; held on 3 screws in the bumper (estimate)",
         "Corroded connector (sits low, sprayed with water and salt), cracked lens; both out: relay/fuse.",
         source=S_FOG + "; position " + EST, mat=M_LENS_CLEAR)

# =============================================================================================
# LIGHTING - rear lamps (vertical estate lamps), third brake light, plate lamps, interior lamps
# =============================================================================================
# The lamp fills the quarter-panel opening (BodyGlass_L3: Z 0.811..1.158, quarter edge X -3.326 at Z 0.9,
# -3.292 at 1.05, -3.271 at 1.15) and wraps round the tail corner to the tailgate edge (gate half-width 0.62 + gap);
# above Z 1.065 it stays outboard of the D-pillar (Y >= 0.709).
RL_CLR = 0.004
RL_Z0, RL_Z1 = RL_Z0 + RL_CLR, RL_Z1 - RL_CLR
RL_D = 0.10


def rl_front(z):
    return RL_XF + 0.22 * max(0.0, z - 0.90) - 0.006


def rl_inner(z):
    return 0.632 if z < 1.03 else 0.632 + (0.716 - 0.632) * min(1.0, (z - 1.03) / 0.035)


def rl_outer(z):
    return HW - 0.30 * (z - 0.75) ** 2 - RL_CLR


def rear_lamp(bm, s):
    secs = []
    zs = [RL_Z0 + (1.03 - RL_Z0) * k / 5 for k in range(6)] + [1.065, 1.10, RL_Z1]
    for z in zs:
        y0, y1, xfz = rl_inner(z), rl_outer(z), rl_front(z)
        sec = [(xr(y) + 0.003, s * y, z) for y in (y0 + (y1 - y0) * j / 6 for j in range(7))]   # tail face
        xc = xr(y1) + 0.003
        sec += [(xc + (xfz - xc) * k / 4, s * (min(y1, W(xc + (xfz - xc) * k / 4, z) - RL_CLR)), z)
                for k in range(1, 5)]                                                            # side face
        sec += [(xfz, s * (y0 + 0.02), z), (xr(y0) + RL_D, s * y0, z)]                          # inner faces
        secs.append(sec)
    add_loft(bm, secs)


BULBS = (("P21/5W tail and brake", 1.09), ("PY21W indicator", 1.01), ("P21W reversing", 0.93), ("P21W fog lamp", 0.85))
RL_HY = 0.745                 # bulb holder centre line
for s, sd in SIDES:
    part(f"Light_rear_{sd}", "Lighting", lambda bm, s=s: rear_lamp(bm, s),
         "vertical estate rear light cluster (OE 265502081R right / 265551978R left, Logan MCV II from 02.2013) "
         "in the body corner under the D-pillar; from inside the boot behind the trim flap (tapis 17): cables 18, "
         "screw 19, tab 20 - after removing the screw and pressing the tab the lamp pulls OUT rearwards; the bulb "
         "holder unclips by tabs 21. Outline = opening in the BodyGlass_L3 body side from the side view (Z "
         "0.811..1.158, front edge X -3.33..-3.27), round the corner to the tailgate edge; depth estimated.",
         "Leaking lamp seal – water in the boot and in the spare-wheel well (LPG multivalve), corroded bulb "
         "holder board or connector: dim light, brake light/indicator out.",
         source=f"{S_BULB_R}; {S_REAR_OE}; L2 outline = BodyGlass_L3 opening from the side view; depth " + EST,
         level=2, mat=M_LENS_RED)
    xh = RL_XF - RL_CLR + 0.008      # on the lamp's front face, reached from the boot through the trim flap

    def holder(bm, s=s, xh=xh):
        add_box(bm, (xh, s * RL_HY, 0.97), (0.012, 0.10, 0.30))
        for _, z in BULBS:
            add_lathe(bm, [(0, 0.014), (0.025, 0.012)], (xh, s * RL_HY, z), (-1, 0, 0), 12)
            add_lathe(bm, [(0.025, 0.0125), (0.05, 0.0125)], (xh, s * RL_HY, z), (-1, 0, 0), 12)  # bulb
        add_box(bm, (xh + 0.02, s * RL_HY, 1.10), (0.03, 0.04, 0.02))                          # connector
        add_box(bm, (xh + 0.010, s * RL_HY, 0.83), (0.008, 0.02, 0.02))                        # tab 21
    part(f"Light_rear_{sd}_bracket_bulbs", "Lighting", holder,
         "bulb holder of the vertical lamp (unclips by tabs 21) with four bulbs: P21/5W tail + brake, PY21W "
         "indicator, P21W reversing, P21W fog (handbook p. 5.21: 22-25; the order from top to bottom and whether "
         "reversing and fog lamps light on both sides is an estimate); harness connector at the top",
         "Green socket contacts (water) – brake light is dim or lights with the tail light as one; a P21/5W fits "
         "only one way (offset pins).", source=S_BULB_R, mat=M_BULB)
    part(f"Light_rear_{sd}_bolt", "Lighting",
         lambda bm, s=s, xh=xh: (add_bolt(bm, (xh + 0.015, s * 0.68, 1.00), (-1, 0, 0), 0.006, 0.010, 0.04),
                                 add_box(bm, (xh + 0.006, s * 0.68, 0.84), (0.01, 0.012, 0.025))),
         "screw 19 (estimate M6, 10 mm head or Torx) and tab 20 holding the lamp, from the boot behind the trim "
         "flap",
         "Rusty screw in the lamp – undo gently, the plastic nut spins.", source=S_BULB_R, mat=M_METAL)

part("Fog_lamp_rear", "Lighting",
     lambda bm: add_lathe(bm, [(0, 0.028), (0.006, 0.028)], (xr(0.745) + 0.002, 0.745, 0.85), (1, 0, 0), 16),
     "the estate rear fog lamp is not in the bumper: it is a chamber with a P21W (25) at the bottom of the left "
     "rear lamp (handbook p. 5.21, version break); whether the right lamp has the same chamber fitted is open. "
     "Fuse 9 in the cabin.",
     "Rear fog lamp out: P21W in the left lamp, fuse 9, switch on the light stalk.",
     source=S_BULB_R + "; " + S_FUSE, mat=M_LENS_RED)


def third_brake(bm):
    # fills the opening in the spoiler's trailing edge (BodyGlass_L3: STOP3, 50 x 310 x 30 mm) with 2 mm clearance
    # (bottom above the glass-frame strip and the tailgate seal, Z <= 1.439)
    c3 = STOP3 + Vector((0, 0, 0.0045))
    add_box(bm, c3, (0.046, 0.306, 0.017))
    add_box(bm, c3 + Vector((0.012, 0, 0)), (0.02, 0.06, 0.015))                         # bulb holder (tabs 27)
    add_lathe(bm, [(0, 0.006), (0.025, 0.006)], c3 + Vector((0.002, 0, 0)), (-1, 0, 0), 10)


part("Third_brake_light", "Lighting", third_brake,
     "third brake light in the spoiler above the tailgate rear window; P21W bulb, the holder unclips from inside "
     "through the boot by pressing tab 27 (handbook p. 5.22); position estimated",
     "Does not light: P21W, or a broken wire in the harness in the grommet at the tailgate hinge; water in the "
     "lamp.",
     source=f"{HANDBOOK} p. 5.22; position " + EST, mat=M_LENS_RED)
part("Licence_plate_light", "Lighting",
     lambda bm: [(add_box(bm, (gate_x(y, PLATE[2]) + 0.0195, y, PLATE[2]), (0.018, 0.046, 0.026)),
                  add_lathe(bm, [(0, 0.004), (0.02, 0.004)], (gate_x(y, PLATE[2]) + 0.0195, y + 0.01, PLATE[2] + 0.004),
                            (0, -1, 0), 8)) for y in (0.14, -0.14)],
     "two number plate lamps in cut-outs in the upper wall of the plate recess in the tailgate (Y +-0.14, "
     "BodyGlass_L3), W5W; unclip with a flat screwdriver at the tab, remove the cover (handbook p. 5.23); "
     "position estimated",
     "Does not light: W5W, kinked wire in the harness at the tailgate hinge, corroded holder.",
     source=f"{HANDBOOK} p. 5.23; position " + EST, mat=M_LENS_CLEAR)
part("Switch_tilt_lights", "Lighting",
     lambda bm: (add_box(bm, (-1.15, 0.53, 0.875), (0.01, 0.10, 0.04)),
                 add_lathe(bm, [(0, 0.016), (0.012, 0.016)], (-1.155, 0.51, 0.875), (0, 1, 0), 16)),
     "headlamp levelling wheel (handbook 33) in the switch panel on the dashboard left of the steering wheel "
     "above the fuse flap; position 0 = unladen car; position estimated",
     "Wheel not working on both sides: the control or its connector; on one side the motor in the headlamp.",
     source=EST + "; " + S_POSTE)
part("Roof_light", "Lighting",
     lambda bm: (add_plate(bm, [(-1.75 + u, v, roof_z(-1.69) - 0.011) for u, v in rrect(0, 0, 0.06, 0.035, 0.012)],
                           0.012, (0, 0, -1)),
                 add_lathe(bm, [(0, 0.005), (0.03, 0.005)], (-1.75 + 0.015, 0, roof_z(-1.69) - 0.017), (0, 1, 0), 8)),
     "roof light (plafonnier) in the middle of the headlining above the front seats, W5W bulb, cover unclips with "
     "a flat screwdriver (handbook p. 5.25); switches in the doors; fuse 13; position estimated",
     "Does not light when a door is opened: door switch (rust) or W5W; stays on = faulty door switch draining the "
     "battery.", source=f"{HANDBOOK} p. 5.25, 5.29-5.30; position " + EST, mat=M_LENS_CLEAR)
part("Lighting_boot", "Lighting",
     lambda bm: (add_box(bm, (-3.10, TRIM_Y - 0.012, 0.98), (0.08, 0.006, 0.03)),
                 add_lathe(bm, [(0, 0.005), (0.025, 0.005)], (-3.11, TRIM_Y - 0.02, 0.98), (1, 0, 0), 8)),
     "luggage compartment light in the left side trim, W5W; unclip with a flat screwdriver at the tabs on both "
     "sides, disconnect, release the diffuser by tab 3 (handbook p. 5.25); switch in the tailgate lock; side and "
     "position estimated",
     "Does not light: W5W or the switch in the tailgate lock; stays on = faulty lock switch (drains the battery, "
     "tailgate reported as open).", source=f"{HANDBOOK} p. 5.25; position " + EST, mat=M_LENS_CLEAR)

# =============================================================================================
c.save(os.path.join(ROOT, "parts", f"{PKG}_L3.blend"))
lv = {}
for o in bpy.data.objects:
    if o.get("system"):
        k = (o["system"], o["level"])
        lv[k] = lv.get(k, 0) + 1
print(f"{PKG}_L3 OK", {n: len(cols[n].objects) for n in GROUP}, sorted(lv.items()))


def context_body():
    """Append the body and glass from the assembled car, for context in the renders only (not saved)."""
    path = os.path.join(ROOT, "dacia-logan.blend")
    if not os.path.exists(path):
        return []
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [n for n in ("Body", "Glass") if n in src.collections]
    added = []
    for col in dst.collections:
        bpy.context.scene.collection.children.link(col)
        added.append(col)
    return added


def closeup(path, centre, dist, view, hide_objs=(), hide_cols=("Body", "Glass"), lens=50):
    scene = bpy.context.scene
    hidden = [o for n in hide_cols if bpy.data.collections.get(n) for o in bpy.data.collections[n].all_objects
              if not o.hide_render]
    hidden += [bpy.data.objects[n] for n in hide_objs if n in bpy.data.objects and not bpy.data.objects[n].hide_render]
    for o in hidden:
        o.hide_render = True
    cam = bpy.data.objects.new("CloseCam", bpy.data.cameras.new("CloseCam"))
    cam.data.lens = lens
    scene.collection.objects.link(cam)
    centre = Vector(centre)
    cam.location = centre + Vector(view).normalized() * dist
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for o in hidden:
        o.hide_render = False


if "--no-render" not in sys.argv:
    R = lambda n: os.path.join(ROOT, "renders", n)  # noqa: E731
    c.preview(R(f"{PKG}_L3.png"))
    body = context_body()
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.render.resolution_x, scene.render.resolution_y = 1000, 640
    seats = [o.name for o in cols["Interior"].objects if o.name.startswith("Seat_")]
    closeup(R(f"{PKG}_L3_driver.png"), (-1.0, 0.30, 0.72), 1.5, (-1.0, 0.45, 0.45), hide_objs=seats)
    closeup(R(f"{PKG}_L3_pedals.png"), (-0.75, 0.38, 0.58), 1.0, (-1.0, -0.35, 0.05),
            hide_objs=seats + ["Dashboard", "Steering_wheel", "Instrument_cluster", "Centre_console"])
    closeup(R(f"{PKG}_L3_console_lpg.png"), (-1.35, 0.03, 0.50), 0.9, (-0.6, -0.5, 1.0), hide_objs=seats)
    closeup(R(f"{PKG}_L3_obd.png"), (-1.06, -0.32, 0.62), 0.45, (-0.5, -0.2, 1.0),
            hide_objs=seats + ["Lids_glove_box", "Cover_OBD_socket", "Dashboard", "Instrument_cluster"])
    closeup(R(f"{PKG}_L3_fuse.png"), (-1.15, 0.62, 0.82), 0.7, (-1.0, -0.15, 0.15), hide_objs=seats + ["Steering_wheel"])
    closeup(R(f"{PKG}_L3_headlamp.png"), (0.58, 0.62, 0.72), 0.9, (-0.7, 0.3, 0.8))
    closeup(R(f"{PKG}_L3_headlamp_outside.png"), (0.55, 0.0, 0.60), 2.6, (1.0, -0.6, 0.35), hide_cols=())
    open_boot = ["Tailgate", "Roof", "Roof_carrier_L", "Roof_carrier_R", "Frame_roof_R",
                 "Pillar_D_R", "Side_panel_rear_R", "Bumper_rear", "Rear_panel", "Grab_handle_tailgate"]
    closeup(R(f"{PKG}_L3_boot.png"), (-3.10, 0.0, 0.80), 2.6, (-0.9, -0.6, 1.1), hide_cols=("Glass",),
            hide_objs=open_boot)
    closeup(R(f"{PKG}_L3_tail_lamp.png"), (-3.44, -0.74, 0.90), 1.2, (0.8, 0.55, 0.3),
            hide_objs=["Trim_boot", "Trim_boot_flap_R", "Cover_luggage_space",
                       "Rear_bench_backrest", "Rear_bench_headrests"])
    closeup(R(f"{PKG}_L3_rear.png"), (-3.4, 0.0, 0.85), 3.2, (-1.0, -0.45, 0.25), hide_cols=())
    closeup(R(f"{PKG}_L3_seats.png"), (-2.0, 0.0, 0.70), 3.0, (0.3, -1.0, 0.6))
