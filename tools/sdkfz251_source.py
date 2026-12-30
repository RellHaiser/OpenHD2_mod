"""The shape of the Sd.Kfz. 251 Ausf. C, the German army's armoured half-track, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/sdkfz251_source.py LEVEL DIR        writes DIR/SdKfz251_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_sdkfz251.py calls text(LEVEL) and does the rest. The parts are in sdkfz251_parts.py.

The hull is flat armour, so it is described by its corners (CORNER) and by the plates between them (PLATES): a visor, a hinge or a cross is placed by two of its
coordinates, and the plate gives the third. The helpers are citroen_source.py's.

Millimetres; here X is to the car's right, Y up, Z ahead, X 0 the middle. A part is named <frame of the game>__<part>, after the frames of la_hakl_Ev; TELOE and TELOA are
what only the grey car or only the desert car has on its hull. The game's half-track is 0.89 of the real one along and across. Its wheels, seats, lamps and doors are kept,
and the hull is that of the real car between them.
"""
import os
import sys

import numpy as np

import citroen_source as cs
from citroen_source import (box, cutter, cutter_end, even, f, net, outline, pt, pts, rod, rounded, seg, sheet, smooth, spline, strip, turned)      # noqa: F401

RISE = 127.0                             # so much higher the crew sits in la_hakl_Af
ROOF, KNEE, SHELF = 1650.0, 1200.0, 790.0
FLOOR, BENCH = 430.0, 548.0               # in la_hakl_Ev; everything the crew sits on stands higher in la_hakl_Af (build_sdkfz251.py)
CAB = -180.0                             # the roof's rear edge, and the wall below it
MID = 770.0                              # the tracks' middle
TRACK = (645.0, 895.0)
FRONT_AXLE, WHEEL, FWHEEL, SPROCKET = 2047.0, 271.0, 395.0, 238.0
AXLE_Y = 366.0                           # the front axle's height in la_hakl_Ev
DROP = {0: 0.105, 1: 0.050, 2: 0.165, 3: 0.165, 4: 0.166, 5: 0.166, 6: 0.167, 7: 0.167, 8: 0.100}      # how far the wheels hang in the game (its springs and mass; both cars' mean)
ROAD = (202.0, -140.0, -481.0, -823.0, -1164.0, -1505.0)
IDLER = -1847.0

# The corners of the right side
CORNER = {
    'roof front': (610, ROOF, 450), 'roof rear': (610, ROOF, -2341), 'glacis': (779, 1420, 600), 'knee front': (940, KNEE, 640), 'knee rear': (940, KNEE, -2260),
    'door top': (510, ROOF, -2420), 'door knee': (510, KNEE, -2600), 'door foot': (510, 470, -2380), 'shelf rear': (670, SHELF, -2350), 'tub rear': (550, 607, -2390),
    'shelf front': (670, SHELF, 700), 'tub front': (550, 607, 700), 'bonnet rear': (600, 1420, 600), 'bonnet front': (390, 1160, 2220), 'nose wide': (560, 920, 2325),
    'nose low': (455, 560, 2482), 'fold': (800, 1034, 1050), 'chassis': (455, 560, 1000)}
CORNER = {k: np.array(v, float) for k, v in CORNER.items()}


def facets(P, T):
    return 'facets([%s],[%s])' % (','.join(pt(p) for p in P), ','.join('[%d,%d,%d]' % tuple(t) for t in T))


def hull_of(P):
    """The convex solid round the points P (X, Y, Z), as Sculta's facets: triangles, for the plates' corners do not lie in one plane to the last hair."""
    P = np.unique(np.round(np.array([np.asarray(p, float) for p in P]), 3), axis=0)
    Q = P + np.random.default_rng(1).uniform(-1, 1, P.shape) * 1e-3 + (P - P.mean(0)) / np.linalg.norm(P - P.mean(0), axis=1)[:, None] * 2e-3
    # four corners to begin with, as far apart as they get
    i = int(np.argmin(Q[:, 0]))
    k = int(np.argmax(np.linalg.norm(Q - Q[i], axis=1)))
    m = int(np.argmax(np.linalg.norm(np.cross(Q - Q[i], Q[k] - Q[i]), axis=1)))
    n = np.cross(Q[k] - Q[i], Q[m] - Q[i])
    o = int(np.argmax(np.abs((Q - Q[i]) @ n)))
    mid = Q[[i, k, m, o]].mean(0)

    def out(a, b, c):
        return (a, b, c) if np.cross(Q[b] - Q[a], Q[c] - Q[a]) @ (Q[a] - mid) > 0 else (a, c, b)
    T = [out(i, k, m), out(i, k, o), out(i, m, o), out(k, m, o)]
    for v in range(len(Q)):
        if v in (i, k, m, o):
            continue
        seen = [t for t in T if np.cross(Q[t[1]] - Q[t[0]], Q[t[2]] - Q[t[0]]) @ (Q[v] - Q[t[0]]) > 0]
        if not seen:
            continue
        edges = [(t[a], t[(a + 1) % 3]) for t in seen for a in range(3)]
        T = [t for t in T if t not in seen] + [(a, b, v) for a, b in edges if (b, a) not in edges]
    used = sorted({v for t in T for v in t})
    at = {v: n for n, v in enumerate(used)}
    return facets(P[used], [[at[v] for v in t] for t in T])


