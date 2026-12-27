# Rozhraní mezi skupinami (Interfaces between groups)

Fixed by the orchestrating session; a group that needs to move a point reports it instead of moving it.
Coordinates: metres, X forward, Y left, Z up, origin on the ground under the front-axle centre
(`scripts/common.py`). The car is left-hand drive: the driver sits at +Y.

| Point | Value | Owner / user |
| --- | --- | --- |
| Front wheel centres | (0, ±TRACK_FRONT/2, WHEEL_RADIUS) | Podvozek |
| Rear wheel centres | (−WHEELBASE, ±TRACK_REAR/2, WHEEL_RADIUS) | Podvozek |
| Crankshaft axis | X = 0.22, Z = 0.40, along Y; timing belt end at −Y, gearbox at +Y | Pohon; Podvozek keeps clear |
| Gearbox differential / driveshaft inner joints | (0.04, ±0.10 from gearbox, 0.30) | Pohon builds the driveshafts out to the hub; Podvozek owns hubs, knuckles |
| Firewall (bulkhead) front face | X = −0.58 | Karoserie |
| Firewall grommets (L3) | main engine harness (−0.58, 0.64, 0.75) = RizeniMotoru; LPG harness (−0.58, −0.27, 0.61) = PalivoLPG; heater hoses between the two heater pipes = MotorChlazeni; the holes = KaroserieSkla | estimates |
| Fuel filler pocket | under the fuel flap, right rear wing; petrol and LPG filler necks = PalivoLPG, the bowl = KaroserieSkla | se.pl, estimate |
| Clutch cable end at firewall | (−0.58, 0.45, 0.62) | Pohon cable, Karoserie pedal |
| Brake servo + master cylinder | servo centre (−0.45, 0.36, 0.72), Ø 0.23 | Podvozek; vacuum hose from intake manifold = Pohon |
| Accelerator pedal (electronic, position sensor) | pedal near (−0.95, 0.30, 0.40) | Karoserie object `Pedal_plynu` (pedal + sensor), its harness = Pohon `Rizeni_motoru` |
| OBD-II socket | (−1.06, −0.30, 0.61): bottom of the passenger glove box behind a cover (klavkarr.com, Logan 2 2012–2016) | Karoserie object `OBD_zasuvka`; Pohon harness `Svazek_OBD` to it |
| LPG switch with gauge | (−1.30, 0.045, 0.47): centre console between gear lever and handbrake (Dacia handbook NU 993-8); side of console unverified | Karoserie object `LPG_prepinac` (L3: InterierSvetla); `LPG_svazek_prepinac` = PalivoLPG |
| Steering column joint | (−0.59, 0.32, 0.53) | Karoserie upper column meets Podvozek intermediate shaft |
| Front floor underside | Z 0.22 for X −0.80..−1.80; tunnel Y ±0.15 up to Z 0.40 | Karoserie; under-floor lines and exhaust stay below or in the tunnel |
| Raised rear floor | from X −1.80, underside Z 0.445; petrol tank space X −1.80..−2.45 | Karoserie |
| Spare-wheel well | centre (−3.20, 0), inner Ø 0.71, floor Z 0.23 (MCV: moved 0.15 m back with the longer rear overhang; estimate) | Karoserie; LPG tank sits in it |
| Front top mounts | Y ±0.561, top Z 0.877 | Podvozek; Karoserie strut towers sit on them |
| Hood underside over air box | above Z 0.87 at X 0.10–0.42 | Karoserie; air box = Pohon |
| Steering column | upper column + wheel = Karoserie (Interier); intermediate shaft from firewall down + rack + power steering pump and reservoir = Podvozek (Rizeni) | pump bolted on engine at (0.39, −0.237, 0.565), pulley in the belt plane at y −0.270; reservoir (0.17, −0.50, 0.66) (estimates, PredniNaprava L3) |
| Petrol tank | under rear seat, X between −2.45 and −1.70 | Pohon |
| Rear axle beam | X ≈ −WHEELBASE | Podvozek |
| LPG tank (toroidal) | in spare wheel well, centre (−3.20, 0, 0.36) | Pohon (LPG); the well = Karoserie floor |
| Exhaust | Pohon; runs under the floor tunnel, then to the right rear | Podvozek keeps clear |
| Battery, fuse boxes, main harness | Pohon (Elektrika) | — |
