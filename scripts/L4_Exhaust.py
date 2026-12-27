"""L4 Exhaust, ignition and intake based on workshop drawings and the lambda sensor photo (2026-12-25). Report: status/L4_Exhaust.md.

Run from Photos_L4.apply() as the last area (alphabetically after L4_Intake). Corrects Photos_L4.swap_intake_exhaust():
the exhaust is at the REAR by the bulkhead, the head intake ports at the FRONT by the radiator. At the rear top lies only the plenum of the intake manifold
with the throttle and MAP, its runners go forward over the rocker cover. Evidence:
- renaultbook, D4F exhaust manifold (fig. 3163-3168): manifold under the coil and harness, view from the bulkhead, next to the right driveshaft;
- renaultbook, intake manifold (fig. 3105, 3106): runners over the cover, bolts at the head next to the oil dipstick (the dipstick is at the front);
- photos/IMG_20261220_121308559.jpg: by the bulkhead a rusty exhaust pipe with the lambda sensor on top and a pressed shield.

Dimensions of the catalytic converter body and coil are scaled from the figures (ratio to the 45 mm pipe), accuracy about 15 %.
"""
import math
import os
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

DATE = "2026-12-25"
RB = "https://www.renaultbook.ru/en/Logan/2/power/"
MAN = RB + "exhaust/vypusknoy-kollektor-dvigatelya-d4f-1-2-l (fig. 3163-3168)"
PIPE = RB + "exhaust/vyhlopnoy-truboprovod (fig. 3184, D4F)"
INT = RB + "exhaust/vpusknoy-kollektor (fig. 3101-3107)"
COIL = RB + "electrics/snyatie-i-ustanovka-katushki-zazhiganiya-dvigatelya-d4f-1-2-l (fig. 3231, 3232)"
CATP = "https://www.tutto-parts.com/89659-...-200288788r.html (part photos); catalyseur59.fr AS 30226: length 790 mm"
PHOTO = "photo photos/IMG_20261220_121308559.jpg (2026-12-20)"
X_MID = 0.22
MIRROR = Matrix(((-1, 0, 0, 2 * X_MID), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
CYL = [-0.0575 + 0.0755 * k for k in (1.5, 0.5, -0.5, -1.5)]      # cylinder 1 at the gearbox end (+Y)
PIPE_R = 0.0225                                                  # 45 mm pipe (estimate from the figure)

BACK = re.compile(r"^(Rocker_(?!cover)|Shaft_rocker_|Valves_|Adjusting_bolts_|Injector_|Connector_injector_|"
                  r"EC_Branch_injector_|Harness_injector|Intake_flange_head|Intake_seal$|Intake_bolt_head_|"
                  r"Fuel_rail|Connector_lambda_upper|EC_Bracket_connector_lambda_upper|EC_Clamp_cable_lambda_upper|"
                  r"Harness_to_lambda_upper)")
GONE = ("Exhaust_manifold", "Exhaust_nut_manifold", "Heat_shield_manifold", "Catalyst", "Flange_catalyst",
        "Exhaust_sealing_ring_catalyst", "Exhaust_bung_lambda_upper", "Exhaust_bung_lambda_lower",
        "Lambda_upper", "Lambda_lower", "Cable_lambda_upper", "Cable_lambda_lower", "Front_pipe",
        "Exhaust_flexible_joint", "Exhaust_down_piping", "Exhaust_clamp_front",
        "Ignition_coil", "Connector_coil", "Bracket_HT_lead", "Bracket_HT_lead_leg_1", "Bracket_HT_lead_leg_2",
        *[f"{n}{i}" for i in range(1, 5) for n in ("HT_lead_", "Coil_outlet_", "HT_boot_coil_", "Intake_runner_")],
        *[f"Coil_bolt_{i}" for i in (1, 2, 3)])
KEEP = {}                                                        # faults of the original parts


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def M(name, rgb, metal=0.0, rough=0.5):
    return c.material(name, (*rgb, 1.0), metallic=metal, roughness=rough)


def frame(d):
    d = d.normalized()
    u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((0, 1, 0))).normalized()
    return d, u, d.cross(u)


def lathe(bm, p0, d, prof, seg=40):
    """Body of revolution: prof = [(distance along the axis, radius)], axis d from point p0."""
    d, u, v = frame(Vector(d))
    p0 = Vector(p0)
    rings = []
    for s, r in prof:
        if r < 1e-6:
            rings.append([bm.verts.new(p0 + d * s)])
        else:
            rings.append([bm.verts.new(p0 + d * s + (u * math.cos(a) + v * math.sin(a)) * r)
                          for a in (2 * math.pi * i / seg for i in range(seg))])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        for i in range(seg):
            j = (i + 1) % seg
            f = [a[0], b[j], b[i]] if len(a) == 1 else [a[i], a[j], b[0]] if len(b) == 1 else [a[i], a[j], b[j], b[i]]
            bm.faces.new(f)


def spline(pts, n=14):
    P = [Vector(p) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, d, e = P[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * b) + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t
                              + (3 * b - a - 3 * d + e) * t ** 3))
    return out + [P[-2]]


