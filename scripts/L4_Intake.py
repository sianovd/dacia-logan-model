"""L4: Fuel_Intake, LPG, Exhaust checked against the photos (2026-12-20). Report: status/L4_Intake.md.

Runs from Photos_L4.apply() after L4_Engine (engine lowered by (0, 0, -0.04)). Everything is found by name,
missing parts are skipped. Cover, intake and MAP targets are absolute (from the photos).

Measured with `verify.py tri` (cameras 19, 28, 30-35; points in cameras/verification/Intake/body.txt):
- air filter cover: width y -0.285..0.175 (front corners -0.26 / 0.167, rear right top corner (0.13, -0.29, 0.82)),
  front lip x 0.29-0.32 at z 0.70-0.75, notch for the dipstick y -0.195..-0.11 (x 0.28), rear top edge x 0.12;
  top slopes up to the rear (front top edge z ~0.735, rear ~0.83). Raised block at rear left (y 0.08..0.175)
  reaches back over the throttle to x ~-0.05.
- intake behind the cover: Delphi MAP connector (0.09, -0.26, 0.83), throttle clamp screw (-0.01, 0.054, 0.78):
  the manifold top is at the height of the cover's rear edge, about 13 cm higher than in the model.
"""
import os
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

DATE = "2026-12-20"
PH = {14: "IMG_20261220_121224011.jpg", 15: "IMG_20261220_121226224.jpg", 19: "IMG_20261220_121240620.jpg",
      26: "IMG_20261220_121259978.jpg", 28: "IMG_20261220_121319956.jpg", 30: "IMG_20261220_121324518.jpg",
      31: "IMG_20261220_121326783.jpg", 32: "IMG_20261220_121328688.jpg", 33: "IMG_20261220_121331008_HDR.jpg",
      34: "IMG_20261220_121334477_HDR.jpg", 35: "IMG_20261220_121336570_HDR.jpg"}
ENGINE = Vector((0.0, 0.0, -0.04))       # L4_Engine: whole engine lowered (status/L4_Engine.md)
X_MID = 0.22                             # head centre plane used by Photos_L4.swap_intake_exhaust()
MIRROR = Matrix(((-1, 0, 0, 2 * X_MID), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))


def src(*keys):
    return "photo " + ", ".join(f"photos/{PH[k]}" for k in keys) + f" ({DATE}), triangulation verify.py tri"


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def centre(o):
    lo, hi = bbox(o)
    return (lo + hi) / 2


def mark(o, source, what):
    o["level"] = 4
    o["source"] = source
    o["Photo_L4"] = what


def move(o, d, source, what):
    o.matrix_world = Matrix.Translation(Vector(d)) @ o.matrix_world
    mark(o, source, what)


def objs(pattern):
    r = re.compile(pattern)
    return [o for o in bpy.data.objects if r.match(o.name)]


def mat_of(name, fallback):
    o = bpy.data.objects.get(name)
    if o and o.data and getattr(o.data, "materials", None) and len(o.data.materials) and o.data.materials[0]:
        return o.data.materials[0]
    return c.material(fallback)


def col_of(name, default):
    o = bpy.data.objects.get(name)
    return o.users_collection[0] if o else bpy.data.collections[default]


def remove(*names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)


def warp(o, fn):
    """Move every vertex / control point p of o to p + fn(p) (world space)."""
    if not o:
        return
    mw, mi = o.matrix_world, o.matrix_world.inverted()
    if o.type == "MESH":
        for v in o.data.vertices:
            p = mw @ v.co
            v.co = mi @ (p + fn(p))
        o.data.update()
    elif o.type == "CURVE":
        for sp in o.data.splines:
            for q in sp.points:
                p = mw @ Vector(q.co[:3])
                n = mi @ (p + fn(p))
                q.co = (n.x, n.y, n.z, q.co[3])
            for q in sp.bezier_points:
                p = mw @ q.co
                d = fn(p)
                for a in ("co", "handle_left", "handle_right"):
                    setattr(q, a, mi @ (mw @ getattr(q, a) + d))


def near(anchor, delta, r):
    a, d = Vector(anchor), Vector(delta)

    def f(p):
        s = (p - a).length
        k = 1.0 if s <= r else max(0.0, 2.0 - s / r)
        return d * k
    return f


