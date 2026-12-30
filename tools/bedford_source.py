"""The shape of the Bedford OYD, the British army's 3 ton lorry, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/bedford_source.py LEVEL DIR        writes DIR/BedfordOYD_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_bedford.py calls text(LEVEL) and does the rest. The parts are in bedford_parts.py.

As on the Opel (opel_source.py) cab and bonnet are one skin through a row of cross-sections, the wings are nets of points, and doors and windows are cut out of
the skin by their outlines. Measured from a five-sided drawing with a scale, checked against photographs. The wheels, seats and doors stay where the game's Bedford
has them along the lorry: its wheels are 15 cm closer together than the real one's, which the bed and the gap in front of it give.

Millimetres; here X is to the lorry's right, Y up, Z ahead, X 0 the middle between the wheels. A part is named <frame of the game>__<part>.
"""
import os
import sys

import numpy as np

import citroen_source as cs
from citroen_source import (box, cutter, cutter_end, even, f, net, outline, pt, pts, pushed, rod, seg, sheet, smooth, spline, strip, turned)      # noqa: F401

# ---- the skin of cab and bonnet: station (at the corners): half width at the waist, height of the waist, of the middle, roundness, crown, half width at the
# lower edge, how far the middle stands ahead of the corners (the windscreen is a shallow V)
BODY = [
    (862, 752, 1440, 1880, 5.0, 26, 722, 0),
    (868, 790, 1440, 1955, 5.2, 36, 766, 0),
    (890, 820, 1440, 2020, 5.4, 46, 800, 0),
    (935, 838, 1440, 2074, 5.5, 56, 820, 0),
    (1020, 845, 1440, 2110, 5.5, 60, 828, 0),
    (1250, 838, 1440, 2132, 5.5, 60, 820, 6),
    (1450, 824, 1440, 2128, 5.5, 56, 806, 25),
    (1580, 812, 1440, 2106, 5.6, 48, 795, 50),
    (1660, 803, 1440, 2064, 5.8, 40, 787, 68),
    (1700, 798, 1440, 2012, 6.2, 32, 782, 78),
    (1722, 795, 1440, 1968, 6.6, 24, 779, 84),
    (1790, 783, 1440, 1752, 6.8, 10, 769, 94),
    (1852, 771, 1440, 1552, 6.0, 4, 760, 100),
    (1872, 767, 1438, 1522, 4.8, 6, 758, 100),
    (1905, 763, 1420, 1510, 4.2, 14, 755, 97),
    (1960, 759, 1396, 1502, 4.0, 18, 753, 88),
    (2100, 755, 1360, 1480, 4.0, 20, 752, 38),
    (2300, 753, 1322, 1444, 4.0, 20, 752, 5),
    (2723, 752, 1240, 1364, 4.0, 22, 752, 0),
]
_B = np.array(BODY, float)
# the skin's lower edge: the cab's sill, then up behind the wing's joint, then down at the front panel
LOW = [(862, 632), (1790, 632), (1850, 860), (1900, 965), (2000, 1040), (2193, 1088), (2350, 1078), (2500, 1030), (2640, 960), (2690, 850), (2723, 772)]
_L = np.array(LOW, float)
FRONT_Z = 2723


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
    top[:, 1] -= crown * (top[:, 0] / wb) ** 2 * np.clip((top[:, 1] - yb) / 200, 0, 1)
    q = np.vstack((side, top))
    if n:
        q = even(q, n, 60)
    u = np.sqrt((q[:, 0] / wb).clip(0, 1) ** 2 + 0.0016) - 0.04 * (1 - (q[:, 0] / wb).clip(0, 1))          # |x|, its tip a little round
    z = s + bow * (1 - u.clip(0, 1)) * np.clip((q[:, 1] - yb) / 60, 0, 1)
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


# the windscreen's planes: they lean back and to the sides
def on_screen(x, y, out=0.0):
    """The place of the windscreen at x, y, moved out by `out`."""
    g = lambda s: float(np.interp(abs(x), section(s)[::-1, 0], section(s)[::-1, 1]))      # noqa: E731
    a, b = 1872.0, 1690.0                                  # lower, higher
    for _ in range(26):
        m = (a + b) / 2
        a, b = (m, b) if g(m) < y else (a, m)
    q = section(a)
    z = float(np.interp(abs(x), q[::-1, 0], q[::-1, 2]))
    return np.array((x, y, z)) + tip(x) * out


def tip(x):
    """The way out of the pane at x."""
    n = np.array((0.115 * np.sign(x), 0.31, 0.945))
    return n / np.linalg.norm(n)


