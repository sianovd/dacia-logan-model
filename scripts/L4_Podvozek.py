"""L4: Brzdy, Rizeni, Predni_naprava, Spojka_Prevodovka checked against the photos (2026-12-20).

Run by Fotky_L4.apply() after its own corrections (battery, brake reservoir, PS reservoir already moved there).
Report: stav/L4_Podvozek.md. Every changed object gets level 4, source (photos) and foto_L4 (what and how much).

Fixed references used here: battery Bosch S5 A08 (case bottom z 0.521, tray Baterie_drzak 0.511..0.541,
footprint x 0.112..0.312, y 0.223..0.552) and the body (bulkhead Stena_motoroveho_prostoru at x -0.58).
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

DATE = "2026-12-20"
F = {  # photo index (scripts/overeni.py fotky) -> file
    9: "IMG_20261220_121208587_HDR.jpg",
    13: "IMG_20261220_121220931.jpg",
    16: "IMG_20261220_121228542_HDR.jpg",
    31: "IMG_20261220_121326783.jpg",
    32: "IMG_20261220_121328688.jpg",
    33: "IMG_20261220_121331008_HDR.jpg",
    35: "IMG_20261220_121336570_HDR.jpg",
}
TRAY_Z = 0.511          # bottom of the battery tray (Baterie_drzak); battery case bottom 0.521
LIMIT_Z = 0.505         # highest point allowed for gearbox-top parts under the tray (6 mm clearance)


def src(*keys, extra=""):
    s = "fotka " + ", ".join(f"photos/{F[k]}" for k in keys) + f" ({DATE})"
    return s + ("; " + extra if extra else "")


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def mark(o, source, what):
    o["level"] = 4
    o["source"] = source
    o["foto_L4"] = what


def move(name, delta, source, what):
    o = bpy.data.objects.get(name)
    if not o:
        return None
    o.matrix_world = Matrix.Translation(Vector(delta)) @ o.matrix_world
    mark(o, source, what)
    return o


def move_center_to(name, target, source, what):
    o = bpy.data.objects.get(name)
    if not o:
        return None
    lo, hi = bbox(o)
    return move(name, Vector(target) - (lo + hi) / 2, source, what)


def remap_z(name, z_from, z0_old, z1_old, z0_new, z1_new):
    """Mesh vertices with world z > z_from are mapped linearly from [z0_old, z1_old] to [z0_new, z1_new]."""
    o = bpy.data.objects.get(name)
    if not o or o.type != "MESH":
        return None
    mw, mi = o.matrix_world, o.matrix_world.inverted()
    k = (z1_new - z0_new) / max(1e-6, (z1_old - z0_old))
    for v in o.data.vertices:
        p = mw @ v.co
        if p.z > z_from:
            p.z = z0_new + (p.z - z0_old) * k
            v.co = mi @ p
    o.data.update()
    return o


def rebuild_tube(name, pts, radius=None):
    """Replace a hose/cable with a tube through pts, keeping name, collection, material, tags and type."""
    o = bpy.data.objects.get(name)
    if not o:
        return None
    col = o.users_collection[0]
    mat = o.data.materials[0] if getattr(o.data, "materials", None) and len(o.data.materials) else None
    if radius is None:
        radius = getattr(o.data, "bevel_depth", 0) or 0.006
    props = {k: o[k] for k in o.keys() if k in ("system", "level", "source", "note", "poruchy")}
    old_type = o.type
    bpy.data.objects.remove(o, do_unlink=True)
    n = c.tube(name, pts, radius, col, mat)
    if old_type == "MESH":               # keep a mesh a mesh (geometry baked in world coordinates)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(n.evaluated_get(dg))
        cu = n.data
        bpy.data.objects.remove(n, do_unlink=True)
        bpy.data.curves.remove(cu)
        me.name = name
        n = bpy.data.objects.new(name, me)
        col.objects.link(n)
        if mat and not len(me.materials):
            me.materials.append(mat)
    for k, v in props.items():
        n[k] = v
    return n


def tube_radius(name):
    """Radius of a mesh tube from its first 10-vertex ring."""
    o = bpy.data.objects.get(name)
    if not o or o.type != "MESH" or len(o.data.vertices) < 10:
        return 0.006
    ring = [o.matrix_world @ o.data.vertices[i].co for i in range(10)]
    ctr = sum(ring, Vector()) / len(ring)
    return max(0.003, min(0.012, max((p - ctr).length for p in ring)))


def curve_pts(o):
    mw = o.matrix_world
    return [mw @ Vector(p.co[:3]) for sp in o.data.splines for p in sp.points] + \
           [mw @ p.co for sp in o.data.splines for p in sp.bezier_points]


# ------------------------------------------------------------------ brakes: servo, master cylinder, reservoir
def brakes():
    mc = bpy.data.objects.get("Hlavni_brzdovy_valec")
    sv = bpy.data.objects.get("Posilovac_brzd")
    s_mc = src(9, 32, 33, extra="cerna skorepina posilovace se svornikem a matici hlavniho valce je hned za nadobkou")
    if mc and sv:
        mlo, mhi = bbox(mc)
        slo, shi = bbox(sv)
        dx = mlo.x - shi.x                      # gap between servo front face and master cylinder flange
        if dx > 0.005:
            move("Posilovac_brzd", (dx, 0, 0), s_mc,
                 f"posilovac posunut o {dx*100:.1f} cm dopredu (celkem 26 cm od L3, stejne jako valec): predni stena "
                 "dosedla na prirubu hlavniho valce (fotka 09: skorepina posilovace se svornikem primo za nadobkou); "
                 "zadni stena je pak 31 cm pred prepazkou (x -0.58), prostor za ni na fotkach neni videt")
            slo, shi = bbox(sv)
        axis = (mlo + mhi) / 2
        move_center_to("Matice_hlavniho_valce", (shi.x + 0.012, axis.y, axis.z), s_mc,
                       "matice hlavniho valce prestehovany z puvodni polohy (25 cm vzadu, 15 cm k blatniku, 9 cm vys) "
                       "na prirubu valce na predni stene posilovace (fotka 09: matice vpravo od nadobky)")
        h = bpy.data.objects.get("Hadice_podtlak_posilovac")
        end = None
        if h and h.type == "CURVE":
            pts = curve_pts(h)
            if pts:
                end = min((pts[0], pts[-1]), key=lambda p: (p - (slo + shi) / 2).length)
        if end is not None:
            move_center_to("Zpetny_ventil_posilovace", (shi.x + 0.016, end.y, end.z),
                           src(9, extra="hadice podtlaku (Palivo_Sani) konci pred posilovacem; ventil sam neni videt"),
                           "zpetny ventil presunut ze zadni horni hrany posilovace na jeho predni skorepinu ke konci "
                           f"hadice podtlaku ({end.x:.3f}, {end.y:.3f}, {end.z:.3f}); poloha odhad")
    # brake fluid level connector: black connector on the engine side of the reservoir, rear half (photos 09, 13)
    nb = bpy.data.objects.get("Nadobka_brzdove_kapaliny")
    if nb:
        lo, hi = bbox(nb)
        o = bpy.data.objects.get("Konektor_hladiny_brzdove_kapaliny")
        if o:
            old = sum(bbox(o), Vector()) / 2
            tgt = (lo.x + 0.30 * (hi.x - lo.x), lo.y - 0.009, lo.z + 0.55 * (hi.z - lo.z))
            move_center_to("Konektor_hladiny_brzdove_kapaliny", tgt, src(9, 13),
                           f"konektor hladiny presunut z ({old.x:.2f}, {old.y:.2f}, {old.z:.2f}) na bok nadobky "
                           "ke motoru, zadni polovina, v pulce vysky (fotky 09, 13); presnost asi 2 cm")
    # lines master cylinder -> ABS unit: the MC end was dragged forward, the ABS end stayed short of the unit
    abs_u = bpy.data.objects.get("ABS_jednotka")
    mc = bpy.data.objects.get("Hlavni_brzdovy_valec")
    if abs_u and mc:
        alo, ahi = bbox(abs_u)
        mlo, mhi = bbox(mc)
        for i, port_y in ((1, 0.49), (2, 0.515)):
            n = f"Brzdove_potrubi_HV_ABS_{i}"
            o = bpy.data.objects.get(n)
            if not o or o.type != "CURVE":
                continue
            pts = curve_pts(o)
            p0 = max((pts[0], pts[-1]), key=lambda p: p.x)
            new = [tuple(p0), (p0.x - 0.01, p0.y + 0.05, mlo.z - 0.04),
                   (mlo.x - 0.06, 0.39 + 0.015 * i, alo.z + 0.03), (ahi.x + 0.03, port_y, ahi.z - 0.025),
                   (ahi.x, port_y, ahi.z - 0.025)]
            n2 = rebuild_tube(n, new, o.data.bevel_depth or 0.0025)
            mark(n2, "konec u valce podle fotek 32, 33 (" + DATE + "); ABS jednotka na fotkach neni videt, trasa odhad",
                 "trubka dotazena od hlavniho valce az k ABS jednotce (predtim koncila 9-14 cm pred ni)")


# ------------------------------------------------------------------ power steering hoses at the moved reservoir
def steering():
    r = bpy.data.objects.get("Nadobka_posilovace")
    if not r:
        return
    lo, hi = bbox(r)
    ctr = (lo + hi) / 2
    s16 = src(16, 31, 35, extra="sani hadice vychazi z boku nadobky ke motoru (-Y) vodorovne, se sponou")
    z0 = lo.z + 0.40 * (hi.z - lo.z)
    h = bpy.data.objects.get("Hadice_posilovace_sani")
    if h and h.type == "CURVE":
        pts = curve_pts(h)
        pump = min((pts[0], pts[-1]), key=lambda p: p.y)
        if bpy.data.objects.get("Cerpadlo_posilovace", None) and bpy.data.objects["Cerpadlo_posilovace"].get("level") == 4:
            pump = pump + Vector((0, 0, ENGINE_DZ))     # pump moved with the engine in engine_follow()
        new = [(ctr.x, lo.y + 0.004, z0), (ctr.x + 0.005, lo.y - 0.05, z0 - 0.005), (0.43, 0.16, 0.50),
               (0.50, 0.10, 0.43), (0.55, -0.10, 0.42), tuple(pump)]
        n = rebuild_tube("Hadice_posilovace_sani", new)
        mark(n, s16, "zacatek sani hadice: z boku nadobky vodorovne ke motoru (fotka 16), predtim ze dna; "
                     "dal puvodni trasa k cerpadlu (odhad)")
        move_center_to("Spona_hadice_sani_1", (ctr.x, lo.y - 0.022, z0), s16,
                       "spona sani hadice presunuta od stare polohy nadobky (vpravo, y -0.49) k nove nadobce "
                       "vlevo vpredu, 2 cm od hrdla (fotka 16)")
    h = bpy.data.objects.get("Hadice_posilovace_vratna")
    if h and h.type == "CURVE":
        pts = curve_pts(h)
        rack = min((pts[0], pts[-1]), key=lambda p: p.x)
        new = [tuple(rack), (-0.272, 0.19, 0.335), (-0.262, 0.05, 0.335), (-0.215, -0.08, 0.345),
               (-0.15, -0.2, 0.37), (-0.06, -0.345, 0.37), (0.15, -0.35, 0.35), (0.40, -0.35, 0.38),
               (0.58, -0.12, 0.40), (0.55, 0.10, 0.40), (0.46, 0.26, 0.46), (ctr.x + 0.01, ctr.y, lo.z - 0.03),
               (ctr.x + 0.01, ctr.y, lo.z + 0.004)]
        n = rebuild_tube("Hadice_posilovace_vratna", new)
        mark(n, src(16, extra="nadobka; trasa hadice odhad, na fotkach neni videt"),
             "vratna hadice konci ve dne nove nadobky vlevo vpredu (predtim koncila na stare poloze vpravo "
             "u y -0.45, 75 cm od nadobky); trasa kolem predku motoru je odhad")
        move_center_to("Spona_hadice_vratne", (ctr.x + 0.01, ctr.y, lo.z - 0.015),
                       src(16, extra="poloha spony odhad"),
                       "spona vratne hadice presunuta ke dnu nove nadobky (predtim vpravo u y -0.43)")


# ------------------------------------------------------------------ parts bolted to the engine follow L4_Motor
ENGINE_DZ = -0.04       # L4_Motor lowers the whole engine by 4 cm (photos: oil cap, dipstick, mount bolts)
FULL = ("Skrin_spojky", "Prevodovka_JH3", "Prevodovka_kryt_5_stupne", "Diferencial", "Prevodovka_vypustny_sroub",
        "Prevodovka_plnici_sroub", "Prevodovka_spinac_couvani", "Prevodovka_stitek", "Prevodovka_svorniky_ulozeni",
        "Lamela_spojky", "Pritlacny_talir", "Spojka_vypinaci_lozisko", "Spojka_vodici_trubka",
        "Vidlicka_spojky", "Spojka_drzak_lanka", "Prevodovka_paky_razeni", "Prevodovka_drzak_lanek_razeni",
        "Kloub_vnitrni_leva", "Priruba_manzety_leva", "Kloub_vnitrni_prava", "Tesneni_diferencialu_prave",
        # PS pump sits on the engine
        "Cerpadlo_posilovace", "Remenice_cerpadla_posilovace", "Drzak_cerpadla_posilovace", "Spona_hadice_sani_2")
# driveshafts: inner end follows the gearbox, outer joint stays in the hub (linear in |y|)
SHEAR = {"Manzeta_vnitrni_leva": (0.38, 0.72), "Poloosa_leva": (0.38, 0.72), "Manzeta_vnejsi_leva": (0.38, 0.72),
         "Kloub_vnejsi_leva": (0.38, 0.72), "Manzeta_vnitrni_prava": (-0.16, -0.72), "Poloosa_prava": (-0.16, -0.72),
         "Manzeta_vnejsi_prava": (-0.16, -0.72), "Kloub_vnejsi_prava": (-0.16, -0.72)}


def engine_follow():
    if not bpy.data.objects.get("Blok_valcu") or not bpy.data.objects.get("Prevodovka_JH3"):
        return
    s = ("posun s motorem podle L4_Motor (vicko oleje, merka, srouby praveho uchyceni na fotkach 19, 28, 30, 31, 33-35 "
         "3-5,5 cm niz; " + DATE + ")")
    for n in FULL:
        move(n, (0, 0, ENGINE_DZ), s, f"posunuto s motorem o {-ENGINE_DZ*100:.0f} cm niz (prisroubovano k motoru)")
    for n, (y_in, y_out) in SHEAR.items():
        o = bpy.data.objects.get(n)
        if not o or o.type != "MESH":
            continue
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        for v in o.data.vertices:
            p = mw @ v.co
            w = min(1.0, max(0.0, (y_out - p.y) / (y_out - y_in)))
            if w:
                p.z += ENGINE_DZ * w
                v.co = mi @ p
        o.data.update()
        mark(o, s, f"vnitrni konec posunut s prevodovkou o {-ENGINE_DZ*100:.0f} cm niz, vnejsi kloub v naboji zustal")
    for n in ("Lanko_razeni_1", "Lanko_razeni_2"):
        o = bpy.data.objects.get(n)
        if not o or o.type != "MESH":
            continue
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        for v in o.data.vertices:
            p = mw @ v.co
            w = min(1.0, max(0.0, (p.x + 0.30) / 0.30))
            if w:
                p.z += ENGINE_DZ * w
                v.co = mi @ p
        o.data.update()
        mark(o, s, f"konec u prevodovky posunut o {-ENGINE_DZ*100:.0f} cm niz (nabeh od x -0.30), konec u radicky zustal")
    o = bpy.data.objects.get("Hadice_posilovace_tlakova")
    if o and o.type == "CURVE":
        pts = curve_pts(o)
        a = min((pts[0], pts[-1]), key=lambda p: p.y)       # pump end
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        for sp in o.data.splines:
            for q in sp.points:
                p = mw @ Vector(q.co[:3])
                d = (p - a).length
                w = 1.0 if d <= 0.08 else max(0.0, 2.0 - d / 0.08)
                if w:
                    p = mi @ (p + Vector((0, 0, ENGINE_DZ * w)))
                    q.co = (p.x, p.y, p.z, q.co[3])
        mark(o, s, f"konec u cerpadla posunut s motorem o {-ENGINE_DZ*100:.0f} cm niz")


# ------------------------------------------------------------------ gearbox top under the battery
def gearbox_top():
    why = ("baterie (pevna, z 8 fotek) ma dno v z 0.521 a podlozku od z 0.511; dily na vrchu prevodovky do ni "
           "zasahovaly. Skrin prevodovky jde jen s motorem (L4_Motor -4 cm, vrch pak 0.45-0.465); "
           "dily vycnivajici nad ni jsou snizene pod podlozku")
    s = "geometricka kontrola proti baterii z fotek 08, 16, 31-35 (" + DATE + "); dily samy na fotkach nejsou videt"
    dz = -0.063
    for n, label in (("Vidlicka_spojky", "paka vidlice spojky"), ("Spojka_drzak_lanka", "horni cast drzaku lanka (doraz bowdenu)")):
        o = bpy.data.objects.get(n)
        if not o or o.type != "MESH":
            continue
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        top = max((mw @ v.co).z for v in o.data.vertices)
        cut = top - 0.025                       # the upper 2.5 cm of the part (lever / sheath stop)
        sh = LIMIT_Z - top
        if sh < 0:
            for v in o.data.vertices:
                p = mw @ v.co
                if p.z > cut:
                    p.z += sh
                    v.co = mi @ p
            o.data.update()
            mark(o, s, f"{label}: s prevodovkou o {-ENGINE_DZ*100:.0f} cm niz a navic o {-sh*100:.1f} cm "
                       f"(vrch {top - ENGINE_DZ:.3f} -> {LIMIT_Z:.3f}); " + why)
    o = bpy.data.objects.get("Lanko_spojky")
    if o and o.type == "MESH":
        mw, mi = o.matrix_world, o.matrix_world.inverted()
        for v in o.data.vertices:
            p = mw @ v.co
            k = min(1.0, max(0.0, (p.x + 0.20) / 0.20))
            if k:
                p.z += dz * k
                v.co = mi @ p
        o.data.update()
        mark(o, s, f"konec lanka u prevodovky snizen o {-dz*100:.1f} cm (4 cm s motorem + 2.3 cm pod podlozku baterie), nabeh "
                   "od x -0.20 plynuly; k prepazce beze zmeny; " + why)
    o = bpy.data.objects.get("Odvetrani_prevodovky")
    if o and o.type == "MESH":
        rad = tube_radius("Odvetrani_prevodovky")
        mw = o.matrix_world
        vs = [mw @ v.co for v in o.data.vertices]
        rings = [sum(vs[i:i + 10], Vector()) / 10 for i in range(0, len(vs) - 9, 10)]
        tail = [p for p in rings if p.y < 0.215 and p.z > 0.655]
        base = rings[0]
        jh = bpy.data.objects.get("Prevodovka_JH3")
        if jh is not None and jh.get("level") == 4:
            base = base + Vector((0, 0, ENGINE_DZ))   # gearbox moved with the engine, filter end stays
        zt = 0.485                              # between gearbox top (0.465 after the move) and the tray
        pts = [tuple(base), (base.x - 0.006, base.y - 0.02, zt), (0.150, 0.262, zt), (0.132, 0.232, zt),
               (0.112, 0.212, 0.52), (0.104, 0.206, 0.57), (0.102, 0.205, 0.62)] + [tuple(p) for p in tail]
        n = rebuild_tube("Odvetrani_prevodovky", pts, rad)
        mark(n, s, "hadicka odvetrani vedena pod podlozkou baterie ke strane motoru a nahoru vedle baterie (y < 0.215); "
                   "predtim sla sikmo pres baterii (az 7 cm do ni); konec u filtru beze zmeny; " + why)
    o = bpy.data.objects.get("Prevodovka_svorniky_ulozeni")
    if o:
        lo, hi = bbox(o)
        if hi.z > TRAY_Z - 0.002:
            remap_z("Prevodovka_svorniky_ulozeni", lo.z + 0.001, lo.z, hi.z, lo.z, TRAY_Z - 0.002)
            mark(o, s, f"svorniky leveho ulozeni zkraceny na vrch {TRAY_Z - 0.002:.3f} (byly {hi.z:.3f}, 2.7 cm "
                       "do podlozky a baterie). Leve ulozeni (Motor) se mezi skrin a podlozku nevejde, viz zprava")
    o = bpy.data.objects.get("Prevodovka_spinac_couvani")
    if o:
        lo, hi = bbox(o)
        if hi.z > LIMIT_Z:
            move("Prevodovka_spinac_couvani", (0, 0, LIMIT_Z - hi.z), s,
                 f"spinac couvani snizen o {(hi.z - LIMIT_Z)*100:.1f} cm pod podlozku baterie")


def apply():
    engine_follow()
    brakes()
    steering()
    gearbox_top()
    print("L4_Podvozek hotovo")
