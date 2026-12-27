# Body, glass, lighting, interior – status by parts

The car is a **Logan MCV II (K52 estate, 5-door, top-hinged tailgate)**, not a saloon. Script
`scripts/Body_L2.py` → `parts/Body_L2.blend`, previews `renders/Body_L2*.png`
(3/4 front, side, front end, rear end, rear 3/4 from left rear `_rear_34`, straight rear `_rear_straight`,
from above, from below, see-through without body and glass, driver's seat, boot with spare wheel well `_boot`,
detail `LPG_switch`, detail `OBD_socket` in the stowage compartment). The sought parts (OBD socket, LPG switch)
are pink in the previews. The previous level `scripts/Body_L1.py` (previews `renders/Body_L1*.png`)
remains for comparison. Measurement: `measurements/Body_L1/` (before) and `measurements/Body_L2/` (after).
Status as of 2026-12-13.

**Based on:** the Dacia handbook for Sandero / Logan / Logan MCV (NU 993-8, French), page
"DIMENSIONS (3/3)" p. 6.8 for the Logan MCV and the legend "Poste de conduite direction à gauche"; also
auto-data.net Logan II MCV (width, overhangs, boot), klavkarr.com (OBD socket), a wiper retailer
(front blades) and halfords.ie (rear blade Bosch H840 290 mm for Logan MCV II). I did not find a body
drawing with dimensions: the shape of the side and rear – window line, door shut lines, rear side window, C
and D pillars, tailgate, vertical lamps – is an estimate of the Logan MCV II silhouette from photographs fitted to
those dimensions, which is why these parts stay at L1 and say so in `source`.

**Note when reading "OK":** the model is built from the same numbers it is measured against, so "OK"
means it matches the source, not that it has been independently verified. The part's bounding box is measured, the shape
is checked with previews. Nothing is measured on the real car.

## Where the OBD socket and the LPG switch are

