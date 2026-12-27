# L3 RearBrakesWheels – rear axle, brakes, wheels (Logan MCV II K52, 1.2 16V D4F 75 hp)

Script `scripts/RearBrakesWheels_L3.py` → `parts/RearBrakesWheels_L3.blend` (collections Rear_axle, Brakes, Wheels),
reference `reference/L3_RearBrakesWheels.csv`, measurements `measurements/L3_RearBrakesWheels/` (44/44 OK),
previews `renders/RearBrakesWheels_L3*.png`.

## Object counts and levels (L2 → L3)

| System | before (L2 script) | after (L3) |
| --- | --- | --- |
| Wheels | 8 (8× level 2) | 20 (8× 3, 4× 2, 8× 1) |
| Rear_axle | 23 (4× 2, 19× 1) | 37 (8× 2, 29× 1) |
| Brakes | 64 (12× 2, 52× 1) | 96 (4× 3, 32× 2, 60× 1) |

Level 3 = repair-level detail modelled and key dimension/position from a source; 2 = dimension or position from a source;
1 = estimate. The source of each part is in its `source` property, faults in `faults`.

## Main findings for the MCV II (K52) compared with the saloon

- **Front discs:** 258 × 22 vented, height 44, min. 19.8 (TRW DF6534, Meyle 16-15 521 0034/PD – both explicitly
  Logan MCV II 1.2 D4F 732/734 from 02/2013; Brembo lists only 258 × 22 for the MCV II 1.2). The 1.2 saloon has 259 × 12 solid;
  no source assigns 259 × 20.6 to the MCV II 1.2; 238 is the Logan I. → STATUS.md (259 × 20.6) needs
  correcting (not my files).
- **Rear drums:** MCV (K52) has a 9" drum 227.6 / limit 229.5 and wheel cylinder 19 (renaultbook, specification), saloon 203 / 17.5.
  Brembo 14.E312.60 (with ABS): 228.6, overall height 89; outer diameter 261 (Blue Print ADBP470023). Shoes 228 × 42.
  Winparts also lists Delphi BFR624 (203) for the MCV II D4F – the K52 specification decided.
- **Rear damper:** different from the saloon (TRW JGT1340T of the saloon does not list the MCV II; Meyle 16-26 725 0008 / OE 8200742812 does);
  KYB 343418 with the same OE: length 365, stud at top, eye at bottom; piston rod 11.
- **Rear spring:** MCV II KYB RA5380 (length 315, Ø 103–104, wire 12.2), but only for heavier engines; none found
  for the D4F – dimension used at level 1.
- **Rear beam (torsion beam):** same type as the saloon; MCV II dimensions not found, V-profile shape estimated.
- **Wheels:** OE 185/65 R15 88T on 6J × 15 ET40 (ET38–42), 4 × 100, centre bore 60.1, M12 × 1.5 bolts, 105 Nm,
  2.0 bar (koleso.ee, MCV II L52/K52 2013–2017); auto-data: 6J × 15. Permitted 5.0–6.0J → model 6J.

## Parts – Wheels

| Part | Level | Source / verified | Estimate | Unknown |
| --- | --- | --- | --- | --- |
| `Tyre_*` | 2 | 185/65 R15, wheel centre (interface) | sidewall profile | brand/size on the actual car |
| `Wheel_rim_*` | 3 | 6J, ET40, 4 × 100, DIA 60.1, J flange 17.3 | centre pressing | steel or alloy |
| `Wheel_bolts_*` (new, 4 per wheel) | 3 | M12 × 1.5, 105 Nm, pitch circle 100 | 17 mm spanner (seller catalogues) | bolt length |
| `Inflation_valve_*` (new) | 1 | – | position, shape | – |
| `Hubcap_*` (new) | 1 | – | steel wheel + wheel trim (largus: steel rims) | wheel trims or alloy – photo |

## Parts – Rear_axle

