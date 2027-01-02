"""The shape of the Citroen 11 (Traction Avant) of 1939, for Sculta (https://github.com/wrong-nebula/sculta).

    python tools/citroen_source.py LEVEL DIR        writes DIR/Citroen11_LEVEL.sculta

LEVEL is 0 (near) to 3 (far). tools/build_citroen.py calls text(LEVEL) and does the rest.

A car like this is all curves, so its panels are not written down as solids: the body is one skin through a row of cross-sections (BODY),
each wing a net of points (FRONT, REAR). The doors, the windows and their panes, and the gaps round bonnet, flaps and lid are then cut out of that one skin by their outlines seen from the side,
which is why they follow it exactly. The parts of the skin come out of here as Sculta `sheet`s, the rest as ordinary solids.
The outside is listed in citroen_parts.py, cabin, underside and wheels in citroen_inside.py.

Millimetres; here X is to the car's right, Y up, Z ahead, as in the game. The Sculta text has x ahead, y to the left and z up.
Fitted to the frames of the game's la_citroen: its wheels, doors, seats, lamps and controls are where the game wants them.
A part is named <frame of the game>__<part>.
"""
import os
import sys

import numpy as np

# ---- curves ------------------------------------------------------------------------------------------------


def smooth(x, xs, ys):
    """Monotone cubic through (xs, ys): no waves between the points."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    if xs[0] > xs[-1]:
        xs, ys = xs[::-1], ys[::-1]
    h, d = np.diff(xs), np.diff(ys) / np.diff(xs)
    m = np.zeros(len(xs))
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    x = np.clip(np.asarray(x, float), xs[0], xs[-1])
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(h) - 1)
    t = (x - xs[i]) / h[i]
    return ys[i] * (1 + 2 * t) * (1 - t) ** 2 + h[i] * m[i] * t * (1 - t) ** 2 + ys[i + 1] * t * t * (3 - 2 * t) + h[i] * m[i + 1] * t * t * (t - 1)


def spline(P, n=None, at=None):
    """A natural cubic through the points P (k x 3), read at n even places of its length or at `at` (0 to 1 by the points' number)."""
    P = np.asarray(P, float)
    k = len(P)
    u = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** 0.5 + 1e-9)))
    h = np.diff(u)
    A, B = np.eye(k), np.zeros((k, P.shape[1]))
    for i in range(1, k - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        B[i] = 6 * ((P[i + 1] - P[i]) / h[i] - (P[i] - P[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, B)

    def read(x):
        i = np.clip(np.searchsorted(u, x) - 1, 0, k - 2)
        a, b = (u[i + 1] - x)[:, None], (x - u[i])[:, None]
        H = h[i][:, None]
        return (M[i] * a ** 3 + M[i + 1] * b ** 3) / (6 * H) + (P[i] / H - M[i] * H / 6) * a + (P[i + 1] / H - M[i + 1] * H / 6) * b
    if at is not None:
        return read(np.interp(np.asarray(at, float) * (k - 1), np.arange(k), u))
    x = np.linspace(0, u[-1], 40 * k)
    return even(read(x), n)


def even(q, n, bend=0.0):
    """The polyline q with n points, evenly along it; with `bend` closer where it turns (mm of length for a radian)."""
    s = np.linalg.norm(np.diff(q, axis=0), axis=1)
    if bend:
        d = np.diff(q, axis=0) / np.maximum(s, 1e-9)[:, None]
        t = np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))
        s = s + bend * (np.concatenate((t, [0])) + np.concatenate(([0], t))) / 2
    s = np.concatenate(([0], np.cumsum(s)))
    x = np.linspace(0, s[-1], n)
    return np.stack([np.interp(x, s, q[:, i]) for i in range(q.shape[1])], 1)


def rounded(P, r, n):
    """The outline P (closed, 2D) with its corners rounded; r one radius or one for each corner."""
    P = [np.asarray(p, float) for p in P]
    r = [r] * len(P) if np.isscalar(r) else r
    out = []
    for i, p in enumerate(P):
        a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        c = min(r[i], 0.48 * la, 0.48 * lb)
        if c < 1 or n < 1:
            out.append(p)
            continue
        q0, q1 = p + a / la * c, p + b / lb * c
        for t in np.linspace(0, 1, n + 1):
            out.append(q0 * (1 - t) ** 2 + 2 * p * t * (1 - t) + q1 * t * t)
    return np.array(out)


# ---- the body's skin ---------------------------------------------------------------------------------------
# Z: half width at the shoulder, its height, height of the middle, roundness (2 an ellipse, more is squarer), lower edge, half width there,
# how soon the side is at its full width
BODY = [
    (1815, 226, 790, 968, 2.7, 335, 14, 3.2),
    (1740, 242, 790, 977, 2.8, 325, 40, 3.2),
    (1500, 322, 785, 990, 3.0, 290, 190, 3.2),
    (1200, 424, 780, 1004, 3.2, 245, 345, 3.4),
    (900, 524, 785, 1017, 3.4, 210, 470, 3.6),
    (660, 604, 795, 1028, 3.7, 192, 568, 4.0),
    (540, 632, 812, 1034, 4.2, 187, 602, 4.2),
    (508, 636, 820, 1042, 4.5, 186, 606, 4.2),
    (440, 641, 850, 1165, 5.2, 185, 611, 4.2),
    (366, 644, 880, 1295, 5.6, 185, 614, 4.2),
    (332, 645, 885, 1336, 5.6, 185, 615, 4.2),
    (280, 647, 890, 1370, 5.4, 185, 617, 4.2),
    (180, 650, 895, 1396, 5.4, 185, 620, 4.2),
    (0, 655, 900, 1418, 5.4, 185, 625, 4.2),
    (-350, 662, 900, 1432, 5.4, 185, 632, 4.2),
    (-700, 662, 900, 1428, 5.2, 185, 632, 4.2),
    (-1000, 657, 898, 1413, 5.0, 185, 627, 4.2),
    (-1180, 650, 894, 1384, 4.6, 185, 620, 4.2),
    (-1330, 640, 885, 1322, 4.2, 187, 608, 4.2),
    (-1450, 627, 870, 1228, 3.9, 192, 592, 4.0),
    (-1550, 611, 840, 1102, 3.7, 200, 574, 4.0),
    (-1625, 596, 795, 985, 3.6, 208, 556, 3.8),
    (-1665, 586, 755, 928, 3.6, 214, 546, 3.6),
    (-1760, 562, 655, 805, 3.6, 230, 520, 3.4),
    (-1900, 520, 500, 625, 3.6, 255, 478, 3.0),
    (-2040, 470, 392, 450, 3.6, 268, 436, 2.6),
    (-2130, 432, 330, 358, 3.6, 272, 420, 2.2),
]
_B = np.array(BODY, float)


def _tilt(s):
    return smooth(s, (1250, 1450, 1740, 1815), (0, 0.18, 0.86, 1.0))


def section(s, n=0):
    """The right half of the cross-section at s, from the lower edge to the middle of the top: points (X, Y, Z)."""
    wb, yb, yt, e, y0, w0, p = [float(smooth([s], _B[:, 0], _B[:, i])[0]) for i in range(1, 8)]
    t = np.linspace(0, 1, 40)
    side = np.stack((w0 + (wb - w0) * (1 - (1 - t) ** p), y0 + (yb - y0) * t), 1)
    a = np.linspace(0, np.pi / 2, 60)[1:]
    top = np.stack((wb * np.cos(a).clip(0) ** (2 / e), yb + (yt - yb) * np.sin(a) ** (2 / e)), 1)
    # the cabin's sides lean in a little
    lean = float(np.interp(s, (-1700, -1330, 366, 560), (0, 1, 1, 0)))
    top[:, 0] *= 1 - 0.055 * lean * np.clip((top[:, 1] - yb) / 520, 0, 1)
    q = np.vstack((side, top))
    if n:
        q = even(q, n, 70)
    k = float(_tilt(s))
    z = s + k * ((968 - q[:, 1]) * 0.27 - 0.16 * q[:, 0])          # the bonnet's front edge leans back and is bowed
    return np.stack((q[:, 0], q[:, 1], z), 1)


def stations(n, z0, z1):
    """n places along the car between z0 and z1, closer where its outline bends."""
    s = np.linspace(z0, z1, 1500)
    q = np.stack((s, smooth(s, _B[:, 0], _B[:, 3]), 1.0 * smooth(s, _B[:, 0], _B[:, 1])), 1)
    d = np.linalg.norm(np.diff(q, axis=0), axis=1)
    v = np.diff(q, axis=0) / d[:, None]
    t = np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))
    t = np.convolve(np.concatenate((t, [0])), np.ones(30) / 30, 'same')
    c = np.concatenate(([0], np.cumsum(d + 190 * t)))
    return np.interp(np.linspace(0, c[-1], n), c, s)


