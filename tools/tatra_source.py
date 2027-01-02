"""The shape of the Tatra 57 A roadster of 1935 to 1938, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/tatra_source.py LEVEL DIR        writes DIR/Tatra57A_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_tatra.py calls text(LEVEL) and does the rest.

Made the way of the Opel Admiral: the body is one skin through a row of cross-sections (BODY); each wing is a net of points, here worked out from three lines along the wing, the edge of
its opening, its crown and its seam with the body (FRONT, REAR). The front wings' nets run on into the running boards, as on the car. New here are the openings of an open car: the
cockpit's rim (RIM), the hatch of the rumble seat (HATCH) and the hollow of the spare wheel in the tail. The curves and the writers of Sculta's text are citroen_source.py's own.
The outside is listed in tatra_parts.py, cabin, underside and wheels in tatra_inside.py.

Millimetres; X is to the car's right, Y up, Z ahead, as in the game. The tables count Z from the front axle, which stands at AXLE: they were measured in four photos whose cameras were
worked out from points that several of them show. The real car: wheelbase 2.55 m, track 1.20 m, 1.55 m wide and 1.30 m high.
A part is named <frame of the game's la_tatra_c>__<part>.
"""
import os
import sys

import numpy as np

import citroen_source as kit
from citroen_source import (bead, box, cutter, cutter_end, cutter_top, eased, even, f, loop, net, outline, pt, pts, pushed, rod, rounded, seg, sheet, smooth, solid_of, spaced, spline,  # noqa: F401
                            strip, stroke, taper, turned)

NEAR = 0.5                                                           # how much of the way from level 1 to the full curves the near level goes
AXLE, REAR_AXLE, RADIUS, TYRE_X = 1275.0, -1275.0, 335.0, 600.0      # the wheels: where they stand, how big they are, the tyres' middle


def placed(rows):
    """A table with its first column, counted from the front axle, turned into the game's Z."""
    return [(r[0] + AXLE, *r[1:]) for r in rows]


# ---- the body's skin ---------------------------------------------------------------------------------------
# Z: half width at the shoulder, its height, height of the middle, roundness (2 an ellipse, more is squarer), lower edge, half width there, how soon the side is at its full width
BODY = placed([
    (377, 206, 890, 994, 3.3, 384, 196, 3.0),
    (370, 214, 890, 1001, 3.2, 382, 204, 3.0),
    (355, 222, 889, 1004, 3.1, 378, 212, 3.0),
    (320, 233, 888, 1006, 3.0, 372, 222, 3.0),
    (260, 248, 886, 1010, 2.9, 365, 235, 3.0),
    (180, 267, 884, 1015, 2.8, 356, 252, 3.0),
    (90, 289, 882, 1021, 2.75, 346, 272, 3.0),
    (0, 312, 880, 1028, 2.7, 338, 293, 3.0),
    (-100, 340, 877, 1036, 2.7, 330, 318, 3.0),
    (-200, 372, 874, 1044, 2.7, 322, 346, 3.0),
    (-300, 405, 871, 1052, 2.7, 314, 377, 3.0),
    (-400, 437, 868, 1060, 2.7, 308, 408, 3.0),
    (-500, 468, 866, 1068, 2.7, 304, 440, 3.0),
    (-600, 497, 864, 1076, 2.7, 301, 470, 3.0),
    (-700, 524, 862, 1083, 2.75, 300, 497, 3.0),
    (-800, 548, 860, 1087, 2.8, 300, 520, 3.0),
    (-900, 569, 858, 1090, 2.85, 300, 541, 3.0),
    (-1000, 583, 856, 1091, 2.9, 300, 555, 3.0),
    (-1300, 600, 852, 1088, 2.9, 300, 572, 3.0),
    (-1640, 606, 846, 1076, 2.8, 300, 578, 3.0),
    (-1900, 603, 834, 1052, 2.7, 300, 576, 3.0),
    (-2200, 592, 814, 1020, 2.6, 300, 566, 3.0),
    (-2400, 580, 798, 985, 2.55, 300, 555, 3.0),
    (-2570, 563, 772, 944, 2.5, 300, 538, 3.0),
    (-2775, 535, 714, 882, 2.45, 300, 510, 3.0),
    (-2947, 503, 618, 772, 2.4, 298, 480, 3.0),
    (-3128, 460, 490, 632, 2.4, 295, 444, 3.0),
    (-3250, 425, 400, 525, 2.4, 292, 416, 2.6),
    (-3330, 395, 346, 436, 2.4, 290, 390, 2.4),
    (-3385, 367, 320, 368, 2.4, 290, 364, 2.2),
    (-3412, 352, 306, 330, 2.4, 290, 350, 2.2),
])
_B = np.array(BODY, float)
NOSE, TAIL = BODY[0][0], BODY[-1][0]
# The middle of the grille seen from the side: height, and how far ahead
GRILLE = [(300, 403), (420, 364), (985, 155), (1100, 112)]

