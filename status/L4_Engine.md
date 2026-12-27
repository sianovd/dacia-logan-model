# L4 Engine, Cooling, Ignition: check against photos (2026-12-20)

Module `scripts/L4_Engine.py` (`apply()`), helper files in `cameras/verification/Engine/`.
Comparison after the change: `cameras/verification/L4_Engine_19.jpg`, `_30.jpg`, `_33.jpg`, `_34.jpg` (before the change: `pred_Engine_33.jpg`, `pred_Engine_34.jpg`).
The points are triangulated with the `verify.py tri` command from cameras 19, 28, 30–35.

## Shift of the whole engine: 4 cm lower (Z only)

**The whole engine group is shifted by −4 cm vertically (Z). It does not move in X and Y.**

What moved:
- all objects of the `Motor` and `Ignition` collections, including the right engine mounting, the left gearbox mounting, spark plugs, HT leads and coil;
- `Cooling` parts bolted to the engine: water chamber and thermostat, water pump with pulley, pump inlet pipe and clamps at the engine;
- cooling hoses (top, bottom, expansion and both heater hoses): only the engine end moved;
- rear engine link (`Link_engine_rear`, `Bolts_linkage`): only the engine end moved, the chassis end stayed.

Why:

| Item | Difference from the model in Z | Difference in X / Y | Note |
| --- | --- | --- | --- |
| oil filler cap | −5.4 cm | −6.5 / −8 cm | 7 photos, ray error within 1 cm |
| dipstick handle | −5.3 cm | −7.7 / −6 cm | 6 photos, ray error within 1 cm |
| bolts on the right mounting bracket | −2.5 to −4 cm | about 0 / −1.5 cm | 4–5 photos, the detail photos agree with each other only to 2–3 cm |
| front edge of the filter cover | top face at z 0.705–0.739 | | the rocker cover in the model reached to z 0.74 as far as x 0.31, so the cover and dipstick handle lay inside the engine |

- Vertically all items are lower (by 2.5 to 5.5 cm), hence the 4 cm shift (accuracy ±2 cm).
- In X and Y the items do not agree: the mounting matches, the cap and dipstick are off by 6–8 cm. Those are therefore fixed individually.
- The centre of the filter cover in Y (−0.05) corresponds to the centre of the head in the model (−0.057), which also argues against a shift in Y.

**What is needed from other areas:** parts bolted to the engine must move by the same vector (0, 0, −0.04). These are:
- the gearbox with clutch and driveshafts;
- intake, throttle body, injectors and fuel rail (petrol and LPG);
- exhaust manifold, catalyst and upper lambda sensor;
- alternator with bracket and starter;
- sensors and wiring harnesses on the engine (Engine_control, Electrics).

If the main session does not accept the shift, it is enough to leave out `engine_group()` in `apply()`. The cap, dipstick and reservoir have absolute target points, so they fit even without the engine shift.

## Parts table

