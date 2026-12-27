"""Level 1: chassis group of the Dacia Logan II - front axle, rear axle, brakes, steering, wheels.

Builds only the collections Front_axle, Rear_axle, Brakes, Steering, Wheels.
Every part is its own object with the right outline and an estimated size, split
into its main sub-parts; sizes are generic small-car estimates (no catalogue yet),
positions follow INTERFACES.md (wheel centres, servo, power-steering pump, tank,
exhaust). Every object carries system/level/source/note and Czech "faults".

Run:  blender -b --factory-startup --python scripts/Chassis_L1.py
Out:  parts/Chassis_L1.blend, renders/Chassis_L1.png, renders/Chassis_L1_underside.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
GROUP = ("Front_axle", "Rear_axle", "Brakes", "Steering", "Wheels")
S_EST = ("L1 estimate: usual layout of a small car with McPherson struts at the front and a torsion beam at the "
         "rear (Renault/Dacia B0 platform), dimensions without a catalogue")
S_IF = "INTERFACES.md (fixed interface point between groups)"

R = c.WHEEL_RADIUS
FY = c.TRACK_FRONT / 2
RY = c.TRACK_REAR / 2
RX = -c.WHEELBASE
ET = 0.040                      # rim offset from the task brief (5.0-6.0Jx15 ET40)
HUB_F = FY + ET                 # wheel mounting face |y|
HUB_R = RY + ET
SIDES = ((1, "L"), (-1, "R"))   # +Y = left = driver side (LHD)

c.reset_scene()
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
mats["tyre"] = c.material("Wheel_tyre", (0.04, 0.04, 0.04, 1.0), roughness=0.8)
mats["rim"] = c.material("Wheel_rim", (0.42, 0.43, 0.45, 1.0), metallic=0.6, roughness=0.4)
mats["spring"] = c.material("Spring", (0.75, 0.80, 0.30, 1.0))
mats["rubber"] = c.material("Rubber", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mats["piping"] = c.material("Brake_piping", (0.95, 0.55, 0.20, 1.0), metallic=0.5)
mats["hand_cable"] = c.material("Cable_handbrake", (0.95, 0.85, 0.15, 1.0))
mats["hose_ps"] = c.material("Power_steering_hose", (0.15, 0.15, 0.35, 1.0))


def put(obj, system, note="", faults="", source=S_EST):
    c.tag(obj, system, 1, source, note, faults)
    return obj


def rod(name, p1, p2, r, system, mat=None, seg=16):
    """Cylinder from point p1 to point p2."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    for v in bm.verts:
        v.co = rot @ v.co + (p1 + p2) / 2
    return c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])


def box(name, center, size, system, mat=None):
    return c.box(name, center, size, cols[system], mat or mats[system])


def cyl(name, center, r, depth, system, mat=None, axis="Y"):
    return c.cylinder(name, center, r, depth, cols[system], mat or mats[system], axis=axis)


def tube(name, pts, r, system, mat=None):
    return c.tube(name, pts, r, cols[system], mat or mats[system], smooth=False)


def ys(s, y):
    return s * y


# --- Wheels -------------------------------------------------------------------------------
for x, yc, tg in ((0.0, FY, "F"), (RX, RY, "R")):
    for s, sn in SIDES:
        n = tg + sn
        put(cyl(f"Tyre_{n}", (x, s * yc, R), R, c.TYRE_WIDTH, "Wheels", mats["tyre"]), "Wheels",
            "185/65 R15 tyre as a cylinder (the car's size)",
            "Tyre age (DOT on the sidewall), sidewall cracks, edge wear = wheel alignment.")
        put(cyl(f"Wheel_rim_{n}", (x, s * (yc + 0.005), R), c.RIM_DIAMETER / 2, 0.16, "Wheels", mats["rim"]),
            "Wheels", "15\" steel wheel as a cylinder",
            "Bent wheel: steering wheel vibration at a certain speed.")

# --- Front axle -----------------------------------------------------------------------
put(box("Subframe", (-0.05, 0.0, 0.19), (0.50, 0.84, 0.06), "Front_axle"), "Front_axle",
    "subframe (crossmember) under the engine carries the arms, anti-roll bar and rack",
    "Subframe bent after an impact from below: wheel alignment is off.")
