"""k98k.py : Karabiner 98k (item 4) and the same with telescope (item 13), made new from photos 2026-12-28, at real size (1,110 mm). K98_VARIANT = k98 | zf.
A(X, Y) = pixels of Kar_98K_mod01_noBG.png, upper rifle (right side, 0.6363 mm; the bore sinks 5 pixels from action to muzzle: _ba). Its left side: XL() turns a column of the lower rifle into one of the upper.
Bolt handle, cleaning rod: Kar_98K_-_AM.021488.jpg (handle up). Widths: the view from above of a Gewehr 98's action (same action) on the page militaria.british-classic-motorcycles.co.uk, kar-98k; TX() there.
Millimetres, x right, y up, z to the muzzle, the axes of the game's rifle: bolt turns about y = 55, trigger at z = -228.8; then muzzle, bolt handle and magazine lie where the game's do (10 mm at most).
The bolt sleeve, safety, cocking piece and extractor do not turn with the bolt (part `gunllock01`); the bolt goes back 102 mm instead of the game's 77, or it would stand in the rounds (k98k_clips.py).
Line of sight 22 mm above the bore as on the real one, the game's is 14: the clips lower the aimed rifle. Both museum rifles lack the sight hood; hood.py adds it to the finished models."""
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

VAR = os.environ.get("K98_VARIANT", "k98")
assert VAR in ("k98", "zf")
ZF = VAR == "zf"
ROOT = {"k98": "w_98k", "zf": "w_98ks"}[VAR]
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
if ZF:                                                                   # the telescope adds a quarter: rounder things get fewer corners, to stay near the guide's 30,000 vertices
    import cast as _cast
    _circ = _cast.circ
    circ = _cast.circ = lambda u, v, r, n=28, o=0.5, r2=None: _circ(u, v, r, max(8, round(n * .74)) if n >= 14 else n, o, r2)
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.8, "fsight": 2.0, "receiver": 1.35, "sleeve": 1.6, "safety": 1.6, "cocking": 1.6, "extractor": 1.1, "bolt": 1.0, "handle": 1.25, "trigger": .8, "guard": .6, "bands": .7, "barrel": .55, "wood_stock": .55, "wood_hguard": .8,
         "bplate": .22, "disc": .35, "rod": .4, "case": .8, "bullet": .8, "clip": .7, "scope": 1.2, "mount": 1.0, "lens": .8, "screw": .9}
GAIN = (1.1, 1.62 if ZF else 1.88)
CREASE = {"wood_stock": 32, "wood_hguard": 32}

AX = 55.0
SIGHT = AX + 22.0
K = .6363
_ba = lambda X: 130.3 - (X - 740) * .0053
ZA = lambda X: -228.8 + (X - 640) * K
A = lambda q: (ZA(q[0]), AX + (_ba(q[0]) - q[1]) * K)
YA = lambda X, Y: A((X, Y))[1]
XL = lambda X: 942 - (X - 955) * .972                                    # column of the lower (left) picture in the upper
XZ = lambda z: 640 + (z + 228.8) / K                                    # and back from mm
O.setup(A, ZA, lambda y, x=640: YA(x, y))

FACE = -70.6                                                             # bolt face, closed: just inside the ring, with the lugs in it
TRAVEL = 102.0
MUZ = ZA(1825.5)
WOOD = 59.6                                                              # upper edge of the stock along the action and under the handguard
KNOB = (42.5, 28.0, ZA(675))

_t = lambda q: [(X, YA(X, y)) for X, y in q]
ST_T = curve(_t([(100, 199.5), (150, 194), (200, 188.5), (250, 183), (300, 178), (350, 173), (400, 168), (424, 166.4), (437, 168), (450, 173.6), (465, 178.8), (480, 180.8), (492, 180), (505, 175.5), (520, 169.5), (540, 161), (560, 154), (580, 148), (600, 143.5), (625, 140.2), (650, 138.2), (676, 137.4)]) + [(690, WOOD), (1000, WOOD), (1445, 58.4), (1602, 57.4)])
ST_B = curve(_t([(100, 393), (134, 385), (200, 362), (250, 345), (300, 327), (350, 309), (400, 291), (420, 284), (434, 278.6), (445, 277.4), (456, 280.6), (470, 285), (483, 283.4), (495, 278), (510, 262), (530, 243.5), (550, 231.5), (570, 223.5), (590, 218.4), (600, 216.4), (640, 213.6), (680, 211), (720, 208.4), (800, 204), (870, 200.6), (940, 198), (1000, 196.8), (1100, 192), (1200, 187), (1300, 181.8), (1400, 176.4), (1445, 174.2), (1480, 171.4), (1602, 168)]))
ST_W = curve([(90, 20.6), (200, 20.6), (300, 20), (400, 18.6), (440, 17), (480, 16.4), (520, 17.4), (560, 18.9), (600, 21), (640, 22.6), (690, 23.8), (750, 23.6), (800, 23.4), (900, 22.6), (980, 21.4), (1180, 20.4), (1300, 19.6), (1445, 18.4), (1480, 16.4), (1602, 15.4)])
HG_T = curve(_t([(1178, 101), (1200, 100.8), (1300, 102.3), (1400, 105.2), (1445, 107), (1500, 109)]))


def _same(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_same, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "gunllock01": ["sleeve", "safety", "cocking", "extractor"], "cock": ["trigger"], "ramecek": ["clip"], "ammo": ["case_stack", "bullet_stack"], "nabojnice": ["case"], "kulka": ["bullet"]}),
          "world": (_same, {ROOT: None})}


# --------------------------------------------------------------------------- wood

def sec(X, n=44, k=0.0):
    """Section of the stock at a column of A: egg-shaped at the butt, flat on top with straight sides along the action, round below."""
    t = min(max((X - 610) / 90, 0), 1)
    return oval(ST_T(X) + k, ST_B(X) - k, ST_W(X) + k, n, 2.35 + t * 4.8, .10 * (1 - t), 2.45 + .15 * t)


def over(yt, ys, w, n=24, e=2.2):
    """Handguard: flat below, arched on top."""
    return [(w * math.copysign(abs(math.cos(math.pi * j / n)) ** (2 / e), math.cos(math.pi * j / n)), ys + (yt - ys) * abs(math.sin(math.pi * j / n)) ** (2 / e)) for j in range(n + 1)]


def whole(X, off, n=26, yt=None):
    """Stock and handguard as one outline, off mm outside: the rear band."""
    ys, w = WOOD - 1.6, ST_W(X)
    lo = [q for q in oval(ST_T(X), ST_B(X), w, 2 * n, 7.0, 0, 2.6) if q[1] < ys - 2]
    q = lo + over(HG_T(X) if yt is None else yt, ys, w, n)[::1]
    c = (0, (ST_B(X) + HG_T(X)) / 2)
    q.sort(key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0]))
    return SH.inset(ccw(q), -off)


ENDX = 1604


def dish(x0):
    """The hollow for the bolt's knob in the right side of the stock."""
    q = lambda k: pts([(640 + k, 176, 16), (642 + k, 154 + k, 13), (716 - k, 154 + k, 15), (718 - k, 178, 16), (713 - k, 205 - k, 13), (645 + k, 205 - k, 13)], 0, 6)
    return across([(x0, q(9)), (x0 + 1.2, q(5.4)), (x0 + 3, q(2.8)), (x0 + 5.6, q(1)), (x0 + 9, q(0)), (45, q(-1.5))])