| Part | Photos | Status | Accuracy | Note |
| --- | --- | --- | --- | --- |
| Block, head, rocker cover, timing drive, pulleys, belts, sump, flywheel (`Motor`) | 19, 28, 30, 31, 33, 34, 35 | fixed by −4 cm in Z (whole engine) | ±2 cm in Z, not verified in X/Y | Not visible below the filter cover. The shift is derived from the cap, dipstick, mounting and cover. |
| Oil filler cap + neck | 19, 28, 30, 31, 33, 34, 35 | fixed: in total (−6.5, −8.0, −5.4) cm, cap centre at top (0.280, −0.332, 0.741) | 1 cm | The neck is moved with the cap as one. The cap sits in a black funnel at the end of the timing drive, right next to the right mounting bracket. The neck joint into the head is not visible. |
| Oil dipstick (handle) | 28, 30, 31, 33, 34, 35 | fixed: in total (−7.7, −6.0, −5.3) cm, handle centre at top (0.293, −0.150, 0.700) | 1 cm | The handle is in the cut-out of the front edge of the cover. The shift from `Photos_L4.dipstick()` (y −0.09) was an estimate and was off by 6 cm. |
| Oil dipstick (tube) | – | upper end joined to the handle, lower end moved with the engine | estimate | The route between the handle and the block is not visible. |
| Right engine mounting (`Mount_engine_right`, `Bracket_…`, `Bolts_…`) | 19, 28, 30, 31, 34 | moved with the engine by −4 cm; the bolts are now at z 0.756 (photos 0.75–0.77) | 2–3 cm | A cast bracket with the Renault logo and two bolts is visible beside the oil cap. |
| Left gearbox mounting (`Mount_gearbox_left`, `Bolts_mount_left`) | – | moved with the engine and compressed in height: mounting from 0.467–0.500, nuts from 0.500–0.508 (previously 0.50–0.568, i.e. 4–5 cm inside the battery) | cannot be verified | It lies below the battery pad (bottom at z 0.511, the battery is a fixed point). According to renaultbook the mounting is accessible only after removing the battery. X/Y unchanged: it sits on the gearbox studs (from z 0.465–0.498) and reaches to the longitudinal member (y 0.50). Verified via `bbox --module L4_Engine,L4_Chassis`. |
| Rear link | – | engine end moved | cannot be verified | Not visible on the photos. |
| Expansion tank + cap | 19, 30, 33, 34 | fixed by (−2.5, −0.9, +2.6) cm against the estimate from `Photos_L4`; cap at top (0.105, −0.629, 0.846) | 1 cm | On photos 30 and 34 the outline matches. The model tank is a little narrower than the real one. |
| Expansion hose (to the pump) | – | end at the tank pulled to the tank, end at the pump moved with the engine | estimate | The route is not visible. |
| Bleed hose (radiator → tank) | – | end at the tank pulled to the tank | estimate | Since the tank was moved in `Photos_L4` it hung 15 cm from it. |
| Radiator, fan, fan shroud | 33, 36 | cannot be verified | – | The radiator is hidden under the front cover with labels. Photo 36 is the warning label on this cover, not the radiator label: the fan may start even after switching the engine off, R134a air conditioning, part 97818 1246 R. This confirms the electric fan and air conditioning, not the radiator dimensions. |
| Top and bottom radiator hoses | – | only the engine end moved with the engine | cannot be verified | Not visible on the photos. |
| Water chamber and thermostat, water pump | – | moved with the engine | cannot be verified | Hidden under the cover and behind the timing drive. |
| Heater hoses and LPG T-pieces | – | only the engine end moved with the engine | cannot be verified | |
| Spark plugs 1–4 (`Spark_plug_*`, `Spark_plug_thread_*`, `HT_boot_*`) | – | moved with the head by −4 cm, names unchanged | cannot be verified | They have not changed relative to the head, so they remain consistent for the spark plug replacement guide. |
| HT leads (`HT_lead_1–4`, `Bracket_HT_lead*`, boots at the coil) | 33, 34 | moved with the engine by −4 cm, routing unchanged | routing does not match, see below | Only their rear part is on the photos, neither the destination nor the coil is visible. |
| Ignition coil | – | moved with the engine, position otherwise unchanged | cannot be verified | It is under the filter cover and not visible on any photo. |
| Air conditioning dryer and pipes | 19, 30, 31, 34 | unchanged | dryer 10–18 cm | Added by `Photos_L4.aircon()`, for status see `L4_Photos.md`. `Aircon_piping_to_evaporator` runs diagonally up to the bulkhead in the model, on the photos it does not run like that. I leave the fix to the author of `aircon()`. |

## What remained open

1. **HT leads.** On photos 33 and 34 four leads emerge from below the rear edge of the filter cover, in two pairs, and run rearwards over the intake manifold. Triangulation (error 1–3 cm):
   - bends at the top: pair at y ≈ −0.21 / −0.19 at (x ≈ −0.02, z ≈ 0.78–0.79) and pair at y ≈ −0.11 / −0.09 at (x ≈ −0.08, z ≈ 0.745);
   - in the model they run over the rocker cover to the bracket at x 0.11 and to the coil on the gearbox side.

   Where the leads continue to on the photos (coil) is not visible, so I am not changing the routing. A photo under the filter cover or from above behind the intake would help.
2. The photos cannot decide the engine shift in X and Y. The rocker cover and head are under the cover. The cap and dipstick would require about −7 cm in both X and Y, the mounting nothing. A possible explanation is engine tilt or a different head length, it can only be verified with a photo without the cover.
3. The −4 cm difference in Z means the engine mounting from the catalogue was high. After the shift the bottom of the sump is at z 0.222.
4. The radiator and fan cannot be verified from the photos, there is no view of them.

## What is needed from other areas

- Move all parts bolted to the engine by (0, 0, −0.04) m, the list is above. Otherwise the gearbox, intake, exhaust, alternator and starter come apart.
- Air filter cover (intake and filter area): according to triangulation it lies lower and is slanted:
  - front upper edge at z 0.705–0.739 and x ≈ 0.27–0.30;
  - rear right corner (0.148, −0.288, 0.836);
  - Torx screw of the cover at the rear right ≈ (0.15, −0.31, 0.79–0.81).

  The dipstick cut-out must be at y −0.15.
- Air conditioning: routing of `Aircon_piping_to_evaporator` (see table).
