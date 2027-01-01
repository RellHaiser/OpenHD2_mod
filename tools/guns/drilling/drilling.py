"""drilling.py : Sauer & Sohn M30 Drilling of the Luftwaffe (item 23, the game's double-barrelled shotgun; it is carried by a German pilot), made new from photos 2026-12-28 at real size, 1,073 mm:
two smooth 12 gauge barrels side by side, a 9.3 x 74 R rifle barrel below. A(X, Y) = a pixel of the right side view imfdb.jpg, .4536 mm (barrels 650 mm). Breech, lever, underside, muzzle: ga_*.jpg, gp_*.jpg (gunsandammo.com).
Millimetres, x right, y up, z to the muzzle. The game's gun is turned half round (muzzle to -z): FRAMES turns ours. Axis of the shot barrels at the breech y = 48, front trigger z = 74.
Parts: `barrel` = all that breaks open with the barrels, fore-end included, about the real hinge pin PIVOT; `gunlock` = top lever; `cock`, `cock1` = front and rear trigger; `shell01`, `shell02` = left and right shell.
The eagles in butt and barrel are left without their swastika."""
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
from cast import Script, across, along, ccw, circ, round_poly, smooth, tube, turn_x, turn_y, turn_z, vertical
from outline import body, pts, soft
from solids import arch, box, capsule, curve, oval, side

TAG = "dri"
ROOT = "w_sidebyside"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner", "inner_b")
FLATCOL = (12, 12, 13)
TEXEL = {"receiver": 1.5, "lever": 1.6, "slide": 1.6, "fsight": 2.0, "rsight": 1.8, "rib": 1.0, "barrel": .6, "bright": 1.1, "trig1": .8, "trig2": .8, "guard": .7, "wood_stock": .55, "wood_fore": .7, "bplate": .3, "gripcap": .5, "swivel": .4, "swivel_b": .5,
         "shell_a": .9, "shell_b": .9, "head_a": .9, "head_b": .9, "round": .9, "screw": 1.0, "tang": 1.3}
GAIN = (1.1, 1.8)
CREASE = {"wood_stock": 32, "wood_fore": 32}

AX = 48.0
U = .4536
B0 = -287.0
A = lambda q: (B0 + (q[0] - 70) * U, AX + (94 - q[1]) * U)
Z = lambda X: A((X, 0))[0]
Y = lambda y, x=0: A((x, y))[1]
O.setup(A, Z, Y)

RIB = Y(63.6)                                                            # top of the rib
SIGHT = RIB + 2.9                                                        # middle of the bead
ZB, MUZ = Z(1003), Z(2436)                                               # breech end and muzzle of the shot barrels
PIVOT = A((1110, 165))                                                   # hinge pin (z, y)
LEVER = Z(957)                                                           # upright axis of the top lever
AHEAD = 60.0                                                             # mm the gun lies further forward when aimed than the game's
OPEN = 37.0                                                              # degrees the barrels hang open
CH = 34.0                                                                # middle of a shell before the breech end
SX = 13.4                                                                # half the distance of the shot barrels' axes at the breech


def lin(z, a, b, z0=None, z1=None):
    z0, z1 = ZB if z0 is None else z0, MUZ if z1 is None else z1
    return a + (b - a) * (z - z0) / (z1 - z0)


bx = lambda z: lin(z, SX, 10.6)                                          # axes and radii of the shot barrels
by = lambda z: lin(z, AX, AX + 3.4)
br = curve([(ZB, 13.5), (Z(1040), 13.3), (Z(1200), 12.2), (Z(1500), 11.0), (Z(2000), 10.5), (MUZ, 10.4)])
ry = curve([(ZB, AX - 19.6), (Z(1300), AX - 16.6), (Z(1630), AX - 14.4), (Z(2424), AX - 12.4)])      # rifle barrel
rr = curve([(ZB, 9.6), (Z(1300), 9.0), (Z(1630), 7.9), (Z(2424), 7.4)])

ST_T = curve([A(q) for q in ((66, 224), (76, 220), (100, 217.6), (200, 206), (300, 194), (400, 181), (500, 168), (575, 158.6), (588, 157), (597, 158.4), (608, 166), (620, 175), (635, 180.4), (655, 181.2), (675, 178.6), (700, 170), (750, 150.5), (800, 132.6), (850, 116), (900, 105.6), (940, 101.4), (980, 101.4))])
ST_B = curve([A(q) for q in ((90, 511), (100, 508.6), (150, 489.6), (250, 451), (350, 411), (450, 368.6), (540, 325), (554, 319.4), (562, 320), (569, 326.6), (576, 334), (590, 338), (610, 341), (634, 343.4), (641, 342), (647, 334), (654, 319), (664, 300), (680, 283), (700, 266.6), (730, 248.6), (760, 236.8), (790, 228.6), (830, 219), (870, 210.4), (910, 205), (980, 198.6))])
ST_W = curve([A((X, 0))[:1] + (w,) for X, w in ((60, 20.6), (80, 21.4), (200, 21.8), (350, 21.4), (500, 19.8), (590, 17.8), (650, 16.8), (720, 17.0), (800, 18.8), (870, 20.0), (980, 20.6))])
FO_B = curve([A(q) for q in ((1118, 188.6), (1230, 183.4), (1310, 178.4), (1400, 171.6), (1480, 165.6), (1560, 160.6), (1594, 158.6), (1610, 155.6), (1621, 149.6), (1626.6, 141))])
FO_W = curve([A((X, 0))[:1] + (w,) for X, w in ((1118, 20.4), (1300, 20.0), (1480, 18.6), (1580, 17.6), (1605, 16.4), (1619, 13.4), (1626.6, 8.6))])
REAR = [(110, 190), (80, 218.6), (73.6, 221.4), (69.6, 228), (69, 238), (71.6, 270), (80, 330), (87, 400), (91, 470), (92.6, 503), (96, 509.6), (120, 540)]


def _flip(p, n):
    """The game's gun points to -z."""
    p, n = np.array(p, float), np.array(n, float)
    return p * (-1, 1, -1), n * (-1, 1, -1)


