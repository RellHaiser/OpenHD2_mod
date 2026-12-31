"""bar.py : Browning Automatic Rifle M1918 (the game's BAR, item 28), made new from photos 2026-12-28, at real size (1,194 mm). the M1918 version: no legs, no shoulder rest, long checkered fore-end, plain round flash hider.
A(X, Y) = a pixel of the upper rifle in m1918_plate.webp, .6894 mm, bore line bore(X). Left side, sight, breech, colours: tb_39*.jpg (treasurebunker.com), fw_m1918bar-01.jpg (Winchester 72853); lettering tb_sn_100428, tb_marlin.
Millimetres, x right, y up, z to the muzzle, bore at y = AX, trigger where the game's is. The leaf of the rear sight is folded: one aims through the small ring at its hinge (the game's leaf stands up)."""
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
TAG = "bar"
ROOT = "w_BAR"
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 1.8, "leaf": 1.8, "fsight": 1.6, "receiver": 1.1, "bolt": 1.1, "guard": .9, "trigger": .8, "handle": 1.0, "rail": 1.0, "barrel": .55, "gas": .55, "band": .8, "hider": .6, "wood_butt": .6, "wood_fore": .8, "lever": 1.0, "pin": .7, "swivel": .5, "bplate": .5, "mag": .9, "round": .9}
GAIN = (1.05, 1.62)
CREASE = {"wood_butt": 40, "wood_fore": 40, "barrel": 60, "gas": 60, "hider": 60, "mag": 50}

AX, U = 57.0, .6894
bore = lambda X: 235.0 + .004 * (X - 1300)
A = lambda q: (76.0 + (q[0] - 476) * U, AX + (bore(q[0]) - q[1]) * U)
Z = lambda X: A((X, 0))[0]
Y = lambda y, X=600: A((X, y))[1]
O.setup(A, Z, Y)

RS, FS = 428.0, 1576.0                                                    # hinge of the rear sight with its ring, front blade (pixels)
_r, _f = (Z(RS), AX + 35.6), (Z(FS), AX + 32.4)
line = lambda z=0: _r[1] + (_f[1] - _r[1]) * (z - _r[0]) / (_f[0] - _r[0])
OFF = lambda z=0: 0.0
MUZ, B0 = Z(1740), Z(8)
W, WF = 19.6, 27.0                                                        # half widths: receiver, fore-end
TRAVEL = 140.0
PIN = A((472, 303))
TRIG = [(483, 302), (478.6, 309), (476, 318), (476, 328), (478.6, 337), (481.6, 342.6), (478.6, 344), (473.6, 338), (470.4, 328), (469.6, 317), (471, 308), (468, 302)]
GUARD_IN = [(465.6, 300), (464, 314), (465, 326), (469, 336), (476, 343), (486, 346), (512, 346.4), (523, 344), (530, 337), (532.6, 326), (531, 314), (526, 306), (518, 302)]
KNOB = (-41.0, AX - 26.0, Z(615))                                         # hook of the cocking handle, where the finger pulls


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "cock": ["trigger"], "gunlock": ["handle"], "magazine": ["mag", "round"]}), "world": (_to_fpv, {ROOT: None, "mag1": ["w_mag"]})}


def head(P, name, X, Y_, r, w, s, slot=True, a=.5):
    z, y = A((X, Y_)); P.part(name, turn_x(sorted([(s * (w - 1), r), (s * (w + .5), r), (s * (w + 1.0), r - .5)]), 16, z, y), *([across([(q_[0], v := [(z + u * math.cos(a) - t * math.sin(a), y + u * math.sin(a) + t * math.cos(a)) for u, t in ((-r - 1, -.45), (r + 1, -.45), (r + 1, .45), (-r - 1, .45))]), (q_[1], v)]) for q_ in [side(s, w + .4, w + 4)]] if slot else []))


# --------------------------------------------------------------------------- receiver

T_ = curve([A(q) for q in ((336, 240.4), (346, 240), (360, 238), (376, 231.6), (391, 221.6), (401, 210.6), (409, 205.4), (536, 204.6), (545, 201.4), (551, 195), (555.6, 186.4), (612, 185.4), (623, 192.4), (637, 200), (652, 201), (754, 200.6))])
B_ = curve([A(q) for q in ((336, 312), (346, 312.6), (358, 311.6), (372, 303.4), (386, 296.6), (402, 293.6), (554, 293.4), (566, 296), (576, 301.4), (588, 299.6), (604, 299), (722, 299), (724, 304.6), (754, 304.6))])


