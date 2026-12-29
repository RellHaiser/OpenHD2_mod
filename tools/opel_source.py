"""The shape of the Opel Blitz 3.6-36 S, the German army's 3 ton lorry, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/opel_source.py LEVEL DIR        writes DIR/OpelBlitz_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_opel.py calls text(LEVEL) and does the rest. The parts are in opel_parts.py.

As on the Citroen (citroen_source.py, whose curves and helpers are used here) the cab and the bonnet are one skin through a row of cross-sections, the
wings are nets of points, and doors and windows are cut out of the skin by their outlines.

Measured from five photographs with one fitted set of cameras; the places along the lorry are squeezed by up to 15 cm between the front axle and the door,
because the doors, seats and controls stay where the game's Opels have them.

Millimetres; here X is to the lorry's right, Y up, Z ahead, X 0 the middle between the wheels. A part is named <frame of the game>__<part>.
Bed, canvas and the flat bed of the lorry with the anti-aircraft gun are all in here; build_opel.py takes what a lorry has.
"""
import os
import sys

import numpy as np

import citroen_source as cs
from citroen_source import (box, cutter, cutter_end, even, f, net, outline, pt, pts, pushed, rod, seg, sheet, smooth, spline, strip, turned)      # noqa: F401

# ---- the skin of cab and bonnet: station: half width at the waist, height of the waist, of the middle, roundness, crown, half width at the lower edge, bow
BODY = [
    (745, 850, 1430, 2010, 5.0, 25, 815, 0),
    (752, 878, 1430, 2042, 5.2, 34, 840, 0),
    (772, 897, 1430, 2070, 5.4, 42, 857, 0),
    (810, 903, 1430, 2086, 5.5, 48, 862, 0),
    (1000, 874, 1430, 2094, 5.5, 50, 830, 0),
    (1250, 827, 1430, 2088, 5.5, 50, 782, 10),
    (1380, 800, 1430, 2068, 5.6, 46, 755, 32),
    (1460, 782, 1430, 2032, 5.8, 38, 737, 52),
    (1515, 770, 1430, 1980, 6.2, 28, 725, 64),
    (1545, 763, 1430, 1925, 6.6, 18, 718, 70),
    (1560, 759, 1430, 1880, 6.8, 12, 714, 72),
    (1610, 746, 1430, 1712, 6.8, 6, 702, 74),
    (1655, 733, 1430, 1560, 6.0, 0, 690, 74),
    (1672, 727, 1430, 1518, 4.4, 0, 685, 72),
    (1700, 716, 1429, 1512, 3.4, 0, 676, 50),
    (1770, 690, 1426, 1506, 3.0, 0, 652, 8),
    (2100, 592, 1405, 1487, 3.0, 0, 552, 0),
    (2450, 488, 1384, 1465, 3.0, 0, 446, 0),
    (2740, 402, 1366, 1444, 3.0, 0, 352, 0),
]
_B = np.array(BODY, float)
FLOOR = 692                              # the skin's lower edge
LEAN = 0.10                              # the radiator leans back


def lean(s, y):
    return np.clip((s - 1900) / 840, 0, 1) * LEAN * (1050 - np.asarray(y, float))


def section(s, n=0):
    """The right half of the cross-section at s, from the lower edge to the middle of the top: points (X, Y, Z)."""
    wb, yb, yt, e, crown, w0, bow = [float(smooth([s], _B[:, 0], _B[:, i])[0]) for i in range(1, 8)]
    t = np.linspace(0, 1, 40)
    side = np.stack((w0 + (wb - w0) * (1 - (1 - t) ** 1.7), FLOOR + (yb - FLOOR) * t), 1)
    a = np.linspace(0, np.pi / 2, 90)[1:]
    top = np.stack((wb * np.cos(a).clip(0) ** (2 / e), yb + (yt - yb) * np.sin(a) ** (2 / e)), 1)
    top[:, 1] -= crown * (top[:, 0] / wb) ** 2 * np.clip((top[:, 1] - yb) / 200, 0, 1)
    q = np.vstack((side, top))
    if n:
        q = even(q, n, 60)
    z = s + bow * (1 - (q[:, 0] / wb).clip(0, 1) ** 2) * np.clip((q[:, 1] - yb) / 60, 0, 1) + lean(s, q[:, 1])
    return np.stack((q[:, 0], q[:, 1], z), 1)


