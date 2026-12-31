"""pps43.py : PPS-43, made new from a photos 2026-12-27, at real size (831 mm with the stock open, as the game's carried one has it; its first-person gun had none).
Drawn in the pixels of 1944_right.png (right side, 0.5515 mm a pixel; it falls by 1.6 degrees, laid level here): G(X, Y). Details from the other photos there (stamps, handle, front from above, left side).
Millimetres, x right, y up, z to the muzzle, bore at y = AX; the game's gun points to -z. Trigger, magazine, slot and muzzle lie within a few mm of the game's gun, and its bolt goes the real 144 mm. The bolt rests forward as in the game's clips (the real one fires from the open bolt).
The sights lie on the line of the game's aiming eye (it looks 0.4 degrees up); the gun moves 50 mm forward when aiming: pps43_clips.py. Narrower than life for the game's hand: grip 24 mm."""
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
from cast import Script, across, along, at, circ, round_poly, tube, turn_z, vertical
from outline import body, pts, soft
from solids import arch, box, capsule, dome, oval, side, span, strap, track

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.4, "fsight": 1.9, "cap": 1.5, "upper": 1.1, "lower": 1.0, "hinge": 1.2, "stock": .5, "butt": .4, "grip": .85, "guard": .7, "trigger": 1.0, "safe": .9, "well": .9, "catch": .9, "mag": .6, "round": .7, "bolt": .7, "handle": 1.2, "spring": .3, "barrel": .55, "nose": 1.0, "pin": 1.0}
GAIN = (1.0, 1.0)
CREASE = {"grip": 40, "spring": 85}

K = .5515
XC = -.0007
ZT, XT = -35.0, 638
EYE, AHEAD, UP = (45.1, -136.1), 50.0, .0070                             # the game's eye when it aims (y, z), how far the gun goes forward then, its slope
AX = 18.4
bore = lambda X: 645.0 + (X - 1186) * .0272
Z = lambda X: ZT + (X - XT) * K
G = lambda q: (Z(q[0]), AX - (q[1] - bore(q[0])) * K)
Y = lambda Yy, X=640: G((X, Yy))[1]
O.setup(G, Z, Y)
line = lambda z: EYE[0] + UP * (z - EYE[1] + AHEAD)                      # height of the line of sight

TRAVEL = 144.0                                                          # the bolt's way (backwards from its rest)
WU, WJ, WL, WH, WMAG, GW = 14.0, 13.2, 15.3, 14.2, 11.4, 12.0           # half widths: receiver, jacket, lower channel, magazine well, magazine, grip
PIN = G((632, 688))


def _to_fpv(p, n):
    p, n = np.array(p, float), np.array(n, float)
    return np.c_[XC - p[:, 0], p[:, 1], -p[:, 2]], np.c_[-n[:, 0], n[:, 1], -n[:, 2]]


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "cock": ["trigger"], "safe": ["safe"], "magazine": ["mag", "round"]}),
          "world": (lambda p, n: (np.array(p, float), np.array(n, float)), {"w_PPsh": None, "mag1": ["w_mag"]})}

SHELL = [(490, 602, 690, WU, 3), (760, 608.5, 692, WU, 3), (900, 612, 694, WU, 3), (1060, 617.5, 696, WU, 3), (1168, 620.5, 697, WU, 3), (1177, 621, 692, WU, 4), (1190, 621.3, 683, 13.9, 4.5), (1204, 621.8, 675, 13.7, 5.5), (1220, 622.4, 669, 13.5, 6.5), (1240, 623, 665.5, WJ, 7), (1270, 624, 665, WJ, 7), (1462, 631, 671.5, WJ, 7)]
HOLES = [(1186, 645, 13.2), (1229, 645.7, 13.0), (1271, 647, 12.0), (1314, 648.2, 11.8), (1356, 649.6, 11.0), (1397, 650.4, 10.0), (1439, 651.8, 8.8)]
HOLES_TOP = [(1165, 9.6), (1207, 9.4), (1250, 9.0), (1292, 8.8), (1334, 8.2), (1375, 7.8)]
LOWER = [(478, 663), (628, 661.5), (641, 659.5), (944, 661), (947, 674), (1058, 675.5), (1058, 696.5), (946, 695.5), (780, 691), (480, 685)]
GRIP = [(503, 684), (508, 699), (510.5, 720), (505, 745), (494, 778), (481, 812), (469, 838), (466, 849), (470, 857), (482, 863), (505, 871), (526, 877), (540, 878), (546, 872), (549, 858), (556, 818), (563, 786), (570, 766), (578, 753), (585, 745), (584, 728), (584, 684)]
GUARD = [(604, 685), (594, 694), (589, 713), (588.5, 734), (592, 746), (602, 753), (640, 756.5), (680, 757), (695, 752.5), (706, 742), (709, 724), (707, 706), (702, 695), (690, 691), (668, 690)]
TRIG = [(625, 676), (637, 676), (636, 690), (635, 706), (637, 720), (641, 731), (647, 739), (643, 740), (635, 733), (628, 719), (624, 702)]
SAFE = [(718, 684), (742, 684), (742, 713), (738, 719), (732, 727), (730, 741), (727, 750), (708, 750), (706, 742), (706, 715), (718, 713)]
WELL = [(981, 690), (1057, 690), (1059, 716), (1067, 783), (988, 793), (984, 770), (978, 735)]
MAG = [(1000, 664), (1050, 660), (1053, 700), (1060, 750), (1068, 790), (1078, 824), (1093, 862), (1111, 900), (1131, 938), (1151, 970), (1162, 987), (1107, 1028), (1091, 1006), (1071, 976), (1051, 940), (1031, 901), (1014, 862), (1001, 824), (994, 795), (985, 750), (980, 700)]


def port_cut():
    from cast import along as al
    P = lambda r, a: (r * math.cos(math.radians(a)), AX - 1.0 + r * math.sin(math.radians(a)))
    s = [P(30, a) for a in np.linspace(9, 101, 8)] + [P(4, a) for a in np.linspace(101, 9, 4)]
    return al([(Z(957), s), (Z(1053), s)])


def grip(P, n=26, m=24):
    g = O.soft(GRIP, 1.2, 2, 2)
    f = [(b, a) for a, b in g]
    y0, y1 = min(q[1] for q in g), max(q[1] for q in g)
    R = []
    for t in [.002, .008, .02, .045] + list(np.linspace(.08, .97, m - 6)) + [.998]:
        y = y0 + (y1 - y0) * t
        hi, lo = span(f, y)
        w = GW * float(np.interp(t, [0, .008, .03, .08, .5, .9, 1], [.50, .70, .88, 1.0, 1.0, 1.0, 1.0]))
        R.append((y, [(x, z) for x, z in oval(hi, lo, w, n, 3.0)]))
    P.part("grip", vertical(R))


