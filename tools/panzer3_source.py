"""The shape of the Panzerkampfwagen III Ausf. E, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/panzer3_source.py LEVEL DIR [desert|winter]        writes DIR/Panzer3_LEVEL.sculta

LEVEL is 0 (near) to 3 (far); without a word more it is the grey tank of Europe. tools/build_panzer3.py calls text(LEVEL, KIND) and does the rest.

Millimetres; here X is to the tank's right, Y up, Z ahead, as in the game. The helpers are those of citroen_source.py and tiger_source.py.
A part is named <frame of the game>__<part>. The wheels are written about their axles, X from the tank's middle.

What it is measured from: photographs of the Ausf. F in Saumur, which has the same hull, turret body, cupola and fenders. The places of five cameras and the corners of the plates were solved
together, with the wheels (572 mm from one to the next) as the scale: to about 5 of 3840 pixels. The angles that came out are the published ones (nose 53 and 21 degrees, driver's plate 9), and
bolts and hinges, which were not part of the solution, came out evenly spaced. Photographs of 1939 to 1941 show what the Ausf. E had instead: the 3.7 cm gun behind a drum with three framed windows,
two machine guns beside it, sprockets with eight round holes, no air scoops for the brakes. The turret's body is the Ausf. J's (panzer3j_source.py), 60 mm lower, and much of what is on it
is drawn by panzer3j_parts.py. The game's tank stands 96 mm lower than its zero (it hangs on its springs): a height above the ground is Y + 96.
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
DECK, FLOOR = 1475.0, 289.0
TUB, UPPER = 930.0, 940.0                                # half the width of the hull and of what is on it
FOOT = (1735.0, 1120.0)                                  # Z, Y where the driver's plate meets the glacis
BEND = (2350.0, 1080.0)                                  # the glacis bends down here
KNEE = (2650.0, 852.0)                                   # the nose's upper plate ends here, over the lower one
CHIN = (2435.0, FLOOR)
front_z = lambda y: FOOT[0] - (y - FOOT[1]) * tan(9)     # noqa: E731  (the driver's plate)
glacis_y = lambda z: np.interp(z, (FOOT[0], BEND[0], KNEE[0]), (FOOT[1], BEND[1], KNEE[1]))      # noqa: E731
AFT = ((-560.0, DECK), (-1600.0, 1410.0), (-2172.0, 1300.0), (-2213.0, 1190.0))                   # the engine deck, from the turret to the overhang's edge
deck_y = lambda z: np.interp(-z, [-p[0] for p in AFT], [p[1] for p in AFT])                       # noqa: E731
OVER = (-2316.0, 955.0)                                  # the overhang's lower edge
REAR = ((-2165.0, 860.0), (-2015.0, 443.0))              # the rear plate under it, above and below
rear_z = lambda y: np.interp(y, (REAR[1][1], REAR[0][1]), (REAR[1][0], REAR[0][0]))              # noqa: E731
FENDER, OUTER = 1172.0, 1450.0                           # the fenders' lower face, their outer edge
LEVEL, HINGE, TIP = (1250.0, FENDER), (2350.0, 1092.0), (2600.0, 938.0)      # the front fender: level up to here, down to its flap's hinge, the flap's edge
HEEL, TAIL = (-2160.0, FENDER), (-2440.0, 1000.0)        # the same behind
fender_y = lambda z: 14 + np.interp(z, (LEVEL[0], HINGE[0]), (FENDER, HINGE[1]))                 # noqa: E731  (its upper face)
DRIVER, GUNNER = -443.0, 662.0                           # the driver's visor, the radio operator's machine gun
MG = (GUNNER, 1276.0, 1700.0)
ESCAPE = ((817, 962), (245, 972), (242, 800), (500, 690), (825, 676))      # the escape hatch in the hull's side: Z, Y
# ---- the turret ------------------------------------------------------------------------------------------------
AXIS = 358.0
GUN = (0.0, 1763.0, 1099.0)                              # the trunnions
LEAN = 0.425                                             # the walls lean in by so much for each mm of height
ROOF, LOW = 2040.0, 1485.0
WIDE = 300.0                                             # the walls bend here, at the doors' front edge
roof_y = lambda z: ROOF - max(0.0, z - WIDE) * 0.069     # noqa: E731
DRUM = 236.0
WINDOWS = ((262.0, 604.0), (-176.0, 176.0), (-604.0, -262.0))      # in the drum: the two machine guns, the gun, the sight
CUPOLA = (0.0, -250.0)
# ---- the running gear: X from the middle -------------------------------------------------------------------------
WHEEL, SPROCKET, IDLER, ROLLER = 260.0, 416.0, 330.0, 155.0
TRACK = 1055.0, 1415.0
MIDDLE = 1235.0
PLAIN = True                                             # the smallest bolts are plain cones and what no one sees behind the sprocket is left out (panzer3j_parts.py)
DRIVE = (545.0, 2295.0)                                  # the sprocket's axle on the springs: Y, Z. The game's is 10 cm higher, and the track on it would come through the fender
ROLLERS = {1: (1460.0, 125.0, -860.0), -1: (1370.0, 95.0, -954.0)}, 894.0        # the return rollers: Z from the front, right and left, and Y
FIRST, STEP, SHIFT = 1520.0, 572.0, 123.0                # the left side's first road wheel, from one to the next, and how far the right side's are ahead of the left's
AXLE = 408.0                                             # their height in the model: 35 mm higher than the game's, as the wheels are that much larger
IDLE = -2040.0                                           # the idler's Z: 5 cm further ahead than the game's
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


def corners(low, top, wide, roof):
    """The corners of the turret's right hand side, from its lower edge to the height of its roof: {name: (X, Y, Z)}. It bends at Z `wide`; `roof` gives the roof's height at a Z."""
    up = LEAN * (top - low)
    q = {'wide low': (950.0, low, wide), 'wide top': (950.0 - up, top, wide), 'side low': (950.0, low, 835.0), 'back low': (752.0, low, -455.0), 'back top': (752.0 - up, top, -425.0),
         'front mid': (950.0 - LEAN * 200, low + 200, 1145.0), 'front low': (775.0, low, 1145.0)}
    y = roof(1088.0)
    q['front top'] = (950.0 - LEAN * (y - low), y, 1088.0)
    q['rear low'] = (430.0, low, -505.0)                 # (the rear wall is bowed a little)
    q['rear top'] = (300.0, top, -462.0)
    return {k: a_(v, float) for k, v in q.items()}


CORNER = corners(LOW, ROOF, WIDE, roof_y)


def turret_plate(name, k=1):
    """A wall of the turret as a Plate, k 1 right, -1 left: 'front', 'door' or 'back'."""
    names = {'front': ('wide low', 'wide top', 'side low'), 'door': ('wide low', 'back low', 'wide top'), 'back': ('back low', 'rear low', 'back top')}[name]
    P = [CORNER[n] * (k, 1, 1) for n in names]
    return Plate(P, sum(P) / len(P) + (k * 900.0, 0, -4000.0 if name == 'back' else 0))


# their surfaces are cut open at every bend: a piece over several of them would be stretched
PLATES = ('upper', 'tub', 'overhang', 'noseplate', 'lowerplate', 'frontplate', 'splash', 'irons', 'walls', 'cheeks', 'plate', 'door', 'visor', 'sidevisors', 'flap', 'port', 'airboxes', 'gridframes',
          'fender', 'flaps', 'lip', 'cans', 'case', 'caselid', 'box', 'lid', 'hitch', 'arms', 'bumps', 'buffers', 'shield')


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
            out.append('%s_%d = (%s) | unwrap(angle=%d) | mat("%s",color=%s,roughness=0.7)' % (name, i, x, 40 if name.split('__')[1] in PLATES else 61, mat, MATS[mat]))

    from panzer3_parts import deck, front, gear, hull, rear, stowage, turret
    for how in (hull, front, deck, rear, stowage, turret, gear):
        how(sys.modules[__name__], L, part, kind)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['panzer3_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'Panzer3_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1]), (sys.argv[3:] or [''])[0]))
