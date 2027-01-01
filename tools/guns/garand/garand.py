"""garand.py : M1 Garand (item 10), made new from photos 2026-12-28 at real size (1,107 mm; the game's is 32 mm shorter).
A4, A3, A2(X, Y) = pixels of three photos of one rifle, mjlmilitaria.com SN 269, Springfield Armory, WW2: mjl_sn269/5354 (butt, trigger), 5353 (action, handguard), 5352 (muzzle). Each has its own scale; joined by heel, housing, operating rod
and band they give the 1,107 mm of the books. Left side 5358, 5357. Receiver from above and rear sight: Smithsonian (nmah_48.jpg, nmah_47.jpg). Clip going in: loading.png.
The shop took the right side from a little below, the left from a little above (knob, wood and walls differ by 8 mm between them): heights of things at the sides are the mean of both.
Millimetres, x right, y up, z to the muzzle, the axes of the game's rifle: bore at y = 57, trigger at z = 73, butt at -271 as in the game; the muzzle is 32 mm further forward.
Parts: `gunlock` = operating rod, `closing` = bolt, `ammo` = the eight rounds, `magazine1` = their clip. Open, the bolt also sinks 11 mm (garand_clips.py): the receiver's heel is lower than the bolt is high.
Sights: aperture and blade both 26 above the bore; the aperture is wider than the real 1.8 mm, or nothing could be seen through it in the game."""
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
from cast import Script, across, along, ccw, circ, round_poly, smooth, tube, turn_x, turn_z, vertical
from outline import body, pts, soft
from solids import arch, box, capsule, curve, oval, side

TAG = "gar"
ROOT = "w_garand"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.6, "fsight": 2.0, "receiver": 1.35, "bolt": 1.1, "oprod": 1.2, "trigger": .8, "guard": .7, "housing": .6, "bands": .7, "gas": .7, "barrel": .55, "wood_stock": .5, "wood_hguard": .7,
         "bplate": .22, "swivel": .4, "case": .7, "bullet": .7, "clip": .8, "screw": .9, "follower": .7}
GAIN = (1.1, 1.8)
CREASE = {"wood_stock": 32, "wood_hguard": 32}

AX = 57.0
SIGHT = AX + 26.0
U = .3071
B0 = -271.0
A4 = lambda q: (B0 + (q[0] - 42) * U / 1.1105, AX + (261.6 - q[1]) * U / 1.1105)
A3 = lambda q: (B0 + (q[0] + 701) * U, AX + (378.7 + (q[0] - 918) * .005 - q[1]) * U)
A2 = lambda q: (B0 + (2551 + (q[0] - 755) / 1.037) * U, AX + (480.5 + (q[0] - 333) * .005 - q[1]) * U / 1.037)
Z4, Z3, Z2 = (lambda X: A4((X, 0))[0]), (lambda X: A3((X, 0))[0]), (lambda X: A2((X, 0))[0])
O.setup(A3, Z3, lambda y, x=420: A3((x, y))[1])

MUZ = Z2(1848)
FACE = Z3(918)                                                           # bolt face, closed
TRAVEL = 104.0
DROP = 12.0                                                              # so far the open bolt sinks
AHEAD = 80.0                                                             # mm the rifle lies further forward when aimed than the game's
WOOD, SEAML = -15.5, -7.3                                                # upper edge of the stock beside the receiver; seam of the handguard at the left
ZF = Z3(1037)                                                            # front end of the receiver
HOOK = (27.0, AX + 3.0, Z3(888))                                         # where a finger pulls the operating rod

ST_T = curve([A4(q) for q in ((60, 425), (80, 417), (210, 415), (410, 413), (610, 412), (760, 410), (815, 411), (860, 416), (905, 422), (940, 423), (965, 420), (988, 414), (1010, 404), (1035, 391), (1060, 375), (1085, 354), (1110, 331), (1130, 314.6))] + [(Z4(1148), AX - 12.6)] + [(z, AX - 11.4) for z in (46, 100, 262)] + [(265.4, AX + SEAML), (400, AX + SEAML), (Z3(1816), AX - 7.6)])
ST_B = curve([A4(q) for q in ((90, 868), (100, 882), (112, 884), (135, 881), (160, 876), (210, 864), (260, 849), (310, 833), (410, 798), (510, 764), (610, 725), (660, 703), (710, 682), (760, 671), (810, 667), (860, 670), (910, 676), (938, 678.6), (956, 674), (975, 656), (1000, 620), (1030, 590), (1060, 565), (1110, 537), (1150, 521))]
             + [A3(q) for q in ((330, 605), (420, 602), (600, 602), (760, 612), (884, 625), (900, 622), (950, 613), (1000, 604), (1060, 594), (1160, 583), (1260, 573), (1360, 565), (1460, 555), (1560, 546), (1660, 537), (1760, 529), (1816, 525))])
ST_W = curve([(-271, 18.0), (-262, 21.2), (-240, 22.2), (-100, 22.0), (-40, 21.0), (0, 20.2), (30, 21.2), (55, 23.4), (110, 24.2), (260, 24.0), (330, 23.0), (420, 22.0), (505, 21.0)])
REAR = [(140, 380), (70, 420), (55, 423), (47, 430), (43, 445), (42, 480), (45, 540), (51, 620), (59, 700), (69, 780), (80, 836), (90, 866), (100, 882), (116, 890), (140, 960)]
HG_T = curve([A3(q) for q in ((1037, 330), (1100, 330), (1300, 332.4), (1500, 335), (1700, 338), (1822, 340.4))])
HF_T = curve([A2(q) for q in ((733, 432), (800, 432), (1000, 434.6), (1200, 437.6), (1357, 441))])
HF_B = curve([A2(q) for q in ((733, 590), (800, 590), (1000, 586.6), (1200, 583), (1357, 578))])


def _same(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_same, {"fpv_weapon": None, "gunlock": ["oprod"], "closing": ["bolt"], "cock": ["trigger"], "ammo": ["case", "bullet"], "magazine1": ["clip"]}),
          "world": (_same, {ROOT: None})}


# --------------------------------------------------------------------------- wood

def sec(z, n=44, k=0.0):
    """Section of the stock: egg-shaped at the butt, flat on top with straight sides along the action, round below."""
    t = min(max((z - 25) / 40, 0), 1)
    return oval(ST_T(z) + k, ST_B(z) - k, ST_W(z) + k, n, 2.35 + t * 4.4, .10 * (1 - t), 2.45 + .2 * t)


def over(yt, ys, w, n=24, e=2.2):
    """Handguard: flat below, arched on top."""
    return [(w * math.copysign(abs(math.cos(math.pi * j / n)) ** (2 / e), math.cos(math.pi * j / n)), ys + (yt - ys) * abs(math.sin(math.pi * j / n)) ** (2 / e)) for j in range(n + 1)]


def channel(q, n=17, top=130.0):
    """Cutter for a round thing let in from above: [(z, radius)], half round below the bore, open above."""
    return along([(z, [(-w, top)] + [(-w * math.cos(t), AX - w * math.sin(t)) for t in np.linspace(0, math.pi, n)] + [(w, top)]) for z, w in q])


def inlay(zs, up, low=True, n=11):
    """Steel let into the stock, following its surface: zs [(z, half width)], up mm proud."""
    R = []
    for z, w_ in zs:
        q = sorted((x, y) for x, y in sec(z, 200) if (y < (ST_T(z) + ST_B(z)) / 2) == low)
        x = np.linspace(-w_, w_, n); y = np.interp(x, *zip(*q)) + (-up if low else up)
        h = float(y.max() + 9 if low else y.min() - 9)
        R.append((z, [(float(u), float(v)) for u, v in zip(x, y)] + [(w_, h), (-w_, h)]))
    return along(R)