def pill(a, b, w, n=6):
    """Outline (x, y) with round ends, 2 w wide."""
    return [(w * math.cos(u), b - w + w * math.sin(u)) for u in np.linspace(0, math.pi, n)] + [(w * math.cos(u), a + w + w * math.sin(u)) for u in np.linspace(math.pi, 2 * math.pi, n)]


def curl(s, n=7):
    """Ear of the front sight on side s: rises from the plate and bends inwards, lower at both ends."""
    y0 = Y(630, 1482)
    c = np.array([(9.7, 0), (9.7, 6), (9.7, 11), (9.4, 14), (8.6, 17), (7.2, 19.4), (5.4, 21.0)])
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    R = []
    for X, h in ((1448.6, 10), (1449.4, 11.6), (1452, 14.0), (1456, 17.0), (1461, 20), (1468, 22.2), (1476, 23), (1490, 23), (1498, 21.8), (1505, 18.6), (1510, 14.6), (1513, 11.6), (1514, 10)):
        e = .35 if X in (1448.6, 1514) else .85
        u = np.linspace(0, min(h, l[-1]), n)
        q = np.c_[np.interp(u, l, c[:, 0]), np.interp(u, l, c[:, 1]) + y0 - 2]
        g = np.gradient(q, axis=0); m = np.stack([g[:, 1], -g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
        w = [tuple(v) for v in q + m * e] + [tuple(v) for v in (q - m * e)[::-1]]
        R.append((Z(X), [(s * a, b) for a, b in w]))
    return along(R)


def butt(P, n=9):
    """Pressed plate, its sides bent forward, with long windows; two round ears hold it between the arms."""
    q = np.array([G(u) for u in ((84, 680), (75, 692), (69, 712), (67.5, 740), (68.5, 780), (71, 820), (72, 850), (72, 875), (75, 895))])
    y1, y0 = q[0][1], q[-1][1]
    f = lambda y: float(np.interp(y, q[::-1, 1], q[::-1, 0]))
    R = []
    for t in (0, .02, .06, .12, .2, .3, .4, .5, .6, .7, .8, .88, .94, .98, 1.0):
        y = y0 + (y1 - y0) * t
        w = 21.0 * (1 - abs(2 * t - 1) ** 3.2) ** .5 + 3.0
        xs = np.linspace(-w, w, n)
        c = lambda x: f(y) + 8.5 * (abs(x) / 21.0) ** 2
        R.append((y, [(x, c(x) - 1.1) for x in xs] + [(x, c(x) + 1.1) for x in xs[::-1]]))
    win = lambda a, b, w: along([(-440, pill(a, b, w)), (-300, pill(a, b, w))])                       # openings in the middle: folded, the rear sight sits in the long one
    yp = G((75, 756))[1]
    P.part("butt", vertical(R), win(yp - 67, yp - 8, 12.5), win(yp + 10, yp + 32, 9.5))
    ear = soft([(76, 700), (100, 706), (124, 712), (140, 726), (147, 748), (143, 771), (128, 786), (108, 796), (100, 812), (90, 818), (78, 812)], 1.5, 2, 2)
    for s in (-1, 1):
        P.part("butt", body(ear, *side(s, 13.0, 14.8), .4))


def script():
    P = Script()
    sec = lambda d: [(Z(X) - (6 if d and X == 490 else 0) + (6 if d and X == 1462 else 0), track(w - d, Y(t, X) - d, Y(b, X) + d, max(1.2, r - d))) for X, t, b, w, r in SHELL]
    slot = across([(6, capsule(Z(628), Z(945), Y(651.6, 786), 7.6, 5)), (40, capsule(Z(628), Z(945), Y(651.6, 786), 7.6, 5))])
    hs = [across([(-40, circ(*G((X, Yy)), r * K, 16)), (40, circ(*G((X, Yy)), r * K, 16))]) for X, Yy, r in HOLES] + [vertical([(AX + 7, circ(0, Z(X), r * K, 12)), (AX + 30, circ(0, Z(X), r * K, 12))]) for X, r in HOLES_TOP]
    P.part("upper", along(sec(0)), along(sec(1.6)), slot, port_cut(), *hs, box(Z(983), Z(1056), -WMAG, WMAG, AX - 60, AX - 13))
    # the bump that carries the rear sight, studs, dimples and rivets
    P.part("upper", along([(Z(782), arch(9.0, Y(609.5, 782), Y(616, 782), 7)), (Z(797), arch(10.4, Y(602.5, 797), Y(616, 797), 7)), (Z(866), arch(10.4, Y(603.5, 866), Y(618, 866), 7)), (Z(884), arch(9.0, Y(611.5, 884), Y(618, 884), 7))]))
    z = Z(1122); P.part("pin", vertical([(Y(622, 1122), circ(0, z, 3.6, 14)), (Y(614.5, 1122), circ(0, z, 3.6, 14)), (Y(613, 1122), circ(0, z, 2.8, 14))]))
    for s in (-1, 1):
        for q in ((1086, 684), (1100, 684.5), (1114, 684.5), (1128, 685), (1142, 685)): dome(P, "upper", G(q), 2.6, s, WU - .6, WU + .7, 8)
        for q in ((1073, 683.5), (1158, 684.5)):
            z, y = G(q); P.part("pin", across(sorted([(s * (WU - 1), circ(z, y, 3.4, 12)), (s * (WU + 1.3), circ(z, y, 3.2, 12))], key=lambda t: t[0])), across(sorted([(s * (WU + .5), circ(z, y, 1.7, 10)), (s * (WU + 3), circ(z, y, 1.7, 10))], key=lambda t: t[0])))
        dome(P, "pin", G((871, 673)), 2.3, s, WL - .5, WL + 1.0, 10)
    # pressed mark of the ejector at the left
    z0, z1 = Z(948), Z(980); yj = Y(637, 964)
    P.part("upper", across([(-WU - .9, capsule(z0, z1, yj, 6.4, 6)), (-WU - .2, capsule(z0 - .5, z1 + .5, yj, 7.2, 6)), (-WU + 1, capsule(z0 - .5, z1 + .5, yj, 7.2, 6))]))
    # ---- lower channel, frame of grip and guard
    P.part("lower", body(pts(LOWER, .7, 2), -WL, WL, 1.0, 2), box(Z(983), Z(1056), -WMAG - .1, WMAG + .1, AX - 60, 90))
    P.part("lower", body(pts([(498, 680), (784, 686), (784, 695), (498, 689.5)], .5, 1), -8.4, 8.4, .5))
    # ---- rear block with the button on top, hinge plates, latches
    rear = across([(q, [G(u) for u in ((453, 585), (457, 604), (451, 619), (425, 652), (424, 668), (441, 680.5), (470, 690), (470, 710), (395, 710), (395, 585))]) for q in (-30, 30)])
    P.part("cap", along([(Z(415), track(WU + .1, Y(601.2, 457), Y(686, 457), 3)), (Z(491), track(WU + .1, Y(601.6, 491), Y(686, 491), 3))]), rear)
    z = Z(476); P.part("pin", vertical([(Y(604, 476), circ(0, z, 3.9, 18)), (Y(592, 476), circ(0, z, 3.9, 18)), (Y(590.6, 476), circ(0, z, 3.2, 18))]))
    hc = G((465, 636))
    hp = soft([(462, 606), (477, 608), (490, 616), (497, 628), (498, 646), (507, 662), (497, 677), (482, 681), (474, 680), (474, 662), (470, 657), (460, 657), (458, 664), (446, 664), (436, 652), (444, 637), (448, 620)], .8, 2, 2)
    for s in (-1, 1):
        P.part("hinge", body(hp, *side(s, WU - .5, WU + 3.4), .5))
        P.part("hinge", across(sorted([(s * (WU + 2), circ(*hc, 9.4, 18)), (s * (WU + 4.4), circ(*hc, 9.4, 18)), (s * (WU + 5.0), circ(*hc, 8.8, 18))], key=lambda t: t[0])), across(sorted([(s * (WU + 4.0), circ(*hc, 7.2, 16)), (s * (WU + 8), circ(*hc, 7.2, 16))], key=lambda t: t[0])))
        P.part("pin", across(sorted([(s * (WU + 2), circ(*hc, 6.4, 14)), (s * (WU + 5.6), circ(*hc, 6.4, 14)), (s * (WU + 6.2), circ(*hc, 5.6, 14))], key=lambda t: t[0])))
        P.part("hinge", body(pts([(500, 621), (520, 621, 3), (522, 637, 1), (574, 639, 4), (580, 649, 4), (572, 658, 3), (500, 659)], .8, 3), *side(s, WU - .5, WL + 1.3), .5))
        P.part("hinge", body(pts([(460, 663), (472, 663), (472, 679), (460, 679)], 1.4, 3), *side(s, WU - .5, WU + 2.6), .6))
        for q in ((511, 630), (511, 648), (533, 648), (563, 649)): dome(P, "hinge", G(q), 2.7, s, WL + .9, WL + 2.0, 9)
    # ---- stock: two arms of U-section, the plate between their ends
    a0, a1 = np.array(G((446, 663))), np.array(G((76, 756)))
    u = (a1 - a0) / np.linalg.norm(a1 - a0); v = np.array([-u[1], u[0]])
    v = v if v[1] > 0 else -v
    L = float(np.linalg.norm(a1 - a0))
    arm = [tuple(a0 + u * l + v * h) for l, h in ((-3, 5.6), (L * .5, 6.0), (L + 4, 6.0), (L + 7.5, 3.6), (L + 7.5, -3.6), (L + 4, -6.0), (L * .5, -6.0), (-3, -5.6), (-6, -3), (-6, 3))]
    gr = [tuple(a0 + u * l + v * h) for l, h in ((14, 4.6), (L - 13, 4.6), (L - 13, -4.6), (14, -4.6))]
    for s in (-1, 1):
        P.part("stock", body(arm, *side(s, WU + 1.4, WU + 6.2), .9, 2), across([(q, gr) for q in side(s, WU - 2, WU + 4.6)]))
        for l in (20, 27, 34, 41): dome(P, "stock", tuple(a0 + u * l + v * .4), 2.4, s, WU + 5.8, WU + 6.9, 8)
        dome(P, "pin", tuple(a1), 2.9, s, WU + 5.8, WU + 7.4, 12); dome(P, "pin", tuple(a0 + u * (L - 46)), 2.6, s, WU + 5.8, WU + 7.0, 10)
    P.part("pin", across([(-WU - 3, circ(*a1, 2.6, 12)), (WU + 3, circ(*a1, 2.6, 12))]))
    butt(P)
    # ---- grip with its screws and the diamond, guard, trigger, safety
    grip(P)
    for s in (-1, 1):
        for q in ((533, 743), (512, 823)):
            z, y = G(q); P.part("pin", across(sorted([(s * (GW - 1), circ(z, y, 6.2, 14)), (s * (GW + .5), circ(z, y, 6.2, 14)), (s * (GW + .9), circ(z, y, 5.6, 14))], key=lambda t: t[0])), across(sorted([(s * (GW + .3), circ(z, y, 1.5, 10)), (s * (GW + 3), circ(z, y, 1.5, 10))], key=lambda t: t[0])), "box(13,2,1.0) | rot(0,%d,0)" % (32 if q[1] < 800 else -30) + at(s * (GW + 1.1), y, z))
        z, y = G((522, 783)); d = [(z + 1.6, y + 13), (z + 8.0, y + 1.2), (z - 1.6, y - 13), (z - 8.0, y - 1.2)]; e = [(z + (a - z) * .68, y + (b - y) * .68) for a, b in d]
        P.part("grip", across(sorted([(s * (GW - 1), d), (s * (GW + .7), d)], key=lambda t: t[0])), across(sorted([(s * (GW + .1), e), (s * (GW + 3), e)], key=lambda t: t[0])))
    P.part("guard", strap(O.smooth(GUARD, 2), 2.0, 6.0))
    P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.2, 3.2, .8, 2))
    P.part("safe", body(pts(SAFE, .8, 2), -4.2, 4.2, .6))
    # ---- magazine well: pressed ribs and an oval, the catch behind it with its lever
    P.part("well", body(pts(WELL, .8, 2), -WH, WH, 1.6, 3), body(pts([(985, 680), (1054, 680), (1066, 800), (991, 806)], 0), -WMAG - .2, WMAG + .2, 0))
    for s in (-1, 1):
        for a, b in (((988, 694), (999, 768)), ((1046, 694), (1055, 768))):
            (z0, y0), (z1, y1) = G(a), G(b); P.part("well", across(sorted([(s * (WH - .8), [(z0 - 2.4, y0), (z0 + 2.4, y0), (z1 + 2.4, y1), (z1 - 2.4, y1)]), (s * (WH + 1.4), [(z0 - 1.3, y0), (z0 + 1.3, y0), (z1 + 1.3, y1), (z1 - 1.3, y1)])], key=lambda t: t[0])))
        z, y = G((1021, 739)); P.part("well", across(sorted([(s * (WH - 1), circ(z, y, 9.6, 18, .5, 12.0)), (s * (WH + .5), circ(z, y, 9.6, 18, .5, 12.0)), (s * (WH + .9), circ(z, y, 9.0, 18, .5, 11.4))], key=lambda t: t[0])))
        lv = soft([(941, 768), (945, 757), (955, 753), (966, 760), (981, 772), (1000, 772), (1018, 769), (1025, 774), (1022, 783), (1006, 788), (988, 792), (970, 795), (956, 791), (946, 782)], 1.2, 2, 2)
        P.part("catch", body(lv, *side(s, WH - 1.6, WH + 1.6), .7))
    P.part("well", body(pts([(1063, 776), (1069, 776), (1070, 785), (986, 795), (985, 788)], .4, 1), -WH - .9, WH + .9, .5), body(pts([(985, 680), (1054, 680), (1066, 800), (991, 806)], 0), -WMAG - .2, WMAG + .2, 0))
    P.part("catch", body(pts([(945, 690), (983, 690), (990, 775), (962, 768), (950, 752), (949, 720)], .8, 2), -10.4, 10.4, .8)); P.part("catch", body(soft([(941, 768), (945, 757), (955, 753), (966, 762), (964, 792), (956, 791), (946, 782)], 1.2, 2, 2), -WH, WH, .8))
    for s in (-1, 1): dome(P, "pin", G((967, 732)), 1.9, s, 9.8, 11.2, 10)
    # ---- rear sight: two humped cheeks, the leaf between them
    P.part("rsight", body(pts([(798, 604), (798, 597), (866, 598.6), (866, 606)], .4, 1), -10.2, 10.2, .5))
    hump = soft([(799, 601), (799, 591), (805, 588.6), (814, 588), (821, 583), (827, 577.6), (832, 576.4), (837, 578), (843, 584), (850, 589.4), (860, 590.6), (866, 594), (867, 602.6)], .5, 2, 2)
    for s in (-1, 1):
        P.part("rsight", body(hump, *side(s, 8.6, 10.6), .6)); dome(P, "pin", G((831, 590)), 1.4, s, 10.1, 11.2, 10)
    zl = Z(831); yn = line(zl); yb = Y(600, 831)
    leaf = [(-7.4, yb), (7.4, yb), (7.4, yn - 1.0), (6.2, yn), (-6.2, yn), (-7.4, yn - 1.0)]
    P.part("rsight", along([(zl - 1.1, leaf), (zl + 1.1, leaf)]), along([(zl - 3, [(-1.0, yn - 2.6), (1.0, yn - 2.6), (1.7, yn + 1), (-1.7, yn + 1)]), (zl + 3, [(-1.0, yn - 2.6), (1.0, yn - 2.6), (1.7, yn + 1), (-1.7, yn + 1)])]))
    zq = Z(853); yq = Y(598, 853); P.part("rsight", vertical([(yq - 1, circ(0, zq, 4.0, 16)), (yq + 1.2, circ(0, zq, 3.7, 16)), (yq + 2.2, circ(0, zq, 2.6, 16)), (yq + 2.6, circ(0, zq, 1.2, 16))]))
    P.part("rsight", across([(-9.0, circ(zl, yb + 2.4, 2.4, 12)), (9.0, circ(zl, yb + 2.4, 2.4, 12))]))
    # ---- front: sleeve, sight with its two ears, the loop before the muzzle
    P.part("nose", body(pts([(1459, 634.5), (1521, 636.5), (1524, 641), (1524, 668), (1520, 673), (1459, 671.8)], .6, 2), -WJ - 1.0, WJ + 1.0, 1.6, 3), turn_z([(Z(1440), 9.4), (Z(1530), 9.4)], 20, 0, AX))
    for s in (-1, 1): dome(P, "pin", G((1476, 655)), 2.6, s, WJ + .5, WJ + 1.9, 10)
    zf = Z(1482)
    P.part("fsight", body(pts([(1449, 636), (1449, 626.5), (1514, 628.5), (1514, 638)], .5, 1), -10.6, 10.6, .6))
    P.part("fsight", body(pts([(1471, 632), (1471, 613.5), (1493, 614), (1493, 632)], .5, 1), -8.7, 8.7, .4))
    for s in (-1, 1):
        P.part("fsight", curl(s), across([(-20, [(Z(1469.5), Y(630, 1482)), (Z(1494.5), Y(630, 1482)), (Z(1494.5), Y(611.5, 1482)), (Z(1469.5), Y(611.5, 1482))]), (20, [(Z(1469.5), Y(630, 1482)), (Z(1494.5), Y(630, 1482)), (Z(1494.5), Y(611.5, 1482)), (Z(1469.5), Y(611.5, 1482))])]))
        dome(P, "pin", (zf, Y(621.5, 1482)), 3.1, s, 8.2, 9.4, 12)
    P.part("fsight", vertical([(Y(616, 1482), circ(0, zf, 2.6, 12)), (Y(610, 1482), circ(0, zf, 2.4, 12)), (Y(609.8, 1482), circ(0, zf, 1.3, 12)), (line(zf) - .4, circ(0, zf, 1.0, 12)), (line(zf), circ(0, zf, .8, 12))]))
    lp = O.smooth([(1500, 672), (1520, 673.5), (1534, 678.5), (1548, 680), (1559, 674), (1567, 663), (1569.5, 652), (1566, 641), (1558, 633.5), (1546, 632), (1530, 633.5), (1512, 636)], 2)
    P.part("nose", strap(lp, 2.4, 8.6), turn_z([(Z(1555), 5.6), (Z(1590), 5.6)], 18, 0, AX))
    P.part("barrel", turn_z([(Z(1045), 9.6), (Z(1120), 9.6), (Z(1124), 6.7), (Z(1470), 6.4), (Z(1526), 6.4), (Z(1527.5), 5.6)], 24, 0, AX), turn_z([(Z(1500), 3.8), (Z(1530), 4.1)], 14, 0, AX))
    P.part("inner", turn_z([(Z(1506), 3.7), (Z(1508), 3.7)], 10, 0, AX))
    # ---- bolt (forward), handle, spring
    b0, b1 = Z(782), Z(1052)
    ts = lambda d: track(11.8 - d, AX + 11.4 - d, AX - 10.4 + d, 3.0)
    P.part("bolt", along([(b0, ts(.8)), (b0 + .8, ts(0)), (b1 - .8, ts(0)), (b1, ts(.8))]), box(b1 - 27, b1 + 3, 3, 9, AX + 3.6, AX + 30))
    hz = Z(922.5); hy = Y(653, 922)
    P.part("handle", vertical([(hy - 1.9, round_poly([(9, hz - 9.4), (38.5, hz - 9.4), (38.5, hz + 9.4), (9, hz + 9.4)], [0, 6, 6, 0], 5)), (hy - 1.5, round_poly([(9, hz - 9.8), (39, hz - 9.8), (39, hz + 9.8), (9, hz + 9.8)], [0, 6, 6, 0], 5)), (hy + 1.7, round_poly([(9, hz - 9.8), (39, hz - 9.8), (39, hz + 9.8), (9, hz + 9.8)], [0, 6, 6, 0], 5)), (hy + 2.1, round_poly([(9, hz - 9.4), (38.5, hz - 9.4), (38.5, hz + 9.4), (9, hz + 9.4)], [0, 6, 6, 0], 5))]))
    nt, z0, z1 = 20, Z(520), Z(784)
    P.part("spring", tube([(4.6 * math.cos(2 * math.pi * i / 6), Y(650, 650) + 4.6 * math.sin(2 * math.pi * i / 6), z0 + (z1 - z0) * i / (nt * 6)) for i in range(nt * 6 + 1)], .8, 3))
    # ---- magazine
    mq = O.soft(MAG, .8, 2, 2)
    P.part("mag", body(mq, -WMAG, WMAG, 1.5, 3), box(Z(990), Z(1048), -7.4, 7.4, AX - 16, 60))
    P.part("mag", body(O.soft([(977, 720), (987, 720), (996, 795), (1003, 824), (1016, 862), (1033, 901), (1053, 940), (1073, 976), (1093, 1006), (1106, 1024), (1100, 1030), (1084, 1008), (1064, 979), (1044, 943), (1024, 904), (1007, 865), (993, 826), (984, 780)], .4, 2, 2), -6.6, 6.6, .7))
    P.part("mag", body(pts([(1099, 1027), (1162, 983.5), (1167, 989), (1105, 1034)], .8, 2), -WMAG - .8, WMAG + .8, .8))
    zr = Z(1019)
    for x_ in (-3.6, 3.8):
        h = AX - 17.4 + (1.6 if x_ > 0 else 0)
        P.part("round", turn_z([(zr - 15.6, 4.2), (zr - 15.2, 4.95), (zr - 14.2, 4.95), (zr - 13.9, 4.3), (zr - 13.2, 4.3), (zr - 12.8, 4.95), (zr + 2.0, 4.85), (zr + 5.0, 4.2), (zr + 8.0, 4.2)], 14, x_, h)); P.part("round", turn_z([(zr + 7.8, 3.9), (zr + 11.0, 3.6), (zr + 14.0, 2.4), (zr + 15.6, 1.0)], 14, x_, h))
    return P.text()


