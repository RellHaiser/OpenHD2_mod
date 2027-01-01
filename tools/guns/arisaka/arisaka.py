"""arisaka.py : Arisaka Type 38 (item 12) and the Type 97 sniper's rifle, a Type 38 with telescope (item 16), made new from photos 2026-12-28 at real size (1,280 mm; the game's is 217 mm shorter). AR_VARIANT = t38 | t97.
A4, A3, A2(X, Y) = pixels of three photos of one rifle, mjlmilitaria.com SN 486: mjl_sn486/1204 (butt, action), 1203 (action, handguard), 1202 (fore-end, muzzle), 0.2783 mm; the pictures overlap, together they give the 1,280 mm of the books.
Left side 1212, 1213, from above 1205, mjl_sn364/0358, mjl_5637/5641; sight and rear end: Commons (rear_sight_top.jpg, rear_view.jpg, action.jpg). Type 97: snipercentral.com (type97/sc_arisaka1-3.jpg): 1.178 mm per pixel in arisaka1.
scope_mounted.jpg and side_12mb.jpg (Commons) look like a modern copy with a modern telescope: not used.
No dust cover: all the rifles on the photos have lost theirs (soldiers took them off, they rattle).
Millimetres, x right, y up, z to the muzzle: the game's rifle turned about (its muzzle points to -z, its right is -x: _fpv). Bolt turns about y = 72.5, trigger at z = 124, butt at -217 as in the game; the muzzle is 223 mm further forward.
Sleeve, safety knob and extractor slide with the bolt but do not turn: they are the game's part `kulka` (a bullet); all five rounds are `ammo`, the empty case `nabojnice` lies hidden in the butt until a shot.
Sights: notch and post both 21.6 above the bore (real 22 and 21), so that the line of sight is level."""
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
from cast import Script, across, along, ccw, circ, round_poly, tube, turn_x, turn_z, vertical
from outline import body, pts, soft
from solids import arch, box, capsule, curve, oval, side

VAR = os.environ.get("AR_VARIANT", "t38")
assert VAR in ("t38", "t97")
T97 = VAR == "t97"
TAG = "ar_" + VAR
ROOT = "w_s_arisaka" if T97 else "w_arisaka"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.6, "fsight": 1.8, "receiver": 1.35, "stop": 1.1, "knob": 1.7, "sleeve": 1.3, "extractor": 1.1, "bolt": 1.1, "handle": 1.25, "trigger": .8, "guard": .6, "bands": .7, "nose": .7, "barrel": .5, "wood_stock": .5, "wood_hguard": .7,
         "bplate": .22, "swivel": .4, "rod": .4, "case": .8, "case_stack": .55, "bullet_stack": .55, "clip": .7, "screw": .9, "scope": 1.2, "mount": 1.0, "lens": .8}
GAIN = (1.1, 1.7 if T97 else 1.88)
CREASE = {"wood_stock": 32, "wood_hguard": 32}

AX = 72.5
SIGHT = AX + 21.6
U = .2783
B0 = -217.0                                                              # the butt
A4 = lambda q: (B0 + (q[0] - 70) * .27473, AX + (292 - q[1]) * .27473)
A3 = lambda q: (B0 + (q[0] + 989) * U, AX + (447 - (q[0] - 750) * .0019 - q[1]) * U)
A2 = lambda q: (B0 + (2787 + (q[0] - 73) / .985) * U, AX + (486 - (q[0] - 73) * .00476 - q[1]) * .2825)
Z4, Z3, Z2 = (lambda X: A4((X, 0))[0]), (lambda X: A3((X, 0))[0]), (lambda X: A2((X, 0))[0])
O.setup(A4, Z4, lambda y, x=1310: A4((x, y))[1])

MUZ = Z2(1858)
FACE = 265.0                                                             # bolt face, closed
TRAVEL = 101.6
AHEAD = 100.0                                                            # mm the rifle lies further forward when aimed than the game's
UP = 21.5                                                                # degrees the straight handle points up when closed
OPEN = 68.5                                                              # degrees it is raised: then it stands upright in the gap of the bridge
ZH = 140.8                                                               # the handle
KNOBS = {"t38": (53 * math.cos(math.radians(UP)), AX + 53 * math.sin(math.radians(UP)), ZH), "t97": (46.0, AX - 17.0, 138.0)}
KNOB = KNOBS[VAR]
WOOD, WOOD2 = 1.0, 6.8                                                   # upper edge of the stock above the bore: beside the action, beside the barrel
ZW = 276.6                                                               # where it steps up

ST_T = curve([A4(q) for q in ((80, 407), (100, 400.5), (140, 399), (260, 393.4), (380, 388), (500, 383), (620, 377.4), (740, 372.4), (790, 371.4), (815, 373.4), (840, 377.6), (865, 383), (890, 388), (915, 391), (940, 391), (965, 388), (1000, 379), (1040, 365), (1100, 346), (1160, 325), (1200, 309), (1235, 298), (1262, 291))] + [(z, AX + WOOD) for z in (115, 130, 200, ZW - 1)] + [(z, AX + WOOD2) for z in (ZW + .2, 300, 400, 520, 648)])
ST_B = curve([A4(q) for q in ((80, 847), (110, 847.6), (140, 842), (200, 824.6), (320, 784), (440, 742), (560, 701), (640, 674), (700, 653), (740, 638), (790, 622), (830, 614), (880, 611.6), (930, 612.6), (965, 614), (990, 612.4), (1004, 606), (1016, 594), (1034, 574), (1060, 549), (1100, 519), (1130, 506), (1160, 498), (1200, 492), (1240, 487), (1330, 484), (1460, 479.6), (1600, 471), (1760, 460.6))] + [A3(q) for q in ((730, 614), (850, 608.6), (970, 602.4), (1210, 594), (1450, 587), (1690, 581), (1900, 575))] + [A2(q) for q in ((250, 601), (345, 597))])
ST_W = curve([(-217, 19.4), (-212, 20.4), (-200, 21.0), (-120, 21.6), (-40, 21.4), (10, 20.6), (45, 20.2), (70, 20.8), (95, 22.2), (125, 23.4), (200, 23.6), (276, 23.2), (330, 21.6), (400, 20.6), (520, 19.9), (654, 18.8)])
F_T = curve([(640, AX + 6.0), (800, AX + 5.6), (960, AX + 4.6)])        # fore-end before the band
F_B = curve([A2(q) for q in ((410, 585), (490, 583), (730, 581), (1030, 578), (1210, 575), (1450, 570.4))])
F_W = curve([(640, 16.6), (800, 16.0), (960, 15.0)])
SEAM = AX + WOOD2 - .3
HG_T = curve([A3(q) for q in ((1215, 392), (1240, 387), (1300, 385), (1322, 384), (1328, 381), (1345, 380))] + [A3((1700, 385.6))] + [A2(q) for q in ((250, 424.4), (415, 431), (424, 434), (440, 437), (452, 444), (458, 451))])
BAND, NOSE = (Z2(365), Z2(412)), (Z2(1460), Z2(1543))


def _flip(p, n):
    """From the script's axes to the game's: turned half round about the vertical."""
    p, n = np.array(p, float), np.array(n, float)
    return p * (-1, 1, -1), n * (-1, 1, -1)


def _same(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_flip, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "kulka": ["sleeve", "knob", "extractor"], "cock": ["trigger"], "ramecek": ["clip"], "ammo": ["case_stack", "bullet_stack"], "nabojnice": ["case"]}),
          "world": (_same, {ROOT: None})}


# --------------------------------------------------------------------------- wood

def raised(z):
    """Along the action the section is made as high as beside the barrel and then cut down (stock), so that its sides run on without a step."""
    t = min(max((z - 97) / 30, 0), 1)
    return ST_T(z) + ((WOOD2 - WOOD) * t * t * (3 - 2 * t) if z < ZW else 0)


def sec(z, n=44, k=0.0):
    """Section of the stock: egg-shaped at the butt, flat on top with straight sides along the action, round below."""
    t = min(max((z - 90) / 45, 0), 1)
    return oval(raised(z) + k, ST_B(z) - k, ST_W(z) + k, n, 2.35 + t * 4.4, .10 * (1 - t), 2.4)


def fore(z, k=0.0, n=40):
    return oval(F_T(z) - k, F_B(z) + k, F_W(z) - k, n, 6, 0, 2.3)


def over(yt, ys, w, n=24, e=2.2):
    """Handguard: flat below, arched on top."""
    return [(w * math.copysign(abs(math.cos(math.pi * j / n)) ** (2 / e), math.cos(math.pi * j / n)), ys + (yt - ys) * abs(math.sin(math.pi * j / n)) ** (2 / e)) for j in range(n + 1)]


