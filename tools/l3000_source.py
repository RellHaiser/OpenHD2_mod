"""The shape of the Mercedes-Benz L 3000 S, the German army's 3 ton diesel lorry, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/l3000_source.py LEVEL DIR        writes DIR/MercedesL3000_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_l3000.py calls text(LEVEL) and does the rest. The parts are in l3000_parts.py.

As on the Opel (opel_source.py) and the Bedford (bedford_source.py) cab and bonnet are one skin through a row of cross-sections, the wings are nets of points, and
doors and windows are cut out of the skin by their outlines. Wheelbase 3.80 m, track 1.68 and 1.65 m, tyres 7.50-20, width 2.24 m and length 6.2 m are the real lorry's;
the rest was measured from four photographs of museum lorries, whose cameras were fitted to these, and checked against a four-sided drawing.
The front axle is where the game's Opel has it; the rear one, cab and bed are 19 cm further back, as the real lorry's bonnet is longer.

Millimetres; here X is to the lorry's right, Y up, Z ahead, X 0 the middle between the wheels. A part is named <frame of the game>__<part>.
"""
import os
import sys

import numpy as np

import citroen_source as cs
from citroen_source import (box, cutter, cutter_end, even, f, net, outline, pt, pts, pushed, rod, seg, sheet, smooth, spline, strip, turned)      # noqa: F401

BACK, UP = -190.0, 130.0                                                  # how far the cab's inside stands behind the Opel's, and above it
# ---- the skin of cab and bonnet: station: half width at the waist, height of the waist, of the middle, roundness, crown, half width at the lower edge, bow
BODY = [
    (545, 806, 1440, 2090, 5.0, 25, 786, 0),
    (553, 834, 1440, 2132, 5.2, 34, 812, 0),
    (575, 850, 1440, 2168, 5.4, 42, 826, 0),
    (620, 857, 1440, 2198, 5.5, 50, 833, 0),
    (850, 861, 1440, 2229, 5.5, 58, 837, 0),
    (1100, 861, 1440, 2236, 5.5, 60, 837, 0),
    (1240, 857, 1440, 2227, 5.5, 58, 833, 8),
    (1330, 849, 1440, 2200, 5.6, 50, 825, 26),
    (1390, 838, 1438, 2156, 5.8, 40, 814, 40),
    (1424, 829, 1436, 2100, 6.2, 30, 805, 48),
    (1444, 822, 1434, 2040, 6.6, 22, 798, 52),
    (1496, 800, 1430, 1770, 6.8, 8, 778, 56),
    (1518, 788, 1427, 1640, 6.2, 4, 766, 56),
    (1534, 777, 1425, 1600, 5.0, 4, 755, 54),
    (1564, 752, 1422, 1578, 4.0, 6, 732, 46),
    (1620, 706, 1419, 1560, 3.4, 10, 690, 26),
    (1716, 636, 1412, 1549, 2.9, 30, 626, 4),
    (1760, 618, 1410, 1545, 3.0, 40, 608, 0),
    (2100, 487, 1392, 1526, 3.4, 74, 480, 0),
    (2560, 312, 1362, 1482, 4.2, 80, 308, 0),
]
_B = np.array(BODY, float)
LOW = [(545, 772), (1640, 772), (1716, 786), (2000, 830), (2560, 868)]    # the skin's lower edge
_L = np.array(LOW, float)
JOINT, FRONT_Z = 1722, 2556                                               # where the bonnet begins and ends


def low(s):
    return float(np.interp(s, _L[:, 0], _L[:, 1]))


def section(s, n=0):
    """The right half of the cross-section at s, from the lower edge to the middle of the top: points (X, Y, Z)."""
    wb, yb, yt, e, crown, w0, bow = [float(smooth([s], _B[:, 0], _B[:, i])[0]) for i in range(1, 8)]
    y0 = low(s)
    t = np.linspace(0, 1, 40)
    side = np.stack((w0 + (wb - w0) * (1 - (1 - t) ** 1.7), y0 + (yb - y0) * t), 1)
    a = np.linspace(0, np.pi / 2, 90)[1:]
    top = np.stack((wb * np.cos(a).clip(0) ** (2 / e), yb + (yt - yb) * np.sin(a) ** (2 / e)), 1)
    top[:, 1] -= crown * (top[:, 0] / wb) ** float(np.interp(s, (1620, 2100), (2, 1.25))) * np.clip((top[:, 1] - yb) / 200, 0, 1)
    q = np.vstack((side, top))
    if n:
        q = even(q, n, 60)
    z = s + bow * (1 - (q[:, 0] / wb).clip(0, 1) ** 2) * np.clip((q[:, 1] - yb) / 60, 0, 1)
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