# The tables read at every millimetre: the curves are asked for some hundred thousand times
_Z = np.arange(TAIL - 40, NOSE + 41)
_AT = np.array([smooth(_Z, _B[:, 0], _B[:, i]) for i in range(1, 8)])
_Y = np.arange(0.0, 1400)
_G = AXLE + np.interp(_Y, [q[0] for q in GRILLE], [q[1] for q in GRILLE])
_NOSE = np.interp(_Z, (AXLE - 100, NOSE), (0, 1))
_ROUND = smooth(_Z, [q + AXLE for q in (-3412, -3000, -2600)], (1.0, 0.45, 0))


def grille(x, y):
    """Z of the grille's surface at x, y: it leans back at the top, and its two fields meet at an angle."""
    x = np.abs(np.asarray(x, float))
    bow = np.where(x < 190, 0.24 * (np.hypot(x, 8) - 8), 44 + 0.95 * (x - 190))
    return np.interp(y, _Y, _G) - bow


def bent(s, x, y):
    """How far the cross-section s is bent out of its plane at x, y: the nose to the grille, the tail round from side to side."""
    x = np.abs(np.asarray(x, float))
    nose, tail_ = (np.interp(s, _Z, q) for q in (_NOSE, _ROUND))
    return nose * (grille(x, y) - NOSE) + tail_ * 130 * (x / 600) ** 2


_T = np.linspace(0, 1, 40)
_A = np.linspace(0, np.pi / 2, 60)[1:]
_COS, _SIN = np.log(np.maximum(np.cos(_A), 1e-12)), np.log(np.sin(_A))


def section(s, n=0):
    """The right half of the cross-section at s, from the lower edge to the middle of the top: points (X, Y, Z)."""
    i = min(max(int(s - _Z[0]), 0), len(_Z) - 2)
    u = s - _Z[i]
    wb, yb, yt, e, y0, w0, p = _AT[:, i] * (1 - u) + _AT[:, i + 1] * u
    side = np.stack((w0 + (wb - w0) * (1 - (1 - _T) ** p), y0 + (yb - y0) * _T), 1)
    top = np.stack((wb * np.exp(_COS * 2 / e), yb + (yt - yb) * np.exp(_SIN * 2 / e)), 1)
    top[-1, 0] = 0
    q = np.vstack((side, top))
    if n:
        q = even(q, n, 90)
    return np.stack((q[:, 0], q[:, 1], s + bent(s, q[:, 0], q[:, 1])), 1)


def stations(n, z0, z1):
    """n places along the car between z0 and z1, closer where its outline bends."""
    s = np.linspace(z0, z1, 1500)
    q = np.stack((s, smooth(s, _B[:, 0], _B[:, 3]), smooth(s, _B[:, 0], _B[:, 1])), 1)
    d = np.linalg.norm(np.diff(q, axis=0), axis=1)
    v = np.diff(q, axis=0) / d[:, None]
    t = np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))
    t = np.convolve(np.concatenate((t, [0])), np.ones(30) / 30, 'same')
    c = np.concatenate(([0], np.cumsum(d + 210 * t)))
    return np.interp(np.linspace(0, c[-1], n), c, s)


def skin(z0, z1, ns, nq, inset=0.0):
    """The body between the stations z0 and z1 as rows of points from the right lower edge over the top to the left one."""
    rows = []
    for s in stations(ns, z0, z1):
        h = section(s, nq)
        rows.append(np.vstack((h, (h * (-1, 1, 1))[-2::-1])))
    G = np.array(rows)
    return pushed(G, -inset) if inset else G


_SIDE = {}


def _all():
    """Every fifth millimetre's cross-section: places on the body are read from these."""
    if 'all' not in _SIDE:
        S = np.arange(TAIL, NOSE, 5.0)
        _SIDE['all'] = S, [section(s) for s in S]
    return _SIDE['all']


