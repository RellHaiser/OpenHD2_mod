"""fm2429.py : French FM Mle 1924 M29 (Chatellerault), made new from photos 2026-12-29 at real size (1,080 mm). New to the game (item 440).
R(X, Y) = a pixel of right.webp (right side, level, .5416 mm a pixel); L(X, Y) = one of left.png (left side, .9053 mm). Checked with the sight radius of 640 mm.
Close-ups: ima_05 / 13 (rear sight), ima_08 (front sight, collar of the legs), ima_12 / 15 (left side, lid), px_01 / 02 (butt, grip). ima_* is another variant with a wider gas tube: not measured.
Millimetres, x right, y up, z to the muzzle; trigger where the ZB vz. 26's is, because its clips are used (fm2429_clips.py). Two triggers: the rear one (part `trigger`) fires bursts, the finger lies there.
Sights left of the bore, past magazine and lid; the front sight is up, the magazine's lid folded forward, its catch (the tall leaf) behind the magazine. Legs down and shorter than life, so that the feet end at the game's height."""
import math
import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _p in (str(_ROOT),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import outline as O
from cast import Script, across, along, at, circ, round_poly, tube, turn_x, turn_z, vertical
from outline import body, pts, soft
from solids import box, capsule, curve, oval, side

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
TAG = "fm"
ROOT = "w_fm2429"
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 1.9, "fsight": 1.2, "upper": 1.0, "lid": 1.0, "catch": 1.3, "rail": .9, "frame": .85, "bolt": .8, "jacket": .5, "barrel": .6, "band": .7, "collar": .7, "gas": .45, "bipod": .5, "leg": .3, "foot": .35, "brace": .35, "wood_butt": .5, "wood_grip": .7,
         "wood_fore": .7, "cap": 1.0, "bplate": .4, "ring": .6, "handle": 1.0, "slide": .9, "lever": 1.0, "mag": .85, "round": .9, "trigger": .8, "trigger1": .7, "pin": .8, "hider": .6, "plate": .5}
GAIN = (1.0, 1.38)
CREASE = {"wood_butt": 32, "wood_grip": 34, "wood_fore": 34, "gas": 70, "mag": 40}

AX, S, SL = 50.5, .5416, .9053
R = lambda q: (46.0 + (q[0] - 597) * S, AX + (360 - q[1]) * S)
B0 = 46.0 + (4 - 597) * S
L = lambda q: (B0 + (1196 - q[0]) * SL, AX + (219 - q[1]) * SL)
O.setup(R, lambda X: R((X, 0))[0], lambda y, x=0: R((0, y))[1])
Z = lambda X: R((X, 0))[0]
Y = lambda y: R((0, y))[1]
poly = lambda T, q, n=3: round_poly([T(u) for u in q], [u[2] if len(u) > 2 else 0 for u in q], n)
MUZ = Z(1998)

RS, FS = 611.0, 1783.0                                                    # rear peep, front blade (pixels)
_r, _f = (Z(RS), AX + 24.0), (Z(FS), AX + 19.5)
line = lambda z: _r[1] + (_f[1] - _r[1]) * (z - _r[0]) / (_f[0] - _r[0])
OFF = lambda z=0: -23.5
WU, WL, WG, WT = 16.5, 18.3, 13.0, 10.5                                    # half widths: receiver, lid, grip, trigger frame
WW = 21.0                                                                # the wooden fore-grip
TRAVEL = 95.0
PIN = R((602, 467))
TRIG = [(592, 476), (595, 490), (594.4, 503), (597.6, 516), (603.6, 525), (611, 528.6), (607, 520), (603, 508), (603, 495), (607, 486), (613, 476)]
TRIG1 = [(652, 476), (653, 490), (650, 503), (651, 515), (655.4, 526), (658.6, 530), (660, 524), (657, 512), (657.6, 498), (661.4, 487), (668, 476)]
GUARD = [(717, 474), (716, 486), (714.6, 499), (711, 512), (703, 523.6), (689, 532), (672, 534.6), (636, 534.8), (602, 534.4), (587, 531.6), (576.6, 523), (571, 510), (570.8, 497), (575.6, 485), (584, 476)]
KNOB = np.array([31.0, Y(405), Z(851)])                                   # middle of the cocking knob, forward


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["handle"], "gunlock01": ["slide"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (_to_fpv, {ROOT: None, "mag2": ["w_mag"]})}


def pin_(P, q, r, w, s, T=None, h=1.4, slot=None, name="pin", n=16):
    """Head of a pin or screw on side s, standing h above the half width w; slot = its angle."""
    z, y = (T or R)(q)
    P.part(name, turn_x(sorted([(s * (w - 2), r), (s * (w + h - .4), r), (s * (w + h), r - .4)]), n, z, y), *(["box(%.2f,2.4,1.0) | rot(0,%.0f,0) | move(%.3f,%.3f,%.3f)" % (3 * r, slot, z, -s * (w + h + .5), y)] if slot is not None else []))


# --------------------------------------------------------------------------- receiver

BODY = [(464, 448), (464, 337, 2), (470, 328, 2), (488, 327, 2), (498, 335.6, 3), (612, 336, 1), (613, 329, 1), (643, 312.4, 1), (684, 305, 3), (694, 297, 3), (696, 288.6, 3), (703, 284.4, 3), (711, 287, 3), (717, 298, 3), (724, 306, 1), (893, 305, 1), (898, 299, 2), (906, 296.6, 3),
        (914, 302, 3), (918, 324, 3), (927, 342, 6), (944, 352.4, 5), (1098, 353, .6), (1098, 444, 1), (816, 446), (811, 455, 2), (780, 455, 2), (774, 448)]


