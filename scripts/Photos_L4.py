"""L4: corrections from photos of the real car (photos/IMG_20261220_*.jpg, taken 2026-12-20).

assemble.py calls apply() after the L3 packages are appended and before the file is saved,
so every rebuild keeps these corrections. Each changed or new part gets level 4 and the
photo it comes from in `source`. Where a photo only confirms or contradicts a part without
fixing it, the part keeps its level and gets a note (`Photo_L4`).

Scale for photo measurements: battery Bosch S5 A08 (278 mm long) in IMG_..121331 and the
engine cover width in IMG_..121217 / 121324. Accuracy about +-2 cm.

Run alone on an assembled file:
  blender -b dacia-logan.blend --python scripts/Photos_L4.py -- --save
"""
import math
import os
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402

DATE = "2026-12-20"
P = {  # photo ids -> file names (photos/)
    "cover_zepredu": "IMG_20261220_121224011.jpg",
    "cover_zboku": "IMG_20261220_121324518.jpg",
    "space_zepredu": "IMG_20261220_121331008_HDR.jpg",
    "space_vpravo": "IMG_20261220_121240620.jpg",
    "snorkel": "IMG_20261220_121226224.jpg",
    "intake_vzadu": "IMG_20261220_121259978.jpg",
    "battery": "IMG_20261220_121205514_HDR.jpg",
    "booster": "IMG_20261220_121228542_HDR.jpg",
    "ecu": "IMG_20261220_121213934_HDR.jpg",
    "fuse": "IMG_20261220_121217009_HDR.jpg",
    "exhaust_vzadu": "IMG_20261220_121308559.jpg",
    "aircon": "IMG_20261220_121233167_HDR.jpg",
    "roof": "IMG_20261220_121042454_HDR.jpg",
    "tow": "IMG_20261220_121108573_HDR.jpg",
}


def src(*keys):
    return "photo " + ", ".join(f"photos/{P[k]}" for k in keys) + f" ({DATE})"


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def mat_of(name, fallback):
    o = bpy.data.objects.get(name)
    if o and o.data and getattr(o.data, "materials", None) and len(o.data.materials):
        return o.data.materials[0]
    return c.material(fallback)


def remove(*names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)


def col_of(name, default):
    o = bpy.data.objects.get(name)
    return o.users_collection[0] if o else bpy.data.collections[default]


def note(name, text):
    o = bpy.data.objects.get(name)
    if o:
        o["Photo_L4"] = text


def prism(name, outline, z0, z1, col, mat, bevel=0.0):
    """Vertical extrusion of an XY outline (counter-clockwise), from z0 to z1."""
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, z0)) for x, y in outline]
    top = [bm.verts.new((x, y, z1)) for x, y in outline]
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = c.mesh_from_bmesh(name, bm, col, mat)
    if bevel:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 2
        m.limit_method = "ANGLE"
    return o


# ------------------------------------------------------------------ air filter housing
# The housing is the big black "engine cover": about 380 x 270 mm, front edge with a notch
# for the dipstick, a raised step in the rear left corner (+Y, over the gearbox end).
AF_X = (0.085, 0.355)          # rear, front edge
AF_Y = (-0.180, 0.200)         # right (timing side, oil filler just outside), left
NOTCH_Y = (-0.130, -0.010)
NOTCH_D = 0.045
AF_Z = (0.765, 0.800, 0.855)   # tray bottom, split line, cover top
STEP = ((0.085, 0.235), (0.115, 0.200), 0.028)   # x range, y range, extra height


def outline(inset=0.0):
    x0, x1 = AF_X[0] + inset, AF_X[1] - inset
    y0, y1 = AF_Y[0] + inset, AF_Y[1] - inset
    n0, n1 = NOTCH_Y[0] - inset, NOTCH_Y[1] + inset
    xn = x1 - NOTCH_D
    ch = 0.03   # chamfered front corners
    return [(x0, y0), (x1 - ch, y0), (x1, y0 + ch), (x1, n0), (xn, n0 + 0.02), (xn, n1 - 0.02), (x1, n1),
            (x1, y1 - ch), (x1 - ch, y1), (x0, y1)]


