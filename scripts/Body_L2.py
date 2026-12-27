"""Level 2: body, glass, lighting and interior of the Dacia Logan MCV II estate (K52), refined.

Systems built here: Body, Glass, Lighting, Interior (common.GROUPS["Body"]).
Object names are the same as in Body_L1.py so references and assemble.py keep working.

Run:  blender -b --factory-startup --python scripts/Body_L2.py
Out:  parts/Body_L2.blend, renders/Body_L2*.png

Sources (every value with its URL in reference/Body.csv):
- Dacia handbook Sandero/Logan/Logan MCV (NU 993-8, FR), "Dimensions (3/3)" p. 6.8, Logan MCV:
  front overhang 0.818, wheelbase 2.634, rear overhang 1.042, length 4.494, width with mirrors
  1.994, height 1.519 without roof bars / 1.550 with roof bars (empty), track 1.497 / 1.486;
  driving-position legend (LPG control between handbrake and gear lever, fuse flap, bonnet release).
- auto-data.net Logan II MCV 1.2 75hp: length 4492, width 1733, width with mirrors 1994,
  height 1550 (with rails), overhangs 813 / 1046, boot 573 l.
- klavkarr.com: OBD socket of the Logan 2 (2012-2016) at the bottom of the glove box,
  passenger side, behind a cover.
- wiperblades.co.uk: front wiper blades 560 mm (driver) and 510 mm (passenger);
  halfords.ie Bosch H840: rear blade 290 mm, listed for Logan MCV II [K8] 03.13->.
The body shape (beltline, door cuts, glass outlines, pillar positions, tailgate, lamps) has no
drawing: it is an estimate of the Logan MCV II silhouette from photos, fitted to those
dimensions, so those parts stay level 1 and say so.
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
HANDBOOK = "https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf"
SRC = "L1 estimate of the Logan MCV II (estate) shape from photos, fitted to the dimensions from the Dacia handbook (reference/Body.csv)"
SRC2 = f"L2 Dacia Sandero/Logan/Logan MCV handbook NU 993-8, Dimensions (3/3) p. 6.8, Logan MCV ({HANDBOOK}); see reference/Body.csv"
SRC_AD = "L2 https://www.auto-data.net/en/dacia-logan-ii-mcv-1.2-75hp-18335 (width 1733, with mirrors 1994)"
SRC_OBD = "L2 https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1 (bottom of the glove box, passenger side)"
SRC_LPG = f"L2 Dacia handbook NU 993-8, Poste de conduite: 26 Commande GPL between 25 Frein a main and 27 Levier ({HANDBOOK})"
SRC_WIPER = "L2 https://www.wiperblades.co.uk/collections/dacia-logan-2012-to-2015-windscreen-wiper-blades (560 / 510 mm)"
SRC_RWIPER = ("L2 https://www.halfords.ie/motoring/wiper-blades/bosch-h840-wiper-blade---single-238183.html "
              "(Bosch H840 290 mm, Logan MCV II [K8] 03.13-02.15 a 03.15->)")
SRC_ROOF = ("L2 Dacia handbook NU 993-8 p. 6.8, Logan MCV: height 1.519 without roof bars, 1.550 with bars ("
            f"{HANDBOOK})")
SIDES = ((1, "L"), (-1, "R"))   # L = +Y (driver's side, LHD), R = -Y

c.reset_scene()
GROUP = ("Body", "Glass", "Lighting", "Interior")
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}

# --- Main dimensions (handbook) -------------------------------------------------
FX = c.FRONT_OVERHANG                           # 0.818 (handbook p. 6.8)
RX = -(c.WHEELBASE + c.REAR_OVERHANG)           # rear end -3.676 (handbook rear overhang 1.042)
HW = c.WIDTH / 2                                # body half-width without mirrors (auto-data 1733)
MIRROR_HW = 1.994 / 2                           # half-width over mirrors (handbook)
ROOF_TOP = c.HEIGHT                             # 1.519 roof without bars (handbook)
RAIL_TOP = c.HEIGHT_RAILS                       # 1.550 over the roof bars (handbook)
WELL = (-3.20, 0.0)                             # spare-wheel well centre (INTERFACES.md)
REAR_AXLE = -c.WHEELBASE
ARCH_R = 0.375                  # wheel-arch cut radius round the 0.311 m tyre (estimate)
FIREWALL_X = -0.58              # INTERFACES.md
SHELL = 0.004                   # panel thickness for display (real steel ~0.7 mm)
FLOOR_BOT = 0.220               # floor pan underside (estimate); ground clearance 155 (auto-data) is to the exhaust


# --- Body surfaces --------------------------------------------------------------
def W(x, z):
    """Half-width of the lower body side at (x, z): 0.8665 at the shoulder (z 0.72), tucked
    in towards the sill; rounded in plan into the nose (front face line xf) and the tail (xr)."""
    w = HW - 0.30 * (z - 0.72) ** 2
    if x > FX - 0.24:
        w = min(w, HW * math.sqrt(max(0.0, (FX - x) / 0.24)))
    if x < RX + 0.20:
        w = min(w, HW * math.sqrt(max(0.0, (x - RX) / 0.20)))
    return w


def xf(y):
    """Plan line of the front face (bumper nose, headlamps): FX in the middle, 0.24 back at the corner."""
    return FX - 0.24 * min(1.0, abs(y) / HW) ** 2


def xr(y):
    """Plan line of the rear face."""
    return RX + 0.20 * min(1.0, abs(y) / HW) ** 2


def WG(x, z):
    """Half-width of the greenhouse surface above the beltline (tumblehome): 0.80 at z 0.98,
    0.60 at the roof; narrower at the A-pillar base and a little at the D-pillars (estate: the
    greenhouse runs full width to the tailgate)."""
    w = 0.80 - 0.42 * (z - 0.98)
    if x > -0.90:
        w -= 0.05 * min(1.0, (x + 0.90) / 0.25)
    if x < -3.20:
        w -= 0.03 * min(1.0, (-3.20 - x) / 0.25)
    return w


# Estate roof: peak 1.519 behind the windscreen, nearly flat, slight drop to the tailgate hinge.
ROOF_END = -3.46
ROOF = [(-1.48, 1.468), (-1.75, 1.505), (-2.05, ROOF_TOP), (-2.60, 1.516), (-3.10, 1.506), (-3.38, 1.492),
        (ROOF_END, 1.480)]


def interp(pts, x):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if x1 <= x <= x0:
            return z0 + (z1 - z0) * (x0 - x) / (x0 - x1)
    return pts[0][1] if x > pts[0][0] else pts[-1][1]


def roof_z(x, y=0.0):
    return interp(ROOF, x) - 0.035 * (y / 0.62) ** 2


# --- bmesh building blocks ---------------------------------------------------------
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
    add_plate(bm, [(x, y0, z) for x, z in pts_xz], y1 - y0, (0, 1, 0))


def add_box(bm, center, size, tilt_deg=0.0):
    m = (Matrix.Translation(center) @ Matrix.Rotation(math.radians(tilt_deg), 4, "Y")
         @ Matrix.Diagonal((*size, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_rod(bm, p0, p1, r, segments=16, r2=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    m = Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r,
                          radius2=r if r2 is None else r2, depth=d.length, matrix=m)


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


def add_grid(bm, outer, inner):
    """Closed thin shell from two matching grids of points (outer skin, inner skin)."""
    nu, nv = len(outer) - 1, len(outer[0]) - 1
    o = [[bm.verts.new(p) for p in row] for row in outer]
    n = [[bm.verts.new(p) for p in row] for row in inner]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((o[i][j], o[i + 1][j], o[i + 1][j + 1], o[i][j + 1]))
            bm.faces.new((n[i][j + 1], n[i + 1][j + 1], n[i + 1][j], n[i][j]))
    for i in range(nu):
        for j in (0, nv):
            bm.faces.new((o[i][j], n[i][j], n[i + 1][j], o[i + 1][j]))
    for j in range(nv):
        for i in (0, nu):
            bm.faces.new((o[i][j], o[i][j + 1], n[i][j + 1], n[i][j]))


def sheet(bm, f, nu, nv, off):
    """Surface f(u, v) -> Vector, u, v in 0..1, thickened by the constant vector off."""
    outer = [[f(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
    add_grid(bm, outer, [[p + Vector(off) for p in row] for row in outer])


def side_patch(bm, x0, x1, z0, z1, s, wf, out=0.0, t=SHELL, nu=50, nv=24):
    """Rectangle x0..x1 x z0..z1 (side view) lying on y = s * (wf(x, z) + out); trimmed later."""
    outer, inner = [], []
    for i in range(nu + 1):
        x = x0 + (x1 - x0) * i / nu
        o_row, i_row = [], []
        for j in range(nv + 1):
            z = z0 + (z1 - z0) * j / nv
            y = s * (wf(x, z) + out)
            o_row.append(Vector((x, y, z)))
            i_row.append(Vector((x, y - s * t, z)))
        outer.append(o_row)
        inner.append(i_row)
    add_grid(bm, outer, inner)


def resample(poly, n):
    pts = [Vector(p) for p in poly]
    seg = [(b - a).length for a, b in zip(pts, pts[1:])]
    total = sum(seg)
    out = []
    for k in range(n):
        d = total * k / (n - 1)
        for a, b, s in zip(pts, pts[1:], seg):
            if d <= s or b is pts[-1]:
                out.append(a.lerp(b, min(1.0, d / s) if s else 0.0))
                break
            d -= s
    return out


BODY_CENTRE = ((FX + RX) / 2, 0.0)


def plan_band(bm, plan, z0, z1, t, bulge=lambda z: 0.0, nu=40, nv=8):
    """Band along a plan polyline (x, y) spanning z0..z1, pushed out (away from the car centre)
    by bulge(z); t = thickness inwards."""
    P = resample(plan, nu + 1)
    normals = []
    for i in range(nu + 1):
        a, b = P[max(0, i - 1)], P[min(nu, i + 1)]
        tng = (b - a).normalized()
        nrm = Vector((tng.y, -tng.x))
        if nrm.dot(P[i] - Vector(BODY_CENTRE)) < 0:     # always point away from the car centre
            nrm = -nrm
        normals.append(nrm)
    outer, inner = [], []
    for i in range(nu + 1):
        o_row, i_row = [], []
        for j in range(nv + 1):
            z = z0 + (z1 - z0) * j / nv
            q = P[i] + normals[i] * bulge(z)
            o_row.append(Vector((q.x, q.y, z)))
            i_row.append(Vector((q.x - normals[i].x * t, q.y - normals[i].y * t, z)))
        outer.append(o_row)
        inner.append(i_row)
    add_grid(bm, outer, inner)


def make(name, bm, system, note="", faults="", source=SRC, level=1):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mats[system])
    c.tag(obj, system, level, source, note, faults)
    return obj


def part(name, system, builder, note="", faults="", source=SRC, level=1):
    bm = bmesh.new()
    builder(bm)
    return make(name, bm, system, note, faults, source, level)


def bool_with(obj, builder, op="DIFFERENCE"):
    bm = bmesh.new()
    builder(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("_rust")
    bm.to_mesh(me)
    bm.free()
    tool = bpy.data.objects.new("_rust", me)
    cols["Body"].objects.link(tool)
    mod = obj.modifiers.new("Bool", "BOOLEAN")
    mod.object = tool
    mod.operation = op
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool)
    bpy.data.meshes.remove(me)


def trim(obj, outline_xz, s):
    """Keep only the part of obj inside the side-view outline (extruded across one side)."""
    bool_with(obj, lambda bm: add_prism(bm, outline_xz, *sorted((s * 0.10, s * 1.20))), "INTERSECT")


def cut_arch(obj, x, r=ARCH_R):
    bool_with(obj, lambda bm: add_rod(bm, (x, -1.3, c.WHEEL_RADIUS), (x, 1.3, c.WHEEL_RADIUS), r, 64))


def skin(name, system, outline, s, wf, out=0.0, t=SHELL, note="", faults="", source=SRC, level=1):
    """Panel on a body surface, cut to a side-view outline."""
    xs, zs = [p[0] for p in outline], [p[1] for p in outline]
    obj = part(name, system, lambda bm: side_patch(bm, min(xs) - 0.01, max(xs) + 0.01, min(zs) - 0.01,
                                                     max(zs) + 0.01, s, wf, out, t),
               note, faults, source, level)
    trim(obj, outline, s)
    return obj


def tilted_box(name, system, center, size, tilt_deg, note="", faults="", bevel=0.0, source=SRC, level=1):
    obj = c.box(name, (0, 0, 0), size, cols[system], mats[system], bevel=bevel)
    obj.location = center
    obj.rotation_euler = (0, math.radians(tilt_deg), 0)
    c.tag(obj, system, level, source, note, faults)
    return obj


WATER = ("How water gets to the electrics: blocked drains of the scuttle channel under the windscreen (water "
         "overflows into the heater intake and onto the fuses and connectors under the dashboard), leaking "
         "windscreen bonding, door seals and torn membrane under the door trim (water on the carpet, harnesses "
         "and connectors under it).")

# =============================================================================
# BODY - skeleton (floor, tunnel, firewall, plenum, side members, towers)
# =============================================================================
FLOOR_TOP = FLOOR_BOT + 0.02
STEP_X = -1.80          # heel kick under the rear seat; petrol tank (Powertrain_L1, X -1.82..-2.38) behind it
RAISED = 0.445          # underside of the raised floor over the tank and the axle
TUN_HW, TUN_TOP = 0.15, 0.40

part("Floor_front", "Body",
     lambda bm: [add_box(bm, ((-0.80 + STEP_X) / 2, s * (TUN_HW + 0.80) / 2, FLOOR_BOT + 0.01),
                         (-0.80 - STEP_X, 0.80 - TUN_HW, 0.02)) for s in (1, -1)],
     f"front floor from the foot of the bulkhead (X -0.80) to the step under the rear bench (X {STEP_X}); "
     "underside Z 0.22 (estimate; the 155 mm ground clearance per auto-data is measured to the lowest point, i.e. "
     "to the exhaust); cut-out for the tunnel in the middle",
     "Rust under the carpets at the sills and around the rubber plugs; wet carpet = a leak. " + WATER)


def rear_floor(bm):
    add_box(bm, (STEP_X - 0.008, 0, (FLOOR_TOP + RAISED + 0.02) / 2), (0.016, 1.58, RAISED + 0.02 - FLOOR_TOP))
    # full width in front of the rear wheels, narrower between them (tyres Chassis_L2 Y +-0.646 from X -2.323)
    add_box(bm, ((STEP_X - 2.30) / 2, 0, RAISED + 0.01), (STEP_X + 2.30, 1.58, 0.02))
    add_box(bm, (-2.50, 0, RAISED + 0.01), (0.40, 2 * 0.625, 0.02))



RF = part("Floor_rear", "Body", rear_floor,
     f"step X {STEP_X} and raised floor under the rear bench (underside Z {RAISED}) above the fuel tank "
     "(Powertrain) and above the rear axle, narrowed between the wheels to Y +-0.625, domes above the rear "
     "springs (upper spring seats from Chassis_L2); space for the tank under it X -1.80..-2.45 (in front of the "
     "spring domes)",
     "Rust around the tank mountings and handbrake cable grommets.")
# spring pockets hollow, holes for the rear shock top mounts (Chassis_L2 Damper_rear, X -2.694, Y +-0.5875)
SHOCK_HOLES = lambda bm: [add_rod(bm, (-2.694, s * 0.5875, 0.40), (-2.694, s * 0.5875, 0.62), 0.045, 16) for s in (1, -1)]  # noqa: E731
bool_with(RF, lambda bm: [add_rod(bm, (-2.585, s * 0.50, RAISED - 0.02), (-2.585, s * 0.50, 0.585), 0.07, 24)
                          for s in (1, -1)])
bool_with(RF, SHOCK_HOLES)


def merge_into(target, obj):
    """Append obj's mesh to target and delete obj."""
    bm = bmesh.new()
    bm.from_mesh(target.data)
    bm.from_mesh(obj.data)
    bm.to_mesh(target.data)
    bm.free()
    me = obj.data
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(me)


