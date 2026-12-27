"""L4: Palivo_Sani, LPG, Vyfuk checked against the photos (2026-12-20). Report: stav/L4_Sani.md.

Runs from Fotky_L4.apply() after L4_Motor (engine lowered by (0, 0, -0.04)). Everything is found by name,
missing parts are skipped. Cover, intake and MAP targets are absolute (from the photos).

Measured with `overeni.py tri` (cameras 19, 28, 30-35; points in kamery/overeni/Sani/body.txt):
- air filter cover: width y -0.285..0.175 (front corners -0.26 / 0.167, rear right top corner (0.13, -0.29, 0.82)),
  front lip x 0.29-0.32 at z 0.70-0.75, notch for the dipstick y -0.195..-0.11 (x 0.28), rear top edge x 0.12;
  top slopes up to the rear (front top edge z ~0.735, rear ~0.83). Raised block at rear left (y 0.08..0.175)
  reaches back over the throttle to x ~-0.05.
- intake behind the cover: Delphi MAP connector (0.09, -0.26, 0.83), throttle clamp screw (-0.01, 0.054, 0.78):
  the manifold top is at the height of the cover's rear edge, about 13 cm higher than in the model.
"""
import os
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

DATE = "2026-12-20"
PH = {14: "IMG_20261220_121224011.jpg", 15: "IMG_20261220_121226224.jpg", 19: "IMG_20261220_121240620.jpg",
      26: "IMG_20261220_121259978.jpg", 28: "IMG_20261220_121319956.jpg", 30: "IMG_20261220_121324518.jpg",
      31: "IMG_20261220_121326783.jpg", 32: "IMG_20261220_121328688.jpg", 33: "IMG_20261220_121331008_HDR.jpg",
      34: "IMG_20261220_121334477_HDR.jpg", 35: "IMG_20261220_121336570_HDR.jpg"}
ENGINE = Vector((0.0, 0.0, -0.04))       # L4_Motor: whole engine lowered (stav/L4_Motor.md)
X_MID = 0.22                             # head centre plane used by Fotky_L4.swap_intake_exhaust()
MIRROR = Matrix(((-1, 0, 0, 2 * X_MID), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))


def src(*keys):
    return "fotka " + ", ".join(f"photos/{PH[k]}" for k in keys) + f" ({DATE}), triangulace overeni.py tri"


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def centre(o):
    lo, hi = bbox(o)
    return (lo + hi) / 2


def mark(o, source, what):
    o["level"] = 4
    o["source"] = source
    o["foto_L4"] = what


def move(o, d, source, what):
    o.matrix_world = Matrix.Translation(Vector(d)) @ o.matrix_world
    mark(o, source, what)


def objs(pattern):
    r = re.compile(pattern)
    return [o for o in bpy.data.objects if r.match(o.name)]


def mat_of(name, fallback):
    o = bpy.data.objects.get(name)
    if o and o.data and getattr(o.data, "materials", None) and len(o.data.materials) and o.data.materials[0]:
        return o.data.materials[0]
    return c.material(fallback)


def col_of(name, default):
    o = bpy.data.objects.get(name)
    return o.users_collection[0] if o else bpy.data.collections[default]


def remove(*names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)


def warp(o, fn):
    """Move every vertex / control point p of o to p + fn(p) (world space)."""
    if not o:
        return
    mw, mi = o.matrix_world, o.matrix_world.inverted()
    if o.type == "MESH":
        for v in o.data.vertices:
            p = mw @ v.co
            v.co = mi @ (p + fn(p))
        o.data.update()
    elif o.type == "CURVE":
        for sp in o.data.splines:
            for q in sp.points:
                p = mw @ Vector(q.co[:3])
                n = mi @ (p + fn(p))
                q.co = (n.x, n.y, n.z, q.co[3])
            for q in sp.bezier_points:
                p = mw @ q.co
                d = fn(p)
                for a in ("co", "handle_left", "handle_right"):
                    setattr(q, a, mi @ (mw @ getattr(q, a) + d))


def near(anchor, delta, r):
    a, d = Vector(anchor), Vector(delta)

    def f(p):
        s = (p - a).length
        k = 1.0 if s <= r else max(0.0, 2.0 - s / r)
        return d * k
    return f