def receiver(P):
    well = box(Z(722) - 1.0, Z(893) + 1.4, -12.7, 12.7, AX + 7.4, 200)
    port = across([(4, q := pts([(750, 349, 1.6), (757, 346.4, 2), (898, 346.4, 3), (908, 354, 3), (908, 368, 3), (900, 377.6, 3), (757, 377.6, 2), (750, 370, 2)])), (30, q)])
    tray = box(Z(494), Z(641), -11.6, 11.6, Y(334), 200)                   # behind the magazine it is open on top: the sight lies in it
    P.part("upper", body(pts(BODY), -WU, WU, .8, 2), well, port, tray)
    P.part("inner", box(Z(722) - 1.6, Z(893) + 1.8, -13.0, 13.0, AX + 5.4, AX + 7.8), box(Z(740), Z(900), 5, 20, AX, AX + 9)); P.part("inner", box(Z(748), Z(910), 3.6, 4.4, Y(379), Y(345)))
    P.part("bolt", body(pts([(753, 351), (904, 351), (904, 375.4), (753, 375.4)]), 4.2, 11.4, .5), box(Z(848), Z(860), 9.6, 20, Y(371), Y(355))); P.part("bolt", body(pts([(860, 356, .6), (870, 356), (873, 352.6, 1), (888, 352.6, 1), (891, 357), (906, 357), (906, 370), (891, 370), (888, 375), (873, 375), (870, 370), (860, 370, .6)]), 9, 12.4, .4))
    # round end of the receiver over the barrel, under the lid
    P.part("upper", turn_z([(Z(930), 14.0), (Z(931), 14.5), (Z(1097), 14.5), (Z(1099), 14.0)], 40, 0, AX))
    # edge under the receiver, pressed ribs of the frame
    P.part("frame", body(pts([(488, 440, 1), (764, 440, 2), (772, 446, 2), (770, 451, 1), (488, 451, 1)]), -WU - 1.0, WU + 1.0, .5))
    # catch of the magazine: button plate on the right, oval on the left, tall leaf
    P.part("catch", body(pts([(652, 318, 1), (712, 316.6, 2), (716, 321, 2), (715, 331, 2), (708, 335.4, 2), (676, 332, 2), (664, 326, 2), (651, 324, 1)]), WU - 1, WU + 1.3, .4)); pin_(P, (690, 333), 4.8, WU + 1, 1, h=2.4, n=26)
    P.part("catch", body(poly(L, [(777, 202, 1.6), (800, 202, 1.6), (800, 213.6, 1.6), (777, 213.6, 1.6)]), -WU - 1.4, -WU + 1, .4)); P.part("catch", body(poly(R, [(688.6, 231.6), (697, 238), (705, 286), (694, 286)]), -7.4, 7.4, 0)); pin_(P, (703, 291.6), 4.4, WU, 1, h=.6, slot=70, n=22); pin_(P, (703, 291.6), 4.4, WU, -1, h=.4, n=22)
    # pivot of the lid with its lever on the left
    pin_(P, (905, 309), 6.6, WU, 1, h=1.0, n=26); a, b = L((649, 204.6)), L((682, 205)); pin_(P, (649, 204.6), 7.4, WU, -1, L, 2.6, n=26, name="lever"); pin_(P, (682, 205), 5.8, WU, -1, L, 2.4, n=22, name="lever"); P.part("lever", body([(b[0], b[1] - 3.2), (a[0], a[1] - 4.4), (a[0], a[1] + 4.4), (b[0], b[1] + 3.2)], -WU - 1.8, -WU + 1, .3))
    # hinge plate and pins at the rear left
    P.part("frame", body(poly(L, [(902, 212, 1.4), (923, 212, 1), (923, 231, 1), (902, 231, 1.4)]), -WU - .9, -WU + 1, .3)); P.part("frame", body(poly(L, [(905, 268, 1), (923, 268, 1), (923, 286, 2), (907, 286, 2)]), -WU - .9, -WU + 1, .3)); pin_(P, (913, 278), 3.8, WU + .6, -1, L, .7, n=18)
    # right: arm that locks the trigger group, with its square screw
    P.part("lever", body(pts([(466, 460, 2), (466, 450, 3), (474, 436, 5), (484, 424.4, 5), (536, 424.4, 3), (544, 430, 3), (538, 437, 3), (494, 438, 3), (487, 446, 4), (487, 460, 5), (478, 468, 4)]), WU - 1, WU + 2.2, .5, 2)); pin_(P, (476, 456.6), 4.7, WU + 2, 1, h=1.2, slot=0, n=22); pin_(P, (536, 430), 2.9, WU + 2, 1, h=1.6)
    # lock of the barrel: disc with its lever, plate at the front edge
    a, b = R((1076, 409)), R((1024, 409.6)); pin_(P, (1076, 409), 6.6, WU, 1, h=2.6, n=28, name="lever"); pin_(P, (1076, 409), 3.4, WU + 2.6, 1, h=.5, n=18); pin_(P, (1024, 409.6), 3.4, WU, 1, h=2.8, name="lever"); P.part("lever", body([(b[0], b[1] - 3.0), (a[0], a[1] - 3.4), (a[0], a[1] + 3.4), (b[0], b[1] + 3.0)], WU - 1, WU + 1.7, .3))
    P.part("frame", body(pts([(1092, 386, .6), (1101.6, 386, .6), (1101.6, 436, .6), (1092, 436, .6), (1094, 422, 3), (1094, 398, 3)]), -WU - .7, WU + .7, .3)); pin_(P, (1060, 356), 1.3, WU, 1, h=.4, n=10); P.part("inner", box(Z(1074), Z(1078), WU - 2, WU + .05, Y(361), Y(354)))
    # housing of the cocking slide: two rails with a front end, slide between them
    ch = across([(WU + .3, q := round_poly([(Z(560), Y(425.4)), (Z(938), Y(425.4)), (Z(946), Y(419)), (Z(946), Y(405)), (Z(938), Y(399)), (Z(560), Y(399))], [0, 5, 4, 4, 5, 0], 4)), (40, q)])
    P.part("rail", body(pts([(617, 389, 1), (959, 389, 3), (955, 431, 1), (624, 431, 1)]), WU - 1, WU + 4.4, .5), ch)
    P.part("slide", body(pts([(627, 400.4, .6), (936, 400.4, 5), (943.4, 407, 5), (943.4, 418, 5), (936, 424, 5), (627, 424, .6)], 0, 4), WU + .5, WU + 3.6, .6, 2)); x, y, z = KNOB
    P.part("handle", turn_x([(WU + 2.6, 9.4), (WU + 7, 9.2), (WU + 7.6, 9.6), (WU + 8.2, 11.4), (WU + 9.0, 11.9), (37.4, 11.9), (38.4, 11.2), (38.8, 10.0)], 34, z, y), turn_x([(38.3, 7.2), (41, 7.2)], 24, z, y)); P.part("handle", turn_x([(37, 5.0), (38.6, 5.0), (38.9, 4.4)], 20, z, y))
    P.part("upper", body(pts([(464, 392), (600, 392), (618, 396), (618, 424), (464, 424)]), WU - 1, WU + .5, .4))


def lid(P):
    """Cover of the magazine opening, folded forward over the barrel's end: a channel with a sprung strip on top."""
    top = lambda X: 287.0 + (X - 925) * 10 / 169
    out = pts([(924, top(924), 1.4), (1094, top(1094), 1.4), (1095.4, 364, 3), (926, 356, 5)]); cut = across([(-WL + 1.6, q := pts([(900, top(900) + 3.4), (1090.4, top(1090) + 3.4), (1091, 400), (900, 400)])), (WL - 1.6, q)])
    P.part("lid", body(out, -WL, WL, .9, 2), cut)
    P.part("lid", body(pts([(928, top(928) - 5, .5), (1093, top(1093) - 5, .5), (1093, top(1093) + 1), (928, top(928) + 1)]), -8.0, 8.0, .4)); P.part("lid", body(pts([(931, top(931) - 6.6, .4), (1000, top(1000) - 6.6, .4), (1000, top(1000)), (931, top(931))]), -4.6, 4.6, .2))
    P.part("lid", body(pts([(903, 297, 2), (927, 290, 1), (927, 304, 1), (908, 312, 3)]), -10.0, 10.0, .8, 2))
    pin_(P, (1050, 332), 3.4, WL, 1, h=.7); P.part("lever", body(pts([(1047, 327, 1), (1054, 327, 1), (1050, 341, 1), (1043, 341, 1)]), WL - .5, WL + .8, .3)); pin_(P, (944, 322), 2.7, WL, 1, h=.6)
    pin_(P, (1056, 338), 3.4, WL, -1, h=.8); a, b = R((1056, 338)), R((1028, 334)); P.part("lever", body([(b[0], b[1] - 1.4), (a[0], a[1] - 2.6), (a[0], a[1] + 2.6), (b[0], b[1] + 1.4)], -WL - 1.0, -WL + .5, .2)); pin_(P, (944, 326), 2.7, WL, -1, h=.6)


# --------------------------------------------------------------------------- trigger group, grip, fore-grip

GF = curve([(482, Z(516)), (488, Z(526)), (500, Z(546)), (507, Z(557)), (515, Z(561)), (530, Z(561)), (545, Z(559.4)), (560, Z(557)), (580, Z(556)), (600, Z(556.4)), (625, Z(558)), (636, Z(556)), (642, Z(551)), (645, Z(543))])
GR = curve([(482, Z(512)), (490, Z(510)), (510, Z(505)), (533, Z(499)), (555, Z(495.4)), (580, Z(493.4)), (610, Z(493)), (632, Z(494)), (640, Z(497)), (645, Z(503))])


