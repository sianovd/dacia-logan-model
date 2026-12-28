"""Working internals of the D4F engine: crank throws, connecting rods, cams, rockers, valves, ports.

assemble.py calls apply() after Photos_L4.apply() (the engine is then in its final place). L3 draws a plain
rod as the crankshaft, round cams and vertical valves that stand outside the 69 mm bore, so the engine could
not turn. This script replaces those meshes and adds the missing parts. Object names, notes and faults of the
existing parts are kept.

Every moving part is modelled at rest (piston at TDC, valve closed) and posed by its object transform for
crank angle THETA, so simulation/export_model.py can export the rest shape and the browser can move it.

Known (see the tags): bore 69, stroke 76.8, firing order 1-3-4-2, cylinder 1 at the flywheel, SOHC, 16 valves,
forked roller rockers. Everything else here is an ESTIMATE chosen so that the parts fit together: rod length,
valve angle and size, lift, cam timing, port shape. The same numbers drive simulation/engine.js.

Run alone:  blender -b dacia-logan.blend --python scripts/Engine_internals.py -- --save
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

THETA = 0.0                                   # crank angle of the saved pose; 0 = cylinder 1 at firing TDC
CX, CZ, DECK = 0.220, 0.360, 0.550            # crank axis and block deck of the assembled car
BORE, STROKE = 0.069, 0.0768
R = STROKE / 2
CROWN = 0.029                                 # pin to crown, estimate
ROD = DECK - CZ - R - CROWN                   # 122.6 mm: what is left between crank and deck
CYL_Y = [-0.0575 + 0.0755 * k for k in (1.5, 0.5, -0.5, -1.5)]
OFFSET = [0.0, 540.0, 180.0, 360.0]           # firing TDC of cylinders 1..4 (order 1-3-4-2)
CAM = (0.185, 0.649)
VALVE_DY = 0.015
# kind: valve face on the roof, valve tip, rocker shaft, lobe offset in Y, peak angle after firing TDC,
#       duration, lift, valve head radius
GEAR = {
    "intake": dict(face=(0.237, 0.5608), tip=(0.300, 0.662), shaft=(0.248, 0.677), lobe=0.033,
                   peak=360 + 110, dur=268.0, lift=0.0085, rv=0.0132),
    "exhaust": dict(face=(0.203, 0.5608), tip=(0.140, 0.662), shaft=(0.163, 0.677), lobe=0.024,
                    peak=360 - 112, dur=262.0, lift=0.0080, rv=0.0112),
}
ROLLER = (0.185, 0.668)
CAM_BASE, ROLLER_R = 0.013, 0.006
EST = "estimate (fits bore, stroke, head height and rocker layout; not measured)"
WHY = "Engine_internals"


def lift(kind, deg):
    """Valve lift (m) at `deg` crank degrees after the cylinder's firing TDC."""
    g = GEAR[kind]
    x = (deg - g["peak"] + 360) % 720 - 360
    return g["lift"] * math.cos(math.pi * x / g["dur"]) ** 2 if abs(x) < g["dur"] / 2 else 0.0


def piston_drop(deg):
    a = math.radians(deg)
    return R + ROD - (R * math.cos(a) + math.sqrt(ROD ** 2 - (R * math.sin(a)) ** 2))


def stem(kind):
    g = GEAR[kind]
    v = Vector((g["tip"][0] - g["face"][0], 0, g["tip"][1] - g["face"][1]))
    return v.normalized(), v.length


def arms(kind):
    """Lever arms about the rocker shaft: valve side (to the stem axis) and cam side."""
    g = GEAR[kind]
    d, _ = stem(kind)
    rx, rz = g["tip"][0] - g["shaft"][0], g["tip"][1] - g["shaft"][1]
    return abs(rx * d.z - rz * d.x), abs(ROLLER[0] - g["shaft"][0])