def inlay(P, name, zs, w, up, low=True, n=11):
    """Steel let into the stock, following its surface: zs [(z, half width)], up mm proud."""
    R = []
    for z, w_ in zs:
        q = sorted((x, y) for x, y in sec(z, 200) if (y < (raised(z) + ST_B(z)) / 2) == low)
        x = np.linspace(-w_, w_, n); y = np.interp(x, *zip(*q)) + (-up if low else up)
        a = [(float(u), float(v)) for u, v in zip(x, y)]
        h = float(y.max() + 9 if low else y.min() - 9)
        R.append((z, a + [(w_, h), (-w_, h)]))
    return along(R)


def channel(q, n=17, top=130.0):
    """Cutter for a round thing let in from above: [(z, radius)], half round below the bore, open above."""
    return along([(z, [(-w, top)] + [(-w * math.cos(t), AX - w * math.sin(t)) for t in np.linspace(0, math.pi, n)] + [(w, top)]) for z, w in q])


GROOVE = (Z3(868), Z3(1600), AX - 2.6, 16.4)
SWIVEL = (Z4(640), Z4(772))


def stock(P):
    S = [B0 + .2, -215.6, -213.4, -210, -205, -195, -170, -120, -70, -30, -16, -8, 0, 8, 16, 24, 32, 38, 42, 46, 50, 56, 64, 74, 84, 96, 104, 110, 118, 130, 145, 160, 200, 240, 275, 290, 310, 330, 370, 430, 500, 580, BAND[0] + 6]
    cuts = [across([(-60, q := [(97.5, 130)] + [(z, ST_T(z)) for z in (97.5, 100, 103, 106, 110.5, 115, 130)] + [(ZW, AX + WOOD), (ZW, 130)]), (60, q)]), box(110, 293.6, -16.9, 16.9, AX - 14, 130), channel([(109, 17.1), (293, 17.1)], 25), channel([(61, 16.0), (111, 16.0)], 23),
            channel([(291, 14.8), (322, 14.8)], 21), channel([(320, 11.9), (670, 10.1)]),
            across([(-11.0, q := [(163, AX), (163, 0), (249, 0), (249, AX)]), (11.0, q)]), turn_x([(14, 8.6), (45, 8.6)], 28, 269.4, AX + 3.4), box(261.4, 276.6, 14, 45, AX + 4, 130),                    # the scoop beside the ring
            box(132.6, 148.8, 10, 45, AX - (3.2 if T97 else 1.6), 130)]                       # the handle's notch
    if T97: cuts.append(box(171, 241.6, -45, -15, AX - 6.6, 130))
    for s in (-1, 1):
        g = lambda r, d: capsule(GROOVE[0] + d, GROOVE[1] - d, GROOVE[2], r, 8); w0, w1 = ST_W(GROOVE[0]), ST_W(GROOVE[1])
        cuts.append(across(sorted([(s * (w1 - 4.0), g(10.4, 1.4)), (s * (w1 - 1.6), g(14.4, .5)), (s * (w0 + 3), g(17.6, 0))])))
    P.part("wood_stock", along([(z, sec(z)) for z in S]), *cuts)
    # butt plate: flat sheet with a tongue over the heel
    P.part("bplate", along([(z, sec(z, 44, k)) for z, k in ((B0, -1.2), (B0 + .5, -.1), (B0 + 1.2, .2), (B0 + 2.7, .2), (B0 + 3.0, 0))])); P.part("bplate", inlay(P, "bplate", [(B0 + 2, 6.6), (Z4(94), 6.6), (Z4(98), 5.0), (Z4(100), 2.4)], 6, .5, False))
    for y in (AX - 55, AX - 125): P.part("screw", along([(B0 - .5, circ(0, y, 3.4, 18)), (B0 - .1, circ(0, y, 4.4, 18)), (B0 + 6, circ(0, y, 4.4, 18))]), box(B0 - 6, B0 + .1, -7, 7, y - .6, y + .6))
    # swivel below the butt
    a, b = SWIVEL; P.part("swivel", inlay(P, "swivel", [(a, 2.6), (a + 3, 5.4), (b - 3, 5.4), (b, 2.6)], 6, 1.6)); zc = a + 14; yc = ST_B(zc)
    for z in (a + 28, b - 7): P.part("screw", vertical([(ST_B(z) - 2.0, circ(0, z, 2.6, 16)), (ST_B(z) + 1, circ(0, z, 3.0, 16))]))
    P.part("swivel", turn_x([(-5.4, 3.0), (5.4, 3.0)], 16, zc + 3, yc - 3.2)); loop(P, zc - 1, yc - 3.4, 8.0, 11.5, 1.9)
    # fore-end before the band
    P.part("wood_stock", along([(z, fore(z)) for z in (BAND[1] - 5, 700, 760, 840, 920, NOSE[0] - .4)] + [(NOSE[0] + .2, fore(NOSE[0], 1.8)), (NOSE[0] + 5, fore(NOSE[0], 1.8))]), channel([(640, 10.0), (980, 8.2)]), *[across([(F_W(z_) - 2.0, q := capsule(Z2(413), Z2(622), A2((500, 504))[1] - .4, 3.6, 6)), (40, q)]) for z_ in (700,)], turn_z([(850, 3.7), (980, 3.7)], 20, 0, ROD))
    P.part("bands", body(capsule(Z2(410), Z2(620), A2((500, 504))[1] - .4, 2.6, 6), F_W(700) - 3.2, F_W(700) - .1, .3))
    # handguard: from the sight to just before the band, cut out for the leaf
    h = lambda z, w=None: (z, over(HG_T(z), SEAM, (ST_W(z) if z < BAND[1] - 4 else F_W(z)) - .5 if w is None else w, 28)); e = turn_z([(380, 11.2), (690, 9.6)], 30, 0, AX)
    P.part("wood_hguard", along([h(Z3(1215), 18.6), h(Z3(1219), 19.6), h(Z3(1232)), h(Z3(1300)), h(Z3(1322)), h(Z3(1329)), h(Z3(1346)), h(480), h(560), h(BAND[0] - .3), h(BAND[0] + .4, 16.6), h(BAND[0] + 7, 16.6)]), e, box(380, 424.6, -13.6, 13.6, AX, 130))
    P.part("wood_hguard", along([h(BAND[1] - 7, 16.6), h(Z2(424), 16.6), h(Z2(440), 16.2), h(Z2(452), 14.8), h(Z2(457), 13.2)]), e)
    P.part("inner", turn_z([(424, 10.8), (655, 9.9)], 20, 0, AX))


ROD = AX - 16.0


def loop(P, zc, yt, a, h, r=1.7):
    """Sling loop hanging from (zc, yt): a wide loop of wire, a = half its length, h its height."""
    c = min(4.0, h / 2 - 1.0); g = lambda u, v: [(0, yt - h / 2 + v * (h / 2 - c) + v * c * math.sin(t), zc + u * (a - c) + u * c * math.cos(t)) for t in np.linspace(0, math.pi / 2, 5)]
    P.part("swivel", tube([(0, yt, zc)] + g(1, 1)[::-1] + g(1, -1) + g(-1, -1)[::-1] + g(-1, 1) + [(0, yt, zc)], r, 10))


# --------------------------------------------------------------------------- action

ZR0, ZR1, ZR2 = 247.0, 287.2, 292.8                                      # ring
ZA0, ZA1 = 147.4, 173.4                                                  # arch of the bridge
ZC0, ZC1 = 110.6, 134.8                                                  # the block behind the handle


