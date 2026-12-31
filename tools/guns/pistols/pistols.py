"""pistols.py : the four pistols we add, made again 2026-12-27. PISTOL = p38 | b34 | hp35 | m35a (Walther P38, Beretta M1934, Browning Hi-Power, French Modele 1935 A).
Drawn in the pixels of the photos named in mods/New_Pistols/README.txt, so the places, sights and clips of guns.py stay valid. The 1935 A: Commons "Pistolet SACM model 1935A-ILLU mod LEFT noBG"
(and "... RIGHT noBG", "Mle1935pistol", "M1935A-RustBlue-03"), pixels of the left photo on the 1024 x 768 screen; muzzle to tang 809 px = 189 mm. All four 4 % larger than life, like the game's own pistols.
Millimetres, x right, y up, z forward, before the small tilt that FRAMES adds."""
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

import cast as CA
import config
import shapes as SH
from cast import Script, across, along, at, circ, round_poly, tube, turn_x, turn_z

GUN = os.environ.get("PISTOL", "m35a").lower()
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 1.9, "fsight": 1.5, "hammer": 1.2, "mag": .55, "barrel": .8, "block": .7, "round": .8}
GAIN = {"p38": (1.19, 1.347), "b34": (1.209, 1.383), "hp35": (1.209, 1.329), "m35a": (1.265, 1.529)}[GUN]

# x0, y0 = the photo pixel at the gun's origin, millimetres a pixel, which way the photo looks, tilt in degrees, half the slide's width, the barrel's axis (pixel)
PX = {"p38": (650, 428, 216 / 1092 * 1.04, -1, -1.79, 14.0, 146), "b34": (498, 516, 152 / 992 * 1.04, -1, -1.34, 12.2, 182), "hp35": (411, 272, 200 / 749 * 1.04, 1, -1.34, 12.3, 54),
      "m35a": (480, 388, 189 / 809 * 1.04, -1, -1.34, 11.7, 172)}
X0, Y0, K, SX, TILT, HW, AXP = PX[GUN]
Z = lambda px: (px - X0) * K * SX
Y = lambda py: (Y0 - py) * K
G = lambda q: (Z(q[0]), Y(q[1]))
AX = Y(AXP)
_c, _s = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))


def _tilt(p, n):
    p, n = np.array(p, float), np.array(n, float)
    f = lambda v: np.stack([v[:, 0], v[:, 2] * _s + v[:, 1] * _c, v[:, 2] * _c - v[:, 1] * _s], -1)
    return f(p), f(n)


WLD = "w_" + GUN
FRAMES = {"fpv": (_tilt, {"fpv_weapon": None, "gunlock": ["slide", "rsight", "sfsight", "lever", "extractor"], "hammer": ["hammer"], "cock": ["trigger"], "pojistka": ["safety"], "magazine": ["mag", "mfloor", "round"]}),
          "world": (_tilt, {WLD: None})}


# --------------------------------------------------------------------------- shapes

def pts(q, r=0.0, n=3):
    """Photo points -> (z, y) in mm; a third number is the radius of that corner, r the radius of the others."""
    return round_poly([G(u) for u in q], [u[2] if len(u) > 2 else r for u in q], n)


def soft(q, r=1.0, n=3, k=3, lim=38.0):
    """Outline through the points q: bent smoothly where it turns gently, corners sharper than lim degrees kept and rounded with r mm."""
    p = [np.array(G(u)) for u in q]
    m = len(p)
    turn = lambda i: math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(p[i] - p[i - 1], p[(i + 1) % m] - p[i]) / (np.linalg.norm(p[i] - p[i - 1]) * np.linalg.norm(p[(i + 1) % m] - p[i])))))))
    sharp = [turn(i) > lim for i in range(m)]
    o, rad = [], []
    for i in range(m):
        b, c = p[i], p[(i + 1) % m]
        L_ = np.linalg.norm(c - b)
        u = lambda v: v / np.linalg.norm(v) * L_                                       # tangents as long as the piece itself: no loops where the points lie unevenly
        tb = c - b if sharp[i] else u(c - p[i - 1])
        tc = c - b if sharp[(i + 1) % m] else u(p[(i + 2) % m] - b)
        o.append(tuple(b)); rad.append(r if sharp[i] else 0.0)
        if L_ > 1.6 and not (sharp[i] and sharp[(i + 1) % m]):
            for j in range(1, k):
                t = j / k
                o.append(tuple((2 * t ** 3 - 3 * t * t + 1) * b + (t ** 3 - 2 * t * t + t) * tb + (3 * t * t - 2 * t ** 3) * c + (t ** 3 - t * t) * tc)); rad.append(0.0)
    return round_poly(o, rad, n)


def smooth(q, k=3):
    return [G(u) for u in CA.smooth([u[:2] for u in q], k)]


def body(p, x0, x1, b=0.4, m=1, b0=None):
    """Side outline p [(z, y)] from x0 to x1, both edges rounded with radius b in m steps (b0: the radius at x0)."""
    b0 = b if b0 is None else b0
    A = [i * math.pi / 2 / m for i in range(m + 1)]
    L = [(x0 + b0 * (1 - math.cos(t)), SH.inset(p, b0 * (1 - math.sin(t)))) for t in A] if b0 else [(x0, p)]
    R = [(x1 - b * (1 - math.cos(t)), SH.inset(p, b * (1 - math.sin(t)))) for t in A] if b else [(x1, p)]
    return across(L + R)


def both(half):
    """Section from its right half [(x, y)], bottom to top."""
    return half + [(-x, y) for x, y in half[::-1] if x > 1e-6]


def bar(half, a, b, c=0.5):
    """Bar with that section between the photo columns a and b, front and back edge broken by c mm."""
    z0, z1 = sorted((Z(a), Z(b)))
    ym = (half[0][1] + half[-1][1]) / 2
    s = [(x - c * min(1, x / 3) if x else 0.0, y + c * (1 if y < ym - 1 else -1 if y > ym + 1 else 0)) for x, y in half]
    return along([(z0, both(s)), (z0 + c, both(half)), (z1 - c, both(half)), (z1, both(s))] if c else [(z0, both(half)), (z1, both(half))])


def hole(q, x0=-40.0, x1=40.0):
    """Cutter with a side outline of photo points."""
    p = [G(u) for u in q]
    return across([(x0, p), (x1, p)])


def strap(q, t, h, k=3):
    """Trigger guard: a strip t thick and 2 h wide along the photo points q, its edges rounded."""
    p = np.array(smooth(q, k))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    s = lambda w: [tuple(v) for v in p + n * w / 2] + [tuple(v) for v in (p - n * w / 2)[::-1]]
    return across([(-h, s(t * .45)), (-h + .35, s(t * .78)), (-h + .9, s(t)), (h - .9, s(t)), (h - .35, s(t * .78)), (h, s(t * .45))])


def disc(P, name, q, r, x0, x1, dome=0.0, n=28, slot=None):
    """Round head on the side of the gun, from x0 (inside) to x1; slot = its angle."""
    z, y = G(q)
    s = 1 if x1 > x0 else -1
    pr = [(x0, r), (x1 - s * (.35 + dome), r), (x1 - s * dome, r - .35)] + ([(x1 - s * dome * .35, r * .62), (x1, r * .2)] if dome else [])
    P.part(name, across([(x, circ(z, y, w, n)) for x, w in sorted(pr)]), *(["box(%.2f,2.0,%.2f) | rot(0,%d,0)" % (2.4 * r, max(.8, r * .26), slot) + at(x1 + s * .45, y, z)] if slot is not None else []))


def knurl(P, name, q, r, x0, x1, n=20, d=.35):
    z, y = G(q)
    f = lambda w: [((w - (d if j % 2 else 0)) * math.cos(math.pi * j / n) + z, (w - (d if j % 2 else 0)) * math.sin(math.pi * j / n) + y) for j in range(2 * n)]
    s = 1 if x1 > x0 else -1
    P.part(name, across(sorted([(x0, f(r)), (x1 - s * .5, f(r)), (x1, f(r - .5))])))


def barrel(P, prof, bore, n=48):
    """prof [(photo column, r)], muzzle last; bored from the front."""
    zm = Z(prof[-1][0])
    P.part("barrel", turn_z(sorted((Z(a), r) for a, r in prof), n, 0.0, AX), turn_z([(zm - 26.0, bore), (zm - .9, bore), (zm + .2, bore + .9)], 28, 0.0, AX))


def cartridge(P, back, tip, py, r, neck):
    """One round on top of the magazine: photo columns of its base, mouth and tip."""
    a, m, t = Z(back), Z(neck), Z(tip)
    P.part("round", turn_z([(a, r - .5), (a + .4, r), (a + 1.4, r), (a + 1.8, r - .7), (a + 2.6, r - .7), (a + 3.0, r), (m, r - .15)], 24, 0.0, Y(py)))
    P.part("round", turn_z([(m - .2, r - .35)] + [(m + (t - m) * u, (r - .35) * math.sqrt(max(.02, 1 - u ** 2.4))) for u in (.2, .4, .6, .75, .87, .95, 1.0)], 24, 0.0, Y(py)))


