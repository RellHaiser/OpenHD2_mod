"""The shape of the Medium Tank M4A1 (75 mm gun, 1943), for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/sherman_source.py LEVEL DIR [africa|winter]        writes DIR/Sherman_LEVEL.sculta

LEVEL is 0 (near) to 3 (far); without a word more it is the tank of Europe: the three differ only in what they carry. tools/build_sherman.py calls text(LEVEL, KIND) and does the rest.

Millimetres; X is to the tank's right, Y up, Z ahead, as in the game. Heights here are ABOVE THE GROUND, and Z counts from the middle of the road wheels: `part` puts everything DOWN mm lower, where the
game's tank stands. Only the wheels are written about their axles, X from the tank's middle. The helpers are those of panzer3_source.py. A part is named <frame of the game>__<part>.

What it is measured from: photographs of M4A1s in a museum in California, in Bayeux and at meetings in France, with the focal lengths their cameras wrote into them. The places of the cameras and of what one
can recognise on the tanks were solved together, with the road wheels, the width (2.62 m) and the height (2.74 m) of the books as the scale.

Hull and turret are castings: no edges, no flat plates. Each is a few half-spaces rounded into one another (`within`, `joined`), and `cast` lays a net of vertices over that, closer where it bends.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402
from panzer3_source import BOTH, MATS, Plate, a_, box, circle, f, pt, rect, rod, solid, tan, turned      # noqa: E402,F401
from panzer4g_source import hull_of     # noqa: E402,F401

MATS = dict(MATS, Rope=(0.3, 0.25, 0.15), Red=(0.35, 0.02, 0.02))
DOWN, GROUND = 50.0, 70.0                                # the game's belt is 10 cm thick, the real one half of that: the wheels go up by 2 to 3 cm against the hull
# ---- the running gear: X from the middle; heights of the axles above the ground --------------------------------------
WHEEL, SPROCKET, IDLER, ROLLER = 254.0, 345.0, 279.0, 64.0
MIDDLE = 1054.0
TRACK = MIDDLE - 210.0, MIDDLE + 210.0
BOGIES, SPREAD = (1448.0, 0.0, -1448.0), 419.0
ROADS = tuple(b + e * SPREAD for b in BOGIES for e in (1, -1))
AXLE = 100.0 + WHEEL                                     # over the ground the game's tank stands on (the belt is 100 mm thick)
HUB = AXLE - GROUND + DOWN                               # the same, over this file's
DRIVE, IDLE = (2344.0, 697.0), (-2585.0, 706.0)          # Z, Y of the sprocket and of the idler
ROLLERS = tuple(b - 452.0 for b in BOGIES), 884.0        # the return rollers: Z, Y
# How far the wheels hang below their places in the model on their springs, by the driving values of the game's missions
DROP = {i: 0.050 if i in (0, 7) else 0.119 for i in range(8)}
LAST = 7                                                 # the idler's number


def place(i):
    """Z, Y (mm) where axle i is in the MODEL, from the game's zero."""
    if i in (0, LAST):
        z, y = DRIVE if i == 0 else IDLE
        return z, y - DOWN + 1000 * DROP[i]
    return ROADS[i - 1], AXLE - GROUND + 1000 * DROP[i]


# ---- the hull ------------------------------------------------------------------------------------------------------
WIDE, TUB, FLOOR, SPONSON = 1310.0, 782.0, 432.0, 1130.0
FLANGE = (2140.0, 1245.0)                                # Z, Y: where the glacis ends on the three-piece nose
ROOF = 1838.0
REAR, STERN = -2975.0, -2520.0                           # the cast hull's end, the lower rear plate
NOSE = ((2140.0, 1240.0), (2190.0, 1236.0), (2340.0, 1128.0), (2480.0, 990.0), (2580.0, 845.0), (2622.0, 705.0), (2596.0, 566.0), (2490.0, 455.0), (2340.0, 410.0), (2140.0, 428.0))      # Z, Y
MG = (505.0, 1405.0, 1905.0)
DRIVER = -506.0
# ---- the turret ----------------------------------------------------------------------------------------------------
AXIS = -30.0
RING = 1884.0                                            # its lower edge
GUN = (0.0, 2200.0, 672.0)                               # the trunnions
LONG = 2600.0                                            # the muzzle
SCOPE = (300.0, 2262.0)                                  # the gunner's telescope in the shield: X, Y
CREST = 2676.0
HATCH = (425.0, -290.0, 2736.0)                          # the commander's: X, Z, its ring's upper face
SHIELD = 334.0, 462.0                                    # the gun shield's radius about the trunnions, half its width