TIP = np.array((0.0, 0.195, 0.981))                                       # the way out of the windscreen


def on_screen(x, y, out=0.0):
    """The place of the windscreen at x, y, moved out by `out`."""
    g = lambda s: float(np.interp(abs(x), section(s)[::-1, 0], section(s)[::-1, 1]))      # noqa: E731
    a, b = 1540.0, 1385.0                                  # lower, higher
    for _ in range(26):
        m = (a + b) / 2
        a, b = (m, b) if g(m) < y else (a, m)
    q = section(a)
    z = float(np.interp(abs(x), q[::-1, 0], q[::-1, 2]))
    return np.array((x, y, z)) + TIP * out


# ---- the radiator's shell: a closed ring of points, from the bonnet's front edge forward, round the edge and in to the grille's opening
SHELL_Z, OPEN = 2744.0, (250.0, 786.0, 1362.0)                            # the shell's face; the opening: half width, lower and upper edge
FOOT = 672.0                                                              # the shell's lower edge
RINGS = [(0.0, -192, 0), (0.0, -46, 0), (0.10, -21, 0), (0.24, -6, 0), (0.42, 0, 0), (1.0, 0, 0), (1.0, -36, 0)]


def ring(n, m):
    """The shell's outline (m 0), the opening's (m 1) or one between them, with 4 n points from the middle of the foot up the right side and down the left one."""
    q = section(FRONT_Z + 2, 160)[:, :2]
    k = int(np.argmax(q[:, 1] > 1384))                                    # the side up to the corner, then the arch
    w = float(q[k, 0])
    r = 58.0
    t = np.linspace(0, np.pi / 2, 12)
    corner = np.stack((w - 2 - r + r * np.sin(t), FOOT + r - r * np.cos(t)), 1)
    A = [np.array([(0, FOOT), corner[5]]), None, q[k:]]
    A[1] = np.vstack((corner[5:], [(w, 1000), (w, float(q[k, 1]))]))
    x, y0, y1 = OPEN
    O = [np.array([(0, y0), (x, y0)], float), np.array([(x, y0), (x, y1)], float), np.array([(x, y1), (0, y1)], float)]
    half = []
    for i, (a, o, c) in enumerate(zip(A, O, (max(n // 2, 1), n, n))):
        a = even(np.array(a, float), 300, 60)
        s = np.linspace(0, 299, c + 1).round().astype(int)
        a = a[s]
        o = o[0] + (o[1] - o[0]) * np.linspace(0, 1, c + 1)[:, None] if i != 1 else np.stack((np.full(c + 1, x), np.linspace(y0, y1, c + 1)), 1)
        if i == 2:
            o = np.stack((a[:, 0] * x / a[0, 0], np.full(c + 1, y1)), 1)
        half.append((a * (1 - m) + o * m)[(1 if i else 0):])
    h = np.vstack(half)
    return np.vstack((h, (h * (-1, 1))[-2:0:-1]))


def nose(n, rows):
    return np.array([[(x, y, SHELL_Z + dz) for x, y in ring(n, m)] for m, dz, _ in rows])


# ---- the front wing, right hand side: its crown from the side (Z, Y), and what a cut across it looks like (X, how far below the crown)
CROWN = [(2838, 512), (2846, 610), (2822, 732), (2752, 862), (2640, 968), (2500, 1036), (2350, 1074), (2200, 1086), (2040, 1068), (1900, 1000), (1796, 885), (1722, 735), (1676, 570), (1650, 372)]
ACROSS = [(1034, 96), (1050, 82), (1054, 56), (1046, 26), (1018, 7), (970, 0), (890, 0), (800, 10), (715, 40), (640, 92)]


def wing(nu, nv, first=0):
    """The wing as nu x nv points, from its front lower end to its rear one."""
    c = spline(np.array([(y, 0, z) for z, y in CROWN], float), 400)
    c = c[:, [2, 0]]
    d = np.gradient(c, axis=0)
    n = np.stack((d[:, 1], -d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]       # outwards: up where the crown is
    if n[200, 1] < 0:
        n = -n
    a = even(np.array(ACROSS[first:], float), nv, 50)
    pick = np.linspace(0, 399, nu).round().astype(int)
    return np.array([[(x, c[i, 1] - drop * n[i, 1], c[i, 0] - drop * n[i, 0]) for x, drop in a] for i in pick])


FRONT_AXLE, REAR_AXLE, REAR_R = 2196.0, -1604.0, 530.0
REAR_ACROSS = [(1086, -24), (1100, -10), (1102, 4), (1092, 15), (1066, 20), (960, 20), (840, 20), (720, 20), (600, 20), (548, 20)]


def rear_wing(nu, nv):
    """The rear wing: an arc about the axle, flat across, its rear end drawn out to the board with the lamps."""
    a = even(np.array(REAR_ACROSS, float), nv, 40)
    out = []
    for t in np.radians(np.linspace(-6, 190, nu)):
        out.append([(x, 465 + (REAR_R + r) * np.sin(t), REAR_AXLE + (REAR_R + r) * np.cos(t)) for x, r in a])
    return np.array(out)


# ---- outlines, from the side: (Z, Y); the windscreen and the rear window: (X, Y) --------------------------------------------------------------
DOOR = [(604, 806), (604, 2106), (1216, 2106), (1380, 2020), (1480, 1780), (1540, 1440), (1540, 806)], (22, 90, 210, 240, 500, 300, 22)
WINDOW = [(690, 1628), (690, 2046), (1196, 2046), (1322, 1968), (1404, 1786), (1444, 1628)], (50, 56, 170, 160, 300, 50)
SCREEN = [(-692, 1660), (-664, 2066), (664, 2066), (692, 1660), (0, 1676)], (70, 96, 96, 70, 900)
BACKLIGHT = [(-322, 1808), (-322, 1988), (322, 1988), (322, 1808)], (40, 40, 40, 40)
LOUVRES = np.linspace(1998, 2488, 21)                                     # the slots in the bonnet's sides
HINGE_Y = (930.0, 1390.0)                                                 # the doors' hinges
LAMP = (734.0, 1082.0, 2716.0)                                            # the headlamps: the middle of the rim
STAR = (1162.0, 128.0)                                                    # the star's height, its ring's radius
BLADE = (560.0, 698.0, 3006.0, 966.0)                                     # the bumper: lower and upper edge, face, half length
PLATE = (100.0, 629.0)                                                    # the number plate's middle
WHEEL_AT = (-375.0, 1545.0, 1259.0)                                       # the steering wheel

# ---- the bed
BED = (-3168.0, 440.0)                                                    # from its tailboard to its front board, outside
FLOOR, TOP, WIDE = 1150.0, 2040.0, 1112.0                                 # the floor, the boards' top, their outer face
ROWS = 7                                                                  # boards above each other
POSTS = (BED[1] - 150, BED[1] - 1240, BED[1] - 2370, BED[0] + 150)        # the irons on the sides
SPARE = (-628.0, 906.0, -290.0)                                           # the spare wheel lies under the bed

MATS = {'Paint': (0.05, 0.055, 0.06), 'Inside': (0.16, 0.14, 0.10), 'Wood': (0.12, 0.09, 0.06), 'Chassis': (0.03, 0.03, 0.03), 'Post': (0.3, 0.3, 0.28), 'Slat': (0.25, 0.17, 0.1),
        'Chrome': (0.4, 0.4, 0.4), 'Rubber': (0.03, 0.03, 0.03), 'Black': (0.015, 0.015, 0.015), 'Lens': (0.7, 0.7, 0.6), 'Red': (0.35, 0.02, 0.02), 'Floor': (0.06, 0.06, 0.05),
        'Seat': (0.10, 0.07, 0.05), 'Plate': (0.6, 0.6, 0.55), 'Steel': (0.2, 0.2, 0.2), 'Glass': (0.3, 0.35, 0.35), 'Star': (0.5, 0.5, 0.5), 'Mesh': (0.05, 0.05, 0.05), 'Dial': (0.02, 0.02, 0.02)}


def text(level):
    """The whole lorry at a level as Sculta's text."""
    L = cs._STATE['L'] = level
    cs._STATE['corner'] = (5, 3, 2, 1)[L]
    out = ['# Written by tools/l3000_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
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

    from l3000_parts import parts
    parts(sys.modules[__name__], L, let, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['l3000_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'MercedesL3000_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