def notch_sight(P, name, q, h, w, d):
    """Rear sight: side outline q, h half wide, a square notch w wide and d deep."""
    p = pts(q, .3, 2)
    top = max(v for _, v in p)
    P.part(name, body(p, -h, h, .3), "box(30.0,%.2f,%.2f)" % (w, 2 * d) + at(0.0, top, sum(u for u, _ in p) / len(p)))


# --------------------------------------------------------------------------- Walther P38

FB, FK = (0.8 if GUN == "b34" else 1.0), 3                    # rounding of the frame, steps between two points
P38 = dict(
    frame=[(1088, 229), (424, 224), (428, 250), (455, 263), (475, 283), (523, 297), (552, 315), (576, 345), (590, 330), (612, 312), (640, 304), (700, 301), (780, 303), (808, 312), (826, 335), (833, 370), (826, 410), (808, 432), (845, 455), (861, 482),
           (908, 685), (907, 703), (897, 729), (896, 741), (1058, 741), (1062, 420), (1062, 335), (1098, 306), (1121, 302), (1170, 286), (1183, 275), (1186, 266), (1183, 260), (1159, 245), (1147, 232), (1136, 212)],
    grip=[(850, 190), (1112, 190), (1121, 246), (1118, 272), (1104, 303), (1092, 325), (1084, 357), (1084, 376), (1091, 403), (1133, 492), (1151, 539), (1163, 581), (1172, 655), (1171, 712), (1166, 790), (900, 790), (905, 735), (912, 700), (905, 650), (886, 580),
          (866, 490), (849, 400), (846, 310), (848, 250)],
    guard=[(520, 292), (548, 314), (568, 338), (579, 362), (586, 390), (600, 414), (625, 433), (655, 443), (690, 447), (725, 446), (765, 440), (800, 436), (830, 442), (850, 456)],
    trigger=[(694, 298), (732, 298), (734, 330), (728, 362), (714, 390), (694, 408), (668, 418), (648, 419), (642, 411), (650, 406), (674, 403), (694, 388), (706, 362), (709, 330)],
    hammer=[(1090, 214), (1086, 160), (1094, 122), (1106, 115), (1123, 116), (1146, 103), (1168, 106), (1177, 115), (1177, 119), (1152, 128), (1140, 137), (1132, 152), (1129, 174), (1132, 214)],
    mag=[(806, 205), (968, 205), (1010, 390), (1093, 742), (930, 742), (850, 390)],
    floor=[(880, 745), (884, 751), (902, 754), (960, 754), (1060, 757), (1098, 756), (1098, 742), (884, 742)],
    slot=[(1032, 640), (1062, 622), (1086, 632), (1112, 668), (1124, 700), (1124, 736), (1086, 738), (1052, 712), (1030, 680)])


def p38(P):
    q, yb = P38, Y(226)
    rear = [(HW - .7, yb), (HW, yb + .7), (HW, Y(146)), (HW - .5, Y(142)), (11.7, Y(139)), (11.2, Y(134)), (10.7, Y(114)), (9.6, Y(102)), (7.4, Y(95)), (3.6, Y(92.6)), (0.0, Y(92))]
    mid = [(HW - .7, yb), (HW, yb + .7), (HW, Y(156)), (HW - .5, Y(151)), (12.6, Y(149.5)), (9.4, Y(149.5)), (8.6, Y(152)), (7.0, Y(160)), (0.0, Y(161))]
    front = [(HW - .7, yb), (HW, yb + .7), (HW, Y(136)), (13.2, Y(126)), (11.0, Y(108)), (8.4, Y(99)), (5.0, Y(95.4)), (2.4, Y(94.6)), (0.0, Y(94.4))]
    back = hole([(1140, 236), (1129, 190), (1112, 138), (1091, 92), (1089, 60), (1240, 60), (1240, 236)])
    slotc = "box(60.0,8.8,60.0)" + at(0.0, Y(150) + 14.0, Z(1112) - 14.0)
    bore = turn_z([(Z(726), 7.6), (Z(420), 7.6)][::-1] if SX > 0 else [(Z(726), 7.6), (Z(420), 7.6)], 40, 0.0, AX)
    grooves = [hole([(a - 2.5, 146), (a + 2.5, 146), (a + 11.5, 224), (a + 6.5, 224)], *sorted((s * (HW - .5), s * (HW + 3)))) for a in range(1000, 1116, 10) for s in (-1, 1)]
    P.part("slide", bar(rear, 722, 1146, .6), back, slotc, *grooves)
    P.part("slide", bar(mid, 478, 734, 0.0))
    P.part("slide", bar(front, 427, 490, .7), bore)
    for s in (-1, 1):                                                                             # raised rails beside the open barrel
        P.part("slide", body(pts([(488, 151), (722, 151), (722, 141), (706, 140), (504, 140), (488, 143)], .4, 2), *sorted((s * 9.6, s * 12.6)), .5))
    barrel(P, [(830, 7.0), (424, 7.3), (184, 6.6), (182, 7.5), (178, 7.8), (98, 7.8), (92, 7.2)], 4.7)
    P.part("block", body(pts([(735, 112), (930, 112), (930, 190), (735, 190)], .8, 2), -8.6, 8.6, .8))
    P.part("fsight", body(smooth([(168, 116), (158, 98), (150, 82), (145, 70), (131, 73), (113, 83), (106, 92), (104, 114)], 2), -1.55, 1.55, .3))
    P.part("fsight", body(pts([(172, 118), (163, 103), (106, 103), (100, 118)], .6, 2), -3.6, 3.6, .7, 2))
    notch_sight(P, "rsight", [(1030, 98), (1031, 90), (1046, 73), (1068, 73), (1071, 98)], 6.9, 2.9, 1.9)
    # frame, guard, wrap-round grip with the cup for the sling loop
    P.part("frame", body(soft(q["frame"], .9, 2, FK), -11.2, 11.2, FB, 3))
    P.part("frame", strap(q["guard"], 2.9, 4.7))
    g = smooth(q["grip"] + q["grip"][:1], 2)[:-1]
    cup = across([(-22.0, pts(q["slot"], 2.0, 3)), (-12.2, pts(q["slot"], 2.0, 3)), (-11.5, SH.inset(pts(q["slot"], 2.0, 3), 1.6))])
    P.part("grip", body(g, -13.0, 14.8, 4.6, 5, 3.6), cup, hole([(780, 160), (1260, 160), (1260, 233), (780, 233)]), hole([(780, 741), (1260, 741), (1260, 830), (780, 830)]))
    P.part("loop", tube([(-8.0, Y(706), Z(1042)), (-10.6, Y(707), Z(1045)), (-12.4, Y(703), Z(1054)), (-12.8, Y(694), Z(1076)), (-12.4, Y(684), Z(1100)), (-10.6, Y(679), Z(1110)), (-8.0, Y(678), Z(1113))], 1.15, 12))
    for s in (-1, 1):
        e = 12.9 if s < 0 else 14.7
        disc(P, "screw", (1055, 458), 4.4, s * (e - 2.4), s * (e + .4), .3, 30, 35 * s)
        P.part("grip", across([(x, circ(*G((1055, 458)), r, 30)) for x, r in sorted([(s * (e - 2.4), 6.0), (s * (e - .1), 5.7), (s * (e + .25), 5.2)])]), across([(x, circ(*G((1055, 458)), 4.5, 24)) for x in (-20, 20)]))
    P.part("trigger", body(smooth(q["trigger"] + q["trigger"][:1], 2)[:-1], -4.1, 4.1, 1.2, 3))
    P.part("hammer", body(pts(q["hammer"], .8, 3), -3.9, 3.9, .8, 2), *[hole([(1136 + 7 * k, 98), (1139 + 7 * k, 98), (1141 + 7 * k, 108), (1138 + 7 * k, 108)]) for k in range(6)])
    P.part("mag", body(pts(q["mag"], .8, 2), -7.4, 7.4, 1.6, 2))
    P.part("mfloor", body(pts(q["floor"], .5, 2), -10.2, 10.2, .7))
    P.part("frame", body(pts([(1076, 744), (1118, 742), (1160, 738), (1167, 717), (1173, 722), (1169, 743), (1161, 758), (1144, 771), (1119, 771), (1087, 767)], .8, 2), -6.0, 6.0, .8, 2))
    cartridge(P, 950, 818, 190, 4.9, 860)
    # safety on the slide, slide catch, take-down lever, trigger-bar plate, extractor
    disc(P, "lever", (1004, 141), 6.0, -10.0, -HW - 4.0, 1.6, 36)
    P.part("lever", body(pts([(1003, 130), (1003, 155), (985, 162), (930, 163, 1.5), (898, 164, .6), (898, 148, .6), (950, 145), (975, 136)], .6, 3), -HW - 2.6, -HW + .4, .4), *[hole([(a, 140), (a + 3, 140), (a + 3, 170), (a, 170)], -HW - 6, -HW - 2.2) for a in (902, 909, 916, 923, 930)])
    P.part("frame", body(pts([(474, 234), (586, 232), (588, 262), (560, 268), (506, 268), (490, 262), (472, 244)], .8, 3), -12.9, -10.5, .6), *[hole([(a, 228), (a + 3.4, 228), (a + 3.4, 270), (a, 270)], -16, -12.4) for a in (556, 563, 570, 577)])
    P.part("safety", body(pts([(794, 268), (812, 240), (852, 234), (856, 262), (876, 272), (876, 284), (836, 280), (800, 276)], .8, 3), -14.4, -10.5, .7, 2))
    P.part("frame", body(pts([(708, 292), (716, 268), (738, 254), (760, 236), (806, 236), (796, 266), (776, 284), (735, 293)], .8, 3), -12.1, -10.5, .35))
    P.part("frame", body(pts([(690, 236), (842, 236), (842, 272), (690, 272)], .8, 2), 10.5, 11.9, .35))
    disc(P, "screw", (720, 279), 2.5, -11.0, -13.0, .5, 20)
    disc(P, "screw", (512, 250), 2.7, 10.5, 12.4, .5, 20)
    P.part("extractor", body(pts([(746, 110), (812, 110), (812, 126), (746, 126)], .6, 2), 9.4, 11.5, .3))