def stations(n, z0, z1):
    s = np.linspace(z0, z1, 1500)
    q = np.stack((s, smooth(s, _B[:, 0], _B[:, 3]), smooth(s, _B[:, 0], _B[:, 1])), 1)
    d = np.linalg.norm(np.diff(q, axis=0), axis=1)
    v = np.diff(q, axis=0) / d[:, None]
    t = np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))
    t = np.convolve(np.concatenate((t, [0])), np.ones(20) / 20, 'same')
    c = np.concatenate(([0], np.cumsum(d + 170 * t)))
    return np.interp(np.linspace(0, c[-1], n), c, s)


def skin(z0, z1, ns, nq, inset=0.0):
    """The skin between z0 and z1 as rows of points from the right lower edge over the top to the left one."""
    rows = []
    for s in stations(ns, z0, z1):
        h = section(s, nq)
        rows.append(np.vstack((h, (h * (-1, 1, 1))[-2::-1])))
    G = np.array(rows)
    return pushed(G, -inset) if inset else G


def side_x(z, y):
    """Half width of the skin at z, y (seen from the side)."""
    q = section(z)
    return float(np.interp(y, q[:, 1], q[:, 0]))


def on_side(P, out=0.0, s=1):
    return [(s * (side_x(z, y) + out), y, z) for z, y in P]


def on_screen(x, y, out=0.0):
    """The place of the windscreen at x, y, moved out by `out`."""
    g = lambda s: float(np.interp(abs(x), section(s)[::-1, 0], section(s)[::-1, 1]))      # noqa: E731
    a, b = 1672.0, 1500.0                                  # lower, higher
    for _ in range(26):
        m = (a + b) / 2
        a, b = (m, b) if g(m) < y else (a, m)
    q = section(a)
    z = float(np.interp(abs(x), q[::-1, 0], q[::-1, 2]))
    return np.array((x, y, z)) + np.array((0, 0.27, 0.963)) * out


# ---- the radiator's shell: from the bonnet's front edge round to the grille's opening ------------------------------------------------------
GRILLE = [(236, 668), (243, 900), (247, 1150), (247, 1290), (244, 1330), (232, 1360), (208, 1377), (150, 1391), (75, 1403), (0, 1414)]
RINGS = [(0, 0), (0.0, 36), (0.03, 66), (0.12, 90), (0.32, 106), (0.62, 112), (0.92, 114), (1.0, 110), (1.0, 84)]


def nose(n, rings=None):
    """The shell as rings of points from the right foot over the top to the left foot."""
    e = section(2740, 400)
    e[:, 1] = np.where(e[:, 1] < 1000, 655 + (e[:, 1] - FLOOR) * (1000 - 655) / (1000 - FLOOR), e[:, 1])
    o = spline(np.array([(x, y, 0) for x, y in GRILLE], float), 400)
    pick = np.linspace(0, 1, n)
    A, B = even(e, 400, 60), even(o, 400, 60)
    A, B = [np.stack([np.interp(pick, np.linspace(0, 1, 400), q[:, i]) for i in range(3)], 1) for q in (A, B)]
    rows = []
    for m, dz in rings or RINGS:
        q = A * (1 - m) + B * m
        z = 2740 + dz + LEAN * (1050 - q[:, 1]) + (dz / 114) * 26 * (1 - np.clip(np.abs(q[:, 0]) / 390, 0, 1))
        q = np.stack((q[:, 0], q[:, 1], z), 1)
        rows.append(np.vstack((q, (q * (-1, 1, 1))[-2::-1])))
    return np.array(rows)


def face(x, y, d=0.0):
    """The plane of the grille's opening."""
    return np.array((x, y, 2740 + 108 + LEAN * (1050 - y) + 26 * (1 - min(abs(x) / 390, 1)) + d))


