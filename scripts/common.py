"""Shared helpers for the Dacia Logan model scripts.

Car: Dacia Logan MCV II estate (K52, 2014), engine Renault D4F 732/734
1.2 16V 1149 cm3, 55 kW, factory petrol + LPG, Euro 5, tyres 185/65 R15.

Coordinate system (all scripts): metres, X = forward (front of car is +X),
Y = left, Z = up. Origin = ground point under the centre of the FRONT axle.
Rear axle is at X = -WHEELBASE.

Every system lives in its own collection named after SYSTEMS keys, so the
assembled file can show/hide/explode whole systems. Which group script owns
which system: GROUPS below; STAV.md "Kdo co vlastni" lists the interfaces.
"""
import bpy
import bmesh
from mathutils import Vector

# --- Reference dimensions (sources: reference/celek.csv, STAV.md "Zdroje") ---
# The car is a Logan MCV II (estate, K52). Dacia handbook Sandero_2_-_993-8_FRA.pdf,
# "Dimensions (3/3)" p. 6.8 (Logan MCV): 0.818 + 2.634 + 1.042 = 4.494, width 1.994 with
# mirrors, track 1.497/1.486, height 1.519 without roof bars, 1.550 with roof bars (empty).
WHEELBASE = 2.634          # handbook p. 6.8; auto-data.net, Top Gear MCV 1.2 16V
LENGTH = 4.494             # handbook p. 6.8 (Top Gear 4492)
WIDTH = 1.733              # without mirrors (auto-data.net)
HEIGHT = 1.519             # roof, without roof bars (handbook p. 6.8)
HEIGHT_RAILS = 1.550       # with roof bars (handbook p. 6.8); whether the real car has them is unverified
FRONT_OVERHANG = 0.818     # handbook p. 6.8
REAR_OVERHANG = LENGTH - WHEELBASE - FRONT_OVERHANG
TRACK_FRONT = 1.493        # largus.fr Logan II 1.2 16v 75ch (handbook p. 6.8 says 1497/1486; within 10 mm, kept)
TRACK_REAR = 1.476
TYRE_WIDTH = 0.185         # 185/65 R15 (the car's size)
WHEEL_DIAMETER = 15 * 0.0254 + 2 * 0.65 * TYRE_WIDTH   # 0.622 m
WHEEL_RADIUS = WHEEL_DIAMETER / 2
RIM_DIAMETER = 15 * 0.0254
GROUND_CLEARANCE = 0.155   # largus.fr Logan II 2014 (sedan figure; MCV not found)

# Colour per system, so a part's system is readable at a glance.
SYSTEMS = {
    "Karoserie":        (0.25, 0.40, 0.70, 0.40),  # the real car is blue; see-through to show what is inside
    "Skla":             (0.60, 0.75, 0.85, 0.30),
    "Interier":         (0.20, 0.20, 0.22, 1.0),
    "Osvetleni":        (1.00, 0.95, 0.80, 1.0),
    "Motor":            (0.75, 0.25, 0.20, 1.0),
    "Chlazeni":         (0.20, 0.45, 0.85, 1.0),
    "Palivo_Sani":      (0.90, 0.65, 0.10, 1.0),
    "LPG":              (0.95, 0.45, 0.05, 1.0),
    "Zapalovani":       (0.95, 0.90, 0.20, 1.0),
    "Rizeni_motoru":    (0.10, 0.85, 0.95, 1.0),   # ECU, sensors, wiring, connectors: the stalling suspects
    "Elektrika":        (0.70, 0.70, 0.15, 1.0),
    "Spojka_Prevodovka": (0.55, 0.35, 0.70, 1.0),
    "Vyfuk":            (0.45, 0.30, 0.20, 1.0),
    "Predni_naprava":   (0.25, 0.65, 0.35, 1.0),
    "Zadni_naprava":    (0.20, 0.55, 0.50, 1.0),
    "Brzdy":            (0.85, 0.20, 0.45, 1.0),
    "Rizeni":           (0.40, 0.60, 0.20, 1.0),
    "Kola":             (0.08, 0.08, 0.08, 1.0),
}

# Which group script builds which system collections (assemble.py checks nobody else does).
GROUPS = {
    "Karoserie": ["Karoserie", "Skla", "Interier", "Osvetleni"],
    "Pohon": ["Motor", "Chlazeni", "Palivo_Sani", "LPG", "Zapalovani", "Rizeni_motoru",
              "Elektrika", "Spojka_Prevodovka", "Vyfuk"],
    "Podvozek": ["Predni_naprava", "Zadni_naprava", "Brzdy", "Rizeni", "Kola"],
}

