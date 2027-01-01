"""g43.py : Gewehr 43 (item 262, Sabre Squadron), made new from photos 2026-12-28 at real size, 1,130 mm.
A(X, Y) = a pixel of the right side view in rifle.jpg (Commons `Gewehr43Rifle.jpg`: one rifle from the right, above, the left and below, 3,000 pixels), .4039 mm; widths from its view from above.
Millimetres, x right, y up, z to the muzzle. The game's rifle is turned half round (muzzle to -z): FRAMES turns ours. Bore at y = 40, trigger at z = -12, as near to the game's hands as the real shape allows.
Parts: `gunlock` = the bolt carrier with its knob at the left and the bolt: the whole dark cover over the magazine goes back 92 mm (the game's 67); `safety` = the lever at the back; `magazine` with its upper rounds.
Sights: notch and post 34 above the bore, as measured."""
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

TAG = "g43"
ROOT = "w_g43"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.2, "fsight": 1.8, "receiver": 1.35, "carrier": 1.35, "knob": 1.3, "bolt": 1.0, "safety": 1.2, "trigger": .8, "guard": .7, "frame": .5, "nose": .7, "barrel": .55, "wood_stock": .5, "wood_hguard": .7,
         "bplate": .22, "mag": .8, "case": .6, "bullet": .6, "screw": .9, "rod": .5}
GAIN = (1.1, 1.8)
CREASE = {"wood_stock": 32, "wood_hguard": 32}

AX = 40.0
SIGHT = AX + 34.0
U = .4039
B0 = -355.0
A = lambda q: (B0 + (q[0] - 98) * U, AX + (185.5 - q[1]) * U)
Z = lambda X: A((X, 0))[0]
Y = lambda y, x=0: A((x, y))[1]
O.setup(A, Z, Y)
TX = lambda y: (y - 646) * U                                             # view from above: x of a row

MUZ = Z(2896)
TRAVEL = 92.0
AHEAD = 200.0                                                            # mm the rifle lies further forward when aimed than the game's
SEAMH = AX - 2.0                                                         # seam of the handguard
ZR0, ZC0, ZC1, ZS1 = Z(838), Z(1218), Z(1431), Z(1655)                   # rear end of the receiver; the carrier; front end of the rear sight's base
HOOK = (-26.0, AX + 28.0, Z(1240))                                       # the knob

ST_T = curve([A(q) for q in ((100, 279), (129, 277), (200, 270), (300, 262), (400, 253), (500, 245), (560, 239), (600, 235.5), (625, 234), (645, 236), (660, 241), (680, 252), (695, 259), (708, 261), (725, 259), (745, 251), (770, 240), (790, 229.5), (805, 220), (818, 212), (828, 203), (835, 191), (840, 184))]
             + [(z, AX + .9) for z in (-52, -20, 60, 150)] + [(Z(1500), AX - .4), (Z(1660), SEAMH), (400, SEAMH), (562, SEAMH)])
ST_B = curve([A(q) for q in ((110, 562), (135, 560.5), (175, 553.5), (250, 528), (300, 510), (400, 474), (500, 438), (560, 417.5), (590, 409), (612, 406), (630, 407), (645, 412), (660, 420), (680, 431), (692, 433), (705, 431), (720, 422), (735, 405), (750, 384), (765, 367), (780, 354), (800, 341), (830, 332),
             (860, 328), (900, 326), (1000, 325), (1100, 323), (1180, 321), (1215, 320), (1235, 315), (1260, 307), (1290, 301.5), (1330, 299), (1400, 297), (1460, 295.5), (1600, 291), (1800, 281), (2000, 266), (2150, 256), (2300, 248), (2366, 244))])
ST_W = curve([(-355, 19.4), (-345, 20.3), (-250, 20.5), (-160, 20.1), (-110, 19.6), (-82, 20.2), (-55, 22.0), (0, 23.0), (100, 24.4), (200, 23.7), (280, 22.7), (420, 20.4), (562, 17.2)])
HG_T = curve([A(q) for q in ((1654, 118), (1700, 116.6), (1900, 115.2), (2100, 115), (2300, 115.6), (2364, 116.6))])
REAR = [(175, 232), (129, 277), (98, 308.5), (94.5, 318), (96, 332), (104, 385), (112, 440), (119, 505), (125, 547), (130, 556), (138, 561.5), (190, 610)]
FRONTL = [(129, 225), (130, 278), (135, 330), (150, 420), (165, 510), (180, 553), (190, 610)]


def _flip(p, n):
    """The game's rifle points to -z."""
    p, n = np.array(p, float), np.array(n, float)
    return p * (-1, 1, -1), n * (-1, 1, -1)


def _same(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_flip, {"fpv_weapon": None, "gunlock": ["carrier", "knob", "bolt"], "cock": ["trigger"], "safety": ["safety"], "magazine": ["mag", "case", "bullet"]}),
          "world": (_same, {ROOT: None, "mag1": ["mag"]})}


# --------------------------------------------------------------------------- wood

def sec(z, n=44, k=0.0):
    """Section of the stock: egg-shaped at the butt, flat on top with straight sides along the action, round below."""
    t = min(max((z + 82) / 34, 0), 1)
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


W0, W1 = Z(1192), Z(1456)                                                # the well for the magazine


