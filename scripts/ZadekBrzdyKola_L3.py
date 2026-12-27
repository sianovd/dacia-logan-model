"""Level 3, work package ZadekBrzdyKola: rear axle, brakes and wheels of the Logan MCV II (K52).

Self-contained (helpers copied from Podvozek_L2.py, which built these systems at L2). Builds only
the collections Zadni_naprava, Brzdy and Kola. What changed against L2 and why is in
stav/L3_ZadekBrzdyKola.md; the dimension rows are in reference/L3_ZadekBrzdyKola.csv.

Main findings that change the model (all for the MCV II = K52 with D4F 732/734):
- front discs are 258 x 22 ventilated, height 44 (TRW DF6534, Meyle 16-15 521 0034/PD list the
  MCV II 1.2 D4F 732/734 from 02.2013; the sedan 1.2 lists 259 x 12 solid, ABS 17619);
- rear drums are 9 inch: inner 228.6 (renaultbook spec K52: 227.6, wear limit 229.5), outer 261,
  height 89, wheel cylinder 19 mm, shoes 228 x 42 (Brembo MCV II pages, Blue Print ADBP470023);
- the rear dampers of the MCV II are not the sedan's (TRW JGT1340T does not list MCV II; Meyle
  16-26 725 0008 with OE 8200742812... does), springs differ too (MCV II rear 315 x 104 x 12.2
  for heavier engines, KYB RA5380; the D4F part was not found);
- handbrake: two cables straight from the lever, adjusting nut at the lever under the console
  (renaultbook "parking brake cables"), no under-floor equaliser.

Run:  blender -b --factory-startup --python scripts/ZadekBrzdyKola_L3.py
Out:  parts/ZadekBrzdyKola_L3.blend, renders/ZadekBrzdyKola_L3*.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Euler, Vector, geometry  # noqa: E402

import common as c  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
PACKAGE = "ZadekBrzdyKola"
GROUP = tuple(c.PACKAGES[PACKAGE])          # ("Zadni_naprava", "Brzdy", "Kola")

# --- sources --------------------------------------------------------------------------------------
RB = "https://www.renaultbook.ru/en/Logan/2/chassis/brake"
S_EST = "odhad podle usporadani platformy Renault/Dacia B0 a fotek dilu z katalogu"
S_CAR = ("https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/"
         "12+16v+75ch-1106475.html: rozchod 1493/1476, vzadu deformovatelna naprava H s vinutymi "
         "pruzinami, ocelove disky")
S_WHEEL = ("https://koleso.ee/en/valuveljed/dacia/logan-mcv/953/l52-k52-2013-2017/1887: Logan MCV II "
           "(L52/K52) 2013-2017 OE 185/65R15 88T na 6Jx15 ET40, 4x100, DIA 60,1, srouby M12x1,5, "
           "105 Nm; https://www.auto-data.net/en/x-23637: MCV II 1.2 75 rafek 6J x 15")
S_BOLT = (S_WHEEL + "; klic 17 mm: katalogy sroubu kol Logan II (autopartspro, FEBI) - neovereno "
          "na aute")
S_DISC = ("258 x 22 vetrany, vyska 44, min. 19,8, stredeni 61, 2 otvory 8,5 pro sroubky: TRW DF6534 "
          "https://www.winparts.co.uk/brake-system/brake-discs/c632/brake-disc-df6534-trw/p445355.html "
          "(LOGAN MCV II 1.2 D4F 732/734 od 02.2013) a Meyle 16-15 521 0034/PD "
          "https://www.winparts.co.uk/brake-system/brake-discs/c632/brake-disc-meyle-pd-quality-16-15-"
          "521-0034-pd/p1193090.html; Brembo MCV II 1.2 uvadi jen 258x22 (s datem od 06/2016) "
          "https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2/000059714-1; sedan "
          "1.2 ma 259x12 plny (ABS 17619, winparts p92734) - pro MCV neuveden")
S_PAD = ("Brembo P 68 059: 140 x 18 (vyska 40-42), Teves, bez indikatoru, do 04/2015; trmen ATE "
         "plovouci 1 pist 48 (F 68 130/131 do 03/2015) - "
         "https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1")
S_CALIPER = S_PAD + "; slozeni trmenu (vodici cepy, odvzdusnovaci sroub, srouby): " + RB + "/peredniy-diskovyy-tormoznoy-mehanizm"
S_FHOSE = ("predni hadice 476 mm F10x1/M10x1 (Brembo T 68 091), hadice-trubka 14 Nm (" + RB +
           "/specifikaciya-tormoznoy-sistemy) - https://www.bremboparts.com/europe/en/catalogue/"
           "dacia-logan-mcv-ii-1-2/000059714-1")
S_RHOSE = ("zadni hadice 330 mm F10x1/F10x1 (Brembo T 68 060), trubka na rameni drzena sponami, "
           "spoje 14 Nm (" + RB + "/snyatie-i-ustanovka-tormoznyh-truboprovodov-s-balki-zadnego-mosta)")
S_DRUM = ("K52 (MCV II): buben vnitrni 227,6 (mez 229,5), valecek 19, oblozeni 4,85 - " + RB +
          "/specifikaciya-tormoznoy-sistemy; Brembo 14.E312.60 (s ABS): 228,6, vnitrni vyska 52,3, "
          "celkova 89, s loziskem - https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-"
          "1-2/000059714-1; vnejsi prumer 261: Blue Print ADBP470023 https://spareto.com/products/"
          "blue-print-brake-drum/adbp470023")
S_SHOE = ("celisti 228 x 42 Bosch (Brembo K 68 077, MCV II) / 230 x 43 (S 68 546), valecek 19 (" + RB +
          "/specifikaciya-tormoznoy-sistemy; Brembo A 12 B80 19,05); slozeni mechanismu: " + RB +
          "/zadniy-barabannyy-tormoznoy-mehanizm")
S_RSHOCK = ("MCV II ma jiny zadni tlumic nez sedan: TRW JGT1340T (sedan) MCV II neuvadi "
            "(https://www.winparts.co.uk/drivetrain-suspension/shock-absorbers-coil-springs/shock-absorbers/"
            "c10/shock-absorber-trw-twin-jgt1340t/p626070.html), Meyle 16-26 725 0008 s OE 8200742812 "
            "uvadi MCV II 1.2 D4F 732/734 (https://www.winparts.co.uk/drivetrain-suspension/shock-absorbers-"
            "coil-springs/shock-absorbers/c10/shock-absorber-meyle-original-quality-16-26-725-0008/p1234626."
            "html); KYB 343418 se stejnymi OE: delka 365, nahore cep, dole oko "
            "(https://spareto.com/products/kyb-shock-absorber/343418); pistnice 11 (Monroe G1137, Logan "
            "MCV) https://spareto.com/products/monroe-shock-absorber/g1137")
S_RSPRING = ("zadni pruzina MCV II (tezsi motory): delka 315, vnejsi prumer 103-104, drat 12,2 - KYB "
             "RA5380 https://spareto.com/products/kyb-coil-spring/ra5380 (D4F na seznamu neni: "
             "https://www.winparts.eu/drivetrain-suspension/shock-absorbers-coil-springs/coil-spring-leaf-"
             "springs/c470/chassis-spring-ra5380-kayaba/p1561825.html); pruzina pro D4F nenalezena")
S_HYD = (RB + "/specifikaciya-tormoznoy-sistemy: hlavni valec 22,2, zdvih 36; drzak jednotky ABS 8 Nm, "
         "teleso 21 Nm, trubky do jednotky 14 Nm, spoje pod karoserii 10 Nm; diagonalni okruhy: " + RB +
         "/tormoznaya-sistema-obschie-svedeniya; trubky 4,75 mm: " + RB + "/remont-tormoznyh-truboprovodov")
S_ABS = (RB + "/snyatie-i-ustanovka-gidroelektronnogo-bloka-upravleniya: konektor (1), pripojky "
         "trubek (2), po montazi odvzdusnit a overit diagnostikou; momenty viz S_HYD. POLOHA bez zdroje")
S_SERVO = (RB + "/snyatie-i-ustanovka-vakuumnogo-usilitelya-tormozov: zpetny ventil v posilovaci, "
           "matice posilovace se povoluji z kabiny (drzi i konzolu pedalu), rozmer X1 tahla 155,55 mm; "
           "stred a prumer 230: ROZHRANI.md")
S_SENS = ("konektor snimace je v podbehu za podbehovou vlozkou, kabel v drzacich (" + RB +
          "/snyatie-i-ustanovka-perednego-kolesnogo-datchika, " + RB +
          "/snyatie-i-ustanovka-zadnego-kolesnogo-datchika); presna poloha snimace a konektoru odhad")
S_HB = (RB + "/tormoznaya-sistema-stoyanochnyy-tormoz: lanka vedou od paky v kabine k packam v bubnech, "
        "bovden drzi ve stitu, v drzacich na karoserii; serizovaci matice u paky pod stredovou konzolou; "
        "trasa pod vozem odhad")
S_IF = "ROZHRANI.md (pevny bod rozhrani mezi skupinami)"

# --- key positions (m) ----------------------------------------------------------------------------
R = c.WHEEL_RADIUS
FY = c.TRACK_FRONT / 2              # 0.7465
RY = c.TRACK_REAR / 2               # 0.738
RX = -c.WHEELBASE
ET = 0.040
HUB_F = FY + ET                     # front wheel mounting face = outer face of the disc hat
HUB_R = RY + ET                     # rear wheel mounting face = outer face of the drum
SIDES = ((1, "L"), (-1, "P"))       # +Y = left = driver side (LHD)
STRUT_A = (0.0, 0.622, 0.390)       # front strut axis (PredniNaprava owns the strut; used for the hose clip)
STRUT_B = (0.0, 0.560, 0.850)
K9 = 0.1143 / 0.1015                # 9-inch drum against the L2 8-inch mechanism

ACC_R = ("Po nehodě zkontrolovat: ")

c.reset_scene()
cols = {n: c.collection(n) for n in GROUP}
mats = {n: c.material(n) for n in GROUP}
mats["pneu"] = c.material("Kola_pneu", (0.04, 0.04, 0.04, 1.0), roughness=0.8)
mats["disk"] = c.material("Kola_disk", (0.42, 0.43, 0.45, 1.0), metallic=0.6, roughness=0.4)
mats["puklice"] = c.material("Kola_puklice", (0.62, 0.63, 0.66, 1.0), metallic=0.2, roughness=0.5)
mats["pruzina"] = c.material("Pruzina", (0.75, 0.80, 0.30, 1.0))
mats["pryz"] = c.material("Pryz", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mats["potrubi"] = c.material("Brzdove_potrubi", (0.95, 0.55, 0.20, 1.0), metallic=0.5)
mats["lanko"] = c.material("Lanko_rucni", (0.95, 0.85, 0.15, 1.0))
mats["ocel"] = c.material("Ocel_svetla", (0.70, 0.72, 0.75, 1.0), metallic=0.7, roughness=0.35)
mats["sroub"] = c.material("Sroub", (0.85, 0.80, 0.55, 1.0), metallic=0.8, roughness=0.3)
mats["pruzinka"] = c.material("Pruzinka_celisti", (0.20, 0.45, 0.95, 1.0))
mats["kabel"] = c.material("Kabel_ABS", (0.05, 0.05, 0.05, 1.0))
mats["konektor"] = c.material("Konektor", (0.70, 0.15, 0.75, 1.0))     # connectors purple, as in Pohon
mats["nadobka"] = c.material("Nadobka", (0.92, 0.90, 0.80, 1.0))
mats["hlinik"] = c.material("Hlinik", (0.80, 0.80, 0.82, 1.0), metallic=0.6, roughness=0.4)


def put(obj, system, source=S_EST, note="", poruchy="", level=1):
    c.tag(obj, system, level, source, note, poruchy)
    return obj


# --- geometry helpers (from Podvozek_L2.py) ---------------------------------------------------------
def flat_caps(obj, smooth=True):
    for p in obj.data.polygons:
        p.use_smooth = smooth and len(p.vertices) == 4
    return obj


def _finish(name, bm, system, mat, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = c.mesh_from_bmesh(name, bm, cols[system], mat or mats[system])
    return flat_caps(obj, smooth)


def rod(name, p1, p2, r, system, mat=None, seg=16, r2=None):
    """Cylinder (or cone with r2) from point p1 to point p2; seg=6 gives a hex head or nut."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2,
                          depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    for v in bm.verts:
        v.co = rot @ v.co + (p1 + p2) / 2
    return _finish(name, bm, system, mat, smooth=seg > 8)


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


