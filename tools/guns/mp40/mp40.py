"""mp40.py : MP 40 (ayf 43), made new from photos 2026-12-27, at real size (833 mm with the stock open).
Drawn in the pixels of MP_40_AYF_2.JPG (left side, muzzle to the left, 0.4649 mm a pixel); right side: right_2000.webp (R(), 0.3208 mm); rear end from above: Commons "MP 40 AYF 4" (looked at): housing 42 mm wide,
tube 38, fin 14, stock arms 31.4 apart. The photo at real size lies on the game's model within a few mm (trigger, grip, guard, muzzle, sight line); only the magazine is 17 mm further back: mp40_clips.py moves hand and magazine.
Narrower than life for the game's hand: grip 21 mm (28). Millimetres, x right, y up, z to the muzzle, bore at y = 95.5; the game's gun points to -z and lies at x = -3.2."""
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
from cast import Script, across, along, at, circ, tube, turn_z, vertical
from outline import body, disc, joined, pts, soft

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.6, "fsight": 1.9, "rec": 1.15, "cap": 2.6, "handle": 1.4, "housing": .9, "lower": .8, "grip": .7, "frame": 1.0, "mag": .62, "round": .8, "stock": .25, "butt": .2, "hinge": .5, "bar": .5, "bolt": .8, "guide": .6, "barrel": .7}
GAIN = (1.0, 1.0)
CREASE = {"nut": 14}

K = .4649
Z = lambda px: 567 - (px - 46) * K
Y = lambda py: 95.5 + (144 - py) * K
G = lambda q: (Z(q[0]), Y(q[1]))
R = lambda X, Yy: (337 - (1215 - X) * .3208, 114.5 - (Yy - (404 + (1080 - X) * .02)) * .3208)
O.setup(G, Z, Y)
AX, SIGHT = 95.5, 123.1
XC = -.0032


def _to_fpv(p, n):
    p, n = np.array(p, float), np.array(n, float)
    return np.c_[XC - p[:, 0], p[:, 1], -p[:, 2]], np.c_[-n[:, 0], n[:, 1], -n[:, 2]]


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (lambda p, n: (np.array(p, float), np.array(n, float)), {"w_40mp": None, "mag1": ["w_mag"]})}

RT, WH, WM, WL, WB, WF, GW = 19.0, 14.0, 11.0, 16.6, 21.0, 6.5, 10.6                                  # tube's radius; half widths: magazine housing, magazine, lower shell, its upper block, frame, grip
FRAME = [(1240, 118), (1274, 110), (1301, 123), (1316, 138), (1328, 157), (1337, 177), (1343, 200), (1345, 225), (1343, 246), (1335, 262), (1322, 275), (1304, 284), (1294, 292), (1290, 304), (1291, 321), (1312, 361), (1339, 402), (1362, 434), (1367, 451),
         (1358, 470), (1336, 481), (1309, 491), (1291, 493), (1279, 485), (1271, 470), (1268, 457), (1262, 442), (1244, 412), (1220, 375), (1204, 350), (1194, 343), (1180, 344), (1160, 348), (1120, 348), (1098, 344), (1083, 335), (1073, 322), (1066, 305),
         (1060, 288), (1047, 275), (1047, 250), (1240, 250)]
GUARD_I = [(1108, 270.5), (1156, 270.5), (1172, 273), (1184, 284), (1189, 301), (1186, 319), (1176, 332), (1162, 338.5), (1108, 338.5), (1091, 333), (1080, 319), (1076.5, 303), (1080, 286), (1092, 274)]
GRIP = [(1191, 277), (1280, 275), (1283, 299), (1283, 321), (1305, 361), (1332, 402), (1357, 438), (1361, 452), (1351, 467), (1332, 474), (1307, 484), (1293, 486), (1283, 477), (1278, 460), (1273, 447), (1254, 416), (1229, 378), (1203, 338), (1195, 317), (1191, 297)]
LOWER = [(734, 150), (1240, 150), (1243, 162), (1260, 187), (1262, 202), (1254, 219), (1255, 248), (1266, 266), (1266, 273), (1180, 272), (1047, 271), (975, 272), (930, 277), (900, 283), (860, 285), (810, 286), (786, 281), (766, 270), (750, 254), (739, 232), (734, 206)]
BLOCK = [(734, 159), (1240, 159), (1243, 162), (1260, 187), (1262, 201.5), (1255, 215), (867, 215), (858, 211), (850, 199), (842, 193), (832, 191.5), (734, 191.5)]
HOUSING = [(537, 165), (537, 186), (548, 190), (557, 194), (564, 202), (567, 214), (567.5, 240), (566.5, 272), (564, 286), (559, 299), (665, 299), (658, 287), (652.5, 271), (653.5, 256), (658, 247), (668, 243), (684, 240.5), (704, 235), (716, 224), (723, 206), (724, 165)]
TRIG = [(1126.8, 262), (1155.6, 262), (1155.6, 287), (1150.5, 307), (1142, 323), (1129, 334.5), (1124.5, 334), (1132, 322.5), (1136, 307), (1133.5, 290), (1127, 274)]
SLOT = [(728, 137), (1069, 137), (1065, 124), (1053, 116), (1094, 116), (1096, 134), (1083, 139), (1083, 153), (728, 153)]
RIBS = [(195, 585, 638), (219.5, 584, 637), (244.5, 584, 638), (270, 580, 640), (290.5, 574, 651)]
LUG = [(113, 150), (113, 163), (135, 165), (148, 171), (165, 183), (175, 194), (184, 202), (199, 202), (200.5, 170), (201, 150)]
GROOVES = [200, 207, 214] + [221.5 + 7 * i for i in range(9)]                                        # moulded ribs at the front of the shell, both sides
BUTT_R = [(1839, 172), (1832, 192), (1824, 218), (1810, 258), (1801, 314), (1793, 370), (1785, 416)]
BUTT_F = [(1773, 409), (1766, 386), (1762, 342), (1762, 294), (1776, 255), (1793, 215), (1812, 184), (1824, 172)]
HINGE = (1301, 234)