def length(p):
    return sum((b - a).length for a, b in zip(p, p[1:]))


def at(p, s):
    for a, b in zip(p, p[1:]):
        L = (b - a).length
        if s <= L:
            return a + (b - a) * (s / L), (b - a).normalized()
        s -= L
    return p[-1], (p[-1] - p[-2]).normalized()


def cut(p, s0, s1, n=40):
    return [at(p, s0 + (s1 - s0) * i / n)[0] for i in range(n + 1)]


def sweep(bm, pts, r, seg=22):
    d, u, _ = frame(pts[1] - pts[0])
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = (u - d * u.dot(d)).normalized()
        v = d.cross(u)
        rr = r(i / (len(pts) - 1)) if callable(r) else r
        rings.append([bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * rr)
                      for a in (2 * math.pi * k / seg for k in range(seg))])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def slab(bm, ctr, size, rot=None):
    vs = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    for v in vs:
        q = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        v.co = (rot @ q if rot else q) + Vector(ctr)


def make(name, system, fn, mat, level, source, note, faults=None, smooth=True, photo=None):
    col = bpy.data.collections.get(system)
    bm = bmesh.new()
    fn(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = c.mesh_from_bmesh(name, bm, col, mat)
    for p in o.data.polygons:
        p.use_smooth = smooth
    if smooth:
        m = o.modifiers.new("Edges", "EDGE_SPLIT")
        m.split_angle = math.radians(38)
    c.tag(o, system, level, source, note, faults if faults is not None else KEEP.get(name, ""))
    if photo:
        o["Photo_L4"] = photo
    return o


# ------------------------------------------------------------------ exhaust axis from the manifold flange to the clamp (790 mm)
FL = Vector((0.000, 0.085, 0.452))                               # joint between the manifold and the catalytic converter section (ball-joint seal)
FD = Vector((-0.95, -0.02, -0.31)).normalized()                  # the flange points back to the bulkhead, slightly down
AXIS = [FL, FL + FD * 0.05, (-0.115, 0.076, 0.420), (-0.195, 0.062, 0.405), (-0.275, 0.040, 0.350),
        (-0.345, 0.018, 0.292), (-0.420, 0.004, 0.262), (-0.500, -0.010, 0.248), (-0.600, -0.024, 0.248),
        (-0.730, -0.038, 0.257), (-0.800, -0.045, 0.265)]
ASSY = 0.790
CAT = (0.375, 0.515)                                             # cylindrical part of the body along the axis
CAT_R = 0.059
S_UP, S_DN = 0.075, 0.640                                        # sensors along the axis from the flange


def remember():
    for n in GONE:
        o = bpy.data.objects.get(n)
        if o:
            KEEP[n] = o.get("faults", "")
            bpy.data.objects.remove(o, do_unlink=True)


def back():
    n = 0
    for o in list(bpy.data.objects):
        if BACK.match(o.name):
            o.matrix_world = MIRROR @ o.matrix_world
            o["level"] = min(int(o.get("level", 1)), 2) if not o.name.startswith("Valve") else 1
            o["source"] = f"{INT}; {MAN}"
            o["Photo_L4"] = "returned to the original side of the head: intake at the front, exhaust at the rear (L4_Exhaust, 2026-12-25)"
            n += 1
    print("L4_Exhaust: mirrored back", n)


def exhaust():
    S = "Exhaust"
    ax = spline(AXIS)
    iron = M("LV_cast_iron", (0.33, 0.20, 0.13), 0.6, 0.75)
    inox = M("LV_stainless", (0.55, 0.52, 0.48), 0.9, 0.32)
    can = M("LV_plastic_catalyst", (0.62, 0.56, 0.47), 0.9, 0.30)
    steel = M("LV_steel", (0.60, 0.61, 0.63), 0.9, 0.35)
    seal = M("LV_seal", (0.32, 0.32, 0.33), 0.5, 0.8)
    heat_mat = M("LV_shield", (0.72, 0.72, 0.70), 0.9, 0.45)
    coll = FL - FD * 0.055

    def man(bm):
        slab(bm, (0.1155, -0.0575, 0.592), (0.009, 0.285, 0.050))
        for i, y in enumerate(CYL):
            sweep(bm, spline([(0.116, y, 0.592), (0.080, y + 0.004, 0.586), (0.046, y * 0.72 + 0.026, 0.548),
                              coll + Vector((0.004, -0.018 + 0.004 * (3 - 2 * i), 0.018)), coll]), 0.0175)
        lathe(bm, coll - FD * 0.012, FD, [(0, 0), (0, 0.022), (0.012, 0.030), (0.057, 0.031), (0.057, 0.0)])
        d, u, v = frame(FD)
        R = Matrix((u, v, d)).transposed()
        slab(bm, FL - FD * 0.014, (0.116, 0.062, 0.010), R)
        lathe(bm, FL - FD * 0.019, FD, [(0, 0), (0, 0.040), (0.010, 0.040), (0.010, 0)])
    make("Exhaust_manifold", S, man, iron, 3, f"{MAN}; {PHOTO}",
         "4-1 exhaust manifold on the REAR side of the head (towards the bulkhead), under the coil and harness; "
         "runners merge down to the left (towards cylinder 1 and the gearbox), flange faces rearwards; nuts 10 "
         "Nm, then 25 Nm in sequence",
         photo="returned to the rear and rebuilt from the drawing (2026-12-25)")
    make("Exhaust_nut_manifold", S,
         lambda bm: [lathe(bm, (0.104, y, z), (1, 0, 0), [(0, 0), (0, 0.0072), (0.008, 0.0072), (0.008, 0)], 6)
                     for y, z in [(CYL[0] + .036, .610), ((CYL[0] + CYL[1]) / 2, .574), ((CYL[1] + CYL[2]) / 2, .610),
                                  ((CYL[2] + CYL[3]) / 2, .574), (CYL[3] - .036, .610)]],
         steel, 3, MAN, "5 manifold nuts, tightening order 1 in the middle, 2, 3, 4, 5; 10 Nm and then 25 Nm", smooth=False)

    def shield(bm):
        vs = {}
        for i in range(9):
            for j in range(7):
                y = -0.185 + 0.285 * i / 8
                z = 0.495 + 0.092 * j / 6
                x = (0.004, 0.004, 0.004, 0.006, 0.014, 0.034, 0.060)[j] + 0.003 * ((i + j) % 2)
                y = max(y, -0.185 + (0.56 - z) * 2.2)
                vs[i, j] = bm.verts.new((x, y, z))
        for i in range(8):
            for j in range(6):
                bm.faces.new([vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]])
    make("Heat_shield_manifold", S, shield, heat_mat, 2, f"{MAN}; shape retraced by eye",
         "heat shield over the manifold from the bulkhead side, held by 3 screws (5 in the figure)")

    def bulk(bm):
        vs = {}
        for i in range(13):
            for j in range(17):
                y = -0.055 + 0.24 * i / 12
                t = j / 16
                x = -0.255 - 0.10 * (1 - t) ** 2
                vs[i, j] = bm.verts.new((x + 0.002 * ((i + j) % 2), y, 0.415 + 0.17 * t))
        for i in range(12):
            for j in range(16):
                bm.faces.new([vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]])
    make("Exhaust_shield_bulkhead", S, bulk, heat_mat, 4, PHOTO,
         "pressed aluminium shield between the exhaust and bulkhead; in the photo it is right behind the pipe "
         "with the upper sensor. Position +-5 cm.",
         "A loose shield rattles. Without the shield the insulation and brake pipes on the bulkhead get cooked.", photo="new part from the photo")

    d, u, v = frame(FD)

    def flange(bm):
        R = Matrix((u, v, d)).transposed()
        vs = bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=1, radius2=1, depth=0.008)["verts"]
        for w in vs:                                              # diamond-shaped flange with 2 holes
            a = math.atan2(w.co.y, w.co.x)
            r = 0.036 + 0.022 * abs(math.cos(a)) ** 2.2
            w.co = R @ Vector((r * math.cos(a), r * math.sin(a), w.co.z)) + FL + FD * 0.012
        lathe(bm, FL - FD * 0.002, FD, [(0, 0), (0, 0.034), (0.020, PIPE_R), (0.020, 0)])
    make("Flange_catalyst", S, flange, steel, 3, f"{PIPE}; {CATP}",
         "loose flange with 2 holes and a funnel-shaped pipe end; 2 bolts with springs press it on, the joint may "
         "rock slightly with the engine. Studs 6.5 Nm, nuts 21 Nm (fig. 3184).",
         "Burnt-out ball-joint seal or slackened springs: ticking when cold, soot round the flange and unmetered "
         "air just before the upper lambda sensor. This can falsify P0420. Check: with the engine cold, listen at "
         "the bulkhead and look for soot.",
         photo="2 bolts with springs instead of 3 bolts")

    def springs(bm):
        for s in (-1, 1):
            p = FL + u * (0.046 * s)
            lathe(bm, p - FD * 0.022, FD, [(0, 0), (0, 0.004), (0.062, 0.004), (0.062, 0)], 12)
            lathe(bm, p + FD * 0.050, FD, [(0, 0), (0, 0.0095), (0.003, 0.0095), (0.003, 0.007), (0.010, 0.007), (0.010, 0)], 6)
            sweep(bm, [p + FD * (0.017 + 0.033 * k / 100) + (u * math.cos(k * .377) + v * math.sin(k * .377)) * 0.0085
                       for k in range(101)], 0.0013, 8)
    make("Exhaust_bolts_spring", S, springs, steel, 3, f"{PIPE}; {MAN} (1)",
         "2 studs with springs and nuts: 6.5 Nm stud, 21 Nm nut; access from below next to the right driveshaft",
         "A cracked or rusted spring = the joint blows. Soak with penetrating oil a day before undoing.", smooth=True)
    make("Exhaust_sealing_ring_catalyst", S,
         lambda bm: lathe(bm, FL - FD * 0.006, FD, [(0, 0.024), (0, 0.030), (0.007, 0.035), (0.013, 0.030), (0.013, 0.024),
                                                    (0, 0.024)]),
         seal, 3, f"{PIPE} (part 1); {CATP}", "ball-joint seal ring (braid with graphite) between the manifold and "
                                             "the catalytic converter section; always new")

    def front(bm):
        sweep(bm, cut(ax, 0.012, CAT[0] - 0.022), PIPE_R)
        sweep(bm, cut(ax, CAT[1] + 0.022, ASSY), PIPE_R)
    make("Front_pipe", S, front, inox, 2, f"{PIPE}; {CATP}; {PHOTO}; route estimated",
         "45 mm pipe (estimate) before and after the catalytic converter, one unit with it, 790 mm from flange to "
         "clamp. Runs from the engine rearwards over the steering rack and then drops under the floor. There is "
         "NO flexible bellows here, movement is taken by the sprung joint.")

    p0, dc = at(ax, CAT[0])
    p1, _ = at(ax, CAT[1])
    dc = (p1 - p0).normalized()
    L = (p1 - p0).length

    def body(bm):                                                 # shell with jaws, hollow inside
        lathe(bm, p0 - dc * 0.030, dc, [(0, PIPE_R), (0.010, 0.036), (0.030, CAT_R - 0.003), (0.030, CAT_R + 0.002),
                                        (0.036, CAT_R + 0.002), (0.037, CAT_R), (0.023 + L, CAT_R),
                                        (0.024 + L, CAT_R + 0.002), (0.030 + L, CAT_R + 0.002), (0.030 + L, CAT_R - 0.003),
                                        (0.050 + L, 0.036), (0.060 + L, PIPE_R), (0.060 + L, PIPE_R - 0.0015),
                                        (0.049 + L, 0.0345), (0.029 + L, CAT_R - 0.0045), (0.031, CAT_R - 0.0045),
                                        (0.011, 0.0345), (0, PIPE_R - 0.0015), (0, PIPE_R)], 56)
    o = make("Catalyst", S, body, can, 3, f"{PIPE}; {CATP}; OE 200288788R; KF-79619: 3.4 kg, cordierite "
                                             "monolith",
             "three-way catalytic converter UNDER THE FLOOR behind the engine, not at the manifold. Body about "
             "118 mm diameter and 140 mm cylindrical length (scaled from the drawing, +-15 %), whole part 790 mm, "
             "3.4 kg. Upper lambda sensor before it, lower one after it.",
             photo="moved from the engine to under the floor, true shape from the drawing and part photos")
    make("Catalyst_mat", S,
         lambda bm: lathe(bm, p0 + dc * 0.008, dc, [(0, 0.050), (0, CAT_R - 0.005), (L - 0.016, CAT_R - 0.005),
                                                    (L - 0.016, 0.050), (0, 0.050)], 48),
         M("LV_mat", (0.86, 0.82, 0.70), 0, 0.95), 2, f"{PIPE} (ceramic fibre, do not drop the part); thickness "
                                                        "estimated",
         "ceramic fibre mat holds the monolith in the shell",
         "A blown-out mat lets the monolith loose: it rattles and crumbles. Do not inhale the fibres.")

    def mono(bm):
        lathe(bm, p0 + dc * 0.006, dc, [(0, 0), (0, 0.0498), (L - 0.012, 0.0498), (L - 0.012, 0)], 48)
    m = make("Catalyst_monolith", S, mono, M("LV_cordierite", (0.80, 0.72, 0.58), 0, 0.9), 2,
             "https://www.krosfou.co.uk/catalysts-catalytic-converters/kf-79619-catalytic-converter-dacia-2337.html "
             "(cordierite); cell count not found",
             "ceramic honeycomb with a layer of precious metals and cerium oxide, which stores oxygen; channels "
             "only hinted at in the model",
             "Meltdown: unburnt fuel from misfiring burns inside and cordierite starts melting above about 1100 "
             "°C. Poisoning: phosphorus from burnt oil binds the cerium and the catalyst loses its oxygen "
             "storage. Both are reported as P0420.")
    m["shaft_p0"], m["shaft_p1"] = tuple(p0 + dc * 0.006), tuple(p0 + dc * (L - 0.006))

    def boss(s, up):
        p, dd = at(ax, s)
        n = (Vector(up) - dd * Vector(up).dot(dd)).normalized()
        return p + n * PIPE_R, n
    ceramic = M("LV_probe", (0.62, 0.63, 0.66), 0.95, 0.28)
    for name, s, up, lvl, why, cab in (
            ("upper", S_UP, (0, 0.05, 1), 4, f"{PHOTO}; {PIPE}",
             [(-0.06, 0.05, 0.555), (-0.02, -0.02, 0.600), (0.05, -0.10, 0.612)]),
            ("lower", S_DN, (0, 0.9, 0.45), 2, f"{PIPE}; {CATP}; exact location estimated",
             [(-0.40, 0.14, 0.36), (-0.20, 0.20, 0.45), (-0.05, 0.235, 0.50)])):
        b, n = boss(s, up)
        make(f"Exhaust_bung_lambda_{name}", S,
             lambda bm, b=b, n=n: lathe(bm, b - n * 0.004, n, [(0, 0), (0, 0.0145), (0.012, 0.0145), (0.012, 0)], 24),
             steel, lvl, why, f"M18x1.5 welded boss for the {name} lambda sensor")
        make(f"Lambda_{name}", "Engine_control",
             lambda bm, b=b, n=n: (
                 lathe(bm, b - n * 0.020, n, [(0, 0), (0, 0.0055), (0.018, 0.006), (0.018, 0.009), (0.028, 0.009), (0.028, 0)], 24),
                 lathe(bm, b + n * 0.008, n, [(0, 0), (0, 0.0127), (0.009, 0.0127), (0.009, 0)], 6),
                 lathe(bm, b + n * 0.017, n, [(0, 0), (0, 0.0085), (0.030, 0.008), (0.032, 0.0065), (0.045, 0.006), (0.045, 0)], 24)),
             ceramic, lvl, why + "; M18x1.5 thread, 4 wires (autodoc)",
             {"upper": "upper (control) sensor BEFORE the catalytic converter, sticks up from the pipe just after "
                       "the manifold flange, visible from above by the bulkhead; controls the mixture",
              "lower": "lower (monitoring) sensor AFTER the catalytic converter under the floor; monitors whether "
                       "the catalyst stores oxygen. Access only from below."}[name],
             photo="on the pipe after the flange, as in the photo" if name == "upper" else "under the floor after the catalytic "
                                                                                 "converter")
        con = bpy.data.objects.get(f"Connector_lambda_{name}")
        end = (sum(bbox(con), Vector()) / 2) if con else Vector(cab[-1])
        tip = b + n * 0.060
        o = c.tube(f"Cable_lambda_{name}", [tuple(tip), tuple(tip + n * 0.03), *cab, tuple(end)], 0.003,
                   bpy.data.collections["Engine_control"], M("LV_rubber", (0.03, 0.03, 0.035), 0, 0.6))
        c.tag(o, "Engine_control", 2, why, "sensor cable with 4 wires; route estimated", KEEP.get(f"Cable_lambda_{name}", ""))

    # clamp at the end of the catalytic converter section, the middle pipe only after it
    ps, ds = at(ax, ASSY)
    make("Exhaust_clamp_front", S,
         lambda bm: (lathe(bm, ps - ds * 0.03, ds, [(0, 0), (0, 0.0265), (0.06, 0.0265), (0.06, 0)], 28),
                     [lathe(bm, ps + ds * k + Vector((0, -0.028, -0.026)), (0, 1, 0),
                            [(0, 0), (0, 0.0045), (0.056, 0.0045), (0.056, 0)], 8) for k in (-0.014, 0.014)]),
         steel, 3, f"{PIPE}; clamp 1 bolt 25 Nm, 2 bolts 18 Nm", "clamp between the catalytic converter section "
                                                                   "and the middle section, 790 mm from the "
                                                                   "flange; always new when replacing the "
                                                                   "converter")
    o = bpy.data.objects.get("Middle_pipe")
    if o:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        mw = o.matrix_world
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mw @ v.co).x > ps.x + 0.02], context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
        o["Photo_L4"] = "shortened, starts at the front clamp (the catalytic converter section is 790 mm)"
    print(f"L4_Exhaust: axis {length(ax) * 1000:.0f} mm, clamp x {ps.x:.3f} y {ps.y:.3f} z {ps.z:.3f}")


