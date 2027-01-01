"""The Panther's tracks: tiger_tracks.py explains how the game treats a track and how such a mesh is built. Here are this tank's path, over the tops of its eight overlapping road wheels, its links and
their textures.

A link is 660 mm wide: a bar over the middle two thirds, pockets between ribs behind it, two windows where the sprocket's teeth come through, and on the inside two bows for horns, open below. The real
ones are 150 mm long; here seven go to the metre, because the game wants a whole number.
"""
import numpy as np

import panther_source as s
import tiger_tracks as t
from surf import ss

X0, X1 = (v / 1e3 for v in s.TRACK)
WIDE, HALF = s.TRACK[1] - s.TRACK[0], (s.TRACK[1] - s.TRACK[0]) / 2
HORNS = tuple((s.MIDDLE + k * s.HORN) / 1e3 for k in (-1, 1))
BARE = 0.098                                             # the bars end so far from the track's edges
SPROCKET, IDLER = 0.388, 0.304                           # the inner face's radius there
LAST = s.LAST
OUT, BAR, HORN, FOOT, LAYERS, NEAR = t.OUT, t.BAR, -0.084, t.FOOT, t.LAYERS, t.NEAR
LINKS = 7
PITCH = 1000.0 / LINKS
RIBS = 13
# What is where in the textures, from the top (v): the solid one, the one with holes
FACE, INSIDE, SIDE = (0.004, 0.500), (0.510, 0.910), (0.920, 0.996)
BARS, LOWER, EDGE, TEETH = (0.005, 0.300), (0.312, 0.607), (0.622, 0.800), (0.815, 0.992)
PINS = np.array([0, 62, 134, 210, 286, 374, 450, 526, 598, 660.0])      # the hinge's knuckles, across
save_keyed = t.save_keyed


def path(wheels, side=1):
    """The inner face as rows (z, y), closed, ahead along the ground first; `wheels` {axle: (z, y, r)} of one side; both have the same path. Also the rows right below the road wheels, from behind."""
    hang = {i: (z, y - s.HANGS[i], q) for i, (z, y, q) in wheels.items()}
    r = s.WHEEL / 1e3
    front, idler = (*hang[0][:2], SPROCKET), (*hang[LAST][:2], IDLER)
    road = [(*hang[i][:2], r) for i in range(LAST - 1, 0, -1)]

    def tangent(a, b):
        d = np.array((b[0] - a[0], b[1] - a[1]))
        return np.arctan2(d[1], d[0]) - np.pi / 2 + np.arcsin(np.clip((a[2] - b[2]) / np.hypot(*d), -1, 1))

    def arc(c, t0, t1, step=9.0):
        n = max(1, int(np.ceil(abs(t1 - t0) / np.radians(step))))
        return [np.array(c[:2]) + c[2] * np.array((np.cos(q), np.sin(q))) for q in np.linspace(t0, t1, n + 1)]
    down = -np.pi / 2
    t1, t3 = tangent(idler, road[0]), tangent(road[-1], front)
    under = [np.array((c[0], c[1] - r)) for c in road]
    low = arc(road[0], t1, down) + under[1:-1] + arc(road[-1], down, t3)
    round_ = arc(front, t3, np.radians(90 + 16))         # it leaves the sprocket behind its highest point and hangs down on the first wheel
    zs, ys = round_[-1]
    tops = [np.array((wheels[i][0], wheels[i][1] - s.DROP_ABOVE + r)) for i in range(1, LAST)]
    zw, yw = tops[0]
    top = [np.array((zw + (zs - zw) * q, yw + (ys - yw) * q ** 1.45)) for q in (0.86, 0.72, 0.58, 0.44, 0.30, 0.15)]
    for i, p in enumerate(tops):
        top.append(p)
        if i + 1 < len(tops):
            top.append((p + tops[i + 1]) / 2 - (0, 0.004))
    end = np.array((idler[0], idler[1] + IDLER))
    top += [end + (tops[-1] - end) * q - (0, 0.010 * np.sin(np.pi * q)) for q in (0.75, 0.5, 0.25)]
    P = low + round_ + top + arc(idler, np.pi / 2, t1 + 2 * np.pi)
    P = [q for i, q in enumerate(P) if np.linalg.norm(q - P[i - 1]) > 0.004]
    first = max(range(len(P)), key=lambda i: P[i][0])
    P = P[first:] + P[:first]
    for z, y, _ in road:                                 # only one row is right below a wheel
        P = [q for q in P if abs(q[0] - z) < 0.002 or abs(q[0] - z) > 0.0575 or q[1] > y]
    for c, k in ((road[0], -1), (road[-1], 1)):          # nor does one that stays lie so close to the first and the last that the belt gets a step between them
        end = np.array((c[0] + k * s.FREE, c[1] - np.sqrt(r * r - s.FREE ** 2)))
        P = [q for q in P if not (0.002 < k * (q[0] - c[0]) < s.FREE + 0.02 and q[1] < c[1])]
        i = next(i for i, q in enumerate(P) if abs(q[0] - c[0]) < 0.002 and q[1] < c[1])
        P.insert(i + (k > 0), end)
    P = t.crossing(P, front[0], front[1], NEAR + 0.045, NEAR)
    P = np.array(t.crossing(P, idler[0], idler[1], NEAR, NEAR + 0.065))
    return P, [int(np.argmin(np.linalg.norm(P - q, axis=1))) for q in under]


