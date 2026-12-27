# L4 Intake, LPG, Exhaust: check against photos (2026-12-20)

Module `scripts/L4_Intake.py` (`apply()`, runs after `L4_Engine`). Points and pixels: `cameras/verification/Intake/body.txt`.
Comparison after the change (both modules, `--module L4_Engine,L4_Intake`): `cameras/verification/L4_Intake_30.jpg`, `_31.jpg`, `_33.jpg`,
`_34.jpg`, `_35.jpg` (engine bay), `_05.jpg`, `_07.jpg` (exhaust from the rear). Intake only: `intake_only_31.jpg`, `intake_only_34.jpg`.
Before the change: `pred_33.jpg`, `pred_intake_34.jpg`, `pred_lpg_30.jpg`.

The points are triangulated with the command `verify.py tri` from cameras 19, 28, 30–35. Accuracy check: the brake
reservoir cap comes out 0.5 cm in X and Y and 2 cm in Z from the measured position.
All cameras shoot from the front from above, so depth along the ray is uncertain. On the right side (−Y) the steep
cameras 19 and 30 help and accuracy is about 2 cm. At the rear left (+Y) there is no steep camera and accuracy in X and Z is about ±5 cm.
Y is accurate to 1–2 cm everywhere.

## Table by part

| Part | Photos | Status | Accuracy | Note |
| --- | --- | --- | --- | --- |
| Filter cover, `Air_filter_housing` + `_cover` | 19, 28, 30–35 (detail 14) | **corrected**: width 38 → 46 cm (y −0.285…0.175, centre 5 cm towards −Y), lower edge 0.765 → 0.705, top face is sloped (front 0.735, rear 0.83, previously flat 0.855). Front edge x 0.27–0.32 (previously 0.355), rear edge 0.115 (previously 0.085). | 2 cm right and front, 4 cm rear left | The outline now fits photos 30, 31, 33, 34, 35. The 7–14 cm difference in `CHECK.md` was real: the cover was narrow, shifted towards +Y and high. |
| Dipstick cut-out | 30, 31, 33, 34, 35 | **corrected**: y −0.13…−0.01 → −0.197…−0.112 (centre −0.155), bottom x 0.274 | 1 cm | Agrees with L4_Engine (dipstick y −0.15). The right part of the cover (−Y) protrudes further forward (x 0.318) than the left (0.296). |
| Raised part at the rear left, `_cover_lug` | 28, 31, 32, 33, 34, 35 | **corrected**: extended rearwards from x 0.085 to −0.045, above the throttle body. Top 0.883 → 0.842, sloped front edge from (0.138, 0.082) to (0.175, 0.175). | Y 1 cm, X and Z ±4 cm | It is the duct from the filter rearwards and down to the throttle body. Confirms the air outlet at the throttle body. |
| Torx bolt `_bolt_1` | 26, 30, 33 | **corrected**: (0.097, −0.166) → (0.150, −0.300, 0.800) | 2 cm | Point from L4_Engine, fits the new cover corner. |
| Insert, mountings, breather and gearbox necks under the cover | – | moved with the new cover bottom | cannot be verified | Not visible. The insert has the cover outline reduced by 2.5 cm. |
| Snorkel `Intake_snorkel` | 15, 29, 31, 33 | **corrected**: thicker (r 32 → 42 mm). Runs horizontally in front of the cover at x ≈ 0.38 and z ≈ 0.71, from the elbow on the right (−Y) to the left. Enters the cover from below at y 0.04 (previously through the front face at z 0.78). | 2 cm | Corrugated hose wrapped in fabric. The elbow and the section to the intake behind the grille are estimates, they go down and are not visible. |
| Snorkel neck `Air_filter_neck_snorkel` | 31, 33 | **corrected**: (0.367, 0.055, 0.785) → (0.305, 0.04, 0.70) | 2 cm | Black extension under the left part of the cover. |
| Intake manifold `Intake_plenum` (+ cap, bolts, throttle body gasket) | 14, 26, 30, 31, 33, 34, 35 | **corrected**: by (+3.7, −5.5, +13.5) cm and extended by 3 cm towards −Y. Top face is at z 0.79, the end at the MAP at y −0.29. | 3 cm in Y, ±4 cm in X and Z | In the photos the top face of the manifold is right behind the rear edge of the cover, level with the cover. In the model it was 13 cm lower (top face 0.655). |
| Intake runners `Intake_runner_1–4` | – | head end moved with the engine by −4 cm, manifold end with the manifold | cannot be verified | Under the cover. The shape is an estimate. |
| Flange, gasket and bolts at the head, petrol injectors | – | moved with the engine by −4 cm | cannot be verified | Per L4_Engine. |
| Throttle body (+ motor, neck, connector, bolts, clamp) | 14, 26, 28, 31–35 | **corrected** the same as the manifold, by +13.5 cm in Z. Centre now (0.04, 0.044, 0.735). | 3 cm | Silver throttle with a clamp on the left behind the cover, right by the raised part. In photos 31 and 34 it fits to 1–2 cm. The clamp is at (−0.01, 0.054, 0.78) from 6 photos. The parts belong to the `Engine_control` collection, but the assignment gave them here. |
| MAP sensor + connector + bolt | 14, 26, 30, 31, 33, 34, 35 | **corrected**: from (−0.04, −0.06, 0.60) to the right end of the manifold (0.065, −0.262, 0.81) | 3 cm | The Delphi connector is at (0.09, −0.26, 0.83) in the photos. The parts are in `Engine_control`. |
| Air temperature sensor + connector | – | moved with the manifold | cannot be verified | |
| Filter outlet `Air_filter_outlet` | 14, 26, 31 | **corrected**: the 20 cm pipe is now a short neck from the raised part into the throttle body | estimate | |
| Petrol fuel rail (`Fuel_rail*`) | – | **corrected**: mirrored rearwards above the injectors (x 0.355 → 0.085) and moved with the engine by −4 cm. The end of `Fuel_line` is pulled to the new fitting. | cannot be verified | The intake swap missed it, it stayed at the front by the exhaust, 25 cm from the injectors. |
| LPG nozzles in the intake `LPG_nozzle_1–4` | 14, 26, 31, 34 | **corrected**: from x 0.41 (front, old intake position) to the top side of the runners behind the cover, (0.07, cylinder y, 0.755) | 3 cm | In the photos four thin hoses run from above into the manifold right behind the cover. |
| LPG hoses `LPG_small_hose_1–4` | 14, 26 | new route: arc from above from the LPG injector to the nozzle | estimate | |
| LPG rail, injectors, connectors, harness at them | – | moved with the manifold (+13.5 cm), now at z 0.82–0.85 behind the manifold | cannot be verified | The rail is not clearly visible in the photos. The hoses come from the rear from above, which matches the position. |
| LPG pressure sensor + connector | – | moved from x 0.52 (front) to the right end of the LPG rail | estimate | Leftover after the intake swap. |
| Hose filter → LPG rail | – | new route from the filter on the right around the cover to the rail at the rear | estimate | |
| LPG filter, reducer, solenoid valve, LPG ECU, tank, multivalve, pipes | 19, 30 | unchanged | cannot be verified | Where the filter is (0.40, −0.33), the photos show the air conditioning pipe and the oil neck, the filter is not visible. The reducer at the bulkhead on the right is hidden by hoses. |
| Hose to the purge valve `Hose_purge_intake`, valve | – | moved with the intake | estimate | |
| Exhaust manifold, nuts, heat shield, catalytic converter, flange, gasket, upper lambda (+ connector and bracket) | – | moved with the engine by −4 cm | cannot be verified | In photos from above they are under the cover and behind the snorkel. In photo 15 no shiny shield is visible under the snorkel, but it is covered. |
| Downpipe `Exhaust_down_piping` | – | catalytic converter end −4 cm, flexible joint end unchanged | estimate | |
| Upper lambda cable | – | sensor end moved by −4 cm | estimate | It is in `Engine_control`. |
| Exhaust tailpipe `Tailpipe` | 05, 07 | **corrected**: shortened by 19 cm forwards, now ends in the rear part of the silencer (x −3.455, previously −3.647) | 3 cm | In photos 05 and 07 there is no tailpipe under the bumper. In the model it stuck out under the right corner of the bumper. |
| Rear silencer + hangers 4, 5 | 07 | moved 5 cm forwards, rear pipe end pulled in | estimate | In photo 07 the rear lower edge of the silencer in the model still peeks slightly below the bumper (`L4_Intake_07.jpg`). But the body model fits this photo only to 2–3 cm and there is a shadow under the bumper. I changed no more. |
| Rest of the exhaust, fuel tank, pump, filler necks | – | unchanged | cannot be verified | They are not in the photos. |

