"""The shape of the light armoured car Sd.Kfz. 222, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/sdkfz222_source.py LEVEL DIR [europe|africa|grey]        writes DIR/SdKfz222_LEVEL.sculta

LEVEL is 0 (near) to 3 (far); the three cars carry different things. tools/build_sdkfz222.py calls text(LEVEL, KIND) and does the rest.
The parts are in sdkfz222_parts.py (hull, turret, guns) and sdkfz222_outside.py (wings, lamps, stowage, wheels); sdkfz222_kit.py has the small fittings.

An armoured car is flat plates, so it is written down as its PLANES: each corner is where three of them meet, and a plate is the polygon
between its corners, cut out of sheet as in the works (class Plate). The planes were measured from photographs of cars that still exist:
their cameras and the corners were solved together, with the wheels (wheelbase 2.82 m, track 1.65 m) as the scale. The angles that came out
are those of the American report of 1943 (Tactical and Technical Trends 38): nose 35 degrees from vertical, glacis 72, tail 34.

Millimetres; here X is to the car's right, Y up, Z ahead, as in the game. The helpers are those of citroen_source.py.
A part is named <frame>__<part>; the frames are made in build_sdkfz222.py.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402

f, pt, pts, rod = c.f, c.pt, c.pts, c.rod
a_ = np.array

def turned(P, at, to=(0, 0, 1), n=16, exactly=0):
    return c.turned(P, at, to, n, exactly)


def hull_of(P):
    """The convex solid round some points."""
    from panzer4g_source import hull_of as solid        # (here, because the tanks take their Plate from this file)
    return solid(P)


# ---- the planes: n . (X, Y, Z) = d, for the right hand side ---------------------------------------------------
DECK, CREASE, FLOOR, TAIL = 1655.0, 1450.0, 500.0, 770.0
WHEELS = 825.0, 450.0, 1410.0                           # the middle of a wheel: across, its radius, along
TURRET = -230.0                                         # the turret's and the gun's axis, along
RING = [(460, 520), (700, 260), (720, -280), (620, -720), (300, -980)]           # its foot: corners (X, Z)
FOOT, RIM = 1672.0, 1915.0                              # the turret's lower and upper edge
OPENING = 640.0                                         # the round hole in the deck: under the turret (713 to its nearest side) whichever way it points
LEAN = np.tan(np.radians(35))


def through(*P):
    """The plane that fits the points best."""
    P = a_(P, float)
    m = P.mean(0)
    n = np.linalg.svd(P - m)[2][2]
    return n, float(n @ m)


def slope(y0, z0, degrees):
    """A plane across the car through y0, z0 that leans so far from the vertical; its foot is ahead."""
    t = np.radians(degrees)
    n = a_((0, np.sin(t), np.cos(t)))
    return n, float(n @ (0, y0, z0))


def level(y):
    return a_((0.0, 1, 0)), y


def meet(*planes):
    return np.linalg.solve(a_([p[0] for p in planes]), a_([p[1] for p in planes]))


DRIVER = slope(DECK, 815, 35)
GLACIS = slope(1385, 1004, 72)
NOSE = slope(1190, 1604, 35)
CHIN = slope(700, 1947, 137)
SIDE = through((775, DECK, 0), (900, CREASE, 0), (900, CREASE, -300))
LOW = through((900, CREASE, 0), (900, CREASE, -300), (480, FLOOR, 0))
FORE = through((400, 1655, 815), (468, 1385, 1004), (275, 1190, 1604), (890, 1450, 310), (772, 1655, 260))
HIND = through((900, 1450, -640), (265, 1390, -2080), (470, 770, -2520), (775, 1655, -740))
ENGINE = slope(DECK, -1120, -74.6)
BACK = through((0, 1390, -2080), (100, 1390, -2080), (0, TAIL, -2520))
UNDER = through((0, TAIL, -2520), (100, TAIL, -2520), (0, FLOOR, -2230))
_N = meet(FORE, NOSE, level(1110))
_K1, _K2 = meet(FORE, SIDE, level(CREASE)), meet(HIND, SIDE, level(CREASE))
_T1 = meet(HIND, BACK, level(TAIL))
LOWFORE = through(_K1, _N, (480, FLOOR, _K1[2]))
LOWHIND = through(_K2, _T1, (385, FLOOR, -2230))
CHEEK = through(_N, (413, 700, 1947), (262, 600, 1000))          # the nose's side; it narrows to the rear, behind the wheel
SIDES = (SIDE, LOW, FORE, HIND, LOWFORE, LOWHIND)

CORNERS = dict(
    D1=meet(FORE, SIDE, level(DECK)), D2=meet(HIND, SIDE, level(DECK)), D3=meet(HIND, ENGINE, level(DECK)),
    P1=meet(FORE, DRIVER, level(DECK)), P2=meet(FORE, DRIVER, GLACIS), P3=meet(FORE, GLACIS, NOSE), P4=meet(CHEEK, NOSE, level(700)),
    P5=meet(CHEEK, CHIN, level(520)), N=_N, K1=_K1, K2=_K2, E1=meet(HIND, ENGINE, BACK), T1=_T1, V=meet(LOWHIND, UNDER, level(FLOOR)),
    L1=meet(LOWFORE, LOW, level(FLOOR)), L2=meet(LOWHIND, LOW, level(FLOOR)), B=meet(LOWFORE, CHEEK, level(FLOOR)))


def corner(name, s=1):
    return CORNERS[name] * (s, 1, 1)


def half(y, z):
    """Half the hull's width at a height and a place along it."""
    return min((d - n[1] * y - n[2] * z) / n[0] for n, d in SIDES)