# --------------------------------------------------------------------------- Beretta M1934

B34 = dict(
    frame=[(1034, 240), (266, 240), (268, 306), (270, 319), (285, 321), (416, 323), (440, 328), (458, 342), (478, 350), (498, 350), (520, 338), (550, 331), (590, 329), (640, 331), (672, 345), (697, 376), (706, 420), (712, 470), (706, 505), (719, 527), (738, 543),
           (752, 567), (761, 592), (800, 811), (1096, 808), (1115, 775), (1121, 752), (1114, 708), (1096, 660), (1060, 564), (1030, 480), (1014, 421), (1012, 390), (1018, 372), (1032, 356), (1058, 345), (1090, 342), (1107, 331), (1078, 312), (1062, 294), (1050, 266)],
    panel=[(790, 258), (955, 258), (962, 300), (974, 350), (997, 430), (1020, 500), (1058, 600), (1092, 700), (1090, 740), (1070, 797), (826, 797), (818, 770), (800, 640), (780, 480), (762, 350), (772, 322), (786, 300)],
    inner=[(806, 280), (938, 276), (960, 360), (1000, 480), (1052, 640), (1056, 668), (1010, 694), (975, 742), (848, 746), (842, 690), (818, 540), (792, 370), (784, 346), (802, 318)],
    cup=[(1000, 797), (1008, 745), (1040, 705), (1080, 690), (1097, 703), (1091, 752), (1072, 799)],
    guard=[(462, 336), (476, 356), (483, 385), (486, 425), (492, 455), (506, 478), (526, 495), (552, 503), (590, 505), (640, 506), (690, 508), (716, 522)],
    trigger=[(588, 320), (676, 324), (700, 372), (706, 430), (700, 490), (640, 498), (606, 496), (604, 489), (620, 472), (632, 445), (635, 410), (631, 378), (617, 350)],
    hammer=[(1000, 262), (994, 200), (1006, 172), (1022, 186), (1040, 190), (1034, 214), (1036, 262)],
    mag=[(716, 232), (866, 232), (880, 330), (925, 520), (990, 810), (822, 810), (776, 560), (736, 340)],
    floor=[(990, 812), (990, 840), (900, 842), (838, 846), (810, 866), (780, 890), (752, 908), (732, 910), (725, 900), (746, 882), (768, 856), (782, 830), (790, 812)])


DEPTH, INNER_R = float(os.environ.get("B34_DEPTH", .61)), float(os.environ.get("B34_R", 1.0))


def b34(P):
    q, yb = B34, Y(240)
    rear = [(HW - .7, yb), (HW, yb + .7), (HW, Y(156)), (11.9, Y(148)), (10.9, Y(134)), (9.0, Y(121)), (6.4, Y(113.5)), (3.4, Y(111.2)), (0.0, Y(110.6))]
    mid = [(HW - .7, yb), (HW, yb + .7), (HW, Y(156)), (11.9, Y(149)), (11.3, Y(145)), (10.4, Y(142.6)), (8.6, Y(142)), (7.9, Y(146)), (7.4, Y(188)), (0.0, Y(189))]
    front = [(6.4, Y(307)), (9.0, Y(302)), (10.0, Y(290)), (10.3, Y(252)), (HW - .5, Y(238)), (HW, Y(222)), (HW, Y(170)), (11.0, Y(148)), (9.0, Y(130)), (5.6, Y(118)), (2.6, Y(114.6)), (0.0, Y(114))]
    bore = turn_z([(Z(700), 7.5), (Z(150), 7.5)], 40, 0.0, AX)
    P.part("slide", bar(rear, 640, 1040, .6), hole([(1040, 246), (1033, 236), (1014, 205), (993, 162), (968, 109), (966, 60), (1140, 60), (1140, 246)]), hole([(600, 50), (700, 50), (690, 109), (681, 112), (662, 131), (648, 141), (639, 142), (600, 142)]), bore,
           "box(60.0,8.6,60.0)" + at(0.0, Y(172) + 14.0, Z(1010) - 14.0),
           *[hole([(a - 3.9, 145), (a + 3.9, 145), (a + 3.9, 233), (a - 3.9, 233)], *sorted((s * (HW - .75), s * (HW + 3)))) for a in [775 + 14.2 * i for i in range(13)] for s in (-1, 1)])
    P.part("slide", bar(mid, 254, 666, 0.0))
    P.part("slide", bar(front, 161, 271, .9), bore, turn_z([(Z(232), 3.6), (Z(140), 3.6)], 24, 0.0, Y(276)))
    P.part("rod", turn_z([(Z(330), 3.1), (Z(154), 3.1), (Z(152), 2.6)], 24, 0.0, Y(276)))
    barrel(P, [(760, 7.0), (160, 7.2), (124, 7.2), (117, 6.6)], 4.7)
    P.part("sfsight", body(smooth([(160, 122), (166, 110), (178, 106), (200, 104), (229, 103), (236, 122)], 2), -1.45, 1.45, .3))
    notch_sight(P, "rsight", [(910, 115), (920, 109), (926, 103), (926, 95), (935, 95), (936, 108), (946, 115)], 5.4, 2.6, 1.5)
    P.part("frame", body(soft(q["frame"], .9, 2, FK), -11.4, 11.4, FB, 3))
    P.part("frame", strap(q["guard"], 2.7, 4.7))
    ip, pn = pts(q["inner"], INNER_R, 3), soft(q["panel"], 1.2, 3)
    for s in (-1, 1):
        e = 13.2 if s < 0 else 15.0
        P.part("grip", body(pn, *sorted((s * 10.6, s * e)), 1.4 if s > 0 else .3, 3, .3 if s > 0 else 1.4),
               across([(x, ip) for x in sorted((s * (e - DEPTH), s * 18.0))]), *([across([(-20.0, pts(q["cup"], 1.5, 3)), (-11.6, pts(q["cup"], 1.5, 3))])] if s < 0 else []))
        disc(P, "medal", (937, 655), 8.6, s * (e - 1.6), s * (e - .15), 0.0, 40)
        disc(P, "washer", (969, 527), 5.4, s * (e - 1.6), s * (e + .05), 0.0, 32)
        disc(P, "screw", (969, 527), 3.1, s * (e - 1.6), s * (e + .5), .3, 24, 40 * s)
    P.part("loop", tube([(-9.6, Y(792), Z(1028)), (-12.4, Y(791), Z(1031)), (-14.0, Y(785), Z(1040)), (-14.6, Y(763), Z(1062)), (-14.0, Y(741), Z(1084)), (-12.4, Y(735), Z(1091)), (-9.6, Y(733), Z(1094))], 1.1, 12))
    P.part("trigger", body(smooth(q["trigger"] + q["trigger"][:1], 2)[:-1], -3.7, 3.7, 1.1, 3))
    P.part("hammer", body(pts(q["hammer"], .8, 3), -3.5, 3.5, .5))
    z, y = G((1036, 158))
    f = lambda r: [((r - (.25 if j % 2 else 0)) * math.cos(math.pi * j / 26) + z, (r - (.25 if j % 2 else 0)) * math.sin(math.pi * j / 26) + y) for j in range(52)]
    P.part("hammer", across([(-3.6, f(4.7)), (-3.0, f(5.3)), (3.0, f(5.3)), (3.6, f(4.7))]), across([(-9.0, circ(z, y, 2.5, 24)), (9.0, circ(z, y, 2.5, 24))]))
    P.part("mag", body(pts(q["mag"], .8, 2), -6.8, 6.8, 1.5, 2))
    P.part("mfloor", body(pts(q["floor"], 1.0, 3), -8.7, 8.7, 1.1, 2), *[hole([(a, b), (a + 4, b + 3), (a + 1, b + 7), (a - 3, b + 4)]) for a, b in ((731, 889), (738, 883), (745, 876), (751, 869))])
    P.part("frame", body(pts([(992, 806), (1102, 806), (1098, 820), (1060, 842), (1024, 854), (992, 850), (978, 840), (992, 830)], .8, 2), -6.0, 6.0, .8, 2), *[hole([(1000 + 11 * i, 858 - 3.2 * i ** 1.15), (1004 + 11 * i, 857 - 3.2 * i ** 1.15), (1002 + 11 * i, 849 - 3.4 * i ** 1.15)]) for i in range(9)])
    cartridge(P, 846, 730, 222, 4.7, 768)
    knurl(P, "safety", (600, 267), 4.4, -11.0, -15.0, 16)
    P.part("safety", body(pts([(600, 247), (672, 247), (690, 254, 3), (696, 268, 3), (690, 282, 3), (672, 291), (640, 291), (600, 288)], 1.0, 3), -13.0, -11.0, .5))
    disc(P, "pin", (590, 268), 4.3, 10.5, 12.6, .4, 28)
    disc(P, "pin", (598, 317), 1.6, -10.5, -11.9, .3, 16)
    disc(P, "red", (727, 268), 1.9, -10.5, -11.5, 0.0, 18)