put(tube("Anti_roll_bar", [(-0.26, 0.55, 0.22), (-0.28, 0.30, 0.22), (-0.28, -0.30, 0.22),
                          (-0.26, -0.55, 0.22)], 0.010, "Front_axle"), "Front_axle",
    "torsional anti-roll bar behind the subframe", "Worn mounting rubbers: creaking, knocking.")
for s, sn in SIDES:
    n = "F" + sn
    put(rod(f"Damper_front_{n}", (0.0, s * 0.615, 0.35), (0.0, s * 0.585, 0.66), 0.028,
            "Front_axle"), "Front_axle", "McPherson strut housing",
        "Leaked damper: bouncing, tapping, longer braking distance.")
    put(rod(f"Damper_rod_front_{n}", (0.0, s * 0.585, 0.66), (0.0, s * 0.565, 0.84), 0.011,
            "Front_axle"), "Front_axle", "piston_rod")
    put(cyl(f"Spring_front_{n}", (0.0, s * 0.577, 0.735), 0.075, 0.19, "Front_axle",
            mats["spring"], axis="Z"), "Front_axle", "spring as a cylinder",
        "Broken spring end: knocking, the car sits lower on one side.")
    put(rod(f"Cup_spring_front_{n}", (0.0, s * 0.587, 0.63), (0.0, s * 0.586, 0.64), 0.080,
            "Front_axle"), "Front_axle", "lower spring seat")
    put(rod(f"Upper_mount_{n}", (0.0, s * 0.565, 0.84), (0.0, s * 0.563, 0.87), 0.065,
            "Front_axle", mats["rubber"]), "Front_axle", "top mount with bearing",
        "Knocking at the top, clicking when turning the steering wheel.")
    put(box(f"Steering_knuckle_{n}", (-0.01, s * 0.68, 0.30), (0.10, 0.06, 0.30), "Front_axle"),
        "Front_axle", "steering knuckle as a block", "Bent steering knuckle after an impact to the wheel.")
    put(cyl(f"Bearing_front_{n}", (0.0, s * 0.715, R), 0.036, 0.037, "Front_axle"),
        "Front_axle", "wheel bearing in the steering knuckle", "Humming that rises with speed.")
    put(cyl(f"Hub_front_{n}", (0.0, s * 0.745, R), 0.030, 0.04, "Front_axle"),
        "Front_axle", "hub")
    put(cyl(f"Flange_hub_{n}", (0.0, s * (HUB_F - 0.012), R), 0.060, 0.012, "Front_axle"),
        "Front_axle", "hub flange")
    put(rod(f"Lower_arm_{n}", (0.0, s * 0.68, 0.15), (-0.05, s * 0.37, 0.19), 0.025,
            "Front_axle"), "Front_axle", "lower arm as a rod",
        "Worn bushings: knocking, wandering under braking.")
    put(rod(f"Bushing_arm_front_{n}", (0.13, s * 0.37, 0.19), (0.07, s * 0.37, 0.19), 0.025,
            "Front_axle", mats["rubber"]), "Front_axle", "front bushing of the arm")
    put(rod(f"Bushing_arm_rear_{n}", (-0.22, s * 0.38, 0.17), (-0.22, s * 0.38, 0.22), 0.030,
            "Front_axle", mats["rubber"]), "Front_axle", "rear bushing of the arm")
    put(cyl(f"Ball_joint_{n}", (0.0, s * 0.68, 0.15), 0.022, 0.04, "Front_axle", axis="Z"),
        "Front_axle", "lower ball joint", "Knocking from below, wheel play.")
    put(rod(f"Link_rod_anti_roll_bar_{n}", (-0.20, s * 0.55, 0.17), (-0.26, s * 0.55, 0.22), 0.008,
            "Front_axle"), "Front_axle", "anti-roll bar link", "Light knocking over bumps.")
    put(box(f"Bush_anti_roll_bar_{sn}", (-0.28, s * 0.25, 0.22), (0.04, 0.04, 0.04), "Front_axle",
            mats["rubber"]), "Front_axle", "anti-roll bar rubber mounting")

    # --- front brakes
    put(cyl(f"Brake_disc_{n}", (0.0, s * (HUB_F - 0.015), R), 0.120, 0.030, "Brakes"), "Brakes",
        "disc, estimated 240 mm", "Run-out disc: pulsing in the steering wheel when braking.")
    put(box(f"Caliper_{n}", (-0.10, s * 0.74, R + 0.06), (0.10, 0.08, 0.06), "Brakes"), "Brakes",
        "floating caliper behind the axle", "Seized caliper: the wheel heats up, the car pulls.")
    put(box(f"Bracket_caliper_{n}", (-0.09, s * 0.72, R + 0.055), (0.13, 0.01, 0.04), "Brakes"), "Brakes",
        "caliper carrier")
    for dy, lbl in ((-0.025, "inner"), (0.005, "outer")):
        put(box(f"Brake_pad_{lbl}_{n}", (-0.095, s * (HUB_F - 0.015 + dy), R + 0.055),
                (0.11, 0.015, 0.05), "Brakes", mats["rubber"]), "Brakes", "brake_pad",
            "Worn pads: squealing, grinding.")
    put(tube(f"Brake_hose_{n}", [(-0.05, s * 0.56, 0.58), (-0.08, s * 0.65, 0.45),
                                     (-0.10, s * 0.71, R + 0.08)], 0.005, "Brakes", mats["rubber"]),
        "Brakes", "flexible hose to the caliper", "Cracked hose: soft pedal.")
    put(box(f"Sensor_ABS_{n}", (-0.06, s * 0.66, 0.36), (0.02, 0.02, 0.05), "Brakes"), "Brakes",
        "wheel speed sensor", "ABS warning light.")

    # --- steering
    put(rod(f"Tie_rod_{n}", (-0.20, s * 0.37, 0.30), (-0.18, s * 0.56, 0.31), 0.008, "Steering"),
        "Steering", "tie rod", "Play in the steering wheel.")
    put(rod(f"Rod_end_{n}", (-0.18, s * 0.56, 0.31), (-0.13, s * 0.64, 0.33), 0.012, "Steering"),
        "Steering", "tie rod end with ball joint", "Knocking, the car wanders.")
    put(rod(f"Boot_seal_rack_{sn}", (-0.20, s * 0.29, 0.30), (-0.20, s * 0.37, 0.30), 0.025, "Steering",
            mats["rubber"]), "Steering", "rack bellows", "Torn bellows: water into the rack.")
    put(box(f"Clip_rack_{sn}", (-0.20, s * 0.20, 0.27), (0.05, 0.05, 0.04), "Steering"), "Steering",
        "rack mounting")

