"""m3.py : US M3 submachine gun ("Grease Gun", Guide Lamp), made new from photos 2026-12-30 at real size: 579 mm with the stock in, 757 mm with it out, as here.
R(X, Y) = a pixel of williams_1.jpg (right side, level, .318 mm a pixel); everything read off it stands in MEASURES.md. A column c of williams_2 (left side) is column 1965 - c here, its rows lie 12 lower.
Millimetres, x right, y up, z to the muzzle, bore at y = AX, in the axes of our PPS-43, whose clips move it (m3_clips.py); the game's gun points to -z.
Parts: `gunlock` = the bolt, at the rear while the gun is ready (it fires from the open bolt); `safe`, a spare part of the rig = the crank at the right, turned about CRANK to cock and back at the front at once; `cock` = the trigger.
The cover of the port is the safety: open in the hand, closed on the carried gun. Peep and blade; the peep is wider than life. No sling."""
import math
import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _p in (str(_ROOT),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import cast as CA
import outline as O
from cast import Script, across, along, at, circ, round_poly, tube, turn_x, turn_z, vertical
from outline import body, pts
from solids import box, capsule, curve, side, spaced

ROOT, TAG = "w_m3", "m3"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.3, "fsight": 1.8, "tube": 1.0, "collar": 1.0, "nut": .9, "barrel": .7, "frame": .8, "grip": .85, "plate": .8, "well": .8, "bracket": .95, "hinge": 1.1, "cover": .9, "felt": .7, "trigger": .9, "guard": .7, "crank": 1.0, "bolt": .8,
         "mag": .65, "case": .7, "bullet": .7, "stock": .55, "loop": .7, "oiler": .7, "catch": .8, "pin": .8}
GAIN = (1.0, 1.4)
CREASE = {"grip": 40, "tube": 40}

S = .318
AX, ZT, XT = 43.0, -33.0, 549.0
R = lambda q: (ZT + (q[0] - XT) * S, AX + (195 - q[1]) * S)
Z = lambda X: ZT + (X - XT) * S
Y = lambda v, X=0: AX + (195 - v) * S
O.setup(R, Z, Y)
MUZ = Z(1870)
TC, TR = AX + 3.2, 21.6                                                  # the tube: its middle lies a little above the bore
XC = -.0007                                                              # the PPS-43's aiming eye lies there
BACK = np.array([0.0, 0.0, -1.0])
TRAVEL = 100.0
RS, FS = 321.0, 1211.0
_r, _f = (Z(RS), Y(66)), (Z(FS), Y(85))
line = lambda z: _r[1] + (_f[1] - _r[1]) * (z - _r[0]) / (_f[0] - _r[0])
OFF = lambda z=0: 0.0
PIN = R((520, 352))
TRIG = [(497, 372), (551, 372), (551, 440), (549, 454), (542, 461), (502, 457), (493, 451), (496, 410)]
GUARD = [(478, 476), (500, 481), (530, 487), (560, 490), (600, 487), (640, 475), (668, 454), (684, 434), (692, 413)]
CRANK = R((875, 380))                                                    # its axis (z, y)
KNOB = np.array([33.5, Y(276), Z(1054)])                                  # middle of its handle, at the front
SWING = 100.0                                                             # degrees it turns to the rear
MW, WW, FW, GW = 11.8, 14.4, 12.4, 14.6                                   # half widths: magazine, its housing, housing of the trigger, grip
OUT = 560                                                                # the stock is pulled out by that many pixels, 178 mm
RODX = 15.5


def _to_fpv(p, n):
    p, n = np.array(p, float), np.array(n, float)
    return np.c_[XC - p[:, 0], p[:, 1], -p[:, 2]], np.c_[-n[:, 0], n[:, 1], -n[:, 2]]


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["bolt"], "safe": ["crank"], "cock": ["trigger"], "magazine": ["mag", "case", "bullet"]}),
          "world": (lambda p, n: (np.array(p, float), np.array(n, float)), {ROOT: None, "mag1": ["w_mag"]})}


def sector(r0, r1, a0, a1, n=16):
    """Bent sheet round the tube: section (x, y) between two radii and two angles (0 = right, 90 = top)."""
    t = [math.radians(a0 + (a1 - a0) * j / n) for j in range(n + 1)]
    return [(r1 * math.cos(a), TC + r1 * math.sin(a)) for a in t] + [(r0 * math.cos(a), TC + r0 * math.sin(a)) for a in t[::-1]]


HINGE = (-7.6, Y(99))


