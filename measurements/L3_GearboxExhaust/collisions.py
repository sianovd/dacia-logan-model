"""Clash check of parts/GearboxExhaust_L3.blend against the rest of the car.

Loads dacia-logan.blend, swaps in every other package's parts/<Package>_L3.blend that exists, drops the
old Clutch_Gearbox / Exhaust, appends this package and reports BVH overlaps (mine x others) plus the
minimum clearance of the exhaust to selected neighbours.
Run: blender -b dacia-logan.blend --python measurements/L3_GearboxExhaust/collisions.py
"""
import glob, os, sys
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import common as c
MINE = c.PACKAGES["GearboxExhaust"]

def drop(sysname):
    col = bpy.data.collections.get(sysname)
    if col:
        for o in list(col.all_objects):
            bpy.data.objects.remove(o)
        bpy.data.collections.remove(col)

def load(f, systems):
    with bpy.data.libraries.load(f, link=False) as (src, dst):
        dst.collections = [s for s in systems if s in src.collections]
    for col in dst.collections:
        bpy.context.scene.collection.children.link(col)

for pkg, systems in c.PACKAGES.items():
    f = os.path.join(ROOT, "parts", f"{pkg}_L3.blend")
    if pkg == "GearboxExhaust" or not os.path.exists(f):
        continue
    for s in systems: drop(s)
    load(f, systems)
    print("CLASH replaced by", os.path.basename(f))
for s in MINE: drop(s)
load(os.path.join(ROOT, "parts", "GearboxExhaust_L3.blend"), MINE)

dg = bpy.context.evaluated_depsgraph_get()
def bvh(o):
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); ev.to_mesh_clear()
    t = BVHTree.FromBMesh(bm); bm.free(); return t
mine, other = [], []
for o in bpy.data.objects:
    if o.type not in {"MESH", "CURVE"}: continue
    sysn = o.users_collection[0].name if o.users_collection else ""
    (mine if sysn in MINE else other).append(o)
tm = {o.name: bvh(o) for o in mine}
to = {o.name: bvh(o) for o in other}
def box(o):
    p = [o.matrix_world @ Vector(b) for b in o.bound_box]
    return [min(q[i] for q in p) for i in range(3)], [max(q[i] for q in p) for i in range(3)]
bo = {o.name: box(o) for o in other}
n = 0
seen = set()
for o in mine:
    lo, hi = box(o)
    for q in other:
        l2, h2 = bo[q.name]
        if any(hi[i] < l2[i] - 0.01 or h2[i] < lo[i] - 0.01 for i in range(3)): continue
        if tm[o.name].overlap(to[q.name]):
            n += 1
            print(f"CLASH {o.name} ({o.users_collection[0].name}) x {q.name} ({q.users_collection[0].name})"); seen.add(q.name)
print("CLASH total", n)
if "--bbox" in sys.argv:
    for nm in sorted(seen):
        lo, hi = bo[nm]
        print("BBOX", nm, [round(v, 3) for v in lo], [round(v, 3) for v in hi])
    for o in other:
        if o.users_collection[0].name in ("Ignition",) or o.name.startswith(("Console", "Link", "Cable_handbrake")):
            lo, hi = bo[o.name]; print("ZAP", o.name, [round(v, 3) for v in lo], [round(v, 3) for v in hi])
if "--near" in sys.argv:
    want = sys.argv[sys.argv.index("--near") + 1].split(",")
    for o in mine:
        if o.name not in want: continue
        for q in other:
            ev = q.evaluated_get(dg); me = ev.to_mesh()
            P = [q.matrix_world @ v.co for v in me.vertices]; ev.to_mesh_clear()
            Q = [p for p in P if tm[o.name].find_nearest(p, 0.025)[0] is not None]
            if Q:
                print("NEAR", o.name, q.name, len(Q), "x", round(min(p.x for p in Q),3), round(max(p.x for p in Q),3),
                      "y", round(min(p.y for p in Q),3), round(max(p.y for p in Q),3),
                      "z", round(min(p.z for p in Q),3), round(max(p.z for p in Q),3))