put(rod("Rack_steering", (-0.20, -0.29, 0.30), (-0.20, 0.29, 0.30), 0.025, "Steering"), "Steering",
    "rack housing with hydraulic cylinder", "Oil leak, knocking.")
put(rod("Pinion_steering", (-0.20, 0.27, 0.30), (-0.24, 0.29, 0.40), 0.030, "Steering"), "Steering",
    "pinion housing with the power steering valve (left-hand drive)")
put(rod("Intermediate_shaft_steering", (-0.25, 0.29, 0.42), (-0.58, 0.33, 0.52), 0.010, "Steering"), "Steering",
    "intermediate shaft from the bulkhead to the pinion")
put(cyl("Universal_joint_steering_lower", (-0.245, 0.29, 0.41), 0.02, 0.03, "Steering", axis="Z"), "Steering", "lower joint")
put(cyl("Universal_joint_steering_upper", (-0.57, 0.33, 0.52), 0.02, 0.03, "Steering", axis="X"), "Steering", "upper joint")
put(cyl("Power_steering_pump", (0.30, -0.30, 0.55), 0.055, 0.10, "Steering"), "Steering",
    "hydraulic power steering pump on the engine", "Squealing/whining when turning.", S_IF)
put(cyl("Power_steering_reservoir", (0.05, -0.55, 0.72), 0.045, 0.10, "Steering", axis="Z"), "Steering",
    "power steering fluid reservoir", "Dropping level = leak.")
