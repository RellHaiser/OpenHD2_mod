"""The shape of the Opel Admiral of 1937, the four-door saloon, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/admiral_source.py LEVEL DIR        writes DIR/Admiral_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_admiral.py calls text(LEVEL) and does the rest.

Made the way of the Citroen 11: the body is one skin through a row of cross-sections (BODY), each wing a net of points (FRONT, REAR); doors, windows and the gaps round bonnet and lid
are cut out of the skin. The curves and the writers of Sculta's text are citroen_source.py's own. New here are the nose, whose front edge is the grille's outline on a bowed and leaning
surface (grille), the windscreen in two panes that meet at an angle, and the tail, which is round seen from above (bent).
The outside is listed in admiral_parts.py, cabin, underside and wheels in admiral_inside.py.

Millimetres; X is to the car's right, Y up, Z ahead, as in the game. The tables count Z from the front axle, which stands at AXLE: they were measured in photos whose cameras were worked out
from points that both sides of the car have. The real car: 5.27 m long, 1.80 m wide, 1.63 m high, wheelbase 3.155 m.
A part is named <frame of the game's la_citroen>__<part>.
"""
import os
import sys

import numpy as np

import citroen_source as kit
from citroen_source import (bead, box, cutter, cutter_end, cutter_top, eased, even, f, loop, net, outline, pt, pts, pushed, rod, rounded, seg, sheet, smooth, solid_of, spaced, spline,  # noqa: F401
                            strip, stroke, taper, turned)

NEAR = 0.1                                                           # how much of the way from level 1 to the full curves the near level goes
AXLE, REAR_AXLE, RADIUS, TYRE_X = 1600.0, -1555.0, 365.0, 690.0      # the wheels: where they stand, how big they are, the tyres' middle
UP, AHEAD = 120.0, 80.0                                              # how far the cabin's people and controls stand above and ahead of the Citroen's


def placed(rows):
    """A table with its first column, counted from the front axle, turned into the game's Z."""
    return [(r[0] + AXLE, *r[1:]) for r in rows]


# ---- the body's skin ---------------------------------------------------------------------------------------
# Z: half width at the shoulder, its height, height of the middle, roundness (2 an ellipse, more is squarer), lower edge, half width there, how soon the side is at its full width
BODY = placed([
    (526, 228, 950, 1070, 4.0, 405, 224, 3.0),
    (508, 264, 950, 1090, 3.5, 400, 250, 2.6),
    (475, 332, 950, 1106, 3.0, 390, 290, 2.2),
    (430, 405, 950, 1115, 2.7, 370, 320, 2.0),
    (390, 450, 950, 1119, 2.55, 350, 340, 1.9),
    (350, 482, 950, 1122, 2.5, 340, 355, 1.9),
    (300, 504, 951, 1127, 2.45, 330, 370, 1.9),
    (200, 524, 955, 1137, 2.45, 322, 385, 1.9),
    (0, 552, 962, 1152, 2.45, 318, 410, 1.9),
    (-300, 598, 975, 1174, 2.5, 312, 470, 2.0),
    (-600, 643, 990, 1196, 2.65, 312, 560, 2.4),
    (-790, 667, 1003, 1212, 3.0, 314, 620, 3.0),
    (-885, 679, 1012, 1223, 3.7, 318, 645, 3.4),
    (-909, 682, 1014, 1231, 5.0, 320, 650, 3.6),
    (-960, 688, 1020, 1322, 7.4, 322, 658, 3.8),
    (-1010, 693, 1026, 1416, 8.2, 324, 664, 4.0),
    (-1050, 697, 1030, 1490, 8.2, 326, 668, 4.2),
    (-1080, 700, 1034, 1527, 7.6, 328, 672, 4.2),
    (-1130, 706, 1038, 1556, 6.8, 330, 678, 4.2),
    (-1200, 714, 1041, 1580, 6.0, 330, 686, 4.2),
    (-1360, 728, 1044, 1606, 5.4, 330, 700, 4.2),
    (-1628, 745, 1045, 1626, 5.4, 330, 716, 4.2),
    (-2044, 760, 1045, 1634, 5.4, 330, 730, 4.2),
    (-2417, 766, 1045, 1627, 5.2, 330, 735, 4.2),
    (-2650, 766, 1043, 1600, 4.9, 330, 734, 4.2),
    (-2860, 759, 1036, 1548, 4.5, 330, 726, 4.0),
    (-2975, 751, 1027, 1484, 4.2, 330, 716, 4.0),
    (-3060, 744, 1012, 1406, 3.9, 332, 706, 4.0),
    (-3160, 733, 988, 1306, 3.6, 335, 694, 3.8),
    (-3280, 716, 950, 1209, 3.4, 340, 676, 3.6),
    (-3460, 686, 880, 1100, 3.3, 345, 646, 3.4),
    (-3650, 648, 790, 971, 3.3, 350, 608, 3.2),
    (-3840, 602, 682, 834, 3.3, 355, 566, 3.0),
    (-3940, 574, 612, 746, 3.3, 358, 540, 2.8),
    (-4020, 546, 545, 648, 3.3, 360, 520, 2.6),
    (-4080, 522, 482, 552, 3.3, 360, 504, 2.4),
    (-4112, 502, 428, 466, 3.3, 360, 492, 2.2),
    (-4125, 490, 390, 412, 3.3, 360, 484, 2.2),
])
_B = np.array(BODY, float)
NOSE, TAIL = BODY[0][0], BODY[-1][0]
# The middle of the grille seen from the side: height, and how far ahead
GRILLE = [(300, 652), (320, 652), (395, 648), (543, 642), (689, 630), (811, 618), (922, 593), (999, 560), (1040, 538), (1070, 526), (1110, 506), (1160, 480)]