def _same(p, n):
    return np.array(p, float), np.array(n, float)


BARREL = ["barrel", "rib", "bright", "inner_b", "wood_fore", "fsight", "rsight", "swivel_b", "round"]
FRAMES = {"fpv": (_flip, {"fpv_weapon": None, "barrel": BARREL, "gunlock": ["lever"], "cock": ["trig1"], "cock1": ["trig2"], "shell01": ["shell_a", "head_a"], "shell02": ["shell_b", "head_b"]}),
          "world": (_same, {ROOT: None})}


# --------------------------------------------------------------------------- stock

def sec(z, n=44, k=0.0):
    """Section of the stock: egg-shaped at the butt, flat on top with straight sides along the action, round below."""
    t = min(max((z - Z(770)) / 45, 0), 1)
    return oval(ST_T(z) + k, ST_B(z) - k, ST_W(z) + k, n, 2.35 + t * 2.6, .10 * (1 - t), 2.45 + .2 * t)


FRONT = [(980, 60), (962, 101), (967, 110), (973.6, 122), (968, 130), (961.6, 138.6), (967, 146), (973, 158), (970, 172), (962.6, 183), (959, 199), (959, 235), (1020, 235), (1020, 60)]      # where the wood meets the frame, scalloped


def stock(P):
    S = [Z(X) for X in (64, 70, 74, 80, 90, 110, 150, 230, 330, 430, 520, 552, 562, 569, 576, 588, 597, 608, 620, 634, 641, 647, 654, 664, 680, 700, 730, 765, 800, 830, 870, 910, 950, 978)]
    ro = across([(-60, q := [A(u) for u in REAR] + [(B0 - 60, AX - 260), (B0 - 60, AX - 20)]), (60, q)]); sh = [A((X + 9, y)) for X, y in REAR]
    P.part("wood_stock", along([(z, sec(z)) for z in S]), across([(-60, q := sh + [(B0 - 60, AX - 260), (B0 - 60, AX - 20)]), (60, q)]), across([(-60, q := [A(u) for u in FRONT]), (60, q)]), box(Z(805), Z(952), -7.0, 7.0, -40, 20))
    P.part("bplate", along([(z, sec(z, 44, .25)) for z in S if z < Z(120)]), ro, across([(-60, q := sh + [(B0 + 160, AX - 260), (B0 + 160, AX - 20)]), (60, q)]), *[box(B0 - 6, Z(X) + 1.0, -30, 30, Y(y) - .7, Y(y) + .7) for X, y in ((72.4 + .1 * k, 272 + 11 * k) for k in range(12))])
    for y in (246, 470): x = float(np.interp(y, [u[1] for u in REAR[3:-1]], [u[0] for u in REAR[3:-1]])); z, y_ = A((x, y)); P.part("screw", turn_z([(z - .5, 3.0), (z + .4, 3.6), (z + 5, 3.6)], 18, 0, y_), box(z - 4, z + .1, -6, 6, y_ - .5, y_ + .5))
    # cap of the pistol grip, rear swivel
    top = lambda X: 327.5 + (X - 573) / 6.0; low = curve([(572, 334), (577, 340), (586, 345), (600, 350), (614, 352), (629, 350), (639, 346.6), (644, 343)])
    P.part("gripcap", along([(Z(X), oval(Y(top(X)), Y(float(low(X)) + .8), max(1.0, 13.4 * math.sqrt(max(0, 1 - ((X - 608) / 36.6) ** 2))), 30, 2.2)) for X in (572, 574, 578, 584, 592, 602, 614, 625, 633, 639, 642.6, 644)]))
    z, y = A((339, 421)); P.part("swivel", turn_y([(y - 1, 2.0), (y + 8, 2.6)], 14, 0, z)); P.part("swivel", turn_x([(-2.6, 3.0), (-2.0, 3.6), (2.0, 3.6), (2.6, 3.0)], 18, z, y)); P.part("swivel", tube([(-3.4, y, z), (-5, y, z), (-5.6, y + .6, z + 5), (-5, y + 1.6, z + 12), (5, y + 1.6, z + 12), (5.6, y + .6, z + 5), (5, y, z), (3.4, y, z)], 1.4, 8))
    P.part("inner", body([A(u) for u in ((952, 114), (988, 118), (988, 190), (952, 188))], -11.5, 11.5, 0))                                  # nothing shines through the joint
    # screw through the stock at the right, at the left an oval plate with the cocking piece of the rifle barrel
    z, y = A((829, 171)); w = ST_W(z)
    P.part("screw", turn_x([(w - 3, 4.4), (w + .2, 4.4), (w + .7, 3.8)], 22, z, y), turn_x([(w, 2.2), (w + 2, 2.2)], 14, z, y)); P.part("screw", turn_x([(w - 1, 1.6), (w + .3, 1.6)], 12, z, y))
    ov = [(z + 11.5 * math.cos(t) * math.cos(.35) - 7.0 * math.sin(t) * math.sin(.35), y + 11.5 * math.cos(t) * math.sin(.35) + 7.0 * math.sin(t) * math.cos(.35)) for t in np.linspace(0, 2 * math.pi, 29)[:-1]]
    P.part("receiver", body(ov, -w - .7, -w + 3, .4)); P.part("slide", turn_x([(-w - 4.4, 3.6), (-w - 3.6, 4.4), (-w - 1.6, 4.4), (-w - 1.4, 3.8), (-w, 3.8)], 24, z, y)); [P.part("screw", turn_x([(-w - 1.1, 1.3), (-w - .8, 1.7), (-w, 1.7)], 12, z + s * 8.0, y + s * 2.9)) for s in (-1, 1)]


# --------------------------------------------------------------------------- frame

