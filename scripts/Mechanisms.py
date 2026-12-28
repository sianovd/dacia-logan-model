"""The mechanisms that L3 and the engine and gearbox internals still leave out, drawn so that simulation/ can move them.

assemble.py calls apply() last. Adds: oil pump rotors, strainer and oil galleries; reverse gear train, synchroniser
rings and the bevel gears of the differential; insides of the starter, alternator, water pump and fuel pump; caliper
pistons, brake servo diaphragm; air conditioning compressor, condenser, evaporator, heater core and blower; body
control unit, immobiliser aerial, airbags and horn.

Most of it is an ESTIMATE: typical design, placed where the neighbouring parts leave room. Known:
- Photos of the car (2026-12-20, nos. 17, 18, 29, 30, 31, 34): the compressor lies high at the front of the engine under
  the front edge of the filter cover, pulley to the right, ports at its left end, a connector on top. Triangulated axis
  about X 0.335, Z 0.60, pulley plane Y -0.39; alternator below it and further forward, X about 0.42, same plane.
- The same photos put the engine mount bolts at Y -0.33 / -0.37. The model has the belt plane at Y -0.27, about
  11 cm further left than the photos suggest: either the engine stands too far left or its belt end is too short.
  Not corrected yet (see STATUS.md). Parts here are placed
  relative to the engine; the compressor is 6 cm lower and further forward than measured, because the injectors
  of the model (position not measured) are in its place.
- Two belts (part catalogues for D4F 732/734 with air conditioning): 3 ribs, about 750 mm, crankshaft and alternator;
  4 ribs, 1538-1540 mm, crankshaft, power steering pump and compressor, with a tensioner wheel (Renault N.T. 3522A).
  The place of the power steering pump and of the tensioner is not known; it is not visible on any photo.
- The oil pump sits on the crankshaft and is driven by its two flats (renaultbook, N.T. 3522A). Pressure at 80 C:
  0.8 bar at idle, 3.5 bar at 4000 rpm.

Run alone:  blender -b dacia-logan.blend --python scripts/Mechanisms.py -- --save
"""
import math
import os
import re
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402
import Engine_internals as ei  # noqa: E402
import Gearbox_internals as gb  # noqa: E402

EST = "estimate: typical design, not seen on the car (scripts/Mechanisms.py)"
Y = (0, 1, 0)
M1 = 2 * gb.CENTRES / 52                         # module of first gear, also used for reverse
REVERSE = (11, 26, 39, 0.302)                    # input, idler, output teeth, Y
REVERSE_OFF = -0.012                             # the idler slides this far aside when reverse is not engaged


def idler_axis():
    """Point that is the right distance from both shafts, on the lower side where the case has room."""
    a, b = Vector(gb.INPUT), Vector(gb.OUTPUT)
    r1, r2 = M1 * (REVERSE[0] + REVERSE[1]) / 2, M1 * (REVERSE[1] + REVERSE[2]) / 2
    d = b - a
    t = (r1 ** 2 - r2 ** 2 + d.length ** 2) / (2 * d.length)
    h = math.sqrt(r1 ** 2 - t ** 2)
    u = d.normalized()
    q = [a + u * t + Vector((-u.y, u.x)) * s * h for s in (1, -1)]
    return tuple(min(q, key=lambda p: p.y))


def bevel(bm, apex, axis, big, small, z, r):
    """Bevel gear: teeth run towards the apex; big, small = distances of its two faces from the apex."""
    axis = Vector(axis).normalized()
    u = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
    v = axis.cross(u)
    rings = []
    for k in (big, small):
        s = k / big
        ring = []
        for i in range(z):
            for f, h in ((-0.32, -0.12), (-0.14, 0.10), (0.14, 0.10), (0.32, -0.12)):
                a = 2 * math.pi * (i + f) / z
                q = r * s * (1 + h)
                ring.append(bm.verts.new(Vector(apex) + axis * k + (u * math.cos(a) + v * math.sin(a)) * q))
        rings.append(ring)
    n = len(rings[0])
    for i in range(n):
        bm.faces.new((rings[0][i], rings[0][(i + 1) % n], rings[1][(i + 1) % n], rings[1][i]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[1])))


