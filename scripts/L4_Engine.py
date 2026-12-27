"""L4 Engine, Cooling, Ignition: check against photos of the car (2026-12-20).

Run by Photos_L4.apply() after the other adjustments. Finds objects by name, skips missing ones.
Results and reasons: status/L4_Engine.md. Points from the photos: `python scripts/verify.py tri ...` (cameras 19, 28, 30-35).

1. The whole engine group (collection Motor, Cooling parts fixed to the engine, all of Ignition) 4 cm lower.
   The oil cap, dipstick handle, edge of the filter cover and the bolts of the right engine mount are 3-5.5 cm lower
   in the photos than in the model. In X and Y the parts disagree (the mount fits, cap and dipstick do not), so only Z.
2. Oil filler cap (with its neck) and dipstick handle to the triangulated positions.
3. Expansion tank to the triangulated cap position (the original shift in Photos_L4 was an estimate).
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DATE = "2026-12-20"
PH = {
    19: "IMG_20261220_121240620.jpg", 28: "IMG_20261220_121319956.jpg", 30: "IMG_20261220_121324518.jpg",
    31: "IMG_20261220_121326783.jpg", 33: "IMG_20261220_121331008_HDR.jpg", 34: "IMG_20261220_121334477_HDR.jpg",
    35: "IMG_20261220_121336570_HDR.jpg",
}

ENGINE_DZ = -0.04   # whole engine group, metres

# points triangulated from the photos (python scripts/verify.py tri ...), ray error <= 1 cm
OIL_CAP_TOP = (0.280, -0.332, 0.741)     # photos 19, 28, 30, 31, 33, 34, 35
DIP_HANDLE_TOP = (0.293, -0.150, 0.700)  # photos 28, 30, 31, 33, 34, 35
COOL_CAP_TOP = (0.105, -0.629, 0.846)    # photos 19, 30, 33, 34

# Cooling parts bolted to the engine (move with it); radiator, fan, tank and A/C stay on the body
CHL_ON_ENGINE = (
    "Water_chamber_thermostat", "Thermostat", "Seal_water_chamber", "Bolt_water_chamber_1", "Bolt_water_chamber_2",
    "Bolt_water_chamber_3", "Bleed_bolt_1", "Water_pump", "Pulley_water_pump",
    "Inlet_pipe_pump", "Inlet_pipe_neck_expansion", "Clamp_hose_upper_chamber",
    "Clamp_hose_lower_pump", "Clamp_hose_expansion_pump", "Clamp_heater_supply_engine",
    "Clamp_heater_outlet_engine",
)
# hoses: (name, anchor at the engine end before the move, radius)
HOSE_ENGINE_ENDS = (
    ("Hose_upper", (0.29, 0.12, 0.60), 0.04),
    ("Hose_lower", (0.08, -0.25, 0.42), 0.04),
    ("Hose_expansion", (0.09, -0.24, 0.47), 0.04),
    ("Hose_heater_supply", (0.18, 0.12, 0.60), 0.04),
    ("Hose_heater_outlet", (0.18, 0.11, 0.575), 0.04),
)
# Motor objects tied to the body/subframe at the other end: only the engine end follows
ENGINE_DRAG = (("Link_engine_rear", (0.12, 0.077, 0.232), 0.05), ("Bolts_linkage", (0.11, 0.08, 0.232), 0.04))


def src(*ids):
    return "photo " + ", ".join(f"photos/{PH[i]}" for i in ids) + f" ({DATE})"


SRC_ENGINE = src(19, 28, 30, 31, 33, 34, 35)


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def top_centre(o):
    lo, hi = bbox(o)
    return Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z))


def mark(o, source, why):
    o["level"] = 4
    o["source"] = source
    prev = o.get("Photo_L4")
    o["Photo_L4"] = why if not prev else f"{prev}; L4_Engine: {why}"


def move(names, delta, source, why):
    d = Vector(delta)
    for n in names:
        o = bpy.data.objects.get(n)
        if not o:
            continue
        o.matrix_world = Matrix.Translation(d) @ o.matrix_world
        mark(o, source, why)


def drag(name, anchor, delta, r):
    """Move vertices/points near `anchor` by `delta` (full within r, fading to 0 at 2r)."""
    o = bpy.data.objects.get(name)
    if not o:
        return False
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
    return True


def curve_pts(o):
    mw = o.matrix_world
    return [mw @ Vector(p.co[:3]) for sp in o.data.splines for p in sp.points]


def set_curve_pts(o, pts):
    mi = o.matrix_world.inverted()
    i = 0
    for sp in o.data.splines:
        for p in sp.points:
            q = mi @ Vector(pts[i])
            p.co = (q.x, q.y, q.z, p.co[3])
            i += 1


# ------------------------------------------------------------------ 1. engine group
def engine_group():
    dz = Vector((0, 0, ENGINE_DZ))
    why = ("whole engine 4 cm lower (Z): oil cap, dipstick, edge of the filter cover and right mount bolts are "
           "3-5.5 cm lower in the photos; in X/Y the parts disagree, so only Z")
    drag_names = {n for n, _, _ in ENGINE_DRAG}
    names = set()
    for cn in ("Engine", "Ignition"):
        col = bpy.data.collections.get(cn)
        if col:
            names |= {o.name for o in col.all_objects if o.name not in drag_names}
    names |= set(CHL_ON_ENGINE)
    move(sorted(names), dz, SRC_ENGINE, why)
    for n, a, r in ENGINE_DRAG:
        if drag(n, a, dz, r):
            mark(bpy.data.objects[n], SRC_ENGINE, "end at the engine moved 4 cm down with the engine, end at the "
                                                  "chassis stayed")
    for n, a, r in HOSE_ENGINE_ENDS:
        if drag(n, a, dz, r):
            mark(bpy.data.objects[n], SRC_ENGINE, "end at the engine moved 4 cm down with the engine")


# ------------------------------------------------------------------ 2. oil cap, dipstick
def oil_cap():
    cap = bpy.data.objects.get("Cap_oil_filler_neck")
    if not cap:
        return
    d = Vector(OIL_CAP_TOP) - top_centre(cap)
    move(["Cap_oil_filler_neck", "Oil_filler_neck"], d, src(19, 28, 30, 31, 33, 34, 35),
         f"yellow oil cap to the triangulated position (7 photos, ray error within 1 cm): shift ({d.x * 100:+.1f}, "
         f"{d.y * 100:+.1f}, {d.z * 100:+.1f}) cm after the engine shift; sits in the black funnel at the timing "
         "end next to the right mount, the neck under it is not visible")


def dipstick():
    h = bpy.data.objects.get("Dipstick_oil_grip")
    if not h:
        return
    d = Vector(DIP_HANDLE_TOP) - top_centre(h)
    move(["Dipstick_oil_grip"], d, src(28, 30, 31, 33, 34, 35),
         "yellow dipstick handle to the triangulated position (6 photos, ray error within 1 cm): shift ("
         f"{d.x * 100:+.1f}, {d.y * 100:+.1f}, {d.z * 100:+.1f}) cm after the engine shift")
    m = bpy.data.objects.get("Dipstick_oil")
    if m and m.type == "CURVE":
        p = curve_pts(m)
        if len(p) == 5:
            lo, hi = bbox(h)
            top = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.002))
            # lower two points stay in the block (moved with the engine); upper part bends to the handle
            p[2] = Vector((p[2].x + 0.03, (p[1].y + top.y) / 2, p[2].z - 0.01))
            p[3] = Vector((top.x + 0.015, top.y + 0.01, top.z - 0.045))
            p[4] = top
            set_curve_pts(m, p)
            mark(m, src(28, 30, 31, 33, 34, 35),
                 "top end of the dipstick tube to the new handle; bottom in the block moved with the engine, "
                 "route between them estimated")


# ------------------------------------------------------------------ 3. coolant expansion tank
def expansion_tank():
    cap = bpy.data.objects.get("Cap_expansion_tank")
    if not cap:
        return
    d = Vector(COOL_CAP_TOP) - top_centre(cap)
    move(["Expansion_tank", "Cap_expansion_tank"], d, src(19, 30, 33, 34),
         "expansion tank to the triangulated cap position (4 photos, ray error within 1.1 cm): shift ("
         f"{d.x * 100:+.1f}, {d.y * 100:+.1f}, {d.z * 100:+.1f}) cm from the estimate of Photos_L4")
    tank = bpy.data.objects.get("Expansion_tank")
    lo, hi = bbox(tank)
    # tank ends of the two hoses: the one at the bottom (to the pump) follows the tank;
    # the bleed hose from the radiator ended 15 cm away since the earlier tank move: pull its end to the tank top
    h = bpy.data.objects.get("Hose_expansion")
    if h and h.type == "CURVE":
        p = curve_pts(h)
        end = min((p[0], p[-1]), key=lambda q: (q - (lo + hi) / 2).length)
        target = Vector(((lo.x + hi.x) / 2, hi.y - 0.01, lo.z + 0.012))
        drag("Hose_expansion", end, target - end, 0.03)
        mark(h, src(19, 30, 33, 34), "end at the tank pulled to the tank; end at the pump moved with the engine")
    b = bpy.data.objects.get("Hose_bleed")
    if b and b.type == "CURVE":
        p = curve_pts(b)
        end = min((p[0], p[-1]), key=lambda q: (q - (lo + hi) / 2).length)
        target = Vector((hi.x - 0.01, (lo.y + hi.y) / 2, hi.z - 0.04))
        if (end - target).length > 0.02:
            drag("Hose_bleed", end, target - end, 0.04)
            mark(b, src(19, 30, 33, 34), "end at the tank pulled to the tank (after the tank was moved it hung 15 "
                                         "cm away from it); route estimated")


LEFT_MOUNT_Z = (0.467, 0.500)   # rubber block: on the gearbox top (0.465 after the move) ...
LEFT_NUTS_Z = (0.500, 0.508)    # ... nuts on the studs (L4_Chassis cuts them to 0.509); tray bottom 0.511


def remap_z(name, z0, z1):
    """Squash the object's vertices linearly in Z into [z0, z1] (X/Y unchanged)."""
    o = bpy.data.objects.get(name)
    if not o or o.type != "MESH":
        return None
    lo, hi = bbox(o)
    mw, mi = o.matrix_world, o.matrix_world.inverted()
    for v in o.data.vertices:
        p = mw @ v.co
        p.z = z0 + (p.z - lo.z) / max(hi.z - lo.z, 1e-6) * (z1 - z0)
        v.co = mi @ p
    o.data.update()
    return hi.z


def left_mount():
    """Left (gearbox) mount lies under the battery tray on the real car (battery out to reach it, renaultbook)."""
    s = ("battery tray from 0.511 (Battery_L4, fixed point); "
         "https://www.renaultbook.ru/en/Logan/2/transmission/gearbox/snyatie-korobki-peredach-v-sbore (left mount "
         "under the battery) (" + DATE + ")")
    for n, (z0, z1) in (("Mount_gearbox_left", LEFT_MOUNT_Z), ("Bolts_mount_left", LEFT_NUTS_Z)):
        old = remap_z(n, z0, z1)
        if old is not None:
            mark(bpy.data.objects[n], s,
                 f"squashed to z {z0:.3f}-{z1:.3f} between the top of the gearbox and the battery tray (top was "
                 f"{old:.3f}, 4-5 cm inside the battery); X/Y unchanged, on the gearbox studs and by the side "
                 "member")


def apply():
    engine_group()
    left_mount()
    oil_cap()
    dipstick()
    expansion_tank()
    bpy.context.view_layer.update()
