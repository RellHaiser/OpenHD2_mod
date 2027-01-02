"""catalog_render.py [ROOT] : textured catalog pictures of the models in mods/.

Weapons: side, three-quarter, first person. Static guns and vehicles: side and three-quarter.
Writes docs/catalog/<key>_{side,quarter,hands}.jpg and the small copies *_sm.jpg.
ROOT is the repository. Needs numpy and Pillow.
"""
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import catalog as C
import hands as HD
import hd2_4ds as h4
import weapon_kit as wk

ROOT = (Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else HERE.parent).resolve()
C.ROOT, C.MODS, C.DOCS, C.CATALOG = ROOT, ROOT / "mods", ROOT / "docs", ROOT / "docs" / "catalog"
MODS = C.MODS
OUT = C.CATALOG
FULL, THUMB, SS = 1280, 240, 2
FPV_H, FPV_FOV, NEAR = 960, 65.0, 0.02
BACK = (92, 96, 102)
SKIP = {"flash", "lw", "rw", "blsdum", "shdum", "cardum", "backlink"}
# Game helpers, not parts of the thing: light flares, sight reticles, the "stand here" mark.
SKIP_PREFIX = ("billboard", "zamerovac", "stupacka")
# Vision-port overlays and the commander's view box of the tanks and half-tracks. The Flak's VIEW00 is its real sight.
TANK = ("la_panzer", "la_panther", "la_tiger", "la_hakl", "la_sherman", "la_isu152", "la_puma", "la_stug", "la_m13_40")
TANK_SKIP = {"view00", "view01", "view02", "view03", "chamferbox01", "chamferbox02", "chamferbox03"}
# How far the game lets the motorcycle's, the Trialce's, the Puma's and the Panther G's wheels down on their springs: in the file they are pushed right up. The front ones of the first two slide along the fork.
HANGS = {"la_bmwr75": {"DWHL00": (0.0, -0.0788, 0.0455), "DWHL01": (0.0, -0.084, 0.0), "DWHR01": (0.0, -0.093, 0.0)}}
HANGS["la_bmwr75m"] = HANGS["la_bmwr75af"] = HANGS["la_bmwr75maf"] = HANGS["la_bmwr75"]
HANGS["la_trialce"] = {"DWHL00": (0.0, -0.095, 0.0443), "DWHL01": (0.0, -0.081, 0.0), "DWHR01": (0.0, -0.081, 0.0)}
HANGS["la_puma"] = {"DWH%s%02d" % (side, i): (0.0, -0.109, 0.0) for side in "LR" for i in range(4)}
HANGS["la_pantherg_w"] = {"DWH%s%02d" % (side, i): (0.0, {0: -0.050, 1: -0.168, 8: -0.168, 9: -0.050}.get(i, -0.178), 0.0) for side in "LR" for i in range(10)}
# The bunker gun's telescope picture and its 3 m case hose swamp a catalog frame; the turret's and the SPA 38R's are the gunner's sights.
SKIP_MODEL = {"la_m_bunkr01": {"view00", "cylinder06"}, "la_m_bunkr02": {"cylinder06"},
              "la_pancer_vez": {"view00"}, "la_spa38breda": {"view02"}}
# The receiver's rear as the gunners of the MG 34s and MG 42s see it (tools/near_piece.py): from anywhere else a plate.
SKIP_MODEL.update({gun + name: {"view00"} for gun in ("w_mg34", "w_mg42") for name in ("crouch", "stand", "lie", "mp")})
# The bunker gun's case box stands on the floor far under the gun: drop what is below this height.
FLOOR = {"la_m_bunkr01": 0.5, "la_m_bunkr02": 0.5}

# Side and three-quarter pictures of weapons use the first-person mesh, the most detailed one.
# Reload parts parked beside the gun, hidden in those two pictures only.
SPARE = {"ramecek", "ammoframe", "nabojnice", "kulka", "bullet", "bullet01", "bullets", "shells",
         "speedloader", "tycinka_a01", "tycinka_b01", "tycinka_b02", "tycinka_b03", "tycinka_b04"}