def receiver(P):
    hole = turn_z([(60, 9.5), (FACE + 4, 9.5)], 34, 0, AX)
    P.part("receiver", turn_z([(ZR0, 16.3), (ZR0 + .6, 16.8), (ZR1 - .4, 16.8), (ZR1, 16.2)], 60, 0, AX), hole, *[vertical([(AX + 5, circ(x, 262.6, 1.5, 12)), (AX + 30, circ(x, 262.6, 1.5, 12))]) for x in (-5.4, 5.4)])
    P.part("receiver", turn_z([(ZR1 - .6, 15.9), (ZR2 - .5, 15.9), (ZR2, 15.4)], 56, 0, AX)); P.part("barrel", turn_z([(ZR2 - .5, 14.0), (ZR2 + .3, 14.2), (Z3(938), 14.2), (Z3(946), 13.8), (Z3(985), 10.9)], 52, 0, AX))
    P.part("inner", turn_z([(FACE + 3, 9.9), (FACE + 4, 9.9)], 24, 0, AX), turn_z([(FACE - 2, 6.0), (FACE + 8, 6.0)], 22, 0, AX)); P.part("inner", turn_z([(FACE + 3.5, 6.4), (FACE + 18, 6.4)], 18, 0, AX))
    # left wall with the groove of the dust cover, right wall below the wood's edge
    wl = lambda z, h: (z, [(-16.8, AX - 11), (-16.9, AX + 6.8), (-16.2, AX + 7.2), (-16.2, AX + 8.4), (-16.6, AX + 8.8), (-15.8, AX + h - 2.6), (-13.4, AX + h - .3), (-10.6, AX + h), (-8.6, AX + h - 1.4), (-8.2, AX + 4.8), (-9.5, AX), (-9.5, AX - 11)])
    P.part("receiver", along([wl(ZC0, 14.2), wl(ZA0 + 4, 14.2), wl(ZA1 + 3, 15.6), wl(ZA1 + 9, 13.6), wl(ZR0 - 13, 13.4), wl(ZR0 - 5, 15.2), wl(ZR0 + .4, 16.4)]), hole)
    P.part("receiver", box(ZA1 - 1, ZR0 + 1, 9.5, 16.4, AX - 11, AX - 3.4)); P.part("receiver", box(ZC0, 164, -9.8, 9.8, AX - 12.6, AX - 10.4))
    # bridge: whole arch before the handle, a rounded block behind it at the right
    P.part("receiver", along([(z, [(x, AX + (y - AX) * (17.6 - k) / 17.0 if y > AX else y) for x, y in arch(17.0 - k, AX + 17.0 - k, AX - 9, 40)]) for z, k in ((ZA0, .8), (ZA0 + .8, 0), (ZA1 - 1.2, 0), (ZA1, 1.0))]), hole)
    ar = lambda a0, a1, r0, r1, k=0.0, n=14: [((r1 - k) * math.cos(t), AX + (r1 - k) * math.sin(t)) for t in np.linspace(a0, a1 - k * .05, n)] + [((r0 + k * .3) * math.cos(t), AX + (r0 + k * .3) * math.sin(t)) for t in np.linspace(a1 - k * .05, a0, n)]
    P.part("receiver", along([(z, ar(-.62, 1.16, 9.7, 17.0 + d, k)) for z, k, d in ((ZC0, 1.0, 0), (ZC0 + 1.4, 0, 0), (ZC1 - 1.6, 0, .4), (ZC1, 1.2, .4))]))
    # bolt stop at the left: box with its spring plate
    P.part("stop", along([(z, round_poly([(-22.4 + k, AX + 3.4 + k), (-15.4, AX + 3.4 + k), (-15.4, AX + 16.8 - k), (-21.4 + k, AX + 16.8 - k)], [1.0, 0, 0, 1.6], 3)) for z, k in ((ZC0 + .4, .8), (ZC0 + 1.2, 0), (171.0, 0), (171.8, .8))]))
    P.part("stop", body(round_poly([(ZC0 + 2, AX + 5.2), (168, AX + 5.2), (168, AX + 12.8), (ZC0 + 2, AX + 12.8)], [0, 3.6, 3.6, 0], 4), -23.0, -20.4, .3))
    # tang: long, dished for the cocking piece, its screw at the end
    P.part("receiver", inlay(P, "receiver", [(16, 2.0), (18, 5.4), (22, 7.6), (28, 8.4), (60, 8.6), (97, 9.0)], 6, .3, False), turn_z([(58, 15.6), (120, 15.6)], 40, 0, AX), box(56, 114, -2.6, 2.6, AX - 17.6, 130))
    # dark below the rounds
    for s in (-1, 1): P.part("inner", body([(164, AX - 49), (248, AX - 44.4), (248, AX - 9), (164, AX - 9)], *side(s, 10.0, 10.6), 0))
    for z, y in ((164, 49), (248, 44.4)): P.part("inner", box(z - .4, z + .4, -10.6, 10.6, AX - y, AX - 9))
    P.part("inner", body([(164, AX - 49.8), (248, AX - 45), (248, AX - 44.4), (164, AX - 49.2)], -10.6, 10.6, 0))


GUARD = [(1262, 476), (1262, 500), (1266, 525), (1279, 545), (1304, 555), (1342, 559), (1381, 556.6), (1409, 547), (1428, 530), (1437, 509), (1441, 492), (1442, 476)]
TRIG = [(1316, 440), (1366, 440), (1362, 453), (1348, 460), (1334, 467), (1323, 478), (1317.6, 494), (1317, 508), (1320, 522), (1325.6, 534), (1322, 546), (1313, 541), (1305, 526), (1301.4, 508), (1302, 490), (1308, 472)]


def guard(P):
    # tang behind, housing, magazine floor, front tang with its screw: flush with the wood
    P.part("guard", inlay(P, "guard", [(66, 2.4), (69, 6.4), (74, 8.6), (100, 9.2), (Z4(1250), 10.4)], 6, .4)); P.part("guard", inlay(P, "guard", [(Z4(1246), 10.4), (Z4(1450), 11.0), (Z4(1462), 11.6)], 6, .5)); P.part("guard", inlay(P, "guard", [(247.2, 11.0), (270, 10.0), (292, 7.4), (300, 4.4), (303, 1.6)], 6, .4))
    P.part("guard", inlay(P, "guard", [(Z4(1465), 12.2), (Z4(1466.5), 12.8), (Z4(1752), 12.8), (Z4(1757), 12.0)], 6, 1.5)); P.part("screw", vertical([(ST_B(282) - .9, circ(0, 282, 3.4, 18)), (ST_B(282) - .5, circ(0, 282, 4.0, 18)), (ST_B(282) + 2, circ(0, 282, 4.0, 18))]), box(276, 288, -.6, .6, ST_B(282) - 3, ST_B(282) - .3))
    P.part("screw", vertical([(ST_B(Z4(1215)) - .8, circ(0, Z4(1215), 4.0, 18)), (ST_B(Z4(1215)) + 2, circ(0, Z4(1215), 4.0, 18))]))
    out = O.smooth([(1250, 470), (1253, 500), (1257, 527), (1269, 548), (1295, 561), (1340, 567), (1380, 565.6), (1412, 557), (1434, 541), (1447, 517), (1455, 493), (1460, 470)], 3); i = O.smooth([(1276, 470), (1271, 484), (1269, 502), (1275, 524), (1290, 541), (1316, 549.6), (1350, 551), (1384, 547.6), (1408, 537), (1423, 519), (1428, 500), (1425, 484), (1414, 474), (1400, 468)], 3)
    P.part("guard", body(out + [A4((1460, 462)), A4((1250, 462))], -6.0, 6.0, 1.3, 2), across([(-9, q := i + [A4((1400, 452)), A4((1276, 452))]), (9, q)]))
    P.part("screw", turn_x([(-6.3, 1.7), (6.3, 1.7)], 14, *A4((1446, 470)))); P.part("screw", body(O.smooth([(1424, 486), (1416, 500), (1415, 514), (1421, 530), (1431, 520), (1433, 498)], 2), -3.2, 3.2, .8))                              # catch of the magazine floor
    P.part("trigger", body(soft(TRIG, .4, 2, 3), -3.5, 3.5, .9, 2))


def turned(e, a):
    """The solid e, made about the axis x = y = 0, turned a degrees up to the right about the bore and put on it."""
    return e + " | rot(%.3f,0,0) | move(0,0,%.3f)" % (-a, AX)


