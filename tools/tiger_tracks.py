"""The Tiger's tracks: one mesh for each side, and the two textures of their links (tools/build_tiger_e.py).

The game moves a track by its TEXTURE: it adds the way driven to u, so u has to grow by exactly 1 for each metre, towards the front along the ground. The mesh stands
still, and so nothing of a single link can be mesh. What is here instead is a closed belt round the wheels, solid all over: outer face, inner face, both edges. Only what
stands out of it has a texture with holes (a colour key, which the game draws without blending or sorting): the links' bars and the two rows of guide horns. A bar is a
stack of layers with sheets across them, drawn from both sides, so that no angle shows what is behind it: not from inside the loop either, where layers facing outwards
alone are not seen.

What the game does with a track's vertices (vehicle_setup.cpp): those below a wheel's middle and within 5 cm of it, along, go up and down with that wheel, and the
HIGHEST of them is put on the wheel's lowest point. All others stay where they are, while the wheels hang on their springs, up to 17 cm lower than in the model: so the
belt is modelled round the wheels as they hang (tiger_source.DROP), or it has a kink beside every wheel and stands off the sprocket. There is one row right below each
road wheel, the horns have none there, and at the sprocket and the idler only a speck stands there, as low as those wheels reach by their size: a strip that has no
vertex at a wheel makes that wheel's way to the ground 10 cm shorter.

Metres, the game's axes; heights are from the face the wheels run on, outwards.
"""
import struct
import sys

import numpy as np

import tiger_source as s
from surf import ss

t = sys.modules[__name__]                                # (build_panzer3.shadow finds `rows` and `ribbon` under this name: other tanks have them from here)

LINKS = 8                                                # to a metre of the texture (125 mm; the real ones have 130)
OUT, BAR, HORN, FOOT = 0.062, 0.100, -0.082, 0.040        # the belt's outer face, the bars' tops, the horns' tips and how deep their feet go into the belt
LAYERS = 0.067, 0.0725, 0.078, 0.0835, 0.089, 0.0945, 0.100    # the bars: close to one another, or they look like sheets from the side
RIBS, NOTCH, NOTCHES = 21, 0.089, (0.205, 0.520)          # sheets across the bars, and where a notch makes them lower
X0, X1 = (v / 1e3 for v in s.TRACK)
HORNS = 1.208, 1.434
SPROCKET, IDLER = 0.392, 0.300                           # the inner face's radius there
NEAR = 0.0575                                            # nothing but what shall follow a wheel is nearer to its middle, along
# What is where in the textures, from the top (v): the solid one, the one with holes
FACE, INSIDE, SIDE = (0.004, 0.556), (0.564, 0.926), (0.934, 0.996)
BARS, LOWER, EDGE, TEETH = (0.005, 0.360), (0.370, 0.725), (0.735, 0.865), (0.875, 0.995)


def crossing(P, z, below, back, ahead):
    """The rows P (z, y and what else changes along the path) without those from z - back to z + ahead, below a height; there is one right at each end instead."""
    out = []
    for i, q in enumerate(P):
        if not z - back + 1e-6 < q[0] < z + ahead - 1e-6 or q[1] > below:
            out.append(q)
        if i + 1 < len(P):
            n = P[i + 1]
            cuts = [e for e in (z - back, z + ahead) if (q[0] - e) * (n[0] - e) < -1e-12 and min(q[1], n[1]) < below]
            for e in sorted(cuts, key=lambda e: abs(e - q[0])):
                c = q + (n - q) * (e - q[0]) / (n[0] - q[0])
                if np.linalg.norm((c - out[-1])[:2]) > 0.006:
                    out.append(c)
    return out


