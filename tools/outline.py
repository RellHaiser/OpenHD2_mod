"""outline.py : shapes from the outlines of a photo (first written for tools/guns/pistols/pistols.py). Call setup() with the photo's scale, then give all points in its pixels.
Millimetres, x right, y up, z forward."""
import math

import numpy as np

import cast as CA
import shapes as SH
from cast import across, along, at, circ, round_poly

G = Z = Y = None


def setup(g, z, y):
    """g: photo point -> (z, y); z, y: the same for one column or row."""
    global G, Z, Y
    G, Z, Y = g, z, y


def pts(q, r=0.0, n=3):
    """Photo points -> (z, y) in mm; a third number is the radius of that corner, r the radius of the others."""
    return round_poly([G(u) for u in q], [u[2] if len(u) > 2 else r for u in q], n)


def soft(q, r=1.0, n=3, k=3, lim=38.0):
    """Outline through the points q: bent smoothly where it turns gently, corners sharper than lim degrees kept and rounded with r mm."""
    p = [np.array(G(u)) for u in q]
    m = len(p)
    turn = lambda i: math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(p[i] - p[i - 1], p[(i + 1) % m] - p[i]) / (np.linalg.norm(p[i] - p[i - 1]) * np.linalg.norm(p[(i + 1) % m] - p[i])))))))
    sharp = [turn(i) > lim for i in range(m)]
    o, rad = [], []
    for i in range(m):
        b, c = p[i], p[(i + 1) % m]
        L_ = np.linalg.norm(c - b)
        u = lambda v: v / np.linalg.norm(v) * L_                                       # tangents as long as the piece itself: no loops where the points lie unevenly
        tb = c - b if sharp[i] else u(c - p[i - 1])
        tc = c - b if sharp[(i + 1) % m] else u(p[(i + 2) % m] - b)
        o.append(tuple(b)); rad.append(r if sharp[i] else 0.0)
        if L_ > 1.6 and not (sharp[i] and sharp[(i + 1) % m]):
            for j in range(1, k):
                t = j / k
                o.append(tuple((2 * t ** 3 - 3 * t * t + 1) * b + (t ** 3 - 2 * t * t + t) * tb + (3 * t * t - 2 * t ** 3) * c + (t ** 3 - t * t) * tc)); rad.append(0.0)
    return round_poly(o, rad, n)


def smooth(q, k=3):
    return [G(u) for u in CA.smooth([u[:2] for u in q], k)]


def body(p, x0, x1, b=0.4, m=1, b0=None):
    """Side outline p [(z, y)] from x0 to x1, both edges rounded with radius b in m steps (b0: the radius at x0)."""
    b0 = b if b0 is None else b0
    A = [i * math.pi / 2 / m for i in range(m + 1)]
    L = [(x0 + b0 * (1 - math.cos(t)), SH.inset(p, b0 * (1 - math.sin(t)))) for t in A] if b0 else [(x0, p)]
    R = [(x1 - b * (1 - math.cos(t)), SH.inset(p, b * (1 - math.sin(t)))) for t in A] if b else [(x1, p)]
    return across(L + R)


def both(half):
    """Section from its right half [(x, y)], bottom to top."""
    return half + [(-x, y) for x, y in half[::-1] if x > 1e-6]


def bar(half, a, b, c=0.5):
    """Bar with that section between the photo columns a and b, front and back edge broken by c mm."""
    z0, z1 = sorted((Z(a), Z(b)))
    ym = (half[0][1] + half[-1][1]) / 2
    s = [(x - c * min(1, x / 3) if x else 0.0, y + c * (1 if y < ym - 1 else -1 if y > ym + 1 else 0)) for x, y in half]
    return along([(z0, both(s)), (z0 + c, both(half)), (z1 - c, both(half)), (z1, both(s))] if c else [(z0, both(half)), (z1, both(half))])


def hole(q, x0=-40.0, x1=40.0):
    """Cutter with a side outline of photo points."""
    p = [G(u) for u in q]
    return across([(x0, p), (x1, p)])


def strap(q, t, h, k=3):
    """Trigger guard: a strip t thick and 2 h wide along the photo points q, its edges rounded."""
    p = np.array(smooth(q, k))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    s = lambda w: [tuple(v) for v in p + n * w / 2] + [tuple(v) for v in (p - n * w / 2)[::-1]]
    return across([(-h, s(t * .45)), (-h + .35, s(t * .78)), (-h + .9, s(t)), (h - .9, s(t)), (h - .35, s(t * .78)), (h, s(t * .45))])


def disc(P, name, q, r, x0, x1, dome=0.0, n=28, slot=None):
    """Round head on the side of the gun, from x0 (inside) to x1; slot = its angle."""
    z, y = G(q)
    s = 1 if x1 > x0 else -1
    pr = [(x0, r), (x1 - s * (.35 + dome), r), (x1 - s * dome, r - .35)] + ([(x1 - s * dome * .35, r * .62), (x1, r * .2)] if dome else [])
    P.part(name, across([(x, circ(z, y, w, n)) for x, w in sorted(pr)]), *(["box(%.2f,2.0,%.2f) | rot(0,%d,0)" % (2.4 * r, max(.8, r * .26), slot) + at(x1 + s * .45, y, z)] if slot is not None else []))


def knurl(P, name, q, r, x0, x1, n=20, d=.35):
    z, y = G(q)
    f = lambda w: [((w - (d if j % 2 else 0)) * math.cos(math.pi * j / n) + z, (w - (d if j % 2 else 0)) * math.sin(math.pi * j / n) + y) for j in range(2 * n)]
    s = 1 if x1 > x0 else -1
    P.part(name, across(sorted([(x0, f(r)), (x1 - s * .5, f(r)), (x1, f(r - .5))])))


def joined(t, name="slide"):
    """The pieces of that part made one solid: no faces lying on each other (they flicker and bake dark seams)."""
    import re
    n = len(set(re.findall(r"^%s_(\d+) =" % name, t, re.M)))
    if n < 2:
        return t
    t = re.sub(r"^%s_(\d+) =" % name, r"_%s\1 =" % name, t, flags=re.M)
    return t + "%s_1 = _%s1%s\n" % (name, name, "".join(" | add(_%s%d)" % (name, i) for i in range(2, n + 1)))
