"""mas36.py : MAS-36 (item 263, Sabre Squadron), made new from photos 2026-12-28 at real size, 1,020 mm.
A(X, Y) = a pixel of the right side view in nobg.png (Commons `MAS Modèle 36 noBG.png`, museum rifle from both sides, .927 mm; its bolt handle stands up). Rear sight, handle, action and muzzle: gm_2, gm_3 (gunmart.net), ath_*.jpg (athlonoutdoors.com).
Millimetres, x right, y up, z to the muzzle. The game's rifle is turned half round (muzzle to -z): FRAMES turns ours. Bore at y = 68, trigger at z = 96, as in the game.
Parts: `gunlock` = the whole bolt, `ammo` = the five rounds, `pas` = their clip, `bullet` = the empty case that is thrown out.
Sights: aperture and post 26.5 above the bore; the aperture is wider than the real one, or nothing could be seen through it."""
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

TAG = "mas"
ROOT = "w_mas"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.6, "fsight": 1.8, "receiver": 1.35, "bolt": 1.3, "handle": 1.4, "trigger": .8, "guard": .7, "nose": .7, "band": .7, "barrel": .55, "bayonet": .6, "wood_stock": .5, "wood_hguard": .7,
         "bplate": .25, "swivel": .5, "case_stack": .7, "bullet_stack": .7, "case": .8, "clip": .8, "screw": .9, "follower": .7}
GAIN = (1.1, 1.8)
CREASE = {"wood_stock": 32, "wood_hguard": 32}

AX = 68.0
SIGHT = AX + 26.5
U = .9273
B0 = -233.0
A = lambda q: (B0 + (q[0] - 48) * U, AX + (86.5 - q[1]) * U)
Z = lambda X: A((X, 0))[0]
Y = lambda y, x=0: A((x, y))[1]
O.setup(A, Z, Y)

MUZ = Z(1148)
FACE = Z(533)                                                            # bolt face, closed
TRAVEL = 82.0
AHEAD = 120.0                                                            # mm the rifle lies further forward when aimed than the game's
UP, OPEN = -31.0, 87.0                                                   # degrees: the handle closed (below the level), and how far it is raised
RK = 48.0                                                                # the knob's distance from the bore
KNOB = (RK * math.cos(math.radians(UP)), AX + RK * math.sin(math.radians(UP)), Z(396))
SEAM = Y(85)
ZB0, ZB1, ZR0, ZR1 = Z(372), Z(446), Z(527), Z(558)                      # bridge, port, ring

ST_T = curve([A(q) for q in ((44, 151), (52, 148.6), (100, 141), (150, 134), (200, 127), (245, 120), (256, 118), (261, 117.8), (266, 121), (274, 125.6), (282, 127.5), (290, 127.6), (298, 124.6), (320, 113.8), (340, 105.6), (352, 101.2), (362, 99.6), (400, 99.6), (440, 99.6))])
ST_B = curve([A(q) for q in ((60, 278), (72, 274.4), (80, 272.6), (100, 264.4), (150, 242), (200, 219), (240, 200), (252, 194.6), (262, 191.6), (280, 190.8), (298, 190.6), (304, 188.6), (309, 182.6), (318, 171), (330, 162.4), (345, 157), (370, 152.6), (400, 149), (434, 146))])
ST_W = curve([(-240, 20.0), (-225, 21.0), (-150, 21.2), (-60, 20.0), (-20, 19.2), (20, 19.0), (60, 19.4), (90, 19.6), (124, 18.8)])
F_B = curve([A(q) for q in ((556, 136.8), (600, 133.4), (640, 130), (700, 126), (760, 123.6), (785, 123.2), (850, 121.6), (1004, 117.8))])
F_W = curve([(Z(556), 20.0), (Z(640), 19.8), (Z(785), 18.8), (Z(1004), 17.4)])
HG_T = curve([A(q) for q in ((560, 65.6), (640, 65.8), (780, 67.6), (860, 68.8), (1004, 70.2))])
REAR = [(84, 130), (52, 148), (48.6, 151), (47.8, 158), (52, 200), (55, 235), (58.4, 251), (64.4, 264.6), (72, 273.6), (86, 292)]


def _flip(p, n):
    """The game's rifle points to -z."""
    p, n = np.array(p, float), np.array(n, float)
    return p * (-1, 1, -1), n * (-1, 1, -1)


def _same(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_flip, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "cock": ["trigger"], "ammo": ["case_stack", "bullet_stack"], "bullet": ["case"], "pas": ["clip"]}),
          "world": (_same, {ROOT: None})}


# --------------------------------------------------------------------------- wood

def sec(z, n=44, k=0.0):
    """Section of the stock: egg-shaped at the butt, flat on top with straight sides along the action, round below."""
    t = min(max((z - Z(335)) / 24, 0), 1)
    return oval(ST_T(z) + k, ST_B(z) - k, ST_W(z) + k, n, 2.35 + t * 3.4, .10 * (1 - t), 2.45 + .2 * t)


def over(yt, ys, w, n=24, e=2.2):
    """Handguard: flat below, arched on top."""
    return [(w * math.copysign(abs(math.cos(math.pi * j / n)) ** (2 / e), math.cos(math.pi * j / n)), ys + (yt - ys) * abs(math.sin(math.pi * j / n)) ** (2 / e)) for j in range(n + 1)]


def channel(q, n=17, top=130.0):
    """Cutter for a round thing let in from above: [(z, radius)], half round below the bore, open above."""
    return along([(z, [(-w, top)] + [(-w * math.cos(t), AX - w * math.sin(t)) for t in np.linspace(0, math.pi, n)] + [(w, top)]) for z, w in q])


