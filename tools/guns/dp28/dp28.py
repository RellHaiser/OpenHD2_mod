"""dp28.py : Degtyarev DP-28 (the game's, item 31), made new from photos 2026-12-28, at real size (1,270 mm, drum 264 mm).
A(X, Y) = a pixel of a side photo side.webp, .6865 mm (the gun lies .9 degrees askew there: bore() is its bore line). Widths, sights, stock, drum from above: epic_*.jpg; left side, clamp of the bipod: mjl_*.jpg (1944); dg40_* (1940).
The DP as first made: no pistol grip, spring below the barrel, swell of the stock for the left hand. Not the DPM (ima_dpm_* is a Chinese one: only its drum was looked at).
Millimetres, x right, y up, z to the muzzle, bore at y = AX, trigger where the game's is. The legs are down, as in the game."""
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
from cast import Script, across, along, at, circ, tube, turn_x, turn_z, vertical
from outline import body, both, pts, soft
from solids import box, capsule, curve, dome, oval, side, strap

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
TAG = "dp"
ROOT = "w_deg"
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 1.8, "leaf": 2.0, "fsight": 1.6, "receiver": 1.1, "cap": 1.2, "lower": .9, "guard": .8, "trigger": .8, "rod": .7, "handle": .8, "jacket": .75, "barrel": .5, "gas": .55, "gblock": .8, "hider": .7, "bipod": .5, "leg": .3, "foot": .35, "wood": .62, "lever": 1.0, "pin": .7,
         "drum": .62, "drum2": .3, "dpin": .8}
GAIN = (1.05, 1.62)
CREASE = {"wood": 40, "gas": 60, "hider": 60, "leg": 60, "drum": 34}

AX, U = 10.0, .6865
bore = lambda X: 279.0 - .016 * (X - 1200)                                # the row of the bore in the photo
A = lambda q: (-147.0 + (q[0] - 645) * U, AX + (bore(q[0]) - q[1]) * U)
Z = lambda X: A((X, 0))[0]
Y = lambda y, X=1000: A((X, y))[1]
O.setup(A, Z, Y)

SIGHT = 46.0                                                              # line of sight above the bore, level
line = lambda z=0: AX + SIGHT
OFF = lambda z=0: 0.0
RS, FS = 690.0, 1545.0                                                    # rear notch, front post (pixels)
MUZ, B0 = Z(1957), Z(108)
W, WT = 23.6, 14.6                                                        # half widths of the receiver and of its flat top
TOP = AX + 14.8                                                           # its flat top above the bore
PIN = A((652, 344))
TRIG = [(661, 344), (650, 349), (643, 357), (642, 368), (646, 377), (654, 384.4), (657, 383), (651, 375), (648.6, 366), (651, 357), (659, 351), (667, 348)]
GUARD = [(600, 350), (613, 358), (619, 369), (623, 383), (632, 393), (646, 397.6), (670, 398.6), (690, 394), (702, 384), (709, 370), (718, 359), (734, 350)]
DZ, DR, DY = Z(1016), 132.0, TOP + .4                                     # middle, radius and underside of the drum


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "cock": ["trigger"], "magazine": ["drum", "drum2", "dpin"]}), "world": (_to_fpv, {ROOT: None, "mag2": ["w_mag"]})}


def head(P, name, X, Y_, r, w, s, slot=True):
    """Flat screw head on side s."""
    z, y = A((X, Y_)); P.part(name, turn_x(sorted([(s * (w - 1), r), (s * (w + .7), r), (s * (w + 1.2), r - .6)]), 16, z, y), *([box(z - r - 1, z + r + 1, *side(s, w + .5, w + 4), y - .5, y + .5)] if slot else []))


# --------------------------------------------------------------------------- receiver

def rsec(z, y0, w=W, y1=None, wt=WT, c=8.6):
    """Section of the receiver: flat top, slanting shoulders."""
    y1 = TOP if y1 is None else y1
    return (z, [(-w, y0), (w, y0), (w, y1 - c), (w - .6, y1 - c + 1.4), (wt + 1.4, y1 - .5), (wt, y1), (-wt, y1), (-wt - 1.4, y1 - .5), (-w + .6, y1 - c + 1.4), (-w, y1 - c)])


