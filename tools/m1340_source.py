"""The shape of the Carro Armato M13/40, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/m1340_source.py LEVEL DIR      writes DIR/M1340_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_m1340.py calls text(LEVEL) and does the rest.

Millimetres; X is to the tank's right, Y up, Z ahead, as in the game. Heights here are ABOVE THE GROUND, and Z counts from the middle of the road wheels: `part` puts everything DOWN mm lower, where the
game's tank stands. Only the wheels are written about their axles, X from the tank's middle. The helpers are those of panzer3_source.py and panzer4g_source.py.
A part is named <frame of the game>__<part>.

What it is measured from: photographs of the tanks at Aberdeen, Borden, Belgrade and Bovington (the last an M14/41, which has the same hull, turret and running gear). The places of their cameras and the
corners of the plates were solved together, with the road wheels as the scale. It comes out 4.9 m long, 2.3 m wide and 2.37 m high; the books say 4.91 to 4.92, 2.28 and 2.37.
It is a tank of the third series: short fenders over the front of the tracks only, one spare wheel, the jack behind.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402
from panzer3_source import BOTH, MATS, Plate, a_, box, circle, f, mirrored, pt, rect, rod, solid, tan, turned      # noqa: E402,F401
from panzer4g_source import hull_of     # noqa: E402,F401

DOWN = 76.0                                              # so much lower than these heights the model has everything: the ground is 76 mm below the game's zero
# ---- the hull -------------------------------------------------------------------------------------------------
TUB, FLOOR = 770.0, 412.0                                # half its width, its lower face
NOSE, ROUND, CHEEK = (1965.0, 782.0), 370.0, 872.0       # Z, Y of the round nose's middle, its radius, half its width
EDGE = 28.0                                              # degrees: here the glacis meets it
TIP = (NOSE[0] + ROUND * np.cos(np.radians(EDGE)), NOSE[1] + ROUND * np.sin(np.radians(EDGE)))        # Z, Y
# the crew's room
SILL, DECK = 1096.0, 1642.0                              # its lower edge, its roof
LOW, HIGH = 1095.0, 1008.0                               # half its width there
FOOT, BROW = 1330.0, 1222.0                              # Z of the front plate's lower and upper edge
BACK, STERN, TAPER = -372.0, -545.0, 645.0               # Z where the sides end, the rear plate's Z and half its width
STEP = 300.0                                             # from here to the right the front is the machine guns' casting, with a round corner
front_z = lambda y: FOOT + (y - SILL) * (BROW - FOOT) / (DECK - SILL)                     # noqa: E731
side_x = lambda y: LOW + (y - SILL) * (HIGH - LOW) / (DECK - SILL)                        # noqa: E731
back_z = lambda y: BACK + (y - SILL) * 0.045                                              # noqa: E731
glacis_y = lambda z: SILL + (z - FOOT) * (TIP[1] - SILL) / (TIP[0] - FOOT)                # noqa: E731
# the engine's room: a ridge with sloping hatches, its rear wall, the lower deck with the cooler
RIDGE, CREST = 250.0, 1528.0                             # half its width, its height
EAVE, RAIL = 1342.0, 1292.0                              # the hatches' outer edge, the hull's side there
WALL = (-1335.0, -1440.0)                                # Z of the rear wall, above and below
SPINE, TAILS = (1352.0, 1300.0), (1292.0, 1188.0)        # the lower deck's height in the middle and at the side: at the wall, at the tail
TAIL = -2005.0
LEDGE, SKIRT, HEM = (-2012.0, 1092.0), (-2132.0, 1000.0), (-2052.0, 470.0)      # Z, Y: the slanting plate with the flaps, the rear plate
STERNPOST = 605.0                                        # half the rear plate's width
deck_y = lambda x, z: np.interp(z, (TAIL, WALL[1]), (1, 0)) * (np.interp(abs(x), (RIDGE, TUB), (SPINE[1], TAILS[1])) - np.interp(abs(x), (RIDGE, TUB), (SPINE[0], TAILS[0]))) + np.interp(abs(x), (RIDGE, TUB), (SPINE[0], TAILS[0]))      # noqa: E731
rear_z = lambda y: np.interp(y, (HEM[1], SKIRT[1]), (HEM[0], SKIRT[0]))                   # noqa: E731
# the short fenders over the front of the tracks: Z, and the height of the sheet; where the lip begins that goes round its outer edge
FENDER = ((2325.0, 1040.0), (2285.0, 1118.0), (2200.0, 1165.0), (2070.0, 1188.0), (1800.0, 1190.0), (1400.0, 1166.0), (985.0, 1124.0))
OUTER = 1152.0
fender_y = lambda z: np.interp(-z, [-p[0] for p in FENDER], [p[1] for p in FENDER])       # noqa: E731
DRIVER = -370.0                                          # the driver's visor: X, and the height of its slit
SLIT = 1392.0
MG = (620.0, 1352.0, 1235.0)                             # the twin machine guns' ball
# ---- the turret ------------------------------------------------------------------------------------------------
AXIS = 0.0
GUN = (0.0, 1998.0, 722.0)                               # the trunnions
CHIN, ROOF = 1702.0, 2272.0                              # its lower edge, its roof
BOWL = (855.0, 622.0)                                    # the round rear's radius below and above
SEAM = 100.0                                             # Z: from here on the walls are flat
SHIELD, DRUM = 360.0, 282.0                              # the round mantlet: half its width, its radius
MUZZLE = 1975.0
bowl = lambda y: np.interp(y, (CHIN, ROOF), BOWL)        # noqa: E731
brow_z = lambda y: np.interp(y, (CHIN, ROOF), (932.0, 745.0))                             # noqa: E731  (the turret's front plate)
CORNER = {'seam low': (BOWL[0], CHIN, SEAM), 'seam top': (BOWL[1], ROOF, SEAM), 'front top': (400.0, ROOF, 745.0), 'front mid': (462.0, 2000.0, 834.0), 'front low': (452.0, CHIN, 932.0)}
CORNER = {k: a_(v, float) for k, v in CORNER.items()}
# (the walls' lower front corner is cut off: a plate of three corners, as far back as this on their lower edge)
_n = np.cross(CORNER['seam top'] - CORNER['seam low'], CORNER['front top'] - CORNER['seam low'])
wall_x = lambda y, z: CORNER['seam low'][0] - (_n[1] * (y - CHIN) + _n[2] * (z - SEAM)) / _n[0]           # noqa: E731
CORNER['front mid'][0] = wall_x(2000.0, 834.0)
CORNER['fold'] = a_((wall_x(CHIN, 480.0), CHIN, 480.0))
SHELL = [(k * p[0], p[1], p[2]) for k in (1, -1) for p in CORNER.values()]
# ---- the running gear: X from the middle; heights of the axles above the ground as the tank stands ---------------------
WHEEL, SPROCKET, IDLER, ROLLER = 165.0, 388.0, 270.0, 126.0
TRACK = 880.0, 1140.0
MIDDLE = 1010.0
ROADS = (1430.0, 1030.0, 615.0, 215.0, -215.0, -615.0, -1030.0, -1430.0)
ROLLERS = ((1342.0, 856.0), (10.0, 810.0), (-1382.0, 762.0))      # the return rollers: Z, Y
BELT = 54.0                                              # the track's thickness without its teeth
AXLE = BELT + WHEEL
DRIVE, IDLE = (2000.0, 652.0), (-2128.0, 545.0)          # Z, Y of the sprocket and of the idler
# How far the wheels hang below their places in the model on their springs, by the driving values that go with this tank
DROP = {i: 0.050 if i in (0, 9) else 0.139 for i in range(10)}
LAST = 9                                                 # the idler's number
# The game puts the highest vertex below a road wheel 10 cm above the ground, one radius below the axle. Over this thin belt that is a speck SPECK above its inner face, and the radius the game has to read is so much
# smaller than the wheel's: the mesh has that size, and its frame's scale shows it as large as it is.
SPECK = 100.0 - BELT
READ = WHEEL - SPECK


def place(i):
    """Z, Y (mm) where axle i is in the MODEL, from the game's zero."""
    z, y = DRIVE if i == 0 else IDLE if i == LAST else (ROADS[i - 1], AXLE)
    return z, y - DOWN + 1000 * DROP[i]


