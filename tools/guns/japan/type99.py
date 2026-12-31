"""type99.py : Japanese Type 99 light machine gun, made new from photos 2026-12-28 at real size (1,181 mm with its flash hider). New to the game (item 427).
Three photos of one gun (type99_lmg, Kokura, November 1944): D3(X, Y) = dewat_3 (receiver from the right, level, .276 mm a pixel), D4 = dewat_4 (from the left), A1 = dewat_1 (the whole gun from the right). dewat_1 is taken at a slant:
its muzzle end is 12 % larger than its butt; corrected with the Australian War Memorial's level pictures (awm_1 / _2). Fins and legs: numbers of the shop's page. dewat_5 (front), dewat_6 / _7 (butt, its foot folded). db_* is a Type 96: not measured.
Widths follow our ZB vz. 26, whose layout it has: no photo from above. Millimetres, x right, y up, z to the muzzle; trigger where the ZB's is, because its clips are used (type99_clips.py).
Sights left of the bore, past the magazine. Cocking handle at the left, drawn forward. Legs down as on the game's guns and shorter than life (262 mm of 355), so that the feet end at the game's height; the foot under the butt is folded."""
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
from solids import box, curve, oval, side

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
TAG = "t99"
ROOT = "w_type99"
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.0, "drum": 1.4, "fsight": 1.2, "upper": 1.1, "well": .95, "cover": 1.1, "rail": .9, "frame": .8, "bblock": 1.0, "front": .9, "barrel": .4, "fins": .3, "collar": .8, "harm": .9, "band": .7, "gas": .5, "bipod": .5, "leg": .3, "foot": .35,
         "wood_butt": .5, "wood_grip": .7, "wood_handle": .9, "bplate": .4, "socket": .6, "mono": .4, "cap": 1.1, "handle": 1.1, "slide": 1.0, "nut": 1.0, "lever": 1.1, "mag": .85, "round": .9, "trigger": .8, "pin": .8, "hider": .6, "ring": .6}
GAIN = (1.0, 1.35)
CREASE = {"wood_butt": 32, "wood_grip": 34, "wood_handle": 60, "fins": 150, "gas": 70, "mag": 50}

AX, ZR, LEN = 52.0, -11.4, 1181.0
S3, S4 = .276, .2722
B0 = ZR - 293.0                                                           # butt
MUZ = B0 + LEN
D3 = lambda q: (ZR + (q[0] - 327) * S3, AX + (402 - q[1]) * S3)
D4 = lambda q: (ZR + (1478 - q[0]) * S4, AX + (400 - q[1]) * S3)
bore1 = lambda X: 476 - (1742 - X) * .0594


def A1(q):
    d = q[1] - bore1(q[0])
    s = (q[0] + d * .0594 - 52) / 1691
    low = 8 + 4 * (446 - q[0]) / 394 if q[0] < 447 else 0.0                # the butt hangs lower than this slanting photo shows it (dewat_3, awm_1)
    return B0 + LEN * 1.12 * s / (1 + .12 * s), AX - d * .738 / (1 + .12 * s) - low


O.setup(D3, lambda X: D3((X, 0))[0], lambda y, x=0: D3((0, y))[1])
Z = lambda X: D3((X, 0))[0]
Y = lambda y: D3((0, y))[1]
ZA = lambda X: A1((X, bore1(X)))[0]                                       # (the height does not matter)
poly = lambda T, q, n=3: round_poly([T(u) for u in q], [u[2] if len(u) > 2 else 0 for u in q], n)

H = 31.5                                                                 # line of sight above the bore; 27.5 on the photo (sight at its lowest), but there the barrel nut (28.4) hides the blade
line = lambda z: AX + H
OFF = lambda z=0: -24.0
WU, WM, WB, WF, WG = 15.6, 17.6, 20.4, 18.0, 13.2                          # half widths: receiver, magazine housing, block of the barrel's catch, front body, grip
TRAVEL = 92.0
PIN = D3((509, 602))
TRIG = [(495, 618), (522, 618), (521, 650), (523, 676), (532, 704), (552, 735), (541, 738), (522, 717), (507, 690), (499, 658)]
HOLE = [(449, 648), (455, 631, 8), (472, 624, 8), (606, 624, 8), (630, 636, 14), (641, 660, 12), (641, 704, 12), (629, 729, 12), (608, 737.5, 8), (482, 737.5, 8), (456, 727, 12), (449, 706, 8)]
GUARD = [(447, 640), (447, 712), (456, 733), (482, 742), (612, 742), (635, 731), (644, 706), (644, 660)]
KNOBX = -32.5
KNOB = np.array([KNOBX, AX + (400 - 492) * S3, D4((616, 0))[0]])            # middle of the cocking handle's upright bar, forward


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["handle"], "gunlock01": ["slide"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (_to_fpv, {ROOT: None, "mag2": ["w_mag"]})}


def pin_(P, q, r, w, s, T=None, h=1.4, slot=False):
    """Pin or screw head on side s, standing h above the half width w."""
    z, y = (T or D3)(q)
    P.part("pin", turn_x(sorted([(s * (w - 2), r), (s * (w + h - .5), r), (s * (w + h), r - .5)]), 12, z, y), *([box(z - r - 1, z + r + 1, *side(s, w + h - .6, w + h + 2), y - r * .16, y + r * .16)] if slot else []))


# --------------------------------------------------------------------------- receiver

