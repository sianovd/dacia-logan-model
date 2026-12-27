"""L4 Vyfuk, zapalovani a sani podle dilenskych vykresu a fotky lambda sondy (2026-12-25). Zprava: stav/L4_Vyfuk.md.

Bezi z Fotky_L4.apply() jako posledni oblast (abecedne po L4_Sani). Opravuje Fotky_L4.swap_intake_exhaust():
vyfuk je VZADU u prepazky, saci kanaly hlavy VPREDU u chladice. Vzadu nahore lezi jen sberna cast saciho potrubi
s klapkou a MAP, ramena z ni vedou pres kryt vahadel dopredu. Dukazy:
- renaultbook, svody D4F (obr. 3163-3168): svody pod civkou a svazkem, pohled od prepazky, vedle prave poloosy;
- renaultbook, saci potrubi (obr. 3105, 3106): ramena pres kryt, srouby u hlavy vedle merky oleje (merka je vpredu);
- photos/IMG_20261220_121308559.jpg: u prepazky rezava vyfukova trubka s lambda sondou nahore a razeny stit.

Rozmery telesa katalyzatoru a civky jsou odecteny z obrazku (pomer k trubce 45 mm), presnost asi 15 %.
"""
import math
import os
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

DATE = "2026-12-25"
RB = "https://www.renaultbook.ru/en/Logan/2/power/"
MAN = RB + "exhaust/vypusknoy-kollektor-dvigatelya-d4f-1-2-l (obr. 3163-3168)"
PIPE = RB + "exhaust/vyhlopnoy-truboprovod (obr. 3184, D4F)"
INT = RB + "exhaust/vpusknoy-kollektor (obr. 3101-3107)"
COIL = RB + "electrics/snyatie-i-ustanovka-katushki-zazhiganiya-dvigatelya-d4f-1-2-l (obr. 3231, 3232)"
CATP = "https://www.tutto-parts.com/89659-...-200288788r.html (fotky dilu); catalyseur59.fr AS 30226: delka 790 mm"
FOTO = "fotka photos/IMG_20261220_121308559.jpg (2026-12-20)"
X_MID = 0.22
MIRROR = Matrix(((-1, 0, 0, 2 * X_MID), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
CYL = [-0.0575 + 0.0755 * k for k in (1.5, 0.5, -0.5, -1.5)]      # valec 1 u prevodovky (+Y)
PIPE_R = 0.0225                                                  # trubka 45 mm (odhad z obrazku)

BACK = re.compile(r"^(Vahadlo_|Osa_vahadel_|Ventily_|Serizovaci_srouby_|Vstrikovac_|Konektor_vstrikovace_|"
                  r"RM_Vetev_vstrikovace_|Svazek_vstrikovace|Sani_priruba_hlava|Sani_tesneni$|Sani_sroub_hlava_|"
                  r"Palivova_lista|Konektor_lambda_horni|RM_Drzak_konektoru_lambda_horni|RM_Spona_kabelu_lambda_horni|"
                  r"Svazek_k_lambda_horni)")
GONE = ("Vyfukove_svody", "Vyfuk_matice_svodu", "Tepelny_stit_svodu", "Katalyzator", "Priruba_katalyzatoru",
        "Vyfuk_tesnici_krouzek_katalyzatoru", "Vyfuk_navarek_lambda_horni", "Vyfuk_navarek_lambda_dolni",
        "Lambda_horni", "Lambda_dolni", "Kabel_lambda_horni", "Kabel_lambda_dolni", "Predni_trubka",
        "Vyfuk_flexibilni_spoj", "Vyfuk_svodove_potrubi", "Vyfuk_spona_predni",
        "Zapalovaci_civka", "Konektor_civky", "Drzak_kabelu_VN", "Drzak_kabelu_VN_noha_1", "Drzak_kabelu_VN_noha_2",
        *[f"{n}{i}" for i in range(1, 5) for n in ("Kabel_VN_", "Civka_vystup_", "Koncovka_VN_civka_", "Sani_rameno_")],
        *[f"Civka_sroub_{i}" for i in (1, 2, 3)])
KEEP = {}                                                        # poruchy puvodnich dilu


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def M(name, rgb, metal=0.0, rough=0.5):
    return c.material(name, (*rgb, 1.0), metallic=metal, roughness=rough)


def frame(d):
    d = d.normalized()
    u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((0, 1, 0))).normalized()
    return d, u, d.cross(u)


def lathe(bm, p0, d, prof, seg=40):
    """Rotacni teleso: prof = [(vzdalenost po ose, polomer)], osa d z bodu p0."""
    d, u, v = frame(Vector(d))
    p0 = Vector(p0)
    rings = []
    for s, r in prof:
        if r < 1e-6:
            rings.append([bm.verts.new(p0 + d * s)])
        else:
            rings.append([bm.verts.new(p0 + d * s + (u * math.cos(a) + v * math.sin(a)) * r)
                          for a in (2 * math.pi * i / seg for i in range(seg))])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        for i in range(seg):
            j = (i + 1) % seg
            f = [a[0], b[j], b[i]] if len(a) == 1 else [a[i], a[j], b[0]] if len(b) == 1 else [a[i], a[j], b[j], b[i]]
            bm.faces.new(f)


def spline(pts, n=14):
    P = [Vector(p) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, d, e = P[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * b) + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t
                              + (3 * b - a - 3 * d + e) * t ** 3))
    return out + [P[-2]]