def air_filter():
    S = "Fuel_Intake"
    col = col_of("Air_filter_cover", S)
    m_box = mat_of("Air_filter_cover", S)
    m_el = mat_of("Air_filter_element", S)
    m_bolt = mat_of("Air_filter_bolt_1", S)
    remove("Air_filter_housing", "Air_filter_cover", "Air_filter_element", "Air_filter_element_frame",
           *[f"Air_filter_bolt_{i}" for i in range(1, 7)])
    s = src("cover_zepredu", "cover_zboku", "space_zepredu")
    o = prism("Air_filter_housing", outline(), AF_Z[0], AF_Z[1], col, m_box, bevel=0.004)
    c.tag(o, S, 4, s, "lower part of the filter box; outline and size from photos (~380 x 270 mm, +-2 cm), height "
                      "estimated")
    o = prism("Air_filter_cover", outline(), AF_Z[1], AF_Z[2], col, m_box, bevel=0.008)
    c.tag(o, S, 4, s, "filter cover = the large black cover over the whole engine; at the front a cut-out for the "
                      "oil dipstick, the oil filler neck is on the right outside the cover. The spark plugs and "
                      "coil are under it.")
    (xs, ys, h) = STEP
    o = prism("Air_filter_cover_lug", [(xs[0], ys[0]), (xs[1], ys[0]), (xs[1] + 0.02, ys[1]), (xs[0], ys[1])],
              AF_Z[2] - 0.005, AF_Z[2] + h, col, m_box, bevel=0.006)
    c.tag(o, S, 4, s, "raised corner at the left rear (above the gearbox end); probably the duct to the air "
                      "outlet, inside estimated")
    o = prism("Air_filter_element", outline(0.025), AF_Z[1] - 0.012, AF_Z[1] + 0.026, col, m_el)
    c.tag(o, S, 1, s, "filter element inside; shape estimated from the box outline",
          "clogged element = less air, poorer performance")
    o = c.cylinder("Air_filter_bolt_1", (AF_X[0] + 0.012, AF_Y[0] + 0.014, AF_Z[1] + 0.006), 0.006, 0.014,
                   col, m_bolt, axis="Z", segments=12)
    c.tag(o, S, 4, src("intake_vzadu"), "Torx screw visible in the photo in the right rear corner; no other screws "
                                      "visible in the photos, number and positions of the others unknown")
    # snorkel enters the front face left of the dipstick notch
    neck = bpy.data.objects.get("Air_filter_neck_snorkel")
    if neck:
        lo, hi = bbox(neck)
        ctr = (lo + hi) / 2
        neck.matrix_world = Matrix.Translation(Vector((AF_X[1] + 0.012, 0.055, 0.785)) - ctr) @ neck.matrix_world
        neck["level"] = 4
        neck["source"] = src("snorkel", "space_zepredu")
    m_sn = mat_of("Intake_snorkel", S)
    remove("Intake_snorkel")
    o = c.tube("Intake_snorkel", [(0.676, -0.11, 0.716), (0.62, -0.06, 0.70), (0.53, 0.02, 0.69), (0.45, 0.05, 0.70),
                                (0.39, 0.055, 0.745), (0.355, 0.055, 0.78)], 0.032, col, m_sn)
    c.tag(o, S, 4, src("snorkel", "space_zepredu"),
          "corrugated hose from the intake behind the grille into the front wall of the box left of the dipstick; "
          "middle of the route estimated",
          "crack or fallen-off hose = unmetered air being drawn in, snow and water into the filter")


# ------------------------------------------------------------------ dipstick
def dipstick():
    dy = -0.09 - (-0.19)
    for n in ("Dipstick_oil", "Dipstick_oil_grip"):
        o = bpy.data.objects.get(n)
        if o:
            o.matrix_world = Matrix.Translation((-0.08, dy, 0.0)) @ o.matrix_world
            o["level"] = 4
            o["source"] = src("cover_zepredu", "space_zepredu")
            o["Photo_L4"] = "yellow handle in the cut-out of the cover's front edge, about 9 cm from the right edge; tube below moved with it (estimate)"


# ------------------------------------------------------------------ battery
def battery():
    """Bosch S5 A08 (70 Ah AGM, 278 x 175 x 190) lying across the car, plus pole to the engine side."""
    E = bpy.data.collections["Electrics"]
    base = bpy.data.objects["Battery"]
    lo, hi = bbox(base)
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    group = []
    for o in E.all_objects:
        if o.type != "MESH":
            continue
        a, b = bbox(o)
        if a.x > 0.40 and b.x < 0.66 and a.y > 0.39 and b.y < 0.62 and a.z > 0.48 and b.z < 0.78:
            group.append(o)
    plus = next((o for o in group if "plus" in o.name.lower()), None)
    ang = math.pi / 2
    if plus is not None:
        p = (sum(bbox(plus), Vector()) / 2)
        y_after = cy + (p.x - cx) * math.sin(ang)
        if y_after > cy:
            ang = -ang
    piv = Vector((cx, cy, 0.0))
    R = Matrix.Translation(piv) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation(-piv)
    Sy = Matrix.Translation(piv) @ Matrix.Diagonal((1.0, 0.278 / 0.207, 1.0, 1.0)) @ Matrix.Translation(-piv)
    for o in group:
        o.matrix_world = Sy @ R @ o.matrix_world
    s = src("battery", "space_zepredu")
    base["level"] = 4
    base["source"] = s
    base["note"] = ("Bosch S5 A08 (0 092 S5A 080), 12 V 70 Ah AGM, 278 x 175 x 190 mm; lies with its long side "
                    "across the car, plus (red cap) on the engine side. Dimensions from the Bosch catalogue, type "
                    "and orientation from a photo.")
    for o in group:
        if o is not base:
            o["Photo_L4"] = "turned with the battery by 90 deg and stretched to 278 mm; original shape"
    for n in ("Cable_battery_minus", "Cable_plus_fusebox"):
        note(n, "cable not reconnected to the new battery pole position (the photo shows plus on the engine side)")