# ---- castings: functions of the place that are below zero inside; about mm near the surface --------------------------
def within(*planes):
    """Inside all of them: (distance, r) each, r how far before the edge the rounding begins."""
    u = [np.maximum(1 + d / r, 0) for d, r in planes]
    s = np.sqrt(sum(v * v for v in u))
    g = np.sqrt(sum((v / r) ** 2 for v, (_, r) in zip(u, planes)))
    return np.where(s > 0.05, (s - 1) * s / np.maximum(g, 1e-9), -max(r for _, r in planes))


def joined(a, b, k):
    """Either of them, with a fillet of about k mm between."""
    t = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - t) + a * t - k * t * (1 - t)


def lower(a, b, k):
    return -joined(-a, -b, k)


def roof_y(z):
    """The hull's upper face along the middle: level, then sloping down over the engine."""
    return joined(ROOF + 0 * z, 1808 + (z + 900) * 0.1345, 60)


def hull_at(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    body = within((x - WIDE + 0.05 * np.maximum(y - 1420, 0), 330), (y - roof_y(z), 300), (0.561 * (z - FLANGE[0]) + 0.828 * (y - FLANGE[1]), 170),
                  (0.788 * (x - 1310) + 0.300 * (y - 1200) + 0.538 * (z - 1370), 260), (-(z - REAR) + 0.03 * (y - 1235) + 14 * (x / 1300) ** 2, 120), (z - 2146 + 10 * (x / 760) ** 2, 12))
    hood = within((np.abs(x - 495) - 372, 170), (y - 1862, 90), (0.74 * (z - 1318) + 0.673 * (y - 1742), 130), (-z, 200))
    ring = within((np.hypot(x, z - AXIS) - 1015, 70), (y - 1866, 50))
    return joined(joined(body, hood, 110), ring, 120)


def bustle(z):
    """Half the turret's width behind its ring."""
    return np.interp(-z, (-300, 60, 420, 1300), (900, 933, 905, 655))


def crest(z):
    return np.interp(-z, (-700, 420, 760, 1000, 1300), (CREST, CREST, 2626, 2588, 2566))


def turret_at(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    top = (y - crest(z), 210)
    lean = 0.030 * np.maximum(y - 2300, 0)
    drum = within((np.hypot(x, z - AXIS) - 934 + lean, 210), top, (0.900 * (z - 888) + 0.436 * (y - RING), 60), (0.800 * (z - 640) + 0.600 * (y - 2375), 150))
    back = within((x - bustle(z) + lean, 200), top, (-(z + 1264) + 12 * (x / 650) ** 2, 190), (z, 300))
    collar = within((np.hypot(p[..., 0] - HATCH[0], z - HATCH[1]) - 412, 60), (y - 2710, 26), (2300 - y, 200))
    return joined(joined(drum, back, 90), collar, 90)


def cast(at, core, stations, n, bottom, seat, reach=2200.0):
    """The net over a casting: rays from the line `core` (z from, to; height), in planes across it and as fans at both ends; `stations` [(z, degrees from across: + ahead)] of the right hand side, from the
    rear to the front; n steps from the lower edge to the middle; `bottom(x, z)` the lower edge's height; `seat`: heights of the floor. Returns Sculta's facets."""
    t = np.radians(np.linspace(-14, 90, 260))
    far = np.linspace(0, reach, 130)
    nets = []
    for side in (1, -1):
        net = []
        for z, way in stations:
            q = np.radians(way)
            d = np.stack((np.cos(t) * np.cos(q) * side, np.sin(t), np.cos(t) * np.sin(q)), 1)
            o = a_((0.0, core[2], z))
            v = at(o + d[:, None] * far[None, :, None])
            i = len(far) - 2 - np.argmax((v < 0)[:, -2::-1], axis=1)          # the last one inside
            a, b = far[i], far[i + 1]
            for _ in range(14):
                m = (a + b) / 2
                inside = at(o + d * m[:, None]) < 0
                a, b = np.where(inside, m, a), np.where(inside, b, m)
            P = o + d * a[:, None]
            low = bottom(np.abs(P[:, 0]), P[:, 2])
            k = int(np.flatnonzero(P[:, 1] < low).max(initial=0))             # from the lower edge on
            e = np.clip((low[k] - P[k, 1]) / max(P[k + 1, 1] - P[k, 1], 1e-6), 0, 1)
            P = np.concatenate(([P[k] + (P[k + 1] - P[k]) * e], P[k + 1:]))
            P[0, 1] = low[k]
            P[-1, 0] = 0.0
            s = np.diff(P, axis=0)
            l = np.linalg.norm(s, axis=1)
            u = s / np.maximum(l, 1e-6)[:, None]
            turn = np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1))
            w = np.r_[0, np.cumsum(l / 900 + np.r_[turn, 0] * 0.9)]
            net.append(a_([[np.interp(v_, w, P[:, j]) for j in range(3)] for v_ in np.linspace(0, w[-1], n + 1)]))
        nets.append(net)
    pts_, where = [], {}

    def number(p):
        key = tuple(np.round(p, 1) + 0.0)
        if key not in where:
            where[key] = len(pts_)
            pts_.append(key)
        return where[key]
    faces = []

    def quad(*q):
        q = [number(p) for p in q]
        for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
            if len(set(tri)) == 3:
                faces.append(tri)
    R, L = nets
    for i in range(len(stations) - 1):
        for j in range(n):
            quad(R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j])
            quad(L[i + 1][j], L[i + 1][j + 1], L[i][j + 1], L[i][j])
        quad(R[i][0], R[i + 1][0], L[i + 1][0], L[i][0])
    # (a face's front is where its corners run counterclockwise: checked by the volume, not by thinking)
    V, T = a_(pts_), a_(faces)
    if np.einsum('ij,ij->i', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])).sum() < 0:
        T = T[:, ::-1]
    return 'facets([%s],[%s])' % (','.join(pt(v) for v in V), ','.join('[%d,%d,%d]' % tuple(q) for q in T))