def length(p):
    return sum((b - a).length for a, b in zip(p, p[1:]))


def at(p, s):
    for a, b in zip(p, p[1:]):
        L = (b - a).length
        if s <= L:
            return a + (b - a) * (s / L), (b - a).normalized()
        s -= L
    return p[-1], (p[-1] - p[-2]).normalized()


def cut(p, s0, s1, n=40):
    return [at(p, s0 + (s1 - s0) * i / n)[0] for i in range(n + 1)]


def sweep(bm, pts, r, seg=22):
    d, u, _ = frame(pts[1] - pts[0])
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = (u - d * u.dot(d)).normalized()
        v = d.cross(u)
        rr = r(i / (len(pts) - 1)) if callable(r) else r
        rings.append([bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * rr)
                      for a in (2 * math.pi * k / seg for k in range(seg))])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def slab(bm, ctr, size, rot=None):
    vs = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    for v in vs:
        q = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        v.co = (rot @ q if rot else q) + Vector(ctr)


def make(name, system, fn, mat, level, source, note, poruchy=None, smooth=True, foto=None):
    col = bpy.data.collections.get(system)
    bm = bmesh.new()
    fn(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = c.mesh_from_bmesh(name, bm, col, mat)
    for p in o.data.polygons:
        p.use_smooth = smooth
    if smooth:
        m = o.modifiers.new("Hrany", "EDGE_SPLIT")
        m.split_angle = math.radians(38)
    c.tag(o, system, level, source, note, poruchy if poruchy is not None else KEEP.get(name, ""))
    if foto:
        o["foto_L4"] = foto
    return o


# ------------------------------------------------------------------ osa vyfuku od priruby svodu po sponu (790 mm)
FL = Vector((0.000, 0.085, 0.452))                               # styk svodu a dilu katalyzatoru (kulove tesneni)
FD = Vector((-0.95, -0.02, -0.31)).normalized()                  # prirubou miri dozadu k prepazce, mirne dolu
AXIS = [FL, FL + FD * 0.05, (-0.115, 0.076, 0.420), (-0.195, 0.062, 0.405), (-0.275, 0.040, 0.350),
        (-0.345, 0.018, 0.292), (-0.420, 0.004, 0.262), (-0.500, -0.010, 0.248), (-0.600, -0.024, 0.248),
        (-0.730, -0.038, 0.257), (-0.800, -0.045, 0.265)]
ASSY = 0.790
CAT = (0.375, 0.515)                                             # valcova cast telesa po ose
CAT_R = 0.059
S_UP, S_DN = 0.075, 0.640                                        # sondy po ose od priruby


def remember():
    for n in GONE:
        o = bpy.data.objects.get(n)
        if o:
            KEEP[n] = o.get("poruchy", "")
            bpy.data.objects.remove(o, do_unlink=True)


def back():
    n = 0
    for o in list(bpy.data.objects):
        if BACK.match(o.name):
            o.matrix_world = MIRROR @ o.matrix_world
            o["level"] = min(int(o.get("level", 1)), 2) if not o.name.startswith("Ventil") else 1
            o["source"] = f"{INT}; {MAN}"
            o["foto_L4"] = "vraceno na puvodni stranu hlavy: sani vpredu, vyfuk vzadu (L4_Vyfuk, 2026-12-25)"
            n += 1
    print("L4_Vyfuk: zpet zrcadleno", n)


def exhaust():
    S = "Vyfuk"
    ax = spline(AXIS)
    iron = M("LV_litina", (0.33, 0.20, 0.13), 0.6, 0.75)
    inox = M("LV_nerez", (0.55, 0.52, 0.48), 0.9, 0.32)
    can = M("LV_plast_katalyzatoru", (0.62, 0.56, 0.47), 0.9, 0.30)
    steel = M("LV_ocel", (0.60, 0.61, 0.63), 0.9, 0.35)
    seal = M("LV_tesneni", (0.32, 0.32, 0.33), 0.5, 0.8)
    stit = M("LV_stit", (0.72, 0.72, 0.70), 0.9, 0.45)
    coll = FL - FD * 0.055

    def man(bm):
        slab(bm, (0.1155, -0.0575, 0.592), (0.009, 0.285, 0.050))
        for i, y in enumerate(CYL):
            sweep(bm, spline([(0.116, y, 0.592), (0.080, y + 0.004, 0.586), (0.046, y * 0.72 + 0.026, 0.548),
                              coll + Vector((0.004, -0.018 + 0.004 * (3 - 2 * i), 0.018)), coll]), 0.0175)
        lathe(bm, coll - FD * 0.012, FD, [(0, 0), (0, 0.022), (0.012, 0.030), (0.057, 0.031), (0.057, 0.0)])
        d, u, v = frame(FD)
        R = Matrix((u, v, d)).transposed()
        slab(bm, FL - FD * 0.014, (0.116, 0.062, 0.010), R)
        lathe(bm, FL - FD * 0.019, FD, [(0, 0), (0, 0.040), (0.010, 0.040), (0.010, 0)])
    make("Vyfukove_svody", S, man, iron, 3, f"{MAN}; {FOTO}",
         "vyfukove svody 4-1 na ZADNI strane hlavy (k prepazce), pod civkou a svazkem; ramena se sbihaji doleva dolu "
         "(k valci 1 a prevodovce), priruba miri dozadu; matice 10 Nm, pak 25 Nm v poradi",
         foto="vraceno dozadu a prestaveno podle vykresu (2026-12-25)")
    make("Vyfuk_matice_svodu", S,
         lambda bm: [lathe(bm, (0.104, y, z), (1, 0, 0), [(0, 0), (0, 0.0072), (0.008, 0.0072), (0.008, 0)], 6)
                     for y, z in [(CYL[0] + .036, .610), ((CYL[0] + CYL[1]) / 2, .574), ((CYL[1] + CYL[2]) / 2, .610),
                                  ((CYL[2] + CYL[3]) / 2, .574), (CYL[3] - .036, .610)]],
         steel, 3, MAN, "5 matic svodu, poradi utahovani 1 uprostred, 2, 3, 4, 5; 10 Nm a pak 25 Nm", smooth=False)

    def shield(bm):
        vs = {}
        for i in range(9):
            for j in range(7):
                y = -0.185 + 0.285 * i / 8
                z = 0.495 + 0.092 * j / 6
                x = (0.004, 0.004, 0.004, 0.006, 0.014, 0.034, 0.060)[j] + 0.003 * ((i + j) % 2)
                y = max(y, -0.185 + (0.56 - z) * 2.2)
                vs[i, j] = bm.verts.new((x, y, z))
        for i in range(8):
            for j in range(6):
                bm.faces.new([vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]])
    make("Tepelny_stit_svodu", S, shield, stit, 2, f"{MAN}; prepis tvaru od oka",
         "tepelny stit pres svody ze strany prepazky, drzi na 3 sroubech (5 na obrazku)")

    def bulk(bm):
        vs = {}
        for i in range(13):
            for j in range(17):
                y = -0.055 + 0.24 * i / 12
                t = j / 16
                x = -0.255 - 0.10 * (1 - t) ** 2
                vs[i, j] = bm.verts.new((x + 0.002 * ((i + j) % 2), y, 0.415 + 0.17 * t))
        for i in range(12):
            for j in range(16):
                bm.faces.new([vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]])
    make("Vyfuk_stit_prepazky", S, bulk, stit, 4, FOTO,
         "razeny hlinikovy stit mezi vyfukem a prepazkou; na fotce je hned za trubkou s horni sondou. Poloha +-5 cm.",
         "Uvolněný štít drnčí. Bez štítu se peče izolace a brzdové trubky na přepážce.", foto="novy dil podle fotky")

    d, u, v = frame(FD)

    def flange(bm):
        R = Matrix((u, v, d)).transposed()
        vs = bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=1, radius2=1, depth=0.008)["verts"]
        for w in vs:                                              # kosoctvercova priruba se 2 otvory
            a = math.atan2(w.co.y, w.co.x)
            r = 0.036 + 0.022 * abs(math.cos(a)) ** 2.2
            w.co = R @ Vector((r * math.cos(a), r * math.sin(a), w.co.z)) + FL + FD * 0.012
        lathe(bm, FL - FD * 0.002, FD, [(0, 0), (0, 0.034), (0.020, PIPE_R), (0.020, 0)])
    make("Priruba_katalyzatoru", S, flange, steel, 3, f"{PIPE}; {CATP}",
         "volna priruba se 2 otvory a trychtyrovym koncem trubky; pritlacuji ji 2 srouby s pruzinami, spoj se smi mirne "
         "kyvat s motorem. Svorniky 6,5 Nm, matice 21 Nm (obr. 3184).",
         "Vypálené kulové těsnění nebo povolené pružiny: ťukání za studena, saze kolem příruby a falešný vzduch těsně "
         "před horní lambda sondou. To umí zfalšovat P0420. Kontrola: za studena poslouchat u přepážky, hledat saze.",
         foto="2 srouby s pruzinami misto 3 sroubu")

    def springs(bm):
        for s in (-1, 1):
            p = FL + u * (0.046 * s)
            lathe(bm, p - FD * 0.022, FD, [(0, 0), (0, 0.004), (0.062, 0.004), (0.062, 0)], 12)
            lathe(bm, p + FD * 0.050, FD, [(0, 0), (0, 0.0095), (0.003, 0.0095), (0.003, 0.007), (0.010, 0.007), (0.010, 0)], 6)
            sweep(bm, [p + FD * (0.017 + 0.033 * k / 100) + (u * math.cos(k * .377) + v * math.sin(k * .377)) * 0.0085
                       for k in range(101)], 0.0013, 8)
    make("Vyfuk_srouby_pruziny", S, springs, steel, 3, f"{PIPE}; {MAN} (1)",
         "2 svorniky s pruzinami a maticemi: 6,5 Nm svornik, 21 Nm matice; pristup zespodu vedle prave poloosy",
         "Prasklá nebo zarezlá pružina = profukuje spoj. Před povolením namočit odrezovačem den předem.", smooth=True)
    make("Vyfuk_tesnici_krouzek_katalyzatoru", S,
         lambda bm: lathe(bm, FL - FD * 0.006, FD, [(0, 0.024), (0, 0.030), (0.007, 0.035), (0.013, 0.030), (0.013, 0.024),
                                                    (0, 0.024)]),
         seal, 3, f"{PIPE} (dil 1); {CATP}", "kulove tesneni (pletenec s grafitem) mezi svodem a dilem katalyzatoru; vzdy nove")

    def front(bm):
        sweep(bm, cut(ax, 0.012, CAT[0] - 0.022), PIPE_R)
        sweep(bm, cut(ax, CAT[1] + 0.022, ASSY), PIPE_R)
    make("Predni_trubka", S, front, inox, 2, f"{PIPE}; {CATP}; {FOTO}; trasa odhad",
         "trubka 45 mm (odhad) pred a za katalyzatorem, jeden celek s katalyzatorem, 790 mm od priruby po sponu. Vede od "
         "motoru dozadu nad hrebenem rizeni a pak klesa pod podlahu. Pruzny vlnovec tu NENI, kyvani bere spoj s pruzinami.")

    p0, dc = at(ax, CAT[0])
    p1, _ = at(ax, CAT[1])
    dc = (p1 - p0).normalized()
    L = (p1 - p0).length

    def body(bm):                                                 # plast s celistmi, uvnitr duty
        lathe(bm, p0 - dc * 0.030, dc, [(0, PIPE_R), (0.010, 0.036), (0.030, CAT_R - 0.003), (0.030, CAT_R + 0.002),
                                        (0.036, CAT_R + 0.002), (0.037, CAT_R), (0.023 + L, CAT_R),
                                        (0.024 + L, CAT_R + 0.002), (0.030 + L, CAT_R + 0.002), (0.030 + L, CAT_R - 0.003),
                                        (0.050 + L, 0.036), (0.060 + L, PIPE_R), (0.060 + L, PIPE_R - 0.0015),
                                        (0.049 + L, 0.0345), (0.029 + L, CAT_R - 0.0045), (0.031, CAT_R - 0.0045),
                                        (0.011, 0.0345), (0, PIPE_R - 0.0015), (0, PIPE_R)], 56)
    o = make("Katalyzator", S, body, can, 3, f"{PIPE}; {CATP}; OE 200288788R; KF-79619: 3,4 kg, kordieritovy monolit",
             "trojcestny katalyzator POD PODLAHOU za motorem, neni u svodu. Teleso asi 118 mm prumer a 140 mm valcove casti "
             "(odecteno z vykresu, +-15 %), cely dil 790 mm, 3,4 kg. Pred nim horni, za nim dolni lambda sonda.",
             foto="presunut od motoru pod podlahu, skutecny tvar podle vykresu a fotek dilu")
    make("Katalyzator_rohoz", S,
         lambda bm: lathe(bm, p0 + dc * 0.008, dc, [(0, 0.050), (0, CAT_R - 0.005), (L - 0.016, CAT_R - 0.005),
                                                    (L - 0.016, 0.050), (0, 0.050)], 48),
         M("LV_rohoz", (0.86, 0.82, 0.70), 0, 0.95), 2, f"{PIPE} (keramicke vlakno, dil neupustit); tloustka odhad",
         "rohoz z keramickych vlaken drzi monolit v plasti",
         "Vyfoukaná rohož pustí monolit: chrastí a drtí se. Vlákna nevdechovat.")

    def mono(bm):
        lathe(bm, p0 + dc * 0.006, dc, [(0, 0), (0, 0.0498), (L - 0.012, 0.0498), (L - 0.012, 0)], 48)
    m = make("Katalyzator_monolit", S, mono, M("LV_kordierit", (0.80, 0.72, 0.58), 0, 0.9), 2,
             "https://www.krosfou.co.uk/catalysts-catalytic-converters/kf-79619-catalytic-converter-dacia-2337.html "
             "(kordierit); pocet kanalku nenalezen",
             "keramicka vostina s vrstvou drahych kovu a oxidu ceru, ktery uklada kyslik; kanalky v modelu jen naznacene",
             "Roztavení: nespálené palivo z vynechávání hoří uvnitř a kordierit se nad asi 1100 °C začne tavit. Zanesení: "
             "fosfor ze spáleného oleje naváže cer a katalyzátor ztratí zásobu kyslíku. Obojí hlásí P0420.")
    m["osa_p0"], m["osa_p1"] = tuple(p0 + dc * 0.006), tuple(p0 + dc * (L - 0.006))

    def boss(s, up):
        p, dd = at(ax, s)
        n = (Vector(up) - dd * Vector(up).dot(dd)).normalized()
        return p + n * PIPE_R, n
    ceramic = M("LV_sonda", (0.62, 0.63, 0.66), 0.95, 0.28)
    for name, s, up, lvl, why, cab in (
            ("horni", S_UP, (0, 0.05, 1), 4, f"{FOTO}; {PIPE}",
             [(-0.06, 0.05, 0.555), (-0.02, -0.02, 0.600), (0.05, -0.10, 0.612)]),
            ("dolni", S_DN, (0, 0.9, 0.45), 2, f"{PIPE}; {CATP}; presne misto odhad",
             [(-0.40, 0.14, 0.36), (-0.20, 0.20, 0.45), (-0.05, 0.235, 0.50)])):
        b, n = boss(s, up)
        make(f"Vyfuk_navarek_lambda_{name}", S,
             lambda bm, b=b, n=n: lathe(bm, b - n * 0.004, n, [(0, 0), (0, 0.0145), (0.012, 0.0145), (0.012, 0)], 24),
             steel, lvl, why, f"navarek M18x1,5 pro {name} lambda sondu")
        make(f"Lambda_{name}", "Rizeni_motoru",
             lambda bm, b=b, n=n: (
                 lathe(bm, b - n * 0.020, n, [(0, 0), (0, 0.0055), (0.018, 0.006), (0.018, 0.009), (0.028, 0.009), (0.028, 0)], 24),
                 lathe(bm, b + n * 0.008, n, [(0, 0), (0, 0.0127), (0.009, 0.0127), (0.009, 0)], 6),
                 lathe(bm, b + n * 0.017, n, [(0, 0), (0, 0.0085), (0.030, 0.008), (0.032, 0.0065), (0.045, 0.006), (0.045, 0)], 24)),
             ceramic, lvl, why + "; zavit M18x1,5, 4 vodice (autodoc)",
             {"horni": "horni (regulacni) sonda PRED katalyzatorem, trci nahoru z trubky hned za prirubou svodu, viditelna "
                       "shora u prepazky; ridi smes",
              "dolni": "dolni (kontrolni) sonda ZA katalyzatorem pod podlahou; hlida, jestli katalyzator uklada kyslik. "
                       "Pristup jen zespodu."}[name],
             foto="na trubce za prirubou, jako na fotce" if name == "horni" else "pod podlahou za katalyzatorem")
        con = bpy.data.objects.get(f"Konektor_lambda_{name}")
        end = (sum(bbox(con), Vector()) / 2) if con else Vector(cab[-1])
        tip = b + n * 0.060
        o = c.tube(f"Kabel_lambda_{name}", [tuple(tip), tuple(tip + n * 0.03), *cab, tuple(end)], 0.003,
                   bpy.data.collections["Rizeni_motoru"], M("LV_guma", (0.03, 0.03, 0.035), 0, 0.6))
        c.tag(o, "Rizeni_motoru", 2, why, "kabel sondy se 4 vodici; trasa odhad", KEEP.get(f"Kabel_lambda_{name}", ""))

    # spona na konci dilu katalyzatoru, stredni trubka az za ni
    ps, ds = at(ax, ASSY)
    make("Vyfuk_spona_predni", S,
         lambda bm: (lathe(bm, ps - ds * 0.03, ds, [(0, 0), (0, 0.0265), (0.06, 0.0265), (0.06, 0)], 28),
                     [lathe(bm, ps + ds * k + Vector((0, -0.028, -0.026)), (0, 1, 0),
                            [(0, 0), (0, 0.0045), (0.056, 0.0045), (0.056, 0)], 8) for k in (-0.014, 0.014)]),
         steel, 3, f"{PIPE}; spona 1 sroub 25 Nm, 2 srouby 18 Nm", "spona mezi dilem katalyzatoru a stredni casti, 790 mm od "
         "priruby; pri vymene katalyzatoru vzdy nova")
    o = bpy.data.objects.get("Stredni_trubka")
    if o:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        mw = o.matrix_world
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mw @ v.co).x > ps.x + 0.02], context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
        o["foto_L4"] = "zkracena, zacina az u predni spony (dil katalyzatoru je 790 mm)"
    print(f"L4_Vyfuk: osa {length(ax) * 1000:.0f} mm, spona x {ps.x:.3f} y {ps.y:.3f} z {ps.z:.3f}")


