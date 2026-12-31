"""carcano.py : Carcano M91/38 short rifle, 6.5 x 52, 1,020 mm (new item 433), made from photos 2026-12-28 at real size.
A(X, Y) = pixels of simpson_C.jpg (right side, 0.3305 mm; the bore is level up to the receiver ring and then dips by 0.9 degrees in the picture: _ba). What its telescope hides: edel_3.jpg.
Widths: edel_1 (from above), edel_4 and simpson_D (from below), simpson_E (action from above). Left side with the sling's bar: simpson_B, edel_2.
Millimetres, x right, y up, z to the muzzle, in the axes of the game's Kar 98k, whose clips move it: bolt turns about y = 55, trigger where its is.
The handle stands before the split bridge: it has to be turned straight up before the bolt goes back through the gap. Cocking piece and safety (part `gunllock01`) do not turn.
The clip with its six rounds goes into the rifle and stays there (part `ramecek`); the hole it falls out of is in the magazine's floor.
CAR_VARIANT=amigues: the short rifle's scoped version (retired, the M91's has its item 435): the same with the French Amigues telescope at the left of the action, two dovetailed mounts with thumb screws, a spring for the recoil, its range drum on top.
Shape, height and mounts from the drawing on carcanorifle.com/sniper-rifles; along the gun that drawing is not to scale: mounts on ring and bridge, 298 mm in all (its sister, the Filotecnica, has 285 and was 20 shorter).
The real ones were long rifles M91 (122 left in 1939, 83 with this telescope); on the short rifle it stayed a trial.
CAR_VARIANT=m91 and m91sn: the long rifle M91, 1,283 mm, and the sniper's with that telescope (2026-12-29/30). Action, magazine and trigger are the short rifle's; its own are stock, handguard, bands, sights, barrel and the straight handle.
Measured in m91_nra_r.jpg (F91), widths in m91_edel_1 and _2, sight from above in m91_nra_d1.jpg, sight and nose close in m9124_22 to 29; both sides: m91_army_museum.png. The long barrel's quadrant sight stands at its lowest setting.
The real sights: notch 22 mm above the bore, front post 16.5: the line slopes, carcano_clips.py levels it."""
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
from cast import Script, across, along, ccw, circ, round_poly, tube, turn_x, turn_z, vertical
from outline import body, pts, soft
from solids import arch, box, curve, oval, side

VAR = os.environ.get("CAR_VARIANT", "m38")
assert VAR in ("m38", "amigues", "m91", "m91sn")
SN = VAR in ("amigues", "m91sn")                                          # with the telescope
L = VAR in ("m91", "m91sn")                                              # the long rifle
ROOT = {"m38": "w_carcano", "amigues": "w_carcanos", "m91": "w_car91", "m91sn": "w_car91s"}[VAR]
TAG = {"m38": "car", "amigues": "carsn", "m91": "car91", "m91sn": "car91s"}[VAR]
WEIGHTED = True
UVANGLE = 82 if SN else 66                 # fewer seams: they split vertices
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.8, "fsight": 2.0, "receiver": 1.35, "cocking": 1.6, "safety": 1.6, "bolt": 1.0, "handle": 1.25, "trigger": .8, "guard": .7, "bands": .7, "nose": .6, "barrel": .55, "chamber": 1.7, "wood_stock": .55, "wood_hguard": .85,
         "bplate": .22, "case": .8, "bullet": .8, "clip": .8, "screw": .9, "lug": .5, "scope": 1.1, "brass": 1.1, "mount": 1.0, "lens": .8}
GAIN = (1.0, 1.45 if SN else 1.7)
CREASE = {"wood_stock": 32, "wood_hguard": 32}

AX = 55.0
K = .3305
_ba = lambda X: float(np.interp(X, (180, 480, 1200, 1685, 1900, 2200, 2540, 2700, 3040, 3220, 3270), (424.2, 424.6, 426, 426.9, 429.1, 433, 438.6, 441.5, 447, 450.2, 451)))
ZA = lambda X: -231.0 + (X - 1233) * K
A = lambda q: (ZA(q[0]), AX + (_ba(q[0]) - q[1]) * K)
YA = lambda X, Y: A((X, Y))[1]
XZ = lambda z: 1233 + (z + 231.0) / K
O.setup(A, ZA, lambda y, x=1400: YA(x, y))
if SN:                                                                   # the telescope adds a quarter: small round things get fewer corners, to stay under 30,000 vertices
    _circ, circ = circ, lambda u, v, r, n=28, *a, **k: _circ(u, v, r, max(10, round(n * .68)) if 14 <= n < 25 else 22 if 25 <= n < 31 else n, *a, **k)

MUZ = ZA(3266)
FACE = -94.0                                                             # bolt face, closed: in the ring, behind the barrel
TRAVEL = 92.0
OPEN = 90.0                                                              # degrees the handle turns
REAR, FRONT = AX + 22.0, AX + 16.5                                       # line of sight at the notch and at the post
ZN, ZP = ZA(1909), ZA(3181)
SIGHT_AT = lambda z: REAR + (FRONT - REAR) * (z - ZN) / (ZP - ZN)
WOOD = AX - 5.0                                                          # seam between stock and handguard
KNOB = (42.0, 10.3, ZA(1404))
RB = 8.0                                                                 # bolt body
if L:
    MUZ, REAR, FRONT = ZA(4030), AX + 25.5, AX + 17.0
    ZN, ZP = ZA(1864), ZA(3930)
    WOOD = AX + 2.2                                                      # the barrel lies in the wood to its middle
    KNOB = (60.0, AX + 1.5, ZA(1404))                                    # straight handle

_t = lambda q: [(X, YA(X, y)) for X, y in q]
ST_T = curve(_t([(180, 566), (212, 564.6), (228, 563), (250, 560.6), (300, 556), (400, 546), (500, 535.5), (600, 526), (700, 517), (740, 514), (770, 512.6), (795, 513.6), (815, 518.4), (838, 522.6), (858, 523), (880, 520), (910, 512.4), (940, 503), (980, 489), (1020, 475.5), (1060, 463), (1100, 455), (1140, 451), (1180, 449)]) + [(1250, AX - 6.8), (1700, AX - 5.6), (1965, WOOD), (2440, WOOD)])
ST_B = curve(_t([(200, 912), (265, 889), (300, 879), (400, 845), (500, 809.5), (600, 774), (740, 723), (800, 701), (900, 666), (1000, 634.5), (1060, 617.5), (1100, 612.5), (1140, 608), (1190, 601), (1250, 597), (1310, 592.6), (1400, 586), (1500, 580.4), (1600, 575.6), (1690, 572.4), (1840, 567), (2000, 560.6), (2100, 557.4), (2200, 555.6), (2300, 553), (2440, 549)]))
ST_W = curve([(180, 17.8), (240, 18.6), (300, 18.9), (500, 18.6), (660, 18.2), (780, 17.4), (860, 16.9), (930, 17.4), (1010, 18.8), (1090, 20.3), (1140, 21.1), (1250, 22.2), (1400, 22.4), (1540, 22.2), (1700, 21.8), (1870, 20.9), (2100, 20.6), (2280, 20.2), (2440, 19.7)])
FR_T = curve(_t([(2470, 454.4), (2700, 456.6), (2850, 457.6)]))
FR_B = curve(_t([(2470, 542.6), (2600, 539), (2700, 537.4), (2790, 536), (2840, 534.4)]))
FR_W = curve([(2470, 16.4), (2700, 16.1), (2850, 15.7)])
HG_T = curve(_t([(1960, 376.6), (2100, 379), (2200, 381.6), (2300, 384.6), (2400, 389), (2440, 391.4), (2490, 395.4), (2512, 400), (2528, 406.4), (2538, 415), (2541.5, 424)]))
HG_W = lambda X: ST_W(min(X, 2440)) - .15 if X < 2445 else 16.3 - 3.2 * max(0, (X - 2500) / 42) ** 2

GUARD = [(1190, 601), (1176, 608.5), (1165, 619), (1157.5, 632), (1156, 646), (1160, 662), (1169, 677), (1183, 688), (1200, 692.6), (1222, 692.4), (1262, 690)]     # middle line of the guard's strip, for the hand
TRIG = [(1244, 594), (1262, 594), (1261, 603), (1250, 614), (1243, 628), (1240.6, 642), (1243, 656), (1249, 667), (1254, 673.4), (1252, 678.6), (1245.6, 677.4), (1236, 664), (1228.4, 648), (1226, 632), (1230, 613), (1238, 600)]
PIN_AT = (1251, 586)


# ---- the long rifle: pixels of m91_nra_r.jpg to X of the short one's photo and mm above the bore (fitted on butt, bridge, ring and muzzle; the bore runs down by .0197 in the picture)
def F91(N, y):
    X = (1.55944 * N - 56.852) / (1.46742e-5 * N + 1)
    m = (890 + (N - 1200) * .01974 - y) * (1.55944 + 56.852 * 1.46742e-5) / (1.46742e-5 * N + 1) ** 2 * K
    return X, m * float(np.interp(X, (150, 1200), (1.0, 1.03))) + float(np.interp(X, (150, 1200, 1753, 4030), (.5, 1.2, 1.3, .5)))


BX = 2731                                                                # in front of the rear band the wood is slimmer
if L:
    _m = lambda q: curve([(X, AX + v) for X, v in q])
    _two = lambda a, b: lambda X: a(X) if X < BX else b(X)
    ST_T = _m([(147, -47.5), (183, -44.6), (208, -42.2), (254, -40.8), (347, -38.4), (440, -36.1), (533, -33.4), (625, -31.1), (718, -28.4), (800, -25.8), (836, -25.0), (850, -25.9), (862, -28.4), (874, -30.6), (888, -31.0), (905, -30.2), (932, -28.6), (963, -25.2), (1009, -20.3), (1040, -17.0), (1070, -14.0), (1101, -10.6), (1131, -7.6), (1160, -5.4), (1200, -4.0), (1240, -1.6), (1290, 1.6), (1340, 2.2), (1753, 2.2), (3760, 2.2)])
    ST_B = _two(_m([(147, -163.4), (183, -162.6), (208, -160.4), (254, -156.0), (301, -151.0), (347, -146.0), (440, -135.6), (533, -125.6), (625, -115.6), (718, -104.4), (810, -93.4), (902, -82.6), (994, -71.8), (1060, -64.4), (1100, -62.0), (1140, -60.2), (1190, -57.8), (1250, -56.6), (1400, -53.0), (1600, -49.2), (1753, -47.4), (1850, -45.2), (1950, -42.8), (2054, -40.6), (2203, -37.8), (2323, -36.0), (2442, -34.2), (2561, -32.7), (2690, -31.2), (2760, -30.6)]),
                _m([(2720, -27.8), (2800, -27.4), (2975, -26.9), (3151, -26.6), (3415, -25.7), (3590, -24.7), (3760, -24.0)]))
    ST_W = _two(curve([(147, 18.0), (200, 18.9), (300, 19.1), (450, 18.5), (610, 17.6), (720, 17.0), (820, 16.6), (900, 16.4), (970, 17.0), (1052, 18.4), (1130, 20.4), (1217, 21.8), (1400, 22.5), (1700, 22.5), (1850, 22.0), (1950, 21.5), (2111, 20.4), (2278, 19.1), (2528, 17.9), (2690, 17.2), (2760, 16.9)]), curve([(2720, 14.2), (2861, 13.9), (3270, 13.6), (3611, 13.0), (3760, 12.7)]))
    HG_T = _m([(2100, 16.6), (2203, 15.8), (2382, 15.0), (2561, 14.1), (2680, 13.5), (2745, 13.3), (2764, 12.7), (2774, 11.2), (2780, 8.6)])
    HG_W = lambda X: ST_W(X) - .12


def _same(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_same, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "gunllock01": ["cocking", "safety"], "cock": ["trigger"], "ramecek": ["clip"], "ammo": ["case_stack", "bullet_stack"], "nabojnice": ["case"], "kulka": ["bullet"]}),
          "world": (_same, {ROOT: None})}


# --------------------------------------------------------------------------- wood

def sec(X, n=36 if SN else 44, k=0.0):
    """Section of the stock: egg-shaped at the butt, flat on top with fuller sides along the action."""
    t = min(max((X - 1030) / 200, 0), 1)
    if L and X > BX: return oval(ST_T(X) + k, ST_B(X) - k, ST_W(X) + k, n, 4.5, 0, 2.3)
    return oval(ST_T(X) + k, ST_B(X) - k, ST_W(X) + k, n, 2.5 + t * 4.0, .10 * (1 - t), 2.5 + .2 * t)


def over(yt, ys, w, n=24, e=2.25):
    """Handguard: flat below, arched on top."""
    return [(w * math.copysign(abs(math.cos(math.pi * j / n)) ** (2 / e), math.cos(math.pi * j / n)), ys + (yt - ys) * abs(math.sin(math.pi * j / n)) ** (2 / e)) for j in range(n + 1)]