for s in (1, -1):   # pockets over the rear spring tops (Chassis_L2 Upper_seat_spring_rear, top Z 0.575)
    dome = part("_dome", "Body", lambda bm, s=s: add_rod(bm, (-2.585, s * 0.50, RAISED), (-2.585, s * 0.50, 0.60), 0.08, 24))
    bool_with(dome, lambda bm, s=s: add_rod(bm, (-2.585, s * 0.50, RAISED - 0.02), (-2.585, s * 0.50, 0.585), 0.07, 24))
    merge_into(RF, dome)


def boot_floor(bm):
    # flat load floor from the rear seat to the rear panel; between the inner wheel arches Y +-0.62,
    # behind them (X < -3.04) full width to the D-pillars; opening for the spare-wheel well
    plan = [(-2.70, 0.62), (-2.70, -0.62), (-3.04, -0.62), (-3.08, -0.80)] + [
        (xr(y) + 0.06, y) for y in (-0.80, -0.60, -0.40, -0.20, 0.0, 0.20, 0.40, 0.60, 0.80)] + [
        (-3.08, 0.80), (-3.04, 0.62)]
    add_plate(bm, [(x, y, 0.50) for x, y in plan], 0.015, (0, 0, 1))


bf = part("Floor_boot", "Body", boot_floor,
          "estate luggage compartment floor Z 0.50 from the rear bench (X -2.70) to the rear end panel (X "
          "~-3.62), between the wheel arches Y +-0.62, full width behind them; spare-wheel well opening; loading "
          "edge under the tailgate; boot volume 573 l (Top Gear, auto-data), shape estimated",
          "Rust in the corners behind the bumper and under the tailgate seal; wet carpet in the boot = leak "
          "through the tailgate seal or rear lamps.")
bool_with(bf, lambda bm: add_rod(bm, (WELL[0], 0, 0.45), (WELL[0], 0, 0.56), 0.36, 48))
bool_with(bf, SHOCK_HOLES)


def well(bm):
    add_rod(bm, (WELL[0], 0, 0.215), (WELL[0], 0, 0.23), 0.33, 48)          # dno
    add_rod(bm, (WELL[0], 0, 0.215), (WELL[0], 0, 0.515), 0.36, 48, 0.36)   # wall (cut-out cavity)


wl = part("Well_spare_wheel", "Body", well,
          "spare-wheel well in the middle of the boot floor, centre (-3.20, 0) (INTERFACES.md, MCV: 0.15 m "
          "further than the saloon), inner diameter 0.71 m, bottom Z 0.215..0.23 for a 185/65 R15 wheel (diameter "
          "0.62 m); on the LPG version the toroidal LPG tank lies in it instead of the spare (Powertrain, centre "
          "-3.20/0/0.36); in place of the spare there is a tyre repair kit. Dimension estimated from the tyre "
          "size.",
          "Water in the well (leaking tailgate seal, rear lamps, fallen-out rubber plug) – rusting bottom and "
          "corrosion of the multivalve and the level sensor connector on the LPG tank; after rain lift the boot "
          "floor and check that the well is dry.")
bool_with(wl, lambda bm: add_rod(bm, (WELL[0], 0, 0.23), (WELL[0], 0, 0.55), 0.355, 48))


