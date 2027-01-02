"""The shape of the Moto Guzzi Trialce, the Italian army's motor tricycle, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/trialce_source.py LEVEL DIR        writes DIR/Trialce_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_trialce.py calls text(LEVEL) and does the rest. The parts are in trialce_parts.py; the helpers are citroen_source.py's.

Millimetres; X to the right, Y up FROM THE GROUND with the vehicle at rest, Z ahead; X 0 is the middle. text() lowers everything by DROP, for the file has the wheels pushed right up
into their springs: there they stand on Y 0, and the ground at rest is at -DROP. A part is named <frame of the model>__<part>; the frames are those of the game's motorcycle, la_BmwR75.

The real one: 1880 mm between the axles, 1120 between the rear wheels. This one is 8 % larger, as the game's motorcycle is: the rider sits and holds the handlebar in fixed places.
For his boots the saddle stands 9 cm farther back than in the real one, the shields a little farther ahead.
"""
import os
import sys

import numpy as np

import citroen_source as cs
from citroen_source import box, cutter, cutter_end, cutter_top, even, f, pt, pts, rod, rounded, seg, sheet, smooth, spline, turned      # noqa: F401

DROP = 80.0
TYRE = 336.0
RAKE = np.radians(25.0)
UP, AHEAD = np.array((0, np.cos(RAKE), -np.sin(RAKE))), np.array((0, np.sin(RAKE), np.cos(RAKE)))      # along the steering axis; out of it
REST = {'front': DROP / np.cos(RAKE), 'rear': DROP}     # from the file's place of a wheel to the one at rest, along its spring
FRONT = np.array((0.0, TYRE, 1080.0))
REAR = np.array((605.0, TYRE, -950.0))                  # the right one
AXIS = -68.0                                            # the steering axis is this far behind the front axle
SEAT = np.array((0.0, 730.0, -20.0))                    # the rider's frame, and the two on the bench
BENCH = np.array((252.0, 712.0, -945.0))
SPRING = (590.0, 762.0, 36.0, 42.0)                     # the fork's two springs: from, to (up along the axis from the axle), how far aside, how far ahead
PANEL, CHEEK = -265.0, -545.0                           # the board behind the rider; where the seat's sides begin
SIDE = 500.0                                            # half the body's width
STERN = -1450.0


def fork(t, x=0.0, ahead=0.0):
    """A place on the fork: t up along the steering axis from the axle, x to the right, `ahead` of the axle's line."""
    return FRONT + UP * t + AHEAD * ahead + np.array((x, 0, 0))


def lin(x, *P):
    """Straight from point to point."""
    P = sorted(P)
    return np.interp(np.asarray(x, float), [p[0] for p in P], [p[1] for p in P])


def around(axle, r, angle, x=0.0):
    """A place around a wheel: `angle` in degrees from straight ahead, up and over."""
    t = np.radians(angle)
    return np.array((axle[0] + x, axle[1] + r * np.sin(t), axle[2] + r * np.cos(t)))


def shield(y):
    """Z of a leg shield's inner edge at the height y."""
    return float(lin(y, (232, 640), (300, 672), (420, 690), (600, 700), (900, 716)))


# a leg shield from its inner edge outwards: X, how far behind the inner edge
SHIELD = [(72, 0), (110, -4), (160, -14), (210, -30), (250, -50), (282, -74), (306, -104), (318, -134), (320, -152)]
# the rear mudguard from its front edge over the wheel to its rear edge: Z from the axle, Y
GUARD = [(405, 372), (408, 470), (400, 580), (366, 690), (300, 782), (205, 846), (95, 878), (-20, 884), (-140, 868), (-250, 818), (-345, 738), (-412, 630), (-446, 500), (-456, 340)]
# the seat's side: Z, Y; the corners' radii
WALL = [(CHEEK, 226), (CHEEK, 872), (-905, 884), (-1040, 912), (-1095, 1128), (STERN, 1128), (STERN, 470), (-1290, 420), (-640, 420), (-640, 226)], (4, 62, 60, 90, 60, 10, 20, 40, 20, 4)
TANK = [(178, 0, 30, 742, 700, 2.0), (200, 0, 62, 770, 682, 2.2), (260, 0, 96, 802, 662, 2.4), (340, 0, 122, 838, 648, 2.5), (430, 0, 140, 874, 640, 2.6), (520, 0, 148, 900, 642, 2.6), (600, 0, 142, 910, 660, 2.6),
        (655, 0, 122, 906, 694, 2.5), (690, 0, 88, 890, 738, 2.3), (704, 0, 34, 856, 786, 2.1)]        # Z, X, half width, top, bottom, squareness

MATS = {'Paint': (0.45, 0.38, 0.24), 'Engine': (0.35, 0.35, 0.34), 'Inside': (0.4, 0.34, 0.22), 'Chassis': (0.25, 0.22, 0.15), 'Chrome': (0.4, 0.4, 0.4), 'Rubber': (0.03, 0.03, 0.03),
        'Black': (0.02, 0.02, 0.02), 'Lens': (0.7, 0.7, 0.6), 'Red': (0.35, 0.02, 0.02), 'Seat': (0.03, 0.03, 0.03), 'Plate': (0.7, 0.7, 0.65), 'Steel': (0.2, 0.2, 0.2), 'Rust': (0.13, 0.08, 0.05),
        'Grip': (0.65, 0.63, 0.57)}
LOCAL = ('WHEEL', 'COIL')                               # built about their own middle


def text(level, gun=False):
    """The whole vehicle at a level as Sculta's text."""
    L = cs._STATE['L'] = level
    cs._STATE['corner'] = (4, 2, 1, 0)[L]
    out = ['# Written by tools/trialce_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
           'def side(p,y0,y1) = extrude2d(p,-y1,-y0) | rot(90,0,0)', 'def yz(p,x0,x1) = extrude2d(p,x0,x1) | rot(90,0,90)']

    def let(name, e):
        out.append('%s = %s' % (name, e))

    def part(name, mat, *e, last=3, first=0):
        """A part of all the expressions e, for the levels first to last."""
        if not first <= L <= last:
            return
        e = [x for x in e if x]
        q = '(%s)' % e[0] if len(e) == 1 else '[' + ','.join(e) + ']'
        low = '' if name.split('__')[0] in LOCAL else ' | move(0,0,%s)' % f(-DROP)
        out.append('%s = %s%s%s | mat("%s",color=%s,roughness=0.7)' % (name, q, low, '' if name in PLAIN else ' | unwrap()', mat, MATS[mat]))

    from trialce_parts import PLAIN, parts
    parts(sys.modules[__name__], L, let, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['trialce_source'] = sys.modules['__main__']
    with open(os.path.join(sys.argv[2], 'Trialce_%d.sculta' % int(sys.argv[1])), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(int(sys.argv[1])))
