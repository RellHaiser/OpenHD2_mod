"""mp44.py : MP 44 (StG 44), made new from a photos 2026-12-28, at real size (940 mm, as the game's is).
Drawn in the pixels of left_level_white.png (left side, muzzle to the left, 0.5162 mm a pixel, level): G(X, Y). Details: left_white.png (stampings), mp44nl_03 to 05 (ejection port with its cover, top with
sight and cocking handle), awm_1 (right side). Millimetres, x right, y up, z to the muzzle, bore at y = AX. Trigger, magazine and muzzle lie where the game's do; the cocking handle lies 48 mm further forward, as the real one does: mp44_clips.py moves the hand.
The sights stand on the line of the game's aiming eye (0.3 degrees down): within 2 mm of the photo. The port's cover is open, as after the first shot. Grip 26 mm wide for the game's hand."""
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
from outline import body, both, pts, soft
from solids import box, capsule, curve, dome, oval, side, spaced, strap

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.2, "fsight": 1.5, "upper": 1.2, "saddle": 1.4, "cover": .9, "block": 1.0, "lower": .85, "guard": .75, "hguard": 1.0, "gblock": .7, "barrel": .55, "rod": .6, "nut": .6, "cap": .9, "wood_butt": .4, "bplate": .3, "grip": .75, "mag": .62, "round": .8,
         "bolt": 1.0, "handle": 1.4, "trigger": .9, "pin": .9, "lever": 1.0}
GAIN = (1.1, 1.35)
CREASE = {"wood_butt": 32}

K, AX = .5162, 75.0
Z = lambda X: 70 + (1205 - X) * K
G = lambda q: (Z(q[0]), AX + (672 - q[1]) * K)
Y = lambda Yy, X=0: G((X, Yy))[1]
O.setup(G, Z, Y)
line = lambda z: 141.5 - .0052 * z                                       # height of the line of sight at z
TRAVEL = 112.0                                                           # the bolt's way in the game's clips
WR, WB, WL, WGR = 16.3, 18.0, 16.2, 13.0                                 # half widths: tube, magazine housing, lower receiver, grip
HAND = (Z(1011), Y(613.5))                                               # cocking handle
PIN = G((1212, 766))
TRIG = [(1199, 772), (1219, 772), (1220, 790), (1218, 806), (1212, 821), (1205, 835), (1200, 832.5), (1205.5, 820), (1208.5, 806), (1206, 792)]


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (_to_fpv, {"w_44mp": None, "mag1": ["w_mag"]})}

TUBE = [(0, 73), (15.6, 73), (WR, 74.5), (WR, 83), (15.2, 85.5), (13.2, 88), (13.0, 90.5), (15.0, 93.5), (16.1, 98), (WR, 102), (15.6, 106.5), (13.6, 110.8), (10.4, 114.2), (6, 116.6), (0, 117.4)]
HG = [(0, 64.6), (9, 65), (13.5, 66.6), (16.5, 70), (17.4, 74.5), (17, 79), (17.6, 83), (17.8, 88), (17, 93.5), (15, 97), (13.6, 100), (12.8, 104), (10, 108), (5.6, 110.3), (0, 110.8)]
GAS = [(0, 65.5), (6, 66.8), (9.4, 70), (10.6, 75), (10, 81), (9.4, 87), (10.8, 93), (11.4, 98), (10.6, 103.5), (7.6, 107.8), (3.6, 110.2), (0, 110.7)]
BLOCK = [(807, 658), (807, 709), (820, 712.5), (888, 712.5, 4), (904, 723, 4), (914, 742, 4), (914, 783), (1022, 783), (1036, 789, 3), (1046, 797, 4), (1062, 803, 5), (1080, 799, 4), (1099, 744, 3), (1099, 658)]
PANEL = [(1101, 674), (1356, 674), (1356, 711, 2), (1341, 718, 4), (1332, 731, 4), (1331, 746), (1229, 746, 2), (1213, 766, 3), (1200, 770, 3), (1116, 770, 5), (1101, 757, 3)]
WEB = [(1080, 745), (1080, 799), (1100, 802), (1115, 804), (1124, 808), (1133, 806), (1138, 799), (1146, 787), (1166, 775.5), (1208, 775.5), (1238, 781), (1238, 745)]
BOW = [(1112, 800), (1124, 805), (1133, 818), (1140, 834), (1153, 847), (1172, 853), (1194, 854), (1216, 853), (1237, 846), (1251, 833), (1262, 822)]
BOWL = [(1080, 745), (1080, 802), (1105, 803.5), (1118, 806), (1126, 813), (1133, 827), (1142, 842), (1155, 852), (1170, 857.5), (1190, 859), (1218, 859), (1232, 855), (1245, 846), (1256, 839), (1268, 836.5), (1281, 839), (1296, 852), (1320, 800), (1320, 746)]
OPEN = [(1138, 812), (1140, 799), (1146, 788), (1156, 780), (1170, 775.5), (1214, 775.5), (1232, 779), (1245, 789), (1253, 801), (1255.5, 815), (1251.5, 830), (1241, 841), (1225, 847), (1170, 847), (1155, 841), (1144, 829)]
HEEL = [(1890, 655.6), (1900, 657.6), (1908, 664), (1914, 673.6), (1916.5, 684), (1914, 695), (1906.5, 704), (1903, 720), (1900.5, 740), (1898.4, 770), (1897, 800), (1898, 822), (1902, 843), (1901, 858), (1895, 871), (1885, 880), (1872, 884.4), (1858, 883)]          # rear edge of the butt
CHEEK = [(1229, 744), (1331, 744), (1335, 765, 4), (1350, 787), (1310, 800), (1284, 816), (1266, 827, 3), (1257, 806, 6), (1250, 791, 6), (1238, 779, 6), (1226, 768, 3)]
FRAME = [(1272, 833), (1291, 851, 4), (1339, 921, 6), (1344, 938, 4), (1354, 949, 5), (1368, 948, 5), (1410, 930, 6), (1426, 918, 6), (1430, 904, 6), (1420, 885, 8), (1337, 770, 2), (1322, 768), (1296, 800)]
PANELS = [(1280, 813, 1.5), (1299, 795, 4), (1310, 778, 3), (1319, 773, 3), (1340, 773, 3), (1352, 786, 4), (1421, 888, 4), (1424, 905, 4), (1414, 919, 4), (1362, 939, 4), (1351, 931, 3), (1344, 918, 3)]
CAP_T, CAP_B = 118.4, 49.4
BT = curve([(X, Y(y)) for X, y in ((1478, 590), (1500, 590), (1518, 593.5), (1535, 601), (1558, 616), (1580, 626), (1620, 636), (1680, 640), (1748, 639.5), (1800, 647), (1860, 654), (1888, 656.5), (1899, 662), (1905, 672), (1907, 684))])
BB = curve([(X, Y(y)) for X, y in ((1478, 717), (1500, 717), (1518, 719.5), (1545, 731), (1600, 760), (1700, 808), (1800, 857), (1836, 872.4), (1852, 880), (1868, 884), (1882, 878), (1892, 862), (1896, 845), (1907, 800))])
BW = curve([(1478, 16.6), (1510, 16.2), (1560, 15.6), (1640, 16.8), (1760, 18.4), (1880, 19.0), (1907, 18.0)])
MF = curve([(Y(y), Z(X)) for X, y in ((919, 760), (919, 800), (917, 850), (910, 910), (898, 970), (880, 1030), (858, 1090), (841, 1132))])          # front edge of the magazine by height
MR = curve([(Y(y), Z(X)) for X, y in ((1022, 760), (1022, 800), (1020, 850), (1013, 915), (1000, 985), (980, 1055), (955, 1118), (932, 1172))])


