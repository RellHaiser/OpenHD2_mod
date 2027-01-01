"""The Panzer III's tracks: tiger_tracks.py explains how the game treats a track and how such a mesh is built. Here are this tank's path, its 36 cm links and their textures.

The two sides are not alike: the wheels hang on bars across the hull, and the right side's stand 12 cm further ahead, its return rollers nearly as much.
"""
import numpy as np

import panzer3_source as s
import tiger_tracks as t
from surf import ss

X0, X1 = (v / 1e3 for v in s.TRACK)
WIDE = s.TRACK[1] - s.TRACK[0]
HORNS = (s.MIDDLE / 1e3,)                                    # one row of them, between the two discs of every wheel
RIBS, NOTCH, NOTCHES = 11, 0.089, (0.180,)
SPROCKET, IDLER = 0.386, 0.330                           # the inner face's radius there
LAST = 7                                                 # the idler's number
OUT, BAR, HORN, FOOT, LAYERS, NEAR, LINKS = t.OUT, t.BAR, t.HORN, t.FOOT, t.LAYERS, t.NEAR, t.LINKS

FACE, INSIDE, SIDE = (0.004, 0.476), (0.488, 0.880), (0.892, 0.992)
BARS, LOWER, EDGE, TEETH = (0.005, 0.300), (0.312, 0.607), (0.622, 0.800), (0.815, 0.992)
save_keyed = t.save_keyed


def path(wheels, side):
    """The inner face as rows (z, y), closed, ahead along the ground first; `wheels` {axle: (z, y, r)} of one side (1 right, -1 left). Also the rows right below the road wheels, from behind."""
    hang = {i: (z, y - s.DROP[i], q) for i, (z, y, q) in wheels.items()}
    r = s.WHEEL / 1e3
    front, idler = (*hang[0][:2], SPROCKET), (*hang[LAST][:2], IDLER)
    road = [(*hang[i][:2], r) for i in range(LAST - 1, 0, -1)]

    def tangent(a, b):
        d = np.array((b[0] - a[0], b[1] - a[1]))
        return np.arctan2(d[1], d[0]) - np.pi / 2 + np.arcsin(np.clip((a[2] - b[2]) / np.hypot(*d), -1, 1))

    def arc(c, t0, t1, step=14.0, wide=False):            # wide: steps no smaller than that, so that only one row is right below a small wheel
        n = max(1, int((np.floor if wide else np.ceil)(abs(t1 - t0) / np.radians(step))))
        return [np.array(c[:2]) + c[2] * np.array((np.cos(q), np.sin(q))) for q in np.linspace(t0, t1, n + 1)]
    down = -np.pi / 2
    t1, t3 = tangent(idler, road[0]), tangent(road[-1], front)
    under = [np.array((c[0], c[1] - r)) for c in road]
    low = arc(road[0], t1, down, 13.5, True)[:-1] + under + arc(road[-1], down, t3, 13.5, True)[1:]
    low = [q for q in low if not 0 < min(abs(q[0] - u[0]) for u in under) < 0.05]      # (the belt leaves the first wheel nearly level: only the row right below it may be that near)
    # above: from the sprocket over the three return rollers to the idler, hanging a little between them
    over = [np.array((z / 1e3, (s.ROLLERS[1] + s.ROLLER) / 1e3)) for z in s.ROLLERS[0][side]]
    round_ = arc(front, t3, np.radians(93))
    stops = [round_[-1], *over, np.array((idler[0], idler[1] + IDLER))]
    top = []
    for a, b, sag, at in zip(stops, stops[1:], (0.004, 0.026, 0.022, 0.012), ((1 / 2,), (1 / 3, 2 / 3), (1 / 3, 2 / 3), (1 / 2,))):
        top += [a + (b - a) * q - (0, 4 * sag * q * (1 - q)) for q in at] + [b]
    P = low + round_ + top[:-1] + arc(idler, np.pi / 2, t1 + 2 * np.pi)
    P = [q for i, q in enumerate(P) if np.linalg.norm(q - P[i - 1]) > 0.004]
    first = max(range(len(P)), key=lambda i: P[i][0])
    P = P[first:] + P[:first]
    P = t.crossing(P, front[0], front[1], NEAR + 0.045, NEAR)
    P = np.array(t.crossing(P, idler[0], idler[1], NEAR, NEAR + 0.065))
    return P, [int(np.argmin(np.linalg.norm(P - q, axis=1))) for q in under]


