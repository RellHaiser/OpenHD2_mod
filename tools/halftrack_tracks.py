"""The M3's tracks: tiger_tracks.py explains how the game treats a track and how such a mesh is built. Here are this car's path, its band and the band's textures.

This track has no links. It is an endless band of rubber, 55 mm thick, moulded over steel cables and cross pieces that lie 4 inches apart (ten to a metre here). Outside
are its bars, inside a row of steel guides, which run between the two halves of each wheel.

The game puts the HIGHEST vertex below a road wheel 10 cm above the ground, whatever the size of the wheel. The other tanks' tracks are 10 cm thick, and there this is the
face the wheels run on. Here it is a speck as high as the guides' tips, GUIDE above that face: so this thin band lies on the ground too.
"""
import numpy as np

import halftrack_source as s
import tiger_tracks as t
from surf import ss

X0, X1 = (v / 1e3 for v in s.TRACK)
WIDE, HALF = s.TRACK[1] - s.TRACK[0], (s.TRACK[1] - s.TRACK[0]) / 2
MID = s.MID / 1e3
OUT, BAR, GUIDE, FOOT = 0.037, 0.055, 0.045, 0.010       # the band's outer face, the bars' tops; how high the guides are, how deep their feet go into the band
LAYERS, RIBS, PAD = (0.043, 0.049, 0.055), 5, 0.005      # the bars' sheets one above the other, those across, how far the bars are from the edges
NEAR, LINKS, PITCH, LAST = t.NEAR, 10, 100.0, 6
SPROCKET, IDLER = s.SPROCKET / 1e3 + 0.001, s.IDLER / 1e3 + 0.001

FACE, INSIDE, SIDE = (0.004, 0.440), (0.452, 0.888), (0.900, 0.992)
BARS, LOWER, EDGE, TEETH = (0.005, 0.360), (0.372, 0.727), (0.742, 0.850), (0.865, 0.992)
save_keyed = t.save_keyed


def rows(P):
    """tiger_tracks.rows, for ten pieces to a metre."""
    way, out = t.rows(P)
    long = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum()
    return way / way[-1] * round(long * LINKS) / LINKS, out


def path():
    """The inner face as rows (z, y), closed, ahead along the ground first, round the wheels as they hang in the game. Also the rows right below the road wheels, from behind."""
    hang = {i: (z / 1e3, y / 1e3) for i, (z, y) in s.HANG.items()}
    r = s.WHEEL / 1e3
    front, idler = (*hang[1], SPROCKET), (*hang[LAST], IDLER)
    road = [(*hang[i], r) for i in range(LAST - 1, 1, -1)]

    def tangent(a, b):
        d = np.array((b[0] - a[0], b[1] - a[1]))
        return np.arctan2(d[1], d[0]) - np.pi / 2 + np.arcsin(np.clip((a[2] - b[2]) / np.hypot(*d), -1, 1))

    def arc(c, t0, t1, step=13.0):
        n = max(1, int(np.ceil(abs(t1 - t0) / np.radians(step))))
        return [np.array(c[:2]) + c[2] * np.array((np.cos(q), np.sin(q))) for q in np.linspace(t0, t1, n + 1)]
    down = -np.pi / 2
    t1, t3 = tangent(idler, road[0]), tangent(road[-1], front)
    under = [np.array((c[0], c[1] - r)) for c in road]
    clear = lambda Q, c: [q for q in Q if abs(q[0] - c[0]) > NEAR]           # noqa: E731
    low = clear(arc(road[0], t1, down), road[0]) + under + clear(arc(road[-1], down, t3), road[-1])
    # above: from the sprocket over the roller to the idler, hanging a little on both sides of it
    round_ = arc(front, t3, np.radians(94))
    roller = np.array((sum(s.ROAD) / 4e3, 0.742 + 0.096))
    top, a = [], round_[-1]
    for b, n, sag in ((roller, 7, 0.012), (np.array((idler[0], idler[1] + IDLER)), 6, 0.008)):
        top += [a + (b - a) * q - (0, 4 * sag * q * (1 - q)) for q in (i / n for i in range(1, n + (b is roller)))]
        a = b
    P = low + round_ + top + arc(idler, np.pi / 2, t1 + 2 * np.pi)
    P = [q for i, q in enumerate(P) if np.linalg.norm(q - P[i - 1]) > 0.004]
    first = max(range(len(P)), key=lambda i: P[i][0])
    P = P[first:] + P[:first]
    P = t.crossing(P, front[0], front[1], NEAR + 0.045, NEAR)
    P = np.array(t.crossing(P, idler[0], idler[1], NEAR, NEAR + 0.045))
    return P, [int(np.argmin(np.linalg.norm(P - q, axis=1))) for q in under]