def path(wheels, side=1):
    """The inner face as rows (z, y), closed, ahead along the ground first; `wheels` {axle: (z, y, r)} as the model has them. Also: which rows are right below a wheel."""
    hang = {i: (z, y - s.DROP[i], q) for i, (z, y, q) in wheels.items()}
    r = s.WHEEL / 1e3
    front, idler = (*hang[0][:2], SPROCKET), (*hang[8][:2], IDLER)
    road = [(s.EIGHTH[1] / 1e3, s.EIGHTH[0] / 1e3, r)] + [(*hang[i][:2], r) for i in range(7, 0, -1)]

    def tangent(a, b):
        """The line under two circles, a behind b: the angle at which it touches both."""
        d = np.array((b[0] - a[0], b[1] - a[1]))
        return np.arctan2(d[1], d[0]) - np.pi / 2 + np.arcsin(np.clip((a[2] - b[2]) / np.hypot(*d), -1, 1))

    def arc(c, t0, t1, step=9.0):
        n = max(1, int(np.ceil(abs(t1 - t0) / np.radians(step))))
        return [np.array(c[:2]) + c[2] * np.array((np.cos(t), np.sin(t))) for t in np.linspace(t0, t1, n + 1)]

    t1, t2, t3 = tangent(idler, road[0]), tangent(road[0], road[1]), tangent(road[-1], front)
    under = [np.array((c[0], c[1] - r)) for c in road[1:]]
    low = arc(road[0], t1, t2) + under + arc(road[-1], -np.pi / 2, t3)[1:]
    leave = np.radians(90 + 20)                          # it leaves the sprocket behind its highest point and hangs down on the first wheel
    round_ = arc(front, t3, leave)
    zs, ys = round_[-1]
    tops = [(wheels[i][0], wheels[i][1] - s.DROP_ABOVE + r) for i in range(1, 8)]
    zw, yw = tops[0]
    top = [np.array((zw + (zs - zw) * t, yw + (ys - yw) * t ** 1.7)) for t in (0.85, 0.7, 0.55, 0.4, 0.2)]
    for i, (z, y) in enumerate(tops):
        top.append(np.array((z, y)))
        if i < 6:
            top.append(np.array(((z + tops[i + 1][0]) / 2, min(y, tops[i + 1][1]) - 0.003)))
    zi, yi = idler[0], idler[1] + IDLER
    top += [np.array((zi + (tops[-1][0] - zi) * t, yi + (tops[-1][1] - yi) * t - 0.006 * np.sin(np.pi * t))) for t in (0.7, 0.4)]
    P = low + round_ + top + arc(idler, np.pi / 2, t1 + 2 * np.pi)
    P = [q for i, q in enumerate(P) if np.linalg.norm(q - P[i - 1]) > 0.004]
    first = max(range(len(P)), key=lambda i: P[i][1])    # (it begins on top of the sprocket)
    P = P[first:] + P[:first]
    P = crossing(P, front[0], front[1], NEAR + 0.045, NEAR)              # (the outer face reaches further ahead than the inner one here, and further back there)
    P = np.array(crossing(P, idler[0], idler[1], NEAR, NEAR + 0.065))
    return P, [int(np.argmin(np.linalg.norm(P - q, axis=1))) for q in under]


def rows(P):
    """The way along the path, scaled so that a whole number of links goes round; and the way out at each row."""
    d = np.roll(P, -1, 0) - P
    l = np.linalg.norm(d, axis=1)
    way = np.concatenate(([0], np.cumsum(l)))
    n = np.stack((d[:, 1], -d[:, 0]), 1) / l[:, None]    # (ahead along the ground: out is down)
    a = np.roll(n, 1, 0)
    out = (n + a) / (1 + (n * a).sum(1))[:, None]
    return way * round(way[-1] * LINKS) / LINKS / way[-1], out


def ribbon(P, way, out, xa, ha, xb, hb, va, vb, facing):
    """A band along the path between two lines: x and height of each, and its v in the texture. facing: (across, outwards) of its front."""
    q = np.concatenate((P, P[:1]))
    o = np.concatenate((out, out[:1]))
    V = []
    for i in range(len(q)):
        for x, h, v in ((xa, ha, va), (xb, hb, vb)):
            z, y = q[i] + o[i] * h
            n = np.array((facing[0], facing[1] * o[i][1], facing[1] * o[i][0]))
            V.append((x, y, z, *(n / np.linalg.norm(n)), way[i], v))
    T = []
    for i in range(len(q) - 1):
        a = 2 * i
        T += [(a, a + 1, a + 2), (a + 2, a + 1, a + 3)]
    V, T = np.array(V), np.array(T)
    c = np.cross(V[T[:, 1], :3] - V[T[:, 0], :3], V[T[:, 2], :3] - V[T[:, 0], :3])
    wrong = (c * V[T[:, 0], 3:6]).sum(1) < 0
    T[wrong] = T[wrong][:, ::-1]
    return V, T


