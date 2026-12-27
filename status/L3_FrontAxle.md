# L3 FrontAxle – front axle and steering (systems Front_axle, Steering)

Script `scripts/FrontAxle_L3.py` → `parts/FrontAxle_L3.blend` (only collections
`Front_axle` and `Steering`), previews `renders/FrontAxle_L3.png` (overall),
`_underside`, `_from_behind`, `_right_corner` (right front corner), `_rack`
(rack, rods, anti-roll bar from above and behind), `_pump` (pump, reservoir, hoses).
Reference `reference/L3_FrontAxle.csv`, measurements `measurements/L3_FrontAxle/`.
Status as of 2026-12-13.

Levels: **3** = modelled repair detail and a source for a key dimension/position, **2** = dimension
or position from a source, **1** = estimate. Bolts have an **estimated** size (M10/M12/M14, spanner)
unless stated otherwise – I did not find the Logan II tightening torques in free sources.

| System | parts L2 → L3 | L1 | L2 | L3 |
| --- | --- | --- | --- | --- |
| Front_axle | 32 → 63 | 28 → 39 | 4 → 16 | 0 → 8 |
| Steering | 18 → 38 | 16 → 22 | 2 → 11 | 0 → 5 |

Measurement: 26 dimensions with a reference, **26 OK**, mean deviation 0.1 %
(`measurements/L3_FrontAxle/SUMMARY.md`). Agreement again only means "the model matches the catalogue".

## Track rod – the 6.1 % deviation resolved

