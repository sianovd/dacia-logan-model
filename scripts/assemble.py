"""Assemble dacia-logan.blend from the best available part file per system.

Part files: parts/<Group>_L<n>.blend for L1-L2, parts/<Package>_L3.blend for L3
(common.PACKAGES), L0 is parts/L0_rough.blend. Each holds
one collection per system named after common.SYSTEMS. For every system the
file with the highest level that contains that collection wins, so a newer
detailed part replaces the coarse one without touching anything else.
Only the orchestrating session runs this script; group agents do not.

Run:  blender -b --factory-startup --python scripts/assemble.py
Out:  dacia-logan.blend, renders/assembly*.png, prints which level each system uses,
      FOREIGN when a group file carries a system another group owns (common.GROUPS),
      DUPLICATE when two systems hold the same part name.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
OWNERS = {}
for table in (c.GROUPS, c.PACKAGES):
    for g, systems in table.items():
        for s in systems:
            OWNERS.setdefault(s, set()).add(g)


def level_of(path):
    m = re.search(r"_L(\d+)\.blend$", os.path.basename(path))
    return int(m.group(1)) if m else 0


def group_of(path):
    m = re.match(r"^([A-After-z]+)_L\d+\.blend$", os.path.basename(path))
    return m.group(1) if m and (m.group(1) in c.GROUPS or m.group(1) in c.PACKAGES) else None


files = sorted(glob.glob(os.path.join(ROOT, "parts", "*.blend")), key=level_of)
best = {}
for f in files:
    with bpy.data.libraries.load(f) as (src, _):
        names = list(src.collections)
    g = group_of(f)
    for sysname in c.SYSTEMS:
        if sysname not in names:
            continue
        if g and g not in OWNERS[sysname]:
            print(f"FOREIGN {os.path.basename(f)} contains {sysname} (owned by {sorted(OWNERS[sysname])}), ignored")
            continue
        if level_of(f) >= best.get(sysname, (None, -1))[1]:
            best[sysname] = (f, level_of(f))

c.reset_scene()
car = c.collection("Dacia_Logan")
for sysname in c.SYSTEMS:
    if sysname not in best:
        print("MISSING", sysname)
        continue
    f, lvl = best[sysname]
    with bpy.data.libraries.load(f, link=False) as (src, dst):
        dst.collections = [sysname]
    col = dst.collections[0]
    car.children.link(col)
    levels = {}
    for o in col.all_objects:
        levels[o.get("level", "?")] = levels.get(o.get("level", "?"), 0) + 1
    print(f"SYSTEM {sysname}: from {os.path.basename(f)} ({len(col.all_objects)} objects, levels {levels})")

# Two groups building the same part shows up as Name + Name.001 after append.
for obj in bpy.data.objects:
    m = re.match(r"^(.*)\.\d{3}$", obj.name)
    if m and m.group(1) in bpy.data.objects:
        other = bpy.data.objects[m.group(1)]
        print(f"DUPLICATE {m.group(1)}: {other.users_collection[0].name} and {obj.users_collection[0].name}")

# L4: corrections from photos of the real car (scripts/Photos_L4.py, photos/).
import Photos_L4  # noqa: E402

Photos_L4.apply()

# Working inside of the engine (crank throws, rods, cams, valves), also used by simulation/.
import Engine_internals  # noqa: E402

Engine_internals.apply()
import Gearbox_internals  # noqa: E402

Gearbox_internals.apply()
import Mechanisms  # noqa: E402

Mechanisms.apply()

c.save(os.path.join(ROOT, "dacia-logan.blend"))
R = os.path.join(ROOT, "renders")
c.preview(os.path.join(R, "assembly.png"))
c.preview(os.path.join(R, "assembly_without_body.png"), hide=("Body", "Glass", "Interior"))
def centre_x(o):
    xs = [(o.matrix_world @ __import__("mathutils").Vector(b)).x for b in o.bound_box]
    return (min(xs) + max(xs)) / 2


# Engine bay = powertrain parts whose centre lies ahead of the firewall (long fuel/LPG lines excluded).
engine_bay = [o for n in c.GROUPS["Powertrain"] if bpy.data.collections.get(n)
              for o in bpy.data.collections[n].all_objects
              if o.type in {"MESH", "CURVE"} and centre_x(o) > -0.6 and o.dimensions.x < 1.5]
if engine_bay:
    c.preview(os.path.join(R, "assembly_engine_bay.png"), only=engine_bay, distance=2.2,
              view=(1.0, -0.9, 0.9), hide=("Body", "Glass"))
