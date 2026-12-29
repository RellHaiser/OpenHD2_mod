"""The shape of the Panzerkampfwagen III Ausf. E, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/panzer3_source.py LEVEL DIR [desert|winter]        writes DIR/Panzer3_LEVEL.sculta

LEVEL is 0 (near) to 3 (far); without a word more it is the grey tank of Europe. tools/build_panzer3.py calls text(LEVEL, KIND) and does the rest.

Millimetres; here X is to the tank's right, Y up, Z ahead, as in the game. The helpers are those of citroen_source.py and tiger_source.py.
A part is named <frame of the game>__<part>. The wheels are written about their axles, X from the tank's middle.

What it is measured from: the published sizes (5.38 x 2.91 x 2.44 m, tracks of 36 cm, wheels of 52 cm), photographs of the Ausf. F in Fort Moore and Saumur, which has the same
body, and photographs of 1939 to 1941 for what the Ausf. E had: the 3.7 cm gun behind a drum with three windows, two machine guns beside it, the early cupola, sprockets with
eight round holes, no air scoops for the brakes. The game's tank stands 96 mm lower than its zero (it hangs on its springs): a height above the ground is Y + 96.
"""
import itertools
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402
from sdkfz222_source import Plate, rect  # noqa: E402,F401
from tiger_source import MATS, circle, solid, tan, turned  # noqa: E402,F401

f, pt, pts, box, rod = c.f, c.pt, c.pts, c.box, c.rod
a_ = np.array
BOTH = ((1, 'R'), (-1, 'L'))

# ---- the hull -------------------------------------------------------------------------------------------------
DECK, FLOOR = 1437.0, 289.0
TUB, UPPER = 930.0, 940.0                                # half the width of the hull and of what is on it
FOOT = (1800.0, 1098.0)                                  # Z, Y where the driver's plate meets the glacis
BEND = (2260.0, 1055.0)                                  # the glacis bends down here
KNEE = (2530.0, 842.0)
CHIN = (2318.0, FLOOR)
front_z = lambda y: FOOT[0] - (y - FOOT[1]) * tan(9)     # noqa: E731  (the driver's plate)
glacis_y = lambda z: np.interp(z, (FOOT[0], BEND[0], KNEE[0]), (FOOT[1], BEND[1], KNEE[1]))      # noqa: E731
AFT = ((-600.0, DECK), (-1480.0, 1408.0), (-2230.0, 1268.0), (-2440.0, 1118.0))                   # the engine deck, from the turret to the rear plate's edge
deck_y = lambda z: np.interp(-z, [-p[0] for p in AFT], [p[1] for p in AFT])                       # noqa: E731
FENDER, OUTER = 1178.0, 1450.0                           # the fenders' lower face, their outer edge
DRIVER, GUNNER = -460.0, 680.0                           # the driver's visor, the radio operator's machine gun
MG = (GUNNER, 1298.0, 1682.0)
# ---- the turret ------------------------------------------------------------------------------------------------
AXIS = 358.0
GUN = (0.0, 1763.0, 1099.0)                              # the trunnions
LEAN = 0.425                                             # the walls lean in by so much for each mm of height
ROOF = 2042.0
roof_y = lambda z: ROOF - max(0.0, z - 280.0) * 0.055    # noqa: E731
DRUM = 232.0
WINDOWS = ((265.0, 600.0), (-172.0, 172.0), (-490.0, -245.0))      # in the drum: the two machine guns, the gun, the sight
CUPOLA = (0.0, -293.0)
# ---- the running gear: X from the middle -------------------------------------------------------------------------
WHEEL, SPROCKET, IDLER, ROLLER = 260.0, 425.0, 330.0, 155.0
TRACK = 1055.0, 1415.0
ROLLERS = (1370.0, 95.0, -954.0), 894.0                  # the return rollers: Z from the front, Y
FIRST, STEP, SHIFT = 1520.0, 572.0, 123.0                # the left side's first road wheel, from one to the next, and how far the right side's are ahead of the left's
AXLE = 408.0                                             # their height in the model: 35 mm higher than the game's, as the wheels are that much larger
# How far the wheels hang below their places in the model once the tank stands on its springs (the same in all missions but two)
DROP = {0: 0.050, 1: 0.131, 2: 0.136, 3: 0.140, 4: 0.146, 5: 0.150, 6: 0.155, 7: 0.050}


