"""Cameras placed where the photos in photos/ were taken, and a check of the model against them.

cameras/photos.json holds, per photo, landmarks picked in the photo:
  "fit":   [["<point>", u, v], ...]   points the camera is solved from (body, strut tops, lamps...)
  "check": [["<point>", u, v], ...]   points only measured: how far the model part is from the photo
  "manual": {"loc": [x,y,z], "target": [x,y,z], "lens": 26}   instead of fit, for close-ups
u, v are pixels in the upright photo (after EXIF rotation, full 4000 x 3000 or 3000 x 4000).
<point> is "Object" (bounding-box centre), "Object@fx,fy,fz" (fractions of the bounding box,
0 = min, 1 = max, in X forward, Y left, Z up) or "x,y,z" in metres.

Steps (PowerShell, from the project folder; B = path to blender.exe):
  & $B -b dacia-logan.blend --python scripts\\Photo_cameras.py -- bbox     -> cameras/bbox.json
  python scripts\\Photo_cameras.py fit                                     -> cameras/poses.json
  & $B -b dacia-logan.blend --python scripts\\Photo_cameras.py -- cams     -> cameras Photo_NN in the
        collection Photo_cameras (photo as camera background), renders cameras/render/NN.png
  python scripts\\Photo_cameras.py compare                                 -> cameras/comparison/NN.jpg,
        cameras/CHECK.md (reprojection error of each check point, in px and cm)
Helper for picking pixels:  python scripts\\Photo_cameras.py grid NN [x0 y0 x1 y1]  -> cameras/grid/NN*.jpg
"""
import glob
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = os.path.join(ROOT, "cameras")
PHOTOS = sorted(glob.glob(os.path.join(ROOT, "photos", "*.jpg")))
HIDE = ("Bonnet",)     # photos are taken with the bonnet open


def load(name, default=None):
    p = os.path.join(K, name)
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf8") as f:
        return json.load(f)


def dump(name, data):
    os.makedirs(K, exist_ok=True)
    with open(os.path.join(K, name), "w", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def point(spec, bb):
    spec = spec.strip()
    if "@" in spec:
        name, fr = spec.split("@")
        fr = [float(v) for v in fr.split(",")]
    elif spec.replace(",", "").replace(".", "").replace("-", "").replace(" ", "").isdigit():
        return [float(v) for v in spec.split(",")]
    else:
        name, fr = spec, [0.5, 0.5, 0.5]
    if name not in bb:
        raise KeyError(f"unknown object {name}")
    lo, hi = bb[name]
    return [lo[i] + fr[i] * (hi[i] - lo[i]) for i in range(3)]


def photo_size(i):
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(PHOTOS[i]))
    return im.size


# ------------------------------------------------------------------ fit (system python + OpenCV)
def fit():
    import cv2
    import numpy as np
    bb = load("bbox.json")
    cfg = load("photos.json", {})
    out = {}
    for key, c in sorted(cfg.items()):
        i = int(key)
        w, h = photo_size(i)
        if "manual" in c:
            out[key] = dict(c["manual"], w=w, h=h, kind="manual")
            continue
        pts = c.get("fit", [])
        if len(pts) < 4:
            print(key, "too few points", len(pts))
            continue
        X = np.array([point(p[0], bb) for p in pts], dtype=np.float64)
        U = np.array([[p[1], p[2]] for p in pts], dtype=np.float64)
        best = None
        for f in np.linspace(0.45 * w, 1.6 * w, 116):
            Km = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]])
            flag = cv2.SOLVEPNP_ITERATIVE if len(pts) >= 6 else cv2.SOLVEPNP_SQPNP
            ok, r, t = cv2.solvePnP(X, U, Km, None, flags=flag)
            if not ok:
                continue
            pr, _ = cv2.projectPoints(X, r, t, Km, None)
            err = float(np.sqrt(((pr.reshape(-1, 2) - U) ** 2).sum(1)).mean())
            R, _ = cv2.Rodrigues(r)
            if (R @ X.T + t)[2].min() <= 0:
                continue
            if best is None or err < best[0]:
                best = (err, f, r, t)
        if c.get("f"):
            f = float(c["f"])
            Km = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]])
            ok, r, t = cv2.solvePnP(X, U, Km, None)
            pr, _ = cv2.projectPoints(X, r, t, Km, None)
            best = (float(np.sqrt(((pr.reshape(-1, 2) - U) ** 2).sum(1)).mean()), f, r, t)
        err, f, r, t = best
        R, _ = cv2.Rodrigues(r)
        loc = (-R.T @ t).ravel()
        # Blender camera: world rotation = R^T * diag(1,-1,-1)
        Rb = R.T @ np.diag([1, -1, -1])
        out[key] = {"kind": "fit", "w": w, "h": h, "f": f, "err_px": err, "loc": loc.tolist(),
                    "rot": Rb.tolist()}
        print(f"{key}: f={f:.0f}px error {err:.1f}px position {np.round(loc, 2)}")
    dump("poses.json", out)


