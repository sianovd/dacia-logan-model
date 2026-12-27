# Powertrain (engine, cooling, fuel and intake, LPG, ignition, engine control, electrics, clutch and gearbox, exhaust) – level L2

Script `scripts/Powertrain_L2.py` → `parts/Powertrain_L2.blend` (219 objects, of which 40 at L2).
Previous level `scripts/Powertrain_L1.py` → `parts/Powertrain_L1.blend` (88 objects, all L1) stays for comparison.
Reference: `reference/Powertrain.csv`; measurements before `measurements/Powertrain_L1/`, after `measurements/Powertrain_L2/`. State as of 2026-12-13.

Previews (`renders/`):

| File | What it shows |
| --- | --- |
| `Powertrain_L2.png` | the whole group from the engine to the LPG tank |
| `Powertrain_L2_engine_bay.png` | engine bay from front right |
| `Powertrain_L2_from_left.png` | engine bay from front left (battery, fuses, ECU) |
| `Powertrain_L2_from_behind.png` | engine from the bulkhead (exhaust manifold, catalytic converter) |
| `Powertrain_L2_without_filter.png` | engine from above without the air filter box: coil, HT leads, spark plugs, connectors |
| `Powertrain_L2_LPG.png`, `Powertrain_L2_LPG_engine_bay.png` | the whole LPG system and its part under the bonnet |

**What L2 means in this group.** A part is at L2 when a source determines its size or place: a catalogue number
(radiator, battery, bore, throttle body, tank volumes) or a workshop manual procedure showing
where the part is (e.g. "knock sensor: disconnect the air intake from the front panel, pull out the dipstick"). For L2 parts per
a procedure the exact position within the given side is an estimate (in Blender `source`/`note` ends with "exact position estimated").
Nothing is measured on the real car.

Colours: each system its own colour (`common.SYSTEMS`); in addition **purple** = connectors (all), **green** =
ground straps and points, **black** = hoses, rubber and harnesses, **dark grey** = HT leads, **copper** = LPG pipes.

## Engine layout (and based on what)