# --------------------------------------------------------------------------- parts

def half_at(H, k, dy=None):
    """Half section narrowed by k; dy moves its lower part down."""
    return both([(x * k, y + (dy * max(0.0, min(1.0, (82 - y) / 17)) if dy else 0)) for x, y in H])


def rib(P, name, X0, X1, y, h, x0, x1, sides=(-1, 1)):
    for s in sides:
        P.part(name, body(capsule(*sorted((Z(X0), Z(X1))), Y(y), h * K, 5), *side(s, x0, x1), .35))


def upper(P):
    a, b = Z(1358), Z(805)
    bore = turn_z([(Z(1350), 11.0), (Z(868), 11.0)], 30, 0, 103.6)
    port = [box(Z(1041), Z(915), 8, 24, Y(655), 103.4)]
    P.part("upper", along([(a, both(TUBE)), (b - .8, both(TUBE)), (b, half_at(TUBE, .96))]), bore, box(Z(1349), Z(984), -24, -8, 102.0, 108.2), *port)
    P.part("inner", turn_z([(Z(1350), 5.2), (Z(1085), 5.2)], 16, 0, 103.6)); P.part("inner", box(Z(1040), Z(918), -9, 9, 76, 88))
    # bolt carrier behind the slot and the port, handle
    P.part("bolt", turn_z([(Z(1081), 9.6), (Z(1080), 10.4), (Z(900), 10.4)], 30, 0, 103.6), box(Z(1006), Z(916), 3, 20, 80, 98))
    P.part("bolt", turn_z([(Z(1036), 8.6), (Z(1034), 9.4), (Z(968), 9.4), (Z(966), 8.0), (Z(958), 7.4)], 30, 2.2, 94.6), box(Z(1000), Z(950), 9.2, 14, 96.4, 99.6)); P.part("bolt", body([(Z(1012), 94.4), (Z(964), 94.4), (Z(956), 97.0), (Z(962), 99.0), (Z(1012), 98.2)], 9.6, 12.2, .4)); P.part("bolt", turn_z([(Z(1004), 6.4), (Z(918), 6.4)], 22, 1.5, 95)); P.part("bolt", box(Z(958), Z(948), 6, 9.4, 93, 98))
    z, y = HAND
    P.part("handle", across([(-39.0, circ(z, y, 6.4, 26)), (-38.2, circ(z, y, 7.4, 26)), (-35.4, circ(z, y, 7.4, 26)), (-34.4, circ(z, y, 6.2, 26)), (-32, circ(z, y, 5.4, 26)), (-20, circ(z, y, 5.0, 26)), (-18.4, circ(z, y, 5.0, 26)), (-9, circ(z, y, 3.0, 26))]), across([(-41, circ(z, y, 3.9, 20)), (-35, circ(z, y, 3.6, 20))]))
    P.part("handle", box(Z(1035), Z(1000), -15.0, -9.6, 102.6, 107.6))
    # saddle over the tube, hump of the sight, cover of the port with its hinge
    sad = [(0, 109), (16.6, 106.4), (17.3, 107.4), (15.6, 111.8), (11.4, 115.8), (6.6, 118.2), (0, 118.9)]
    P.part("saddle", along([(Z(1095), half_at(sad, .98)), (Z(1094), both(sad)), (Z(842), both(sad)), (Z(840), half_at(sad, .98))]))
    P.part("saddle", body(pts([(852, 604), (866, 573, 3), (869, 571.5), (984, 571.5), (987, 573, 3), (1001, 604)]), -10.4, 10.4, 1.4, 3))
    for X in (846, 1084): P.part("pin", vertical([(117, circ(0, Z(X), 2.6, 14)), (119.4, circ(0, Z(X), 2.6, 14)), (120, circ(0, Z(X), 1.8, 14))]))
    P.part("cover", along([(Z(1040), q := [(16.4, 104.2), (17.8, 103.8), (21.6, 109), (21.4, 116), (19.4, 124.6), (18.0, 124.2), (20.0, 115.8), (20.2, 109.6)]), (Z(916), q)]))
    P.part("cover", along([(Z(1028), q := [(20.6, 111.4), (22.6, 112.4), (22.2, 119.2), (20.0, 120.8)]), (Z(928), q)])); P.part("pin", turn_z([(Z(1062), 1.3), (Z(1061), 1.9), (Z(904), 1.9), (Z(903), 1.3)], 14, 17.4, 104.6))
    for X in (994, 960): P.part("pin", turn_z([(Z(X) - 3, 2.6), (Z(X) + 3, 2.6)], 14, 17.4, 104.6))
    # small rib along the tube's foot
    rib(P, "upper", 1112, 1348, 663, 14, WR - .3, WR + .7)