# --------------------------------------------------------------------------- Browning Hi-Power (Inglis)

LR = lambda u: (761 - (u[0] - 21) * .882, 10 + (u[1] - 10) * .882 - (761 - (u[0] - 21) * .882 - 148) * .0235, *u[2:])          # a point of the left-side photo in the right one's pixels
HP = dict(
    frame=[(75, 96), (597, 93), (597, 146), (591, 155), (501, 159), (477, 162), (462, 167), (448, 174), (436, 172), (422, 163), (405, 157), (345, 157), (325, 164), (300, 174), (286, 182), (281, 200), (280, 238), (290, 252), (285, 263), (269, 269), (251, 288), (242, 308),
           (215, 419), (204, 473), (90, 477), (48, 477), (22, 474), (15, 459), (16, 446), (36, 376), (48, 339), (59, 312), (76, 276), (98, 236), (101, 215), (98, 188), (88, 172), (67, 155), (46, 149), (38, 139), (43, 132), (60, 133), (70, 122), (74, 108)],
    panel=[(136, 127), (252, 125), (247, 165), (232, 216), (214, 300), (192, 392), (173, 473), (30, 474), (19, 462), (21, 446), (41, 377), (63, 315), (82, 276), (104, 236), (112, 205), (122, 160)],
    field=[(146, 146), (221, 145), (219, 185), (207, 260), (180, 370), (160, 446), (40, 446), (60, 372), (86, 302), (120, 235), (134, 185)],
    guard=[(474, 161), (449, 182), (441, 203), (436, 225), (425, 240), (409, 249), (390, 253), (340, 255), (297, 256), (278, 264)],
    trigger=[(296, 162), (326, 160), (327, 185), (333, 212), (345, 233), (368, 247), (364, 250), (341, 241), (323, 224), (312, 198), (302, 182)],
    hammer=[(82, 124), (80, 104), (66, 74), (50, 62), (56, 46), (74, 52), (90, 78), (104, 104), (104, 124)],
    mag=[(140, 96), (258, 96), (222, 256), (172, 478), (52, 478), (103, 256)],
    floor=[(44, 478), (60, 494), (90, 497), (172, 493), (206, 490), (214, 484), (212, 478)])


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


HP_D, HP_R, HP_P = (float(v) for v in os.environ.get("HP_CUT", ".53 1.0 2.0").split())


def hp35(P):
    q, yb, yt, rt = HP, Y(95), Y(28), 7.5
    main = [(HW - .7, yb), (HW, yb + .7), (HW, yt - rt)] + arc(HW - rt, yt - rt, rt, 0, 90, 7)[1:] + [(0.0, yt + .05)]
    up = [(HW - 1.4, Y(76)), (HW - .5, Y(73)), (HW - .5, yt + .6 - rt)] + arc(HW - .5 - rt, yt + .6 - rt, rt, 0, 90, 7)[1:] + [(0.0, yt + .65)]
    low = [(7.0, Y(143)), (8.6, Y(141)), (9.8, Y(134)), (9.9, Y(94)), (10.4, Y(80)), (10.4, Y(74)), (0.0, Y(73))]
    port = across([(-4.6, [G(u) for u in ((318, 10), (426, 10), (426, 60), (419, 67), (326, 67), (318, 60))]), (30.0, [G(u) for u in ((318, 10), (426, 10), (426, 60), (419, 67), (326, 67), (318, 60))])])
    bore = turn_z([(Z(330), 7.0), (Z(770), 7.0)], 40, 0.0, AX)
    P.part("slide", bar(main, 72, 602, .5), hole([(60, 100), (76, 97), (93, 26), (93, 0), (40, 0), (40, 100)]), "box(60.0,8.4,60.0)" + at(0.0, Y(72) + 24.0, Z(100) - 30.0), port, bore,
           *[hole([(a - 2.3, 36), (a + 2.3, 36), (a + 2.3, 91), (a - 2.3, 91)], *sorted((s * (HW - .6), s * (HW + 3)))) for a in [154 + 8 * i for i in range(16)] for s in (-1, 1)])
    P.part("slide", bar(up, 598, 761, .8), bore)
    P.part("slide", bar(low, 611, 761, .8), bore, turn_z([(Z(700), 3.9), (Z(770), 3.9)], 28, 0.0, Y(116)))
    P.part("rod", turn_z([(Z(560), 3.4), (Z(758), 3.4), (Z(760), 2.8)], 24, 0.0, Y(116)))
    barrel(P, [(300, 6.7), (758, 6.7), (763, 6.0)], 4.6)
    hood = [(8.0, Y(70)), (HW - 2.3, Y(66)), (HW - 2.3, yt - rt)] + arc(HW - 2.3 - rt + 1.4, yt - rt, rt - 1.4, 0, 90, 6)[1:] + [(0.0, yt - 1.35)]
    P.part("block", bar(hood, 319, 425, 0.0))
    P.part("sfsight", body(smooth([(710, 30), (714, 20), (721, 12), (730, 9), (739, 12), (745, 20), (749, 30)], 3), -1.6, 1.6, .3))
    notch_sight(P, "rsight", [(116, 32), (120, 21), (128, 17), (131, 8), (138, 8), (141, 17), (146, 21), (150, 32)], 5.7, 2.9, 1.7)
    P.part("frame", body(soft(q["frame"], 1.0, 2), -11.6, 11.6, 1.5, 3))
    P.part("frame", strap(q["guard"], 2.8, 4.7))
    pn, fd = soft(q["panel"], HP_P, 3), pts(q["field"], HP_R, 3)
    for s in (-1, 1):
        e = 13.3 if s < 0 else 15.8                                                              # the left one thinner: the game's thumb lies there
        P.part("grip", body(pn, *sorted((s * 10.4, s * e)), 1.7 if s > 0 else .3, 4, .3 if s > 0 else 1.7), across([(x, fd) for x in sorted((s * (e - HP_D), s * 19.0))]))
        z = (93, 296) if s > 0 else (93, 296)
        disc(P, "screw", z, 3.5, s * (e - 2.4), s * (e + .35), .3, 26, 30 * s)
        P.part("grip", across(sorted([(s * (e - 2.4), circ(*G(z), 5.0, 30)), (s * (e - .08), circ(*G(z), 4.8, 30))])), across([(x, circ(*G(z), 3.6, 24)) for x in (-22, 22)]))
    P.part("trigger", body(smooth(q["trigger"] + q["trigger"][:1], 2)[:-1], -3.6, 3.6, .55, 2))
    P.part("hammer", body(pts(q["hammer"], 1.0, 3), -3.4, 3.4, .5))
    z, y = G((47, 50))
    f = lambda r: [((r - (.22 if j % 2 else 0)) * math.cos(math.pi * j / 26) + z, (r - (.22 if j % 2 else 0)) * math.sin(math.pi * j / 26) + y) for j in range(52)]
    P.part("hammer", across([(-3.6, f(4.6)), (-3.0, f(5.2)), (3.0, f(5.2)), (3.6, f(4.6))]), across([(-9.0, circ(z, y, 2.0, 24)), (9.0, circ(z, y, 2.0, 24))]))
    P.part("mag", body(pts(q["mag"], .8, 2), -9.6, 9.6, 2.0, 2))
    P.part("mfloor", body(pts(q["floor"], .8, 2), -10.7, 10.7, .9, 2))
    cartridge(P, 150, 262, 88, 4.9, 228)
    P.part("frame", body([G(LR(u)) for u in ((430, 118), (556, 120), (562, 113), (600, 113), (603, 136), (566, 139), (556, 142), (520, 143), (430, 141))], -HW - 1.9, -HW + 1.0, .6, 2),
           *[across([(-HW - 5, [G(LR(u)) for u in ((a, 108), (a + 3, 108), (a + 3, 140), (a, 140))]), (-HW - 1.4, [G(LR(u)) for u in ((a, 108), (a + 3, 108), (a + 3, 140), (a, 140))])]) for a in (566, 573, 580, 587, 594)])
    disc(P, "frame", LR((400, 115)), 6.8, -HW + 1.0, -HW - 2.0, .5, 36)
    P.part("safety", body([G(LR(u)) for u in ((722, 128), (738, 126), (772, 126), (774, 153), (735, 155), (726, 142))], -15.6, -11.4, .7, 2),
           *[across([(-20, [G(LR(u)) for u in ((a, 118), (a + 3, 118), (a + 3, 160), (a, 160))]), (-15.1, [G(LR(u)) for u in ((a, 118), (a + 3, 118), (a + 3, 160), (a, 160))])]) for a in (735, 742, 749, 756, 763)])
    P.part("safety", body([G(LR(u)) for u in ((722, 150), (730, 122), (748, 117), (785, 124), (795, 138), (785, 150), (750, 158))], -12.6, -11.2, .3))
    knurl(P, "pin", LR((597, 254)), 4.2, -10.8, -14.4, 14)
    for u, w, r in ((390, 105, 2.6), (93, 118, 2.1), (340, 138, 1.6)):
        disc(P, "pin", (u, w), r, 10.6, 12.7, .4, 20)
    P.part("pin", body(pts([(233, 212), (244, 204), (262, 203), (273, 210), (273, 226), (258, 232), (240, 226)], 1.5, 3), 11.0, 12.3, .3))
    disc(P, "screw", (263, 218), 2.4, 11.0, 13.0, .2, 20, 80)
    x, y = LR((845, 520))                                                                      # lanyard ring at the heel
    zc, yc = Z(x), Y(y)
    disc(P, "loop", LR((846, 518)), 3.0, -9.0, -14.6, .8, 22)
    P.part("loop", tube([(-14.2, yc - 1.0 - 6.6 + 6.6 * math.cos(a), zc - 1.5 + 5.0 * math.sin(a)) for a in (2 * math.pi * k / 26 for k in range(27))], 1.0, 9))