RUN_Y = [y + 0.036 for y in CYL]


def intake():
    S = "Fuel_Intake"
    pl = M("LV_plastic_intake", (0.06, 0.06, 0.065), 0, 0.55)
    start = (-0.030, -0.085, -0.155, -0.235)
    for i, (y0, yr, y) in enumerate(zip(start, RUN_Y, CYL), 1):
        pts = spline([(0.050, y0, 0.728), (0.092, y0 * 0.6 + yr * 0.4, 0.728), (0.140, yr, 0.721), (0.235, yr, 0.718),
                      (0.318, yr - 0.004, 0.706), (0.372, y + 0.024, 0.668), (0.381, y + 0.010, 0.628), (0.352, y, 0.598), (0.322, y, 0.592)])
        make(f"Intake_runner_{i}", S, lambda bm, pts=pts: sweep(bm, pts, 0.0145), pl, 2, f"{INT}; cross-section estimated",
             f"intake runner of cylinder {i}: from the plenum at the rear over the rocker cover forward to the "
             "head",
             "A cracked runner or gasket = unmetered air, lean mixture and misfire.",
             photo="rebuilt forward over the rocker cover (drawing 3105)")
        t = bpy.data.objects.get(f"LPG_nozzle_{i}")
        if t:
            ctr = sum(bbox(t), Vector()) / 2
            tgt = Vector((0.092, y0 * 0.6 + yr * 0.4, 0.752))
            t.matrix_world = Matrix.Translation(tgt - ctr) @ t.matrix_world
            t["Photo_L4"] = "moved with the intake runner, location estimated"
            h = bpy.data.objects.get(f"LPG_small_hose_{i}")
            if h and h.type == "CURVE":
                p = min((q for sp in h.data.splines for q in sp.points),
                        key=lambda q: (h.matrix_world @ Vector(q.co[:3]) - ctr).length)
                w = h.matrix_world.inverted() @ (h.matrix_world @ Vector(p.co[:3]) + tgt - ctr)
                p.co = (*w, 1)
    for n in ("Air_filter_housing", "Air_filter_cover", "Air_filter_element"):   # bottom above the runners
        o = bpy.data.objects.get(n)
        if o:
            mw, mi = o.matrix_world, o.matrix_world.inverted()
            for v in o.data.vertices:
                p = mw @ v.co
                if p.x < 0.292 and p.z < 0.742:
                    p.z = 0.738 + max(0, p.z - 0.70) * 0.12
                    v.co = mi @ p
            o.data.update()
    h = bpy.data.objects.get("Fuel_line")
    if h and h.type == "CURVE":                                   # petrol to the rail at the front
        rail = bpy.data.objects.get("Fuel_rail_fitting")
        if rail:
            q = h.data.splines[0].points[-1]
            a = h.data.splines[0].points[0]
            tgt = sum(bbox(rail), Vector()) / 2
            e = q if (h.matrix_world @ Vector(q.co[:3])).x > (h.matrix_world @ Vector(a.co[:3])).x else a
            e.co = (*(h.matrix_world.inverted() @ tgt), 1)


