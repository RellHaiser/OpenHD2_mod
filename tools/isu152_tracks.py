"""The ISU-152's tracks: tiger_tracks.py explains how the game treats a track and how such a mesh is built. Here are this vehicle's path, over three rollers, its links and their textures.

A link is 650 mm wide: a bar right across, its ends set back, two windows where the sprocket's teeth come through; every second one has a horn in the middle of its inside. The real ones are 162 mm long;
here six go to the metre, because the game wants a whole number.
"""
import numpy as np

import isu152_source as s
import tiger_tracks as t
from surf import ss

X0, X1 = (v / 1e3 for v in s.TRACK)
WIDE, HALF = s.TRACK[1] - s.TRACK[0], (s.TRACK[1] - s.TRACK[0]) / 2
MID = s.MIDDLE / 1e3
PAD = 0.010                                              # the bars end so far from the track's edges
SPROCKET, IDLER = 0.316, 0.277                           # the inner face's radius there
LAST = s.LAST
OUT, BAR, HORN, FOOT, LAYERS, NEAR = t.OUT, t.BAR, -0.092, t.FOOT, t.LAYERS, t.NEAR
LINKS = 6
PITCH = 1000.0 / LINKS
RIBS = 13
TOOTH = 208.0                                            # the windows, from the middle
# What is where in the textures, from the top (v): the solid one, the one with holes
FACE, INSIDE, SIDE = (0.004, 0.500), (0.510, 0.910), (0.920, 0.996)
BARS, LOWER, EDGE, TEETH = (0.005, 0.300), (0.312, 0.607), (0.622, 0.800), (0.815, 0.992)
PINS = np.array([0, 58, 128, 204, 276, 374, 446, 522, 592, 650.0])      # the hinge's knuckles, across
save_keyed = t.save_keyed


def path(wheels, side=1):
    """The inner face as rows (z, y), closed, ahead along the ground first; `wheels` {axle: (z, y, r)} of one side; both have the same path. Also the rows right below the road wheels, from behind."""
    hang = {i: (z, y - s.DROP[i], q) for i, (z, y, q) in wheels.items()}
    r = s.WHEEL / 1e3
    front, rear = (*hang[0][:2], IDLER), (*hang[LAST][:2], SPROCKET)
    road = [(*hang[i][:2], r) for i in range(LAST - 1, 0, -1)]

    def tangent(a, b):
        d = np.array((b[0] - a[0], b[1] - a[1]))
        return np.arctan2(d[1], d[0]) - np.pi / 2 + np.arcsin(np.clip((a[2] - b[2]) / np.hypot(*d), -1, 1))

    def arc(c, t0, t1, step=11.0):
        n = max(1, int(np.ceil(abs(t1 - t0) / np.radians(step))))
        return [np.array(c[:2]) + c[2] * np.array((np.cos(q), np.sin(q))) for q in np.linspace(t0, t1, n + 1)]
    down = -np.pi / 2
    t1, t3 = tangent(rear, road[0]), tangent(road[-1], front)
    under = [np.array((c[0], c[1] - r)) for c in road]
    low = arc(road[0], t1, down) + under[1:-1] + arc(road[-1], down, t3)
    round_ = arc(front, t3, np.radians(96))
    top, a = [], round_[-1]                              # over the rollers, hanging between them
    y = (s.ROLLERS[1] - s.DOWN + s.ROLLER) / 1e3 + 0.002
    stops = [np.array(((z + s.SHIFT) / 1e3, y)) for z in s.ROLLERS[0]] + [np.array((rear[0], rear[1] + SPROCKET))]
    for b, sag in zip(stops, (0.016, 0.030, 0.028, 0.012)):
        n = max(3, int(round(abs(b[0] - a[0]) / 0.26)))
        top += [a + (b - a) * q - (0, 4 * sag * q * (1 - q)) for q in (i / n for i in range(1, n + (b is not stops[-1])))]
        a = b
    P = low + round_ + top + arc(rear, np.pi / 2, t1 + 2 * np.pi)
    P = [q for i, q in enumerate(P) if np.linalg.norm(q - P[i - 1]) > 0.004]
    first = max(range(len(P)), key=lambda i: P[i][0])
    P = P[first:] + P[:first]
    for z, y, _ in road:                                 # only one row is right below a wheel
        P = [q for q in P if abs(q[0] - z) < 0.002 or abs(q[0] - z) > 0.0575 or q[1] > y]
    P = t.crossing(P, front[0], front[1], NEAR + 0.045, NEAR)
    P = np.array(t.crossing(P, rear[0], rear[1], NEAR, NEAR + 0.045))
    return P, [int(np.argmin(np.linalg.norm(P - q, axis=1))) for q in under]