def receiver(P):
    well = box(ZA(608) - 1.2, ZA(727) + 1.2, -12.6, 12.6, AX - 8, 200)
    P.part("upper", body(pts([(327, 592), (327, 361, 1), (362, 361, 1), (362, 340, 2), (650, 338, 1), (654, 357, 1), (700, 357, 1), (712, 338, 2), (762, 334), (762, 592)]), -WU, WU, .9, 2), well)
    P.part("rail", body(pts([(327, 547, 1), (1012, 545), (1012, 589), (327, 590, 1)]), -WU - 2.6, WU + 2.6, .8, 2))
    P.part("pin", body(pts([(362, 562, 1), (400, 562, 1), (400, 586, 1), (362, 586, 1)]), WU + 1, WU + 4.0, .5))
    pin_(P, (475, 369), 4.0, WU, 1, h=.3)
    # housing of the magazine; its front lip; block of the barrel's catch; body in front with the seat of the barrel
    P.part("well", body(pts([(752, 592), (752, 334, 1), (764, 312, 2), (1104, 309, 2), (1112, 336, 3), (1112, 372), (1012, 592)]), -WM, WM, .9, 2), well)
    P.part("inner", box(ZA(608) - 1, ZA(727) + 1, -13.0, 13.0, AX - 7, AX - 4))
    P.part("bblock", body(pts([(1012, 405, 2), (1116, 405, 2), (1118, 450), (1118, 600, 1), (1004, 599, 1), (1004, 590), (1012, 588)]), -WB, WB, 1.0, 2))
    pin_(P, (1105, 588), 1.9, WB, 1, h=.2)
    P.part("front", along([(Z(X), [(-w, Y(b_)), (w, Y(b_)), (w, Y(452)), (w - .6, Y(446)), (15.0, Y(416)), (15.0, Y(402)), (-15.0, Y(402)), (-15.0, Y(416)), (-w + .6, Y(446)), (-w, Y(452))]) for X, w, b_ in ((1113, WF, 599), (1393, WF, 589), (1397, WF, 588.6), (1400, WF - .8, 586))]))
    P.part("front", turn_z([(Z(1104), 15.4), (Z(1106), 16.2), (Z(1386), 16.2), (Z(1388), 15.6)], 40, 0, AX))
    P.part("front", body(pts([(1108, 330), (1108, 420), (1180, 420), (1180, 362), (1150, 352, 8), (1120, 340, 4)]), -11.0, 11.0, 2.4, 3))
    P.part("front", body(pts([(1176, 420), (1186, 366, 6), (1200, 318, 8), (1214, 302, 6), (1252, 302, 6), (1266, 318, 8), (1284, 362, 6), (1296, 420)]), -WF + 1.4, WF - 1.4, 1.2, 2))
    # bolt of the barrel through the hump: head with its flat at the right, large nut at the left
    z, y = D3((1232, 336)); P.part("nut", turn_x([(14, 6.4), (18.4, 6.4), (19.2, 5.6)], 22, z, y), box(z - 8, z + 8, 18.2, 22, y + 1.6, y + 9)); z, y = D4((543, 340))
    P.part("nut", turn_x([(-18.4, 11.2), (-17.8, 11.8), (-15, 11.8)], 32, z, y)); hx = lambda r: [(z + r * math.cos(math.radians(60 * i + 8)), y + r * math.sin(math.radians(60 * i + 8))) for i in range(6)]
    P.part("nut", across([(-25.6, hx(10.0)), (-24.8, hx(11.2)), (-18.2, hx(11.2))]), turn_x([(-27, 6.2), (-22, 6.2)], 24, z, y)); P.part("pin", turn_x([(-26.4, 3.8), (-25.6, 4.8), (-20, 4.8)], 20, z, y))
    # rear: block with its round hinge plates, spring housing with the hook of the bolt's catch
    P.part("cap", body(pts([(316, 363, 1), (328, 363), (328, 590), (314, 590, 1), (312, 546, 2), (304, 512, 4), (262, 510, 8), (238, 494, 8), (228, 460, 10), (232, 408, 10), (258, 394, 8), (316, 393, 2)]), -WU + .6, WU - .6, .9, 2))
    for s in (-1, 1):
        z, y = D3((285, 452)); P.part("rail" if s > 0 else "cap", body(round_poly([(z + 12.4 * math.cos(t), y + 12.4 * math.sin(t)) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, 13)] + [(Z(388), y - 12.4 - (3.4 if s > 0 else 0)), (Z(388), y + 12.4)], 0), *side(s, WU - 2, WU + 2.4), .7, 2)); pin_(P, (285, 452), 5.4, WU + 2.4, s, h=.4)
    y = Y(453); P.part("cap", turn_z([(Z(139), 13.6), (Z(141.4), 14.8), (Z(148), 15.2), (Z(240), 15.2)], 40, 0, y)); P.part("cap", body(pts([(140, 480), (152, 508), (157, 562, 2), (168, 567, 2), (198, 563, 2), (198, 516, 2), (188, 513, 1), (184, 530), (182, 548), (172, 548), (170, 505), (200, 480)]), -6.4, 6.4, .8, 2))
    P.part("lever", body(poly(D4, [(1506, 442, 5), (1632, 440, 5), (1632, 478, 5), (1506, 478, 5)]), -WU - 4.4, -WU - 1.6, .5)); [pin_(P, q, 5.4, WU + 4.4, -1, D4, .6) for q in ((1523, 459), (1618, 459))]
    # ---- right side: cover of the port with its wire catch, hinge with spring and rod; the magazine's lid stands open beside the magazine
    P.part("cover", body(pts([(763, 464, 1), (763, 402, 3), (778, 386, 3), (790, 364, 2), (1011, 363, 1), (1011, 404, 2), (1000, 406, 3), (1000, 464, 1)]), WU, WM + 1.4, .5)); P.part("cover", body(pts([(984, 464, 2), (988, 408, 3), (1012, 404, 1), (1012, 466, 1)]), WM, WB + .3, .8, 2))
    P.part("pin", tube([(WM + 1.4, Y(396), Z(832)), (WM + 3.0, Y(398), Z(832)), (WM + 3.0, Y(405.6), Z(838)), (WM + 3.0, Y(407), Z(850)), (WM + 3.0, Y(407), Z(958)), (WM + 1.6, Y(407), Z(968))], 1.0, 6)); pin_(P, (946, 396), 1.7, WM + 1.4, 1, h=.6)
    hx_, hy = WM - .6, Y(321)
    for a, b, r in ((766, 787, 4.8), (789, 832, 3.9), (834, 868, 4.3), (912, 942, 2.6), (944, 980, 4.3), (982, 1012, 3.9), (1014, 1036, 4.8)): P.part("cover", turn_z([(Z(a), r - .4), (Z(a) + .4, r), (Z(b) - .4, r), (Z(b), r - .4)], 12, hx_, hy))
    P.part("cover", tube([(hx_ + 3.0 * math.cos(t), hy + 3.0 * math.sin(t), Z(870) + (Z(910) - Z(870)) * t / (2 * math.pi * 7)) for t in np.linspace(0, 2 * math.pi * 7, 43)], .55, 3))
    P.part("pin", turn_z([(Z(605), 2.0), (Z(606), 2.5), (Z(622), 2.5), (Z(623), 1.6), (Z(768), 1.6)], 14, hx_, hy))
    P.part("cover", body(poly(A1, [(591, 325, 1), (731, 341, 1), (728, 386, 1), (712, 384, 1), (708, 377, 1), (622, 366, 1), (618, 374, 1), (590, 371, 1)]), 13.6, 15.2, .4)); P.part("cover", body(poly(A1, [(633, 320, 2), (658, 323, 2), (657, 334, 1), (632, 331, 1)]), 12.4, 17.0, .5))
    for q in ((638, 349), (645, 356), (651, 350)): pin_(P, q, 1.3, 15.2, 1, A1, .5)
    # catch of the magazine: upright loop behind it
    lp = poly(D4, [(1046, 312, 2), (1046, 292, 3), (1058, 262, 6), (1066, 190, 8), (1072, 140, 4), (1078, 124, 2), (1086, 130, 3), (1082, 180, 8), (1076, 262, 6), (1080, 294, 4), (1074, 316, 2)])
    P.part("lever", body(lp, -9.0, 9.0, .8, 2), across([(-5.4, q := poly(D4, [(1030, 262), (1030, 158), (1100, 158), (1100, 262)])), (5.4, q)])); z, y = D4((1060, 304)); P.part("pin", turn_x([(-WM - .8, 3.2), (WM - 2, 3.2)], 18, z, y))