def loop(P, name, zc, yt, a, h, r=1.7, lean=0.0):
    """Sling loop hanging from (zc, yt): a wide loop of wire, a = half its width across the rifle, h its height; lean: its end this far back."""
    c = min(4.0, h / 2 - 1.0); g = lambda u, v: [(u * (a - c) + u * c * math.cos(t), yt - h / 2 + v * (h / 2 - c) + v * c * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)]
    q = [(0, yt)] + g(1, 1)[::-1] + g(1, -1) + g(-1, -1)[::-1] + g(-1, 1) + [(0, yt)]
    P.part(name, tube([(x, y, zc - lean * (yt - y) / h) for x, y in q], r, 10))


ZM0, ZM1 = Z3(620), Z3(881)                                              # window at either side where the magazine housing shows
OP1 = Z3(1444)                                                           # front end of the flat part of the operating rod


def stock(P):
    S = [B0 + .4, -269.6, -268, -265, -261, -256, -250, -243, -235, -220, -190, -150, -110, -80, -64, -52, -42, -32, -24, -18, -13, -8, -2, 5, 12, 20, 28, 34, 40, 46, 54, 64, 80, 110, 160, 205, ZM1 + .4, 225, 245, 262, 265.6, 285, 320, 370, 420, 470, Z3(1816)]
    c = across([(-60, [A4(q) for q in REAR] + [(B0 - 40, AX - 200), (B0 - 40, AX - 20)]), (60, [A4(q) for q in REAR] + [(B0 - 40, AX - 200), (B0 - 40, AX - 20)])])
    cuts = [c, across([(-17.2, q := round_poly([(43.4, 130), (39.6, AX - 11), (47, AX - 34), (266, AX - 34), (266, 130)], [0, 0, 6, 0, 0], 3)), (17.2, q)]), box(119, ZM1 + 2.6, -15.6, 15.6, AX - 100, AX - 30), box(44, 122, -13.2, 13.2, AX - 60, AX - 30), channel([(264, 14.4), (600, 12.6)]), box(264, 600, -8, 8, AX - 25, AX - 4),
            across([(12.0, q := round_poly([(38, 130), (38, AX + WOOD + 3), (43, AX + WOOD), (259.6, AX + WOOD), (259.6, AX + SEAML), (OP1 + 1, AX + SEAML), (OP1 + 26, AX + SEAML), (OP1 + 26, 130)], [0, 2, 3, 0, 0, 0, 0, 0], 3)), (60, q)]),
            across([(-60, q := round_poly([(38, 130), (38, AX + WOOD + 3), (43, AX + WOOD), (236.4, AX + WOOD), (236.4, AX + SEAML), (OP1 + 26, AX + SEAML), (OP1 + 26, 130)], [0, 2, 3, 0, 4, 0, 0], 4)), (-12.0, q)])]
    for s in (-1, 1): cuts.append(across(sorted([(s * 14, q := [(ZM0 - 3.2, AX - 100), (ZM0 - 3.2, AX - 63), (ZM0 + 2.4, AX - 55.4), (ZM1 + .2, AX - 55.4), (ZM1 + .2, AX - 100)]), (s * 60, q)])))
    P.part("wood_stock", along([(z, sec(z)) for z in S]), *cuts)
    # butt plate, 8 mm thick at its edges, with the trap's outline
    i = [(x + 26, y) for x, y in REAR]; g = across([(-60, q := [A4(u) for u in i] + [(B0 + 120, AX - 200), (B0 + 120, AX - 20)]), (60, q)])
    P.part("bplate", along([(z, sec(z, 44, .5)) for z in S if z < -230]), c, g)
    for y in (470, 800): x = float(np.interp(y, [q[1] for q in REAR[1:-1]], [q[0] for q in REAR[1:-1]])); z, y_ = A4((x, y)); P.part("screw", along([(z - .5, circ(0, y_, 3.4, 18)), (z + .8, circ(0, y_, 4.6, 18)), (z + 6, circ(0, y_, 4.6, 18))]), box(z - 4, z + .2, -7, 7, y_ - .6, y_ + .6))
    zc = Z4(346); P.part("swivel", inlay([(zc - 22, 3.0), (zc - 19, 6.0), (zc + 19, 6.0), (zc + 22, 3.0)], 1.0)); yc = ST_B(zc)
    P.part("swivel", turn_x([(-5.6, 2.8), (5.6, 2.8)], 16, zc, yc - 2.6)); loop(P, "swivel", zc, yc - 3.0, 16.5, 20.0, 1.9, -9.0)
    # rear handguard, cut out at the right for the operating rod, with its sheet band
    h = lambda z, k=0.0: (z, over(HG_T(z) - k, AX + SEAML, ST_W(z) - .6 - k, 28)); e = turn_z([(255, 13.6), (510, 12.2)], 34, 0, AX)
    slot = across([(11.0, q := [(ZF - 3, AX - 20), (ZF - 3, AX + 3.6), (OP1 + .6, AX + 3.6), (Z3(1514), AX + SEAML + 1), (Z3(1514), AX - 20)]), (60, q)])
    P.part("wood_hguard", along([h(ZF + .6, .9), h(ZF + 1.4), h(Z3(1160)), h(400), h(450), h(Z3(1821))]), e, slot, along([(Z3(1166), q := [(-40, 130), (-40, AX - 5), (40, AX - 5), (40, 130)]), (Z3(1194), q)]))
    P.part("bands", along([h(Z3(1165.6), 1.1), h(Z3(1194.4), 1.1)]), e, slot)
    P.part("inner", turn_z([(ZF, 13.0), (500, 11.6)], 22, 0, AX)); P.part("inner", box(266, OP1 + 40, -11.6, 11.6, AX - 12.4, AX + 3))
    # front handguard, all round, open below in the middle
    fr = lambda z, k=0.0: (z, oval(HF_T(z) - k, HF_B(z) + k, 18.8 - (z - 500) * .008 - k, 44, 2.5, 0, 2.5))
    P.part("wood_hguard", along([fr(Z2(755)), fr(560), fr(620), fr(Z2(1336))]), turn_z([(480, 9.6), (720, 9.2)], 28, 0, AX), box(480, 720, -7.4, 7.4, AX - 60, AX - 8))
    P.part("inner", box(Z2(750), Z2(1340), -7.5, 7.5, AX - 15, AX - 9)); P.part("barrel", turn_z([(Z2(748), 5.4), (Z2(1342), 5.4)], 20, 0, AX - 19))
    # ferrules at its ends, the lower band on the stock with the sling loop
    fe = lambda X0, X1, k: along([(Z2(X0), fr(Z2(X0), k + .7)[1]), (Z2(X0) + .6, fr(Z2(X0), k)[1]), (Z2(X1) - .6, fr(Z2(X1), k)[1]), (Z2(X1), fr(Z2(X1), k + .7)[1])]); bore = turn_z([(480, 8.6), (720, 8.2)], 28, 0, AX)
    P.part("bands", fe(733, 755.6, 1.4), bore); P.part("bands", fe(1335.4, 1358, .9), bore)
    z0, z1 = Z3(1813), Z3(1842); w = ST_W(505); yt, yb = AX - 7.0, ST_B(505)
    P.part("bands", along([(z, oval(yt - k, yb + k + .8, w - .6 - k, 48, 5, 0, 2.6)) for z, k in ((z0, .8), (z0 + .7, 0), (z1 - .7, 0), (z1, .8))]), channel([(480, 12.2), (520, 12.2)]))
    P.part("swivel", body(round_poly([(z0 + 1, yb + 4), (z0 + 1.6, yb - 4.4), (z1 - 1, yb - 4.4), (z1 - .6, yb + 4)], [0, 3, 3, 0], 3), -5.4, 5.4, .8)); P.part("screw", turn_x([(-7.0, 2.0), (-6.6, 2.6), (6.6, 2.6), (7.0, 2.0)], 18, (z0 + z1) / 2, yb - 1.4)); loop(P, "swivel", (z0 + z1) / 2, yb - 2.4, 16.5, 19.0, 1.9, 12.0)