def rows(P):
    """tiger_tracks.rows for this track: the horns want a whole number of pairs of links."""
    way, out = t.rows(P)
    length = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum()
    return way * round(length * LINKS / 2) * 2 / LINKS / way[-1], out


def mesh(wheels, side):
    """[(vertices, triangles)] for the solid texture and for the one with holes; `wheels` {side: {axle: (z, y, r)}}, side 1 right, -1 left."""
    wheels = wheels[side]
    ribbon = t.ribbon
    P, under = path(wheels)
    way, out = rows(P)
    solid = [ribbon(P, way, out, X0, OUT, X1, OUT, *FACE, (0, 1)), ribbon(P, way, out, X0, 0.0, X1, 0.0, *INSIDE, (0, -1))]
    solid += [ribbon(P, way, out, x, OUT, x, 0.0, *SIDE, (f, 0)) for x, f in ((X0, -1), (X1, 1))]
    b0, b1 = X0 + PAD, X1 - PAD
    holes = [ribbon(P, way, out, b0, h, b1, h, *(BARS if h == BAR else LOWER), (0, 1)) for h in LAYERS]
    at = lambda h: EDGE[0] + (EDGE[1] - EDGE[0]) * (BAR - h) / 0.106       # noqa: E731
    for x in np.linspace(b0, b1, RIBS):
        inner, foot = b0 + 0.001 < x < b1 - 0.001, OUT - 0.002
        v = LOWER[0] + (LOWER[1] - LOWER[0]) * (x - b0) / (b1 - b0)         # (inside them sheets with the bar's colour and outline at that place)
        v = (v, v + 0.002) if inner else (at(BAR), at(foot))
        holes.append(ribbon(P, way, out, x, BAR - 0.0005 * inner, x, foot, *v, (-1 if x < (X0 + X1) / 2 else 1, 0)))
    for i in range(LAST + 1):
        z, y, _ = wheels[i]
        near = np.flatnonzero((np.abs(P[:, 0] - z) < 0.054) & (P[:, 1] < y)).tolist()
        assert near == ([] if i in (0, LAST) else [under[LAST - 1 - i]]), (i, near)
    Q = [np.array((*p, w)) for p, w in zip(P, way)]
    for i in range(1, LAST):
        Q = t.crossing(Q, wheels[i][0], wheels[i][1], NEAR + 0.012, NEAR + 0.012)
    Q = t.crossing(Q, wheels[0][0], wheels[0][1] - s.DROP[0], NEAR + 0.02, NEAR + 0.045)
    Q = np.array(t.crossing(Q, wheels[LAST][0], wheels[LAST][1] - s.DROP[LAST], NEAR + 0.045, NEAR + 0.03))
    Q, w = Q[:, :2], np.append(Q[:, 2], way[-1])
    o = t.rows(Q)[1]
    holes += [ribbon(Q, w, o, MID + d, FOOT, MID + d, HORN, *TEETH, (-1 if d < 0 else 1, 0)) for d in (-0.024, -0.008, 0.008, 0.024)]
    for i in (0, LAST):
        z, y, _ = wheels[i]
        e, r = 1e-4, (s.SPROCKET if i else s.IDLER) / 1e3
        solid.append((np.array([(MID, y - r - e * k, z + e * (k == 1), 0, -1, 0, 0.0, 0.3) for k in range(3)]), np.array([(0, 1, 2)])))
    res = []
    for V, T in (t.joined(solid), t.joined(holes)):
        if side < 0:
            V = V * (-1, 1, 1, -1, 1, 1, 1, 1)
            T = T[:, ::-1]
        for i, (z, y, _) in wheels.items():
            n = ((np.abs(V[:, 2] - z) < 0.0502) & (V[:, 1] < y)).sum()
            assert n == ((0, 2 * (len(LAYERS) + RIBS)) if res else (3, 8))[i not in (0, LAST)], (i, n)
        res.append((V, T))
    return res


# ---- the links ----------------------------------------------------------------------------------------------------

def windows(m, u):
    """Where the sprocket's teeth come through: m mm from the middle, u along the link."""
    return ss(30, 24, np.abs(m - TOOTH)) * ss(78, 84, u) * ss(136, 129, u)


def setback(m):
    """How far along the link the bar lies, m mm from the middle: straight in the middle, its ends set back in two steps."""
    return 14 * ss(96, 116, m) + 14 * ss(238, 262, m)


