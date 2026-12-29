"""Exports the assembled car for the browser simulation: simulation/model.js.

    blender -b dacia-logan.blend --python simulation/export_model.py

Shapes are only thinned where the eye cannot tell (cables, springs). Moving parts go out in their rest shape, the
page moves them. Centre lines of hoses, cables and pipes go out too, so that flow runs inside the real parts.
Nothing personal is exported: only shapes, part names, systems and colours."""
import base64
import json
import os
import re

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = re.compile(r"^(Label_engine|Battery_label_warnings)$")
KEEP = re.compile(r"^(Body|Glass|Wheels|Interior)$")
parts, mats, matkey, paths, real = [], [], {}, {}, []
P, N, I = [], [], []
nv = ni = 0


def material(o):
    m = o.active_material
    col, metal, rough = (0.6, 0.6, 0.6, 1.0), 0.0, 0.6
    if m:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
        if b:
            c = b.inputs["Base Color"].default_value
            col = (c[0], c[1], c[2], b.inputs["Alpha"].default_value)
            metal, rough = b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value
        else:
            col, metal, rough = tuple(m.diffuse_color), m.metallic, m.roughness
    k = tuple(round(v, 2) for v in (*col, metal, rough))
    if k not in matkey:
        matkey[k] = len(mats)
        mats.append(k)
    if m and m.name.startswith("Photo_") and matkey[k] not in real:
        real.append(matkey[k])                                      # colour seen on the photos of the car
    return matkey[k]


def origin(o):
    """Where the shape and place of the part come from: one letter, explained on the page. Never the source text itself."""
    s, lv = o.get("source") or "", o.get("level") or 1
    if re.match(r"^(Power_steering_pump|Pulley_power_steering_pump|Tensioner_wheel_accessory)$", o.name):
        return "u"                                                  # the place is not known at all
    if o.name.startswith("Accessory_belt"):
        return "k"
    if re.match(r"^(Piston|Ring_set|Connecting_rod|Crankshaft|Camshaft|Valves_|Springs_valve|Rocker_[ie]|Combustion|Port_)", o.name):
        return "v"                                                  # bore and stroke known, shape estimated
    if o.name.startswith("Aircon_compressor") and lv > 2:
        return "f"
    if lv == 4:
        return "p" if re.match(r"^(engine shift|moved with|gearbox shift|geometric)", s) else "b" if s.startswith("Bosch") else "f"
    if lv > 1:
        return "k"
    return "m" if "http" in s and not s.startswith("estimate") else "o"


def thin(pts, n=40):
    pts = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    t = np.linspace(0, s[-1], max(2, min(n, int(s[-1] / 0.02) + 2)))
    return [[round(float(np.interp(q, s, pts[:, k])), 4) for k in range(3)] for q in t]


def centre_line(o):
    cu = o.data
    keep = cu.bevel_depth, cu.extrude, cu.bevel_mode
    cu.bevel_depth = cu.extrude = 0
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = o.evaluated_get(dg).to_mesh()
    pts = [tuple(o.matrix_world @ v.co) for v in me.vertices]
    o.evaluated_get(dg).to_mesh_clear()
    cu.bevel_depth, cu.extrude = keep[0], keep[1]
    return pts


for o in sorted(bpy.data.objects, key=lambda q: (q.get("system", ""), q.name)):
    if o.type not in ("MESH", "CURVE") or SKIP.match(o.name):
        continue
    if o.type == "CURVE":
        if len(o.data.splines) == 1 and o.get("system") != "Body":
            q = centre_line(o)
            if len(q) > 1:
                paths[o.name] = thin(q)
        n = sum(len(s.points) or len(s.bezier_points) for s in o.data.splines)
        o.data.resolution_u = 1 if n > 24 else 4
        o.data.render_resolution_u = 0
        o.data.bevel_resolution = 1
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    limit = 6000 if KEEP.match(o.get("system", "")) else 1500
    if nt > limit and not o.get("Engine_internals") and o.type == "MESH":
        d = o.modifiers.new("thin", "DECIMATE")
        d.ratio = limit / nt
        dg.update()
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        nt = len(me.loop_triangles)
    if not nt:
        continue
    co = np.empty(len(me.vertices) * 3, "f4")
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    cn = np.empty(len(me.loops) * 3, "f4")
    me.corner_normals.foreach_get("vector", cn)
    cn = cn.reshape(-1, 3)
    lv = np.empty(len(me.loops), "i4")
    me.loops.foreach_get("vertex_index", lv)
    tri = np.empty(nt * 3, "i4")
    me.loop_triangles.foreach_get("loops", tri)
    if not o.get("Engine_internals"):               # moving parts of the engine stay in their rest shape
        M = np.array(o.matrix_world)
        co = co @ M[:3, :3].T + M[:3, 3]
        cn = cn @ np.linalg.inv(M[:3, :3])
        if np.linalg.det(M[:3, :3]) < 0:
            tri = tri.reshape(-1, 3)[:, ::-1].ravel()
    cn = cn / np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-9)
    q = np.round(cn * 15).astype("i4")              # coarse normal: joins corners that shade the same
    key = np.c_[lv, q]
    uq, first, inv = np.unique(key[tri], axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    loops = tri[first]
    v, nn = co[lv[loops]], cn[loops]
    assert len(v) < 65536, o.name
    lo, size = v.min(0), np.maximum(v.max(0) - v.min(0), 1e-6)
    P.append(np.round((v - lo) / size * 65535).astype("<u2"))
    N.append(np.round(nn * 127).astype("i1"))
    I.append(inv.astype("<u2"))
    row = [o.name, o.get("system", "?"), nv, len(v), ni, len(inv), [round(float(x), 5) for x in lo],
           [round(float(x), 6) for x in size], material(o), origin(o)]
    if o.get("centre_line"):
        q = np.array(o["centre_line"]).reshape(-1, 3)
        paths[o.name] = thin(q)
    if o.get("shaft_p0") is not None:
        row.append([round(x, 4) for x in (*o["shaft_p0"], *o["shaft_p1"])])
    parts.append(row)
    nv += len(v)
    ni += len(inv)
    ev.to_mesh_clear()

# pipes that are meshes: rings of vertices along the pipe
for n, ring in [(f"Intake_runner_{i}", 22) for i in range(1, 5)] + [("Front_pipe", 22), ("Middle_pipe", 16), ("Exhaust_rear_pipe", 16)]:
    o = bpy.data.objects[n]
    v = np.array([o.matrix_world @ q.co for q in o.data.vertices])
    paths[n] = thin(v[:len(v) // ring * ring].reshape(-1, ring, 3).mean(1), 60)

out = dict(parts=parts, mats=mats, real=real, paths=paths, nv=nv, ni=ni)
raw = np.concatenate(P).tobytes() + np.concatenate(I).tobytes() + np.concatenate(N).tobytes()
with open(os.path.join(HERE, "model.js"), "w", encoding="utf-8", newline="\n") as f:
    f.write("// Made by export_model.py from dacia-logan.blend. Do not edit.\nwindow.MODEL=" + json.dumps(out, separators=(",", ":")))
    f.write(';\nwindow.MODEL.data="' + base64.b64encode(raw).decode() + '";\n')
print("EXPORT parts", len(parts), "triangles", ni // 3, "vertices", nv, "materials", len(mats), "paths", len(paths),
      "MB", round(len(raw) * 4 / 3 / 1e6, 1))
