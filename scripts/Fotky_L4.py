"""L4: corrections from photos of the real car (photos/IMG_20261220_*.jpg, taken 2026-12-20).

assemble.py calls apply() after the L3 packages are appended and before the file is saved,
so every rebuild keeps these corrections. Each changed or new part gets level 4 and the
photo it comes from in `source`. Where a photo only confirms or contradicts a part without
fixing it, the part keeps its level and gets a note (`foto_L4`).

Scale for photo measurements: battery Bosch S5 A08 (278 mm long) in IMG_..121331 and the
engine cover width in IMG_..121217 / 121324. Accuracy about +-2 cm.

Run alone on an assembled file:
  blender -b dacia-logan.blend --python scripts/Fotky_L4.py -- --save
"""
import math
import os
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402

DATE = "2026-12-20"
P = {  # photo ids -> file names (photos/)
    "kryt_zepredu": "IMG_20261220_121224011.jpg",
    "kryt_zboku": "IMG_20261220_121324518.jpg",
    "prostor_zepredu": "IMG_20261220_121331008_HDR.jpg",
    "prostor_vpravo": "IMG_20261220_121240620.jpg",
    "snorchl": "IMG_20261220_121226224.jpg",
    "sani_vzadu": "IMG_20261220_121259978.jpg",
    "baterie": "IMG_20261220_121205514_HDR.jpg",
    "posilovac": "IMG_20261220_121228542_HDR.jpg",
    "ecu": "IMG_20261220_121213934_HDR.jpg",
    "pojistky": "IMG_20261220_121217009_HDR.jpg",
    "vyfuk_vzadu": "IMG_20261220_121308559.jpg",
    "klima": "IMG_20261220_121233167_HDR.jpg",
    "strecha": "IMG_20261220_121042454_HDR.jpg",
    "tazne": "IMG_20261220_121108573_HDR.jpg",
}


def src(*keys):
    return "fotka " + ", ".join(f"photos/{P[k]}" for k in keys) + f" ({DATE})"


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def mat_of(name, fallback):
    o = bpy.data.objects.get(name)
    if o and o.data and getattr(o.data, "materials", None) and len(o.data.materials):
        return o.data.materials[0]
    return c.material(fallback)


def remove(*names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)


def col_of(name, default):
    o = bpy.data.objects.get(name)
    return o.users_collection[0] if o else bpy.data.collections[default]


def note(name, text):
    o = bpy.data.objects.get(name)
    if o:
        o["foto_L4"] = text


def prism(name, outline, z0, z1, col, mat, bevel=0.0):
    """Vertical extrusion of an XY outline (counter-clockwise), from z0 to z1."""
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, z0)) for x, y in outline]
    top = [bm.verts.new((x, y, z1)) for x, y in outline]
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = c.mesh_from_bmesh(name, bm, col, mat)
    if bevel:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 2
        m.limit_method = "ANGLE"
    return o


# ------------------------------------------------------------------ air filter housing
# The housing is the big black "engine cover": about 380 x 270 mm, front edge with a notch
# for the dipstick, a raised step in the rear left corner (+Y, over the gearbox end).
AF_X = (0.085, 0.355)          # rear, front edge
AF_Y = (-0.180, 0.200)         # right (timing side, oil filler just outside), left
NOTCH_Y = (-0.130, -0.010)
NOTCH_D = 0.045
AF_Z = (0.765, 0.800, 0.855)   # tray bottom, split line, cover top
STEP = ((0.085, 0.235), (0.115, 0.200), 0.028)   # x range, y range, extra height


def outline(inset=0.0):
    x0, x1 = AF_X[0] + inset, AF_X[1] - inset
    y0, y1 = AF_Y[0] + inset, AF_Y[1] - inset
    n0, n1 = NOTCH_Y[0] - inset, NOTCH_Y[1] + inset
    xn = x1 - NOTCH_D
    ch = 0.03   # chamfered front corners
    return [(x0, y0), (x1 - ch, y0), (x1, y0 + ch), (x1, n0), (xn, n0 + 0.02), (xn, n1 - 0.02), (x1, n1),
            (x1, y1 - ch), (x1 - ch, y1), (x0, y1)]