# The tables read at every millimetre: the curves are asked for some hundred thousand times
_Z = np.arange(TAIL - 40, NOSE + 41)
_AT = np.array([smooth(_Z, _B[:, 0], _B[:, i]) for i in range(1, 8)])
_Y = np.arange(0.0, 1800)
_G = AXLE + smooth(_Y, [q[0] for q in GRILLE], [q[1] for q in GRILLE])


def _way(u, v):
    return smooth(_Z, [q + AXLE for q in u], v)


_NOSE, _ROUND = _way((250, 330, 430, 490, 526), (0, 0.16, 0.60, 0.90, 1.0)), _way((-4125, -3300, -2950, -2550), (1.0, 1.0, 0.85, 0))
_PANES = _way((-1700, -1200, -1080, -890, -780, -620), (0, 0.55, 1.0, 1.0, 0.55, 0))


def grille(x, y):
    """Z of the grille's surface at x, y: it leans back at the top and its sides stand back."""
    x = np.abs(np.asarray(x, float))
    bow = np.where(x < 217, 89 * (np.minimum(x, 217) / 217) ** 1.5, 89 + 0.615 * (x - 217))
    return np.interp(y, _Y, _G) - bow


def bent(s, x, y):
    """How far the cross-section s is bent out of its plane at x, y: the nose to the grille, the screen's panes back from their middle, the tail round from side to side."""
    x = np.abs(np.asarray(x, float))
    nose, panes, tail_ = (np.interp(s, _Z, q) for q in (_NOSE, _PANES, _ROUND))
    d = nose * (grille(x, y) - NOSE)
    return d - panes * 0.165 * (np.hypot(x, 14) - 14) + tail_ * 130 * (x / 600) ** 2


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
    lean = np.interp(s - AXLE, (-3600, -3100, -1000, -880), (0, 1, 1, 0))      # the cabin's sides lean in a little
    top[:, 0] *= 1 - 0.035 * lean * np.clip((top[:, 1] - yb) / 560, 0, 1)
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
    k = int(round(y / 3))
    if k not in _SIDE:
        S, Q = _all()
        i = [i for i, q in enumerate(Q) if q[-1, 1] > k * 3.0]
        X = np.array([np.interp(k * 3.0, Q[n][:, 1], Q[n][:, 0]) for n in i])
        Z = S[i] + bent(S[i], X, k * 3.0)
        keep = np.concatenate(([True], Z[1:] > np.maximum.accumulate(Z)[:-1]))
        _SIDE[k] = Z[keep], X[keep]
    return float(np.interp(z, *_SIDE[k]))


