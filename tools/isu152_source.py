"""The shape of the ISU-152 of 1943/44, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/isu152_source.py LEVEL DIR        writes DIR/ISU152_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_isu152.py calls text(LEVEL) and does the rest.

Millimetres; X is to the vehicle's right, Y up, Z ahead, as in the game. Heights here are ABOVE THE GROUND, and Z counts from the middle of the six road wheels: `part` puts everything DOWN mm lower and
SHIFT mm along, where the game's vehicle stands. Only the wheels are written about their axles, X from the vehicle's middle. A part is named <frame of the game>__<part>.

What it is measured from: four photographs of the vehicle in Saint Petersburg's artillery museum. The places of the cameras and the corners of the plates were solved together, with the road wheels
(55 cm) and the width over the tracks (3.07 m) as the scale. It comes out 6.77 m long, 9.18 m with the gun, as the books say. The gun stands raised there, by 18.5 degrees; here it is level.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402
from panzer3_source import BOTH, MATS, Plate, a_, box, circle, f, mirrored, pt, rect, rod, solid, tan, turned      # noqa: E402,F401
from panzer4g_source import hull_of     # noqa: E402,F401

DOWN, GROUND = 80.0, 105.0                               # the game's belt is 10 cm thick, the real one half of that: the wheels go up by 25 mm against the ground, and the hull with them
SHIFT = -520.0                                           # the road wheels' middle; the centre of mass is 5 cm ahead of it, so the vehicle stands level
# ---- the hull -------------------------------------------------------------------------------------------------
ROOF, FENDER, DECK, FLOOR = 2230.0, 1230.0, 1588.0, 395.0
TUB = 800.0                                              # half the width of the hull between the tracks
NOSE = (3430.0, 871.0)                                   # Z, Y
CHIN = (3135.0, FLOOR)
GLACIS_TOP = (2598.0, 1230.0)                            # where the glacis would meet the fenders' height
STERN = (-2503.0, DECK)                                  # the sloping rear plate's upper edge, and its lower one
TAIL = (-3338.0, 865.0)
HEEL = (-3300.0, FLOOR)
OUTER = 1535.0
WING = ((-2962.0, FENDER), (2820.0, FENDER), (3060.0, 1215.0), (3240.0, 1150.0), (3400.0, 1062.0), (3520.0, 985.0), (3600.0, 922.0))      # the fender from the side; behind it goes down with the rear plate
glacis_y = lambda z: np.interp(z, (GLACIS_TOP[0], NOSE[0]), (GLACIS_TOP[1], NOSE[1]))      # noqa: E731
front_z = lambda y: 2185.0 + (ROOF - y) * 0.485          # noqa: E731  (the casemate's front plate, 26 degrees)
rear_z = lambda y: -321.0 - (ROOF - y) * 0.099           # noqa: E731
stern_z = lambda y: STERN[0] + (DECK - y) * (TAIL[0] - STERN[0]) / (DECK - TAIL[1])        # noqa: E731
deck_x = lambda y: 1113.0 + (DECK - y) * 0.40            # noqa: E731  (the engine's sides)
# the casemate's corners on the right: front, the joint of the two side plates, rear; above and below
A1, A0 = a_((1037.0, ROOF, front_z(ROOF))), a_((1130.0, FENDER, front_z(FENDER)))
B0 = a_((1495.0, FENDER, 1575.0))
_n = np.cross(A0 - A1, B0 - A1)
B1 = a_((A1[0] - _n[2] * (1515.0 - A1[2]) / _n[0], ROOF, 1515.0))
C1 = a_((1005.0, ROOF, rear_z(ROOF)))
_n = np.cross(B0 - B1, C1 - B1)
C0 = a_((B1[0] - (_n[1] * (FENDER - ROOF) + _n[2] * (rear_z(FENDER) - B1[2])) / _n[0], FENDER, rear_z(FENDER)))
VISOR = (-477.0, 1380.0)                                 # the driver's flap: X, Y
# ---- the gun ---------------------------------------------------------------------------------------------------
GUN = (250.0, 1800.0, 3150.0)                            # its axis, and where it turns up and down
MUZZLE = 5838.0
SIGHT = (62.0, 1960.0)                                   # the hole of the telescope
MASK = 437.0                                             # half the shield's width
# ---- the running gear: X from the middle; heights of the axles above the ground -------------------------------------
WHEEL, SPROCKET, IDLER, ROLLER = 275.0, 372.0, 275.0, 165.0
TRACK = 888.0, 1538.0
MIDDLE = 1213.0
ROAD = (2252.0, 1337.0, 422.0, -493.0, -1408.0, -2110.0)      # the last gap is the smaller one
AXLE = 100.0 + WHEEL
FRONT, DRIVE = (3236.0, 692.0), (-2697.0, 690.0)         # Z, Y of the idler, ahead, and of the sprocket, behind
ROLLERS = (1853.0, -10.0, -1775.0), 797.0
LAST = 7
# How far the wheels hang below their places in the model on their springs, by the mission's driving values: 46 t on twelve springs of 350 kN/m with 25 cm of way
DROP = {0: 0.050, 7: 0.050, **{i: 0.143 for i in range(1, 7)}}


def place(i):
    """Z, Y (mm) where axle i is in the MODEL, from the game's zero."""
    if i in (0, LAST):
        z, y = FRONT if i == 0 else DRIVE
        return z + SHIFT, y - DOWN + 1000 * DROP[i]
    return ROAD[i - 1] + SHIFT, AXLE - GROUND + 1000 * DROP[i]