# "ammo" is the rocket of a launcher and the cylinder load of the Enfield; on these it is a spare clip.
SPARE_AMMO = {4, 12, 13, 16, 263, 433, 435, 447}
# Meshes that do not lie muzzle +Z, sights +Y. Proper rotations only, a mirror would move the bolt.
MUZZLE_BACK = {12, 16, 18, 21, 22, 23, 25, 261, 262, 263, 406, 423, 425, 442, 450}
MUZZLE_SIDE = {6, 7, 14, 15, 17, 405, 426, 458, 460, 461}
TURN_BACK = np.array([[-1.0, 0, 0], [0, 1, 0], [0, 0, -1]])
TURN_SIDE = np.array([[0.0, -1, 0], [0, 0, 1], [-1, 0, 0]])
VIEWS = {"side": (0, 6), "quarter": (38, 16)}
# Grenades and explosives whose telling face is not on the gun's side: (yaw, pitch).
ITEM_VIEWS = {
    61: {"side": (270, 6), "quarter": (308, 16)},
    66: {"side": (270, 6), "quarter": (308, 20)},
    67: {"side": (270, 6), "quarter": (308, 18)},
    68: {"side": (90, 6), "quarter": (52, 18)},
    70: {"side": (270, 6), "quarter": (308, 28)},
    71: {"side": (0, 6), "quarter": (38, 42)},
    251: {"side": (270, 6), "quarter": (308, 18)},
}


def find_ci(folder, name):
    if not folder or not folder.is_dir():
        return None
    low = name.lower()
    for p in folder.iterdir():
        if p.name.lower() == low:
            return p
    return None


def find_model(name):
    return C.find_model(name)


def find_maps(model):
    local = model.parent.parent / "Maps"
    extra = [p for p in MODS.glob("*/Maps") if p.resolve() != local.resolve()]
    return [local] + extra


def load_tex(maps, name, cache):
    key = (name or "").lower()
    if key in cache:
        return cache[key]
    tex = np.full((4, 4, 3), 140.0)
    if name:
        keyed = name.startswith("*")                                      # a belt's horns: the colour of the palette's first entry is a hole
        stem = Path(name.lstrip("*")).name
        alts = [stem, Path(stem).stem + ".bmp", Path(stem).stem + ".BMP",
                Path(stem).stem + ".tga", Path(stem).stem + ".TGA"]
        for folder in maps:
            hit = None
            for alt in alts:
                hit = find_ci(folder, alt)
                if hit:
                    break
            if hit:
                tex = np.asarray(Image.open(hit).convert("RGB"), float)
                if keyed:
                    head = Path(hit).read_bytes()[54:57]
                    solid = (np.abs(tex - (head[2], head[1], head[0])) > 1).any(2)
                    tex = np.dstack([tex, solid * 255.0])
                break
    cache[key] = tex
    return tex


def settle(frames, wm):
    """Lowers the wheels of a tracked vehicle into its belts, as the game's suspension does. In the file they stand higher."""
    from mathutils.bvhtree import BVHTree
    def placed(i):
        v = np.frombuffer(frames[i]["lods"][0]["vertices"], "<f4").reshape(-1, 8)[:, :3]
        return (np.c_[v, np.ones(len(v))] @ wm[i])[:, :3]

    for side in "LR":
        belt = [placed(i) for i, f in enumerate(frames) if f["name"] == "STRIP%s00" % side and f.get("lods")]
        wheels = [i for i, f in enumerate(frames) if f["name"][:3] == "WH" + side and f["name"][3:].isdigit() and f.get("lods")]
        if not belt:
            continue
        i = next(i for i, f in enumerate(frames) if f["name"] == "STRIP%s00" % side and f.get("lods"))
        belt.append(BVHTree.FromPolygons(belt[0].tolist(), np.vstack([np.frombuffer(g["faces"], "<u2").reshape(-1, 3) for g in frames[i]["lods"][0]["groups"]]).tolist()))
        for i in wheels:
            wheel, z = placed(i), wm[i][3, 2]
            y = wheel[:, 1]
            mid = (y.min() + y.max()) / 2
            tread = wheel[y < y.min() + 0.01, 0]                          # (right under the tyres: the belt's horns beside or between them are no floor)
            hits = [belt[1].ray_cast((x, mid, z + dz), (0, -1, 0))[0] for x in np.unique(np.round(tread, 3)) for dz in (-0.04, 0.0, 0.04)]
            below = [q[1] for q in hits if q is not None]
            on = max(below) if below else belt[0][:, 1].min()             # the front wheels of a half-track stand on the ground beside it
            down = y.min() - on
            if 0 < down < 0.25 and int(frames[i]["name"][3:]) != max(int(frames[k]["name"][3:]) for k in wheels):       # (the last one tightens the belt)
                wm[i] = wm[i].copy()
                wm[i][3, 1] -= down