# --------------------------------------------------------------------------- Modele 1935 A

M35 = dict(
    frame=[(165, 207), (858, 208), (866, 220), (880, 233), (897, 242), (908, 249, 1.0), (910, 257, 1.0), (906, 264, 1.0), (893, 265), (874, 267), (856, 279), (841, 297), (832, 316), (829, 337), (833, 361), (848, 388), (872, 424), (891, 465), (907, 515), (919, 565), (924, 592),
           (921, 608, 1.5), (906, 616, 1.0), (770, 641), (735, 642), (721, 621), (717, 575), (701, 511), (676, 447), (652, 408), (627, 385), (604, 370), (611, 356), (613, 330), (610, 304), (599, 284), (581, 272), (552, 268), (500, 268), (462, 270), (440, 272), (424, 266), (400, 263), (166, 262)],
    panel=[(668, 220), (842, 222), (845, 236), (836, 262), (826, 286), (821, 312), (822, 340), (833, 368), (856, 403), (879, 446), (896, 494), (908, 546), (914, 585), (910, 611), (770, 639), (750, 590), (727, 520), (702, 446), (674, 372), (652, 318), (636, 277), (651, 252)],
    guard=[(430, 266), (447, 279), (456, 300), (459, 326), (466, 346), (482, 360), (508, 366), (560, 367), (606, 368), (625, 384)],
    trigger=[(552, 268), (561, 292), (560, 316), (551, 334), (538, 348), (541, 354), (560, 357), (580, 353), (595, 338), (604, 314), (604, 290), (598, 268)],
    hammer=[(800, 244), (832, 244), (846, 222), (858, 200), (862, 178), (858, 162), (849, 154), (839, 157), (834, 170), (836, 188), (826, 208), (806, 222)],
    mag=[(628, 215), (764, 215), (868, 620), (738, 640)],
    floor=[(706, 626), (722, 624), (725, 636), (770, 640), (905, 615), (907, 621), (773, 647), (713, 645), (706, 640)],
    hump=[(740, 208), (740, 137), (762, 136), (775, 132), (784, 126), (806, 123), (824, 127), (840, 135), (850, 148), (855, 166), (858, 208)],
    cup=[(868, 607), (866, 578), (877, 558), (900, 551), (918, 556), (930, 600), (918, 622)])


def m35a(P):
    q, yb = M35, Y(208)
    w = HW - .7
    sec = [(HW - .6, yb), (HW, yb + .6), (HW, Y(185)), (HW - .2, Y(183)), (w, Y(182)), (w, Y(156)), (w - .4, Y(151.5)), (w - 2.2, Y(144.5)), (w - 4.6, Y(139)), (w - 7.2, Y(136)), (0.0, Y(135))]
    nose = [(8.2, Y(256)), (9.4, Y(253)), (10.2, Y(246)), (10.4, Y(210)), (w, Y(205)), (w, Y(156)), (w - .4, Y(151.5)), (w - 2.2, Y(144.5)), (w - 4.6, Y(139)), (w - 7.2, Y(136)), (0.0, Y(135))]
    bore = turn_z([(Z(560), 6.5), (Z(90), 6.5)], 40, 0.0, AX)
    boat = [(415, 120), (547, 120), (547, 141), (540, 158), (528, 169), (512, 174), (448, 174), (433, 169), (421, 158), (415, 141)]
    port = across([(-3.6, [G(u) for u in boat]), (30.0, [G(u) for u in boat])])
    P.part("slide", bar(sec, 160, 786, .4), port, bore, *[hole([(a - 1.05, 184.5), (a + 1.05, 184.5), (a + 1.05, 206), (a - 1.05, 206)], *sorted((s * (HW - .45), s * (HW + 3)))) for a in [692 + 3.6 * i for i in range(19)] for s in (-1, 1)])
    P.part("slide", bar(nose, 101, 166, .8), bore, turn_z([(Z(150), 3.7), (Z(90), 3.7)], 28, 0.0, Y(232)))
    P.part("rod", turn_z([(Z(230), 3.2), (Z(104), 3.2), (Z(102), 2.6)], 24, 0.0, Y(232)))
    slot = "box(60.0,8.0,60.0)" + at(0.0, Y(212) + 30.0, Z(836) - 30.0)
    P.part("slide", body(pts(q["hump"], .8, 3), -w - 0.05, w + 0.05, 2.6, 4), hole([(700, 100), (747, 100), (747, 215), (700, 215)]), slot)
    P.part("slide", body(pts([(747, 184), (858, 184), (859, 208), (747, 208)], .5, 2), -HW, HW, .5), slot)
    barrel(P, [(560, 6.2), (110, 6.2), (104, 5.7)], 3.95)
    hood = [(6.8, Y(178)), (w - 2.4, Y(172)), (w - 2.4, Y(158)), (w - 4.0, Y(148)), (w - 7.2, Y(141)), (0.0, Y(139.6))]
    P.part("block", bar(hood, 416, 546, 0.0))
    P.part("sfsight", body(pts([(118, 138), (122, 130), (128, 128), (150, 127.5), (153, 138)], .5, 3), -1.4, 1.4, .3))
    notch_sight(P, "rsight", [(778, 130), (787, 122), (792, 115), (798, 115), (802, 123), (810, 128)], 4.6, 2.4, 1.6)
    P.part("frame", body(soft(q["frame"], .9, 2), -10.8, 10.8, 1.3, 3))
    P.part("frame", strap(q["guard"], 2.7, 4.3))
    pn = soft(q["panel"], .9, 3)
    for s in (-1, 1):
        P.part("grip", body(pn, *sorted((s * 9.8, s * (13.4 if s < 0 else 14.0))), 1.9 if s > 0 else .3, 4, .3 if s > 0 else 1.9), *([across([(-20.0, pts(q["cup"], 2.0, 3)), (-11.2, pts(q["cup"], 2.0, 3))])] if s < 0 else []))
        for u in ((732, 284), (848, 600)):
            disc(P, "screw", u, 3.2, s * 11.0, s * 14.5, .3, 26, (20 if u[0] < 800 else 60) * s)
    P.part("loop", tube([(-9.5, Y(602), Z(882)), (-12.4, Y(601), Z(883)), (-14.2, Y(596), Z(886)), (-14.8, Y(583), Z(894)), (-14.2, Y(570), Z(903)), (-12.4, Y(565), Z(906)), (-9.5, Y(564), Z(907))], 1.15, 12))
    P.part("trigger", body(smooth(q["trigger"] + q["trigger"][:1], 2)[:-1], -3.5, 3.5, 1.0, 3))
    P.part("hammer", body(smooth(q["hammer"] + q["hammer"][:1], 2)[:-1], -3.5, 3.5, .6, 2), across([(-9.0, circ(*G((848, 171)), 1.35, 20)), (9.0, circ(*G((848, 171)), 1.35, 20))]))
    P.part("mag", body(pts(q["mag"], .8, 2), -6.2, 6.2, 1.4, 2))
    P.part("mfloor", body(pts(q["floor"], .5, 2), -8.6, 8.6, .8, 2))
    cartridge(P, 738, 622, 200, 4.1, 652)
    # safety on the slide: knurled thumb piece at the left, plain head at the right
    disc(P, "lever", (790, 147), 4.3, -9.0, -w - 1.8, .4, 30)
    P.part("lever", body(pts([(772, 138), (790, 134), (826, 128, 3.5), (841, 136, 3.0), (841, 154, 3.0), (827, 163, 3.0), (800, 161), (778, 160, 1.5), (771, 150, 1.5)], 1.0, 4), -w - 3.6, -w + .4, .9, 3), *[hole([(808 + 4 * i, 120), (809.8 + 4 * i, 120), (809.8 + 4 * i, 170), (808 + 4 * i, 170)], -w - 8, -w - 3.1) for i in range(9)])
    disc(P, "lever", (792, 146), 4.1, 9.0, w + 1.6, .5, 30)
    # slide catch with its pin, magazine catch, pins
    P.part("safety", body(pts([(526, 214), (590, 214), (594, 206, .4), (626, 206, .4), (628, 215), (648, 219, 1.0), (650, 239, 1.0), (560, 240), (528, 233)], .8, 3), -13.0, -10.2, .6, 2), *[hole([(597 + 5 * i, 200), (599.4 + 5 * i, 200), (599.4 + 5 * i, 212), (597 + 5 * i, 212)], -20, 0) for i in range(6)])
    P.part("safety", body(pts([(545, 224), (642, 226), (642, 232), (545, 231)], .5, 2), -13.7, -12.0, .3))
    disc(P, "safety", (531, 223), 2.5, -10.0, -14.3, .7, 24)
    disc(P, "pin", (653, 229), 2.2, -10.0, -12.6, .6, 20)
    disc(P, "pin", (534, 223), 2.5, 10.0, 12.2, .5, 24, 0)
    for s in (-1, 1):
        disc(P, "pin", (594, 257), 1.8, s * 10.0, s * 11.7, .4, 18)
        knurl(P, "pin", (633, 351), 3.2, s * 10.0, s * 12.6, 10, .3)
    P.part("extractor", body(pts([(553, 160), (679, 158), (679, 177), (560, 177), (553, 172)], .8, 3), w - 1.0, w + .35, .25))