put(tube("Power_steering_hose_pressure", [(0.30, -0.24, 0.55), (0.10, -0.20, 0.35), (-0.15, -0.10, 0.33),
                                       (-0.18, 0.20, 0.33), (-0.22, 0.29, 0.38)], 0.008, "Steering",
         mats["hose_ps"]), "Steering", "pressure hose", "Oil leak at the joint.")
put(tube("Power_steering_hose_return", [(-0.24, 0.31, 0.40), (-0.25, 0.0, 0.40), (0.0, -0.45, 0.55),
                                      (0.05, -0.55, 0.68)], 0.007, "Steering", mats["hose_ps"]),
    "Steering", "return hose")
put(tube("Power_steering_hose_intake", [(0.05, -0.55, 0.67), (0.20, -0.40, 0.60), (0.30, -0.35, 0.55)],
         0.008, "Steering", mats["hose_ps"]), "Steering", "suction hose from the reservoir")

# --- Rear axle + rear brakes ------------------------------------------------------------
PIV_X = -2.17
BEAM_X = -2.50
put(box("Rear_beam", (BEAM_X, 0.0, 0.28), (0.08, 1.16, 0.09), "Rear_axle"), "Rear_axle",
    "torsion beam (H axle)", "Crack at a weld (rare).")
for s, sn in SIDES:
    n = "R" + sn
    put(rod(f"Arm_rear_{sn}", (PIV_X, s * 0.60, 0.33), (RX, s * 0.62, 0.30), 0.03, "Rear_axle"),
        "Rear_axle", "trailing arm", "Bent arm after an impact to the wheel.")
    put(rod(f"Bushing_arm_{sn}", (PIV_X, s * 0.56, 0.33), (PIV_X, s * 0.64, 0.33), 0.035,
            "Rear_axle", mats["rubber"]), "Rear_axle", "arm bushing", "The rear end floats.")
    put(box(f"Mount_arm_rear_{sn}", (PIV_X, s * 0.60, 0.38), (0.09, 0.10, 0.06), "Rear_axle"),
        "Rear_axle", "bracket on the body")
    put(cyl(f"Pin_hub_{n}", (RX, s * 0.735, R), 0.018, 0.08, "Rear_axle"), "Rear_axle",
        "rear wheel stub axle")
    put(cyl(f"Spring_rear_{sn}", (-2.58, s * 0.52, 0.385), 0.060, 0.23, "Rear_axle",
            mats["spring"], axis="Z"), "Rear_axle", "spring as a cylinder", "Broken spring.")
    put(cyl(f"Cup_spring_rear_{sn}", (-2.58, s * 0.52, 0.265), 0.065, 0.01, "Rear_axle",
            axis="Z"), "Rear_axle", "lower spring seat on the axle")
    put(rod(f"Damper_rear_{sn}", (-2.72, s * 0.60, 0.24), (-2.72, s * 0.58, 0.52), 0.022,
            "Rear_axle"), "Rear_axle", "rear damper", "The rear end bounces.")
    put(rod(f"Damper_rod_rear_{sn}", (-2.72, s * 0.58, 0.52), (-2.72, s * 0.57, 0.72), 0.008,
            "Rear_axle"), "Rear_axle", "piston_rod")

    put(cyl(f"Brake_drum_{n}", (RX, s * (HUB_R - 0.03), R), 0.115, 0.06, "Brakes"), "Brakes",
        "drum, estimated 230 x 60", "Rusted drum, weak handbrake.")
    put(cyl(f"Shield_brake_{n}", (RX, s * (HUB_R - 0.065), R), 0.115, 0.004, "Brakes"), "Brakes",
        "brake backing plate")
    put(cyl(f"Brake_wheel_cylinder_{n}", (RX, s * (HUB_R - 0.05), R + 0.08), 0.012, 0.06, "Brakes", axis="X"),
        "Brakes", "wheel cylinder", "Fluid leak, greasy shoes.")
    for z0, lbl in ((0.04, "front"), (-0.04, "rear")):
        put(box(f"Brake_shoe_{lbl}_{n}", (RX + z0 * 2, s * (HUB_R - 0.04), R), (0.02, 0.04, 0.17), "Brakes",
                mats["rubber"]), "Brakes", "brake_shoe", "Worn linings: weak handbrake.")
    put(tube(f"Brake_hose_{n}", [(-2.40, s * 0.45, 0.36), (-2.46, s * 0.55, 0.32),
                                     (-2.50, s * 0.60, 0.30)], 0.005, "Brakes", mats["rubber"]),
        "Brakes", "rear hose", "Cracked hose.")
    put(box(f"Sensor_ABS_{n}", (RX - 0.05, s * 0.70, R + 0.06), (0.02, 0.02, 0.04), "Brakes"), "Brakes",
        "rear wheel speed sensor", "ABS warning light.")