def skin(z0, z1, ns, nq, inset=0.0):
    """The body between z0 and z1 as rows of points from the right lower edge over the top to the left one."""
    rows = []
    for s in stations(ns, z0, z1):
        h = section(s, nq)
        rows.append(np.vstack((h, (h * (-1, 1, 1))[-2::-1])))
    G = np.array(rows)
    return pushed(G, -inset) if inset else G


def pushed(G, d):
    """The net moved d along its normals (outwards)."""
    a = np.gradient(G, axis=0)
    b = np.gradient(G, axis=1)
    n = np.cross(a, b)
    n /= np.maximum(np.linalg.norm(n, axis=2), 1e-9)[..., None]
    mid = G.mean((0, 1))
    if ((G - mid) * n).sum() < 0:
        n = -n
    if abs(d) > 15:                                        # deep in, the corners' normals must not cross
        for _ in range(3):
            q = np.pad(n, ((1, 1), (1, 1), (0, 0)), 'edge')
            n = (2 * n + q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 6
    return G + n * d


def side_x(z, y):
    """Half width of the body at z, y (seen from the side)."""
    q = section(z)
    return float(np.interp(y, q[:, 1], q[:, 0]))


def on_side(P, out=0.0, s=1):
    return [(s * (side_x(z, y) + out), y, z) for z, y in P]


def on_end(x, y, lo, hi, out=0.0):
    """The place of the windscreen (or the tail) at x, y between the stations lo (lower) and hi (higher), moved out by `out`."""
    f = lambda s: float(np.interp(abs(x), section(s)[::-1, 0], section(s)[::-1, 1]))      # noqa: E731
    a, b = lo, hi
    for _ in range(26):
        m = (a + b) / 2
        a, b = (m, b) if f(m) < y else (a, m)
    e = 6.0
    dz = (f(a + e) - f(a - e)) / (2 * e)
    n = np.array((0, 1, -dz)) / np.hypot(1, dz)
    return np.array((x, y, a)) + n * out


# ---- the wings: nets of points (Z, X, Y), from the opening's edge over the crown to the body; the right hand side ---------------------
FRONT = [
    [(2060, 772, 470), (2088, 748, 467), (2108, 700, 463), (2120, 630, 456), (2114, 550, 446), (2090, 450, 428), (2052, 350, 404), (2002, 235, 378), (1940, 90, 362)],
    [(2022, 780, 470), (2052, 776, 512), (2082, 752, 552), (2106, 700, 572), (2114, 630, 575), (2106, 550, 564), (2076, 450, 535), (2030, 350, 492), (1935, 175, 440)],
    [(1985, 782, 474), (2000, 787, 560), (2012, 775, 628), (2028, 735, 668), (2036, 640, 677), (2024, 560, 666), (1994, 450, 630), (1950, 350, 575), (1872, 205, 518)],
    [(1900, 783, 588), (1905, 788, 642), (1906, 776, 692), (1906, 737, 727), (1904, 650, 741), (1900, 560, 733), (1886, 450, 695), (1858, 340, 638), (1800, 218, 575)],
    [(1760, 783, 673), (1760, 788, 706), (1760, 777, 738), (1760, 737, 762), (1758, 650, 774), (1755, 560, 765), (1750, 455, 727), (1742, 360, 672), (1735, 238, 610)],
    [(1600, 783, 690), (1600, 788, 716), (1600, 777, 742), (1600, 736, 764), (1600, 650, 772), (1600, 565, 763), (1600, 470, 729), (1600, 390, 682), (1600, 282, 628)],
    [(1440, 783, 634), (1440, 788, 664), (1440, 777, 695), (1440, 736, 719), (1440, 655, 729), (1440, 575, 722), (1440, 490, 695), (1440, 420, 655), (1440, 330, 607)],
    [(1290, 783, 455), (1290, 788, 520), (1290, 778, 578), (1290, 740, 620), (1290, 665, 638), (1290, 590, 634), (1290, 515, 611), (1290, 455, 576), (1290, 380, 533)],
    [(1110, 783, 352), (1110, 787, 402), (1110, 778, 456), (1110, 745, 497), (1110, 680, 517), (1110, 610, 515), (1110, 550, 498), (1110, 500, 472), (1110, 440, 438)],
    [(900, 781, 272), (900, 784, 305), (900, 776, 345), (900, 745, 380), (900, 690, 397), (900, 630, 397), (900, 580, 384), (900, 545, 366), (900, 505, 344)],
    [(700, 776, 222), (700, 779, 244), (700, 771, 268), (700, 745, 290), (700, 700, 303), (700, 655, 305), (700, 618, 298), (700, 592, 286), (700, 565, 272)],
    [(540, 764, 196), (540, 767, 207), (540, 760, 222), (540, 738, 234), (540, 705, 242), (540, 672, 244), (540, 645, 240), (540, 626, 232), (540, 600, 224)],
    [(480, 738, 196), (478, 740, 201), (478, 731, 206), (479, 715, 210), (480, 695, 212), (482, 670, 213), (484, 650, 211), (487, 632, 208), (490, 606, 205)],
]
REAR = [
    [(-1222, 800, 255), (-1195, 806, 255), (-1160, 800, 255), (-1125, 780, 255), (-1095, 750, 255), (-1070, 720, 255), (-1050, 692, 255), (-1038, 666, 255), (-1030, 632, 255)],
    [(-1243, 800, 430), (-1226, 807, 450), (-1204, 801, 465), (-1180, 782, 475), (-1160, 755, 482), (-1145, 725, 485), (-1132, 698, 487), (-1124, 672, 488), (-1118, 636, 488)],
    [(-1320, 800, 568), (-1302, 808, 604), (-1284, 802, 640), (-1267, 785, 667), (-1254, 758, 685), (-1245, 728, 695), (-1239, 700, 700), (-1235, 674, 702), (-1231, 632, 702)],
    [(-1440, 800, 657), (-1432, 808, 694), (-1425, 803, 730), (-1418, 785, 756), (-1412, 757, 773), (-1408, 725, 781), (-1405, 695, 783), (-1402, 664, 782), (-1400, 615, 780)],
    [(-1600, 800, 693), (-1600, 808, 726), (-1600, 803, 760), (-1600, 784, 785), (-1600, 755, 801), (-1600, 722, 807), (-1600, 690, 807), (-1600, 652, 805), (-1600, 590, 800)],
    [(-1760, 800, 657), (-1760, 807, 695), (-1760, 801, 735), (-1760, 781, 764), (-1760, 750, 782), (-1760, 712, 790), (-1760, 668, 789), (-1760, 615, 784), (-1760, 540, 775)],
    [(-1890, 798, 555), (-1892, 805, 605), (-1894, 798, 655), (-1895, 776, 694), (-1895, 742, 717), (-1895, 700, 727), (-1892, 650, 726), (-1888, 588, 716), (-1880, 500, 700)],
    [(-1975, 794, 340), (-1985, 801, 455), (-1994, 793, 545), (-2000, 770, 598), (-2003, 735, 628), (-2003, 690, 641), (-1998, 630, 641), (-1990, 560, 629), (-1975, 460, 608)],
    [(-2065, 789, 280), (-2085, 795, 368), (-2098, 785, 444), (-2106, 760, 498), (-2110, 722, 528), (-2110, 672, 540), (-2104, 605, 538), (-2094, 525, 524), (-2075, 420, 500)],
    [(-2165, 778, 278), (-2182, 783, 330), (-2194, 771, 377), (-2202, 743, 410), (-2206, 702, 428), (-2206, 648, 434), (-2200, 578, 432), (-2190, 495, 422), (-2170, 390, 404)],
    [(-2240, 752, 282), (-2256, 752, 306), (-2264, 736, 324), (-2269, 707, 337), (-2272, 665, 344), (-2271, 608, 346), (-2266, 540, 345), (-2256, 462, 339), (-2235, 365, 328)],
    [(-2262, 712, 284), (-2280, 706, 290), (-2286, 692, 295), (-2290, 666, 299), (-2292, 630, 301), (-2290, 578, 302), (-2284, 516, 301), (-2272, 446, 299), (-2248, 352, 295)],
]


def net(P, nu, nv, u=(0, 1), v=(0, 1)):
    """nu x nv points on the surface through the net P; u, v: which part of it."""
    P = np.array(P, float)[..., [1, 2, 0]]
    across = np.array([spline(r, at=np.linspace(*v, nv)) for r in P])
    c = np.linspace(0, 1, 400)
    lines = np.array([spline(across[:, j], at=c) for j in range(nv)])           # nv x 400 x 3
    mid = lines[nv // 2]
    keep = (c >= u[0]) & (c <= u[1])
    s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(mid[keep], axis=0), axis=1))))
    at = np.interp(np.linspace(0, s[-1], nu), s, c[keep])
    return np.array([[np.array([np.interp(a, c, lines[j, :, k]) for k in range(3)]) for j in range(nv)] for a in at])


