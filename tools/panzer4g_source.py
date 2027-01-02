"""The shape of the Panzerkampfwagen IV Ausf. G and of the F2 before it, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/panzer4g_source.py LEVEL DIR [desert|winter|skirts|f2]      writes DIR/Panzer4G_LEVEL.sculta

LEVEL is 0 (near) to 3 (far); without a word more it is the grey tank of 1942. tools/build_panzer4g.py calls text(LEVEL, KIND) and does the rest.

Millimetres; X is to the tank's right, Y up, Z ahead, as in the game. Heights here are ABOVE THE GROUND, and Z counts from the middle of the road wheels: `part` puts everything
DOWN mm lower, where the game's tank stands. Only the wheels are written about their axles, X from the tank's middle. The helpers are those of panzer3_source.py.
A part is named <frame of the game>__<part>.

What it is measured from: photographs of the tanks in Munster (five of them), Aberdeen and Latrun. The places of the cameras and the corners of the plates were solved together, with the road
wheels (50 cm from one to the next) as the scale. It comes out 2.70 m high and 2.88 m wide; the books say 2.68 and 2.88.
The hull's sides are not parallel: from the driver's plate they run apart for 90 cm, up to the turret, and only then straight on. The turret's walls lean in by 21 degrees and close in behind the
doors' front edge.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402
from panzer3_source import BOTH, MATS, Plate, a_, box, circle, f, mirrored, pt, rect, rod, solid, tan, turned      # noqa: E402,F401


def hull_of(P):
    """The convex solid round the points P (X, Y, Z), as Sculta's facets. Points that are nearly in one plane become one face; where that does not close, its triangles stay."""
    Q = []
    for p in P:
        if not any(np.abs(a_(p, float) - q).max() < 0.05 for q in Q):
            Q.append(a_(p, float))
    Q = a_(Q)
    # (the triangles first, point by point; a grain of noise keeps four points of a plane from being taken twice)
    q = Q + np.random.default_rng(4).uniform(-1e-3, 1e-3, Q.shape)
    order = [0, int(np.argmax(((q - q[0]) ** 2).sum(1)))]
    order.append(int(np.argmax(np.linalg.norm(np.cross(q - q[0], q[order[1]] - q[0]), axis=1))))
    n = np.cross(q[order[1]] - q[0], q[order[2]] - q[0])
    order.append(int(np.argmax(np.abs((q - q[0]) @ n))))
    mid = q[order].mean(0)
    normal = lambda t: np.cross(q[t[1]] - q[t[0]], q[t[2]] - q[t[0]])                                  # noqa: E731
    faces = [t if normal(t) @ (q[t[0]] - mid) > 0 else t[::-1] for t in ((order[i], order[j], order[k]) for i, j, k in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)))]
    for i in range(len(q)):
        if i in order:
            continue
        seen = [t for t in faces if normal(t) @ (q[i] - q[t[0]]) > 0]
        if seen:
            edges = {(t[j], t[(j + 1) % 3]) for t in seen for j in range(3)}
            faces = [t for t in faces if t not in seen] + [(a, b, i) for a, b in edges if (b, a) not in edges]
    unit = lambda v: v / max(np.linalg.norm(v), 1e-12)                                                 # noqa: E731
    for far in (0.6, 0.15, 0.03):
        left, out = sorted(faces, key=lambda t: -np.linalg.norm(normal(t))), []
        while left:                                      # the biggest triangle, then whatever hangs on to it and is in its plane
            group, n = [left.pop(0)], None
            n = unit(normal(group[0]))
            o = q[group[0][0]]
            edges = {(t[j], t[(j + 1) % 3]) for t in group for j in range(3)}
            while True:
                more = [t for t in left if any((t[(j + 1) % 3], t[j]) in edges for j in range(3)) and np.abs((q[list(t)] - o) @ n).max() < far and (np.linalg.norm(normal(t)) < 400 or unit(normal(t)) @ n > 0.995)]
                if not more:
                    break
                t = more[0]
                left.remove(t)
                group.append(t)
                edges |= {(t[j], t[(j + 1) % 3]) for j in range(3)}
            rim = {a: b for a, b in edges if (b, a) not in edges}
            a = next(iter(rim))
            ring = [a]
            while rim[ring[-1]] != a and len(ring) <= len(rim):
                ring.append(rim[ring[-1]])
            out.append(ring if len(ring) == len(rim) else None)
        if None in out:
            continue
        directed = [(r[j - 1], r[j]) for r in out for j in range(len(r))]
        if len(directed) == len(set(directed)) and all((b, a) in set(directed) for a, b in directed):
            break
    else:
        out = [list(t) for t in faces]
    used = sorted({i for r in out for i in r})
    at = {i: k for k, i in enumerate(used)}
    return 'facets([%s],[%s])' % (','.join(pt(Q[i]) for i in used), ','.join('[%s]' % ','.join(str(at[i]) for i in r) for r in out))


