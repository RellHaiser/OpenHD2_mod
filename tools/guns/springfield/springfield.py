"""springfield.py : Springfield rifles, made new from photos 2026-12-28 at real size (1,103 mm). SP_VARIANT = a1 (item 14: M1903A1, the M1903 in the Type C stock with its full pistol grip) | a1un (15: the same with the Marines' eight-power Unertl) | m1903, unertl (straight stock; retired 12-29, retired_m1903/) | a3 (460: M1903A3) | a4 (461: M1903A4, Weaver M73B1).
A(X, Y) = pixels of the NRA museum's 01858_r.jpg made level (work/level.py -> scratch/R.png), 0.438 mm each: overall length, barrel length and barrel width all give that scale. Widths: 01858_d1, d2 (from above), d4 (bolt open).
A3, A4, Unertl: B(x, y) = pixels of M1903A4Weaver.jpeg (IMFDB, 2,400 px); A3's rear sight and receiver: American Rifleman, "I Have This Old Gun: Model 1903A3"; Unertl: ScopedSpringfield.jpg (IMFDB).
A1's stock: a1_unertl_l.png turned round and laid over A by muzzle, band and the stock's bolts (1.5 px); how long and high the butt is: a1_m1903_and_a1.png, both rifles in one photo (8 mm longer than the M1903's, as high).
Millimetres, x right, y up, z to the muzzle, the axes of the game's rifle: bolt turns about y = 46, trigger at z = -66; then handle, butt and grip lie where the game's do. The muzzle is 82 mm further forward, the magazine 75 mm further back:
the game's rifle is 98 mm too short, its action too far forward (springfield_clips.py brings the hand with the rounds back).
Sights: the real leaf stands 30 mm above the bore, the front blade 24; both are at 27 here, so that the line of sight is level. The handguard has the real sighting groove, or its hump would hide the post."""
import math
import os
import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _p in (str(_ROOT),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import outline as O
import shapes as SH
from cast import Script, across, along, at, ccw, circ, round_poly, tube, turn_x, turn_z, vertical
from outline import body, pts, soft
from solids import arch, box, capsule, curve, dome, oval, side

VAR = os.environ.get("SP_VARIANT", "m1903")
assert VAR in ("m1903", "unertl", "a3", "a4", "a1", "a1un")
NEW, SCOPED, A4, UN, A1 = VAR in ("a3", "a4"), VAR in ("unertl", "a4", "a1un"), VAR == "a4", VAR in ("unertl", "a1un"), VAR in ("a1", "a1un")
ROOT = {"m1903": "w_spring", "unertl": "w_springo", "a3": "w_spr03a3", "a4": "w_spr03a4", "a1": "w_spring", "a1un": "w_springo"}[VAR]
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
if SCOPED:                                                               # the telescope adds a quarter: rounder things get fewer corners, to stay near the guide's 30,000 vertices
    import cast as _cast
    _circ = _cast.circ
    circ = _cast.circ = lambda u, v, r, n=28, o=0.5, r2=None: _circ(u, v, r, max(8, round(n * .74)) if n >= 14 else n, o, r2)
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.6, "fsight": 2.0, "receiver": 1.35, "sleeve": 1.6, "safety": 1.6, "cocking": 1.5, "extractor": 1.1, "bolt": 1.0, "handle": 1.25, "trigger": .8, "guard": .6, "bands": .7, "nose": .7, "barrel": .55, "sbase": .9, "cutoff": 1.4,
         "wood_stock": .55, "wood_hguard": .8, "bplate": .22, "disc": .5, "swivel": .4, "case": .8, "bullet": .8, "follower": .5, "scope": 1.2, "mount": 1.0, "lens": .8, "screw": .9}
GAIN = (1.1, 1.62 if SCOPED else 1.88)
CREASE = {"wood_stock": 32, "wood_hguard": 32}

AX = 46.0
SIGHT = AX + (29.0 if NEW else 27.0)
K = .438
_ba = lambda X: 924 - (X - 1100) * .0016
ZA = lambda X: 690.4 + (X - 2642) * K
A = lambda q: (ZA(q[0]), AX + (_ba(q[0]) - q[1]) * K)
YA = lambda X, Y: A((X, Y))[1]
_xb = lambda x: 2642 - (2392 - x) * 1.0626                               # column of the A4's photo in R.png
_yb = lambda y, x: _ba(_xb(x)) + (y - 260.5 - (2392 - x) * .0068) * 1.0626
B = lambda q: (_xb(q[0]), _yb(q[1], q[0]))
XZ = lambda z: 2642 + (z - 690.4) / K
O.setup(A, ZA, lambda y, x=915: YA(x, y))

FACE = ZA(1266)                                                          # bolt face, closed: the lugs stand inside the ring
TRAVEL = 107.0
AHEAD = 80.0 if NEW else 110.0                                            # mm the rifle lies further forward when aimed than the game's
MUZ = ZA(2642)
W0, W1 = AX + .6, AX + 5.9                                               # upper edge of the stock beside the bolt, beside the barrel
KNOB = (44.0, AX - 22.8, ZA(929))

_t = lambda q: [(X, YA(X, y)) for X, y in q]
_u = lambda q: [(_xb(x), YA(_xb(x), _yb(y, x))) for x, y in q]
FORE_T = [(1000, W0), (1200, W0), (1238, AX + 1.2), (1262, AX + 3.6), (1288, W1), (1400, W1), (2380, W1 - .6)]
FORE_B = [(960, 1042), (1000, 1040), (1100, 1036.6), (1240, 1030), (1350, 1024.5), (1500, 1017.6), (1650, 1011.6), (1845, 1003), (1950, 993.6), (2100, 986.4), (2240, 981), (2380, 976.5)]
if A4:
    ST_T = curve(_u([(28, 367), (32, 361), (40, 355), (50, 352.4), (70, 349.4), (100, 346), (200, 338), (300, 334), (400, 333), (500, 334), (540, 335), (566, 337.4), (588, 340.4), (606, 338), (625, 331.6), (650, 321), (670, 312), (700, 297.6), (730, 287), (760, 280)]) + _t([(920, 930), (950, 925)]) + FORE_T)
    ST_B = curve(_u([(28, 445), (32, 482), (40, 538), (50, 582), (58, 596), (70, 603), (85, 606), (104, 604), (150, 591), (200, 577), (300, 548), (400, 520), (500, 492), (560, 475), (584, 468.6), (600, 463.4), (614, 456), (630, 445), (650, 430.4), (670, 417.6), (690, 407)]) + _t([(870, 1055), (910, 1047)] + FORE_B))
    REAR = [B(q) for q in ((40, 340), (33, 361), (26, 375), (24.4, 400), (27, 440), (32, 485), (37.6, 520), (42, 552), (48, 580), (57, 596), (72, 604.4), (84, 640))]
    R0 = _xb(28)
elif A1:
    ST_T = curve(_t([(108, 1039.5), (110.6, 1023.6), (115.7, 1012.6), (123.3, 1006.6), (133.5, 1001.8), (149, 998.6), (172, 996.1), (205, 994.1), (265, 992.4), (356, 991.2), (448, 989.9), (534, 989.1), (595, 988.2), (632, 987.5), (646, 987.7), (656, 988.5), (666, 990.4), (676, 994), (685.5, 998.9), (695, 1003.2), (705, 1005.4), (714.5, 1004.6), (724, 1001.7), (739, 995.8), (754, 988.7), (769, 981.7), (784, 975), (799.4, 968.2), (814.5, 962.2), (832, 956.4), (860, 947.2), (890, 937.4), (920, 930), (950, 925)]) + FORE_T)
    ST_B = curve(_t([(108, 1058), (110.6, 1094.9), (115.7, 1137.9), (120.8, 1177.3), (127.2, 1220.4), (133.5, 1249.9), (141.2, 1262.3), (151.4, 1271.8), (164, 1276.1), (174.3, 1277.5), (189.5, 1275.9), (205, 1272.4), (250, 1259.9), (311, 1243.4), (386, 1223), (475, 1197.8), (564, 1172.4), (607, 1159.6), (630, 1154), (641.8, 1154.4), (651.5, 1158), (666, 1163.8), (680.6, 1168.9), (695, 1173.8), (710, 1177.6), (721.8, 1179), (730.2, 1178), (736.2, 1174.6), (741.1, 1167.7), (746.2, 1155), (752.5, 1137), (761.4, 1118.6), (771.5, 1104), (784.2, 1090), (800, 1077.6), (815, 1069.6), (832, 1063.6), (850, 1059), (870, 1055), (910, 1047)] + FORE_B))
    REAR = [(190, 945), (149, 997.4), (129.7, 1002.6), (119.5, 1009), (113.1, 1017.5), (109.3, 1029.7), (107.8, 1046.9), (108.6, 1076.4), (111.6, 1115.8), (118, 1165), (125.7, 1214.2), (132.1, 1247.5), (139.8, 1261.9), (151.4, 1272.5), (164.1, 1277.2), (182, 1335)]
    R0 = 108.0
else:
    ST_T = curve(_t([(128.5, 1215), (131, 1168), (136, 1131), (143, 1097), (152, 1072), (160, 1057), (170, 1048), (180, 1043.6), (200, 1041), (300, 1033), (400, 1026), (500, 1017), (560, 1012), (600, 1008.6), (620, 1010), (640, 1013), (660, 1015), (680, 1013.6), (700, 1010), (730, 1001), (760, 989.4), (800, 971), (830, 959), (860, 947.4), (890, 937.4), (920, 930), (950, 925)]) + FORE_T)
    ST_B = curve(_t([(128.5, 1277), (131, 1290), (136, 1302), (145, 1312), (158, 1320), (170, 1323), (182, 1321.6), (200, 1316), (240, 1303), (300, 1281), (350, 1260), (412, 1236), (460, 1216.6), (500, 1200), (556, 1175.6), (600, 1152), (650, 1132.6), (700, 1113), (750, 1094), (800, 1076), (840, 1063), (870, 1055), (910, 1047)] + FORE_B))
    REAR = [(200, 990), (170, 1048), (160, 1056), (150, 1076), (141, 1104), (135, 1136), (131, 1168), (128.4, 1200), (127, 1240), (128, 1275), (133, 1296), (144, 1311), (160, 1321), (176, 1324), (200, 1380)]
    R0 = 128.5
ST_W = curve([(127, 11.0), (131, 16.0), (138, 19.2), (150, 21.2), (170, 22.0), (250, 22.2), (400, 21.4), (520, 20.2), (580, 18.6), (640, 17.0), (700, 16.6), (750, 17.2), (800, 18.4), (850, 20.0), (900, 21.6), (950, 22.8), (1000, 23.2), (1250, 23.4), (1350, 23.0), (1550, 22.0), (1700, 20.8), (1845, 19.6), (1880, 19.0), (2050, 18.0), (2380, 17.0)])
if A1:
    ST_W = curve([(106.6, 11.0), (110.6, 16.0), (117, 19.2), (129, 21.2), (149, 22.0), (250, 22.2), (400, 21.4), (520, 20.6), (600, 19.8), (660, 19.0), (700, 18.4), (740, 17.8), (780, 17.6), (815, 18.6), (850, 20.0), (900, 21.6), (950, 22.8), (1000, 23.2), (1250, 23.4), (1350, 23.0), (1550, 22.0), (1700, 20.8), (1845, 19.6), (1880, 19.0), (2050, 18.0), (2380, 17.0)])
_hf = [(1845, 886), (1860, 888), (1880, 890.6), (1950, 890.4), (2380, 890)]
HG_T = curve(_t(([(1330, 872.6), (1360, 871.4), (1420, 871.8), (1500, 873.4), (1700, 880.4)] if NEW else [(1520, 868), (1540, 863.6), (1552, 862.8), (1600, 865), (1700, 873)]) + _hf))
XH = 1338 if NEW else 1547                                               # where the handguard begins


def _fpv(p, n):
    """From the script's axes to the game's."""
    p, n = np.array(p, float), np.array(n, float)
    return np.stack([-p[:, 2], .0100 - p[:, 0], p[:, 1]], -1), np.stack([-n[:, 2], -n[:, 0], n[:, 1]], -1)


def _same(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_fpv, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "gunlock01": ["sleeve", "safety", "cocking", "extractor"], "cock": ["trigger"], "nabojnice": ["case"], "kulka": ["bullet"]}),
          "world": (_same, {ROOT: None})}


