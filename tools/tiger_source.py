"""The shape of the Panzerkampfwagen VI Tiger, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/tiger_source.py LEVEL DIR [early|winter]        writes DIR/Tiger_LEVEL.sculta

LEVEL is 0 (near) to 3 (far); `early` is the tank of Tunisia, `winter` that of late 1943 with spare links across its nose, without a word more it has none. tools/build_tiger_e.py calls
text(LEVEL, KIND) and does the rest.

Millimetres; here X is to the tank's right, Y up, Z ahead, as in the game. The helpers are those of citroen_source.py.
A part is named <frame of the game>__<part>. The wheels are written about their axles, X from the tank's middle.

What it is measured from: the School of Tank Technology's drawings of Tiger 131 (1943-44), the hull's and suspension's measures of tiger1.info, photographs of the
tanks in Bovington, Saumur and Kubinka. Heights and widths are the real ones. Along, the game's running gear is 7 % longer than the real one (its wheels stand 569 mm
apart with 7 on a side, not 515 mm with 8) and must stay where it is, so the hull is that much longer too.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402
from sdkfz222_source import Plate, rect  # noqa: E402

f, pt, pts, box, rod = c.f, c.pt, c.pts, c.box, c.rod


def turned(P, *a):
    """citroen_source's; an outline that stays off the axis is a ring, and Sculta wants that one closed."""
    return c.turned(P if P[0][0] == 0 or P[-1][0] == 0 else list(P) + [P[0]], *a)


a_ = np.array
BOTH = ((1, 'R'), (-1, 'L'))
tan = lambda d: float(np.tan(np.radians(d)))             # noqa: E731

# ---- the hull -------------------------------------------------------------------------------------------------
ROOF, FLOOR, SPONSON = 1800.0, 460.0, 1340.0
WIDE, TUB = 1570.0, 965.0                                # half the width above and below the tracks
FOOT = (1700.0, 1421.0)                                  # Z, Y where the driver's plate meets the glacis
TIP = (2482.0, 1283.0)                                   # the nose's upper edge
CHIN = (2193.0, 664.0)
BELLY = (1793.0, FLOOR)
TAIL = (-3552.0, 669.0)                                  # the rear plate's lower corner
HEEL = (-3303.0, FLOOR)
front_z = lambda y: FOOT[0] - (y - FOOT[1]) * tan(9)     # noqa: E731  (the driver's plate, 9 degrees)
rear_z = lambda y: TAIL[0] - (y - TAIL[1]) * tan(9)      # noqa: E731
glacis_y = lambda z: FOOT[1] - (z - FOOT[0]) * tan(10)   # noqa: E731
# ---- the turret ------------------------------------------------------------------------------------------------
AXIS = -756.0                                            # it turns here (500 mm ahead of the game's old one: see build_tiger_e.py)
R = 1062.0
LOW, TOP = 1882.0, 2565.0
GUN = (0.0, 2163.0, 526.0)                               # the trunnions
CHEEK = 800.0, 1389.0                                    # the walls' front ends: across, ahead of the axis
MG = (641.0, 1557.0, 1622.0)
# ---- the running gear: X from the middle -------------------------------------------------------------------------
WHEEL, SPROCKET, IDLER = 446.0, 444.0, 300.0
TRACK = 1061.0, 1786.0
EIGHTH = (490.0, -3021.0)                                # Y, Z of the eighth road wheel, which the game's rig does not have: it stands still, half hidden by the idler
LAST = 8                                                 # the idler's number
# How far the wheels hang below their places in the model once the tank stands on its springs. The first and the last hang at the end of their travel, 5 cm in every
# mission; the road wheels between 3 and 17 cm, as each mission has its own springs: this is the middle. The track is modelled round the wheels as they hang.
DROP = {0: 0.050, 1: 0.120, 2: 0.120, 3: 0.115, 4: 0.110, 5: 0.105, 6: 0.100, 7: 0.095, 8: 0.050}
DROP_ABOVE = 0.070                                       # the same for the upper run, which must not lie in the air where the springs are soft


def solid(P, a, b, how, holes=()):
    """An outline (always the same way round) as an extrusion. how: 'side' (Z, Y) from X a to b; 'end' (X, Y) from Z a to b; 'flat' (X, Z) from Y a to b."""
    turn = {'side': lambda p: (p[0], p[1]), 'end': lambda p: (-p[0], p[1]), 'flat': lambda p: (p[1], -p[0])}[how]

    def ring(P):
        q = [turn(p) for p in P]
        area = sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))
        return '[' + ','.join('(%s,%s)' % (f(x), f(y)) for x, y in (q if area > 0 else q[::-1])) + ']'
    h = ',holes=[%s]' % ','.join(ring(q) for q in holes) if len(holes) else ''
    return 'extrude2d(%s,%s,%s%s)%s' % (ring(P), f(a), f(b), h, {'side': ' | rot(90,0,0)', 'end': ' | rot(90,0,90)', 'flat': ''}[how])