def gsec(y, n=26):
    """Section (x, z) of the grip at the photo's row y."""
    f, r = GF(y), GR(y); c, h = (f + r) / 2, (f - r) / 2; w = float(np.interp(y, (482, 490, 500, 520, 636, 642, 645), (8.6, 10.6, 12.0, WG, WG, WG - .8, WG - 2.6))); s = lambda v: math.copysign(abs(v) ** (2 / 2.8), v)
    return (Y(y), [(w * s(math.cos(t)), c + h * s(math.sin(t))) for t in (2 * math.pi * (j + .5) / n for j in range(n))])


def group(P):
    P.part("frame", body(pts([(466, 446), (764, 446), (748, 453, 8), (731, 465, 8), (719, 480, 4), (714, 480), (700, 479.4), (504, 479.4), (494, 482, 5), (480, 473, 6), (466, 470, 1)]), -WT, WT, .8, 2))
    P.part("frame", body(pts([(500, 476), (592, 476), (582, 481, 4), (573, 491, 5), (569.6, 503, 5), (571, 516, 5), (577, 526, 4), (586, 533.4, 1), (574, 533.6, 3), (565, 540, 3), (560, 548, 1), (552, 520), (506, 520), (503.4, 512, 1), (502, 498, 4), (496, 486, 5)]), -WT + 1.6, WT - 1.6, 0))
    O_ = O.strap(GUARD, 2.0, 6.4, 3); P.part("guard", O_); P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.4, 3.4, .6, 2)); P.part("trigger1", body(soft(TRIG1, .5, 2, 2), -3.4, 3.4, .6, 2))
    P.part("lever", body(pts([(573, 452, 1), (580, 452.6, 1), (602, 459, 3), (616, 462, 5), (618, 471, 5), (608, 476, 5), (600, 470, 4), (577, 460, 1)]), WT - 1, WT + 2.4, .5, 2)); pin_(P, (610, 468), 4.0, WT + 2, 1, h=1.2, n=20); pin_(P, (660, 469), 2.7, WT, 1, h=.9, slot=20); pin_(P, (838, 283), 2.7, WT, -1, L, .9); pin_(P, (572, 456), 1.4, WT, 1, h=.6, n=8)
    P.part("wood_grip", vertical([gsec(y) for y in (645, 643.6, 641, 636, 626, 605, 580, 560, 545, 530, 518, 510, 504, 498, 492, 487, 482)]))
    for q, a, b in (((529, 522), 60, -40), ((520, 617.4), -70, 30)): pin_(P, q, 4.3, WG - .4, 1, h=.7, slot=a, n=22); pin_(P, q, 4.3, WG - .4, -1, h=.7, slot=b, n=22)


HR, HL = Y(438), Y(446)
FTOP = [(814, 447), (884, 446), (892, 440, 6), (906, 428, 8), (920, 423, 6), (994, 423, 10), (1012, 432, 8), (1026, 437, 6), (1098, 437)]      # its upper edge on the right


def fsec(X, top):
    """Section of the fore-grip: broad above and below, between them a groove for the fingers; ends rounded towards the front and the rear."""
    e = min(1.0, max(0.0, min(X - 813, 1099.6 - X) / 16)); k = (1 - (1 - e) ** 2) ** .5; b = 525 - 15 * (1 - k); w = lambda v: v - 1.6 * (1 - k)
    h = [(0, b), (w(12), b), (w(17), b - 2), (w(19.4), b - 8), (w(20), b - 15), (w(19.4), 502), (w(17.4), 494), (w(16.6), 484), (w(16.6), 470), (w(17.6), 458), (w(20), 449), (w(WW), 446), (w(WW), top), (0, top)]
    q = [(x, Y(y)) for x, y in h]
    return (Z(X), q + [(-x, y) for x, y in q[::-1] if x > 1e-6])


def fore(P):
    XX = [813, 815, 819, 825, 832, 850, 950, 1060, 1082, 1089, 1094, 1098, 1099.6]; f = lambda t: along([fsec(X, t) for X in XX])
    hl = [across([(-60, q := circ(*R((X, 474.4)), 10.4, 24)), (60, q)]) for X in (871, 1040)] + [across([(-60, q := circ(*R((972, 482.6)), 3.6, 12)), (60, q)])]
    slot = box(Z(800), Z(1110), -WU - .06, WU + .06, Y(447.6), Y(380)); a = pts([(780, 400)] + FTOP + [(1120, 400)], 0, 4)
    up = across([(0, a_ := pts([(790, 380), (790, 447)] + FTOP + [(1120, 437), (1120, 380)], 0, 4)), (60, a_)]); lf = across([(-60, b_ := [L((730, 180)), L((730, 260.6)), L((530, 260.6)), L((530, 180))]), (0, b_)])
    P.part("wood_fore", f(400), slot, up, lf, *hl); pin_(P, (972, 482.6), 2.7, 8.0, 1, h=.6, slot=30, n=12)


# --------------------------------------------------------------------------- barrel, gas tube, legs

GY = Y(412)
HZ, HY = Z(1737), Y(400)                                                  # hinge of the legs
DROP = 238.0                                                              # feet below the bore, as the game's guns
LEG = 232.0
_dy = DROP - (AX - HY)
LDIR = np.array([.36 * LEG, -_dy, math.sqrt(max(0.0, LEG ** 2 - _dy ** 2 - (.36 * LEG) ** 2))]) / LEG
LDIR /= np.linalg.norm(LDIR)


def ring(z0, z1, r, n=36, c=.5, y=None):
    return turn_z([(z0, r - c), (z0 + c, r), (z1 - c, r), (z1, r - c)], n, 0, AX if y is None else y)


