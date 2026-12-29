"""The shape of the Volkswagen Typ 82 (Kfz. 1), the German army's Kuebelwagen, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/kuebel_source.py LEVEL DIR        writes DIR/Kuebelwagen_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_kuebel.py calls text(LEVEL) and does the rest. The parts are in kuebel_parts.py.

The real car is folded from flat sheets, stiffened by pressed ribs. So the body is made of plain nets between the lines below, and each rib is a part of its own that
lies on them; only wings, canvas and cushions are curved. The helpers are citroen_source.py's.

Millimetres; here X is to the car's right, Y up, Z ahead, X 0 the middle. A part is named <frame of the game>__<part>, after the frames of la_kubelEv.
Doors, seats, wheels, windscreen and controls are where the game's Kuebelwagens have them (their wheelbase is 8 % too long). The tops, up and folded, are both in here;
build_kuebel.py takes what a car has.
"""
import os
import sys

import numpy as np

import citroen_source as cs
from citroen_source import (box, cutter, cutter_end, even, f, net, outline, pt, pts, pushed, rod, rounded, seg, sheet, smooth, spline, strip, turned)      # noqa: F401

WAIST = 1002.0                           # the body's upper edge
NOSE, COWL, DECK, TAIL = 1842.0, 870.0, -1500.0, -1878.0
FRONT_AXLE, REAR_AXLE, HUB = 1340.0, -1258.0, 371.5
RIBS = (930, 825, 720, 615, 510)         # the heights of the ribs along the sides


def lin(x, *P):
    """Straight from point to point."""
    P = sorted(P)
    return np.interp(np.asarray(x, float), [p[0] for p in P], [p[1] for p in P])


def hx(z):
    """Half the body's width."""
    return lin(z, (TAIL, 568), (-1030, 590), (COWL, 590), (NOSE, 512))


def top(z):
    """The upper edge of the side: up the bonnet, along the doors, down the engine's lid."""
    return lin(z, (TAIL, 585), (DECK, WAIST), (COWL, WAIST), (NOSE, 692))


def bottom(z):
    return lin(z, (TAIL, 470), (-1640, 330), (-1450, 228), (800, 228), (1000, 345), (1250, 430), (NOSE, 505))


SLOPE = (WAIST - 692) / (NOSE - COWL)
UP = np.array((0, 1, SLOPE)) / np.hypot(1, SLOPE)          # out of the bonnet


def bonnet(x, z, out=0.0):
    """On the bonnet, `out` above it."""
    x = np.asarray(x, float)
    y = float(top(z)) + 14 * (1 - (x / hx(z)) ** 2)
    return np.array((x, y, z)) + UP * out


_e = np.array((0, 585 - WAIST, TAIL - DECK))
LONG = float(np.linalg.norm(_e))                           # of the sloping rear
DOWN = _e / LONG
BACK = np.array((0, -DOWN[2], DOWN[1]))                    # out of it


def rear(x, v, out=0.0):
    """On the sloping rear: x across, v down from its upper edge."""
    return np.array((x, WAIST, DECK)) + DOWN * v + BACK * out


# ---- the windscreen: its plane from the foot up
FOOT, HEAD = np.array((0, 1010.0, 807.0)), np.array((0, 1434.0, 537.0))
RISE = (HEAD - FOOT) / np.linalg.norm(HEAD - FOOT)
AHEAD = np.array((0, -RISE[2], RISE[1]))
TALL = float(np.linalg.norm(HEAD - FOOT))


def screen(x, v, out=0.0):
    return np.array((x, 0, 0)) + FOOT + RISE * v + AHEAD * out


# ---- the wings, as nets (Z, X, Y) for the right hand side: from the outer lip over the crown to the body
def arch(axle, outer, way):
    """way: the angle (from straight ahead up and over) and how far the crown is from the wheel's axis there."""
    rows = []
    for t, r in way:
        t = np.radians(t)
        row = []
        for d, x in ((-30, outer - 7), (-8, outer), (8, outer - 9), (15, outer - 34), (17, outer - 100), (17, outer - 175)):
            row.append((axle + (r + d - 17) * np.cos(t), x, HUB + (r + d - 17) * np.sin(t)))
        z, y = axle + r * np.cos(t), HUB + r * np.sin(t)
        row.append((z, float(hx(z)) - 4, y))
        rows.append(row)
    return rows


FRONT = arch(FRONT_AXLE, 874, ((15, 474), (27, 456), (45, 436), (67, 421), (90, 416), (112, 421), (134, 436), (154, 461), (173, 497), (192, 546)))
REAR = arch(REAR_AXLE, 834, ((-18, 482), (-2, 456), (18, 434), (40, 416), (65, 404), (90, 401), (115, 404), (138, 417), (158, 442), (175, 488)))

# ---- windows of the doors with side curtains, from the side (Z, Y)
CURTAIN = {'F': [(27, 1006), (27, 1416), (528, 1416), (782, 1006)], 'R': [(-742, 1006), (-580, 1408), (18, 1416), (18, 1006)]}