def let_down(frames, wm, hangs):
    """Lowers wheels, with all that hangs on them, and stretches the struts (AXISL0a, AXISL0b) to the front one as the game does."""
    index = {f["name"]: i for i, f in enumerate(frames)}
    for i in range(len(frames)):
        k = i
        while frames[k]["name"] not in hangs and frames[k]["parent"]:
            k = frames[k]["parent"] - 1
        if frames[k]["name"] in hangs:
            wm[i] = wm[i].copy()
            wm[i][3, :3] += hangs[frames[k]["name"]]
    for name in ("AXISL0a", "AXISL0b"):
        if name not in index:                       # (the motorcycle's fork)
            continue
        i = index[name]
        end = np.array([float(q) for q in frames[i]["params"].strip("[]").split()]) / 100              # from the wheel's middle, in the handlebar's directions
        to = wm[index["WHL00"]][3, :3] + end @ wm[index["SWHEEL"]][:3, :3]
        wm[i] = wm[i].copy()
        wm[i][2, :3] *= np.linalg.norm(to - wm[i][3, :3]) / np.linalg.norm(wm[i][2, :3])


def half_axles(frames, wm):
    """Points the half axles (AXISL00a, AXISR01 ..) at their wheels and makes them as long as the way there, as the game does. Their meshes are 1 m long."""
    index = {f["name"]: i for i, f in enumerate(frames)}
    for name, i in index.items():
        m = re.match(r"AXIS([LR])(\d\d)", name)
        wheel = m and index.get("WH%s%s" % m.groups())
        if wheel is None:
            continue
        off = np.array(([float(q) for q in (frames[i]["params"] or "").strip("[]").split()] + [0.0, 0.0, 0.0])[:3]) / 100
        way = wm[wheel][3, :3] + off * (1 if m[1] == "L" else -1, 1, 1) - wm[i][3, :3]
        z = way / np.linalg.norm(way)
        x = wm[i][0, :3] - (wm[i][0, :3] @ z) * z
        x /= np.linalg.norm(x)
        wm[i] = wm[i].copy()
        wm[i][:3, :3] = x, np.cross(z, x), way


def world_meshes(path, pose=None, hide=()):
    model = h4.load(str(path))
    stem = Path(path).stem.lower()
    skip = SKIP | SKIP_MODEL.get(stem, set()) | set(hide)
    if stem.startswith(TANK):
        skip |= TANK_SKIP
    frames = model["frames"]
    wm = []
    for frame in frames:
        local = wk.trs(np.array(frame["pos"], float), np.array(frame["rot"], float), np.array(frame["scale"], float))
        wm.append(local @ wm[frame["parent"] - 1] if frame["parent"] else local)
    if pose is None and any(frame["name"].startswith("STRIP") for frame in frames):
        settle(frames, wm)
    if pose is None and stem in HANGS:
        let_down(frames, wm, HANGS[stem])
    half_axles(frames, wm)
    parts = []
    texnames = [mat.get("diffuse_map") or "" for mat in model["materials"]]
    for i, frame in enumerate(frames):
        name = frame["name"].lower()
        if frame["type"] != h4.FRAME_VISUAL or name in skip or name.startswith(SKIP_PREFIX):
            continue
        src = frames[frame["instance"] - 1] if frame.get("instance") else frame
        lods = src.get("lods") or []
        if not lods:
            continue
        lod = lods[0]
        if "view02" in skip and len(lod["vertices"]) == 3 * 32 and len(lods) > 1:
            lod = lods[1]       # an empty first level hides the sight from the gunner, who has VIEW02
        verts = np.frombuffer(lod["vertices"], "<f4").reshape(-1, 8).astype(float)
        faces, mats = [], []
        for group in lod["groups"]:
            f = np.frombuffer(group["faces"], "<u2").reshape(-1, 3).astype(int)
            if len(f):
                faces.append(f)
                mats.append(np.full(len(f), group["material"], int))
        if sum(map(len, faces)) < 2:  # one-triangle markers
            continue
        M = wm[i]
        if pose is not None:
            M = pose.get(frame["name"], pose.get(frame["name"].lower(), M))
        placed = verts.copy()
        placed[:, :3] = (np.c_[verts[:, :3], np.ones(len(verts))] @ M)[:, :3]
        placed[:, 3:6] = verts[:, 3:6] @ M[:3, :3]
        faces, mats = np.vstack(faces), np.concatenate(mats)
        if stem in FLOOR:
            keep = placed[faces, 1].min(1) > FLOOR[stem]
            faces, mats = faces[keep], mats[keep]
            used, faces = np.unique(faces, return_inverse=True)
            placed, faces = placed[used], faces.reshape(-1, 3)
        keyed = name.startswith("strip")
        parts.append((placed, faces, mats, ["*" * bool(keyed and t and m["flags"] & 0x20000000) + t for t, m in zip(texnames, model["materials"])]))
    return parts


