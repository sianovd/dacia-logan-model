# L3 FuelLPG – status (systems Fuel_Intake and LPG)

Script `scripts/FuelLPG_L3.py` (standalone, does not load L2) → `parts/FuelLPG_L3.blend`, renders
`renders/FuelLPG_L3*.png`, reference `reference/L3_FuelLPG.csv`, measurements `measurements/L3_FuelLPG/`.

| System | L2 (Powertrain_L2) | L3 | of which level 1 / 2 / 3 |
|---|---|---|---|
| Fuel_Intake | 28 (15 / 13 / 0) | 82 | 24 / 44 / 14 |
| LPG | 30 (29 / 1 / 0) | 77 | 36 / 41 / 0 |

Measurement: 8 reference dimensions, 8 OK (LPG tank 600 × 600 × 200 and centre −3.20/0/0.36, M8 nozzle).

## Identification of factory LPG (Logan MCV II 2014, D4F 732/734 LPG)

- The factory Dacia "LPG ready" installation is done by a Polish company (production of Logan/Sandero LPG): **Landi Renzo
  system, Omegas generation** (se.pl, Auto Świat). Verified from several sources at the "Landi Renzo" level, the Omegas
  generation from the Omegas manual and OE parts.
- Parts with a Renault OE number: gas-phase filter **Landi Renzo FL-ONE** (OE 169191877R / 169193708R),
  liquid-phase filter in the reducer valve OE 169198413R "Logan/Sandero 1.2 Omegas" (agsiedlik).
  That filter belongs to the **LI10** reducer – so the reducer is modelled as an LI10 (level 1, not verified by the label;
  the Omegas manual also describes the IG1).
- Fuel pump: Magneti Marelli module MAM00157M = OE 172022377R (3 bar, 80 l/h), explicitly for
  Logan MCV II 1.2 LPG D4F 734 (winparts).

## Sources

| Abbreviation | Link |
|---|---|
| RB_* | renaultbook.com (Logan II / Sandero II D4F: air filter, intake manifold, throttle body, rail and injectors, tank and module, fuel lines, vapour canister) – URL in the script header |
| OMEGAS | https://hybridsupply.de/wp-content/uploads/hsd_9462.pdf (Landi Renzo Omegas installation manual) |
| LR_LI10 | agsiedlik.pl – filter OE 169198413R for Logan/Sandero 1.2 Omegas |
| FLONE | Landi Renzo FL-ONE, OE 169191877R / 169193708R |
| RS | roulez-serein.fr (Dacia LPG servicing: filters, "capteur MAP" on the rail, intervals) |
| SE | se.pl (Sandero 1.2 16V factory LPG: filler valve under the fuel filler flap, 34 l tank under the boot) |
| STAKO | https://nagaz24.com/stako-zbiornik-wewn-600-200-42-ztw (toroid 600/200, 42 l) |
| AT02 | agsiedlik.pl – Tomasetto AT02 toroidal multivalve (filling Ø8 M12x1, take-off Ø6 M10x1, 11 W coil) |
| MM_MODULE | winparts – Magneti Marelli MAM00157M |
| AD, AD_LPG | auto-data.net (petrol 50 l; LPG 32 l usable) |

## Parts – Fuel_Intake

