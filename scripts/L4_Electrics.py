"""L4 Electrics: engine-bay electrics checked against the photos (2026-12-20).

Runs from Photos_L4.apply() after battery_cables() and before L4_Engine / L4_Chassis (alphabetical order).
L4_Engine lowers the engine and L4_Chassis the gearbox by 4 cm, but neither touches the collections of this area
(Electrics, Engine_control), so the engine/gearbox-mounted parts of this area are lowered here.
The battery itself (Battery*, Terminal_*, Cover_terminal_plus) is not touched; only its hold-down clamp.
Checks: python scripts/verify.py render 32|33|35 --module L4_Electrics,L4_Engine --tag L4_Electrics
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

DATE = "2026-12-20"
F = {
    "08": "IMG_20261220_121205514_HDR.jpg", "10": "IMG_20261220_121211024_HDR.jpg",
    "11": "IMG_20261220_121213934_HDR.jpg", "12": "IMG_20261220_121217009_HDR.jpg",
    "32": "IMG_20261220_121328688.jpg", "33": "IMG_20261220_121331008_HDR.jpg",
    "35": "IMG_20261220_121336570_HDR.jpg",
}
ENGINE_DZ = -0.04   # same as L4_Engine.ENGINE_DZ
GEARBOX_DZ = -0.045  # L4_Chassis: gearbox case top now 0.45-0.465, sensor must clear the battery tray (0.511)


def src(*keys):
    return "photo " + ", ".join(f"photos/{F[k]}" for k in keys) + f" ({DATE})"


def obj(n):
    return bpy.data.objects.get(n)


def bbox(o):
    """World bbox from the actual vertices (bound_box is stale right after editing a mesh in this script)."""
    if o.type == "MESH" and len(o.data.vertices):
        ws = [o.matrix_world @ v.co for v in o.data.vertices]
    else:
        bpy.context.view_layer.update()
        ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def mark(o, source, why, append=False):
    o["level"] = 4
    o["source"] = source
    o["Photo_L4"] = (o.get("Photo_L4", "") + "; " if append and o.get("Photo_L4") else "") + why


def warp(o, fn):
    """Apply fn(world point) -> world point to every vertex / curve point of o."""
    mw, mi = o.matrix_world, o.matrix_world.inverted()
    if o.type == "MESH":
        for v in o.data.vertices:
            v.co = mi @ fn(mw @ v.co)
        o.data.update()
    elif o.type == "CURVE":
        for sp in o.data.splines:
            for q in sp.points:
                p = mi @ fn(mw @ Vector(q.co[:3]))
                q.co = (p.x, p.y, p.z, q.co[3])
            for q in sp.bezier_points:
                for a in ("co", "handle_left", "handle_right"):
                    setattr(q, a, mi @ fn(mw @ getattr(q, a)))


def move(names, d, source, why):
    for n in names:
        o = obj(n)
        if o:
            o.matrix_world = Matrix.Translation(Vector(d)) @ o.matrix_world
            mark(o, source, why, append=True)


def curve_pts(o):
    mw = o.matrix_world
    out = []
    for sp in o.data.splines:
        out += [mw @ Vector(q.co[:3]) for q in sp.points] + [mw @ q.co for q in sp.bezier_points]
    return out


def rebuild(name, pts, source, why):
    """Replace a cable by a tube through pts, keeping radius, material, collection and properties."""
    o = obj(name)
    if not o or o.type != "CURVE":
        return None
    r = o.data.bevel_depth or 0.006
    m = o.data.materials[0] if o.data.materials else None
    col = o.users_collection[0]
    props = {k: o[k] for k in o.keys() if k in ("system", "level", "source", "note", "faults", "Photo_L4")}
    bpy.data.objects.remove(o, do_unlink=True)
    n = c.tube(name, [tuple(p) for p in pts], r, col, m)
    for k, v in props.items():
        n[k] = v
    mark(n, source, why)
    return n


# ------------------------------------------------------------------ 1. engine and gearbox move down
# throttle, MAP, air temp and upper lambda are placed by L4_Intake; their harness ends follow in Photos_L4
ENGINE_WHOLE = (
    "Starter", "Starter_solenoid", "Starter_terminal_plus", "Starter_terminal_excitation", "Starter_bolt_1", "Starter_bolt_2",
    "Starter_bolt_3", "Alternator", "Alternator_pulley", "Alternator_terminal_B", "Alternator_connector",
    "Alternator_bolt_1", "Alternator_bolt_2", "Cable_alternator", "Ground_strap_engine_eye", "Sensor_TDC", "EC_Bolt_sensor_TDC_1", "EC_Bolt_sensor_TDC_2", "Cable_sensor_TDC",
    "Connector_sensor_TDC", "EC_Bracket_harness_TDC", "Sensor_temperature_fluid",
    "Connector_temperature_fluid", "Sensor_knock", "Connector_knock", "Harness_to_knock", "Sensor_pressure_oil",
    "Connector_pressure_oil", "Harness_to_pressure_oil",
    "EC_Clamp_cable_lambda_upper", "Connector_lambda_lower", "EC_Bracket_connector_lambda_lower", "Harness_to_lambda_lower",
    "Connector_injector_1", "Connector_injector_2", "Connector_injector_3", "Connector_injector_4",
    "Harness_injector", "EC_Branch_injector_1", "EC_Branch_injector_2", "EC_Branch_injector_3",
    "EC_Branch_injector_4", "Harness_to_coil", "EC_Clamp_harness_4", "EC_Clamp_harness_5",
)
# harness / cables with one end on the engine and the other on the body: weight by distance from the engine (|y|)
ENGINE_PARTIAL = ("Harness_engine_rear", "Harness_to_temperature_fluid", "Harness_to_sensor_TDC", "Ground_strap_engine",
                  "EC_Ground_wire_MAR")
SRC_ENGINE = "engine shift from L4_Engine (photos 19, 28, 30-35, " + DATE + ")"


def w_engine(p):
    a = abs(p.y)
    return 1.0 if a <= 0.20 else max(0.0, 1.0 - (a - 0.20) / 0.08)


def engine_down():
    move(ENGINE_WHOLE, (0, 0, ENGINE_DZ), SRC_ENGINE, "4 cm lower with the engine (L4_Engine)")
    for n in ENGINE_PARTIAL:
        o = obj(n)
        if o:
            warp(o, lambda p: p + Vector((0, 0, ENGINE_DZ * w_engine(p))))
            mark(o, SRC_ENGINE, "end on the engine 4 cm lower (L4_Engine), end on the body stays", append=True)
    o = obj("Cable_lambda_lower")    # connector end on the engine bracket, probe end on the exhaust stays
    if o:
        warp(o, lambda p: p + Vector((0, 0, ENGINE_DZ * min(1.0, max(0.0, (p.z - 0.45) / 0.08)))))
        mark(o, SRC_ENGINE, "end at the connector on the engine 4 cm lower (L4_Engine)", append=True)
    # gearbox speed sensor (L4_Chassis lowered the gearbox): below the battery tray now
    move(("Sensor_speed", "Connector_speed"), (0, 0, GEARBOX_DZ), "gearbox shift from L4_Chassis (" + DATE + ")",
         "4.5 cm lower with the gearbox, under the battery tray (L4_Chassis)")
    k = obj("Connector_speed")
    if k and obj("Harness_to_speed"):
        lo, hi = bbox(k)
        kc = (lo + hi) / 2
        rebuild("Harness_to_speed", [(0.079, 0.42, 0.63), (0.085, 0.41, 0.55), (0.100, kc.y, 0.505),
                                       (kc.x - 0.02, kc.y, 0.505), (kc.x, kc.y, hi.z)],
                "gearbox shift from L4_Chassis (" + DATE + ")",
                "harness to the speed sensor under the battery tray (sensor 4.5 cm lower); previously did not end "
                "at the connector")


# ------------------------------------------------------------------ 2. engine-bay fuse box (UPC)
# Lid fitted to its four corners in photos 32, 33, 35 (rectangle + incline, rms 30 px = camera error):
# lid about 11 x 10 cm (real lid incl. rim ~13.5 x 12.5 cm), sloping ~31 deg down to the front, top 0.84 at the rear
# edge (in front of the strut-tower dome) and 0.76 at the front edge; outboard of the battery's rear half.
# The minus cable passes under its front edge (photos 32, 33, 08) -> bottom at about 0.70.
FB_NEW = ((0.100, 0.525, 0.700), (0.235, 0.650, 0.800))
FB_SLOPE = 0.613            # dz/dx of the lid (front lower)
FB_SRC = src("32", "33", "35", "12", "10")


def fuse_box():
    box = [o for o in bpy.data.objects if o.name.startswith(("Fusebox_engine", "Fuse_"))]
    body = obj("Fusebox_engine")
    if not box or not body:
        return
    # relay / fuse sockets left at the old place in front of the battery when the box was moved in Photos_L4.measured()
    ref, sock = obj("Fuse_Ef11"), obj("Socket_fuse_Ef11")
    blo, bhi = bbox(body)
    stray = [o for o in bpy.data.objects if o.name.startswith(("Socket_relay_", "Socket_fuse_", "Relay_main",
                                                                 "Relay_pump"))]
    if ref and sock:
        d = sum(bbox(ref), Vector()) / 2 - sum(bbox(sock), Vector()) / 2
        d.z = 0.0
        for o in stray:
            lo, hi = bbox(o)
            ctr = (lo + hi) / 2
            if not (blo.x < ctr.x < bhi.x and blo.y < ctr.y < bhi.y):
                o.matrix_world = Matrix.Translation(d) @ o.matrix_world
    box += stray
    shells = [o for o in box if o.name.startswith("Fusebox")]
    lo = Vector([min(bbox(o)[0][i] for o in shells) for i in range(3)])
    hi = Vector([max(bbox(o)[1][i] for o in shells) for i in range(3)])
    nlo, nhi = Vector(FB_NEW[0]), Vector(FB_NEW[1])
    xc = (nlo.x + nhi.x) / 2

    def fn(p):
        t = [(p[i] - lo[i]) / (hi[i] - lo[i]) for i in range(3)]
        q = Vector([nlo[i] + t[i] * (nhi[i] - nlo[i]) for i in range(3)])
        q.z += -FB_SLOPE * (q.x - xc) * max(0.0, t[2])
        return q
    for o in box:
        warp(o, fn)
        mark(o, FB_SRC, "engine fuse box: taller and narrower, lid sloping down to the front (rear edge 0.84, "
                        "front 0.76); centre from (0.12, 0.60, 0.65) to (0.17, 0.59, 0.76), originally 13.6 x "
                        "16.6 x 14.5 cm, now 13.5 x 12.5 x 6-14 cm; sockets and relays moved from in front of the "
                        "battery into the box")


# ------------------------------------------------------------------ 3. ECU connectors
ECU_SRC = src("11", "10", "32", "33")


def ecu():
    e = obj("ECU")
    if e:
        e["Photo_L4"] = (e.get("Photo_L4", "") + "; L4 Electrics: outline matches photos 32, 33, 35 to within ~2 cm")
    # photos 10, 11, 32: the black connectors (purple locks) plug into the ECU's outboard side at its front end,
    # between the ECU and the fuse box; nothing on top (a rusty bracket is there).
    for n, z0, z1 in (("Connector_ECU_A", 0.700, 0.770), ("Connector_ECU_B", 0.620, 0.690)):
        o = obj(n)
        if not o:
            continue
        lo, hi = bbox(o)
        tlo, thi = Vector((0.000, 0.462, z0)), Vector((0.040, 0.512, z1))

        def fn(p, lo=lo, hi=hi, tlo=tlo, thi=thi):   # plug turned 90 deg: old length (x) -> height (z)
            t = [(p[i] - lo[i]) / (hi[i] - lo[i]) for i in range(3)]
            return Vector((tlo.x + t[2] * (thi.x - tlo.x), tlo.y + t[1] * (thi.y - tlo.y), tlo.z + t[0] * (thi.z - tlo.z)))
        warp(o, fn)
        mark(o, ECU_SRC, "ECU connector moved from the top to the outboard side at the front end of the ECU (from "
                         f"{lo.z:.2f} to {z0:.2f}, y +6 cm); plugs in horizontally")


# ------------------------------------------------------------------ 4. battery cables
def center(n, fallback):
    o = obj(n)
    return (sum(bbox(o), Vector()) / 2) if o else Vector(fallback)


def cables():
    plus = center("Terminal_plus", (0.146, 0.282, 0.699))
    minus = center("Terminal_minus", (0.146, 0.482, 0.699))
    st = center("Starter_terminal_plus", (0.385, 0.026, 0.352))
    sb = center("Starter_terminal_excitation", (0.356, 0.026, 0.352))
    fb_in = Vector((0.115, 0.545, 0.705))     # bottom of the fuse box, rear inboard corner
    s_minus = src("08", "32", "33", "35")
    # minus: leaves the clamp outboard (+Y), passes under the front edge of the fuse box, then forward/down along
    # the fender (photos 08, 32, 33, 35); far end (body ground point at the front) kept
    o = obj("Cable_battery_minus")
    if o:
        pts = curve_pts(o)
        far = max((pts[0], pts[-1]), key=lambda q: (q - minus).length)
        rebuild("Cable_battery_minus", [minus, (minus.x + 0.01, minus.y + 0.05, minus.z - 0.012),
                                        (minus.x + 0.06, 0.585, minus.z - 0.03), (0.30, 0.60, 0.60), far], s_minus,
                "negative runs from the terminal outwards to the wing under the front edge of the fuse box (not "
                "behind the battery); far end unchanged")
    o = obj("Ground_strap_gearbox")
    if o:
        pts = curve_pts(o)
        far = max((pts[0], pts[-1]), key=lambda q: (q - minus).length) + Vector((0, 0, -0.04))  # gearbox -4 cm
        rebuild("Ground_strap_gearbox", [minus, (minus.x + 0.01, minus.y + 0.045, minus.z - 0.01),
                                              (minus.x + 0.02, 0.566, 0.60), (far.x - 0.02, 0.566, far.z + 0.04),
                                              far], s_minus,
                "the second cable from the negative terminal also goes outwards and then down between the battery "
                "(and bracket) and the wing to the gearbox, end 4 cm lower with the gearbox (the lower part is "
                "not visible in the photos)")
    # plus to the fuse box: behind the battery, below its top (photos 32, 35 show no red cable on top)
    rebuild("Cable_plus_fusebox", [plus, (plus.x - 0.04, plus.y, plus.z - 0.03), (0.095, 0.40, 0.66),
                                            (0.100, 0.50, 0.67), fb_in], src("08", "32", "35"),
            "positive to the fuse box behind the battery, below lid level, into the bottom of the box (not "
            "visible from above in the photos, route estimated)")
    # starter cable: hung in the air at the old battery place (0.45, 0.45, 0.71); now from the plus terminal
    rebuild("Cable_starter", [plus, (plus.x - 0.015, plus.y - 0.035, plus.z - 0.04), (0.20, 0.222, 0.58),
                               (0.33, 0.16, 0.48), (st.x + 0.005, st.y + 0.035, st.z + 0.02), st], src("32", "08"),
            "starter cable runs from the positive terminal (under the red cover) down the inboard side of the "
            "battery to the starter; previously ended in mid-air at the old battery position (0.45, 0.45, 0.71)")
    rebuild("Cable_excitation_starter", [sb, (sb.x + 0.01, sb.y + 0.03, sb.z + 0.03), (0.33, 0.17, 0.50),
                                      (0.20, 0.228, 0.585), (0.13, 0.232, 0.64), (0.090, 0.33, 0.655),
                                      (0.095, 0.50, 0.67), (0.125, 0.535, 0.702)], src("32"),
            "starter solenoid feed runs from the start relay in the fuse box (Renault UPC) along the starter "
            "cable; previously ended in mid-air in front of the battery; route estimated")


# ------------------------------------------------------------------ 5. main harness ends at the ECU
def harness():
    ca, cb = center("Connector_ECU_A", (0.02, 0.477, 0.735)), center("Connector_ECU_B", (0.02, 0.477, 0.655))
    s = src("32", "33", "10")
    o = obj("Harness_engine")
    if o:
        eng = [p for p in curve_pts(o) if p.y < 0.22 and p.x > 0.3]
        rebuild("Harness_engine", [cb + Vector((0, 0.03, 0)), (0.035, 0.51, 0.62), (0.075, 0.49, 0.60),
                                  (0.090, 0.40, 0.585), (0.090, 0.30, 0.578), (0.20, 0.226, 0.570),
                                  (0.30, 0.220, 0.562)] + eng, s,
                "engine harness starts at the lower ECU connector (outboard side), runs down behind the battery "
                "and along the inboard side of the battery to the engine; previously started in mid-air at the "
                "old ECU location (0.16, 0.52, 0.82)")
    for n, p in (("EC_Clamp_harness_1", (0.083, 0.45, 0.592)), ("EC_Clamp_harness_2", (0.090, 0.33, 0.580)),
                 ("EC_Clamp_harness_3", (0.25, 0.223, 0.566))):
        q = obj(n)
        if q:
            lo, hi = bbox(q)
            q.matrix_world = Matrix.Translation(Vector(p) - (lo + hi) / 2) @ q.matrix_world
            mark(q, s, "clamp moved to the new harness route (previously in mid-air / inside the battery)")
    o = obj("Harness_to_cabin")
    if o:
        rear = [p for p in curve_pts(o) if p.x < -0.2]
        rebuild("Harness_to_cabin", [ca + Vector((0, 0.03, 0)), (0.000, 0.505, 0.765), (-0.06, 0.49, 0.778),
                                     (-0.125, 0.46, 0.776)] + rear, s,
                "harness into the cabin starts at the upper ECU connector and runs along the outboard side of the "
                "ECU back to the grommet; previously started in mid-air (0.24, 0.52, 0.82)")


# ------------------------------------------------------------------ 6. battery hold-down
def hold_down():
    # photo 08: the hold-down bolt is in front of the battery, near its middle, below the front ledge;
    # the clamp presses the front ledge (Battery_strip_front). Model had it on the outboard side.
    s = src("08")
    for n, tlo, thi in (("Battery_foot", (0.300, 0.323, 0.528), (0.334, 0.413, 0.541)),
                        ("Battery_bolt_feet", (0.316, 0.362, 0.531), (0.328, 0.374, 0.547))):
        o = obj(n)
        if not o:
            continue
        lo, hi = bbox(o)
        if lo.x > 0.295:     # already moved
            continue
        tlo, thi = Vector(tlo), Vector(thi)
        swap = (hi.x - lo.x) > (hi.y - lo.y) * 1.5      # long side x -> y

        def fn(p, lo=lo, hi=hi, tlo=tlo, thi=thi, swap=swap):
            t = [(p[i] - lo[i]) / max(1e-6, hi[i] - lo[i]) for i in range(3)]
            if swap:
                t[0], t[1] = t[1], t[0]
            return Vector([tlo[i] + t[i] * (thi[i] - tlo[i]) for i in range(3)])
        warp(o, fn)
        mark(o, s, "battery hold-down foot moved from the outboard side to the front ledge in the middle (bolt in "
                   "front of the battery in photo 08); uncertain, the bolt is only partly visible")


def apply():
    engine_down()
    fuse_box()
    ecu()
    cables()
    harness()
    hold_down()
    bpy.context.view_layer.update()     # refresh bounding boxes of edited meshes / rebuilt curves
    print("L4_Electrics done")