def joined(parts):
    V, T, n = [], [], 0
    for v, t in parts:
        V.append(v)
        T.append(t + n)
        n += len(v)
    return np.concatenate(V), np.concatenate(T)


def mesh(wheels, side):
    """[(vertices, triangles)] for the solid texture and for the one with holes; `wheels` {side: {axle: (z, y, r)}}, side 1 right, -1 left."""
    wheels = wheels[side]
    P, under = path(wheels, side)
    way, out = rows(P)
    solid = [ribbon(P, way, out, X0, OUT, X1, OUT, *FACE, (0, 1)), ribbon(P, way, out, X0, 0.0, X1, 0.0, *INSIDE, (0, -1))]
    solid += [ribbon(P, way, out, x, OUT, x, 0.0, *SIDE, (f, 0)) for x, f in ((X0, -1), (X1, 1))]
    holes = [ribbon(P, way, out, X0, h, X1, h, *(BARS if h == BAR else LOWER), (0, 1)) for h in LAYERS]
    at = lambda h: EDGE[0] + (EDGE[1] - EDGE[0]) * (BAR - h) / 0.106       # noqa: E731
    for x in np.linspace(X0, X1, RIBS):                  # the bars' ends, and inside them sheets as wide as the layers and of their colour
        inner, foot = X0 + 0.001 < x < X1 - 0.001, OUT - 0.002
        top = BAR if min(abs(x - X0 - n) for n in NOTCHES) > 0.026 else NOTCH
        v = (LOWER[0] + 0.1, LOWER[0] + 0.12) if inner else (at(top), at(foot))
        holes.append(ribbon(P, way, out, x, top - 0.0005 * inner, x, foot, *v, (-1 if x < (X0 + X1) / 2 else 1, 0)))
    for i in range(9):                                   # (nothing else of the path may be near a wheel's middle, below it)
        z, y, _ = wheels[i]
        near = np.flatnonzero((np.abs(P[:, 0] - z) < 0.054) & (P[:, 1] < y)).tolist()
        assert near == ([] if i in (0, 8) else [under[7 - i]]), (i, near)
    # the horns: none of their rows near a wheel's middle
    Q = [np.array((*p, w)) for p, w in zip(P, way)]
    for i in range(1, 8):
        Q = crossing(Q, wheels[i][0], wheels[i][1], NEAR + 0.012, NEAR + 0.012)
    Q = crossing(Q, wheels[0][0], wheels[0][1] - s.DROP[0], NEAR + 0.02, NEAR + 0.045)
    Q = np.array(crossing(Q, wheels[8][0], wheels[8][1] - s.DROP[8], NEAR + 0.065, NEAR + 0.03))
    Q, w = Q[:, :2], np.append(Q[:, 2], way[-1])
    o = rows(Q)[1]
    for x in HORNS:                                      # (each has some thickness, by its layers)
        holes += [ribbon(Q, w, o, x + d, FOOT, x + d, HORN, *TEETH, (-1 if d < 0 else 1, 0)) for d in (-0.020, -0.010, 0.0, 0.010, 0.020)]
    for i in (0, 8):
        z, y, r = wheels[i]
        e = 1e-4
        solid.append((np.array([(1.3, y - r - e * k, z + e * (k == 1), 0, -1, 0, 0.0, 0.3) for k in range(3)]), np.array([(0, 1, 2)])))
    res = []
    for V, T in (joined(solid), joined(holes)):
        if side < 0:
            V = V * (-1, 1, 1, -1, 1, 1, 1, 1)
            T = T[:, ::-1]
        for i, (z, y, _) in wheels.items():              # what the game takes for a wheel's: one row, or the speck
            n = ((np.abs(V[:, 2] - z) < 0.0502) & (V[:, 1] < y)).sum()
            assert n == ((0, 2 * (len(LAYERS) + RIBS)) if res else (3, 8))[i not in (0, 8)], (i, n)
        res.append((V, T))
    return res


# ---- the links ----------------------------------------------------------------------------------------------------