def mesh(wheels, side):
    """[(vertices, triangles)] for the solid texture and for the one with holes; `wheels` {axle: (z, y, r)}: the wheels as the game has them, before they hang."""
    wheels = wheels[side]
    ribbon = t.ribbon
    P, under = path()
    way, out = rows(P)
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
    for i in range(1, LAST + 1):
        z, y, _ = wheels[i]
        near = np.flatnonzero((np.abs(P[:, 0] - z) < 0.054) & (P[:, 1] < y)).tolist()
        assert near == ([] if i in (1, LAST) else [under[LAST - 1 - i]]), (i, near)
    Q = [np.array((*p, w)) for p, w in zip(P, way)]
    for i in range(2, LAST):
        Q = t.crossing(Q, wheels[i][0], wheels[i][1], NEAR + 0.012, NEAR + 0.012)
    Q = t.crossing(Q, s.HANG[1][0] / 1e3, s.HANG[1][1] / 1e3, NEAR + 0.02, NEAR + 0.045)
    Q = np.array(t.crossing(Q, s.HANG[LAST][0] / 1e3, s.HANG[LAST][1] / 1e3, NEAR + 0.045, NEAR + 0.03))
    Q, w = Q[:, :2], np.append(Q[:, 2], way[-1])
    o = t.rows(Q)[1]
    holes += [ribbon(Q, w, o, MID + d, FOOT, MID + d, -GUIDE, *TEETH, (-1 if d < 0 else 1, 0)) for d in (-0.018, -0.006, 0.006, 0.018)]
    e = 1e-4
    for i, (z, y, r) in wheels.items():                  # the specks: as low as the sprocket and the idler reach, by the size the game reads; as high as the guides
        if i:
            top = y - r if i in (1, LAST) else P[under[LAST - 1 - i]][1] + GUIDE
            solid.append((np.array([(MID, top - e * k, z + e * (k == 1), 0, -1, 0, 0.0, 0.3) for k in range(3)]), np.array([(0, 1, 2)])))
    res = []
    for V, T in (t.joined(solid), t.joined(holes)):
        if side < 0:
            V = V * (-1, 1, 1, -1, 1, 1, 1, 1)
            T = T[:, ::-1]
        for i, (z, y, _) in wheels.items():
            if i:
                n = ((np.abs(V[:, 2] - z) < 0.0502) & (V[:, 1] < y)).sum()
                assert n == ((0, 2 * (len(LAYERS) + RIBS)) if res else (3, 11))[i not in (1, LAST)], (i, n)
        res.append((V, T))
    return res


# ---- the band -----------------------------------------------------------------------------------------------------

def bars(u, x):
    """Where the bars are, 0 to 1, at u (mm along a piece, 0 to 100) and x (mm across, 0 to 350): two rows of blocks, set off against each other, their inner ends slanting."""
    m = x - HALF
    v = (u + 50 * (m > 0)) % PITCH
    slant = 9 * np.clip(1 - np.abs(m) / 60, 0, 1)
    long = ss(3, 6, v - 8 - slant) * ss(3, 6, 64 - slant - v)
    return long * ss(PAD * 1e3 - 1, PAD * 1e3 + 3, HALF - np.abs(m)) * ss(5, 8, np.abs(m)) * (1 - 0.9 * ss(4.5, 2, np.abs(np.abs(m) - 92)))


def heights(u, x):
    """The outer face's height (mm)."""
    m = np.abs(x - HALF)
    h = 37 - 5 * ss(2, 8, np.abs(u % 50 - 25) - 10) * ss(HALF, HALF - 20, m)
    return h + (55 - h) * bars(u, x)


