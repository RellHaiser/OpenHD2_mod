"""The shape of the M3, the American army's half-track personnel carrier, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/halftrack_source.py LEVEL DIR        writes DIR/M3Halftrack_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_halftrack.py calls text(LEVEL) and does the rest. The parts are in halftrack_parts.py.

The body is flat armour, bolted together. Its walls stand upright, and seen from above each side has three lines: the crew's room, the cab, the bonnet (WALLS). A wall is an
outline along such a line; wall() stands it up, on_wall() finds a place on it. The helpers are citroen_source.py's and sdkfz251_source.py's.

Millimetres; here X is to the car's right, Y up, Z ahead, X 0 the middle. A part is named <frame of the game>__<part>, after the frames of la_halftruck. The game's half-track
has the right length and height, but is 1.12 times too wide. Its width, seats in the cab, doors and hit zones are kept, and the shape between them is the real one.
"""
import os
import sys

import numpy as np

import citroen_source as cs
from citroen_source import (box, cutter, cutter_end, even, f, net, outline, pt, pts, pushed, rod, seg, sheet, smooth, spline, strip, turned)      # noqa: F401
from sdkfz251_source import Plate, facets, hull_of, tube      # noqa: F401

# ---- what runs: axles by their number, as the game has them: along, height of the axle in the model, how far it hangs in the game, radius the game reads
FRONT_AXLE, AXLE_Y, FWHEEL = 1905.0, 516.0, 476.0
DROP = {0: 0.232, 1: 0.050, 2: 0.130, 3: 0.123, 4: 0.114, 5: 0.106, 6: 0.180}
AXLE = {1: (-534.0, 697.0), 2: (-1035.0, 216.0), 3: (-1425.0, 216.0), 4: (-1875.0, 216.0), 5: (-2265.0, 216.0), 6: (-2640.0, 697.0)}
ROAD = tuple(AXLE[i][0] for i in (2, 3, 4, 5))
WHEEL, SPROCKET, TEETH, IDLER = 150.0, 285.0, 300.0, 262.0      # the real radii; build_halftrack.py tells how the game still reads its own
LOWER = {1: 0.0, 2: 14.0, 3: 14.0, 4: 14.0, 5: 14.0, 6: -55.0}      # so far below its axle a wheel is drawn
MID = 880.0                                                                # the tracks' middle, and the front wheels'
FRONT_X = 950.0
TRACK = (705.0, 1055.0)
HANG = {i: (z, y - DROP[i] * 1e3 - LOWER[i]) for i, (z, y) in AXLE.items()}      # where the wheels are seen in the game

# ---- the walls: (X, Z) of a line's rear end, how far it turns inwards ahead (degrees), its length
WALLS = {'room': (1098.0, -3090.0, 0.0, 2910.0), 'cab': (1098.0, -180.0, 13.65, 818.0), 'hood': (905.0, 615.0, 12.51, 1870.0)}
T = 13.0                                                                   # how thick the plates are (6 mm really: they would look like paper)
TOP, BELT, FLOOR, CAB_FLOOR = 1904.0, 983.0, 1000.0, 700.0
ROOM = -404.0                                                              # where the crew room's floor begins
STEP = 492.0
COWL_Y, COWL_Z = 1365.0, 615.0                                             # the bonnet's rear edge, below the windscreen
NOSE = ((1165.0, 2215.0), (640.0, 2440.0))                                 # the grille's face: top and foot (Y, Z)
SCREEN = ((1388.0, 600.0), (1836.0, 427.0), 884.0)                         # the windscreen's frame: foot, top, half width
DOOR = (-117.0, 478.0, 921.0, 1437.0)                                      # the cab's doors: from Z to Z, from Y to Y


def line(which):
    x, z, turn, long = WALLS[which]
    q = np.radians(turn)
    return np.array((x, z)), np.array((-np.sin(q), np.cos(q))), np.array((np.cos(q), np.sin(q)))