def moved(V, wheels):
    """Which vertices the game moves with a wheel: those right below it."""
    return np.any([(np.abs(V[:, 2] - z) < 0.0502) & (V[:, 1] < y) for z, y, _ in wheels.values()], 0)


def first(part, wheels):
    """A part of the belt with the vertices that the game moves at its front. It notes their numbers once, in the living tank's track, and moves the same numbers in the wreck's: so that one can leave out the others."""
    V, T = part
    order = np.argsort(~moved(V, wheels), kind='stable')
    return V[order], np.argsort(order)[T]


def mesh(wheels, side):
    """[(vertices, triangles)] for the solid texture and for the one with holes; `wheels` {side: {axle: (z, y, r)}}, side 1 right, -1 left."""
    wheels = wheels[side]
    ribbon = t.ribbon
    P, under = path(wheels, side)
    way, out = t.rows(P)
    solid = [ribbon(P, way, out, X0, OUT, X1, OUT, *FACE, (0, 1)), ribbon(P, way, out, X0, 0.0, X1, 0.0, *INSIDE, (0, -1))]
    solid += [ribbon(P, way, out, x, OUT, x, 0.0, *SIDE, (f, 0)) for x, f in ((X0, -1), (X1, 1))]
    holes = [ribbon(P, way, out, X0, h, X1, h, *(BARS if h == BAR else LOWER), (0, 1)) for h in LAYERS]
    at = lambda h: EDGE[0] + (EDGE[1] - EDGE[0]) * (BAR - h) / 0.106       # noqa: E731
    for x in np.linspace(X0, X1, RIBS):
        inner, foot = X0 + 0.001 < x < X1 - 0.001, OUT - 0.002
        top = BAR if min(abs(x - X0 - n) for n in NOTCHES) > 0.026 else NOTCH
        v = (LOWER[0] + 0.1, LOWER[0] + 0.12) if inner else (at(top), at(foot))
        holes.append(ribbon(P, way, out, x, top - 0.0005 * inner, x, foot, *v, (-1 if x < (X0 + X1) / 2 else 1, 0)))
    for i in range(LAST + 1):
        z, y, _ = wheels[i]
        near = np.flatnonzero((np.abs(P[:, 0] - z) < 0.054) & (P[:, 1] < y)).tolist()
        assert near == ([] if i in (0, LAST) else [under[LAST - 1 - i]]), (i, near)
    Q = [np.array((*p, w)) for p, w in zip(P, way)]
    for i in range(1, LAST):
        Q = t.crossing(Q, wheels[i][0], wheels[i][1], NEAR + 0.012, NEAR + 0.012)
    Q = t.crossing(Q, wheels[0][0], wheels[0][1] - s.DROP[0], NEAR + 0.02, NEAR + 0.045)
    Q = np.array(t.crossing(Q, wheels[LAST][0], wheels[LAST][1] - s.DROP[LAST], NEAR + 0.065, NEAR + 0.03))
    Q, w = Q[:, :2], np.append(Q[:, 2], way[-1])
    o = t.rows(Q)[1]
    for x in HORNS:
        holes += [ribbon(Q, w, o, x + d, FOOT, x + d, HORN, *TEETH, (-1 if d < 0 else 1, 0)) for d in (-0.022, -0.007, 0.007, 0.022)]
    for i in (0, LAST):
        z, y, r = wheels[i]
        e = 1e-4
        solid.append((np.array([(HORNS[0], y - r - e * k, z + e * (k == 1), 0, -1, 0, 0.0, 0.3) for k in range(3)]), np.array([(0, 1, 2)])))
    holes = first(t.joined(holes), wheels)
    res = []
    for V, T in (t.joined(solid), holes):
        if side < 0:
            V = V * (-1, 1, 1, -1, 1, 1, 1, 1)
            T = T[:, ::-1]
        for i, (z, y, _) in wheels.items():
            n = ((np.abs(V[:, 2] - z) < 0.0502) & (V[:, 1] < y)).sum()
            assert n == ((0, 2 * (len(LAYERS) + RIBS)) if res else (3, 8))[i not in (0, LAST)], (i, n)
        res.append((V, T))
    return res


# ---- the links ----------------------------------------------------------------------------------------------------

PINS = np.array([0, 42, 84, 132, 156, 204, 228, 276, 318, 361])         # the hinge's knuckles, across


