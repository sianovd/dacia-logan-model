# L3 GearboxExhaust – clutch, gearbox, driveshafts and exhaust (systems Clutch_Gearbox, Exhaust)

Script `scripts/GearboxExhaust_L3.py` → `parts/GearboxExhaust_L3.blend` (collections
`Clutch_Gearbox` and `Exhaust`), previews `renders/GearboxExhaust_L3*.png` (overall, `_underside`,
`_gearbox`, `_gearbox_from_behind`, `_clutch`, `_catalyst`, `_driveshaft`, `_rear_silencer`).
Reference `reference/L3_GearboxExhaust.csv`, measurements `measurements/L3_GearboxExhaust/`
(`SUMMARY.md`, `comparison.csv`), collision check `measurements/L3_GearboxExhaust/collisions.py`
with the result in `collisions.txt`. Status as of 2026-12-13.

**Main sources:** renaultbook.ru (Logan 2 – exhaust, D4F manifold, JH gearbox, clutch, driveshafts),
parts catalogues (AS 30226 / OE 200288788R catalytic converter 790 mm; Walker 24549 / OE 200104223R
rear section 1400 mm; Linex 10.44.04 / OE 349017122R gear shift cables 1004/941 mm; clutch cable
OE 8200215961 1133 mm; LuK 618 3086 34, Blue Print ADR163024 – clutch plate 180 mm, 26 splines).
The links are in the `source` tag of each part.

**Levels:** L3 only where the repair detail is modelled and at the same time a key dimension or
position has a source: `Exhaust_manifold`, `Exhaust_clamp_front`, `Exhaust_clamp_rear`. L2 = dimension or
position from a source, but detail or shape estimated. Everything else is L1: the repair detail
(screws, plugs, boots, clamps, hangers) is modelled, but shape and position are estimates.

## Counts

| System | before (L2) | after (L3) | levels after |
| --- | --- | --- | --- |
| Clutch_Gearbox | 16 (L1 15, L2 1) | 35 | L1 31, L2 4 |
| Exhaust | 13 (L1 12, L2 1) | 23 | L1 11, L2 9, L3 3 |

Measurement: 14 dimensions with a reference, 14 OK, mean deviation 0.8 %. The model is built from
the same numbers, so "OK" means agreement with the source or the interface, not independent verification.

Checks in the script (printout `PV ...`): catalytic converter section along the routing 790 mm (source 790), rear section
from the clamp to the end of the tailpipe 1400 mm (source 1400), clutch cable 932 mm (source 1133), gear shift cables
1274 mm (source 1004/941), lowest point of the package Z 0.167 m (ground clearance of the car 0.155 m).

## Clutch_Gearbox

**Gearbox_JH3** – L1. Type JH3 verified: the catalogue for the D4F 732 gives the criterion JH3, renaultbook
lists JH1/JH3/JR5 for the Logan 2. The casing shape (envelope of the input and secondary shafts, differential
housing, ribs) is estimated from photos of the part, no dimensions derived from the photos. Unknown: the actual outline of the casing and the position of the speed sensor (see collisions).

**Housing_clutch** – L1. Bellhousing at the flywheel, 6 lugs for bolts. Diameter estimated (from the 180 mm plate
and pressure plate), front upper corner chamfered because of the TDC sensor (Engine_control), open at the bottom
for the lower flywheel cover (Engine).

**Gearbox_cover_5_gear** – L1. 5th gear cover at the left end (renaultbook part 67). Shape estimated.

**Differential** – L1. Internal part; axis position = interface point (0.04; 0.30; 0.30), OK by measurement.
Size estimated.

**Gearbox_drain_bolt** – L1. Drain plug with magnet, 8 mm square drive (Mot. 1018),
25 Nm (renaultbook). Position on the rear face of the differential housing estimated.

**Gearbox_filler_bolt** – L1. Filler/level plug (renaultbook part 61), position estimated.

**Gearbox_switch_reversing** – L1. Reversing light switch (part 65) with connector, position estimated.

**Gearbox_label** – L1. Label with gearbox type and index, position estimated.

**Gearbox_studs_mount** – L1. Studs of the left mounting on the gearbox cover; the mounting itself
belongs to the Engine package. Position estimated.

**Breather_gearbox** – L2. Breather (part 64). Rerouted behind the ignition coil and leads
1 and 4 (comment from IgnitionElectrics); runs up behind the head, not through the coil.

**Friction_disc_clutch** – L2. Diameter 180 mm, 26 splines (LuK/Blue Print/Borg & Beck), measured OK.
Thickness estimated.

**Pressure_plate, Clutch_release_bearing, Clutch_guide_tube** – L1. Shape and dimensions estimated
from the friction disc.

**Release_fork_clutch** – L1. Vertical fork shaft with lever on top, eye for the cable. Position estimated
(cable clutch, renaultbook).

**Clutch_bracket_cable** – L1. Cable outer bracket on the housing, position estimated.

**Cable_clutch** – L1. Cable from the fork lever to the grommet in the bulkhead (interface −0.58; 0.45;
0.62). Length in the model 932 mm, catalogue 1133 mm (the catalogue mainly lists the Logan I) – routing is an estimate.
Adjusted to clear the rear-left brake pipe at the bulkhead. The bulkhead grommet is built by Body
(`Bulkhead_grommet_clutch`), I removed my own.

**Gearbox_levers_shift, Gearbox_bracket_cables_shift** – L1. Gear shift mechanism on the upper
rear face of the housing and the bracket for the cable ends. Position estimated (moved clear of the speed sensor).

**Cable_shift_1, Cable_shift_2** – L2. Two cables (OE 349017122R, 1004/941 mm). In the model
1274 mm – either the gear lever sits further back than for the catalogue part, or the routing goes elsewhere. Rerouted
below/beside the steering (comment from FrontAxle): clears the steering universal joint and intermediate shaft and the
power steering hoses.