def rows(P):
    """tiger_tracks.rows for this track's links."""
    way, out = t.rows(P)
    length = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum()
    return way * round(length * LINKS) / LINKS / way[-1], out


def mesh(wheels, side):
    """[(vertices, triangles)] for the solid texture and for the one with holes; `wheels` {side: {axle: (z, y, r)}}, side 1 right, -1 left."""
    wheels = wheels[side]
    ribbon = t.ribbon
    P, under = path(wheels)
    way, out = rows(P)
    solid = [ribbon(P, way, out, X0, OUT, X1, OUT, *FACE, (0, 1)), ribbon(P, way, out, X0, 0.0, X1, 0.0, *INSIDE, (0, -1))]
    solid += [ribbon(P, way, out, x, OUT, x, 0.0, *SIDE, (f, 0)) for x, f in ((X0, -1), (X1, 1))]
    b0, b1 = X0 + BARE, X1 - BARE
    holes = [ribbon(P, way, out, b0, h, b1, h, *(BARS if h == BAR else LOWER), (0, 1)) for h in LAYERS]
    at = lambda h: EDGE[0] + (EDGE[1] - EDGE[0]) * (BAR - h) / 0.106       # noqa: E731
    for x in np.linspace(b0, b1, RIBS):
        inner, foot = b0 + 0.001 < x < b1 - 0.001, OUT - 0.002
        v = (LOWER[0] + 0.1, LOWER[0] + 0.12) if inner else (at(BAR), at(foot))
        holes.append(ribbon(P, way, out, x, BAR - 0.0005 * inner, x, foot, *v, (-1 if x < (X0 + X1) / 2 else 1, 0)))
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
        holes += [ribbon(Q, w, o, x + d, FOOT, x + d, HORN, *TEETH, (-1 if d < 0 else 1, 0)) for d in (-0.012, -0.004, 0.004, 0.012)]
    for i in (0, LAST):
        z, y, r = wheels[i]
        e = 1e-4
        solid.append((np.array([(s.MIDDLE / 1e3, y - r - e * k, z + e * (k == 1), 0, -1, 0, 0.0, 0.3) for k in range(3)]), np.array([(0, 1, 2)])))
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
    return ss(26, 20, np.abs(m - s.HORN)) * ss(52, 58, u) * ss(108, 101, u)


