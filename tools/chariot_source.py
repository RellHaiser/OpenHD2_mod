"""The shape of the Chariot Mk I, the British two-man torpedo of 1942, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/chariot_source.py LEVEL DIR        writes DIR/Chariot_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_chariot.py calls text(LEVEL) and does the rest. The parts are in chariot_parts.py, the helpers are citroen_source.py's.

From stem to stern: the warhead, which comes off; the breakwater with the instruments behind it; the first man; the ballast tank; the second man; the locker with the net
cutters and magnets; the tail with fins, a guard round the propeller, rudder and hydroplanes. Shapes from photographs of 1944. The two men, their eyes and the tail are
where the game's la_minipon has them, and without its warhead that boat is as long as the real one: 5.4 metres. Only the warhead was a metre too short.

Millimetres; here X is to the right, Y up, Z ahead, as in the game. X 0 is the middle of the hull (the game's is 85 mm to the right of its frame, build_chariot.py adds it).
A part is named <frame of the game>__<part>.
"""
import os
import sys

import numpy as np

import citroen_source as cs
from citroen_source import (box, cutter, cutter_end, cutter_top, even, f, pt, pts, rod, rounded, seg, sheet, smooth, solid_of, strip, turned)      # noqa: F401

CY, R = 517.0, 338.0                                                      # the hull's middle and its radius
JOINT, NOSE = 3425.0, 4585.0                                              # where the warhead begins and ends
HEAD_R, ROUND = 331.0, 300.0                                              # its radius, the length of its rounded nose
FLANGE, STRAPS = 600.0, (2330.0, 1255.0, -30.0, -500.0)                   # the bolted joint of the hull, the straps over its other joints
DECK = 858.0                                                              # what the men sit on
PLATE_X = 350.0                                                           # the outer face of the side plates


def top_of_hull(x):
    return CY + np.sqrt(np.maximum(R ** 2 - np.asarray(x, float) ** 2, 0))


# ---- the tail: (Z, radius)
CONE = [(-520, 338), (-600, 334), (-760, 311), (-1000, 250), (-1300, 167), (-1560, 95), (-1665, 66)]
PROP = (CY, -1820.0)
GUARD = (322.0, -1755.0, -1965.0)                                         # radius, front and rear end
FIN = 352.0                                                               # how far the fins reach from the axis
BLADE = 440.0                                                             # rudder and hydroplanes
POST = -1992.0                                                            # their hinges


def cone_r(z):
    q = np.array(CONE, float)
    return float(np.interp(-z, -q[:, 0], q[:, 1]))


# ---- the breakwater: a hood open to the rear. By height: half width, its front, its rear edge
HOOD = np.array([(480, 372, 3345, 2800), (700, 371, 3338, 2806), (900, 364, 3322, 2818), (1100, 346, 3290, 2842), (1300, 319, 3240, 2874), (1400, 301, 3205, 2892), (1480, 286, 3170, 2905)], float)
SHOULDER, CROWN = 1392.0, 78.0


def hood_at(y):
    return [float(smooth([y], HOOD[:, 0], HOOD[:, i])[0]) for i in (1, 2, 3)]


def _round(n, e=2.5):
    """n places on the right half of its outline, from the rear edge to the middle of the front: across and ahead, 0 to 1, evenly along."""
    a = np.linspace(0, np.pi / 2, 200)
    q = np.stack((np.cos(a).clip(0) ** (2 / e), np.sin(a) ** (2 / e)), 1)
    return even(q * (340, 480), n, 90) / (340, 480)


def hood(nu, nv, nr, inset=0.0):
    """The hood as rows of points from its lower edge to the middle of its rear edge on top."""
    half = _round(nu)
    whole = np.vstack((half, (half * (-1, 1))[-2::-1]))
    rows = []
    foot = []
    for u, v in whole:                                                     # it stands on the hull in front and hangs down over its sides
        w, a, r = hood_at(700)
        x = abs(u) * w
        side = 497 + 45 * v                                                # (its lower edge rises a little to the front)
        foot.append(max(float(top_of_hull(x)) - 14 if x < R else 0, side))
    for t in np.linspace(0, 1, nv):
        row = []
        for (u, v), y0 in zip(whole, foot):
            y = y0 + (SHOULDER - y0) * t
            w, a, r = hood_at(y)
            row.append((u * (w - inset), y, r + v * (a - inset - r)))
        rows.append(row)
    w, a, r = hood_at(SHOULDER)
    for t in np.linspace(0, 1, nr)[1:]:
        s = np.cos(t * np.pi / 2 * 0.55) if t < 0.62 else np.interp(t, (0.62, 1), (np.cos(0.62 * np.pi / 2 * 0.55), 0.03))
        k = np.clip((s - 0.72) / 0.28, 0, 1)
        y = SHOULDER + (CROWN - inset) * np.sqrt(1 - k ** 2) + 6 * (1 - s)
        r1 = r + 13 * np.sqrt(1 - k ** 2)
        rows.append([(u * (w - inset) * s, y, r1 + v * (a - inset - r1) * s) for u, v in whole])
    return np.array(rows)


# ---- the ballast tank: a box whose sides lean in and whose rear leans ahead
TANK_FRONT, TANK_TOP = 2030.0, 1330.0


def tank_rear(y):
    return 1412 + (np.asarray(y, float) - 800) * 0.545


def tank_x(y):
    return PLATE_X - 7 - (np.asarray(y, float) - 800) * 0.155