def section(r=RT, step=.55, n=56):
    """The tube's section: a pressed strip along the top (17 mm wide) and one along each side stand out by `step`."""
    o = []
    for j in range(n):
        a = 2 * math.pi * (j + .5) / n
        x, y = r * math.cos(a), r * math.sin(a)
        up = (y > 0 and abs(x) < 8.6) or (-1.8 < y < 6.4)
        o.append(((r if up else r - step) * math.cos(a), AX + (r if up else r - step) * math.sin(a)))
    return o


def rot2(p, a):
    c, s = math.cos(a), math.sin(a)
    return [(x * c - y * s, AX + x * s + y * c) for x, y in p]


def flats(d, a, b, w=30.0, n=6):
    """Cutters: n flats at distance d from the bore, between the photo columns a and b."""
    return [along([(Z(b), rot2([(d, -w), (d + 20, -w), (d + 20, w), (d, w)], 2 * math.pi * k / n)), (Z(a), rot2([(d, -w), (d + 20, -w), (d + 20, w), (d, w)], 2 * math.pi * k / n))]) for k in range(n)]


def turned(prof, n=48, **k):
    return turn_z(sorted((Z(a), r) for a, r in prof), n, 0.0, AX)


def side(s, a, b):
    return tuple(sorted((s * a, s * b)))


