"""Blender side of scripts/verify.py (renders from a photo camera, bbox export). Not saved: dacia-logan.blend is
only read. Usage is through verify.py."""
import importlib
import json
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index("--") + 1:]


def opt(name, default=None):
    return a[a.index(name) + 1] if name in a else default


for m in (opt("--module") or "").split(","):
    if m:
        mod = importlib.import_module(m)
        mod.apply()

if "--bbox" in a:
    bb = {}
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE", "EMPTY") or not o.bound_box:
            continue
        ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
        bb[o.name] = [[min(w[i] for w in ws) for i in range(3)], [max(w[i] for w in ws) for i in range(3)]]
    json.dump(bb, open(opt("--bbox"), "w", encoding="utf8"))
    print("VERIFY bbox", len(bb))
    sys.exit(0)

key = a[0]
pose = json.loads(opt("--pose"))
only = [s for s in (opt("--only") or "").split(",") if s]
hide = [s for s in (opt("--hide") or "").split(",") if s]
if "--hood" not in a:
    hide.append("Bonnet")
for o in bpy.data.objects:
    cols = [c.name for c in o.users_collection]
    if only and not any(o.name.startswith(p) or p in cols for p in only):
        o.hide_render = True
    if any(o.name.startswith(p) for p in hide):
        o.hide_render = True
sc = bpy.context.scene
cam = bpy.data.objects.new("_verification", bpy.data.cameras.new("_verification"))
sc.collection.objects.link(cam)
sc.camera = cam
w, h = pose["w"], pose["h"]
cam.data.sensor_fit = "HORIZONTAL" if w >= h else "VERTICAL"
cam.data.sensor_width = cam.data.sensor_height = 36
cam.data.lens = pose["f"] * 36 / max(w, h)
cam.data.clip_start = 0.02
cam.matrix_world = Matrix.Translation(pose["loc"]) @ Matrix(pose["rot"]).to_4x4()
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.color_type = "MATERIAL"
sc.display.shading.show_cavity = True
sc.render.resolution_x, sc.render.resolution_y = w // 2, h // 2
sc.render.filepath = opt("--file")
bpy.ops.render.render(write_still=True)
print("VERIFY render", key)