def receiver(P):
    # body: two cheeks and a floor, trough for the rifle barrel, slot for the lumps, round knuckle at the front
    q = [A(u) for u in ((978, 114), (975, 122.4), (969.4, 130), (963, 138.6), (968.6, 146), (974.6, 158), (971.6, 172), (964, 183), (960.4, 199.4), (1128, 188.6), (1137, 184), (1142, 171), (1140.6, 156), (1133, 142.6), (1121.4, 134.4), (1119, 125.6), (1003, 125.6), (1003, 114))]
    trough = along([(z, circ(0, float(ry(z)), float(rr(z)) + .6, 30)) for z in (ZB + .1, Z(1160))]); slot = box(ZB + 6, Z(1126), -7.6, 7.6, Y(181), Y(120)); top = box(ZB + .1, Z(1160), -40, 40, Y(125.8), 200)
    P.part("receiver", body(q, -20.4, 20.4, 1.8, 2), trough, slot, top); P.part("inner", box(ZB + 6, Z(1124), -7.4, 7.4, Y(181.6), Y(180.6)))
    for s in (-1, 1): disc_(P, s, 1110, 165, 20.4, 5.6); disc_(P, s, 1000, 168, 20.4, 3.0)
    disc_(P, 1, 1069, 167, 20.4, 3.2); disc_(P, -1, 1069, 167, 20.4, 3.2)
    P.part("screw", turn_x([(-SX - 14.0, 3.2), (-SX - 12.6, 4.2), (-SX - 10, 4.2)], 22, Z(987), AX + 1.0), box(Z(987) - .45, Z(987) + .45, -60, -SX - 13.5, AX - 6, AX + 8))      # screw in the left ball
    # standing breech: two balls behind the barrels, between them the block with the slot for the extension
    slit = box(Z(976), ZB + 2, -4.7, 4.7, AX + 3.4, 90)
    for s in (-1, 1): P.part("receiver", turn_z([(Z(969), 3.0), (Z(971), 6.4), (Z(975), 9.2), (Z(981), 11.7), (Z(989), 13.2), (Z(996), 13.6), (ZB - .1, 13.6)], 40, s * SX, AX), slit); P.part("inner", turn_z([(ZB - .5, 1.3), (ZB - .04, 1.3)], 12, s * SX, AX))
    b = lambda X, w, yt, yb=127: (Z(X), round_poly([(-w, Y(yb)), (w, Y(yb)), (w, Y(yt) - 4.5), (w * .62, Y(yt)), (-w * .62, Y(yt)), (-w, Y(yt) - 4.5)], [0, 0, 3, 2.4, 2.4, 3], 4))
    P.part("receiver", along([b(934, 6.8, 86.6, 104), b(950, 9.0, 81.4, 112), b(966, 13.0, 75.6, 124), b(982, 17.0, 70.0), b(1000, 20.6, 64.6), (ZB - .1, b(1003, 20.8, 64.4)[1])]), slit)
    P.part("inner", box(Z(975.6), Z(977), -4.6, 4.6, AX + 3.4, Y(72)))
    # upper tang with the slide for the rifle barrel, two pins that show the hammers cocked
    tg = lambda X, w, h=.5: (Z(X), [(-w, ST_T(Z(X)) - 4), (w, ST_T(Z(X)) - 4), (w, ST_T(Z(X)) + h - .5), (w * .5, ST_T(Z(X)) + h), (-w * .5, ST_T(Z(X)) + h), (-w, ST_T(Z(X)) + h - .5)])
    P.part("tang", along([tg(757, 3.0), tg(764, 5.4), tg(790, 6.2), tg(860, 6.6), tg(900, 8.6), tg(935, 9.4), tg(966, 10.0)])); z0, z1 = Z(772), Z(812)
    P.part("slide", body(O.CA.smooth([(z0, ST_T(z0) - 1), (z0 + 1, ST_T(z0) + 1.6), (z0 + 6, ST_T(z0 + 6) + 3.4), (z0 + 9, ST_T(z0 + 9) + 1.8), (z1 - 3, ST_T(z1) + 1.6), (z1, ST_T(z1) - 1)], 2), -3.9, 3.9, .7), *[box(z0 + 2.0 + 1.5 * k, z0 + 2.7 + 1.5 * k, -6, 6, ST_T(z0) + 1.9 + .35 * k, 90) for k in range(3)])
    for s in (-1, 1): z = Z(925); P.part("screw", turn_y([(ST_T(z) - 1, 1.3), (ST_T(z) + 2.2, 1.3), (ST_T(z) + 2.6, .9)], 12, s * 7.6, z))


def disc_(P, s, X, y, w, r):
    z, y_ = A((X, y)); a = .5 + X * .7
    q = [(z + u * math.cos(a) - v * math.sin(a), y_ + u * math.sin(a) + v * math.cos(a)) for u, v in ((-r - 1, -.45), (r + 1, -.45), (r + 1, .45), (-r - 1, .45))]
    P.part("screw", turn_x([(s * (w - 1), r), (s * (w + .25), r), (s * (w + .7), r - .7)][::s], 24, z, y_), across(sorted([(s * (w + .3), q), (s * (w + 3), q)])))


def lever(P):
    """Top lever, turned to the right to open."""
    v = lambda X, w, yt, yb: (Z(X), oval(Y(yt), Y(yb), w, 26, 2.5, 0, 2.5))
    P.part("lever", along([v(968, 5.0, 77.0, 86), v(966, 7.4, 75.6, 88), v(957, 8.6, 78.0, 92), v(944, 7.6, 82.0, 95), v(925, 5.6, 87.4, 97), v(900, 4.4, 93.4, 101.4), v(876, 3.8, 98.4, 104.4), v(864, 4.0, 99.6, 105.6), v(856, 5.0, 97.6, 107.6), v(850, 6.4, 92.4, 110.6), v(842, 7.6, 88.6, 113.0), v(834, 7.2, 88.4, 113.0), v(829.6, 5.0, 91.4, 110.6), v(828, 2.6, 96, 106)]))
    P.part("screw", turn_y([(Y(82), 4.6), (Y(77.4), 4.6), (Y(76.6), 4.0)], 20, 0, LEVER), box(LEVER - .5, LEVER + .5, -7, 7, Y(77.8), 90))