def stock(P):
    S = [B0 + .4, -353, -350, -346, -341, -330, -300, -260, -220, -190, -170, -155, -146, -138, -131, -124, -117, -110, -103, -96, -89, -82, -75, -69, -64, -60.6, -57.8, -55, -50, -40, 0, 50, 80, 88, 96, 106, 118, 135, 170, 220, 274, 282, 340, 420, 500, Z(2364)]
    ro = across([(-60, q := [A(u) for u in REAR] + [(B0 - 40, AX - 230), (B0 - 40, AX + 10)]), (60, q)]); fl = [A(u) for u in FRONTL]
    front_ = across([(-60, q := fl + [(B0 - 40, AX - 230), (B0 - 40, AX + 10)]), (60, q)]); back_ = across([(-60, q := fl + [(B0 + 160, AX - 230), (B0 + 160, AX + 10)]), (60, q)])
    cuts = [front_, box(ZR0 + 1, ZS1 - .2, -17.6, 17.6, AX - 30, 130), box(W0, W1, -14.8, 14.8, AX - 90, AX - 20), box(-40, 6, -4.6, 4.6, AX - 90, AX - 40),
            across([(13.4, q := round_poly([(Z(800), 130), (Z(806), Y(219)), (Z(1121), Y(219)), (Z(1125), 130)], [0, 1, 2.4, 0], 3)), (60, q)]),                      # inlet for the telescope's rail at the right
            across([(20.4, q := round_poly([(Z(790), 130), (Z(802), Y(235)), (Z(1118), Y(235)), (Z(1127), Y(226)), (Z(1127), 130)], [0, 3, 3, 1, 0], 3)), (21.4, q), (60, q)]),
            box(Z(503), Z(514), -60, 60, Y(367), Y(306)),                                                                                                  # slot of the sling, a hollow round it at the right
            across([(17.6, q := round_poly([(Z(501), Y(377)), (Z(566), Y(371)), (Z(600), Y(352)), (Z(604), Y(330)), (Z(570), Y(300)), (Z(501), Y(296))], [2, 5, 6, 6, 5, 2], 3)), (60, q)])]
    P.part("wood_stock", along([(z, sec(z)) for z in S]), *cuts)
    P.part("bplate", along([(z, sec(z, 44, .45)) for z in S if z <= -300]), ro, back_)
    for y in (368,): z, y_ = A((116, y)); P.part("screw", turn_x([(-21.6, 2.6), (-21.0, 3.2), (21.0, 3.2), (21.6, 2.6)], 18, z, y_))
    h = lambda z, k=0.0: (z, over(HG_T(z) - k, SEAMH, ST_W(z) - .2 - k, 30))
    P.part("wood_hguard", along([h(ZS1 + .4, .9), h(ZS1 + 1.4), h(340), h(420), h(500), h(Z(2363))]), turn_z([(260, 12.0), (580, 12.0)], 30, 0, AX), *[box(Z(a), Z(b), -40, 40, AX - 9, Y(179.6)) for a, b in ((2167, 2203), (2260, 2296))])
    P.part("inner", turn_z([(ZS1, 11.4), (562, 11.4)], 20, 0, AX)); P.part("inner", box(Z(2150), Z(2310), -15.0, 15.0, AX - 2.6, AX + 4))
    # dark filling of the inlet, walls of the well
    P.part("inner", box(ZR0 + 1.4, W0 - 1, -17.4, 17.4, AX - 29.8, AX - 3.6)); P.part("inner", box(W1 + 1, ZS1 - .4, -17.4, 17.4, AX - 29.8, AX - 3.6))
    for s in (-1, 1): P.part("inner", box(W0 - 1, W1 + 1, *side(s, 14.0, 14.7), AX - 42.6, AX - 3.6))
    # cross bolt
    z, y = A((1561, 243)); w = ST_W(z)
    for s in (-1, 1): P.part("screw", turn_x([(s * (w - 2), 7.3), (s * (w + .3), 7.3), (s * (w + .7), 6.8)][::s], 30, z, y), turn_x([(s * (w - .6), 4.0), (s * (w + 2), 4.0)][::s], 20, z, y)); P.part("screw", turn_x([(s * (w - 1), 3.2), (s * (w - .1), 3.2), (s * (w + .2), 2.6)][::s], 18, z, y))


# --------------------------------------------------------------------------- action

def receiver(P):
    # rear cap, behind it the pin of the recoil spring; ribbed cover over which the carrier slides back
    ar = lambda w, yt, k=0.0: arch(w - k, yt - k, AX - 3.6, 17)
    P.part("receiver", along([(ZR0, ar(16.6, AX + 11.6, .5)), (ZR0 + .8, ar(16.6, AX + 12.4)), (Z(860), ar(16.6, AX + 12.7)), (Z(863), ar(16.0, AX + 12.4))])); P.part("receiver", turn_z([(Z(831), 2.8), (Z(832), 3.3), (Z(840), 3.3)], 18, 0, Y(179)))
    for s in (-1, 1): P.part("receiver", body(round_poly([(ZR0 + 2.6, AX - 3.6), (Z(862), AX - 3.6), (Z(862), AX + 5), (ZR0 + 2.6, AX + 5)], [0, 0, 1, 1], 2), *side(s, 15.4, 18.4), .6))
    h = [(18.4, AX - 3.6), (18.4, AX + .9), (17.6, AX + 1.7), (14.9, AX + 1.7), (14.5, AX + 4.4), (13.4, AX + 5.4), (11.7, AX + 5.6), (11.2, AX + 9.4), (10.2, AX + 11.3), (8.2, AX + 12.4)]
    P.part("receiver", along([(z, h + [(-x, y) for x, y in h[::-1]]) for z in (Z(862), ZC0 + 1.2)]))
    P.part("receiver", body(O.CA.smooth([A(q) for q in ((957, 153), (975, 150.4), (1010, 149.8), (1100, 151), (1170, 153.4), (1200, 156), (1209, 153.6), (1208, 157), (1196, 158.6), (1100, 157), (957, 157))], 2), -6.8, 6.8, .3))
    z, y = A((963, 145.6)); P.part("receiver", body(O.CA.smooth([(z + 4.6 * math.cos(a), y + 3.4 * math.sin(a) + .4) for a in np.linspace(-1.9, 2.5, 9)] + [(z + 3.2 * math.cos(a), y + 2.1 * math.sin(a) + .4) for a in np.linspace(2.5, -1.7, 9)], 1), -3.4, 3.4, .2))
    # walls under the carrier, face of the chamber
    for s in (-1, 1): P.part("receiver", body([(ZC0, AX - 13), (ZC1 + 2, AX - 13), (ZC1 + 2, AX - 2.7), (ZC0, AX - 2.7)], *side(s, 14.6, 18.3), .4))
    P.part("inner", turn_z([(ZC1 + .5, 10.4), (ZC1 + 1.0, 10.4)], 28, 0, AX)); P.part("receiver", body([(W1 - 4, AX - 12), (W1 + 1.6, AX - 12), (W1 + 1.6, AX - 4.2), (W1 - 2, AX - 6)], -14.4, 14.4, .3))
    # rail for the telescope
    P.part("rail", body(round_poly([(Z(843), Y(215)), (Z(848), Y(219.4)), (Z(1118), Y(219.4)), (Z(1118), Y(194.4)), (Z(850), Y(194.4)), (Z(843), Y(200))], [1.4, 1.4, .8, .8, 1.4, 1.4], 2), 12.6, 21.4, .7), across([(20.4, q := round_poly([(Z(983), 0), (Z(1018), 0), (Z(1018), 80), (Z(983), 80)], 0, 1)), (30, q)]))
    # base of the rear sight on the barrel, with its bright lower edge
    b = lambda X, w, yt: (Z(X), arch(w, yt, AX - 3.4, 23))
    P.part("receiver", along([b(1431.4, 18.0, AX + 18.2), b(1433.4, 18.6, AX + 18.8), b(1652, 18.6, AX + 18.8), b(1655, 18.0, AX + 18.2)]), turn_z([(ZC1 - 2, 10.6), (ZC1 + 6, 10.6)], 28, 0, AX))
    P.part("receiver", body(round_poly([A(q) for q in ((1428, 191), (1440, 178.6), (1654, 178.6), (1654, 191))], [0, 1, .6, 0], 2), -19.1, 19.1, .5), box(0, 400, -17.8, 17.8, 0, 200))


