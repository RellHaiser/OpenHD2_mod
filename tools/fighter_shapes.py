"""Shapes that aeroplanes are made of, for Sculta (https://github.com/wrong-nebula/sculta): bodies lofted through sections, wings, blades, a pilot.

Used by macchi_source.py and bf109_source.py. Millimetres; X is to the aeroplane's right, Y up, Z ahead, as in the game.

An aeroplane is written down as a three-view drawing shows it: S, how far something is behind the foremost point, and H, how high it is over the propeller's axis. `Place` turns that into X, Y, Z.
All skins are nets of points computed here and given to Sculta as `facets`; rods, turned parts and boxes are Sculta's own.
"""
import numpy as np

import citroen_source as c
from citroen_source import box, f, pt, rod, smooth, spline, turned      # noqa: F401

a_ = np.array


class Place:
    def __init__(self, nose, axis):
        self.nose, self.axis = float(nose), float(axis)

    def __call__(self, x, h, s):
        """The point X, H, S (numbers or arrays) as X, Y, Z."""
        x, h, s = np.broadcast_arrays(*(np.asarray(v, float) for v in (x, h, s)))
        return np.stack((x, self.axis + h, self.nose - s), -1)

    def back(self, P):
        """X, Y, Z in mm as X, H, S."""
        P = np.asarray(P, float)
        return P[..., 0], P[..., 1] - self.axis, self.nose - P[..., 2]

    def box(self, x0, x1, h0, h1, s0, s1):
        return box(x0, x1, self.axis + h0, self.axis + h1, self.nose - s1, self.nose - s0)

    def rod(self, P, r, n=8):
        return rod([self(*p) for p in P], r, n)


# ---- nets ------------------------------------------------------------------------------------------------------

def facets(V, F):
    """Sculta's text for a closed net; its faces are turned outwards here (checked by the volume, not by thinking)."""
    V, F = a_(V, float), a_(F, int)
    m = V.mean(0)
    if np.einsum('ij,ij->i', V[F[:, 0]] - m, np.cross(V[F[:, 1]] - m, V[F[:, 2]] - m)).sum() < 0:
        F = F[:, ::-1]
    return 'facets([%s],[%s])' % (','.join(pt(v) for v in V), ','.join('[%d,%d,%d]' % tuple(q) for q in F))


def welded(quads):
    """Points and triangles of quads (n x 4 x 3); corners within 0.1 mm are one, what has no area is left out. The shorter diagonal divides."""
    q = np.round(a_(quads, float), 1) + 0.0
    V, at = np.unique(q.reshape(-1, 3), axis=0, return_inverse=True)
    at = at.reshape(-1, 4)
    F = []
    for t in at:
        P = V[t]
        first = ((t[0], t[1], t[2]), (t[0], t[2], t[3])) if np.linalg.norm(P[0] - P[2]) <= np.linalg.norm(P[1] - P[3]) + 0.5 else ((t[0], t[1], t[3]), (t[1], t[2], t[3]))
        F += [x for x in first if len(set(x)) == 3]
    return V, a_(F)


def loft(R):
    """The solid through the closed rings R (k x n x 3); both ends are closed with fans unless a ring is a single point."""
    R = a_(R, float)
    k, n = R.shape[:2]
    quads = [(R[i, j], R[i, (j + 1) % n], R[i + 1, (j + 1) % n], R[i + 1, j]) for i in range(k - 1) for j in range(n)]
    for i, back in ((0, True), (k - 1, False)):
        if np.ptp(R[i], axis=0).max() > 0.2:
            m = R[i].mean(0)
            for j in range(n):
                q = (m, R[i, (j + 1) % n], R[i, j], R[i, j]) if back else (m, R[i, j], R[i, (j + 1) % n], R[i, (j + 1) % n])
                quads.append(q)
    return facets(*welded(quads))