# ---- the wings: nets of points (Z, X, Y), from the opening's edge over the crown to the body; the right hand side ---------------------
FRONT = [
    [(2652, 1050, 648), (2705, 1052, 650), (2762, 1010, 652), (2796, 920, 653), (2806, 820, 654), (2804, 700, 654), (2796, 580, 654), (2788, 470, 654), (2782, 352, 654)],
    [(2636, 1062, 752), (2688, 1066, 772), (2736, 1032, 792), (2764, 950, 802), (2768, 850, 802), (2752, 720, 784), (2734, 600, 750), (2722, 480, 718), (2712, 366, 700)],
    [(2562, 1075, 862), (2602, 1081, 902), (2648, 1052, 936), (2670, 970, 952), (2664, 870, 951), (2640, 745, 918), (2612, 620, 855), (2594, 512, 798), (2580, 412, 768)],
    [(2424, 1082, 950), (2438, 1088, 992), (2456, 1066, 1030), (2462, 990, 1051), (2450, 890, 1051), (2430, 768, 1020), (2412, 650, 958), (2402, 552, 890), (2392, 470, 848)],
    [(2200, 1085, 988), (2200, 1091, 1028), (2200, 1072, 1066), (2200, 1000, 1090), (2200, 900, 1095), (2200, 786, 1070), (2200, 690, 1012), (2200, 604, 946), (2200, 530, 904)],
    [(1960, 1084, 944), (1960, 1090, 984), (1960, 1070, 1024), (1960, 1002, 1050), (1960, 910, 1055), (1960, 808, 1034), (1960, 722, 984), (1960, 652, 932), (1960, 592, 896)],
    [(1780, 1079, 828), (1780, 1085, 868), (1780, 1066, 908), (1780, 1002, 936), (1780, 920, 943), (1780, 834, 930), (1780, 762, 895), (1780, 700, 862), (1780, 640, 838)],
    [(1630, 1073, 660), (1630, 1079, 692), (1630, 1061, 726), (1630, 1002, 754), (1630, 930, 764), (1630, 858, 757), (1630, 796, 738), (1630, 742, 718), (1630, 690, 704)],
    [(1520, 1064, 508), (1520, 1069, 524), (1520, 1052, 546), (1520, 1000, 564), (1520, 940, 573), (1520, 882, 573), (1520, 824, 568), (1520, 772, 562), (1520, 715, 556)],
    [(1440, 1056, 446), (1440, 1060, 452), (1440, 1046, 459), (1440, 998, 466), (1440, 942, 470), (1440, 886, 470), (1440, 830, 470), (1440, 776, 470), (1440, 715, 470)],
]
AXLE, REAR_R = (-1409, 465), 514


def rear():
    """The rear wing's net: an arc about the axle."""
    out = []
    for t in np.radians((-14, 8, 32, 60, 90, 120, 148, 172, 193)):
        row = []
        for r, x in ((-22, 1098), (0, 1104), (16, 1092), (24, 1060), (26, 960), (26, 840), (26, 720), (26, 620), (26, 528)):
            r = REAR_R - 22 + r
            row.append((AXLE[0] + r * np.cos(t), x, AXLE[1] + r * np.sin(t)))
        out.append(row)
    return out


REAR = rear()
# ---- outlines, from the side: (Z, Y); the windscreen and the rear window: (X, Y) ------------------------------------------------------------
DOOR = [(792, 706), (792, 1958), (1352, 1958), (1500, 1862), (1598, 1470), (1610, 1420), (1610, 706)], (10, 26, 150, 160, 60, 60, 10)
WINDOW = [(868, 1534), (868, 1888), (1318, 1888), (1440, 1812), (1524, 1534)], (44, 48, 120, 90, 46)
SCREEN = [(-628, 1518), (-606, 1888), (606, 1888), (628, 1518), (0, 1536)], (56, 84, 84, 56, 900)
BACKLIGHT = [(-322, 1590), (-322, 1848), (322, 1848), (322, 1590)], (46, 46, 46, 46)

MATS = {'Paint': (0.05, 0.055, 0.06), 'Inside': (0.16, 0.14, 0.10), 'Wood': (0.12, 0.09, 0.06), 'Canvas': (0.35, 0.30, 0.20), 'Chassis': (0.03, 0.03, 0.03),
        'Chrome': (0.4, 0.4, 0.4), 'Rubber': (0.03, 0.03, 0.03), 'Black': (0.015, 0.015, 0.015), 'Lens': (0.7, 0.7, 0.6), 'Red': (0.35, 0.02, 0.02), 'Rope': (0.3, 0.25, 0.15),
        'Seat': (0.10, 0.07, 0.05), 'Plate': (0.6, 0.6, 0.55), 'Steel': (0.2, 0.2, 0.2), 'Glass': (0.3, 0.35, 0.35), 'Badge': (0.5, 0.5, 0.5), 'Dial': (0.02, 0.02, 0.02)}