def whole(X, off, n=26):
    """Stock and handguard as one outline, off mm outside: the rear band."""
    if L:
        ys = WOOD - 1.0; w = ST_W(2690) - .3; q = [q for q in oval(ST_T(2690), ST_B(2690), w, 2 * n, 6.5, 0, 2.6) if q[1] < ys - 1] + over(HG_T(2700), ys, w, n); q.sort(key=lambda p: math.atan2(p[1] - AX + 8, p[0]))
        return SH.inset(ccw(q), -off)
    ys, w = WOOD - 1.0, ST_W(2440) - .7
    lo = [q for q in oval(ST_T(2440), YA(2456, 546), w, 2 * n, 7.0, 0, 2.7) if q[1] < ys - 2]
    q = lo + over(HG_T(X), ys, w, n)
    c = (0, AX - 8)
    q.sort(key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0]))
    return SH.inset(ccw(q), -off)


def groove(s):
    """The hollow for the fingertips along the fore-end."""
    y = lambda X: YA(X, 491.5)
    o = lambda k: [(z, v) for z, v in [(ZA(2286) - k * 5 - 4.0 + (4.0 - k) * math.cos(t), y(2260) + (5.9 - k) * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 7)] + [(ZA(1800) + k * 5 + 4.0 - (4.0 - k) * math.cos(t), y(1830) + (5.9 - k) * math.sin(t)) for t in np.linspace(math.pi / 2, -math.pi / 2, 7)]]
    w = lambda d: s * (20.5 - d)
    return across(sorted([(w(3.7), o(3.4)), (w(3.2), o(2.0)), (w(2.0), o(.9)), (w(.2), o(0.0)), (s * 26, o(-.5))], key=lambda q: q[0]))


SHAFT = [(8, 0.3, 0), (17.5, .4, 0), (24, .5, 0), (32, .7, 0), (40, .9, 0), (50, 1.2, 0), (60, 1.5, 0)] if L else [(8, 0.4, 0), (17.5, -1.6, 0), (22.6, -6.6, 0), (26.6, -15.0, .2), (31.0, -24.6, .5), (36.4, -34.6, .3), (42.0, -44.7, 0)]        # middle line of the handle (x, y about the bore, z), closed


_ZI = sorted((AX + (424.3 - Y) * K, ZA(X)) for X, Y in [(252, 555), (243, 560), (222, 569), (206, 582), (197.5, 596), (196.4, 612), (204, 640), (214.6, 675), (225, 710), (239, 760), (251, 810), (261, 850), (270, 887), (272.5, 897)])
if L:
    _ZI = sorted((AX + v, ZA(X)) for X, v in [F91(*q) for q in ((170, 952.6), (161, 956), (154, 963), (150, 972), (147.4, 996), (146, 1018), (142, 1063), (138, 1096), (134, 1126), (131.4, 1150), (130.8, 1165), (133, 1178), (140, 1185.5), (150, 1188.6))])
ZI = lambda y: float(np.interp(y, *zip(*_ZI)))                           # rear end of the wood by height


def stock(P):
    S = [188, 200, 214, 226, 245, 275, 320, 400, 500, 600, 690, 730, 760, 780, 795, 808, 820, 832, 846, 860, 876, 895, 915, 940, 970, 1000, 1030, 1060, 1090, 1120, 1160, 1200, 1250, 1320, 1400, 1500, 1610, 1700, 1800, 1900, 1965, 2050, 2150, 2250, 2350, 2434]
    z0, z1 = ZA(1246), ZA(1756)
    well = pts([(1352, 420), (1352, 720), (1692, 720), (1692, 420)])
    right = pts([(1352, 400), (1354, 440), (1362, 452, 8), (1376, 459, 6), (1588, 460, 8), (1606, 452, 8), (1616, 444, 4), (1618, 400)], 0, 5)
    cuts = [across([(-10.1, well), (10.1, well)]), across([(-4.4, q := pts([(1218, 430), (1218, 640), (1290, 640), (1290, 430)])), (4.4, q)]),
            turn_z([(z0, 15.0), (z1, 16.6)], 36, 0, AX), box(z0, z1, -16.4, 16.4, AX - 5.5, 90), turn_z([(ZA(1610), 18.0), (z1, 18.0)], 40, 0, AX), turn_z([(ZA(1060), 9.6), (z0 + 1, 9.6)], 28, 0, AX), box(ZA(1060), z0 + 1, -9.6, 9.6, AX, 90),
            across([(6, right), (45, right)]), turn_z([(z1 - 2, 14.0), (ZA(1900), 12.4), (ZA(2450), 9.6)], 34, 0, AX), box(z1 - 2, ZA(2450), -10.4, 10.4, AX, 90), box(z1 - 2, ZA(1964), -13.2, 13.2, AX - 1.5, 90),
            tube([(x, AX + y, KNOB[2] + z) for x, y, z in SHAFT[1:4]], 5.6, 14), across([(17, q := pts([(1382, 440), (1382, 478, 5), (1424, 478, 5), (1424, 440)], 0, 4)), (45, q)]),
            box(ZA(1216), ZA(1249), 8, 45, AX - 11.6, 90), groove(1), groove(-1)]
    # the opening for the sling at the left of the butt
    rec = pts([(334, 647, 2), (422, 643, 2), (418, 748, 2), (330, 752, 2)], 0, 3)
    cuts += [across([(-40, rec), (-9.0, rec)]), across([(-30, q := [(z, y) for y, z in _ZI] + [(ZA(253), AX), (ZA(100), AX), (ZA(100), AX - 175), (ZA(273), AX - 175)]), (30, q)])]
    P.part("wood_stock", along([(ZA(X), sec(X)) for X in S]), *cuts)
    f = lambda X, k=0.0: (ZA(X), oval(FR_T(X) - k, FR_B(X) + k, FR_W(X) - k, 40, 6.5, 0, 2.5))
    P.part("wood_stock", along([f(2436), f(2500), f(2600), f(2700), f(2790), f(2808, .5), f(2820, 1.8), f(2828, 4.0)]), turn_z([(ZA(2430), 9.6), (ZA(2840), 8.6)], 32, 0, AX), box(ZA(2430), ZA(2840), -8.8, 8.8, AX, 90), box(ZA(2632), ZA(2850), -2.5, 2.5, 0, YA(2740, 515)))
    # butt plate: a steel cup over the end of the butt
    R = []
    for Y, w in ((889.5, 7.5), (886, 12.6), (878, 16.2), (866, 17.8), (840, 18.5), (780, 18.8), (720, 18.8), (660, 18.7), (625, 18.3), (608, 17.8), (596, 17.0), (584, 15.2), (574, 12.4), (567, 9.0), (562.6, 6.0)):
        y = AX + (424.3 - Y) * K; z = ZI(y)
        R.append((y, round_poly([(-w, z + .1), (-w, z - 2.7), (w, z - 2.7), (w, z + .1)], [0, 1.6, 1.6, 0], 3)))
    P.part("bplate", vertical(R))
    for Y in (628, 830):
        y = AX + (424.3 - Y) * K; z = ZI(y) - 2.6
        P.part("screw", along([(z - .5, circ(0, y, 3.6, 18)), (z + .2, circ(0, y, 4.5, 18)), (z + 3, circ(0, y, 4.5, 18))]), box(z - 2, z + .5, -7, 7, y - .55, y + .55))
    # the sling's bar with its two screws, in the opening
    w = 18.4
    P.part("bands", tube([(-w + 1.2, YA(351, 640), ZA(351)), (-w + .6, YA(361, 697), ZA(361)), (-w + 1.2, YA(371, 752), ZA(371))], 2.2, 12))
    for X, Y, s in ((350, 632, -1), (372, 758, 1)):
        z, y = A((X, Y))
        P.part("bands", across([(-w - .9, SH.inset(q := [(z + 5.0 * math.cos(t), y + 5.0 * math.sin(t)) for t in np.linspace(0, math.pi, 10)] + [(z - 5.0, y + s * -0 - 7.4 if s < 0 else y - 5.0), (z + 5.0, y - 7.4 if s < 0 else y - 5.0)] if s < 0 else [(z + 5.0 * math.cos(t), y + 5.0 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 10)] + [(z + 5.0, y + 7.4), (z - 5.0, y + 7.4)], .4)), (-w - .5, q), (-w + 5, q)]))
        P.part("screw", across([(-w - 2.0, circ(z, y, 2.9, 20)), (-w - 1.2, circ(z, y, 3.7, 20)), (-w - .2, circ(z, y, 3.7, 20))]), "box(12.0,2.0,1.1) | rot(0,40,0) | move(%.3f,%.3f,%.3f)" % (z, w + 2.2, y))
    # handguard, rounded off in front of the band
    h = lambda X, k=0.0: (ZA(X), over(HG_T(X) - k, WOOD + .12, HG_W(X) - k, 28))
    P.part("wood_hguard", along([h(1965.5, .9), h(1968), h(2010), h(2100), h(2200), h(2300), h(2400), h(2443), h(2470), h(2496), h(2512), h(2524), h(2532), h(2538), h(2541)]), turn_z([(ZA(1955), 11.0), (ZA(2560), 9.3)], 30, 0, AX), across([(-11.6, q := pts([(1950, 340), (1950, 398.4), (1990.5, 398.4, 1), (1990.5, 340)], 0, 2)), (11.6, q)]))


# --------------------------------------------------------------------------- action

def receiver(P):
    zb0, zb1, zr0, zr1 = ZA(1249), ZA(1357), ZA(1617), ZA(1753)
    hole = turn_z([(-320, RB + .25), (FACE + 10, RB + .25)], 34, 0, AX)
    P.part("receiver", turn_z([(zr0, 16.9), (zr0 + .8, 17.8), (zr1 - 1.2, 17.8), (zr1, 16.6)], 60, 0, AX), hole, box(zr0 - 2, zr0 + 12, -7.6, 7.6, 30, AX), box(zr0 - 2, FACE + 9, -5.0, 5.0, AX, AX + 11.6))
    P.part("inner", turn_z([(FACE + 8, 8.6), (FACE + 9, 8.6)], 24, 0, AX), turn_z([(FACE + 5, 5.8), (FACE + 12, 5.8)], 22, 0, AX)); P.part("inner", turn_z([(FACE + 9.5, 6.2), (zr1 - 6, 6.2)], 18, 0, AX))
    # split bridge: the handle passes through the gap; the left half stands higher
    br = lambda z, h, k=0.0: (z, [((16.0 - k) * math.copysign(abs(math.cos(u)) ** (2 / 2.7), math.cos(u)), AX + (h - k) * math.sin(u) ** (2 / 2.7)) for u in np.linspace(.02, math.pi - .02, 34)] + [(-16.0 + k, AX - 8.6), (16.0 - k, AX - 8.6)])
    gap = box(zb0 - 3, zb1 + 3, -6.3, 6.4, AX, 90)
    for s, h in ((1, 14.8), (-1, 16.7)):
        P.part("receiver", along([br(zb0, h, .9), br(zb0 + 1.1, h), br(zb1 - 1.1, h), br(zb1, h, .9)]), hole, box(zb0 - 3, zb1 + 3, *((-30, 2) if s > 0 else (-2, 30)), 30, 90), gap)
    _w = 14.5 if L else 0.0                                               # the long rifle's wood stands higher here
    # walls beside the open bolt: high at the left, falling from bridge and ring in a curve; low at the right
    lw = [(1352, 460), (1352, 380), (1362, 386, 6), (1376, 394.6, 8), (1586, 396, 8), (1604, 390, 6), (1619, 378), (1619, 460)]
    P.part("receiver", body(pts(lw, 0, 4), -15.9, -9.6, 1.1, 2), hole)
    P.part("receiver", body(pts([(1352, 474), (1352, 454 - _w), (1366, 457 - _w, 3), (1600, 457 - _w, 3), (1619, 448 - _w), (1619, 474)], 0, 3), 9.2, 15.9, .7), hole)
    P.part("receiver", body(pts([(1352, 476), (1352, 459), (1619, 459), (1619, 476)]), -15.0, -7.4, .3), hole)
    # tang behind the bridge, with the track for the cocking piece
    P.part("receiver", body(pts([(1060, 466), (1063, 458.6, 1), (1097, 449.4, 2), (1140, 447.4), (1251, 446.6), (1251, 480), (1060, 480)], 0, 3), -8.6, 8.6, .8), turn_z([(ZA(1086), 9.4), (ZA(1255), 9.4)], 34, 0, AX))
    P.part("screw", vertical([(YA(1074, 470), circ(0, ZA(1076), 2.9, 16)), (YA(1074, 455.4), circ(0, ZA(1076), 2.9, 16)), (YA(1074, 454.4), circ(0, ZA(1076), 2.2, 16))]))
    P.part("receiver", body(pts([(1240, 452), (1240, 424, 2), (1352, 424, 2), (1352, 452)], 0, 2), -16.6, -13.4, .6))
    P.part("receiver", body(pts([(1246, 470), (1246, 447), (1356, 447), (1356, 470)], 0, 2), 8.6, 15.6, .6), hole)
    # dark inside the magazine
    q = pts([(1357, 470), (1357, 677), (1446, 672), (1560, 655.4), (1620, 642, 10), (1647, 630, 10), (1659, 600), (1659, 470)], 0, 3)
    for s in (-1, 1): P.part("inner", across([(v, q) for v in side(s, 8.35, 8.6)]))
    P.part("inner", box(ZA(1357), ZA(1358.4), -8.5, 8.5, YA(1400, 672), AX - 9.6)); P.part("inner", box(ZA(1655.6), ZA(1657), -8.5, 8.5, YA(1650, 612), AX - 9.6))