def turned(parts, turn):
    out = []
    for verts, faces, mats, texnames in parts:
        verts = verts.copy()
        verts[:, :3] = verts[:, :3] @ turn.T
        verts[:, 3:6] = verts[:, 3:6] @ turn.T
        out.append((verts, faces, mats, texnames))
    return out


def sample(tex, u, v):
    """Bilinear sample, wrapping, so a 2048 texture stays smooth at catalog size."""
    th, tw = tex.shape[:2]
    x = (u % 1.0) * tw - 0.5
    y = (v % 1.0) * th - 0.5
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    fx = (x - x0)[..., None]
    fy = (y - y0)[..., None]
    x1 = x0 + 1
    y1 = y0 + 1
    x0 %= tw
    x1 %= tw
    y0 %= th
    y1 %= th
    c00 = tex[y0, x0]
    c10 = tex[y0, x1]
    c01 = tex[y1, x0]
    c11 = tex[y1, x1]
    return (c00 * (1 - fx) + c10 * fx) * (1 - fy) + (c01 * (1 - fx) + c11 * fx) * fy


def paint(parts, maps, yaw, pitch, width, height):
    cache = {}
    chunks = []
    for verts, faces, mats, texnames in parts:
        chunks.append((verts, faces, mats, [load_tex(maps, n, cache) for n in texnames] or [load_tex(maps, "", cache)]))
    if not chunks:
        raise SystemExit("no mesh")
    pts = np.vstack([c[0][:, :3] for c in chunks])
    lo, hi = pts.min(0), pts.max(0)
    centre = (lo + hi) / 2
    span = float(np.max(hi - lo)) or 1.0
    yaw, pitch = math.radians(yaw), math.radians(pitch)
    fwd = np.array([-math.cos(yaw) * math.cos(pitch), -math.sin(pitch), -math.sin(yaw) * math.cos(pitch)])
    right = np.cross(np.array([0.0, 1.0, 0.0]), fwd)
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0.0, 0.0])
    right /= np.linalg.norm(right)
    up = np.cross(fwd, right)
    if up[1] < 0:
        up = -up
        right = -right
    light = -fwd * 0.45 + up * 0.8 + right * 0.3
    light /= np.linalg.norm(light)
    q_all = pts - centre
    px, py = q_all @ right, q_all @ up
    scale = 0.88 * min(width / max(float(px.max() - px.min()), 1e-6),
                       height / max(float(py.max() - py.min()), 1e-6))
    cx, cy = (px.max() + px.min()) / 2, (py.max() + py.min()) / 2
    image = np.full((height, width, 3), BACK, float)
    depth = np.full((height, width), 1e9)
    for verts, faces, mats, textures in chunks:
        q = verts[:, :3] - centre
        xs = width / 2 + (q @ right - cx) * scale
        ys = height / 2 - (q @ up - cy) * scale
        ds = q @ fwd
        for face, mat in zip(faces, mats):
            tex = textures[mat - 1] if 1 <= mat <= len(textures) else textures[0]
            x, y, d = xs[face], ys[face], ds[face]
            if verts[face, 3:6].sum(0) @ fwd > 0:       # seen from behind: where a sheet's two sides lie in one place, the other one shows
                d = d + 0.0002
            area = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(area) < 1e-8:
                continue
            x0, x1 = max(int(np.floor(x.min())), 0), min(int(np.ceil(x.max())) + 1, width)
            y0, y1 = max(int(np.floor(y.min())), 0), min(int(np.ceil(y.max())) + 1, height)
            if x0 >= x1 or y0 >= y1:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
            w0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / area
            w1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / area
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not inside.any():
                continue
            zz = w0 * d[0] + w1 * d[1] + w2 * d[2]
            nearer = inside & (zz < depth[gy, gx])
            if not nearer.any():
                continue
            n = (w0[..., None] * verts[face[0], 3:6] + w1[..., None] * verts[face[1], 3:6]
                 + w2[..., None] * verts[face[2], 3:6])
            n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
            u = w0 * verts[face[0], 6] + w1 * verts[face[1], 6] + w2 * verts[face[2], 6]
            v = w0 * verts[face[0], 7] + w1 * verts[face[1], 7] + w2 * verts[face[2], 7]
            colour = sample(tex, u, v)
            if colour.shape[-1] == 4:
                nearer &= colour[..., 3] > 127
                colour = colour[..., :3]
            shade = 0.42 + 0.62 * np.clip(n @ light, 0, 1)
            pix = np.clip(colour * shade[..., None], 0, 255)
            image[gy[nearer], gx[nearer]] = pix[nearer]
            depth[gy[nearer], gx[nearer]] = zz[nearer]
    return image.astype("u1")