**Driveshafts (left, right)** – L1, each: inner joint, inner boot, shaft, outer boot,
outer joint, nut. Inner joints at the interface points (left Y 0.40, right Y 0.20), outer ones at the
hubs (0; ±0.7465; 0.311), nuts OK by measurement. Left: tripod in the side gear, boot flange with
3 bolts 21 Nm (`Flange_boot_seal_left`). Right: splined into the differential, replace the seal at
every removal (`Seal_differential_right`). Slacken the nut only with the car on its wheels. Unknown:
catalogue lengths (left 662 mm, right 765 or 910 mm) do not match the interface points exactly –
an open conflict, I did not move the interfaces.

## Exhaust

**Exhaust_manifold** – L3. Cast-iron 4-1 exhaust manifold on the rear side of the head, catalyst flange at the bottom.
Nuts 10 Nm and then 25 Nm in sequence, catalyst bolted directly below the manifold (renaultbook).
Shape of the branches estimated.

**Exhaust_nut_manifold** – L2 (tightening torques from the source, number and layout estimated).

**Heat_shield_manifold** – L2. Shield on bolts (renaultbook), height and shape estimated; lowered so that it does
not clash with the heater hose (EngineCooling).

**Exhaust_bung_lambda_upper** – L2, **Exhaust_bung_lambda_lower** – L1. M18×1.5 bosses on
the axes of the sensors built by Engine_control; position OK by measurement. Lower (diagnostic) sensor after
the catalyst – position from Engine_control only (estimate).

**Flange_catalyst, Exhaust_sealing_ring_catalyst** – L2. Oval flange with 3 bolts
and a sealing ring (renaultbook, D4F parts list). Dimensions estimated.

**Catalyst** – L2. 790 mm catalyst section (AS 30226, OE 200288788R, confirmed for the MCV II
1.2 LPG; AS 30808 is 800 mm). I treat EEC DA6007T at 990 mm as an outlier – the
790 vs 990 conflict is decided in favour of 790. Section length along the route exactly 790 mm. Catalyst body
(oval ~108 × 89 mm, length ~125 mm) estimated.

**Front_pipe** – L2. From the catalyst through the flexible joint to the clamp at the end of the 790 mm section. Runs
below the right driveshaft, between the subframe crossmember and the steering rack (Z ≈ 0.237) and above the anti-roll bar
(comment from FrontAxle).

**Exhaust_flexible_joint** – L1. Flexible bellows after the catalyst, position and length estimated.

**Exhaust_clamp_front, Exhaust_clamp_rear** – L3. The exhaust is one piece from the factory; for replacement it is
cut between marks P1/P2 (80 mm apart, Mot. 1199-01) and joined with a new clamp 25 Nm
(single-bolt) or 18 Nm (two-bolt). Positions agree with the section lengths of 790 and 1400 mm.

**Middle_pipe, Expansion_chamber** – L1. Middle silencer (expansion chamber) in the tunnel, position
X −1.03 to −1.40 estimated.

**Exhaust_heat_shield_tunnel** – L1. Sheet-metal shield above the middle silencer, estimated.

**Exhaust_rear_pipe** – L2. Rear section length 1400 mm (Walker 24549). The route leaves the tunnel
to the right behind the handbrake cable, beside the tank, under the rear axle (~2 cm) and under the LPG filler
line. Routing estimated.

**Rear_silencer** – L2. OE 200104223R (Logan II/MCV II, D4F). Centre X −3.30 on the right (brief),
measured OK. Size ~420 × 245 × 155 mm estimated.

**Tailpipe** – L1. End at X −3.645, i.e. 31 mm ahead of the rear end of the car (−3.676). Angle and length estimated.

**Hanger_1 … Hanger_5** – L1. Rubber hangers (renaultbook, tool Mot. 1857):
two in the tunnel, one ahead of the rear clamp, two on the rear silencer. Number and positions estimated.

## Remaining collisions (13, `measurements/L3_GearboxExhaust/collisions.txt`)

- **Outer joint × hub, bearing circlip (FrontAxle)** – natural intersection: the joint stub
  is inserted in the hub.
- **Bosses and flange/manifold × Lambda_upper, Lambda_lower (Engine_control)** – natural intersection:
  the sensor is screwed into the boss.
- **Gearbox_JH3, Flange_boot_seal_left × Sensor_speed, Connector_speed,
  Harness_to_speed (Engine_control)** – the sensor is inside the housing envelope. On the JH3 the speed
  sensor is inserted into the housing by the differential, so the sensor body being inside is fine; Engine_control
  should bring the connector and harness outside.
- **Cable_shift_1/2 × Tunnel (Body)** – the tunnel in L2 is a rough box; in reality the cables run
  under the tunnel to the gear lever. To be resolved by the BodyGlass package, or from a photo.

## Moved interface points

I did not move any interface point. Open conflicts:

- Catalogue driveshaft lengths (left 662 mm, right 765/910 mm) vs the distance between the
  differential and hub interface points. Points kept, the model holds the interface.
- The clutch cable and shift cables have a different length in the model than in the catalogue → the gear lever or
  bulkhead grommet position may be wrong (the points belong to Body/Interior).

## What a photo of the car will settle

1. Catalyst: size and shape of the body, whether it sits right below the manifold or lower.
2. Exhaust routing: above or below the anti-roll bar and steering rack, above or below the rear axle.
3. Position of the middle silencer (expansion chamber) and number of hangers.
4. Position of the drain and filler plugs on the gearbox housing.
5. Position of the gear lever relative to the shift cable lengths (1004/941 mm).
6. Actual outline of the JH3 housing and the 5th gear cover.