def air_filter():
    S = "Palivo_Sani"
    col = col_of("Vzduchovy_filtr_viko", S)
    m_box = mat_of("Vzduchovy_filtr_viko", S)
    m_el = mat_of("Vzduchovy_filtr_vlozka", S)
    m_bolt = mat_of("Vzduchovy_filtr_sroub_1", S)
    remove("Vzduchovy_filtr_skrin", "Vzduchovy_filtr_viko", "Vzduchovy_filtr_vlozka", "Vzduchovy_filtr_vlozka_ram",
           *[f"Vzduchovy_filtr_sroub_{i}" for i in range(1, 7)])
    s = src("kryt_zepredu", "kryt_zboku", "prostor_zepredu")
    o = prism("Vzduchovy_filtr_skrin", outline(), AF_Z[0], AF_Z[1], col, m_box, bevel=0.004)
    c.tag(o, S, 4, s, "spodni dil skrine filtru; obrys a rozmer podle fotek (~380 x 270 mm, +-2 cm), vyska odhad")
    o = prism("Vzduchovy_filtr_viko", outline(), AF_Z[1], AF_Z[2], col, m_box, bevel=0.008)
    c.tag(o, S, 4, s, "viko filtru = velky cerny kryt pres cely motor; vpredu vyrez pro merku oleje, "
          "olejove hrdlo je vpravo mimo kryt. Svicky a civka jsou pod nim.")
    (xs, ys, h) = STEP
    o = prism("Vzduchovy_filtr_viko_vystupek", [(xs[0], ys[0]), (xs[1], ys[0]), (xs[1] + 0.02, ys[1]), (xs[0], ys[1])],
              AF_Z[2] - 0.005, AF_Z[2] + h, col, m_box, bevel=0.006)
    c.tag(o, S, 4, s, "vyvyseny roh vlevo vzadu (nad koncem u prevodovky); nejspis kanal k vystupu vzduchu, vnitrek odhad")
    o = prism("Vzduchovy_filtr_vlozka", outline(0.025), AF_Z[1] - 0.012, AF_Z[1] + 0.026, col, m_el)
    c.tag(o, S, 1, s, "filtracni vlozka uvnitr; tvar odhad podle obrysu skrine",
          "zanesena vlozka = mene vzduchu, horsi vykon")
    o = c.cylinder("Vzduchovy_filtr_sroub_1", (AF_X[0] + 0.012, AF_Y[0] + 0.014, AF_Z[1] + 0.006), 0.006, 0.014,
                   col, m_bolt, axis="Z", segments=12)
    c.tag(o, S, 4, src("sani_vzadu"), "sroub Torx viditelny na fotce v rohu vpravo vzadu; dalsi sroubky na fotkach nejsou videt, "
          "pocet a mista ostatnich nezname")
    # snorkel enters the front face left of the dipstick notch
    neck = bpy.data.objects.get("Vzduchovy_filtr_hrdlo_snorchlu")
    if neck:
        lo, hi = bbox(neck)
        ctr = (lo + hi) / 2
        neck.matrix_world = Matrix.Translation(Vector((AF_X[1] + 0.012, 0.055, 0.785)) - ctr) @ neck.matrix_world
        neck["level"] = 4
        neck["source"] = src("snorchl", "prostor_zepredu")
    m_sn = mat_of("Sani_snorchl", S)
    remove("Sani_snorchl")
    o = c.tube("Sani_snorchl", [(0.676, -0.11, 0.716), (0.62, -0.06, 0.70), (0.53, 0.02, 0.69), (0.45, 0.05, 0.70),
                                (0.39, 0.055, 0.745), (0.355, 0.055, 0.78)], 0.032, col, m_sn)
    c.tag(o, S, 4, src("snorchl", "prostor_zepredu"),
          "vroubkovana hadice od nasavani za maskou do predni steny skrine vlevo od merky; trasa uprostred odhad",
          "trhlina nebo spadla hadice = nasavani neměřeného vzduchu, sníh a voda do filtru")


# ------------------------------------------------------------------ dipstick
def dipstick():
    dy = -0.09 - (-0.19)
    for n in ("Merka_oleje", "Merka_oleje_rukojet"):
        o = bpy.data.objects.get(n)
        if o:
            o.matrix_world = Matrix.Translation((-0.08, dy, 0.0)) @ o.matrix_world
            o["level"] = 4
            o["source"] = src("kryt_zepredu", "prostor_zepredu")
            o["foto_L4"] = "zluta rukojet ve vyrezu predni hrany krytu, asi 9 cm od praveho kraje; trubka dole posunuta s ni (odhad)"


# ------------------------------------------------------------------ battery
def battery():
    """Bosch S5 A08 (70 Ah AGM, 278 x 175 x 190) lying across the car, plus pole to the engine side."""
    E = bpy.data.collections["Elektrika"]
    base = bpy.data.objects["Baterie"]
    lo, hi = bbox(base)
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    group = []
    for o in E.all_objects:
        if o.type != "MESH":
            continue
        a, b = bbox(o)
        if a.x > 0.40 and b.x < 0.66 and a.y > 0.39 and b.y < 0.62 and a.z > 0.48 and b.z < 0.78:
            group.append(o)
    plus = next((o for o in group if "plus" in o.name.lower()), None)
    ang = math.pi / 2
    if plus is not None:
        p = (sum(bbox(plus), Vector()) / 2)
        y_after = cy + (p.x - cx) * math.sin(ang)
        if y_after > cy:
            ang = -ang
    piv = Vector((cx, cy, 0.0))
    R = Matrix.Translation(piv) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation(-piv)
    Sy = Matrix.Translation(piv) @ Matrix.Diagonal((1.0, 0.278 / 0.207, 1.0, 1.0)) @ Matrix.Translation(-piv)
    for o in group:
        o.matrix_world = Sy @ R @ o.matrix_world
    s = src("baterie", "prostor_zepredu")
    base["level"] = 4
    base["source"] = s
    base["note"] = ("Bosch S5 A08 (0 092 S5A 080), 12 V 70 Ah AGM, 278 x 175 x 190 mm; lezi delsi stranou napric autem, "
                    "plus (cervena krytka) na strane k motoru. Rozmery z katalogu Bosch, typ a orientace z fotky.")
    for o in group:
        if o is not base:
            o["foto_L4"] = "otoceno s baterii o 90 st a natazeno na 278 mm; tvar puvodni"
    for n in ("Kabel_baterie_minus", "Kabel_plus_pojistkova_skrin"):
        note(n, "kabel neprepojen na novou polohu polu baterie (fotka ukazuje plus na strane k motoru)")


