"""The shape of the Panzerkampfwagen V "Panther" Ausf. A, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/panther_source.py LEVEL DIR        writes DIR/Panther_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_panther.py calls text(LEVEL) and does the rest.

Millimetres; X is to the tank's right, Y up, Z ahead, as in the game. Heights here are ABOVE THE GROUND, and Z counts from the middle of the eight road wheels: `part` puts everything DOWN mm lower and
SHIFT mm along, where the game's tank stands. Only the wheels are written about their axles, X from the tank's middle. A part is named <frame of the game>__<part>; the frame "Celo tankud" is
Celo_tankud here.

What it is measured from: photographs of the tanks in Saumur, Ottawa and Munster, and drawings of the armour. The places of the cameras and the corners of the plates were solved together, with the road
wheels (56 cm from one to the next) as the scale. It comes out 3.00 m high and 8.73 m long with the gun; the books say 2.99 and 8.66.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402
from panzer3_source import BOTH, MATS, Plate, a_, box, circle, f, mirrored, pt, rect, rod, solid, tan, turned      # noqa: E402,F401
from panzer4g_source import hull_of     # noqa: E402,F401

DOWN, GROUND = 130.0, 150.0                              # the game's belt is 10 cm thick, the real one half of that: the wheels go up by 2 cm against the hull
SHIFT = -628.0                                           # the middle of the game's road wheels
# ---- the hull -------------------------------------------------------------------------------------------------
ROOF, SPONSON, FLOOR = 1888.0, 1480.0, 570.0
TOP, WIDE, TUB = 1265.0, 1605.0, 910.0                   # half the width of the roof, of the sponsons' lower edge, of the hull between the tracks
BROW = 1885.0                                            # Z of the glacis' upper edge: it lies 55 degrees from upright
glacis_z = lambda y: BROW + (ROOF - y) * tan(55)         # noqa: E731
glacis_y = lambda z: ROOF - (z - BROW) / tan(55)         # noqa: E731
NOSE = (glacis_z(1062.0), 1062.0)                        # Z, Y
CHIN = (2364.0, FLOOR)
STERN = -3230.0                                          # the rear plate's upper edge: it hangs over by 30 degrees
rear_z = lambda y: STERN + (ROOF - y) * tan(30)          # noqa: E731
side_x = lambda y: TOP + (ROOF - y) * (WIDE - TOP) / (ROOF - SPONSON)      # noqa: E731
PANNIER = ((-1030.0, SPONSON), (-1290.0, 1318.0), (rear_z(1228.0), 1228.0))      # Z, Y: the sponsons reach further down behind
GUARD = ((2420.0, 1486.0), (2560.0, 1482.0), (2750.0, 1442.0), (2926.0, 1378.0), (3089.0, 1288.0), (3214.0, 1155.0), (3281.0, 1016.0), (3303.0, 928.0))      # the front guards, from the side: 3 cm clear of the track's bars
VISOR = -460.0                                           # the driver's flap
MG = (595.0, 1650.0, glacis_z(1650.0) + 46.0)            # the bow gun's ball
GUARDS = {'Box09': (-555.0, 1838.0, -4.0), 'Box07': (-920.0, 1790.0, -28.0), 'Box11': (555.0, 1838.0, 4.0), 'Box10': (920.0, 1790.0, 28.0)}      # the periscopes: X, Z, degrees
# ---- the turret ------------------------------------------------------------------------------------------------
AXIS = -430.0
LOW, HIGH = 1915.0, 2683.0
PLAN = ((1150.0, 760.0), (1150.0, 260.0), (1132.0, -250.0), (1075.0, -650.0), (985.0, -1000.0), (880.0, -1330.0), (782.0, -1640.0))      # X, Z of the right side's foot; the plate is bent, not cut
LEAN = tan(25)
RIDGE = -250.0                                           # the roof falls from here to the front
roof_y = lambda z: HIGH - max(0.0, z - RIDGE) * 0.1107   # noqa: E731
face_z = lambda y: 745.0 - (y - LOW) * 0.2263            # noqa: E731  (the front plate)
back_z = lambda y: -1640.0 + (y - LOW) * 0.469           # noqa: E731
GUN = (0.0, 2270.0, 840.0)                               # the trunnions, in the middle of the round mantlet
SHIELD, ROUND = 880.0, 300.0                             # half the mantlet's width, its radius
MUZZLE = 5150.0
SIGHT = (-349.0, 2300.0)                                 # the hole of the telescope, the one of the machine gun
COAX = (330.0, 2290.0)
CUPOLA = (-306.0, -765.0, 2955.0)                        # X, Z and the height of its rim
HATCH = (215.0, 2310.0, 285.0)                           # the round one behind: X, Y, radius
# ---- the running gear: X from the middle; heights of the axles above the ground ----------------------------------------
WHEEL, SPROCKET, IDLER = 430.0, 432.0, 300.0
TRACK = 975.0, 1635.0
MIDDLE = 1305.0
HORN = 156.0                                             # the two rows of horns stand so far from there
STEP = 560.0
AXLE = 100.0 + WHEEL                                     # over the ground the game's tank stands on (the belt is 100 mm thick)
HUB = AXLE - GROUND + DOWN                               # the same, over this file's
DRIVE, IDLE = (2786.0, 855.0), (-2577.0, 765.0)          # Z, Y of the sprocket and of the idler
# How far the wheels hang below their places in the model on their springs, by the driving values of three of the four missions
DROP = {i: 0.050 if i in (0, 9) else 0.182 for i in range(10)}
# The same as the belt is laid. By weight and springs it is 0.17 to 0.19 on level ground, but a screenshot showed 0.162 in front and 0.182 behind, and a later fault fits a tank that sat the other way: the ground
# decides. Where a wheel hangs less than this, the game lifts the belt's row below it: at the first and the last wheel that is a step, so these two are laid high, and FREE keeps the next row away
HANGS = {i: {0: 0.050, 1: 0.168, 8: 0.168, 9: 0.050}.get(i, 0.178) for i in range(10)}
FREE = 0.135                                             # m from the middle of the first and the last road wheel to the first row that stays where it is, when the wheel rises and sinks
DROP_ABOVE = 0.145                                       # the same for the upper run, which lies on the wheels
LAST = 9                                                 # the idler's number


def place(i):
    """Z, Y (mm) where axle i is in the MODEL, from the game's zero."""
    if i in (0, LAST):
        z, y = DRIVE if i == 0 else IDLE
        return z + SHIFT, y - DOWN + 1000 * DROP[i]
    return STEP * (4.5 - i) + SHIFT, AXLE - GROUND + 1000 * DROP[i]


