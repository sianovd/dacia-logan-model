# L4 Chassis: Brakes, Steering, Front axle, Clutch and gearbox from photos (2026-12-20)

Module: `scripts/L4_Chassis.py` (runs after `L4_Engine`, which `Photos_L4.apply()` launches in alphabetical order).
Verified by a render with both modules (`--module L4_Engine,L4_Chassis`). The comparisons are in `cameras/verification/L4_Chassis_31.jpg`, `_32`, `_33` and `_35`
(before the change: `P0_*.jpg`). Helper scripts are in `cameras/verification/Chassis/`.
Photos (index from `verify.py photos`): 09 = IMG_..121208587, 13 = IMG_..121220931, 16 = IMG_..121228542, 31–35 are overviews with camera.

## Parts

| part | photos | status | accuracy | note |
| --- | --- | --- | --- | --- |
| Brake fluid reservoir + cap | 31, 32, 33, 35, 09, 13 | matches (shift from `Photos_L4`) | 1–3 cm | outline and cap in renders 31, 32 and 35 match the photo |
| Brake master cylinder | 09 (indirectly) | sits below the reservoir | ~3 cm | not visible itself, it is below the reservoir |
| Brake booster `Brake_booster` | 09, 32, 33 | **fixed: +9.3 cm forward** (26 cm in total from L3, same as the cylinder) | ~3 cm | on photo 09 the black booster shell with the cylinder bolt and nut is right behind the reservoir. The 9 cm gap between cylinder and booster disappeared. The rear wall is now 31 cm ahead of the bulkhead (x −0.58); what is between them is not visible on the photos (hidden by the heater hoses) |
| Master cylinder nuts | 09 | **fixed: from (−0.35; 0.36; 0.72) to the cylinder flange (−0.09; 0.21; 0.63)** | ~2 cm | they had stayed at the L3 position, 25 cm back |
| Booster check valve | – | **moved: +16 cm forward, onto the front shell at the end of the vacuum hose** | estimate | I cannot see the valve on the photos. I moved it only so that it connects to the hose and the moved booster |
| Brake fluid level connector | 09, 13 | **fixed: from (−0.23; 0.43; 0.80) to the engine side of the reservoir (−0.03; 0.18; 0.70)** | ~2 cm | black connector on the left of the reservoir in its rear half |
| Cylinder → ABS pipes (`Brake_piping_HV_ABS_1/2`) | 32, 33 (end at the cylinder) | **extended to the ABS unit** | routing is an estimate | previously they ended 9–14 cm short of the unit |
| ABS unit, brake pipes to the wheels, calipers, discs, rear brakes | – | cannot be verified | – | not visible on any photo |
| Power steering reservoir | 16, 31, 35 | matches (position from `Photos_L4`) | ~2 cm | in renders 31 and 35 it matches the photo. It is ahead of the battery, as already known |
| Power steering suction hose + clamp 1 | 16 | **fixed: the hose leaves the side of the reservoir horizontally towards the engine, the clamp moved from the old reservoir on the right (y −0.49) to the new one** | 2–3 cm at the reservoir | per photo 16. The routing further to the pump is an estimate |
| Power steering return hose + clamp | 16 (reservoir only) | **fixed: the hose now ends in the bottom of the new reservoir** | routing is an estimate | previously it ended at the old reservoir position on the right, 75 cm from it. It goes around the front of the engine |
| Power steering pump (+ pulley, bracket, clamp 2) | – | **shift with the engine −4 cm (Z)** | per Engine | it is bolted to the engine. I moved the end of the pressure hose at the pump with it |
| Steering rack, tie rods, intermediate shaft | – | cannot be verified | – | not visible |
| Damper towers: piston rod and nut in the middle of the upper mounting | 21, 23, 31–35 | matches | 1–2 cm | they are concentric with the fixed `Upper_mount_*`. Springs, cups and dampers are below the tower sheet metal and not visible |
| Arms, subframe, anti-roll bar, hubs | – | cannot be verified | – | |
| JH3 gearbox, clutch, differential, bolts, switch, label | – | **shifted with the engine −4 cm (Z)** | per Engine | it is bolted to the engine. Engine evidence: oil cap, dipstick, right mount bolts |
| Driveshafts | – | **inner end −4 cm, outer joint stayed in the hub** | – | the shift is linear with \|y\| |
| Gear shift cables | – | **gearbox end −4 cm, ramp starting at x −0.30** | – | |
| Clutch fork lever | – | **corrected: −4 cm with the engine and the upper 2.5 cm a further 2.5 cm lower (top 0.570 → 0.505)** | estimate | the part is not visible, the correction is based on geometry (see below) |
| Clutch cable bracket (Bowden cable stop) | – | **corrected: −4 cm and the upper part a further 2.7 cm lower (top 0.572 → 0.505)** | estimate | as the lever |
| Clutch cable | – | **corrected: gearbox end −6.3 cm, ramp starting at x −0.20, no change at the bulkhead** | estimate | connects to the lever and the bracket |
| Gearbox breather | – | **corrected: new route** | the route is an estimate | previously the hose ran diagonally through the battery, up to 7 cm into it. Now it runs from the casing under the battery tray to the engine side and up beside the battery (y < 0.215); the end at the filter stayed |
| Left mount studs on the casing | – | shifted with the engine −4 cm (top 0.538 → 0.498) | – | they are under the tray, there was no need to shorten them |