def guard(P):
    """Guard and magazine in one piece, with the hole in the floor for the empty clip."""
    out = [(1120, 588), (1120, 607, 2), (1137, 613.4, 8), (1146, 624, 8), (1150, 640, 14), (1152, 660, 20), (1158, 679, 14), (1167, 691, 10), (1181, 699, 14), (1202, 702.6, 20), (1230, 701, 20), (1300, 696.4), (1345, 693.4), (1400, 689.4), (1445, 684.4), (1500, 676.4), (1560, 666.6), (1620, 654, 20), (1648, 644, 10), (1661, 632, 9), (1669, 612, 14), (1674, 596, 10), (1681, 583, 6), (1693, 574, 2), (1693, 560), (1360, 560), (1290, 570), (1200, 580)]
    ins = [(1300, 560), (1300, 590, 2), (1316, 591.4, 4), (1330, 600, 8), (1339, 613, 8), (1344.6, 630, 10), (1344, 645, 8), (1335, 657.4, 8), (1322, 668, 8), (1305, 675.4, 10), (1262, 681.4, 14), (1216, 684.6, 14), (1196, 682, 10), (1178, 672.4, 10), (1166, 658, 10), (1160.6, 640, 10), (1162.4, 625, 8), (1172, 612, 8), (1186, 601.6, 6), (1200, 596), (1200, 560)]
    floor = across([(-7.2, q := pts([(1353, 620), (1353, 720), (1449, 720), (1449, 620)])), (7.2, q)])
    inside = across([(-8.7, q := pts([(1356, 540), (1356, 680), (1446, 675), (1560, 658), (1620, 645, 10), (1650, 632, 10), (1662, 600), (1662, 540)], 0, 3)), (8.7, q)])
    P.part("guard", body(pts(out, 0, 4), -9.7, 9.7, 1.0, 2), across([(-20, q := pts(ins, 0, 4)), (20, q)]), inside, floor)
    # tangs in the wood, before and behind
    for a, b, Y0, Y1, sx in ((1062, 1150, 617.6, 606.6, 1086), (1686, 1762, 573.4, 570.4, 1737)):
        t = [(-8.3, ZA(a if a < 1200 else a)), (-8.3, ZA(b))]
        q = [(8.3 * math.sin(u), (ZA(a) + 8.3 - 8.3 * math.cos(u)) if a < 1200 else (ZA(b) - 8.3 + 8.3 * math.cos(u))) for u in np.linspace(-math.pi / 2, math.pi / 2, 12)]
        q = q + ([(8.3, ZA(b)), (-8.3, ZA(b))] if a < 1200 else [(8.3, ZA(a)), (-8.3, ZA(a))])
        y0, y1 = YA(a, Y0), YA(b, Y1); lo = min(y0, y1)
        k = across([(-20, u := [(ZA(a) - 9, y0 + .7 * 0 - 30), (ZA(b) + 9, y1 - 30), (ZA(b) + 9, y1 - .5), (ZA(a) - 9, y0 - .5)]), (20, u)])
        P.part("guard", vertical([(lo - 1.6, q), (max(y0, y1) + 4, q)]), k)
        ys = YA(sx, float(np.interp(sx, (a, b), (Y0, Y1))))
        P.part("screw", vertical([(ys - 1.0, circ(0, ZA(sx), 4.0, 20)), (ys - .4, circ(0, ZA(sx), 4.8, 20)), (ys + 3, circ(0, ZA(sx), 4.8, 20))]), box(ZA(sx) - .6, ZA(sx) + .6, -7, 7, ys - 3, ys - .3))
    P.part("bolt_catch", body(pts([(1335, 616, 1), (1348, 611, .5), (1350, 641, .5), (1338, 638, 2)], 0, 2), -3.6, 3.6, .5))
    P.part("bolt_catch", body(pts([(1446, 680), (1446, 685.4, .4), (1470, 681.4, .4), (1470, 676)], 0, 2), -4.3, 4.3, .4))
    for X, Y, r in ((1358, 606, 1.7), (1664, 615, 2.1)):
        z, y = A((X, Y))
        for s in (-1, 1): P.part("screw", across(sorted([(s * 9.0, circ(z, y, r, 16)), (s * 9.95, circ(z, y, r, 16)), (s * 10.2, circ(z, y, r - .4, 16))])), "box(8.0,2.0,0.7) | rot(0,55,0) | move(%.3f,%.3f,%.3f)" % (z, -s * 10.8, y))
    P.part("trigger", body(soft(TRIG, .4, 2, 3), -3.5, 3.5, .9, 2))


def bolt(P):
    z1 = FACE
    P.part("bolt", turn_z([(ZA(1243), RB - .6), (ZA(1244.5), RB), (z1 - 12, RB), (z1 - .8, RB), (z1, RB - .7)], 40, 0, AX), turn_z([(z1 - 1.7, 5.9), (z1 + 2, 5.9)], 24, 0, AX), turn_z([(z1 - 5, 1.0), (z1 + 2, 1.0)], 10, 0, AX))
    for s in (-1, 1): P.part("bolt", body(round_poly([(z1 - 9.0, AX + s * 5), (z1 - .4, AX + s * 5), (z1 - .4, AX + s * 11.2), (z1 - 9.0, AX + s * 11.2)], [0, 0, .8, .8], 3), -4.6, 4.6, .8))
    # guide rib, level with the handle; extractor beside it
    rib = [(6.2, AX + 2.6), (10.2, AX + 2.6), (10.8, AX + 1.6), (10.8, AX - 1.6), (10.2, AX - 2.6), (6.2, AX - 2.6)]
    P.part("bolt", along([(ZA(1420), rib), (ZA(1604), rib), (ZA(1608), [(6.2, AX + 2.2), (9.4, AX + 2.2), (9.8, AX + 1.4), (9.8, AX - 1.4), (9.4, AX - 2.2), (6.2, AX - 2.2)])]))
    # handle: a block on the body, the arm, the knob
    zk = KNOB[2]
    P.part("handle", body(round_poly([(zk - 8.0, AX - 5.2), (zk + 8.0, AX - 5.2), (zk + 8.0, AX + 5.2), (zk - 8.0, AX + 5.2)], 1.6, 4), 5.0, 14.4, .7, 2))
    p = np.array(SMOOTH(SHAFT, 5)); g = np.gradient(p, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))] / 1.0
    r = np.interp(s, (0, 9, 16, 24, 40, 52, 70), (6.4, 6.2, 5.2, 4.4, 3.5, 3.9, 4.2)); w = np.interp(s, (0, 9, 16, 26, 40, 70), (5.0, 4.8, 4.4, 4.0, 3.5, 3.9))
    keep = [i for i in range(len(p)) if p[i, 0] > 11.5 and np.hypot(p[i, 0] - KNOB[0], p[i, 1] - (KNOB[1] - AX)) > 7.0]
    P.part("handle", sweep([(p[i], g[i], r[i], w[i]) for i in keep], zk))
    kx, ky, kz = KNOB; R = 10.3
    P.part("handle", across([(kx + R * math.sin(t), circ(kz, ky, max(R * math.cos(t), .8), 20 if SN else 30)) for t in np.radians(np.linspace(-85, 85, 13 if SN else 21))]))


def SMOOTH(q, k=5):
    """Smooth line through points with three coordinates."""
    q = [np.array(u, float) for u in q]
    e = [2 * q[0] - q[1]] + q + [2 * q[-1] - q[-2]]
    return [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for a, b, c, d in zip(e, e[1:], e[2:], e[3:]) for t in (j / k for j in range(k))] + [tuple(q[-1])]


def sweep(rows, z0, n=15 if SN else 20):
    """The arm of the handle: sections across x (its line runs outwards all the way): half height by the slope, half length r."""
    R = []
    for p, g, r, w in rows:
        h = w / max(abs(g[0]), .42)                                       # the cut through a slanting round bar is longer
        R.append((float(p[0]), [(z0 + p[2] + r * math.cos(t), AX + p[1] + h * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]))
    return across(R)


def cocking(P):
    """Cocking piece with its knurled nut, the safety's wing turned to the right (ready to fire), the arm at the left that slides in the bridge. They go back with the bolt and do not turn."""
    kn = lambda r, d: [((r - (d if j % 2 else 0)) * math.cos(math.pi * j / 26), AX + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / 26)) for j in range(52)]
    P.part("cocking", along([(ZA(1089), kn(6.4, .1)), (ZA(1091.4), kn(8.4, .4)), (ZA(1097), kn(8.8, .4)), (ZA(1100), kn(8.4, .4))]), turn_z([(ZA(1080), 1.7), (ZA(1093), 1.7)], 12, 0, AX))
    P.part("cocking", turn_z([(ZA(1099), 7.4), (ZA(1108), 7.4)], 32, 0, AX))
    P.part("cocking", turn_z([(ZA(1107), 7.8), (ZA(1108.4), 8.6), (ZA(1112), 9.2), (ZA(1171), 9.2), (ZA(1174.6), 8.4)], 40, 0, AX), box(ZA(1112), ZA(1180), -1.1, 1.1, AX + 8.5, 90))
    P.part("cocking", turn_z([(ZA(1172), 4.6), (ZA(1248), 4.6)], 24, 0, AX)); P.part("cocking", turn_z([(ZA(1232), 7.4), (ZA(1246), 7.4)], 34, 0, AX))
    P.part("cocking", body(pts([(1116, 432, 1), (1116, 419, 1), (1262, 419, 1), (1262, 432, 1)], 0, 2), -12.6, -7.4, .6))
    P.part("cocking", body(pts([(1128, 440), (1128, 449, 1), (1236, 449, 1), (1236, 440)], 0, 2), -3.4, 3.4, .5))
    w = [(4.0, AX + 7.2), (9.6, AX + 9.0), (15.0, AX + 8.0), (18.8, AX + 3.4), (19.8, AX - 3.2), (18.6, AX - 9.4), (15.4, AX - 10.0), (14.4, AX - 4.0), (12.0, AX + 1.4), (8.0, AX + 3.6), (4.0, AX + 2.6)]
    q = round_poly(w, [0, 2, 3, 3, 3, 1.4, 1.4, 3, 3, 2, 0], 4)
    P.part("safety", along([(ZA(1222), SH.inset(ccw(q), .6)), (ZA(1224), ccw(q)), (ZA(1239), ccw(q)), (ZA(1241), SH.inset(ccw(q), .6))]), *[along([(ZA(1215), u := circ(15.6 + 4.6 * math.sin(a), AX + 1.0 + 9.6 * math.cos(a), .55, 8)), (ZA(1250), u)]) for a in np.linspace(.6, 1.9, 6)])
    P.part("safety", turn_z([(ZA(1222), 6.2), (ZA(1224), 6.9), (ZA(1239), 6.9), (ZA(1241), 6.2)], 32, 0, AX))


# --------------------------------------------------------------------------- rounds and clip

TOP, PITCH, ZR, ROUNDS = AX - 14.4, 10.9, -185.4, 6                      # the uppermost round in the magazine, the way to the next, the rounds' rear end


def cartridge(P, y, x, z0, a, b, n=22):
    """6.5 x 52: case and its round-nosed bullet as parts a and b."""
    P.part(a, turn_z([(z0, 5.0), (z0 + .3, 5.7), (z0 + 1.3, 5.7), (z0 + 1.6, 4.9), (z0 + 2.6, 4.9), (z0 + 3.4, 5.66), (z0 + 42.4, 5.42), (z0 + 46.6, 3.78), (z0 + 52.5, 3.74)], n, x, y), turn_z([(z0 - 1, 2.5), (z0 + .25, 2.5)], 14, x, y))
    P.part(b, turn_z([(z0 + 48, 3.38), (z0 + 58, 3.38), (z0 + 64, 3.3), (z0 + 69, 2.95), (z0 + 72.6, 2.3), (z0 + 75, 1.45), (z0 + 76.3, .4)], n - 4, x, y))