# --------------------------------------------------------------------------- action

EAR = [(462, 362), (462, 310), (468, 296), (479, 287), (492, 284), (505, 287), (520, 299), (532, 315), (545, 334), (556, 356), (556, 362)]


def receiver(P):
    tunnel = channel([(40, 10.8), (ZF + 2, 10.8)], 21, AX + .01); hole = turn_z([(108, 11.4), (FACE + 9, 11.4)], 36, 0, AX); well = box(121, ZM1 - 1, -12.4, 12.4, AX - 60, AX + 14.6)
    # heel: low and round behind the sight, rising to it
    he = lambda X, y, w=16.6, k=0.0: (Z3(X), [(-w + k, AX - 26), (w - k, AX - 26), (w - k, A3((X, y))[1] - 8.6)] + [((w - k) * math.cos(t), A3((X, y))[1] - 8.6 + (8.6 - k) * math.sin(t) ** .8) for t in np.linspace(.12, math.pi - .12, 17)] + [(-w + k, A3((X, y))[1] - 8.6)])
    P.part("receiver", along([he(298, 416, 14.6, .8), he(301, 402, 15.6), he(305, 387, 16.2), he(309, 381.6), he(340, 380), he(400, 377.4), he(418, 373), he(432, 364), he(444, 359), he(454.9, 358.4)]), box(50, 104, -10.8, 10.8, AX - 40, AX - 8))
    # block under the sight, the bridge before it with the flat cover plate, sloping at its front end
    P.part("receiver", along([(Z3(X), round_poly([(-16.6 + k, AX - 20), (16.6 - k, AX - 20), (16.6 - k, AX + 5.2), (15.0 - k, AX + 5.8 - k), (-15.0 + k, AX + 5.8 - k), (-16.6 + k, AX + 5.2)], [0, 0, .6, .6, .6, .6], 2)) for X, k in ((455, 0), (545.9, 0))]), hole, box(90, 200, -10.6, 10.6, AX - 40, AX))
    br = lambda X, y, k=0.0: (Z3(X), round_poly([(-16.6 + k, AX - 20), (16.6 - k, AX - 20), (16.6 - k, y - 3.4), (13.6 - k, y - k), (-10.6 + k, y - k), (-16.0 + k, min(y - 3.0, AX + 6.0)), (-16.6 + k, min(y - 3.4, AX + 5.2))], [0, 0, 1.6, 1.2, 3.0, .6, .3], 3))
    P.part("receiver", along([br(546, AX + 15.4), br(560, AX + 15.2), br(616, AX + 14.2), br(622, AX + 13.4), br(646, AX + 8.8), br(653, AX + 6.6), br(655, AX + 3.6, .5)]), hole, box(90, 200, -11.4, 11.4, AX - 40, AX), box(Z3(559), 200, 12.6, 30, AX + .9, AX + 7.6))
    P.part("receiver", body([(Z3(566), AX + 14.4), (Z3(614), AX + 13.6), (Z3(614), AX + 14.6), (Z3(566), AX + 15.5)], -11.6, 11.6, .25))
    # left wall with the clip latch, right rail with the groove of the operating rod
    P.part("receiver", along([(z, [(-16.8, AX - 20), (-16.8, AX + h - 1.0), (-15.8, AX + h), (-12.6, AX + h), (-11.4, AX + h - 1.0), (-11.4, AX - 20)]) for z, h in ((147, 1.4), (213.6, 1.4), (217, 2.0), (220, 3.6), (222.4, 6.0), (224, 8.7), (251.6, 8.7), (252, 8.2))]), turn_z([(100, 9.8), (240, 9.8)], 36, 0, AX), turn_z([(FACE - 4, 11.4), (FACE + 9, 11.4)], 36, 0, AX),
           along([(150.8, q := round_poly([(-20, AX - 15.4), (-12.9, AX - 15.4), (-12.9, AX - .8), (-20, AX - .8)], 0, 1)), (167.9, q)]), body(capsule(160, 230.4, AX - 11.2, 7.4, 7), -20, -15.9, 0))
    P.part("housing", body(round_poly([(152.4, AX - 15.6), (166.2, AX - 15.6), (166.2, AX - 4.6), (152.4, AX - 4.6)], [0, 0, 2.0, 2.0], 4), -15.4, -12.6, .7)); P.part("housing", body(capsule(158, 229.0, AX - 11.2, 5.6, 7), -16.8, -15.4, .4))
    rail = lambda x1, y0, y1, a=Z3(455), b=Z3(985): P.part("receiver", body(round_poly([(a, y0), (b, y0), (b, y1), (a, y1)], [0, 0, 0, .8], 2), 11.6, x1, .4))
    rail(16.9, AX - 2.8, AX + 1.0); rail(15.2, AX - 9.4, AX - 2.4); rail(16.9, AX - 20, AX - 9.0); P.part("receiver", body([(Z3(840), AX + 1), (Z3(985), AX + 1), (Z3(985), AX + 9), (Z3(905), AX + 6.2), (Z3(870), AX + 3.4)], 11.6, 14.8, .4), turn_z([(180, 11.4), (300, 11.4)], 36, 0, AX))
    # ring
    P.part("receiver", turn_z([(FACE - 2, 14.2), (FACE - 1.2, 14.9), (ZF - .8, 14.9), (ZF, 14.2)], 56, 0, AX), turn_z([(FACE - 4, 11.4), (FACE + 9, 11.4)], 36, 0, AX)); P.part("inner", turn_z([(FACE + 8, 11.8), (FACE + 9, 11.8)], 28, 0, AX), turn_z([(FACE, 6.4), (FACE + 12, 6.4)], 22, 0, AX)); P.part("inner", turn_z([(FACE + 8.6, 6.8), (FACE + 26, 6.8)], 18, 0, AX))
    P.part("receiver", box(FACE - 6, ZF - 1, -16.6, 16.6, AX - 20, AX - 6), turn_z([(180, 11.4), (300, 11.4)], 36, 0, AX), box(180, 230, -11.6, 11.6, AX - 40, AX))
    # dark inside of the magazine
    for s in (-1, 1): P.part("inner", box(119, ZM1 + 1, *side(s, 12.4, 12.9), AX - 69, AX - 16))
    for z in (119, ZM1 + 1): P.part("inner", box(z - .4, z + .4, -12.6, 12.6, AX - 69, AX - 16))
    P.part("follower", body(round_poly([(126, AX - 32), (208, AX - 32), (208, AX - 30.2), (126, AX - 30.2)], .5, 2), -9.6, 9.6, .5)); P.part("follower", body(round_poly([(128, AX - 31), (206, AX - 31), (206, AX - 27.4), (128, AX - 27.4)], [0, 0, 1.4, 1.4], 3), 1.2, 8.8, 1.0))      # plate that lifts the clip, inside the clip when it is loaded
    P.part("inner", box(119, ZM1 + 1, -12.6, 12.6, AX - 69.6, AX - 69)); P.part("inner", box(46, 119, -10.4, 10.4, AX - 30, AX - 12))


GUARD = [(358, 606), (356, 628), (365, 652), (387, 671), (422, 679), (458, 677), (482, 661), (496, 638), (500, 602)]
TRIG = [(400, 590), (446, 590), (440, 600), (424, 604), (412, 614), (407, 628), (407.6, 644), (411, 658), (416, 668), (411, 672), (403, 663), (397, 647), (395.4, 628), (398, 612)]


