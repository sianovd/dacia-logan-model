# Dacia Logan MCV II – 3D model for learning and repair

A Blender model of a Dacia Logan MCV II (K52, 2014, Renault D4F 1.2 16V, factory petrol + LPG), split
into systems and about a thousand named parts, to show what is where in the car and how to get to it.

| With the body on | See-through, coloured by system |
| --- | --- |
| ![Dacia Logan MCV with an opaque body](renders/showcase_opaque.png) | ![Dacia Logan MCV with a see-through body](renders/showcase_see_through.png) |

The outside is still a rough shape made of flat panels; the detail is in the parts underneath.

**[Run the simulation in your browser](https://sianovd.github.io/dacia-logan-model/simulation/)** – start the engine, drive, slow time
down and look inside. Nothing to install; the page is in Czech and downloads about 8 MB.

- `dacia-logan.blend` – the assembled car. Open it in Blender (made with 5.x).
- Every object carries custom properties: `system`, `level` (how exact it is), `source` (where the
  dimension comes from), `note`, and for key parts `faults` (typical faults and checks). See Object
  Properties → Custom Properties.
- [STATUS.md](STATUS.md) – what is modelled, from which source and how well; details per package in `status/`.
- [INTERFACES.md](INTERFACES.md) – the fixed points between the packages.
- `reference/` – sourced dimensions; `measurements/` – the model measured against them.

**It is not a survey of a real car.** Many parts are estimates; check `level` and `source` before relying
on a measurement. Leave the LPG system to a certified workshop.

## Simulation

The source is in `simulation/`; it also runs from a local copy of `simulation/index.html`. Turn the key, press a pedal, steer or switch something on and watch what happens where. A button colours the parts by how well they are known. Details are in `STATUS.md`.

## Photos are not published

Level 4 corrects positions from photos of a real car. The photos, and the comparison images made from
them, are private, so links to `photos/`, `cameras/comparison/`, `cameras/verification/` and
`renders/Photos_L4_comparison.jpg` lead nowhere here, and `Photo_cameras.py compare` and `verify.py`
cannot run. The resulting camera positions (`cameras/*.json`) and the model are included.

## Build

```
blender -b --factory-startup --python scripts/EngineCooling_L3.py
blender -b --factory-startup --python scripts/assemble.py
blender -b dacia-logan.blend --python scripts/measure.py
blender -b dacia-logan.blend --python scripts/showcase.py
```

Everything in this repository is in English: part and file names, properties, comments and documents.

Coordinates: metres, X forward, Y left, Z up, origin on the ground under the front axle centre.

A sister project: [lada-2112-model](https://github.com/sianovd/lada-2112-model).