def stock(P):
    S = [100, 104, 130, 170, 220, 280, 340, 390, 412, 424, 432, 440, 448, 456, 464, 472, 480, 488, 496, 504, 512, 522, 534, 548, 562, 578, 594, 610, 628, 646, 664, 676, 681, 686, 690, 720, 760, 820, 900, 1000, 1100, 1200, 1300, 1400, 1445]
    z0, z1 = ZA(655), ZA(944)
    cuts = [box(z0, z1, -15.8, 15.8, 43, 90), box(ZA(742), ZA(873), -14.5, 14.5, 40, 60), across([(-9.6, q := pts([(742, 100), (742, 206.6), (873, 200), (873, 100)])), (9.6, q)]), box(ZA(598), z0 + 1, -9.4, 9.4, 47.4, 90), turn_z([(ZA(596), 9.4), (z0 + 1, 9.4)], 28, 0, 56.5),
            turn_z([(z0, 15.8), (z1, 17.4)], 34, 0, AX), box(z0, z1, -17.0, 17.0, AX, 90), turn_z([(z1 - 2, 14.6), (ZA(1180), 13.8)], 34, 0, AX), box(z1 - 2, ZA(1180), -13.8, 13.8, AX, 90), turn_z([(ZA(1178), 9.7), (ZA(1700), 9.0)], 30, 0, AX), box(ZA(1178), ZA(1700), -9.3, 9.3, AX, 90),
            across([(8, [(ZA(664), 53), (ZA(692), 53), (ZA(692), 90), (ZA(664), 90)]), (45, [(ZA(662), 40), (ZA(692), 40), (ZA(692), 90), (ZA(662), 90)])]), dish(17.4),
            across([(10, pts([(744, 131.6, 4), (874, 131.6, 5), (878, 100), (738, 100)], 0, 4)), (45, pts([(744, 131.6, 4), (874, 131.6, 5), (878, 100), (738, 100)], 0, 4))]),
            across([(-45, q := pts([(677, 133, 1), (744, 133, 2), (748, 100), (677, 100)], 0, 3)), (-10, q)]), across([(-45, q := pts([(740, 137, 6), (793, 137, 8), (800, 100), (740, 100)], 0, 4)), (-10, q)])]
    cuts += [turn_x([(-40, 5.4), (40, 5.4)], 26, *A((286, 241))), across([(-40, q := pts([(363, 203, 4), (375, 203, 4), (375, 243, 4), (363, 243, 4)], 4, 4)), (40, q)]),
             across([(16.9, q := pts([(354, 199, 2), (392, 197, 5), (400, 201, 4), (425, 201, 8), (434, 222, 10), (425, 240, 8), (400, 247, 12), (356, 250, 2)], 0, 4)), (40, q)]), across([(-40, q), (-18.6, q)])]
    P.part("wood_stock", along([(ZA(X), sec(X)) for X in S]), *cuts)
    f = lambda X, k=0.0: (ZA(X), oval(ST_T(X) - k, ST_B(X) + k, ST_W(X) - k, 40, 6, 0, 2.5))
    P.part("wood_stock", along([f(1470), f(1500), f(1540), f(ENDX)]), *([along([(z, [(r_ * math.cos(t), AX + r_ * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 14)] + [(r_, 90), (-r_, 90)]) for z, r_ in ((ZA(1440), 9.0), (ZA(1700), 8.7))])] if ZF else [turn_z([(ZA(1440), 9.0), (ZA(1700), 8.7)], 30, 0, AX), box(ZA(1440), ZA(1700), -8.8, 8.8, AX, 90)]), box(ZA(1476), ZA(1610), 14.6, 30, YA(1540, 145.6), YA(1540, 136.6)))
    # butt plate: a steel cup over the end of the butt
    rim = lambda t: (np.array(A((104, 199))) * (1 - t) + np.array(A((119, 345))) * t)
    o = [(118, 194, 3), (104, 197.6, 6), (90, 204, 8), (81.6, 219, 10), (84, 262), (88.6, 330), (91, 374), (95, 389, 6), (106, 396, 5), (136, 385.8, 1), (124.5, 362), (119, 342), (112, 262), (104.4, 200, .5)]
    P.part("bplate", along([(ZA(X), oval(YA(X, a), YA(X, b), w, 44, 2.5, .08)) for X, a, b, w in ((81.6, 226, 345, 14), (82.6, 213, 368, 17.6), (85, 206.5, 380, 19.6), (89, 202, 390, 20.6), (96, 198.8, 395.6, 21.2), (105, 197.2, 395.6, 21.3), (138, 193.8, 384.2, 21.3))]),
           across([(-40, q := [A(u) for u in ((104.4, 180), (104.4, 200), (112, 262), (119, 342), (124.5, 362), (135.4, 386), (142, 420), (200, 420), (200, 180))]), (40, q)]))
    for y in (232, 340):
        P.part("screw", along([(ZA(79.5 + (y - 232) * .05), circ(0, YA(84, y), 3.6, 18)), (ZA(80.6 + (y - 232) * .05), circ(0, YA(84, y), 4.6, 18)), (ZA(90), circ(0, YA(84, y), 4.6, 18))]), box(ZA(70), ZA(81.4 + (y - 232) * .05), -7, 7, YA(84, y) - .6, YA(84, y) + .6))
    # the bushing for taking the firing pin apart
    z, y = A((286, 241))
    for s in (-1, 1):
        w = ST_W(286) - .1
        P.part("disc", across(sorted([(s * (w - 4), circ(z, y, 13.2, 36)), (s * (w + .1), circ(z, y, 13.2, 36)), (s * (w + .7), circ(z, y, 12.6, 36))])), across(sorted([(s * (w - 5), circ(z, y, 5.2, 26)), (s * (w - 2.4), circ(z, y, 5.2, 26)), (s * (w - 1.6), circ(z, y, 7.0, 26)), (s * (w + 2), circ(z, y, 9.4, 26))])))
    P.part("disc", turn_x([(-17, 6.4), (17, 6.4)], 24, z, y), turn_x([(-20, 4.8), (20, 4.8)], 24, z, y))
    # crossbolt behind the ring
    z, y = A((899, 155)); w = ST_W(899)
    P.part("disc", across([(w - 4, circ(z, y, 7.2, 30)), (w - .1, circ(z, y, 7.2, 30)), (w + .3, circ(z, y, 6.7, 30))]), across([(w - .7, circ(z, y, 4.0, 22)), (w + 2, circ(z, y, 4.0, 22))]), *[turn_x([(w - 1.4, .9), (w + 2, .9)], 10, z + d, y + e) for d, e in ((-5.2, 1.9), (5.2, -1.9))])
    P.part("disc", across([(w - 3, circ(z, y, 3.3, 20)), (w - .2, circ(z, y, 3.3, 20)), (w + .2, circ(z, y, 2.7, 20))]))
    P.part("disc", across([(-w - .5, circ(z, y, 6.6, 30)), (-w + .1, circ(z, y, 7.2, 30)), (-w + 4, circ(z, y, 7.2, 30))]), box(z - 8, z + 8, -w - 2, -w + .5, y - .7, y + .7) + "")
    # handguard
    h = lambda X, k=0.0: (ZA(X), over(HG_T(X) - k, WOOD - 1.4, ST_W(X) - .1 - k, 28))
    P.part("wood_hguard", along([h(1179.5, 2.4), h(1181.5, .8), h(1185), h(1220), h(1280), h(1340), h(1400), h(1450)]), turn_z([(ZA(1170), 10.2), (ZA(1500), 9.4)], 30, 0, AX))
    P.part("inner", turn_z([(ZA(1186), 11.4), (ZA(1440), 10.6)], 20, 0, AX + .3))


# --------------------------------------------------------------------------- action

