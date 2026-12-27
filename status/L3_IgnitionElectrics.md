# Ignition and electrics – level L3 (IgnitionElectrics package)

Script `scripts/IgnitionElectrics_L3.py` → `parts/IgnitionElectrics_L3.blend` (collections `Ignition`,
`Electrics`), previews `renders/IgnitionElectrics_L3*.png`, dimensions `reference/L3_IgnitionElectrics.csv`,
measurements `measurements/L3_IgnitionElectrics/`. Status as of 2026-12-13.

| System | Parts L2 → L3 | L1 | L2 | L3 |
| --- | --- | --- | --- | --- |
| Ignition | 19 → 32 | 20 | 8 | 4 (spark plugs) |
| Electrics | 14 → 53 | 34 | 18 | 1 (battery) |

Measurements: 15 dimensions with a reference, 15 OK (battery 207 × 175 × 190, spark plug thread M12 × 26.5).

## Previews

| File | What it shows |
| --- | --- |
| `IgnitionElectrics_L3.png` | the whole package on its own |
| `IgnitionElectrics_L3_coil.png` | coil pack, towers, HT leads, bracket on the intake, spark plugs and boots |
| `IgnitionElectrics_L3_battery.png` | battery, hold-down foot, terminals, positive cover, fuse box |
| `IgnitionElectrics_L3_starter_alternator.png` | starter with terminals and bolts, alternator with B+ and connector |
| `IgnitionElectrics_L3_in_car*.png` | the same in the whole car (without body and filter housing) |

## Ignition