def on_wall(which, s, y, u=None, z=None, h=0.0):
    """A place on a wall of the side s: at the height y, at u along the wall or at z; `h` out of it."""
    at, along, out = line(which)
    if u is None:
        u = (z - at[1]) / along[1]
    q = at + along * u + out * h
    return np.array((s * q[0], y, q[1]))


def out_of(which, s):
    o = line(which)[2]
    return np.array((s * o[0], 0.0, o[1]))


def along_z(which, z):
    """How far along a wall the place z is."""
    at, along, _ = line(which)
    return (z - at[1]) / along[1]


def poly(P):
    return '[' + ','.join('(%s,%s)' % (f(a), f(b)) for a, b in P) + ']'


def wall(which, s, P, t=T, out=0.0, holes=()):
    """A plate on a wall: its outline (Z, Y) with holes, its outside `out` of the wall's."""
    x, z0, turn, _ = WALLS[which]
    U = lambda Q: [(along_z(which, z), y) for z, y in Q]                      # noqa: E731
    a, b = sorted((s * out, s * (out - t)))
    return 'extrude2d(%s,%s,%s%s) | rot(90,0,0) | rot(0,0,%.3f) | move%s' % (
        poly(U(P)), f(a), f(b), ',holes=[%s]' % ','.join(poly(U(q)) for q in holes) if holes else '', s * turn, pt((s * x, 0, z0)))


def leaning(P, foot, top, d0, d1, holes=()):
    """A plate that leans back, seen from the front: its outline (X, up along it), standing at `foot` (Y, Z) and leaning towards `top`; from d0 to d1 out of it."""
    tilt = np.degrees(np.arctan2(foot[1] - top[1], top[0] - foot[0]))
    Q = lambda q: poly([(-x, v) for x, v in q])                              # noqa: E731
    return 'extrude2d(%s,%s,%s%s) | rot(90,0,90) | rot(0,%.3f,0) | move%s' % (Q(P), f(d0), f(d1), ',holes=[%s]' % ','.join(Q(q) for q in holes) if holes else '', -tilt, pt((0, *foot)))


def lean_at(foot, top, x, v, h=0.0):
    """The place of (x, v) on such a plate, h out of it."""
    d = np.array((top[0] - foot[0], top[1] - foot[1]))
    d = d / np.linalg.norm(d)
    q = np.array(foot) + d * v + np.array((-d[1], d[0])) * h
    return np.array((x, q[0], q[1]))


def hood_y(z):
    return COWL_Y - (z - COWL_Z) * (COWL_Y - NOSE[0][0]) / (NOSE[0][1] - COWL_Z)


def hood_x(z):
    """Half the bonnet's width."""
    at, along, _ = line('hood')
    return float(at[0] + along[0] * (z - at[1]) / along[1])


def side_x(z):
    """Half the body's width, wherever along it."""
    return 1098.0 if z < -180 else float(line('cab')[0][0] + line('cab')[1][0] * along_z('cab', z)) if z < COWL_Z else hood_x(z)


BONNET = Plate([(905, 1365, 615), (550, 1165, 2215), (-550, 1165, 2215), (-905, 1365, 615)], (0, 4000, 1500))

# ---- front wing, right hand side: its crown from the side (Z, Y); how far it falls towards the outside (X, down)
CROWN = [(2334, 842), (2322, 890), (2272, 950), (2180, 1006), (2060, 1046), (1920, 1066), (1780, 1060), (1650, 1026), (1510, 952), (1360, 836), (1210, 710), (1070, 596), (950, 520), (858, 490)]
FALL = [(700, 0), (800, 3), (880, 11), (960, 28), (1030, 52), (1080, 78), (1112, 102), (1126, 122), (1124, 150)]


