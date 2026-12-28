# Dacia Logan – 3D model: what is drawn, what it is based on and how good it is

A model of one specific car: Dacia Logan MCV II estate (K52, 2014), Renault engine
D4F 732/734 1.2 16V 1149 cm³, 55 kW on petrol / 53 kW on LPG, factory LPG, Euro 5, tyres
185/65 R15.
Purpose: to learn what is where in the car, and above all how to repair it. Priority goes to whatever can
cause power loss and stalling.
Status as of 2026-12-13 (L3).

## How it works

The same procedure as for the Lada 2112 model ([lada-2112-model](https://github.com/sianovd/lada-2112-model)):

- Divide and conquer: level L0 is the whole car in blocks, each further level refines a group and replaces the previous one in the assembly.
- Levels L1–L2 are built group by group by the scripts `scripts/<Group>_L<n>.py`, level L3 package by package by the scripts `scripts/<Package>_L3.py`. Each script produces its `parts/*.blend` and previews in `renders/`.
- `scripts/assemble.py` assembles `dacia-logan.blend`, taking each system from the highest level available. While doing so it reports:
  - `FOREIGN`, when a group builds a system it does not own;
  - `DUPLICATE`, when two groups build a part with the same name.
- Every object carries the properties `system`, `level`, `source`, `note` and `faults`. `faults` holds typical faults and symptoms in Czech. In Blender you find them under Object Properties → Custom Properties.
- Coordinates: metres, X forward, Y left, Z up, origin on the ground under the centre of the front axle (`scripts/common.py`). The car is left-hand drive, the driver sits at +Y.
- Running (PowerShell):
  `& "C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe" -b --factory-startup --python scripts\assemble.py`
- Measurement: `blender -b dacia-logan.blend --python scripts\measure.py` writes `measurements/SUMMARY.md`.
- L4 (from photos of the car in `photos/`): `scripts/Photos_L4.py` calls `assemble.py` after L3 has been assembled. Photo cameras: `scripts/Photo_cameras.py` (`cams --save`, `compare`) and data in `cameras/`. The description is in `status/L4_Photos.md`, the comparison in `renders/Photos_L4_comparison.jpg`.

- Engine and gearbox internals for the simulation: `scripts/Engine_internals.py` (crankshaft, connecting rods, pistons, valves, camshaft,
  rockers, springs, ports, throttle plate) and `scripts/Gearbox_internals.py` (shafts, five gear pairs, sleeves, differential).
  `assemble.py` calls both at the end. Bore, stroke and gear ratios come from the sources; valve timing, valve lift and the shapes are estimates.
- `scripts/Mechanisms.py` runs after them and adds what was missing: oil pump, strainer and galleries, reverse gear, synchroniser rings,
  differential side gears and pinions, the insides of the starter, alternator, water pump, fuel pump and A/C compressor, both accessory
  belts, immobiliser, cabin control unit and airbags. It also puts the visible parts of the engine bay in the colours seen in the photos.
  - Placed from the photos: A/C compressor, alternator, refrigerant pipes and hoses. The compressor sits 6 cm lower and further forward
    than measured, because the model's injectors are in the way.
  - Two belts (parts catalogue): 3 ribs for the crankshaft and alternator, 4 ribs for the crankshaft, power steering pump, compressor and tensioner wheel.
  - Unknown place: power steering pump, its pulley and the tensioner wheel. No photo shows them.
  - Open discrepancy: the belt plane is at Y -0.27 in the model, the photos point to about -0.39. Either the whole engine sits too far
    left or its belt end is too short. Not corrected.

## Simulation

`simulation/index.html` is an interactive 3D simulation of the healthy car: key, cold start, pedals, gears with reverse, brakes with ABS,
handbrake, steering, suspension, slope and bump, lights, wipers, heating, A/C, petrol or LPG, time slowed down up to 500×.
The page is in Czech. It needs the internet for three.js and fonts.

- `engine.js`: the calculation, step by step along the crank angle (cylinders, manifold, control unit, clutch, wheels, cooling, electrics). No drawing.
- `systems.js`: the rest of the car (brakes, tyres, steering, suspension, oil, crankcase and fuel vapours, knock, A/C, heating, lamps, wipers).
  Most of its stiffnesses, pressures and thresholds are estimates. Stability control (ESC), crashes and faults are not simulated.
- `parts.js`: names and explanations of the parts. `page.js`: 3D scene, flows, dials and charts.
- `model.js`: geometry exported from the assembled model, with the origin of every part (photo, catalogue, manual, estimate, unknown). After every `assemble.py` run:
  `blender -b dacia-logan.blend --python simulation/export_model.py`
- Checks: `node simulation/calibrate.js full`, `node simulation/calibrate.js idle`, `node simulation/scenario.js cold|idle|accel|cruise|lpg`.
- Results (2026-12-28): 54 kW and 108 Nm against 55 kW and 107 Nm in the catalogue; LPG 49 kW against 53 kW. Manifold pressure at 120
  points of a real drive that were not used for tuning: median error 1.4 kPa. Full load above 3200 rpm was never measured on the car.

## Quality scale

| Level | What it means |
| --- | --- |
| L0 | rough block or cylinder in an approximate place; only "where it is" |
| L1 | correct outline and size of the part, split into main sub-parts |
| L2 | shape, dimension or position according to a source (catalogue, handbook, manual) |
| L3 | detail for repair: bolts, connectors, hoses, connections |
| L4 | based on the measured real car |

## Overview by system

The assembly has 974 parts and all systems are built at L3, i.e. from the packages `scripts/<Package>_L3.py`. The L3 figure for a system says the highest level its parts reach, not that all of them have it. Every part has its own level: L3 only where detail for repair is modelled and the main dimension or position has a source, L2 where a dimension or position has a source, the other parts are L1. In total there are 63 parts at L3, 329 at L2 and 582 at L1.

Nine subagents took it to L3, one per package. Each checked the parts of its package against catalogues, handbooks and photos on the internet. The part-by-part breakdown, i.e. what was verified, what is an estimate and what remains open, is in `status/L3_<Package>.md`.

| Package | System | Parts (L1 / L2 / L3) | What was verified from sources |
| --- | --- | --- | --- |
| BodyGlass | Body | 105 (51 / 48 / 6) | proportions from the MCV II side view (wheelbase as the scale), handbook p. 6.8, boot sill height 600 mm; bulkhead with grommets, water drains, wheel arches and strut towers |
| | Glass | 17 (6 / 11 / 0) | wipers 560/510 and rear 290 mm |
| InteriorLights | Interior | 39 (35 / 3 / 1) | OBD socket (L3), cabin fuses behind a flap at the driver's end of the dashboard (A = LPG disconnection, 19 = injection and instrument panel, 34 = diagnostics), accelerator pedal OE 180022703R |
| | Lighting | 28 (24 / 4 / 0) | bulb types from the handbook; the estate's rear lamps come out from the boot after undoing one screw |
| EngineCooling | Engine | 92 (52 / 38 / 2) | valve gear: rockers with adjusting screw and locknut (10 Nm); cold clearance inlet 0.10 / exhaust 0.15 mm (Renault 6004A); belt with eccentric tensioner, oil filter at the rear of the block |
| | Cooling | 51 (38 / 9 / 4) | water chamber with thermostat, hoses with T-branches to the LPG reducer |
| FuelLPG | Fuel_Intake | 82 (24 / 44 / 14) | intake from the grille, throttle body, intake manifold with tightening sequence, pump module OE 172022377R (3 bar) |
| | LPG | 77 (36 / 41 / 0) | Landi Renzo Omegas system, gas-phase filter FL-ONE (OE 169191877R), reducer apparently LI10, toroidal tank with multivalve in the spare-wheel well |
| IgnitionElectrics | Ignition | 32 (20 / 8 / 4) | NGK LZKAR7B spark plugs (OE 8200662185), M12×1.25, 14 mm spanner, 23 Nm, gap 0.65 mm; coil on 3 Torx T30 screws |
| | Electrics | 53 (34 / 18 / 1) | battery 207 × 175 × 190, engine fuses and relays (Er1–Er5, Ef1–Ef13), earthing points, starter and alternator with tightening torques |
| EngineControl | Engine_control | 86 (62 / 21 / 3) | throttle body and knock sensor at L3; TDC sensor Hella 6PU 009 110-871 with 2 pins; for every connector it is noted how water gets to it |
| GearboxExhaust | Clutch_Gearbox | 35 (31 / 4 / 0) | JH3 gearbox, clutch disc 180 mm, drain plug 8 mm square (25 Nm) |
| | Exhaust | 23 (11 / 9 / 3) | catalytic converter 790 mm (OE 200288788R), rear section 1400 mm (OE 200104223R), marks for the P1/P2 cut |
| FrontAxle | Front_axle | 63 (39 / 16 / 8) | arm Delphi TC3920, bearing 37 × 72 × 37 with ABS |
| | Steering | 38 (22 / 11 / 5) | JTEKT rack 1011 mm, tie rod 210 mm, TRW JPR1039 pump |
| RearBrakesWheels | Brakes | 96 (60 / 32 / 4) | front disc 258 × 22 vented (TRW DF6534 for MCV II 1.2); rear drum 9" 228 mm with 19 mm wheel cylinder (different from the saloon); pads 140 × 18 up to 04/2015 |
| | Rear_axle | 37 (29 / 8 / 0) | MCV II damper KYB 343418 (OE 8200742812); spring for D4F not found |
| | Wheels | 20 (8 / 4 / 8) | 185/65 R15 on 6J × 15 ET40, PCD 4 × 100, centre bore 60.1, M12 × 1.5 bolts at 105 Nm |

**Measurement, status as of 2026-12-13** (`measurements/SUMMARY.md`; for each package separately `measurements/L3_<Package>/`): 249 dimensions with a source, all 249 within tolerance, mean deviation 0.3 %. Saloon references that the MCV ones replaced (203 mm drum, shoes, disc 259 × 20.6) are commented out in `reference/Chassis.csv` with a pointer to the new values.

What the measurement means:
- The model is built from the same references it is measured against. "OK" therefore means "matches the catalogue or handbook", not independent verification.
- The bounding box of the part is measured, not its shape. Shape is checked on the previews (`renders/assembly*.png` and `renders/<Package>_L3*.png`).
- Clashes between packages were checked by the subagents with a mesh overlap test (BVH). The remaining overlaps are intentional joints, such as a bolt in a thread or a sensor in a hole.
- Nothing has been measured on the real car.

**Known contradictions and uncertainties:**
- The engine code is **D4F 734** ; the scripts give "D4F 732/734", which includes it. Cylinder 1 is at the gearbox end, on the +Y side in the model (`Spark_plug_1` to `Spark_plug_4` run from the gearbox towards the timing drive).
- The coolant temperature sensor sits in a boss of the water chamber directly under the coil and intersects it. The side of the cylinder head carrying the coil is unverified. HT lead length catalogues contradict each other: Beru lists almost equal lengths, another shop graded ones. Only a photo will decide.
- The distance of the accelerator pedal (X −0.95) from the seat hip point comes out at 0.68 m; it is usually 0.85–0.95 m. Either the bulkhead with the pedals is too far back in the model or the cabin too far forward. Measuring on the car will decide.
- The positions of the engine ECU, power steering pump, ABS unit, LPG reducer and LPG ECU are estimates.
- TDC sensor: sources disagree between the clutch bell housing and the timing end.
- Wheel track: largus.fr gives 1493/1476 mm, the Dacia handbook 1497/1486 mm; the model keeps 1493/1476.

## Where the things that matter for repair are

- The **OBD socket** is at the bottom of the passenger's glove box, behind a cover, i.e. on the right ([klavkarr](https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1)). The Vgate iCar Pro plugs in there.
- The **LPG switch with level gauge** is on the centre console between the gear lever and the handbrake (Dacia handbook).
- **Under the air filter box**, which sits on the engine, are most of the suspects: coil pack, HT leads, spark plugs, speed sensor (TDC), throttle body, MAP, injectors. The positions of the individual parts are in `status/L3_IgnitionElectrics.md`, `status/L3_EngineControl.md` and `status/L3_FuelLPG.md`.
- **Engine fuses and relays** (main relay Er5, pump relay Er3) are in the fuse box at the front left next to the battery.
- The **engine earth** runs to the left front longitudinal member under the battery. A corroded earth can cause random dropouts.
- According to the source this engine has no camshaft sensor. The throttle body is motorised (electronic) and needs calibration after removal.
- The **LPG multivalve and its connector** are in the spare-wheel well under the boot floor. When the fifth-door seal leaks water, it runs right into here.
- **Cabin fuses** are behind a flap at the driver's end of the dashboard: A = LPG disconnection, 19 = injection and instrument panel, 34 = diagnostic socket (Dacia handbook).

## Who owns what (boundaries between packages)

The interface points with numbers are in [INTERFACES.md](INTERFACES.md). Levels L1–L2 were built by three groups (`common.GROUPS`: Body, Powertrain, Chassis). L3 is built by nine packages (`common.PACKAGES`); each owns only its own systems and files: `scripts/<Package>_L3.py`, `parts/<Package>_L3.blend`, `reference/L3_<Package>.csv`, `status/L3_<Package>.md`. `assemble.py` reports `FOREIGN` when a package builds a system that does not belong to it, and only the main session runs it.


## Sources

| Source | What was taken from it | Verified |
| --- | --- | --- |
| [auto-data.net – Logan II MCV 1.2 75](https://www.auto-data.net/en/x-23637) | width 1733, boot 573 l, tank 50 l | 2026-12-13 |
| [Top Gear – Logan MCV 1.2 16V Laureate](https://www.topgear.com/car-reviews/dacia/12-16v-laureate-5dr/spec) | length 4492, height 1519 / 1550 with rails, wheelbase 2634 | 2026-12-13 |
| [largus.fr – Logan II 2014 1.2 16v 75 (saloon; the chassis is the same on the MCV – assumption)](https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/12+16v+75ch-1106475.html) | track 1493/1476, ground clearance 155, hydraulic power steering | 2026-12-13 |
| [Dacia Sandero/Logan/Logan MCV handbook](https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf) | p. 6.8 Logan MCV: 0.818 + 2.634 + 1.042 = 4.494 m, width 1.994 with mirrors, height 1.519 / 1.550; position of the LPG switch | 2026-12-13 |
| [renaultbook.ru – Logan 2, D4F](https://www.renaultbook.ru/en/Logan/2/power/fuel/komponenty-sistemy-upravleniya-dvigatelem-d4f-1-2-l) | list of sensors and actuators, procedures, earthing points | 2026-12-13 |
| [klavkarr – OBD Logan 2](https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1) | position of the OBD socket | 2026-12-13 |
| `reference/*.csv` and `status/*.md` | all other sources part by part (Brembo, Pierburg, Nissens, catalogues) | 2026-12-13 |
| `status/L3_*.md` and `reference/L3_*.csv` | L3 sources part by part: renaultbook, Renault Technical Note 6004A, Delphi, TRW, Meyle, KYB, Brembo, NGK, Hella, Landi Renzo Omegas, Magneti Marelli, Walker, MCV II side view, Dacia handbook NU 993-8 | 2026-12-13 |

## What to do next (by fault priority)

1. **Read the fault codes** with the Vgate adapter. Take the relevant part further according to the code.
2. **Photos** (L4 = from the real car). The first 40 photos (2026-12-20) have been worked in (`status/L4_Photos.md`). The exhaust is at the back by the bulkhead, the intake runners go over the engine to the front (`status/L4_Exhaust.md`, 2026-12-25). What will decide the most next:
   - a look under the filter cover or from below: it will confirm the position of the coil on the rear side of the intake;
   - the engine from above: which end of the head the coil is on and where the HT leads run; where the temperature sensor and oil filter are;
   - position of the engine ECU and its label (Continental EMS3125, or Valeo V42?);
   - TDC sensor: on the clutch bell housing, or at the timing end?
   - LPG under the bonnet: reducer label (LI10, or IG1), FL-ONE filter, injector rail, LPG ECU and its fuse;
   - spare-wheel well: tank maker and date of manufacture (the tank has a 10-year service life), multivalve type, water in the well;
   - the intake behind the grille, i.e. how snow gets in;
   - battery label and the inside of the fuse box (label on the cover).
3. **Measure on the car:** front disc (258 × 22 vented?), rear drum (228, or 203 mm?), distance from pedal to backrest, presence of front fog lamps.
4. Month of manufacture of the car: decides the brake pads (140 × 18 up to 04/2015, 155 × 17 after).
