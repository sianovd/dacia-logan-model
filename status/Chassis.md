# Chassis (front axle, rear axle, brakes, steering, wheels) – level L2

Script `scripts/Chassis_L2.py` → `parts/Chassis_L2.blend`, previews
`renders/Chassis_L2.png` (whole from front right from above), `renders/Chassis_L2_underside.png`
(from below), `renders/Chassis_L2_front_corner.png` (right front corner without the wheel) and `renders/Chassis_L2_rear_drum.png` (left rear drum without
drum and wheel, view from outside). The older `Chassis_L1` (`scripts/Chassis_L1.py`) stays for
comparison. State as of 2026-12-13.

References are in `reference/Chassis.csv` (23 rows = 46 measured dimensions, each with a URL or
a calculation from a URL). Measurements: `measurements/Chassis_L1/` (L1 against the same references) and
`measurements/Chassis_L2/`.

| System | parts L1 → L2 | parts with reference | at L2 | dimensions OK before → after | mean \|difference\| before → after |
| --- | --- | --- | --- | --- | --- |
| Wheels | 8 → 8 | 4 | 8 | 12/12 → 12/12 | 0.0 → 0.0 % |
| Front axle | 32 → 32 | 4 | 4 | 2/4 → 4/4 | 17.2 → 0.0 % |
| Rear axle | 17 → 23 | 4 | 4 | 0/4 → 4/4 | 30.6 → 0.0 % |
| Brakes | 42 → 64 | 12 | 12 | 12/24 → 24/24 | 9.2 → 0.0 % |
| Steering | 18 → 18 | 2 | 2 | 2/2 → 2/2 | 9.1 → 6.1 % |
| **Total** | 117 → 145 | 26 | 30 | 28/46 → 46/46 | 9,3 → 0,3 % |

The "after" match is largely because L2 is built to these numbers; it only says that
the model agrees with the catalogue. Nothing is measured on the real car. Level 2 applies only to parts whose
dimension a source confirmed; the position of most parts is an estimate based on the layout of the
Renault/Dacia platform (pseudo McPherson with a wishbone, at the rear a torsion H-beam axle).

**Each part has a `faults` property** (Object Properties → Custom Properties): typical
faults and how they show. **Right-side parts** (`…_PP`, `…_P`, `…_ZP`), the subframe and
the rear crossmember also have the opening "After an accident check …": what to inspect after a side impact (geometry, bent tie rod, arm, rotating lever,
strut, rims, rear arm).

Colours: each system has its own colour (`common.SYSTEMS`). In addition, **yellow-green** are the springs,
**black** the rubber, brake pads, linings and ABS sensor cables, **orange** the brake pipes,
**yellow** the handbrake cables, **dark blue** the power steering hoses, **blue** the small springs
in the drum, **light steel** the piston rods, bearings, lever and strut bar, **grey** the wheel discs,
**cream** the reservoirs.

## Established from sources

- **The car is a Logan MCV II estate**, not a saloon. The 2634 mm wheelbase is the same as on the saloon (Dacia handbook p. 6.8),
  so the chassis stays unchanged. I assume the axle, springs and brakes are the same as on the saloon; it is not verified.
- **Track of the Logan II 2014 (figure for the saloon): front 1493, rear 1476 mm**
  ([largus.fr, Logan II L52 1.2 16v 75, 2014](https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/12+16v+75ch-1106475.html)).
  The Dacia handbook gives 1497/1486 for both MCV and saloon; the model keeps 1493/1476 (difference up to 10 mm).
  Autoevolution gives 1496/1486 (year 2012) – weaker source, not used.
- **The power steering is hydraulic** ("Assistée hydraulique", ibid.), turning circle
  10.8 m. The model has a pump on the engine, a reservoir, 3 hoses and a rack with a hydraulic cylinder.