def oval(n, up, down, wide, k_up=2.0, k_down=2.0, sill=None, share=0.62):
    """A section round (0, 0): n points from the lowest one up on the right hand side, over the top and down on the left. `up`, `down`, `wide`: how far it reaches; k: 2 an ellipse,
    more is squarer. `sill`: the angle (from the side, upwards) where one of the points must be, `share` of the half's steps below it."""
    half = n // 2
    if sill is None:
        t = np.linspace(-np.pi / 2, np.pi / 2, half + 1)
    else:
        m = int(round(half * share))
        t = np.r_[np.linspace(-np.pi / 2, sill, m + 1), np.linspace(sill, np.pi / 2, half - m + 1)[1:]]
    co, si = np.cos(t), np.sin(t)
    k = np.where(si > 0, k_up, k_down)
    x = wide * np.abs(co) ** (2 / k)
    y = np.where(si > 0, up, -down) * np.abs(si) ** (2 / k)
    x[0] = x[-1] = 0.0
    return np.r_[np.stack((x, y), 1), np.stack((-x[1:-1], y[1:-1]), 1)[::-1]]


# ---- wings -----------------------------------------------------------------------------------------------------

def thick(u):
    """A profile's thickness at u (0 the leading edge, 1 the trailing edge), 1 where it is thickest."""
    u = np.clip(u, 0, 1)
    return (0.2969 * np.sqrt(u) - 0.1260 * u - 0.3516 * u ** 2 + 0.2843 * u ** 3 - 0.1015 * u ** 4) / 0.10003


class Wing:
    """A wing, a tailplane or a fin. `rows`: (span, S of the leading edge, S of the trailing edge, lowest H, highest H) from the root to the tip; `droop`: how much lower the trailing edge is than the leading one;
    `chord`: where the chord is between the lowest and the highest point. For a fin span is H, and `lowest` and `highest` are X."""

    def __init__(self, rows, droop=0.0, chord=0.36):
        self.rows, self.droop, self.chord = a_(rows, float), droop, chord

    def at(self, span):
        r = self.rows
        return [np.interp(span, r[:, 0], r[:, i]) for i in range(1, 5)]

    def height(self, span, s, side):
        """H of the upper (side 1) or the lower skin (-1)."""
        le, te, lo, hi = self.at(np.abs(span))
        u = np.clip((np.asarray(s, float) - le) / np.maximum(te - le, 1e-6), 0, 1)
        mid = lo + self.chord * (hi - lo)
        t = np.maximum(thick(u), 0.012)
        return mid - self.droop * u * (te - le) / 1000 + np.where(side > 0, (hi - mid) * t, -(mid - lo) * t)

    def rings(self, n, spans=None, cut=(0.0, 1.0)):
        """Closed sections of 2n points at the rows' places (or `spans`), from cut[0] to cut[1] of the chord."""
        spans = self.rows[:, 0] if spans is None else a_(spans, float)
        out = []
        q = np.linspace(0, 1, n + 1)
        u = cut[0] + (cut[1] - cut[0]) * (q ** 1.7 if cut[0] < 0.02 else q)
        for sp in spans:
            le, te = self.at(sp)[:2]
            s = le + u * (te - le)
            top = np.stack((s, self.height(sp, s, 1)), 1)
            low = np.stack((s, self.height(sp, s, -1)), 1)
            r = np.r_[top[::-1], low[1:-1] if cut[0] < 0.02 else low[:-1]]
            r = np.r_[r, low[-1:]]
            out.append(np.c_[np.full(len(r), sp), r])
        return a_(out)                                   # span, S, H


def flat_wing(w, place, side, n, spans=None, cut=(0.0, 1.0)):
    R = w.rings(n, spans, cut)
    return loft(place(side * R[..., 0], R[..., 2], R[..., 1]))


def upright(w, place, n, spans=None, cut=(0.0, 1.0)):
    R = w.rings(n, spans, cut)
    return loft(place(R[..., 2], R[..., 0], R[..., 1]))


def plate(w, place, side, outline, out=7.0, steps=(10, 5), top=False, deep=20.0):
    """A thin cover lying on a wing: `outline` a function of (0..1) along it that gives (span, S) of its both edges; it stands `out` mm proud."""
    k = 1 if top else -1
    A, B = [], []
    for t in np.linspace(0, 1, steps[0] + 1):
        (p0, s0), (p1, s1) = outline(t)
        q = np.linspace(0, 1, steps[1] + 1)
        sp, s = p0 + (p1 - p0) * q, s0 + (s1 - s0) * q
        h = w.height(sp, s, k)
        A.append(place(side * sp, h + k * out, s))
        B.append(place(side * sp, h - k * deep, s))
    A, B = a_(A), a_(B)
    return shell(A, B)


