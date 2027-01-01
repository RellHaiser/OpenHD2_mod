"""mosin.py : Mosin-Nagant M1891/30 (item 8), made new from photos 2026-12-28 at real size (1,232 mm; the game's is 235 mm shorter). MOS_VARIANT = m9130 | pu (item 426: sniper's rifle with the PU telescope and the bent bolt handle).
A(X, Y) = pixels of m9130_sniper_nobg.png (Wikimedia Commons; its telescope is a PE / PEM, not a PU), 0.2758 mm each: overall and barrel length agree. The bore rises 0.0075 px per px to the right: _ba.
That photo looks up at the rifle by some 20 degrees: whatever lies nearer than the bore (upper edge of the wood, seam of the handguard, bolt handle, finger groove, sling slots) appears 4 to 9 mm too high. Those heights come from the lskb.pl pages
and from IMFDB's MosinNagantM9130Sniper.jpg (1.0485 mm per px, nearly level; also the PU, its mount and the bent handle). Widths and the straight handle's length: NRA museum, Commons 51132461500 (from above). Left side: dragoon_am067668.jpg.
Handguard caps: blackened steel (both of these rifles). Brass is reported on some earlier ones only.
Millimetres, x right, y up, z to the muzzle, the axes of the game's rifle: bolt turns about y = 60.6, trigger at z = 80; then butt, grip and handle lie where the game's do; the muzzle is 230 mm further forward.
The bolt's rib lies at the right when closed and on top, in the gap of the bridge, when open. The cocking piece slides with the bolt but does not turn: it uses the game's part `bullets` (its four bullets lie with their cases in `shells`).
The PU rifle cannot be loaded with the clip (the telescope is in the way): it has the skeleton, clips and single rounds of the game's scoped Springfield (mosin_pu_clips.py), so its first-person frames are that rifle's.
Sights: the real leaf's notch stands 26.5 mm above the bore, the post 20.4; both are at 24 here, so that the line of sight is level."""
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

VAR = os.environ.get("MOS_VARIANT", "m9130")
assert VAR in ("m9130", "pu")
PU = VAR == "pu"
TAG = "mos_pu" if PU else "mos"
ROOT = "w_mospu" if PU else "w_mosnag"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.6, "fsight": 1.8, "receiver": 1.35, "cocking": 1.5, "bolt": 1.1, "handle": 1.25, "trigger": .8, "guard": .6, "magazine": .6, "bands": .7, "nose": .7, "barrel": .5, "wood_stock": .5, "wood_hguard": .7, "caps": .7,
         "bplate": .22, "disc": .6, "slot": .5, "rod": .4, "case": .8, "bullet": .8, "case_stack": .5, "bullet_stack": .5, "clip": .7, "screw": .9, "scope": 1.2, "mount": 1.0, "dial": 1.3, "lens": .8, "follower": .5}
GAIN = (1.1, 1.7 if PU else 1.88)
CREASE = {"wood_stock": 32, "wood_hguard": 32}

AX = 60.6
SIGHT = AX + 24.0
K = .2758
_ba = lambda X: 363.3 + (4480 - X) * .0075
ZA = lambda X: 80 + (X - 1375) * K
A = lambda q: (ZA(q[0]), AX + (_ba(q[0]) - q[1]) * K)
YA = lambda X, Y: A((X, Y))[1]
XZ = lambda z: 1375 + (z - 80) / K
O.setup(A, ZA, lambda y, x=1375: YA(x, y))

FACE = ZA(1945)                                                          # bolt face, closed: inside the ring, 27 mm before the rib
TRAVEL = 118.0
AHEAD = 95.0                                                             # mm the rifle lies further forward when aimed than the game's
MUZ = ZA(4524)
KNOB = (37.5, AX - 49.0, ZA(1636)) if PU else (48.0, AX + 6.0, ZA(1636))
RIB = math.radians(8)                                                    # where the bolt's rib lies when closed
OPEN = 82.0                                                              # degrees the handle is raised: then the rib is on top
WOOD = 1.6                                                               # upper edge of the stock beside the action, seam of the handguard: mm above the bore
_up = lambda X, mm: _ba(X) - mm / K

_t = lambda q: [(X, YA(X, y)) for X, y in q]
ST_T = curve(_t([(58.5, 580), (61, 567), (72, 553), (90, 544), (118, 538.6), (135, 532), (200, 519), (300, 503.6), (400, 492.4), (500, 484.6), (600, 478.6), (700, 475), (800, 474), (840, 474.6), (870, 478), (895, 487), (920, 498), (945, 502), (975, 499.6), (1010, 491), (1050, 480), (1100, 466), (1150, 450), (1200, 431.6), (1250, 411.6), (1290, 396), (1320, 385), (1345, 381.6)] + [(X, _up(X, WOOD)) for X in (1366, 1450, 1560, 1700, 1860, 2000, 2540, 2660, 2700, 3140, 3800, 4240)]))
ST_B = curve(_t([(58.5, 620), (61, 650), (66, 720), (70, 800), (74, 870), (80, 912), (92, 937), (108, 936), (160, 932), (220, 921.6), (300, 899.6), (400, 870), (500, 839), (600, 807.6), (700, 777), (800, 747), (900, 717.6), (1000, 688), (1100, 661), (1200, 639), (1270, 623), (1310, 611), (1350, 597), (1400, 585), (1460, 575), (1500, 569), (1700, 559), (1900, 552), (2000, 556), (2070, 559), (2140, 555), (2200, 549), (2300, 537), (2400, 524), (2500, 510), (2600, 496), (2656, 487)]))
FB = curve(_t([(2650, 466), (3000, 462.4), (3500, 459), (3800, 456.4), (4240, 450)]))
ST_W = curve([(58, 11.0), (62, 16.6), (70, 19.0), (90, 20.4), (150, 20.8), (400, 20.6), (650, 19.8), (800, 18.8), (900, 17.4), (980, 16.8), (1080, 17.0), (1180, 18.4), (1290, 20.6), (1400, 22.4), (1550, 23.4), (1850, 23.6), (2050, 23.0), (2250, 21.8), (2450, 20.8), (2656, 19.6)])
FW = curve([(2650, 16.8), (3500, 15.9), (4240, 14.8)])
HG_T = curve(_t([(2540, 322.6), (2660, 322.8), (2690, 329.6), (3000, 327.6), (3500, 326), (3820, 325), (4150, 322.6)]))
SEAM = curve(_t([(X, _up(X, WOOD - .3)) for X in (2540, 2660, 3140, 3800, 4240)]))
REAR = [(140, 480), (112, 536), (90, 543), (72, 552), (61, 566), (57, 583), (59, 610), (65, 660), (71, 720), (75, 800), (77.6, 880), (82, 914), (92, 943), (108, 944), (140, 1000)]
BAND1, BAND2 = (2655, 2686), (3823, 3862)
NOSE = (4150, 4232)
MAG = (1512, 1812)


def _same(p, n):
    return np.array(p, float), np.array(n, float)


SPR = (14.6, 146.0)                                                      # the PU's clips: from the Springfield's axes (bore 46, trigger -66) to these


def _spring(p, n):
    """From the script's axes to those of the game's Springfield."""
    p, n = np.array(p, float), np.array(n, float)
    return np.stack([SPR[1] * 1e-3 - p[:, 2], .0100 - p[:, 0], p[:, 1] - SPR[0] * 1e-3], -1), np.stack([-n[:, 2], -n[:, 0], n[:, 1]], -1)


FRAMES = {"fpv": (_spring, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "gunlock01": ["cocking"], "cock": ["trigger"], "nabojnice": ["case"], "kulka": ["bullet"]}) if PU else (_same, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "bullets": ["cocking"], "cock": ["trigger"], "ammoframe": ["clip"], "shells": ["case_stack", "bullet_stack"], "shell01": ["case"], "bullet01": ["bullet"]}),
          "world": (_same, {ROOT: None})}


# --------------------------------------------------------------------------- wood

def sec(X, n=44):
    """Section of the stock: egg-shaped at the butt, flat on top with straight sides along the action, round below."""
    t = min(max((X - 1230) / 170, 0), 1)
    return oval(ST_T(X), ST_B(X), ST_W(X), n, 2.35 + t * 4.4, .10 * (1 - t), 2.4 + .1 * t)


def fore(X, k=0.0, n=40):
    return oval(SEAM(X) - k, FB(X) + k, FW(X) - k, n, 6, 0, 2.4)


def over(yt, ys, w, n=24, e=2.2):
    """Handguard: flat below, arched on top."""
    return [(w * math.copysign(abs(math.cos(math.pi * j / n)) ** (2 / e), math.cos(math.pi * j / n)), ys + (yt - ys) * abs(math.sin(math.pi * j / n)) ** (2 / e)) for j in range(n + 1)]


