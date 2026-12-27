# L4 Body, Lighting, Glass, Wheels, Rear axle, Interior: check against photos (2026-12-20)

Module: `scripts/L4_Body.py`. Comparisons: `cameras/verification/L4_Body_00.jpg`, `_04`, `_05`, `_07`
(before the fix `K0_*.jpg`, headlamps `K0svL_32/33.jpg`). Helper script `cameras/verification/Body/plane.py`
computes the intersection of a ray from a photo with a plane.

Cameras of the outdoor photos are in `cameras/poses_extra.json` and were computed with the `verify.py pose` command, focal length 2540 px
(EXIF: all 40 photos have 5.88 mm). The points were wheel trim centres, tyre tops, door handles and the mirror.

| Photo | Camera | Mean error |
| --- | --- | --- |
| 00 | right side | 12 px |
| 04 | left side | 10 px |
| 05 | rear 3/4 from the left | 31 px |
| 07 | rear 3/4 from the right | 19 px |

Photos 01, 02, 03 and 06 have no camera. Photos 01 and 02 were only looked at, the length of the bars was measured from photo 06 (see table).

## Overall dimensions
The model matches the manufacturer's data (auto-data.net, parkers.co.uk): length 4.489 m (manufacturer 4.492), wheelbase 2.634 m,
front overhang 0.815 m (0.813) and rear 1.040 m (1.046), width 1.732 m (1.733), track 1.49 m.
On photos 00 and 04 the wheelbase, roof height, window line, handles and mirrors agree to 1–3 cm. The ends of the car in cameras
00 and 04 project up to ~5 cm further than on the photo. The model has angular corners front and rear, the real car has rounded ones.
So I am not changing the length.

## Parts

| part | photos | status | accuracy | note |
| --- | --- | --- | --- | --- |
| Transverse roof bars `Cross_rod_1/2` + feet | 00, 04, 06 | fixed: front one 41 cm rearwards (x −1.55 → −1.96), rear one 15 cm rearwards (−2.45 → −2.60); length 1.06 → 1.30 m | ±5 cm | feet triangulated on the rails (y ±0.52) from photos 00 and 04; length from photo 06 (bar 745 px, feet 595 px apart) |
| Longitudinal rails `Roof_carrier_L/R` | 00, 04 | matches | ±5 cm | |
| Wheel trims `Hubcap_*` | 04, 00 | fixed: diameter 0.368 → 0.40 m | ±1 cm | ratio of wheel trim radius to tyre radius from photo 04 is 0.634–0.66 |
| Tyres `Tyre_*` | 04 | matches (Ø 0.622 m) | ±1 cm | "R15" is legible on the sidewall, width and profile are not; 185/65 R15 fits |
| Fuel filler flap + neck bowl | 00, 07 | fixed: centre by +26 cm in X and +20 cm in Z (to −2.68 / 0.975); size 0.13 × 0.12 → 0.22 × 0.185 m | ±3 cm | they are above the rear wheel just behind the rear door, there is an LPG sticker on the flap |
| Towbar: ball and neck | 05, 07 (06 view only) | fixed: ball 14 cm rearwards and 8 cm higher, to (−3.89; 0; 0.51); neck rebuilt from the cross-member | ±6 cm | triangulation 05 + 07 (ray deviation 2 cm), but the cameras have a 20–30 px error. The cross-member is unchanged |
| Tail lights `Light_rear_*` | 00, 04, 06, 07 | matches | ±5 cm | distance between inner edges from photo 06 (by the number plate 520 mm) is 1.22 m, model 1.26 m; height 0.33 m |
| Mirrors, door handles | 00, 04, 05, 07 | matches | ±2 cm | these are the points the cameras are computed from |
| Windows (side, rear, windscreen) | 00, 04, 07 | matches | ±3 cm | |
| `Headlamp_L` (original) | 32, 33, 35 | matches, unchanged | ±2 cm | depth to x 0.37–0.38 is correct, see below |
| `Headlamp_R` | 33, 37 | matches, unchanged | ±3 cm | **it is the aftermarket TYC**, see below |
| Fog lamps, indicators, 3rd brake light, number plate lamp | 01–07 | cannot be verified accurately | — | visible, but not measured; they look right at first sight |
| Body around the engine bay (towers, wings, front panel, scuttle) | 32, 33, 35 | not changed (camera reference) | — | see "Open" |
| Instrument cluster `Instrument_cluster` | 38, 39 | layout confirmed, position cannot be verified | — | three gauges: rev counter, speedometer 0–210 km/h and LCD with fuel gauge. There is no camera or scale on the photos |
| Other interior (seats, steering wheel, console, pedals) | — | cannot be verified | — | not on the photos |
| Rear axle (`Rear_axle`) | 00, 04 | cannot be verified | — | hidden by the wheel and bumper. Only the hub positions match (wheelbase and track) |

### Headlamps (known problem "Headlamp_L to x = 0.38")
- On photos 32, 33 and 35, on the top of the left headlamp housing, two posts and a screw of the plastic bracket
  on the front panel are visible. Triangulation (ray deviation 1–2 cm) gives:
  - pillars (0.39; 0.59; 0.81) and (0.42; 0.55; 0.81);
  - screw (0.37; 0.53; 0.83).
- So the housing really does reach back to x ≈ 0.37–0.38. The model depth is correct. 8 cm remain to the battery (x 0.30).
- The remaining difference: the real rear end of the housing is about 6–8 cm wider towards the centre line (to y ≈ 0.53, model from 0.618).
  I did not change it, because that part lies below the body front panel, which is a fixed reference.
- The label from photo 37 says "TYC, H4, E4 24082, 20-E611 R". On photo 33 the same white label is on the **right** headlamp
  (on the left in the image, by the expansion tank). The left one has only moulded lettering without a TYC label.
  So the aftermarket TYC is the right one (`Headlamp_R`).

## Open and what is needed from other areas
- **Main session / `Photos_L4.notes()`**: after the L4 modules it overwrites `Headlamp_R["Photo_L4"]` with the text "which one, we do not know
  from the photo". My finding is therefore also stored in `Headlamp_R["Photo_L4_body"]`. Please fix the text in `notes()`
  to "the right headlamp is a TYC 20-E611 R".
- **Chassis / exhaust**: on the render from photo 07 the exhaust tailpipe sticks out on the right behind the bumper, on photos 05, 06 and 07
  no tailpipe is visible. Worth checking (the tailpipe tends to be hidden below the bumper).
- The height of the towbar ball (0.51 m) is at the upper limit. A camera for photo 06 or a side photo from the rear would be more accurate.
- The body corners in plan view are angular (bumpers, tailgate). On the photos this makes an outline difference of ~5 cm. If
  it mattered, the shape would need rounding, not moving parts.
- The inner rear part of the headlamp housing (see above) and the position of the H4 cap and connector are not visible on the photos.
