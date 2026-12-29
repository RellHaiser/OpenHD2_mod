"""The shape of the Panzerkampfwagen III Ausf. J, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/panzer3j_source.py LEVEL DIR [desert|winter]        writes DIR/Panzer3J_LEVEL.sculta

LEVEL is 0 (near) to 3 (far); without a word more it is the grey tank of 1941. tools/build_panzer3j.py calls text(LEVEL, KIND) and does the rest.

Millimetres; here X is to the tank's right, Y up, Z ahead, as in the game. The helpers are those of panzer3_source.py (the Ausf. E).
A part is named <frame of the game>__<part>. The wheels are written about their axles, X from the tank's middle.

What it is measured from: photographs of the tanks in Kubinka, Moscow and Bovington. The places of the cameras and the corners of the plates were solved together,
with the wheels (572 mm from one to the next) as the scale; the angles that came out are the published ones (nose 52 and 21 degrees, driver's plate 9). Against the Ausf. E
the hull's roof is 98 mm higher, the turret's walls are parallel to the axis ahead of the doors and taper by 15 degrees behind, and its rear wall is one straight plate.
The game's tank stands 96 mm lower than its zero (it hangs on its springs): a height above the ground is Y + 96.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402
from panzer3_source import BOTH, MATS, Plate, a_, box, circle, f, hull_of, mirrored, pt, rect, rod, solid, tan, turned      # noqa: E402,F401

# ---- the hull -------------------------------------------------------------------------------------------------
DECK, FLOOR = 1535.0, 289.0
TUB, UPPER = 930.0, 945.0                                # half the width of the hull and of what is on it
FOOT = (1760.0, 1243.0)                                  # Z, Y where the driver's plate meets the glacis
BEND = (2398.0, 1165.0)                                  # the glacis bends down here
KNEE = (2667.0, 965.0)                                   # its lower edge
CHIN = (2505.0, 443.0)                                   # and the nose plate's
KEEL = ((2430.0, 330.0), (2355.0, FLOOR))
front_z = lambda y: FOOT[0] - (y - FOOT[1]) * tan(9)     # noqa: E731  (the driver's plate)
glacis_y = lambda z: np.interp(z, (FOOT[0], BEND[0], KNEE[0]), (FOOT[1], BEND[1], KNEE[1]))      # noqa: E731
nose_z = lambda y: np.interp(y, (CHIN[1], KNEE[1]), (CHIN[0], KNEE[0]))                          # noqa: E731
AFT = ((-560.0, DECK), (-1613.0, 1427.0), (-2466.0, 1238.0), (-2572.0, 1118.0))                  # the engine deck, from the turret to the rear plate's edge
deck_y = lambda z: np.interp(-z, [-p[0] for p in AFT], [p[1] for p in AFT])                      # noqa: E731
REAR = ((-2556.0, 1130.0), (-2594.0, 822.0))             # the rear plate's outer face
rear_z = lambda y: np.interp(y, (REAR[1][1], REAR[0][1]), (REAR[1][0], REAR[0][0]))              # noqa: E731
FENDER, OUTER = 1236.0, 1475.0                           # the fenders' lower face, their outer edge
LEVEL, HINGE, TIP = (1650.0, FENDER), (2580.0, 1200.0), (2785.0, 922.0)      # the front fender: level up to here, down to its flap's hinge, the flap's edge
HEEL, TAIL = (-2316.0, FENDER), (-2552.0, 1000.0)        # the same behind
fender_y = lambda z: 14 + np.interp(z, (LEVEL[0], HINGE[0]), (FENDER, HINGE[1]))                 # noqa: E731  (its upper face)
DRIVER, GUNNER = -505.0, 620.0                           # the driver's visor, the ball mount
MG = (600.0, 1382.0, 1700.0)
# ---- the turret ------------------------------------------------------------------------------------------------
AXIS = 358.0
GUN = (0.0, 1820.0, 1099.0)                              # the trunnions
LEAN = 0.425                                             # the walls lean in by so much for each mm of height
ROOF, LOW = 2100.0, 1545.0
WIDE = 300.0                                             # the walls bend here, at the doors' front edge
roof_y = lambda z: ROOF - max(0.0, z - WIDE) * 0.069     # noqa: E731
SHIELD = 700.0                                           # half the mantlet's width
CUPOLA = (0.0, -250.0)
LONG = 3500.0, 2600.0                                    # the muzzles of the L/60 and of the L/42 gun
# ---- the running gear: X from the middle -------------------------------------------------------------------------
WHEEL, SPROCKET, IDLER, ROLLER = 260.0, 416.0, 340.0, 155.0
TRACK = 1045.0, 1445.0
MIDDLE = 1245.0
ROLLERS = {1: (1500.0, 170.0, -830.0), -1: (1412.0, 142.0, -902.0)}, 923.0      # the return rollers: Z from the front, right and left, and Y
FIRST, STEP, SHIFT = 1520.0, 572.0, 123.0                # as the Ausf. E's
AXLE = 408.0
IDLE = -1985.0                                           # the idler's Z: 11 cm further ahead than the game's
DROP = {0: 0.050, 1: 0.131, 2: 0.136, 3: 0.140, 4: 0.146, 5: 0.150, 6: 0.155, 7: 0.050}


def _turret():
    """The corners of the turret's right hand side: {name: (X, Y, Z)}."""
    up = LEAN * (ROOF - LOW)
    q = {'wide low': (950.0, LOW, WIDE), 'wide top': (950.0 - up, ROOF, WIDE), 'side low': (950.0, LOW, 835.0), 'back low': (752.0, LOW, -455.0), 'back top': (752.0 - up, ROOF, -425.0),
         'front mid': (950.0 - LEAN * 200, 1745.0, 1145.0), 'front low': (775.0, LOW, 1145.0)}
    y = roof_y(1088.0)
    q['front top'] = (950.0 - LEAN * (y - LOW), y, 1088.0)
    q['rear low'] = (430.0, LOW, -505.0)                 # (the rear wall is bowed a little)
    q['rear top'] = (300.0, ROOF, -462.0)
    return {k: a_(v, float) for k, v in q.items()}


