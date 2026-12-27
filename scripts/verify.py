"""Checking model parts against the photos (L4). System python (numpy, cv2, PIL) + Blender for renders.

Cameras: cameras/poses.json (8 engine-bay photos, solved together, see status/L4_Photos.md) and cameras/poses_extra.json
(cameras added with `pose`). Pixels are in the upright photo (after EXIF rotation), full resolution.

  python scripts/verify.py photos                       list photos with index, size and whether they have a camera
  python scripts/verify.py grid KEY [x0 y0 x1 y1]       crop with a pixel grid -> cameras/grid/  (read it to pick pixels)
  python scripts/verify.py render KEY [--module M] [--only A,B] [--hide A,B] [--hood] [--crop x0 y0 x1 y1] [--tag T]
        render the model from the photo's camera (after applying scripts/M.py apply() on top of dacia-logan.blend),
        compose: left = photo with red model edges, right = 50 % blend -> cameras/verification/<T>_<KEY>.jpg
        --only: object name prefixes or collection names to render (others hidden); --hood keeps the bonnet.
  python scripts/verify.py project KEY SPEC [SPEC...]  pixel of model points (SPEC: Obj, Obj@fx,fy,fz or x,y,z)
  python scripts/verify.py tri KEY:u,v KEY:u,v [...]   3D point seen in 2+ photos (least-squares ray intersection)
  python scripts/verify.py ray KEY u v Z               3D point where the pixel's ray crosses the height Z
  python scripts/verify.py pose KEY [--f F] SPEC:u,v SPEC:u,v ...   (>= 4 points, better 6+)
        solve a camera for another photo from model points you trust (body, wheels, struts...), writes
        cameras/poses_extra.json and prints the error of each point. Default f = 2540 px (lens of the engine-bay fit).
  python scripts/verify.py bbox [--module M]           refresh cameras/bbox.json (optionally after a module)

Module (your area): scripts/L4_<Area>.py with apply(); it changes the parts of its area only, records in each changed
object o["level"] = 4, o["source"], o["Photo_L4"] (what and from which photo). Photos_L4.apply() runs all L4_*.py.
"""
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = os.path.join(ROOT, "cameras")
PHOTOS = sorted(glob.glob(os.path.join(ROOT, "photos", "*.jpg")))
BLENDER = r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def poses():
    p = {}
    for f in ("poses.json", "poses_extra.json"):
        fp = os.path.join(K, f)
        if os.path.exists(fp):
            p.update(json.load(open(fp, encoding="utf8")))
    return p


def photo(i):
    from PIL import Image, ImageOps
    return ImageOps.exif_transpose(Image.open(PHOTOS[int(i)])).convert("RGB")


def cam_np(pose):
    import numpy as np
    Rb = np.array(pose["rot"])
    R = (Rb @ np.diag([1, -1, -1])).T          # world -> opencv camera
    return R, np.array(pose["loc"], float), pose["f"], pose["w"], pose["h"]


def project(pose, X):
    import numpy as np
    R, C, f, w, h = cam_np(pose)
    p = R @ (np.array(X, float) - C)
    if p[2] <= 0:
        return None
    return f * p[0] / p[2] + w / 2, f * p[1] / p[2] + h / 2


def ray(pose, u, v):
    import numpy as np
    R, C, f, w, h = cam_np(pose)
    d = R.T @ np.array([(u - w / 2) / f, (v - h / 2) / f, 1.0])
    return C, d / np.linalg.norm(d)


def bbox():
    return json.load(open(os.path.join(K, "bbox.json"), encoding="utf8"))


def point(spec, bb=None):
    import Photo_cameras as kf
    return kf.point(spec, bb or bbox())


def run_blender(args):
    cmd = [BLENDER, "-b", os.path.join(ROOT, "dacia-logan.blend"), "--python",
           os.path.join(ROOT, "scripts", "verify_blender.py"), "--"] + args
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf8", errors="replace")
    errs = [l for l in (r.stdout + r.stderr).splitlines() if "Error" in l or "Traceback" in l or l.startswith("VERIFICATION")]
    for l in errs:
        print(l)
    return r