_S = lambda p: a_((p[2], -p[0], p[1]), float)            # noqa: E731  (ours to Sculta's axes)
_G = lambda p: a_((-p[1], p[2], p[0]), float)            # noqa: E731


class Plate:
    """A flat plate with axes of its own: u along it, v up it, w out of it. `out`: a point on its outer side."""

    def __init__(self, P, out):
        P = [a_(p, float) for p in P]
        self.P = P
        S = [_S(p) for p in P]
        n = sum(np.cross(S[i] - S[0], S[i + 1] - S[0]) for i in range(1, len(S) - 1))
        n /= np.linalg.norm(n)
        if n @ (_S(out) - S[0]) < 0:
            n = -n
        up = a_((0.0, 0, 1)) if abs(n[2]) < 0.985 else a_((1.0, 0, 0))
        v = up - n * (up @ n)
        v /= np.linalg.norm(v)
        self.R = np.stack((np.cross(v, n), v, n), 1)
        self.o = S[0]

    def uv(self, p):
        return ((_S(p) - self.o) @ self.R)[:2]

    def at(self, u, v, w=0.0):
        return _G(self.o + self.R @ a_((u, v, w), float))

    def on(self, **known):
        """The place on the plate where two of x, y, z are known."""
        n, d = _G(self.R[:, 2]), float(_G(self.R[:, 2]) @ _G(self.o))
        p = a_([known.get(k, 0.0) for k in 'xyz'], float)
        k = next(i for i, q in enumerate('xyz') if q not in known)
        p[k] = (d - n @ p) / n[k]
        return p

    def solid(self, poly, w0, w1, holes=(), more=''):
        """The outline `poly` (u, v), from w0 to w1 over the plate."""
        def ring(q):
            q = [tuple(x) for x in q]
            area = sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))
            return '[' + ','.join('(%s,%s)' % (f(x), f(y)) for x, y in (q if area > 0 else q[::-1])) + ']'
        R = self.R
        b = np.degrees(np.arcsin(np.clip(-R[2, 0], -1, 1)))
        a, z = np.degrees(np.arctan2(R[2, 1], R[2, 2])), np.degrees(np.arctan2(R[1, 0], R[0, 0]))
        h = ',holes=[%s]' % ','.join(ring(q) for q in holes) if len(holes) else ''
        return 'extrude2d(%s,%s,%s%s)%s | rot(%.4f,0,0) | rot(0,%.4f,0) | rot(0,0,%.4f) | move(%s,%s,%s)' % (
            ring(poly), f(w0), f(w1), h, more, a, b, z, *(f(x) for x in self.o))

    def whole(self, t=9.0, holes=()):
        return self.solid([self.uv(p) for p in self.P], -t, 0, holes)