# ------------------------------------------------------------------ power steering reservoir
def ps_reservoir():
    o = bpy.data.objects.get("Nadobka_posilovace")
    if not o:
        return
    lo, hi = bbox(o)
    ctr = (lo + hi) / 2
    new = Vector((0.367, 0.312, 0.630))   # 2. kolo: z triangulace fotek 32, 35 (kamery/ba.json)
    o.matrix_world = Matrix.Translation(new - ctr) @ o.matrix_world
    o["level"] = 4
    o["source"] = src("posilovac", "baterie")
    o["note"] = "kulata nadobka oleje posilovace rizeni vlevo vpredu pred baterii, nize nez baterie (fotka); vyska odhad"
    h = bpy.data.objects.get("Hadice_posilovace_sani")
    if h and h.type == "CURVE":
        if h.data.splines and len(h.data.splines[0].points) > 1:
            sp = h.data.splines[0]
            pts = [Vector(p.co[:3]) for p in sp.points]
        elif h.data.splines:
            pts = [Vector(p.co) for p in h.data.splines[0].bezier_points]
        else:
            pts = []
        mw = h.matrix_world
        if len(pts) >= 2:
            a, b = mw @ pts[0], mw @ pts[-1]
            pump = a if (a - ctr).length > (b - ctr).length else b
        else:
            pump = Vector((0.40, -0.23, 0.60))   # pump end of the old hose (bbox)
        m = h.data.materials[0] if h.data.materials else None
        col = h.users_collection[0]
        remove("Hadice_posilovace_sani")
        t = c.tube("Hadice_posilovace_sani", [(new.x + 0.01, new.y - 0.02, new.z - 0.06), (0.42, 0.24, 0.48),
                                              (0.50, 0.10, 0.43), (0.55, -0.10, 0.44), tuple(pump)], 0.009, col, m)
        c.tag(t, "Rizeni", 1, src("posilovac", "prostor_zepredu"),
              "sani hadice z nadobky vlevo vpredu pres predek motoru k cerpadlu vpravo; trasa odhad")


# ------------------------------------------------------------------ A/C
def aircon():
    col = bpy.data.collections["Chlazeni"]
    m_al = c.material("Klima_hlinik", (0.72, 0.73, 0.75, 1.0), metallic=0.8, roughness=0.35)
    m_h = c.material("Klima_hadice", (0.06, 0.06, 0.06, 1.0))
    o = c.cylinder("Klimatizace_vysousec", (0.195, -0.395, 0.68), 0.028, 0.13, col, m_al, axis="Z")
    c.tag(o, "Chlazeni", 4, src("prostor_vpravo", "klima"),
          "auto MA klimatizaci: hlinikova lahev (vysousec / filtr chladiva, Renault 92 45 42 ...) svisle mezi "
          "expanzni nadrzkou a motorem; poloha +-3 cm",
          "netesnost = klimatizace nechladi; plneni podle stitku na pojistkove skrini")
    t = c.tube("Klimatizace_potrubi_nizke", [(0.195, -0.395, 0.62), (0.22, -0.36, 0.52), (0.35, -0.30, 0.42),
                                             (0.42, -0.27, 0.36)], 0.009, col, m_h)
    c.tag(t, "Chlazeni", 1, src("klima", "prostor_vpravo"),
          "hadice s hlinikovymi koncovkami dolu ke kompresoru vpravo vpredu na motoru; kompresor neni vymodelovany")
    t = c.tube("Klimatizace_potrubi_k_vyparniku", [(0.195, -0.395, 0.745), (0.15, -0.36, 0.80), (0.0, -0.33, 0.80),
                                                   (-0.30, -0.33, 0.76)], 0.008, col, m_al)
    c.tag(t, "Chlazeni", 1, src("prostor_vpravo"), "trubky klimatizace k prepazce (vyparnik v kabine); trasa odhad")