def left_side(P):
    """Slide and rails of the cocking handle, the long lid above them, sight drum."""
    P.part("rail", body(poly(D4, [(784, 498, 1), (1476, 502, 1), (1476, 546, 1), (784, 546, 1)]), -WU - 6.2, -WU + 1, .7, 2), box(D4((1412, 0))[0], D4((778, 0))[0], -40, -WU - 2.4, AX + (400 - 536) * S3, AX + (400 - 512) * S3))
    P.part("slide", body(poly(D4, [(642, 490, 1), (726, 488, 1), (735, 494, 2), (866, 494, 2), (874, 489, 2), (1150, 492, 1), (1150, 545, 1), (874, 546, 2), (866, 540, 2), (735, 540, 2), (726, 543, 1), (642, 540, 1)]), -WB - 4.6, -WB + .6, .8, 2), box(D4((858, 0))[0], D4((800, 0))[0], -40, -WB - 3.4, AX + (400 - 526) * S3, AX + (400 - 506) * S3))
    P.part("handle", turn_y_(KNOBX, KNOB[2], AX + (400 - 587) * S3, AX + (400 - 397) * S3, 6.5)); P.part("handle", body(poly(D4, [(604, 492, 2), (690, 488, 2), (690, 542, 2), (604, 540, 2)]), -WB - 8.6, -WB - .6, 1.0, 2))
    P.part("cover", body(poly(D4, [(794, 372, 2), (832, 376, 1), (1250, 368, 4), (1262, 376, 3), (1262, 420, 3), (832, 426, 2), (794, 418, 2)]), -WU - 8.0, -WU + 1, 1.6, 3)); P.part("cover", body(poly(D4, [(788, 376, 1), (806, 356, 2), (806, 424, 1), (794, 424, 1)]), -WU - 6, -WU + 1, .5)); pin_(P, (1082, 438), 3.4, WU + 2, -1, D4, 2.0)
    P.part("upper", body(poly(D4, [(1266, 356, 3), (1476, 356, 1), (1476, 492, 1), (1284, 490, 4), (1266, 470, 4)]), -WU - 3.4, -WU + 1, .7, 2))
    P.part("bblock", body(poly(D4, [(1430, 446, 2), (1502, 446, 2), (1502, 478, 2), (1430, 478, 2)]), -WU - 5.0, -WU + 1, .6))
    c = D4((1354, 404)); kn = lambda r: [(r * math.cos(2 * math.pi * j / 44) + c[0], r * math.sin(2 * math.pi * j / 44) + c[1]) for j in range(44)]
    P.part("drum", across([(-32.4, kn(21.8)), (-31.6, kn(22.7)), (-22.4, kn(22.7)), (-21.6, kn(21.8))]), turn_x([(-34, 20.4), (-25.0, 19.2)], 36, *c)); P.part("drum", turn_x([(-23, 17), (-17, 17)], 30, *c))
    P.part("pin", across([(-29.6, [(c[0] + 4.9 * math.cos(math.radians(60 * i)), c[1] + 4.9 * math.sin(math.radians(60 * i))) for i in range(6)]), (-25.2, [(c[0] + 5.6 * math.cos(math.radians(60 * i)), c[1] + 5.6 * math.sin(math.radians(60 * i))) for i in range(6)])])); P.part("pin", turn_x([(-31.6, 2.6), (-31.0, 3.2), (-29, 3.2)], 18, *c)); P.part("pin", turn_x([(-26.0, 9.0), (-25.4, 9.6), (-24, 9.6)], 26, *c))
    P.part("pin", tube([(-27.4, c[1] + 1, c[0] - 8), (-27.8, c[1] + 4, c[0] - 11.4), (-28.6, c[1] + 11.4, c[0] - 13.6)], .8, 6))


def turn_y_(x, z, y0, y1, r):
    return vertical([(y0, circ(x, z, r - .7, 26)), (y0 + .7, circ(x, z, r, 26)), (y1 - .7, circ(x, z, r, 26)), (y1, circ(x, z, r - .7, 26))])


GF = curve([(588, Z(447)), (640, Z(447)), (700, Z(447)), (722, Z(449)), (738, Z(468)), (749, Z(489)), (762, Z(487)), (778, Z(472)), (796, Z(456)), (830, Z(442)), (870, Z(435)), (930, Z(427)), (1000, Z(419)), (1026, Z(415)), (1040, Z(405))])      # 2.5 mm slimmer than life for the game's hand
GR = curve([(588, Z(352)), (620, Z(350)), (650, Z(343)), (668, Z(320)), (684, Z(306)), (700, Z(304)), (730, Z(310)), (770, Z(310)), (800, Z(303)), (850, Z(284)), (920, Z(262)), (1000, Z(246)), (1020, Z(245)), (1034, Z(254)), (1040, Z(268))])


def gsec(y, n=28):
    """Section (x, z) of the grip at the photo's row y."""
    f, r = GF(y), GR(y); c, h = (f + r) / 2, (f - r) / 2; w = float(np.interp(y, (588, 660, 700, 780, 900, 1020, 1034, 1040), (11.0, 11.6, 13.0, WG - .4, WG, WG + .4, WG - 1.0, WG - 3.4)))
    s = lambda v: math.copysign(abs(v) ** (2 / 2.6), v)
    return (Y(y), [(w * s(math.cos(t)), c + h * s(math.sin(t))) for t in (2 * math.pi * (j + .5) / n for j in range(n))])


def frame(P):
    hole = across([(-40, q := pts(HOLE)), (40, q)])
    P.part("frame", body(pts([(440, 584), (720, 584), (720, 727, 2), (668, 728, 3), (640, 740, 6), (612, 745.5, 6), (478, 745.5, 6), (446, 738), (440, 700)]), -6.6, 6.6, .9, 2), hole)
    P.part("frame", body(pts([(438, 586), (720, 586), (720, 727, 2), (672, 727, 2), (650, 700, 8), (648, 650, 10), (630, 628, 10), (604, 619, 6), (470, 619, 4), (446, 632, 2), (438, 632)]), -11.4, 11.4, .8, 2), hole)
    for q, r, s, sl in (((628, 613), 6.0, 1, False), ((562, 600), 2.2, 1, True), ((673, 707), 2.6, 1, True)): pin_(P, q, r, 11.4, s, h=.35, slot=sl)
    for q, r, sl in (((1236, 606), 3.2, False), ((1122, 714), 2.8, False)): pin_(P, q, r, 11.4, -1, D4, .5, sl)
    z, y = D4((1420, 575)); P.part("pin", turn_x([(-WU - 4.6, 4.4), (-WU - 4.0, 4.9), (-WU, 4.9)], 6, z, y)); P.part("pin", turn_x([(-WU - 5.6, 2.2), (-WU - 4, 2.4)], 14, z, y))
    # safety: a lever at the left, before the guard
    P.part("lever", body(poly(D4, [(1094, 620, 3), (1174, 624, 2), (1186, 630, 3), (1184, 646, 3), (1170, 644, 2), (1098, 640, 3)]), -15.4, -11, .7, 2)); P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.4, 3.4, .5, 2))
    P.part("wood_grip", vertical([gsec(y) for y in (1040, 1037, 1033, 1026, 1012, 980, 930, 890, 850, 820, 800, 785, 772, 762, 754, 747, 740, 732, 722, 710, 698, 686, 676, 664, 650, 620, 588)]))


# --------------------------------------------------------------------------- barrel, gas tube, legs, sights

FIN0, FIN1, FIN2, FIN3, PITCH = Z(1512), ZA(1301), ZA(1351), ZA(1512), 6.35
fr = lambda z: float(np.interp(z, (FIN0, FIN1, FIN3), (17.6, 13.4, 12.3)))
GY = AX - 31.2                                                            # the gas tube's axis