def guard(P):
    # housing of trigger and magazine: floor and fluted sides
    q = lambda z0, z1, k=0.0: [(z, round_poly([(-17.2 + k, AX - 55.8), (-17.2 + k, AX - 57.6), (-15.9, AX - 58.4), (-15.9, AX - 61.0), (-17.2 + k, AX - 62.0), (-17.2 + k, AX - 70.0), (-13.0, AX - 73.8 + k), (13.0, AX - 73.8 + k), (17.2 - k, AX - 70.0), (17.2 - k, AX - 62.0), (15.9, AX - 61.0), (15.9, AX - 58.4), (17.2 - k, AX - 57.6), (17.2 - k, AX - 55.8)], [0, .4, .4, .4, .4, 1.6, 1.6, 1.6, 1.6, .4, .4, .4, .4, 0], 2)) for z in (z0, z1)]
    P.part("housing", along(q(ZM0 + .4, ZM1 - .4)), box(121, ZM1 - 3, -12.6, 12.6, AX - 71.6, AX - 40))
    P.part("housing", along([(z, [(-w, AX - 60), (-w, y + 2), (-w + 2.4, y), (w - 2.4, y), (w, y + 2), (w, AX - 60)]) for z, w, y in ((Z3(306), 5.0, A3((306, 610))[1]), (Z3(320), 9.0, A3((320, 606.4))[1]), (Z3(500), 12.4, A3((500, 604.4))[1]), (Z3(560), 13.0, A3((560, 611))[1]), (Z3(600), 13.6, A3((600, 616))[1]), (ZM0 + 2, 14.0, AX - 73.4))]))
    # guard: a strip, behind it the eye of its latch, before it the hook with its hole
    st = O.smooth(GUARD, 3); p = np.array(st); g = np.gradient(p, axis=0); n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]; t = np.interp(np.arange(len(p)), [0, 5, len(p) - 6, len(p) - 1], [1.7, 1.45, 1.45, 1.7])[:, None]
    P.part("guard", body([tuple(u) for u in np.vstack([p + n * t, (p - n * t)[::-1]])], -5.6, 5.6, .9, 2))
    P.part("guard", body(O.smooth([(311, 600), (312, 616), (322, 630), (340, 638), (353, 640), (359, 628), (360, 612), (359, 600)], 3), -4.2, 4.2, .9), turn_x([(-9, 4.0), (9, 4.0)], 22, *A3((336, 612))))
    P.part("guard", body(round_poly([A3(u) for u in ((499, 600), (544, 600), (543, 659), (505, 657))], [0, 0, 2.6, 1.0], 3), -5.6, 5.6, .9), turn_x([(-9, 4.2), (9, 4.2)], 22, *A3((521, 631))))
    P.part("trigger", body(soft(TRIG, .4, 2, 3), -4.0, 4.0, .9, 2))
    P.part("guard", body(round_poly([A3(u) for u in ((474, 598), (492, 598), (490, 616), (484, 617))], [0, 0, .8, .8], 2), -3.0, 3.0, .5))      # the safety, forward: ready to fire


def bolt(P):
    z1 = FACE; z0 = Z3(664)
    P.part("bolt", turn_z([(z0 + 1, 7.8), (z0 + 1.8, 8.5), (z1 - 1, 8.5), (z1, 7.8)], 44, 0, AX), turn_z([(z1 - 2.2, 6.3), (z1 + 2, 6.3)], 24, 0, AX), turn_z([(z1 - 6, 1.0), (z1 + 2, 1.0)], 10, 0, AX), box(z0, z1 + 2, -20, 20, AX - 30, AX - 6.4))
    P.part("bolt", body(round_poly([(z0 - 7, AX - 6.6), (z0 + 20, AX - 6.6), (z0 + 20, AX - .8), (z0 - 7, AX - .8)], [1, 0, 0, 1], 2), -7.6, 7.6, .8))
    P.part("bolt", body(round_poly([(z1 - 13, AX - 3.4), (z1 - .6, AX - 3.4), (z1 - .6, AX + 5.0), (z1 - 13, AX + 5.0)], 1, 2), 7.0, 14.2, .8), turn_z([(100, 7.8), (300, 7.8)], 30, 0, AX)); P.part("bolt", body(round_poly([(z1 - 12, AX - 4.4), (z1 - .6, AX - 4.4), (z1 - .6, AX + 3.0), (z1 - 12, AX + 3.0)], 1, 2), -11.3, -7.0, .8), turn_z([(100, 7.8), (300, 7.8)], 30, 0, AX))
    P.part("bolt", along([(z1 - 26, a_ := [(8.3 * math.cos(t), AX + 8.3 * math.sin(t)) for t in np.linspace(.42, .78, 6)] + [(9.0 * math.cos(t), AX + 9.0 * math.sin(t)) for t in np.linspace(.78, .42, 6)]), (z1 - .4, a_)]))      # extractor


def oprod(P):
    # flat bar along the handguard, hump over the ring, hook
    P.part("oprod", body(round_poly([(ZF - 4, AX - 7.2), (OP1, AX - 7.2), (OP1, AX + 2.6), (Z3(1056), AX + 3.2), (ZF - 4, AX + 3.2)], [0, .6, 1.4, 1, 0], 2), 15.4, 22.4, .8))
    P.part("oprod", body([(OP1 - 14, AX - 6.4), (OP1 - .4, AX - 6.4), (OP1 - .4, AX - 1), (OP1 - 14, AX - 1)], 11.8, 16, 0))
    ar = lambda a0, a1, k=0.0, n=16: [((20.6 - k) * math.cos(t), AX + (20.6 - k) * math.sin(t)) for t in np.linspace(a0, a1, n)] + [((17.0 + k * .2) * math.cos(t), AX + (17.0 + k * .2) * math.sin(t)) for t in np.linspace(a1, a0, n)]
    H = lambda X, y, k=0.0: (Z3(X), ar(-.36, math.asin(min(.97, (A3((X, y))[1] - AX) / 20.6)), k))
    P.part("oprod", along([H(900, 357, .5), H(903, 356), H(940, 353), H(954, 350.6), H(966, 342), H(977, 332.6), H(988, 326.4), H(1024, 326.4), H(1033, 331), H(1037, 338, .6)]))
    a, b = Z3(879), Z3(902)
    P.part("oprod", body(round_poly([(a + 1.6, AX - 6.2), (b + 2, AX - 6.2), (b + 2, AX + 5.4), (a + 1.6, AX + 5.4)], [1, 0, 0, 1], 2), 14.0, 20.4, .6))
    el = lambda x, y, ry, rz, dz: (x, [(HOOK[2] + dz + rz * math.cos(t), y + ry * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]])
    P.part("oprod", across([el(17, AX + 1.6, 7.0, 4.4, 1.2), el(21, AX + 2.4, 8.2, 3.5, .6), el(25, AX + 3.0, 8.8, 2.9, -.6), el(28.6, AX + 3.2, 8.4, 2.6, -2.2), el(31.0, AX + 3.2, 7.0, 2.2, -3.8), el(32.2, AX + 3.2, 4.6, 1.3, -4.8)]))


TOP, ZR = AX - 17.0, 128.4                                               # the uppermost round of the right column, the rounds' rear end
PITCH = 12.1