# ------------------------------------------------------------------ roof bars and tow bar
def exterior():
    K = bpy.data.collections["Karoserie"]
    m_bar = c.material("Pricne_tyce", (0.12, 0.12, 0.13, 1.0), metallic=0.3, roughness=0.5)
    m_st = c.material("Tazne_ocel", (0.08, 0.08, 0.08, 1.0), metallic=0.6, roughness=0.4)
    for i, x in enumerate((-1.55, -2.45), 1):
        o = c.box(f"Pricna_tyc_{i}", (x, 0.0, 1.565), (0.065, 1.06, 0.025), K, m_bar, bevel=0.008)
        c.tag(o, "Karoserie", 4, src("strecha"), "pricny stresni nosic na podelnych lištach; poloha podel auta odhad +-15 cm")
        for s in (1, -1):
            f = c.box(f"Pricna_tyc_{i}_patka_{'L' if s > 0 else 'P'}", (x, s * 0.52, 1.545), (0.08, 0.04, 0.05), K, m_bar)
            c.tag(f, "Karoserie", 1, src("strecha"), "patka pricne tyce na lište")
    o = c.box("Tazne_zarizeni_nosnik", (-3.52, 0.0, 0.335), (0.30, 0.06, 0.05), K, m_st)
    c.tag(o, "Karoserie", 1, src("tazne"), "nosnik tazneho pod zadnim naraznikem; rozmery odhad")
    o = c.tube("Tazne_zarizeni_krk", [(-3.62, 0.0, 0.335), (-3.70, 0.0, 0.34), (-3.74, 0.0, 0.38), (-3.745, 0.0, 0.405)],
               0.014, K, m_st)
    c.tag(o, "Karoserie", 4, src("tazne"), "tazne zarizeni s koulí pod zadnim naraznikem (fotka zezadu); tvar krku odhad")
    b = bpy.data.objects.new("Tazne_zarizeni_koule", bpy.data.meshes.new("Tazne_zarizeni_koule"))
    K.objects.link(b)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.025)
    bm.to_mesh(b.data)
    bm.free()
    b.location = (-3.745, 0.0, 0.43)
    b.data.materials.append(m_st)
    c.tag(b, "Karoserie", 4, src("tazne"), "koule 50 mm")


# ------------------------------------------------------------------ notes: confirmed / contradicted
def notes():
    for n in ("ECU", "Konektor_ECU_A", "Konektor_ECU_B"):
        note(n, "fotka photos/IMG_20261220_121213934_HDR.jpg: hlinikova ECU motoru je vlevo za baterii; poloha v modelu sedi zhruba (+-5 cm)")
    note("Pojistkova_skrin_motor_viko", "fotka photos/IMG_20261220_121217009_HDR.jpg: skrin sedi vlevo pred vezi tlumice vedle baterie")
    note("Svetlomet_P", "fotky photos/IMG_20261220_121351646_HDR.jpg (stitek TYC H4, E4 24082) a 121331008_HDR.jpg: pravy svetlomet je nahradni TYC (L4_Karoserie)")