| Part | Level | Source / verified | Estimate | Unknown |
| --- | --- | --- | --- | --- |
| `Rear_beam` | 1 | type (torsion beam) | V-profile, X −2.505, width | exact cross-section |
| `Arm_rear_*`, `Flange_arm_*` | 1 | track (largus) | shape, flange moved inwards (it was in the backing plate) | – |
| `Bushing_arm_*` (incl. bolt), `Mount_arm_rear_*`, `Bolts_mount_arm_*` (new) | 1 | – | position, M12 | tightening torques |
| `Pin_hub_Z*`, `Bolts_pin_Z*` (new), `Nut_hub_Z*` (new), `Cap_hub_Z*` (new) | 1 | stub axle in the drum with bearing (Brembo 14.E312.60) | dimensions | nut torque |
| `Spring_rear_*` | 1 | Ø 104, wire 12.2 (KYB RA5380, other engine) | height 0.225–0.435 under the floor | spring for D4F |
| `Cup_spring_rear_*`, `Upper_seat_spring_rear_*`, `Bump_stop_rear_*` (new) | 1 | – | shape, position | – |
| `Damper_rear_*`, `Damper_rod_rear_*` | 2 | MCV II damper, length 365 (KYB 343418), piston rod 11 | inclination, upper point | travel |
| `Bracket_damper_*` | 1 | eye at bottom | position | – |
| `Bolt_damper_lower_*`, `Nut_damper_upper_*` (new) | 2 | eye at bottom / stud at top | spanner size | – |

## Parts – Brakes

| Part | Level | Source / verified | Estimate | Unknown |
| --- | --- | --- | --- | --- |
| `Brake_disc_R*` | 3 | 258 × 22, height 44, 2 holes 8.5, face = ET40 | 30 vanes | thickness on the car (vernier) |
| `Screws_disc_R*` (new) | 1 | 2 holes 8.5 | screw size | – |
| `Caliper_R*` | 2 | ATE floating, piston 48 (Brembo F 68 130/131) | shape, angle 160° | – |
| `Guide_pins_caliper_R*` (renamed) | 1 | existence + bolt replacement (renaultbook) | dimension, spanner | – |
| `Bleed_bolt_caliper_R*` (new), `Bracket_caliper_R*` | 2 | caliper kit (renaultbook) | position | – |
| `Bolts_bracket_caliper_R*` (new) | 1 | – | dimension | torque |
| `Brake_pad_inner/outer_R*` | 2 | 140 × 18 (Brembo P 68 059, up to 04/2015) | – | 155 × 17 from 05/2015 – year of manufacture |
| `Cover_disc_R*` | 1 | existence (renaultbook) | shape | – |
| `Brake_hose_R*` | 2 | 476 mm, F10 × 1 / M10 × 1 (Brembo T 68 091) | routing; model 402 mm | – |
| `Bracket_hose_front_R*` (new), `Clamp_hose_strut_R*` | 1 | hoses held on the strut | – | – |
| `Sensor_ABS_R*`, `Bolt_sensor_ABS_R*` | 1 | sensor in the knuckle facing the pulse ring (renaultbook) | angle 60°, radius 52 | – |
| `Cable_sensor_ABS_R*` | 1 | cable in brackets, connector behind the wheel arch liner | routing via the hose bracket on the strut | – |
| `Connector_sensor_ABS_*` (new, 4) | 2 | position behind the wheel arch liner (renaultbook) | exact location | – |
| `Brake_drum_Z*` | 3 | 228.6 / 261 / height 89, with bearing and ABS ring | ribs | 228 vs 203 on the car |
| `Shield_brake_Z*` | 1 | – | Ø 266 | – |
| `Brake_wheel_cylinder_Z*` | 2 | Ø 19 (K52) | position | – |
| `Bolts_wheel_cylinder_Z*`, `Bleed_bolt_wheel_cylinder_Z*` (new) | 1/2 | – | dimension | – |
| `Brake_shoe_front/rear_Z*` | 2 | 228 × 42 | – | – |
| `Lever_handbrake_Z*`, `Spacer_adjuster_Z*`, `Spring_brake_shoe_*`, `Support_brake_shoe_Z*`, `Hold_down_spring_*`, `End_cable_Z*` | 1 | composition (renaultbook) | dimensions rescaled to 9" | – |
| `Sensor_ABS_Z*`, `Cable_sensor_ABS_Z*` | 1 | sensor in the backing plate, ring in the drum | routing on the outside of the arm | – |
| `Brake_hose_Z*` | 2 | 330 mm (Brembo T 68 060) | routing; model 341 mm | – |
| `Bracket_hose_rear_*` (new), `Brake_piping_arm_Z*` | 1/2 | pipe clipped on the arm | position | – |
| `Brake_booster` | 2 | centre (−0.45, 0.36, 0.72), Ø 230 (interface) | length | – |
| `Check_valve_booster` (new) | 2 | valve in the booster (renaultbook) | – | – |
| `Brake_master_cylinder` | 2 | Ø 22.2, stroke 36 | length | – |
| `Nut_master_cylinder` (new) | 1 | – | M8 | – |
| `Reservoir_brake_fluid`, `Cap_*`, `Connector_level_*` (new) | 1 | – | shape, shifted to Y 0.385 because of the vacuum hose | – |
| `ABS_unit`, `Connector_ABS_unit`, `Bracket_ABS_unit` (new) | 1 | torques 8/21/14 Nm, 6 ports | **position without a source** | position – photo |
| `Brake_piping_*` (6) | 1 | diagonal circuits, Ø 4.75 | routings | – |
| `Equaliser_handbrake`, `Adjuster_nut_handbrake` (new) | 1/2 | adjuster nut at the lever under the console (renaultbook) | position | – |
| `Cable_handbrake_L/R` | 1 | cables from the lever to the levers in the drums | routing | – |
| `Cable_handbrake_primarni` | – | **removed**: the MCV II has no equaliser under the floor, the cables run straight from the lever (renaultbook) | – | – |