def render_hq(parts, maps, yaw, pitch, width, height):
    big = paint(parts, maps, yaw, pitch, width * SS, height * SS)
    return np.asarray(Image.fromarray(big).resize((width, height), Image.Resampling.LANCZOS))


def clip_near(tri, near=NEAR):
    """Clip one triangle against z = near. Vertices are rows of position, normal, uv."""
    poly = [tri[i] for i in range(3)]
    out = []
    prev = poly[-1]
    prev_in = prev[2] >= near
    for cur in poly:
        cur_in = cur[2] >= near
        if cur_in != prev_in:
            t = (near - prev[2]) / (cur[2] - prev[2])
            out.append(prev + t * (cur - prev))
        if cur_in:
            out.append(cur)
        prev, prev_in = cur, cur_in
    if len(out) < 3:
        return []
    return [np.stack([out[0], out[i], out[i + 1]]) for i in range(1, len(out) - 1)]


def paint_fpv(parts, maps, width, height, fov=FPV_FOV):
    """Game first-person camera: eye at the origin, +Z forward, 65 degree field."""
    cache = {}
    chunks = []
    for verts, faces, mats, texnames in parts:
        chunks.append((verts, faces, mats, [load_tex(maps, n, cache) for n in texnames] or [load_tex(maps, "", cache)]))
    if not chunks:
        raise SystemExit("no mesh")
    light = np.array([-0.35, 0.80, -0.50])
    light /= np.linalg.norm(light)
    fo = (width / 2.0) / math.tan(math.radians(fov) / 2.0)
    image = np.full((height, width, 3), BACK, float)
    depth = np.full((height, width), 1e9)
    for verts, faces, mats, textures in chunks:
        for face, mat in zip(faces, mats):
            tex = textures[mat - 1] if 1 <= mat <= len(textures) else textures[0]
            for tri in clip_near(verts[face]):
                x, y, z = tri[:, 0], tri[:, 1], tri[:, 2]
                sx = width / 2.0 + x / z * fo
                sy = height / 2.0 - y / z * fo
                area = (sy[1] - sy[2]) * (sx[0] - sx[2]) + (sx[2] - sx[1]) * (sy[0] - sy[2])
                if abs(area) < 1e-8:
                    continue
                x0, x1 = max(int(np.floor(sx.min())), 0), min(int(np.ceil(sx.max())) + 1, width)
                y0, y1 = max(int(np.floor(sy.min())), 0), min(int(np.ceil(sy.max())) + 1, height)
                if x0 >= x1 or y0 >= y1:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
                w0 = ((sy[1] - sy[2]) * (gx - sx[2]) + (sx[2] - sx[1]) * (gy - sy[2])) / area
                w1 = ((sy[2] - sy[0]) * (gx - sx[2]) + (sx[0] - sx[2]) * (gy - sy[2])) / area
                w2 = 1.0 - w0 - w1
                inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
                if not inside.any():
                    continue
                iw = w0 / z[0] + w1 / z[1] + w2 / z[2]
                zz = 1.0 / np.maximum(iw, 1e-9)
                nearer = inside & (zz < depth[gy, gx])
                if not nearer.any():
                    continue
                pw0, pw1, pw2 = (w0 / z[0]) / iw, (w1 / z[1]) / iw, (w2 / z[2]) / iw
                n = pw0[..., None] * tri[0, 3:6] + pw1[..., None] * tri[1, 3:6] + pw2[..., None] * tri[2, 3:6]
                n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
                u = pw0 * tri[0, 6] + pw1 * tri[1, 6] + pw2 * tri[2, 6]
                v = pw0 * tri[0, 7] + pw1 * tri[1, 7] + pw2 * tri[2, 7]
                colour = sample(tex, u, v)
                shade = 0.42 + 0.62 * np.clip(n @ light, 0, 1)
                pix = np.clip(colour * shade[..., None], 0, 255)
                image[gy[nearer], gx[nearer]] = pix[nearer]
                depth[gy[nearer], gx[nearer]] = zz[nearer]
    return image.astype("u1")