# ------------------------------------------------------------------ air filter cover (= engine cover)
Y0, Y1 = -0.285, 0.175            # right (-Y) and left (+Y) side
XR = 0.115                        # rear edge of the main cover
XF_R, XF_N, XF_L = 0.318, 0.274, 0.296   # front: right part, dipstick notch, left part
NOTCH = (-0.197, -0.112)
Z_LIP, Z_SPLIT = 0.705, 0.725     # bottom of the cover, joint tray/lid
ZT_REAR, ZT_FRONT = 0.830, 0.735  # top surface at XR and at x 0.305 (sloped, see photo 33)
BLOCK = [(-0.045, 0.082), (0.138, 0.082), (0.175, Y1), (-0.045, Y1)]
BLOCK_Z = (0.720, 0.842)


def z_top(x):
    t = (x - XR) / (0.305 - XR)
    return ZT_REAR + (ZT_FRONT - ZT_REAR) * max(0.0, min(1.05, t))


def outline(inset=0.0):
    ch = 0.025
    y0, y1 = Y0 + inset, Y1 - inset
    xr, xa, xn, xb = XR + inset, XF_R - inset, XF_N - inset, XF_L - inset
    n0, n1 = NOTCH[0] - inset, NOTCH[1] + inset
    return [(xr + ch, y0), (xa - ch, y0), (xa, y0 + ch), (xa, n0 - 0.012), (xn, n0 + 0.006), (xn, n1 - 0.006),
            (xb, n1 + 0.012), (xb, y1 - ch), (xb - ch, y1), (xr + ch, y1), (xr, y1 - ch), (xr, y0 + ch)]


def slab(name, pts, z0, ztop, col, mat, bevel=0.0):
    """Extrusion of an XY outline from z0 up to ztop(x) (a number or a function of x)."""
    bm = bmesh.new()
    f = ztop if callable(ztop) else (lambda x: ztop)
    bot = [bm.verts.new((x, y, z0)) for x, y in pts]
    top = [bm.verts.new((x, y, f(x))) for x, y in pts]
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    n = len(pts)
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


def air_filter():
    S = "Fuel_Intake"
    if not bpy.data.objects.get("Air_filter_cover"):
        return
    col = col_of("Air_filter_cover", S)
    m_box = mat_of("Air_filter_cover", S)
    m_el = mat_of("Air_filter_element", S)
    m_bolt = mat_of("Air_filter_bolt_1", S)
    lo = bbox(bpy.data.objects["Air_filter_cover"])
    remove("Air_filter_housing", "Air_filter_cover", "Air_filter_cover_lug", "Air_filter_element",
           "Air_filter_bolt_1")
    s = src(19, 28, 30, 31, 32, 33, 34, 35)
    o = slab("Air_filter_housing", outline(), Z_LIP, Z_SPLIT, col, m_box, 0.004)
    c.tag(o, S, 4, s, "lower half of the filter box; outline from triangulation of the cover corners (+-2 cm), "
                      "the box/lid split is not visible")
    o["Photo_L4"] = ("originally 270 x 380 mm at z 0.765-0.80; now 460 mm transversely (y -0.285..0.175), front "
                    "edge x 0.27-0.32, bottom z 0.705")
    o = slab("Air_filter_cover", outline(), Z_SPLIT, z_top, col, m_box, 0.010)
    c.tag(o, S, 4, s, "filter lid = large black cover over the engine; top surface sloping, front at z 0.735, "
                      "rear at x 0.115 z 0.83; notch at the front for the oil dipstick (y -0.20..-0.11)")
    o["Photo_L4"] = ("8 cm wider and moved 5 cm to the right (-Y), front edge 4-8 cm back and 7-12 cm lower, rear "
                    "edge 3 cm forward; dipstick notch moved from y -0.13..-0.01 to -0.20..-0.11 (was x "
                    f"{lo[0].x:.3f}-{lo[1].x:.3f}, y {lo[0].y:.3f}-{lo[1].y:.3f}, z {lo[0].z:.3f}-{lo[1].z:.3f})")
    o = slab("Air_filter_cover_lug", BLOCK, BLOCK_Z[0], BLOCK_Z[1], col, m_box, 0.008)
    c.tag(o, S, 4, s, "raised part at rear left: takes air from the filter back and down to the throttle body; "
                      "sloping front edge in photos 31, 34, 35; rear end x -0.045 and height +-4 cm (all cameras "
                      "from the front and above)")
    o["Photo_L4"] = "extended rearwards from x 0.085 to -0.045 (over the throttle), top at z 0.842 instead of 0.883, sloping front edge"
    o = slab("Air_filter_element", outline(0.025), Z_LIP + 0.008, Z_SPLIT + 0.03, col, m_el)
    c.tag(o, S, 1, s, "filter element inside; shape estimated from the box outline",
          "clogged element = less air, poorer performance")
    o = c.cylinder("Air_filter_bolt_1", (0.150, -0.300, 0.800), 0.006, 0.014, col, m_bolt, axis="Z", segments=12)
    c.tag(o, S, 4, src(26, 30, 33), "Torx screw of the cover at the right rear, position from triangulation "
                                    "(L4_Engine: 0.15, -0.31, 0.79-0.81)")
    o["Photo_L4"] = "from (0.097, -0.166, 0.806) to (0.150, -0.300, 0.800) to match the new cover corner"
    for n, xy in (("Air_filter_clip_1", (0.16, -0.10)), ("Air_filter_clip_2", (0.26, -0.10))):
        u = bpy.data.objects.get(n)
        if u:
            a, b = bbox(u)
            ctr = (a + b) / 2
            move(u, (xy[0] - ctr.x, xy[1] - ctr.y, Z_LIP - b.z), s, "mounting under the new base of the box (not "
                                                                    "visible, estimate)")
    for n in ("Air_filter_neck_breather_oil", "Air_filter_neck_gearbox"):
        u = bpy.data.objects.get(n)
        if u:
            a, b = bbox(u)
            move(u, (0, 0, Z_LIP - b.z + 0.01), s, "spigot under the base of the box moved down with the base "
                                                   "(not visible)")