def bars(u, x, soft=4.0):
    """Where the bar is, 0 to 1."""
    m = np.abs(x - HALF)
    v = u - 26 - setback(m)
    return ss(0, soft, v) * ss(34, 34 - soft, v) * ss(HALF - PAD * 1e3 + 2, HALF - PAD * 1e3 - 4, m)


def heights(u, x):
    """The outer face's height (mm) at u (mm along a link of 167) and x (mm across, 0 to 650): the bar, the plate with ribs and windows, the hinge."""
    m = np.abs(x - HALF)
    bar = bars(u, x, 8.0)
    h = np.full(u.shape, 50.0)
    ribs = np.maximum.reduce([ss(9, 5, np.abs(m - q)) for q in (62, 312)]) * ss(12, 20, u) * ss(140, 130, u)
    h = np.where((u > 12) & (u < 140), 38 + 18 * ribs, h)
    h -= 40 * windows(m, u)
    j = np.clip(np.searchsorted(PINS, x) - 1, 0, len(PINS) - 2)
    gap = np.minimum(x - PINS[j], PINS[j + 1] - x)
    v = np.where(u < 14, u + PITCH, u)
    pin = 30 + 26 * np.sqrt(np.clip(1 - ((v - 154) / 20.0) ** 2, 0, 1))
    knuckle = pin * (0.45 + 0.55 * ss(1.0, 3.5, gap))
    first = j % 2 == 0                                   # every second knuckle belongs to the next link, and lies a little further on
    knuckle = np.where(first & (v < 141), np.minimum(knuckle, 28), knuckle)
    knuckle = np.where(~first & (v > 167), np.minimum(knuckle, 28), knuckle)
    h = np.where(v > 134, knuckle, h)
    return np.maximum(h, bar * 100), bar > 0.5