def bolt(P):
    z1 = FACE
    P.part("bolt", turn_z([(112, 9.0), (113, 9.2), (z1 - 14, 9.2), (z1 - 13.4, 8.8), (z1 - 12, 8.8), (z1 - 11.4, 9.2), (z1 - .8, 9.2), (z1, 8.6)], 40, 0, AX), turn_z([(z1 - 2, 6.3), (z1 + 2, 6.3)], 24, 0, AX), turn_z([(z1 - 6, 1.0), (z1 + 2, 1.0)], 10, 0, AX))
    for s in (-1, 1): P.part("bolt", body(round_poly([(z1 - 12, AX + s * 6), (z1 - .4, AX + s * 6), (z1 - .4, AX + s * 13.4), (z1 - 12, AX + s * 13.4)], [0, 0, .8, .8], 3), -4.8, 4.8, .8))
    P.part("bolt", body(round_poly([(234.4, AX + 7), (244.8, AX + 7), (244.8, AX + 12.8), (234.4, AX + 12.8)], [0, 0, .8, .8], 3), -4.6, 4.6, .7), box(237, 242, -2, 2, AX + 11, AX + 20))
    el = lambda x, y, ry, rz, e=2.0, z=ZH: (x, [(z + rz * math.copysign(abs(math.cos(t)) ** (2 / e), math.cos(t)), y + ry * math.copysign(abs(math.sin(t)) ** (2 / e), math.sin(t))) for t in np.linspace(0, 2 * math.pi, 29)[:-1]])
    egg = lambda u0, a, b, n=15: [(u0 + a * math.sin(t), max(b * math.cos(t) * (1 - .10 * math.sin(t) * -1), .7)) for t in np.radians(np.linspace(-72, 86, n))]
    if T97:                                                              # turned down
        P.part("handle", turned(across([el(6, 0, 5.4, 6.0, 4), el(14.6, 0, 5.2, 5.9, 4), el(17.6, 0, 4.9, 5.5, 3)]), UP))
        import cast
        q = [(p * math.cos(math.radians(UP)), AX + p * math.sin(math.radians(UP))) for p in (15.5, 20.5)] + [(24.8, AX + 7.4), (29.6, AX + 4.4), (34.0, AX - 1.2), (39.0, AX - 8.4)]
        P.part("handle", tube([(x, y, ZH - max(0, x - 24) * .12) for x, y in cast.smooth(q, 4)], 4.5, 18))
        d = np.array([39.0 - 34.0, -7.2]); ang = math.degrees(math.atan2(d[1], d[0]))
        c = np.array(KNOB[:2]) - (0, AX); r_ = float(np.hypot(*c)); a0 = math.degrees(math.atan2(c[1], c[0]))
        P.part("handle", across([(u, circ(0, 0, r, 26)) for u, r in egg(0, 12.6, 9.4)]) + " | rot(%.3f,0,0) | move(%.3f,%.3f,%.3f)" % (-ang, KNOB[2], -KNOB[0], KNOB[1]))
    else:
        P.part("handle", turned(across([el(6, 0, 5.4, 6.4, 4), el(14.6, 0, 5.2, 6.3, 4), el(17.2, 0, 4.7, 5.6, 3), el(20.5, 0, 4.0, 4.6, 2.2), el(27, 0, 3.8, 4.1), el(35, 0, 3.9, 4.0), el(43, 0, 4.8, 4.9)]), UP))
        P.part("handle", turned(across([(u, circ(ZH, 0, r, 28)) for u, r in egg(53, 12.8, 9.6)]), UP))


def sleeve(P):
    """Bolt sleeve, safety knob, extractor: they slide with the bolt but do not turn."""
    P.part("sleeve", turn_z([(101.6, 12.4), (102, 13.0), (112.0, 13.0), (113.0, 12.0)], 44, 0, AX)); P.part("sleeve", turn_z([(112, 9.0), (130, 9.0)], 30, 0, AX), box(100, 200, -20, 20, AX - 3, 130))
    r = lambda t, k: 15.2 - k + 1.7 * math.exp(-(((t - 2.35 + math.pi) % (2 * math.pi) - math.pi) / .24) ** 2) - 1.5 * math.exp(-(((t - 1.88 + math.pi) % (2 * math.pi) - math.pi) / .14) ** 2)
    kn = lambda k, d: [((r(t, k) - (d if j % 2 else 0)) * math.cos(t), AX + (r(t, k) - (d if j % 2 else 0)) * math.sin(t)) for j in range(96) for t in (2 * math.pi * j / 96,)]
    P.part("knob", along([(88.0, kn(1.5, 0)), (89.2, kn(.3, 0)), (89.9, kn(0, .35)), (100.6, kn(0, .35)), (101.4, kn(.5, 0)), (102.2, kn(1.6, 0))])); P.part("knob", turn_z([(87.0, 9.0), (87.5, 12.4), (88.4, 14.0)], 40, 0, AX), turn_z([(80, 2.6), (88.0, 2.0)], 20, 0, AX))
    P.part("sleeve", body(round_poly([(96, AX - 12), (96, AX - 17.0), (101, AX - 17.4), (112, AX - 11)], [0, 1, 1, 0], 2), -2.2, 2.2, .3))      # the cocking piece's nose in the tang
    ar = lambda r0, r1, a, n=9, m=-.10: [(r1 * math.cos(t), AX + r1 * math.sin(t)) for t in np.linspace(m - a, m + a, n)] + [(r0 * math.cos(t), AX + r0 * math.sin(t)) for t in np.linspace(m + a, m - a, n)]
    P.part("extractor", along([(z, ar(9.25, b, c)) for z, b, c in ((178, 10.4, .22), (180, 11.4, .26), (212, 11.6, .27), (222, 11.8, .40), (228, 12.0, .46), (FACE - 5, 12.0, .46), (FACE + 1.2, 11.4, .42))]))
    P.part("bolt", turn_z([(225.6, 9.2), (226, 9.7), (232.6, 9.7), (233, 9.2)], 40, 0, AX))


TOP, ZR = AX - 10.0, 166.6                                               # the uppermost round in the magazine, the rounds' rear end
PITCH, STAG = 8.2, 4.25                                                  # they stand in zigzag


def cartridge(P, x, y, z0, a, b, n=20):
    """6.5 x 50 SR: case and bullet as parts a and b (None: the case is empty)."""
    P.part(a, turn_z([(z0, 5.5), (z0 + .3, 5.93), (z0 + 1.1, 5.93), (z0 + 1.4, 5.0), (z0 + 2.8, 5.0), (z0 + 3.6, 5.72), (z0 + 38.4, 5.4), (z0 + 43.0, 3.75), (z0 + 50.4, 3.68)], n, x, y), turn_z([(z0 - 1, 2.6), (z0 + .25, 2.6)], 12, x, y), *([turn_z([(z0 + 20, 3.3), (z0 + 52, 3.3)], 14, x, y)] if b is None else []))
    if b: P.part(b, turn_z([(z0 + 47, 3.35), (z0 + 56, 3.35), (z0 + 62, 3.0), (z0 + 68, 2.1), (z0 + 73, 1.2), (z0 + 75.6, .6), (z0 + 76, .3)], n - 4, x, y))


def rounds(P):
    for i in range(5): cartridge(P, STAG * (1 if i % 2 == 0 else -1), TOP - PITCH * i, ZR, "case_stack", "bullet_stack", 20 if i == 0 else 16)
    cartridge(P, 0, TOP, ZR, "case", None, 24)
    c = TOP - PITCH * 2; h = 23.4; w = STAG + 6.6                         # the clip: a strip of sheet round the rims
    P.part("clip", vertical([(c - h, q := round_poly([(-w, ZR + 3.6), (-w, ZR - 1.5), (w, ZR - 1.5), (w, ZR + 3.6), (w - 1.4, ZR + 3.6), (w - 1.4, ZR + 2.2), (w - .8, ZR + 2.2), (w - .8, ZR - .7), (-w + .8, ZR - .7), (-w + .8, ZR + 2.2), (-w + 1.4, ZR + 2.2), (-w + 1.4, ZR + 3.6)], [.4, .8, .8, .4, 0, 0, 0, 0, 0, 0, 0, 0], 2)), (c + h, q)]))


# --------------------------------------------------------------------------- barrel, bands, sights

