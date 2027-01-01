"""The Sherman's tracks: tiger_tracks.py explains how the game treats a track and how such a mesh is built. Here are this tank's path, over six road wheels and three return rollers, and its links.

Those are the T48: a block of rubber on two pins with a chevron on it, and at both its ends a steel connector that joins it to the next one. The connectors have the horns that guide the wheels, so there
are two rows of these, along the belt's edges. 79 links of 152 mm are on each side; a metre of the texture has to hold a whole number of them, so they are 143 mm here.
"""
import numpy as np

import sherman_source as s
import tiger_tracks as t
from surf import ss

t.LINKS = LINKS = 7
LONG = 1000.0 / LINKS                                    # a link, mm of the texture
X0, X1 = (v / 1e3 for v in s.TRACK)
WIDE = s.TRACK[1] - s.TRACK[0]
HORNS = X0 + 0.015, X1 - 0.015
SPROCKET, IDLER = 0.300, 0.284                           # the inner face's radius there
LAST = s.LAST
OUT, BAR, HORN, FOOT, LAYERS, NEAR = t.OUT, t.BAR, -0.078, t.FOOT, t.LAYERS, t.NEAR
SHEETS = (0.0, 0.040, 0.056, 0.084, 0.115, 0.146, 0.178, WIDE / 2e3, *((WIDE - v) / 1e3 for v in (178, 146, 115, 84, 56, 40, 0)))      # across the chevrons, from the inner edge on
RIBS = len(SHEETS)

FACE, INSIDE, SIDE = (0.004, 0.476), (0.488, 0.880), (0.892, 0.992)
BARS, LOWER, EDGE, TEETH = (0.005, 0.300), (0.312, 0.607), (0.622, 0.800), (0.815, 0.992)
save_keyed = t.save_keyed


def path(wheels, side=1):
    """The inner face as rows (z, y), closed, ahead along the ground first; `wheels` {axle: (z, y, r)} of one side; both have the same path. Also the rows right below the road wheels, from behind."""
    hang = {i: (z, y - s.DROP[i], q) for i, (z, y, q) in wheels.items()}
    r = s.WHEEL / 1e3
    front, idler = (*hang[0][:2], SPROCKET), (*hang[LAST][:2], IDLER)
    road = [(*hang[i][:2], r) for i in range(LAST - 1, 0, -1)]

    def tangent(a, b):
        d = np.array((b[0] - a[0], b[1] - a[1]))
        return np.arctan2(d[1], d[0]) - np.pi / 2 + np.arcsin(np.clip((a[2] - b[2]) / np.hypot(*d), -1, 1))

    def arc(c, t0, t1, step=13.0, wide=False):            # wide: steps no smaller than that, so that only one row is right below a small wheel
        n = max(1, int((np.floor if wide else np.ceil)(abs(t1 - t0) / np.radians(step))))
        return [np.array(c[:2]) + c[2] * np.array((np.cos(q), np.sin(q))) for q in np.linspace(t0, t1, n + 1)]
    down = -np.pi / 2
    t1, t3 = tangent(idler, road[0]), tangent(road[-1], front)
    under = [np.array((c[0], c[1] - r)) for c in road]
    low = arc(road[0], t1, down, 13.7, True)[:-1] + under + arc(road[-1], down, t3, 13.7, True)[1:]
    # above: from the sprocket over the return rollers to the idler, hanging a little between them
    over = [np.array((z / 1e3, (s.ROLLERS[1] + s.ROLLER - s.DOWN) / 1e3)) for z in s.ROLLERS[0]]
    round_ = arc(front, t3, np.radians(94))
    stops = [round_[-1], *over, np.array((idler[0], idler[1] + IDLER))]
    top = []
    for a, b, sag, n in zip(stops, stops[1:], (0.020, 0.026, 0.026, 0.006), (4, 4, 4, 2)):
        top += [a + (b - a) * q - (0, 4 * sag * q * (1 - q)) for q in np.arange(1, n) / n] + [b]
    P = low + round_ + top[:-1] + arc(idler, np.pi / 2, t1 + 2 * np.pi)
    P = [q for i, q in enumerate(P) if np.linalg.norm(q - P[i - 1]) > 0.004]
    first = max(range(len(P)), key=lambda i: P[i][0])
    P = P[first:] + P[:first]
    P = t.crossing(P, front[0], front[1], NEAR + 0.066, NEAR)               # (the belt rises steeply here: its outer face stands well ahead of its inner one)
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
    holes = [ribbon(P, way, out, X0, h, X1, h, *(BARS if h == BAR else LOWER), (0, 1)) for h in LAYERS]
    for e in SHEETS:                                     # each is cut out as the chevron is right there; the belt's edges show the connectors
        foot, v = OUT - 0.002, LOWER[0] + (LOWER[1] - LOWER[0]) * e * 1e3 / WIDE
        edge = e in (SHEETS[0], SHEETS[-1])
        v = EDGE if edge else (v - 0.0004, v + 0.0004)
        holes.append(ribbon(P, way, out, X0 + e, BAR - 0.0005 * (not edge), X0 + e, foot if not edge else BAR - 0.106, *v, (-1 if e * 2e3 < WIDE else 1, 0)))
    for i in range(LAST + 1):
        z, y, _ = wheels[i]
        near = np.flatnonzero((np.abs(P[:, 0] - z) < 0.054) & (P[:, 1] < y)).tolist()
        assert near == ([] if i in (0, LAST) else [under[LAST - 1 - i]]), (i, near)
    Q = [np.array((*p, w)) for p, w in zip(P, way)]
    for i in range(1, LAST):
        Q = t.crossing(Q, wheels[i][0], wheels[i][1], NEAR + (0.050 if i == LAST - 1 else 0.012), NEAR + (0.062 if i == 1 else 0.012))      # (where the belt rises, the horns lean over the wheel)
    Q = t.crossing(Q, wheels[0][0], wheels[0][1] - s.DROP[0], NEAR + 0.028, NEAR + 0.052)
    Q = np.array(t.crossing(Q, wheels[LAST][0], wheels[LAST][1] - s.DROP[LAST], NEAR + 0.065, NEAR + 0.03))
    Q, w = Q[:, :2], np.append(Q[:, 2], way[-1])
    o = t.rows(Q)[1]
    for x in HORNS:
        holes += [ribbon(Q, w, o, x + d, FOOT, x + d, HORN, *TEETH, (-1 if d < 0 else 1, 0)) for d in (-0.009, -0.003, 0.003, 0.009)]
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