def plate(name, p1, p2, width, thick, system, mat=None):
    """Flat bar in an XZ plane from p1 to p2 (same y): levers, struts."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    theta = math.atan2(d.x, d.z)
    return obox(name, tuple((p1 + p2) / 2), (width, thick, d.length), system, mat, rot=(0, theta, 0))


def ball(name, center, r, system, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=r)
    for v in bm.verts:
        v.co += Vector(center)
    return _finish(name, bm, system, mat)


def lathe(name, profile, cx, cz, side, system, mat=None, seg=48, a0=0.0, a1=2 * math.pi, smooth=False):
    """Revolve a closed (radius, |y|) profile around the transverse axis at (cx, cz)."""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    steps = seg if full else max(4, int(seg * (a1 - a0) / (2 * math.pi)))
    bm = bmesh.new()
    rings = []
    for i in range(steps + (0 if full else 1)):
        t = a0 + (a1 - a0) * i / steps
        rings.append([bm.verts.new((cx + r * math.cos(t), side * y, cz + r * math.sin(t))) for r, y in profile])
    n = len(profile)
    pairs = len(rings) if full else len(rings) - 1
    for i in range(pairs):
        a, b = rings[i], rings[(i + 1) % len(rings)]
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new((a[j], a[k], b[k], b[j]))
    if not full:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    return _finish(name, bm, system, mat, smooth)


def prism(name, poly_xz, y0, y1, system, mat=None):
    """Profile in the XZ plane extruded along Y from y0 to y1 (open beam sections)."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in poly_xz]
    b = [bm.verts.new((x, y1, z)) for x, z in poly_xz]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(poly_xz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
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


def curve_length(obj):
    """Length of a tube's centre line (Bezier sampled), to compare hoses with catalogue lengths."""
    sp = obj.data.splines[0]
    if sp.type != "BEZIER":
        pts = [Vector(p.co[:3]) for p in sp.points]
        return sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
    total = 0.0
    bps = sp.bezier_points
    for i in range(len(bps) - 1):
        seg = geometry.interpolate_bezier(bps[i].co, bps[i].handle_right, bps[i + 1].handle_left, bps[i + 1].co, 64)
        total += sum((seg[k + 1] - seg[k]).length for k in range(len(seg) - 1))
    return total


def spring(name, p1, p2, mean_r, wire_r, turns, system, mat=None):
    p1, p2 = Vector(p1), Vector(p2)
    ax = p2 - p1
    u = Vector((1, 0, 0)) if abs(ax.normalized().x) < 0.9 else Vector((0, 1, 0))
    u = (u - ax.normalized() * u.dot(ax.normalized())).normalized()
    w = ax.normalized().cross(u)
    steps = int(turns * 16)
    pts = [tuple(p1 + ax * (i / steps) + (u * math.cos(2 * math.pi * turns * i / steps)
                                          + w * math.sin(2 * math.pi * turns * i / steps)) * mean_r)
           for i in range(steps + 1)]
    return tube(name, pts, wire_r, system, mat or mats["pruzina"], smooth=False)


def bolt(name, head_c, tip, head_r, shank_r, head_len, system, mat=None):
    """Hex-head bolt: head centred at head_c, shank to tip (helper for the repair detail)."""
    head_c, tip = Vector(head_c), Vector(tip)
    d = (tip - head_c).normalized()
    h = rod(name, tuple(head_c - d * head_len / 2), tuple(head_c + d * head_len / 2), head_r, system,
            mat or mats["sroub"], seg=6)
    return merge(h, [rod("_sh" + name, tuple(head_c), tuple(tip), shank_r, system, mat or mats["sroub"], seg=10)])


def along(p1, p2, f):
    p1, p2 = Vector(p1), Vector(p2)
    return tuple(p1 + (p2 - p1) * f)


def strut_at(s, z):
    a, b = Vector(STRUT_A), Vector(STRUT_B)
    p = a + (b - a) * ((z - a.z) / (b.z - a.z))
    return (p.x, s * p.y, p.z)


def mirror(p, s):
    return (p[0], s * p[1], p[2])


def polar(x0, z0, th, r, t):
    """Point at radius r and tangential offset t around a transverse axis at (x0, z0), angle th."""
    return (x0 + r * math.cos(th) - t * math.sin(th), z0 + r * math.sin(th) + t * math.cos(th))


def lbox(name, x0, s, th, r, t, y0, y1, dr, dt, system, mat=None):
    """Box in the wheel plane: radial size dr, tangential dt, from |y| y0 to y1 (caliper parts)."""
    x, z = polar(x0, R, th, r, t)
    return obox(name, (x, s * (y0 + y1) / 2, z), (dr, abs(y1 - y0), dt), system, mat, rot=(0, -th, 0))


def lpt(x0, s, th, r, t, y):
    x, z = polar(x0, R, th, r, t)
    return (x, s * y, z)


# =================================================================================================
# KOLA: 185/65 R15 88T on 6J x 15 ET40 steel rims, 4 x M12x1.5 bolts, hub caps
# =================================================================================================
TYRE = [(0.1905, -0.076), (0.215, -0.088), (0.250, -0.0925), (0.285, -0.088), (0.304, -0.072),
        (0.3108, -0.050), (0.3108, 0.050), (0.304, 0.072), (0.285, 0.088), (0.250, 0.0925),
        (0.215, 0.088), (0.1905, 0.076)]
RIM_OUT = [(0.2075, -0.086), (0.1905, -0.079), (0.1905, -0.052), (0.172, -0.036), (0.172, 0.012),
           (0.1905, 0.030), (0.1905, 0.079), (0.2075, 0.086)]
RIM = RIM_OUT + [(r - 0.004, d) for r, d in reversed(RIM_OUT)]
BOLT_ANG = [math.pi / 4 + k * math.pi / 2 for k in range(4)]     # bolt holes on PCD 100


def rim(name, x, yc, s):
    """Steel rim 6J x 15 ET40: barrel + dished centre (bore 60.1, 4 holes on PCD 100)."""
    barrel = lathe(name + "_rafek", [(r, yc + d) for r, d in RIM], x, R, s, "Kola", mats["disk"])
    hub = yc + ET
    prof = [(0.0301, hub + 0.004), (0.072, hub + 0.004), (0.092, hub + 0.024), (0.150, hub + 0.024),
            (0.172, hub - 0.026), (0.172, hub - 0.030), (0.148, hub + 0.020), (0.094, hub + 0.020),
            (0.074, hub), (0.0301, hub)]
    disc = lathe(name, prof, x, R, s, "Kola", mats["disk"], seg=64)
    cutters = []
    for k, a in enumerate(BOLT_ANG):
        cutters.append(c.cylinder(f"_cut{k}", (x + 0.050 * math.cos(a), s * (hub + 0.010), R + 0.050 * math.sin(a)),
                                  0.0068, 0.06, cols["Kola"], axis="Y", segments=20))
    for k in range(6):          # ventilation windows (count and shape estimated)
        a = k * math.pi / 3
        cutters.append(c.cylinder(f"_win{k}", (x + 0.121 * math.cos(a), s * (hub + 0.020), R + 0.121 * math.sin(a)),
                                  0.018, 0.04, cols["Kola"], axis="Y", segments=20))
    boolean_cut(disc, cutters)
    merge(disc, [barrel])
    return flat_caps(disc, smooth=False)


for x, yc, tg in ((0.0, FY, "P"), (RX, RY, "Z")):
    for s, sn in SIDES:
        n = tg + sn
        hub = yc + ET
        t = lathe(f"Pneu_{n}", [(r, yc + d) for r, d in TYRE], x, R, s, "Kola", mats["pneu"], smooth=True)
        acc = (ACC_R + "boky pneu (boule, říznutí od překážky) a sjetí na vnitřní hraně = ohnutý "
               "díl nápravy. ") if sn == "P" else ""
        put(t, "Kola", S_WHEEL, "185/65 R15 88T (OE pro Logan MCV II podle koleso.ee); profil "
            "zjednoduseny, bez dezenu; stred = polovina rozchodu",
            acc + "Stáří pneu (DOT na boku, po 6–8 letech tvrdne), praskliny boku. Sjetí na jedné hraně = "
            "geometrie nebo vůle v čepech; vybrané plošky = tlumiče; uprostřed = přehuštěno. Tlak 2,0 bar "
            "(koleso.ee) – přesně podle štítku ve dveřích řidiče; LPG nádrž a plný kufr = horní hodnota "
            "pro zatížení.", level=2)
        d = rim(f"Disk_kola_{n}", x, yc, s)
        acc = (ACC_R + "házení ráfku (ohnutý lem po nárazu do překážky) – vibrace volantu nebo "
               "karoserie kolem 80–110 km/h. ") if sn == "P" else ""
        put(d, "Kola", S_WHEEL, "lisovany ocelovy disk 6J x 15 ET40 (koleso.ee: OE, ET38-42 povoleno); "
            "rafek + prolisovany stred, otvor 60,1, 4 otvory na rozteci 100; 6 vetracich oken (pocet a tvar "
            "odhad). Pripustne 5,0-6,0J. Srouby, ventilek a puklice jsou samostatne objekty",
            acc + "Ohnutý disk: vibrace v určité rychlosti, pomalé upouštění. Koroze lemu: pneu upouští. "
            "Při přezouvání očistit dosedací plochu na bubnu/kotouči drátěným kartáčem.", level=3)
        # 4 wheel bolts M12x1.5, hex 17, cone seat, into the hub flange (front) / the drum (rear)
        bolts = []
        for k, a in enumerate(BOLT_ANG):
            bx, bz = x + 0.050 * math.cos(a), R + 0.050 * math.sin(a)
            b = bolt(f"_wb{n}{k}", (bx, s * (hub + 0.010), bz), (bx, s * (hub - 0.024), bz),
                     0.0098, 0.006, 0.012, "Kola")
            b = merge(b, [rod(f"_wbc{n}{k}", (bx, s * (hub + 0.004), bz), (bx, s * (hub + 0.0035), bz), 0.0095,
                              "Kola", mats["sroub"], r2=0.0065)])
            bolts.append(b)
        wb = bolts[0]
        merge(wb, bolts[1:])
        wb.name = f"Kolove_srouby_{n}"
        put(wb, "Kola", S_BOLT, "4 kolove srouby M12x1,5 s kuzelovym dosedem, hlava sestihran 17; "
            "vpredu se zasroubuji do priruby naboje pres klobouk kotouce, vzadu primo do bubnu; 105 Nm",
            "Zarezlé nebo přetažené šrouby (rázovým utahovákem) – při povolování klíč 17 s dlouhou pákou, "
            "utahovat momentovým klíčem 105 Nm křížem a po 50 km dotáhnout. Poškozený závit v bubnu = "
            "měnit buben (závit je v něm). Bezpečnostní šroub s klíčem, jestli ho auto má: klíč vozit v autě.",
            level=3)
        # tyre valve in the rim well (position estimate)
        va = math.radians(100)
        put(rod(f"Ventilek_{n}", (x + 0.170 * math.cos(va), s * (hub - 0.028), R + 0.170 * math.sin(va)),
                (x + 0.158 * math.cos(va), s * (hub + 0.040), R + 0.158 * math.sin(va)), 0.0055, "Kola",
                mats["pryz"], seg=12),
            "Kola", S_EST, "pryzovy ventilek v prohlubni rafku (u aut bez TPMS - Logan 2014 TPMS nema); poloha odhad",
            "Popraskaný pryžový ventilek: pomalé upouštění (zkouška mýdlovou vodou); mění se při přezutí.")
        # plastic hub cap (enjoliveur) over the steel rim - trim level of the real car unverified
        cap = [(0.032, hub + 0.032), (0.140, hub + 0.036), (0.176, hub + 0.047), (0.184, hub + 0.050),
               (0.184, hub + 0.053), (0.175, hub + 0.050), (0.140, hub + 0.039), (0.032, hub + 0.035)]
        put(lathe(f"Puklice_{n}", cap, x, R, s, "Kola", mats["puklice"], seg=64, smooth=True),
            "Kola", "odhad; nutno overit fotkou kola (ocelovy disk s puklici, nebo litý disk)",
            "plastova puklice 15\" pres ocelovy disk, drzi drateny krouzek za lem rafku; tvar odhad. Pokud ma "
            "auto lite disky, puklice odpada",
            "Ztracená nebo prasklá puklice (náraz na obrubník) – kosmetické; při sundávání páčit rovnoměrně, "
            "drží za drátěný kroužek.")

# =================================================================================================
# ZADNI NAPRAVA: H-section twist beam (open V profile), trailing arms, springs, dampers, stub axles
# =================================================================================================
PIV_X = -2.170
BEAM_X = -2.505
V = [(BEAM_X, 0.338), (BEAM_X + 0.040, 0.266), (BEAM_X + 0.035, 0.266), (BEAM_X, 0.330),
     (BEAM_X - 0.035, 0.266), (BEAM_X - 0.040, 0.266)]
put(prism("Zadni_pricka", V, -0.575, 0.575, "Zadni_naprava"),
    "Zadni_naprava", S_CAR, "torzni pricka otevreneho profilu V (spickou nahoru) svarena s rameny - "
    "deformovatelna naprava H; za palivovou nadrzi (Pohon, x do -2,42); tloustka plechu ~5 a poloha odhad",
    ACC_R + "zda není náprava zkroucená (sjetí zadních pneu, auto „jede bokem“ – zadní kola "
    "nesledují přední). Zadní geometrie se na Loganu neseřizuje – ohnutá náprava se mění celá. "
    "Prasklina u svaru ramene (vzácné).")
for s, sn in SIDES:
    n = "Z" + sn
    right = sn == "P"
    piv = (PIV_X, s * 0.600, 0.330)
    put(merge(rod(f"Silentblok_ramene_{sn}", (PIV_X, s * 0.565, 0.330), (PIV_X, s * 0.635, 0.330), 0.035,
                  "Zadni_naprava", mats["pryz"]),
              [rod(f"_sbb{sn}", (PIV_X, s * 0.545, 0.330), (PIV_X, s * 0.655, 0.330), 0.006, "Zadni_naprava",
                   mats["sroub"])]),
        "Zadni_naprava", S_EST, "predni uchyceni ramene - silentblok v kronstejnu karoserie, pricny sroub",
        (ACC_R + "pravý silentblok a kronštejn po nárazu bokem do překážky. " if right else "")
        + "Natržený silentblok: zadek „plave“ a natáčí se při přejezdu nerovností, klepání, sjeté "
        "zadní pneu. Šroub silentbloku dotahovat až s autem na kolech (jinak se pryž předepne).")
    put(obox(f"Kronstejn_ramene_zadni_{sn}", (PIV_X, s * 0.600, 0.385), (0.090, 0.100, 0.060), "Zadni_naprava"),
        "Zadni_naprava", S_EST, "kronstejn na podlaze karoserie",
        "Koroze kronštejnu a jeho svarů s podlahou (kontrola při STK).")
    put(merge(bolt(f"Srouby_kronstejnu_ramene_{sn}", (PIV_X + 0.030, s * 0.600, 0.410), (PIV_X + 0.030, s * 0.600, 0.445),
                   0.008, 0.005, 0.008, "Zadni_naprava"),
              [bolt(f"_kb2{sn}", (PIV_X - 0.030, s * 0.600, 0.410), (PIV_X - 0.030, s * 0.600, 0.445), 0.008, 0.005,
                    0.008, "Zadni_naprava")]),
        "Zadni_naprava", S_EST, "2 srouby kronstejnu do podlahy (pocet a velikost odhad)",
        "Zarezlé šrouby kronštejnu – před povolením nastříkat odrezovač, hlavy často strhané.")
    arm_end = (RX + 0.030, s * 0.605, 0.300)
    put(rod(f"Rameno_zadni_{sn}", piv, arm_end, 0.030, "Zadni_naprava", seg=8),
        "Zadni_naprava", S_CAR, "podelne rameno (soucast svarene napravy H), uzavreny profil; prurez odhad",
        (ACC_R + "ohnuté pravé rameno – po nárazu bokem kola do překážky se ohne a pravé zadní kolo "
         "má jiný odklon/sbíhavost (sjíždí pneu na hraně). Měří se při geometrii. " if right else "")
        + "Koroze ramene a svarů.")
    put(obox(f"Priruba_ramene_{sn}", (RX, s * 0.653, R), (0.120, 0.046, 0.120), "Zadni_naprava"),
        "Zadni_naprava", S_EST, "priruba na konci ramene: 4 srouby drzi cep kola se stitem brzdy",
        (ACC_R + "házení pravého zadního kola = ohnutá příruba/čep po nárazu. " if right else "")
        + "Zarezlé šrouby příruby při výměně štítu.")
    put(obox(f"Drzak_tlumice_{sn}", (RX - 0.075, s * 0.615, 0.255), (0.040, 0.040, 0.070), "Zadni_naprava"),
        "Zadni_naprava", S_RSHOCK, "uchy pro dolni oko tlumice za osou kola (privarene k prirube ramene)",
        "Zarezlý šroub oka tlumiče – při výměně tlumiče se často musí uříznout.")
    put(rod(f"Cep_naboje_{n}", (RX, s * 0.630, R), (RX, s * 0.756, R), 0.0125, "Zadni_naprava", mats["ocel"]),
        "Zadni_naprava", S_DRUM, "cep kola s prirubou; lozisko je v bubnu (buben s loziskem a magnetickym "
        "krouzkem ABS)",
        "Opotřebované ložisko (v bubnu): hučení rostoucí s rychlostí, vůle kola. Mění se buben s ložiskem.")
    put(rod(f"Matice_naboje_{n}", (RX, s * 0.756, R), (RX, s * 0.771, R), 0.016, "Zadni_naprava", mats["sroub"], seg=6),
        "Zadni_naprava", S_EST, "matice cepu (drzi buben s loziskem); velikost klice a moment neovereny "
        "(u Renault byva 30 mm a ~175 Nm - overit v dilenske prirucce)",
        "Matice se po povolení nepoužívá znovu (samojistná). Bez správného momentu ložisko zničí.")
    put(rod(f"Krytka_naboje_{n}", (RX, s * 0.771, R), (RX, s * 0.792, R), 0.0255, "Zadni_naprava", mats["ocel"]),
        "Zadni_naprava", S_EST, "plechova krytka naboje nalisovana v bubnu (vycniva do stredoveho otvoru disku)",
        "Ztracená krytka: voda a sůl do ložiska. Při sundání bubnu se krytka vypáčí a nasazuje nová.")
    put(merge(bolt(f"Srouby_cepu_{n}", (RX + 0.045, s * 0.624, R), (RX + 0.045, s * 0.690, R), 0.008, 0.005, 0.010,
                   "Zadni_naprava"),
              [bolt(f"_cb{n}{k}", (RX + px, s * 0.624, R + pz), (RX + px, s * 0.690, R + pz), 0.008, 0.005, 0.010,
                    "Zadni_naprava") for k, (px, pz) in enumerate(((-0.045, 0), (0, 0.045), (0, -0.045)))]),
        "Zadni_naprava", S_EST, "4 srouby: cep kola + stit brzdy na prirubu ramene (rozmisteni odhad)",
        "Zarezlé šrouby při výměně štítu nebo čepu – odrezovač, dlouhá páka.")

    # spring: on a cup welded between beam and arm, top under the raised floor (Karoserie Z 0.445)
    SPX, SPY = -2.600, 0.500
    cup = rod(f"Miska_pruziny_zadni_{sn}", (SPX, s * SPY, 0.213), (SPX, s * SPY, 0.225), 0.058, "Zadni_naprava")
    merge(cup, [obox(f"_cupw{sn}", (-2.560, s * SPY, 0.244), (0.040, 0.090, 0.040), "Zadni_naprava")])
    put(cup, "Zadni_naprava", S_EST, "spodni miska pruziny na konzole u spoje ramene a pricky; vyska odhad",
        "Prorezlá miska: pružina sedí šikmo, vrzání; při výměně pružin kontrolovat.")
    put(spring(f"Pruzina_zadni_{sn}", (SPX, s * SPY, 0.225), (SPX, s * SPY, 0.435), 0.0459, 0.0061, 5.5,
               "Zadni_naprava"),
        "Zadni_naprava", S_RSPRING, "vinuta pruzina zvlast od tlumice; vnejsi prumer 104, drat 12,2 podle "
        "pruziny MCV II pro tezsi motory (D4F dil nenalezen - mozna tensi drat); volna delka 315, v modelu "
        "stlacena na 210 pod nalozenym vozem",
        "Prasklý spodní závit pružiny (častá závada Loganů): klepání vzadu, zadek na jedné straně níž. "
        "MCV s LPG nádrží a plným kufrem pružiny unavuje. Měnit v páru; stahováky pružin nutné.")
    put(rod(f"Horni_sedlo_pruziny_zadni_{sn}", (SPX, s * SPY, 0.435), (SPX, s * SPY, 0.445), 0.055,
            "Zadni_naprava", mats["pryz"]),
        "Zadni_naprava", S_EST, "horni pryzove sedlo pruziny pod podlahou karoserie",
        "Rozpadlé pryžové sedlo: vrzání a klepání vzadu.")
    put(rod(f"Doraz_zadni_{sn}", (SPX, s * SPY, 0.445), (SPX, s * SPY, 0.365), 0.024, "Zadni_naprava",
            mats["pryz"], r2=0.016),
        "Zadni_naprava", S_EST, "pryzovy/PU doraz uvnitr pruziny (na karoserii); tvar odhad",
        "Rozpadlý doraz: tvrdé rány při propružení s nákladem.")
    # damper behind the axle; MCV II part (not the sedan's)
    db = (RX - 0.075, s * 0.600, 0.245)
    dt = (RX - 0.075, s * 0.600, 0.700)
    put(rod(f"Tlumic_zadni_{sn}", db, along(db, dt, 0.60), 0.019, "Zadni_naprava", seg=24),
        "Zadni_naprava", S_RSHOCK, "teleso tlumice (prumer 38 jako sedan - pro dil MCV nenalezen), dole oko; "
        "delka oko-cep v modelu 455 mm (KYB 343418 = 365 stlaceny). Na MCV II jiny dil nez na sedanu",
        "Vyteklý tlumič: zadek se houpe, klepání, kola poskakují. Měnit v páru, při objednání zadat "
        "MCV (kombi), díl sedanu nesedí.", level=2)
    put(rod(f"Pistnice_zadni_{sn}", along(db, dt, 0.60), dt, 0.0055, "Zadni_naprava", mats["ocel"]),
        "Zadni_naprava", S_RSHOCK, "pistnice 11 mm, nahore cep s pryzemi v karoserii (vez v rohu podlahy kufru)",
        "Vydřené horní pryže tlumiče: klepání vzadu přes malé nerovnosti.", level=2)
    put(bolt(f"Sroub_tlumice_dolni_{sn}", (RX - 0.075, s * 0.580, 0.245), (RX - 0.075, s * 0.640, 0.245),
             0.009, 0.006, 0.010, "Zadni_naprava"),
        "Zadni_naprava", S_RSHOCK + "; velikost sroubu odhad", "sroub dolniho oka tlumice skrz uchy ramene",
        "Zarezlý v pouzdře oka – často jde jen uříznout. Dotahovat s autem na kolech.", level=2)
    put(rod(f"Matice_tlumice_horni_{sn}", (RX - 0.075, s * 0.600, 0.700), (RX - 0.075, s * 0.600, 0.712), 0.0095,
            "Zadni_naprava", mats["sroub"], seg=6),
        "Zadni_naprava", S_RSHOCK + "; pristup z kufru (odhad)", "horni matice cepu tlumice s podlozkou a pryzemi",
        "Při povolování přidržet pístnici za plošky; pryže měnit s tlumičem.", level=2)

# =================================================================================================
# BRZDY - front: ventilated 258 x 22 discs, ATE floating caliper, pads 140 x 18
# =================================================================================================
TH = math.radians(160)        # caliper behind the axle, slightly up (estimate)
for s, sn in SIDES:
    n = "P" + sn
    right = sn == "P"
    H = HUB_F
    # disc: hat + two friction plates 7.5 mm + 7 mm vane gap; 30 vanes; holes for 4 bolts + 2 screws
    dprof = [(0.0305, H), (0.072, H), (0.072, H - 0.022), (0.129, H - 0.022), (0.129, H - 0.0295),
             (0.086, H - 0.0295), (0.086, H - 0.0365), (0.129, H - 0.0365), (0.129, H - 0.044),
             (0.066, H - 0.044), (0.066, H - 0.006), (0.0305, H - 0.006)]
    disc = lathe(f"Brzdovy_kotouc_{n}", dprof, 0.0, R, s, "Brzdy", seg=64)
    cutters = [c.cylinder(f"_dh{k}", (0.050 * math.cos(a), s * (H - 0.003), R + 0.050 * math.sin(a)), 0.0068,
                          0.02, cols["Brzdy"], axis="Y", segments=16) for k, a in enumerate(BOLT_ANG)]
    cutters += [c.cylinder(f"_ds{k}", (0.050 * math.cos(a), s * (H - 0.003), R + 0.050 * math.sin(a)), 0.0043,
                           0.02, cols["Brzdy"], axis="Y", segments=12) for k, a in enumerate((0.0, math.pi))]
    boolean_cut(disc, cutters)
    vanes = [obox(f"_vane{k}", (0.1075 * math.cos(2 * math.pi * k / 30), s * (H - 0.033),
                                R + 0.1075 * math.sin(2 * math.pi * k / 30)),
                  (0.043, 0.0072, 0.004), "Brzdy", rot=(0, -2 * math.pi * k / 30, 0)) for k in range(30)]
    merge(disc, vanes)
    put(disc, "Brzdy", S_DISC, "vetrany kotouc 258 x 22 (min. 19,8), vyska 44, stredeni 61; dve trecni "
        "mezikruzi s 30 zebry; v klobouku 4 otvory pro kolove srouby a 2 otvory 8,5 pro pridrzne sroubky. "
        "Varianty 259 x 20,6 (vetrany) a 259 x 12 (plny) katalogy pripisuji sedanu - na aute overit "
        "posuvkou (22 mm = tento kotouc)",
        "Kotouč pod 19,8 mm nebo házivý: tlukot ve volantu a pedálu při brždění. Brousit se nesmí, jen "
        "měnit (renaultbook). Rezavý okraj po stání, rýhy. Měnit v páru i s destičkami; při objednání "
        "zadat 258 × 22 (měřit tloušťku posuvkou, nejlépe podle VIN).", level=3)
    put(merge(bolt(f"Sroubky_kotouce_{n}", (0.050, s * (H + 0.002), R), (0.050, s * (H - 0.010), R), 0.0065,
                   0.0035, 0.004, "Brzdy"),
              [bolt(f"_ds2{n}", (-0.050, s * (H + 0.002), R), (-0.050, s * (H - 0.010), R), 0.0065, 0.0035, 0.004,
                    "Brzdy")]),
        "Brzdy", S_DISC + "; typ hlavy (Torx) a moment neovereny", "2 pridrzne sroubky kotouce do priruby naboje "
        "(drzi kotouc pri prezouvani)",
        "Zarezlé šroubky: hlava se strhne – rázový šroubovák; po výměně kotouče závit očistit a namazat.")
    # ATE floating caliper (housing with 48 mm piston, bridge, outer fingers, pin ears)
    cal = rod(f"Trmen_{n}", lpt(0.0, s, TH, 0.108, 0.0, H - 0.100), lpt(0.0, s, TH, 0.108, 0.0, H - 0.062),
              0.031, "Brzdy", seg=24)
    merge(cal, [lbox(f"_br{n}", 0.0, s, TH, 0.1365, 0.0, H - 0.090, H + 0.003, 0.013, 0.090, "Brzdy"),
                lbox(f"_f1{n}", 0.0, s, TH, 0.115, 0.032, H - 0.004, H + 0.003, 0.030, 0.034, "Brzdy"),
                lbox(f"_f2{n}", 0.0, s, TH, 0.115, -0.032, H - 0.004, H + 0.003, 0.030, 0.034, "Brzdy"),
                lbox(f"_e1{n}", 0.0, s, TH, 0.095, 0.075, H - 0.098, H - 0.076, 0.020, 0.040, "Brzdy"),
                lbox(f"_e2{n}", 0.0, s, TH, 0.095, -0.075, H - 0.098, H - 0.076, 0.020, 0.040, "Brzdy")])
    put(cal, "Brzdy", S_CALIPER, "plovouci trmen ATE/Teves, 1 pist 48 mm na vnitrni strane, prsty pres "
        "vnejsi desticku, 2 usi pro vodici cepy; poloha za osou kola odhad",
        "Zapečený píst nebo vodicí čepy: brzda neodbrzďuje, kolo se hřeje a smrdí, auto táhne do "
        "strany, destičky sjeté šikmo. Roztržená manžeta pístu = rez. Píst se zatlačuje přípravkem "
        "(renaultbook Fre. 1842), hadice se při montáži zašroubuje nejdřív rukou.", level=2)
    pins = [bolt(f"_gp{n}{k}", lpt(0.0, s, TH, 0.095, t, H - 0.104), lpt(0.0, s, TH, 0.095, t, H - 0.066),
                 0.008, 0.0045, 0.008, "Brzdy") for k, t in enumerate((0.090, -0.090))]
    gp = merge(pins[0], pins[1:])
    gp.name = f"Vodici_cepy_trmenu_{n}"
    put(gp, "Brzdy", S_CALIPER + "; velikost klice neoverena",
        "2 srouby vodicich cepu trmenu (cepy v pryzovych manzetach v drzaku); po povoleni jde trmen dolu",
        "Zarezlé vodicí čepy: třmen neplave, destička sjíždí šikmo. Při výměně destiček čepy vyčistit a "
        "namazat tukem na brzdy (ne obyčejnou vazelínou – pryž nabobtná). Šrouby čepů měnit za nové "
        "(renaultbook: díl po demontáži nový).")
    put(rod(f"Odvzdusnovaci_sroub_trmenu_{n}", lpt(0.0, s, TH, 0.134, 0.012, H - 0.088),
            lpt(0.0, s, TH, 0.152, 0.012, H - 0.092), 0.0045, "Brzdy", mats["sroub"], seg=6),
        "Brzdy", S_CALIPER, "odvzdusnovaci sroubek s cepickou nahore na trmenu",
        "Zarezlý odvzdušňovač – při povolování se ulomí; klíč očkový (ne otevřený), předem odrezovač. "
        "Odvzdušňuje se od nejvzdálenějšího kola (renaultbook: postup odvzdušnění).", level=2)
    # bracket: plate behind the disc + two inner legs at the pad ends; 2 bolts into the knuckle
    br = lbox(f"Drzak_trmenu_{n}", 0.0, s, TH, 0.074, 0.0, H - 0.064, H - 0.054, 0.028, 0.150, "Brzdy")
    merge(br, [lbox(f"_bl1{n}", 0.0, s, TH, 0.110, 0.077, H - 0.064, H - 0.046, 0.044, 0.012, "Brzdy"),
               lbox(f"_bl2{n}", 0.0, s, TH, 0.110, -0.077, H - 0.064, H - 0.046, 0.044, 0.012, "Brzdy")])
    put(br, "Brzdy", S_CALIPER, "drzak desticek (2 srouby do tehlice), nese vodici cepy trmenu a vedeni desticek",
        "Rez pod destičkami v držáku: destičky se zasekávají, pískání – vedení očistit kartáčem "
        "(renaultbook: drátěný kartáč a čistič brzd).", level=2)
    bb = [bolt(f"_bb{n}{k}", lpt(0.0, s, TH, 0.070, t, H - 0.108), lpt(0.0, s, TH, 0.070, t, H - 0.054),
               0.0095, 0.006, 0.009, "Brzdy") for k, t in enumerate((0.045, -0.045))]
    merge(bb[0], bb[1:])
    bb[0].name = f"Srouby_drzaku_trmenu_{n}"
    put(bb[0], "Brzdy", S_CALIPER + "; velikost a moment neovereny", "2 srouby drzaku trmenu ze zadu tehlici",
        "Zarezlé šrouby držáku (kotouč nejde dolů bez sundání držáku): odrezovač, nástrčný klíč s "
        "dlouhou pákou; při montáži zajistit lepidlem na závity podle příručky.", level=1)
    for y0, lbl in ((H - 0.0625, "vnitrni"), (H - 0.0215, "vnejsi")):
        put(lbox(f"Desticka_{lbl}_{n}", 0.0, s, TH, 0.1085, 0.0, y0, y0 + 0.018, 0.041, 0.140, "Brzdy", mats["pryz"]),
            "Brzdy", S_PAD, "brzdova desticka 140 x 18 (s nosnou deskou), Teves, bez indikatoru "
            "opotrebeni; od 04/2015 se montovala 155 x 17",
            "Sjeté destičky: skřípání kov na kov, delší brzdná dráha, klesá hladina brzdové kapaliny. "
            "Logan nemá elektrický indikátor – kontrolovat tloušťku při přezouvání.", level=2)
    # dust shield behind the disc, cut away at the caliper
    put(lathe(f"Kryt_kotouce_{n}", [(0.062, H - 0.052), (0.126, H - 0.052), (0.126, H - 0.050), (0.062, H - 0.050)],
              0.0, R, s, "Brzdy", mats["ocel"], seg=64, a0=TH + math.radians(45), a1=TH + math.radians(315)),
        "Brzdy", "renaultbook: ochranny plech kotouce (" + RB + "/peredniy-diskovyy-tormoznoy-mehanizm); tvar odhad",
        "plechovy kryt kotouce na tehlici, u trmenu vyrez",
        "Ohnutý nebo prorezlý kryt drhne o kotouč – škrábavý zvuk při jízdě; stačí ohnout zpět.")
    # flexible hose 476 mm: body bracket -> clip on the strut -> caliper
    cal_in = lpt(0.0, s, TH, 0.110, -0.012, H - 0.101)
    body = (-0.060, s * 0.560, 0.600)
    clip = (-0.035, s * 0.602, 0.540)      # hole in the strut tab Drzak_hadice_na_stojce (PredniNaprava L3)
    hose = tube(f"Brzdova_hadice_{n}", [body, (-0.045, s * 0.585, 0.580), clip,
                                        (-0.050, s * 0.655, 0.470), (-0.115, s * 0.662, 0.475),
                                        (-0.150, s * 0.668, 0.400), cal_in], 0.005, "Brzdy", mats["pryz"])
    put(hose, "Brzdy", S_FHOSE, f"pruzna hadice od drzaku na karoserii pres sponu na stojce k trmenu; delka "
        f"osy v modelu {curve_length(hose) * 1000:.0f} mm (katalog 476); trasa odhad",
        (ACC_R + "hadici a její držák na stojce (při převrácení se může přiskřípnout). " if right else "")
        + "Popraskaná nebo uvnitř nabobtnalá hadice: měkký pedál, únik, třmen neodbrzďuje. Měnit po "
        "10 letech; spoj hadice–trubka 14 Nm.", level=2)
    put(merge(obox(f"Drzak_hadice_predni_{n}", (body[0], body[1], body[2] + 0.010), (0.030, 0.008, 0.025), "Brzdy",
                   mats["ocel"]),
              [rod(f"_hf{n}", body, (body[0], body[1], body[2] + 0.025), 0.0065, "Brzdy", mats["sroub"], seg=6)]),
        "Brzdy", S_FHOSE, "drzak hadice na karoserii s prechodem trubka-hadice (sestihran trubky + "
        "pojistna spona)", "Zarezlá převlečná matice trubky: povolovat klíčem na brzdové trubky (ne "
        "otevřeným), jinak se okousne.", level=1)
    put(rod(f"Spona_hadice_stojka_{n}", tuple(Vector(clip) + Vector((0, 0, -0.016))),
            tuple(Vector(clip) + Vector((0, 0, -0.012))), 0.008, "Brzdy", mats["ocel"]),
        "Brzdy", S_FHOSE + "; tvar spony odhad",
        "pojistna spona hadice pod plechem drzaku na stojce (plech = PredniNaprava Drzak_hadice_na_stojce); "
        "pres drzak vede i kabel snimace ABS",
        "Utržený držák nebo ztracená spona: hadice se odírá o pneu.")
    # wheel speed sensor in the knuckle, cable up the strut, connector behind the arch liner
    sa = math.radians(60)
    sx, sz = 0.052 * math.cos(sa), R + 0.052 * math.sin(sa)
    fx, fz = 0.070 * math.cos(sa), R + 0.070 * math.sin(sa)
    put(merge(rod(f"Snimac_ABS_{n}", (sx, s * 0.650, sz), (sx, s * 0.689, sz), 0.009, "Brzdy"),
              [obox(f"_sf{n}", ((sx + fx) / 2, s * 0.656, (sz + fz) / 2), (0.034, 0.006, 0.014), "Brzdy",
                    rot=(0, -sa, 0))]),
        "Brzdy", S_SENS, "snimac otacek kola zasunuty zezadu do tehlice osove proti magnetickemu impulznimu krouzku na "
        "vnitrni strane loziska (PredniNaprava Impulzni_krouzek_ABS); prirubka s 1 sroubem; uhel a polomer "
        "odhad (mimo kloub poloosy)",
        "Vadný snímač, rez pod ním nebo nečistota na kroužku: svítí kontrolka ABS (brzdy fungují bez ABS), "
        "chyba s číslem kola. Často stačí snímač vyndat, vyčistit otvor a vrátit. Kabel nenatahovat "
        "a nekroutit (renaultbook).")
    put(bolt(f"Sroub_snimace_ABS_{n}", (fx, s * 0.648, fz), (fx, s * 0.672, fz), 0.0055, 0.0030, 0.005, "Brzdy"),
        "Brzdy", S_EST, "sroub prirubky snimace (velikost odhad)",
        "Zarezlý šroub v hliníku/oceli těhlice – odrezovač, malý ráčnový klíč.")
    con = (-0.130, s * 0.620, 0.620)
    put(tube(f"Kabel_snimace_ABS_{n}", [(sx, s * 0.650, sz), (sx + 0.012, s * 0.655, sz + 0.035), (0.042, s * 0.656, 0.430),
                                        (0.034, s * 0.656, 0.485), (0.000, s * 0.648, 0.515), (-0.034, s * 0.638, 0.532),
                                        (-0.040, s * 0.612, 0.546), (-0.065, s * 0.604, 0.580),
                                        (-0.100, s * 0.610, 0.612), con],
             0.003, "Brzdy", mats["kabel"]),
        "Brzdy", S_SENS, "kabel snimace pred tlumicem nahoru a s hadici pres drzak na stojce ke konektoru za podbehovou vlozkou",
        "Přetržený nebo prodřený kabel (pohyb kola, pneu): kontrolka ABS, občas jen při propružení.")
    put(obox(f"Konektor_snimace_ABS_{n}", con, (0.030, 0.016, 0.018), "Brzdy", mats["konektor"]),
        "Brzdy", S_SENS, "konektor snimace v podbehu; pristup po sundani podbehove vlozky (renaultbook)",
        "Zkorodovaný konektor (sůl z podběhu): přerušovaná kontrolka ABS. Rozpojit, očistit, "
        "kontakt-sprej; ohmmetrem změřit snímač proti druhé straně.", level=2)

# =================================================================================================
# BRZDY - rear: 9-inch drums (228.6), shoes 228 x 42, wheel cylinder 19
# =================================================================================================
for s, sn in SIDES:
    n = "Z" + sn
    right = sn == "P"
    DO = HUB_R - 0.089               # drum open edge |y| = 0.689
    drum = lathe(f"Brzdovy_buben_{n}", [(0.1143, DO), (0.1305, DO), (0.1305, DO + 0.060), (0.118, DO + 0.070),
                                        (0.080, DO + 0.072), (0.070, HUB_R), (0.031, HUB_R), (0.031, DO + 0.030),
                                        (0.045, DO + 0.030), (0.045, DO + 0.056), (0.1143, DO + 0.0523)],
                 RX, R, s, "Brzdy", seg=64)
    boolean_cut(drum, [c.cylinder(f"_dbh{k}", (RX + 0.050 * math.cos(a), s * (HUB_R - 0.010), R + 0.050 * math.sin(a)),
                                  0.0060, 0.03, cols["Brzdy"], axis="Y", segments=16) for k, a in enumerate(BOLT_ANG)])
    put(drum, "Brzdy", S_DRUM, "buben 9\" s integrovanym loziskem a magnetickym krouzkem ABS: vnitrni 228,6 "
        "(mez 229,5), vnejsi 261, celkova vyska 89, trecni plocha 52,3; 4 zavity M12x1,5 pro kolove srouby. "
        "Sedan ma 203 mm (Delphi BFR624) - pro MCV (K52) plati 9\"",
        (ACC_R + "házení pravého zadního bubnu/ložiska po nárazu kola. " if right else "")
        + "Vydřený buben (nad 229,5) nebo oválný: pulzování pedálu, slabá ruční. Zarezlý buben jde těžko "
        "dolů – povolit ruční, zatlačit samostavěč otvorem. Hučení = ložisko (mění se buben). Při "
        "objednání buben „s ABS“ a 228 mm (kombi), ne 203 mm sedanu.", level=3)
    SH = DO - 0.005                  # backing plate outer face
    put(rod(f"Stit_brzdy_{n}", (RX, s * (SH - 0.004), R), (RX, s * SH, R), 0.133, "Brzdy", seg=48),
        "Brzdy", S_SHOE, "stit brzdy (drzi ho 4 srouby cepu na prirube ramene), nese valecek, operu celisti, "
        "pruchodku lanka a snimac ABS; prumer odhad podle bubnu",
        "Prorezlý štít: voda a špína do brzdy.")
    SHOE_Y = DO + 0.026
    cz = R + 0.098
    cyl = rod(f"Brzdovy_valecek_{n}", (RX - 0.030, s * SHOE_Y, cz), (RX + 0.030, s * SHOE_Y, cz), 0.0125, "Brzdy")
    merge(cyl, [obox(f"_cb{n}", (RX, s * (SH + 0.010), cz), (0.030, 0.020, 0.020), "Brzdy")])
    put(cyl, "Brzdy", S_SHOE, "kolovy valecek nahore na stitu, dva pisty 19 mm (K52; sedan 17,5), drzi ho "
        "2 srouby ze zadu stitu", "Zatuhlé pístky nebo únik: kolo nebrzdí, čelisti mastné (pak vyměnit), "
        "mokrá skvrna na vnitřní straně kola. Zarezlé pístky = zadní brzdy „chytají“ nebo neodbrzďují.",
        level=2)
    put(merge(bolt(f"Srouby_valecku_{n}", (RX + 0.018, s * (SH - 0.010), cz), (RX + 0.018, s * (SH + 0.010), cz),
                   0.0065, 0.004, 0.006, "Brzdy"),
              [bolt(f"_vb{n}", (RX - 0.018, s * (SH - 0.010), cz), (RX - 0.018, s * (SH + 0.010), cz), 0.0065, 0.004,
                    0.006, "Brzdy")]),
        "Brzdy", S_SHOE + "; velikost odhad", "2 srouby valecku ze zadni strany stitu",
        "Zarezlé šroubky válečku – malé, snadno se strhnou; odrezovač den předem.")
    put(rod(f"Odvzdusnovaci_sroub_valecku_{n}", (RX - 0.012, s * (SH - 0.002), cz + 0.006),
            (RX - 0.012, s * (SH - 0.020), cz + 0.012), 0.004, "Brzdy", mats["sroub"], seg=6),
        "Brzdy", S_SHOE, "odvzdusnovaci sroubek valecku (ze zadu stitu, nahore)",
        "Ulomený odvzdušňovač = nový váleček. Zadní kola se odvzdušňují první (nejdál od hlavního válce).",
        level=2)
    for a0, a1, lbl in ((-76, 76, "predni"), (104, 256, "zadni")):
        a0r, a1r = math.radians(a0), math.radians(a1)
        lining = lathe(f"Celist_{lbl}_{n}", [(0.1094, SHOE_Y - 0.021), (0.1138, SHOE_Y - 0.021),
                                            (0.1138, SHOE_Y + 0.021), (0.1094, SHOE_Y + 0.021)],
                       RX, R, s, "Brzdy", mats["pryz"], seg=72, a0=a0r, a1=a1r)
        table = lathe(f"_tab{lbl}{n}", [(0.1064, SHOE_Y - 0.021), (0.1094, SHOE_Y - 0.021),
                                        (0.1094, SHOE_Y + 0.021), (0.1064, SHOE_Y + 0.021)],
                      RX, R, s, "Brzdy", mats["ocel"], seg=72, a0=a0r, a1=a1r)
        web = lathe(f"_web{lbl}{n}", [(0.072, SHOE_Y - 0.002), (0.1064, SHOE_Y - 0.002),
                                      (0.1064, SHOE_Y + 0.002), (0.072, SHOE_Y + 0.002)],
                    RX, R, s, "Brzdy", mats["ocel"], seg=72, a0=a0r + 0.06, a1=a1r - 0.06)
        merge(lining, [table, web])
        put(lining, "Brzdy", S_SHOE, "celist 228 x 42 (Bosch, oblozeni 4,85): oblozeni na plechove patce se "
            "zebrem; " + ("na zebru zadni celisti je otocne packa rucni brzdy" if lbl == "zadni"
                          else "s predni celisti spolupracuje samostavec"),
            "Sjeté (pod ~1 mm) nebo mastné obložení: slabá ruční, dlouhý zdvih páky. Po výměně čelistí "
            "znovu nasadit páčku a rozpěrku samostavěče, seřídit ruční brzdu u páky (renaultbook).", level=2)
    y_lev = s * (SHOE_Y - 0.008)
    lev_top = (RX - 0.022, y_lev, R + 0.070)
    lev_bot = (RX - 0.047, y_lev, R - 0.065)
    put(plate(f"Packa_rucni_brzdy_{n}", lev_top, lev_bot, 0.018, 0.004, "Brzdy", mats["ocel"]),
        "Brzdy", S_SHOE, "packa rucni brzdy otocne na zebru zadni celisti; dole oko lanka (rozmery odhad)",
        "Zarezlý čep páčky: ruční nebrzdí nebo neodbrzdí; po výměně čelistí páčka špatně nasazená.")
    put(plate(f"Rozperka_samostavece_{n}", (RX + 0.058, y_lev, R + 0.054), (RX - 0.027, y_lev, R + 0.054),
              0.013, 0.006, "Brzdy", mats["ocel"]),
        "Brzdy", S_SHOE, "rozperka s automatickym samostavecem pod valeckem (renaultbook: samostavec "
        "vule celisti); prenasi silu packy a dostavuje celisti (tvar odhad)",
        "Zarezlý samostavěč: čelisti se nedostavují, roste zdvih pedálu i páky ruční brzdy. Špatně "
        "seřízená ruční brzda samostavěč vyřadí (renaultbook).")
    y_spr = s * (SHOE_Y + 0.008)
    put(spring(f"Pruzina_celisti_horni_{n}", (RX + 0.045, y_spr, R + 0.072), (RX - 0.045, y_spr, R + 0.072),
               0.005, 0.0012, 15, "Brzdy", mats["pruzinka"]),
        "Brzdy", S_SHOE, "horni vratna pruzina celisti", "Prasklá vratná pružina: brzda drhne, kolo se hřeje.")
    put(spring(f"Pruzina_celisti_dolni_{n}", (RX + 0.045, y_spr, R - 0.080), (RX - 0.045, y_spr, R - 0.080),
               0.005, 0.0012, 15, "Brzdy", mats["pruzinka"]),
        "Brzdy", S_SHOE, "dolni vratna pruzina u opery celisti", "Prasklá dolní pružina: čelist se uvolní a drhne.")
    put(obox(f"Opora_celisti_{n}", (RX, s * (SH + 0.014), R - 0.097), (0.038, 0.028, 0.016), "Brzdy"),
        "Brzdy", S_SHOE, "opora dolnich koncu celisti na stitu", "Vydřená opora: čelisti klepou při změně směru.")
    for sx, lbl in ((1, "predni"), (-1, "zadni")):
        hx = RX + sx * 0.081
        put(spring(f"Pridrzna_pruzina_{lbl}_{n}", (hx, s * SH, R), (hx, s * (SHOE_Y + 0.004), R),
                   0.006, 0.0010, 5, "Brzdy", mats["pruzinka"]),
            "Brzdy", S_SHOE, "pridrzna pruzina s kolikem pres stit (renaultbook: pritlacna pruzina, kolik, miska)",
            "Chybějící přídržná pružina: čelist se kroutí, drhne.")
    entry = (RX - 0.045, s * SH, R - 0.056)
    put(tube(f"Konec_lanka_{n}", [entry, (RX - 0.046, s * (SH + 0.012), R - 0.060), lev_bot],
             0.002, "Brzdy", mats["lanko"], smooth=False),
        "Brzdy", S_HB, "konec lanka v bubnu: bovden drzi ve stitu, hlavicka lanka v oku packy",
        "Lanko zarezlé v průchodce štítem: ruční nedrží nebo kolo zůstane přibrzděné. Hlavička se z páčky "
        "vyvléká kleštěmi a šroubovákem (renaultbook).")
    sens = (RX - 0.034, s * 0.668, R + 0.045)
    put(rod(f"Snimac_ABS_{n}", sens, (RX - 0.034, s * 0.697, R + 0.045), 0.009, "Brzdy"),
        "Brzdy", S_SENS + "; " + S_DRUM.split(";")[1], "snimac otacek zadniho kola ve stitu, cte magneticky "
        "krouzek loziska v bubnu (poloha odhad)",
        "Vadný snímač nebo poškozený magnetický kroužek (při výměně bubnu zvolit buben „s ABS“): kontrolka ABS.")
    con = (-2.280, s * 0.648, 0.425)
    put(tube(f"Kabel_snimace_ABS_{n}", [sens, (RX - 0.010, s * 0.648, 0.380), (-2.500, s * 0.648, 0.392),
                                        (-2.380, s * 0.648, 0.412), con], 0.003, "Brzdy", mats["kabel"]),
        "Brzdy", S_SENS, "kabel snimace podel ramene ke konektoru pod karoserii pred zadnim podbehem",
        "Prodřený kabel u ramene: přerušovaná kontrolka ABS.")
    put(obox(f"Konektor_snimace_ABS_{n}", con, (0.030, 0.016, 0.018), "Brzdy", mats["konektor"]),
        "Brzdy", S_SENS, "konektor zadniho snimace (renaultbook: pristup po sundani zadni podbehove vlozky)",
        "Zkorodovaný konektor: přerušovaná kontrolka ABS – očistit, kontakt-sprej.", level=2)
    # hose 330 mm body -> arm, rigid pipe on the arm -> wheel cylinder
    hb = (-2.300, s * 0.520, 0.425)
    ha = (-2.470, s * 0.600, 0.352)
    hose = tube(f"Brzdova_hadice_{n}", [hb, (-2.300, s * 0.525, 0.355), (-2.360, s * 0.535, 0.305),
                                        (-2.440, s * 0.550, 0.300), (-2.475, s * 0.580, 0.360), ha],
                0.005, "Brzdy", mats["pryz"])
    put(hose, "Brzdy", S_RHOSE, f"zadni pruzna hadice od drzaku na karoserii k drzaku na rameni; delka osy v "
        f"modelu {curve_length(hose) * 1000:.0f} mm (katalog 330); trasa odhad",
        "Popraskaná hadice: únik, měkký pedál. Hadice-trubka 14 Nm.", level=2)
    put(obox(f"Drzak_hadice_zadni_{sn}", (ha[0], ha[1], ha[2] - 0.004), (0.030, 0.030, 0.008), "Brzdy", mats["ocel"]),
        "Brzdy", S_RHOSE, "drzak spoje hadice-trubka na rameni napravy",
        "Zarezlá převlečná matice v držáku – klíč na brzdové trubky.")
    put(tube(f"Brzdove_potrubi_ramene_{n}", [ha, (-2.560, s * 0.612, 0.345), (RX + 0.040, s * 0.640, 0.390),
                                            (RX + 0.012, s * 0.676, cz + 0.002), (RX + 0.012, s * (SH - 0.001), cz + 0.002)],
             0.0024, "Brzdy", mats["potrubi"]),
        "Brzdy", S_RHOSE, "ocelova trubka 4,75 po rameni ke kolovemu valecku, v drzacich na napravy",
        "Koroze trubky na rameni: únik kapaliny – kontrolovat při STK. Držáky trubky se po demontáži "
        "mění za nové (renaultbook).", level=2)

# =================================================================================================
# BRZDY - hydraulics: servo, master cylinder, reservoir, ABS unit, pipes
# =================================================================================================
SERVO = (-0.450, 0.360, 0.720)
put(flat_caps(c.cylinder("Posilovac_brzd", SERVO, 0.115, 0.170, cols["Brzdy"], mats["Brzdy"], axis="X", segments=48)),
    "Brzdy", S_SERVO, "podtlakovy posilovac na prepazce na strane ridice, prumer 230 (rozhrani); hloubka "
    "odhad; matice zevnitr kabiny (drzi i konzolu pedalu)",
    "Netěsná membrána nebo zpětný ventil: tvrdý pedál, syčení u pedálu, přisávaný vzduch rozhodí "
    "volnoběh motoru (může přispět k cukání/chcípání!). Test: motor vypnout, pedál 5× sešlápnout, držet "
    "a nastartovat – pedál má mírně klesnout.", level=2)
put(merge(rod("Zpetny_ventil_posilovace", (-0.370, 0.300, 0.760), (-0.335, 0.300, 0.760), 0.009, "Brzdy",
              mats["nadobka"]),
          [rod("_gr", (-0.368, 0.300, 0.760), (-0.362, 0.300, 0.760), 0.016, "Brzdy", mats["pryz"])]),
    "Brzdy", S_SERVO, "zpetny ventil v pryzove prochodce v celu posilovace; na nej nasazena podtlakova "
    "hadice ze sani (Pohon: Hadice_podtlak_posilovac)",
    "Prasklá průchodka nebo vadný zpětný ventil: falešný vzduch do sání – kolísavé otáčky, chcípání "
    "na volnoběh, tvrdý pedál. Zkouška: vyndat ventil, foukat – má pustit jen jedním směrem.", level=2)
put(rod("Hlavni_brzdovy_valec", (-0.365, 0.360, 0.720), (-0.200, 0.360, 0.720), 0.022, "Brzdy"),
    "Brzdy", S_HYD, "tandemovy hlavni valec, vrtani 22,2, zdvih 36; dva diagonalni okruhy (PL+ZP, PP+ZL); "
    "delka odhad", "Opotřebené manžety: pedál pomalu propadá při držení, kapalina ubývá bez viditelného "
    "úniku (teče do posilovače – vlhko pod válcem).", level=2)
put(merge(obox("Matice_hlavniho_valce", (-0.356, 0.360, 0.720), (0.010, 0.120, 0.044), "Brzdy", mats["hlinik"]),
          [rod(f"_mn{k}", (-0.351, 0.360 + dy, 0.720), (-0.341, 0.360 + dy, 0.720), 0.0075, "Brzdy", mats["sroub"], seg=6)
           for k, dy in enumerate((0.045, -0.045))]),
    "Brzdy", S_SERVO, "priruba hlavniho valce a 2 matice na svornicich posilovace (klic odhad 13)",
    "Při výměně válce povolit nejdřív převlečné matice trubek (klíč na trubky), pak 2 matice příruby; "
    "pod pedál podpěra, aby nevytekla nádržka (renaultbook).", level=1)
put(obox("Nadobka_brzdove_kapaliny", (-0.270, 0.385, 0.790), (0.110, 0.080, 0.070), "Brzdy", mats["nadobka"]),
    "Brzdy", S_EST, "nadobka na hlavnim valci s ryskami MIN/MAX",
    "Klesající hladina = sjeté destičky nebo únik. Kapalinu DOT4 měnit po 2 letech (navlhá, vaří).")
put(rod("Vicko_nadobky_brzdove_kapaliny", (-0.285, 0.385, 0.825), (-0.285, 0.385, 0.843), 0.027, "Brzdy",
        mats["pryz"], seg=24),
    "Brzdy", S_EST, "sroubovaci vicko s plovakem cidla hladiny", "Ztracené těsnění víčka: kapalina navlhá.")
put(obox("Konektor_hladiny_brzdove_kapaliny", (-0.225, 0.430, 0.800), (0.020, 0.018, 0.016), "Brzdy", mats["konektor"]),
    "Brzdy", S_EST, "konektor cidla hladiny (kontrolka brzd na pristrojce)",
    "Svítí kontrolka brzd a hladina je v pořádku: zkorodovaný konektor nebo vadné čidlo.")

ABS = (-0.280, 0.510, 0.566)
abs_u = obox("ABS_jednotka", ABS, (0.090, 0.080, 0.075), "Brzdy", mats["hlinik"])
merge(abs_u, [c.cylinder("_abs_motor", (ABS[0] + 0.062, ABS[1], ABS[2]), 0.033, 0.050, cols["Brzdy"],
                         mats["ocel"], axis="X"),
              obox("_abs_ecu", (ABS[0] - 0.060, ABS[1], ABS[2]), (0.030, 0.085, 0.080), "Brzdy", mats["kabel"])]
      + [rod(f"_port{k}", (px, ABS[1] + py, ABS[2] + 0.0375), (px, ABS[1] + py, ABS[2] + 0.047), 0.006, "Brzdy",
             mats["sroub"], seg=6)
         for k, (px, py) in enumerate(((-0.300, -0.020), (-0.260, -0.020), (-0.310, 0.020), (-0.290, 0.020),
                                       (-0.270, 0.020), (-0.250, 0.020)))])
put(abs_u, "Brzdy", S_ABS, "hydraulicka jednotka ABS (hlinikovy blok s ventily, cerpadlo s motorem, "
    "pripojena ridici jednotka); 6 pripojek nahore: 2 z hlavniho valce, 4 ke kolum; EBD elektronicky. "
    "POLOHA A ROZMER ODHAD (vlevo pod hlavnim valcem) - overit pohledem do motoroveho prostoru",
    "Kontrolka ABS: nejčastěji snímač kola nebo jeho kabel, pak konektor jednotky (koroze), vzácně "
    "řídicí jednotka (studené spoje). Po výměně jednotky odvzdušnit a ověřit diagnostikou (renaultbook). "
    "Momenty: trubky 14 Nm, tělo 21 Nm, držák 8 Nm.")
put(obox("Konektor_ABS_jednotky", (ABS[0] - 0.083, ABS[1], ABS[2]), (0.016, 0.060, 0.040), "Brzdy", mats["konektor"]),
    "Brzdy", S_ABS, "velky konektor ridici jednotky ABS (odpojit pri vymene, minus baterie napred)",
    "Koroze v konektoru: kontrolka ABS, chyby všech čtyř kol najednou. Konektor odjistit páčkou.")
put(merge(obox("Drzak_ABS_jednotky", (ABS[0], ABS[1], 0.4985), (0.080, 0.080, 0.010), "Brzdy", mats["ocel"]),
          [rod(f"_ab{k}", (ABS[0] + dx, ABS[1] + dy, 0.5035), (ABS[0] + dx, ABS[1] + dy, ABS[2] - 0.0375),
               0.009, "Brzdy", mats["pryz"]) for k, (dx, dy) in enumerate(((-0.025, 0.025), (0.025, 0.025),
                                                                            (0.0, -0.025)))]),
    "Brzdy", S_HYD + "; tvar a uchyceni odhad", "drzak jednotky ABS s pryzovymi "
    "silentbloky (3), na levem podelniku", "Prasklé pryže držáku: jednotka drnčí, při práci čerpadla hluk.")

for k, (px, y) in enumerate(((-0.300, 0.345), (-0.260, 0.375))):
    put(tube(f"Brzdove_potrubi_HV_ABS_{k + 1}", [(-0.240 - 0.04 * k, y, 0.700), (-0.270 - 0.02 * k, 0.440, 0.640),
                                                (px, ABS[1] - 0.020, ABS[2] + 0.047)],
             0.0024, "Brzdy", mats["potrubi"]),
        "Brzdy", S_HYD, f"okruh {k + 1}: hlavni valec -> jednotka ABS", "Koroze nebo netěsné převlečné matice: únik.")
LPF = (-0.060, 0.560, 0.600)       # front hose body bracket (|y|)
P = {"PL": (-0.270, 0.020), "PP": (-0.250, 0.020), "ZL": (-0.290, 0.020), "ZP": (-0.310, 0.020)}


def port(key):
    px, py = P[key]
    return (px, ABS[1] + py, ABS[2] + 0.047)


put(tube("Brzdove_potrubi_PL", [port("PL"), (-0.240, 0.540, 0.600), (-0.150, 0.575, 0.610), LPF],
         0.0024, "Brzdy", mats["potrubi"]),
    "Brzdy", S_HYD, "ABS -> levy predni (k hadici)", "Koroze, únik.")
put(tube("Brzdove_potrubi_PP", [port("PP"), (-0.250, 0.460, 0.650), (-0.350, 0.400, 0.650),
                                (-0.350, 0.200, 0.650), (-0.340, -0.250, 0.640), (-0.250, -0.520, 0.620),
                                mirror(LPF, -1)], 0.0024, "Brzdy", mats["potrubi"]),
    "Brzdy", S_HYD, "ABS -> pravy predni, napric pred posilovacem a po prepazce (trasa odhad)", "Koroze, únik.")
for key, s in (("ZL", 1), ("ZP", -1)):
    pts = [port(key), (-0.330 - (0.0 if s > 0 else 0.015), 0.530, 0.640)]
    if s < 0:
        pts += [(-0.360, 0.400, 0.665), (-0.360, 0.200, 0.665), (-0.350, -0.250, 0.655)]
    pts += [(-0.460, s * 0.445, 0.520), (-0.530, s * 0.440, 0.300), (-0.620, s * 0.440, 0.205),
            (-1.300, s * 0.440, 0.203), (-1.450, s * 0.520, 0.203), (-2.250, s * 0.520, 0.205),
            (-2.300, s * 0.520, 0.300), (-2.300, s * 0.520, 0.415)]
    put(tube(f"Brzdove_potrubi_{key}", pts, 0.0024, "Brzdy", mats["potrubi"]),
        "Brzdy", S_HYD, "ABS -> zadni " + ("levy" if s > 0 else "pravy (napric v motorovem prostoru)")
        + ": dolu u prepazky a pod podlahou z ~0,20 k drzaku hadice; trasa odhad",
        "Koroze ocelového potrubí pod podlahou (sůl): únik, propadající pedál. Kontrola při STK; spoje "
        "pod karoserií 10 Nm.")

# =================================================================================================
# BRZDY - handbrake: adjusting nut and balancer at the lever (Karoserie owns the lever), 2 cables
# =================================================================================================
EQ = (-1.560, 0.000, 0.432)
put(merge(obox("Vyrovnavac_rucni_brzdy", EQ, (0.020, 0.070, 0.014), "Brzdy", mats["ocel"]),
          [rod("_eqr", (EQ[0] + 0.010, 0, EQ[2]), (EQ[0] + 0.060, 0, EQ[2] + 0.010), 0.004, "Brzdy", mats["ocel"])]),
    "Brzdy", S_HB, "vahadlo (vyrovnavac) se zavitovou tyci pod pakou rucni brzdy na tunelu; obe lanka "
    "konci v nem; pristup po sundani stredove konzoly",
    "Vahadlo vyrovnává obě lanka – když jedno kolo brzdí víc, je zarezlé lanko té strany.")
put(rod("Seriz_matice_rucni_brzdy", (EQ[0] + 0.012, 0, EQ[2] + 0.002), (EQ[0] + 0.022, 0, EQ[2] + 0.004), 0.0065,
        "Brzdy", mats["sroub"], seg=6),
    "Brzdy", S_HB, "serizovaci matice na tahlu paky (renaultbook: povolit matici (1) pro uvolneni lanek)",
    "Seřízení (renaultbook): páku 5× zatáhnout, povolit, sundat konzolu, páka na 2 cvaknutí, utahovat "
    "matici, až nejde buben otočit rukou, pak páku několikrát zatáhnout a ověřit, že kola volně běží. "
    "Moc utažená = samostavěč nepracuje a kola drhnou.", level=2)
for sn, s in (("L", 1), ("P", -1)):
    pts = [(EQ[0] - 0.008, s * 0.030, EQ[2]), (-1.640, s * 0.080, 0.420), (-1.700, s * 0.110, 0.370),
           (-1.790, s * 0.120, 0.355), (-1.900, s * 0.250, 0.352), (-2.050, s * 0.450, 0.370),
           (-2.300, s * 0.548, 0.400), (-2.450, s * 0.566, 0.392), (-2.560, s * 0.585, 0.357),
           (-2.620, s * 0.645, 0.390), (RX - 0.080, s * 0.665, 0.330), (RX - 0.075, s * 0.672, 0.245),
           (RX - 0.045, s * (HUB_R - 0.094 - 0.004), R - 0.056)]
    put(tube(f"Lanko_rucni_brzdy_{sn}", pts, 0.004, "Brzdy", mats["lanko"]),
        "Brzdy", S_HB, "lanko v bovdenu od vahadla pod pakou: tunelem dozadu, nad nadrzi a podel ramene do "
        "stitu bubnu; pruchody tunelem a schodem podlahy maji pryzove pruchodky (Karoserie); delka a "
        "trasa odhad",
        "Zarezlé lanko v bovdenu (u ramene a ve štítu): ruční nebrzdí nebo kolo zůstane přibrzděné "
        "(zadní kolo se hřeje). Natažené lanko: dlouhý zdvih páky.")

# =================================================================================================
for o in list(bpy.data.objects):
    if o.name.startswith("_"):
        bpy.data.objects.remove(o)
c.save(os.path.join(ROOT, "parts", f"{PACKAGE}_L3.blend"))
counts = {n: len(cols[n].objects) for n in GROUP}
levels = {}
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVE"):
        key = (o["system"], o["level"])
        levels[key] = levels.get(key, 0) + 1
print("ZadekBrzdyKola L3 OK", counts, "celkem", sum(counts.values()))
print("UROVNE", sorted(levels.items()))
print("NEOZNACENO", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and "system" not in o])
print("BEZ PORUCH", [o.name for o in bpy.data.objects if o.type in ("MESH", "CURVE") and not o.get("poruchy")])
for nm in ("Brzdova_hadice_PL", "Brzdova_hadice_ZL"):
    print(f"DELKA {nm} {curve_length(bpy.data.objects[nm]) * 1000:.0f} mm")