def receiver(P):
    yb = AX - 24.0
    port = box(DZ - 60, DZ + 52, -7.4, 7.4, AX - 6, 90); dent = box(DZ - 74, Z(1120), -12.6, 12.6, TOP - .7, 90)
    P.part("receiver", along([rsec(Z(577), yb), rsec(Z(1131), yb), rsec(Z(1132), yb + .6, W - .6, TOP - .6, WT - .4)]), port, dent); P.part("inner", box(DZ - 59, DZ + 51, -7.3, 7.3, AX - 5.8, AX - 3))
    # wider side plates at the rear, their step below; oval lids of the flaps; cap that slopes to the stock
    for s in (-1, 1):
        P.part("receiver", body(pts([(576, 316, 1), (582, 278, 2), (760, 277.4), (782, 282, 4), (786, 313.4, 1)]), *side(s, W - 1, W + 1.5), .7, 2)); P.part("receiver", body(pts([(560, 330), (577, 315), (814, 311, 2), (820, 318, 3), (816, 325, 2), (600, 330, 1)]), *side(s, W - 8, W + .6), .7, 2))
        P.part("receiver", body(O.round_poly([(Z(1056), AX + 3.0), (Z(1056), AX - 17.4), (Z(1074), AX - 17.4), (Z(1074), AX + 3.0)], 6.0, 5), *side(s, W - 1, W + .4), .2))
    y = lambda q: A(q)[1]
    P.part("cap", along([(Z(531), [(-15, y((531, 368))), (15, y((531, 368))), (17, y((531, 350))), (17, y((531, 328))), (10, y((531, 315))), (-10, y((531, 315))), (-17, y((531, 328))), (-17, y((531, 350)))]),
                         (Z(548), [(-17, y((548, 362))), (17, y((548, 362))), (19, y((548, 345))), (19, y((548, 325))), (11, y((548, 309.6))), (-11, y((548, 309.6))), (-19, y((548, 325))), (-19, y((548, 345)))]),
                         (Z(562), [(-20, y((562, 356))), (20, y((562, 356))), (21.6, y((562, 345))), (21.6, y((562, 316))), (12.6, y((562, 297))), (-12.6, y((562, 297))), (-21.6, y((562, 316))), (-21.6, y((562, 345)))]),
                         (Z(577), [(-W - .3, y((577, 350))), (W + .3, y((577, 350))), (W + .3, y((577, 345))), (W + .3, TOP - 8.0), (WT + .4, TOP + .5), (-WT - .4, TOP + .5), (-W - .3, TOP - 8.0), (-W - .3, y((577, 345)))]),
                         (Z(590), [(-W - .3, y((590, 350))), (W + .3, y((590, 350))), (W + .3, y((590, 345))), (W + .3, TOP - 8.0), (WT + .4, TOP + .5), (-WT - .4, TOP + .5), (-W - .3, TOP - 8.0), (-W - .3, y((590, 345)))])]), box(Z(579), Z(600), -W - 9, W + 9, y((590, 334)), 90))
    # trigger group below
    P.part("lower", body(pts([(583, 330), (814, 324), (822, 332, 3), (820, 342, 3), (812, 348, 2), (734, 350), (600, 351), (586, 345, 3)]), -W + 2.0, W - 2.0, 1.2, 2), *[box(Z(592), Z(800), *side(s, W - 4.4, 40), AX - 41.2, AX - 32.6) for s in (-1, 1)])
    P.part("guard", strap(O.smooth(GUARD, 4), 3.6, 7.6)); P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.4, 3.4, .5, 2)); P.part("lower", body(pts([(724, 348), (742, 348), (742, 351), (722, 357, 2), (716, 361)]), -7.6, 7.6, .6)); head(P, "pin", 614, 351.4, 2.8, W - 2.2, 1); head(P, "pin", 636, 341, 2.6, W - 4.6, 1, False)
    P.part("lever", body(pts([(566, 352), (590, 350), (606, 352), (600, 357), (584, 358, 2), (580, 366, 2), (578, 358), (566, 360)]), -5.0, 5.0, .6))      # grip safety behind the guard
    # safety lever at the right
    z, y_ = A((641, 287)); P.part("lever", turn_x([(W, 6.4), (W + 3.0, 6.4), (W + 3.6, 5.8)], 22, z, y_)); P.part("lever", body(pts([(645, 281, 2), (645, 291, 2), (586, 293, 3), (582, 288, 3), (586, 283, 3), (628, 281)]), W + 1.2, W + 3.4, 0)); P.part("lever", body(pts([(628, 279), (650, 280, 1), (651, 291, 1), (630, 287)]), W + 2.6, W + 9.4, .6, 2))
    # operating rod under the receiver, its handle at the right
    P.part("rod", body(pts([(838, 320), (1092, 317), (1092, 336, 2), (840, 339, 2)]), -13.4, 13.4, 1.0, 2)); P.part("rod", body(pts([(816, 331), (840, 328), (844, 337, 1), (832, 345, 2), (818, 346, 1)]), -10, 10, .8)); [P.part("receiver", body(pts([(845, 317), (1092, 314), (1092, 325), (842, 328)]), *side(s, W - 5, W - .4), .5)) for s in (-1, 1)]
    z, y_ = A((1102, 317)); P.part("handle", body(pts([(1040, 321), (1086, 313, 2), (1112, 306, 3), (1112, 330, 3), (1092, 341, 3), (1078, 338, 3), (1060, 329, 4)]), -12, 24.4, 1.6, 2)); P.part("handle", turn_x([(20, 8.6), (33, 8.6), (33.6, 9.0), (50, 9.0), (50.8, 8.2)], 26, z, y_), turn_x([(28, 6.6), (60, 6.6)], 20, z, y_))
    P.part("rod", turn_z([(Z(1085), 7.6), (Z(1142), 7.6)], 18, 0, AX - 29.4)); P.part("gblock", body(pts([(1111, 315), (1134, 313), (1134, 327, 2), (1113, 328, 2)]), -17, 17, 1.0, 2))


# --------------------------------------------------------------------------- jacket, barrel, gas tube, legs

def slot(X0, X1, a):
    """Rounded slot through the jacket, a degrees round it from the top."""
    return vertical([(14, q := [(u, v) for v, u in capsule(Z(X0), Z(X1), 0.0, 9.4, 5)]), (24, q)]) + " | rot(%d,0,0)" % a + at(0, AX, 0)