def project(pose, X):
    """World point -> pixel for a pose from poses.json (fit kind)."""
    import numpy as np
    Rb = np.array(pose["rot"])
    R = (Rb @ np.diag([1, -1, -1])).T
    p = R @ (np.array(X) - np.array(pose["loc"]))
    if p[2] <= 0:
        return None, p[2]
    return (pose["f"] * p[0] / p[2] + pose["w"] / 2, pose["f"] * p[1] / p[2] + pose["h"] / 2), p[2]


# ------------------------------------------------------------------ compare (system python + PIL)
def compare():
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    bb = load("bbox.json")
    cfg = load("photos.json", {})
    poses = load("poses.json", {})
    os.makedirs(os.path.join(K, "comparison"), exist_ok=True)
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        font = None
    lines = ["# Check of the model against photos", "",
             "Generated by the script `scripts/Photo_cameras.py compare`. The camera is solved from the `fit` "
             "points; the `check` points are only measured.",
             "The deviation in cm is converted from pixels at the point's distance from the camera (only across "
             "the line of sight).", "",
             "| Photo | Camera | Point | Deviation px | Deviation cm | Note |", "| --- | --- | --- | --- | --- | --- |"]
    for key, pose in sorted(poses.items()):
        i = int(key)
        ph = ImageOps.exif_transpose(Image.open(PHOTOS[i])).convert("RGB")
        rp = os.path.join(K, "render", f"{key}.png")
        if not os.path.exists(rp):
            continue
        rd = Image.open(rp).convert("RGB").resize(ph.size)
        mix = Image.blend(ph, rd, 0.5)
        sc = 900 / ph.height
        tiles = [im.resize((int(im.width * sc), 900)) for im in (ph, rd, mix)]
        canvas = Image.new("RGB", (sum(t.width for t in tiles) + 20, 940), "white")
        x = 0
        for t in tiles:
            canvas.paste(t, (x, 40))
            x += t.width + 10
        d = ImageDraw.Draw(canvas)
        name = os.path.basename(PHOTOS[i])
        d.text((8, 8), f"{key} {name}  |  render from camera Photo_{key}  |  blend (green = photo, red = model)",
               fill="black", font=font)
        c = cfg.get(key, {})
        offs = [0, tiles[0].width + 10, tiles[0].width + tiles[1].width + 20]
        for group, col in (("fit", (0, 160, 255)), ("check", (255, 140, 0))):
            for spec, u, v in c.get(group, []):
                if pose["kind"] != "fit":
                    continue
                X = point(spec, bb)
                pr, depth = project(pose, X)
                for o in (offs[0], offs[2]):
                    d.ellipse((o + u * sc - 6, 40 + v * sc - 6, o + u * sc + 6, 40 + v * sc + 6), outline=(0, 200, 0), width=3)
                    if pr:
                        d.line((o + u * sc, 40 + v * sc, o + pr[0] * sc, 40 + pr[1] * sc), fill=(255, 0, 0), width=2)
                        d.rectangle((o + pr[0] * sc - 4, 40 + pr[1] * sc - 4, o + pr[0] * sc + 4, 40 + pr[1] * sc + 4),
                                    outline=(255, 0, 0), width=2)
                if pr and group == "check":
                    e = math.hypot(pr[0] - u, pr[1] - v)
                    cm = e * depth / pose["f"] * 100
                    flag = "**matches**" if cm < 4 else ("ok" if cm < 8 else "**DIFFERENCE**")
                    lines.append(f"| {key} | fit {pose['err_px']:.0f}px | `{spec}` | {e:.0f} | {cm:.1f} | {flag} |")
        canvas.save(os.path.join(K, "comparison", f"{key}.jpg"), quality=85)
        if pose["kind"] == "manual":
            lines.append(f"| {key} | manual | – | – | – | detail, visual only |")
    with open(os.path.join(K, "CHECK.md"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print("done", len(poses))


def grid(i, box=None):
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    im = ImageOps.exif_transpose(Image.open(PHOTOS[i])).convert("RGB")
    x0, y0, x1, y1 = box or (0, 0, im.width, im.height)
    crop = im.crop((x0, y0, x1, y1))
    sc = 1400 / max(crop.size)
    crop = crop.resize((int(crop.width * sc), int(crop.height * sc)))
    d = ImageDraw.Draw(crop)
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = None
    step = 100 if (x1 - x0) <= 1600 else 250
    for gx in range((x0 // step + 1) * step, x1, step):
        X = (gx - x0) * sc
        d.line((X, 0, X, crop.height), fill=(255, 255, 0) if gx % (step * 4) else (255, 0, 0), width=1)
        d.text((X + 2, 2), str(gx), fill=(255, 255, 0), font=font)
    for gy in range((y0 // step + 1) * step, y1, step):
        Y = (gy - y0) * sc
        d.line((0, Y, crop.width, Y), fill=(255, 255, 0) if gy % (step * 4) else (255, 0, 0), width=1)
        d.text((2, Y + 2), str(gy), fill=(255, 255, 0), font=font)
    os.makedirs(os.path.join(K, "grid"), exist_ok=True)
    out = os.path.join(K, "grid", f"{i:02d}_{x0}_{y0}.jpg")
    crop.save(out, quality=85)
    print(out)


# ------------------------------------------------------------------ Blender parts
def blender_main(args):
    import bpy
    from mathutils import Matrix, Vector
    mode = args[0]
    if mode == "bbox":
        bb = {}
        for o in bpy.data.objects:
            if o.type not in ("MESH", "CURVE") or o.name.startswith("Photo_"):
                continue
            ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
            bb[o.name] = [[min(w[i] for w in ws) for i in range(3)], [max(w[i] for w in ws) for i in range(3)]]
        dump("bbox.json", bb)
        print("BBOX", len(bb))
        return
    if mode == "cams":
        poses = load("poses.json", {})
        only = [a for a in args[1:] if not a.startswith("--")] or None
        sc = bpy.context.scene
        col = bpy.data.collections.get("Photo_cameras") or bpy.data.collections.new("Photo_cameras")
        if col.name not in sc.collection.children:
            sc.collection.children.link(col)
        for o in bpy.data.objects:
            if any(o.name.startswith(h) for h in HIDE):
                o.hide_render = True
        sc.render.engine = "BLENDER_WORKBENCH"
        sc.display.shading.color_type = "MATERIAL"
        sc.display.shading.show_cavity = True
        os.makedirs(os.path.join(K, "render"), exist_ok=True)
        for key, p in sorted(poses.items()):
            name = f"Photo_{key}"
            cam = bpy.data.objects.get(name)
            if cam is None:
                cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
                col.objects.link(cam)
            w, h = p["w"], p["h"]
            cam.data.sensor_fit = "HORIZONTAL" if w >= h else "VERTICAL"
            cam.data.sensor_width = 36
            cam.data.sensor_height = 36
            if p["kind"] == "fit":
                cam.data.lens = p["f"] * 36 / max(w, h)
                R = Matrix(p["rot"])
                cam.matrix_world = Matrix.Translation(p["loc"]) @ R.to_4x4()
            else:
                cam.data.lens = p.get("lens", 26)
                cam.location = p["loc"]
                cam.rotation_euler = (Vector(p["target"]) - Vector(p["loc"])).to_track_quat("-Z", "Y").to_euler()
            cam.data.clip_start = 0.02
            cam["Photo"] = os.path.basename(PHOTOS[int(key)])
            cam.data.show_background_images = True
            img = bpy.data.images.load(PHOTOS[int(key)], check_existing=True)
            if not cam.data.background_images:
                cam.data.background_images.new()
            bg = cam.data.background_images[0]
            bg.image = img
            bg.alpha = 0.5
            bg.display_depth = "FRONT"
            if only and key not in only:
                continue
            sc.camera = cam
            sc.render.resolution_x, sc.render.resolution_y = (w // 4, h // 4)
            sc.render.filepath = os.path.join(K, "render", f"{key}.png")
            bpy.ops.render.render(write_still=True)
        for o in bpy.data.objects:
            if any(o.name.startswith(h) for h in HIDE):
                o.hide_render = False
        if "--save" in args:
            bpy.ops.wm.save_mainfile()
        print("CAMS", len(poses))


if __name__ == "__main__":
    if "bpy" in sys.modules or "--" in sys.argv:
        blender_main(sys.argv[sys.argv.index("--") + 1:])
    else:
        cmd = sys.argv[1]
        if cmd == "fit":
            fit()
        elif cmd == "compare":
            compare()
        elif cmd == "grid":
            grid(int(sys.argv[2]), [int(v) for v in sys.argv[3:7]] if len(sys.argv) > 6 else None)
