# L3 BodyGlass – body and glass (Logan MCV II K8/K52, 2013–2016 pre-facelift)

Script `scripts/BodyGlass_L3.py` → `parts/BodyGlass_L3.blend` (collections Body, Glass),
reference `reference/L3_BodyGlass.csv`, measurements `measurements/L3_BodyGlass/` (32/32 OK),
previews `renders/BodyGlass_L3*.png` (overall, side, rear_34, front, top, underside, scuttle, bulkhead, doors, boot).

## Object counts and levels (L2 → L3)

| System | before (Body_L2.py) | after (L3) |
| --- | --- | --- |
| Body | 56 (9× 2, 47× 1) | 105 (6× 3, 48× 2, 51× 1) |
| Glass | 15 (3× 2, 12× 1) | 17 (11× 2, 6× 1) |

Level 3 = repair detail + key position from a source; 2 = dimension/position from a source; 1 = estimate.
The source of each part is in the `source` property, faults in `faults`.

## Sources

- Dacia handbook (Sandero_2_-_993-8_FRA.pdf, p. 6.8, Logan MCV): length 4494, overhangs 818/1042, wheelbase 2634,
  width with mirrors 1994, height 1519 / 1550 with rails.
- Logan MCV II side view (getoutlines 24254 / the-blueprints 58097), scale from the wheelbase: 1053 px = 2634 mm
  (2.50 mm/px), ground y 621, wheel centres px 413/1466. Taken from it: door lines, pillars, glass, bonnet, bumpers,
  tailgate, lamps. Accuracy estimated at ±30–40 mm (the drawing is not a photo of the actual car).
- renaultbook.ru (Logan II/MCV II): panel gap table (bonnet/grille 19, bonnet/wing 3.5, doors 4, door/roof
  17.5, tailgate/bumper 6, spoiler/roof 5, lamp/body side 1.3, fuel filler flap 3.5), pages on the bonnet,
  doors and tailgate (connectors in the tailgate, door check strap, harness boot), bonnet lock tightening torque 21 Nm.
- cars-data.com: loading edge height 600 mm.
- Wipers: 560/510 (wiperblades.co.uk), rear 290 (Bosch H840, halfords).
- Positions of openings and mountings from the finished parts of the other packages (`parts/*_L3.blend`, 2026-12-13).

## Parts

### Frame, floor, tunnel (level 1, position from INTERFACES.md)
- **Floor_front** (Z 0.22), **Floor_rear** (step X −1.80, raised floor underside Z 0.445), **Floor_boot**
  (Z 0.50), **Tunnel** (Y ±0.15, roof Z 0.40). Verified: the interface. Estimate: shape and thicknesses.
  New openings: in the tunnel the gear lever (X −1.13..−0.93) and handbrake lever + cables (X −1.86..−1.38, Y ±0.11);
  in the step, grommets for the handbrake cables (Y ±0.137, Z 0.353) and the fuel pump harness (Y 0.60, Z 0.335);
  in the rear floor an opening above the fuel pump (Hatch_pump, X −2.05, Y 0.15). The exhaust runs through the tunnel below Z 0.31.
- **Plugs_floor**, **Plug_well_spare_wheel** – drain plugs (water from the wheels onto the carpet); positions estimated.
- **Well_spare_wheel** – centre (−3.20; 0) from INTERFACES.md, Ø 0.72, bottom Z 0.215. New: 4 holes for the LPG tank strap bolts
  and an opening for the LPG line grommet (X −3.29..−3.12, Y ±0.11) per FuelLPG_L3. Well size estimated from a 185/65 R15 tyre.
- **Side_member_front_L/R** – Y 0.47..0.56, Z 0.39..0.49; behind the wheel it now drops below the floor (Z 0.14..0.22), so that
  it does not pass through the floor and brake pipes. Cross-section estimated.
- **Sill_L/R** (level 2) – lower edge Z 0.268 from the side view.

### Front section
- **Front_panel** (1) – radiator frame rebuilt: upper crossmember only between the headlamps (Y ±0.375), lower crossmember
  Z 0.20..0.24 (the lower radiator bushings sit on it), side uprights Y ±0.33 beside the radiator tanks, headlamp supports
  below them (Z 0.615..0.635), cut-outs for the intake snorkel (Y −0.11) and for the radiator bleed hose (Y −0.33).
  Shape estimated, interface from EngineCooling_L3/FuelLPG_L3.
- **Headlamp openings** (outline from the side view X 0.35..0.72, Z 0.685..0.88, Y 0.385..0.855) cut out of the inner
  wings; the front end no longer intrudes into the headlamp space.
- **Inner_wing_L/R** (1) – now a real wheel arch: arc r 0.41 around the wheel centre (Y 0.585..0.80), inner
  wall Y 0.585 from the longitudinal member to the arc, upper wing rail (Y 0.68..0.75, Z 0.78..0.84); opening for the damper tower
  and strut (r 0.107). Shape estimated around the strut (FrontAxle_L3) and tyre.