| Part | Level | Source | What is verified / what is estimated |
| --- | --- | --- | --- |
| `Ignition_coil` | L1 | OE 8200702693 = Valeo 245195, 4 outputs, 0.69 kg ([winparts](https://www.winparts.co.uk/engine-parts-accessories/ignition/ignition-coil/c612/ignition-coil-245195-valeo/p921166.html)); procedure ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-katushki-zazhiganiya-dvigatelya-d4f-1-2-l)): under the filter housing, connector (1), breather hose (2), bolts (3) | one block (two double coils), 4 towers on top, ribs; **dimension and head end estimated** (kept at the gearbox end from L2) |
| `Coil_bolt_1..3` | L2 | 3 × Torx T30 ([oscaro, Twingo D4F](https://tutoriels.oscaro.com/Guide/Changing+the+ignition+coil+and+harness+on+Renault+Twingo+1/4425?lang=fr)) | number and tool size from the sister engine, position estimated |
| `Coil_outlet_1..4`, `HT_boot_coil_1..4` | L1 | 4 outputs (winparts), lead order (oscaro) | in-line arrangement estimated |
| `Connector_coil` | L1 | connector (1) renaultbook; "vertical elongated" from the description of a replacement coil | pins and exact location estimated |
| `Spark_plug_1..4` | **L3** | NGK LZKAR7B (OE 8200662185, D4F 732/734): M12 × 1.25, thread 26.5 mm, 14 mm spanner, sealing washer ([winparts](https://www.winparts.co.uk/engine-parts-accessories/ignition/spark-plugs/c53/spark-plug-lzkar7b-ngk/p157054.html)); 14 mm spanner, 23 Nm, gap 0.65 ± 0.05 ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-svechey-zazhiganiya-dvigatel-d4f-1-2-l)) | turned shape: thread, washer, hexagon, insulator, terminal nut; seat height estimated |
| `Spark_plug_thread_1..4` | L2 | same source | separate object for measurement |
| `HT_boot_1..4` | L1 | fluorine grease 82 00 168 855, 2 mm bead (renaultbook) | long boot into the well with a sealing lip; length from the estimated well depth |
| `HT_lead_1..4` | L1 | order 1→cyl.1, 2→cyl.2, 3→cyl.4, 4→cyl.3 (oscaro); the leads are clipped on the intake manifold ([renaultbook, intake](https://www.renaultbook.ru/en/Logan/2/power/exhaust/vpusknoy-kollektor)); lengths of the Beru ZEF1604 set (OE 8200713680) 540/490/490/492 mm ([winparts](https://www.winparts.co.uk/engine-parts-accessories/ignition/ignition-leads/c1180/ignition-cable-kit-zef1604-beru/p269769.html)) | routing: tower → forward into the bracket on the intake → along it → back into the well; lead 4 goes round the oil filler neck |
| `Bracket_HT_lead` + 2 feet | L2 / L1 | renaultbook (HT leads and dipstick unclip from the intake manifold) | moved from the cover to above the intake manifold; shape estimated |

**Spark plug well depth:** from the top face of the cover (Z 0.74) to the plug seat (Z 0.625) **~115 mm, estimate**. So the
plug spanner is a 14 mm one with a rubber insert and an extension of at least ~150 mm.

**HT lead lengths – a contradiction a photo will settle:**
- A model with the coil at the gearbox end of the head gives 296 / 347 / 392 / 504 mm (cylinder 1 / 2 / 3 / 4).
- The Beru ZEF1604 set with the same OE number has 540 / 490 / 490 / 492 mm, i.e. almost equal lengths. That would fit a coil in the middle or further from the head rather than at its end.
- The Manomano listing for OE 8200486877 / 8200713680 gives about 550 / 480 / 370 / 280 mm, which on the contrary fits a coil at the end of the head. The page could not be opened (HTTP 403), we only have the search result.
- Lemark gives 315 / 320 / 360 mm.

So the sources contradict each other. **We do not yet know** at which end of the head the coil sits, and I did not change the position.

**Cover over the coil:** on the Twingo D4F the coil is under a plastic cover on a hook (oscaro). On the Logan II it is covered by
the air filter housing; I neither found nor modelled a separate cover.

## Electrics

| Part | Level | Source | What is verified / what is estimated |
| --- | --- | --- | --- |
| `Battery` | **L3** | L1 50 Ah / 420 A, 207 × 175 × 190 (Dacia OE, [PDF only via search engine](https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf)); on the left next to the fuses ([fuseandrelay](https://fuseandrelay.com/?p=2606)); hold-down foot 12 Nm, terminals 8 Nm, plates 6 Nm ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/akkumulyatornaya-batareya-sistema-zaryadki)) | shape with lid and handle; orientation of the longer side and side of the poles estimated |
| `Battery_bracket`, `Battery_foot`, `Battery_bolt_feet` | L1 | hold-down foot (5), bolt (4) 12 Nm (renaultbook) | shape and position of the foot estimated (spanner estimated 10 mm) |
| `Terminal_plus`, `Terminal_minus` (+ nuts), `Cover_terminal_plus` | L2 / L1 | renaultbook (positive cover, 8 Nm, plates 6 Nm) | dimensions estimated |
| `Cable_battery_minus`, `Ground_point_ML` | L2 | ML "battery mass", MAS "left front side member" ([renaultbook, grounds](https://www.renaultbook.ru/en/Logan/2/electrics/device/perechen-soedineniy-s-massoy)); studs on the left longitudinal member ([renaultbook, body](https://www.renaultbook.ru/en/Logan/2/electrics/device/kuzovnye-tochki-massy)) | exact stud location estimated |
| `Ground_strap_engine` + eye, `Ground_point_MHD` | L2 / L1 | MHD "engine electrical ground, left front side member" (renaultbook) | point moved to the inner side of the member below the battery; end on the engine (bellhousing bolt) estimated |
| `Ground_strap_gearbox` | L1 | renaultbook lists NBA/NBB gearbox grounds only for the automated manual | existence on the manual JH3 not verified |
| `Fusebox_engine` + `_cover` | L2 | on the left next to the battery under a plastic cover (fuseandrelay) | internal layout estimated |
| `Socket_relay_Er1..Er5`, `Socket_fuse_Ef8..Ef13`, `Fuse_maxi_Ef1..Ef7, Ef12` | L1 | ratings and functions: fuseandrelay (Er3 20 A pump, Er5 35 A engine management, Ef11 25 A, Ef12 40 A, Ef13 15 A) | **positions inside the box estimated**; the Er3/Er5/Ef11/Ef13 sockets lie below the relays and fuses of the Engine_control package |
| `Cable_plus_fusebox` | L1 | estimate | — |
| `Fusebox_cabin` | L1 | F1–F39 (fuseandrelay) | location estimated |
| `Starter`, `Starter_solenoid` | L2 / L1 | access from above after removing the filter, dowel in the block ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-startera-dvigatel-d4f-1-2-l)) | size estimated |
| `Starter_terminal_plus` (8 Nm), `Starter_terminal_excitation` (5 Nm) | L2 | renaultbook | spanners estimated 13 / 8 mm |
| `Starter_bolt_1..3` | L1 | 44 Nm (renaultbook) | number and location estimated |
| `Cable_starter`, `Cable_excitation_starter` | L2 / L1 | renaultbook (terminal (11) is also disconnected when removing the intake) | routing estimated |
| `Alternator`, `Alternator_pulley` | L2 / L1 | access from below through the right wheel arch, bolts 25 Nm, B+ 21 Nm ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-generatora-dvigatel-d4f-1-2-l)) → bottom right by the belt | shortened to 115 mm because of the dipstick tube; size estimated |
| `Alternator_terminal_B`, `Alternator_connector`, `Alternator_bolt_1..2` | L2 | renaultbook | positions estimated |
| `Cable_alternator` | L1 | estimate | — |

## Moved interface points

| Point | Old (L2) | New (L3) | Why / source | Who it concerns |
| --- | --- | --- | --- | --- |
| `Connector_coil` (end of branch `Harness_to_coil`) | centre (0.25, 0.12, 0.73) | centre (0.258, 0.1235, 0.718), top face 0.733 | the connector stands vertically on the coil next to the towers (estimate) | Engine_control: `Harness_to_coil` now runs through towers 3 and 4 and HT leads 3 and 4; it should come in from the side from +Y, e.g. via (0.26, 0.16, 0.74) |
| `Ground_point_MHD` | (0.485, 0.60, 0.45) – off the longitudinal member | (0.45, 0.466, 0.455) on the inner side of `Side_member_front_L` | renaultbook: MHD on the left front longitudinal member | — |
| new `Ground_point_ML` | — | (0.52, 0.5635, 0.47) on the outer side of the member | renaultbook: ML/MAS | — |
| `Bracket_HT_lead` | on the cover (0.22, −0.09, 0.75) | above the intake manifold X 0.335, Y −0.192…0.098, Z 0.745 | renaultbook: HT leads unclip from the intake manifold | FuelLPG (intake manifold) |
| `Alternator` | centre Y −0.19, length 130 mm | centre Y −0.1975, length 115 mm | in L2 it reached into the oil dipstick tube | EngineCooling (belt unchanged) |

## Collisions with parts of other packages (to be fixed elsewhere)

- `Breather_gearbox` (GearboxExhaust) passes through the coil pack and HT leads 1 and 4. According to renaultbook it leads to the filter housing, the routing is an estimate, it should go clear of the coil.
- `Breather_crankcase` (EngineCooling) lies across HT lead 1. This matches the source: hose (2) is pushed aside when replacing the coil. A photo will decide.
- `Harness_to_coil` (Engine_control): see the table above.
- `Headlamp_L` (InteriorLights) reaches from above into the front upper corner of the battery (by 4.5 cm).
  - The battery dimensions come from a source, so most likely the headlamp is too low or too far back.
  - The other possibility: the battery lies with its longer side transverse.
- Intentional intersections:
  - spark plugs and boots in the wells (`Cylinder_head`, `Rocker_cover` and `Spark_plug_well` are solid blocks; in EngineCooling the well should be a Ø ~30 mm hole ~115 mm deep);
  - alternator pulley on the belt;
  - starter bolt in the bellhousing flange;
  - MHD stud in the longitudinal member.

## What only a photo of the actual car will settle

1. At which end of the head the coil pack is and how the HT leads run (lengths from the sources contradict each other). Is the coil covered?
2. Layout of fuses and relays in the box: the moulding on the underside of the cover, where Er3 and Er5 are.
3. Battery label: 50 Ah 207 mm, or 60 Ah 242 mm. Side of the poles and which way round the battery is.
4. Where the engine ground strap is bolted on the engine and where on the longitudinal member. Does the manual gearbox have its own strap?
5. Brand and type of spark plugs in the car (LZKAR7B or others) and well depth.