def carrier(P):
    """All of it goes back: ribbed at the front, the block with the knob behind, runners below."""
    a = lambda X, r, k=0.0: (Z(X), [(-r + k, AX - 2.4)] + [((r - k) * math.cos(t), AX + (r - k) * math.sin(t)) for t in np.linspace(math.pi, 0, 27)] + [(r - k, AX - 2.4)])
    hollow = along([(z, h_ := [(-14.0, AX - 9), (-14.0, AX + 4), (-9, AX + 13.4), (9, AX + 13.4), (14.0, AX + 4), (14.0, AX - 9)]) for z in (ZC0 - 2, Z(1423))])
    P.part("carrier", along([a(1252, 18.5), a(1403, 18.5), a(1408, 20.2), a(1428, 20.2), a(1431, 20.0, .6)]), hollow)
    P.part("carrier", along([(z, round_poly([(-18.7 + k, AX - 2.4), (-18.7 + k, AX + 12.6), (-9.7, AX + 22.4 - k), (18.7 - k, AX + 22.4 - k), (18.7 - k, AX - 2.4)], [0, 1, 1, 1.4, 0], 3)) for z, k in ((ZC0, .5), (ZC0 + .7, 0), (Z(1261), 0), (Z(1262.6), .5))]), hollow)
    P.part("carrier", body(round_poly([A(q) for q in ((1250, 191.4), (1429, 191.4), (1431, 181), (1270, 180), (1262, 174), (1250, 174))], [0, .6, 1, 6, 1, 0], 4), -19.2, 19.2, .6), box(0, 400, -17.6, 17.6, 0, 200))
    r = " | rot(-45,0,0) | move(%.3f,%.3f,%.3f)" % (HOOK[2], 14.6, AX + 16.6)                    # knob: a cup on a stem, upward to the left
    P.part("knob", turn_y([(0, 4.4), (5.5, 3.9), (10.5, 4.6), (12.5, 6.4), (14.5, 7.1), (17, 6.9), (18.4, 5.9)], 28) + r, turn_y([(13.5, 3.4), (18.0, 4.6), (19.4, 4.9)], 22) + r)
    P.part("bolt", turn_z([(Z(1300), 9.4), (ZC1 + 2.4, 9.4), (ZC1 + 3.2, 8.6)], 32, 0, AX), turn_z([(ZC1 + 1.6, 6.2), (ZC1 + 6, 6.2)], 22, 0, AX)); P.part("bolt", body([(Z(1228), AX - 9.6), (ZC1 + 1, AX - 9.6), (ZC1 + 1, AX), (Z(1228), AX)], -8.0, 8.0, .8), turn_z([(ZC1 - 3, 8), (ZC1 + 6, 8)], 22, 0, AX))


GUARD = [(899, 322), (903.6, 334), (904, 350), (903.4, 366), (910, 383), (925, 398.4), (946, 409.6), (975, 415), (1004, 414.4), (1028, 403), (1042, 387), (1052.4, 366), (1052.6, 347), (1049, 334), (1046, 322)]
TRIG = [(930, 318), (967, 318), (962, 333), (951, 342), (946, 356), (948, 374), (955, 391), (966, 403), (961, 407), (950, 399), (941, 384), (937.4, 366), (938, 348), (934, 334)]