RUN_Y = [y + 0.036 for y in CYL]


def intake():
    S = "Palivo_Sani"
    pl = M("LV_plast_sani", (0.06, 0.06, 0.065), 0, 0.55)
    start = (-0.030, -0.085, -0.155, -0.235)
    for i, (y0, yr, y) in enumerate(zip(start, RUN_Y, CYL), 1):
        pts = spline([(0.050, y0, 0.728), (0.092, y0 * 0.6 + yr * 0.4, 0.728), (0.140, yr, 0.721), (0.235, yr, 0.718),
                      (0.318, yr - 0.004, 0.706), (0.372, y + 0.024, 0.668), (0.381, y + 0.010, 0.628), (0.352, y, 0.598), (0.322, y, 0.592)])
        make(f"Sani_rameno_{i}", S, lambda bm, pts=pts: sweep(bm, pts, 0.0145), pl, 2, f"{INT}; prurez odhad",
             f"saci rameno valce {i}: ze sberne casti vzadu pres kryt vahadel dopredu k hlave",
             "Prasklé rameno nebo těsnění = falešný vzduch, chudá směs a vynechávání.",
             foto="prestaveno pres kryt vahadel dopredu (vykres 3105)")
        t = bpy.data.objects.get(f"LPG_tryska_{i}")
        if t:
            ctr = sum(bbox(t), Vector()) / 2
            tgt = Vector((0.092, y0 * 0.6 + yr * 0.4, 0.752))
            t.matrix_world = Matrix.Translation(tgt - ctr) @ t.matrix_world
            t["foto_L4"] = "posunuto s ramenem sani, misto odhad"
            h = bpy.data.objects.get(f"LPG_hadicka_{i}")
            if h and h.type == "CURVE":
                p = min((q for sp in h.data.splines for q in sp.points),
                        key=lambda q: (h.matrix_world @ Vector(q.co[:3]) - ctr).length)
                w = h.matrix_world.inverted() @ (h.matrix_world @ Vector(p.co[:3]) + tgt - ctr)
                p.co = (*w, 1)
    for n in ("Vzduchovy_filtr_skrin", "Vzduchovy_filtr_viko", "Vzduchovy_filtr_vlozka"):   # dno nad rameny
        o = bpy.data.objects.get(n)
        if o:
            mw, mi = o.matrix_world, o.matrix_world.inverted()
            for v in o.data.vertices:
                p = mw @ v.co
                if p.x < 0.292 and p.z < 0.742:
                    p.z = 0.738 + max(0, p.z - 0.70) * 0.12
                    v.co = mi @ p
            o.data.update()
    h = bpy.data.objects.get("Palivove_vedeni")
    if h and h.type == "CURVE":                                   # benzin k liste vpredu
        rail = bpy.data.objects.get("Palivova_lista_pripojka")
        if rail:
            q = h.data.splines[0].points[-1]
            a = h.data.splines[0].points[0]
            tgt = sum(bbox(rail), Vector()) / 2
            e = q if (h.matrix_world @ Vector(q.co[:3])).x > (h.matrix_world @ Vector(a.co[:3])).x else a
            e.co = (*(h.matrix_world.inverted() @ tgt), 1)