# --------------------------------------------------------------------------- wood

def sec(X, n=44, k=0.0):
    """Section of the stock at a column of A: egg-shaped at the butt, flat on top with straight sides along the action, round below."""
    t = min(max((X - 830) / 120, 0), 1)
    return oval(ST_T(X) + k, ST_B(X) - k, ST_W(X) + k, n, 2.35 + t * 4.8, .10 * (1 - t), 2.45 + .15 * t + (1.1 * min(max((X - 622) / 24, 0), 1) * min(max((770 - X) / 30, 0), 1) if A1 else 0))                      # the grip's end is flat, with round edges


def over(yt, ys, w, n=24, e=2.2):
    """Handguard: flat below, arched on top."""
    return [(w * math.copysign(abs(math.cos(math.pi * j / n)) ** (2 / e), math.cos(math.pi * j / n)), ys + (yt - ys) * abs(math.sin(math.pi * j / n)) ** (2 / e)) for j in range(n + 1)]


def whole(X, off, n=26):
    """Stock and handguard as one outline, off mm outside: the rear band."""
    ys, w = W1 - 1.6, ST_W(X)
    lo = [q for q in oval(ST_T(X), ST_B(X), w, 2 * n, 7.0, 0, 2.6) if q[1] < ys - 2]
    q = lo + over(HG_T(X), ys, w, n)
    c = (0, (ST_B(X) + HG_T(X)) / 2)
    q.sort(key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0]))
    return SH.inset(ccw(q), -off)


BAND = (1846, 1876)
NOSE = (2349, 2374)                                                      # where the upper band covers the wood
MAG = (1022, 1238)


def stock(P):
    S = [X for X in ([R0, 129.6, 131, 134, 138, 143, 150, 160] if not (A4 or A1) else [R0, R0 + 2, R0 + 5, R0 + 10, R0 + 18, R0 + 28] + [150, 160] * A1) if X > R0 - .1] + [172, 190, 220, 270, 330, 400, 470, 530, 570] + ([595, 610, 625, 640, 655, 670, 685, 700, 715, 730, 748, 766] if not A1 else [602, 622, 632, 641, 650, 660, 670, 680, 690, 700, 711, 721, 729, 735, 739.5, 744, 749, 755, 762, 772]) + [785, 805, 825, 845, 865, 885, 905, 925, 942, 950, 965, 1000, 1100, 1200, 1232, 1246, 1260, 1274, 1288, 1320, 1400, 1500, 1600, 1700, BAND[0] + 4]
    z0, z1 = ZA(948), ZA(1337)
    q = [(MAG[0] - 2, 900), (MAG[0] - 2, 1060), (MAG[1] + 2, 1060), (MAG[1] + 2, 900)]
    cuts = [box(z0, z1, -15.6, 15.6, AX - 13, 95), across([(-10.4, q_ := pts(q)), (10.4, q_)]), box(ZA(868), z0 + 1, -9.8, 9.8, AX - 9.4, 95), turn_z([(ZA(862), 9.8), (z0 + 1, 9.8)], 28, 0, AX + .6), turn_z([(z0, 15.8), (z1, 17.4)], 34, 0, AX), box(z0, z1, -17.0, 17.0, AX, 95),
            turn_z([(z1 - 2, 18.4 if not NEW else 15.2), (ZA(1524), 18.0 if not NEW else 13.0)], 40, 0, AX), box(z1 - 2, ZA(1524), *((-18.2, 18.2) if not NEW else (-14, 14)), AX, 95), turn_z([(ZA(1520), 11.4), (ZA(1900), 9.4)], 30, 0, AX), box(ZA(1520), ZA(1900), -10.6, 10.6, AX, 95),
            across([(8, [(ZA(948), AX - 7.4), (ZA(987), AX - 7.4), (ZA(987), 95), (ZA(948), 95)]), (45, [(ZA(944), AX - 17), (ZA(986), AX - 17), (ZA(986), 95), (ZA(944), 95)])]),        # the handle's notch
            box(ZA(1258), ZA(1317), 14, 21.2, AX - 7, 95),                                                                                                                                   # the lug beside the ring
            box(ZA(950), ZA(1086), -20.6, -10, AX - 7.2, 95), across([(-45, q_ := pts([(972, 890), (972, 936, 14), (984, 954, 12), (1012, 954, 12), (1024, 936, 14), (1024, 890)], 0, 5)), (-15.8, q_)])]
    cuts += [across([(-40, q_ := circ(*A(p), 4.6, 22)), (40, q_)]) for p in ((979, 990), (1266, 963))]
    P.part("wood_stock", along([(ZA(X), sec(X)) for X in S]), *cuts)
    f = lambda X, k=0.0: (ZA(X), oval(ST_T(X) - k, ST_B(X) + k, ST_W(X) - k, 40, 6, 0, 2.5))
    sl = across([(14.2, q_ := capsule(ZA(1880), ZA(1996), YA(1940, 945), 2.7, 6)), (30, q_)])                                                                                                # slot of the band's spring
    P.part("wood_stock", along([f(BAND[1] - 4), f(1990), f(2100), f(2240), f(NOSE[1] - 2)]), turn_z([(ZA(1860), 9.6), (ZA(2400), 8.4)], 26, 0, AX), box(ZA(1860), ZA(2400), -8.8, 8.8, AX, 95), sl)
    # butt plate: smooth steel over the end of the butt
    i = [(x + 5.4, y) for x, y in REAR]
    c = across([(-40, q_ := [A(u) for u in i] + [A((420, REAR[-1][1])), A((420, REAR[0][1]))]), (40, q_)])
    P.part("bplate", along([(ZA(X), oval(ST_T(X) + .12, ST_B(X) - .12, ST_W(X) + .12, 44, 2.35, .1)) for X in S if X <= 191]), c)
    for y in ((1100, 1262) if not (A4 or A1) else (1054, 1212) if A1 else (1030, 1180)):
        x = float(np.interp(y, [q[1] for q in REAR[1:-1]], [q[0] for q in REAR[1:-1]]))
        P.part("screw", along([(ZA(x - .6), circ(0, YA(x, y), 3.4, 18)), (ZA(x + 1.2), circ(0, YA(x, y), 4.6, 18)), (ZA(x + 8), circ(0, YA(x, y), 4.6, 18))]), box(ZA(x - 6), ZA(x), -7, 7, YA(x, y) - .6, YA(x, y) + .6))
    # the two bolts through the stock
    for X, Y in ((979, 990), (1266, 963)):
        z, y = A((X, Y)); w = ST_W(X) - (.9 if X < 1000 else 1.3)
        P.part("disc", across([(w - 5, circ(z, y, 4.6, 24)), (w - .4, circ(z, y, 4.6, 24)), (w, circ(z, y, 4.1, 24))]), across([(w - .8, circ(z, y, 2.6, 18)), (w + 2, circ(z, y, 2.6, 18))]), *[turn_x([(w - 1.3, .8), (w + 2, .8)], 10, z + d, y + e) for d, e in ((-3.5, 1.2), (3.5, -1.2))])
        P.part("disc", across([(-w, circ(z, y, 4.1, 24)), (-w + .4, circ(z, y, 4.6, 24)), (-w + 5, circ(z, y, 4.6, 24))]))
    # butt swivel in its plate
    X0, X1 = (296, 375) if not (A4 or A1) else (272, 351) if A1 else (_xb(182), _xb(249))
    a = math.atan2(ST_B(X1) - ST_B(X0), ZA(X1) - ZA(X0)); zc = (ZA(X0) + ZA(X1)) / 2; yc = (ST_B(X0) + ST_B(X1)) / 2
    r_ = lambda u, v: (zc + u * math.cos(a) - v * math.sin(a), yc + u * math.sin(a) + v * math.cos(a))
    P.part("swivel", body(round_poly([r_(-23, 4), r_(-23, -1.2), r_(23, -1.2), r_(23, 4)], [0, .8, .8, 0], 2), -5.4, 5.4, .6))
    P.part("swivel", body(round_poly([r_(-5, 2), r_(-4, -6), r_(4, -6), r_(5, 2)], [0, 2, 2, 0], 3), -4.4, 4.4, .6))
    loop(P, zc, yc - 3.8, 15.0, 12.6)
    # handguard
    h = lambda X, k=0.0: (ZA(X), over(HG_T(X) - k, W1 - 1.4 - (.0 if X < BAND[1] else .3), ST_W(X) - .1 - k, 28))
    e = turn_z([(ZA(1300), 17.6 if NEW else 14.0), (ZA(1500), 14.6 if NEW else 13.0), (ZA(1900), 9.6)], 34, 0, AX)
    gr = turn_z([(ZA(XH - 20), 15), (ZA(1800), 15)], 36, 0, SIGHT - 2.7 + 15)
    if NEW:
        P.part("wood_hguard", along([h(XH, 2.0), h(XH + 2, .7), h(XH + 6), h(1400), h(1480), h(1560), h(1650), h(1750), h(BAND[0] + 4)]), e)
    else:                                                                # scooped out behind the sight's base, then the steep face
        P.part("wood_hguard", along([h(XH, 1.0), h(XH + 1.6, .3), h(XH + 5), h(1600), h(1650), h(1720), h(1790), h(BAND[0] + 4)]), e, gr, *([box(ZA(1677), ZA(1723), -11, 11, AX, 100)] if UN else []))
        lo = lambda X, y, k=0.0: (ZA(X), over(YA(X, y) - k, W1 - 1.4, ST_W(X) - .1 - k, 28))
        P.part("wood_hguard", along([lo(1521, 882, 1.6), lo(1523, 881, .3), lo(1530, 880), lo(1537, 878), lo(1543, 873), lo(XH + 2, 866)]), e, gr)
    P.part("wood_hguard", along([h(BAND[1] - 4), h(1960), h(2150), h(NOSE[1] - 2)]), turn_z([(ZA(1860), 9.7), (ZA(2400), 8.5)], 26, 0, AX))
    P.part("inner", turn_z([(ZA(1345 if NEW else 1526), 12.4 if NEW else 11.2), (ZA(1840), 9.9)], 20, 0, AX))
    # clips that hold the front handguard
    for X in (2088, 2324):
        w = ST_W(X)
        for s in (-1, 1): P.part("bands", across(sorted([(s * (w - 3), q_ := [(ZA(X) + 5.6 * math.cos(t), W1 - .8 + 4.6 * math.sin(t)) for t in np.linspace(0, math.pi, 11)]), (s * (w - .55), q_)])))


def loop(P, zc, yt, a, h, open_=False, r=1.9):
    """Sling swivel hanging from (zc, yt): a wide loop of wire, a = half its length, h its height."""
    c = min(5.0, h / 2 - 1.0); g = lambda u, v: [(0, yt - h / 2 + v * (h / 2 - c) + v * c * math.sin(t), zc + u * (a - c) + u * c * math.cos(t)) for t in np.linspace(0, math.pi / 2, 5)]
    p = [(0, yt, zc)] + g(1, 1)[::-1] + g(1, -1) + g(-1, -1)[::-1] + g(-1, 1) + [(0, yt, zc)]
    if open_:
        P.part("swivel", tube([(0, yt - h, zc + 1.8)] + g(1, -1)[::-1] + g(1, 1) + g(-1, 1)[::-1] + g(-1, -1) + [(0, yt - h, zc - 1.8)], r, 10))
    else:
        P.part("swivel", tube(p, r, 10))


# --------------------------------------------------------------------------- action

ZB0, ZB1, ZR0, ZR1 = ZA(986), ZA(1057), ZA(1242), ZA(1313)              # bridge, ring


