"""Level 3, work package PalivoLPG: systems Palivo_Sani (air intake, petrol supply, EVAP) and LPG of the
Dacia Logan MCV II 1.2 16V (D4F 734, factory petrol + LPG, 2014).

Self-contained: rebuilds every object of the two systems (refined from scripts/Pohon_L2.py, which is not
loaded) with the repair detail - clamps, bolts, quick connectors, solenoid coils, sockets, hoses with their
sourced inner diameters - and writes parts/PalivoLPG_L3.blend (collections Palivo_Sani and LPG only) plus
renders/PalivoLPG_L3*.png. When dacia-logan.blend exists it is read afterwards (without saving) to check
clashes against the other systems and to render the parts in context.

Run:  blender -b --factory-startup --python scripts/PalivoLPG_L3.py
Status per part: stav/L3_PalivoLPG.md; sourced dimensions: reference/L3_PalivoLPG.csv.

Fixed interfaces kept (ROZHRANI.md and the Rizeni_motoru objects the harness package owns): throttle body
(Rizeni_motoru) at (0.43, 0.065..0.125, 0.60) axis Y - the air-box duct ends on its +Y face; petrol injector
plugs Konektor_vstrikovace_i; fuel pump plug Konektor_palivove_cerpadlo (-2.05, 0.19, 0.39); LPG tank centre
(-3.20, 0, 0.36) in the body's spare-wheel well; petrol tank X -2.42..-1.78; LPG_svazek_prepinac ends at
LPG_prepinac (-1.30, 0.045, 0.47); heater hoses Hadice_topeni_* (Chlazeni) where the reducer water T-pieces sit.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
PKG = "PalivoLPG"
SYSTEMS = c.PACKAGES[PKG]

# --- sources (what each says: stav/L3_PalivoLPG.md, "Zdroje") ------------------------------------
RB = "https://www.renaultbook.ru/en/Logan/2/"
RB_AIRBOX = RB + "power/exhaust/blok-vozdushnogo-filtra-dvigatel-d4f-1-2-l"
RB_INTAKE = RB + "power/exhaust/vpusknoy-kollektor"
RB_THROTTLE = RB + "power/exhaust/drosselnaya-zaslonka"
RB_FUEL = RB + "power/fuel/sistema-pitaniya-dvigatelya-d4f-1-2-l"
RB_TANK = RB + "power/fuel/toplivnyy-bak-i-toplivoprovody"
RB_LINES = RB + "power/fuel/toplivoprovody-sistemy-topliva"
RB_EVAP = RB + "power/fuel/sistema-ulavlivaniya-parov-topliva"
RB_EXHMAN = RB + "power/exhaust/vypusknoy-kollektor-dvigatelya-d4f-1-2-l"
AD = "https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608"
AD_LPG = "https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-lpg-17987"
MM_MODULE = ("https://www.winparts.co.uk/engine-parts-accessories/fuelsystem/fuel-pump/c721/fuel-supply-module/"
             "p1374436.html")
OMEGAS = "https://hybridsupply.de/wp-content/uploads/hsd_9462.pdf"
LR_LI10 = "https://www.agsiedlik.pl/filtr-fazy-cieklej-reduktora-lr-li10-dacia-renault-i2995.html"
FLONE = "https://www.piecesgpl.fr/filtres-gpl/77-filtre-gpl-gazeux-male-14mm.html"
RS = "https://roulez-serein.fr/probleme-dacia-sandero-gpl-pannes-injecteurs-voyant/"
SE = ("https://www.se.pl/auto/testy/dacia-sandero-12-16v-lpg-test-opinie-zdjecia-dziennik-dzien-6-podsumowanie-"
      "wszystko-o-sandero-aa-gMHs-Rb1Z-hkrB.html")
STAKO = "https://nagaz24.com/stako-zbiornik-wewn-600-200-42-ztw"
AT02 = ("https://www.agsiedlik.pl/en/tomasetto-at02-sprint-multivalve-toroidal-height-20020430-standard-6-"
        "i4699.html")
LARGUS_GPL = "https://www.largus.fr/actualite-automobile/corrosion-du-reservoir-gpl-dacia-et-renault-assument-8617390.html"
ODHAD = "odhad"
POLOHA = "; presna poloha odhad"

# --- scene ---------------------------------------------------------------------------------------
c.reset_scene()
cols = {n: c.collection(n) for n in SYSTEMS}
mats = {n: c.material(n) for n in SYSTEMS}
mat_hose = c.material("Hadice_pryz", (0.05, 0.05, 0.06, 1.0), roughness=0.8)
mat_rubber = c.material("Pryz", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mat_metal = c.material("Kov", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
mat_conn = c.material("Konektor", (0.90, 0.20, 0.60, 1.0))      # magenta: every connector stands out
mat_harness = c.material("Svazek", (0.02, 0.02, 0.02, 1.0), roughness=0.7)
mat_copper = c.material("Med", (0.85, 0.45, 0.20, 1.0), metallic=0.8, roughness=0.3)
mat_plastic = c.material("Plast_cerny", (0.12, 0.12, 0.13, 1.0), roughness=0.6)
mat_fuelline = c.material("Palivove_vedeni_plast", (0.85, 0.85, 0.80, 1.0), roughness=0.5)
mat_coil = c.material("Civka_ventilu", (0.15, 0.15, 0.55, 1.0), roughness=0.5)   # blue: solenoid coils
mat_filter = c.material("Filtracni_papir", (0.92, 0.88, 0.70, 1.0), roughness=0.9)
mat_sensor = c.material("Rizeni_motoru")    # same cyan as the sensor system, so sensors read as sensors

CONN_PORUCHY = ("Zkorodované nebo uvolněné kontakty, vlhkost: přerušovaný signál, motor škube nebo přepne na "
                "benzín. Kontrola: rozpojit, prohlédnout piny (zelený povlak, ohnutý pin, voda), zda drží "
                "západka; vyčistit sprejem na kontakty, zacvaknout až slyšitelně.")

CYL_Y = [0.0745, -0.0010, -0.0765, -0.1520]   # cylinder 1 at the flywheel end (+Y), as Pohon_L2
AIRBOX_Z = (0.765, 0.86)


def put(o, system, level, source, note="", poruchy="", mat=None):
    c.tag(o, system, level, source, note, poruchy)
    if mat is not None:
        o.data.materials.clear()
        o.data.materials.append(mat)
    elif not o.data.materials:
        o.data.materials.append(mats[system])
    return o


def _obj(name, bm, system):
    return c.mesh_from_bmesh(name, bm, cols[system])


def box(name, system, lo, hi, level=1, source=ODHAD, note="", poruchy="", mat=None, bevel=0.0):
    centre = [(a + b) / 2 for a, b in zip(lo, hi)]
    size = [b - a for a, b in zip(lo, hi)]
    o = c.box(name, centre, size, cols[system], None, bevel=bevel)
    return put(o, system, level, source, note, poruchy, mat)


def cyl(name, system, centre, r, depth, axis, level=1, source=ODHAD, note="", poruchy="", mat=None, seg=24):
    o = c.cylinder(name, centre, r, depth, cols[system], None, axis=axis, segments=seg)
    return put(o, system, level, source, note, poruchy, mat)


def tube(name, system, pts, r, level=1, source=ODHAD, note="", poruchy="", mat=None, smooth=True):
    o = c.tube(name, pts, r, cols[system], None, smooth=smooth)
    return put(o, system, level, source, note, poruchy, mat)


AXIS_ROT = {"Z": Matrix.Identity(3),
            "X": Matrix.Rotation(math.radians(90), 3, "Y"),
            "-X": Matrix.Rotation(math.radians(-90), 3, "Y"),
            "Y": Matrix.Rotation(math.radians(-90), 3, "X"),
            "-Y": Matrix.Rotation(math.radians(90), 3, "X"),
            "-Z": Matrix.Rotation(math.radians(180), 3, "X")}


def lathe(name, system, profile, base, axis="Z", seg=24, level=1, source=ODHAD, note="", poruchy="", mat=None):
    """Body of revolution: profile [(radius, height)] along the axis, starting at `base`.

    A profile that starts and ends on the axis (radius 0) gives a closed solid; a closed loop of points
    (first == last) gives a ring (hose clamp, gasket).
    """
    bm = bmesh.new()
    verts = [bm.verts.new((r, 0.0, h)) for r, h in profile]
    edges = [bm.edges.new((a, b)) for a, b in zip(verts, verts[1:]) if a is not b]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg,
                   use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    rot = AXIS_ROT[axis]
    for v in bm.verts:
        v.co = rot @ v.co + Vector(base)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _obj(name, bm, system)
    for p in o.data.polygons:
        p.use_smooth = True
    return put(o, system, level, source, note, poruchy, mat)


def ring(name, system, centre, r_in, width, thick, axis, **kw):
    """Hose clamp / sealing ring around an axis, centred on `centre`."""
    rot = AXIS_ROT[axis]
    base = Vector(centre) - rot @ Vector((0, 0, width / 2))
    prof = [(r_in, 0), (r_in + thick, 0), (r_in + thick, width), (r_in, width), (r_in, 0)]
    kw.setdefault("mat", mat_metal)
    return lathe(name, system, prof, base, axis=axis, seg=28, **kw)


def bolt(name, system, head, axis, d, length, af=None, **kw):
    """Hex bolt: head at `head`, shank going along `axis` (e.g. '-Z' = screwed downwards)."""
    af = af or d * 1.6
    rh = af / math.sqrt(3)
    hh = d * 0.7
    rot = AXIS_ROT[axis]
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=rh, radius2=rh, depth=hh)
    for v in bm.verts:
        v.co = v.co + Vector((0, 0, -hh / 2))
    shank = bmesh.new()
    bmesh.ops.create_cone(shank, cap_ends=True, segments=12, radius1=d / 2, radius2=d / 2, depth=length)
    for v in shank.verts:
        bm.verts.new(v.co + Vector((0, 0, length / 2)))
    # rebuild shank faces in bm
    off = len(bm.verts) - len(shank.verts)
    bm.verts.ensure_lookup_table()
    shank.verts.index_update()
    for f in shank.faces:
        bm.faces.new([bm.verts[off + v.index] for v in f.verts])
    shank.free()
    for v in bm.verts:
        v.co = rot @ v.co + Vector(head)
    kw.setdefault("mat", mat_metal)
    o = _obj(name, bm, system)
    return put(o, system, kw.pop("level", 1), kw.pop("source", ODHAD), kw.pop("note", ""), kw.pop("poruchy", ""),
               kw.pop("mat"))


def conn(name, system, centre, size=(0.025, 0.02, 0.02), level=1, source=ODHAD, note="", poruchy=CONN_PORUCHY):
    return box(name, system, [p - s / 2 for p, s in zip(centre, size)], [p + s / 2 for p, s in zip(centre, size)],
               level=level, source=source, note=note, poruchy=poruchy, mat=mat_conn, bevel=0.002)


def pleats(name, system, x0, x1, y0, y1, z0, z1, n, **kw):
    """Pleated paper element: zig-zag along X, pleat depth along Z, extruded along Y."""
    bm = bmesh.new()
    pts = []
    for i in range(2 * n + 1):
        x = x0 + (x1 - x0) * i / (2 * n)
        pts.append((x, z0 if i % 2 == 0 else z1))
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    for i in range(len(pts) - 1):
        bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    o = _obj(name, bm, system)
    m = o.modifiers.new("Tloustka", "SOLIDIFY")
    m.thickness = 0.0015
    return put(o, system, kw.pop("level", 1), kw.pop("source", ODHAD), kw.pop("note", ""), kw.pop("poruchy", ""),
               kw.pop("mat", mat_filter))


def torus(name, system, centre, R, r, **kw):
    bm = bmesh.new()
    nu, nv = 48, 20
    grid = []
    for i in range(nu):
        u = 2 * math.pi * i / nu
        row = []
        for j in range(nv):
            v = 2 * math.pi * j / nv
            row.append(bm.verts.new((centre[0] + (R + r * math.cos(v)) * math.cos(u),
                                     centre[1] + (R + r * math.cos(v)) * math.sin(u),
                                     centre[2] + r * math.sin(v))))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[(i + 1) % nu][j], grid[(i + 1) % nu][(j + 1) % nv],
                          grid[i][(j + 1) % nv]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _obj(name, bm, system)
    for p in o.data.polygons:
        p.use_smooth = True
    return put(o, system, kw.pop("level", 1), kw.pop("source", ODHAD), kw.pop("note", ""), kw.pop("poruchy", ""),
               kw.pop("mat", None))


# =================================================================================================
# PALIVO A SANI - air path: front-panel inlet -> snorkel -> air box on the rocker cover -> duct ->
# throttle body (Rizeni_motoru) -> plenum ("accumulation chamber") -> 4 runners -> head
# =================================================================================================
S = "Palivo_Sani"
SNOW = ("Nasátý sníh: při jízdě sněhem jde sníh mřížkou masky přímo do tohoto vstupu, "
        "ucpe a provlhčí vložku = auto ztratí výkon, kontrolka (P0106 MAP mimo rozsah), po odstátí se zotaví. "
        "Kontrola hned po příhodě: otevřít kapotu, podívat se do vstupu nad chladičem a do skříně filtru "
        "(sníh, voda, led).")

# Inlet mouth behind the grille, between the radiator top and the front-panel cross member
# (renaultbook: breather (3) plugged into the front panel (2)).
lathe("Sani_vstup_mrizka", S, [(0.0, 0.0), (0.040, 0.0), (0.040, 0.004), (0.031, 0.012), (0.028, 0.040),
                               (0.0, 0.040)], (0.714, -0.11, 0.716), axis="-X", seg=24, level=2, source=RB_AIRBOX,
      mat=mat_plastic,
      note="trychtyr vstupu nasavani tesne za mrizkou masky, mezi horni hranou chladice a horni prickou "
           "predniho cela; snorchl se z nej jen vytahne (renaultbook: odpojit 'breather' (3) od predniho panelu "
           "(2))" + POLOHA,
      poruchy=SNOW)
tube("Sani_snorchl", S, [(0.676, -0.11, 0.716), (0.64, -0.11, 0.716), (0.605, -0.105, 0.735),
                         (0.585, -0.10, 0.790), (0.52, -0.095, 0.812), (0.445, -0.09, 0.815)], 0.026, level=2,
     source=RB_AIRBOX, mat=mat_hose,
     note="nasavaci hadice (breather) z predniho cela do skrine filtru: pod horni prickou cela, za ni nahoru a "
          "dozadu; nasazena na obou koncich - odpojit oba konce (renaultbook krok 1). Prumer a tvar odhad",
     poruchy="Sesmeknutá nebo prasklá: nasává teplý vzduch z motoru (menší výkon), nebo sníh a vodu. "
             "Kontrola: oba konce nasazené, uvnitř sucho.")

# Air box: lower shell pried onto the rocker cover, cover held by screws (renaultbook: bolts (1) of the cover).
AB0 = AIRBOX_Z[0]
box("Vzduchovy_filtr_skrin", S, (0.10, -0.22, AB0), (0.42, 0.06, 0.815), level=3, source=RB_AIRBOX,
    mat=mats[S], bevel=0.012,
    note="spodni dil skrine filtru: nasazeny na viko hlavy (vypaci se), na levem (+Y) konci hrdlo na skrtici "
         "klapku sepnute sponou (4); do skrine vedou odvetrani oleje (5) a prevodovky (6) (renaultbook). "
         "Sundani: odpojit snorchl (1), sponu (4), hadice (5) a (6), vypacit z vika, posunout doprava (−Y) "
         "z klapky. Montaz: nasunout doleva na klapku, dolu na viko. Rozmer skrine odhad",
    poruchy="Mokrá nebo sněhem ucpaná vložka: motor se dusí, ztráta výkonu, kontrolka (tlak v sání). "
            "Prasklá skříň nebo špatně usazená vložka: nefiltrovaný vzduch = opotřebení válců.")
box("Vzduchovy_filtr_viko", S, (0.10, -0.22, 0.815), (0.42, 0.06, AIRBOX_Z[1]), level=3, source=RB_AIRBOX,
    mat=mats[S], bevel=0.012,
    note="viko skrine filtru, drzene srouby (1) (renaultbook; pocet a velikost odhad). Vymena vlozky: skrin "
         "sundat, povolit srouby vika, vycistit skrin, vlozit novou vlozku")
for k, (x, y) in enumerate(((0.115, -0.205), (0.26, -0.205), (0.405, -0.205), (0.115, 0.045), (0.26, 0.045),
                            (0.405, 0.045)), 1):
    bolt(f"Vzduchovy_filtr_sroub_{k}", S, (x, y, AIRBOX_Z[1] + 0.003), "-Z", 0.005, 0.04, af=0.009,
         level=2, source=RB_AIRBOX, note="sroub vika filtru (1) (renaultbook); pocet a rozmer odhad")
for k, x in enumerate((0.16, 0.36), 1):
    cyl(f"Vzduchovy_filtr_uchyt_{k}", S, (x, -0.10, (0.74 + AB0) / 2 + 0.002), 0.010, AB0 - 0.74, "Z",
        mat=mat_rubber, level=2, source=RB_AIRBOX,
        note="pryzovy cep skrine filtru zatlaceny do vika hlavy - skrin se z nej vypaci (renaultbook); pocet a "
             "poloha odhad", poruchy="Ztvrdlá pryž: skříň drnčí a sedí šikmo, spona u klapky netěsní.")
pleats("Vzduchovy_filtr_vlozka", S, 0.135, 0.385, -0.195, 0.035, 0.788, 0.826, 22, level=1, source=RB_AIRBOX,
       note="skladana papirova vlozka pod vikem (vymena po 15 000 km); rozmer odhad - katalogovy rozmer pro D4F "
            "Logan II nenalezen",
       poruchy="Zanesená: menší výkon. Navlhlá sněhem nebo vodou: dusí motor, P0106/P0171. Kontrola: vytáhnout - "
               "suchá, šedá, prosvítá; mokrou nebo černou vyměnit.")
box("Vzduchovy_filtr_vlozka_ram", S, (0.13, -0.20, 0.812), (0.39, 0.04, 0.818), mat=mat_rubber, level=1,
    note="pryzovy tesnici ram vlozky (sevren mezi skrin a viko)",
    poruchy="Vložka nedosedá do rámu: nefiltrovaný vzduch obtéká vložku.")
cyl("Vzduchovy_filtr_hrdlo_snorchlu", S, (0.43, -0.09, 0.815), 0.029, 0.03, "X", mat=mats[S], level=2,
    source=RB_AIRBOX, note="hrdlo skrine pro nasavaci snorchl (vpredu)")
cyl("Vzduchovy_filtr_hrdlo_odvetrani_oleje", S, (0.25, 0.064, AB0 + 0.009), 0.009, 0.014, "Y", mat=mats[S],
    level=2, source=RB_AIRBOX,
    note="pripojka hadice odvetrani klikove skrine (5) (Motor, Odvetrani_klikove_skrine) na leve (+Y) stene "
         "skrine, kde konci hadice z MotorChlazeni L3" + POLOHA)
cyl("Vzduchovy_filtr_hrdlo_prevodovky", S, (0.117, 0.054, AB0 - 0.006), 0.005, 0.014, "Z", mat=mats[S], level=2,
    source=RB_AIRBOX,
    note="pripojka odvetrani prevodovky (6) (Spojka_Prevodovka, Odvetrani_prevodovky) zespodu skrine u leveho "
         "zadniho rohu, kde konci hadice z PrevodovkaVyfuk L3" + POLOHA)
tube("Vzduchovy_filtr_vystup", S, [(0.385, 0.035, AB0), (0.40, 0.08, 0.750), (0.43, 0.15, 0.715),
                                   (0.43, 0.158, 0.65), (0.43, 0.145, 0.60), (0.43, 0.128, 0.60)], 0.026,
     level=2, source=RB_AIRBOX, mat=mat_hose,
     note="pryzove koleno ze dna skrine dolu na hrdlo skrtici klapky (Pierburg, Rizeni_motoru), sepnute sponou "
          "(4); skrin se z klapky vysouva doprava (renaultbook). Tvar odhad",
     poruchy="Prasklá pryž nebo povolená spona: falešný vzduch za filtrem = MAP vidí jiný tlak, kolísavý "
             "volnoběh, chudá směs (P0171). Kontrola: pryž ohnout a hledat praskliny v záhybech.")
ring("Vzduchovy_filtr_spona_klapky", S, (0.43, 0.136, 0.60), 0.027, 0.012, 0.002, "Y", level=3,
     source=f"{RB_AIRBOX}; {RB_THROTTLE}",
     note="spona (4) drzici skrin filtru na skrtici klapce: odepnout (renaultbook). Typ spony neovereny",
     poruchy="Nedosednutá spona po sundání filtru = falešný vzduch, motor po opravě hůř jede. Kontrola: spona "
             "obepíná hrdlo klapky za jeho límcem.")

# Plenum + runners + flange (renaultbook intake manifold: throttle with accumulation chamber, gasket,
# bolts (12) to the rocker cover and (13) to the head, 6 Nm then 10 Nm, Loctite Frenetanch on the head bolts).
box("Sani_plenum", S, (0.40, -0.205, 0.50), (0.475, 0.062, 0.655), level=3, source=RB_INTAKE, mat=mats[S],
    bevel=0.022,
    note="plastove saci potrubi s komorou (accumulation chamber) vpredu u chladice; na levem konci skrtici "
         "klapka (9 Nm, nove tesneni), nahore MAP a teplota vzduchu, nese listu paliva, merku a VN kabely. "
         "Sundani (renaultbook): minus baterie, skrin filtru, hrdlo oleje, hadice odvetrani oleje, posilovace a par "
         "benzinu, konektory MAP, teploty vzduchu, vstrikovacu a klapky, privod paliva, VN kabely, lista, merka, "
         "svorka starteru, srouby k viku (12) a k hlave (13); montaz s novym tesnenim, 6 Nm a pak 10 Nm v poradi, "
         "srouby do hlavy s Loctite Frenetanch. Tvar odhad",
    poruchy="Netěsné těsnění sání nebo prasklé potrubí: falešný vzduch, kolísavé otáčky, chcípání při ubrání "
            "plynu, P0171. Kontrola: za běhu poslouchat syčení, opatrně stříkat čistič brzd na spoj - otáčky "
            "se změní = netěsnost.")
for i, y in enumerate(CYL_Y, 1):
    # runner 1 leaves the plenum inboard of the throttle body (Y >= 0.065) and only turns to its port behind it
    mid = [(0.40, 0.028, 0.620), (0.37, 0.048, 0.634), (0.348, y, 0.632)] if i == 1 else \
          [(0.40, y, 0.622), (0.365, y, 0.634)]
    tube(f"Sani_rameno_{i}", S, [(0.44, min(y, 0.025), 0.575)] + mid + [(0.336, y, 0.628)], 0.017,
         level=1, source=RB_INTAKE, mat=mats[S],
         note=f"saci rameno valce {i}: v nem tryska LPG (LPG_tryska_{i}) a nad vstupem do hlavy vstrikovac "
              "benzinu; tvar odhad")
box("Sani_priruba_hlava", S, (0.3225, -0.205, 0.600), (0.3375, 0.105, 0.655), level=2, source=RB_INTAKE,
    mat=mats[S], bevel=0.003, note="priruba saciho potrubi na hlave (srouby 13)")
box("Sani_tesneni", S, (0.3205, -0.205, 0.602), (0.3225, 0.105, 0.653), level=2, source=RB_INTAKE,
    mat=mat_rubber, note="tesneni saciho potrubi - po kazdem sundani nove; plochy odmastit (renaultbook)",
    poruchy="Staré nebo poškozené těsnění: falešný vzduch, P0171, kolísavý volnoběh.")
for k, y in enumerate((-0.19, -0.115, -0.04, 0.035, 0.095), 1):
    bolt(f"Sani_sroub_hlava_{k}", S, (0.3405, y, 0.645), "-X", 0.006, 0.03, af=0.010, level=2, source=RB_INTAKE,
         note="sroub saciho potrubi k hlave (13): 6 Nm, pak 10 Nm podle poradi, Loctite Frenetanch "
              "(renaultbook); pocet a M6/klic 10 odhad")
for k, y in enumerate((-0.14, -0.06, 0.01), 1):
    bolt(f"Sani_sroub_viko_{k}", S, (0.40, y, 0.718), "-Z", 0.006, 0.03, af=0.010, level=2, source=RB_INTAKE,
         note="sroub saciho potrubi k viku hlavy (12): 6 Nm, pak 10 Nm (renaultbook); pocet odhad")
tube("Sani_jazyk_viko", S, [(0.40, -0.15, 0.712), (0.40, 0.018, 0.712)], 0.006, smooth=False, mat=mats[S],
     level=2, source=RB_INTAKE, note="jazyk potrubi se srouby (12) k viku hlavy")
ring("Sani_tesneni_klapky", S, (0.43, 0.0635, 0.60), 0.024, 0.003, 0.006, "Y", level=2, source=RB_THROTTLE,
     mat=mat_rubber, note="tesneni mezi saci komorou a skrtici klapkou: po kazdem sundani nove (renaultbook)",
     poruchy="Netěsné: falešný vzduch za klapkou = vysoké/kolísavé otáčky, nejde adaptace klapky.")

# Fuel rail, injectors, supply quick connector (renaultbook: rail bolts (1) to the manifold, clamps (2),
# injectors (3), new seals and clips every time, 3.5 bar constant, 80-120 l/h, calibrate after refit).
tube("Palivova_lista", S, [(0.355, -0.205, 0.686), (0.355, 0.085, 0.686)], 0.009, smooth=False, mat=mat_metal,
     level=3, source=RB_FUEL,
     note="palivova lista, sroubovana k sacimu potrubi (1); tlak 3,5 bar staly, prutok 80-120 l/h (renaultbook). "
          "Sundani: minus baterie, skrin filtru, odpojit privod paliva (pozor, vytece benzin), konektory, "
          "srouby (1), lista se vstrikovaci vytahne",
     poruchy="Nízký tlak (slabé čerpadlo, ucpané sítko): bez výkonu pod zátěží na benzín. Kontrola: servis "
             "tlakoměrem Mot. 1311-01 na T-kus Mot. 1311-08 - 3,5 bar a stálý.")
for k, y in enumerate((-0.185, 0.040), 1):
    bolt(f"Palivova_lista_sroub_{k}", S, (0.355, y, 0.708), "-Z", 0.006, 0.04, af=0.010, level=2, source=RB_FUEL,
         note="sroub listy (1) k sacimu potrubi (renaultbook); M6 a klic 10 odhad")
    box(f"Palivova_lista_drzak_{k}", S, (0.345, y - 0.010, 0.676), (0.365, y + 0.010, 0.700), mat=mat_metal,
        level=1, note="oko listy pro sroub")
lathe("Palivova_lista_pripojka", S, [(0.0, 0.0), (0.009, 0.0), (0.009, 0.022), (0.0055, 0.022), (0.0055, 0.04),
                                     (0.0, 0.04)], (0.355, -0.205, 0.686), axis="-Y", level=3, source=RB_FUEL,
      mat=mat_plastic,
      note="rychlospojka privodu paliva na liste (renaultbook: odpojit privod od listy (7)); stisknout jazycky a "
           "stahnout, pod tlakem vytece benzin - hadr, zadny ohen",
      poruchy="Netěsná nebo nedocvaknutá rychlospojka: zápach benzínu, pokles tlaku. Kontrola: suchá, "
              "zacvaknutá (zatáhnout zpět).")
for i, y in enumerate(CYL_Y, 1):
    lathe(f"Vstrikovac_{i}", S, [(0.0, 0.0), (0.0035, 0.0), (0.0035, 0.008), (0.0065, 0.010), (0.0065, 0.030),
                                 (0.0085, 0.032), (0.0085, 0.050), (0.0065, 0.052), (0.0065, 0.064),
                                 (0.0, 0.064)], (0.350, y, 0.616), axis="Z", level=3, source=RB_FUEL,
          note=f"vstrikovac benzinu valce {i}: spicka v sacim kanale, horni O-krouzek v liste, drzen sponou (2); "
               "pri demontazi vzdy nove krouzky a spony, nezkouset primo 12 V, po montazi kalibrace diagnostikou "
               "(renaultbook). Na LPG ho LPG ECU vypina (signal jde pres svazek Landi Renzo)",
          poruchy="Ucpaný nebo netěsný: vynechává jeden válec na benzín (na LPG může jet dobře). Kontrola: za "
                  "volnoběhu šroubovák/stetoskop na tělo - stejné cvakání u všech čtyř; prohodit s jiným válcem "
                  "a sledovat, zda chyba (P0301-4) jde s ním.")
    ring(f"Vstrikovac_{i}_spona", S, (0.350, y, 0.672), 0.0085, 0.004, 0.0012, "Z", level=2, source=RB_FUEL,
         note=f"pojistna spona vstrikovace {i} v liste (2) - vzdy nova")
    box(f"Vstrikovac_{i}_zasuvka", S, (0.358, y + 0.003, 0.652), (0.372, y + 0.017, 0.668), mat=mat_plastic,
        level=1, source=RB_FUEL,
        note=f"elektricka zasuvka na tele vstrikovace {i}; zastrcka je Konektor_vstrikovace_{i} (Rizeni_motoru)",
        poruchy=CONN_PORUCHY)

# Petrol tank under the rear seat behind the floor step (Karoserie STEP_X -1.80), above the exhaust.
box("Palivova_nadrz", S, (-2.43, -0.25, 0.235), (-1.83, 0.47, 0.345), level=2, bevel=0.02,
    source=f"objem 50 l: {AD}; demontaz: {RB_TANK}; tvar odhad",
    note="nadrz pod zadni lavici za schodem podlahy; demontaz zespodu ve dvou lidech: prave zadni kolo, "
         "tepelny stit, srouby plniciho hrdla, matice a srouby nadrze, spustit (renaultbook)",
    poruchy="Nečistoty a voda na dně: ucpávají sítko čerpadla = bez výkonu na benzín, hlavně s málo benzínu "
            "(na LPG jezdí auto stále, benzín v nádrži stárne).")
box("Palivova_nadrz_kopule", S, (-2.30, -0.10, 0.344), (-1.90, 0.235, 0.366), level=2, bevel=0.008,
    source=f"objem 50 l: {AD}; tvar odhad", note="horni cast nadrze s hrdlem modulu cerpadla")
for k, x in enumerate((-2.37, -1.89), 1):
    box(f"Palivova_nadrz_pas_{k}", S, (x - 0.015, -0.27, 0.228), (x + 0.015, 0.49, 0.234), mat=mat_metal, level=1,
        source=RB_TANK, note="upinaci pas nadrze (renaultbook: matice a srouby nadrze; pas/konzole odhad)")
    for side, y in (("P", -0.27), ("L", 0.49)):
        bolt(f"Palivova_nadrz_sroub_{k}{side}", S, (x, y, 0.222), "Z", 0.008, 0.03, af=0.013, level=1,
             source=RB_TANK, note="sroub/matice drzeni nadrze; velikost odhad (M8, klic 13)")
box("Palivova_nadrz_tepelny_stit", S, (-2.43, -0.30, 0.226), (-1.86, -0.24, 0.229), mat=mat_metal, level=2,
    source=RB_TANK, note="tepelny stit nadrze nad vyfukem (renaultbook ho pri demontazi nadrze sundava)" + POLOHA)
# Filler pipe: from the flap down behind the right rear tyre (between the boot trim / wheel arch and the
# outer panel), then under the boot and rear floor above the axle to the tank (renaultbook: removal through
# the right rear wheel arch).
FILL = [(-2.975, -0.835, 0.79), (-3.035, -0.785, 0.765), (-3.05, -0.765, 0.70), (-3.05, -0.75, 0.42),
        (-2.95, -0.55, 0.405),
        (-2.78, -0.42, 0.405), (-2.45, -0.40, 0.400), (-2.40, -0.32, 0.33), (-2.39, -0.26, 0.30)]
tube("Plnici_trubka_benzin", S, FILL, 0.018, level=2, source=RB_TANK, mat=mat_hose,
     note="plnici trubka vpravo: od hrdla dolu za pravym zadnim kolem (mezi podbehem a vnejsim panelem, za "
          "oblozenim kufru), pod podlahou kufru a nad zadni naprava k nadrzi; drzena srouby hrdla, demontaz "
          "pres prave zadni kolo (renaultbook). Trasa odhad",
     poruchy="Prorezlá trubka nebo povolená hadice u nádrže: zápach benzínu po natankování.")
tube("Odvetrani_plnici_trubky", S, [(-2.25, -0.10, 0.366), (-2.30, -0.30, 0.40), (-2.45, -0.36, 0.425),
                                    (-2.80, -0.38, 0.43), (-2.98, -0.60, 0.43), (-3.035, -0.712, 0.43),
                                    (-3.035, -0.712, 0.745), (-3.03, -0.76, 0.775), (-2.99, -0.80, 0.78)], 0.004, mat=mat_hose,
     level=1, smooth=False,
     source=RB_TANK, note="vedeni par (2) z nadrze k hrdlu podel plnici trubky (renaultbook obrazek); trasa odhad")
cyl("Plnici_hrdlo_benzin", S, (-2.975, -0.84, 0.79), 0.025, 0.04, "Y", level=2, source=RB_TANK,
    mat=mat_metal, note="hrdlo benzinu pod dvirky nadrze vpravo vzadu, vedle plniciho ventilu LPG")
cyl("Plnici_hrdlo_vicko", S, (-2.975, -0.853, 0.79), 0.028, 0.012, "Y", level=1, source=RB_TANK,
    mat=mat_plastic, note="vicko benzinu (8)")

# Pump module (renaultbook: under the rear seat cushion, service hole plug (Car. 1363), connector, supply and
# return quick connectors, ring nut Mot. 1397, marks 9/10/11; Magneti Marelli MAM00157M = OE 172022377R,
# 3 bar, 80 l/h, Logan MCV II 1.2 LPG D4F 734).
cyl("Palivove_cerpadlo_modul", S, (-2.05, 0.15, 0.30), 0.058, 0.14, "Z", level=3,
    source=f"{RB_TANK}; {MM_MODULE}",
    note="modul cerpadla s plovakem a sitkem (OE 172022377R, Magneti Marelli MAM00157M: 3 bar, 80 l/h). "
         "Pristup: diagnostikou pripravit, minus baterie, sedak zadni lavice, odhrnout koberec, poklop (Car. 1363), "
         "konektor, privod a zpatecka, matice Mot. 1397, vytahnout opatrne (plovak); znacka 9 proti 11, matici "
         "dotahnout az 10 proti 11 (renaultbook)" + POLOHA,
    poruchy="Slábnoucí čerpadlo nebo ucpané sítko: na benzín bez výkonu pod zátěží a do kopce, chcípá; na LPG "
            "jede. Kontrola: po otočení klíčem 1-2 s bzučí; pojistka a relé Er3; konektor na modulu; plovák "
            "ohmmetrem (odpor se mění s polohou).")
lathe("Palivove_cerpadlo_matice", S, [(0.058, 0.0), (0.085, 0.0), (0.085, 0.012), (0.058, 0.012),
                                      (0.058, 0.0)], (-2.05, 0.15, 0.366), axis="Z", seg=32, level=3,
      source=RB_TANK, mat=mat_plastic,
      note="plastova prevlecna matice modulu (8): povolit/utahnout klicem Mot. 1397 (nebo opatrne paklici); "
           "hned po vytazeni modulu vratit na nadrz (renaultbook)")
lathe("Palivove_cerpadlo_tesneni", S, [(0.058, 0.0), (0.066, 0.0), (0.066, 0.005), (0.058, 0.005),
                                       (0.058, 0.0)], (-2.05, 0.15, 0.361), axis="Z", seg=32, level=2,
      source=RB_TANK, mat=mat_rubber, note="tesneni modulu (3/7) v hrdle nadrze",
      poruchy="Ztvrdlé těsnění: zápach benzínu v kabině pod zadní lavicí.")
box("Palivove_cerpadlo_zasuvka", S, (-2.065, 0.175, 0.378), (-2.035, 0.205, 0.3835), mat=mat_plastic, level=2,
    source=RB_TANK, note="zasuvka modulu; zastrcka = Konektor_palivove_cerpadlo (Rizeni_motoru)",
    poruchy=CONN_PORUCHY)
for nm, y, txt in (("privod", 0.12, "privod (5) k motoru"),
                   ("zpatecka", 0.09, "zpatecka (6) podle obrazku renaultbook; kam vede, neovereno")):
    lathe(f"Palivove_cerpadlo_pripojka_{nm}", S, [(0.0, 0.0), (0.008, 0.0), (0.008, 0.02), (0.005, 0.02),
                                                  (0.005, 0.03), (0.0, 0.03)], (-2.05, y, 0.378), axis="Z",
          level=3, source=RB_TANK, mat=mat_plastic,
          note=f"rychlospojka {txt}; uvolnit stisknutim (renaultbook: odpojit konektory vedeni)",
          poruchy="Netěsná: zápach benzínu, těžký start po odstání (tlak spadne).")
box("Poklop_cerpadla", S, (-2.14, 0.06, 0.437), (-1.96, 0.24, 0.449), mat=mat_metal, level=2, source=RB_TANK,
    note="servisni poklop (zatka) v podlaze pod sedakem zadni lavice (vypacit Car. 1363)")
cyl("Palivovy_filtr", S, (-2.05, 0.15, 0.25), 0.045, 0.03, "Z", mat=mat_filter, level=1,
    source=f"{RB_FUEL}; {RB_TANK}",
    note="sitko/filtr na saní cerpadla v modulu. Vnejsi palivovy filtr renaultbook u D4F neuvadi a dostupne "
         "navody 'vymena filtru Logan II' (Wix) popisuji filtr dieselu v pravem podbehu - u benzinu D4F tedy "
         "pravdepodobne jen v modulu (overit pohledem pod auto)",
    poruchy="Ucpané sítko (rez, nečistoty): ztráta výkonu na benzín pod zátěží. Mění se s modulem nebo samo.")
# Under-floor corridor on the right, outboard of the front side member (Y -0.47..-0.56) and inboard of the
# sill (Y -0.70): petrol Y -0.585, EVAP Y -0.600, LPG Y -0.620, LPG wires Y -0.645; under the front floor at
# Z 0.205 (floor underside 0.22), under the step wall (bottom Z 0.24), then up under the raised floor.
tube("Palivove_vedeni", S, [(-2.05, 0.12, 0.408), (-2.05, -0.05, 0.415), (-1.97, -0.30, 0.415),
                            (-1.91, -0.50, 0.35), (-1.87, -0.585, 0.25), (-1.83, -0.585, 0.205),
                            (-0.72, -0.585, 0.205), (-0.53, -0.585, 0.30), (-0.49, -0.585, 0.51), (-0.44, -0.45, 0.53),
                            (-0.36, -0.37, 0.55), (-0.10, -0.33, 0.62), (0.08, -0.30, 0.66), (0.25, -0.27, 0.668),
                            (0.33, -0.25, 0.684), (0.345, -0.245, 0.686)], 0.004, level=2, source=f"{RB_LINES}; {RB_FUEL}",
     mat=mat_fuelline, smooth=False,
     note="plastove vedeni prumer 8 mm (renaultbook: 8 nebo 10 mm) z modulu pod zadni podlahou nad vyfukem, "
          "pod prednim prahem vpravo vedle podelniku, v rohu u prepazky nahoru a podel prave strany motoru k "
          "rychlospojce listy; spoj nejmene 50 cm od katalyzatoru; rychlospojky Legris/Raymond se uvolnuji "
          "klestemi 8/10 mm (renaultbook). Trasa odhad",
     poruchy="Přiskřípnuté, odřené o karoserii nebo netěsná rychlospojka: ztráta tlaku, zápach benzínu.")

# EVAP: canister behind the right front wing (renaultbook: remove the right front wing), purge valve, hoses.
cyl("Absorber_par", S, (0.46, -0.745, 0.50), 0.05, 0.18, "Z", level=2, source=RB_EVAP,
    note="nadobka s aktivnim uhlim mezi vnitrnim a vnejsim pravym prednim blatnikem pred kolem (demontaz: "
         "sundat pravy predni blatnik, renaultbook)" + POLOHA,
    poruchy="Nasáklá benzínem (přeplňování nádrže): zápach, bohatá směs, těžký start po tankování.")
cyl("Ventil_odvetrani_absorberu", S, (0.467, -0.18, 0.69), 0.015, 0.034, "X", level=1, source=RB_EVAP,
    note="elektromagneticky ventil odvetrani absorberu (spina ECU), hadice do sani; zastrcka = "
         "Konektor_ventilu_absorberu (Rizeni_motoru)" + POLOHA,
    poruchy="Zaseknutý otevřený: bohatá směs, těžký start po tankování, kolísavý volnoběh.")
tube("Hadice_odvetrani_nadrze", S, [(-2.12, -0.20, 0.366), (-2.12, -0.22, 0.40), (-1.97, -0.32, 0.40),
                                    (-1.92, -0.52, 0.33), (-1.88, -0.60, 0.24), (-1.84, -0.60, 0.205),
                                    (-0.72, -0.60, 0.205), (-0.53, -0.60, 0.30), (-0.48, -0.60, 0.51),
                                    (-0.44, -0.44, 0.505), (0.38, -0.44, 0.505), (0.42, -0.575, 0.505),
                                    (0.43, -0.62, 0.40), (0.45, -0.70, 0.395), (0.46, -0.745, 0.395),
                                    (0.46, -0.745, 0.41)], 0.004, mat=mat_hose, level=1, source=RB_EVAP,
     smooth=False, note="vedeni par z nadrze do absorberu: pod podlahou vpravo, v motorovem prostoru nad podelnikem "
                        "a pod vnitrnim blatnikem zespodu do nadobky (trasa odhad)")
tube("Hadice_purge", S, [(0.44, -0.745, 0.59), (0.36, -0.70, 0.625), (0.34, -0.55, 0.645), (0.35, -0.42, 0.705),
                         (0.42, -0.24, 0.715), (0.45, -0.19, 0.70)], 0.004, mat=mat_hose, level=1,
     source=RB_EVAP, note="absorber -> ventil, nad kolem a pred vezi tlumice do motoroveho prostoru (trasa odhad)")
tube("Hadice_purge_sani", S, [(0.452, -0.18, 0.69), (0.448, -0.16, 0.668), (0.455, -0.14, 0.655)],
     0.004, mat=mat_hose, level=2, source=RB_INTAKE,
     note="ventil -> saci komora ('gasoline vapor ventilation pipe (4)' se odpojuje pri sundani sani)")
tube("Hadice_podtlak_posilovac", S, [(0.425, 0.012, 0.652), (0.41, 0.02, 0.705), (0.375, 0.06, 0.73), (0.35, 0.115, 0.735),
                                     (0.30, 0.20, 0.765),
                                     (0.0, 0.30, 0.71), (-0.20, 0.31, 0.70), (-0.33, 0.30, 0.72)], 0.007,
     mat=mat_hose, level=2, source=f"{RB_INTAKE}; {RB_EXHMAN}",
     note="podtlak ze saci komory do posilovace brzd (Podvozek); odpojuje se pri sundani sani (3) i svodu",
     poruchy="Prasklá hadice nebo zpětný ventil: tvrdý brzdový pedál a falešný vzduch = kolísavé otáčky, "
             "chcípání. Kontrola: za běhu syčení u hadice.")

# =================================================================================================
# LPG - factory Landi Renzo (Omegas generation): toroidal tank + multivalve in the spare-wheel well,
# filler under the fuel flap, 8/6 mm copper lines under the floor, reducer with solenoid on the body,
# 14 mm gas hose -> FL-ONE gas filter -> injector rail with pressure/temperature sensor -> 6 mm hoses ->
# nozzles M8 in the runners; LPG ECU with 56-way connector; switch on the console (Karoserie).
# =================================================================================================
S = "LPG"
TANK = (-3.20, 0.0, 0.36)
TR, Tr = 0.200, 0.100            # 600 x 200 mm toroid (STAKO 600/200/42: 42 l water, 33.6 l usable)
torus("LPG_nadrz", S, TANK, TR, Tr, level=2,
      source=f"rozmer 600 x 200, 42 l / 33,6 l uzitnych: {STAKO} (typova nadrz, OE neovereno); 32 l uzitnych: "
             f"{AD_LPG}; 34 l pod kufrem: {SE}; poloha: ROZHRANI.md",
      note="toroidni ocelova nadrz v jamce rezervy (pod podlahou kufru); plni se do 80 % (multiventil); "
           "drzena srouby skrz dno jamky",
      poruchy="Koroze zvenku (voda a sůl v jamce): Dacia u Loganu I měnila nádrže na své náklady; trhliny = "
              "únik plynu. Kontrola: zvednout podlahu kufru, jamka suchá, nádrž bez puchýřů rzi; štítek "
              "nádrže - životnost 10 let od výroby (pak výměna nebo revize podle předpisů).")
box("LPG_nadrz_stitek", S, (-3.43, -0.04, 0.42), (-3.42, 0.04, 0.45), mat=mat_metal, level=1,
    note="stitek nadrze: vyrobce, homologace, datum vyroby, objem - u desetileteho auta zkontrolovat datum")
for k, ang in enumerate((45, 135, 225, 315), 1):
    a = math.radians(ang)
    x, y = TANK[0] + 0.20 * math.cos(a), 0.20 * math.sin(a)
    box(f"LPG_nadrz_konzola_{k}", S, (x - 0.02, y - 0.02, 0.231), (x + 0.02, y + 0.02, 0.262), mat=mat_metal,
        level=1, source=STAKO, note="patka nadrze na dne jamky (sada: srouby s podlozkami a maticemi)")
    bolt(f"LPG_nadrz_sroub_{k}", S, (x, y, 0.268), "-Z", 0.010, 0.07, af=0.017, level=1, source=STAKO,
         note="sroub nadrze skrz dno jamky s velkou podlozkou zespodu; M10/klic 17 odhad",
         poruchy="Povolený: nádrž se v jamce posouvá, odírá vedení. Kontrola: dotažení, rez pod podložkou.")

# Multivalve in the hole of the toroid (internal type, flange on the inner wall), coil, level sender,
# gas-tight box over it with two vent hoses through the well floor.
MV = (TANK[0] + 0.07, 0.0, 0.395)
box("LPG_multiventil", S, (MV[0] - 0.035, -0.035, 0.36), (MV[0] + 0.035, 0.035, 0.43), mat=mat_metal, level=2,
    bevel=0.005, source=f"{AT02}; {OMEGAS}",
    note="multiventil na prirube v otvoru nadrze (6 sroubu): plneni Ø8 (M12x1) se zpetnym ventilem a "
         "stopkou plneni na 80 %, odber Ø6 (M10x1) s elektromagnetem a ventilem nadprutoku, ukazatel hladiny, "
         "pojistny ventil; typ (Landi Renzo/Tomasetto) neoveren. Pristup: kufr, podlaha, kryt" + POLOHA,
    poruchy="Nepřepne na LPG nebo škube a přepne na benzín: cívka odběru bez napětí (konektor ve vlhku jamky), "
            "ucpaný ventil nadprůtoku. Nejde natankovat / tankuje málo: stopka 80 % nebo zpětný ventil. "
            "Kontrola: jamka suchá, konektory suché, při zapnutém LPG cívka cvakne. Do ventilu samotného jen LPG "
            "servis.")
cyl("LPG_multiventil_civka", S, (MV[0] - 0.005, 0.0, 0.45), 0.016, 0.04, "Z", mat=mat_coil, level=2,
    source=AT02, note="civka elektromagnetu odberu 12 V, 11 W (AT02); stahuje se po povoleni matice nahore",
    poruchy="Přerušená cívka nebo zkorodovaný konektor: plyn neteče, LPG ECU hlásí chybu tlaku a přepne na "
            "benzín. Kontrola: ohmmetr na cívce ~13 Ω (12 V / 11 W, výpočet), při zapnutí LPG je magnetická.")
conn("LPG_konektor_multiventilu", S, (MV[0] - 0.005, 0.0, 0.482), size=(0.022, 0.016, 0.014), level=2,
     source=AT02, note="konektor civky multiventilu (AMP Superseal u toroidnich provedeni, AT02)")
cyl("LPG_snimac_hladiny", S, (MV[0] + 0.022, 0.025, 0.44), 0.012, 0.02, "Z", mat=mat_sensor, level=1,
    source=AT02, note="snimac hladiny (0-90 Ω) na multiventilu, signal na LED ukazatel u prepinace",
    poruchy="Ukazatel hladiny lže nebo bliká rezerva: snímač nebo konektor. Auto jezdí dál.")
conn("LPG_konektor_hladiny", S, (MV[0] + 0.022, 0.025, 0.462), size=(0.016, 0.014, 0.012), level=1)
lathe("LPG_kryt_multiventilu", S, [(0.0, 0.0), (0.105, 0.0), (0.105, 0.003), (0.098, 0.003), (0.098, 0.135),
                                   (0.0, 0.135)], (TANK[0], 0.0, 0.36), axis="Z", seg=32, level=1, source=STAKO,
      mat=mat_plastic,
      note="plynotesny kryt (vapour box) pres multiventil v otvoru nadrze; pod nim konektory a pripojky. "
           "Kryt se sunda po odklopeni podlahy kufru",
      poruchy="Netěsný kryt nebo vypadlá odvětrávací hadice: plyn by šel do kufru. Zápach plynu = přepnout na "
              "benzín, větrat, LPG servis.")
PX = TANK[0] + 0.03               # floor pass-through inside the hole of the toroid
box("LPG_pruchodka_podlahy", S, (PX - 0.03, -0.08, 0.210), (PX + 0.03, 0.08, 0.235), mat=mat_rubber, level=1,
    source=STAKO, note="pruchodka (ventilation sleeve) ve dne jamky: odvetrani krytu, plnici a odberne vedeni, "
                       "vodice")
for k, y in enumerate((-0.05, 0.05), 1):
    tube(f"LPG_odvetrani_krytu_{k}", S, [(PX - 0.015, y, 0.37), (PX - 0.015, y, 0.30), (PX - 0.015, y, 0.18)],
         0.010, mat=mat_hose, level=1, smooth=False, source=STAKO,
         note="odvetraci hadice krytu skrz pruchodku ve dne jamky pod vuz",
         poruchy="Ucpaná sněhem/blátem zespodu: kryt neodvětrává. Kontrola: konce hadic pod autem volné.")

# Filler valve next to the petrol neck under the fuel flap (Sandero 1.2 16V factory: se.pl). Its 8 mm line
# runs down behind the right rear wheel arch, outside the boot trim, then under the boot floor and the well.
lathe("LPG_plnici_hrdlo", S, [(0.0, 0.0), (0.020, 0.0), (0.020, 0.010), (0.013, 0.012), (0.013, 0.045),
                              (0.0, 0.045)], (-2.918, -0.856, 0.775), axis="Y", level=2,
      source=f"{SE}; Dvirka_nadrze (Karoserie)", mat=mat_metal,
      note="plnici ventil LPG pod dvirky nadrze vedle benzinoveho hrdla, s plastovou zatkou (se.pl, Sandero "
           "1.2 16V tovarni LPG); tankuje se pres adapter podle zeme" + POLOHA,
      poruchy="Špína nebo led ve ventilu: netěsní při tankování, nejde nasadit pistole. Kontrola: zátka na "
              "místě, ventil čistý.")
cyl("LPG_plnici_hrdlo_zatka", S, (-2.918, -0.859, 0.775), 0.016, 0.006, "Y", mat=mat_plastic, level=1, source=SE,
    note="plastova zatka plniciho ventilu")
tube("LPG_plnici_vedeni", S, [(-2.918, -0.811, 0.775), (-2.93, -0.792, 0.765), (-3.048, -0.792, 0.745),
                              (-3.048, -0.792, 0.43), (-2.99, -0.50, 0.43), (-2.89, -0.34, 0.43),
                              (-2.89, -0.34, 0.20), (-2.93, -0.29, 0.20), (-3.10, -0.10, 0.20), (PX, -0.03, 0.20), (PX, -0.03, 0.30),
                              (MV[0] - 0.035, -0.02, 0.38)], 0.004, mat=mat_copper, level=2, smooth=False,
     source=AT02,
     note="plnici vedeni Ø8 (M12x1 na multiventilu, AT02) od plniciho ventilu za oblozenim kufru mezi podbehem "
          "a vnejsim panelem dolu, pod podlahou kufru, pod dnem jamky a pruchodkou do krytu; trasa odhad",
     poruchy="Prorezlé nebo odřené: únik plynu při tankování.")
# Liquid-phase supply line Ø6 from the multivalve under the floor, right side, to the reducer.
LPG_LINE = [(MV[0] - 0.035, 0.02, 0.38), (PX, 0.03, 0.30), (PX, 0.03, 0.20), (-3.05, 0.0, 0.20),
            (-2.93, -0.27, 0.20), (-2.90, -0.32, 0.20), (-2.90, -0.32, 0.43), (-2.80, -0.30, 0.43), (-2.05, -0.30, 0.43),
            (-1.93, -0.62, 0.43), (-1.89, -0.62, 0.205), (-0.72, -0.62, 0.205), (-0.53, -0.62, 0.30),
            (-0.43, -0.62, 0.50), (-0.40, -0.52, 0.70), (-0.335, -0.45, 0.68)]
tube("LPG_vedeni", S, LPG_LINE, 0.003, mat=mat_copper, level=1, smooth=False, source=OMEGAS,
     note="medene vedeni kapalneho plynu Ø6 (vystup multiventilu M10x1): z jamky pod podlahou kufru, pod "
          "zvysenou zadni podlahou nad vyfukem a nadrzi benzinu, pod prednim prahem vpravo vedle podelniku a v "
          "rohu u prepazky nahoru k ventilu reduktoru; od vyfuku min. 150 mm (Landi Renzo). Trasa odhad",
     poruchy="Promáčknuté, prorezlé (sůl) nebo odřené o karoserii: málo plynu, škubání ve vysokých otáčkách; "
             "únik = zápach. Kontrola zespodu: vedení v příchytkách, bez rzi a odření.")
for k, (x, y, z) in enumerate(((-2.40, -0.30, 0.437), (-2.10, -0.30, 0.437), (-1.40, -0.62, 0.211),
                               (-1.00, -0.62, 0.211)), 1):
    box(f"LPG_vedeni_prichytka_{k}", S, (x - 0.01, y - 0.008, z - 0.005), (x + 0.01, y + 0.008, z + 0.005),
        mat=mat_plastic, level=1, note="plastova prichytka vedeni na karoserii (polohy odhad)")

# Reducer on the body behind the right strut tower (inboard of the brake line along the inner wing): Landi
# Renzo vaporizer with solenoid valve and liquid-phase filter, water heated, MAP compensation. Model LI10
# (filter OE 169198413R fits Logan/Sandero 1.2) or IG1 (Omegas handbook) - read the label.
RED = (-0.22, -0.45, 0.60)       # base centre, standing on the Z axis
lathe("LPG_reduktor", S, [(0.0, 0.0), (0.060, 0.0), (0.062, 0.010), (0.062, 0.050), (0.055, 0.062),
                          (0.045, 0.085), (0.0, 0.085)], RED, axis="Z", seg=32, level=1,
      source=f"{OMEGAS}; {LR_LI10}",
      note="reduktor-odparovac Landi Renzo (pravdepodobne LI10, jednostupnovy; Omegas prirucka: IG1 1870 g, "
           "0,95 bar nad sanim, pojistny ventil 3,5 bar). Prisroubovan ke karoserii (nikdy na motor) pod urovni "
           "horni hrany chladice, ohrivan kapalinou paralelne s topenim. Typ a misto overit stitkem" + POLOHA,
      poruchy="Když nedostává teplou vodu (vzduch v okruhu, málo kapaliny, ucpaná hadice), plyn se neodpaří a "
              "reduktor namrzá: škubání na LPG, hlavně v zimě a za mokra. "
              "Opotřebená membrána: kolísavý tlak. Kontrola: za běhu na LPG obě vodní hadice teplé, reduktor "
              "neorosený, nenamrzlý; hladina chladicí kapaliny.")
box("LPG_reduktor_drzak", S, (RED[0] + 0.050, RED[1] - 0.028, 0.662), (-0.07, RED[1] - 0.008, 0.672),
    mat=mat_metal, level=1, source=OMEGAS, note="plechovy drzak reduktoru na vezi tlumice (karoserie)")
for k, x in enumerate((RED[0] + 0.058, -0.085), 1):
    bolt(f"LPG_reduktor_sroub_{k}", S, (x, RED[1] - 0.018, 0.678), "-Z", 0.006, 0.025, af=0.010, level=1,
         source=OMEGAS, note=("sroub reduktoru do drzaku" if k == 1 else "sroub drzaku do veze tlumice") +
         " (M6/klic 10 odhad)")
cyl("LPG_elektromagneticky_ventil", S, (RED[0] - 0.08, RED[1], RED[2] + 0.08), 0.018, 0.036, "X",
    mat=mat_metal, level=2, source=f"{OMEGAS}; {LR_LI10}",
    note="elektromagneticky ventil na vstupu reduktoru s filtrem kapalne faze uvnitr (vlozka Ø34,7 x 20,6 mm, "
         "OE 169198413R, pro Logan/Sandero 1,2 Omegas); civka 12 V 11 W",
    poruchy="Ucpaný filtr kapalné fáze: na LPG škube pod zátěží, zhasíná, přepne na benzín. Výměna filtru "
            "60 000 km (roulez-serein) - jen LPG servis (plynová část).")
cyl("LPG_elektromagneticky_ventil_civka", S, (RED[0] - 0.08, RED[1], RED[2] + 0.115), 0.016, 0.035, "Z",
    mat=mat_coil, level=2, source=OMEGAS,
    note="civka ventilu reduktoru 12 V 11 W (Omegas IG1); LPG ECU ji spina spolu s civkou multiventilu",
    poruchy="Cívka bez napětí (konektor, vodič): plyn neteče = přepne na benzín. Kontrola: při zapnutém LPG "
            "šroubovák na matici cívky se přichytí; konektor suchý; odpor ~13 Ω.")
conn("LPG_konektor_ventilu", S, (RED[0] - 0.08, RED[1], RED[2] + 0.142), size=(0.020, 0.016, 0.012),
     note="konektor civky ventilu reduktoru")
cyl("LPG_reduktor_snimac_teploty", S, (RED[0] + 0.02, RED[1] + 0.03, RED[2] + 0.095), 0.007, 0.025, "Z",
    mat=mat_sensor, level=2, source=OMEGAS,
    note="snimac teploty vody reduktoru (Omegas: 4,7 kΩ NTC, konektor SICMA 2); podle nej LPG ECU prepina na "
         "plyn po zahrati" + POLOHA,
    poruchy="Vadný snímač nebo konektor: nepřepne na LPG, nebo přepne za studena = škubání a namrzání.")
conn("LPG_konektor_teploty_reduktoru", S, (RED[0] + 0.02, RED[1] + 0.03, RED[2] + 0.115),
     size=(0.014, 0.012, 0.010), level=2, source=OMEGAS, note="konektor SICMA 2 (Omegas)")
for nm, z, pts, txt in (
        ("privod", RED[2] + 0.065, [(-0.30, 0.0, 0.62), (-0.29, -0.20, 0.67), (-0.24, -0.36, 0.67)],
         "odbocka (T-kus) z privodu topeni do reduktoru"),
        ("odvod", RED[2] + 0.025, [(-0.30, -0.06, 0.60), (-0.26, -0.22, 0.62), (-0.20, -0.36, 0.625)],
         "z reduktoru zpet do vratne hadice topeni (T-kus)")):
    port = (RED[0] + (-0.02 if nm == "privod" else 0.02), RED[1] + 0.062, z)
    tube(f"LPG_hadice_chlazeni_{nm}", S, pts + [(port[0], port[1] + 0.03, z), port], 0.0115, mat=mat_hose,
         level=2, source=OMEGAS, note=txt + "; hadice 15/23 mm se sponami, paralelne s topenim (Omegas)",
         poruchy="Ucpaná, zalomená nebo zavzdušněná: reduktor studený, namrzá, škube na LPG. Kontrola: za "
                 "běhu obě hadice teplé.")
    ring(f"LPG_spona_chlazeni_{nm}", S, (port[0], port[1] + 0.012, z), 0.0115, 0.008, 0.0015, "Y", level=1,
         source=OMEGAS, note="spona vodni hadice reduktoru")
tube("LPG_hadicka_kompenzace", S, [(RED[0] - 0.02, RED[1] - 0.02, RED[2] + 0.085), (-0.12, -0.42, 0.72),
                                   (0.10, -0.43, 0.69), (0.30, -0.43, 0.69), (0.43, -0.25, 0.75),
                                   (0.425, -0.17, 0.752), (0.42, -0.13, 0.71), (0.42, -0.12, 0.66)], 0.005, mat=mat_hose, level=2, source=OMEGAS,
     note="kompenzacni (MAP) hadicka 5/10 mm reduktor -> saci komora (Omegas, trubka M)",
     poruchy="Prasklá nebo sesmeknutá: reduktor nedrží tlak nad sáním = chudá směs na LPG, falešný vzduch.")

# Gas phase: reducer -> 14 mm hose (<= 70 cm) -> FL-ONE filter -> 14 mm hose (<= 25 cm) -> rail.
# Mounted at increasing heights (reducer < filter < rail) so oil from the LPG does not settle in the rail.
FILT = (0.40, -0.33, 0.665)
tube("LPG_hadice_reduktor_filtr", S, [(RED[0] + 0.062, RED[1] + 0.01, RED[2] + 0.04), (-0.05, -0.415, 0.665),
                                      (0.10, -0.40, 0.70), (0.25, -0.375, 0.71), (0.315, -0.345, 0.70),
                                      (FILT[0] - 0.045, FILT[1], FILT[2])], 0.011,
     mat=mat_hose, level=2, source=OMEGAS,
     note="plynna faze, hadice 14/22 mm se sponami Clic-R, vnitrkem kolem veze tlumice (Omegas: max 70 cm "
          "reduktor-filtr)", poruchy="Netěsná spona: zápach plynu v motorovém prostoru.")
lathe("LPG_filtr", S, [(0.0, 0.0), (0.008, 0.0), (0.008, 0.012), (0.026, 0.016), (0.026, 0.074), (0.008, 0.078),
                       (0.008, 0.090), (0.0, 0.090)], (FILT[0] - 0.045, FILT[1], FILT[2]), axis="X", level=2,
      source=f"{OMEGAS}; {FLONE}; {RS}",
      note="filtr plynne faze Landi Renzo FL-ONE (tovarne u Dacie, OE 169191877R / 169193708R), vstup a vystup "
           "Ø14, vlozka 80 µm; tok zvenku dovnitr. Mezi reduktorem a rampou, max 25 cm od rampy (Omegas). "
           "Rozmer tela odhad" + POLOHA,
      poruchy="Zanesený olejem a nečistotou z plynu: na LPG škube pod zátěží a ve vyšších otáčkách, LPG ECU "
              "hlásí tlak a přepne na benzín, žlutá kontrolka 'Contrôler injection'. Výměna každých "
              "20 000 km / ročně (roulez-serein; piecesgpl uvádí 60 000) - levný díl, LPG servis.")
for k, dx in enumerate((-0.040, 0.040), 1):
    ring(f"LPG_spona_filtru_{k}", S, (FILT[0] + dx, FILT[1], FILT[2]), 0.008, 0.006, 0.0015, "X", level=2,
         source=OMEGAS, note="spona Clic-R hadice filtru (stahuje se klestemi)")
RAIL_Y = (-0.120, 0.030)
RAIL = (0.495, 0.700)          # x, z of the rail axis
tube("LPG_hadice_filtr_rampa", S, [(FILT[0] + 0.045, FILT[1], FILT[2]), (0.50, -0.31, 0.672),
                                   (0.528, -0.24, 0.69), (0.525, -0.175, 0.70), (0.505, RAIL_Y[0] - 0.04, 0.70)],
     0.011, mat=mat_hose, level=2, source=OMEGAS, note="filtr -> rampa, hadice 14/22 mm (max 25 cm)")
box("LPG_rampa_vstrikovacu", S, (RAIL[0] - 0.018, RAIL_Y[0] - 0.04, RAIL[1] - 0.017),
    (RAIL[0] + 0.018, RAIL_Y[1], RAIL[1] + 0.017), level=2, bevel=0.004, source=f"{OMEGAS}; {RS}",
    note="rampa 4 plynovych vstrikovacu Landi Renzo (~850 g, max 3 bar, peak & hold) na drzaku u saci komory, "
         "nad filtrem; vstup plynu z praveho konce" + POLOHA,
    poruchy="Zalepené vstřikovače (dehet z plynu, Landi Renzo citlivé na kvalitu plynu): prudké cukání na LPG, "
            "na benzín jede dokonale; nerovnoměrný chod za studena. Kontrola: na LPG za volnoběhu pravidelné "
            "cvakání; servis vyčistí nebo vymění rampu.")
for k, y in enumerate((RAIL_Y[0] - 0.02, RAIL_Y[1] - 0.02), 1):
    bolt(f"LPG_rampa_sroub_{k}", S, (RAIL[0], y, RAIL[1] - 0.023), "Z", 0.006, 0.02, af=0.010, level=2,
         source=OMEGAS, note="sroub M6 rampy do drzaku (Omegas: rampa ma 2 zavity M6)")
box("LPG_rampa_drzak", S, (RAIL[0] - 0.02, RAIL_Y[0] - 0.035, RAIL[1] - 0.023),
    (RAIL[0] + 0.02, RAIL_Y[1] - 0.005, RAIL[1] - 0.017), mat=mat_metal, level=1, source=OMEGAS,
    note="plechovy drzak rampy (ze sady) - uchyceni na sacim potrubi odhad")
cyl("LPG_snimac_tlaku", S, (RAIL[0] + 0.029, RAIL_Y[0] - 0.025, RAIL[1]), 0.011, 0.022, "X", mat=mat_sensor,
    level=2, source=f"{OMEGAS}; {RS}",
    note="snimac tlaku a teploty plynu na rampe ('capteur MAP' na rampe, roulez-serein; Omegas obr. 7 C)",
    poruchy="Vadný: pípání přepínače, nepřepne na plyn, nebo škube. Levný díl. Kontrola: konektor suchý.")
conn("LPG_konektor_snimace_tlaku", S, (RAIL[0] + 0.047, RAIL_Y[0] - 0.025, RAIL[1]), size=(0.014, 0.018, 0.014),
     level=2, source=OMEGAS)
inj_y = [RAIL_Y[0] + 0.02 + 0.04 * k for k in range(4)]     # injector positions A..D along the rail
for i, y in enumerate(CYL_Y, 1):
    yi = inj_y[4 - i]                                         # rail order 4-3-2-1 from the gas inlet end
    cyl(f"LPG_vstrikovac_{i}", S, (RAIL[0], yi, RAIL[1] + 0.032), 0.011, 0.030, "Z", mat=mats[S], level=2,
        source=OMEGAS, note=f"plynovy vstrikovac valce {i} v rampe (oznaceni A-D na vstrikovaci; A = valec s "
                            "modrymi vodici preruseni benzinu)" + POLOHA,
        poruchy="Zalepený nebo opotřebený: válec na LPG vynechává; vadná cívka - LPG ECU hlásí chybu.")
    conn(f"LPG_konektor_vstrikovace_{i}", S, (RAIL[0], yi, RAIL[1] + 0.055), size=(0.016, 0.014, 0.012),
         level=2, source=OMEGAS, note=f"konektor plynoveho vstrikovace {i} (svazek Omegas)")
    noz = (0.410, y - 0.012, 0.640)
    tube(f"LPG_hadicka_{i}", S, [(RAIL[0] - 0.018, yi, RAIL[1] - 0.008), (0.46, (yi + y) / 2, 0.712),
                                 (noz[0], noz[1], 0.712), (noz[0], noz[1], noz[2] + 0.016)], 0.0065, mat=mat_hose, level=2,
         source=OMEGAS, note=f"hadicka 6/13 mm vstrikovac -> tryska valce {i}; max 18 cm, rozdil delek max 2 cm",
         poruchy="Prasklá, ztvrdlá nebo sesmeklá: jeden válec na LPG vynechává (P0301-4 jen na plyn).")
    cyl(f"LPG_tryska_{i}", S, noz, 0.004, 0.024, "Z", mat=mat_metal, level=2, source=OMEGAS,
        note=f"tryska plynu v sacim ramenu valce {i}: zavit M8x1 do plastoveho potrubi s Al podlozkou, otvor "
             "Ø4, trn Ø6 pro hadicku (Omegas)" + POLOHA,
        poruchy="Uvolněná tryska v plastu: falešný vzduch; ucpaná: válec na LPG vynechává.")

# LPG ECU (Omegas: vertical on the body, away from heat and water, 56-way SICMA connector with lever).
box("LPG_ECU", S, (0.39, -0.66, 0.60), (0.42, -0.54, 0.72), level=1, bevel=0.004, source=OMEGAS,
    note="ridici jednotka LPG Landi Renzo Omegas (630-680 g, 8-16 V) svisle na karoserii vpravo vpredu mezi "
         "podbehem a chladicem (Omegas: svisle, dal od tepla a vody)" + POLOHA,
    poruchy="Voda v konektoru nebo špatná kostra: výpadky LPG, pípání a přepnutí na benzín (tři pípnutí = "
            "bezpečnostní režim). Diagnostiku čte jen software Landi Renzo (LPG servis).")
conn("LPG_konektor_ECU", S, (0.405, -0.60, 0.735), size=(0.025, 0.07, 0.03), level=2, source=OMEGAS,
     note="56pinovy konektor SICMA 2 s pakou zamku: packu uplne vytahnout, nasadit, packu zaklapnout (Omegas)")
box("LPG_pojistka", S, (0.395, -0.535, 0.735), (0.415, -0.515, 0.755), mat=mat_plastic, level=2, source=OMEGAS,
    note="drzak pojistky svazku LPG s nozovou pojistkou 20 A (Omegas)" + POLOHA,
    poruchy="Spálená nebo zkorodovaná pojistka: LPG nejde zapnout, přepínač nesvítí. Kontrola: vytáhnout, "
            "prohlédnout, změřit.")
HUB = [(0.405, -0.60, 0.752), (0.39, -0.52, 0.81), (0.25, -0.47, 0.815), (0.10, -0.43, 0.80),
       (0.0, -0.405, 0.76), (-0.12, -0.42, 0.72)]          # common path of the ECU branches inboard of the strut tower
tube("LPG_svazek", S, [(0.405, -0.60, 0.752), (0.43, -0.50, 0.775), (0.50, -0.30, 0.775), (0.525, -0.16, 0.77),
                       (0.525, 0.02, 0.77)], 0.006, mat=mat_harness, level=1, source=OMEGAS, smooth=False,
     note="svazek Omegas: ECU -> plynove vstrikovace, snimac na rampe; odbocky na benzinove vstrikovace "
          "(preruseni benzinu)",
     poruchy="Prodřený svazek nebo konektory: vynechávání na jednom palivu.")
tube("LPG_svazek_vstrikovace_benzin", S, [(0.525, 0.02, 0.77), (0.46, 0.0, 0.745), (0.40, -0.03, 0.74),
                                          (0.385, -0.11, 0.735)], 0.004, mat=mat_harness, level=1,
     source=OMEGAS,
     note="vetev preruseni benzinovych vstrikovacu (barvy zluta/zelena/cervena/modra s cernou podle valce)")
tube("LPG_svazek_reduktor", S, HUB + [(RED[0] - 0.08, RED[1] + 0.01, RED[2] + 0.155)], 0.004, mat=mat_harness,
     level=1, source=OMEGAS, smooth=False, note="vetev k civce ventilu a snimaci teploty reduktoru")
tube("LPG_svazek_multiventil", S, HUB + [(-0.30, -0.47, 0.70), (-0.46, -0.60, 0.55), (-0.53, -0.645, 0.30),
                                         (-0.72, -0.645, 0.205), (-1.89, -0.645, 0.205), (-1.95, -0.645, 0.425),
                                         (-2.05, -0.32, 0.425), (-2.80, -0.32, 0.425), (-2.91, -0.30, 0.42),
                                         (-2.91, -0.30, 0.195), (-2.95, -0.25, 0.195), (-3.10, -0.12, 0.195), (PX, -0.065, 0.195),
                                         (PX, -0.065, 0.36), (MV[0] - 0.005, -0.02, 0.482)], 0.004,
     mat=mat_harness, level=1, source=OMEGAS, smooth=False,
     note="vodice k civce multiventilu a snimaci hladiny podel vedeni plynu (trasa odhad)", poruchy=CONN_PORUCHY)
box("LPG_pruchodka_prepazky", S, (-0.60, -0.29, 0.60), (-0.565, -0.25, 0.64), mat=mat_rubber, level=1,
    note="pryzova pruchodka svazku LPG v prepazce (poloha odhad)",
    poruchy="Vypadlá průchodka: voda z motorového prostoru do kabiny podél svazku.")
tube("LPG_svazek_prepinac", S, HUB + [(-0.35, -0.30, 0.67), (-0.55, -0.27, 0.62), (-0.62, -0.27, 0.58),
                                      (-0.80, -0.175, 0.27), (-0.85, -0.175, 0.27), (-0.85, -0.175, 0.425),
                                      (-0.86, -0.10, 0.425), (-1.30, -0.10, 0.425), (-1.30, 0.04, 0.425)], 0.004,
     mat=mat_harness, level=1, source=OMEGAS, smooth=False,
     note="vodic k prepinaci LPG_prepinac (Karoserie/Interier) s LED hladiny: pruchodkou v prepazce, po podlaze "
          "pod kobercem k tunelu, pres tunel pod stredovou konzolou dozadu k prepinaci; trasa odhad")

# --- checks inside the package --------------------------------------------------------------------
dg = bpy.context.evaluated_depsgraph_get()


def mesh_volume(name):
    o = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_object(o, dg)
    v = bm.calc_volume()
    bm.free()
    return v


tank_l = (mesh_volume("Palivova_nadrz") + mesh_volume("Palivova_nadrz_kopule")) * 1000
lpg_l = mesh_volume("LPG_nadrz") * 1000
print(f"NADRZ objem {tank_l:.1f} l (auto-data 50 l); LPG {lpg_l:.1f} l geometricky (STAKO 42 l vody, 33,6 l "
      f"uzitnych; auto-data 32 l)")


def curve_len(name):
    sp = bpy.data.objects[name].data.splines[0]
    pts = [Vector(p.co[:3]) for p in sp.points]
    return sum((a - b).length for a, b in zip(pts, pts[1:]))


for nm, lim in (("LPG_hadice_reduktor_filtr", 0.70), ("LPG_hadice_filtr_rampa", 0.25)):
    print(f"DELKA {nm} {curve_len(nm):.2f} m (Omegas max {lim} m, ridici polygon)")
for i in range(1, 5):
    print(f"DELKA LPG_hadicka_{i} {curve_len(f'LPG_hadicka_{i}'):.3f} m (max 0.18)")

ours = [o for o in bpy.data.objects if o.type in {"MESH", "CURVE"}]
counts = {n: len(cols[n].all_objects) for n in SYSTEMS}
levels = {n: {lv: sum(1 for o in cols[n].all_objects if o.get("level") == lv) for lv in (1, 2, 3)}
          for n in SYSTEMS}
print("PALIVOLPG L3", counts, levels)

# --- save ------------------------------------------------------------------------------------------
c.save(os.path.join(ROOT, "parts", f"{PKG}_L3.blend"))


def render_view(path, centre, dist, view, lens=35, size=1100, only=None):
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_WORKBENCH"
    except TypeError:
        pass
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    hidden = []
    if only is not None:
        for ob in scene.objects:
            if ob.type in {"MESH", "CURVE"} and not only(ob) and not ob.hide_render:
                ob.hide_render = True
                hidden.append(ob)
    cam = bpy.data.objects.new("ViewCam", bpy.data.cameras.new("ViewCam"))
    scene.collection.objects.link(cam)
    d = Vector(view).normalized()
    cam.location = Vector(centre) + d * dist
    cam.rotation_euler = (Vector(centre) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.01
    scene.camera = cam
    scene.render.resolution_x = size
    scene.render.resolution_y = int(size * 0.7)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for ob in hidden:
        ob.hide_render = False


R = os.path.join(ROOT, "renders")
render_view(os.path.join(R, f"{PKG}_L3.png"), (-1.4, -0.2, 0.45), 4.8, (0.35, -1.0, 0.9), lens=30)
render_view(os.path.join(R, f"{PKG}_L3_sani.png"), (0.40, -0.05, 0.70), 0.85, (0.8, -0.9, 0.8))
no_box = lambda o: not o.name.startswith(("Vzduchovy_filtr", "Sani_snorchl"))  # noqa: E731
render_view(os.path.join(R, f"{PKG}_L3_lista_LPG_rampa.png"), (0.41, -0.07, 0.67), 0.55, (0.9, -0.5, 0.9),
            only=no_box)
render_view(os.path.join(R, f"{PKG}_L3_filtr_otevreny.png"), (0.26, -0.08, 0.80), 0.75, (0.4, -0.6, 1.0),
            only=lambda o: o.name != "Vzduchovy_filtr_viko" and not o.name.startswith("Vzduchovy_filtr_sroub"))
render_view(os.path.join(R, f"{PKG}_L3_reduktor.png"), (-0.20, -0.46, 0.65), 0.6, (0.35, 0.25, 1.0))
render_view(os.path.join(R, f"{PKG}_L3_nadrz_LPG.png"), (-3.15, -0.05, 0.38), 0.95, (0.3, -0.8, 1.0),
            only=lambda o: o.name != "LPG_kryt_multiventilu")
render_view(os.path.join(R, f"{PKG}_L3_nadrz_benzin.png"), (-2.05, 0.05, 0.32), 1.3, (0.4, -0.8, 0.8))

# =================================================================================================
# Context: load the whole car (other systems) next to our parts - clash check and context renders.
# Nothing is saved after this point.
# =================================================================================================
CAR = os.path.join(ROOT, "dacia-logan.blend")
if os.path.exists(CAR):
    mine = {o.name for o in ours}
    with bpy.data.libraries.load(CAR, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n not in mine]
    ctx = bpy.data.collections.new("Kontext")
    bpy.context.scene.collection.children.link(ctx)
    others = []
    for o in dst.objects:
        if o is None or o.type not in {"MESH", "CURVE"}:
            continue
        if o.get("system") in SYSTEMS:
            continue
        ctx.objects.link(o)
        others.append(o)
    dg = bpy.context.evaluated_depsgraph_get()

    def bvh(o):
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        verts = [mw @ v.co for v in me.vertices]
        polys = [list(p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
        if not polys:
            return None, None
        lo = Vector((min(v.x for v in verts), min(v.y for v in verts), min(v.z for v in verts)))
        hi = Vector((max(v.x for v in verts), max(v.y for v in verts), max(v.z for v in verts)))
        return BVHTree.FromPolygons(verts, polys), (lo, hi)

    ob = {o.name: bvh(o) for o in ours}
    ot = {o.name: bvh(o) for o in others}
    sysof = {o.name: o.get("system", "?") for o in others}
    clashes = []
    for a, (ta, ba) in ob.items():
        if ta is None:
            continue
        for b, (tb, bb) in ot.items():
            if tb is None:
                continue
            if any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
                continue
            if ta.overlap(tb):
                clashes.append((a, b, sysof[b]))
    for a, b, s in sorted(clashes):
        print(f"KOLIZE {a} x {b} ({s})")
    print(f"KOLIZE celkem {len(clashes)}")
    hide = lambda o: o.get("system") not in ("Karoserie", "Skla", "Interier", "Osvetleni")  # noqa: E731
    render_view(os.path.join(R, f"{PKG}_L3_kontext_motor.png"), (0.25, -0.15, 0.62), 1.35, (0.9, -0.9, 0.9),
                only=hide)
    render_view(os.path.join(R, f"{PKG}_L3_kontext_spodek.png"), (-1.6, -0.25, 0.30), 3.2, (0.25, -0.6, -0.7),
                lens=30, only=hide)
    render_view(os.path.join(R, f"{PKG}_L3_kontext_kufr.png"), (-3.15, -0.1, 0.40), 1.6, (-0.4, -0.7, 1.0),
                only=lambda o: o.get("system") not in ("Skla", "Interier") and o.name not in (
                    "Podlaha_kufru", "Vyklopne_dvere", "Oblozeni_kufru", "Strecha"))
