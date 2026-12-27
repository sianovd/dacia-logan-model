"""L4 Motor, Chlazeni, Zapalovani: kontrola proti fotkam auta (2026-12-20).

Spousti Fotky_L4.apply() po ostatnich upravach. Hleda objekty podle jmena, chybejici preskoci.
Vysledky a duvody: stav/L4_Motor.md. Body z fotek: `python scripts/overeni.py tri ...` (kamery 19, 28, 30-35).

1. Cela skupina motoru (kolekce Motor, na motoru pripevnene dily Chlazeni, cela Zapalovani) o 4 cm niz.
   Vicko oleje, rukojet merky, okraj krytu filtru a srouby praveho uchyceni motoru jsou na fotkach 3-5,5 cm niz
   nez v modelu. Ve smeru X a Y se dily neshoduji (uchyceni sedi, vicko a merka ne), proto jen Z.
2. Vicko plniciho hrdla oleje (s hrdlem) a rukojet merky na triangulovane polohy.
3. Expanzni nadrzka na triangulovanou polohu vicka (puvodni posun v Fotky_L4 byl odhad).
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DATE = "2026-12-20"
PH = {
    19: "IMG_20261220_121240620.jpg", 28: "IMG_20261220_121319956.jpg", 30: "IMG_20261220_121324518.jpg",
    31: "IMG_20261220_121326783.jpg", 33: "IMG_20261220_121331008_HDR.jpg", 34: "IMG_20261220_121334477_HDR.jpg",
    35: "IMG_20261220_121336570_HDR.jpg",
}

ENGINE_DZ = -0.04   # whole engine group, metres

# points triangulated from the photos (python scripts/overeni.py tri ...), ray error <= 1 cm
OIL_CAP_TOP = (0.280, -0.332, 0.741)     # fotky 19, 28, 30, 31, 33, 34, 35
DIP_HANDLE_TOP = (0.293, -0.150, 0.700)  # fotky 28, 30, 31, 33, 34, 35
COOL_CAP_TOP = (0.105, -0.629, 0.846)    # fotky 19, 30, 33, 34

# Chlazeni parts bolted to the engine (move with it); radiator, fan, tank and A/C stay on the body
CHL_ON_ENGINE = (
    "Vodni_komora_termostat", "Termostat", "Tesneni_vodni_komory", "Sroub_vodni_komory_1", "Sroub_vodni_komory_2",
    "Sroub_vodni_komory_3", "Odvzdusnovaci_sroub_1", "Vodni_cerpadlo", "Remenice_vodniho_cerpadla",
    "Vstupni_trubka_cerpadla", "Vstupni_trubka_hrdlo_expanzni", "Spona_hadice_horni_komora",
    "Spona_hadice_dolni_cerpadlo", "Spona_hadice_expanzni_cerpadlo", "Spona_topeni_privod_motor",
    "Spona_topeni_odvod_motor",
)
# hoses: (name, anchor at the engine end before the move, radius)
HOSE_ENGINE_ENDS = (
    ("Hadice_horni", (0.29, 0.12, 0.60), 0.04),
    ("Hadice_dolni", (0.08, -0.25, 0.42), 0.04),
    ("Hadice_expanzni", (0.09, -0.24, 0.47), 0.04),
    ("Hadice_topeni_privod", (0.18, 0.12, 0.60), 0.04),
    ("Hadice_topeni_odvod", (0.18, 0.11, 0.575), 0.04),
)
# Motor objects tied to the body/subframe at the other end: only the engine end follows
MOTOR_DRAG = (("Tahlo_motoru_zadni", (0.12, 0.077, 0.232), 0.05), ("Srouby_tahla", (0.11, 0.08, 0.232), 0.04))


def src(*ids):
    return "fotka " + ", ".join(f"photos/{PH[i]}" for i in ids) + f" ({DATE})"


SRC_ENGINE = src(19, 28, 30, 31, 33, 34, 35)


def bbox(o):
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def top_centre(o):
    lo, hi = bbox(o)
    return Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z))


def mark(o, source, why):
    o["level"] = 4
    o["source"] = source
    prev = o.get("foto_L4")
    o["foto_L4"] = why if not prev else f"{prev}; L4_Motor: {why}"


def move(names, delta, source, why):
    d = Vector(delta)
    for n in names:
        o = bpy.data.objects.get(n)
        if not o:
            continue
        o.matrix_world = Matrix.Translation(d) @ o.matrix_world
        mark(o, source, why)


def drag(name, anchor, delta, r):
    """Move vertices/points near `anchor` by `delta` (full within r, fading to 0 at 2r)."""
    o = bpy.data.objects.get(name)
    if not o:
        return False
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
    return True


def curve_pts(o):
    mw = o.matrix_world
    return [mw @ Vector(p.co[:3]) for sp in o.data.splines for p in sp.points]


def set_curve_pts(o, pts):
    mi = o.matrix_world.inverted()
    i = 0
    for sp in o.data.splines:
        for p in sp.points:
            q = mi @ Vector(pts[i])
            p.co = (q.x, q.y, q.z, p.co[3])
            i += 1


# ------------------------------------------------------------------ 1. engine group
def engine_group():
    dz = Vector((0, 0, ENGINE_DZ))
    why = ("cely motor o 4 cm niz (Z): vicko oleje, merka, okraj krytu filtru a srouby praveho uchyceni jsou na "
           "fotkach 3-5,5 cm niz; v X/Y se dily neshoduji, proto jen Z")
    drag_names = {n for n, _, _ in MOTOR_DRAG}
    names = set()
    for cn in ("Motor", "Zapalovani"):
        col = bpy.data.collections.get(cn)
        if col:
            names |= {o.name for o in col.all_objects if o.name not in drag_names}
    names |= set(CHL_ON_ENGINE)
    move(sorted(names), dz, SRC_ENGINE, why)
    for n, a, r in MOTOR_DRAG:
        if drag(n, a, dz, r):
            mark(bpy.data.objects[n], SRC_ENGINE, "konec u motoru posunut s motorem o 4 cm niz, konec u podvozku zustal")
    for n, a, r in HOSE_ENGINE_ENDS:
        if drag(n, a, dz, r):
            mark(bpy.data.objects[n], SRC_ENGINE, "konec u motoru posunut s motorem o 4 cm niz")


# ------------------------------------------------------------------ 2. oil cap, dipstick
def oil_cap():
    cap = bpy.data.objects.get("Vicko_plniciho_hrdla_oleje")
    if not cap:
        return
    d = Vector(OIL_CAP_TOP) - top_centre(cap)
    move(["Vicko_plniciho_hrdla_oleje", "Plnici_hrdlo_oleje"], d, src(19, 28, 30, 31, 33, 34, 35),
         "zlute vicko oleje na triangulovanou polohu (7 fotek, chyba paprsku do 1 cm): "
         f"posun ({d.x * 100:+.1f}, {d.y * 100:+.1f}, {d.z * 100:+.1f}) cm po posunu motoru; "
         "sedi v cernem trychtyri u konce rozvodu vedle praveho uchyceni, hrdlo pod nim neni videt")


def dipstick():
    h = bpy.data.objects.get("Merka_oleje_rukojet")
    if not h:
        return
    d = Vector(DIP_HANDLE_TOP) - top_centre(h)
    move(["Merka_oleje_rukojet"], d, src(28, 30, 31, 33, 34, 35),
         "zluta rukojet merky na triangulovanou polohu (6 fotek, chyba paprsku do 1 cm): "
         f"posun ({d.x * 100:+.1f}, {d.y * 100:+.1f}, {d.z * 100:+.1f}) cm po posunu motoru")
    m = bpy.data.objects.get("Merka_oleje")
    if m and m.type == "CURVE":
        p = curve_pts(m)
        if len(p) == 5:
            lo, hi = bbox(h)
            top = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.002))
            # lower two points stay in the block (moved with the engine); upper part bends to the handle
            p[2] = Vector((p[2].x + 0.03, (p[1].y + top.y) / 2, p[2].z - 0.01))
            p[3] = Vector((top.x + 0.015, top.y + 0.01, top.z - 0.045))
            p[4] = top
            set_curve_pts(m, p)
            mark(m, src(28, 30, 31, 33, 34, 35),
                 "horni konec trubky merky k nove rukojeti; spodek v bloku posunut s motorem, trasa mezi nimi odhad")


# ------------------------------------------------------------------ 3. coolant expansion tank
def expansion_tank():
    cap = bpy.data.objects.get("Vicko_expanzni_nadrzky")
    if not cap:
        return
    d = Vector(COOL_CAP_TOP) - top_centre(cap)
    move(["Expanzni_nadrzka", "Vicko_expanzni_nadrzky"], d, src(19, 30, 33, 34),
         "expanzni nadrzka na triangulovanou polohu vicka (4 fotky, chyba paprsku do 1,1 cm): "
         f"posun ({d.x * 100:+.1f}, {d.y * 100:+.1f}, {d.z * 100:+.1f}) cm proti odhadu z Fotky_L4")
    tank = bpy.data.objects.get("Expanzni_nadrzka")
    lo, hi = bbox(tank)
    # tank ends of the two hoses: the one at the bottom (to the pump) follows the tank;
    # the bleed hose from the radiator ended 15 cm away since the earlier tank move: pull its end to the tank top
    h = bpy.data.objects.get("Hadice_expanzni")
    if h and h.type == "CURVE":
        p = curve_pts(h)
        end = min((p[0], p[-1]), key=lambda q: (q - (lo + hi) / 2).length)
        target = Vector(((lo.x + hi.x) / 2, hi.y - 0.01, lo.z + 0.012))
        drag("Hadice_expanzni", end, target - end, 0.03)
        mark(h, src(19, 30, 33, 34), "konec u nadrzky pritazen k nadrzce; konec u cerpadla posunut s motorem")
    b = bpy.data.objects.get("Hadice_odvzdusneni")
    if b and b.type == "CURVE":
        p = curve_pts(b)
        end = min((p[0], p[-1]), key=lambda q: (q - (lo + hi) / 2).length)
        target = Vector((hi.x - 0.01, (lo.y + hi.y) / 2, hi.z - 0.04))
        if (end - target).length > 0.02:
            drag("Hadice_odvzdusneni", end, target - end, 0.04)
            mark(b, src(19, 30, 33, 34), "konec u nadrzky pritazen k nadrzce (po presunu nadrzky visel 15 cm od ni); trasa odhad")


LEFT_MOUNT_Z = (0.467, 0.500)   # rubber block: on the gearbox top (0.465 after the move) ...
LEFT_NUTS_Z = (0.500, 0.508)    # ... nuts on the studs (L4_Podvozek cuts them to 0.509); tray bottom 0.511


def remap_z(name, z0, z1):
    """Squash the object's vertices linearly in Z into [z0, z1] (X/Y unchanged)."""
    o = bpy.data.objects.get(name)
    if not o or o.type != "MESH":
        return None
    lo, hi = bbox(o)
    mw, mi = o.matrix_world, o.matrix_world.inverted()
    for v in o.data.vertices:
        p = mw @ v.co
        p.z = z0 + (p.z - lo.z) / max(hi.z - lo.z, 1e-6) * (z1 - z0)
        v.co = mi @ p
    o.data.update()
    return hi.z


def left_mount():
    """Left (gearbox) mount lies under the battery tray on the real car (battery out to reach it, renaultbook)."""
    s = ("podlozka baterie z 0.511 (Baterie_L4, pevny bod); https://www.renaultbook.ru/en/Logan/2/transmission/gearbox/"
         "snyatie-korobki-peredach-v-sbore (leve ulozeni pod baterii) (" + DATE + ")")
    for n, (z0, z1) in (("Ulozeni_prevodovky_leve", LEFT_MOUNT_Z), ("Srouby_ulozeni_leve", LEFT_NUTS_Z)):
        old = remap_z(n, z0, z1)
        if old is not None:
            mark(bpy.data.objects[n], s,
                 f"stlaceno do z {z0:.3f}-{z1:.3f} mezi vrch prevodovky a podlozku baterie (vrch byl {old:.3f}, "
                 "4-5 cm v baterii); X/Y beze zmeny, na svornicich prevodovky a u podelniku")


def apply():
    engine_group()
    left_mount()
    oil_cap()
    dipstick()
    expansion_tank()
    bpy.context.view_layer.update()