def rounds(P):
    """Eight rounds .30-06 in two columns, their clip: sheet steel round the rear third."""
    for i in range(8):
        s = 1 if i % 2 == 0 else -1; x, y, n = s * 5.7, TOP - PITCH * (i // 2) - (0 if s > 0 else 5.6), 18 if i < 2 else 14
        P.part("case", turn_z([(ZR, 5.3), (ZR + .3, 5.98), (ZR + 1.2, 5.98), (ZR + 1.5, 5.2), (ZR + 2.6, 5.2), (ZR + 3.6, 5.95), (ZR + 49.5, 5.58), (ZR + 53.6, 4.32), (ZR + 63.3, 4.3)], n, x, y), turn_z([(ZR - 1, 2.7), (ZR + .25, 2.7)], 12, x, y))
        P.part("bullet", turn_z([(ZR + 60, 3.9), (ZR + 65, 3.9), (ZR + 70, 3.6), (ZR + 76, 2.7), (ZR + 81, 1.6), (ZR + 84, .8), (ZR + 84.8, .3)], n - 2, x, y))
    yt, yb = TOP + 3.4, TOP - PITCH * 3 - 5.6 - 5.4; w = 12.2; z0, z1 = ZR - 1.8, ZR + 32
    sh = lambda k: round_poly([(-w + k, yb + k), (w - k, yb + k), (w - k, yt - k), (-w + k, yt - k)], [3.6, 3.6, 3.6, 3.6], 4)
    lip = lambda y, s: along([(z0 - 2, q := round_poly([(-7.4, y - s * 9), (7.4, y - s * 9), (7.4, y + s * 6), (-7.4, y + s * 6)], [3, 3, 0, 0], 3)), (z1 + 2, q)])
    side_ = lambda s: across(sorted([(s * 9, q := [(z0 + 20, yb + 9), (z1 + 2, yb + 9), (z1 + 2, yt - 9), (z0 + 20, yt - 9)]), (s * 15, q)]))
    P.part("clip", along([(z0, sh(.5)), (z0 + .5, sh(0)), (z1, sh(0))]), along([(z0 + 1.1, sh(.85)), (z1 + 2, sh(.85))]), lip(yt, 1), lip(yb, -1), side_(1), side_(-1))
    for s in (-1, 1): P.part("clip", body(round_poly([(z0 + 6, yb + 11), (z0 + 16, yb + 11), (z0 + 16, yt - 11), (z0 + 6, yt - 11)], 3, 4), *side(s, w - .4, w + .5), .2))


# --------------------------------------------------------------------------- barrel, gas cylinder, sights

GAS = AX - 15.0


def front(P):
    P.part("barrel", turn_z([(ZF - 1, 13.0), (ZF + 40, 12.4), (Z3(1840), 10.0), (Z2(760), 8.4), (Z2(1360), 7.4), (Z2(1798), 7.1), (Z2(1798) + .1, 5.85), (MUZ - 1.6, 5.85), (MUZ - .8, 5.8), (MUZ, 5.0)], 38, 0, AX), turn_z([(MUZ - 40, 3.85), (MUZ - 1.2, 3.85), (MUZ + 1, 4.8)], 24, 0, AX))
    # gas cylinder: tube below the barrel, rings round it at both ends, the lock and the plug before it
    t = lambda q, y, n=34, name="gas", *c: P.part(name, turn_z([(Z2(X), r) for X, r in q], n, 0, y), *c)
    t([(1357, 8.6), (1359, 9.0), (1760, 9.0), (1761, 8.6)], GAS)
    web = lambda X0, X1, r, w: (t([(X0, r - .6), (X0 + 2, r), (X1 - 2, r), (X1, r - .6)], AX), P.part("gas", body([(Z2(X0) + .4, GAS), (Z2(X1) - .4, GAS), (Z2(X1) - .4, AX), (Z2(X0) + .4, AX)], -w, w, .5)))
    web(1357, 1384, 9.6, 8.0); web(1694, 1761, 9.4, 8.2)
    P.part("gas", body([(Z2(1384), GAS + 4), (Z2(1694), GAS + 4), (Z2(1694), AX - 5.4), (Z2(1384), AX - 5.4)], -3.0, 3.0, 0))
    # lock: one ring round both
    z0, z1 = Z2(1762), Z2(1797); L = lambda k: [(x, y) for x, y in SH.inset(ccw([(11.0 * math.cos(a), AX + 11.0 * math.sin(a)) for a in np.linspace(-.3, math.pi + .3, 21)] + [(9.2 * math.cos(a), GAS + 9.2 * math.sin(a)) for a in np.linspace(math.pi + .1, 2 * math.pi - .1, 19)]), k)]
    P.part("gas", along([(z0, L(.7)), (z0 + .7, L(0)), (z1 - .8, L(0)), (z1, L(.8))]), turn_z([(z0 - 2, 7.0), (z1 + 2, 7.0)], 28, 0, AX))
    t([(1796, 6.6), (1804, 6.6), (1805, 8.0), (1816, 8.0), (1819.6, 6.6)], GAS, 30, "gas", box(Z2(1812), Z2(1830), -1.0, 1.0, GAS - 12, GAS + 12), box(Z2(1812), Z2(1830), -12, 12, GAS - 1.0, GAS + 1.0))
    # stacking swivel with its screw, bayonet lug
    z, y = A2((1387, 562)); P.part("gas", body(O.CA.smooth([(z - 6.4, GAS - 4), (z - 5.6, y - 1), (z - 2, y - 5.6), (z + 2.4, y - 5.6), (z + 5.4, y - 1.4), (z + 6.6, GAS - 4)], 3), -4.6, 4.6, .7)); P.part("screw", turn_x([(-6.4, 3.4), (-6.0, 4.0), (6.0, 4.0), (6.4, 3.4)], 22, z, y), box(z - 6, z + 6, 5.7, 9, y - .6, y + .6))
    zc = z + 3; q = [(0, y - 1.4, zc)] + [(9.6 * math.cos(a), y - 2.6, zc + 7.6 + 8.2 * math.sin(a)) for a in np.linspace(-1.2, math.pi + 1.2, 17)]
    P.part("swivel", tube(q, 1.7, 10))
    a, b = Z2(1517), Z2(1570); yb = GAS - 8.6; P.part("gas", body(round_poly([(a + 1, yb + 3), (a + 1, yb - 3.2), (b - 2.6, yb - 3.2), (b - 2.6, yb + 3)], 0, 1), -3.4, 3.4, .3)); P.part("gas", body(round_poly([(a, yb - 2.6), (b, yb - 2.6), (b, yb - 6.2), (a, yb - 6.2)], [.6, .6, 1.4, 1.4], 3), -5.4, 5.4, .8))


PEEP = 3.1                                                               # the hole's radius
ZP, YP = Z3(501), AX + 16.0                                              # axis of the two knobs


def rear_sight(P):
    for s in (-1, 1): P.part("receiver", body(O.smooth(EAR[1:-1], 2) + [A3(EAR[-1]), A3(EAR[0])], *side(s, 12.6, 16.6), .8))
    # base and cover between the ears: a saddle round the knobs' axis with the window for the aperture
    P.part("rsight", turn_x([(-12.4, 8.6), (-11.8, 9.2), (11.8, 9.2), (12.4, 8.6)], 40, ZP, YP - 2.4), box(ZP - 4.4, ZP + 20, -6.4, 6.4, AX + 12.4, AX + 40), box(ZP - 20, ZP + 20, -13, 13, AX - 10, AX + 5.6))
    P.part("rsight", body(round_poly([(ZP - 13.4, AX + 5.4), (ZP + 8, AX + 5.4), (ZP + 8, AX + 13), (ZP - 7, AX + 13), (ZP - 12.6, AX + 8.4)], [.4, 0, 0, 1, .6], 2), -12.3, 12.3, .4), box(ZP - 4.4, ZP + 20, -6.4, 6.4, AX + 12.4, AX + 40))
    # aperture: an upright disc with its arm
    zp = ZP + .4; ring = lambda k: SH.inset(ccw([(-6.0, AX + 10)] + [(6.0, AX + 10)] + [(5.5 * math.cos(a), SIGHT + 5.5 * math.sin(a)) for a in np.linspace(0, math.pi, 17)]), k)
    P.part("rsight", along([(zp, ring(.6)), (zp + .6, ring(0)), (zp + 2.4, ring(0)), (zp + 3.0, ring(.6))]), turn_z([(zp - 1, PEEP + 1.1), (zp + 1.0, PEEP), (zp + 5, PEEP)], 34, 0, SIGHT))
    # knobs: elevation at the left with its toothed rim, windage at the right
    kn = lambda r, d, m: [(ZP + (r - (d if j % 2 else 0)) * math.cos(math.pi * j / m), YP + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / m)) for j in range(2 * m)]
    P.part("rsight", across([(16.4, circ(ZP, YP, 6.4, 40)), (18.4, circ(ZP, YP, 6.4, 40))])); P.part("rsight", across([(18.2, kn(9.4, 0, 32)), (18.8, kn(10.1, .4, 32)), (22.6, kn(10.1, .4, 32)), (23.2, kn(9.4, 0, 32))])); P.part("screw", turn_x([(22, 3.6), (23.8, 3.6), (24.2, 3.0)], 20, ZP, YP), box(ZP - 5, ZP + 5, 23.7, 26, YP - .5, YP + .5))
    P.part("rsight", across([(-18.6, kn(10.6, 1.0, 26)), (-16.4, kn(10.6, 1.0, 26))])); P.part("rsight", turn_x([(-24.8, 8.2), (-24.2, 8.8), (-18.4, 8.8)], 36, ZP, YP)); P.part("screw", turn_x([(-25.6, 2.8), (-25.2, 3.4), (-24, 3.4)], 20, ZP, YP), box(ZP - 5, ZP + 5, -28, -25.1, YP - .5, YP + .5))