def on_side(P, out=0.0, s=1):
    return [(s * (side_x(z, y) + out), y, z) for z, y in P]


def on_end(x, y, lo, hi, out=0.0):
    """The place of the windscreen (or the tail) at x, y between the stations lo (lower) and hi (higher), moved out by `out`."""
    def at(x, y):
        S, Q = _all()
        i = np.flatnonzero((S >= min(lo, hi)) & (S <= max(lo, hi)))
        Y = np.array([np.interp(abs(x), Q[n][::-1, 0], Q[n][::-1, 1]) for n in i])
        a = float(np.interp(y, Y, S[i]) if lo < hi else np.interp(y, Y[::-1], S[i][::-1]))
        return np.array((x, y, a + float(bent(a, x, y))))
    p = at(x, y)
    if out:
        side = -1 if x > 0 else 1                                            # (not over the middle, where the panes meet)
        n = np.cross(at(x + side * 12, y) - p, at(x, y - 10) - p) * side
        n *= np.sign(n[1]) / np.linalg.norm(n)
        p = p + n * out
    return p


def screen(x, y, out=0.0):
    return on_end(x, y, AXLE - 880, AXLE - 1115, out)


def tail(x, y, out=0.0):
    return on_end(x, y, TAIL, AXLE - 2700, out)


