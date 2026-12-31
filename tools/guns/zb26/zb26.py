"""zb26.py : ZB vz. 26 (the game's, item 19), made new from photos 2026-12-28, at real size (1,165 mm). Our Bren (../bren) is its grandchild: parts of the same kind are drawn the same way.
A(X, Y) = a pixel of the right side view in both_sides.webp (upper gun, .6657 mm); L(X, Y) = one of the left side view below it (.6578 mm). Bipod from right_1267.webp, close-ups mkb_*.jpg.
Millimetres, x right, y up, z to the muzzle, bore at y = AX, trigger where the game's is. As in the game the legs are down; the carrying handle is folded to the left, or it would stand in the line of sight.
The sights stand left of the bore, on the line of the game's aiming eye."""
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
TAG = "zb"
ROOT = "w_26zb"
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 1.8, "drum": 1.4, "fsight": 1.2, "upper": 1.1, "well": .9, "catch": 1.4, "cover": 1.0, "rail": .9, "lower": .6, "frame": .85, "guard": .8, "bblock": .9, "gfront": .7, "barrel": .5, "fins": .3, "collar": .8, "harm": 1.0, "gblock": .7, "gas": .55, "bipod": .5,
         "leg": .3, "foot": .35, "wood_butt": .5, "bplate": .35, "lever": .5, "cap": .9, "wood_grip": .7, "wood_handle": .9, "handle": .9, "slide": 1.0, "latch": .8, "mag": .85, "round": .9, "trigger": .8, "pin": .7, "hider": .7}
GAIN = (1.05, 1.62)
CREASE = {"wood_butt": 32, "wood_grip": 34, "wood_handle": 60, "fins": 150, "gas": 70, "bipod": 50, "mag": 50}

AX, U, UL = 57.0, .6657, .6578
A = lambda q: (50.0 + (q[0] - 709) * U, AX + (311 - q[1]) * U)
L = lambda q: (50.0 + (1279 - q[0]) * UL, AX + (1050 - q[1]) * UL)
O.setup(A, lambda X: A((X, 0))[0], lambda y, x=0: A((0, y))[1])
Z = lambda X: A((X, 0))[0]
Y = lambda y: A((0, y))[1]
lpts = lambda q: O.round_poly([L(u) for u in q], [u[2] if len(u) > 2 else 0 for u in q], 3)      # the same in pixels of the left side view

RS, FS = 714.0, 1714.0                                                    # rear aperture, front blade (pixels)
_r, _f = (Z(RS), AX + 43.0), (Z(FS), AX + 36.5)
line = lambda z: _r[1] + (_f[1] - _r[1]) * (z - _r[0]) / (_f[0] - _r[0])   # height of the line of sight at our z
OFF = lambda z=0: -24.6                                                   # and its place beside the bore: past the magazine
TRAVEL = 66.0
MUZ, B0 = Z(1895), Z(145)
WU, WM, WR, WF, WL, WG = 15.6, 18.6, 20.6, 17.4, 13.6, 14.0                # half widths: rear receiver, magazine housing, rail, front body, lower strip, grip
PIN = A((711, 409))
TRIG = [(718, 408), (706, 417), (698, 427), (695, 437), (698, 448), (705, 457), (709, 456.4), (704, 447), (701.6, 437), (704, 428), (711, 420), (722, 412)]
GUARD = [(746, 408), (743, 424), (738, 438), (729, 450), (716, 457.6), (702, 460), (688, 457.6), (676, 450), (669.6, 439), (668.6, 426), (672, 414)]
FOLD = 100.0                                                              # the carrying handle: degrees to the left


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["handle"], "gunlock01": ["slide"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (_to_fpv, {ROOT: None, "mag2": ["w_mag"]})}


def folded(s):
    """A solid drawn upright round the bore, turned with the carrying handle."""
    return s + at(0, -AX, 0) + " | rot(%.3f,0,0)" % -FOLD + at(0, AX, 0)


def pin_(P, X, Y_, r, w, s, left=False):
    """Screw with a hollow head."""
    z, y = (L if left else A)((X, Y_)); P.part("pin", turn_x(sorted([(s * (w - 1), r), (s * (w + 1.0), r), (s * (w + 1.5), r - .6)]), 14, z, y), turn_x(sorted([(s * (w + .7), r * .42), (s * (w + 4), r * .42)]), 8, z, y))


# --------------------------------------------------------------------------- receiver