# ---- the canvas top
ROOF = ((575, 1448), (420, 1466), (150, 1504), (-150, 1538), (-330, 1530), (-560, 1534), (-800, 1530), (-1050, 1503), (-1290, 1468))
BOWS = (-150, -800, -1262)
CORNER = -800.0                          # behind this the rows lean back with the rear


def roof(z):
    return float(smooth([z], [p[0] for p in ROOF], [p[1] for p in ROOF])[0])


def hem(z):
    """The lower edge: a strip over the doors, then down their slanting frames to the body."""
    return float(lin(z, (600, 1376), (400, 1398), (-540, 1400), (-556, 1396), (-726, 984), (-2000, 984)))


def lean(y):
    """z of the rear end at height y."""
    return float(lin(y, (984, -1548), (1040, -1528), (1440, -1306), (1500, -1282)))


def hoop(z, n, inset=0.0, low=None):
    """Half the canvas across at z, from the hem to the middle: points (x, y)."""
    yt = roof(z)
    h = np.linspace(984, yt - 150, 40)
    wall = np.stack((607 - 20 * ((h - 984) / 420) ** 1.5, h), 1)
    a = np.linspace(0, np.pi / 2, 70)[1:]
    w = wall[-1, 0]
    over = np.stack((w * np.cos(a).clip(0) ** (2 / 6.0), yt - 150 + 134 * np.sin(a) ** (2 / 6.0)), 1)
    over[:, 1] += 16 * (1 - (over[:, 0] / w) ** 2)
    q = np.vstack((wall, over))
    low = hem(z) if low is None else low
    k = np.interp(low, q[:130, 1], np.arange(len(q))[:130]) if low < q[:, 1].max() else 0
    i = int(np.ceil(k + 1e-6))
    q = np.vstack(([[np.interp(k, np.arange(len(q)), q[:, 0]), low]], q[i:]))
    q = even(q, n, 80)
    if inset:
        q[:, 0] -= inset * np.clip(q[:, 0] / 300, 0, 1)
        q[:, 1] -= inset * np.clip((q[:, 1] - (yt - 200)) / 100, 0, 1)
    return q


def folds(P):
    """The cloth is not quite taut: folds from the corners of the bows, waves along the hem (mm outwards)."""
    x, y, z = np.moveaxis(np.asarray(P, float), -1, 0)
    side = np.clip((1470 - y) / 120, 0, 1) * np.clip((-560 - z) / 120, 0, 1)
    fan = np.sin((np.arctan2(1500 - y, -(z + 700)) * 6.5) + 0.004 * z) * np.clip(np.hypot(1500 - y, z + 700) / 300, 0, 1)
    r = 5.5 * side * fan
    on = np.clip((y - 1440) / 40, 0, 1)
    r += on * (4.0 * np.sin(x / 95 + z / 150) * np.sin(z / 118 + 1.0) + 3.0 * np.sin(z / 61 - x / 170))
    return r


MATS = {'Paint': (0.05, 0.055, 0.06), 'Inside': (0.16, 0.14, 0.10), 'Wood': (0.12, 0.09, 0.06), 'Canvas': (0.35, 0.30, 0.20), 'Chassis': (0.03, 0.03, 0.03),
        'Chrome': (0.4, 0.4, 0.4), 'Rubber': (0.03, 0.03, 0.03), 'Black': (0.015, 0.015, 0.015), 'Lens': (0.7, 0.7, 0.6), 'Red': (0.35, 0.02, 0.02), 'Leather': (0.2, 0.1, 0.05),
        'Seat': (0.06, 0.055, 0.05), 'Plate': (0.6, 0.6, 0.55), 'Steel': (0.2, 0.2, 0.2), 'Glass': (0.3, 0.35, 0.35), 'Dial': (0.02, 0.02, 0.02), 'Window': (0.1, 0.1, 0.1)}


def text(level):
    """The whole car at a level as Sculta's text."""
    L = cs._STATE['L'] = level
    cs._STATE['corner'] = (4, 2, 1, 0)[L]
    out = ['# Written by tools/kuebel_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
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

    from kuebel_parts import PLAIN, parts
    parts(sys.modules[__name__], L, let, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['kuebel_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'Kuebelwagen_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))


def beads():
    """The pressed ribs of the sides as (height, from z, to z), and of the engine's lid as (x, from v, to v): kuebel_paint.py paints them where they are no longer modelled."""
    side = [(y, a, b) for y in RIBS for a, b in ((60, 756), (-710, -15))]
    side += [(RIBS[0], 812, 1010), (RIBS[1], 812, 1235), (RIBS[2], 812, 1035), (RIBS[3], 812, 950), (RIBS[4], 812, 880), (RIBS[0], -1520, -768), (RIBS[1], -1600, -768), (RIBS[2], -955, -768),
             (RIBS[2], -1690, -1545), (RIBS[3], -860, -768), (RIBS[3], -1780, -1655), (RIBS[4], -1850, -1735), (372, -724, 772), (264, -724, 772)]
    return np.array(side, float), np.array([(x, 182, LONG - (212 if abs(x) == 312 else 46)) for x in (-312, -196, -80, 80, 196, 312, 428)], float)