def disc(P, name, s, X, y, w, r=5.0):
    """Head of a screw with its slot, at the side s."""
    z, y_ = A((X, y)); P.part(name, turn_x([(s * (w - 1.5), r), (s * (w + .5), r), (s * (w + 1.0), r - .7)][::s], 20, z, y_), box(z - .5, z + .5, *side(s, w + .4, w + 3), y_ - r - 1, y_ + r + 1))


def stock(P):
    S = [B0 - .6, -231, -228, -224, -218, -205, -180, -140, -90, -60, Z(245), Z(254), Z(260.4), Z(263), Z(267), Z(272), Z(278), Z(286), Z(293), Z(299), Z(303), Z(307), Z(311), Z(318), Z(326), Z(336), Z(346), Z(354), Z(362), Z(380), Z(400), Z(418), Z(434)]
    ro = across([(-60, q := [A(u) for u in REAR] + [(B0 - 40, AX - 230), (B0 - 40, AX + 10)]), (60, q)]); sh = [A((X + 2.4, y)) for X, y in REAR]
    front_ = across([(-60, q := [A(u) for u in ((412, 80), (418, 100.4), (425, 105.4), (429.4, 113), (431.4, 124), (431.6, 170), (470, 170), (470, 80))]), (60, q)])
    rec = across([(-60, q := round_poly([A(u) for u in ((101, 168), (139, 165), (142, 205), (103, 209))], 2, 3)), (-12.0, q)])                                       # hollow for the sling at the left, a steel bar across it
    P.part("wood_stock", along([(z, sec(z)) for z in S]), across([(-60, q := sh + [(B0 - 40, AX - 230), (B0 - 40, AX + 10)]), (60, q)]), front_, rec, box(Z(364), Z(440), -12, 12, AX - 48, AX + 20))
    P.part("bplate", along([(z, sec(z, 44, .3)) for z in S if z < -170]), ro, across([(-60, q := sh + [(B0 + 160, AX - 230), (B0 + 160, AX + 10)]), (60, q)]))
    w = ST_W(Z(121)); P.part("swivel", tube([(-w + 2, Y(160), Z(121.4)), (-w - .6, Y(166), Z(121.8)), (-w - .8, Y(187), Z(123)), (-w - .6, Y(208), Z(124.4)), (-w + 2, Y(214), Z(124.8))], 2.3, 12))
    disc(P, "swivel", -1, 121, 158, w, 5.4); disc(P, "swivel", -1, 125, 216, w - .3, 5.4)
    # fore-end in two pieces, finger groove at both sides, handguard above
    f = lambda z, k=0.0: (z, oval(SEAM + 1.0 - k, F_B(z) + k, F_W(z) - k, 44, 7, 0, 2.5)); z0, zb, zc, z1 = Z(558.6), Z(783), Z(800), Z(1001)
    gr = [across(sorted([(s * 17.6, q := round_poly([A(u) for u in ((584, 97), (742, 94), (736, 104), (716, 109), (590, 112), (580, 105))], [6, 3, 5, 6, 6, 4], 3)), (s * 40, q)])) for s in (-1, 1)]
    P.part("wood_stock", along([f(z0, .6), f(z0 + .8), f(Z(640)), f(Z(700)), f(zb - .8), f(zb, .6)]), *gr); P.part("wood_stock", along([f(zc, .6), f(zc + .8), f(Z(900)), f(z1)]))
    h = lambda z, k=0.0: (z, over(HG_T(z) - k, SEAM, F_W(z) - .3 - k, 30)); bore = turn_z([(260, 11.4), (700, 9.4)], 28, 0, AX)
    P.part("wood_hguard", along([h(Z(570), .6), h(Z(570.8)), h(Z(660)), h(zb - .8), h(zb, .6)]), bore); P.part("wood_hguard", along([h(zc, .6), h(zc + .8), h(Z(900)), h(z1)]), bore)
    P.part("band", along([(z, over(HG_T(z) - .7 - k, SEAM - 6, F_W(z) - .7 - k, 30)) for z, k in ((ZR1 + .4, .5), (ZR1 + 1, 0), (Z(568.6), 0), (Z(569.4), .6))]), turn_z([(200, 12), (300, 12)], 28, 0, AX))      # sheet collar behind the handguard
    b = lambda z, k=0.0: (z, oval(HG_T(z) - 2.2 - k, F_B(z) + 1.0 + k, F_W(z) - .5 - k, 48, 2.7, 0, 2.6)); P.part("band", along([b(zb + .2, .5), b(zb + .8), b(zc - .8), b(zc - .2, .5)]))
    # ring for the sling at the left
    w = F_W(Z(780)); P.part("swivel", turn_x([(-w - 5.5, 3.2), (-w + 2, 3.8)], 16, Z(790), Y(88))); P.part("swivel", turn_x([(-w - 4.6, 1.9), (-w - 1.0, 1.9)], 14, Z(783), Y(88.4)))
    zc_, yc = Z(766), Y(90); P.part("swivel", tube([(-w - 2.8, yc + 14.6 * math.sin(t), zc_ + 14.6 * math.cos(t)) for t in np.linspace(.02, 2 * math.pi - .02, 33)], 1.6, 10))
    P.part("inner", turn_z([(Z(560), 11.2), (Z(1008), 9.2)], 18, 0, AX))
    for X0, X1 in ((557.2, 562), (780, 803), (998, 1004)): P.part("inner", along([(Z(X), oval(SEAM + 8, F_B(Z(X)) + 3, 15.0, 24, 2.6, 0, 2.5)) for X in (X0, X1)]))      # nothing shines through the joints