def ignition():
    S = "Ignition"
    blk = M("LV_coil", (0.045, 0.045, 0.05), 0, 0.45)
    steel = M("LV_steel", (0.60, 0.61, 0.63), 0.9, 0.35)
    red = M("LV_HT_lead", (0.07, 0.07, 0.08), 0, 0.5)
    cx, cy, cz = -0.034, -0.125, 0.690
    ty = [cy + k for k in (0.043, 0.021, -0.015, -0.037)]         # 4 outlets in two pairs

    def coil(bm):
        slab(bm, (cx, cy, cz), (0.042, 0.112, 0.062))
        slab(bm, (cx, cy, cz + 0.034), (0.048, 0.118, 0.008))
        for y in (cy + 0.040, cy - 0.030):
            slab(bm, (cx - 0.010, y, cz - 0.036), (0.022, 0.020, 0.016))
        slab(bm, (cx, cy - 0.064, cz + 0.030), (0.024, 0.022, 0.014))
    make("Ignition_coil", S, coil, blk, 2, f"{COIL}; OE 8200702693 = Valeo 245195; body size estimated from the "
                                              "drawing",
         "one block with 4 outputs in two pairs, bolted to the REAR side of the intake manifold (towards the "
         "bulkhead), nearer the timing end. Three Torx T30 screws.", photo="moved from the end of the head back onto the intake manifold per "
                                                "drawing 3232")
    for i, p in enumerate([(cx - 0.024, cy + 0.040, cz - 0.036), (cx - 0.024, cy - 0.030, cz - 0.036)], 1):
        make(f"Coil_bolt_{i}", S, lambda bm, p=p: lathe(bm, p, (1, 0, 0), [(0, 0), (0, 0.0055), (0.006, 0.0055),
                                                                            (0.006, 0.003), (0.03, 0.003), (0.03, 0)], 12),
             steel, 3, COIL, "coil screw (3), Torx T30")
    make("Coil_bolt_3", S, lambda bm: lathe(bm, (cx, cy - 0.066, cz + 0.043), (0, 0, -1),
                                             [(0, 0), (0, 0.0055), (0.006, 0.0055), (0.006, 0.003), (0.03, 0.003), (0.03, 0)], 12),
         steel, 3, COIL, "third coil screw by the connector, Torx T30")
    make("Connector_coil", S, lambda bm: slab(bm, (cx, cy - 0.066, cz + 0.004), (0.026, 0.022, 0.030)), blk, 2, COIL,
         "coil connector at the timing end (1 in figure 3231)")
    w = bpy.data.objects.get("Harness_to_coil")
    if w and w.type == "CURVE":
        w.data.splines[0].points[-1].co = (*(w.matrix_world.inverted() @ Vector((cx, cy - 0.066, cz - 0.012))), 1)
        w["Photo_L4"] = "end reconnected to the coil connector at the rear; route estimated"
    for i, (y, yw) in enumerate(zip(ty, CYL), 1):
        base = Vector((cx, y, cz + 0.036))
        make(f"Coil_outlet_{i}", S, lambda bm, b=base: lathe(bm, b, (0, 0, 1), [(0, 0), (0, 0.0085), (0.018, 0.007), (0.018, 0)], 20),
             blk, 2, COIL, f"coil HT output to spark plug {i}; order of the outputs not verified, label before "
                           "pulling off")
        make(f"HT_boot_coil_{i}", S, lambda bm, b=base: lathe(bm, b + Vector((0, 0, .008)), (0, 0, 1),
                                                                  [(0, 0), (0, 0.0105), (0.020, 0.0095), (0.030, 0.0055), (0.030, 0)], 20),
             red, 2, COIL, f"terminal of lead {i} on the coil")
        pair = -0.050 if i <= 2 else -0.165
        yo = pair + (0.006 if i % 2 else -0.006)
        pts = [tuple(base + Vector((0, 0, 0.036))), (cx + 0.004, (y + yo) / 2, 0.792), (0.010, yo, 0.8005), (0.055, yo, 0.8005),
               (0.088, yo, 0.790), (0.112, yo * 0.6 + yw * 0.4, 0.735), (0.165, yw - 0.004, 0.7215), (0.205, yw, 0.7225),
               (0.22, yw, 0.712)]
        p = spline(pts, 8)
        o = c.tube(f"HT_lead_{i}", [tuple(q) for q in p], 0.0035, bpy.data.collections[S], red)
        c.tag(o, S, 3, f"{COIL}; photos/IMG_20261220_121242952.jpg (4 leads in two pairs over the intake manifold)",
              f"HT lead of cylinder {i}: from the coil at the rear up over the intake manifold, under the filter "
              f"cover into the spark plug well. Length in the model {length(p) * 1000:.0f} mm", KEEP.get(f"HT_lead_{i}", ""))
        o["Photo_L4"] = "new route per drawing 3231 and the photo"
        print(f"L4_Exhaust: HT lead {i} {length(p) * 1000:.0f} mm")
    make("Bracket_HT_lead", S, lambda bm: [slab(bm, (0.045, y, 0.7945), (0.010, 0.024, 0.009)) for y in (-0.050, -0.165)],
         M("LV_plastic_intake", (0.06, 0.06, 0.065)), 2, f"{COIL}; {INT}", "two clips for the pairs of leads on the "
                                                                       "intake manifold")