# ---------------------------------------------------------------- mesh helpers
def lathe(bm, prof, at, axis, seg=20):
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axis).normalized()).to_matrix()
    at = Vector(at)
    rings = [[bm.verts.new(at + rot @ Vector((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), h)))
              for k in range(seg)] for r, h in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def rod(bm, a, b, r, seg=16, r2=None):
    a, b = Vector(a), Vector(b)
    lathe(bm, [(r, 0), (r2 or r, (b - a).length)], a, b - a, seg)


def prism(bm, pts, y0, y1):
    lo = [bm.verts.new((x, y0, z)) for x, z in pts]
    hi = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(lo)
    bm.faces.new(list(reversed(hi)))
    for k in range(len(pts)):
        k2 = (k + 1) % len(pts)
        bm.faces.new((lo[k2], lo[k], hi[k], hi[k2]))


def hull(circles, n=40):
    """Convex outline round circles (x, z, r)."""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        d = (math.cos(a), math.sin(a))
        x, z, r = max(circles, key=lambda q: q[0] * d[0] + q[1] * d[1] + q[2])
        out.append((x + r * d[0], z + r * d[1]))
    return out


def sweep(bm, pts, radii, seg=16):
    """Tube through points with changing radius."""
    pts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = Vector((0, 1, 0))
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * radii[i])
                      for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))