def front(P):
    P.part("jacket", turn_z([(Z(1099.4), 13.6), (Z(1100.4), 14.1), (Z(1629), 14.1)], 44, 0, AX)); P.part("jacket", ring(Z(1099), Z(1103), 14.6, 44, .3))
    for s in (-1, 1): P.part("jacket", body(pts([(1130, 348.4, .4), (1158, 348.4, .4), (1158, 371, .4), (1130, 371, .4)]), *side(s, 8, 14.5), .3))
    P.part("band", ring(Z(1402), Z(1430), 14.9, 44, .4)); z, y = Z(1415), Y(388.4); P.part("ring", across([(-3.0, q := circ(z, y, 6.6, 22)), (3.0, q)]), across([(-9, q := circ(z, y, 3.9, 18)), (9, q)]))
    # block that joins barrel jacket and gas tube
    P.part("band", ring(Z(1628), Z(1674), 14.8, 44, .8)); P.part("band", body(pts([(1628.6, 362), (1673.6, 362), (1673, 386, 3), (1667, 394, 2), (1666, 424, 3), (1660, 431, 2), (1629, 431, 1)]), -9.6, 9.6, .8, 2)); P.part("band", ring(Z(1629), Z(1667), 12.2, 36, .6, GY))
    pin_(P, (1663, 383), 2.4, 9.0, 1, h=1.0); pin_(P, (1663, 383), 2.4, 9.0, -1, h=1.0); P.part("pin", vertical([(Y(440), circ(0, Z(1645), 4.6, 18)), (Y(439), circ(0, Z(1645), 5.2, 18)), (Y(428), circ(0, Z(1645), 5.2, 18))]))
    P.part("gas", turn_z([(Z(1098), 12.4), (Z(1102), 13.0), (Z(1190), 13.0), (Z(1192.4), 12.4), (Z(1193.4), 11.4), (Z(1640), 11.4)], 32, 0, GY)); P.part("gas", body(pts([(1104, 380), (1190, 384), (1190, 392), (1104, 392)]), -5.6, 5.6, .6)); P.part("inner", turn_z([(Z(1666), 7.4), (Z(1668), 7.4)], 18, 0, GY))
    # barrel, collar of the legs, castellated nut, flash hider
    P.part("barrel", turn_z([(Z(1670), 11.1), (Z(1756), 11.1), (Z(1759), 10.4), (Z(1809), 10.3), (Z(1809.6), 9.2), (Z(1819), 9.2), (Z(1819.6), 10.4), (Z(1846), 10.4), (Z(1848), 9.6)], 40, 0, AX)); P.part("inner", box(Z(1778), Z(1783), 9.4, 10.42, AX - 2.4, AX + 2.0))
    P.part("barrel", *["%s" % body([(Z(1809), -10.3), (Z(1812.4), -10.3), (Z(1812.4), 10.3), (Z(1809), 10.3)], -2.6, 2.6, .2) + " | rot(%d,0,0)" % a + at(0, AX, 0) for a in (0,)]); [P.part("barrel", body([(Z(1808.6), -10.3), (Z(1813), -10.3), (Z(1813), 10.3), (Z(1808.6), 10.3)], -2.4, 2.4, .2) + " | rot(%d,0,0)" % a + at(0, AX, 0)) for a in (45, 90, 135)]
    P.part("hider", turn_z([(Z(1846.6), 8.6), (Z(1849), 7.9), (Z(1856), 7.7), (Z(1988), 15.4), (Z(1996), 15.7), (MUZ, 15.3)], 40, 0, AX), turn_z([(Z(1866), 5.0), (Z(1988), 14.0), (MUZ + 1, 14.4)], 32, 0, AX)); P.part("inner", turn_z([(Z(1866.4), 5.4), (Z(1868), 5.4)], 16, 0, AX))
    P.part("collar", ring(Z(1716), Z(1758), 14.7, 44, .8)); c = pts([(1716.6, 368), (1757.4, 368), (1757, 392, 3), (1750, 409, 3), (1724, 409, 3), (1717, 392, 3)])
    P.part("collar", body(c, -11.6, 11.6, 1.0, 2)); P.part("collar", tube([(-13.4, HY, HZ), (13.4, HY, HZ)], 6.0, 22)); o = np.array([0, HY, HZ])
    ends = []
    for s in (-1, 1):
        D = LDIR * [s, 1, 1]; q = o + [s * 13.4, 0, 0]; T = lambda a, b, r, name="leg", n=14: P.part(name, tube([tuple(q + D * a), tuple(q + D * b)], r, n))
        P.part("bipod", turn_x(sorted([(s * 11, 7.6), (s * 16.4, 7.6), (s * 18.0, 6.0), (s * 18.8, 3.2)]), 26, HZ, HY)); T(2, 26, 7.6, "bipod", 16); T(24, LEG - 14, 6.4); T(80, 92, 7.5, "bipod", 18); T(LEG - 30, LEG - 4, 7.4, "foot", 18); ends.append(q + D * 86)
        f = q + D * LEG; r = lambda L_: [(f[2] + a, f[1] + b) for a, b in L_]
        P.part("foot", body(r([(-26, 5.0), (-18, 1.6), (0, .2), (18, 1.6), (26, 5.0), (30, 9.4), (28.4, 11.4), (22, 7.8), (12, 5.2), (0, 4.4), (-12, 5.2), (-22, 7.8), (-28.4, 11.4), (-30, 9.4)]), f[0] - 14, f[0] + 14, .8, 2), box(f[2] - 23, f[2] - 13, f[0] - 3.4, f[0] + 3.4, f[1] - 10, f[1] + 20)); P.part("foot", tube([tuple(f + [0, 14, 0] - D * 6), tuple(f + [0, 2.6, 0])], 7.0, 14))
    # strut between the legs, folding in the middle
    a, b = ends; m = (a + b) / 2 + [0, -15, 0]
    for u, d in ((a, .9), (b, -.9)): v = (m - u); P.part("brace", "loft([%s])" % ",".join("(%.3f,[%s])" % (h, ",".join("(%.3f,%.3f)" % w for w in ((-1.0 + d + 9, -4.6), (1.0 + d + 9, -4.6), (1.0 + d + 9, 4.6), (-1.0 + d + 9, 4.6)))) for h in (0, 1)) if False else tube([tuple(u + [0, 0, d - 9]), tuple(m + [0, 0, d - 9])], 2.6, 6))
    for u in (a, b, m): P.part("pin", turn_z([(u[2] - 12, 3.4), (u[2] - 6, 3.4)], 12, u[0], u[1]))
    for u in (a, b): P.part("brace", box(u[2] - 11.4, u[2] + 1, u[0] - 3.4, u[0] + 3.4, u[1] - 4, u[1] + 4))


# --------------------------------------------------------------------------- sights

def sights(P):
    x = OFF(); z = Z(FS); t = line(z)
    # front: foot on the barrel, round hinge block, blade
    P.part("fsight", along([(z - 6.4, q := [(-7.4, AX + 8.4), (-8.4, AX + 12.4), (x + 7.4, t - 5.4), (x + 1.6, t - 4.4), (x - 2.6, t - 4.8), (x - 2.6, t - 10.4), (x + 6, AX + 4), (-9.0, AX + 1.6)]), (z + 6.0, q)])); P.part("fsight", turn_z([(z - 5.0, 6.0), (z - 4.4, 6.6), (z + 4.0, 6.6), (z + 4.6, 6.0)], 26, x + 6.4, t - 10.4))
    P.part("fsight", body([(z - 5.8, t - 6), (z + 5.8, t - 6), (z + 5.0, t - .3), (z + 4.6, t), (z - 5.2, t), (z - 5.6, t - .3)], x - 1.0, x + 1.0, .12)); P.part("pin", turn_z([(z - 5.8, 1.7), (z + 5.4, 1.7)], 12, x + 7.0, t - 10.4))
    # rear: two humps of the bed, arm with its wheel, slide with checkered ends, frame with the leaning leaf
    z = Z(RS); t = line(z)
    for s in (-1, 1): P.part("rsight", body(pts([(489, 334), (492, 321, 2), (500, 316, 3), (508, 319, 3), (522, 314.6, 5), (538, 315, 5), (552, 322, 6), (578, 333.4), (578, 336), (489, 336)]), *side(s, 9.0, 12.6), .5))
    P.part("rsight", body(pts([(496, 330), (500, 322, 1), (560, 318.4), (600, 317.4), (600, 322), (560, 325), (512, 333)]), -7.0, 7.0, .3)); P.part("rsight", turn_y_(-0.0, Z(532), Y(323), Y(314), 8.2), *[])
    kn = lambda r: [((r - (.5 if j % 2 else 0)) * math.cos(math.pi * j / 22) + Z(588), (r - (.5 if j % 2 else 0)) * math.sin(math.pi * j / 22) + Y(320)) for j in range(44)]
    P.part("rsight", across([(-19.6, kn(3.2)), (-19.0, kn(3.8)), (-14.6, kn(3.8)), (-14.0, kn(3.2))]), *[]); P.part("rsight", across([(14.0, kn(3.2)), (14.6, kn(3.8)), (18.0, kn(3.8)), (18.6, kn(3.2))])); P.part("rsight", turn_x([(-16, 2.2), (16, 2.2)], 16, Z(588), Y(320)))
    P.part("rsight", body(pts([(598, 331), (598, 326, .4), (640, 326, .4), (640, 331)]), x - 4.6, 9.0, .4)); P.part("rsight", body(pts([(622, 327), (624, 316.4, .5), (641, 312.6, .5), (642, 327)]), -9.4, 9.4, 0))      # cross piece that carries the leaf out to the left
    P.part("rsight", box(z + 1.2, z + 5.4, x - 4.8, x + 6.6, t - 8.6, t - 5.0)); hole = turn_z([(z - 12, 4.2), (z - .7, 3.0), (z + .7, 3.0), (z + 12, 4.2)], 28, x, t); q = [(z - 1.0 + .0, t - 9), (z + 1.2, t - 9), (z + 1.0, t + 4.4), (z - 1.0, t + 4.4)]
    P.part("rsight", along([(z - 1.1, u := round_poly([(x - 5.0, t - 9), (x + 5.0, t - 9), (x + 5.0, t + 4.8), (x - 5.0, t + 4.8)], [0, 0, 2.8, 2.8], 4)), (z + 1.1, u)]), hole)