def inside():
    """Parts through which oil gets into the cylinder: piston rings and valve stem seals (generic shape, D4F size not found)."""
    src = "https://www.autohints.com/renault-d4f-11l-75hp-inline-4-cylinder-engine-2981 (rings and stem seals = oil consumption); generic size"
    steel, red = M("LV_steel", (0.60, 0.61, 0.63), 0.9, 0.35), M("LV_gufero", (0.10, 0.35, 0.18), 0, 0.6)
    for i in range(1, 5):
        p = bpy.data.objects.get(f"Piston_{i}")
        if not p:
            continue
        lo, hi = bbox(p)
        ctr = (lo + hi) / 2
        make(f"Ring_set_piston_{i}", "Engine",
             lambda bm: [lathe(bm, (ctr.x, ctr.y, hi.z - z), (0, 0, -1), [(0, 0.0315), (0, 0.0347), (h, 0.0347), (h, 0.0315), (0, 0.0315)], 56)
                         for z, h in ((0.005, 0.0012), (0.010, 0.0015), (0.015, 0.0025))],
             steel, 1, src, "two compression rings and below them an oil control ring, which scrapes oil off the "
                            "cylinder wall",
             "A gummed-up or worn oil control ring leaves oil on the wall, which burns. Compression may still be "
             "good, because the top two rings hold it.")
        for side in ("intake", "exhaust"):
            v = bpy.data.objects.get(f"Valves_{side}_{i}")
            if not v:
                continue
            lo, hi = bbox(v)
            x = (lo.x + hi.x) / 2
            make(f"Oil_seals_valve_{side}_{i}", "Engine",
                 lambda bm: [lathe(bm, (x, y, 0.612), (0, 0, 1), [(0, 0.0032), (0, 0.0065), (0.009, 0.0055), (0.009, 0.0032), (0, 0.0032)], 24)
                             for y in (lo.y + 0.0135, hi.y - 0.0135)],
                 red, 1, src, "rubber valve stem seals, stop oil running down the valve into the cylinder",
                 "Hardened stem seal: blue smoke after starting or after a long downhill run off the throttle; "
                 "compression good.")


def apply():
    remember()
    back()
    exhaust()
    intake()
    ignition()
    inside()