GUARD = [(776, 231), (790, 235), (800, 244), (807, 258), (818, 270), (838, 277), (868, 279.4), (906, 278.4), (932, 270.6), (947.6, 254), (952, 236), (946.6, 219), (936, 208), (922, 202)]
TRIG1 = [(908, 202), (880, 206), (869, 213), (863.4, 226), (862, 240), (864.6, 256), (870.6, 268.4), (873.6, 268.6), (870.4, 256), (868.6, 240), (870, 229), (877, 219), (890, 212), (910, 208)]
TRIG2 = [(852, 210), (832, 215), (818, 223), (811.6, 233), (809.6, 246), (813, 257), (819, 264.4), (822, 264), (817.6, 254), (815.8, 243), (819, 233), (828, 226), (842, 221), (856, 217)]
PINS = [A((896, 203)), A((846, 212))]


def guard(P):
    p = np.array(O.smooth(GUARD, 3)); g = np.gradient(p, axis=0); n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    P.part("guard", body([tuple(u) for u in np.vstack([p + n * .95, (p - n * .95)[::-1]])], -5.2, 5.2, .7, 2))
    zs = [Z(X) for X in (770, 800, 850, 900, 950, 961)]; P.part("guard", along([(z, [(-w, ST_B(z) - .6), (w, ST_B(z) - .6), (w, ST_B(z) + 4), (-w, ST_B(z) + 4)]) for z, w in zip(zs, (3.0, 6.0, 8.0, 8.4, 8.8, 9.0))]), box(Z(806), Z(912), -5.6, 5.6, -40, 20)); P.part("inner", box(Z(805), Z(913), -6.0, 6.0, Y(202), Y(200.6)))
    P.part("trig1", body(soft(TRIG1, .4, 2, 3), .4, 5.0, .8, 2)); P.part("trig2", body(soft(TRIG2, .4, 2, 3), -5.0, -.4, .8, 2))


# --------------------------------------------------------------------------- barrels

def barrels(P):
    bores = [along([(z, circ(s * bx(z), by(z), r, 28)) for z, r in ((ZB - 2, 11.6), (ZB + 1.8, 11.6), (ZB + 1.85, 10.6), (ZB + 74, 10.5), (ZB + 74.05, 9.6), (MUZ + 2, 9.6))]) for s in (-1, 1)]
    zz = [ZB, Z(1012), Z(1040), Z(1200), Z(1500), Z(2000), Z(2300), MUZ - .6, MUZ]
    for s in (-1, 1):
        ch = [along([(z, circ(s * bx(z), by(z), r, 36)) for z, r in ((ZB - 1, 11.5), (ZB + 1.7, 11.5), (ZB + 1.75, 10.5), (ZB + 74, 10.4))]), along([(z, circ(s * bx(z), by(z), r, 32)) for z, r in ((MUZ - 60, 9.3), (MUZ - .5, 9.3), (MUZ + 1, 9.8))])]
        P.part("barrel", along([(z, circ(s * bx(z), by(z), float(br(z)) - (.6 if z == MUZ else 0), 44)) for z in zz]), *ch); P.part("inner_b", turn_z([(ZB + 73, 9.4), (ZB + 73.6, 9.4)], 20, s * bx(ZB + 73), by(ZB + 73))); P.part("inner_b", turn_z([(MUZ - 60, 9.2), (MUZ - 59.4, 9.2)], 20, s * bx(MUZ - 60), by(MUZ - 60)))
    zr = [ZB, Z(1100), Z(1300), Z(1630), Z(2000), Z(2423), Z(2424)]
    P.part("barrel", along([(z, circ(0, float(ry(z)), float(rr(z)) - (.5 if z == zr[-1] else 0), 32)) for z in zr]), turn_z([(ZB - 1, 7.0), (ZB + 1.4, 7.0), (ZB + 1.45, 6.2), (ZB + 30, 6.0)], 26, 0, float(ry(ZB))), turn_z([(Z(2424) - 40, 4.65), (Z(2424) - .6, 4.65), (Z(2424) + 1, 5.4)], 22, 0, float(ry(Z(2424)))))
    P.part("barrel", along([(z, [(-w, float(ry(z) + rr(z) * .75)), (w, float(ry(z) + rr(z) * .75)), (w * 1.2, by(z)), (-w * 1.2, by(z))]) for z, w in ((ZB + .6, 7.2), (Z(1300), 6.6), (Z(2422), 5.2))]), *bores)                    # solder between the three
    P.part("rib", along([(z, [(-w - 1.6, by(z) + 3), (w + 1.6, by(z) + 3), (w, RIB - .5), (w - .6, RIB), (-w + .6, RIB), (-w, RIB - .5)]) for z, w in ((ZB + .4, 5.0), (Z(1300), 4.2), (MUZ - 1.0, 3.2))]), *bores)
    # breech end: extension with its hole, extractor, two lumps below; the cartridge in the rifle barrel
    P.part("bright", body(round_poly([(Z(977.6), AX + 4.0), (ZB + 4, AX + 4.0), (ZB + 4, RIB - .3), (ZB - 2, RIB - .6), (Z(977.6), Y(72.6))], [1, 0, 0, 0, 1], 2), -4.2, 4.2, .4), turn_x([(-9, 2.9), (9, 2.9)], 20, Z(987), AX + 7.6))
    P.part("bright", body(round_poly([(ZB - .2, AX - 12.4), (ZB + 5, AX - 12.4), (ZB + 5, AX - 1.4), (ZB - .2, AX - 1.4)], 0, 1), -4.4, 4.4, .4)); P.part("bright", along([(ZB - .15, q := round_poly([(-11.5, AX - 12.6), (11.5, AX - 12.6), (8.0, AX - 17.6), (-8.0, AX - 17.6)], 1, 2)), (ZB + 3, q)]), turn_z([(ZB - 1, 6.9), (ZB + 5, 6.9)], 24, 0, float(ry(ZB))), *[turn_z([(ZB - 1, 11.4), (ZB + 5, 11.4)], 30, s * SX, AX) for s in (-1, 1)])
    for X0, X1, yb in ((1030, 1058, 177), (1068, 1102, 179)): P.part("bright", body(round_poly([(Z(X0), Y(130)), (Z(X1), Y(130)), (Z(X1), Y(yb)), (Z(X0) + 3, Y(yb))], [0, 0, 1.4, 2], 3), -6.9, 6.9, .6))
    P.part("round", turn_z([(ZB + .1, 6.2), (ZB + .4, 6.7), (ZB + 1.4, 6.7), (ZB + 4, 6.0)], 24, 0, float(ry(ZB))), turn_z([(ZB - 1, 2.6), (ZB + .3, 2.6)], 14, 0, float(ry(ZB))))
    # fore-end
    so = [Z(X) for X in (1120, 1160, 1230, 1310, 1400, 1480, 1560, 1590, 1605, 1614, 1621, 1626)]
    P.part("wood_fore", along([(z, oval(AX - 6.0, float(FO_B(z)), float(FO_W(z)), 44, 4.5, 0, 5.0 - 2.5 * min(max((z - so[0]) / 110, 0), 1))) for z in so]), across([(-60, q := [A(u) for u in ((1090, 80), (1122.4, 80), (1122.4, 127.8), (1130.4, 127.8), (1140.4, 134.4), (1149.4, 144.8), (1153.4, 157), (1153, 172), (1147.4, 184.4), (1141, 190), (1141, 215), (1090, 215))]), (60, q)]))
    P.part("bright", body([A(u) for u in ((1122.8, 128), (1130, 128), (1140, 134.6), (1149, 145), (1153, 157), (1152.6, 172), (1147, 184), (1141, 187.6), (1131, 188.2), (1137.3, 184.2), (1142.3, 171), (1140.9, 156), (1133.3, 142.4), (1121.8, 134.2))], -19.4, 19.4, .5))      # iron of the fore-end
    # front swivel, leaf of the rear sight (down), bead
    z, y = A((1893, 155)); P.part("swivel_b", along([(Z(X), oval(float(ry(Z(X))) - 4, Y(yb), w, 20, 2.6)) for X, yb, w in ((1852, 141, 1.6), (1866, 143.6, 3.4), (1890, 147.6, 4.4), (1912, 144.4, 3.4), (1936, 141, 1.6))])); P.part("swivel_b", turn_x([(-2.6, 3.0), (-2.0, 3.6), (2.0, 3.6), (2.6, 3.0)], 18, z, y)); P.part("swivel_b", turn_y([(y, 2.2), (y + 5, 2.4)], 12, 0, z))
    P.part("swivel_b", tube([(3.4, y, z), (5, y, z), (5.6, y - .6, z - 5), (5, y - 1.4, z - 12), (-5, y - 1.4, z - 12), (-5.6, y - .6, z - 5), (-5, y, z), (-3.4, y, z)], 1.4, 8))
    P.part("rsight", box(Z(1374), Z(1388), -3.0, 3.0, RIB - .6, RIB + .55)); P.part("rsight", turn_x([(-3.6, .9), (3.6, .9)], 10, Z(1384), RIB + .35))
    P.part("fsight", body([(Z(2384), RIB - .4), (Z(2412), RIB - .4), (Z(2410), RIB + 1.2), (Z(2388), RIB + .7)], -1.6, 1.6, .3)); P.part("fsight", turn_z([(Z(2394), .5), (Z(2395), 1.1), (Z(2400), 1.45), (Z(2404), 1.45), (Z(2407), 1.0)], 16, 0, SIGHT))


