"""view.py : pictures of first-person arms. From other scripts: load(path) -> dict, posed(A, clip base, event, frame, folder), draw(list of (V, F, M, textures), view, w, h).
view = (yaw, pitch, cx, cy, cz, width) in metres (0 = from the right, 180 = from the left, 90 = from the front) or a number: the player's eye with that field of view."""
import os, sys
sys.dont_write_bytecode = True
A = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(A)]
import close as C
import config
config.setup_sys_path()
import hands as HD
import numpy as np
import weapon_kit as wk
from PIL import Image
STOCK = str(config.UNPACKED_MODELS_DIR) + '/'


def load(path):
    v, f, m, par, inv, vj, names, tex = HD.load(path)
    return dict(v=v, f=f, m=m, par=par, inv=inv, vj=vj, names=names, tex=tex, path=path)


def posed(A, base, ev, f, d=None):
    Q, _ = wk.pose_clip(base + ev, f, models_dir=d or config.UNPACKED_MODELS_DIR)
    low = {k.lower(): k for k in Q}
    for n in A['names']:                                                        # a fingertip the clip leaves out
        if n.lower() not in low:
            i = A['names'].index(n)
            p = A['names'][A['par'][i] - 1]
            Q[n] = np.linalg.inv(A['inv'][i]) @ A['inv'][A['par'][i] - 1] @ Q[low[p.lower()]]
    o, F, M, _ = HD.points(Q, A['path'])
    return o, F, M, Q


def draw(parts, view, w=700, h=500, sun=(.3, .75, .55), back=(120., 130, 140)):
    """parts: (V 8 columns, F, M 1-based, {material: picture as array or colour})."""
    V = np.vstack([p[0] for p in parts])
    n0 = np.cumsum([0] + [len(p[0]) for p in parts])
    F = np.vstack([p[1] + n for p, n in zip(parts, n0)])
    m0 = np.cumsum([0] + [100] * len(parts))
    M = np.concatenate([p[2] + k for p, k in zip(parts, m0)])
    X = V[:, :3]
    if isinstance(view, tuple):
        a, b = np.radians(view[0]), np.radians(view[1])
        f_ = np.array([-np.cos(b) * np.cos(a), -np.sin(b), -np.cos(b) * np.sin(a)])                       # looking direction
        r = np.cross([0, 1, 0], f_)
        r /= np.linalg.norm(r)
        u = np.cross(f_, r)
        P = X - np.array(view[2:5])
        s = w / view[5]
        x, y, z, per = w / 2 + (P @ r) * s, h / 2 - (P @ u) * s, P @ f_, False
        L = np.array(r) * -.35 + u * .6 - f_ * .7
    else:
        s = h / 2 / np.tan(np.radians(view) / 2)
        z = X[:, 2]
        per = True
        q = np.maximum(z, 1e-3)
        x, y = w / 2 + X[:, 0] / q * s, h / 2 - X[:, 1] / q * s
        L = np.array(sun)
    L = L / np.linalg.norm(L)
    i, l = C._raster(x, y, z, F, w, h, per, .02)
    im = np.full((w * h, 3), back)
    k = np.flatnonzero(i >= 0)
    T = F[i[k]]
    n = (V[T][:, :, 3:6] * l[k][:, :, None]).sum(1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    uv = (V[T][:, :, 6:8] * l[k][:, :, None]).sum(1)
    c = np.zeros((len(k), 3))
    mk = M[i[k]]
    for j, p in enumerate(parts):
        for t in np.unique(p[2]):
            e = np.flatnonzero(mk == t + m0[j])
            if len(e):
                g = p[3][t] if t in p[3] else p[3][0]
                g = np.asarray(g, float)
                c[e] = g if g.ndim == 1 else C.smooth(g, uv[e, 0] % 1 * g.shape[1] - .5, uv[e, 1] % 1 * g.shape[0] - .5)
    im[k] = np.clip(c * (.5 + .72 * np.clip(n @ L, 0, 1))[:, None], 0, 255)
    return Image.fromarray(im.reshape(h, w, 3).astype('u1'))


def sheet(I, k, out):
    w, h = I[0].size
    s = Image.new('RGB', (w * k, h * -(-len(I) // k)))
    for i, a in enumerate(I):
        s.paste(a, (i % k * w, i // k * h))
    s.save(out, quality=92)
    return s.size
