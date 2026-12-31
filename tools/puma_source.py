"""The shape of the heavy armoured car Sd.Kfz. 234/2 "Puma", for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/puma_source.py LEVEL DIR        writes DIR/Puma_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_puma.py calls text(LEVEL) and does the rest.

Millimetres; X is to the vehicle's right, Y up, Z ahead, as in the game. Heights here are ABOVE THE GROUND, and Z counts from the middle of the four axles: `part` puts everything DOWN mm lower and SHIFT mm
along, where the game's vehicle stands. Only the wheel and the arm of the suspension are written about their own frames. A part is named <frame of the game>__<part>.

What it is measured from: eight photographs, three of them of a captured 234/2 from the front, the side and the rear. The places of the cameras and the corners of the plates were solved together, with the
axles (1.30, 1.40 and 1.30 m apart) as the scale; the mean error is 6 pixels of 1900. It comes out 6.0 m long with the bumper and 2.36 m wide, as the books say. The hull is five planes on each side:
CORNERS are where they meet.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402
from panzer3_source import BOTH, MATS as _MATS, Plate, a_, box, circle, f, pt, pts, rect, rod, solid, turned      # noqa: E402,F401
from panzer4g_source import hull_of     # noqa: E402,F401
from sdkfz222_source import meet, through            # noqa: E402

DOWN = 173.0                                             # the model's zero above the ground, as the game's has it
SHIFT = -22.0                                            # the axles' middle is under the centre of mass: so it stands level on its springs
# How far the wheels hang below their places in the model on their springs, by the mission's driving values: 11.5 t on eight springs of 100 kN/m with 25 cm of way
DROP = 109.0
# ---- the hull -------------------------------------------------------------------------------------------------
ROOF, CREASE, FLOOR = 1745.0, 1067.0, 392.0
R, V, G, N = a_((548, ROOF, 1848)), a_((617, 1534, 1983)), a_((601, 1325, 2610)), a_((676, 1072, 2875))      # right hand corners: roof, driver's plate's foot, glacis, nose
Q, U, E = a_((684, ROOF, -305)), a_((532, 1502, -2699)), a_((800, 1063, -2882))              # roof's rear corner, the deck's end, the rear plate's lower edge
J = a_((740, ROOF, 700))                                 # the joint of the two side plates
_level = lambda y: (a_((0.0, 1, 0)), y)                  # noqa: E731
_across = lambda p, q: through(p * (1, 1, 1), p * (-1, 1, 1), q)      # noqa: E731  (a plane across the car)
FORE = through(R, V, J)
DRIVER, GLACIS, NOSE = _across(R, V), _across(V, G), _across(G, N)
_J0 = meet(FORE, _level(CREASE), (a_((0.0, 0, 1)), 250.0))
AFT = through(J, _J0, Q)
STEP = _across(Q, a_((811, 1516, -413)))                 # the superstructure's rear plate
DECK = _across(a_((811, 1516, -413)), U)
TAIL = _across(U, E)
_QB = meet(AFT, STEP, DECK)
HIND = through(_QB, U, E)
CORNERS = dict(R=R, J=J, Q=Q, V=meet(FORE, DRIVER, GLACIS), G=meet(FORE, GLACIS, NOSE), N=meet(FORE, NOSE, _level(CREASE)), J0=_J0, QB=_QB, U=meet(HIND, DECK, TAIL), E=meet(HIND, TAIL, _level(CREASE)),
               B1=meet(AFT, STEP, _level(CREASE)), B2=meet(HIND, (a_((0.0, 0, 1)), float(_QB[2])), _level(CREASE)))
TUB = ((CREASE, 640, 2872, -2878), (690, 560, 2760, -2790), (FLOOR, 300, 2330, -2380))       # the lower hull: Y, half its width, Z ahead, Z behind


def corner(name, k=1):
    return CORNERS[name] * (k, 1, 1)


def _at(plane, **known):
    """The third coordinate of a plane's point; X is taken on the right hand side."""
    n, d = plane
    i = next(i for i, q in enumerate('xyz') if q not in known)
    return (d - sum(n[j] * known[q] for j, q in enumerate('xyz') if q in known)) / n[i]