def shells(P):
    """12 gauge, 65 mm: red paper on a brass head."""
    for s, a in ((-1, "a"), (1, "b")):
        x, y = s * SX, AX
        P.part("head_" + a, turn_z([(ZB + .05, 10.4), (ZB + .35, 11.2), (ZB + 1.5, 11.2), (ZB + 1.75, 10.45), (ZB + 13.4, 10.35), (ZB + 13.8, 10.2)], 30, x, y), turn_z([(ZB - 1, 3.6), (ZB + .3, 3.6)], 18, x, y)); P.part("head_" + a, turn_z([(ZB + .12, 3.0), (ZB + 1, 3.0)], 16, x, y), turn_z([(ZB - 1, .9), (ZB + .3, .9)], 10, x, y))
        P.part("shell_" + a, turn_z([(ZB + 13, 10.15), (ZB + 62, 10.05), (ZB + 63.6, 9.7), (ZB + 64.4, 8.6)], 30, x, y), turn_z([(ZB + 62.4, 7.6), (ZB + 66, 7.9)], 24, x, y))


def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (18, 10, 6, 4)[k]; m = (16, 10, 6, 4)[k]
    S = ([Z(X) for X in ((68, 90, 200, 400, 540, 562, 576, 590, 612, 634, 647, 664, 690, 730, 790, 850, 910, 972) if k == 0 else (68, 300, 552, 576, 612, 641, 664, 700, 780, 870, 972) if k == 1 else (68, 552, 600, 641, 690, 790, 972) if k == 2 else (68, 560, 641, 760, 972))])
    ro = [across([(-60, q := [A(u) for u in ((110, 190), (76, 220), (69.6, 230), (71.6, 270), (87, 400), (93, 506), (120, 540))] + [(B0 - 60, AX - 260), (B0 - 60, AX - 20)]), (60, q)])] if k < 2 else []
    P.part("wood_stock", along([(z, oval(ST_T(z), ST_B(z), ST_W(z), n, 2.35 + min(max((z - Z(770)) / 45, 0), 1) * 2, 0, 2.45)) for z in S]), *ro)
    if k < 2: P.part("gripcap", body([A(u) for u in ((574, 332), (641, 343), (630, 350), (598, 349.6), (580, 341))], -12.4, 12.4, 0))
    P.part("receiver", body([A(u) for u in ((972, 100), (962, 138), (973, 158), (962, 199), (1128, 188.6), (1142, 171), (1133, 142.6), (1119, 125.6), (1000, 125.6), (1000, 100))] if k < 2 else [A(u) for u in ((964, 110), (964, 199), (1130, 188), (1140, 160), (1119, 126))], -20.8, 20.8, .8 if k == 0 else 0))
    for s in (-1, 1): P.part("receiver", turn_z([(Z(969), 4), (Z(976), 9.6), (Z(986), 12.8), (ZB + .5, 13.7)] if k < 2 else [(Z(970), 6), (ZB + .5, 13.4)], m, s * SX, AX))
    P.part("receiver", body([A(u) for u in ((934, 104), (934, 86), (966, 75), (1003, 64), (1003, 112))], -9, 9, 0))
    if k < 3: P.part("lever", along([(Z(X), oval(Y(a), Y(b), w, (12, 7, 4)[k], 2.5)) for X, w, a, b in ((966, 7, 75, 88), (925, 5.4, 87, 97), (876, 3.8, 98, 104.6), (858, 5, 97, 107), (848, 7, 90.6, 111.6), (834, 7, 88.6, 113), (828, 3, 96, 106))][:: 1 if k < 2 else 2]))
    if k == 0: P.part("slide", box(Z(774), Z(812), -3.8, 3.8, Y(148), Y(130)))
    for s in (-1, 1): P.part("barrel", along([(z, circ(s * bx(z), by(z), float(br(z)), m)) for z in ((ZB, Z(1200), Z(1500), MUZ) if k < 2 else (ZB, MUZ))]), *([along([(z, circ(s * bx(z), by(z), 9.3, 12)) for z in (MUZ - 14, MUZ + 1)])] if k == 0 else []))
    P.part("barrel", along([(z, circ(0, float(ry(z)), float(rr(z)), m)) for z in (ZB + 40, Z(1630), Z(2424))]), *([along([(z, circ(0, float(ry(z)), 4.7, 10)) for z in (Z(2424) - 14, Z(2424) + 1)])] if k == 0 else [])); P.part("rib", along([(z, [(-w, by(z) - 6), (w, by(z) - 6), (w * .8, RIB), (-w * .8, RIB)]) for z, w in ((ZB, 6.0), (MUZ - 1, 3.4))]))
    P.part("wood_fore", along([(Z(X), oval(AX - 6, float(FO_B(Z(X))), float(FO_W(Z(X))), n, 3.6, 0, 2.5)) for X in ((1141, 1230, 1400, 1560, 1604, 1621, 1626) if k < 2 else (1141, 1560, 1624))]))
    if k < 3:
        g_ = np.array([A(u) for u in (GUARD if k == 0 else GUARD[::2] + GUARD[-1:] if k == 1 else GUARD[::4] + GUARD[-1:])]); t = np.gradient(g_, axis=0); u_ = np.stack([-t[:, 1], t[:, 0]], -1) / np.linalg.norm(t, axis=1)[:, None] * 1.2
        P.part("guard", body([tuple(q) for q in np.vstack([g_ + u_, (g_ - u_)[::-1]])], -5.2, 5.2, 0))
    if k < 2:
        P.part("trig1", body([A(u) for u in (TRIG1[::2] if k == 0 else ((908, 202), (872, 212), (862, 240), (873, 268), (869, 240), (884, 214)))], .4, 5, 0)); P.part("trig2", body([A(u) for u in (TRIG2[::2] if k == 0 else ((852, 210), (818, 222), (810, 246), (821, 264), (816, 243), (836, 222)))], -5, -.4, 0))
        P.part("fsight", box(Z(2388), Z(2410), -1.4, 1.4, RIB - 1, SIGHT + 1.2))
    if k == 0:
        fl = [A((X + 9, y)) for X, y in REAR]; P.part("bplate", along([(z, oval(ST_T(z) + .8, ST_B(z) - .8, ST_W(z) + .8, 18, 2.35, 0, 2.45)) for z in (Z(66), Z(90), Z(118))]), *ro, across([(-60, q := fl + [(B0 + 160, AX - 260), (B0 + 160, AX - 20)]), (60, q)]))
        for z, y, d_ in ((Z(339), Y(421), 11), (Z(1893), Y(155), -11)): P.part("swivel", tube([(4.6, y, z), (4.6, y, z + d_), (-4.6, y, z + d_), (-4.6, y, z)], 1.3, 5)); P.part("swivel", box(z - 2, z + 2, -3.4, 3.4, y - 2.4, y + 7))
        P.part("screw", turn_x([(-21.4, 5.6), (21.4, 5.6)], 14, *PIVOT))
    return P.text()


