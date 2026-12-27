"""Shapes shared by the segmented hand grenades (Mills, Mk 2, F1): smooth turned bodies, cast blocks with rounded grooves, curved levers. Ours, not RellHaiser's.
Millimetres, game axes: x right, y up, z forward; the lever lies on -z."""
import math

import numpy as np


def smooth(q, k=8):
    """Catmull-Rom line through the points q, k steps between two."""
    q = [np.array(u, float) for u in q]
    e = [2 * q[0] - q[1]] + q + [2 * q[-1] - q[-2]]
    o = [tuple(float(v) for v in 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
         for a, b, c, d in zip(e, e[1:], e[2:], e[3:]) for t in (j / k for j in range(k))]
    return o + [tuple(float(v) for v in q[-1])]


def radius(prof):
    """Radius by height of a body with the profile [(y, r), ...], upwards, without corners."""
    s = smooth(prof, 10)
    ys, rs = [u[0] for u in s], [u[1] for u in s]
    return lambda y: float(np.interp(y, ys, rs))


def groove(s, w0, w1):
    """1 in a groove, 0 on a block: flat for w0 either side of the middle, round shoulders up to w1."""
    t = min(max((abs(s) - w0) / (w1 - w0), 0.0), 1.0)
    return 1.0 - t * t * (3 - 2 * t)


def blocks(R, rows, cols, depth, w0, w1, y_lo, y_hi, ys=(), phase=0.0, keep=None, fine=1):
    """Rings [(y, [(x, z), ...])] of a cast body: R radius by height, rows heights of the level grooves, cols columns between y_lo and y_hi.
    keep(angle, y): 0 to 1, how much of the grooves there is; fine 0 for the carried model."""
    rm = max(R(y) for y in np.linspace(y_lo, y_hi, 40))
    da = 2 * math.pi / cols
    off = [0.0, w0, w0 + .3 * (w1 - w0), w0 + .7 * (w1 - w0), w1] if fine else [0.0, w1]
    half = da * rm / 2
    side = sorted({round(u, 3) for u in off if u < half} | ({round(w1 + (half - w1) * .5, 3)} if fine else set()))
    s_ = [-u for u in side[:0:-1]] + side + [half]
    hs = sorted({round(v, 3) for v in list(ys) + [r + q * u for r in rows for u in off for q in (-1, 1)] if min(ys) <= v <= max(ys)})
    hs = [h for i, h in enumerate(hs) if i == 0 or h - hs[i - 1] > .12]
    out = []
    for y in hs:
        gh = max([groove(y - r, w0, w1) for r in rows] + [0.0])
        fade = min(1.0, max(0.0, min(y - y_lo, y_hi - y) / 4.5))
        ring = []
        for k in range(cols):
            for s in s_:
                a = phase + (k + (s + half) / (2 * half)) * da - da / 2
                g = max(gh, groove(s, w0, w1) * fade)
                r = R(y) - depth * g * (keep(a, y) if keep else 1.0)
                ring.append((r * math.sin(a), r * math.cos(a)))                      # angle from +z towards +x
        out.append((y, ring))
    return out


def plate(path, thick, half, sag, round_=0.0, n=7, k=5):
    """Curved strip of sheet steel for `across`: path [(z, y), ...] of its middle line, half its half width; the sides bend sag mm towards the body (+z),
    round_ shortens them at the end. Returns [(x, [(z, y), ...]), ...]."""
    full = np.array(smooth(path, k))
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(full, axis=0).T))]
    out = []
    for x in np.linspace(-half, half, n):
        u = abs(x / half)
        end = s[-1] - round_ * u ** 4
        t = np.linspace(0, end, len(full))
        q = np.stack([np.interp(t, s, full[:, 0]), np.interp(t, s, full[:, 1])], -1)
        g = np.gradient(q, axis=0)
        nrm = np.stack([-g[:, 1], g[:, 0]], -1) / np.hypot(g[:, 0], g[:, 1])[:, None]
        q = q + np.array([sag * u * u, 0.0])
        out.append((float(x), [tuple(v) for v in q + nrm * thick / 2] + [tuple(v) for v in (q - nrm * thick / 2)[::-1]]))
    return out