front_z = lambda y: _at(DRIVER, x=0, y=y)                # noqa: E731
glacis_y = lambda z: _at(GLACIS, x=0, z=z)               # noqa: E731
nose_z = lambda y: _at(NOSE, x=0, y=y)                   # noqa: E731
step_z = lambda y: _at(STEP, x=0, y=y)                   # noqa: E731
deck_y = lambda z: _at(DECK, x=0, z=z)                   # noqa: E731
tail_z = lambda y: _at(TAIL, x=0, y=y)                   # noqa: E731
side_x = lambda y, z: min(_at(p, y=y, z=z) for p in ((FORE, AFT) if z > _QB[2] else (HIND,)))      # noqa: E731
deck_x = lambda z: side_x(deck_y(z), z)                  # noqa: E731


FRONTPLATE = Plate([corner('V', -1), corner('V'), corner('R'), corner('R', -1)], (0, 2500, 6000))
GLACISPLATE = Plate([corner('G', -1), corner('G'), corner('V'), corner('V', -1)], (0, 6000, 5000))
NOSEPLATE = Plate([corner('N', -1), corner('N'), corner('G'), corner('G', -1)], (0, 3000, 9000))
STEPPLATE = Plate([corner('QB', -1), corner('QB'), corner('Q'), corner('Q', -1)], (0, 3000, -5000))
DECKPLATE = Plate([corner('U', -1), corner('U'), corner('QB'), corner('QB', -1)], (0, 9000, -1500))
TAILPLATE = Plate([corner('E', -1), corner('E'), corner('U'), corner('U', -1)], (0, 2000, -9000))
SIDE = {k: Plate([corner(n, k) for n in ('V', 'R', 'J')], (k * 6000, 3000, 1500)) for k in (1, -1)}
REAR = {k: Plate([corner(n, k) for n in ('J', 'Q', 'QB')], (k * 6000, 3000, 0)) for k in (1, -1)}
BACK = {k: Plate([corner(n, k) for n in ('QB', 'U', 'E')], (k * 6000, 3000, -1500)) for k in (1, -1)}
# ---- the fenders: Z, Y ----------------------------------------------------------------------------------------
OUTER = 1180.0
TOP = ((2640.0, 838.0), (2275.0, 1206.0), (752.0, 1498.0), (-2367.0, 1188.0), (-2690.0, 862.0))
LOW = ((2640.0, 790.0), (2487.0, 867.0), (2201.0, 1063.0), (1690.0, 1072.0), (1470.0, 815.0), (1232.0, 815.0), (964.0, 1056.0), (-987.0, 1056.0), (-1328.0, 798.0), (-1492.0, 798.0), (-1776.0, 1036.0),
       (-2230.0, 1040.0), (-2560.0, 850.0), (-2690.0, 806.0))
top_y = lambda z: float(np.interp(z, [p[0] for p in TOP[::-1]], [p[1] for p in TOP[::-1]]))      # noqa: E731
low_y = lambda z: float(np.interp(z, [p[0] for p in LOW[::-1]], [p[1] for p in LOW[::-1]]))      # noqa: E731
# ---- the turret: its corners from above, right hand side (X, Z), foot and rim -----------------------------------------
AXIS = 620.0
FOOT, RIM = 1767.0, 2264.0
RING = ((585, 1500), (760, 1100), (862, 700), (800, 240), (583, -276))
LEANS = 0.358, 0.372, 0.455                              # front, sides, rear: so much in for each mm of height


