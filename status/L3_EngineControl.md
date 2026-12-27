# L3 Engine_control (ECU, sensors, harnesses, connectors, grounds)

Script `scripts/EngineControl_L3.py` (standalone, does not load the L2 .blend) writes `parts/EngineControl_L3.blend`
(Engine_control collection only) and previews `renders/EngineControl_L3*.png`. Reference `reference/L3_EngineControl.csv`,
measurements and collisions in `measurements/L3_EngineControl/`.

Object count: 59 (L2 10, L1 49) -> 86 (L3 3, L2 21, L1 62). Each connector is a separate object with an interface
seal, wire seal, locking latch and pins (if the number is known); properties `pins` and `water`
(where water or snow can get at it).

## Parts

| Part | Level | Source | Verified | Estimate | Unknown |
|---|---|---|---|---|---|
| ECU, Connector_ECU_A/B, EC_ECU_bracket, EC_ECU_nut_1/2 | 1 | renaultbook ECU (procedure, nuts 8 Nm); ecubackup, MD-Flasher (EMS3125), arabdiag (Valeo V42) | removal procedure, tightening torque, type most likely Continental EMS3125 | location front left between the strut tower and the fuse box on the inner wing, shape, bracket | actual location, type (label), number of connectors and pins |
| Throttle_body, Throttle_body_neck | 3 | Pierburg 7.03703.00.0 (winparts), renaultbook throttle body | 40 mm, electric, D4F 732 and 734 LPG, 4 bolts 9 Nm, new seal, initialisation | body shape | number of pins |
| Throttle_body_motor, Connector_throttle_body, EC_Bolt_throttle_body_1..4 | 2 / 2 / 1 | Pierburg, renaultbook | 9 Nm | 6 pins (usual arrangement), M6 | pinout per catalogue |
| Sensor_TDC, EC_Bolt_sensor_TDC_1/2, Cable_sensor_TDC, Connector_sensor_TDC, EC_Bracket_harness_TDC | 2 / 1 / 1 / 2 / 1 | Hella 6PU 009 110-871 (OE 8200772182, 2 pins, bolted, Logan MCV II D4F 732); renaultbook TDC sensor; cliosport (on top of the bellhousing at the block end) | 2 pins, bolt fixing, harness bracket (1), connector (2) | exact location on the bellhousing, M5 bolts | GoodMecano gives the timing side - contradiction |
| Sensor_pressure_intake, EC_Bolt_MAP, Connector_MAP | 2 / 1 / 2 | renaultbook intake (connector (5)), autopartspro (OE 8200719629, 3 pins) | 3 pins, one bolt, O-ring | location on the front wall of the intake manifold | - |
| Sensor_temperature_air, Connector_temperature_air | 2 / 1 | renaultbook intake (separate connector (6)) | separate sensor | 2 pins, location | - |
| Sensor_temperature_fluid, Connector_temperature_fluid | 1 | renaultbook temperature sensor (seal, seating face, remove the filter) | seal, procedure | in the boss on top of the water chamber (boss from EngineCooling L3), M12x1.5 / 19 mm | number of pins (2 or 3), location |
| Sensor_knock, Connector_knock | 3 / 2 | renaultbook (24 mm socket Emb. 1797, 20 Nm, behind the dipstick); autodoc (2 pins, OE 8200680689) | 24 mm, 20 Nm, 2 pins | exact location on the block | - |
| Sensor_pressure_oil, Connector_pressure_oil | 1 | renaultbook (at the rear of the block by the filter, per EngineCooling L3) | existence, side of the block | location above the filter, 22 mm, 1 pin | exact location |
| Lambda_upper, Cable_lambda_upper, Connector_lambda_upper, EC_Clamp_cable_lambda_upper, EC_Bracket_connector_lambda_upper | 2 / 1 / 2 / 1 / 1 | renaultbook manifold (connector (4), unclip the cable from the head); EPS 1.998.095 (4 wires, cable 450 mm, from a search result only) | M18x1.5, 22 mm, 4 wires | cable routing, connector location | OE number (contradictory) |
| Lambda_lower, Cable_lambda_lower, Connector_lambda_lower, EC_Bracket_connector_lambda_lower | 1 | renaultbook components (lower sensor exists) | existence | everything else | connector location |
| Sensor_speed, Connector_speed | 1 | estimate | - | on top of the JH3 | whether it exists at all on a car with ABS |
| Connector_injector_1..4, EC_Branch_injector_1..4, Harness_injector | 2 / 1 / 1 | renaultbook intake (injector connectors); position = Injector_N_socket (FuelLPG L3) | 2 pins, wire latch | routing | where the LPG harness taps into them |
| Connector_valve_canister | 1 | estimate | - | 2 pins, from below on the valve | - |
| Relay_main_Er5, Relay_pump_Er3, Fuse_Ef11, Fuse_Ef13 | 2 | fuseandrelay (Er5 35 A, Er3 20 A, Ef11 25 A, Ef13 15 A) | ratings | position in the fuse box | - |
| EC_Ground_point_MAS, EC_Ground_point_MAR, EC_Ground_wire_MAS/MAR | 2 / 1 | renaultbook list of ground points (MAS left longitudinal member, MAR right) | which longitudinal member | exact location | - |
| Grommet_bulkhead | 1 | estimate | - | location in the vertical bulkhead beside the pedal box | - |
| Harness_engine, Harness_engine_rear, EC_Clamp_harness_1..5, branches | 1 | estimate | - | routings | - |
| Harness_to_cabin | 1 | estimate | - | behind the strut tower, above the brake booster to the grommet | - |
| Harness_pedal_accelerator, Connector_pedal_accelerator | 1 / 2 | Hella 6PV 009 978-821 (6 pins); connector position on top of the pedal module OE 180022703R (InteriorLights L3, catalogue) | 6 pins, connector side | routing above the pedal box | - |
| Harness_OBD | 1 | klavkarr (socket at the bottom of the passenger glovebox) | ends in the socket | routing behind the dashboard | pin assignment |
| Harness_fuel_pump, Connector_fuel_pump | 1 | renaultbook tank | connector at the module | routing along the left sill beside the seat rail | - |