def hull_of(P):
    """The convex solid round the points P (X, Y, Z), as Sculta's facets."""
    P = [a_(p, float) for p in P]
    mid = sum(P) / len(P)
    faces = {}
    Q = a_(P)
    T = a_(list(itertools.combinations(range(len(P)), 3)))
    n = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]])
    size = np.linalg.norm(n, axis=1)
    n, T = n[size >= 1] / size[size >= 1, None], T[size >= 1]
    n = np.where(((mid - Q[T[:, 0]]) * n).sum(1)[:, None] > 0, -n, n)
    d = n @ Q.T - (n * Q[T[:, 0]]).sum(1)[:, None]
    for i in np.flatnonzero(d.max(1) < 0.6):
        faces[tuple(np.flatnonzero(d[i] > -0.6))] = n[i]
    whole = [k for k in faces if not any(set(k) < set(o) for o in faces)]
    out = []
    for k in whole:
        n, q = faces[k], [P[i] for i in k]
        o = sum(q) / len(q)
        u = (q[0] - o) / np.linalg.norm(q[0] - o)
        w = np.cross(n, u)
        out.append(sorted(k, key=lambda i: np.arctan2((P[i] - o) @ w, (P[i] - o) @ u)))
    used = sorted({i for q in out for i in q})
    at = {i: n for n, i in enumerate(used)}
    return 'facets([%s],[%s])' % (','.join(pt(P[i]) for i in used), ','.join('[%s]' % ','.join(str(at[i]) for i in q) for q in out))


def mirrored(p):
    return a_(p, float) * (-1, 1, 1)


def _turret():
    """The corners of the turret's right hand side: {name: (X, Y, Z)}."""
    q = {}
    low = 1445.0
    side = lambda x, y: x - (y - low) * LEAN                               # noqa: E731
    q['front low'] = a_((760.0, low, AXIS + 830))
    q['side low'] = a_((884.0, low, AXIS + 480))
    q['wide low'] = a_((930.0, low, 280.0))
    q['back low'] = a_((930.0, low, -430.0))
    q['rear low'] = a_((535.0, low, -755.0))
    q['wide top'] = a_((side(930, ROOF), ROOF, 280.0))
    q['back top'] = a_((side(930, ROOF), ROOF, -400.0))
    # the front side plate: flat through its lower edge and the top of the next one
    n = np.cross(q['side low'] - q['wide low'], q['wide top'] - q['wide low'])

    def on(n, o, y, z):
        return a_((o[0] - (n[1] * (y - o[1]) + n[2] * (z - o[2])) / n[0], y, z))
    q['front top'] = on(n, q['wide low'], roof_y(1130), 1130.0)
    q['front mid'] = on(n, q['wide low'], 1700.0, 1205.0)
    n = np.cross(q['rear low'] - q['back low'], q['back top'] - q['back low'])
    q['rear top'] = on(n, q['back low'], ROOF, -600.0)
    return q


CORNER = _turret()


def turret_plate(name, k=1):
    """A wall of the turret as a Plate, k 1 right, -1 left: 'front', 'door' or 'back'."""
    names = {'front': ('front mid', 'side low', 'wide low', 'wide top', 'front top'), 'door': ('wide low', 'back low', 'back top', 'wide top'), 'back': ('back low', 'rear low', 'rear top', 'back top')}[name]
    P = [CORNER[n] * (k, 1, 1) for n in names]
    return Plate(P, sum(P) / len(P) + (k * 900.0, 0, -900.0 if name == 'back' else 0))


def text(lv, kind=''):
    """The whole tank at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/panzer3_source.py, level %d%s' % (L, ', ' + kind if kind else ''), 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        for x in e:                                      # (each solid by itself: plates that touch along an edge are not to be joined)
            i = count[name] = count.get(name, -1) + 1
            out.append('%s_%d = (%s) | unwrap() | mat("%s",color=%s,roughness=0.7)' % (name, i, x, mat, MATS[mat]))

    from panzer3_parts import hull, turret, gear
    for how in (hull, turret, gear):
        how(sys.modules[__name__], L, part, kind)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['panzer3_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'Panzer3_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1]), (sys.argv[3:] or [''])[0]))
