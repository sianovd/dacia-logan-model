"""Level 0: the whole Dacia Logan MCV II estate as coarse blocks, one collection per system.

Run:  blender -b --factory-startup --python scripts/L0_hruby.py
Out:  parts/L0_hruby.blend, renders/L0_hruby.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
SRC = "L0 odhad z celkovych rozmeru Logan II (reference/celek.csv)"

c.reset_scene()
cols = {name: c.collection(name) for name in c.SYSTEMS}
mats = {name: c.material(name) for name in c.SYSTEMS}


def put(obj, system, note="", poruchy=""):
    c.tag(obj, system, 0, SRC, note, poruchy)
    return obj


def box(name, system, center, size, note="", poruchy="", bevel=0.0):
    return put(c.box(name, center, size, cols[system], mats[system], bevel=bevel), system, note, poruchy)


def extruded_profile(name, pts, half_width, col, mat):
    """Side profile (x, z) extruded symmetrically across Y."""
    bm = bmesh.new()
    left = [bm.verts.new((x, half_width, z)) for x, z in pts]
    right = [bm.verts.new((x, -half_width, z)) for x, z in pts]
    bm.faces.new(left)
    bm.faces.new(list(reversed(right)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((left[i], left[j], right[j], right[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return c.mesh_from_bmesh(name, bm, col, mat)


# --- Karoserie: estate (MCV) = lower body + long greenhouse to the tailgate -------------------------
fx = c.FRONT_OVERHANG
rx = -(c.WHEELBASE + c.REAR_OVERHANG)
lower = [(fx, 0.25), (fx + 0.01, 0.55), (fx - 0.10, 0.78), (-0.55, 0.95),
         (-2.85, 1.00), (rx + 0.06, 1.02), (rx, 0.60), (rx + 0.05, 0.28)]
body = extruded_profile("Karoserie_spodek", lower, c.WIDTH / 2, cols["Karoserie"], mats["Karoserie"])
cabin = [(-0.55, 0.95), (-1.30, 1.47), (-2.45, c.HEIGHT), (-3.50, 1.47), (rx + 0.06, 1.02)]
greenhouse = extruded_profile("Karoserie_kabina", cabin, 0.68, cols["Skla"], mats["Skla"])
for i, x in enumerate((0.0, -c.WHEELBASE)):
    cutter = c.cylinder(f"_arch{i}", (x, 0, c.WHEEL_RADIUS), c.WHEEL_RADIUS + 0.05,
                        c.WIDTH + 0.2, cols["Karoserie"], axis="Y")
    mod = body.modifiers.new(f"Podbeh{i}", "BOOLEAN")
    mod.object = cutter
    mod.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter)
put(body, "Karoserie", "jeden blok bez dveri a panelu")
put(greenhouse, "Skla", "kabina jako jeden pruhledny klin")

# --- Kola a brzdy -----------------------------------------------------------------
for name, x, track in (("PL", 0.0, c.TRACK_FRONT), ("PP", 0.0, -c.TRACK_FRONT),
                       ("ZL", -c.WHEELBASE, c.TRACK_REAR), ("ZP", -c.WHEELBASE, -c.TRACK_REAR)):
    y = track / 2
    w = c.cylinder(f"Kolo_{name}", (x, y, c.WHEEL_RADIUS), c.WHEEL_RADIUS, c.TYRE_WIDTH,
                   cols["Kola"], mats["Kola"], axis="Y")
    put(w, "Kola", "185/65 R15; valec bez disku")
    br = c.cylinder(f"Brzda_{name}", (x, y - (0.06 if y > 0 else -0.06), c.WHEEL_RADIUS),
                    0.13 if x == 0 else 0.11, 0.03, cols["Brzdy"], mats["Brzdy"], axis="Y")
    put(br, "Brzdy", "predni kotouc / zadni buben jako valec")

# --- Pohon: D4F 1.2 16V napric, rozvody vpravo (-Y), prevodovka vlevo (+Y) -------
box("Motor_blok_hlava", "Motor", (0.30, -0.12, 0.55), (0.30, 0.44, 0.50),
    "D4F 1.2 16V jako kvadr", bevel=0.02)
box("Prevodovka", "Spojka_Prevodovka", (0.22, 0.30, 0.45), (0.30, 0.32, 0.32),
    "JH3 5st. vlevo od motoru", bevel=0.02)
box("Chladic", "Chlazeni", (0.72, 0.0, 0.50), (0.04, 0.62, 0.40))
box("Vzduchovy_filtr", "Palivo_Sani", (0.30, -0.05, 0.88), (0.30, 0.40, 0.10),
    "skrin filtru nad motorem")
box("Palivova_nadrz", "Palivo_Sani", (-2.05, 0.0, 0.32), (0.45, 0.85, 0.22),
    "pod zadnimi sedadly, 50 l (overi Pohon)", bevel=0.03)
lpg = c.cylinder("LPG_nadrz", (-3.20, 0.0, 0.42), 0.30, 0.24, cols["LPG"], mats["LPG"], axis="Z")
put(lpg, "LPG", "toroidni nadrz v miste rezervy v kufru")
box("LPG_reduktor", "LPG", (0.45, -0.45, 0.70), (0.12, 0.10, 0.10), "odparovac/reduktor v motorovem prostoru")
box("Zapalovaci_civka", "Zapalovani", (0.30, -0.40, 0.85), (0.08, 0.10, 0.10),
    "civkovy blok na hlave, kabely ke svickam",
    "Vlhkost a prasklá izolace: vynechávání pod zátěží, kontrolka motoru, horší za mokra.")
box("ECU", "Rizeni_motoru", (0.35, 0.55, 0.70), (0.20, 0.05, 0.15), "ridici jednotka motoru, poloha odhad")
box("Baterie", "Elektrika", (0.40, 0.55, 0.62), (0.24, 0.18, 0.19), "vlevo v motorovem prostoru")
path = [Vector(p) for p in ((0.50, -0.10, 0.45), (0.50, -0.05, 0.22), (0.10, 0.0, 0.18),
                            (-1.50, 0.05, 0.18), (-3.20, 0.30, 0.22), (-3.45, 0.40, 0.25))]
vy = c.tube("Vyfuk_trasa", path, 0.025, cols["Vyfuk"], mats["Vyfuk"], smooth=False)
put(vy, "Vyfuk", "trasa jako trubka")
for nm, x, ln, r in (("Katalyzator", 0.05, 0.30, 0.07), ("Koncovy_tlumic", -3.10, 0.45, 0.10)):
    y = 0.0 if x > 0 else 0.28
    put(c.cylinder(nm, (x, y, 0.20), r, ln, cols["Vyfuk"], mats["Vyfuk"], axis="X"), "Vyfuk")

# --- Podvozek -------------------------------------------------------------------
for s in (1, -1):
    st = c.cylinder(f"Tlumic_predni_{'L' if s > 0 else 'P'}", (0.0, s * 0.62, 0.55), 0.05, 0.55,
                    cols["Predni_naprava"], mats["Predni_naprava"], axis="Z")
    put(st, "Predni_naprava", "McPherson jako valec")
box("Zadni_naprava_pricka", "Zadni_naprava", (-2.45, 0.0, 0.28), (0.08, 1.25, 0.10),
    "torzni pricka (vlecna ramena chybi)")
box("Hreben_rizeni", "Rizeni", (-0.12, 0.0, 0.42), (0.07, 0.80, 0.07), "hrebenove rizeni s posilovacem")

# --- Interier ------------------------------------------------------------------
for nm, y in (("Sedadlo_ridic", 0.38), ("Sedadlo_spolujezdec", -0.38)):
    box(nm, "Interier", (-1.50, y, 0.55), (0.50, 0.50, 0.12))
    box(nm + "_operadlo", "Interier", (-1.75, y, 0.85), (0.10, 0.50, 0.60))
box("Zadni_lavice", "Interier", (-2.45, 0.0, 0.55), (0.48, 1.30, 0.12))
box("Palubni_deska", "Interier", (-0.75, 0.0, 0.88), (0.35, 1.40, 0.24))

# --- Osvetleni -----------------------------------------------------------------
for s in (1, -1):
    box(f"Svetlomet_{'L' if s > 0 else 'P'}", "Osvetleni", (fx - 0.07, s * 0.58, 0.68), (0.12, 0.40, 0.14))
    box(f"Zadni_svetlo_{'L' if s > 0 else 'P'}", "Osvetleni", (rx + 0.05, s * 0.62, 0.88), (0.08, 0.30, 0.14))

c.save(os.path.join(ROOT, "parts", "L0_hruby.blend"))
c.preview(os.path.join(ROOT, "renders", "L0_hruby.png"))
print("L0 OK", len(bpy.data.objects), "objects")