def rect(plate, middle, wide, tall, r=0, n=2):
    u, v = plate.uv(middle)
    P = [(u - wide / 2, v - tall / 2), (u + wide / 2, v - tall / 2), (u + wide / 2, v + tall / 2), (u - wide / 2, v + tall / 2)]
    return c.rounded(P, r, n) if r else a_(P)


def turret():
    """{name: Plate} of the turret, right (R) and left (L), with its front and rear; and the corners of its rim."""
    foot = [a_((x, FOOT, z)) for x, z in RING]
    mirror = lambda p: p * (-1, 1, 1)                    # noqa: E731
    ring = foot + [mirror(p) for p in foot[::-1]]
    P = []
    for i, p in enumerate(ring):
        q = ring[(i + 1) % len(ring)]
        e = (q - p) / np.linalg.norm(q - p)
        n = a_((-e[2], 0, e[0]))
        n = n if n @ ((p + q) / 2 - (0, FOOT, TURRET)) > 0 else -n
        n = n + a_((0, LEAN, 0))
        P.append((n, float(n @ p)))
    top = [meet(P[i - 1], P[i], level(RIM)) for i in range(len(ring))]
    out = {}
    for i, name in enumerate(('R1', 'R2', 'R3', 'R4', 'rear', 'L4', 'L3', 'L2', 'L1', 'front')):
        k = (i + 1) % len(ring)
        out[name] = Plate([ring[i], ring[k], top[k], top[i]], ring[i] + P[i][0] * 500)
    return out, ring, top


MATS = {**c.MATS, 'Paint': (0.16, 0.17, 0.17), 'Inside': (0.3, 0.3, 0.26), 'Steel': (0.12, 0.12, 0.13), 'Canvas': (0.3, 0.27, 0.18), 'Wood': (0.3, 0.2, 0.1),
        'Leather': (0.08, 0.06, 0.05), 'Dark': (0.01, 0.01, 0.01), 'Can': (0.2, 0.2, 0.15), 'Mount': (0.13, 0.14, 0.15), 'White': (0.7, 0.7, 0.66),
        'Rust': (0.3, 0.17, 0.1), 'Rope': (0.3, 0.25, 0.16), 'Brass': (0.45, 0.33, 0.12), 'Blanket': (0.2, 0.18, 0.17), 'Lamp': (0.3, 0.02, 0.02)}


def text(lv, kind='europe'):
    """The whole car at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (4, 2, 1, 1)[L]
    out = ['# Written by tools/sdkfz222_source.py, level %d%s' % (L, ', ' + kind), 'units("mm")', 'smooth(40)',
           'def side(p,y0,y1) = extrude2d(p,-y1,-y0) | rot(90,0,0)', 'def yz(p,x0,x1) = extrude2d(p,x0,x1) | rot(90,0,90)']

    def flat(e):
        return [y for x in e if x is not None for y in (flat(x) if isinstance(x, (list, tuple)) else [x])]

    def part(name, mat, *e, last=3, first=0):
        """A part of all the expressions e, for the levels first to last."""
        if not first <= L <= last:
            return
        for i, x in enumerate(flat(e)):                 # (each solid by itself: plates that touch along an edge are not to be joined)
            out.append('%s_%d = (%s) | unwrap() | mat("%s",color=%s,roughness=0.7)' % (name, i, x, mat, MATS[mat]))

    from sdkfz222_parts import parts
    parts(sys.modules[__name__], c, L, part, kind)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['sdkfz222_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'SdKfz222_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1]), *sys.argv[3:]))