def rec(X, k=0):
    """Section of the receiver at the pixel column X: flat top, slanting shoulders, small bevels below."""
    z = Z(X); t, b = float(T_(z)), float(B_(z)); w = float(np.interp(X, (336, 372, 410, 754), (17.4, 18.6, W, W))); c = float(np.interp(X, (336, 400, 552, 560, 612, 640, 740, 754), (7.0, 6.0, 5.4, 3.6, 3.6, 6.4, 6.4, 8.6))); f = float(np.interp(X, (336, 400, 754), (9.6, 13.0, 13.0)))
    return (z, [(-w + 1.4, b), (w - 1.4, b), (w, b + 1.4), (w, t - c), (f, t), (-f, t), (-w, t - c), (-w, b + 1.4)])


def receiver(P):
    port = across([(W - 9.0, q := capsule(Z(609), Z(729), AX + (232.5 - 220) * U, 9.6, 9)), (40, q)]); well = box(Z(599), Z(721), -12.0, 12.0, 0, AX - 20)
    slot = across([(-40, q := capsule(Z(405), Z(625), KNOB[1], 8.4, 8)), (-W + 5.0, q)])
    P.part("receiver", along([rec(X) for X in (336, 346, 358, 367, 376, 384, 392, 401, 409, 470, 536, 545, 551, 555.6, 566, 576, 588, 612, 623, 637, 652, 700, 721.6, 724.4, 754)]), port, well, slot)
    P.part("inner", box(Z(600), Z(720), -11.8, 11.8, AX - 21, AX - 18)); P.part("inner", across([(-W + 4.6, q := capsule(Z(406), Z(624), KNOB[1], 8.2, 8)), (-W + 5.0, q)]))
    # bolt behind the port, its lock and link
    y = AX + (232.5 - 219.6) * U; P.part("bolt", body(O.round_poly([A(u) for u in ((606, 211), (655, 211), (664, 220), (712, 220), (712, 236), (606, 236))], [0, 1, 0, 0, 0, 0], 3), W - 14, W - 6.0, .5)); P.part("bolt", body([A(u) for u in ((660, 206), (732, 206), (732, 221), (664, 221))], W - 14, W - 8.0, 0)); P.part("bolt", turn_x([(W - 7, 3.0), (W - 5.4, 3.0)], 14, *A((653, 222)))); P.part("inner", box(Z(708), Z(714), W - 9, W - 5.8, y - 4, y + 2)); P.part("inner", box(Z(606), Z(732), W - 9.4, W - 8.8, y - 8, y + 9))
    # trigger housing with the guard, magazine release
    hole = across([(-30, q := [tuple(u) for u in O.smooth(GUARD_IN, 2)]), (30, q)])
    P.part("guard", body(pts([(446, 288), (447, 301), (452, 311, 4), (458, 322, 4), (463, 336, 6), (471, 347, 6), (484, 351.4, 3), (596, 352, 1), (596, 288)]), -8.0, 8.0, 1.6, 2), hole); P.part("guard", body(pts([(541, 290), (596, 290), (596, 351.4, 1), (546, 351, 1), (541, 340, 3)]), -12.4, 12.4, .9, 2)); P.part("guard", body(pts([(581, 292), (597, 292), (597, 351.6), (581, 351.6)]), -13.2, 13.2, .5))
    P.part("pin", turn_z([(Z(524), 2.6), (Z(524.8), 3.2), (Z(536), 3.2)], 16, 0, A((528, 325))[1])); P.part("trigger", body(soft(TRIG, .4, 2, 2), -4.0, 4.0, .8, 2)); head(P, "pin", 457, 307, 3.4, 7.8, 1); head(P, "pin", 457, 307, 3.4, 7.8, -1)
    for X, Y__, r in ((577, 294.6, 2.8), (739, 296.4, 3.4)): head(P, "pin", X, Y__, r, W, 1); head(P, "pin", X, Y__, r, W, -1)
    P.part("pin", turn_x([(W - 1, 2.8), (W + .3, 2.8)], 14, *A((557, 263))))
    # left: rail of the cocking handle, change lever, catch of the magazine
    P.part("rail", body(O.round_poly([(Z(416), KNOB[1] - 7.4), (Z(566), KNOB[1] - 7.4), (Z(566), KNOB[1] + 7.4), (Z(416), KNOB[1] + 7.4)], [0, 3, 3, 0], 3), -W - 1.6, -W + 3, .6, 2)); P.part("rail", body([(Z(420), KNOB[1] - 2.6), (Z(600), KNOB[1] - 2.6), (Z(600), KNOB[1] + 4.4), (Z(420), KNOB[1] + 4.4)], -W - 4.4, -W, 1.4, 2))
    z, y = A((461, 282)); P.part("lever", body(O.round_poly([(z - 3.0, y - 8), (z + 3.0, y - 8), (z + 3.4, y + 9), (z - 3.4, y + 9)], 1.4, 2), -W - 5.2, -W + 1, .8, 2)); [P.part("lever", box(z - 3.0, z + 3.0, -W - 5.8, -W - 4.8, y - 6 + 2.4 * i, y - 5 + 2.4 * i)) for i in range(6)]
    P.part("lever", body(O.round_poly([A(u) for u in ((577, 296), (582, 288), (575, 281), (526, 276), (524, 279), (527, 281), (563, 286), (563, 294), (570, 299))], [3, 2, 1, 1, .5, .5, 1, 1, 3], 3), -W - 2.4, -W + 1, .4)); head(P, "pin", 572, 291, 2.8, W + 2.2, -1)
    # cocking handle: plate, arm, hook for the finger
    z, y = KNOB[2], KNOB[1]; P.part("handle", body(O.round_poly([(z - 14, y - 6.6), (z + 9, y - 6.6), (z + 9, y + 6.6), (z - 14, y + 6.6)], [2, 6.4, 6.4, 2], 5), -W - 5.6, -W + 4.4, .8, 2)); P.part("handle", along([(z + a, [(-W - 4 - b, y - h), (-W - 4 - b - 5.4, y - h), (-W - 4 - b - 5.4, y + h), (-W - 4 - b, y + h)]) for a, b, h in ((-6.4, 21.6, 7.0), (-4.0, 18.6, 8.0), (0.0, 12.0, 8.6), (4.0, 5.0, 8.0), (7.0, -2.0, 6.8))]))