def sights(P):
    for s in (-1, 1): P.part("rsight", body(pts([(868, 569), (868, 556, 2), (874, 548, 3), (884, 545.5, 3), (894, 549, 3), (900, 559, 2), (985, 561), (985, 569)]), *side(s, 7.2, 9.4), .4))
    P.part("rsight", body(pts([(869, 566), (985, 566), (985, 571), (869, 571)]), -9.2, 9.2, .4)); P.part("pin", across([(-10.2, circ(*G((884, 553)), 1.6, 14)), (10.2, circ(*G((884, 553)), 1.6, 14))]))
    P.part("rsight", body(pts([(882, 549.5), (984, 553.0), (985, 557), (882, 557.5)]), -6.7, 6.7, .4))
    z, y = G((966, 551.5))
    kn = lambda r: [((r - (.35 if j % 2 else 0)) * math.cos(math.pi * j / 18) + z, (r - (.35 if j % 2 else 0)) * math.sin(math.pi * j / 18) + y) for j in range(36)]
    for s in (-1, 1): P.part("rsight", across(sorted([(s * 6.5, circ(z, y, 4.4, 36)), (s * 9.0, circ(z, y, 4.4, 36)), (s * 9.2, kn(5.6)), (s * 13.4, kn(5.6)), (s * 14.0, kn(4.8))])))
    zn = Z(985); h = line(zn)
    P.part("rsight", along([(zn - 1.0, q := [(-7.0, h - 7), (7.0, h - 7), (7.0, h - .8), (6.2, h), (-6.2, h), (-7.0, h - .8)]), (zn + 1.0, q)]), along([(zn - 3, q := [(0, h - 3.2), (2.2, h + .6), (-2.2, h + .6)]), (zn + 3, q)]))
    # front: tower, hood, post
    P.part("fsight", body(pts([(118, 654), (118, 579), (150, 579), (166, 632), (174, 654)]), -5.4, 5.4, .7), *[across([(side(s, 3.0, 9)[0], q := pts([(123, 586), (145, 586), (157, 641), (123, 641)], 1.0)), (side(s, 3.0, 9)[1], q)]) for s in (-1, 1)])
    c = 134.6
    P.part("fsight", turn_z([(Z(156), 11.0), (Z(155), 11.7), (Z(112), 11.7), (Z(111), 11.0)], 38, 0, c), turn_z([(Z(160), 10.2), (Z(105), 10.2)], 34, 0, c)); P.part("fsight", box(Z(155), Z(112), -5.4, 5.4, 122, 125.2))
    zf = Z(134); P.part("fsight", body([(zf - 5, 124), (zf + 5, 124), (zf + 3.6, 128), (zf - 3.6, 128)], -2.2, 2.2, .3)); P.part("fsight", body([(zf - 2.6, 127), (zf + 2.6, 127), (zf + 1.6, line(zf)), (zf - 1.6, line(zf))], -1.05, 1.05, .12))
    P.part("fsight", turn_z([(Z(177), 9.6), (Z(176), 10.4), (Z(128), 10.4), (Z(127), 9.6)], 34, 0, AX)); P.part("fsight", body(pts([(127, 662), (127, 648), (174, 650), (174, 662)]), -7.2, 7.2, .8)); dome(P, "pin", G((160, 652)), 2.2, -1, 7.0, 8.2, 9); dome(P, "pin", G((160, 652)), 2.2, 1, 7.0, 8.2, 9)


def front(P):
    zt = Z(86)
    P.part("barrel", turn_z([(230, 8.6), (Z(268), 8.6), (Z(267), 8.0), (Z(110), 8.0), (Z(88), 7.2), (zt - .4, 6.2)], 34, 0, AX), turn_z([(zt - 40, 4.0), (zt - 1.4, 4.0), (zt + 1, 5.2)], 22, 0, AX))
    star = lambda r, d=.8: [((r - (d if j % 4 in (2, 3) else 0)) * math.cos(math.pi * j / 32 * 1.0), AX + (r - (d if j % 4 in (2, 3) else 0)) * math.sin(math.pi * j / 32)) for j in range(64)]
    P.part("nut", along([(Z(118), star(8.6)), (Z(117), star(9.6)), (Z(107), star(9.6)), (Z(106), star(8.4)), (Z(103), star(8.4)), (Z(102), star(9.6)), (Z(90), star(9.6)), (Z(88), star(8.8))]), turn_z([(Z(125), 7.0), (Z(80), 7.0)], 24, 0, AX))
    # gas block with its opening, gas plug with the cleaning rod's ball
    P.part("gblock", along([(Z(447), both(GAS)), (Z(374), both(GAS)), (Z(372), half_at(GAS, .93))]), across([(-30, q := capsule(Z(434), Z(390), Y(646), 20 * K, 7)), (30, q)]))
    P.part("inner", box(Z(437), Z(387), -5.6, 5.6, Y(657), Y(635))); P.part("rod", turn_z([(Z(428), 1.6), (Z(396), 1.6)], 12, -6.0, Y(646)))
    for s in (-1, 1): P.part("gblock", body(capsule(Z(438), Z(386), Y(646), 27 * K, 7), *side(s, 8.6, 11.4), .7, 2), across([(-30, q := capsule(Z(434), Z(390), Y(646), 20 * K, 7)), (30, q)]))
    ring = round_poly([(Z(403), AX + 25), (Z(428), AX + 25), (Z(428), AX - 5), (Z(403), AX - 5)], 3.6, 4); P.part("rod", tube([(14.2, y, z) for z, y in [(Z(403), AX + 11)] + ring + [(Z(403), AX + 9)]], 1.6, 8))
    P.part("gblock", vertical([(AX + 4, circ(12.8, Z(402), 3.0, 16)), (AX + 17, circ(12.8, Z(402), 3.0, 16))])); P.part("gblock", box(Z(405), Z(396), 9, 12.6, AX + 5, AX + 16))
    y = Y(622); P.part("rod", turn_z([(Z(374), 6.6), (Z(354), 6.6), (Z(352), 5.6), (Z(350), 3.0), (Z(284), 2.7), (Z(281.5), 3.4), (Z(278), 4.2), (Z(273), 4.2), (Z(269.5), 3.0), (Z(268), 1.2)], 22, 0, y))
    for s in (-1, 1): dome(P, "pin", G((443, 652)), 1.8, s, 9.6, 11.0, 9); dome(P, "pin", G((383, 652)), 1.6, s, 9.6, 11.0, 9)
    # handguard of sheet steel
    L = [(449, .78, 0), (452, .84, 0), (470, .92, 0), (500, 1.0, 0), (620, 1.0, 0), (735, 1.0, .5), (765, 1.0, -3), (785, 1.0, -7.5), (797, 1.015, -10), (806, 1.02, -10.4)]
    slots = [box(Z(b), Z(a), -3.6, 3.6, 108.4, 120) for a, b in ((516, 576), (592, 656), (684, 790))] + [box(Z(b), Z(a), -14, 14, Y(615), 112.5) for a, b in ((572, 592), (662, 682))]
    holes = [across([(side(s, 13.5, 24)[0], circ(*G((X, 681)), 2.3, 14)), (side(s, 13.5, 24)[1], circ(*G((X, 681)), 2.3, 14))]) for X in (540, 590, 640, 690) for s in (-1, 1)]
    P.part("hguard", along([(Z(X), half_at(HG, k, dy)) for X, k, dy in L]), *slots, *holes); P.part("inner", turn_z([(Z(800), 9.6), (Z(500), 9.6)], 20, 0, 98.6))
    rib(P, "hguard", 502, 748, 668.5, 13, 16.6, 18.4); rib(P, "hguard", 472, 800, 639, 8, 17.0, 18.5)
    for s in (-1, 1): dome(P, "pin", G((488, 611)), 2.2, s, 11.4, 13.2, 9)


