"""Level 1: body, glass, lighting and interior of the Dacia Logan MCV II estate (K52), split into main parts.

Systems built here: Karoserie, Skla, Osvetleni, Interier (collection names from
common.SYSTEMS, owner list common.GROUPS["Karoserie"]). Every other system stays with its
own group's file.

Run:  blender -b --factory-startup --python scripts/Karoserie_L1.py
Out:  parts/Karoserie_L1.blend, renders/Karoserie_L1*.png

Outline and positions are estimates from the overall dimensions in common.py (MCV: length
4.494, rear overhang 1.042, roof 1.519 / 1.550 with roof bars) and the Logan MCV II estate
shape from photos; no drawing was used (stav/Karoserie.md). Interface points from
ROZHRANI.md are honoured: firewall front face X -0.58, accelerator pedal near
(-0.95, 0.30, 0.40), OBD socket at the estimate (-1.00, 0.62, 0.55), spare wheel well
round the LPG tank centre (-3.20, 0, 0.36).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
SRC = "L1 odhad z celkovych rozmeru Logan MCV II (common.py) a tvaru kombi podle fotografii, bez vykresu"
SIDES = ((1, "L"), (-1, "P"))   # L = +Y (strana ridice, auto je LHD), P = -Y

c.reset_scene()
GROUP = ("Karoserie", "Skla", "Osvetleni", "Interier")
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}

FX = c.FRONT_OVERHANG                       # predni konec
RX = -(c.WHEELBASE + c.REAR_OVERHANG)       # zadni konec
REAR_AXLE = -c.WHEELBASE
ARCH_R = c.WHEEL_RADIUS + 0.06
HW = c.WIDTH / 2
FIREWALL_X = -0.58                          # ROZHRANI.md: predni plocha prepazky


# --- bmesh building blocks ---------------------------------------------------
def add_plate(bm, pts, t, n=None):
    """Flat n-gon from 3D points, thickened by t along its normal (or along n)."""
    pts = [Vector(p) for p in pts]
    if n is None:
        n = Vector((0, 0, 0))
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            n += Vector(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
    n = Vector(n).normalized() * t
    a = [bm.verts.new(p) for p in pts]
    b = [bm.verts.new(p + n) for p in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], a[j], b[j], b[i]))


def add_prism(bm, pts_xz, y0, y1):
    """Side profile (x, z) extruded from y0 to y1."""
    add_plate(bm, [(x, y0, z) for x, z in pts_xz], y1 - y0, (0, 1, 0))


def add_box(bm, center, size, tilt_deg=0.0):
    m = (Matrix.Translation(center) @ Matrix.Rotation(math.radians(tilt_deg), 4, "Y")
         @ Matrix.Diagonal((*size, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_rod(bm, p0, p1, r, segments=16):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    m = Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r, radius2=r,
                          depth=d.length, matrix=m)


def add_torus(bm, centre, normal, R, r, seg=32, seg2=8):
    q = Vector(normal).to_track_quat("Z", "Y")
    rows = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rows.append([bm.verts.new(Vector(centre) + q @ Vector((
            (R + r * math.cos(2 * math.pi * j / seg2)) * math.cos(a),
            (R + r * math.cos(2 * math.pi * j / seg2)) * math.sin(a),
            r * math.sin(2 * math.pi * j / seg2)))) for j in range(seg2)])
    for i in range(seg):
        for j in range(seg2):
            i2, j2 = (i + 1) % seg, (j + 1) % seg2
            bm.faces.new((rows[i][j], rows[i2][j], rows[i2][j2], rows[i][j2]))


def part(name, system, builder, note="", poruchy="", source=SRC, level=1):
    bm = bmesh.new()
    builder(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mats[system])
    c.tag(obj, system, level, source, note, poruchy)
    return obj


def cut_arch(obj, x):
    cutter = c.cylinder("_podbeh", (x, 0, c.WHEEL_RADIUS), ARCH_R, c.WIDTH + 0.4,
                        cols["Karoserie"], axis="Y", segments=48)
    mod = obj.modifiers.new("Podbeh", "BOOLEAN")
    mod.object = cutter
    mod.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter)


# =============================================================================
# KAROSERIE
# =============================================================================
# Side-view key points (x, z), all estimates: bumper nose FX at z 0.45, bonnet 0.70/0.84 ->
# -0.58/1.00, windscreen -0.68/1.00 -> -1.48/1.47, roof peak 1.519 at -2.0, nearly flat to the
# tailgate hinge -3.46/1.48, tailgate down to the load sill RX+0.05/0.64, beltline 0.98..1.07,
# sills 0.20..0.31.
WELL_X = -3.20                              # ROZHRANI.md: spare-wheel well centre
WATER = ("Voda v kabině: hledat ucpaný odtok vodního kanálu pod čelním sklem, netěsné těsnění "
         "dveří a fólie pod čalouněním dveří; pod kobercem vedou svazky a konektory.")

part("Podlaha_predni", "Karoserie",
     lambda bm: add_box(bm, ((-0.80 - 1.95) / 2, 0, 0.185), (1.15, 1.56, 0.03)),
     "predni podlaha od paty prepazky po schod pod zadnimi sedadly (X -1.95)",
     "Rez pod koberci u prahů; mokrý koberec = zatéká (čelní sklo, vodní kanál, dveře). " + WATER)
part("Podlaha_zadni", "Karoserie",
     lambda bm: (add_box(bm, (-1.95, 0, 0.32), (0.03, 1.56, 0.27)),
                 add_box(bm, (-2.12, 0, 0.455), (0.34, 1.56, 0.03)),
                 add_box(bm, (-2.52, 0, 0.455), (0.46, 1.24, 0.03))),   # narrower between the rear wheels
     "schod a zvysena podlaha pod zadni lavici nad palivovou nadrzi a zadni napravou",
     "Rez kolem uchycení nádrže a lan ruční brzdy.")
part("Podlaha_kufru", "Karoserie",
     lambda bm: (add_box(bm, (-2.83, 0, 0.50), (0.26, 1.24, 0.03)),       # between the rear wheels
                 add_box(bm, ((-2.96 + RX + 0.06) / 2, 0, 0.50), (-2.96 - RX - 0.06, 1.40, 0.03))),
     "podlaha zavazadloveho prostoru kombi od zadni lavice po zadni celo (bez jamky, ta je zvlast)",
     "Mokrý koberec v kufru: těsnění pátých dveří nebo zadní svítilny.")
part("Jamka_rezervy", "Karoserie",
     lambda bm: (add_rod(bm, (WELL_X, 0, 0.215), (WELL_X, 0, 0.23), 0.34, 32),
                 add_rod(bm, (WELL_X, 0, 0.23), (WELL_X, 0, 0.50), 0.355, 32)),
     "jamka rezervy uprostred podlahy kufru (ROZHRANI.md: stred -3.20/0, vnitrni prumer 0.71, dno Z 0.23); "
     "u verze LPG v ni lezi toroidni nadrz LPG (Pohon, stred -3.20/0/0.36)",
     "Voda v jamce (netěsné těsnění pátých dveří, zadní svítilny, gumové zátky v podlaze) – rez dna jamky "
     "a koroze multiventilu LPG nádrže a jejích konektorů.")
part("Tunel", "Karoserie",
     lambda bm: add_prism(bm, [(-0.70, 0.20), (-1.95, 0.20), (-1.95, 0.34), (-0.70, 0.40)], -0.14, 0.14),
     "stredovy tunel nad vyfukem a lanky radeni",
     "Rez a propálení nad katalyzátorem.")
part("Stena_motoroveho_prostoru", "Karoserie",
     lambda bm: add_box(bm, (FIREWALL_X - 0.01, 0, 0.58), (0.02, 1.40, 0.76)),
     "prepazka motor/kabina, predni plocha X -0.58 (ROZHRANI.md)",
     "Netěsné průchodky kabeláže a lanka spojky – voda a hluk v kabině.")
part("Torpedo_vodni_kanal", "Karoserie",
     lambda bm: add_box(bm, (-0.65, 0, 0.95), (0.14, 1.40, 0.06)),
     "vodni kanal (torpedo) pod celnim sklem, odtoky na koncich",
     "Ucpaný odtok listím: voda přeteče do sání topení a do kabiny, kape na konektory a pojistky. " + WATER)
for s, sd in SIDES:
    part(f"Podelnik_predni_{sd}", "Karoserie",
         lambda bm, s=s: add_box(bm, (0.0, s * 0.50, 0.30), (1.40, 0.10, 0.12)),
         "predni podelnik (odhad)", "Rez, deformace po nárazu.")
    part(f"Vez_tlumice_predni_{sd}", "Karoserie",
         lambda bm, s=s: add_rod(bm, (0.0, s * 0.57, 0.62), (0.0, s * 0.57, 0.82), 0.10, 24),
         "vez predniho tlumice (odhad)", "Rez kolem horní opěry.")
    part(f"Vnitrni_blatnik_{sd}", "Karoserie",
         lambda bm, s=s: add_box(bm, (0.05, s * 0.68, 0.72), (1.10, 0.02, 0.16)),
         "vnitrni blatnik motoroveho prostoru (odhad)")
    part(f"Prah_{sd}", "Karoserie",
         lambda bm, s=s: add_box(bm, (-1.33, s * (HW - 0.05), 0.255), (1.80, 0.10, 0.11)),
         "prah mezi podbehy", "Rez prahů zevnitř a u zvedákových bodů.")
    part(f"Podbeh_zadni_vnitrni_{sd}", "Karoserie",
         lambda bm, s=s: add_box(bm, (REAR_AXLE, s * 0.632, 0.58), (0.78, 0.014, 0.27)),
         "vnitrni zadni podbeh", "Rez spoje vnitřního a vnějšího podběhu; zatéká do kufru.")

roof = [(-1.48, 1.47), (-2.00, c.HEIGHT), (-3.10, 1.505), (-3.46, 1.48)]
part("Strecha", "Karoserie",
     lambda bm: add_prism(bm, roof + [(x, z - 0.02) for x, z in reversed(roof)], -0.62, 0.62),
     "strecha kombi, temer rovna az k pantum patych dveri", "Rez kolem antény, netěsná anténa nebo patky "
     "střešních nosičů = voda na stropnici.")
for s, sd in SIDES:
    part(f"Stresni_nosic_{sd}", "Karoserie",
         lambda bm, s=s: (add_box(bm, (-2.49, s * 0.50, c.HEIGHT_RAILS - 0.015), (1.50, 0.03, 0.03)),
                          add_box(bm, (-1.70, s * 0.50, 1.51), (0.12, 0.03, 0.05)),
                          add_box(bm, (-3.30, s * 0.50, 1.505), (0.12, 0.03, 0.06))),
         "podelny stresni nosic, horni hrana Z 1.550 (prirucka: vyska s nosici); zda je auto ma, neovereno",
         "Uvolněné patky – voda na stropnici, hvízdání.")
for s, sd in SIDES:
    yb = s * 0.74
    part(f"Sloupek_A_{sd}", "Karoserie",
         lambda bm, yb=yb: add_prism(bm, [(-0.66, 0.98), (-1.46, 1.47), (-1.40, 1.47), (-0.74, 0.98)],
                                     *sorted((yb, yb + 0.03 * (1 if yb > 0 else -1)))),
         "sloupek A")
    part(f"Sloupek_B_{sd}", "Karoserie",
         lambda bm, yb=yb: add_box(bm, (-1.73, yb, 1.22), (0.07, 0.03, 0.50)),
         "sloupek B (zamek predních, panty zadních dveri)")
    part(f"Sloupek_C_{sd}", "Karoserie",
         lambda bm, yb=yb: add_prism(bm, [(-2.49, 1.02), (-2.48, 1.46), (-2.60, 1.46), (-2.60, 1.03)],
                                     *sorted((yb, yb + 0.03 * (1 if yb > 0 else -1)))),
         "sloupek C kombi: uzky, za zadnimi dvermi pred zadnim bocnim oknem")
    part(f"Sloupek_D_{sd}", "Karoserie",
         lambda bm, yb=yb: add_prism(bm, [(-3.28, 1.06), (-3.50, 1.07), (-3.45, 1.46), (-3.36, 1.46)],
                                     *sorted((yb, yb + 0.03 * (1 if yb > 0 else -1)))),
         "sloupek D kombi mezi zadnim bocnim oknem a patymi dvermi, pod nim svisla svitilna",
         "Voda stéká dutinou sloupku k objímkám zadní svítilny a do kufru.")
    part(f"Ram_strechy_{sd}", "Karoserie",
         lambda bm, s=s: add_box(bm, (-2.47, s * 0.64, 1.47), (1.98, 0.05, 0.05)),
         "okapovy ram strechy nad dvermi", "Netěsnost svaru/okapu = voda na stropnici a do sloupků.")
    w = part(f"Blatnik_predni_{sd}", "Karoserie",
             lambda bm, s=s: add_prism(bm, [(FX - 0.20, 0.40), (FX - 0.22, 0.80), (-0.60, 0.98),
                                           (-0.70, 0.98), (-0.70, 0.30), (FX - 0.20, 0.30)],
                                       *sorted((s * (HW - 0.03), s * HW))),
             "predni blatnik, sroubovany", "Rez na hraně podběhu a u spodního konce za kolem.")
    cut_arch(w, 0.0)
    q = part(f"Bocnice_zadni_{sd}", "Karoserie",
             lambda bm, s=s: add_prism(bm, [(-2.30, 0.30), (-2.50, 0.60), (-2.50, 1.02), (-3.30, 1.06),
                                           (-3.50, 1.07), (-3.50, 0.64), (-3.10, 0.64), (-3.02, 0.30)],
                                       *sorted((s * (HW - 0.03), s * HW))),
             "zadni bocnice kombi (privarena) pod zadnim bocnim oknem po svislou svitilnu",
             "Rez zadního podběhu; přes díry voda do kufru a do jamky s nádrží LPG.")
    cut_arch(q, REAR_AXLE)

DOORS = {
    "predni": ([(-0.70, 0.30), (-1.72, 0.30), (-1.72, 0.99), (-0.72, 0.98)],
               [(-0.76, 0.98), (-1.42, 1.44), (-1.72, 1.44), (-1.72, 0.99)]),
    "zadni": ([(-1.74, 0.30), (-2.30, 0.30), (-2.50, 0.60), (-2.50, 1.02), (-1.74, 1.00)],
              [(-1.74, 1.00), (-1.74, 1.45), (-2.48, 1.45), (-2.50, 1.02)]),
}
for which, (panel, frame) in DOORS.items():
    for s, sd in SIDES:
        def door(bm, s=s, panel=panel, frame=frame):
            add_prism(bm, panel, *sorted((s * (HW - 0.04), s * HW)))
            for (x0, z0), (x1, z1) in zip(frame, frame[1:]):
                add_prism(bm, [(x0, z0), (x1, z1), (x1, z1 + 0.03), (x0, z0 + 0.03)],
                          *sorted((s * 0.76, s * 0.79)))
        d = part(f"Dvere_{which}_{sd}", "Karoserie", door,
                 f"{which} dvere: panel pod okenni linii + ramecek okna",
                 "Netěsné těsnění dveří nebo protržená fólie pod čalouněním – voda na koberci; "
                 "ucpané odtokové otvory ve spodní hraně dveří – rez zevnitř; vázne zámek, stahování okna.")
        if which == "zadni":
            cut_arch(d, REAR_AXLE)

part("Kapota", "Karoserie",
     lambda bm: add_plate(bm, ((FX - 0.12, 0.74, 0.84), (FX - 0.12, -0.74, 0.84),
                               (-0.58, -0.78, 1.00), (-0.58, 0.78, 1.00)), 0.02),
     "kapota jako sikma deska",
     "Zaseklý zámek nebo lanko otevírání; rez na přední hraně od kamínků.")
part("Predni_celo", "Karoserie",
     lambda bm: (add_box(bm, (0.66, 0, 0.76), (0.06, 1.10, 0.05)), add_box(bm, (0.66, 0, 0.30), (0.06, 1.10, 0.05)),
                 *[add_box(bm, (0.66, s * 0.45, 0.53), (0.06, 0.05, 0.46)) for s in (1, -1)]),
     "predni celo (ram chladice) se zamkem kapoty", "Rez a praskliny plastového/plechového čela po nárazu.")
part("Zamek_kapoty", "Karoserie",
     lambda bm: add_box(bm, (0.66, 0, 0.80), (0.06, 0.10, 0.05)),
     "zamek kapoty uprostred horniho celo", "Zarezlý zámek, natažené lanko – kapota nejde otevřít; mazat.")
part("Mrizka_chladice", "Karoserie",
     lambda bm: add_box(bm, (FX - 0.06, 0, 0.71), (0.04, 0.70, 0.12)),
     "mrizka mezi svetlomety")
part("Vyklopne_dvere", "Karoserie",
     lambda bm: add_prism(bm, [(-3.46, 1.47), (RX + 0.05, 0.90), (RX + 0.05, 0.64), (RX + 0.08, 0.64),
                               (RX + 0.08, 0.90), (-3.43, 1.44)], -0.64, 0.64),
     "pate (vyklopne) dvere kombi zavesene u zadni hrany strechy, dole na zatezove hrane Z 0.64",
     "Netěsné těsnění pátých dveří – voda v kufru a v jamce rezervy (multiventil LPG); svazek v průchodce "
     "u pantu (stěrač, vyhřívání, SPZ, třetí brzdové) se láme; slabé plynové vzpěry.")
part("Zadni_celo", "Karoserie",
     lambda bm: add_box(bm, (RX + 0.08, 0, 0.53), (0.03, 1.50, 0.22)),
     "zadni celo pod zatezovou hranou za naraznikem")
fb = part("Naraznik_predni", "Karoserie",
          lambda bm: (add_box(bm, (FX - 0.07, 0, 0.42), (0.14, 1.66, 0.44)),
                      *[add_box(bm, (FX - 0.30, s * (HW - 0.05), 0.42), (0.34, 0.06, 0.40)) for s in (1, -1)]),
          "plastovy naraznik", "Prasklé úchyty, utržený spodní spoiler.")
cut_arch(fb, 0.0)
rb = part("Naraznik_zadni", "Karoserie",
          lambda bm: (add_box(bm, (RX + 0.07, 0, 0.44), (0.14, 1.66, 0.40)),
                      *[add_box(bm, (RX + 0.30, s * (HW - 0.05), 0.44), (0.34, 0.06, 0.38)) for s in (1, -1)]),
          "plastovy naraznik", "Prasklé úchyty; za nárazníkem bláto a rez.")
cut_arch(rb, REAR_AXLE)
for s, sd in SIDES:
    part(f"Zrcatko_{sd}", "Karoserie",
         lambda bm, s=s: add_box(bm, (-0.82, s * (HW + 0.06), 1.07), (0.10, 0.12, 0.13)),
         "vnejsi zrcatko", "Vadný motorek/lanko nastavení, prasklé sklo.")
part("Dvirka_nadrze", "Karoserie",
     lambda bm: add_box(bm, (-2.95, -HW, 0.85), (0.12, 0.01, 0.12)),
     "dvirka nadrze vpravo vzadu (benzin i LPG plnici hrdlo pod nimi)",
     "Zaseklá dvířka, rez v misce hrdla.")

# =============================================================================
# SKLA
# =============================================================================
def glass(name, pts, note, poruchy=""):
    return part(name, "Skla", lambda bm: add_plate(bm, pts, 0.005), note, poruchy)


glass("Sklo_celni", ((-0.68, 0.72, 1.00), (-0.68, -0.72, 1.00), (-1.46, -0.60, 1.46), (-1.46, 0.60, 1.46)),
      "celni sklo vlepene", "Netěsné lepení: voda u nohou a na konektorech pod palubní deskou.")
glass("Sklo_zadni", ((-3.475, 0.55, 1.43), (-3.475, -0.55, 1.43), (-3.58, -0.58, 1.09), (-3.58, 0.58, 1.09)),
      "zadni sklo s vyhrivanim v patych dverich", "Přerušené topné vlákno (vodiče přes pant pátých dveří).")
for s, sd in SIDES:
    for which, pts in (("predni", [(-0.78, 1.00), (-1.70, 1.00), (-1.70, 1.42), (-1.42, 1.42)]),
                       ("zadni", [(-1.76, 1.01), (-2.47, 1.03), (-2.47, 1.43), (-1.76, 1.43)])):
        glass(f"Sklo_dveri_{which}_{sd}", [(x, s * 0.775, z) for x, z in pts],
              f"stahovaci sklo {which}ch dveri", "Drhne nebo padá – vodítka/stahovačka.")
    glass(f"Sklo_bocni_zadni_{sd}", [(x, s * 0.775, z) for x, z in
                                     [(-2.62, 1.04), (-3.28, 1.06), (-3.36, 1.43), (-2.62, 1.44)]],
          "pevne zadni bocni okno kombi", "Netěsné lepení – voda za obložením kufru.")
for nm, y0, ln in (("Stirka_ridic", 0.02, 0.56), ("Stirka_spolujezdec", -0.56, 0.51)):
    glass(nm, ((-0.72, y0 + ln, 1.03), (-0.72, y0, 1.03), (-0.74, y0, 1.04), (-0.74, y0 + ln, 1.04)),
          "lista sterace (delka odhad)", "Opotřebená guma – šmouhy.")
glass("Stirka_zadni", ((-3.585, 0.0, 1.11), (-3.585, -0.29, 1.11), (-3.59, -0.29, 1.12), (-3.59, 0.0, 1.12)),
      "lista zadniho sterace (290 mm podle Bosch H840) u spodni hrany zadniho skla",
      "Nestírá: přerušený vodič v pantu pátých dveří, motorek.")

# =============================================================================
# OSVETLENI
# =============================================================================
for s, sd in SIDES:
    part(f"Svetlomet_{sd}", "Osvetleni",
         lambda bm, s=s: add_box(bm, (FX - 0.12, s * 0.62, 0.72), (0.18, 0.40, 0.16)),
         "svetlomet se smerovkou", "Zamlžený světlomet (vlhkost), zkorodovaný konektor.")
    part(f"Opakovac_smerovky_{sd}", "Osvetleni",
         lambda bm, s=s: add_box(bm, (-0.40, s * HW, 0.82), (0.05, 0.01, 0.02)),
         "bocni opakovac na blatniku")
    part(f"Mlhovka_predni_{sd}", "Osvetleni",
         lambda bm, s=s: add_box(bm, (FX - 0.05, s * 0.62, 0.30), (0.06, 0.10, 0.07)),
         "predni mlhovka v narazniku (podle vybavy)")
    part(f"Svetlo_zadni_{sd}", "Osvetleni",
         lambda bm, s=s: add_box(bm, (RX + 0.15, s * 0.75, 0.895), (0.12, 0.18, 0.47)),
         "svisla zadni sdruzena svitilna kombi pod sloupkem D", "Zatéká do svítilny i do kufru, propálené kontakty.")
part("Osvetleni_SPZ", "Osvetleni",
     lambda bm: add_box(bm, (RX + 0.04, 0, 0.87), (0.02, 0.10, 0.02)), "osvetleni SPZ v patych dverich")
part("Mlhovka_zadni", "Osvetleni",
     lambda bm: add_box(bm, (RX + 0.01, 0.55, 0.35), (0.02, 0.08, 0.04)), "zadni mlhovka v narazniku")
part("Treti_brzdove", "Osvetleni",
     lambda bm: add_box(bm, (-3.48, 0, 1.455), (0.05, 0.25, 0.03)), "treti brzdove svetlo nad zadnim sklem (odhad)")
part("Ovladac_sklonu_svetel", "Osvetleni",
     lambda bm: add_rod(bm, (-1.10, 0.62, 0.80), (-1.12, 0.62, 0.80), 0.015), "ovladac sklonu svetlometu (odhad)")

# =============================================================================
# INTERIER
# =============================================================================
SEAT = "Zaseklé kolejnice, ulomená páčka sklonu opěradla, prosezený sedák."
for nm, y in (("ridic", 0.37), ("spolujezdec", -0.37)):
    part(f"Sedadlo_{nm}_sedak", "Interier", lambda bm, y=y: add_box(bm, (-1.60, y, 0.48), (0.50, 0.50, 0.12)),
         "sedak", SEAT)
    part(f"Sedadlo_{nm}_operadlo", "Interier", lambda bm, y=y: add_box(bm, (-1.90, y, 0.82), (0.10, 0.50, 0.60), -15),
         "operadlo")
    part(f"Sedadlo_{nm}_oprerka", "Interier", lambda bm, y=y: add_box(bm, (-2.00, y, 1.22), (0.08, 0.26, 0.18), -10),
         "opierka hlavy")
    part(f"Sedadlo_{nm}_kolejnice", "Interier",
         lambda bm, y=y: [add_box(bm, (-1.58, y + d, 0.30), (0.50, 0.03, 0.20)) for d in (-0.18, 0.18)],
         "kolejnice", SEAT)
part("Zadni_lavice_sedak", "Interier", lambda bm: add_box(bm, (-2.25, 0, 0.55), (0.48, 1.22, 0.14)), "zadni sedak")
part("Zadni_lavice_operadlo", "Interier", lambda bm: add_box(bm, (-2.62, 0, 0.89), (0.10, 1.22, 0.58), -20),
     "sklopne operadlo = predni stena zavazadloveho prostoru kombi")
part("Kryt_zavazadloveho_prostoru", "Interier", lambda bm: add_box(bm, (-3.12, 0, 1.06), (0.60, 1.10, 0.02)),
     "rolovaci kryt zavazadloveho prostoru (podle vybavy, neovereno)")
part("Palubni_deska", "Interier",
     lambda bm: add_prism(bm, [(-0.70, 1.00), (-0.95, 1.02), (-1.15, 0.92), (-1.15, 0.70), (-0.85, 0.65)], -0.72, 0.72),
     "palubni deska", "Vrzání; pod ní konektory (vlhkost od čelního skla a vodního kanálu).")
part("Pristrojovy_stit", "Interier", lambda bm: add_box(bm, (-1.05, 0.37, 0.95), (0.06, 0.30, 0.12)),
     "pristrojovy stit", "Svítí kontrolka motoru – číst chyby přes OBD.")
part("Odkladaci_schranka", "Interier", lambda bm: add_box(bm, (-1.05, -0.40, 0.70), (0.20, 0.40, 0.16)),
     "odkladaci schranka spolujezdce")
part("Stredova_konzola", "Interier", lambda bm: add_box(bm, (-1.05, 0, 0.55), (0.30, 0.24, 0.40)),
     "stredova konzola (radio, topeni)")
WHEEL = Vector((-1.25, 0.37, 0.92))
JOINT = Vector((-0.70, 0.37, 0.58))
CD = (JOINT - WHEEL).normalized()
part("Volant", "Interier",
     lambda bm: (add_torus(bm, WHEEL, CD, 0.185, 0.015), add_rod(bm, WHEEL, WHEEL + CD * 0.06, 0.06)),
     "volant (prumer odhad 370 mm)")
part("Sloupek_rizeni", "Interier",
     lambda bm: add_rod(bm, WHEEL + CD * 0.06, JOINT, 0.03),
     "horni sloupek rizeni do kloubu mezihridele (Podvozek)", "Vůle ve sloupku, vadný spínač pod volantem.")
part("Pedalovy_blok", "Interier", lambda bm: add_box(bm, (-0.65, 0.40, 0.68), (0.12, 0.30, 0.10)),
     "konzola pedalu na prepazce")
for nm, y, pad, fault in (
        ("Pedal_spojky", 0.52, (-0.88, 0.40), "Vytahané lanko spojky, vrzající čep."),
        ("Pedal_brzdy", 0.38, (-0.88, 0.40), "Spínač brzdových světel u pedálu."),
        ("Pedal_plynu", 0.28, (-0.95, 0.40), "Elektronický pedál: vadný snímač polohy = motor nereaguje, nouzový režim.")):
    part(nm, "Interier",
         lambda bm, y=y, pad=pad: (add_rod(bm, (-0.66, y, 0.66), (pad[0], y, pad[1]), 0.01),
                                   add_box(bm, (pad[0] - 0.01, y, pad[1] - 0.03), (0.02, 0.07, 0.08))),
         "zaveseny pedal (odhad)" + (" + snimac polohy" if "plynu" in nm else ""), fault)
part("Radici_paka", "Interier",
     lambda bm: (add_rod(bm, (-1.10, 0, 0.40), (-1.20, 0, 0.70), 0.008), add_rod(bm, (-1.19, 0, 0.68), (-1.21, 0, 0.74), 0.025)),
     "radici paka", "Vůle a nepřesné řazení (lanka/kulisa).")
part("Paka_rucni_brzdy", "Interier",
     lambda bm: add_rod(bm, (-1.45, 0, 0.40), (-1.72, 0, 0.50), 0.015),
     "paka rucni brzdy", "Vytahaná lanka – páka jde vysoko.")
part("Packa_otevirani_kapoty", "Interier", lambda bm: add_box(bm, (-1.05, 0.72, 0.55), (0.04, 0.03, 0.08)),
     "packa otevirani kapoty (odhad)")
part("OBD_zasuvka", "Interier", lambda bm: add_box(bm, (-1.00, 0.62, 0.55), (0.04, 0.05, 0.03)),
     "diagnosticka zasuvka OBD (J1962, 16 pinu); poloha = odhad z ROZHRANI.md",
     "Adaptér se nepřipojí: spálená pojistka napájení (pin 16), zkorodované piny, chybí kostra (piny 4/5).")
part("LPG_prepinac", "Interier", lambda bm: add_box(bm, (-1.10, 0.20, 0.80), (0.02, 0.04, 0.04)),
     "prepinac benzin/LPG (odhad)", "Nepřepne na LPG: čeká na teplotu motoru, prázdná nádrž LPG, pojistka LPG.")

# =============================================================================
c.save(os.path.join(ROOT, "parts", "Karoserie_L1.blend"))
print("Karoserie_L1 OK", {n: len(cols[n].objects) for n in GROUP})
c.preview(os.path.join(ROOT, "renders", "Karoserie_L1.png"))
c.preview(os.path.join(ROOT, "renders", "Karoserie_L1_pruhled.png"), hide=("Karoserie", "Skla"), view=(0.6, -0.8, 1.0))