def main(a):
    import numpy as np
    cmd = a[0]
    if cmd == "photos":
        P = poses()
        for i, p in enumerate(PHOTOS):
            im = photo(i)
            print(f"{i:02d} {os.path.basename(p)} {im.width}x{im.height} {'CAMERA' if f'{i:02d}' in P else ''}")
    elif cmd == "grid":
        import Photo_cameras as kf
        kf.grid(int(a[1]), list(map(int, a[2:6])) if len(a) >= 6 else None)
    elif cmd == "project":
        P = poses()[a[1]]
        for s in a[2:]:
            uv = project(P, point(s))
            print(s, None if uv is None else (round(uv[0]), round(uv[1])))
    elif cmd == "tri":
        P = poses()
        A = np.zeros((3, 3)); b = np.zeros(3); rays = []
        for t in a[1:]:
            k, uv = t.split(":")
            u, v = map(float, uv.split(","))
            o, d = ray(P[k], u, v); rays.append((o, d))
            M = np.eye(3) - np.outer(d, d); A += M; b += M @ o
        X = np.linalg.solve(A, b)
        miss = [np.linalg.norm((np.eye(3) - np.outer(d, d)) @ (X - o)) for o, d in rays]
        print("bod", np.round(X, 3).tolist(), " ray deviation cm", [round(m * 100, 1) for m in miss])
    elif cmd == "ray":
        o, d = ray(poses()[a[1]], float(a[2]), float(a[3]))
        z = float(a[4]); t = (z - o[2]) / d[2]
        print("bod", np.round(o + t * d, 3).tolist())
    elif cmd == "pose":
        import cv2
        key = a[1]; rest = a[2:]; f = 2540.0
        if rest and rest[0] == "--f":
            f = float(rest[1]); rest = rest[2:]
        im = photo(int(key)); w, h = im.width, im.height
        bb = bbox(); X = []; U = []; names = []
        for t in rest:
            s, uv = t.rsplit(":", 1)
            X.append(point(s, bb)); U.append(list(map(float, uv.split(",")))); names.append(s)
        X = np.array(X, float); U = np.array(U, float)
        Km = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]])
        best = None
        for flag in (cv2.SOLVEPNP_SQPNP, cv2.SOLVEPNP_ITERATIVE, cv2.SOLVEPNP_EPNP):
            try:
                ok, r, t = cv2.solvePnP(X, U, Km, None, flags=flag)
            except cv2.error:
                continue
            if not ok:
                continue
            ok, r, t = cv2.solvePnP(X, U, Km, None, r, t, True)
            pr, _ = cv2.projectPoints(X, r, t, Km, None)
            e = np.linalg.norm(pr.reshape(-1, 2) - U, axis=1)
            R, _ = cv2.Rodrigues(r)
            if (R @ X.T + t)[2].min() > 0 and (best is None or e.mean() < best[0]):
                best = (e.mean(), R, t, e)
        if best is None:
            print("no solution found"); return
        _, R, t, e = best
        C = (-R.T @ t).ravel()
        Rb = R.T @ np.diag([1, -1, -1])
        fp = os.path.join(K, "poses_extra.json")
        ex = json.load(open(fp, encoding="utf8")) if os.path.exists(fp) else {}
        ex[key] = {"kind": "fit", "w": w, "h": h, "f": f, "err_px": float(e.mean()), "loc": C.tolist(), "rot": Rb.tolist(),
                   "note": "verify.py pose: " + ", ".join(names)}
        json.dump(ex, open(fp, "w", encoding="utf8"), indent=1)
        print("camera", key, "poloha", np.round(C, 3).tolist(), "mean px", round(float(e.mean()), 1))
        for n, v in zip(names, e):
            print(f"  {n:45s} {v:6.1f} px")
    elif cmd == "render":
        key = a[1]; opts = a[2:]
        tag = "model"; crop = None; args = [key, "--out", os.path.join(K, "verification")]
        i = 0
        while i < len(opts):
            o = opts[i]
            if o in ("--module", "--only", "--hide"):
                args += [o, opts[i + 1]]
                if o == "--module":
                    tag = opts[i + 1]
                i += 2
            elif o == "--hood":
                args.append(o); i += 1
            elif o == "--tag":
                tag = opts[i + 1]; i += 2
            elif o == "--crop":
                crop = list(map(int, opts[i + 1:i + 5])); i += 5
            else:
                i += 1
        P = poses()[key]
        tmp = os.path.join(K, "verification", f"_render_{tag}_{key}_{os.getpid()}.png")
        args += ["--pose", json.dumps(P), "--file", tmp]
        os.makedirs(os.path.join(K, "verification"), exist_ok=True)
        run_blender(args)
        from PIL import Image, ImageFilter
        ph = photo(int(key))
        rd = Image.open(tmp).convert("RGB").resize(ph.size)
        os.remove(tmp)
        if crop:
            ph, rd = ph.crop(crop), rd.crop(crop)
        ed = rd.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 30 else 0)
        ov = ph.copy(); ov.paste(Image.new("RGB", ph.size, (255, 30, 30)), mask=ed)
        sc = 900 / ph.height
        tiles = [im.resize((int(im.width * sc), 900)) for im in (ov, Image.blend(ph, rd, 0.5))]
        out = Image.new("RGB", (tiles[0].width * 2 + 10, 900), "white")
        out.paste(tiles[0], (0, 0)); out.paste(tiles[1], (tiles[0].width + 10, 0))
        fn = os.path.join(K, "verification", f"{tag}_{key}.jpg")
        out.save(fn, quality=85)
        print("saved", fn)
    elif cmd == "bbox":
        args = ["--bbox", os.path.join(K, "bbox.json")]
        if len(a) > 2 and a[1] == "--module":
            args = ["--bbox", os.path.join(K, f"bbox_{a[2]}.json"), "--module", a[2]]
            print("warning: writing cameras/bbox_" + a[2] + ".json (the shared cameras/bbox.json is not changed)")
        run_blender(args)
        print("bbox done")
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:] or ["help"])
