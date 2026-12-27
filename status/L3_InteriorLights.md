# Interior and lighting L3 – status by part

Script `scripts/InteriorLights_L3.py` → `parts/InteriorLights_L3.blend` (collections `Interior` and `Lighting`),
previews `renders/InteriorLights_L3*.png`, measurements `measurements/L3_InteriorLights/`, reference
`reference/L3_InteriorLights.csv`. Status as of 2026-12-13.

The script is standalone: the body shape functions (side view transfer, plan view of the front and tail, tailgate
surface, roof, bonnet, lamp openings) are copied from `BodyGlass_L3.py`, so that the lights,
dashboard, pedals, seats and boot trim fit the L3 body. When BodyGlass changes
the outline, these functions need to be aligned.

**Main source:** Dacia Sandero/Logan/Logan MCV handbook NU 993-8 (FR,
https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf). This edition is
for phase 2 (2016+). Where phase 1 (the modelled car, 2014) may differ, it is noted below.

**Levels:** only `OBD_socket` is L3 (position per klavkarr, shape per standard J1962, detail for
connecting). L2 are `LPG_switch`, `Flap_fuse_box` (position per the handbook legend)
and `Pedal_accelerator` (part per OE catalogue 180022703R, position per the interface), plus `Headlamp_L/R`
and `Light_rear_L/R` (outline = body opening read off the side view). Everything else is L1:
the repair detail is modelled (screws, bulb holders, connectors, tabs), but neither dimensions nor position
have a source. That is why I did not assign level L3.

## Counts

| System | before (L2) | after (L3) | levels after |
| --- | --- | --- | --- |
| Interior | 28 (L2: 2) | 39 | L1 35, L2 3, L3 1 |
| Lighting | 12 (L2: 0) | 28 | L1 24, L2 4 |

Measurement: 7 dimensions with a reference, 7 OK, mean deviation 4.5 % (the fuse flap is at Y 0.53,
because the dashboard ends at the door trim at Y ±0.60; reference 0.65 ± 0.15). The model is built from the same
numbers, so "OK" means agreement with the source, not independent verification.

## What is where (for repairs)