# ---- outlines of the doors and windows, from the side: (Z, Y); the windscreen and the rear window: (X, Y) --------------------------------
FRONT_DOOR = [(-350, 310), (-350, 1306), (225, 1292), (352, 1212), (438, 985), (505, 800), (556, 610), (578, 440), (520, 330), (330, 312)], \
    (6, 18, 90, 160, 500, 500, 500, 110, 160, 160)
REAR_DOOR = [(-387, 310), (-387, 1306), (-790, 1300), (-960, 1270), (-1075, 1160), (-1160, 1000), (-1190, 850), (-1168, 690), (-1100, 480), (-1000, 330), (-880, 312)], \
    (6, 18, 200, 160, 160, 160, 160, 200, 160, 110, 100)
FRONT_WINDOW = [(-296, 948), (-296, 1258), (205, 1247), (292, 1190), (388, 948)], (34, 34, 70, 60, 40)
REAR_WINDOW = [(-434, 948), (-434, 1258), (-770, 1254), (-930, 1215), (-1030, 1110), (-1102, 948)], (34, 34, 160, 110, 110, 44)
SCREEN = [(-487, 1086), (-478, 1282), (478, 1282), (487, 1086), (0, 1072)], (48, 52, 52, 48, 900)
BACKLIGHT = [(-392, 1012), (-372, 1212), (372, 1212), (392, 1012)], (52, 66, 66, 52)