def housing(P):
    q = pts(BLOCK, 1.0)
    P.part("block", body(q, -WB, WB, .7, 2), box(Z(1023), Z(916), -12.7, 12.7, -40, 60)); P.part("inner", box(Z(1022), Z(917), -12.6, 12.6, 46, 58))
    P.part("block", body(pts([(918, 766), (906, 783.5), (918, 783.5)]), -14, 14, .3))
    P.part("inner", box(Z(1112), Z(1088), -14, 14, Y(748), Y(673)))
    led = pts([(807, 659), (1098, 659), (1098, 735, 1), (924, 735, 3), (914, 730, 3), (904, 715, 4), (888, 709.5, 3), (807, 709)])
    for s in (-1, 1): P.part("block", body(led, *side(s, WB - .4, WB + 1.0), .55, 2), across([(side(s, WB - .1, WB + 5)[0], q := circ(*G((1061, 701)), 4.6, 24)), (side(s, WB - .1, WB + 5)[1], q)]))
    rib(P, "block", 893, 1090, 676, 9, WB + .6, WB + 1.9); rib(P, "block", 928, 1049, 702, 15, WB + .6, WB + 1.8); rib(P, "block", 923, 990, 750, 9, WB - .4, WB + .9, (-1,)); rib(P, "block", 926, 971, 750, 9, WB - .4, WB + .9, (1,)); rib(P, "block", 920, 1012, 773, 9, WB - .4, WB + .9)
    for X in (822.5, 855.5):
        for s in (-1, 1): P.part("block", body([(Z(X) - 2.6, Y(661)), (Z(X) + 2.6, Y(661)), (Z(X) + 2.2, Y(692)), (Z(X), Y(699)), (Z(X) - 2.2, Y(692))], *side(s, WB + .4, WB + 2.0), .4))
    P.part("block", body(pts([(978, 741), (1060, 741, 4), (1060, 765, 4), (978, 765)], 1.0), WB - .4, WB + 1.1, .4)); dome(P, "pin", G((1050, 753)), 4.2, 1, WB + .8, WB + 2.4, 18)
    # magazine catch at the left, hinge pin, rivets
    z, y = G((1050, 756))
    P.part("pin", across([(-24.0, circ(z, y, 6.6, 30)), (-23.4, circ(z, y, 8.2, 30)), (-22.6, circ(z, y, 8.4, 30)), (-22.4, circ(z, y, 9.4, 30)), (-17, circ(z, y, 9.4, 30))]), *[across([(-25, circ(z, y, r + .5, 26)), (-23.5, circ(z, y, r + .5, 26))]) for r in (2.2,)])
    z, y = G((1064, 788)); P.part("pin", across([(-19.6, circ(z, y, 4.4, 22)), (-19.0, circ(z, y, 5.0, 22)), (19.0, circ(z, y, 5.0, 22)), (19.6, circ(z, y, 4.4, 22))]), across([(-24, circ(z, y, 3.0, 16)), (-18.4, circ(z, y, 3.0, 16))]))
    for X, Yy, r in ((876, 688, 3.6), (1040, 720, 2.4), (1075, 720, 2.4)):
        for s in (-1, 1): dome(P, "pin", G((X, Yy)), r, s, WB + .5, WB + 2.0, 12)


def lower(P):
    P.part("lower", body(pts(PANEL, 1.0), -WL, WL, 1.4, 3)); P.part("guard", body([G(q) for q in BOWL], -7.2, 7.2, 1.0, 2), across([(-30, q := [G(u) for u in O.CA.smooth(OPEN + OPEN[:1], 3)[:-1]]), (30, q)])); P.part("lower", body(pts(CHEEK, .8, 3), -12.6, 12.6, .6)); P.part("guard", body(pts(FRAME, 0, 4), -10.4, 10.4, .5))
    for s in (-1, 1): P.part("grip", body(pts(PANELS, 2, 4), *side(s, 9.4, WGR), 1.6 if s > 0 else .2, 3, .2 if s > 0 else 1.6)); dome(P, "pin", G((1351, 858)), 3.4, s, WGR - .6, WGR + .5, 18)
    for X0, X1, y in ((1187, 1256, 688), (1275, 1345, 688), (1187, 1272, 709), (1187, 1213, 729), (1245, 1279, 729), (1308, 1327, 729)): rib(P, "lower", X0, X1, y, 7.5, WL - .4, WL + .7)
    P.part("lower", body(pts([(1111, 684), (1177, 684), (1177, 719), (1111, 719)], 2.2, 4), -WL - 2.6, -WL + .5, .9, 2)); P.part("lower", body(pts([(1140, 716), (1179, 716), (1179, 737), (1166, 744), (1154, 739), (1147, 727)], 2, 3), -WL - 1.4, -WL + .5, .5)); P.part("lower", body(pts([(1111, 684), (1160, 684), (1160, 712), (1111, 712)], 2.2, 4), WL - .5, WL + 1.6, .7, 2))
    for X, Yy, r in ((1129, 731, 2.6), (1227, 737, 2.4), (1202, 753, 3.2), (1147, 754, 2.0), (1182, 753, 1.8), (1322, 707, 2.6)):
        for s in (-1, 1): dome(P, "pin", G((X, Yy)), r, s, WL - .3, WL + .9, 9)
    z, y = G((1291, 711)); P.part("pin", across([(-19.4, circ(z, y, 6.0, 26)), (-18.8, circ(z, y, 6.7, 26)), (17.4, circ(z, y, 6.7, 26)), (18.0, circ(z, y, 6.0, 26))]))
    z, y = G((1248, 757)); P.part("lever", across([(-17.0, circ(z, y, 3.6, 20)), (-16.4, circ(z, y, 4.4, 20)), (-11, circ(z, y, 4.4, 20))])); P.part("lever", body(pts([(1242, 755, 2), (1251, 749, 2), (1260, 757, 2), (1286, 791, 2), (1283, 802, 2), (1273, 801, 2)], 1.5, 3), -15.8, -13.0, .5))
    P.part("trigger", body(soft(TRIG, .4, 2, 2), -3.4, 3.4, .5, 2))