# --------------------------------------------------------------------------- action

def receiver(P):
    hole = turn_z([(Z(360), 10.5), (FACE + 6, 10.5)], 36, 0, AX); well = body([(ZB1 + .6, AX - 54), (ZR0 + 2, AX - 47.6), (ZR0 + 2, AX + 1), (ZB1 + .6, AX + 1)], -12.6, 12.6, 0)
    # magazine box in one piece with the frame before the stock; a sunk panel at both sides
    q = [A(u) for u in ((372, 90), (372, 100.2), (417.6, 100.6), (424.6, 105.6), (429, 113), (431, 124), (431, 142.4), (441, 143.6), (450, 147.4), (457, 148.2), (512, 143.6), (538, 140.6), (546, 135), (558, 134.2), (558, 90))]
    pn = [across(sorted([(s * 15.6, u := round_poly([A(v) for v in ((443.6, 102.4), (551.6, 102.4), (551.6, 133), (538, 137.6), (456, 144.6), (443.6, 141))], [4, 4, 2, 2, 3, 3], 4)), (s * 40, u)])) for s in (-1, 1)]
    P.part("receiver", body(q, -17.3, 17.3, 1.0), *pn, well, box(Z(360), ZB1 + 1, -30, 30, AX - 9, 200), hole)
    # upper part: bridge, walls, ring
    ar = lambda z, yt, k=0.0: (z, arch(17.0 - k, yt - k, AX - 10.2, 25))
    port = across([(-9.4, q := [A(u) for u in ((446, 40), (446, 80), (448.6, 86.4), (453, 89.6), (458, 90), (523, 90), (527, 88.6), (530, 84), (531, 79), (531, 40))]), (60, q)]); lw = across([(-60, q := round_poly([A(u) for u in ((446, 40), (446, 88), (460, 88), (463, 77.6), (533, 77.6), (533, 40))], [0, 6, 6, 3, 1, 0], 4)), (-9.3, q)])
    P.part("receiver", along([ar(ZB0, AX + 15.0, .8), ar(ZB0 + .9, AX + 15.6), ar(ZB1, AX + 15.6), ar(ZR0, AX + 15.2), ar(ZR1 - .8, AX + 15.2), ar(ZR1, AX + 15.2, .7)]), hole, port, lw, well)
    P.part("receiver", body(round_poly([A(u) for u in ((373, 91), (557, 91), (557, 97.4), (373, 97.4))], [0, 0, 1, 1], 2), -18.0, 18.0, 1.1), box(0, 400, -16.6, 16.6, 0, 200))                                              # ledge along both sides
    P.part("inner", turn_z([(FACE + 5.4, 10.6), (FACE + 6.2, 10.6)], 24, 0, AX), turn_z([(FACE, 6.6), (FACE + 9, 6.6)], 20, 0, AX)); P.part("inner", turn_z([(FACE + 6, 6.8), (FACE + 24, 6.8)], 16, 0, AX))
    P.part("follower", body(round_poly([(ZR + 4, AX - 32), (ZR + 70, AX - 32), (ZR + 70, AX - 30.4), (ZR + 4, AX - 30.4)], .5, 2), -9, 9, .4)); P.part("inner", body([(ZB1 + .8, AX - 54.4), (ZR0 + 1.8, AX - 48), (ZR0 + 1.8, AX - 46.8), (ZB1 + .8, AX - 53.2)], -12.4, 12.4, 0))
    # catch of the floor plate at both sides
    for s in (-1, 1): P.part("screw", turn_x([(s * 12, 5.0), (s * 18.0, 5.0), (s * 18.6, 4.3)][::s], 22, *A((536.6, 134.6))))


GUARD = [(369, 148), (375, 154), (380.4, 161), (382, 169), (387, 175.4), (396, 178), (408, 178), (419, 176.6), (427, 171), (430.4, 162), (430.6, 143)]
TRIG = [(398, 143), (411, 143), (407, 151), (405, 158), (405.2, 166), (408.6, 174), (406, 176), (402, 169.6), (400.6, 160), (400.8, 152)]


def guard(P):
    p = np.array(O.smooth(GUARD, 3)); g = np.gradient(p, axis=0); n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    P.part("guard", body([tuple(u) for u in np.vstack([p + n * 1.15, (p - n * 1.15)[::-1]])], -5.8, 5.8, .8, 2)); P.part("trigger", body(soft(TRIG, .4, 2, 3), -3.6, 3.6, .8, 2))
    z0, z1 = Z(362), Z(434); P.part("guard", along([(z, [(-5.8, ST_B(z) - .5), (5.8, ST_B(z) - .5), (5.8, ST_B(z) + 3), (-5.8, ST_B(z) + 3)]) for z in (z0, Z(385), Z(410), z1)]), box(Z(396), Z(413), -4.2, 4.2, 0, 40))


def turned(e, a):
    """The solid e, made about the axis x = y = 0, turned a degrees up to the right about the bore and put on it."""
    return e + " | rot(%.3f,0,0) | move(0,0,%.3f)" % (-a, AX)


