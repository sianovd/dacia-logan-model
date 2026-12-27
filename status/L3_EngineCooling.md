# L3 EngineCooling – D4F engine and cooling (systems Engine, Cooling)

Script `scripts/EngineCooling_L3.py` → `parts/EngineCooling_L3.blend` (collections `Motor`, `Cooling`),
previews `renders/EngineCooling_L3.png`, `_valve_clearance.png` (without the rocker cover), `_timing.png`
(without the timing covers and reservoir), `_cooling.png`, `_oil_from_behind.png`, `_water_chamber.png`.
Reference `reference/L3_EngineCooling.csv`, measurements `measurements/L3_EngineCooling/` (`SUMMARY.md`,
`comparison.csv`), collisions `measurements/L3_EngineCooling/collisions.py` → `collisions.csv`. Status as of 2026-12-13.

**Main sources** (the link is in the `source` tag of each part):
- Renault Technical Note 6004A "D4D/D4F" (77 11 328 182, 07/2004, pdfcoffee.com) – dimensions and
  tightening torques: head 99 ± 0.05 mm, head gasket 0.49 ± 0.04 mm, valve clearances,
  head bolts, timing gear, pumps, oil filter, sump.
- renaultbook.ru, Logan 2 D4F – procedures: valve clearance adjustment, rocker cover, timing belt, water
  pump, water chamber with thermostat, cooling diagram, oil change, sump, oil pressure,
  compression test, engine mountings.
- auto-data.net (bore 69, stroke 76.8), Nissens 637627 (radiator 510 × 398 × 16 mm, necks 35 mm),
  Hengst H97W12 (filter Ø 65 × 64 mm), cliosport forum (filter at the back of the block above the driveshaft),
  vladbranianu/mechanical-presentations (SOHC, rockers with adjusting screws, no hydraulics).

**Levels:** L3 = modelled repair detail and at the same time a key dimension or position from a source.
L2 = dimension or position from a source, shape estimated. L1 = estimate (the repair detail is modelled,
position and shape estimated).

## Counts

| System | before (Powertrain_L2) | after (L3) | levels after |
| --- | --- | --- | --- |
| Motor | 26 (L1 18, L2 8) | 92 | L1 52, L2 38, L3 2 |
| Cooling | 14 (L1 13, L2 1) | 51 | L1 38, L2 9, L3 4 |

Measurement: 26 dimensions with a reference, 26 OK, mean deviation 0.3 % (largest is the spark plug well +1.5 mm).
The model is built from the same numbers, so "OK" is agreement with the source, not independent verification.

## Motor

**Valve gear – valve clearance (the main repair target).** The D4F is SOHC 16V: one camshaft
in the head, two rocker shafts, rockers with an adjusting screw and locknut, **no hydraulic
tappets or shims**. Parts `Camshaft`, `Shaft_rocker_intake`, `Shaft_rocker_exhaust`,
`Rocker_intake_1-4` (forked, straddling the spark plug well), `Rocker_exhaust_1-4`,
`Adjusting_bolts_intake/exhaust_1-4`, `Valves_intake/exhaust_1-4` – L1 (position estimated), values in the tag:
cold clearance intake 0.10 ± 0.05, exhaust 0.15 ± 0.05 mm (TN; another table in the TN gives 0.05–0.15 / 0.10–0.20
depending on the grooved camshaft version), locknut 10 Nm, renaultbook procedure (TDC pin Mot. 1054 into
the flywheel, then by angles +20° E1/E3, +240° A1/A3, +120° E2/E4, +240° A2/A4). Unknown: exact
position of the rocker shafts and valves in the head.

**Rocker_cover** (L2) – 4 mm shell, spark plug wells bored; fitting: new gasket,
silicone at camshaft bearings 1 and 5, 12 Nm (TN), renaultbook procedure. **Seal_rocker_cover** (L2),
**Bolts_rocker_cover** (L1). **Spark_plug_well_1-4** (L2) – Ø 30 mm tubes from the spark plug seat
Z 0.625 to the top of the cover (115 mm) per IgnitionElectrics_L3 (NGK LZKAR7B, thread 26.5 mm);
the head and cover have Ø 30 holes and a Ø 12 thread drilled at these places.