def front(P):
    cr = lambda z: fr(z) - 3.7
    P.part("collar", turn_z([(Z(1388), 15.8), (Z(1389.4), 16.6), (Z(1502), 16.6), (Z(1504), 16.0)], 44, 0, AX), *[vertical([(12.6, q := capsule_xz(Z(X), -a, a)), (30, q)]) + " | rot(%d,0,0)" % t + at(0, AX, 0) for t in (90, 270) for X, a in ((1447, 9.4), (1466, 9.4), (1486, 9.4))])
    P.part("barrel", turn_z([(Z(1500), 14.4), (FIN0 - 3, cr(FIN0)), (FIN3 + 1, cr(FIN3))], 28, 0, AX))
    for a, b in ((FIN0, FIN1), (FIN2, FIN3)):
        f, z, k = [], a + 3, 0
        while z < b - 1.5:
            r, c = fr(z), cr(z) - .5
            f += [(z - 1.9, c), (z - .7, r), (z + .7, r)]; z += PITCH; k += 1
            if k % 16 == 0 and z < b - 12: P.part("fins", turn_z(f + [(z - 2.4, c)], 12, 0, AX)); f = []
        P.part("fins", turn_z(f + [(z - 4.4, cr(z) - .5)], 12, 0, AX))
    a, b, c = ZA(1513), ZA(1560), ZA(1569)
    P.part("hider", turn_z([(a, 11.6), (a + .7, 12.6), (b - .8, 12.6), (b, 11.8), (b + .6, 7.8), (c, 7.4), (c + 6, 8.4), (MUZ - 40, 16.4), (MUZ - .8, 23.2), (MUZ, 22.8)], 44, 0, AX), turn_z([(c + 2, 4.4), (c + 10, 6.6), (MUZ - 38, 15.0), (MUZ + .1, 22.0)], 36, 0, AX), box(a + 4, b - 4, -20, -11.6, AX - 5, AX + 5), box(a + 4, b - 4, 11.6, 20, AX - 5, AX + 5))
    P.part("inner", turn_z([(c + 2.2, 4.8), (c + 3.2, 4.8)], 16, 0, AX))
    # carrying handle: clamp on the collar, bent strut, turned wooden grip with its rings
    P.part("harm", body(pts([(1386, 356), (1386, 330, 1), (1396, 324, 2), (1486, 322, 2), (1498, 336, 2), (1498, 356)]), -11.4, 11.4, 1.4, 2))
    P.part("harm", body(soft([(1392, 336), (1490, 336), (1486, 326), (1452, 323), (1400, 317), (1366, 305), (1342, 289), (1324, 267), (1312, 241), (1306, 214), (1306, 186), (1310, 150), (1320, 112), (1316, 92), (1300, 86), (1280, 96), (1274, 120), (1274, 160), (1272, 206), (1280, 246), (1298, 282), (1326, 310), (1358, 328)], .6, 2, 2), -5.2, 5.2, 1.0, 2))
    a, b = np.array(D3((1318, 117))), np.array(D3((1712, 157))); d = (b - a) / np.linalg.norm(b - a); t = math.degrees(math.atan2(d[1], d[0])); n = np.linalg.norm(b - a); px = lambda X: (X - 1318) * S3
    pr = [(0, 13.0), (.8, 13.6), (3.0, 13.6), (3.4, 12.6), (px(1390), 11.8), (px(1398), 12.0)]
    for i in range(8): X = 1412 + 23.6 * i; r = 12.0 + 5.0 * math.sin(math.pi * (i + .9) / 9); pr += [(px(X - 9), r - 1.4), (px(X - 5), r + .3), (px(X + 5), r + .3), (px(X + 9), r - 1.4)]
    pr += [(px(1604), 11.4), (px(1618), 12.4), (px(1650), 15.4), (px(1676), 19.6), (px(1690), 21.6), (px(1700), 21.6), (px(1706), 19.6), (px(1708), 16.0)]
    put_ = " | rot(0,%.3f,0)" % -t + at(0, a[1], a[0])
    P.part("wood_handle", turn_z(pr, 18, 0, 0) + put_); P.part("ring", turn_z([(-3.4, 11.4), (-2.8, 12.2), (.4, 12.2)], 26, 0, 0) + put_); P.part("ring", turn_z([(px(1700), 12.4), (px(1732), 12.4), (px(1735), 11.4)], 28, 0, 0) + put_)
    # gas tube with sling loop and holes, bracket with sight and legs, regulator
    P.part("gas", turn_z([(Z(1392), 11.4), (Z(1396), 11.4), (ZA(1044), 11.2), (ZA(1045), 10.4), (ZA(1046), 9.6), (ZA(1240), 9.6)], 26, 0, GY))
    z0, z1 = ZA(964), ZA(1002); P.part("ring", body(poly(A1, [(972, 460, 1), (992, 462, 1), (992, 476, 1), (972, 474, 1)]), 9.4, 13.4, .6)); P.part("ring", tube([(13.8, b_, a_) for a_, b_ in round_poly([(z0 + 12, GY + 5.6), (z1 - 1, GY + 5.6), (z1 - 5, GY - 14.4), (z0 + 5, GY - 14.4), (z0 + 2, GY + 5.6), (z0 + 8, GY + 5.6)], [0, 4.4, 4.4, 4.4, 4.4, 0], 4)], 1.7, 6))
    a, b, c, e = ZA(1300), ZA(1351), ZA(1228), ZA(1336)
    P.part("band", turn_z([(a, 14.6), (a + .8, 15.4), (b - .8, 15.4), (b, 14.6)], 40, 0, AX)); P.part("band", body([(a + 1, AX - 6), (b - 6, AX - 6), (b - 6, GY + 4), (a + 1, GY + 4)], -7.0, 7.0, 1.2, 2))
    P.part("band", turn_z([(ZA(1262), 11.4), (ZA(1263), 12.6), (e, 12.6), (e + .8, 11.8)], 36, 0, GY)); P.part("band", body(poly(A1, [(1226, 474, 4), (1262, 466, 3), (1262, 500, 2), (1256, 516, 3), (1254, 537, 1), (1230, 538, 1), (1232, 522, 3), (1244, 520, 2), (1242, 508, 3), (1228, 506, 2)]), -8.4, 8.4, .4))
    g0, g1, g2 = ZA(1337), ZA(1369), ZA(1398)
    P.part("bipod", turn_z([(g0, 13.4), (g0 + .6, 14.4), (g1 - .8, 14.4), (g1, 13.6)], 40, 0, GY), *[vertical([(11.4, circ(0, (g0 + g1) / 2, 2.2, 10)), (20, circ(0, (g0 + g1) / 2, 2.2, 10))]) + " | rot(%d,0,0)" % q + at(0, GY, 0) for q in range(0, 360, 60)])
    P.part("gas", turn_z([(g1 - 1, 7.6), (g2 - .8, 7.6), (g2, 6.8)], 24, 0, GY), turn_z([(g1 + 4, 3.8), (g2 + 1, 3.8)], 16, 0, GY)); P.part("inner", turn_z([(g1 + 5, 4.2), (g1 + 6, 4.2)], 12, 0, GY))
    o = np.array([0, HY, HZ])
    for s in (-1, 1):
        P.part("bipod", turn_x(sorted([(s * 11.4, 18.4), (s * 14.0, 18.4), (s * 14.6, 17.8)]), 34, HZ - 5, HY), box(HZ - 40, HZ + 40, *side(s, 8, 20), HY + 9.6, HY + 40)); D = LDIR * [s, 1, 1]; q = o + [s * 16.8, 0, 0]
        T = lambda a, b, r, name="leg", n=12: P.part(name, tube([tuple(q + D * a), tuple(q + D * b)], r, n))
        w = np.cross(D, [1.0, 0, 0]); w /= np.linalg.norm(w); T(-7, 58, 7.8, "bipod", 12)
        T(40, LEG - 4, 6.6); pin_xyz(P, q + D * 0, 4.4, s, 22.4 - 16.8)
        c = q + D * 62 + w * 8.4; P.part("lever", tube([tuple(c), tuple(c + D * 12 + w * 1.4), tuple(c + D * 20 + w * 5)], 2.3, 8))
        f = q + D * LEG; r = lambda L_: [(f[2] + a, f[1] + b) for a, b in L_]
        P.part("foot", body(r([(-22, -1.4), (20, -1.4), (32, 3.2), (37, 11), (34.4, 11.6), (28.6, 5.4), (18, 1.6), (-20, 1.6), (-30, 5.4), (-35.4, 11.6), (-38, 11), (-33, 3.2)]), f[0] - 12, f[0] + 12, .7, 2)); P.part("foot", tube([tuple(f - D * 14), tuple(f)], 7.6, 16))


HZ, HY = A1((1309, 487))                                                  # hinge of the legs
DROP = 238.0                                                              # feet below the bore, as the game's guns
LEG = 262.0
_dy = DROP - (AX - HY)
LDIR = np.array([.335 * LEG, -_dy, math.sqrt(LEG ** 2 - _dy ** 2 - (.335 * LEG) ** 2)]) / LEG
capsule_xz = lambda z, a, b, w=2.2: [(a, z - w), (a + 1.2, z - w * 1.0), (b - 1.2, z - w), (b, z - w * .4), (b, z + w * .4), (b - 1.2, z + w), (a + 1.2, z + w), (a, z + w * .4)][1:]


def pin_xyz(P, c, r, s, h):
    P.part("pin", turn_x(sorted([(c[0] - s * 3, r), (c[0] + s * (h - 1.2), r), (c[0] + s * h, r * .7)]), 18, c[2], c[1]))