def turn_y_(x, z, y0, y1, r, n=30):
    return vertical([(y0, circ(x, z, r - .5, n)), (y0 + .5, circ(x, z, r, n)), (y1 - .5, circ(x, z, r, n)), (y1, circ(x, z, r - .5, n))])


# --------------------------------------------------------------------------- butt, magazine

BT = curve([R(q) for q in ((4, 397), (30, 393.8), (80, 392.4), (180, 390), (250, 388), (290, 387), (303, 388.6), (315, 395.6), (327, 402.6), (339, 405), (360, 400.6), (380, 392), (400, 381.4), (414, 372), (427, 354), (438, 345), (448, 342), (467, 342))])
BB = curve([R(q) for q in ((4, 626), (26, 622), (50, 613), (100, 598), (120, 590), (138, 577.6), (150, 573.4), (168, 575), (184, 570), (208, 556), (250, 541), (300, 524), (350, 507), (395, 492), (415, 485), (440, 476), (467, 470))])
BW = curve([(B0, 21.4), (Z(130), 21.4), (Z(230), 20.2), (Z(300), 18.8), (Z(360), 17.0), (Z(420), 16.0), (Z(467), 15.8)])
SEAM = [(467, 340), (440, 330), (404, 360), (400.6, 382), (400.6, 400, 3), (396, 412, 3), (383, 419, 3), (367, 427.6, 6), (361, 440, 7), (365, 453, 6), (377, 459, 3), (403, 457.6, 2), (407.6, 466, 2), (416, 488), (430, 500), (467, 500)]


def butt(P):
    f = lambda z, g=0.0, n=34: (z, oval(float(BT(z)) + g, float(BB(z)) - g, float(BW(z)) + g, n, 2.7, .06)); XX = (13, 28, 50, 80, 110, 128, 140, 152, 170, 188, 210, 250, 285, 298, 306, 314, 322, 331, 340, 352, 366, 380, 392, 402, 412, 422, 432, 444, 456, 466)
    seam = across([(-60, q := pts(SEAM)), (60, q)]); rear = pts([(-10, 380), (16, 380), (12, 402, 3), (16, 450, 6), (19, 492, 8), (17.6, 545, 8), (13, 578, 5), (13, 600, 4), (19, 611, 3), (34, 618, 2), (34, 660), (-10, 660)]); cutr = across([(-60, rear), (60, rear)])
    inlay = across([(17, q := pts([(90, 488, 6), (90, 475, 6), (131, 475), (131, 470), (128, 536), (142, 536), (139, 470), (139, 475), (180, 475, 6), (180, 501, 6), (90, 501, 6)][:3] + [(180, 475, 6), (180, 501, 6), (90, 501, 6)])), (60, q)])
    P.part("wood_butt", along([f(Z(X)) for X in XX]), seam, cutr, across([(19.4, q := circ(*R((135, 455)), 10.8, 26)), (60, q)]), box(Z(127.4), Z(140.6), 19.0, 60, Y(539), Y(456)), across([(19.6, q := capsule(Z(88.6), Z(181.6), Y(487), 15.0, 9)), (60, q)]))
    P.part("cap", along([f(Z(X), .45) for X in (355, 366, 380, 392, 402, 412, 422, 432, 444, 456, 466.4)]), across([(-60, q := pts([(300, 340)] + [(400, 360), (400, 382), (400, 400, 3), (395.4, 412, 3), (382, 418.6, 3), (366.4, 427, 6), (360.4, 440, 7), (364.4, 453.6, 6), (377, 460, 3), (402.6, 458.2, 2), (407, 466, 2), (415, 488)] + [(415, 520), (300, 520)])), (60, q)]))
    for q in ((374, 444.6), (412, 394), (447, 356), (419, 454), (452, 434)): [pin_(P, q, 2.5, float(BW(Z(q[0]))) + .2, s, h=.45, n=14) for s in (-1, 1)]
    # steel sheet of the butt, sling fitting on top, loop below, plate with its hook on the right
    plate = pts([(16, 392, 2), (7, 397.4, 3), (3.4, 407, 3), (10, 450, 9), (13.6, 492, 9), (12.4, 540, 9), (7.6, 577, 6), (7.4, 600, 5), (13.4, 614, 3), (25, 623.4, 2), (33, 621, 1), (33, 617), (19.4, 610.4, 3), (13.6, 600, 4), (13.6, 578, 5), (18.2, 545, 8), (19.6, 492, 8), (16.6, 450, 6), (12.6, 404, 2), (18, 397, 1), (44, 395), (44, 390, 1)])
    P.part("bplate", body(plate, -21.6, 21.6, 1.2, 3)); P.part("bplate", body(pts([(17, 436, 1), (26, 440, 1), (27, 482, 1), (25, 512, 1), (20, 516, 1)]), -21.8, 21.8, .4))
    P.part("ring", body(pts([(40, 395), (42, 384, 2), (50, 380, 2), (58, 384, 2), (76, 389, 1), (96, 391), (96, 396)]), -10.6, 10.6, .8, 2)); P.part("ring", turn_x([(-14.6, 3.2), (-14, 3.8), (14, 3.8), (14.6, 3.2)], 20, *R((49, 387.4)))); P.part("ring", tube([(a, Y(b), Z(X)) for a, b, X in ((-12.6, 386, 49), (-12.6, 381.6, 62), (-9, 380.6, 76), (-4, 382, 82), (4, 382, 82), (9, 380.6, 76), (12.6, 381.6, 62), (12.6, 386, 49))], 1.9, 8))
    z, y = R((198, 574.6)); P.part("ring", across([(-3.2, q := circ(z, y, 6.8, 22)), (3.2, q)]), across([(-9, q := circ(z, y, 3.9, 18)), (9, q)])); P.part("ring", body(pts([(182, 562), (212, 551), (210, 566, 2), (186, 570, 2)]), -3.8, 3.8, .5))
    w = 20.4; P.part("plate", across([(18.6, q := capsule(Z(90), Z(180), Y(487), 13.8, 9)), (w, q)]), box(Z(129), Z(139), w - .8, 40, Y(505), Y(470))); P.part("plate", turn_x([(18.6, 10.0), (w - .1, 10.0), (w + .3, 9.6)], 28, *R((135, 455)))); P.part("plate", body(pts([(131, 466), (138, 466), (137.4, 533, 1), (131.6, 533, 1)]), 18.4, w + .2, .3))
    for q, a in (((103, 487), 0), ((168, 487), 80)): pin_(P, q, 4.0, w - .6, 1, h=1.2, slot=a, n=20)


MTOP, MB = [(749, 4), (772, 4), (787, 6), (914, 47.6)], 336                # upper edge; how deep it goes into the well
MR = lambda y: 749 - 27 * (y - 4) / 301                                   # rear and front edge at the photo's row y
MF = lambda y: 914 - 21 * (y - 47.6) / 257.4
MAGP = [R((MR(MB), MB)), R((749, 4)), R((914, 47.6)), R((MF(MB), MB))]


