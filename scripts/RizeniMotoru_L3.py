"""Level 3: work package RizeniMotoru = system Rizeni_motoru (ECU, sensors, engine harness,
connectors, earth points) of the Dacia Logan MCV II 1.2 16V (D4F 732/734, factory LPG).

Self-contained: builds only the Rizeni_motoru collection, refined from scripts/Pohon_L2.py
(same object names for the same parts, new objects prefixed RM_). The wet/snow stalling fault
makes connectors and the crank (TDC) sensor the focus: every connector is its own object with
its interface seal and rear wire seal (rubber material), locking tab and visible pins where the
pin count is known, plus custom properties `piny` (pin count, "?" = unknown) and `voda`
(how water/snow reaches it). Sources per part: stav/L3_RizeniMotoru.md, reference/L3_RizeniMotoru.csv.

Run:  blender -b --factory-startup --python scripts/RizeniMotoru_L3.py
Out:  parts/RizeniMotoru_L3.blend, renders/RizeniMotoru_L3*.png,
      mereni/L3_RizeniMotoru/kolize.txt (clash check against dacia-logan.blend)

Layout (unchanged interfaces, ROZHRANI.md): crankshaft axis X=0.22, Z=0.40 along Y; flywheel,
clutch and JH3 gearbox at +Y (left), timing belt at -Y; intake manifold faces the radiator (+X),
exhaust manifold faces the firewall (-X). Cylinder 1 at the flywheel end.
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
S = "Rizeni_motoru"
ODHAD = "odhad"
POLOHA = "; presna poloha odhad"

# --- sources (what each gave: stav/L3_RizeniMotoru.md, "Zdroje") ------------------------
RB = "https://www.renaultbook.ru/en/Logan/2/"
RB_COMP = RB + "power/fuel/komponenty-sistemy-upravleniya-dvigatelem-d4f-1-2-l"
RB_ECU = RB + "power/fuel/blok-upravleniya-dvigatelem"
RB_CKP = RB + "power/fuel/datchik-polozheniya-kolenchatogo-vala"
RB_CTS = RB + "power/fuel/datchik-temperatury-ohlazhdayuschey-zhidkosti"
RB_KNOCK = RB + "power/fuel/datchik-detonacii"
RB_THROTTLE = RB + "power/exhaust/drosselnaya-zaslonka"
RB_INTAKE = RB + "power/exhaust/vpusknoy-kollektor"
RB_EXHMAN = RB + "power/exhaust/vypusknoy-kollektor-dvigatelya-d4f-1-2-l"
RB_TANK = RB + "power/fuel/toplivnyy-bak-i-toplivoprovody"
RB_GND = RB + "electrics/device/perechen-soedineniy-s-massoy"
FUSE = "https://fuseandrelay.com/?p=2606"
PIERBURG = ("https://www.winparts.co.uk/engine-parts-accessories/valves-regulators/throttle-body/c1186/"
            "throttle-body-7-03703-00-0-pierburg/p270697.html")
HELLA_CKP = ("https://www.winparts.co.uk/sensors-electronics/sensors/crankshaft-sensor/c1658/"
             "sensor-crankshaft-pulse-6pu-009-110-871-hella/p1075205.html")
CKP_POS = "https://cliosport.net/goto/post?id=7655170"
HELLA_PEDAL = ("https://www.winparts.co.uk/sensors-electronics/pedals/accelerator-pedal-positioning-sensor/c1649/"
               "sensor-accelerator-pedal-position/p1075505.html")
MAP_CAT = "https://www.autopartspro.co.uk/dacia-carparts/logan-mcv-ii/59714/15024/sensor-intake-manifold-pressure"
KNOCK_CAT = "https://www.autodoc.parts/car-parts/knock-sensor-15025/dacia/logan/logan-mcv-ii/114212-1-2"
LAMBDA_CAT = "https://autodily-novotny.cz/autodily/dacia/logan-ii-2012/1.2-55kw/priprava-paliva-priprava-smesi-lambda-sonda"
ECU_TYPE = ("https://www.ecubackup.com/dacia/sandero/ (Sandero 1.2 237107314R / 237105337R = EMS3125); "
            "https://ms-group.pl/wp-content/uploads/2023/07/MD-Flasher-List.pdf (EMS3125: Logan, Sandero, Logan 2, "
            "Sandero 2); alternativa https://arabdiag-training.com/2022/09/14/lambda-o2-removal-renault-dacia-valeo-"
            "v42-electronics-cars-automotive-software/ (Logan/Logan MCV 1.2 16v = Valeo V42)")
KLAVKARR = "https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1"

c.reset_scene()
col = c.collection(S)
M_SYS = c.material(S)
mat_conn = c.material("Konektor", (0.90, 0.20, 0.60, 1.0))       # magenta: every connector stands out
mat_seal = c.material("Tesneni", (0.15, 0.30, 0.95, 1.0), roughness=0.9)  # blue: seals, so they are visible
mat_pin = c.material("Kov", (0.55, 0.55, 0.58, 1.0), metallic=0.8, roughness=0.35)
mat_harness = c.material("Svazek", (0.02, 0.02, 0.02, 1.0), roughness=0.7)
mat_rubber = c.material("Pryz", (0.10, 0.10, 0.10, 1.0), roughness=0.9)
mat_ground = c.material("Kostra", (0.20, 0.75, 0.20, 1.0))        # green: earth points
mat_alu = c.material("Hlinik_ECU", (0.70, 0.72, 0.75, 1.0), metallic=0.6, roughness=0.4)
mat_relay = c.material("Rele", (0.10, 0.85, 0.95, 1.0))

CONN_PORUCHY = ("Zkorodované nebo uvolněné kontakty, vlhkost: přerušovaný signál, motor škube nebo zhasne, "
                "kontrolka. Zkontrolovat: rozpojit (stisknout západku, netahat za kabely), prohlédnout piny "
                "(zelený povlak, ohnutý nebo zatlačený pin, voda), celistvost modrého těsnění na čele a gumové "
                "průchodky vodičů vzadu; vyčistit sprejem na kontakty, nechat vyschnout, zacvaknout až slyšitelně. "
                "Proti vodě: dielektrická vazelína na těsnění, ne do pinů.")


# =============================================================================
# geometry helpers (all coordinates in world space, objects keep identity transforms)
# =============================================================================
def frame(d, xhint=(0.0, 0.0, 1.0)):
    """Rotation whose local Z is direction d and local X lies as close as possible to xhint."""
    z = Vector(d).normalized()
    for h in (Vector(xhint), Vector((1, 0, 0)), Vector((0, 1, 0))):
        x = h - h.dot(z) * z
        if x.length > 1e-6:
            break
    x.normalize()
    y = z.cross(x)
    return Matrix((x, y, z)).transposed()


def add_lathe(bm, prof, loc, R, seg=24, mi=0, rot=0.0, caps=True):
    """Surface of revolution of profile [(r, z), ...] around local Z (a lathe/revolve)."""
    loc = Vector(loc)
    rings = []
    for r, z in prof:
        if r <= 1e-9:
            rings.append([bm.verts.new(loc + R @ Vector((0, 0, z)))])
        else:
            rings.append([bm.verts.new(loc + R @ Vector((r * math.cos(rot + 2 * math.pi * k / seg),
                                                          r * math.sin(rot + 2 * math.pi * k / seg), z)))
                          for k in range(seg)])
    for A, B in zip(rings, rings[1:]):
        if len(A) == 1 and len(B) == 1:
            continue
        for k in range(seg):
            k1 = (k + 1) % seg
            if len(A) == 1:
                f = bm.faces.new((A[0], B[k], B[k1]))
            elif len(B) == 1:
                f = bm.faces.new((A[k], A[k1], B[0]))
            else:
                f = bm.faces.new((A[k], A[k1], B[k1], B[k]))
            f.material_index = mi
    if caps:
        for ring in (rings[0], rings[-1]):
            if len(ring) > 1:
                bm.faces.new(ring).material_index = mi


def add_box(bm, lo, hi, loc, R, mi=0):
    loc = Vector(loc)
    vs = [bm.verts.new(loc + R @ Vector((x, y, z)))
          for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in f]).material_index = mi


def add_ring(bm, r_in, r_out, z0, z1, loc, R, seg=24, mi=0):
    """Closed annulus (O-ring, gasket, harness clip) around local Z."""
    add_lathe(bm, [(r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1), (r_in, z0 + 1e-5)], loc, R, seg, mi,
              caps=False)


def finish(name, bm, mats, level, source, note="", poruchy="", **props):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    for m in mats:
        me.materials.append(m)
    c.tag(o, S, level, source, note, poruchy)
    for k, v in props.items():
        o[k] = v
    return o


def tube(name, pts, r, level=1, source=ODHAD, note="", poruchy="", mat=None, **props):
    o = c.tube(name, pts, r, col, mat or mat_harness)
    c.tag(o, S, level, source, note, poruchy)
    for k, v in props.items():
        o[k] = v
    return o


def bspline(pts, t):
    """Point on the clamped quadratic B-spline Blender draws for c.tube (NURBS order 3, endpoint)."""
    n = len(pts)
    if n < 3:
        a, b = Vector(pts[0]), Vector(pts[-1])
        return a.lerp(b, t)
    knots = [0, 0, 0] + list(range(1, n - 2)) + [n - 2] * 3
    u = t * (n - 2)
    k = min(max(int(u), 0), n - 3) + 2
    d = [Vector(pts[j]) for j in range(k - 2, k + 1)]
    for r in (1, 2):
        for j in range(2, r - 1, -1):
            i = j + k - 2
            den = knots[i + 3 - r] - knots[i]
            a = 0.0 if den == 0 else (u - knots[i]) / den
            d[j] = d[j - 1].lerp(d[j], a)
    return d[2]


def connector(name, loc, mate, w, h, l, pins, xhint=(0, 0, 1), level=1, source=ODHAD, note="",
              poruchy=CONN_PORUCHY, voda="", lever=False, pin_rows=1):
    """Harness-side connector: housing, interface seal lip at the mating face (local +Z = mate),
    rear wire seal, locking tab on local +Y, pins as short stubs when the count is known."""
    R = frame(mate, xhint)
    bm = bmesh.new()
    add_box(bm, (-w / 2, -h / 2, -l / 2), (w / 2, h / 2, l / 2), loc, R, 0)
    add_box(bm, (-w / 2 - 0.0012, -h / 2 - 0.0012, l / 2 - 0.0035), (w / 2 + 0.0012, h / 2 + 0.0012, l / 2 - 0.0012),
            loc, R, 1)                                                     # interface seal lip
    add_box(bm, (-w * 0.38, -h * 0.32, -l / 2 - 0.004), (w * 0.38, h * 0.32, -l / 2), loc, R, 1)  # wire seal
    add_box(bm, (-w * 0.2, h / 2, -l * 0.15), (w * 0.2, h / 2 + 0.0025, l * 0.42), loc, R, 0)      # locking tab
    if lever:
        add_box(bm, (-w / 2 + 0.002, h / 2, -l / 2), (w / 2 - 0.002, h / 2 + 0.005, -l / 2 + 0.007), loc, R, 0)
    if isinstance(pins, int) and pins > 0:
        per_row = math.ceil(pins / pin_rows)
        dx = (w * 0.7) / max(per_row, 1)
        k = 0
        for rrow in range(pin_rows):
            yy = 0.0 if pin_rows == 1 else (-h * 0.18 if rrow == 0 else h * 0.18)
            for j in range(per_row):
                if k >= pins:
                    break
                xx = -dx * (per_row - 1) / 2 + j * dx
                add_box(bm, (xx - 0.0006, yy - 0.0006, l / 2), (xx + 0.0006, yy + 0.0006, l / 2 + 0.003), loc, R, 2)
                k += 1
    pin_txt = f"{pins} piny" if isinstance(pins, int) else "pocet pinu neovereny"
    return finish(name, bm, [mat_conn, mat_seal, mat_pin], level, source,
                  (note + "; " if note else "") + pin_txt + "; modre = tesneni (celni bryt a pruchodka vodicu)",
                  poruchy, piny=str(pins), voda=voda)


def hex_bolt(name, loc, out_dir, af=0.010, head=0.005, shank_r=0.003, shank=0.012, washer=True, xhint=(0, 0, 1),
             level=1, source=ODHAD, note="", mat=None):
    """Hex bolt: head outside (along out_dir), shank into the part; af = across flats."""
    R = frame(out_dir, xhint)
    bm = bmesh.new()
    rc = af / math.sqrt(3)
    add_lathe(bm, [(0, -shank), (shank_r, -shank), (shank_r, 0.0005), (0, 0.0005)], loc, R, 12, 0)
    z0 = 0.0
    if washer:
        add_lathe(bm, [(0, 0), (rc * 1.15, 0), (rc * 1.15, 0.0012), (0, 0.0012)], loc, R, 24, 0)
        z0 = 0.0012
    add_lathe(bm, [(0, z0), (rc, z0), (rc, z0 + head), (0, z0 + head)], loc, R, 6, 0, rot=math.pi / 6)
    return finish(name, bm, [mat or mat_pin], level, source, note)


def clip(name, centre, tangent, r, level=1, note="plastova spona svazku (pri demontazi nezlomit, nahradit novou)"):
    bm = bmesh.new()
    R = frame(tangent)
    add_ring(bm, r, r + 0.002, -0.004, 0.004, centre, R, 16, 0)
    add_box(bm, (r, -0.003, -0.004), (r + 0.010, 0.003, 0.004), centre, R, 0)   # tab with the push-in anchor
    return finish(name, bm, [mat_rubber], level, ODHAD, note)


def clips_along(prefix, pts, ts, r):
    out = []
    for k, t in enumerate(ts, 1):
        p = bspline(pts, t)
        tan = bspline(pts, min(t + 0.01, 1.0)) - bspline(pts, max(t - 0.01, 0.0))
        out.append(clip(f"{prefix}_{k}", p, tan, r))
    return out


# =============================================================================
# ECU (engine control unit) with bracket, nuts and two connectors
# =============================================================================
ECU_NOTE = ("ridici jednotka motoru; typ nejspis Continental EMS3125 (Renault 2371xxxxxR), u nekterych 1.2 16V "
            "uvadeno Valeo V42 - rozhodne stitek na jednotce. Demontaz (renaultbook): diagnostikou pripravit, "
            "minus baterie, odpojit konektory (1), matice (2) 8 Nm, po vymene kalibrace diagnostikou. Misto vlevo "
            "vpredu mezi vezi tlumice a pojistkovou skrini pred vnitrnim blatnikem je ODHAD (zadny zdroj misto neuvadi)")
bm = bmesh.new()
I3 = Matrix.Identity(3)
add_box(bm, (0.118, 0.500, 0.61), (0.27, 0.538, 0.79), (0, 0, 0), I3, 0)              # cast aluminium housing
for k in range(6):                                                                    # cooling fins toward the wing
    x = 0.13 + k * 0.025
    add_box(bm, (x, 0.538, 0.63), (x + 0.004, 0.543, 0.77), (0, 0, 0), I3, 0)
for x0 in (0.120, 0.250):                                                             # mounting ears (wing side)
    add_box(bm, (x0, 0.538, 0.615), (x0 + 0.018, 0.543, 0.637), (0, 0, 0), I3, 0)
ecu = finish("ECU", bm, [mat_alu], 1, f"{RB_ECU} (postup, 8 Nm); typ: {ECU_TYPE}; poloha odhad", ECU_NOTE,
             "Voda nebo sůl v konektorech, špatná kostra: náhodné zhasínání, nesmyslné chyby, nejde komunikace "
             "přes OBD. Kontrola: konektory suché, bez koroze, páčky zajištěné; kostřicí body MAS/MHD dotažené. "
             "Vadná jednotka je vzácná - nejdřív vyloučit konektory, kostru a napájení (Er5, Ef11, Ef13).",
             voda="vlevo vpredu za svetlometem: ostrik z leveho podbehu a voda pronikajici maskou; konektory "
                  "smeruji nahoru pod okraj kapoty - roztaty snih z kapoty kape primo na ne (odhad polohy)")
bm = bmesh.new()
add_box(bm, (0.118, 0.543, 0.60), (0.276, 0.547, 0.80), (0, 0, 0), I3, 0)              # plate on the inner wing
finish("RM_ECU_drzak", bm, [mat_pin], 1, ODHAD,
       "plechovy drzak ECU na vnitrnim blatniku se dvema svorniky (tvar a poloha odhad)")
for k, x in enumerate((0.129, 0.259), 1):
    hex_bolt(f"RM_ECU_matice_{k}", (x, 0.538, 0.626), (0, -1, 0), af=0.010, head=0.006, shank_r=0.003, shank=0.006,
             source=f"{RB_ECU} (matice ECU 8 Nm)",
             note="matice drzaku ECU, utahovat 8 Nm (renaultbook); velikost klice 10 mm odhad (M6)")
ECU_VODA = "konektor ECU smeruje nahoru pod spaaru kapoty; voda z kapoty a ostrik z podbehu (odhad polohy)"
connector("Konektor_ECU_A", (0.155, 0.519, 0.805), (0, 0, -1), 0.065, 0.034, 0.030, "?", xhint=(1, 0, 0),
          lever=True, source=RB_ECU, voda=ECU_VODA,
          note="konektor ECU strany motoru se zajistovaci packou (renaultbook: konektory (1)); pocet a rozlozeni "
               "konektoru neovereno")
connector("Konektor_ECU_B", (0.235, 0.519, 0.805), (0, 0, -1), 0.065, 0.034, 0.030, "?", xhint=(1, 0, 0),
          lever=True, source=RB_ECU, voda=ECU_VODA,
          note="konektor ECU strany vozu (pedal, OBD, imobilizer, rele)")

# =============================================================================
# Throttle body (Pierburg 7.03703.00.0, 40 mm, electric) with flange, gasket, bolts, connector
# =============================================================================
TB = Vector((0.43, 0.100, 0.60))     # flange face y .067 on PalivoLPG Sani_tesneni_klapky
bm = bmesh.new()
RY = frame((0, 1, 0), (1, 0, 0))
add_lathe(bm, [(0.035, -0.027), (0.035, 0.030), (0.031, 0.030)], TB, RY, 32, 0, caps=False)
add_lathe(bm, [(0.031, 0.030), (0.031, -0.027)], TB, RY, 32, 0, caps=False)
add_box(bm, (-0.038, -0.038, -0.033), (0.038, 0.038, -0.025), TB, RY, 0)            # manifold-side flange
tbody = finish("Skrtici_klapka", bm, [M_SYS], 3, f"{RB_THROTTLE}; {PIERBURG}",
               "motorizovana skrtici klapka Pierburg 7.03703.00.0 (OE 8200285017 / 8200568712 / 161202859R), "
               "pro D4F 732 i 734 LPG, na levem konci saciho potrubi; pristup: minus baterie, skrin filtru, "
               "konektor, 4 srouby prirubiy (1) 9 Nm, nove tesneni; po montazi inicializace diagnostikou (renaultbook)",
               "Zakarbonovaná klapka (olejové páry z odvětrání - auto pálí olej): kolísavé volnoběžné otáčky, "
               "chcípání při zastavení, ztráta výkonu, kontrolka P0120-P0123/P2135; vadný motorek nebo snímač "
               "polohy = nouzový režim (~1500 ot.). Kontrola: po sundání skříně filtru posvítit do klapky - černý "
               "nános; čistit při vypnutém zapalování, klapku nepřetlačovat; pak adaptace diagnostikou.")
c_h = c.cylinder("Skrtici_klapka_hrdlo", tuple(TB), 0.020, 0.062, col, mat_pin, axis="Y", segments=32)
c.tag(c_h, S, 3, PIERBURG, "pruchozi otvor klapky 40 mm (Pierburg); klapka uvnitr se smi pohnout jen motorkem")
bm = bmesh.new()
add_box(bm, (0.455, 0.075, 0.62), (0.49, 0.125, 0.66), (0, 0, 0), I3, 0)
add_box(bm, (0.462, 0.089, 0.66), (0.483, 0.111, 0.664), (0, 0, 0), I3, 0)          # connector socket rim
finish("Skrtici_klapka_motor", bm, [M_SYS], 2, PIERBURG,
       "skrin elektromotoru klapky a dvou snimacu polohy (potenciometry); zasuvka konektoru nahore" + POLOHA)
# The flange gasket is PalivoLPG's Sani_tesneni_klapky (renew on every removal).
for k, (dx, dz) in enumerate(((0.029, 0.029), (-0.029, 0.029), (0.029, -0.029), (-0.029, -0.029)), 1):
    hex_bolt(f"RM_Sroub_skrtici_klapky_{k}", (TB.x + dx, TB.y - 0.025, TB.z + dz), (0, 1, 0), af=0.010, head=0.005,
             shank_r=0.003, shank=0.02, washer=False, source=RB_THROTTLE,
             note="sroub priruby klapky (1), utahovat 9 Nm (renaultbook); pocet 4 a M6 odhad")
connector("Konektor_skrtici_klapky", (0.4725, 0.100, 0.673), (0, 0, -1), 0.030, 0.016, 0.016, 6, xhint=(0, 1, 0),
          level=2, source=f"{RB_INTAKE} (konektor klapky se odpojuje se sacim potrubim); {PIERBURG}",
          voda="pod skrini filtru, shora kryty; sneh nasaty snorchlem jde vnitrkem klapky, ne na konektor",
          note="konektor klapky: motor (2) + dva snimace polohy (napajeni, kostra, 2 signaly) = 6 vodicu (obvykle "
               "usporadani, pocet pinu neovereny katalogem)")
tube("Svazek_k_skrtici_klapce", [(0.49, 0.12, 0.52), (0.50, 0.11, 0.60), (0.497, 0.105, 0.672), (0.476, 0.100, 0.686)],
     0.004, note="vetev ke klapce podel prave strany motorku klapky")

# =============================================================================
# Crank / TDC sensor (Hella 6PU 009 110-871, OE 8200772182: inductive, 2 pins, bolted)
# on top-front of the bell housing at the flywheel (left) end of the block.
# =============================================================================
BELL_C, BELL_R = Vector((0.22, 0.12, 0.40)), 0.155     # bell housing outer radius at y=0.12 (cone 0.16 -> 0.13)
D_CKP = Vector((1, 0, 1)).normalized()                  # radial, 45 deg up toward the radiator
TIP = BELL_C + D_CKP * 0.145                            # 5 mm air gap above the flywheel ring (r 0.14)
R_CKP = frame(D_CKP, (0, 1, 0))
SURF = BELL_R - 0.145                                   # housing surface along the sensor axis
bm = bmesh.new()
add_lathe(bm, [(0, 0), (0.0085, 0), (0.0085, SURF + 0.004), (0.0105, SURF + 0.004), (0.0105, SURF + 0.022),
               (0.0080, SURF + 0.026), (0.0040, SURF + 0.030), (0, SURF + 0.030)], TIP, R_CKP, 24, 0)
add_box(bm, (-0.024, -0.009, SURF), (0.024, 0.009, SURF + 0.004), TIP, R_CKP, 0)        # flange with two lugs
add_ring(bm, 0.0085, 0.0098, SURF - 0.005, SURF - 0.002, TIP, R_CKP, 24, 1)              # O-ring in the bore
CKP_NOTE = ("snimac otacek a horni uvrati (indukcni, 2 piny) Hella 6PU 009 110-871 / OE 8200772182, katalog pro "
            "Logan MCV II 1.2 D4F 732; cte zuby setrvacniku pres otvor v zvonu spojky. Poloha nahore na zvonu "
            "u leveho konce bloku: popis 'on the top of the transmission bellhousing at the left-hand end of the "
            "cylinder block' (cliosport, 1.2 16V - jen z vysledku vyhledavani) a pristup shora po sundani skrine "
            "filtru (renaultbook); GoodMecano ho klade k rozvodum - rozhodne fotka. Demontaz (renaultbook): skrin "
            "filtru, svazek z drzaku (1), konektor (2), srouby (3); po vymene inicializace diagnostikou")
ckp = finish("Snimac_PMH", bm, [M_SYS, mat_seal], 2, f"{HELLA_CKP}; {RB_CKP}; poloha: {CKP_POS}", CKP_NOTE,
             "Vadný snímač (praskliny v plastu, vlhkost ve vinutí), vůle v držáku nebo kovové piliny na čele: "
             "motor náhle zhasne v jízdě a nenaskočí, otáčkoměr při startování stojí na nule, P0335/P0336; "
             "typicky po zahřátí nebo za mokra, po vychladnutí/oschnutí zase jede. Kontrola: konektor a kabel "
             "podél zvonu (prodření, olej), O-kroužek, čelo snímače čisté, šrouby dotažené; ohmmetrem odpor "
             "vinutí na pinech snímače (porovnat s novým kusem, ~200-1000 Ohm typicky u indukčních - neověřeno "
             "pro tento kus), izolace proti kostře nekonečná.",
             piny="2", voda="na zvonu pod vystupem ze skrine filtru: voda z masky a od ventilatoru steka po motoru, "
                            "pri jizde snehem nastrik zespodu mezerou mezi motorem a chladicem")
for k, s in enumerate((-1, 1), 1):
    p = TIP + R_CKP @ Vector((s * 0.017, 0, SURF + 0.004))
    hex_bolt(f"RM_Sroub_snimace_PMH_{k}", p, D_CKP, af=0.008, head=0.004, shank_r=0.0025, shank=0.012,
             washer=False, xhint=(0, 1, 0), source=RB_CKP,
             note="sroub snimace PMH (3) (renaultbook 'srouby'); pocet 2, M5 a klic 8 mm odhad")
HEAD_END = TIP + D_CKP * (SURF + 0.030)
CKP_CONN = Vector((0.310, 0.158, 0.580))
tube("Kabel_snimace_PMH", [tuple(HEAD_END), tuple(HEAD_END + Vector((0.004, 0.006, 0.014))),
                           (0.327, 0.15, 0.578), tuple(CKP_CONN + Vector((0.012, 0, 0)))], 0.003,
     source=HELLA_CKP, note="vyvod snimace PMH ke konektoru (u Hella 6PU 009 110-871 konektor primo/na kratkem "
                            "kabelu - neovereno)")
connector("Konektor_snimace_PMH", tuple(CKP_CONN), (1, 0, 0), 0.016, 0.014, 0.020, 2, level=2,
          source=f"{RB_CKP}; {HELLA_CKP} (2 piny)",
          note="konektor snimace PMH (2) - renaultbook; zacvaknuty v drzaku na zvonu",
          voda="na zvonu pod skrini filtru; nastrik zespodu a stekajici voda - nejexponovanejsi konektor "
               "pro poruchu za mokra")
bm = bmesh.new()
add_box(bm, (0.304, 0.151, 0.556), (0.316, 0.165, 0.570), (0, 0, 0), I3, 0)
add_box(bm, (0.300, 0.149, 0.569), (0.320, 0.167, 0.572), (0, 0, 0), I3, 0)
finish("RM_Drzak_svazku_PMH", bm, [mat_rubber], 1, RB_CKP,
       "drzak (1), ze ktereho se pri vymene snimace PMH odepina svazek (renaultbook); tvar a misto odhad")
tube("Svazek_k_snimaci_PMH", [(0.30, 0.32, 0.57), (0.31, 0.22, 0.585), (0.30, 0.175, 0.585), (0.298, 0.158, 0.580)],
     0.004, source=RB_CKP, note="vetev k PMH vedena pod hadici chladice, odepinana z drzaku (1) (renaultbook)",
     poruchy="Odřená vedle hrany zvonu nebo pod hadicí: přerušovaný signál PMH = zhasínání.")

# =============================================================================
# Intake manifold sensors: MAP (3 pins) and air temperature (separate, own connector)
# =============================================================================
MAPC = Vector((0.475, -0.058, 0.600))     # plenum front face (PalivoLPG Sani_plenum x .475)
RMAP = frame((1, 0, 0), (0, 0, 1))
bm = bmesh.new()
add_lathe(bm, [(0, -0.020), (0.0055, -0.020), (0.0055, 0.0), (0, 0.0)], MAPC, RMAP, 16, 0)   # spigot into plenum
add_ring(bm, 0.0055, 0.0072, -0.007, -0.003, MAPC, RMAP, 16, 1)                          # O-ring
add_box(bm, (-0.015, -0.015, 0.0), (0.020, 0.015, 0.004), MAPC, RMAP, 0)                  # base with screw ear
add_box(bm, (-0.011, -0.011, 0.004), (0.011, 0.011, 0.018), MAPC, RMAP, 0)                # body
add_box(bm, (-0.009, -0.006, 0.018), (0.009, 0.006, 0.024), MAPC, RMAP, 0)                # connector socket
finish("Snimac_tlaku_sani", bm, [M_SYS, mat_seal], 2, f"{RB_INTAKE}; {RB_COMP}; 3 piny: {MAP_CAT}",
       "snimac absolutniho tlaku v sani (MAP, 3 piny: 5 V, kostra, signal; OE 8200719629 podle katalogu) na "
       "celni stene saciho potrubi, drzeny jednim sroubem, tesneny O-krouzkem; pristup: skrin filtru" + POLOHA,
       "Vadný MAP, prasklý O-kroužek nebo led/voda v sání (sníh nasátý snorchlem): motor nemá výkon nebo je "
       "přebohacený (černý kouř), chcípá, P0105-P0108. Kontrola: konektor, šroub, O-kroužek celý; diagnostikou "
       "při vypnutém motoru ~ tlak okolí (~100 kPa), na volnoběh ~30-40 kPa.",
       voda="snimac je uvnitr potrubi za klapkou; sneh/led nasaty prednim snorchlem (vstup za maskou) muze "
            "zamrznout v sani a hrdle MAP")
hex_bolt("RM_Sroub_MAP", tuple(MAPC + RMAP @ Vector((0.016, 0.0, 0.004))), (1, 0, 0), af=0.007, head=0.003, shank_r=0.002,
         shank=0.010, washer=False, source=RB_INTAKE, note="sroub MAP (Torx/klic odhad)")
connector("Konektor_MAP", (0.5075, -0.058, 0.600), (-1, 0, 0), 0.020, 0.014, 0.016, 3, xhint=(0, 0, 1), level=2,
          source=f"{RB_INTAKE}; {MAP_CAT}", note="konektor MAP ('intake manifold vacuum sensor connector' (5), renaultbook)",
          voda="pod skrini filtru, kryty; vlhkost spis kondenzaci")
tube("Svazek_k_MAP", [(0.49, 0.08, 0.52), (0.512, 0.0, 0.56), (0.528, -0.058, 0.60), (0.517, -0.058, 0.60)],
     0.0035, note="vetev k MAP zespodu podel celni steny saciho potrubi")
IAT = Vector((0.475, 0.012, 0.600))
bm = bmesh.new()
add_lathe(bm, [(0, -0.026), (0.003, -0.026), (0.004, -0.006), (0.0055, -0.006), (0.0055, 0.0), (0, 0.0)],
          IAT, I3, 16, 0)
add_ring(bm, 0.0055, 0.0070, -0.005, -0.002, IAT, RMAP, 16, 1)
add_lathe(bm, [(0, 0.0), (0.0085, 0.0), (0.0085, 0.003), (0.0065, 0.003), (0.0065, 0.014), (0, 0.014)],
          IAT, I3, 24, 0)
add_box(bm, (-0.007, -0.005, 0.014), (0.007, 0.005, 0.020), IAT, RMAP, 0)
finish("Snimac_teploty_vzduchu", bm, [M_SYS, mat_seal], 2, f"{RB_INTAKE}; {RB_COMP}",
       "snimac teploty nasavaneho vzduchu, samostatny na sacim potrubi se svym konektorem (6) (renaultbook); "
       "zasunuty s O-krouzkem" + POLOHA,
       "Vadný: horší start a chod za mrazu, chybná směs. Kontrola: konektor; po studené noci má diagnostika "
       "ukázat teplotu vzduchu ≈ teplotě kapaliny ≈ venku.", piny="2")
connector("Konektor_teploty_vzduchu", (0.5025, 0.012, 0.600), (-1, 0, 0), 0.016, 0.012, 0.015, 2, xhint=(0, 0, 1),
          source=RB_INTAKE, note="konektor teploty vzduchu (6) (renaultbook); 2 piny (NTC) odhad",
          voda="pod skrini filtru, kryty")
tube("Svazek_k_teplote_vzduchu", [(0.49, 0.10, 0.52), (0.515, 0.05, 0.56), (0.522, 0.012, 0.60), (0.511, 0.012, 0.60)],
     0.003, note="vetev k teplote vzduchu")

# =============================================================================
# Coolant temperature sensor: screwed in with a gasket (renaultbook); moved from the front of the water
# outlet (where it cut through the upper radiator hose) to its gearbox-side end face.
# =============================================================================
CTS = Vector((0.215, 0.126, 0.616))     # boss on top of MotorChlazeni Vodni_komora_termostat
RYp = frame((0, 0, 1), (1, 0, 0))
bm = bmesh.new()
add_lathe(bm, [(0, -0.012), (0.0055, -0.012), (0.0055, 0.0), (0, 0.0)], CTS, RYp, 16, 0)    # thread in the housing
add_lathe(bm, [(0, 0.0015), (0.0110, 0.0015), (0.0110, 0.0095), (0, 0.0095)], CTS, RYp, 6, 0, rot=math.pi / 6)
add_lathe(bm, [(0, 0.0095), (0.0085, 0.0095), (0.0085, 0.019), (0, 0.019)], CTS, RYp, 24, 0)
add_box(bm, (-0.008, -0.006, 0.019), (0.008, 0.006, 0.027), CTS, RYp, 0)
add_ring(bm, 0.0058, 0.0095, 0.0, 0.0015, CTS, RYp, 24, 1)                                     # gasket
finish("Snimac_teploty_kapaliny", bm, [M_SYS, mat_seal], 1, f"{RB_CTS}; {RB_COMP}",
       "snimac teploty chladici kapaliny zasroubovany s tesnenim (renaultbook: 'dosedaci plocha na bloku'); "
       "v modelu v nalitku nahore na vodni komore pod civkou (nalitek podle MotorChlazeni L3) - misto ODHAD. Demontaz: minus baterie, skrin filtru, konektor; "
       "vzdy nove tesneni, dosedaci plochu ocistit, pak doplnit a odvzdusnit chlazeni. Klic (19 mm) odhad",
       "Ukazuje špatně (např. pořád studený): bohatá směs, černý kouř, spotřeba, za tepla chcípá a špatně "
       "startuje; ukazuje horký: za studena nejde nastartovat; ventilátor běží pořád. Kontrola: konektor; "
       "diagnostikou teplota po noci ≈ venkovní, po jízdě ~90 °C a plynule roste.", piny="?",
       voda="pod skrini filtru u prevodovky, kryty")
connector("Konektor_teploty_kapaliny", (0.215, 0.126, 0.651), (0, 0, -1), 0.018, 0.014, 0.016, "?", level=1,
          source=RB_CTS, note="konektor snimace teploty kapaliny (1) (renaultbook); pocet pinu (2 nebo 3) neovereny",
          voda="pod skrini filtru, kryty")
tube("Svazek_k_teplote_kapaliny", [(0.30, 0.32, 0.57), (0.26, 0.22, 0.64), (0.22, 0.15, 0.668), (0.215, 0.13, 0.666)],
     0.0035, note="vetev k teplote kapaliny nad vidlickou spojky a hadici chladice")

# =============================================================================
# Knock sensor (screw-in, 24 mm hex, 20 Nm, 2 pins) on the front of the block behind the dipstick
# =============================================================================
KS = Vector((0.325, -0.02, 0.47))
RX = frame((1, 0, 0), (0, 0, 1))
bm = bmesh.new()
add_lathe(bm, [(0, -0.012), (0.005, -0.012), (0.005, 0.0), (0, 0.0)], KS, RX, 16, 0)            # thread in the block
add_lathe(bm, [(0, 0.0), (0.024 / math.sqrt(3), 0.0), (0.024 / math.sqrt(3), 0.012), (0, 0.012)], KS, RX, 6, 0,
          rot=math.pi / 6)                                                                       # 24 mm across flats
add_lathe(bm, [(0, 0.012), (0.0115, 0.012), (0.0115, 0.025), (0.0060, 0.028), (0, 0.028)], KS, RX, 24, 0)
add_box(bm, (-0.006, -0.007, 0.025), (0.006, 0.007, 0.035), KS, RX, 0)                            # axial socket
finish("Snimac_klepani", bm, [M_SYS], 3, f"{RB_KNOCK}; {RB_COMP}; 2 piny: {KNOCK_CAT} (Delphi AS10236)",
       "snimac klepani zasroubovany v predni stene bloku za merkou oleje, sestihran 24 mm; demontaz (renaultbook): "
       "odpojit odvetrani od skrine filtru a predniho panelu, vytahnout merku, konektor (4), povolit hlavici 24 mm "
       "(Emb. 1797, s drazkou pro kabel), utahnout 20 Nm. Mezi kterymi valci presne - odhad",
       "Vadný nebo povolený (ne 20 Nm): ECU ubírá předstih = slabší výkon, vyšší spotřeba, kontrolka P0325-P0330; "
       "silné klepání na LPG při zátěži. Kontrola: dotažení 20 Nm, konektor, kabel neodřený o olejový filtr.",
       piny="2", voda="vpredu na bloku za olejovym filtrem; voda pronikajici maskou a od ventilatoru")
connector("Konektor_klepani", (0.368, -0.02, 0.47), (-1, 0, 0), 0.014, 0.012, 0.016, 2, level=2,
          source=f"{RB_KNOCK}; {KNOCK_CAT}", note="konektor snimace klepani (4) (renaultbook)",
          voda="vpredu dole na bloku: stekajici voda a nastrik z masky")
tube("Svazek_k_klepani", [(0.380, -0.02, 0.47), (0.45, -0.035, 0.474), (0.49, -0.065, 0.49), (0.49, -0.08, 0.50)],
     0.0035, note="vetev ke snimaci klepani pod sacim potrubim")

# --- oil pressure switch ------------------------------------------------------------------
OP = Vector((0.114, -0.155, 0.479))     # rear face of the block above the oil filter, beside the catalyst
RXr = frame((-1, 0, 0))
bm = bmesh.new()
add_lathe(bm, [(0, -0.011), (0.006, -0.011), (0.006, 0.0), (0, 0.0)], OP, RXr, 16, 0)
add_lathe(bm, [(0, 0.0), (0.0127, 0.0), (0.0127, 0.008), (0, 0.008)], OP, RXr, 6, 0, rot=math.pi / 6)
add_lathe(bm, [(0, 0.008), (0.010, 0.008), (0.010, 0.019), (0.004, 0.022), (0, 0.022)], OP, RXr, 24, 0)
add_box(bm, (-0.0015, -0.003, 0.020), (0.0015, 0.003, 0.027), OP, RXr, 0)
finish("Snimac_tlaku_oleje", bm, [M_SYS], 1, RB_COMP,
       "spinac tlaku oleje vzadu na bloku nad olejovym filtrem vedle katalyzatoru, pod svodem (renaultbook podle MotorChlazeni L3; presne misto odhad); sestihran 22 mm odhad" + POLOHA,
       "Kontrolka tlaku oleje svítí: IHNED zastavit - málo oleje (auto pálí olej). Vadný spínač nebo vlhký "
       "konektor: bliká kontrolka při plném oleji. Netěsný spínač: olej na bloku.", piny="1")
connector("Konektor_tlaku_oleje", (0.079, -0.155, 0.479), (1, 0, 0), 0.012, 0.012, 0.016, 1,
          note="konektor spinace tlaku oleje (1 vodic, kostra pres blok) odhad",
          voda="vzadu dole na bloku u filtru: nastrik zespodu od predniho kola, olej z filtru")
tube("Svazek_k_tlaku_oleje", [(0.09, -0.15, 0.71), (0.0, -0.15, 0.70), (0.0, -0.155, 0.49), (0.05, -0.155, 0.479), (0.069, -0.155, 0.479)],
     0.003, note="vetev ke spinaci tlaku oleje ze zadniho svazku dolu za vyfukovym svodem a katalyzatorem")

# =============================================================================
# Lambda sensors: M18x1.5, 22 mm hex; upstream 4 wires, cable 450 mm (catalogue)
# =============================================================================
def lambda_sensor(name, tip, outward, level, source, note, poruchy, voda):
    D = Vector(outward).normalized()
    R = frame(D)
    bm = bmesh.new()
    add_lathe(bm, [(0, 0), (0.006, 0), (0.006, 0.020), (0.009, 0.020), (0.009, 0.032), (0.0127, 0.032),
                   (0.0127, 0.042), (0.0085, 0.042), (0.0080, 0.062), (0.0045, 0.064), (0.0045, 0.074),
                   (0, 0.074)], tip, R, 24, 0)
    add_lathe(bm, [(0, 0.0315), (0.0127, 0.0315), (0.0127, 0.042), (0, 0.042)], tip, R, 6, 0, rot=math.pi / 6)
    add_ring(bm, 0.009, 0.0115, 0.0305, 0.032, tip, R, 24, 1)          # sealing ring under the hex
    o = finish(name, bm, [M_SYS, mat_seal], level, source, note, poruchy, piny="4", voda=voda)
    return o, Vector(tip) + D * 0.074


LH_TIP, LH_DIR = (0.075, -0.10, 0.49), (0.015, -0.03, 0.05)
_, LH_TOP = lambda_sensor(
    "Lambda_horni", LH_TIP, LH_DIR, 2, f"{RB_EXHMAN}; {RB_COMP}; 4 vodice, kabel 450 mm: {LAMBDA_CAT} (EPS 1.998.095)",
    "horni (ridici) lambda sonda ve vystupu vyfukoveho svodu pred katalyzatorem, M18x1,5, klic 22 mm (nastrcny s "
    "drazkou na kabel), 4 vodice (2 topeni + 2 signal), kabel ~450 mm vede po hlave ke konektoru (4) "
    "(renaultbook); nova sonda: vysokoteplotni pasta jen na zavit" + POLOHA,
    "Pomalá nebo mrtvá sonda, vadné topení: horší spotřeba a chod, kontrolka (P0130-P0141); chcípání sama "
    "obvykle nezpůsobí. Falešný vzduch před sondou (prasklý svod) ji klame. Oleje se spalují = sonda se "
    "zanáší. Kontrola: kabel nepřepálený o svod, konektor; diagnostikou napětí kmitá 0,1-0,9 V na teplém motoru.",
    "zavit ve svodu vzadu; kabel vede pod odtokem vody z prostoru stiracu")
tube("Kabel_lambda_horni", [tuple(LH_TOP), (0.085, -0.185, 0.60), (0.08, -0.198, 0.69), (0.082, -0.19, 0.725),
                            (0.085, -0.16, 0.735), (0.090, -0.142, 0.718)], 0.003,
     source=LAMBDA_CAT, note="kabel horni lambdy ~450 mm vedeny v obloucich po zadni strane hlavy ke konektoru "
                             "(renaultbook: kabel se pri demontazi svodu odepina z hlavy)")
clip("RM_Spona_kabelu_lambda_horni", (0.08, -0.198, 0.69), (0, 0.2, 1), 0.003,
     note="spona kabelu lambdy na zadni strane hlavy (renaultbook: kabel lambdy odepnout z hlavy)")
connector("Konektor_lambda_horni", (0.09, -0.13, 0.715), (0, -1, 0), 0.018, 0.014, 0.022, 4, xhint=(0, 0, 1),
          level=2, source=f"{RB_EXHMAN}; {LAMBDA_CAT}",
          note="konektor horni lambdy (4) na zadni strane hlavy (renaultbook)",
          voda="vzadu na hlave primo pod odtokem vody z celniho skla (prostor stiracu): pri desti a tani snehu "
               "na nej kape; navic teplo od svodu vysusuje a znovu navlhcuje = koroze pinu")
bm = bmesh.new()
add_box(bm, (0.098, -0.142, 0.704), (0.122, -0.118, 0.709), (0, 0, 0), I3, 0)
add_box(bm, (0.118, -0.142, 0.690), (0.122, -0.118, 0.709), (0, 0, 0), I3, 0)
finish("RM_Drzak_konektoru_lambda_horni", bm, [mat_rubber], 1, RB_EXHMAN,
       "drzak konektoru horni lambdy na zadni strane hlavy (tvar odhad)")
tube("Svazek_k_lambda_horni", [(0.09, -0.15, 0.712), (0.092, -0.145, 0.722), (0.09, -0.142, 0.715)], 0.003,
     note="vetev zadniho svazku ke konektoru horni lambdy")

LD_TIP, LD_DIR = (0.030, -0.060, 0.352), (-0.035, 0.040, 0.035)
_, LD_TOP = lambda_sensor(
    "Lambda_dolni", LD_TIP, LD_DIR, 1, f"{RB_COMP} (dolni lambda existuje); misto odhad",
    "dolni (diagnosticka) lambda v predni trubce hned za katalyzatorem, M18x1,5, klic 22 mm, 4 vodice; "
    "presne misto odhad",
    "Hlásí katalyzátor (P0420). Když po vynechávání zapalování katalyzátor zničí, motor se dusí a nemá výkon - "
    "dolní sonda to prozradí (kmitá stejně jako horní). Kontrola: kabel, konektor.",
    "pod motorem za katalyzatorem: nastrik z vozovky, sul")
LD_CONN = Vector((0.0, 0.24, 0.560))
tube("Kabel_lambda_dolni", [tuple(LD_TOP), (-0.03, 0.02, 0.44), (-0.04, 0.12, 0.53), (-0.02, 0.21, 0.565),
                            tuple(LD_CONN + Vector((0, -0.012, 0)))], 0.003,
     note="kabel dolni lambdy za motorem nahoru k prevodovce (trasa odhad)")
connector("Konektor_lambda_dolni", tuple(LD_CONN), (0, -1, 0), 0.018, 0.014, 0.022, 4, xhint=(0, 0, 1),
          note="konektor dolni lambdy zacvaknuty v drzaku nahore na prevodovce (poloha odhad)",
          voda="nahore na prevodovce za motorem: kryty, ale pod odtokem z prostoru stiracu")
bm = bmesh.new()
add_box(bm, (-0.012, 0.226, 0.540), (0.012, 0.250, 0.552), (0, 0, 0), I3, 0)
finish("RM_Drzak_konektoru_lambda_dolni", bm, [mat_rubber], 1, ODHAD, "drzak konektoru dolni lambdy na prevodovce (odhad)")
tube("Svazek_k_lambda_dolni", [(0.10, 0.20, 0.71), (0.04, 0.24, 0.66), (0.0, 0.26, 0.60), (0.0, 0.252, 0.565)],
     0.003, note="vetev zadniho svazku ke konektoru dolni lambdy")

# =============================================================================
# Vehicle speed sensor (gearbox) - existence on an ABS car unverified
# =============================================================================
VS = Vector((0.20, 0.40, 0.505))     # top of PrevodovkaVyfuk Prevodovka_JH3
bm = bmesh.new()
RXm = frame((0, 0, 1), (1, 0, 0))
add_lathe(bm, [(0, -0.02), (0.009, -0.02), (0.009, 0.0), (0.016, 0.0), (0.016, 0.004), (0.011, 0.004),
               (0.011, 0.030), (0, 0.030)], VS, RXm, 24, 0)
finish("Snimac_rychlosti", bm, [M_SYS], 1, ODHAD,
       "snimac rychlosti na prevodovce JH3 s prirubou; u vozu s ABS muze rychlost brat z ABS - existence neoverena",
       "Bez signálu rychlosti: tachometr stojí, horší volnoběh při dojíždění.", piny="?")
connector("Konektor_rychlosti", (0.20, 0.40, 0.543), (0, 0, -1), 0.016, 0.014, 0.016, "?", voda="nahore na prevodovce")
tube("Svazek_k_rychlosti", [(0.24, 0.42, 0.63), (0.215, 0.41, 0.59), (0.20, 0.40, 0.558)],
     0.003, note="vetev ke snimaci rychlosti")

# =============================================================================
# Injector connectors (positions kept on the injectors, PalivoLPG owns the injectors)
# =============================================================================
CX, YC, PITCH = 0.22, (-0.215 + 0.10) / 2, 0.0755
CYL_Y = [YC + PITCH * k for k in (1.5, 0.5, -0.5, -1.5)]     # cylinder 1 at the flywheel end, as Pohon_L2
ZY = (0.086, 0.011, -0.064, -0.140)     # centres of PalivoLPG Vstrikovac_N_zasuvka
for i, y in enumerate(CYL_Y, 1):
    connector(f"Konektor_vstrikovace_{i}", (0.381, ZY[i - 1], 0.6635), (-1, 0, 0), 0.018, 0.012, 0.016, 2,
              xhint=(0, 0, 1), level=2, source=f"{RB_INTAKE} (konektory vstrikovacu); poloha = Vstrikovac_{i}",
              note=f"konektor benzinoveho vstrikovace valce {i} s dratenou pojistkou; u tovarniho LPG vede signal "
                   "pres LPG ECU (prerusovaci svazek) - pri poruse jen na benzin hledat i tam",
              poruchy="Uvolněný nebo zkorodovaný: válec na benzín vynechává. Kontrola: za volnoběhu postupně "
                      "odpojovat - otáčky musí pokaždé klesnout stejně; piny bez zeleného povlaku.",
              voda="pod skrini filtru, kryty")
INJ = [(0.49, 0.12, 0.52), (0.495, 0.045, 0.60), (0.48, 0.035, 0.735), (0.40, 0.03, 0.735), (0.372, 0.0, 0.724),
       (0.372, -0.10, 0.722), (0.372, -0.19, 0.722)]
tube("Svazek_vstrikovace", INJ, 0.0045, note="vetev vstrikovacu podel palivove listy nad konektory")
for i, y in enumerate(CYL_Y, 1):
    start = (0.372, 0.0, 0.724) if i == 1 else (0.372, ZY[i - 1], 0.722)
    mid = [(0.378, 0.05, 0.715)] if i == 1 else []
    tube(f"RM_Vetev_vstrikovace_{i}", [start] + mid + [(0.385, ZY[i - 1], 0.70), (0.393, ZY[i - 1], 0.68),
                                       (0.393, ZY[i - 1], 0.6635)], 0.0025,
         note=f"kratka vetev ke konektoru vstrikovace {i}")
connector("Konektor_ventilu_absorberu", (0.464, -0.176, 0.669), (0, 0, 1), 0.014, 0.012, 0.012, 2, xhint=(1, 0, 0),
          note="konektor ventilu odvetrani absorberu (purge) 2 piny odhad", voda="vpredu vpravo pod skrini filtru")
tube("Svazek_k_ventilu_absorberu", [(0.495, -0.20, 0.50), (0.50, -0.20, 0.62), (0.488, -0.176, 0.657), (0.464, -0.176, 0.659)], 0.003, note="vetev k ventilu absorberu")

# =============================================================================
# Main harness, rear branch, coil branch, clips, firewall grommet, cabin branches
# =============================================================================
TRUNK = [(0.155, 0.519, 0.822), (0.15, 0.47, 0.80), (0.18, 0.45, 0.72), (0.21, 0.43, 0.66), (0.24, 0.42, 0.63), (0.33, 0.27, 0.56), (0.40, 0.20, 0.56), (0.47, 0.14, 0.53),
         (0.49, 0.10, 0.50), (0.49, -0.08, 0.50), (0.49, -0.20, 0.50)]
tube("Svazek_motoru", TRUNK, 0.012,
     note="hlavni kmen svazku motoru v ochranne trubici: ECU -> nad prevodovkou -> pred saci potrubi; vetve ke "
          "snimacum a konektorum; spony na kmeni RM_Spona_svazku_*",
     poruchy="Prodřená izolace o hranu nebo o motor, který se kýve na silentblocích: přerušovaný kontakt, "
             "zhasínání na nerovnostech. Kontrola: projít rukou celou trasu, hledat odřená místa, nalámané vodiče "
             "a utržené spony.")
clips_along("RM_Spona_svazku", TRUNK, (0.12, 0.30, 0.48, 0.66, 0.84), 0.012)
REAR = [(0.24, 0.42, 0.62), (0.21, 0.34, 0.74), (0.15, 0.26, 0.765), (0.10, 0.20, 0.73), (0.065, 0.08, 0.72), (0.09, -0.15, 0.71)]
tube("Svazek_motoru_zadni", REAR, 0.008,
     note="zadni vetev po hlave (civka, lambda sondy); kabely lambda vedou po hlave (renaultbook)",
     poruchy="Kabely nad výfukovými svody: přepálená izolace teplem.")
tube("Svazek_k_civce", [(0.10, 0.20, 0.73), (0.20, 0.20, 0.748), (0.26, 0.16, 0.745), (0.258, 0.128, 0.746),
                        (0.258, 0.1235, 0.737)], 0.004,
     note="vetev ke konektoru civky (Konektor_civky = Zapalovani, stoji svisle na civce); prichazi od +Y mimo "
          "vezicky a kabely VN")

# Earth points of the harness on the front side members (renaultbook list: MAS left, MAR right).
for nm, p, path, side in (
        ("MAS", (0.60, 0.47, 0.44), [(0.24, 0.42, 0.63), (0.42, 0.38, 0.56), (0.55, 0.385, 0.47), (0.598, 0.462, 0.44)],
         "levem"),
        ("MAR", (0.60, -0.47, 0.44), [(0.49, -0.20, 0.50), (0.55, -0.35, 0.47), (0.598, -0.462, 0.44)], "pravem")):
    sgn = 1 if p[1] > 0 else -1
    R = frame((0, -sgn, 0), (0, 0, 1))
    bm = bmesh.new()
    add_ring(bm, 0.0035, 0.009, 0.0, 0.0012, p, R, 16, 0)                      # ring terminal
    add_box(bm, (-0.003, 0.006, 0.0), (0.003, 0.018, 0.0012), p, R, 0)         # terminal tongue
    add_lathe(bm, [(0, -0.010), (0.003, -0.010), (0.003, 0.0012), (0.0058, 0.0012), (0.0058, 0.0062),
                   (0, 0.0062)], p, R, 6, 0, rot=math.pi / 6)                  # M6 bolt, 10 mm head
    finish(f"RM_Kostrici_bod_{nm}", bm, [mat_ground], 2, RB_GND,
           f"kostrici bod {nm} na {side} prednim podelniku (renaultbook seznam kostricich bodu); co presne na nem "
           "konci a misto na podelniku odhad; sroub M6 / klic 10 mm odhad",
           "Zkorodované oko nebo povolený šroub: snímače měří proti špatné kostře = nesmyslné hodnoty, škubání, "
           "zhasínání, hlavně za mokra a v mrazu. Kontrola: povolit, očistit oko i plech do lesku, dotáhnout, "
           "přetřít vazelínou; voltmetrem úbytek mezi minus baterie a bodem při startu pod ~0,2 V.",
           voda="na podelniku za maskou nizko: ostrik z vozovky a voda z masky - koroze")
    tube(f"RM_Kostrici_vodic_{nm}", path, 0.003, mat=mat_ground, level=1, source=RB_GND,
         note=f"kostrici vodic svazku k bodu {nm} (trasa odhad)")

# Main relay, pump relay and fuses (engine compartment fuse box left next to the battery; fuseandrelay).
for nm, xy, txt, por in (
        ("Rele_hlavni_Er5", (0.30, 0.46), "hlavni rele rizeni motoru Er5 (35 A); jisti ho pojistka Ef11 25 A",
         "Vadné hlavní relé: motor náhle zhasne, kontrolka, vše se vrátí po chvíli; ECU bez napájení. Kontrola: "
         "prohodit za stejný typ z jiné pozice a zkusit; kontakty patice bez koroze."),
        ("Rele_cerpadla_Er3", (0.34, 0.46), "rele palivoveho cerpadla Er3 (20 A)",
         "Vadné relé čerpadla: na benzín motor zhasne nebo nejde, na LPG může jet. Kontrola: po zapnutí "
         "klíčku poslouchat bzučení čerpadla 1-2 s; prohodit relé.")):
    bm = bmesh.new()
    add_box(bm, (xy[0], xy[1], 0.68), (xy[0] + 0.03, xy[1] + 0.03, 0.71), (0, 0, 0), I3, 0)
    add_box(bm, (xy[0] + 0.012, xy[1] - 0.002, 0.700), (xy[0] + 0.018, xy[1], 0.708), (0, 0, 0), I3, 0)  # pull tab
    finish(nm, bm, [mat_relay], 2, FUSE,
           txt + "; v pojistkove skrini v motorovem prostoru vlevo vedle baterie pod plastovym vikem (fuseandrelay)"
           + POLOHA, por, voda="pod vikem pojistkove skrine vlevo vpredu: voda pod vikem pri myti a snehu")
for nm, x, txt in (("Pojistka_Ef11", 0.38, "pojistka 25 A hlavniho rele (Ef11)"),
                   ("Pojistka_Ef13", 0.39, "pojistka 15 A systemu rizeni motoru (Ef13)")):
    bm = bmesh.new()
    add_box(bm, (x, 0.50, 0.68), (x + 0.006, 0.52, 0.70), (0, 0, 0), I3, 0)
    finish(nm, bm, [mat_pin], 2, FUSE, txt + POLOHA,
           "Spálená pojistka: motor nejde nebo zhasne. Kontrola: vytáhnout kleštičkami z víka a podívat se na drátek.")

# Firewall grommet: lathe along X through the bulkhead (front face X = -0.58).
GR = Vector((-0.58, 0.64, 0.75))
bm = bmesh.new()
add_lathe(bm, [(0, -0.020), (0.030, -0.020), (0.030, -0.012), (0.022, -0.012), (0.022, 0.0), (0.031, 0.0),
               (0.031, 0.006), (0.022, 0.006), (0.013, 0.034), (0, 0.034)], GR, frame((1, 0, 0)), 24, 0)
finish("Prochodka_prepazky", bm, [mat_rubber], 1, ODHAD,
       "pryzova pruchodka svazku prepazkou do kabiny s manzetou na strane motoru" + POLOHA,
       "Zatékání vody kolem průchodky (sesunutá nebo zpuchřelá manžeta) na konektory pod palubní deskou "
       "a mokrý koberec u spolujezdce. Kontrola: manžeta nasazená po celém obvodu, koberec suchý.",
       voda="na prepazce pod prostorem stiracu: sem tece voda z celniho skla")
tube("Svazek_do_kabiny", [(0.235, 0.519, 0.822), (0.20, 0.46, 0.79), (0.17, 0.42, 0.76), (0.15, 0.40, 0.745), (0.0, 0.38, 0.76),
                          (-0.25, 0.50, 0.78), (-0.45, 0.60, 0.76), (-0.56, 0.64, 0.75), (-0.60, 0.64, 0.75)], 0.010, note="svazek ECU -> prepazka -> kabina (pedal, OBD, imobilizer, "
                                                            "palubni pojistky)")
# Accelerator pedal module (OE 180022703R): connector on top of the module near the firewall (InterierSvetla L3).
tube("Svazek_pedal_plynu", [(-0.60, 0.64, 0.75), (-0.65, 0.60, 0.86), (-0.665, 0.45, 0.865), (-0.70, 0.28, 0.82),
                            (-0.69, 0.28, 0.71), (-0.65, 0.285, 0.69), (-0.638, 0.29, 0.688)], 0.004,
     note="k modulu pedalu plynu (Interier Pedal_plynu): pres pedalovy blok a pedaly, pak dolu ke konektoru na "
          "horni strane modulu; dva potenciometry polohy pedalu",
     poruchy="Vadný potenciometr pedálu nebo konektor: plyn nereaguje, nouzový režim, chyby P2135/P2138. "
             "Kontrola: konektor na modulu pedálu; diagnostikou obě dráhy pedálu plynule.")
connector("Konektor_pedal_plynu", (-0.63, 0.29, 0.672), (0, 0, -1), 0.022, 0.014, 0.016, 6, xhint=(1, 0, 0), level=2,
          source=f"{HELLA_PEDAL} (Hella 6PV 009 978-821, Logan II, 6 pinu); poloha na modulu pedalu OE 180022703R "
                 "podle InterierSvetla L3 (katalog)",
          note="konektor modulu pedalu plynu nahore na modulu u prepazky (2 potenciometry: 2 x napajeni, 2 x kostra, "
               "2 x signal = 6 pinu)",
          poruchy=CONN_PORUCHY, voda="v kabine nahore u prepazky: voda zatekla pruchodkou nebo z vetrani steka po prepazce")
tube("Svazek_OBD", [(-0.60, 0.64, 0.75), (-0.65, 0.60, 0.85), (-0.70, 0.40, 0.875), (-0.70, 0.0, 0.862),
                    (-0.71, -0.26, 0.76), (-0.74, -0.30, 0.60), (-0.95, -0.30, 0.56), (-1.04, -0.30, 0.565),
                    (-1.06, -0.30, 0.575)], 0.004, source=f"bod OBD: {KLAVKARR}; trasa odhad",
     note="k OBD_zasuvka (Interier, 16 pinu SAE J1962) dole v odkladaci schrance spolujezdce pod krytkou (klavkarr); "
          "vede za palubni deskou nad pedaly mezi prepazkou a deskou, zespodu do zasuvky; svazek nese +12 V (pin 16), "
          "kostry (4, 5) a diagnosticke linky (CAN 6/14, pripadne K 7) - standard EOBD, obsazeni pinu na tomto aute "
          "neovereno; trasa odhad",
     poruchy="Adaptér nekomunikuje: spálená pojistka zásuvky (v kabině), vytržené vodiče za zásuvkou. "
             "Kontrola: na pinu 16 proti 4 má být 12 V.")
tube("Svazek_palivove_cerpadlo", [(-0.60, 0.64, 0.75), (-0.63, 0.67, 0.70), (-0.75, 0.67, 0.40), (-1.0, 0.675, 0.246),
                                  (-1.75, 0.675, 0.246), (-1.84, 0.55, 0.40), (-1.95, 0.35, 0.41), (-2.05, 0.205, 0.405)],
     0.004, note="napajeni cerpadla z rele Er3: pod kobercem podel leveho prahu vedle kolejnice sedadla, pod sedak "
                 "k modulu v nadrzi (trasa odhad)")
connector("Konektor_palivove_cerpadlo", (-2.05, 0.19, 0.396), (0, 0, -1), 0.028, 0.016, 0.014, 4, xhint=(1, 0, 0),
          source=RB_TANK, note="konektor modulu cerpadla pod sedakem (renaultbook: pri demontazi nadrze se odpojuje); "
                               "4 piny (cerpadlo + plovak) odhad",
          poruchy=CONN_PORUCHY + " U čerpadla navíc: zkorodovaný konektor = čerpadlo běží pomaleji, motor bez výkonu.",
          voda="pod sedakem zadni lavice: suchy, pokud netece podlahou")

# =============================================================================
# checks, save, clash check against the assembled car, renders
# =============================================================================
objs = list(col.objects)
counts = {}
for o in objs:
    counts[o["level"]] = counts.get(o["level"], 0) + 1
print("RIZENI_MOTORU L3 objektu", len(objs), "podle urovne", dict(sorted(counts.items())))

c.save(os.path.join(ROOT, "parts", "RizeniMotoru_L3.blend"))
OWN = {o.name for o in objs}

# --- append the rest of the car (only for the clash check and render context; nothing is saved) ---
CAR = os.path.join(ROOT, "dacia-logan.blend")
with bpy.data.libraries.load(CAR) as (src, dst):
    dst.objects = [n for n in src.objects if n not in OWN]
import glob  # noqa: E402
for f in sorted(glob.glob(os.path.join(ROOT, "parts", "*_L3.blend"))):
    if os.path.basename(f) == "RizeniMotoru_L3.blend":
        continue
    with bpy.data.libraries.load(f) as (src2, dst2):
        dst2.objects = list(src2.objects)
    newer = [o for o in dst2.objects if o is not None and o.type in {"MESH", "CURVE"} and o.get("system") != S]
    systems = {o.get("system") for o in newer}
    dst.objects = [o for o in dst.objects if o is not None and o.get("system") not in systems] + newer
    print("KONTEXT z", os.path.basename(f), sorted(s for s in systems if s))
ctx = c.collection("Kontext")
grey = c.material("Kontext_seda", (0.62, 0.62, 0.62, 1.0))
others = []
for o in dst.objects:
    if o is None or o.type not in {"MESH", "CURVE"}:
        continue
    if o.get("system") == S:           # the old L2 copies of this system
        continue
    ctx.objects.link(o)
    others.append(o)

dg = bpy.context.evaluated_depsgraph_get()


def world_bvh(o):
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world
    vs = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    if not vs or not polys:
        return None, None
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    return BVHTree.FromPolygons(vs, polys), (lo, hi)


mine = {o.name: world_bvh(o) for o in objs}
theirs = {o.name: world_bvh(o) for o in others}
lines = []
for a, (ta, ba) in sorted(mine.items()):
    if ta is None:
        continue
    for b, (tb, bb) in theirs.items():
        if tb is None or any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
            continue
        hits = ta.overlap(tb)
        if hits:
            lines.append(f"{a} x {b} ({bpy.data.objects[b].get('system', '?')}): {len(hits)} prusecik(u)")
own_lines = []
names = sorted(n for n in mine if mine[n][0] is not None)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        (ta, ba), (tb, bb) = mine[a], mine[b]
        if any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
            continue
        if ta.overlap(tb):
            own_lines.append(f"{a} x {b}")
out_dir = os.path.join(ROOT, "mereni", "L3_RizeniMotoru")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "kolize.txt"), "w", encoding="utf-8") as f:
    f.write("# Kolize Rizeni_motoru L3 s ostatnimi systemy (BVH, dacia-logan.blend)\n")
    f.write("\n".join(lines) + "\n\n# Uvnitr baliku (zamerne: konektor v zasuvce, kabel ve snimaci)\n")
    f.write("\n".join(own_lines) + "\n")
print("KOLIZE s ostatnimi:", len(lines))
for ln in lines:
    print("KOLIZE", ln)

# --- renders: own parts in colour, the rest of the car grey ---------------------------------
for o in others:
    if o.data is not None:
        o.data.materials.clear()
        o.data.materials.append(grey)
scene = bpy.context.scene
try:
    scene.render.engine = "BLENDER_WORKBENCH"
except TypeError:
    pass
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_cavity = True


def render_view(fname, centre, dist, view, lens=35, size=1200, hide_sys=(), hide_names=(), show_only=None,
                hide_own=()):
    hidden = []
    for o in objs:
        if o.name.startswith(tuple(hide_own)) and not o.hide_render:
            o.hide_render = True
            hidden.append(o)
    for o in others:
        hide = (o.get("system") in hide_sys or o.name in hide_names
                or (show_only is not None and o.name not in show_only))
        if hide and not o.hide_render:
            o.hide_render = True
            hidden.append(o)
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
    scene.render.filepath = os.path.join(ROOT, "renders", fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for o in hidden:
        o.hide_render = False


BODY = ("Karoserie", "Skla", "Osvetleni", "Kola", "Predni_naprava", "Brzdy", "Rizeni")
AIR = {"Vzduchovy_filtr_skrin", "Vzduchovy_filtr_vlozka", "Sani_snorchl", "Vzduchovy_filtr_vystup", "Kapota",
       "Sani_vstup_mrizka", "Palubni_deska"}
render_view("RizeniMotoru_L3.png", (0.15, 0.15, 0.58), 1.9, (1.0, -0.7, 1.0), hide_sys=BODY, hide_names=AIR)
render_view("RizeniMotoru_L3_PMH.png", (0.32, 0.13, 0.53), 0.40, (0.55, 0.9, 0.75), hide_sys=BODY,
            hide_names=AIR | {"Prevodovka_JH3", "Ulozeni_prevodovky_leve", "Baterie", "Baterie_drzak",
                              "Pojistkova_skrin_motor", "Pojistkova_skrin_motor_viko", "Kostrici_pasek_prevodovka",
                              "Kostrici_pasek_motor", "Zapalovaci_civka", "Lanko_spojky", "Vidlicka_spojky",
                              "Hadice_horni"},
            hide_own=("Skrtici_klapka", "RM_Tesneni_skrtici", "RM_Sroub_skrtici", "Konektor_skrtici",
                      "Svazek_k_skrtici", "ECU", "RM_ECU", "Konektor_ECU", "Rele_", "Pojistka_", "Svazek_do_kabiny",
                      "RM_Kostrici_vodic_MAS", "Svazek_k_rychlosti"))
render_view("RizeniMotoru_L3_klepani.png", (0.35, -0.03, 0.45), 0.40, (1.0, 0.15, 0.25), hide_sys=BODY,
            hide_names=AIR | {"Sani_plenum", "Chladic", "Ventilator", "Ventilator_kryt", "Alternator",
                              "Remen_prislusenstvi"} | {f"Sani_rameno_{i}" for i in range(1, 5)})
render_view("RizeniMotoru_L3_sani.png", (0.43, 0.02, 0.66), 0.45, (0.8, -0.6, 1.0), hide_sys=BODY, hide_names=AIR)
render_view("RizeniMotoru_L3_ECU.png", (0.20, 0.52, 0.66), 0.75, (0.7, -0.5, 0.8), hide_sys=BODY, hide_names=AIR)
render_view("RizeniMotoru_L3_lambda.png", (0.06, -0.06, 0.55), 0.55, (-1.0, -0.45, 0.55), hide_sys=BODY,
            hide_names=AIR | {"Tepelny_stit_svodu", "Hadice_topeni_privod", "Hadice_topeni_odvod",
                              "Hadice_podtlak_posilovac", "Tahlo_motoru_zadni"})
render_view("RizeniMotoru_L3_kabina.png", (-0.82, 0.12, 0.64), 1.25, (-0.55, -0.75, 0.9), hide_sys=BODY,
            hide_names=AIR | {"Stredova_konzola"},
            show_only={o.name for o in others if o.get("system") == "Interier"
                       and o.name.split(".")[0] not in {"Stredova_konzola", "Palubni_deska", "Volant", "Sloupek_rizeni"}})
print("RIZENI_MOTORU L3 OK")