def sights(P):
    x, t = OFF(), AX + H; z = ZA(1327)
    # front: arm from the band to the left, two open ears joined by a foot, blade
    P.part("fsight", along([(z - 12, q := [(2, AX + 11), (-5, AX + 14.8), (x + 8.6, t - 9.6), (x - 8.2, t - 9.6), (x - 8.2, t - 13.6), (-12.4, AX + 4)]), (z + 12, q)]))
    for s in (-1, 1):
        a = x + s * 7.4; P.part("fsight", body([(z - 12, t - 12), (z + 12, t - 12), (z + 12, t + 6.4), (z - 12, t + 6.4)], a - 1.2, a + 1.2, .4), across([(-60, w_ := round_poly([(z - 9.4, t - 6), (z + 8.4, t - 6), (z + 8.4, t + 3.8), (z - 9.4, t + 3.8)], .8, 2)), (60, w_)]))
    P.part("fsight", body([(z - 5, t - 10), (z + 5, t - 10), (z + 1.6, t), (z - 1.4, t)], x - 1.0, x + 1.0, .12))
    # rear: long arm on the receiver, cross drum, leaf with the peep
    P.part("rsight", body(poly(D4, [(1139, 314, 2), (1226, 316, 1), (1232, 326, 2), (1450, 318, 2), (1450, 344, 2), (1238, 352, 2), (1228, 357, 1), (1139, 356, 2)]), -WU - 6.0, -WU + 2.6, .7, 2)); pin_(P, (1213, 328), 2.2, WU + 6.0, -1, D4, .4, True); P.part("rsight", box(D4((1300, 0))[0], ZR + 1, -WU + .4, WU - 3, Y(341), Y(330)))
    c = D4((1463, 327)); P.part("rsight", turn_x([(-31.4, 5.8), (-30.8, 6.6), (-26.6, 6.6), (-26.2, 6.0), (-21.6, 6.0), (-21.2, 6.6), (-15.0, 6.6), (-14.4, 5.8)], 28, *c)); P.part("pin", turn_x([(-32.0, 2.4), (-31.0, 2.8)], 14, *c))
    z = D4((1484, 0))[0]; hole = turn_z([(z - 3, 2.9), (z - .8, 2.5), (z + .8, 2.5), (z + 3, 2.9)], 26, x, t)
    P.part("rsight", along([(z - 1.1, lf := [(x - 4.0, t - 13), (x + 4.0, t - 13), (x + 4.7, t - 3), (x + 4.7, t + 1.4), (x + 3.4, t + 3.8), (x + 1.2, t + 5.0), (x - 1.2, t + 5.0), (x - 3.4, t + 3.8), (x - 4.7, t + 1.4), (x - 4.7, t - 3)]), (z + 1.1, lf)]), hole); P.part("rsight", box(z - 1, D4((1470, 0))[0], x - 4, x + 4, t - 13, t - 8))


# --------------------------------------------------------------------------- butt, magazine

BT = curve([A1(q) for q in ((52, 402), (66, 398), (86, 397.6), (110, 398.6), (128, 401), (146, 411), (168, 421.6), (196, 430.6), (230, 437), (270, 441.4), (320, 446), (352, 449.4), (400, 454), (446, 459))])
BB = curve([A1(q) for q in ((52, 611), (100, 596.6), (165, 577.4), (230, 557.6), (300, 536.6), (357, 519.4), (400, 508), (446, 497.6))])
BW = curve([(B0, 21.4), (ZA(130), 21.4), (ZA(200), 19.6), (ZA(290), 17.6), (ZA(357), 16.6), (ZA(446), 15.4)])
JOINT = [(20, 380), (87, 380), (87, 404), (94, 420), (102, 440), (108, 466), (114, 498), (124, 530), (142, 554), (166, 582), (166, 660), (20, 660)]


def butt(P):
    f = lambda z, g=0.0, n=32: (z, oval(float(BT(z)) + g, float(BB(z)) - g, float(BW(z)) + g, n, 2.6, .05))
    P.part("wood_butt", along([f(ZA(X)) for X in (78, 92, 108, 122, 134, 146, 160, 180, 205, 235, 270, 310, 335, 352, 354)]), across([(-60, q := O.round_poly([A1(u) for u in JOINT], 2.0, 2)), (60, q)]))
    P.part("socket", along([(z, oval(float(BT(z)) + g, float(BB(z)) - g, float(BW(z)) + g, 32, 2.6, .05)) for z, g in ((ZA(353), -.6), (ZA(354.4), .5), (ZA(400), .5), (ZA(446), .5))]))
    cutr = lambda q: across([(-60, v := round_poly([A1(u) for u in q], 1.2, 2)), (60, v)])
    REAR = [(48, 380), (51, 404), (62, 424), (76, 440), (88, 458), (97, 482), (103, 510), (106, 545), (108, 566), (112, 579), (165, 581), (200, 640), (0, 660), (0, 380)]
    P.part("bplate", along([f(ZA(X), .7) for X in (50.6, 52, 56, 62, 74, 90, 108, 124, 140, 156, 168)]), cutr([(400, 380)] + JOINT[1:10] + [(172, 590), (400, 590)]), cutr(REAR))
    P.part("bplate", body(poly(A1, [(112, 574), (156, 578), (159, 596, 6), (146, 612, 7), (128, 611, 6), (117, 594, 4)]), -8.4, 8.4, .8, 2)); pin_(P, (152, 571), 3.4, 21.2, 1, A1, .5, True); pin_(P, (152, 571), 3.4, 21.2, -1, A1, .5, True); z, y = A1((138, 599)); P.part("pin", turn_x([(-10.6, 5.2), (10.6, 5.2)], 20, z, y))
    # the foot, folded forward under the butt
    a, b = np.array(A1((140, 599))), np.array(A1((290, 556))); d = (b - a) / np.linalg.norm(b - a); t = math.degrees(math.atan2(d[1], d[0])); n = np.linalg.norm(b - a)
    P.part("mono", turn_z([(0, 5.6), (22, 5.6), (22.4, 6.6), (34, 6.6), (34.4, 7.1), (78, 7.1), (78.4, 6.6), (n - 2.6, 6.6), (n - 2.4, 9.6), (n, 9.6), (n + .2, 2.0), (n + 5, 1.0)], 26, 0, 0) + " | rot(0,%.3f,0)" % -t + at(0, a[1], a[0]))
    # sling ring at the right, screw at the left
    z, y = A1((176, 498)); w = float(BW(z)); P.part("ring", body(round_poly([(z - 14, y - 7), (z + 12, y - 7), (z + 12, y + 7), (z - 14, y + 7)], 2.6, 3), w - 5, w + .3, .3)); P.part("ring", body(round_poly([(z - 1, y - 5.4), (z + 9, y - 5.4), (z + 9, y + 5.4), (z - 1, y + 5.4)], 1.2, 2), w - 1, w + 4.6, 1.2, 2))
    P.part("ring", tube([(w + 2.8, b_, a_) for a_, b_ in round_poly([(z + 3, y + 3), (z + 3, y + 11.4), (z - 18, y + 11.4), (z - 18, y - 11.4), (z + 3, y - 11.4), (z + 3, y - 3)], [0, 5, 5, 5, 5, 0], 4)], 1.8, 6))
    z, y = A1((178, 500)); P.part("pin", turn_x([(-w - .6, 3.4), (-w, 3.9), (-w + 4, 3.9)], 18, z, y), box(z - 5, z + 5, -w - 2, -w - .1, y - .6, y + .6))


MR = [A1(q) for q in ((691, 55), (672, 90), (654, 134), (639, 180), (626, 230), (616, 280), (609, 330))]            # rear edge from the top, front edge
MF = [A1(q) for q in ((796, 113), (780, 152), (764, 198), (751, 246), (741, 292), (733, 340), (729, 372))]
_e = lambda p, q, d: tuple(np.array(q) + (np.array(q) - p) / np.linalg.norm(np.array(q) - p) * d)
MAGP = MR + [_e(MR[-2], MR[-1], 26.0), _e(MF[-2], MF[-1], 11.0)] + MF[::-1]