def flip(q, deg):
    """Section (x, y) turned to the left about the hinge."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); hx, hy = HINGE
    return [(hx + (x - hx) * c - (y - hy) * s, hy + (x - hx) * s + (y - hy) * c) for x, y in q]


# --------------------------------------------------------------------------- grip, in axes of its own: its lower end falls 7.8 degrees to the front
LEAN = 7.8
_c, _s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
G0 = R((400, 500))


def loc(q):
    z, y = R(q); z -= G0[0]; y -= G0[1]
    return z * _c - y * _s, z * _s + y * _c


GPLACE = " | rot(0,%.3f,0)" % LEAN + at(0, G0[1], G0[0])
GF = curve([loc(q)[::-1] for q in ((512, 326), (507, 350), (501, 372), (492, 402), (478, 470), (465, 560), (451, 626), (447, 645))])
GR = curve([loc(q)[::-1] for q in ((322, 322), (331, 346), (337, 368), (338, 388), (333, 412), (314, 482), (296, 545), (282, 594), (280, 622))])
GV = curve([(loc((420, 340))[1], FW - .1), (loc((420, 362))[1], FW + .3), (loc((420, 395))[1], GW), (loc((420, 640))[1], GW)])
GLOW = loc((365, 640))[1]


def gsec(h, k=0.0, n=30):
    y = GLOW + h; f, r = GF(y) - k, GR(y) + k; c, a, w = (f + r) / 2, (f - r) / 2, GV(y) - k; e = lambda u: math.copysign(abs(u) ** (2 / 3.7), u)
    return (y, [(w * e(math.cos(t)), c + a * e(math.sin(t))) for t in (2 * math.pi * (j + .5) / n for j in range(n))])


GH = loc((420, 330))[1] - GLOW

HOLLOW = lambda a=840, b=1200, r=20.2, n=44: turn_z([(Z(a), r), (Z(b), r)], n, 0, TC)
MAGHOLE = (Z(1063.4), Z(1187.4))


def well_cut(k=0.0, top=250):
    return box(MAGHOLE[0] - k, MAGHOLE[1] + k, -MW - .35 - k, MW + .35 + k, Y(500), Y(top))


def receiver(P):
    port = vertical([(0, q := round_poly([(-13.9, Z(932)), (13.9, Z(932)), (13.9, Z(1170)), (-13.9, Z(1170))], 6.0, 5)), (40, q)]) + " | rot(42,0,0) | move(0,0,%.3f)" % TC
    P.part("tube", turn_z([(Z(275), 16.8), (Z(276.6), 18.6), (Z(280), 20.2), (Z(286), 21.2), (Z(294), TR), (Z(872), TR), (Z(1194), TR)], 60, 0, TC), HOLLOW(), port, well_cut())
    P.part("pin", turn_z([(Z(267), 2.6), (Z(268), 3.1), (Z(280), 3.1)], 14, 0, Y(210)))
    # the seam between both halves, on top
    rng = np.random.default_rng(3); xs = np.linspace(402, 914, 38); b = lambda X, k=1.0: (Z(X), [((1.9 + .5 * u) * math.cos(t) * k, TC + TR - .35 + (.75 + .35 * v) * math.sin(t) * k) for t in np.linspace(0, math.pi, 6)] + [(-1.5, TC + TR - .9), (1.5, TC + TR - .9)])
    R_ = []
    for X in xs: u, v = rng.uniform(-1, 1, 2); R_.append(b(float(X)))
    P.part("tube", along(R_))
    # collar, bead of the weld, thread, nut with its ratchet teeth, barrel
    P.part("collar", turn_z([(Z(1180), 22.6), (Z(1187), 24.4), (Z(1192), 25.8), (Z(1198), 26.4), (Z(1246), 26.4), (Z(1251), 25.6), (Z(1254), 24.6)], 60, 0, AX), HOLLOW(1100, 1196, 20.4)); P.part("inner", turn_z([(Z(1194.6), 21.5), (Z(1195.4), 21.5)], 30, 0, TC))
    P.part("collar", along([(Z(X), [((r_ + .28 * math.sin(7.3 * j + X)) * math.cos(j * math.pi / 26), AX + (r_ + .28 * math.sin(7.3 * j + X)) * math.sin(j * math.pi / 26)) for j in range(52)]) for X, r_ in ((1253, 25.0), (1257, 26.6), (1263, 27.2), (1270, 27.0), (1275, 25.6))]))
    P.part("nut", turn_z([(Z(1270), 24.6), (Z(1290), 24.6)], 48, 0, AX)); m = 52; tooth = lambda r, d: [((r - (d if j % 2 else 0)) * math.cos(j * math.pi / m), AX + (r - (d if j % 2 else 0)) * math.sin(j * math.pi / m)) for j in range(2 * m)]
    P.part("nut", along([(Z(1283), tooth(27.0, .9)), (Z(1285.4), tooth(28.3, 1.2)), (Z(1298), tooth(28.3, 1.2)), (Z(1299.6), tooth(27.0, 0))]))
    P.part("nut", turn_z([(Z(1299), 27.4), (Z(1300.4), 28.5), (Z(1318), 28.5), (Z(1320.6), 27.6), (Z(1323), 25.0), (Z(1331), 21.0), (Z(1342), 16.2), (Z(1351), 12.2), (Z(1357), 9.9), (Z(1358.6), 9.2)], 64, 0, AX), *["cyl(d=5.0,h=12) | move(0,0,0)" + " | rot(0,-32,0) | rot(%d,0,0)" % a + at(0, AX, Z(1341)) if False else turn_x([(s * 9, 2.4), (s * 30, 2.4)][::s], 14, Z(1341), AX - 1.5) for s in (-1, 1)])
    P.part("barrel", turn_z([(Z(1140), 10.8), (Z(1150), 11.6), (Z(1196), 11.6), (Z(1197), 9.4), (Z(1864), 9.4), (Z(1868.4), 8.9), (MUZ, 8.0)], 44, 0, AX), turn_z([(Z(1139), 7.4), (Z(1146), 6.3), (Z(1190), 6.2)], 24, 0, AX), turn_z([(Z(1800), 5.7), (Z(1866), 5.75), (MUZ + 1, 6.7)], 28, 0, AX)); P.part("inner", turn_z([(Z(1802), 5.9), (Z(1805), 5.9)], 16, 0, AX)); P.part("inner", turn_z([(Z(1186), 6.5), (Z(1188), 6.5)], 16, 0, AX))
    for x in (-10.4, 10.4): P.part("pin", turn_z([(Z(800), 2.5), (Z(1195), 2.5)], 12, x, TC + 3.5))      # rods the bolt runs on
    # spring that holds the nut
    P.part("catch", body(pts([(1236, 277), (1262, 279), (1270, 286), (1290, 294, 2), (1294, 301, 2), (1288, 304, 1), (1266, 296, 2), (1256, 286, 2), (1236, 283)]), -4.6, 4.6, .4))


def housing(P):
    fr = [(290, 240), (290, 312), (300, 336, 3), (326, 362, 4), (344, 380, 3), (500, 379), (608, 377, 4), (630, 383, 3), (650, 399, 3), (666, 410), (700, 410), (1000, 336), (1060, 336), (1060, 240)]
    P.part("frame", body(pts(fr, 0, 4), -FW, FW, 2.4, 3), HOLLOW(836, 1200, 20.5), well_cut(-.6))
    P.part("grip", vertical([gsec(h, k) for h, k in ((0, 3.4), (.45, 1.9), (1.5, .8), (3.2, .1), (5, 0), (16, 0), (30, 0), (46, 0), (58, 0), (66, 0), (72, 0), (77, 0), (81, 0), (85, 0), (89, 0), (GH - 3, 0), (GH, 0))]) + GPLACE)
    pan = [(385, 371), (456, 371), (464, 378), (463, 392), (419, 606), (412, 619), (400, 623), (326, 613), (314, 604), (313, 592), (368, 386), (374, 376)]
    for s in (-1, 1): P.part("grip", body(pts(pan, .8, 2), *side(s, GW - 1, GW + .55), .45))
    P.part("trigger", body(O.soft(TRIG, 1.0, 3, 2), -4.6, 4.6, 1.3, 3)); P.part("guard", O.strap(GUARD, 1.5, 5.4))
    # sheet of the housing with the tubes for the stock's rods, their wire
    P.part("plate", body(pts([(660, 284), (1040, 284), (1052, 300), (1052, 351), (1036, 348, 6), (1012, 340, 10), (988, 350, 12), (912, 408, 14), (886, 416, 10), (663, 416, 2)], 0, 4), -FW - .9, FW + .9, .6, 2), HOLLOW(836, 1200, 20.6), well_cut(-.4))
    for s in (-1, 1):
        P.part("plate", turn_z([(Z(657), 5.0), (Z(658), 5.5), (Z(970), 5.5), (Z(972), 5.0)], 24, s * RODX, Y(273)), turn_z([(Z(650), 4.3), (Z(980), 4.3)], 18, s * RODX, Y(273))); P.part("plate", body(pts([(660, 276), (968, 276), (968, 292), (660, 292)]), *side(s, FW - .5, FW + 2.4), .4))
        P.part("inner", turn_z([(Z(800), 4.35), (Z(801), 4.35)], 10, s * RODX, Y(273)))
        for a, b in ((676, 716), (728, 772)): P.part("plate", body(round_poly([R(q) for q in ((a, 288), (b, 288), (b - 5, 306), (a + 5, 306))], 2.6, 3), *side(s, FW, FW + 2.1), 1.0, 2))
        # rear bracket: tube for the rod, plate up the side, two flaps, button
        P.part("bracket", turn_z([(Z(280), 4.8), (Z(281.4), 5.4), (Z(496.6), 5.4), (Z(498), 4.8)], 24, s * RODX, Y(270)), turn_z([(Z(270), 4.0), (Z(505), 4.0)], 18, s * RODX, Y(270))); P.part("bracket", body(pts([(287, 214, 1), (484, 214, 1), (485, 272), (287, 272)]), *side(s, 17.6, 21.0), .5))
        for q in ([(286, 276), (374, 276), (372, 322, 1), (364, 330, 2), (354, 330, 3), (287, 296, 1)], [(412, 276), (492, 276), (492, 296, 1), (440, 330, 3), (420, 330, 2), (413, 322, 1)]): P.part("bracket", body(pts(q), *side(s, FW - 1, FW + 2.0), .5))
        z, y = R((389, 293)); P.part("pin", across(sorted([(s * 14, circ(z, y, 6.2, 20)), (s * 15.2, circ(z, y, 6.2, 20)), (s * 15.8, circ(z, y, 5.6, 20))]))); P.part("pin", across(sorted([(s * 14, circ(z, y, 4.4, 24)), (s * (17.8 if s > 0 else 21.0), circ(z, y, 4.4, 24)), (s * (18.4 if s > 0 else 21.8), circ(z, y, 3.7, 24))])))
    P.part("pin", tube([(FW + 1.2, *R((q, v))[::-1]) for q, v in ((536, 326), (540, 324), (600, 307), (662, 290))], 1.9, 10))
    for q in ((524, 340),): z, y = R(q); P.part("pin", turn_x([(-FW - .7, 1.5), (-FW - .3, 2.0), (-FW + 1, 2.0)], 14, z, y))


def well(P):
    w = pts([(1052, 246), (1052, 480, 1.4), (1192, 480, 1.4), (1192, 352), (1194, 330, 3), (1202, 306, 6), (1216, 288, 6), (1234, 278), (1234, 246)], 0, 4)
    P.part("well", body(w, -WW, WW, 2.2, 3), HOLLOW(836, 1200, 20.3), well_cut(.2, 240))
    P.part("inner", box(MAGHOLE[0] - .2, MAGHOLE[0] + .05, -MW, MW, Y(470), Y(262))); P.part("inner", box(MAGHOLE[1] - .05, MAGHOLE[1] + .2, -MW, MW, Y(470), Y(262)))
    for s in (-1, 1): P.part("well", body(pts([(1159.5, 296), (1161.5, 288), (1164.5, 288), (1166.5, 296), (1166.5, 479), (1159.5, 479)]), *side(s, WW - 1, WW + .55), .35))
    P.part("well", body(pts([(1190, 334), (1196, 330, .6), (1196, 482, .6), (1190, 482)]), -9.6, 9.6, .3)); [P.part("pin", turn_z([(Z(1194), 1.6), (Z(1199), 1.6), (Z(1200), 1.1)], 12, x, Y(356))) for x in (-4, 4)]
    # catch of the magazine: hook at the right, plate in its square loop at the left
    P.part("catch", body(pts([(1055, 316, 1), (1083, 316, 1), (1083, 346, 1.4), (1055, 346, 1.4)]), WW - 1, WW + 2.6, .7, 2)); P.part("catch", body(pts([(1072, 285, .6), (1083, 285, .6), (1083, 320), (1072, 320)]), WW - 1, WW + 1.6, .4))
    c = pts([(1052, 292, 2), (1101, 292, 2), (1101, 346, 2), (1052, 346, 2)], 0, 3); P.part("catch", body(c, -WW - 3.4, -WW + 1, .8, 2)); z, y = R((1079, 312)); P.part("catch", turn_x([(-WW - 3.9, 2.4), (-WW - 3.5, 2.8), (-WW - 2, 2.8)], 18, z, y))
    o, i = [round_poly([R(q) for q in p], r, 4) for p, r in (([(1041, 276), (1113, 276), (1113, 360), (1041, 360)], 3.4), ([(1047, 282), (1107, 282), (1107, 354), (1047, 354)], 2.0))]
    P.part("loop", body(o, -WW - 5.6, -WW + 1.4, .5), across([(-30, i), (0, i)]))


def fittings(P):
    # sling loops at the left: wire between two flattened ends welded on
    for a, b, v in ((983, 1185, 198), (335, 530, 191.5)):
        y = Y(v); x = -math.sqrt(TR ** 2 - (y - TC) ** 2)
        P.part("loop", tube([(x - .6, y, Z(a + 14)), (x - 1.4, y, Z(a + 30)), (x - 5.6, y - .6, Z(a + 52)), (x - 7.0, y - .8, Z(a + 62)), (x - 7.0, y - .8, Z(b - 62)), (x - 5.6, y - .6, Z(b - 52)), (x - 1.4, y, Z(b - 30)), (x - .6, y, Z(b - 14))], 1.9, 10))
        for c, d in ((a, a + 46), (b - 46, b)): P.part("loop", body(round_poly([R(q) for q in ((c, v - 12), (d, v - 8), (d, v + 8), (c, v + 12))], 1.6, 3), x - 2.2, x + 2.4, 1.0, 2))
    # oiler in its clip, ball on its chain
    y = Y(308); x = -FW - 5.2
    P.part("oiler", turn_z([(Z(732), 4.0), (Z(734), 4.6), (Z(746), 4.6), (Z(747), 4.0), (Z(750), 4.0), (Z(751), 4.6), (Z(900), 4.6), (Z(903), 3.8)], 24, x, y)); P.part("oiler", along([(z, [(x + 5.3 * math.cos(t), y + 5.3 * math.sin(t)) for t in np.linspace(-1.9, -math.pi - 1.4, 14)] + [(x + 4.7 * math.cos(t), y + 4.7 * math.sin(t)) for t in np.linspace(-math.pi - 1.4, -1.9, 14)]) for z in (Z(752), Z(840))]))
    P.part("oiler", body(pts([(770, 318), (850, 318), (846, 350, 3), (836, 358, 3), (786, 358, 3), (776, 350, 3)]), -FW - 1.9, -FW, .4)); [P.part("pin", turn_x([(-FW - 2.8, 1.9), (-FW - 2.4, 2.5), (-FW - 1, 2.5)], 16, *R(q))) for q in ((791, 341), (830, 341))]
    z, y = R((878, 364)); P.part("pin", turn_x([(-FW - 5.6, 1.0), (-FW - 5.0, 2.1), (-FW - 3.6, 2.7), (-FW - 2.2, 2.1), (-FW - .6, 1.4)], 16, z, y)); P.part("loop", tube([(-FW - 2.6, y + 2, z), (-FW - 2.4, y + 6, z + .6), (-FW - 1.4, y + 8.6, z + 1.0)], .9, 6))


def cover(P, deg):
    # leaf of the hinge riveted to the left, the hinge
    P.part("hinge", along([(z, sector(TR - .3, TR + 1.0, 108, 176, 12)) for z in (Z(920), Z(1187))])); P.part("hinge", along([(z, sector(TR + .8, TR + 1.9, 112, 158, 8)) for z in (Z(1002), Z(1100))]))
    for X in (1020, 1082): a = math.radians(142); P.part("pin", turn_x([(-1.4, 2.0), (-.7, 2.9), (2, 2.9)], 16, 0, 0) + " | rot(%.1f,0,0)" % (180 - 142) + at((TR + 1.9) * math.cos(a), TC + (TR + 1.9) * math.sin(a), Z(X)))
    hx, hy = HINGE
    for a, b, r in ((917, 963, 2.9), (964.6, 1134.4, 2.7), (1136, 1182, 2.9)): P.part("hinge", turn_z([(Z(a), r - .3), (Z(a) + .3, r), (Z(b) - .3, r), (Z(b), r - .3)], 20, hx, hy))
    P.part("hinge", turn_z([(Z(908), 1.4), (Z(1190), 1.4)], 12, hx, hy)); P.part("hinge", along([(z, sector(TR + .6, TR + 6.2, 104, 113, 3)) for z in (Z(920), Z(1180))]))
    # cover: a bent sheet with a rolled lip, felt and catch inside
    t = lambda q: flip(q, deg)
    P.part("cover", along([(Z(917), t(sector(TR + 1.5, TR + 2.6, -9, 105, 22))), (Z(1190), t(sector(TR + 1.5, TR + 2.6, -9, 105, 22)))])); P.part("cover", along([(z, t(sector(TR + 2.0, TR + 3.5, -20, -7, 4))) for z in (Z(917), Z(1190))]))
    P.part("cover", along([(z, t([(hx - .5, hy + 2.6), (hx + 3, hy + 2.5), (hx + 6.4, TC + TR + 1.9), (hx + 6.0, TC + TR + .9), (hx + 2, hy + .4)])) for z in (Z(965), Z(1134))]))
    P.part("felt", along([(z, t(sector(TR + .5, TR + 1.6, 1, 96, 18))) for z in (Z(925), Z(1182))])); P.part("cover", along([(z, t(sector(TR - .5, TR + .7, 26, 74, 10))) for z in (Z(960), Z(1146))]))
    for X, a in ((987, 60), (1119, 60), (1054, 43)):
        for r0, r1, sgn in ((TR + 2.3, TR + 3.3, 1), (TR - 1.2, TR - .3, -1)):
            c = [(r0 * math.cos(math.radians(a)), TC + r0 * math.sin(math.radians(a))), (r1 * math.cos(math.radians(a)), TC + r1 * math.sin(math.radians(a)))]; c = t(c); e = c if sgn > 0 else c[::-1]; w = math.degrees(math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]))
            P.part("pin", turn_x([(-1.0, 2.7), (.5, 2.7), (.95, 1.9)], 16, 0, 0) + " | rot(%.2f,0,0)" % -w + at(e[0][0], e[0][1], Z(X)))


def stock_path():
    """Middle line of the wire, from the left rod's front end round the shoulder piece to the right one's."""
    q = [(RODX, 470, 269), (RODX, 200 - OUT + 100, 268.5), (RODX, 128 - OUT, 268), (15.4, 92 - OUT, 270), (14.2, 66 - OUT, 281), (10.6, 52 - OUT, 302), (6.0, 49 - OUT, 326), (4.3, 51 - OUT, 346), (6.2, 57 - OUT, 368), (10.4, 68 - OUT, 392), (13.2, 82 - OUT, 420), (14.0, 92 - OUT, 456), (14.0, 93 - OUT, 496), (13.2, 87 - OUT, 536), (10.2, 79 - OUT, 566), (5.0, 72 - OUT, 580)]
    r = [(x, *R((c, v))[::-1]) for x, c, v in q]; s = r[:2] + CA.smooth(r[2:] + [(-x, y, z) for x, y, z in r[2:][::-1]], 3) + r[:2][::-1]; n = len(s)
    return [(x if i < 2 else -abs(x) if i >= n - 2 else x, y, z) for i, (x, y, z) in enumerate(s)]


def sights(P):
    e = [R((X, v)) for X, v in ((318.6, 130), (318, 66), (321, 54), (328, 49), (337, 50), (343, 60), (345.4, 79), (352, 89), (365, 97), (392, 109), (400, 130))]; y = _r[1]; r = 5.5
    top = lambda s: along([(z, [(s * r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9)] + [(0, y + 12), (s * 9, y + 12), (s * 9, y)]) for z in (Z(300), Z(420))])
    P.part("rsight", body(round_poly(e, [0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 0], 3), -r, r, .3), box(Z(324), Z(420), -4.2, 4.2, Y(121), Y(20)), top(1), top(-1), turn_z([(Z(310), 2.9), (Z(320), 2.5), (Z(323), 2.5), (Z(330), 2.9)], 32, 0, y))
    P.part("rsight", body(pts([(314, 124), (404, 126), (404, 114, 1), (394, 111, 1), (330, 113, 1), (314, 118, 1)]), -7.4, 7.4, .8, 2))
    P.part("fsight", body(pts([(1190, 122), (1196, 108), (1205, 87, .6), (1210, 85), (1231, 86, 1), (1234, 92), (1239, 110), (1240, 122)], 0, 2), -1.25, 1.25, .15)); P.part("fsight", body(pts([(1188, 122), (1194, 110, 1), (1238, 108, 1), (1241, 122)]), -4.2, 4.2, .9, 2))


def magazine(P):
    ring = lambda v, w, a, b, r: (Y(v), round_poly([(-w, Z(a)), (w, Z(a)), (w, Z(b)), (-w, Z(b))], r, 4))
    lips = box(Z(1070), Z(1176), -5.2, 5.2, Y(300), Y(200)); front = box(Z(1168), Z(1200), -6.4, 6.4, Y(243), Y(200))
    P.part("mag", vertical([ring(1006, MW, 1066, 1185, 2.6), ring(300, MW, 1066, 1185, 2.6), ring(262, 8.6, 1066, 1184, 2.4), ring(240, 7.4, 1066, 1183, 2.2), ring(228, 6.4, 1067, 1174, 1.6)]), lips, front)
    P.part("mag", vertical([ring(1012, MW - .2, 1066, 1185, 2.4), ring(1010.6, MW + .7, 1063, 1187.4, 2.8), ring(1005, MW + .7, 1063, 1187.4, 2.8), ring(1003.6, MW + .1, 1065, 1186, 2.6)])); P.part("mag", body(pts([(1057, 487, .4), (1153, 487, .4), (1153, 524, 2.4), (1146, 529, 2), (1063, 529, 2), (1057, 524, 2)]), -MW - .9, MW + .9, .5)); z, y = R((1106, 496))
    for s in (-1, 1): P.part("mag", turn_x(sorted([(s * (MW + .4), 3.6), (s * (MW + 1.6), 3.6), (s * (MW + 2.0), 2.9)]), 20, z, y)); P.part("mag", body(pts([(1176, 330, .6), (1180, 330, .6), (1180, 1000, .6), (1176, 1000, .6)]), *side(s, MW - .5, MW + .35), .3))
    P.part("inner_", box(Z(1072), Z(1174), -5, 5, Y(292), Y(290))) if False else None
    for i, (x, v) in enumerate(((.0, 243.0), (1.6, 279.0))):
        T = lambda q: turn_z([(Z(1072) + u, w) for u, w in q], 20 if i == 0 else 12, 0, 0) + " | rot(0,-2.5,0)" + at(x, Y(v), 0)
        P.part("case", T([(0, 5.6), (.35, 6.05), (1.25, 6.05), (1.5, 5.1), (2.4, 5.1), (3.1, 6.0), (22.8, 5.95)])); P.part("bullet", T([(22.6, 5.7), (24.6, 5.6), (27.6, 4.7), (30.2, 3.1), (31.8, 1.5), (32.3, .4)]))


def moving(P, turned=0.0):
    # bolt at the rear: its face behind the port; flat below, where it passes over the magazine
    z1 = Z(1180) - TRAVEL; z0 = z1 - 126
    P.part("bolt", turn_z([(z0, 18.6), (z0 + 1, 19.5), (z1 - 1.2, 19.5), (z1, 18.4)], 48, 0, TC), box(z0 - 2, z1 + 2, -30, 30, AX - 60, Y(222)), turn_z([(z1 - 1.6, 6.6), (z1 + 2, 6.8)], 26, 0, AX), box(z1 - 24, z1 + 2, 12.0, 24, AX - 2.6, AX + 2.6), *[turn_z([(z1 - 7, 3.4), (z1 + 2, 3.4)], 16, x, TC + 3.5) for x in (-10.4, 10.4)])
    P.part("bolt", turn_z([(z1 - 3, 1.2), (z1 - .5, 1.1), (z1 - .1, .7)], 10, 0, AX)); P.part("bolt", box(z1 - 22, z1 - .1, 11.4, 14.4, AX - 2.0, AX + 2.0))
    crank(P)


def crank(P, n=30):
    """The arm at the front, as it lies always but for the moment of cocking."""
    (za, ya), (zb, yb) = CRANK, (KNOB[2], KNOB[1]); d = math.hypot(zb - za, yb - ya); a = math.atan2(yb - ya, zb - za); ra, rb, rm = 8.6, 7.0, 5.7; X0, X1 = 22.3, 25.6
    prof = [(ra * math.cos(t), ra * math.sin(t)) for t in np.linspace(math.radians(52), math.radians(308), 17)] + [(12.4, -rm - .4), (18, -rm), (d - 11, -rm), (d - 6.5, -rm - .5)] + [(d + rb * math.cos(t), rb * math.sin(t)) for t in np.linspace(math.radians(-112), math.radians(112), 15)] + [(d - 6.5, rm + .5), (d - 11, rm), (18, rm), (12.4, rm + .4)]
    q = [(za + u * math.cos(a) - v * math.sin(a), ya + u * math.sin(a) + v * math.cos(a)) for u, v in prof]
    P.part("crank", body(q, X0, X1, .8, 2, .3)); P.part("crank", turn_x([(11, 6.6), (X0 + 1, 6.6)], n - 4, za, ya))
    P.part("crank", turn_x([(X1 - .5, 5.5), (X1 + 1.0, 5.5), (X1 + 1.6, 4.9)], n, za, ya)); P.part("crank", turn_x([(X1 - .5, 5.4), (X1 + 1.2, 5.4), (X1 + 1.6, 4.5), (X1 + 2.2, 4.5), (39.0, 4.7), (40.2, 4.3), (40.8, 3.2)], n - 4, zb, yb)); P.part("crank", turn_x([(X0 - 1.0, 3.2), (X0 + 1, 3.6)], 18, zb, yb))


def script():
    P = Script()
    receiver(P); housing(P); well(P); fittings(P); cover(P, 187.0); sights(P); magazine(P); moving(P); P.part("stock", tube(stock_path(), 3.8, 11))
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- carried model, four levels

def script_world(k):
    P = Script(); n = (20, 12, 7, 5)[k]; q_ = lambda L_: [R(u) for u in L_]
    P.part("tube", turn_z([(Z(275), 17.5), (Z(283), 20.8), (Z(294), TR), (Z(1194), TR)] if k == 0 else [(Z(275), 19), (Z(290), TR), (Z(1194), TR)] if k == 1 else [(Z(275), TR), (Z(1194), TR)], n, 0, TC))
    P.part("collar", turn_z([(Z(1186), 23), (Z(1197), 26.4), (Z(1250), 26.4), (Z(1256), 25), (Z(1263), 27), (Z(1276), 25)] if k == 0 else [(Z(1190), 26.2), (Z(1276), 26.2)], n, 0, AX))
    P.part("nut", turn_z([(Z(1274), 24.6), (Z(1283), 25), (Z(1284), 28.4), (Z(1319), 28.4), (Z(1323), 25), (Z(1342), 16.2), (Z(1357), 9.8)] if k == 0 else [(Z(1276), 28.2), (Z(1319), 28.2), (Z(1342), 16.2), (Z(1357), 9.8)] if k == 1 else [(Z(1276), 27.8), (Z(1319), 27.8), (Z(1355), 10)], n, 0, AX))
    P.part("barrel", turn_z([(Z(1350), 9.4), (MUZ, 9.2)], (16, 9, 6, 4)[k], 0, AX), *([turn_z([(MUZ - 8, 5.7), (MUZ + 1, 6.2)], 10, 0, AX)] if k == 0 else []))
    P.part("frame", body(q_([(290, 240), (290, 314), (326, 362), (344, 380), (608, 377), (650, 399), (668, 412), (1000, 336), (1060, 336), (1060, 240)] if k < 2 else [(290, 240), (290, 316), (344, 380), (608, 377), (668, 412), (1060, 336), (1060, 240)]), -FW, FW, 1.6 if k == 0 else 0))
    P.part("plate", body(q_([(660, 284), (1046, 284), (1046, 350), (1010, 342), (985, 352), (908, 411), (886, 416), (662, 416)] if k < 2 else [(660, 284), (1046, 284), (1046, 348), (990, 348), (890, 416), (662, 416)]), -FW - .9, FW + .9, 0))
    P.part("grip", vertical([(gsec(h, c, (18, 10, 6, 4)[k])) for h, c in (((0, 2.6), (1.6, .4), (6, 0), (40, 0), (64, 0), (76, 0), (86, 0), (GH, 0)), ((0, 1.0), (30, 0), (68, 0), (84, 0), (GH, 0)), ((0, .4), (70, 0), (GH, 0)), ((0, 0), (GH, 0)))[k]]) + GPLACE)
    if k < 3: P.part("guard", O.strap(GUARD[::(1, 2, 4)[k]], 1.7 + .3 * k, 5.4, 1) if k == 0 else across([(x, q_(GUARD[::2] + [(c, v - 7) for c, v in GUARD[::2][::-1]])) for x in (-5.4, 5.4)])); P.part("trigger", body(q_([(497, 372), (551, 372), (550, 456), (543, 461), (494, 454)]), -4.6, 4.6, .8 if k == 0 else 0))
    P.part("well", body(q_([(1052, 246), (1052, 480), (1192, 480), (1192, 345), (1202, 306), (1234, 278), (1234, 246)] if k < 2 else [(1052, 246), (1052, 480), (1192, 480), (1192, 330), (1230, 260)]), -WW, WW, 1.8 if k == 0 else 0))
    for s in (-1, 1):
        if k < 3:
            m = (10, 6, 4)[k]; P.part("plate", turn_z([(Z(657), 5.4), (Z(972), 5.4)], m, s * RODX, Y(273))); P.part("bracket", turn_z([(Z(280), 5.4), (Z(498), 5.4)], m, s * RODX, Y(270)))
        if k < 2: P.part("bracket", body(q_([(287, 214), (484, 214), (485, 272), (287, 272)]), *side(s, 17.6, 21.0), 0)); P.part("bracket", body(q_([(286, 276), (492, 276), (492, 296), (440, 330), (354, 330), (287, 296)]), *side(s, FW - 1, FW + 2.0), 0))
        if k == 0: P.part("pin", turn_x(sorted([(s * 13, 5.0), (s * (18.2 if s > 0 else 21.6), 4.6)]), 10, *R((389, 293))))
    # stock
    s_ = stock_path(); keep = {0: s_[:2] + s_[2:-2:2] + s_[-2:], 1: s_[:2] + s_[4:-4:5] + s_[-2:], 2: s_[:1] + s_[6:-6:9] + s_[-1:]}
    if k < 3: P.part("stock", tube(keep[k], 3.8, (8, 5, 4)[k]))
    else: P.part("stock", box(Z(100 - OUT), Z(300), -RODX - 3, RODX + 3, Y(278), Y(260))); P.part("stock", box(Z(60 - OUT), Z(96 - OUT), -12, 12, Y(585), Y(262)))
    # cover, closed; hinge, crank, loops, oiler, catch
    m = (12, 7, 4, 3)[k]; P.part("cover", along([(z, sector(TR - 1, TR + 2.6, -14, 105, m)) for z in (Z(917), Z(1190))]))
    if k == 0: P.part("cover", along([(z, sector(TR + 1, TR + 3.5, -20, -7, 2)) for z in (Z(917), Z(1190))])); P.part("hinge", along([(z, sector(TR - 1, TR + 1.2, 108, 176, 8)) for z in (Z(920), Z(1187))]))
    if k < 3: P.part("hinge", turn_z([(Z(917), 2.9), (Z(1182), 2.9)], (10, 6, 4)[k], *HINGE)); (za, ya), (zb, yb) = CRANK, (KNOB[2], KNOB[1])
    if k < 2:
        a = math.atan2(yb - ya, zb - za); d = math.hypot(zb - za, yb - ya); w = [(-6, 6), (-8.4, 0), (-6, -6), (6, -7), (16, -5.7), (d - 8, -5.7), (d + 3, -6), (d + 7, 0), (d + 3, 6), (d - 8, 5.7), (16, 5.7), (6, 7)] if k == 0 else [(-8, 0), (0, -8), (d, -6.4), (d + 7, 0), (d, 6.4), (0, 8)]
        P.part("crank", body([(za + u * math.cos(a) - v * math.sin(a), ya + u * math.sin(a) + v * math.cos(a)) for u, v in w], 22.3, 26.2, 0)); P.part("crank", turn_x([(25.8, 5.0), (40.4, 4.4)], (12, 6)[k], zb, yb)); P.part("crank", turn_x([(11, 6.6), (27.0, 5.4)], (12, 6)[k], za, ya))
    elif k == 2: P.part("crank", body([(za, ya - 7), (zb + 4, yb - 6), (zb, yb + 6), (za - 6, ya + 4)], 21, 30, 0))
    if k == 0:
        for a, b, v in ((983, 1185, 198), (335, 530, 191.5)): y = Y(v); P.part("loop", tube([(-20.5, y, Z(a + 6)), (-22.8, y, Z(a + 34)), (-28.4, y, Z(a + 60)), (-28.4, y, Z(b - 60)), (-22.8, y, Z(b - 34)), (-20.5, y, Z(b - 6))], 2.1, 5))
        P.part("oiler", turn_z([(Z(732), 4.6), (Z(902), 4.6)], 10, -FW - 5.2, Y(308))); P.part("oiler", body(q_([(772, 316), (850, 316), (838, 358), (784, 358)]), -FW - 1.9, -FW + 1, 0)); P.part("catch", body(q_([(1044, 280), (1110, 280), (1110, 357), (1044, 357)]), -WW - 3.4, -WW + 1, .8)); P.part("catch", body(q_([(1055, 290), (1083, 290), (1083, 346), (1055, 346)]), WW - 1, WW + 2.4, 0))
    # sights, magazine
    if k < 3: P.part("rsight", body(q_([(318, 130), (318, 60), (328, 49), (338, 51), (345, 80), (365, 97), (400, 112), (400, 130)] if k == 0 else [(318, 130), (320, 52), (338, 52), (350, 90), (400, 130)]), -5.5, 5.5, 0), *([box(Z(324), Z(420), -4.2, 4.2, Y(118), Y(20)), turn_z([(Z(310), 2.5), (Z(330), 2.5)], 10, 0, _r[1])] if k == 0 else [])); P.part("fsight", body(q_([(1190, 124), (1206, 86), (1232, 86), (1240, 124)]), -1.5, 1.5, 0))
    P.part("w_mag", body(q_([(1066, 470), (1185, 470), (1185, 1008), (1066, 1008)]), -MW, MW, 1.6 if k == 0 else 0))
    if k < 2: P.part("w_mag", body(q_([(1062.6, 1004), (1187.6, 1004), (1187.6, 1011), (1062.6, 1011)]), -MW - .7, MW + .7, 0)); P.part("w_mag", body(q_([(1057, 487), (1153, 487), (1153, 528), (1057, 528)]), -MW - .9, MW + .9, 0))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Dull grey-brown phosphate over sheet steel, darker and browner where it was handled; magazine smooth and blue-black; the wire of the stock rubbed to the bare brownish metal."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    PX, PY = XT + (z - ZT) / S, 195 - (y - AX) / S
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / (TAG + ".glb"))); carried = "w_mag" in names
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    case, bul, dark, mag, felt = is_("case"), is_("bullet"), is_("inner"), is_("mag", "w_mag"), is_("felt")
    metal = ~(case | bul | dark | felt)
    d = np.full(len(p), 1.0); d[metal] = SF.edges(str(_HERE), mk(lambda q: q not in ("inner", "case", "bullet", "felt")), p[metal], deg=24, reach=0.0014)
    for q, v in ((mag, .62), (is_("bolt"), .66), (is_("crank"), .62), (case | bul, .8), (is_("rsight"), .6), (is_("trigger"), .55), (is_("cover") & ~np.full(len(p), carried), .6)): AO = np.where(q, np.maximum(AO, v), AO)
    r_ = np.hypot(x, y - TC); inside = is_("tube") & (r_ < TR - .6) & (PX > 838); AO = np.where(inside, np.maximum(AO, .42), AO)
    base = np.array((58.0, 54.5, 47.5)); c = np.zeros(p.shape) + base
    for q, k in dict(collar=1.0, nut=.86, barrel=.80, frame=.98, grip=.98, plate=1.0, well=.98, bracket=.92, hinge=.86, cover=.95, guard=1.0, loop=.9, oiler=.92, catch=.88, rsight=.90, fsight=.95).items(): c[is_(q)] = base * k
    for q, v in {"bolt": (112, 112, 107), "crank": (68, 64, 55), "trigger": (62, 57, 47), "stock": (66, 63, 54), "pin": (72, 71, 66), "mag": (34, 36, 41), "w_mag": (34, 36, 41)}.items(): c[is_(q)] = v
    wire = is_("barrel", "stock", "guard"); d = np.where(wire & (np.abs(n[:, 2]) < .3), np.maximum(d, .0011), d); d = np.where(is_("nut") & (PX > 1322), np.maximum(d, .0011), d)
    near = is_("rsight", "hinge") | (is_("tube") & (n[:, 1] > .2))
    for k, sheen, nicks, wear in ((near, .85, .15, .3), (metal & ~near & ~mag, .9, .25, .42), (mag, 1.15, .4, .5)):
        if k.any(): blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=sheen, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .60 if sheen < 1 else .42, AO)
    # phosphate: fine grain, cloudy, brown where it is thin; the hands polish it round grip, housing and magazine well
    ph = metal & ~mag & ~is_("bolt", "stock") & (AO > .3); q = p[ph]
    c[ph] *= (.93 + .14 * noise(q, 1500, 34))[:, None]
    f = noise(q, 45, 31) * .5 + noise(q * 1.07 + .013, 130, 32) * .32 + noise(q * .93 + .031, 420, 33) * .18
    c[ph] = mix(c[ph], np.array([82.0, 68.0, 52.0]) * (.40 + .60 * AO[ph])[:, None], ss(.52, .78, f) * .20); c[ph] *= (1 - ss(.48, .30, f) * .07)[:, None]
    g = lambda a, b, e, h: np.exp(-((PX - a) / b) ** 2 - ((PY - e) / h) ** 2)
    k = ph & (n[:, 1] < .5); h = np.clip(g(380, 90, 470, 150) + g(800, 170, 380, 60) * .8 + g(1120, 80, 400, 90), 0, 1) * ss(.38, .66, noise(p, 70, 37)); c[k] = mix(c[k], np.array([96.0, 90.0, 76.0]) * (.4 + .6 * AO[k])[:, None], .32 * h[k]); show.rubbed(k, .6 * h[k], AO)
    k = is_("stock"); w = ss(.36, .66, noise(p[k] * (1, 1, .22), 110, 35)); c[k] = mix(c[k], np.array([128.0, 112.0, 82.0]) * (.4 + .6 * AO[k])[:, None], w * .50); show.rubbed(k, .6 * w, AO)
    k = is_("crank") & (x > 26); c[k] = mix(c[k], np.array([128.0, 122, 108]) * np.ones((int(k.sum()), 1)), .45 * ss(.35, .7, noise(p[k], 200, 38))); show.rubbed(k, .6 * ss(.35, .7, noise(p[k], 200, 38)), AO)
    k = is_("bolt"); c[k] *= (.84 + .24 * noise(p[k] * (1, 1, .1), 900, 36))[:, None]
    # knurling of the nut, its marks cut across
    a = np.arctan2(y - AX, x) * 28.5; k = is_("nut") & (PX > 1300.6) & (PX < 1318) & (np.hypot(x, y - AX) > 28.0)
    if k.any(): u, v = (a + z) / 1.5, (a - z) / 1.5; cut = ((np.abs(u % 1 - .5) > .30) | (np.abs(v % 1 - .5) > .30))[k]; c[k] *= np.where(cut, .62, 1.22)[:, None]; show.deeper(k, .18 * cut)
    # grip: rows of small raised diamonds inside a plain border
    t = is_("grip") & (np.abs(x) > GW + .1); gz, gy = z - G0[0], y - G0[1]; u, v = gz * _c - gy * _s, gz * _s + gy * _c; u = u - v * .135
    if t.any():
        A_, B_ = (u / 3.1 + v / 4.6), (u / 3.1 - v / 4.6); fa, fb = A_ % 1, B_ % 1; h = np.minimum(np.minimum(fa, 1 - fa), np.minimum(fb, 1 - fb)) * 2; up = ((fa + 1 - fb) / 2 - .5)
        c[t] *= np.clip(.52 + 1.05 * h + .55 * up * (h < .8), .4, 1.5)[t][:, None]; show.deeper(t, .35 * (1 - np.clip(1.3 * h, 0, 1))[t])
    # bore, holes, sights
    show.hole(c, is_("barrel") & (np.hypot(x, y - AX) < 6.75) & (PX > 1700), (12, 12, 13)); show.hole(c, is_("barrel") & (np.hypot(x, y - AX) < 7.0) & (PX < 1200), (22, 22, 22))
    k = is_("fsight") & (y > AX + 28) & (n[:, 2] < -.2); c[k] = np.minimum(c[k], 20); show.dull(k, .3)
    if not carried: k = is_("rsight") & (n[:, 2] < -.5) & (PY < 112); c[k] = np.minimum(c[k], 38); show.dull(k, .4); k = is_("rsight") & (np.hypot(x, y - _r[1]) < 3.0) & (PX < 326); c[k] = np.minimum(c[k], 22); show.dull(k, .3)

    def mark(s, U_, V, ratio, where, k_=.6, col=(24, 24, 22), light=False):
        i = where & (U_ > 0) & (U_ < 1) & (V > 0) & (V < 1)
        if i.any(): t_ = SF.stamp(s, U_[i], V[i], ratio) * k_ * np.clip(.55 + .7 * noise(p[i], 300, 60), 0, 1); c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)), t_); show.deeper(i, .12 * t_)
    lt = is_("well") & (n[:, 0] < -.8) & (x < -WW + .6)
    for s, a0, a1, v0, v1 in (("SUB-MACH. GUN", 1157, 1062, 262, 270.5), ("CAL. .45 M3", 1155, 1080, 275, 283.5), ("Guide", 1156, 1116, 372, 386), ("U.S. NO.", 1146, 1092, 434, 442), ("0174338", 1150, 1088, 447, 456)): mark(s, (a0 - PX) / (a0 - a1), (PY - v0) / (v1 - v0), (a0 - a1) / (v1 - v0), lt)
    u, v = PX - 1118, PY - 411; k = lt & ((np.abs(np.hypot(u, v) - 11.5) < .9) | ((np.hypot(u, v + 0) < 6.4) & (np.hypot(u, v) > 4.6)) | ((np.abs(u) < 1.0) & (v < -5) & (v > -11))); c[k] = c[k] * .55 + 10; show.deeper(k, .1)
    fl = is_("plate") & (n[:, 1] < -.8); mark("C153498", (PX - 700) / 90, (x + 4.0) / 8.0, 90 * S / 8, fl, .5)
    if case.any(): c[case] = np.array([168.0, 134.0, 72.0]) * ((.82 + .26 * noise(p[case], 130, 3)) * (.45 + .55 * AO[case]))[:, None] + (SF._studio_spec(n[case], np.full(int(case.sum()), .3)) * 52 * AO[case])[:, None]; show.brass(case, np.array([[168.0, 134.0, 72.0]]), p, AO, noise)
    if bul.any(): c[bul] = np.array([160.0, 112.0, 78.0]) * ((.82 + .26 * noise(p[bul], 130, 3)) * (.45 + .55 * AO[bul]))[:, None] + (SF._studio_spec(n[bul], np.full(int(bul.sum()), .3)) * 48 * AO[bul])[:, None]; show.brass(bul, np.array([[160.0, 112.0, 78.0]]), p, AO, noise)
    if felt.any(): c[felt] = np.array([30.0, 30, 31]) * (.75 + .5 * noise(p[felt], 1400, 5))[:, None]; show.tell(felt, .02, .85)
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)