def under(P):
    # black frame round the well, let into the stock's underside, its screw; guard, trigger, catch of the magazine
    zs = [(Z(X), w) for X, w in ((1183, 11.0), (1192, 16.0), (1205, 18.2), (1300, 18.6), (1400, 18.6), (1480, 18.2), (1500, 14.6), (1520, 10.6), (1536, 6.0), (1541, 3.0))]
    P.part("frame", inlay(zs, .5, n=13), box(W0 + .4, W1 - .4, -14.4, 14.4, AX - 90, AX)); z = Z(1512); y = ST_B(z); P.part("screw", turn_y([(y - 1.2, 4.6), (y - .8, 5.2), (y + 3, 5.2)], 24, 0, z), box(z - .8, z + .8, -7, 7, y - 4, y - .5))
    zs = [(Z(X), 5.4) for X in (880, 905, 1000, 1060, 1100)]; P.part("frame", inlay(zs, .5, n=7))
    p = np.array(O.smooth(GUARD, 3)); g = np.gradient(p, axis=0); n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    P.part("guard", body([tuple(u) for u in np.vstack([p + n * 1.25, (p - n * 1.25)[::-1]])], -6.4, 6.4, .9, 2))
    P.part("trigger", body(soft(TRIG, .4, 2, 3), -4.0, 4.0, .9, 2))
    P.part("frame", body(O.CA.smooth([A(q) for q in ((1172, 318), (1180, 330), (1186, 338), (1194, 337), (1200, 326), (1202, 316))], 2), -5.0, 5.0, .8))
    # safety at the back: axle, bent to the left, plate for the thumb
    P.part("safety", tube([(0, Y(209), Z(842)), (-.6, Y(209), Z(832)), (-3, Y(208.6), Z(824)), (-8, Y(208), Z(819)), (-15, Y(207), Z(817)), (-21, Y(206.4), Z(817.5))], 2.9, 14)); P.part("safety", body(round_poly([(Z(804), Y(214)), (Z(837), Y(214)), (Z(838), Y(202)), (Z(805), Y(199))], 1.6, 3), -30.0, -18.4, 1.0))


TILT = math.atan(.151)
MR = lambda y: 1239 - (433 - y) * .151                                   # rear and front edge of the magazine
MF = lambda y: 1466 - (400 - y) * .118


def magazine(P):
    q = lambda k: [A((MR(205) + k, 205)), A((MF(205) - k, 205)), A((MF(399) - k, 399)), A((MR(432) + k, 432))]
    mouth = across([(-10.6, m_ := [A((MR(205) + 9, 190)), A((MF(205) - 6, 190)), A((MF(236) - 6, 236)), A((MR(236) + 9, 236))]), (10.6, m_)])
    P.part("mag", body(round_poly(q(0), [1.2, 1.2, .6, .6], 3), -12.2, 12.2, 1.4, 2), mouth)
    e = lambda t, y: MR(y) + (MF(y) - MR(y)) * t
    for s in (-1, 1):
        for t0, t1 in ((.105, .165), (.31, .365), (.50, .555), (.80, .855)): P.part("mag", body(round_poly([A((e(t0, 238), 238)), A((e(t1, 238), 238)), A((e(t1, 404), 404)), A((e(t0, 404), 404))], 1.0, 3), *side(s, 11.8, 13.2), .6))
        P.part("mag", body([A((e(.665, 238), 238)), A((e(.70, 238), 238)), A((e(.70, 402), 402)), A((e(.665, 402), 402))], *side(s, 11.8, 12.9), .4))
        P.part("mag", body([A((MR(236), 236)), A((e(.065, 236), 236)), A((e(.065, 430), 430)), A((MR(431), 431))], *side(s, 11.6, 12.8), .4))
    P.part("mag", body(round_poly([A(u) for u in ((1238, 429.4), (1466, 395.6), (1468, 401), (1462, 404.4), (1240, 437.4))], [.6, .8, .8, .8, .8], 2), -14.2, 14.2, .8))
    # upper rounds, nose up, in two columns
    ca, sa = math.cos(TILT), math.sin(TILT); z0, y0 = A((MR(218) + 14, 0))[0], AX - 18.0
    for i in range(4):
        s = 1 if i % 2 == 0 else -1; x = s * 5.6; dy = -6.2 * i
        rot_ = " | rot(0,%.3f,0) | move(%.3f,0,%.3f)" % (-math.degrees(TILT), z0 + dy * sa * -1, y0 + dy * ca)
        P.part("case", turn_z([(0, 5.3), (.3, 5.95), (1.2, 5.95), (1.5, 5.1), (2.6, 5.1), (3.6, 5.95), (46.2, 5.45), (49.2, 4.55), (57, 4.5)], 18 if i < 2 else 14, x, 0) + rot_)
        P.part("bullet", turn_z([(54, 4.1), (58, 4.1), (64, 3.8), (70, 2.9), (75, 1.7), (78.5, .8), (79.5, .3)], 14, x, 0) + rot_)


# --------------------------------------------------------------------------- front

