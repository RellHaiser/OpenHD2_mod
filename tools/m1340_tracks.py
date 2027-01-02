"""The M13/40's tracks: tiger_tracks.py explains how the game treats a track and how such a mesh is built. Here are this tank's path, its 26 cm links and their textures.

84 links to a side, 125 mm each: castings with a bar across, one guide horn in the middle, two openings for the sprocket's rings of teeth. They are only 54 mm thick, so a speck above each road wheel's place
tells the game how high the belt lies (halftrack_tracks.py and m1340_source.READ).
"""
import numpy as np

import m1340_source as s
import tiger_tracks as t
from panzer3_tracks import first, moved                  # noqa: F401
from surf import ss

X0, X1 = (v / 1e3 for v in s.TRACK)
WIDE, HALF = s.TRACK[1] - s.TRACK[0], (s.TRACK[1] - s.TRACK[0]) / 2
MID = s.MIDDLE / 1e3
OUT, BAR, HORN, FOOT = 0.034, s.BELT / 1e3, 0.068, 0.010             # the belt's outer face, the bars' tops; how high the horns are, how deep their feet go into the belt
GUIDE = s.SPECK / 1e3
LAYERS, RIBS, PAD = (0.040, 0.047, 0.054), 5, 0.004
NEAR, LINKS, LAST = t.NEAR, t.LINKS, s.LAST
SPROCKET, IDLER = 0.348, s.IDLER / 1e3 + 0.001           # the inner face's radius there

FACE, INSIDE, SIDE = (0.004, 0.440), (0.452, 0.888), (0.900, 0.992)
BARS, LOWER, EDGE, TEETH = (0.005, 0.360), (0.372, 0.727), (0.742, 0.850), (0.865, 0.992)
save_keyed = t.save_keyed


def path(wheels, side=1):
    """The inner face as rows (z, y), closed, ahead along the ground first; `wheels` {axle: (z, y, r)} of one side; both have the same path. Also the rows right below the road wheels, from behind."""
    hang = {i: (z, y - s.DROP[i]) for i, (z, y, _) in wheels.items()}
    r = s.WHEEL / 1e3
    front, idler = (*hang[0], SPROCKET), (*hang[LAST], IDLER)
    road = [(*hang[i], r) for i in range(LAST - 1, 0, -1)]

    def tangent(a, b):
        d = np.array((b[0] - a[0], b[1] - a[1]))
        return np.arctan2(d[1], d[0]) - np.pi / 2 + np.arcsin(np.clip((a[2] - b[2]) / np.hypot(*d), -1, 1))

    def arc(c, t0, t1, step=13.0):
        n = max(1, int(np.ceil(abs(t1 - t0) / np.radians(step))))
        return [np.array(c[:2]) + c[2] * np.array((np.cos(q), np.sin(q))) for q in np.linspace(t0, t1, n + 1)]

    def leaving(c, q, k):
        """The rows where the belt leaves the first or the last road wheel `c`: none nearer to its middle than the game allows."""
        rows_ = [p for p in arc(c, -np.pi / 2, q, 8) if abs(p[0] - c[0]) > NEAR + 0.004]
        if not rows_:                                    # (it rises so gently that it leaves the wheel almost below its axle: a place further along the belt)
            p = arc(c, -np.pi / 2, q)[-1]
            way = np.array((-np.sin(q), np.cos(q))) * k
            rows_ = [p + way * (NEAR + 0.006 - abs(p[0] - c[0])) / abs(way[0])]
        return rows_
    t1, t3 = tangent(idler, road[0]), tangent(road[-1], front)
    under = [np.array((c[0], c[1] - r)) for c in road]
    low = leaving(road[0], t1, -1)[::-1] + under + leaving(road[-1], t3, 1)
    # above: from the sprocket over the three return rollers to the idler, hanging a little between them
    over = [np.array((z / 1e3, (y + s.ROLLER - s.DOWN) / 1e3 + 0.001)) for z, y in s.ROLLERS]
    round_ = arc(front, t3, np.radians(91))
    stops = [round_[-1], *over, np.array((idler[0], idler[1] + IDLER))]
    top = []
    for a, b, sag, n in zip(stops, stops[1:], (0.008, 0.030, 0.030, 0.010), (3, 5, 5, 3)):
        top += [a + (b - a) * q - (0, 4 * sag * q * (1 - q)) for q in (i / n for i in range(1, n))] + [b]
    P = low + round_ + top[:-1] + arc(idler, np.pi / 2, t1 + 2 * np.pi)
    P = [q for i, q in enumerate(P) if np.linalg.norm(q - P[i - 1]) > 0.004]
    begin = max(range(len(P)), key=lambda i: P[i][0])
    P = P[begin:] + P[:begin]
    P = t.crossing(P, front[0], front[1], NEAR + 0.035, NEAR)
    P = np.array(t.crossing(P, idler[0], idler[1], NEAR, NEAR + 0.035))
    return P, [int(np.argmin(np.linalg.norm(P - q, axis=1))) for q in under]