def receiver(P):
    hole = turn_z([(-120, 9.15), (ZR1 - 6, 9.15)], 34, 0, AX)
    # ring with the flat-faced lug at its right; collar of the barrel
    port = across([(8, q := [(ZR0 - 2, AX - 7), (ZR0 + 5, AX - 7), (ZR0 + 5, AX + 6.4), (ZR0 - 2, AX + 6.4)]), (14, q)])
    P.part("receiver", turn_z([(ZR0, 15.9), (ZR0 + .8, 16.6), (ZR1 - .3, 16.6), (ZR1, 16.2)], 60, 0, AX), hole, port)
    P.part("receiver", body(round_poly([(ZA(1254), AX - 6.5), (ZA(1313), AX - 6.5), (ZA(1312), AX + 7.6), (ZA(1266), AX + 7.6), (ZA(1254), AX + 2)], [0, 0, .8, 3, 3], 3), 11, 20.0, 1.0), turn_z([(ZA(1240), 15.6), (ZA(1330), 15.6)], 40, 0, AX)); P.part("inner", turn_x([(19.2, 1.5), (20.05, 1.5)], 12, *A((1291, 908))))
    P.part("sbase" if NEW else "barrel", turn_z([(ZR1 - .5, 16.4), (ZA(1314), 16.4), (ZA(1336), 16.4), (ZA(1337), 15.8)], 56, 0, AX))
    P.part("inner", turn_z([(ZR1 - 8, 9.6), (ZR1 - 7, 9.6)], 24, 0, AX), turn_z([(ZR1 - 12, 6.2), (ZR1 - 2, 6.2)], 22, 0, AX)); P.part("inner", turn_z([(ZR1 - 6, 6.6), (ZR1 + 12, 6.6)], 18, 0, AX))
    # bridge: arch with a hump, hollow for the safety lug; the clip's guide in front
    br = lambda z, k=0.0, yt=16.4: (z, [(x, AX + (y - AX) * (yt - k) / (16.4 - k) if y > AX else y) for x, y in arch(16.4 - k, AX + 16.4 - k, AX - 9, 36)])
    lugway = box(-90, 60, -6.2, 6.8, AX, AX + 14.6)
    lever = across([(9.4, q := [(ZB0 - 20, 20), (ZA(988.5), 20), (ZA(988.5), 95), (ZB0 - 20, 95)]), (30, q)])
    P.part("receiver", along([br(ZB0 - 1.2, .8), br(ZB0 - .3), br(ZB1 - .9), br(ZB1, .9)]), hole, lugway, lever)
    top = 17.8 if NEW else 18.8
    if not A4:
        P.part("receiver", along([(z, round_poly([(-10.4 - e, AX + 9), (9.2 + e, AX + 9), (8.2 - k, AX + top - k), (-9.4 + k, AX + top - k)], [0, 0, 3.0, 3.0], 4)) for z, k, e in ((ZA(989), .9, 0), (ZA(992), 0, 0), (ZA(1042), 0, 0), (ZA(1045.5), 1.2, 0))]), hole, lugway, box(ZA(1036), ZA(1050), -6.6, 6.6, AX + 17.0, 95))
    # side rails: at the left a thick rail with its scoop, at the right low beside the extractor
    P.part("receiver", along([(ZB1 - 2, q := [(-16.0, AX - 9), (-16.4, AX + 3), (-15.6, AX + 7), (-13.4, AX + 9.6), (-10.6, AX + 10.6), (-7.6, AX + 10.4), (-6.0, AX + 9.4), (-6.0, AX + 7.4), (-9.3, AX + 2), (-9.3, AX - 9)]), (ZR0 + 1, q)]),
           across([(-20, q := pts([(1074, 880), (1078, 904, 7), (1102, 904, 7), (1110, 880)], 0, 5)), (0, q)]) if not NEW else across([(-20, q := pts([(1060, 880), (1062, 903, 4), (1226, 903, 6), (1234, 890, 3), (1240, 880)], 0, 4)), (0, q)]))
    P.part("receiver", body([(ZB1 - 2, AX - 11), (ZR0 + 1, AX - 11), (ZR0 + 1, AX - 1.4), (ZR0 - 5, AX - 2.6), (ZB1 - 2, AX - 2.6)], 9.6, 16.4, .7)); P.part("receiver", body([(ZB1 - 1, AX - 11), (ZR0 + 1, AX - 11), (ZR0 + 1, AX - 7.2), (ZB1 - 1, AX - 7.2)], -13.2, -8.7, .3))
    # tang under the cocking piece
    P.part("receiver", body(pts([(866, 948), (869, 938), (900, 928.6), (948, 926), (948, 950)], 0), -8.8, 8.8, 1.2), turn_z([(-100, 8.2), (-30, 8.2)], 28, 0, AX + .8), box(-110, -20, -2.4, 2.4, AX - 9.8, 60))
    P.part("screw", vertical([(YA(882, 945), circ(0, ZA(877), 3.4, 18)), (YA(882, 936.4), circ(0, ZA(877), 3.4, 18)), (YA(882, 935.8), circ(0, ZA(877), 2.8, 18))]))
    # cutoff at the left: spindle in its housing, the plate turned up to ON
    c = (-14.6, AX + .8); cy = lambda a, b, r, k=.5: turn_z([(ZA(a), r - k), (ZA(a) + k, r), (ZA(b) - k, r), (ZA(b), r - k)], 26, *c)
    P.part("receiver", cy(956, 980.4, 5.7)); P.part("cutoff", cy(980.8, 1005, 5.5, .4)); P.part("receiver", cy(1005.4, 1084, 5.7, 1.0)); P.part("receiver", body(round_poly([(ZA(956), AX - 9), (ZA(1080), AX - 9), (ZA(1080), AX + 3), (ZA(956), AX + 3)], .8, 2), -19.6, -9.4, 1.0), cy(980.4, 1005.4, 8, .05))
    P.part("cutoff", along([(z, round_poly([(-18.8 - k, AX + 3), (-14.2 - k, AX + 3), (-16.2, AX + 17.4 - k), (-19.6, AX + 17.0 - k)], [0, 0, .7, .7], 2)) for z, k in ((ZA(977), .3), (ZA(978), 0), (ZA(1011), 0), (ZA(1012), .3))])); P.part("screw", turn_z([(ZA(952), 1.6), (ZA(957), 2.2)], 12, *c))
    # dark below the rounds, magazine, follower
    P.part("inner", body(pts([(MAG[0], 1036), (MAG[0], 1034), (MAG[1], 1025), (MAG[1], 1027)]), -10.2, 10.2, 0))
    for X in MAG: P.part("inner", box(ZA(X) - .6, ZA(X) + .6, -10.2, 10.2, YA(X, 1034 if X < 1100 else 1022), AX - 9))
    for s in (-1, 1): P.part("inner", box(ZA(MAG[0]), ZA(MAG[1]), *side(s, 9.6, 10.2), YA(1130, 1027), AX - 9))
    P.part("follower", body(round_poly([(ZA(1030), AX - 26), (ZA(1230), AX - 26), (ZA(1230), AX - 23), (ZA(1030), AX - 23)], .8, 2), -8.6, 4.0, .6)); P.part("follower", body(round_poly([(ZA(1034), AX - 24), (ZA(1206), AX - 24), (ZA(1202), AX - 19.6), (ZA(1034), AX - 19.6)], 1, 2), -8.4, -1.6, .8))


def guard(P):
    fl = lambda q, w, b=.7: P.part("guard", body(pts(q, 0, 3), -w, w, b))
    if NEW:                                                              # pressed from sheet: a flat strip, squarer loop, ribbed floorplate
        fl([(1004, 1036), (1004, 1044, 1), (1240, 1034, 1), (1240, 1026)], 11.0); fl([(1062, 1036), (1070, 1046.4, 3), (1190, 1040.6, 3), (1200, 1030)], 7.4, 1.4); fl([(1236, 1026), (1238, 1033, 1), (1322, 1028.6, 2), (1324, 1022)], 8.6); fl([(822, 1064), (824, 1072, 1), (874, 1057), (1006, 1044), (1006, 1036), (880, 1048)], 8.0)
        g = O.smooth([(858, 1054), (862, 1062), (867, 1078), (872, 1093), (880, 1105), (893, 1111.6), (915, 1113.4), (950, 1112.6), (966, 1106), (975, 1096), (979, 1078), (981, 1058), (983, 1044)], 4); t = 1.5; w = 6.0
        p = np.array(g); q = np.gradient(p, axis=0); n = np.stack([-q[:, 1], q[:, 0]], -1) / np.linalg.norm(q, axis=1)[:, None]
        P.part("guard", body([tuple(u) for u in np.vstack([p + n * t, (p - n * t)[::-1]])], -w, w, .7, 2))
    else:
        fl([(1000, 1036), (998, 1047.6, 1), (1020, 1046.6), (1238, 1033.4, 1), (1238, 1026)], 11.0); fl([(1234, 1026), (1238, 1032, 1), (1320, 1027.8, 2), (1324, 1022)], 8.6); fl([(820, 1064), (822, 1070.6, 1), (870, 1058), (900, 1050.6), (1002, 1046), (1002, 1036), (870, 1050)], 8.0)
        i = O.smooth([(890, 1050), (884.4, 1061), (883.2, 1072), (886.4, 1083), (893.6, 1092.6), (905, 1099), (925, 1101.4), (946, 1098.6), (962, 1091), (973, 1080), (978.4, 1066), (977, 1052), (970, 1042)], 3) + [A((950, 1028)), A((900, 1028))]
        P.part("guard", body(O.smooth([(860, 1050), (867, 1060), (869.6, 1077), (875.6, 1090), (886, 1100), (902, 1106.2), (926, 1107.4), (950, 1103.4), (970, 1094.6), (983.6, 1080), (989, 1066), (990, 1055), (995, 1047), (1002, 1043)], 3) + [A((1000, 1034)), A((900, 1034))], -6.4, 6.4, 1.2, 2), across([(-9, i), (9, i)]))
        P.part("screw", vertical([(YA(1010, 1047.4), circ(0, ZA(1010), 2.6, 16)), (YA(1010, 1046.8), circ(0, ZA(1010), 3.1, 16)), (YA(1010, 1040), circ(0, ZA(1010), 3.1, 16))]))
    P.part("screw", vertical([(YA(1300, 1029.6), circ(0, ZA(1296), 3.6, 18)), (YA(1300, 1028.8), circ(0, ZA(1296), 4.4, 18)), (YA(1300, 1022), circ(0, ZA(1296), 4.4, 18))]))
    P.part("trigger", body(soft(TRIG, .4, 2, 3), -3.7, 3.7, .9, 2))


TRIG = [(900, 1040), (926, 1040), (917, 1050), (912.6, 1060), (911, 1072), (912, 1083), (916, 1093), (921.6, 1100), (920, 1104.6), (914, 1101.6), (906.6, 1093), (901.6, 1081), (899.6, 1068), (901, 1055)]
GUARD = {False: [(862, 1052), (873, 1062), (876.6, 1076), (881.6, 1088), (891, 1097), (905, 1102.6), (926, 1104.4), (948, 1101), (966, 1093), (978.6, 1080), (983.6, 1066), (983, 1053), (988, 1042)],
         True: [(858, 1054), (862, 1062), (867, 1078), (872, 1093), (880, 1105), (893, 1111.6), (915, 1113.4), (950, 1112.6), (966, 1106), (975, 1096), (979, 1078), (981, 1058), (983, 1044)]}[NEW]