**Cylinder_head** (L3) – height 99 mm (TN), bolts `Bolt_head_01-10` (L2): 20 Nm, slacken,
20 Nm + 230° ± 6°, new, not oiled (TN, renaultbook). Head plan size 200 × 305 mm estimate.
**Head_gasket** (L3) – 0.49 mm, 2 dowels, mark on the oil filter side (TN).
**Cylinder_block** (L1 shape), **Cylinder_bore_1-4** and **Piston_1-4** (L2, bore 69), **Crankshaft** (L2,
main journals Ø 44 mm), cylinder 1 at the flywheel end, order 1-3-4-2.

**Breathing and oil (oil consumption).** `Separator_oil` (L1) on the rocker cover,
`Breather_crankcase` (L2) to the intake – it lies across HT lead 1, which matches renaultbook (when
removing the coil the hose is pushed aside), the faults mention this. `Breather_neck_block` + `Hose_breather_block`
(L2, renaultbook: the "oil vapour pipe" is disconnected when removing the exhaust manifold) at the back of the block,
runs below the engine wiring harness. `Oil_filler_neck` + cap (L1), `Dipstick_oil` (L2) + handle,
`Oil_sump` (L1, 10 Nm, silicone), `Drain_bolt` (L1, 20 Nm, new washer),
`Cover_flywheel_lower` (L1), `Bracket_oil_filter` (L1), `Oil_filter` (L2, Ø 65 × 64,
spanner Mot. 1330 Ø 66, 10–20 Nm) at the back of the block.

**Timing gear.** `Timing_belt` (L1, tooth profile and width unknown), `Timing_gear_crank`,
`Pulley_cam` (twice the number of teeth), `Tensioner_pulley_timing` (L2 – eccentric, 6 mm Allen key,
nut 24 Nm, six crankshaft revolutions; the D4F has no idler pulley), `Body_oil_pump` (mark
of the crank wheel against the body), `Cover_timing` (L2), `Cover_timing_lower`, `Pulley_crankshaft`
(L2, 40 Nm + 150° ± 6° per renaultbook; older TN 40 Nm + 70°), `Flywheel` (L2),
`Plug_hole_pin_TDC` (L1), `Accessory_belt` (L1) – goes round the crankshaft pulley, alternator
and power steering pump (pulley positions from IgnitionElectrics_L3 and FrontAxle_L3), tension
260 Hz alternator / 210 Hz power steering (TN). `Accessory_bracket` (L1, 50 Nm).

**Mountings.** `Mount_engine_right` (L2) + `Bracket_mount_right` (L1) + `Bolts_mount_right`
(L2, 62 Nm), `Link_engine_rear` (L2, 105 Nm on the engine, 62 Nm bracket on the frame) + `Bolts_linkage`,
`Mount_gearbox_left` + bolts (L1, torque not found). `Label_engine` (L2).

## Cooling

**Radiator** (L3, core 510 × 398 × 16, Nissens), tanks, necks (L2, Ø 35), bleed neck,
bushings, `Fan` + motor + shroud (L1). Removal downwards (bumper, fan, condenser).
**Water_chamber_thermostat** (L3) at the gearbox end of the head: 3 bolts 10 Nm (`Bolt_water_chamber_1-3`,
L2), new gasket (`Seal_water_chamber`, L2), `Thermostat` (L2) inside the chamber (spring clip),
`Bleed_bolt_1`; cover the TDC sensor with a rag during removal (renaultbook) – which is why the chamber
sits just in front of the clutch bellhousing. Thermostat opening temperature unknown. **Water_pump** (L2,
self-tapping bolts 12 Nm renaultbook / 9 Nm TN) behind the timing belt + pulley,
**Inlet_pipe_pump** (L2, 1 bolt 12 Nm, new seal, from below) + expansion hose neck.
**Hose_upper** and **Hose_lower** (L3, diameter per the radiator necks, routing estimated) with clamps,
**Expansion_tank** + cap (L1), `Hose_expansion`, `Hose_bleed`, heater
`Hose_heater_supply`, `Hose_heater_supply_heater_core`, `Hose_heater_outlet_heater_core`,
`Hose_heater_outlet` (L1), `T_piece_LPG_supply`, `T_piece_LPG_outlet` (L1), `Bleed_bolt_2`.