def tube(G):
    """A closed skin through rings of points, all with as many, shut at both ends."""
    G = np.array(G, float)
    n, k = G.shape[:2]
    P = np.concatenate((G.reshape(-1, 3), G[:1].mean(1), G[-1:].mean(1)))
    T = []
    for i in range(n - 1):
        for j in range(k):
            a, b, c, d = i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j
            T += [(a, b, c), (a, c, d)]
    T += [(n * k, (j + 1) % k, j) for j in range(k)] + [(n * k + 1, (n - 1) * k + j, (n - 1) * k + (j + 1) % k) for j in range(k)]
    v = sum(np.dot(P[a], np.cross(P[b], P[c])) for a, b, c in T)
    return facets(P, T if v > 0 else [t[::-1] for t in T])


class Plate:
    """A flat piece of armour through points in their order; `out` is a point outside of it."""

    def __init__(self, P, out):
        self.P = [np.array(p, float) for p in P]
        self.o = self.P[0]
        n = max((np.cross(b - a, c - a) for a, b, c in ((self.P[0], self.P[i], self.P[i + 1]) for i in range(1, len(self.P) - 1))), key=np.linalg.norm)
        self.n = n / np.linalg.norm(n)
        if (np.array(out, float) - self.o) @ self.n < 0:
            self.n = -self.n

    def solid(self, t=14.0, out=0.0):
        P = [p + self.n * out for p in self.P]
        return hull_of(P + [p - self.n * t for p in P])

    def at(self, x=None, y=None, z=None, h=0.0):
        """The place on the plate with the two coordinates given, `h` out of it."""
        p = [x, y, z]
        k = p.index(None)
        rest = sum(self.n[i] * (p[i] - self.o[i]) for i in range(3) if i != k)
        p[k] = self.o[k] - rest / self.n[k]
        return np.array(p, float) + self.n * h

    def cut(self, P, t, out):
        """A piece lying on the plate: corners as (x, y, z) with one None each."""
        q = [self.at(*p) for p in P]
        return hull_of([p + self.n * out for p in q] + [p + self.n * (out - t) for p in q])


def corners(names, s=1):
    return [CORNER[n] * (s, 1, 1) for n in names]


def _plates():
    c, out = CORNER, {}
    joint = [np.array((610, ROOF, -20.0)), np.array((940, KNEE, -20.0))]
    for s, k in ((1, 'R'), (-1, 'L')):
        m = lambda P: [np.array(p) * (s, 1, 1) for p in P]                    # noqa: E731
        side, below = (s * 2500, 2500, 0), (s * 2500, -2500, 0)
        out['cab' + k] = Plate(m([c['roof front'], joint[0], joint[1], c['knee front'], c['glacis']]), side)
        out['side' + k] = Plate(m([joint[0], c['roof rear'], c['knee rear'], joint[1]]), side)
        out['low' + k] = Plate(m([c['knee front'], c['knee rear'], c['shelf rear'], c['tub rear'], c['tub front'], c['shelf front']]), below)
        out['corner' + k] = Plate(m([c['roof rear'], c['knee rear'], c['door knee'], c['door top']]), (s * 2500, 2500, -4000))
        out['cornerlow' + k] = Plate(m([c['knee rear'], c['shelf rear'], c['tub rear'], c['door foot'], c['door knee']]), (s * 2500, -2500, -4000))
        out['bonnetside' + k] = Plate(m([c['bonnet front'], c['bonnet rear'], c['fold'], c['nose wide']]), (s * 2500, 2500, 1500))
        out['step' + k] = Plate(m([c['bonnet rear'], c['glacis'], c['fold']]), (s * 1500, 2500, 4000))
        out['step2' + k] = Plate(m([c['glacis'], c['knee front'], c['fold']]), (s * 2500, 2500, 4000))
        out['under' + k] = Plate(m([c['nose wide'], c['nose low'], c['chassis']]), (s * 4000, 0, 1500))
        out['under2' + k] = Plate(m([c['nose wide'], c['chassis'], c['fold']]), (s * 4000, 0, 1500))
        out['under3' + k] = Plate(m([c['fold'], c['knee front'], c['shelf front']]), (s * 4000, -500, 2500))
        out['under4' + k] = Plate(m([c['fold'], c['shelf front'], c['chassis']]), (s * 4000, -500, 2500))
        out['doorup' + k] = Plate(m([c['door top'], c['door knee'], c['door knee'] * (0, 1, 1), c['door top'] * (0, 1, 1)]), (0, 2500, -5000))
        out['doorlow' + k] = Plate(m([c['door knee'], c['door foot'], c['door foot'] * (0, 1, 1), c['door knee'] * (0, 1, 1)]), (0, -2500, -5000))
    both = lambda a, b: [c[a], c[b], c[b] * (-1, 1, 1), c[a] * (-1, 1, 1)]    # noqa: E731
    out['glacis'] = Plate(both('roof front', 'glacis'), (0, 3000, 3000))
    out['bonnet'] = Plate(both('bonnet front', 'bonnet rear'), (0, 4000, 1500))
    out['nose'] = Plate([c['bonnet front'], c['nose wide'], c['nose low'], c['nose low'] * (-1, 1, 1), c['nose wide'] * (-1, 1, 1), c['bonnet front'] * (-1, 1, 1)], (0, 1500, 5000))
    out['noselow'] = Plate([c['nose low'], (405, 370, 2430), (-405, 370, 2430), c['nose low'] * (-1, 1, 1)], (0, 0, 5000))
    out['roof'] = Plate([c['roof front'], (610, ROOF, CAB), (-610, ROOF, CAB), c['roof front'] * (-1, 1, 1)], (0, 4000, 0))
    return out


