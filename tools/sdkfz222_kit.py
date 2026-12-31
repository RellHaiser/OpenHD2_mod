"""Small fittings for the Sd.Kfz. 222: hinges, latches, straps, cans. Each function returns Sculta expressions.

T is a Plate of sdkfz222_source.py: u along it, v up it, w out of it (mm). What lies on something else stands at least 3 mm out, or it flickers in the game.
"""
import numpy as np

from panzer3j_parts import cone, nut         # noqa: F401  (bolts with a pointed and with a flat head)

a_ = np.array


def unit(v):
    return a_(v, float) / np.linalg.norm(v)


def belt(s, P, wide, thick, up):
    """A flat bar or strap through the points P. `up` is the way its thin side looks."""
    return 'sweep(rect2d(%s,%s),%s,up=(%.4f,%.4f,%.4f))' % (s.f(thick), s.f(wide), s.pts(P), up[2], -up[0], up[1])


def out_of(T):
    return T.at(0, 0, 1) - T.at(0, 0, 0)


def slab(s, T, u, v, wide, tall, w0, w1, r=0, n=2, more='', holes=()):
    """A flat piece on the plate, its middle at (u, v)."""
    P = [(u - wide / 2, v - tall / 2), (u + wide / 2, v - tall / 2), (u + wide / 2, v + tall / 2), (u - wide / 2, v + tall / 2)]
    return T.solid(s.c.rounded(P, r, n) if r else P, w0, w1, holes, more)


def hinge(s, L, T, u, v, wide, deep, bolts, along='u', w=0.0, r=8):
    """Two leaves and the pin between them, which lies along u or v; bolts go to the list."""
    turn = (lambda a, b: (u + a, v + b)) if along == 'u' else (lambda a, b: (u + b, v + a))
    out = []
    for d in (-1, 1):
        q = [(-wide / 2, d * 5), (wide / 2, d * 5), (wide / 2 * (0.82 if L == 0 else 1), d * (deep + 5)), (-wide / 2 * (0.82 if L == 0 else 1), d * (deep + 5))]
        out.append(T.solid([turn(*p) for p in q], w - 2, w + 6))
    n = 3 if L == 0 else 1
    for i in range(n):
        a = [-wide / 2 + wide * (i + e) / n for e in (0.02, 0.98)]
        out.append(s.rod([T.at(*turn(x, 0), w + 6) for x in a], r - (i == 1), 8))
    if L == 0:
        bolts += [nut(s, T.at(*turn(a * wide * 0.27, d * (deep * 0.62 + 5)), w + 5), out_of(T), 7, 5) for a in (-1, 1) for d in (-1, 1)]
    return out


def toggle(s, L, T, u, v, w=0.0, k=1.0):
    """A toggle latch over a gap at v: its lever below, the hook above, the wire bail between them."""
    if L:
        return [slab(s, T, u, v, 22 * k, 66 * k, w - 1, w + 11)]
    return [slab(s, T, u, v - 24 * k, 28 * k, 30 * k, w - 1, w + 6, 4, 1), slab(s, T, u, v - 19 * k, 17 * k, 40 * k, w + 8, w + 14, 5, 1), slab(s, T, u, v + 25 * k, 20 * k, 20 * k, w - 1, w + 11, 4, 1),
            s.rod([T.at(u + a * k, v + b * k, w + 13) for a, b in ((-12, -14), (-12, 32), (-8, 38), (8, 38), (12, 32), (12, -14))], 2.6, 4)]