# ------------------------------------------------------------------ snorkel
def snorkel():
    S = "Fuel_Intake"
    old = bpy.data.objects.get("Intake_snorkel")
    if not old:
        return
    col = old.users_collection[0]
    m = mat_of("Intake_snorkel", S)
    remove("Intake_snorkel")
    o = c.tube("Intake_snorkel", [(0.676, -0.11, 0.716), (0.56, -0.16, 0.63), (0.44, -0.165, 0.645), (0.395, -0.12, 0.70),
                                (0.382, -0.05, 0.712), (0.372, 0.01, 0.712), (0.33, 0.04, 0.705)], 0.042, col, m)
    c.tag(o, S, 4, src(15, 31, 33),
          "corrugated hose (fabric-wrapped) horizontally in front of the cover: from an elbow on the right (-Y) "
          "leftwards into the spigot under the left part of the cover at y 0.04; hose triangulation (0.37-0.39, "
          "-0.11..0.04, top at z 0.76); section from the elbow to the air inlet estimated",
          "a crack or a fallen-off hose = unmetered air intake, snow and water into the filter")
    o["Photo_L4"] = ("originally a hose r 32 mm into the front wall of the cover at y 0.055 z 0.78; now r 42 mm, "
                    "runs in front of the cover at z ~0.71 and enters from below into the spigot under the left "
                    "part of the cover")
    neck = bpy.data.objects.get("Air_filter_neck_snorkel")
    if neck:
        move(neck, Vector((0.305, 0.04, 0.70)) - centre(neck), src(31, 33),
             "snorkel spigot under the left part of the cover (photo 31: black stub), was in the front wall at z "
             "0.785")


# ------------------------------------------------------------------ intake: raised to the cover's rear edge
UP_RE = (r"^(Intake_plenum|Intake_seal_flap|Intake_tongue_cover|Intake_bolt_cover_|Throttle_body|Connector_throttle_body|"
         r"EC_Bolt_throttle_body_|Air_filter_clamp_flap|Sensor_temperature_air|Connector_temperature_air|"
         r"Valve_breather_canister|LPG_rail|LPG_injector_|LPG_connector_injector_|LPG_harness_injector_petrol)")