def tunnel(bm):
    for s in (1, -1):
        add_box(bm, ((-0.80 + STEP_X) / 2, s * (TUN_HW + 0.0075), (FLOOR_BOT + TUN_TOP) / 2),
                (-0.80 - STEP_X, 0.015, TUN_TOP - FLOOR_BOT))
    add_box(bm, ((-0.80 + STEP_X) / 2, 0, TUN_TOP + 0.0075), (-0.80 - STEP_X, 2 * TUN_HW + 0.03, 0.015))


part("Tunnel", "Body", tunnel,
     "centre tunnel (inverted U, inside Y +-0.15, roof Z 0.40) for the exhaust and gearchange cables",
     "Rust and burn-through above the catalytic converter; a loose heat shield rattles.")


def firewall(bm):
    # vertical part, front face X -0.58 (interface), from the toe board up to the plenum
    add_plate(bm, [(FIREWALL_X, 0.74, 0.52), (FIREWALL_X, -0.74, 0.52), (FIREWALL_X, -0.74, 0.92),
                   (FIREWALL_X, 0.74, 0.92)], 0.015, (-1, 0, 0))
    # toe board sloping back to the floor at X -0.80
    add_plate(bm, [(FIREWALL_X - 0.015, 0.74, 0.52), (-0.80, 0.74, FLOOR_TOP), (-0.80, TUN_HW, FLOOR_TOP),
                   (-0.69, TUN_HW, TUN_TOP), (-0.69, -TUN_HW, TUN_TOP), (-0.80, -TUN_HW, FLOOR_TOP),
                   (-0.80, -0.74, FLOOR_TOP), (FIREWALL_X - 0.015, -0.74, 0.52)], 0.015, (-1, 0, -1))


fw = part("Wall_engine_bay", "Body", firewall,
          "engine/cabin bulkhead: vertical part with front face X -0.58 (INTERFACES.md) Z 0.52..0.92, sloping "
          "floor part to the floor X -0.80; opening for the steering column and the harness grommet",
          "Leaking grommet of the main harness or clutch cable: water and noise in the cabin by the pedals. " + WATER)
COL_PASS = Vector((FIREWALL_X - 0.01, 0.32, 0.53))   # Chassis_L2 Universal_joint_steering_upper
bool_with(fw, lambda bm: add_rod(bm, COL_PASS + Vector((0.05, 0, 0)), COL_PASS - Vector((0.05, 0, 0)), 0.04, 24))


def plenum(bm):
    # water channel: floor sloping to both ends, rear wall up to the windscreen base, front lip
    add_plate(bm, [(FIREWALL_X, 0.74, 0.90), (FIREWALL_X, -0.74, 0.90), (-0.70, -0.74, 0.90),
                   (-0.70, 0.74, 0.90)], 0.012, (0, 0, -1))
    add_plate(bm, [(-0.70, 0.74, 0.90), (-0.70, -0.74, 0.90), (-0.70, -0.74, 1.00), (-0.70, 0.74, 1.00)],
              0.012, (-1, 0, 0))
    add_plate(bm, [(FIREWALL_X, 0.74, 0.90), (FIREWALL_X, -0.74, 0.90), (FIREWALL_X, -0.74, 0.95),
                   (FIREWALL_X, 0.74, 0.95)], 0.012, (1, 0, 0))
    for s in (1, -1):   # drain spouts at the ends, into the wheel-arch area behind the strut towers
        add_rod(bm, (-0.64, s * 0.74, 0.90), (-0.60, s * 0.78, 0.82), 0.015, 12)


part("Scuttle_water_channel", "Body", plenum,
     "scuttle channel between the bulkhead and the bottom of the windscreen X -0.58..-0.70, bottom Z 0.90; water "
     "from the windscreen runs to the ends and the drains (rubber flaps) out behind the front wheels; in the "
     "middle the heater air intake (pollen filter). Shape estimated.",
     "PRIME SUSPECT FOR WATER LEAKS: leaves block the drains, the channel fills and water overflows through the "
     "heater intake into the cabin (wet carpet on the passenger side) or onto the harnesses and connectors at the "
     "bulkhead – the engine plays up after rain. Clean the channel under the plastic grille and check the drains "
     "are clear; check the grille seal.")
part("Grille_scuttle", "Body",
     lambda bm: add_plate(bm, [(FIREWALL_X + 0.03, 0.72, 0.965), (FIREWALL_X + 0.03, -0.72, 0.965),
                               (-0.72, -0.72, 1.005), (-0.72, 0.72, 1.005)], 0.008),
     "plastic grille (cover) of the scuttle channel under the windscreen with the wiper arm; estimate",
     "Cracked grille or unstuck seal to the glass – leaves fall into the channel, water runs past the drains.")

for s, sd in SIDES:
    part(f"Side_member_front_{sd}", "Body",
         lambda bm, s=s: (add_box(bm, (0.15, s * 0.515, 0.44), (1.00, 0.09, 0.10)),
                          add_prism(bm, [(-0.35, 0.49), (-0.80, FLOOR_TOP + 0.06), (-1.30, FLOOR_TOP + 0.06),
                                         (-1.30, FLOOR_BOT - 0.04), (-0.80, FLOOR_BOT - 0.04), (-0.35, 0.39)],
                                    *sorted((s * 0.47, s * 0.56)))),
         "front longitudinal member Y 0.47..0.56, Z 0.39..0.49 from the front panel above the driveshaft and "
         "track rod, behind the wheel drops under the floor (carries the subframe, bumper, engine mounting); "
         "estimate",
         "Rust and deformation after an impact; check at the front crossmember and at the jacking point.")
    # strut tower: cup over the strut top mount of Chassis_L2 (Upper_mount: centre (0, +-0.561), top Z 0.877)
    tw = part(f"Tower_damper_front_{sd}", "Body",
              lambda bm, s=s: add_rod(bm, (0.0, s * 0.561, 0.66), (0.0, s * 0.561, 0.885), 0.115, 32),
              "front damper turret (cup in the inner wing), top plate Z 0.877..0.885 on the strut top mount from "
              "Chassis_L2, hole for the piston rod; cup diameter estimated",
              "Rust around the top mount bolts (water from the scuttle channel runs down the turret), cracks.")
    bool_with(tw, lambda bm, s=s: add_rod(bm, (0.0, s * 0.561, 0.65), (0.0, s * 0.561, 0.877), 0.109, 32))
    bool_with(tw, lambda bm, s=s: add_rod(bm, (0.0, s * 0.561, 0.87), (0.0, s * 0.561, 0.90), 0.025, 16))
    iw = part(f"Inner_wing_{sd}", "Body",
              lambda bm, s=s: add_prism(bm, [(0.60, 0.42), (0.60, 0.80), (FIREWALL_X, 0.90), (FIREWALL_X, 0.42),
                                             (-0.40, 0.42), (-0.40, 0.68), (0.40, 0.68), (0.40, 0.42)],
                                        *sorted((s * 0.665, s * 0.68))),
              "inner wing (engine bay side wall) Y 0.665..0.68 from the front panel to the bulkhead, top edge "
              "under the bonnet, cut-out above the wheel; estimate",
              "Rust on the top edge and at the turret; the headlamp harnesses run here – corroded connectors.")
    bool_with(iw, lambda bm, s=s: add_rod(bm, (0.0, s * 0.62, 0.68), (0.0, s * 0.72, 0.68), 0.10, 24))
    part(f"Sill_{sd}", "Body",
         lambda bm, s=s: add_prism(bm, [(-0.36, 0.20), (-2.25, 0.20), (-2.25, 0.31), (-0.36, 0.31)],
                                   *sorted((s * 0.70, s * W(-1.3, 0.25)))),
         "sill (closed section) under the doors Z 0.20..0.31 between the wheel arches; estimate",
         "Sill rust from inside (blocked door and sill drains), holes at the jacking points; check from below.")
    part(f"Wheel_arch_rear_inner_{sd}", "Body",
         lambda bm, s=s: (add_box(bm, (REAR_AXLE, s * 0.632, 0.58), (0.78, 0.014, 0.27)),
                          add_box(bm, (REAR_AXLE, s * 0.735, 0.705), (0.78, 0.22, 0.02))),
         "inner rear wheel arch (wall Y 0.625..0.64 between tyre and damper from Chassis_L2, roof Z 0.70 above "
         "the wheel); damper top mount next to it; estimate",
         "Rust at the joint of the inner and outer wheel arch; water then runs into the boot and the spare-wheel "
         "well.")


def front_panel(bm):
    add_box(bm, (0.665, 0, 0.775), (0.06, 1.00, 0.05))                 # upper crossmember (lock)
    add_box(bm, (0.665, 0, 0.255), (0.06, 1.00, 0.05))                 # lower crossmember under the radiator
    for s in (1, -1):
        add_box(bm, (0.665, s * 0.31, 0.53), (0.06, 0.05, 0.50))        # side posts beside the radiator
        add_box(bm, (0.60, s * 0.56, 0.72), (0.12, 0.20, 0.03))         # headlamp bracket


part("Front_panel", "Body", front_panel,
     "front panel (radiator frame) X ~0.665: upper crossmember with the bonnet lock, lower crossmember, side "
     "posts on the longitudinal members, headlamp brackets; radiator (Powertrain) behind it; estimate",
     "Rust or cracked mountings after an impact; bent front panel = leaking bonnet seal.")
part("Lock_bonnet", "Body",
     lambda bm: (add_box(bm, (0.665, 0.0, 0.815), (0.07, 0.10, 0.04)), add_rod(bm, (0.70, 0, 0.82), (0.70, 0, 0.86), 0.008)),
     "bonnet lock in the middle of the upper front crossmember, cable from the lever on the left by the driver's "
     "feet (handbook: bonnet release control on the dashboard, left)",
     "Rusty lock or stretched cable – the bonnet cannot be opened; lubricate the lock and safety catch.")

