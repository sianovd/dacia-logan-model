"""Level 3: work package PredniNaprava - systems Predni_naprava (front McPherson axle) and Rizeni
(hydraulic power steering) of the Dacia Logan MCV II 1.2 16V (D4F 732/734), 2014.

Self-contained: builds only these two systems (refined from scripts/Podvozek_L2.py, which is
not loaded) and writes parts/PredniNaprava_L3.blend with one collection per system plus
previews renders/PredniNaprava_L3*.png.

Level rule: 3 = repair detail modelled AND key dimension/position sourced,
2 = sourced dimension/position, 1 = estimate. Sources per part in its `source` property,
dimension rows in reference/L3_PredniNaprava.csv, part-by-part status in stav/L3_PredniNaprava.md.

Run:  blender -b --factory-startup --python scripts/PredniNaprava_L3.py
Out:  parts/PredniNaprava_L3.blend, renders/PredniNaprava_L3*.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
GROUP = ("Predni_naprava", "Rizeni")

# --- sources ------------------------------------------------------------------------------------
S_EST = ("odhad podle usporadani platformy Renault/Dacia B0 (pseudo McPherson s trojuhelnikovym "
         "ramenem: largus.fr fiche technique Logan II 2014)")
S_CAR = ("https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/"
         "12+16v+75ch-1106475.html: rozchod 1493/1476, pseudo McPherson s trojuhelnikovym "
         "ramenem, posilovac hydraulicky, polomer otaceni 10,8 m")
S_IF = "ROZHRANI.md (pevny bod rozhrani mezi skupinami)"
S_RB_SUB = ("https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-perednego-podramnika: "
            "na pomocnem ramu jsou spodni kulove cepy (sevrene v tehlicich), vzpery ramu (horni srouby), "
            "uchyceni pohonne jednotky (tahlo), hreben rizeni (srouby hreben-ram), tlakove potrubi "
            "posilovace; pred spustenim ramu povolit sroub kardanu rizeni; ram jde dolu o ~20 cm na "
            "zavitovych tyckach Tav. 1747 misto 4 sroubu; po montazi seridit geometrii")
S_RB_STRUT = ("https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-stoyki-peredney-podveski: "
              "stojka drzena v tehlici srouby na spodku tlumice (oznacit polohu fixem), drzak brzdove "
              "hadice sroubem na stojce, nahore matice krytu (horni opora), pistnice s matici povolovanou "
              "specialnim klicem pri stazene pruzine")
S_RB_BEAR = ("https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-perednego-kolesnogo-podshipnika: "
             "naboj nalisovany v lozisku, lozisko v tehlici s pojistnym krouzkem, impulzni krouzek ABS "
             "na vnitrni strane (ke karoserii), trubky 36,5 / 50 / 65 / 70 mm na lisovani; matici "
             "poloosy nepovolovat ani nedotahovat s autem na kolech")
S_BEAR = ("loziskova sada SKF/FAG VKBA 3637: 37 x 72 x 37 ABS, pro LOGAN MCV II 1.2 i 1.2 LPG - "
          "https://shop.rolling.hu/catalog-item/SCHAEFFLER/passenger-cars-wheel-hub/18580; " + S_RB_BEAR)
S_FSHOCK = ("predni tlumic TRW JGM1152T: prumer 45, delka 350/503, pistnice 20, nahore cep - "
            "https://spareto.com/products/trw-shock-absorber/jgm1152t; " + S_RB_STRUT)
S_ARM = ("spodni rameno Delphi TC3920/TC3921 (OE 545010294R, 545017081R): delka 371, sirka 234, vyska "
         "92, plech, s kulovym cepem a silentbloky, Logan od 2010/2012 - "
         "https://spareto.com/products/delphi-track-control-arm/tc3920; tytez OE u FAG 821 1058 10 "
         "(Logan 2012-) - https://spareto.com/products/fag-track-control-arm/821-1058-10; " + S_RB_SUB)
S_SPRING = ("odhad podle sesterskeho Sandero II (stejna platforma, pro Logan II nepotvrzeno): GSP 36000151 "
            "(OE 540100658R) delka 313, vnejsi prumer 155, drat 12 - "
            "https://spareto.com/products/gsp-suspension-spring/36000151")
S_LINK = ("tycka stabilizatoru Logan II 1.2 16V: delka 74-80 mm (nejcasteji 78), zavit M8x1,25 - "
          "nabidky oscaro.com / piecesauto.fr nalezene vyhledavacem (stranky samy nenacteny, 403)")
S_ARBB = ("poduska stabilizatoru Logan (OE 6001547140): vnitrni prumer 23 mm - SASIC 4005153 / MAPCO 33127 "
          "nalezene vyhledavacem; zda plati pro Logan II 1.2, neovereno")
S_AXIAL = ("axialni kloub (OE 485211105R / 485213172R, Logan 2012-): Delphi TA2890 obrys 210 x 36 x 36 - "
           "https://spareto.com/products/delphi-tie-rod-axle-joint/ta2890; MOOG RE-AX-13417 delka 211, "
           "M14x1,5 / M14x1,5 - https://spareto.com/products/moog-tie-rod-axle-joint/re-ax-13417. "
           "Tentyz dil uvadi TRW JAR754 193 mm (https://www.autoersatzteile.de/13677987-trw) a Febi "
           "103018 185 mm s vnitrnim zavitem M14x1,5 (https://spareto.com/products/febi-bilstein-tie-rod-axle-joint/103018): "
           "ruzne zpusoby mereni; 210/211 je celkova delka vcetne pouzdra kloubu (Delphi obrys)")
S_TRE = ("koncovka tyce (OE 485202867R, Logan 2004-): kuzel 12,2 mm, zavit M14x1,5 - "
         "https://spareto.com/products/fag-tie-rod-end/840-1020-10; postup (kontramatice, matice cepu, "
         "stahovak Tav. 476): https://www.renaultbook.ru/en/Logan/2/chassis/steering")
S_RACK = ("hreben Elstock 11-1882 (JTEKT, OE 490011431R / 490014306R, Logan 2012-, levostranne rizeni): "
          "delka 1011, hydraulicky, 3,2 otacky volantu, vstup 11 / vystup 12 mm, otvory uchyceni 12 mm, "
          "vyska vstupniho hridele 85 - https://spareto.com/products/elstock-steering-gear/11-1882")
S_PUMP = ("cerpadlo TRW JPR1039 (OE 491101451R / 491108936R; Logan II a Logan MCV II 1.2 16V i LPG, "
          "2012-): hydraulicke (ZF), 100 bar, rozteC upevnovacich der 80 mm, saci pripojka 16 mm - "
          "https://www.onlinecarparts.co.uk/trw-12856308.html (udaje z vyhledavace, stranka 403)")
S_RES = ("prirucka Dacia NU 993-8 s. 4.11 (https://www.user-manual.dacia.com/sites/dacia/files/"
         "Sandero_2_-_993-8_FRA.pdf): nadobka oleje posilovace 4 nebo 5 podle motoru, ryska MINI/MAXI, "
         "kontrola za studena; poloha v motorovem prostoru odhad")

# --- key positions (m) ------------------------------------------------------------------------
R = c.WHEEL_RADIUS                  # 0.311
FY = c.TRACK_FRONT / 2              # 0.7465
ET = 0.040
HUB_F = FY + ET                     # wheel face = outer face of the disc hat (Brzdy keeps it)
HUB_FL = HUB_F - 0.0062             # hub flange face 0.2 mm inside the 6 mm disc hat (Brzdy hat 0.7805..0.7865); gap avoids a coplanar clash
SIDES = ((1, "L"), (-1, "P"))       # +Y = left = driver side (LHD)
STRUT_A = (0.0, 0.622, 0.390)       # strut axis bottom (in the clevis), |y|
STRUT_B = (0.0, 0.560, 0.850)       # strut axis top; mount top Z 0.877 = ROZHRANI
BJ = (0.0, 0.672, 0.165)            # lower ball joint centre, |y|
RACK_X, RACK_Z = -0.180, 0.300      # rack axis on top of the subframe crossmember (odhad)
RACK_HALF = 1.011 / 2               # Elstock 11-1882: 1011 mm between axial-joint thread ends
AX_LEN = 0.210                      # axial joint overall length (Delphi TA2890 210, MOOG 211)
AX_IN = RACK_HALF - AX_LEN          # 0.2955: inner face of the axial-joint housing
TRE_BALL = (RACK_X, 0.590, 0.318)   # outer tie-rod ball (|y|), under the steering-arm eye
FW = Vector((-0.590, 0.320, 0.530))  # steering column joint (ROZHRANI)
PUMP = (0.390, -0.237, 0.565)       # moved from ROZHRANI (0.30, -0.30, 0.55): see stav, out of the engine block
BELT_Y = -0.270                     # accessory belt plane (Pohon Remen_prislusenstvi y -0.275..-0.265)
RES = (0.170, -0.500, 0.660)        # power-steering reservoir (odhad), clear of the LPG harness

ACC_R = ("Po nehodě zkontrolovat: ")
ACC_FR = (ACC_R + "geometrii (sbíhavost, odklon, záklon) – když volant stojí šikmo nebo auto "
          "táhne doprava, je něco na pravé straně ohnuté; ")

c.reset_scene()
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
mats["pruzina"] = c.material("Pruzina", (0.75, 0.80, 0.30, 1.0))
mats["pryz"] = c.material("Pryz", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mats["hadice_ps"] = c.material("Hadice_posilovace", (0.15, 0.15, 0.35, 1.0))
mats["ocel"] = c.material("Ocel_svetla", (0.70, 0.72, 0.75, 1.0), metallic=0.7, roughness=0.35)
mats["sroub"] = c.material("Sroub_zinek", (0.85, 0.80, 0.45, 1.0), metallic=0.8, roughness=0.3)
mats["nadobka"] = c.material("Nadobka", (0.92, 0.90, 0.80, 1.0))
mats["litina"] = c.material("Litina_tehlice", (0.32, 0.34, 0.36, 1.0), metallic=0.4, roughness=0.6)


def put(obj, system, source=S_EST, note="", poruchy="", level=1):
    c.tag(obj, system, level, source, note, poruchy)
    return obj


# --- geometry helpers ---------------------------------------------------------------------------
def flat_caps(obj, smooth=True):
    for p in obj.data.polygons:
        p.use_smooth = smooth and len(p.vertices) == 4
    return obj


def _finish(name, bm, system, mat, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])
    return flat_caps(obj, smooth)


def rod(name, p1, p2, r, system, mat=None, seg=16, r2=None):
    """Cylinder (or cone with r2) from point p1 to point p2."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2,
                          depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    for v in bm.verts:
        v.co = rot @ v.co + (p1 + p2) / 2
    return _finish(name, bm, system, mat)


