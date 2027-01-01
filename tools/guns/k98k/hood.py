"""hood.py : the sheet-metal hood over the Karabiner 98k's front sight (fitted from 1940 on, 2 cm long), put on the finished models: first person and carried, rifle and sniper rifle, all distances.

The museum rifles the gun was drawn from have none; the game's own rifle has one and the players missed it (2026-12-31). It takes its steel from a plain piece of the finished picture, so no picture or surface map changes:
steel() looks for a patch that lies inside one surface, is as dark as the sights and has the least in it. Said twice it changes nothing more: a model that has steel where the hood's top is stays as it is.

    hood.py MODELS MAPS"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import hd2_4ds as h4
import numpy as np
import weapon_kit as wk
from PIL import Image

AX, SIGHT = 55.0, 77.0                                                   # mm, k98k.py's axes
Z0, Z1, R, THICK, LEG, FOOT = 490.0, 510.2, 6.5, .9, 5.6, 68.6           # its ends, the arch inside, the sheet, half the distance between the legs and how far down they go
MIDDLE = SIGHT - .3                                                      # of the arch
GUNS = {"w_98KFPV": ("fpv_weapon", "W_K98KFPV", (20,)), "w_98ksFPV": ("fpv_weapon", "W_K98ZFFPV", (20,)), "w_98k": ("w_98k", "W_K98KW", (12, 8, 5, 0)), "w_98ks": ("w_98ks", "W_K98ZFW", (12, 8, 5, 0))}


def arch(n, r, leg):
    a = np.arccos(leg / r)
    t = np.linspace(-a, np.pi + a, n + 1)
    p = np.c_[r * np.cos(t), MIDDLE + r * np.sin(t)]
    return np.vstack([[leg, FOOT], p, [-leg, FOOT]])


def mesh(n, flat):
    """Vertices (x y z, normal, place along the arch and along the gun 0 to 1, rim or not) and faces. flat: one sheet seen from both sides, for far away."""
    i, o = arch(n, R, LEG), arch(n, R + THICK, LEG + THICK)
    V, F = [], []

    def normals(p, s):
        d = np.gradient(p, axis=0)
        m = np.c_[d[:, 1], -d[:, 0]]
        return s * m / np.linalg.norm(m, axis=1)[:, None]

    def strip(a, za, b, zb, na, nb, rim):
        k, m = len(V), len(a)
        u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]
        u /= u[-1]
        for j in range(m):
            V.append([*a[j], za, *na[j], u[j], 0.0, rim])
            V.append([*b[j], zb, *nb[j], u[j], 1.0, rim])
        want = na.mean(0) if rim else None
        for j in range(m - 1):
            q = [k + 2 * j, k + 2 * j + 1, k + 2 * j + 2, k + 2 * j + 3]
            for t in ((q[0], q[1], q[2]), (q[1], q[3], q[2])):
                P = np.array([V[x][:3] for x in t])
                c = np.cross(P[1] - P[0], P[2] - P[0])
                w = np.mean([V[x][3:6] for x in t], 0)
                F.append(t if c @ w >= 0 else (t[0], t[2], t[1]))

    z = lambda m: np.c_[m, np.zeros(len(m))]
    strip(o, Z0, o, Z1, z(normals(o, 1)), z(normals(o, 1)), 0)
    strip(o if flat else i, Z0, o if flat else i, Z1, z(normals(o if flat else i, -1)), z(normals(o if flat else i, -1)), 0)
    if not flat:
        for at, s in ((Z0, -1.0), (Z1, 1.0)):
            e = np.tile([0, 0, s], (len(i), 1))
            strip(i, at, o, at, e, e, 1)
    return np.array(V, float), np.array(F, int)


def steel(lod, groups, picture, dark, half):
    """Middle (pixels) of the plainest square of the picture that lies inside one surface of the model, near the grey `dark`."""
    h, w = picture.shape[:2]
    v = np.frombuffer(lod["vertices"], "<f4").reshape(-1, 8)
    t = np.concatenate([np.frombuffer(g["faces"], "<u2").reshape(-1, 3) for g in lod["groups"]]).astype(int)
    root = np.arange(len(v))                                             # which surface each vertex belongs to
    _, same = np.unique(v[:, [0, 1, 2, 6, 7]].round(5), axis=0, return_inverse=True)
    first = np.full(same.max() + 1, len(v))
    np.minimum.at(first, same.ravel(), np.arange(len(v)))
    root = first[same.ravel()]
    for _ in range(200):
        m = root[t].min(1)
        new = root.copy()
        for c in range(3):
            np.minimum.at(new, t[:, c], m)
        new = new[first[same.ravel()]]
        if (new == root).all():
            break
        root = new
    own = np.full((h, w), -1)
    uv = v[:, 6:8] % 1.0 * [w, h]
    for a in t:
        p = uv[a]
        lo, hi = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int)
        if (hi - lo).max() > 400:
            continue
        y, x = np.mgrid[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]
        q = np.stack([x + .5, y + .5], -1)
        d = np.cross(p[1] - p[0], p[2] - p[0])
        if abs(d) < 1e-9:
            continue
        b = np.cross(q - p[0], p[2] - p[0]) / d
        c = np.cross(p[1] - p[0], q - p[0]) / d
        k = (b >= -1e-6) & (c >= -1e-6) & (b + c <= 1 + 1e-6) & (y < h) & (x < w) & (y >= 0) & (x >= 0)
        own[y[k], x[k]] = root[a[0]]
    g = picture.mean(2)
    k, e = 2 * half + 1, 2 * half + 5                                    # the square, and with two pixels around it

    def total(a, n):
        """Sum of a over every n x n square, by its upper left corner."""
        c = np.pad(a.astype(float).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        return c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]

    alone = own >= 0
    alone[:, 1:] &= own[:, 1:] == own[:, :-1]
    alone[1:] &= own[1:] == own[:-1]
    free = total(~alone, e) < .5
    cut = np.s_[2:2 + free.shape[0], 2:2 + free.shape[1]]
    mean, square = total(g, k)[cut] / k ** 2, total(g * g, k)[cut] / k ** 2
    tint = np.stack([total(picture[..., c], k)[cut] for c in range(3)], -1) / k ** 2 - mean[..., None]
    tint = np.abs(tint - np.array([-4.0, -1.5, 5.5]) * dark / 52).sum(-1)           # blued, as the barrel
    spread = np.sqrt(np.maximum(square - mean ** 2, 0))
    cost = np.where(free, np.abs(mean - dark) + 1.5 * spread + tint, np.inf)
    y, x = np.unravel_index(cost.argmin(), cost.shape)
    assert np.isfinite(cost[y, x]), "no plain piece of steel in the picture"
    return cost[y, x], x + half + 2, y + half + 2, mean[y, x], spread[y, x]


def put(models, maps, name):
    frame, tex, steps = GUNS[name]
    path = next(p for p in Path(models).iterdir() if p.name.lower() == (name + ".4ds").lower())
    pic = np.asarray(Image.open(next(p for p in Path(maps).iterdir() if p.name.lower() == (tex + ".bmp").lower())).convert("RGB"), float)
    m = h4.load(str(path))
    f = next(q for q in m["frames"] if q["name"] == frame)
    v = np.frombuffer(f["lods"][0]["vertices"], "<f4").reshape(-1, 8)
    fpv = frame == "fpv_weapon"
    at = np.zeros(3) if fpv else np.array([-10.0, 60.0 - AX, 287.4]) * 1e-3     # as in build_k98k.py
    near = (v[:, :3] - at) * 1e3
    if ((near[:, 2] > Z0 - 1) & (near[:, 2] < Z1 + 1) & (near[:, 1] > SIGHT + 4) & (np.abs(near[:, 0]) < 4)).any():
        return print(name, "has it")
    half = 9 if fpv else 4
    body, rim = steel(f["lods"][0], None, pic, 52.0, half), steel(f["lods"][0], None, pic, 96.0, 2)
    n = []
    for lod, k in zip(f["lods"], steps):
        if not k:
            continue
        V, F = mesh(k, k < 8)
        o = np.zeros((len(V), 8), "<f4")
        o[:, :3], o[:, 3:6] = V[:, :3] * 1e-3 + at, V[:, 3:6]
        for who, (_, x, y, *_), r in ((0, body, half - 1), (1, rim, 1)):
            i = V[:, 8] == who
            o[i, 6] = (x + .5 + (V[i, 6] * 2 - 1) * r) / pic.shape[1]
            o[i, 7] = (y + .5 + (V[i, 7] * 2 - 1) * r) / pic.shape[0]
        g, c = lod["groups"][0], len(lod["vertices"]) // 32
        lod["vertices"] += o.tobytes()
        g["faces"] += (F + c).astype("<u2").tobytes()
        n.append((len(V), len(F)))
    h4.save(m, str(path))
    print(name, n, "steel", [round(q, 1) for q in body[1:]], "rim", [round(q, 1) for q in rim[1:]])


if __name__ == "__main__":
    for g in GUNS:
        put(sys.argv[1], sys.argv[2], g)