def ignition():
    S = "Zapalovani"
    blk = M("LV_civka", (0.045, 0.045, 0.05), 0, 0.45)
    steel = M("LV_ocel", (0.60, 0.61, 0.63), 0.9, 0.35)
    red = M("LV_kabel_VN", (0.07, 0.07, 0.08), 0, 0.5)
    cx, cy, cz = -0.034, -0.125, 0.690
    ty = [cy + k for k in (0.043, 0.021, -0.015, -0.037)]         # 4 vystupy ve dvou parech

    def coil(bm):
        slab(bm, (cx, cy, cz), (0.042, 0.112, 0.062))
        slab(bm, (cx, cy, cz + 0.034), (0.048, 0.118, 0.008))
        for y in (cy + 0.040, cy - 0.030):
            slab(bm, (cx - 0.010, y, cz - 0.036), (0.022, 0.020, 0.016))
        slab(bm, (cx, cy - 0.064, cz + 0.030), (0.024, 0.022, 0.014))
    make("Zapalovaci_civka", S, coil, blk, 2, f"{COIL}; OE 8200702693 = Valeo 245195; rozmer telesa odhad z vykresu",
         "jeden blok se 4 vystupy ve dvou parech, prisroubovany na ZADNI strane saciho potrubi (k prepazce), bliz k "
         "rozvodum. Tri srouby Torx T30.", foto="presunuta z konce hlavy dozadu na saci potrubi podle vykresu 3232")
    for i, p in enumerate([(cx - 0.024, cy + 0.040, cz - 0.036), (cx - 0.024, cy - 0.030, cz - 0.036)], 1):
        make(f"Civka_sroub_{i}", S, lambda bm, p=p: lathe(bm, p, (1, 0, 0), [(0, 0), (0, 0.0055), (0.006, 0.0055),
                                                                            (0.006, 0.003), (0.03, 0.003), (0.03, 0)], 12),
             steel, 3, COIL, "sroub civky (3), Torx T30")
    make("Civka_sroub_3", S, lambda bm: lathe(bm, (cx, cy - 0.066, cz + 0.043), (0, 0, -1),
                                             [(0, 0), (0, 0.0055), (0.006, 0.0055), (0.006, 0.003), (0.03, 0.003), (0.03, 0)], 12),
         steel, 3, COIL, "treti sroub civky u konektoru, Torx T30")
    make("Konektor_civky", S, lambda bm: slab(bm, (cx, cy - 0.066, cz + 0.004), (0.026, 0.022, 0.030)), blk, 2, COIL,
         "konektor civky na konci u rozvodu (1 na obrazku 3231)")
    w = bpy.data.objects.get("Svazek_k_civce")
    if w and w.type == "CURVE":
        w.data.splines[0].points[-1].co = (*(w.matrix_world.inverted() @ Vector((cx, cy - 0.066, cz - 0.012))), 1)
        w["foto_L4"] = "konec prepojen ke konektoru civky vzadu; trasa odhad"
    for i, (y, yw) in enumerate(zip(ty, CYL), 1):
        base = Vector((cx, y, cz + 0.036))
        make(f"Civka_vystup_{i}", S, lambda bm, b=base: lathe(bm, b, (0, 0, 1), [(0, 0), (0, 0.0085), (0.018, 0.007), (0.018, 0)], 20),
             blk, 2, COIL, f"VN vystup civky ke svicce {i}; poradi vystupu neoverene, pred stazenim oznacit")
        make(f"Koncovka_VN_civka_{i}", S, lambda bm, b=base: lathe(bm, b + Vector((0, 0, .008)), (0, 0, 1),
                                                                  [(0, 0), (0, 0.0105), (0.020, 0.0095), (0.030, 0.0055), (0.030, 0)], 20),
             red, 2, COIL, f"koncovka kabelu {i} na civce")
        pair = -0.050 if i <= 2 else -0.165
        yo = pair + (0.006 if i % 2 else -0.006)
        pts = [tuple(base + Vector((0, 0, 0.036))), (cx + 0.004, (y + yo) / 2, 0.792), (0.010, yo, 0.8005), (0.055, yo, 0.8005),
               (0.088, yo, 0.790), (0.112, yo * 0.6 + yw * 0.4, 0.735), (0.165, yw - 0.004, 0.7215), (0.205, yw, 0.7225),
               (0.22, yw, 0.712)]
        p = spline(pts, 8)
        o = c.tube(f"Kabel_VN_{i}", [tuple(q) for q in p], 0.0035, bpy.data.collections[S], red)
        c.tag(o, S, 3, f"{COIL}; photos/IMG_20261220_121242952.jpg (4 kabely ve dvou parech pres saci potrubi)",
              f"VN kabel valce {i}: z civky vzadu nahoru pres saci potrubi, pod krytem filtru do sachty svicky. Delka v "
              f"modelu {length(p) * 1000:.0f} mm", KEEP.get(f"Kabel_VN_{i}", ""))
        o["foto_L4"] = "nova trasa podle vykresu 3231 a fotky"
        print(f"L4_Vyfuk: kabel VN {i} {length(p) * 1000:.0f} mm")
    make("Drzak_kabelu_VN", S, lambda bm: [slab(bm, (0.045, y, 0.7945), (0.010, 0.024, 0.009)) for y in (-0.050, -0.165)],
         M("LV_plast_sani", (0.06, 0.06, 0.065)), 2, f"{COIL}; {INT}", "dve prichytky dvojic kabelu na sacim potrubi")