# ---- the wings: nets of points (Z, X, Y), from the opening's edge over the crown to the body; the right hand side -----------------------------------
FRONT = [placed(r) for r in [
    [(405, 806, 352), (434, 814, 346), (478, 806, 366), (520, 772, 386), (550, 690, 398), (561, 600, 402), (564, 500, 404), (564, 380, 404), (556, 238, 404)],
    [(345, 820, 485), (400, 833, 478), (460, 822, 474), (513, 776, 472), (546, 690, 472), (558, 600, 472), (562, 500, 472), (562, 380, 472), (554, 238, 472)],
    [(300, 832, 598), (352, 850, 606), (424, 838, 612), (484, 788, 610), (525, 696, 602), (544, 600, 592), (552, 500, 586), (555, 380, 580), (547, 237, 575)],
    [(230, 848, 665), (290, 868, 695), (363, 856, 722), (424, 808, 737), (466, 712, 730), (500, 605, 712), (520, 500, 697), (532, 380, 684), (532, 237, 674)],
    [(115, 863, 718), (165, 888, 762), (232, 876, 812), (292, 828, 853), (338, 738, 866), (388, 615, 842), (432, 505, 808), (470, 388, 782), (500, 235, 768)],
    [(0, 870, 737), (20, 903, 790), (55, 893, 855), (98, 843, 912), (138, 742, 948), (185, 628, 938), (262, 525, 906), (355, 405, 876), (452, 238, 860)],
    [(-120, 870, 722), (-110, 903, 785), (-95, 893, 860), (-80, 840, 922), (-65, 742, 961), (-52, 645, 963), (-35, 590, 944), (-15, 558, 912), (5, 520, 870)],
    [(-280, 870, 646), (-285, 902, 710), (-290, 892, 795), (-295, 838, 868), (-302, 745, 907), (-305, 685, 905), (-305, 642, 888), (-300, 610, 855), (-295, 572, 800)],
    [(-385, 868, 535), (-400, 899, 610), (-415, 889, 705), (-428, 836, 790), (-440, 757, 840), (-445, 707, 838), (-445, 670, 818), (-440, 642, 780), (-432, 606, 720)],
    [(-455, 866, 405), (-495, 893, 490), (-530, 882, 590), (-555, 835, 690), (-572, 771, 748), (-580, 729, 748), (-580, 698, 728), (-575, 672, 690), (-565, 636, 635)],
    [(-530, 862, 325), (-600, 886, 375), (-655, 876, 465), (-690, 832, 565), (-708, 781, 625), (-716, 747, 625), (-716, 720, 606), (-712, 697, 570), (-700, 658, 520)],
    [(-680, 855, 298), (-735, 874, 322), (-785, 864, 380), (-812, 828, 450), (-825, 788, 488), (-830, 759, 487), (-830, 738, 470), (-828, 715, 440), (-818, 674, 400)],
    [(-880, 838, 300), (-916, 842, 306), (-938, 832, 318), (-952, 810, 338), (-960, 787, 352), (-964, 765, 351), (-964, 745, 343), (-962, 720, 329), (-954, 682, 308)],
]]
REAR = [placed(r) for r in [
    [(-2660, 862, 325), (-2640, 870, 315), (-2614, 846, 312), (-2592, 815, 312), (-2575, 786, 314), (-2563, 766, 316), (-2552, 750, 318), (-2550, 730, 320), (-2548, 690, 322)],
    [(-2712, 866, 455), (-2682, 888, 462), (-2648, 874, 475), (-2616, 842, 487), (-2593, 808, 495), (-2575, 785, 500), (-2570, 764, 502), (-2568, 742, 503), (-2566, 690, 503)],
    [(-2752, 868, 585), (-2715, 898, 610), (-2678, 895, 635), (-2643, 865, 655), (-2618, 820, 670), (-2605, 787, 678), (-2600, 765, 681), (-2597, 742, 682), (-2595, 690, 682)],
    [(-2835, 869, 700), (-2805, 902, 745), (-2775, 899, 785), (-2748, 868, 818), (-2725, 820, 842), (-2712, 783, 852), (-2706, 760, 856), (-2702, 737, 857), (-2700, 685, 857)],
    [(-2945, 870, 765), (-2930, 904, 818), (-2913, 901, 866), (-2898, 868, 908), (-2886, 818, 936), (-2880, 778, 947), (-2877, 754, 950), (-2875, 732, 950), (-2873, 682, 948)],
    [(-3090, 870, 792), (-3090, 905, 848), (-3090, 901, 900), (-3090, 866, 945), (-3090, 812, 974), (-3090, 770, 985), (-3090, 744, 988), (-3090, 720, 987), (-3090, 672, 983)],
    [(-3240, 869, 768), (-3252, 903, 825), (-3262, 898, 880), (-3270, 860, 926), (-3277, 803, 957), (-3280, 755, 969), (-3280, 722, 973), (-3280, 692, 972), (-3280, 642, 966)],
    [(-3345, 866, 705), (-3375, 898, 765), (-3402, 890, 820), (-3422, 848, 868), (-3436, 788, 900), (-3443, 738, 915), (-3446, 700, 920), (-3446, 664, 919), (-3444, 610, 912)],
    [(-3440, 862, 590), (-3490, 890, 655), (-3532, 876, 715), (-3562, 830, 765), (-3582, 768, 800), (-3592, 715, 817), (-3596, 672, 824), (-3596, 632, 824), (-3592, 570, 815)],
    [(-3495, 857, 478), (-3580, 880, 535), (-3645, 860, 595), (-3688, 810, 647), (-3715, 745, 684), (-3728, 690, 703), (-3733, 645, 711), (-3732, 600, 711), (-3726, 530, 700)],
    [(-3560, 850, 380), (-3680, 866, 415), (-3760, 840, 468), (-3808, 787, 520), (-3838, 722, 558), (-3853, 665, 579), (-3859, 618, 588), (-3858, 570, 588), (-3850, 495, 577)],
    [(-3700, 842, 360), (-3800, 846, 375), (-3870, 810, 405), (-3915, 755, 440), (-3942, 692, 468), (-3955, 635, 483), (-3960, 588, 489), (-3958, 540, 488), (-3950, 465, 478)],
    [(-3840, 822, 368), (-3900, 812, 372), (-3945, 775, 380), (-3975, 725, 392), (-3993, 668, 402), (-4002, 612, 408), (-4004, 565, 410), (-4002, 515, 409), (-3993, 440, 404)],
    [(-3870, 806, 366), (-3925, 795, 367), (-3965, 757, 368), (-3992, 710, 370), (-4008, 655, 372), (-4015, 600, 373), (-4016, 555, 374), (-4014, 505, 374), (-4005, 430, 372)],
]]


def wing(P, nu, nv):
    """net() for a whole wing, its inner edge 20 mm inside the body: by the table alone the front wing's rear half ended up to 46 mm beside it, and one saw the ground."""
    G = net(P, nu, nv)
    for q in G[:, -1]:
        q[0] = min(q[0], side_x(q[2], q[1]) - 20)
    return G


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


