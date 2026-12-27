"""L4: Brakes, Steering, Front_axle, Clutch_Gearbox checked against the photos (2026-12-20).

Run by Photos_L4.apply() after its own corrections (battery, brake reservoir, PS reservoir already moved there).
Report: status/L4_Chassis.md. Every changed object gets level 4, source (photos) and Photo_L4 (what and how much).

Fixed references used here: battery Bosch S5 A08 (case bottom z 0.521, tray Battery_bracket 0.511..0.541,
footprint x 0.112..0.312, y 0.223..0.552) and the body (bulkhead Wall_engine_bay at x -0.58).
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

DATE = "2026-12-20"
F = {  # photo index (scripts/verify.py photos) -> file
    9: "IMG_20261220_121208587_HDR.jpg",
    13: "IMG_20261220_121220931.jpg",
    16: "IMG_20261220_121228542_HDR.jpg",
    31: "IMG_20261220_121326783.jpg",
    32: "IMG_20261220_121328688.jpg",
    33: "IMG_20261220_121331008_HDR.jpg",
    35: "IMG_20261220_121336570_HDR.jpg",
}
TRAY_Z = 0.511          # bottom of the battery tray (Battery_bracket); battery case bottom 0.521
LIMIT_Z = 0.505         # highest point allowed for gearbox-top parts under the tray (6 mm clearance)


def src(*keys, extra=""):
    s = "photo " + ", ".join(f"photos/{F[k]}" for k in keys) + f" ({DATE})"
    return s + ("; " + extra if extra else "")


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def mark(o, source, what):
    o["level"] = 4
    o["source"] = source
    o["Photo_L4"] = what


def move(name, delta, source, what):
    o = bpy.data.objects.get(name)
    if not o:
        return None
    o.matrix_world = Matrix.Translation(Vector(delta)) @ o.matrix_world
    mark(o, source, what)
    return o


def move_center_to(name, target, source, what):
    o = bpy.data.objects.get(name)
    if not o:
        return None
    lo, hi = bbox(o)
    return move(name, Vector(target) - (lo + hi) / 2, source, what)


def remap_z(name, z_from, z0_old, z1_old, z0_new, z1_new):
    """Mesh vertices with world z > z_from are mapped linearly from [z0_old, z1_old] to [z0_new, z1_new]."""
    o = bpy.data.objects.get(name)
    if not o or o.type != "MESH":
        return None
    mw, mi = o.matrix_world, o.matrix_world.inverted()
    k = (z1_new - z0_new) / max(1e-6, (z1_old - z0_old))
    for v in o.data.vertices:
        p = mw @ v.co
        if p.z > z_from:
            p.z = z0_new + (p.z - z0_old) * k
            v.co = mi @ p
    o.data.update()
    return o


def rebuild_tube(name, pts, radius=None):
    """Replace a hose/cable with a tube through pts, keeping name, collection, material, tags and type."""
    o = bpy.data.objects.get(name)
    if not o:
        return None
    col = o.users_collection[0]
    mat = o.data.materials[0] if getattr(o.data, "materials", None) and len(o.data.materials) else None
    if radius is None:
        radius = getattr(o.data, "bevel_depth", 0) or 0.006
    props = {k: o[k] for k in o.keys() if k in ("system", "level", "source", "note", "faults")}
    old_type = o.type
    bpy.data.objects.remove(o, do_unlink=True)
    n = c.tube(name, pts, radius, col, mat)
    if old_type == "MESH":               # keep a mesh a mesh (geometry baked in world coordinates)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(n.evaluated_get(dg))
        cu = n.data
        bpy.data.objects.remove(n, do_unlink=True)
        bpy.data.curves.remove(cu)
        me.name = name
        n = bpy.data.objects.new(name, me)
        col.objects.link(n)
        if mat and not len(me.materials):
            me.materials.append(mat)
    for k, v in props.items():
        n[k] = v
    return n


def tube_radius(name):
    """Radius of a mesh tube from its first 10-vertex ring."""
    o = bpy.data.objects.get(name)
    if not o or o.type != "MESH" or len(o.data.vertices) < 10:
        return 0.006
    ring = [o.matrix_world @ o.data.vertices[i].co for i in range(10)]
    ctr = sum(ring, Vector()) / len(ring)
    return max(0.003, min(0.012, max((p - ctr).length for p in ring)))


def curve_pts(o):
    mw = o.matrix_world
    return [mw @ Vector(p.co[:3]) for sp in o.data.splines for p in sp.points] + \
           [mw @ p.co for sp in o.data.splines for p in sp.bezier_points]


# ------------------------------------------------------------------ brakes: servo, master cylinder, reservoir
def brakes():
    mc = bpy.data.objects.get("Brake_master_cylinder")
    sv = bpy.data.objects.get("Brake_booster")
    s_mc = src(9, 32, 33, extra="the black booster shell with the master cylinder stud and nut is right behind "
                                "the reservoir")
    if mc and sv:
        mlo, mhi = bbox(mc)
        slo, shi = bbox(sv)
        dx = mlo.x - shi.x                      # gap between servo front face and master cylinder flange
        if dx > 0.005:
            move("Brake_booster", (dx, 0, 0), s_mc,
                 f"booster moved {dx*100:.1f} cm forward (26 cm in total from L3, same as the cylinder): front "
                 "wall seated on the master cylinder flange (photo 09: booster shell with stud directly behind "
                 "the reservoir); the rear wall is then 31 cm in front of the bulkhead (x -0.58), the space "
                 "behind it is not visible in the photos")
            slo, shi = bbox(sv)
        axis = (mlo + mhi) / 2
        move_center_to("Nut_master_cylinder", (shi.x + 0.012, axis.y, axis.z), s_mc,
                       "master cylinder nuts moved from the original position (25 cm back, 15 cm towards the "
                       "wing, 9 cm higher) to the cylinder flange on the front wall of the booster (photo 09: nut "
                       "to the right of the reservoir)")
        h = bpy.data.objects.get("Hose_vacuum_booster")
        end = None
        if h and h.type == "CURVE":
            pts = curve_pts(h)
            if pts:
                end = min((pts[0], pts[-1]), key=lambda p: (p - (slo + shi) / 2).length)
        if end is not None:
            move_center_to("Check_valve_booster", (shi.x + 0.016, end.y, end.z),
                           src(9, extra="vacuum hose (Fuel_Intake) ends in front of the booster; the valve itself "
                                        "is not visible"),
                           "non-return valve moved from the rear top edge of the booster to its front shell at "
                           f"the end of the vacuum hose ({end.x:.3f}, {end.y:.3f}, {end.z:.3f}); position "
                           "estimated")
    # brake fluid level connector: black connector on the engine side of the reservoir, rear half (photos 09, 13)
    nb = bpy.data.objects.get("Reservoir_brake_fluid")
    if nb:
        lo, hi = bbox(nb)
        o = bpy.data.objects.get("Connector_level_brake_fluid")
        if o:
            old = sum(bbox(o), Vector()) / 2
            tgt = (lo.x + 0.30 * (hi.x - lo.x), lo.y - 0.009, lo.z + 0.55 * (hi.z - lo.z))
            move_center_to("Connector_level_brake_fluid", tgt, src(9, 13),
                           f"level sensor connector moved from ({old.x:.2f}, {old.y:.2f}, {old.z:.2f}) to the "
                           "engine-side face of the reservoir, rear half, mid-height (photos 09, 13); accuracy "
                           "about 2 cm")
    # lines master cylinder -> ABS unit: the MC end was dragged forward, the ABS end stayed short of the unit
    abs_u = bpy.data.objects.get("ABS_unit")
    mc = bpy.data.objects.get("Brake_master_cylinder")
    if abs_u and mc:
        alo, ahi = bbox(abs_u)
        mlo, mhi = bbox(mc)
        for i, port_y in ((1, 0.49), (2, 0.515)):
            n = f"Brake_piping_HV_ABS_{i}"
            o = bpy.data.objects.get(n)
            if not o or o.type != "CURVE":
                continue
            pts = curve_pts(o)
            p0 = max((pts[0], pts[-1]), key=lambda p: p.x)
            new = [tuple(p0), (p0.x - 0.01, p0.y + 0.05, mlo.z - 0.04),
                   (mlo.x - 0.06, 0.39 + 0.015 * i, alo.z + 0.03), (ahi.x + 0.03, port_y, ahi.z - 0.025),
                   (ahi.x, port_y, ahi.z - 0.025)]
            n2 = rebuild_tube(n, new, o.data.bevel_depth or 0.0025)
            mark(n2, "end at the cylinder from photos 32, 33 (" + DATE + "); the ABS unit is not visible in the photos, "
                                                                   "route estimated",
                 "pipe extended from the master cylinder right to the ABS unit (previously ended 9-14 cm short of "
                 "it)")


# ------------------------------------------------------------------ power steering hoses at the moved reservoir
def steering():
    r = bpy.data.objects.get("Power_steering_reservoir")
    if not r:
        return
    lo, hi = bbox(r)
    ctr = (lo + hi) / 2
    s16 = src(16, 31, 35, extra="suction hose leaves the engine-side face of the reservoir (-Y) horizontally, "
                                "with a clamp")
    z0 = lo.z + 0.40 * (hi.z - lo.z)
    h = bpy.data.objects.get("Power_steering_hose_intake")
    if h and h.type == "CURVE":
        pts = curve_pts(h)
        pump = min((pts[0], pts[-1]), key=lambda p: p.y)
        if bpy.data.objects.get("Power_steering_pump", None) and bpy.data.objects["Power_steering_pump"].get("level") == 4:
            pump = pump + Vector((0, 0, ENGINE_DZ))     # pump moved with the engine in engine_follow()
        new = [(ctr.x, lo.y + 0.004, z0), (ctr.x + 0.005, lo.y - 0.05, z0 - 0.005), (0.43, 0.16, 0.50),
               (0.50, 0.10, 0.43), (0.55, -0.10, 0.42), tuple(pump)]
        n = rebuild_tube("Power_steering_hose_intake", new)
        mark(n, s16, "start of the suction hose: horizontally from the reservoir side towards the engine (photo "
                     "16), previously from the bottom; then the original route to the pump (estimate)")
        move_center_to("Clamp_hose_intake_1", (ctr.x, lo.y - 0.022, z0), s16,
                       "suction hose clamp moved from the old reservoir position (right, y -0.49) to the new "
                       "reservoir at the left front, 2 cm from the spigot (photo 16)")
    h = bpy.data.objects.get("Power_steering_hose_return")
    if h and h.type == "CURVE":
        pts = curve_pts(h)
        rack = min((pts[0], pts[-1]), key=lambda p: p.x)
        new = [tuple(rack), (-0.272, 0.19, 0.335), (-0.262, 0.05, 0.335), (-0.215, -0.08, 0.345),
               (-0.15, -0.2, 0.37), (-0.06, -0.345, 0.37), (0.15, -0.35, 0.35), (0.40, -0.35, 0.38),
               (0.58, -0.12, 0.40), (0.55, 0.10, 0.40), (0.46, 0.26, 0.46), (ctr.x + 0.01, ctr.y, lo.z - 0.03),
               (ctr.x + 0.01, ctr.y, lo.z + 0.004)]
        n = rebuild_tube("Power_steering_hose_return", new)
        mark(n, src(16, extra="reservoir; hose route estimated, not visible in the photos"),
             "return hose ends in the bottom of the new reservoir at the left front (previously ended at the old "
             "position on the right at y -0.45, 75 cm from the reservoir); route round the front of the engine is "
             "an estimate")
        move_center_to("Clamp_hose_return", (ctr.x + 0.01, ctr.y, lo.z - 0.015),
                       src(16, extra="clamp position estimated"),
                       "return hose clamp moved to the bottom of the new reservoir (previously on the right at y "
                       "-0.43)")


# ------------------------------------------------------------------ parts bolted to the engine follow L4_Engine
ENGINE_DZ = -0.04       # L4_Engine lowers the whole engine by 4 cm (photos: oil cap, dipstick, mount bolts)
FULL = ("Housing_clutch", "Gearbox_JH3", "Gearbox_cover_5_gear", "Differential", "Gearbox_drain_bolt",
        "Gearbox_filler_bolt", "Gearbox_switch_reversing", "Gearbox_label", "Gearbox_studs_mount",
        "Friction_disc_clutch", "Pressure_plate", "Clutch_release_bearing", "Clutch_guide_tube",
        "Release_fork_clutch", "Clutch_bracket_cable", "Gearbox_levers_shift", "Gearbox_bracket_cables_shift",
        "Joint_inner_left", "Flange_boot_seal_left", "Joint_inner_right", "Seal_differential_right",
        # PS pump sits on the engine
        "Power_steering_pump", "Pulley_power_steering_pump", "Bracket_power_steering_pump", "Clamp_hose_intake_2")
# driveshafts: inner end follows the gearbox, outer joint stays in the hub (linear in |y|)
SHEAR = {"Boot_seal_inner_left": (0.38, 0.72), "Driveshaft_left": (0.38, 0.72), "Boot_seal_outer_left": (0.38, 0.72),
         "Joint_outer_left": (0.38, 0.72), "Boot_seal_inner_right": (-0.16, -0.72), "Driveshaft_right": (-0.16, -0.72),
         "Boot_seal_outer_right": (-0.16, -0.72), "Joint_outer_right": (-0.16, -0.72)}


def engine_follow():
    if not bpy.data.objects.get("Cylinder_block") or not bpy.data.objects.get("Gearbox_JH3"):
        return
    s = ("moved with the engine per L4_Engine (oil cap, dipstick, right mount bolts 3-5.5 cm lower in photos 19, "
         "28, 30, 31, 33-35; " + DATE + ")")
    for n in FULL:
        move(n, (0, 0, ENGINE_DZ), s, f"moved {-ENGINE_DZ*100:.0f} cm down with the engine (bolted to the engine)")
    for n, (y_in, y_out) in SHEAR.items():
        o = bpy.data.objects.get(n)
        if not o or o.type != "MESH":
            continue
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        for v in o.data.vertices:
            p = mw @ v.co
            w = min(1.0, max(0.0, (y_out - p.y) / (y_out - y_in)))
            if w:
                p.z += ENGINE_DZ * w
                v.co = mi @ p
        o.data.update()
        mark(o, s, f"inner end moved {-ENGINE_DZ*100:.0f} cm down with the gearbox, outer joint in the hub stayed")
    for n in ("Cable_shift_1", "Cable_shift_2"):
        o = bpy.data.objects.get(n)
        if not o or o.type != "MESH":
            continue
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        for v in o.data.vertices:
            p = mw @ v.co
            w = min(1.0, max(0.0, (p.x + 0.30) / 0.30))
            if w:
                p.z += ENGINE_DZ * w
                v.co = mi @ p
        o.data.update()
        mark(o, s, f"end at the gearbox moved {-ENGINE_DZ*100:.0f} cm down (ramp from x -0.30), end at the gear "
                   "lever stayed")
    o = bpy.data.objects.get("Power_steering_hose_pressure")
    if o and o.type == "CURVE":
        pts = curve_pts(o)
        a = min((pts[0], pts[-1]), key=lambda p: p.y)       # pump end
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        for sp in o.data.splines:
            for q in sp.points:
                p = mw @ Vector(q.co[:3])
                d = (p - a).length
                w = 1.0 if d <= 0.08 else max(0.0, 2.0 - d / 0.08)
                if w:
                    p = mi @ (p + Vector((0, 0, ENGINE_DZ * w)))
                    q.co = (p.x, p.y, p.z, q.co[3])
        mark(o, s, f"end at the pump moved {-ENGINE_DZ*100:.0f} cm down with the engine")


# ------------------------------------------------------------------ gearbox top under the battery
def gearbox_top():
    why = ("the battery (fixed, from 8 photos) has its base at z 0.521 and the tray from z 0.511; parts on top of "
           "the gearbox intruded into it. The gearbox case moves only with the engine (L4_Engine -4 cm, top then "
           "0.45-0.465); parts protruding above it are lowered below the tray")
    s = "geometric check against the battery from photos 08, 16, 31-35 (" + DATE + "); the parts themselves are not visible in the photos"
    dz = -0.063
    for n, label in (("Release_fork_clutch", "clutch fork lever"), ("Clutch_bracket_cable", "upper part of the cable bracket (outer "
                                                                                        "cable stop)")):
        o = bpy.data.objects.get(n)
        if not o or o.type != "MESH":
            continue
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        top = max((mw @ v.co).z for v in o.data.vertices)
        cut = top - 0.025                       # the upper 2.5 cm of the part (lever / sheath stop)
        sh = LIMIT_Z - top
        if sh < 0:
            for v in o.data.vertices:
                p = mw @ v.co
                if p.z > cut:
                    p.z += sh
                    v.co = mi @ p
            o.data.update()
            mark(o, s, f"{label}: with the gearbox by {-ENGINE_DZ*100:.0f} cm lower and additionally by {-sh*100:.1f} cm "
                       f"(top {top - ENGINE_DZ:.3f} -> {LIMIT_Z:.3f}); " + why)
    o = bpy.data.objects.get("Cable_clutch")
    if o and o.type == "MESH":
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        for v in o.data.vertices:
            p = mw @ v.co
            k = min(1.0, max(0.0, (p.x + 0.20) / 0.20))
            if k:
                p.z += dz * k
                v.co = mi @ p
        o.data.update()
        mark(o, s, f"end of the cable at the gearbox lowered {-dz*100:.1f} cm (4 cm with the engine + 2.3 cm below "
                   "the battery tray), smooth ramp from x -0.20; unchanged towards the bulkhead; " + why)
    o = bpy.data.objects.get("Breather_gearbox")
    if o and o.type == "MESH":
        rad = tube_radius("Breather_gearbox")
        mw = o.matrix_world
        vs = [mw @ v.co for v in o.data.vertices]
        rings = [sum(vs[i:i + 10], Vector()) / 10 for i in range(0, len(vs) - 9, 10)]
        tail = [p for p in rings if p.y < 0.215 and p.z > 0.655]
        base = rings[0]
        jh = bpy.data.objects.get("Gearbox_JH3")
        if jh is not None and jh.get("level") == 4:
            base = base + Vector((0, 0, ENGINE_DZ))   # gearbox moved with the engine, filter end stays
        zt = 0.485                              # between gearbox top (0.465 after the move) and the tray
        pts = [tuple(base), (base.x - 0.006, base.y - 0.02, zt), (0.150, 0.262, zt), (0.132, 0.232, zt),
               (0.112, 0.212, 0.52), (0.104, 0.206, 0.57), (0.102, 0.205, 0.62)] + [tuple(p) for p in tail]
        n = rebuild_tube("Breather_gearbox", pts, rad)
        mark(n, s, "breather hose routed under the battery tray to the side of the engine and up beside the "
                   "battery (y < 0.215); previously ran diagonally through the battery (up to 7 cm into it); end "
                   "at the filter unchanged; " + why)
    o = bpy.data.objects.get("Gearbox_studs_mount")
    if o:
        lo, hi = bbox(o)
        if hi.z > TRAY_Z - 0.002:
            remap_z("Gearbox_studs_mount", lo.z + 0.001, lo.z, hi.z, lo.z, TRAY_Z - 0.002)
            mark(o, s, f"left mount studs shortened to top {TRAY_Z - 0.002:.3f} (were {hi.z:.3f}, 2.7 cm into the "
                       "tray and battery). The left mount (Motor) does not fit between the case and the tray, see "
                       "the report")
    o = bpy.data.objects.get("Gearbox_switch_reversing")
    if o:
        lo, hi = bbox(o)
        if hi.z > LIMIT_Z:
            move("Gearbox_switch_reversing", (0, 0, LIMIT_Z - hi.z), s,
                 f"reversing light switch lowered {(hi.z - LIMIT_Z)*100:.1f} cm below the battery tray")


def apply():
    engine_follow()
    brakes()
    steering()
    gearbox_top()
    print("L4_Chassis done")