def upper(P):
    well = box(Z(741), Z(884), -12.4, 12.4, AX - 6, 200)
    P.part("upper", body(pts([(506, 353), (506, 306, 3), (512, 299.4, 3), (675, 298.4, 3), (684, 289, 2), (690, 285.4, 2), (718, 284, 3), (726, 276, 3), (727, 258.6, .6), (762, 259), (762, 353)]), -WU, WU, 1.0, 2), well)
    P.part("upper", body(pts([(504, 353), (504, 308, 2), (536, 306, 1), (536, 353)]), -WU - 2.4, WU + 2.4, .8, 2)); P.part("upper", body(pts([(504, 356), (504, 350), (762, 350), (762, 356)]), -WU - 3, WU + 3, .5))
    # housing of the magazine: its front reaches over the end of the barrel, with a dent for the fingers on either side
    dents = [across([(side(s, WM - 5, 30)[0], q := capsule(Z(884), Z(915), AX + (311 - 291) * U, 13.4, 9)), (side(s, WM - 5, 30)[1], q)]) for s in (-1, 1)]
    P.part("well", body(pts([(754, 354), (754, 258.8, 1), (924, 272.6, 1), (924, 303, 1), (915, 304), (914, 318), (905, 337), (1001, 338, 1), (1001, 354)]), -WM, WM, 1.0, 2), well, *dents); P.part("inner", box(Z(742), Z(883), -13.3, 13.3, AX - 5, AX - 2))
    P.part("bblock", body(pts([(900, 306), (978, 306), (988, 327, 3), (1001, 331), (1001, 341), (900, 341)]), -WM + .8, WM - .8, .8, 2), turn_z([(Z(900), 12), (Z(1010), 12)], 30, 0, AX))
    P.part("bblock", turn_z([(Z(922), 14.6), (Z(923), 16.4), (Z(998), 16.6), (Z(999), 17.0), (Z(1000), 17.0)], 38, 0, AX))
    # magazine catch behind the magazine
    P.part("catch", body(pts([(695, 284), (694, 278, 1), (690, 276, 1), (690, 283), (712, 284), (712, 278, 1), (716, 276, 2), (724, 268), (726, 284)][0:0] or [(690, 283), (690, 275, 1), (694, 274.6), (697, 265, 1.4), (717, 264, 1), (722, 268, 1), (724, 284)]), -8.6, 8.6, .7, 2)); P.part("catch", body(pts([(689, 283.6, 1), (689, 274.4, 1), (712, 274.4, 1), (712, 283.6, 1)]), -11.6, 11.6, .8, 2))
    # rails, the cocking handle's slide on the right, front body, lower strip
    slot = box(Z(536), Z(752), 15.4, 40, AX + (311 - 374.6) * U, AX + (311 - 356) * U)
    P.part("rail", body(pts([(1002, 353), (505, 353), (505, 379), (1002, 377.4)]), -WR, WR, 1.0, 2), slot); P.part("rail", body(pts([(754, 352, 1), (775, 352), (775, 382, 2), (754, 384, 2)]), -WR - .5, WR + .5, .8, 2), slot)
    P.part("slide", box(Z(538), Z(752), 14.8, 18.8, AX + (311 - 373.4) * U, AX + (311 - 357.4) * U))
    P.part("gfront", body(pts([(1003, 348, 2), (1009, 340, 3), (1100, 339.4, 5), (1109, 349, 5), (1109, 368, 5), (1103, 379.4, 2), (998, 379.4), (998, 352, 1)]), -WF, WF, 2.0, 3)); P.part("gfront", body(pts([(1002, 352), (1088, 352), (1088, 372, 3), (1008, 372, 4), (1002, 365, 3)]), -WF - .9, WF + .9, .8, 2))
    P.part("lower", body(pts([(505, 377), (1100, 377), (1085, 386, 1), (505, 386.4, 1)]), -WL, WL, .8, 2)); P.part("lower", body(pts([(934, 384), (961, 384), (961, 393, 2), (934, 393, 2)]), -8.0, 8.0, .8, 2))
    # latch of the barrel on the left, its hook below
    P.part("latch", body(lpts([(1018, 1050, 1), (1046, 1050, 1), (1046, 1131, 2), (1018, 1131, 2)]), -WR - 3.6, -WR + .4, .8, 2)); P.part("latch", body(lpts([(1017, 1036, 2), (1047, 1036, 2), (1047, 1053), (1017, 1053)]), -WM - 1.8, -WM + 3, .8, 2)); P.part("latch", body(lpts([(1025, 1125), (1040, 1125), (1040, 1148, 4.6), (1025, 1148, 4.6)]), -8, 6, .8, 2))
    # cover over the end of the barrel, with its serrated top
    top = [(1040 - 12.6 * i + d, 279.4 - .62 * i + e) for i in range(9) for d, e in ((4, 1.6), (0, -1.0), (-4, -.8), (-7, 1.4))]
    P.part("cover", body(pts([(1056, 286.4), (1050, 284)] + [q for q in top if q[0] > 962] + [(962, 271, 2), (953, 262, 3), (945, 257.4, 3), (937, 262, 3), (930, 269, 2)] + [(924 - 8 * i, 270 - (i % 2) * 1.6) for i in range(5)] + [(888, 273), (926, 275.4)]), -9.6, 9.6, .5))


def gsec(y, n=26):
    """Section (x, z) of the grip at the pixel row y."""
    f, r = GF(y), GR(y); c, h, w = (f + r) / 2, (f - r) / 2, WG * (1 if y < 536 else math.sqrt(max(.55, 1 - ((y - 536) / 14) ** 2)))
    s = lambda v: math.copysign(abs(v) ** (2 / 2.7), v)
    return (Y(y), [(w * s(math.cos(t)), c + h * s(math.sin(t))) for t in (2 * math.pi * (j + .5) / n for j in range(n))])


GF = curve([(396, Z(627)), (404, Z(640)), (412, Z(653)), (420, Z(666)), (430, Z(668.4)), (450, Z(669)), (456, Z(668)), (462, Z(661)), (470, Z(656.6)), (480, Z(655.4)), (530, Z(656)), (540, Z(652)), (546.4, Z(643))])
GR = curve([(396, Z(576)), (404, Z(579)), (420, Z(587)), (432, Z(592)), (446, Z(593)), (460, Z(591)), (480, Z(586.6)), (505, Z(581)), (522, Z(580)), (534, Z(582.6)), (542, Z(588)), (546.4, Z(596))])


def frame(P):
    P.part("frame", body(pts([(506, 384), (752, 384), (752, 392), (747, 413, 1), (737, 413, 1), (690, 412.6), (668, 420.4, 1), (626, 396.6, 1), (576, 396, 1), (545, 389.4, 2), (506, 394.4, 1)]), -13.0, 13.0, .9, 2)); P.part("frame", body(pts([(505, 384), (540, 384), (534, 394.6, 1), (513, 394.6, 2), (505, 386)]), -WU - 1.4, WU + 1.4, .8, 2))
    for s in (-1, 1):
        P.part("lower", body(pts([(755, 378), (756, 392, 1), (749, 404, 4), (742, 413.4, 6), (727, 413, 7), (721, 402, 4), (718, 388, 4), (708, 380, 3), (706, 378)]), *side(s, 12.4, 18.4), .9, 2)); pin_(P, 733.6, 399, 4.6, 18.2, s)
        if s > 0: P.part("frame", body(pts([(700, 384), (640, 384), (636, 390, 2), (643, 397, 5), (653, 397, 4), (660, 389, 3)][::-1][0:0] or [(664, 384), (658, 391, 3), (651, 396.6, 4), (643, 396, 4), (637, 389, 3), (632, 384)]), 12, 15.0, .5)); pin_(P, 646, 390, 4.4, 14.6, 1); pin_(P, 678, 391.6, 3.6, 12.6, 1)
    P.part("pin", turn_x([(12, 1.4), (13.6, 1.4)], 10, *A((702, 403.6))))
    # lever of safety and rate of fire on the left
    z, y = L((1322, 1126)); P.part("lever", turn_x([(-15.4, 7.4), (-14.8, 8.4), (-12, 8.4)], 30, z, y)); P.part("lever", body(lpts([(1314, 1124, 2), (1320, 1119, 2), (1334, 1132, 2), (1331, 1141, 2), (1324, 1140, 2)]), -21.4, -14.6, .8, 2)); pin_(P, 1341, 1124, 4.4, 14.6, -1, True); pin_(P, 1283.6, 1141, 4.0, 12.6, -1, True)
    P.part("guard", strap(O.smooth(GUARD, 4), 2.8, 6.4)); P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.4, 3.4, .5, 2))
    P.part("wood_grip", vertical([gsec(y) for y in (546.4, 545.4, 543, 538, 530, 515, 498, 484, 474, 467, 462, 458, 454, 446, 438, 430, 424, 420, 414, 406, 400, 396)]))
    # the cocking handle's egg
    z, y = A((722, 365)); P.part("handle", turn_x([(17, 5.4), (23.6, 5.4), (24, 7.2), (25.4, 8.6), (28, 9.6), (31, 9.9), (31.6, 9.0), (32.6, 9.0), (33.2, 9.9), (37, 9.4), (40, 8.2), (42.6, 6.0), (44, 3.4), (44.5, 1.0)], 28, z, y)); P.part("handle", box(Z(712), Z(734), 15.6, 20, AX + (311 - 373) * U, AX + (311 - 357) * U))
    for s in (-1, 1): z, y = A((521.4, 316)); P.part("frame", turn_x(sorted([(s * 14, 7.0), (s * 19.4, 7.0), (s * 20, 6.4)]), 28, z, y)); pin_(P, 521.4, 316, 5.0, 19.6, s); P.part("frame", body(pts([(516, 318), (527, 318), (528, 350, 3), (534, 356, 1), (534, 379), (511, 379, 1), (511, 356, 1), (515, 350, 3)]), *side(s, 15, WR + .9), .7, 2))