## Intake at the rear, exhaust at the front: verifying the decision

**Does not apply to the exhaust and the intake runners, disproved 2026-12-25: see [L4_Exhaust.md](L4_Exhaust.md). The intake plenum section at the rear holds.**

The photos support the decision, none disproves it:
- Behind the cover at the bulkhead is a black plastic intake manifold. At its right end (−Y) is a sensor with a Delphi connector,
  at the left end a silver throttle body with a clamp (14, 26, 31, 34).
- Four thin LPG hoses run into the top of the manifold (14, 26), so the gas nozzles are in the intake at the rear.
- The raised part of the cover leads rearwards directly over the throttle body, it is the air outlet from the filter.
- The snorkel enters the cover from the front from below. So the filter has its inlet at the front and its outlet at the rear to the throttle body.
- According to L4_Engine the HT leads run rearwards over the intake manifold (renaultbook: the leads are clipped to the intake).

The exhaust itself is not visible in any photo from above, so confirmation of a front exhaust is only indirect.
Photo 27 (lambda sensor on a pipe with thermal insulation next to the brake pipes on the body) has no camera.
It cannot tell whether it is the lower sensor under the engine (as `Photos_L4` assumes) or something else.
But it does not speak against the decision.

## What remained open

1. The rear and left part of the cover and the whole intake have an uncertainty of ±4–5 cm in X and Z (a steep camera from the left is missing).
   A photo from above over the bulkhead or from the left would help.