def magazine(P):
    P.part("mag", body(O.round_poly(MAGP, [1.6] + [0] * 6 + [1, 1] + [0] * 6 + [1.6], 3), -11.6, 11.6, 1.4, 3), box(-20, 300, -9.6, 9.6, AX - 30, MAGP[7][1] + 6))
    ctr = lambda u: [tuple(np.array(a) * (1 - u) + np.array(b) * u) for a, b in zip(MR, MF)]
    for u, w, i0, i1 in ((.30, .035, 0, 6), (.52, .032, 0, 6), (.76, .055, 0, 6)):
        a, b = ctr(u - w), ctr(u + w); top = lambda L_: [tuple(np.array(L_[0]) * .55 + np.array(L_[1]) * .45)] + L_[1:]
        a, b = top(a), top(b); P.part("mag", body(O.round_poly(a + b[::-1], [1.4] + [0] * (len(a) - 1) + [0] * (len(b) - 1) + [1.4], 3), -12.6, 12.6, .7, 2))
    d = np.array(MF[0]) - np.array(MR[0]); d /= np.linalg.norm(d); u = np.array([-d[1], d[0]]); p = lambda a, b: tuple(np.array(MR[0]) + d * a + u * b); n = np.linalg.norm(np.array(MF[0]) - np.array(MR[0]))
    P.part("mag", body(O.round_poly([p(-1.0, -2.4), p(-1.0, 1.0), p(n + 1.0, 1.0), p(n + 1.0, -2.4)], .5, 2), -12.6, 12.6, .5, 2))
    z = MAGP[7][0] + 2.6; y = MAGP[7][1] + 4.4
    for x_, dy in ((-3.6, 0), (3.4, 6.0)): P.part("round", turn_z([(z, 5.3), (z + .4, 6.0), (z + 1.4, 6.0), (z + 2.0, 5.1), (z + 3.2, 5.2), (z + 3.8, 5.95), (z + 46, 5.4), (z + 49.6, 4.5), (z + 57, 4.45), (z + 58, 4.0), (z + 66, 3.4), (z + 75, 1.4), (z + 76.4, .4)], 18, x_, y + dy))