def receiver(P):
    zb0, zb1, zr0, zr1 = ZA(690), ZA(742), ZA(873), ZA(941.5)
    hole = turn_z([(-300, 9.15), (zr1 - 24, 9.15)], 34, 0, AX)
    # ring, with the thicker collar of the barrel before it
    P.part("receiver", turn_z([(zr0, 17.2), (zr0 + .9, 17.9), (zr1 - 1.1, 17.9), (zr1, 16.9)], 60, 0, AX), hole, box(zr0 - 2, zr0 + 7, -8.6, 8.6, 30, AX), across([(9, [(zr0 - 2, AX - 7), (zr0 + 13, AX - 7), (zr0 + 13, AX + 6.5), (zr0 - 2, AX + 6.5)]), (13.2, [(zr0 - 2, AX - 7), (zr0 + 13, AX - 7), (zr0 + 13, AX + 6.5), (zr0 - 2, AX + 6.5)])]))
    P.part("inner", turn_z([(zr1 - 26, 9.6), (zr1 - 25, 9.6)], 24, 0, AX), turn_z([(zr1 - 30, 5.9), (zr1 - 20, 5.9)], 22, 0, AX)); P.part("inner", turn_z([(zr1 - 24, 6.4), (zr1 - 6, 6.4)], 18, 0, AX))
    # bridge: flattened arch, the clip's guide in its front end, cut off aslant at the rear right for the handle
    br = lambda z, k=0.0, h=0.0: (z, [(x, y) for x, y in arch(15.7 - k, AX + 15.7 - k, 44, 36)])
    low = lambda R, yt: [(z, [(x, AX + (y - AX) * (yt - AX) / 15.7 if y > AX else y) for x, y in p]) for z, p in R]
    guide = [across([(-5.6, q := [(zb1 - 8.2, 57), (zb1 - 1.4, 57), (zb1 - 1.4, 90), (zb1 - 8.2, 90)]), (5.6, q)]), box(zb1 - 6.8, zb1 - 3.4, -7.0, 7.0, 57, 90), box(zb1 - 1.6, zb1 + 3, -5.0, 5.0, 57, 90)]
    lever = across([(3, q := [(zb0 - 20, 40), (ZA(694), 40), (ZA(692), 90), (zb0 - 20, 90)]), (30, q)])
    P.part("receiver", along(low([br(ZA(679), .8), br(ZA(680.4)), br(ZA(724)), br(zb1 - .9), br(zb1, .9)], YA(700, 109.6))), hole, lever, *guide)
    P.part("receiver", along(low([br(ZA(722.6), 1.6), br(ZA(727)), br(ZA(738.6)), br(zb1 - .4, .8)], YA(730, 105.6))), hole, *guide)
    # walls beside the open bolt: high at the left with the hollow for the thumb, low at the right
    P.part("receiver", along([(ZA(793), q := [(-13.4, 46), (-13.4, 60.2), (-12.4, 62.2), (-10.4, 63.4), (-7.6, 63.4), (-7.2, 62.0), (-9.3, 58), (-9.3, 46)]), (zr0 + 1, q)]), across([(-20, q := pts([(785, 100), (797, 118.5, 5), (806, 116), (806, 100)], 0, 4)), (0, q)]))
    P.part("receiver", body(pts([(740, 145), (740, 131), (752, 133.6, 4), (782, 133.6, 6), (795, 123, 3), (800, 145)], 0, 4), -13.4, -9.3, .5))
    P.part("receiver", body([(zb1 - 2, 44), (zr0 + 1, 44), (zr0 + 1, 54.8), (zr0 - 3, 54.8), (zr0 - 5, 53.6), (zb1 + 4, 53.6), (zb1 + 1, 55.6), (zb1 - 2, 55.6)], 9.4, 16.2, .7)); P.part("receiver", body([(zb1 - 1, 44), (zr0 + 1, 44), (zr0 + 1, 47.6), (zb1 - 1, 47.6)], -13.2, -8.7, .3))
    P.part("receiver", along([(zb1 - 1, q := [(8.7, 44), (11, 44), (11, 49.6), (8.7, 47.6)]), (zr0 + 1, q)]))
    # tang under the cocking piece
    P.part("receiver", body(pts([(596, 146.4), (598, 141.4), (640, 139.4), (696, 139.0), (696, 148)], 0), -8.6, 8.6, .8), turn_z([(-300, 7.8), (-190, 7.8)], 28, 0, 55.6), box(-300, -190, -2.4, 2.4, 45.6, 60)); P.part("screw", vertical([(46, circ(0, ZA(604), 3.6, 18)), (49.6, circ(0, ZA(604), 3.6, 18)), (49.9, circ(0, ZA(604), 3.0, 18))]))
    # bolt stop at the left: box, spring with its screw, thumb piece
    a, b = ZA(676.5), ZA(746)
    P.part("receiver", body(pts([(677, 141, .8), (677, 122.6, 1.2), (721, 122.6), (722, 116, 1), (744, 116, 2.4), (746, 121, 1), (746, 141, .8)], 0, 3), -21.2, -14.2, .7)); P.part("receiver", body(pts([(680, 121.6, .6), (738, 119.6, .6), (738, 113, 1), (722, 114.6, 1), (680, 118, .8)], 0, 3), -19.8, -14.0, .5))
    P.part("receiver", body(pts([(723, 118), (723, 109.4, 1.6), (731, 108.4, 1.6), (742, 111.4, 2), (744, 118)], 0, 3), -20.6, -14.6, .7), *[box(ZA(725) + 2.3 * i, ZA(725) + 2.3 * i + .9, -30, 0, YA(730, 111.2), 90) for i in range(5)])
    P.part("screw", vertical([(YA(687, 122), circ(-17.6, ZA(687), 3.3, 20)), (YA(687, 116.8), circ(-17.6, ZA(687), 3.3, 20)), (YA(687, 116), circ(-17.6, ZA(687), 2.7, 20))]), box(ZA(687) - .5, ZA(687) + .5, -24, -10, YA(687, 117.4), 90))
    # dark below the rounds, magazine box
    P.part("inner", body(pts([(742.5, 204), (742.5, 202), (872.6, 195.4), (872.6, 197.4)]), -9.2, 9.2, 0)); P.part("inner", box(ZA(742.4), ZA(743.6), -9.2, 9.2, 9, 47)); P.part("inner", box(ZA(872), ZA(873.2), -9.2, 9.2, 13, 45))
    for s in (-1, 1): P.part("inner", box(ZA(742.5), ZA(873.5), *side(s, 8.7, 9.3), 13, 46))


def guard(P):
    fl = lambda q, w, b=.7: P.part("guard", body(pts(q, 0, 3), -w, w, b))
    fl([(706, 204), (706, 210.6, 1), (870, 202.8, 2), (870, 196)], 11.2); fl([(866, 197), (868, 202.2), (934, 200, 2), (936, 194)], 8.6); fl([(566, 218), (569, 226.2, 1), (600, 218.6), (704, 211.8), (704, 205), (600, 212)], 8.4)
    P.part("screw", vertical([(YA(922, 201.4), circ(0, ZA(918), 3.6, 18)), (YA(922, 200.6), circ(0, ZA(918), 4.4, 18)), (YA(922, 196), circ(0, ZA(918), 4.4, 18))]))
    g = O.smooth([(598, 217), (600.5, 222), (603.5, 230), (604.6, 238), (605.6, 246), (609.5, 253), (616.5, 258.8), (627, 262.6), (642, 264.4), (658, 264), (671, 261), (681, 255.4), (688, 246), (691.4, 235), (693.6, 226), (697.6, 219), (700.6, 211)], 4)
    p = np.array(g); q = np.gradient(p, axis=0); n = np.stack([-q[:, 1], q[:, 0]], -1) / np.linalg.norm(q, axis=1)[:, None]
    P.part("guard", body([tuple(u) for u in np.vstack([p + n * 1.35, (p - n * 1.35)[::-1]])], -5.6, 5.6, .8, 2))
    fl([(598, 214), (598, 222), (601, 226), (606, 221.4), (614, 217.6), (624, 214)], 5.4, .5); fl([(676, 209), (688, 217), (692.4, 230), (698, 219), (701, 208)], 5.4, .5)
    P.part("trigger", body(soft([(640, 208), (651, 208), (647.4, 215), (641.6, 222.4), (639, 230), (638.8, 238), (640.6, 246), (644.4, 253.4), (646.6, 257.6), (643.6, 259), (639, 253.4), (635.6, 246), (634, 236), (634.4, 227), (637, 219)], .4, 2, 3), -3.7, 3.7, .9, 2))


def bolt(P):
    z1 = FACE; zc = ZA(690)
    P.part("bolt", turn_z([(ZA(667), 8.9), (ZA(745), 8.9), (z1 - 11, 8.9), (z1 - 10.6, 8.5), (z1 - 9.6, 8.5), (z1 - 9.2, 8.9), (z1 - .8, 8.9), (z1, 8.2)], 40, 0, AX), turn_z([(z1 - 1.8, 6.2), (z1 + 2, 6.2)], 24, 0, AX), turn_z([(z1 - 6, 1.1), (z1 + 2, 1.1)], 10, 0, AX))
    for s in (-1, 1): P.part("bolt", body(round_poly([(z1 - 9.4, AX + s * 6), (z1 - .4, AX + s * 6), (z1 - .4, AX + s * 13.4), (z1 - 9.4, AX + s * 13.4)], [0, 0, .8, .8], 3), -5.2, 5.2, .8))
    P.part("bolt", body([(ZA(700), AX - 12.2), (ZA(714), AX - 12.2), (ZA(714), AX - 7), (ZA(700), AX - 7)], -4.6, 4.6, .7))
    P.part("handle", turn_z([(ZA(667.6), 10.4), (ZA(668.6), 11.3), (ZA(673), 11.3), (ZA(674), 10.6), (ZA(686), 10.6), (ZA(689), 9.4)], 40, 0, AX))
    m = ZA(679.6)
    el = lambda x, y, z, ry, rz, e=2.0: (x, [(z + rz * math.copysign(abs(math.cos(t)) ** (2 / e), math.cos(t)), y + ry * math.copysign(abs(math.sin(t)) ** (2 / e), math.sin(t))) for t in np.linspace(0, 2 * math.pi, 29)[:-1]])
    P.part("handle", across([el(3, 55.4, m, 8.2, 6.6, 4), el(13.5, 55.4, m, 7.6, 6.5, 4), el(17.5, 54.6, m, 7.2, 6.2, 3.4), el(21.5, 52.4, m - .1, 7.0, 5.7, 2.6), el(25.5, 49.0, m - .4, 7.2, 5.2, 2.2), el(29.5, 44.6, m - .8, 7.8, 4.9), el(33.5, 39.6, m - 1.3, 8.4, 4.7), el(37.5, 34.4, m - 1.9, 8.2, 4.6), el(41, 30, m - 2.5, 6.4, 4.4)]))
    kx, ky, kz = KNOB; r = 10.3
    P.part("handle", across([(kx + r * math.sin(t), circ(kz, ky, max(r * math.cos(t), .8), 30)) for t in np.radians(np.linspace(-85, 85, 21))]))