- **Tower_damper_front_L/R** (2) – cup r 0.115 around the spring, top plate Z 0.879..0.887 on the top mount
  (Y ±0.561, FrontAxle_L3 Upper_mount, INTERFACES.md), opening for the piston rod and 3 studs.
- **Bonnet** (3) – profile from the side view (front edge X 0.70 / Z 0.88, rear X −0.10 / Z 1.03), renaultbook gaps;
  **Lock_bonnet** (2, 21 Nm), **Hinge_bonnet_L/R** (1), **Seal_bonnet** (2).
- **Wing_front_L/R**, **Lip_wing_L/R** (2) – outline from the side view, rear edge at the door −0.411.
- **Bumper_front** (2) – Z 0.212..0.68 from the side view; round fog lamp openings (Y ±0.66, Z 0.31, r 50 mm, depth
  covers X 0.57..0.67 of the InteriorLights fog lamps); lower air intake.
- **Grille_radiator** (2) – Y ±0.37 between the headlamps.

### Bulkhead, water channel (important for the damp fault)
- **Wall_engine_bay** (1) – face X −0.58 (INTERFACES.md), vertical section Z 0.52..0.85, sloping upper section
  to the water channel (X −0.30, Z 0.875), sloping floor section. Openings: main harness (Grommet_bulkhead
  EngineControl_L3 – now Y 0.64 Z 0.75, r 34 mm), clutch cable (Y 0.45 Z 0.62), harness to the LPG switch
  (LPG_grommet_bulkhead FuelLPG, Y −0.27 Z 0.61), heater hoses, steering column, bonnet cable, brake
  booster + 4 studs.
- **Bulkhead_grommet_pillar** (2), **Bulkhead_grommet_heater** (2, now between the two heater hoses
  of EngineCooling_L3, Y −0.075 Z 0.59), **Bulkhead_grommet_bonnet** (1, estimate). The separate LPG grommet
  was removed – FuelLPG has it as its own part.
- **Scuttle_water_channel** (2) – X −0.10..−0.30, bottom Z 0.875 falling towards both ends, cover under the glass to (−0.215; 1.035),
  heater intake on the right. **Drain_scuttle_L/R** (1) – pipes down to (−0.36; ±0.76; 0.55); drain location estimated.
  **Air_intake_heater** (1), **Grille_scuttle** (2).

### Side, doors, roof
- **Door_front_L/R**, **Door_rear_L/R** (3) – lines from the side view: front edge −0.415, B-pillar −1.46,
  rear edge −2.504 around the wheel arch; gaps 4/5/17.5 mm (renaultbook); width ±0.866 (auto-data 1733).
- **Handle_door_*** (2) – front (−1.336; 0.87), rear (−2.261; 0.908) from the side view.
- **Hinges_door_*** (1, Z 0.53 and 0.86 estimate), **Check_strap_door_*** (1, renaultbook: bolt on the A/B-pillar),
  **Lock_door_***, **Drains_door_***, **Boot_seal_harness_door_*** (1), **Seal_door_*** (2).
- **Pillar_A/B/C/D_L/R**, **Frame_roof_L/R** (2) – from the side view.
- **Roof** (2) – X −1.00..−3.075, Z max 1.519 (handbook). **Roof_carrier_L/R** (2) – Y ±0.52, top edge
  1.550 (handbook). **Feet_carrier_L/R** (1) – number and positions of the feet estimated.
- **Side_panel_rear_L/R** (2) – outline from the side view, lamp cut-out Z 0.811..1.158 behind X ≈ −3.27..−3.33, bumper
  line 0.655. **Wheel_arch_rear_inner_L/R** (1) – on the right a passage for the petrol and LPG filler pipes.
- **Cup_filler_neck** (1, new) – bowl behind the fuel filler flap at the right rear, openings for the petrol neck and the LPG
  filler valve; depth estimated. **Flap_tank** (2).
- **Mirror_L/R** (2) – (−0.63; 1.085) from the side view, outer edge ±1.004 (handbook 997, tolerance 10).
- **Mounting_damper_rear_L/R** (2, new) – turret r 0.04 from the boot floor, top plate Z 0.687..0.699 under the
  damper nut (RearBrakesWheels_L3: X −2.709, Y ±0.60, Z 0.70). Shape and cover in the boot estimated.