DOWN = 76.0                                              # the game's belt is 10 cm thick, the real one half of that: the wheels go up by 3 cm against the hull, the rest is under it
# ---- the hull -------------------------------------------------------------------------------------------------
TUB, NARROW, UPPER = 880.0, 957.0, 1150.0                # half the width of the hull, of the driver's plate and of the crew's room
FLOOR = 420.0
FOOT, BROW = (1792.0, 1240.0), (1741.0, 1578.0)          # Z, Y: the driver's plate from the glacis to the roof
KNEE, CHIN = (2706.0, 978.0), (2590.0, 519.0)            # the glacis' lower edge and the nose plate's
BEND = 885.0                                             # up to here the sides run apart and the roof rises
DECK = 1686.0
ENGINE, TAIL = -960.0, -2411.0                           # the engine's room: its sides are cut in below for the air
AFT = ((BEND, DECK), (-700.0, DECK), (TAIL, 1648.0))
INTAKE = (1162.0, 1483.0), (937.0, 1252.0)               # X, Y of that slope's edges
front_z = lambda y: np.interp(y, (FOOT[1], BROW[1]), (FOOT[0], BROW[0])) if FOOT[1] <= y <= BROW[1] else FOOT[0] - (y - FOOT[1]) * 0.1509      # noqa: E731
glacis_y = lambda z: FOOT[1] + (z - FOOT[0]) * (KNEE[1] - FOOT[1]) / (KNEE[0] - FOOT[0])                                                    # noqa: E731
nose_z = lambda y: np.interp(y, (CHIN[1], KNEE[1]), (CHIN[0], KNEE[0]))                                                                      # noqa: E731
roof = lambda z: BROW[1] + (BROW[0] - z) * (DECK - BROW[1]) / (BROW[0] - BEND)                                                               # noqa: E731
deck_y = lambda z: roof(z) if z > BEND else np.interp(-z, [-p[0] for p in AFT], [p[1] for p in AFT])                                        # noqa: E731
side_x = lambda z: np.interp(z, (BEND, BROW[0]), (UPPER, NARROW))                                                                           # noqa: E731
REAR = -2440.0                                           # the lower rear plate
FENDER, OUTER = 1232.0, 1440.0                           # the fenders' lower face, their outer edge
RUN = ((2655.0, 1146.0), (2470.0, 1192.0), (2200.0, 1222.0), (1700.0, FENDER), (-2655.0, FENDER))        # and along, from the front flap's hinge to the rear one's
TIP, TOE = (2832.0, 868.0), (-3000.0, 884.0)             # the flaps' edges
fender_y = lambda z: 14 + np.interp(-z, [-p[0] for p in RUN], [p[1] for p in RUN])                       # noqa: E731  (its upper face)
DRIVER, GUNNER = -365.0, 594.0                           # the driver's visor, the ball mount
MG = (580.0, 1402.0, 1755.0)
# ---- the turret ------------------------------------------------------------------------------------------------
AXIS = -50.0
GUN = (0.0, 2010.0, 704.0)                               # the trunnions
LEAN = 0.38                                              # the walls lean in by so much for each mm of height
ROOF, LOW = 2334.0, 1704.0
WIDE = -200.0                                            # the walls bend here, at the doors' front edge
RIDGE = -100.0                                           # and the roof here
roof_y = lambda z: ROOF - max(0.0, z - RIDGE) * 0.1453   # noqa: E731
wall_x = lambda y, z: 1640.0 - LEAN * y - (0.055 if z > WIDE else -0.23) * (z - WIDE)                    # noqa: E731
brow_z = lambda y: 760.0 + (2209.0 - y) * 0.2            # noqa: E731  (the turret's front plate)
SHIELD = 462.0                                           # half the mantlet's width
CUPOLA = (0.0, -745.0)
LONG = {'': 3560.0, 'desert': 3560.0, 'winter': 3560.0, 'f2': 3560.0, 'skirts': 3945.0}      # the muzzle: L/43, and L/48 on the last ones
# ---- the plates round the turret (1943), seen from above: X, Z of the outside. A wing before the front corner, straight on past the doors, then one long curve round the bin
APRON = ((670.0, 975.0), (1010.0, 850.0), (1195.0, 30.0), (1195.0, -590.0))
BEHIND = ((1055.0, -1000.0), (900.0, -1330.0), (758.0, -1515.0), (564.0, -1682.0), (359.0, -1795.0), (164.0, -1853.0), (0.0, -1870.0))
BOW = ((0.0, -1772.0), (164.0, -1757.0), (337.0, -1701.0), (500.0, -1610.0), (597.0, -1500.0))      # the rear wall of the bin inside them