def half_wide(y):
    """Half width of the front panel at the height y."""
    q = section(FRONT_Z)
    return float(np.interp(y, q[:, 1], q[:, 0]))


# ---- the front wing, right hand side: its crown from the side (Z, Y), and what a cut across it looks like (X, how far below the crown)
CROWN = [(2722, 690), (2742, 780), (2722, 870), (2668, 965), (2565, 1055), (2430, 1110), (2270, 1130), (2110, 1118), (1975, 1066), (1872, 975), (1795, 850), (1728, 700), (1662, 545)]
ACROSS = [(982, 104), (1000, 88), (1004, 58), (992, 26), (958, 6), (905, 0), (835, 0), (750, 4)]


def wing(nu, nv, first=0):
    """The wing as nu x nv points, from its front lower end to the running board."""
    c = spline(np.array([(y, 0, z) for z, y in CROWN], float), 400)
    c = c[:, [2, 0]]
    d = np.gradient(c, axis=0)
    n = np.stack((d[:, 1], -d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]       # outwards: up where the crown is
    if n[200, 1] < 0:
        n = -n
    a = even(np.array(ACROSS[first:], float), nv, 50)
    pick = np.linspace(0, 399, nu).round().astype(int)
    out = []
    for i in pick:
        out.append([(x, c[i, 1] - drop * n[i, 1], c[i, 0] - drop * n[i, 0]) for x, drop in a])
    return np.array(out)


# ---- outlines, from the side: (Z, Y); a pane of the windscreen and the rear window: (X, Y) ----------------------------------------------------
DOOR = [(1000, 856), (1000, 2012), (1545, 2012), (1668, 1896), (1772, 1590), (1826, 1420), (1826, 1050), (1716, 856)], (16, 90, 170, 200, 300, 120, 160, 190)
WINDOW = [(1064, 1492), (1064, 1930), (1512, 1930), (1622, 1842), (1738, 1492)], (56, 70, 130, 170, 40)
SCREEN = [(30, 1566), (30, 1950), (648, 1930), (706, 1584)], (46, 52, 70, 46)
BACKLIGHT = [(-288, 1668), (-288, 1850), (288, 1850), (288, 1668)], (44, 44, 44, 44)
# the bonnet's slots: from Z, to Z, height at the first; they fall towards the front
SLOTS = [(za, zb, y) for za, zb, ys in ((2050, 2262, (1318, 1284, 1250, 1216)), (2300, 2500, (1282, 1248, 1214, 1180, 1146)), (2534, 2660, (1240, 1206, 1172, 1138, 1104))) for y in ys]
LAMP = (573.0, 1148.0)                                                    # the headlamps' X and Y, the front plate's bolts, the bridge plate
FRONT_BOLTS = [(s * x, y) for s in (1, -1) for x, y in ((716, 800), (716, 930), (716, 1060), (716, 1190), (676, 1306), (560, 1336), (420, 1342), (260, 1344), (90, 1346), (410, 850), (410, 1220), (620, 800))]
DISC = (600.0, 900.0)
DIALS = (-24.0, 84.0, 192.0)
WHEEL_AT, WHEEL_TILT = (336.0, 1478.0, 1640.0), np.radians(24)            # the steering wheel, from upright
GRILLE = [(-366, 812), (-366, 1246), (0, 1268), (366, 1246), (366, 812)], (22, 74, 900, 74, 22)

FRONT_EYES = (-900.0, -300.0, 300.0, 900.0)


def front_lacing(z):
    """The rope across the front of the tilt, down to three hooks."""
    P = []
    for i, x in enumerate(FRONT_EYES):
        P.append((x, HEM + EYE, z + 6))
        if i < 3:
            P.append((x + 300, 1420, BED[1] + 26))
    return [np.array(P)]


MATS = {'Paint': (0.05, 0.055, 0.04), 'Inside': (0.10, 0.10, 0.07), 'Wood': (0.12, 0.09, 0.06), 'Canvas': (0.35, 0.30, 0.20), 'Chassis': (0.03, 0.03, 0.03),
        'Chrome': (0.4, 0.4, 0.4), 'Rubber': (0.03, 0.03, 0.03), 'Black': (0.015, 0.015, 0.015), 'Lens': (0.7, 0.7, 0.6), 'Red': (0.35, 0.02, 0.02), 'Floor': (0.06, 0.06, 0.05), 'Rust': (0.12, 0.07, 0.05), 'Plate': (0.5, 0.4, 0.05), 'Rope': (0.3, 0.25, 0.15),
        'Seat': (0.10, 0.12, 0.08), 'Steel': (0.2, 0.2, 0.2), 'Glass': (0.3, 0.35, 0.35), 'Dial': (0.02, 0.02, 0.02)}

# ---- wheels, bed and canvas ---------------------------------------------------------------------------------------------------------------------
FRONT_AXLE, REAR_AXLE, RADIUS = 2193.0, -1640.0, 469.5
BED = (-2985.0, 440.0)                                                    # from its tailboard to its front board, outside
FLOOR, TOP, WIDE = 1146.0, 1843.0, 1060.0                                 # the bed's floor, the boards' top, their outer face
SPARE = (255.0, 1338.0, 650.0)
JOINT = 1945                                                              # where the bonnet begins
POSTS = np.linspace(BED[1] - 26, BED[0] + 26, 5)
EYES = np.linspace(405.0, -2950.0, 9)                                    # an eyelet at each post and between two, the hooks half way
HOOKS = (EYES[1:] + EYES[:-1]) / 2
HEM, EYE, STITCH = 1690.0, 36.0, 60.0                                     # the hem's lowest height; over it the eyelets and the seam
HOOK_Y = 1330.0
CLOTH = WIDE + 40.0                                                       # x of the canvas's outer face at the hem


def drawn(z):
    """1 at an eyelet, where the rope draws the hem down and in, 0 half way to the next."""
    k = np.interp(-np.clip(np.asarray(z, float), EYES[-1], EYES[0]), -EYES, np.arange(len(EYES)))
    return 0.5 + 0.5 * np.cos(2 * np.pi * k)


def hem(z):
    return HEM + 20 * (1 - drawn(z))


def cloth(z, y):
    """x of the canvas's outer face near the hem."""
    return CLOTH - 9 * drawn(z) * np.exp(-(y - hem(z)) / 60)


def lacing(step=90.0, near=True):
    """The rope's middle on the right hand side, from the first eyelet to the last: out of one, down under a hook, up and in through the next."""
    todo = []
    for i, zh in enumerate(HOOKS):
        z0, z1 = EYES[i], EYES[i + 1]
        y0, y1 = float(hem(z0)) + EYE, float(hem(z1)) + EYE
        way = np.sign(z1 - z0)
        P = [(cloth(z0, y0) - 10, y0 + 2, z0), (cloth(z0, y0) + 9, y0 - 5, z0 + way * 5), (cloth(z0, y0) + 9, y0 - 26, z0 + way * 16), (WIDE + 25, HEM - 30, z0 + way * 50)]
        tilt = np.arctan2(y0 - HOOK_Y, abs(z0 - zh))
        for t in np.linspace(-0.8 * tilt, 0.8 * tilt, 5):
            P.append((WIDE + 17, HOOK_Y - 12.5 * np.cos(t), zh + way * 12.5 * np.sin(t)))
        P += [(WIDE + 25, HEM - 30, z1 - way * 50), (cloth(z1, y1) + 9, y1 - 26, z1 - way * 16), (cloth(z1, y1) + 9, y1 - 5, z1 - way * 5), (cloth(z1, y1) - 10, y1 + 2, z1)]
        P = np.array(P, float)
        s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
        u = np.arange(0, s[-1], 1.0)
        Q = np.stack([np.interp(u, s, P[:, k]) for k in range(3)], 1)
        for _ in range(8 if near else 2):                                 # its bends are round
            Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        # points where it bends, few on the straight: the strands are painted (three of real strands would cost 17,000 vertices, as on the Opel)
        n = max(int(round((len(Q) + 700) / step)), 4)
        todo.append(even(Q, n + 1, 130.0))
    return todo


def text(level):
    """The whole lorry at a level as Sculta's text."""
    L = cs._STATE['L'] = level
    cs._STATE['corner'] = (5, 3, 2, 1)[L]
    out = ['# Written by tools/bedford_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
           'def side(p,y0,y1) = extrude2d(p,-y1,-y0) | rot(90,0,0)', 'def yz(p,x0,x1) = extrude2d(p,x0,x1) | rot(90,0,90)']

    def let(name, e):
        out.append('%s = %s' % (name, e))

    def part(name, mat, *e, last=3, first=0):
        """A part of all the expressions e, for the levels first to last."""
        if not first <= L <= last:
            return
        e = [x for x in e if x]
        q = '(%s)' % e[0] if len(e) == 1 else '[' + ','.join(e) + ']'
        out.append('%s = %s%s | mat("%s",color=%s,roughness=0.7)' % (name, q, '' if name == 'Box04__rope' else ' | unwrap()', mat, MATS[mat]))

    from bedford_parts import parts
    parts(sys.modules[__name__], L, let, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['bedford_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'BedfordOYD_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