def rounds(P):
    st = lambda i: .75 * (-1) ** i
    cartridge(P, TOP, st(0), ZR, "case", "bullet", 16 if SN else 26)
    for i in range(1, ROUNDS): cartridge(P, TOP - PITCH * i, st(i), ZR, "case_stack", "bullet_stack", 12 if SN else 18)
    # the clip of steel sheet: back and two sides, its lips over the first and the last round
    y0, y1 = TOP - PITCH * (ROUNDS - 1) - 4.4, TOP + 4.4
    z0, z1 = ZR - 1.3, ZR + 21.0
    sheet = [(-6.9, z1), (-6.9, z0 + 1), (-5.9, z0), (5.9, z0), (6.9, z0 + 1), (6.9, z1), (6.3, z1), (6.3, z0 + 1.2), (5.6, z0 + .6), (-5.6, z0 + .6), (-6.3, z0 + 1.2), (-6.3, z1)]
    m = (y0 + y1) / 2
    hollow = [across([(-9, q := round_poly([(z1 + 1, m - 23), (z1 + 1, m + 23), (z1 - 7, m + 17), (z1 - 7, m - 17)], [0, 0, 4, 4], 4)), (9, q)])] + [box(z0 - 1, z0 + .9, -2.4, 2.4, m + s * 21 - 6, m + s * 21 + 6) for s in (-1, 0, 1)]
    P.part("clip", vertical([(y0, sheet), (y1, sheet)]), *hollow)
    for y, s in ((y0, -1), (y1, 1)):
        for x in (-1, 1):
            P.part("clip", along([(z0 + .2, q := ccw([(x * 6.9, y - s * .6), (x * 6.6, y + s * 1.2), (x * 4.2, y + s * 2.4), (x * 3.8, y + s * 1.9), (x * 5.9, y + s * .8), (x * 6.3, y - s * .6)])), (z1 - 9, q)]))


# --------------------------------------------------------------------------- barrel, bands, nose, sights

def front(P):
    zr1 = ZA(1753)
    P.part("barrel", turn_z([(zr1 - 1, 14.9), (ZA(1760), 14.9), (ZA(1761), 14.2), (ZA(1763), 14.2), (ZA(1764), 14.9), (ZA(1768), 14.6), (ZA(1770), 13.4), (ZA(1838), 13.2), (ZA(1856), 12.4), (ZA(1884), 10.6), (ZA(1896), 10.3), (ZA(1960), 10.1), (ZA(2540), 8.8), (ZA(2850), 7.9), (ZA(3158), 7.4), (ZA(3200), 7.0), (ZA(3204), 6.6), (ZA(3254), 6.5), (ZA(3262), 6.1), (MUZ, 4.9)], 44, 0, AX), turn_z([(MUZ - 40, 3.3), (MUZ - 1.0, 3.3), (MUZ + 1, 4.4)], 24, 0, AX))
    # rear band with its screw, the sling's loop at the left
    b = lambda X, k: (ZA(X), whole(2456 + (X - 2456) * .5, k))
    P.part("bands", along([b(2430, .5), b(2431.6, 1.4), b(2484.4, 1.4), b(2486, .5)]), turn_z([(ZA(2420), 9.7), (ZA(2500), 9.7)], 32, 0, AX), along([b(2420, .02), b(2496, .02)]))
    w = ST_W(2440) + .1
    z, y = A((2463, 495)); P.part("screw", across([(w - 4, circ(z, y, 3.9, 24)), (w + .4, circ(z, y, 3.9, 24)), (w + 1.3, circ(z, y, 3.2, 24)), (w + 1.7, circ(z, y, 2.0, 24))]), "box(12.0,2.0,1.0) | rot(0,60,0) | move(%.3f,%.3f,%.3f)" % (z, -(w + 2.1), y))
    z0, y0, y1 = ZA(2458), AX + 1.0, AX - 31.0
    P.part("bands", tube([(-w + 2, y0 + 2, z0), (-w - 2.6, y0 + 1.2, z0), (-w - 4.6, y0 - 2.4, z0), (-w - 4.8, (y0 + y1) / 2, z0), (-w - 4.6, y1 + 2.4, z0), (-w - 2.6, y1 - 1.2, z0), (-w + 2, y1 - 2, z0)], 2.0, 12))
    for y in (y0 - .5, y1 + .5): P.part("bands", across([(-w - 2.2, circ(z0, y, 4.4, 20)), (-w - 1.4, circ(z0, y, 4.9, 20)), (-w + 2, circ(z0, y, 4.9, 20))]))
    # nose: a ring round the barrel, cheeks down both sides over the wood
    P.part("nose", turn_z([(ZA(2849), 9.4), (ZA(2852), 10.7), (ZA(2890), 10.7), (ZA(2897), 9.6)], 44, 0, AX), turn_z([(ZA(2840), 8.0), (ZA(2900), 8.0)], 34, 0, AX), box(ZA(2840), ZA(2900), -20, 20, 0, AX - 6))
    o = lambda k, q=0.0: oval(YA(2860, 449) - k, YA(2860, 528) + k, 16.9 - k + q, 44, 6.0, 0, 2.6)
    P.part("nose", along([(ZA(2822), o(.7)), (ZA(2824), o(0)), (ZA(2880), o(0, -.8)), (ZA(2890), o(.6, -1.2)), (ZA(2897), o(2.2, -1.4))]), turn_z([(ZA(2810), 8.0), (ZA(2910), 8.0)], 34, 0, AX), box(ZA(2810), ZA(2910), -2.3, 2.3, 0, YA(2860, 512)))
    ch = pts([(2756, 512, 6), (2752.6, 498, 4), (2752.6, 470, 4), (2762, 459.4, 7), (2828, 458, 1), (2828, 516), (2812, 514.6, 4)], 0, 4)
    for s in (-1, 1): P.part("nose", body(ch, *side(s, 14.6, 17.2), .5) if s > 0 else body(ch, -17.2, -14.6, .5))
    for X in (2778, 2863):
        for s in (-1, 1):
            z, y = A((X, 492)); x = (17.2 if X < 2800 else 16.6)
            P.part("screw", across(sorted([(s * (x - 3), circ(z, y, 3.9, 24)), (s * (x + .5), circ(z, y, 3.9, 24)), (s * (x + 1.4), circ(z, y, 3.2, 24)), (s * (x + 1.8), circ(z, y, 2.0, 24))])), "box(12.0,2.0,1.0) | rot(0,%d,0) | move(%.3f,%.3f,%.3f)" % (-45, z, -s * (x + 2.2), y))
    # holder of the folding bayonet
    P.part("lug", along([(ZA(2895), q := oval(AX + 5.6, YA(2930, 486), 9.0, 32, 4.0)), (ZA(2960), q), (ZA(2968), SH.inset(ccw(q), 1.2))]), turn_z([(ZA(2880), 7.55), (ZA(2990), 7.4)], 32, 0, AX))
    P.part("lug", body(pts([(2894, 482), (2960, 482), (2960, 487, 1), (2992, 487, 1), (2994, 484), (3003, 484, 1), (3003, 495, 1), (2990, 495, 1), (2986, 493), (2894, 493)], 0, 2), -3.2, 3.2, .5)); P.part("lug", body(pts([(2960, 469.6), (3004, 469.6, .6), (3004, 478.6, .6), (2960, 478.6)], 0, 2), -3.2, 3.2, .5))


def rear_sight(P):
    """Fixed sight: a sleeve on the barrel, its cap running over the handguard, a blade with a notch."""
    z0, z1 = ZA(1905), ZA(1963)
    bore = turn_z([(ZA(1890), 10.3), (ZA(2000), 9.95)], 30, 0, AX)
    # side plates in one piece round the barrel, with an ear over the handguard
    fl = pts([(1911.5, 446.5), (1911.5, 371, 1), (1921, 372, 2), (1927, 380, 5), (1935, 390, 6), (1952, 391, 3), (1987, 391, 1), (1988.6, 396, 1), (1974, 397, 4), (1966, 404, 6), (1962.6, 420, 5), (1962, 446.9)], 0, 4)
    P.part("rsight", body(fl, -11.4, 11.4, .5), bore, box(ZA(1900), ZA(2000), -8.0, 8.0, AX + 11.4, 90))
    # the arched cap
    c = lambda X, Y, k=0.0: (ZA(X), over(YA(X, Y) - k, AX + 9.4, 9.8 - k, 22))
    P.part("rsight", along([c(1914, 372.4), c(1930, 373.4), c(1984, 376.8), c(1987.6, 377.6, .8)]), bore)
    ramp = [(z0 + 2.4, AX + 14), (z0 + 2.4, REAR - .5), (ZA(1917), REAR - .8), (ZA(1924), YA(1924, 367)), (ZA(1932), YA(1932, 374.6)), (ZA(1940), AX + 14)]
    P.part("rsight", body(round_poly(ramp, [0, 0, 1.4, 2, 2, 0], 4), -7.0, 7.0, .8, 2), box(ZA(1900), ZA(1950), -2.6, 2.6, REAR - 4.4, 90))
    half = [(9.0, AX + 9), (9.0, AX + 15.0), (7.6, AX + 18.6), (5.6, REAR - .9), (4.6, REAR), (1.65, REAR), (.75, REAR - 2.6), (0, REAR - 2.75)]
    prof = half
    blade = ccw(prof + [(-x, y) for x, y in prof[::-1] if x > 1e-6])
    P.part("rsight", along([(z0, blade), (z0 + 3.0, blade)]), turn_z([(z0 - 3, 9.9), (z0 + 9, 9.9)], 30, 0, AX))
    for s in (-1, 1): P.part("screw", across(sorted([(s * 9.0, circ(*A((1950, 406)), 2.4, 18)), (s * 11.5, circ(*A((1950, 406)), 2.4, 18)), (s * 11.8, circ(*A((1950, 406)), 1.9, 18))])))


def front_sight(P):
    P.part("fsight", turn_z([(ZA(3158), 7.4), (ZA(3160), 8.2), (ZA(3199), 8.2), (ZA(3201), 7.4)], 40, 0, AX))
    P.part("fsight", body(pts([(3159, 446), (3159, 416, 1), (3165, 413.4, 1), (3197, 413.4, 1), (3200.6, 417, 1), (3201.4, 446)], 0, 3), -4.4, 4.4, .5))
    # the post, a rounded blade seen from the side; slimmer than the real one, so that light stays beside it in the notch
    p = [(ZA(3164), YA(3164, 415)), (ZA(3166.6), YA(3166, 406)), (ZA(3172), FRONT - .55), (ZA(3178), FRONT), (ZA(3186), FRONT), (ZA(3193), FRONT - 1.0), (ZA(3197.4), YA(3197, 408)), (ZA(3199), YA(3199, 415))]
    P.part("fsight", across([(-1.55, SH.inset(ccw(q := round_poly(p, [0, 1, 2, 2, 2, 2, 1, 0], 3)), .9)), (-1.0, ccw(q)), (1.0, ccw(q)), (1.55, SH.inset(ccw(q), .9))]))


# --------------------------------------------------------------------------- the long rifle: wood, bands, nose, sights

def hull(q):
    """Outer outline round all points."""
    q = sorted({(round(a, 4), round(b, 4)) for a, b in q}); o = []
    for r in (q, q[::-1]):
        h = []
        for p in r:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        o += h[:-1]
    return o


def mm91(q, r=0.0, n=3):
    """(X, mm above the bore[, radius]) -> outline (z, y)."""
    return round_poly([(ZA(u[0]), AX + u[1]) for u in q], [u[2] if len(u) > 2 else r for u in q], n)


ph91 = lambda q, r=0.0, n=3: mm91([(*F91(*u[:2]), *u[2:]) for u in q], r, n)                                     # the same from pixels of m91_nra_r.jpg
BUTT91 = lambda: [(z, y) for y, z in _ZI] + [(ZI(200), AX), (ZA(20), AX), (ZA(20), AX - 190), (ZI(-200), AX - 190)]