# ------------------------------------------------------------------ air filter cover (= engine cover)
Y0, Y1 = -0.285, 0.175            # right (-Y) and left (+Y) side
XR = 0.115                        # rear edge of the main cover
XF_R, XF_N, XF_L = 0.318, 0.274, 0.296   # front: right part, dipstick notch, left part
NOTCH = (-0.197, -0.112)
Z_LIP, Z_SPLIT = 0.705, 0.725     # bottom of the cover, joint tray/lid
ZT_REAR, ZT_FRONT = 0.830, 0.735  # top surface at XR and at x 0.305 (sloped, see photo 33)
BLOCK = [(-0.045, 0.082), (0.138, 0.082), (0.175, Y1), (-0.045, Y1)]
BLOCK_Z = (0.720, 0.842)


def z_top(x):
    t = (x - XR) / (0.305 - XR)
    return ZT_REAR + (ZT_FRONT - ZT_REAR) * max(0.0, min(1.05, t))


def outline(inset=0.0):
    ch = 0.025
    y0, y1 = Y0 + inset, Y1 - inset
    xr, xa, xn, xb = XR + inset, XF_R - inset, XF_N - inset, XF_L - inset
    n0, n1 = NOTCH[0] - inset, NOTCH[1] + inset
    return [(xr + ch, y0), (xa - ch, y0), (xa, y0 + ch), (xa, n0 - 0.012), (xn, n0 + 0.006), (xn, n1 - 0.006),
            (xb, n1 + 0.012), (xb, y1 - ch), (xb - ch, y1), (xr + ch, y1), (xr, y1 - ch), (xr, y0 + ch)]


def slab(name, pts, z0, ztop, col, mat, bevel=0.0):
    """Extrusion of an XY outline from z0 up to ztop(x) (a number or a function of x)."""
    bm = bmesh.new()
    f = ztop if callable(ztop) else (lambda x: ztop)
    bot = [bm.verts.new((x, y, z0)) for x, y in pts]
    top = [bm.verts.new((x, y, f(x))) for x, y in pts]
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    n = len(pts)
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


def air_filter():
    S = "Palivo_Sani"
    if not bpy.data.objects.get("Vzduchovy_filtr_viko"):
        return
    col = col_of("Vzduchovy_filtr_viko", S)
    m_box = mat_of("Vzduchovy_filtr_viko", S)
    m_el = mat_of("Vzduchovy_filtr_vlozka", S)
    m_bolt = mat_of("Vzduchovy_filtr_sroub_1", S)
    lo = bbox(bpy.data.objects["Vzduchovy_filtr_viko"])
    remove("Vzduchovy_filtr_skrin", "Vzduchovy_filtr_viko", "Vzduchovy_filtr_viko_vystupek", "Vzduchovy_filtr_vlozka",
           "Vzduchovy_filtr_sroub_1")
    s = src(19, 28, 30, 31, 32, 33, 34, 35)
    o = slab("Vzduchovy_filtr_skrin", outline(), Z_LIP, Z_SPLIT, col, m_box, 0.004)
    c.tag(o, S, 4, s, "spodni dil skrine filtru; obrys z triangulace rohu krytu (+-2 cm), deleni skrin/viko neni videt")
    o["foto_L4"] = ("puvodne 270 x 380 mm v z 0.765-0.80; ted 460 mm napric (y -0.285..0.175), predni hrana x 0.27-0.32, "
                    "spodek z 0.705")
    o = slab("Vzduchovy_filtr_viko", outline(), Z_SPLIT, z_top, col, m_box, 0.010)
    c.tag(o, S, 4, s, "viko filtru = velky cerny kryt pres motor; horni plocha sikma, vpredu z 0.735, vzadu u x 0.115 "
          "z 0.83; vpredu vyrez pro merku oleje (y -0.20..-0.11)")
    o["foto_L4"] = ("sirsi o 8 cm a posunute o 5 cm doprava (-Y), predni hrana o 4-8 cm dozadu a o 7-12 cm niz, zadni "
                    "hrana o 3 cm dopredu; vyrez pro merku presunut z y -0.13..-0.01 na -0.20..-0.11 "
                    f"(bylo x {lo[0].x:.3f}-{lo[1].x:.3f}, y {lo[0].y:.3f}-{lo[1].y:.3f}, z {lo[0].z:.3f}-{lo[1].z:.3f})")
    o = slab("Vzduchovy_filtr_viko_vystupek", BLOCK, BLOCK_Z[0], BLOCK_Z[1], col, m_box, 0.008)
    c.tag(o, S, 4, s, "vyvyseny dil vlevo vzadu: vede vzduch z filtru dozadu dolu ke skrtici klapce; sikma predni hrana "
          "na fotkach 31, 34, 35; zadni konec x -0.045 a vyska +-4 cm (vsechny kamery zepredu shora)")
    o["foto_L4"] = "prodlouzeno dozadu z x 0.085 na -0.045 (nad klapku), vrch z 0.842 misto 0.883, sikma predni hrana"
    o = slab("Vzduchovy_filtr_vlozka", outline(0.025), Z_LIP + 0.008, Z_SPLIT + 0.03, col, m_el)
    c.tag(o, S, 1, s, "filtracni vlozka uvnitr; tvar odhad podle obrysu skrine",
          "zanesena vlozka = mene vzduchu, horsi vykon")
    o = c.cylinder("Vzduchovy_filtr_sroub_1", (0.150, -0.300, 0.800), 0.006, 0.014, col, m_bolt, axis="Z", segments=12)
    c.tag(o, S, 4, src(26, 30, 33), "sroub Torx krytu vpravo vzadu, poloha z triangulace (L4_Motor: 0.15, -0.31, 0.79-0.81)")
    o["foto_L4"] = "z (0.097, -0.166, 0.806) do (0.150, -0.300, 0.800) podle noveho rohu krytu"
    for n, xy in (("Vzduchovy_filtr_uchyt_1", (0.16, -0.10)), ("Vzduchovy_filtr_uchyt_2", (0.26, -0.10))):
        u = bpy.data.objects.get(n)
        if u:
            a, b = bbox(u)
            ctr = (a + b) / 2
            move(u, (xy[0] - ctr.x, xy[1] - ctr.y, Z_LIP - b.z), s, "uchyt pod novym dnem skrine (neni videt, odhad)")
    for n in ("Vzduchovy_filtr_hrdlo_odvetrani_oleje", "Vzduchovy_filtr_hrdlo_prevodovky"):
        u = bpy.data.objects.get(n)
        if u:
            a, b = bbox(u)
            move(u, (0, 0, Z_LIP - b.z + 0.01), s, "hrdlo pod dnem skrine posunuto s dnem dolu (neni videt)")