MAP_RE = r"^(Sensor_pressure_intake|Connector_MAP|EC_Bolt_MAP)"
ENG_RE = r"^(Intake_flange_head|Intake_seal$|Intake_bolt_head_|Injector_\d)"


def intake():
    pl = bpy.data.objects.get("Intake_plenum")
    if not pl:
        return Vector((0, 0, 0))
    lo, hi = bbox(pl)
    D = Vector((0.035 - (lo.x + hi.x) / 2, ((-0.26 - lo.y) + (0.007 - hi.y)) / 2, 0.79 - hi.z))
    s = src(14, 26, 30, 31, 33, 34, 35)
    why = (f"intake moved by ({D.x * 100:+.1f}, {D.y * 100:+.1f}, {D.z * 100:+.1f}) cm: in the photos the top of "
           "the intake manifold is right behind the rear edge of the filter cover; throttle clamp (-0.01, 0.054, "
           "0.78) and MAP connector (0.09, -0.26, 0.83) triangulated from 5-6 photos; height +-3 cm")
    for o in objs(UP_RE):
        move(o, D, s, why)
    # the manifold reaches further right (-Y) than the model's plenum: MAP end at y ~-0.29 (photos 31, 34)
    lo, hi = bbox(pl)
    k = (hi.y + 0.29) / (hi.y - lo.y)
    warp(pl, lambda p: Vector((0.0, (hi.y - (hi.y - p.y) * k) - p.y, 0.0)))
    pl["Photo_L4"] = why + f"; stretched in Y by {(k - 1) * (hi.y - lo.y) * 100:.1f} cm towards the right end (y -0.29)"
    sen = bpy.data.objects.get("Sensor_pressure_intake")
    if sen:
        a, b = bbox(sen)
        dm = Vector((0.065 - (a.x + b.x) / 2, -0.262 - (a.y + b.y) / 2, 0.810 - b.z))
        for o in objs(MAP_RE):
            move(o, dm, s, f"MAP sensor on the right (-Y) end of the manifold, shift ({dm.x:+.3f}, {dm.y:+.3f}, "
                           f"{dm.z:+.3f}) m; Delphi connector in photos 14, 26, 30, 31, 33-35 at (0.09, -0.26, "
                           "0.83) +-3 cm")
    for o in objs(ENG_RE):
        move(o, ENGINE, "L4_Engine: engine 4 cm lower (status/L4_Engine.md)", "moved -4 cm in Z with the cylinder head")

    def blend(p):
        w = max(0.0, min(1.0, (0.095 - p.x) / 0.085))
        return D * w + ENGINE * (1 - w)
    for i in range(1, 5):
        r = bpy.data.objects.get(f"Intake_runner_{i}")
        if r:
            warp(r, blend)
            mark(r, s, "end at the head moved with the engine (-4 cm), end at the manifold with the raised "
                       "manifold; shape estimated")
    v = bpy.data.objects.get("Hose_purge_intake")
    if v:
        warp(v, near(centre(v), D, 0.03))
        mark(v, s, "small hose to the canister purge valve moved with the intake")
    th = bpy.data.objects.get("Throttle_body")
    if th:
        a, b = bbox(th)
        inlet = Vector(((a.x + b.x) / 2, b.y, (a.z + b.z) / 2))
        S = "Fuel_Intake"
        col = col_of("Air_filter_outlet", S)
        m = mat_of("Air_filter_outlet", S)
        remove("Air_filter_outlet")
        o = c.tube("Air_filter_outlet", [(0.0, 0.135, BLOCK_Z[0] + 0.03), (inlet.x, inlet.y + 0.035, inlet.z + 0.01),
                                              tuple(inlet)], 0.028, col, m)
        c.tag(o, S, 2, s, "short neck from the raised part of the cover into the throttle body (clamp in photos "
                          "14, 26, 31); shape estimated")
        o["Photo_L4"] = "instead of a 20 cm long pipe down to the throttle there is a short neck, the throttle is now just below the raised part"
    return D