_STATE = {}


def outline(o, grow=0.0):
    """An outline with round corners, `grow` wider all round."""
    P = np.asarray(o[0], float)
    if grow:
        e = np.roll(P, -1, 0) - P
        area = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
        n = np.stack((e[:, 1], -e[:, 0]), 1) / np.linalg.norm(e, axis=1)[:, None] * np.sign(area)
        a = np.roll(n, 1, 0)
        P = P + (n + a) * (grow / (1 + (n * a).sum(1)))[:, None]
    return rounded(P, [max(r + grow, 4) for r in o[1]], _STATE['corner'])


# The gaps between panels, from the side: the bonnet's rear edge down to the wing, its two flaps; from behind (X, Y): the luggage lid; from above (X, Z): the vent
BONNET = [(612, 1060), (612, 1000), (616, 930), (630, 850), (654, 775), (690, 690), (742, 602), (795, 540), (850, 503), (905, 490), (985, 500), (1100, 542), (1250, 588), (1400, 612)]
FLAPS = [([(1640, 850), (1346, 824), (1352, 716), (1500, 735), (1602, 768)], (36, 26, 26, 200, 50)), ([(1120, 814), (826, 800), (868, 590), (1166, 684)], (30, 30, 34, 40))]
LID = [(0, 945), (180, 943), (300, 932), (372, 906), (424, 850), (450, 770), (456, 670), (447, 560), (428, 460), (408, 372)]
VENT = [(-112, 588), (112, 588), (104, 540), (-104, 540)], (10, 10, 10, 10)