def side_x(z, y):
    """Half width of the body at z, y (seen from the side): read from the plan of the body at that height."""
    k = int(round(max(y, 300.0) / 3))
    if k not in _SIDE:
        S, Q = _all()
        i = [i for i, q in enumerate(Q) if q[-1, 1] > k * 3.0 >= q[0, 1] - 20]
        X = np.array([np.interp(k * 3.0, Q[n][:, 1], Q[n][:, 0]) for n in i])
        Z = S[i] + bent(S[i], X, k * 3.0)
        keep = np.concatenate(([True], Z[1:] > np.maximum.accumulate(Z)[:-1]))
        _SIDE[k] = Z[keep], X[keep]
    return float(np.interp(z, *_SIDE[k]))


def on_side(P, out=0.0, s=1):
    return [(s * (side_x(z, y) + out), y, z) for z, y in P]


def top_y(z, x):
    """Height of the body at x, z, seen from above."""
    k = 'top%d' % int(round(abs(x) / 2))
    if k not in _SIDE:
        S, Q = _all()
        x_ = int(round(abs(x) / 2)) * 2.0
        i = [i for i, q in enumerate(Q) if q[:, 0].max() > x_ + 1]
        H = np.array([np.interp(x_, Q[n][39:][::-1, 0], Q[n][39:][::-1, 1]) for n in i])
        Z = S[i] + np.array([float(bent(S[n], x_, h)) for n, h in zip(i, H)])
        keep = np.concatenate(([True], Z[1:] > np.maximum.accumulate(Z)[:-1]))
        _SIDE[k] = Z[keep], H[keep]
    return float(np.interp(z, *_SIDE[k]))


def on_top(x, z, out=0.0):
    """The place of the body at x, z from above, moved out by `out` along its normal."""
    p = np.array((x, top_y(z, x), z))
    if out:
        e = 8.0
        n = np.array((-(top_y(z, x + e) - top_y(z, x - e)) / (2 * e), 1.0, -(top_y(z + e, x) - top_y(z - e, x)) / (2 * e)))
        p = p + n / np.linalg.norm(n) * out
    return p


# ---- the wings ---------------------------------------------------------------------------------------------
# Along the front wing from its lower front edge to the end of the running board: the edge of the opening (Z, Y), the crown (Z, Y), the seam with the body (Z, Y), how much it is a board
FRONT_EDGE = [(352, 744, 508), (378, 738, 503), (394, 715, 497), (403, 680, 491), (405, 630, 484), (398, 540, 472), (380, 440, 456), (360, 330, 434), (318, 200, 408)]
FRONT_LINES = [
    (318, 525, 372, 560, 278, 490, 0), (239, 587, 325, 636, 238, 560, 0), (165, 657, 250, 712, 170, 625, 0), (74, 721, 150, 784, 75, 685, 0), (-28, 747, 30, 818, -35, 727, 0),
    (-124, 744, -90, 815, -140, 744, 0), (-216, 708, -215, 776, -225, 748, 0), (-282, 634, -335, 702, -330, 722, 0), (-325, 524, -450, 616, -480, 662, 0), (-350, 410, -570, 503, -620, 560, 0),
    (-400, 306, -690, 389, -740, 474, 0.1), (-560, 262, -800, 297, -850, 390, 0.5), (-800, 236, -900, 270, -950, 348, 1), (-1000, 232, -1010, 275, -1040, 326, 1), (-1500, 230, -1500, 276, -1500, 322, 1),
    (-2150, 228, -2150, 274, -2135, 320, 1)]
# ... and along the rear wing from the board to its lower rear edge: the opening's edge, the seam
REAR_LINES = [(-2166, 236, -2112, 300), (-2186, 300, -2132, 420), (-2212, 412, -2165, 525), (-2246, 524, -2212, 612), (-2302, 610, -2300, 716), (-2380, 673, -2390, 778), (-2460, 701, -2480, 805),
              (-2566, 697, -2585, 812), (-2675, 664, -2720, 790), (-2770, 595, -2850, 738), (-2860, 480, -2965, 658), (-2945, 370, -3085, 558), (-2990, 302, -3205, 446)]
REAR_EDGE = [(-3010, 745, 283), (-3110, 742, 281), (-3190, 715, 283), (-3232, 672, 285), (-3262, 618, 288), (-3285, 560, 292), (-3305, 505, 297), (-3322, 450, 303), (-3335, 380, 310)]
_NETS = {}