## Gearbox clash with the battery: what was too high and the evidence

- **Fixed points:**
  - battery bottom from z 0.521, `Battery_bracket` tray from z 0.511 (the battery comes from 8 photos);
  - the gearbox casing is held on the engine (bell housing) and on the driveshafts: the inner joint centre was at z 0.296, the wheel hub is at z 0.31.
- **What can be seen in the photos:** neither the gearbox nor the parts on it are visible, not even in photo 16 under the battery. So I have no photo that would justify moving the casing by itself.
- **What was too high (state before the change):**
  - The JH3 casing reached 0.49–0.505, i.e. 0.6–2 cm below the tray. That is tight, but it did not intrude into the tray.
  - Parts protruding above the casing intruded into the battery:
    - clutch fork lever and clutch cable bracket up to 0.57;
    - clutch cable up to 0.62;
    - breather up to 0.59, outline as high as 0.76;
    - mount studs up to 0.538;
    - from other areas the speed sensor and the left mount with its bolts.
- **Fix:**
  1. Engine (L4_Engine) lowered the whole engine by 4 cm based on the photos. The gearbox is bolted to it, so it goes with it. The casing top is now 0.45–0.465 and there is 4.6–6 cm of room under the tray.
  2. I lowered or rerouted the protruding parts of my area below z 0.505.
  3. Check after the change: no vertex of my area is inside the battery (`cameras/verification/Chassis/check.py`, `check2.py`). Parts touch only where they belong together (cable–lever–bracket, hose–reservoir).
- I did not find exact dimensions of the JH3 casing. Renaultbook and aubito.ru state that when removing the gearbox of the Logan 2, the battery and tray come out first and then the left mount. That matches the mount being under the battery tray.

## Open items and needed from other areas

- **Motor:**
  - `Mount_gearbox_left` (now from z 0.50–0.56) and `Bolts_mount_left` (0.56–0.568) still intrude into the tray and 4–5 cm into the battery.
  - There is only 1.3 cm between the studs on the casing (top 0.498) and the tray (0.511). The mount will not fit there.
  - The mount must be low (up to ~1 cm above the studs) or moved beside the casing onto the side member. If it turns out the engine should be even lower, I will move the gearbox the same way (`ENGINE_DZ` in the module).
- **Engine control:** `Sensor_speed` and `Connector_speed` (0.485–0.555) sit on the gearbox but are not shifted by −4 cm. They must go 4 cm lower with the gearbox, then they will be under the tray (top 0.515 → about ~1 cm more is needed).
- **Electrics:** `Ground_strap_gearbox` runs through the battery and its gearbox end should go 4 cm lower with it.
- **Fuel/Intake:** the end of `Hose_vacuum_booster` is on the front booster shell at the non-return valve (−0.067; 0.147; 0.63) and fits. If the hose is going to change, the valve is at (−0.086; 0.147; 0.63).
- **Cannot be verified from photos:**
  - the rack and the whole steering under the engine, ABS unit and brake pipe routes, gearbox and clutch;
  - routes of the power steering return and suction hoses further from the reservoir;
  - exact length of the booster. The 31 cm gap between the booster and the bulkhead is suspicious. Either the booster is deeper, or it has a spacer, or the bulkhead in the model is lower/further. A side photo under the heater hoses or from below will decide.