def turret_plate(name, k=1):
    """A wall of the turret as a Plate, k 1 right, -1 left: 'wall', 'corner' (the plate of three corners) or 'brow' (its front)."""
    names = {'wall': ('seam low', 'seam top', 'front top'), 'corner': ('fold', 'front mid', 'front low')}
    P = [CORNER[n] * (k, 1, 1) for n in names[name]] if name in names else [a_(p, float) for p in ((-500, CHIN, 932), (500, CHIN, 932), (0, ROOF, 745))]
    return Plate(P, sum(P) / len(P) + ((0, 0, 4000.0) if name == 'brow' else (k * 4000.0, 0, 0)))


def on_bowl(degrees, y, out=0.0):
    """The place on the turret's round rear so many degrees from straight behind (right positive), and the way out."""
    q = np.radians(degrees)
    lean = (BOWL[0] - BOWL[1]) / (ROOF - CHIN)
    n = a_((np.sin(q), lean, -np.cos(q))) / np.hypot(1, lean)
    return a_((bowl(y) * np.sin(q), y, -bowl(y) * np.cos(q))) + n * out, n


# their surfaces are cut open at every bend: a piece over several of them would be stretched
PLATES = ('crew', 'tub', 'sides', 'engine', 'rear', 'glacis', 'wings', 'hatches', 'lids', 'walls', 'brow', 'door', 'doorframe', 'visor', 'visorplate', 'visorhood', 'guard', 'lip', 'apron', 'boxes', 'boxlids', 'flange',
          'flaps', 'ledge', 'grids', 'cooler', 'leaves', 'bulge', 'plate', 'underside', 'sternplate', 'stepsheet', 'arms', 'rockers', 'seats', 'bases', 'jackfoot')
WHEELS = ('ROA', 'SPR', 'IDL')


def text(lv, kind=''):
    """The whole tank at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/m1340_source.py, level %d' % L, 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        frame, piece = name.split('__')
        for x in e:                                      # (each solid by itself: plates that touch along an edge are not to be joined)
            i = count[name] = count.get(name, -1) + 1
            x = '(%s)' % x if frame in WHEELS else '((%s) | move(0,0,%s))' % (x, f(-DOWN))
            out.append('%s_%d = %s | unwrap(angle=%d) | mat("%s",color=%s,roughness=0.7)' % (name, i, x, 40 if piece in PLATES else 61, mat, MATS[mat]))

    from m1340_parts import bogies, deck, front, hull, rear, stowage, turret, wheels
    for how in (hull, front, deck, rear, stowage, turret, bogies, wheels):
        how(sys.modules[__name__], L, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['m1340_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'M1340_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1])))