def padlock(s, L, T, u, v, w, sides=12):
    n = out_of(T)
    o = T.at(u, v, w)
    up = T.at(u, v + 1, w) - o
    side = T.at(u + 1, v, w) - o
    return [s.turned([(0, 0), (15, 0), (18, 3), (18, 9), (15, 12), (0, 12)], o, n, sides), s.rod([o + side * 9 * np.cos(t) + up * (13 + 14 * np.sin(t)) + n * 6 for t in np.linspace(0, np.pi, sides // 2)], 3, 5 if sides > 8 else 4)]


def grab(s, T, u, v, wide, high, r=7, along='u', n=6):
    """A handle of round bar with its feet on the plate."""
    q = [(-1, -3), (-1, high * 0.65), (-0.80, high), (0.80, high), (1, high * 0.65), (1, -3)]
    return s.rod([T.at(u + (a * wide / 2 if along == 'u' else 0), v + (a * wide / 2 if along == 'v' else 0), h) for a, h in q], r, n)


def eye(s, T, u, v, r=17, bar=5, turn=0.0):
    """A lug for a strap or a padlock: a half ring standing on the plate."""
    c_, s_ = np.cos(turn), np.sin(turn)
    return s.rod([T.at(u + r * np.cos(t) * c_, v + r * np.cos(t) * s_, r * 1.2 * np.sin(t) - 2) for t in np.linspace(0, np.pi, 7)], bar, 5)


def can(s, L, T, u0=0.0, v0=0.0, turn=0.0):
    """A 20 litre can with its broad side on the plate T, turned in the plate by `turn` degrees: {piece: solids}."""
    c_, s_ = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    q = lambda a, b: (u0 + a * c_ - b * s_, v0 + a * s_ + b * c_)                                    # noqa: E731
    W, H, D = 345.0, 440.0, 162.0
    line = lambda g: [q(a, b) for a, b in s.c.rounded([(-W / 2 - g, -H / 2 - g), (W / 2 + g, -H / 2 - g), (W / 2 + g, H / 2 - 62 + g * 0.6), (W / 2 - 74 + g * 0.6, H / 2 + g), (-W / 2 - g, H / 2 + g)], 36 + g, (3, 1, 1, 0)[L])]      # noqa: E731
    out = {'can': [T.solid(line(0), 0, D, more=' | bevel(outer_rim,15)' if L == 0 else '')]}
    if L == 0:                                              # its two halves meet in a welded seam
        out['canseam'] = [T.solid(line(5), D / 2 - 2.5, D / 2 + 2.5)]
    if L < 2:
        ribs = []
        for w0, w1 in ((D - 3, D + 5), (-5, 3)):
            if L == 0:
                hole = [q(a, b) for a, b in s.c.rounded([(-112, -150), (112, -150), (112, 118), (-112, 118)], 22, 1)]
                ribs.append(T.solid([q(a, b) for a, b in s.c.rounded([(-126, -164), (126, -164), (126, 132), (-126, 132)], 30, 2)], w0, w1, [hole]))
            for d in (1, -1):
                ribs.append(T.solid([q(a, b) for a, b in ((-113, -16 - d * 126), (-101, -16 - d * 137), (113, -16 + d * 126), (101, -16 + d * 137))], w0 + 0.7 * d, w1 - 1.5 + 0.7 * d))
        out['canribs'] = ribs
        top = H / 2
        bars = [s.rod([T.at(*q(a, top + b), w) for a, b in ((-128, -4), (-124, 30), (-104, 38), (30, 38), (50, 30), (54, -4))], 8.5, 6) for w in (D * 0.20, D * 0.5, D * 0.80)]
        out['canhandles'] = bars if L == 0 else bars[::2]
        o, up = T.at(*q(W / 2 - 42, top - 30), D / 2), unit(T.at(*q(0.62, 0.78), 0) - T.at(*q(0, 0), 0))
        out['cancap'] = [s.turned([(0, -8), (31, -8), (31, 14), (27, 24), (0, 26)], o, up, 10)]
        if L == 0:
            side = out_of(T)
            out['cancap'] += [s.rod([o + up * 6 + side * a for a in (-36, 36)], 6, 6), s.rod([o + up * 8 + side * 34, o + up * 32 + side * 20, o + up * 32 - side * 20, o + up * 8 - side * 34], 4, 5)]
    return out


def skin(s, rows, mids=None):
    """A closed solid through rings of points (as many in each); both ends are closed flat, as fans about their middle or about the points `mids`."""
    n, P = len(rows[0]), [a_(p, float) for r in rows for p in r]
    F = [t for i in range(len(rows) - 1) for j in range(n) for a, b, d, e in [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)] for t in ((a, b, d), (a, d, e))]
    for i, way in ((0, 1), (len(rows) - 1, -1)):
        P.append(np.mean(rows[i], 0) if mids is None else a_(mids[min(i, 1)], float))
        F += [(len(P) - 1, i * n + (j + 1) % n, i * n + j)[::way] for j in range(n)]
    if sum(P[a] @ np.cross(P[b], P[d]) for a, b, d in F) < 0:                # (its volume tells which side is out)
        F = [t[::-1] for t in F]
    return 'facets([%s],[%s])' % (','.join(s.pt(p) for p in P), ','.join('[%d,%d,%d]' % t for t in F))


def cloth(s, L, T, line, thick, lumps, seed=1, base=0.0):
    """Folded cloth on the plate: a soft slab over the outline (u0, u1, v0, v1), `thick` high, with `lumps` of unevenness. One closed sheet."""
    u0, u1, v0, v1 = line
    r = np.random.default_rng(seed)
    n, m = ((15, 9), (8, 5), (4, 3), (3, 2))[L]
    a, b = np.linspace(-1, 1, n), np.linspace(-1, 1, m)
    wave = [(r.uniform(1.0, 3.4), r.uniform(1.0, 3.0), r.uniform(0, 6.28), r.uniform(0.4, 1.0)) for _ in range(6)]
    rows = []
    for x in a:
        row = []
        for y in b:
            edge = min(1.0, (1 - abs(x)) * 9 + 0.05) ** 0.5 * min(1.0, (1 - abs(y)) * 7 + 0.05) ** 0.5
            bump = sum(k * np.sin(p * x * 3 + q * y * 3 + f) for p, q, f, k in wave) / 6
            row.append(T.at((u0 + u1) / 2 + x * (u1 - u0) / 2 * (1 + 0.03 * np.sin(y * 5 + seed)), (v0 + v1) / 2 + y * (v1 - v0) / 2 * (1 + 0.04 * np.sin(x * 6 + seed)), base + edge * (thick + lumps * bump)))
        rows.append(row)
    return s.c.sheet(rows, max(3.0, thick * 0.3) if L < 2 else 4)