# --------------------------------------------------------------------------- barrel, gas system, legs

FIN0, FINP = 1014.0, 9.62                                                 # first cooling ring, their distance (pixels)
fr = lambda X: float(np.interp(X, (1000, 1200, 1440, 1720), (15.8, 14.4, 13.4, 12.6)))
cr = lambda X: fr(X) - 4.6


def front(P):
    # the barrel with its cooling rings, out to the front sight's band
    P.part("barrel", turn_z([(Z(1000), 15.6), (Z(1010), 15.6), (Z(1010.4), cr(1010)), (Z(1722), cr(1722))], 30, 0, AX)); f = []
    X = FIN0
    while X < 1719:
        if not 1132 < X + 3 < 1200:
            r, c = fr(X), cr(X) - .5; f += [(Z(X - 3.0), c), (Z(X - .6), r), (Z(X + 1.4), r)]
        elif f: P.part("fins", turn_z(f + [(Z(X - 6), cr(X))], 14, 0, AX)); f = []
        X += FINP
    P.part("fins", turn_z(f + [(Z(1721), cr(1719))], 14, 0, AX))
    P.part("gblock", turn_z([(Z(1721), 12.4), (Z(1722), 13.0), (Z(1740), 13.0), (Z(1740.6), 12.4), (Z(1775), 12.4), (Z(1776), 11.8)], 38, 0, AX)); P.part("gblock", body(pts([(1721, 318), (1776, 318), (1776, 331, 1), (1747, 348, 3), (1735, 366, 2), (1722, 371, 1)]), -5.4, 5.4, 1.0, 2)); pin_(P, 1732, 325, 2.6, 11.4, 1)
    m = 1895
    P.part("hider", turn_z([(Z(1776), 11.6), (Z(1777), 12.0), (Z(1801), 11.8), (Z(1807), 9.4), (Z(1814), 7.4), (Z(1822), 7.2), (Z(1836), 9.0), (Z(1884), 15.4), (Z(1892), 15.4), (Z(m), 14.6)], 36, 0, AX), turn_z([(Z(1824), 4.0), (Z(1840), 7.4), (Z(1885), 13.6), (Z(m + 2), 14.0)], 32, 0, AX), turn_z([(Z(1780), 4.0), (Z(1826), 4.0)], 18, 0, AX))
    for q in (0, 60, 120): P.part("hider", body([(Z(1784), -12.4), (Z(1797), -12.4), (Z(1797), 12.4), (Z(1784), 12.4)], -5.4, 5.4, .3) + " | rot(%d,0,0)" % q + at(0, AX, 0))
    # collar with holes, strut and wooden grip of the carrying handle, folded to the left
    c0, c1 = 1137, 1197; cut = [folded_cut(X, t) for X in (1149, 1167, 1185) for t in range(0, 360, 45)]
    P.part("collar", turn_z([(Z(c0), 15.4), (Z(c0) + .6, 16.6), (Z(c1) - .6, 16.6), (Z(c1), 15.4)], 40, 0, AX), *cut); P.part("inner", turn_z([(Z(c0) + 1, 14.6), (Z(c1) - 1, 14.6)], 36, 0, AX))
    P.part("harm", folded(body(pts([(1146, 288), (1192, 288), (1178, 268, 4), (1160, 233, 3), (1147, 222, 4), (1136, 228, 4), (1138, 246, 4), (1146, 256, 4)]), -4.6, 4.6, 1.0, 2))); P.part("harm", folded(body(pts([(1158, 230, 5), (1154, 244, 5), (1142, 249, 5), (1131, 241, 4), (1121, 235, 2), (1126, 209, 2), (1138, 215, 4)]), -7.6, 7.6, 1.0, 2)))
    for s in (-1, 1): z, y = A((1143, 234)); P.part("pin", folded(turn_x(sorted([(s * 7, 3.6), (s * 8.4, 3.6), (s * 8.8, 3.0)]), 18, z, y)))
    a, b = np.array(A((1123, 221.6))), np.array(A((970, 192))); d = (a - b) / np.linalg.norm(a - b); t = math.degrees(math.atan2(d[1], d[0])); n = np.linalg.norm(a - b)
    P.part("wood_handle", folded(turn_z([(0, 12.6), (.8, 13.8), (4, 14.2), (30, 14.6), (52, 13.8), (68, 11.8), (82, 9.4), (89, 9.2), (95, 10.8), (100, 12.6), (n - 1, 12.4), (n, 11.4)], 24, 0, 0) + " | rot(0,%.3f,0)" % -t + at(0, b[1], b[0]))); P.part("pin", folded(turn_z([(-.7, 6), (1, 6)], 20, 0, 0) + " | rot(0,%.3f,0)" % -t + at(0, b[1], b[0])))
    # gas tube: collar, holes, bipod sleeve, cooling rings at the front, two clips that hold the barrel
    y = Y(357); gx = [(1106, 12.6), (1108, 13.4), (1132, 13.4), (1133, 12.2), (1136, 12.2), (1137, 11.4), (1399, 11.4), (1400, 12.2), (1404, 12.4), (1405, 11.8)]
    P.part("bipod", turn_z([(Z(a_), r) for a_, r in gx[:5]], 34, 0, y))
    P.part("gas", turn_z([(Z(1130), 11.4), (Z(1640), 11.4)] + [q for i in range(10) for q in ((Z(1641 + i * 7.7), 10.4), (Z(1643 + i * 7.7), 12.9), (Z(1645.6 + i * 7.7), 12.9), (Z(1647.6 + i * 7.7), 10.4))] + [(Z(1718), 11.4), (Z(1728), 11.4), (Z(1731), 9.6)], 16, 0, y)); P.part("gas", turn_z([(Z(1468), 11), (Z(1468.6), 12.0), (Z(1504), 12.0), (Z(1504.6), 11)], 24, 0, y)); P.part("gas", turn_z([(Z(1399), 11), (Z(1399.6), 12.3), (Z(1404), 12.3), (Z(1404.6), 11)], 32, 0, y))
    P.part("bipod", turn_z([(Z(1404), 12.2), (Z(1405), 13.0), (Z(1451), 13.0), (Z(1452), 12.2)], 36, 0, y))
    for X, s in ((1460, 1), (1131, -1)): P.part("gblock", turn_z([(Z(X - 7.5), 12.6), (Z(X - 7), 13.6), (Z(X + 7), 13.6), (Z(X + 7.5), 12.6)], 34, 0, y)); P.part("gblock", body([(Z(X - 7.5), y), (Z(X + 7.5), y), (Z(X + 7.5), y + 25.6), (Z(X - 7.5), y + 25.6)], *side(s, 12.0, 16.4), 1.0, 2))
    # head of the legs, legs and feet: down, and leaning forward so that the feet end at the game's height
    P.part("bipod", body(pts([(1408, 366), (1450, 366), (1449, 384, 3), (1440, 396, 4), (1412, 396, 4)]), -7.6, 7.6, 1.0, 2)); z, y = Z(1428), Y(394); o = np.array([0, y - 4, z])
    P.part("bipod", turn_z([(z - 13, 8.0), (z - 12, 9.0), (z + 12, 9.0), (z + 13, 8.0)], 28, 0, y - 3)); P.part("lever", tube([(0, y - 3, z + 12), (0, y - 3, z + 20)], 3.0, 12)); P.part("lever", turn_z([(z + 19.6, 8.4), (z + 20.2, 9.0), (z + 23, 9.0), (z + 23.6, 8.4)], 26, 0, y - 3), turn_z([(z + 10, 5.6), (z + 30, 5.6)], 20, 0, y - 3))
    d = np.array([.42, -1.0, LEAN]); d /= np.linalg.norm(d); N = LEG
    for s in (-1, 1):
        D = d * [s, 1, 1]; q = o + [s * 6.0, 0, 0]; T = lambda a, b, r, name="leg", n=12: P.part(name, tube([tuple(q + D * a), tuple(q + D * b)], r, n))
        T(0, 34, 9.2, "bipod", 14); T(20, 170, 7.4); T(160, N - 3, 5.6, "leg", 12); T(162, 182, 8.6, "bipod", 14); c = q + D * 176
        P.part("lever", tube([tuple(c), tuple(c + [0, 2, -13])], 2.4, 10)); P.part("lever", tube([tuple(c + [0, 2 + 5 * math.sin(t), -18 + 5 * math.cos(t)]) for t in np.linspace(.2, 2 * math.pi - .2, 12)], 1.5, 8))
        f = q + D * N; r = lambda L_: [(f[2] + a, f[1] + b) for a, b in L_]
        P.part("foot", body(r([(-26, -1.6), (24, -1.6), (36, 2.0), (37, 4.4), (24, 2.0), (-26, 2.0), (-36, 5.4), (-37, 3.0)]), f[0] - 13, f[0] + 13, .8, 2)); P.part("foot", tube([tuple(f - D * 16), tuple(f)], 7.4, 18))