| Part | Lvl | Source | Verified | Estimate | Unknown |
|---|---|---|---|---|---|
| Intake_inlet_grille, Intake_snorkel | 2 | RB_AIRBOX | the snorkel runs from the front panel to the housing, disconnects at both ends | shape and diameter of the funnel, position just behind the grille under the upper front crossmember | exact shape of the inlet (how much snow would block it) |
| Air_filter_housing/cover/bolts/clip/element/frame/neck | 3/2/1 | RB_AIRBOX | housing on the head cover, prise off, slide right off the throttle body; clamp (4), hose (5) oil and (6) gearbox; cover on screws (1) | housing size, number of screws, element size | catalogue size of the D4F element |
| Air_filter_outlet, _clamp_flap | 2/3 | RB_AIRBOX, RB_THROTTLE | elbow onto the throttle body with a clamp | shape of the elbow | clamp type |
| Intake_plenum, arm_1..4, flange, seal, bolts (12)/(13), tongue, seal_flap | 3/2/1 | RB_INTAKE, RB_THROTTLE | removal procedure, bolts to the cover and to the head 6 Nm → 10 Nm, Loctite, new gasket; throttle body 9 Nm | shape of the plenum and runners, number of bolts | – |
| Fuel_rail + bolts, drzaky, fitting | 3/2 | RB_FUEL | 3.5 bar, 80–120 l/h, screws (1), quick coupling | M6/10 mm spanner | – |
| Injector_1..4, clips, sockets | 3/2/1 | RB_FUEL | clip (2), new O-rings and clips, calibration | shape | – |
| Fuel_tank (+dome, straps, bolts, heat_shield) | 2/1 | AD, RB_TANK | 50 l, removal from below past the right rear wheel, heat shield | shape and mounting | tank shape |
| Filler_pipe_petrol, Breather_filler_pipes, Filler_neck_petrol, cap | 2/1 | RB_TANK | removal past the right rear wheel, neck at the right rear | routing behind the wheel arch, clear of the boot trim | – |
| Fuel_pump_module, nut, seal, socket, fittings, Hatch_pump | 3/2 | RB_TANK, MM_MODULE | hatch under the seat cushion (Car. 1363), nut Mot. 1397, marks 9/10/11, supply (5) and return (6), OE 172022377R | module dimensions | where the return goes |
| Fuel_filter | 1 | RB_FUEL, RB_TANK | renaultbook does not list an external filter for the D4F | only the strainer in the module | whether there is an external filter (look under the car) |
| Fuel_line | 2 | RB_LINES | 8/10 mm, Legris/Raymond quick couplings, joint ≥ 50 cm from the catalytic converter | routing on the right under the floor | – |
| Canister_vapour, Valve_breather_canister, hose | 2/1 | RB_EVAP, RB_INTAKE | canister behind the right front wing, valve to the intake | hose routing | – |
| Hose_vacuum_booster | 2 | RB_INTAKE | disconnected when removing the intake | routing | – |

## Parts – LPG

| Part | Lvl | Source | Verified | Estimate | Unknown |
|---|---|---|---|---|---|
| LPG_tank, label, console, bolts | 2/1 | STAKO, AD_LPG, SE, INTERFACES | toroid in the well, 32–34 l usable, centre from the interface | type tank 600/200 (OE not verified), feet and bolts | manufacturer and date on the label |
| LPG_multivalve, coil, sensor_level, connectors | 2/1 | AT02, OMEGAS | function, Ø8/Ø6 connections, 12 V 11 W coil | valve type, connector positions | multivalve manufacturer |
| LPG_cover_multivalve, breather_cover, grommet_floor | 1 | STAKO | the cover and the vent to under the car exist | dimensions | – |
| LPG_filler_neck, plug, filler_line | 2/1 | SE, AT02 | filler valve under the flap beside petrol | routing behind the boot trim, under the floor | shape and adapter |
| LPG_line, clip | 1 | OMEGAS | Ø6 copper, ≥ 150 mm from the exhaust | routing on the right under the floor | actual routing |
| LPG_reducer, bracket, bolts, solenoid_valve + coil + connector, sensor_temperature + connector | 1/2 | OMEGAS, LR_LI10 | on the body below the radiator edge, heating in parallel with the heater, 11 W coil, NTC 4.7 kΩ SICMA 2, liquid-phase filter OE 169198413R | type LI10, position behind the right damper tower | type and location from the label |
| LPG_hose_cooling_*, spony, small_hose_compensation | 2/1 | OMEGAS | 15/23 mm to the heater T-pieces (EngineCooling `T_piece_LPG_*`), MAP hose 5/10 | routing | – |
| LPG_hose_reducer_filter, LPG_filter, spony, LPG_hose_filter_rail | 2 | OMEGAS, FLONE, RS | FL-ONE, Ø14, lengths 0.55 m (max 0.70) and 0.23 m (max 0.25), heights reducer < filter < rail | filter position, body size | – |
| LPG_rail_injectors, bolts, bracket, sensor_pressure + connector, injector_1..4 + konektory | 2/1 | OMEGAS, RS | 4 injectors, 2× M6, pressure and temperature sensor on the rail | position on the intake | – |
| LPG_small_hose_1..4, LPG_nozzle_1..4 | 2 | OMEGAS | 6/13 mm, lengths 0.13–0.16 m (max 0.18, difference max 2 cm), nozzle M8x1 Ø4 | nozzle location in the runner | – |
| LPG_ECU, connector_ECU, fuse | 1/2 | OMEGAS | vertical, clear of heat and water, 56-pin SICMA with lever, 20 A fuse | location at the right front by the radiator | actual location |
| LPG_harness*, LPG_grommet_bulkhead | 1 | OMEGAS | interruption of the petrol injectors, branches to the coils | routing | – |