2. The LPG rail, reducer, filter and their hoses are not visible in the photos. The positions are from L3 and after the intake swap only carried over.
3. The snorkel from the elbow down to the intake behind the grille is not visible.
4. The exhaust under the car, the catalytic converter and both lambdas are not visible. A photo from below or from the side under the bumper would help.
5. Rear silencer: photos 05 and 07 cannot determine its height and position along the car precisely.

## What is needed from other areas

- **Engine control (`Engine_control`)**: in this module the throttle body moved (`Throttle_body*`,
  `Connector_throttle_body`, `EC_Bolt_throttle_body_*`), the MAP (`Sensor_pressure_intake`, `Connector_MAP`, `EC_Bolt_MAP`),
  the air temperature sensor and the upper lambda with connector and bracket. If the Engine control module moves them too, they must agree
  so that the shift is not added twice.
  Their harnesses are not pulled along: `Harness_to_throttle_body`, `Harness_to_MAP`, `Harness_to_temperature_air`,
  `Harness_to_lambda_upper`. The harness ends now hang about 13–20 cm below the parts.
- **Brakes / Fuel_intake**: I did not change `Hose_vacuum_booster`. Its end at the intake manifold is probably still at the old height, about 13 cm below the manifold. I have not verified it.
- **Engine / Ignition**: according to the photos the HT leads run over the intake manifold at z ≈ 0.78. The manifold is now at this height, so it matches the triangulation in `L4_Engine.md`.
- **Body**: in photo 07 the rear bumper of the model sits about 2–3 cm lower than in the photo.