FACE = Plate([(-1000, FENDER, front_z(FENDER)), (1000, FENDER, front_z(FENDER)), (0, ROOF, front_z(ROOF))], (0, 2000, 6000))
BACK = Plate([(-1000, FENDER, rear_z(FENDER)), (1000, FENDER, rear_z(FENDER)), (0, ROOF, rear_z(ROOF))], (0, 2000, -6000))
CORNER = {k: Plate([p * (k, 1, 1) for p in (A0, A1, B0)], (k * 5000, 2000, 4000)) for k in (1, -1)}
SIDE = {k: Plate([p * (k, 1, 1) for p in (B0, B1, C1)], (k * 5000, 2000, 0)) for k in (1, -1)}
GLACIS = Plate([(-700, glacis_y(2700), 2700), (700, glacis_y(2700), 2700), (0, *NOSE[::-1])], (0, 5000, 4000))
LOWER = Plate([(-700, *NOSE[::-1]), (700, *NOSE[::-1]), (0, *CHIN[::-1])], (0, 300, 9000))
STERNPLATE = Plate([(-700, *STERN[::-1]), (700, *STERN[::-1]), (0, *TAIL[::-1])], (0, 4000, -6000))

# their surfaces are cut open at every bend: a piece over several of them would be stretched
PLATES = ('casemate', 'tub', 'engine', 'wing', 'flap', 'sternplate', 'sterncover', 'box', 'lid', 'sheet', 'deckhatch', 'roofhatch', 'rearhatch', 'beam', 'hood', 'louvres', 'frames', 'bin')
WHEELS = ('ROA', 'SPR', 'IDL')


def text(lv, kind=''):
    """The whole vehicle at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/isu152_source.py, level %d' % L, 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        frame, piece = name.split('__')
        for x in e:                                      # (each solid by itself: plates that touch along an edge are not to be joined)
            i = count[name] = count.get(name, -1) + 1
            x = '(%s)' % x if frame in WHEELS else '((%s) | move(%s,0,%s))' % (x, f(SHIFT), f(-DOWN))
            out.append('%s_%d = %s | unwrap(angle=%d) | mat("%s",color=%s,roughness=0.7)' % (name, i, x, 40 if piece in PLATES else 61, mat, MATS[mat]))

    from isu152_parts import bow, casemate, engine, gear, gun, hull, roof
    for how in (hull, bow, casemate, roof, engine, gun, gear):
        how(sys.modules[__name__], L, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['isu152_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'ISU152_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1])))
