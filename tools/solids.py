"""solids.py : shapes that every gun script needed again (from sten.py and thompson.py). Millimetres, x right, y up, z forward; all return text for cast.Script.part or points."""
import math

import numpy as np

import cast as CA
import shapes as SH
from cast import across, along, at, circ, round_poly, tube, vertical


def box(z0, z1, x0, x1, y0, y1):
    q = [(z0, y0), (z1, y0), (z1, y1), (z0, y1)]
    return across([(x0, q), (x1, q)])


def side(s, a, b):
    return tuple(sorted((s * a, s * b)))


def capsule(z0, z1, y, h, n=7):
    """Outline (z, y) with round ends, h high."""
    r = h / 2
    return [(z1 - r + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, n)] + [(z0 + r - r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(math.pi / 2, -math.pi / 2, n)]


def stadium(z0, z1, w, n=6, x=0.0):
    """Outline (x, z) with round ends, 2 w wide, for `vertical`."""
    return [(x + w * math.cos(t), z1 - w + w * math.sin(t)) for t in np.linspace(0, math.pi, n)] + [(x + w * math.cos(t), z0 + w + w * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, n)]


def span(P, z):
    """Upper and lower height of an outline [(z, y)] at z."""
    y = []
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        if (a - z) * (c - z) <= 0 and a != c:
            y.append(b + (d - b) * (z - a) / (c - a))
    return max(y), min(y)


def oval(yt, yb, w, n=30, e=2.4, narrow=0.0, low=None):
    """Closed section (x, y) between two heights, half width w, squarish round (e; low: another one for the lower half); its upper part narrower."""
    c, h, o = (yt + yb) / 2, (yt - yb) / 2, []
    for j in range(n):
        a = (j + .5) * 2 * math.pi / n
        C_, S_ = math.cos(a), math.sin(a)
        k = low if low and S_ < 0 else e
        s = math.copysign(abs(S_) ** (2 / k), S_)
        o.append((w * (1 - narrow * max(s, -.3)) * math.copysign(abs(C_) ** (2 / k), C_), c + h * s))
    return o


def arch(w, yt, yb, n=13):
    """Section of a trough upside down: half round on top (radius w), straight sides below; cut off higher up, it is only the top of the round."""
    c = yt - w
    a = math.asin(min(.97, max(0.0, (yb - c) / w)))
    q = [(w * math.cos(t), c + w * math.sin(t)) for t in np.linspace(a, math.pi - a, n)]
    return [(q[0][0], min(yb, q[0][1]) - .01)] + q + [(q[-1][0], min(yb, q[-1][1]) - .01)]


def track(w, yt, yb, r, n=13, m=5):
    """Half round on top, below flat with corners of radius r."""
    o = [(w * math.cos(t), yt - w + w * math.sin(t)) for t in np.linspace(0, math.pi, n)]
    return o + [(-w + r - r * math.cos(t), yb + r - r * math.sin(t)) for t in np.linspace(0, math.pi / 2, m)] + [(w - r + r * math.sin(t), yb + r - r * math.cos(t)) for t in np.linspace(0, math.pi / 2, m)]


def dome(P, name, q, r, s, x0, x1, n=16):
    """Pin or rivet head on side s, from |x| = x0 to x1."""
    z, y = q
    P.part(name, across(sorted([(s * x0, circ(z, y, r, n)), (s * (x1 - (x1 - x0) * .4), circ(z, y, r, n)), (s * (x1 - (x1 - x0) * .1), circ(z, y, r * .8, n)), (s * x1, circ(z, y, r * .45, n))], key=lambda t: t[0])))


def strap(p, t, h):
    """A bent strip (trigger guard) along the points p [(z, y)]: t thick, 2 h wide, its edges rounded."""
    p = np.array(p, float)
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    s = lambda w: [tuple(v) for v in p + n * w / 2] + [tuple(v) for v in (p - n * w / 2)[::-1]]
    return across([(-h, s(t * .5)), (-h + .7, s(t)), (h - .7, s(t)), (h, s(t * .5))])


def buttplate(P, name, outline, width, over=16.0, n=15, back=2.0, front=1.2):
    """Steel sheet along the rear edge of a butt whose outline [(z, y)] is given; width: half width at the share t of its height (0 below, 1 above)."""
    zr = min(q[0] for q in outline)
    rear = [q for q in outline if q[0] < zr + over]
    y0, y1 = min(q[1] for q in rear) + .8, max(q[1] for q in rear) - .6
    f = [(q[1], q[0]) for q in outline]
    R = []
    for t in [0, .015, .05, .11] + list(np.linspace(.2, .8, n - 8)) + [.89, .95, .985, 1.0]:
        y = y0 + (y1 - y0) * t
        z, w = span(f, y)[1], width(t)
        R.append((y, [(-w, z + front), (-w, z - back / 2), (-w + 1.0, z - back), (w - 1.0, z - back), (w, z - back / 2), (w, z + front)]))
    P.part(name, vertical(R))

def spaced(p, d):
    """The line without points nearer than d to the one before."""
    o = [p[0]]
    for q in p[1:]:
        if math.dist(q, o[-1]) >= d:
            o.append(q)
    return o


def curve(q):
    """Smooth line y(x) through the points without overshoot (monotone cubic)."""
    x, y = np.array(sorted(q), float).T
    h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    m[0], m[-1] = d[0], d[-1]

    def f(v):
        v = min(max(v, x[0]), x[-1]); i = min(max(int(np.searchsorted(x, v)) - 1, 0), len(h) - 1); t = (v - x[i]) / h[i]
        return float(y[i] * (1 + 2 * t) * (1 - t) ** 2 + h[i] * m[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + h[i] * m[i + 1] * t * t * (t - 1))
    return f