def bolt(P):
    P.part("bolt", turn_z([(Z(366), 9.7), (FACE - .8, 9.7), (FACE, 9.0)], 40, 0, AX), turn_z([(FACE - 2.2, 6.4), (FACE + 2, 6.4)], 24, 0, AX), turn_z([(FACE - 6, 1.0), (FACE + 2, 1.0)], 10, 0, AX))
    P.part("bolt", turn_z([(Z(345.6), 10.4), (Z(346.4), 11.8), (Z(351), 11.9), (Z(351.6), 10.9), (Z(355.6), 10.9), (Z(356.2), 11.9), (Z(369.6), 11.9), (Z(371.4), 11.0)], 44, 0, AX), turn_z([(Z(340), 5.0), (Z(347.4), 4.4)], 24, 0, AX)); P.part("bolt", turn_z([(Z(346.2), 2.2), (Z(349), 2.2)], 16, 0, AX))
    P.part("bolt", along([(z, [(r * math.cos(t), AX + r * math.sin(t)) for t in np.linspace(-.18, .42, 8)] + [(9.0 * math.cos(t), AX + 9.0 * math.sin(t)) for t in np.linspace(.42, -.18, 8)]) for z, r in ((Z(455), 10.2), (Z(458), 10.4), (FACE - 4, 10.4), (FACE - .4, 10.0))]))      # extractor
    import cast
    q = cast.smooth([(8, Z(364)), (15, Z(364)), (22, Z(364.6)), (27.6, Z(368.4)), (31.6, Z(376)), (36.6, Z(385)), (42, Z(391))], 4)
    P.part("handle", turned(tube([(x, 0, z) for x, z in q], 4.3, 18), UP))
    d = math.degrees(math.atan2(Z(396) - Z(386), RK - 37)); egg = [(8.9 * math.sin(t), max(8.9 * math.cos(t), .7)) for t in np.radians(np.linspace(-66, 62, 14))]
    P.part("handle", turned(across([(u, circ(0, 0, r, 28)) for u, r in egg]) + " | rot(0,0,%.3f) | move(%.3f,%.3f,0)" % (-(90 - d) if 0 else d, KNOB[2], -RK), UP), turned(across([(3.4, circ(0, 0, 2.6, 18)), (12, circ(0, 0, 4.2, 18))]) + " | rot(0,0,%.3f) | move(%.3f,%.3f,0)" % (d, KNOB[2], -RK), UP))


TOP, ZR = AX - 15.8, 138.0                                               # the uppermost round in the magazine, the rounds' rear end
PITCH, STAG = 7.3, 4.9                                                   # they stand in zigzag


def cartridge(P, x, y, z0, a, b, n=20):
    """7.5 x 54 French: case and bullet as parts a and b (None: the case is empty)."""
    P.part(a, turn_z([(z0, 5.6), (z0 + .3, 6.1), (z0 + 1.2, 6.1), (z0 + 1.5, 5.2), (z0 + 2.8, 5.2), (z0 + 3.8, 6.1), (z0 + 41.0, 5.65), (z0 + 45.6, 4.3), (z0 + 54, 4.25)], n, x, y), turn_z([(z0 - 1, 2.7), (z0 + .25, 2.7)], 12, x, y), *([turn_z([(z0 + 24, 3.8), (z0 + 56, 3.8)], 14, x, y)] if b is None else []))
    if b: P.part(b, turn_z([(z0 + 51, 3.85), (z0 + 57, 3.85), (z0 + 63, 3.5), (z0 + 69, 2.5), (z0 + 73, 1.4), (z0 + 75.4, .7), (z0 + 76, .3)], n - 4, x, y))


def rounds(P):
    for i in range(5): cartridge(P, STAG * (1 if i % 2 == 0 else -1), TOP - PITCH * i, ZR, "case_stack", "bullet_stack", 20 if i == 0 else 16)
    cartridge(P, 0, TOP, ZR, "case", None, 24)
    c = TOP - PITCH * 2; h = 23.4; w = STAG + 6.7                         # the clip: a strip of sheet round the rims
    P.part("clip", vertical([(c - h, q := round_poly([(-w, ZR + 3.6), (-w, ZR - 1.5), (w, ZR - 1.5), (w, ZR + 3.6), (w - 1.4, ZR + 3.6), (w - 1.4, ZR + 2.2), (w - .8, ZR + 2.2), (w - .8, ZR - .7), (-w + .8, ZR - .7), (-w + .8, ZR + 2.2), (-w + 1.4, ZR + 2.2), (-w + 1.4, ZR + 3.6)], [.4, .8, .8, .4, 0, 0, 0, 0, 0, 0, 0, 0], 2)), (c + h, q)]))


# --------------------------------------------------------------------------- front, sights

HOODY = AX + 25.6
ZF_ = Z(1006)