def heights(u, x):
    """The outer face's height (mm) at u (mm along a link, 0 to 125) and x (mm across, 0 to 725): a bar, the plate with its pockets, the hinge."""
    bar = 100 - 0.10 * np.clip(np.abs(x - 362.5) - 300, 0, 99) ** 1.6 * 0.6
    step = ss(3, 9, u) * ss(44, 38, u)
    notch = ((np.abs(x - 205) < 26) | (np.abs(x - 520) < 26)) * 12.0
    h = np.full(u.shape, 58.0)
    # pockets between ribs
    edges = np.array([18, 92, 152, 240, 296, 372, 446, 520, 584, 660, 712])
    i = np.clip(np.searchsorted(edges, x) - 1, 0, len(edges) - 2)
    a, b = edges[i], edges[i + 1]
    lean = 8 * np.where(i % 2 == 0, 1, -1) * (u - 68) / 30
    inside = ss(7, 14, x - a + lean) * ss(7, 14, b - x + lean) * ss(48, 54, u) * ss(96, 89, u)
    h -= 40 * inside * (0.75 + 0.25 * np.sin(i * 2.3))
    # knuckles of the hinge: every second one belongs to the next link
    k = np.array([0, 60, 118, 186, 250, 330, 398, 470, 536, 604, 668, 726])
    j = np.clip(np.searchsorted(k, x) - 1, 0, len(k) - 2)
    gap = np.minimum(x - k[j], k[j + 1] - x)
    pin = 30 + 34 * np.sqrt(np.clip(1 - ((u - 112) / 17.0) ** 2, 0, 1))
    knuckle = np.where((u > 95) | (u < 4), pin * ss(1.5, 5, gap), h)
    knuckle = np.where((j % 2 == 0) & (u > 104) & (u < 121), np.minimum(knuckle, 40), knuckle)
    h = np.where((u > 95) | (u < 3), knuckle, h)
    return np.maximum(h, step * (bar - notch)), step > 0.5


def lit(h, mm, noise_, base, shine, fine=1):
    """A height field's colours: light from above and ahead, dark in the holes. h in mm, `mm` for a texel; `fine`: how many times more texels than 512 to a metre."""
    gy, gx = np.gradient(h, mm)
    k = np.sqrt(1 + gx ** 2 + gy ** 2)
    light = 0.62 + 0.38 * np.clip((1 + 0.55 * gx + 0.35 * gy) / k, 0, 1.6)
    wide = h.copy()
    for ax, n in ((0, 9), (1, 9), (0, 5), (1, 5)):
        n *= fine
        wide = sum(np.roll(wide, d, ax) for d in range(-n, n + 1)) / (2 * n + 1)
    hole = np.clip(1 - (wide - h) / 34, 0.18, 1.12)
    c = np.asarray(base, float)[None, None] * (0.80 + 0.36 * noise_)[..., None]
    top = shine[..., None]
    c = c * (1 - top) + np.array((126.0, 120, 110)) * (0.85 + 0.3 * noise_)[..., None] * top
    return c * (light * hole)[..., None]


def slopes(h, size):
    """How steep a band of the belt's texture is along and across; h in mm, `size` mm high and a metre long. Each band by itself: between two of them is no step."""
    along, down = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 / (1000 / h.shape[1]), np.gradient(h, size / len(h), axis=0)
    return np.stack((along, down), 2).clip(-1.2, 1.2)