SHAPE = dict(p38=p38, b34=b34, hp35=hp35, m35a=m35a)


def script():
    P = Script()
    SHAPE[GUN](P)
    return joined(P.text())


# --------------------------------------------------------------------------- carried model, four levels

def joined(t, name="slide"):
    """The pieces of that part made one solid: no faces lying on each other (they flicker and bake dark seams)."""
    import re
    n = len(set(re.findall(r"^%s_(\d+) =" % name, t, re.M)))
    if n < 2:
        return t
    t = re.sub(r"^%s_(\d+) =" % name, r"_%s\1 =" % name, t, flags=re.M)
    return t + "%s_1 = _%s1%s\n" % (name, name, "".join(" | add(_%s%d)" % (name, i) for i in range(2, n + 1)))


def script_world(k):
    P = Script()
    q = dict(p38=P38, b34=B34, hp35=HP, m35a=M35)[GUN]
    tol = (.35, 1.0, 2.6, 5.0)[k]
    S = lambda name: SH.simp([G(u) for u in q[name]], tol if name == "frame" else min(tol, 1.6))
    n = (16, 10, 7, 5)[k]
    flat = lambda p, x0, x1, b=0.0: body(p, x0, x1, b if k < 2 else 0.0)
    if GUN == "p38":
        yb = Y(226)
        P.part("slide", bar([(HW, yb), (HW, Y(142)), (10.8, Y(112)), (7.0, Y(94)), (0.0, Y(92))], 722, 1146, 0.0), hole([(1140, 236), (1112, 138), (1090, 80), (1240, 60), (1240, 236)]))
        P.part("slide", bar([(HW, yb), (HW, Y(150)), (7.0, Y(154)), (0.0, Y(156))], 486, 724, 0.0))
        P.part("slide", bar([(HW, yb), (HW, Y(132)), (8.4, Y(99)), (0.0, Y(94))], 427, 490, 0.0))
        P.part("barrel", turn_z(sorted((Z(a), r) for a, r in ([(730, 7.0), (424, 7.2), (186, 6.6), (182, 7.7), (92, 7.6)] if k < 2 else [(730, 7.0), (92, 7.2)])), n, 0.0, AX), *([turn_z([(Z(92) - 14, 4.7), (Z(92) + 1, 4.9)], 12, 0.0, AX)] if k == 0 else []))
        if k < 3:
            P.part("fsight", flat([G(u) for u in ((166, 114), (145, 70), (113, 83), (104, 114))], -1.6, 1.6))
            P.part("rsight", flat([G(u) for u in ((1031, 97), (1046, 73), (1068, 73), (1071, 97))], -6.8, 6.8), *(["box(30.0,2.9,3.6)" + at(0.0, Y(73), Z(1056))] if k == 0 else []))
        P.part("grip", flat(SH.simp([G(u) for u in [(850, 234), (1112, 234)] + P38["grip"][2:P38["grip"].index((1166, 790))] + [(1168, 741), (904, 741)] + P38["grip"][P38["grip"].index((905, 735)):]], tol), -13.0, 14.4, 3.4))
        if k < 2:
            P.part("lever", body(pts([(1010, 126), (1010, 156), (900, 164), (898, 148), (975, 134)]), -HW - 2.6, -HW + .4, 0.0))
        gx, tr, mf = 11.2, 4.0, 10.0
    elif GUN == "b34":
        yb = Y(240)
        P.part("slide", bar([(HW, yb), (HW, Y(156)), (9.4, Y(123)), (0.0, Y(111))], 652, 1040, 0.0), hole([(1040, 246), (1014, 205), (968, 109), (966, 60), (1140, 60), (1140, 246)]))
        P.part("slide", bar([(HW, yb), (HW, Y(200)), (10.6, Y(143)), (7.6, Y(146)), (0.0, Y(168))], 262, 654, 0.0))
        P.part("slide", bar([(7.0, Y(306)), (10.2, Y(296)), (10.3, Y(252)), (HW, Y(224)), (HW, Y(168)), (7.0, Y(120)), (0.0, Y(114))], 161, 271, 0.0))
        P.part("barrel", turn_z(sorted((Z(a), r) for a, r in ((660, 7.0), (117, 7.0))), n, 0.0, AX), *([turn_z([(Z(117) - 14, 4.6), (Z(117) + 1, 4.8)], 12, 0.0, AX)] if k == 0 else []))
        if k < 3:
            P.part("sfsight", flat([G(u) for u in ((162, 120), (180, 105), (229, 103), (234, 120))], -1.5, 1.5))
            P.part("rsight", flat([G(u) for u in ((910, 115), (926, 95), (936, 95), (946, 115))], -5.4, 5.4))
        for s_ in (-1, 1):
            P.part("grip", flat(SH.simp([G(u) for u in B34["panel"]], tol), *sorted((s_ * 10.6, s_ * (13.2 if s_ < 0 else 15.0))), 0.0))
        z, y = G((1036, 158))
        if k < 3:
            P.part("hammer", across([(-3.5, circ(z, y, 5.2, n)), (3.5, circ(z, y, 5.2, n))]), *([across([(-9.0, circ(z, y, 2.5, 8)), (9.0, circ(z, y, 2.5, 8))])] if k == 0 else []))
        gx, tr, mf = 11.4, 3.7, 8.7
    elif GUN == "hp35":
        yb = Y(95)
        P.part("slide", bar([(HW, yb), (HW, Y(56)), (9.8, Y(36)), (5.0, Y(28)), (0.0, Y(28))], 72, 602, 0.0), hole([(60, 100), (76, 97), (93, 26), (93, 0), (40, 0), (40, 100)]))
        P.part("slide", bar([(HW - .5, Y(76)), (HW - .5, Y(56)), (9.4, Y(35)), (5.0, Y(26)), (0.0, Y(26))], 598, 761, 0.0))
        P.part("slide", bar([(7.4, Y(143)), (9.9, Y(136)), (10.2, Y(74)), (0.0, Y(73))], 606, 761, 0.0))
        P.part("barrel", turn_z([(Z(700), 6.6), (Z(764), 6.6)], n, 0.0, AX), *([turn_z([(Z(764) - 10, 4.6), (Z(764) + 1, 4.8)], 12, 0.0, AX)] if k == 0 else []))
        if k < 3:
            P.part("sfsight", flat([G(u) for u in ((710, 30), (721, 12), (738, 12), (749, 30))], -1.6, 1.6))
            P.part("rsight", flat([G(u) for u in ((116, 32), (130, 8), (139, 8), (150, 32))], -5.6, 5.6))
        for s_ in (-1, 1):
            P.part("grip", flat(SH.simp([G(u) for u in HP["panel"]], tol), *sorted((s_ * 10.4, s_ * (13.3 if s_ < 0 else 15.8))), 0.0))
        z, y = G((47, 50))
        if k < 3:
            P.part("hammer", across([(-3.5, circ(z, y, 5.1, n)), (3.5, circ(z, y, 5.1, n))]), *([across([(-9.0, circ(z, y, 2.0, 8)), (9.0, circ(z, y, 2.0, 8))])] if k == 0 else []))
        if k < 2:
            P.part("loop", tube([(-14.2, Y(496) - 6.6 + 6.0 * math.cos(a), Z(38) + 4.6 * math.sin(a)) for a in (2 * math.pi * j / 8 for j in range(9))], 1.1, 4))
        gx, tr, mf = 11.6, 3.6, 10.7
    else:
        yb, w = Y(208), HW - .5
        P.part("slide", bar([(HW, yb), (HW, Y(184)), (w, Y(180)), (w, Y(153)), (w - 4.6, Y(139)), (w - 7.2, Y(135.5)), (0.0, Y(135))] if k < 2 else [(HW, yb), (w, Y(153)), (w - 6, Y(135)), (0.0, Y(135))], 160, 750, 0.0))
        P.part("slide", bar([(8.6, Y(256)), (10.3, Y(248)), (10.6, Y(208)), (w, Y(204)), (w, Y(153)), (w - 5, Y(138)), (0.0, Y(135))], 101, 166, 0.0))
        P.part("slide", flat(SH.simp([G(u) for u in M35["hump"]], tol), -w, w, 1.6))
        if k < 2:
            P.part("barrel", turn_z([(Z(130), 6.1), (Z(100), 6.1)], n, 0.0, AX), *([turn_z([(Z(100) - 10, 4.0), (Z(100) + 1, 4.2)], 12, 0.0, AX)] if k == 0 else []))
            P.part("lever", body([G(u) for u in ((772, 140), (790, 134), (826, 128), (841, 138), (841, 154), (826, 163), (778, 160))], -w - 3.4, -w + .4, 0.0))
        if k < 3:
            P.part("sfsight", flat([G(u) for u in ((118, 138), (124, 128), (150, 128), (153, 138))], -1.5, 1.5))
            P.part("rsight", flat([G(u) for u in ((780, 130), (792, 115), (798, 115), (808, 128))], -4.6, 4.6))
        for s_ in (-1, 1):
            P.part("grip", flat(SH.simp([G(u) for u in M35["panel"]], tol), *sorted((s_ * 9.8, s_ * (13.4 if s_ < 0 else 14.0))), 0.0))
        gx, tr, mf = 10.8, 3.5, 8.6
    P.part("frame", flat(S("frame"), -gx, gx, 1.2))
    if k < 3:
        g = SH.simp([G(u) for u in q["guard"]] + [G(q["guard"][-1])], (.2, .8, 2.4)[k])[:]
        g = [u for i, u in enumerate(g) if i == 0 or u != g[i - 1]]
        p = np.array(g, float); t = np.gradient(p, axis=0); m = np.stack([-t[:, 1], t[:, 0]], -1) / np.linalg.norm(t, axis=1)[:, None] * 1.35
        o = [tuple(v) for v in p + m] + [tuple(v) for v in (p - m)[::-1]]
        P.part("frame", across([(-4.6, o), (4.6, o)]))
        P.part("trigger", flat(S("trigger"), -tr, tr))
        if GUN in ("p38", "m35a"):
            P.part("hammer", flat(S("hammer"), -3.7, 3.7))
        elif k < 2:
            P.part("hammer", flat(S("hammer"), -3.4, 3.4))
    P.part("mfloor", flat(S("floor"), -mf, mf))
    return joined(P.text())


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, ya, za = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3                                            # the bake gives the places as drawn, before the tilt of FRAMES
    px, py = X0 + za / (K * SX), Y0 - ya / K
    P_ = SC.load(str(_HERE / "work" / ("pis_%s.glb" % GUN)))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    plas = is_("grip", "medal")
    d = np.full(len(p), 1.0)
    d[~plas] = SF.edges(str(_HERE), mk(lambda q: q not in ("grip", "medal")), p[~plas], deg=24, reach=0.0014)
    if plas.any():
        d[plas] = SF.edges(str(_HERE), mk(lambda q: q in ("grip", "medal")), p[plas], deg=30, reach=0.0014)
    ss, on = SF.ss, np.ones(len(p), bool)
    mix = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    left, right = n[:, 0] < -.6, n[:, 0] > .6
    AO = np.where(is_("mag", "round", "hammer", "trigger"), np.maximum(AO, .62), AO)                       # seen when they move
    AO = np.where(is_("barrel", "rod", "block"), np.maximum(AO, .66), AO)                                    # bare when the slide is back
    AO = np.where(is_("frame") & (n[:, 1] > .6), np.maximum(AO, .42), AO)
    steel = {"p38": (43, 46, 53), "b34": (38, 39, 43), "hp35": (45, 46, 46), "m35a": (33, 33, 35)}[GUN]
    small = {"p38": (52, 54, 60), "b34": (46, 47, 51), "hp35": (50, 51, 51), "m35a": (38, 38, 40)}[GUN]
    c = np.zeros(p.shape) + np.array(steel, float)
    c[is_("trigger", "hammer", "lever", "safety", "pin", "screw", "extractor", "loop", "washer", "rod")] = small
    c[is_("barrel")] = {"p38": (50, 53, 59), "b34": (58, 58, 60), "hp35": (56, 57, 58), "m35a": (60, 60, 61)}[GUN]
    c[is_("block")] = (92, 93, 94)
    c[is_("mag", "mfloor")] = (44, 45, 48)
    blank, blued = c.copy(), ~is_("grip", "medal", "round", "red")
    c = SF.metal(c, p, n, AO, d, noise, blued, keep=show.kept, sheen={"p38": 1.35, "b34": 1.25, "hp35": 1.05, "m35a": 1.15}[GUN], nicks=.8, wear={"p38": 1.0, "b34": 1.0, "hp35": .85, "m35a": .85}[GUN], halo={"p38": 1.0, "b34": 1.0, "hp35": .85, "m35a": .85}[GUN])
    blank[is_("block")] = 130                                                                             # bare steel
    show.steel(blued, blank, {"p38": .40, "b34": .38, "hp35": .54, "m35a": .48}[GUN], AO)
    show.tell(is_("red"), .13 * AO[is_("red")], .5)
    k = is_("round")
    brass = np.where((px[k] > {"p38": 861, "b34": 769, "hp35": -1, "m35a": 653}[GUN])[:, None] if SX < 0 else (px[k] < 227)[:, None], np.array([150.0, 118.0, 62.0]), np.array([138.0, 84.0, 56.0]))
    show.brass(k, brass, p, AO, noise)
    c[k] = brass * (.8 + .3 * noise(p[k], 120, 3))[:, None] * (.42 + .58 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 60 * AO[k])[:, None]
    c[is_("red")] = np.array([138.0, 30.0, 24.0]) * (.5 + .5 * AO[is_("red")])[:, None]

    # ---- plastic grips
    k = plas
    if k.any():
        q, dd = p[k], d[k] * 1e3
        X, Yp, side = px[k], py[k], np.abs(n[k, 0])
        if GUN == "p38":                                                                              # brown bakelite, moulded ribs
            m1, m2 = noise(q * (1, 1.5, 1), 150, 11), noise(q, 430, 12)
            b = np.array([37.0, 18.0, 15.0]) + np.clip(m1 - .42, 0, 1)[:, None] * np.array([32.0, 12.0, 8.0]) - np.clip(.45 - m2, 0, 1)[:, None] * np.array([22.0, 11.0, 9.0])
            lo = np.interp(Yp, [325, 360, 410, 440, 470, 600, 735], [905, 888, 884, 960, 896, 930, 955]); hi = np.interp(Yp, [325, 360, 400, 440, 480, 560, 735], [985, 1048, 1050, 1026, 1140, 1165, 1180])
            back = (n[k, 2] < -.35) & (Yp > 392) & (Yp < 728)
            on_ = (Yp > 322) & (Yp < 728) & (((X > lo) & (X < hi)) | back)
            fade = ss(0.0, 8.0, np.minimum(X - lo, 60)) * np.where(back, 1.0, ss(0.0, 8.0, hi - X)); fade = np.where(back, 1.0, fade) * on_
            t = ((Yp - 322) / 11.3) % 1.0
            rib = np.where(t < .30, .40, np.where(t < .42, .80, np.where(t < .60, 1.42, 1.06)))
            b = b * (1 + (rib - 1) * fade)[:, None]
            cut = .32 * fade * ss(.26, .06, np.abs(t - .16))
            cup = left[k] & SH.inpoly(X, Yp, P38["slot"]); b[cup] *= .7
            col, rough, wearc = b, .30, (98.0, 60.0, 47.0)
        else:
            tone = .5 * noise(q, 40, 11) + .3 * noise(q, 160, 12) + .2 * noise(q, 700, 13)
            b = np.array({"b34": (30.0, 30.0, 32.0), "hp35": (31.0, 30.0, 30.0), "m35a": (33.0, 32.0, 32.0)}[GUN]) * (.72 + .56 * tone)[:, None]
            if GUN in ("hp35", "m35a"):
                a1, a2, pitch = {"hp35": (28.0, -28.0, 1.55), "m35a": (52.0, -38.0, 1.62)}[GUN]
                u = X * K; v = Yp * K
                f = lambda a: ((u * math.cos(math.radians(a)) + v * math.sin(math.radians(a))) / pitch) % 1.0
                f1, f2 = f(90 - a1) if GUN == "hp35" else f(a1), f(90 - a2) if GUN == "hp35" else f(a2)
                h = np.minimum(1 - np.abs(2 * f1 - 1), 1 - np.abs(2 * f2 - 1))
                if GUN == "hp35":
                    m_ = SH.inpoly(X, Yp, HP["field"]) & (side > .7)
                    near = ss(0.0, .8, dd)
                else:
                    m_ = side > .55
                    near = ss(.5, 1.3, dd)
                    for sc_ in ((732, 284), (848, 600)):
                        near = near * ss(4.0, 4.6, np.hypot(X - sc_[0], Yp - sc_[1]) * K)
                worn = ss(.40, .74, .6 * noise(q, 42, 14) + .4 * noise(q, 150, 15))
                lit = np.where(f1 < .5, 1.28, .78) * np.where(f2 < .5, .88, 1.14)
                g = (.30 + 1.05 * np.clip(h * (1.7 + 1.2 * worn), 0, 1) ** .8) * (lit * (1 - .5 * worn) + .5 * worn)
                w = m_ * near
                b = b * (1 + w * (g - 1))[:, None]
                cut = .26 * w * (1 - np.clip(h * (1.5 + .8 * worn), 0, 1))
                tip = w * np.clip((h - .55) / .4, 0, 1) * (.10 + .30 * worn)
                b = mix(b, np.array([104.0, 102.0, 98.0]) * np.ones((len(b), 1)), tip)
            else:                                                                                     # Beretta: grained like leather, P.B. in a ring
                g1, g2 = noise(q, 1500, 16), noise(q, 2600, 17)
                inner = SH.inpoly(X, Yp, B34["inner"]) & (side > .7)
                b = b * np.where(inner, .62 + .55 * g1 + .28 * g2, 1.0)[:, None]
                rad = np.hypot(X - 937, Yp - 655) * K
                cut = inner * (.11 * (1 - g1) + .05 * (1 - g2))
                m_ = is_("medal")[k]
                b[m_ & (rad > 7.2) & (rad < 8.0)] *= .45
                cut = np.where(m_, .20 * ss(.40, .15, np.abs(rad - 7.6)), cut)
                b[m_ & (rad < 7.2)] *= (.8 + .3 * g1[m_ & (rad < 7.2)])[:, None]
                u = np.where(left[k], (X - 937) * K / 10.0 + .5, .5 - (X - 937) * K / 10.0); v = (Yp - 655) * K / 8.6 + .5
                i = m_ & (rad < 7.2) & (u > 0) & (u < 1) & (v > 0) & (v < 1)
                if i.any():
                    t = SF.stamp("PB", u[i], v[i], 10.0 / 8.6); cut[i] -= .15 * t; b[i] = mix(b[i], np.array([98.0, 96.0, 92.0]) * np.ones((int(i.sum()), 1)), .62 * t)
            col, rough, wearc = b, .34 if GUN != "hp35" else .30, (112.0, 109.0, 104.0)
        e = ss(1.0, .1, dd) * ss(.34, .62, .6 * noise(q, 90, 18) + .4 * noise(q, 380, 19))
        col = mix(col, np.array(wearc) * np.ones((len(q), 1)), .55 * e)
        sc = SF.scratches(q, n[k], np.ones(len(q), bool), 420, 20, .003, .018, .00013); col = mix(col, np.array(wearc) * .9 * np.ones((len(q), 1)), .42 * sc)
        dust = ss(.62, .28, AO[k]) * .5; col = mix(col, np.array([58.0, 50.0, 40.0]) * np.ones((len(q), 1)), dust * .5)
        show.tell(k, .15 * (1 - .5 * dust) * (1 - .3 * e) * AO[k] ** .8, {"p38": .36, "b34": .44, "hp35": .44, "m35a": .46}[GUN] + .12 * (noise(q, 160, 12) - .5) + .12 * e + .2 * dust, cut + .03 * sc)
        c[k] = col * ((.34 + .66 * AO[k]) * (.95 + .14 * n[k, 1]))[:, None] + (SF._studio_spec(n[k], np.full(len(q), rough)) * 40.0 * AO[k])[:, None] * np.array([1.0, .98, .95])

    # ---- markings, by the photos' pixels
    def mark(s, a, b, t, u, where, col, k_, mirror=False, conv=None):
        X, Yp = (px, py) if conv is None else conv(px, py)
        U = (X - a) / (b - a); V = (Yp - t) / (u - t)
        U = 1 - U if mirror else U
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            q = SF.stamp(s, U[i], V[i], (b - a) / (u - t)) * k_ * np.clip(.45 + .9 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], q)
            show.deeper(i, .12 * q)
    sl, fr = is_("slide") & left, is_("frame") & left
    if GUN == "p38":
        g_, w_ = (150, 152, 156), (138, 140, 144)
        mark("P.38", 500, 558, 172, 203, sl, g_, .8); mark("byf", 588, 614, 172, 187, sl, w_, .7); mark("43", 591, 610, 190, 204, sl, w_, .7)
        mark("1703", 786, 868, 156, 175, sl, w_, .75); mark("1703", 548, 612, 275, 294, fr, w_, .7)
        i = sl & (np.hypot(px - 985, py - 198) < 8) & (np.abs(px - 985) < 5); mark("F", 978, 992, 190, 207, sl, (176, 44, 34), .9)
    elif GUN == "b34":
        mark("P.BERETTA-CAL.9 CORTO-Mo 1934-BREVETTATO", 276, 746, 166, 184, sl, (142, 142, 144), .8); mark("GARDONE V.T. 1941-XIX", 382, 628, 193, 211, sl, (142, 142, 144), .8)
        mark("RE", 1056, 1078, 270, 288, fr, (120, 120, 122), .6)
    elif GUN == "hp35":
        LP = lambda a, b: (21 + (761 - a) / .882, 10 + (b - 10 + (a - 148) * .0235) / .882)
        mark("MK.I* BROWNING-FN 9MM HP", 236, 510, 50, 64, sl, (140, 141, 140), .75, conv=LP); mark("INGLIS CANADA", 236, 372, 69, 81, sl, (140, 141, 140), .75, conv=LP)
        mark("2T 4417", 348, 383, 117, 128, is_("frame") & right, (134, 135, 134), .7); mark("2T 4417", 436, 494, 62, 77, is_("slide") & right, (134, 135, 134), .7)
    else:
        w_ = (142, 138, 128)
        mark("Mle 1935 A", 264, 373, 221, 240, fr, w_, .78); mark("F 1848 A", 415, 502, 215, 230, fr, w_, .74); mark("S.A.C.M", 421, 492, 232, 246, fr, w_, .74)
    return np.clip(c, 0, 255)


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("pis_%s%s.glb" % (GUN, "" if level < 0 else "_lod%d" % level))))]