def bolt(P):
    z1 = FACE
    P.part("bolt", turn_z([(ZA(953), 8.9), (ZA(1100), 8.9), (z1 - 11.4, 8.9), (z1 - 11, 8.5), (z1 - 9.8, 8.5), (z1 - 9.4, 8.9), (z1 - .8, 8.9), (z1, 8.2)], 40, 0, AX), turn_z([(z1 - 1.8, 6.4), (z1 + 2, 6.4)], 24, 0, AX), turn_z([(z1 - 6, 1.1), (z1 + 2, 1.1)], 10, 0, AX))
    for s in (-1, 1): P.part("bolt", body(round_poly([(z1 - 9.4, AX + s * 6), (z1 - .4, AX + s * 6), (z1 - .4, AX + s * 13.2), (z1 - 9.4, AX + s * 13.2)], [0, 0, .8, .8], 3), -5.2, 5.2, .8))
    # the safety lug before the bridge; it goes through the hump when the bolt is opened
    r = lambda a, b, d=0.0: [(b * math.cos(t), AX + b * math.sin(t)) for t in np.linspace(-.16 - d, .42 + d, 8)] + [(a * math.cos(t), AX + a * math.sin(t)) for t in np.linspace(.42 + d, -.16 - d, 6)]
    P.part("bolt", along([(ZA(1060), r(8.2, 12.6)), (ZA(1061.6), r(8.2, 13.2)), (ZA(1072), r(8.2, 13.2)), (ZA(1078), r(8.2, 11.6)), (ZA(1092), r(8.2, 11.6)), (ZA(1099), r(8.2, 13.0)), (ZA(1102), r(8.2, 12.8))]))
    P.part("handle", turn_z([(ZA(952.4), 10.2), (ZA(953.6), 11.0), (ZA(983), 11.0), (ZA(985), 10.0)], 40, 0, AX))
    el = lambda x, y, X, ry, rz, e=2.0: (x, [(ZA(X) + rz * math.copysign(abs(math.cos(t)) ** (2 / e), math.cos(t)), y + ry * math.copysign(abs(math.sin(t)) ** (2 / e), math.sin(t))) for t in np.linspace(0, 2 * math.pi, 29)[:-1]])
    if A4:                                                               # turned down closer and hollowed, to pass the telescope
        P.part("handle", across([el(3, AX + 3.4, 969, 8.0, 6.8, 4), el(11, AX + 3.0, 969, 7.4, 6.6, 4), el(15.5, AX + 1.6, 968, 6.9, 6.2, 3.4), el(20, AX - 1.2, 965.5, 6.8, 5.6, 2.6), el(24.5, AX - 5.2, 960.5, 7.0, 5.1, 2.2), el(29, AX - 10, 954, 7.4, 4.7), el(33.6, AX - 14.6, 946, 7.2, 4.4), el(38.4, AX - 18.8, 938, 6.2, 4.2), el(42, AX - 21.4, 932, 5.2, 4.2)]))
    else:
        P.part("handle", across([el(3, AX + 3.6, 969, 8.2, 6.8, 4), el(11, AX + 3.4, 969, 7.8, 6.6, 4), el(16, AX + 2.4, 968.4, 7.3, 6.2, 3.4), el(21, AX + .2, 966.4, 7.0, 5.7, 2.6), el(26, AX - 3.6, 962, 7.0, 5.2, 2.2), el(30.6, AX - 8.6, 955.6, 7.4, 4.8), el(35, AX - 13.6, 947.6, 7.2, 4.5), el(39.4, AX - 18.4, 938.6, 6.2, 4.3), el(43, AX - 21.6, 931.6, 5.0, 4.2)]))
    kx, ky, kz = KNOB; r = 10.3
    P.part("handle", across([(kx + r * math.sin(t), circ(kz, ky, max(r * math.cos(t), .8), 30)) for t in np.radians(np.linspace(-85, 85, 21))]))


def sleeve(P):
    """Bolt sleeve with the safety (turned to the left: ready to fire), cocking piece with its knob, extractor. They slide with the bolt but do not turn."""
    sq = lambda X, w, yt, yb, r, k=0.0: (ZA(X), round_poly([(-w + k, yb + k), (w - k, yb + k), (w - k, yt - k), (-w + k, yt - k)], [r, r, r * .6, r * .6], 4))
    P.part("sleeve", along([sq(892, 8.6, AX + 9.0, AX - 8.6, 2.2, .6), sq(893, 8.6, AX + 9.0, AX - 8.6, 2.2), sq(926, 8.6, AX + 9.0, AX - 8.6, 2.4), sq(934, 9.4, AX + 9.2, AX - 9.4, 4.4), sq(941, 10.6, AX + 10.0, AX - 10.2, 7.4), sq(951, 10.9, AX + 10.6, AX - 10.6, 8.6), sq(952.2, 10.9, AX + 10.6, AX - 10.6, 8.6, .4)]))
    ys = AX + 11.8
    P.part("sleeve", along([(ZA(X), arch(6.6 - k, ys + 4.2 - k, AX + 4, 22)) for X, k in ((929.6, .5), (930.6, 0), (966, 0), (969.4, .3), (970.4, 1.2))]))
    P.part("safety", turn_z([(ZA(895), 3.0), (ZA(896), 4.1), (ZA(902.6), 4.1), (ZA(903.6), 3.4), (ZA(905.6), 3.4), (ZA(906.6), 4.3), (ZA(914), 4.3), (ZA(915), 3.5), (ZA(917), 3.5), (ZA(918), 4.3), (ZA(929.4), 4.3)], 24, 0, ys))
    w = [(1.0, ys + 2.6), (-4, ys + 3.2), (-9, ys + 2.6), (-15, ys + 1.6), (-21.6, ys + .8)]
    p = np.array(SH_smooth(w)); q = np.gradient(p, axis=0); n = np.stack([-q[:, 1], q[:, 0]], -1) / np.linalg.norm(q, axis=1)[:, None]; th = np.linspace(1.9, 1.5, len(p))[:, None]
    s = [tuple(u) for u in np.vstack([p + n * th, (p - n * th)[::-1]])]
    P.part("safety", along([(ZA(897), SH.inset(ccw(s), .4)), (ZA(897.8), s), (ZA(925.4), s), (ZA(926.2), SH.inset(ccw(s), .4))]))
    kn = lambda r, d: [((r - (d if j % 2 else 0)) * math.cos(math.pi * j / 32), AX + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / 32)) for j in range(64)]
    P.part("cocking", turn_z([(ZA(872.6), 8.0), (ZA(875), 6.6), (ZA(878), 5.6), (ZA(882), 5.0), (ZA(885), 4.8), (ZA(895), 4.8)], 34, 0, AX)); P.part("cocking", along([(ZA(857), kn(7.4, .0)), (ZA(859), kn(8.9, .35)), (ZA(869), kn(8.9, .35)), (ZA(872.8), kn(8.1, 0))])); P.part("cocking", turn_z([(ZA(855.6), 5.4), (ZA(857.4), 7.3)], 30, 0, AX))
    # extractor: a long spring at the right of the bolt
    ar = lambda r0, r1, a, n=9, m=.02: [(r1 * math.cos(t), AX + r1 * math.sin(t)) for t in np.linspace(m - a, m + a, n)] + [(r0 * math.cos(t), AX + r0 * math.sin(t)) for t in np.linspace(m + a, m - a, n)]
    E = [(ZA(1104), 8.95, 10.6, .40), (ZA(1106), 8.95, 11.6, .44), (ZA(1114), 8.95, 11.6, .44), (ZA(1122), 8.95, 11.4, .30), (ZA(1190), 8.95, 11.4, .30), (ZA(1198), 8.95, 11.6, .44), (FACE - 5, 8.95, 11.8, .46), (FACE + 1.4, 8.95, 11.2, .42)]
    P.part("extractor", along([(z, ar(a, b, c)) for z, a, b, c in E])); P.part("extractor", along([(ZA(1216), q := ar(8.96, 9.9, 1.0, 21)), (ZA(1228), q)]))


def SH_smooth(q, k=5):
    import cast
    return [tuple(u) for u in cast.smooth(q, k)]


TOP, ZR = AX - 13.6, ZA(1027)                                            # the uppermost round in the magazine, its rear end


def rounds(P, n=26):
    """Calibre .30-06: one round, the uppermost in the magazine; the hand brings the same one when loading."""
    P.part("case", turn_z([(ZR, 5.3), (ZR + .3, 5.98), (ZR + 1.2, 5.98), (ZR + 1.5, 5.2), (ZR + 2.6, 5.2), (ZR + 3.6, 5.95), (ZR + 49.5, 5.58), (ZR + 53.6, 4.32), (ZR + 63.3, 4.3)], n, 0, TOP), turn_z([(ZR - 1, 2.7), (ZR + .25, 2.7)], 14, 0, TOP))
    P.part("bullet", turn_z([(ZR + 58, 3.9), (ZR + 65, 3.9), (ZR + 70, 3.6), (ZR + 76, 2.7), (ZR + 81, 1.6), (ZR + 84, .8), (ZR + 84.8, .3)], n - 4, 0, TOP))


# --------------------------------------------------------------------------- barrel, bands, sights

def front(P):
    P.part("barrel", turn_z([(ZA(1330), 14.0), (ZA(1520), 10.6), (ZA(1900), 9.0), (ZA(2300), 7.9), (ZA(2480), 7.5), (ZA(2620), 7.4), (ZA(2640), 7.4), (ZA(2641.4), 6.8), (MUZ, 5.4)], 40, 0, AX), turn_z([(MUZ - 40, 3.85), (MUZ - 1.2, 3.85), (MUZ + 1, 5.0)], 26, 0, AX), *([box(ZA(a), ZA(b), -6, 6, AX + 6.5, 80) for a, b in ((2564, 2578), (2604, 2612))] if A4 else []))
    # rear band; its swivel below
    b = lambda X, k: (ZA(X), whole(BAND[0] + 14 + (X - BAND[0] - 14) * .4, k))
    q = [b(1847, .3), b(1848, 1.3), b(1874, 1.3), b(1875, .4)] if NEW else [b(1846, .3), b(1847, 1.3), b(1855, 1.4), b(1857, .8), b(1865, .8), b(1867, 1.4), b(1875, 1.3), b(1876, .4)]
    P.part("bands", along(q), turn_z([(ZA(1840), 9.8), (ZA(1890), 9.6)], 30, 0, AX))
    yb = ST_B(1862); zc = ZA(1862)
    P.part("bands", body(round_poly([(zc - 6.2, yb + 1), (zc - 5.4, yb - 6.6), (zc + 5.4, yb - 6.6), (zc + 6.2, yb + 1)], [0, 3.4, 3.4, 0], 4), -5.6, 5.6, .8)); P.part("screw", across([(5, circ(zc + .6, yb - 3.2, 3.2, 18)), (6.6, circ(zc + .6, yb - 3.2, 3.2, 18)), (7.2, circ(zc + .6, yb - 3.2, 2.6, 18))]), box(zc - 4, zc + 5, 6.7, 9, yb - 3.7, yb - 2.7))
    loop(P, zc, yb - 5.4, 8.6, 16.6)
    P.part("bands", body(capsule(ZA(1876), ZA(1984), YA(1940, 945), 1.9, 6), 13.0, ST_W(1940) - .5, .4))
    # upper band with the bayonet stud and the stacking swivel
    n0, n1 = NOSE
    sh = lambda X, yt, yb_, w, k=0.0, e=2.3: (ZA(X), oval(yt - k, yb_ + k, w - k, 48, e, 0, 2.3))
    bore = turn_z([(ZA(n0 - 20), 7.9), (ZA(2500), 7.9)], 30, 0, AX)
    ytw, ybw, ww = HG_T(2360) + .9, ST_B(2360) - .9, ST_W(2360) + .9
    if NEW:
        P.part("bands", along([sh(n0, ytw, ybw, ww, .8), sh(n0 + 1.4, ytw, ybw, ww), sh(n1 - 1, ytw, ybw, ww), sh(n1, ytw, ybw, ww, .8)]), bore)
        P.part("nose", along([sh(n1 - 4, AX + 11.6, AX - 22.0, 15.4), sh(2452, AX + 10.4, AX - 22.4, 14.6), sh(2459, AX + 10.4, AX - 22.4, 14.6, .5), sh(2461, AX + 10.4, AX - 22.4, 14.6, 1.8)]), bore)
    else:
        P.part("nose", along([sh(n0, ytw, ybw, ww, .8), sh(n0 + 1.4, ytw, ybw, ww), sh(n1, ytw - .6, ybw + .2, ww - .2), sh(2385, AX + 12.2, AX - 22.0, 16.2), sh(2397, AX + 9.4, AX - 21.4, 15.6), sh(2422, AX + 9.0, AX - 20.6, 15.2), sh(2470, AX + 9.0, AX - 20.0, 15.0), sh(2475, AX + 9.0, AX - 20.0, 15.0, .6), sh(2477, AX + 9.0, AX - 20.0, 15.0, 1.8)]), bore)
        P.part("nose", turn_z([(ZA(2421), 10.0), (ZA(2425), 11.4), (ZA(2466), 11.4), (ZA(2474), 10.2), (ZA(2476), 9.0)], 40, 0, AX), bore, across([(-20, q := pts([(2414, 870), (2414, 899, 3), (2446, 903, 6), (2452, 870)], 0, 3)), (20, q)]))
    zs, ys = A((2437, 941)); w = 14.8
    P.part("nose", across([(w - 5, circ(zs, ys, 5.2, 24)), (w + .6, circ(zs, ys, 5.0, 24)), (w + 1.2, circ(zs, ys, 4.4, 24))])); P.part("screw", across([(w, circ(zs, ys, 3.4, 20)), (w + 1.7, circ(zs, ys, 3.4, 20)), (w + 2.2, circ(zs, ys, 2.8, 20))]), body([(zs - 5, ys - .6 + 2), (zs + 5, ys - .6 - 2), (zs + 5, ys + .6 - 2), (zs - 5, ys + .6 + 2)], w + 1.5, w + 5, 0))
    yb = AX - 20.0
    for a, b_ in (((2425, 2470),) if not NEW else ((2360, 2384), (2412, 2456))):
        P.part("nose", body(round_poly([(ZA(a) + 2.6, yb + 3), (ZA(a) + 2.6, yb - 5.6), (ZA(b_) - 3, yb - 5.6), (ZA(b_) - 3, yb + 3)], .6, 2), -3.4, 3.4, .4)); P.part("nose", body(round_poly([(ZA(a), yb - 4.6), (ZA(b_), yb - 4.6), (ZA(b_), yb - 8.2), (ZA(a), yb - 8.2)], [.6, .6, 1.4, 1.4], 3), -5.8, 5.8, .8))
    if NEW:
        loop(P, ZA(2338), ybw - 4.6, 12.5, 9.6, r=1.4); P.part("bands", body(round_poly([(ZA(n0) + .6, ybw + 2), (ZA(n0) + 1.2, ybw - 6), (ZA(n1) - 1.2, ybw - 6), (ZA(n1) - .6, ybw + 2)], [0, 2.6, 2.6, 0], 3), -4.8, 4.8, .8)); P.part("screw", across([(4, circ(ZA(2362), ybw - 3, 2.6, 16)), (5.8, circ(ZA(2362), ybw - 3, 2.6, 16)), (6.3, circ(ZA(2362), ybw - 3, 2.0, 16))]))
    else:
        P.part("nose", body(round_poly([(ZA(2358), ybw + 3), (ZA(2360), ybw - 7.4), (ZA(2396), ybw - 6.4), (ZA(2399), ybw + 3)], [0, 4, 3, 0], 4), -4.6, 4.6, 1.0)); zc = ZA(2389); P.part("screw", across([(4, circ(zc, ybw - 2.4, 3.6, 18)), (5.6, circ(zc, ybw - 2.4, 3.6, 18)), (6.2, circ(zc, ybw - 2.4, 3.0, 18))]), box(zc - 5, zc + 5, 5.8, 9, ybw - 2.9, ybw - 1.9))
        loop(P, ZA(2384), ybw - 7.6, 13.2, 13.6, True)


