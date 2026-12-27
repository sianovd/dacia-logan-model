# L4: changes from photos of the car (2026-12-20)

The photos are in `photos/` (40 shots from 20. 12. 2026). The changes are made by `scripts/Photos_L4.py`. `assemble.py` calls it after assembling L3, so the changes survive every new build. The photo × model comparison is in `renders/Photos_L4_comparison.jpg`. The accuracy of estimates from the photos is about ±2 cm; the scale reference was the battery (278 mm).

## Fixed (level 4, `source` links to the photo)

| Part | What it was | What it is now |
| --- | --- | --- |
| Air filter housing (`Air_filter_*`) | box 320 × 280 mm | large black cover over the whole engine (about 270 × 380 mm), cut-out for the dipstick at the front, raised corner at the rear left. The spark plugs and coil are under it. Only one screw is confirmed (Torx, rear right). |
| Intake snorkel (`Intake_snorkel`) | above the cover | ribbed hose runs from the air inlet behind the grille low under the front edge of the cover |
| Oil dipstick | x 0.44, y −0.19 | yellow handle in the cut-out of the front edge of the cover (y −0.09) |
| Battery | 207 × 175 mm, longer side along the car | Bosch S5 A08, 70 Ah AGM, 278 × 175 × 190 mm, longer side transverse, positive (red cap) on the engine side. Bracket and cables are only rotated, the cables are not reconnected. |
| Power steering reservoir | on the right (−Y) behind the expansion tank | front left ahead of the battery, lower than the battery |

## Added

- Air conditioning: the car has it (photos of the pipes, R134a/R1234yf label on the fuse box). Added an aluminium bottle (dryer, Renault label 92 45 42…) between the expansion tank and the engine, and two pipes. The compressor is still missing.
- Transverse roof bars on the longitudinal roof rails.
- Towbar with ball.

## Intake at the rear, exhaust at the front (swapped 2026-12-20, without a side photo)

**No longer valid, disproved 2026-12-25: the exhaust is at the rear, see [L4_Exhaust.md](L4_Exhaust.md).**

The model had the intake at the front (towards the radiator) and the exhaust at the rear. There is no photo from the side or below, so this decides:

- Behind the cover by the bulkhead there is a transverse black pipe. At its right end it has a Delphi connector (intake pressure sensor), at its left end an aluminium throttle body with a clamp. The intake in the model had exactly this arrangement, only on the other side of the engine.
- The HT leads run across this pipe in clips. Renaultbook says the leads are clipped on the intake manifold.
- The raised corner of the filter cover at the rear left lies directly above the throttle body, so it is the air outlet.
- The lambda sensor by the bulkhead (IMG_..121308559) is taken to be the lower sensor on the pipe under the engine.

What changed: 116 parts of the intake, injectors (petrol and LPG), throttle body and sensors, rockers and valves of both sides, HT leads, exhaust manifold, catalyst and upper lambda sensor are mirrored through the centre of the head (x = 0.22). Newly added are the outlet from the filter to the throttle body and the downpipe from the catalyst under the engine to the flexible joint. The lower lambda sensor is moved onto this pipe. The brake booster vacuum hose has its intake end moved.

What remains uncertain: if the decision turns out wrong, it is enough to switch off `swap_intake_exhaust()` in `Photos_L4.py`. The routings of the downpipe, filter outlet and lambda sensor cables are estimates. The oil dipstick now passes between the branches of the exhaust manifold. A view from below or under the filter cover will verify it.

## Confirmed, unchanged

- The engine ECU is on the left behind the battery.
- The fuse box is on the left next to the battery, the expansion tank front right, the brake fluid reservoir rear left by the bulkhead.
- The yellow oil cap is front right, outside the cover.

## Further facts from the photos

- One headlamp is an aftermarket TYC (H4).

## 2nd round: photo cameras and measured positions (20. 12. 2026)

- `scripts/Photo_cameras.py` + `cameras/points.json` (points marked on photos 19, 28, 30–35) → `cameras/ba.json`.
  The camera of photo 33 is aligned to the body and the upper damper mountings. The other cameras and points are computed
  jointly with the battery as a rigid box 278 × 175 mm. The mean error comes out at about 29 px, i.e. 1–2 cm.
- Cameras `Photo_19 … Photo_35` are in `dacia-logan.blend` (collection `Photo_cameras`) and have the photo as background.
  Their positions are in `cameras/poses.json`, the comparisons in `cameras/comparison/*.jpg` and the table in `cameras/CHECK.md`.
- Fixed in `Photos_L4.measured()`:
  - battery 31 cm rearwards and 12 cm towards the engine; both poles are on the rear edge, positive on the engine side
    (the red cap, triangulated separately, agrees to 1 cm). This removed the overlap with the headlamp.
  - brake fluid reservoir and master cylinder 26 cm forward and 15 cm towards the centre; booster only by 17 cm.
  - the fuse box in the engine bay stands behind the battery by the damper tower, the ECU behind the battery.
  - the power steering reservoir is ahead of the battery, (0.37, 0.31).
  - the expansion tank is just ahead of the right tower (the shift is an estimate).
  - leftovers after swapping the intake: LPG hoses and harness are at the injectors at the rear, the old `Air_filter_outlet` is deleted.
- After the fix the points fit the photos as follows (average):
  - battery, brake fluid reservoir, booster, fuse box and coolant cap: 1–4 cm;
  - oil cap and dipstick: 6–7 cm;
  - filter cover corners: 7–14 cm (partly because the point is a bbox corner, not a visible edge);
  - air conditioning dryer: 13 cm (not certain that it is the dryer).
- Remaining: cameras for the detail and outdoor photos (so far only 8 overview ones), coil position (not on the photos),
  hoses and cables to the moved parts are only stretched to them.
- Battery cables (`Photos_L4.battery_cables()`):
  - positive runs from the pole behind the battery to the fuse box, negative and the ground strap go down behind the battery;
  - harnesses and hoses that in L1 were routed through the new battery position are dragged behind the battery or along the wing.
  - The routings are estimates.
  - Not dealt with: parts on top of the gearbox (speed sensor, clutch cable, left mounting) reach about 5–10 cm into the bottom of the battery.

## 3rd round: exact battery and check by area (2026-12-20)
- Battery: exact model Bosch S5 A08 (`scripts/Battery_L4.py`), 278 × 175 × 190 mm, lid centre (0.212, 0.382, 0.696). It is the scale reference for the other parts.
- Tool `scripts/verify.py` + `verify_blender.py`: render from the photo camera over the photo, triangulation, `pose` for more photos (outdoor cameras 00, 04, 05, 07 in `cameras/poses_extra.json`).
- Modules `scripts/L4_<Area>.py` are run by `Photos_L4.apply()` (alphabetically), reports `status/L4_<Area>.md`:
  Electrics, Body, Engine (whole engine 4 cm lower), Chassis (gearbox with the engine, left mounting under the battery), Intake (filter cover 46 cm wide and slanted, intake 13.5 cm higher, exhaust tailpipe shortened).
- Merging in `Photos_L4`: the throttle body, MAP, air temperature and upper lambda are moved only by L4_Intake, their harnesses are pulled to the connectors at the end; three cables from Electrics are pushed away from the battery corner. Nothing now reaches into the battery.
- Overall comparison: `cameras/verification/L4_vse_{04,32,33,34,35}.jpg`.