ZS = Z2(1722)


def front_sight(P):
    # base in its dovetail, two ears that lean outward, the blade between them
    a, b = Z2(1690), Z2(1752)
    P.part("fsight", body(round_poly([(a, AX + 8.6), (b, AX + 8.6), (b - .6, AX + 12.6), (a + .6, AX + 12.6)], [0, 0, .8, .8], 2), -8.0, 8.0, .6), turn_z([(700, 9.2), (900, 9.2)], 36, 0, AX))
    out = lambda k: SH.inset(ccw([(a + 1, AX + 11)] + [(b - 1, AX + 11)] + [((a + b) / 2 + (b - a - 2) / 2 * math.cos(t), AX + 19.6 + 9.6 * math.sin(t)) for t in np.linspace(0, math.pi, 15)]), k)
    for s in (-1, 1):
        P.part("fsight", across(sorted([(s * 5.4, out(.4)), (s * 5.9, out(0)), (s * 7.5, out(0)), (s * 8.0, out(.4))])), across(sorted([(s * 2, circ(ZS, AX + 21.6, 2.4, 18)), (s * 12, circ(ZS, AX + 21.6, 2.4, 18))])), box(ZS - .7, ZS + .7, *side(s, 2, 12), AX + 13.4, AX + 21.6))
    P.part("fsight", body(round_poly([(ZS - 5, AX + 12), (ZS + 6, AX + 12), (ZS + 5, SIGHT - .4), (ZS + 4, SIGHT), (ZS - 4.4, SIGHT), (ZS - 5, SIGHT - .6)], [0, 0, .3, .2, .2, .2], 2), -.98, .98, .15))