### Rear section
- **Tailgate** (3) – hinges at the rear edge of the roof (X −3.09, Z 1.468), spoiler (gap 5 mm), glass
  Z 1.059..1.423 inclined ~41°, lower vertical section X −3.625 down to Z 0.606 (loading edge 600 + gap 6 mm).
  Openings: 2 number plate lights in the upper wall of the number-plate recess (Y ±0.14), third brake light in the trailing edge of the spoiler
  (X −3.24, Z 1.445). **Grab_handle_tailgate** (1), **Lock_tailgate** (2), **Gas_strut_L/R** (1,
  now from the D-pillar above the load cover blind), **Hinges_tailgate** (2), **Grommet_harness_tailgate**,
  **Seal_tailgate**, **Drains_tailgate** (1).
- **Load_sill** (2) – top edge Z 0.600 (cars-data). **Rear_panel** (1).
- **Bumper_rear** (2) – top edge 0.600 in the middle, 0.655 at the lamps; lower edge from the side view 0.346,
  the model reaches down to 0.316 (lower lip) – not verified.

### Glass
- **Glass_windscreen** (2) – lower edge (−0.215; 1.040), upper (−1.005; 1.450) from the side view. Glass size not found.
- **Glass_rear**, **Glass_door_***, **Glass_side_rear_L/R** (2) – from the side view.
- **Wiper_blade_driver** 560, **Wiper_blade_passenger** 510, **Wiper_blade_rear** 290 (2). **Wiper_arm_*** (1),
  **Motor_wipers_front** (1, new, (−0.20; 0.30; 0.92) in the water channel), **Linkage_wipers** (1, new),
  **Motor_wiper_rear** (1). Park direction and motor side not verified.

## Moved interface points (old → new, source)

| Point | L2 | L3 | Source |
| --- | --- | --- | --- |
| Bulkhead face | X −0.58 | unchanged | INTERFACES.md |
| Windscreen lower edge | X −0.70 | X −0.215, Z 1.040 | side view |
| Windscreen upper edge / frame | X −1.465 | X −1.005, Z 1.450 | side view |
| Front edge of the front door | X −0.705 | X −0.415 | side view |
| B-pillar (door gap) | X −1.71 | X −1.46 | side view |
| End of roof / tailgate hinges | (−3.46; 1.465) | (−3.09; 1.468) | side view |
| Loading edge | Z 0.64 | Z 0.600 (tailgate 0.606) | cars-data |
| Water channel | – | X −0.10..−0.30, bottom Z 0.875 | estimate from glass and bonnet |
| Bonnet rear edge / underside | – | X −0.10, Z 1.03; underside above Z 0.87 at X 0.10..0.42 kept | side view, INTERFACES.md |
| Headlamp opening | – | X 0.35..0.72, Z 0.685..0.88, Y 0.385..0.855 | side view |
| Rear lamp opening | – | Z 0.811..1.158, X ≥ −3.33 | side view |
| Third brake light | – | cut-out in the spoiler (−3.24; 0; 1.445) | side view (spoiler) |
| Mirror | – | (−0.63; ±1.004; 1.085) | side view, handbook |
| Door handles | – | front (−1.336; 0.87), rear (−2.261; 0.908) | side view |
| Door hinges | – | Z 0.53 and 0.86 | estimate |
| Main harness grommet in the bulkhead | (−0.58; 0.53; 0.81) | (−0.58; 0.64; 0.75) | EngineControl_L3 |
| LPG harness grommet in the bulkhead | – | (−0.58; −0.27; 0.61) | FuelLPG_L3 |
| Heater hose grommet | – | (−0.58; −0.075; 0.59) | EngineCooling_L3 |
| Rear damper top mounting | – | (−2.709; ±0.60; 0.70) | RearBrakesWheels_L3 |
| Front inner wheel arch wall | Y ±0.665 (plate) | Y ±0.585, arc r 0.41 | estimate around the strut and tyre |

## Remaining collisions (not mine, to be reported)

- Lighting: the headlamps reach below the top edge of the bumper (Z 0.645; side view 0.685); the rear lamps Z 0.66..1.065 and
  X to −3.559 (side view Z 0.81..1.16, front edge −3.33) break through the body sides; the rear fog lamp in the body side;
  the number plate light is one part across Y ±0.165 (openings only Y ±0.115..0.165); the indicator repeaters lie across the
  wing/door gap −0.415 (move onto the wing, X ≈ −0.30).
- Interior: the pedal box and accelerator pedal intrude into the bulkhead (X > −0.595); boot trim over the rear
  damper towers; the dashboard should reach the new lower edge of the glass −0.215; seats behind the B-pillar −1.46.
- FuelLPG: the multivalve line runs vertically at X −2.95, Y −0.26 over the rim of the well – route it through a grommet in the floor.
- Intentional contact (bolted): ground points, battery foot and clamp on the longitudinal member; LPG reducer bracket on the tower.

## Open questions (only a photo of the actual car will decide)

Wiper park direction and motor side; water channel drain location; number plate light position; rear fog lamp;
door hinge heights; number and positions of the roof rail feet; where the LPG harness goes through the bulkhead; heater grommet position.