def inside():
    """Dily, kterymi se olej dostava do valce: pistni krouzky a gufera ventilu (tvar obecny, D4F rozmer nenalezen)."""
    src = "https://www.autohints.com/renault-d4f-11l-75hp-inline-4-cylinder-engine-2981 (krouzky a gufera = spotreba oleje); rozmer obecny"
    steel, red = M("LV_ocel", (0.60, 0.61, 0.63), 0.9, 0.35), M("LV_gufero", (0.10, 0.35, 0.18), 0, 0.6)
    for i in range(1, 5):
        p = bpy.data.objects.get(f"Pist_{i}")
        if not p:
            continue
        lo, hi = bbox(p)
        ctr = (lo + hi) / 2
        make(f"Pistni_krouzky_{i}", "Motor",
             lambda bm: [lathe(bm, (ctr.x, ctr.y, hi.z - z), (0, 0, -1), [(0, 0.0315), (0, 0.0347), (h, 0.0347), (h, 0.0315), (0, 0.0315)], 56)
                         for z, h in ((0.005, 0.0012), (0.010, 0.0015), (0.015, 0.0025))],
             steel, 1, src, "dva tesnici krouzky a dole stiraci krouzek, ktery stira olej ze steny valce",
             "Zapečený nebo opotřebený stírací kroužek nechá na stěně olej, který shoří. Komprese přitom může být dobrá, "
             "protože tu drží horní dva kroužky.")
        for side in ("sani", "vyfuk"):
            v = bpy.data.objects.get(f"Ventily_{side}_{i}")
            if not v:
                continue
            lo, hi = bbox(v)
            x = (lo.x + hi.x) / 2
            make(f"Gufera_ventilu_{side}_{i}", "Motor",
                 lambda bm: [lathe(bm, (x, y, 0.612), (0, 0, 1), [(0, 0.0032), (0, 0.0065), (0.009, 0.0055), (0.009, 0.0032), (0, 0.0032)], 24)
                             for y in (lo.y + 0.0135, hi.y - 0.0135)],
                 red, 1, src, "gumova tesneni driku ventilu, brani oleji stekat po ventilu do valce",
                 "Ztvrdlé gufero: modrý kouř po startu nebo po dlouhém jezdění z kopce bez plynu; komprese dobrá.")


def apply():
    remember()
    back()
    exhaust()
    intake()
    ignition()
    inside()