# ------------------------------------------------------------------ LPG at the intake
def lpg(D):
    s = src(14, 26, 31, 34)
    inj = {i: centre(bpy.data.objects[f"Injector_{i}"]).y for i in range(1, 5)
           if bpy.data.objects.get(f"Injector_{i}")}
    for i in range(1, 5):
        t = bpy.data.objects.get(f"LPG_nozzle_{i}")
        if not t or i not in inj:
            continue
        ctr = centre(t)
        move(t, Vector((0.070, inj[i], 0.755)) - ctr, s,
             f"after the intake swap the LPG nozzle was at the front (x {ctr.x:.2f}, z {ctr.z:.2f}); now in the "
             f"top of intake runner {i} behind the cover, where four thin hoses enter the manifold (photos 14, 26)")
    for i in range(1, 5):
        h, t, v = (bpy.data.objects.get(n) for n in (f"LPG_small_hose_{i}", f"LPG_nozzle_{i}", f"LPG_injector_{i}"))
        if not (h and t and v):
            continue
        a, b = bbox(v)
        ta, tb = bbox(t)
        p0 = Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, a.z))
        p1 = Vector(((ta.x + tb.x) / 2, (ta.y + tb.y) / 2, tb.z))
        top = max(p0.z, p1.z) + 0.05
        r = h.data.bevel_depth or 0.004
        m = h.data.materials[0] if h.data.materials else None
        col = h.users_collection[0]
        remove(h.name)
        n = c.tube(f"LPG_small_hose_{i}", [tuple(p0), (p0.x, p0.y, top - 0.01), ((p0.x + p1.x) / 2, p1.y, top),
                                        (p1.x, p1.y, top - 0.01), tuple(p1)], r, col, m)
        c.tag(n, "LPG", 4, s, "thin LPG hose looping from above into the intake runner (photos 14, 26); length "
                              "and shape estimated",
              "a cracked or softened hose = gas leak, smell of LPG, uneven running on gas")
        n["Photo_L4"] = "new route from the LPG injector to the nozzle in the intake runner"
    rail = bpy.data.objects.get("LPG_rail_injectors")
    if not rail:
        return
    ra, rb = bbox(rail)
    sen = bpy.data.objects.get("LPG_sensor_pressure")
    if sen:
        d = Vector(((ra.x + rb.x) / 2, ra.y - 0.02, (ra.z + rb.z) / 2)) - centre(sen)
        for n in ("LPG_sensor_pressure", "LPG_connector_sensor_pressure"):
            o = bpy.data.objects.get(n)
            if o:
                move(o, d, "derived from the intake swap (Photos_L4) and the LPG rail; not visible in the photos",
                     "LPG pressure sensor moved from the front (x 0.52, old intake position) to the right end of "
                     "the LPG rail; estimate")
    h = bpy.data.objects.get("LPG_hose_filter_rail")
    f = bpy.data.objects.get("LPG_filter")
    if h and f:
        fa, fb = bbox(f)
        p0 = Vector((fb.x, (fa.y + fb.y) / 2, (fa.z + fb.z) / 2))
        p1 = Vector(((ra.x + rb.x) / 2, ra.y - 0.04, (ra.z + rb.z) / 2))
        r = h.data.bevel_depth or 0.006
        m = h.data.materials[0] if h.data.materials else None
        col = h.users_collection[0]
        remove(h.name)
        n = c.tube("LPG_hose_filter_rail", [tuple(p0), (p0.x + 0.02, p0.y - 0.04, p0.z), (0.20, -0.37, 0.66),
                                              (0.05, -0.33, 0.70), (p1.x, p1.y - 0.03, p1.z), tuple(p1)], r, col, m)
        c.tag(n, "LPG", 1, "derived from the intake swap (Photos_L4); not visible in the photos",
              "gaseous-phase hose from the filter to the LPG injector rail at the rear; route on the right round "
              "the cover estimated",
              "a cracked hose = gas leak, smell of LPG")
        n["Photo_L4"] = "end led to the old intake position at the front; now to the rail at the rear"