def hexnut(name, p1, p2, af, system, mat=None):
    """Hex nut or bolt head between p1 and p2; af = width across flats."""
    return rod(name, p1, p2, af / math.sqrt(3), system, mat or mats["sroub"], seg=6)


def bolt(name, head, tip, d, af, head_h, system, nut_at=None):
    """Bolt: hex head at `head`, shank to `tip`, optional nut centred at fraction nut_at."""
    head, tip = Vector(head), Vector(tip)
    ax = (tip - head).normalized()
    parts = [rod(f"_sh{name}", tuple(head), tuple(tip), d / 2, system, mats["sroub"], seg=10)]
    obj = hexnut(name, tuple(head - ax * head_h), tuple(head), af, system)
    if nut_at is not None:
        n0 = head + (tip - head) * nut_at
        parts.append(hexnut(f"_nt{name}", tuple(n0), tuple(n0 + ax * d * 0.8), af, system))
    return merge(obj, parts)


def obox(name, center, size, system, mat=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    m = Euler(rot).to_matrix()
    for v in bm.verts:
        v.co = m @ Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(center)
    obj = _finish(name, bm, system, mat)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def ball(name, center, r, system, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=r)
    for v in bm.verts:
        v.co += Vector(center)
    return _finish(name, bm, system, mat)


def lathe_axis(name, profile, base, axis, system, mat=None, seg=32, smooth=True):
    """Revolve a closed (radius, t) profile around the line base + t*axis."""
    base, axis = Vector(base), Vector(axis).normalized()
    u = Vector((1, 0, 0)) if abs(axis.x) < 0.9 else Vector((0, 1, 0))
    u = (u - axis * u.dot(axis)).normalized()
    w = axis.cross(u)
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        d = u * math.cos(a) + w * math.sin(a)
        rings.append([bm.verts.new(base + axis * t + d * r) for r, t in profile])
    n = len(profile)
    for i in range(seg):
        a, b = rings[i], rings[(i + 1) % seg]
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new((a[j], a[k], b[k], b[j]))
    return _finish(name, bm, system, mat, smooth)


def slab(name, outline, z_of, thick, system, mat=None):
    """Plate from an (x, y) outline, top surface at z_of(x, y), thickness down."""
    bm = bmesh.new()
    top = [bm.verts.new((x, y, z_of(x, y))) for x, y in outline]
    bot = [bm.verts.new((x, y, z_of(x, y) - thick)) for x, y in outline]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((top[i], bot[i], bot[j], top[j]))
    return _finish(name, bm, system, mat, smooth=False)


def sweep(name, pts, w, h, system, mat=None, h_end=None):
    """Box section w x h (h along the local 'up') swept along a polyline: pressed rails, arms."""
    pts = [Vector(p) for p in pts]
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-6 else Vector((0, 1, 0))
        up = side.cross(t).normalized()
        hh = h if h_end is None else h + (h_end - h) * i / (len(pts) - 1)
        rings.append([bm.verts.new(p + side * sx * w / 2 + up * sz * hh / 2)
                      for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for a, b in zip(rings, rings[1:]):
        for j in range(4):
            k = (j + 1) % 4
            bm.faces.new((a[j], a[k], b[k], b[j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    obj = _finish(name, bm, system, mat, smooth=False)
    return obj


def merge(target, others):
    bm = bmesh.new()
    bm.from_mesh(target.data)
    for o in others:
        me = o.data.copy()
        me.transform(o.matrix_world)
        if me.materials and me.materials[0]:
            mat = me.materials[0]
            if mat.name not in target.data.materials:
                target.data.materials.append(mat)
            idx = list(target.data.materials).index(mat)
            for p in me.polygons:
                p.material_index = idx
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        bpy.data.objects.remove(o)
    bm.to_mesh(target.data)
    bm.free()
    return target


def boolean_cut(obj, cutters):
    for i, cut in enumerate(cutters):
        mod = obj.modifiers.new(f"Cut{i}", "BOOLEAN")
        mod.object = cut
        mod.operation = "DIFFERENCE"
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut)
    return obj


def tube(name, pts, r, system, mat=None, smooth=True):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    if smooth:
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(len(pts) - 1)
        for bp, co in zip(sp.bezier_points, pts):
            bp.co = co
            bp.handle_left_type = bp.handle_right_type = "AUTO"
    else:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, co in zip(sp.points, pts):
            p.co = (*co, 1)
    obj = bpy.data.objects.new(name, cu)
    cols[system].objects.link(obj)
    obj.data.materials.append(mat or mats[system])
    return obj


def spring(name, p1, p2, mean_r, wire_r, turns, system, mat=None, closed=0.6):
    """Coil spring with closed (flat) end coils: `closed` turns at each end without pitch."""
    p1, p2 = Vector(p1), Vector(p2)
    ax = p2 - p1
    L = ax.length
    a = ax.normalized()
    u = Vector((1, 0, 0)) if abs(a.x) < 0.9 else Vector((0, 1, 0))
    u = (u - a * u.dot(a)).normalized()
    w = a.cross(u)
    steps = int(turns * 20)
    active = turns - 2 * closed
    pts = []
    for i in range(steps + 1):
        tt = turns * i / steps
        if tt < closed:
            h = wire_r + 2 * wire_r * tt / closed * 0.5
        elif tt > turns - closed:
            h = L - wire_r - 2 * wire_r * (turns - tt) / closed * 0.5
        else:
            h0, h1 = 2 * wire_r, L - 2 * wire_r
            h = h0 + (h1 - h0) * (tt - closed) / active
        ang = 2 * math.pi * tt
        pts.append(tuple(p1 + a * h + (u * math.cos(ang) + w * math.sin(ang)) * mean_r))
    return tube(name, pts, wire_r, system, mat or mats["pruzina"], smooth=False)


def strut_at(s, z):
    a, b = Vector(STRUT_A), Vector(STRUT_B)
    p = a + (b - a) * ((z - a.z) / (b.z - a.z))
    return (p.x, s * p.y, p.z)


def m(p, s):
    return (p[0], s * p[1], p[2])


# =================================================================================================
# PREDNI NAPRAVA - subframe
# =================================================================================================
SUB_Z = 0.175
sub = sweep("Pomocny_ram", [(-0.215, 0.300, 0.180), (-0.215, -0.300, 0.180)], 0.080, 0.050, "Predni_naprava")
parts = []
for s in (1, -1):
    rail = [(0.150, s * 0.500, 0.168), (0.070, s * 0.335, SUB_Z), (-0.020, s * 0.290, SUB_Z),
            (-0.150, s * 0.295, SUB_Z), (-0.205, s * 0.360, SUB_Z), (-0.240, s * 0.470, 0.168)]
    parts.append(sweep(f"_rail{s}", rail, 0.060, 0.042, "Predni_naprava"))
    for x0, y0 in ((0.150, 0.500), (-0.240, 0.470)):          # body mounting pads (4 bolts)
        parts.append(rod(f"_pad{s}{x0}", (x0, s * y0, 0.150), (x0, s * y0, 0.179), 0.030, "Predni_naprava"))
    for xc in (0.036, -0.036):                                # front-bush fork (bolt along X)
        parts.append(obox(f"_fork{s}{xc}", (xc, s * 0.318, 0.176), (0.006, 0.070, 0.048), "Predni_naprava"))
    for zc in (0.141, 0.247):                                 # rear-bush bracket plates (vertical bolt)
        parts.append(slab(f"_rbp{s}{zc}", [(-0.235, s * 0.360), (-0.150, s * 0.330), (-0.140, s * 0.420),
                                            (-0.170, s * 0.462), (-0.215, s * 0.445)][::s],
                          lambda x, y, zc=zc: zc + 0.003, 0.006, "Predni_naprava"))
    parts.append(obox(f"_arbf{s}", (-0.290, s * 0.250, 0.169), (0.090, 0.060, 0.006), "Predni_naprava"))
    parts.append(obox(f"_rbw{s}", (-0.195, s * 0.350, 0.194), (0.030, 0.006, 0.112), "Predni_naprava"))
merge(sub, parts)
put(sub, "Predni_naprava", S_RB_SUB,
    "pomocny ram (berceau): zadni pricnik (nese hreben a tahlo motoru) + 2 lisovane podelniky se "
    "4 podlozkami sroubu ke karoserii, vidlice predniho silentbloku ramene (sroub podelne) a "
    "konzola zadniho svisleho silentbloku. Co na ram patri, je ze zdroje; tvar a rozmery odhad.",
    ACC_R + "ohnutí rámu zespodu (převrácení, náraz na kámen/obrubník) – nesedí geometrie a nejde "
    "seřídit; hledat promáčknutí a odřený lak. Koroze podložek šroubů. Rám se spouští jen při "
    "výměně hřebenu nebo spojky: nejdřív povolit šroub kardanu řízení, podepřít motor, místo 4 "
    "šroubů dát závitové tyče (Tav. 1747), spustit o ~20 cm; po montáži geometrie.", level=1)

for s, sn in SIDES:
    for x0, y0, pn in ((0.150, 0.500, "P"), (-0.240, 0.470, "Z")):
        put(bolt(f"Sroub_pomocneho_ramu_{pn}{sn}", (x0, s * y0, 0.150), (x0, s * y0, 0.232), 0.012, 0.018,
                 0.010, "Predni_naprava"),
            "Predni_naprava", S_RB_SUB, "sroub ramu do podelniku karoserie (zdola); prumer M12 a klic odhad",
            "Zarezlý šroub rámu ve vařené matici podélníku – před povolením namočit WD-40, při "
            "utržení se matice v podélníku musí vyvrtat/převařit. Vždy dotáhnout předepsaným momentem.")
    put(sweep(f"Vzpera_pomocneho_ramu_{sn}", [(-0.245, s * 0.475, 0.172), (-0.400, s * 0.500, 0.185),
                                              (-0.520, s * 0.505, 0.200)], 0.040, 0.006, "Predni_naprava"),
        "Predni_naprava", S_RB_SUB, "plocha vzpera od zadniho rohu ramu dozadu ke karoserii (horni sroub "
        "do podlahy); tvar, delka a poloha odhad",
        "Ohnutá vzpěra (náraz zespodu) nebo zarezlý horní šroub; vzpěra drží rám proti podélnému "
        "posunu – bez ní klepání při brždění.")
# engine rear mount (torque rod, Pohon) bracket on the crossmember front
br = obox("Konzola_tahla_motoru", (-0.155, 0.058, 0.232), (0.040, 0.006, 0.054), "Predni_naprava")
merge(br, [obox("_kt2", (-0.155, 0.102, 0.232), (0.040, 0.006, 0.054), "Predni_naprava"),
           obox("_kt3", (-0.165, 0.080, 0.208), (0.060, 0.050, 0.006), "Predni_naprava"),
           bolt("_ktb", (-0.143, 0.050, 0.250), (-0.143, 0.112, 0.250), 0.010, 0.016, 0.008, "Predni_naprava")])
put(br, "Predni_naprava", S_RB_SUB, "vidlice na predni strane zadniho pricniku pro zadni tahlo motoru "
    "(tahlo = Pohon) se sroubem napric; poloha podle konce tahla Pohonu, tvar odhad",
    "Vytlučené pouzdro táhla motoru (Pohon) se projeví rázem při rozjezdu/řazení; šroub ve vidlici "
    "zkontrolovat, zda nepovolil.")

# =================================================================================================
# per side: strut, spring, top mount, knuckle, bearing, hub, lower arm, anti-roll bar link
# =================================================================================================
for s, sn in SIDES:
    n = "P" + sn
    right = sn == "P"
    rp = ACC_FR if right else ""

    # --- strut (TRW JGM1152T: body 45, rod 20) ------------------------------------------------------
    body = rod(f"Tlumic_predni_{n}", strut_at(s, 0.470), strut_at(s, 0.660), 0.0225, "Predni_naprava", seg=24)
    cl0, cl1 = strut_at(s, 0.390), strut_at(s, 0.475)
    clev = rod(f"Vidlice_tlumice_{n}", cl0, cl1, 0.0265, "Predni_naprava", seg=24)
    merge(clev, [obox(f"_clv{n}{k}", (k * 0.026, strut_at(s, 0.43)[1] - s * 0.020, 0.430), (0.006, 0.050, 0.085),
                      "Predni_naprava") for k in (1, -1)])
    put(clev, "Predni_naprava", S_RB_STRUT, "vidlice privarena na spodku pouzdra tlumice (soucast stojky): "
        "objimka + 2 lice se dvema otvory, do ni vchazi horni ucho tehlice; tvar odhad",
        rp + "Prasklý svar vidlice nebo vytlučené otvory: klepání, kolo mění odklon – stojka se mění celá.",
        level=1)
    put(body, "Predni_naprava", S_FSHOCK,
        "pouzdro tlumice prumer 45 (TRW JGM1152T), dole vidlice (Vidlice_tlumice), 2 srouby podelne do "
        "tehlice; delka stojky v modelu 460 mm (katalog 350-503)",
        rp + ("ohnutou stojku (pouzdro u těhlice) – po bočním nárazu do kola se ohne právě tady. "
              if right else "") + "Vyteklý nebo unavený tlumič: houpání, ťukání přes nerovnosti, auto "
        "„plave“, vybrané plošky na pneu, delší brzdná dráha. Měnit v páru. Před povolením šroubů "
        "vidlice označit polohu fixem (drží odklon).", level=3)
    for k, zb in ((1, 0.410), (2, 0.452)):
        y0 = strut_at(s, zb)[1] - s * 0.022
        put(bolt(f"Sroub_vidlice_tlumice_{n}_{k}", (0.040, y0, zb), (-0.045, y0, zb), 0.014, 0.021, 0.010,
                 "Predni_naprava", nut_at=0.86),
            "Predni_naprava", S_RB_STRUT, "sroub vidlice tlumic-tehlice (2 kusy), podelne s matici vzadu; "
            "M14 a klic 21 odhad",
            "Povolené šrouby vidlice: klepání a změna odklonu; zarezlé: namočit, při výměně stojky "
            "nové šrouby a matice.")
    put(obox(f"Drzak_hadice_na_stojce_{n}", (-0.028, strut_at(s, 0.540)[1], 0.540), (0.030, 0.004, 0.024),
             "Predni_naprava"),
        "Predni_naprava", S_RB_STRUT, "plech s otvorem na stojce pro drzak brzdove hadice (1 sroub); "
        "hadice = Brzdy; poloha na stojce odhad",
        "Hadice v držáku: při výměně stojky povolit jen šroub držáku, hadici nerozpojovat.")
    put(rod(f"Pistnice_predni_{n}", strut_at(s, 0.660), strut_at(s, 0.872), 0.010, "Predni_naprava", mats["ocel"]),
        "Predni_naprava", S_FSHOCK, "pistnice 20 mm; nahore zavit s matici (povoluje se specialnim klicem "
        "s drzenim sestihranu na pistnici)",
        "Rezavá nebo poškrábaná pístnice zničí těsnění – tlumič začne téct. Matici pístnice povolovat "
        "jen se staženou pružinou (stahovák), jinak pružina vystřelí.", level=2)
    put(merge(rod(f"Doraz_prachovka_{n}", strut_at(s, 0.670), strut_at(s, 0.800), 0.018, "Predni_naprava",
                  mats["pryz"], r2=0.016),
              [rod(f"_dor{n}", strut_at(s, 0.760), strut_at(s, 0.805), 0.024, "Predni_naprava", mats["pryz"])]),
        "Predni_naprava", S_RB_STRUT, "prachovka pistnice a pryzovy doraz (pod horni miskou); tvar odhad",
        "Roztržená prachovka: písek na pístnici – zničí těsnění tlumiče. Rozpadlý doraz: tvrdý úder "
        "při propružení. Měnit spolu s tlumičem (sada prachovka + doraz).")
    put(rod(f"Miska_pruziny_predni_{n}", strut_at(s, 0.638), strut_at(s, 0.646), 0.079, "Predni_naprava"),
        "Predni_naprava", S_EST, "spodni miska pruziny privarena ke stojce (nad pneu)",
        "Koroze misky – pružina se může ulomit u konce.")
    put(spring(f"Pruzina_predni_{n}", strut_at(s, 0.646), strut_at(s, 0.812), 0.0715, 0.006, 4.5,
               "Predni_naprava"),
        "Predni_naprava", S_SPRING, "vinuta pruzina vnejsi prumer 155, drat 12 (Sandero II, pro Logan II "
        "nepotvrzeno); volna delka 313, v modelu stlacena pod vahou auta na ~166 (odhad), 4,5 zavitu",
        "Prasklý spodní konec pružiny: klepání při zatáčení, auto na jedné straně níž, pneu se může "
        "o pružinu proříznout. Sednutá pružina: menší světlá výška. Výměna jen se stahovákem.")
    top = rod(f"Horni_ulozeni_{n}", strut_at(s, 0.812), strut_at(s, 0.822), 0.080, "Predni_naprava", mats["ocel"])
    merge(top, [rod(f"_tmr{n}", strut_at(s, 0.822), strut_at(s, 0.858), 0.060, "Predni_naprava", mats["pryz"]),
                rod(f"_tmc{n}", strut_at(s, 0.858), strut_at(s, 0.862), 0.075, "Predni_naprava", mats["ocel"]),
                hexnut(f"_tmn{n}", strut_at(s, 0.862), strut_at(s, 0.877), 0.022, "Predni_naprava")])
    put(top, "Predni_naprava", S_IF + "; " + S_RB_STRUT,
        "horni opora: horni miska pruziny, pryzovy silentblok ve vezi tlumice, nahore kryt s matici "
        "pistnice (horni bod Z 0,877 a Y +-0,561 = rozhrani); klic matice 22 odhad",
        "Opotřebovaná pryž horní opory: klepání nahoře přes nerovnosti, volant se nevrací. Na Loganech "
        "častá závada. Mění se celá stojka vyndaná z auta, stahovákem.", level=2)
    put(lathe_axis(f"Lozisko_horni_opory_{n}", [(0.030, 0.0), (0.058, 0.0), (0.058, 0.012), (0.030, 0.012)],
                   strut_at(s, 0.822), Vector(strut_at(s, 0.9)) - Vector(strut_at(s, 0.8)), "Predni_naprava",
                   mats["ocel"]),
        "Predni_naprava", S_EST, "axialni lozisko pod horni oporou (otaci se se stojkou pri rizeni)",
        "Zadřené nebo rezavé ložisko horní opory: cvakání a vrzání při točení volantem na místě, "
        "pružina „skáče“, volant se nevrací. Mění se s horní oporou.")

    # --- knuckle (cast) ---------------------------------------------------------------------------
    hz = R
    kn = lathe_axis(f"Tehlice_{n}", [(0.036, 0.0), (0.050, 0.0), (0.050, 0.044), (0.036, 0.044)],
                    (0, s * 0.690, hz), (0, s, 0), "Predni_naprava", mats["litina"])
    ear = strut_at(s, 0.430)
    kparts = [
        sweep(f"_kup{n}", [(0.0, s * 0.712, hz + 0.058), (0.0, s * 0.684, 0.375),
                           (0.0, ear[1] - s * 0.020, 0.400)], 0.046, 0.020, "Predni_naprava", h_end=0.016),
        obox(f"_kear{n}", (0.0, ear[1] - s * 0.020, 0.432), (0.046, 0.016, 0.070), "Predni_naprava"),
        sweep(f"_klo{n}", [(0.0, s * 0.712, hz - 0.050), (0.0, s * 0.700, 0.240), (0.0, s * 0.674, 0.205)],
              0.044, 0.020, "Predni_naprava"),
        rod(f"_kbj{n}", (0.0, s * 0.672, 0.180), (0.0, s * 0.672, 0.220), 0.019, "Predni_naprava"),
        obox(f"_kbp{n}", (0.0, s * 0.652, 0.200), (0.040, 0.026, 0.030), "Predni_naprava"),
        sweep(f"_karm{n}", [(-0.054, s * 0.680, hz + 0.012), (-0.072, s * 0.655, 0.326), (-0.120, s * 0.625, 0.332),
                            (TRE_BALL[0], s * TRE_BALL[1], TRE_BALL[2] + 0.018)], 0.026, 0.014, "Predni_naprava"),
        rod(f"_keye{n}", (TRE_BALL[0], s * TRE_BALL[1], TRE_BALL[2] + 0.012),
            (TRE_BALL[0], s * TRE_BALL[1], TRE_BALL[2] + 0.036), 0.016, "Predni_naprava"),
        rod(f"_kabs{n}", (-0.062, s * 0.672, hz + 0.055), (-0.062, s * 0.692, hz + 0.055), 0.012, "Predni_naprava"),
    ]
    for ang in (math.radians(125), math.radians(195)):          # caliper-bracket lugs behind the axle
        kparts.append(obox(f"_klug{n}{ang:.1f}", (0.078 * math.cos(ang), s * 0.712, hz + 0.078 * math.sin(ang)),
                           (0.030, 0.026, 0.026), "Predni_naprava"))
    for o in kparts:
        o.data.materials.clear()
        o.data.materials.append(mats["litina"])
    merge(kn, kparts)
    put(kn, "Predni_naprava", S_RB_BEAR + "; " + S_RB_STRUT,
        "litá tehlice: skrin loziska (otvor 72), nahore ucho do vidlice tlumice, dole oko kuloveho cepu "
        "se svernym sroubem, vzadu otocna paka rizeni s okem koncovky, 2 ucha pro drzak trmenu, otvor "
        "snimace ABS; tvar zjednoduseny, mira otvoru loziska ze zdroje",
        rp + ("ohnutou otočnou páku nebo těhlici – kolo je pak mimo sbíhavost i po seřízení tyčí; "
              "porovnat úhly vlevo a vpravo. " if right else "") + "Povolené šrouby vidlice: klepání, "
        "mění se odklon. Výměna ložiska = těhlici vyndat a lisovat (lis, trubky 36,5/50/65/70 mm).", level=2)
    put(bolt(f"Sroub_kuloveho_cepu_{n}", (0.030, s * 0.652, 0.200), (-0.030, s * 0.652, 0.200), 0.010, 0.016,
             0.008, "Predni_naprava", nut_at=0.85),
        "Predni_naprava", S_RB_SUB, "sverny sroub oka tehlice drzi cep spodniho ramene (cep se vyklepne "
        "pacidlem, ne stahovakem); sroub jde v zarezu cepu - bez nej cep nevyjde. Rozmer M10 odhad",
        "Zarezlý svěrný šroub nebo čep v oku: namočit, šroub vyklepat, oko lehce roztáhnout klínem; "
        "šroub měnit za nový.")

    # --- bearing, circlip, ABS ring, hub ------------------------------------------------------------
    put(lathe_axis(f"Lozisko_predni_{n}", [(0.0185, 0.0), (0.036, 0.0), (0.036, 0.037), (0.0185, 0.037)],
                   (0, s * 0.692, hz), (0, s, 0), "Predni_naprava", mats["ocel"], seg=48),
        "Predni_naprava", S_BEAR, "dvourade kulickove lozisko 37 x 72 x 37 (VKBA 3637, verze s ABS) "
        "nalisovane v tehlici",
        (ACC_R + "ložisko po tvrdém nárazu do kola (vůle, hučení). " if right else "")
        + "Opotřebované ložisko: hučení rostoucí s rychlostí, mění se při zatáčení, vůle kola. Výměna: "
        "vylisovat náboj (trubka 36,5), sundat pojistný kroužek, ložisko lisovat přes vnější kroužek "
        "(70 mm), náboj přes vnitřní (50 mm). Matici poloosy povolovat jen s autem na zvedáku.", level=3)
    put(lathe_axis(f"Pojistny_krouzek_loziska_{n}", [(0.034, 0.0), (0.039, 0.0), (0.039, 0.0015), (0.034, 0.0015)],
                   (0, s * 0.6885, hz), (0, s, 0), "Predni_naprava", mats["ocel"]),
        "Predni_naprava", S_RB_BEAR, "pojistny krouzek loziska ve dráZce tehlice (vnitrni strana)",
        "Zapomenutý nebo nedosazený kroužek: ložisko „putuje“ a hučí. Kleště na pojistné kroužky.", level=1)
    put(lathe_axis(f"Impulzni_krouzek_ABS_{n}", [(0.022, 0.0), (0.032, 0.0), (0.032, 0.002), (0.022, 0.002)],
                   (0, s * 0.690, hz), (0, s, 0), "Predni_naprava", mats["pryz"]),
        "Predni_naprava", S_RB_BEAR, "magneticky impulzni krouzek ABS na vnitrni strane loziska (proti "
        "nemu cte snimac ABS v tehlici; snimac = Brzdy)",
        "Krouzek se nesmí poškodit ani zmagnetovat (žádné značky na ložisko); ložisko nalisovat "
        "kroužkem dovnitř, jinak svítí ABS.", level=1)
    hub = rod(f"Naboj_predni_{n}", (0, s * 0.694, hz), (0, s * (HUB_FL - 0.0095), hz), 0.0184, "Predni_naprava", seg=24)
    put(hub, "Predni_naprava", S_RB_BEAR, "naboj s drazkovanim pro poloosu, nalisovany do vnitrniho krouzku "
        "loziska (poloosa a jeji matice = Pohon)",
        "Povolená matice poloosy: klepání, zničí ložisko. Matice se dotahuje na moment a "
        "nepoužívá se znovu.", level=2)
    fl = lathe_axis(f"Priruba_naboje_{n}", [(0.0185, 0.0), (0.060, 0.0), (0.060, 0.0095), (0.0295, 0.0095),
                                           (0.0295, 0.0155), (0.0185, 0.0155)],
                    (0, s * (HUB_FL - 0.0095), hz), (0, s, 0), "Predni_naprava", seg=48, smooth=False)
    boolean_cut(fl, [c.cylinder(f"_flh{n}{k}", (0.050 * math.cos(math.pi / 4 + k * math.pi / 2), s * (HUB_F - 0.011),
                                                hz + 0.050 * math.sin(math.pi / 4 + k * math.pi / 2)),
                                0.006, 0.03, cols["Predni_naprava"], axis="Y", segments=12) for k in range(4)])
    put(fl, "Predni_naprava", "4x100, sroub M12x1,5: https://tirewheelguide.com/sizes/dacia/logan/2014/",
        "priruba naboje se 4 zavity M12x1,5 na rozteci 100 a stredicim nakrkem 60 pro kotouc/kolo; "
        "mezi prirubu a kolo se vklada klobouk kotouce",
        "Rez na dosedací ploše: kotouč nesedí rovně – házení, tlukot při brždění. Při výměně kotouče "
        "plochu očistit drátěným kartáčem. Kolové šrouby 105 Nm křížem.", level=3)

    # --- lower arm (Delphi TC3920: 371 x 234 x 92) -----------------------------------------------
    outline = [(0.018, 0.680), (0.024, 0.600), (0.022, 0.372), (-0.024, 0.372), (-0.060, 0.418),
               (-0.140, 0.408), (-0.190, 0.398), (-0.204, 0.420), (-0.196, 0.448), (-0.150, 0.466),
               (-0.070, 0.600), (-0.018, 0.680)]
    pts = [(x, s * y) for x, y in outline]
    if s < 0:
        pts = pts[::-1]
    arm = slab(f"Spodni_rameno_{n}", pts, lambda x, y: 0.190 - 0.012 * (abs(y) - 0.372) / 0.31, 0.020,
               "Predni_naprava")
    merge(arm, [rod(f"_ajh{n}", (BJ[0], s * BJ[1], 0.150), (BJ[0], s * BJ[1], 0.180), 0.020, "Predni_naprava"),
                rod(f"_afs{n}", (-0.030, s * 0.345, 0.176), (0.030, s * 0.345, 0.176), 0.024, "Predni_naprava"),
                rod(f"_ars{n}", (-0.170, s * 0.420, 0.148), (-0.170, s * 0.420, 0.240), 0.034, "Predni_naprava")])
    put(arm, "Predni_naprava", S_ARM,
        "spodni trojuhelnikove rameno (lisovany plech) s nalisovanym kulovym cepem, predni silentblok "
        "vodorovne (osa podelne), zadni velky silentblok svisle; obrys 371 x 234 x 92 ze zdroje, "
        "prolisy zjednodusene",
        rp + ("ohnuté rameno (náraz pravým kolem do překážky nebo obrubníku) – rozjetý záklon a "
              "rozvor vpravo, auto táhne. " if right else "") + "Opotřebované silentbloky ramene: klepání, "
        "kolo ujíždí při brždění, cukání volantu. Rameno se mění celé s čepem i silentbloky: vyndat "
        "svěrný šroub čepu v těhlici, čep vypáčit, povolit přední (podélný) a zadní (svislý) šroub. "
        "Šrouby silentbloků dotahovat až s autem na kolech (jinak se pryž zkroutí).", level=3)
    put(rod(f"Silentblok_ramene_predni_{n}", (-0.032, s * 0.345, 0.176), (0.032, s * 0.345, 0.176), 0.020,
            "Predni_naprava", mats["pryz"]),
        "Predni_naprava", S_ARM, "predni silentblok ramene, osa podelna, ve vidlici pomocneho ramu",
        "Natržená pryž: klepání při rozjezdu a brždění.", level=2)
    put(rod(f"Silentblok_ramene_zadni_{n}", (-0.170, s * 0.420, 0.146), (-0.170, s * 0.420, 0.242), 0.028,
            "Predni_naprava", mats["pryz"]),
        "Predni_naprava", S_ARM, "zadni (velky) silentblok ramene, osa svisla, mezi dvema plechy ramu",
        "Vydřený zadní silentblok: kolo „ujíždí“ při brždění, auto nedrží přímý směr, klepání. "
        "Powerflex a jiní prodávají zvlášť; vylisovat jde jen s přípravkem.", level=2)
    put(bolt(f"Sroub_ramene_predni_{n}", (0.050, s * 0.345, 0.176), (-0.050, s * 0.345, 0.176), 0.012, 0.018,
             0.010, "Predni_naprava", nut_at=0.88),
        "Predni_naprava", S_RB_SUB, "podelny sroub predniho silentbloku ve vidlici ramu; M12 odhad",
        "Dotahovat s autem na kolech. Zarezlý šroub v pouzdru silentbloku: často se musí uříznout.")
    put(bolt(f"Sroub_ramene_zadni_{n}", (-0.170, s * 0.420, 0.128), (-0.170, s * 0.420, 0.268), 0.012, 0.018,
             0.010, "Predni_naprava", nut_at=0.86),
        "Predni_naprava", S_RB_SUB, "svisly sroub zadniho silentbloku mezi plechy ramu; M12 odhad",
        "Dotahovat s autem na kolech.")
    put(merge(ball(f"Kulovy_cep_{n}", (BJ[0], s * BJ[1], BJ[2]), 0.016, "Predni_naprava", mats["ocel"]),
              [rod(f"_bjs{n}", (0.0, s * 0.672, BJ[2]), (0.0, s * 0.672, 0.222), 0.009, "Predni_naprava",
                   mats["ocel"], r2=0.008),
               rod(f"_bjb{n}", (0.0, s * 0.672, 0.180), (0.0, s * 0.672, 0.192), 0.019, "Predni_naprava",
                   mats["pryz"], r2=0.012)]),
        "Predni_naprava", S_ARM + "; prumer cepu 18 (SASIC 7474018, starsi OE Logan) - "
        "https://spareto.com/products/sasic-track-control-arm/7474018",
        "spodni kulovy cep nalisovany v ramenu (nejde menit zvlast), valcovy cep 18 se zarezem pro "
        "sverny sroub v oku tehlice, gumova manzeta",
        (ACC_FR + "kulový čep po rázu (vůle). " if right else "") + "Vytlučený kulový čep: klepání "
        "zespodu, vůle kola při kývání (páčit mezi ramenem a těhlicí); utržený čep = kolo vypadne. "
        "Roztržená manžeta – voda, rychlé opotřebení. Mění se celé rameno.", level=2)

    # --- anti-roll bar link (78 mm) and bush ------------------------------------------------------
    lx, ly = -0.130, s * 0.540
    link = rod(f"Tycka_stabilizatoru_{n}", (lx, ly, 0.172), (lx, ly, 0.250), 0.004, "Predni_naprava", mats["ocel"])
    merge(link, [rod(f"_lkp{n}{k}", (lx, ly, zc - 0.009), (lx, ly, zc + 0.009), 0.014, "Predni_naprava", mats["pryz"])
                 for k, zc in enumerate((0.195, 0.222))]
          + [hexnut(f"_lkn{n}{k}", (lx, ly, z0), (lx, ly, z0 + 0.007), 0.013, "Predni_naprava")
             for k, z0 in enumerate((0.172, 0.243))])
    put(link, "Predni_naprava", S_LINK, "kratka svisla tycka mezi zadni casti ramene a koncem "
        "stabilizatoru, pryzove podlozky a matice M8 (klic 13) na obou koncich; delka 78 ze zdroje, "
        "poloha na ramenu odhad",
        "Vytlučené pryže tyčky: drobné klepání při malé rychlosti na nerovnostech. Výměna jednoduchá: "
        "2 matice M8 (klíč 13), zarezlé matice uříznout/upálit.", level=2)
    put(merge(obox(f"Poduska_stabilizatoru_{sn}", (-0.300, s * 0.250, 0.195), (0.040, 0.034, 0.042),
                   "Predni_naprava", mats["pryz"]),
              []),
        "Predni_naprava", S_ARBB, "pryzova poduska stabilizatoru (vnitrni prumer 23)",
        "Vydřené podušky: vrzání a tupé klepání přes nerovnosti, hlavně v zimě. Výměna: povolit 2 "
        "šrouby třmenu, podušku rozstřihnout/nasadit.", level=1)
    tr = lathe_axis(f"Trmen_podusky_stabilizatoru_{sn}",
                    [(0.022, -0.017), (0.025, -0.017), (0.025, 0.017), (0.022, 0.017)],
                    (-0.300, s * 0.250, 0.195), (0, 1, 0), "Predni_naprava", mats["ocel"])
    merge(tr, [obox(f"_trf{sn}{k}", (-0.300 + k * 0.034, s * 0.250, 0.174), (0.022, 0.034, 0.004),
                    "Predni_naprava", mats["ocel"]) for k in (1, -1)]
          + [bolt(f"_trb{sn}{k}", (-0.300 + k * 0.034, s * 0.250, 0.181), (-0.300 + k * 0.034, s * 0.250, 0.150),
                  0.008, 0.013, 0.006, "Predni_naprava") for k in (1, -1)])
    put(tr, "Predni_naprava", S_EST, "plechovy trmen podusky se 2 srouby do pomocneho ramu (M8 odhad)",
        "Zarezlé šrouby třmenu; při výměně podušek nejdřív namočit.")

# --- anti-roll bar ------------------------------------------------------------------------------
ARB = [(-0.130, 0.540, 0.236), (-0.200, 0.540, 0.232), (-0.285, 0.440, 0.215), (-0.300, 0.300, 0.195),
       (-0.300, -0.300, 0.195), (-0.285, -0.440, 0.215), (-0.200, -0.540, 0.232), (-0.130, -0.540, 0.236)]
put(tube("Stabilizator", ARB, 0.0115, "Predni_naprava", mats["Predni_naprava"]),
    "Predni_naprava", S_ARBB, "zkrutny stabilizator za zadnim pricnikem pomocneho ramu, konce tyckami k "
    "ramenum; prumer 23 podle podusky (Logan, neovereno pro II), trasa odhad",
    "Prasklý stabilizátor (vzácné): víc se naklání v zatáčce. Vydřené podušky a tyčky: klepání.")

# =================================================================================================
# RIZENI
# =================================================================================================
# --- rack housing: main tube, power cylinder (right), pinion/valve housing (left), mounts ----------
rack = rod("Hreben_rizeni", (RACK_X, -0.235, RACK_Z), (RACK_X, 0.235, RACK_Z), 0.022, "Rizeni")
merge(rack, [rod("_pwr", (RACK_X, -0.225, RACK_Z), (RACK_X, 0.000, RACK_Z), 0.030, "Rizeni"),
             rod("_pw1", (RACK_X, -0.200, RACK_Z + 0.026), (RACK_X, -0.200, RACK_Z + 0.038), 0.008, "Rizeni"),
             rod("_pw2", (RACK_X, -0.010, RACK_Z + 0.026), (RACK_X, -0.010, RACK_Z + 0.038), 0.008, "Rizeni")]
      + [rod(f"_mnt{y}", (RACK_X, y - 0.022, RACK_Z), (RACK_X, y + 0.022, RACK_Z), 0.027, "Rizeni")
         for y in (0.180, -0.200)])
put(rack, "Rizeni", S_RACK + "; " + S_RB_SUB,
    "skrin hrebene JTEKT s hydraulickym pracovnim valcem (tlusta cast vpravo, 2 pripojky), na zadnim "
    "pricniku pomocneho ramu 2 trmeny; celkova delka 1011 mezi konci axialnich kloubu (zdroj), poloha "
    "na ramu odhad, polomer otaceni 10,8 m",
    ACC_R + "těsnost a rovnost hřebenu po rázu přes kolo (únik oleje u měchů). Opotřebovaný hřeben: "
    "klepání z volantu na nerovnostech, únik oleje (vlhké měchy, klesá hladina v nádobce), těžké "
    "řízení na jednu stranu. Výměna hřebenu = spustit pomocný rám (viz Pomocny_ram).", level=3)
put(tube("Trubky_hrebene", [(RACK_X - 0.012, 0.200, RACK_Z + 0.040), (RACK_X - 0.012, 0.100, RACK_Z + 0.040),
                            (RACK_X - 0.012, -0.010, RACK_Z + 0.040)], 0.003, "Rizeni", mats["ocel"]),
    "Rizeni", S_RACK, "ocelove trubky z rozvadece k obema stranam pracovniho valce (zjednoduseno)",
    "Zkorodované trubky a převlečné matice na hřebenu: únik oleje, kapky pod autem uprostřed.")
pin_bot = Vector((RACK_X, 0.215, RACK_Z - 0.028))
pin_top = Vector((RACK_X - 0.030, 0.232, RACK_Z + 0.085))
pin = rod("Pastorek_rizeni", tuple(pin_bot), tuple(pin_top - (pin_top - pin_bot).normalized() * 0.025), 0.028, "Rizeni")
merge(pin, [obox("_valve", (RACK_X - 0.012, 0.222, RACK_Z + 0.048), (0.066, 0.056, 0.046), "Rizeni"),
            rod("_inp", tuple(pin_top - (pin_top - pin_bot).normalized() * 0.026), tuple(pin_top), 0.009,
                "Rizeni", mats["ocel"])])
put(pin, "Rizeni", S_RACK, "skrin pastorku s rotacnim rozvadecem na strane ridice (vlevo); vstupni hridel "
    "s drazkovanim 85 nad osou hrebene (zdroj), sklon odhad",
    "Netěsný rozvaděč: olej na pastorku, posilovač „zabírá“ nerovnoměrně, volant cuká.", level=2)
for nm, dy, d, af in (("Pripojka_tlakova_hreben", -0.012, 0.011, 0.017), ("Pripojka_vratna_hreben", 0.016, 0.012, 0.019)):
    p0 = (RACK_X - 0.045, 0.222 + dy, RACK_Z + 0.052)
    put(hexnut(nm, p0, (RACK_X - 0.062, 0.222 + dy, RACK_Z + 0.058), af, "Rizeni"),
        "Rizeni", S_RACK, f"prevlecna matice hadice na rozvadeci (pripojka {d * 1000:.0f} mm podle zdroje, "
        f"klic {af * 1000:.0f} odhad)",
        "Prosakující převlečná matice (měděné/o-kroužky): olej po pastorku. Před povolením okolí "
        "očistit, aby nečistota nevlezla do rozvaděče.", level=2)
for sn, yb in (("L", 0.180), ("P", -0.200)):
    cl = lathe_axis(f"Prichytka_hrebene_{sn}", [(0.027, -0.020), (0.032, -0.020), (0.032, 0.020), (0.027, 0.020)],
                    (RACK_X, yb, RACK_Z), (0, 1, 0), "Rizeni", mats["ocel"])
    merge(cl, [obox(f"_clf{sn}{k}", (RACK_X + k * 0.046, yb, RACK_Z - 0.030), (0.030, 0.040, 0.006), "Rizeni",
                    mats["ocel"]) for k in (1, -1)]
          + [rod(f"_cls{sn}", (RACK_X, yb, 0.205), (RACK_X, yb, RACK_Z - 0.030), 0.018, "Rizeni", mats["pryz"])])
    put(cl, "Rizeni", S_RACK + "; " + S_RB_SUB, "trmen s pryzovym pouzdrem drzi hreben na pricniku ramu "
        "(2 srouby, otvory 12 mm podle zdroje); tvar odhad",
        "Povolené šrouby nebo vydřená pryž uchycení: hřeben se posouvá, klepání, nepřesné řízení.", level=2)
    for k in (1, -1):
        put(bolt(f"Sroub_prichytky_hrebene_{sn}_{1 if k > 0 else 2}", (RACK_X + k * 0.046, yb, RACK_Z - 0.020),
                 (RACK_X + k * 0.046, yb, 0.180), 0.010, 0.016, 0.008, "Rizeni"),
            "Rizeni", S_RACK + "; " + S_RB_SUB, "sroub trmenu hrebene do pricniku (M10 do otvoru 12, odhad)",
            "Povolený šroub: hřeben se posouvá, klepání. Při spouštění rámu se povolují tyto šrouby a "
            "hřeben se přiváže ke karoserii.")

# --- tie rods: axial joint 210 (housing 36) + tie-rod end; boots -----------------------------------
for s, sn in SIDES:
    n = "P" + sn
    right = sn == "P"
    a0 = Vector((RACK_X, s * AX_IN, RACK_Z))
    a1 = Vector((RACK_X, s * RACK_HALF, RACK_Z + 0.015))
    ax = (a1 - a0).normalized()
    axj = rod(f"Spojovaci_tyc_{n}", tuple(a0), tuple(a0 + ax * 0.040), 0.018, "Rizeni", seg=24)
    merge(axj, [rod(f"_axn{n}", tuple(a0 + ax * 0.040), tuple(a0 + ax * 0.055), 0.011, "Rizeni", r2=0.0085),
                rod(f"_axr{n}", tuple(a0 + ax * 0.055), tuple(a1), 0.0075, "Rizeni")])
    put(axj, "Rizeni", S_AXIAL,
        "axialni kloub (vnitrni tyc): pouzdro kuloveho kloubu prumer 36 s vnitrnim zavitem M14x1,5 "
        "na konci hrebene, tyc se zavitem M14x1,5 pro koncovku; celkova delka 210 (Delphi obrys "
        "210 x 36 x 36, MOOG 211). Ruzne katalogy uvadeji 185/193/211 - viz stav.",
        (ACC_FR + "ohnutou spojovací tyč (náraz pravým kolem do překážky tyč snadno ohne; volant pak "
         "stojí nakřivo a sbíhavost nejde seřídit souměrně – ohnutou tyč nerovnat, vyměnit). "
         if right else "") + "Vůle ve vnitřním kloubu: klepání z volantu, auto bloudí. Výměna: sundat "
        "koncovku (spočítat otáčky/změřit délku), sundat měch, kloub vyšroubovat z hřebenu speciálním "
        "nebo velkým klíčem na pouzdro; pak seřídit sbíhavost.", level=3)
    kn0 = a1 - ax * 0.032
    put(hexnut(f"Kontramatice_tyce_{n}", tuple(kn0 - ax * 0.010), tuple(kn0), 0.022, "Rizeni"),
        "Rizeni", S_AXIAL + "; " + S_TRE, "kontramatice M14x1,5 koncovky na axialnim kloubu (klic 22 odhad); "
        "jejim povolenim a otacenim tyce se seridi sbihavost",
        "Zarezlá kontramatice = sbíhavost nejde seřídit; namočit den předem, při povolování držet "
        "tyč klíčem na plošce, aby se nezkroutil měch.", level=3)
    tb = Vector(m(TRE_BALL, s))
    te = tube(f"Konec_tyce_{n}", [tuple(kn0), tuple(kn0 + ax * 0.040), tuple(tb + Vector((0, -s * 0.018, -0.004)))],
              0.011, "Rizeni", smooth=False)
    put(te, "Rizeni", S_TRE, "koncovka tyce s vnitrnim zavitem M14x1,5 na axialnim kloubu a kulovym cepem "
        "s kuzelem 12,2 (zdroj) zespodu v oku otocne paky; delka a poloha odhad",
        (ACC_FR + "koncovku a kontramatici (po nárazu bývá zkroucená). " if right else "")
        + "Vytlučený kulový čep: klepání, vůle ve volantu, nerovnoměrné sjetí pneu. Výměna: povolit "
        "kontramatici, matici čepu, kužel vytlačit stahovákem (Tav. 476), novou koncovku našroubovat na "
        "stejný počet otáček; pak vždy seřídit sbíhavost.", level=2)
    put(merge(ball(f"Kulovy_cep_koncovky_{n}", tuple(tb), 0.016, "Rizeni", mats["ocel"]),
              [rod(f"_tes{n}", tuple(tb), tuple(tb + Vector((0, 0, 0.040))), 0.0061, "Rizeni", mats["ocel"], r2=0.005)]),
        "Rizeni", S_TRE, "kulovy cep koncovky, kuzel 12,2 do oka otocne paky tehlice",
        "Roztržená manžeta čepu: rez a vůle. Kužel v oku drží pevně – uvolnit stahovákem, ne kladivem "
        "na závit.", level=2)
    put(hexnut(f"Matice_cepu_koncovky_{n}", tuple(tb + Vector((0, 0, 0.038))), tuple(tb + Vector((0, 0, 0.046))),
               0.016, "Rizeni"),
        "Rizeni", S_TRE, "samojistna matice cepu M10x1,25 nad okem paky (zavit a klic 16 odhad)",
        "Samojistnou matici měnit za novou; protáčí-li se čep, přidržet ho imbusem/Torxem v čepu.")
    boot = [(0.009, AX_IN + 0.085)]
    for k in range(6):
        y = AX_IN + 0.075 - k * 0.019
        boot += [(0.024, y), (0.030, y - 0.009)]
    boot += [(0.028, 0.236), (0.024, 0.236)]
    boot += [(r - 0.002, y) for r, y in reversed(boot[1:-1])] + [(0.007, AX_IN + 0.085)]
    put(lathe_axis(f"Manzeta_hrebene_{sn}", [(r, s * y) for r, y in boot], (RACK_X, 0, RACK_Z), (0, 1, 0), "Rizeni",
                   mats["pryz"], seg=24),
        "Rizeni", S_RB_SUB.split(":")[0] + " (steering: mech se sunda pred vymenou tyce)",
        "skladany mech (manzeta) pres vnitrni kloub, staZeny sponou na skrini a na tyci",
        "Roztržený měch: písek a voda do vnitřního kloubu a hřebenu – vůle, rez, únik oleje. Nové spony "
        "(stahovací kleště) a měch mění se s tyčí nebo zvlášť.", level=1)

# --- intermediate shaft from the pinion to the firewall (column joint = ROZHRANI) ------------------
sdir = (FW - pin_top).normalized()
uj0 = pin_top + sdir * 0.020
uj = merge(rod("Kardan_rizeni_dolni", tuple(pin_top), tuple(pin_top + sdir * 0.030), 0.018, "Rizeni", mats["ocel"]),
           [ball("_ujx", tuple(uj0), 0.014, "Rizeni", mats["ocel"]),
            rod("_ujy", tuple(uj0), tuple(uj0 + sdir * 0.030), 0.016, "Rizeni", mats["ocel"])])
put(uj, "Rizeni", S_RB_SUB, "dolni kardanovy kloub mezihridele nasunuty na drazkovani pastorku, "
    "drzeny svernym sroubem (zdroj: povolit pred spustenim ramu); rozmery odhad",
    "Vůle v kloubu: klepání z volantu, cvakání při točení na místě. Před povolením šroubu kardanu "
    "zamknout volant rovně – jinak se rozhodí kontaktní pás airbagu.")
pb = pin_top + sdir * 0.010
side_v = sdir.cross(Vector((0, 0, 1))).normalized()
put(bolt("Sroub_kardanu_rizeni", tuple(pb + side_v * 0.030), tuple(pb - side_v * 0.030), 0.008, 0.013, 0.006,
         "Rizeni", nut_at=0.82),
    "Rizeni", S_RB_SUB, "sverny sroub kardanu na drazkovani pastorku (M8, klic 13 odhad); sroub prochazi "
    "zarezem v drazkovani",
    "Šroub vždy nový a dotažený; povolený šroub = kardan sklouzne z pastorku = ztráta řízení.")
put(rod("Mezihridel_rizeni", tuple(uj0 + sdir * 0.030), tuple(FW - sdir * 0.020), 0.010, "Rizeni", mats["ocel"]),
    "Rizeni", S_IF, "mezihridel od dolniho kardanu k prepazce, posuvna (teleskopicka) kvuli bezpecnosti; "
    "horni konec = bod rozhrani sloupku (Karoserie)",
    "Zadřená posuvná část: drnčení, vůle.")
put(merge(ball("Kardan_rizeni_horni", tuple(FW), 0.018, "Rizeni", mats["ocel"]),
          [rod("_ujh", tuple(FW - sdir * 0.030), tuple(FW), 0.016, "Rizeni", mats["ocel"])]),
    "Rizeni", S_IF, "horni kloub u prepazky v bode rozhrani (-0,59; 0,32; 0,53); dal sloupek a volant "
    "(Karoserie)", "Vůle v kloubu: klepání ve volantu.", level=2)
pp = FW - sdir * 0.065
put(lathe_axis("Pruchodka_mezihridele", [(0.012, -0.015), (0.040, -0.008), (0.040, 0.008), (0.012, 0.015)],
               tuple(pp), tuple(sdir), "Rizeni", mats["pryz"]),
    "Rizeni", S_EST, "pryzova prechodka (manzeta) mezihridele v prepazce; poloha u bodu rozhrani, tvar odhad",
    "Roztržená průchodka: do kabiny jde hluk a voda (mokrý koberec u pedálů).")

# --- power steering pump (TRW JPR1039), bracket, pulley, reservoir, hoses -------------------------
px, py, pz = PUMP
pump = c.cylinder("Cerpadlo_posilovace", (px, -0.237, pz), 0.045, 0.050, cols["Rizeni"], mats["Rizeni"], axis="Y")
merge(pump, [c.cylinder("_pin", (px, -0.237, pz + 0.050), 0.011, 0.020, cols["Rizeni"], mats["Rizeni"], axis="Z"),
             c.cylinder("_pout", (px, -0.237, pz - 0.050), 0.009, 0.016, cols["Rizeni"], mats["Rizeni"], axis="Z"),
             c.cylinder("_pshaft", (px, -0.266, pz), 0.010, 0.010, cols["Rizeni"], mats["ocel"], axis="Y")])
put(flat_caps(pump), "Rizeni", S_PUMP + "; " + S_RB_SUB.split(":")[0],
    "lamelove cerpadlo ZF 100 bar se saci pripojkou 16 nahore a tlakovou dole; poloha na predni "
    "strane motoru nad alternatorem odhad (posunuto z bodu rozhrani mimo blok motoru)",
    "Vytí/pískání čerpadla při točení (hlavně na doraz nebo za studena) = málo oleje, vzduch v "
    "systému nebo opotřebené čerpadlo. Pískání řemene při točení = povolený/sjetý řemen (manuál: "
    "tvrdé řízení = prasklý řemen nebo málo oleje). Na doraz volant nedržet déle než pár sekund.",
    level=2)
put(lathe_axis("Remenice_cerpadla_posilovace", [(0.010, -0.011), (0.055, -0.011), (0.058, -0.008), (0.058, 0.008),
                                                (0.055, 0.011), (0.010, 0.011)],
               (px, BELT_Y, pz), (0, 1, 0), "Rizeni", mats["ocel"], seg=48),
    "Rizeni", S_EST, "drazkova remenice cerpadla v rovine remene prislusenstvi (remen = Pohon); prumer odhad",
    "Prokluzující řemen na řemenici: pískání při točení volantem; zkontrolovat napnutí a praskliny řemene.")
brk = obox("Drzak_cerpadla_posilovace", (0.381, -0.209, pz - 0.010), (0.110, 0.006, 0.110), "Rizeni", mats["ocel"])
merge(brk, [bolt(f"_pbb{k}", (px - 0.050, -0.212, pz - 0.050 + k * 0.080), (px - 0.050, -0.245, pz - 0.050 + k * 0.080),
                 0.008, 0.013, 0.006, "Rizeni") for k in (0, 1)]
      + [bolt(f"_pbp{k}", (px + 0.028 * (1 - 2 * k), -0.212, pz + 0.028 * (2 * k - 1)),
              (px + 0.028 * (1 - 2 * k), -0.245, pz + 0.028 * (2 * k - 1)), 0.008, 0.013, 0.006, "Rizeni")
         for k in (0, 1)])
put(brk, "Rizeni", S_PUMP, "drzak cerpadla na bloku motoru; cerpadlo na nem 2 srouby s rozteci 80 (zdroj), "
    "drzak 2 srouby k motoru; tvar a sroub M8 odhad",
    "Povolené šrouby držáku: řemen pracuje šikmo, píská, rychle se opotřebí.")
put(merge(c.cylinder("Nadobka_posilovace", RES, 0.042, 0.090, cols["Rizeni"], mats["nadobka"], axis="Z"),
          [c.cylinder("_resc", (RES[0], RES[1], RES[2] + 0.052), 0.030, 0.016, cols["Rizeni"], mats["pryz"], axis="Z"),
           c.cylinder("_reso", (RES[0], RES[1], RES[2] - 0.050), 0.009, 0.014, cols["Rizeni"], mats["nadobka"], axis="Z"),
           c.cylinder("_resi", (RES[0], RES[1] + 0.045, RES[2] - 0.010), 0.007, 0.014, cols["Rizeni"],
                      mats["nadobka"], axis="Y")]),
    "Rizeni", S_RES, "nadobka oleje s vickem (ryskami MIN/MAX), dole vystup do sani cerpadla, z boku "
    "vstup vratne hadice; poloha odhad (prirucka ukazuje 2 provedeni podle motoru)",
    "Klesající hladina = únik (hadice, hřeben, čerpadlo). Pěnivý olej = nasávaný vzduch. Kontrolovat "
    "za studena, motor stojí, auto rovně.")
# crosses the belt plane above the belt top run (belt z max 0.627 by the pump)
SUCT = [(RES[0], RES[1], RES[2] - 0.057), (0.240, -0.460, 0.615), (0.320, -0.360, 0.665), (0.370, -0.262, 0.672),
        (px, -0.240, 0.665), (px, -0.237, pz + 0.060)]
put(tube("Hadice_posilovace_sani", SUCT, 0.010, "Rizeni", mats["hadice_ps"]),
    "Rizeni", S_PUMP + "; " + S_RB_SUB.split(":")[0], "sani hadice nadobka -> cerpadlo (pripojka 16, zdroj); "
    "na obou koncich spona; trasa odhad",
    "Netěsná sací hadice nebo spona: čerpadlo nasává vzduch – pěna, vytí.")
for k, p in enumerate((SUCT[0], SUCT[-1])):
    d = Vector(SUCT[1]) - Vector(SUCT[0]) if k == 0 else Vector(SUCT[-1]) - Vector(SUCT[-2])
    put(lathe_axis(f"Spona_hadice_sani_{k + 1}", [(0.010, -0.005), (0.013, -0.005), (0.013, 0.005), (0.010, 0.005)],
                   tuple(Vector(p) + d.normalized() * (0.012 if k == 0 else -0.012)), tuple(d), "Rizeni",
                   mats["sroub"]),
        "Rizeni", S_RB_SUB.split(":")[0] + " (spony hadic: kleste Ms. 583)", "spona sani hadice",
        "Povolená spona: vzduch v systému. Pružinové spony otevírat kleštěmi.")
PRESS = [(px, -0.237, pz - 0.058), (0.416, -0.276, 0.495), (0.418, -0.325, 0.420), (0.360, -0.328, 0.360),
         (0.150, -0.325, 0.360), (-0.050, -0.300, 0.360), (-0.130, -0.200, 0.400), (-0.200, -0.080, 0.375),
         (-0.245, 0.050, 0.360), (-0.262, 0.170, 0.356), (RACK_X - 0.062, 0.210, RACK_Z + 0.058)]
put(tube("Hadice_posilovace_tlakova", PRESS, 0.0085, "Rizeni", mats["hadice_ps"]),
    "Rizeni", S_RB_SUB, "vysokotlaka hadice cerpadlo -> rozvadec u pastorku (na pomocnem ramu ji zdroj "
    "uvadi jako tlakove potrubi); zalisovane koncovky, trasa odhad",
    "Prasklá nebo prosakující tlaková hadice na zalisovaném spoji: olej na motoru a pod autem, náhle "
    "těžké řízení. Olej na horkém výfuku hrozí požárem.")
RET = [(RACK_X - 0.062, 0.238, RACK_Z + 0.058), (-0.272, 0.190, 0.335), (-0.262, 0.050, 0.335),
       (-0.215, -0.080, 0.345), (-0.150, -0.200, 0.370), (-0.060, -0.330, 0.390), (0.020, -0.420, 0.460),
       (0.100, -0.420, 0.620), (RES[0], RES[1] + 0.052, RES[2] - 0.010)]
put(tube("Hadice_posilovace_vratna", RET, 0.0075, "Rizeni", mats["hadice_ps"]),
    "Rizeni", S_EST, "vratna hadice rozvadec -> nadobka (pripadna chladici smycka neoverena); trasa odhad",
    "Prosakující spony vratné hadice: pomalý úbytek oleje.")
put(lathe_axis("Spona_hadice_vratne", [(0.0075, -0.005), (0.0105, -0.005), (0.0105, 0.005), (0.0075, 0.005)],
               (RES[0], RES[1] + 0.066, RES[2] - 0.010), (0, 1, 0), "Rizeni", mats["sroub"]),
    "Rizeni", S_EST, "spona vratne hadice na nadobce", "Povolená spona: kapající olej.")

# =================================================================================================
for o in list(bpy.data.objects):
    if o.name.startswith("_"):
        bpy.data.objects.remove(o)
c.save(os.path.join(ROOT, "parts", "PredniNaprava_L3.blend"))
counts = {n: len(cols[n].objects) for n in GROUP}
lv = {}
for o in bpy.data.objects:
    if o.get("system"):
        key = (o["system"], o["level"])
        lv[key] = lv.get(key, 0) + 1
print("PredniNaprava L3 OK", counts, "celkem", sum(counts.values()), "urovne", sorted(lv.items()))
print("NEOZNACENO", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and "system" not in o])
print("BEZ PORUCH", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and not o.get("poruchy")])

if "--no-render" not in sys.argv:
    R_ = os.path.join(ROOT, "renders")
    c.preview(os.path.join(R_, "PredniNaprava_L3.png"))
    c.preview(os.path.join(R_, "PredniNaprava_L3_spodek.png"), view=(0.5, -0.8, -0.7))
    c.preview(os.path.join(R_, "PredniNaprava_L3_zezadu.png"), view=(-1.0, -0.35, 0.55))

    def only(pred):
        return [o for o in bpy.data.objects if o.type in {"MESH", "CURVE"} and pred(o)]

    def box_pred(lo, hi):
        def f(o):
            ps = [o.matrix_world @ Vector(b) for b in o.bound_box]
            cc = sum(ps, Vector()) / 8
            return all(lo[i] <= cc[i] <= hi[i] for i in range(3))
        return f

    c.preview(os.path.join(R_, "PredniNaprava_L3_pravy_roh.png"),
              only=only(box_pred((-0.25, -0.80, 0.0), (0.2, -0.40, 0.95))), view=(0.45, -1.0, 0.25), distance=2.4)
    c.preview(os.path.join(R_, "PredniNaprava_L3_hreben.png"),
              only=only(box_pred((-0.40, -0.65, 0.10), (0.05, 0.65, 0.45))), view=(-0.6, -0.3, 1.0), distance=2.2)
    c.preview(os.path.join(R_, "PredniNaprava_L3_cerpadlo.png"),
              only=only(lambda o: o.name.startswith(("Cerpadlo", "Remenice", "Drzak_cerp", "Nadobka_pos",
                                                     "Hadice_posilovace_sani", "Spona"))),
              view=(1.0, -0.8, 0.6), distance=2.6)