def script():
    P = Script()
    receiver(P); left_side(P); frame(P); front(P); sights(P); butt(P); magazine(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- carried model, four levels

def script_world(k):
    P = Script(); n = (16, 10, 6, 4)[k]; c_ = .8 if k == 0 else 0
    q3, q4, q1 = (lambda L_: [D3(u) for u in L_]), (lambda L_: [D4(u) for u in L_]), (lambda L_: [A1(u) for u in L_])
    P.part("upper", body(q3([(327, 590), (327, 361), (362, 340), (650, 338), (654, 357), (700, 357), (712, 336), (762, 334), (762, 590)] if k < 2 else [(327, 590), (327, 345), (762, 335), (762, 590)]), -WU, WU, c_))
    P.part("well", body(q3([(752, 590), (752, 334), (764, 312), (1104, 309), (1112, 372), (1012, 590)] if k < 2 else [(752, 590), (752, 312), (1108, 312), (1050, 590)]), -WM, WM, c_))
    P.part("bblock", body(q3([(1012, 405), (1118, 405), (1118, 600), (1006, 599)]), -WB, WB, c_)) if k < 3 else None
    P.part("front", body(q3([(1110, 424), (1398, 424), (1400, 588), (1110, 599)]), -WF, WF, c_)); P.part("front", turn_z([(Z(1104), 16.0), (Z(1502), 16.4)], n, 0, AX))
    if k < 2:
        P.part("front", body(q3([(1108, 420), (1108, 332), (1150, 352), (1182, 362), (1200, 318), (1214, 302), (1252, 302), (1266, 318), (1296, 420)]), -WF + 1.4, WF - 1.4, 0)); P.part("nut", turn_x([(-25.6, 10.8), (-15, 11)], (12, 6)[k], *D4((543, 340))))
        P.part("rail", body(q3([(327, 547), (1012, 545), (1012, 589), (327, 590)]), -WU - 2.6, WU + 2.6, 0)); P.part("cover", body(q3([(763, 464), (763, 402), (790, 364), (1011, 363), (1011, 464)]), WU, WM + 1.8, 0)); P.part("cover", body(q3([(760, 316), (1036, 316), (1036, 338), (760, 338)]), 13, WM + 3.6, 0))
        P.part("slide", body(q4([(604, 490), (1150, 492), (1150, 545), (604, 541)]), -WB - 4.6, -WU, 0)); P.part("rail", body(q4([(1140, 502), (1476, 502), (1476, 546), (1140, 546)]), -WU - 6.0, -WU + 1, 0)); P.part("cover", body(q4([(794, 372), (1258, 368), (1262, 420), (794, 424)]), -WU - 8, -WU + 1, 0))
        P.part("lever", body(q4([(1046, 312), (1058, 262), (1072, 140), (1084, 126), (1080, 190), (1076, 312)]), -8, 8, 0)); P.part("rsight", body(q4([(1139, 314), (1450, 318), (1450, 344), (1139, 356)]), -WU - 6, -WU + 2, 0))
    if k < 3:
        P.part("handle", turn_y_(KNOBX, KNOB[2], KNOB[1] - 26, KNOB[1] + 26, 6.5) if k == 0 else box(KNOB[2] - 6, KNOB[2] + 6, KNOBX - 6, KNOBX + 6, KNOB[1] - 26, KNOB[1] + 26)); c = D4((1354, 404)); P.part("drum", turn_x([(-32.4, 22.5), (-17, 22.5)], (22, 12, 7)[k], *c), *([turn_x([(-34, 20.2), (-25.0, 19.2)], 18, *c)] if k == 0 else []))
        P.part("cover", body(q1([(591, 325), (731, 341), (728, 386), (590, 371)]), 13.4, 15.4, 0))
    P.part("cap", body(q3([(320, 363), (328, 590), (312, 546), (304, 512), (262, 510), (230, 480), (232, 408), (258, 394), (316, 393)] if k < 2 else [(328, 365), (328, 590), (230, 500), (230, 400)]), -WU + .6, WU - .6, 0)); P.part("cap", turn_z([(Z(139), 14.8), (Z(240), 15.2)], n, 0, Y(453)))
    # trigger group and grip
    P.part("frame", body(q3([(440, 584), (720, 584), (720, 727), (640, 740), (612, 745), (478, 745), (440, 735)]), -8, 8, 0), *([across([(-40, h_ := [D3(u[:2]) for u in (HOLE if k == 0 else HOLE[::2])]), (40, h_)])] if k < 3 else [])); P.part("trigger", body([D3(u) for u in TRIG[::2]], -3.2, 3.2, 0)) if k < 2 else None
    P.part("wood_grip", vertical([gsec(y, (16, 10, 6, 4)[k]) for y in ((1040, 1034, 1010, 930, 850, 790, 760, 746, 722, 696, 676, 650, 600), (1040, 1000, 850, 770, 745, 700, 660, 600), (1040, 850, 745, 700, 600), (1040, 600))[k]]))
    # barrel with its rings painted on, flash hider, handle, gas tube
    P.part("fins", turn_z([(Z(1500), 17.4), (FIN1, 13.2), (FIN3 + 2, 12.2)], n, 0, AX)); a, b, c = ZA(1513), ZA(1560), ZA(1569)
    P.part("hider", turn_z([(a, 12.6), (b, 12.4), (c, 7.6), (MUZ - 40, 16.4), (MUZ, 23.2)] if k < 2 else [(a - 4, 11), (c, 8), (MUZ, 23)], n, 0, AX), *([turn_z([(MUZ - 60, 8), (MUZ + .1, 22.0)], 16, 0, AX)] if k == 0 else []))
    if k < 3:
        P.part("harm", body(q3([(1386, 350), (1392, 326), (1326, 310), (1280, 246), (1272, 206), (1274, 120), (1300, 86), (1320, 112), (1306, 200), (1324, 267), (1366, 305), (1494, 326), (1498, 350)] if k < 2 else [(1390, 340), (1290, 270), (1274, 100), (1318, 100), (1324, 260), (1490, 330)]), -6, 6, 0))
        a, b = np.array(D3((1310, 116))), np.array(D3((1734, 159))); d = (b - a) / np.linalg.norm(b - a); t = math.degrees(math.atan2(d[1], d[0])); N = np.linalg.norm(b - a); px = lambda X: (X - 1310) * S3
        P.part("wood_handle", turn_z([(0, 13), (px(1396), 12), (px(1440), 15), (px(1500), 17), (px(1570), 14.4), (px(1606), 11.6), (px(1650), 15.4), (px(1690), 21.4), (px(1706), 19), (px(1708), 12.4), (N, 12)] if k < 2 else [(0, 13), (N * .5, 15), (N * .72, 12), (N * .92, 21), (N, 13)], (14, 8, 5)[k], 0, 0) + " | rot(0,%.3f,0)" % -t + at(0, a[1], a[0]))
    P.part("gas", turn_z([(Z(1392), 11.4), (ZA(1045), 11), (ZA(1047), 9.8), (ZA(1240), 9.8), (ZA(1262), 12.6), (ZA(1336), 12.6), (ZA(1338), 14.2), (ZA(1369), 14.2), (ZA(1370), 7.6), (ZA(1398), 7.4)] if k < 2 else [(Z(1392), 11.4), (ZA(1390), 11)], (14, 9, 6, 4)[k], 0, GY))
    P.part("band", body([(ZA(1301), AX + 13), (ZA(1348), AX + 13), (ZA(1345), GY), (ZA(1301), GY)], -13 if k > 1 else -7, 13 if k > 1 else 7, 0))
    if k < 2: P.part("band", turn_z([(ZA(1300), 15.4), (ZA(1351), 15.4)], n, 0, AX)); P.part("band", body(q1([(1226, 474), (1262, 466), (1262, 505), (1254, 537), (1230, 538), (1240, 512)]), -8.4, 8.4, 0))
    o = np.array([0, HY, HZ])
    for s in (-1, 1):
        D = LDIR * [s, 1, 1]; q = o + [s * 16.8, 0, 0]; f = q + D * LEG
        P.part("leg", tube([tuple(q - D * 8), tuple(f - D * 2)], 7.0, (9, 5, 4, 3)[k]))
        if k < 3: P.part("foot", body([(f[2] + a, f[1] + b) for a, b in ([(-20, -1.6), (20, -1.6), (36, 10), (18, 2), (-18, 2), (-37, 10)] if k == 0 else [(-34, -1.6), (34, -1.6), (34, 4), (-34, 4)])], f[0] - 12, f[0] + 12, 0))
        if k == 0: P.part("bipod", turn_x(sorted([(s * 11.4, 18.4), (s * 14.4, 18.2)]), 14, HZ - 5, HY))
    # sights
    x, t = OFF(), AX + H; z = ZA(1327)
    if k < 2:
        P.part("fsight", along([(z - 12, u := [(2, AX + 9), (-5, AX + 14.8), (x + 8.6, t - 9.6), (x - 8.2, t - 9.6), (x - 8.2, t - 13.6), (-12.4, AX + 4)]), (z + 12, u)]))
        for s in (-1, 1): a = x + s * 7.4; P.part("fsight", box(z - 12, z + 12, a - 1.2, a + 1.2, t - 12, t + 6.4), *([box(z - 9.4, z + 8.4, -60, 60, t - 6, t + 3.8)] if k == 0 else []))
        P.part("fsight", box(z - 2, z + 3, x - 1, x + 1, t - 11, t)); z = D4((1484, 0))[0]; P.part("rsight", box(z - 1.2, z + 1.2, x - 4.6, x + 4.6, t - 14, t + 4.8), *([turn_z([(z - 3, 2.6), (z + 3, 2.6)], 8, x, t)] if k == 0 else [])); P.part("rsight", turn_x([(-31.4, 6.4), (-14.6, 6.4)], (12, 6)[k], *D4((1463, 327))))
    elif k == 2: P.part("fsight", box(z - 12, z + 12, x - 8, x + 8, AX + 4, t + 5)); 
    # butt
    P.part("wood_butt", along([(ZA(X), oval(float(BT(ZA(X))), float(BB(ZA(X))), float(BW(ZA(X))), (16, 10, 6, 4)[k], 2.6, .05)) for X in ((54, 90, 128, 160, 200, 270, 353, 446), (54, 128, 190, 353, 446), (60, 128, 446), (70, 446))[k]]), *([across([(-60, v := [A1(u) for u in ((48, 380), (51, 404), (76, 440), (97, 482), (106, 545), (112, 579), (165, 581), (200, 640), (0, 660), (0, 380))]), (60, v)])] if k < 3 else []))
    if k < 2: P.part("mono", tube([(0, *A1((140, 599))[::-1]), (0, *A1((290, 556))[::-1])], 7.0, (9, 5)[k])); P.part("bplate", body(q1([(112, 574), (156, 578), (159, 602), (130, 611), (117, 594)]), -8.4, 8.4, 0))
    M_ = MAGP if k == 0 else MAGP[::2] + MAGP[-1:] if k == 1 else [MAGP[0], MAGP[3], MAGP[7], MAGP[8], MAGP[12], MAGP[-1]] if k == 2 else [MAGP[0], MAGP[7], MAGP[8], MAGP[-1]]
    P.part("w_mag", body(M_, -12, 12, 1.2 if k == 0 else 0))
    return P.text()


# --------------------------------------------------------------------------- paint
KANJI = r"C:\Windows\Fonts\msgothic.ttc"


def paint(p, n, ids, names, AO, edge, noise):
    """Blueing gone thin and brownish grey, bare on the edges; flash hider stained by powder; butt and grip warm brown, the carrying handle more orange."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    import woods as WD
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    PX, PY, r = 327 + (z - ZR) / S3, 402 - (y - AX) / S3, np.hypot(x, y - AX)
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / (TAG + ".glb"))); fpv = "mag" in names
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark, mag = is_("wood_butt", "wood_grip", "wood_handle"), is_("round"), is_("inner"), is_("mag", "w_mag")
    metal = ~(wood | rnd | dark)
    d = np.full(len(p), 1.0); d[~wood] = SF.edges(str(_HERE), mk(lambda q: not q.startswith("wood") and q not in ("inner", "fins")), p[~wood], deg=22, reach=0.0014); d[wood] = SF.edges(str(_HERE), mk(lambda q: q.startswith("wood")), p[wood], deg=26, reach=0.0014)
    for q, v in ((mag, .62), (is_("slide", "handle"), .55), (rnd, .8), (is_("rsight", "drum"), .5), (is_("fins", "barrel"), .42)): AO = np.where(q, np.maximum(AO, v), AO)
    AO = np.where(is_("well", "upper") & (np.abs(x) < 12.9) & (z > ZA(606)) & (z < ZA(729)) & (y > AX - 9), np.maximum(AO, .62), AO)      # the magazine's well
    base = np.array((49, 48.5, 50), float); c = np.zeros(p.shape) + base
    for q, k in dict(cap=.92, well=1.02, front=1.0, bblock=1.08, rail=1.1, cover=1.08, collar=1.06, harm=1.12, band=1.0, bipod=1.05, leg=.98, foot=1.0, hider=1.12, drum=.9, rsight=.9, fsight=.95, fins=.80, barrel=.72, gas=1.02, frame=1.08, bplate=.95, socket=.92, mono=.92, ring=1.1, lever=1.12).items(): c[is_(q)] = base * k
    for q, v in {"pin": (84, 83, 80), "nut": (74, 70, 64), "trigger": (72, 70, 67), "slide": (72, 70, 66), "handle": (78, 76, 71), "mag": (54, 53, 53), "w_mag": (54, 53, 53)}.items(): c[is_(q)] = v
    c[is_("cover") & (n[:, 1] > -2) & (x < 0) & (PX > 790 + 0) & (z > D4((830, 0))[0])] = (104, 70, 50)                          # copper-coloured end of the long lid
    rd = is_("barrel", "gas", "leg", "band", "collar", "mono"); d = np.where(rd & (np.abs(n[:, 2]) < .25), np.maximum(d, .0011), d)
    d = np.where(is_("fins"), np.where(r > np.interp(z, (FIN0, FIN1, FIN3), (17.6, 13.4, 12.3)) - .7, .0004, .003), d) if fpv else d
    near = is_("rsight", "cap") | (is_("upper") & (n[:, 1] > .3))
    for k, nicks, wear in ((near, .25, .6), (metal & ~near, .5, .8)):
        if k.any(): blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.15, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .44, AO)
    # blueing worn thin in patches, brown between them
    k = is_("upper", "well", "front", "bblock", "rail", "cover", "frame", "slide", "handle", "mag", "w_mag", "harm", "hider", "bplate") & (AO > .4)
    q = p[k] @ np.array([[.36, .48, -.80], [-.80, .60, 0], [.48, .64, .60]]).T
    f = noise(q, 60, 31) * .45 + noise(q * 1.07 + .013, 140, 32) * .33 + noise(q * .93 + .031, 420, 33) * .22
    t = np.clip(ss(.50, .74, f) * (.30 + .10 * is_("slide", "handle", "cover")[k]) + is_("hider")[k] * ss(.40, .70, f) * .22, 0, .6)
    c[k] = mix(c[k], np.array([106.0, 99.0, 88.0]) * (.40 + .60 * AO[k])[:, None], t); show.rubbed(k, t, AO, .36)
    show.dull(k, 1 - ss(.52, .30, f) * .16)
    c[k] *= (1 - ss(.52, .30, f) * .16)[:, None] * np.array([1.02, 1.0, .97])
    if not fpv: k = is_("fins") & (z > FIN0) & ((z < FIN1) | (z > FIN2)); t = ((z[k] - np.where(z[k] < FIN1, FIN0, FIN2) - 3) / PITCH) % 1; c[k] *= np.where((t < .2) | (t > .8), 1.35, .5)[:, None]; show.dull(k, np.where((t < .2) | (t > .8), 1, .35))
    if fpv:                                                                  # cuts in the collar are real; four gas holes, knurling of drum and foot
        for X in (1090, 1101, 1112, 1123): show.hole(c, is_("gas") & (np.hypot(y - GY + 0, z - ZA(X)) < 1.6) & (np.abs(n[:, 0]) > .6), (10, 10, 11))
        cc = D4((1354, 404)); a = np.arctan2(y - cc[1], z - cc[0]); k = is_("drum") & (np.hypot(y - cc[1], z - cc[0]) > 22.0); up = ((a[k] * 60 / (2 * math.pi) + x[k] / 2.4) % 1 < .5) ^ ((a[k] * 60 / (2 * math.pi) - x[k] / 2.4) % 1 < .5); c[k] *= np.where(up, 1.22, .74)[:, None]; show.deeper(k, .15 * ~up)
        a0, b0 = np.array(A1((140, 599))), np.array(A1((290, 556))); u = (b0 - a0) / np.linalg.norm(b0 - a0); L_ = (z - a0[0]) * u[0] + (y - a0[1]) * u[1]; v = -(z - a0[0]) * u[1] + (y - a0[1]) * u[0]; a = np.arctan2(x, v) * 7.1
        k = is_("mono") & (L_ > 34.4) & (L_ < 78); up = (((a[k] + L_[k]) / 1.8) % 1 < .5) ^ (((a[k] - L_[k]) / 1.8) % 1 < .5); c[k] *= np.where(up, 1.2, .72)[:, None]; show.deeper(k, .15 * ~up)
    q = is_("hider") & (z > ZA(1569)); q &= (x * n[:, 0] + (y - AX) * n[:, 1]) < 0; c[q] *= .5; show.dull(q, .4); show.hole(c, is_("gas") & (np.hypot(x, y - GY) < 4.4) & (z > ZA(1371)), (13, 13, 14))
    show.hole(c, is_("fsight") & (np.abs(x - OFF()) < 1.2) & (y > AX + H - 9) & (np.abs(z - ZA(1327)) < 6), (15, 15, 17))      # the blade nearly black
    # marks on the front body: arsenal, "type 99", number, year 19 of Showa
    def mark(s, U_, V, ratio, where, k_=.8, col=(168, 160, 138), font=None):
        i = where & (U_ > 0) & (U_ < 1) & (V > 0) & (V < 1)
        if i.any(): t = SF.stamp(s, U_[i], V[i], ratio, font) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1); c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t); show.deeper(i, .12 * t)
    rt = is_("front") & (n[:, 0] > .8)
    for s, X in (("九", 1240), ("九", 1275), ("式", 1310)): mark(s, (PX - X) / 24, (PY - 466) / 24, 1.0, rt, font=KANJI)
    q = np.hypot(PX - 1212, PY - 478); k = rt & ((np.abs(q - 9.5) < 1.2) | (np.abs(q - 5) < 1.0)); c[k] = c[k] * .35 + np.array([168., 160, 138]) * .55; show.deeper(k, .1)
    mark("14823", (PX - 1225) / 92, (PY - 526) / 20, 4.6, rt); mark("昭", (PX - 1200) / 20, (PY - 551) / 20, 1.0, rt, font=KANJI); mark("19.8", (PX - 1225) / 62, (PY - 552) / 19, 3.3, rt)
    if rnd.any():
        k = rnd; zb = MAGP[7][0] + 2.6; b = np.where((z[k] > zb + 57.4)[:, None], np.array([150.0, 138.0, 118.0]), np.array([152.0, 124.0, 70.0])); c[k] = b * (.8 + .3 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 58 * AO[k])[:, None]; show.brass(k, b, p, AO, noise)
    st = p[metal & ~mag][::9]
    for w_, kind, up, sc in ((is_("wood_butt"), "type99", 0, 17), (is_("wood_grip"), "type99", 1, 23), (is_("wood_handle"), "type99h", 0, 15)):
        if w_.any():
            P, Q, a, e = p[w_], n[w_], AO[w_], d[w_]; P2, Q2 = (P[:, [0, 2, 1]], Q[:, [0, 2, 1]]) if up else (P, Q)
            B = P2 + np.stack([noise(P2, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
            W = WD.pale_grain(SF.walnut(B, Q2, a, e, noise, (0, .26 if not up else .1, .97), (.02, .10), sc, .8) * (1.0, .80, .62), B, noise, 71, .2)
            W = WD.worn(W, kind, not fpv, GAIN[not fpv], P, Q, a, e, noise, 40, steel=st, hands=np.zeros(len(P)) + (.25 if not up else .5), used=.85, keep=show.kept)
            if kind == "type99h": W = W * np.where(AO[w_] < .62, .72, 1.0)[:, None]
            soot = ss(.0065, .0008, SF.close_to(P, st, .008, .0015)) * ss(.3, .62, noise(P, 95, 77)) * .42
            c[w_] = np.clip(W * (1 - soot)[:, None], 0, 235); show.wood(w_, AO); show.dull(w_, 1 - soot)
    if not fpv: k = is_("wood_butt") & (z < ZA(100)); c[k] = base * .95 * (.45 + .55 * AO[k])[:, None]; show.tell(k, .15 * AO[k] ** .8, .45)
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)