# ------------------------------------------------------------------ snorkel
def snorkel():
    S = "Palivo_Sani"
    old = bpy.data.objects.get("Sani_snorchl")
    if not old:
        return
    col = old.users_collection[0]
    m = mat_of("Sani_snorchl", S)
    remove("Sani_snorchl")
    o = c.tube("Sani_snorchl", [(0.676, -0.11, 0.716), (0.56, -0.16, 0.63), (0.44, -0.165, 0.645), (0.395, -0.12, 0.70),
                                (0.382, -0.05, 0.712), (0.372, 0.01, 0.712), (0.33, 0.04, 0.705)], 0.042, col, m)
    c.tag(o, S, 4, src(15, 31, 33),
          "vroubkovana hadice (obalena textilii) vodorovne pred krytem: z kolena vpravo (-Y) doleva do hrdla pod levou "
          "casti krytu u y 0.04; triangulace hadice (0.37-0.39, -0.11..0.04, vrch z 0.76); usek od kolena k nasavani odhad",
          "trhlina nebo spadla hadice = nasavani neměřeného vzduchu, snih a voda do filtru")
    o["foto_L4"] = ("puvodne hadice r 32 mm do predni steny krytu u y 0.055 z 0.78; ted r 42 mm, vede pred krytem v z ~0.71 "
                    "a vstupuje zespodu do hrdla pod levou casti krytu")
    neck = bpy.data.objects.get("Vzduchovy_filtr_hrdlo_snorchlu")
    if neck:
        move(neck, Vector((0.305, 0.04, 0.70)) - centre(neck), src(31, 33),
             "hrdlo pro snorchl pod levou casti krytu (fotka 31: cerny nastavec), bylo v predni stene u z 0.785")


# ------------------------------------------------------------------ intake: raised to the cover's rear edge
UP_RE = (r"^(Sani_plenum|Sani_tesneni_klapky|Sani_jazyk_viko|Sani_sroub_viko_|Skrtici_klapka|Konektor_skrtici_klapky|"
         r"RM_Sroub_skrtici_klapky_|Vzduchovy_filtr_spona_klapky|Snimac_teploty_vzduchu|Konektor_teploty_vzduchu|"
         r"Ventil_odvetrani_absorberu|LPG_rampa|LPG_vstrikovac_|LPG_konektor_vstrikovace_|LPG_svazek_vstrikovace_benzin)")
