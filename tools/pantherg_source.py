"""The shape of the Panzerkampfwagen V "Panther" Ausf. G, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/pantherg_source.py LEVEL DIR        writes DIR/PantherG_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_pantherg.py calls text(LEVEL) and does the rest.

The axes and the measures are those of panther_source.py (the Ausf. A): turret, gun, glacis, rear plate, running gear and tracks are the same. Here is what the Ausf. G has of its own: the hull's sides,
one plate each at 29 degrees whose lower edge falls in a straight line to the rear. The plate is flat, so the roof is narrower behind than in front.

What it is measured from: photographs of the one in Bovington from four sides. The places of the cameras were solved from the wheels, the turret (which is turned there) and the glacis, whose measures
the Ausf. A has. The skirt that hangs there came out at 1290 by 640 mm; one that was dug up measures 1250 by 625.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citroen_source as c              # noqa: E402
import panther_source as base           # noqa: E402
from panther_source import *            # noqa: E402,F401,F403
from panther_source import AXIS, BROW, GLACIS, MATS, MG, ROOF, SHIFT, DOWN, WHEELS, Plate, f, glacis_z, hull_of, np, rear_z, tan      # noqa: E402,F401

LEAN_SIDE = 29.0
WIDE = 1605.0                                            # half the width at the lower edge, everywhere
SILL = (glacis_z(1480.0), 1480.0), (rear_z(1290.0), 1290.0)      # Z, Y of that edge's ends
sill_y = lambda z: np.interp(z, (SILL[1][0], SILL[0][0]), (SILL[1][1], SILL[0][1]))      # noqa: E731
side_x = lambda y, z: WIDE - (y - sill_y(z)) * tan(LEAN_SIDE)      # noqa: E731
top_x = lambda z: side_x(ROOF, z)                        # noqa: E731
TOP = float(top_x(BROW))                                 # in front; behind it is 105 mm less
SIDE = {k: Plate([(k * top_x(1800), ROOF, 1800), (k * top_x(-3000), ROOF, -3000), (k * WIDE, sill_y(0), 0)], (k * 4000, 2500, 0)) for k in (1, -1)}
LEDGE = 1546.0, 1668.0, (2330.0, -2760.0)                # the shelf along the side: its height, its outer edge, Z from and to
SKIRTS = 1250.0, 625.0, 2300.0                           # one plate's length and height, where the first one begins
LOST = {(-1, 3), (1, 1)}                                 # the two that are gone: side, number from the front
GUARDS = {'Box09': (-600.0, 1800.0, 0.0), 'Box10': (890.0, 1775.0, 30.0)}      # the periscopes: the driver's own turns, under a hood; the other man's looks aside
MUFFLERS = {1: 365.0, -1: -365.0}
ZIMMERIT = False
PLATES = base.PLATES + ('ledge', 'skirts', 'ends', 'casing', 'rearbox')


def text(lv, kind=''):
    """The whole tank at a level as Sculta's text."""
    L = c._STATE['L'] = lv
    c._STATE['corner'] = (3, 2, 1, 1)[L]
    out = ['# Written by tools/pantherg_source.py, level %d' % L, 'units("mm")', 'smooth(40)']
    count = {}

    def part(name, mat, *e, last=3, first=0):
        if not first <= L <= last:
            return
        frame, piece = name.split('__')
        for x in e:                                      # (each solid by itself, as in panther_source.py)
            i = count[name] = count.get(name, -1) + 1
            x = '(%s)' % x if frame in WHEELS else '((%s) | move(%s,0,%s))' % (x, f(SHIFT), f(-DOWN))
            out.append('%s_%d = %s | unwrap(angle=%d) | mat("%s",color=%s,roughness=0.7)' % (name, i, x, 40 if piece in PLATES else 61, mat, MATS[mat]))

    import pantherg_parts as plan
    for how in (plan.hull, plan.front, plan.deck, plan.rear, plan.stowage, plan.turret, plan.gear):
        how(sys.modules[__name__], L, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.modules['pantherg_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'PantherG_%s.sculta' % sys.argv[1]), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1])))