- **OBD socket (for the Vgate adapter):** on the **floor of the stowage compartment in front of the passenger**, behind
  cover (klavkarr.com, Logan 2 2012–2016: "The OBD II port is visible at the bottom of the glove
  box"). In the model `OBD_socket` (−1.06, −0.30, 0.61), the opening faces up into the compartment. Position
  within the compartment is an estimate. The earlier estimate in `INTERFACES.md` (left under the dashboard) was on the
  opposite side – in L1 I still kept it, in L2 the socket follows the source.
- **Petrol/LPG switch:** on the **centre console between the gear lever and the handbrake lever**
  (Dacia handbook: 25 Frein à main, 26 Commande GPL, 27 Levier de vitesses). It has an LPG level
  indicator (4 green + 1 red light), a yellow petrol light and a green LPG light. In the model
  `LPG_switch` (−1.30, 0.045, 0.47); exactly which side of the console is an estimate – verify on the car.
- According to the handbook the LPG circuit fuse is in the engine bay fuse box (Powertrain group).

## Where water gets into the car (for wet-weather faults)

Described in the `faults` of the parts; here is an overview:

1. **Water channel below the windscreen** (`Scuttle_water_channel`, `Grille_scuttle`): drains blocked
   by leaves → the channel fills, water overflows through the heater intake into the cabin or onto harnesses and connectors
   at the bulkhead. Main suspect.
2. **Windscreen bonding** (`Glass_windscreen`): water runs down behind the dashboard onto fuses and connectors.
3. **Door seals and the membrane under the trim** (`Door_*`): wet carpet, harnesses beneath it.
4. **Grommets in the bulkhead** (`Wall_engine_bay`): main harness, clutch cable.
5. **Tailgate, rear lamps and rear side windows** (`Tailgate`, `Light_rear_*`,
   `Glass_side_rear_*`, `Pillar_D_*`): water in the boot and in the spare wheel well, where the LPG tank is
   with multivalve and level sensor. After rain, lift the boot floor and check the well.
   The harness into the tailgate runs through a rubber grommet at the hinge and breaks with opening (rear wiper,
   rear window heating, third brake light, number plate light).
6. **Bonnet** (`Bonnet`): leaking seal at the channel = water on the towers and connectors at the rear
   of the engine bay; the electronic accelerator pedal connector (`Pedal_accelerator`) is behind the bulkhead.

## Measurement summary (L1 → L2)

| System | parts L1 → L2 | parts with reference | dimensions OK L1 → L2 | mean \|difference\| % L1 → L2 |
| --- | --- | --- | --- | --- |
| Body | 49 → 56 | 11 (+ whole collection) | 12/15 → 15/15 | 0.2 → 0.1 |
| Glass | 11 → 15 | 3 | 3/3 → 3/3 | 0.0 → 0.0 |
| Lighting | 12 → 12 | 0 | – | – |
| Interior | 26 → 28 | 2 | 1/3 → 3/3 | OBD 0.92 m on the wrong side → 0 |

Difference = model − reference in mm. At level 2 there are 14 parts. L1 keeps the older estimates (mirrors, OBD,
LPG switch), L2 corrects them. Parts only in L2: `Lip_wing_L/R`, `Grille_scuttle`,
`Wiper_arm_driver/_passenger/_rear`, `Motor_wiper_rear`, `Rear_bench_headrests`,
`Grab_handle_tailgate`, `Gas_strut_L/R`, `Hinges_tailgate`, `Trim_boot`.

## Body (56 objects)

| part | level | based on | L2 difference (mm) | what is missing |
| --- | --- | --- | --- | --- |
| whole collection `@Body` | – | handbook p. 6.8 (Logan MCV) | dx −6, xmax −4, xmin +2, dy (across mirrors 1994) 0, zmax (over roof bars 1550) −1 | – |
| Bumper_front | L2 | handbook (front overhang 818) | xmax −4 | height 0.19…0.64 estimate; reinforcement, fog lamp openings |
| Bumper_rear | L2 | handbook (2634 + 1042 = −3.676) | xmin +2 | height 0.24…0.64 (= loading sill) estimate |
| Mirror_L/R | L2 | handbook (width with mirrors 1994) | 0 | X position and height estimated; mirror glass, motor |
| Door_front_L/R | L2 (width only) | auto-data MCV (width 1733) | 0 | shut lines, window line and frame estimated; hinges, lock, window regulator, seal |
| Roof | L2 (height only) | handbook (height without bars 1519) | 0 | almost flat up to the tailgate hinges X −3.46; profile estimated |
| Roof_carrier_L/R | L2 (height only) | handbook (height with bars 1550) | −1 | **The modelled car has them**; Y position ±0.50 and feet estimated |
| Tailgate | L1 | estimate from photographs | – | slope, pressings; lock and harness as separate parts |
| Grab_handle_tailgate, Hinges_tailgate, Gas_strut_L/R | L1 | estimate | – | tailgate unlocking method not verified |
| Door_rear_L/R | L1 | estimate (MCV: window with a vertical rear edge up to the roof) | – | same as front |
| Pillar_A/B/C/D_L/R, Frame_roof_L/R | L1 | estimate | – | panels on the greenhouse surface, not real sections |
| Wing_front_L/R, Lip_wing_L/R | L1 | estimate | – | wheel arch lip, pressings |
| Side_panel_rear_L/R | L1 | estimate | – | wheel arch lip; fuel flap on the right only |
| Bonnet, Lock_bonnet | L1 | estimate (release lever per the handbook legend) | – | pressings, cable, safety catch |
| Rear_panel | L1 | estimate | – | tailgate lock |
| Front_panel, Grille_radiator | L1 | estimate | – | grille shape; front posts moved beside the radiator (Y ±0.31) |
| Floor_front, Floor_rear, Floor_boot, Tunnel | L1 | estimate (interface) | – | pressings, plugs; see "Interfaces" |
| Well_spare_wheel | L1 | centre from `INTERFACES.md` (−3.20, 0), diameter from the 185/65 R15 tyre | cx 0 | actual shape of the well |
| Wall_engine_bay | L1 | front face X −0.58 (`INTERFACES.md`) | – | grommets for harnesses, heater hoses, clutch cable |
| Scuttle_water_channel, Grille_scuttle | L1 | estimate | – | heater intake with pollen filter, actual drains |
| Side_member_front_L/R, Inner_wing_L/R, Tower_damper_front_L/R | L1 | tower per the top mount from Chassis_L2, otherwise estimate | – | actual sections, subframe |
| Sill_L/R, Wheel_arch_rear_inner_L/R | L1 | estimate | – | jacking points, closed section |
| Flap_tank | L1 | position per the filler neck from Powertrain_L2 | – | LPG filling valve under the flap (Powertrain) |

## Glass (15 objects)

| part | level | based on | difference before → after (mm) | what is missing |
| --- | --- | --- | --- | --- |
| Wiper_blade_driver | L2 | wiper retailer: 560 mm (22") | 0 → 0 | – |
| Wiper_blade_passenger | L2 | wiper retailer: 510 mm (20") | 0 → 0 | – |
| Wiper_blade_rear | L2 | halfords.ie Bosch H840: 290 mm, Logan MCV II | 0 | other shops list 11" (280 mm) |
| Glass_windscreen | L1 | estimate | – | glass size not found in a catalogue |
| Glass_rear | L1 | estimate (in the tailgate, heated) | – | glass size not found |
| Glass_door_front/rear_L/R, Glass_side_rear_L/R | L1 | estimate from photographs | – | – |
| Wiper_arm_driver/_passenger/_rear, Motor_wiper_rear | L1 | estimate | – | linkage and motor of the front wipers (under the channel grille) |

## Lighting (12 objects)

All parts L1, estimate: `Headlamp_L/R`, `Side_repeater_indicator_L/R`, `Fog_lamp_front_L/R` (only on
some trim levels – verify whether the modelled car has them), `Light_rear_L/R` (vertical estate lamps
in the corners below the D-pillars, Z 0.66…1.13), `Licence_plate_light` (in the tailgate number-plate recess),
`Fog_lamp_rear`, `Third_brake_light` (in the spoiler above the rear window), `Switch_tilt_lights`
(the handbook legend confirms the control exists, position is an estimate). I did not find the dimensions of the headlamps and lamps
in any source.

## Interior (28 objects)

| part | level | based on | difference before → after (mm) | what is missing |
| --- | --- | --- | --- | --- |
| OBD_socket | L2 | klavkarr.com | cy +920 → 0, cz −60 → +1 | exact position in the glove box |
| LPG_switch | L2 | Dacia handbook legend | cy +200 → +45 | console side, exact X position |
| Pedal_accelerator | L1 | position per `INTERFACES.md` | – | electronic pedal = sensor module on the bulkhead + pedal pad |
| Pedal_clutch, Pedal_brake, Pedal_block | L1 | estimate, brake on the booster axis (Chassis) | – | brake light switch |
| Steering_wheel, Steering_column | L1 | column ends at the upper joint of the intermediate shaft from Chassis_L2 | – | no source for steering wheel diameter (370 mm estimate) |
| Dashboard, Instrument_cluster, Glove_box, Centre_console | L1 | estimate | – | cabin fuse box (Powertrain), heater, radio |
| Gear_lever, Lever_handbrake, Lever_release_bonnet | L1 | order per the handbook legend, position estimated | – | – |
| Seats (cushion, backrest, head restraint, runners), Rear_bench_* | L1 | estimate | – | no source for H-point and seat dimensions; split of the folding backrest (1/3–2/3) depends on trim level |
| Cover_luggage_space, Trim_boot | L1 | estimate | – | load cover blind: the modelled car has it; the estate has no saloon-style parcel shelf |

## Interfaces I set or changed (for Powertrain and Chassis)

- **Bulkhead:** front face of the vertical section X −0.58 (Z 0.52…0.92), below it a sloping section down to the floor at
  X −0.80. Steering column opening (−0.59, 0.32, 0.53).
- **Steering column** ends at the upper joint of the intermediate shaft from Chassis_L2 (`Universal_joint_steering_upper`,
  −0.58, 0.32, 0.53).
- **Floor:** underside of the front floor Z 0.22 (X −0.80…−1.80), tunnel inside Y ±0.15 up to Z 0.40,
  step at X −1.80, behind it the raised floor with underside Z 0.445; narrowed to Y ±0.625 between the rear wheels,
  domes above the rear springs (centre X −2.585, Y ±0.50, up to Z 0.60), openings for the upper mountings
  of the rear dampers. Space for the fuel tank under the raised floor X −1.80…−2.45.
- **Front damper towers** on the top mounts from Chassis_L2 (centre Y ±0.561, top plate
  Z 0.877…0.885).
- **Spare wheel well** in the middle of the boot floor around the LPG tank (centre −3.20, 0, 0.36 per
  `INTERFACES.md`): inner diameter 0.71 m, bottom Z 0.215…0.23, rim Z 0.515, boot floor Z 0.50
  from the rear bench (X −2.70) to the rear end panel (X ≈ −3.62).
- **Estate tail:** rear end X −3.676 (bumper), loading edge Z 0.64, tailgate hinged
  at the rear edge of the roof X −3.46 / Z 1.465; roof rails on top Z 1.550.
- **Front end** X 0.635…0.695, uprights beside the radiator Y ±0.31, lower crossmember under the radiator.
- **Bonnet underside** above the engine: at X 0.42 about Z 0.87 (the top of the air filter from Powertrain_L1 is at 0.855).

## Conflicts I did not fix (they belong to another group)

Interference check of L2 against `Powertrain_L2` and `Chassis_L2` (2026-12-13): **no body part intrudes
into the wheels, rear axle, dampers, LPG tank or rear silencer**. Remaining:

1. **Powertrain / Chassis – items under the cabin floor:** between X −0.80 and −1.80 the floor underside is
   Z 0.22. The fuel tank, fuel and LPG lines, handbrake cables and exhaust centre pipe
   pass through the floor, tunnel or seat runners. They should run below Z 0.22 or in the tunnel.
2. **Powertrain – LPG lines from the multivalve** (`LPG_line`, `LPG_filler_line`,
   `LPG_harness_multivalve`, `LPG_breather_cover`) pass through the wall and bottom of the well and the boot
   floor without grommets; the petrol filler pipe and the LPG filler line pass through the right inner
   rear wheel arch. On the car they run through grommets – for L3.
3. **Powertrain – the vapour canister** is outside the right inner wing; **the LPG harness to the switch**
   passes through the right damper tower and the bulkhead.
4. **Chassis – the brake pipes** pass through the front longitudinal member.
5. **`reference/whole.csv` `@Dacia_Logan dy 1733`** applies without mirrors; the mirrors are in the
   Body collection, so the whole car measures 1994 (handbook).

L1 (rough blocks) also has floor interferences with the rear springs and dampers (no domes or openings,
only L2 has those); it does not touch the wheels.

## Without reference

All parts except `Bumper_front`, `Bumper_rear`, `Mirror_L/R`, `Door_front_L/R`,
`Roof`, `Roof_carrier_L/R`, `Wiper_blade_driver`, `Wiper_blade_passenger`, `Wiper_blade_rear`,
`OBD_socket`, `LPG_switch`, `Well_spare_wheel` (position per the interface only) and whole collections.

Searched for and not found: a dimensioned side drawing of the Logan MCV II (blueprints exist only as images to
download, and I do not download those), windscreen dimensions from a glass catalogue, headlamp and lamp dimensions,
interior dimensions (H-point, legroom), body check dimensions from the workshop manual,
loading edge height and tailgate opening dimensions for the MCV II (the 564 / 450 mm figures on autotijd.be are
for the first-generation MCV, not used), length and position of the roof rails.
The dimensions page of the Dacia brochure (2018) is an image without text in the PDF.

## Conflicts between sources

| item | Dacia handbook (Logan MCV) | other | what applies in the model |
| --- | --- | --- | --- |
| length | 4494 | Top Gear, auto-data 4492 | handbook |
| front / rear overhang | 818 / 1042 | auto-data 813 / 1046 | handbook |
| front / rear track | 1497 / 1486 | auto-data, largus.fr and common.py 1493 / 1476 | belongs to Chassis; I recommend the handbook |
| height | 1519 without rails, 1550 with rails | auto-data 1550 | roof 1519, rails 1550 |
| ground clearance | – | auto-data MCV 142, saloon 155 | measured to the lowest point (exhaust), not to the body |
| rear wiper | – | halfords.ie 290 mm, other shops 280 mm (11") | 290 |

## Sources

| Source | What was taken from it | Verified |
| --- | --- | --- |
| [Dacia Sandero/Logan/Logan MCV handbook NU 993-8 (FR)](https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf) | DIMENSIONS (3/3) p. 6.8, Logan MCV: 0.818 / 2.634 / 1.042 / 4.494 / 1.994 / 1.519 without rails / 1.550 with rails / 1.497 / 1.486; driver's position legend (LPG, handbrake, gear lever, bonnet release, headlamp levelling, fuses), LPG switch and its indicator lamps, LPG fuse | 2026-12-13 |
| [auto-data.net Logan II MCV 1.2 75hp](https://www.auto-data.net/en/dacia-logan-ii-mcv-1.2-75hp-18335) | length 4492, width 1733, with mirrors 1994, height 1550, overhangs 813 / 1046, ground clearance 142, boot 573 / 1518 l | 2026-12-13 |
| Top Gear, Logan MCV 1.2 16V (specification) | length 4492, height 1519 / 1550 with rails, boot 573 l | supplied with the brief 2026-12-13 |
| [klavkarr.com – OBD Logan 2 (2012–2016)](https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1) | OBD socket at the bottom of the glove box, passenger side, behind a cover | 2026-12-13 |
| [wiperblades.co.uk – Logan 2012–2015](https://www.wiperblades.co.uk/collections/dacia-logan-2012-to-2015-windscreen-wiper-blades) | front wipers 560 mm driver, 510 mm passenger | 2026-12-13 |
| [halfords.ie – Bosch H840](https://www.halfords.ie/motoring/wiper-blades/bosch-h840-wiper-blade---single-238183.html) | rear wiper 290 mm, compatibility "Logan MCV II [K8] (03.13-02.15)" and "(03.15->)" = the MCV II has a rear wiper | 2026-12-13 |

## To be finished in L3

1. Photos of the actual car: exact position of the LPG switch on the console and of the OBD socket in the glove box,
   whether it has front fog lamps, and what the water channel below the grille looks like (drains).
2. The water channel below the windscreen in detail: heater intake, pollen filter, drains – the main water path.
3. Doors: hinges, locks, window regulators, seals and membranes as separate parts; harness grommet
   between the A-pillar and the doors.
4. Dimensioned side drawing (blueprint) – then the shape of the side, windows and pillars on L2.
5. Grommets in the bulkhead (harness, heater hoses, clutch cable, fuel/LPG).
6. Tailgate: lock, harness in the grommet at the hinge (wiper, heating, number plate, third brake light), seals
   and drains as separate parts; a photo of the actual car's tail (lamp shape, wiper position).
7. Interior based on measurements in the car (H-point, pedals, steering wheel).
8. Verify on the car: does it have roof rails? a load cover blind? how does the tailgate open?