# ---- the links: u mm along one, x mm across the belt --------------------------------------------------------------
def chevron(u, x, more=0.0):
    """How far (mm) inside the chevron's outline a place is: it points ahead in the middle, its two ends are cut."""
    m = np.abs(x - WIDE / 2)
    way = u - (88.0 - 0.36 * np.maximum(m - 28, 0))      # along, from the middle of the bar
    return np.minimum(27.0 + 0.04 * m + more - np.abs(way), (164.0 + more - m) * 0.95)


def connector(u, x):
    """And inside the connectors: at both edges, over the gap between two links."""
    m = np.abs(x - WIDE / 2)
    e = np.abs((u + LONG / 2) % LONG - LONG / 2)
    return np.minimum(np.minimum(m - 176.0, WIDE / 2 - 1 - m), 44.0 - e)


def outside(u, x):
    """The outer face: how high it is (mm), and how much of it is the chevron's top."""
    m = np.abs(x - WIDE / 2)
    e = np.minimum(u, LONG - u)
    h = 30 + 24 * ss(1.5, 7, e - 5) * ss(174, 168, m)                                                     # the block of rubber; between two of them a gap
    h = np.where((e < 14) & (m > 172), 30 + 16 * np.sqrt(np.clip(1 - (e / 14) ** 2, 0, 1)), h)            # the pins' ends
    c = connector(u, x)
    h = np.maximum(h, np.where(c > 0, 50 + 10 * ss(0, 6, c), 0))
    h -= 14 * ss(9, 5, np.hypot(np.abs(u - LONG / 2) - LONG / 2, m - 192)) * (c > 0)                      # the wedge's bolt in the middle of a connector
    b = chevron(u, x, 5.0)
    return np.maximum(h, np.where(b > 0, 54 + 46 * ss(0, 12, b), 0)), ss(5, 9, b)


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
    steel, gum, mud = np.array((70.0, 62, 54)), np.array((50.0, 48, 46)), np.array(dust, float)
    if burnt:
        steel, gum, mud = np.array((60.0, 40, 30)), np.array((40.0, 32, 28)), np.array((46.0, 41, 37))
    k = 0.0 if burnt else 1.0
    bright = np.array((118.0, 112, 102))

    def edge(w, h, n1):
        """The belt from the side, w along a link and h above the inner face (mm): the connectors, between them the pins' ends and the rubber behind; colour, and where it is solid."""
        e = np.abs((w + LONG / 2) % LONG - LONG / 2)
        shape = (e < 47 - 0.16 * np.abs(h - 32)) & (h < 60) & (h > 2)
        mid_ = np.abs(e - 24)
        c = steel * (0.66 + 0.40 * n1 + 0.30 * h / 100)[..., None]
        pin = np.hypot(mid_, h - 30)
        c = np.where((np.abs(pin - 14) < 2.4)[..., None], c * 0.45, np.where((pin < 11.5)[..., None], c * 1.25, c))
        c = np.where((np.hypot(e, h - 52) < 6)[..., None], c * 0.5, c)
        return c, shape
    solid = np.zeros((H, W, 3))
    r_, u, x = grid(*FACE, WIDE)
    m = np.abs(x - WIDE / 2)
    h, bar = outside(u % LONG, x)
    n1, n2, n3 = wavy(u, x, 60, 1), wavy(u, x, 14, 2), wavy(u, x, 220, 3)
    h = h + 2.0 * (n1 - 0.5) + 1.2 * (n3 - 0.5)
    c = np.where((m > 172)[..., None], t.lit(h, 1.7, n1, steel, k * 0.4 * ss(56, 60, h) * n3), t.lit(h, 1.7, n1, gum, 0 * h))
    c = np.where((bar > 0.4)[..., None], c * (1.10 + 0.25 * n3[..., None]), c)
    dirt = dusty * ss(80, 30, h) * ss(0.20, 0.65, 0.5 * n2 + 0.5 * n1) + 0.22 * dusty * n2
    solid[r_] = c * (1 - dirt[..., None]) + mud * (0.55 + 0.4 * n3[..., None]) * dirt[..., None]
    slope[r_] = t.slopes(h * 0.55, WIDE)                 # (the gaps between the blocks are deep and narrow: at their full slope one side of each shone)
    gloss[r_] = k * np.where(m > 172, 0.08 + 0.26 * ss(56, 60, h), 0.03 + 0.05 * bar) * (1 - dirt) * (0.6 + 0.6 * n3)            # (steel connectors; rubber is dull)
    r_, u, x = grid(*INSIDE, WIDE)                       # inside: smooth rubber the wheels run on, the connectors with their horns' feet
    w, m = u % LONG, np.abs(x - WIDE / 2)
    e = np.minimum(w, LONG - w)
    h = 12 + 26 * ss(1.5, 7, e - 5) * ss(174, 168, m)
    h = np.where((e < 14) & (m > 172), 14 + 14 * np.sqrt(np.clip(1 - (e / 14) ** 2, 0, 1)), h)
    q = connector(w, x)
    h = np.maximum(h, np.where(q > 0, 34 + 8 * ss(0, 6, q), 0)) + 16 * ss(30, 22, e) * ss(12, 7, np.abs(m - 195.5))
    n1, n3 = wavy(u, x, 60, 4), wavy(u, x, 220, 5)
    run = ss(118, 108, m)
    c = np.where((m > 172)[..., None], t.lit(h + 2 * n1, 1.9, n1, steel, k * 0.35 * n3), t.lit(h + 2 * n1, 1.9, n1, gum, 0 * h) * (1 + 0.28 * run * n3)[..., None])
    solid[r_] = c * (1 - 0.30 * dusty) + mud * 0.30 * dusty * (0.6 + 0.5 * n1[..., None])
    slope[r_] = t.slopes(h + 2 * n1, WIDE)
    gloss[r_] = k * np.where(m > 172, 0.24 * ss(30, 40, h), 0.03 + 0.07 * run) * (0.5 + 0.6 * n3) * (1 - 0.3 * dusty)
    if keep is not None:
        keep['slope'], keep['gloss'] = slope, gloss
    r_, u, q = grid(*SIDE, OUT * 1e3)
    n1 = wavy(u, q, 90, 6)
    c, shape = edge(u % LONG, OUT * 1e3 - q, n1)
    solid[r_] = np.where(shape[..., None], c, gum * (0.30 + 0.22 * n1)[..., None])

    keyed, full = np.zeros((H, W, 3)), np.zeros((H, W), bool)
    r_, u, x = grid(*BARS, WIDE)
    n1, n2, n3 = wavy(u, x, 60, 1), wavy(u, x, 14, 2), wavy(u, x, 220, 3)
    b = chevron(u % LONG, x)
    c = gum * (0.95 + 0.45 * n1 + 0.25 * n3)[..., None]
    c = c + (np.array((92.0, 88, 82)) - c) * (0.45 * k * ss(2, 9, b) * ss(0.25, 0.7, 0.6 * n1 + 0.4 * n3))[..., None]       # (worn grey by the road)
    c = c + (mud - c) * (0.30 * dusty * ss(0.35, 0.75, n2))[..., None]
    keyed[r_], full[r_] = c, b > 0
    r_, u, x = grid(*LOWER, WIDE)
    n1, n2 = wavy(u, x, 60, 1), wavy(u, x, 14, 2)
    c = gum * (0.70 + 0.40 * n1)[..., None]
    keyed[r_], full[r_] = c + (mud - c) * (0.35 * dusty * ss(0.3, 0.7, n2))[..., None], chevron(u % LONG, x, 2.5) > 0
    r_, u, q = grid(*EDGE, 106.0)
    keyed[r_], full[r_] = edge(u % LONG, 100 - q, wavy(u, q, 90, 6))
    r_, u, q = grid(*TEETH, (FOOT - HORN) * 1e3)         # the horns: from their foot to the tip
    q = q - FOOT * 1e3
    w = np.abs((u + LONG / 2) % LONG - LONG / 2)
    n1 = wavy(u, q, 90, 7)
    half = np.where(q < 60, 31 - 0.33 * np.maximum(q, 0), np.sqrt(np.clip(13 ** 2 - (q - 62) ** 2, 0, None)))
    c = steel * (0.70 + 0.5 * n1 + 0.1 * (q > 50))[..., None]
    rub = k * ss(9, 2, half - w) * ss(0.3, 0.7, n1)
    keyed[r_], full[r_] = c * (1 - 0.6 * rub[..., None]) + bright * 0.65 * rub[..., None], w < half
    return np.clip(solid, 0, 255), np.clip(keyed, 0, 255), full
