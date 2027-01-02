"""The shape of the Autocannone da 20/65 su FIAT-SPA 38R, an Italian lorry with a 2 cm Breda on its bed, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/spa38_source.py LEVEL DIR        writes DIR/Spa38_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_spa38.py calls text(LEVEL) and does the rest. The lorry's parts are in spa38_parts.py, the gun's in breda20_parts.py.

Wheelbase 3.50 m, length 5.78 m, tyres 210-20 and the bed's boards, 67 cm high, are the real lorry's; the rest was measured from four side views and from photographs of
the front and the rear. The cab is open at its sides above the doors, as all of them show it. The axles stand 10 cm behind the game's Opel's front one.

Millimetres; here X is to the lorry's right, Y up, Z ahead, X 0 the middle between the wheels. A part is named <frame of the game>__<part>.
"""
import os
import sys

import numpy as np

import citroen_source as cs
from citroen_source import (box, cutter, cutter_end, even, f, net, outline, pt, pts, pushed, rod, seg, sheet, smooth, spline, strip, turned)      # noqa: F401

BACK, UP = -240.0, 130.0                                                  # how far the cab's people stand behind the Opel's, and above them
FRONT_AXLE, REAR_AXLE, AXLE_Y = 2180.0, -1400.0, 465.0
TRACK = (790.0, 800.0)                                                    # half of it, in front and behind

# ---- the cab's wall from above, its right half: (X, Z) from the middle of the back to the windscreen
REAR_Z, SCREEN_Z = 495.0, 1548.0
_arc = [(690 + 90 * np.sin(t), 585 - 90 * np.cos(t)) for t in np.linspace(0, np.pi / 2, 9)]
PLAN = np.array(_arc + [(780, 800), (779, 1000), (771, 1250), (756, 1450), (738, SCREEN_Z)], float)
LOW, SILL = 776.0, 1490.0                                                 # the wall's lower edge, the edge of doors and openings


def side_x(z, y=0.0):
    """Half width of cab and bonnet at z."""
    if z > SCREEN_Z:
        q = section(z)
        return float(np.interp(y, q[:, 1], q[:, 0]))
    return float(np.interp(z, PLAN[:, 1], PLAN[:, 0]))


_EAVE = np.array([(470, 2194), (900, 2200), (1300, 2184), (SCREEN_Z, 2156), (1642, 2128)], float)
_CROWN = np.array([(470, 2322), (540, 2338), (900, 2346), (1250, 2328), (1450, 2286), (1560, 2240), (1620, 2196), (1642, 2172)], float)


def eave(z):
    return float(smooth([z], _EAVE[:, 0], _EAVE[:, 1])[0])


def wall(n, m, z0=REAR_Z, z1=SCREEN_Z, top=None, bottom=LOW):
    """The side of the cab as n x m points, from the rear corner to the front, from below to the eaves."""
    p = np.array([q for q in PLAN if z0 <= q[1] <= z1])
    p = even(p, n, 260)
    return np.array([[(x, y, z) for y in np.linspace(bottom, top or eave(z) - 6, m)] for x, z in p])


def roof(n, m, inset=0.0):
    """The roof with its lip: from behind to the visor, each row from the right eave over the middle to the left one."""
    z = np.array([474, 498, 528, 560, 600, 760, 950, 1120, 1270, 1390, 1480, 1545, 1590, 1620, 1642], float)
    if n < len(z):
        z = z[list({10: (0, 2, 4, 6, 8, 9, 10, 11, 12, 14), 7: (0, 3, 6, 8, 10, 12, 14), 5: (0, 4, 8, 11, 14)}[n])]
    rows = []
    for s in z:
        w = float(np.interp(s, PLAN[:, 1], PLAN[:, 0])) if s < SCREEN_Z else float(np.interp(s, (SCREEN_Z, 1600, 1642), (738, 728, 706)))
        w += 15
        e, c = eave(s), float(smooth([s], _CROWN[:, 0], _CROWN[:, 1])[0])
        a = np.linspace(0, np.pi / 2, 60)
        top = np.stack((w * np.cos(a).clip(0) ** (2 / 2.5), e + (c - e) * np.sin(a) ** (2 / 2.2)), 1)
        q = np.vstack(([(w, e - 26)], even(top, m - 1, 120)))
        q = np.stack((q[:, 0], q[:, 1], np.full(len(q), s)), 1)
        rows.append(np.vstack((q, (q * (-1, 1, 1))[-2::-1])))
    return np.array(rows)


# ---- cowl and bonnet: station: half width, height of the corner, of the middle, radius of the corner, lower edge
BODY = np.array([
    (1540, 737, 1470, 1500, 26, 776), (1572, 722, 1466, 1502, 34, 776), (1612, 672, 1458, 1505, 44, 780), (1650, 634, 1452, 1506, 46, 788), (1700, 606, 1446, 1506, 44, 800),
    (2150, 480, 1414, 1503, 40, 845), (2600, 354, 1383, 1498, 36, 884)], float)