# The spare wheel's cover: its profile (radius, height), and where its middle is (X, Y)
SPARE = [(0, 112), (52, 112), (60, 118), (118, 122), (170, 120), (182, 113), (196, 113), (210, 121), (252, 122), (288, 114), (312, 100), (328, 80), (337, 54), (338, 32), (344, 29), (346, 23), (344, 17), (338, 14), (337, -30), (0, -30)]
SPARE_AT, SPARE_OUT = (0, 668), (0, 0.612, -0.791)


# ---- Sculta's text -------------------------------------------------------------------------------------------

def f(v):
    return ('%.1f' % v).rstrip('0').rstrip('.') if abs(v) > 0.04 else '0'


def pt(p):
    """A point of ours as Sculta has it."""
    return '(%s,%s,%s)' % (f(p[2]), f(-p[0]), f(p[1]))


def pts(P):
    return '[' + ','.join(pt(p) for p in P) + ']'


def sheet(G, t):
    return 'sheet([' + ','.join(pts(r) for r in G) + '],t=%s)' % f(t)


def cutter(P, x0, x1):
    """An outline seen from the side (Z, Y) as a solid from X = x0 to x1."""
    return 'side([' + ','.join('(%s,%s)' % (f(z), f(y)) for z, y in P) + '],%s,%s)' % (f(-x1), f(-x0))