# --------------------------------------------------------------------------- barrel, gas cylinder, sights, wood

def front(P):
    P.part("barrel", turn_z([(Z(753), 13.6), (Z(755), 15.4), (Z(764), 15.6), (Z(770), 14.6), (Z(790), 14.4), (Z(840), 13.4), (Z(1000), 11.7), (Z(1200), 10.7), (Z(1500), 9.4), (Z(1560), 9.4)], 34, 0, AX))
    P.part("hider", turn_z([(Z(1556), 9.4), (Z(1557), 10.5), (Z(1594), 10.5), (Z(1595), 9.8), (Z(1597), 9.8), (Z(1598), 11.4), (Z(1738), 11.4), (MUZ, 10.6)], 34, 0, AX), turn_z([(Z(1612), 9.4), (Z(1742), 9.4)], 28, 0, AX), turn_z([(Z(1560), 3.9), (Z(1614), 3.9)], 16, 0, AX))
    y = AX - 27.0; P.part("gas", turn_z([(Z(1090), 9.6), (Z(1424), 9.6), (Z(1426), 8.8)], 28, 0, y), turn_z([(Z(1418), 7.6), (Z(1430), 7.6)], 20, 0, y)); [P.part("inner", turn_z([(Z(X), 9.75), (Z(X) + .8, 9.75)], 28, 0, y)) for X in (1410, 1416)]; P.part("gas", turn_z([(Z(1100), 10), (Z(1101), 11.2), (Z(1122), 11.2), (Z(1123), 10)], 28, 0, y))
    P.part("band", turn_z([(Z(1367), 9.8), (Z(1368), 12.4), (Z(1399), 12.4), (Z(1400), 9.8)], 32, 0, AX)); P.part("band", body(pts([(1368, 236), (1399, 236), (1400, 276), (1367, 276)]), -8.6, 8.6, 1.6, 2)); P.part("band", turn_z([(Z(1367), 10), (Z(1368), 11.4), (Z(1399), 11.4), (Z(1400), 10)], 30, 0, y)); P.part("pin", turn_x([(-9.6, 1.8), (9.6, 1.8)], 12, Z(1384), AX - 14))
    # front swivel
    P.part("swivel", body(pts([(1104, 282), (1121, 282), (1120, 297, 3), (1108, 304, 3), (1100, 303, 2)]), -6.0, 6.0, 1.0, 2)); z, y = A((1108, 299)); P.part("swivel", tube([(-9, y, z), (-10.6, y - 1, z), (-11, y - 6, z - 3), (-10, y - 15, z - 8), (-4, y - 17.4, z - 9.4), (4, y - 17.4, z - 9.4), (10, y - 15, z - 8), (11, y - 6, z - 3), (10.6, y - 1, z), (9, y, z)], 1.7, 8)); P.part("pin", turn_x([(-9.6, 2.4), (9.6, 2.4)], 12, z, y))
    # front sight: a rounded ramp with its blade
    z, t = Z(FS), line(Z(FS)); P.part("fsight", body(pts([(1557, 226), (1557.6, 212, 3), (1564, 202, 5), (1574, 197.6, 4), (1584, 203, 5), (1592, 214, 5), (1595, 226)]), -4.2, 4.2, .9, 2)); P.part("fsight", body([(z - 7, t - 9), (z + 9, t - 9), (z + 5, t - 1.6), (z + 1.0, t), (z - 3.0, t), (z - 5.6, t - 2.6)], -1.1, 1.1, .12))