print(f"DELKA zadni tlumic {(Vector(db) - Vector(dt)).length * 1000:.0f} mm")

R_ = os.path.join(ROOT, "renders")
c.preview(os.path.join(R_, f"{PACKAGE}_L3.png"))
c.preview(os.path.join(R_, f"{PACKAGE}_L3_spodek.png"), view=(0.6, -1.0, -0.6))


def closeup(path, hidden, keep, view, distance=3.6):
    hid = [o for o in bpy.data.objects if o.name in hidden]
    for o in hid:
        o.hide_render = True
    only = [o for o in bpy.data.objects if o.type in {"MESH", "CURVE"} and not o.hide_render and keep(o)]
    for o in bpy.data.objects:
        if o.type in {"MESH", "CURVE"} and o not in only:
            o["_was"] = o.hide_render
            o.hide_render = True
    c.preview(path, view=view, only=only, distance=distance)
    for o in bpy.data.objects:
        if "_was" in o:
            o.hide_render = o["_was"]
            del o["_was"]
    for o in hid:
        o.hide_render = False


def near(o, centre, rad):
    p = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
    return (p - Vector(centre)).length < rad


# left rear drum, drum + wheel removed, from outside left
closeup(os.path.join(R_, f"{PACKAGE}_L3_zadni_buben.png"),
        {"Pneu_ZL", "Disk_kola_ZL", "Brzdovy_buben_ZL", "Puklice_ZL", "Kolove_srouby_ZL", "Ventilek_ZL",
         "Matice_naboje_ZL", "Krytka_naboje_ZL"},
        lambda o: near(o, (RX, 0.70, R), 0.15) and not o.name.startswith(("Pistnice", "Tlumic")), view=(0.05, 1.0, 0.08), distance=3.6)