def sleeve(P):
    """Bolt sleeve with the safety (turned to the left: ready to fire), cocking piece, extractor."""
    fl = lambda z, k=0.0: (z, oval(AX + 14.6 - k, AX - 10.6 + k, 14.8 - k, 44, 2.25, .06))
    P.part("sleeve", along([fl(ZA(661), .8), fl(ZA(662)), fl(ZA(666.2)), fl(ZA(667.2), .8)]))
    P.part("sleeve", turn_z([(ZA(643), 9.3), (ZA(644), 10.0), (ZA(662), 10.6)], 38, 0, AX))
    P.part("sleeve", along([(ZA(644.6), arch(5.9, AX + 15.6, AX + 3, 20)), (ZA(645.6), arch(6.6, AX + 16.3, AX + 3, 20)), (ZA(664), arch(6.6, AX + 16.3, AX + 3, 20))])); P.part("sleeve", body(pts([(646, 128), (646, 117, 2), (662, 115), (662, 130)], 0, 3), -13.6, -3, 1.4, 2))
    ys = AX + 11.4
    P.part("safety", turn_z([(ZA(620.6), 3.2), (ZA(621.4), 4.3), (ZA(627), 4.3), (ZA(628), 3.8), (ZA(631), 3.8), (ZA(632), 4.4), (ZA(645.4), 4.4)], 24, 0, ys))
    w = [(1.5, ys + 4.0), (-3.5, ys + 5.9), (-9, ys + 5.7), (-14, ys + 3.8), (-19.4, ys + .4)]
    p = np.array(SH_smooth(w)); q = np.gradient(p, axis=0); n = np.stack([-q[:, 1], q[:, 0]], -1) / np.linalg.norm(q, axis=1)[:, None]; th = np.linspace(1.9, 1.25, len(p))[:, None]
    s = [tuple(u) for u in np.vstack([p + n * th, (p - n * th)[::-1]])]
    P.part("safety", along([(ZA(622.4), SH.inset(ccw(s), .5)), (ZA(623.2), s), (ZA(643.4), s), (ZA(644.2), SH.inset(ccw(s), .5))]), vertical([(40, q := circ(-7.4, ZA(622), 2.6, 18)), (90, q)]))
    P.part("safety", *[body(pts([(622.6, 112), (622.6, 103.4, 2), (632, 102.4, 2), (634, 107, 1), (634, 114)], 0, 3), -4.4, 4.0, .8, 2)])
    P.part("cocking", turn_z([(ZA(609.6), 4.2), (ZA(610.2), 5.8), (ZA(612), 6.5), (ZA(615.6), 6.5), (ZA(616.6), 5.8), (ZA(617.8), 5.8), (ZA(618.8), 7.3), (ZA(631), 7.3), (ZA(631.6), 6.7), (ZA(633), 6.7), (ZA(633.6), 7.3), (ZA(644), 7.3)], 36, 0, AX))
    P.part("cocking", turn_z([(ZA(608.9), 1.6), (ZA(610.4), 1.6)], 12, 0, AX)); P.part("cocking", body(pts([(616, 134), (616, 141.4, 1.4), (662, 141.4), (662, 134)], 0, 3), -3.9, 3.9, .7))
    # extractor: a long spring at the right of the bolt, which it does not follow round
    ar = lambda r0, r1, a, n=9, m=.40: [(r1 * math.cos(t), AX + r1 * math.sin(t)) for t in np.linspace(m - a, m + a, n)] + [(r0 * math.cos(t), AX + r0 * math.sin(t)) for t in np.linspace(m + a, m - a, n)]
    E = [(ZA(750), 9.0, 9.7, .20), (ZA(753), 8.9, 10.4, .34), (ZA(790), 8.9, 10.9, .42), (ZA(838), 8.9, 11.0, .44), (ZA(842), 8.9, 11.6, .46), (FACE - 5, 8.9, 11.9, .46), (FACE + 1.4, 8.9, 11.2, .42)]
    P.part("extractor", along([(z, ar(a, b, c)) for z, a, b, c in E])); P.part("extractor", along([(ZA(812), q := ar(8.95, 10.0, 1.0, 21)), (ZA(824), q)]))


def SH_smooth(q, k=5):
    import cast
    return [tuple(u) for u in cast.smooth(q, k)]


def cartridge(P, y, x, z0, a, b, n=22):
    """7.92 x 57: case and bullet as parts a and b."""
    P.part(a, turn_z([(z0, 5.3), (z0 + .3, 5.95), (z0 + 1.3, 5.95), (z0 + 1.6, 5.2), (z0 + 2.6, 5.2), (z0 + 3.6, 5.95), (z0 + 46, 5.46), (z0 + 49.2, 4.62), (z0 + 57, 4.55)], n, x, y), turn_z([(z0 - 1, 2.6), (z0 + .25, 2.6)], 14, x, y))
    P.part(b, turn_z([(z0 + 52, 4.1), (z0 + 59, 4.1), (z0 + 64, 3.85), (z0 + 70, 3.05), (z0 + 75, 2.0), (z0 + 79, .95), (z0 + 80.5, .3)], n - 4, x, y))


TOP, PITCH, ZR = 45.6, 11.4, -163.4                                      # the uppermost round in the magazine, the way to the next, the rounds' rear end


def rounds(P):
    cartridge(P, TOP, 0, ZR, "case", "bullet", 26)
    for i in range(1, 5): cartridge(P, TOP - PITCH * i, 0, ZR, "case_stack", "bullet_stack", 18)
    # the clip: a channel of sheet round the rims
    c = TOP - PITCH * 2; h = 27.0
    P.part("clip", vertical([(c - h, q := round_poly([(-7.0, ZR + 3.6), (-7.0, ZR - 1.7), (7.0, ZR - 1.7), (7.0, ZR + 3.6), (5.6, ZR + 3.6), (5.6, ZR + 2.2), (6.15, ZR + 2.2), (6.15, ZR - .75), (-6.15, ZR - .75), (-6.15, ZR + 2.2), (-5.6, ZR + 2.2), (-5.6, ZR + 3.6)], [.4, .8, .8, .4, 0, 0, 0, 0, 0, 0, 0, 0], 2)), (c + h, q)]),
           *[box(ZR + .1, ZR + 1.7, -10, 10, c + PITCH * i - 2.4, c + PITCH * i + 2.3) for i in (-1, 0, 1)])
    P.part("clip", vertical([(c + h - 6, q := [(-2.4, ZR - 1.5), (2.4, ZR - 1.5), (2.4, ZR - 2.3), (-2.4, ZR - 2.3)]), (c + h - 1, q)]))


# --------------------------------------------------------------------------- barrel, bands, sights

def front(P):
    r = lambda X, y: (_ba(X) - y) * K
    zr1 = ZA(941)
    P.part("barrel", turn_z([(zr1 - 1, 14.4), (ZA(951), 14.4), (ZA(953), 12.8), (ZA(1000), 12.6), (ZA(1024), 12.4)], 44, 0, AX)); P.part("barrel", turn_z([(ZA(1172), 13.4), (ZA(1173), 14.2), (ZA(1178), 14.2), (ZA(1179), 13.4)], 40, 0, AX))
    P.part("barrel", turn_z([(ZA(1168), 9.6), (ZA(1300), 9.0), (ZA(1480), 8.4), (ZA(1700), 7.8), (ZA(1804), 7.8), (ZA(1824), 7.8), (ZA(1825.2), 7.1), (MUZ, 5.6)], 40, 0, AX), turn_z([(MUZ - 40, 3.95), (MUZ - 1.2, 3.95), (MUZ + 1, 5.2)], 26, 0, AX))
    # rear band with its ridge, and the loop for the sling at the left
    b = lambda X, k: (ZA(X), whole(1455 + (X - 1455) * .4, k))
    P.part("bands", along([b(1446, .3), b(1447, 1.2), b(1458, 1.3), b(1459.4, .8), b(1461, .8), b(1462.4, 1.3), b(1476, 1.2), b(1477, .4)]), turn_z([(ZA(1440), 9.4), (ZA(1480), 9.4)], 30, 0, AX))
    w = ST_W(1460) + 1; z0, z1 = ZA(1449), ZA(1474); y0, y1 = 57.0, 38.0
    P.part("bands", tube([(-w + 1, y0 + 3, z0 + 3), (-w - 3.2, y0 + 1.6, z0 + 3), (-w - 4.6, y0 - 2, z0 + 3), (-w - 4.6, y1 + 2, z0 + 3), (-w - 3.2, y1 - 1.6, z0 + 3), (-w + 1, y1 - 3, z0 + 3)], 1.9, 10)); P.part("bands", tube([(-w + 1, y0 + 3, z1 - 3), (-w - 3.2, y0 + 1.6, z1 - 3), (-w - 4.6, y0 - 2, z1 - 3), (-w - 4.6, y1 + 2, z1 - 3), (-w - 3.2, y1 - 1.6, z1 - 3), (-w + 1, y1 - 3, z1 - 3)], 1.9, 10))
    P.part("bands", body([(z0 + 2, y1 + .4), (z1 - 2, y1 + .4), (z1 - 2, y0 - .4), (z0 + 2, y0 - .4)], -w - 6.2, -w - 3.2, .8))
    P.part("bands", body(capsule(ZA(1474), ZA(1614), YA(1540, 141.1), 5.0, 6), 13.9, ST_W(1540) + .5, .5))
    # front band, open at top and bottom, over the end cap
    yt, yb = YA(1640, 108.6), YA(1640, 170.4)
    h = lambda X, k: (ZA(X), SH.inset(ccw(oval(yt, yb, 16.4, 48, 2.25)), k))
    up = pts([(1624.5, 90), (1624.5, 124, 1), (1629, 132.4, 5), (1649, 132.4, 5), (1654, 124, 1), (1654, 90)], 0, 5); dn = pts([(1625, 190), (1627, 158), (1631, 150.6, 5), (1649, 150.6, 5), (1654, 158), (1654, 190)], 0, 5)
    P.part("bands", along([h(1600.5, .9), h(1602, 0), h(1677.6, 0), h(1679, .9)]), turn_z([(ZA(1590), 8.6), (ZA(1690), 8.6)], 30, 0, AX), along([h(1590, 1.6), h(1690, 1.6)]), across([(-40, up), (40, up)]), across([(-40, dn), (40, dn)]))
    P.part("cap", along([h(1603, 1.7), h(1678.6, 1.7), h(1680, 2.8)]), turn_z([(ZA(1590), 8.5), (ZA(1690), 8.5)], 30, 0, AX), box(ZA(1590), ZA(1672), -8.5, 8.5, AX, 90))
    z, y = A((1613.5, 140)); P.part("screw", across([(14, circ(z, y, 2.6, 18)), (16.7, circ(z, y, 2.6, 18)), (17.4, circ(z, y, 1.9, 18))]))
    # bayonet bar, cleaning rod
    P.part("lug", body(pts([(1670, 134.4), (1744, 134.4, 1), (1745, 142), (1749, 142.6, 1), (1749, 153, 2), (1670, 153)], 0, 3), -5.4, 5.4, .7), *[box(ZA(1682), ZA(1760), *side(s, 3.0, 9), YA(1720, 143.6), YA(1720, 140.4)) for s in (-1, 1)], turn_z([(ZA(1660), 2.7), (ZA(1760), 2.7)], 18, 0, AX - 20.4))
    P.part("rod", turn_z([(ZA(1670), 2.35), (ZA(1750), 2.35), (ZA(1751), 2.35), (ZA(1754), 2.9), (ZA(1786), 2.9), (ZA(1789), 2.2)], 18, 0, AX - 20.4), box(ZA(1758), ZA(1780), -.9, .9, 20, 50))