def sights(P):
    """Rear: two walls on a plate, the leaf folded between them, the small ring at its hinge."""
    base = float(T_(Z(460))); P.part("rsight", body([(Z(411), base - 1), (Z(507), base - 1), (Z(507), base + 4.6), (Z(412), base + 4.6)], -12.6, 12.6, .6, 2))
    for s in (-1, 1): P.part("rsight", body(pts([(412, 203), (413.4, 196, 2), (420, 170, 3), (426, 166.4, 2), (434, 168.6, 5), (448, 176, 6), (466, 178, 3), (502, 178.4, 5), (506.4, 186, 3), (506.4, 203)]), *side(s, 9.4, 12.6), .7, 2)); head(P, "pin", 428, 187, 3.6, 12.4, s)
    y = lambda q: A((460, q))[1]; P.part("leaf", body([(Z(424), y(189)), (Z(500), y(191)), (Z(500), y(195)), (Z(424), y(195))], -8.8, 8.8, .5), box(Z(438), Z(490), -3.6, 3.6, y(200), y(170)))
    for X, h in ((468, 1.4), (482, 1.0)): P.part("leaf", body([(Z(X), y(190.5)), (Z(X + 7), y(190.5)), (Z(X + 7), y(190.5) + h), (Z(X), y(190.5) + h)], -8.6, 8.6, .3))
    P.part("leaf", turn_x([(-9.6, 3.2), (9.6, 3.2)], 16, *A((428, 187)))); z, t = Z(RS), line(Z(RS)); hole = turn_z([(z - 20, 2.5), (z + 20, 2.5)], 24, 0, t)
    P.part("leaf", turn_z([(z - 1.6, 4.2), (z - 1.1, 4.7), (z + 1.1, 4.7), (z + 1.6, 4.2)], 28, 0, t), hole); P.part("leaf", body([(z - 1.4, y(190)), (z + 1.4, y(190)), (z + 1.4, t - 3.4), (z - 1.4, t - 3.4)], -3.4, 3.4, .3))


BT = curve([A(q) for q in ((6, 278), (9, 268), (15, 262.4), (26, 258.6), (60, 254.4), (150, 248.6), (250, 243.4), (330, 240.6), (345, 240.4))])
BB = curve([A(q) for q in ((6, 278.6), (9, 300), (14, 330), (19, 362), (24, 388), (30, 410), (38, 423.6), (50, 426), (70, 421.4), (130, 399.4), (200, 373.6), (250, 356), (275, 346), (290, 340.6), (303, 342), (320, 348.6), (335, 351.8), (346, 349.4), (356, 336), (366, 321), (376, 309), (388, 301))])
BW = curve([(Z(X), w) for X, w in ((6, 19.0), (14, 21.0), (60, 21.4), (200, 20.2), (280, 18.2), (340, 17.6), (390, 17.6))])