# --------------------------------------------------------------------------- paint

def within(poly, q):
    """Which of the points q (n, 2) lie in the outline."""
    a = np.asarray(poly, float); b = np.roll(a, -1, 0); r = np.zeros(len(q), bool)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1: r ^= ((y0 > q[:, 1]) != (y1 > q[:, 1])) & (q[:, 0] < (x1 - x0) * (q[:, 1] - y0) / (y1 - y0) + x0)
    return r


def paint(p, n, ids, names, AO, edge, noise):
    """Hunting gun for airmen: frame case-hardened in blue, brown and straw, with a little engraving, barrels deep blue, dark figured walnut, checkered at grip and fore-end."""
    import surf as SF
    import surface_maps
    import woods as WD
    import sculta as SC_
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T
    X_, Y_, Z_ = x * 1e3, y * 1e3, z * 1e3
    wood, dark, case, red = is_("wood_stock", "wood_fore"), is_("inner", "inner_b"), is_("head_a", "head_b", "round"), is_("shell_a", "shell_b"); horn = is_("bplate", "gripcap")
    fpv = "head_a" in names
    A_ = AO.copy()
    for q, v in ((case | red, .84), (is_("bright", "receiver", "lever", "slide"), .66), (is_("barrel", "trig1", "trig2", "swivel", "swivel_b", "tang"), .6)): A_[q] = np.maximum(A_[q], v)
    c = np.zeros(p.shape)
    base = np.array((46., 47., 50.))
    c[:] = base
    for q, v in ((("receiver", "tang"), (64, 62, 57)), (("lever", "slide"), (58, 57, 56)), (("barrel",), (30, 32, 38)), (("rib",), (28, 29, 33)), (("bright",), (104, 104, 102)), (("guard",), (44, 44, 46)), (("trig1", "trig2"), (74, 72, 67)), (("screw",), (66, 65, 62)), (("bplate", "gripcap"), (26, 25, 24)), (("swivel", "swivel_b"), (62, 62, 62)), (("fsight",), (40, 40, 42))): c[is_(*q)] = v
    if fpv:                                                                                  # colours of the case-hardening: clouds of blue, brown and straw
        k = is_("receiver", "tang"); q = p[k]; n1, n2, n3 = noise(q, 34, 81), noise(q + .05, 52, 82), noise(q + .11, 90, 83)
        for m_, col in ((SF.ss(.50, .64, n1 * .7 + n3 * .3), (52, 62, 82)), (SF.ss(.48, .64, n2 * .7 + n3 * .3), (106, 80, 50)), (SF.ss(.60, .74, noise(q + .2, 28, 84)), (112, 104, 84))): c[k] = c[k] * (1 - .62 * m_[:, None]) + np.array(col, float) * (.62 * m_)[:, None]
    else: c[is_("receiver", "tang")] = (72, 70, 68)
    k = is_("barrel") & (Z_ < ZB + .8) & (n[:, 2] < -.6); c[k] = (92, 92, 91)                # ends of the barrels bright
    c *= 1.06
    G_ = SC_.load(str(_HERE / "work" / (TAG + ".glb")))
    part = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in G_ if f(q)]
    d = SF.edges(str(_HERE), part(lambda q: not q.startswith("wood") and q != "inner"), p, deg=26, reach=.0014)
    d[wood] = SF.edges(str(_HERE), part(lambda q: q.startswith("wood")), p[wood], deg=30, reach=.0014)
    k = wood & (Z_ > Z(770)) & (Z_ < Z(1146))
    d[k] = np.maximum(d[k], .0010)                                                          # no pale line round the inlet for the action
    k = is_("barrel") & (np.abs(n[:, 2]) < .25)
    d[k] = np.maximum(d[k], .0010)                                                           # the flat faces of a round part have no edges to wear
    steel = ~(wood | dark | case | red)
    c0 = c.copy()
    c = SF.metal(c, p, n, A_, d, noise, steel, .95, nicks=.5, wear=.7, halo=.7, keep=show.kept); show.steel(steel, c0, np.where(is_("barrel", "rib"), .32, .38), A_)
    for q, sheen, nicks, wear in ((is_("rsight", "fsight"), .75, .22, .5), (is_("rib", "lever"), .8, .2, .5)):      # close to the eye: calm
        if q.any(): c = np.where(q[:, None], SF.metal(c0, p, n, A_, d, noise, q, sheen, nicks=nicks, wear=wear, halo=wear, keep=show.kept), c); show.steel(q, c0, .40, A_)
    show.tell(horn, .10 * A_[horn] ** .8, .42)                                               # butt plate and grip cap are of horn
    r = np.hypot(X_, Y_ - AX)
    if fpv:                                                                                  # two engraved bands round the barrels at the breech
        for u in (Z(1010), Z(1019)):
            k = is_("barrel") & (np.abs(Z_ - u) < 1.5) & (np.hypot(np.abs(X_) - bx(Z_), Y_ - by(Z_)) > 11.8); t_ = np.arctan2(Y_ - by(Z_), np.abs(X_) - bx(Z_)); cut = (np.abs(Z_[k] - u) > 1.15) | (np.abs((t_[k] * 13.4 / 1.1 + np.abs(Z_[k] - u)) % 1 - .5) < .2); c[k] *= np.where(cut, 1.9, .95)[:, None]; show.deeper(k, .1 * cut)
    k = is_("rib") & (n[:, 1] > .8); cut = (Z_[k] / 1.1) % 1 < .45; c[k] *= np.where(cut, .62, 1.12)[:, None]; show.deeper(k, .1 * cut); show.dull(k, .6)      # matted crosswise
    k = is_("fsight") & (Y_ > RIB + 1.3); c[k] = (188, 184, 172); show.bright(k, p, A_, noise, .5, .30)                             # bead of German silver
    k = is_("lever") & (Z_ < Z(853)) & (Z_ > Z(826)); q = np.minimum(np.abs(((X_ + Z_) / 1.2) % 1 - .5), np.abs(((X_ - Z_) / 1.2) % 1 - .5))[k]; c[k] *= np.where(q < .13, .5, 1.05)[:, None]; show.deeper(k, .15 * (q < .13))
    show.hole(c, is_("barrel") & (Z_ > ZB + 72) & (np.minimum(np.hypot(np.abs(X_) - bx(Z_), Y_ - by(Z_)), 99) < 9.5) & (n[:, 2] > -.9), (15, 15, 16))
    if wood.any():
        P_, Q, a, e = p[wood], n[wood], A_[wood], d[wood]
        zz, yy = Z_[wood], Y_[wood]
        B_ = P_ + np.stack([noise(P_, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        hg = is_("wood_fore")[wood]
        W = np.where(hg[:, None], SF.walnut(B_, Q, a, e, noise, (0, .02, 1), (.028, .02), 43, .9), SF.walnut(B_, Q, a, e, noise, (0, .06, 1), (.022, .04), 91, 1.0))
        W = W * (.95, .72, .53)
        W = WD.streaks(W, B_, noise, 95, .50, 42, 150)
        W[hg] *= (.93, .90, .88)
        g = lambda a_, b_, s: np.exp(-((zz - (a_ + b_) / 2) / ((b_ - a_) / 2)) ** 2) * s
        W = WD.worn(W, "drilling", not fpv, GAIN[not fpv], P_, Q, a, e, noise, 67, steel=p[steel][::7], hands=np.maximum(g(-60, 50, .9), g(210, 400, .5)), used=.85, keep=show.kept)
        if not fpv: s_ = (zz < B0 + 14) & (Q[:, 2] < -.5); W[s_] = 24
        # checkering at grip and fore-end: diamonds cut with two sets of lines, a border round them
        cut = np.zeros(len(P_)); sg = np.where(X_[wood] > 0, 1.0, -1.0); arc = np.arctan2(np.abs(X_[wood]), 40) * 0 + yy
        for poly in (((576, 312), (640, 337), (655, 308), (700, 263), (776, 224), (752, 156), (702, 176), (642, 236), (604, 272)), ((1178, 152), (1262, 126), (1466, 124), (1362, 157), (1350, 176), (1176, 183), (1232, 167))):
            q = [A(u) for u in poly]; v2 = np.stack([zz, yy], -1); in_ = within(q, v2) & (np.abs(Q[:, 0]) > .32)
            if not fpv: W[in_] *= .74; continue
            rim = in_ & ~(within(q, v2 + (1.3, 0)) & within(q, v2 - (1.3, 0)) & within(q, v2 + (0, 1.3)) & within(q, v2 - (0, 1.3)))
            l1, l2 = (zz * .47 + yy * .88) / 1.25, (zz * .47 - yy * .88) / 1.25; g_ = np.minimum(np.abs(l1 % 1 - .5), np.abs(l2 % 1 - .5)); W[in_] = W[in_] * np.where(g_[in_] < .15, .42, .92)[:, None]; W[rim] *= .7; cut[in_ & (g_ < .15)] = .35
        c[wood] = np.clip(W, 0, 235); show.wood(wood, A_, cut)
        if not fpv: k = wood.copy(); k[wood] = s_; show.tell(k, .10 * A_[k] ** .8, .42)
    if case.any():
        c[case] = np.array([170., 132, 70]) * ((.88 + .12 * noise(p[case], 260, 3)) * (.45 + .55 * A_[case]))[:, None] + (SF._studio_spec(n[case], np.full(case.sum(), .4)) * 26)[:, None]; show.brass(case, np.broadcast_to([170., 132, 70], (case.sum(), 3)), p, A_, noise)
    if red.any():
        c[red] = np.array([128., 30, 26]) * ((.84 + .2 * noise(p[red], 140, 3)) * (.5 + .5 * A_[red]))[:, None] + (SF._studio_spec(n[red], np.full(red.sum(), .3)) * 14)[:, None]; show.tell(red, .10 * A_[red] ** .8, .50)

    def mark(sel, text, u, v, asp, k_=.55, col=None):
        """Struck letters; col: filled with paint."""
        s = sel & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if s.any():
            t = SF.stamp(text, u[s], v[s], asp) * k_
            c[s] = c[s] * (1 - t[:, None]) + np.array((18., 18, 19) if col is None else col, float) * t[:, None]
            show.deeper(s, .2 * t)
    if fpv:
        # engraving: scrolls in fields at both sides of the frame, a line along its edge, rays round the pins; names of maker and steel
        side_ = is_("receiver") & (np.abs(n[:, 0]) > .8) & (Y_ < Y(128)); q = p[side_] * (0, 1, 1); f_ = noise(q, 95, 91) * 5.0; l_ = np.abs(f_ % 1 - .5) < .055
        fld = np.zeros(side_.sum(), bool)
        for X0, y0, r_ in ((1012, 154, 26), (1076, 150, 22)): z_, y_ = A((X0, y0)); fld |= np.hypot((Z_[side_] - z_) / 1.25, Y_[side_] - y_) < r_ * U
        i_ = np.nonzero(side_)[0][l_ & fld]; c[i_] *= .55; show.deeper(i_, .1)
        ball = is_("receiver") & (Y_ > Y(122)) & (np.abs(X_) > 9); f_ = noise(p[ball], 95, 92) * 5.0; i_ = np.nonzero(ball)[0][(np.abs(f_ % 1 - .5) < .05) & (np.abs(Y_[ball] - AX) < 9)]; c[i_] *= .6; show.deeper(i_, .1)
        for X0, y0, r0, r1 in ((1110, 165, 6.4, 10.4), (1000, 168, 3.6, 6.0)):
            z_, y_ = A((X0, y0)); d_ = np.hypot(Z_ - z_, Y_ - y_); t_ = np.arctan2(Y_ - y_, Z_ - z_); k = side_ & (d_ > r0) & (d_ < r1) & (np.abs((t_ * 18 / math.pi) % 1 - .5) < .16); c[k] *= .6; show.deeper(k, .1)
        fl = is_("barrel") & (np.abs(X_) > 14); a_ = Y_ - by(Z_)
        for s_ in (-1, 1): u = (Z_ - Z(1210)) / 66. if s_ > 0 else (Z(1355) - Z_) / 66.; mark(fl & (X_ * s_ > 0), "KRUPP-LAUFSTAHL", u, (7.6 - a_) / 3.0, 17.0, .5, (92, 92, 92))
        for s_ in (-1, 1): u = (Z_ - Z(1012)) / 50. if s_ > 0 else (Z(1122) - Z_) / 50.; mark(side_ & (n[:, 0] * s_ > 0), "J.P.SAUER & SOHN SUHL", u, (Y(177) - Y_) / 2.6, 17.5, .55)
        # stamp of the air force: an eagle, in the butt at the right and on the right barrel
        E_ = [(0, 7), (1.6, 8), (3, 7), (2.6, 5.6), (18, 10), (17, 7.4), (14, 6.6), (14.6, 5), (10, 4), (10.4, 2.4), (5, 2), (3.4, -1), (5, -5), (2, -3.6), (1.6, -8), (0, -6), (-1.6, -8), (-2, -3.6), (-5, -5), (-3.4, -1), (-5, 2), (-10.4, 2.4), (-10, 4), (-14.6, 5), (-14, 6.6), (-17, 7.4), (-18, 10), (-2.6, 5.6)]
        for k, X0, y0, sc, col in ((is_("wood_stock") & (n[:, 0] > .7), 226, 316, 1.0, .5), (is_("barrel") & (X_ > 14), 1082, 92, .62, None)):
            z_, y_ = A((X0, y0)); i_ = np.nonzero(k & (np.abs(Z_ - z_) < 22) & (np.abs(Y_ - y_) < 13))[0]
            if len(i_):
                in_ = within(np.array(E_) * sc, np.stack([Z_[i_] - z_, Y_[i_] - y_], -1)); c[i_[in_]] = c[i_[in_]] * col if col else c[i_[in_]] * .5 + np.array([96., 97, 98]) * .5; show.deeper(i_[in_], .15 if col else .08)
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)


def script():
    P = Script()
    stock(P); receiver(P); lever(P); guard(P); barrels(P); shells(P)
    return P.text()


def build(level):
    import sculta as SC_
    import under_plate
    return under_plate.cleared([Part(n, v, f) for n, v, f in SC_.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))])