# left front brake, wheel removed, from outside left behind
closeup(os.path.join(R_, f"{PACKAGE}_L3_predni_brzda.png"),
        {"Pneu_PL", "Disk_kola_PL", "Puklice_PL", "Kolove_srouby_PL", "Ventilek_PL"},
        lambda o: near(o, (0.0, 0.70, R + 0.05), 0.25), view=(-0.55, 1.0, 0.35), distance=3.8)
# left rear corner from below/inside: spring, damper, hose, cable, sensor
closeup(os.path.join(R_, f"{PACKAGE}_L3_zadni_naprava.png"), {"Pneu_ZL", "Disk_kola_ZL", "Puklice_ZL"},
        lambda o: near(o, (-2.45, 0.45, 0.33), 0.45), view=(0.7, -0.5, -0.45), distance=3.4)
# servo, master cylinder, ABS unit and pipes
closeup(os.path.join(R_, f"{PACKAGE}_L3_posilovac_ABS.png"), set(),
        lambda o: near(o, (-0.30, 0.40, 0.62), 0.33), view=(1.0, -0.6, 0.7), distance=3.6)
# handbrake: balancer and cables from below
closeup(os.path.join(R_, f"{PACKAGE}_L3_rucni_brzda.png"), set(),
        lambda o: o.name.startswith(("Lanko_rucni", "Vyrovnavac", "Seriz_matice", "Rameno_zadni", "Zadni_pricka",
                                     "Stit_brzdy_Z", "Konec_lanka")),
        view=(0.3, -0.6, -1.0), distance=3.0)
# front wheel with hub cap and bolts, from outside left
closeup(os.path.join(R_, f"{PACKAGE}_L3_kolo.png"), {"Puklice_PL"},
        lambda o: o.name.endswith("_PL") and o.users_collection[0].name == "Kola", view=(0.0, 1.0, 0.1), distance=3.4)
