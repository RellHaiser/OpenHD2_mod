"""The half-track's tracks: tiger_tracks.py explains how the game treats a track and how such a mesh is built. Here are this car's path, its 25 cm links and their textures.

A link of the Sd.Kfz. 251 is a skeleton of cast steel with needle bearings. On its outside it has a rubber pad, on its inside one tooth, which runs between the two discs of
the inner wheels. The rollers of the sprocket take hold of the tooth's foot.
"""
import numpy as np

import sdkfz251_source as s
import tiger_tracks as t
from surf import ss

X0, X1 = (v / 1e3 for v in s.TRACK)
WIDE, HALF = s.TRACK[1] - s.TRACK[0], (s.TRACK[1] - s.TRACK[0]) / 2
TOOTH = s.MID / 1e3
PAD = 0.030                                              # how far the pads are from the track's edges
RIBS = 9
SPROCKET, IDLER, LAST = s.SPROCKET / 1e3, s.WHEEL / 1e3, 8
OUT, BAR, HORN, FOOT, LAYERS, NEAR, LINKS = t.OUT, t.BAR, -0.074, t.FOOT, t.LAYERS, t.NEAR, t.LINKS

FACE, INSIDE, SIDE = (0.004, 0.476), (0.488, 0.880), (0.892, 0.992)
BARS, LOWER, EDGE, TEETH = (0.005, 0.300), (0.312, 0.607), (0.622, 0.800), (0.815, 0.992)
PADS = np.array((0.0, 47.0))                             # where along a link of 125 mm its pad is
save_keyed = t.save_keyed


def path(wheels):
    """The inner face as rows (z, y), closed, ahead along the ground first; `wheels` {axle: (z, y, r)} of one side. Also the rows right below the road wheels, from behind."""
    hang = {i: (z, y - s.DROP[i], q) for i, (z, y, q) in wheels.items()}
    r = s.WHEEL / 1e3
    front, idler = (*hang[1][:2], SPROCKET), (*hang[LAST][:2], IDLER)
    road = [(*hang[i][:2], r) for i in range(LAST - 1, 1, -1)]

    def tangent(a, b):
        d = np.array((b[0] - a[0], b[1] - a[1]))
        return np.arctan2(d[1], d[0]) - np.pi / 2 + np.arcsin(np.clip((a[2] - b[2]) / np.hypot(*d), -1, 1))

    def arc(c, t0, t1, step=13.0, wide=False):            # wide: steps no smaller than that, so that only one row is right below a wheel
        n = max(1, int((np.floor if wide else np.ceil)(abs(t1 - t0) / np.radians(step))))
        return [np.array(c[:2]) + c[2] * np.array((np.cos(q), np.sin(q))) for q in np.linspace(t0, t1, n + 1)]
    down = -np.pi / 2
    t1, t3 = tangent(idler, road[0]), tangent(road[-1], front)
    under = [np.array((c[0], c[1] - r)) for c in road]
    clear = lambda Q, c: [q for q in Q if abs(q[0] - c[0]) > NEAR]           # noqa: E731    (a flat way up to the idler leaves the wheel right below it)
    low = clear(arc(road[0], t1, down, 13.5, True), road[0]) + under + clear(arc(road[-1], down, t3, 13.5, True), road[-1])
    # above: from the sprocket to the idler, hanging a little
    round_ = arc(front, t3, np.radians(97))
    a, b = round_[-1], np.array((idler[0], idler[1] + IDLER))
    n = 14
    top = [a + (b - a) * q - (0, 4 * 0.022 * q * (1 - q) + 0.004 * (i % 2)) for i, q in ((i, i / n) for i in range(1, n))]
    P = low + round_ + top + arc(idler, np.pi / 2, t1 + 2 * np.pi)
    P = [q for i, q in enumerate(P) if np.linalg.norm(q - P[i - 1]) > 0.004]
    first = max(range(len(P)), key=lambda i: P[i][0])
    P = P[first:] + P[:first]
    P = t.crossing(P, front[0], front[1], NEAR + 0.045, NEAR)
    P = np.array(t.crossing(P, idler[0], idler[1], NEAR, NEAR + 0.065))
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
    at = lambda h: EDGE[0] + (EDGE[1] - EDGE[0]) * (BAR - h) / 0.106       # noqa: E731
    for x in np.linspace(x0, x1, RIBS):
        inner, foot = x0 + 0.001 < x < x1 - 0.001, OUT - 0.002
        v = (LOWER[0] + 0.1, LOWER[0] + 0.12) if inner else (at(BAR), at(foot))
        holes.append(ribbon(P, way, out, x, BAR - 0.0005 * inner, x, foot, *v, (-1 if x < (X0 + X1) / 2 else 1, 0)))
    for i in range(1, LAST + 1):
        z, y, _ = wheels[i]
        near = np.flatnonzero((np.abs(P[:, 0] - z) < 0.054) & (P[:, 1] < y)).tolist()
        assert near == ([] if i in (1, LAST) else [under[LAST - 1 - i]]), (i, near)
    Q = [np.array((*p, w)) for p, w in zip(P, way)]
    for i in range(2, LAST):
        Q = t.crossing(Q, wheels[i][0], wheels[i][1], NEAR + 0.012, NEAR + 0.012)
    Q = t.crossing(Q, wheels[1][0], wheels[1][1] - s.DROP[1], NEAR + 0.02, NEAR + 0.045)
    Q = np.array(t.crossing(Q, wheels[LAST][0], wheels[LAST][1] - s.DROP[LAST], NEAR + 0.065, NEAR + 0.03))
    Q, w = Q[:, :2], np.append(Q[:, 2], way[-1])
    o = t.rows(Q)[1]
    holes += [ribbon(Q, w, o, TOOTH + d, FOOT, TOOTH + d, HORN, *TEETH, (-1 if d < 0 else 1, 0)) for d in (-0.0085, -0.003, 0.003, 0.0085)]
    for i in (1, LAST):
        z, y, r = wheels[i]
        e = 1e-4
        solid.append((np.array([(TOOTH, y - r - e * k, z + e * (k == 1), 0, -1, 0, 0.0, 0.3) for k in range(3)]), np.array([(0, 1, 2)])))
    res = []
    for V, T in (t.joined(solid), t.joined(holes)):
        if side < 0:
            V = V * (-1, 1, 1, -1, 1, 1, 1, 1)
            T = T[:, ::-1]
        for i, (z, y, _) in wheels.items():
            if i:
                n = ((np.abs(V[:, 2] - z) < 0.0502) & (V[:, 1] < y)).sum()
                assert n == ((0, 2 * (len(LAYERS) + RIBS)) if res else (3, 8))[i not in (1, LAST)], (i, n)
        res.append((V, T))
    return res