# L3 is built per work package, so several agents can refine in parallel without sharing a
# file: scripts/<Package>_L3.py writes parts/<Package>_L3.blend holding only these systems.
PACKAGES = {
    "MotorChlazeni": ["Motor", "Chlazeni"],
    "PalivoLPG": ["Palivo_Sani", "LPG"],
    "ZapalovaniElektrika": ["Zapalovani", "Elektrika"],
    "RizeniMotoru": ["Rizeni_motoru"],
    "PrevodovkaVyfuk": ["Spojka_Prevodovka", "Vyfuk"],
    "PredniNaprava": ["Predni_naprava", "Rizeni"],
    "ZadekBrzdyKola": ["Zadni_naprava", "Brzdy", "Kola"],
    "KaroserieSkla": ["Karoserie", "Skla"],
    "InterierSvetla": ["Interier", "Osvetleni"],
}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"


def collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    return col


def material(name, rgba=None, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    rgba = rgba or SYSTEMS.get(name, (0.8, 0.8, 0.8, 1.0))
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if rgba[3] < 1.0:
        bsdf.inputs["Alpha"].default_value = rgba[3]
        try:
            mat.surface_render_method = "BLENDED"
        except (AttributeError, TypeError):
            pass
    mat.diffuse_color = rgba
    return mat


def tag(obj, system, level, source, note="", poruchy=""):
    """Record what a part is, so STAV.md can be checked against the file.

    poruchy: Czech, typical faults of this part and the symptoms they give (every part
    that can fail gets it; the stalling suspects in most detail).
    """
    obj["system"] = system
    obj["level"] = level          # 0 = hrubý blok ... 4 = změřeno na autě
    obj["source"] = source
    obj["note"] = note
    obj["poruchy"] = poruchy


def link(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def mesh_from_bmesh(name, bm, col, mat=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def box(name, center, size, col, mat=None, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(center)
    obj = mesh_from_bmesh(name, bm, col, mat)
    if bevel:
        m = obj.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 3
    return obj


def cylinder(name, center, radius, depth, col, mat=None, axis="Y", segments=32):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments,
                          radius1=radius, radius2=radius, depth=depth)
    rot = {"X": ((0, 0, 1), (0, 1, 0), (-1, 0, 0)),
           "Y": ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
           "Z": None}[axis]
    for v in bm.verts:
        c = v.co.copy()
        if rot:
            c = Vector((sum(rot[0][i] * c[i] for i in range(3)),
                        sum(rot[1][i] * c[i] for i in range(3)),
                        sum(rot[2][i] * c[i] for i in range(3))))
        v.co = c + Vector(center)
    obj = mesh_from_bmesh(name, bm, col, mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def tube(name, pts, radius, col, mat=None, smooth=True):
    """Pipe, hose, cable or rod along control points (NURBS passes near the points)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS" if smooth and len(pts) > 2 else "POLY")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1.0)
    if sp.type == "NURBS":
        sp.order_u = 3
        sp.use_endpoint_u = True
        sp.resolution_u = 12
    obj = bpy.data.objects.new(name, cu)
    col.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def save(path):
    bpy.ops.wm.save_as_mainfile(filepath=path)


def preview(path, size=900, view=(1.0, -1.25, 0.55), only=None, distance=3.1, hide=()):
    """Workbench render framing everything visible (or only the named objects/collections).

    only: iterable of objects to frame (default: all meshes and curves).
    hide: collection names hidden for this render (e.g. ("Karoserie", "Skla") to see inside).
    """
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_WORKBENCH"
    except TypeError:
        pass
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.render.resolution_x = size
    scene.render.resolution_y = int(size * 0.62)
    scene.render.film_transparent = False
    hidden = []
    for name in hide:
        col = bpy.data.collections.get(name)
        if col:
            for o in col.all_objects:
                if o is not None and not o.hide_render:
                    o.hide_render = True
                    hidden.append(o)
    objs = list(only) if only else [o for o in scene.objects
                                    if o.type in {"MESH", "CURVE"} and not o.hide_render]
    pts = [o.matrix_world @ Vector(b) for o in objs for b in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centre = (lo + hi) / 2
    radius = (hi - lo).length / 2
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam)
    d = Vector(view).normalized()
    cam.location = centre + d * radius * distance
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = 50
    cam_data.clip_end = 1000
    scene.camera = cam
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for o in hidden:
        o.hide_render = False
