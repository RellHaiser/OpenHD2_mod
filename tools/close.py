"""close.py GUN.py FPV.npz TEXTURE.bmp OUT.png view... : textured close-ups of a first-person model straight from its baked file, in the gun file's own axes (x right, y up, z forward), at rest.
view = yaw:pitch:x:y:z:width in mm; yaw 0 = right side, 180 = left, 90 = from the front, 270 = from behind. Light and shading as the game's vertex light, roughly."""
import importlib.util, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve(); sys.path[:0] = [str(H.parent)]


def load(gun, npz):
    s = importlib.util.spec_from_file_location("gun", gun); G = importlib.util.module_from_spec(s); s.loader.exec_module(G); T = G.FRAMES["fpv"][0]
    o = T(np.zeros((1, 3)), np.zeros((1, 3)))[0][0]; R = np.array([T(np.eye(3)[[i]], np.eye(3)[[i]])[1][0] for i in range(3)]); Z = np.load(npz); V, F, m = [], [], 0      # T is a turn and a shift: undo both
    for k in Z.files:
        if k.startswith("v|") and "|nabojnice|" not in k: v = Z[k].astype(float); v[:, :3] = (v[:, :3] - o) @ R.T; v[:, 3:6] = v[:, 3:6] @ R.T; V.append(v); F.append(Z["f" + k[1:]].astype(int) + m); m += len(v)
    return np.vstack(V), np.vstack(F)


def smooth(t, x, y):
    """The texture between its pixels, as the game filters it."""
    h, w = t.shape[:2]; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = (x - i)[..., None], (y - j)[..., None]
    return (t[j % h, i % w] * (1 - a) + t[j % h, (i + 1) % w] * a) * (1 - b) + (t[(j + 1) % h, i % w] * (1 - a) + t[(j + 1) % h, (i + 1) % w] * a) * b


def _raster(X, Y, D, F, w, h, persp=False, nearest=.012):
    """Which triangle is in front at every pixel, and where on it: (triangle or -1, three weights). In C (tools/fastnoise/raster.c)."""
    import ctypes
    f = ctypes.CDLL(str(H.parent / "fastnoise/raster.dll")).raster; f.restype = None; P = ctypes.c_void_p; f.argtypes = [P, P, P, P, ctypes.c_longlong, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_double, P, P, P]
    X, Y, D = (np.ascontiguousarray(q, "f8") for q in (X, Y, D)); F = np.ascontiguousarray(F, "i8"); zb = np.full(w * h, 1e9); i = np.full(w * h, -1, "i4"); l = np.zeros((w * h, 3), "f4")
    f(X.ctypes.data, Y.ctypes.data, D.ctypes.data, F.ctypes.data, len(F), w, h, int(persp), nearest, zb.ctypes.data, i.ctypes.data, l.ctypes.data); return i, l


def _shade(V, F, tex, i, l, L, w, h, back=(150., 158, 166)):
    im = np.full((h * w, 3), back); k = np.flatnonzero(i >= 0); T = V[F[i[k]]]; m = l[k][:, :, None]; n = (T[:, :, 3:6] * m).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; uv = (T[:, :, 6:8] * m).sum(1); th, tw = tex.shape[:2]
    im[k] = np.clip(smooth(tex, uv[:, 0] % 1 * tw - .5, uv[:, 1] % 1 * th - .5) * (.55 + .75 * np.clip(n @ L, 0, 1))[:, None], 0, 255); return im.reshape(h, w, 3)


def draw(V, F, tex, view, W=1000, Hh=560, S=2):
    y, p, cx, cy, cz, wid = view; y, p = math.radians(y), math.radians(p); fw = np.array([-math.cos(y) * math.cos(p), -math.sin(p), -math.sin(y) * math.cos(p)]); rt = np.array([-math.sin(y), 0, math.cos(y)]); up = np.cross(fw, rt); up *= np.sign(up[1]) or 1
    w, h = W * S, Hh * S; Q = V[:, :3] * 1e3 - [cx, cy, cz]; s = w / wid; L = -fw * .5 + up * .8 + rt * .3; L /= np.linalg.norm(L); F = np.asarray(F)
    im = _shade(V, F, tex, *_raster(w / 2 + Q @ rt * s, h / 2 - Q @ up * s, Q @ fw, F, w, h), L, w, h); return im.reshape(Hh, S, W, S, 3).mean((1, 3)).astype("u1")


def through(V, F, tex, eye, fov=30.0, W=1000, Hh=560, S=2):
    """What the eye at `eye` (metres) sees looking along +z, fov degrees wide; a small red cross in the middle."""
    w, h = W * S, Hh * S; Q = V[:, :3] - np.asarray(eye); f = w / 2 / math.tan(math.radians(fov / 2)); z = np.maximum(Q[:, 2], 1e-3); L = np.array([-.35, .8, -.5]); F = np.asarray(F)
    im = _shade(V, F, tex, *_raster(w / 2 + Q[:, 0] / z * f, h / 2 - Q[:, 1] / z * f, Q[:, 2], F, w, h, True), L, w, h); im[h // 2 - S:h // 2 + S, w // 2 - 8 * S:w // 2 + 8 * S] = im[h // 2 - 8 * S:h // 2 + 8 * S, w // 2 - S:w // 2 + S] = [230, 40, 40]
    return im.reshape(Hh, S, W, S, 3).mean((1, 3)).astype("u1")


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    V, F = load(*sys.argv[1:3]); t = np.asarray(Image.open(sys.argv[3]).convert("RGB"), float); vs = [[float(q) for q in a.split(":")] for a in sys.argv[5:]]
    with ProcessPoolExecutor(4) as e: R = list(e.map(draw, [V] * len(vs), [F] * len(vs), [t] * len(vs), vs))
    Image.fromarray(np.vstack(R)).save(sys.argv[4])