def heights(u, x):
    """The outer face's height (mm) at u (mm along a link, 0 to 125) and x (mm across, 0 to 360): a bar in two halves, windows for the sprocket's teeth, the hinge."""
    m = np.abs(x - 180)
    step = ss(3, 9, u) * ss(44, 38, u)
    bar = 100 - 11.0 * ss(28, 24, m) - 0.02 * np.clip(m - 150, 0, 30) ** 1.8
    h = np.full(u.shape, 57.0)
    window = ss(24, 18, np.abs(m - 96)) * ss(46, 52, u) * ss(98, 91, u)                                # where the teeth come through
    h -= 44 * window
    h -= 26 * ss(26, 20, m) * ss(48, 54, u) * ss(94, 88, u)                                            # the horn is hollow
    h -= 12 * ss(14, 10, np.abs(m - 150)) * ss(48, 54, u) * ss(94, 88, u)
    h += 7 * ((np.abs(m - 47) < 9) | (np.abs(m - 128) < 7) | (m > 170)) * ss(44, 50, u) * ss(100, 94, u)     # ribs beside them
    j = np.clip(np.searchsorted(PINS, x) - 1, 0, len(PINS) - 2)
    gap = np.minimum(x - PINS[j], PINS[j + 1] - x)
    pin = 28 + 34 * np.sqrt(np.clip(1 - ((u - 112) / 16.0) ** 2, 0, 1))
    knuckle = np.where((u > 96) | (u < 3), pin * ss(1.5, 5, gap), h)
    knuckle = np.where((j % 2 == 0) & (u > 104) & (u < 121), np.minimum(knuckle, 38), knuckle)
    h = np.where((u > 96) | (u < 3), knuckle, h)
    return np.maximum(h, step * bar), step > 0.5