def inside(u, x):
    """The inner face's height: the band with the cross pieces' ends, and the guides' feet."""
    m = np.abs(x - HALF)
    piece = ss(4, 7, u - 14) * ss(4, 7, 74 - u)
    h = 20 + 3.0 * piece * ss(HALF - 46, HALF - 40, m) + 7 * piece * ss(44, 36, m)
    return h - 2.5 * ss(3, 1, np.abs(u - 94)) - 1.5 * ss(2.5, 1, np.abs(m - 52)), piece * ((m > HALF - 42) | (m < 40))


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
    steel, mud, rubber = np.array((78.0, 66, 54)), np.array(dust, float), np.array((56.0, 53, 49))
    if burnt:
        steel, mud, rubber = np.array((56.0, 38, 26)), np.array((46.0, 40, 33)), np.array((37.0, 31, 25))
    k = 0.0 if burnt else 1.0
    bright = np.array((120.0, 114, 104))

    def edge(w, h, n1, n3):
        """The band from the side, w along a piece and h above the inner face (mm): the steel's end in the rubber, the cables' layer."""
        c = rubber * (0.66 + 0.42 * n1 + 0.10 * h / 55)[..., None]
        end = ss(1, 3, w - 18) * ss(1, 3, 70 - w) * ss(1, 3, h - 7) * ss(1, 3, 27 - h)
        c = c * (1 - end[..., None]) + steel * (0.75 + 0.6 * n3)[..., None] * end[..., None]
        rim = np.clip(1 - np.minimum(np.minimum(np.abs(w - 18), np.abs(w - 70)), np.minimum(np.abs(h - 7), np.abs(h - 27))) / 2.4, 0, 1) * (w > 14) * (w < 74) * (h > 3) * (h < 31)
        c = c * (1 - 0.5 * rim)[..., None]
        return c * (1 - 0.35 * ss(3, 1, np.abs(w - 94)) * (h < 37))[..., None]
    solid, relief, gloss = np.zeros((H, W, 3)), np.zeros((H, W)), np.zeros((H, W))
    r_, u, x = grid(*FACE, WIDE)
    h, bar = heights(u % PITCH, x), bars(u % PITCH, x)
    n1, n2, n3 = wavy(u, x, 60, 1), wavy(u, x, 14, 2), wavy(u, x, 220, 3)
    c = t.lit(h * 1.5 + 2.0 * (n1 - 0.5), 1.0, n1, rubber, 0.0 * h, 2)
    dirt = dusty * ss(50, 36, h) * ss(0.2, 0.65, 0.5 * n2 + 0.5 * n1)
    solid[r_] = c * (1 - dirt[..., None]) + mud * (0.55 + 0.4 * n3[..., None]) * dirt[..., None]
    relief[r_] = h + 1.0 * n3
    r_, u, x = grid(*INSIDE, WIDE)
    h, metal = inside(u % PITCH, x)
    m = np.abs(x - HALF)
    n1, n3 = wavy(u, x, 60, 4), wavy(u, x, 220, 5)
    base = rubber * (1 - metal[..., None]) + steel * 1.05 * metal[..., None]
    run = ss(44, 50, m) * ss(140, 134, m)
    c = t.lit(h * 2 + 1.5 * n1, 1.2, n1, (1.0, 1.0, 1.0), 0.0 * h, 2) * base
    rub = k * (0.20 * run * ss(0.3, 0.7, n3) + 0.35 * metal * ss(0.35, 0.7, n1))
    c = c * (1 - rub[..., None]) + bright * rub[..., None]
    solid[r_] = c * (1 - 0.18 * dusty * (1 - run))[..., None] + mud * (0.18 * dusty * (1 - run))[..., None]
    relief[r_], gloss[r_] = h, 0.10 * run + 0.25 * metal * k
    r_, u, q = grid(*SIDE, OUT * 1e3)
    n1, n3 = wavy(u, q, 90, 6), wavy(u, q, 220, 8)
    solid[r_] = edge(u % PITCH, OUT * 1e3 - q, n1, n3)
    if keep is not None:
        keep['relief'], keep['gloss'] = relief, gloss

    keyed, full = np.zeros((H, W, 3)), np.zeros((H, W), bool)
    r_, u, x = grid(*BARS, WIDE)
    n1, n3 = wavy(u, x, 60, 1), wavy(u, x, 220, 3)
    bar = bars(u % PITCH, x)
    worn = ss(0.35, 0.75, n3) * 0.35 * k
    c = rubber * (0.95 + 0.45 * n1)[..., None]
    c = c * (1 - worn[..., None]) + mud * 0.8 * worn[..., None]
    keyed[r_], full[r_] = c * (0.72 + 0.28 * ss(0.5, 0.95, bar))[..., None], bar > 0.5
    r_, u, x = grid(*LOWER, WIDE)
    keyed[r_], full[r_] = rubber * (0.60 + 0.35 * wavy(u, x, 60, 1))[..., None], bars(u % PITCH, x) > 0.35
    r_, u, q = grid(*EDGE, 22.0)                         # the bars' ends: q from their tops down. The outer edge is that of the row which is set off by half a piece
    w = (u + 50) % PITCH
    keyed[r_], full[r_] = rubber * (0.70 + 0.42 * wavy(u, q, 90, 6))[..., None], (w > 11 - 0.15 * q) & (w < 61 + 0.15 * q)
    r_, u, q = grid(*TEETH, (FOOT + GUIDE) * 1e3)        # the guides: from their foot to the tip
    q = q - FOOT * 1e3
    w = np.abs(u % PITCH - 44)
    n1 = wavy(u, q, 90, 7)
    half = np.where(q < 32, 30 - 0.28 * np.maximum(q, 0), np.sqrt(np.clip(21 ** 2 - ((q - 32) * 1.6) ** 2, 0, None)))
    c = steel * (0.62 + 0.5 * n1 + 0.1 * (q > 30))[..., None]
    rub = k * ss(9, 2, half - w) * ss(0.3, 0.7, n1)
    keyed[r_], full[r_] = c * (1 - 0.6 * rub[..., None]) + bright * 1.1 * 0.6 * rub[..., None], w < half
    return np.clip(solid, 0, 255), np.clip(keyed, 0, 255), full