def wood(P):
    S = [Z(X) for X in (22, 27, 33, 42, 54, 80, 120, 170, 220, 256, 276, 288, 298, 310, 322, 334, 341)]
    e = lambda z, g=0.0, n=36: (z, oval(float(BT(z)) + g, float(BB(z)) - g, float(BW(z)) + g, n, 2.7, .05)); rear = [(8.6, 262), (8.6, 290), (13, 326), (18.6, 360), (23.4, 387), (30, 412), (40, 440), (-40, 440), (-40, 240), (8.6, 240)]
    cut = across([(-60, q := [A((u[0] + 5, u[1])) for u in rear]), (60, q)]); P.part("wood_butt", along([e(z) for z in [Z(3), Z(9), Z(15)] + S]), cut)
    P.part("bplate", along([e(z, .25) for z in [Z(3), Z(8), Z(12), Z(17), Z(24), Z(33), Z(44)]]), across([(-60, q := [A(u) for u in rear]), (60, q)]), across([(-60, q := [A((u[0] + 6.4, u[1])) for u in rear[:7]] + [A((60, 440)), A((60, 240)), A((15, 240))]), (60, q)]))
    # the wood goes on below the receiver, to the trigger guard
    P.part("wood_butt", along([(Z(X), oval(float(BB(Z(X))) + h, float(BB(Z(X))), float(BW(Z(X))) - .6, 30, 2.6)) for X, h in ((338, 34), (346, 30), (354, 22), (362, 14), (370, 8), (378, 5.4), (388, 3.4))]))
    # rear swivel
    P.part("swivel", body(pts([(163, 378), (186, 371), (183, 386, 2), (176, 391, 2), (168, 386, 2)]), -6.4, 6.4, .8, 2)); z, y = A((176, 385)); P.part("swivel", tube([(-8, y, z), (-10, y - 1, z), (-10.6, y - 6, z - 4), (-9.6, y - 17, z - 12), (-4, y - 20, z - 14), (4, y - 20, z - 14), (9.6, y - 17, z - 12), (10.6, y - 6, z - 4), (10, y - 1, z), (8, y, z)], 1.7, 8)); P.part("pin", turn_x([(-8.8, 2.2), (8.8, 2.2)], 12, z, y))
    # fore-end: a deep trough, the barrel lies in it
    T = curve([A(q) for q in ((750, 222), (1040, 222.4), (1064, 223.4), (1080, 226.4), (1092, 231.6), (1100, 239), (1104.4, 249), (1106, 258))]); B = curve([A(q) for q in ((750, 306), (800, 309), (880, 312), (990, 314), (1040, 312), (1080, 307.6), (1094, 303), (1102, 295), (1106, 282))])
    w_ = curve([(Z(X), w) for X, w in ((750, 20.6), (757, 21.2), (772, 23.4), (792, 26.0), (806, WF), (1040, WF), (1080, 26.0), (1096, 23.6), (1103, 20.6), (1106, 17.6))])
    def u(X):
        z = Z(X); t, b, w = float(T(z)), float(B(z)), float(w_(z)); k = min(1.0, (t - b) / 42)
        return (z, [(w * s_, y) for s_, y in ((-.90, t), (-.985, t - 3.0 * k), (-1.0, t - 8 * k), (-1.0, b + 14 * k), (-.965, b + 8 * k), (-.86, b + 3.6 * k), (-.62, b + .9 * k), (-.3, b), (.3, b), (.62, b + .9 * k), (.86, b + 3.6 * k), (.965, b + 8 * k), (1.0, b + 14 * k), (1.0, t - 8 * k), (.985, t - 3.0 * k), (.90, t), (.62, t), (-.62, t))])
    P.part("wood_fore", along([u(X) for X in (756, 764, 774, 786, 798, 808, 860, 950, 1036, 1062, 1078, 1088, 1095, 1100, 1104, 1106)]), along([(z, [(-15.6, AX - 9), (15.6, AX - 9), (15.6, 120), (-15.6, 120)]) for z in (Z(740), Z(1112))])); P.part("inner", box(Z(757), Z(1096), -15.4, 15.4, AX - 9.2, AX - 8.4))
    head(P, "pin", 963, 289.6, 4.4, WF - .3, 1); head(P, "pin", 963, 289.6, 4.4, WF - .3, -1)


def magazine(P):
    P.part("mag", body(O.round_poly([A((598, 270)), A((598, 445)), A((722.4, 417.4)), A((722.4, 270))], [1, 1, 1, 1], 2), -10.6, 10.6, 1.4, 2)); P.part("mag", body([A((598.6, 292)), A((598.6, 444)), A((687, 424)), A((687, 292))], -11.6, 11.6, .7)); P.part("mag", body([A((700.6, 292)), A((700.6, 421)), A((722, 416.4)), A((722, 292))], -11.6, 11.6, .7))
    P.part("mag", body([A((596.4, 442.6)), A((596.4, 446.4)), A((723.6, 418.6)), A((723.6, 414.8))], -12.2, 12.2, .4))
    z, y = Z(604), A((604, 262))[1]; P.part("round", turn_z([(z, 5.4), (z + .4, 6.0), (z + 1.4, 6.0), (z + 1.6, 5.2), (z + 3.4, 5.2), (z + 4, 5.9), (z + 49, 5.6), (z + 53, 4.3), (z + 63, 4.3), (z + 64, 3.9), (z + 74, 2.9), (z + 83, 1.1), (z + 84, .3)], 18, 3.0, y))