MAP_RE = r"^(Snimac_tlaku_sani|Konektor_MAP|RM_Sroub_MAP)"
ENG_RE = r"^(Sani_priruba_hlava|Sani_tesneni$|Sani_sroub_hlava_|Vstrikovac_\d)"


def intake():
    pl = bpy.data.objects.get("Sani_plenum")
    if not pl:
        return Vector((0, 0, 0))
    lo, hi = bbox(pl)
    D = Vector((0.035 - (lo.x + hi.x) / 2, ((-0.26 - lo.y) + (0.007 - hi.y)) / 2, 0.79 - hi.z))
    s = src(14, 26, 30, 31, 33, 34, 35)
    why = (f"sani posunuto o ({D.x * 100:+.1f}, {D.y * 100:+.1f}, {D.z * 100:+.1f}) cm: na fotkach je horni plocha "
           "sacího potrubi hned za zadni hranou krytu filtru; spona klapky (-0.01, 0.054, 0.78) a konektor MAP "
           "(0.09, -0.26, 0.83) triangulace z 5-6 fotek; vyska +-3 cm")
    for o in objs(UP_RE):
        move(o, D, s, why)
    # the manifold reaches further right (-Y) than the model's plenum: MAP end at y ~-0.29 (photos 31, 34)
    lo, hi = bbox(pl)
    k = (hi.y + 0.29) / (hi.y - lo.y)
    warp(pl, lambda p: Vector((0.0, (hi.y - (hi.y - p.y) * k) - p.y, 0.0)))
    pl["foto_L4"] = why + f"; natazeno v Y o {(k - 1) * (hi.y - lo.y) * 100:.1f} cm k pravemu konci (y -0.29)"
    sen = bpy.data.objects.get("Snimac_tlaku_sani")
    if sen:
        a, b = bbox(sen)
        dm = Vector((0.065 - (a.x + b.x) / 2, -0.262 - (a.y + b.y) / 2, 0.810 - b.z))
        for o in objs(MAP_RE):
            move(o, dm, s, f"snimac MAP na pravem (-Y) konci potrubi, posun ({dm.x:+.3f}, {dm.y:+.3f}, {dm.z:+.3f}) m; "
                 "konektor Delphi na fotkach 14, 26, 30, 31, 33-35 v (0.09, -0.26, 0.83) +-3 cm")
    for o in objs(ENG_RE):
        move(o, ENGINE, "L4_Motor: motor o 4 cm niz (stav/L4_Motor.md)", "posunuto s hlavou motoru o -4 cm v Z")

    def blend(p):
        w = max(0.0, min(1.0, (0.095 - p.x) / 0.085))
        return D * w + ENGINE * (1 - w)
    for i in range(1, 5):
        r = bpy.data.objects.get(f"Sani_rameno_{i}")
        if r:
            warp(r, blend)
            mark(r, s, "konec u hlavy s motorem (-4 cm), konec u potrubi se zvednutym potrubim; tvar odhad")
    v = bpy.data.objects.get("Hadice_purge_sani")
    if v:
        warp(v, near(centre(v), D, 0.03))
        mark(v, s, "hadicka k ventilu odvetrani absorberu posunuta se sanim")
    th = bpy.data.objects.get("Skrtici_klapka")
    if th:
        a, b = bbox(th)
        inlet = Vector(((a.x + b.x) / 2, b.y, (a.z + b.z) / 2))
        S = "Palivo_Sani"
        col = col_of("Vzduchovy_filtr_vystup", S)
        m = mat_of("Vzduchovy_filtr_vystup", S)
        remove("Vzduchovy_filtr_vystup")
        o = c.tube("Vzduchovy_filtr_vystup", [(0.0, 0.135, BLOCK_Z[0] + 0.03), (inlet.x, inlet.y + 0.035, inlet.z + 0.01),
                                              tuple(inlet)], 0.028, col, m)
        c.tag(o, S, 2, s, "kratke hrdlo z vyvyseneho dilu krytu do skrtici klapky (spona na fotkach 14, 26, 31); tvar odhad")
        o["foto_L4"] = "misto 20 cm dlouhe trubky dolu ke klapce je kratke hrdlo, klapka je ted tesne pod vyvysenym dilem"
    return D