# ---- the canvas's lacing: one rope on each side, down behind the hem, under a hook, up over the hem and in through the next eyelet
EYES = np.concatenate((np.linspace(682, -625, 5), np.linspace(-625, -1870, 5)[1:], np.linspace(-1870, -3046, 5)[1:]))     # (none over one of the boards' irons)
HOOKS = (EYES[1:] + EYES[:-1]) / 2
FRONT_EYES = np.array((1050.0, 630, 210, -210, -630, -1050))              # along x, at the front board
FRONT_HOOKS = (FRONT_EYES[1:] + FRONT_EYES[:-1]) / 2
HEM, EYE, STITCH = 1336.0, 36.0, 62.0                                     # the hem's lowest height; over it the eyelets and the seam
BOARD = 1128.0                                                            # the side boards' outer face


def drawn(z):
    """1 at an eyelet, where the rope draws the hem down and in, 0 half way to the next."""
    z = np.clip(np.asarray(z, float), EYES[-1], EYES[0])
    k = np.interp(-z, -EYES, np.arange(len(EYES)))
    return 0.5 + 0.5 * np.cos(2 * np.pi * k)


def hem(z):
    return HEM + 18 * (1 - drawn(z))


def cloth(z, y):
    """x of the canvas's outer face near the hem."""
    return 1163.5 - 8 * drawn(z) * np.exp(-(y - hem(z)) / 60)


def lacing(eyes=EYES, hooks=HOOKS, low=hem, out=cloth, step=6.0):
    """The rope's middle from each eyelet to the next, as points (away from the middle of the bed, up, along)."""
    todo = []
    for i, zh in enumerate(hooks):
        z0, z1 = eyes[i], eyes[i + 1]
        y0, y1 = low(z0) + EYE, low(z1) + EYE
        way = np.sign(z1 - z0)
        P = [(out(z0, y0) - 14, y0 + 4, z0), (out(z0, y0) - 15, y0 - 12, z0 + way * 8)]
        tilt = [np.arctan2(y - 1250, abs(z - zh)) for y, z in ((y0, z0), (y1, z1))]
        for t in np.linspace(-tilt[0], tilt[1], 7):
            P.append((1135.5, 1261.5 - 11.4 * np.cos(t), zh + way * 11.4 * np.sin(t)))
        (y, z), slope = P[-1][1:], np.array((y1 - P[-1][1], z1 - P[-1][2]))
        for t in np.linspace(0, 1, 60):                                   # where it comes over the hem
            yy, zz = (y, z) + slope * t
            if yy > low(zz) - 3:
                break
        P.append((out(zz, yy + 6) + 7.5, yy, zz))
        for back, off in ((26, 9.5), (14, 11.5), (6, 9), (0, -9)):
            q = (y1, z1) - slope / np.hypot(*slope) * back
            P.append((out(q[1], q[0]) + off, *q))
        P = np.array(P)
        s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
        u = np.arange(0, s[-1], 1.0)
        Q = np.stack([np.interp(u, s, P[:, k]) for k in range(3)], 1)
        for _ in range(14):                                               # its bends are round
            Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        n = max(int(round(len(Q) / step)), 2)
        todo.append(Q[np.linspace(0, len(Q) - 1, n + 1).round().astype(int)])
    return todo


def front_lacing(step=6.0):
    """The same at the front board, as x, y, z."""
    P = lacing(FRONT_EYES, FRONT_HOOKS, lambda z: HEM, lambda z, y: 1157.0, step)
    return [np.stack((p[:, 2], p[:, 1], p[:, 0] - BOARD + 690), 1) for p in P]


def text(level):
    """The whole lorry at a level as Sculta's text."""
    L = cs._STATE['L'] = level
    cs._STATE['corner'] = (5, 3, 2, 1)[L]
    out = ['# Written by tools/opel_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
           'def side(p,y0,y1) = extrude2d(p,-y1,-y0) | rot(90,0,0)', 'def yz(p,x0,x1) = extrude2d(p,x0,x1) | rot(90,0,90)']

    def let(name, e):
        out.append('%s = %s' % (name, e))

    def part(name, mat, *e, last=3, first=0):
        """A part of all the expressions e, for the levels first to last."""
        if not first <= L <= last:
            return
        e = [x for x in e if x]
        q = '(%s)' % e[0] if len(e) == 1 else '[' + ','.join(e) + ']'
        out.append('%s = %s%s | mat("%s",color=%s,roughness=0.7)' % (name, q, '' if name == 'Box15__rope' else ' | unwrap()', mat, MATS[mat]))      # (the rope would take minutes: build_opel lays it out)

    from opel_parts import parts
    parts(sys.modules[__name__], L, let, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['opel_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'OpelBlitz_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