def heights(u, x):
    """The outer face's height (mm) at u (mm along a link of 143) and x (mm across, 0 to 660): the bar, the plate with its pockets and windows, the hinge."""
    m = np.abs(x - HALF)
    step = ss(6, 13, u) * ss(48, 41, u) * ss(HALF - BARE * 1e3 + 3, HALF - BARE * 1e3 - 6, m)
    bar = 100 - 5 * ss(150, 232, m)
    h = np.full(u.shape, 58.0)
    edges = np.array([0, 34, 108, 126, 186, 204, 316])   # (half of them: the pockets' ribs, from the middle)
    i = np.clip(np.searchsorted(edges, m) - 1, 0, len(edges) - 2)
    a, b = edges[i], edges[i + 1]
    lean = 7 * (u - 78) / 30
    wide = (b - a) > 24
    inside = np.where(wide, ss(5, 11, m - np.where(a == 0, -40, a) - lean) * ss(5, 11, b - m + lean), 0) * ss(52, 58, u) * ss(108, 100, u)
    h -= 36 * inside
    h -= 50 * windows(m, u)
    outer = m > 236                                      # beyond the bar the plate goes on to the hinge ahead
    h = np.where(outer & (u > 10) & (u < 50), 50 - 22 * ss(6, 12, u - 8) * ss(6, 12, 48 - u) * ss(8, 16, m - 236) * ss(6, 14, HALF - 8 - m), h)
    j = np.clip(np.searchsorted(PINS, x) - 1, 0, len(PINS) - 2)
    gap = np.minimum(x - PINS[j], PINS[j + 1] - x)
    pin = 28 + 36 * np.sqrt(np.clip(1 - ((u - 126) / 18.0) ** 2, 0, 1))
    first = j % 2 == 0                                   # every second knuckle belongs to the next link, and lies a little further on
    knuckle = np.where((u > 108) | (u < 3), pin * ss(1.5, 5, gap), h)
    knuckle = np.where(first & (u > 106) & (u < 114), np.minimum(knuckle, 24), knuckle)
    knuckle = np.where(~first & (u > 137), np.minimum(knuckle, 24), knuckle)
    h = np.where((u > 106) | (u < 3), knuckle, h)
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
    rust, mud = (68, 57, 48), np.array(dust, float)
    if burnt:
        rust, mud = (50, 34, 26), np.array((46.0, 41, 37))
    k = 0.0 if burnt else 1.0
    bright = np.array((116.0, 109, 99))

    def edge(w, h, n1, bar):
        """A link from the side, w along it and h above the inner face (mm): colour, and where it is solid."""
        shape = ((h <= 58) & (w > 4) & (w < 112 - 0.25 * np.abs(h - 30))) | ((h > 12) & (h < 48))
        if bar:
            shape = (h > 50) & (w > 7 + 0.10 * (100 - h)) & (w < 47 + 0.30 * (100 - h))
        pin = np.hypot(w - 125, h - 30)
        shape |= (pin < 17) & (not bar)
        c = np.array(rust, float) * (0.62 + 0.42 * n1 + 0.30 * h / 100)[..., None]
        c = np.where((np.hypot((w - 62) / 34, (h - 32) / 14) < 1)[..., None], c * 0.55, c)
        c = np.where(((w >= 112 - 0.25 * np.abs(h - 30)) | (w <= 4))[..., None], c * 0.40, c)
        c = np.where((np.abs(pin - 14) < 2.6)[..., None], c * 0.45, np.where((pin < 11.5)[..., None], c * 1.40, c))
        return np.where((h > 92)[..., None], c * 0.4 + bright * 0.6 * k + c * 0.6 * (1 - k), c), shape
    solid = np.zeros((H, W, 3))
    r_, u, x = grid(*FACE, WIDE)
    w = u % PITCH
    h, bar = heights(w, x)
    n1, n2, n3 = wavy(u, x, 60, 1), wavy(u, x, 14, 2), wavy(u, x, 220, 3)
    h = h + 3.0 * (n1 - 0.5) + 1.5 * (n3 - 0.5)
    c = t.lit(h, 1.6, n1, rust, k * bar * (0.35 + 0.5 * ss(0.35, 0.7, n3)))
    dirt = dusty * ss(70, 28, h) * ss(0.25, 0.7, 0.5 * n2 + 0.5 * n1)
    c = c * (1 - dirt[..., None]) + mud * (0.55 + 0.4 * n3[..., None]) * dirt[..., None]
    solid[r_] = c * (1 - 0.72 * windows(np.abs(x - HALF), w)[..., None])
    slope[r_] = t.slopes(h, WIDE)
    gloss[r_] = k * (0.24 * bar + 0.10 * ss(40, 58, h)) * (1 - dirt) * (0.6 + 0.6 * n3)
    r_, u, x = grid(*INSIDE, WIDE)
    w, m = u % PITCH, np.abs(x - HALF)
    j = np.clip(np.searchsorted(PINS, x) - 1, 0, len(PINS) - 2)
    h = np.where((w > 110) | (w < 6), np.where((j % 2 == 0) == (w > 110), 34.0, 14.0), 40.0)
    h -= 30 * windows(m, w)
    foot = ss(20, 12, np.abs(m - s.HORN)) * ss(14, 20, w) * ss(56, 50, w)
    n1, n3 = wavy(u, x, 60, 4), wavy(u, x, 220, 5)
    run = ((m > 6) & (m < 114)) | ((m > 184) & (m < 290))
    c = t.lit(h + 14 * foot + 2 * n1, 1.9, n1, rust, k * run * 0.50 * ss(0.3, 0.7, n3) * (h > 30))
    solid[r_] = (c * 0.88 + mud * 0.12 * dusty) * (1 - 0.6 * windows(m, w)[..., None])
    slope[r_] = t.slopes(h + 14 * foot + 2 * n1, WIDE)
    gloss[r_] = 0.32 * k * run * (h > 30) * (0.5 + 0.6 * n3)
    if keep is not None:
        keep['slope'], keep['gloss'] = slope, gloss
    r_, u, q = grid(*SIDE, OUT * 1e3)
    c, shape = edge(u % PITCH, OUT * 1e3 - q, wavy(u, q, 90, 6), False)
    solid[r_] = np.where(shape[..., None], c, np.array(rust, float) * 0.30)

    keyed, full = np.zeros((H, W, 3)), np.zeros((H, W), bool)
    long = WIDE - 2e3 * BARE
    r_, u, x = grid(*BARS, long)
    w = u % PITCH
    n1, n3 = wavy(u, x, 60, 1), wavy(u, x, 220, 3)
    c = np.array(rust, float) * (0.75 + 0.4 * n1)[..., None]
    shine = k * ss(9, 17, w) * ss(46, 38, w) * (0.45 + 0.3 * ss(0.2, 0.8, 0.5 * n1 + 0.5 * n3))
    keyed[r_] = c * (1 - shine[..., None]) + bright * (0.8 + 0.35 * n1)[..., None] * shine[..., None]
    full[r_] = (w > 7) & (w < 47) & (x > 5) & (x < long - 5)
    r_, u, x = grid(*LOWER, long)
    w = u % PITCH
    keyed[r_], full[r_] = np.array(rust, float) * (0.50 + 0.35 * wavy(u, x, 60, 1))[..., None], (w > 7) & (w < 47) & (x > 5) & (x < long - 5)
    r_, u, q = grid(*EDGE, 106.0)
    keyed[r_], full[r_] = edge(u % PITCH, 100 - q, wavy(u, q, 90, 6), True)
    r_, u, q = grid(*TEETH, (FOOT - HORN) * 1e3)         # the horns: bows, from their foot to the tip, with a hole
    q = q - FOOT * 1e3
    tip = -HORN * 1e3
    w = u % PITCH - 60
    n1 = wavy(u, q, 90, 7)
    mid = -6 + 0.10 * np.maximum(q, 0)                   # it leans a little
    half = np.where(q < tip - 26, 44 - 0.20 * np.maximum(q, 0), np.sqrt(np.clip(1 - ((q - tip + 26) / 26) ** 2, 0, None)) * (44 - 0.20 * (tip - 26)))
    hole = np.where((q > 4) & (q < tip - 14), np.sqrt(np.clip(1 - ((q - 32) / 38) ** 4, 0, None)) * (27 - 0.16 * np.maximum(q, 0)), 0)
    d = np.abs(w - mid)
    c = np.array(rust, float) * (0.62 + 0.5 * n1 + 0.1 * (q > 50))[..., None]
    rub = k * ss(9, 2, half - d) * ss(0.3, 0.7, n1)
    keyed[r_], full[r_] = c * (1 - 0.6 * rub[..., None]) + np.array((130.0, 124, 114)) * 0.6 * rub[..., None], (d < half) & (d >= hole)
    return np.clip(solid, 0, 255), np.clip(keyed, 0, 255), full