def script_world(k):
    P = Script()
    tol = (.7, 1.8, 4.0, 7.5)[k]
    Q = lambda q, t=1.0: SH.simp([G(u[:2]) for u in q], tol * t)
    b = lambda q, a, c, t=1.0: across([(a, Q(q, t)), (c, Q(q, t))])
    n, m = (7, 6, 5, 3)[k], (2, 2, 2, 2)[k]
    tr = lambda X, t, bt, w, r: (Z(X), track(w, Y(t, X), Y(bt, X), r, n, m))
    sh = [SHELL[i] for i in ((0, 4, 6, 7, 9, 11), (0, 4, 7, 9, 11), (0, 4, 8, 11), (0, 4, 8, 11))[k]]
    q3 = [(-12, Z(957)), (6, Z(957)), (6, Z(1053)), (-12, Z(1053))]
    cut = [across([(-40, circ(*G((X, Yy)), r * K, 7)), (40, circ(*G((X, Yy)), r * K, 7))]) for X, Yy, r in HOLES] + [along([(Z(1170), track(WJ - 1.6, AX + 11, AX - 11, 5, 6, 2)), (Z(1470), track(WJ - 1.6, AX + 11, AX - 11, 5, 6, 2))])] if k == 0 else []
    port = [vertical([(AX + 3, [(x_, z_) for x_, z_ in ((3, Z(957)), (20, Z(957)), (20, Z(1053)), (3, Z(1053)))]), (AX + 30, [(3, Z(957)), (20, Z(957)), (20, Z(1053)), (3, Z(1053))])]), across([(6, capsule(Z(628), Z(945), Y(651.6, 786), 7.6, 3)), (40, capsule(Z(628), Z(945), Y(651.6, 786), 7.6, 3))]), along([(Z(620), track(WU - 1.8, AX + 12, AX - 12, 3, 6, 2)), (Z(1060), track(WU - 1.8, AX + 12, AX - 12, 3, 6, 2))])] if k == 0 else []
    P.part("upper", along([tr(*u) for u in sh]), *port, *cut)
    if k == 0:
        P.part("barrel", turn_z([(Z(1168), 6.7), (Z(1469), 6.5)], 8, 0, AX))
        P.part("bolt", along([(Z(782), track(11.8, AX + 11.4, AX - 10, 3, 6, 2)), (Z(1052), track(11.8, AX + 11.4, AX - 10, 3, 6, 2))]))
    if k < 3: P.part("lower", b(LOWER, -WL, WL, 1.2))
    P.part("cap", along([(Z(415), track(WU + .1, Y(601.2, 457), Y(686, 457), 2, n, 2)), (Z(491), track(WU + .1, Y(601.6, 491), Y(686, 491), 2, n, 2))]), across([(q, [G(u) for u in ((455, 585), (455, 606), (425, 652), (440, 700), (395, 710), (395, 585))]) for q in (-30, 30)]))
    if k < 2:
        z = Z(476); P.part("pin", vertical([(Y(604, 476), circ(0, z, 3.9, 8 - 2 * k)), (Y(592, 476), circ(0, z, 3.9, 8 - 2 * k))]))
        P.part("handle", box(Z(913), Z(932), 10, 38, Y(657, 922), Y(649, 922)))
    hc = G((465, 636))
    hp = [(462, 606), (480, 609), (496, 624), (498, 646), (507, 662), (497, 677), (482, 681), (446, 664), (436, 652), (448, 620)]
    if k < 3:
        for s in (-1, 1):
            P.part("hinge", b(hp, *side(s, WU - 1, WU + 3.4), 1.0))
            if k < 2: P.part("pin", across(sorted([(s * (WU + 2), circ(*hc, 7.6, 12 - 4 * k)), (s * (WU + 5.8), circ(*hc, 7.0, 12 - 4 * k))], key=lambda t: t[0])))
            if k == 0: P.part("hinge", b([(500, 621), (520, 621), (522, 637), (574, 639), (580, 649), (572, 658), (500, 659)], *side(s, WU - .5, WL + 1.2)))
    a0, a1 = np.array(G((440, 664))), np.array(G((68, 758)))
    u = (a1 - a0) / np.linalg.norm(a1 - a0); v = np.array([-u[1], u[0]]); v = v if v[1] > 0 else -v
    arm = [tuple(a0 + v * 5.8), tuple(a1 + v * 5.8), tuple(a1 - v * 5.8), tuple(a0 - v * 5.8)]
    for s in (-1, 1): P.part("stock", across([(q, arm) for q in side(s, WU + 1.4, WU + 6.0)]))
    y1, y0, yp = Y(680, 80), Y(895, 80), Y(756, 75)
    zb = lambda y: float(np.interp(y, [y0, Y(780, 70), y1], [Z(75), Z(68.5), Z(84)]))
    R = []
    for t in ((0, .07, .22, .5, .78, .93, 1.0), (0, .1, .5, .9, 1.0), (0, .12, .88, 1.0), (0, .5, 1.0))[k]:
        y = y0 + (y1 - y0) * t; w = 20.0 * (1 - abs(2 * t - 1) ** 3.2) ** .5 + 4.0; z = zb(y); d = 8.5 * (w / 21) ** 2
        R.append((y, [(-w, z + d - 1.2), (0, z - 1.2), (w, z + d - 1.2), (w, z + d + 1.4), (0, z + 1.4), (-w, z + d + 1.4)]))
    win = lambda a, c, w: along([(-440, pill(a, c, w, 4)), (-300, pill(a, c, w, 4))])
    P.part("butt", vertical(R), *([win(yp - 67, yp - 8, 12.5), win(yp + 10, yp + 32, 9.5)] if k == 0 else []))
    if k < 2:
        for s in (-1, 1): P.part("butt", b([(76, 700), (112, 708), (140, 726), (147, 748), (143, 771), (128, 786), (108, 796), (90, 818), (78, 812)], *side(s, 13, 14.8), 1.2))
    g = [G(q) for q in GRIP]; f = [(b_, a_) for a_, b_ in g]; ya, yb = min(q[1] for q in g), max(q[1] for q in g)
    P.part("grip", vertical([(ya + (yb - ya) * t, [(x_, z_) for x_, z_ in oval(*span(f, ya + (yb - ya) * t), GW * w_, (10, 8, 6, 4)[k], (3.0, 3, 3, 8)[k])]) for t, w_ in (((.004, .75), (.05, 1), (.25, 1), (.5, 1), (.62, 1), (.72, 1), (.85, 1), (.99, 1)), ((.004, .85), (.06, 1), (.55, 1), (.72, 1), (.99, 1)), ((.004, 1), (.55, 1), (.99, 1)), ((.004, 1), (.99, 1)))[k]]))
    if k < 3:
        q0 = np.array(SH.simp([G(q) for q in GUARD], tol * .6)); gg = np.gradient(q0, axis=0); nn = np.stack([-gg[:, 1], gg[:, 0]], -1) / np.linalg.norm(gg, axis=1)[:, None]
        P.part("guard", across([(x_, [tuple(a) for a in q0 + nn] + [tuple(a) for a in (q0 - nn)[::-1]]) for x_ in (-6, 6)]))
        P.part("safe", b(SAFE, -4.2, 4.2, 1.0))
    if k == 0:
        P.part("trigger", b(TRIG, -3, 3, .6))
        for s in (-1, 1):
            for q in ((533, 743), (512, 823)): z, y = G(q); P.part("pin", across(sorted([(s * (GW - 2), circ(z, y, 6.2, 8)), (s * (GW + .8), circ(z, y, 6.0, 8))], key=lambda t: t[0])))
            for q, r_, w_ in (((1073, 683.5), 3.4, WU + 1.2), ((1158, 684.5), 3.4, WU + 1.2), ((1476, 655), 2.6, WJ + 1.8), ((871, 673), 2.3, WL + .9)): z, y = G(q); P.part("pin", across(sorted([(s * 11, circ(z, y, r_, 6)), (s * w_, circ(z, y, r_, 6))], key=lambda t: t[0])))
        z = Z(1122); P.part("pin", vertical([(Y(622, 1122), circ(0, z, 3.6, 7)), (Y(614, 1122), circ(0, z, 3.4, 7))]))
    P.part("well", b(WELL, -WH, WH, .8)); 
    if k < 2: P.part("catch", b([(945, 690), (983, 690), (990, 775), (962, 768), (950, 752), (949, 720)], -10.4, 10.4, .8)); P.part("catch", b([(941, 768), (945, 757), (955, 753), (981, 772), (1018, 769), (1025, 774), (1022, 783), (988, 792), (970, 795), (956, 791), (946, 782)], -WH - 1.5, WH + 1.5, .8))
    if k < 3:
        z = Z(831)
        if k == 0:
            P.part("rsight", along([(Z(782), arch(9.0, Y(609.5, 782), Y(616, 782), 5)), (Z(797), arch(10.4, Y(601, 797), Y(616, 797), 5)), (Z(866), arch(10.4, Y(602, 866), Y(618, 866), 5)), (Z(884), arch(9.0, Y(611.5, 884), Y(618, 884), 5))]))
            for s in (-1, 1): P.part("rsight", b([(799, 604), (799, 590), (814, 588), (827, 577), (837, 577), (850, 589), (867, 592), (867, 606)], *side(s, 8.6, 10.6), .5))
            P.part("rsight", box(z - 1.2, z + 1.2, -7.4, 7.4, Y(602, 831), line(z)))
        else: P.part("rsight", b([(782, 612), (799, 590), (832, 577), (866, 591), (884, 614)], -10.4, 10.4, .4))
        P.part("nose", b([(1459, 634.5), (1522, 636.5), (1522, 673), (1459, 671.8)], -WJ - 1.0, WJ + 1.0))
        zf = Z(1482); er = [(1449, 632), (1449, 611), (1459, 597), (1470, 592.4), (1497, 593), (1509, 600), (1514, 612), (1514, 634)]
        P.part("fsight", box(Z(1449), Z(1514), -10.4, 10.4, Y(637, 1482), Y(627, 1482)))
        for s in (-1, 1): P.part("fsight", across(sorted([(s * 8.6, Q(er, .8)), (s * 10.2, Q(er, .8))], key=lambda t: t[0])))
        if k == 0: P.part("fsight", box(Z(1471), Z(1493), -8.7, 8.7, Y(630, 1482), Y(613.5, 1482))); P.part("fsight", box(zf - 1, zf + 1, -1, 1, Y(615, 1482), line(zf)))
        lp = np.array(SH.simp([G(q) for q in ((1508, 672.5), (1534, 678.5), (1548, 680), (1559, 674), (1567, 663), (1569.5, 652), (1566, 641), (1558, 633.5), (1546, 632), (1508, 636))], tol * .8)); gg = np.gradient(lp, axis=0); nn = np.stack([-gg[:, 1], gg[:, 0]], -1) / np.linalg.norm(gg, axis=1)[:, None] * 1.1
        P.part("nose", across([(x_, [tuple(a) for a in lp + nn] + [tuple(a) for a in (lp - nn)[::-1]]) for x_ in (-8.4, 8.4)]), *([turn_z([(Z(1553), 5.6), (Z(1590), 5.6)], 8, 0, AX)] if k == 0 else []))
        P.part("barrel", turn_z([(Z(1518), 6.4), (Z(1527), 6.0)], (10, 7, 5)[k], 0, AX)); 
        if k == 0: P.part("inner", turn_z([(Z(1526), 3.8), (Z(1527.4), 3.8)], 7, 0, AX))
    P.part("w_mag", b(MAG, -WMAG, WMAG, (1.0, 1.0, 1.0, 1.0)[k]))
    if k == 0: P.part("w_mag", b([(1099, 1027), (1162, 983.5), (1167, 989), (1105, 1034)], -WMAG - .8, WMAG + .8))
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("pps%s.glb" % ("" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- paint

PANEL = [(520, 705), (566, 704), (563, 722), (565, 741), (560, 752), (555, 766), (539, 833), (532, 862), (520, 861), (487, 855), (480.5, 846), (481, 836), (497, 796), (519, 728)]


def _edge(p, poly):
    """Distance of points to the border of an outline, and whether they lie inside it."""
    a = np.array(poly, float); b = np.roll(a, -1, 0)
    D, ins = np.full(len(p), 1e9), np.zeros(len(p), bool)
    for u, v in zip(a, b):
        w = v - u; t = np.clip(((p - u) @ w) / (w @ w), 0, 1)
        D = np.minimum(D, np.linalg.norm(p - u - t[:, None] * w, axis=1))
        with np.errstate(divide="ignore", invalid="ignore"):
            ins ^= ((u[1] > p[:, 1]) != (v[1] > p[:, 1])) & (p[:, 0] < (v[0] - u[0]) * (p[:, 1] - u[1]) / (v[1] - u[1] + 1e-12) + u[0])
    return D, ins


def paint(p, n, ids, names, AO, edge, noise):
    """Blue-black sheet steel, worn grey on edges and where it is handled; bare bolt and handle; stock and plate a little greyer; black plastic grip with fine chequering; pale scratches on the magazine."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    px = XT + (z - ZT) / K
    py = 645.0 + (px - 1186) * .0272 - (y - AX) / K
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / "pps.glb"))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    grp, rnd, dark = is_("grip"), is_("round"), is_("inner")
    metal = ~(grp | rnd | dark)
    d = np.full(len(p), 1.0)
    d[metal] = SF.edges(str(_HERE), mk(lambda q: q not in ("grip", "inner", "round", "spring")), p[metal], deg=24, reach=0.0014)
    d = np.where(is_("upper", "cap") & (np.abs(z - Z(490.5)) < 3.0) & (np.abs(x) < WU + .5), 1.0, d)          # receiver and rear end are one piece
    mag = is_("mag", "w_mag")
    AO = np.where(mag, np.maximum(AO, .62), AO)
    AO = np.where(is_("bolt"), np.maximum(AO, .5), AO); AO = np.where(rnd, np.maximum(AO, .72), AO)
    base = np.array([46, 47.5, 51.0])
    c = np.zeros(p.shape) + base
    for q, k in dict(upper=1.0, cap=1.0, lower=1.04, hinge=1.18, stock=1.12, butt=1.10, well=1.05, catch=1.12, guard=1.12, safe=1.22, rsight=1.0, fsight=1.04, nose=1.06, barrel=.86, spring=1.25).items():
        c[is_(q)] = base * k
    for q, v in {"pin": (72, 71.5, 70), "trigger": (62, 62, 62), "bolt": (118, 119, 119), "handle": (124, 122, 117), "mag": (44, 46, 49.5), "w_mag": (44, 46, 49.5)}.items():
        c[is_(q)] = v
    screw = is_("pin") & (y < Y(700, 520)) & (np.abs(px - 522) < 30)
    c[screw] = (52, 52, 53)
    eye = is_("cap", "rsight") & (z < Z(845)) & (n[:, 1] > .2)
    for k, nicks, wear in ((eye, .2, .85), (metal & ~eye & ~mag, .8, 1.05), (mag, .8, 1.1)):
        if k.any():
            blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.35, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .42, AO)
    # ---- blueing rubbed thin, drawn out along the gun
    k = is_("upper", "cap", "lower", "stock", "butt", "nose", "hinge", "guard", "well") & (AO > .5)
    if k.any():
        q = p[k]
        q = np.stack([q[:, 0] * .82 + q[:, 1] * .57, q[:, 1] * .82 - q[:, 0] * .57 + q[:, 2] * .05, q[:, 2] * .30 + q[:, 0] * .11], -1)
        f = noise(q, 70, 31) * .45 + noise(q * 1.07 + .013, 150, 32) * .33 + noise(q * .93 + .031, 310, 33) * .22
        t = ss(.52, .78, f) * (.20 + .10 * is_("stock", "butt", "hinge")[k]) + is_("nose")[k] * ss(Z(1500), Z(1570), z[k]) * (.12 + .3 * f)      # powder at the muzzle
        c[k] = mix(c[k], np.array([112.0, 113.0, 113.0]) * (.42 + .58 * AO[k])[:, None], np.clip(t, 0, .6)); show.rubbed(k, np.clip(t, 0, .6), AO)
    if mag.any():
        q = p[mag]
        f = noise(q, 60, 34) * .5 + noise(q * 1.1 + .02, 160, 35) * .5
        g = SF.scratches(q, n[mag], np.ones(len(q), bool), 150, 41, .004, .022, .00016) if "mag" in names else np.zeros(len(q))
        lo = ss(Y(800, 1040), Y(1000, 1120), y[mag])                                                       # most of them where it is gripped and set down
        t = ss(.45, .8, f) * .10 + np.clip(g, 0, 1) * (.18 + .34 * lo) * (np.abs(n[mag][:, 0]) > .8)
        c[mag] = mix(c[mag], np.array([124.0, 126.0, 126.0]) * (.45 + .55 * AO[mag])[:, None], np.clip(t, 0, .6)); show.rubbed(mag, np.clip(t, 0, .6), AO)
    k = is_("bolt"); c[k] *= (.88 + .18 * noise(p[k] * (1, 1, .1), 900, 36))[:, None]
    k = is_("handle")
    if k.any():
        f = noise(p[k], 420, 37) * .6 + noise(p[k] * 1.1, 900, 38) * .4
        c[k] = mix(c[k], np.array([74.0, 62.0, 52.0]), ss(.60, .74, f) * .55); show.dull(k, 1 - .6 * ss(.60, .74, f))                               # specks of rust
    if rnd.any():
        zr = Z(1019)
        b = np.where((z[rnd] > zr + 8.0)[:, None], np.array([150.0, 96.0, 64.0]), np.array([168.0, 134.0, 70.0]))
        c[rnd] = b * (.8 + .3 * noise(p[rnd], 130, 3))[:, None] * (.45 + .55 * AO[rnd])[:, None] + (SF._studio_spec(n[rnd], np.full(int(rnd.sum()), .3)) * 58 * AO[rnd])[:, None]
        show.brass(rnd, b, p, AO, noise)
    # ---- grip: black plastic, plain border, chequered field, screws in smooth rings
    if grp.any():
        P, N, a = p[grp], n[grp], AO[grp]
        g = np.array([27.0, 27.5, 29.0]) * (.55 + .45 * a)[:, None] * (.9 + .2 * noise(P, 90, 50))[:, None]
        g += (SF._studio_spec(N, np.full(len(P), .30)) * 62 * a)[:, None]
        u = np.stack([px[grp], py[grp]], -1)
        D, ins = _edge(u, PANEL)
        D = D * K
        flat = np.abs(N[:, 0]) > .55
        q = np.minimum(np.hypot(u[:, 0] - 533, u[:, 1] - 743), np.hypot(u[:, 0] - 512, u[:, 1] - 823)) * K      # smooth ring round the screws
        dia = (np.abs(u[:, 0] - 522 - (783 - u[:, 1]) * .26) * K / 8.0 + np.abs(u[:, 1] - 783) * K / 13.6)      # and the diamond
        field = flat & ins & (D > .9) & (q > 8.2) & (dia > 1.12)
        w1, w2 = (u[:, 0] * .80 + u[:, 1] * .60) * K / 2.3, (u[:, 0] * .72 - u[:, 1] * .69) * K / 2.3
        f1, f2 = np.abs(w1 - np.round(w1)), np.abs(w2 - np.round(w2))
        gr = 1 - ss(.08, .22, np.minimum(f1, f2)); top = ss(.24, .42, np.minimum(f1, f2))
        g[field] = (g * (1 - .52 * gr[:, None]) + 15 * top[:, None])[field]
        rim = flat & (((D < .9) & ((D < .5) | ins)) | (np.abs(q - 7.6) < .5) | (np.abs(dia - 1.06) < .05)) & (ins | (D < .5))
        g[rim] = g[rim] * .7 + 34
        g[flat & (dia < .62)] *= .72
        g = mix(g, np.array([82.0, 80.0, 77.0]), ss(.0011, .0002, edge[grp]) * .30 if edge is not None and len(np.atleast_1d(edge)) == len(p) else np.zeros(len(P)))
        z0, y0 = Z(522), Y(783, 522)
        i = flat & (dia < .7)
        if i.any():
            zz = z[grp][i]; U = np.where(P[i][:, 0] > 0, (zz - z0) / 5.4 + .5, .5 - (zz - z0) / 5.4)
            t = SF.stamp("C", U, (y0 + 3.4 - y[grp][i]) / 6.8, 5.4 / 6.8, None)
            g[i] = mix(g[i], np.array([104.0, 102.0, 98.0]) * np.ones((int(i.sum()), 1)), t * .8)
        c[grp] = g
        show.tell(grp, .15 * a ** .8, .38 + .10 * (noise(P, 90, 50) - .5), np.where(field, .22 * gr, np.where(flat & (dia < .62), .10, 0)))
    show.hole(c, dark, (10, 10, 11))
    # ---- farther levels have no openings: dark places instead (the nearest one has real ones)
    if "w_mag" in names:
        r = np.hypot(x, y - AX)
        k = is_("upper") & (np.abs(n[:, 0]) > .3) & (np.abs(x) > 11)
        for X, Yy, r_ in HOLES:
            z0, y0 = G((X, Yy)); show.hole(c, k & (np.hypot(z - z0, y - y0) < r_ * K), (15, 15, 17))
        for X, r_ in HOLES_TOP:
            show.hole(c, is_("upper") & (n[:, 1] > .4) & (y > AX + 8) & (np.hypot(z - Z(X), x) < r_ * K), (15, 15, 17))
        out = is_("upper") & (x > 0) & (np.abs(x) + (y - AX) > 12)
        show.hole(c, out & (px > 632) & (px < 943) & (np.abs(y - Y(651.6, 786)) < 3.0) & (x > 12.5), (18, 18, 20))
        c[out & (px > 957) & (px < 1053) & (y > AX + 4) & (x > 4)] = np.array([112, 113, 113])
    # ---- stamps
    def mark(s, U, V, ratio, where, k_=.7, col=(150, 150, 147)):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            t = SF.stamp(s, U[i], V[i], ratio, None) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t)
            show.deeper(i, .12 * t)
    top = is_("upper") & (n[:, 1] > .5)
    zf = Z(957) - 2.4
    for s, a, h, w in (("C", 0, 11, 8.0), ("1945 г", 13.4, 5.4, 15.0), ("ПК", 23.6, 4.8, 6.6), ("318", 34.0, 5.0, 11.0)):
        mark(s, x / w + .5, (zf - a - z) / h, w / h, top, .62)
    h = is_("handle") & (n[:, 1] > .8)
    mark("ПК 318", (x - 17) / 17, (Z(922.5) + 2.4 - z) / 4.8, 17 / 4.8, h, .8, (52, 50, 47))
    return np.clip(c, 0, 255)
