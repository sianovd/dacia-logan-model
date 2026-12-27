# Dacia Logan MCV II – 3D model for learning and repair

A Blender model of a Dacia Logan MCV II (K52, 2014, Renault D4F 1.2 16V, factory petrol + LPG), split
into systems and about a thousand named parts, to show what is where in the car and how to get to it.

![Assembled model](renders/sestava.png)

- `dacia-logan.blend` – the assembled car. Open it in Blender (made with 5.x).
- Every object carries custom properties: `system`, `level` (how exact it is), `source` (where the
  dimension comes from), `note`, and for key parts `poruchy` (typical faults and checks). See Object
  Properties → Custom Properties. These texts and the documents are in Czech.
- [STAV.md](STAV.md) – what is modelled, from which source and how well; details per package in `stav/`.
- [ROZHRANI.md](ROZHRANI.md) – the fixed points between the packages.
- `reference/` – sourced dimensions; `mereni/` – the model measured against them.

**It is not a survey of a real car.** Many parts are estimates; check `level` and `source` before relying
on a measurement. Leave the LPG system to a certified workshop.

## Photos are not published

Level 4 corrects positions from photos of a real car. The photos, and the comparison images made from
them, are private, so links to `photos/`, `kamery/porovnani/`, `kamery/overeni/` and
`renders/Fotky_L4_porovnani.jpg` lead nowhere here, and `Kamery_fotky.py compare` and `overeni.py`
cannot run. The resulting camera positions (`kamery/*.json`) and the model are included.

## Build

```
blender -b --factory-startup --python scripts/MotorChlazeni_L3.py
blender -b --factory-startup --python scripts/assemble.py
blender -b dacia-logan.blend --python scripts/measure.py
```

Coordinates: metres, X forward, Y left, Z up, origin on the ground under the front axle centre.

A sister project: [lada-2112-model](https://github.com/sianovd/lada-2112-model).