def bead(z0, z1, y, h, s, a, b):
    """Rounded rib or slot on the side s, from x = a to b."""
    r = h / 2
    q = [(z1 - r + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 5)] + [(z0 + r - r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(math.pi / 2, -math.pi / 2, 5)]
    return across(sorted([(s * a, q), (s * (b - .6), q), (s * b, SH.inset(q, .8))], key=lambda t: t[0]))


def script():
    P = Script()
    box = lambda z0, z1, x0, x1, y0, y1: across([(x0, [(z0, y0), (z1, y0), (z1, y1), (z0, y1)]), (x1, [(z0, y0), (z1, y0), (z1, y1), (z0, y1)])])
    # ---- receiver tube: pressed strips, ejection port, slot and safety notch for the handle, feed opening
    s = section()
    z0, z1 = Z(1180), Z(499)
    rp = [(264 + 3.2 - 3.2 * math.cos(t), 104.8 + 3.2 - 3.2 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)] + [(317 - 3.2 + 3.2 * math.sin(t), 104.8 + 3.2 - 3.2 * math.cos(t)) for t in np.linspace(0, math.pi / 2, 5)] + [(317, 130), (264, 130)]
    P.part("rec", along([(z0, s), (z1, s)]), turn_z([(z0 - 2, 17.2), (Z(520), 17.2)], 48, 0.0, AX), across([(4.4, rp), (34, rp)]), across([(-34, pts(SLOT, .5, 2)), (-8, pts(SLOT, .5, 2))]), box(283.6, 319.4, -11.3, 11.3, 66, 86))
    P.part("inner", turn_z([(Z(1178), 17.4), (Z(1172), 17.4)], 32, 0.0, AX))
    # ---- ring, barrel nut with six flats, barrel
    P.part("nut", turned([(481, 18.2), (481.6, 19.5), (497.5, 19.5), (499, 19.1)], 40))
    P.part("nut", turned([(412, 10.4), (413, 11.0), (440, 19.2), (442, 19.6), (478, 19.6), (479.4, 19.0), (480.5, 18.0), (482, 18.0)], 42), *flats(17.35, 424, 463))
    P.part("nut", turned([(478, 18.1), (484, 18.1)], 30))
    P.part("barrel", turned([(402, 9.7), (403, 10.3), (409, 10.3), (410, 9.9), (414, 9.9)], 28)); P.part("barrel", turned([(195, 6.6), (300, 7.9), (404, 9.6)], 28))
    q = [(360.5, 74), (367.5, 74), (367.5, 113), (360.5, 113)]
    P.part("bar", body([(z, y) for z, y in q], 15.5, 22.6, 1.2, 2), box(355, 375, 15.0, 19.6, 77.5, 109.5))                                                   # loop for the sling, on the right only
    # ---- sleeve with front sight, hood, hook; muzzle nut
    P.part("sleeve", turned([(77.5, 8.4), (78.5, 9.0), (200.4, 9.0), (201.6, 8.4)], 32), turned([(40, 6.0), (150, 6.0)], 16))
    P.part("sleeve", body(soft(LUG, .5, 2, 3), -4.8, 4.8, .8, 2), across([(-9, circ(*G((190.6, 185)), 1.6, 16)), (9, circ(*G((190.6, 185)), 1.6, 16))]))
    P.part("muzzle", turned([(46, 7.6), (47, 8.7), (49, 9.4), (62.4, 9.5), (63.2, 8.9), (66, 8.9), (66.8, 9.5), (76.5, 9.5), (77.6, 9.0)], 32), turned([(40, 6.2), (47.4, 4.7), (75, 4.6)], 20))
    hood = lambda r: circ(0, 121.4, r, 36)
    a, b = Z(111), Z(79)
    P.part("fsight", along([(a, hood(9.3)), (a + .3, hood(9.6)), (b - .3, hood(9.6)), (b, hood(9.3))]), along([(a - 1, hood(8.15)), (b + 1, hood(8.15))]))
    ck = pts([(79, 103), (111, 103), (112, 146), (79, 146)], .3, 2)
    P.part("fsight", body(ck, -9.3, 9.3, .5), along([(a - 2, hood(8.15)), (b + 2, hood(8.15))]))
    P.part("fsight", body(pts([(110, 109), (116, 110), (133, 123.5), (133, 140), (110, 140)], .5, 2), -3.4, 3.4, .5))
    P.part("fsight", body([(Z(104), 110), (Z(88), 110), (Z(89.5), SIGHT - 5.2), (Z(102.5), SIGHT - 5.2)], -2.3, 2.3, .3)); P.part("fsight", body([(Z(101), 115), (Z(91), 115), (Z(92.5), SIGHT), (Z(99), SIGHT)], -.95, .95, .12))
    for s_ in (-1, 1):
        disc(P, "screw", (96, 111), 3.1, s_ * 9.0, s_ * 9.75, 0, 12, 30); P.part("inner", across(sorted([(s_ * 9.2, circ(*G((102.5, 126)), 1.5, 12)), (s_ * 9.62, circ(*G((102.5, 126)), 1.5, 12))], key=lambda t: t[0])))
    P.part("bar", body(soft([(203, 156), (300, 158), (416, 160), (418, 171), (405, 178.4), (300, 175), (216, 171.5), (207, 168)], .8, 2, 2), -4.6, 4.6, 1.3, 2))
    # ---- magazine housing: two bands round the tube with an open window between them, well with ribs, release button
    win = [(558, 60), (558, 155), (562, 164), (570, 170), (685, 170), (693, 164), (697, 155), (697, 60)]
    P.part("housing", turned([(537, 20.2), (537.8, 20.7), (722.4, 20.7), (723.4, 20.2)], 44), turned([(530, 18.7), (730, 18.7)], 32), across([(-40, pts(win, .5, 2)), (40, pts(win, .5, 2))]), box(283.4, 319.6, -11.4, 11.4, 60, 88))
    P.part("housing", body(soft(HOUSING, .8, 2, 2), -WH, WH, 1.2, 2), turned([(530, 18.7), (730, 18.7)], 32), box(283.4, 319.6, -11.4, 11.4, 10, 90))
    lip = pts([(560, 292), (664, 292), (667, 300.5), (557, 300.5)], .5, 2)
    P.part("housing", body(lip, -WH - 1.3, WH + 1.3, .7), box(283.4, 319.6, -11.4, 11.4, 10, 90))
    for k, (y, a, b) in enumerate(RIBS):
        P.part("housing", bead(Z(b), Z(a), Y(y), 3.4, -1, 13.6, 15.5)); u = (R(1108, 0)[0], R(1148, 0)[0]) if k < 2 else (Z(b), Z(a)); P.part("housing", bead(*u, Y(y), 3.4, 1, 13.6, 15.5))
    for x, r in ((-WH - 2.4, 8.7),):
        P.part("button", across([(x - .4, circ(*G((689, 210)), r - .5, 28)), (x, circ(*G((689, 210)), r, 28)), (-12, circ(*G((689, 210)), r, 28))]), across([(x - 2, circ(*G((689, 210)), 1.7, 8)), (x + 1.4, circ(*G((689, 210)), 1.7, 8))]))
    P.part("inner", across([(-WH - .12, circ(*G((666, 232)), 1.7, 12)), (-12, circ(*G((666, 232)), 1.7, 12))])); P.part("button", bead(267.3 - 4.3, 298.2, 67.5, 8.8, 1, 13.0, 14.4))
    P.part("button", across([(13, circ(268, 67.5, 3.3, 14)), (15.6, circ(268, 67.5, 3.3, 14)), (16.4, circ(268, 67.5, 2.3, 14)), (16.7, circ(268, 67.5, 1.0, 14))])); P.part("inner", across([(12, circ(277.6, 57.6, 1.6, 12)), (WH + .12, circ(277.6, 57.6, 1.6, 12))])); P.part("button", vertical([(Y(249), circ(0, Z(683), 2.6, 14)), (Y(236), circ(0, Z(683), 2.6, 14))]))
    # ---- rear sight: base across the tube, upright leaf with its notch (100 m), folded leaf (200 m)
    P.part("rsight", body(pts([(903.5, 117), (903.5, 96.5, 1.4), (979, 96.5, 1.4), (979, 117)], .9, 3), -11.5, 11.5, .5, 2), box(Z(966), Z(918), -6.8, 6.8, Y(99), 140))
    a, b = Z(938.6), Z(930.4)
    P.part("rsight", body([(a - .6, 112), (b, 112), (b, SIGHT, ), (a + .5, SIGHT)], -6.4, 6.4, .3), along([(a - 3, [(0, SIGHT - 2.9), (2.0, SIGHT + .8), (-2.0, SIGHT + .8)]), (b + 3, [(0, SIGHT - 2.9), (2.0, SIGHT + .8), (-2.0, SIGHT + .8)])]))
    P.part("rsight", body(pts([(941, 100), (941, 91.5, .8), (961, 90, .6), (962, 95, .5), (950, 96, .5), (949, 100)], .3, 2), -6.0, 6.0, .4)); P.part("rsight", across([(-7.2, circ(*G((944.5, 95)), 1.5, 14)), (7.2, circ(*G((944.5, 95)), 1.5, 14))]))
    # ---- cap: ring with a shallow catch on each side, rounded end
    nt = [(1205, 106), (1221, 106), (1221, 139), (1205, 139)]
    P.part("cap", turned([(1173.5, 19.6), (1174.5, 20.3), (1235, 20.3), (1236, 19.6)], 44), *[across(sorted([(s_ * 16, pts(nt, .4, 2)), (s_ * 40, pts(nt, .4, 2))], key=lambda t: t[0])) for s_ in (-1, 1)], turned([(1170, 17.1), (1180, 17.1)], 28))
    P.part("cap", turned([(1200, 19.3), (1226, 19.3)], 28)); P.part("cap", turned([(1235, 19.2), (1237, 19.8), (1260, 19.8), (1268, 19.2), (1275, 17.4), (1280, 14.6), (1283, 11), (1284.4, 6), (1284.6, 1)], 36))
    # ---- frame: fin with the sling's slot, guard, strap of the grip
    m = lambda q, r, n=7: [(q[1][0] + r * math.cos(t), q[1][1] + r * math.sin(t)) for t in np.linspace(q[2] - math.pi / 2, q[2] + math.pi / 2, n)] + [(q[0][0] + r * math.cos(t), q[0][1] + r * math.sin(t)) for t in np.linspace(q[2] + math.pi / 2, q[2] + 1.5 * math.pi, n)]
    u, v = G((1296, 140)), G((1327, 182)); sl = m((u, v, math.atan2(v[1] - u[1], v[0] - u[0])), 3.0)
    P.part("frame", body(soft(FRAME, .8, 2, 1), -WF, WF, .9), across([(-20, soft(GUARD_I, .5, 2, 3)), (20, soft(GUARD_I, .5, 2, 3))]), across([(-20, sl), (20, sl)]), turned([(1200, 19), (1256, 19)], 20), *[across(sorted([(s_ * 5.0, pts(GRIP, .6, 2)), (s_ * 20, pts(GRIP, .6, 2))], key=lambda t: t[0])) for s_ in (-1, 1)])
    g = soft(GRIP, .8, 2, 1)
    P.part("grip", body(g, 4.8, GW, 2.6, 3, .2)); P.part("grip", body(g, -GW, -4.8, .2, 3, 2.6))
    for s_ in (-1, 1): disc(P, "screw", (1276.5, 375), 3.6, s_ * (GW - 2), s_ * (GW + .35), .15, 14, 86)
    # ---- shell of bakelite: upper block, narrower lower half with moulded ribs, recess with the locking plunger
    cut = [turned([(700, 18.9), (1300, 18.9)], 28)]
    gr = []
    for s_ in (-1, 1):
        for y in GROOVES:
            a, b = (725, 846 - (214 - y) * .5) if y < 216 else (725, 969 - (y - 222) * .02)
            gr.append(across(sorted([(s_ * (WL - .95), [G(w) for w in ((a, y - 1.7), (b - 2, y - 1.7), (b, y + 1.7), (a, y + 1.7))]), (s_ * (WL + 6), [G(w) for w in ((a, y - 1.7), (b - 2, y - 1.7), (b, y + 1.7), (a, y + 1.7))])], key=lambda t: t[0])))
    cz, cy = G((809, 266)); ar = [(cz + 8.4 * math.cos(t), cy + 8.4 * math.sin(t)) for t in np.linspace(0, math.pi, 14)] + [(cz - 8.4, Y(300)), (cz + 8.4, Y(300))]       # open at the bottom, all the way through round the plunger
    arch = lambda x0, x1: across([(x0, ar), (x1, ar)])
    P.part("lower", body(soft(LOWER, 1.0, 2, 1), -WL, WL, 3.4, 3), *cut, *gr, arch(3.6, 30), arch(-30, -3.6), box(cz - 8.4, cz + 8.4, -30, 30, 0, Y(276)), across([(-6.8, [(Z(1300), 10), (Z(1050), 10), (Z(1050), Y(262)), (Z(1300), Y(262))]), (6.8, [(Z(1300), 10), (Z(1050), 10), (Z(1050), Y(262)), (Z(1300), Y(262))])]))
    P.part("lower", body(soft(BLOCK, 2.0, 3, 1), -WB, WB, 1.5, 2), *cut)
    P.part("button", vertical([(Y(287.5), circ(0, Z(810), 6.6, 18)), (Y(286.5), circ(0, Z(810), 7.2, 18)), (Y(276), circ(0, Z(810), 7.2, 18))])); P.part("button", vertical([(Y(278), circ(0, Z(810), 5.6, 12)), (Y(244), circ(0, Z(810), 5.6, 12))]))
    for s_ in (-1, 1): disc(P, "screw", (782, 213), 3.6, s_ * (WL - 2), s_ * (WL + .5), .2, 16, 75); disc(P, "screw", (1196, 205), 3.6, s_ * (WB - 2), s_ * (WB + .5), .2, 16, 60)
    # ---- bolt with the handle, guide tube of its spring behind it
    P.part("bolt", turn_z([(Z(937), 16.0), (Z(936), 16.6), (317.2, 16.6), (318, 16.0)], 36, 0.0, AX), box(240, 330, -6.2, 6.2, 70, 88.5), turn_z([(315, 6.4), (330, 6.4)], 28, 0.0, AX))
    P.part("guide", turn_z([(Z(1240), 13.6), (164, 13.6), (165, 13.0)], 24, 0.0, AX))
    hz, hy = Z(752), 95.4
    P.part("handle", across([(-22.5, circ(hz, hy, 3.5, 20)), (-12, circ(hz, hy, 3.5, 20))])); P.part("handle", across([(-33.0, circ(hz, hy + .9, 5.0, 32)), (-32.4, circ(hz, hy + .9, 7.2, 32)), (-31.0, circ(hz, hy + .9, 8.2, 32)), (-24.6, circ(hz, hy + .9, 8.2, 32)), (-22.6, circ(hz, hy + .7, 6.6, 32)), (-21.2, circ(hz, hy + .4, 5.0, 32))]))
    P.part("handle", body(pts([(752, 118.5), (759, 119.5), (763, 127), (763, 134), (750, 134)], .7, 3), -29.4, -25.6, .5))
    P.part("trigger", body(soft(TRIG, .5, 2, 3), -2.9, 2.9, .7, 2))
    # ---- magazine
    gv = [across(sorted([(s_ * (WM - .7), [G(w) for w in ((c - 2.4, 322), (c + 2.4, 322), (c + 2.4, 603), (c, 607), (c - 2.4, 603))]), (s_ * 20, [G(w) for w in ((c - 3.4, 320), (c + 3.4, 320), (c + 3.4, 604), (c, 609), (c - 3.4, 604))])], key=lambda t: t[0])) for c in (612, 636) for s_ in (-1, 1)]
    P.part("mag", body(pts([(580.5, 218), (655.5, 218), (655.5, 674), (580.5, 674)], .9, 3), -WM, WM, 1.1, 2), *gv)
    P.part("mag", body(pts([(579.6, 300), (656.6, 300), (656.6, 318), (579.6, 318)], .9, 3), -WM - .45, WM + .45, .9, 2)); P.part("mag", body(pts([(603, 298), (634, 298), (630, 306), (607, 306)], .5, 2), -WM - .9, WM + .9, .3))
    w = lambda x, y, a=0.: (y, [(-x, 285.0 + a), (x, 285.0 + a), (x, 317.6 - a), (-x, 317.6 - a)])
    P.part("mag", vertical([w(10.6, 58), w(10.6, 62), w(6.6, 77.5), w(6.0, 83.6, .5)]), turn_z([(280, 5.2), (325, 5.2)], 24, 0.0, 81.6), box(300, 330, -4.4, 4.4, 79, 90))
    P.part("mag", body(pts([(584, 672), (662, 672), (662, 680.5), (584, 680.5)], .5, 2), -WM - .6, WM + .6, .5)); P.part("mag", body(pts([(654, 664), (667, 665), (667, 674), (654, 676)], .8, 2), -5, 5, .6))
    P.part("round", turn_z([(288.2, 4.5), (288.6, 4.95), (289.6, 4.95), (290.0, 4.3), (290.9, 4.3), (291.4, 4.95), (307.2, 4.8), (307.6, 4.5)], 14, 0.0, 81.6)); P.part("round", turn_z([(307.4, 4.45), (310, 4.35), (312.5, 3.9), (315, 2.9), (316.8, 1.5), (317.4, .3)], 14, 0.0, 81.6))
    # ---- folding stock, open
    for s_ in (-1, 1):
        P.part("hinge", across(sorted([(s_ * 6.0, circ(*G(HINGE), 15.4 if s_ < 0 else 14.6, 20)), (s_ * 9.2, circ(*G(HINGE), 15.4 if s_ < 0 else 14.6, 20)), (s_ * 9.8, circ(*G(HINGE), 14.6 if s_ < 0 else 13.8, 20))], key=lambda t: t[0])))
        P.part("stock", across(sorted([(s_ * 9.4, circ(*G(HINGE), 13.2, 18)), (s_ * 14.6, circ(*G(HINGE), 13.2, 18)), (s_ * 15.4, circ(*G(HINGE), 12.2, 18))], key=lambda t: t[0])))
        path = [(s_ * x, Y(b), Z(a)) for x, a, b in ((12.0, 1318, 234.5), (12.4, 1332, 235.6), (14.0, 1343, 236.4), (15.5, 1354, 237.3), (15.7, 1370, 238.6), (15.7, 1730, 270.4))]
        P.part("stock", tube(path, 4.1, 8)); P.part("stock", body(soft([(1722, 258), (1792, 263), (1803, 269), (1804, 281), (1795, 288), (1722, 282)], .8, 2, 2), *side(s_, 13.8, 17.6), 0))
        P.part("butt", body(soft(BUTT_F + BUTT_R, .8, 1, 1), *side(s_, 18.0, 21.0), 0))
    r_ = [G(q) for q in BUTT_R]; f_ = [(z + 3.2, y) for z, y in r_][::-1]
    wn = lambda a, b: along([(Z(1900), [(-12, Y(b)), (12, Y(b)), (12, Y(a)), (-12, Y(a))]), (Z(1700), [(-12, Y(b)), (12, Y(b)), (12, Y(a)), (-12, Y(a))])])
    P.part("butt", across([(-18.4, r_ + f_), (18.4, r_ + f_)]), wn(192, 250), wn(292, 398))
    P.part("hinge", across([(-17.4, circ(*G(HINGE), 8.6, 8, .5)), (-15.0, circ(*G(HINGE), 9.6, 8, .5)), (-9, circ(*G(HINGE), 9.6, 8, .5))]))
    t = P.text()
    for q in ("housing", "fsight"):
        t = joined(t, q)
    return t


# --------------------------------------------------------------------------- carried model, four levels

def script_world(k):
    P = Script()
    n = (18, 10, 7, 5)[k]
    tol = (.7, 2.0, 4.0, 8.0)[k]
    S = lambda q, t=1.0: SH.simp([G(u[:2]) for u in q], tol * t)
    b = lambda q, a, c, t=1.0: across([(a, S(q, t)), (c, S(q, t))])
    T = lambda prof, m=n: turned(prof, m)
    port = across([(4.4, [(264, 104.8), (317, 104.8), (317, 130), (264, 130)]), (34, [(264, 104.8), (317, 104.8), (317, 130), (264, 130)])])
    if k == 0:
        P.part("rec", T([(499, 19), (1176, 19)], 22), port, across([(-34, [G(q) for q in SLOT]), (-15.6, [G(q) for q in SLOT])])); P.part("bolt", T([(480, 16), (1180, 16)], 10))
        P.part("nut", T([(412, 10.4), (441, 19.4), (499, 19.4)], 12))
        P.part("housing", T([(537, 20.7), (560, 20.7)], 16)); P.part("housing", T([(696, 20.7), (723, 20.7)], 16))
        P.part("cap", T([(1174, 20.3), (1236, 20.3)], 22)); P.part("cap", T([(1236, 19.8), (1266, 19.6), (1278, 15.5), (1284, 7)], 18))
        P.part("barrel", T([(200, 6.6), (414, 9.9)], 12)); P.part("sleeve", T([(78, 9), (201, 9)], 12)); P.part("muzzle", T([(46, 9.3), (78, 9.4)], 14), T([(40, 4.8), (60, 4.8)], 10))
        P.part("bar", body(S([(203, 156), (418, 160), (418, 171), (405, 178.4), (207, 170)]), -4.6, 4.6, 0)); P.part("sleeve", b(LUG, -4.8, 4.8))
        a, c = Z(111), Z(79)
        P.part("fsight", along([(a, circ(0, 121.4, 9.6, 14)), (c, circ(0, 121.4, 9.6, 14))]), along([(a - 1, circ(0, 121.4, 8, 12)), (c + 1, circ(0, 121.4, 8, 12))])); P.part("fsight", b([(79, 106), (111, 106), (113, 110), (133, 124), (133, 140), (79, 140)], -8.6, 8.6, .3)); P.part("fsight", across([(-1, [(Z(101), 112), (Z(91), 112), (Z(92), SIGHT), (Z(100), SIGHT)]), (1, [(Z(101), 112), (Z(91), 112), (Z(92), SIGHT), (Z(100), SIGHT)])]))
        P.part("rsight", b([(904, 116), (904, 96.5), (979, 96.5), (979, 116)], -11.5, 11.5, .1)); P.part("rsight", b([(930, 100), (930, 84.6), (939, 84.6), (939, 100)], -6.4, 6.4, .1)); P.part("rsight", b([(941, 100), (941, 91), (961, 90), (961, 100)], -6, 6, .1))
        P.part("housing", body(S(HOUSING), -WH, WH, .9)); P.part("housing", b([(560, 292), (664, 292), (667, 300.5), (557, 300.5)], -WH - 1.3, WH + 1.3, .1))
        for i, (y, a, c) in enumerate(RIBS[:4]):
            for s_ in (-1, 1):
                u = (R(1108, 0)[0], R(1148, 0)[0]) if s_ > 0 and i < 2 else (Z(c), Z(a)); P.part("housing", across(sorted([(s_ * 13.6, [(u[0], Y(y) - 1.6), (u[1], Y(y) - 1.6), (u[1], Y(y) + 1.6), (u[0], Y(y) + 1.6)]), (s_ * 15.2, [(u[0], Y(y) - 1.2), (u[1], Y(y) - 1.2), (u[1], Y(y) + 1.2), (u[0], Y(y) + 1.2)])], key=lambda t: t[0])))
        P.part("button", across([(-WH - 2.4, circ(*G((689, 210)), 8.4, 10)), (-12, circ(*G((689, 210)), 8.4, 10))]))
        g = lambda s_: across(sorted([(s_ * 20, S(GUARD_I, .6)), (0, S(GUARD_I, .6))], key=lambda t: t[0]))
        P.part("frame", b(FRAME, -WF, WF, .8), across([(-20, S(GUARD_I, .6)), (20, S(GUARD_I, .6))]), across([(-20, [G(q) for q in ((1290, 137), (1300, 134), (1333, 180), (1323, 187))]), (20, [G(q) for q in ((1290, 137), (1300, 134), (1333, 180), (1323, 187))])]))
        for s_ in (-1, 1):
            q = S(GRIP); P.part("grip", across(sorted([(s_ * 5, q), (s_ * (GW - 2), q), (s_ * GW, SH.inset(q, 2.0))], key=lambda t: t[0])))
        P.part("lower", body(S(LOWER), -WL, WL, 2.4)); P.part("lower", body(S(BLOCK), -WB, WB, 1.2)); P.part("button", vertical([(Y(287), circ(0, Z(810), 7.2, 12)), (Y(278), circ(0, Z(810), 7.2, 12))]))
        P.part("handle", across([(-32.8, circ(Z(752), 96.3, 6.8, 12)), (-31, circ(Z(752), 96.3, 8.2, 12)), (-23, circ(Z(752), 96.3, 7.6, 12)), (-16, circ(Z(752), 95.4, 3.6, 12))]))
        P.part("trigger", b(TRIG, -2.9, 2.9))
        for s_ in (-1, 1):
            P.part("hinge", across(sorted([(s_ * 6, circ(*G(HINGE), 14.6, 10)), (s_ * 15.6, circ(*G(HINGE), 13.4, 10))], key=lambda t: t[0])))
            P.part("stock", tube([(s_ * x, Y(c), Z(a)) for x, a, c in ((12.0, 1318, 234.5), (15.6, 1354, 237.3), (15.7, 1800, 276))], 4.2, 6))
        r_ = [G(q) for q in BUTT_R]; f_ = [(z + 3.2, y) for z, y in r_][::-1]; wn = lambda a, c: along([(Z(1900), [(-12, Y(c)), (12, Y(c)), (12, Y(a)), (-12, Y(a))]), (Z(1700), [(-12, Y(c)), (12, Y(c)), (12, Y(a)), (-12, Y(a))])]); P.part("butt", across([(-18.4, r_ + f_), (18.4, r_ + f_)]), wn(192, 250), wn(292, 398))
        P.part("w_mag", body(pts([(580.5, 180), (655.5, 180), (655.5, 674), (580.5, 674)]), -WM, WM, .8)); P.part("w_mag", b([(584, 672), (662, 672), (662, 680.5), (584, 680.5)], -WM - .6, WM + .6, .1))
        return P.text()
    # ---- farther levels: simple closed solids
    P.part("rec", T([(441, 19.4), (1262, 19.6), (1284, 9)] if k < 3 else [(430, 18), (1276, 18)])); P.part("nut", T([(412, 10.4), (443, 19.2)])) if k < 3 else None
    P.part("barrel", T([(200, 7.4), (414, 9.9)] if k < 3 else [(48, 8.4), (432, 9.6)])); P.part("sleeve", T([(46, 9.3), (201, 9.1)])) if k < 3 else None
    if k == 1:
        P.part("cap", T([(1174, 20.6), (1236, 20.6)])); P.part("housing", T([(537, 21), (562, 21)])); P.part("housing", T([(696, 21), (723, 21)])); P.part("bar", b([(203, 156), (418, 160), (418, 176), (207, 170)], -4.6, 4.6, .2)); P.part("handle", across([(-32, circ(Z(752), 96.3, 7.6, 7)), (-16, circ(Z(752), 96, 5, 7))])); P.part("trigger", b([(1127, 262), (1155, 262), (1142, 323), (1125, 334), (1136, 305)], -2.9, 2.9, .2))
    P.part("fsight", b([(79, 140), (79, 78), (86, 68), (104, 68), (111, 78), (113, 108), (133, 124), (133, 140)], -7.5, 7.5, .5) if k < 3 else b([(79, 140), (79, 70), (111, 70), (125, 140)], -7, 7, .1)); P.part("sleeve", b([(113, 155), (150, 172), (184, 202), (199, 202), (201, 155)], -4.8, 4.8, .3)) if k < 3 else None
    if k < 3: P.part("rsight", b([(904, 116), (904, 96), (930, 96), (930, 85), (945, 85), (962, 92), (979, 96), (979, 116)] if k == 1 else [(904, 116), (906, 93), (976, 93), (979, 116)], -10.5, 10.5, .2))
    P.part("housing", b([(545, 165), (566, 200), (567, 272), (558, 300), (666, 300), (653, 262), (668, 243), (704, 235), (723, 206), (724, 165)] if k < 3 else [(545, 165), (562, 300), (662, 300), (662, 243), (723, 206), (724, 165)], -WH, WH, .3))
    P.part("frame", b(FRAME, -WF, WF, 1.0) if k > 2 else b(FRAME, -WF, WF, .9), across([(-20, S(GUARD_I, .8)), (20, S(GUARD_I, .8))]))
    P.part("grip", b(GRIP, -GW + .6, GW - .6)); P.part("lower", b(LOWER, -WL, WL)); P.part("lower", b(BLOCK, -WB, WB)) if k < 3 else None
    if k < 3:
        for s_ in (-1, 1):
            P.part("hinge", across(sorted([(s_ * 6, circ(*G(HINGE), 14, n)), (s_ * 15, circ(*G(HINGE), 13, n))], key=lambda t: t[0]))); P.part("stock", tube([(s_ * 14.5, Y(236), Z(1310)), (s_ * 15.7, Y(276), Z(1800))], 4.4, (6, 4)[k - 1])); P.part("butt", b(BUTT_F + BUTT_R, *side(s_, 17, 21), .8)) if k == 1 else None
    else:
        P.part("stock", across([(-15, [G(q) for q in ((1300, 226), (1300, 244), (1800, 286), (1800, 266))]), (15, [G(q) for q in ((1300, 226), (1300, 244), (1800, 286), (1800, 266))])]))
    r_ = [G(q) for q in (BUTT_R if k == 1 else BUTT_R[::3])]; P.part("butt", across([(-20, r_ + [(z + 5, y) for z, y in r_][::-1]), (20, r_ + [(z + 5, y) for z, y in r_][::-1])]))
    P.part("w_mag", b([(580.5, 200), (655.5, 200), (657, 680), (582, 680)], -WM, WM, .1))
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("mp40%s.glb" % ("" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Worn blued steel all over, black ribbed grip."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    px, py = 46 + (567 - z) / K, 144 - (y - 95.5) / K
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / "mp40.glb"))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    grip, rnd, dark = is_("grip"), is_("round"), is_("inner")
    d = np.full(len(p), 1.0)
    d[~grip] = SF.edges(str(_HERE), mk(lambda q: q not in ("grip", "inner")), p[~grip], deg=22, reach=0.0014)
    d[grip] = SF.edges(str(_HERE), mk(lambda q: q == "grip"), p[grip], deg=28, reach=0.0014)
    mag = is_("mag", "w_mag")
    AO = np.where(mag, np.maximum(AO, .66), AO)                                                         # seen when they move
    AO = np.where(is_("bolt"), np.maximum(AO, .62), AO); AO = np.where(rnd, np.maximum(AO, .8), AO); AO = np.where(is_("button"), np.maximum(AO, .5), AO)
    c = np.zeros(p.shape) + np.array([53.0, 54.5, 58.0])
    for q, v in {"housing": (58, 59, 62), "lower": (43, 44.5, 48.5), "nut": (58, 57, 57), "barrel": (45, 47, 51), "sleeve": (56, 56, 57), "fsight": (47, 48, 51), "rsight": (62, 64, 68), "cap": (60, 61, 64), "muzzle": (50, 51, 54), "bar": (52, 52, 53), "frame": (64, 65, 66), "hinge": (60, 61, 62),
                 "stock": (60, 60, 61), "butt": (52, 52, 53), "trigger": (82, 81, 79), "button": (74, 74, 74), "screw": (98, 97, 95), "handle": (92, 91, 90), "bolt": (118, 119, 121), "guide": (78, 80, 83), "mag": (45, 47, 52), "w_mag": (45, 47, 52)}.items():
        c[is_(q)] = v
    metal = ~(grip | rnd | dark)
    tb = is_("rec") & (np.abs(px - 1074) > 26) & ~((z > 255) & (z < 326) & (x > 0) & (y > 100)) & (y > 99.4)      # the pressed strips along the tube: rubbed here and there, not a line from end to end
    d = np.where(tb, d + .0008 * ss(.56, .36, .6 * noise(p * (1, 1, .5), 60, 81) + .4 * noise(p, 210, 82)), d)
    eye = is_("cap", "frame") & (z < 26)                                                             # right before the eye when aiming: no bright specks
    for k, sheen, nicks, wear in ((eye, 1.25, .12, .8), (tb, 1.25, .6, .6), (metal & ~tb & ~eye, 1.25, .8, 1.0)):
        blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=sheen, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .42, AO)
    # ---- extractor and its groove in the port, knurled muzzle nut, button and screw head with fine cross cuts
    k = is_("bolt") & (z > 268) & (z < 314) & (y > 103.6) & (y < 108.4) & (x > 0); c[k] *= .52
    k = is_("muzzle") & (np.hypot(x, y - AX) > 8.6)
    a = np.degrees(np.arctan2(y[k] - AX, x[k])); cut = ((a / 6 + z[k] / 1.05) % 1 < .3) | ((a / 6 - z[k] / 1.05) % 1 < .3); c[k] *= np.where(cut, .62, 1.12)[:, None]; show.deeper(k, .15 * cut)
    k = is_("button") & (x < -15.6) & (np.hypot(px - 689, py - 210) * K < 7.9) & (np.hypot(px - 689, py - 210) * K > 2.4)
    cross = (((px + py) * K / 1.0) % 1 < .32) | (((px - py) * K / 1.0) % 1 < .32)
    c[k] *= np.where(cross[k], .60, 1.10)[:, None]; show.deeper(k, .15 * cross[k])
    k = is_("hinge") & (x < -16.6) & (np.hypot(px - HINGE[0], py - HINGE[1]) * K < 8.0); c[k] *= np.where(cross[k], .62, 1.10)[:, None]; show.deeper(k, .15 * cross[k])
    # ---- cartridge
    k = rnd
    if k.any():
        b = np.where((z[k] > 307.5)[:, None], np.array([146.0, 96.0, 66.0]), np.array([164.0, 130.0, 70.0]))
        c[k] = b * (.8 + .3 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 58 * AO[k])[:, None]
        show.brass(k, b, p, AO, noise)
    # ---- grip: black, 31 ribs across, smooth round the screw and along the edge
    k = grip
    if k.any():
        q, X, Yp, side, dd = p[k], px[k], py[k], np.abs(n[k, 0]), d[k] * 1e3
        tone = .5 * noise(q, 40, 11) + .3 * noise(q, 160, 12) + .2 * noise(q, 700, 13)
        b = np.array([34.0, 34.0, 36.0]) * (.72 + .56 * tone)[:, None]
        t = ((Yp - 299) / 5.8) % 1.0
        rib = np.where(t < .26, .34, np.where(t < .40, .78, np.where(t < .62, 1.62, 1.10)))
        f = ss(297, 299.5, Yp) * ss(480, 477, Yp) * ss(.35, .6, side) * ss(5.6, 6.2, np.hypot(X - 1276.5, Yp - 375) * K)
        b = b * (1 + (rib - 1) * f)[:, None]
        worn = f * (t > .40) * (t < .62) * ss(.45, .75, .6 * noise(q, 45, 14) + .4 * noise(q, 160, 15))
        b = mix(b, np.array([92.0, 91.0, 90.0]) * np.ones((len(q), 1)), .45 * worn)
        e = ss(1.0, .1, dd) * ss(.34, .62, .6 * noise(q, 90, 18) + .4 * noise(q, 380, 19)); b = mix(b, np.array([104.0, 102.0, 99.0]) * np.ones((len(q), 1)), .55 * e)
        dust = ss(.62, .28, AO[k]) * .25; b = mix(b, np.array([52.0, 47.0, 40.0]) * np.ones((len(q), 1)), dust)
        c[k] = b * ((.34 + .66 * AO[k]) * (.95 + .14 * n[k, 1]))[:, None] + (SF._studio_spec(n[k], np.full(len(q), .34)) * 38.0 * AO[k])[:, None]
        show.tell(k, .15 * (.85 + .3 * tone) * (1 - 2 * dust) * AO[k] ** .8, .40 + .10 * worn + .08 * e + .6 * dust, .24 * f * np.where(t < .26, 1, np.where(t < .40, .5, 0)))
    show.hole(c, dark, (12, 12, 13))
    # ---- stamps
    def mark(s, U, V, ratio, where, col, k_):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            t = SF.stamp(s, U[i], V[i], ratio) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t)
            show.deeper(i, .12 * t)
    top, left, lt = is_("cap") & (n[:, 1] > .4), n[:, 0] < -.5, (150, 151, 152)
    mark("MP40", (x + 8) / 16, (Z(1196) - z) / 5.0, 16 / 5.0, top, lt, .8); mark("ayf 43", (x + 5.5) / 11, (Z(1217) - z) / 3.2, 11 / 3.2, top, lt, .75)
    box = lambda a, b, t, u: ((px - a) / (b - a), (py - t) / (u - t), (b - a) / (u - t))
    mark("S", *box(1032, 1044, 116, 130), is_("rec") & left, lt, .8); mark("5346 b", *box(503, 533, 117, 126), is_("rec") & left, lt, .7); mark("5346", *box(348, 384, 137, 145), is_("barrel") & left, lt, .6)
    mark("5346", *box(588, 616, 178, 187), is_("housing") & left, lt, .6); mark("M.P.38u.40", *box(596, 644, 634, 645), mag & left, lt, .7); mark("ayf 43", *box(606, 634, 650, 659), mag & left, lt, .65)
    return np.clip(c, 0, 255)