BTP = lambda X: 672 - (BT(X) - AX) / K                                   # upper edge of the butt in the photo's rows


def rear(P):
    s = lambda X, g=0.0: (Z(X), oval(CAP_T + g, CAP_B - g, 17.0 + g, 44, 3.0, 0, 5.0))
    groove = [across([(side(q, 15.4, 30)[0], g := [(Z(1432), Y(648)), (Z(1355), Y(648)), (Z(1355), Y(638)), (Z(1432), Y(638))]), (side(q, 15.4, 30)[1], g)]) for q in (-1, 1)]
    P.part("cap", along([s(1481, -.6), s(1480), s(1357), s(1356, -.6)]), *groove, box(Z(1384), Z(1350), -30, 30, 40, Y(716)))
    P.part("cap", along([s(1479, .2), s(1478, 1.0), s(1448, 1.0), s(1447, .2)]))
    z, y = G((1403, 698)); P.part("pin", across([(-20.0, circ(z, y, 4.4, 22)), (-19.2, circ(z, y, 5.2, 22)), (19.2, circ(z, y, 5.2, 22)), (20.0, circ(z, y, 4.4, 22))]), "box(12,3,1.2) | rot(0,20,0)" + at(-20.6, y, z))
    C = [1479, 1500, 1516, 1530, 1545, 1560, 1580, 1610, 1650, 1700, 1745, 1790, 1830, 1848, 1862]
    e_ = lambda X: 2.7 + 2.0 * min(1.0, max(0.0, (X - 1700) / 70))
    f = lambda X, k=0.0: (Z(X), oval(BT(min(X, 1890)) - k, BB(min(X, 1862)) + k, BW(X if X < 1880 else 1880) - k, 44, e_(X), .05))
    rear_ = lambda d=0.0: [(1846, 940)] + [(X + d, y) for X, y in HEEL[::-1]] + [(1890, 640), (1960, 640), (1960, 940)]
    cut = across([(-40, q := pts([(1702, 725), (1770, 731.5), (1786, 737, 3), (1798, 749, 3), (1802, 764, 3), (1797, 781, 3), (1785, 793, 3), (1766, 797), (1700, 788)], 0, 4)), (-10.5, q)])
    slot = across([(-40, q := pts([(1755, 738, 3), (1769, 740, 3), (1764, 790, 3), (1750, 788, 3)], 0, 3)), (40, q)])
    P.part("wood_butt", along([f(X) for X in C] + [f(1888), f(1925)]), across([(-40, q := pts(rear_())), (40, q)]), cut, slot)
    P.part("bplate", along([f(X, -1.0) for X in (1762, 1800, 1840, 1888)]), across([(-40, q := pts([(1700, BTP(1762) + 5.2), (1762, BTP(1762) + 5.2), (1888, BTP(1888) + 5.2), (1960, BTP(1888) + 6), (1960, 1000), (1700, 1000)])), (40, q)]))
    P.part("pin", vertical([(BT(1782) - 1, circ(0, Z(1780), 5.0, 22)), (BT(1782) + 1.6, circ(0, Z(1780), 5.0, 22)), (BT(1782) + 2.4, circ(0, Z(1780), 3.4, 22))]), box(Z(1780) - 6, Z(1780) + 6, -.6, .6, BT(1782) + 1.4, BT(1782) + 9))
    w = [np.array(G(q)) for q in O.CA.smooth([(1872, 652.8)] + HEEL + [(1840, 875), (1806, 860.6)], 3)]; P.part("bplate", strap([tuple(q) for q in w], 2.0, 11.0))
    t = [q for q in w if Y(818) < q[1] < Y(708)]; L_ = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(t, t[1:])])]
    for i in range(15):
        u = L_[-1] * (i + .5) / 15; z, y = (np.interp(u, L_, [q[j] for q in t]) for j in (0, 1)); P.part("bplate", box(z - 1.9, z, -10.6, 10.6, y - 1.0, y + 1.0))