# ------------------------------------------------------------------ power steering reservoir
def ps_reservoir():
    o = bpy.data.objects.get("Power_steering_reservoir")
    if not o:
        return
    lo, hi = bbox(o)
    ctr = (lo + hi) / 2
    new = Vector((0.367, 0.312, 0.630))   # 2nd round: from triangulation of photos 32, 35 (cameras/ba.json)
    o.matrix_world = Matrix.Translation(new - ctr) @ o.matrix_world
    o["level"] = 4
    o["source"] = src("booster", "battery")
    o["note"] = "round power steering fluid reservoir at the front left in front of the battery, lower than the battery (photo); height estimated"
    h = bpy.data.objects.get("Power_steering_hose_intake")
    if h and h.type == "CURVE":
        if h.data.splines and len(h.data.splines[0].points) > 1:
            sp = h.data.splines[0]
            pts = [Vector(p.co[:3]) for p in sp.points]
        elif h.data.splines:
            pts = [Vector(p.co) for p in h.data.splines[0].bezier_points]
        else:
            pts = []
        mw = h.matrix_world
        if len(pts) >= 2:
            a, b = mw @ pts[0], mw @ pts[-1]
            pump = a if (a - ctr).length > (b - ctr).length else b
        else:
            pump = Vector((0.40, -0.23, 0.60))   # pump end of the old hose (bbox)
        m = h.data.materials[0] if h.data.materials else None
        col = h.users_collection[0]
        remove("Power_steering_hose_intake")
        t = c.tube("Power_steering_hose_intake", [(new.x + 0.01, new.y - 0.02, new.z - 0.06), (0.42, 0.24, 0.48),
                                              (0.50, 0.10, 0.43), (0.55, -0.10, 0.44), tuple(pump)], 0.009, col, m)
        c.tag(t, "Steering", 1, src("booster", "space_zepredu"),
              "suction hose from the reservoir at the front left across the front of the engine to the pump on "
              "the right; route estimated")


# ------------------------------------------------------------------ A/C
def aircon():
    col = bpy.data.collections["Cooling"]
    m_al = c.material("Aircon_aluminium", (0.72, 0.73, 0.75, 1.0), metallic=0.8, roughness=0.35)
    m_h = c.material("Aircon_hose", (0.06, 0.06, 0.06, 1.0))
    o = c.cylinder("Aircon_receiver_drier", (0.195, -0.395, 0.68), 0.028, 0.13, col, m_al, axis="Z")
    c.tag(o, "Cooling", 4, src("space_vpravo", "aircon"),
          "the car HAS air conditioning: aluminium bottle (drier / refrigerant filter, Renault 92 45 42 ...) "
          "vertical between the expansion tank and the engine; position +-3 cm",
          "leak = the air conditioning does not cool; filling according to the label on the fuse box")
    t = c.tube("Aircon_piping_low_pressure", [(0.195, -0.395, 0.62), (0.22, -0.36, 0.52), (0.35, -0.30, 0.42),
                                             (0.42, -0.27, 0.36)], 0.009, col, m_h)
    c.tag(t, "Cooling", 1, src("aircon", "space_vpravo"),
          "hoses with aluminium end fittings down to the compressor at the front right of the engine; the "
          "compressor is not modelled")
    t = c.tube("Aircon_piping_to_evaporator", [(0.195, -0.395, 0.745), (0.15, -0.36, 0.80), (0.0, -0.33, 0.80),
                                                   (-0.30, -0.33, 0.76)], 0.008, col, m_al)
    c.tag(t, "Cooling", 1, src("space_vpravo"), "air conditioning pipes to the bulkhead (evaporator in the "
                                                   "cabin); route estimated")