def rear_sight(P):
    if A4: return
    if NEW: return peep(P)
    y0, yl = AX + 21.4, SIGHT - 2.7                                      # top of the base, top of the leaf
    P.part("sbase", turn_z([(ZA(1336), 16.8), (ZA(1337.4), 17.6), (ZA(1512), 17.6), (ZA(1518), 16.6), (ZA(1520), 14.0)], 56, 0, AX))
    P.part("rsight", body(round_poly([(ZA(1334), AX + 12), (ZA(1334), AX + 21.0), (ZA(1341), AX + 21.0), (ZA(1342), AX + 19.6), (ZA(1516), AX + 19.6), (ZA(1516), AX + 12)], [0, .5, .5, 0, .8, 0], 2), -9.2, 9.2, .5))
    # the base that turns for windage, the leaf lying on it, joint, slide with the battle notch
    P.part("rsight", body(round_poly([(ZA(1349), AX + 19), (ZA(1349), y0), (ZA(1486), y0), (ZA(1518), y0 + 1.6), (ZA(1518), AX + 19)], [0, .8, 0, .8, 0], 2), -7.8, 7.8, .5), across([(-3.6, q := [(ZA(1385), y0 - 1.6), (ZA(1482), y0 - 1.6), (ZA(1482), 90), (ZA(1385), 90)]), (3.6, q)]))
    zj, yj = ZA(1357), y0 + .9
    for s in (-1, 1): P.part("rsight", turn_x(sorted([(s * 6.0, 2.7), (s * 9.0, 2.7), (s * 9.4, 2.2)]), 20, zj, yj))
    P.part("rsight", turn_x([(-6.1, 2.5), (6.1, 2.5)], 18, zj, yj))
    a, b, c = ZA(1362), ZA(1522), yl
    P.part("rsight", body(round_poly([(a, c - 2.5), (b, c - 2.3), (b, c), (a, c)], .35, 2), -8.8, 8.8, .3), vertical([(0, q := round_poly([(-4.4, ZA(1378)), (4.4, ZA(1378)), (4.4, ZA(1396)), (-4.4, ZA(1396))], 1.5, 3)), (95, q)]), vertical([(0, q := round_poly([(-4.4, ZA(1434)), (4.4, ZA(1434)), (4.4, ZA(1508)), (-4.4, ZA(1508))], .8, 2)), (95, q)]))
    zs = (ZA(1409.5), ZA(1431))
    notch = along([(zs[0] - 4, q := [(-.14, SIGHT - 2.3), (.14, SIGHT - 2.3), (2.6, SIGHT + .8), (-2.6, SIGHT + .8)]), (zs[1] + 3, q)])
    P.part("rsight", body(round_poly([(zs[0], c - 4.4), (zs[1], c - 4.4), (zs[1], c + .5), (zs[0] + 4.2, c + .9), (zs[0] + 3.4, SIGHT - .1), (zs[0] + .4, SIGHT - .1)], [.4, .4, .6, 0, .3, .3], 2), -10.0, 10.0, .4), body([(zs[0] - 2, c - 2.7), (zs[1] + 2, c - 2.7), (zs[1] + 2, c + .02), (zs[0] - 2, c + .02)], -8.9, 8.9, 0), notch, *[body([(zs[0] - 2, c + .6), (zs[0] + 9, c + .6), (zs[0] + 9, 95), (zs[0] - 2, 95)], *side(s, 6.2, 12), 0) for s in (-1, 1)])
    zc = (zs[0] + zs[1]) / 2; kn = lambda r, d=.4, m=20: [((r - (d if j % 2 else 0)) * math.cos(math.pi * j / m), (r - (d if j % 2 else 0)) * math.sin(math.pi * j / m)) for j in range(2 * m)]
    P.part("rsight", across([(9.8, [(zc + u * .6, c - 1.6 + v * .6) for u, v in kn(4.4, 0)]), (11.4, [(zc + u * .6, c - 1.6 + v * .6) for u, v in kn(4.4, 0)]), (11.8, [(zc + u, c - 1.6 + v) for u, v in kn(4.4)]), (15.6, [(zc + u, c - 1.6 + v) for u, v in kn(4.4)]), (16.2, [(zc + u * .86, c - 1.6 + v * .86) for u, v in kn(4.4)])]))
    P.part("rsight", turn_x([(-13.2, 2.8), (-12.6, 3.4), (-9.8, 3.4)], 20, zc, c - 1.8), box(zc - 4, zc + 4, -14, -12.9, c - 2.3, c - 1.3))
    zc, yc = A((1505, 878.6)); q = kn(6.7, .45, 28)
    P.part("rsight", turn_x([(7, 3.8), (12.6, 3.8)], 20, zc, yc)); P.part("rsight", across([(12.2, [(zc + u * .93, yc + v * .93) for u, v in q]), (12.8, [(zc + u, yc + v) for u, v in q]), (17.6, [(zc + u, yc + v) for u, v in q]), (18.3, [(zc + u * .9, yc + v * .9) for u, v in q])]), turn_x([(17.4, 2.4), (19, 2.4)], 18, zc, yc))


PEEP = 2.7                                                               # the hole's radius (real 0.8: nothing could be seen through it in the game)


def peep(P):
    """The A3's rear sight on the bridge: a body with two walls, higher at the back, between them the slide with the peep; knob for windage at the right."""
    z0, z1 = ZA(988), ZA(1034); yb = AX + 17.2
    P.part("rsight", body(round_poly([(ZA(996), AX + 15), (ZA(996), yb + 2.6), (ZA(1022), yb + 2.6), (ZA(1022), AX + 15)], .3, 2), -7.4, 7.4, .4))
    wall = round_poly([(z0, yb + 2), (z1 - .6, yb + 2), (z1, yb + 5.4), (z1 - 1.4, yb + 9.0), (z0 + 4.4, SIGHT + 4.6), (z0 + .4, SIGHT + 4.6)], [.4, 1, 1, 1.2, 1.2, .8], 3)
    for s in (-1, 1): P.part("rsight", body(wall, *side(s, 7.6, 10.4), .5))
    P.part("rsight", body(round_poly([(z0 + 1.0, yb + 2.2), (z1 - 1, yb + 2.2), (z1 - 1, yb + 5.2), (z0 + 1.0, yb + 5.2)], .4, 2), -7.8, 7.8, .3))
    zp = z0 + 2.4                                                        # the slide's upright plate
    ring = lambda k: SH.inset(ccw(round_poly([(-5.6, yb + 4), (5.6, yb + 4), (5.6, SIGHT + 5.4), (-5.6, SIGHT + 5.4)], [0, 0, 5.4, 5.4], 9)), k)
    P.part("rsight", along([(zp, ring(.5)), (zp + .5, ring(0)), (zp + 2.6, ring(0)), (zp + 3.1, ring(.5))]), turn_z([(zp - 1, PEEP + .9), (zp + .7, PEEP), (zp + 4, PEEP)], 32, 0, SIGHT))
    P.part("rsight", body(round_poly([(zp + 2.6, yb + 5), (z1 - 1.6, yb + 5), (z1 - 1.6, yb + 7.4), (zp + 2.6, SIGHT - 5.2)], [0, .4, .6, 0], 2), -5.4, 5.4, .4))
    zc, yc = ZA(1009), yb + 6.8; kn = [((5.6 - (.45 if j % 2 else 0)) * math.cos(math.pi * j / 22), (5.6 - (.45 if j % 2 else 0)) * math.sin(math.pi * j / 22)) for j in range(44)]
    P.part("rsight", across([(11.0, [(zc + u * .9, yc + v * .9) for u, v in kn]), (11.6, [(zc + u, yc + v) for u, v in kn]), (15.4, [(zc + u, yc + v) for u, v in kn]), (16.0, [(zc + u * .88, yc + v * .88) for u, v in kn])])); P.part("rsight", turn_x([(9, 3), (11.4, 3)], 18, zc, yc))
    P.part("screw", turn_x([(-11.6, 2.4), (-11.2, 3.0), (-10, 3.0)], 20, zc - 1, yc), box(zc - 5, zc + 3, -12, -11.3, yc - .5, yc + .5))


def front_sight(P):
    if A4: return
    P.part("fsight", turn_z([(ZA(2547), 7.4), (ZA(2549), 8.3), (ZA(2614), 8.3), (ZA(2620), 7.5)], 40, 0, AX))
    s = body(pts([(2546, 908), (2546.6, 897, 2), (2556, 880.4, 5), (2563, 878, 1), (2596, 878, 1), (2602, 889, 1), (2607, 902, 2), (2608, 908)], 0, 4), -5.0, 5.0, .6)
    P.part("fsight", s, box(ZA(2540), ZA(2562), -.9, .9, AX + 14.6, 90)); y0 = YA(2580, 879)
    a, b = ZA(2566), ZA(2594)
    q = [(a, y0), (b, y0), (b - 1.0, y0 + 1.6), (a + 4.6, SIGHT - .6), (a + 3.2, SIGHT), (a + .9, SIGHT)] if not NEW else [(a, y0), (b, y0), (b - 2.4, y0 + 3.6), (a + 5.4, SIGHT), (a + .9, SIGHT)]
    P.part("fsight", body(round_poly(q, [0, 0, .5, .4, .2, .2][:len(q)], 2), -1.0, 1.0, .12)); P.part("screw", turn_x([(-5.5, 1.4), (5.5, 1.4)], 12, ZA(2590), y0 - 3.2))


# --------------------------------------------------------------------------- telescopes

FWD = 26.0 if UN else 20.0 if A4 else 0.0                         # this much further forward than on the photos: the eyepiece fills the player's view (the Unertl does slide in its mounts, by the recoil)
AZ = AX + (44.0 if UN else 39.0 if A4 else 0.0)