def render_fpv(parts, maps, width, height):
    big = paint_fpv(parts, maps, width * SS, height * SS)
    return np.asarray(Image.fromarray(big).resize((width, height), Image.Resampling.LANCZOS))


def save_pair(image, key, kind):
    OUT.mkdir(parents=True, exist_ok=True)
    pic = Image.fromarray(image)
    pic.save(OUT / ("%s_%s.jpg" % (key, kind)), quality=93, subsampling=0, optimize=True)
    thumb = pic.copy()
    thumb.thumbnail((THUMB, THUMB), Image.Resampling.LANCZOS)
    thumb.save(OUT / ("%s_%s_sm.jpg" % (key, kind)), quality=90, subsampling=0, optimize=True)


def render_model(model_name, key, kinds, item=None):
    path = find_model(model_name)
    if not path:
        print("missing", model_name)
        return False
    hide = SPARE | ({"ammo"} if item in SPARE_AMMO else set()) if item is not None else ()
    parts = world_meshes(path, hide=hide)
    if item in MUZZLE_BACK:
        parts = turned(parts, TURN_BACK)
    elif item in MUZZLE_SIDE:
        parts = turned(parts, TURN_SIDE)
    maps = find_maps(path)
    views = ITEM_VIEWS.get(item, VIEWS)
    height = int(FULL * 0.62)
    for kind in kinds:
        yaw, pitch = views[kind]
        save_pair(render_hq(parts, maps, yaw, pitch, FULL, height), key, kind)
    print(key, path.name, flush=True)
    return True


def idle_clip(item):
    sav = MODS / "Tables_All" / "FpvAnims.sav"
    data = sav.read_bytes()
    size = struct_size = __import__("struct").unpack_from("<HI", data, 0)[1]
    pos = 6
    while pos + 6 <= size:
        cid, clen = __import__("struct").unpack_from("<HI", data, pos)
        if cid == 100 + item:
            return idle_in(data, pos + 6, pos + clen)
        pos += clen
    return None


def idle_in(data, start, end):
    import struct
    pos = start
    while pos + 6 <= end:
        cid, clen = struct.unpack_from("<HI", data, pos)
        if cid == 2000:
            return name_in(data, pos + 6, pos + clen)
        pos += clen
    return None


def name_in(data, start, end):
    import struct
    pos = start
    while pos + 6 <= end:
        cid, clen = struct.unpack_from("<HI", data, pos)
        if cid == 3000:
            q = pos + 6
            while q + 6 <= pos + clen:
                nid, nlen = struct.unpack_from("<HI", data, q)
                if nid == 1000:
                    raw = data[q + 6:q + nlen]
                    return raw.split(b"\0", 1)[0].decode("latin-1").split(".")[0]
                q += nlen
        pos += clen
    return None