def textures(noise, dust=(122, 102, 72), dusty=0.4, burnt=False, keep=None):
    """The solid texture and the one with holes, as arrays 0 to 255 from the top (rows v, columns u), and where the second is solid.
    `keep` gets the solid one's slopes along u and v, and its gloss."""
    W, H = 1024, 1024
    slope, gloss = np.zeros((H, W, 2)), np.zeros((H, W))

    def grid(v0, v1, size):
        rows_ = np.arange(int(round(v0 * H)), int(round(v1 * H)))
        q = ((rows_ + 0.5) / H - v0) / (v1 - v0)
        u, q = np.meshgrid((np.arange(W) + 0.5) / W * 1000, q)
        return rows_, u, q * size

    def wavy(u, x, scale, seed):                         # noise that repeats after a metre
        a = u / 1000 * 2 * np.pi
        p = np.stack((np.cos(a).ravel() * 0.159, np.sin(a).ravel() * 0.159, x.ravel() / 1000), 1)
        return noise(p, scale, seed).reshape(u.shape)
    rust, mud = (64, 56, 49), np.array(dust, float)
    if burnt:
        rust, mud = (50, 34, 26), np.array((46.0, 41, 37))
    k = 0.0 if burnt else 1.0
    bright = np.array((112.0, 106, 97))

    def edge(w, h, n1):
        """A link from the side, w along it and h above the inner face (mm): colour, and where it is solid."""
        shape = ((h > 52) & (w > 4 + 0.12 * (100 - h)) & (w < 43 + 0.30 * (100 - h))) | ((h <= 60) & (w > 3) & (w < 98 - 0.25 * np.abs(h - 30))) | ((h > 12) & (h < 48))
        pin = np.hypot(w - 108, h - 30)
        shape |= pin < 16
        c = np.array(rust, float) * (0.62 + 0.42 * n1 + 0.30 * h / 100)[..., None]
        c = np.where(((w >= 98 - 0.25 * np.abs(h - 30)) | (w <= 3))[..., None], c * 0.40, c)
        c = np.where((np.abs(pin - 13) < 2.4)[..., None], c * 0.45, np.where((pin < 10.5)[..., None], c * 1.35, c))
        return np.where((h > 92)[..., None], c * 0.4 + bright * 0.6 * k + c * 0.6 * (1 - k), c), shape
    solid = np.zeros((H, W, 3))
    r_, u, x = grid(*FACE, WIDE)
    h, bar = heights(u % 125, x)
    n1, n2, n3 = wavy(u, x, 60, 1), wavy(u, x, 14, 2), wavy(u, x, 220, 3)
    h = h + 3.0 * (n1 - 0.5) + 1.5 * (n3 - 0.5)
    c = t.lit(h, 1.7, n1, rust, k * bar * (0.35 + 0.5 * ss(0.35, 0.7, n3)))
    dirt = dusty * ss(70, 28, h) * ss(0.25, 0.7, 0.5 * n2 + 0.5 * n1)
    solid[r_] = c * (1 - dirt[..., None]) + mud * (0.55 + 0.4 * n3[..., None]) * dirt[..., None]
    slope[r_] = t.slopes(h, WIDE)
    gloss[r_] = k * (0.24 * bar + 0.10 * ss(40, 57, h)) * (1 - dirt) * (0.6 + 0.6 * n3)
    r_, u, x = grid(*INSIDE, WIDE)
    w, m = u % 125, np.abs(x - 180)
    j = np.clip(np.searchsorted(PINS, x) - 1, 0, 8)
    h = np.where((w > 100) | (w < 12), np.where((j % 2 == 0) == (w > 100), 34.0, 14.0), 40.0)
    h -= 30 * ss(24, 18, np.abs(m - 96)) * ss(40, 46, w) * ss(98, 92, w)
    foot = ss(34, 24, m) * ss(24, 32, w) * ss(98, 90, w)
    n1, n3 = wavy(u, x, 60, 4), wavy(u, x, 220, 5)
    run = (m > 45) & (m < 140)
    c = t.lit(h + 14 * foot + 2 * n1, 1.9, n1, rust, k * run * 0.50 * ss(0.3, 0.7, n3) * (h > 30))
    solid[r_] = c * 0.88 + mud * 0.12 * dusty
    slope[r_] = t.slopes(h + 14 * foot + 2 * n1, WIDE)
    gloss[r_] = 0.32 * k * run * (h > 30) * (0.5 + 0.6 * n3)
    if keep is not None:
        keep['slope'], keep['gloss'] = slope, gloss
    r_, u, q = grid(*SIDE, OUT * 1e3)
    c, shape = edge(u % 125, OUT * 1e3 - q, wavy(u, q, 90, 6))
    solid[r_] = np.where(shape[..., None], c, np.array(rust, float) * 0.30)

    keyed, full = np.zeros((H, W, 3)), np.zeros((H, W), bool)
    r_, u, x = grid(*BARS, WIDE)
    w, m = u % 125, np.abs(x - 180)
    n1, n3 = wavy(u, x, 60, 1), wavy(u, x, 220, 3)
    c = np.array(rust, float) * (0.75 + 0.4 * n1)[..., None]
    shine = k * ss(6, 14, w) * ss(42, 34, w) * (0.45 + 0.3 * ss(0.2, 0.8, 0.5 * n1 + 0.5 * n3))
    c = c * (1 - shine[..., None]) + np.array((112.0, 106, 97)) * (0.8 + 0.35 * n1)[..., None] * shine[..., None]
    whole = (w > 4) & (w < 43) & (x > 6) & (x < WIDE - 6)
    keyed[r_], full[r_] = c, whole & (m >= 26)
    r_, u, x = grid(*LOWER, WIDE)
    w = u % 125
    keyed[r_], full[r_] = np.array(rust, float) * (0.50 + 0.35 * wavy(u, x, 60, 1))[..., None], (w > 4) & (w < 43) & (x > 6) & (x < WIDE - 6)
    r_, u, q = grid(*EDGE, 106.0)
    keyed[r_], full[r_] = edge(u % 125, 100 - q, wavy(u, q, 90, 6))
    r_, u, q = grid(*TEETH, (FOOT - HORN) * 1e3)         # the horns: from their foot to the tip
    q = q - FOOT * 1e3
    w = np.abs(u % 125 - 60)
    n1 = wavy(u, q, 90, 7)
    half = np.where(q < 58, 36 - 0.28 * np.maximum(q, 0), np.sqrt(np.clip(21 ** 2 - (q - 58) ** 2, 0, None)))
    c = np.array(rust, float) * (0.62 + 0.5 * n1 + 0.1 * (q > 50))[..., None]
    rub = k * ss(9, 2, half - w) * ss(0.3, 0.7, n1)
    keyed[r_], full[r_] = c * (1 - 0.6 * rub[..., None]) + np.array((130.0, 124, 114)) * 0.6 * rub[..., None], w < half
    return np.clip(solid, 0, 255), np.clip(keyed, 0, 255), full
