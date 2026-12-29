"""breda30_pictures.py [OUT_FOLDER] : the pictures for the inventory, 256 x 128, from the finished first-person model: Maps/wi_it-breda30.bmp the gun, ii_it-breda30-m.bmp two full chargers."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import breda30 as M
import close as CL
import config
import numpy as np
from PIL import Image

W, S, SIZE = HERE / "work", 6, (256, 128)                                 # drawn S times as large


def parts(*names):
    z = np.load(W / (M.TAG + "_fpv.npz")); T = M.FRAMES["fpv"][0]; o = T(np.zeros((1, 3)), np.zeros((1, 3)))[0][0]; R = np.array([T(np.eye(3)[[i]], np.eye(3)[[i]])[1][0] for i in range(3)]); V, F, n = [], [], 0
    for k in names:
        v = z[f"v|{k}|0"].astype(float) if f"v|{k}|0" in z.files else z[f"v|{k}"].astype(float); f = z[f"f|{k}|0"] if f"f|{k}|0" in z.files else z[f"f|{k}"]
        v[:, :3], v[:, 3:6] = (v[:, :3] - o) @ R.T, v[:, 3:6] @ R.T; V.append(v); F.append(f.astype(int) + n); n += len(v)
    return np.vstack(V), np.vstack(F)


def box(a, r):
    """Three box blurs, near enough to a soft shadow."""
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode="edge"), ax); n = a.shape[ax]
            a = (np.take(c, np.arange(n) + 2 * r + 1, ax) - np.take(c, np.arange(n), ax)) / (2 * r + 1)
    return a


def turned(im, deg):
    """The square drawing turned anticlockwise about its middle."""
    n = len(im); a = np.radians(deg); y, x = np.mgrid[:n, :n] - (n - 1) / 2; u, v = x * np.cos(a) - y * np.sin(a) + (n - 1) / 2, x * np.sin(a) + y * np.cos(a) + (n - 1) / 2
    out = CL.smooth(im, np.clip(u, 0, n - 2), np.clip(v, 0, n - 2)); out[(u < 0) | (v < 0) | (u > n - 1) | (v > n - 1)] = im[0, 0]; return out


def picture(out, things, gain):
    """things: (parts, yaw, pitch, middle x, y, z in mm, width in mm of the whole picture, turn, place in the picture x, y)"""
    t = np.asarray(Image.open(W / (M.TAG + "_fpv.bmp")).convert("RGB"), float); w, h = SIZE; bg = np.asarray(Image.open(HERE.parents[2] / "source_models/icon_background.bmp").convert("RGB"), float)
    im = np.kron(bg, np.ones((S, S, 1))); N = w * S
    for names, yaw, pitch, x, y, z, wide, turn, px, py in things:
        V, F = parts(*names)
        a = CL.draw(V, F, t, (yaw, pitch, x, y, z, wide), N, N, 1).astype(float); b = CL.draw(V, F, t * 0 + 255, (yaw, pitch, x, y, z, wide), N, N, 1).astype(float); k = (np.abs(a - (150, 158, 166)).sum(2) + np.abs(b - (150, 158, 166)).sum(2) > 3).astype(float)
        a, k = turned(a, turn), turned(np.repeat(k[:, :, None], 3, 2), turn)[:, :, 0]; X, Y = int(px * S - N / 2), int(py * S - N / 2)
        def put(q, dx=0, dy=0):
            r = np.zeros((h * S, N) + q.shape[2:]); yy, xx = np.arange(h * S) - Y - dy, np.arange(N) - X - dx; g, f = (yy >= 0) & (yy < N), (xx >= 0) & (xx < N); r[np.ix_(g, f)] = q[np.ix_(yy[g], xx[f])]; return r
        im *= (1 - .55 * box(put(k, 2 * S, 3 * S), 2 * S))[:, :, None]; k = put(k)[:, :, None]; im = im * (1 - k) + np.clip(put(a) * gain, 0, 255) * k
    Image.fromarray(np.clip(im.reshape(h, S, w, S, 3).mean((1, 3)) + .5, 0, 255).astype("u1")).save(out); print(out.name)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else config.BUILD_PACK_DIR / "Maps"
    picture(out / "wi_it-breda30.bmp", [(("fpv_weapon", "gunlock", "cock", "magbox", "rounds"), 0, 14, 0, 18, 288, 1350, 17, 129, 63)], 1.4)
    c = (("magazine", "rounds"), 180, 66, 66, M.MY, (M.M0 + M.M1) / 2, 420)
    picture(out / "ii_it-breda30-m.bmp", [c + (14, 80, 64), c + (14, 174, 64)], 1.4)