def rear_sight(P):
    P.part("rsight", turn_z([(ZA(1021.5), 12.9), (ZA(1022.4), 13.6), (ZA(1032), 13.6), (ZA(1033), 13.0), (ZA(1166), 13.0), (ZA(1169.6), 12.6)], 44, 0, AX))
    P.part("rsight", body(pts([(1023, 118), (1023, 103, 1.2), (1032.6, 102.4, .6), (1034, 106), (1060, 105.6), (1085, 104.6), (1105, 103.8), (1122, 103.6), (1138, 103.8), (1148, 104), (1150, 118)], 0, 3), -7.8, 7.8, .5), across([(-4.2, q := pts([(1036, 101), (1036, 107), (1144, 107), (1144, 90)], 0)), (4.2, q)]))
    for s in (-1, 1):
        P.part("rsight", body(pts([(1143, 118), (1146, 110, 8), (1150.6, 103.5, 4), (1152.6, 99.1, 4), (1158, 96.7, 6), (1164, 98.5, 5), (1168.4, 104.5, 4), (1169, 118)], 0, 4), *side(s, 6.3, 9.4), .5)); P.part("screw", across(sorted([(s * 9.0, circ(*A((1159.6, 102.9)), 2.7, 18)), (s * 10.0, circ(*A((1159.6, 102.9)), 2.7, 18)), (s * 10.4, circ(*A((1159.6, 102.9)), 2.0, 18))])))
    # leaf with its notch, slide
    zr, zf = ZA(1030.5), ZA(1163); yr, yf = SIGHT - 3.0, SIGHT - 5.4
    v = across([(-2, q := [(-60, 0), (-59, 0), (-59, 1), (-60, 1)]), (2, q)])
    notch = along([(zr - 4, q := [(-.12, SIGHT - 2.3), (.12, SIGHT - 2.3), (2.7, SIGHT + .8), (-2.7, SIGHT + .8)]), (zr + 9, q)])
    P.part("rsight", body([(zr + .6, yr - 2.4), (zf - 3, yf - 2.6), (zf + 2, yf - 1.6), (zf + 2, yf + .6), (zf - 3, yf + .6), (zr + 5.4, yr)], -5.9, 5.9, .35), *[box(z, z + .55, 3.0 if i % 2 else 1.6, 5.2, 0, 90) + "" for i, z in ()])
    P.part("rsight", body(round_poly([(zr, yr - 1.6), (zr + 5.6, yr - 1.6), (zr + 5.6, yr + .2), (zr + 4.0, SIGHT - .4), (zr + 1.0, SIGHT - .4)], [.3, 0, .3, .2, .3], 2), -6.4, 6.4, .25), notch)
    P.part("rsight", across([(-5.9, q := circ(*A((1159.6, 102.9)), 2.9, 18)), (5.9, q)]))
    zs0, zs1 = ZA(1041), ZA(1055.5)
    P.part("rsight", body(round_poly([(zs0, yr - 4.4), (zs1, yr - 4.6), (zs1, yr + .3), (zs0, yr + .45)], .3, 2), -7.8, 7.8, .5), body([(zs0 - 2, yr - 2.6), (zs1 + 2, yr - 2.9), (zs1 + 2, yr - .1), (zs0 - 2, yr + .02)], -5.95, 5.95, 0))
    for s in (-1, 1):
        kn = [(zs0 + 1.2 + (zs1 - zs0 - 2.4) * i / 12, yr + 1.2 - (.45 if i % 2 else 0)) for i in range(13)]
        P.part("rsight", body([(zs0 + .8, yr - 4.6), (zs1 - .8, yr - 4.8)] + kn[::-1], *side(s, 7.2, 10.2), .35))


def front_sight(P):
    P.part("fsight", turn_z([(ZA(1763.5), 7.8), (ZA(1764.6), 8.7), (ZA(1802), 8.7), (ZA(1803), 7.9)], 40, 0, AX))
    P.part("fsight", body(pts([(1767, 115), (1767, 107.6, .6), (1780, 99.4, 3), (1788, 97.4, 1), (1801.4, 97.4, 1.4), (1801.4, 115)], 0, 3), -4.6, 4.6, .5), box(ZA(1786), ZA(1800), -3.0, 3.0, SIGHT - 5.2, 90))
    a, b = ZA(1781), ZA(1797.6); y0 = SIGHT - 6.2
    P.part("fsight", body([(a, y0), (b, y0), (b, y0 + 2.6), (a, y0 + 2.6)], -5.4, 5.4, .4))
    # the post: a roof with a narrow ridge; slimmer than the real one, whose foot filled the notch
    P.part("fsight", along([(a + 1.4, q := [(-1.4, y0 + 1.6), (1.4, y0 + 1.6), (1.35, y0 + 2.8), (1.05, SIGHT), (-1.05, SIGHT), (-1.35, y0 + 2.8)]), (b - .6, q)]))
    P.part("screw", along([(b - 1, circ(0, y0 - .2, 1.5, 12)), (b + .8, circ(0, y0 - .2, 1.5, 12))]))


# --------------------------------------------------------------------------- telescope (zf)

FWD = 28.0                                                               # the telescope stands this much further forward in its rings than on the photo: its eyepiece filled the player's view (real 0)
AZ = AX + 55.0                                                           # the telescope's axis