# =============================================================================
# BODY - outer skin
# =============================================================================
BELT = [(-0.70, 0.975), (-1.72, 0.995), (-2.50, 1.02), (-3.30, 1.06), (RX + 0.15, 1.075)]


def belt_z(x):
    return interp(BELT, x)


BONNET_FRONT = (0.715, 0.835)        # (x, z) of the bonnet front edge in the middle, estimate
BONNET_REAR = (-0.575, 0.985)


def bonnet_pt(u, v):
    """u 0 = front edge .. 1 = rear edge, v 0..1 across."""
    y = (2 * v - 1) * 0.76
    x0 = BONNET_FRONT[0] - 0.12 * (y / 0.76) ** 2
    x = x0 + (BONNET_REAR[0] - x0) * u
    z = BONNET_FRONT[1] + (BONNET_REAR[1] - BONNET_FRONT[1]) * u - 0.03 * (y / 0.76) ** 2 + 0.025 * math.sin(math.pi * u)
    return Vector((x, y, z))


part("Bonnet", "Body", lambda bm: sheet(bm, bonnet_pt, 30, 16, (0, 0, -0.012)),
     "bonnet curved along and across, front edge X 0.715 / Z 0.835, rear edge at the scuttle channel X -0.575 / Z "
     "0.985, width 1.52 m; estimate",
     "Stretched cable or rusty lock (will not open), rust on the front edge from stone chips; leaking bonnet seal "
     "at the channel = water on the turrets and connectors at the rear of the engine bay.")

WING = [(-0.70, 0.31), (-0.70, 0.975), (-0.575, 0.985), (0.30, 0.90), (0.56, 0.845), (0.59, 0.66),
        (0.56, 0.40), (0.45, 0.31)]
DOOR_F = [(-0.705, 0.30), (-1.715, 0.30), (-1.715, 0.995), (-0.705, 0.975)]
DOOR_R = [(-1.725, 0.30), (-2.30, 0.30), (-2.50, 0.62), (-2.50, 1.02), (-1.725, 0.995)]
# estate rear quarter: from the rear door along the rising beltline to the vertical lamp (X ~-3.50),
# down the lamp's front edge to the bumper top (Z 0.64)
LAMP_FX = -3.50
QUARTER = [(-2.30, 0.30), (-2.505, 0.62), (-2.505, 1.02), (-3.30, 1.06), (LAMP_FX, 1.07), (LAMP_FX, 0.64),
           (-3.10, 0.64), (-3.02, 0.40), (-3.02, 0.30)]
FRAME_F = [(-0.80, 0.995), (-1.40, 1.432), (-1.705, 1.44), (-1.705, 0.995)]
FRAME_R = [(-1.735, 1.00), (-1.735, 1.45), (-2.475, 1.455), (-2.49, 1.03)]

for s, sd in SIDES:
    w = skin(f"Wing_front_{sd}", "Body", WING, s, W,
             note="front wing (bolted): from the headlamp and bumper to the front door gap X -0.705, up to the "
                  "bonnet edge; wheel arch r 0.375; shape estimated, width 1733 (auto-data)",
             faults="Rust on the wheel arch edge and in the lower corner behind the wheel (mud and salt); behind "
                     "the wing the scuttle channel drain – blocked = water stands at the sill.")
    cut_arch(w, 0.0)
    part(f"Lip_wing_{sd}", "Body",
         lambda bm, s=s: sheet(bm, lambda u, v: Vector((
             0.56 + (-0.575 - 0.56) * u, s * (W(0.56 + (-0.575 - 0.56) * u, 0.86) * (1 - v) + 0.755 * v),
             interp([(0.56, 0.845), (0.30, 0.90), (-0.575, 0.985)], 0.56 + (-0.575 - 0.56) * u))), 20, 2,
             (0, 0, -SHELL)),
         "upper wing flange from the side to the bonnet gap (Y 0.755); estimate")
    q = skin(f"Side_panel_rear_{sd}", "Body", QUARTER, s, W,
             note="estate rear quarter panel (welded) from the rear door under the rear side window to the "
                  "vertical rear lamp (X -3.50), down to the rear bumper; wheel arch r 0.375; shape estimated "
                  "from photos",
             faults="Rust of the rear wheel arch and at the joint with the sill; water runs through the "
                     "rusted-through seam into the boot and into the LPG tank well.")
    cut_arch(q, REAR_AXLE)
    d = skin(f"Door_front_{sd}", "Body", DOOR_F, s, W,
             note="front door: outer panel below the waistline Z 0.975..0.995, gaps X -0.705 / -1.715, bottom Z "
                  "0.30; window frame (the Logan II has framed doors); shape estimated, width 1733 (auto-data)",
             faults="Door seals and a torn membrane under the trim let water onto the carpet (connectors under "
                     "it); blocked drains in the bottom edge = rust from inside; sticking lock or window winder; "
                     "broken wires in the grommet between A-pillar and door (windows, mirrors, lock).",
             source=SRC_AD, level=2)
    d2 = skin(f"Door_rear_{sd}", "Body", DOOR_R, s, W,
              note="estate rear door: panel below the waistline with a cut-out for the wheel arch, window frame "
                   "with a vertical rear edge up to the roof (MCV: window longer and taller than on the saloon, "
                   "no slanted C-pillar); shape estimated",
              faults="Leaking seal and membrane – water on the rear carpet; rust of the bottom edge; child lock, "
                      "lock.")
    cut_arch(d2, REAR_AXLE, ARCH_R + 0.01)


def window_frame(bm, s, outline, w=0.035):
    """Door window frame: bars along the window outline on the greenhouse surface."""
    for (x0, z0), (x1, z1) in zip(outline, outline[1:]):
        for k in range(4):
            a = Vector((x0, 0, z0)).lerp(Vector((x1, 0, z1)), k / 4)
            b = Vector((x0, 0, z0)).lerp(Vector((x1, 0, z1)), (k + 1) / 4)
            pa = Vector((a.x, s * (WG(a.x, a.z) + 0.006), a.z))
            pb = Vector((b.x, s * (WG(b.x, b.z) + 0.006), b.z))
            n = Vector((0, s, 0))
            sd_ = n.cross(pb - pa).normalized() * (w / 2)
            add_plate(bm, (pa - sd_, pb - sd_, pb + sd_, pa + sd_), 0.012, n)


# door window frames go into the door objects (join by building a frame object and merging)
for s, sd in SIDES:
    for which, outline in (("front", FRAME_F), ("rear", FRAME_R)):
        door = bpy.data.objects[f"Door_{which}_{sd}"]
        bm = bmesh.new()
        bm.from_mesh(door.data)
        window_frame(bm, s, outline)
        # window sill flange from the body side (W) in to the glass (WG) along the beltline
        x0, x1 = outline[0][0], outline[-1][0]
        sheet(bm, lambda u, v, x0=x0, x1=x1, s=s: Vector((
            x0 + (x1 - x0) * u, s * (W(x0 + (x1 - x0) * u, belt_z(x0 + (x1 - x0) * u)) * (1 - v)
                                     + (WG(x0 + (x1 - x0) * u, 0.98) + 0.004) * v),
            belt_z(x0 + (x1 - x0) * u))), 16, 2, (0, 0, -SHELL))
        bm.to_mesh(door.data)
        bm.free()

# --- Greenhouse: roof, pillars, roof rails ----------------------------------------------
part("Roof", "Body",
     lambda bm: sheet(bm, lambda u, v: Vector((-1.48 + (ROOF_END + 1.48) * u, (2 * v - 1) * 0.585,
                                               roof_z(-1.48 + (ROOF_END + 1.48) * u, (2 * v - 1) * 0.585))),
                      40, 14, (0, 0, -0.008)),
     "estate roof curved along and across; highest point Z 1.519 (handbook: height without roof bars) at X -2.05, "
     "from there almost straight with a slight drop to the tailgate hinges X -3.46 / Z 1.48; front edge X -1.48 "
     "above the windscreen; shape estimated",
     "Leaking aerial, gutter trim or roof bar bolts – water on the headlining, down the pillars to the fuses and "
     "connectors and into the boot.",
     SRC_ROOF, 2)

A_PIL = [(-0.66, 0.975), (-1.46, 1.468), (-1.42, 1.440), (-0.80, 0.995)]
B_PIL = [(-1.705, 0.995), (-1.705, 1.46), (-1.735, 1.46), (-1.735, 1.00)]
C_PIL = [(-2.49, 1.03), (-2.475, 1.458), (-2.60, 1.462), (-2.60, 1.035)]
QWIN = [(-2.62, 1.04), (-3.28, 1.062), (-3.36, 1.435), (-2.62, 1.448)]   # rear quarter (side) window
D_PIL = [(-3.28, 1.060), (LAMP_FX - 0.01, 1.072), (-3.445, 1.44), (-3.36, 1.445)]
RAIL = [(-1.40, 1.44), (-1.46, 1.468), (ROOF_END + 0.02, 1.468), (-3.40, 1.445), (-1.705, 1.44)]
for s, sd in SIDES:
    skin(f"Pillar_A_{sd}", "Body", A_PIL, s, WG, t=0.02,
         note="A-pillar along the side edge of the windscreen; estimate",
         faults="Rust at the pillar foot under the windscreen seal; the door harness passes through a grommet "
                 "between pillar and door – kinked wires.")
    skin(f"Pillar_B_{sd}", "Body", B_PIL, s, WG, t=0.03,
         note="B-pillar between the doors (front door lock, rear door hinges); estimate", faults="Rust around the hinges.")
    skin(f"Pillar_C_{sd}", "Body", C_PIL, s, WG, t=0.02,
         note="estate C-pillar: narrow pillar behind the rear door (rear door lock) in front of the rear side "
              "window; estimate from photos",
         faults="Rust under the door and side window seals.")
    skin(f"Pillar_D_{sd}", "Body", D_PIL, s, WG, t=0.02,
         note="estate D-pillar between the rear side window and the tailgate; vertical rear lamp below it; "
              "tailgate gas strut on it inside; estimate from photos",
         faults="Rust under the side window and tailgate seals; water runs down the pillar cavity to the rear "
                 "lamp sockets and into the boot.")
    skin(f"Frame_roof_{sd}", "Body", RAIL, s, WG, t=0.03,
         note="roof gutter frame from the A-pillar to the tailgate hinges; estimate",
         faults="Leaking weld under the trim or at the roof bar mountings – water on the headlining and into the "
                 "pillars.")