# ------------------------------------------------------------------ LPG at the intake
def lpg(D):
    s = src(14, 26, 31, 34)
    inj = {i: centre(bpy.data.objects[f"Vstrikovac_{i}"]).y for i in range(1, 5)
           if bpy.data.objects.get(f"Vstrikovac_{i}")}
    for i in range(1, 5):
        t = bpy.data.objects.get(f"LPG_tryska_{i}")
        if not t or i not in inj:
            continue
        ctr = centre(t)
        move(t, Vector((0.070, inj[i], 0.755)) - ctr, s,
             f"tryska LPG byla po prohozeni sani vpredu (x {ctr.x:.2f}, z {ctr.z:.2f}); ted v horni strane sacího ramena "
             f"{i} za krytem, kde do potrubi vchazeji ctyri tenke hadicky (fotky 14, 26)")
    for i in range(1, 5):
        h, t, v = (bpy.data.objects.get(n) for n in (f"LPG_hadicka_{i}", f"LPG_tryska_{i}", f"LPG_vstrikovac_{i}"))
        if not (h and t and v):
            continue
        a, b = bbox(v)
        ta, tb = bbox(t)
        p0 = Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, a.z))
        p1 = Vector(((ta.x + tb.x) / 2, (ta.y + tb.y) / 2, tb.z))
        top = max(p0.z, p1.z) + 0.05
        r = h.data.bevel_depth or 0.004
        m = h.data.materials[0] if h.data.materials else None
        col = h.users_collection[0]
        remove(h.name)
        n = c.tube(f"LPG_hadicka_{i}", [tuple(p0), (p0.x, p0.y, top - 0.01), ((p0.x + p1.x) / 2, p1.y, top),
                                        (p1.x, p1.y, top - 0.01), tuple(p1)], r, col, m)
        c.tag(n, "LPG", 4, s, "tenka hadicka LPG obloukem shora do sacího ramena (fotky 14, 26); delka a tvar odhad",
              "prasknuta nebo zmekla hadicka = unik plynu, zapach LPG, nerovnomerny chod na plyn")
        n["foto_L4"] = "nova trasa od vstrikovace LPG ke trysce v sacím rameni"
    rail = bpy.data.objects.get("LPG_rampa_vstrikovacu")
    if not rail:
        return
    ra, rb = bbox(rail)
    sen = bpy.data.objects.get("LPG_snimac_tlaku")
    if sen:
        d = Vector(((ra.x + rb.x) / 2, ra.y - 0.02, (ra.z + rb.z) / 2)) - centre(sen)
        for n in ("LPG_snimac_tlaku", "LPG_konektor_snimace_tlaku"):
            o = bpy.data.objects.get(n)
            if o:
                move(o, d, "odvozeno z prohozeni sani (Fotky_L4) a rampy LPG; na fotkach neni videt",
                     "snimac tlaku LPG presunut z predku (x 0.52, stara poloha sani) na pravy konec rampy LPG; odhad")
    h = bpy.data.objects.get("LPG_hadice_filtr_rampa")
    f = bpy.data.objects.get("LPG_filtr")
    if h and f:
        fa, fb = bbox(f)
        p0 = Vector((fb.x, (fa.y + fb.y) / 2, (fa.z + fb.z) / 2))
        p1 = Vector(((ra.x + rb.x) / 2, ra.y - 0.04, (ra.z + rb.z) / 2))
        r = h.data.bevel_depth or 0.006
        m = h.data.materials[0] if h.data.materials else None
        col = h.users_collection[0]
        remove(h.name)
        n = c.tube("LPG_hadice_filtr_rampa", [tuple(p0), (p0.x + 0.02, p0.y - 0.04, p0.z), (0.20, -0.37, 0.66),
                                              (0.05, -0.33, 0.70), (p1.x, p1.y - 0.03, p1.z), tuple(p1)], r, col, m)
        c.tag(n, "LPG", 1, "odvozeno z prohozeni sani (Fotky_L4); na fotkach neni videt",
              "hadice plynne faze z filtru k rampe vstrikovacu LPG vzadu; trasa vpravo kolem krytu odhad",
              "prasknuta hadice = unik plynu, zapach LPG")
        n["foto_L4"] = "konec vedl ke stare poloze sani vpredu; ted k rampe vzadu"