## Moved interface points

No point from `INTERFACES.md` has moved. The LPG reducer connection stays: supply T-piece
(-0.30; 0.00; 0.62), return T-piece (-0.30; -0.06; 0.60); the hose ends at the reducer belong to FuelLPG.
The heater passages through the bulkhead stay at (-0.58; -0.05; 0.60) and (-0.58; -0.10; 0.58). Spark plug seat
Z 0.625 shared with IgnitionElectrics_L3.

Moved parts (not interface points), old → new:
- `Oil_filter`: front → back of the block, centre (0.073; -0.155; 0.43), axis X. Source: cliosport
  (filter at the back above the right driveshaft), renaultbook oil pressure (sensor behind the heat shield).
- `Oil_filler_neck`: (0.305; -0.192; 0.725) → end at the timing end, cap (0.345; -0.252; 0.784);
  clear of the air filter housing. Estimate.
- `Dipstick_oil`: handle → (0.45; -0.19; 0.743), tube along the face of the block behind the alternator. Estimate.
- `Mount_engine_right`: (0.21–0.29; -0.36…-0.28; 0.62–0.68) → (0.20–0.29; -0.40…-0.33;
  0.735–0.79), bracket on the head above the timing gear (renaultbook timing). Shape estimated.
- `Expansion_tank`: (0.38–0.52; -0.60…-0.44; 0.55–0.72) → (0.225–0.33; -0.545…-0.445;
  0.645–0.745), between the power steering hose, inner wing and purge hose. Estimate.
- `Hose_lower`: now ends on the pump inlet pipe at the back (0.072; -0.250; 0.425) per
  the renaultbook cooling diagram.
- `Label_engine`: on the face of the block below the intake (renaultbook).

## Collisions (against `dacia-logan.blend` + L3 packages, BVH)

Fixed on my side: plug wells, separator vs. HT leads, oil neck vs. air filter,
dipstick vs. alternator and intake, water chamber vs. clutch bellhousing and coil, link rod, multifunction bracket,
reservoir vs. purge, LPG ECU, wing and power steering hose, breather hose vs. harness.

Remaining (intentional or another package's part):
- Screwed in / fitted on: `Cylinder_block` × `Sensor_knock`, `Sensor_pressure_oil`; spark plugs in the head;
  intake flange and bolts on the head; T-pieces × LPG hoses; heater hoses × grommet and bulkhead;
  `Link_engine_rear` / `Bolts_linkage` × `Console_linkage_engine` (bolt through the bracket);
  radiator bushings × `Front_panel`.
- Others': `Fuel_line` and `LPG_small_hose_compensation` (FuelLPG) run through the right engine mounting;
  `Power_steering_hose_intake` (FrontAxle) passes through `Accessory_belt`;
  `Connector_sensor_TDC` (Engine_control) intrudes into the upper hose clamp at the water chamber;
  `EC_Clamp_cable_lambda_upper` in `Cover_timing`; `Hose_bleed` slightly in `Front_panel`
  (upper crossmember, the front end shape is an estimate).

## Open questions (a photo of the actual car will decide)

1. On which side of the block is the oil filter (at the back above the driveshaft?) and where are the oil filler neck and dipstick.
2. Position, shape and size of the expansion reservoir; where the heater return branches off.
3. Shape of the right engine mounting bracket and the routing of the LPG hoses around it.
4. Camshaft version (with groove or without) – decides which valve clearance table applies; thermostat temperature.