def wing(nu, nv):
    """The wing as nu x nv points, from its front end to the step, from the bonnet outwards."""
    c = spline(np.array([(y, 0, z) for z, y in CROWN], float), 400)[:, [2, 0]]
    d = np.gradient(c, axis=0)
    n = np.stack((d[:, 1], -d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]
    if n[200, 1] < 0:
        n = -n
    a = even(np.array(FALL, float), 60, 40)
    w = np.linspace(0, 1, 400)
    out = []
    for i in even(np.stack((c[:, 0], c[:, 1], w * 399), 1), nu, 260)[:, 2].round().astype(int):
        z = c[i, 0]
        inner = side_x(z) - 14
        flat = np.interp(w[i], (0, 0.62, 0.95, 1), (1, 1, 0.36, 0.30))          # the crown gets flat where it runs into the step
        row = []
        for t in np.linspace(0, 1, nv):
            x, down = a[int(round(t * 59))]
            x = inner + (x - 700) * (1128 - inner) / 428
            k = w[i] + 0.075 * max(0, (x - 800) / 328) ** 2.4 * (1 - w[i]) ** 9      # its front corner is round, seen from above
            y_, z_, ny, nz = (np.interp(k, w, q) for q in (c[:, 1], c[:, 0], n[:, 1], n[:, 0]))
            row.append((x, y_ - down * flat * ny, z_ - down * flat * nz))
        out.append(row)
    return np.array(out)


# ---- the lower edge of the crew room's walls, from the front (Z, Y): it leaves the track free
EDGE = [(-180, 470), (-187, 700), (-400, BELT), (-2860, BELT), (-3062, 430)]
TUB = 640.0                                                                # the walls between the tracks
REAR = -3090.0
DOORWAY = (400.0, 1054.0)                                                  # the rear door: half its width, its sill
SEATS = np.array((-1110.0, -1525.0, -1940.0, -2355.0, -2770.0))            # the middles of the five seats on each side
BENCH = 1226.0                                                             # their height
LAMP = (668.0, 1132.0, 2196.0)
HOOPS = (-660.0, -1830.0, -3000.0)
RACK = (1229.0, -3080.0, -505.0)
DIALS = ((-770.0, 1300.0, 40.0), (-560.0, 1300.0, 52.0), (-410.0, 1300.0, 52.0), (-300.0, 1330.0, 26.0), (-300.0, 1270.0, 26.0))
DASH_Z = 560.0
MINES = {1: (-760, -1010, -1260, -1510, -2010), -1: (-760, -1010, -1510)}   # those in the racks

MATS = {'Paint': (0.09, 0.09, 0.06), 'Inside': (0.10, 0.10, 0.07), 'Floor': (0.10, 0.10, 0.07), 'Wood': (0.25, 0.16, 0.08), 'Canvas': (0.28, 0.25, 0.15), 'Rope': (0.3, 0.26, 0.2), 'Chassis': (0.04, 0.04, 0.03),
        'Rubber': (0.03, 0.03, 0.03), 'Black': (0.015, 0.015, 0.015), 'Lens': (0.7, 0.7, 0.6), 'Red': (0.35, 0.02, 0.02), 'Rust': (0.15, 0.08, 0.05), 'Mine': (0.3, 0.26, 0.05),
        'Seat': (0.12, 0.12, 0.08), 'Steel': (0.2, 0.2, 0.2), 'Dial': (0.02, 0.02, 0.02), 'Plate': (0.03, 0.03, 0.03)}


def text(level):
    """The whole car at a level as Sculta's text."""
    L = cs._STATE['L'] = level
    cs._STATE['corner'] = (4, 2, 1, 0)[L]
    out = ['# Written by tools/halftrack_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
           'def side(p,y0,y1) = extrude2d(p,-y1,-y0) | rot(90,0,0)', 'def yz(p,x0,x1) = extrude2d(p,x0,x1) | rot(90,0,90)']
    from halftrack_parts import PLAIN, parts

    def part(name, mat, *e, last=3, first=0):
        """A part of all the expressions e, for the levels first to last."""
        if not first <= L <= last:
            return
        e = [x for x in e if x]
        q = '(%s)' % e[0] if len(e) == 1 else '[' + ','.join(e) + ']'
        out.append('%s = %s%s | mat("%s",color=%s,roughness=0.7)' % (name, q, '' if name.split('__')[1] in PLAIN else ' | unwrap()', mat, MATS[mat]))
    parts(sys.modules[__name__], L, part)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['halftrack_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'M3Halftrack_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