# --- Brakes: hydraulics and handbrake ----------------------------------------------------------
put(cyl("Brake_booster", (-0.45, 0.36, 0.72), 0.115, 0.18, "Brakes", axis="X"), "Brakes",
    "vacuum booster, centre and diameter from the interface", "Hissing, hard pedal.", S_IF)
put(rod("Brake_master_cylinder", (-0.36, 0.36, 0.72), (-0.20, 0.36, 0.72), 0.022, "Brakes"), "Brakes",
    "tandem master cylinder", "Sinking pedal.")
put(box("Reservoir_brake_fluid", (-0.28, 0.36, 0.80), (0.10, 0.08, 0.07), "Brakes"), "Brakes",
    "brake fluid reservoir", "Dropping level = pads or a leak.")
put(box("ABS_unit", (-0.25, 0.55, 0.55), (0.12, 0.12, 0.12), "Brakes"), "Brakes",
    "ABS hydraulic unit with control unit", "ABS warning light.")
for k, y in ((1, 0.35), (2, 0.37)):
    put(tube(f"Brake_piping_HV_ABS_{k}", [(-0.25, y, 0.71), (-0.25, 0.50, 0.60)], 0.003, "Brakes",
             mats["piping"]), "Brakes", "pipe master cylinder - ABS")
put(tube("Brake_piping_FL", [(-0.22, 0.58, 0.58), (-0.05, 0.58, 0.58)], 0.003, "Brakes",
         mats["piping"]), "Brakes", "pipe to the front left")
put(tube("Brake_piping_FR", [(-0.26, 0.52, 0.52), (-0.35, 0.0, 0.50), (-0.25, -0.56, 0.58),
                                (-0.05, -0.56, 0.58)], 0.003, "Brakes", mats["piping"]), "Brakes",
    "pipe to the front right")
for sn, s in (("L", 1), ("R", -1)):
    put(tube(f"Brake_piping_R{sn}", [(-0.28, 0.54, 0.52), (-0.50, 0.48, 0.20), (-2.30, 0.48, 0.22),
                                        (-2.40, s * 0.45, 0.36)], 0.003, "Brakes", mats["piping"]),
        "Brakes", "pipes to the rear under the floor", "Corrosion of the pipes under the floor.")
put(tube("Cable_handbrake_primarni", [(-1.30, 0.0, 0.30), (-1.35, 0.10, 0.20), (-1.55, 0.10, 0.19)],
         0.004, "Brakes", mats["hand_cable"]), "Brakes", "cable/rod from the lever to the equaliser")
put(box("Equaliser_handbrake", (-1.56, 0.10, 0.19), (0.03, 0.08, 0.02), "Brakes"), "Brakes",
    "equaliser with adjusting nut")
for sn, s in (("L", 1), ("R", -1)):
    put(tube(f"Cable_handbrake_{sn}", [(-1.58, 0.10 + s * 0.03, 0.19), (-1.68, s * 0.45, 0.20),
                                         (-2.10, s * 0.56, 0.25), (RX - 0.05, s * 0.69, R - 0.08)],
             0.004, "Brakes", mats["hand_cable"]), "Brakes", "rear handbrake cable", "Rusted cable.")

for o in list(bpy.data.objects):
    if o.name.startswith("_"):
        bpy.data.objects.remove(o)
c.save(os.path.join(ROOT, "parts", "Chassis_L1.blend"))
counts = {n: len(cols[n].objects) for n in GROUP}
print("Chassis L1 OK", counts, "total", sum(counts.values()))
c.preview(os.path.join(ROOT, "renders", "Chassis_L1.png"))
c.preview(os.path.join(ROOT, "renders", "Chassis_L1_underside.png"), view=(0.6, -1.0, -0.6))