# ------------------------------------------------------------------ petrol fuel rail (left at the front by the swap)
def fuel_rail():
    lst = bpy.data.objects.get("Palivova_lista")
    if not lst or centre(lst).x < X_MID:
        return
    names = [o.name for o in objs(r"^Palivova_lista")]
    pr = bpy.data.objects.get("Palivova_lista_pripojka")
    old = centre(pr) if pr else None
    T = Matrix.Translation(ENGINE) @ MIRROR
    for n in names:
        o = bpy.data.objects[n]
        o.matrix_world = T @ o.matrix_world
        mark(o, "odvozeno z prohozeni sani (Fotky_L4.swap_intake_exhaust) a posunu motoru (L4_Motor)",
             "palivova lista zrcadlena se sanim dozadu nad vstrikovace (zustala vpredu, prohozeni ji minulo) "
             "a posunuta s motorem o -4 cm; je pod krytem, na fotkach neni videt")
    if old is not None:
        d = centre(pr) - old
        v = bpy.data.objects.get("Palivove_vedeni")
        if v:
            warp(v, near(old, d, 0.04))
            v["foto_L4"] = "konec u listy pretazen na novou polohu pripojky listy; trasa jinak beze zmeny"


# ------------------------------------------------------------------ exhaust side bolted to the engine
EXH_RE = (r"^(Vyfukove_svody|Vyfuk_matice_svodu|Tepelny_stit_svodu|Katalyzator|Priruba_katalyzatoru|"
          r"Vyfuk_tesnici_krouzek_katalyzatoru|Vyfuk_navarek_lambda_horni|Lambda_horni|Konektor_lambda_horni|"
          r"RM_Drzak_konektoru_lambda_horni)")


def exhaust():
    lam = bpy.data.objects.get("Lambda_horni")
    lam_old = centre(lam) if lam else None
    for o in objs(EXH_RE):
        move(o, ENGINE, "L4_Motor: motor o 4 cm niz (stav/L4_Motor.md)",
             "posunuto s motorem o -4 cm v Z; na fotkach shora neni videt (pod krytem a za snorchlem)")
    p = bpy.data.objects.get("Vyfuk_svodove_potrubi")
    if p:
        warp(p, lambda q: ENGINE * max(0.0, min(1.0, (q.z - 0.22) / 0.12)))
        p["foto_L4"] = "konec u katalyzatoru posunut s motorem o -4 cm, konec u pruzne spojky zustal"
    k = bpy.data.objects.get("Kabel_lambda_horni")
    if k and lam_old is not None:
        warp(k, near(lam_old, ENGINE, 0.05))
        k["foto_L4"] = "konec u sondy posunut se sondou o -4 cm"


def tailpipe():
    """Photos 05 and 07 (rear corners, cameras in kamery/pozy_extra.json) show no tailpipe below the rear bumper,
    the model's ended 2.7 cm in front of the bumper's rear face and hung below it. Now it ends just behind the
    silencer (moved 5 cm forward), where the bumper hides it from both cameras."""
    o = bpy.data.objects.get("Koncovka")
    if not o:
        return
    s = (f"fotka photos/IMG_20261220_121122065.jpg, photos/IMG_20261220_121108573_HDR.jpg ({DATE}), "
         "kamery 05 a 07 (kamery/pozy_extra.json)")
    # silencer 5 cm forward: its rear lower edge (z 0.21) was just inside the view under the bumper in photo 07
    dx = 0.05
    for n in ("Koncovy_tlumic", "Zaveseni_4", "Zaveseni_5"):
        t = bpy.data.objects.get(n)
        if t:
            move(t, (dx, 0, 0), s, "tlumic posunut o 5 cm dopredu: na fotce 07 pod naraznikem neni videt, "
                 "v modelu jeho zadni spodni hrana vykukovala; poloha jinak odhad L1")
    zt = bpy.data.objects.get("Vyfuk_zadni_trubka")
    if zt:
        warp(zt, lambda q: Vector((dx, 0, 0)) * max(0.0, min(1.0, (-2.95 - q.x) / 0.12)))
        zt["foto_L4"] = "zadni konec pretazen s tlumicem o 5 cm dopredu"
    lo, hi = bbox(o)
    x_end = -3.51 + dx + 0.005
    move(o, (x_end - lo.x, 0.0, 0.0), s,
         f"koncovka zkracena o {(x_end - lo.x) * 100:.0f} cm dopredu: na fotkach 05 a 07 pod zadnim naraznikem "
         "neni videt, konec je ted schovany v zadni casti tlumice za naraznikem; tvar a smer konce neznamy")


def apply():
    tailpipe()
    air_filter()
    snorkel()
    D = intake()
    lpg(D)
    fuel_rail()
    exhaust()
    bpy.context.view_layer.update()
    print("L4_SANI hotovo")
