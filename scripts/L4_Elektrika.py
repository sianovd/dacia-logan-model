"""L4 Elektrika: engine-bay electrics checked against the photos (2026-12-20).

Runs from Fotky_L4.apply() after battery_cables() and before L4_Motor / L4_Podvozek (alphabetical order).
L4_Motor lowers the engine and L4_Podvozek the gearbox by 4 cm, but neither touches the collections of this area
(Elektrika, Rizeni_motoru), so the engine/gearbox-mounted parts of this area are lowered here.
The battery itself (Baterie*, Svorka_*, Kryt_svorky_plus) is not touched; only its hold-down clamp.
Checks: python scripts/overeni.py render 32|33|35 --module L4_Elektrika,L4_Motor --tag L4_Elektrika
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

DATE = "2026-12-20"
F = {
    "08": "IMG_20261220_121205514_HDR.jpg", "10": "IMG_20261220_121211024_HDR.jpg",
    "11": "IMG_20261220_121213934_HDR.jpg", "12": "IMG_20261220_121217009_HDR.jpg",
    "32": "IMG_20261220_121328688.jpg", "33": "IMG_20261220_121331008_HDR.jpg",
    "35": "IMG_20261220_121336570_HDR.jpg",
}
ENGINE_DZ = -0.04   # same as L4_Motor.ENGINE_DZ
GEARBOX_DZ = -0.045  # L4_Podvozek: gearbox case top now 0.45-0.465, sensor must clear the battery tray (0.511)


def src(*keys):
    return "fotka " + ", ".join(f"photos/{F[k]}" for k in keys) + f" ({DATE})"


def obj(n):
    return bpy.data.objects.get(n)


def bbox(o):
    """World bbox from the actual vertices (bound_box is stale right after editing a mesh in this script)."""
    if o.type == "MESH" and len(o.data.vertices):
        ws = [o.matrix_world @ v.co for v in o.data.vertices]
    else:
        bpy.context.view_layer.update()
        ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(w[i] for w in ws) for i in range(3)]), Vector([max(w[i] for w in ws) for i in range(3)])


def mark(o, source, why, append=False):
    o["level"] = 4
    o["source"] = source
    o["foto_L4"] = (o.get("foto_L4", "") + "; " if append and o.get("foto_L4") else "") + why


def warp(o, fn):
    """Apply fn(world point) -> world point to every vertex / curve point of o."""
    mw, mi = o.matrix_world, o.matrix_world.inverted()
    if o.type == "MESH":
        for v in o.data.vertices:
            v.co = mi @ fn(mw @ v.co)
        o.data.update()
    elif o.type == "CURVE":
        for sp in o.data.splines:
            for q in sp.points:
                p = mi @ fn(mw @ Vector(q.co[:3]))
                q.co = (p.x, p.y, p.z, q.co[3])
            for q in sp.bezier_points:
                for a in ("co", "handle_left", "handle_right"):
                    setattr(q, a, mi @ fn(mw @ getattr(q, a)))


def move(names, d, source, why):
    for n in names:
        o = obj(n)
        if o:
            o.matrix_world = Matrix.Translation(Vector(d)) @ o.matrix_world
            mark(o, source, why, append=True)


def curve_pts(o):
    mw = o.matrix_world
    out = []
    for sp in o.data.splines:
        out += [mw @ Vector(q.co[:3]) for q in sp.points] + [mw @ q.co for q in sp.bezier_points]
    return out


def rebuild(name, pts, source, why):
    """Replace a cable by a tube through pts, keeping radius, material, collection and properties."""
    o = obj(name)
    if not o or o.type != "CURVE":
        return None
    r = o.data.bevel_depth or 0.006
    m = o.data.materials[0] if o.data.materials else None
    col = o.users_collection[0]
    props = {k: o[k] for k in o.keys() if k in ("system", "level", "source", "note", "poruchy", "foto_L4")}
    bpy.data.objects.remove(o, do_unlink=True)
    n = c.tube(name, [tuple(p) for p in pts], r, col, m)
    for k, v in props.items():
        n[k] = v
    mark(n, source, why)
    return n


# ------------------------------------------------------------------ 1. engine and gearbox move down
# throttle, MAP, air temp and upper lambda are placed by L4_Sani; their harness ends follow in Fotky_L4
ENGINE_WHOLE = (
    "Starter", "Starter_solenoid", "Starter_svorka_plus", "Starter_svorka_buzeni", "Starter_sroub_1", "Starter_sroub_2",
    "Starter_sroub_3", "Alternator", "Alternator_remenice", "Alternator_svorka_B", "Alternator_konektor",
    "Alternator_sroub_1", "Alternator_sroub_2", "Kabel_alternatoru", "Kostrici_pasek_motor_oko", "Snimac_PMH", "RM_Sroub_snimace_PMH_1", "RM_Sroub_snimace_PMH_2", "Kabel_snimace_PMH",
    "Konektor_snimace_PMH", "RM_Drzak_svazku_PMH", "Snimac_teploty_kapaliny",
    "Konektor_teploty_kapaliny", "Snimac_klepani", "Konektor_klepani", "Svazek_k_klepani", "Snimac_tlaku_oleje",
    "Konektor_tlaku_oleje", "Svazek_k_tlaku_oleje",
    "RM_Spona_kabelu_lambda_horni", "Konektor_lambda_dolni", "RM_Drzak_konektoru_lambda_dolni", "Svazek_k_lambda_dolni",
    "Konektor_vstrikovace_1", "Konektor_vstrikovace_2", "Konektor_vstrikovace_3", "Konektor_vstrikovace_4",
    "Svazek_vstrikovace", "RM_Vetev_vstrikovace_1", "RM_Vetev_vstrikovace_2", "RM_Vetev_vstrikovace_3",
    "RM_Vetev_vstrikovace_4", "Svazek_k_civce", "RM_Spona_svazku_4", "RM_Spona_svazku_5",
)
# harness / cables with one end on the engine and the other on the body: weight by distance from the engine (|y|)
ENGINE_PARTIAL = ("Svazek_motoru_zadni", "Svazek_k_teplote_kapaliny", "Svazek_k_snimaci_PMH", "Kostrici_pasek_motor",
                  "RM_Kostrici_vodic_MAR")
SRC_MOTOR = "posun motoru z L4_Motor (fotky 19, 28, 30-35, " + DATE + ")"


def w_engine(p):
    a = abs(p.y)
    return 1.0 if a <= 0.20 else max(0.0, 1.0 - (a - 0.20) / 0.08)


def engine_down():
    move(ENGINE_WHOLE, (0, 0, ENGINE_DZ), SRC_MOTOR, "s motorem o 4 cm niz (L4_Motor)")
    for n in ENGINE_PARTIAL:
        o = obj(n)
        if o:
            warp(o, lambda p: p + Vector((0, 0, ENGINE_DZ * w_engine(p))))
            mark(o, SRC_MOTOR, "konec na motoru o 4 cm niz (L4_Motor), konec na karoserii zustava", append=True)
    o = obj("Kabel_lambda_dolni")    # connector end on the engine bracket, probe end on the exhaust stays
    if o:
        warp(o, lambda p: p + Vector((0, 0, ENGINE_DZ * min(1.0, max(0.0, (p.z - 0.45) / 0.08)))))
        mark(o, SRC_MOTOR, "konec u konektoru na motoru o 4 cm niz (L4_Motor)", append=True)
    # gearbox speed sensor (L4_Podvozek lowered the gearbox): below the battery tray now
    move(("Snimac_rychlosti", "Konektor_rychlosti"), (0, 0, GEARBOX_DZ), "posun prevodovky z L4_Podvozek (" + DATE + ")",
         "s prevodovkou o 4.5 cm niz, pod drzak baterie (L4_Podvozek)")
    k = obj("Konektor_rychlosti")
    if k and obj("Svazek_k_rychlosti"):
        lo, hi = bbox(k)
        kc = (lo + hi) / 2
        rebuild("Svazek_k_rychlosti", [(0.079, 0.42, 0.63), (0.085, 0.41, 0.55), (0.100, kc.y, 0.505),
                                       (kc.x - 0.02, kc.y, 0.505), (kc.x, kc.y, hi.z)],
                "posun prevodovky z L4_Podvozek (" + DATE + ")",
                "svazek ke snimaci rychlosti pod drzakem baterie (snimac o 4.5 cm niz); predtim nekoncil u konektoru")


# ------------------------------------------------------------------ 2. engine-bay fuse box (UPC)
# Lid fitted to its four corners in photos 32, 33, 35 (rectangle + incline, rms 30 px = camera error):
# lid about 11 x 10 cm (real lid incl. rim ~13.5 x 12.5 cm), sloping ~31 deg down to the front, top 0.84 at the rear
# edge (in front of the strut-tower dome) and 0.76 at the front edge; outboard of the battery's rear half.
# The minus cable passes under its front edge (photos 32, 33, 08) -> bottom at about 0.70.
FB_NEW = ((0.100, 0.525, 0.700), (0.235, 0.650, 0.800))
FB_SLOPE = 0.613            # dz/dx of the lid (front lower)
FB_SRC = src("32", "33", "35", "12", "10")


def fuse_box():
    box = [o for o in bpy.data.objects if o.name.startswith(("Pojistkova_skrin_motor", "Pojistka_"))]
    body = obj("Pojistkova_skrin_motor")
    if not box or not body:
        return
    # relay / fuse sockets left at the old place in front of the battery when the box was moved in Fotky_L4.measured()
    ref, sock = obj("Pojistka_Ef11"), obj("Patice_pojistky_Ef11")
    blo, bhi = bbox(body)
    stray = [o for o in bpy.data.objects if o.name.startswith(("Patice_rele_", "Patice_pojistky_", "Rele_hlavni",
                                                                 "Rele_cerpadla"))]
    if ref and sock:
        d = sum(bbox(ref), Vector()) / 2 - sum(bbox(sock), Vector()) / 2
        d.z = 0.0
        for o in stray:
            lo, hi = bbox(o)
            ctr = (lo + hi) / 2
            if not (blo.x < ctr.x < bhi.x and blo.y < ctr.y < bhi.y):
                o.matrix_world = Matrix.Translation(d) @ o.matrix_world
    box += stray
    shells = [o for o in box if o.name.startswith("Pojistkova")]
    lo = Vector([min(bbox(o)[0][i] for o in shells) for i in range(3)])
    hi = Vector([max(bbox(o)[1][i] for o in shells) for i in range(3)])
    nlo, nhi = Vector(FB_NEW[0]), Vector(FB_NEW[1])
    xc = (nlo.x + nhi.x) / 2

    def fn(p):
        t = [(p[i] - lo[i]) / (hi[i] - lo[i]) for i in range(3)]
        q = Vector([nlo[i] + t[i] * (nhi[i] - nlo[i]) for i in range(3)])
        q.z += -FB_SLOPE * (q.x - xc) * max(0.0, t[2])
        return q
    for o in box:
        warp(o, fn)
        mark(o, FB_SRC, "pojistkova skrin motoru: vyssi a uzsi, viko sikmo dopredu dolu (zadni hrana 0.84, predni "
                        "0.76); stred z (0.12, 0.60, 0.65) na (0.17, 0.59, 0.76), puvodne 13.6 x 16.6 x 14.5 cm, "
                        "ted 13.5 x 12.5 x 6-14 cm; patice a rele presunuty z mista pred baterii do skrine")


# ------------------------------------------------------------------ 3. ECU connectors
ECU_SRC = src("11", "10", "32", "33")


def ecu():
    e = obj("ECU")
    if e:
        e["foto_L4"] = (e.get("foto_L4", "") + "; L4 Elektrika: obrys sedi na fotkach 32, 33, 35 do ~2 cm")
    # photos 10, 11, 32: the black connectors (purple locks) plug into the ECU's outboard side at its front end,
    # between the ECU and the fuse box; nothing on top (a rusty bracket is there).
    for n, z0, z1 in (("Konektor_ECU_A", 0.700, 0.770), ("Konektor_ECU_B", 0.620, 0.690)):
        o = obj(n)
        if not o:
            continue
        lo, hi = bbox(o)
        tlo, thi = Vector((0.000, 0.462, z0)), Vector((0.040, 0.512, z1))

        def fn(p, lo=lo, hi=hi, tlo=tlo, thi=thi):   # plug turned 90 deg: old length (x) -> height (z)
            t = [(p[i] - lo[i]) / (hi[i] - lo[i]) for i in range(3)]
            return Vector((tlo.x + t[2] * (thi.x - tlo.x), tlo.y + t[1] * (thi.y - tlo.y), tlo.z + t[0] * (thi.z - tlo.z)))
        warp(o, fn)
        mark(o, ECU_SRC, "konektor ECU presunut z horni strany na vnejsi bok u predniho konce ECU "
                         f"(z {lo.z:.2f} na {z0:.2f}, y +6 cm); zasouva se vodorovne")


# ------------------------------------------------------------------ 4. battery cables
def center(n, fallback):
    o = obj(n)
    return (sum(bbox(o), Vector()) / 2) if o else Vector(fallback)


def cables():
    plus = center("Svorka_plus", (0.146, 0.282, 0.699))
    minus = center("Svorka_minus", (0.146, 0.482, 0.699))
    st = center("Starter_svorka_plus", (0.385, 0.026, 0.352))
    sb = center("Starter_svorka_buzeni", (0.356, 0.026, 0.352))
    fb_in = Vector((0.115, 0.545, 0.705))     # bottom of the fuse box, rear inboard corner
    s_minus = src("08", "32", "33", "35")
    # minus: leaves the clamp outboard (+Y), passes under the front edge of the fuse box, then forward/down along
    # the fender (photos 08, 32, 33, 35); far end (body ground point at the front) kept
    o = obj("Kabel_baterie_minus")
    if o:
        pts = curve_pts(o)
        far = max((pts[0], pts[-1]), key=lambda q: (q - minus).length)
        rebuild("Kabel_baterie_minus", [minus, (minus.x + 0.01, minus.y + 0.05, minus.z - 0.012),
                                        (minus.x + 0.06, 0.585, minus.z - 0.03), (0.30, 0.60, 0.60), far], s_minus,
                "minus vede od svorky ven k blatniku pod predni hranou pojistkove skrine (ne za baterii); "
                "vzdaleny konec beze zmeny")
    o = obj("Kostrici_pasek_prevodovka")
    if o:
        pts = curve_pts(o)
        far = max((pts[0], pts[-1]), key=lambda q: (q - minus).length) + Vector((0, 0, -0.04))  # gearbox -4 cm
        rebuild("Kostrici_pasek_prevodovka", [minus, (minus.x + 0.01, minus.y + 0.045, minus.z - 0.01),
                                              (minus.x + 0.02, 0.566, 0.60), (far.x - 0.02, 0.566, far.z + 0.04),
                                              far], s_minus,
                "druhy kabel od minus svorky jde take ven a pak dolu mezi baterii (a drzakem) a blatnikem k "
                "prevodovce, konec o 4 cm niz s prevodovkou (spodni cast neni na fotkach videt)")
    # plus to the fuse box: behind the battery, below its top (photos 32, 35 show no red cable on top)
    rebuild("Kabel_plus_pojistkova_skrin", [plus, (plus.x - 0.04, plus.y, plus.z - 0.03), (0.095, 0.40, 0.66),
                                            (0.100, 0.50, 0.67), fb_in], src("08", "32", "35"),
            "plus k pojistkove skrini za baterii pod urovni vika do spodku skrine (na fotkach shora neni videt, "
            "trasa odhad)")
    # starter cable: hung in the air at the old battery place (0.45, 0.45, 0.71); now from the plus terminal
    rebuild("Kabel_starteru", [plus, (plus.x - 0.015, plus.y - 0.035, plus.z - 0.04), (0.20, 0.222, 0.58),
                               (0.33, 0.16, 0.48), (st.x + 0.005, st.y + 0.035, st.z + 0.02), st], src("32", "08"),
            "kabel starteru vede od plus svorky (pod cervenou krytkou) podel vnitrni strany baterie dolu ke "
            "starteru; predtim koncil ve vzduchu na stare poloze baterie (0.45, 0.45, 0.71)")
    rebuild("Kabel_buzeni_starteru", [sb, (sb.x + 0.01, sb.y + 0.03, sb.z + 0.03), (0.33, 0.17, 0.50),
                                      (0.20, 0.228, 0.585), (0.13, 0.232, 0.64), (0.090, 0.33, 0.655),
                                      (0.095, 0.50, 0.67), (0.125, 0.535, 0.702)], src("32"),
            "buzeni starteru vede z rele startu v pojistkove skrini (Renault UPC) podel kabelu starteru; predtim "
            "koncilo ve vzduchu pred baterii; trasa odhad")


# ------------------------------------------------------------------ 5. main harness ends at the ECU
def harness():
    ca, cb = center("Konektor_ECU_A", (0.02, 0.477, 0.735)), center("Konektor_ECU_B", (0.02, 0.477, 0.655))
    s = src("32", "33", "10")
    o = obj("Svazek_motoru")
    if o:
        eng = [p for p in curve_pts(o) if p.y < 0.22 and p.x > 0.3]
        rebuild("Svazek_motoru", [cb + Vector((0, 0.03, 0)), (0.035, 0.51, 0.62), (0.075, 0.49, 0.60),
                                  (0.090, 0.40, 0.585), (0.090, 0.30, 0.578), (0.20, 0.226, 0.570),
                                  (0.30, 0.220, 0.562)] + eng, s,
                "svazek motoru zacina u spodniho konektoru ECU (vnejsi bok), vede za baterii dolu a podel vnitrni "
                "strany baterie k motoru; predtim zacinal ve vzduchu na miste stare ECU (0.16, 0.52, 0.82)")
    for n, p in (("RM_Spona_svazku_1", (0.083, 0.45, 0.592)), ("RM_Spona_svazku_2", (0.090, 0.33, 0.580)),
                 ("RM_Spona_svazku_3", (0.25, 0.223, 0.566))):
        q = obj(n)
        if q:
            lo, hi = bbox(q)
            q.matrix_world = Matrix.Translation(Vector(p) - (lo + hi) / 2) @ q.matrix_world
            mark(q, s, "spona presunuta na novou trasu svazku (predtim ve vzduchu / v baterii)")
    o = obj("Svazek_do_kabiny")
    if o:
        rear = [p for p in curve_pts(o) if p.x < -0.2]
        rebuild("Svazek_do_kabiny", [ca + Vector((0, 0.03, 0)), (0.000, 0.505, 0.765), (-0.06, 0.49, 0.778),
                                     (-0.125, 0.46, 0.776)] + rear, s,
                "svazek do kabiny zacina u horniho konektoru ECU a vede podel vnejsiho boku ECU dozadu k pruchodce; "
                "predtim zacinal ve vzduchu (0.24, 0.52, 0.82)")


# ------------------------------------------------------------------ 6. battery hold-down
def hold_down():
    # photo 08: the hold-down bolt is in front of the battery, near its middle, below the front ledge;
    # the clamp presses the front ledge (Baterie_lista_predni). Model had it on the outboard side.
    s = src("08")
    for n, tlo, thi in (("Baterie_patka", (0.300, 0.323, 0.528), (0.334, 0.413, 0.541)),
                        ("Baterie_sroub_patky", (0.316, 0.362, 0.531), (0.328, 0.374, 0.547))):
        o = obj(n)
        if not o:
            continue
        lo, hi = bbox(o)
        if lo.x > 0.295:     # already moved
            continue
        tlo, thi = Vector(tlo), Vector(thi)
        swap = (hi.x - lo.x) > (hi.y - lo.y) * 1.5      # long side x -> y

        def fn(p, lo=lo, hi=hi, tlo=tlo, thi=thi, swap=swap):
            t = [(p[i] - lo[i]) / max(1e-6, hi[i] - lo[i]) for i in range(3)]
            if swap:
                t[0], t[1] = t[1], t[0]
            return Vector([tlo[i] + t[i] * (thi[i] - tlo[i]) for i in range(3)])
        warp(o, fn)
        mark(o, s, "pridrzna patka baterie presunuta z vnejsiho boku na predni listu uprostred (sroub pred "
                   "baterii na fotce 08); nejiste, sroub je videt jen castecne")


def apply():
    engine_down()
    fuse_box()
    ecu()
    cables()
    harness()
    hold_down()
    bpy.context.view_layer.update()     # refresh bounding boxes of edited meshes / rebuilt curves
    print("L4_Elektrika hotovo")