JOINT, FRONT_Z = 1670.0, 2598.0                                           # where the bonnet begins and ends


def section(s, n=0):
    """The right half of cowl or bonnet at s, from the lower edge to the middle of the top."""
    w, e, p, r, lo = [float(np.interp(s, BODY[:, 0], BODY[:, i])) for i in range(1, 6)]
    A, B, C = np.array((w - 8, lo)), np.array((w, e)), np.array((0.0, p))
    u, v = (A - B) / np.linalg.norm(A - B), (C - B) / np.linalg.norm(C - B)
    half = np.arccos(np.clip(u @ v, -1, 1)) / 2
    d = r / np.tan(half)
    o = B + (u + v) / np.linalg.norm(u + v) * r / np.sin(half)
    a0, a1 = (np.arctan2(*(q - o)[::-1]) for q in (B + u * d, B + v * d))
    t = np.linspace(a0, a1, 14)
    arc = o + r * np.stack((np.cos(t), np.sin(t)), 1)
    q = np.vstack((A, arc, C))
    if n:
        q = even(q, n, 420)
    return np.stack((q[:, 0], q[:, 1], np.full(len(q), s)), 1)


def skin(z0, z1, ns, nq, at=None):
    """The skin between z0 and z1 as rows of points from the right lower edge over the top to the left one."""
    rows = []
    for s in np.linspace(z0, z1, ns) if at is None else at:
        h = section(s, nq)
        rows.append(np.vstack((h, (h * (-1, 1, 1))[-2::-1])))
    return np.array(rows)


def on_side(P, out=0.0, s=1):
    return [(s * (side_x(z, y) + out), y, z) for z, y in P]


# ---- the windscreen: a flat frame with two halves, leaning a little
def on_screen(x, y, out=0.0):
    return np.array((x, y, 1560.0 - (y - 1500) * 0.030 + out))


SCREEN = (722.0, 1512.0, 2136.0)                                          # half width, lower and upper edge
BAR_Y = 1706.0                                                            # the bar across it

# ---- the radiator's shell: from the bonnet's front edge forward, round the edge and in to the grille's opening
SHELL_Z, OPEN = 2652.0, (286.0, 716.0, 1318.0)                            # the shell's face; the opening: half width, lower and upper edge
FOOT = 596.0
RINGS = [(0.0, -54, 0), (0.0, -14, 0), (0.10, -3, 0), (0.24, 0, 0), (1.0, 0, 0), (1.0, -34, 0)]


def ring(n, m):
    """The shell's outline (m 0), the opening's (m 1) or one between: 2 (2 n + 3) - 2 points from the middle of the foot up the right side and down the left one."""
    w, e, p = 357.0, 1386.0, 1501.0
    x, y0, y1 = OPEN
    A = np.vstack(([(0, FOOT)], [(w - 20, FOOT), (w, FOOT + 22)], [(w, y) for y in np.linspace(FOOT + 60, e - 12, n + 1)], [(w - 8, e + 6), (w - 24, e + 14)], [(w * q, p - (p - e - 14) * q / 0.93) for q in np.linspace(0.62, 0, n)]))
    O = np.vstack(([(0, y0)], [(x - 6, y0), (x, y0 + 5)], [(x, y) for y in np.linspace(y0 + 30, y1 - 24, n + 1)], [(x, y1 - 5), (x - 6, y1)], [(x * q, y1) for q in np.linspace(0.62, 0, n)]))
    h = A * (1 - m) + O * m
    return np.vstack((h, (h * (-1, 1))[-2:0:-1]))


def nose(n, rows):
    return np.array([[(x, y, SHELL_Z + dz) for x, y in ring(n, m)] for m, dz, _ in rows])


# ---- the front wing, right hand side: its crown from the side (Z, Y), and what a cut across it looks like (X, how far below the crown)
# The front wing from the side, as the photograph of 1937 from straight beside it shows: an arc about the wheel, its lip an even 6 cm clear of the tyre. (Angle from
# ahead, distance from the axle); then what lies across it: from the middle of the lorry, below the crown
_ARC = [(37, 639), (45, 672), (60, 650), (75, 635), (90, 628), (105, 628), (120, 628), (135, 628), (150, 630), (165, 634), (180, 638), (184, 640)]
CROWN = [(FRONT_AXLE + r * np.cos(np.radians(t)), AXLE_Y + r * np.sin(np.radians(t))) for t, r in _ARC]
ACROSS = [(938, 98), (951, 89), (950, 71), (936, 46), (908, 23), (866, 7), (806, 0), (730, 0), (640, 10), (540, 30)]