def magazine(P):
    top = 58.0; H = [Y(1130) + (Y(790) - Y(1130)) * t for t in np.linspace(0, 1, 15)][::-1]
    def band(k0, k1, lo=0, up=top, m=len(H)):
        """Strip along the bent magazine between the shares k0 and k1 of its width (0 front, 1 rear), from the row lo to m; the lower end square to the bend."""
        e = lambda t: (MF(Y(790) + (Y(1132) - Y(790)) * t), Y(790) + (Y(1132) - Y(790)) * t); r = lambda t: (MR(Y(790) + (Y(1172) - Y(790)) * t), Y(790) + (Y(1172) - Y(790)) * t)
        f = lambda t, k: tuple(np.array(e(t)) * (1 - k) + np.array(r(t)) * k)
        T = np.linspace(0, 1, 15)
        T = [t for t in T if lo <= t <= m]
        return ([(f(0, k0)[0], up)] if up else []) + [f(t, k0) for t in T] + [f(t, k1) for t in T[::-1]] + ([(f(0, k1)[0], up)] if up else [])
    P.part("mag", body(band(0, 1, 0, top, 1), -12.0, 12.0, 2.2, 3), box(Z(1019), Z(921), -10.6, 10.6, 46, 80))
    for i, k in enumerate((.135, .285, .435, .585, .735, .885)):         # raised strips between the pressed grooves
        P.part("mag", body(band(k - .052, k + .052, .07, 0, .95 if i not in (2, 3) else .84), -12.7, 12.7, .5))
    P.part("mag", body(pts([(925, 780), (1012, 780), (1010, 817), (926, 812)], .6), -12.95, 12.95, .4))
    for X in (946, 1000):
        for s in (-1, 1): P.part("mag", body(pts([(X - 11, 780), (X + 11, 780), (X + 11, 793, 4), (X, 800, 4), (X - 11, 793, 4)], .4), *side(s, 12.6, 14.4), .5))
    a, b = np.array(G((838, 1131))), np.array(G((934, 1174))); u = (b - a) / np.linalg.norm(b - a); n = np.array([u[1], -u[0]]) * (1 if u[1] * 0 - u[0] < 0 or True else -1)
    n = n if n[1] < 0 else -n
    P.part("mag", body([tuple(a - u * 4.6), tuple(b + u * 1.6), tuple(b + u * 1.6 + n * 2.2), tuple(a - u * 4.6 + n * 2.2)], -13.4, 13.4, .5)); P.part("mag", across([(-2, circ(*(b + u * .6 + n * 4), 2.0, 14)), (2, circ(*(b + u * .6 + n * 4), 2.0, 14))]))
    z = Z(1019)
    P.part("round", turn_z([(z, 5.4), (z + .6, 5.9), (z + 1.6, 5.9), (z + 2.0, 4.9), (z + 2.8, 4.9), (z + 3.6, 5.8), (z + 26, 5.4), (z + 30, 4.4), (z + 34, 4.3), (z + 40, 3.4), (z + 46, 1.6), (z + 47.4, .4)], 20, 2.4, 56.5)); P.part("mag", box(Z(1016), Z(924), -10, 10, 46.5, 51.5))