def front(P):
    P.part("barrel", turn_z([(ZS1 - 1, 12), (Z(1700), 11), (Z(2440), 7.6), (Z(2700), 7.45), (Z(2700) + .1, 7.25), (MUZ - 1.4, 7.2), (MUZ - .4, 6.8), (MUZ, 5.8)], 38, 0, AX), turn_z([(MUZ - 40, 4.0), (MUZ - 1.2, 4.0), (MUZ + 1, 5.0)], 24, 0, AX))
    n = lambda X, yt, yb, w, k=0.0: (Z(X), oval(yt - k, yb + k, w - k, 44, 3.2, 0, 2.6))
    P.part("nose", along([n(2364.5, Y(132), Y(244), 16.4, .6), n(2366, Y(131.4), Y(244.4), 16.4), n(2400, Y(131.4), Y(244), 16.0), n(2409, Y(134), Y(243.8), 15.9), n(2413, Y(142), Y(243.6), 15.8), n(2416, Y(151), Y(243.4), 15.7), n(2458, Y(153), Y(242), 14.6), n(2461.6, Y(154.4), Y(241), 14.0, .4)]), turn_z([(Z(2440), 8.2), (Z(2470), 8.2)], 30, 0, AX), box(Z(2437), Z(2445), 12, 20, Y(226), Y(218)))
    P.part("nose", body(round_poly([A(q) for q in ((2287, 219), (2366, 219), (2366, 228), (2287, 228))], [1.4, 0, 0, 1.4], 3), 14.6, 17.9, .4)); P.part("screw", turn_x([(16, 1.9), (18.6, 1.9), (19.0, 1.4)], 14, *A((2289, 223.4))))
    z, y = A((2385, 208)); P.part("nose", tube([(-14.6, y + 9, z), (-19, y + 9, z), (-21.6, y + 6.6, z), (-21.6, y - 6.6, z), (-19, y - 9, z), (-14.6, y - 9, z)], 2.0, 10))                       # loop for the sling at the left
    P.part("rod", turn_z([(Z(2458), 2.0), (Z(2577), 2.0), (Z(2579), 3.1), (Z(2633), 3.1), (Z(2635), 2.6)], 18, 0, Y(226.6)), box(Z(2596), Z(2622), -.9, .9, Y(240), Y(212)))
    # front sight: ring, web, hood with the blade
    P.part("fsight", turn_z([(Z(2795), 8.1), (Z(2797), 8.8), (Z(2865), 8.8), (Z(2867), 8.2)], 40, 0, AX), turn_z([(Z(2790), 7.0), (Z(2870), 7.0)], 24, 0, AX))
    P.part("fsight", body(round_poly([A(q) for q in ((2796, 176), (2866, 176), (2866, 136), (2827, 136), (2826, 129), (2797, 160))], [0, 0, 0, 0, .6, .8], 2), -4.6, 4.6, .8), turn_z([(Z(2790), 8), (Z(2870), 8)], 24, 0, AX))
    a, b = Z(2826), Z(2873.6); tun = lambda w, yt, yb: [(-w, yb), (w, yb)] + [(w * math.cos(t), yt - w + w * math.sin(t)) for t in np.linspace(0, math.pi, 21)]
    P.part("fsight", along([(a, SH.inset(ccw(tun(9.3, Y(82.6), Y(137))), .3)), (a + .5, tun(9.3, Y(82.6), Y(137))), (b - .5, tun(9.3, Y(82.6), Y(137))), (b, SH.inset(ccw(tun(9.3, Y(82.6), Y(137))), .3))]), along([(z, tun(8.0, Y(86), Y(132.6))) for z in (a - 2, b + 2)]))
    P.part("fsight", body(round_poly([(ZF_ - 6, Y(134)), (ZF_ + 6, Y(134)), (ZF_ + 4, SIGHT - .3), (ZF_ + 3, SIGHT), (ZF_ - 4, SIGHT), (ZF_ - 4.6, SIGHT - .5)], [0, 0, .3, .2, .2, .2], 2), -1.05, 1.05, .15))


ZF_ = Z(2850)


def rear_sight(P):
    # cheeks at both ends, the leaf with its slide, the plate with the notch
    for s in (-1, 1):
        P.part("rsight", body(round_poly([A(q) for q in ((1434, 179), (1453, 112), (1461, 112), (1464, 136), (1476, 142), (1476, 150))], [0, 1, 1, 3, 2, 0], 3), *side(s, 9.8, 17.8), .5), turn_z([(100, 17.0), (300, 17.0)], 30, 0, AX))
        P.part("rsight", body(round_poly([A(q) for q in ((1586, 142), (1603, 134), (1612, 110), (1624, 105), (1636, 109), (1654, 138), (1654, 150), (1586, 150))], [0, 3, 3, 4, 4, 1, 0, 0], 3), *side(s, 8.6, 12.0), .5), turn_z([(100, 17.0), (300, 17.0)], 30, 0, AX))
        P.part("rsight", turn_x([(s * 11.6, 4.9), (s * 12.2, 5.6), (s * 17.0, 5.6), (s * 17.6, 5.0)][::s], 28, *A((1478, 115)))); P.part("screw", turn_x([(s * 11, 2.0), (s * 12.5, 2.0), (s * 12.8, 1.6)][::s], 14, *A((1624, 120))))
    P.part("rsight", body(round_poly([A(q) for q in ((1457, 109), (1610, 114.4), (1632, 116), (1632, 125), (1610, 126), (1457, 121))], [.4, 0, 1.4, 1.4, 0, .4], 2), -6.6, 6.6, .5)); P.part("rsight", body(round_poly([A(q) for q in ((1467, 105.6), (1489, 106.4), (1489, 126), (1467, 125))], .8, 2), -12.0, 12.0, .5))
    P.part("rsight", body(round_poly([(Z(1448), Y(118)), (Z(1459), Y(118)), (Z(1457.6), SIGHT), (Z(1446), SIGHT)], [0, 0, .4, .4], 2), -14.6, 14.6, .4), along([(Z(X), [(-1.9, SIGHT + 3), (-1.9, SIGHT - 1.4)] + [(-1.9 * math.cos(t), SIGHT - 1.4 - 1.9 * math.sin(t)) for t in np.linspace(.3, math.pi - .3, 7)] + [(1.9, SIGHT - 1.4), (1.9, SIGHT + 3)]) for X in (1440, 1466)]))
    P.part("rsight", body([A(q) for q in ((1470, 150), (1470, 136), (1560, 130.6), (1600, 133), (1600, 150))], -7.6, 7.6, .8), turn_z([(100, 17.0), (300, 17.0)], 30, 0, AX))


