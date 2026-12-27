# L4 Exhaust, ignition and intake (2026-12-25)

Script: `scripts/L4_Exhaust.py`, runs last of the L4 areas.

**Correction of the mistake of 20 Dec 2026:** the exhaust is at the rear by the bulkhead, the head's intake ports at the front. At the top rear lies only the intake plenum section with the throttle body, the runners go over the rocker cover forwards. Evidence: renaultbook drawings (fig. 3105, 3163–3168, 3184, 3232) and `photos/IMG_20261220_121308559.jpg`. Backup of the previous model: `backups/dacia-logan_2026-12-20.blend`.

| Part | Source | State | Accuracy | Note |
| --- | --- | --- | --- | --- |
| Exhaust_manifold, nuts, shield | fig. 3163–3168 | L3 / shield L2 | position about ±3 cm | 5 nuts 10 and then 25 Nm |
| Flange_catalyst, Exhaust_bolts_spring, ring | fig. 3184 | L3 | shape estimate | 2 studs 6.5 Nm, nuts 21 Nm; flexible bellows removed from the model, it is not on the drawing |
| Catalyst, Front_pipe | fig. 3184, part sellers | L3 / L2 | total length 790 mm from a source; body ±15 % from the picture | under the floor, not at the engine; route estimate |
| Catalyst_monolith, _mat | krosfou (cordierite) | L2 | thicknesses estimate | for the section |
| Lambda_upper | photo, fig. 3184 | L4 | ±3 cm | sticks up behind the flange |
| Lambda_lower | fig. 3184 | L2 | ±5 cm | behind the catalytic converter |
| Ignition_coil | fig. 3231, 3232 | L2 | body estimate | rear side of the intake, at the timing side; terminal order not verified |
| HT_lead_1–4 | fig. 3231, photo 121242952 | L3 | in the model 329–375 mm, the set sold is about 490 mm | the real ones have a bigger loop |
| Intake_runner_1–4 | fig. 3105 | L2 | cross-section estimate | |
| Ring_set_piston, Oil_seals_valve | generic shape | L1 | D4F dimension not found | to explain the oil path |

Remaining: the intake runners intersect the air filter box, the LPG nozzle bracket and the dipstick handle; the front pipe touches the booster hoses; the shield touches the brake booster. Comparison with photos 30, 33 and 35 (`cameras/verification/exhaust_*.jpg`): filter cover, dipstick, oil cap and battery fit as before, the HT leads lie in two pairs where the photo shows them. The exhaust is not visible in these photos.
The check dimensions of both bosses and the catalytic converter height in `reference/L3_GearboxExhaust.csv` are void: they were derived from the wrong position.