def stock_l(P):
    S = [148, 160, 175, 195, 220, 250, 320, 420, 520, 620, 720, 790, 820, 836, 848, 858, 868, 880, 895, 915, 940, 970, 1005, 1040, 1070, 1100, 1130, 1160, 1200, 1240, 1290, 1340, 1400, 1500, 1610, 1700, 1800, 1900, 2000, 2110, 2250, 2400, 2550, 2690, 2727, 2735, 2860, 3050, 3250, 3450, 3600, 3745]
    z0, z1 = ZA(1246), ZA(1756)
    well = pts([(1352, 420), (1352, 720), (1692, 720), (1692, 420)])
    right = mm91([(1352, 12), (1354, 4), (1362, -2.4, 3), (1376, -4.8, 2), (1588, -4.8, 3), (1606, -2.4, 3), (1616, 2, 1), (1618, 12)], 0, 5)
    q0 = lambda w, a, b: [(-w, a), (w, a), (w, b), (-w, b)]
    cuts = [across([(-10.1, well), (10.1, well)]), across([(-4.4, q := pts([(1218, 430), (1218, 640), (1290, 640), (1290, 430)])), (4.4, q)]),
            turn_z([(z0, 15.0), (z1, 16.6)], 36, 0, AX), box(z0, z1, -16.4, 16.4, AX - 5.5, 90), turn_z([(ZA(1610), 18.0), (z1, 18.0)], 40, 0, AX), turn_z([(ZA(1060), 9.6), (z0 + 1, 9.6)], 28, 0, AX), box(ZA(1060), z0 + 1, -9.6, 9.6, AX, 90),
            across([(6, right), (45, right)]), turn_z([(z1 - 2, 14.2), (ZA(1900), 12.4), (ZA(2110), 10.4), (ZA(2800), 9.0), (ZA(3760), 7.2)], 34, 0, AX), along([(z1 - 2, q0(14.2, AX, 90)), (ZA(1900), q0(12.4, AX, 90)), (ZA(2110), q0(10.4, AX, 90)), (ZA(2800), q0(9.0, AX, 90)), (ZA(3760), q0(7.2, AX, 90))]),
            box(z1 - 2, ZA(2118.5), -12.2, 12.2, AX - 1.5, 90), across([(14, q := mm91([(1380, 12), (1380, -6.4, 1.6), (1428, -6.4, 1.6), (1428, 12)], 0, 4)), (45, q)]), box(ZA(1216), ZA(1249), 8, 45, AX - 11.6, 90),
            across([(-30, q := BUTT91()), (30, q)])]
    P.part("wood_stock", along([(ZA(X), sec(X)) for X in S]), *cuts)
    # butt plate
    yb, yt = AX - 163.0, AX - 43.2; R = []
    for t, w in ((0, 7.5), (.011, 12.4), (.035, 16.0), (.072, 17.7), (.15, 18.5), (.33, 19.0), (.52, 19.0), (.70, 18.8), (.81, 18.5), (.86, 18.1), (.898, 17.3), (.935, 15.4), (.965, 12.6), (.986, 9.2), (1, 6.2)):
        y = yb + t * (yt - yb); z = ZI(y); R.append((y, round_poly([(-w, z + .1), (-w, z - 2.4), (w, z - 2.4), (w, z + .1)], [0, 1.4, 1.4, 0], 3)))
    P.part("bplate", vertical(R))
    for t in (.17, .80):
        y = yb + t * (yt - yb); z = ZI(y) - 2.3
        P.part("screw", along([(z - .5, circ(0, y, 3.6, 18)), (z + .2, circ(0, y, 4.5, 18)), (z + 3, circ(0, y, 4.5, 18))]), box(z - 2, z + .5, -7, 7, y - .55, y + .55))
    # sling swivel below the butt
    b = lambda X, k: (X, ST_B(X) - AX + k)
    P.part("bands", body(mm91([b(452, 3), b(452, -1.0), b(470, -2.2), b(545, -2.2), b(563, -1.0), b(563, 3)], .3, 2), -7.6, 7.6, .8))
    z, y = mm91([F91(358, 1128)])[0]; P.part("bands", across([(-5.4, circ(z, y, 4.0, 20)), (-4.8, circ(z, y, 4.6, 20)), (4.8, circ(z, y, 4.6, 20)), (5.4, circ(z, y, 4.0, 20))])); P.part("bands", body([(z - 3.4, y), (z + 3.4, y), (z + 3.4, y + 7), (z - 3.4, y + 7)], -3.6, 3.6, .4))
    P.part("bands", tube([(0, v, u) for u, v in mm91([F91(*q) for q in ((356, 1137), (328, 1139), (319, 1145), (317, 1154), (322, 1160), (352, 1164), (380, 1164.5), (389, 1158), (391, 1148), (384, 1139), (356, 1137))])], 1.75, 10))
    # handguard from the sight through the rear band
    h = lambda X, k=0.0: (ZA(X), over(HG_T(X) - k, WOOD + .12, HG_W(X) - k, 26))
    P.part("wood_hguard", along([h(2119.5, .9), h(2122), h(2203), h(2350), h(2500), h(2640), h(2727), h(2735), h(2752), h(2764), h(2771), h(2776), h(2779.5)]), turn_z([(ZA(2100), 10.3), (ZA(2800), 8.9)], 30, 0, AX))


def front_l(P):
    zr1 = ZA(1753)
    flats = [along([(ZA(1771), q := [(12.4 * math.cos(t) - v * math.sin(t) + u * math.cos(t), AX + 12.4 * math.sin(t) + v * math.cos(t) + u * math.sin(t)) for u, v in ((0, -5.14), (6, -5.14), (6, 5.14), (0, 5.14))]), (ZA(1838), q)]) for t in np.radians((0, 45, 90, 135, 180))]
    P.part("chamber", turn_z([(zr1 - 1, 14.9), (ZA(1760), 14.9), (ZA(1761), 14.2), (ZA(1763), 14.2), (ZA(1764), 14.9), (ZA(1768), 14.6), (ZA(1770), 13.4), (ZA(1840), 13.4), (ZA(1856), 12.4)], 40, 0, AX), *flats)
    P.part("barrel", turn_z([(ZA(1855), 12.4), (ZA(1890), 11.0), (ZA(2110), 9.9), (ZA(2790), 8.5), (ZA(3063), 7.9), (ZA(3415), 7.3), (ZA(3700), 6.9), (ZA(4008), 6.5), (ZA(4019), 6.2), (ZA(4026), 5.5), (MUZ, 4.6)], 40, 0, AX), turn_z([(MUZ - 40, 3.3), (MUZ - 1.0, 3.3), (MUZ + 1, 4.4)], 22, 0, AX))
    # rear band, its cross screw, the spring at the right in front of it, the swivel below
    b = lambda X, k: (ZA(X), whole(X, k))
    P.part("bands", along([b(2690, .5), b(2692, 1.5), b(2729.5, 1.5), b(2731.5, .5)]), turn_z([(ZA(2680), 9.0), (ZA(2740), 9.0)], 30, 0, AX), along([b(2680, .02), b(2740, .02)]))
    w = ST_W(2690) + .9; z, y = mm91([(2712, -9.6)])[0]
    for s in (-1, 1): P.part("screw", across(sorted([(s * (w - 3), circ(z, y, 2.6, 18)), (s * (w + .5), circ(z, y, 2.6, 18)), (s * (w + 1.0), circ(z, y, 2.0, 18))])))
    P.part("bands", body(mm91([(2730, -10.6), (2746, -9.9), (2764, -10.6), (2880, -11.0, .8), (2887, -12.6, .8), (2880, -14.2, .8), (2764, -13.8), (2746, -14.6), (2730, -13.8)], 0, 2), 11, 14.9, .5))
    yb = ST_B(2690) - 1.3; z = ZA(2711)
    P.part("bands", body(round_poly([(z - 4.4, yb + 2), (z + 4.4, yb + 2), (z + 4.4, yb - 4.4), (z - 4.4, yb - 4.4)], [0, 0, 3.8, 3.8], 5), -6.6, 6.6, .7))
    P.part("bands", tube([(0, yb - 2.6, z), (-9.4, yb - 2.6, z), (-12.4, yb - 4.6, z), (-13.0, yb - 9, z), (-11.8, yb - 19, z), (-9.4, yb - 22, z), (9.4, yb - 22, z), (11.8, yb - 19, z), (13.0, yb - 9, z), (12.4, yb - 4.6, z), (9.4, yb - 2.6, z), (0, yb - 2.6, z)], 1.7, 10))
    # nose: one sleeve round barrel and wood, a tongue of it running back over the barrel
    o = lambda k: SH.inset(ccw(hull(circ(0, AX, 8.5, 40) + oval(AX + 1.2, AX - 25.3, 14.0, 40, 3.2, 0, 2.3))), k) if k else ccw(hull(circ(0, AX, 8.5, 40) + oval(AX + 1.2, AX - 25.3, 14.0, 40, 3.2, 0, 2.3)))
    P.part("nose", along([(ZA(3696), o(.6)), (ZA(3698), o(0)), (ZA(3822), o(0)), (ZA(3827), o(.7)), (ZA(3829), o(1.6))]), turn_z([(ZA(3680), 7.0), (ZA(3850), 7.0)], 30, 0, AX), across([(-30, q := mm91([(3680, 6.0), (3722, 4.2, 3), (3739, 0, 3), (3739, -40), (3680, -40)], 0, 4)), (30, q)]), across([(-30, q := mm91([(3808, -40), (3808, -25.4), (3818, -23.6), (3825, -20), (3829.5, -14), (3840, -14), (3840, -40)], 0, 2)), (30, q)]))
    z, y = mm91([(3778, -7.6)])[0]
    for s in (-1, 1): P.part("screw", across(sorted([(s * 10, circ(z, y, 3.7, 24)), (s * 14.2, circ(z, y, 3.7, 24)), (s * 15.0, circ(z, y, 3.0, 24)), (s * 15.3, circ(z, y, 2.0, 24))])), "box(12.0,2.0,1.0) | rot(0,%d,0) | move(%.3f,%.3f,%.3f)" % (30, z, -s * 15.8, y))
    # rail for the bayonet, cleaning rod
    T = [(-3.4, AX - 23), (3.4, AX - 23), (3.4, AX - 27.4), (6.2, AX - 27.4), (6.2, AX - 30.4), (-6.2, AX - 30.4), (-6.2, AX - 27.4), (-3.4, AX - 27.4)]
    P.part("lug", along([(ZA(3741), SH.inset(ccw(T), .4)), (ZA(3743), ccw(T)), (ZA(3806), ccw(T)), (ZA(3808), SH.inset(ccw(T), .4))])); P.part("lug", body(mm91([(3739, -23), (3739, -30.8, .6), (3750, -30.8, .6), (3750, -23)], 0, 2), -6.6, 6.6, .4))
    y = AX - 17.0
    P.part("lug", turn_z([(ZA(3815), 1.9), (ZA(3898), 1.9), (ZA(3910), 2.9), (ZA(3978), 2.9), (ZA(3984), 2.3), (ZA(3988), 1.2)], 16, 0, y), across([(-5, q := round_poly([(ZA(3926), y - 1.2), (ZA(3966), y - 1.2), (ZA(3966), y + 1.2), (ZA(3926), y + 1.2)], 1.1, 3)), (5, q)]))


def rear_sight_l(P):
    """Quadrant sight: a leaf with the notch at its rear end between two toothed arcs with the ranges, 6 to 14 at the right, 7 to 13 at the left; a push button at the left holds it."""
    bore = turn_z([(ZA(1840), 12.0), (ZA(1895), 11.0), (ZA(2140), 9.8)], 30, 0, AX)
    P.part("rsight", body(mm91([(1862, 3), (1862, 18, 1), (2092, 18, 1), (2092, 3)], 0, 2), -9.6, 9.6, .3), bore)
    side_ = mm91([(1853, 9.0, .6), (1853, 23.4, .6), (1868, 23.0, 1), (1893, 22.0), (1975, 21.6), (2000, 22.4), (2026, 26.0, 3), (2050, 29.4, 4), (2068, 30.6, 5), (2086, 29.6, 5), (2106, 25.6, 5), (2117, 19.0, 4), (2118, 12.0, 2), (2110, 8.0, 2), (2085, 6.2), (2000, 6.4), (1890, 8.4)], 0, 3)
    for s in (-1, 1): P.part("rsight", body(side_, *side(s, 9.5, 11.7), .35), bore)
    arc = mm91([(1974, 16), (1974, 21.8, .5), (2000, 23.0), (2026, 26.6, 3), (2050, 30.0, 4), (2068, 31.2, 5), (2086, 30.2, 5), (2105, 26.4, 5), (2114, 20, 3), (2114, 16)], 0, 3)
    for s in (-1, 1): P.part("rsight", body(arc, *side(s, 6.6, 11.2), .3))
    P.part("rsight", body(mm91([(1966, 15), (1966, 22.0, .6), (2084, 22.0, .6), (2084, 15)], 0, 2), -6.5, 6.5, .4)); P.part("rsight", body(mm91([(1880, 15), (1880, 22.4, .6), (1970, 22.4, .6), (1970, 15)], 0, 2), -9.4, 9.4, .4))
    # the notch, leaning back
    n = [(1854, REAR - AX - .9, .6), (1858, REAR - AX, .4), (1869, REAR - AX, .6), (1890, 19.6, 1), (1890, 14), (1862, 14), (1861, 19)]
    vee = [(-2.3, REAR + .4), (0, REAR - 2.7), (2.3, REAR + .4), (2.3, 95), (-2.3, 95)]
    P.part("rsight", body(mm91(n, 0, 3), -9.8, 9.8, .6), along([(ZA(1845), vee), (ZA(1896), vee)]))
    for X, v, r in ((1896, 16.2, 2.6), (1866, 14.6, 1.5), (2024, 11.8, 1.6)):
        z, y = mm91([(X, v)])[0]
        for s in (-1, 1): P.part("screw", across(sorted([(s * 10, circ(z, y, r, 16)), (s * 12.0, circ(z, y, r, 16)), (s * 12.3, circ(z, y, r * .8, 16))])), box(z - .35, z + .35, *side(s, 12.05, 14), y - 4, y + 4))
    z, y = mm91([(2084, 17.6)])[0]
    P.part("screw", across([(10, circ(z, y, 3.6, 20)), (12.6, circ(z, y, 3.6, 20)), (13.0, circ(z, y, 3.0, 20))]), box(z - .5, z + .5, 12.3, 14, y - 5, y + 5)); P.part("rsight", across([(-19.2, circ(z, y, 4.4, 24)), (-18.4, circ(z, y, 5.3, 24)), (-14.6, circ(z, y, 5.3, 24)), (-14.2, circ(z, y, 4.0, 24)), (-10, circ(z, y, 4.0, 24))]))