# Roof bars (longitudinal): tube on two feet, top Z 1.550 = handbook height "with roof bars".
RAIL_Y, RAIL_R = 0.50, 0.015
for s, sd in SIDES:
    y = s * RAIL_Y
    pts = [(-1.62, y, roof_z(-1.62, y) + 0.004), (-1.74, y, RAIL_TOP - RAIL_R), (-3.24, y, RAIL_TOP - RAIL_R),
           (-3.38, y, roof_z(-3.38, y) + 0.004)]
    rr = c.tube(f"Roof_carrier_{sd}", pts, RAIL_R, cols["Body"], mats["Body"], smooth=False)
    c.tag(rr, "Body", 2, SRC_ROOF,
          "longitudinal roof bar (rail) on two feet, top edge Z 1.550 (handbook: height with roof bars); the "
          "modelled car has them; position Y +-0.50 and feet estimated",
          "Loose foot bolts or cracked seal under the foot – water on the headlining (wet roof lining at the rear "
          "pillars); whistling in the wind.")

# --- Tailgate (fifth door), rear panel, bumpers, grille, mirrors, fuel flap --------------------
GATE_BOT, GATE_TOP = 0.64, 1.465     # tailgate closes onto the bumper top (load sill) and hangs on the roof
GLASS_BOT, GLASS_TOP = 1.085, 1.425
PLATE = (0.28, 0.705, 0.865)         # number-plate recess half-width, bottom, top (EU plate 520 x 110 mm)


def gate_x(y, z):
    """Outer surface of the tailgate: upright below Z 0.90, leaning forward above it to the roof hinge
    (X -3.46 at Z 1.465); plan curvature of the rear face, flattened towards the roof."""
    t = min(1.0, max(0.0, (z - 0.90) / (GATE_TOP - 0.90)))
    return RX + 0.045 + 0.17 * t ** 1.4 + (1 - 0.7 * t) * 0.20 * min(1.0, abs(y) / HW) ** 2


def gate_hw(z):
    """Tailgate half-width: 0.645 between the vertical lamps, 0.565 at the roof."""
    return 0.645 - 0.08 * min(1.0, max(0.0, (z - 1.0) / (GATE_TOP - 1.0)))


def gate_patch(bm, z0, z1, y0f, y1f, nu=8, nv=16):
    """Piece of the tailgate skin between heights z0..z1 and y0f(z)..y1f(z), thickened inwards (+X)."""
    sheet(bm, lambda u, v: Vector((gate_x(y0f(z0 + (z1 - z0) * u) + (y1f(z0 + (z1 - z0) * u)
                                                                       - y0f(z0 + (z1 - z0) * u)) * v,
                                          z0 + (z1 - z0) * u),
                                   y0f(z0 + (z1 - z0) * u) + (y1f(z0 + (z1 - z0) * u) - y0f(z0 + (z1 - z0) * u)) * v,
                                   z0 + (z1 - z0) * u)), nu, nv, (SHELL, 0, 0))


GLASS_HW = 0.55


def tailgate(bm):
    gate_patch(bm, GATE_BOT, GLASS_BOT, lambda z: -gate_hw(z), gate_hw, 10, 24)          # lower panel
    gate_patch(bm, GLASS_TOP, GATE_TOP, lambda z: -gate_hw(z), gate_hw, 2, 24)           # top rail
    for s in (1, -1):                                                                    # glass side frames
        gate_patch(bm, GLASS_BOT, GLASS_TOP, lambda z, s=s: s * GLASS_HW, lambda z, s=s: s * gate_hw(z), 8, 2)
    # roof spoiler over the glass carrying the third brake light
    zs = GATE_TOP - 0.01
    add_plate(bm, [(gate_x(0, zs) + 0.01, 0.56, zs), (gate_x(0, zs) + 0.01, -0.56, zs),
                   (gate_x(0, zs) - 0.07, -0.54, zs - 0.02), (gate_x(0, zs) - 0.07, 0.54, zs - 0.02)],
              0.012, (0, 0, 1))


def plate_recess(bm, depth=0.03):
    """Number-plate recess: back wall 30 mm inside the tailgate skin plus its four side walls."""
    hw, zb, zt = PLATE
    sheet(bm, lambda u, v: Vector((gate_x((2 * v - 1) * hw, zb + (zt - zb) * u) + depth, (2 * v - 1) * hw,
                                   zb + (zt - zb) * u)), 2, 12, (SHELL, 0, 0))
    for z in (zb, zt):
        sheet(bm, lambda u, v, z=z: Vector((gate_x((2 * u - 1) * hw, z) + depth * v, (2 * u - 1) * hw, z)),
              12, 1, (0, 0, SHELL))
    for y in (hw, -hw):
        sheet(bm, lambda u, v, y=y: Vector((gate_x(y, zb + (zt - zb) * u) + depth * v, y, zb + (zt - zb) * u)),
              2, 1, (0, SHELL, 0))


tg = part("Tailgate", "Body", tailgate,
          "estate tailgate (lifting) hung on two hinges at the rear roof edge (X -3.46, Z 1.465), at the bottom "
          "rests on the loading edge above the rear bumper (Z 0.64); rear window Z 1.085..1.425, spoiler with "
          "third brake light, plate recess with lighting, handle, rear wiper; the door is held by two gas struts; "
          "shape and rake estimated from photos",
          "Leaking tailgate seal or blocked drains – water in the boot and in the spare-wheel well, where the "
          "multivalve of the LPG tank is. The harness in the rubber grommet at the hinge (wiper, heated screen, "
          "third brake light, number-plate lighting, lock) fatigues and breaks with opening: rear wiper or "
          "demister not working, number plate unlit – fold back the grommet and look for broken wires. Weak gas "
          "struts: the door drops by itself. Lock and microswitch in the handle: the door will not open.")
bool_with(tg, lambda bm: add_box(bm, (gate_x(0, 0.785), 0, (PLATE[1] + PLATE[2]) / 2),
                                 (0.10, 2 * PLATE[0], PLATE[2] - PLATE[1])))
merge_into(tg, part("_prohlubne_licence_plate", "Body", plate_recess))
part("Grab_handle_tailgate", "Body",
     lambda bm: add_box(bm, (gate_x(0, 0.89) - 0.008, 0, 0.892), (0.02, 0.36, 0.035)),
     "tailgate handle above the number-plate recess with unlocking switch/lock; unlocking method (button under "
     "the handle, central locking) NOT VERIFIED; estimate",
     "Faulty microswitch or lock in the handle, corroded connector – the tailgate will not open; emergency "
     "release from inside the boot.")
for s, sd in SIDES:
    part(f"Gas_strut_{sd}", "Body",
         lambda bm, s=s: (add_rod(bm, (-3.30, s * 0.60, 1.02), (-3.40, s * 0.585, 1.22), 0.011, 12),
                          add_rod(bm, (-3.40, s * 0.585, 1.22), (-3.425, s * 0.575, 1.38), 0.007, 12)),
         "tailgate gas strut (in the closed position) between the D-pillar and the side of the door; position "
         "estimated",
         "Loss of pressure (age, frost): the tailgate does not stay up and drops – replace both struts together.")
part("Hinges_tailgate", "Body",
     lambda bm: [add_box(bm, (ROOF_END + 0.01, y, GATE_TOP + 0.004), (0.06, 0.05, 0.015)) for y in (0.42, -0.42)],
     "two tailgate hinges on the rear edge of the roof; next to them the rubber grommet of the harness into the "
     "door; position estimated",
     "Rust and leak under the hinge (water on the headlining at the rear); the harness in the grommet at the "
     "hinge fatigues and breaks.")
part("Rear_panel", "Body",
     lambda bm: plan_band(bm, [(xr(y) + 0.07, y) for y in [0.80 - 1.60 * k / 20 for k in range(21)]],
                          0.42, GATE_BOT, 0.012, nu=20, nv=4),
     "rear end panel (panel behind the bumper below the load sill) with the tailgate lock; estimate",
     "Rust behind the bumper (mud), leaking tailgate seal at the load sill.")

FB_PLAN = ([(0.30, HW - 0.005)] + [(xf(y) - 0.002, y) for y in
           [HW - 0.02 - (2 * HW - 0.04) * k / 24 for k in range(25)]] + [(0.30, -HW + 0.005)])
fb = part("Bumper_front", "Body",
          lambda bm: plan_band(bm, FB_PLAN, 0.19, 0.64, 0.006,
                               bulge=lambda z: -0.05 * ((z - 0.45) / 0.26) ** 2, nu=48, nv=10),
          "plastic front bumper wrapped round the corners up to the wheel arch; foremost point X 0.818 "
          "(handbook), bottom Z 0.19, top edge under the headlamps Z 0.64; height estimated",
          "Cracked mountings and torn-off lower spoiler (kerbs); behind the bumper the fog lamps with connectors "
          "exposed to water and salt.", SRC2, 2)