def script():
    P = Script()
    upper(P); sights(P); front(P); housing(P); lower(P); rear(P); magazine(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("mp44%s.glb" % ("" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- the carried model: closed simple solids

def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (16, 10, 6, 4)[k]; b_ = .7 if k == 0 else 0
    thin = lambda H, m: [H[0]] + [H[i] for i in np.unique(np.linspace(1, len(H) - 2, m).astype(int))] + [H[-1]]
    sec = lambda H, g=1.0, dy=None: half_at(thin(H, (9, 5, 3, 2)[k]), g, dy)
    if k == 0:
        P.part("upper", along([(Z(1358), sec(TUBE)), (Z(805), sec(TUBE))]), box(Z(1349), Z(990), -24, -11, 102.0, 108.2), box(Z(1041), Z(915), 11, 24, Y(655), 103.4)); P.part("inner", box(Z(1348), Z(1040), -12.5, -8, 101, 109)); P.part("bolt", box(Z(1040), Z(916), 8, 12, Y(654), 103))
    else: P.part("upper", along([(Z(1358), sec(TUBE)), (Z(805), sec(TUBE))]))
    P.part("hguard", along([(Z(449), sec(HG, .8)), (Z(495), sec(HG)), (Z(745), sec(HG)), (Z(795), sec(HG, 1.0, -10)), (Z(805), sec(HG, 1.0, -10))] if k < 2 else [(Z(449), sec(HG, .85)), (Z(805), sec(HG, 1, -8))]))
    P.part("gblock", along([(Z(447), sec(GAS)), (Z(372), sec(GAS))]), *([across([(-30, q := capsule(Z(434), Z(390), Y(646), 20 * K, 3)), (30, q)])] if k == 0 else []))
    P.part("barrel", turn_z([(Z(380), 8.4), (Z(90), 7.8)], (14, 8, 5, 3)[k], 0, AX), *([turn_z([(Z(86) - 20, 4.0), (Z(86) + 3, 4.6)], 10, 0, AX)] if k == 0 else []))
    if k < 3: P.part("nut", turn_z([(Z(118), 9.4), (Z(88), 9.4)], (14, 8, 5)[k], 0, AX))
    if k < 2:
        P.part("rod", turn_z([(Z(374), 6.4), (Z(353), 6.4), (Z(352), 2.9), (Z(284), 2.9), (Z(279), 4.2), (Z(270), 3.6)] if k == 0 else [(Z(374), 3.4), (Z(270), 3.4)], (10, 5)[k], 0, Y(622)))
        P.part("fsight", turn_z([(Z(177), 10.4), (Z(127), 10.4)], (14, 8)[k], 0, AX)); P.part("fsight", body(pts([(118, 654), (118, 579), (150, 579), (174, 654)]), -5.2, 5.2, 0)); P.part("fsight", turn_z([(Z(156), 11.7), (Z(111), 11.7)], (16, 8)[k], 0, 134.6), *([turn_z([(Z(160), 10.2), (Z(105), 10.2)], 14, 0, 134.6)] if k == 0 else []))
        if k == 0: zf = Z(134); P.part("fsight", body([(zf - 3, 122), (zf + 3, 122), (zf + 1.6, line(zf)), (zf - 1.6, line(zf))], -1.1, 1.1, 0))
        P.part("saddle", along([(Z(1095), q := both([(0, 109), (17.2, 106.8), (15.6, 111.8), (11.4, 115.8), (0, 118.9)])), (Z(840), q)])); P.part("saddle", body(pts([(852, 604), (867, 571.5), (986, 571.5), (1001, 604)]), -10.4, 10.4, b_))
        P.part("rsight", body(pts([(868, 572), (868, 552), (884, 545.5), (900, 551), (984, 547.5), (985, 572)]), -8.6, 8.6, .5 if k == 0 else 0)); P.part("rsight", across([(-13.8, circ(*G((966, 551.5)), 5.5, n)), (13.8, circ(*G((966, 551.5)), 5.5, n))])); zn = Z(985); P.part("rsight", box(zn - 1, zn + 1, -7, 7, 132, line(zn)))
        P.part("cover", along([(Z(1040), q := [(16.4, 104.2), (18.0, 104.0), (22.2, 111), (19.4, 124.6), (18.0, 124.2), (20.0, 111)]), (Z(916), q)]))
        z, y = HAND; P.part("handle", across([(-38.6, circ(z, y, 7.4, (12, 6)[k])), (-34.6, circ(z, y, 7.4, (12, 6)[k])), (-33, circ(z, y, 5.2, (12, 6)[k])), (-12, circ(z, y, 5.0, (12, 6)[k]))]))
    else:
        P.part("fsight", box(Z(165), Z(118), -5, 5, 80, 146)); P.part("saddle", body(pts([(850, 600), (868, 548), (985, 545), (1002, 600)]), -10, 10, 0))
    q = [u[:2] for u in BLOCK] if k == 0 else [(807, 658), (807, 710), (890, 712), (914, 742), (914, 783), (1022, 783), (1062, 803), (1099, 744), (1099, 658)] if k < 3 else [(807, 658), (807, 710), (914, 725), (914, 783), (1070, 800), (1099, 658)]
    P.part("block", body(pts(q), -WB, WB, b_)); P.part("lower", body(pts([(1095, 672), (1356, 672), (1354, 714), (1332, 731), (1331, 746), (1229, 746), (1205, 770), (1105, 768)] if k < 2 else [(1095, 672), (1356, 672), (1335, 746), (1100, 768)]), -WL, WL, b_))
    if k < 2:
        P.part("guard", body([G(u) for u in WEB[:6:1]] + [G((1138, 799)), G((1166, 775.5)), G((1238, 781)), G((1238, 745))], -7.2, 7.2, 0)); P.part("guard", strap([G(u) for u in ((1114, 802), (1133, 818), (1153, 847), (1172, 853), (1216, 853), (1237, 846), (1262, 822))], 3.6, 6.6) if k == 0 else across([(x, [G(u) for u in ((1112, 798), (1133, 836), (1160, 859), (1215, 859), (1262, 830), (1254, 815), (1224, 846), (1172, 846), (1144, 826), (1136, 798))]) for x in (-5, 5)]))
        P.part("lower", body(pts([(1229, 744), (1331, 744), (1350, 787), (1284, 816), (1266, 827), (1238, 779)]), -12.6, 12.6, 0)); P.part("trigger", body([G(u) for u in ((1200, 770), (1219, 770), (1218, 806), (1205, 835), (1200, 832), (1208, 806))], -3.2, 3.2, 0))
        z, y = G((1050, 756)); P.part("pin", across([(-23.6, circ(z, y, 9.2, (12, 6)[k])), (-17, circ(z, y, 9.2, (12, 6)[k]))]))
        if k == 0: z, y = G((1291, 711)); P.part("pin", across([(-19, circ(z, y, 6.7, 10)), (18, circ(z, y, 6.7, 10))])); P.part("lever", body(pts([(1244, 752), (1258, 754), (1286, 791), (1275, 802)]), -16, -12, 0))
    P.part("guard", body(pts([u[:2] for u in FRAME] if k == 0 else [(1240, 740), (1262, 828), (1344, 938), (1360, 949), (1424, 920), (1428, 900), (1331, 740)]), -10.4, 10.4, 0))
    if k < 2: P.part("grip", body(pts([u[:2] for u in PANELS]), -WGR, WGR, 1.2 if k == 0 else 0))
    f = lambda X, g=0.0: (Z(X), oval(CAP_T + g, CAP_B - g, 17.0 + g, n, 3.0, 0, 5.0)); P.part("cap", along([f(1481), f(1356)])); 
    if k == 0: P.part("cap", along([f(1479, 1.0), f(1447, 1.0)]))
    C = ([1479, 1512, 1540, 1580, 1650, 1748, 1836, 1868, 1890, 1905], [1479, 1530, 1580, 1748, 1862, 1904], [1479, 1560, 1862, 1904], [1479, 1560, 1900])[k]
    h_ = HEEL if k == 0 else HEEL[::4] + HEEL[-1:]
    if k < 2:
        P.part("wood_butt", along([(Z(X), oval(BT(min(X, 1890)), BB(min(X, 1862)), BW(min(X, 1880)), n, 2.6 if X < 1740 else 4, .06)) for X in C[:-2] + [1888, 1925]]), across([(-40, q := pts([(1846, 940)] + h_[::-1] + [(1890, 640), (1960, 640), (1960, 940)])), (40, q)]), *([across([(-40, q := pts([(1755, 738), (1769, 740), (1764, 790), (1750, 788)])), (40, q)])] if k == 0 else []))
        P.part("bplate", strap([G(q) for q in h_ + [(1806, 859)]], 2.2, 11.0) if k == 0 else across([(x, [G(q) for q in [(1888, 654)] + h_ + [(1846, 879), (1880, 868), (1888, 700)]]) for x in (-11, 11)]))
    else: P.part("wood_butt", along([(Z(X), oval(BT(X), BB(X), BW(X), n, 2.6, .06)) for X in C]))
    H = np.linspace(0, 1, (8, 5, 3, 3)[k]); e = [(MF(Y(790) + (Y(1132) - Y(790)) * t), Y(790) + (Y(1132) - Y(790)) * t) for t in H]; r = [(MR(Y(790) + (Y(1172) - Y(790)) * t), Y(790) + (Y(1172) - Y(790)) * t) for t in H]
    P.part("w_mag", body([(e[0][0], 40)] + e + r[::-1] + [(r[0][0], 40)], -12.4, 12.4, 1.2 if k == 0 else 0))
    if k == 0: P.part("w_mag", body(pts([(828, 1127), (936, 1176), (938, 1180), (826, 1131)]), -13.4, 13.4, 0))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Grey-green phosphated sheet steel, rubbed bright on every stamped edge; blued magazine; brown grips with cross ribs; reddish beech butt."""
    import sculta as SC
    import surf as SF
    import surface_maps
    import woods as WD
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    px, py = 1205 - (z - 70) / K, 672 - (y - AX) / K
    mix = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / "mp44.glb"))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark, gr = is_("wood_butt"), is_("round"), is_("inner"), is_("grip")
    soft_ = wood | gr
    d = np.full(len(p), 1.0)
    d[~soft_] = SF.edges(str(_HERE), mk(lambda q: q not in ("wood_butt", "grip", "inner")), p[~soft_], deg=22, reach=0.0014)
    d[wood] = SF.edges(str(_HERE), mk(lambda q: q == "wood_butt"), p[wood], deg=26, reach=0.0014)
    d[gr] = SF.edges(str(_HERE), mk(lambda q: q == "grip"), p[gr], deg=26, reach=0.0014)
    mag = is_("mag", "w_mag")
    AO = np.where(mag, np.maximum(AO, .62), AO); AO = np.where(is_("bolt"), np.maximum(AO, .82), AO); AO = np.where(rnd, np.maximum(AO, .8), AO)
    base = np.array((56, 58.5, 56.5), float)
    c = np.zeros(p.shape) + base
    for q, k in dict(upper=1.0, saddle=.96, cover=1.08, block=1.03, lower=1.06, guard=1.0, hguard=.95, gblock=.88, barrel=.80, nut=.84, fsight=.84, rsight=.82, cap=1.10, bplate=.95, rod=.9, lever=1.2).items(): c[is_(q)] = base * k
    for q, v in {"pin": (78, 78, 75), "trigger": (72, 72, 69), "bolt": (122, 122, 121), "handle": (74, 74, 73), "mag": (50, 52, 56), "w_mag": (50, 52, 56)}.items(): c[is_(q)] = v
    rd = is_("barrel", "rod") | (is_("fsight") & (y > 121)); d = np.where(rd & (np.abs(n[:, 2]) < .25), np.maximum(d, .0011), d)
    metal = ~(wood | rnd | dark | gr)
    eye = is_("upper", "saddle", "cap", "rsight") & (z < 200) & (n[:, 1] > .2)
    for k, nicks, wear in ((eye, .15, .85), (metal & ~eye, .7, 1.0)):
        if k.any(): blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.15, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, np.where(mag | is_("bolt"), .42, .54), AO)
    show.hole(c, is_("barrel") & (np.hypot(x, y - AX) < 4.4) & (z > 600), (11, 11, 12))
    for X in (540, 590, 640, 690): show.hole(c, is_("hguard") & (np.hypot(px - X, py - 681) < 4.6) & (np.abs(x) < 16.6) & (np.abs(n[:, 0]) > .5), (11, 11, 12))
    if rnd.any():
        k = rnd; b = np.where((z[k] > Z(1019) + 30.5)[:, None], np.array([128.0, 96.0, 74.0]), np.array([112.0, 104.0, 84.0]))
        c[k] = b * (.8 + .3 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 58 * AO[k])[:, None]; show.brass(k, b, p, AO, noise)
    if wood.any():
        P, Q, a, e = p[wood], n[wood], AO[wood], d[wood]
        B = P + np.stack([noise(P, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        W_ = SF.walnut(B, Q, a, e, noise, (0, .22, .97), (0, .10), 17, .9) * (.90, .76, .65)
        c[wood] = np.clip(WD.worn(W_, "mp44", "w_mag" in names, GAIN["w_mag" in names], P, Q, a, e, noise, 40, steel=p[metal][::7], hands=np.exp(-((P[:, 2] + .11) / .05) ** 2) * .6, used=.7, keep=show.kept), 0, 235); show.wood(wood, AO)
    if gr.any():                                                          # wood or bakelite, brown, 27 ribs across
        q, a = p[gr], AO[gr]; h = .74 + .36 * noise(q, 50, 91) + .12 * noise(q, 900, 92); s_ = np.abs(n[gr][:, 0]) > .8
        inn = SF.ss(.0004, .0012, d[gr]); u = ((py[gr] + (px[gr] - 1350) * .12) / 5.6) % 1; rise = np.clip(np.sin(u * 2 * np.pi) * .5 + .5, 0, 1); ribs = np.where(s_ & (inn > .4), .62 + .62 * rise, 1.0)
        r = SF.ss(1.2, .1, d[gr] * 1e3) * SF.ss(.3, .7, noise(q, 190, 93))
        c[gr] = np.array([82., 50, 33]) * (h * ribs)[:, None] * (.35 + .65 * a)[:, None] + np.array([46., 34, 24]) * r[:, None] + (SF._studio_spec(n[gr], np.full(len(q), .45)) * 18 * a)[:, None]; show.tell(gr, .12 * h * a ** .8, .48, np.where(s_, .35 * inn * (1 - rise), 0))
    show.hole(c, dark, (12, 12, 13))
    i = is_("block") & (np.hypot(px - 1061, py - 701) < 8.6); c[i] *= .45; show.dull(i, .5)                                       # round dimple behind the long rib
    i = wood & (np.abs(n[:, 0]) > .5) & (py > 634); t = np.exp(-((px[i] - 1515) / 2.4) ** 2); c[i] *= (1 - .5 * t)[:, None]; show.deeper(i, .3 * t)            # step where the butt's neck begins

    def mark(s, U, V, ratio, where, k_=.7, col=(150, 150, 146), font=None):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            t = SF.stamp(s, U[i], V[i], ratio, font) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t); show.deeper(i, .17 * t)
    lf = n[:, 0] < -.6
    b = lambda X0, X1, Y0, Y1: ((px - X0) / (X1 - X0), (py - Y0) / (Y1 - Y0), (X1 - X0) / (Y1 - Y0))
    mark("MP44", *b(1229, 1261, 632, 642), is_("upper") & lf); mark("7481 n/44", *b(933, 1010, 712, 722.5), is_("block") & lf); mark("F", *b(1270, 1277, 751, 760), is_("lower") & lf); mark("E", *b(1146, 1156, 706, 715), is_("lower") & lf)
    mark("fxo", *b(1420, 1440, 665, 675), is_("cap") & lf)
    tp = n[:, 1] > .7
    for i, s_ in enumerate("1357"): zz = Z(948 - 18 * i); mark(s_, (x + 6) / 4.6, (zz + 2.2 - z) / 4.4, 1.05, is_("rsight") & tp, .8, (190, 190, 184))
    for i, s_ in enumerate("2468"): zz = Z(948 - 18 * i); mark(s_, (x - 1.4) / 4.6, (zz + 2.2 - z) / 4.4, 1.05, is_("rsight") & tp, .8, (190, 190, 184))
    return np.clip(c, 0, 255)