The brake force regulator (compensator) mentioned in the renaultbook overview is not modelled – with ABS/EBD it is probably absent; verify.

## Moved interface points

| Point | Old (L2) | New (L3) | Reason / source |
| --- | --- | --- | --- |
| Start of handbrake cables | primary cable from (−1.30, 0, 0.30) to the equaliser under the floor | equaliser under the lever (−1.56, 0, 0.432) | renaultbook: adjuster nut at the lever under the console; lever from Body (−1.52, 0, 0.48) |
| ABS unit | (−0.30, 0.56, 0.56) | (−0.28, 0.51, 0.566) on the left longitudinal member | old position clashed with the inner wing; new one still an estimate |
| Upper end of rear spring | Z 0.575 | Z 0.435 + seat 0.445 | the underside of the raised floor is at Z 0.445 (interface) |
| Upper rear damper mounting | (RX−0.06, ±0.56, 0.74) | (RX−0.075, ±0.60, 0.70) | length 365 (KYB 343418) + travel; needs a tower in the body |
| Rear hose bracket on the body | – | (−2.30, ±0.52, 0.425) | estimate under the floor ahead of the wheel arch |
| Rear beam | X −2.634 (wheel axis) | X −2.505 | trailing arms, beam ahead of the wheel axis (estimate) |
| Front hose – bracket on the strut | (strut, Z 0.505) | hole in bracket `Bracket_hose_on_strut` (−0.035, ±0.602, 0.540) | FrontAxle L3 |
| Wheel centres, booster, hub faces (|y| 0.7865 / 0.778) | – | unchanged | INTERFACES.md |

## Remaining collisions (not mine)

- `Flange_hub_R*` (FrontAxle) overlaps the disc hat: the wheel seats on the outer face of the hat at |y| 0.7865
  (ET40), so the hub flange face should be inboard by the hat thickness (~6 mm), ~0.7805. Wheel bolts and disc
  screws pass through the flange intentionally (threads in the flange).
- `Filler_pipe_petrol` (Powertrain) passes through the right rear spring, damper and tyre.
- `LPG_line`, `LPG_harness_multivalve` (Powertrain/LPG) pass through the rear beam – they must go over or around it.
- Handbrake cables pass through `Tunnel`, `Floor_rear` and `Centre_console` – they need grommets in the body.
- `Sensor_ABS_R*` is intentionally inserted into the hole in `Steering_knuckle_R*`.