def shell(A, B):
    """The closed solid between two nets of the same size."""
    n, m = A.shape[:2]
    quads = [(A[i, j], A[i, j + 1], A[i + 1, j + 1], A[i + 1, j]) for i in range(n - 1) for j in range(m - 1)]
    quads += [(B[i, j], B[i + 1, j], B[i + 1, j + 1], B[i, j + 1]) for i in range(n - 1) for j in range(m - 1)]
    rim = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, m)] + [(i, m - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(m - 2, 0, -1)]
    for p, q in zip(rim, rim[1:] + rim[:1]):
        quads.append((A[p], A[q], B[q], B[p]))
    # (all edges of the rim run the other way than the faces of A do: `turned_right` puts that right)
    V, F = welded(quads)
    return facets(V, turned_right(F))


def turned_right(F):
    """Triangles of a closed net, each turned as its neighbours are."""
    F = [tuple(t) for t in F]
    at = {}
    for i, t in enumerate(F):
        for j in range(3):
            at.setdefault(frozenset((t[j], t[(j + 1) % 3])), []).append(i)
    done, out = set(), list(F)
    for first in range(len(F)):
        if first in done:
            continue
        done.add(first)
        more = [first]
        while more:
            i = more.pop()
            t = out[i]
            for j in range(3):
                a, b = t[j], t[(j + 1) % 3]
                for k in at[frozenset((a, b))]:
                    if k not in done:
                        u = out[k]
                        if any((u[m], u[(m + 1) % 3]) == (a, b) for m in range(3)):
                            out[k] = u[::-1]
                        done.add(k)
                        more.append(k)
    return a_(out)


# ---- small things ----------------------------------------------------------------------------------------------

def blade(place, s, turn, rows, n):
    """A propeller's blade from the hub outwards, `turn` degrees from straight up (clockwise as the pilot sees it). `rows`: (radius, width, thickness, pitch in degrees, where its middle is: +ahead of the turning)."""
    t = np.radians(turn)
    R = []
    for r, w, d, pitch, off in rows:
        p = np.radians(pitch)
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        u, v = np.cos(a) * w / 2 + off, np.sin(a) * d / 2
        across, ahead = u * np.cos(p) - v * np.sin(p), u * np.sin(p) + v * np.cos(p)
        R.append(place(r * np.sin(t) + across * np.cos(t), r * np.cos(t) - across * np.sin(t), s - ahead))
    return loft(R)


def drop(place, along, n):
    """A streamlined lump: `along` rows of (X, H, S of its middle, half its width, half its height, tilt in degrees of the height from straight up, to the right)."""
    R = []
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for x, h, s, w, t, tilt in along:
        k = np.radians(tilt)
        u, v = w * np.cos(a), t * np.sin(a)
        R.append(place(x + u * np.cos(k) + v * np.sin(k), h - u * np.sin(k) + v * np.cos(k), s))
    return loft(R)


def pane(A, B, t=6.0):
    """Glass between two edges (lists of points), t mm thick."""
    A, B = a_(A, float), a_(B, float)
    G = np.stack((A, B), 1)
    n = np.cross(np.gradient(G, axis=0), (B - A)[:, None])
    n /= np.maximum(np.linalg.norm(n, axis=-1), 1e-9)[..., None]
    return shell(G + n * t / 2, G - n * t / 2)


def between(A, B, k):
    A, B = a_(A, float), a_(B, float)
    return A + (B - A) * k


def pilot(place, x, eye, s, L, part, frame, hands, arms=True):
    """A pilot from the hips up, his eyes at H = `eye`, S = s. `hands`: X, H, S of the left and of the right one."""
    n = (16, 10, 7, 5)[L]
    P = lambda dx, dh, ds: (x + dx, eye + dh, s + ds)                        # noqa: E731

    def ball(rows, dx=0.0, m=n):
        """Rows of (height over the eyes, half width, half depth, how far behind the eyes the middle is)."""
        a = np.linspace(0, 2 * np.pi, m, endpoint=False)
        return loft([place(x + dx + w * np.cos(a), eye + h, s + b + d * np.sin(a)) for h, w, d, b in rows])
    head = [(126, 0, 0, 82), (118, 42, 50, 82), (98, 70, 84, 80), (62, 87, 104, 78), (20, 90, 108, 76), (-22, 86, 102, 74), (-62, 76, 84, 72), (-96, 62, 66, 78), (-128, 58, 60, 84), (-160, 60, 62, 88)]
    part(frame + '__helmet', 'Leather', ball(head[::1 if L < 2 else 3] + ([] if L < 2 else head[-1:])))
    if L < 2:
        face = [(8, 0, 0, 8), (6, 54, 20, 12), (-24, 60, 40, 14), (-58, 52, 44, 14), (-88, 38, 36, 18), (-106, 18, 18, 24), (-110, 0, 0, 26)]
        part(frame + '__face', 'Skin', ball(face, m=max(n - 4, 6)))
        part(frame + '__nose', 'Skin', loft([place(x + w * a_((-1, 0, 1)), eye + h, s + b + a_((0, -e, 0))) for h, w, b, e in ((-4, 5, -24, 3), (-34, 13, -26, 26), (-44, 14, -24, 8))]), last=0)
        for k in (-1, 1):
            g = place(x + 33 * k, eye + 10, s - 30)
            part(frame + '__goggles', 'Black', turned([(0, -16), (33, -16), (34, 4), (28, 9), (0, 9)], g, (0.24 * k, 0.05, 1), 12))
            part(frame + '__lenses', 'Dial', turned([(0, 0), (27, 0), (25, 12), (0, 15)], g, (0.24 * k, 0.05, 1), 12), last=0)
        part(frame + '__strap', 'Black', rod([place(x + 92 * np.sin(t), eye + 12 + 6 * np.cos(t), s + 76 - 108 * np.cos(t)) for t in np.linspace(0.6, 2 * np.pi - 0.6, 13)], 7, 5), last=0)
    body = [(-140, 62, 60, 90), (-168, 96, 74, 92), (-192, 168, 92, 96), (-222, 206, 104, 98), (-280, 206, 116, 96), (-380, 176, 118, 88), (-520, 168, 116, 80), (-700, 176, 124, 60)]
    part(frame + '__jacket', 'Jacket', ball(body[::1 if L < 2 else 2] + ([] if L < 2 else body[-1:])))
    if L < 3 and arms:
        for k, hand in ((-1, hands[0]), (1, hands[1])):
            a, h = a_(P(186 * k, -226, 98)), a_(hand, float)
            elbow = (a + h) / 2 + a_((42 * k, -88, 34))
            way = spline([a, elbow, h], at=np.linspace(0, 1, (7, 5, 3)[L]))
            r = np.interp(np.linspace(0, 1, len(way)), (0, 0.5, 1), (62, 50, 34))
            t = np.linspace(0, 2 * np.pi, max(n - 6, 5), endpoint=False)
            R = []
            for i, q in enumerate(way):
                d = way[min(i + 1, len(way) - 1)] - way[max(i - 1, 0)]
                d = d / np.linalg.norm(d)
                u = np.cross(d, (1, 0, 0))
                u /= np.linalg.norm(u)
                v = np.cross(d, u)
                R.append(place(*(q[:, None] + r[i] * (u[:, None] * np.cos(t) + v[:, None] * np.sin(t)))))
            part(frame + '__sleeves', 'Jacket', loft(R))
            if L < 2:
                part(frame + '__gloves', 'Leather', loft([place(h[0] + w * np.cos(t), h[1] + w * np.sin(t), h[2] + b) for b, w in ((26, 0), (24, 34), (-10, 44), (-46, 40), (-62, 20), (-64, 0))]))
    if L < 1:
        for k in (-1, 1):                                # the harness
            part(frame + '__belts', 'Webbing', c.strip([place(*P(*q)) for q in ((60 * k, -166, 170), (74 * k, -164, 60), (78 * k, -205, 2), (70 * k, -300, -22), (52 * k, -420, -34))], 44, 5, up=(0, 1, 0)), last=0)