def hull_net(L):
    n = (22, 14, 8, 5)[L]
    z = (np.r_[np.linspace(-2350, -1100, 9), np.linspace(-1000, 500, 13), np.linspace(580, 1150, 9)], np.r_[np.linspace(-2350, -1100, 5), np.linspace(-900, 500, 7), np.linspace(660, 1150, 5)],
         a_((-2350, -1500, -900, 0, 500, 850, 1150)), a_((-2350, -900, 300, 1150)))[L]
    front = (24, 14, 8, 5)[L]
    back = (16, 9, 6, 4)[L]
    st = [(-2350.0, -a) for a in np.linspace(90, 0, back + 1)[:-1]] + [(v, 0.0) for v in z] + [(1150.0, a) for a in np.linspace(0, 90, front + 1)[1:]]
    low = lambda x, z: np.interp(-z, (2850, 2960), (SPONSON, 1186.0))       # noqa: E731
    return cast(hull_at, (-2350, 1150, SPONSON), st, n, low, None)


def turret_net(L):
    n = (20, 13, 8, 5)[L]
    turn = (17, 11, 7, 4)[L]
    st = [(-850.0, -a) for a in np.linspace(90, 0, (14, 9, 5, 4)[L] + 1)[:-1]]
    st += [(v, 0.0) for v in ((-850, -800, -740, -640, -520, -400, -280, -160, -60, 40, 140), (-850, -790, -700, -540, -360, -180, 0, 140), (-850, -750, -450, 140), (-850, 140))[L]]
    st += [(140.0, a) for a in np.linspace(0, 90, turn + 1)[1:]]
    low = lambda x, z: np.interp(-z, (965, 1010), (RING, 1972.0))           # noqa: E731
    return cast(turret_at, (-850, 140, 1960.0), st, n, low, None, 1500.0)


