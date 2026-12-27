"""Level 3: interior and lighting of the Dacia Logan MCV II estate (K52, 2014, LHD), repair detail.

Systems built here: Interier, Osvetleni (common.PACKAGES["InterierSvetla"]).
Self-contained: the body surface helpers (plan lines of the front and rear faces, tailgate surface,
floor heights) are copied from Karoserie_L2.py so the lamps and seats sit where the L2 body has them;
nothing is loaded from the L2 .blend. Object names of the L2 parts are kept; new parts are named after
the part they belong to (Svetlomet_L_vicko_H4, Svetlo_zadni_P_drzak_zarovek, ...).

Run:  blender -b --factory-startup --python scripts/InterierSvetla_L3.py
Out:  parts/InterierSvetla_L3.blend, renders/InterierSvetla_L3*.png

Sources (with what each gave; also reference/L3_InterierSvetla.csv, stav/L3_InterierSvetla.md):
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
PKG = "InterierSvetla"
HANDBOOK = "https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf"
EST = "odhad podle fotografii Logan II, napasovany na karoserii Karoserie_L2"
S_POSTE = f"{HANDBOOK} s. 1.42-1.43 (Poste de conduite direction a gauche, legenda 1-38)"
S_BULB_F = f"{HANDBOOK} s. 5.15-5.16 (feux avant: H4 anti U.V., PY21W objimka 1/4 otacky, kryt zarovky)"
S_BULB_R = (f"{HANDBOOK} s. 5.21-5.22 (version break: tapis 17, vis 19, languette 20, P21/5W, PY21W, P21W, P21W; "
            "3e feu stop P21W pres kufr)")
S_REAR_OE = ("https://www.winparts.ie/car-lights/lighting/car-lighting/tail-light/c29/combination-rearlight-553-1902r-ue-depo/"
             "p1327273.html (OE 265502081R, Logan MCV II od 02.2013, P21W/PY21W/P21/5W)")
S_PEDAL = ("https://winparts.co.uk/sensors-electronics/pedals/accelelator-pedal/c1647/accelerator-pedal-set/p1764482.html "
           "(Meat&Doria 83700 = OE 180022703R, Logan II D4F 732/734: 2 otvory pro uchyceni, ovalny konektor 6 pinu, LHD)")
S_OBD = "https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1 (dno odkladaci schranky spolujezdce)"
S_J1962 = "SAE J1962 (zasuvka OBD-II: 16 pinu ve dvou radach po 8, tvar D)"
S_FUSE = (f"{HANDBOOK} s. 1.43 (38 Trappe a fusibles = posledni polozka legendy, vnejsi konec palubky u ridice) a "
          "s. 5.27-5.31 (trappe A, pinzeta na rubu, pojistky A GPL, 19 vstrikovani, 34 diagnosticka zasuvka)")
S_FOG = ("https://cdn.group.renault.com/dac/rs/katalog/logan_mcv_i_mcv_stepway.pdf.asset.pdf/23eb8d2990.pdf "
         "(mlhovky jen Laureate); typ H16LL: " + HANDBOOK + " s. 5.17 (vydani 2016+)")
SIDES = ((1, "L"), (-1, "P"))   # L = +Y (driver side, LHD), P = -Y

c.reset_scene()
GROUP = ("Interier", "Osvetleni")
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
M_METAL = c.material("L3_kov", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
M_RUBBER = c.material("L3_guma", (0.04, 0.04, 0.04, 1.0), roughness=0.9)
M_CONN = c.material("L3_konektor", (0.55, 0.10, 0.65, 1.0), roughness=0.5)
M_BULB = c.material("L3_zarovka", (1.0, 0.90, 0.55, 1.0), roughness=0.2)
M_LENS_CLEAR = c.material("L3_sklo_svetla", (0.85, 0.90, 0.95, 1.0), roughness=0.1)
M_LENS_RED = c.material("L3_sklo_cervene", (0.75, 0.05, 0.05, 1.0), roughness=0.2)
M_LENS_AMBER = c.material("L3_sklo_oranzove", (0.95, 0.50, 0.05, 1.0), roughness=0.2)
M_TRIM = c.material("L3_cal_ouneni", (0.30, 0.30, 0.32, 1.0), roughness=0.8)
M_SEAT = c.material("L3_potah_sedadel", (0.12, 0.12, 0.14, 1.0), roughness=0.9)
HIGHLIGHT = c.material("Interier_hledany_dil", (0.95, 0.15, 0.55, 1.0))
M_WARN = c.material("L3_kontrolka", (1.0, 0.65, 0.0, 1.0), roughness=0.2)

# --- Body geometry copied from KaroserieSkla_L3.py (same values, so the parts fit that body) -----------
def bp_x(px):
    """Blueprint pixel column -> model X (KaroserieSkla_L3: Logan MCV 2013 side view, scaled by the wheelbase)."""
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
SCREEN_BASE = (-0.215, 1.040)    # windscreen bottom edge (KaroserieSkla_L3, blueprint)
SCREEN_TOP = (-1.005, 1.450)
DOOR_B = -1.459                  # B-pillar / front door rear edge
GATE_REAR = -3.625
GLASS_TOP_Z, GLASS_BOT_Z = bp_z(58), bp_z(202)
PLATE = (0.28, 0.705, 0.865)
STOP3 = Vector((bp_x(175) + 0.025, 0.0, GLASS_TOP_Z + 0.022))   # spoiler opening of the third brake light
HL_OUTLINE = bp([(1605, 268), (1610, 292), (1650, 332), (1700, 347), (1760, 352), (1760, 262), (1700, 256)])
HL_Y0, HL_Y1 = 0.385, 0.855      # headlamp opening (KaroserieSkla_L3)
RL_Z0, RL_Z1, RL_XF = 0.811, 1.158, -3.33   # rear lamp opening in the quarter panel (KaroserieSkla_L3)
RAIL_PROFILE = bp([(1000, 29), (950, 20), (900, 14), (800, 8), (650, 8), (500, 12), (400, 16), (300, 23),
                   (250, 31)])
ROOF = [(-1.00, 1.452), (-1.165, 1.466)] + [(x, min(c.HEIGHT, z - 0.031)) for x, z in RAIL_PROFILE[1:]] + [
    (-3.075, 1.462)]
RD_TOP = (-2.709, 0.60, 0.700)   # rear damper top mount (ZadekBrzdyKola_L3 / KaroserieSkla_L3 tower)
COL_JOINT = Vector((-0.59, 0.32, 0.53))       # ROZHRANI.md: upper column meets Podvozek intermediate shaft
OBD_POS = Vector((-1.06, -0.30, 0.61))        # ROZHRANI.md
LPG_POS = Vector((-1.30, 0.045, 0.47))        # ROZHRANI.md
PEDAL_PAD = Vector((-0.95, 0.30, 0.40))       # ROZHRANI.md
ACC_CONN = Vector((-0.63, 0.29, 0.672))       # RizeniMotoru_L3 Konektor_pedal_plynu (plugs in from above)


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


def make(name, bm, system, note="", poruchy="", source=EST, level=1, mat=None, bevel=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])
    if bevel:
        m = obj.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 3
        m.limit_method = "ANGLE"
    c.tag(obj, system, level, source, note, poruchy)
    return obj


def part(name, system, builder, note="", poruchy="", source=EST, level=1, mat=None, bevel=0.0):
    bm = bmesh.new()
    builder(bm)
    return make(name, bm, system, note, poruchy, source, level, mat, bevel)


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
    me = bpy.data.meshes.new("_rez")
    bm.to_mesh(me)
    bm.free()
    tool = bpy.data.objects.new("_rez", me)
    bpy.context.scene.collection.objects.link(tool)
    mod = obj.modifiers.new("Bool", "BOOLEAN")
    mod.object = tool
    mod.operation = op
    obj.modifiers.move(obj.modifiers.find(mod.name), 0)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool)
    bpy.data.meshes.remove(me)


WATER = ("Kudy teče voda k elektrice v kabině: ucpané odtoky vodního kanálu pod čelním sklem, netěsné lepení "
         "čelního skla nebo průchodka přepážky – voda kape pod palubní desku na pojistkovou skříň a konektory.")

# =============================================================================================
# INTERIER - dashboard, cluster, glove box, fuse flap
# =============================================================================================
# Side profile: the top runs forward under the windscreen to just behind the plenum cover (KaroserieSkla_L3:
# glass base (-0.215, 1.040), plenum up to X -0.312), staying under the glass line and over the heater air
# intake (Sani_vzduchu_topeni, top Z 0.98); the lower front edge
# stays above the harness that RizeniMotoru routes behind the dash (Z ~0.87 at X -0.70).
DASH = [(-0.325, 1.06), (-0.60, 1.075), (-0.92, 1.075), (-1.10, 1.00), (-1.16, 0.90), (-1.13, 0.73), (-0.97, 0.69),
        (-0.80, 0.79), (-0.72, 0.905), (-0.60, 0.93), (-0.43, 0.99), (-0.325, 1.00)]
DASH_HW = 0.60                   # ends at the inner door trims (front doors from Y 0.611, KaroserieSkla_L3)


def dash(bm):
    add_prism(bm, DASH, -DASH_HW, DASH_HW)


def vents(bm):
    # side air vents (handbook 1, 11) and centre vents (7): round outer, rectangular centre
    for s in (1, -1):
        add_lathe(bm, [(0, 0.035), (0.02, 0.035)], (-1.12, s * 0.56, 0.94), (-1, 0, 0), 20)
    add_box(bm, (-1.12, 0, 0.94), (0.03, 0.20, 0.06))


dk = part("Palubni_deska", "Interier", dash,
          "palubni deska pres celou sirku (profil od spodku celniho skla po kolena), vyrezy pro pristrojovy "
          "stit, odkladaci schranku a stredovy panel; bocni a stredove vyduchy (prirucka 1, 7, 11); tvar odhad. "
          "Pod ni zleva: pojistkova skrin za dvirky (38), pedaly, svazek z pruchodky prepazky; vpravo schranka "
          "s OBD zasuvkou. Demontaz cele desky je prace na den (airbag, sloupek) - k OBD ani pojistkam neni treba.",
          "Pod ní jsou pojistková skříň v kabině (dvířka na vnějším konci vlevo, příručka 38), konektory svazku "
          "a řídicí jednotky. " + WATER, source=EST + "; vyduchy a polozky podle " + S_POSTE, mat=M_TRIM)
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


part("Pristrojovy_stit", "Interier", cluster,
     "pristrojovy stit (prirucka 4 Tableau de bord): otackomer vlevo, rychlomer vpravo, uprostred LCD palubniho "
     "pocitace a stavu benzinu; kontrolky v mezikruzi a mezi budiky; vzadu jeden konektor; drzi ho 2 srouby "
     "Torx za krytem (odhad). U verze LPG ukazuje hladinu LPG az prepinac na konzole. Usporadani budiku odhad.",
     "Svítí kontrolka motoru – číst chyby přes OBD (adaptér Vgate do zásuvky ve schránce). Nesvítí štít: "
     "pojistka 19 (vstřikování, palubní deska) nebo 31 v kabině.", source=EST + "; pojistky " + S_FUSE)
part("Kontrolka_motoru", "Interier",
     lambda bm: add_lathe(bm, [(0, 0.006), (0.003, 0.006)], (CLUSTER_X - 0.003, 0.37, 0.985), (-1, 0, 0), 12),
     "kontrolka poruchy motoru (oranzovy symbol motoru, EOBD/MIL) v pristrojovem stitu mezi budiky; presna "
     "pozice ve stitu odhad. Rozsvitit se ma pri zapnuti klicku a zhasnout po nastartovani.",
     "Svítí trvale = ECU uložila chybu emisí (např. při chcípání nebo ztrátě výkonu): adaptér Vgate do OBD "
     "zásuvky ve schránce a přečíst kódy. Bliká = vynechávání zapalování, které ničí katalyzátor – nejezdit "
     "naplno. Po zapnutí klíčku nesvítí vůbec = vadná žárovka/štít, kontrola nefunguje.",
     source=EST, mat=M_WARN)

# fuse box flap (handbook 38, last legend item = outer driver-side end of the dashboard)
FUSE_C = Vector((-1.125, 0.53, 0.78))
part("Dvirka_pojistkove_skrine", "Interier",
     lambda bm: (add_plate(bm, [(FUSE_C.x, 0.47, 0.735), (FUSE_C.x, 0.59, 0.735), (FUSE_C.x, 0.59, 0.83),
                                (FUSE_C.x, 0.47, 0.83)], 0.006, (-1, 0, 0)),
                 add_box(bm, (FUSE_C.x - 0.004, 0.475, 0.78), (0.004, 0.012, 0.03)),      # notch 1 to lever
                 add_box(bm, (FUSE_C.x + 0.012, 0.53, 0.79), (0.012, 0.03, 0.06))),       # fuse puller on its back
     "dvirka pojistkove skrine v kabine (prirucka: 38 Trappe a fusibles, s. 5.27 trappe A) na vnejsim konci "
     "palubni desky u nohou ridice; vypacit za zarez 1, na rubu dvirek je pinzeta na pojistky. Za nimi "
     "pojistkova skrin (system Elektrika): A preruseni okruhu LPG / LPG+benzin, 19 vstrikovani a palubni "
     "deska, 34 diagnosticka zasuvka a radio, 33 zapalovac, 18 brzdova svetla. Strana podle poradi legendy; "
     "presna poloha odhad.",
     "Nefunguje OBD adaptér (Vgate nesvítí): pojistka 34. Auto nejede na LPG: pojistka A (a pojistka LPG "
     "v motorovém prostoru, skříň B). Nesvítí brzdovky: pojistka 18. Vytáhnout pinzetou z rubu dvířek, "
     "přerušený drátek = spálená; nahradit jen stejnou hodnotou. " + WATER, source=S_FUSE, level=2, mat=M_TRIM)


def glove_bin(bm):
    # floor Z 0.614..0.626 in pieces round the opening for the OBD cover
    add_box(bm, (-1.1175, -0.41, 0.62), (0.045, 0.34, 0.012))
    add_box(bm, (-1.0025, -0.41, 0.62), (0.045, 0.34, 0.012))
    add_box(bm, (-1.06, -0.4575, 0.62), (0.07, 0.245, 0.012))
    add_box(bm, (-1.06, -0.2525, 0.62), (0.07, 0.025, 0.012))
    add_box(bm, (-0.98, -0.41, 0.715), (0.012, 0.34, 0.18))                 # front wall
    for d in (0.17, -0.17):
        add_box(bm, (-1.06, -0.41 + d, 0.715), (0.16, 0.012, 0.18))


ob = part("Odkladaci_schranka", "Interier", glove_bin,
          "odkladaci schranka spolujezdce (prirucka 13 Boite a gants), dno Z 0.62; v jejim dne kryt OBD zasuvky "
          "(klavkarr); vanu drzi srouby zespodu palubky (odhad); rozmer odhad",
          "Ulomený zámek víka; víko drží jen dva čepy.", source=S_OBD + "; rozmer " + EST, mat=M_TRIM)
part("Vika_odkladaci_schranky", "Interier",
     lambda bm: (add_plate(bm, [(-1.152, -0.235, 0.635), (-1.152, -0.585, 0.635), (-1.168, -0.585, 0.80),
                                (-1.168, -0.235, 0.80)], 0.012, (-1, 0, 0)),
                 add_box(bm, (-1.172, -0.41, 0.785), (0.012, 0.08, 0.02))),
     "viko schranky s madlem a zamkem; otevira se dolu na dvou cepech; odhad",
     "Ulomený zámek nebo čep – víko se samo otvírá.", mat=M_TRIM)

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


part("OBD_zasuvka", "Interier", obd,
     "diagnosticka zasuvka OBD-II (SAE J1962: 16 pinu ve dvou radach po 8 v pouzdru tvaru D) v dne odkladaci "
     "schranky spolujezdce za krytkou (klavkarr, Logan 2 2012-2016); otvor miri nahoru do schranky, zasuvka "
     "je prisroubovana dvema srouby k drzaku pod dnem; zespodu do ni vede svazek Svazek_OBD (Pohon). Adapter "
     "Vgate se zasune shora po sundani krytky. Pin 16 +12 V (pojistka 34), piny 4/5 kostra, 6/14 CAN. "
     "Poloha ve schrance odhad.",
     "Adaptér se nepřipojí nebo nesvítí: spálená pojistka 34 (diagnostická zásuvka a rádio) v pojistkové "
     "skříni za dvířky vlevo u nohou řidiče, zkorodované piny, chybí kostra (piny 4/5). Adaptér nechaný "
     "v zásuvce trvale vybíjí baterii – po čtení vytáhnout.",
     source=f"{S_OBD}; tvar {S_J1962}; pojistka {S_FUSE}", level=3, mat=HIGHLIGHT)
part("Kryt_OBD_zasuvky", "Interier",
     lambda bm: (add_box(bm, (-1.06, -0.30, 0.6285), (0.066, 0.066, 0.005)),
                 add_box(bm, (-1.06, -0.268, 0.632), (0.03, 0.004, 0.004))),
     "krytka OBD zasuvky v dne schranky, vypaci se za vybrani u kraje (prstem nebo plochym sroubovakem); odhad",
     "Krytka se ztrácí – bez ní padají do zásuvky drobnosti ze schránky.", source=S_OBD, mat=M_TRIM)

# =============================================================================================
# INTERIER - centre console, gear lever, handbrake, LPG switch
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


con = part("Stredova_konzola", "Interier", console,
           "stredovy panel pod palubkou (radio 16, ovladani topeni 17, zapalovac 23, spinace) a konzola na tunelu "
           "s manzetou radici paky, prepinacem LPG a strbinou rucni brzdy; konzolu na tunelu drzi 2-3 samorezne "
           "srouby vpredu a vzadu (odhad); pod ni seridovaci matice rucni brzdy a svazek k prepinaci LPG. Tvar odhad.",
           "Uvolněné konektory za rádiem a ovládáním topení; pod konzolou se drží voda z rozlitého pití "
           "na konektoru přepínače LPG.", source=EST + "; polozky " + S_POSTE, mat=M_TRIM)
bool_with(con, lambda bm: add_box(bm, (-1.13, 0, 0.86), (0.04, 0.18, 0.05)))     # radio slot
add_to(con, tunnel_console)


def heater(bm):
    for y in (0.065, 0.0, -0.065):
        add_lathe(bm, [(0, 0.022), (0.012, 0.022), (0.022, 0.012)], (-1.125, y, 0.72), (-1, 0, 0), 20)
    add_lathe(bm, [(0, 0.012), (0.01, 0.012)], (-1.12, 0.09, 0.64), (-1, 0, 0), 16)   # cigarette lighter


part("Ovladani_topeni", "Interier", heater,
     "tri otocne ovladace topeni/ventilace (prirucka 17) a zapalovac (23, pojistka 33) na stredovem panelu; odhad",
     "Nefunguje ventilátor na nižší stupně = vadný předřadný odpor u ventilátoru (pod palubní deskou vpravo); "
     "zapalovač: pojistka 33.", source=EST + "; " + S_FUSE)

GEAR_BASE = Vector((-1.12, 0, TUN_TOP + 0.02))
GEAR_KNOB = Vector((-1.20, 0, 0.73))


def gear(bm):
    add_rod(bm, GEAR_BASE, GEAR_KNOB - Vector((0, 0, 0.02)), 0.008)
    add_lathe(bm, [(0, 0.012), (0.01, 0.026), (0.04, 0.028), (0.06, 0.020), (0.065, 0.0)],
              GEAR_KNOB - Vector((0, 0, 0.02)), (GEAR_KNOB - GEAR_BASE), 20)     # knob
    add_lathe(bm, [(0, 0.05), (0.03, 0.04), (0.06, 0.028), (0.09, 0.016), (0.11, 0.010)],
              Vector((-1.15, 0, 0.48)), (GEAR_KNOB - GEAR_BASE), 16)             # gaiter


part("Radici_paka", "Interier", gear,
     "radici paka 5 st. s hlavici a manzetou (prirucka 27) vpredu na konzole tunelu; pod konzolou mechanismus "
     "s lanky k prevodovce JH3 (Pohon); poloha odhad",
     "Vůle a nepřesné řazení (opotřebená kulisa, vytahaná lanka), roztržená manžeta – pod ní dvě matice "
     "kulisy (odhad 10 mm).", source=EST + "; poradi " + S_POSTE)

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


part("Paka_rucni_brzdy", "Interier", handbrake,
     "paka rucni brzdy (prirucka 25) na tunelu mezi prednimi sedadly za prepinacem LPG; drzak na tunelu na "
     "2 sroubech (odhad M8); vpredu pod konzolou tahlo s vahadlem a seridovaci matici (odhad 10 mm), odtud "
     "dve lanka k zadnim bubnum (Brzdy). Pristup k matici: vypacit/ odsroubovat konzolu na tunelu.",
     "Páka jde vysoko a brzda nedrží: dotáhnout seřizovací matici pod konzolou (napřed seřídit zadní "
     "bubny). Zarezlá lanka u bubnů – brzda zůstane zabrzděná. Spínač kontrolky ruční brzdy u páky.",
     source=EST + "; poradi " + S_POSTE)


def lpg_switch(bm):
    x, y, z = LPG_POS
    add_plate(bm, [(x + u, y + v, z - 0.035) for u, v in rrect(0, 0, 0.034, 0.016, 0.006)], 0.040, (0, 0, 1))
    add_box(bm, (x, y, z + 0.007), (0.074, 0.038, 0.004))                              # bezel
    for k in range(5):                                                                 # gauge LEDs
        add_lathe(bm, [(0, 0.0025), (0.002, 0.0025)], (x - 0.024 + 0.008 * k, y + 0.008, z + 0.009), (0, 0, 1), 8)
    add_box(bm, (x + 0.012, y - 0.008, z + 0.010), (0.03, 0.012, 0.004))             # push button
    add_box(bm, (x, y, z - 0.045), (0.03, 0.02, 0.012))                                # connector at the bottom


part("LPG_prepinac", "Interier", lpg_switch,
     "prepinac benzin/LPG s ukazatelem hladiny LPG (4 zelene + 1 cervena LED) a kontrolkami rezimu "
     "(zluta = benzin, zelena = LPG) na konzole mezi radici pakou a pakou rucni brzdy (prirucka 26 Commande "
     "GPL); zacvaknuty do konzoly, vespod konektor svazku LPG_svazek_prepinac (Pohon); vyndava se po "
     "vypaceni nahoru. Strana konzoly a presna poloha X odhad - overit na aute.",
     "Nepřepne na LPG: motor ještě studený (zelená bliká a čeká), prázdná nádrž LPG, spálená pojistka A "
     "v kabině nebo pojistka LPG v motorovém prostoru (skříň B), vadný ventil/reduktor; při poruše přepne "
     "sám na benzín. Žlutá svítí, zelená bliká a pípá = porucha systému LPG. Ukazatel ukazuje nesmysly: "
     "konektor pod přepínačem nebo snímač hladiny na multiventilu v jamce rezervy (voda).",
     source=f"{S_POSTE}; pojistky {S_FUSE}", level=2, mat=HIGHLIGHT)

# =============================================================================================
# INTERIER - steering wheel and upper column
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


part("Volant", "Interier", steering_wheel,
     "volant prumer cca 370 mm (vnejsi), uprostred airbag ridice (prirucka 5), tri ramena; drzi ho jedna "
     "matice na drazkovani hridele pod airbagem (odhad M16); demontaz smi jen servis (airbag). Prumer: "
     "potahy volantu prodavane na Logan II jsou 37-38 cm (nepřímý zdroj); poloha odhad.",
     "Svítí kontrolka airbagu: opotřebený spirálový kabel (rotační kontakt) pod volantem nebo konektor "
     "pod sedadlem.", source="odhad; nepřímo https://www.ebay.com/itm/267536701482 (potah 37-38 cm)")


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


part("Sloupek_rizeni", "Interier", column,
     "horni sloupek rizeni: hridel v trubce, plastovy kryt se spinaci skrinkou a pakami, konzola pod palubkou "
     "na 2 sroubech (odhad M8, 13 mm) a paka nastaveni vysky volantu (prirucka s. 1.13: paka 1); konci "
     "v hornim kloubu mezihridele (-0.59, 0.32, 0.53) u prepazky (ROZHRANI.md), odtud dolu = Rizeni. Sklon odhad.",
     "Vůle ve sloupku nebo kloubu, paka výšky nedrží. Sloupek se při nárazu zasouvá – po nehodě vyměnit.",
     source=EST + f"; nastaveni {HANDBOOK} s. 1.13; rozhrani ROZHRANI.md")
part("Spinaci_skrinka", "Interier",
     lambda bm: (add_lathe(bm, [(0, 0.022), (0.05, 0.020)], WHEEL + CD * 0.17 - SIDE * 0.06, -SIDE, 20),
                 add_box(bm, WHEEL + CD * 0.17 - SIDE * 0.115 - UP * 0.01, (0.02, 0.02, 0.012))),
     "spinaci skrinka s klicem na prave strane krytu sloupku (prirucka 30 Contacteur de demarrage), kolem "
     "zamku anténa imobilizeru; zezadu konektor; odhad",
     "Opotřebená spínací skříňka: auto nenaskočí nebo za jízdy vypadne zapalování (jako chcípnutí, ale "
     "zhasne i palubní deska). Kontrolka imobilizéru bliká = klíč nerozpoznán.", source=EST + "; " + S_POSTE)
for nm, s, note, fault in (
        ("Paka_prepinace_svetel", 1, "levá paka: smerovky, svetla, mlhovky, houkacka (prirucka 3)",
         "Vadný spínač světel: nesvítí potkávací nebo dálková na obou stranách – nejdřív pojistky v kabině."),
        ("Paka_prepinace_steracu", -1, "prava paka: sterace a ostrikovac predni i zadni, palubni pocitac (prirucka 6)",
         "Nefunguje zadní stěrač: spíš zalomený svazek v průchodce pátých dveří než páka.")):
    part(nm, "Interier",
         lambda bm, s=s: add_rod(bm, WHEEL + CD * 0.12 + SIDE * s * 0.06, WHEEL + CD * 0.10 + SIDE * s * 0.20
                                 + UP * 0.02, 0.007, 10),
         note + "; obe paky v jednom bloku pod volantem (prepinac pod volantem s rotacnim kontaktem airbagu); odhad",
         fault, source=EST + "; " + S_POSTE)

# =============================================================================================
# INTERIER - pedals
# =============================================================================================
PIVOT_Z, PIVOT_X = 0.82, -0.66


def pedal_box(bm):
    # bracket against the cabin face of the firewall (FIREWALL_IN), on the 4 servo studs that come through the
    # body's holes at SERVO (Y 0.36, Z 0.72) +-0.05 (KaroserieSkla_L3)
    add_box(bm, (FIREWALL_IN - 0.041, 0.40, 0.73), (0.08, 0.18, 0.14))
    for y in (0.31, 0.41):
        for z in (0.67, 0.77):
            add_bolt(bm, (FIREWALL_IN - 0.088, y, z), (1, 0, 0), 0.008, 0.013, 0.085)  # nuts on the servo studs
    add_rod(bm, (PIVOT_X, 0.30, PIVOT_Z), (PIVOT_X, 0.54, PIVOT_Z), 0.008)               # pivot shaft


part("Pedalovy_blok", "Interier", pedal_box,
     "konzola pedalu spojky a brzdy na prepazce; drzi na stejnych 4 svornicich jako posilovac brzd (Podvozek, "
     "stred Y 0.36), matice M8 13 mm zevnitr kabiny pod palubkou; spolecna osa pedalu; odhad",
     "Vrzání pedálů: vyschlé pouzdro na ose. Uvolněné matice svorníků posilovače – pedál brzdy pruží.")


def hanging_pedal(bm, y, pad_y, pad_z=0.40, pad_x=-0.90, clevis=None):
    add_box(bm, (PIVOT_X, y, PIVOT_Z), (0.03, 0.03, 0.04))
    knee = Vector((PIVOT_X - 0.10, (y + pad_y) / 2, PIVOT_Z - 0.18))
    add_rod(bm, (PIVOT_X, y, PIVOT_Z), knee, 0.009)
    add_rod(bm, knee, (pad_x + 0.01, pad_y, pad_z + 0.04), 0.009)
    add_plate(bm, [(pad_x, pad_y + u, pad_z + v) for u, v in rrect(0, 0, 0.04, 0.035, 0.01)], 0.012, (-1, 0, 0.3))
    if clevis:
        add_rod(bm, (PIVOT_X - 0.01, y, clevis), (FIREWALL_IN - 0.005, y, clevis), 0.005)  # pushrod/cable hook


part("Pedal_spojky", "Interier", lambda bm: hanging_pedal(bm, 0.45, 0.55, clevis=0.74),
     "zaveseny pedal spojky na spolecne ose; nahore hacek lanka spojky od prepazky (-0.58, 0.45, 0.62) (Pohon); "
     "lanko s automatickym docilovanim (odhad); poloha odhad",
     "Vytahané nebo přetržené lanko spojky (Pohon), opotřebený čep – pedál vrže, spojka bere vysoko.")
part("Pedal_brzdy", "Interier", lambda bm: hanging_pedal(bm, 0.36, 0.43, clevis=0.72),
     "zaveseny pedal brzdy; vidlice tahla posilovace v ose posilovace (Y 0.36, Z 0.72; Podvozek); odhad",
     "Pedál propadá nebo je tvrdý: posilovač nebo hlavní válec (Podvozek). Vrže: čep pedálu.")
part("Spinac_brzdovych_svetel", "Interier",
     lambda bm: (add_lathe(bm, [(0, 0.010), (0.035, 0.010)], (-0.625, 0.33, 0.78), (-1, 0, 0), 12),
                 add_rod(bm, (-0.66, 0.33, 0.78), (-0.67, 0.33, 0.78), 0.004),
                 add_box(bm, (-0.62, 0.33, 0.795), (0.02, 0.018, 0.015))),
     "spinac brzdovych svetel v konzole pedalu, kolik dosedá na rameno pedalu brzdy; vzadu konektor; "
     "zajisti se pootocenim o 1/4 (odhad); poloha odhad",
     "Nesvítí brzdovky nebo svítí trvale (pojistka 18 v kabině); ECU spínač čte – vadný spínač umí "
     "dělat chyby čidla pedálu a nefunkční tempomat. Kontrola: brzdovky zezadu, konektor na spínači.",
     source=EST + "; " + S_FUSE)

ACC_MOD = Vector((-0.63, 0.27, 0.612))


def accel(bm):
    # base plate above the steering-column grommet (Prepazka_pruchodka_sloupku, top Z 0.59) and inboard of the
    # pedal box
    add_box(bm, (FIREWALL_IN - 0.009, 0.255, 0.648), (0.016, 0.07, 0.11))                   # base plate
    for z in (0.612, 0.684):
        add_bolt(bm, (FIREWALL_IN - 0.032, 0.255 + (0.02 if z > 0.65 else -0.02), z), (1, 0, 0), 0.006, 0.010, 0.03)
    add_lathe(bm, [(0, 0.03), (0.05, 0.03)], ACC_MOD + Vector((0, -0.025, 0)), (0, 1, 0), 20)  # sensor drum
    # oval 6-pin socket on top, open upwards; its mouth (Z 0.659) takes RizeniMotoru's Konektor_pedal_plynu
    add_plate(bm, [(ACC_CONN.x + u, ACC_CONN.y + v, 0.638) for u, v in rrect(0, 0, 0.012, 0.007, 0.006)],
              0.021, (0, 0, 1))
    add_rod(bm, ACC_MOD, PEDAL_PAD + Vector((0.015, 0, 0.06)), 0.007)                       # arm
    add_plate(bm, [(PEDAL_PAD.x, PEDAL_PAD.y + u, PEDAL_PAD.z + v) for u, v in rrect(0, 0, 0.03, 0.06, 0.01)],
              0.012, (-1, 0, 0.35))                                                          # pad


part("Pedal_plynu", "Interier", accel,
     "elektronicky pedal plynu (OE 180022703R, Meat&Doria 83700: 2 otvory pro uchyceni, ovalny konektor 6 pinu "
     "= dva potenciometry): zaveseny modul na svisle casti prepazky vlevo od tunelu, snimac polohy v buben "
     "u osy, rameno se slapkou u (-0.95, 0.30, 0.40) (ROZHRANI.md); konektor je nahore na modulu, svazek "
     "Svazek_pedal_plynu (Pohon). Montaz 2 srouby/matice (odhad M6, 10 mm). Poloha modulu odhad.",
     "Vadný snímač polohy pedálu nebo vlhký/zkorodovaný konektor: motor nereaguje na plyn, nouzový režim "
     "s volnoběhem, kontrolka motoru, chyby P2135/P2138/P2122-P2128. Při chcípání po dešti odpojit "
     "a prohlédnout konektor nahoře na modulu (zelenkavé piny = voda z průchodky přepážky).",
     source=S_PEDAL + "; poloha slapky ROZHRANI.md; modul " + EST, level=2)
part("Packa_otevirani_kapoty", "Interier",
     lambda bm: (add_box(bm, (-0.95, 0.58, 0.52), (0.05, 0.03, 0.09)),
                 add_rod(bm, (-0.93, 0.58, 0.55), (-0.87, 0.60, 0.53), 0.003),     # under the cabin fuse box
                 add_rod(bm, (-0.87, 0.60, 0.53), (FIREWALL_IN - 0.005, 0.66, 0.62), 0.003)),
     "packa odjisteni kapoty vlevo u nohou ridice (prirucka 34) s lankem pres prepazku k zamku; poloha odhad",
     "Natažené nebo zarezlé lanko – kapota se neodjistí; nouzově přes mřížku zámek páčit.",
     source=EST + "; " + S_POSTE)

# =============================================================================================
# INTERIER - seats
# =============================================================================================
SEAT = ("Zaseklé kolejnice, ulomená páčka sklonu opěradla, prosezený sedák; pod sedadlem konektor předpínače "
        "pásu a bočního airbagu (podle výbavy, žlutý) – vlhkost nebo posunutím sedadla vytržený konektor = "
        "kontrolka airbagu.")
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


for nm, y in (("ridic", 0.37), ("spolujezdec", -0.37)):
    part(f"Sedadlo_{nm}_sedak", "Interier", lambda bm, y=y: seat_cushion(bm, y),
         "sedak predniho sedadla s bocnimi valy na kostre s kolejnicemi; u ridice vyskove nastaveni (podle vybavy); "
         "rozmery a H-bod odhad", SEAT, mat=M_SEAT, bevel=0.015)
    part(f"Sedadlo_{nm}_operadlo", "Interier", lambda bm, y=y: seat_back(bm, y),
         "operadlo sklonene cca 18 st., bederni vyklenuti; pant s kolecem/packou sklonu na vnejsi strane; odhad",
         SEAT, mat=M_SEAT, bevel=0.015)
    hp = Vector((SEAT_X - 0.25 - 0.64 * math.sin(math.radians(18)), y, 0.49 + 0.64 * math.cos(math.radians(18))))
    part(f"Sedadlo_{nm}_oprerka", "Interier",
         lambda bm, hp=hp: (add_box(bm, hp + Vector((-0.03, 0, 0.12)), (0.08, 0.26, 0.17), -10),
                            *[add_rod(bm, hp + Vector((0.01, d, -0.04)), hp + Vector((-0.02, d, 0.06)), 0.006, 8)
                              for d in (0.07, -0.07)]),
         "opierka hlavy na dvou tyckach, tlacitko zamku v pouzdru (prirucka s. 3.23); odhad", mat=M_SEAT, bevel=0.01)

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
    part(f"Sedadlo_{nm}_kolejnice", "Interier", rails,
         "dve kolejnice podelneho posuvu se stojany, kazda na 2 sroubech do podlahy (4 srouby na sedadlo, odhad "
         "M10, hlava 16 mm nebo Torx); vpredu trmen posuvu, na vnejsi strane packa sklonu operadla, pod sedakem "
         "konektor predpinace/airbagu; odhad", SEAT, mat=M_METAL)

# rear bench: cushion tips forward (A), backrest split (B/C) depending on version (handbook 3.24)
BENCH_X0, BENCH_X1 = -2.04, -2.49
BENCH_SPLIT = 1.22 / 2 - 1.22 / 3     # 1/3 part on the driver side, 2/3 on the passenger side (estimate)
part("Zadni_lavice_sedak", "Interier",
     lambda bm: (add_prism(bm, [(BENCH_X0, 0.56), (BENCH_X0 - 0.02, 0.62), (BENCH_X1 + 0.04, 0.60),
                                (BENCH_X1, 0.54), (BENCH_X1, RAISED + 0.035), (BENCH_X0, RAISED + 0.035)], -0.61, 0.61),
                 *[add_box(bm, (BENCH_X0 + 0.02, s * 0.45, RAISED + 0.045), (0.04, 0.04, 0.02)) for s in (1, -1)]),
     "sedak zadni lavice na zvysene podlaze nad palivovou nadrzi; vpredu dva panty, sedak se preklapi "
     "dopredu k prednim sedadlum (prirucka s. 3.24: assise A); pod nim prikryv modulu palivoveho cerpadla "
     "(Pohon). Rozmery odhad.",
     "Pod sedákem je víko přístupu k palivovému čerpadlu a jeho konektoru (Pohon) – při chcípání na benzín "
     "tam kontrolovat konektor; pozor, aby po sklopení zapadly zámky.",
     source=EST + f"; funkce {HANDBOOK} s. 3.24-3.25", mat=M_SEAT, bevel=0.015)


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


part("Zadni_lavice_operadlo", "Interier", bench_back,
     "operadlo zadni lavice kombi, deleni 1/3-2/3 (dily B a C, prirucka s. 3.24 'suivant vehicule'); sklapi "
     "se po vlozeni zamku pasu do drzaku 1 a stisku tlacitka 2 / tahu tahla 3; nahore u boku zamky; ktera "
     "strana je 1/3 a zda je operadlo vubec delene, je otevrene. Rozmery odhad.",
     "Nezapadne zámek opěradla (bláto, popruh pásu v zámku) – opěradlo se při brzdění sklopí. "
     "Zaseklé tlačítko zámku: tahat za táhlo shora, ne páčit.", source=EST + f"; {HANDBOOK} s. 3.24-3.25",
     mat=M_SEAT, bevel=0.015)
part("Zadni_lavice_oprerky", "Interier",
     lambda bm: [(add_box(bm, (-2.78, y, 1.22), (0.07, 0.24, 0.14), -20),
                  *[add_rod(bm, (-2.75, y + d, 1.10), (-2.77, y + d, 1.17), 0.006, 8) for d in (0.06, -0.06)])
                 for y in (0.42, -0.42)],
     "zadni opierky hlavy na tyckach s tlacitkem 1 (prirucka s. 3.23); stredni opierka podle vybavy - "
     "nezname; odhad", mat=M_SEAT, bevel=0.01)

# =============================================================================================
# INTERIER - boot
# =============================================================================================
COVER_Z = 1.03            # under the D-pillar foot (KaroserieSkla_L3: Sloupek_D from Z 1.065)


def luggage_cover(bm):
    add_plate(bm, [(-2.74, 0.56, COVER_Z), (-2.74, -0.56, COVER_Z), (-2.98, -0.60, COVER_Z),
                   (-2.98, 0.60, COVER_Z)], 0.012, (0, 0, -1))                           # rigid shelf A
    add_rod(bm, (-2.95, 0.56, COVER_Z - 0.03), (-2.95, -0.56, COVER_Z - 0.03), 0.025, 16)  # roller drum
    add_plate(bm, [(-2.97, 0.55, COVER_Z - 0.01), (-2.97, -0.55, COVER_Z - 0.01), (-3.40, -0.58, COVER_Z + 0.02),
                   (-3.40, 0.58, COVER_Z + 0.02)], 0.003, (0, 0, -1))                    # soft part B pulled out
    add_rod(bm, (-3.40, 0.40, COVER_Z + 0.02), (-3.40, -0.40, COVER_Z + 0.02), 0.008, 8)   # handle 1 bar
    for s in (1, -1):
        add_box(bm, (-3.40, s * 0.59, COVER_Z + 0.02), (0.03, 0.03, 0.02))              # pegs to the D-pillar


part("Kryt_zavazadloveho_prostoru", "Interier", luggage_cover,
     "kryt zavazadloveho prostoru kombi (prirucka s. 3.31 Cache-bagages): pevna deska A za operadlem zadni "
     "lavice s navijakem, mekka roleta B natazena dozadu a zahaknuta koncem s madlem 1 do opor u sloupku D; "
     "sundani: roletu svinout, desku A nadzvednout a vytahnout. Modelovane auto ho ma. "
     "Rozmery a vyska odhad.",
     "Navíjecí pružina ztratí napětí nebo se roleta vysmekne z vedení – nesvine se; konce rolety se vylomí "
     "z opor u sloupků D.", source=f"{HANDBOOK} s. 3.31; rozmer " + EST, level=1)

TRIM_Y = 0.665
TRIM_IN = 0.535            # inner face of the arch/damper cover


def boot_trim(bm):
    z0 = BOOT_FLOOR + 0.003
    for s in (1, -1):
        y = s * TRIM_Y
        # upper panel over the full length, lower panel behind the wheel arch at full width
        # upper panel ends in front of the rear lamp (lamp from X -3.334, KaroserieSkla_L3 opening)
        add_prism(bm, [(-2.65, 0.80), (-3.32, 0.80), (-3.32, 1.045), (-3.25, 1.055), (-2.65, 1.02)],
                  y - 0.01, y + 0.01)
        add_prism(bm, [(-3.06, z0), (-3.42, z0), (-3.42, 0.80), (-3.06, 0.80)], y - 0.01, y + 0.01)
        # wheel-arch and damper cover inboard of the inner arch (Podbeh_zadni_vnitrni from Y 0.625) and of the
        # rear damper top-mount tower (KaroserieSkla_L3: X -2.749..-2.669, Y 0.56..0.64, top Z 0.699)
        ya = s * (TRIM_IN + 0.01)
        add_prism(bm, [(-2.65, 0.635), (-2.705, 0.635), (-2.705, z0), (-3.06, z0), (-3.06, 0.80), (-2.65, 0.80)],
                  ya - 0.01, ya + 0.01)
        add_box(bm, (-2.855, s * (TRIM_IN + TRIM_Y) / 2, 0.806), (0.41, TRIM_Y - TRIM_IN + 0.02, 0.012))
        add_box(bm, (-3.06, s * (TRIM_IN + TRIM_Y) / 2, (z0 + 0.80) / 2), (0.012, TRIM_Y - TRIM_IN, 0.80 - z0))
        add_box(bm, (-2.65, s * (TRIM_IN + 0.615) / 2, 0.7175), (0.012, 0.615 - TRIM_IN, 0.165))   # front, over the kick-up
        for x, yy in ((-2.80, 0.48), (-3.38, TRIM_Y - 0.04)):                   # lashing eyes (handbook 3.27)
            add_rod(bm, (x, s * yy, z0 + 0.01), (x, s * yy, z0 + 0.04), 0.01, 8)


trim = part("Oblozeni_kufru", "Interier", boot_trim,
            "bocni oblozeni zavazadloveho prostoru s krytem podbehu a horniho uchyceni zadniho tlumice (vezicka "
            "X -2.709, Y +-0.60, Z 0.70 - po sundani krytu je pristup k matici tlumice) a oky na upevneni (prirucka "
            "s. 3.27); vzadu "
            "v nem dvirka pristupu k zadni svitilne (prirucka: tapis 17); za oblozenim vzpery, svazky ke svitilnam, "
            "vlevo osvetleni kufru; drzi na plastovych pristrich (odhad); tvar odhad",
            "Pod obložením se drží voda z netěsné svítilny, bočního okna nebo těsnění pátých dveří – teče "
            "do jamky rezervy k multiventilu LPG.", source=EST + f"; {HANDBOOK} s. 3.27, 5.21", mat=M_TRIM)
for s, sd in SIDES:
    part(f"Oblozeni_kufru_dvirka_{sd}", "Interier",
         lambda bm, s=s: (add_box(bm, (-3.28, s * (TRIM_Y - 0.012), 0.95), (0.065, 0.004, 0.19)),
                          add_box(bm, (-3.28, s * (TRIM_Y - 0.016), 1.035), (0.03, 0.004, 0.01))),
         "dvirka (tapis 17) v bocnim oblozeni kufru proti zadni svitilne; po odklopeni je videt drzak zarovek, "
         "kabely 18 a sroub 19 svitilny (prirucka s. 5.21); poloha odhad",
         "Za dvířky bývá mokro (netěsná svítilna) – zelené kontakty objímek.",
         source=S_BULB_R, mat=M_TRIM)

# =============================================================================================
# OSVETLENI - headlamps
# =============================================================================================
# The lamp fills the body's headlamp opening (KaroserieSkla_L3: side outline HL_OUTLINE from the blueprint, X 0.35..0.75,
# Z 0.685..0.92, Y 0.385..0.855) with 4 mm clearance: front face follows the nose in plan, the top stays under the
# bonnet where the bonnet covers it, the housing reaches 0.30 back from the lens. Its bottom (>= 0.69 behind
# X 0.63) clears the battery (ZapalovaniElektrika_L3: X <= 0.627, Z <= 0.69) and the bumper top (0.68).
HL_CLR = 0.004
HL_LOW = sorted([p for p in HL_OUTLINE if p[1] < 0.85 or p[0] < 0.36], reverse=True)   # lower edge, front first
HL_TOP = [(HL_OUTLINE[-2][0], HL_OUTLINE[-2][1]), HL_OUTLINE[-1], HL_OUTLINE[0]]       # upper edge, front first
BON = sorted(bp([(1430, 205), (1500, 210), (1600, 232), (1700, 260), (1722, 274)]), reverse=True)


def bonnet_under(x, y):
    """Underside of the bonnet (KaroserieSkla_L3: 12 mm skin), or None where the bonnet does not cover."""
    yy = min(abs(y), 0.70)
    if abs(y) > 0.76 or x > BON[0][0] - 0.10 * (yy / 0.70) ** 2 + 0.05:
        return None
    return interp(BON, x) - 0.03 * (yy / 0.70) ** 2 - 0.012


def hl_front(y):
    return min(HL_OUTLINE[-2][0] - HL_CLR, xf(y) - 0.006)


def hl_back(y):
    # shallow on the inboard side, where the radiator bleed hose (Chlazeni) and the LPG harness pass behind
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
    lamp = part(f"Svetlomet_{sd}", "Osvetleni", lambda bm, s=s: headlamp(bm, s),
                "svetlomet Logan II faze 1 (2013-2016): jedno pouzdro s reflektorem H4 (potkavaci + dalkove), "
                "obrysovym W5W a smerovkou PY21W; vyplnuje otvor v karoserii (bokorys: X 0.35..0.75, Z 0.685..0.92, "
                "Y 0.385..0.855), dozadu protazeny podel blatniku (hloubka 0.19 u mrizky, 0.30 venku); "
                "drzi na 3 sroubech (2 nahore pod kapotou, 1 dole za naraznikem; odhad 10 mm hlava); vymena "
                "svetlometu vyzaduje sundani predniho narazniku. Obrys podle otvoru z bokorysu, hloubka pouzdra "
                "odhad; zarovky podle prirucky.",
                "Vlhkost uvnitř (prasklé pouzdro, špatně nasazené víčko) – zamlžené sklo a zkorodované kontakty; "
                "zmatnělé plastové sklo (leštit). Seřízení: dva šrouby vzadu nahoře (odhad).",
                source="L2 obrys = otvor KaroserieSkla_L3 z bokorysu Logan MCV 2013; hloubka " + EST + "; zarovky " + S_BULB_F,
                level=2, mat=M_LENS_CLEAR)
    part(f"Svetlomet_{sd}_vicko_H4", "Osvetleni",
         lambda bm, xb=xb, yc=yc: add_lathe(bm, [(0, 0.045), (0.02, 0.042), (0.03, 0.03), (0.034, 0.0)],
                                            (xb, yc, zc), (-1, 0, 0), 24),
         "gumove vicko (cache A/D) na zadni strane svetlometu nad zarovkou H4 60/55 W anti-UV; pod nim konektor "
         "a pruzina 5/9 drzici zarovku. Pristup z motoroveho prostoru: vlevo prekazi baterie a pojistkova "
         "skrin (Elektrika), vpravo nadobka ostrikovace; odhad polohy",
         "Spálená H4 (nesvítí potkávací nebo dálková na jedné straně): sundat víčko, stáhnout konektor, "
         "vyvléknout pružinu, žárovku nesahat za sklo. Špatně nasazené víčko = voda ve světlometu.",
         source=S_BULB_F, mat=M_RUBBER)
    part(f"Svetlomet_{sd}_konektor", "Osvetleni",
         lambda bm, xb=xb, yc=yc, zc=zc: (add_box(bm, (xb - 0.04, yc, zc), (0.025, 0.03, 0.02)),
                                          add_rod(bm, (xb - 0.052, yc, zc), (xb - 0.07, yc - s * 0.10, zc), 0.004)),
         "konektor H4 (3 piny) na zarovce za vickem a vyvod svazku svetlometu; odhad",
         "Zkorodovaný nebo přehřátý (hnědý) konektor H4 – světlo bliká nebo slabě svítí.", mat=M_CONN)
    yi = s * 0.76
    part(f"Svetlomet_{sd}_objimka_smerovky", "Osvetleni",
         lambda bm, yi=yi: add_lathe(bm, [(0, 0.016), (0.02, 0.014), (0.03, 0.006)], (hl_back(yi), yi, hl_z(hl_back(yi) + 0.01, yi)[0] + 0.045),
                                     (-1, 0, 0), 16),
         "objimka smerovky PY21W (oranzova zarovka) na vnejsi strane pouzdra, vyndava se pootocenim o 1/4 "
         "(prirucka s. 5.15); odhad polohy",
         "Směrovka bliká rychle = spálená PY21W na té straně (nebo boční opakovač).", source=S_BULB_F, mat=M_RUBBER)
    yp = s * 0.46
    part(f"Svetlomet_{sd}_objimka_obrysoveho", "Osvetleni",
         lambda bm, yp=yp: add_lathe(bm, [(0, 0.011), (0.025, 0.010)], (hl_back(yp), yp, sum(hl_z(hl_back(yp) + 0.01, yp)) / 2), (-1, 0, 0), 12),
         "objimka obrysoveho svetla W5W na vnitrni strane pouzdra (faze 1 bez denniho sviceni v pouzdru; "
         "u faze 2 W21/5W); odhad polohy",
         "Nesvítí obrysové: W5W; pojistky 6/7 v kabině (levé/pravé obrysové).",
         source="katalogy zarovek Logan II 2012-2020 (W5W); " + S_FUSE, mat=M_RUBBER)
    ym = s * 0.42
    part(f"Svetlomet_{sd}_motorek_sklonu", "Osvetleni",
         lambda bm, ym=ym, zm=0.0: (add_lathe(bm, [(0, 0.014), (0.04, 0.014)],
                                             (hl_back(ym) + 0.01, ym, hl_z(hl_back(ym) + 0.01, ym)[0] + 0.02), (-1, 0, 0), 16),
                                   add_box(bm, (hl_back(ym) - 0.035, ym, hl_z(hl_back(ym) + 0.01, ym)[0] + 0.02),
                                           (0.012, 0.02, 0.015))),
         "elektricky motorek sklonu svetlometu (ovladac 33 na palubce) na zadni strane pouzdra u vnitrniho konce s konektorem; "
         "vyndava se pootocenim a vycvaknutim kulove hlavy (odhad); poloha odhad",
         "Světla nereagují na kolečko sklonu: motorek nebo konektor (voda), oba najednou = ovladač.")
    lamp["poruchy"] += " Spálená žárovka H4: viz víčko H4."

REP_X = -0.30     # on the wing behind the arch, clear of the wing/door gap at -0.415 (KaroserieSkla_L3)
for s, sd in SIDES:
    part(f"Opakovac_smerovky_{sd}", "Osvetleni",
         lambda bm, s=s: (add_plate(bm, [(REP_X + u, s * (W(REP_X, 0.80) + 0.001), 0.80 + v)
                                         for u, v in rrect(0, 0, 0.027, 0.011, 0.008)], 0.006, (0, s, 0)),
                          add_lathe(bm, [(0, 0.008), (0.02, 0.008)], (REP_X, s * (W(REP_X, 0.80) - 0.005), 0.80),
                                    (0, -s, 0), 10)),
         "bocni opakovac smerovky na prednim blatniku za kolem; vycvakne se plochym sroubovakem (zezadu dopredu, "
         "prirucka s. 5.24), objimka 1/4 otacky, zarovka W5W (oranzove sklo); poloha odhad",
         "Prasklé sklíčko – voda v objímce; směrovka bliká rychle.", source=f"{HANDBOOK} s. 5.24; poloha " + EST,
         mat=M_LENS_AMBER)
    part(f"Mlhovka_predni_{sd}", "Osvetleni",
         lambda bm, s=s: (add_lathe(bm, [(0, 0.046), (0.05, 0.044), (0.075, 0.03), (0.08, 0.0)],
                                    (xf(s * 0.66) - 0.005, s * 0.66, 0.31), (-1, 0, 0), 24),
                          add_box(bm, (xf(s * 0.66) - 0.10, s * 0.66, 0.31), (0.02, 0.02, 0.015))),
         "kulata predni mlhovka ve spodku narazniku (jen vybava Laureate; zda je modelovane auto ma, je OTEVRENE), "
         "zarovka H16 (prirucka vydani 2016+, u faze 1 neovereno), pristup zespodu pres klapku v podbehu nebo "
         "zezadu za naraznikem; drzi na 3 sroubech v narazniku (odhad)",
         "Zkorodovaný konektor (sedí nízko, stříká na ni voda a sůl), prasklé sklo; nesvítí obě: relé/pojistka.",
         source=S_FOG + "; poloha " + EST, mat=M_LENS_CLEAR)

# =============================================================================================
# OSVETLENI - rear lamps (vertical estate lamps), third brake light, plate lamps, interior lamps
# =============================================================================================
# The lamp fills the quarter-panel opening (KaroserieSkla_L3: Z 0.811..1.158, quarter edge X -3.326 at Z 0.9,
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


BULBS = (("P21/5W obrys a brzda", 1.09), ("PY21W smerovka", 1.01), ("P21W couvani", 0.93), ("P21W mlhovka", 0.85))
RL_HY = 0.745                 # bulb holder centre line
for s, sd in SIDES:
    part(f"Svetlo_zadni_{sd}", "Osvetleni", lambda bm, s=s: rear_lamp(bm, s),
         "svisla zadni sdruzena svitilna kombi (OE 265502081R prava / 265551978R leva, Logan MCV II od 02.2013) "
         "v rohu karoserie pod sloupkem D; zevnitr kufru za dvirky obloženi (tapis 17): kabely 18, sroub 19, "
         "jazycek 20 - po vyndani sroubu a stisku jazycku se svitilna vytahne VEN dozadu; drzak zarovek se "
         "vycvakne jazycky 21. Obrys = otvor v bocnici KaroserieSkla_L3 z bokorysu (Z 0.811..1.158, predni hrana "
         "X -3.33..-3.27), kolem rohu k hrane patych dveri; hloubka odhad.",
         "Netěsné těsnění svítilny – voda v kufru a v jamce rezervy (multiventil LPG), zkorodovaná deska "
         "s objímkami nebo konektor: svítí slabě, nesvítí brzdovka/směrovka.",
         source=f"{S_BULB_R}; {S_REAR_OE}; L2 obrys = otvor KaroserieSkla_L3 z bokorysu; hloubka " + EST,
         level=2, mat=M_LENS_RED)
    xh = RL_XF - RL_CLR + 0.008      # on the lamp's front face, reached from the boot through the trim flap

    def holder(bm, s=s, xh=xh):
        add_box(bm, (xh, s * RL_HY, 0.97), (0.012, 0.10, 0.30))
        for _, z in BULBS:
            add_lathe(bm, [(0, 0.014), (0.025, 0.012)], (xh, s * RL_HY, z), (-1, 0, 0), 12)
            add_lathe(bm, [(0.025, 0.0125), (0.05, 0.0125)], (xh, s * RL_HY, z), (-1, 0, 0), 12)  # bulb
        add_box(bm, (xh + 0.02, s * RL_HY, 1.10), (0.03, 0.04, 0.02))                          # connector
        add_box(bm, (xh + 0.010, s * RL_HY, 0.83), (0.008, 0.02, 0.02))                        # tab 21
    part(f"Svetlo_zadni_{sd}_drzak_zarovek", "Osvetleni", holder,
         "drzak zarovek svisle svitilny (vycvakne se jazycky 21) se ctyrmi zarovkami: P21/5W obrysove+brzdove, "
         "PY21W smerovka, P21W couvaci, P21W mlhovka (prirucka s. 5.21: 22-25; poradi shora dolu a zda sviti "
         "couvani a mlhovka na obou stranach, je odhad); nahore konektor svazku",
         "Zelené kontakty objímek (voda) – brzdovka svítí slabě nebo svítí s obrysovým jako jedno; P21/5W "
         "se dá nasadit jen jedním směrem (přesazené kolíky).", source=S_BULB_R, mat=M_BULB)
    part(f"Svetlo_zadni_{sd}_sroub", "Osvetleni",
         lambda bm, s=s, xh=xh: (add_bolt(bm, (xh + 0.015, s * 0.68, 1.00), (-1, 0, 0), 0.006, 0.010, 0.04),
                                 add_box(bm, (xh + 0.006, s * 0.68, 0.84), (0.01, 0.012, 0.025))),
         "sroub 19 (odhad M6, hlava 10 mm nebo Torx) a jazycek 20 drzici svitilnu, z kufru za dvirky obloženi",
         "Zrezivělý šroub ve svítilně – povolit citlivě, plastová matice se protáčí.", source=S_BULB_R, mat=M_METAL)

part("Mlhovka_zadni", "Osvetleni",
     lambda bm: add_lathe(bm, [(0, 0.028), (0.006, 0.028)], (xr(0.745) + 0.002, 0.745, 0.85), (1, 0, 0), 16),
     "zadni mlhovka kombi neni v narazniku: je to komora s P21W (25) ve spodku leve zadni svitilny (prirucka "
     "s. 5.21, version break); zda pravá svitilna ma tutez komoru osazenou, je otevrene. Pojistka 9 v kabine.",
     "Nesvítí zadní mlhovka: P21W v levé svítilně, pojistka 9, spínač na páce světel.",
     source=S_BULB_R + "; " + S_FUSE, mat=M_LENS_RED)


def third_brake(bm):
    # fills the opening in the spoiler's trailing edge (KaroserieSkla_L3: STOP3, 50 x 310 x 30 mm) with 2 mm clearance
    # (bottom above the glass-frame strip and the tailgate seal, Z <= 1.439)
    c3 = STOP3 + Vector((0, 0, 0.0045))
    add_box(bm, c3, (0.046, 0.306, 0.017))
    add_box(bm, c3 + Vector((0.012, 0, 0)), (0.02, 0.06, 0.015))                         # bulb holder (tabs 27)
    add_lathe(bm, [(0, 0.006), (0.025, 0.006)], c3 + Vector((0.002, 0, 0)), (-1, 0, 0), 10)


part("Treti_brzdove", "Osvetleni", third_brake,
     "treti brzdove svetlo ve spojleru nad zadnim sklem patych dveri; zarovka P21W, objimka se vycvakne "
     "zevnitr pres kufr stiskem jazycku 27 (prirucka s. 5.22); poloha odhad",
     "Nesvítí: P21W, nebo přerušený vodič ve svazku v průchodce u pantu pátých dveří; voda ve svítilně.",
     source=f"{HANDBOOK} s. 5.22; poloha " + EST, mat=M_LENS_RED)
part("Osvetleni_SPZ", "Osvetleni",
     lambda bm: [(add_box(bm, (gate_x(y, PLATE[2]) + 0.0195, y, PLATE[2]), (0.018, 0.046, 0.026)),
                  add_lathe(bm, [(0, 0.004), (0.02, 0.004)], (gate_x(y, PLATE[2]) + 0.0195, y + 0.01, PLATE[2] + 0.004),
                            (0, -1, 0), 8)) for y in (0.14, -0.14)],
     "dve svitilny SPZ ve vyrezech horni steny prohlubne SPZ v patych dverich (Y +-0.14, KaroserieSkla_L3), W5W; vycvaknout plochym sroubovakem "
     "za jazycek, sundat kryt (prirucka s. 5.23); poloha odhad",
     "Nesvítí: W5W, zalomený vodič ve svazku u pantu pátých dveří, zkorodovaná objímka.",
     source=f"{HANDBOOK} s. 5.23; poloha " + EST, mat=M_LENS_CLEAR)
part("Ovladac_sklonu_svetel", "Osvetleni",
     lambda bm: (add_box(bm, (-1.15, 0.53, 0.875), (0.01, 0.10, 0.04)),
                 add_lathe(bm, [(0, 0.016), (0.012, 0.016)], (-1.155, 0.51, 0.875), (0, 1, 0), 16)),
     "kolecko sklonu svetlometu (prirucka 33) v panelu spinacu na palubce vlevo od volantu nad dvirky "
     "pojistek; poloha 0 = nezatizene auto; odhad polohy",
     "Kolečko nefunguje na obou stranách: ovladač nebo jeho konektor; na jedné straně motorek ve světlometu.",
     source=EST + "; " + S_POSTE)
part("Stropni_svetlo", "Osvetleni",
     lambda bm: (add_plate(bm, [(-1.75 + u, v, roof_z(-1.69) - 0.011) for u, v in rrect(0, 0, 0.06, 0.035, 0.012)],
                           0.012, (0, 0, -1)),
                 add_lathe(bm, [(0, 0.005), (0.03, 0.005)], (-1.75 + 0.015, 0, roof_z(-1.69) - 0.017), (0, 1, 0), 8)),
     "stropni svetlo (plafonnier) uprostred stropu nad prednimi sedadly, zarovka W5W, kryt se vycvakne "
     "plochym sroubovakem (prirucka s. 5.25); spinace ve dverich; pojistka 13; poloha odhad",
     "Nesvítí při otevření dveří: spínač ve dveřích (rez) nebo W5W; svítí trvale = vadný dveřní spínač "
     "vybíjí baterii.", source=f"{HANDBOOK} s. 5.25, 5.29-5.30; poloha " + EST, mat=M_LENS_CLEAR)
part("Osvetleni_kufru", "Osvetleni",
     lambda bm: (add_box(bm, (-3.10, TRIM_Y - 0.012, 0.98), (0.08, 0.006, 0.03)),
                 add_lathe(bm, [(0, 0.005), (0.025, 0.005)], (-3.11, TRIM_Y - 0.02, 0.98), (1, 0, 0), 8)),
     "svetlo zavazadloveho prostoru v levem bocnim obloženi, W5W; vycvaknout plochym sroubovakem za jazycky "
     "z obou stran, odpojit, difuzor uvolnit jazyckem 3 (prirucka s. 5.25); spinac v zamku patych dveri; "
     "strana a poloha odhad",
     "Nesvítí: W5W nebo spínač v zámku pátých dveří; svítí stále = vadný spínač zámku (vybíjí baterii, "
     "páté dveře se hlásí otevřené).", source=f"{HANDBOOK} s. 5.25; poloha " + EST, mat=M_LENS_CLEAR)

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
        dst.collections = [n for n in ("Karoserie", "Skla") if n in src.collections]
    added = []
    for col in dst.collections:
        bpy.context.scene.collection.children.link(col)
        added.append(col)
    return added


def closeup(path, centre, dist, view, hide_objs=(), hide_cols=("Karoserie", "Skla"), lens=50):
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
    seats = [o.name for o in cols["Interier"].objects if o.name.startswith("Sedadlo_")]
    closeup(R(f"{PKG}_L3_ridic.png"), (-1.0, 0.30, 0.72), 1.5, (-1.0, 0.45, 0.45), hide_objs=seats)
    closeup(R(f"{PKG}_L3_pedaly.png"), (-0.75, 0.38, 0.58), 1.0, (-1.0, -0.35, 0.05),
            hide_objs=seats + ["Palubni_deska", "Volant", "Pristrojovy_stit", "Stredova_konzola"])
    closeup(R(f"{PKG}_L3_konzola_lpg.png"), (-1.35, 0.03, 0.50), 0.9, (-0.6, -0.5, 1.0), hide_objs=seats)
    closeup(R(f"{PKG}_L3_obd.png"), (-1.06, -0.32, 0.62), 0.45, (-0.5, -0.2, 1.0),
            hide_objs=seats + ["Vika_odkladaci_schranky", "Kryt_OBD_zasuvky", "Palubni_deska", "Pristrojovy_stit"])
    closeup(R(f"{PKG}_L3_pojistky.png"), (-1.15, 0.62, 0.82), 0.7, (-1.0, -0.15, 0.15), hide_objs=seats + ["Volant"])
    closeup(R(f"{PKG}_L3_svetlomet.png"), (0.58, 0.62, 0.72), 0.9, (-0.7, 0.3, 0.8))
    closeup(R(f"{PKG}_L3_svetlomet_zvenku.png"), (0.55, 0.0, 0.60), 2.6, (1.0, -0.6, 0.35), hide_cols=())
    open_boot = ["Vyklopne_dvere", "Strecha", "Stresni_nosic_L", "Stresni_nosic_P", "Ram_strechy_P",
                 "Sloupek_D_P", "Bocnice_zadni_P", "Naraznik_zadni", "Zadni_celo", "Madlo_vyklopnych_dveri"]
    closeup(R(f"{PKG}_L3_kufr.png"), (-3.10, 0.0, 0.80), 2.6, (-0.9, -0.6, 1.1), hide_cols=("Skla",),
            hide_objs=open_boot)
    closeup(R(f"{PKG}_L3_zadni_svitilna.png"), (-3.44, -0.74, 0.90), 1.2, (0.8, 0.55, 0.3),
            hide_objs=["Oblozeni_kufru", "Oblozeni_kufru_dvirka_P", "Kryt_zavazadloveho_prostoru",
                       "Zadni_lavice_operadlo", "Zadni_lavice_oprerky"])
    closeup(R(f"{PKG}_L3_zadek.png"), (-3.4, 0.0, 0.85), 3.2, (-1.0, -0.45, 0.25), hide_cols=())
    closeup(R(f"{PKG}_L3_sedadla.png"), (-2.0, 0.0, 0.70), 3.0, (0.3, -1.0, 0.6))