def front_sight_l(P):
    P.part("fsight", turn_z([(ZA(3913), 6.6), (ZA(3915), 8.0), (ZA(3965), 8.0), (ZA(3967), 6.6)], 36, 0, AX))
    P.part("fsight", body(mm91([(3905, 5), (3903, 10.2, 1), (3907, 11.6, 1), (3955, 11.6, 1.4), (3960, 8, 1), (3960, 5)], 0, 3), -4.6, 4.6, .6))
    q = mm91([(3913, 11), (3910, 13.4, .6), (3916, FRONT - AX, .8), (3936, FRONT - AX, 1.6), (3947, 14.8, 1.6), (3951, 11)], 0, 3)
    P.part("fsight", across([(-1.6, SH.inset(ccw(q), .9)), (-1.0, ccw(q)), (1.0, ccw(q)), (1.6, SH.inset(ccw(q), .9))]))


# --------------------------------------------------------------------------- the Amigues telescope

TUBE = (-24.0, AX + 39.0)                                                  # its axis: beside the action, so that the clip can go in
SY = lambda y: AX + (153 - y) * .65                                      # heights on the drawing (as wide as 602 pixels)
SZ = lambda x: float(np.interp(x, (140, 285, 464, 500, 690), (-3.0, -82.0, -208.0, -219.0, -311.0)))        # its columns
SCUT = lambda a, b, ra, rb: turn_z([(a, ra), (b, rb)], 26, *TUBE)


def telescope(P):
    t = lambda name, q, *cut, n=24: P.part(name, turn_z([(SZ(x), r) for x, r in q][::-1], n, *TUBE), *cut)
    kn = lambda r, d, m: [(TUBE[0] + (r - (d if j % 2 else 0)) * math.cos(math.pi * j / m), TUBE[1] + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / m)) for j in range(2 * m)]
    t("scope", [(190, 11.3), (502, 11.3)], SCUT(SZ(192), SZ(188), 9.6, 9.6))
    t("brass", [(150.4, 12.6), (152, 13.1), (190, 12.8), (192, 12.2)], SCUT(SZ(170), SZ(148), 10.6, 11.6))
    t("scope", [(500, 11.3), (503, 11.9), (516, 13.4), (518.4, 13.4)]); t("scope", [(531.6, 13.4), (534, 13.4), (544, 11.9), (545, 11.9)]); t("scope", [(544.6, 11.4), (553, 11.4), (556, 11.8), (629, 17.8), (632, 18.0), (671, 17.9)], SCUT(SZ(674), SZ(660), 16.4, 15.2), n=40)
    P.part("brass", along([(SZ(532), kn(13.8, 0, 22)), (SZ(531), kn(14.7, .5, 22)), (SZ(519), kn(14.7, .5, 22)), (SZ(518), kn(13.8, 0, 22))]))
    t("brass", [(670.6, 17.9), (676, 17.7), (678, 16.9)], turn_z([(SZ(682), 15.6), (SZ(668), 14.4)], 40, *TUBE), n=40)
    t("lens", [(663, 15.6), (665, 15.6)], n=40); t("lens", [(167, 10.9), (169, 10.9)], n=22)
    # rings at the front, the spring that takes the recoil, its brass ring, a strap
    for a, b, rr in ((256, 267.6, 14.0), (272.4, 287, 14.6), (453, 474, 14.4)): t("mount", [(a, rr - .7), (a + 1.2, rr), (b - 1.2, rr), (b, rr - .7)])
    w = 5; t("mount", [(287 + (330 - 287) * (i + f) / w, rr) for i in range(w) for f, rr in ((.1, 11.6), (.45, 13.1), (.8, 11.6))], n=16)
    t("brass", [(329, 13.2), (330, 13.8), (337, 13.8), (338, 13.2)]); t("mount", [(362, 12.4), (363, 12.9), (370, 12.9), (371, 12.4)])
    X, Y = TUBE
    P.part("mount", body(round_poly([(SZ(480), Y - 17.4), (SZ(246), Y - 17.4), (SZ(246), Y - 11.6), (SZ(480), Y - 11.6)], .8, 2), X - 4.6, X + 4.6, .6))
    # bases screwed to ring and bridge, the mounts' feet slid over them, thumb screws below
    for a, b, f0, f1, sx in ((263, 304, 263, 303, 279), (435, 486, 447, 485, 464)):
        P.part("mount", body(round_poly([(SZ(b), AX + 5), (SZ(a), AX + 5), (SZ(a), AX + 18.6), (SZ(b), AX + 18.6)], .6, 2), -20.4, -12.4, .5))
        P.part("mount", along([(SZ(f1), q := round_poly([(-27.6, AX + 7.0), (-19.0, AX + 7.0), (-19.0, AX + 16.8), (-19.4, AX + 21.6), (-27.6, AX + 21.6)], [1, 0, 0, 1, 1], 3)), (SZ(f0), q)]))
        zc = SZ(sx); P.part("mount", body([(zc - 5.2, AX + 20), (zc + 5.2, AX + 20), (zc + 6.4, Y - 13), (zc - 6.4, Y - 13)], X - 4.2, X + 4.2, .7))
        for dz in (-10.4, 10.4): P.part("screw", turn_x([(-28.3, 1.9), (-27.9, 2.4), (-25, 2.4)], 14, zc + dz * (.8 if a > 300 else 1), AX + 14.4))
        k = lambda r, d: [(zc + (r - (d if j % 2 else 0)) * math.cos(math.pi * j / 9), AX + 3.6 + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / 9)) for j in range(18)]
        P.part("screw", across([(-31.4, k(5.2, 0)), (-30.8, k(5.9, .3)), (-26.6, k(5.9, .3)), (-26.0, k(5.2, 0))]), box(zc - .6, zc + .6, -33, -30.6, AX - 5, AX + 12)); P.part("mount", turn_x([(-27, 3.4), (-15, 3.4)], 14, zc, AX + 3.6))
    # the range drum on the rear mount
    zc = SZ(464); v = lambda r, y0, y1, n=22, b=.6: vertical([(y0, circ(X, zc, r, n)), (y1 - b, circ(X, zc, r, n)), (y1, circ(X, zc, r - b, n))])
    P.part("mount", body([(zc - 5.6, Y + 10), (zc + 5.6, Y + 10), (zc + 5.6, Y + 23.6), (zc - 5.6, Y + 23.6)], X - 5.6, X + 5.6, .8)); P.part("brass", v(8.6, Y + 23, Y + 25.4))
    kd = lambda r, d: [(X + (r - (d if j % 2 else 0)) * math.cos(math.pi * j / 14), zc + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / 14)) for j in range(28)]
    P.part("brass", vertical([(Y + 25, kd(9.4, 0)), (Y + 25.6, kd(10.2, .4)), (Y + 30.4, kd(10.2, .4)), (Y + 31, kd(9.4, 0))])); P.part("screw", v(3.4, Y + 30.4, Y + 32.6, 16)); P.part("mount", body([(zc - 13, Y + 25.6), (zc - 5, Y + 25.6), (zc - 5, Y + 27.6), (zc - 13, Y + 27)], X - 1.4, X + 1.4, .3))
    P.part("screw", turn_x([(X - 15.6, 2.6), (X - 15.1, 3.3), (X - 12, 3.3)], 18, zc, Y + 1.5), box(zc - .5, zc + .5, X - 17, X - 14.9, Y - 6, Y + 9))


def telescope_world(P, k):
    n = (12, 8, 5, 4)[k]; q = [(151, 12.9), (191, 12.8), (192, 11.3), (502, 11.3), (525, 13.9), (550, 11.6), (631, 17.9), (677, 17.6)] if k == 0 else [(151, 12.6), (505, 11.8), (550, 12.6), (631, 17.9), (677, 17.6)] if k < 3 else [(151, 12), (677, 16)]
    P.part("scope", turn_z([(SZ(x), r) for x, r in q][::-1], n, *TUBE)); X, Y = TUBE
    for a, b in ((263, 304), (443, 486)): P.part("mount", body([(SZ(b), AX + 5), (SZ(a), AX + 5), (SZ(a), Y - 8), (SZ(b), Y - 8)], -27.4, -15.0, 0))
    if k < 2:
        for a, b, rr in ((256, 287, 14.4), (453, 474, 14.4)): P.part("mount", turn_z([(SZ(b), rr), (SZ(a), rr)], n, *TUBE))
        zc = SZ(464); P.part("mount", body([(zc - 5.6, Y + 8), (zc + 5.6, Y + 8), (zc + 5.6, Y + 25), (zc - 5.6, Y + 25)], X - 5.6, X + 5.6, 0)); P.part("brass", vertical([(Y + 24.6, circ(X, zc, 10, n)), (Y + 31, circ(X, zc, 9.8, n))]))
    if k == 0:
        P.part("lens", turn_z([(SZ(677) - .4, 15), (SZ(670), 15)], 10, *TUBE)); P.part("lens", turn_z([(SZ(158), 10.6), (SZ(151) + .4, 10.6)], 8, *TUBE))


def script():
    P = Script()
    (stock_l if L else stock)(P); receiver(P); guard(P); bolt(P); cocking(P); rounds(P); (front_l if L else front)(P); (rear_sight_l if L else rear_sight)(P); (front_sight_l if L else front_sight)(P)
    if SN: telescope(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]


def wood_world(P, k, n):
    S = ([152, 175, 210, 260, 500, 720, 800, 836, 850, 868, 890, 940, 1005, 1070, 1130, 1200, 1290, 1500, 1753, 2110, 2500, 2728], [152, 200, 500, 800, 840, 875, 940, 1070, 1200, 1290, 1753, 2110, 2728], [150, 830, 880, 1070, 1290, 1753, 2728], [150, 830, 1070, 1290, 3745])[k]
    f = lambda X: (ZA(X), oval(ST_T(max(X, 200)), ST_B(X), ST_W(X), n, 2.5 + 2.0 * min(max((X - 1030) / 200, 0), 1), 0, 2.4))
    cut = [across([(-30, q := [(z, y) for y, z in (_ZI if k == 0 else _ZI[::4] + _ZI[-1:])] + [(ZI(200), AX), (ZA(20), AX), (ZA(20), AX - 190), (ZI(-200), AX - 190)]), (30, q)])] if k < 2 else []
    if k == 0: cut += [across([(17, q := mm91([(1352, 12), (1352, 2), (1372, -4.8), (1592, -4.8), (1618, 2), (1618, 12)])), (45, q)])]
    P.part("wood_stock", along([f(X) for X in S]), *cut)
    if k < 3: P.part("wood_stock", along([f(X) for X in ((2733, 3250, 3742) if k == 0 else (2733, 3742))]))
    h = lambda X: (ZA(X), over(HG_T(X), WOOD - .5, HG_W(X), (10, 6, 4, 2)[k])); P.part("wood_hguard", along([h(X) for X in ((2119, 2350, 2640, 2728, 2735, 2766, 2777) if k == 0 else (2119, 2728, 2735, 2775) if k < 2 else (2119, 2770))]))