LEAN, LEG = .635, 225.0                                                   # the lower tubes pushed in: the feet end 238 mm below the bore, as the game's


def folded_cut(X, t):
    """Round hole through the collar's wall, t degrees round it."""
    return vertical([(12, q := circ(0, Z(X), 4.3, 10)), (22, q)]) + " | rot(%d,0,0)" % t + at(0, AX, 0)


def sights(P):
    x = OFF(); z = Z(FS); t = line(z)
    # front: band, arm to the left, two ears with a hole, blade
    P.part("fsight", turn_z([(Z(1702), 13.0), (Z(1703), 13.8), (Z(1726), 13.8), (Z(1727), 13.0)], 38, 0, AX)); P.part("fsight", along([(Z(1704), q := [(2, AX + 11), (-6, AX + 15.6), (x + 9, t - 14), (x - 7.4, t - 14), (x - 7.4, t - 18.4), (-12.4, AX + 5)]), (Z(1725), q)]))
    P.part("fsight", body([(Z(1703), t - 16), (Z(1726), t - 16), (Z(1726), t - 9), (Z(1703), t - 9)], x - 7.4, x + 7.4, .7, 2))
    for s in (-1, 1): P.part("fsight", body(O.round_poly([(Z(1704), t - 11), (Z(1726), t - 11), (Z(1726), t + 2.4), (Z(1717), t + 6.8), (Z(1704), t + 6.8)], [0, 0, 1.6, 3, 1], 3), *side(1, x + s * 6.6 - 1.1, x + s * 6.6 + 1.1), .4), turn_x([(-60, 2.6), (60, 2.6)], 18, Z(1717), t - 1.0))
    P.part("fsight", body([(z - 4, t - 10), (z + 5, t - 10), (z + 1.8, t), (z - 1.4, t)], x - 1.0, x + 1.0, .12))
    # rear: arm along the housing, leaf with the aperture, drum with its plate
    z = Z(RS); t = line(z); P.part("rsight", body(lpts([(1112, 1006), (1118, 1002), (1255, 993, 1), (1268, 999, 2), (1268, 1008, 2), (1120, 1012, 1)]), x - 2.6, x + 7.0, .6, 2)); P.part("rsight", body(lpts([(1111, 1004), (1114, 990, .6), (1119, 1002), (1121, 1010)]), x - 1, x + 2.2, 0)); pin_(P, 1262, 1001, 2.4, -x + 2.4, -1, True)
    hole = turn_z([(z - 20, 3.3), (z + 20, 3.3)], 26, x, t); k = -.42                              # the leaf leans back by a third of its height
    lf = lambda y0, dz: (z + dz - (y0 - t) * .34, y0)
    P.part("rsight", body([lf(t - 13, 1.0), lf(t - 13, -1.0), lf(t + 1, -.9), lf(t + 1, .9)], x - 4.6, x + 4.6, .3), hole); P.part("rsight", turn_z([(z - 1.5, 4.7), (z - 1.1, 5.1), (z + 1.1, 5.1), (z + 1.5, 4.7)], 30, x, t), hole)
    c = L((1187, 1040)); kn = lambda r: [((r - (.8 if j % 4 in (2, 3) else 0)) * math.cos(2 * math.pi * j / 64) + c[0], (r - (.8 if j % 4 in (2, 3) else 0)) * math.sin(2 * math.pi * j / 64) + c[1]) for j in range(64)]
    P.part("drum", across([(-34.4, kn(26.6)), (-33.6, kn(27.8)), (-25.6, kn(27.8)), (-24.8, kn(26.8))]), turn_x([(-36, 25.0), (-31.6, 24.0)], 30, *c)); P.part("drum", turn_x([(-32.6, 9.0), (-32.0, 9.6), (-31, 9.6)], 30, *c), turn_x([(-34, 6.4), (-31.8, 6.4)], 24, *c)); P.part("pin", turn_x([(-34.0, 2.2), (-33.2, 3.4), (-31, 3.4)], 18, *c)); P.part("drum", turn_x([(-26, 18), (-20, 18)], 30, *c))
    P.part("upper", body(lpts([(1143, 1002, 1), (1225, 1002, 1), (1225, 1085, 1), (1143, 1085, 1)]), -WM - 5.6, -WM + 2, .8, 2)); P.part("upper", body(lpts([(1157, 1083), (1220, 1083), (1232, 1090), (1145, 1090)]), -WR, -WM + 2, .5))