- **The car has no spare wheel.** The Logan II 2014 comes with a tyre repair kit as standard, the spare was
  an extra (largus.fr, ibid.); on LPG versions a toroidal tank takes the spare's place
  ([largus.fr 2020: "Le réservoir de GPL prend la place de la roue de secours"](https://www.largus.fr/actualite-automobile/prix-de-la-gamme-dacia-gpl-10218397.html)
  – the article is about later Dacia GPL, for this car it agrees with `INTERFACES.md`). So there is no
  spare wheel object. The car should have a kit (sealant + compressor), not a wheel.
- **Wheels 185/65 R15 88T on a 15×6 ET40 rim, 4×100, centre bore 60.1, bolts M12×1.5**
  ([tirewheelguide.com, Logan 2014](https://tirewheelguide.com/sizes/dacia/logan/2014/)),
  tightening torque 105 Nm (Brembo, note on the disc).
- **Front disc**: for LOGAN II 1.2 (55 kW) from 10/12 Brembo lists three options –
  vented **259 × 20.6** (height 41, min. 17.7), vented 258 × 22 (height 44, on MCV LPG
  "from 06/2016") and solid 259 × 12
  ([Brembo LOGAN II 1.2](https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1),
  [Brembo LOGAN MCV II 1.2 LPG](https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1)).
  For a car from 05/2014 the model has **259 × 20.6 vented**; Teves 140 × 18 pads "until 04/2015"
  match it. **Verify on the car by measuring the disc** (20.6 or 12 mm, vented or solid).
  The guessed 238 × 12 is the Logan I disc.
- **Rear drum 203 (inner) / 234 (outer) × 76, with bearing**
  ([Delphi BFR624, spareto](https://spareto.com/products/delphi-brake-drum/bfr624));
  shoes 203 × 38 (Bosch) with handbrake lever (Brembo). The rear wheel bearing is
  part of the drum and on the ABS version so is the sensor magnetic ring – when replacing, buy
  a drum "with ABS".
- **Front damper** Ø 45, length 350/503, piston rod 20, pin at the top
  ([TRW JGM1152T](https://spareto.com/products/trw-shock-absorber/jgm1152t));
  **rear** Ø 38, length 362/607, piston rod 11, pin at the top, eye at the bottom
  ([TRW JGT1340T](https://spareto.com/products/trw-shock-absorber/jgt1340t)).
  The rear spring on this axle is **separate** from the damper (largus: "ressorts hélicoïdaux"
  on the H-beam axle).
- **Inner tie rod (axial joint) 211 mm, M14×1.5**
  ([MOOG RE-AX-13417](https://spareto.com/products/moog-tie-rod-axle-joint/re-ax-13417));
  other brands give 193–211 depending on how they measure.
- Brake hoses: front 476 mm, rear 330 mm (Brembo, LOGAN II 1.2).
- Ground clearance 155 mm, kerb weight 1049 kg (largus.fr) – belongs to the whole car, not measured.

Not found: spring dimensions for Logan II 1.2 (catalogues listed only Logan I), rack length,
ABS unit position, handbrake cable lengths, geometry values (toe, camber,
caster) – these are in the workshop manual / TechInfo, which I did not find freely available.

## Wheels (8 objects)

| Part | Level | Based on | Deviation before → after | What is missing |
| --- | --- | --- | --- | --- |
| Tyre ×4 (`Tyre_FL` …) | L2 | 185/65 R15 88T (car size), centre = ½ track 1493/1476 (largus.fr) | cy, dz, dy 0 → 0 mm | tread, lettering; **profile now** (sidewall, shoulder) instead of a cylinder |
| Steel wheel ×4 (`Wheel_rim_FL` …) | L2 | 15×6 ET40, 4×100, DIA 60.1, M12×1.5 (tirewheelguide) | (seating face over disc/drum) | **rim with pressed centre now** (room for the caliper), 4 bolt holes, 6 vent windows (number and shape of windows estimate), valve and bolts missing |

## Front axle (32 objects)

| Part | Level | Based on | Deviation before → after | What is missing |
| --- | --- | --- | --- | --- |
| Damper (strut housing) ×2 | L2 | Ø 45, length 350–503 (TRW JGM1152T) | Ø +11 → 0 mm | strut length in the model 464 mm (in range); no strut caster |
| Piston rod ×2 | L2 | Ø 20 (TRW) | Ø +2 → 0 mm | bump stop, dust boot |
| Spring ×2 | L1 | estimate: Ø ~150, wire ~12 | — | **dimensions without a source**; helix now instead of a cylinder |
| Spring seat, top mount ×2 | L1 | estimate | — | top mount bearing, nut |
| Steering knuckle ×2 | L1 | estimate | — | **new shape**: bearing housing, strut clamp, joint eye, rotating lever rearwards; caliper lugs only indicated |
| Bearing, hub, flange ×2 | L1 | 4×100 (tirewheelguide) | — | bearing size 37×72×37 estimate |
| Lower arm ×2 | L1 | largus: wishbone | — | **wishbone plate now** instead of a rod; pressing, shape estimate |
| Arm bushings ×4, ball joint ×2 | L1 | estimate | — | — |
| **Subframe** (`Subframe`) | L1 | estimate | — | **frame now**: rear crossmember, 2 longitudinal members, 4 bolt towers; dimensions and mounting points without a source |
| Anti-roll bar, links ×2, bushes ×2 | L1 | estimate | — | bar diameter and route without a source; whether the 1.2 has a front anti-roll bar at all is not verified |

## Rear axle (23 objects)

| Part | Level | Based on | Deviation before → after | What is missing |
| --- | --- | --- | --- | --- |
| Damper + piston rod ×2 | L2 | Ø 38, piston rod 11, length 362–607, pin at top, eye at bottom (TRW JGT1340T) | Ø +6 → 0, piston rod +5 → 0 mm | eye–pin length in the model 492 mm (in range); longitudinal tilt of the damper unknown |
| Spring ×2 | L1 | largus: coil spring on the H-beam axle | — | **dimensions without a source** (Ø ~120 estimate); helix now, separate from the damper |
| Lower and upper spring seat ×2+2 | L1 | estimate | — | upper seat new |
| Torsion beam | L1 | largus | — | V profile and position estimate; moved to x −2.52 so as not to clash with the tank (x to −2.45) |
| Trailing arm, bushing, bracket ×2 | L1 | estimate | — | arm pressing |
| Arm flange, damper bracket ×2 (new) | L1 | estimate | — | — |
| Stub axle ×2 | L1 | Delphi: bearing in the drum | — | nut |

## Brakes (64 objects)

| Part | Level | Based on | Deviation before → after | What is missing |
| --- | --- | --- | --- | --- |
| Front disc ×2 | L2 | 259 × 20.6, height 41, min. 17.7, vented (Brembo 09.5802.21) | Ø −19 → 0, height −11 → 0 mm | **30 vanes now** between the friction rings; verify the variant on the car |
| Brake pads ×4 | L2 | 140 × 18, Teves, without wear indicator (Brembo P 68 059) | thickness −3 → 0 mm | — |
| Caliper, carrier ×2 | L1 | ATE, 1 piston 48 mm (Brembo F 68 146) | — | guide pins; position behind the axle estimate |
| Front hose ×2 | L1 | length 476 (Brembo T 68 091) | — | route estimate |
| Rear drum ×2 | L2 | 203/234 × 76 with bearing (Delphi BFR624) | height −16 → 0, Ø −4 → 0 mm | **new shape** (friction cylinder, face, bearing hub) |
| Brake shoes ×4 | L2 | 203 × 38 Bosch (Brembo S 68 525) | width +2 → 0 mm | **arcs at front and rear with a web now** (wheel cylinder at top, anchor at bottom) |
| Wheel cylinder, backplate ×2 | L1 | Brembo: piston 19.05 or 20.6 | — | which diameter is on the car is unknown |
| **Handbrake lever, strut with self-adjuster, 2 return and 2 hold-down springs, anchor, cable end** (all ×2, new) | L1 | Brembo: shoes with lever; layout usual for Bosch | — | dimensions estimate; exact self-adjuster type (toothed segment) not verified |
| Brake booster | L1 | `INTERFACES.md`: centre and Ø 230 | — | depth estimate |
| Master cylinder, reservoir | L1 | estimate | — | length; Brembo C 68 036 gives Ø 15.87 (unclear, not used) |
| **ABS unit** | L1 | estimate | — | **position without a source** (left, under the master cylinder) – verify by looking into the engine bay |
| ABS sensors ×4 + cables ×4 (cables new) | L1 | Delphi: ABS ring in the drum | — | exact sensor positions |
| Pipes: master cylinder→ABS ×2, ABS→wheels ×4, along the arms ×2 (new) | L1 | diagonal split (usual) | — | routes estimate |
| Rear hose ×2 | L1 | length 330 (Brembo T 68 060) | — | route estimate |
| Primary cable, equaliser, 2 handbrake cables | L1 | estimate | — | cable lengths without a source; lever (Body) not placed – cable start (−1.30; 0; 0.30) estimate |

### How the handbrake in the drum works (preview `Chassis_L2_rear_drum.png`)

The cable pulls the lower eye of the lever on the rear shoe. The lever turns, pushes the front
shoe through the strut and itself pushes the rear shoe against the drum. The strut also carries the self-adjuster, which
takes up the shoes as the linings wear. What seizes most often: the cable in its sheath (at the arm and
in the backplate), the lever pin, the self-adjuster; then cracked return springs and greasy linings from
a leaking wheel cylinder. Quick test: number of lever clicks before the car holds on a hill.

## Steering (18 objects)

| Part | Level | Based on | Deviation before → after | What is missing |
| --- | --- | --- | --- | --- |
| Tie rod (axial joint) ×2 | L2 | 211 mm, M14×1.5 (MOOG RE-AX-13417) | −19 → +13 mm (the envelope also measures the ball joint) | — |
| Tie rod end ×2 | L1 | estimate | — | tie rod end length |
| Rack with hydraulic cylinder | L1 | largus: hydraulic power steering | — | housing length, travel, ratio |
| Pinion with valve, clamps ×2, bellows ×2 | L1 | estimate | — | — |
| Intermediate shaft, lower and upper joint | L1 | estimate; upper end at the bulkhead (−0.58; 0.32; 0.53) | — | bulkhead grommet (Body) |
| Power steering pump | L1 | `INTERFACES.md` (0.30; −0.30; 0.55) | — | with a pulley now; belt drive belongs to Powertrain |
| Reservoir, suction, pressure, return hose | L1 | estimate | — | reservoir position and hose routes without a source; cooling loop not verified |

## Without reference

Parts without a row in `reference/Chassis.csv` (dimension and position estimate):

- springs front and rear (diameter, wire, length);
- subframe, lower arm, steering knuckle, bearing, anti-roll bar (diameter and even existence on the 1.2);
- rear crossmember, arms, bushings, mounting positions;
- brake booster (depth only; diameter is from the interface), master cylinder, reservoir, **ABS unit
  (position)**, ABS sensors;
- rack (length, ratio), tie rod ends, intermediate shaft, pump, power steering reservoir and hoses
  ;
- handbrake cables, mechanism in the drum (lever and strut dimensions);
- brake hoses: lengths known (476, 330), but the model measures the envelope, not the length.

## Interfaces and clashes (against `L0_rough`, other groups have no L1/L2 yet)

- **Exhaust × subframe**: the L0 exhaust route runs under the engine at height z ≈ 0.18 through the rear
  crossmember of the subframe (x −0.29…−0.20, z 0.165–0.215). Powertrain must route the exhaust above
  the crossmember (z > 0.22) or agree on the frame position.
- **Petrol tank**: `INTERFACES.md` x −2.45…−1.70, the L0 block has only −2.28…−1.83. The rear axle
  beam ends at x −2.46; the right rear brake pipe runs across under the tank at
  x −2.42, z 0.195 (the L0 tank starts at z 0.21). Handbrake cables run outside the tank (|y| > 0.43).
- **Power steering pump** lies inside the L0 engine block – that follows from the interface (point on the engine).
- **Power steering hoses** run behind the engine and gearbox (x < 0.07) above the driveshafts (z ≥ 0.36).
- **Intermediate shaft** ends at the bulkhead at (−0.58; 0.32; 0.53), below the booster (lower edge
  z 0.605). Column and steering wheel = Body.
- **Handbrake lever** (Body/Interior) is not there yet; the primary cable starts at (−1.30; 0; 0.30).
- Wheel centres, tracks, booster and pump positions are per `INTERFACES.md`, unchanged.

## To be finished in L3

1. Measure on the car: front disc thickness and type (20.6 vented / 12 solid / 22), rear wheel cylinder
   piston diameter (label), position of the ABS unit and power steering reservoir.
2. Geometry: measurement report (toe, camber, caster right vs. left).
3. Front and rear springs from a catalogue with dimensions (OE 54010…/55020… for L52).
4. Shape of pressings: lower arm, steering knuckle, subframe, rear axle; strut caster.
5. Caliper with guide pins, wheel bolts, valve, hub nuts; self-adjuster in detail.

## Sources

| Source | What was taken from it | Verified |
| --- | --- | --- |
| [largus.fr – Logan II L52 1.2 16v 75, 2014](https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/12+16v+75ch-1106475.html) | track 1493/1476, hydraulic power steering, turning circle 10.8 m, axle type, kit instead of spare, ground clearance 155 | 2026-12-13 |
| [largus.fr – gamme Dacia GPL](https://www.largus.fr/actualite-automobile/prix-de-la-gamme-dacia-gpl-10218397.html) | LPG tank instead of spare wheel (article 2020) | 2026-12-13 |
| [tirewheelguide.com – Logan 2014](https://tirewheelguide.com/sizes/dacia/logan/2014/) | 185/65R15 88T on 15×6 ET40, 4×100, DIA 60.1, M12×1.5 | 2026-12-13 |
| [Brembo – LOGAN II 1.2 (55 kW)](https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1) | discs 259×20.6 / 258×22 / 259×12, shoes 203, hoses 476/330, caliper ATE 48 | 2026-12-13 |
| [Brembo – LOGAN II 1.2 (54 kW)](https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000114211-1) | shoes 203 × 38 Bosch with lever, wheel cylinders 19.05/20.6 | 2026-12-13 |
| [Brembo – LOGAN MCV II 1.2 LPG](https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1) | pads 140 × 18 until 04/2015, 258 × 22 from 06/2016 | 2026-12-13 |
| [spareto – Delphi BFR624](https://spareto.com/products/delphi-brake-drum/bfr624) | drum 203/234 × 76 with bearing | 2026-12-13 |
| [spareto – TRW JGM1152T](https://spareto.com/products/trw-shock-absorber/jgm1152t) | front damper Ø 45, 350/503, piston rod 20 | 2026-12-13 |
| [spareto – TRW JGT1340T](https://spareto.com/products/trw-shock-absorber/jgt1340t) | rear damper Ø 38, 362/607, piston rod 11, pin/eye | 2026-12-13 |
| [spareto – MOOG RE-AX-13417](https://spareto.com/products/moog-tie-rod-axle-joint/re-ax-13417) | axial joint 211 mm, M14×1.5, Logan from 2012 (page does not state the engine) | 2026-12-13 |
| [Lada 2112 – status/Chassis.md](https://github.com/sianovd/lada-2112-model/blob/main/stav/Chassis.md) | procedure and script layout | 2026-12-13 |