def textures(noise, dust=(122, 102, 72), dusty=0.4, burnt=False, keep=None):
    """The solid texture and the one with holes, as arrays 0 to 255 from the top (rows v, columns u), and where the second is solid.
    `keep` gets the solid one's slopes along u and v, and its gloss."""
    W, H = 1024, 2048
    slope, gloss = np.zeros((H, W, 2)), np.zeros((H, W))

    def grid(v0, v1, height, size):
        rows_ = np.arange(int(round(v0 * height)), int(round(v1 * height)))
        t = ((rows_ + 0.5) / height - v0) / (v1 - v0)
        u, t = np.meshgrid((np.arange(W) + 0.5) / W * 1000, t)
        return rows_, u, t * size

    def wavy(u, x, scale, seed):                         # noise that repeats after a metre
        a = u / 1000 * 2 * np.pi
        p = np.stack((np.cos(a).ravel() * 0.159, np.sin(a).ravel() * 0.159, x.ravel() / 1000), 1)
        return noise(p, scale, seed).reshape(u.shape)
    rust, mud = (70, 54, 42), np.array(dust, float)
    if burnt:
        rust, mud = (50, 34, 26), np.array((46.0, 41, 37))
    k = 0.0 if burnt else 1.0

    def edge(w, h, n1):
        """A link from the side, w along it and h above the inner face (mm): colour, and where it is solid."""
        shape = ((h > 52) & (w > 4 + 0.12 * (100 - h)) & (w < 43 + 0.30 * (100 - h))) | ((h <= 60) & (w > 3) & (w < 98 - 0.25 * np.abs(h - 30))) | ((h > 10) & (h < 50))
        pin = np.hypot(w - 104, h - 30)
        shape |= pin < 17
        hollow = (np.hypot((w - 66) / 21, (h - 34) / 13) < 1)
        c = np.array(rust, float) * (0.62 + 0.42 * n1 + 0.30 * h / 100)[..., None]
        c = np.where(hollow[..., None], c * 0.45, c)
        c = np.where(((w >= 98 - 0.25 * np.abs(h - 30)) | (w <= 3))[..., None], c * 0.40, c)      # (between two links)
        c = np.where((np.abs(pin - 14) < 2.6)[..., None], c * 0.45, np.where((pin < 11.5)[..., None], c * 1.35, c))
        return np.where((h > 92)[..., None], c * 0.4 + np.array((126.0, 120, 110)) * 0.6 * k + c * 0.6 * (1 - k), c), shape
    solid = np.zeros((H, W, 3))
    r_, u, x = grid(*FACE, H, 725.0)
    h, bar = heights(u % 125, x)
    n1, n2, n3 = wavy(u, x, 60, 1), wavy(u, x, 14, 2), wavy(u, x, 220, 3)
    h = h + 3.0 * (n1 - 0.5) + 1.5 * (n3 - 0.5)
    c = lit(h, 0.8, n1, rust, k * bar * (0.35 + 0.5 * ss(0.35, 0.7, n3)), 2)
    dirt = dusty * ss(70, 28, h) * ss(0.25, 0.7, 0.5 * n2 + 0.5 * n1)
    solid[r_] = c * (1 - dirt[..., None]) + mud * (0.55 + 0.4 * n3[..., None]) * dirt[..., None]
    slope[r_] = slopes(h, 725.0)
    gloss[r_] = k * (0.24 * bar + 0.10 * ss(40, 60, h)) * (1 - dirt) * (0.6 + 0.6 * n3)
    r_, u, x = grid(*INSIDE, H, 725.0)
    w = u % 125
    h = 40.0 + 0 * w
    j = np.floor(x / 65).astype(int)
    h = np.where((w > 100) | (w < 12), np.where(((j % 2 == 0) == (w > 100)), 34.0, 14.0), h)
    for a, b in ((180, 255), (430, 505)):                # where the sprocket's teeth go in
        pass
    h -= 26 * ((np.abs(x - 80) < 26) | (np.abs(x - 440) < 26)) * ss(24, 30, w) * ss(86, 80, w)
    foot = ((np.abs(x - 147) < 15) | (np.abs(x - 373) < 15)) * ss(20, 28, w) * ss(98, 90, w)
    run = ((np.abs(x - 82) < 47) | (np.abs(x - 212) < 47) | (np.abs(x - 307) < 47) | (np.abs(x - 437) < 47) | (np.abs(x - 642) < 42))
    n1, n3 = wavy(u, x, 60, 4), wavy(u, x, 220, 5)
    c = lit(h + 14 * foot + 2 * n1, 0.95, n1, rust, k * run * 0.45 * ss(0.3, 0.7, n3) * (h > 30), 2)
    solid[r_] = c * 0.86 + mud * 0.14 * dusty
    slope[r_] = slopes(h + 14 * foot + 2 * n1, 725.0)
    gloss[r_] = 0.32 * k * run * (h > 30) * (0.5 + 0.6 * n3)
    if keep is not None:
        keep['slope'], keep['gloss'] = slope, gloss
    r_, u, t = grid(*SIDE, H, OUT * 1e3)                 # the belt's edge: the links' outline over the dark between them
    c, shape = edge(u % 125, OUT * 1e3 - t, wavy(u, t, 90, 6))
    solid[r_] = np.where(shape[..., None], c, np.array(rust, float) * 0.30)

    H2 = 1024
    keyed, full = np.zeros((H2, W, 3)), np.zeros((H2, W), bool)
    r_, u, x = grid(*BARS, H2, 725.0)
    h, bar = heights(u % 125, x)
    n1, n3 = wavy(u, x, 60, 1), wavy(u, x, 220, 3)
    w = u % 125
    c = np.array(rust, float) * (0.75 + 0.4 * n1)[..., None]
    shine = k * ss(6, 14, w) * ss(42, 34, w) * (0.55 + 0.4 * ss(0.35, 0.7, n3))
    c = c * (1 - shine[..., None]) + np.array((138.0, 131, 120)) * (0.8 + 0.35 * n1)[..., None] * shine[..., None]
    notch = (np.abs(x - 205) < 26) | (np.abs(x - 520) < 26)
    whole = (w > 4) & (w < 43) & (x > 8) & (x < 717)
    keyed[r_], full[r_] = c, whole & ~notch
    r_, u, x = grid(*LOWER, H2, 725.0)
    w = u % 125
    keyed[r_], full[r_] = np.array(rust, float) * (0.50 + 0.35 * wavy(u, x, 60, 1))[..., None], (w > 4) & (w < 43) & (x > 8) & (x < 717)
    # the edge: t from the bar's top to the inner face
    r_, u, t = grid(*EDGE, H2, 106.0)
    keyed[r_], full[r_] = edge(u % 125, 100 - t, wavy(u, t, 90, 6))
    # the horns: t from their foot to the tip
    r_, u, t = grid(*TEETH, H2, (FOOT - HORN) * 1e3)
    t = t - FOOT * 1e3                                   # (below the foot: in the belt)
    w = np.abs(u % 125 - 58)
    n1 = wavy(u, t, 90, 7)
    half = np.where(t < 62, 37 - 0.30 * np.maximum(t, 0), 0)
    half = np.where(t >= 62, np.sqrt(np.clip(19 ** 2 - (t - 62) ** 2, 0, None)), half)
    c = np.array(rust, float) * (0.62 + 0.5 * n1 + 0.1 * (t > 50))[..., None]
    rub = k * ss(9, 2, half - w) * ss(0.3, 0.7, n1)
    keyed[r_], full[r_] = c * (1 - 0.6 * rub[..., None]) + np.array((130.0, 124, 114)) * 0.6 * rub[..., None], w < half
    return np.clip(solid, 0, 255), np.clip(keyed, 0, 255), full