# ---- the turret's walls: every piece of the side's outline leans in by the same angle, and they meet in one line
def _lines():
    P = a_(PLAN)
    d = np.diff(P, axis=0)
    n = np.stack((-d[:, 1], d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]          # (out: X, Z)
    return P, n


def corner(i, y):
    """X, Y, Z of the side's bend i at a height: 0 is the front corner, the last one the rear corner."""
    P, n = _lines()
    e = (y - LOW) * LEAN
    if 0 < i < len(P) - 1:
        x, z = P[i] - e * np.linalg.solve(np.stack((n[i - 1], n[i])), (1.0, 1.0))
    else:
        k, z = (0, face_z(y)) if i == 0 else (-1, back_z(y))
        x = (n[k] @ P[i] - e - n[k][1] * z) / n[k][0]
    return a_((x, y, z), float)


def crown(i):
    """The same where the side meets the roof."""
    y = HIGH
    for _ in range(12):
        y = roof_y(corner(i, y)[2])
    return corner(i, y)


def flank(k, i=None, z=None):
    """The right (k 1) or left wall as a Plate, between two bends; or the one at Z on half its height."""
    if i is None:
        i = max(j for j in range(len(PLAN) - 1) if j == 0 or corner(j, 2290.0)[2] >= z)
    P = [corner(i, LOW), corner(i + 1, LOW), corner(i, 2590.0), corner(i + 1, 2590.0)]
    P = [p * (k, 1, 1) for p in P]
    return Plate([P[0], P[1], P[3]], sum(P) / 4 + (k * 900, 0, 0))


GLACIS = Plate([(-900, 1062, glacis_z(1062)), (900, 1062, glacis_z(1062)), (0, ROOF, BROW)], (0, 2500, 4000))
REAR = Plate([(-900, 600, rear_z(600)), (900, 600, rear_z(600)), (0, ROOF, STERN)], (0, 800, -6000))
FACE = Plate([(-900, LOW, face_z(LOW)), (900, LOW, face_z(LOW)), (0, 2590, face_z(2590))], (0, 2300, 4000))
BACK = Plate([(-700, LOW, back_z(LOW)), (700, LOW, back_z(LOW)), (0, 2590, back_z(2590))], (0, 2300, -4000))
SIDE = {k: Plate([(k * TOP, ROOF, 1800), (k * TOP, ROOF, -3000), (k * WIDE, SPONSON, 0)], (k * 4000, 2500, 0)) for k in (1, -1)}

# their surfaces are cut open at every bend: a piece over several of them would be stretched
PLATES = ('upper', 'tub', 'pannier', 'flanges', 'rearplate', 'bins', 'lids', 'walls', 'joints', 'visor', 'covers', 'frames', 'vanes', 'enginelid', 'boxes', 'jack', 'rails', 'guard')
WHEELS = ('WHO', 'WHI', 'SPR', 'IDL')


def text(lv, kind=''):
    """The whole tank at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/panther_source.py, level %d' % L, 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        frame, piece = name.split('__')
        for x in e:                                      # (each solid by itself: plates that touch along an edge are not to be joined)
            i = count[name] = count.get(name, -1) + 1
            x = '(%s)' % x if frame in WHEELS else '((%s) | move(%s,0,%s))' % (x, f(SHIFT), f(-DOWN))
            out.append('%s_%d = %s | unwrap(angle=%d) | mat("%s",color=%s,roughness=0.7)' % (name, i, x, 40 if piece in PLATES else 61, mat, MATS[mat]))

    from panther_parts import deck, front, gear, hull, rear, stowage, turret
    for how in (hull, front, deck, rear, stowage, turret, gear):
        how(sys.modules[__name__], L, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['panther_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'Panther_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1])))