cut_arch(fb, 0.0)
bool_with(fb, lambda bm: add_box(bm, (FX, 0, 0.42), (0.20, 0.80, 0.16)))  # lower air intake
RB_PLAN = ([(-3.02, HW - 0.005)] + [(xr(y) + 0.002, y) for y in
           [HW - 0.02 - (2 * HW - 0.04) * k / 24 for k in range(25)]] + [(-3.02, -HW + 0.005)])
rb = part("Bumper_rear", "Body",
          lambda bm: plan_band(bm, RB_PLAN, 0.24, GATE_BOT, 0.006,
                               bulge=lambda z: -0.04 * ((z - 0.45) / 0.22) ** 2, nu=48, nv=10),
          "plastic rear bumper of the estate wrapped round to the rear wheel arches, top edge = load sill under "
          "the tailgate; rearmost point X -3.676 (handbook p. 6.8, Logan MCV: wheelbase 2634 + rear overhang "
          "1042); height Z 0.24..0.64 estimate",
          "Cracked mountings; mud collects behind the bumper and the rear end panel and boot floor rust.", SRC2, 2)
cut_arch(rb, REAR_AXLE)
part("Grille_radiator", "Body",
     lambda bm: plan_band(bm, [(xf(y) - 0.03, y) for y in [0.40 - 0.80 * k / 10 for k in range(11)]],
                          0.66, 0.80, 0.02, nu=10, nv=3),
     "radiator grille between the headlamps above the bumper Z 0.66..0.80; estimate")

for s, sd in SIDES:
    def mirror(bm, s=s):
        add_box(bm, (-0.84, s * (MIRROR_HW - 0.065), 1.075), (0.11, 0.13, 0.13))
        add_box(bm, (-0.80, s * (HW - 0.015), 1.05), (0.07, 0.05, 0.06))
    part(f"Mirror_{sd}", "Body", mirror,
         "exterior mirror on the front part of the door; outer edge Y +-0.997 (handbook: width with mirrors "
         "1994), height and X position estimated",
         "Faulty motor or connector of the electric adjustment (moisture), cracked mirror glass, heating not "
         "working.", SRC2, 2)
part("Flap_tank", "Body",
     lambda bm: add_plate(bm, [(-2.885, -W(-2.885, 0.72) - 0.001, 0.72), (-3.015, -W(-3.015, 0.72) - 0.001, 0.72),
                               (-3.015, -W(-3.015, 0.84) - 0.001, 0.84), (-2.885, -W(-2.885, 0.84) - 0.001, 0.84)],
                          0.004, (0, -1, 0)),
     "fuel filler flap at the right rear; under it both the petrol filler neck and the LPG filling valve "
     "(handbook: LPG filling); position estimated",
     "Stuck flap or lock; rust in the filler neck bowl; leaking LPG filling valve = smell of gas after filling.")

# =============================================================================
# GLASS
# =============================================================================
GT = 0.005


def glass_sheet(name, f, note, faults="", nu=12, nv=12, source=SRC, level=1):
    return part(name, "Glass", lambda bm: sheet(bm, f, nu, nv, (0, 0, -GT)), note, faults, source, level)


WS_BOT, WS_TOP = (-0.70, 1.000), (-1.465, 1.462)


def windscreen(u, v):
    hw = 0.72 + (0.60 - 0.72) * u
    y = (2 * v - 1) * hw
    x = WS_BOT[0] + (WS_TOP[0] - WS_BOT[0]) * u + 0.045 * (1 - (y / 0.72) ** 2)
    z = WS_BOT[1] + (WS_TOP[1] - WS_BOT[1]) * u - 0.03 * (y / 0.72) ** 2 * u
    return Vector((x, y, z))


glass_sheet("Glass_windscreen", windscreen,
            "bonded, curved windscreen; bottom edge X -0.70 / Z 1.00 on the plenum channel, top X -1.465 / Z "
            "1.462; slope about 31 deg from horizontal; estimate",
            "Leaking screen bonding (after replacement or a rusty frame): water runs down behind the dashboard "
            "onto fuses and connectors and onto the carpet; a stone-chip crack spreads.")


def rear_glass(u, v):
    z = GLASS_BOT + (GLASS_TOP - GLASS_BOT) * u
    y = (2 * v - 1) * (GLASS_HW + 0.01)
    return Vector((gate_x(y, z) + 0.003, y, z))


glass_sheet("Glass_rear", rear_glass,
            "rear window in the tailgate, heated, Z 1.085..1.425, sloping forward; estimate",
            "Broken heating filament or loose connector at the edge of the glass (the wires run through the "
            "grommet at the tailgate hinge); leaking bonding = water in the boot.")
WIN_F = [(-0.83, 1.00), (-1.69, 1.00), (-1.69, 1.425), (-1.41, 1.42)]
WIN_R = [(-1.75, 1.005), (-2.465, 1.035), (-2.46, 1.44), (-1.75, 1.44)]
for s, sd in SIDES:
    for which, win in (("front", WIN_F), ("rear", WIN_R)):
        g = skin(f"Glass_door_{which}_{sd}", "Glass", win, s, WG, out=0.002, t=GT,
                 note=f"drop glass of the {which} doors on a surface with tumblehome; outline estimated",
                 faults="Glass rubs, drops or moves slowly: guides, window regulator cable, motor and its "
                         "connector.")
        g.data.materials.clear()
        g.data.materials.append(mats["Glass"])
    skin(f"Glass_side_rear_{sd}", "Glass", QWIN, s, WG, out=0.002, t=GT,
         note="fixed rear side window of the estate behind the C-pillar (bonded); outline estimated from "
              "photographs",
         faults="Leaking bonding or seal – water behind the boot trim, runs down to the rear lamp and into the "
                 "spare-wheel well.")


def blade(bm, y0, ln):
    # parked blade lying across the bottom of the windscreen (along Y), on the glass
    for k in range(1):
        u = 0.06
        p0 = windscreen(u, 0.5)
        add_box(bm, (p0.x - 0.002, y0 + ln / 2, p0.z + 0.012), (0.015, ln, 0.012))


part("Wiper_blade_driver", "Glass", lambda bm: blade(bm, -0.02, 0.56),
     "driver's wiper blade 560 mm (22 inch) in the parked position at the bottom edge of the screen",
     "Worn rubber – smearing; seized arm or rusty joint of the wiper linkage under the plenum grille.",
     SRC_WIPER, 2)
part("Wiper_blade_passenger", "Glass", lambda bm: blade(bm, -0.60, 0.51),
     "passenger wiper blade 510 mm (20 inch)", "Worn rubber.", SRC_WIPER, 2)
# Rear wiper on the tailgate glass: spindle under the glass in the middle, blade parked along the
# bottom edge of the glass (spindle position estimate; blade 290 mm sourced).
RW_PIVOT = Vector((gate_x(0, GLASS_BOT - 0.025) - 0.006, 0.0, GLASS_BOT - 0.025))
part("Wiper_blade_rear", "Glass",
     lambda bm: add_box(bm, (gate_x(0.16, GLASS_BOT + 0.03) - 0.012, -0.165, GLASS_BOT + 0.03), (0.012, 0.29, 0.012)),
     "rear wiper blade 290 mm (Bosch H840 for Logan MCV II) in parked position along the bottom edge of the rear "
     "window; position estimated",
     "Worn rubber – smearing; a frozen-on blade overloads the motor.", SRC_RWIPER, 2)
part("Wiper_arm_rear", "Glass",
     lambda bm: (add_rod(bm, RW_PIVOT, RW_PIVOT + Vector((-0.025, 0, 0)), 0.012),
                 add_rod(bm, RW_PIVOT + Vector((-0.02, 0, 0)),
                         Vector((gate_x(0.30, GLASS_BOT + 0.03) - 0.02, -0.31, GLASS_BOT + 0.03)), 0.006)),
     "rear wiper arm with spindle in the tailgate below the glass; position estimated",
     "Leaking spindle grommet – water into the tailgate to the motor; loose arm nut.")
part("Motor_wiper_rear", "Glass",
     lambda bm: add_box(bm, (RW_PIVOT.x + 0.06, 0.04, RW_PIVOT.z - 0.03), (0.07, 0.14, 0.08)),
     "rear wiper motor inside the tailgate under the trim; position estimated",
     "Does not wipe: broken wire in the harness at the tailgate hinge, corroded connector or seized spindle "
     "(water through the spindle grommet); wiper fuse.")
for s_, nm, yb in ((1, "Wiper_arm_driver", 0.05), (-1, "Wiper_arm_passenger", -0.38)):
    part(nm, "Glass",
         lambda bm, yb=yb: (add_rod(bm, (-0.66, yb, 0.985), (-0.66, yb, 1.01), 0.015),
                            add_rod(bm, (-0.66, yb, 1.005), (-0.725, yb + 0.30, 1.03), 0.006)),
         "wiper arm with its spindle in the plenum channel grille; position estimated",
         "Leaking wiper spindle grommet in the grille – water into the channel; loose arm nut.")