L2 measured `Tie_rod_FL` dy 223.8 against 211 (MOOG RE-AX-13417). Cause: the rod ran
at an angle and the bounding box included the joint ball as well. For the same part (OE 485211105R / 485213172R,
Logan 2012–) catalogues give different lengths: **Delphi TA2890 outline 210 × 36 × 36**
([spareto](https://spareto.com/products/delphi-tie-rod-axle-joint/ta2890)), MOOG 211
([spareto](https://spareto.com/products/moog-tie-rod-axle-joint/re-ax-13417)), TRW JAR754 193
([autoersatzteile.de](https://www.autoersatzteile.de/13677987-trw)), Febi 103018 185 with M14×1.5
internal thread ([spareto](https://spareto.com/products/febi-bilstein-tie-rod-axle-joint/103018)).
Delphi gives the outline (length × height × width), so **210 = overall length including the Ø 36
joint housing**; 193 and 185 are other ways of measuring (without the housing / from the ball centre – not verified which).
Model: Ø 36 housing with internal thread on the end of the rack, M14×1.5 rod, 210 in total, axis almost
exactly transverse. The thread end is at |y| 505.5 = half the rack length 1011 (Elstock).
Measurement: dy 211.8 (ref. 210), dx 36.0, ymax 506.0 – all OK.

## Front axle

| Part | Lvl | Based on | What is verified / what is estimated |
| --- | --- | --- | --- |
| `Subframe` | 1 | [renaultbook – subframe](https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-perednego-podramnika) | from the source: what is on the subframe (ball joints, struts, engine link rod, rack, pressure pipe), 4 bolts replaced by threaded rods, lowering procedure; **shape, dimensions and mounting points estimated** (pressed longitudinals, rear crossmember, bushing forks and brackets, flanges under the anti-roll bar mounts) |
| `Bolt_subframe_FL/FR/RL/RR` (new) | 1 | renaultbook | M12 and position estimated |
| `Strut_subframe_L/R` (new) | 1 | renaultbook ("subframe struts, upper bolts") | existence from the source, shape and position estimated |
| `Console_linkage_engine` (new) | 1 | renaultbook ("power unit support") | fork for the rear engine link rod (Powertrain) on the crossmember; position from the end of the Powertrain link rod |
| `Damper_front_*` | 3 | [TRW JGM1152T](https://spareto.com/products/trw-shock-absorber/jgm1152t): Ø 45, 350/503, piston rod 20; [renaultbook – strut](https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-stoyki-peredney-podveski) | strut length 460 (within range); no strut caster (no source) |
| `Fork_damper_*`, `Bolt_fork_damper_*_1/2` (new) | 1 | renaultbook: bolts at the bottom of the damper, mark the position with a marker | 2 bolts lengthwise with the nut at the rear; M14/21 mm spanner estimate |
| `Bracket_hose_on_strut_*` (new) | 1 | renaultbook: brake hose bracket bolt on the strut | position on the strut estimated |
| `Damper_rod_front_*` | 2 | TRW: Ø 20 | — |
| `Bump_stop_dust_boot_*` (new) | 1 | renaultbook (strut parts) | shape estimated |
| `Cup_spring_front_*` | 1 | estimate | — |
| `Spring_front_*` | 1 | [GSP 36000151](https://spareto.com/products/gsp-suspension-spring/36000151) for **Sandero II** (OE 540100658R): 313 / Ø 155 / wire 12 | not confirmed for Logan II; compressed in the model to ~166 under the weight of the car (estimate), 4.5 coils, closed ends |
| `Upper_mount_*` | 2 | `INTERFACES.md` (Y ±0.561, top Z 0.877) + renaultbook (cap nut) | upper cup, rubber bushing, cap, piston rod nut; dimensions estimated |
| `Bearing_upper_mount_*` (new) | 1 | estimate | — |
| `Steering_knuckle_*` | 2 | renaultbook (bearing in the knuckle, bore 72 per the bearing) | cast: bearing housing, lug into the fork, ball joint eye with pinch bolt, steering arm with track rod end eye, caliper carrier lugs, ABS sensor hole; shape simplified |
| `Bolt_ball_joint_*` (new) | 1 | renaultbook: pin clamped in the knuckle, levered out with a bar | M10 estimate |
| `Bearing_front_*` | 3 | [VKBA 3637](https://shop.rolling.hu/catalog-item/SCHAEFFLER/passenger-cars-wheel-hub/18580): 37 × 72 × 37 ABS for LOGAN MCV II 1.2 i LPG; [renaultbook – bearing](https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-perednego-kolesnogo-podshipnika) | pressing procedure (tubes 36.5/50/65/70) in `faults` |
| `Circlip_bearing_*`, `Reluctor_ring_ABS_*` (new) | 1 | renaultbook | dimensions estimated |
| `Hub_front_*` | 2 | renaultbook (hub pressed into the bearing) | — |
| `Flange_hub_*` | 3 | [tirewheelguide](https://tirewheelguide.com/sizes/dacia/logan/2014/): 4×100, M12×1.5, DIA 60.1 | new: 4 threaded holes and a Ø59 centring spigot; flange face \|y\| 0.7803 = inner side of the 6 mm disc hat (Brakes 0.7805–0.7865), the spigot passes through the disc bore; thickness estimated |
| `Lower_arm_*` | 3 | [Delphi TC3920](https://spareto.com/products/delphi-track-control-arm/tc3920) (OE 545010294R …, Logan 2012–): **371 × 234 × 92**, sheet steel; [FAG 821 1058 10](https://spareto.com/products/fag-track-control-arm/821-1058-10) same OE | outline from the source (measurement 0 mm), pressings simplified; ball joint and bushings pressed in |
| `Bushing_arm_front/rear_*` | 2 | Delphi (arm with bushings) | front one horizontal (lengthwise), rear one vertical; dimensions estimated |
| `Bolt_arm_front/rear_*` (new) | 1 | renaultbook | M12 estimate |
| `Ball_joint_*` | 2 | Delphi (with ball joint); [SASIC 7474018](https://spareto.com/products/sasic-track-control-arm/7474018) pin Ø 18 (older OE) | the ball joint can only be replaced with the arm |
| `Link_rod_anti_roll_bar_*` | 2 | Logan II 1.2 16V drop links: 74–80 mm, most often 78, M8×1.25 (oscaro.com / piecesauto.fr – search engine results only, the pages returned 403) | position on the arm estimated |
| `Anti_roll_bar`, `Bush_anti_roll_bar_*` | 1 | Logan bush OE 6001547140 inner Ø 23 (SASIC/MAPCO, search engine) | whether it applies to the Logan II 1.2 is not verified; routing estimated – bar centre lowered to z 0.195 below the exhaust level |
| `Caliper_bush_anti_roll_bar_*` (new) | 1 | estimate | 2 M8 bolts |

## Steering

| Part | Lvl | Based on | What is verified / what is estimated |
| --- | --- | --- | --- |
| `Rack_steering` | 3 | [Elstock 11-1882](https://spareto.com/products/elstock-steering-gear/11-1882) (JTEKT, OE 490011431R, Logan 2012–, LHD): length 1011, hydraulic, 3.2 turns, inlet 11 / outlet 12 mm, holes 12 mm, input shaft height 85 | length 1011 = between the ends of the inner ball joints (measured via `Tie_rod_*` ymax); position on the crossmember (x −0.18, z 0.30) estimated |
| `Pipes_rack` (new) | 1 | Elstock | simplified |
| `Pinion_steering` | 2 | Elstock: input shaft 85 above the axis | inclination estimated |
| `Fitting_pressure_rack`, `Fitting_return_rack` (new) | 2 | Elstock: 11 / 12 mm | spanner sizes estimated |
| `Clip_rack_L/R` + `Bolt_clip_rack_*` (new bolts) | 2 / 1 | Elstock (holes 12), renaultbook | M10 estimate |
| `Tie_rod_*` | 3 | see the section above | — |
| `Lock_nut_rod_*` (new) | 3 | MOOG/FAG M14×1.5; renaultbook (locknut when replacing) | 22 mm spanner estimate |
| `Rod_end_*` | 2 | [FAG 840 1020 10](https://spareto.com/products/fag-tie-rod-end/840-1020-10) (OE 485202867R, Logan 2004–): taper 12.2, M14×1.5 | length and shape estimated |
| `Ball_joint_end_*` (new) | 2 | FAG: taper 12.2 | — |
| `Nut_pin_end_*` (new) | 1 | estimate M10×1.25 | — |
| `Boot_seal_rack_L/R` | 1 | renaultbook (the bellows is removed before replacing the rod) | pleated bellows with clips; dimensions estimated |
| `Universal_joint_steering_lower` + `Bolt_universal_joint_steering` (new) | 1 | renaultbook: the universal joint bolt is slackened before lowering the subframe | dimensions estimated |
| `Intermediate_shaft_steering` | 1 | upper end = interface point | — |
| `Universal_joint_steering_upper` | 2 | `INTERFACES.md` (−0.59; 0.32; 0.53) | — |
| `Grommet_intermediate_shaft` (new) | 1 | estimate | — |
| `Power_steering_pump` | 2 | TRW JPR1039 (OE 491101451R / 491108936R; Logan II / MCV II 1.2 16V incl. LPG): ZF, 100 bar, mounting spacing 80, suction 16 ([onlinecarparts](https://www.onlinecarparts.co.uk/trw-12856308.html), data from search engine results, page 403) | **position estimated**: on the front side of the engine above the alternator, pulley in the plane of the accessory belt |
| `Pulley_power_steering_pump`, `Bracket_power_steering_pump` (new) | 1 | estimate (spacing 80 from the source) | — |
| `Power_steering_reservoir` | 1 | [Dacia handbook NU 993-8 p. 4.11](https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf): reservoir "4 or 5" depending on the engine, MINI/MAXI when cold | **position estimated**; moved to (0.17; −0.50; 0.66) clear of the LPG harness |
| `Power_steering_hose_intake` + 2 clamps | 1 | suction 16 (TRW); clamps with pliers Ms. 583 (renaultbook) | routing estimated; above the pump it runs over the upper run of the accessory belt (belt z ≤ 0.627, hose z ≈ 0.665) |
| `Power_steering_hose_pressure`, `Power_steering_hose_return` + clamp | 1 | renaultbook (pressure pipe on the subframe) | routing estimated, kept clear of the block, belt, alternator, exhaust and cooling hoses |

## Moved interface points

| Point | Old | New | Why / source |
| --- | --- | --- | --- |
| Power steering pump | (0.30; −0.30; 0.55) | centre (0.39; −0.237; 0.565), pulley in the belt plane y −0.270 | the old point lay inside the head/timing cover of the Powertrain engine and the pulley was out of the plane of the `Accessory_belt` (y −0.275…−0.265). The new position is an **estimate** (I found no source for the position), only free of collisions. **Powertrain (EngineCooling)**: the accessory belt should go round the pump pulley (at present it cuts it). |
| Power steering reservoir | (0.20; −0.55; 0.72) | (0.17; −0.50; 0.66) | it collided with `LPG_ECU` and `LPG_harness_switch`; position still an estimate |

The other points (wheel centres, top mounts Y ±0.561 / Z 0.877, column joint (−0.59; 0.32; 0.53),
wheel seating face |y| 0.7865) unchanged. The hub flange face is inboard by the thickness of the disc hat
(6 mm), |y| 0.7803 (0.2 mm gap to avoid a coplanar collision).

## Collisions with other systems (against `dacia-logan.blend`, BVH)

Intentional contacts (part to part): `Console_linkage_engine` × `Link_engine_rear` (link rod bolt),
`Bracket_hose_on_strut_*` × `Brake_hose_*` (hose in the bracket), `Steering_knuckle_*` × `Sensor_ABS_*`
(sensor in the knuckle hole), `Universal_joint_steering_upper` × `Steering_column` (column joint),
`Pulley_power_steering_pump` × `Accessory_belt` (the belt should run over the pulley).

Other packages' parts that need to be moved (reported to the owners):

- **The exhaust** (`Front_pipe`, GearboxExhaust) passes through the steering rack at x −0.2, z 0.29.
  There is a gap between the top face of the subframe crossmember (z 0.205) and the bottom of the rack (z 0.27); at
  x −0.15…−0.30 the exhaust should run at a height of ~0.24 (the anti-roll bar is lowered to z 0.195 in that section).
- **Gear shift cables** (`Cable_shift_1/2`, GearboxExhaust) run across the lower universal joint and the steering
  intermediate shaft (x −0.2, y 0.22, z 0.39–0.42); move above z 0.43 or towards the car's centreline.
- **Harness to the cabin** (`Harness_to_cabin`, Engine_control) runs through the left strut (piston rod,
  bump stop, spring) at x 0, y 0.56, z 0.78–0.82; route it round the damper tower.

Solved from L2 by my own change: the lower arm and front bushing no longer cut `Differential`,
the anti-roll bar and drop links do not cut `Hose_breather_tank`, the knuckle does not cut the outer driveshaft joints,
the power steering hoses do not cut the engine, alternator or cooling hoses, the hub flange does not sit
inside the disc.

## What could not be found out (open)

- Tightening torques and bolt sizes of the Logan II front axle and steering (renaultbook gives them only
  in pictures, which I did not read) – all bolts are estimates.
- Position of the power steering reservoir and pump on the D4F engine (the handbook shows 2 reservoir versions).
- A spring specifically for the Logan II 1.2 (only Sandero II), anti-roll bar diameter for the Logan II.
- Strut caster and camber inclination, toe (renaultbook has the values only in pictures).
- Exact shape of the arm and subframe pressings, top mount (dimensions).
