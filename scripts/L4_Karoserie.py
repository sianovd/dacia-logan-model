"""L4 Karoserie, Osvetleni, Skla, Kola, Zadni_naprava, Interier: kontrola proti fotkam auta (2026-12-20).

Spousti Fotky_L4.apply() po ostatnich upravach. Hleda objekty podle jmena, chybejici preskoci.
Vysledky a duvody: stav/L4_Karoserie.md. Kamery venkovnich fotek 00, 04, 05, 07 jsou spocitane
`overeni.py pose` z bodu karoserie (stredy puklic, vrcholy pneu, kliky dveri, zrcatko), chyba 10-30 px.
Body z fotek: kamery/overeni/Karoserie/plane.py (prusecik paprsku s rovinou) a `overeni.py tri`.

Karoserie kolem motoroveho prostoru (veze, blatniky, celo, torpedo) se nemeni: je to reference kamer.

1. Pricne stresni tyce: predni o 41 cm dozadu, zadni o 15 cm dozadu, delka 1,06 -> 1,30 m (fotky 00, 04, 06).
2. Puklice o 8 % vetsi (prumer 0,368 -> 0,40 m; pomer k pneu z fotky 04).
3. Dvirka nadrze a miska hrdla: stred z (-2.95, 0.78) na (-2.68, 0.975), dvirka 0,22 x 0,185 m (fotky 00, 07).
4. Tazne zarizeni: koule na (-3.89, 0, 0.51) (triangulace z fotek 05 a 07), krk prestaveny.
"""
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

DATE = "2026-12-20"
PH = {
    0: "IMG_20261220_121035348_HDR.jpg", 1: "IMG_20261220_121042454_HDR.jpg", 4: "IMG_20261220_121101195_HDR.jpg",
    5: "IMG_20261220_121108573_HDR.jpg", 6: "IMG_20261220_121115698_HDR.jpg", 7: "IMG_20261220_121122065.jpg",
    32: "IMG_20261220_121328688.jpg", 33: "IMG_20261220_121331008_HDR.jpg", 35: "IMG_20261220_121336570_HDR.jpg",
    37: "IMG_20261220_121351646_HDR.jpg", 38: "IMG_20261220_121402369_HDR.jpg", 39: "IMG_20261220_121408789_HDR.jpg",
}


def src(*ids):
    return "fotka " + ", ".join(f"photos/{PH[i]}" for i in ids) + f" ({DATE})"


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def mark(o, source, what):
    o["level"] = 4
    o["source"] = source
    o["foto_L4"] = what


def transform(o, M):
    o.matrix_world = M @ o.matrix_world


def scale_about(center, sx, sy, sz):
    C = Matrix.Translation(Vector(center))
    S = Matrix.Diagonal((sx, sy, sz, 1.0))
    return C @ S @ C.inverted()


# ------------------------------------------------------------------ 1. roof cross bars
BAR_X = {1: -1.96, 2: -2.60}   # tower centres: fotka 04 (y=+0.52) -1.94 / -2.62, fotka 00 (y=-0.52) -1.99 / -2.57
BAR_LEN = 1.30                  # fotka 06: bar 745 px vs towers on the rails 595 px apart (rails 1.04 m)


def roof_bars():
    s = src(0, 4, 6)
    for i, x in BAR_X.items():
        bar = bpy.data.objects.get(f"Pricna_tyc_{i}")
        if not bar:
            continue
        lo, hi = bbox(bar)
        cx = (lo.x + hi.x) / 2
        dx = x - cx
        T = Matrix.Translation((dx, 0, 0))
        k = BAR_LEN / (hi.y - lo.y)
        transform(bar, T @ scale_about((cx, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2), 1.0, k, 1.0))
        mark(bar, s, f"pricna tyc posunuta o {dx * 100:+.0f} cm v X (stred x {x:.2f}), delka {hi.y - lo.y:.2f} -> "
                     f"{BAR_LEN:.2f} m; patky na lištach triangulovane z fotek 00 a 04 (+-5 cm)")
        for side in ("L", "P"):
            f = bpy.data.objects.get(f"Pricna_tyc_{i}_patka_{side}")
            if f:
                transform(f, T)
                mark(f, s, f"patka pricne tyce posunuta o {dx * 100:+.0f} cm v X spolu s tyci")


# ------------------------------------------------------------------ 2. hubcaps
HUBCAP_D = 0.40   # fotka 04: polomer puklice / polomer pneu = 196/309 (predni), 189/287 (zadni) -> 0.634-0.66 x 0.622 m


def hubcaps():
    for w in ("PL", "PP", "ZL", "ZP"):
        o = bpy.data.objects.get(f"Puklice_{w}")
        if not o:
            continue
        lo, hi = bbox(o)
        d0 = hi.z - lo.z
        k = HUBCAP_D / d0
        transform(o, scale_about((lo + hi) / 2, k, 1.0, k))
        mark(o, src(4, 0), f"puklice zvetsena z prumeru {d0:.3f} na {HUBCAP_D:.2f} m (pomer k pneu z fotky 04); "
                           "pneu R15 potvrzena napisem na boku (fotka 04), sirka a profil necitelne")