def front(P):
    P.part("barrel", turn_z([(Z3(980), 10.9), (420, 10.3), (668, 9.1), (960, 7.5), (MUZ - 2, 7.1), (MUZ - .8, 6.8), (MUZ, 5.4)], 40, 0, AX), turn_z([(MUZ - 40, 3.4), (MUZ - 1.6, 3.4), (MUZ + 1, 4.8)], 24, 0, AX))
    # band, slanting forward below, with the sling loop
    z0, z1 = BAND; w = ST_W(645) + 1.4; yt, yb = A2((390, 427))[1], ST_B(645) - 1.6; ring = lambda k: oval(yt - k, yb + k, w - k, 52, 2.7, 0, 2.4)
    P.part("bands", along([(z0, ring(1.0)), (z0 + .7, ring(0)), (z1 - .7, ring(0)), (z1, ring(1.0))]), turn_z([(600, 9.7), (700, 9.7)], 30, 0, AX))
    P.part("bands", body(round_poly([(z0 + 2, yb + 3), (z0 + 3, yb - 4.4), (z1 - 1, yb - 4.4), (z1, yb + 3)], [0, 3, 3, 0], 3), -5.4, 5.4, .8)); zc = (z0 + z1) / 2 + .6; P.part("screw", turn_x([(-6.8, 2.2), (-6.4, 2.8), (6.4, 2.8), (6.8, 2.2)], 18, zc, yb - 1.6)); loop(P, zc - 3, yb - 3.6, 9.4, 11.0, 1.8)
    # nose cap with the bayonet's rail
    z0, z1 = NOSE; w = 16.0; yt, yb = A2((1500, 444.6))[1], F_B(955) - 1.0
    bore_ = turn_z([(900, 7.7), (1000, 7.7)], 30, 0, AX); rod_ = turn_z([(z1 - 6, 3.7), (z1 + 5, 3.7)], 20, 0, ROD); cap = lambda k: oval(AX + 6.6 - k, yb + k, w - k, 48, 4.6, 0, 2.5)
    P.part("nose", along([(z0, cap(.9)), (z0 + .7, cap(0)), (z1 - 1.2, cap(0)), (z1, cap(1.3))]), bore_, rod_)
    P.part("nose", turn_z([(z0, yt - AX - .9), (z0 + .7, yt - AX), (z1 - 1.2, yt - AX), (z1, yt - AX - 1.2)], 44, 0, AX), bore_)
    a, b = Z2(1477), Z2(1538); P.part("nose", body(round_poly([(a + 2, yb + 3), (a + 2, yb - 3.4), (b - 1, yb - 3.4), (b - 1, yb + 3)], [0, 0, 0, 0], 2), -3.2, 3.2, .3)); P.part("nose", body(round_poly([(a, yb - 2.8), (b, yb - 2.8), (b, yb - 7.0), (a, yb - 7.0)], [.5, .5, 1.6, 1.6], 3), -5.6, 5.6, .9))
    P.part("screw", turn_x([(-16.3, 1.9), (-15.9, 2.5), (15.9, 2.5), (16.3, 1.9)], 18, Z2(1500), AX - 12))
    r = lambda X, q: (Z2(X), circ(0, ROD, q, 18))
    P.part("rod", along([r(1440, 3.3), r(1578, 3.3), r(1582, 2.4), r(1690, 2.4), r(1693, 3.3), r(1694, 3.5), r(1794, 3.5), r(1798, 2.9)]), box(Z2(1716), Z2(1772), -.9, .9, ROD - 9, ROD + 9))


def rear_sight(P):
    y0 = AX + 14.6; yl = AX + 18.2                                       # top of the base, of the leaf
    z = Z3
    # sleeve round the barrel with its flat bed, the standing block at the rear with the leaf's hinge
    P.part("sbase", turn_z([(z(1012), 11.6), (z(1014), 12.4), (z(1236), 12.0)], 44, 0, AX), box(z(1000), z(1300), -20, 20, y0 - 2.6, 130)); P.part("sbase", body([(z(1016), AX + 7), (z(1016), y0 - 1.0), (z(1090), y0 - 1.0), (z(1104), y0), (z(1236), y0), (z(1236), AX + 7)], -9.6, 9.6, .5), turn_z([(300, 10.9), (440, 10.4)], 36, 0, AX))
    P.part("rsight", body(round_poly([(z(984), AX + 6), (z(985), AX + 16.4), (z(1000), AX + 17.6), (z(1018), AX + 17.6), (z(1020), AX + 6)], [0, 1.6, 1.2, .6, 0], 3), -12.6, 12.6, .7), turn_z([(300, 10.6), (440, 10.6)], 40, 0, AX), body([(z(1002), AX + 15.0), (z(1030), AX + 15.0), (z(1030), 130), (z(1002), 130)], -9.4, 9.4, 0))
    P.part("rsight", turn_x([(-13.2, 1.7), (-12.8, 2.2), (12.8, 2.2), (13.2, 1.7)], 18, z(1008), AX + 14.8))
    # the leaf lies forward: at its hinge the upright plate with the notch
    zn = z(1012); notch = along([(zn - 6, q := [(-.16, SIGHT - 2.5), (.16, SIGHT - 2.5), (2.7, SIGHT + .8), (-2.7, SIGHT + .8)]), (zn + 8, q)])
    P.part("rsight", body(round_poly([(zn - 1.6, AX + 15.4), (zn + 2.6, AX + 15.4), (zn + 2.4, SIGHT - .1), (zn - .9, SIGHT - .1)], [.3, 0, .5, .3], 2), -9.2, 9.2, .3), notch, *[body([(zn - 4, SIGHT - 1.7), (zn + 6, SIGHT - 1.7), (zn + 6, 130), (zn - 4, 130)], *side(s, 6.4, 14), 0) for s in (-1, 1)])
    a, b = z(1018), z(1310)
    P.part("rsight", body(round_poly([(a, yl - 3.3), (b, yl - 3.3), (b, yl), (a, yl)], .4, 2), -12.4, 12.4, .3), vertical([(0, q := round_poly([(-4.7, z(1062)), (4.7, z(1062)), (4.7, z(1212)), (-4.7, z(1212))], .8, 2)), (130, q)]), vertical([(0, q := round_poly([(-4.7, z(1222)), (4.7, z(1222)), (4.7, z(1240)), (-4.7, z(1240))], .8, 2)), (130, q)]))
    # slide at its far end, low in the middle so that it does not stand before the post
    a, b = z(1262), z(1306)
    P.part("rsight", body(round_poly([(a, yl - 4.4), (b, yl - 4.4), (b, yl + 1.8), (a, yl + 1.8)], .7, 2), -15.4, 15.4, .6), body([(a - 2, yl - 3.4), (b + 2, yl - 3.4), (b + 2, yl + .02), (a - 2, yl + .02)], -12.5, 12.5, 0), body([(a - 3, yl + .6), (b + 3, yl + .6), (b + 3, 130), (a - 3, 130)], -7.4, 7.4, 0), vertical([(0, q := round_poly([(-4.7, a + 3), (0, a + 5.2), (4.7, a + 3), (4.7, b - 2.4), (-4.7, b - 2.4)], .4, 2)), (130, q)]))
    P.part("rsight", across([(15.0, circ((a + b) / 2, yl - 1.2, 2.8, 18)), (17.0, circ((a + b) / 2, yl - 1.2, 2.8, 18)), (17.4, circ((a + b) / 2, yl - 1.2, 2.3, 18))]))


def front_sight(P):
    a, b = Z2(1715), Z2(1759.6); zc = (a + b) / 2
    P.part("fsight", turn_z([(a, 7.6), (a + .6, 8.3), (b - .6, 8.3), (b, 7.6)], 40, 0, AX)); P.part("fsight", body(round_poly([(a + .4, AX + 5), (a + 1, AX + 12.2), (b - 1, AX + 12.2), (b - .4, AX + 5)], [0, .8, .8, 0], 2), -5.6, 5.6, .7))
    for s in (-1, 1):                                                    # ears: leaning out, with a window
        w = lambda x0, x1, y: [(s * x0, y), (s * x1, y)]
        q = [(4.4, AX + 10), (5.7, AX + 10), (8.4, AX + 21.6), (7.9, AX + 23.6), (6.9, AX + 23.6)]
        P.part("fsight", along([(z, ccw([(s * x, y) for x, y in SH.inset(ccw(q), k)])) for z, k in ((a + .8, .3), (a + 1.2, 0), (b - 1.2, 0), (b - .8, .3))]), across(sorted([(s * 1, p := capsule(zc - 3.6, zc + 3.6, AX + 20.4, 2.8, 5)), (s * 14, p)])))
    P.part("fsight", body(round_poly([(zc - 4.6, AX + 11), (zc + 4.6, AX + 11), (zc + 1.0, SIGHT), (zc - 1.0, SIGHT)], [0, 0, .3, .2], 2), -.95, .95, .15))


# --------------------------------------------------------------------------- telescope of the Type 97: beside the receiver, so that the clip can go in

FWD = float(os.environ.get("AR_FWD", "0"))
SX = lambda x: 87.5 + (x - 307) * 1.178 + FWD                            # column of snipercentral's side view
SC = (-23.4, AX + 28.0)