PLATES = _plates()
_n, _p = PLATES['bonnetsideR'].n, PLATES['bonnetsideR'].P
assert max(abs((q - _p[0]) @ _n) for q in _p) < 2, 'the bonnet side is not flat'


def side_x(y):
    """Half the hull's width at a height, along the crew's room."""
    return float(np.interp(y, (250, 607, SHELF, KNEE, ROOF), (550, 550, 670, 940, 610)))


# ---- the wings and the covers over the tracks, from the side: (Z, Y) of the sheet's upper face
WING = [(2440, 800), (2345, 893), (1810, 893), (1625, 606), (1255, 606), (1080, 826)]
COVER = [(1080, 826), (1000, 842), (-60, 806), (-1980, 806)]
TAIL = [(-1980, 806), (-2130, 780), (-2400, 520)]
WIDE = 930.0                             # the wings' outer edge
BOXES = ((-215, -700), (-706, -1190), (-1196, -1680))
# ---- what the crew sits on: the benches' frames of the game, (name, side, from z, to z)
BENCHES = (('Rectangle15', 1, -208, -1098), ('Rectangle14', 1, -1186, -2076), ('Rectangle01', -1, -208, -1098), ('Rectangle13', -1, -1186, -2076))
BACKS = (('Rectangle19', 1, -212, -1096), ('Rectangle18', 1, -1190, -2074), ('Rectangle16', -1, -212, -1096), ('Rectangle17', -1, -1190, -2074))

MATS = {'Paint': (0.05, 0.055, 0.06), 'Wheel': (0.06, 0.065, 0.07), 'Rope': (0.45, 0.36, 0.22), 'Inside': (0.16, 0.14, 0.10), 'Wood': (0.12, 0.09, 0.06), 'Canvas': (0.35, 0.30, 0.20), 'Chassis': (0.03, 0.03, 0.03), 'Wool': (0.1, 0.1, 0.1),
        'Rubber': (0.03, 0.03, 0.03), 'Black': (0.015, 0.015, 0.015), 'Lens': (0.7, 0.7, 0.6), 'Red': (0.35, 0.02, 0.02), 'Leather': (0.2, 0.1, 0.05), 'Can': (0.1, 0.1, 0.08),
        'Seat': (0.06, 0.055, 0.05), 'Plate': (0.6, 0.6, 0.55), 'Steel': (0.2, 0.2, 0.2), 'Dial': (0.02, 0.02, 0.02)}


def text(level):
    """The whole car at a level as Sculta's text."""
    L = cs._STATE['L'] = level
    cs._STATE['corner'] = (4, 2, 1, 0)[L]
    out = ['# Written by tools/sdkfz251_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
           'def side(p,y0,y1) = extrude2d(p,-y1,-y0) | rot(90,0,0)', 'def yz(p,x0,x1) = extrude2d(p,x0,x1) | rot(90,0,90)']

    def part(name, mat, *e, last=3, first=0):
        """A part of all the expressions e, for the levels first to last."""
        if not first <= L <= last:
            return
        e = [x for x in e if x]
        q = '(%s)' % e[0] if len(e) == 1 else '[' + ','.join(e) + ']'
        out.append('%s = %s%s | mat("%s",color=%s,roughness=0.7)' % (name, q, '' if name in PLAIN else ' | unwrap()', mat, MATS[mat]))

    from sdkfz251_parts import PLAIN, parts
    parts(sys.modules[__name__], L, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['sdkfz251_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'SdKfz251_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