def save_keyed(px, full, path, key=(38, 31, 25)):
    """A BMP of 256 colours whose first one is the colour key: the game makes its texels holes. That colour is a dark one like the links': what blends in at a hole's edge does not show."""
    h, w = px.shape[:2]
    q = px[full]
    # median cut into 255 colours
    boxes = [np.arange(len(q))]
    while len(boxes) < 255:
        spread = [np.ptp(q[b], axis=0).max() * len(b) ** 0.5 if len(b) > 1 else -1 for b in boxes]
        b = boxes.pop(int(np.argmax(spread)))
        ax = np.argmax(np.ptp(q[b], axis=0))
        b = b[np.argsort(q[b, ax], kind='stable')]
        boxes += [b[:len(b) // 2], b[len(b) // 2:]]
    pal = np.zeros((256, 3))
    pal[0] = key
    index = np.zeros((h, w), np.uint8)
    flat = np.zeros(len(q), np.uint8)
    for i, b in enumerate(boxes, 1):
        c = np.round(q[b].mean(0))
        if (np.abs(c - key) < 9).all():                  # not to be taken for the key when the game has 16 bits for a colour
            d = c - key + 1e-3
            c = np.clip(np.round(key + d * 10 / np.abs(d).max()), 0, 255)           # (away from it by the shortest way)
        pal[i] = c
        flat[b] = i
    index[full] = flat
    head = struct.pack('<2sIHHI', b'BM', 54 + 1024 + w * h, 0, 0, 54 + 1024) + struct.pack('<IiiHHIIiiII', 40, w, h, 1, 8, 0, w * h, 2835, 2835, 256, 256)
    with open(path, 'wb') as f:
        f.write(head + b''.join(bytes((int(b_), int(g), int(r), 0)) for r, g, b_ in pal) + index[::-1].tobytes())