def behind(n):
    """The curve from the last door to the middle behind, right hand side, as n pieces: short ones where it turns most."""
    P = np.array((APRON[-1], *BEHIND, *[(-x, z) for x, z in BEHIND[-2::-1]]))
    q = []
    for i in range(len(BEHIND)):                         # through all the points, without corners
        a, b, c_, d = P[max(i - 1, 0)], P[i], P[i + 1], P[i + 2]
        q += [(2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t ** 2 + (3 * b - a - 3 * c_ + d) * t ** 3) / 2 for t in np.linspace(0, 1, 40, endpoint=False)]
    q = np.array([*q, BEHIND[-1]])
    d = np.diff(q, axis=0)
    turn = np.abs(np.diff(np.unwrap(np.arctan2(d[:, 1], d[:, 0]))))
    s = np.r_[0, np.cumsum(np.hypot(*d.T) / 2200 + np.r_[turn, 0])]
    return q[[int(np.abs(s - v).argmin()) for v in np.linspace(0, s[-1], n + 1)]]


# ---- the running gear: X from the middle; heights of the axles above the ground as the tank stands ---------------------
WHEEL, SPROCKET, IDLER, ROLLER = 235.0, 380.0, 336.0, 125.0
TRACK = 1030.0, 1430.0
MIDDLE = 1230.0
ROLLERS = (1424.0, 485.0, -532.0, -1545.0), 928.0        # the return rollers: Z, Y
FIRST, STEP = 1758.0, 502.7
AXLE = 100.0 + WHEEL                                     # (the belt is 100 mm thick)
DRIVE, IDLE = (2338.0, 709.0), (-2453.0, 605.0)          # Z, Y of the sprocket and of the idler
# How far the wheels hang below their places in the model on their springs, by the driving values of tools/place_vehicle.py that go with this tank
DROP = {i: 0.050 if i in (0, 9) else 0.139 for i in range(10)}
LAST = 9                                                 # the idler's number


def place(i):
    """Z, Y (mm) where axle i is in the MODEL, from the game's zero."""
    z, y = DRIVE if i == 0 else IDLE if i == LAST else (FIRST - (i - 1) * STEP, AXLE)
    return z, y - DOWN + 1000 * DROP[i]


def _turret():
    """The corners of the turret's right hand side: {name: (X, Y, Z)}."""
    on = lambda y, z: a_((wall_x(y, z), y, z))           # noqa: E731
    q = {'wide low': on(LOW, WIDE), 'wide top': on(ROOF, WIDE), 'ridge': on(ROOF, RIDGE), 'side low': on(LOW, 317.0), 'front mid': on(1995.0, brow_z(1995.0)), 'front top': on(2209.0, 760.0),
         'back low': on(LOW, -969.0), 'back top': on(ROOF, -882.0)}
    q['front low'] = a_((648.0, LOW, brow_z(LOW)))
    q['rear low'], q['rear top'] = a_((440.0, LOW, -1096.0)), a_((330.0, ROOF, -985.0))
    q['rear mid'], q['rear high'] = a_((150.0, LOW, -1118.0)), a_((120.0, ROOF, -1008.0))
    return q


CORNER = _turret()


def turret_plate(name, k=1):
    """A wall of the turret as a Plate, k 1 right, -1 left: 'front', 'door', 'back' or 'brow' (its front)."""
    names = {'front': ('side low', 'wide top', 'front mid'), 'door': ('wide low', 'back low', 'wide top'), 'back': ('back low', 'rear low', 'back top')}
    P = [CORNER[n] * (k, 1, 1) for n in names[name]] if name in names else [(-600, LOW, brow_z(LOW)), (600, LOW, brow_z(LOW)), (0, 2209, 760)]
    P = [a_(p, float) for p in P]
    away = {'back': (k * 900.0, 0, -4000.0), 'brow': (0, 0, 4000.0)}.get(name, (k * 900.0, 0, 0))
    return Plate(P, sum(P) / len(P) + away)


# their surfaces are cut open at every bend: a piece over several of them would be stretched
PLATES = ('upper', 'tub', 'overhang', 'strip', 'walls', 'bin', 'binlid', 'cheeks', 'housing', 'shield', 'plate', 'door', 'visor', 'visorblock', 'flap', 'port', 'covers', 'fender', 'flaps', 'lip', 'cans', 'case',
          'caselid', 'hitch', 'arms', 'bumps', 'buffers', 'inner', 'guards', 'boxes', 'trays', 'sideport', 'skirts', 'collar', 'gunport', 'hatches', 'lids', 'liftboxes')
WHEELS = ('ROA', 'SPR', 'IDL')


def text(lv, kind=''):
    """The whole tank at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/panzer4g_source.py, level %d%s' % (L, ', ' + kind if kind else ''), 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        frame, piece = name.split('__')
        for x in e:                                      # (each solid by itself: plates that touch along an edge are not to be joined)
            i = count[name] = count.get(name, -1) + 1
            x = '(%s)' % x if frame in WHEELS else '((%s) | move(0,0,%s))' % (x, f(-DOWN))
            out.append('%s_%d = %s | unwrap(angle=%d) | mat("%s",color=%s,roughness=0.7)' % (name, i, x, 40 if piece in PLATES else 61, mat, MATS[mat]))

    from panzer4g_parts import front, gear, hull, rear, stowage, turret
    for how in (hull, front, rear, stowage, turret, gear):
        how(sys.modules[__name__], L, part, kind)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['panzer4g_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'Panzer4G_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1]), (sys.argv[3:] or [''])[0]))
