# Interfaces between groups

Fixed by the orchestrating session; a group that needs to move a point reports it instead of moving it.
Coordinates: metres, X forward, Y left, Z up, origin on the ground under the front-axle centre
(`scripts/common.py`). The car is left-hand drive: the driver sits at +Y.

| Point | Value | Owner / user |
| --- | --- | --- |
| Front wheel centres | (0, ±TRACK_FRONT/2, WHEEL_RADIUS) | Chassis |
| Rear wheel centres | (−WHEELBASE, ±TRACK_REAR/2, WHEEL_RADIUS) | Chassis |
| Crankshaft axis | X = 0.22, Z = 0.40, along Y; timing belt end at −Y, gearbox at +Y | Powertrain; Chassis keeps clear |
| Gearbox differential / driveshaft inner joints | (0.04, ±0.10 from gearbox, 0.30) | Powertrain builds the driveshafts out to the hub; Chassis owns hubs, knuckles |
| Firewall (bulkhead) front face | X = −0.58 | Body |
| Firewall grommets (L3) | main engine harness (−0.58, 0.64, 0.75) = EngineControl; LPG harness (−0.58, −0.27, 0.61) = FuelLPG; heater hoses between the two heater pipes = EngineCooling; the holes = BodyGlass | estimates |
| Fuel filler pocket | under the fuel flap, right rear wing; petrol and LPG filler necks = FuelLPG, the bowl = BodyGlass | se.pl, estimate |
| Clutch cable end at firewall | (−0.58, 0.45, 0.62) | Powertrain cable, Body pedal |
| Brake servo + master cylinder | servo centre (−0.45, 0.36, 0.72), Ø 0.23 | Chassis; vacuum hose from intake manifold = Powertrain |
| Accelerator pedal (electronic, position sensor) | pedal near (−0.95, 0.30, 0.40) | Body object `Pedal_accelerator` (pedal + sensor), its harness = Powertrain `Engine_control` |
| OBD-II socket | (−1.06, −0.30, 0.61): bottom of the passenger glove box behind a cover (klavkarr.com, Logan 2 2012–2016) | Body object `OBD_socket`; Powertrain harness `Harness_OBD` to it |
| LPG switch with gauge | (−1.30, 0.045, 0.47): centre console between gear lever and handbrake (Dacia handbook NU 993-8); side of console unverified | Body object `LPG_switch` (L3: InteriorLights); `LPG_harness_switch` = FuelLPG |
| Steering column joint | (−0.59, 0.32, 0.53) | Body upper column meets Chassis intermediate shaft |
| Front floor underside | Z 0.22 for X −0.80..−1.80; tunnel Y ±0.15 up to Z 0.40 | Body; under-floor lines and exhaust stay below or in the tunnel |
| Raised rear floor | from X −1.80, underside Z 0.445; petrol tank space X −1.80..−2.45 | Body |
| Spare-wheel well | centre (−3.20, 0), inner Ø 0.71, floor Z 0.23 (MCV: moved 0.15 m back with the longer rear overhang; estimate) | Body; LPG tank sits in it |
| Front top mounts | Y ±0.561, top Z 0.877 | Chassis; Body strut towers sit on them |
| Hood underside over air box | above Z 0.87 at X 0.10–0.42 | Body; air box = Powertrain |
| Steering column | upper column + wheel = Body (Interior); intermediate shaft from firewall down + rack + power steering pump and reservoir = Chassis (Steering) | pump bolted on engine at (0.39, −0.237, 0.565), pulley in the belt plane at y −0.270; reservoir (0.17, −0.50, 0.66) (estimates, FrontAxle L3) |
| Petrol tank | under rear seat, X between −2.45 and −1.70 | Powertrain |
| Rear axle beam | X ≈ −WHEELBASE | Chassis |
| LPG tank (toroidal) | in spare wheel well, centre (−3.20, 0, 0.36) | Powertrain (LPG); the well = Body floor |
| Exhaust | Powertrain; runs under the floor tunnel, then to the right rear | Chassis keeps clear |
| Battery, fuse boxes, main harness | Powertrain (Electrics) | — |