def magazine(P):
    k = lambda u, y: R((MR(y) + u * (MF(y) - MR(y)), y)); tp = lambda u: float(np.interp(749 + 165 * u, (749, 772, 787, 914), (4, 4, 6, 47.6)))
    P.part("mag", body(O.round_poly([k(.005, MB), k(.005, 4), k(.14, 4), k(.23, 6), k(.995, 47.6), k(.995, MB)], [.6, 1, 0, 1, 1, .6], 3), -11.0, 11.0, .8, 2), box(Z(700), Z(900), -9.4, 9.4, Y(MB) - 4, Y(MB) + 7))
    # the ribs reach .4 mm further than the body: their faces lay in one plane and flickered in the game (tools/coplanar.py)
    for a, b, w in ((0.0, .125, 11.9), (.205, .705, 12.3), (.845, 1.0, 11.9)): P.part("mag", body(O.round_poly([k(a, MB - 26), k(a, tp(a) + .6), k(b, tp(b) + .6), k(b, MB - 26)], [0, .8, .8, 0], 3), -w, w, .4))
    P.part("mag", body(O.round_poly([k(.13, 5.6), k(.13, 1.4), k(.24, 3.4), k(1.004, 45), k(1.004, 49.4), k(.23, 8)], [.3, .4, .4, .5, .3, 0], 2), -12.4, 12.4, .4))
    z = MAGP[0][0] + 3.0; y = MAGP[0][1] + 3.4
    for x_, dy in ((-3.4, 0), (3.4, 6.0)): P.part("round", turn_z([(z + dy * .06, 5.4), (z + .4 + dy * .06, 6.05), (z + 1.4, 6.05), (z + 2.0, 5.2), (z + 3.2, 5.3), (z + 3.8, 6.0), (z + 40, 5.6), (z + 44.6, 4.3), (z + 53, 4.25), (z + 54, 3.85), (z + 62, 3.2), (z + 72, 1.4), (z + 74, .4)], 18, x_, y + dy))