def front():
    """The front wing with its running board, the right hand one: rows of points (Z, X, Y) from the opening's edge over the crown to the body."""
    if 'front' not in _NETS:
        wing_, board = np.array((742, 771, 768, 744, 704, 655.0)), np.array((752, 757, 750, 728, 694, 655.0))
        up, flat = np.array((0, 0.30, 0.56, 0.79, 0.94, 1.0)), np.array((0, 0.42, 0.62, 0.76, 0.89, 1.0))
        rows = [placed(FRONT_EDGE)]
        for lz, ly, cz, cy, sz, sy, b in FRONT_LINES:
            lz, cz, sz = lz + AXLE, cz + AXLE, sz + AXLE
            X, u = wing_ * (1 - b) + board * b, up * (1 - b) + flat * b
            x1 = side_x(sz, sy) - 22
            row = [(lz + (cz - lz) * t, x, ly + (cy - ly) * t) for x, t in zip(X, u)]
            for t, k in ((0.36, 0.20 + 0.16 * b), (0.70, 0.60 + 0.10 * b), (1.0, 1.0)):
                row.append((cz + (sz - cz) * k, X[-1] + (x1 - X[-1]) * t, cy + (sy - cy) * k))
            rows.append(row)
        _NETS['front'] = rows
    return _NETS['front']


def rear():
    """The rear wing, in the same way: here its highest line is the seam."""
    if 'rear' not in _NETS:
        rows = []
        for lz, ly, sz, sy in REAR_LINES:
            lz, sz = lz + AXLE, sz + AXLE
            x1 = side_x(sz, sy) - 22
            low = float(np.clip((ly - 236) / 200, 0, 1)) if lz > REAR_AXLE else 1.0       # its foot on the board is thinner
            X = [742, 742 + 28 * (0.4 + 0.6 * low), 742 + 24 * (0.4 + 0.6 * low), 744, 702, 654, 610]
            rows.append([(lz + (sz - lz) * t, x, ly + (sy - ly) * t) for x, t in zip([*X, (X[-1] + x1) / 2, x1], (0, 0.24, 0.45, 0.65, 0.81, 0.91, 0.96, 0.985, 1.0))])
        edge = placed(REAR_EDGE)
        edge[-1] = (edge[-1][0], min(edge[-1][1], side_x(edge[-1][0], 311) - 22), edge[-1][2])
        _NETS['rear'] = rows + [edge]
    return _NETS['rear']


def wing(P, nu, nv):
    """net() for a whole wing, its inner edge 20 mm inside the body everywhere."""
    G = net(P, nu, nv)
    for q in G[:, -1]:
        q[0] = min(q[0], side_x(q[2], q[1]) - 20)
    return G


def on_wing(P, x, y, ahead):
    """The place on a wing nearest to x, y, on its front (ahead = 1) or its back (-1), and the way out there."""
    k = id(P)
    if k not in _NETS:
        G = net(P, 160, 80)
        N = pushed(G, 1.0) - G
        _NETS[k] = G.reshape(-1, 3), N.reshape(-1, 3)
    G, N = _NETS[k]
    d = np.hypot(G[:, 0] - x, G[:, 1] - y) + 1e4 * (N[:, 2] * ahead < 0.05)
    i = int(d.argmin())
    return G[i], N[i] / np.linalg.norm(N[i])


def places(P, r):
    return placed(P), r


def pick(L, *v):
    """The value for the level L. The whole car keeps to 40,000 vertices near by (docs/Vehicle_Pipeline.md, Limits): a count comes from between the table's columns,
    near by from NEAR of the way from the second to the first, at the next level from half way between the second and the third."""
    i, part = (1, NEAR) if L == 0 else (2, 0.45)
    if L > 1 or not all(type(x) is int for x in v) or not v[i - 1] > v[i] > 0:
        return v[L]
    n = v[i] + round((v[i - 1] - v[i]) * part)
    return n + 1 if v[i] % 2 and v[i - 1] % 2 and n % 2 == 0 else n        # what has a middle keeps it


