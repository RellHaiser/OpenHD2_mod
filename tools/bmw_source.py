"""The shape of the BMW R 75, the German army's heavy motorcycle with a driven sidecar, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/bmw_source.py LEVEL DIR        writes DIR/BMW_R75_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_bmw.py calls text(LEVEL) and does the rest. The parts are in bmw_parts.py; the helpers are citroen_source.py's.

Millimetres; X to the right, Y up, Z ahead, as in the game's la_BmwR75: X 0 is between motorcycle and sidecar. A part is named <frame of the game>__<part>.
Everything stands here as it does in the game at rest. That is not how the file has it: there the wheels are pushed right up into their springs (REST says how far). The
game's motorcycle is longer than the real one (1.66 m between the axles instead of 1.44) and about 8 % larger; its rider sits and holds the handlebar in fixed
places, so this one is as large.
"""
import os
import sys

import numpy as np

import citroen_source as cs
from citroen_source import (box, cutter, cutter_end, even, f, net, outline, pt, pts, pushed, rod, rounded, seg, sheet, smooth, spline, strip, turned)      # noqa: F401

BX = -553.0                              # the motorcycle's middle
CX = 96.0                                # the sidecar's
REST = {'front': 91.0, 'rear': 84.0, 'side': 93.0}         # from the file's place of a wheel to the one at rest, along its spring
TYRE = 336.0
UP, AHEAD = np.array((0, 0.866025, -0.5)), np.array((0, 0.5, 0.866025))            # along the front fork; out of it
FRONT = np.array((BX, 336.0, 952.0)) - UP * REST['front']
REAR = np.array((BX, 336.0 - REST['rear'], -658.0))
SIDE = np.array((545.0, 336.0 - REST['side'], -658.0))
HEAD = -110.0                            # the steering axis is this far behind the fork's legs
LEG = 100.0                              # and they stand this far to the sides
SLIDER, COVER = 220.0, 440.0             # where the rubber gaiters begin and end, up along the leg from the wheel's axle


def fork(t, x=0.0, ahead=0.0):
    """A place on the fork: t up along the legs from the axle, x to the right, `ahead` of the legs."""
    return FRONT + UP * t + AHEAD * ahead + np.array((x, 0, 0))


def lin(x, *P):
    """Straight from point to point."""
    P = sorted(P)
    return np.interp(np.asarray(x, float), [p[0] for p in P], [p[1] for p in P])


def curve(P):
    """A smooth line y(z) through the points P (z, y)."""
    P = sorted(P)
    return lambda z: float(smooth([z], [p[0] for p in P], [p[1] for p in P])[0])


def around(axle, r, angle, x=0.0):
    """A place around a wheel: `angle` in degrees from straight ahead, up and over."""
    t = np.radians(angle)
    return np.array((axle[0] + x, axle[1] + r * np.sin(t), axle[2] + r * np.cos(t)))


# ---- the sidecar: its outline from the side as (Z, Y), its width
COWL = 250.0
NOSE = [(COWL, 716), (345, 718), (470, 700), (590, 660), (690, 602), (765, 528), (802, 448), (796, 376), (748, 316), (660, 274), (540, 252), (400, 246), (COWL, 244)]
STERN = [(-458, 806), (-700, 750), (-930, 696), (-1110, 654), (-1158, 634), (-1180, 596), (-1186, 540), (-1186, 380), (-1178, 318), (-1150, 272), (-1100, 250), (-1020, 244), (-458, 244)]
OPEN = {1: [(-458, 806), (-420, 794), (-372, 742), (-324, 636), (-270, 536), (-196, 488), (-90, 472), (20, 474), (92, 500), (138, 566), (170, 650), (204, 704), (COWL, 716)],
        -1: [(-458, 806), (-416, 792), (-366, 748), (-316, 690), (-256, 646), (-170, 622), (-40, 612), (80, 614), (140, 636), (180, 676), (212, 706), (COWL, 716)]}


def half(z):
    """Half the sidecar's width."""
    return lin(z, (-1190, 268), (-1000, 276), (COWL, 276), (560, 262), (800, 236))


MATS = {'Paint': (0.05, 0.055, 0.05), 'Engine': (0.35, 0.35, 0.34), 'Inside': (0.06, 0.06, 0.055), 'Wood': (0.16, 0.12, 0.07), 'Chassis': (0.03, 0.03, 0.03),
        'Chrome': (0.4, 0.4, 0.4), 'Rubber': (0.03, 0.03, 0.03), 'Black': (0.015, 0.015, 0.015), 'Lens': (0.7, 0.7, 0.6), 'Red': (0.35, 0.02, 0.02),
        'Seat': (0.025, 0.025, 0.025), 'Plate': (0.6, 0.6, 0.55), 'Steel': (0.2, 0.2, 0.2), 'Rust': (0.15, 0.08, 0.05), 'Dial': (0.02, 0.02, 0.02)}


def text(level):
    """The whole motorcycle at a level as Sculta's text."""
    L = cs._STATE['L'] = level
    cs._STATE['corner'] = (4, 2, 1, 0)[L]
    out = ['# Written by tools/bmw_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
           'def side(p,y0,y1) = extrude2d(p,-y1,-y0) | rot(90,0,0)', 'def yz(p,x0,x1) = extrude2d(p,x0,x1) | rot(90,0,90)']

    def let(name, e):
        out.append('%s = %s' % (name, e))

    def part(name, mat, *e, last=3, first=0):
        """A part of all the expressions e, for the levels first to last."""
        if not first <= L <= last:
            return
        e = [x for x in e if x]
        q = '(%s)' % e[0] if len(e) == 1 else '[' + ','.join(e) + ']'
        out.append('%s = %s%s | mat("%s",color=%s,roughness=0.7)' % (name, q, '' if name in PLAIN else ' | unwrap()', mat, MATS[mat]))

    from bmw_parts import PLAIN, parts
    parts(sys.modules[__name__], L, let, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['bmw_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'BMW_R75_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
