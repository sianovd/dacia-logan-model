# L4 Electrics: check against photos (2026-12-20)

Module `scripts/L4_Electrics.py` (`apply()`), collections `Electrics` and `Engine_control`. The battery (`Battery*`, `Terminal_*`,
`Cover_terminal_plus`) does not change. The comparisons are in `cameras/verification/L4_Electrics_32.jpg`, `_33.jpg`, `_35.jpg` (whole model,
`--module L4_Electrics,L4_Engine`) and in `L4_Electrics_detail_32.jpg` (this area only). Helper scripts and listings:
`cameras/verification/Electrics/`.

Photos (index from `verify.py photos`): 08 battery, 10 and 12 fuse box, 11 ECU, 32, 33 and 35 overview with camera.

| Part | Photos | Status | Accuracy | Note |
| --- | --- | --- | --- | --- |
| Engine fuse box (`Fusebox_engine`, `_cover`) | 32, 33, 35, 10, 12 | fixed: centre from (0.12, 0.60, 0.65) to (0.17, 0.59, 0.76), i.e. 5 cm forward and 11 cm higher. The box is narrower and shallower: 13.5 × 12.5 cm, height 14 cm at the rear and 6 cm at the front. The cover slopes forward, rear edge at height 0.84, front at height 0.76. | outline in the image 1–2 cm, depth ±3 cm | The cover corners are a rectangle fitted from three photos (rms 30 px, same as the camera error). All cameras look from the front and above, so the cover slope and the bottom height (0.70) are the least certain. The bottom is set by the negative cable, which runs under the front edge of the box. |
| Fuses and relays in the box (`Fuse_*`, `Socket_*`, `Relay_main_Er5`, `Relay_pump_Er3`) | 33, 35 | fixed: sockets and relays were hanging in the air at the old position ahead of the battery (x 0.30–0.40). Now they are offset by (−0.225, +0.10) and recalculated to sit inside the box. | as the box | Not visible inside the box. |
| ECU (`ECU`, `EC_ECU_*`) | 11, 32, 33, 35 | matches | within 2 cm | The outline of the silver box with the service label matches in all three views. |
| ECU connectors (`Connector_ECU_A/B`) | 10, 11, 32, 33, 35 | fixed: from the top face (from z 0.79) to the outer side at the front end of the ECU (z 0.62–0.77, y 6 cm outwards), turned vertical | ~2 cm | On the photos there is only a rusty bracket and a label on top. The black connectors with purple locks are on the side towards the box. |
| Negative cable (`Cable_battery_minus`) | 08, 32, 33, 35 | fixed: from the terminal it goes out to the wing under the front edge of the fuse box, then forward and down. Previously it ran behind the battery. | 2 cm in the visible part | The far end (ground point at the front) is unchanged, it is an estimate. |
| Ground strap to the gearbox (`Ground_strap_gearbox`) | 08, 32 | fixed: from the negative terminal it goes out and then down beside the battery and its bracket (y 0.566). The end at the gearbox is 4 cm lower (L4_Chassis). It does not pass through the battery. | upper part 2 cm, bottom estimated | |
| Positive cable to the fuse box (`Cable_plus_fusebox`) | 08, 32, 35 | fixed: runs behind the battery below cover level into the bottom of the new box | estimate | Not visible on the photos. In render 32/35 a red cable is visible behind the battery, on the photo there is none. The cable may be black or run lower. |
| Starter cable (`Cable_starter`) | 32, 08 | fixed: it ended in the air at the old battery position (0.45, 0.45, 0.71). Now it runs from the positive terminal along the inner side of the battery down to the starter. | estimate | The lower part is not on the photos. |
| Starter excitation (`Cable_excitation_starter`) | 32 | fixed: it ended in the air ahead of the battery, now it runs into the fuse box (starter relay, Renault UPC) | estimate | |
| Engine harness (`Harness_engine`, `EC_Clamp_harness_1–3`) | 32, 33, 10 | fixed: it started in the air at the old ECU position (0.16, 0.52, 0.82). Now it runs from the lower ECU connector behind the battery and along its inner side to the engine. Clamps 1–3 are moved onto the new routing (clamp 2 was inside the battery). | estimate, not visible behind the battery | The part of the harness on the engine does not change, it is only 4 cm lower. |
| Harness to cabin (`Harness_to_cabin`) | 32, 33 | fixed: it started in the air (0.24, 0.52, 0.82). Now it runs from the upper ECU connector along its side rearwards to the grommet. | estimate | |
| Battery bracket (`Battery_bracket`) | 08, 32 | matches | – | Tray under the battery. |
| Hold-down foot (`Battery_foot`, `Battery_bolt_feet`) | 08 | fixed: from the outer side to the front ledge in the middle (x 0.30–0.33, y 0.32–0.41) | uncertain | On 08 the bolt is only partly visible, below the front edge of the battery near its middle. |
| Parts on the engine: starter, alternator, sensors, injector connectors, harnesses on the engine | – | moved 4 cm lower with the engine (L4_Engine). Harnesses and cables running from the engine to the body have only the engine end lowered (weighted by \|y\|). | – | Nothing was verified from the photos here, the parts are under the engine cover. |
| Speed sensor and its connector | – | moved 4.5 cm lower with the gearbox (L4_Chassis), so it is under the battery tray. The harness to the sensor is now led below the tray right up to the connector, previously it did not end at it. | – | |
| Lower lambda (sensor) | – | unchanged (it is on the exhaust), only the cable end at the connector on the engine is lower | – | |
| Horn | – | not in the model | – | I cannot see it on the engine bay photos (it will be behind the grille). |
| Cabin fuse box, OBD, fuel pump, accelerator pedal | – | cannot be verified | – | Not on the photos. |

## Open

- Cover slope and bottom height of the fuse box: a side or top view with a camera is missing. A camera for photo 10
  or 12 would help. The attempt to pose photo 08 from battery points only failed (the points lie almost in one plane), so I deleted it from
  `cameras/poses_extra.json`.
- Routings of the positive cable, starter cable, excitation and harnesses behind the battery are estimates. On the photos from above the battery and ECU hide them.
- Colour of the positive cable to the fuse box: it is red in the model, on the photos there is no red cable behind the battery.

## Needed from other areas

- Body: the damper tower `Tower_damper_front_L` is simplified into a wide cylinder (x −0.115..0.115 up to z 0.64).
  The fuse box (x from 0.10) reaches about 1.5 cm into it. The real tower is narrower below the mounting plate.
- Gearbox (Chassis): the speed sensor is under the battery tray, sitting on the gearbox cover from L4_Chassis. A collision
  check is worthwhile.