def box(bm, lo, hi):
    v = [bm.verts.new((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([v[i] for i in f])


def ring(bm, outer, inner, y0, y1):
    """Flat ring between two outlines with the same number of points (x, z)."""
    loops = [[bm.verts.new((x, y, z)) for x, z in pts] for pts, y in ((outer, y0), (outer, y1), (inner, y1), (inner, y0))]
    n = len(outer)
    for a, b in zip(loops, loops[1:] + loops[:1]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))


def polar(cx, cz, f, n=96):
    return [(cx + f(a) * math.sin(a), cz + f(a) * math.cos(a)) for a in (2 * math.pi * k / n for k in range(n))]


def smooth(pts):
    q = []
    p = [Vector(x) for x in pts]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    for i in range(1, len(p) - 2):               # smooth curve through the points
        a, b, d, e = p[i - 1:i + 3]
        for k in range(8):
            t = k / 8
            q.append(0.5 * ((2 * b) + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    q.append(p[-2])
    return q


def pipe(bm, pts, r, seg=10):
    q = smooth(pts)
    ei.sweep(bm, q, [r] * len(q), seg)


def apply():
    steel, metal = c.material("Steel_dark"), c.material("Metal")
    brass = c.material("Synchro_brass")
    copper = c.material("Copper_winding", (0.72, 0.36, 0.16, 1.0), metallic=0.8, roughness=0.4)
    alu = c.material("Aluminium_cast", (0.62, 0.63, 0.64, 1.0), metallic=0.6, roughness=0.5)
    black = c.material("Plastic_black_unit", (0.05, 0.05, 0.055, 1.0), roughness=0.6)
    oil = c.material("Oil_gallery", (0.62, 0.40, 0.08, 1.0), roughness=0.3)
    hose = c.material("Aircon_pipe", (0.55, 0.56, 0.58, 1.0), metallic=0.7, roughness=0.35)

    def make(name, system, mat, note, fn, faults=""):
        new = name not in bpy.data.objects
        o = ei.build(name, fn, mat, note, EST, faults=faults)
        if new:
            o["system"] = system
            col = bpy.data.collections.get(system)
            if col and system != "Engine":
                c.link(o, col)
        return o

    CX, CZ = ei.CX, ei.CZ

    # ------------------------------------------------------------------ lubrication
    make("Oil_pump_rotor_inner", "Engine", steel, "inner rotor of the oil pump, turned by the crankshaft",
         lambda bm: ring(bm, polar(CX, CZ, lambda a: 0.0300 + 0.0030 * math.cos(6 * a)), polar(CX, CZ, lambda a: 0.0170), -0.2145, -0.2060),
         "Worn rotors: low oil pressure when hot, warning lamp at idle.")
    make("Oil_pump_rotor_outer", "Engine", metal, "outer rotor, one tooth more than the inner one; the pockets between them carry the oil",
         lambda bm: ring(bm, polar(CX + 0.003, CZ, lambda a: 0.0410), polar(CX + 0.003, CZ, lambda a: 0.0333 + 0.0029 * math.cos(7 * a)), -0.2145, -0.2060))
    make("Oil_strainer", "Engine", metal, "coarse strainer that keeps bigger dirt out of the pump",
         lambda bm: ei.lathe(bm, [(0.020, 0), (0.026, 0.004), (0.026, 0.010), (0.010, 0.018)], (0.220, -0.060, 0.231), (0, 0, 1), 24),
         "Blocked strainer: oil pressure falls at higher revolutions.")

    def galleries(bm):
        pipe(bm, [(0.220, -0.060, 0.248), (0.220, -0.120, 0.255), (0.225, -0.195, 0.275), (0.232, -0.210, 0.325)], 0.0055)
        pipe(bm, [(0.190, -0.210, 0.375), (0.150, -0.205, 0.385), (0.100, -0.170, 0.388)], 0.0045)
        ei.rod(bm, (0.100, -0.142, 0.398), (0.135, -0.142, 0.400), 0.0045, 10)
        ei.rod(bm, (0.135, -0.208, 0.400), (0.135, 0.094, 0.400), 0.0050, 10)
        for k in range(5):
            y = 0.0935 - 0.0755 * k
            ei.rod(bm, (0.135, y, 0.400), (0.190, y, 0.373), 0.0028, 8)
        ei.rod(bm, (0.135, -0.203, 0.400), (0.135, -0.203, 0.655), 0.0035, 8)
        for x, z in ((0.163, 0.677), (0.248, 0.677)):
            ei.rod(bm, (0.135, -0.203, 0.655), (x, -0.200, z), 0.0028, 8)
    make("Oil_gallery", "Engine", oil, "oil channels drilled in the block and head: strainer, pump, filter, main bearings, camshaft and rockers", galleries)

    # ------------------------------------------------------------------ gearbox
    zi, zd, zo, yr = REVERSE
    ia = idler_axis()
    make("Gearbox_reverse_pinion", "Clutch_Gearbox", steel, "driving gear of reverse on the input shaft",
         lambda bm: gb.gear(bm, gb.INPUT, yr, zi, M1, 0.005))
    make("Gearbox_reverse_gear", "Clutch_Gearbox", steel, "driven gear of reverse, fixed to the output shaft",
         lambda bm: gb.gear(bm, gb.OUTPUT, yr, zo, M1, 0.005, 0.5))

    def idler(bm):
        gb.gear(bm, ia, yr, zd, M1, 0.005)
        ei.rod(bm, (ia[0], yr - 0.022, ia[1]), (ia[0], yr + 0.012, ia[1]), 0.010, 20)
    make("Gearbox_reverse_idler", "Clutch_Gearbox", metal,
         "extra gear between the two shafts, it makes the car go backwards; it slides into mesh, so the car must stand still", idler,
         "Grating when engaging reverse: clutch does not release fully, or the car was still rolling.")
    for i, y in enumerate((0.3265, 0.3375, 0.3835, 0.3935, 0.4310), 1):
        make(f"Gearbox_synchro_{i}", "Clutch_Gearbox", brass, f"synchroniser ring of gear {i}: a brass cone that brings the gear to shaft speed before the sleeve locks it",
             lambda bm: ring(bm, polar(*gb.OUTPUT, lambda a: 0.0325 + 0.0008 * (math.cos(30 * a) > 0), 120), polar(*gb.OUTPUT, lambda a: 0.0275, 120), y - 0.0013, y + 0.0013),
             "Worn ring: the gear grates or is hard to engage, first when cold.")
    D, yc = gb.DIFF, 0.262

    def crown(bm):
        n = gb.FINAL[1]
        m = 2 * (gb._L - gb.CENTRES) / sum(gb.FINAL[:2])
        pts = []
        for k in range(n):
            for f, h in ((-0.30, -1.15), (-0.17, 0.0), (-0.09, 0.95), (0.09, 0.95), (0.17, 0.0), (0.30, -1.15)):
                a, q = 2 * math.pi * (k + f + 0.5) / n, n * m / 2 + h * m
                pts.append((D[0] + q * math.sin(a), D[1] + q * math.cos(a)))
        ring(bm, pts, polar(*D, lambda a: 0.040, len(pts)), gb.FINAL[2] - 0.010, gb.FINAL[2] + 0.010)
        for s in (0, math.pi):                                       # two arms of the cage carry the pinion shaft
            for a, b in ((-0.35, 0.35),):
                w = [(D[0] + r * math.sin(s + t + math.pi / 2), D[1] + r * math.cos(s + t + math.pi / 2)) for r, t in ((0.036, a), (0.044, a), (0.045, 0), (0.044, b), (0.036, b))]
                ei.prism(bm, w, 0.233, 0.292)
        ring(bm, polar(*D, lambda a: 0.044), polar(*D, lambda a: 0.016), 0.288, 0.294)
        ei.rod(bm, (D[0] - 0.040, yc, D[1]), (D[0] + 0.040, yc, D[1]), 0.0045, 12)
    bpy.data.objects["Differential"].data.name = "Differential_L3"
    make("Differential", "Clutch_Gearbox", steel, "Opened cage: crown wheel with 73 teeth carries the shaft of the two small bevel gears.", crown)
    for s, n in ((1, "left"), (-1, "right")):
        def side(bm):
            bevel(bm, (D[0], yc, D[1]), (0, s, 0), 0.0165, 0.0075, 14, 0.0205)
            ei.rod(bm, (D[0], yc + s * 0.016, D[1]), (D[0], yc + s * 0.016 + (0.115 if s > 0 else -0.080), D[1]), 0.0125, 20)
        make(f"Differential_side_gear_{n}", "Clutch_Gearbox", metal, f"bevel gear that turns the {n} drive shaft", side)
        make(f"Differential_pinion_{n}", "Clutch_Gearbox", brass, "small bevel gear: stands still in the cage when the car goes straight, rolls when one wheel turns faster",
             lambda bm: bevel(bm, (D[0], yc, D[1]), (s, 0, 0), 0.0215, 0.0098, 10, 0.0155))

    # ------------------------------------------------------------------ insides of the electric machines and pumps
    # alternator further forward, power steering pump out of the place where the photos show the compressor
    def shift(rx, d):
        for q in bpy.data.objects:
            if re.match(rx, q.name):
                q.matrix_world = Matrix.Translation(d) @ q.matrix_world
                q["Moved_mechanisms"] = "place corrected according to photos 17, 30, 31, 34"

    def drag(name, at, d, reach):
        """Take the end of a hose or cable along with the part it is fixed to."""
        q = bpy.data.objects.get(name)
        if not q:
            return
        inv, k = q.matrix_world.inverted(), q.matrix_world
        for sp in q.data.splines:
            for pt in (sp.bezier_points if sp.type == "BEZIER" else sp.points):
                w = k @ pt.co.to_3d()
                f = max(0.0, 1 - (w - Vector(at)).length / reach) ** 0.7
                n = inv @ (w + Vector(d) * f)
                if sp.type == "BEZIER":
                    e = n - pt.co
                    pt.co, pt.handle_left, pt.handle_right = n, pt.handle_left + e, pt.handle_right + e
                else:
                    pt.co = (*n, pt.co[3])
    if not bpy.data.objects["Alternator"].get("Moved_mechanisms"):        # once only
        shift(r"^Alternator", (0.035, 0, 0))
        drag("Cable_alternator", (0.445, -0.133, 0.415), (0.035, 0, 0), 0.25)
        shift(r"^(Power_steering_pump|Pulley_power_steering_pump)$", (0.040, 0, -0.300))
        for n in ("Power_steering_hose_intake", "Power_steering_hose_pressure", "Power_steering_hose_return"):
            drag(n, (0.390, -0.237, 0.55), (0.040, 0, -0.300), 0.30)
    SA = (0.370, 0.290)
    m = 2 * math.hypot(SA[0] - CX, SA[1] - CZ) / 110

    def ringgear(bm):
        pts = []
        for k in range(94):
            for f, h in ((-0.30, -1.15), (-0.17, 0.0), (-0.09, 0.95), (0.09, 0.95), (0.17, 0.0), (0.30, -1.15)):
                a, q = 2 * math.pi * (k + f) / 94, 47 * m + h * m
                pts.append((CX + q * math.sin(a), CZ + q * math.cos(a)))
        ring(bm, pts, polar(CX, CZ, lambda a: 0.130, len(pts)), 0.1065, 0.1185)
    make("Flywheel_ring_gear", "Clutch_Gearbox", steel, "toothed ring on the flywheel, the starter turns it", ringgear, "Damaged teeth: grinding noise when starting.")

    def armature(bm):
        ei.rod(bm, (SA[0], -0.038, SA[1]), (SA[0], 0.120, SA[1]), 0.005, 12)
        ring(bm, polar(*SA, lambda a: 0.024 - 0.002 * (math.cos(14 * a) > 0.6), 112), polar(*SA, lambda a: 0.004, 112), -0.015, 0.045)
        ring(bm, polar(*SA, lambda a: 0.013), polar(*SA, lambda a: 0.004), -0.034, -0.018)
    make("Starter_armature", "Electrics", copper, "rotor of the starter motor with its winding and commutator", armature, "Worn brushes: the starter only clicks or turns slowly.")
    make("Starter_pinion", "Electrics", metal, "small gear that the solenoid pushes into the flywheel ring while starting",
         lambda bm: gb.gear(bm, SA, 0.086, 16, m, 0.006))

    AA = (0.430, 0.380)

    def rotor(bm):
        ei.rod(bm, (AA[0], -0.258, AA[1]), (AA[0], -0.150, AA[1]), 0.008, 14)
        for y0, y1, p in ((-0.236, -0.206, 0), (-0.196, -0.166, math.pi / 6)):
            ring(bm, polar(*AA, lambda a: 0.041 if math.cos(6 * (a + p)) > -0.2 else 0.026, 144), polar(*AA, lambda a: 0.007, 144), y0, y1)
        ei.rod(bm, (AA[0], -0.206, AA[1]), (AA[0], -0.196, AA[1]), 0.034, 32)
    make("Alternator_rotor", "Electrics", copper, "electromagnet that turns inside the winding and makes current", rotor, "Worn brushes or regulator: battery lamp, voltage below 13.5 V.")

    def impeller(bm):
        ei.rod(bm, (0.150, -0.222, 0.465), (0.150, -0.204, 0.465), 0.006, 12)
        ei.rod(bm, (0.150, -0.2145, 0.465), (0.150, -0.2115, 0.465), 0.028, 32)
        for k in range(6):
            pts = []
            for r, w in ((0.007, 0), (0.017, 0.35), (0.028, 0.60)):
                a = k * math.pi / 3 + w
                pts.append((0.150 + r * math.sin(a), 0.465 + r * math.cos(a)))
            pts += [(x + 0.0022, z + 0.0012) for x, z in reversed(pts)]
            ei.prism(bm, pts, -0.2115, -0.2015)
    make("Water_pump_impeller", "Cooling", alu, "vaned wheel that pushes the coolant round", impeller, "Loose or corroded impeller: the engine overheats although the belt turns.")

    def fuelrotor(bm):
        P = (-2.050, 0.150)
        ei.lathe(bm, [(0.004, 0), (0.017, 0.004), (0.017, 0.045), (0.004, 0.050)], (*P, 0.275), (0, 0, 1), 24)
        ei.lathe(bm, [(0.018, 0), (0.018, 0.004)], (*P, 0.262), (0, 0, 1), 24)
        for k in range(12):
            a = k * math.pi / 6
            ei.rod(bm, (P[0] + 0.017 * math.cos(a), P[1] + 0.017 * math.sin(a), 0.264), (P[0] + 0.022 * math.cos(a), P[1] + 0.022 * math.sin(a), 0.264), 0.0018, 6)
    make("Fuel_pump_rotor", "Fuel_Intake", copper, "electric motor and impeller inside the fuel pump module", fuelrotor)

    # ------------------------------------------------------------------ brakes
    for s, w in ((1, "FL"), (-1, "FR")):
        make(f"Caliper_piston_{w}", "Brakes", metal, "piston of the front brake: fluid pushes it against the inner pad, the floating caliper pulls the outer pad",
             lambda bm: ei.rod(bm, (-0.102, s * 0.694, 0.348), (-0.102, s * 0.7235, 0.348), 0.024, 28),
             "Seized piston: the wheel gets hot, the car pulls to one side.")
    BY, BZ = 0.207, 0.630

    def diaphragm(bm):
        ei.lathe(bm, [(0.103, 0), (0.103, 0.003), (0.070, 0.010), (0.024, 0.012), (0.024, 0.050), (0.008, 0.052), (0.008, 0.115)], (-0.232, BY, BZ), (1, 0, 0), 40)
        ei.rod(bm, (-0.232, BY, BZ), (-0.300, BY, BZ), 0.006, 12)
    make("Brake_booster_diaphragm", "Brakes", black, "diaphragm with push rod: vacuum in front and air behind it help the foot", diaphragm,
         "Torn diaphragm: hard pedal, hissing, unsteady idle.")

    # ------------------------------------------------------------------ air conditioning, heating
    AC, PS, TW = (0.390, 0.540), (0.430, 0.225), (0.185, 0.505)
    PHOTO = "photos of the car 2026-12-20 (nos. 17, 18, 29, 30, 31, 34)"

    def belt(bm, circles, y0, y1):
        q = sorted({(round(x + r * math.sin(a), 6), round(z + r * math.cos(a), 6)) for x, z, r in circles for a in (2 * math.pi * k / 90 for k in range(90))})

        def half(seq):
            h = []
            for p in seq:
                while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                    h.pop()
                h.append(p)
            return h[:-1]
        pts = half(q) + half(q[::-1])
        inner = []
        for k in range(len(pts)):
            a, b = Vector(pts[k - 1]), Vector(pts[(k + 1) % len(pts)])
            t = (b - a).normalized()
            inner.append(tuple(Vector(pts[k]) + Vector((-t.y, t.x)) * 0.0035))
        ring(bm, pts, inner, y0, y1)
        print("BELT", round(sum((Vector(pts[k]) - Vector(pts[k - 1])).length for k in range(len(pts))), 3), "m")
    rubber = c.material("Rubber")
    make("Accessory_belt_alternator", "Engine", rubber, "3-rib belt, about 750 mm: crankshaft and alternator only",
         lambda bm: belt(bm, [(CX, CZ, 0.0625), (*AA, 0.0305)], -0.268, -0.257),
         "Cracked or slack: squeal after start, battery lamp, falling voltage.")
    make("Accessory_belt", "Engine", rubber, "4-rib belt, 1538-1540 mm in catalogues: crankshaft, power steering pump and air conditioning compressor.",
         lambda bm: belt(bm, [(CX, CZ, 0.0625), (*PS, 0.0605), (*AC, 0.0595), (*TW, 0.0325)], -0.286, -0.272))
    make("Pulley_crankshaft", "Engine", steel, "Two grooved tracks: the inner one for the alternator belt, the outer one for the long belt.",
         lambda bm: ei.lathe(bm, [(0.020, 0), (0.058, 0), (0.060, 0.002), (0.060, 0.013), (0.050, 0.0135), (0.050, 0.015), (0.060, 0.0155), (0.060, 0.030), (0.045, 0.032), (0.020, 0.032)],
                             (CX, -0.255, CZ), (0, -1, 0), 48))
    make("Tensioner_wheel_accessory", "Engine", metal, "smooth wheel that tightens the long belt; its real place is not known",
         lambda bm: ring(bm, polar(*TW, lambda a: 0.029), polar(*TW, lambda a: 0.006), -0.287, -0.271), "Worn bearing: humming or rattling from the belt side.")

    def compressor(bm):
        ei.lathe(bm, [(0.030, 0), (0.046, 0.004), (0.050, 0.030), (0.050, 0.075), (0.047, 0.080), (0.047, 0.150), (0.036, 0.158)], (AC[0], -0.262, AC[1]), Y, 40)
        for a in (0.4, 1.7, 3.5, 4.8):                               # lugs for the bolts
            x, z = AC[0] + 0.052 * math.sin(a), AC[1] + 0.052 * math.cos(a)
            ei.rod(bm, (x, -0.235, z), (x, -0.215, z), 0.010, 14)
        box(bm, (AC[0] - 0.024, -0.135, AC[1] + 0.036), (AC[0] + 0.030, -0.106, AC[1] + 0.056))
    o = make("Aircon_compressor", "Cooling", alu, "squeezes the refrigerant gas; the 4-rib belt drives it. High at the front of the engine under the front edge of the filter cover.", compressor,
             "Leaking shaft seal: weak cooling, oily dirt around the compressor.")
    o["source"], o["level"] = PHOTO + ": place relative to the engine and arrangement; inner shape estimated", 3
    o = make("Aircon_compressor_connector", "Cooling", black, "plug of the compressor", lambda bm: box(bm, (AC[0] - 0.012, -0.185, AC[1] + 0.046), (AC[0] + 0.008, -0.150, AC[1] + 0.066)))
    o["source"], o["level"] = PHOTO, 3
    make("Aircon_compressor_pulley", "Cooling", steel, "always turns with the belt",
         lambda bm: ring(bm, polar(*AC, lambda a: 0.057), polar(*AC, lambda a: 0.030), -0.294, -0.268))
    make("Aircon_clutch_plate", "Cooling", metal, "electromagnet pulls it to the pulley when cooling is wanted; only then the compressor turns",
         lambda bm: ring(bm, polar(*AC, lambda a: 0.048 - 0.012 * (math.cos(3 * a) > 0.75), 120), polar(*AC, lambda a: 0.006, 120), -0.3000, -0.2965))

    def swash(bm):
        ei.rod(bm, (AC[0], -0.300, AC[1]), (AC[0], -0.120, AC[1]), 0.007, 14)
        ei.lathe(bm, [(0.036, -0.003), (0.036, 0.003)], (AC[0], -0.185, AC[1]), (0.0, 1.0, 0.36), 32)
    make("Aircon_swash_plate", "Cooling", metal, "slanted disc on the compressor shaft, it moves the small pistons to and fro", swash)

    def condenser(bm):
        for k in range(17):
            z = 0.300 + k * 0.021
            box(bm, (0.699, -0.250, z), (0.709, 0.250, z + 0.011))
        for y in (-0.262, 0.250):
            box(bm, (0.698, y, 0.290), (0.710, y + 0.012, 0.655))
    make("Aircon_condenser", "Cooling", alu, "in front of the radiator: hot refrigerant gives off heat and turns liquid", condenser, "Stone damage: refrigerant leaks out.")
    make("Aircon_evaporator", "Cooling", alu, "cold refrigerant boils here and cools the air for the cabin; water from the air drips under the car",
         lambda bm: [box(bm, (-0.760, -0.200 + 0.009 * k, 0.580), (-0.620, -0.195 + 0.009 * k, 0.780)) for k in range(6)])
    make("Aircon_expansion_valve", "Cooling", alu, "narrow passage: behind it the pressure drops and the refrigerant gets cold", lambda bm: box(bm, (-0.335, -0.350, 0.742), (-0.300, -0.312, 0.780)))
    for n, r, pts, note in (
        ("Aircon_hose_suction", 0.0095, [(AC[0] - 0.012, -0.118, AC[1] + 0.056), (AC[0] + 0.020, -0.122, AC[1] + 0.090), (AC[0] + 0.037, -0.145, AC[1] + 0.110), (AC[0] + 0.042, -0.184, AC[1] + 0.120), (0.400, -0.270, 0.690), (0.310, -0.370, 0.660), (0.220, -0.400, 0.640), (0.195, -0.395, 0.618)], "thick hose: cold low-pressure gas from the aluminium bottle back to the compressor; ends measured on photos"),
        ("Aircon_hose_discharge", 0.006, [(AC[0] + 0.022, -0.118, AC[1] + 0.056), (AC[0] + 0.050, -0.120, AC[1] + 0.075), (AC[0] + 0.071, -0.140, AC[1] + 0.078), (0.500, -0.220, 0.590), (0.600, -0.290, 0.590), (0.704, -0.262, 0.620)], "thin pipe: hot high-pressure gas to the condenser; the far end is estimated"),
        ("Aircon_pipe_liquid", 0.005, [(0.704, -0.262, 0.320), (0.640, -0.330, 0.330), (0.480, -0.420, 0.420), (0.250, -0.440, 0.700), (0.050, -0.370, 0.790), (-0.150, -0.345, 0.785), (-0.300, -0.340, 0.765)], "thin pipe: liquid refrigerant from the condenser to the bulkhead; route estimated"),
        ("Aircon_pipe_cabin", 0.006, [(-0.335, -0.330, 0.760), (-0.450, -0.320, 0.755), (-0.560, -0.240, 0.740), (-0.620, -0.185, 0.730)], "cold refrigerant to the evaporator"),
    ):
        make(n, "Cooling", hose, note, lambda bm: pipe(bm, pts, r))["centre_line"] = [x for q in smooth(pts) for x in q]
    old = bpy.data.objects.get("Aircon_piping_low_pressure")         # replaced by Aircon_hose_suction with measured ends
    if old:
        bpy.data.objects.remove(old)
    make("Heater_core", "Cooling", alu, "small radiator for the cabin, hot coolant flows through it all the time",
         lambda bm: [box(bm, (-0.725, -0.105 + 0.012 * k, 0.540), (-0.590, -0.099 + 0.012 * k, 0.720)) for k in range(9)],
         "Sweet smell and misted windows: the core leaks. Cold cabin: the core is blocked.")

    def blower(bm):
        P = (-0.700, -0.310)
        ei.lathe(bm, [(0.064, 0), (0.064, 0.003)], (*P, 0.640), (0, 0, 1), 36)
        ei.lathe(bm, [(0.020, 0), (0.020, 0.030)], (*P, 0.640), (0, 0, 1), 20)
        for k in range(28):
            a = 2 * math.pi * k / 28
            u = Vector((math.cos(a), math.sin(a), 0))
            t = Vector((-u.y, u.x, 0))
            p0, p1 = Vector((*P, 0.642)) + u * 0.052, Vector((*P, 0.642)) + u * 0.064 + t * 0.006
            v = [bm.verts.new(q + Vector((0, 0, h)) + u * o) for h in (0, 0.060) for o in (0, 0.0012) for q in (p0, p1)]
            for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
                bm.faces.new([v[i] for i in f])
    make("Blower_wheel", "Cooling", black, "cabin fan behind the glove box", blower, "Works only at the highest speed: burnt resistor of the fan.")

    # ------------------------------------------------------------------ cabin electronics
    make("Control_unit_body", "Electrics", black, "body control unit: indicators, wipers, central locking and the immobiliser",
         lambda bm: box(bm, (-0.835, 0.040, 0.620), (-0.795, 0.170, 0.730)))
    make("Immobiliser_aerial", "Electrics", copper, "coil round the ignition lock that reads the chip in the key",
         lambda bm: ring(bm, [(x, z) for x, z in polar(0, 0, lambda a: 0.027, 40)], [(x, z) for x, z in polar(0, 0, lambda a: 0.022, 40)], -0.004, 0.004),
         "Key not recognised: the engine starts for a moment or not at all, immobiliser lamp flashes.")
    me = bpy.data.objects["Immobiliser_aerial"].data
    me.transform(Matrix.Translation((-1.163, 0.451, 0.845)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    make("Airbag_control_unit", "Electrics", alu, "watches for a crash with an acceleration sensor", lambda bm: box(bm, (-1.090, -0.050, 0.330), (-0.990, 0.050, 0.370)))
    make("Airbag_driver", "Interior", black, "folded bag with a gas generator in the steering wheel. Never open or measure it: it can fire",
         lambda bm: ei.lathe(bm, [(0.050, 0), (0.058, 0.010), (0.050, 0.040)], (-1.318, 0.371, 0.938), (0.871, -0.05, -0.489), 28))
    make("Airbag_passenger", "Interior", black, "folded bag above the glove box", lambda bm: box(bm, (-1.060, -0.540, 0.860), (-0.950, -0.300, 0.940)))
    make("Horn", "Electrics", black, "sounds when the button is pressed",
         lambda bm: ei.lathe(bm, [(0.020, 0), (0.040, 0.012), (0.042, 0.026), (0.020, 0.036)], (0.600, -0.360, 0.400), (1, 0, 0), 28))
    # colours seen on the photos of the car; the rest of the model keeps the diagram colours of its systems
    look = {"Photo_black_plastic": ((0.045, 0.045, 0.048, 1), 0, 0.62, r"^(Air_filter_(?!element)|Intake_(plenum|runner|snorkel|inlet|tongue)|Fusebox_engine|Pulley_power|Bracket_oil|Oil_filler_neck|Cover_timing|HT_boot|Expansion_tank_cap|Cap_expansion|Cap_reservoir)"),
            "Photo_yellow": ((0.95, 0.62, 0.01, 1), 0, 0.4, r"^(Cap_oil_filler_neck|Dipstick_oil_grip)"),
            "Photo_battery_grey": ((0.42, 0.46, 0.49, 1), 0, 0.5, r"^Battery$"),
            "Photo_terminal_red": ((0.60, 0.03, 0.03, 1), 0, 0.5, r"^Cover_terminal_plus"),
            "Photo_tank_yellowish": ((0.62, 0.56, 0.30, 1), 0, 0.45, r"^(Expansion_tank|Power_steering_reservoir)$"),
            "Photo_tank_white": ((0.66, 0.66, 0.58, 1), 0, 0.45, r"^Reservoir_brake_fluid"),
            "Photo_cast_grey": ((0.27, 0.27, 0.26, 1), 0.5, 0.6, r"^(Bracket_mount_engine|Mount_engine|Aircon_compressor$|ECU)"),
            "Photo_aluminium": ((0.72, 0.73, 0.75, 1), 0.8, 0.35, r"^(Aircon_(receiver|piping|pipe|hose_disch)|Throttle_body)"),
            "Photo_rubber": ((0.03, 0.03, 0.03, 1), 0, 0.75, r"^(Aircon_hose_suction|Hose_|HT_lead|Accessory_belt|Timing_belt|Power_steering_hose|Breather|LPG_(hose|small|breather))")}
    for n, (rgba, me_, ro, rx) in look.items():
        mt = c.material(n, rgba, metallic=me_, roughness=ro)
        for q in bpy.data.objects:
            if re.match(rx, q.name) and hasattr(q.data, "materials"):
                q.data = q.data.copy() if q.data.users > 1 else q.data
                q.data.materials.clear()
                q.data.materials.append(mt)
                q["colour"] = "from photos of the car"
    bpy.context.view_layer.update()
    print("MECHANISMS done: reverse idler axis %.4f %.4f, starter module %.5f" % (*ia, m))


if __name__ == "__main__":
    apply()
    if "--save" in sys.argv:
        bpy.ops.wm.save_mainfile()
