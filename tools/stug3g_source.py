"""The shape of the Sturmgeschuetz III Ausf. G, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/stug3g_source.py LEVEL DIR [skirts]        writes DIR/StuG3G_LEVEL.sculta

LEVEL is 0 (near) to 3 (far); without a word more it is the one of the winter of 1942 with the welded mantlet and plates bolted to its nose, `skirts` the one of 1944 with the cast mantlet,
Zimmerit and side skirts. tools/build_stug3g.py calls text(LEVEL, KIND) and does the rest.

Millimetres; X is to the vehicle's right, Y up, Z ahead, as in the game. The hull under the casemate, the engine deck and the running gear are those of the Panzer III Ausf. J
(panzer3j_source.py, panzer3j_parts.py), which the real one was built on; here are the casemate, the gun and the roof. A height above the ground is Y + 96, as there.

What it is measured from: photographs of the ones in Zadorozhny, in Finland (Ps. 531-8), Bovington ("802") and Fort Benning. The places of the cameras were solved from the wheels, the hull's corners
and the return rollers, whose places the Ausf. J has; the casemate's corners came out of two photographs each, to about 3 cm. The gun stands 14 cm to the right of the middle.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402
import panzer3j_source as base          # noqa: E402
from panzer3j_source import *           # noqa: E402,F401,F403
from panzer3j_source import FOOT, MATS, a_, hull_of, np, tan        # noqa: E402

HINGE, TIP = (2545.0, 1208.0), (2678.0, 1082.0)          # the front fender's flap is shorter than the tank's
fender_y = lambda z: 14 + np.interp(z, (LEVEL[0], HINGE[0]), (FENDER, HINGE[1]))                 # noqa: E731  (its upper face)

# ---- the casemate ----------------------------------------------------------------------------------------------
FACE = (1700.0, 1243.0)                                  # Z, Y of the foot of the front plates; they lean back
LEAN = 14.0
face_z = lambda y: FACE[0] - (y - FACE[1]) * tan(LEAN)   # noqa: E731
PLATE = 1558.0                                           # the front plates' upper edge
BAY = (-165.0, 448.0)                                    # the gun's room between the two front plates, across
BROW = (1040.0, 1928.0)                                  # Z, Y of the roof's front edge; from the front plates' upper edge up to it runs the sloping plate
RIDGE = 430.0                                            # the roof is level between -RIDGE and RIDGE and falls to both sides
CREST, STERN = 1972.0, -560.0                            # its height at the rear wall, the upper edge of that
EAVE = (1180.0, 1822.0)                                  # X, Y of the sides' upper edge
SILL = (1296.0, 1250.0)                                  # and of their foot on the fender
SIDE = ((1375.0, 905.0), (-650.0, -545.0))               # Z of the side plates' front and rear edge: at the foot, at the eave
ridge_y = lambda z: BROW[1] + (BROW[0] - z) / (BROW[0] - STERN) * (CREST - BROW[1])      # noqa: E731


def roof_y(x, z=0.0):
    """The roof's height at a place."""
    k = np.clip((abs(x) - RIDGE) / (EAVE[0] - RIDGE), 0, 1)
    return ridge_y(z) * (1 - k) + EAVE[1] * k


side_x = lambda y: np.interp(y, (SILL[1], EAVE[1]), (SILL[0], EAVE[0]))         # noqa: E731
DRIVER = -560.0                                          # the driver's visor
GUN = (140.0, 1570.0, 1180.0)                            # the trunnions
MUZZLE = 3985.0
CUPOLA = (-505.0, -40.0)
SHIELD = (545.0, 330.0)                                  # the loader's machine gun and its shield: X, Z
MG = (545.0, 2190.0, 330.0)
SIGHT = (-330.0, 690.0)                                  # the opening in the roof for the gunner's sight
LOADER = (545.0, 20.0)                                   # the loader's hatch: X, Z of its middle

PLATES = base.PLATES + ('box', 'body', 'brow', 'face', 'facebolted', 'slope', 'bay', 'noseplate', 'glacisplate', 'mantlet', 'guard', 'loader', 'skirts', 'sight', 'visorbar', 'roofplate', 'stepbox', 'bearers', 'deflector')


def text(lv, kind=''):
    """The whole vehicle at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/stug3g_source.py, level %d%s' % (L, ', ' + kind if kind else ''), 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        for x in e:                                      # (each solid by itself: plates that touch along an edge are not to be joined)
            i = count[name] = count.get(name, -1) + 1
            out.append('%s_%d = (%s) | unwrap(angle=%d) | mat("%s",color=%s,roughness=0.7)' % (name, i, x, 40 if name.split('__')[1] in PLATES else 61, mat, MATS[mat]))

    from stug3g_parts import casemate, front, gear, gun, hull, rear, roof, skirts, stowage
    for how in (hull, front, casemate, roof, gun, rear, stowage, skirts, gear):
        how(sys.modules[__name__], L, part, kind)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['stug3g_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'StuG3G_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1]), (sys.argv[3:] or [''])[0]))