CORNER = _turret()


def turret_plate(name, k=1):
    """A wall of the turret as a Plate, k 1 right, -1 left: 'front', 'door' or 'back'."""
    names = {'front': ('wide low', 'wide top', 'side low'), 'door': ('wide low', 'back low', 'wide top'), 'back': ('back low', 'rear low', 'back top')}[name]
    P = [CORNER[n] * (k, 1, 1) for n in names]
    return Plate(P, sum(P) / len(P) + (k * 900.0, 0, -4000.0 if name == 'back' else 0))


# their surfaces are cut open at every bend: a piece over several of them would be stretched
PLATES = ('upper', 'tub', 'overhang', 'strip', 'walls', 'bin', 'binlid', 'cheeks', 'housing', 'shield', 'plate', 'door', 'visor', 'visorblock', 'flap', 'port', 'covers', 'coverskirts', 'hoods', 'airboxes',
          'fender', 'flaps', 'lip', 'cans', 'case', 'caselid', 'rack', 'racklid', 'hitch', 'arms', 'bumps', 'buffers', 'noserack', 'inner')


def text(lv, kind=''):
    """The whole tank at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/panzer3j_source.py, level %d%s' % (L, ', ' + kind if kind else ''), 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        for x in e:                                      # (each solid by itself: plates that touch along an edge are not to be joined)
            i = count[name] = count.get(name, -1) + 1
            out.append('%s_%d = (%s) | unwrap(angle=%d) | mat("%s",color=%s,roughness=0.7)' % (name, i, x, 40 if name.split('__')[1] in PLATES else 61, mat, MATS[mat]))

    from panzer3j_parts import front, hull, rear, stowage, turret, gear
    for how in (hull, front, rear, stowage, turret, gear):
        how(sys.modules[__name__], L, part, kind)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['panzer3j_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'Panzer3J_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1]), (sys.argv[3:] or [''])[0]))