def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (18, 10, 6, 4)[k]; q = lambda L_: [A(u) for u in L_]
    if k < 2: P.part("receiver", along([(z, [(-w, b), (w, b), (w, t - 5), (.66 * w, t), (-.66 * w, t), (-w, t - 5)]) for X in ((336, 372, 392, 409, 540, 555, 612, 640, 722, 725, 754) if k == 0 else (336, 380, 409, 545, 555, 612, 640, 754)) for z, w, b, t in [(Z(X), float(np.interp(X, (336, 410), (17.4, W))), float(B_(Z(X))), float(T_(Z(X))))]]))
    else: P.part("receiver", body(q([(336, 312), (336, 240), (376, 232), (409, 205), (545, 203), (556, 186), (612, 186), (640, 201), (754, 201), (754, 304), (400, 294)] if k == 2 else [(336, 312), (336, 240), (409, 205), (754, 198), (754, 304), (400, 294)]), -W + 1, W - 1, 0))
    if k < 2:
        hole = across([(-30, u := [A(v) for v in (GUARD_IN if k == 0 else GUARD_IN[::3])]), (30, u)]); P.part("guard", body(q([(446, 294), (452, 311), (463, 336), (473, 348), (484, 351.4), (596, 352), (596, 294)]), -9.6, 9.6, .8 if k == 0 else 0), hole); P.part("trigger", body(q([(483, 302), (476, 322), (481, 343), (473, 336), (469.6, 304)]), -4, 4, 0))
    else: P.part("guard", body(q([(446, 294), (470, 351), (596, 351), (596, 294)]), -9, 9, 0))
    if k < 2: z, y = KNOB[2], KNOB[1]; P.part("handle", body([(z - 7, y - 8), (z + 7, y - 8), (z + 7, y + 8), (z - 7, y + 8)], -W - 24, -W + 4, 0)) if k else P.part("handle", along([(z - 6, [(-W - 25, y - 7), (-W - 20, y - 7), (-W - 20, y + 7), (-W - 25, y + 7)]), (z + 7, [(-W - 4, y - 7), (-W + 2, y - 7), (-W + 2, y + 7), (-W - 4, y + 7)])])); P.part("rail", body([(Z(420), y - 4), (Z(600), y - 4), (Z(600), y + 5), (Z(420), y + 5)], -W - 4.0, -W + 2, 0))
    P.part("barrel", turn_z([(Z(752), 15), (Z(790), 14.4), (Z(1000), 11.7), (Z(1556), 9.4), (Z(1557), 10.5), (Z(1595), 10.4), (Z(1598), 11.4), (MUZ, 11.2)] if k < 2 else [(Z(752), 13.6), (Z(1596), 9.6), (MUZ, 11)], (18, 10, 6, 4)[k], 0, AX), *([turn_z([(Z(1700), 9.2), (Z(1742), 9.2)], 14, 0, AX)] if k == 0 else []))
    P.part("gas", turn_z([(Z(1090), 9.8), (Z(1426), 9.6)], (14, 8, 5, 4)[k], 0, AX - 27)); P.part("band", body(q([(1368, 217), (1399, 217), (1399, 286), (1368, 286)]), -11.6, 11.6, 1.6 if k == 0 else 0)) if k < 3 else None
    z, t = Z(FS), line(Z(FS)); P.part("fsight", body(q([(1558, 226), (1562, 204), (1574, 197.6), (1588, 208), (1595, 226)]), -4, 4, 0)) if k < 2 else None; P.part("fsight", body([(z - 7, t - 10), (z + 9, t - 10), (z + 3, t), (z - 4, t)] if k < 2 else [(z - 9, AX + 6), (z + 12, AX + 6), (z + 2, t), (z - 4, t)], -1.4 if k < 2 else -3, 1.4 if k < 2 else 3, 0))
    if k < 2:
        for s in (-1, 1): P.part("rsight", body(q([(412, 208), (420, 170), (432, 167), (450, 177), (504, 178), (506, 208)]), *side(s, 9.6, 12.6), 0))
        P.part("leaf", body(q([(423, 208), (423, 184), (500, 190), (504, 208)]), -9.6, 9.6, 0))
    else: P.part("rsight", body(q([(412, 210), (420, 170), (432, 167), (450, 177), (506, 180), (506, 210)]), -12, 12, 0))
    S = [Z(X) for X in ((22, 40, 60, 160, 276, 298, 322, 341), (20, 60, 270, 322, 341), (18, 60, 341), (14, 341))[k]]; P.part("wood_butt", along([(z, oval(float(BT(z)), float(BB(z)), float(BW(z)), n, 2.7, .05)) for z in S])); P.part("bplate", along([(z, oval(float(BT(z)), float(BB(z)), float(BW(z)), n, 2.7, .05)) for z in (Z(9), Z(17), Z(26))])) if k < 3 else None
    P.part("wood_butt", along([(Z(X), oval(float(BB(Z(X))) + h, float(BB(Z(X))), 16, n, 2.6)) for X, h in ((338, 34), (354, 22), (386, 3.4))])) if k < 3 else None
    P.part("wood_fore", along([(Z(X), [(w * a, b + c * (t - b)) for a, c in (((-.9, 1), (-1, .86), (-1, .16), (-.8, .03), (-.3, 0), (.3, 0), (.8, .03), (1, .16), (1, .86), (.9, 1)) if k < 2 else ((-1, 1), (-1, .1), (-.5, 0), (.5, 0), (1, .1), (1, 1)))]) for X, w, t, b in [(X, w, Y(yt, X), Y(yb, X)) for X, w, yt, yb in ((756, 21, 222, 307), (800, WF, 222, 309), (980, WF, 222, 314), (1070, 26, 224, 309), (1095, 23.6, 233, 303), (1106, 18, 256, 284))[:: 1 if k < 2 else 2] + (((1106, 18, 250, 288),) if k > 1 else ())]]))
    if k == 0:
        for X, y_, s in ((176, 385, -1), (1108, 299, -1)): z, y = A((X, y_)); P.part("swivel", tube([(8, y + 4, z), (9, y - 6, z - 4), (8, y - 17, z - 12), (-8, y - 17, z - 12), (-9, y - 6, z - 4), (-8, y + 4, z)], 1.7, 5))
        P.part("lever", box(Z(456), Z(466), -W - 5, -W + 1, Y(294, 461), Y(270, 461)))
    P.part("w_mag", body(q([(597, 290), (597, 446), (723, 418), (723, 290)]), -11.4, 11.4, 1.0 if k == 0 else 0))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Dull blue-black as Winchester's of 1918, worn; magazine darker; dark red walnut with a checkered fore-end."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    import woods as WD
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    PX = 476 + (z - 76) / U; PY = bore(PX) - (y - AX) / U
    mix = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / (TAG + ".glb"))); fpv = "mag" in names
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark, mag = is_("wood_butt", "wood_fore"), is_("round"), is_("inner"), is_("mag", "w_mag")
    d = np.full(len(p), 1.0); d[~wood] = SF.edges(str(_HERE), mk(lambda q: not q.startswith("wood") and q != "inner"), p[~wood], deg=22, reach=0.0014); d[wood] = SF.edges(str(_HERE), mk(lambda q: q.startswith("wood")), p[wood], deg=30, reach=0.0014)
    for q, v in ((mag, .62), (is_("bolt"), .7), (rnd, .8), (is_("rsight", "leaf"), .55), (is_("receiver", "rail"), .5), (is_("barrel"), .5)): AO = np.where(q, np.maximum(AO, v), AO)
    base = np.array((50, 52, 57), float); c = np.zeros(p.shape) + base
    for q, v in {"guard": (70, 69, 66), "trigger": (72, 71, 69), "handle": (66, 66, 68), "rail": (56, 57, 61), "barrel": (44, 45, 49), "hider": (42, 43, 46), "gas": (46, 47, 50), "band": (48, 49, 52), "bolt": (112, 111, 107), "rsight": (62, 62, 63), "leaf": (72, 71, 68), "fsight": (46, 47, 49), "lever": (54, 55, 57), "pin": (64, 64, 65),
                 "swivel": (52, 52, 53), "bplate": (62, 62, 62), "mag": (44, 45, 48), "w_mag": (44, 45, 48)}.items(): c[is_(q)] = v
    rd = is_("barrel", "gas", "hider", "band"); d = np.where(rd & (np.abs(n[:, 2]) < .25), np.maximum(d, .0011), d)
    metal = ~(wood | rnd | dark)
    blank = c[metal]; c[metal] = SF.metal(blank, p[metal], n[metal], AO[metal], d[metal], noise, np.ones(int(metal.sum()), bool), sheen=1.15, nicks=.5, wear=.65, halo=.65, keep=show.kept); show.steel(metal, blank, .42, AO)
    if not fpv: i = is_("receiver") & (n[:, 0] > .8) & (PX > 612) & (PX < 727) & (PY > 208) & (PY < 233); c[i] = np.array((104., 103, 99)) * (.7 + .3 * noise(p[i], 200, 5))[:, None]; show.rubbed(i, .8, AO)
    def mark(s, U_, V, ratio, where, k_=.7, col=(150, 150, 146)):
        i = where & (U_ > 0) & (U_ < 1) & (V > 0) & (V < 1)
        if i.any(): t = SF.stamp(s, U_[i], V[i], ratio) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1); c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t); show.deeper(i, .12 * t)
    # lettering on the flat top, read from the left; F A S at the change lever; ordnance mark on the barrel
    up = is_("receiver") & (n[:, 1] > .8)
    for j, (s, w_) in enumerate((("BROWNING MACHINE RIFLE", 50), ("U.S.MODEL OF 1918", 36), ("MAN'F'D.BY WINCHESTER", 46), ("72416", 22), ("PATENT APPLIED FOR", 40))): c0 = Z(694); mark(s, (c0 + w_ / 2 - z) / w_, (10.6 - 4.6 * j - x) / 3.3, w_ / 3.3, up, .75)
    lf = is_("receiver") & (n[:, 0] < -.8); [mark(s, (Z(X) + 2.2 - z) / 4.4, (Y(276.4, 461) - y) / 5.4, 4.4 / 5.4, lf, .9, (178, 178, 172)) for s, X in (("F", 484), ("S", 444))]; mark("W 11-18", (z - Z(1520)) / 22, (3.4 - (x + 3.4)) / 6.8 + .5, 22 / 6.8, is_("barrel") & (n[:, 1] > .7), .5)
    show.hole(c, is_("hider", "barrel") & (np.hypot(x, y - AX) < (4.4 if fpv else 9.0)) & (z > Z(1600)), (11, 11, 12)); q = is_("hider") & (PX > 1610) & ((x * n[:, 0] + (y - AX) * n[:, 1]) < 0); c[q] *= .45; show.dull(q, .4)
    if rnd.any(): k = rnd; b = np.where((z[k] > Z(604) + 63.5)[:, None], np.array([128.0, 96.0, 74.0]), np.array([132.0, 112.0, 70.0])); c[k] = b * (.8 + .3 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 58 * AO[k])[:, None]; show.brass(k, b, p, AO, noise)
    for w_, tone, seed in ((is_("wood_butt"), (.76, .54, .44), 60), (is_("wood_fore"), (.72, .52, .43), 90)):
        if w_.any():
            P, Q, a, e = p[w_], n[w_], AO[w_], d[w_]; B = P + np.stack([noise(P, 24, seed + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
            W_ = SF.walnut(B, Q, a, e, noise, (0, .10, 1.0), (0, .08), 17, .9) * tone; px, py = PX[w_], PY[w_]; cut = lines = np.zeros(len(P), bool)
            if seed == 90:                                                   # checkering: small pyramids in a field round the whole trough, flattened with use
                in_ = (px > 832) & (px < 998) & (py > 244) & (Q[:, 1] < .6); cut = in_; s_ = np.where(np.abs(Q[:, 0]) > .7, P[:, 1], P[:, 0]) * 1e3; u, v = (P[:, 2] * 1e3) / 1.6 % 1, s_ / 1.6 % 1
                if fpv: lines = in_ & ((u < .3) | (v < .3)); W_[in_] = W_[in_] * np.where(lines[in_], .5, .94)[:, None]
                else: W_[in_] *= .74
            c[w_] = np.clip(WD.worn(W_, "bar", not fpv, GAIN[not fpv], P, Q, a, e, noise, 40, on=~cut, steel=p[metal][::9], hands=np.zeros(len(P)) + .3, used=.45, keep=show.kept), 0, 235); show.wood(w_, AO, .25 * lines)
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)


def script():
    P = Script()
    receiver(P); front(P); sights(P); wood(P); magazine(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]