def mesh(wheels, side):
    """[(vertices, triangles)] for the solid texture and for the one with holes; `wheels` {side: {axle: (z, y, r)}}, side 1 right, -1 left."""
    wheels = wheels[side]
    ribbon = t.ribbon
    P, under = path(wheels)
    way, out = t.rows(P)
    solid = [ribbon(P, way, out, X0, OUT, X1, OUT, *FACE, (0, 1)), ribbon(P, way, out, X0, 0.0, X1, 0.0, *INSIDE, (0, -1))]
    solid += [ribbon(P, way, out, x, OUT, x, 0.0, *SIDE, (f, 0)) for x, f in ((X0, -1), (X1, 1))]
    x0, x1 = X0 + PAD, X1 - PAD
    cut = lambda band: tuple(band[0] + (band[1] - band[0]) * q for q in (PAD / (X1 - X0), 1 - PAD / (X1 - X0)))      # noqa: E731
    holes = [ribbon(P, way, out, x0, h, x1, h, *cut(BARS if h == BAR else LOWER), (0, 1)) for h in LAYERS]
    at = lambda h: EDGE[0] + (EDGE[1] - EDGE[0]) * (BAR - h) / 0.022       # noqa: E731
    for x in np.linspace(x0, x1, RIBS):
        inner, foot = x0 + 0.001 < x < x1 - 0.001, OUT - 0.002
        v = (LOWER[0] + 0.1, LOWER[0] + 0.12) if inner else (at(BAR), at(foot))
        holes.append(ribbon(P, way, out, x, BAR - 0.0005 * inner, x, foot, *v, (-1 if x < (X0 + X1) / 2 else 1, 0)))
    for i in range(LAST + 1):
        z, y, _ = wheels[i]
        near = np.flatnonzero((np.abs(P[:, 0] - z) < 0.054) & (P[:, 1] < y)).tolist()
        assert near == ([] if i in (0, LAST) else [under[LAST - 1 - i]]), (i, near)
    Q = [np.array((*p, w)) for p, w in zip(P, way)]
    for i in range(1, LAST):
        Q = t.crossing(Q, wheels[i][0], wheels[i][1], NEAR + 0.012, NEAR + 0.012)
    for i in (0, LAST):
        Q = t.crossing(Q, wheels[i][0], wheels[i][1] - s.DROP[i], NEAR + (0.02 if i else 0.045), NEAR + (0.045 if i else 0.02))
    Q = np.array(Q)
    Q, w = Q[:, :2], np.append(Q[:, 2], way[-1])
    o = t.rows(Q)[1]
    holes += [ribbon(Q, w, o, MID + d, FOOT, MID + d, -HORN, *TEETH, (-1 if d < 0 else 1, 0)) for d in (-0.015, -0.005, 0.005, 0.015)]
    e = 1e-4
    for i, (z, y, r) in wheels.items():                  # the specks
        top = y - r if i in (0, LAST) else P[under[LAST - 1 - i]][1] + GUIDE
        solid.append((np.array([(MID, top - e * k, z + e * (k == 1), 0, -1, 0, 0.0, 0.3) for k in range(3)]), np.array([(0, 1, 2)])))
    res = []
    for V, T in (t.joined(solid), first(t.joined(holes), wheels)):
        if side < 0:
            V = V * (-1, 1, 1, -1, 1, 1, 1, 1)
            T = T[:, ::-1]
        for i, (z, y, _) in wheels.items():
            n = ((np.abs(V[:, 2] - z) < 0.0502) & (V[:, 1] < y)).sum()
            assert n == ((0, 2 * (len(LAYERS) + RIBS)) if res else (3, 11))[i not in (0, LAST)], (i, n)
        res.append((V, T))
    return res