# ------------------------------------------------------------------ 3. fuel flap
FLAP_C = (-2.68, 0.975)     # x, z: fotka 00 (-2.654, 0.973), fotka 07 (-2.70, 0.98), rovina y = -0.871
FLAP_SIZE = (0.22, 0.185)   # fotka 00: 0.23 x 0.19, fotka 07: 0.21 x 0.18


def fuel_flap():
    d = bpy.data.objects.get("Dvirka_nadrze")
    if not d:
        return
    lo, hi = bbox(d)
    c0 = (lo + hi) / 2
    sx, sz = FLAP_SIZE[0] / (hi.x - lo.x), FLAP_SIZE[1] / (hi.z - lo.z)
    T = Matrix.Translation((FLAP_C[0] - c0.x, 0, FLAP_C[1] - c0.z))
    M = T @ scale_about(c0, sx, 1.0, sz)
    s = src(0, 7)
    for n in ("Dvirka_nadrze", "Miska_plniciho_hrdla"):
        o = bpy.data.objects.get(n)
        if o:
            transform(o, M)
            mark(o, s, f"dvirka nadrze (s LPG nalepkou) nad zadnim kolem hned za zadnimi dvermi: stred posunut o "
                       f"{(FLAP_C[0] - c0.x) * 100:+.0f} cm v X a {(FLAP_C[1] - c0.z) * 100:+.0f} cm v Z, "
                       f"velikost {FLAP_SIZE[0]:.2f} x {FLAP_SIZE[1]:.2f} m (+-3 cm)")


# ------------------------------------------------------------------ 4. tow hitch
BALL = (-3.89, 0.0, 0.51)   # tri 05:2644,1974 07:941,2074 -> (-3.906, -0.046, 0.52), ray miss 2 cm; poses +-6 cm


def tow_hitch():
    b = bpy.data.objects.get("Tazne_zarizeni_koule")
    if not b:
        return
    lo, hi = bbox(b)
    c0 = (lo + hi) / 2
    transform(b, Matrix.Translation(Vector(BALL) - c0))
    s = src(5, 7, 6)
    mark(b, s, f"koule posunuta o {(BALL[0] - c0.x) * 100:+.0f} cm v X a {(BALL[2] - c0.z) * 100:+.0f} cm v Z "
               "(triangulace z fotek 05 a 07, +-6 cm)")
    old = bpy.data.objects.get("Tazne_zarizeni_krk")
    col = old.users_collection[0] if old else bpy.data.collections["Karoserie"]
    mat = old.data.materials[0] if old and old.data.materials else None
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    k = c.tube("Tazne_zarizeni_krk", [(-3.62, 0.0, 0.335), (-3.76, 0.0, 0.345), (-3.86, 0.0, 0.40),
                                      (BALL[0], 0.0, BALL[2] - 0.03)], 0.014, col, mat)
    c.tag(k, "Karoserie", 4, s, "krk tazneho od nosniku pod naraznikem ke kouli; tvar odhad")
    mark(k, s, "krk prestaveny ke kouli v nove poloze (konec u nosniku beze zmeny)")


# ------------------------------------------------------------------ notes (no change)
NOTES = {
    "Svetlomet_L": (src(32, 33, 35), "hloubka pouzdra potvrzena: sloupky na horni strane pouzdra triangulovane "
                    "(0.39, 0.59, 0.81) a (0.42, 0.55, 0.81), sroub drzaku na celu (0.37, 0.53, 0.83); zadni konec "
                    "x 0.37-0.38 sedi (+-2 cm), od baterie (x 0.30) 8 cm. Na pouzdru lisovany napis original "
                    "(ne TYC). Vnitrni zadni cast pouzdra je ve skutecnosti asi o 6-8 cm sirsi k ose (y 0.53-0.55), "
                    "nemeneno: lezi pod celem karoserie (reference kamer)."),
    "Svetlomet_P": (src(37, 33), "NAHRADNI TYC: stitek TYC H4, E4 24082, 20-E611 R (R = pravy) na horni strane "
                    "pouzdra praveho svetlometu (fotka 33 vlevo u expanzni nadrzky, detail fotka 37). Poloha sedi "
                    "zrcadlove k levemu (+-3 cm)."),
    "Pristrojovy_stit": (src(38, 39), "tri budiky: otackomer vlevo, rychlomer 0-210 km/h uprostred, vpravo LCD "
                         "s palivomerem; polohu ani rozmer nelze z fotek bez "
                         "kamery a meritka urcit"),
}


def notes():
    for n, (s, t) in NOTES.items():
        o = bpy.data.objects.get(n)
        if o:
            # Fotky_L4.notes() rewrites foto_L4 of Svetlomet_P after the L4 modules: keep our finding separately
            o["foto_L4_karoserie"] = t
            o["foto_L4_karoserie_source"] = s
            o["foto_L4"] = t


def apply():
    roof_bars()
    hubcaps()
    fuel_flap()
    tow_hitch()
    notes()
    print("L4_Karoserie hotovo")


if __name__ == "__main__":
    apply()