def telescope(P):
    t = lambda name, q, *cut, n=40, f=FWD: P.part(name, turn_z([(z + f, r) for z, r in q], n, 0, AZ), *cut)
    kn = lambda r, d, m, z, y=None: [((r - (d if j % 2 else 0)) * math.cos(math.pi * j / m), z + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / m)) for j in range(2 * m)]
    if A4:                                                               # Weaver M73B1 on Redfield's bridge
        Z = lambda x: ZA(_xb(x) + 18)                                    # the photo's middle part lies this much further back than the NRA's
        a, b = Z(692), Z(1277)
        t("scope", [(a, 9.6), (a + .8, 10.7), (a + 11, 10.9), (a + 12, 10.2), (Z(748), 9.8), (Z(757), 10.6), (Z(760), 11.4), (Z(766), 11.4), (Z(767), 9.6), (b - 1, 9.6), (b, 9.0)], turn_z([(a - 2 + FWD, 8.8), (a + 5 + FWD, 8.2)], 30, 0, AZ), turn_z([(b - 9 + FWD, 8.3), (b + 2 + FWD, 8.7)], 30, 0, AZ))
        t("lens", [(a + 4, 8.6), (a + 5, 8.6)], n=28); t("lens", [(b - 8.4, 8.6), (b - 7.4, 8.6)], n=28)
        # turret: a saddle with the two adjusting screws, on top and at the right
        z0, z1 = Z(772) + FWD, Z(857) + FWD
        P.part("scope", along([(z, circ(0, AZ, r, 40)) for z, r in ((z0, 10.4), (z0 + .8, 11.0), (z1 - .8, 11.0), (z1, 10.4))])); zc = Z(802) + FWD
        for n_ in (0, 1):
            f = (lambda q: vertical([(AZ + h, p) for h, p in q])) if n_ == 0 else (lambda q: across([(h, [(b_, a_ + AZ) for a_, b_ in p]) for h, p in q]))
            P.part("scope", f([(8, circ(0, zc, 7.6, 30)), (12.4, circ(0, zc, 7.6, 30)), (12.9, circ(0, zc, 7.0, 30))])); P.part("scope", f([(12.4, kn(5.6, .4, 20, zc)), (16.4, kn(5.6, .4, 20, zc)), (17, kn(5.0, .3, 20, zc))]))
        for z in (z0 + 4, z1 - 4):
            for s in (-1, 1): P.part("screw", turn_z([(z - 1.6, 1.5), (z + 1.6, 1.5)], 10, s * 7.4, AZ + 7.6))
        # rings and the bridge over the action
        r0, r1 = (Z(1086), Z(1122)), (Z(878), Z(898))
        for z0, z1 in (r0, r1):
            P.part("mount", turn_z([(z0, 11.4), (z0 + .6, 12.0), (z1 - .6, 12.0), (z1, 11.4)], 36, 0, AZ), turn_z([(z0 - 2, 9.5), (z1 + 2, 9.5)], 32, 0, AZ))
            for s in (-1, 1): P.part("mount", body(round_poly([(z0 + .4, AZ + 5.6), (z1 - .4, AZ + 5.6), (z1 - .4, AZ + 12), (z0 + .4, AZ + 12)], 1, 2), *side(s, 2.0, 8.8), .5), turn_z([(z0 - 2, 9.6), (z1 + 2, 9.6)], 32, 0, AZ))
            for z in ((z0 + 4.4, z1 - 4.4) if z1 - z0 > 12 else ((z0 + z1) / 2,)): P.part("screw", vertical([(AZ + 11, circ(6, z, 2.0, 14)), (AZ + 12.7, circ(6, z, 2.0, 14)), (AZ + 13.1, circ(6, z, 1.5, 14))]))
        yb = AX + 25.6
        P.part("mount", body(round_poly([(r0[0] + .6, AX + 12), (r0[0] + .6, AZ - 8.4), (r0[1] - .6, AZ - 8.4), (r0[1] + 1, AX + 12)], [0, .8, .8, 0], 2), -10.6, 10.6, 1.4), turn_z([(-120, 16.7), (200, 16.7)], 56, 0, AX), turn_z([(-120, 9.8), (200, 9.8)], 32, 0, AZ))
        P.part("mount", body(round_poly([(r1[1] - 1, AX + 19.4), (r1[1] - 1, yb + .6), (r0[0] + 4, yb + .6), (r0[0] + 4, AX + 16)], [0, .8, 0, 0], 2), -6.2, 6.2, 1.0), across([(-12, q := round_poly([(Z(906), AX + 8), (Z(906), AX + 18.6), (Z(1052), AX + 18.6), (Z(1060), AX + 8)], [0, 0, 5, 0], 4)), (12, q)]))
        P.part("mount", body(round_poly([(ZA(988), AX + 12), (ZA(988), yb), (r1[1] + 2, yb), (r1[1] + 2, AX + 12)], [0, 1.6, .8, 0], 3), -10.0, 10.0, .7), turn_z([(-120, 16.5), (200, 16.5)], 56, 0, AX), box(-90, 60, -6.2, 6.8, AX, AX + 14.6))
        zc = sum(r1) / 2; P.part("mount", body(round_poly([(zc - 4, yb - 1), (zc - 4, AZ - 8.6), (zc + 4, AZ - 8.6), (zc + 4, yb - 1)], .5, 2), -8, 8, .6), turn_z([(-120, 9.8), (200, 9.8)], 32, 0, AZ))
        for s in (-1, 1): P.part("screw", across(sorted([(s * 9.4, circ(zc, yb - .4, 5.4, 26)), (s * 12.2, circ(zc, yb - .4, 5.4, 26)), (s * 12.8, circ(zc, yb - .4, 4.7, 26))])), box(zc - 7, zc + 7, *side(s, 12.1, 15), yb - 1, yb + .2))
    if UN:                                                               # Unertl: eight-power, 24 inches long, on two blocks 7.2 inches apart
        Z = lambda x: MUZ - (1003 - x) * 1.114
        a, b = Z(283), Z(826); m1, m0 = (Z(633.4) - 7, Z(633.4) + 7), (Z(467) - 6, Z(467) + 6)
        t("scope", [(a, 8.8), (a + 1, 10.0), (Z(326), 10.0), (Z(327), 9.5), (Z(341), 9.5), (Z(342), 10.8), (Z(351), 10.8), (Z(352), 9.9), (Z(356), 9.9), (Z(357), 10.8), (Z(366), 10.8), (Z(367), 9.5), (Z(664), 9.5), (Z(665), 10.4), (Z(670), 10.4), (Z(672), 10.0), (Z(712), 17.0), (Z(752), 17.4), (Z(753), 18.6), (Z(771), 18.6), (Z(772), 17.8), (b - 1, 17.8), (b, 17.0)], turn_z([(a - 2 + FWD, 8.0), (a + 5 + FWD, 7.4)], 30, 0, AZ), turn_z([(b - 30 + FWD, 16.2), (b + 2 + FWD, 16.4)], 36, 0, AZ))
        t("lens", [(a + 4, 7.8), (a + 5, 7.8)], n=28); t("lens", [(b - 29, 16.4), (b - 28, 16.4)], n=36)
        P.part("scope", body(round_poly([(Z(470) + FWD, AZ - 12.0), (Z(628) + FWD, AZ - 12.0), (Z(628) + FWD, AZ - 8), (Z(470) + FWD, AZ - 8)], .5, 2), -1.8, 1.8, .4))                                            # the rib that keeps it from turning
        for z0, z1 in (m0, m1):
            rear = z0 == m0[0]; zc = (z0 + z1) / 2; w = 13.4
            P.part("mount", along([(z, round_poly([(-w + k, AZ - 14.6 + k), (w - k, AZ - 14.6 + k), (w - k, AZ + 12.6 - k), (-w + k, AZ + 12.6 - k)], 4.4, 5)) for z, k in ((z0, .7), (z0 + .7, 0), (z1 - .7, 0), (z1, .7))]), turn_z([(z0 - 2, 9.6 if rear else 10.6), (z1 + 2, 9.6 if rear else 10.6)], 32, 0, AZ), box(z0 - 2, z1 + 2, -2.3, 2.3, AZ - 12.6, AZ))
            yb = AX + (16.4 if rear else 9.6)
            P.part("mount", body(round_poly([(zc - 11, yb + 6.6), (zc + 11, yb + 6.6), (zc + 11, AZ - 13.6), (zc - 11, AZ - 13.6)], 1, 2), -13.0, 13.0, .8)); P.part("mount", body(round_poly([(zc - 9.5, yb - 4), (zc + 9.5, yb - 4), (zc + 9.5, yb + 7.4), (zc - 9.5, yb + 7.4)], .6, 2), -8.6, 8.6, .7), turn_z([(-100, 16.4 if rear else 9.4), (400, 16.4 if rear else 9.4)], 50, 0, AX))
            P.part("screw", across([(12.6, kn_(zc, yb + 9.8, 6.0, .4, 20)), (17.6, kn_(zc, yb + 9.8, 6.0, .4, 20)), (18.4, kn_(zc, yb + 9.8, 5.2, .3, 20))]))
            if rear:                                                     # the two micrometer screws for the elevation and windage
                for n_ in (0, 1):
                    f = (lambda q: vertical([(AZ + h, p) for h, p in q])) if n_ == 0 else (lambda q: across([(h, [(b_, a_ + AZ) for a_, b_ in p]) for h, p in q]))
                    P.part("mount", f([(11, circ(0, zc, 5.2, 24)), (17.4, circ(0, zc, 5.2, 24)), (17.8, circ(0, zc, 4.8, 24))])); P.part("mount", f([(17.4, kn(7.2, .45, 24, zc)), (28.4, kn(7.2, .45, 24, zc)), (29.2, kn(6.4, .3, 24, zc))]))
            else:
                for s in (-1, 1): P.part("mount", vertical([(AZ + 11, circ(s * 7, zc, 2.6, 16)), (AZ + 17.4, circ(s * 7, zc, 2.6, 16)), (AZ + 18, circ(s * 7, zc, 2.0, 16))]))


def kn_(z, y, r, d, m):
    return [(z + (r - (d if j % 2 else 0)) * math.cos(math.pi * j / m), y + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / m)) for j in range(2 * m)]


def script():
    P = Script()
    stock(P); receiver(P); guard(P); bolt(P); sleeve(P); rounds(P); front(P); rear_sight(P); front_sight(P)
    if SCOPED: telescope(P)
    return P.text()


def build(level):
    import sculta as SC
    import under_plate
    parts = [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("sp_%s%s.glb" % (VAR, "" if level < 0 else "_lod%d" % level))))]
    return under_plate.cleared(parts)


# --------------------------------------------------------------------------- the carried model: closed simple solids