def wing(nu, nv):
    """The wing as nu x nv points, from its front end to its rear one."""
    c = spline(np.array([(y, 0, z) for z, y in CROWN], float), 400)[:, [2, 0]]
    d = np.gradient(c, axis=0)
    n = np.stack((d[:, 1], -d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]
    if n[200, 1] < 0:
        n = -n
    a = even(np.array(ACROSS, float), nv, 50)
    pick = np.linspace(0, 399, nu).round().astype(int)
    tip = lambda i: 1 - 0.20 * max(0.0, 1 - i / 110) ** 2.2                 # the front end is narrower  # noqa: E731
    return np.array([[(540 + (x - 540) * tip(i), c[i, 1] - drop * n[i, 1], c[i, 0] - drop * n[i, 0]) for x, drop in a] for i in pick])


REAR_R = 548.0
REAR_ACROSS = [(1046, -26), (1058, -14), (1060, 2), (1050, 16), (1026, 22), (940, 22), (820, 22), (700, 22), (590, 22), (566, 20)]


def rear_wing(nu, nv):
    """The rear wing: an arc about the axle that runs out straight behind, flat across."""
    a = even(np.array(REAR_ACROSS, float), nv, 40)
    out = []
    for t in np.linspace(14, 186, nu):
        q, over = np.radians(min(t, 150)), max(t - 150, 0) * 9.8
        out.append([(x, AXLE_Y + (REAR_R + r) * np.sin(q) - over * np.cos(np.radians(34)), REAR_AXLE + (REAR_R + r) * np.cos(q) - over * np.sin(np.radians(34))) for x, r in a])
    return np.array(out)


# ---- outlines, from the side: (Z, Y); the rear window: (X, Y)
DOOR = [(850, 806), (850, SILL + 40), (1460, SILL + 40), (1460, 806)], (24, 4, 4, 24)
WINDOW = [(660, SILL), (660, 2140), (1508, 2118), (1508, SILL)], (70, 60, 24, 20)
BACKLIGHT = [(-172, 1786), (-172, 2006), (172, 2006), (172, 1786)], (18, 18, 18, 18)
LOUVRES = np.linspace(1752, 2470, 21)                                     # the slots in the bonnet's sides
SLOT_Y = (966.0, 1236.0)                                                  # how high they go at the rear end
UPPER = np.linspace(1760, 2480, 31)                                       # the small ones above them
HINGE_Y = (900.0, 1390.0)
LAMP = (596.0, 1030.0, 2700.0)                                             # the headlamps: the middle of the rim
GUARD = (2762.0, 300.0, (1142.0, 972.0, 800.0))                           # the bars before the radiator: how far ahead, the uprights, their heights
PLATE = (0.0, 1057.0)                                                      # the number plate's middle
WHEEL_AT = (375.0, 1545.0, 1209.0)                                        # the steering wheel: this lorry is driven from the right

# ---- the bed
BED = (-2962.0, 448.0)                                                    # from its tailboard to its front board, outside
FLOOR, TOP, WIDE = 1050.0, 1712.0, 1040.0                                 # the floor, the boards' top, their outer face
ROWS = 7                                                                  # boards above each other
POSTS = (398.0, -428.0, -1254.0, -2080.0, -2906.0)                        # the irons on the sides
SPARE = (560.0, 524.0, -196.0)                                            # the spare wheel lies under the bed, on the right

MATS = {'Paint': (0.26, 0.20, 0.11), 'Inside': (0.24, 0.19, 0.11), 'Wood': (0.24, 0.18, 0.10), 'Chassis': (0.10, 0.08, 0.06), 'Crate': (0.3, 0.22, 0.12), 'Plank': (0.28, 0.22, 0.14),
        'Chrome': (0.4, 0.4, 0.4), 'Rubber': (0.03, 0.03, 0.03), 'Black': (0.015, 0.015, 0.015), 'Lens': (0.7, 0.7, 0.6), 'Red': (0.35, 0.02, 0.02), 'Floor': (0.06, 0.06, 0.05),
        'Seat': (0.14, 0.09, 0.05), 'Plate': (0.6, 0.6, 0.55), 'Steel': (0.2, 0.17, 0.11), 'Glass': (0.3, 0.35, 0.35), 'Mesh': (0.05, 0.05, 0.05), 'Dial': (0.02, 0.02, 0.02),
        'Gun': (0.03, 0.03, 0.035), 'Mount': (0.25, 0.19, 0.10), 'Brass': (0.5, 0.35, 0.12)}


def text(level):
    """Lorry and gun at a level as Sculta's text."""
    L = cs._STATE['L'] = level
    cs._STATE['corner'] = (5, 3, 2, 1)[L]
    out = ['# Written by tools/spa38_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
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

    from breda20_parts import gun
    from spa38_parts import parts
    parts(sys.modules[__name__], L, let, part)
    gun(sys.modules[__name__], L, let, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['spa38_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'Spa38_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
