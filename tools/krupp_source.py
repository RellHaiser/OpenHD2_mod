"""The shape of the Krupp L 2 H 143 "Protze" as a Kfz. 70, the German army's light six-wheeled lorry, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/krupp_source.py LEVEL DIR        writes DIR/KruppProtze_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_krupp.py calls text(LEVEL) and does the rest. The parts are in krupp_parts.py.

As on the Bedford (bedford_source.py) cowl and bonnet are one skin through a row of cross-sections and the wings are nets of points. Measured from the side view in the
army's handbook D 600, whose camera was found from what is known of the lorry, and checked against photographs of three that are left. The game's Krupp is 1.09 times as
large as the real one, wheels, bed and all; only its cab had been pressed 12 cm flat. This one has the game's size throughout.

Millimetres; here X is to the lorry's right, Y up, Z ahead, X 0 the middle between the wheels. A part is named <frame of the game>__<part>.
"""
import os
import sys

import numpy as np

import citroen_source as cs
from citroen_source import (box, cutter, cutter_end, even, f, net, outline, pt, pts, pushed, rod, seg, sheet, smooth, spline, strip, turned)      # noqa: F401

# ---- the wheels: the game's places
AXLES, AXLE_Y, RADIUS = (1775.0, -904.0, -1873.0), 508.0, 464.0
HUB_X = 938.0
SPARE = (938.0, 715.0, 363.0)

# ---- the skin of cowl and bonnet: station: half width at the waist, height of the waist, of the middle, roundness, how much the top falls to the sides like a roof,
# half width at the lower edge
BODY = [
    (1095, 770, 1408, 1470, 7.0, 6, 770),
    (1125, 769, 1404, 1468, 6.6, 6, 769),
    (1165, 752, 1384, 1462, 5.6, 8, 756),
    (1230, 704, 1326, 1446, 4.4, 10, 712),
    (1310, 648, 1246, 1424, 3.7, 16, 658),
    (1400, 604, 1176, 1394, 3.5, 24, 614),
    (1600, 552, 1080, 1312, 3.5, 34, 562),
    (1800, 508, 1006, 1222, 3.6, 42, 516),
    (2000, 462, 942, 1132, 3.8, 50, 468),
    (2160, 424, 896, 1064, 4.1, 55, 428),
    (2300, 388, 860, 1010, 4.5, 58, 390),
]
_B = np.array(BODY, float)
BACK, JOINT, FRONT_Z = 1095, 1400, 2300


def low(s):
    """The skin's lower edge: down to the sill and the frame."""
    return float(np.interp(s, (1095, 1400, 2300), (560, 560, 540)))


def section(s, n=0):
    """The right half of the cross-section at s, from the lower edge to the middle of the top: points (X, Y, Z)."""
    wb, yb, yt, e, ridge, w0 = [float(smooth([s], _B[:, 0], _B[:, i])[0]) for i in range(1, 7)]
    y0 = low(s)
    t = np.linspace(0, 1, 40)
    side = np.stack((w0 + (wb - w0) * t, y0 + (yb - y0) * t), 1)
    a = np.linspace(0, np.pi / 2, 90)[1:]
    top = np.stack((wb * np.cos(a).clip(0) ** (2 / e), yb + (yt - yb) * np.sin(a) ** (2 / e)), 1)
    u = np.sqrt((top[:, 0] / wb) ** 2 + 0.0025) - 0.05
    top[:, 1] -= ridge * u * np.clip((top[:, 1] - yb) / (0.7 * (yt - yb)), 0, 1)
    q = np.vstack((side, top))
    if n:
        q = even(q, n, 90)
    return np.stack((q[:, 0], q[:, 1], np.full(len(q), float(s))), 1)


def stations(n, z0, z1):
    s = np.linspace(z0, z1, 1500)
    q = np.stack((s, smooth(s, _B[:, 0], _B[:, 3]), smooth(s, _B[:, 0], _B[:, 1])), 1)
    d = np.linalg.norm(np.diff(q, axis=0), axis=1)
    v = np.diff(q, axis=0) / d[:, None]
    t = np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))
    t = np.convolve(np.concatenate((t, [0])), np.ones(20) / 20, 'same')
    c = np.concatenate(([0], np.cumsum(d + 260 * t)))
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


def top_y(z, x=0.0):
    """Height of the skin at z, x."""
    q = section(z)[::-1]
    return float(np.interp(abs(x), q[:, 0], q[:, 1]))


def on_side(P, out=0.0, s=1):
    return [(s * (side_x(z, y) + out), y, z) for z, y in P]


# ---- the grille's shell: its face leans back; the right half of what it looks like from the front, and the two fields of slots in it
def face_z(y):
    return 2386.0 - (y - 500.0) * 0.135


SLOTS = [(20, 562), (318, 562), (336, 596), (336, 872), (120, 912), (84, 880), (56, 800)], (8, 26, 18, 30, 24, 30, 30)
SLOT_YS = np.linspace(586, 882, 12)
BOSS_Y = 812.0
LAMP = (607.0, 892.0, 2420.0)                                             # the headlamps, at the front of their glass

# ---- the windscreen, leaning back by 7 degrees: its foot and top (Y, Z), half width
SCREEN = ((1476.0, 1106.0), (1912.0, 1052.0), 768.0)