## Moved interface points

| Point | Original (L2) | New | Reason / source |
|---|---|---|---|
| ECU | (0.08-0.25, 0.56-0.60) | (0.118-0.27, 0.50-0.538, z 0.61-0.79), bracket on the inner wing | clash with the strut tower, inner wing (BodyGlass L3) and gearbox mounting; location still an estimate |
| Connector_ECU_A / B | (0.125/0.205, 0.58, 0.745) | (0.155/0.235, 0.519, 0.805) | with the ECU |
| Sensor_temperature_fluid | (0.30, 0.12, 0.58) | (0.215, 0.126, 0.616) vertical | boss on top of the water chamber (EngineCooling L3) |
| Connector_temperature_fluid | (0.32, 0.12, 0.58) | (0.215, 0.126, 0.651) | with it |
| Sensor_pressure_intake + Connector_MAP | (0.435, -0.025, top) | sensor (0.475, -0.058, 0.60) axis +X, connector (0.5075, -0.058, 0.60) | the top of the intake is taken by the runners and the LPG injector hoses (FuelLPG L3) |
| Sensor_temperature_air + connector | (0.44, 0.04, top) | sensor (0.475, 0.012, 0.60), connector (0.5025, 0.012, 0.60) | same |
| Throttle_body | centre y 0.095 | centre y 0.100, flange at y 0.067 | seats on Intake_seal_flap (FuelLPG L3); own seal removed, it is in FuelLPG |
| Connector_throttle_body | (0.475, 0.095, 0.675) | (0.4725, 0.100, 0.673) | with the throttle body |
| Sensor_TDC | tip per L2 | tip on the bellhousing radius at the 45 deg axis | Hella + cliosport, bellhousing from GearboxExhaust L3 |
| Connector_sensor_TDC | (0.37, 0.12, 0.56) | (0.310, 0.158, 0.580) | clear of the clutch bellhousing and the top hose clamp |
| Connector_knock | (0.35, -0.02, 0.50) | (0.368, -0.02, 0.47) | on the sensor axis |
| Sensor_pressure_oil + connector | (0.325, -0.02, 0.40) / (0.357, ...) | (0.114, -0.155, 0.479) / (0.079, -0.155, 0.479) | renaultbook: at the rear by the filter (EngineCooling L3); above the filter because of the catalyst |
| Connector_lambda_lower | (-0.04, 0.12, 0.56) | (0.0, 0.24, 0.56) in a bracket on the gearbox | was hanging loose behind the engine |
| Connector_injector_1..4 | (0.35, y+0.015, 0.70) | (0.381, socket y, 0.6635), plugged in from the side | Injector_N_socket sockets (FuelLPG L3) |
| Connector_valve_canister | (0.496, -0.18, 0.69) | (0.464, -0.176, 0.669) from below | the LPG rail is in front of the valve |
| Sensor_speed + connector | (0.12, 0.40, 0.36) | (0.20, 0.40, 0.505) / (0.20, 0.40, 0.543) | connector and harness outside the JH3 housing (GearboxExhaust L3) |
| Grommet_bulkhead | (-0.58, 0.53, 0.81) | (-0.58, 0.64, 0.75) | the pedal box is behind it, the bulkhead ends above it (from 0.856) |
| Connector_pedal_accelerator | (-0.93, 0.30, 0.49) | (-0.63, 0.29, 0.672) | connector on top of module OE 180022703R (InteriorLights L3) |
| Harness_OBD end | under the glovebox | (-1.06, -0.30, 0.575) from below into the socket | routing behind the dashboard (InteriorLights L3) |
| Harness_to_coil end | old coil connector | (0.258, 0.1235, 0.737) | Connector_coil (IgnitionElectrics L3) |

## Water and snow

Most exposed: Connector_sensor_TDC (on the bellhousing, spray from below), Connector_lambda_upper (below the drain from the
wiper area), ECU connectors (face upwards under the bonnet gap, location estimated), Grommet_bulkhead (leaks into the cabin onto
connectors under the dashboard), MAP and throttle body neck (snow drawn in through the snorkel). Text for each part in the `water` property.

## Remaining collisions (measurements/L3_EngineControl/collisions.txt)

Intentional (screwed in, inserted, passing through): sensors in the block, intake, manifold and catalyst; connectors in the injector
and valve sockets; fuses and relays in the fuse box; ground points on the longitudinal members; OBD harness in the socket;
throttle body in the Air_filter_outlet neck (hose fitted onto the throttle body inlet).

To be resolved elsewhere: Sensor_temperature_fluid and its branch vs Ignition_coil (the EngineCooling boss ends at z 0.616,
the coil starts at z 0.62); Harness_fuel_pump vs Floor_rear (rough box of the raised floor).

## Open questions (a photo of the car will settle them)

1. Where exactly is the ECU and what is on its label (Continental EMS3125 or Valeo V42)?
2. TDC sensor: on top of the bellhousing (cliosport) or on the timing side (GoodMecano)?
3. Coolant temperature sensor: really below the coil on the water chamber?
4. Where are the lower lambda connector and the oil pressure switch?
5. Does a car with ABS have a speed sensor on the gearbox?
6. Where does the LPG harness tap into the injector connectors?