def _walls():
    """The side is one plate rolled round, so its corners are rounded: foot and rim, right hand side from ahead."""
    P = [a_(p, float) for p in RING]
    foot = [P[0]]
    for i in (1, 2, 3):                                  # (each bend as three points)
        a, b = P[i - 1] - P[i], P[i + 1] - P[i]
        q0, q1 = P[i] + a * 0.30, P[i] + b * 0.30
        foot += [q0 * (1 - t) ** 2 + 2 * P[i] * t * (1 - t) + q1 * t * t for t in (0.0, 0.5, 1.0)]
    foot.append(P[-1])
    planes = [through((0, FOOT, foot[0][1]), (100, FOOT, foot[0][1]), (0, FOOT + 100, foot[0][1] - 100 * LEANS[0]))]
    for p, q in zip(foot, foot[1:]):
        d = (q - p) / np.linalg.norm(q - p)
        n = a_((-d[1], LEANS[1], d[0]))                  # (outwards: the points run from ahead to the rear on the right)
        n = n * (1 if n[0] > 0 else -1) + (0, 0 if n[0] > 0 else 2 * LEANS[1], 0)
        planes.append((n, float(n @ (p[0], FOOT, p[1]))))
    planes.append(through((0, FOOT, foot[-1][1]), (100, FOOT, foot[-1][1]), (0, FOOT + 100, foot[-1][1] + 100 * LEANS[2])))
    rim = [meet(p, q, _level(RIM)) for p, q in zip(planes, planes[1:])]
    return [a_((x, FOOT, z)) for x, z in foot], rim


WALLFOOT, WALLRIM = _walls()
# ---- the gun ---------------------------------------------------------------------------------------------------
GUN = (0.0, 1965.0, 1290.0)                              # the bore, and where it turns up and down
MUZZLE = 3945.0
SIGHT = (-292.0, 1959.0)
# ---- the running gear ------------------------------------------------------------------------------------------
WHEEL, WIDE, MIDDLE = 490.0, 135.0, 1000.0               # a tyre's radius, half its width; its middle from the vehicle's
AXLES = (2000.0, 700.0, -700.0, -2000.0)
MATS = {**_MATS, 'Mirror': (0.5, 0.55, 0.6), 'Paint': (0.16, 0.17, 0.17), 'White': (0.7, 0.7, 0.66), 'Lamp': (0.3, 0.02, 0.02), 'Rope': (0.3, 0.25, 0.16)}


def place(i):
    """Z, Y (mm) where axle i is in the MODEL, from the game's zero."""
    return AXLES[i] + SHIFT, WHEEL - DOWN + DROP


def turret_plate(name, k=1):
    """A wall of the turret as a Plate: 'front', 'rear', or the side at the place Z `name`, k 1 right, -1 left."""
    if name in ('front', 'rear'):
        i = 0 if name == 'front' else -1
        return Plate([WALLFOOT[i] * (-1, 1, 1), WALLFOOT[i], WALLRIM[i], WALLRIM[i] * (-1, 1, 1)], (0, 2300, -5000 if i else 5000))
    i = next(i for i in range(len(WALLFOOT) - 1) if WALLFOOT[i + 1][2] <= name <= WALLFOOT[i][2])
    P = [p * (k, 1, 1) for p in (WALLFOOT[i], WALLFOOT[i + 1], WALLRIM[i + 1], WALLRIM[i])]
    return Plate(P, sum(P) / 4 + (k * 800, 100, 0))


# their surfaces are cut open at every bend: a piece over several of them would be stretched
PLATES = ('body', 'engine', 'tub', 'fender', 'guard', 'walls', 'doors', 'box', 'lid', 'floor', 'flap', 'hatch', 'visor', 'grilles', 'hoods', 'case')
WHEELS = ('WHEEL', 'ARM')


def text(lv, kind=''):
    """The whole vehicle at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/puma_source.py, level %d' % L, 'units("mm")', 'smooth(40)']
    count = {}

    def flat(e):
        return [y for x in e if x is not None for y in (flat(x) if isinstance(x, (list, tuple)) else [x])]

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        frame, piece = name.split('__')
        for x in flat(e):                                # (each solid by itself: plates that touch along an edge are not to be joined)
            i = count[name] = count.get(name, -1) + 1
            x = '(%s)' % x if frame in WHEELS else '((%s) | move(%s,0,%s))' % (x, f(SHIFT), f(-DOWN))
            out.append('%s_%d = %s | unwrap(angle=%d) | mat("%s",color=%s,roughness=0.7)' % (name, i, x, 40 if piece in PLATES else 61, mat, MATS[mat]))

    from puma_parts import PARTS
    for how in PARTS:
        how(sys.modules[__name__], L, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['puma_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'Puma_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1])))