# ---- the links ----------------------------------------------------------------------------------------------------

PINS = np.array([0, 38, 76, 100, 160, 184, 222, 260])    # the hinge's knuckles, across


def heights(u, x):
    """The outer face's height (mm) at u (mm along a link, 0 to 125) and x (mm across, 0 to 260): the bar, the openings for the teeth, the hinge; and where the bar is."""
    m = np.abs(x - HALF)
    bar = ss(8, 12, u) * ss(40, 35, u) * ss(HALF - 4, HALF - 10, m)
    h = np.full(u.shape, 31.0)
    h -= 25 * ss(31, 27, np.abs(m - 42)) * ss(46, 52, u) * ss(98, 91, u)                                            # two openings, the horn's foot between them
    h -= 8 * ss(12, 8, np.abs(m - 112)) * ss(48, 54, u) * ss(94, 88, u)
    h += 19 * ss(10, 6, np.abs(m - 88)) * ss(42, 47, u) * ss(84, 76, u)                                            # a lug on both sides
    j = np.clip(np.searchsorted(PINS, x) - 1, 0, len(PINS) - 2)
    gap = np.minimum(x - PINS[j], PINS[j + 1] - x)
    pin = 14 + 20 * np.sqrt(np.clip(1 - ((u - 113) / 13.0) ** 2, 0, 1))
    knuckle = pin * ss(1.0, 4, gap)
    knuckle = np.where((j % 2 == 0) & (u > 104) & (u < 121), np.minimum(knuckle, 24), knuckle)
    h = np.where((u > 99) | (u < 2), knuckle, h)
    return np.maximum(h, 54 * bar), bar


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
    rust, mud = (70, 61, 52), np.array(dust, float)
    if burnt:
        rust, mud = (50, 34, 26), np.array((46.0, 41, 37))
    k = 0.0 if burnt else 1.0
    bright = np.array((118.0, 111, 100))

    def edge(w, h, n1):
        """A link from the side, w along it and h above the inner face (mm): colour, and where it is solid."""
        shape = ((h > 28) & (w > 7 + 0.1 * (54 - h)) & (w < 41 - 0.1 * (54 - h))) | ((h <= 33) & (w > 3) & (w < 100 - 0.25 * np.abs(h - 17)))
        pin = np.hypot(w - 112, h - 17)
        shape |= pin < 14
        c = np.array(rust, float) * (0.66 + 0.42 * n1 + 0.30 * h / 54)[..., None]
        c = np.where(((w >= 100 - 0.25 * np.abs(h - 17)) | (w <= 3))[..., None], c * 0.45, c)
        c = np.where((np.abs(pin - 11) < 2)[..., None], c * 0.45, np.where((pin < 8.5)[..., None], c * 1.35, c))
        return np.where((h > 49)[..., None], c * 0.4 + bright * 0.6 * k + c * 0.6 * (1 - k), c), shape
    solid = np.zeros((H, W, 3))
    r_, u, x = grid(*FACE, WIDE)
    h, bar = heights(u % 125, x)
    n1, n2, n3 = wavy(u, x, 60, 1), wavy(u, x, 14, 2), wavy(u, x, 220, 3)
    h = h + 2.0 * (n1 - 0.5) + 1.0 * (n3 - 0.5)
    c = t.lit(h * 1.5, 1.0, n1, rust, k * bar * (0.35 + 0.5 * ss(0.35, 0.7, n3)), 2)
    dirt = dusty * ss(38, 16, h) * ss(0.25, 0.7, 0.5 * n2 + 0.5 * n1)
    solid[r_] = c * (1 - dirt[..., None]) + mud * (0.55 + 0.4 * n3[..., None]) * dirt[..., None]
    slope[r_] = t.slopes(h, WIDE)
    gloss[r_] = k * (0.24 * bar + 0.10 * ss(22, 32, h)) * (1 - dirt) * (0.6 + 0.6 * n3)
    r_, u, x = grid(*INSIDE, WIDE)
    w, m = u % 125, np.abs(x - HALF)
    j = np.clip(np.searchsorted(PINS, x) - 1, 0, len(PINS) - 2)
    h = np.where((w > 102) | (w < 10), np.where((j % 2 == 0) == (w > 102), 24.0, 10.0), 28.0)
    h -= 22 * ss(31, 27, np.abs(m - 42)) * ss(44, 50, w) * ss(98, 92, w)
    foot = ss(15, 10, m) * ss(26, 34, w) * ss(98, 90, w)
    n1, n3 = wavy(u, x, 60, 4), wavy(u, x, 220, 5)
    run = (m > 26) & (m < 80)
    c = t.lit((h + 10 * foot + 2 * n1) * 1.5, 1.2, n1, rust, k * run * 0.50 * ss(0.3, 0.7, n3) * (h > 20), 2)
    solid[r_] = c * (1 - 0.3 * dusty) + mud * 0.3 * dusty * (0.7 + 0.5 * n3[..., None])
    slope[r_] = t.slopes(h + 10 * foot + 2 * n1, WIDE)
    gloss[r_] = 0.32 * k * run * (h > 20) * (0.5 + 0.6 * n3)
    if keep is not None:
        keep['slope'], keep['gloss'] = slope, gloss
    r_, u, q = grid(*SIDE, OUT * 1e3)
    c, shape = edge(u % 125, OUT * 1e3 - q, wavy(u, q, 90, 6))
    solid[r_] = np.where(shape[..., None], c, np.array(rust, float) * 0.30)

    keyed, full = np.zeros((H, W, 3)), np.zeros((H, W), bool)
    r_, u, x = grid(*BARS, WIDE)
    w = u % 125
    n1, n3 = wavy(u, x, 60, 1), wavy(u, x, 220, 3)
    c = np.array(rust, float) * (0.78 + 0.4 * n1)[..., None]
    shine = k * ss(9, 15, w) * ss(39, 33, w) * (0.45 + 0.3 * ss(0.2, 0.8, 0.5 * n1 + 0.5 * n3))
    c = c * (1 - shine[..., None]) + bright * (0.8 + 0.35 * n1)[..., None] * shine[..., None]
    whole = lambda w, x: (w > 8) & (w < 40) & (np.abs(x - HALF) < HALF - 5 - 0.5 * np.clip(14 - w, 0, 9))               # noqa: E731
    keyed[r_], full[r_] = c, whole(w, x)
    r_, u, x = grid(*LOWER, WIDE)
    keyed[r_], full[r_] = np.array(rust, float) * (0.50 + 0.35 * wavy(u, x, 60, 1))[..., None], whole(u % 125, x)
    r_, u, q = grid(*EDGE, 22.0)
    keyed[r_], full[r_] = edge(u % 125, 54 - q, wavy(u, q, 90, 6))
    full[r_] &= (u % 125 > 7) & (u % 125 < 41)
    r_, u, q = grid(*TEETH, (FOOT + HORN) * 1e3)         # the horns: from their foot to the tip
    q = q - FOOT * 1e3
    w = np.abs(u % 125 - 62)
    n1 = wavy(u, q, 90, 7)
    half = np.where(q < 50, 31 - 0.24 * np.maximum(q, 0), np.sqrt(np.clip(19 ** 2 - (q - 49) ** 2, 0, None)))
    c = np.array(rust, float) * (0.66 + 0.5 * n1 + 0.1 * (q > 36))[..., None]
    rub = k * ss(9, 2, half - w) * ss(0.3, 0.7, n1)
    keyed[r_], full[r_] = c * (1 - 0.6 * rub[..., None]) + np.array((130.0, 124, 114)) * 0.6 * rub[..., None], w < half
    return np.clip(solid, 0, 255), np.clip(keyed, 0, 255), full