# =============================================================================
# LIGHTING
# =============================================================================
for s, sd in SIDES:
    ys = [s * (0.40 + 0.44 * k / 10) for k in range(11)]
    part(f"Headlamp_{sd}", "Lighting",
         lambda bm, ys=ys: plan_band(bm, [(xf(y) - 0.02, y) for y in ys], 0.645, 0.805, 0.10,
                                     bulge=lambda z: 0.01 * (1 - ((z - 0.725) / 0.08) ** 2), nu=10, nv=4),
         "headlamp (dipped, main, side light and indicator in one housing) from the grille Y 0.40 to the side, Z "
         "0.645..0.805 follows the plan view of the front; size estimated",
         "Moisture inside (cracked housing, missing rear cap) – misted lens, corroded connector; blown H4 bulb.")
    part(f"Side_repeater_indicator_{sd}", "Lighting",
         lambda bm, s=s: add_box(bm, (-0.42, s * (W(-0.42, 0.80) + 0.003), 0.80), (0.05, 0.008, 0.022)),
         "indicator side repeater on the front wing behind the wheel; position estimated",
         "Cracked lens – water in the bulb holder.")
    part(f"Fog_lamp_front_{sd}", "Lighting",
         lambda bm, s=s: add_rod(bm, (xf(s * 0.66) - 0.01, s * 0.66, 0.31), (xf(s * 0.66) - 0.07, s * 0.66, 0.31), 0.045, 20),
         "front fog lamp low in the bumper (only on some trim levels, check on the car); estimate",
         "Corroded connector (sits low, water sprays on it), cracked lens.")
    ys = [s * (0.655 + (HW - 0.03 - 0.655) * k / 10) for k in range(11)]
    part(f"Light_rear_{sd}", "Lighting",
         lambda bm, ys=ys: plan_band(bm, [(xr(y) + 0.003, y) for y in ys], 0.66, 1.13, 0.10,
                                     bulge=lambda z: 0.008, nu=10, nv=8),
         "vertical rear lamp cluster of the estate in the body corner under the D-pillar beside the tailgate "
         "(side light, brake, indicator, reversing/fog), Z 0.66..1.13; MCV II has vertical lamps, size estimated "
         "from photographs",
         "Leaking lamp seal – water in the boot and in the spare-wheel well (LPG multivalve), corroded "
         "bulb-holder board or connector: dim light, brake lamp/indicator out; check the bulb holders from inside "
         "the boot.")
part("Licence_plate_light", "Lighting",
     lambda bm: [add_box(bm, (gate_x(0, PLATE[2]) + 0.015, y, PLATE[2] - 0.004), (0.02, 0.05, 0.012))
                 for y in (0.14, -0.14)],
     "number-plate lighting in the top edge of the number-plate recess in the tailgate; estimate",
     "Not lighting: kinked wire in the harness at the tailgate hinge or corroded bulb holder.")
part("Fog_lamp_rear", "Lighting",
     lambda bm: add_box(bm, (xr(0.55) - 0.001, 0.55, 0.34), (0.02, 0.09, 0.04)),
     "rear fog lamp low in the bumper on the driver's side; estimate")
part("Third_brake_light", "Lighting",
     lambda bm: add_box(bm, (gate_x(0, GATE_TOP) - 0.04, 0, GATE_TOP - 0.016), (0.04, 0.30, 0.022)),
     "third brake light in the spoiler above the tailgate rear window; estimate",
     "Not lighting: broken wire in the harness at the tailgate hinge, water in the lamp.")
part("Switch_tilt_lights", "Lighting",
     lambda bm: add_rod(bm, (-1.12, 0.66, 0.78), (-1.14, 0.66, 0.78), 0.016),
     "headlamp levelling wheel on the dashboard left of the steering wheel (handbook: 33 Commande de reglage de "
     "la hauteur des faisceaux); exact position estimated",
     "Position 0 = unladen car; a faulty motor in the headlamp leaves the beam low.")

# =============================================================================
# INTERIOR
# =============================================================================
SEAT = "Seized runners, broken backrest recline lever, sagging squab; under the seat the airbag connector (on trims with side airbags) – moisture = airbag warning lamp."
for nm, y in (("driver", 0.37), ("passenger", -0.37)):
    o = tilted_box(f"Seat_{nm}_cushion", "Interior", (-1.58, y, 0.46), (0.50, 0.50, 0.12), 6, "seat squab on runners; estimate",
                   SEAT, bevel=0.03)
    tilted_box(f"Seat_{nm}_backrest", "Interior", (-1.90, y, 0.80), (0.10, 0.50, 0.62), -16,
               "backrest reclined about 16 deg; estimate", bevel=0.03)
    tilted_box(f"Seat_{nm}_headrest", "Interior", (-2.01, y, 1.21), (0.08, 0.26, 0.18), -10, "head restraint; estimate",
               bevel=0.02)
    part(f"Seat_{nm}_rail", "Interior",
         lambda bm, y=y: [add_box(bm, (-1.56, y + d, (FLOOR_TOP + 0.40) / 2), (0.50, 0.03, 0.40 - FLOOR_TOP))
                          for d in (-0.18, 0.18)],
         "fore-and-aft adjustment runners with their stands; estimate", SEAT)
tilted_box("Rear_bench_cushion", "Interior", (-2.25, 0, RAISED + 0.10), (0.48, 1.22, 0.14), 6,
           "rear seat squab on the raised floor above the tank; estimate", bevel=0.03)
tilted_box("Rear_bench_backrest", "Interior", (-2.62, 0, 0.89), (0.10, 1.22, 0.58), -20,
           "rear bench backrest, folding (on the estate split 1/3-2/3 depending on trim) = front wall of the load "
           "space; estimate", bevel=0.03)
part("Rear_bench_headrests", "Interior",
     lambda bm: [add_box(bm, (-2.75, y, 1.24), (0.07, 0.24, 0.14)) for y in (0.42, -0.42)],
     "rear head restraints; estimate")
part("Cover_luggage_space", "Interior",
     lambda bm: (add_box(bm, (-2.80, 0, 1.05), (0.07, 1.10, 0.07)),
                 add_plate(bm, [(-2.84, 0.55, 1.06), (-2.84, -0.55, 1.06), (-3.40, -0.55, 1.07), (-3.40, 0.55, 1.07)],
                           0.004, (0, 0, -1))),
     "load-space roller cover (cassette behind the rear bench backrest, blind drawn out to the D-pillars); the "
     "estate has no parcel shelf like the saloon; the modelled car has it; estimate")
part("Trim_boot", "Interior",
     lambda bm: [add_box(bm, (-3.205, s * 0.70, 0.78), (0.33, 0.02, 0.52)) for s in (1, -1)],
     "side trim of the load space (behind it the rear lamp bulb holders and struts); estimate",
     "Water from a leaking lamp or side window collects under the trim.")


def dash(bm):
    add_prism(bm, [(-0.70, 1.005), (-0.92, 1.035), (-1.10, 0.99), (-1.16, 0.90), (-1.13, 0.73), (-0.97, 0.69),
                   (-0.80, 0.80), (-0.70, 0.92)], -0.75, 0.75)


dk = part("Dashboard", "Interior", dash,
          "dashboard across the full width from the bottom of the windscreen to the knees; cut-out for the "
          "glovebox; estimate",
          "Under it are the cabin fuse box (flap on the left by the driver's feet, handbook: 38 Trappe à "
          "fusibles), control units and connectors: with a leak at the windscreen or plenum channel, water drips "
          "on them.")
bool_with(dk, lambda bm: add_box(bm, (-1.10, -0.42, 0.715), (0.14, 0.40, 0.17)))
part("Instrument_cluster", "Interior",
     lambda bm: (add_box(bm, (-1.06, 0.37, 0.96), (0.06, 0.32, 0.14)),
                 add_plate(bm, [(-0.96, 0.55, 1.045), (-0.96, 0.19, 1.045), (-1.10, 0.19, 1.04), (-1.10, 0.55, 1.04)],
                           0.01, (0, 0, 1))),
     "instrument cluster in front of the driver with its hood; on the LPG version the LPG level gauge is on the "
     "switch; estimate",
     "Engine warning lamp is on – read the codes over OBD (Vgate adapter in the socket in the glovebox).")
part("Glove_box", "Interior",
     lambda bm: (add_box(bm, (-1.06, -0.42, 0.62), (0.16, 0.38, 0.012)),
                 add_box(bm, (-1.13, -0.42, 0.715), (0.012, 0.38, 0.18)),
                 *[add_box(bm, (-1.06, -0.42 + d, 0.715), (0.16, 0.012, 0.18)) for d in (0.19, -0.19)],
                 add_box(bm, (-0.98, -0.42, 0.715), (0.012, 0.38, 0.18))),
     "passenger glovebox (handbook: 13 Boite a gants), bottom Z 0.62; in its floor the cover of the OBD socket; "
     "size estimated",
     "Broken lid catch.")
part("Centre_console", "Interior",
     lambda bm: (add_prism(bm, [(-0.90, 0.95), (-1.12, 0.95), (-1.12, 0.40), (-0.85, TUN_TOP + 0.02),
                                (-0.80, 0.60)], -0.13, 0.13),
                 add_box(bm, (-1.42, 0, TUN_TOP + 0.04), (0.60, 0.20, 0.05))),
     "centre console: radio, heater controls, below it an extension on the tunnel to the handbrake with the "
     "window switches and LPG switch; estimate",
     "Loose connectors behind the radio and heater controls.")

WHEEL = Vector((-1.30, 0.37, 0.93))
JOINT = COL_PASS     # column ends in the upper joint of the intermediate shaft (Chassis_L2), at the firewall
CD = (JOINT - WHEEL).normalized()
part("Steering_wheel", "Interior",
     lambda bm: (add_torus(bm, WHEEL, CD, 0.185, 0.016),
                 add_rod(bm, WHEEL - CD * 0.03, WHEEL + CD * 0.06, 0.075, 24),
                 *[add_rod(bm, WHEEL, WHEEL + CD.cross(Vector(v)).normalized() * 0.18, 0.012, 8)
                   for v in ((0, 0, 1), (0, 1, 0), (0, -1, 0))]),
     "steering wheel diameter about 370 mm with airbag, square to the column; diameter and position estimated",
     "Airbag warning lamp on: worn clock spring under the steering wheel.")