def cutter_top(P, y0, y1):
    """An outline seen from above (X, Z) as a solid from Y = y0 to y1."""
    return 'extrude2d([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(-x)) for x, z in P), f(y0), f(y1))


def cutter_end(P, z0, z1):
    """An outline seen from the front (X, Y) as a solid from Z = z0 to z1."""
    return 'yz([' + ','.join('(%s,%s)' % (f(-x), f(y)) for x, y in P) + '],%s,%s)' % (f(z0), f(z1))


def box(x0, x1, y0, y1, z0, z1):
    return 'box(%s,%s,%s,at=%s)' % (f(z1 - z0), f(x1 - x0), f(y1 - y0), pt(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))


def rod(P, r, n=8):
    return 'sweep(circle2d(%s,segs=%d),%s)' % (f(r), seg(n), pts(P))


def strip(P, wide, thick, closed=False, up=(0, 1, 0)):
    return 'sweep(rect2d(%s,%s),%s,%sup=(%d,%d,%d))' % (f(thick), f(wide), pts(P), 'closed=true,' if closed else '', up[2], -up[0], up[1])


def eased(P, r, closed=False):
    """The path P without turns too tight for a bar that reaches r from its middle: Sculta mitres the corners, and two mitres must not meet."""
    P = [np.asarray(p, float) for p in P]
    while len(P) > 4:
        Q = np.array(P)
        d = np.roll(Q, -1, 0) - Q
        n = np.linalg.norm(d, axis=1)
        u = d / np.maximum(n, 1e-9)[:, None]
        turn = np.arccos(np.clip((u * np.roll(u, 1, 0)).sum(1), -1, 1))
        if not closed:
            turn[[0, -1]] = 0
        need = 1.12 * r * (np.tan(np.minimum(turn, 3.0) / 2) + np.tan(np.minimum(np.roll(turn, -1), 3.0) / 2)) + 0.4
        short = (n - need)[:len(P) if closed else -1]
        i = int(short.argmin())
        if short[i] >= 0:
            break
        k = (i + 1) % len(P)
        if not closed and i == 0:
            P.pop(k)
        elif not closed and k == len(P) - 1:
            P.pop(i)
        else:
            P[i] = (P[i] + P[k]) / 2
            P.pop(k)
    return np.array(P)


def loop(P, r, n=6):
    """A closed ring of round bar through the points P."""
    return 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (f(r), seg(n), pts(eased(P, r, True)))


def bead(P, profile, up, closed=False):
    """A moulding along P. Its profile is (across, out); `up` is the way out."""
    P = eased(P, max(np.hypot(a, b) for a, b in profile), closed)
    return 'sweep([%s],%s,%sup=(%.4f,%.4f,%.4f))' % (','.join('(%s,%s)' % (f(a), f(b)) for a, b in profile), pts(P), 'closed=true,' if closed else '', up[2], -up[0], up[1])


def spaced(P, step, closed=False, close=3.0):
    """The polyline P with a point at least every `step` mm; its own corners stay."""
    P = [np.asarray(p, float) for p in P]
    out = []
    for a, b in zip(P, P[1:] + P[:1] if closed else P[1:]):
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
        out += [a + (b - a) * i / k for i in range(k)]
    out = out if closed else out + [P[-1]]
    kept = [out[0]]                                                         # (a sweep cannot turn between points that are closer than its corners need)
    for p in out[1:]:
        if np.linalg.norm(p - kept[-1]) > close:
            kept.append(p)
    if closed and np.linalg.norm(kept[-1] - kept[0]) <= close:
        kept.pop()
    return np.array(kept)