def on_screen(x, y, out=0.0):
    (y0, z0), (y1, z1), _ = SCREEN
    n = np.array((0, z0 - z1, y1 - y0)) / np.hypot(z0 - z1, y1 - y0)
    return np.array((x, y, z0 + (z1 - z0) * (y - y0) / (y1 - y0)), float) + n * out


# ---- front wing, right hand side: its crown from the side (Z, Y), and what a cut across it looks like (X, how far below the crown)
CROWN = [(2268, 612), (2276, 700), (2244, 806), (2176, 912), (2084, 996), (1964, 1056), (1826, 1090), (1690, 1090), (1560, 1050), (1450, 978), (1360, 880), (1288, 760), (1236, 620), (1206, 470)]
ACROSS = [(1110, 88), (1121, 66), (1118, 38), (1100, 14), (1062, 3), (1000, 0), (910, 2), (806, 10), (712, 24)]


def wing(nu, nv, first=0):
    """The wing as nu x nv points, from its front lower end to the step."""
    c = spline(np.array([(y, 0, z) for z, y in CROWN], float), 400)
    c = c[:, [2, 0]]
    d = np.gradient(c, axis=0)
    n = np.stack((d[:, 1], -d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]       # outwards: up where the crown is
    if n[200, 1] < 0:
        n = -n
    a = even(np.array(ACROSS[first:], float), nv, 50)
    pick = np.linspace(0, 399, nu).round().astype(int)
    nose = np.exp(-np.linspace(0, 1, 400) * 9)          # the front end is round: both edges draw in
    out = []
    for i in pick:
        out.append([(np.interp(1 - 0.32 * nose[i], (0, 1), (930, x)), c[i, 1] - (drop + 16 * nose[i] * abs(x - 930) / 200) * n[i, 1],
                     c[i, 0] - (drop + 16 * nose[i] * abs(x - 930) / 200) * n[i, 0]) for x, drop in a])
    return np.array(out)


# ---- the cab's side below the opening, with the high piece beside the seats; the guard round the front of the spare wheel
GUARD_R = 494.0


def guard(n, a0=-24.0, a1=112.0, r=GUARD_R):
    """(Z, Y) round the spare wheel, from below in front of it to above it."""
    t = np.radians(np.linspace(a0, a1, n))
    return np.stack((SPARE[2] + r * np.cos(t), SPARE[1] + r * np.sin(t)), 1)


FLOOR, SEAT_Y = 680.0, 866.0                                              # the cab's floor, the seats' cushions at the back
WHEEL_AT, WHEEL_TILT = (-440.0, 1268.0, 835.0), np.radians(19)            # the steering wheel, from upright
DIALS = ((-176.0, 1300.0, 56.0), (-40.0, 1306.0, 38.0), (58.0, 1306.0, 38.0), (156.0, 1306.0, 38.0))
DASH_Z = 1062.0

# ---- the bed
BED = (-2830.0, 0.0)                                                      # rear and front, outside
X, BOTTOM, SEAM, TOP, DECK = 1070.0, 720.0, 1108.0, 1690.0, 916.0          # outer face; underside, where the upper boards begin, top; the floor
GATE_X, GATE_Y = 596.0, (820.0, 1226.0)                                   # the two leaves of the tailgate
ARCH = [(-304, 490), (-370, 720), (-450, 1000), (-480, 1058), (-532, 1090), (-2232, 1090), (-2286, 1058), (-2314, 1000), (-2368, 730), (-2462, 540)]
BENCH = (604.0, 1000.0, 1146.0)                                           # from X to X, its top
POSTS = (-34.0, -724.0, -1415.0, -2106.0, -2796.0)
BOARDS = 5                                                                # above the seam
HOOKS = np.linspace(-190.0, -2640.0, 8)
PLATE = (-828.0, 968.0)                                                   # the rear number plate, X and Y

MATS = {'Paint': (0.05, 0.055, 0.06), 'Inside': (0.07, 0.075, 0.08), 'Wood': (0.12, 0.09, 0.06), 'Canvas': (0.25, 0.24, 0.18), 'Chassis': (0.03, 0.03, 0.03), 'Chrome': (0.4, 0.4, 0.4),
        'Rubber': (0.03, 0.03, 0.03), 'Black': (0.015, 0.015, 0.015), 'Lens': (0.7, 0.7, 0.6), 'Red': (0.35, 0.02, 0.02), 'Floor': (0.06, 0.06, 0.06), 'Rust': (0.12, 0.07, 0.05), 'Plate': (0.7, 0.7, 0.65),
        'Seat': (0.07, 0.05, 0.04), 'Steel': (0.2, 0.2, 0.2), 'Glass': (0.3, 0.35, 0.35), 'Dial': (0.02, 0.02, 0.02), 'Leather': (0.2, 0.12, 0.06)}


def text(level):
    """The whole lorry at a level as Sculta's text."""
    L = cs._STATE['L'] = level
    cs._STATE['corner'] = (5, 3, 2, 1)[L]
    out = ['# Written by tools/krupp_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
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

    from krupp_parts import parts
    parts(sys.modules[__name__], L, let, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['krupp_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'KruppProtze_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
