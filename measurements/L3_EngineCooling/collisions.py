import bpy, sys, os
from mathutils.bvhtree import BVHTree
from mathutils import Vector
ROOT = "E:/GitHub/dacia-logan-model"
MINE = {"Engine", "Cooling"}
extra = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=ROOT + "/parts/EngineCooling_L3.blend")
mine = [o for o in bpy.data.objects if o.type in {"MESH","CURVE"}]
others = []
def load(path, skip):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.collections = [n for n in src.collections if n not in skip]
    for col in dst.collections:
        if col is None: continue
        bpy.context.scene.collection.children.link(col)
        for o in col.all_objects:
            if o.type in {"MESH","CURVE"}: others.append((o, col.name, os.path.basename(path)))
load(ROOT + "/dacia-logan.blend", MINE | {"Dacia_Logan"})
for p in extra:
    load(ROOT + "/" + p, MINE)
superseded = {col.split(".")[0] for o, col, f in others if f != "dacia-logan.blend"}
others = [t for t in others if not (t[2] == "dacia-logan.blend" and t[1] in superseded)]
dg = bpy.context.evaluated_depsgraph_get()
def tree(o):
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    vs = [ev.matrix_world @ v.co for v in me.vertices]; ps = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    if not vs: return None, None
    lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
    return BVHTree.FromPolygons(vs, ps), (lo, hi)
T = {o.name: tree(o) for o in mine}
res = []
for o, col, f in others:
    t2, b2 = tree(o)
    if t2 is None: continue
    for n, (t1, b1) in T.items():
        if t1 is None: continue
        if any(b1[1][i] < b2[0][i] or b2[1][i] < b1[0][i] for i in range(3)): continue
        ov = t1.overlap(t2)
        if ov: res.append((n, o.name.split(".")[0], col.split(".")[0], f, len(ov)))
os.makedirs(ROOT + "/measurements/L3_EngineCooling", exist_ok=True)
with open(ROOT + "/measurements/L3_EngineCooling/collisions.csv", "w", encoding="utf-8") as fh:
    fh.write("muj_dil;foreign_dil;system;file;pocet_protnutych_trojuhelniku\n")
    for r in sorted(res): fh.write(";".join(map(str, r)) + "\n")
for r in sorted(res): print("COLLISIONS", *r)
print("KOLIZI", len(res))