# ---- the links ----------------------------------------------------------------------------------------------------

def windows(u, x):
    """The openings in a link's plate, two on each side of the middle: 0 to 1."""
    m = np.abs(x - HALF)
    return ss(7, 12, m - 24) * ss(7, 12, 66 - m) * ss(50, 56, u) * ss(96, 90, u) + ss(4, 8, m - 78) * ss(4, 8, 116 - m) * ss(14, 20, u) * ss(98, 92, u)


def heights(u, x):
    """The outer face's height (mm) at u (mm along a link, 0 to 125) and x (mm across, 0 to 250): the plate with its openings, the bearings; and where the pad is."""
    m = np.abs(x - HALF)
    pad = (u > 2) & (u < 47) & (m < HALF - PAD * 1e3)
    h = 54.0 - 46 * windows(u, x)
    h += 6 * ((np.abs(m - 71) < 6) | (m > 117)) * ss(4, 12, u) * ss(100, 94, u)
    k = np.array([0, 40, 84, 166, 210, 251])             # the bearing in the middle belongs to the next link
    j = np.clip(np.searchsorted(k, x) - 1, 0, len(k) - 2)
    gap = np.minimum(x - k[j], k[j + 1] - x)
    pin = 24 + 36 * np.sqrt(np.clip(1 - ((u - 111) / 14.0) ** 2, 0, 1))
    knuckle = pin * ss(1.0, 4.0, gap) * np.where(j % 2 == 0, 1.0, 0.86)
    h = np.where(u > 97, knuckle, h)
    return np.where(pad, 100.0, h), pad