BT = curve([A(q) for q in ((150, 346), (178, 343.6), (204, 341.4), (250, 334.6), (300, 326), (350, 321.4), (385, 318), (405, 317), (416, 317.4), (426, 320.4), (438, 324), (455, 324.4), (475, 320), (492, 314.6), (512, 312))])
BB = curve([A(q) for q in ((150, 528), (178, 520), (205, 512.4), (250, 495.4), (300, 474), (350, 452), (400, 430), (430, 417.4), (460, 407), (490, 399), (512, 394.6))])
BW = curve([(Z(145), 20.6), (Z(250), 20.6), (Z(350), 19.6), (Z(430), 17.8), (Z(512), 17.2)])


def butt(P):
    S = [Z(X) for X in (186, 210, 250, 300, 350, 380, 398, 408, 416, 424, 434, 446, 460, 476, 492, 509)]; f = lambda z, g=0.0, n=32: (z, oval(float(BT(z)) + g, float(BB(z)) - g, float(BW(z)) + g, n, 2.7, .05))
    joint = across([(-60, q := [A(u) for u in ((140, 300), (177, 342), (186, 400), (200, 512), (204, 560), (120, 560))]), (60, q)])
    P.part("wood_butt", along([f(z) for z in [Z(170)] + S]), joint)
    P.part("cap", body(pts([(497, 308), (512, 304, 1), (512, 396), (505, 396, 1), (505, 340), (500, 334, 1)]), -WU - 1.0, WU + 1.0, .7, 2))
    # butt plate with its teeth
    rear = [(176.4, 342.6), (158, 345, 5), (146, 356, 3)] + [(147.4 + .105 * (y - 366) + (1.8 if i % 2 else 0), y) for i, y in enumerate(range(366, 486, 8))] + [(161, 490), (166, 508, 6), (176, 520, 5), (192, 521, 2), (208, 515, 1), (208, 510), (200, 511.4), (186, 400)]
    P.part("bplate", body([A(u) for u in rear] if False else pts(rear), -21.6, 21.6, 2.4, 3))
    # steel strip in the right side, oval plates of the sling, monopod socket's ball
    e = [(336, 1.0), (337, 3.4), (339, 5.2), (342, 6.2)] + [(X, 6.2) for X in (380, 420, 460, 512)]
    P.part("lever", along([(Z(X), [(10, Y(369.6) - h), (float(BW(Z(X))) + .3, Y(369.6) - h), (float(BW(Z(X))) + .3, Y(369.6) + h), (10, Y(369.6) + h)]) for X, h in e]))
    for T, a, b, s in ((A, (229.6, 425), (270, 421), 1), (L, (1732, 1150), (1773, 1154), -1)):
        P.part("lever", body(_oval(T(a), T(b), 7.4), *side(s, 18, 21.6), .5)); [P.part("pin", turn_x(sorted([(s * 20, 4.4), (s * 22.0, 4.4), (s * 22.6, 3.4)]), 20, *T(q)), box(T(q)[0] - .6, T(q)[0] + .6, *side(s, 21.9, 30), 0, 90)) for q in (a, b)]
    P.part("bplate", turn_x([(20, 3.6), (25, 3.6), (25.6, 5.6), (27, 6.6), (29, 6.6), (31, 5.2), (32, 2.6)], 24, *A((249.6, 423))))
    # shoulder rest, folded down on the butt
    P.part("lever", body(pts([(160, 344), (161, 333, 1), (156, 332), (160, 325, 3), (168, 318, 3), (192, 316.6, 1), (192, 338, 1), (182, 342)]), -9.4, 9.4, .8, 2)); z, y = A((171, 330.4)); [P.part("pin", turn_x(sorted([(s * 9, 4.0), (s * 10.4, 4.0), (s * 10.8, 3.4)]), 18, z, y)) for s in (-1, 1)]
    P.part("frame", body(pts([(190, 318.6, 1), (250, 318, 1), (250, 333, 1), (190, 335, 1)]), -7.4, 7.4, 1.4, 3)); P.part("lever", body(pts([(196, 317.4), (252, 315.4), (290, 319.6), (322, 325.4), (318, 329), (300, 327), (270, 321.6), (252, 317.8), (196, 319.4)]), -8.6, 8.6, .4))


def _oval(a, b, r, n=9):
    a, b = np.array(a), np.array(b); u = (b - a) / np.linalg.norm(b - a); w = np.array([-u[1], u[0]]); T = np.linspace(-math.pi / 2, math.pi / 2, n)
    return [tuple(b + r * (math.cos(t) * u + math.sin(t) * w)) for t in T] + [tuple(a - r * (math.cos(t) * u + math.sin(t) * w)) for t in T]


_dn = np.array(A((735.6, 262))) - np.array(A((752.6, 62))); _dn = _dn / np.linalg.norm(_dn)      # down along the magazine
MAGP = [A((735.0, 270)), A((752.8, 61.4)), A((892.6, 89)), A((880, 270))]