- **OBD socket** `OBD_socket` (−1.06, −0.30, 0.61): bottom of the passenger glove box, under
  the small cover `Cover_OBD_socket`, opening facing up. The socket supply is protected by **fuse 34** ("Prise
  diagnostique et radio") in the cabin. If the Vgate does not light up, check this fuse first.
- **Cabin fuse box**: behind the flap `Flap_fuse_box` (−1.125, 0.53, 0.78) at the outer
  end of the dashboard on the left by the driver's feet. It is the last item of the legend (38 Trappe à fusibles); on right-hand
  drive cars the flap is at the opposite end (12). There are tweezers on the back of the flap. Important fuses per the
  handbook (p. 5.29–5.31; allocation depends on equipment):
  - A – LPG circuit cut-off (or LPG + petrol);
  - 19 – injection and dashboard;
  - 34 – diagnostic socket and radio;
  - 18 – brake lights;
  - 9 – rear fog lamp;
  - 6/7 – sidelights;
  - 13 – interior light;
  - 33 – cigarette lighter.

  According to the handbook there is another LPG fuse in box B in the engine bay.
- **Engine warning light** `Engine_warning_light` in the instrument cluster between the gauges. The exact position in the cluster
  is an estimate.
- **LPG switch** `LPG_switch` (−1.30, 0.045, 0.47) between the gear lever and the handbrake, clipped
  into the console, connector underneath.
- **Electronic accelerator pedal** `Pedal_accelerator`: module hung on the bulkhead (2 screws), sensor at the pivot
  and **an oval 6-pin connector on top of the module**: the socket faces up at Z 0.659 below the Engine_control connector
  `Connector_pedal_accelerator` (−0.63, 0.29, 0.672). The pedal pad is at (−0.95, 0.30, 0.40) per the interface.
- **Bulbs** (handbook, p. 5.15–5.25):

| Light | Bulb | Access |
| --- | --- | --- |
| Dipped + main beam | H4 anti-UV | rubber cap, connector, spring |
| Front sidelights | W5W (phase 1) | phase 2 has W21/5W LL |
| Front indicator | PY21W | 1/4-turn holder |
| Front fog lamp | H16LL | source is the 2016+ edition, not verified for phase 1 |
| Side repeater | W5W | unclip with a flat screwdriver from the rear forwards |
| Rear combination lamp | P21/5W, PY21W, P21W reversing, P21W fog | from inside the boot: trim flaps (17), screw 19, tab 20, lamp comes out rearwards |
| Third brake light | P21W | from the boot, tabs 27 |
| SPZ | W5W | – |
| Interior light | W5W | – |
| Boot light | W5W | – |

## Parts

| Part | Level | Source | Verified | Estimate / unknown |
| --- | --- | --- | --- | --- |
| OBD_socket | L3 | klavkarr (glove box bottom), SAE J1962, fuse 34 from the handbook | side and height | exact spot in the glove box, socket orientation |
| Cover_OBD_socket, Glove_box, Lids_glove_box | L1 | klavkarr (cover) | – | glove box dimensions |
| LPG_switch | L2 | handbook legend (25-26-27), fuses | order between the levers | console side, X |
| Flap_fuse_box | L2 | handbook p. 1.43 + 5.27–5.31 | driver's side, outer end | height, exact spot |
| Pedal_accelerator | L2 | winparts Meat&Doria 83700 = OE 180022703R (2 holes, oval 6-pin connector), interface | part type, pedal pad position | position and shape of the module |
| Dashboard, Instrument_cluster, Engine_warning_light | L1 | handbook legend (vents, cluster) | – | shape, gauge layout |
| Steering_wheel | L1 | indirect: covers 37–38 cm | – | diameter 370 mm estimate |
| Steering_column, Ignition_switch, Lever_switch_lights/_wipers | L1 | handbook (height lever p. 1.13, legend 3, 6, 30) | – | tilt, bracket |
| Pedal_block, Pedal_clutch, Pedal_brake, Switch_brake_lights | L1 | interface (booster Y 0.36, clutch cable) | – | pedal geometry; brake pedal pad moved to Y 0.43 (cranked arm) so that it is not 7 cm from the accelerator |
| Centre_console, Controls_heater, Gear_lever, Lever_handbrake | L1 | handbook legend | order | handbrake adjuster nut under the console (estimate 10 mm) |
| Lever_release_bonnet | L1 | legend 34 | – | – |
| Seats (cushion, backrest, head restraint, runners) | L1 | – | – | H-point −1.63 (17 cm behind the B-pillar −1.46, shoulder below the belt anchorage), cushion −1.11…−1.64, Y ±0.37 between tunnel and door trim; see the conflict with the pedals below |
| Rear_bench_cushion, _backrest, _headrests | L1 | handbook p. 3.23–3.25 (folding cushion A, backrest B/C) | function | whether the backrest is split and where the 1/3 is; centre head restraint |
| Cover_luggage_space | L1 | handbook p. 3.31 (rigid board A + blind B with handle 1) | construction | dimensions, height |
| Trim_boot, Trim_boot_flap_L/R | L1 | handbook p. 3.27 (eyes), p. 5.21 (carpet 17) | – | shape; cover of the wheel arch and damper tower (−2.709, ±0.60, 0.70) at Y ±0.535, flaps at the front edge of the lamp X −3.28 |
| Headlamp_L/R | L2 | outline = BodyGlass_L3 opening from the side view (X 0.35…0.75, Z 0.685…0.92), bulbs handbook p. 5.15–5.16 | outline, bulb types | housing depth (0.19 at the grille, 0.30 outboard) |
| Headlamp_*_cap_H4, _connector, _holder_indicator, _holder_sidelight, _motor_tilt | L1 | handbook p. 5.15–5.16 | bulb types | bulb holder positions |
| Side_repeater_indicator_L/R | L1 | handbook p. 5.24 | bulb, release | position on the wing X −0.30 (behind the wheel arch, clear of the gap at −0.415) |
| Fog_lamp_front_L/R | L1 | brochure (Laureate only), handbook H16LL (2016+) | – | **whether the car has them** |
| Light_rear_L/R | L2 | outline = opening in the BodyGlass_L3 body side from the side view (Z 0.811…1.158, front edge −3.33…−3.27), handbook p. 5.21, winparts OE 265502081R | outline, bulbs, procedure | depth |
| Light_rear_*_bracket_bulbs, _bolt | L1 | handbook p. 5.21 | bulbs | order of bulbs in the holder (from the top 1.09 / 1.01 / 0.93 / 0.85) |
| Fog_lamp_rear | L1 | handbook p. 5.21: on the estate the fog lamp is bulb 25 in the rear lamp, not in the bumper | – | left only, or both sides |
| Third_brake_light, Licence_plate_light | L1 | handbook p. 5.22–5.23; position = BodyGlass_L3 cut-outs (spoiler (−3.24, 0, 1.445); upper wall of the number-plate recess Y ±0.14) | bulbs | shape |
| Switch_tilt_lights, Roof_light, Lighting_boot | L1 | handbook (33, p. 5.25) | bulbs | position |

New parts: `Engine_warning_light`, `Flap_fuse_box`, `Lids_glove_box`,
`Cover_OBD_socket`, `Controls_heater`, `Ignition_switch`, `Lever_switch_lights`,
`Lever_switch_wipers`, `Switch_brake_lights`, `Trim_boot_flap_L/R`,
`Headlamp_*_cap_H4/_connector/_holder_indicator/_holder_sidelight/_motor_tilt`,
`Light_rear_*_bracket_bulbs/_bolt`, `Roof_light`, `Lighting_boot`.

## Moved interface points

I have not moved any point from `INTERFACES.md`. The OBD points (−1.06, −0.30, 0.61), LPG switch
(−1.30, 0.045, 0.47), accelerator pedal pad (−0.95, 0.30, 0.40) and column joint (−0.59, 0.32, 0.53) still apply;
the new dashboard does not restrict them in any way.

Part changes after rebuilding the body to BodyGlass L3 (reason: new body outlines and cut-outs):
- `Dashboard`: extends forward to the water channel (X −0.325, channel from −0.312, bottom of glass −0.215),
  above the heater intake (`Air_intake_heater`, top edge 0.98), width Y ±0.60 between the door trims.
  The fuse flap, headlamp levelling control and outer vents moved to the end of the dashboard (Y 0.51…0.59).
- `Pedal_block`, `Pedal_accelerator`: entirely behind the cabin face of the bulkhead (X ≤ −0.596); pedal
  box nuts on the 4 booster studs in the body openings (Y 0.31/0.41, Z 0.67/0.77);
  clutch pedal on the cable axis Y 0.45, brake on the booster axis Y 0.36. The accelerator socket faces up below the
  Engine_control connector (−0.63, 0.29, 0.672). The bonnet cable goes into the body grommet (−0.58, 0.66, 0.62).
- Seats: H-point from −1.72 to −1.63 (cushion −1.11…−1.64).
- Headlamps: fill the body opening (bottom 0.685 + 4 mm clearance, above the battery ≥ 0.69).
- Rear lamps: Z 0.815…1.154, front edge −3.334…−3.28, around the corner to the tailgate (Y ≥ 0.632),
  above Z 1.065 outboard of the D-pillar (Y ≥ 0.716). Rear fog lamp (chamber at the bottom of the left lamp) Z 0.85.
- Third brake light in the spoiler cut-out (−3.24, 0, 1.445), number plate lights in two cut-outs of the recess Y ±0.14,
  repeaters on the wing X −0.30.
- Load cover Z 1.03 (below the D-pillar base 1.065); the boot trim ends before the lamp (X −3.32)
  and covers the rear damper towers.

### Conflict to be decided: pedals × seat

The accelerator pedal pad at X −0.95 (INTERFACES.md) and the driver's seat H-point −1.63 give only 0.68 m horizontally;
0.85–0.95 m is normal. An H-point at the B-pillar (−1.46) makes it even worse. A usual car has the pedals roughly below
the A-pillar base (front edge of the door −0.415); here the bulkhead is at −0.58 and the pedal pad 37 cm behind it. Either
the bulkhead/pedal pad in INTERFACES.md is too far back, or the side view shifted the cabin forwards. I left the seats
as a compromise; whoever owns INTERFACES.md should reconcile it (photo or a "pedal to backrest" dimension).

## Collisions in the assembly (dacia-logan.blend, the whole L3 + this package)

8 collisions, all intentional joints (an interface point or a harness ending in a part):
- `Steering_column` × `Universal_joint_steering_upper` – joint (−0.59, 0.32, 0.53);
- `Lever_handbrake` × `Equaliser_handbrake`, `Adjuster_nut_handbrake`, `Cable_handbrake_L/R` –
  cables hung on the lever;
- `OBD_socket` × `Harness_OBD` – the harness ends in the socket;
- `LPG_switch`, `Centre_console` × `LPG_harness_switch` – the harness runs through the console to the switch.

Headlamps, rear lamps, number plate lights, third brake light, pedals, dashboard, seats and boot trim
have no collision with the body or with the other packages.

## Open questions (a photo of the actual car will decide)

1. Does the car have front fog lamps? (Laureate yes, Ambiance no.) What is the trim level?
2. The exact spot of the OBD socket in the glove box and how the small cover comes off.
3. Fuse box: flap at the outer end of the dashboard on the left, but at what height? Also a photo of the label
   with the fuse allocation.
4. Is the rear bench backrest split 1/3–2/3? On which side is the 1/3?
5. Rear lamps: is the fog lamp only on the left and the reversing lamp only on the right, or both on both sides?
6. Where exactly does the LPG switch clip in (console side)? A photo of the connector underneath.
7. Phase 1 headlamp: W5W sidelights (no daytime running light in the housing)? A photo from behind of the left headlamp
   with the battery, because of access to the H4.
8. Distance from the accelerator pedal pad to the driver's backrest (see the conflict above).