CLIP_ALIAS = {"#fpvtt33idle1": "#FPVTokIdle1"}


def clip_folders():
    folders = list(MODS.glob("*/Models"))
    env = __import__("os").environ.get("HD2_MODELS_DIR")
    guesses = [
        ROOT / "unpacked" / "Models",
        ROOT.parent.parent.parent / "research" / "out" / "HD2_Unpacked" / "MODELS",
        ROOT.parent / "research" / "out" / "HD2_Unpacked" / "MODELS",
        ROOT.parent.parent.parent / "research" / "out" / "SS_Unpacked" / "MODELS",
        ROOT.parent.parent.parent / "research" / "weapons" / "reference" / "unpacked" / "MODELS",
    ]
    if env:
        guesses.insert(0, Path(env))
    for folder in guesses:
        if folder.is_dir() and folder not in folders:
            folders.append(folder)
    return folders


def find_clip(stem):
    stem = CLIP_ALIAS.get(stem.lower(), stem)
    names = [stem, stem[2:] if stem.lower().startswith("d_") else stem,
             "d_" + stem if not stem.lower().startswith("d_") else stem]
    for folder in clip_folders():
        for name in names:
            hit = find_ci(folder, name + ".4ds")
            anim = find_ci(folder, name + ".5DS") or find_ci(folder, name + ".5ds")
            if hit and anim:
                return folder, hit.stem
    return None, None


def render_hands(item, fpv_name, key):
    model = find_model(fpv_name)
    stem = idle_clip(item)
    folder, clip = find_clip(stem) if stem else (None, None)
    arms = MODS / "First_Person_Arms"
    hands_path = find_ci(arms / "Models", "FPV_hands.4ds") or find_ci(arms / "Models", "FPV_hands_r.4ds")
    if not model or not folder or not hands_path:
        print("no hands", key, fpv_name, stem, flush=True)
        return False
    pose, _ = wk.pose_clip(clip, 0, models_dir=folder)
    if "fpv_weapon" not in pose:
        print("no fpv_weapon", key, clip, flush=True)
        return False
    # Keep the idle clip in camera space. Rebasing onto fpv_weapon and orbiting
    # the mesh makes a side view of the hands, not the first-person camera.
    posed = dict(pose)
    posed.update({k.lower(): v for k, v in pose.items()})
    parts = world_meshes(model, pose=posed)
    maps = find_maps(model) + [arms / "Maps"]
    hv, hf, hmt, htex = HD.points(posed, path=str(hands_path))
    hm = np.zeros((len(hv), 8))
    hm[:, :3] = hv[:, :3]
    hm[:, 3:6] = hv[:, 3:6]
    hm[:, 6:8] = hv[:, 6:8]
    parts.append((hm, hf, np.asarray(hmt, int), list(htex)))
    save_pair(render_fpv(parts, maps, FULL, FPV_H), key, "hands")
    print(key, "hands", clip, flush=True)
    return True


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # catalog_render.py [ROOT] [--hands | --views] [key...]
    # --hands: first person only. --views: side and three-quarter only.
    args = [a for a in sys.argv[1:] if a not in ("--hands", "--views")]
    views_only = "--views" in sys.argv[1:]
    hands_only = "--hands" in sys.argv[1:]
    keys = set()
    if args and not Path(args[0]).exists():
        keys = set(args)
    elif len(args) > 1:
        keys = set(args[1:])
    for row in C.rows():
        if not row.get("model"):
            continue
        if keys and row["key"] not in keys:
            continue
        key = row["key"]
        try:
            if row["kind"] == "weapon":
                if not hands_only:
                    if row.get("fpv"):
                        render_model(row["fpv"], key, ("side", "quarter"), row["id"])
                    else:
                        render_model(row["model"], key, ("side", "quarter"))
                if row.get("fpv") and not views_only:
                    render_hands(row["id"], row["fpv"], key)
            elif not hands_only:
                render_model(row["model"], key, ("side", "quarter"))
        except Exception as exc:
            print("FAIL", key, type(exc).__name__, exc, flush=True)


if __name__ == "__main__":
    main()