# ------------------------------------------------------------------ intake to the rear, exhaust to the front
# Decision 2026-12-20 without a side/bottom photo. Photos IMG_..121259978 and 121224011 show behind the
# cover, at the bulkhead, a cross tube with a Delphi connector at its right end (MAP sensor), a silver
# throttle body with clamp at its left end, and the four BERU leads clipped over it. The model's front
# intake has exactly that layout (MAP at -Y, throttle at +Y), only on the wrong side; renaultbook says
# the HT leads clip onto the intake manifold; the raised rear-left corner of the air box sits right
# above the throttle. The lambda sensor seen at the bulkhead (IMG_..121308559) is taken to be the lower
# one on the down pipe. So everything on the intake and exhaust sides is mirrored across the head
# centre plane (x = 0.22, head x 0.12-0.32).
X_MID = 0.22
MIRROR = Matrix(((-1, 0, 0, 2 * X_MID), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
SWAP = re.compile(
    r"^(Sani_(?!snorchl|vstup_mrizka|vzduchu_topeni)|Vstrikovac_|LPG_rampa|LPG_vstrikovac_|LPG_konektor_vstrikovace_|"
    r"LPG_svazek_vstrikovace|Konektor_vstrikovace_|RM_Vetev_vstrikovace_|Svazek_vstrikovace|Skrtici_klapka|"
    r"Konektor_skrtici_klapky|RM_Sroub_skrtici_klapky_|Svazek_k_skrtici_klapce|Snimac_tlaku_sani|Konektor_MAP|"
    r"RM_Sroub_MAP|Svazek_k_MAP|Snimac_teploty_vzduchu|Konektor_teploty_vzduchu|Svazek_k_teplote_vzduchu|"
    r"Ventil_odvetrani_absorberu|Hadice_purge_sani|Vzduchovy_filtr_spona_klapky|"
    r"Vahadlo_|Osa_vahadel_|Ventily_(sani|vyfuk)_|Serizovaci_srouby_|"
    r"Kabel_VN_|Drzak_kabelu_VN|"
    r"Vyfukove_svody|Vyfuk_matice_svodu|Tepelny_stit_svodu|Katalyzator|Priruba_katalyzatoru|"
    r"Vyfuk_tesnici_krouzek_katalyzatoru|Vyfuk_navarek_lambda_horni|Lambda_horni|Konektor_lambda_horni|"
    r"RM_Drzak_konektoru_lambda_horni|RM_Spona_kabelu_lambda_horni|Kabel_lambda_horni|Svazek_k_lambda_horni)")
SWAP_SRC = ("rozhodnuti 2026-12-20 z fotek photos/IMG_20261220_121259978.jpg, 121224011.jpg (potrubi s MAP a klapkou "
            "u prepazky, pres nej kabely VN) a renaultbook (kabely VN jsou zacvaknute na sacim potrubi); "
            "fotka zboku/zespodu chybi")


# POZOR (2026-12-25): tohle prohozeni bylo z velke casti chybne. Vyfuk a ventily vraci dozadu scripts/L4_Vyfuk.py,
# vzadu zustava jen sberna cast saciho potrubi. L4_Motor a L4_Sani pocitaji s polohami po prohozeni, proto se nemaze.
def swap_intake_exhaust():
    moved = []
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "CURVE") and SWAP.match(o.name):
            lo, hi = bbox(o)
            if hi.x < -0.45 or lo.x > 0.75:
                continue
            o.matrix_world = MIRROR @ o.matrix_world
            o["foto_L4"] = "zrcadleno pres stred hlavy: sani je vzadu u prepazky, vyfuk vpredu u chladice. " + SWAP_SRC
            moved.append(o.name)
    for n in ("Sani_plenum", "Skrtici_klapka", "Vyfukove_svody", "Katalyzator"):
        o = bpy.data.objects.get(n)
        if o:
            o["level"] = 4
            o["source"] = SWAP_SRC
    # brake booster vacuum hose: only its plenum end moves
    h = bpy.data.objects.get("Hadice_podtlak_posilovac")
    if h and h.type == "CURVE":
        for sp in h.data.splines:
            for p in sp.points:
                if p.co[0] > 0.33:
                    p.co[0] = 2 * X_MID - p.co[0]
        h["foto_L4"] = "konec u sacího potrubi presunut dozadu se sanim"
    S = "Palivo_Sani"
    col = col_of("Vzduchovy_filtr_viko", S)
    o = c.tube("Vzduchovy_filtr_vystup", [(0.115, 0.165, 0.775), (0.06, 0.168, 0.72), (0.015, 0.155, 0.64),
                                          (0.01, 0.138, 0.60)], 0.028, col, mat_of("Sani_snorchl", S))
    c.tag(o, S, 2, SWAP_SRC, "vystup ze skrine filtru (vyvyseny roh vlevo vzadu) dolu ke skrtici klapce; tvar odhad")
    # down pipe from the front catalyst under the engine to the flexible joint
    V = col_of("Katalyzator", "Vyfuk")
    m = mat_of("Katalyzator", "Vyfuk")
    lo, hi = bbox(bpy.data.objects["Katalyzator"])
    top = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    o = c.tube("Vyfuk_svodove_potrubi", [tuple(top), (top.x - 0.01, top.y, 0.26), (0.25, -0.05, 0.20), (0.13, -0.04, 0.205),
                                         (0.068, -0.012, 0.243)], 0.024, V, m)
    c.tag(o, "Vyfuk", 1, SWAP_SRC, "trubka od katalyzatoru vpredu pod motorem dozadu k pruzne spojce; trasa odhad",
          "dira nebo prasknuta trubka = hlucny vyfuk, spatna hodnota dolni lambda sondy")
    for n in ("Lambda_dolni", "Vyfuk_navarek_lambda_dolni"):
        o = bpy.data.objects.get(n)
        if o:
            o.matrix_world = Matrix.Translation((0.13, 0.0, -0.13)) @ o.matrix_world
            o["foto_L4"] = ("dolni sonda za katalyzatorem, posunuta na svodove potrubi pod motorem; na fotce "
                            "photos/IMG_20261220_121308559.jpg je videt u prepazky. Kabel neprepojen.")
    print("SWAP", len(moved), "dilu")


# ------------------------------------------------------------------ 2nd round: positions measured from several photos
# Cameras of the photos were solved together (scripts/Kamery_fotky.py, kamery/body.json -> kamery/ba.json):
# camera of photo 33 fitted to the body and strut tops, the other cameras and the marked points solved jointly,
# battery taken as a rigid 278 x 175 mm box. Mean reprojection error about 29 px (1-2 cm at that distance).
MEAS_SRC = "triangulace z fotek 19, 28, 30-35 (kamery/ba.json, " + DATE + ")"


def _move(names, delta, why):
    d = Vector(delta)
    for n in names:
        o = bpy.data.objects.get(n)
        if not o:
            continue
        o.matrix_world = Matrix.Translation(d) @ o.matrix_world
        o["level"] = 4
        o["foto_L4"] = why


def _drag(name, anchor, delta, r=0.10):
    """Move the vertices/points of a hose or cable near `anchor` by `delta` (full within r, fading out to 2r)."""
    o = bpy.data.objects.get(name)
    if not o:
        return
    a, d = Vector(anchor), Vector(delta)
    mw, mi = o.matrix_world, o.matrix_world.inverted()

    def w(p):
        s = (p - a).length
        return 1.0 if s <= r else max(0.0, 2.0 - s / r)
    if o.type == "MESH":
        for v in o.data.vertices:
            p = mw @ v.co
            k = w(p)
            if k:
                v.co = mi @ (p + d * k)
        o.data.update()
    elif o.type == "CURVE":
        for sp in o.data.splines:
            for pt in sp.points:
                p = mw @ Vector(pt.co[:3])
                k = w(p)
                if k:
                    q = mi @ (p + d * k)
                    pt.co = (q.x, q.y, q.z, pt.co[3])
            for pt in sp.bezier_points:
                p = mw @ pt.co
                k = w(p)
                if k:
                    for attr in ("co", "handle_left", "handle_right"):
                        setattr(pt, attr, mi @ (mw @ getattr(pt, attr) + d * k))


def _mirror_verts(name, x_min):
    o = bpy.data.objects.get(name)
    if not o or o.type != "MESH":
        return
    mw, mi = o.matrix_world, o.matrix_world.inverted()
    for v in o.data.vertices:
        p = mw @ v.co
        if p.x > x_min:
            v.co = mi @ (MIRROR @ p)
    o.data.update()


def measured():
    # battery: exact Bosch S5 A08 model (scripts/Baterie_L4.py), top centre measured at (0.212, 0.382, 0.696)
    b = bpy.data.objects.get("Baterie")
    if b:
        lo, hi = bbox(b)
        old = (lo + hi) / 2
        d = (0.212 - old.x, 0.382 - old.y, (0.696 - 0.175) - lo.z)
        _move([o.name for o in bpy.data.objects if o.name.startswith(("Baterie_drzak", "Baterie_patka", "Baterie_sroub"))],
              d, "drzak posunut s baterii (" + MEAS_SRC + ")")
        import Baterie_L4
        Baterie_L4.build((0.212, 0.382, 0.696), 0.0)

    # brake fluid reservoir + master cylinder + servo: cap measured at (-0.02, 0.23, 0.75)
    cap = bpy.data.objects.get("Vicko_nadobky_brzdove_kapaliny")
    if cap:
        lo, hi = bbox(cap)
        d = (-0.022 - (lo.x + hi.x) / 2, 0.232 - (lo.y + hi.y) / 2, 0.753 - hi.z)
        _move(["Posilovac_brzd"], (0.17, d[1], d[2]),
              "posilovac posunut jen o 17 cm dopredu, zustava pod prepazkou (na fotkach neni videt); mezera k valci odhad")
        _move(["Nadobka_brzdove_kapaliny", "Vicko_nadobky_brzdove_kapaliny", "Hlavni_brzdovy_valec"], d,
              "brzdova nadobka je na fotkach 26 cm vpredu a 15 cm bliz ke stredu, hned za baterii (" + MEAS_SRC + ")")
        for n in ("Brzdove_potrubi_HV_ABS_1", "Brzdove_potrubi_HV_ABS_2"):
            _drag(n, (-0.27, 0.42, 0.68), d, 0.08)
        _drag("Hadice_podtlak_posilovac", (-0.40, 0.30, 0.72), d, 0.10)

    # engine-bay fuse box: in front of the left strut tower, outboard of the battery
    fb = bpy.data.objects.get("Pojistkova_skrin_motor_viko")
    if fb:
        lo, hi = bbox(fb)
        d = (0.120 - (lo.x + hi.x) / 2, 0.600 - (lo.y + hi.y) / 2, 0.0)
        names = [o.name for o in bpy.data.objects if o.name.startswith(("Pojistkova_skrin_motor", "Pojistka_"))]
        _move(names, d, "pojistkova skrin je za baterii u vezi tlumice, ne pred ni (" + MEAS_SRC + ")")
        _drag("Kabel_plus_pojistkova_skrin", (0.40, 0.445, 0.68), d, 0.04)

    # ECU (silver box with the service tag) stands behind the battery, between brake reservoir and fuse box
    e = bpy.data.objects.get("ECU")
    if e:
        lo, hi = bbox(e)
        d = (-0.040 - (lo.x + hi.x) / 2, 0.430 - (lo.y + hi.y) / 2, 0.0)
        _move([o.name for o in bpy.data.objects if o.name.startswith(("ECU", "Konektor_ECU", "RM_ECU"))], d,
              "ECU za baterii (stribrna krabice se servisnim stitkem na fotce 33); poloha z paprsku pri z 0.80")

    # coolant expansion tank: right in front of the right strut tower
    vc = bpy.data.objects.get("Vicko_expanzni_nadrzky")
    if vc:
        d = (-0.145, -0.125, 0.04)
        _move(["Expanzni_nadrzka", "Vicko_expanzni_nadrzky"], d,
              "expanzni nadrzka tesne pred pravou vezi tlumice (fotky 19, 30, 34); posun odhad mezi triangulaci a modelem")
        _drag("Hadice_expanzni", (0.285, -0.487, 0.66), d, 0.08)

    # leftovers of the intake/exhaust swap
    for i in range(1, 5):
        o = bpy.data.objects.get(f"LPG_hadicka_{i}")
        if o:
            o.matrix_world = MIRROR @ o.matrix_world
            o["foto_L4"] = "zrcadleno se sanim dozadu (k LPG vstrikovacum)"
    _mirror_verts("LPG_svazek", 0.33)
    _mirror_verts("LPG_hadice_filtr_rampa", 0.40)
    old = bpy.data.objects.get("Vzduchovy_filtr_vystup")
    new = bpy.data.objects.get("Vzduchovy_filtr_vystup.001")
    if old and new:
        remove("Vzduchovy_filtr_vystup")
        new.name = "Vzduchovy_filtr_vystup"


def _curve_pts(o):
    mw = o.matrix_world
    out = []
    for sp in o.data.splines:
        out += [mw @ Vector(q.co[:3]) for q in sp.points] + [mw @ q.co for q in sp.bezier_points]
    return out


def _reroute(name, start, via, far_from, end=None):
    """Rebuild a cable from `start` through `via` to `end` (default: its old end farthest from `far_from`)."""
    o = bpy.data.objects.get(name)
    if not o or o.type != "CURVE":
        return
    pts = _curve_pts(o)
    if end is None:
        end = max((pts[0], pts[-1]), key=lambda q: (q - Vector(far_from)).length)
    end = Vector(end)
    r = o.data.bevel_depth or 0.006
    m = o.data.materials[0] if o.data.materials else None
    col = o.users_collection[0]
    props = {k: o[k] for k in o.keys() if k in ("system", "level", "source", "note", "poruchy")}
    remove(name)
    n = c.tube(name, [tuple(start)] + [tuple(v) for v in via] + [tuple(end)], r, col, m)
    for k, v in props.items():
        n[k] = v
    n["foto_L4"] = "kabel preveden na novou polohu baterie (trasa odhad, vede kolem baterie, ne skrz)"


def _clear_box(names, lo, hi, margin=0.015):
    """Route harnesses/hoses around the box lo..hi: the curve is resampled densely (POLY) and its points inside
    the box (plus 8 cm above it) go behind the battery or along the fender, one side per object."""
    lo = Vector(lo) - Vector((margin, margin, 0)); hi = Vector(hi) + Vector((margin, margin, 0.08))
    inside = lambda w: all(lo[i] < w[i] < hi[i] for i in range(3))
    dg = bpy.context.evaluated_depsgraph_get()
    for name in names:
        o = bpy.data.objects.get(name)
        if not o or o.type != "CURVE":
            continue
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        if not any(inside(mw @ Vector(q.co[:3])) for sp in o.data.splines for q in sp.points):
            # control points outside: check the evaluated curve too
            bd = o.data.bevel_depth
            o.data.bevel_depth = 0
            dg.update()
            me = o.evaluated_get(dg).to_mesh()
            hit = any(inside(mw @ v.co) for v in me.vertices)
            o.evaluated_get(dg).to_mesh_clear()
            o.data.bevel_depth = bd
            if not hit:
                continue
        bd = o.data.bevel_depth
        o.data.bevel_depth = 0
        dg.update()
        chains = []
        for sp in list(o.data.splines):
            # sample each spline on its own: evaluate a copy holding only this spline
            pass
        me = o.evaluated_get(dg).to_mesh()
        verts = [mw @ v.co for v in me.vertices]
        adj = {i: [] for i in range(len(verts))}
        for ed in me.edges:
            a, b = ed.vertices
            adj[a].append(b); adj[b].append(a)
        o.evaluated_get(dg).to_mesh_clear()
        o.data.bevel_depth = bd
        seen = set()
        for st in [i for i in adj if len(adj[i]) <= 1] + list(adj):
            if st in seen:
                continue
            ch, cur, prev = [], st, None
            while cur is not None and cur not in seen:
                seen.add(cur); ch.append(verts[cur])
                nxt = [n for n in adj[cur] if n != prev and n not in seen]
                prev, cur = cur, (nxt[0] if nxt else None)
            if len(ch) > 1:
                chains.append(ch[::2] if len(ch) > 60 else ch)
        ins = [w for ch in chains for w in ch if inside(w)]
        if not ins:
            continue
        back = sum(w.x - lo.x for w in ins); side = sum(hi.y - w.y for w in ins)
        for sp in list(o.data.splines):
            o.data.splines.remove(sp)
        for ch in chains:
            sp = o.data.splines.new("POLY")
            sp.points.add(len(ch) - 1)
            for q, w in zip(sp.points, ch):
                if inside(w):
                    w = Vector((lo.x - 0.03, w.y, w.z)) if back <= side else Vector((w.x, hi.y + 0.03, w.z))
                v = mi @ w
                q.co = (v.x, v.y, v.z, 1.0)
        o["foto_L4"] = "trasa odsunuta kolem nove polohy baterie (" + ("za ni" if back <= side else "podel blatniku") + "); puvodni trasa byl odhad"


def battery_cables():
    b = bpy.data.objects.get("Baterie")
    if not b:
        return
    lo, hi = bbox(b)
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    pp, pm = bpy.data.objects.get("Svorka_plus"), bpy.data.objects.get("Svorka_minus")
    plus = tuple(sum(bbox(pp), Vector()) / 2) if pp else (cx - 0.066, cy - 0.113, hi.z + 0.03)
    minus = tuple(sum(bbox(pm), Vector()) / 2) if pm else (cx - 0.066, cy + 0.113, hi.z + 0.03)
    hi = hi.copy(); hi.z = plus[2] - 0.012   # lid top
    top = hi.z
    rear = lo.x - 0.025
    fb = bpy.data.objects.get("Pojistkova_skrin_motor")
    fbc = (sum(bbox(fb), Vector()) / 2) if fb else Vector((0.12, 0.60, 0.63))
    _reroute("Kabel_plus_pojistkova_skrin", plus, [(rear, plus[1], top + 0.03), (rear, cy, top + 0.03),
                                                   (fbc.x - 0.02, fbc.y - 0.10, top + 0.02)], (cx, cy, top),
             end=(fbc.x, fbc.y - 0.06, fbc.z + 0.04))
    _reroute("Kabel_baterie_minus", minus, [(rear, minus[1], top + 0.01), (rear, hi.y + 0.02, top - 0.08)], (cx, cy, top))
    _reroute("Kostrici_pasek_prevodovka", minus, [(rear, minus[1] - 0.02, top - 0.02), (rear, minus[1] - 0.04, lo.z - 0.03), (cx, minus[1] - 0.04, lo.z - 0.04)],
             (cx, cy, top))
    _clear_box([o.name for o in bpy.data.objects if o.type == "CURVE" and o.name.startswith(
        ("Svazek_", "RM_Kostrici", "Hadice_podtlak", "Kabel_", "Lanko_spojky", "LPG_svazek"))
        and o.name not in ("Kabel_plus_pojistkova_skrin", "Kabel_baterie_minus")], lo, hi)


def _corner_clear(names, gap=0.035):
    """Cables routed by L4_Elektrika round the battery's rear inner corner: the smoothed curve cut the corner
    0.5-2.7 cm into the case. Push the control points near the rear and inner faces out to `gap` from the case."""
    b = bpy.data.objects.get("Baterie")
    if not b:
        return
    lo, hi = bbox(b)
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    for n in names:
        o = bpy.data.objects.get(n)
        if not o or o.type != "CURVE":
            continue
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        moved = 0
        for sp in o.data.splines:
            for pt in list(sp.points) + list(sp.bezier_points):
                co = Vector(pt.co[:3]) if hasattr(pt, "weight_softbody") and not hasattr(pt, "handle_left") else Vector(pt.co)
                p = mw @ co
                if not (lo.z - 0.02 < p.z < hi.z + 0.03):
                    continue
                q = p.copy()
                if lo.x - gap < p.x < cx and lo.y - gap < p.y < hi.y:
                    q.x = lo.x - gap
                if lo.y - gap < p.y < cy and lo.x - gap < p.x < hi.x:
                    q.y = lo.y - gap
                if q != p:
                    c = mi @ q
                    if hasattr(pt, "handle_left"):
                        d = c - pt.co
                        pt.co = c; pt.handle_left += d; pt.handle_right += d
                    else:
                        pt.co = (c.x, c.y, c.z, pt.co[3])
                    moved += 1
        if moved:
            o["foto_L4"] = str(o.get("foto_L4", "")) + f"; {moved} bodu odsunuto od rohu baterie na {gap * 100:.1f} cm"


def apply():
    air_filter()
    dipstick()
    battery()
    ps_reservoir()
    aircon()
    exterior()
    swap_intake_exhaust()
    measured()
    battery_cables()
    # per-area checks against the photos (scripts/L4_<Oblast>.py, see scripts/overeni.py)
    import glob, importlib
    follow = {"Konektor_skrtici_klapky": "Svazek_k_skrtici_klapce", "Konektor_MAP": "Svazek_k_MAP",
              "Konektor_teploty_vzduchu": "Svazek_k_teplote_vzduchu", "Konektor_lambda_horni": "Svazek_k_lambda_horni"}
    before = {k: bbox(bpy.data.objects[k]) for k in follow if k in bpy.data.objects}
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "L4_*.py"))):
        importlib.import_module(os.path.splitext(os.path.basename(f))[0]).apply()
    bpy.context.view_layer.update()
    for k, (lo, hi) in before.items():
        lo2, hi2 = bbox(bpy.data.objects[k])
        old_c, d = (lo + hi) / 2, (lo2 + hi2 - lo - hi) / 2
        if d.length > 0.005:
            _drag(follow[k], old_c, d, 0.06)
            w = bpy.data.objects.get(follow[k])
            if w:
                w["foto_L4"] = f"konec u konektoru {k} posunut s nim o {d.length * 100:.1f} cm (L4_Sani)"
    _corner_clear(("Kabel_buzeni_starteru", "Kabel_starteru", "Svazek_motoru"))
    notes()
    print("FOTKY_L4 hotovo")


if __name__ == "__main__":
    apply()
    if "--save" in sys.argv:
        bpy.ops.wm.save_mainfile()