def telescope(P):
    t = lambda name, q, *cut, n=40: P.part(name, turn_z([(SX(x), r) for x, r in q], n, *SC), *cut)
    kn = lambda r, d, m: [(SC[0] + (r - (d if j % 2 else 0)) * math.cos(math.pi * j / m), SC[1] + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / m)) for j in range(2 * m)]
    t("scope", [(259.5, 17.6), (260.1, 18.0), (262, 17.8), (268, 15.0), (274, 13.0), (279.6, 12.2), (281, 12.2)], turn_z([(SX(258), 17.4), (SX(262), 16.4), (SX(268), 13.4), (SX(276), 11.0)], 36, *SC))
    P.part("scope", along([(SX(280), kn(14.6, 0, 40)), (SX(280.7), kn(15.4, .4, 40)), (SX(291), kn(15.4, .4, 40)), (SX(291.8), kn(14.6, 0, 40))]), turn_z([(SX(270), 11.0), (SX(284), 11.0)], 30, *SC))
    t("scope", [(291, 13.2), (292, 13.6), (300, 12.4), (323.4, 12.2), (324, 11.6), (325, 10.4), (376, 10.4), (377, 11.4), (378, 11.9), (427.2, 11.9), (428, 11.3)], turn_z([(SX(422), 10.6), (SX(430), 10.8)], 32, *SC))
    t("lens", [(277, 11.2), (278, 11.2)], n=28); t("lens", [(422.4, 10.9), (423.2, 10.9)], n=28)
    for x in (356, 380): P.part("screw", turn_z([(0, 0.01), (1, .01)], 3, 0, -500)) if 0 else None
    # mount: a saddle under the tube that comes down outside the left wall
    z0, z1 = 174.0 + FWD * 0, 240.0; tu = turn_z([(100, 11.8), (260, 11.8)], 40, *SC); X, Y = SC
    s = lambda k: round_poly([(-25.6 + k, AX - 5.8 + k), (-17.1, AX - 5.8 + k), (-17.1, AX + 14.6), (-13.8, AX + 17.6), (-13.8 - k, Y - 4), (X, Y - 4), (-31.0 + k, Y - 4), (-29.0 + k, AX + 13.4), (-25.6 + k, AX + 10.8)], [1.2, 0, 1.0, 1.0, 0, 0, 0, 2.0, 2.0], 3)
    P.part("mount", along([(z, s(k)) for z, k in ((z0, .9), (z0 + .9, 0), (z1 - .9, 0), (z1, .9))]), tu, turn_z([(z0 - 3, 17.0), (z1 + 3, 17.0)], 60, 0, AX), across([(-60, q := [(z0 - 1, AX + 12), (z0 + 13, AX + 12), (z0 + 6, Y), (z0 - 1, Y)]), (-10, q)]))
    for z, y, r, h in ((z0 + 10, AX - .6, 7.4, 6.4), (z0 + 27, AX + 1.4, 4.8, 5.0)):                                 # the two locking levers with their knurled heads
        k_ = lambda r, d: [(z + (r - (d if j % 2 else 0)) * math.cos(math.pi * j / 28), y + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / 28)) for j in range(56)]
        P.part("mount", turn_x([(-28, r * .62), (-24, r * .62)], 20, z, y)); P.part("mount", across([(-26.6 - h, k_(r * .88, 0)), (-26.2 - h, k_(r, .4)), (-27.2, k_(r, .4)), (-26.8, k_(r * .9, 0))]))
    for z, y in ((z0 + 17, AX + 7.4), (z1 - 8, AX + 6.4), (z1 - 8, AX + .8)): P.part("screw", turn_x([(-27.0, 1.8), (-26.6, 2.3), (-24, 2.3)], 16, z, y))


# --------------------------------------------------------------------------- the carried model: closed simple solids

def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (16, 10, 6, 4)[k]; b_ = .5 if k == 0 else 0; m = (13, 9, 6, 4)[k]
    S = ([B0 + 1, -190, -60, -20, 5, 20, 34, 46, 60, 85, 110, 130, 262, 300, 400, 649], [B0 + 1, -20, 12, 38, 54, 90, 130, 300, 649], [B0 + 1, -15, 34, 58, 125, 300, 649], [B0 + 1, 0, 40, 110, 649])[k]
    s = lambda z: (z, oval(ST_T(z), ST_B(z), ST_W(z), n, 2.4 + 2.2 * min(max((z - 90) / 45, 0), 1), 0, 2.4))
    P.part("wood_stock", along([s(z) for z in S])); P.part("wood_stock", along([(z, fore(z, 0, n)) for z in ((645, NOSE[0] + 3) if k < 3 else (600, NOSE[1]))]))
    h = lambda z, w: (z, over(HG_T(z), SEAM - 2, w, (10, 6, 4, 2)[k]))
    if k < 2: P.part("wood_hguard", along([h(Z3(1216), 19), h(Z3(1234), 19.6), h(Z3(1340), 19.4), h(BAND[0] + 2, 18)])); P.part("wood_hguard", along([h(BAND[1] - 4, 16.4), h(Z2(440), 16), h(Z2(457), 13)]))
    else: P.part("wood_hguard", along([h(Z3(1250), 19), h(Z2(440), 16)]))
    rd = lambda z0, z1, yt, yb, w: along([(z, oval(yt, yb, w, m, 2.5)) for z in (z0, z1)])
    if k < 3: P.part("bands", rd(*BAND, A2((390, 427))[1], ST_B(645) - 1.6, ST_W(645) + 1.3)); P.part("nose", rd(*NOSE, AX + 9.4, F_B(955) - 1, 16))
    P.part("barrel", turn_z([(280, 14.2), (Z3(940), 14.2), (Z3(985), 10.9), (668, 9.1), (MUZ, 7.1)] if k < 2 else [(280, 14), (420, 10), (MUZ, 7.3)], m, 0, AX), *([turn_z([(MUZ - 12, 3.4), (MUZ + 1, 3.4)], 10, 0, AX)] if k == 0 else []))
    P.part("receiver", turn_z([(ZR0, 16.6), (ZR2, 16.6)], (24, 12, 7, 5)[k], 0, AX)); P.part("receiver", along([(z, arch(16.8, AX + 17.3, AX - 8, (14, 8, 5, 4)[k])) for z in ((ZA0, ZA1) if k < 2 else (ZC0, ZA1))]))
    if k < 2:
        P.part("receiver", box(ZC0, ZR0 + 1, -16.6, -8.4, AX - 8, AX + 13.6)); P.part("receiver", box(ZC0, ZC1, 8.4, 16.4, AX - 6, AX + 9)); P.part("stop", box(ZC0, 171.6, -22.8, -15, AX + 3.4, AX + 16.8))
        P.part("bolt", turn_z([(112, 9.1), (ZR0 + 2, 9.1)], (16, 8)[k], 0, AX)); P.part("extractor", box(178, ZR0 + 1, 6, 11.6, AX - 4, AX + 2.6))
        P.part("sleeve", turn_z([(100, 12.6), (113, 12.6)], (16, 8)[k], 0, AX))
    P.part("knob", turn_z([(87.4, 13.4), (88.6, 15.2), (101, 15.2), (101.8, 14)] if k == 0 else [(87.6, 14.8), (101.6, 14.8)], (20, 10, 6, 4)[k], 0, AX))
    if k < 3:
        c = (12, 7, 4)[k]; kx, ky, kz = KNOB
        if T97: P.part("handle", tube([(q[0], q[1], ZH - max(0, q[0] - 24) * .1) for q in ([(8, AX + 3.2), (20, AX + 7.6), (28, AX + 5.6), (34, AX - 1), (kx - 3, ky + 5)] if k < 2 else [(8, AX + 4), (24, AX + 7), (kx - 3, ky + 5)])], 4.6, (8, 6, 4)[k])); a = -55.0
        else: P.part("handle", turned(across([(8, circ(ZH, 0, 6.0, c, .5, 4.8)), (17, circ(ZH, 0, 5.2, c)), (22, circ(ZH, 0, 4.1, c)), (44, circ(ZH, 0, 4.6, c))] if k < 2 else [(8, circ(ZH, 0, 5, c)), (44, circ(ZH, 0, 4.4, c))]), UP)); a = UP
        P.part("handle", across([(12.4 * math.sin(t), circ(0, 0, max(9.6 * math.cos(t), 2), (16, 8, 5)[k])) for t in np.radians(np.linspace(-74, 78, (9, 5, 3)[k]))]) + " | rot(%.3f,0,0) | move(%.3f,%.3f,%.3f)" % (-a, kz, -kx, ky))
        g = [(1250, 468), (1254, 512), (1270, 550), (1300, 564), (1340, 568), (1382, 566), (1420, 553), (1447, 517), (1459, 468)]; i = [(1274, 474), (1270, 505), (1290, 541), (1330, 551), (1384, 548), (1416, 530), (1428, 498), (1412, 474)]
        if k == 2: g, i = [g[0], g[2], g[4], g[6], g[8]], [i[0], i[2], i[4], i[5], i[7]]
        P.part("guard", body(pts(g), -5.8, 5.8, 0), across([(-9, q := [(z, y + (5 if j in (0, len(i) - 1) else 0)) for j, (z, y) in enumerate(pts(i))]), (9, q)]))
        P.part("guard", along([(z, [(-12.6, y), (12.6, y), (12.6, y + 16), (-12.6, y + 16)]) for z, y in ((Z4(1465), ST_B(Z4(1465)) - 1.0), (246, ST_B(246) - 1.0))]))
        P.part("rsight", body([(Z3(985), AX + 8), (Z3(985), AX + 17.4), (Z3(1010), AX + 17.6), (Z3(1011), SIGHT), (Z3(1021), SIGHT), (Z3(1024), AX + 18.2), (Z3(1310), AX + 18.4), (Z3(1310), AX + 14.8), (Z3(1060), AX + 13.8), (Z3(1040), AX + 8)] if k < 2 else [(Z3(985), AX + 8), (Z3(985), AX + 20), (Z3(1310), AX + 18.4), (Z3(1310), AX + 8)], -12.4, 12.4, b_))
        P.part("rod", turn_z([(970, 3.2), (Z2(1580), 3.2), (Z2(1584), 2.4), (Z2(1690), 2.4), (Z2(1693), 3.4), (Z2(1798), 3.4)] if k == 0 else [(970, 3), (Z2(1798), 3)], (8, 5, 4)[k], 0, ROD))
    a, b = Z2(1715), Z2(1759); zc = (a + b) / 2
    if k < 2:
        P.part("fsight", turn_z([(a, 8.2), (b, 8.2)], (16, 8)[k], 0, AX)); P.part("fsight", body([(zc - 5, AX + 7), (zc + 5, AX + 7), (zc + 1.4, SIGHT), (zc - 1.4, SIGHT)], -1.2, 1.2, 0))
        for s_ in (-1, 1): P.part("fsight", along([(z, ccw([(s_ * x, y) for x, y in ((4.0, AX + 7), (6.2, AX + 7), (8.4, AX + 23), (6.9, AX + 23))])) for z in (a + 1, b - 1)]))
        P.part("trigger", body(pts([(1318, 446), (1366, 446), (1334, 467), (1318, 496), (1325, 535), (1321, 546), (1304, 520), (1302, 488)] if k == 0 else [(1318, 446), (1360, 446), (1318, 496), (1324, 545), (1302, 505)]), -3.3, 3.3, 0))
    elif k == 2: P.part("fsight", body([(a, AX + 5), (a + 1, AX + 23), (b - 1, AX + 23), (b, AX + 5)], -5, 5, 0))
    if k == 0:
        P.part("bplate", along([(z, sec(z, 20, .4)) for z in (B0, B0 + 3)])); P.part("nose", body([(Z2(1477), F_B(955) + 2), (Z2(1477), F_B(955) - 7.4), (Z2(1538), F_B(955) - 7.4), (Z2(1538), F_B(955) + 2)], -5.4, 5.4, .8))
        for zc_, yt, a_, h_ in ((SWIVEL[0] + 14, ST_B(SWIVEL[0] + 14) - 2.6, 9.6, 14.0), (BAND[0] + 5, ST_B(645) - 4.6, 11.0, 13.4)):
            P.part("swivel", body([(zc_ - a_, yt), (zc_ + a_, yt), (zc_ + a_ - 1.5, yt - h_), (zc_ - a_ + 1.5, yt - h_)], -1.7, 1.7, 0), across([(-4, q := [(zc_ - a_ + 3.6, yt - 3.4), (zc_ + a_ - 3.6, yt - 3.4), (zc_ + a_ - 4.6, yt - h_ + 3.4), (zc_ - a_ + 4.6, yt - h_ + 3.4)]), (4, q)]))
        P.part("bands", body([(BAND[0] + 2, ST_B(645)), (BAND[0] + 3, ST_B(645) - 6), (BAND[1] - 1, ST_B(645) - 6), (BAND[1], ST_B(645))], -5.2, 5.2, .8))
    if T97:
        P.part("scope", turn_z([(SX(x), r_) for x, r_ in ([(259.5, 17.8), (268, 15), (279, 12.4), (280, 15.2), (291.6, 15.2), (292, 13.2), (323.6, 12.2), (325, 10.4), (376, 10.4), (378, 11.8), (428, 11.8)] if k == 0 else [(259.5, 17.8), (279, 13.4), (300, 13.4), (325, 10.6), (428, 11.8)])], (18, 10, 6, 4)[k], *SC))
        P.part("mount", along([(z, [(-25.4, AX - 5.6), (-15, AX - 5.6), (-14, AX + 18), (-14, SC[1] - 5), (-30, SC[1] - 5), (-28, AX + 13), (-25.4, AX + 10)] if k < 2 else [(-25.4, AX - 5), (-15, AX - 5), (-15, SC[1] - 5), (-28, SC[1] - 5)]) for z in (174, 240)]))
        if k < 2:
            for z, y, r_ in ((184, AX - .6, 7.2), (201, AX + 1.4, 4.7)): P.part("mount", turn_x([(-33, r_), (-25, r_)], (12, 7)[k], z, y))
        if k == 0: P.part("lens", turn_z([(SX(259.5) - .4, 15), (SX(262), 15)], 14, *SC)); P.part("lens", turn_z([(SX(426), 10), (SX(428) + .4, 10)], 14, *SC))
    return P.text()