part("Steering_column", "Interior",
     lambda bm: (add_rod(bm, WHEEL + CD * 0.06, JOINT, 0.03),
                 add_box(bm, WHEEL + CD * 0.16, (0.12, 0.13, 0.11))),
     "upper steering column with the switch shroud (lights, wipers) and ignition switch; ends at the bulkhead in "
     "the upper joint of the intermediate shaft (-0.59, 0.32, 0.53) from Chassis_L2, from there down = Steering; "
     "slope estimated",
     "Play in the column or joint, faulty light/wiper stalk switch, worn ignition switch (car will not crank, "
     "electrical consumers cut out).")
part("Pedal_block", "Interior",
     lambda bm: (add_box(bm, (FIREWALL_X - 0.06, 0.42, 0.70), (0.10, 0.30, 0.12)),
                 add_rod(bm, (-0.66, 0.30, 0.70), (-0.66, 0.56, 0.70), 0.008)),
     "clutch and brake pedal bracket on the bulkhead behind the brake booster (Chassis, Y 0.36) and the end of "
     "the clutch cable (Powertrain, Y 0.45); estimate")
for nm, y, top, pad, fault, note in (
        ("Pedal_clutch", 0.50, (-0.66, 0.70), (-0.90, 0.40),
         "Stretched or snapped clutch cable (Powertrain), worn pivot – pedal creaks.",
         "suspended clutch pedal, cable from the bulkhead (-0.58, 0.45, 0.62)"),
        ("Pedal_brake", 0.37, (-0.66, 0.70), (-0.90, 0.40),
         "Brake light switch on the pedal bracket: brake lights out or cruise control not working; the engine "
         "control unit also reads the switch.",
         "suspended brake pedal on the booster axis (Y 0.36)")):
    part(nm, "Interior",
         lambda bm, y=y, top=top, pad=pad: (
             add_rod(bm, (top[0], y, top[1]), (pad[0], y, pad[1] + 0.03), 0.01),
             add_box(bm, (pad[0] - 0.01, y, pad[1]), (0.02, 0.08, 0.07), -20)),
         note + "; estimate", fault)
part("Pedal_accelerator", "Interior",
     lambda bm: (add_box(bm, (-0.70, 0.28, 0.55), (0.06, 0.08, 0.12)),            # module with sensor
                 add_rod(bm, (-0.71, 0.28, 0.50), (-0.92, 0.29, 0.43), 0.007),
                 add_box(bm, (-0.94, 0.29, 0.40), (0.02, 0.06, 0.10), -25)),
     "electronic accelerator pedal: module with position sensor (2 potentiometers) on the sloping part of the "
     "bulkhead, arm and pad at (-0.95, 0.30, 0.40) per INTERFACES.md; harness to the sensor = Powertrain "
     "(Engine_control)",
     "Faulty pedal position sensor or damp/corroded connector: engine does not respond to the accelerator, limp "
     "mode at idle, engine warning lamp (pedal sensor fault). If stalling after rain, check the connector.")
part("Gear_lever", "Interior",
     lambda bm: (add_rod(bm, (-1.08, 0, TUN_TOP + 0.04), (-1.20, 0, 0.72), 0.008),
                 add_rod(bm, (-1.19, 0, 0.69), (-1.21, 0, 0.76), 0.026),
                 add_rod(bm, (-1.09, 0, TUN_TOP + 0.06), (-1.12, 0, 0.47), 0.05, 16, 0.02)),
     "gear lever with gaiter on the tunnel behind the centre console (handbook: 27 Levier de vitesses); base X "
     "-1.08; cables to the gearbox (Powertrain); position estimated",
     "Play and imprecise gear change (worn linkage, stretched cables), torn gaiter.")
part("Lever_handbrake", "Interior",
     lambda bm: (add_box(bm, (-1.52, 0, TUN_TOP + 0.08), (0.10, 0.06, 0.04)),
                 add_rod(bm, (-1.50, 0, TUN_TOP + 0.09), (-1.80, 0, 0.53), 0.014),
                 add_rod(bm, (-1.70, 0, 0.505), (-1.83, 0, 0.54), 0.022)),
     "handbrake lever on the tunnel between the front seats (handbook: 25 Frein a main), pivot at the front; "
     "estimate",
     "Stretched cables – lever comes up too high, handbrake does not hold; rusted cables at the rear drums.")
part("Lever_release_bonnet", "Interior",
     lambda bm: add_box(bm, (-1.00, 0.70, 0.50), (0.05, 0.03, 0.09)),
     "bonnet release lever on the left by the driver's feet (handbook: 34 Commande de deverrouillage du capot); "
     "exact position estimated",
     "Stretched or rusted cable – the bonnet will not release.")
part("OBD_socket", "Interior",
     lambda bm: (add_box(bm, (-1.06, -0.30, 0.605), (0.045, 0.05, 0.025)),
                 add_box(bm, (-1.06, -0.30, 0.628), (0.08, 0.09, 0.004))),
     "OBD-II diagnostic socket (J1962, 16 pins) in the floor of the passenger glovebox behind a cover (klavkarr: "
     "Logan 2 2012-2016); the opening faces up into the glovebox - the Vgate adapter plugs in from above and the "
     "glovebox stays closed; position in the glovebox estimated",
     "Adapter will not connect: blown fuse for the socket supply (pin 16), corroded pins, missing ground (pins "
     "4/5). An adapter left permanently in the socket drains the battery – pull it out after driving.", SRC_OBD, 2)
part("LPG_switch", "Interior",
     lambda bm: (add_box(bm, (-1.30, 0.045, TUN_TOP + 0.075), (0.07, 0.035, 0.012)),
                 *[add_box(bm, (-1.30 + 0.012 * (k - 2), 0.045, TUN_TOP + 0.082), (0.006, 0.008, 0.003))
                   for k in range(5)]),
     "petrol/LPG switch with LPG level gauge (4 green + 1 red LED) and mode lamps (yellow = petrol, green = LPG) "
     "on the centre console between the gear lever and handbrake lever (handbook: 26 Commande GPL); side and "
     "exact position estimated - verify on the car",
     "Will not switch to LPG: engine still cold (green flashes and waits), empty LPG tank, blown fuse of the LPG "
     "circuit in the engine bay (handbook: boîtier B), faulty valve/reducer; on a fault it switches back to "
     "petrol by itself. Yellow lit and green flashing with beeping = LPG system fault, take to a garage.",
     SRC_LPG, 2)

# Two often-needed parts get a signal colour so they stand out in the renders.
HIGHLIGHT = c.material("Interior_highlighted_part", (0.95, 0.15, 0.55, 1.0))
for nm in ("OBD_socket", "LPG_switch"):
    bpy.data.objects[nm].data.materials.clear()
    bpy.data.objects[nm].data.materials.append(HIGHLIGHT)


def closeup(path, centre, dist, view, hide=("Body", "Glass"), hide_objs=()):
    """Render like c.preview, but aimed at one region instead of framing everything."""
    scene = bpy.context.scene
    hidden = [o for n in hide for o in bpy.data.collections[n].all_objects if not o.hide_render]
    hidden += [bpy.data.objects[n] for n in hide_objs if not bpy.data.objects[n].hide_render]
    for o in hidden:
        o.hide_render = True
    cam = bpy.data.objects.new("CloseCam", bpy.data.cameras.new("CloseCam"))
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


# =============================================================================
c.save(os.path.join(ROOT, "parts", "Body_L2.blend"))
print("Body_L2 OK", {n: len(cols[n].objects) for n in GROUP},
      "L2:", sum(1 for o in bpy.data.objects if o.get("level") == 2))

if "--no-render" not in sys.argv:
    R = lambda n: os.path.join(ROOT, "renders", n)  # noqa: E731
    c.preview(R("Body_L2.png"))
    c.preview(R("Body_L2_side.png"), view=(0.0, -1.0, 0.02))
    c.preview(R("Body_L2_rear.png"), view=(-1.0, 1.1, 0.5))
    c.preview(R("Body_L2_rear_34.png"), view=(-1.0, -0.9, 0.35))
    c.preview(R("Body_L2_rear_straight.png"), view=(-1.0, 0.0, 0.08))
    c.preview(R("Body_L2_front.png"), view=(1.0, 0.25, 0.25))
    c.preview(R("Body_L2_top.png"), view=(0.0, -0.001, 1.0), distance=3.0)
    c.preview(R("Body_L2_underside.png"), view=(0.35, -0.45, -1.0))
    c.preview(R("Body_L2_see_through.png"), view=(0.6, -0.8, 1.0), hide=("Body", "Glass"))
    seats = [f"Seat_{n}_{p}" for n in ("driver", "passenger") for p in ("cushion", "backrest", "headrest", "rail")]
    closeup(R("Body_L2_driver.png"), (-0.95, 0.30, 0.62), 1.7, (-0.45, -1.0, 0.35), hide_objs=seats)
    closeup(R("Body_L2_lpg.png"), (-1.15, -0.12, 0.55), 1.5, (-0.9, -0.7, 1.0),
            hide_objs=seats + ["Dashboard", "Instrument_cluster"])
    closeup(R("Body_L2_boot.png"), (-3.10, 0.0, 0.70), 3.2, (-0.9, -0.6, 1.1),
            hide=("Glass",), hide_objs=["Tailgate", "Roof", "Cover_luggage_space",
                                       "Roof_carrier_L", "Roof_carrier_R", "Frame_roof_R",
                                       "Pillar_D_R", "Side_panel_rear_R", "Bumper_rear", "Rear_panel"])
    closeup(R("Body_L2_obd.png"), (-1.06, -0.42, 0.62), 0.9, (-0.4, -0.1, 1.0),
            hide_objs=seats + ["Dashboard", "Instrument_cluster"])