# ------------------------------------------------------------------ roof bars and tow bar
def exterior():
    K = bpy.data.collections["Body"]
    m_bar = c.material("Cross_rods", (0.12, 0.12, 0.13, 1.0), metallic=0.3, roughness=0.5)
    m_st = c.material("Tow_steel", (0.08, 0.08, 0.08, 1.0), metallic=0.6, roughness=0.4)
    for i, x in enumerate((-1.55, -2.45), 1):
        o = c.box(f"Cross_rod_{i}", (x, 0.0, 1.565), (0.065, 1.06, 0.025), K, m_bar, bevel=0.008)
        c.tag(o, "Body", 4, src("roof"), "transverse roof bar on the longitudinal rails; position along "
                                                 "the car estimated +-15 cm")
        for s in (1, -1):
            f = c.box(f"Cross_rod_{i}_foot_{'L' if s > 0 else 'R'}", (x, s * 0.52, 1.545), (0.08, 0.04, 0.05), K, m_bar)
            c.tag(f, "Body", 1, src("roof"), "foot of the cross bar on the rail")
    o = c.box("Tow_bar_beam", (-3.52, 0.0, 0.335), (0.30, 0.06, 0.05), K, m_st)
    c.tag(o, "Body", 1, src("tow"), "towbar beam under the rear bumper; dimensions estimated")
    o = c.tube("Tow_bar_neck", [(-3.62, 0.0, 0.335), (-3.70, 0.0, 0.34), (-3.74, 0.0, 0.38), (-3.745, 0.0, 0.405)],
               0.014, K, m_st)
    c.tag(o, "Body", 4, src("tow"), "towbar with a ball under the rear bumper (photo from behind); neck "
                                           "shape estimated")
    b = bpy.data.objects.new("Tow_bar_ball", bpy.data.meshes.new("Tow_bar_ball"))
    K.objects.link(b)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.025)
    bm.to_mesh(b.data)
    bm.free()
    b.location = (-3.745, 0.0, 0.43)
    b.data.materials.append(m_st)
    c.tag(b, "Body", 4, src("tow"), "50 mm ball")


# ------------------------------------------------------------------ notes: confirmed / contradicted
def notes():
    for n in ("ECU", "Connector_ECU_A", "Connector_ECU_B"):
        note(n, "photo photos/IMG_20261220_121213934_HDR.jpg: the aluminium engine ECU is on the left behind the "
                "battery; the position in the model roughly matches (+-5 cm)")
    note("Fusebox_engine_cover", "photo photos/IMG_20261220_121217009_HDR.jpg: the box sits on the left in "
                                        "front of the strut tower next to the battery")
    note("Headlamp_R", "photos photos/IMG_20261220_121351646_HDR.jpg (label TYC H4, E4 24082) and "
                        "121331008_HDR.jpg: the right headlamp is a TYC replacement (L4_Body)")