# ---- openings and gaps, from the side: (Z, Y) -------------------------------------------------------------------
# The cockpit's rim from the bonnet's rear edge down along the door and up behind the seats
RIM = [(z + AXLE, y) for z, y in ((-952, 1110), (-964, 1072), (-986, 1003), (-1025, 950), (-1105, 894), (-1188, 868), (-1354, 824), (-1524, 797), (-1640, 795), (-1704, 816), (-1762, 872), (-1812, 960), (-1848, 1040), (-1872, 1110))]
DOOR = places([(-1628, 872), (-1618, 640), (-1602, 505), (-1540, 437), (-1255, 428), (-960, 452), (-882, 522), (-868, 640), (-884, 790), (-905, 868), (-955, 930), (-1060, 982)], (4, 300, 90, 90, 400, 90, 90, 200, 150, 60, 60, 4))
BONNET = [(z + AXLE, y) for z, y in ((-790, 1040), (-778, 960), (-762, 905), (-742, 846), (-698, 675), (-648, 530))]                 # its rear edge, a pressed line
HATCH = ([(x, z + AXLE) for x, z in ((-430, -2128), (430, -2128), (462, -2692), (-462, -2692))], (46, 46, 76, 76))                              # the rumble seat's opening, from above: (X, Z)
LID_AT, LID_TILT = (918.0, AXLE - 2690), 17.0                                                                                                 # where the open lid is hinged (Y, Z), and how far it leans back
SPARE_TILT = 39.0                                                                                                                             # how far the spare wheel's axis leans out of the upright
SPARE_OUT = np.array((0, np.cos(np.radians(SPARE_TILT)), -np.sin(np.radians(SPARE_TILT))))
SPARE_AT = np.array((0, 699.0, AXLE - 3050)) - SPARE_OUT * 46                                                                                 # the middle of its tyre


def rim_side(n):
    """The rim's line from the side as n points."""
    return spline([(z, y, 0) for z, y in RIM], n)[:, :2]


def rim(n=41, m=13):
    """The cockpit's rim round the whole car as four runs of points: right side from front to back, behind the seats, left side back to front, over the scuttle."""
    q = rim_side(400)
    at = int(q[:, 1].argmin())
    fore, aft = q[:at][::-1], q[at:]                                     # both upwards
    zf = lambda y: float(np.interp(y, fore[:, 1], fore[:, 0]))           # noqa: E731
    zb = lambda y: float(np.interp(y, aft[:, 1], aft[:, 0]))             # noqa: E731

    def over(x, line):
        y = 1040.0
        for _ in range(8):
            y = top_y(line(y), x)
        return (x, y, line(y))
    wide_f, wide_b = 520.0, 500.0
    a, b = over(wide_f, zf), over(wide_b, zb)
    keep = q[(q[:, 0] < a[2] - 1) & (q[:, 0] > b[2] + 1)]
    side = [(side_x(z, y), y, z) for z, y in even(keep, n, 60)]
    right = np.array([a, *side, b])
    back = np.array([over(x, zb) for x in np.linspace(wide_b, -wide_b, m)])
    scuttle = np.array([over(x, zf) for x in np.linspace(-wide_f, wide_f, m)])
    return right, back, (right * (-1, 1, 1))[::-1], scuttle


# ---- the windscreen: one flat pane that leans back -----------------------------------------------------------------
def screen(x, y, out=0.0):
    """The place of the windscreen at x, y, `out` in front of it."""
    return np.array((x, y, AXLE - 958 - 0.36 * (y - 1093))) + np.array((0, 0.339, 0.941)) * out


def screen_foot(x):
    """How high the scuttle is where the pane stands on it."""
    y = 1060.0
    for _ in range(8):
        y = top_y(screen(x, y)[2], min(abs(x), 540))
    return y


# ---- the grille's outline on the nose: (X, Y), round corners above, a point below -------------------------------------
GRILLE_FRAME = [(0, 974), (-150, 957), (-186, 930), (-190, 800), (-184, 640), (-158, 540), (-96, 470), (0, 424), (96, 470), (158, 540), (184, 640), (190, 800), (186, 930), (150, 957)], \
    (0, 90, 40, 300, 250, 130, 130, 0, 130, 130, 250, 300, 40, 90)


# ---- Sculta's text -------------------------------------------------------------------------------------------
MATS = dict(kit.MATS, Paint=(0.05, 0.14, 0.28), Chrome=(0.55, 0.55, 0.53), Seat=(0.35, 0.24, 0.14), Cloth=(0.40, 0.30, 0.2), Wheel=(0.05, 0.12, 0.25), Amber=(0.5, 0.2, 0.02), Hood=(0.35, 0.3, 0.22))


def text(level):
    """The whole car at a level as Sculta's text."""
    L = kit._STATE['L'] = level
    kit._STATE['corner'] = (5, 3, 2, 1)[L]
    kit._STATE['near'] = 0.7
    out = ['# Written by tools/tatra_source.py, level %d' % L, 'units("mm")', 'smooth(62)',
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

    both = (1, -1)
    from tatra_inside import inside, wheel
    from tatra_parts import parts
    me = sys.modules[__name__]
    parts(me, L, let, part, both)
    inside(me, L, let, part, both)
    wheel(me, L, let, part, both)
    kit._STATE.pop('near')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['tatra_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'Tatra57A_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