# ------------------------------------------------------------------ petrol fuel rail (left at the front by the swap)
def fuel_rail():
    lst = bpy.data.objects.get("Fuel_rail")
    if not lst or centre(lst).x < X_MID:
        return
    names = [o.name for o in objs(r"^Fuel_rail")]
    pr = bpy.data.objects.get("Fuel_rail_fitting")
    old = centre(pr) if pr else None
    T = Matrix.Translation(ENGINE) @ MIRROR
    for n in names:
        o = bpy.data.objects[n]
        o.matrix_world = T @ o.matrix_world
        mark(o, "derived from the intake swap (Photos_L4.swap_intake_exhaust) and the engine shift (L4_Engine)",
             "fuel rail mirrored rearwards with the intake above the injectors (it had stayed at the front, the "
             "swap missed it) and moved -4 cm with the engine; it is under the cover, not visible in the photos")
    if old is not None:
        d = centre(pr) - old
        v = bpy.data.objects.get("Fuel_line")
        if v:
            warp(v, near(old, d, 0.04))
            v["Photo_L4"] = "end at the rail pulled to the new position of the rail union; route otherwise unchanged"


# ------------------------------------------------------------------ exhaust side bolted to the engine
EXH_RE = (r"^(Exhaust_manifold|Exhaust_nut_manifold|Heat_shield_manifold|Catalyst|Flange_catalyst|"
          r"Exhaust_sealing_ring_catalyst|Exhaust_bung_lambda_upper|Lambda_upper|Connector_lambda_upper|"
          r"EC_Bracket_connector_lambda_upper)")


def exhaust():
    lam = bpy.data.objects.get("Lambda_upper")
    lam_old = centre(lam) if lam else None
    for o in objs(EXH_RE):
        move(o, ENGINE, "L4_Engine: engine 4 cm lower (status/L4_Engine.md)",
             "moved -4 cm in Z with the engine; not visible from above in the photos (under the cover and behind "
             "the snorkel)")
    p = bpy.data.objects.get("Exhaust_down_piping")
    if p:
        warp(p, lambda q: ENGINE * max(0.0, min(1.0, (q.z - 0.22) / 0.12)))
        p["Photo_L4"] = "end at the catalytic converter moved -4 cm with the engine, end at the flexible joint stayed"
    k = bpy.data.objects.get("Cable_lambda_upper")
    if k and lam_old is not None:
        warp(k, near(lam_old, ENGINE, 0.05))
        k["Photo_L4"] = "end at the sensor moved -4 cm with the sensor"


def tailpipe():
    """Photos 05 and 07 (rear corners, cameras in cameras/poses_extra.json) show no tailpipe below the rear bumper,
    the model's ended 2.7 cm in front of the bumper's rear face and hung below it. Now it ends just behind the
    silencer (moved 5 cm forward), where the bumper hides it from both cameras."""
    o = bpy.data.objects.get("Tailpipe")
    if not o:
        return
    s = (f"photo photos/IMG_20261220_121122065.jpg, photos/IMG_20261220_121108573_HDR.jpg ({DATE}), cameras 05 and "
         "07 (cameras/poses_extra.json)")
    # silencer 5 cm forward: its rear lower edge (z 0.21) was just inside the view under the bumper in photo 07
    dx = 0.05
    for n in ("Rear_silencer", "Hanger_4", "Hanger_5"):
        t = bpy.data.objects.get(n)
        if t:
            move(t, (dx, 0, 0), s, "silencer moved 5 cm forward: it is not visible below the bumper in photo 07, "
                                   "in the model its rear lower edge peeped out; position otherwise the L1 "
                                   "estimate")
    zt = bpy.data.objects.get("Exhaust_rear_pipe")
    if zt:
        warp(zt, lambda q: Vector((dx, 0, 0)) * max(0.0, min(1.0, (-2.95 - q.x) / 0.12)))
        zt["Photo_L4"] = "rear end pulled 5 cm forward with the silencer"
    lo, hi = bbox(o)
    x_end = -3.51 + dx + 0.005
    move(o, (x_end - lo.x, 0.0, 0.0), s,
         f"tailpipe end shortened by {(x_end - lo.x) * 100:.0f} cm towards the front: not visible below the rear "
         "bumper in photos 05 and 07, the end is now hidden in the rear part of the silencer behind the bumper; "
         "shape and direction of the end unknown")


def apply():
    tailpipe()
    air_filter()
    snorkel()
    D = intake()
    lpg(D)
    fuel_rail()
    exhaust()
    bpy.context.view_layer.update()
    print("L4_INTAKE done")