def slot(P, X, Y, tilt, w):
    """A sling slot through the wood, with its steel plates."""
    zc, yc = A((X, Y)); a = math.radians(tilt)
    r_ = lambda u, v: (zc + u * math.cos(a) - v * math.sin(a), yc + u * math.sin(a) + v * math.cos(a))
    ov = lambda l, r: [r_(math.copysign(l - r, math.cos(t)) + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    q = [r_(*p) for p in round_poly([(-9.4, -2.7), (9.4, -2.7), (9.4, 2.7), (-9.4, 2.7)], .8, 2)]
    hole = across([(-40, q), (40, q)])
    for s in (-1, 1): P.part("slot", across(sorted([(s * (w - 3), ov(19.6, 6.1)), (s * (w + .15), ov(19.6, 6.1)), (s * (w + .55), ov(19.1, 5.6))])), hole)
    P.part("inner", across([(-.4, q := [r_(*p) for p in ((-10, -3.3), (10, -3.3), (10, 3.3), (-10, 3.3))]), (.4, q)]))
    return hole, across([(-40, u := ov(19.6, 6.1)), (-w + 2.8, u)]), across([(w - 2.8, u), (40, u)])


def stock(P):
    S = [58.5, 60, 62, 65, 70, 78, 90, 104, 118, 135, 170, 230, 320, 430, 550, 680, 790, 835, 860, 880, 900, 920, 940, 960, 985, 1015, 1050, 1090, 1130, 1170, 1210, 1250, 1280, 1305, 1330, 1352, 1370, 1400, 1430, 1465, 1500, 1600, 1750, 1900, 1950, 2010, 2070, 2140, 2220, 2320, 2430, 2540, 2600, 2660]
    z0, z1 = ZA(1500), ZA(2062)
    cuts = [box(ZA(1362), z1, -16.4, 16.4, AX - 14, 120), turn_z([(ZA(1362), 16.6), (z1, 16.6)], 34, 0, AX), box(ZA(1346), z1, -16.6, 16.6, AX - 3, 120), box(ZA(1288), ZA(1366), -9.8, 9.8, AX - 10, 120), turn_z([(ZA(1276), 13.2), (ZA(1330), 13.2)], 34, 0, AX), box(ZA(1276), ZA(1330), -13.2, 13.2, AX, 120),
            turn_z([(z1 - 2, 14.8), (ZA(2215), 14.8)], 34, 0, AX), box(z1 - 2, ZA(2215), -14.8, 14.8, AX, 120), turn_z([(ZA(2210), 11.9), (ZA(2700), 11.9)], 30, 0, AX), box(ZA(2210), ZA(2700), -11.6, 11.6, AX, 120),
            across([(-10.6, q := pts([(1500, 420), (1500, 760), (1900, 760), (1990, 560), (1990, 420)])), (10.6, q)]),
            across([(8, q := [(ZA(1564), 120)] + round_poly([(ZA(1564), AX + 20), (ZA(1564), AX - 6.6), (ZA(1862), AX - 6.6), (ZA(1862), AX + 20)], [0, 4, 4, 0], 5) + [(ZA(1862), 120)]), (45, q)])]                                                                        # low beside the bolt at the right
    if PU: cuts.append(across([(-45, q := [(118.5, 120)] + round_poly([(118.5, AX + 20), (118.5, AX - 9), (215, AX - 9), (215, AX + 20)], [0, 3, 3, 0], 4) + [(215, 120)]), (-15.8, q)]))      # and at the left for the mount
    w = ST_W(2100); yg, yk = AX - 14.6, AX - 18.0
    for s in (-1, 1):                                                    # finger grooves, ending at the bolt through the stock
        g = lambda r, dx: capsule(ZA(1962) + dx, ZA(2310) - dx, yg, r, 8)
        cuts.append(across(sorted([(s * (w - 3.4), g(10.0, 1)), (s * (w - 1.2), g(13.4, .3)), (s * (w + 3), g(16.4, 0))]))); cuts.append(across(sorted([(s * (w - 5.2), circ(ZA(1962), yk, 6.9, 28)), (s * (w + 4), circ(ZA(1962), yk, 7.2, 28))])))
    cuts += slot(P, 701, 676, 13.6, ST_W(701) - .5)
    P.part("wood_stock", along([(ZA(X), sec(X)) for X in S]), *cuts)
    for s in (-1, 1):
        z, y = ZA(1962), yk; k = w - 1.6
        P.part("disc", across(sorted([(s * (k - 6), circ(z, y, 6.6, 28)), (s * (k - .6), circ(z, y, 6.6, 28)), (s * k, circ(z, y, 5.8, 28))])), *([across([(k - .8, circ(z, y, 2.6, 18)), (k + 2, circ(z, y, 2.6, 18))])] if s > 0 else []))
    P.part("disc", across([(w - 4, circ(ZA(1962), yk, 1.7, 14)), (w - 1.9, circ(ZA(1962), yk, 1.7, 14))]))
    # butt plate with its tongue over the heel
    i = [(x + 9.4, y) for x, y in REAR]
    c = across([(-40, q_ := [A(u) for u in i[2:]] + [A((700, 1000)), A((700, 541)), A((126, 548)), A((104, 553))]), (40, q_)])
    P.part("bplate", along([(ZA(X), oval(ST_T(X) + .15, ST_B(X) - .15, ST_W(X) + .15, 44, 2.35, .1)) for X in S if X <= 118]), c); P.part("bplate", body(round_poly([A(q) for q in ((100, 552), (100, 541.4), (118, 537.4), (136, 530.6), (140, 545))], [0, .4, .4, .4, 0], 2), -6.2, 6.2, .4))
    for y in (650, 860):
        x = float(np.interp(y, [q[1] for q in REAR[1:-1]], [q[0] for q in REAR[1:-1]])); y_ = YA(x, y)
        P.part("screw", along([(ZA(x - 1), circ(0, y_, 3.4, 18)), (ZA(x + 2), circ(0, y_, 4.6, 18)), (ZA(x + 12), circ(0, y_, 4.6, 18))]), box(ZA(x - 8), ZA(x + 1), -7, 7, y_ - .6, y_ + .6))
    # fore-end, with the slot for the sling and the springs of the bands
    P.part("wood_stock", along([(ZA(X), fore(X)) for X in (2674, 3000, 3400, 3700, 4000, NOSE[0] + 10)]), turn_z([(ZA(2600), 10.9), (ZA(4300), 9.1)], 28, 0, AX), box(ZA(2600), ZA(4300), -8.9, 8.9, AX, 120), *slot(P, 3498, 416, 0, FW(3498) - .35), *[across([(FW(X) - 2.2, q := capsule(ZA(a), ZA(b), YA(X, Y), 4.2, 6)), (40, q)]) for a, b, X, Y in ((2690, 2836, 2760, 418), (3866, 4028, 3950, 414))],
           turn_z([(ZA(2600), 3.5), (ZA(4300), 3.5)], 20, 0, YA(3500, 455.4)))
    for a, b, X, Y in ((2690, 2826, 2760, 418), (3866, 4018, 3950, 414)): P.part("bands", body(capsule(ZA(a), ZA(b), YA(X, Y), 3.3, 6), FW(X) - 3.4, FW(X) - .3, .4))
    # handguard: short piece behind the first band, long one before it, steel caps at both ends
    h = lambda X, k=0.0, w_=None: (ZA(X), over(HG_T(X) - k, SEAM(X) - .5, (FW(X) - .1 if w_ is None else w_) - k, 28))
    e = turn_z([(ZA(2500), 11.4), (ZA(4300), 8.9)], 30, 0, AX)
    P.part("wood_hguard", along([h(2602, 0, 17.6), h(2664, 0, 17.4)]), e); P.part("caps", along([h(2545, 2.4, 17.7), h(2548, .7, 17.7), h(2553, 0, 17.7), h(2601.4, 0, 17.7)]), e)
    P.part("wood_hguard", along([h(X) for X in (2676, 2990, 3400, 3700, 4000, 4101)]), e); P.part("caps", along([h(4101.4), h(4130), h(4140, .8), h(4151, 4.2)]), e)
    P.part("inner", turn_z([(ZA(2570), 11.0), (ZA(4120), 9.1)], 20, 0, AX))


# --------------------------------------------------------------------------- action

ZB0, ZB1, ZR0, ZR1 = ZA(1524), ZA(1572), ZA(1852), ZA(2060)             # bridge, ring


def receiver(P):
    hole = turn_z([(-40, 9.9), (FACE + 5, 9.9)], 34, 0, AX)
    # round ring, cut aslant at the rear; shank of the barrel before it
    P.part("receiver", turn_z([(ZR0 - 9, 15.9), (ZR1 - .9, 15.9), (ZR1, 15.0)], 60, 0, AX), hole, vertical([(20, q := [(-30, ZR0 - 40), (30, ZR0 - 40), (30, ZR0 + 1), (9, ZR0 + .4), (-8, ZR0 - 8), (-30, ZR0 - 8)]), (120, q)]))
    P.part("receiver", turn_z([(ZR1 - .6, 14.3), (ZA(2204), 14.3), (ZA(2232), 11.8)], 56, 0, AX))
    P.part("inner", turn_z([(FACE + 3, 10.4), (FACE + 4, 10.4)], 24, 0, AX), turn_z([(FACE - 2, 6.6), (FACE + 8, 6.6)], 22, 0, AX)); P.part("inner", turn_z([(FACE + 3.5, 7.0), (FACE + 20, 7.0)], 18, 0, AX))
    # wall at the left; the bridge is split, a lug at either side, between them the gap for the rib; both walls fall to the wood behind it
    wl = lambda X, h: (ZA(X), [(-16.4, AX - 11), (-16.6, AX + 3), (-15.6, AX + h - 3.4), (-13.0, AX + h - .7), (-10.4, AX + h), (-8.6, AX + h - .6), (-8.4, AX + 4.4), (-9.9, AX), (-9.9, AX - 11)])
    P.part("receiver", along([wl(1505, 11.6), wl(1518, 13.8), wl(1530, 15.2), wl(1568, 15.4), wl(1576, 12.4), wl(1590, 10.6), wl(1612, 9.8), wl(1780, 9.8), wl(1812, 11.0), wl(1834, 13.6), (ZR0 - 7, wl(0, 14.2)[1])]), hole)
    br = lambda X, h, k=0.0: (ZA(X), [(9.9, AX - 10.8), (16.4 - k, AX - 10.8), (16.4 - k, AX + 6.0), (15.6 - k, AX + h - 4.4), (13.4 - k, AX + h - 1.2 - k), (11.2, AX + h - k), (8.4 + k, AX + h - k), (7.6 + k, AX + h - 1.1 - k), (7.6 + k, AX + 6.6), (9.9, AX + 1)])
    P.part("receiver", along([br(1503, 11.4), br(1516, 13.8), br(1530, 15.2), br(1569, 15.2), br(1572, 15.2, .8)]))
    for s in (-1, 1): P.part("receiver", body(round_poly([(ZA(1350), AX - 4), (ZA(1348), AX + 4.6), (ZA(1512), AX + 11.7), (ZA(1512), AX - 11), (ZA(1370), AX - 11), (ZA(1370), AX - 4)], [0, 2.0, 0, 0, 0, 0], 3), *side(s, 9.7, 16.4), .9))
    P.part("receiver", box(ZB1 - 1, ZR0 + 1, 9.9, 16.4, AX - 11, AX - 4.8)); P.part("receiver", box(ZA(1366), ZA(1510), -10, 10, AX - 12.4, AX - 10.2))
    # tang behind the cocking knob, with its screw
    def tang(X, w, up=.35):
        q = sorted((x, y) for x, y in sec(X, 160) if y > ST_T(X) - 14); xs = np.linspace(-w, w, 11)
        return (ZA(X), [(w, ST_T(X) - 9)] + [(x, float(np.interp(x, *zip(*q))) + up) for x in xs[::-1]] + [(-w, ST_T(X) - 9)])
    P.part("receiver", along([tang(X, w, u) for X, w, u in ((1226, 2.4, .1), (1227.6, 4.4, .3), (1232, 6.6, .35), (1240, 8.2, .35), (1250, 8.8, .35), (1290, 8.8, .35), (1312, 8.8, .35))]), turn_z([(ZA(1276.4), 13.1), (ZA(1340), 13.1)], 34, 0, AX), box(ZA(1276.4), ZA(1340), -13.1, 13.1, AX, 120))
    # dark below the rounds
    for s in (-1, 1): P.part("inner", box(ZA(MAG[0]), ZA(MAG[1] + 30), *side(s, 8.0, 8.6), YA(1600, 572), AX - 8))
    for X in (MAG[0], MAG[1] + 30): P.part("inner", box(ZA(X) - .5, ZA(X) + .5, -8.4, 8.4, YA(X, 580), AX - 8))
    P.part("inner", body(pts([(MAG[0], 636), (MAG[0], 632), (MAG[1] + 30, 572), (MAG[1] + 30, 576)]), -8.4, 8.4, 0))


GUARD = [(1296, 596), (1306, 610), (1309.6, 628), (1309.4, 650), (1314, 668), (1326, 680), (1343, 686.4), (1362, 688), (1400, 684), (1450, 678.4), (1500, 670), (1507, 650), (1511, 620), (1506, 592)]
TRIG = [(1376, 560), (1412, 560), (1398, 577), (1382, 590), (1371.6, 606), (1367, 626), (1367.6, 645), (1373, 656), (1374, 664), (1367, 667), (1359, 657), (1353, 640), (1352, 620), (1357, 602), (1368, 585)]


def guard(P):
    fl = lambda q, w, b=.7, n="guard": P.part(n, body(pts(q, 0, 3), -w, w, b))
    # guard, tang below, magazine housing with its pressed edges, floorplate
    fl([(1200, 632), (1202, 641.6, 1), (1290, 621), (1330, 594), (1420, 572), (1512, 556), (1512, 540), (1400, 555), (1300, 600)], 7.6)
    i = O.smooth([(1352, 594), (1330, 606), (1319, 624), (1317, 646), (1323, 662), (1337, 673), (1357, 678.6), (1395, 675.4), (1440, 669.6), (1474, 662), (1497, 645), (1508.6, 622), (1508, 602), (1502, 588), (1492, 576), (1484, 566)], 3) + [A((1370, 566))]
    P.part("guard", body(O.smooth([(1288, 592), (1299, 608), (1303, 626), (1302, 650), (1306.6, 667), (1319, 682), (1339, 692.6), (1362, 696.4), (1400, 692.4), (1450, 685.4), (1512, 678)], 3) + [A((1516, 660)), A((1516, 556)), A((1400, 560)), A((1310, 580))], -6.2, 6.2, 1.2, 2), across([(-9, i), (9, i)]))
    side_ = lambda a, b, w: P.part("magazine", body([(ZA(a), YA(a, 520)), (ZA(b), YA(b, 520))] + [A(q) for q in ([(b, float(np.interp(b, *zip(*LOW)))), ] + [q for q in LOW[::-1] if a < q[0] < b] + [(a, float(np.interp(a, *zip(*LOW))))])], -w, w, .8))
    LOW = [(1500, 662), (1560, 657), (1620, 646), (1720, 620), (1800, 603), (1900, 582), (1925, 574), (1945, 560), (1975, 548), (2066, 544)]
    side_(1508, 1578, 9.7); side_(1577, 1722, 10.4); side_(1721, 1960, 9.7); side_(1955, 2066, 8.0)
    P.part("magazine", body(pts([(1512, 662), (1512, 679, 2), (1560, 679.4, 2), (1622, 662), (1716, 639), (1736, 630), (1800, 616), (1900, 595), (1924, 588, 3), (1944, 570, 3), (1974, 555, 3), (2064, 548, 1), (2064, 542), (1970, 545), (1920, 571), (1800, 596), (1720, 612), (1620, 638), (1560, 650)], 0, 3), -9.0, 9.0, .9))
    P.part("magazine", body(pts([(1518, 677), (1518, 684, 1), (1556, 684, 1), (1560, 677)], 0, 2), -5, 5, .6)); P.part("screw", turn_x([(-11.0, 1.9), (-10.6, 2.4), (10.6, 2.4), (11.0, 1.9)], 18, *A((1888, 549)))); P.part("screw", turn_x([(-10.0, 1.7), (10.0, 1.7)], 14, *A((1524, 668))))
    P.part("trigger", body(soft(TRIG, .4, 2, 3), -3.6, 3.6, .9, 2))


def cast_smooth(q, kz, k=4):
    import cast
    return [(x, y, kz) for x, y in cast.smooth(q, k)]


def bolt(P):
    z1 = FACE; u = lambda r, a: (r * math.cos(a), AX + r * math.sin(a))
    P.part("bolt", turn_z([(ZA(1528), 9.0), (ZA(1532), 9.6), (z1 - 20, 9.6), (z1 - 19.4, 9.0), (z1 - 18.4, 9.0), (z1 - 17.8, 9.6), (z1 - .8, 9.6), (z1, 8.8)], 40, 0, AX), turn_z([(z1 - 2.2, 7.4), (z1 + 2, 7.4)], 24, 0, AX), turn_z([(z1 - 6, 1.1), (z1 + 2, 1.1)], 10, 0, AX))
    # rib along the bolt, handle at its rear part
    c, s = math.cos(RIB), math.sin(RIB); rb = lambda k: [(p * c - q * s, AX + p * s + q * c) for p, q in round_poly([(7.6, -4.9 + k), (17.2 - k, -4.9 + k), (17.2 - k, 4.9 - k), (7.6, 4.9 - k)], [0, 1.1, 1.1, 0], 3)]
    P.part("bolt", along([(ZA(1574), rb(.7)), (ZA(1576.4), rb(0)), (ZA(1848), rb(0)), (ZA(1851), rb(.7))])); P.part("bolt", turn_z([(ZA(1788), 9.4), (ZA(1789), 10.3), (ZA(1809), 10.3), (ZA(1810), 9.4)], 40, 0, AX))
    kx, ky, kz = KNOB
    el = lambda x, y, ry, rz, e=2.0: (x, [(kz + rz * math.copysign(abs(math.cos(t)) ** (2 / e), math.cos(t)), y + ry * math.copysign(abs(math.sin(t)) ** (2 / e), math.sin(t))) for t in np.linspace(0, 2 * math.pi, 29)[:-1]])
    if PU:                                                               # turned down beside the stock, to pass the telescope
        P.part("handle", across([el(12.0, AX + 2.0, 4.6, 8.2, 3), el(17.0, AX + 2.4, 4.9, 6.6, 2.5)] + [el(19.6, AX + 2.7, 4.8, 5.2)]))
        P.part("handle", tube([(17.0, AX + 2.6, kz)] + cast_smooth([(20.0, AX + 2.6), (25.4, AX + .8), (29.8, AX - 4.0), (32.4, AX - 11.0), (34.4, AX - 22.0), (36.2, AX - 35.0), (kx, ky + 3)], kz), 4.4, 18))
    else:
        P.part("handle", across([el(12.0, AX + 1.8, 4.7, 8.4, 3), el(17.0, AX + 2.4, 5.0, 7.2, 2.6), el(19.6, AX + 2.7, 5.0, 5.9, 2.2), el(23, AX + 3.1, 4.8, 5.0), el(32, AX + 4.2, 4.5, 4.6), el(40, AX + 5.1, 4.3, 4.3)]))
    kr = 9.2 if PU else 10.5
    P.part("handle", across([(kx + kr * math.sin(t), circ(kz, ky, max(kr * math.cos(t), .8), 30)) for t in np.radians(np.linspace(-80, 85, 21))]))


def cocking(P):
    """Cocking piece with its knob: slides with the bolt, does not turn."""
    q = lambda X, w, yt, yb, r, k=0.0: (ZA(X), round_poly([(-w + k, AX + yb + k), (w - k, AX + yb + k), (w - k, AX + yt - k), (-w + k, AX + yt - k)], [r * .7, r * .7, r, r], 5))
    P.part("cocking", along([q(1362, 6.6, 8.6, -8.0, 5.6), q(1368, 7.4, 10.6, -8.8, 5.6), q(1378, 7.9, 12.4, -9.2, 5.4), q(1392, 8.0, 14.0, -9.2, 5.0), q(1410, 8.0, 15.0, -9.2, 4.6), q(1505, 7.8, 15.6, -9.2, 3.6), q(1521, 7.8, 15.6, -9.2, 3.6), q(1523, 7.8, 15.6, -9.2, 3.6, .8)]))
    kn = lambda r, d: [((r - (d if j % 2 else 0)) * math.cos(math.pi * j / 36), AX + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / 36)) for j in range(72)]
    P.part("cocking", along([(ZA(1299.6), kn(11.6, 0)), (ZA(1302), kn(12.6, .4)), (ZA(1313), kn(12.6, .4)), (ZA(1315.4), kn(11.6, 0))])); P.part("cocking", turn_z([(ZA(1298.4), 9.4), (ZA(1300.4), 11.5)], 34, 0, AX), turn_z([(ZA(1290), 2.6), (ZA(1303), 2.6)], 18, 0, AX))
    P.part("cocking", turn_z([(ZA(1314), 10.0), (ZA(1319), 7.4), (ZA(1327), 5.6), (ZA(1340), 5.4), (ZA(1366), 6.2)], 34, 0, AX)); P.part("cocking", along([(ZA(1299.4), circ(0, AX, 1.7, 14)), (ZA(1304), circ(0, AX, 1.7, 14))]), box(ZA(1290), ZA(1301), -.35, .35, AX - 3, AX + 3))


TOP, PITCH, ZR = AX - 13.4, 12.3, ZA(1532)                              # the uppermost round in the magazine, the way to the next, the rounds' rear end


def cartridge(P, y, x, z0, a, b, n=22):
    """7.62 x 54 R: case and bullet as parts a and b."""
    P.part(a, turn_z([(z0, 6.7), (z0 + .3, 7.2), (z0 + 1.3, 7.2), (z0 + 1.6, 6.3), (z0 + 3.0, 6.16), (z0 + 38.6, 5.8), (z0 + 43.4, 4.3), (z0 + 53.6, 4.24)], n, x, y), turn_z([(z0 - 1, 3.2), (z0 + .25, 3.2)], 14, x, y))
    P.part(b, turn_z([(z0 + 49, 3.9), (z0 + 58, 3.9), (z0 + 63, 3.6), (z0 + 69, 2.7), (z0 + 74, 1.5), (z0 + 76.6, .7), (z0 + 77.2, .3)], n - 4, x, y))


def rounds(P):
    cartridge(P, TOP, 0, ZR, "case", "bullet", 26)
    if PU:                                                               # loaded round by round: only the uppermost is there, on the follower
        P.part("follower", body(round_poly([(ZR + 1, TOP - 10.4), (ZR + 74, TOP - 10.4), (ZR + 74, TOP - 7.6), (ZR + 1, TOP - 7.6)], .8, 2), -6.8, 6.8, .6))
        return
    for i in range(1, 5): cartridge(P, TOP - PITCH * i, 0, ZR, "case_stack", "bullet_stack", 16)
    c = TOP - PITCH * 2; h = 32.0; w = 8.9                               # the clip: a channel of sheet round the rims
    P.part("clip", vertical([(c - h, q := round_poly([(-w, ZR + 4.4), (-w, ZR - 1.7), (w, ZR - 1.7), (w, ZR + 4.4), (w - 1.6, ZR + 4.4), (w - 1.6, ZR + 2.4), (w - .9, ZR + 2.4), (w - .9, ZR - .75), (-w + .9, ZR - .75), (-w + .9, ZR + 2.4), (-w + 1.6, ZR + 2.4), (-w + 1.6, ZR + 4.4)], [.4, .8, .8, .4, 0, 0, 0, 0, 0, 0, 0, 0], 2)), (c + h, q)]),
           *[box(ZR + .1, ZR + 1.9, -12, 12, c + PITCH * i - 2.6, c + PITCH * i + 2.6) for i in (-1, 0, 1)])
    P.part("clip", vertical([(c + h - 7, q := [(-3, ZR - 1.5), (3, ZR - 1.5), (3, ZR - 2.3), (-3, ZR - 2.3)]), (c + h - 1.4, q)]))


# --------------------------------------------------------------------------- barrel, bands, sights

def front(P):
    P.part("barrel", turn_z([(ZA(2215), 11.6), (ZA(2545), 11.0), (ZA(2700), 9.6), (ZA(3500), 8.5), (ZA(4150), 7.95), (ZA(4515), 7.6), (ZA(4522), 7.0), (MUZ, 5.2)], 40, 0, AX), turn_z([(MUZ - 40, 3.9), (MUZ - 1.6, 3.9), (MUZ + 1, 5.0)], 26, 0, AX))
    b = lambda X, yt, yb, w, k: (ZA(X), oval(yt - k, yb + k, w - k, 52, 2.35, 0, 2.35))
    P.part("bands", along([b(BAND1[0], YA(2672, 321.4), YA(2672, 478), 19.9, .8), b(BAND1[0] + 2, YA(2672, 321.4), YA(2672, 478), 19.9, 0), b(BAND1[1] - 2, YA(2672, 321.4), YA(2672, 477), 19.6, 0), b(BAND1[1], YA(2672, 321.4), YA(2672, 477), 19.6, .8)]), turn_z([(ZA(2600), 10), (ZA(2750), 10)], 28, 0, AX))
    P.part("bands", along([b(BAND2[0], YA(3842, 317), YA(3842, 461.4), 17.3, .8), b(BAND2[0] + 2, YA(3842, 317), YA(3842, 461.4), 17.3, 0), b(BAND2[1] - 2, YA(3842, 317), YA(3842, 461.4), 17.2, 0), b(BAND2[1], YA(3842, 317), YA(3842, 461.4), 17.2, .8)]), turn_z([(ZA(3700), 9), (ZA(3950), 9)], 28, 0, AX))
    # nose cap round the end of the fore-end
    c = lambda X, k, yb=0: (ZA(X), oval(SEAM(X) + .3 - k, YA(X, 427) + k + yb, 15.1 - k, 44, 5, 0, 2.3))
    P.part("nose", along([c(NOSE[0] + 4, .6), c(NOSE[0] + 5.6, 0), c(4205, .2), c(4222, 1.0, .6), c(NOSE[1], 3.2, 2)]), turn_z([(ZA(4100), 8.3), (ZA(4300), 8.3)], 30, 0, AX), box(ZA(4100), ZA(4300), -8.3, 8.3, AX, 120)); P.part("screw", turn_x([(-15.2, 1.7), (-14.8, 2.2), (14.8, 2.2), (15.2, 1.7)], 16, *A((4186, 386))))
    # cleaning rod: slotted head
    yr = lambda X: YA(X, 462.6 - (X - 2700) * .0113)
    r = lambda X, q: (ZA(X), circ(0, yr(X), q, 18))
    P.part("rod", along([r(2676, 3.2), r(4424, 3.2), r(4430, 3.9), r(4455, 3.9), r(4460, 3.1)]), box(ZA(4437), ZA(4449), -.9, .9, 20, 70))


def rear_sight(P):
    d = -2.5; y = lambda X, Y: YA(X, Y) + d
    # base with its two curved walls, hinge at the front
    P.part("rsight", body([A((2272, 356)), (ZA(2272), y(2272, 319)), (ZA(2541), y(2541, 319)), A((2541, 356))], -8.9, 8.9, .6), turn_z([(ZA(2250), 11.3), (ZA(2560), 11.0)], 40, 0, AX))
    w = [(2274, 324), (2274, 313), (2300, 310), (2400, 309), (2420, 305), (2450, 302.4), (2468, 303.4), (2486, 308.6), (2500, 309.6), (2505, 303), (2516, 298.4), (2527, 303), (2539, 318), (2540, 324)]
    for s in (-1, 1): P.part("rsight", body([(ZA(X), y(X, Y)) for X, Y in w], *side(s, 6.7, 8.9), .5))
    P.part("rsight", turn_x([(-9.3, 2.0), (-8.9, 2.4), (8.9, 2.4), (9.3, 2.0)], 18, ZA(2516), y(2516, 309)))
    # leaf, rising at its rear end to the plate with the notch
    P.part("rsight", body([(ZA(2514), y(2514, 306)), (ZA(2514), y(2514, 312)), (ZA(2262), y(2262, 312)), (ZA(2234), y(2234, 306)), (ZA(2226), y(2226, 300)), (ZA(2232), y(2232, 293)), (ZA(2248), y(2248, 300)), (ZA(2264), y(2264, 305))], -6.4, 6.4, .4))
    zr = ZA(2224)
    notch = along([(zr - 4, q := [(-.14, SIGHT - 2.4), (.14, SIGHT - 2.4), (2.6, SIGHT + .8), (-2.6, SIGHT + .8)]), (zr + 9, q)])
    P.part("rsight", body(round_poly([(zr, y(2226, 303)), (zr + 4.4, y(2240, 301)), (zr + 3.4, SIGHT - .1), (zr + .4, SIGHT - .1)], [.8, 0, .3, .3], 2), -6.4, 6.4, .3), notch)
    # slide: a broad block with bevelled edges across the leaf, a grooved catch at either end
    z0, z1 = ZA(2250), ZA(2300); ys, yt = y(2251, 319), AX + 21.3
    P.part("rsight", across([(-9.9, q := round_poly([(z0 + 1, ys), (z1 - 1, ys), (z1, ys + 1.2), (z1, yt - 1.7), (z1 - 3.0, yt), (z0 + 3.0, yt), (z0, yt - 1.7), (z0, ys + 1.2)], .3, 2)), (9.9, q)]), body([(ZA(2240), y(2240, 312)), (ZA(2310), y(2310, 312)), (ZA(2310), y(2310, 305)), (ZA(2240), y(2240, 305))], -6.5, 6.5, 0))
    zc, yc = (z0 + z1) / 2, (ys + yt) / 2; a, b = 4.9, (yt - ys) / 2 - .5
    ov = [(zc + (a - b) * math.copysign(1, math.cos(t)) + b * math.cos(t), yc + b * math.sin(t)) for t in np.linspace(.001, 2 * math.pi + .001, 25)[:-1]]
    for s in (-1, 1): P.part("rsight", across(sorted([(s * 9.6, ov), (s * 12.4, ov), (s * 12.9, SH.inset(ccw(ov), .5))])), *[box(zc - 5 + i * 1.25 - .28, zc - 5 + i * 1.25 + .28, *side(s, 12.5, 14), 60, 100) for i in range(9)])


HOOD = (0.0, SIGHT + .4, 8.7, 7.3)


def front_sight(P):
    x, y, r, ri = HOOD; za, zb = ZA(4371), ZA(4415)
    P.part("fsight", body(round_poly([(ZA(4364), AX + 5), (ZA(4372), y - r + 3), (ZA(4414), y - r + 3), (ZA(4422), AX + 5)], [0, 0, 0, 0], 2), -3.8, 3.8, .6), turn_z([(ZA(4300), 7.5), (ZA(4500), 7.5)], 40, 0, AX), turn_z([(ZA(4300), ri), (ZA(4500), ri)], 34, x, y))
    P.part("fsight", turn_z([(za, r - .7), (za + .8, r), (zb - .8, r), (zb, r - .7)], 40, x, y), turn_z([(za - 2, ri), (zb + 2, ri)], 36, x, y), vertical([(y + 3, circ(0, (za + zb) / 2, 1.7, 14)), (y + 14, circ(0, (za + zb) / 2, 1.7, 14))]))
    zc = ZA(4393); P.part("fsight", vertical([(y - r + .4, circ(0, zc, 1.9, 14)), (y - ri + 1.0, circ(0, zc, 1.9, 14)), (y - ri + 1.6, circ(0, zc, 1.05, 14)), (SIGHT - .15, circ(0, zc, .95, 14)), (SIGHT, circ(0, zc, .8, 14))]))


# --------------------------------------------------------------------------- PU telescope on Kochetov's mount

AZ = AX + 52.0
FWD = float(os.environ.get("MOS_FWD", "0"))
SX = lambda x: ZA(1851) + (x - 464) * 1.0485 + FWD                       # column of IMFDB's photo; 303 to 464 is the telescope: 169 mm, as the books say
BASE_Z = (120.0, 213.5)


def telescope(P):
    Z = SX; a, b = Z(303), Z(464)
    P.part("scope", turn_z([(a, 13.0), (a + .8, 13.8), (Z(346) - .5, 13.8), (Z(346), 12.8), (Z(369.4), 12.8), (Z(370), 13.6), (Z(400), 13.6), (Z(401.6), 12.3), (Z(457), 12.3), (Z(457.6), 11.8), (b - .8, 11.8), (b, 11.0)], 40, 0, AZ), turn_z([(a - 2, 12.2), (a + 6, 10.4)], 32, 0, AZ), turn_z([(b - 7, 10.0), (b + 2, 10.4)], 32, 0, AZ))
    P.part("lens", turn_z([(a + 4.4, 10.7), (a + 5.4, 10.7)], 28, 0, AZ)); P.part("lens", turn_z([(b - 6.4, 10.3), (b - 5.4, 10.3)], 28, 0, AZ))
    zc = Z(388); kn = lambda r, d, m: [((r - (d if j % 2 else 0)) * math.cos(math.pi * j / m), zc + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / m)) for j in range(2 * m)]
    for n_ in (0, 1):                                                    # drums: elevation on top, windage at the left
        f = (lambda q: vertical([(AZ + h, p) for h, p in q])) if n_ == 0 else (lambda q: across(sorted([(-h, [(v, AZ + u) for u, v in p]) for h, p in q])))
        P.part("scope", f([(9, circ(0, zc, 8.6, 28)), (14.6, circ(0, zc, 8.6, 28))]))
        P.part("dial", f([(14.4, circ(0, zc, 9.2, 32)), (14.9, circ(0, zc, 9.8, 32)), (22.0, circ(0, zc, 9.8, 32))]))
        P.part("scope", f([(21.8, kn(10.2, .35, 24)), (22.3, kn(10.7, .4, 24)), (25.4, kn(10.7, .4, 24)), (26.0, kn(10.1, .3, 24))]), *[f([(25.3, circ(5.6 * math.cos(t), zc + 5.6 * math.sin(t), 1.5, 12)), (28, circ(5.6 * math.cos(t), zc + 5.6 * math.sin(t), 1.5, 12))]) for t in np.radians((90, 210, 330))])
    # rings, clamped at the left
    tube_ = turn_z([(a, 12.3), (b + 9, 12.3)], 40, 0, AZ)
    for x0, x1, sc in ((400, 421, (404.6, 415.4)), (440, 457, (448.5,))):
        P.part("mount", turn_z([(Z(x0), 14.2), (Z(x0) + .6, 14.9), (Z(x1) - .6, 14.9), (Z(x1), 14.2)], 44, 0, AZ), tube_)
        P.part("mount", body(round_poly([(Z(x0) + .3, AZ - 12.6), (Z(x1) - .3, AZ - 12.6), (Z(x1) - .3, AZ - 2.6), (Z(x0) + .3, AZ - 2.6)], .8, 2), -20.4, -11.0, .6), tube_)
        for x in sc: P.part("screw", turn_x([(-21.6, 2.8), (-21.2, 3.4), (-19, 3.4)], 18, Z(x), AZ - 7.4), box(Z(x) - 5, Z(x) + 5, -23, -20.9, AZ - 7.9, AZ - 6.9))
    # upright plate with its round window, foot, base on the receiver's left wall
    pl = [(Z(411), AX + 6), (Z(411), AX + 34), (Z(408.6), AX + 38), (Z(401), AX + 39.6), (Z(401), AZ - 9), (Z(456.6), AZ - 9), (Z(456.6), AX + 40), (Z(460), AX + 36), (Z(460), AX + 6)]
    P.part("mount", body(round_poly(pl, [0, 3, 3, 1, 0, 0, 1, 3, 0], 4), -20.4, -14.6, .7), turn_x([(-30, 10.2), (0, 10.2)], 36, Z(436), AX + 25.7), tube_)
    z0, z1 = BASE_Z
    P.part("mount", body(round_poly([(z0 + 3, AX + 2.4), (z1 - 2, AX + 2.4), (z1 - 2, AX + 11.6), (z0 + 3, AX + 11.6)], 1.2, 2), -26.0, -16.7, 1.0))
    P.part("mount", body(round_poly([(z0, AX - 8), (z1, AX - 8), (z1, AX + 3.4), (z0, AX + 3.4)], 1.0, 2), -24.0, -15.9, .8), turn_z([(z0 - 5, 16.2), (z1 + 5, 16.2)], 50, 0, AX), box(z0 - 5, z1 + 5, -16.2, 0, AX - 20, AX + 20))
    for z in (z0 + 12, z0 + 50, z1 - 10): P.part("screw", turn_x([(-24.7, 2.9), (-24.3, 3.5), (-22, 3.5)], 18, z, AX - 2.9), box(z - 5, z + 5, -26, -24.0, AX - 3.4, AX - 2.4))
    # the clamp at the rear: two screws against each other, the big slotted screw that holds the mount
    P.part("mount", body(round_poly([(z0 + 5, AX + 10), (z0 + 5, AX + 18), (z0 + 15, AX + 18), (z0 + 15, AX + 10)], [0, 1.4, 1.4, 0], 3), -25.4, -17.4, .7)); P.part("screw", turn_x([(-28.2, 2.0), (-27.8, 2.5), (-24, 2.5)], 16, z0 + 10, AX + 14.6), box(z0 + 5, z0 + 15, -30, -27.4, AX + 14.2, AX + 15.0))
    P.part("screw", turn_z([(z0 - 5, 3.4), (z0 + 5, 3.4)], 18, -21.8, AX + 8.4)); P.part("screw", along([(z, [(-21.8 + (r_ - (.45 if j % 2 else 0)) * math.cos(math.pi * j / 20), AX + 8.4 + (r_ - (.45 if j % 2 else 0)) * math.sin(math.pi * j / 20)) for j in range(40)]) for z, r_ in ((z0 - 10.6, 6.4), (z0 - 10, 7.0), (z0 - 4.6, 7.0), (z0 - 4, 6.4))]), box(z0 - 14, z0 - 9, -32, -10, AX + 7.7, AX + 9.1))