def hit(at, p, way, far=1500.0):
    """Where a line from p along `way` first meets the casting, and which way that looks."""
    p, way = a_(p, float), a_(way, float) / np.linalg.norm(way)
    s = np.linspace(0, far, 1501)
    v = at(p + s[:, None] * way)
    i = int(np.argmax(v < 0))
    assert i > 0, p
    a, b = s[i - 1], s[i]
    for _ in range(20):
        m = (a + b) / 2
        a, b = (a, m) if at(p + m * way) < 0 else (m, b)
    q = p + a * way
    n = a_([at(q + e) - at(q - e) for e in np.eye(3) * 4.0])
    return q, n / np.linalg.norm(n)


def deck(x, z):
    """The hull's upper face at x, z: the place, the way it looks."""
    return hit(hull_at, (x, 2100.0, z), (0, -1, 0))


def flank(y, z, k=1):
    """Its side, k 1 right, -1 left."""
    return hit(hull_at, (k * 1700.0, y, z), (-k, 0, 0))


def glacis(x, y):
    """Its front."""
    return hit(hull_at, (x, y, 2700.0), (0, 0, -1), 2000.0)


def stern(x, y):
    return hit(hull_at, (x, y, -3400.0), (0, 0, 1))


def crown(x, z):
    """The turret's roof."""
    return hit(turret_at, (x, 3000.0, z), (0, -1, 0))


def cheek(y, degrees, k=1):
    """The turret's wall at a height, `degrees` from across, + ahead."""
    q = np.radians(degrees)
    d = a_((k * np.cos(q), 0, np.sin(q)))
    return hit(turret_at, a_((0, y, AXIS)) + d * 1450, -d)


class Seat:
    """Axes of its own on a casting: u across (or what `u` says), v up it, w out of it."""

    def __init__(self, at, u=(1, 0, 0)):
        self.o, self.n = at
        v = np.cross(self.n, a_(u, float))
        self.v = v / np.linalg.norm(v)
        self.u = np.cross(self.v, self.n)
        if self.u @ a_(u, float) < 0:
            self.u, self.v = -self.u, -self.v

    def at(self, u=0.0, v=0.0, w=0.0):
        return self.o + self.u * u + self.v * v + self.n * w

    def block(self, P, w0, w1, less=0.0):
        """The outline P (u, v) from w0 to w1; `less`: how much its upper face is smaller."""
        P = a_(P, float)
        mid = P.mean(0)
        r = np.linalg.norm(P - mid, axis=1).max()
        return hull_of([self.at(*q, w0) for q in P] + [self.at(*(mid + (q - mid) * (1 - less / r)), w1) for q in P])


# their surfaces are cut open at every bend: a piece over several of them would be stretched
PLATES = ('tub', 'nose', 'strip', 'fender', 'flaps', 'guards', 'applique', 'doors', 'cover', 'grille', 'rings', 'brackets', 'shield', 'collar', 'sideflaps', 'deckdoors', 'crates', 'cans', 'housings')
WHEELS = ('ROA', 'SPR', 'IDL')
CASTS = {}


def text(lv, kind=''):
    """The whole tank at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/sherman_source.py, level %d%s' % (L, ', ' + kind if kind else ''), 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        frame, piece = name.split('__')
        for x in e:                                      # (each solid by itself: plates that touch along an edge are not to be joined)
            i = count[name] = count.get(name, -1) + 1
            x = '(%s)' % x if frame in WHEELS else '((%s) | move(0,0,%s))' % (x, f(-DOWN))
            out.append('%s_%d = %s | unwrap(angle=%d) | mat("%s",color=%s,roughness=0.7)' % (name, i, x, 40 if piece in PLATES else 61, mat, MATS[mat]))

    from sherman_parts import deckwork, front, gear, hull, rear, stowage, suspension, turret
    for how in (hull, suspension, front, deckwork, rear, stowage, turret, gear):
        how(sys.modules[__name__], L, part, kind)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['sherman_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'Sherman_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1]), (sys.argv[3:] or [''])[0]))