def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (16, 10, 6, 4)[k]; b_ = .5 if k == 0 and not SCOPED else 0; m = (13, 9, 6, 4)[k]
    S = ([R0 + 1, R0 + 8, R0 + 30, 270, 420, 560, 600, 640, 680, 730, 780, 840, 900, 950, 1240, 1290, 1600, BAND[0] + 10], [R0 + 3, 170, 420, 600, 660, 750, 850, 950, 1290, BAND[0] + 10], [R0 + 6, 420, 610, 690, 950, 1300, BAND[0] + 10], [R0 + 8, 600, 700, 950, 2400])[k]
    if A1: S = ([R0 + 1, R0 + 8, R0 + 30, 270, 420, 560, 632, 656, 685, 704, 722, 737, 746, 760, 784, 830, 900, 950, 1240, 1290, 1600, BAND[0] + 10], [R0 + 3, 160, 420, 632, 662, 704, 726, 743, 765, 820, 950, 1290, BAND[0] + 10], [R0 + 6, 420, 634, 704, 728, 752, 820, 950, 1300, BAND[0] + 10], [R0 + 8, 634, 722, 762, 950, 2400])[k]
    s = lambda X: (ZA(X), oval(ST_T(X), ST_B(X), ST_W(X), n, 2.4 + 2.2 * min(max((X - 830) / 120, 0), 1), 0, 2.4))
    P.part("wood_stock", along([s(X) for X in S]))
    if k < 3: P.part("wood_stock", along([s(BAND[1] - 8), s(NOSE[0] + 3)]))
    h = lambda X: (ZA(X), over(HG_T(X), W1 - 2, ST_W(X) - .2, (10, 6, 4, 2)[k]))
    P.part("wood_hguard", along([h(X) for X in ((XH - (0 if NEW else 4), XH + 12, 1700, BAND[0] + 6) if k == 0 else (XH, BAND[0] + 6))]))
    if k == 0 and not NEW: P.part("wood_hguard", along([(ZA(X), over(YA(X, 881), W1 - 2, ST_W(X) - .2, 10)) for X in (1522, XH)]))
    if k < 3: P.part("wood_hguard", along([h(BAND[1] - 8), h(NOSE[0] + 3)]))
    # steel
    r = lambda X, k_: (ZA(X), whole(BAND[0] + 14 + (X - BAND[0] - 14) * .4, k_, (12, 6, 4, 3)[k]))
    if k < 2: P.part("bands", along([r(BAND[0], 1.3), r(BAND[1], 1.3)]))
    ytw, ybw, ww = HG_T(2360) + .9, ST_B(2360) - .9, ST_W(2360) + .9; sh = lambda X, a, b, w: (ZA(X), oval(a, b, w, m, 2.3))
    if k < 2: P.part("nose", along([sh(NOSE[0], ytw, ybw, ww), sh(NOSE[1], ytw, ybw, ww)] + ([sh(2397, AX + 9.4, AX - 21.4, 15.6)] if not NEW else []))); P.part("nose", along([sh(2380, AX + 10.4, AX - 21.6, 15.4), sh(2462 if NEW else 2477, AX + 9.6, AX - 20.6, 14.8)]))
    else: P.part("nose", along([sh(NOSE[0], ytw, ybw, ww), sh(2470, AX + 9.6, AX - 20.6, 14.8)]))
    P.part("barrel", turn_z([(ZA(1310), 15.8), (ZA(1336), 16.2), (ZA(1500), 14 if NEW else 17.4), (ZA(1524), 12.6), (ZA(1700), 8.6), (ZA(2480), 7.6), (MUZ, 7.4)] if k < 2 else [(ZA(1310), 15), (ZA(1520), 15), (MUZ, 7.6)], m, 0, AX), *([turn_z([(MUZ - 12, 3.95), (MUZ + 1, 3.95)], 10, 0, AX)] if k == 0 else []))
    P.part("receiver", turn_z([(ZR0, 16.5), (ZR1, 16.5)], (24, 12, 7, 5)[k], 0, AX))
    low = lambda z, yt: (z, [(x, AX + (y - AX) * yt / 16.4 if y > AX else y) for x, y in arch(16.4, AX + 16.4, AX - 9, (14, 8, 5, 4)[k])])
    P.part("receiver", along([low(ZB0 - 1, 17.4), low(ZB1, 17.4)]))
    if k < 2:
        P.part("bolt", turn_z([(ZA(953), 8.9), (ZR0 + 2, 8.9)], (16, 8)[k], 0, AX)); P.part("receiver", body([(ZB1 - 2, AX - 9), (ZR0 + 1, AX - 9), (ZR0 + 1, AX + 9.6), (ZB1 - 2, AX + 9.6)], -16.2, -7, 0)); P.part("receiver", box(ZB1 - 1, ZR0 + 1, 9, 16.2, AX - 9, AX - 2.6)); P.part("extractor", box(ZA(1062), ZR0 + 1, 8, 11.6, AX - 4, AX + 4))
        P.part("sleeve", body(pts([(893, 903), (930, 903), (930, 888), (968, 888), (968, 940), (893, 940)]), -8, 8, b_)); P.part("cocking", turn_z([(ZA(857), 8.4), (ZA(870), 8.4), (ZA(884), 4.8), (ZA(895), 4.8)], (14, 8)[k], 0, AX))
        P.part("safety", box(ZA(897), ZA(926), -20.5, 2, AX + 11.4, AX + 15.4))
        P.part("cutoff", across([(-20, [(ZA(956), AX - 6), (ZA(1082), AX - 6), (ZA(1082), AX + 5), (ZA(956), AX + 5)]), (-12, [(ZA(956), AX - 6), (ZA(1082), AX - 6), (ZA(1082), AX + 5), (ZA(956), AX + 5)])]))
        if k == 0: P.part("cutoff", box(ZA(977), ZA(1012), -19.6, -16, AX + 2, AX + 17)); P.part("receiver", box(ZA(1258), ZA(1313), 11, 19.8, AX - 6, AX + 7))
    else: P.part("cocking", turn_z([(ZA(857), 8), (ZA(990), 10)], m, 0, AX + 2))
    if k < 3:
        c = (12, 7, 4)[k]; X = lambda a: ZA(a)
        P.part("handle", across([(5, circ(X(969), AX + 3.4, 6.8, c)), (17, circ(X(968), AX + 2, 6.2, c)), (26, circ(X(962), AX - 3.8, 5.0, c, .5, 6.6)), (42, circ(X(932), AX - 21, 4.4, c, .5, 5.6))] if k == 0 else [(5, circ(X(969), AX + 3.4, 6.4, c)), (22, circ(X(965), AX - 1, 5.6, c)), (42, circ(X(932), AX - 21, 4.4, c, .5, 6))]))
        kx, ky, kz = KNOB; P.part("handle", across([(kx + 10.2 * math.sin(t), circ(kz, ky, max(10.2 * math.cos(t), 2), (16, 8, 5)[k])) for t in np.radians(np.linspace(-78, 78, (9, 5, 3)[k]))]))
        g = [(862, 1050), (869, 1076), (884, 1100), (904, 1108), (950, 1106), (980, 1086), (989, 1060), (994, 1042)]; i = [(886, 1050), (883, 1072), (893, 1092), (908, 1100), (946, 1099), (970, 1082), (978, 1062), (974, 1042)]
        if NEW: g = [(860, 1050), (866, 1080), (878, 1106), (900, 1115), (952, 1115), (976, 1102), (983, 1066), (986, 1042)]; i = [(870, 1050), (874, 1078), (884, 1100), (903, 1108), (949, 1108), (969, 1097), (975, 1064), (976, 1042)]
        if k == 2: g, i = [g[0], g[2], g[4], g[7]], [i[0], i[2], i[4], i[7]]
        P.part("guard", body(pts(g), -6.0, 6.0, 0), across([(-9, q := [(z, y + (9 if j in (0, len(i) - 1) else 0)) for j, (z, y) in enumerate(pts(i))]), (9, q)]))
        if NEW and not A4: P.part("rsight", body(round_poly([(ZA(988), AX + 16), (ZA(1034), AX + 16), (ZA(1032), AX + 26), (ZA(1000), SIGHT + 4), (ZA(988), SIGHT + 4)], 0, 1), -10.2, 10.2, b_), *([across([(-7, q := [(ZA(1000), AX + 25), (ZA(1040), AX + 21), (ZA(1040), 95), (ZA(1000), 95)]), (7, q)]), turn_z([(ZA(980), 2.7), (ZA(1010), 2.7)], 8, 0, SIGHT)] if k == 0 else []))
        if not NEW: P.part("rsight", body(pts([(1334, 890), (1334, 876), (1360, 868), (1406, 866), (1410, 862.6), (1430, 862.6), (1434, 866), (1520, 868), (1520, 890)]) if k < 2 else pts([(1334, 890), (1334, 876), (1360, 866), (1520, 868), (1520, 890)]), -9.0, 9.0, b_))
        if not A4: P.part("fsight", body(pts([(2546, 910), (2556, 880), (2567, 878), (2568, 862), (2578, 862), (2598, 878), (2607, 910)]) if k < 2 else pts([(2546, 910), (2567, 862), (2607, 910)]), -3.2, 3.2, b_))
        P.part("nose", body(pts([(2425, 964), (2470, 964), (2470, 987), (2425, 987)]), -5.6, 5.6, b_))
    if k < 2:
        P.part("trigger", body(pts([(902, 1040), (924, 1040), (912, 1064), (914, 1088), (921, 1101), (917, 1104), (903, 1086), (900, 1062)] if k == 0 else [(902, 1040), (924, 1040), (912, 1072), (920, 1103), (901, 1076)]), -3.4, 3.4, 0)); P.part("guard", body(pts([(1000, 1034), (1000, 1047), (1238, 1033.6), (1322, 1028), (1322, 1020)]), -10.6, 10.6, 0))
    if k == 0:
        P.part("fsight", turn_z([(ZA(2548), 8.2), (ZA(2618), 8.2)], 16, 0, AX)) if not A4 else None
        P.part("bplate", along([(ZA(X), oval(ST_T(X) + .4, ST_B(X) - .4, ST_W(X) + .4, 20, 2.4, .08)) for X in (R0, R0 + 4, R0 + 14)]))
        yb = ST_B(1862); P.part("bands", body([(ZA(1849), yb + 2), (ZA(1850), yb - 6.4), (ZA(1874), yb - 6.4), (ZA(1875), yb + 2)], -5.4, 5.4, .8)); X = 335 if not (A4 or A1) else 311 if A1 else _xb(215); P.part("swivel", body([(ZA(X) - 15, ST_B(X) - 3), (ZA(X) + 15, ST_B(X) - 1), (ZA(X) + 13, ST_B(X) - 18), (ZA(X) - 13, ST_B(X) - 18)], -1.8, 1.8, 0), across([(-4, q := [(ZA(X) - 11, ST_B(X) - 6), (ZA(X) + 11, ST_B(X) - 6), (ZA(X) + 9.6, ST_B(X) - 14.4), (ZA(X) - 9.6, ST_B(X) - 14.4)]), (4, q)]))
        P.part("swivel", body([(ZA(1862) - 10, yb - 7), (ZA(1862) + 10, yb - 7), (ZA(1862) + 9, yb - 23), (ZA(1862) - 9, yb - 23)], -1.8, 1.8, 0), across([(-4, q := [(ZA(1862) - 6.4, yb - 10.4), (ZA(1862) + 6.4, yb - 10.4), (ZA(1862) + 6, yb - 19.4), (ZA(1862) - 6, yb - 19.4)]), (4, q)]))
    if A4:
        Z = lambda x: ZA(_xb(x) + 18); a, b = Z(692), Z(1277)
        P.part("scope", turn_z([(z + FWD, r_) for z, r_ in ([(a, 10.6), (a + 12, 10.6), (Z(757), 10.2), (Z(772), 10.8), (Z(857), 10.8), (Z(858), 9.6), (b, 9.6)] if k < 2 else [(a, 10.6), (b, 9.8)])], (18, 10, 6, 4)[k], 0, AZ))
        P.part("mount", body([(Z(1086), AX + 12), (Z(1086), AZ - 4), (Z(1122), AZ - 4), (Z(1122), AX + 12)], -10, 10, b_)); P.part("mount", body([(ZA(988), AX + 12), (ZA(988), AX + 25), (Z(1090), AX + 26), (Z(1090), AX + 18.6), (Z(906), AX + 18.6), (Z(906), AX + 12)], -7.6, 7.6, b_))
        if k < 2:
            for u, v in ((1086, 1122), (878, 898)): P.part("mount", turn_z([(Z(u), 12), (Z(v), 12)], (16, 9)[k], 0, AZ))
            P.part("mount", box(Z(880), Z(896), -8, 8, AX + 23, AZ - 6)); zc = Z(802) + FWD; P.part("scope", vertical([(AZ + 6, circ(0, zc, 6, (12, 7)[k])), (AZ + 16.6, circ(0, zc, 5.6, (12, 7)[k]))])); P.part("scope", across([(6, circ(zc, AZ, 6, (12, 7)[k])), (16.6, circ(zc, AZ, 5.6, (12, 7)[k]))]))
    if UN:
        Z = lambda x: MUZ - (1003 - x) * 1.114; a, b = Z(283), Z(826)
        P.part("scope", turn_z([(z + FWD, r_) for z, r_ in ([(a, 9.8), (Z(341), 9.8), (Z(342), 10.8), (Z(366), 10.8), (Z(367), 9.5), (Z(672), 9.7), (Z(712), 17), (Z(771), 18.2), (b, 17.8)] if k == 0 else [(a, 10.2), (Z(672), 9.6), (Z(712), 17.2), (b, 17.8)])], (18, 10, 6, 4)[k], 0, AZ))
        for x, y0, w in ((467, 15, 6), (633.4, 8, 7)):
            zc = Z(x); P.part("mount", box(zc - w, zc + w, -13.2, 13.2, AZ - 14.4, AZ + 12.4)); P.part("mount", box(zc - 10, zc + 10, -11, 11, AX + y0, AZ - 13))
            if x < 500 and k < 2: P.part("mount", vertical([(AZ + 12, circ(0, zc, 6.8, (12, 7)[k])), (AZ + 29, circ(0, zc, 6.8, (12, 7)[k]))])); P.part("mount", across([(12, circ(zc, AZ, 6.8, (12, 7)[k])), (29, circ(zc, AZ, 6.8, (12, 7)[k]))]))
    if SCOPED and k == 0:
        r_ = (10, 8.8) if A4 else (9.2, 16.4)
        P.part("lens", turn_z([(a - .5 + FWD, r_[0] * .8), (a + 2 + FWD, r_[0] * .8)], 14, 0, AZ)); P.part("lens", turn_z([(b - 2 + FWD, r_[1]), (b + .5 + FWD, r_[1])], 14, 0, AZ))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """M1903: browned blue, worn at the edges, bolt polished by use. A3, A4: parkerized grey with a touch of green, blued bolt and telescope. Reddish walnut that has been carried for years."""
    import surf as SF
    import surface_maps
    import woods as WD
    import sculta as SC
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T
    X_, Y_, Z_ = x * 1e3, y * 1e3, z * 1e3
    wood, dark, lens, case, bul = is_("wood_stock", "wood_hguard"), is_("inner"), is_("lens"), is_("case"), is_("bullet")
    fpv = "sleeve" in names and "case" in names
    A_ = AO.copy()
    for q, v in ((case | bul | is_("follower"), .82), (is_("bolt", "extractor", "handle", "sleeve", "cocking", "safety", "cutoff"), .72), (is_("trigger", "swivel"), .6)): A_[q] = np.maximum(A_[q], v)
    c = np.zeros(p.shape)
    base = np.array((46., 47.5, 44.) if NEW else (46., 45.5, 46.))
    c[:] = base
    for q, k in dict(receiver=1.0, barrel=.92, sbase=.9 if not NEW else .72, bands=.98, nose=.94, rsight=.78 if NEW else .84, fsight=.86, guard=1.04, cutoff=1.12, safety=1.10, swivel=1.0, screw=1.12, disc=.95, bplate=.98).items(): c[is_(q)] = base * k
    for q, v in ((("bolt",), (72, 73, 76) if not NEW else (60, 61, 64)), (("extractor",), (56, 57, 60)), (("handle",), (62, 61, 60) if not NEW else (56, 57, 57)), (("sleeve",), (50, 50, 52)), (("cocking",), (56, 54, 51)), (("trigger",), (62, 61, 60)), (("follower",), (104, 104, 102)),
                 (("scope",), (31, 32, 35)), (("mount",), (38, 39, 42) if UN else (43, 44.5, 42))): c[is_(*q)] = v
    c *= 1.1
    G_ = SC.load(str(_HERE / "work" / ("sp_" + VAR + ".glb")))
    part = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in G_ if f(q)]
    d = SF.edges(str(_HERE), part(lambda q: not q.startswith("wood") and q != "inner"), p, deg=26, reach=.0014)
    d[wood] = SF.edges(str(_HERE), part(lambda q: q.startswith("wood")), p[wood], deg=30, reach=.0014)
    k = wood & (Z_ > ZA(860)) & (Z_ < ZA(1560)) & (Y_ > AX - 26)
    d[k] = np.maximum(d[k], .00055)                                                          # no pale line round the inlet for the action
    k = is_("barrel") & (np.abs(n[:, 2]) < .25) & (np.hypot(X_, Y_ - AX) > 6)
    d[k] = np.maximum(d[k], .0011)                                                           # the flat faces of a round barrel have no edges to wear
    steel = ~(wood | dark | lens | case | bul)
    c0 = c.copy()
    c = SF.metal(c, p, n, A_, d, noise, steel, 1.05, keep=show.kept); show.steel(steel, c0, .54 if NEW else .42, A_)
    for q, sheen, nicks, wear in ((is_("rsight", "fsight"), .8, .25, .55), (is_("receiver", "sbase") & (n[:, 1] > .2), .95, .35, .75)):      # close to the eye: calm
        if q.any(): c = np.where(q[:, None], SF.metal(c0, p, n, A_, d, noise, q, sheen, nicks=nicks, wear=wear, halo=wear, keep=show.kept), c); show.steel(q, c0, .54 if NEW else .44, A_)
    if SCOPED:
        k = is_("scope")
        m_ = SF.metal(c0, p, n, A_, d, noise, k, .9, nicks=.1, wear=.4, halo=.4, keep=show.kept); show.steel(k, c0, .38, A_)
        c = np.where(k[:, None], m_ - .92 * np.maximum(0, m_ - np.maximum(m_.mean(1, keepdims=True).clip(0, 62), 0)) * (d > .0006)[:, None], c)      # the telescope is cared for
    k = is_("fsight") & (Y_ > (SIGHT - 4.2 if not NEW else YA(2580, 879) - .1)) & (np.abs(X_) < 1.2)
    c[k] = np.array([15., 15, 17]); show.dull(k, .4)                                                           # the post nearly black: a grey one is lost before grey walls
    r = np.hypot(X_, Y_ - AX)
    show.hole(c, is_("barrel") & (r < 4.0) & (Z_ > MUZ - 45), (11, 11, 12))
    show.hole(c, is_("bolt") & (r < 1.2) & (Z_ > FACE - 7), (14, 14, 15))
    if wood.any():
        P_, Q, a, e = p[wood], n[wood], A_[wood], d[wood]
        zz, yy = Z_[wood], Y_[wood]
        B_ = P_ + np.stack([noise(P_, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        hg = is_("wood_hguard")[wood]
        W = np.where(hg[:, None], SF.walnut(B_, Q, a, e, noise, (0, .0, 1), (.030, .02), 31, .85), SF.walnut(B_, Q, a, e, noise, (0, .05, 1), (.018, .05), 23, .9))
        W *= {"m1903": (1.06, .90, .80), "unertl": (1.0, .87, .79), "a3": (1.0, .80, .70), "a4": (.94, .84, .77), "a1": (1.02, .86, .74), "a1un": (.98, .84, .73)}[VAR]
        W[hg] *= (.95, .92, .90)
        g = lambda a_, b_, s: np.exp(-((zz - (a_ + b_) / 2) / ((b_ - a_) / 2)) ** 2) * s
        W = WD.worn(W, "springfield", not fpv, GAIN[not fpv], P_, Q, a, e, noise, 40 if not NEW else 57, steel=p[steel][::7], hands=np.maximum(g(ZA(690), ZA(860), 1.), g(ZA(1340), ZA(1640), .7)), used=.8, keep=show.kept)
        if fpv:
            Wm = zz < ZA(320)
            W[Wm] *= .98
        else:                                                                                # butt plate on the levels that have none
            s_ = (zz < ZA(R0 + 5)) & (Q[:, 2] < -.5)
            W[s_] = base * 1.0 * (.4 + .6 * a[s_])[:, None]
        c[wood] = np.clip(W, 0, 235); show.wood(wood, A_)
        if not fpv: k = wood.copy(); k[wood] = s_; show.tell(k, .30 * A_[k] ** .8, .50)
        if fpv:                                                                              # inspector's cartouche on the left of the wrist, circled P under it
            for (X, Y), rad, sq in (((905, 990), 5.2, True), ((800, 1035), 4.0, False)):
                zc, yc = A((X, Y)); u, v = (Z_ - zc) / rad, (Y_ - yc) / rad; q = wood & (n[:, 0] < -.5)
                rr = np.maximum(np.abs(u), np.abs(v) * 1.5) if sq else np.hypot(u, v); i = q & (np.abs(rr - 1) < .07); c[i] *= .6; show.deeper(i, .25)
                i = q & (np.abs(u) < .85) & (np.abs(v) < .55)
                if i.any(): t = SF.stamp("S.A." if not NEW else "RA", (.85 - u[i]) / 1.7, (.55 - v[i]) / 1.1, 1.55) if sq else SF.stamp("P", (.5 - u[i]).clip(0, 1), (.55 - v[i]) / 1.1, .9); c[i] *= (1 - (.42 if sq else .45) * t)[:, None]; show.deeper(i, .25 * t)
    if case.any():
        c[case] = np.array([176., 138, 74]) * ((.88 + .12 * noise(p[case], 260, 3)) * (.45 + .55 * A_[case]))[:, None] + (SF._studio_spec(n[case], np.full(case.sum(), .4)) * 26)[:, None]; show.brass(case, np.broadcast_to([176., 138, 74], (case.sum(), 3)), p, A_, noise)
    if bul.any():
        c[bul] = np.array([150., 104, 70]) * ((.88 + .12 * noise(p[bul], 260, 3)) * (.45 + .55 * A_[bul]))[:, None] + (SF._studio_spec(n[bul], np.full(bul.sum(), .4)) * 26)[:, None]; show.brass(bul, np.broadcast_to([150., 104, 70], (bul.sum(), 3)), p, A_, noise)
    if lens.any():
        q = p[lens]; r = np.hypot(q[:, 0], q[:, 1] - AZ * 1e-3) / .016; g = np.clip(1 - np.hypot((q[:, 0] + .004) / .006, (q[:, 1] - AZ * 1e-3 - .004) / .005), 0, 1)
        c[lens] = np.array([16., 22, 34]) * (1.25 - .7 * r)[:, None] + np.array([72., 88, 112]) * (g ** 1.4)[:, None]; show.tell(lens, .45, .16)

    def mark(sel, text, u, v, asp, k_=.55, col=None):
        """Struck letters: dark with a pale rim caught by the light; col: filled with paint."""
        s = sel & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if s.any():
            t = SF.stamp(text, u[s], v[s], asp) * k_
            c[s] = c[s] * (1 - t[:, None]) + np.array((20., 20, 21) if col is None else col, float) * t[:, None]
            show.deeper(s, .2 * t)
    if fpv:
        # the ring is read from the right: lines run to the muzzle, letters' tops to the left
        arc = np.arctan2(X_, Y_ - AX) * 16.6; ring = is_("receiver") & (Z_ > ZR0) & (Z_ < ZR1) & (n[:, 1] > .3); zc = ZA(1279)
        line = lambda t, s, w, h, k_=.62: mark(ring, t, (Z_ - zc) / w + .5, (arc - s) / h + .5, w / h, k_)
        if not NEW: line("U.S.", -9.4, 7.6, 2.7); line("SPRINGFIELD", -5.6, 24, 2.7); line("ARMORY", -1.6, 16, 2.7); line("MODEL 1903.", 2.8, 24, 2.7); line({"unertl": "1347218", "a1": "1503214", "a1un": "1528907"}.get(VAR, "1325806"), 9.0, 26, 4.4)
        elif not A4: line("U.S.", -8.4, 7.6, 2.6); line("REMINGTON", -5.2, 20, 2.6); line("MODEL 03-A3", -1.8, 20, 2.4); line("3921457", 4.4, 23, 4.0)
        pl = is_("cutoff") & (n[:, 0] < -.6) & (Y_ > AX + 5); mark(pl, "ON", (ZA(1009) - Z_) / 13., (AX + 15.4 - Y_) / 8.0, 1.6, .7)
        pl = is_("safety") & (n[:, 1] > .7) & (X_ < -6); mark(pl, "READY", (X_ + 20.4) / 13., (ZA(922) - Z_) / 3.6, 3.6, .7, (150, 150, 146))
        if not NEW:                                                                          # scale on the leaf: hundreds of yards
            leaf = is_("rsight") & (n[:, 1] > .8) & (np.abs(X_) > 4.6) & (np.abs(X_) < 8.8) & (Y_ > SIGHT - 3.4)
            for i in range(17):
                z0 = ZA(1440) + i * 2.1; s_ = -1 if i % 2 else 1; t = leaf & (np.abs(Z_ - z0) < .16) & (np.abs(X_) > (5.4 if i % 4 else 4.7)); c[t] = c[t] * .5 + np.array([140., 141, 142]) * .5; show.deeper(t, .08)
                if i % 4 == 0: mark(leaf & (X_ * s_ > 0), str(10 + i), (X_ - s_ * 6.7 + 1.7) / 3.4, (z0 + 1.0 - Z_) / 1.9 + .5, 1.5, .6, (146, 147, 148))
        else:
            k = is_("rsight") & (n[:, 0] < -.8) & (X_ < -10)
            for i in range(6): t = k & (np.abs((Z_ - ZA(1000)) + (Y_ - AX - 26) * .5 - i * 2.2) < .16) & (Y_ > AX + 25); c[t] = c[t] * .6 + np.array([120., 121, 118]) * .4; show.deeper(t, .08)
        k = is_("bplate") & (n[:, 2] < -.6)
        if NEW: cut = (((X_[k] + Y_[k]) / 2.2) % 1 < .25) | (((X_[k] - Y_[k]) / 2.2) % 1 < .25); c[k] *= np.where(cut, .72, 1.05)[:, None]; show.deeper(k, .2 * cut)
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)