def bez(a, b, d, n=9):
    a, b, d = Vector(a), Vector(b), Vector(d)
    return [(1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * d for t in (k / (n - 1) for k in range(n))]


# ---------------------------------------------------------------- objects
def build(name, fn, mat, note, source=EST, level=1, faults="", smooth=30):
    bm = bmesh.new()
    fn(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.get(name)
    if o:                                       # replace the shape, keep the notes and faults
        me.materials.append(o.data.materials[0] if o.data.materials else mat)
        o.data = me
        o.modifiers.clear()
        o.matrix_world = Matrix.Identity(4)
        o["source"] = f"{o.get('source', '')}; shape: {source}"
        o["level"] = min(o.get("level", 1), 2)
        o["note"] = f"{o.get('note', '')} {note}".strip()
    else:
        me.materials.append(mat)
        o = bpy.data.objects.new(name, me)
        bpy.data.collections["Engine"].objects.link(o)
        c.tag(o, "Engine", level, source, note, faults)
    o[WHY] = "rest shape in the mesh, pose in the object transform"
    return o


def crankshaft():
    steel = c.material("Steel_dark")

    def fn(bm):
        mains = [0.0935, 0.018, -0.0575, -0.133, -0.2085]
        for i, y in enumerate(mains):
            y0 = -0.227 if i == 4 else y - 0.0187
            y1 = 0.104 if i == 0 else y + 0.0187
            rod(bm, (CX, y0, CZ), (CX, y1, CZ), 0.022, 28)
        for i, y in enumerate(CYL_Y):
            a = math.radians(-OFFSET[i])
            s, k = math.sin(a), math.cos(a)
            pin = (CX + R * s, CZ + R * k)
            rod(bm, (pin[0], y - 0.012, pin[1]), (pin[0], y + 0.012, pin[1]), 0.020, 28)
            web = hull([(pin[0], pin[1], 0.024), (CX, CZ, 0.028), (CX - 0.022 * s + 0.024 * k, CZ - 0.022 * k - 0.024 * s, 0.026),
                        (CX - 0.022 * s - 0.024 * k, CZ - 0.022 * k + 0.024 * s, 0.026)])
            for e in (-1, 1):
                ys = sorted((y + e * 0.0115, y + e * 0.0195))
                prism(bm, web, *ys)
    build("Crankshaft", fn, steel, "Four throws with counterweights; pins 1 and 4 together, 2 and 3 opposite.",
          "stroke 76.8 (auto-data.net); webs and journals " + EST)


def pistons():
    metal, steel = c.material("Metal"), c.material("Steel_dark")
    for i, y in enumerate(CYL_Y, 1):
        deg = THETA - OFFSET[i - 1]
        dz = -piston_drop(deg)
        p = bpy.data.objects.get(f"Piston_{i}")
        ring = bpy.data.objects.get(f"Ring_set_piston_{i}")
        if p:                                   # existing piston: put the crown at the deck, pose by transform
            top = max((p.matrix_world @ v.co).z for v in p.data.vertices)
            for o in (p, ring):
                if o:
                    o.data.transform(Matrix.Translation((0, 0, DECK - 0.0005 - top)) @ o.matrix_world)
                    o.matrix_world = Matrix.Translation((0, 0, dz))
                    o[WHY] = "rest shape (TDC) in the mesh, pose in the object transform"
        pin_z = DECK - CROWN

        def wrist(bm, y=y):
            rod(bm, (CX, y - 0.028, pin_z), (CX, y + 0.028, pin_z), 0.009, 20)
        build(f"Piston_pin_{i}", wrist, steel, f"gudgeon pin of cylinder {i}").matrix_world = Matrix.Translation((0, 0, dz))

        def con(bm, y=y):
            big = pin_z - ROD
            for z, r, w in ((pin_z, 0.0145, 0.011), (big, 0.028, 0.0105)):
                rod(bm, (CX, y - w, z), (CX, y + w, z), r, 28)
            prism(bm, [(CX - 0.0125, big + 0.02), (CX + 0.0125, big + 0.02), (CX + 0.008, pin_z - 0.01), (CX - 0.008, pin_z - 0.01)],
                  y - 0.0045, y + 0.0045)
            for e in (-1, 1):
                prism(bm, [(CX + e * 0.0125, big + 0.02), (CX + e * 0.0095, big + 0.02), (CX + e * 0.0055, pin_z - 0.01),
                           (CX + e * 0.008, pin_z - 0.01)][::e], y - 0.008, y + 0.008)
                rod(bm, (CX + e * 0.026, y, big - 0.017), (CX + e * 0.026, y, big + 0.014), 0.0055, 12)
        o = build(f"Connecting_rod_{i}", con, metal, f"connecting rod of cylinder {i}: small end on the gudgeon pin, big end on "
                  f"the crank pin; length {ROD * 1000:.1f} mm", faults="Worn big-end bearing (low oil): deep knock that grows with load.")
        a = math.asin(R * math.sin(math.radians(deg)) / ROD)
        # small end stays on the pin, the rod leans towards the crank pin
        o.matrix_world = (Matrix.Translation((CX, 0, pin_z + dz)) @ Matrix.Rotation(-a, 4, "Y") @ Matrix.Translation((-CX, 0, -pin_z)))


def camshaft():
    def fn(bm):
        rod(bm, (CAM[0], -0.222, CAM[1]), (CAM[0], 0.095, CAM[1]), 0.010, 24)
        for i, y in enumerate(CYL_Y):
            rod(bm, (CAM[0], y - 0.012, CAM[1]), (CAM[0], y + 0.012, CAM[1]), 0.0135, 28)
            for kind, g in GEAR.items():
                va, ca = arms(kind)
                pts = []
                for k in range(72):
                    phi = 5.0 * k                                    # clockwise from straight up, at crank angle 0
                    # this point is under the roller when the cam has turned by -phi, i.e. crank angle -2 phi
                    r = CAM_BASE + lift(kind, -2 * phi - OFFSET[i]) * ca / va
                    b = math.radians(phi)
                    pts.append((CAM[0] + r * math.sin(b), CAM[1] + r * math.cos(b)))
                for e in (-1, 1):
                    prism(bm, pts, y + e * g["lobe"] - 0.003, y + e * g["lobe"] + 0.003)
    build("Camshaft", fn, c.material("Steel_dark"), "Real lobes: one per valve side, phased for the firing order 1-3-4-2.",
          "lobe shape and timing " + EST)


def valve_gear():
    metal, steel, seal = c.material("Metal"), c.material("Steel_dark"), c.material("Seal")
    for kind, g in GEAR.items():
        d, length = stem(kind)
        va, ca = arms(kind)
        sx, sz = g["shaft"]
        o = bpy.data.objects.get(f"Shaft_rocker_{kind}")
        if o:
            def shaft(bm):
                rod(bm, (sx, -0.205, sz), (sx, 0.090, sz), 0.007, 20)
            build(o.name, shaft, steel, "")
        for i, y in enumerate(CYL_Y, 1):
            up = lift(kind, THETA - OFFSET[i - 1])
            push = Matrix.Translation(-d * up)
            face = Vector((g["face"][0], y, g["face"][1]))
            tip = Vector((g["tip"][0], y, g["tip"][1]))
            ys = [Vector((0, e * VALVE_DY, 0)) for e in (-1, 1)]

            def valves(bm):
                for q in ys:
                    rv = g["rv"]
                    lathe(bm, [(rv, 0), (rv, 0.0018), (rv * 0.62, 0.0052), (0.0045, 0.010), (0.0026, 0.016), (0.0026, length)], face + q, d, 24)
                    lathe(bm, [(0.0060, length - 0.010), (0.0105, length - 0.008), (0.0105, length - 0.005), (0.0050, length - 0.003)], face + q, d, 20)
            build(f"Valves_{kind}_{i}", valves, metal, "Valves lean so that both heads sit inside the bore; spring is Springs_valve_*.",
                  "angle, length and head size " + EST).matrix_world = push

            def springs(bm):
                s0, s1, turns = length - 0.046, length - 0.010, 5
                u = Vector((0, 1, 0))
                v = d.cross(u)
                for q in ys:
                    n = turns * 14
                    path = [face + q + d * (s0 + (s1 - s0) * k / n) + (u * math.cos(2 * math.pi * turns * k / n)
                            + v * math.sin(2 * math.pi * turns * k / n)) * 0.0088 for k in range(n + 1)]
                    sweep(bm, path, [0.0014] * len(path), 6)
            o = build(f"Springs_valve_{kind}_{i}", springs, steel, f"valve springs of the {kind} valves of cylinder {i}", smooth=80)
            seat = face + d * (length - 0.046)
            k = 1 - up / 0.036
            o.matrix_world = Matrix.Translation(seat) @ Matrix.Scale(k, 4, d) @ Matrix.Translation(-seat)

            def seals(bm):
                for q in ys:
                    lathe(bm, [(0.0055, length - 0.052), (0.0055, length - 0.045), (0.0040, length - 0.042)], face + q, d, 14)
            build(f"Oil_seals_valve_{kind}_{i}", seals, seal, "")

            # rocker: a tube on the shaft, two arms to the cam rollers, two arms to the valves
            turn = up / va * (1 if kind == "intake" else -1)
            rock = Matrix.Translation((sx, 0, sz)) @ Matrix.Rotation(turn, 4, "Y") @ Matrix.Translation((-sx, 0, -sz))

            def rocker(bm):
                w = g["lobe"] + 0.003
                rod(bm, (sx, y - w, sz), (sx, y + w, sz), 0.0100, 20)
                for e in (-1, 1):
                    yl, yv = y + e * g["lobe"], y + e * VALVE_DY
                    m = 1 if ROLLER[0] > sx else -1
                    prism(bm, hull([(sx, sz, 0.008), (ROLLER[0], ROLLER[1] + 0.002, 0.0045)], 24), yl - 0.0028, yl + 0.0028)
                    rod(bm, (ROLLER[0], yl - 0.0036, ROLLER[1]), (ROLLER[0], yl + 0.0036, ROLLER[1]), ROLLER_R, 20)
                    top = tip + d * 0.010
                    prism(bm, hull([(sx, sz, 0.008), (top.x + m * 0.0, top.z, 0.0060)], 24), yv - 0.0042, yv + 0.0042)
            build(f"Rocker_{kind}_{i}", rocker, metal, "", "layout " + EST).matrix_world = rock

            def screws(bm):
                for q in ys:
                    rod(bm, tip + q, tip + q + d * 0.024, 0.0030, 12)
                    rod(bm, tip + q + d * 0.016, tip + q + d * 0.020, 0.0056, 6)
            if bpy.data.objects.get(f"Adjusting_bolts_{kind}_{i}"):
                build(f"Adjusting_bolts_{kind}_{i}", screws, steel, "").matrix_world = rock


def ports():
    for kind, x1, z1, r0 in (("intake", 0.322, 0.5875, 0.0150), ("exhaust", 0.120, 0.5800, 0.0135)):
        g = GEAR[kind]
        d, _ = stem(kind)
        mat = c.material(f"Port_{kind}", (0.35, 0.60, 0.95, 0.45) if kind == "intake" else (0.85, 0.45, 0.25, 0.45))
        for i, y in enumerate(CYL_Y, 1):
            def fn(bm):
                for e in (-1, 1):
                    face = Vector((g["face"][0], y + e * VALVE_DY, g["face"][1]))
                    pts = bez((x1, y, z1), face + d * 0.040, face + d * 0.004, 12)
                    sweep(bm, pts, [r0 + (g["rv"] * 0.9 - r0) * k / 11 for k in range(12)], 18)
            build(f"Port_{kind}_{i}", fn, mat, f"{kind} passage inside the head for cylinder {i} (the hollow, not a part you can take out)",
                  smooth=80)


def chambers():
    """Pent-roof combustion chamber: the gas space above the piston at TDC."""
    mat = c.material("Combustion_chamber", (1.0, 0.75, 0.30, 0.40))
    slope = (0.300 - 0.237) / (0.662 - 0.5608)
    for i, y in enumerate(CYL_Y, 1):
        def fn(bm):
            n, m, r = 40, 8, BORE / 2 - 0.0005
            grid = []
            for j in range(m + 1):
                q = r * (1 - j / m)
                grid.append([bm.verts.new((CX + q * math.cos(2 * math.pi * k / n), y + q * math.sin(2 * math.pi * k / n),
                                           DECK + (math.sqrt(max(r * r - (q * math.sin(2 * math.pi * k / n)) ** 2, 0))
                                                   - abs(q * math.cos(2 * math.pi * k / n))) * slope)) for k in range(n)])
            low = [bm.verts.new((v.co.x, v.co.y, DECK - 0.0005)) for v in grid[0]]
            for a, b in zip([low] + grid, grid):
                for k in range(n):
                    bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
            bm.faces.new(list(reversed(low)))
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
        o = build(f"Combustion_chamber_{i}", fn, mat, f"gas space of cylinder {i} at TDC (hollow in the head, not a part)", smooth=50)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        o["volume_cm3"] = round(abs(bm.calc_volume()) * 1e6, 1)
        bm.free()


THROTTLE = (0.042, 0.045, 0.735)                  # centre of the bore; air passes along Y, the shaft stands along Z


def throttle_plate():
    x, y, z = THROTTLE

    def fn(bm):
        rod(bm, (x, y - 0.0009, z), (x, y + 0.0009, z), 0.0195, 32)
        rod(bm, (x, y, z - 0.024), (x, y, z + 0.024), 0.0032, 12)
    build("Throttle_plate", fn, c.material("Brass", (0.80, 0.62, 0.25, 1.0), metallic=0.9, roughness=0.3),
          "throttle plate, drawn closed; the motor turns it about the vertical shaft on command of the ECU",
          "size and position fit the throttle body " + EST, faults="Black deposit round the edge: unsteady idle.")


def apply():
    crankshaft()
    pistons()
    camshaft()
    valve_gear()
    throttle_plate()
    ports()
    chambers()
    bpy.context.view_layer.update()
    print("ENGINE_INTERNALS done: rod %.1f mm, chamber %.1f cm3, rocker ratio intake %.2f exhaust %.2f" % (
        ROD * 1000, bpy.data.objects["Combustion_chamber_1"]["volume_cm3"],
        arms("intake")[0] / arms("intake")[1], arms("exhaust")[0] / arms("exhaust")[1]))


if __name__ == "__main__":
    apply()
    if "--save" in sys.argv:
        bpy.ops.wm.save_mainfile()