def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (18, 10, 6, 4)[k]; m = (14, 9, 6, 4)[k]
    S = ([B0 + 1, -262, -200, -110, -60, -36, -20, -8, 6, 22, 34, 48, 90, 205, ZM1, 262, 266, 370, 505], [B0 + 1, -262, -110, -40, -12, 14, 36, 90, 214, 262, 266, 505], [B0 + 1, -110, -30, 34, 214, 262, 266, 505], [B0 + 1, -30, 36, 214, 266, 505])[k]
    P.part("wood_stock", along([(z, oval(ST_T(z) - (4 if 40 < z < 264 else 0), ST_B(z), ST_W(z), n, 2.35 + min(max((z - 25) / 40, 0), 1) * 3, 0, 2.45)) for z in S]), *([across([(-60, q := [A4(u) for u in ((110, 960), (102, 882), (70, 780), (46, 540), (42, 380))] + [(B0 - 40, AX - 20), (B0 - 40, AX - 200)]), (60, q)])] if k < 2 else []))
    h = lambda z: (z, over(HG_T(z), AX + SEAML - 1, ST_W(z) - .6, (12, 6, 4, 2)[k])); f = lambda z: (z, oval(HF_T(z), HF_B(z), 18.8 - (z - 500) * .008, (18, 10, 6, 4)[k], 2.5, 0, 2.5))
    P.part("wood_hguard", along([h(ZF + 1), h(505)])); P.part("wood_hguard", along([f(Z2(752)), f(Z2(1336))]))
    if k < 3:
        g = lambda X0, X1, d: along([(Z2(X), oval(HF_T(Z2(X)) - d, HF_B(Z2(X)) + d, 18 - d, m, 2.5, 0, 2.5)) for X in (X0, X1)]); P.part("bands", g(735, 754, 1.2)); P.part("bands", g(1334, 1358, 1))
        P.part("bands", along([(z, oval(AX - 7, ST_B(505) + 1, ST_W(505) - .4, m, 5, 0, 2.6)) for z in (Z3(1813), Z3(1842))]))
    P.part("barrel", turn_z([(560, 8.4), (Z2(1360), 7.4), (Z2(1798), 7.1), (Z2(1798) + .1, 5.9), (MUZ, 5.7)] if k < 2 else [(560, 8), (MUZ, 6.4)], m, 0, AX), *([turn_z([(MUZ - 12, 3.8), (MUZ + 1, 3.8)], 10, 0, AX)] if k == 0 else []))
    P.part("gas", turn_z([(Z2(1350), 9.0), (Z2(1797), 9.0)], m, 0, GAS)); P.part("gas", body([(Z2(1762), GAS), (Z2(1797), GAS), (Z2(1797), AX), (Z2(1762), AX)], -10, 10, 0))
    if k < 3: P.part("gas", turn_z([(Z2(1694), 10.4), (Z2(1797), 10.4)], m, 0, AX)); P.part("gas", turn_z([(Z2(1796), 7.6), (Z2(1819), 7.6)], m, 0, GAS))
    if k < 2: P.part("gas", turn_z([(Z2(1357), 9.6), (Z2(1384), 9.6)], m, 0, AX)); P.part("gas", body([(Z2(1517), GAS - 7), (Z2(1570), GAS - 7), (Z2(1570), GAS - 14.6), (Z2(1517), GAS - 14.6)], -4.6, 4.6, 0)); P.part("gas", body([(Z2(1366), GAS - 6), (Z2(1452), GAS - 6), (Z2(1446), GAS - 11), (Z2(1396), GAS - 13), (Z2(1372), GAS - 13)], -4.6, 4.6, 0))
    # receiver: heel, bridge, walls, ring
    he = lambda X, y, w=16.4: (Z3(X), [(-w, AX - 22), (w, AX - 22), (w, A3((X, y))[1] - 7)] + [(w * math.cos(t), A3((X, y))[1] - 7 + 7 * math.sin(t) ** .8) for t in np.linspace(.3, math.pi - .3, (9, 5, 3, 2)[k])] + [(-w, A3((X, y))[1] - 7)])
    P.part("receiver", along([he(300, 404), he(308, 382), he(400, 378), he(444, 360), he(470, 358)] if k < 2 else [he(302, 384), he(410, 376), he(470, 358)]))
    P.part("receiver", body([(Z3(455), AX - 22), (Z3(652), AX - 22), (Z3(655), AX + 3.6), (Z3(646), AX + 8.8), (Z3(620), AX + 13.6), (Z3(546), AX + 15.2), (Z3(546), AX + 5.6), (Z3(455), AX + 5.6)] if k < 3 else [(Z3(455), AX - 22), (Z3(655), AX - 22), (Z3(646), AX + 8.8), (Z3(620), AX + 13.6), (Z3(546), AX + 15), (Z3(455), AX + 8)], -16.6, 16.6, .8 if k == 0 else 0))
    P.part("receiver", along([(z, [(-16.8, AX - 22), (-16.8, AX + h_), (-11.4, AX + h_), (-11.4, AX - 22)]) for z, h_ in ((143, 1.4), (214, 1.4), (224, 8.7), (253, 8.7))] if k < 2 else [(z, [(-16.8, AX - 22), (-16.8, AX + 3), (15.6, AX + 3), (15.6, AX - 22)]) for z in (143, 258)]))
    if k < 2:
        P.part("receiver", body([(143, AX + .8), (258, AX + .8), (258, AX - 22), (143, AX - 22)], 11.4, 16.6, 0)); P.part("inner", box(144, 256, -12, 12, AX - 12, AX - 7)); P.part("bolt", turn_z([(Z3(664), 8.5), (FACE + 4, 8.5)], (16, 8)[k], 0, AX))
        P.part("housing", body(capsule(152, 229.0, AX - 11.2, 5.8, 3), -17.2, -15.4, 0))
    P.part("receiver", turn_z([(FACE - 2, 14.9), (ZF + 2, 14.9)], (20, 10, 6, 4)[k], 0, AX))
    P.part("oprod", box(ZF - 6, OP1, 14, 22.6, AX - 7.2, AX + 3)); P.part("oprod", body([(Z3(884), AX - 6.6), (Z3(1037), AX - 6.6), (Z3(1037), AX + 14.6), (Z3(1026), AX + 16.4), (Z3(986), AX + 16.4), (Z3(960), AX + 8), (Z3(884), AX + 6)] if k < 2 else [(Z3(884), AX - 6.6), (Z3(1037), AX - 6.6), (Z3(1037), AX + 16), (Z3(986), AX + 16)], 13, 20.4, 1.6 if k == 0 else 0))
    if k < 3: el = lambda x, r_: (x, [(HOOK[2] + .55 * r_ * math.cos(t), AX + 2.6 + r_ * math.sin(t)) for t in np.linspace(0, 2 * math.pi, (13, 8, 5)[k])[:-1]]); P.part("oprod", across([el(18, 7.6), el(26, 8.6), el(32, 5)] if k < 2 else [el(18, 8), el(31, 8)]))
    # housing, guard, trigger
    P.part("housing", along([(z, [(-17.4, AX - 54), (-17.4, AX - 70), (-13, AX - 73.8), (13, AX - 73.8), (17.4, AX - 70), (17.4, AX - 54)]) for z in (ZM0, ZM1 + 1)])); P.part("housing", along([(z, [(-w, y + 12), (-w, y), (w, y), (w, y + 12)]) for z, w, y in ((Z3(310), 6, A3((310, 608))[1]), (Z3(500), 12.4, A3((500, 605))[1]), (ZM0 + 1, 14, AX - 73.4))]))
    if k < 3:
        o = [(311, 596), (314, 622), (346, 640), (360, 664), (384, 681), (422, 688), (462, 685), (491, 666), (505, 636), (510, 596)]; i = [(366, 600), (366, 628), (374, 648), (392, 663), (422, 670), (454, 669), (476, 655), (489, 634), (492, 600)]
        if k == 2: o, i = [o[0], o[2], o[4], o[6], o[8], o[9]], [i[0], i[2], i[4], i[6], i[8]]
        P.part("guard", body(pts(o), -5.4, 5.4, 0), across([(-9, q := [(z, y + (8 if j in (0, len(i) - 1) else 0)) for j, (z, y) in enumerate(pts(i))]), (9, q)])); P.part("guard", body(pts([(502, 596), (544, 596), (543, 659), (503, 657)]), -5.4, 5.4, 0), *([turn_x([(-9, 4.2), (9, 4.2)], 8, *A3((522, 631)))] if k == 0 else []))
    if k < 2: P.part("trigger", body(pts([(400, 596), (440, 596), (415, 612), (407, 632), (416, 666), (410, 672), (396, 645), (396, 618)] if k == 0 else [(400, 596), (436, 596), (407, 630), (413, 670), (396, 632)]), -3.8, 3.8, 0))
    # sights
    if k < 3:
        for s_ in (-1, 1): P.part("rsight", turn_x([(s_ * 12.6, 9.6), (s_ * 23.6, 9.6)][::s_], (18, 9, 6)[k], ZP, YP)); P.part("rsight", body(pts([(462, 360), (463, 306), (478, 288), (506, 288), (532, 315), (556, 360)] if k == 0 else [(462, 360), (466, 292), (506, 288), (556, 360)]), *side(s_, 12.4, 16.6), 0))
        P.part("rsight", body([(ZP - 10, AX + 4), (ZP + 9, AX + 4), (ZP + 8, YP + 4), (ZP - 5, YP + 5)], -12.6, 12.6, 0))
    else: P.part("rsight", body(pts([(462, 360), (470, 290), (506, 290), (556, 360)]), -20, 20, 0))
    if k < 2:
        P.part("rsight", box(ZP, ZP + 3, -6, 6, AX + 10, SIGHT + 6.0), *([turn_z([(ZP - 2, PEEP), (ZP + 5, PEEP)], 8, 0, SIGHT)] if k == 0 else []))
        a, b = Z2(1690), Z2(1752); P.part("fsight", box(a, b, -8, 8, AX + 8, AX + 12.4)); P.part("fsight", box(ZS - 4.4, ZS + 4.4, -1.1, 1.1, AX + 12, SIGHT))
        for s_ in (-1, 1): P.part("fsight", body([(a + 1, AX + 12), (b - 1, AX + 12), (b - 1, AX + 20), (b - 5, AX + 27), (ZS, AX + 29), (a + 5, AX + 27), (a + 1, AX + 20)] if k == 0 else [(a + 1, AX + 12), (b - 1, AX + 12), (b - 4, AX + 28), (a + 4, AX + 28)], *side(s_, 5.6, 7.8), 0))
    else: P.part("fsight", body([(Z2(1690), AX + 6), (Z2(1752), AX + 6), (Z2(1746), AX + 28), (Z2(1696), AX + 28)], -7, 7, 0))
    if k == 0:
        P.part("bplate", along([(z, sec(z, 22, .5)) for z in (B0 + .5, B0 + 9)]), across([(-60, q := [A4(u) for u in REAR[::2]] + [(B0 - 40, AX - 200), (B0 - 40, AX - 20)]), (60, q)]))
        for z, y, l_ in ((Z4(346), ST_B(Z4(346)) - 1, -9.0), (505, ST_B(505) - 2, 12.0)): P.part("swivel", tube([(0, y, z), (15, y - 1, z), (15.6, y - 19, z - l_), (-15.6, y - 19, z - l_), (-15, y - 1, z), (0, y, z)], 1.8, 5))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Parkerized steel, grey with a trace of green, worn to bright metal where hands and bolt rub; gas cylinder and front sight blacker; walnut in linseed oil."""
    import surf as SF
    import surface_maps
    import woods as WD
    import sculta as SC_
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T
    X_, Y_, Z_ = x * 1e3, y * 1e3, z * 1e3
    wood, dark, case, bul = is_("wood_stock", "wood_hguard"), is_("inner"), is_("case"), is_("bullet")
    fpv = "case" in names
    A_ = AO.copy()
    for q, v in ((case | bul | is_("clip"), .82), (is_("bolt", "oprod", "follower"), .72), (is_("trigger", "swivel"), .6)): A_[q] = np.maximum(A_[q], v)
    c = np.zeros(p.shape)
    base = np.array((58., 59., 56.))
    c[:] = base
    for q, k in dict(receiver=1.0, barrel=.84, bands=.92, rsight=.9, fsight=.62, gas=.60, guard=.98, housing=.94, screw=1.1, bplate=.96, swivel=.86, follower=1.2).items(): c[is_(q)] = base * k
    for q, v in ((("bolt",), (74, 75, 73)), (("oprod",), (66, 67, 64)), (("trigger",), (64, 64, 61)), (("clip",), (70, 70, 66))): c[is_(*q)] = v
    G_ = SC_.load(str(_HERE / "work" / (TAG + ".glb")))
    part = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in G_ if f(q)]
    d = SF.edges(str(_HERE), part(lambda q: not q.startswith("wood") and q != "inner"), p, deg=26, reach=.0014)
    d[wood] = SF.edges(str(_HERE), part(lambda q: q.startswith("wood")), p[wood], deg=30, reach=.0014)
    k = wood & (Z_ > 34) & (Z_ < 268) & (Y_ > AX - 24)
    k |= wood & (Z_ > ZM0 - 8) & (Z_ < ZM1 + 4) & (Y_ < AX - 50)
    d[k] = np.maximum(d[k], .0010)                                                          # no pale line round the inlet for the action
    k = is_("barrel", "gas") & (np.abs(n[:, 2]) < .25) & (np.abs(X_) > 3)
    d[k] = np.maximum(d[k], .0010)                                                           # the flat faces of a round part have no edges to wear
    steel = ~(wood | dark | case | bul)
    c0 = c.copy()
    c = SF.metal(c, p, n, A_, d, noise, steel, .92, keep=show.kept); show.steel(steel, c0, np.where(is_("gas", "fsight", "bolt", "oprod"), .48, .54), A_)
    for q, sheen, nicks, wear in ((is_("rsight", "fsight"), .75, .22, .5), (is_("receiver") & (Z_ < 146) & (n[:, 1] > .2), .85, .28, .5)):      # close to the eye: calm
        if q.any(): c = np.where(q[:, None], SF.metal(c0, p, n, A_, d, noise, q, sheen, nicks=nicks, wear=wear, halo=wear, keep=show.kept), c); show.steel(q, c0, .54, A_)
    r = np.hypot(X_, Y_ - AX)
    k = steel & is_("receiver", "oprod", "housing", "guard", "bolt")                         # phosphate is never quite even
    c[k] *= (.90 + .20 * noise(p[k], 42, 71))[:, None]
    k = (is_("receiver") & (Z_ < 98) & (n[:, 1] > .2)); c[k] = np.minimum(c[k], 74) * .88    # heel in front of the eye
    k = is_("fsight") & (np.abs(X_) < 1.4) & (Y_ > AX + 12.8)
    c[k] = np.array([15., 15, 17]); show.dull(k, .4)                                                           # the blade nearly black: a grey one is lost before grey walls
    show.hole(c, is_("barrel") & (r < 4.4) & (Z_ > MUZ - 45), (11, 11, 12))
    show.hole(c, is_("bolt") & (r < 1.2) & (Z_ > FACE - 7), (14, 14, 15))
    k = is_("receiver") & (n[:, 0] > .6) & (Y_ > AX - 9.6) & (Y_ < AX - 2.4) & (Z_ > 72) & (Z_ < 232); c[k] = c[k] * .72 + np.array([112., 112, 110]) * .28 * A_[k][:, None]; show.rubbed(k, .6, A_)     # track polished by the operating rod
    if wood.any():
        P_, Q, a, e = p[wood], n[wood], A_[wood], d[wood]
        zz, yy = Z_[wood], Y_[wood]
        B_ = P_ + np.stack([noise(P_, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        hg, front_ = is_("wood_hguard")[wood], zz > 500
        W = np.where(hg[:, None], np.where(front_[:, None], SF.walnut(B_ + (.03, .02, .4), Q, a, e, noise, (0, .01, 1), (.026, .03), 47, .7), SF.walnut(B_, Q, a, e, noise, (0, .0, 1), (.030, .02), 35, .7)), SF.walnut(B_, Q, a, e, noise, (0, .05, 1), (.021, .05), 53, .8))
        W = W * (1.02, .86, .74)
        W[hg] *= (.93, .90, .88)
        g = lambda a_, b_, s: np.exp(-((zz - (a_ + b_) / 2) / ((b_ - a_) / 2)) ** 2) * s
        W = WD.worn(W, "garand", not fpv, GAIN[not fpv], P_, Q, a, e, noise, 67, steel=p[steel][::7], hands=np.maximum(g(-70, 45, 1.), g(240, 430, .6)), used=.85, keep=show.kept)
        if not fpv: s_ = (zz < B0 + 14) & (Q[:, 2] < -.5); W[s_] = base * (.4 + .6 * a[s_])[:, None]
        c[wood] = np.clip(W, 0, 235); show.wood(wood, A_)
        if not fpv: k = wood.copy(); k[wood] = s_; show.tell(k, .30 * A_[k] ** .8, .50)
    if case.any():
        c[case] = np.array([176., 138, 74]) * ((.88 + .12 * noise(p[case], 260, 3)) * (.45 + .55 * A_[case]))[:, None] + (SF._studio_spec(n[case], np.full(case.sum(), .4)) * 26)[:, None]; show.brass(case, np.broadcast_to([176., 138, 74], (case.sum(), 3)), p, A_, noise)
    if bul.any():
        tip = Z_[bul] > ZR + 74.5                                                            # M2 armour-piercing: black tip
        c[bul] = np.where(tip[:, None], [26., 26, 27], [158., 104, 66]) * ((.88 + .12 * noise(p[bul], 260, 3)) * (.45 + .55 * A_[bul]))[:, None] + (SF._studio_spec(n[bul], np.full(bul.sum(), .4)) * 24)[:, None]; show.brass(bul, np.broadcast_to([158., 104, 66], (bul.sum(), 3)), p, A_, noise); k = bul & (Z_ > ZR + 74.5); show.tell(k, .13 * A_[k], .5)

    def mark(sel, text, u, v, asp, k_=.55, col=None):
        """Struck letters; col: filled with paint."""
        s = sel & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if s.any():
            t = SF.stamp(text, u[s], v[s], asp) * k_
            c[s] = c[s] * (1 - t[:, None]) + np.array((18., 18, 19) if col is None else col, float) * t[:, None]
            show.deeper(s, .2 * t)
    if fpv:
        # on the heel, read from behind the butt
        he = is_("receiver") & (n[:, 1] > .3) & (Z_ > 38) & (Z_ < 72)
        for t, zc, w, h in (("U.S. RIFLE", 66.4, 15.0, 2.5), ("CAL. .30 M1", 62.2, 16.0, 2.5), ("SPRINGFIELD", 58.0, 17.2, 2.5), ("ARMORY", 53.8, 10.4, 2.5), ("3 1 5 7 2 6 9", 48.4, 18.6, 3.2)): mark(he, t, X_ / w + .5, (zc + h / 2 - Z_) / h, w / h, .6)
        # knobs: right windage, left elevation
        for s_ in (1, -1):
            k = is_("rsight") & (n[:, 0] * s_ > .8) & (X_ * s_ > 23); a = np.arctan2((Z_ - ZP) * s_, Y_ - YP); q = np.hypot(Z_ - ZP, Y_ - YP)
            for t, a0 in ((("LEFT", -1.5), ("RIGHT", 1.5)) if s_ > 0 else (("UP", -1.9), ("BATTLE", -.5), ("RANGE", 1.2))): mark(k, t, ((a - a0) * 6.6) / (1.5 * len(t)) + .5, (7.7 - q) / 1.9, .8 * len(t), .55)
        ct = is_("wood_stock") & (n[:, 0] < -.8); u, v = (62 - Z_) / 14., (AX - 27 - Y_) / 12.; box_ = ct & (u > -.04) & (u < 1.04) & (v > -.04) & (v < 1.04) & ((np.abs(u - .5) > .52) | (np.abs(v - .5) > .51))      # inspector's cartouche of 1944 in the left side
        c[box_] *= .72; show.deeper(box_, .2); mark(ct, "S.A.", u / .9 - .05, v / .42 - .12, 2.2, .3); mark(ct, "N.F.R.", u / .92 - .04, v / .42 - 1.2, 2.2, .3)
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)


def script():
    P = Script()
    stock(P); receiver(P); guard(P); bolt(P); oprod(P); rounds(P); front(P); rear_sight(P); front_sight(P)
    return P.text()


def build(level):
    import sculta as SC_
    import under_plate
    parts = [Part(n, v, f) for n, v, f in SC_.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]
    return under_plate.cleared(parts)