def cast_wear(d, AO, body, p, noise, deep=0.62):
    """Edge distances for `surf.metal` on cast iron under paint: nothing down in the grooves, on the crests only some stretches rubbed bare instead of a line round every block.
    deep: the light (AO) below which a place counts as groove, higher for shallow grooves."""
    n = 0.55 * noise(p, 62, 71) + 0.45 * noise(p, 210, 72)
    t = np.clip((0.60 - n) / 0.14, 0.0, 1.0)
    return np.where(body, np.where(AO < deep, 1.0, d + 0.00012 + 0.0014 * t * t * (3 - 2 * t)), d)


# --------------------------------------------------------------------------- the same helpers every grenade script has, in one place
def ccw(p):
    p = [tuple(q) for q in p]
    return p if sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) > 0 else p[::-1]


def rg(h, p):
    return "(%.4f,[%s])" % (h, ",".join("(%.4f,%.4f)" % q for q in ccw(p)))


def vertical(R):
    """Loft upwards: [(y, [(x, z), ...]), ...]."""
    return "loft([%s])" % ",".join(rg(y, [(z, -x) for x, z in p]) for y, p in sorted(R, key=lambda r: r[0]))


def across(R):
    """Loft from left to right: [(x, [(z, y), ...]), ...]."""
    return "loft([%s]) | rot(90,0,0)" % ",".join(rg(h, p) for h, p in sorted(R, key=lambda r: r[0]))


def along(R):
    """Loft forwards: [(z, [(x, y), ...]), ...]."""
    return "loft([%s]) | rot(90,0,90)" % ",".join(rg(z, [(-x, y) for x, y in p]) for z, p in sorted(R, key=lambda r: r[0]))


def circ(u, v, r, n=28, o=0.5, r2=None):
    return [(u + r * math.cos((j + o) * 2 * math.pi / n), v + (r2 or r) * math.sin((j + o) * 2 * math.pi / n)) for j in range(n)]


def turn_y(prof, n=32, x=0.0, z=0.0):
    return vertical([(y, circ(x, z, r, n)) for y, r in prof])


def turn_x(prof, n=24, z=0.0, y=0.0):
    return across([(x, circ(z, y, r, n)) for x, r in prof])


def turn_z(prof, n=24, x=0.0, y=0.0):
    return along([(z, circ(x, y, r, n)) for z, r in prof])


def round_poly(p, r, n=4):
    """Polygon with its corners rounded; r one radius or one for each corner."""
    o = []
    for i, b in enumerate(p):
        a, c = np.array(p[i - 1], float), np.array(p[(i + 1) % len(p)], float)
        b = np.array(b, float)
        q = r[i] if isinstance(r, (list, tuple)) else r
        u, w = (a - b), (c - b)
        q = min(q, 0.49 * np.linalg.norm(u), 0.49 * np.linalg.norm(w))
        s, e = b + u / np.linalg.norm(u) * q, b + w / np.linalg.norm(w) * q
        o += [tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e) for t in (k / n for k in range(n + 1))] if q > 0 else [tuple(b)]
    return o


def slab(fn, p, h0, h1, b=0.5):
    """Prism of the polygon p between h0 and h1 with bevelled edges; fn = vertical, across or along."""
    import shapes as SH
    if b <= 0:
        return fn([(h0, p), (h1, p)])
    i = SH.inset(p, b)
    return fn([(h0, i), (h0 + b, p), (h1 - b, p), (h1, i)])


def tube(pts, r=1.4, segs=10):
    """Wire through the points (x, y, z)."""
    return "tube([%s],r=%.3f,segs=%d)" % (",".join("(%.3f,%.3f,%.3f)" % (z, -x, y) for x, y, z in pts), r, segs)


def at(x, y, z):
    return " | move(%.3f,%.3f,%.3f)" % (z, -x, y)


class Script:
    """Collects the parts of one Sculta text."""

    def __init__(s):
        s.T, s.N = ['units("mm")'], {}

    def tmp(s, e):
        s.N["_"] = s.N.get("_", 0) + 1
        s.T.append("_t%d = %s" % (s.N["_"], e))
        return "_t%d" % s.N["_"]

    def part(s, name, e, *cuts):
        s.N[name] = s.N.get(name, 0) + 1
        b = s.tmp(e)
        s.T.append("%s_%d = %s" % (name, s.N[name], b) + "".join(" | cut(%s)" % s.tmp(c) for c in cuts))

    def text(s):
        return "\n".join(s.T) + "\n"