## Moved interface points

| Object | L2 | L3 | Reason / source |
|---|---|---|---|
| Filler_neck_petrol | (−2.95, −0.84, 0.78) | (−2.975, −0.84, 0.79) | into the neck bowl under `Flap_tank` (Body) |
| LPG_filler_neck | (−2.95, −0.84, 0.72) | (−2.918, −0.856→−0.811, 0.775) | beside petrol under the flap (SE), inside the body side |
| Canister_vapour | (0.55, −0.66, 0.45) | (0.46, −0.745, 0.50) | between the inner and outer wing (RB_EVAP), clear of the expansion reservoir |
| Fuel_tank | x −2.42..−1.78, z 0.215–0.315 | x −2.43..−1.83, z 0.235–0.345; dome y ≤ 0.235 | above the exhaust and behind the floor step, clear of the handbrake cable (RearBrakesWheels) |
| Fuel_pump_module / Hatch_pump | module z 0.33–0.38; hatch z 0.38 | module z 0.23–0.37; hatch z 0.437–0.449 in the floor | hatch flush with the raised floor under the seat cushion (RB_TANK) |
| LPG_reducer | (−0.18..−0.06, −0.50..−0.38, 0.52–0.64) | base (−0.22, −0.45, 0.60), valve above the brake pipe | clear of `Brake_piping_FR` and the damper tower |
| LPG_ECU | (0.20..0.32, −0.60..−0.57, 0.62–0.74) | (0.39..0.42, −0.66..−0.54, 0.60–0.72) | clear of the new inner wing (BodyGlass) and the expansion reservoir (EngineCooling) |
| LPG_filter | (0.47, −0.30, 0.72) | (0.40, −0.33, 0.665) | heights reducer < filter < rail (OMEGAS), clear of the canister valve |
| LPG_rail_injectors | (0.47..0.51, −0.15..0.01, 0.60–0.64) | (0.477..0.513, −0.16..0.03, 0.683–0.717) | above the filter (OMEGAS) |
| Breather necks on the filter housing | underside of housing (0.30/0.25; 0.05) | oil (0.25, 0.064) on the +Y side; gearbox (0.117, 0.054) | hose ends in EngineCooling L3 and GearboxExhaust L3 |
| Heater T-pieces for the reducer | (−0.30, 0, 0.62) and (−0.30, −0.06, 0.60) | unchanged | EngineCooling `T_piece_LPG_*` |
| Risers of the LPG line, filler line and multivalve wires | (−2.93..−2.95, −0.24..−0.28) at the rim of the well | (−2.89..−2.91, −0.30..−0.34), clear of the well wall; down into the well only through the grommet opening (−3.205, 0) | grommet opening in `Well_spare_wheel` (BodyGlass L3) |
| LPG_harness_switch end | – | (−1.30, 0.04, 0.425) at `LPG_switch` | along the floor to the tunnel, over the tunnel under the console |

## Remaining collisions (check against `dacia-logan.blend` and all L3 packages)

Intentional contacts: intake bolts into `Cylinder_head`; filter elbow and seal on `Throttle_body`; sensors and screws
of Engine_control in `Intake_plenum`; injector sockets × `Connector_injector_*`; canister valve × its
connector; reducer hoses × T-pieces and heater hoses; filter necks × breather hoses; grommets in the spare
wheel well, in the floor and in the bulkhead; reducer bracket on the damper tower; switch wire into the console and to the switch;
petrol and LPG necks in the body side (neck bowl).

Only in `dacia-logan.blend` (older L2 parts, already solved in the L3 packages): `Fuel_rail` × L2
`Connector_injector_*`, `Intake_plenum` × L2 Engine_control harnesses, `Intake_runner_4`/`Injector_4_socket` ×
L2 `Dipstick_oil`, `Air_filter_housing` × L2 `Oil_filler_neck`, `LPG_ECU` × L2 `Expansion_tank`.

## Open questions (a photo of the actual car will decide)

1. Label and location of the reducer (LI10 or IG1, left/right, on the tower or on the bulkhead).
2. Location of the LPG ECU and fuse.
3. Where the FL-ONE filter and the injector rail sit (on the intake at the front?).
4. Tank manufacturer and label (date of manufacture – service life 10 years) and multivalve type.
5. Is there an external petrol filter under the car?
6. Layout under the fuel filler flap (LPG filler valve beside petrol?).
7. Shape of the intake inlet behind the grille (where snow goes through).