def script():
    P = Script()
    receiver(P); lid(P); group(P); fore(P); front(P); sights(P); butt(P); magazine(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- carried model, four levels

def script_world(k):
    P = Script(); n = (16, 10, 6, 4)[k]; c_ = .8 if k == 0 else 0; q_ = lambda L_: [R(u) for u in L_]
    b3 = [(464, 448), (464, 334), (470, 328), (488, 327), (498, 335.6), (612, 335.6), (643, 312), (688, 304), (697, 288), (711, 287), (724, 306), (893, 305), (898, 299), (914, 302), (927, 342), (944, 352), (1098, 353), (1098, 444), (816, 446), (811, 455), (780, 455), (774, 448)]
    P.part("upper", body(q_(b3 if k == 0 else [(464, 448), (464, 330), (498, 334), (612, 334), (695, 302), (900, 302), (940, 352), (1098, 353), (1098, 446)] if k < 3 else [(464, 448), (464, 332), (720, 304), (1098, 340), (1098, 446)]), -WU, WU, c_),
           *([across([(5, u := q_([(750, 347), (906, 347), (906, 377), (750, 377)])), (30, u)]), box(Z(494), Z(641), -11.6, 11.6, Y(334), 200)] if k == 0 else []))
    P.part("jacket", turn_z([(Z(930), 14.3), (Z(1629), 14.2)] if k < 3 else [(Z(930), 14), (Z(1670), 13)], n, 0, AX))
    top = lambda X: 287.0 + (X - 925) * 10 / 169
    if k < 3: P.part("lid", body(q_([(924, top(924)), (1094, top(1094)), (1095, 364), (926, 356)]), -WL, WL, c_)); P.part("lid", body(q_([(903, 297), (927, 290), (927, 306), (908, 312)]), -10, 10, 0)) if k < 2 else None
    if k == 0: P.part("lid", body(q_([(928, top(928) - 5), (1093, top(1093) - 5), (1093, top(1093) + 1), (928, top(928) + 1)]), -8, 8, 0)); P.part("bolt", box(Z(753), Z(904), 0, 11.4, Y(375), Y(351)))
    if k < 2:
        P.part("catch", body(q_([(688.6, 231.6), (697, 238), (706, 290), (694, 290)]), -7.4, 7.4, 0)); P.part("catch", body(q_([(652, 318), (716, 317), (714, 335), (664, 326)]), WU - 1, WU + 1.5, 0)); P.part("rail", body(q_([(617, 389), (959, 389), (955, 431), (624, 431)]), WU - 1, WU + 4.2, 0))
        P.part("handle", turn_x([(WU + 2, 9), (WU + 8, 9.6), (WU + 8.6, 11.8), (38.4, 11.6)] if k == 0 else [(WU + 2, 10), (38.4, 11.4)], (14, 7)[k], *R((851, 405))))
        P.part("lever", body(q_([(466, 458), (474, 436), (484, 424.4), (542, 424.4), (540, 437), (494, 438), (487, 446), (484, 466)]), WU - 1, WU + 2.4, 0)); a, b = R((1076, 409)), R((1024, 409.6)); P.part("lever", body([(b[0] - 3, b[1] - 3), (a[0], a[1] - 6), (a[0] + 5, a[1]), (a[0], a[1] + 6), (b[0] - 3, b[1] + 3)], WU - 1, WU + 2.6, 0))
        a, b = L((649, 204.6)), L((682, 205)); P.part("lever", body([(b[0] - 4, b[1] - 4), (a[0], a[1] - 7), (a[0] + 6, a[1]), (a[0], a[1] + 7), (b[0] - 4, b[1] + 4)], -WU - 2.4, -WU + 1, 0))
    # trigger group, grip, fore-grip
    P.part("frame", body(q_([(466, 446), (764, 446), (731, 465), (717, 480), (586, 480), (570, 500), (577, 528), (586, 535), (560, 547), (503, 520), (500, 484), (466, 470)] if k < 2 else [(466, 446), (764, 446), (717, 480), (586, 480), (560, 530), (503, 520), (500, 482), (466, 470)]), -WT, WT, 0))
    if k < 3:
        g_ = np.array([R(u) for u in (GUARD if k == 0 else GUARD[::2])]); t = np.gradient(g_, axis=0); u_ = np.stack([-t[:, 1], t[:, 0]], -1) / np.linalg.norm(t, axis=1)[:, None] * 1.3
        P.part("guard", body([tuple(v) for v in np.vstack([g_ + u_, (g_ - u_)[::-1]])], -6.2, 6.2, 0))
    if k < 2: P.part("trigger", body(q_([(592, 476), (595, 500), (608, 528), (603, 500), (612, 476)]), -3.4, 3.4, 0)); P.part("trigger", body(q_([(652, 476), (650, 505), (658, 530), (657, 503), (667, 476)]), -3.4, 3.4, 0))
    P.part("wood_grip", vertical([gsec(y, (16, 10, 6, 4)[k]) for y in ((645, 641, 632, 580, 540, 512, 500, 490, 482), (645, 636, 580, 512, 494, 482), (645, 570, 505, 482), (645, 490))[k]]))
    hl = [across([(-60, u := circ(*R((X, 474.4)), 10.4, 12)), (60, u)]) for X in (871, 1040)] if k == 0 else []; XX = ((813, 817, 829, 1084, 1096, 1099.6), (813, 827, 1086, 1099.6), (815, 1098), (815, 1098))[k]
    if k < 2: P.part("wood_fore", along([fsec(X, 442) for X in XX]), *hl); P.part("wood_fore", body(q_([(884, 446), (906, 428), (920, 423), (994, 423), (1012, 432), (1026, 437), (1098, 437), (1098, 447)]), WU - 1, WW - .2, 0)); P.part("wood_fore", box(L((714, 0))[0], L((544, 0))[0], -WW + .2, -WU + 1, Y(446), L((0, 260.6))[1]))
    else: P.part("wood_fore", box(Z(815), Z(1098), -WW + 1, WW - 1, Y(525), Y(440)))
    # gas tube, block, collar, barrel, flash hider
    P.part("gas", turn_z([(Z(1098), 13), (Z(1191), 13), (Z(1193), 11.4), (Z(1666), 11.6)] if k < 2 else [(Z(1098), 12), (Z(1666), 11)], (14, 9, 5, 4)[k], 0, GY))
    if k < 3: P.part("band", body(q_([(1628.6, 345), (1673.6, 345), (1673, 388), (1666, 396), (1664, 431), (1629, 431)]), -11, 11, 0)); P.part("band", turn_z([(Z(1628), 14.9), (Z(1674), 14.9)], n, 0, AX)) if k < 2 else None
    P.part("barrel", turn_z([(Z(1670), 11), (Z(1757), 11), (Z(1759), 10.4), (Z(1847), 10.4)], n, 0, AX)); P.part("hider", turn_z([(Z(1846), 8.4), (Z(1856), 7.7), (Z(1988), 15.4), (MUZ, 15.6)], n, 0, AX), *([turn_z([(Z(1880), 5.0), (MUZ + 1, 14.4)], 14, 0, AX)] if k == 0 else []))
    if k < 3: P.part("collar", turn_z([(Z(1716), 14.6), (Z(1758), 14.6)], n, 0, AX)); P.part("collar", body(q_([(1717, 368), (1757, 368), (1757, 392), (1750, 409), (1724, 409), (1717, 392)]), -14, 14, 0))
    o = np.array([0, HY, HZ])
    for s in (-1, 1):
        D = LDIR * [s, 1, 1]; q = o + [s * 13.4, 0, 0]; f = q + D * LEG
        P.part("leg", tube([tuple(q), tuple(f - D * 2)], 6.8 if k < 2 else 7.4, (9, 5, 4, 3)[k]))
        if k < 3: P.part("foot", body([(f[2] + a, f[1] + b) for a, b in ([(-26, 5), (0, .2), (26, 5), (29, 11), (14, 5.4), (6, 14), (-6, 14), (-14, 5.4), (-29, 11)] if k == 0 else [(-28, 2), (28, 2), (28, 8), (-28, 8)])], f[0] - 13, f[0] + 13, 0))
        if k == 0: P.part("bipod", tube([tuple(q + D * 2), tuple(q + D * 26)], 7.8, 9)); P.part("brace", tube([tuple(q + D * 86 - [0, 0, 7]), (0, (q + D * 86)[1] - 15, (q + D * 86)[2] - 7)], 2.8, 4))
    # sights
    x = OFF()
    if k < 2:
        z, t = Z(FS), line(Z(FS)); P.part("fsight", along([(z - 6, u := [(-7, AX + 8.4), (x + 12, t - 4.4), (x - 2.6, t - 4.8), (x - 2.6, t - 11), (-9, AX + 1.6)]), (z + 6, u)])); P.part("fsight", box(z - 5, z + 5, x - 1.1, x + 1.1, t - 6, t))
        z, t = Z(RS), line(Z(RS)); P.part("rsight", box(z - 1.2, z + 1.2, x - 5, x + 5, t - 9, t + 4.8), *([turn_z([(z - 3, 3.0), (z + 3, 3.0)], 10, x, t)] if k == 0 else [])); P.part("rsight", box(Z(598), Z(640), x - 4.6, 9, Y(331), Y(326))); P.part("rsight", body(q_([(489, 336), (496, 318), (538, 315), (600, 318), (600, 324), (578, 336)]), -12.4, 12.4, 0))
        if k == 0: P.part("rsight", turn_x([(-19.4, 3.8), (18.4, 3.8)], 10, Z(588), Y(320)))
    # butt
    f = lambda z, g=0.0: (z, oval(float(BT(z)) + g, float(BB(z)) - g, float(BW(z)) + g, (16, 10, 6, 4)[k], 2.7, .06)); XX = ((13, 60, 125, 140, 170, 230, 300, 322, 340, 366, 400), (13, 125, 170, 300, 338, 400), (13, 130, 330, 400), (13, 330, 400))[k]
    P.part("wood_butt", along([f(Z(X)) for X in XX])); P.part("cap", along([f(Z(X), .4 if X > 380 else -.6) for X in ((388, 402, 414, 430, 448, 466), (394, 414, 440, 466), (396, 436, 466), (396, 466))[k]]))
    P.part("bplate", body(q_([(16, 392), (4, 404), (13, 492), (12, 545), (7.4, 600), (24, 624), (33, 618), (18, 600), (19, 545), (19, 492), (14, 404)] if k < 2 else [(18, 392), (4, 404), (13, 510), (7.4, 600), (24, 624), (24, 500)]), -21.8, 21.8, 0))
    if k < 2: P.part("ring", body(q_([(40, 395), (46, 380), (62, 382), (84, 389), (92, 394)]), -11, 11, 0)); z, y = R((198, 571)); P.part("ring", turn_x([(-3, 7), (3, 7)], (12, 6)[k], z, y))
    if k == 0: P.part("plate", across([(18.6, u := capsule(Z(90), Z(180), Y(487), 13.8, 6)), (20.8, u)])); P.part("plate", turn_x([(18.6, 10), (20.9, 10)], 14, *R((135, 455)))); P.part("plate", body(q_([(131, 466), (138, 466), (137.4, 533), (131.6, 533)]), 18.4, 20.9, 0))
    P.part("w_mag", body([R(u) for u in ((MR(320), 320), (749, 4), (772, 3), (787, 6), (914, 47.6), (MF(320), 320))] if k < 2 else [R(u) for u in ((MR(320), 320), (749, 4), (914, 47.6), (MF(320), 320))], -12, 12, .8 if k == 0 else 0))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Blue-black steel, on the left side bluer, brown where it is rubbed; magazine browned; brass-coloured feet; dark red-brown wood."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    import woods as WD
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    PX, PY, r = 597 + (z - 46) / S, 360 - (y - AX) / S, np.hypot(x, y - AX)
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / (TAG + ".glb"))); fpv = "mag" in names
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark, mag = is_("wood_butt", "wood_grip", "wood_fore"), is_("round"), is_("inner"), is_("mag", "w_mag")
    metal = ~(wood | rnd | dark)
    d = np.full(len(p), 1.0); d[~wood] = SF.edges(str(_HERE), mk(lambda q: not q.startswith("wood") and q != "inner"), p[~wood], deg=22, reach=0.0014); d[wood] = SF.edges(str(_HERE), mk(lambda q: q.startswith("wood")), p[wood], deg=26, reach=0.0014)
    for q, v in ((mag, .62), (is_("slide", "handle"), .55), (rnd, .8), (is_("rsight"), .55), (is_("bolt"), .5)): AO = np.where(q, np.maximum(AO, v), AO)
    AO = np.where(is_("upper") & (np.abs(x) < 12.9) & (z > Z(720)) & (z < Z(896)) & (y > AX + 6), np.maximum(AO, .60), AO)              # the magazine's well
    base = np.array((44, 45.5, 49), float); c = np.zeros(p.shape) + base
    for q, k in dict(upper=1.0, lid=.98, cap=1.08, rail=1.08, frame=1.04, jacket=.95, barrel=1.12, band=1.08, collar=1.08, gas=1.0, hider=1.02, bipod=1.08, leg=.98, brace=1.0, rsight=.95, fsight=1.05, bplate=1.08, guard=1.02, ring=1.15, lever=1.12, catch=1.05, plate=1.05).items(): c[is_(q)] = base * k
    for q, v in {"pin": (78, 77, 74), "trigger": (70, 69, 67), "trigger1": (66, 65, 64), "slide": (54, 54, 55), "handle": (64, 63, 61), "mag": (51, 48, 46), "w_mag": (51, 48, 46), "bolt": (118, 113, 104), "foot": (112, 92, 60)}.items(): c[is_(q)] = v
    c[is_("upper") & (x < -WU + .5) & (n[:, 0] < -.5)] *= np.array([.93, .99, 1.10])                                                 # the left side: bluer
    rd = is_("barrel", "gas", "leg", "band", "collar", "jacket", "hider"); d = np.where(rd & (np.abs(n[:, 2]) < .25), np.maximum(d, .0011), d); d = np.where(is_("leg", "bipod", "brace"), .004, d)      # tubes of few sides: no wear along them
    near = is_("rsight", "cap") | (is_("upper", "catch") & (n[:, 1] > .3) & (z < Z(730)))
    for k, nicks, wear in ((near, .25, .55), (metal & ~near & ~mag, .5, .75), (mag, .5, .85)):
        if k.any(): blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.15, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .42, AO)
    # blueing worn thin in patches, brown between them; most on the magazine
    k = is_("upper", "lid", "cap", "rail", "frame", "jacket", "band", "gas", "slide", "handle", "mag", "w_mag", "bplate", "hider", "collar", "barrel", "bipod", "leg") & (AO > .4)
    q = p[k] @ np.array([[.36, .48, -.80], [-.80, .60, 0], [.48, .64, .60]]).T
    f = noise(q, 60, 31) * .45 + noise(q * 1.07 + .013, 140, 32) * .33 + noise(q * .93 + .031, 420, 33) * .22
    amount = .22 + .26 * mag[k] + .12 * is_("gas", "band", "barrel")[k] + .10 * (is_("cap")[k])
    c[k] = mix(c[k], np.array([104.0, 92.0, 79.0]) * (.40 + .60 * AO[k])[:, None], np.clip(ss(.47, .72, f) * amount, 0, .6)); show.rubbed(k, np.clip(ss(.47, .72, f) * amount, 0, .6), AO, .36)
    show.dull(k, 1 - ss(.52, .30, f) * .16)
    c[k] *= (1 - ss(.52, .30, f) * .16)[:, None]
    k = is_("slide"); c[k] = mix(c[k], np.array([120.0, 119, 116]) * np.ones((int(k.sum()), 1)), ss(.40, .74, noise(p[k] * (1, 1, .05), 900, 41)) * .30); show.rubbed(k, .4, AO)       # polished by its way
    k = is_("bolt"); c[k] *= (.84 + .24 * noise(p[k] * (1, 1, .1), 900, 36))[:, None]
    if fpv:                                                                   # engraved arc on the lid, slots of the gas tube, sight of the hider's holes
        for a_ in (1565, 1580): show.hole(c, is_("gas") & (np.abs(PX - a_) < 1.3) & (np.abs(n[:, 0]) > .3) & (PY > 402) & (PY < 424), (13, 13, 14))
        s = z - Z(1056); t = y - Y(338); q = np.hypot(s, t); c[is_("lid") & (x < -WL + .4) & (np.abs(q - 15.6) < .32) & (s < 0) & (np.abs(t) < 7)] = (120, 118, 112); show.deeper(is_("lid") & (x < -WL + .4) & (np.abs(q - 15.6) < .32) & (s < 0) & (np.abs(t) < 7), .15)
        k = is_("fsight") & (np.abs(x - OFF()) < 1.2) & (y > line(Z(FS)) - 4.4); show.hole(c, k, (15, 15, 17))
        k = is_("rsight") & (np.abs(z - Z(RS)) < 1.8) & (n[:, 2] < -.5) & (x < -15); c[k] = np.minimum(c[k], 34); show.dull(k, .4)
    # holes of the flash hider: seven rings, painted
    k = is_("hider") & (PX > 1862) & ((x * n[:, 0] + (y - AX) * n[:, 1]) > 0); ang, rr = np.arctan2(x, y - AX), np.interp(PX, (1856, 1988), (7.7, 15.4))
    for i in range(12):
        X_, off = 1873 + 9.7 * i, (i % 2) * .5
        s = ((ang / (2 * math.pi) * 9 + off + .5) % 1 - .5) * 2 * math.pi / 9 * rr; h = np.hypot(s, (PX - X_) * S); show.hole(c, k & (h < 1.25), (8, 8, 9)); e = k & (h >= 1.25) & (h < 1.6); c[e] = c[e] * .5 + np.array([130.0, 128, 122]) * .5
    q = is_("hider") & ((x * n[:, 0] + (y - AX) * n[:, 1]) < 0); c[q] *= .45; show.dull(q, .4)
    # brass feet: worn bright on the sole, dark in the corners
    k = is_("foot"); f = .62 + .5 * noise(p[k], 90, 43); c[k] = c[k] * f[:, None]; show.tell(k, np.array([1.0, .82, .50]) * (.34 * f * AO[k] ** .8)[:, None], .44)
    def mark(s, U_, V, ratio, where, k_=.8, col=(150, 146, 136), font=None):
        i = where & (U_ > 0) & (U_ < 1) & (V > 0) & (V < 1)
        if i.any(): t = SF.stamp(s, U_[i], V[i], ratio, font) * k_ * np.clip(.4 + .8 * noise(p[i], 300, 60), 0, 1); c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t); show.deeper(i, .12 * t)
    rt = is_("upper") & (n[:, 0] > .8); mark("Mle 1924  M 29", (PX - 533) / 84, (PY - 348) / 14, 6.0, rt); mark("S  90048", (PX - 533) / 62, (PY - 370) / 14, 4.4, rt)
    if rnd.any():
        k = rnd; zb = MAGP[0][0] + 3.0; b = np.where((z[k] > zb + 53.4)[:, None], np.array([156.0, 112.0, 80.0]), np.array([160.0, 128.0, 68.0])); c[k] = b * (.8 + .3 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 56 * AO[k])[:, None]; show.brass(k, b, p, AO, noise)
    st = p[metal & ~mag][::9]
    for w_, up, sc, ax in ((is_("wood_butt"), 0, 17, (0, .24, .97)), (is_("wood_grip"), 1, 23, (0, .1, .97)), (is_("wood_fore"), 0, 29, (0, .02, 1.0))):
        if w_.any():
            P, Q, a, e = p[w_], n[w_], AO[w_], d[w_]; P2, Q2 = (P[:, [0, 2, 1]], Q[:, [0, 2, 1]]) if up else (P, Q)
            B_ = P2 + np.stack([noise(P2, 22, 60 + i) - .5 for i in range(3)], -1) * (.014, .014, .05)
            W = SF.walnut(B_, Q2, a, e, noise, ax, (.02, .10), sc, .75); W = WD.streaks(W, B_, noise, 73, .34)
            hands = np.zeros(len(P)) + (.25 if sc == 17 else .55)
            W = WD.worn(W, "fm2429", not fpv, GAIN[not fpv], P, Q, a, e, noise, 40, steel=st, hands=hands, used=.85, keep=show.kept)
            soot = ss(.0065, .0008, SF.close_to(P, st, .008, .0015)) * ss(.3, .62, noise(P, 95, 77)) * .42
            c[w_] = np.clip(W * (1 - soot)[:, None], 0, 235); show.wood(w_, AO); show.dull(w_, 1 - soot)
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)