def circle(x, z, r, n, start=0.0):
    return [(x + r * np.sin(t), z + r * np.cos(t)) for t in start + np.arange(n) * 2 * np.pi / n]


def plan(r=R, grow=0.0, n=20):
    """The turret's walls from above: an arc and two straight sides (X, Z from the axis); front right first, then round the rear."""
    x, z = CHEEK[0] + grow, CHEEK[1]
    r += grow
    d = np.hypot(x, z)
    t = np.arctan2(x, z) + np.arccos(r / d)              # where the straight side touches the circle, from ahead
    turn = np.linspace(t, 2 * np.pi - t, n + 1)
    return [(x, z)] + [(r * np.sin(q), r * np.cos(q)) for q in turn] + [(-x, z)]


def wall(degrees):
    """The place on the turret's round wall at so many degrees from ahead (right positive): x, z, and the way out."""
    t = np.radians(degrees)
    return R * np.sin(t), AXIS + R * np.cos(t), a_((np.sin(t), 0.0, np.cos(t)))


_x = CHEEK[0], CHEEK[1]
_t = np.arctan2(*_x) + np.arccos(R / np.hypot(*_x))
SIDEWAY = a_((np.sin(_t), 0.0, np.cos(_t)))              # out of the turret's straight side


def side_wall(ahead):
    """The place on the straight side so far ahead of the axis (right hand)."""
    return a_(((R - ahead * SIDEWAY[2]) / SIDEWAY[0], 0.0, AXIS + ahead))


def flat(o, n):
    """The upright Plate through the place o that looks along n: u to the right as one stands before it, v up, both from o."""
    o, n = a_(o, float), a_(n, float)
    return Plate([o, o + 100 * np.cross((0, 1, 0), n), o + (0, 100, 0)], o + 1000 * n)


_across = lambda *P: Plate([(-900, *P[0]), (900, *P[0]), (0, *P[1])], P[2])      # noqa: E731  (Y, Z of its lower and its upper edge, a point outside)
GLACIS = _across((TIP[1], TIP[0]), (FOOT[1], FOOT[0]), (0, 4000, 3000))
FRONT = _across((1421.0, front_z(1421.0)), (1855.0, front_z(1855.0)), (0, 1600, 5000))
NOSE = _across((CHIN[1], CHIN[0]), (TIP[1], TIP[0]), (0, 900, 5000))
REAR = _across((669.0, rear_z(669.0)), (1825.0, rear_z(1825.0)), (0, 1200, -7000))

MATS = {**c.MATS, 'Paint': (0.45, 0.36, 0.2), 'Wheel': (0.45, 0.36, 0.2), 'Steel': (0.12, 0.12, 0.13), 'Canvas': (0.3, 0.27, 0.18), 'Wood': (0.3, 0.2, 0.1),
        'Dark': (0.01, 0.01, 0.01), 'Track': (0.12, 0.09, 0.07), 'Muffler': (0.3, 0.17, 0.1), 'Lens': (0.6, 0.6, 0.55), 'Rubber': (0.03, 0.03, 0.03)}


# their surfaces are cut open at every bend: a piece over several of them would be stretched
PLATES = ('upper', 'sides', 'tub', 'frontplate', 'rearplate', 'cheeks', 'guards', 'skirt', 'flap', 'walls', 'bin', 'binlids', 'gridframes', 'vanes', 'block', 'plate', 'enginehatch', 'box')
WHEELS = ('WHO', 'WHI', 'SPR', 'IDL')


def text(lv, kind=''):
    """The whole tank at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/tiger_source.py, level %d%s' % (L, ', ' + kind if kind else ''), 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        piece = name.split('__')[1]
        for x in e:                                      # (each solid by itself: plates that touch along an edge are not to be joined)
            i = count[name] = count.get(name, -1) + 1
            out.append('%s_%d = (%s) | unwrap(angle=%d) | mat("%s",color=%s,roughness=0.7)' % (name, i, x, 40 if piece in PLATES else 61, mat, MATS[mat]))

    import tiger_parts as p                              # (it needs the later tanks' helpers, and those need this file)
    me = sys.modules[__name__]
    me.hull_of = p.hull_of
    for how in (p.hull, p.front, p.deck, p.rear, p.turret, p.gear):
        how(me, L, part, kind)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['tiger_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'Tiger_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1]), *sys.argv[3:]))