def textures(noise, dust=(122, 102, 72), dusty=0.4, burnt=False, keep=None):
    """The solid texture and the one with holes, as arrays 0 to 255 from the top (rows v, columns u), and where the second is solid.
    `keep` gets the solid one's slopes along u and v, and its gloss."""
    W, H = 512, 512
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
    steel, mud, rubber = (74, 67, 58), np.array(dust, float), np.array((50.0, 48, 45))
    if burnt:
        steel, mud, rubber = (52, 37, 26), np.array((46.0, 40, 33)), np.array((38.0, 31, 24))
    k = 0.0 if burnt else 1.0
    bright = np.array((118.0, 112, 102))

    def edge(w, h, n1):
        """A link from the side, w along it and h above the inner face (mm): colour, and where it is solid."""
        pad = (h > 58) & (w > 2 + 0.06 * (100 - h)) & (w < 47 - 0.06 * (100 - h))
        body = (h <= 60) & (h > 6) & (w < 100)
        pin = np.hypot(w - 111, h - 32)
        eye = pin < 24
        c = np.array(steel, float) * (0.62 + 0.42 * n1 + 0.25 * h / 60)[..., None]
        holes = (np.hypot((w - 27) / 1.25, h - 30) < 13) | (np.hypot((w - 72) / 1.2, h - 32) < 13)
        c = np.where((holes & ~eye)[..., None], c * 0.30, c)
        c = np.where(((np.abs(h - 58) < 2.5) & ~pad)[..., None], c * 1.35, c)
        c = np.where((np.abs(pin - 20) < 2.4)[..., None], c * 0.5, np.where((pin < 10)[..., None], c * 1.4, c))
        r_ = rubber * (0.75 + 0.45 * n1 + 0.15 * (h > 94))[..., None]
        return np.where(pad[..., None], r_, c), pad | body | eye
    solid = np.zeros((H, W, 3))
    r_, u, x = grid(*FACE, WIDE)
    h, pad = heights(u % 125, x)
    n1, n2, n3 = wavy(u, x, 60, 1), wavy(u, x, 14, 2), wavy(u, x, 220, 3)
    h = h + 3.0 * (n1 - 0.5) + 1.5 * (n3 - 0.5)
    c = t.lit(h, 1.7, n1, steel, k * 0.25 * ss(0.4, 0.8, n3) * (h > 50) * ~pad)
    c = np.where(pad[..., None], rubber * (0.8 + 0.4 * n1)[..., None], c)
    dirt = dusty * ss(66, 24, h) * ss(0.2, 0.65, 0.5 * n2 + 0.5 * n1)
    solid[r_] = c * (1 - dirt[..., None]) + mud * (0.55 + 0.4 * n3[..., None]) * dirt[..., None]
    slope[r_] = t.slopes(h * 0.55, WIDE)                 # (the openings are deep and narrow: at their full slope one side of each would shine)
    gloss[r_] = k * np.where(pad, 0.04, 0.10 + 0.20 * ss(48, 58, h)) * (1 - dirt) * (0.6 + 0.6 * n3)
    r_, u, x = grid(*INSIDE, WIDE)
    w, m = u % 125, np.abs(x - HALF)
    h = 40.0 - 32 * windows(w, x)
    h = np.where(w > 97, 14 + 26 * np.sqrt(np.clip(1 - ((w - 111) / 14.0) ** 2, 0, 1)) * (np.abs(m - 44) > 3), h)
    foot = ss(20, 13, m) * ss(20, 28, w) * ss(98, 90, w)
    n1, n3 = wavy(u, x, 60, 4), wavy(u, x, 220, 5)
    run = (m > 14) & (m < 112)
    c = t.lit(h + 14 * foot + 2 * n1, 1.9, n1, steel, k * run * 0.45 * ss(0.3, 0.7, n3) * (h > 30))
    solid[r_] = c * 0.88 + mud * 0.12 * dusty
    slope[r_] = t.slopes((h + 14 * foot + 2 * n1) * 0.8, WIDE)
    gloss[r_] = 0.30 * k * run * (h > 30) * (0.5 + 0.6 * n3)
    if keep is not None:
        keep['slope'], keep['gloss'] = slope, gloss
    r_, u, q = grid(*SIDE, OUT * 1e3)
    c, shape = edge(u % 125, OUT * 1e3 - q, wavy(u, q, 90, 6))
    solid[r_] = np.where(shape[..., None], c, np.array(steel, float) * 0.25)

    keyed, full = np.zeros((H, W, 3)), np.zeros((H, W), bool)
    r_, u, x = grid(*BARS, WIDE)
    w, m = u % 125, np.abs(x - HALF)
    n1, n3 = wavy(u, x, 60, 1), wavy(u, x, 220, 3)
    c = rubber * (0.85 + 0.45 * n1)[..., None]
    worn = ss(0.35, 0.75, n3) * 0.35
    c = c * (1 - worn[..., None]) + mud * 0.8 * worn[..., None]
    c = np.where((np.abs(w - 24.5) < 1.6)[..., None], c * 0.55, c)        # a groove across the pad
    whole = (w > 2) & (w < 47) & (m < HALF - PAD * 1e3 - np.clip(5 - np.minimum(w - 2, 47 - w), 0, 5))
    keyed[r_], full[r_] = c, whole
    r_, u, x = grid(*LOWER, WIDE)
    w, m = u % 125, np.abs(x - HALF)
    keyed[r_], full[r_] = rubber * (0.60 + 0.35 * wavy(u, x, 60, 1))[..., None], (w > 2) & (w < 47) & (m < HALF - PAD * 1e3 + 1)
    r_, u, q = grid(*EDGE, 106.0)
    c, shape = edge(u % 125, 100 - q, wavy(u, q, 90, 6))
    keyed[r_], full[r_] = c, shape & (100 - q > 56)
    r_, u, q = grid(*TEETH, (FOOT - HORN) * 1e3)         # the teeth: from their foot to the tip
    q = q - FOOT * 1e3
    w = np.abs(u % 125 - 58)
    n1 = wavy(u, q, 90, 7)
    half = np.where(q < 46, 33 - 0.33 * np.maximum(q, 0), np.sqrt(np.clip(18 ** 2 - ((q - 46) / 1.5) ** 2, 0, None)))
    c = np.array(steel, float) * (0.62 + 0.5 * n1 + 0.1 * (q > 50))[..., None]
    rub = k * ss(9, 2, half - w) * ss(0.3, 0.7, n1)
    keyed[r_], full[r_] = c * (1 - 0.6 * rub[..., None]) + bright * 1.1 * 0.6 * rub[..., None], w < half
    return np.clip(solid, 0, 255), np.clip(keyed, 0, 255), full