def front(P):
    P.part("barrel", turn_z([(ZR1 - 1, 11), (Z(1000), 7.4), (Z(1028), 6.7), (MUZ - 1.2, 6.3), (MUZ, 5.4)], 36, 0, AX), turn_z([(MUZ - 40, 3.75), (MUZ - 1.0, 3.75), (MUZ + 1, 4.6)], 24, 0, AX))
    n = lambda X, yt, yb, w, k=0.0: (Z(X), oval(yt - k, yb + k, w - k, 44, 2.5, .12, 2.6))
    P.part("nose", along([n(1001.4, Y(71), Y(118.6), 17.6, .6), n(1002.4, Y(70.6), Y(119), 17.7), n(1016, Y(71), Y(119), 17.3), n(1021, Y(74.6), Y(119), 16.8), n(1027, Y(76.4), Y(118.8), 16.2), n(1029.6, Y(77.4), Y(117.6), 15.0, .5)]), turn_z([(Z(1022), 7.0), (Z(1040), 7.0)], 28, 0, AX))
    P.part("nose", body(round_poly([A(u) for u in ((1002, 92), (1028, 92), (1028, 100), (1002, 100))], 1.4, 3), -18.3, 18.3, .5), box(0, 900, -15, 15, 0, 200)); P.part("screw", turn_x([(-18.9, 1.9), (-18.4, 2.5), (18.4, 2.5), (18.9, 1.9)], 16, *A((1016, 96))))
    # hook for piling arms, tube of the bayonet that is carried the wrong way round
    P.part("nose", tube([(6.0, Y(95), Z(1024)), (7.0, Y(95), Z(1040)), (7.0, Y(94.4), Z(1070)), (5.6, Y(93.8), Z(1079)), (3.4, Y(93.4), Z(1081.6))], 1.7, 10)); P.part("nose", turn_z([(Z(1080) - 2.6, .8), (Z(1080) - 1.8, 2.0), (Z(1080), 2.7), (Z(1080) + 1.8, 2.0), (Z(1080) + 2.6, .8)], 14, 3.2, Y(93.4)))
    yb = Y(106.6); kn = lambda r, d: [((r - (d if j % 2 else 0)) * math.cos(math.pi * j / 26), yb + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / 26)) for j in range(52)]
    P.part("bayonet", turn_z([(Z(1022), 6.9), (Z(1052), 6.9), (Z(1052.6), 6.4)], 30, 0, yb)); P.part("bayonet", along([(Z(1053), kn(6.6, 0)), (Z(1054), kn(7.4, .35)), (Z(1066), kn(7.4, .35)), (Z(1067), kn(6.6, 0))]))
    P.part("bayonet", turn_z([(Z(1066), 6.0), (Z(1109), 6.0), (Z(1110), 5.3)], 30, 0, yb), turn_z([(Z(1106), 4.0), (Z(1112), 4.0)], 20, 0, yb)); P.part("bayonet", turn_y([(yb - 8.0, 1.2), (yb - 7.4, 1.8), (yb - 4, 1.8)], 12, 0, Z(1093)))
    # hood of the front sight, post in it
    a, b = Z(995.4), Z(1016.6)
    P.part("fsight", turn_z([(a, 8.9), (a + .5, 9.5), (b - .5, 9.5), (b, 8.9)], 40, 0, HOODY), turn_z([(a - 2, 7.7), (b + 2, 7.7)], 36, 0, HOODY)); P.part("fsight", body(round_poly([A(u) for u in ((996.4, 73), (1016, 73), (1016, 66.8), (996.4, 66.8))], [0, 0, .4, .4], 2), -5.2, 5.2, .5), turn_z([(a - 2, 8.6), (b + 2, 8.6)], 30, 0, HOODY))
    P.part("fsight", body(round_poly([(ZF_ - 5, HOODY - 9), (ZF_ + 5, HOODY - 9), (ZF_ + 4, SIGHT - .3), (ZF_ + 3, SIGHT), (ZF_ - 3.6, SIGHT), (ZF_ - 4.2, SIGHT - .5)], [0, 0, .3, .2, .2, .2], 2), -1.0, 1.0, .15))


PEEP_W = 2.5                                                                             # the carried model of the package has the aperture before it was widened
PEEP = 3.0


def rear_sight(P):
    """On the bridge: two notched rails, between them the leaf with the aperture, over them the slide with its two ears."""
    P.part("rsight", body(round_poly([A(u) for u in ((377, 73), (445.6, 73), (445.6, 69.6), (442, 67.6), (377, 67.6))], [0, 0, .8, 1.4, .8], 3), -11.4, 11.4, .5))
    for s in (-1, 1):
        P.part("rsight", body(round_poly([A(u) for u in ((377.6, 70), (444, 70), (444, 64.4), (440, 63.4), (377.6, 62.0))], [0, 0, 1.0, 1.0, .5], 3), *side(s, 6.4, 10.6), .3), *[box(Z(X), Z(X) + 1.5, *side(s, 9.2, 12), Y(68.4), 200) for X in np.arange(403, 440, 4.0)])
        P.part("rsight", body(round_poly([A(u) for u in ((381.6, 64), (399, 64), (399, 60.4), (395.6, 59), (394, 55.0), (390.6, 53.4), (386.6, 54.4), (384.6, 58), (381.6, 60.4))], [0, 0, .4, 1, 1.4, 1.6, 1.6, 1, .4], 3), *side(s, 7.6, 10.4), .5))
        P.part("rsight", turn_x([(s * 11.0, 3.6), (s * 11.6, 4.1), (s * 15.2, 4.1), (s * 15.8, 3.5)][::s], 24, *A((391, 63.6))))
    P.part("rsight", body(round_poly([A(u) for u in ((380.6, 66), (400, 66), (400, 61.8), (380.6, 61.8))], .6, 2), -12.0, 12.0, .5), box(0, 400, -7.0, 7.0, 0, 200))
    P.part("rsight", body(round_poly([A(u) for u in ((388, 66.4), (441, 67.4), (441, 64.6), (392, 63.0), (388, 63.0))], [0, 0, .8, 0, 0], 2), -5.0, 5.0, .4)); P.part("screw", turn_x([(-9.4, 1.6), (9.4, 1.6)], 12, *A((438, 66))))
    zp = Z(386.4); ring = lambda k: SH.inset(ccw([(-4.7, Y(65))] + [(4.7, Y(65))] + [(4.7 * math.cos(a), SIGHT + 4.7 * math.sin(a)) for a in np.linspace(0, math.pi, 17)]), k)
    P.part("rsight", along([(zp, ring(.5)), (zp + .5, ring(0)), (zp + 4.6, ring(0)), (zp + 5.1, ring(.5))]), turn_z([(zp - 1, PEEP + .9), (zp + 1.0, PEEP), (zp + 7, PEEP)], 32, 0, SIGHT))