def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (18, 10, 6, 4)[k]; m = (14, 9, 6, 4)[k]
    S = ([B0 + .6, -346, -300, -220, -165, -146, -131, -117, -103, -89, -75, -62, -52, 0, 80, 98, 118, 150, 280, 420, 560], [B0 + .6, -240, -160, -131, -112, -84, -55, 80, 120, 280, 560], [B0 + .6, -160, -122, -60, 100, 560], [B0 + .6, -130, -55, 110, 560])[k]
    P.part("wood_stock", along([(z, oval(ST_T(z) - (1.5 if -56 < z < 270 else 0), ST_B(z), ST_W(z), n, 2.35 + min(max((z + 82) / 34, 0), 1) * 3, 0, 2.45)) for z in S]), *([across([(-60, q := [A(u) for u in ((175, 232), (129, 277), (95, 312), (112, 440), (127, 556), (140, 620))] + [(B0 - 40, AX - 230), (B0 - 40, AX + 10)]), (60, q)])] if k < 2 else []), *([across([(14, q := [(Z(805), 130), (Z(805), Y(222)), (Z(1125), Y(222)), (Z(1125), 130)]), (60, q)])] if k == 0 else []))
    h = lambda z: (z, over(HG_T(z), SEAMH - 1.5, ST_W(z) - .3, (12, 6, 4, 2)[k])); P.part("wood_hguard", along([h(ZS1 + 1), h(Z(2363))]))
    o = lambda X, yt, yb, w: (Z(X), oval(yt, yb, w, m, 2.8)); P.part("nose", along([o(2364, Y(131.4), Y(244), 16.2), o(2410, Y(131.4), Y(244), 16), o(2416, Y(151), Y(243), 15.6), o(2462, Y(153), Y(242), 14.4)] if k < 2 else [o(2364, Y(140), Y(244), 16), o(2462, Y(150), Y(242), 14.4)]))
    P.part("barrel", turn_z([(Z(2455), 7.5), (MUZ, 7.2)], m, 0, AX), *([turn_z([(MUZ - 12, 4), (MUZ + 1, 4)], 10, 0, AX)] if k == 0 else []))
    if k < 3: P.part("rod", turn_z([(Z(2455), 2.0), (Z(2577), 2.0), (Z(2578), 3.0), (Z(2635), 3.0)] if k == 0 else [(Z(2455), 2.4), (Z(2635), 2.4)], (8, 5, 4)[k], 0, Y(226.6)))
    ar = lambda z, w, yt: (z, arch(w, yt, AX - 6, (12, 7, 4, 3)[k]))
    P.part("receiver", along([ar(ZR0, 17.6, AX + 12.4), ar(ZC0 + 1, 17.6, AX + 12.4)])); P.part("carrier", along([ar(Z(1250), 18.6, AX + 18.6), ar(Z(1432), 18.6, AX + 18.8)] if k else [ar(Z(1250), 18.5, AX + 18.5), ar(Z(1404), 18.5, AX + 18.5), ar(Z(1409), 20.2, AX + 20.2), ar(Z(1431), 20.2, AX + 20.2)]))
    P.part("receiver", along([ar(Z(1430), 18.6, AX + 18.8), ar(ZS1 + 1, 18.6, AX + 18.8)])); P.part("carrier", along([(z, [(-18.8, AX - 6), (-18.8, AX + 12.6), (-9.7, AX + 22.4), (18.8, AX + 22.4), (18.8, AX - 6)]) for z in (ZC0, Z(1262))]))
    if k < 3:
        r = " | rot(-45,0,0) | move(%.3f,%.3f,%.3f)" % (HOOK[2], 14.6, AX + 16.6); P.part("knob", turn_y([(0, 4.2), (9, 4.2), (13, 6.9), (18, 6.4)] if k < 2 else [(0, 4.6), (18, 6)], (12, 7, 5)[k]) + r); P.part("rail", box(Z(843), Z(1118), 12, 21.4, Y(219.4), Y(194.4)))
    if k < 2: P.part("safety", box(Z(804), Z(838), -30, -18.4, Y(214), Y(201))); P.part("safety", box(Z(817) - 2.6, Z(817) + 2.6, -20, 0, Y(214), Y(203)))
    # magazine, frame, guard, trigger
    P.part("mag", body([A(u) for u in ((MR(280), 280), (MF(280), 280), (MF(399), 399), (MR(432), 432))], -12.8, 12.8, .8 if k == 0 else 0)); P.part("frame", along([(z, [(-w, y + 5), (-w, y), (w, y), (w, y + 5)]) for z, w, y in ((Z(1190), 15, ST_B(Z(1190)) - .7), (Z(1290), 17.6, ST_B(Z(1290)) - .7), (Z(1480), 17.6, ST_B(Z(1480)) - .7), (Z(1540), 5, ST_B(Z(1540)) - .7))])) if k < 2 else None
    if k == 0: P.part("mag", body([A(u) for u in ((1238, 429.4), (1466, 395.6), (1467, 403), (1240, 437.4))], -14.2, 14.2, .6)); [P.part("mag", body([A((MR(300) + (MF(300) - MR(300)) * t0, 300)), A((MR(300) + (MF(300) - MR(300)) * (t0 + .055), 300)), A((MR(402) + (MF(402) - MR(402)) * (t0 + .055), 402)), A((MR(402) + (MF(402) - MR(402)) * t0, 402))], *side(s, 12.4, 13.4), 0)) for s in (-1, 1) for t0 in (.11, .31, .50, .80)]
    if k < 3:
        g = np.array([A(u) for u in (GUARD if k == 0 else GUARD[::2] if k == 1 else GUARD[::4] + GUARD[-1:])]); t = np.gradient(g, axis=0); u_ = np.stack([-t[:, 1], t[:, 0]], -1) / np.linalg.norm(t, axis=1)[:, None] * 1.5
        P.part("guard", body([tuple(q) for q in np.vstack([g + u_, (g - u_)[::-1]])], -6.2, 6.2, 0))
    if k < 2: P.part("trigger", body([A(u) for u in (TRIG[::2] if k == 0 else ((932, 318), (964, 318), (948, 356), (962, 405), (938, 372)))], -3.8, 3.8, 0))
    # sights
    if k < 3:
        P.part("fsight", turn_z([(Z(2795), 8.8), (Z(2867), 8.8)], m, 0, AX)); P.part("fsight", body([A(u) for u in ((2796, 178), (2866, 178), (2866, 134), (2826, 130), (2797, 160))], -4.6, 4.6, 0))
        tun = lambda w, yt, yb: [(-w, yb), (w, yb)] + [(w * math.cos(t), yt - w + w * math.sin(t)) for t in np.linspace(0, math.pi, (11, 6, 4)[k])]
        P.part("fsight", along([(z, tun(9.3, Y(82.6), Y(137))) for z in (Z(2826), Z(2873.6))]), *([along([(z, tun(8.0, Y(86), Y(132.6))) for z in (Z(2820), Z(2880))])] if k < 2 else []))
        P.part("rsight", body([A(u) for u in ((1457, 107), (1610, 113), (1632, 116), (1632, 126), (1457, 122))], -7, 7, 0)); P.part("rsight", body([A(u) for u in ((1434, 160), (1453, 112), (1462, 112), (1470, 150))], -16, 16, 0)); P.part("rsight", body([A(u) for u in ((1590, 142), (1612, 108), (1636, 108), (1654, 142))], -11.6, 11.6, 0))
    else: P.part("fsight", body([A(u) for u in ((2796, 200), (2866, 200), (2874, 83), (2826, 83))], -8, 8, 0)); P.part("rsight", body([A(u) for u in ((1434, 150), (1450, 102), (1625, 108), (1650, 150))], -10, 10, 0))
    if k < 2: P.part("fsight", box(ZF_ - 5, ZF_ + 4, -1.1, 1.1, Y(136), SIGHT)); P.part("rsight", box(Z(1447), Z(1458), -14.6, 14.6, Y(118), SIGHT))
    if k == 0:
        fl = [A(u) for u in FRONTL]; P.part("bplate", along([(z, oval(ST_T(z) + .9, ST_B(z) - .9, ST_W(z) + .9, 18, 2.35, 0, 2.45)) for z in (B0 + .5, -346, -300)]), across([(-60, q := [A(u) for u in ((175, 232), (129, 277), (95, 312), (112, 440), (127, 556), (140, 620))] + [(B0 - 40, AX - 230), (B0 - 40, AX + 10)]), (60, q)]), across([(-60, q := fl + [(B0 + 160, AX - 230), (B0 + 160, AX + 10)]), (60, q)]))
        for s in (-1, 1):
            P.part("screw", turn_x([(s * (ST_W(Z(1561)) - 2), 7.3), (s * (ST_W(Z(1561)) + .6), 7.3)][::s], 14, *A((1561, 243)))); P.part("rsight", turn_x([(s * 7, 5.6), (s * 17.4, 5.6)][::s], 12, *A((1478, 115))))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Late-war phosphate and blueing, dark grey, castings a little rough; runners, telescope rail and block rubbed bright; magazine with its finish flaking off; reddish beech and walnut under oil."""
    import surf as SF
    import surface_maps
    import sculta as SC_
    import woods as WD
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T
    X_, Y_, Z_ = x * 1e3, y * 1e3, z * 1e3
    wood, dark, case, bul = is_("wood_stock", "wood_hguard"), is_("inner"), is_("case"), is_("bullet")
    fpv = "case" in names
    A_ = AO.copy()
    for q, v in ((case | bul, .82), (is_("bolt", "carrier"), .72), (is_("trigger", "nose", "safety"), .6), (is_("mag"), .74)): A_[q] = np.maximum(A_[q], v)
    c = np.zeros(p.shape)
    base = np.array((50., 51., 53.))
    c[:] = base
    for q, k in dict(receiver=.96, carrier=1.0, barrel=.92, nose=1.14, rsight=.82, fsight=.80, guard=.98, frame=.84, screw=1.1, bplate=1.45, rod=1.0, safety=1.1, mag=.88).items(): c[is_(q)] = base * k
    for q, v in ((("bolt",), (84, 84, 85)), (("knob",), (72, 70, 67)), (("rail",), (84, 85, 86)), (("trigger",), (60, 59, 57))): c[is_(*q)] = v
    k = (is_("carrier") & ((Y_ < AX + 3.4) | (Z_ < Z(1262)))) | (is_("receiver") & (Y_ < AX + 2.9) & (Z_ > Z(1428))); c[k] = (76, 77, 78)      # runners and block, rubbed
    c *= 1.06
    G_ = SC_.load(str(_HERE / "work" / (TAG + ".glb")))
    part = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in G_ if f(q)]
    d = SF.edges(str(_HERE), part(lambda q: not q.startswith("wood") and q != "inner"), p, deg=26, reach=.0014)
    d[wood] = SF.edges(str(_HERE), part(lambda q: q.startswith("wood")), p[wood], deg=30, reach=.0014)
    k = wood & (Z_ > -70) & (Z_ < ZS1 + 4) & (Y_ > AX - 24)
    k |= wood & (Z_ > W0 - 8) & (Z_ < Z(1545)) & (Y_ < AX - 40)
    d[k] = np.maximum(d[k], .0010)                                                          # no pale line round the inlet for the action
    k = is_("barrel", "rod") & (np.abs(n[:, 2]) < .25)
    d[k] = np.maximum(d[k], .0010)                                                           # the flat faces of a round part have no edges to wear
    steel = ~(wood | dark | case | bul)
    c0 = c.copy()
    c = SF.metal(c, p, n, A_, d, noise, steel, .92, keep=show.kept); show.steel(steel, c0, np.where(is_("rail", "bolt"), .42, .52), A_)
    for q, sheen, nicks, wear in ((is_("rsight", "fsight"), .75, .22, .5), (is_("receiver") & (Z_ < Z(1218)) & (n[:, 1] > .2), .9, .3, .55)):      # close to the eye: calm
        if q.any(): c = np.where(q[:, None], SF.metal(c0, p, n, A_, d, noise, q, sheen, nicks=nicks, wear=wear, halo=wear, keep=show.kept), c); show.steel(q, c0, .52, A_)
    r = np.hypot(X_, Y_ - AX)
    k = steel & is_("receiver", "carrier", "nose", "guard", "frame")                         # phosphate is never quite even
    c[k] *= (.90 + .20 * noise(p[k], 42, 71))[:, None]
    k = is_("mag"); q = SF.ss(.50, .60, noise(p[k], 70, 72) * .7 + .3 * noise(p[k], 260, 73)) * SF.ss(.30, .55, noise(p[k], 16, 74)); c[k] = c[k] * (1 - .42 * q[:, None]) + np.array([104., 105, 107]) * (.42 * q * A_[k])[:, None]; show.rubbed(k, .6 * q, A_)      # flaked finish
    k = is_("fsight") & (np.abs(X_) < 1.4) & (Y_ > AX + 21.6) & (Y_ < SIGHT + .5) & (np.abs(Z_ - ZF_) < 7)
    c[k] = np.array([15., 15, 17]); show.dull(k, .4)                                                           # the blade nearly black
    show.hole(c, is_("barrel") & (r < 4.8) & (Z_ > MUZ - 45), (11, 11, 12))
    if wood.any():
        P_, Q, a, e = p[wood], n[wood], A_[wood], d[wood]
        zz, yy = Z_[wood], Y_[wood]
        B_ = P_ + np.stack([noise(P_, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        hg = is_("wood_hguard")[wood]
        W = np.where(hg[:, None], SF.walnut(B_, Q, a, e, noise, (0, .0, 1), (.030, .02), 37, .7), SF.walnut(B_, Q, a, e, noise, (0, .06, 1), (.022, .04), 61, .8))
        W = WD.pale_grain(W, B_ @ np.array([[1, 0, 0], [0, 1, -.06], [0, .06, 1]]), noise, 83, .55)
        W[hg] *= (.93, .90, .88)
        g = lambda a_, b_, s: np.exp(-((zz - (a_ + b_) / 2) / ((b_ - a_) / 2)) ** 2) * s
        W = WD.settle(W, "g43", not fpv, GAIN[not fpv])
        W = SF.used_wood(W, P_, Q, a, e, noise, 67, steel=p[steel][::7], hands=np.maximum(g(-150, -40, 1.), g(270, 470, .6)), used=.85, keep=show.kept)
        W = WD.settle(W, "g43", not fpv, GAIN[not fpv])                                      # honey and ochre (woods.py)
        if not fpv: s_ = (zz < B0 + 14) & (Q[:, 2] < -.5); W[s_] = base * (.4 + .6 * a[s_])[:, None]
        c[wood] = np.clip(W, 0, 235); show.wood(wood, A_)
        if not fpv: k = wood.copy(); k[wood] = s_; show.tell(k, .30 * A_[k] ** .8, .50)
    if case.any():
        c[case] = np.array([176., 138, 74]) * ((.88 + .12 * noise(p[case], 260, 3)) * (.45 + .55 * A_[case]))[:, None] + (SF._studio_spec(n[case], np.full(case.sum(), .4)) * 26)[:, None]; show.brass(case, np.broadcast_to([176., 138, 74], (case.sum(), 3)), p, A_, noise)
    if bul.any():
        c[bul] = np.array([120., 84, 62]) * ((.88 + .12 * noise(p[bul], 260, 3)) * (.45 + .55 * A_[bul]))[:, None] + (SF._studio_spec(n[bul], np.full(bul.sum(), .4)) * 24)[:, None]; show.brass(bul, np.broadcast_to([120., 84, 62], (bul.sum(), 3)), p, A_, noise)

    def mark(sel, text, u, v, asp, k_=.55, col=None):
        """Struck letters; col: filled with paint."""
        s = sel & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if s.any():
            t = SF.stamp(text, u[s], v[s], asp) * k_
            c[s] = c[s] * (1 - t[:, None]) + np.array((18., 18, 19) if col is None else col, float) * t[:, None]
            show.deeper(s, .2 * t)
    if fpv:
        # on the sight's base at the left "G 43", the maker's code and year; number on the runner; range scale on the leaf
        lf = is_("receiver") & (X_ < -9) & (Z_ > Z(1470)) & (Z_ < Z(1600)); a_ = np.arctan2(Y_ - AX, -X_) * 18.6
        mark(lf, "G 43", (Z(1560) - Z_) / 13., (13.6 - a_) / 4.2, 3.0, .6); mark(lf, "ac 44", (Z(1520) - Z_) / 14., (13.6 - a_) / 4.0, 3.4, .6)
        k = (is_("receiver") | is_("carrier")) & (n[:, 0] < -.8) & (Y_ < AX + 3); mark(k, "1 3 9 5 8 f", (Z(1575) - Z_) / 26., (AX + 1.6 - Y_) / 3.0, 8.5, .6); mark(k, "13958", (Z(1360) - Z_) / 13., (AX + 1.6 - Y_) / 3.0, 4.3, .6)
        leaf = is_("rsight") & (n[:, 1] > .8) & (np.abs(X_) < 6.4) & (Z_ > Z(1494)) & (Z_ < Z(1612))
        for i in range(12):
            z0 = Z(1500) + i * 3.5; s_ = -1 if i % 2 else 1; k = leaf & (np.abs(Z_ - z0) < .18) & (X_ * s_ > .8); c[k] = c[k] * .5 + np.array([140., 141, 142]) * .5; show.deeper(k, .08); mark(leaf & (X_ * s_ > .8), str(i + 1), (X_ - s_ * 3.6 + 1.8) / 3.6, (z0 + 2.9 - Z_) / 2.3, 1.6, .6, (146, 147, 148))
        k = is_("carrier") & (n[:, 2] < -.7) & (Y_ > AX + 12.8); mark(k, "958", (X_ + 3) / 9., (AX + 20 - Y_) / 4.6, 2.0, .45)
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)


def script():
    P = Script()
    stock(P); receiver(P); carrier(P); under(P); magazine(P); front(P); rear_sight(P)
    return P.text()


def build(level):
    import sculta as SC_
    import under_plate
    return under_plate.cleared([Part(n, v, f) for n, v, f in SC_.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))])