def telescope(P):
    """Four-power telescope in two high mounts, from the photo on the page (1.5 mm to the pixel) and Wikimedia Commons' K98k_con_mirino.jpg. The raised bolt handle passes under its rear end with half a millimetre to spare."""
    t = lambda name, q, *cut, n=44: P.part(name, turn_z([(z + FWD, r) for z, r in q] if name != "mount" else q, n, 0, AZ), *cut)
    t("scope", [(-292, 16.6), (-291, 18.0), (-289.6, 18.5), (-262, 18.7), (-256, 18.0), (-241, 13.4), (-238, 13.0), (-60, 13.0), (-49, 13.0), (-46, 13.4), (-32, 18.4), (-28, 19.0), (14.6, 19.0), (16, 18.4)], turn_z([(-296 + FWD, 16.0), (-286 + FWD, 15.2)], 36, 0, AZ), turn_z([(4 + FWD, 16.4), (18 + FWD, 17.4)], 36, 0, AZ))
    t("scope", [(-287.5, 18.4), (-286.8, 19.2), (-279, 19.2), (-278.3, 18.4)]); t("scope", [(6, 18.8), (6.6, 19.5), (11.6, 19.5), (12.2, 18.8)])
    t("lens", [(-287.6, 15.6), (-286.4, 15.6)], n=32); t("lens", [(4.4, 16.8), (5.6, 16.8)], n=32)
    m = -146.0 + FWD
    q = round_poly([(-11.4, -12), (11.4, -12), (11.4, 12), (-11.4, 12)], 3, 4)
    P.part("scope", vertical([(AZ + 6, [(x * .96, m + z * .96) for x, z in q]), (AZ + 14.6, [(x, m + z) for x, z in q]), (AZ + 15.4, [(x * .95, m + z * .95) for x, z in q])]))
    kn = lambda r, d=.5: [((r - (d if j % 2 else 0)) * math.cos(math.pi * j / 26), m + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / 26)) for j in range(52)]
    P.part("scope", vertical([(AZ + 14, circ(0, m, 11.8, 36)), (AZ + 18.6, circ(0, m, 11.8, 36)), (AZ + 19.2, circ(0, m, 11.2, 36))])); P.part("scope", vertical([(AZ + 18, kn(10.4)), (AZ + 23.6, kn(10.4)), (AZ + 24.4, kn(9.6))])); P.part("screw", vertical([(AZ + 23, circ(0, m, 3.4, 18)), (AZ + 25.2, circ(0, m, 3.4, 18)), (AZ + 25.6, circ(0, m, 2.8, 18))]), box(m - .5, m + .5, -5, 5, AZ + 24.9, 200))
    P.part("scope", body(round_poly([(m - 16, AZ + 14.6), (m - 9, AZ + 14.6), (m - 9, AZ + 19), (m - 16, AZ + 19)], .8, 2), -3, 3, .5))
    for z0, z1 in ((-73, -55), (-204, -188)):
        c = (z0 + z1) / 2
        t("mount", [(z0, 15.6), (z0 + .9, 16.6), (z1 - .9, 16.6), (z1, 15.6)], turn_z([(z0 - 2, 12.8), (z1 + 2, 12.8)], 36, 0, AZ))
        P.part("mount", body(round_poly([(c - 6, AZ - 3), (c + 6, AZ - 3), (c + 6, AZ + 3), (c - 6, AZ + 3)], 1, 2), 13, 20.4, .6), box(c - 9, c + 9, 10, 30, AZ - .4, AZ + .4)); P.part("mount", body(round_poly([(c - 6, AZ - 3), (c + 6, AZ - 3), (c + 6, AZ + 3), (c - 6, AZ + 3)], 1, 2), -20.4, -13, .6), box(c - 9, c + 9, -30, -10, AZ - .4, AZ + .4))
        for s in (-1, 1): P.part("screw", vertical([(AZ - 4.4, circ(s * 17.6, c, 2.2, 14)), (AZ + 3.8, circ(s * 17.6, c, 2.2, 14)), (AZ + 4.4, circ(s * 17.6, c, 1.6, 14))]))
    rq = lambda w, z0, z1, r: round_poly([(-w, z0), (w, z0), (w, z1), (-w, z1)], r, 4)
    # front: a round foot turned into its base on the ring
    P.part("mount", vertical([(AX + 12, rq(13.2, -79, -45, 3)), (AX + 20.4, rq(13.2, -79, -45, 3)), (AX + 21.4, rq(12.4, -78.2, -45.8, 2.6))]), turn_z([(-90, 17.75), (-30, 17.75)], 60, 0, AX)); P.part("mount", vertical([(AX + 21, circ(0, -64, 12.2, 36)), (AX + 24.6, circ(0, -64, 12.2, 36)), (AX + 26, circ(0, -64, 10.6, 36)), (AX + 34, circ(0, -64, 9.0, 36)), (AX + 43, circ(0, -64, 9.6, 36))]), turn_z([(-90, 13.4), (-30, 13.4)], 36, 0, AZ))
    # rear: a claw between two screws, on the bridge
    P.part("mount", vertical([(AX + 9, rq(13.6, -210, -180.5, 2.4)), (AX + 18.4, rq(13.6, -210, -180.5, 2.4)), (AX + 19.2, rq(12.9, -209.3, -181.2, 2))]), box(-230, -170, -8.4, 8.4, 40, AX + 12.6)); P.part("mount", vertical([(AX + 19, rq(8.6, -205, -187, 2.6)), (AX + 26, rq(6.6, -203, -189, 2.4)), (AX + 36, rq(6.6, -203, -189, 2.4)), (AX + 43, rq(9.4, -203.5, -188.5, 2.4))]), turn_z([(-230, 13.4), (-170, 13.4)], 36, 0, AZ))
    for s in (-1, 1): P.part("screw", across(sorted([(s * 13, circ(-195.4, AX + 15, 4.2, 20)), (s * 17.4, circ(-195.4, AX + 15, 4.2, 20)), (s * 18, circ(-195.4, AX + 15, 3.5, 20))])), box(-201, -190, *side(s, 17, 19), AX + 14.5, AX + 15.5))
    P.part("mount", body(round_poly([(-203, AX + 22), (-197, AX + 22), (-193, AX + 36), (-198, AX + 38)], 1.4, 3), 8.4, 11.4, .6)); P.part("screw", across([(6, circ(-200, AX + 25, 3.0, 16)), (12.4, circ(-200, AX + 25, 3.0, 16)), (12.9, circ(-200, AX + 25, 2.4, 16))]))