def textures(noise, dust=(122, 102, 72), dusty=0.4, burnt=False, keep=None):
    """The solid texture and the one with holes, as arrays 0 to 255 from the top (rows v, columns u), and where the second is solid. `keep` gets the solid one's relief (mm) and gloss."""
    W, H = 1024, 1024

    def grid(v0, v1, size):
        rows_ = np.arange(int(round(v0 * H)), int(round(v1 * H)))
        q = ((rows_ + 0.5) / H - v0) / (v1 - v0)
        u, q = np.meshgrid((np.arange(W) + 0.5) / W * 1000, q)
        return rows_, u, q * size

    def wavy(u, x, scale, seed):                         # noise that repeats after a metre
        a = u / 1000 * 2 * np.pi
        p = np.stack((np.cos(a).ravel() * 0.159, np.sin(a).ravel() * 0.159, x.ravel() / 1000), 1)
        return noise(p, scale, seed).reshape(u.shape)
    rust, mud = (69, 60, 50), np.array(dust, float)
    if burnt:
        rust, mud = (50, 34, 26), np.array((46.0, 41, 37))
    k = 0.0 if burnt else 1.0
    bright = np.array((116.0, 109, 99))

    def edge(w, h, n1, bar):
        """A link from the side, w along it and h above the inner face (mm): colour, and where it is solid."""
        if bar:
            v = w - 26 - setback(HALF)
            shape = (h > 48) & (v > 0.06 * (100 - h) - 5) & (v < 34 + 0.25 * (100 - h))
        else:
            shape = ((h <= 56) & (w > 14) & (w < 138)) | ((h > 12) & (h < 46))
        pin = np.hypot(w - 154, h - 28)
        shape = shape | ((pin < 19) & (not bar))
        c = np.array(rust, float) * (0.62 + 0.42 * n1 + 0.30 * h / 100)[..., None]
        c = np.where((np.hypot((w - 76) / 40, (h - 30) / 13) < 1)[..., None], c * 0.55, c)
        c = np.where(((w >= 138) | (w <= 14))[..., None], c * 0.42, c)
        c = np.where((np.abs(pin - 15) < 2.6)[..., None], c * 0.45, np.where((pin < 12)[..., None], c * 1.6, c))
        return np.where((h > 92)[..., None], c * 0.4 + bright * 0.6 * k + c * 0.6 * (1 - k), c), shape
    solid, relief, gloss = np.zeros((H, W, 3)), np.zeros((H, W)), np.zeros((H, W))
    r_, u, x = grid(*FACE, WIDE)
    w = u % PITCH
    h, bar = heights(w, x)
    n1, n2, n3 = wavy(u, x, 60, 1), wavy(u, x, 14, 2), wavy(u, x, 220, 3)
    h = h + 3.0 * (n1 - 0.5) + 1.5 * (n3 - 0.5)
    c = t.lit(h, 1.6, n1, rust, k * bar * (0.35 + 0.5 * ss(0.35, 0.7, n3)))
    dirt = dusty * ss(66, 24, h) * ss(0.25, 0.7, 0.5 * n2 + 0.5 * n1)
    c = c * (1 - dirt[..., None]) + mud * (0.55 + 0.4 * n3[..., None]) * dirt[..., None]
    c = c * (1 - 0.42 * ss(132, 142, np.where(w < 14, w + PITCH, w)))[..., None]      # the hinges lie deep and dark: evenly lit, they looked like a wall of bricks
    hole = windows(np.abs(x - HALF), w)
    solid[r_] = c * (1 - 0.72 * hole[..., None])
    relief[r_], gloss[r_] = h, k * (0.22 * bar + 0.10 * ss(40, 60, h)) * (1 - dirt) * (0.6 + 0.6 * n3)
    r_, u, x = grid(*INSIDE, WIDE)
    w, m = u % PITCH, np.abs(x - HALF)
    j = np.clip(np.searchsorted(PINS, x) - 1, 0, len(PINS) - 2)
    v = np.where(w < 14, w + PITCH, w)
    h = np.where(v > 138, np.where((j % 2 == 0) == (v > 160), 32.0, 12.0), 40.0)
    h -= 30 * windows(m, w)
    foot = ss(44, 34, m) * ss(28, 36, w) * ss(120, 112, w) * (u % (2 * PITCH) < PITCH)
    n1, n3 = wavy(u, x, 60, 4), wavy(u, x, 220, 5)
    run = (m > 118) & (m < 266)
    c = t.lit(h + 14 * foot + 2 * n1, 1.9, n1, rust, k * run * 0.50 * ss(0.3, 0.7, n3) * (h > 30))
    solid[r_] = (c * 0.88 + mud * 0.12 * dusty) * (1 - 0.6 * windows(m, w)[..., None])
    relief[r_], gloss[r_] = h + 14 * foot + 2 * n1, 0.30 * k * run * (h > 30) * (0.5 + 0.6 * n3)
    r_, u, q = grid(*SIDE, OUT * 1e3)
    c, shape = edge(u % PITCH, OUT * 1e3 - q, wavy(u, q, 90, 6), False)
    solid[r_] = np.where(shape[..., None], c, np.array(rust, float) * 0.30)
    if keep is not None:
        keep['relief'], keep['gloss'] = relief, gloss

    keyed, full = np.zeros((H, W, 3)), np.zeros((H, W), bool)
    long = WIDE - 2e3 * PAD
    r_, u, x = grid(*BARS, long)
    w = u % PITCH
    n1, n3 = wavy(u, x, 60, 1), wavy(u, x, 220, 3)
    c = np.array(rust, float) * (0.75 + 0.4 * n1)[..., None]
    shine = k * bars(w, x + PAD * 1e3, 13.0) * (0.45 + 0.3 * ss(0.2, 0.8, 0.5 * n1 + 0.5 * n3))
    keyed[r_] = c * (1 - shine[..., None]) + bright * (0.8 + 0.35 * n1)[..., None] * shine[..., None]
    full[r_] = bars(w, x + PAD * 1e3) > 0.5
    r_, u, x = grid(*LOWER, long)
    keyed[r_], full[r_] = np.array(rust, float) * (0.50 + 0.35 * wavy(u, x, 60, 1))[..., None], bars(u % PITCH, x + PAD * 1e3) > 0.3
    r_, u, q = grid(*EDGE, 106.0)
    keyed[r_], full[r_] = edge(u % PITCH, 100 - q, wavy(u, q, 90, 6), True)
    r_, u, q = grid(*TEETH, (FOOT - HORN) * 1e3)         # the horns: one on every second link, two peaks with a notch between them
    q = q - FOOT * 1e3
    tip = -HORN * 1e3
    d = u % (2 * PITCH) - 76
    n1 = wavy(u, q, 90, 7)
    top = tip - 26 * ss(16, 2, np.abs(d)) - 0.05 * np.maximum(np.abs(d) - 20, 0) ** 2
    half = 48 - 0.24 * np.maximum(q, 0)
    c = np.array(rust, float) * (0.62 + 0.5 * n1 + 0.1 * (q > 50))[..., None]
    rub = k * ss(9, 2, half - np.abs(d)) * ss(0.3, 0.7, n1)
    keyed[r_], full[r_] = c * (1 - 0.6 * rub[..., None]) + np.array((130.0, 124, 114)) * 0.6 * rub[..., None], (np.abs(d) < half) & (q < top)
    return np.clip(solid, 0, 255), np.clip(keyed, 0, 255), full