def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (18, 10, 6, 4)[k]; m = (14, 9, 6, 4)[k]
    S = ([B0 - .6, -226, -205, -130, Z(230), Z(256), Z(263), Z(274), Z(288), Z(300), Z(308), Z(320), Z(338), Z(356), Z(400), Z(431.4)], [B0 - .6, -205, Z(256), Z(270), Z(288), Z(303), Z(318), Z(350), Z(431.4)], [B0 - .6, Z(256), Z(284), Z(305), Z(350), Z(431.4)], [B0 - .6, Z(256), Z(296), Z(350), Z(431.4)])[k]
    c = [across([(-60, q := [A(u) for u in (REAR if k == 0 else [REAR[0], REAR[3], REAR[5], REAR[8], REAR[9]])] + [(B0 - 40, AX - 230), (B0 - 40, AX + 10)]), (60, q)])] if k < 2 else []
    P.part("wood_stock", along([(z, oval(ST_T(z), ST_B(z), ST_W(z), n, 2.35 + min(max((z - Z(335)) / 24, 0), 1) * 2.4, 0, 2.45)) for z in S]), *c, *([across([(-60, q := [A(u) for u in ((416, 80), (418, 100.6), (429, 113), (431, 124), (431, 170), (470, 170), (470, 80))]), (60, q)])] if k == 0 else []))
    f = lambda X: (Z(X), oval(SEAM + 1, F_B(Z(X)), F_W(Z(X)), n, 5, 0, 2.5)); h = lambda X: (Z(X), over(HG_T(Z(X)), SEAM - 1, F_W(Z(X)) - .3, (12, 6, 4, 2)[k]))
    P.part("wood_stock", along([f(558), f(650), f(783), f(1002)] if k < 2 else [f(558), f(783), f(1002)])); P.part("wood_hguard", along([h(570), h(1002)]))
    b = lambda X, d: (Z(X), oval(HG_T(Z(X)) + d, F_B(Z(X)) - d, F_W(Z(X)) + d, m, 2.6)); P.part("band", along([b(783, .5), b(800, .5)])); P.part("band", along([(Z(X), over(HG_T(Z(X)) + .2, SEAM - 6, F_W(Z(X)) + .1, (12, 6, 4, 2)[k])) for X in (558, 570)]))
    o = lambda X, yt, yb, w: (Z(X), oval(yt, yb, w, m, 2.5)); P.part("nose", along([o(1001, Y(70.4), Y(119), 17.8), o(1016, Y(71), Y(119), 17.3), o(1022, Y(75), Y(119), 16.7), o(1029.6, Y(77), Y(118.4), 15.8)] if k < 2 else [o(1001, Y(71), Y(119), 17.6), o(1029, Y(76), Y(119), 16)]))
    P.part("barrel", turn_z([(Z(1024), 6.6), (MUZ, 6.2)], m, 0, AX), *([turn_z([(MUZ - 12, 3.8), (MUZ + 1, 3.8)], 10, 0, AX)] if k == 0 else [])); P.part("bayonet", turn_z([(Z(1024), 6.8), (Z(1053), 6.8), (Z(1053.4), 7.4), (Z(1067), 7.4), (Z(1067.4), 6.0), (Z(1110), 6.0)] if k == 0 else [(Z(1024), 6.6), (Z(1110), 6.2)], (12, 8, 5, 4)[k], 0, Y(106.6)))
    if k == 0: P.part("nose", tube([(7, Y(95), Z(1024)), (7, Y(94.4), Z(1070)), (3.4, Y(93.4), Z(1082))], 1.7, 5))
    # receiver
    P.part("receiver", body([A(u) for u in ((372, 92), (372, 100.6), (417, 100.8), (429, 113), (431, 124), (431, 142.4), (455, 148), (512, 143.6), (540, 140), (558, 134.2), (558, 92))], -17.4, 17.4, .8 if k == 0 else 0), *([across(sorted([(s * 15.8, u := [A(v) for v in ((444, 102.4), (551, 102.4), (551, 133), (538, 137.6), (456, 144.6), (444, 141))]), (s * 40, u)])) for s in (-1, 1)] if k == 0 else []))
    ar = lambda X, yt: (Z(X), arch(17, yt, AX - 8, (14, 8, 5, 3)[k])); P.part("receiver", along([ar(372, AX + 15.6), ar(446, AX + 15.6)])); P.part("receiver", along([ar(527, AX + 15.2), ar(559, AX + 15.2)]))
    if k < 2: P.part("receiver", box(ZB1 - 1, ZR0 + 1, -17, -10.6, AX - 8, AX + 8)); P.part("receiver", box(ZB1 - 1, ZR0 + 1, 10.6, 17, AX - 8, AX - 3.2)); P.part("bolt", turn_z([(Z(440), 9.7), (Z(530), 9.7)], (16, 8)[k], 0, AX)); P.part("inner", box(ZB1 - 1, ZR0 + 1, -11, 11, AX - 8, AX - 7))
    else: P.part("receiver", box(ZB1 - 1, ZR0 + 1, -17, 17, AX - 8, AX + 7))
    P.part("bolt", turn_z([(Z(346), 11.9), (Z(373), 11.9)], (18, 10, 6, 4)[k], 0, AX))
    if k < 3:
        P.part("handle", turned(tube([(8, 0, Z(364)), (22, 0, Z(364.6)), (27.6, 0, Z(369)), (42, 0, Z(391))] if k < 2 else [(8, 0, Z(364)), (24, 0, Z(366)), (42, 0, Z(391))], 4.3, (8, 5, 4)[k]), UP))
        P.part("handle", across([(8.9 * math.sin(t), circ(0, 0, max(8.9 * math.cos(t), 2), (14, 8, 5)[k])) for t in np.radians(np.linspace(-70, 70, (8, 5, 3)[k]))]) + " | rot(%.3f,0,0) | move(%.3f,%.3f,%.3f)" % (-UP, KNOB[2], -KNOB[0], KNOB[1]))
        g = np.array([A(u) for u in (GUARD if k == 0 else GUARD[::2] if k == 1 else GUARD[::3] + GUARD[-1:])]); t = np.gradient(g, axis=0); u_ = np.stack([-t[:, 1], t[:, 0]], -1) / np.linalg.norm(t, axis=1)[:, None] * 1.4
        P.part("guard", body([tuple(q) for q in np.vstack([g + u_, (g - u_)[::-1]])], -5.8, 5.8, 0))
    if k < 2: P.part("trigger", body([A(u) for u in ((399, 146), (410, 146), (405, 158), (408, 175), (402, 169), (400.6, 154))], -3.6, 3.6, 0))
    # sights
    if k < 3:
        P.part("fsight", turn_z([(Z(995.4), 9.5), (Z(1016.6), 9.5)], (18, 10, 6)[k], 0, HOODY), *([turn_z([(Z(990), 7.7), (Z(1020), 7.7)], (18, 10)[k], 0, HOODY)] if k < 2 else [])); P.part("fsight", box(Z(997), Z(1016), -5, 5, Y(74), HOODY - 8))
        P.part("rsight", body([A(u) for u in ((377, 74), (445, 74), (445, 64.6), (377, 62.4))], -10.8, 10.8, .5 if k == 0 else 0))
        for s in (-1, 1): P.part("rsight", body([A(u) for u in ((381, 66), (400, 66), (400, 61), (394, 54), (386, 54))], *side(s, 7.4, 11.6), 0))
    else: P.part("fsight", box(Z(996), Z(1016), -8, 8, Y(76), HOODY + 8)); P.part("rsight", body([A(u) for u in ((377, 74), (445, 74), (445, 65), (395, 56), (377, 56))], -10, 10, 0))
    if k < 2: P.part("fsight", box(ZF_ - 4, ZF_ + 4, -1.05, 1.05, HOODY - 9, SIGHT)); P.part("rsight", box(Z(386.4), Z(391), -5, 5, Y(66), SIGHT + 5), *([turn_z([(Z(380), PEEP_W), (Z(395), PEEP_W)], 8, 0, SIGHT)] if k == 0 else []))
    if k == 0:
        w = F_W(Z(780)); P.part("swivel", tube([(-w - 2.8, Y(90) + 14.6 * math.sin(t), Z(766) + 14.6 * math.cos(t)) for t in np.linspace(.1, 2 * math.pi - .1, 13)], 1.6, 5)); w = ST_W(Z(121)); P.part("swivel", tube([(-w + 2, Y(158), Z(121)), (-w - 1, Y(166), Z(121.8)), (-w - 1, Y(208), Z(124.4)), (-w + 2, Y(216), Z(125))], 2.4, 6))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Receiver and fittings phosphated dark grey under black lacquer that rubs off at the edges, bolt end and handle worn to the metal; walnut under oil."""
    import surf as SF
    import surface_maps
    import woods as WD
    import sculta as SC_
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T
    X_, Y_, Z_ = x * 1e3, y * 1e3, z * 1e3
    wood, dark, case, bul = is_("wood_stock", "wood_hguard"), is_("inner"), is_("case", "case_stack"), is_("bullet_stack")
    fpv = "case_stack" in names
    A_ = AO.copy()
    for q, v in ((case | bul | is_("clip"), .82), (is_("bolt", "handle"), .72), (is_("trigger", "nose", "swivel", "bayonet"), .6)): A_[q] = np.maximum(A_[q], v)
    c = np.zeros(p.shape)
    base = np.array((48., 49., 49.))
    c[:] = base
    for q, k in dict(receiver=1.0, barrel=1.02, nose=1.08, band=.86, rsight=.86, fsight=.86, guard=1.0, screw=1.12, bplate=1.0, bayonet=1.1, swivel=1.06, follower=1.3).items(): c[is_(q)] = base * k
    for q, v in ((("bolt",), (82, 81, 78)), (("handle",), (70, 69, 66)), (("trigger",), (60, 59, 57)), (("clip",), (92, 86, 70))): c[is_(*q)] = v
    k = is_("bolt") & (Z_ < Z(372)); c[k] = (68, 66, 61)                                     # its end, browned by hands
    c *= 1.06
    G_ = SC_.load(str(_HERE / "work" / (TAG + ".glb")))
    part = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in G_ if f(q)]
    d = SF.edges(str(_HERE), part(lambda q: not q.startswith("wood") and q != "inner"), p, deg=26, reach=.0014)
    d[wood] = SF.edges(str(_HERE), part(lambda q: q.startswith("wood")), p[wood], deg=30, reach=.0014)
    k = wood & (Z_ > 40) & (Z_ < Z(574)) & (Y_ > AX - 60)
    d[k] = np.maximum(d[k], .0010)                                                          # no pale line round the inlet for the action
    k = is_("barrel", "bayonet") & (np.abs(n[:, 2]) < .25)
    d[k] = np.maximum(d[k], .0010)                                                           # the flat faces of a round part have no edges to wear
    steel = ~(wood | dark | case | bul)
    c0 = c.copy()
    c = SF.metal(c, p, n, A_, d, noise, steel, .92, wear=.8, halo=.8, keep=show.kept); show.steel(steel, c0, .50, A_)
    for q, sheen, nicks, wear in ((is_("rsight", "fsight"), .75, .22, .5), (is_("bolt") & (Z_ < Z(372)), .9, .3, .5)):      # close to the eye: calm
        if q.any(): c = np.where(q[:, None], SF.metal(c0, p, n, A_, d, noise, q, sheen, nicks=nicks, wear=wear, halo=wear, keep=show.kept), c); show.steel(q, c0, .48, A_)
    r = np.hypot(X_, Y_ - AX)
    k = steel & is_("receiver", "nose", "guard", "bayonet")                         # phosphate is never quite even
    c[k] *= (.90 + .20 * noise(p[k], 42, 71))[:, None]
    k = is_("fsight") & (np.abs(X_) < 1.4) & (np.abs(Y_ - HOODY) < 7.4) & (np.abs(Z_ - ZF_) < 7)
    c[k] = np.array([15., 15, 17]); show.dull(k, .4)                                                           # the blade nearly black
    show.hole(c, is_("barrel") & (r < 4.4) & (Z_ > MUZ - 45), (11, 11, 12))
    if wood.any():
        P_, Q, a, e = p[wood], n[wood], A_[wood], d[wood]
        zz, yy = Z_[wood], Y_[wood]
        B_ = P_ + np.stack([noise(P_, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        hg = is_("wood_hguard")[wood]
        W = np.where(hg[:, None], SF.walnut(B_, Q, a, e, noise, (0, .0, 1), (.030, .02), 39, .7), SF.walnut(B_, Q, a, e, noise, (0, .06, 1), (.022, .04), 71, .8))
        W = W * (1.12, .90, .72)
        W[hg] *= (.93, .90, .88)
        W = WD.pale_grain(W, P_, noise, 83, .35)
        g = lambda a_, b_, s: np.exp(-((zz - (a_ + b_) / 2) / ((b_ - a_) / 2)) ** 2) * s
        W = WD.worn(W, "mas36", not fpv, GAIN[not fpv], P_, Q, a, e, noise, 67, steel=p[steel][::7], hands=np.maximum(g(-50, 60, 1.), g(270, 450, .6)), used=.85, keep=show.kept)
        if not fpv: s_ = (zz < B0 + 14) & (Q[:, 2] < -.5); W[s_] = base * (.4 + .6 * a[s_])[:, None]
        c[wood] = np.clip(W, 0, 235); show.wood(wood, A_)
        if not fpv: k = wood.copy(); k[wood] = s_; show.tell(k, .30 * A_[k] ** .8, .50)
    if case.any():
        c[case] = np.array([176., 138, 74]) * ((.88 + .12 * noise(p[case], 260, 3)) * (.45 + .55 * A_[case]))[:, None] + (SF._studio_spec(n[case], np.full(case.sum(), .4)) * 26)[:, None]; show.brass(case, np.broadcast_to([176., 138, 74], (case.sum(), 3)), p, A_, noise)
    if bul.any():
        c[bul] = np.array([152., 104, 66]) * ((.88 + .12 * noise(p[bul], 260, 3)) * (.45 + .55 * A_[bul]))[:, None] + (SF._studio_spec(n[bul], np.full(bul.sum(), .4)) * 24)[:, None]; show.brass(bul, np.broadcast_to([152., 104, 66], (bul.sum(), 3)), p, A_, noise)

    def mark(sel, text, u, v, asp, k_=.55, col=None):
        """Struck letters; col: filled with paint."""
        s = sel & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if s.any():
            t = SF.stamp(text, u[s], v[s], asp) * k_
            c[s] = c[s] * (1 - t[:, None]) + np.array((18., 18, 19) if col is None else col, float) * t[:, None]
            show.deeper(s, .2 * t)
    if fpv:
        # left side of the box: maker and model, below the number; the number again in the butt
        k = is_("receiver") & (n[:, 0] < -.8); mark(k, "MAS  MLE 1936", (Z(538) - Z_) / 62., (Y(108) - Y_) / 5.4, 10.5, .5); mark(k, "F H 4 1 3 8", (Z(520) - Z_) / 36., (Y(121) - Y_) / 6.0, 5.6, .6)
        b_ = is_("wood_stock") & (n[:, 0] < -.7); mark(b_, "4 1 3 8 8 1", (Y_ - Y(212)) / 44., (Z(94) - Z_) / 8.0, 5.4, .4)
        cx, cy = A((124, 189)); k = is_("wood_stock") & (n[:, 0] > .7); q = np.hypot(Z_ - cx, Y_ - cy); f_ = k & ((np.abs(q - 13) < .6) | (np.abs(q - 9.4) < .4)); c[f_] *= .72; show.deeper(f_, .2); mark(k, "M.A", (Z_ - cx + 7) / 14., (cy + 4 - Y_) / 8., 1.8, .3)      # round stamp of the works in the right side
        # scale at both sides of the leaf
        lf = is_("rsight") & (n[:, 1] > .8) & (np.abs(X_) < 5) & (Z_ > Z(398)) & (Z_ < Z(436))
        for i in range(12):
            z0 = Z(400) + i * 2.9; s_ = -1 if i % 2 else 1; m_ = lf & (np.abs(Z_ - z0) < .16) & (X_ * s_ > .4); c[m_] = c[m_] * .5 + np.array([140., 141, 142]) * .5; show.deeper(m_, .08); mark(lf & (X_ * s_ > .4), str(i + 1), (X_ - s_ * 2.7 + 1.5) / 3.0, (z0 + 2.3 - Z_) / 1.8, 1.6, .6, (146, 147, 148))
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)


def script():
    P = Script()
    stock(P); receiver(P); guard(P); bolt(P); rounds(P); front(P); rear_sight(P)
    return P.text()


def build(level):
    import sculta as SC_
    return [Part(n, v, f) for n, v, f in SC_.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]