def stroke(P, wide):
    """A line P (2D) as a closed outline `wide` across."""
    P = np.asarray(P, float)
    d = np.gradient(P, axis=0)
    n = np.stack((-d[:, 1], d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None] * wide / 2
    return np.vstack((P + n, (P - n)[::-1]))


def taper(P, sizes, up=(0, 1, 0), n=8, ends=True):
    """A lever: oval rings along the points P; sizes (half height along `up`, half width) for each point. The ends are rounded off."""
    import sdkfz222_kit
    P = np.asarray(P, float)
    n = max(4, [round(n * _STATE.get('near', 1) ** 0.5), n * 3 // 4, n // 2, 4][_STATE['L']])
    d = np.gradient(P, axis=0)
    rows = []
    for i, (p, (a, b)) in enumerate(zip(P, sizes)):
        t = d[i] / np.linalg.norm(d[i])
        side = np.cross(t, up)
        side /= np.linalg.norm(side)
        top = np.cross(side, t)
        ring = lambda k, s: [p + t * s + (top * a * np.cos(u) + side * b * np.sin(u)) * k for u in np.arange(n) * 2 * np.pi / n]      # noqa: E731
        cap = min(a, b) * 0.5 if ends and _STATE['L'] < 2 else 0
        if i == 0 and cap:
            rows.append(ring(0.55, -cap))
        rows.append(ring(1.0, 0))
        if i == len(P) - 1 and cap:
            rows.append(ring(0.55, cap))
    return sdkfz222_kit.skin(sys.modules[__name__], rows)


def solid_of(rows):
    """A closed solid through rings of points; both ends are closed flat."""
    import sdkfz222_kit
    return sdkfz222_kit.skin(sys.modules[__name__], rows)


def turned(P, at, to=(0, 0, 1), n=16, exactly=0):
    """A turned part: P (radius, along), standing at `at` with its axis along `to`; n sides at the near level."""
    to = np.asarray(to, float) / np.linalg.norm(to)
    x, y, z = to[2], -to[0], to[1]
    tip = np.degrees(np.arccos(np.clip(z, -1, 1)))
    turn = np.degrees(np.arctan2(y, x)) if tip > 1e-3 else 0
    return 'revolve([%s],segs=%d) | rot(0,%.3f,0) | rot(0,0,%.3f) | move%s' % (
        ','.join('(%s,%s)' % (f(a), f(b)) for a, b in P), exactly or seg(n), tip, turn, pt(at))


def seg(n):
    return max([round(n * _STATE.get('near', 1)), round(n * 0.55), round(n * 0.32), round(n * 0.2)][_STATE['L']], [6, 5, 4, 4][_STATE['L']] if n > 4 else 3)


MATS = {'Paint': (0.012, 0.013, 0.016), 'Cloth': (0.16, 0.11, 0.075), 'Roof': (0.24, 0.20, 0.15), 'Chassis': (0.03, 0.03, 0.03), 'Chrome': (0.5, 0.5, 0.48),
        'Rubber': (0.03, 0.03, 0.03), 'Wheel': (0.55, 0.45, 0.22), 'Wood': (0.3, 0.16, 0.06), 'Ivory': (0.7, 0.66, 0.5), 'Black': (0.015, 0.015, 0.015), 'Lens': (0.7, 0.7, 0.6), 'Red': (0.35, 0.02, 0.02),
        'Seat': (0.18, 0.12, 0.08), 'Plate': (0.02, 0.02, 0.02), 'Steel': (0.2, 0.2, 0.2), 'Glass': (0.3, 0.35, 0.35), 'Reference': (1, 0, 1)}


def text(level):
    """The whole car at a level as Sculta's text."""
    L = _STATE['L'] = level
    _STATE['corner'] = (9, 4, 2, 1)[L]
    out = ['# Written by tools/citroen_source.py, level %d' % L, 'units("mm")', 'smooth(40)',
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
    from citroen_inside import inside, wheel
    from citroen_parts import parts
    me = sys.modules[__name__]
    parts(me, L, let, part, both)
    inside(me, L, let, part, both)
    wheel(me, L, let, part, both)
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.modules['citroen_source'] = sys.modules['__main__']
    level = int(sys.argv[1])
    with open(os.path.join(sys.argv[2], 'Citroen11_%d.sculta' % level), 'w', newline='\n', encoding='utf-8') as fp:
        fp.write(text(level))
