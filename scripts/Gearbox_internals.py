"""Working inside of the JH3 gearbox: shafts, five gear pairs, synchroniser sleeves, final drive.

assemble.py calls apply() after Engine_internals.apply(). L3 has only the case and a plain differential.

Ratios: 41/11, 43/21, 39/28, 35/34, 31/39 and final drive 73/16 are the usual JH3 set. They were checked on the
real car: revolutions against speed in the drive of 2026-12-25 give 3rd 55, 4th 40.7 and 5th 31.4 rpm per km/h;
this set gives 54.9, 40.6 and 31.4 with a rolling circumference of 1.93 m. 1st and 2nd were not checked.
Shaft positions, tooth shape and gear widths are ESTIMATES that fit the case. Reverse is not modelled.

Run alone:  blender -b dacia-logan.blend --python scripts/Gearbox_internals.py -- --save
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402
import Engine_internals as ei  # noqa: E402

INPUT = (0.220, 0.360)
DIFF = (0.040, 0.260)
CENTRES = 0.107                                   # input to output shaft
_L = math.hypot(INPUT[0] - DIFF[0], INPUT[1] - DIFF[1])
OUTPUT = tuple(DIFF[i] + (INPUT[i] - DIFF[i]) * (_L - CENTRES) / _L for i in (0, 1))
GEARS = [(11, 41, 0.318), (21, 43, 0.346), (28, 39, 0.374), (34, 35, 0.402), (39, 31, 0.440)]   # driving, driven, Y
FINAL = (16, 73, 0.225)
SLEEVES = {"1_2": 0.332, "3_4": 0.388, "5": 0.4255}
EST = "estimate that fits the case (JH3 tooth counts, see scripts/Gearbox_internals.py)"


def gear(bm, axis, y, z, module, w=0.007, phase=0.0, hole=0.0):
    pts = []
    r = z * module / 2
    for k in range(z):
        for f, h in ((-0.30, -1.15), (-0.17, 0.0), (-0.09, 0.95), (0.09, 0.95), (0.17, 0.0), (0.30, -1.15)):
            a = 2 * math.pi * (k + f + phase) / z
            q = r + h * module
            pts.append((axis[0] + q * math.sin(a), axis[1] + q * math.cos(a)))
    ei.prism(bm, pts, y - w, y + w)


def apply():
    steel, metal = c.material("Steel_dark"), c.material("Metal")
    brass = c.material("Synchro_brass", (0.80, 0.60, 0.22, 1.0), metallic=0.8, roughness=0.35)

    def make(name, fn, mat, note, faults=""):
        o = ei.build(name, fn, mat, note, EST, faults=faults)
        if o.get("system") == "Engine":                 # ei.build puts new parts into Engine
            o["system"] = "Clutch_Gearbox"
            c.link(o, bpy.data.collections["Clutch_Gearbox"])
        return o

    def shaft_in(bm):
        ei.rod(bm, (INPUT[0], 0.128, INPUT[1]), (INPUT[0], 0.455, INPUT[1]), 0.0105, 24)
        for a, b, y in GEARS:
            gear(bm, INPUT, y, a, 2 * CENTRES / (a + b))
    make("Gearbox_input_shaft", shaft_in, steel, "input shaft on the crankshaft axis, splined into the clutch disc; carries the five driving gears")

    def shaft_out(bm):
        ei.rod(bm, (OUTPUT[0], 0.205, OUTPUT[1]), (OUTPUT[0], 0.455, OUTPUT[1]), 0.012, 24)
        gear(bm, OUTPUT, FINAL[2], FINAL[0], 2 * (_L - CENTRES) / sum(FINAL[:2]), 0.011)
        for y in SLEEVES.values():
            ei.rod(bm, (OUTPUT[0], y - 0.004, OUTPUT[1]), (OUTPUT[0], y + 0.004, OUTPUT[1]), 0.026, 32)
    make("Gearbox_output_shaft", shaft_out, steel, "output shaft with the final-drive pinion (16 teeth) and the synchroniser hubs")

    for i, (a, b, y) in enumerate(GEARS, 1):
        make(f"Gearbox_gear_{i}", lambda bm: gear(bm, OUTPUT, y, b, 2 * CENTRES / (a + b), phase=0.5), metal,
             f"driven gear {i} ({b} teeth, ratio {b / a:.3f}): always turns with the input shaft, drives the output shaft only when its sleeve is engaged")
    for k, y in SLEEVES.items():
        def sleeve(bm):
            ei.rod(bm, (OUTPUT[0], y - 0.0035, OUTPUT[1]), (OUTPUT[0], y + 0.0035, OUTPUT[1]), 0.033, 36)
        make(f"Gearbox_sleeve_{k}", sleeve, brass, f"synchroniser sleeve of gear {k.replace('_', ' and ')}: slides sideways and locks a driven gear to the shaft",
             "Worn synchromesh: the gear grates when changing, first when cold.")

    def diff(bm):
        gear(bm, DIFF, FINAL[2], FINAL[1], 2 * (_L - CENTRES) / sum(FINAL[:2]), 0.010, 0.5)
        ei.lathe(bm, [(0.030, 0), (0.046, 0.006), (0.046, 0.045), (0.030, 0.060)], (DIFF[0], 0.236, DIFF[1]), (0, 1, 0), 28)
        ei.rod(bm, (DIFF[0], 0.200, DIFF[1]), (DIFF[0], 0.390, DIFF[1]), 0.0135, 20)
    make("Differential", diff, steel, "Crown wheel 73 teeth; the cage hides the bevel gears that let the wheels turn at different speeds.")
    bpy.context.view_layer.update()
    print("GEARBOX_INTERNALS done: output shaft at %.3f / %.3f" % OUTPUT)


if __name__ == "__main__":
    apply()
    if "--save" in sys.argv:
        bpy.ops.wm.save_mainfile()