def magazine(P):
    k = lambda X, y: A((X + (y - 262) * -.085, y))                          # X counted at the housing's edge
    P.part("mag", body(O.round_poly([k(737.6, 292), k(736, 262), A((753.4, 63)), A((891.6, 90)), k(880.6, 262), k(879, 296)], [1, 0, 1, 1.6, 0, 1], 3), -10.6, 10.6, .7, 2)); P.part("mag", body([k(747.4, 266), k(747.4, 66), k(880, 91.5), k(880, 266)], -11.4, 11.4, .8, 2))
    for X, w, y0 in ((766.6, 4, 73), (813.6, 3.4, 83), (832, 8, 89)): P.part("mag", body(O.round_poly([k(X - w / 2, 262), k(X - w / 2, y0), k(X + w / 2, y0), k(X + w / 2, 262)], [0, 1.2, 1.2, 0], 4), -12.1, 12.1, .5))
    P.part("mag", body([A((752.4, 63)), A((752.6, 60)), A((893.6, 88)), A((893, 91))], -11.9, 11.9, .4))
    z = Z(738); P.part("round", turn_z([(z, 5.4), (z + .4, 5.95), (z + 1.4, 5.95), (z + 2.0, 5.2), (z + 3.4, 5.3), (z + 4, 5.9), (z + 46, 5.4), (z + 49, 4.5), (z + 57, 4.5), (z + 58, 4.1), (z + 68, 3.2), (z + 77, 1.2), (z + 78, .3)], 20, 2.0, AX + (311 - 288) * U))