- D4F 732/734 engine (734 = LPG version): 1149 cm³, bore 69, stroke 76.8 mm ([auto-data](https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608)),
  **one camshaft (SOHC), 16 valves, rockers without hydraulic tappets** – clearance is adjusted manually;
  cast iron block, aluminium head, interference engine (a snapped belt bends the valves) ([motorreviewer](https://www.motorreviewer.com/engine.php?engine_id=47)).
- Transverse, crank axis X = 0.22, Z = 0.40 (interface, unchanged); timing belt on the right (−Y), flywheel,
  clutch and JH3 gearbox on the left (+Y). **Cylinder 1 is at the flywheel** ([oscaro, D4F Twingo](https://tutoriels.oscaro.com/Guide/Changing+the+ignition+coil+and+harness+on+Renault+Twingo+1/4425?lang=fr)).
- **Intake at the front (towards the radiator), exhaust at the rear (towards the bulkhead)** – derived from renaultbook procedures: the knock sensor
  is exposed by disconnecting the air intake from the front panel and pulling out the dipstick, the dipstick and HT leads are attached
  to the intake manifold; when removing the exhaust manifold, the brake booster vacuum is disconnected (that is at the bulkhead)
  and the catalytic converter is unbolted from below.
- **The air filter box sits on the cylinder head cover** and is removed for almost everything (coil, spark plugs, TDC sensor,
  starter, throttle body, coolant temperature sensor). **Air is drawn in from the front, from the front panel behind the grille**
  ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/exhaust/blok-vozdushnogo-filtra-dvigatel-d4f-1-2-l)) – when driving in snow, snow gets in there.
- The battery and the engine bay fuse and relay box are **side by side at the front left** ([fuseandrelay](https://fuseandrelay.com/?p=2606)).

## Sensors and actuators of this engine

Per the component list of the D4F control system ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/fuel/komponenty-sistemy-upravleniya-dvigatelem-d4f-1-2-l)):
intake pressure sensor (MAP), throttle body, control unit, activated carbon canister, ignition coil,
upper and lower lambda sensor, intake air temperature sensor, knock sensor, coolant temperature
sensor, speed sensor (crankshaft), oil pressure switch.

- **The D4F has no camshaft sensor** – it is not in the list and renaultbook has a cam sensor article only for
  the K9K diesel. (One shop does offer a "cam sensor" for Logan II 1.2, but that is a catalogue inaccuracy.)
- **The throttle body is motorised (electronic)**: Pierburg 7.03703.00.0, bore 40 mm, 12 V
  ([winparts](https://www.winparts.co.uk/engine-parts-accessories/valves-regulators/throttle-body/c1186/throttle-body-7-03703-00-0-pierburg/p270697.html));
  calibration with diagnostics after fitting ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/exhaust/drosselnaya-zaslonka)).
  The accelerator pedal is electronic with two potentiometers.
- **MAP and air temperature are two separate sensors** on the intake manifold – each has its own connector
  ([renaultbook, intake manifold](https://www.renaultbook.ru/en/Logan/2/power/exhaust/vpusknoy-kollektor)).
- Two lambda sensors (upper for control, lower behind the catalytic converter) – renaultbook list; lambda spanner 22 mm.
- Ignition: **one coil pack with 4 HT leads** to 4 spark plugs (not coil-on-plug) ([renaultbook, D4F coil](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-katushki-zazhiganiya-dvigatelya-d4f-1-2-l)).
- Speed sensor: on the gearbox in the model as an estimate; a car with ABS may take speed from the ABS – not verified.
- Control unit: sources give neither type nor location; renaultbook only the procedure (nut 8 Nm, calibration).

## Measurement summary

| System | parts L1 → L2 | at L2 | with a numeric reference | dimensions OK L1 → L2 | mean \|deviation\| L1 → L2 |
| --- | --- | --- | --- | --- | --- |
| Engine | 21 → 26 | 8 | 4 (cylinders) | 0/8 → 8/8 | 1.4 % → 0.0 % |
| Cooling | 8 → 14 | 1 | 1 | 0/3 → 3/3 | 35.2 % → 0.0 % |
| Fuel and intake | 17 → 28 | 13 | 0 (tank volume) | – | – |
| LPG | 7 → 30 | 1 | 0 (tank volume) | – | – |
| Ignition | 9 → 19 | 0 | 0 | – | – |
| Engine control | 9 → 59 | 10 | 1 (throttle) | 0/2 (part was missing) → 2/2 | – → 0.0 % |
| Electrics | 5 → 14 | 5 | 1 | 2/3 → 3/3 | 5.6 % → 0.0 % |
| Clutch and gearbox | 5 → 16 | 1 | 0 | – | – |
| Exhaust | 7 → 13 | 1 | 0 | – | – |
| **Total** | **88 → 219** | **40** | 7 parts, 16 dimensions | **2/16 → 16/16** | **9.5 % → 0.0 %** |

Volumes (the script prints them on every run): petrol tank **50.1 l** (source 50 l), LPG tank geometrically
41.2 l = ~33 l when filled to 80 % (source: 32 l usable). The bounding box is measured, not the shape; the shape is checked
by the previews. The model was built from the same references it is measured against.

## Engine (26 objects)

| Part | Level | Based on | Deviation L1 → L2 | What is missing |
| --- | --- | --- | --- | --- |
| Cylinder block | L1 | motorreviewer (cast iron), dimension estimate | – | real outline, ribbing |
| Cylinders 1–4 (`Cylinder_bore_*`) | **L2** | bore 69 mm (auto-data) | Ø 70 → 69 mm | cylinder spacing estimate (75.5 mm) |
| Cylinder head | L1 | SOHC 16V, rockers, manual clearance adjustment (motorreviewer) | – | camshaft, rockers, valves inside |
| Rocker cover | **L2** (role) | the filter box is prised off the cover (renaultbook) | – | cover shape |
| Spark plug wells 1–4 | L1 | estimate | – | – |
| Oil filler neck | L1 | held by a bolt, removed with the intake (renaultbook) | new part | – |
| Crankcase breather | **L2** | oil vapour hose by the coil, pushed aside (renaultbook) | new part | – |
| Oil sump, drain plug | L1 | estimate; protective cover under the sump (renaultbook) | – | – |
| Timing cover | L1 | the belt drives one camshaft and the pump (motorreviewer) | – | belt and pulleys inside |
| Crank pulley, accessory belt | L1 | estimate | – | tensioner |
| Flywheel | L1 | estimate | new part | – |
| Oil filter | L1 | estimate (front) | – | side not verified |
| Oil dipstick | **L2** (side) | at the front, attached to the intake, covers the knock sensor (renaultbook) | route under the filter box forwards | – |
| Engine label | **L2** | on the block under the intake manifold, letter B = LPG (renaultbook) | new part | – |
| Right mount, left mount, rear tie bar | L1 | types per renaultbook (bracket on the head, gearbox, tie bar) | – | positions estimate |

## Cooling (14 objects)

| Part | Level | Based on | Deviation L1 → L2 | What is missing |
| --- | --- | --- | --- | --- |
| Radiator | **L2** | core 510 × 398 × 16 mm, necks 35 mm ([Nissens 637627](https://spareto.com/products/nissens-radiator-engine-cooling/637627)) | dy +30 → 0, dz −48 → 0, dx +14 → 0 mm | – |
| Radiator end tanks, fan, shroud | L1 | estimate | end tanks and shroud new | – |
| Water housing with thermostat | L1 | the thermostat is in the water housing (renaultbook) | – | side and shape estimate |
| Water pump | L1 | under the timing cover, driven by the timing belt | new part | – |
| Expansion tank + cap | L1 | estimate (front right) | – | side not verified |
| Upper, lower, expansion, heater (2) hoses | L1 | routes estimate, diameter per the 35 mm necks | expansion new | – |

## Fuel and intake (28 objects)

| Part | Level | Based on | Deviation L1 → L2 | What is missing |
| --- | --- | --- | --- | --- |
| Filter box, insert, outlet to the throttle body | **L2** (box) | on the head cover, clamped on the throttle body, oil and gearbox breathers into it (renaultbook) | box raised by 5 mm because of the HT leads; insert and outlet new | box dimension estimate |
| Intake snorkel + inlet | **L2** (end) | "breather" into the front panel (renaultbook) | inlet new | exact shape |
| Intake manifold + 4 runners | **L2** (side) | at the front, bolted to the head and the cover, carries the MAP, air temperature, rail, dipstick (renaultbook) | – | shape of the plastic manifold |
| Fuel rail, injectors 1–4 | **L2** | 3.5 bar, 80–120 l/h, clips, new O-rings ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/fuel/sistema-pitaniya-dvigatelya-d4f-1-2-l)) | – | – |
| Fuel tank (2 parts) | **L2** (volume) | 50 l (auto-data); removal via the right rear wheel (renaultbook) | volume ~47 → 50.1 l; bottom raised to Z 0.215 (Chassis brake pipe under it at Z 0.195), X −2.42…−1.78 | real shape |
| Pump module, hatch | **L2** (place) | under the rear bench cushion, service opening (renaultbook) | – | – |
| Fuel filter | L1 | estimate (under the floor) | new | whether it is external or only in the module |
| Fuel line | L1 | supply only, renaultbook lists no return | – | route |
| Filler pipe and neck | **L2** (side) | on the right (renaultbook) | pipe new | – |
| Vapour canister, purge valve, hoses | **L2** (canister) | behind the right front wing ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/fuel/sistema-ulavlivaniya-parov-topliva)) | valve and hoses new | valve place |
| Vacuum hose to the booster | L1 | exists, runs around the exhaust manifold (renaultbook) | new | – |

## LPG (30 objects)

**Landi Renzo** factory installation ([automarket.ro](https://www.automarket.ro/stiri/oficial-dacia-logan-12-16v-cu-gpl-costa-8300-de-euro-in-romania-38046.html)).
No source gives the layout of the parts under the bonnet for the Logan; the installation rules (two solenoid valves – in the tank
and at the reducer; filter max. 70 cm from the reducer and 25 cm from the rail; ECU vertical, away from heat and water) come from the
Landi Renzo OMEGAS manual ([lpgtech.ua](https://lpgtech.ua/assets/uploads/files/42296-Instruktsiya-po-oborudovaniyu-propan-3,4-tsilindra.pdf), read only via the search result).
The reducer is heated by engine coolant.

| Part | Level | Based on | What is missing |
| --- | --- | --- | --- |
| Toroidal tank | **L2** (volume, place) | 32 l ([auto-data](https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-lpg-17987)), in the spare wheel place (L'argus, INTERFACES) | dimension (Ø 600 × 210 mm estimate) |
| Multivalve, gas-tight cover, vent | L1 | Landi Renzo manual (function) | position on the tank |
| Filler neck and pipe | L1 | **assumption: under the fuel flap** – not verified | neck place |
| Gas pipe under the floor | L1 | route estimate (right) | – |
| Solenoid valve, reducer + temperature sensor, 2 water hoses | L1 | manual; reducer at the rear right of the engine bay is an estimate | real place and type of the reducer |
| Gas phase filter, pressure sensor, hoses | L1 | manual (distances) | – |
| Injector rail, 4 nozzles, 4 small hoses | L1 | estimate (on the intake manifold) | – |
| LPG ECU, connector, harnesses (injectors, multivalve, switch) | L1 | manual (away from heat and water) | ECU place, position of `LPG_switch` |

## Ignition (19 objects)

| Part | Level | Based on | What is missing |
| --- | --- | --- | --- |
| Coil pack + 4 outputs + connector | L1 (procedure per source) | under the filter box, by the breather hose; connector (1), bolts (3) (renaultbook); on the Twingo D4F 3× Torx T30 (oscaro) | **which end of the head** – in the model the left (at the gearbox), not verified |
| Spark plugs 1–4 | L1 (data L2) | 14 mm spanner, 23 Nm, NGK gap 0.65 ± 0.05 mm ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-svechey-zazhiganiya-dvigatel-d4f-1-2-l)) | spark plug type |
| HT boots 1–4 | L1 | fluorine grease 82 00 168 855 (renaultbook) | – |
| HT leads 1–4 + bracket | L1 | order on the coil: 1→cyl.1, 2→cyl.2 (red), 3→cyl.4 (green), 4→cyl.3 (yellow) (oscaro, Twingo D4F) | route over the cover estimate |

## Engine control (59 objects)

| Part | Level | Based on | What is missing |
| --- | --- | --- | --- |
| ECU + 2 connectors | L1 | renaultbook procedure (8 Nm, calibration) | **place** (model: left by the battery, estimate), number of connectors |
| Throttle body, bore, motor, connector | **L2** | Pierburg 40 mm electric; on the intake manifold, 9 Nm (renaultbook) | end of the intake (model: left) |
| TDC sensor + connector + cable + branch | L1 | renaultbook procedure (access from above after removing the filter, harness out of the bracket) | **place contradictory**: model on the clutch bell housing top front (reads the flywheel); GoodMecano puts it on the D4F by the timing belt |
| MAP + connector | **L2** | on the intake manifold (renaultbook) | – |
| Air temperature + connector | **L2** | separate, on the intake manifold (renaultbook) | – |
| Coolant temperature + connector | L1 | screwed into the block, access after removing the filter (renaultbook) | exact place |
| Knock sensor + connector | **L2** | at the front behind the dipstick and air intake, 24 mm head, 20 Nm (renaultbook) | between which cylinders |
| Oil pressure switch + connector | L1 | in the renaultbook list | place |
| Upper lambda + connector + cable | L1 | cable along the head, connector at the head (renaultbook) | exact thread place |
| Lower lambda + connector + cable | L1 | in the renaultbook list | place behind the catalytic converter |
| Speed sensor + connector | L1 | estimate | whether it exists at all (ABS) |
| Connectors of injectors 1–4, purge valve | L1 | renaultbook (intake manifold) | – |
| Relays Er5 (main, 35 A), Er3 (pump, 20 A), fuses Ef11 25 A, Ef13 15 A | **L2** | engine bay fuse box on the left by the battery ([fuseandrelay](https://fuseandrelay.com/?p=2606)) | position within the box |
| Engine harness (trunk, rear branch, 14 branches), grommet, harnesses to the cabin, to the pedal, OBD, pump + pedal and pump connectors | L1 | routes estimate; end points per INTERFACES (`Pedal_accelerator`, `OBD_socket`) | real routes |

## Electrics (14 objects)

| Part | Level | Based on | Deviation L1 → L2 | What is missing |
| --- | --- | --- | --- | --- |
| Battery | **L2** | L1 50 Ah / 420 A, 207 × 175 × 190 (Dacia OE list, [PDF](https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf) only via search engine); left by the fuses (fuseandrelay) | dx 242 → 207 mm | The battery in the car may also be 60 Ah 242 mm – the label will decide |
| Terminals, negative cable → body (ML point) | **L2** (cable) | list of ground points ([renaultbook](https://www.renaultbook.ru/en/Logan/2/electrics/device/perechen-soedineniy-s-massoy)) | new | – |
| Engine ground strap + MHD point | **L2** | "engine ground on the left front side member" (renaultbook) | point new | strap place on the engine |
| Gearbox ground strap | L1 | estimate | new | whether it exists separately |
| Starter cable, alternator cable | L1 | nut 8 Nm (renaultbook) | new | – |
| Engine fuse box | **L2** | left by the battery (fuseandrelay) | – | – |
| Cabin fuses | L1 | estimate | new | – |
| Alternator | L1 | estimate (front right bottom) | – | side not verified |
| Starter + solenoid | L1 (side per source) | access from above after removing the filter, 44 Nm; terminal is also disconnected when removing the intake (renaultbook) → at the front | solenoid new | – |

## Clutch and gearbox (16 objects)

Clutch bell housing, friction disc (Ø 180 estimate), pressure plate, JH3 gearbox, differential (X 0.04, Z 0.30 per
INTERFACES), fork, clutch cable (to the bulkhead point from INTERFACES), 2 gear shift cables, driveshafts with inner
and outer joints – all L1 estimate. **The gearbox breather leads into the air filter box** (renaultbook) – L2.

## Exhaust (13 objects)

Order per renaultbook ([D4F exhaust](https://www.renaultbook.ru/en/Logan/2/power/exhaust/vyhlopnoy-truboprovod)):
sealing ring → catalytic converter → expansion chamber → "silencer" (damper, what exactly it is, unclear) → rear silencer, rubber
hangers. **The exhaust manifold is at the rear by the bulkhead and the catalytic converter is bolted directly under it** (renaultbook,
D4F manifold) – manifold L2, others L1. The front pipe is raised above the rear subframe crossmember from Chassis
(X −0.29…−0.20 above Z 0.22). Catalytic converter length: catalogues give 790 and 990 mm (disputed, not used).

## Without a reference (everything else is an estimate)

Dimensions: block, head, cover, sump, timing cover, alternator, starter, oil filter, filter box, intake manifold,
coil, ECU, LPG reducer, filter, rail, LPG ECU, gearbox, friction disc, catalytic converter, silencers.
Positions: ECU, coil (end of the head), TDC sensor, coolant temperature, lambda sensors, alternator, expansion tank,
all the LPG under the bonnet, LPG filler neck, fuel filter, routes of all harnesses, hoses and exhaust.

## Stalling suspects – where they are

Most are under the **air filter box**, which lies on the engine: loosen the clamp at the throttle body, disconnect
the air intake at the front and the oil and gearbox breather hoses, prise the box off the cover and move it to the right.

| Suspect | Where it is (in plain words) | Object in the model |
| --- | --- | --- |
| Ignition coil + connector | on the engine under the filter box, at the end of the head (model: at the gearbox, not verified), next to the breather hose | `Ignition_coil`, `Connector_coil` |
| HT leads + boots | over the engine cover from the coil to the 4 spark plugs in the middle of the cover | `HT_lead_1..4`, `HT_boot_1..4` |
| Spark plugs | in the middle of the engine cover in wells, cylinder 1 on the gearbox side; 14 mm spanner, 23 Nm | `Spark_plug_1..4`, `Spark_plug_well_1..4` |
| TDC (speed) sensor + connector | under the filter box, per the model top front on the clutch bell housing between engine and gearbox (place disputed) | `Sensor_TDC`, `Connector_sensor_TDC` |
| Throttle body + connector | left end of the intake manifold at the front, where the filter box outlet enters | `Throttle_body`, `Connector_throttle_body` |
| MAP and air temperature | on top of the plastic intake manifold at the front | `Sensor_pressure_intake`, `Sensor_temperature_air` |
| Coolant temperature | in the block by the water housing (model: left by the gearbox), under the filter box | `Sensor_temperature_fluid` |
| Upper lambda | at the rear by the bulkhead, at the exhaust manifold outlet above the catalytic converter; connector at the top by the head | `Lambda_upper`, `Connector_lambda_upper` |
| Lower lambda | under the car just behind the catalytic converter behind the engine | `Lambda_lower` |
| Injectors + connectors | at the front on the intake manifold by the head, under the fuel rail | `Injector_1..4`, `Connector_injector_1..4` |
| Fuel pump + connector | in the tank under the rear bench cushion (lift the cushion, carpet, hatch) | `Fuel_pump_module`, `Connector_fuel_pump` |
| Pump relay Er3, main relay Er5, fuses | in the fuse box front left by the battery under a plastic cover | `Relay_pump_Er3`, `Relay_main_Er5`, `Fuse_Ef11`, `Fuse_Ef13` |
| ECU + connectors | per the model front left behind the battery by the wing (place not verified) | `ECU`, `Connector_ECU_A/B` |
| Ground straps | from engine/gearbox to the left front side member under the battery; battery negative on the body | `Ground_strap_engine`, `Ground_point_MHD`, `Ground_strap_gearbox`, `Cable_battery_minus` |
| LPG reducer + 2 water hoses | rear right of the engine bay by the bulkhead (estimate) | `LPG_reducer`, `LPG_hose_cooling_*` |
| LPG solenoid valve | before the reducer on the gas pipe (estimate) | `LPG_solenoid_valve` |
| LPG gas phase filter | front right between the reducer and the injector rail (estimate) | `LPG_filter` |
| LPG ECU | on the right inner wing (estimate) | `LPG_ECU`, `LPG_connector_ECU` |
| LPG multivalve | in the boot in the spare wheel well on the tank under a cover | `LPG_multivalve` |
| Intake with snow | intake inlet in the front panel behind the grille above the radiator → snorkel → filter box | `Intake_inlet_grille`, `Intake_snorkel`, `Air_filter_element` |

## What to do next

1. Photos of the engine bay: end of the head with the coil, ECU place, TDC sensor, expansion tank, all the LPG
   under the bonnet (reducer, valve, filter, LPG ECU), battery label and engine label (732 or 734).
2. Verify the TDC sensor place (clutch bell housing, or by the belt) – it decides where to look for it.
3. Reducer and coil dimensions from a catalogue (Beru ZS325 / OE 8200702693).
4. Exhaust: lengths and diameters from a source; the 790/990 mm dispute for the catalytic converter.

## Sources

| Source | What was taken from it | Verified |
| --- | --- | --- |
| [renaultbook – Logan 2](https://www.renaultbook.ru/en/Logan/2/) (coil, spark plugs, starter, control parts, fuel, ECU, TDC, coolant temperature, knock, tank venting, tank, filter box, throttle, intake, manifold, exhaust, thermostat, ground points, label) | procedures, torques, spanners, sensor list, sides of parts from procedures | 2026-12-13 |
| [auto-data – Logan II 1.2](https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608) | bore 69, stroke 76.8, tank 50 l, oil 4 l | 2026-12-13 |
| [auto-data – Logan II 1.2 LPG](https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-lpg-17987) | D4F 734, LPG tank 32 l, coolant 4.5 l | 2026-12-13 |
| [motorreviewer – D4F](https://www.motorreviewer.com/engine.php?engine_id=47) | SOHC 16V, cast iron block, no hydraulic tappets, interference | via the coordinator |
| [Pierburg 7.03703.00.0 (winparts)](https://www.winparts.co.uk/engine-parts-accessories/valves-regulators/throttle-body/c1186/throttle-body-7-03703-00-0-pierburg/p270697.html) | electric throttle 40 mm, D4F 732/734 | 2026-12-13 |
| [Nissens 637627 (spareto)](https://spareto.com/products/nissens-radiator-engine-cooling/637627) | radiator core 510 × 398 × 16, necks 35 | 2026-12-13 |
| [Dacia OE battery (PDF)](https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf) | L1 50 Ah 207 × 175 × 190; L2 60 Ah S&S 242 × 175 × 190 | search result only |
| [fuseandrelay – Logan 2](https://fuseandrelay.com/?p=2606) | fuse box left by the battery, Er3, Er5, Ef11, Ef12, Ef13 | 2026-12-13 |
| [oscaro – D4F Twingo coil](https://tutoriels.oscaro.com/Guide/Changing+the+ignition+coil+and+harness+on+Renault+Twingo+1/4425?lang=fr) | cylinder 1 at the flywheel, lead order, 3× Torx T30 | 2026-12-13 |
| [automarket.ro](https://www.automarket.ro/stiri/oficial-dacia-logan-12-16v-cu-gpl-costa-8300-de-euro-in-romania-38046.html) | Landi Renzo factory LPG on the 1.2 16V | 2026-12-13 |
| [Landi Renzo OMEGAS manual](https://lpgtech.ua/assets/uploads/files/42296-Instruktsiya-po-oborudovaniyu-propan-3,4-tsilindra.pdf) | 2 solenoids, filter distances, ECU placement | search result only |
| [L'argus – Dacia GPL](https://www.largus.fr/actualite-automobile/prix-de-la-gamme-dacia-gpl-10218397.html) | LPG tank in the spare wheel place, switch on the dashboard | search result only |
| [GoodMecano – TDC sensor](https://www.goodmecano.com/reparation-automobile-par-marque/renault/clio-iii/remplacement-capteur-pmh-1409256) | claims the D4F TDC sensor is by the timing belt (contradiction) | search result only |