def script():
    P = Script()
    stock(P); receiver(P); guard(P); bolt(P); cocking(P); rounds(P); front(P); rear_sight(P); front_sight(P)
    if PU: telescope(P)
    return P.text()


def build(level):
    import sculta as SC
    import under_plate
    parts = [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]
    return under_plate.cleared(parts)


# --------------------------------------------------------------------------- the carried model: closed simple solids

def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (16, 10, 6, 4)[k]; b_ = .5 if k == 0 else 0; m = (13, 9, 6, 4)[k]
    S = ([59, 72, 120, 300, 600, 840, 890, 940, 1000, 1100, 1220, 1330, 1370, 1500, 1870, 2070, 2350, 2664], [66, 120, 840, 945, 1080, 1250, 1370, 2070, 2664], [70, 830, 950, 1370, 2070, 2664], [74, 850, 960, 1370, 2664])[k]
    s = lambda X: (ZA(X), oval(ST_T(X), ST_B(X), ST_W(X), n, 2.4 + 2.2 * min(max((X - 1230) / 170, 0), 1), 0, 2.4))
    P.part("wood_stock", along([s(X) for X in S])); P.part("wood_stock", along([(ZA(X), fore(X, 0, n)) for X in ((2668, 4160) if k < 3 else (2600, 4220))]))
    h = lambda X, w=None: (ZA(X), over(HG_T(X), SEAM(X) - 2, FW(X) - .2 if w is None else w, (10, 6, 4, 2)[k]))
    if k < 2: P.part("caps" if k == 0 else "wood_hguard", along([h(2546, 17.6), h(2664, 17.4)])); P.part("wood_hguard", along([h(2676), h(4101)])); P.part("caps", along([h(4101), h(4150)]))
    else: P.part("wood_hguard", along([h(2560), h(4150)]))
    b = lambda q, y0, y1, w: along([(ZA(X), oval(YA(q[0], y0), YA(q[0], y1), w, m, 2.3)) for X in q])
    if k < 3: P.part("bands", b(BAND1, 321, 478, 19.8)); P.part("bands", b(BAND2, 317, 461, 17.3))
    if k < 3: P.part("nose", along([(ZA(X), oval(SEAM(X) + .4, YA(X, 427), 15, m, 3)) for X in (4154, 4228)]))
    P.part("barrel", turn_z([(ZA(2205), 13.6), (ZA(2236), 11.4), (ZA(2560), 10.6), (ZA(2700), 8.8), (ZA(4150), 7.9), (MUZ, 7.6)] if k < 2 else [(ZA(2100), 13), (ZA(2600), 10), (MUZ, 7.8)], m, 0, AX), *([turn_z([(MUZ - 12, 3.95), (MUZ + 1, 3.95)], 10, 0, AX)] if k == 0 else []))
    P.part("receiver", turn_z([(ZR0, 15.8), (ZR1, 15.8), (ZR1 + 1, 14.2), (ZA(2206), 14.2)] if k < 2 else [(ZR0, 15.6), (ZA(2206), 14.6)], (24, 12, 7, 5)[k], 0, AX))
    P.part("receiver", body([(ZA(1503), AX - 6), (ZA(1503), AX + 11.4), (ZA(1530), AX + 15.2), (ZA(1572), AX + 15.2), (ZA(1572), AX - 6)], 7.6, 16.2, b_)); P.part("receiver", body([(ZA(1476), AX - 6), (ZR0 + 1, AX - 6), (ZR0 + 1, AX + 13.4), (ZA(1800), AX + 9.8), (ZA(1600), AX + 9.8), (ZA(1572), AX + 15.2), (ZA(1530), AX + 15.2), (ZA(1476), AX + 10.4)], -16.2, -8.4, 0))
    if k < 2:
        for s_ in (-1, 1): P.part("receiver", body([(ZA(1350), AX - 3), (ZA(1348), AX + 4.6), (ZA(1512), AX + 11.7), (ZA(1512), AX - 6)], *side(s_, 9.7, 16.3), 0))
    if k < 2:
        P.part("bolt", turn_z([(ZA(1530), 9.5), (ZR0 + 2, 9.5)], (16, 8)[k], 0, AX)); c, s_ = math.cos(RIB), math.sin(RIB); P.part("bolt", along([(ZA(X), [(p * c - q * s_, AX + p * s_ + q * c) for p, q in ((7, -4.9), (17.0, -4.9), (17.0, 4.9), (7, 4.9))]) for X in (1576, 1850)]))
        P.part("cocking", along([(ZA(X), [(-7.6, AX - 8), (7.6, AX - 8), (7.6, AX + h_ - 3), (4.6, AX + h_), (-4.6, AX + h_), (-7.6, AX + h_ - 3)]) for X, h_ in ((1366, 9.4), (1398, 14.4), (1522, 15.5))])); P.part("cocking", turn_z([(ZA(1299), 11.8), (ZA(1302), 12.4), (ZA(1314), 12.4), (ZA(1326), 6), (ZA(1370), 6)], (18, 9)[k], 0, AX))
    else: P.part("cocking", turn_z([(ZA(1300), 12), (ZA(1330), 8), (ZA(1560), 11)], m, 0, AX + 2))
    if k < 3:
        c = (12, 7, 4)[k]; kx, ky, kz = KNOB
        if PU: P.part("handle", across([(12, circ(kz, AX + 2, 6.2, c, .5, 4.6)), (21, circ(kz, AX + 2.4, 4.6, c))])); P.part("handle", tube([(q[0], q[1], kz) for q in ([(18, AX + 2.4), (27, AX + 0), (32, AX - 11), (kx, ky)] if k < 2 else [(20, AX + 2), (kx, ky)])], 4.4, (8, 6, 4)[k]))
        else: P.part("handle", across([(12, circ(kz, AX + 2, 6.2, c, .5, 4.6)), (21, circ(kz, AX + 2.8, 4.8, c)), (42, circ(kz, AX + 5.4, 4.3, c))]))
        P.part("handle", across([(kx + 10.4 * math.sin(t), circ(kz, ky, max(10.4 * math.cos(t), 2), (16, 8, 5)[k])) for t in np.radians(np.linspace(-78, 78, (9, 5, 3)[k]))]))
        g = [(1290, 592), (1303, 630), (1306, 667), (1322, 686), (1360, 697), (1512, 679), (1512, 556)]; i = [(1340, 600), (1318, 630), (1319, 656), (1332, 671), (1360, 679), (1476, 662), (1508, 622), (1482, 583)]
        if k == 2: g, i = [g[0], g[2], g[4], g[5], g[6]], [i[0], i[2], i[4], i[5], i[7]]
        P.part("guard", body(pts(g), -6.0, 6.0, 0), across([(-9, q := [(z, y + (4 if j in (0, len(i) - 1) else 0)) for j, (z, y) in enumerate(pts(i))]), (9, q)]))
        P.part("magazine", body(pts([(1508, 520), (1512, 680), (1562, 680), (1720, 639), (1900, 596), (1930, 584), (1966, 557), (2064, 548), (2064, 520)] if k < 2 else [(1508, 520), (1512, 680), (1900, 596), (1980, 550), (1980, 520)]), -10.0, 10.0, b_))
        P.part("rsight", body(pts([(2224, 312), (2224, 292), (2252, 292), (2300, 293), (2304, 311), (2440, 309), (2516, 306), (2541, 326), (2541, 350), (2272, 350), (2272, 322)]) if k < 2 else pts([(2224, 294), (2300, 294), (2541, 320), (2541, 350), (2272, 350)]), -9.0, 9.0, b_))
        P.part("rod", turn_z([(ZA(4200), 3.2), (ZA(4424), 3.2), (ZA(4430), 3.9), (ZA(4460), 3.6)] if k < 2 else [(ZA(4200), 3.2), (ZA(4460), 3.6)], (8, 5, 4)[k], 0, YA(4340, 444.1)))
    x, y, r, ri = HOOD
    if k < 2:
        P.part("fsight", turn_z([(ZA(4371), r), (ZA(4415), r)], (18, 8)[k], x, y), turn_z([(ZA(4300), ri), (ZA(4500), ri)], (16, 8)[k], x, y)); P.part("fsight", body([(ZA(4363), AX + 5), (ZA(4366), y - ri - .4), (ZA(4412), y - ri - .4), (ZA(4424), AX + 5)], -3.4, 3.4, 0))
        P.part("trigger", body(pts([(1380, 565), (1406, 565), (1380, 592), (1367, 624), (1374, 662), (1366, 666), (1353, 640), (1356, 602)] if k == 0 else [(1380, 565), (1406, 565), (1368, 624), (1370, 666), (1354, 620)]), -3.4, 3.4, 0))
    elif k == 2: P.part("fsight", body([(ZA(4356), AX + 5), (ZA(4356), y + r), (ZA(4412), y + r), (ZA(4420), AX + 5)], -4, 4, 0))
    if k == 0:
        P.part("fsight", box(ZA(4390), ZA(4397), -.9, .9, y - ri - .5, SIGHT))
        P.part("bplate", along([(ZA(X), oval(ST_T(X) + .4, ST_B(X) - .4, ST_W(X) + .4, 20, 2.4, .08)) for X in (58.5, 64, 80)]))
        for X, Y, tilt, w in ((701, 676, 13.6, ST_W(701)), (3498, 416, 0, FW(3498))):
            zc, yc = A((X, Y)); a = math.radians(tilt); P.part("slot", across([(-w - .3, q := [(zc + (math.copysign(13.5, math.cos(t)) + 6 * math.cos(t)) * math.cos(a) - 6 * math.sin(t) * math.sin(a), yc + (math.copysign(13.5, math.cos(t)) + 6 * math.cos(t)) * math.sin(a) + 6 * math.sin(t) * math.cos(a)) for t in np.linspace(.01, 2 * math.pi + .01, 13)[:-1]]), (w + .3, q)]))
        w = ST_W(1962) - 1.2; P.part("disc", across([(-w - 1.4, circ(ZA(1962), AX - 18, 6.4, 12)), (w + 1.4, circ(ZA(1962), AX - 18, 6.4, 12))]))
    if PU:
        Z = SX; a, b = Z(303), Z(464); m_ = (18, 10, 6, 4)[k]; z0, z1 = BASE_Z
        P.part("scope", turn_z([(a, 13.6), (Z(346), 13.6), (Z(347), 12.8), (Z(369), 12.8), (Z(370), 13.6), (Z(400), 13.6), (Z(401), 12.2), (b, 11.8)] if k == 0 else [(a, 13.6), (Z(400), 13.4), (b, 12)], m_, 0, AZ))
        P.part("mount", body([(Z(411), AX + 4), (Z(411), AX + 35), (Z(401), AX + 40), (Z(401), AZ - 4), (Z(457), AZ - 4), (Z(460), AX + 36), (Z(460), AX + 4)] if k < 2 else [(Z(408), AX + 4), (Z(408), AZ - 4), (Z(458), AZ - 4), (Z(458), AX + 4)], -20.2, -11.5, 0), *([turn_x([(-30, 10.2), (0, 10.2)], (14, 8)[k], Z(436), AX + 25.7)] if k < 2 else []))
        P.part("mount", box(z0, z1, -25, -15.8, AX - 7.6, AX + 11.4))
        if k < 2:
            for u, v in ((400, 421), (440, 457)): P.part("mount", turn_z([(Z(u), 14.8), (Z(v), 14.8)], (16, 9)[k], 0, AZ))
            zc = Z(388)
            for q, u, v, r_ in (("dial", 9, 22, 9.6), ("scope", 21.6, 26, 10.5)): c = (12, 7)[k]; P.part(q, vertical([(AZ + u, circ(0, zc, r_, c)), (AZ + v, circ(0, zc, r_, c))])); P.part(q, across([(-v, circ(zc, AZ, r_, c)), (-u, circ(zc, AZ, r_, c))]))
            P.part("screw", turn_z([(z0 - 10, 6.8), (z0 - 4, 6.8), (z0 - 3.8, 3.4), (z0 + 2, 3.4)], (10, 6)[k], -21.8, AX + 8.4))
        if k == 0: P.part("lens", turn_z([(a - .5, 11), (a + 2, 11)], 14, 0, AZ)); P.part("lens", turn_z([(b - 2, 9.8), (b + .5, 9.8)], 14, 0, AZ))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Wartime blue worn at the edges, bolt and cocking piece left bright and stained, shellacked birch: orange brown, dark blotches, the shellac rubbed off where it is held; caps of the handguard and nose cap blackened steel."""
    import surf as SF
    import surface_maps
    import sculta as SC
    import woods as WD
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T
    X_, Y_, Z_ = x * 1e3, y * 1e3, z * 1e3
    wood, dark, case, bul, lens = is_("wood_stock", "wood_hguard"), is_("inner"), is_("case", "case_stack"), is_("bullet", "bullet_stack"), is_("lens")
    fpv = "cocking" in names and "case" in names
    A_ = AO.copy()
    for q, v in ((case | bul | is_("clip", "follower"), .82), (is_("bolt", "handle", "cocking"), .72), (is_("trigger", "rod", "nose"), .6)): A_[q] = np.maximum(A_[q], v)
    c = np.zeros(p.shape)
    base = np.array((44., 45., 48.))
    c[:] = base
    for q, k in dict(receiver=1.0, barrel=.92, bands=1.02, rsight=.84, fsight=.84, guard=1.0, magazine=.94, screw=1.15, disc=.95, bplate=1.15, rod=.95, nose=.95, caps=.90, mount=.86, scope=.70).items(): c[is_(q)] = base * k
    for q, v in ((("bolt",), (84, 84, 84)), (("handle",), (78, 78, 78)), (("cocking",), (72, 72, 72)), (("trigger",), (66, 66, 66)), (("slot",), (76, 75, 72)), (("clip", "follower"), (84, 84, 82)), (("dial",), (96, 96, 95))): c[is_(*q)] = v
    c *= 1.1
    G_ = SC.load(str(_HERE / "work" / (TAG + ".glb")))
    part = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in G_ if f(q)]
    d = SF.edges(str(_HERE), part(lambda q: not q.startswith("wood") and q != "inner"), p, deg=26, reach=.0014)
    d[wood] = SF.edges(str(_HERE), part(lambda q: q.startswith("wood")), p[wood], deg=30, reach=.0014)
    k = wood & (Z_ > ZA(1290)) & (Z_ < ZA(2700)) & (Y_ > AX - 26)
    d[k] = np.maximum(d[k], .00055)                                                          # no pale line round the inlet for the action
    k = is_("barrel") & (np.abs(n[:, 2]) < .25) & (np.hypot(X_, Y_ - AX) > 6)
    d[k] = np.maximum(d[k], .0011)                                                           # the flat faces of a round barrel have no edges to wear
    steel = ~(wood | dark | case | bul | lens)
    c0 = c.copy()
    c = SF.metal(c, p, n, A_, d, noise, steel, 1.05, keep=show.kept); show.steel(steel, c0, .42, A_)
    for q, sheen, nicks, wear in ((is_("rsight", "fsight"), .8, .25, .55), (is_("receiver") & (n[:, 1] > .2), .95, .3, .5)):      # close to the eye: calm
        c = np.where(q[:, None], SF.metal(c0, p, n, A_, d, noise, q, sheen, nicks=nicks, wear=wear, halo=wear, keep=show.kept), c); show.steel(q, c0, .44, A_)
    k = is_("receiver") & (Z_ < ZA(1300)) & (n[:, 1] > .3)                                    # tang in front of the eye, its screw drawn on it
    c[k] = np.minimum(c[k], 56) * .84
    q = np.hypot(X_, (Z_ - ZA(1252)) * 1.07); i = k & (np.abs(q - 3.3) < .16); c[i] *= .62; show.deeper(i, .2); i = k & (q < 3.0) & (np.abs(X_ * .96 + (Z_ - ZA(1252)) * .28) < .28); c[i] *= .5; show.deeper(i, .4); c[k & (q < 3.1)] *= .93
    k = is_("bolt", "handle", "cocking")                                                     # stained by powder and oil
    t = 1 - .26 * SF.ss(.45, .78, noise(p[k], 55, 71)); c[k] *= t[:, None] * np.array([1.0, .985, .955]); show.dull(k, t)
    hx, hy, hr, hi = HOOD
    k = is_("fsight") & (np.abs(X_) < 2.1) & (Y_ > hy - hi - .6) & (Y_ < SIGHT + .3)
    c[k] = np.array([15., 15, 17]); show.dull(k, .4)                                                           # the post nearly black: a grey one is lost before grey walls
    k = is_("fsight") & (np.hypot(X_ - hx, Y_ - hy) < hi + .15) & ~k
    c[k] *= .55; show.dull(k, .5)
    r = np.hypot(X_, Y_ - AX)
    show.hole(c, is_("barrel") & (r < 4.05) & (Z_ > MUZ - 45), (11, 11, 12))
    show.hole(c, is_("bolt") & (r < 1.2) & (Z_ > FACE - 7), (14, 14, 15))
    if PU:
        k = is_("scope"); m_ = SF.metal(c0, p, n, A_, d, noise, k, .9, nicks=.1, wear=.5, halo=.5, keep=show.kept); show.steel(k, c0, .38, A_)      # the telescope is cared for
        c = np.where(k[:, None], m_ - .8 * np.maximum(0, m_ - m_.mean(1, keepdims=True).clip(0, 62)) * (d > .0006)[:, None], c)
        k = is_("mount") | (is_("screw") & (X_ < -15) & (Z_ > 100) & (Z_ < 215)); c = np.where(k[:, None], SF.metal(c0 * np.where(is_("screw"), .8, 1.)[:, None], p, n, A_, d, noise, k, .95, nicks=.25, wear=.45, halo=.45, keep=show.kept), c); show.steel(k, c0, .42, A_)
        k = is_("dial"); u = np.arctan2(X_, Z_ - SX(388)); v = np.arctan2(Y_ - AZ, Z_ - SX(388)); top = Y_ > AZ + 14                                                 # graduations round the drums
        t = np.where(top, u, v) / (2 * math.pi) * 48; h = np.where(top, Y_ - AZ, -X_); i = k & (np.abs((t % 1) - .5) < .11) & (h < np.where(np.round(t - .5) % 4 == 0, 19.4, 17.4)); c[i] *= .35; show.deeper(i, .15)
        if lens.any():
            q = p[lens]; g = np.clip(1 - np.hypot((q[:, 0] + .003) / .005, (q[:, 1] - AZ * 1e-3 - .003) / .004), 0, 1)
            c[lens] = np.array([16., 22, 34]) * (1.25 - .7 * np.hypot(q[:, 0], q[:, 1] - AZ * 1e-3) / .0107)[:, None] + np.array([72., 88, 112]) * (g ** 1.4)[:, None]; show.tell(lens, .45, .16)
    if wood.any():
        P_, Q, a, e = p[wood], n[wood], A_[wood], d[wood]
        zz, yy = Z_[wood], Y_[wood]
        B_ = P_ + np.stack([noise(P_, 24, 60 + i) - .5 for i in range(3)], -1) * (.018, .018, .05)
        hg = is_("wood_hguard")[wood]
        W = np.where(hg[:, None], SF.walnut(B_, Q, a, e, noise, (0, .0, 1), (.030, .02), 33, .5), SF.walnut(B_, Q, a, e, noise, (0, .06, 1), (.020, .05), 27, .55))
        blot = SF.ss(.42, .66, .5 * noise(P_ * (1, 1, .30), 30, 91) + .5 * noise(P_ * (1, 1, .09), 105, 92))[:, None]
        W = W * (1.16, .90, .66) * (1 - blot * np.array([.48, .56, .57]))                    # shellac on birch: orange where it is thin, nearly brown black in the blotches
        W[hg] *= (.92, .84, .82)
        g = lambda a_, b_, s: np.exp(-((zz - (a_ + b_) / 2) / ((b_ - a_) / 2)) ** 2) * s
        W = WD.settle(W, "mosin", not fpv, GAIN[not fpv])
        W = SF.used_wood(W, P_, Q, a, e, noise, 63, steel=p[steel][::7], hands=np.maximum(g(ZA(950), ZA(1290), 1.), g(ZA(2050), ZA(2600), .6)), used=.85, keep=show.kept)
        W = WD.settle(W, "mosin", not fpv, GAIN[not fpv])                                    # orange shellac (woods.py)
        if not fpv:                                                                          # butt plate on the levels that have none
            s_ = (zz < ZA(68)) & (Q[:, 2] < -.5)
            W[s_] = base * (.4 + .6 * a[s_])[:, None]
        c[wood] = np.clip(W, 0, 235); show.wood(wood, A_)
        if not fpv: k = wood.copy(); k[wood] = s_; show.tell(k, .30 * A_[k] ** .8, .50)
    if case.any():
        c[case] = np.array([150., 108, 72]) * ((.88 + .12 * noise(p[case], 260, 3)) * (.45 + .55 * A_[case]))[:, None] + (SF._studio_spec(n[case], np.full(case.sum(), .4)) * 24)[:, None]; show.brass(case, np.broadcast_to([150., 108, 72], (case.sum(), 3)), p, A_, noise)      # copper-washed steel
    if bul.any():
        c[bul] = np.array([158., 112, 78]) * ((.88 + .12 * noise(p[bul], 260, 3)) * (.45 + .55 * A_[bul]))[:, None] + (SF._studio_spec(n[bul], np.full(bul.sum(), .4)) * 26)[:, None]; show.brass(bul, np.broadcast_to([158., 112, 78], (bul.sum(), 3)), p, A_, noise)

    def mark(sel, text, u, v, asp, k_=.55, col=None):
        """Struck letters; col: filled with paint."""
        s = sel & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if s.any():
            t = SF.stamp(text, u[s], v[s], asp) * k_
            c[s] = c[s] * (1 - t[:, None]) + np.array((20., 20, 21) if col is None else col, float) * t[:, None]
            show.deeper(s, .2 * t)
    if not fpv:                                                                              # the hole of the sling slots is only painted on the carried model
        for X, Y, tilt in ((701, 676, 13.6), (3498, 416, 0)):
            zc, yc = A((X, Y)); a = math.radians(tilt); u, v = (Z_ - zc) * math.cos(a) + (Y_ - yc) * math.sin(a), -(Z_ - zc) * math.sin(a) + (Y_ - yc) * math.cos(a)
            show.hole(c, is_("slot") & (np.abs(u) < 9.4) & (np.abs(v) < 2.7) & (np.abs(n[:, 0]) > .6), (12, 11, 10))
    if fpv:
        # on the barrel's shank, read from behind the butt: year and number, between them the arsenal's star
        arc = np.arctan2(X_, Y_ - AX) * 14.3; shank = is_("receiver") & (Z_ > ZA(2062)) & (Z_ < ZA(2204)) & (n[:, 1] > .3)
        line = lambda t, zc, w, h: mark(shank, t, arc / w + .5, (zc - Z_) / h + .5, w / h, .6)
        line("1942", ZA(2138), 10.5, 4.0); line("PC 2417", ZA(2100), 16.5, 3.4)
        zc = ZA(2176); u, v = arc, Z_ - zc; q = np.hypot(u, v); t = np.arctan2(u, v); f = np.abs(((t / (2 * math.pi / 5) + .5) % 1) - .5) * 2; star = 4.4 * (1 - .60 * f)
        i = shank & (q < star); c[i] *= .55; show.deeper(i, .12)
        rb = is_("bolt") & (n[:, 0] > .4) & (np.hypot(X_, Y_ - AX) > 13); mark(rb, "PC 2417", (Z_ - ZA(1715)) / 24., (AX + 4.6 - Y_) / 4.4, 5.4, .5)
        leaf = is_("rsight") & (n[:, 1] > .8) & (np.abs(X_) < 6.2) & (Y_ < SIGHT - 3)       # scale on the leaf: hundreds of metres
        for i in range(17):
            z0 = ZA(2312) + i * 2.9; s_ = -1 if i % 2 else 1; t = leaf & (np.abs(Z_ - z0) < .17) & (np.abs(X_) > (4.7 if i % 2 else 3.9)); c[t] = c[t] * .5 + np.array([140., 141, 142]) * .5; show.deeper(t, .08)
            if i % 2 == 0: mark(leaf & (X_ * s_ < 3.8), str(3 + i), (X_ + 1.9) / 3.8, (z0 + 1.2 - Z_) / 2.4 + .5, 1.5, .6, (146, 147, 148))
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)