# ---- the locker: station: half width at the foot, below the top's corner, the top's height, the corner's radius
LOCKER = np.array([(800, 343, 246, 1300, 46), (560, 343, 247, 1299, 48), (300, 340, 238, 1272, 54), (100, 328, 220, 1232, 64), (0, 310, 206, 1204, 74), (-80, 286, 190, 1160, 84),
                   (-140, 260, 172, 1096, 88), (-180, 238, 158, 1015, 80), (-205, 222, 148, 930, 55), (-216, 214, 144, 862, 24)], float)


def locker_at(z):
    return [float(smooth([z], LOCKER[:, 0], LOCKER[:, i])[0]) for i in (1, 2, 3, 4)]


def locker_x(z, y):
    """Half width of the locker at z, y, on its side below the round corner."""
    a, b, top, _ = locker_at(z)
    return a + (b - a) * (y - 800) / max(top - 800, 1)


def locker_ring(z, n, grow=0.0):
    a, b, top, r = locker_at(z)
    foot = min(790.0, float(top_of_hull(a)) - 14)                         # down into the round hull, behind the plates
    q = rounded([(-a + 14, foot), (a - 14, foot), (a + grow, 800), (b + grow, top + grow), (-b - grow, top + grow), (-a - grow, 800)], [0, 0, 0, r, r, 0], n)
    return [(x, y, z) for x, y in q]


# ---- the plates on the hull's sides, seen from the side (Z, Y), and the holes in them that let the water run
TANK_PLATE = [(2262, DECK), (2092, 474), (1575, 470), (1428, 424), (1408, 500), (1412, 812), (1500, 850), (2020, 850)], (12, 40, 60, 14, 40, 3, 3, 3)
TANK_HOLES = [(z, 516.0, 17.0) for z in (2048.0, 1912.0, 1776.0, 1640.0, 1504.0)]
LOCKER_PLATE = [(1044, DECK), (862, 452), (800, 446), (640, 462), (548, 470), (540, 500), (300, 545), (70, 584), (62, 650), (-10, 664), (-70, 826), (120, 852), (800, 852)], (12, 26, 10, 40, 8, 8, 90, 8, 8, 30, 16, 3, 3)
LOCKER_HOLES = [(z, y, 19.0) for z, y in ((960.0, 792.0), (850.0, 792.0), (868.0, 560.0), (775.0, 792.0), (770.0, 512.0), (665.0, 650.0), (560.0, 792.0), (548.0, 560.0), (330.0, 600.0), (300.0, 790.0), (120.0, 780.0))]
SPLIT = 812.0                                                             # where the plate is in two

# ---- the locker's doors (Z from, Z to), the slots in them, the pressed ribs
DOORS = ((772.0, 292.0), (272.0, 38.0))
SLOTS = ((752.0, 686.0), (372.0, 312.0), (252.0, 196.0), (110.0, 58.0))
RIBS = (655.0, 555.0, 455.0, 380.0, 155.0)


def door_top(z):
    a, b, top, r = locker_at(z)
    return top - r - 6


# ---- the instruments: a sloping board under the hood; u to the right, v up it
PANEL_AT = np.array((0.0, 1178.0, 2990.0))
PANEL_V, PANEL_N = np.array((0, 0.616, 0.788)), np.array((0, 0.788, -0.616))
GAUGES = {'depth': (-172.0, -8.0, 47.0), 'pressure': (172.0, -8.0, 43.0), 'clock': (82.0, 38.0, 32.0)}
COMPASS = (-45.0, 30.0, 47.0, 74.0)
STUDS = [(u, -72.0) for u in (-58.0, -18.0, 22.0, 62.0)]


def on_panel(u, v, h=0.0):
    return PANEL_AT + np.array((u, 0, 0)) + PANEL_V * v + PANEL_N * h


FUSE = (-1.0, 0.16, 4030.0)                                               # the time fuse on the warhead's left: which way it looks, where
RAIL = (4300.0, 3640.0)                                                   # the rail on top of the warhead
WHEELS = {'ventil03': (118, 2700, 52), 'ventil04': (4, 2716, 38), 'ventil05': (-112, 2700, 48), 'ventil': (112, 1345, 50), 'ventil01': (0, 1350, 36), 'ventil02': (-112, 1345, 48)}

MATS = {'Paint': (0.04, 0.05, 0.045), 'Head': (0.05, 0.055, 0.05), 'Inside': (0.03, 0.04, 0.035), 'Black': (0.015, 0.015, 0.015), 'Steel': (0.2, 0.2, 0.2), 'Brass': (0.35, 0.25, 0.1),
        'Bronze': (0.3, 0.2, 0.08), 'Copper': (0.3, 0.13, 0.08), 'Dial': (0.02, 0.02, 0.02), 'Yellow': (0.6, 0.42, 0.05), 'Bolts': (0.05, 0.06, 0.05)}


def text(level):
    """The whole boat at a level as Sculta's text."""
    L = cs._STATE['L'] = level
    cs._STATE['corner'] = (5, 3, 2, 1)[L]
    out = ['# Written by tools/chariot_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
           'def side(p,y0,y1) = extrude2d(p,-y1,-y0) | rot(90,0,0)', 'def yz(p,x0,x1) = extrude2d(p,x0,x1) | rot(90,0,90)']

    def let(name, e):
        out.append('%s = %s' % (name, e))

    def part(name, mat, *e, last=3, first=0):
        """A part of all the expressions e, for the levels first to last."""
        if not first <= L <= last:
            return
        e = [x for x in e if x]
        q = '(%s)' % e[0] if len(e) == 1 else '[' + ','.join(e) + ']'
        out.append('%s = %s | unwrap() | mat("%s",color=%s,roughness=0.7)' % (name, q, mat, MATS[mat]))

    from chariot_parts import parts
    parts(sys.modules[__name__], L, let, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['chariot_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'Chariot_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