def front(P):
    slots = [slot(X0, X1, a) for X0, X1 in ((1190, 1235), (1251, 1313), (1329, 1391), (1411, 1473)) for a in (0, 60, 120, 240, 300)]
    P.part("jacket", turn_z([(Z(1131), 17.6), (Z(1131.6), 19.4), (Z(1133), 20.0), (Z(1166), 20.0), (Z(1167), 18.7), (Z(1562), 18.5), (Z(1564), 19.8), (Z(1567), 20.4), (Z(1577), 20.0), (Z(1580), 18.0)], 36, 0, AX), turn_z([(Z(1120), 16.2), (Z(1600), 16.2)], 30, 0, AX), *slots)
    P.part("barrel", turn_z([(Z(1125), 14.0), (Z(1150), 14.0), (Z(1190), 11.4), (Z(1575), 10.6), (Z(1576), 16.6), (Z(1579.4), 16.6), (Z(1580), 10.0), (Z(1778), 9.8)], 28, 0, AX)); P.part("inner", turn_z([(Z(1121), 16), (Z(1122), 16)], 24, 0, AX))
    P.part("barrel", box(Z(1740), Z(1754), -10.2, 10.2, AX - 1, AX + 9.4)) if False else None
    P.part("hider", turn_z([(Z(1775), 9.4), (Z(1779), 11.0), (Z(1813), 11.0), (Z(1815), 10.4), (Z(1880), 14.0), (Z(1935), 17.4), (Z(1950), 17.9), (MUZ, 17.2)], 36, 0, AX), turn_z([(Z(1815), 4.0), (Z(1850), 8.4), (Z(1950), 16.2), (Z(1960), 16.6)], 32, 0, AX), turn_z([(Z(1770), 4.0), (Z(1820), 4.0)], 16, 0, AX), *[box(Z(1786), Z(1804), *side(s, 10.0, 20), AX - 12, AX + 12) for s in (-1, 1)])
    # gas tube with the spring's housing, band on the jacket, regulator
    y = AX - 29.4; P.part("gas", turn_z([(Z(1134), 10.0), (Z(1135), 11.8), (Z(1171), 11.8), (Z(1172), 10.9), (Z(1424), 10.9), (Z(1425), 10.2), (Z(1427), 10.2), (Z(1428), 11.6), (Z(1432), 11.6), (Z(1433), 10.4), (Z(1500), 10.4), (Z(1501), 9.0)], 24, 0, y)); P.part("jacket", body(pts([(1134, 292), (1168, 292), (1168, 318), (1134, 320)]), -11.4, 11.4, 1.2, 2))
    P.part("jacket", turn_z([(Z(1479), 18.0), (Z(1479.6), 19.6), (Z(1497.4), 19.6), (Z(1498), 18.0)], 34, 0, AX)); P.part("jacket", body(pts([(1479, 286), (1498, 286), (1498, 328, 3), (1479, 329, 3)]), -11.2, 11.2, 1.4, 2))
    P.part("rod", turn_z([(Z(1500), 5.4), (Z(1501), 5.6), (Z(1546), 5.6)], 16, 0, y + 1.6)); P.part("gblock", body(pts([(1545, 290), (1575, 290), (1574, 325, 3), (1546, 326.6, 3)]), -10.4, 10.4, 1.4, 2)); P.part("gblock", turn_z([(Z(1540), 7.4), (Z(1541), 8.8), (Z(1579), 8.8), (Z(1580), 7.4), (Z(1584), 7.0)], 20, 0, y + 1.6)); q = [(8.0 * math.cos(t), y + 1.6 + 8.0 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]; P.part("gblock", along([(Z(1583), q), (Z(1597), q), (Z(1598.6), [(u * .86, y + 1.6 + (v - y - 1.6) * .86) for u, v in q])]))
    # catch of the drum in front, sling ring
    P.part("lever", body(pts([(1196, 256), (1242, 255), (1240, 252, 1), (1226, 250, 2), (1218, 245.6, 2), (1206, 246, 1), (1204, 251, 1), (1196, 252)]), -7.0, 7.0, .6, 2))
    # clamp of the legs round the jacket, wing screw on top, legs and spades
    P.part("bipod", turn_z([(Z(1447), 19.0), (Z(1448), 21.0), (Z(1474), 21.0), (Z(1475), 19.0)], 34, 0, AX), box(Z(1440), Z(1480), -30, 0, AX - 1.2, AX + 1.2)); P.part("bipod", body([(Z(1449), AX + 18), (Z(1473), AX + 18), (Z(1471), AX + 28), (Z(1451), AX + 28)], -4.6, 4.6, 1.0, 2)); P.part("lever", turn_x([(-9.4, 4.0), (9.4, 4.0)], 14, Z(1461), AX + 24)); P.part("lever", tube([(9, AX + 24, Z(1461)), (12, AX + 28, Z(1461) + 5), (12.4, AX + 35, Z(1461) + 8)], 2.0, 8)); P.part("lever", tube([(9, AX + 24, Z(1461)), (12, AX + 23, Z(1461) - 7), (12.4, AX + 25, Z(1461) - 13)], 2.0, 8))
    P.part("bipod", body([(Z(1448), AX - 18), (Z(1474), AX - 18), (Z(1474), AX - 47), (Z(1467), AX - 52), (Z(1455), AX - 52), (Z(1448), AX - 47)], -12.2, 12.2, 1.4, 2))
    o, d = np.array([0, AX - 46.0, Z(1461)]), np.array([.46, -1.0, LEAN]); d /= np.linalg.norm(d)
    for s in (-1, 1):
        D = d * [s, 1, 1]; q = o + [s * 10.0, 0, 0]; P.part("bipod", tube([tuple(q - D * 5), tuple(q + D * 15)], 8.0, 14)); P.part("leg", tube([tuple(q + D * 8), tuple(q + D * (LEG - 12))], 6.2, 12)); P.part("bipod", tube([tuple(q + D * (LEG - 34)), tuple(q + D * (LEG - 4))], 7.4, 14)); P.part("pin", turn_x(sorted([(s * 11, 4.4), (s * 15.4, 4.4), (s * 16.2, 3.8)]), 14, o[2], o[1]))
        f = q + D * LEG; n = np.array([0, d[1], d[2]]); n /= np.linalg.norm(n); m = np.array([0, -n[2], n[1]])
        P.part("foot", body([tuple(np.array((f[2], f[1])) + a * np.array((n[2], n[1])) + b * np.array((m[2], m[1]))) for a, b in ((-16, -1.6), (16, -1.6), (18, 0), (16, 1.6), (-16, 1.6))], f[0] - 16, f[0] + 16, .4))
    c = o + d * [1, 1, 1] * (LEG - 58) + [10, 0, 0]; P.part("lever", strap([(c[2], c[1] + 5), (c[2] - 14, c[1] + 2), (c[2] - 24, c[1] - 8), (c[2] - 24, c[1] - 20), (c[2] - 15, c[1] - 27)], 1.8, 5.0) + at(float(c[0]), 0, 0))


LEAN, LEG = .74, 252.0


def sights(P):
    # front: block in the jacket's dovetail, two ears curled outwards, post
    z, t = Z(FS), line(); P.part("fsight", body(pts([(1532, 226, 1), (1561, 226, 1), (1561, 254), (1532, 254)]), -7.4, 7.4, .8, 2)); head(P, "pin", 1546, 237, 4.0, 7.2, 1)
    for s in (-1, 1):
        a = [(s * (6.4 + 4.4 * math.sin(k) ** 2 * (1 if k < 1.6 else 1.0) + (2.4 * (k - 1.9) if k > 1.9 else 0)), t - 15 + 23 * k / 2.8) for k in np.linspace(0, 2.8, 9)]; u = [(x - s * .85, y) for x, y in a] + [(x + s * .85, y) for x, y in a[::-1]]
        P.part("fsight", along([(Z(1530), u), (Z(1558), u)]))
    P.part("fsight", vertical([(t - 13, circ(0, z, 2.4, 12)), (t - 5, circ(0, z, 2.4, 12)), (t - 4.4, circ(0, z, 1.15, 10)), (t, circ(0, z, 1.05, 10))]))
    # rear: two walls, the leaf between them with its numbers, slider, notch between two wings
    P.part("rsight", body([(Z(676), TOP - 1), (Z(816), TOP - 1), (Z(816), TOP + 4), (Z(676), TOP + 4)], -11.4, 11.4, .5)); y = lambda X, q: A((X, q))[1]
    for s in (-1, 1):
        P.part("rsight", body(pts([(706, 266), (814, 264), (814, 226, 5), (797, 225, 4), (794, 232, 2), (762, 234, 3), (742, 238, 3), (708, 239, 3), (704, 246, 2)]), *side(s, 9.2, 11.4), .4))
        P.part("rsight", body([A(u) for u in ((674, 266.4), (720, 266), (721, 249), (708, 247), (697, 243), (693, 236), (693, 226), (689, 219), (683, 214), (665, 212), (668, 226), (673, 243))], *side(s, 11.0, 13.8), .5)); [P.part("rsight", box(Z(706 + 3.4 * i), Z(707.4 + 3.4 * i), *side(s, 13.6, 14.3), y(712, 260), y(712, 250))) for i in range(4)]
    n = y(690, 214) - 1; P.part("leaf", body([(Z(700), line() - 6.6), (Z(806), y(806, 232)), (Z(806), y(806, 236)), (Z(700), line() - 10.0)], -7.6, 7.6, .4)); z = Z(RS)
    P.part("leaf", along([(z - 2.4, q := [(-8.6, line() - 14), (8.6, line() - 14), (8.6, line() - .6), (8.0, line()), (2.1, line()), (.8, line() - 4.2), (-.8, line() - 4.2), (-2.1, line()), (-8.0, line()), (-8.6, line() - .6)]), (z + 2.2, q)])); P.part("leaf", body([(Z(692), line() - 5.6), (Z(703), line() - 6.2), (Z(703), line() - 11), (Z(692), line() - 13)], -8.0, 8.0, .5))
    P.part("leaf", body([(Z(738), line() - 4.6), (Z(752), line() - 5.0), (Z(752), y(752, 238)), (Z(738), y(738, 238))], -12.6, 12.6, .9, 2)); P.part("leaf", turn_x([(-10.6, 2.6), (10.6, 2.6)], 12, *A((804, 231)))); [P.part("pin", turn_x(sorted([(s * 11.2, 2.8), (s * 12.3, 2.8), (s * 12.7, 2.2)]), 14, *A((804, 231)))) for s in (-1, 1)]
    P.part("lever", body(pts([(816, 262), (828, 262), (826, 257), (819, 251, .5), (816, 252)]), -8.4, 8.4, .4))


ST_T = curve([A(q) for q in ((106, 340), (109, 322), (113, 313), (121, 307), (135, 304.4), (170, 303.6), (300, 303), (400, 303), (447, 303), (455, 305), (463, 311), (472, 315.4), (485, 316.4), (510, 315), (536, 312.6))])
ST_B = curve([A(q) for q in ((106, 430), (109, 455), (114, 471), (122, 478.6), (140, 479.4), (160, 479), (166, 484), (175, 492), (190, 500.6), (207, 506), (228, 508.8), (255, 508.4), (275, 504.6), (294, 496.6), (310, 485.6), (323, 470), (331, 453), (340, 440), (350, 434), (375, 426.6), (400, 418), (425, 407.6), (442, 402), (452, 400), (460, 404), (470, 411.4), (480, 415), (488, 413), (497, 405), (510, 393), (524, 380.4), (536, 370))])
ST_W = curve([(Z(X), w) for X, w in ((106, 17.6), (112, 20.4), (122, 21.6), (200, 21.6), (330, 20.6), (430, 18.4), (470, 17.2), (510, 17.0), (536, 17.6))])


def stock(P):
    S = [Z(X) for X in (106, 108, 112, 118, 128, 142, 158, 164, 172, 184, 200, 222, 250, 274, 292, 306, 318, 327, 335, 344, 356, 380, 410, 436, 449, 456, 463, 471, 480, 488, 497, 508, 520, 532)]
    P.part("wood", along([(z, oval(float(ST_T(z)), float(ST_B(z)), float(ST_W(z)), 40, 4.4 if z < Z(400) else 4.4 - 1.9 * min(1, (z - Z(400)) / 30), .03)) for z in S]))
    # steel tongues of the receiver on top and below, oil bottle in the butt, sling plate at the left
    P.part("cap", along([(Z(X), [(-w, (y0 := A((X, r))[1]) - 2), (w, y0 - 2), (w, y0 + 1.6), (-w, y0 + 1.6)]) for X, r, w in ((484, 317.6, 5.0), (490, 317.4, 8.0), (512, 316.2, 9.4), (534, 314.4, 11.0))])); P.part("pin", turn_y_(3.6, Z(494), A((494, 315))[1] - 1, A((494, 315))[1] + 1.2))
    P.part("cap", strap([A(u) for u in ((490, 412), (500, 402), (516, 387), (533, 371), (556, 358), (584, 349))], 3.4, 9.0))
    y = A((218, 303))[1]; P.part("lever", vertical([(y - 2, circ(0, Z(218), 10.4, 26)), (y + 1.4, circ(0, Z(218), 10.4, 26)), (y + 1.6, circ(0, Z(218), 8.4, 26)), (y + 5.0, circ(0, Z(218), 8.4, 26)), (y + 5.8, circ(0, Z(218), 7.4, 26))]), box(Z(218) - 12, Z(218) + 12, -1, 1, y + 4, y + 9))
    z, y = A((312, 372)); w = -float(ST_W(z)); P.part("lever", body(O.round_poly([(z - 24, y - 8), (z + 24, y - 8), (z + 24, y + 8), (z - 24, y + 8)], 7, 4), w - 1.8, w + 3, .4)); P.part("lever", body(O.round_poly([(z - 5, y - 9), (z + 5, y - 9), (z + 5, y + 9), (z - 5, y + 9)], 3, 3), w - 7.0, w, .8, 2)); P.part("lever", tube([(w - 5, y + 10, z), (w - 5.4, y + 15, z - 8), (w - 6, y + 2, z - 15), (w - 6, y - 16, z - 11), (w - 5.4, y - 20, z), (w - 6, y - 16, z + 11), (w - 6, y + 2, z + 15), (w - 5.4, y + 15, z + 8)], 1.9, 8)); [P.part("pin", turn_x([(w - 2.6, 3.0), (w - 2.2, 3.6), (w, 3.6)], 14, z + u, y)) for u in (-17, 17)]


def turn_y_(r, z, y0, y1):
    return vertical([(y0, circ(0, z, r, 16)), (y1 - .4, circ(0, z, r, 16)), (y1, circ(0, z, r - .5, 16))])


def drum(P):
    n = 64; c = lambda r, k=n: circ(0, DZ, r, k); y = DY
    P.part("drum", vertical([(y + 3.0, c(DR - 4)), (y + 3.6, c(DR - 1.6)), (y + 5, c(DR)), (y + 21.4, c(DR)), (y + 22.6, c(DR - .8)), (y + 23.0, c(DR - 2.6)), (y + 23.4, c(DR - 5)), (y + 24.0, c(DR - 10)), (y + 24.2, c(58))]), vertical([(y + 22.9, c(51)), (y + 23.0, c(54)), (y + 24.3, c(57.6)), (y + 30, c(58))]))
    P.part("drum", vertical([(y + 22, c(51.6)), (y + 23.0, c(50.6)), (y + 24.6, c(47)), (y + 24.8, c(44))]))
    P.part("drum2", vertical([(y - .4, c(44, 40)), (y + 1.2, c(46, 40)), (y + 3.2, c(DR - 5, 48))])); P.part("dpin", vertical([(y + 24, c(8.0, 24)), (y + 25.6, c(8.0, 24)), (y + 26.2, c(7.2, 24))]), box(DZ - 9, DZ + 9, -.8, .8, y + 25.4, y + 30)); P.part("dpin", vertical([(y + 23, circ(-26, DZ - 101, 2.6, 12)), (y + 25.2, circ(-26, DZ - 101, 2.4, 12))]))
    # mouth below, catch at the rear, catch in front
    P.part("drum2", box(DZ - 58, DZ + 50, -7.0, 7.0, y - 5.0, y + 1)); P.part("dpin", body([(DZ - DR - 2.4, y + 2), (DZ - DR - 2.4, y + 24.4), (DZ - DR + 22, y + 25.4), (DZ - DR + 22, y + 22), (DZ - DR + 3, y + 21), (DZ - DR + 3, y + 2)], -19, 19, .5)); P.part("dpin", body([(DZ + DR - 5, y + 5), (DZ + DR + 3, y + 5), (DZ + DR + 3, y + 12), (DZ + DR - 5, y + 14)], -8, 8, .6))


def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (18, 10, 6, 4)[k]; q = lambda L_: [A(u) for u in L_]; y = lambda X, r: A((X, r))[1]
    oct_ = lambda z, y0, w=W, y1=TOP: (z, [(-w, y0), (w, y0), (w, y1 - 8), (WT * w / W, y1), (-WT * w / W, y1), (-w, y1 - 8)]) if k < 3 else (z, [(-w, y0), (w, y0), (w, y1), (-w, y1)])
    P.part("receiver", along([oct_(Z(577), AX - 24), oct_(Z(1132), AX - 24)]))
    P.part("cap", along([oct_(Z(531), y(531, 370), 16, y(531, 314)), oct_(Z(558), y(558, 356), 20, y(558, 300)), oct_(Z(578), y(578, 350), W, TOP)] if k < 2 else [oct_(Z(531), y(531, 370), 16, y(531, 314)), oct_(Z(578), y(578, 350), W, TOP)]))
    P.part("lower", body(q([(577, 328), (820, 322), (816, 347), (734, 350), (580, 350)]), -W + 2, W - 2, .8 if k == 0 else 0)); P.part("rod", body(q([(830, 316), (1092, 314), (1092, 336), (834, 340)]), -W + 3, W - 3, 0)) if k < 3 else None
    if k < 2:
        g_ = np.array([A(u) for u in (GUARD if k == 0 else GUARD[::3] + GUARD[-1:])]); t = np.gradient(g_, axis=0); u_ = np.stack([-t[:, 1], t[:, 0]], -1) / np.linalg.norm(t, axis=1)[:, None] * 1.8
        P.part("guard", body([tuple(v) for v in np.vstack([g_ + u_, (g_ - u_)[::-1]])], -7.4, 7.4, 0)); P.part("trigger", body([A(u) for u in ((661, 344), (643, 360), (654, 384), (650, 364), (666, 348))], -3.4, 3.4, 0))
        P.part("handle", turn_x([(-6, 8.8), (50, 8.8)], (14, 6)[k], *A((1102, 317))), *([turn_x([(34, 6.6), (60, 6.6)], 10, *A((1102, 317)))] if k == 0 else []))
        if k == 0: P.part("lever", body(q([(650, 280), (650, 292), (584, 293), (584, 283)]), W, W + 4, 0)); [P.part("receiver", body(q([(576, 328), (582, 278), (760, 277), (786, 300), (786, 312), (818, 312), (816, 326)]), *side(s, W - 1, W + 1.4), 0)) for s in (-1, 1)]
    P.part("jacket", turn_z([(Z(1130), 19.8), (Z(1167), 19.8), (Z(1168), 18.6), (Z(1562), 18.5), (Z(1565), 20.2), (Z(1580), 19.6)] if k < 2 else [(Z(1130), 19), (Z(1580), 18.6)], n, 0, AX)); P.part("barrel", turn_z([(Z(1578), 10), (Z(1778), 9.8)], (12, 8, 5, 3)[k], 0, AX))
    P.part("hider", turn_z([(Z(1776), 11), (Z(1813), 11), (Z(1935), 17.4), (MUZ, 17.4)] if k < 2 else [(Z(1790), 10.4), (MUZ, 17.2)], n, 0, AX), *([turn_z([(Z(1860), 6.0), (Z(1960), 16.6)], 18, 0, AX)] if k == 0 else []))
    P.part("gas", turn_z([(Z(1134), 11), (Z(1500), 11)], (14, 8, 5, 4)[k], 0, AX - 29.4))
    if k < 3:
        P.part("jacket", body(q([(1134, 292), (1168, 292), (1168, 330), (1134, 330)]), -11.6, 11.6, 0)); P.part("jacket", body(q([(1479, 286), (1498, 286), (1498, 328), (1479, 328)]), -11.2, 11.2, 0)); P.part("gblock", body(q([(1545, 290), (1576, 290), (1576, 326), (1545, 326)]), -10.4, 10.4, 0))
        P.part("rod", turn_z([(Z(1498), 5.6), (Z(1548), 5.6)], 6, 0, AX - 27.8)); P.part("gblock", turn_z([(Z(1574), 7.8), (Z(1598), 7.6)], 6, 0, AX - 27.8)); P.part("bipod", turn_z([(Z(1447), 21), (Z(1475), 21)], n, 0, AX)); P.part("bipod", body([(Z(1448), AX - 16), (Z(1474), AX - 16), (Z(1474), AX - 51), (Z(1448), AX - 51)], -12, 12, 0))
    if k == 0: P.part("bipod", body([(Z(1449), AX + 18), (Z(1473), AX + 18), (Z(1471), AX + 28), (Z(1451), AX + 28)], -5, 5, 0)); P.part("lever", body(q([(1196, 256), (1242, 255), (1218, 246), (1204, 250)]), -7, 7, 0))
    o, d = np.array([0, AX - 46.0, Z(1461)]), np.array([.46, -1.0, LEAN]); d /= np.linalg.norm(d)
    for s in (-1, 1):
        D = d * [s, 1, 1]; v = o + [s * 10.0, 0, 0]; P.part("leg", tube([tuple(v - D * 4), tuple(v + D * (LEG - 4))], 6.6, (10, 6, 4, 3)[k])); f = v + D * LEG
        if k < 3: m = np.array([d[1], d[2]]) / np.hypot(d[1], d[2]); P.part("foot", body([(f[2] + a * m[1] + b * m[0], f[1] + a * m[0] - b * m[1]) for a, b in ((-16, -1.4), (17, -1.4), (17, 1.4), (-16, 1.4))], f[0] - 16, f[0] + 16, 0))
    t = line()
    if k < 2:
        P.part("fsight", box(Z(1532), Z(1561), -7.4, 7.4, AX + 15, t - 12)); [P.part("fsight", body([(Z(1530), t - 13), (Z(1558), t - 13), (Z(1558), t + 8), (Z(1530), t + 8)], *side(s, 8.6, 10.4), 0)) for s in (-1, 1)]; P.part("fsight", box(Z(FS) - 1.5, Z(FS) + 1.5, -1.2, 1.2, t - 13, t))
        for s in (-1, 1): P.part("rsight", body(q([(673, 266), (814, 264), (814, 226), (797, 226), (708, 240), (693, 236), (683, 214), (665, 212)]), *side(s, 10.4, 13.4), 0))
        P.part("leaf", body([(Z(690), t - 12), (Z(690), t), (Z(700), t - 3), (Z(810), y(806, 229)), (Z(810), y(806, 236)), (Z(700), t - 12)], -8.6, 8.6, 0)); P.part("leaf", box(Z(738), Z(752), -12.6, 12.6, y(745, 236), y(745, 220)))
    else: P.part("fsight", box(Z(1530), Z(1560), -9, 9, AX + 12, t + 6)); P.part("rsight", body(q([(672, 268), (814, 268), (814, 228), (700, 236), (683, 214), (665, 212)]), -12, 12, 0))
    S = [Z(X) for X in ((107, 114, 130, 160, 184, 222, 262, 298, 322, 340, 356, 410, 450, 464, 480, 497, 532), (108, 125, 175, 228, 275, 325, 356, 448, 480, 532), (108, 160, 230, 330, 440, 480, 532), (108, 230, 350, 532))[k]]
    P.part("wood", along([(z, oval(float(ST_T(z)), float(ST_B(z)), float(ST_W(z)), n, 3.4 if z < Z(430) else 2.5, .03)) for z in S]))
    if k == 0: P.part("cap", strap([A(u) for u in ((490, 412), (516, 387), (545, 363), (584, 349))], 3.4, 9.0)); P.part("lever", vertical([(y(218, 303) - 2, circ(0, Z(218), 9.4, 12)), (y(218, 303) + 5.6, circ(0, Z(218), 8.6, 12))]))
    m = (40, 20, 12, 8)[k]; c = lambda r: circ(0, DZ, r, m); P.part("w_mag", vertical([(DY + .6, c(DR - 26)), (DY + 4, c(DR)), (DY + 22, c(DR)), (DY + 24.2, c(DR - 6))] if k < 2 else [(DY + 2, c(DR)), (DY + 24, c(DR))]))
    if k == 0: P.part("w_mag", vertical([(DY + 23, circ(0, DZ, 50, 24)), (DY + 25, circ(0, DZ, 47, 24))])); P.part("w_mag", box(DZ - DR - 2.4, DZ - DR + 20, -19, 19, DY + 3, DY + 25.2))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Wartime bluing gone thin: receiver black, jacket and barrel brownish grey; drum enamelled black with its stamped teeth; birch stock, stained and oily."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    import woods as WD
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    PX = 645 + (z + 147) / U; PY = bore(PX) - (y - AX) / U                    # the photo's pixels
    mix = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / (TAG + ".glb"))); fpv = "drum" in names
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, dark, mag = is_("wood"), is_("inner"), is_("drum", "drum2", "w_mag")
    d = np.full(len(p), 1.0); d[~wood] = SF.edges(str(_HERE), mk(lambda q: q not in ("wood", "inner")), p[~wood], deg=22, reach=0.0014); d[wood] = SF.edges(str(_HERE), mk(lambda q: q == "wood"), p[wood], deg=30, reach=0.0014)
    for q, v in ((mag, .62), (is_("receiver"), .5), (is_("rsight", "leaf"), .5), (is_("barrel"), .4)): AO = np.where(q, np.maximum(AO, v), AO)
    base = np.array((46, 47, 49), float); c = np.zeros(p.shape) + base
    for q, v in {"jacket": (66, 63, 61), "barrel": (60, 60, 61), "gas": (60, 58, 57), "gblock": (60, 58, 56), "hider": (66, 65, 64), "bipod": (54, 53, 52), "leg": (62, 60, 58), "foot": (74, 72, 68), "rod": (58, 58, 58), "handle": (62, 62, 62), "lower": (48, 48, 50), "cap": (54, 54, 55), "guard": (52, 52, 53),
                 "trigger": (66, 65, 63), "lever": (66, 65, 63), "pin": (78, 77, 74), "rsight": (48, 48, 49), "leaf": (52, 52, 53), "fsight": (52, 51, 50), "drum": (48, 49, 51), "drum2": (50, 50, 50), "dpin": (56, 56, 56), "w_mag": (48, 49, 51)}.items(): c[is_(q)] = v
    rd = is_("barrel", "gas", "leg", "bipod", "jacket"); d = np.where(rd & (np.abs(n[:, 2]) < .25), np.maximum(d, .0011), d)
    metal = ~(wood | dark)
    blank = c[metal]; c[metal] = SF.metal(blank, p[metal], n[metal], AO[metal], d[metal], noise, np.ones(int(metal.sum()), bool), sheen=1.1, nicks=.5, wear=.6, halo=.6, keep=show.kept); show.steel(metal, blank, .42, AO)
    if not fpv:                                                              # slots of the jacket
        a = np.degrees(np.arctan2(x, y - AX)); r = is_("jacket") & (np.hypot(x, y - AX) > 17)
        for X0, X1 in ((1190, 1235), (1251, 1313), (1329, 1391), (1411, 1473)):
            for a0 in (0, 60, 120, 240, 300): u = np.abs((a - a0 + 180) % 360 - 180) * math.pi / 180 * 18.6; e = np.maximum(np.abs(PX - (X0 + X1) / 2) * U - ((X1 - X0) / 2 * U - 4.7), 0); c[r & (np.hypot(u, e) < 4.7)] *= .3; show.dull(r & (np.hypot(u, e) < 4.7), .2)
    # the drum: teeth stamped into the top in two rings, a scratched rim
    top = (is_("drum") if fpv else is_("w_mag")) & (n[:, 1] > .8); r = np.hypot(x, z - DZ); a = np.arctan2(x, z - DZ)
    for R0, k, hw, hh, out in ((119.0, 49, 4.6, 5.4, 1), (91.5, 49, 4.0, 6.0, -1)):
        u = (((a / (2 * math.pi) * k) + .5) % 1 - .5) * 2 * math.pi / k * r; v = (r - R0) / hh * out; w_ = np.where(v > .1, hw, np.maximum(1.0, hw * (1 + .9 * (v - .1)))); i = top & (np.abs(v) < 1) & (np.abs(u) < w_); o = top & (np.abs(v) < 1.16) & (np.abs(u) < w_ + .8) & ~i
        c[i] *= .38; show.dull(i, .4); show.deeper(i, .4); c[o] = c[o] * 1.35 + 6
    if fpv: i = top & (np.abs(r - 53.5) < .5); c[i] *= .7; show.deeper(i, .15)
    def mark(s, U_, V, ratio, where, k_=.7, col=(150, 150, 146)):
        i = where & (U_ > 0) & (U_ < 1) & (V > 0) & (V < 1)
        if i.any(): t = SF.stamp(s, U_[i], V[i], ratio) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1); c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t); show.deeper(i, .12 * t)
    # year, letters and number on the flat top behind the sight (read from behind), arrow; ranges on the leaf
    up = is_("receiver", "cap") & (n[:, 1] > .8); u = (x + 9) / 18
    mark("1942", u, (Z(655) - z) / 6.4, 18 / 6.4, up, .7); mark("\u041b\u0424 417", u, (Z(634) - z) / 6.4, 18 / 6.4, up, .7); i = up & (np.abs(np.abs(x) - (Z(612) - z) * .5) < .45) & (z < Z(612)) & (z > Z(612) - 11); c[i] = c[i] * .5 + 70
    if fpv:
        lf = is_("leaf") & (n[:, 1] > .7) & (np.abs(x) < 6.6) & (PX > 704) & (PX < 798); c[lf] = np.array((150., 149, 143)) * (.75 + .25 * AO[lf])[:, None] * (.85 + .25 * noise(p[lf], 220, 71))[:, None]; show.bright(lf, p, AO, noise, .30, .42); c[lf & (np.abs(x) < .4)] = (40, 40, 40)
        for j in range(1, 16):
            zz = Z(709 + 5.8 * j); s_ = 1 if j % 2 else -1; mark(str(j), (x - (.9 if s_ > 0 else -5.6)) / 4.7, (zz + 1.9 - z) / 3.8, 4.7 / 3.8, lf, .95, (24, 24, 24)); c[lf & (x * s_ > 0) & (np.abs(z - zz - 2.4) < .2)] = (60, 60, 60)
    i = is_("handle") & (PX > 1085) & (x > 33.4); cut = ((x[i] + z[i]) / 1.5 % 1 < .28) | ((x[i] - z[i]) / 1.5 % 1 < .28); c[i] *= np.where(cut, .6, 1.06)[:, None]; show.deeper(i, .15 * cut)
    q = is_("hider") & (PX > 1815) & ((x * n[:, 0] + (y - AX) * n[:, 1]) < 0); c[q] *= .5; show.dull(q, .4); show.hole(c, is_("hider") & (np.hypot(x, y - AX) < 4.4), (11, 11, 12))
    if wood.any():
        P, Q, a, e = p[wood], n[wood], AO[wood], d[wood]; B = P + np.stack([noise(P, 24, 60 + i) - .5 for i in range(3)], -1) * (.012, .012, .04)
        w_ = SF.walnut(B, Q, a, e, noise, (0, .05, 1.0), (0, .06), 13, .8) * (.90, .75, .56); w_ = WD.streaks(w_, P, noise, 91, .38); px, py = PX[wood], PY[wood]
        g = np.minimum(np.abs(px - np.interp(py, (388, 420, 470), (152, 153, 159))) / np.where((py > 386) & (py < 474), 1, .001), np.abs(py - np.interp(px, (440, 474), (374, 412))) / np.where((px > 440) & (px < 476), 1, .001)); g = np.exp(-(g / 1.5) ** 2) * (np.abs(Q[:, 0]) > .5); w_ *= (1 - .62 * g)[:, None]      # two grooves of the wood
        c[wood] = np.clip(WD.worn(w_, "dp28", not fpv, GAIN[not fpv], P, Q, a, e, noise, 40, steel=p[metal][::9], hands=np.zeros(len(P)) + .3, used=.8, keep=show.kept), 0, 235); show.wood(wood, AO, .4 * g)
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)


def script():
    P = Script()
    receiver(P); front(P); sights(P); stock(P); drum(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]