def steel_world(P, k, m, n):
    B = [(ZA(1752), 14.8), (ZA(1768), 14.6), (ZA(1770), 13.2), (ZA(1840), 13.2), (ZA(1890), 11.0), (ZA(2790), 8.5), (ZA(3700), 6.9), (ZA(4018), 6.4), (MUZ, 5.4)] if k < 2 else [(ZA(1752), 13), (ZA(1888), 10.6), (ZA(2790), 8.5), (MUZ, 6.6)]
    P.part("barrel", turn_z(B, m, 0, AX), *([turn_z([(MUZ - 12, 3.4), (MUZ + 1, 3.4)], 10, 0, AX)] if k == 0 else []))
    o = lambda a: ccw(hull(circ(0, AX, 8.5, m) + oval(AX + 1.2, AX - 25.3, 14.0, m, 3.2, 0, 2.3))); P.part("nose", along([(ZA(3739), o(0)), (ZA(3826), o(0))]))
    if k < 2:
        P.part("bands", along([(ZA(X), whole(X, 1.4, (12, 6)[k])) for X in (2690, 2731)])); P.part("nose", along([(z, arch(8.4, AX + 8.4, AX + 3, (8, 5)[k])) for z in (ZA(3697), ZA(3745))]))
        P.part("lug", box(ZA(3740), ZA(3808), -6, 6, AX - 30.4, AX - 24)); P.part("lug", turn_z([(ZA(3815), 1.9), (ZA(3904), 1.9), (ZA(3912), 2.8), (ZA(3986), 2.6)] if k == 0 else [(ZA(3815), 2.0), (ZA(3986), 2.4)], (8, 4)[k], 0, AX - 17))
        P.part("rsight", body(mm91([(1853, 8), (1853, 23), (1975, 21.6), (2026, 26), (2066, 30.6), (2106, 25.6), (2118, 12), (2110, 8)] if k == 0 else [(1853, 8), (1853, 23), (1985, 21.6), (2066, 30.6), (2114, 18), (2110, 8)]), -11.6, 11.6, .4 if k == 0 else 0), *([across([(-6.6, q := mm91([(1960, 22.2), (1960, 40), (2130, 40), (2130, 22.2)])), (6.6, q)])] if k == 0 else []))
        P.part("rsight", body(mm91([(1854, 20), (1856, REAR - AX), (1869, REAR - AX), (1888, 20)]), -9.6, 9.6, 0))
        yb, z = ST_B(2690) - 1.3, ZA(2711); q = [(-6, yb - 2.4, z), (-12.4, yb - 5, z), (-11.6, yb - 20, z), (0, yb - 22, z), (11.6, yb - 20, z), (12.4, yb - 5, z), (6, yb - 2.4, z)]; P.part("bands", tube(q if k == 0 else q[1::2], 1.8, (6, 3)[k])); P.part("bands", box(z - 4, z + 4, -6.4, 6.4, yb - 4.2, yb + 2))
        q = [(0, v, u) for u, v in mm91([F91(*q) for q in ((352, 1137), (320, 1143), (318, 1158), (352, 1164), (386, 1162), (391, 1147), (364, 1137))])]; P.part("bands", tube(q if k == 0 else q[1:6:2], 1.8, (6, 3)[k])); z, y = mm91([F91(358, 1128)])[0]; P.part("bands", box(z - 4, z + 4, -5, 5, y - 4, y + 7))
    if k < 3: P.part("fsight", body(mm91([(3905, 4), (3905, 11.4), (3916, FRONT - AX), (3936, FRONT - AX), (3948, 14.4), (3960, 9), (3960, 4)] if k < 2 else [(3905, 4), (3916, FRONT - AX), (3936, FRONT - AX), (3960, 4)]), *((-2.6, 2.6, .9) if k == 0 else (-2.6, 2.6, 0))))
    if k == 0:
        P.part("fsight", turn_z([(ZA(3914), 8.0), (ZA(3966), 8.0)], 14, 0, AX)); P.part("bands", body(mm91([(2730, -10.4), (2880, -11), (2886, -12.6), (2880, -14.2), (2730, -14)]), 11, 14.9, 0))
        z, y = mm91([(3778, -7.6)])[0]; P.part("screw", across([(-15.2, circ(z, y, 3.4, 10)), (15.2, circ(z, y, 3.4, 10))])); z, y = mm91([(2084, 17.6)])[0]; P.part("rsight", across([(-19, circ(z, y, 5.2, 10)), (13, circ(z, y, 3.8, 10))]))
        yb, yt, R = AX - 162.6, AX - 43.6, []
        for t, w in ((0, 9.5), (.03, 15.6), (.09, 18.0), (.4, 19.0), (.8, 18.5), (.9, 17.2), (.965, 12.6), (1, 6.6)):
            y = yb + t * (yt - yb); z = ZI(y); R.append((y, [(-w, z + .1), (-w, z - 1.4), (-w + 1.4, z - 2.5), (w - 1.4, z - 2.5), (w, z - 1.4), (w, z + .1)]))
        P.part("bplate", vertical(R))


# --------------------------------------------------------------------------- the carried model: closed simple solids