def script():
    P = Script()
    stock(P); receiver(P); guard(P); bolt(P); sleeve(P); rounds(P); front(P); rear_sight(P); front_sight(P)
    if ZF: telescope(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("k98_%s%s.glb" % (VAR, "" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- the carried model: closed simple solids

def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (16, 10, 6, 4)[k]; b_ = .5 if k == 0 and not ZF else 0; m = (13, 9, 6, 4)[k]
    S = ([103, 200, 330, 412, 432, 446, 458, 474, 490, 510, 534, 562, 600, 640, 676, 690, 900, 1180, 1446], [84, 412, 446, 474, 512, 562, 640, 690, 1000, 1446], [84, 420, 470, 560, 690, 1446], [84, 420, 480, 690, 1602])[k]
    s = lambda X: (ZA(X), oval(ST_T(X) if X > 100 else YA(100, 200), ST_B(X) if X > 134 else YA(100, 391), ST_W(X), n, 2.4 + 2.2 * min(max((X - 610) / 90, 0), 1), 0, 2.4))
    cut = [across([(16.5, q := pts([(640, 160, 8), (648, 153, 8), (710, 153, 8), (718, 160, 8), (716, 202, 8), (642, 202, 8)], 0, 1)), (40, q)])] if k == 0 else []
    P.part("wood_stock", along([s(X) for X in S]), *cut)
    if k < 3: P.part("wood_stock", along([s(1470 if k < 2 else 1440), s(1605)]))
    h = lambda X: (ZA(X), over(HG_T(X), WOOD - 2, ST_W(X) - .2, (10, 6, 4, 2)[k]))
    P.part("wood_hguard", along([h(X) for X in ((1180, 1300, 1450) if k == 0 else (1180, 1450))]))
    # steel
    r = lambda X, k_: (ZA(X), whole(1455 + (X - 1455) * .4, k_, (12, 6, 4, 3)[k]))
    if k < 2: P.part("bands", along([r(1446, 1.2), r(1477, 1.2)]))
    yt, yb = YA(1640, 108.6), YA(1640, 170.4); hb = lambda X: (ZA(X), oval(yt, yb, 16.4, m, 2.25))
    if k < 2:
        P.part("bands", along([hb(1601), hb(1625)])); P.part("bands", along([hb(1653), hb(1680)])); P.part("bands", along([(z, oval(yt - 1.7 - 9, yb + 9, 16.2, m, 3)) for z in (ZA(1620), ZA(1660))])); P.part("cap", along([(z, oval(yt - 2.2, yb + 2, 14.4, m, 2.25)) for z in (ZA(1605), ZA(1677))]))
    else: P.part("bands", along([hb(1601), hb(1680)]))
    P.part("barrel", turn_z([(ZA(941), 13.2), (ZA(1040), 12.6), (ZA(1172), 12.6), (ZA(1180), 9.6), (ZA(1600), 8.2), (ZA(1800), 7.8), (MUZ, 7.8)] if k < 2 else [(ZA(941), 12), (ZA(1180), 12), (MUZ, 8)], m, 0, AX), *([turn_z([(MUZ - 12, 3.95), (MUZ + 1, 3.95)], 10, 0, AX)] if k == 0 else []))
    P.part("receiver", turn_z([(ZA(873), 17.8), (ZA(941.5), 17.8)], (24, 12, 7, 5)[k], 0, AX))
    low = lambda z, yt_: (z, [(x, AX + (y - AX) * (yt_ - AX) / 15.7 if y > AX else y) for x, y in arch(15.7, AX + 15.7, 46, (14, 8, 5, 4)[k])])
    P.part("receiver", along([low(ZA(680), YA(700, 109.6)), low(ZA(742), YA(700, 109.6))]))
    if k == 0: P.part("receiver", along([low(ZA(725), YA(730, 105.6)), low(ZA(742), YA(730, 105.6))])); P.part("receiver", body(pts([(677, 141), (677, 122), (721, 122), (724, 110), (742, 111), (746, 141)]), -21, -14.4, .5))
    if k < 2:
        P.part("bolt", turn_z([(ZA(667), 8.9), (ZA(875), 8.9)], (16, 8)[k], 0, AX)); P.part("receiver", body(pts([(742, 140), (742, 132), (793, 132), (797, 118), (874, 118), (874, 140)]) if k == 0 else pts([(742, 140), (742, 126), (874, 118), (874, 140)]), -13.2, -8.6, 0)); P.part("receiver", box(ZA(742), ZA(874), 8.8, 16.0, 48, 54.6))
        P.part("cocking", turn_z([(ZA(610), 6.3), (ZA(655), 7.4)], (14, 8)[k], 0, AX)); P.part("sleeve", body(pts([(642, 124), (642, 105), (662, 105), (662, 124)]), -6.4, 6.4, b_)); P.part("sleeve", along([(z, oval(AX + 14.4, AX - 9, 14.4, (18, 9)[k], 2.2)) for z in (ZA(652), ZA(668))]))
        P.part("safety", body(pts([(622, 121), (622, 103), (645, 103), (645, 121)]), -4.0, 4.0, b_)); P.part("safety", across([(-19.4, [(ZA(623), AX + 11), (ZA(643), AX + 11), (ZA(643), AX + 13), (ZA(623), AX + 13)]), (-4, [(ZA(623), AX + 13), (ZA(643), AX + 13), (ZA(643), AX + 18), (ZA(623), AX + 18)])]))
    else: P.part("cocking", turn_z([(ZA(612), 8), (ZA(690), 9)], m, 0, AX + 2))
    if k < 3:
        mz = ZA(679.6); c = (12, 7, 4)[k]
        P.part("handle", across([(5, circ(mz, 55, 6.8, c)), (17, circ(mz, 54.4, 6.2, c)), (25.5, circ(mz, 49, 5.0, c, .5, 6.6)), (40, circ(mz - 2, 31, 4.4, c, .5, 6.6))] if k == 0 else [(5, circ(mz, 55, 6.4, c)), (20, circ(mz, 53, 5.6, c)), (40, circ(mz - 2, 31, 4.4, c, .5, 6.4))]))
        kx, ky, kz = KNOB; P.part("handle", across([(kx + 10.2 * math.sin(t), circ(kz, ky, max(10.2 * math.cos(t), 2), (16, 8, 5)[k])) for t in np.radians(np.linspace(-78, 78, (9, 5, 3)[k]))]))
        g = [(598, 212), (604, 238), (609, 253), (627, 263.6), (658, 265), (681, 256.6), (692, 236), (700, 210)]; i = [(612, 212), (607.6, 236), (613, 250), (629, 260), (657, 261), (678, 252.6), (687.6, 235), (686, 210)]
        if k == 2: g, i = [g[0], g[2], g[4], g[7]], [i[0], i[2], i[4], i[7]]
        P.part("guard", body(pts(g), -5.4, 5.4, 0), across([(-9, q := [(z, y + (9 if j in (0, len(i) - 1) else 0)) for j, (z, y) in enumerate(pts(i))]), (9, q)]))
        P.part("rsight", body(pts([(1024, 118), (1024, 103), (1036, 94), (1150, 100), (1156, 96), (1164, 97), (1169, 118)]) if k < 2 else pts([(1024, 118), (1034, 94), (1162, 92), (1169, 118)]), -7.8, 7.8, b_))
        P.part("fsight", body(pts([(1766, 114), (1782, 99), (1786, 91.4), (1796, 91.4), (1802, 99), (1802, 114)]) if k < 2 else pts([(1766, 114), (1786, 91.4), (1802, 114)]), -3.4, 3.4, b_))
        P.part("lug", body(pts([(1676, 134.4), (1747, 134.4), (1747, 153), (1676, 153)]), -5.2, 5.2, b_))
    if k < 2:
        P.part("trigger", body(pts([(640, 208), (650, 208), (640, 228), (640.4, 244), (646.4, 257.6), (643, 259), (634.6, 244), (634.4, 227)] if k == 0 else [(640, 208), (650, 208), (639.6, 236), (645, 258), (634.4, 236)]), -3.4, 3.4, 0)); P.part("rod", turn_z([(ZA(1676), 2.6), (ZA(1789), 2.8)], (8, 4)[k], 0, AX - 20.4)); P.part("guard", body(pts([(702, 204), (702, 211.4), (872, 202.8), (934, 200), (934, 194)]), -10.4, 10.4, 0))
    if k == 0:
        P.part("fsight", turn_z([(ZA(1764), 8.7), (ZA(1803), 8.7)], 16, 0, AX)); w = ST_W(1460) + 1; P.part("bands", body(pts([(1451, 129), (1472, 129), (1472, 157), (1451, 157)]), -w - 6, -w + 2, 1.2)); P.part("bands", body(capsule(ZA(1474), ZA(1612), YA(1540, 141.1), 5.0, 3), 13, ST_W(1540) + .7, 0))
        P.part("bplate", along([(ZA(X), oval(YA(X, a), YA(X, b), w_, 20, 2.5, .08)) for X, a, b, w_ in ((81.6, 226, 345, 14), (85, 206.5, 380, 19.6), (96, 198.8, 395.6, 21.2), (112, 196.4, 392.6, 21.3))]))
        z, y = A((286, 241)); P.part("disc", across([(-20.8, circ(z, y, 13, 16)), (20.8, circ(z, y, 13, 16))]), across([(-30, circ(z, y, 5, 8)), (30, circ(z, y, 5, 8))]))
    if ZF:
        q = [(-292, 18.4), (-259, 18.6), (-240, 13), (-47, 13), (-30, 19), (16, 19)]; P.part("scope", turn_z([(z + FWD, r_) for z, r_ in (q if k < 2 else [(-292, 18), (-240, 14), (-47, 14), (16, 19)] if k == 2 else [(-292, 16), (16, 17)])], (18, 10, 6, 4)[k], 0, AZ))
        if k < 3:
            P.part("mount", body([(-79, AX + 12), (-45, AX + 12), (-46, AX + 21), (-55, AX + 25), (-55, AZ - 8), (-73, AZ - 8), (-73, AX + 25), (-78, AX + 21)] if k < 2 else [(-76, AX + 12), (-48, AX + 12), (-55, AZ - 8), (-73, AZ - 8)], -10.5, 10.5, b_)); P.part("mount", body([(-210, AX + 9), (-181, AX + 9), (-182, AX + 19), (-189, AX + 22), (-188, AZ - 8), (-204, AZ - 8), (-203, AX + 22), (-209, AX + 19)] if k < 2 else [(-208, AX + 9), (-183, AX + 9), (-188, AZ - 8), (-204, AZ - 8)], -9, 9, b_))
        else: P.part("mount", box(-204, -190, -7, 7, AX + 10, AZ - 4)); P.part("mount", box(-72, -56, -8, 8, AX + 10, AZ - 4))
        if k < 2:
            for a, b in ((-73, -55), (-204, -188)): P.part("mount", turn_z([(a, 16.4), (b, 16.4)], (16, 9)[k], 0, AZ))
            P.part("scope", body([(z + FWD, y) for z, y in ((-158, AZ), (-134, AZ), (-134, AZ + 15), (-158, AZ + 15))], -11.4, 11.4, b_)); P.part("scope", vertical([(AZ + 14, circ(0, -146 + FWD, 10.8, (12, 7)[k])), (AZ + 24.4, circ(0, -146 + FWD, 10.2, (12, 7)[k]))]))
        if k == 0: P.part("lens", turn_z([(-292.5 + FWD, 15.4), (-290 + FWD, 15.4)], 14, 0, AZ)); P.part("lens", turn_z([(14 + FWD, 16.6), (16.5 + FWD, 16.6)], 14, 0, AZ))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Blued steel worn at the edges, bolt and butt plate bare, laminated beech: the plies lie upright, so they show as bands where the stock curves."""
    import surf as SF
    import surface_maps
    import sculta as SC
    import woods as WD
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T
    mm = lambda v: v * 1e3
    wood, dark, lens = is_("wood_stock", "wood_hguard"), is_("inner"), is_("lens")
    case, bul = is_("case", "case_stack"), is_("bullet", "bullet_stack")
    fpv = "sleeve" in names and "case" in names
    A_ = AO.copy()
    A_[case | bul | is_("clip")] = np.maximum(A_[case | bul | is_("clip")], .82)
    A_[is_("bolt", "extractor", "handle", "sleeve", "cocking")] = np.maximum(A_[is_("bolt", "extractor", "handle", "sleeve", "cocking")], .74)
    A_[is_("lug", "rod", "cap", "trigger")] = np.maximum(A_[is_("lug", "rod", "cap", "trigger")], .6)
    c = np.zeros(p.shape)
    c[:] = (42, 44, 48)
    for q, v in ((("receiver",), (46, 48, 52)), (("barrel",), (40, 42, 47)), (("bands",), (52, 54, 57)), (("cap", "lug"), (70, 71, 72)), (("rsight", "fsight"), (36, 38, 42)), (("bolt",), (88, 90, 93)), (("extractor",), (76, 78, 81)), (("handle",), (78, 80, 83)),
                 (("sleeve",), (50, 52, 56)), (("safety",), (64, 65, 67)), (("cocking",), (56, 58, 61)), (("guard",), (50, 52, 55)), (("trigger",), (62, 63, 65)), (("bplate",), (90, 90, 88)), (("disc",), (84, 84, 82)), (("screw",), (60, 61, 63)), (("rod",), (54, 55, 58)),
                 (("clip",), (116, 114, 106)), (("scope",), (31, 32, 35)), (("mount",), (38, 39, 42))): c[is_(*q)] = v
    c *= 1.15
    G = SC.load(str(_HERE / "work" / ("k98_" + VAR + ".glb")))
    part = lambda w: [type("P", (), {"v": v, "f": f})() for q, v, f in G if q.startswith("wood") == w]
    d = SF.edges(str(_HERE), part(False), p, deg=26, reach=.0014)
    d[wood] = SF.edges(str(_HERE), part(True), p[wood], deg=30, reach=.0014)
    d[wood & (z > ZA(632) * 1e-3) & (z < ZA(1180) * 1e-3)] = np.maximum(d[wood & (z > ZA(632) * 1e-3) & (z < ZA(1180) * 1e-3)], .00055)        # no pale line round the inlet for the action and the hollow for the knob
    steel = ~(wood | dark | lens | case | bul)
    c0 = c.copy()
    c = SF.metal(c, p, n, A_, d, noise, steel, 1.1, keep=show.kept); show.steel(steel, c0, .42, A_)
    if ZF:
        k = is_("scope")
        m_ = SF.metal(c0, p, n, A_, d, noise, k, .9, nicks=.1, wear=.4, halo=.4, keep=show.kept); show.steel(k, c0, .38, A_)
        c = np.where(k[:, None], m_ - .92 * np.maximum(0, m_ - np.maximum(m_.mean(1, keepdims=True).clip(0, 62), 0)) * (d > .0006)[:, None], c)      # the telescope is cared for: no scratches drawn on it, wear only at its edges
    k = is_("rsight")                                                                         # close to the eye: calm
    c = np.where(k[:, None], SF.metal(c0, p, n, A_, d, noise, k, .8, nicks=.25, wear=.55, halo=.55, keep=show.kept), c); show.steel(k, c0, .44, A_)
    k = is_("fsight") & (y > (SIGHT - 3.9) * 1e-3) & (np.abs(x) < .0016)
    c[k] = np.array([15., 15, 17]); show.dull(k, .4)                                                           # the post nearly black, without worn edges: a grey one was lost before the game's grey walls
    r = np.hypot(x, y - AX * 1e-3)
    show.hole(c, is_("barrel") & (r < .0041) & (z > (MUZ - 45) * 1e-3), (11, 11, 12))
    show.hole(c, is_("bolt") & (r < .0012) & (z > (FACE - 7) * 1e-3), (14, 14, 15))
    if wood.any():
        P_, Q, a, e = p[wood], n[wood], A_[wood], d[wood]
        B = P_ + np.stack([noise(P_, 24, 60 + i) - .5 for i in range(3)], -1) * (.012, .012, .05)
        W = SF.walnut(B, Q, a, e, noise, (0, .02, 1), (.02, -.05), 23, .55) * (1.10, 1.05, .98)
        ply = P_[:, 0] * 1e3 / 1.45 + 1.1 * (noise(P_ * (1, 1, .35), 14, 81) - .5)
        i = np.floor(ply).astype(int); f = ply - i
        rng = np.random.default_rng(98); tone = rng.uniform(.70, 1.24, 400); red = np.clip(rng.uniform(-1.4, 1, 400), 0, 1)
        W *= tone[i % 400][:, None]
        W *= 1 + red[i % 400][:, None] * np.array([.17, -.07, -.18])
        W *= (1 - .34 * SF.ss(.10, .0, np.minimum(f, 1 - f)))[:, None]                          # glue between two plies
        g = lambda a_, b_, s: np.exp(-((mm(P_[:, 2]) - (a_ + b_) / 2) / ((b_ - a_) / 2)) ** 2) * s
        W = WD.settle(W, "k98k", not fpv, GAIN[not fpv])
        W = SF.used_wood(W, P_, Q, a, e, noise, 40, steel=p[steel][::7], hands=np.maximum(g(ZA(450), ZA(600), 1.), g(ZA(930), ZA(1180), .7)), keep=show.kept)
        hg = is_("wood_hguard")[wood]
        W[hg] *= (.93, .90, .88)
        W = WD.settle(W, "k98k", not fpv, GAIN[not fpv])                                     # grey-yellow brown, the plies showing (woods.py)
        zz, yy = mm(P_[:, 2]), mm(P_[:, 1])
        if not fpv:                                                                          # the sling's slot is only painted on the carried model
            s_ = (np.abs(zz - ZA(369)) < 3.6) & (np.abs(yy - YA(369, 223)) < 12.6) & (np.abs(Q[:, 0]) > .5)
            W[s_] = (14, 11, 9); slot = s_
            s_ = zz < ZA(104) + (YA(104, 199) - yy) * .11                                      # and the butt plate on the levels that have none
            W[s_] = np.array([92., 92, 90]) * (.35 + .65 * a[s_])[:, None] * (.85 + .3 * noise(P_[s_], 60, 77))[:, None]
        c[wood] = np.clip(W, 0, 235); show.wood(wood, A_)
        if not fpv: k = wood.copy(); k[wood] = slot; show.tell(k, .03, .75); k[wood] = s_; show.tell(k, .30 * A_[k] ** .8, .50)
    if case.any():
        c[case] = np.array([176., 138, 74]) * ((.88 + .12 * noise(p[case], 260, 3)) * (.45 + .55 * A_[case]))[:, None] + (SF._studio_spec(n[case], np.full(case.sum(), .4)) * 26)[:, None]; show.brass(case, np.broadcast_to([176., 138, 74], (case.sum(), 3)), p, A_, noise)
    if bul.any():
        c[bul] = np.array([150., 104, 70]) * ((.88 + .12 * noise(p[bul], 260, 3)) * (.45 + .55 * A_[bul]))[:, None] + (SF._studio_spec(n[bul], np.full(bul.sum(), .4)) * 26)[:, None]; show.brass(bul, np.broadcast_to([150., 104, 70], (bul.sum(), 3)), p, A_, noise)
    if lens.any():
        q = p[lens]; r = np.hypot(q[:, 0], q[:, 1] - AZ * 1e-3) / .016; g = np.clip(1 - np.hypot((q[:, 0] + .005) / .008, (q[:, 1] - AZ * 1e-3 - .005) / .006), 0, 1)
        c[lens] = np.array([16., 22, 34]) * (1.25 - .7 * r)[:, None] + np.array([72., 88, 112]) * (g ** 1.4)[:, None]; show.tell(lens, .45, .16)

    def mark(sel, text, u, v, asp, k_=.6, col=(150, 152, 154)):
        s = sel & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if s.any():
            t = SF.stamp(text, u[s], v[s], asp)
            c[s] = c[s] * (1 - k_ * t[:, None]) + np.array(col, float) * (k_ * t[:, None])
            show.deeper(s, .12 * t)
    if fpv:
        X_, Y_, Z_ = mm(x), mm(y), mm(z)
        ring = is_("receiver") & (n[:, 1] > .75) & (Z_ > ZA(874))
        mark(ring, "byf", (X_ + 6.0) / 12.0, (ZA(918) - Z_) / 6.6 + .5, 2.2); mark(ring, "42", (X_ + 3.6) / 7.2, (ZA(900) - Z_) / 6.6 + .5, 1.1)
        left = is_("receiver") & (n[:, 0] < -.7)
        mark(left & (Z_ > ZA(798)), "Mod.98", (ZA(866) - Z_) / 22., (62.0 - Y_) / 4.4, 5.0)
        leaf = is_("rsight") & (n[:, 1] > .8) & (np.abs(X_) < 5.8) & (Y_ > SIGHT - 6)
        for i, w in enumerate(("2", "4", "6", "8", "10", "12", "14", "16", "18", "20")):
            z0 = ZA(1062) + i * 5.6; s_ = -1 if i % 2 else 1; mark(leaf, w, (X_ - s_ * 3.0 + 1.9) / 3.8, (z0 - Z_) / 3.4 + .5, 1.1, .75)
            t = leaf & (np.abs(Z_ - z0 + 2.4) < .22); c[t] = c[t] * .4 + np.array([150., 152, 154]) * .6; show.deeper(t, .08)
    show.hole(c, dark, (12, 12, 13))
    return c