def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (18, 10, 6, 4)[k]; m = (18, 10, 6, 4)[k]; b_ = .8 if k == 0 else 0; q = lambda L_: [A(u) for u in L_]
    P.part("upper", body(q([(505, 354), (505, 300), (675, 299), (689, 285), (718, 284), (727, 259), (762, 259), (762, 354)] if k < 2 else [(505, 354), (505, 300), (680, 299), (727, 259), (762, 259), (762, 354)]), -WU, WU, b_))
    P.part("well", body(q([(754, 354), (754, 259), (924, 272.6), (924, 303), (909, 337), (1001, 338), (1001, 354)] if k < 2 else [(754, 354), (754, 259), (924, 272), (1001, 338), (1001, 354)]), -WM, WM, b_))
    if k < 2: P.part("bblock", turn_z([(Z(915), 16.4), (Z(1010), 16.6)], m, 0, AX)); P.part("cover", body(q([(1052, 285), (1040, 279), (962, 272), (945, 258), (930, 269), (890, 271), (926, 275.4)]), -9.6, 9.6, 0)); P.part("catch", body(q([(690, 284), (690, 275), (697, 265), (717, 264), (724, 284)]), -9.6, 9.6, 0))
    P.part("rail", body(q([(505, 353), (505, 379), (1002, 379), (1002, 353)]), -WR, WR, b_)); P.part("gfront", body(q([(1000, 352), (1009, 340), (1100, 339.4), (1109, 349), (1109, 368), (1100, 382), (1000, 382)] if k < 3 else [(1000, 340), (1109, 340), (1109, 382), (1000, 382)]), -WF, WF, 1.6 if k == 0 else 0)); P.part("lower", body(q([(505, 377), (1090, 377), (1085, 386), (505, 386)]), -WL, WL, 0)) if k < 3 else None
    P.part("frame", body(q([(506, 384), (756, 384), (742, 413), (690, 412.6), (668, 420), (626, 396), (545, 390), (506, 394)]), -WU if k == 0 else -13, 13, 0))
    if k < 2:
        P.part("latch", body([L(u) for u in ((1018, 1036), (1046, 1036), (1046, 1131), (1040, 1146), (1025, 1146), (1018, 1131))], -WR - 3.6, -WR + 4, 0)); P.part("handle", turn_x([(18, 5.4), (24, 7.2), (31, 9.9), (39, 8.8), (44, 3.4)] if k == 0 else [(18, 7), (42, 7.6)], (14, 6)[k], *A((722, 365))))
        g_ = np.array(GUARD[::1 if k == 0 else 3] + GUARD[-1:]); t = np.gradient(g_, axis=0); t = t[np.linalg.norm(t, axis=1) > 0] if False else t; g_ = np.array([A(u) for u in (GUARD if k == 0 else GUARD[::3])]); t = np.gradient(g_, axis=0); u_ = np.stack([-t[:, 1], t[:, 0]], -1) / np.linalg.norm(t, axis=1)[:, None] * 1.4
        P.part("guard", body([tuple(v) for v in np.vstack([g_ + u_, (g_ - u_)[::-1]])], -6.2, 6.2, 0)); P.part("trigger", body([A(u) for u in (TRIG[::2] if k == 0 else ((712, 408), (697, 432), (707, 457), (703, 432), (720, 412)))], -3.4, 3.4, 0))
        c = L((1187, 1040)); P.part("drum", turn_x([(-34.4, 27.4), (-24.8, 27.4)], (28, 12)[k], *c), *([turn_x([(-36, 24.6), (-31.6, 24.0)], 24, *c)] if k == 0 else [])); P.part("upper", body([L(u) for u in ((1143, 1002), (1225, 1002), (1225, 1085), (1143, 1085))], -WM - 6.4, -WM + 2, 0))
    ys = ((546, 542, 530, 498, 474, 464, 454, 430, 418, 396), (546, 535, 498, 464, 452, 420, 396), (546, 490, 440, 396), (546, 396))[k]; P.part("wood_grip", vertical([gsec(y, (18, 10, 6, 4)[k]) for y in ys]))
    # barrel with its rings painted on, flash hider, gas tube
    P.part("fins", turn_z([(Z(1000), 15.4), (Z(1200), 13.8), (Z(1722), 12.2)], m, 0, AX)); P.part("gblock", turn_z([(Z(1720), 12.8), (Z(1777), 12.2)], m, 0, AX)) if k < 3 else None; P.part("gblock", body(q([(1721, 318), (1776, 318), (1776, 331), (1735, 366), (1722, 371)]), -5.4, 5.4, 0)) if k < 3 else None
    P.part("hider", turn_z([(Z(1776), 11.8), (Z(1801), 11.8), (Z(1814), 7.4), (Z(1822), 7.2), (Z(1884), 15.4), (Z(1895), 15)] if k < 2 else [(Z(1720), 10), (Z(1818), 7.4), (Z(1895), 15)], m, 0, AX), *([turn_z([(Z(1840), 5.0), (Z(1896), 14.0)], 18, 0, AX)] if k == 0 else []))
    P.part("gas", turn_z([(Z(1104), 12.8), (Z(1133), 12.8), (Z(1136), 11.4), (Z(1400), 11.4), (Z(1405), 13), (Z(1451), 13), (Z(1452), 11.4), (Z(1640), 11.4), (Z(1642), 12.6), (Z(1718), 12.6), (Z(1730), 10.4)] if k < 2 else [(Z(1104), 12), (Z(1730), 12)], (16, 10, 6, 4)[k], 0, Y(357)))
    if k < 3:
        P.part("collar", turn_z([(Z(1137), 16.4), (Z(1197), 16.4)], m, 0, AX)); P.part("harm", folded(body(q([(1146, 290), (1190, 290), (1160, 233), (1138, 213), (1124, 211), (1121, 235), (1144, 250)]), -5.6, 5.6, 0)))
        a, b = np.array(A((1123, 221.6))), np.array(A((970, 192))); d = (a - b) / np.linalg.norm(a - b); t = math.degrees(math.atan2(d[1], d[0])); N = np.linalg.norm(a - b)
        P.part("wood_handle", folded(turn_z([(0, 13.6), (30, 14.6), (68, 11.8), (84, 9.4), (99, 12.6), (N, 12)] if k < 2 else [(0, 13.6), (N, 11)], (14, 8, 5)[k], 0, 0) + " | rot(0,%.3f,0)" % -t + at(0, b[1], b[0])))
    # legs
    y = Y(394); o = np.array([0, y - 4, Z(1428)]); d = np.array([.42, -1.0, LEAN]); d /= np.linalg.norm(d); P.part("bipod", body(q([(1406, 366), (1450, 366), (1449, 400), (1408, 400)]), -8.4, 8.4, 0))
    for s in (-1, 1):
        D = d * [s, 1, 1]; f = o + [s * 6.0, 0, 0] + D * LEG; h = o + [s * 6.0, 0, 0]; r = (12, 6, 4, 3)[k]
        if k < 2: P.part("leg", tube([tuple(h), tuple(h + D * 172)], 7.8, r)); P.part("leg", tube([tuple(h + D * 168), tuple(f - D * 2)], 5.8, r))
        else: P.part("leg", tube([tuple(h), tuple(f - D * 2)], 7.0, r))
        if k < 3: P.part("foot", body([(f[2] + a, f[1] + b) for a, b in ([(-26, -1.6), (24, -1.6), (37, 4), (24, 2), (-26, 2), (-37, 5)] if k == 0 else [(-36, -1.6), (36, -1.6), (36, 4), (-36, 4)])], f[0] - 13, f[0] + 13, 0))
    # sights
    x, z = OFF(), Z(FS); t = line(z)
    if k < 2:
        P.part("fsight", along([(Z(1704), u := [(2, AX + 9), (-6, AX + 15.6), (x + 9, t - 10), (x - 7.4, t - 10), (x - 7.4, t - 18.4), (-12.4, AX + 5)]), (Z(1725), u)])); [P.part("fsight", box(Z(1704), Z(1726), x + s * 6.6 - 1.2, x + s * 6.6 + 1.2, t - 12, t + 6)) for s in (-1, 1)]; P.part("fsight", box(z - 2, z + 3, x - 1, x + 1, t - 11, t))
    else: P.part("fsight", box(Z(1704), Z(1726), x - 7, x + 7, AX + 6, t + 5))
    z = Z(RS); t = line(z); P.part("rsight", body([L(u) for u in ((1112, 1006), (1116, 992), (1122, 1002), (1255, 993), (1268, 999), (1268, 1008), (1120, 1012))], x - 2.6, x + 4, 0)) if k < 2 else None; P.part("rsight", box(z - 1.4, z + 1.4, x - 4.8, x + 4.8, t - 14, t + 5.1), *([turn_z([(z - 9, 2.9), (z + 9, 2.9)], 10, x, t)] if k == 0 else [])) if k < 3 else None
    # butt
    S = [Z(X) for X in ((170, 210, 300, 380, 408, 426, 446, 476, 509), (170, 300, 405, 436, 509), (170, 400, 509), (150, 509))[k]]; P.part("wood_butt", along([(z, oval(float(BT(z)), float(BB(z)), float(BW(z)), n, 2.6, .05)) for z in S]))
    if k < 3: P.part("bplate", body(q([(176, 342), (158, 345), (146, 356), (161, 490), (168, 513), (190, 521), (207, 515), (200, 508)] if k < 2 else [(176, 342), (146, 350), (168, 518), (206, 514)]), -21.4, 21.4, 2.0 if k == 0 else 0))
    if k < 2: P.part("lever", body(q([(161, 342), (157, 328), (168, 318), (250, 318), (250, 333), (190, 335), (182, 342)]), -8.8, 8.8, 0))
    if k == 0: P.part("cap", body(q([(498, 306), (512, 304), (512, 396), (505, 396), (505, 340)]), -WU - 1, WU + 1, 0)); [P.part("lever", body(_oval(T(a), T(b), 7.4, 5), *side(s, 18, 21.2), 0)) for T, a, b, s in ((A, (229.6, 425), (270, 421), 1), (L, (1732, 1150), (1773, 1154), -1))]
    P.part("w_mag", body([A(u) for u in ((734.4, 285), (753, 61), (893, 89), (878, 285))], -11.6, 11.6, 1.2 if k == 0 else 0))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Blued steel worn grey at the edges, gas tube and front collar left bright, trigger group turned reddish; dark walnut."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    import woods as WD
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    PX, PY = 709 + (z - 50) / U, 311 - (y - AX) / U                           # the photo's pixels
    LX, LY = 1279 - (z - 50) / UL, 1050 - (y - AX) / UL
    mix = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / (TAG + ".glb"))); fpv = "mag" in names
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark, mag = is_("wood_butt", "wood_grip", "wood_handle"), is_("round"), is_("inner"), is_("mag", "w_mag")
    d = np.full(len(p), 1.0); d[~wood] = SF.edges(str(_HERE), mk(lambda q: not q.startswith("wood") and q not in ("inner", "fins")), p[~wood], deg=22, reach=0.0014); d[wood] = SF.edges(str(_HERE), mk(lambda q: q.startswith("wood")), p[wood], deg=26, reach=0.0014)
    for q, v in ((mag, .62), (is_("slide"), .5), (rnd, .8), (is_("rsight", "drum"), .5), (is_("fins", "barrel"), .42)): AO = np.where(q, np.maximum(AO, v), AO)
    base = np.array((50, 51, 56), float); c = np.zeros(p.shape) + base
    for q, k in dict(well=1.06, cover=.9, catch=.9, latch=1.2, bipod=.84, leg=.82, foot=.84, hider=.72, collar=.8, harm=.9, drum=.9, fsight=.9, rsight=.95, fins=.74, barrel=.74, lever=1.1, cap=1.1).items(): c[is_(q)] = base * k
    for q, v in {"pin": (84, 84, 82), "trigger": (92, 90, 86), "guard": (88, 84, 80), "frame": (74, 56, 52), "handle": (70, 69, 66), "slide": (92, 89, 86), "rail": (62, 60, 63), "gas": (98, 95, 88), "gblock": (108, 106, 100), "mag": (56, 60, 68), "w_mag": (56, 60, 68), "bplate": (82, 82, 80)}.items(): c[is_(q)] = v
    if not fpv: c[is_("gas") & ((PX < 1136) | ((PX > 1403) & (PX < 1452)))] = base * .8
    c[is_("frame") & (PX < 536) & (PY < 384)] = (76, 76, 78)
    c[is_("lever") & (PX < 330) & (PY < 345)] = (78, 79, 80)
    if fpv: c[is_("frame") & (PX < 260)] = (34, 34, 35)                       # leather of the shoulder rest
    rd = is_("barrel", "gas", "leg", "bipod", "gblock", "collar"); d = np.where(rd & (np.abs(n[:, 2]) < .25), np.maximum(d, .0011), d)
    d = np.where(is_("fins"), np.where(np.hypot(x, y - AX) > np.interp(PX, (1000, 1200, 1440, 1720), (15.8, 14.4, 13.4, 12.6)) - .7, .0004, .003), d) if fpv else d
    metal = ~(wood | rnd | dark)
    blank = c[metal]; c[metal] = SF.metal(blank, p[metal], n[metal], AO[metal], d[metal], noise, np.ones(int(metal.sum()), bool), sheen=1.15, nicks=.45, wear=.6, halo=.6, keep=show.kept); show.steel(metal, blank, .42, AO)
    if fpv: k = is_("frame") & (PX < 260); show.tell(k, .05 * AO[k], .72)
    if not fpv: k = is_("fins") & ~((PX > 1132) & (PX < 1200)); t = ((PX[k] - FIN0) / FINP) % 1; c[k] *= np.where((t < .22) | (t > .82), 1.35, .5)[:, None]; show.dull(k, np.where((t < .22) | (t > .82), 1, .35))
    if fpv:                                                                  # holes in the gas tube
        r = np.arctan2(p[:, 0] * 1e3, y - Y(357))
        for X in (1302.6, 1312.4, 1322.6, 1477, 1487, 1496.6): show.hole(c, is_("gas") & (np.hypot((((r / (math.pi / 4)) + .5) % 1 - .5) * (math.pi / 4) * 11.6, z - Z(X)) < 1.5), (10, 10, 11))
    # marks: maker at the left, model at the right, number on the latch
    def mark(s, U_, V, ratio, where, k_=.7, col=(150, 150, 146)):
        i = where & (U_ > 0) & (U_ < 1) & (V > 0) & (V < 1)
        if i.any(): t = SF.stamp(s, U_[i], V[i], ratio) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1); c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t); show.deeper(i, .12 * t)
    lf, rt = is_("upper") & (n[:, 0] < -.6), is_("upper") & (n[:, 0] > .6)
    for s, a, b, y0, y1 in (("\u010cESKOSLOVENSK\u00c1 ZBROJOVKA, A.S.", 1253, 1428, 1047, 1058), ("BRNO", 1324, 1358, 1064, 1076)): mark(s, (LX - a) / (b - a), (LY - y0) / (y1 - y0), (b - a) / (y1 - y0), lf, .6)
    mark("LEHK\u00dd KULOMET ZB VZ. 26.", (PX - 586) / 98, (PY - 319) / 10, 9.8, rt, .6); mark("3355", (LY - 1070) / 30, (1042 - LX) / 13, 30 / 13, is_("latch") & (n[:, 0] < -.6), .8, (180, 178, 172))
    show.hole(c, is_("hider") & (np.hypot(x, y - AX) < 5.0) & (n[:, 2] > -.5) & (z > Z(1830)) & (AO < .3), (11, 11, 12))
    q = is_("hider") & (z > Z(1822)) & ((x * n[:, 0] + (y - AX) * n[:, 1]) < 0); c[q] *= .55; show.dull(q, .4)
    for i in range(5):                                                       # holes of the flash hider
        zz = Z(1829 + 12.2 * i); a = np.arctan2(y - AX, x); r = np.hypot(x, y - AX); s_ = np.abs(((a / (math.pi / 4) + .5 * (i % 2)) + .5) % 1 - .5) * (math.pi / 4) * r; show.hole(c, is_("hider") & (np.hypot(s_, z - zz) < 1.45) & (n[:, 0] * x + n[:, 1] * (y - AX) > 0), (10, 10, 11))
    if rnd.any(): k = rnd; b = np.where((z[k] > Z(738) + 58)[:, None], np.array([128.0, 96.0, 74.0]), np.array([132.0, 112.0, 70.0])); c[k] = b * (.8 + .3 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 58 * AO[k])[:, None]; show.brass(k, b, p, AO, noise)
    for w_, tone, grain, sc in ((is_("wood_butt"), (.74, .57, .49), 0, 17), (is_("wood_grip"), (.70, .53, .45), 1, 17), (is_("wood_handle"), (.70, .50, .42), 0, 15)):
        if w_.any():
            P, Q, a, e = p[w_], n[w_], AO[w_], d[w_]; P2, Q2 = (P[:, [0, 2, 1]], Q[:, [0, 2, 1]]) if grain else (P, Q)
            B = P2 + np.stack([noise(P2, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
            c[w_] = np.clip(WD.worn(SF.walnut(B, Q2, a, e, noise, (0, .22, .97), (0, .10), sc, .9) * tone, "zb26", not fpv, GAIN[not fpv], P, Q, a, e, noise, 40, steel=p[metal][::9], hands=np.zeros(len(P)) + .25, used=.7, keep=show.kept), 0, 235); show.wood(w_, AO)
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)


def script():
    P = Script()
    upper(P); frame(P); front(P); sights(P); butt(P); magazine(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]