def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (16, 10, 6, 4)[k]; b_ = .5 if k == 0 else 0; m = (14, 9, 6, 4)[k]
    if L: wood_world(P, k, n)
    else:
        S = ([199, 300, 500, 700, 770, 800, 822, 850, 890, 940, 1000, 1070, 1160, 1250, 1500, 1690, 1965, 2434], [199, 500, 770, 822, 860, 940, 1070, 1250, 1690, 2434], [200, 770, 850, 1070, 1250, 1690, 2434], [200, 800, 1070, 1250, 2830])[k]
        top = lambda X: ST_T(max(X, 252)) if X < 2436 else FR_T(X)
        s = lambda X: (ZA(X), oval(top(X), ST_B(X) if X < 2436 else FR_B(X), (ST_W(X) if X < 2436 else FR_W(X)), n, 2.5 + 2.0 * min(max((X - 1030) / 200, 0), 1), 0, 2.4))
        cut = [across([(-30, q := [(z, y) for y, z in (_ZI if k == 0 else _ZI[::4] + _ZI[-1:])] + [(ZA(253), AX), (ZA(100), AX), (ZA(100), AX - 175), (ZA(273), AX - 175)]), (30, q)])] if k < 2 else []
        if k == 0: cut += [across([(17, q := pts([(1352, 400), (1352, 446), (1372, 459), (1592, 460), (1618, 444), (1618, 400)])), (45, q)])]
        P.part("wood_stock", along([s(X) for X in S]), *cut)
        if k < 3: P.part("wood_stock", along([s(2437), s(2830)]))
        h = lambda X: (ZA(X), over(HG_T(X), WOOD - .5, HG_W(X), (10, 6, 4, 2)[k]))
        P.part("wood_hguard", along([h(X) for X in ((1966, 2200, 2440, 2500, 2532, 2541) if k == 0 else (1966, 2440, 2538) if k < 3 else (1966, 2520))]))
    # steel
    if k < 2 and not L:
        r = lambda X: (ZA(X), whole(2456 + (X - 2456) * .5, 1.3, (12, 6)[k])); P.part("bands", along([r(2430), r(2486)]))
    if not L: P.part("barrel", turn_z([(ZA(1752), 14.8), (ZA(1768), 14.6), (ZA(1770), 13.4), (ZA(1840), 13.2), (ZA(1888), 10.4), (ZA(2540), 8.8), (ZA(3200), 7.2), (ZA(3204), 6.6), (MUZ, 6.4)] if k < 2 else [(ZA(1752), 13), (ZA(1888), 10.4), (MUZ, 7)], m, 0, AX), *([turn_z([(MUZ - 12, 3.4), (MUZ + 1, 3.4)], 10, 0, AX)] if k == 0 else []))
    P.part("receiver", turn_z([(ZA(1617), 17.7), (ZA(1753), 17.7)], (24, 12, 7, 5)[k], 0, AX))
    br = lambda z: (z, oval(AX + 16, AX - 12, 16.0, (18, 9, 6, 4)[k], 2.6)); P.part("receiver", along([br(ZA(1249)), br(ZA(1357))]), *([box(ZA(1240), ZA(1360), -6.3, 6.4, AX + 7.6, 90)] if k == 0 else []))
    if k < 2:
        P.part("bolt", turn_z([(ZA(1243), RB), (ZA(1620), RB)], (16, 8)[k], 0, AX)); P.part("receiver", body(pts([(1354, 470), (1354, 380), (1376, 394.6), (1590, 396), (1619, 378), (1619, 470)]), -15.9, -9.4, 0)); P.part("receiver", box(ZA(1352), ZA(1619), 9.0, 15.9, AX - 16, AX - 10))
        P.part("cocking", turn_z([(ZA(1090), 8.6), (ZA(1100), 8.8), (ZA(1172), 9.2)], (14, 8)[k], 0, AX)); P.part("cocking", turn_z([(ZA(1170), 4.6), (ZA(1244), 4.6)], (10, 6)[k], 0, AX))
        P.part("safety", along([(z, [(2, AX - 3), (14.4, AX - 9.6), (19.6, AX - 3), (17.6, AX + 5), (9.6, AX + 9), (2, AX + 7)]) for z in (ZA(1222), ZA(1241))]))
        P.part("receiver", body(pts([(1062, 470), (1062, 459), (1097, 449), (1251, 446), (1251, 470)]), -8.6, 8.6, b_))
    else: P.part("cocking", turn_z([(ZA(1090), 8.8), (ZA(1252), 8.8)], m, 0, AX))
    if k < 3:
        zk = KNOB[2]; c = (12, 7, 4)[k]
        P.part("handle", body([(zk - 8, AX - 5.4), (zk + 8, AX - 5.4), (zk + 8, AX + 5.4), (zk - 8, AX + 5.4)], 5, 14.4, b_)); P.part("handle", across([(x, circ(zk, AX + y, r, c, .5, r2)) for x, y, r, r2 in ((12, 0.3, 5.8, 4.6), (24, .5, 4.4, 4.2), (36, .8, 3.5, 3.5), (54, 1.3, 3.9, 3.9)) if not (L and k) or x != 36])) if L else P.part("handle", across([(x, circ(zk, AX + y, r, c, .5, r2)) for x, y, r, r2 in (((12, 0, 5.8, 4.6), (18, -2.2, 5, 5), (24.4, -10, 4.2, 6), (30.6, -23.6, 3.6, 7), (39, -39.6, 4, 7)) if k == 0 else ((12, 0, 5.6, 4.6), (24, -10, 4.4, 6), (39, -39.6, 4, 7)))]))
        kx, ky, kz = KNOB; P.part("handle", across([(kx + 10.2 * math.sin(t), circ(kz, ky, max(10.2 * math.cos(t), 2), (16, 8, 5)[k])) for t in np.radians(np.linspace(-78, 78, (9, 5, 3)[k]))]))
    out = [(1124, 590), (1124, 608), (1142, 618), (1150, 640), (1158, 679), (1181, 699), (1204, 702.6), (1345, 693.4), (1445, 684.4), (1620, 654), (1656, 638), (1669, 612), (1684, 580), (1684, 560), (1340, 570)]
    ins = [(1300, 540), (1306, 590.6), (1330, 600), (1344, 626), (1342, 648), (1322, 668), (1262, 681.4), (1204, 684), (1178, 672.4), (1161, 644), (1168, 616), (1194, 600), (1200, 540)]
    if k == 2: out, ins = [out[i] for i in (0, 2, 4, 6, 9, 11, 13)], [ins[i] for i in (0, 3, 5, 7, 9, 11, 12)]
    if k == 3: P.part("guard", body(pts([(1350, 560), (1330, 694), (1620, 654), (1684, 560)]), -9, 9, 0))
    else: P.part("guard", body(pts(out), -9.7, 9.7, b_), across([(-20, q := pts(ins)), (20, q)]))
    if k < 2:
        P.part("trigger", body(pts([(1242, 594), (1262, 594), (1244, 626), (1243, 654), (1254, 675), (1246, 677), (1229, 648), (1230, 612)] if k == 0 else [(1242, 594), (1262, 594), (1241, 640), (1252, 677), (1227, 640)]), -3.3, 3.3, 0))
    if L: steel_world(P, k, m, n)
    else:
        P.part("nose", along([(z, oval(AX + 10.6, YA(2860, 528), 15.6, m, 3.0)) for z in (ZA(2850 if k < 2 else 2760), ZA(2896))]))
        if k < 2:
            P.part("nose", along([(z, oval(YA(2860, 450), YA(2860, 528), 17.0, m, 5)) for z in (ZA(2824), ZA(2856))])); P.part("nose", body(pts([(2754, 510), (2754, 466), (2764, 459), (2830, 458), (2830, 515)]), -17.1, 17.1, b_))
            P.part("lug", along([(z, oval(AX + 5.6, YA(2930, 486), 9.0, m, 4)) for z in (ZA(2894), ZA(2967))])); P.part("lug", box(ZA(2960), ZA(3003), -3.2, 3.2, YA(2980, 494), YA(2980, 470)))
            P.part("rsight", along([(z, arch(11.4, AX + 12.4, WOOD + .2, (12, 6)[k])) for z in (ZA(1908), ZA(1964))])); P.part("rsight", body(pts([(1905, 420), (1905, 362), (1917, 362), (1932, 374), (1988, 377.6), (1988, 396), (1960, 410)]), -8.8, 8.8, b_))
        if k < 3:
            P.part("fsight", body(pts([(3159, 446), (3159, 414), (3167, 403), (3180, 399.6), (3194, 403), (3201, 416), (3201, 446)] if k < 2 else [(3159, 446), (3180, 399.6), (3201, 446)]), *((-3.0, 3.0, 1.0) if k == 0 else (-2.6, 2.6, 0))))
        if k == 0:
            P.part("fsight", turn_z([(ZA(3159), 8.2), (ZA(3200), 8.2)], 16, 0, AX)); w = ST_W(2440); P.part("bands", tube([(-w + 2, AX + 1, ZA(2458)), (-w - 4.4, AX - 2, ZA(2458)), (-w - 4.4, AX - 28, ZA(2458)), (-w + 2, AX - 31, ZA(2458))], 2.0, 6))
            for X in (2778, 2863):
                z, y = A((X, 492)); P.part("screw", across([(-18.6, circ(z, y, 3.6, 10)), (18.6, circ(z, y, 3.6, 10))]))
            z, y = A((2463, 495)); P.part("screw", across([(10, circ(z, y, 3.8, 10)), (ST_W(2440) + 1.6, circ(z, y, 3.6, 10))]))
            R = []
            for Y, w in ((889, 9.5), (880, 16), (860, 18.2), (700, 18.8), (620, 18.2), (596, 17.0), (574, 12.4), (562, 6.4)):
                y = AX + (424.3 - Y) * K; z = ZI(y); R.append((y, [(-w, z + .1), (-w, z - 1.6), (-w + 1.4, z - 2.8), (w - 1.4, z - 2.8), (w, z - 1.6), (w, z + .1)]))
            P.part("bplate", vertical(R))
    if SN: telescope_world(P, k)
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Blued steel gone brown on guard and nose, bright bolt, cocking piece and safety; rosy beech with short dark flecks, which no other of our guns has."""
    import surf as SF
    import surface_maps
    import sculta as SC
    import woods as WD
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T
    mm = lambda v: v * 1e3
    wood, dark = is_("wood_stock", "wood_hguard"), is_("inner")
    case, bul = is_("case", "case_stack"), is_("bullet", "bullet_stack")
    fpv = "case" in names
    A_ = AO.copy()
    for q, v in ((case | bul | is_("clip"), .82), (is_("bolt", "handle", "cocking", "safety"), .74), (is_("lug", "trigger", "bolt_catch"), .6)):
        A_[q] = np.maximum(A_[q], v)
    c = np.zeros(p.shape)
    c[:] = (44, 46, 50)
    for q, v in ((("receiver",), (47, 49, 54)), (("barrel", "chamber"), (40, 42, 47)), (("bands",), (54, 55, 56)), (("nose",), (58, 57, 54)), (("lug",), (50, 50, 51)), (("rsight", "fsight"), (37, 39, 43)), (("bolt",), (96, 97, 99)), (("handle",), (92, 93, 95)), (("cocking",), (98, 99, 100)),
                 (("safety",), (112, 111, 108)), (("guard",), (53, 53, 55)), (("trigger",), (56, 55, 54)), (("bplate",), (74, 74, 72)), (("screw",), (62, 62, 62)), (("bolt_catch",), (66, 65, 63)), (("clip",), (104, 101, 92)), (("scope",), (36, 37, 41)), (("mount",), (46, 47, 50)), (("brass",), (122, 98, 52))):
        c[is_(*q)] = v
    if SN and not fpv: c[is_("scope") & ((z > SZ(191) * 1e-3) | (z < SZ(671) * 1e-3))] = (122, 98, 52)
    c *= 1.15
    G = SC.load(str(_HERE / "work" / (TAG + ".glb")))
    part = lambda w: [type("P", (), {"v": v, "f": f})() for q, v, f in G if q.startswith("wood") == w]
    d = SF.edges(str(_HERE), part(False), p, deg=26, reach=.0014)
    d[wood] = SF.edges(str(_HERE), part(True), p[wood], deg=30, reach=.0014)
    k = wood & (z > ZA(1200) * 1e-3) & (z < ZA(1970) * 1e-3) & (y > (AX - 14) * 1e-3)
    if not L: d[k] = np.maximum(d[k], .00055)                                                          # no pale line round the inlet for the action, nor round the finger grooves
    k = is_("wood_stock") & (z > ZA(1785) * 1e-3) & (z < ZA(2300) * 1e-3) & (np.abs(y - .0355) < .0095) & (np.abs(x) > .012)
    if L: k = (z > ZA(1770) * 1e-3) & (z < ZA(2124) * 1e-3) & wood
    k |= is_("wood_hguard") & (z < ZA(1996) * 1e-3)                                          # and none where the sight is let into the handguard
    d[k] = np.maximum(d[k], .00165)
    steel = ~(wood | dark | case | bul | is_("lens"))
    c0 = c.copy()
    c = SF.metal(c, p, n, A_, d, noise, steel, 1.1, keep=show.kept); show.steel(steel, c0, np.where(is_("bolt", "handle", "cocking", "safety"), .42, .46), A_)
    k = is_("rsight")                                                                         # close to the eye: calm
    c = np.where(k[:, None], SF.metal(c0, p, n, A_, d, noise, k, .8, nicks=.25, wear=.55, halo=.55, keep=show.kept), c); show.steel(k, c0, .50, A_)
    if SN:                                                                                   # the telescope is cared for
        k = is_("scope"); m_ = SF.metal(c0, p, n, A_, d, noise, k, .9, nicks=.1, wear=.5, halo=.5, keep=show.kept); show.steel(k, c0, .38, A_)
        c = np.where(k[:, None], m_ - .8 * np.maximum(0, m_ - m_.mean(1, keepdims=True).clip(0, 62)) * (d > .0006)[:, None], c)
        for q, s_, w_ in (("mount", .95, .45), ("brass", .8, .25)):
            k = is_(q); c = np.where(k[:, None], SF.metal(c0, p, n, A_, d, noise, k, s_, nicks=.2, wear=w_, halo=w_, keep=show.kept), c); show.steel(k, c0, .44, A_)
            if q == "brass": show.brass(k, np.broadcast_to([122., 98, 52], (k.sum(), 3)), p, A_, noise)
        k = is_("lens"); q = p[k]; u, v = q[:, 0] - TUBE[0] * 1e-3, q[:, 1] - TUBE[1] * 1e-3; g_ = np.clip(1 - np.hypot((u + .004) / .006, (v - .004) / .005), 0, 1)
        c[k] = np.array([16., 22, 34]) * (1.25 - .7 * np.hypot(u, v) / .0156).clip(.3)[:, None] + np.array([72., 88, 112]) * (g_ ** 1.4)[:, None]; show.tell(k, .45, .16)
    k = is_("guard", "nose", "lug", "bands")                                                  # brown where the blueing is gone, as on the photos
    t = SF.ss(.46, .74, .6 * noise(p, 34, 71) + .4 * noise(p, 120, 72))[:, None] * k[:, None] * .5
    c = c * (1 - t) + c * np.array([1.16, .97, .80]) * t; show.dull(k, 1 - .7 * t[k, 0])
    k = is_("fsight") & (y > (FRONT - 4.6) * 1e-3) & (np.abs(x) < .0017)
    c[k] = np.array([15., 15, 17]); show.dull(k, .4)                                                           # the post nearly black, without worn edges
    r = np.hypot(x, y - AX * 1e-3)
    show.hole(c, is_("barrel") & (r < .0036) & (z > (MUZ - 45) * 1e-3), (11, 11, 12))
    show.hole(c, is_("bolt") & (r < .0011) & (z > (FACE - 7) * 1e-3), (14, 14, 15))
    if wood.any():
        P_, Q, a, e = p[wood], n[wood], A_[wood], d[wood]
        g = lambda a_, b_, s: np.exp(-((mm(P_[:, 2]) - (a_ + b_) / 2) / ((b_ - a_) / 2)) ** 2) * s
        W = SF.walnut(P_, Q, a, e, noise, (0, .03, 1), (.01, -.06), 37, .6)
        f1, f2 = noise(P_ * (1, 1, .13), 1500, 91), noise(P_ * (1, 1, .10), 900, 92)              # beech: short fine dark flecks along the grain
        W *= (1 - (.10 if L else .24) * SF.ss(.58, .72, f1) - (.10 if L else .14) * SF.ss(.58, .74, f2))[:, None]
        if L: W = WD.streaks(W, P_, noise, 61, .34)                                           # walnut: long dark figure
        W *= (1 + .16 * (noise(P_ * (1, 1, .12), 26, 93) - .5))[:, None]
        W = WD.worn(W, "carcano91" if L else "carcano", not fpv, GAIN[not fpv], P_, Q, a, e, noise, 44, steel=p[steel][::7], hands=np.maximum(g(ZA(820), ZA(1130), 1.), g(ZA(1780), ZA(2300), .7)), used=.95, keep=show.kept)
        hg = is_("wood_hguard")[wood]
        W[hg] *= (.93, .90, .88)
        W = WD.settle(W, "carcano91" if L else "carcano", not fpv, GAIN[not fpv])
        if VAR == "m91sn": W = W * np.array([.90, .92, .94])                                   # the sniper's darker, so that the two are not twins
        zz, yy = mm(P_[:, 2]), mm(P_[:, 1])
        if not fpv and not L:                                                                # the sling's opening and the grooves are only painted on the carried model
            X_, Y_ = XZ(zz), 424.4 - (yy - AX) / K
            s_ = (X_ > 334) & (X_ < 421) & (Y_ > 646) & (Y_ < 750) & (Q[:, 0] < -.5)
            W[s_] *= .28; slot = s_
            s_ = s_ & (np.abs(X_ - (351 + (Y_ - 632) * .16)) < 6)
            W[s_] = (70, 70, 70)
            s_ = (X_ > 1800) & (X_ < 2286) & (np.abs(yy - np.array([YA(v, 491.5) for v in np.linspace(1800, 2286, 40)])[np.clip(((X_ - 1800) / 12.46).astype(int), 0, 39)]) < 5.6) & (np.abs(Q[:, 0]) > .5)
            W[s_] *= .72
            s_ = X_ < 214
            W[s_] = np.array([74., 74, 72]) * (.35 + .65 * a[s_])[:, None]                     # and the butt plate on the levels that have none
        if not fpv and L:
            s_ = (zz < np.interp(yy, *zip(*_ZI)) + 1.0) & (XZ(zz) < 230)                      # the butt plate on the levels that have none
            W[s_] = np.array([74., 74, 72]) * (.35 + .65 * a[s_])[:, None]
        c[wood] = np.clip(W, 0, 235); show.wood(wood, A_)
        if not fpv: k = wood.copy(); k[wood] = s_; show.tell(k, .30 * A_[k] ** .8, .50)
        if not fpv and not L: k = wood.copy(); k[wood] = slot; show.dull(k, .3)
    if case.any():
        c[case] = np.array([176., 138, 74]) * ((.88 + .12 * noise(p[case], 260, 3)) * (.45 + .55 * A_[case]))[:, None] + (SF._studio_spec(n[case], np.full(case.sum(), .4)) * 26)[:, None]; show.brass(case, np.broadcast_to([176., 138, 74], (case.sum(), 3)), p, A_, noise)
    if bul.any():
        c[bul] = np.array([150., 140, 128]) * ((.88 + .12 * noise(p[bul], 260, 3)) * (.45 + .55 * A_[bul]))[:, None] + (SF._studio_spec(n[bul], np.full(bul.sum(), .4)) * 26)[:, None]; show.brass(bul, np.broadcast_to([150., 140, 128], (bul.sum(), 3)), p, A_, noise)      # cupro-nickel jacket

    def mark(sel, text, u, v, asp, k_=.55, col=(140, 142, 144)):
        s = sel & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if s.any():
            t = SF.stamp(text, u[s], v[s], asp)
            c[s] = c[s] * (1 - k_ * t[:, None]) + np.array(col, float) * (k_ * t[:, None])
            show.deeper(s, .12 * t)
    if fpv:
        X_, Y_, Z_ = mm(x), mm(y), mm(z)
        ch = is_("barrel", "chamber") & (Z_ > ZA(1772)) & (Z_ < ZA(1852))
        ang = np.degrees(np.arctan2(Y_ - AX, X_)) * math.radians(1) * 13.3                    # along the round of the chamber, mm from the right side
        if L:
            mark(ch, "ROMA" if not SN else "TERNI", (X_ + 5.4) / 10.8, (ZA(1812) - Z_) / 4.2 + .5, 2.6)
            r_ = np.degrees(np.arctan2(Y_ - AX, X_))
            mark(ch & (r_ > 100), "OA 1978" if not SN else "RT 5261", (ZA(1834) - Z_) / 19.0, (r_ - 121) / 20 + .5 - .0, 5.0)
            mark(ch & (r_ < 80), "1916" if not SN else "1917", (Z_ - ZA(1786)) / 12.0, (59 - r_) / 20 + .5, 3.0)
            top = is_("rsight") & (np.abs(X_) > 6.6) & (np.abs(X_) < 11.3) & (Y_ > AX + 20) & (n[:, 1] > .25)
            for s_, D_ in ((1, ("6", "8", "10", "12", "14")), (-1, ("7", "9", "11", "13"))):
                for i, q in enumerate(D_):
                    z_ = ZA(1984) + 1.2 + i * (7.6 if s_ > 0 else 9.0); h_ = 5.0
                    mark(top & (X_ * s_ > 0), q, (X_ - s_ * 8.9) / (2.3 * len(q)) + .5, (z_ + h_ - Z_) / 4.0, .72 * len(q), .8)
                    k = top & (X_ * s_ > 0) & (np.abs(Z_ - z_ + .6) < .22); c[k] = c[k] * .4 + np.array([140., 142, 144]) * .6; show.deeper(k, .08)
        mark(ch & (X_ > 0) & (not L), "1940 XVIII", (Z_ - ZA(1776)) / 20.0, (12.4 - ang) / 3.6, 5.5)
        mark(ch & (X_ < 0) & (not L), "AV 3817", (ZA(1836) - Z_) / 15.0, (ang - 29.6) / 3.6, 4.2)
        mark(ch & (not L), "TERNI", (X_ + 4.6) / 9.2, (ZA(1806) - Z_) / 3.4 + .5, 2.7)
    show.hole(c, dark, (12, 12, 13))
    return c