# --------------------------------------------------------------------------- paint

KANJI = r"C:\Windows\Fonts\msgothic.ttc"


def paint(p, n, ids, names, AO, edge, noise):
    """Arsenal blue worn at the edges, bolt and sleeve left bright, butt of two pieces, all wood under a reddish brown lacquer that is rubbed off where the rifle is held."""
    import surf as SF
    import surface_maps
    import woods as WD
    import sculta as SC_
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T
    X_, Y_, Z_ = x * 1e3, y * 1e3, z * 1e3
    wood, dark, case, bul, lens = is_("wood_stock", "wood_hguard"), is_("inner"), is_("case", "case_stack"), is_("bullet_stack"), is_("lens")
    fpv = "case_stack" in names
    A_ = AO.copy()
    for q, v in ((case | bul | is_("clip"), .82), (is_("bolt", "handle", "sleeve", "extractor", "knob"), .72), (is_("trigger", "rod", "nose", "swivel"), .6)): A_[q] = np.maximum(A_[q], v)
    c = np.zeros(p.shape)
    base = np.array((44., 45., 49.))
    c[:] = base
    for q, k in dict(receiver=1.0, barrel=.92, bands=1.02, nose=.98, rsight=.82, fsight=.84, sbase=.95, guard=1.04, stop=1.14, screw=1.12, bplate=1.1, rod=1.1, swivel=1.04, knob=1.1, mount=.84, scope=.68).items(): c[is_(q)] = base * k
    for q, v in ((("bolt",), (88, 88, 88)), (("extractor",), (78, 78, 79)), (("handle",), (56, 56, 57)), (("sleeve",), (84, 82, 78)), (("trigger",), (66, 63, 59)), (("clip",), (104, 92, 62))): c[is_(*q)] = v
    c *= 1.1
    G_ = SC_.load(str(_HERE / "work" / (TAG + ".glb")))
    part = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in G_ if f(q)]
    d = SF.edges(str(_HERE), part(lambda q: not q.startswith("wood") and q != "inner"), p, deg=26, reach=.0014)
    d[wood] = SF.edges(str(_HERE), part(lambda q: q.startswith("wood")), p[wood], deg=30, reach=.0014)
    k = wood & (Z_ > 60) & (Z_ < 445) & (Y_ > AX - 22)
    d[k] = np.maximum(d[k], .00055)                                                          # no pale line round the inlet for the action
    k = is_("barrel") & (np.abs(n[:, 2]) < .25) & (np.hypot(X_, Y_ - AX) > 6)
    d[k] = np.maximum(d[k], .0011)                                                           # the flat faces of a round barrel have no edges to wear
    steel = ~(wood | dark | case | bul | lens)
    c0 = c.copy()
    c = SF.metal(c, p, n, A_, d, noise, steel, 1.05, keep=show.kept); show.steel(steel, c0, .42, A_)
    for q, sheen, nicks, wear in ((is_("rsight", "fsight", "sbase"), .8, .25, .55), (is_("receiver", "stop", "knob") & ((n[:, 1] > .2) | (n[:, 2] < -.5)), .95, .3, .5)):      # close to the eye: calm
        if q.any(): c = np.where(q[:, None], SF.metal(c0, p, n, A_, d, noise, q, sheen, nicks=nicks, wear=wear, halo=wear, keep=show.kept), c); show.steel(q, c0, .44, A_)
    if T97:
        k = is_("scope"); m_ = SF.metal(c0, p, n, A_, d, noise, k, .9, nicks=.1, wear=.5, halo=.5, keep=show.kept); show.steel(k, c0, .38, A_)      # the telescope is cared for
        c = np.where(k[:, None], m_ - .8 * np.maximum(0, m_ - m_.mean(1, keepdims=True).clip(0, 62)) * (d > .0006)[:, None], c)
        k = is_("mount"); c = np.where(k[:, None], SF.metal(c0, p, n, A_, d, noise, k, .95, nicks=.25, wear=.45, halo=.45, keep=show.kept), c); show.steel(k, c0, .42, A_)
        if lens.any():
            q = p[lens]; u, v = q[:, 0] - SC[0] * 1e-3, q[:, 1] - SC[1] * 1e-3; g = np.clip(1 - np.hypot((u + .003) / .005, (v - .003) / .004), 0, 1)
            c[lens] = np.array([16., 22, 34]) * (1.25 - .7 * np.hypot(u, v) / .0112)[:, None] + np.array([72., 88, 112]) * (g ** 1.4)[:, None]; show.tell(lens, .45, .16)
    k = (is_("receiver") & (Z_ < 99) & (n[:, 1] > .2)) | (is_("bplate") & (n[:, 1] > .6)); c[k] = np.minimum(c[k], 56) * .82                              # tang in front of the eye
    k = is_("bolt", "sleeve", "extractor")                                                   # stained by powder and oil
    t = 1 - .24 * SF.ss(.45, .78, noise(p[k], 55, 71)); c[k] *= t[:, None] * np.array([1.0, .985, .955]); show.dull(k, t)
    r = np.hypot(X_, Y_ - AX)
    k = is_("fsight") & (np.abs(X_) < 1.3) & (Y_ > AX + 12.4)
    c[k] = np.array([15., 15, 17]); show.dull(k, .4)                                                           # the post nearly black: a grey one is lost before grey walls
    show.hole(c, is_("barrel") & (r < 3.5) & (Z_ > MUZ - 45), (11, 11, 12))
    show.hole(c, is_("bolt") & (r < 1.2) & (Z_ > FACE - 7), (14, 14, 15))
    k = is_("knob") & (n[:, 2] < -.7)                                                        # rings of points pressed into the end of the safety knob
    if k.any():
        t = np.arctan2(X_[k], Y_[k] - AX); q = r[k] / 1.55; i = np.floor(q); f = q - i - .5; m_ = np.maximum(np.round(i * 5.2 + 3), 4); a = (t / (2 * math.pi) * m_ + .5 * (i % 2)) % 1 - .5
        w = np.hypot(f, a * 2 * math.pi * (i + .5) / m_); w = SF.ss(.20, .42, w) * (r[k] > 2.6); c[k] *= (1.12 - .52 * w)[:, None]; show.deeper(k, .25 * w)
    if wood.any():
        P_, Q, a, e = p[wood], n[wood], A_[wood], d[wood]
        zz, yy = Z_[wood], Y_[wood]
        B_ = P_ + np.stack([noise(P_, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        hg = is_("wood_hguard")[wood]
        seam = AX - 72.4 + (zz + 213) * .0424; low = ~hg & (zz < 42) & (yy < seam)              # the butt's lower piece is another board
        W = np.where(hg[:, None], SF.walnut(B_, Q, a, e, noise, (0, .0, 1), (.030, .02), 35, .7), SF.walnut(B_, Q, a, e, noise, (0, .04, 1), (.019, .05), 29, .75))
        if low.any(): W[low] = SF.walnut(B_[low] + (.05, .03, .1), Q[low], a[low], e[low], noise, (0, .16, 1), (.012, .05), 41, .95) * (1.06, 1.02, .98)
        W = W * (1.16, .82, .62)
        W[hg] *= (.95, .92, .90)
        g = lambda a_, b_, s: np.exp(-((zz - (a_ + b_) / 2) / ((b_ - a_) / 2)) ** 2) * s
        W = WD.worn(W, "arisaka", not fpv, GAIN[not fpv], P_, Q, a, e, noise, 67, steel=p[steel][::7], hands=np.maximum(g(-20, 95, 1.), g(270, 470, .6)), used=.85, keep=show.kept)
        cut = ~hg & (zz < 42) & (np.abs(yy - seam) < .22) & fpv
        if fpv: W[cut] *= .45
        else:                                                                                # butt plate on the levels that have none
            s_ = (zz < B0 + 2) & (Q[:, 2] < -.5); W[s_] = base * (.4 + .6 * a[s_])[:, None]
        c[wood] = np.clip(W, 0, 235); show.wood(wood, A_, .25 * cut)
        if not fpv: k = wood.copy(); k[wood] = s_; show.tell(k, .30 * A_[k] ** .8, .50)
    if case.any():
        c[case] = np.array([176., 138, 74]) * ((.88 + .12 * noise(p[case], 260, 3)) * (.45 + .55 * A_[case]))[:, None] + (SF._studio_spec(n[case], np.full(case.sum(), .4)) * 26)[:, None]; show.brass(case, np.broadcast_to([176., 138, 74], (case.sum(), 3)), p, A_, noise)
    if bul.any():
        c[bul] = np.array([164., 150, 128]) * ((.88 + .12 * noise(p[bul], 260, 3)) * (.45 + .55 * A_[bul]))[:, None] + (SF._studio_spec(n[bul], np.full(bul.sum(), .4)) * 26)[:, None]; show.brass(bul, np.broadcast_to([164., 150, 128], (bul.sum(), 3)), p, A_, noise)      # cupro-nickel

    def mark(sel, text, u, v, asp, k_=.55, col=None, font=None):
        """Struck letters; col: filled with paint."""
        s = sel & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if s.any():
            t = SF.stamp(text, u[s], v[s], asp, *([font] if font else [])) * k_
            c[s] = c[s] * (1 - t[:, None]) + np.array((18., 18, 19) if col is None else col, float) * t[:, None]
            show.deeper(s, .2 * t)
    if fpv:
        # on the ring, read from behind the butt: the emperor's chrysanthemum, below it "type 38" (Type 97 rifles have the same mark with 97)
        arc = np.arctan2(X_, Y_ - AX) * 16.8; ring = is_("receiver") & (Z_ > ZR0) & (Z_ < ZR1) & (n[:, 1] > .3)
        u, v = arc, Z_ - 278.2; q = np.hypot(u, v); t = np.arctan2(u, v) / (2 * math.pi) * 16; f = np.abs((t % 1) - .5) * 2; tip = 5.2 + .75 * np.sqrt(np.clip(1 - (1 - f) ** 2, 0, 1))
        tip = 5.0 + .9 * np.sqrt(np.clip(1 - f ** 2, 0, 1)); i = ring & (q < tip) & ((f > .80) & (q > 1.5) | (np.abs(q - 1.5) < .22) | (q > tip - .32)); c[i] *= .42; show.deeper(i, .12)
        for ch, zc in zip("三八式" if not T97 else "九七式", (269.0, 261.8, 254.4)): mark(ring, ch, arc / 6.4 + .5, (zc - Z_) / 6.4 + .5, 1.0, .72, None, KANJI)
        wl = is_("receiver") & (n[:, 0] < -.7) & (Y_ < AX + 7); mark(wl, "5 8 4 8 6 0", (236 - Z_) / 46., (AX + 5.4 - Y_) / 3.4, 13.5, .6)
        leaf = is_("rsight") & (n[:, 1] > .8) & (np.abs(X_) > 5.0) & (np.abs(X_) < 12.2) & (Y_ < SIGHT - 2)       # scale on the leaf: hundreds of metres
        for i in range(17):
            z0 = Z3(1066) + i * 2.7; s_ = -1 if i % 2 else 1; k = leaf & (np.abs(Z_ - z0) < .16) & (X_ * s_ > 5.2); c[k] = c[k] * .5 + np.array([140., 141, 142]) * .5; show.deeper(k, .08)
            mark(leaf & (X_ * s_ > 0), str(4 + i), (X_ - s_ * 8.6 + 2.0) / 4.0, (z0 + 1.5 - Z_) / 2.2 + .5, 1.8, .6, (146, 147, 148))
        if T97:
            k = is_("mount") & (n[:, 0] < -.7); mark(k, "6172", (222 - Z_) / 13., (AX + 9.4 - Y_) / 3.4, 3.8, .6, (120, 118, 108))
            a = np.arctan2(X_ - SC[0], Y_ - SC[1]) * 12.3; k = is_("scope") & (Z_ > SX(294)) & (Z_ < SX(322))
            mark(k, "2.5 X 10", (Z_ - SX(302)) / 22., (-14.0 - a) / 3.0, 7.3, .7, (168, 164, 150)); mark(k, "No 5663", (Z_ - SX(302)) / 20., (-9.8 - a) / 3.0, 6.6, .7, (168, 164, 150))      # read with the muzzle to the right
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)


def script():
    P = Script()
    stock(P); receiver(P); guard(P); bolt(P); sleeve(P); rounds(P); front(P); rear_sight(P); front_sight(P)
    if T97: telescope(P)
    return P.text()


def build(level):
    import sculta as SC_
    import under_plate
    parts = [Part(n, v, f) for n, v, f in SC_.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]
    return under_plate.cleared(parts)