# ------------------------------------------------------------------ intake to the rear, exhaust to the front
# Decision 2026-12-20 without a side/bottom photo. Photos IMG_..121259978 and 121224011 show behind the
# cover, at the bulkhead, a cross tube with a Delphi connector at its right end (MAP sensor), a silver
# throttle body with clamp at its left end, and the four BERU leads clipped over it. The model's front
# intake has exactly that layout (MAP at -Y, throttle at +Y), only on the wrong side; renaultbook says
# the HT leads clip onto the intake manifold; the raised rear-left corner of the air box sits right
# above the throttle. The lambda sensor seen at the bulkhead (IMG_..121308559) is taken to be the lower
# one on the down pipe. So everything on the intake and exhaust sides is mirrored across the head
# centre plane (x = 0.22, head x 0.12-0.32).
X_MID = 0.22
MIRROR = Matrix(((-1, 0, 0, 2 * X_MID), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
SWAP = re.compile(
    r"^(Intake_(?!snorkel|inlet_grille|air_heater)|Injector_|LPG_rail|LPG_injector_|LPG_connector_injector_|"
    r"LPG_harness_injector|Connector_injector_|EC_Branch_injector_|Harness_injector|Throttle_body|"
    r"Connector_throttle_body|EC_Bolt_throttle_body_|Harness_to_throttle_body|Sensor_pressure_intake|Connector_MAP|"
    r"EC_Bolt_MAP|Harness_to_MAP|Sensor_temperature_air|Connector_temperature_air|Harness_to_temperature_air|"
    r"Valve_breather_canister|Hose_purge_intake|Air_filter_clamp_flap|"
    r"Rocker_(?!cover)|Shaft_rocker_|Valves_(intake|exhaust)_|Adjusting_bolts_|"
    r"HT_lead_|Bracket_HT_lead|"
    r"Exhaust_manifold|Exhaust_nut_manifold|Heat_shield_manifold|Catalyst|Flange_catalyst|"
    r"Exhaust_sealing_ring_catalyst|Exhaust_bung_lambda_upper|Lambda_upper|Connector_lambda_upper|"
    r"EC_Bracket_connector_lambda_upper|EC_Clamp_cable_lambda_upper|Cable_lambda_upper|Harness_to_lambda_upper)")
SWAP_SRC = ("decision 2026-12-20 from photos photos/IMG_20261220_121259978.jpg, 121224011.jpg (piping with MAP "
            "and throttle at the bulkhead, HT leads across it) and renaultbook (HT leads are clipped to the "
            "intake manifold); a photo from the side/below is missing")


# WARNING (2026-12-25): this swap was largely wrong. scripts/L4_Exhaust.py returns the exhaust and valves to the back,
# only the intake plenum stays at the back. L4_Engine and L4_Intake rely on the positions after the swap, so it is not deleted.
def swap_intake_exhaust():
    moved = []
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "CURVE") and SWAP.match(o.name):
            lo, hi = bbox(o)
            if hi.x < -0.45 or lo.x > 0.75:
                continue
            o.matrix_world = MIRROR @ o.matrix_world
            o["Photo_L4"] = "mirrored about the middle of the cylinder head: the intake is at the back by the bulkhead, the exhaust at the front by the radiator. " + SWAP_SRC
            moved.append(o.name)
    for n in ("Intake_plenum", "Throttle_body", "Exhaust_manifold", "Catalyst"):
        o = bpy.data.objects.get(n)
        if o:
            o["level"] = 4
            o["source"] = SWAP_SRC
    # brake booster vacuum hose: only its plenum end moves
    h = bpy.data.objects.get("Hose_vacuum_booster")
    if h and h.type == "CURVE":
        for sp in h.data.splines:
            for p in sp.points:
                if p.co[0] > 0.33:
                    p.co[0] = 2 * X_MID - p.co[0]
        h["Photo_L4"] = "end at the intake manifold moved back with the intake"
    S = "Fuel_Intake"
    col = col_of("Air_filter_cover", S)
    o = c.tube("Air_filter_outlet", [(0.115, 0.165, 0.775), (0.06, 0.168, 0.72), (0.015, 0.155, 0.64),
                                          (0.01, 0.138, 0.60)], 0.028, col, mat_of("Intake_snorkel", S))
    c.tag(o, S, 2, SWAP_SRC, "outlet from the filter box (raised corner at the left rear) down to the throttle "
                             "body; shape estimated")
    # down pipe from the front catalyst under the engine to the flexible joint
    V = col_of("Catalyst", "Exhaust")
    m = mat_of("Catalyst", "Exhaust")
    lo, hi = bbox(bpy.data.objects["Catalyst"])
    top = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    o = c.tube("Exhaust_down_piping", [tuple(top), (top.x - 0.01, top.y, 0.26), (0.25, -0.05, 0.20), (0.13, -0.04, 0.205),
                                         (0.068, -0.012, 0.243)], 0.024, V, m)
    c.tag(o, "Exhaust", 1, SWAP_SRC, "pipe from the catalytic converter at the front under the engine back to the "
                                   "flexible joint; route estimated",
          "hole or cracked pipe = noisy exhaust, wrong reading of the lower lambda sensor")
    for n in ("Lambda_lower", "Exhaust_bung_lambda_lower"):
        o = bpy.data.objects.get(n)
        if o:
            o.matrix_world = Matrix.Translation((0.13, 0.0, -0.13)) @ o.matrix_world
            o["Photo_L4"] = ("lower sensor downstream of the catalytic converter, moved onto the downpipe under "
                            "the engine; in photo photos/IMG_20261220_121308559.jpg it is visible at the "
                            "bulkhead. Cable not reconnected.")
    print("SWAP", len(moved), "parts")


# ------------------------------------------------------------------ 2nd round: positions measured from several photos
# Cameras of the photos were solved together (scripts/Photo_cameras.py, cameras/points.json -> cameras/ba.json):
# camera of photo 33 fitted to the body and strut tops, the other cameras and the marked points solved jointly,
# battery taken as a rigid 278 x 175 mm box. Mean reprojection error about 29 px (1-2 cm at that distance).
MEAS_SRC = "triangulation from photos 19, 28, 30-35 (cameras/ba.json, " + DATE + ")"


def _move(names, delta, why):
    d = Vector(delta)
    for n in names:
        o = bpy.data.objects.get(n)
        if not o:
            continue
        o.matrix_world = Matrix.Translation(d) @ o.matrix_world
        o["level"] = 4
        o["Photo_L4"] = why


def _drag(name, anchor, delta, r=0.10):
    """Move the vertices/points of a hose or cable near `anchor` by `delta` (full within r, fading out to 2r)."""
    o = bpy.data.objects.get(name)
    if not o:
        return
    a, d = Vector(anchor), Vector(delta)
    mw, mi = o.matrix_world, o.matrix_world.inverted()

    def w(p):
        s = (p - a).length
        return 1.0 if s <= r else max(0.0, 2.0 - s / r)
    if o.type == "MESH":
        for v in o.data.vertices:
            p = mw @ v.co
            k = w(p)
            if k:
                v.co = mi @ (p + d * k)
        o.data.update()
    elif o.type == "CURVE":
        for sp in o.data.splines:
            for pt in sp.points:
                p = mw @ Vector(pt.co[:3])
                k = w(p)
                if k:
                    q = mi @ (p + d * k)
                    pt.co = (q.x, q.y, q.z, pt.co[3])
            for pt in sp.bezier_points:
                p = mw @ pt.co
                k = w(p)
                if k:
                    for attr in ("co", "handle_left", "handle_right"):
                        setattr(pt, attr, mi @ (mw @ getattr(pt, attr) + d * k))


def _mirror_verts(name, x_min):
    o = bpy.data.objects.get(name)
    if not o or o.type != "MESH":
        return
    mw, mi = o.matrix_world, o.matrix_world.inverted()
    for v in o.data.vertices:
        p = mw @ v.co
        if p.x > x_min:
            v.co = mi @ (MIRROR @ p)
    o.data.update()


def measured():
    # battery: exact Bosch S5 A08 model (scripts/Battery_L4.py), top centre measured at (0.212, 0.382, 0.696)
    b = bpy.data.objects.get("Battery")
    if b:
        lo, hi = bbox(b)
        old = (lo + hi) / 2
        d = (0.212 - old.x, 0.382 - old.y, (0.696 - 0.175) - lo.z)
        _move([o.name for o in bpy.data.objects if o.name.startswith(("Battery_bracket", "Battery_foot", "Battery_bolt"))],
              d, "bracket moved with the battery (" + MEAS_SRC + ")")
        import Battery_L4
        Battery_L4.build((0.212, 0.382, 0.696), 0.0)

    # brake fluid reservoir + master cylinder + servo: cap measured at (-0.02, 0.23, 0.75)
    cap = bpy.data.objects.get("Cap_reservoir_brake_fluid")
    if cap:
        lo, hi = bbox(cap)
        d = (-0.022 - (lo.x + hi.x) / 2, 0.232 - (lo.y + hi.y) / 2, 0.753 - hi.z)
        _move(["Brake_booster"], (0.17, d[1], d[2]),
              "booster moved only 17 cm forward, stays under the bulkhead (not visible in the photos); gap to the "
              "cylinder estimated")
        _move(["Reservoir_brake_fluid", "Cap_reservoir_brake_fluid", "Brake_master_cylinder"], d,
              "in the photos the brake fluid reservoir is 26 cm further forward and 15 cm closer to the centre, "
              "right behind the battery (" + MEAS_SRC + ")")
        for n in ("Brake_piping_HV_ABS_1", "Brake_piping_HV_ABS_2"):
            _drag(n, (-0.27, 0.42, 0.68), d, 0.08)
        _drag("Hose_vacuum_booster", (-0.40, 0.30, 0.72), d, 0.10)

    # engine-bay fuse box: in front of the left strut tower, outboard of the battery
    fb = bpy.data.objects.get("Fusebox_engine_cover")
    if fb:
        lo, hi = bbox(fb)
        d = (0.120 - (lo.x + hi.x) / 2, 0.600 - (lo.y + hi.y) / 2, 0.0)
        names = [o.name for o in bpy.data.objects if o.name.startswith(("Fusebox_engine", "Fuse_"))]
        _move(names, d, "the fuse box is behind the battery by the strut tower, not in front of it (" + MEAS_SRC + ")")
        _drag("Cable_plus_fusebox", (0.40, 0.445, 0.68), d, 0.04)

    # ECU (silver box with the service tag) stands behind the battery, between brake reservoir and fuse box
    e = bpy.data.objects.get("ECU")
    if e:
        lo, hi = bbox(e)
        d = (-0.040 - (lo.x + hi.x) / 2, 0.430 - (lo.y + hi.y) / 2, 0.0)
        _move([o.name for o in bpy.data.objects if o.name.startswith(("ECU", "Connector_ECU", "EC_ECU"))], d,
              "ECU behind the battery (silver box with a service label in photo 33); position from rays at z 0.80")

    # coolant expansion tank: right in front of the right strut tower
    vc = bpy.data.objects.get("Cap_expansion_tank")
    if vc:
        d = (-0.145, -0.125, 0.04)
        _move(["Expansion_tank", "Cap_expansion_tank"], d,
              "expansion tank just in front of the right strut tower (photos 19, 30, 34); shift estimated between "
              "the triangulation and the model")
        _drag("Hose_expansion", (0.285, -0.487, 0.66), d, 0.08)

    # leftovers of the intake/exhaust swap
    for i in range(1, 5):
        o = bpy.data.objects.get(f"LPG_small_hose_{i}")
        if o:
            o.matrix_world = MIRROR @ o.matrix_world
            o["Photo_L4"] = "mirrored backwards with the intake (to the LPG injectors)"
    _mirror_verts("LPG_harness", 0.33)
    _mirror_verts("LPG_hose_filter_rail", 0.40)
    old = bpy.data.objects.get("Air_filter_outlet")
    new = bpy.data.objects.get("Air_filter_outlet.001")
    if old and new:
        remove("Air_filter_outlet")
        new.name = "Air_filter_outlet"


def _curve_pts(o):
    mw = o.matrix_world
    out = []
    for sp in o.data.splines:
        out += [mw @ Vector(q.co[:3]) for q in sp.points] + [mw @ q.co for q in sp.bezier_points]
    return out


def _reroute(name, start, via, far_from, end=None):
    """Rebuild a cable from `start` through `via` to `end` (default: its old end farthest from `far_from`)."""
    o = bpy.data.objects.get(name)
    if not o or o.type != "CURVE":
        return
    pts = _curve_pts(o)
    if end is None:
        end = max((pts[0], pts[-1]), key=lambda q: (q - Vector(far_from)).length)
    end = Vector(end)
    r = o.data.bevel_depth or 0.006
    m = o.data.materials[0] if o.data.materials else None
    col = o.users_collection[0]
    props = {k: o[k] for k in o.keys() if k in ("system", "level", "source", "note", "faults")}
    remove(name)
    n = c.tube(name, [tuple(start)] + [tuple(v) for v in via] + [tuple(end)], r, col, m)
    for k, v in props.items():
        n[k] = v
    n["Photo_L4"] = "cable rerouted to the new battery position (route estimated, goes round the battery, not through it)"


def _clear_box(names, lo, hi, margin=0.015):
    """Route harnesses/hoses around the box lo..hi: the curve is resampled densely (POLY) and its points inside
    the box (plus 8 cm above it) go behind the battery or along the fender, one side per object."""
    lo = Vector(lo) - Vector((margin, margin, 0)); hi = Vector(hi) + Vector((margin, margin, 0.08))
    inside = lambda w: all(lo[i] < w[i] < hi[i] for i in range(3))
    dg = bpy.context.evaluated_depsgraph_get()
    for name in names:
        o = bpy.data.objects.get(name)
        if not o or o.type != "CURVE":
            continue
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        if not any(inside(mw @ Vector(q.co[:3])) for sp in o.data.splines for q in sp.points):
            # control points outside: check the evaluated curve too
            bd = o.data.bevel_depth
            o.data.bevel_depth = 0
            dg.update()
            me = o.evaluated_get(dg).to_mesh()
            hit = any(inside(mw @ v.co) for v in me.vertices)
            o.evaluated_get(dg).to_mesh_clear()
            o.data.bevel_depth = bd
            if not hit:
                continue
        bd = o.data.bevel_depth
        o.data.bevel_depth = 0
        dg.update()
        chains = []
        for sp in list(o.data.splines):
            # sample each spline on its own: evaluate a copy holding only this spline
            pass
        me = o.evaluated_get(dg).to_mesh()
        verts = [mw @ v.co for v in me.vertices]
        adj = {i: [] for i in range(len(verts))}
        for ed in me.edges:
            a, b = ed.vertices
            adj[a].append(b); adj[b].append(a)
        o.evaluated_get(dg).to_mesh_clear()
        o.data.bevel_depth = bd
        seen = set()
        for st in [i for i in adj if len(adj[i]) <= 1] + list(adj):
            if st in seen:
                continue
            ch, cur, prev = [], st, None
            while cur is not None and cur not in seen:
                seen.add(cur); ch.append(verts[cur])
                nxt = [n for n in adj[cur] if n != prev and n not in seen]
                prev, cur = cur, (nxt[0] if nxt else None)
            if len(ch) > 1:
                chains.append(ch[::2] if len(ch) > 60 else ch)
        ins = [w for ch in chains for w in ch if inside(w)]
        if not ins:
            continue
        back = sum(w.x - lo.x for w in ins); side = sum(hi.y - w.y for w in ins)
        for sp in list(o.data.splines):
            o.data.splines.remove(sp)
        for ch in chains:
            sp = o.data.splines.new("POLY")
            sp.points.add(len(ch) - 1)
            for q, w in zip(sp.points, ch):
                if inside(w):
                    w = Vector((lo.x - 0.03, w.y, w.z)) if back <= side else Vector((w.x, hi.y + 0.03, w.z))
                v = mi @ w
                q.co = (v.x, v.y, v.z, 1.0)
        o["Photo_L4"] = "route moved round the new battery position (" + ("behind it" if back <= side else "along the wing") + "); the original route was an estimate"


def battery_cables():
    b = bpy.data.objects.get("Battery")
    if not b:
        return
    lo, hi = bbox(b)
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    pp, pm = bpy.data.objects.get("Terminal_plus"), bpy.data.objects.get("Terminal_minus")
    plus = tuple(sum(bbox(pp), Vector()) / 2) if pp else (cx - 0.066, cy - 0.113, hi.z + 0.03)
    minus = tuple(sum(bbox(pm), Vector()) / 2) if pm else (cx - 0.066, cy + 0.113, hi.z + 0.03)
    hi = hi.copy(); hi.z = plus[2] - 0.012   # lid top
    top = hi.z
    rear = lo.x - 0.025
    fb = bpy.data.objects.get("Fusebox_engine")
    fbc = (sum(bbox(fb), Vector()) / 2) if fb else Vector((0.12, 0.60, 0.63))
    _reroute("Cable_plus_fusebox", plus, [(rear, plus[1], top + 0.03), (rear, cy, top + 0.03),
                                                   (fbc.x - 0.02, fbc.y - 0.10, top + 0.02)], (cx, cy, top),
             end=(fbc.x, fbc.y - 0.06, fbc.z + 0.04))
    _reroute("Cable_battery_minus", minus, [(rear, minus[1], top + 0.01), (rear, hi.y + 0.02, top - 0.08)], (cx, cy, top))
    _reroute("Ground_strap_gearbox", minus, [(rear, minus[1] - 0.02, top - 0.02), (rear, minus[1] - 0.04, lo.z - 0.03), (cx, minus[1] - 0.04, lo.z - 0.04)],
             (cx, cy, top))
    _clear_box([o.name for o in bpy.data.objects if o.type == "CURVE" and o.name.startswith(
        ("Harness_", "EC_Ground_", "Hose_vacuum", "Cable_", "HT_lead_", "LPG_harness"))
        and o.name not in ("Cable_plus_fusebox", "Cable_battery_minus")
        and not o.name.startswith(("Cable_shift", "Cable_handbrake"))], lo, hi)


def _corner_clear(names, gap=0.035):
    """Cables routed by L4_Electrics round the battery's rear inner corner: the smoothed curve cut the corner
    0.5-2.7 cm into the case. Push the control points near the rear and inner faces out to `gap` from the case."""
    b = bpy.data.objects.get("Battery")
    if not b:
        return
    lo, hi = bbox(b)
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    for n in names:
        o = bpy.data.objects.get(n)
        if not o or o.type != "CURVE":
            continue
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        moved = 0
        for sp in o.data.splines:
            for pt in list(sp.points) + list(sp.bezier_points):
                co = Vector(pt.co[:3]) if hasattr(pt, "weight_softbody") and not hasattr(pt, "handle_left") else Vector(pt.co)
                p = mw @ co
                if not (lo.z - 0.02 < p.z < hi.z + 0.03):
                    continue
                q = p.copy()
                if lo.x - gap < p.x < cx and lo.y - gap < p.y < hi.y:
                    q.x = lo.x - gap
                if lo.y - gap < p.y < cy and lo.x - gap < p.x < hi.x:
                    q.y = lo.y - gap
                if q != p:
                    c = mi @ q
                    if hasattr(pt, "handle_left"):
                        d = c - pt.co
                        pt.co = c; pt.handle_left += d; pt.handle_right += d
                    else:
                        pt.co = (c.x, c.y, c.z, pt.co[3])
                    moved += 1
        if moved:
            o["Photo_L4"] = str(o.get("Photo_L4", "")) + f"; {moved} points moved away from the battery corner to {gap * 100:.1f} cm"


def apply():
    air_filter()
    dipstick()
    battery()
    ps_reservoir()
    aircon()
    exterior()
    swap_intake_exhaust()
    measured()
    battery_cables()
    # per-area checks against the photos (scripts/L4_<Area>.py, see scripts/verify.py)
    import importlib
    follow = {"Connector_throttle_body": "Harness_to_throttle_body", "Connector_MAP": "Harness_to_MAP",
              "Connector_temperature_air": "Harness_to_temperature_air", "Connector_lambda_upper": "Harness_to_lambda_upper"}
    before = {k: bbox(bpy.data.objects[k]) for k in follow if k in bpy.data.objects}
    for area in ("Electrics", "Body", "Engine", "Chassis", "Intake", "Exhaust"):   # later areas build on earlier ones
        importlib.import_module(f"L4_{area}").apply()
    bpy.context.view_layer.update()
    for k, (lo, hi) in before.items():
        lo2, hi2 = bbox(bpy.data.objects[k])
        old_c, d = (lo + hi) / 2, (lo2 + hi2 - lo - hi) / 2
        if d.length > 0.005:
            _drag(follow[k], old_c, d, 0.06)
            w = bpy.data.objects.get(follow[k])
            if w:
                w["Photo_L4"] = f"end at connector {k} moved with it by {d.length * 100:.1f} cm (L4_Intake)"
    _corner_clear(("Cable_excitation_starter", "Cable_starter", "Harness_engine"))
    notes()
    print("PHOTOS_L4 done")


if __name__ == "__main__":
    apply()
    if "--save" in sys.argv:
        bpy.ops.wm.save_mainfile()