# ---- outlines of the doors and windows, from the side: (Z, Y); the windscreen and the rear window: (X, Y) --------------------------------
FRONT_DOOR = places([(-1873, 385), (-1873, 1502), (-1400, 1486), (-1215, 1440), (-1080, 1325), (-990, 1160), (-972, 1000), (-976, 600), (-980, 385)], (8, 22, 160, 120, 130, 160, 200, 200, 14))
REAR_DOOR = places([(-1880, 385), (-1880, 1502), (-2400, 1478), (-2580, 1400), (-2690, 1280), (-2722, 1120), (-2722, 900), (-2660, 795), (-2572, 680), (-2532, 540), (-2518, 385)],
                   (8, 22, 160, 120, 130, 120, 60, 120, 120, 120, 14))
FRONT_WINDOW = places([(-1843, 1170), (-1843, 1468), (-1400, 1455), (-1215, 1408), (-1108, 1300), (-1062, 1170)], (34, 34, 190, 90, 100, 30))
REAR_WINDOW = places([(-1910, 1170), (-1910, 1468), (-2380, 1448), (-2530, 1400), (-2640, 1300), (-2692, 1170)], (34, 34, 190, 90, 100, 44))
QUARTER = (AXLE - 1372, AXLE - 2420)                                 # the upright bars that part off the panes' ends
SCREEN = [(0, 1230), (-300, 1216), (-578, 1194), (-572, 1330), (-525, 1455), (-300, 1480), (0, 1486), (300, 1480), (525, 1455), (572, 1330), (578, 1194), (300, 1216)], (0, 300, 46, 90, 80, 300, 0, 300, 80, 90, 46, 300)
BACKLIGHT = [(-440, 1290), (-430, 1402), (-320, 1464), (0, 1478), (320, 1464), (430, 1402), (440, 1290), (0, 1284)], (70, 70, 110, 400, 110, 70, 70, 500)

# The gaps between panels, from the side: the bonnet's edges; from behind (X, Y): the luggage lid
BONNET = [(AXLE + z, y) for z, y in ((-822, 1290), (-822, 1050), (-822, 1030), (-800, 1021), (-600, 1016), (-200, 1003), (200, 992), (310, 990), (338, 1004), (362, 1050), (392, 1150))]
COWL = [(AXLE - 822, 1030), (AXLE - 822, 560)]
LID = [(0, 1108), (200, 1106), (330, 1098), (402, 1076), (432, 1010), (430, 900), (405, 760), (366, 600), (342, 480), (330, 388)]
VENT = places([(-600, 965), (-772, 980), (-772, 800), (-690, 830), (-618, 890)], (24, 20, 30, 60, 30))
LOUVRE = [(AXLE + z, lo, hi) for z, lo, hi in ((302, 934, 984), (0, 947, 995), (-400, 966, 1009), (-800, 984, 1020))]       # the chrome strip on the bonnet's side: lower and upper edge
BELT = [(AXLE + z, y) for z, y in ((-838, 1023), (-980, 1032), (-1400, 1038), (-1876, 1040), (-2400, 1040), (-2720, 1040), (-3172, 1036))]


# ---- Sculta's text -------------------------------------------------------------------------------------------
MATS = dict(kit.MATS, Flag=(0.5, 0.03, 0.03), Chrome=(0.55, 0.55, 0.53), Seat=(0.2, 0.2, 0.2), Cloth=(0.22, 0.22, 0.22))


def text(level):
    """The whole car at a level as Sculta's text."""
    L = kit._STATE['L'] = level
    kit._STATE['corner'] = (5, 3, 2, 1)[L]
    kit._STATE['near'] = 0.5
    out = ['# Written by tools/admiral_source.py, level %d' % L, 'units("mm")', 'smooth(62)',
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
    from admiral_inside import inside, wheel
    from admiral_parts import parts
    me = sys.modules[__name__]
    parts(me, L, let, part, both)
    inside(me, L, let, part, both)
    wheel(me, L, let, part, both)
    kit._STATE.pop('near')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['admiral_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'Admiral_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
