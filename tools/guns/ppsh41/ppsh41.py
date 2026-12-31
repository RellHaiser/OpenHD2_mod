"""ppsh41.py : PPSh-41 with its drum, made new from photos 2026-12-27, at real size (843 mm).
Drawn in the pixels of PPSh-41_from_soviet.jpg (right side, 0.5814 mm a pixel): G(X, Y); its barrel rises by 1 degree, the lines are laid level. Inside, drum's axle: Diappsh41.png (its height and length have different scales).
Looked at: v-museum.org, PPSz-41 (both sides, from above, opened, drum from both sides). Slots only at the sides and below, the port on top a little to the left.
Millimetres, x right, y up, z to the muzzle, bore at y = AX. Trigger, muzzle and drum lie within a few mm of the game's gun. The sights lie on the line of the game's aiming eye (it looks 0.4 degrees down); the gun moves 50 mm forward when aiming: ppsh41_clips.py.
The bolt is drawn at the rear (it fires from the open bolt). Narrower than life for the game's hand: wrist 29 mm."""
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
from outline import body, pts, soft
from solids import arch, box, buttplate, capsule, dome, oval, side, span, stadium, strap, track

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.4, "fsight": 1.9, "cap": 1.6, "upper": 1.25, "jacket": .9, "frame": 1.0, "rail": .9, "catch": .8, "guard": .7, "sel": .9, "trigger": 1.0, "wood": .55, "bplate": .3, "tang": .9, "sling": .7, "barrel": .55, "bolt": .7, "handle": 1.3, "pin": 1.0,
         "drum": .62, "lid": .62, "key": .8, "round": .8}
GAIN = (1.0, 1.14)
CREASE = {"wood": 34}

K = .5814
XC = 0.0
ZT, XT = 75.0, 602
EYE, AHEAD, DOWN = (66.8, 25.3), 50.0, .0070                             # the game's eye when it aims (y, z), how far the gun goes forward then, its slope
AX = 36.9
bore = lambda X: 254.5 - max(0.0, X - 780) * .0165
Z = lambda X: ZT + (X - XT) * K
G = lambda q: (Z(q[0]), AX - (q[1] - bore(q[0])) * K)
Y = lambda Yy, X=640: G((X, Yy))[1]
O.setup(G, Z, Y)
line = lambda z: EYE[0] - DOWN * (z - EYE[1] + AHEAD)                    # height of the line of sight

TRAVEL = 63.0                                                           # the bolt's way in the game's clips
HAND_Z = Z(749) - TRAVEL                                                 # cocking handle at rest (at the rear)
WU, WJ, WF, WW, WR = 15.4, 15.4, 17.2, 21.0, 14.0                        # half widths: receiver, jacket, magazine housing, wood, rails
TOP, LOW = 15.4, -19.4                                                  # jacket above and below the bore
PIN = (Z(600), Y(334))
RD, TD, CD = 75.0, 21.5, (Z(893), AX - 89.0)                             # drum: radius, half thickness, centre
TILT = -4.0                                                              # its lower end leans forward


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "cock": ["trigger"], "magazine": ["drum", "lid", "key", "round"]}),
          "world": (_to_fpv, {"w_spagin": None, "mag1": ["w_mag"]})}

WOOD = [(784, 259), (530, 259), (521, 260), (513, 263), (505, 269), (498, 277), (489, 288), (477, 298.5), (462, 308), (446, 315.5), (430, 320.5), (412, 323), (395, 323), (378, 320), (362, 315.5), (346, 312.5), (328, 312), (300, 314), (250, 319), (200, 325), (150, 331), (100, 336), (60, 339.5), (45, 341), (35, 347), (28, 357),
        (25, 372), (26, 400), (28, 440), (31, 490), (33, 520), (36, 532), (42, 540), (51, 544), (62, 542.5), (100, 534), (150, 521), (200, 507), (250, 490), (300, 469), (340, 453), (360, 445), (374, 444.5), (388, 449), (402, 451), (411, 448), (419, 439), (430, 422), (442, 406), (455, 393), (470, 382), (490, 371), (505, 363),
        (525, 355), (550, 349), (580, 345.5), (620, 343), (700, 341), (784, 341)]
WW_ = [(24, 18.2), (60, 19.4), (200, 20.0), (300, 19.0), (370, 16.8), (430, 14.6), (470, 14.6), (505, 16.8), (535, 19.6), (565, WW), (790, WW)]
WX = lambda z: float(np.interp(z, [Z(a) for a, _ in WW_], [b for _, b in WW_]))
SQ = lambda z: float(np.interp(z, [Z(a) for a in (24, 300, 430, 520, 580)], [2.9, 2.6, 2.3, 3.2, 6.0]))        # how square the wood's section is
GUARD = [(561, 338), (562, 352), (559, 370), (560, 384), (566, 395), (577, 401), (600, 402), (650, 400.5), (676, 397), (690, 388), (697, 373), (697.5, 356), (702, 347.5), (712, 343.5), (732, 342)]
TRIG = [(595, 330), (607, 330), (607, 350), (604, 361), (606, 371), (613, 379), (621, 385), (618, 388), (608, 383), (601, 374), (597, 362), (596, 350)]
FRAME = [(782, 251), (806, 250.5), (850, 246), (890, 241), (918, 237.5), (936, 238), (952, 245), (970, 257), (983, 272), (986, 284), (979, 293), (956, 294), (951, 303), (949, 325), (946, 338), (936, 341), (931, 312), (927, 280), (921, 272.5), (852, 279), (847, 283), (847, 343), (838, 341), (782, 341)]
SLOTS = [(1014, 1095), (1112, 1194), (1210, 1294), (1311, 1392)]
SLOTS_LOW = [(1038, 1090), (1110, 1190), (1208, 1287), (1305, 1386)]
CAPT = [(530.5, 251, 8.5), (532, 243.5, 11.5), (535, 237.5, 13.6), (540, 232.5, 15.0), (547, 228.5, 16.0), (557, 226, 16.7), (575, 225, 16.8), (640.5, 223.5, 16.8)]


def lean(e):
    """Something built round the drum's axle (x = 0, y = 0, z = 0), leaned and put in its place."""
    return "(%s) | rot(0,%.3f,0)" % (e, TILT) + at(0, CD[1], CD[0])


def wood(P, n=34):
    b = [G(q) for q in WOOD]
    z0, z1 = Z(25), Z(784)
    s = [z0 + .4, z0 + 2.5, z0 + 6] + [Z(X) for X in (46, 62, 100, 160, 230, 300, 335, 355, 372, 388, 402, 412, 422, 433, 445, 458, 472, 486, 498, 508, 518, 528, 545, 570, 610, 700, 780)] + [z1]
    P.part("wood", along([(z, oval(*span(b, z), WX(z) - (.8 if z == z1 else 0), n, SQ(z), .03, low=min(SQ(z), 3.6))) for z in s]))


def skin_x(z, y):
    """Half width of the wood at that place."""
    q = oval(*span([G(u) for u in WOOD], z), WX(z), 160, SQ(z), .03, low=min(SQ(z), 3.6))
    return min(q, key=lambda v: abs(v[1] - y) + (99 if v[0] < 0 else 0))[0]


def script():
    P = Script()
    yb = Y(241)
    # ---- upper receiver: a trough of sheet; port on top to the left; jacket with its slots; cap at the rear
    port = vertical([(AX - 2, [(-13.5, Z(803)), (3.2, Z(803)), (3.2, Z(909)), (-13.5, Z(909))]), (AX + 30, [(-13.5, Z(803)), (3.2, Z(803)), (3.2, Z(909)), (-13.5, Z(909))])])
    in_ = lambda a, b, d=1.7: along([(a, arch(WU - d, AX + TOP - d, AX - 30, 11)), (b, arch(WU - d, AX + TOP - d, AX - 30, 11))])
    P.part("upper", along([(Z(626), arch(WU, AX + TOP, yb)), (Z(806), arch(WU, AX + TOP, yb)), (Z(812), arch(WU, AX + TOP, Y(262))), (Z(985), arch(WU, AX + TOP, Y(286, 1000)))]), in_(Z(620), Z(992)), port)
    zf0, zf1 = Z(984.6), Z(1480)
    jk = lambda d: [(zf0 - (5 if d else 0), track(WJ - d, AX + TOP - d, AX + LOW - 6.5 + d, 8 - d)), (Z(1030), track(WJ - d, AX + TOP - d, AX + LOW - 5.0 + d, 8 - d)), (Z(1055), track(WJ - d, AX + TOP - d, AX + LOW - 1.6 + d, 8 - d)), (Z(1085), track(WJ - d, AX + TOP - d, AX + LOW + d, 8 - d)), (zf1 + (5 if d else 0), track(WJ - d, AX + TOP - d, AX + LOW + d, 8 - d))]
    nose = [G(q) for q in ((1500, 150), (1500, 330), (1458, 330), (1459, 277), (1466, 262), (1473, 243), (1477, 227), (1476, 213), (1470, 205), (1470, 150))]
    cut = [across([(-40, capsule(Z(a), Z(b), AX, 18.6, 8)), (40, capsule(Z(a), Z(b), AX, 18.6, 8))]) for a, b in SLOTS]
    cut += [across([(-40, capsule(Z(1409), Z(1459), AX + .4, 19.6, 9)), (40, capsule(Z(1409), Z(1459), AX + .4, 19.6, 9))])]
    cut += [vertical([(AX - 40, stadium(Z(a), Z(b), 9.6, 7)), (AX - 12.4, stadium(Z(a), Z(b), 9.6, 7))]) for a, b in SLOTS_LOW]
    P.part("jacket", along(jk(0)), along(jk(1.7)), across([(-40, nose), (40, nose)]), *cut)
    P.part("inner", along([(Z(1396), track(WJ - 1.5, AX + TOP - 1.5, AX + LOW + 1.5, 6.5)), (Z(1400), track(WJ - 1.5, AX + TOP - 1.5, AX + LOW + 1.5, 6.5))]), turn_z([(Z(1390), 6.6), (Z(1410), 6.6)], 20, 0, AX))
    P.part("barrel", turn_z([(Z(905), 9.6), (Z(1000), 9.6), (Z(1004), 7.6), (Z(1260), 7.6), (Z(1261), 6.4), (Z(1283), 6.4), (Z(1284), 7.8), (Z(1400), 7.8), (Z(1401), 7.0)], 28, 0, AX), turn_z([(Z(1360), 3.9), (Z(1410), 4.1)], 16, 0, AX))
    # rounded cap with its catch on top
    P.part("cap", along([(Z(X), arch(w, Y(t), Y(259), 15)) for X, t, w in CAPT] + [(Z(641.5), arch(16.2, Y(224.2), Y(259), 15))]), along([(Z(610), arch(WU - .1, AX + TOP - .1, Y(270), 13)), (Z(650), arch(WU - .1, AX + TOP - .1, Y(270), 13))]))
    P.part("cap", body(pts([(568, 230), (568, 222.5, 2.5), (574, 220.5), (640, 217.5, 1.2), (641.6, 230)], .4, 2), -6.4, 6.4, 1.4, 2), *[box(Z(611 + 4.6 * i), Z(613 + 4.6 * i), -5.0, 5.0, Y(218.6 + .1 * (5 - i)), 90) for i in range(6)])
    for s in (-1, 1):
        dome(P, "pin", G((574, 243)), 2.6, s, 15.6, 17.3, 14)
    # rails of the lower half, the handle's slot in the right one
    for s in (-1, 1):
        sl = [box(HAND_Z - 8, Z(760), 6, 30, Y(258), Y(247))] if s > 0 else []
        P.part("rail", body(pts([(634, 239.5), (808, 238), (808, 270), (634, 270)], .4, 1), *side(s, WR - 1.6, WR + .4), .25), *sl)
    # ---- magazine housing, open below; hinge pin, rivets, catch
    fr = soft(FRAME, .8, 2, 2)
    P.part("frame", body(fr, -WF, WF, 1.1, 2), along([(Z(770), arch(WU - .1, AX + TOP - .1, AX - 14.5, 11)), (Z(1000), arch(WU - .1, AX + TOP - .1, AX - 14.5, 11))]), box(Z(848), Z(925), -WF + 1.6, WF - 1.6, AX - 60, AX - 12))
    P.part("frame", body(pts([(783, 253), (799, 253), (804, 262), (804, 339), (783, 339.5)], .8, 2), -WF - .8, WF + .8, 1.4, 2), box(Z(770), Z(820), -WU + 1, WU - 1, AX - 16, 90))
    for s in (-1, 1):
        z, y = G((960, 274))
        P.part("pin", across(sorted([(s * (WF - 1), circ(z, y, 7.6, 26)), (s * (WF + 1.0), circ(z, y, 7.6, 26)), (s * (WF + 1.4), circ(z, y, 7.1, 26))], key=lambda t: t[0])), across(sorted([(s * (WF + .7), circ(z, y, 5.6, 22)), (s * (WF + 3), circ(z, y, 5.6, 22))], key=lambda t: t[0])))
        P.part("pin", across(sorted([(s * (WF - 1), circ(z, y, 4.9, 20)), (s * (WF + 1.3), circ(z, y, 4.6, 20))], key=lambda t: t[0])), *(["box(9,2,1.2) | rot(0,30,0)" + at(s * (WF + 1.5), y, z)] if s > 0 else []))
        dome(P, "pin", G((997, 281)), 3.9, s, WJ - 1, WJ + 2.6, 16)
        for q in ((812, 267), (825, 266), (822, 279), (869, 263), (887, 262), (904, 263)): dome(P, "frame", G(q), 2.3, s, WF - .5, WF + .45, 10)
        dome(P, "pin", G((832, 324)), 1.8, s, WF - .5, WF + .7, 10)
    P.part("frame", body(pts([(848, 284), (852, 284), (859, 356), (857, 360), (850, 352)], .3, 1), -11, 11, .3))
    P.part("catch", body(pts([(806, 340), (806, 352, 1), (812, 354.5, 1), (836, 354, 2), (842, 347, 2), (838, 339)], .3, 2), -5.6, 5.6, .8))
    P.part("catch", strap(O.smooth([(812, 352), (800, 354.5), (786, 353), (772, 347), (764, 343.5), (763, 350), (769, 356.5), (784, 359.5), (812, 356)], 2), 1.5, 5.0))
    # ---- guard, selector, trigger
    P.part("guard", strap(O.smooth(GUARD, 2), 2.0, 6.2))
    P.part("sel", body(pts([(622, 339), (629, 349, 1), (640, 352), (690, 352, 1), (692, 345), (688, 339)], .5, 2), -5.4, 5.4, .8)); P.part("sel", body(pts([(650, 351), (678, 351), (676, 357.5), (655, 357.5)], .5, 2), -4.2, 4.2, .6))
    z, y = G((646, 366)); P.part("sel", vertical([(Y(378.5), circ(0, z, 1.6, 12)), (Y(376.5), circ(0, z, 2.6, 12)), (Y(373.5), circ(0, z, 2.6, 12)), (Y(370), circ(0, z, 1.9, 12)), (Y(352), circ(0, z, 1.9, 12))]))
    P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.2, 3.2, .8, 2))
    # ---- wood with butt plate, tangs, cross bolt, sling plate at the left
    wood(P)
    b = O.soft(WOOD, 1.0, 1, 1)
    buttplate(P, "bplate", b, lambda t: 18.8 * (1 - abs(2 * t - 1) ** 5) ** .5 * (.98 - .06 * max(0, t - .5)) + 3.0 * abs(2 * t - 1) ** 5)
    up = lambda X: span([G(q) for q in WOOD], Z(X))[0]
    P.part("tang", along([(Z(X), [(w, up(X) - 3), (w, up(X) + .5), (w - .8, up(X) + .9), (-w + .8, up(X) + .9), (-w, up(X) + .5), (-w, up(X) - 3)]) for X, w in ((466, 3.0), (470, 5.4), (478, 6.4), (490, 6.4), (500, 6.4), (512, 6.4), (529, 6.4))]))
    z = Z(480); P.part("pin", vertical([(up(480) - 1, circ(0, z, 3.6, 16)), (up(480) + 1.6, circ(0, z, 3.6, 16)), (up(480) + 2.0, circ(0, z, 3.0, 16))]))
    for s in (-1, 1):
        z, y = G((518, 292)); w = max(skin_x(z, y), skin_x(z, y - 4)) + .3
        P.part("pin", across(sorted([(s * (w - 4), circ(z, y, 5.7, 20)), (s * (w + .3), circ(z, y, 5.7, 20))], key=lambda t: t[0])), "box(13,2,1.4) | rot(0,-35,0)" + at(s * (w + .4), y, z))
    zs, ys = G((303, 386)); w = skin_x(zs, ys)
    P.part("sling", across([(-w - .9, capsule(zs - 21, zs + 21, ys, 21, 8)), (-w - .3, capsule(zs - 21.6, zs + 21.6, ys, 22.2, 8)), (-w + 4, capsule(zs - 21.6, zs + 21.6, ys, 22.2, 8))]), box(zs - 8.4, zs - 1.6, -40, -w + 3, ys - 7.4, ys + 7.4), box(zs + 1.6, zs + 8.4, -40, -w + 3, ys - 7.4, ys + 7.4))
    for d in (-15.6, 15.6): dome(P, "pin", (zs + d, ys), 2.4, -1, w, w + 1.4, 12)
    # ---- rear sight: base, two humped cheeks, the leaf with its notch between them
    P.part("rsight", body(pts([(651, 230), (651, 225), (736, 225), (736, 230)], .4, 1), -10.6, 10.6, .5))
    hump = soft([(650, 229), (650, 221), (654, 218), (668, 216), (678, 211.5), (684, 203.5), (688, 199.4), (692, 198), (696, 199.4), (700, 203.5), (706, 211), (716, 215), (730, 217), (735, 221), (737, 229)], .5, 2, 2)
    for s in (-1, 1):
        P.part("rsight", body(hump, *side(s, 9.0, 11.0), .6)); dome(P, "pin", G((692, 216)), 1.5, s, 10.5, 11.6, 10)
    zl = Z(692); yn = line(zl)
    P.part("rsight", along([(zl - 1.1, [(-7.6, Y(226)), (7.6, Y(226)), (7.6, yn - 1.0), (6.4, yn), (-6.4, yn), (-7.6, yn - 1.0)]), (zl + 1.1, [(-7.6, Y(226)), (7.6, Y(226)), (7.6, yn - 1.0), (6.4, yn), (-6.4, yn), (-7.6, yn - 1.0)])]),
           along([(zl - 3, [(-1.0, yn - 2.6), (1.0, yn - 2.6), (1.7, yn + 1), (-1.7, yn + 1)]), (zl + 3, [(-1.0, yn - 2.6), (1.0, yn - 2.6), (1.7, yn + 1), (-1.7, yn + 1)])]))
    P.part("rsight", across([(-9.4, circ(zl, Y(219), 2.4, 12)), (9.4, circ(zl, Y(219), 2.4, 12))]))
    # ---- front sight: saddle, tunnel with side windows, post
    z0, z1 = Z(1311), Z(1357)
    zm = (z0 + z1) / 2
    ht = AX + 40.0 - 1.4
    sad = lambda w, t: [(w * math.cos(a) * 1.0, AX + TOP - WJ + (WJ + t) * math.sin(a)) for a in np.linspace(math.radians(42), math.radians(138), 11)] + [(w * math.cos(a) * .9, AX + TOP - WJ + (WJ - 2) * math.sin(a)) for a in np.linspace(math.radians(138), math.radians(42), 5)]
    P.part("fsight", along([(Z(1295), sad(15.8, .2)), (Z(1306), sad(16.4, 2.2)), (Z(1362), sad(16.4, 2.2)), (Z(1380), sad(15.8, .2))]))
    tun = lambda w, h: [(w, AX + 12), (w, h - w * .75)] + [(w * math.cos(a), h - w * .75 + w * .75 * math.sin(a)) for a in np.linspace(.25, math.pi - .25, 9)] + [(-w, h - w * .75), (-w, AX + 12)]
    win = [(z0 + 9.5, AX + TOP + 4.4), (z1 - 5.5, AX + TOP + 4.4), (z1 - 8.0, ht - 6.0), (z0 + 11.5, ht - 6.0)]
    P.part("fsight", along([(z0, tun(8.4, ht - 1.2)), (z0 + 2.4, tun(8.4, ht)), (z1 - 4.4, tun(8.4, ht)), (z1, tun(8.4, ht - 3.0))]), along([(z0 - 3, tun(6.7, ht - 1.8)), (z1 + 3, tun(6.7, ht - 1.8))]), across([(-20, round_poly(win, 1.6, 2)), (20, round_poly(win, 1.6, 2))]))
    P.part("fsight", vertical([(AX + 14, circ(0, zm, 3.2, 14)), (AX + TOP + 5.5, circ(0, zm, 3.0, 14)), (AX + TOP + 5.6, circ(0, zm, 1.35, 12)), (line(zm) - .4, circ(0, zm, 1.05, 12)), (line(zm), circ(0, zm, .8, 12))]))
    # ---- bolt and handle (at the rear)
    b0, b1 = Z(684) - TRAVEL, Z(859) - TRAVEL
    P.part("bolt", along([(b0, arch(12.3, AX + 13.0, AX - 10.6, 11)), (b0 + .7, arch(13.0, AX + 13.5, AX - 11, 11)), (b1 - .8, arch(13.0, AX + 13.5, AX - 11, 11)), (b1, arch(12.2, AX + 12.8, AX - 10.6, 11))]), turn_z([(b1 - 2.4, 5.2), (b1 + 2, 5.2)], 16, 0, AX), box(b1 - 26, b1 + 2, -20, -9.4, AX + 1.5, AX + 6))
    hz = HAND_Z
    P.part("handle", body([(hz - 5.4, Y(257)), (hz + 5.4, Y(257)), (hz + 5.4, Y(248.5)), (hz - 5.4, Y(248.5))], 8, 19, .5))
    pad = round_poly([(hz - 5.6, Y(257.4)), (hz - 5.6, Y(233)), (hz - 3.4, Y(230.6)), (hz + 1.8, Y(231.4)), (hz + 3.0, Y(240)), (hz + 6.0, Y(247)), (hz + 6.2, Y(257.4))], [1.2, 1.4, 1.6, 1.6, 4, 2, 1.2], 3)
    P.part("handle", across([(17.4, SH.inset(pad, .6)), (18.0, pad), (34.6, pad), (36.0, SH.inset(pad, 1.4))]), *[box(hz - 9, hz + 9, 20.2 + 2.1 * i, 21.2 + 2.1 * i, Y(231.8), 90) for i in range(7)], *[box(hz - 9, hz - 5.0, 20.2 + 2.1 * i, 21.2 + 2.1 * i, 0, 90) for i in range(7)])
    # ---- drum
    T = TD
    P.part("drum", lean(turn_z([(-T, 70.5), (-T + .5, 72.6), (-T + 1.8, 74), (-3.0, 74.2), (-2.0, 72.6), (1.4, 72.6), (2.4, 74.4), (T - 6.5, RD - .4), (T - 6.4, 72)], 72)))
    P.part("lid", lean(turn_z([(T - 8, 70), (T - 6.6, RD + .8), (T - 1.6, RD + 1.0), (T - .4, RD - .4), (T, RD - 2.6), (T + .02, .3)], 72)))
    P.part("lid", lean(turn_z([(T - 1, 56.4), (T, 56.0), (T + 1.1, 54.8), (T + 1.2, 54.0)], 60)), lean(turn_z([(T - 2, 50.4), (T, 50.8), (T + 1.3, 52.2)], 60)))
    P.part("lid", lean(turn_z([(T - 1, 36.6), (T, 36.2), (T + 1.3, 34.8), (T + 1.4, 34.0)], 44)))
    P.part("drum", lean(turn_z([(-T - 1.4, 26.5), (-T - 1.2, 28.0), (-T + .5, 29.5)], 40))); P.part("key", lean(turn_z([(-T - 4.0, 5.6), (-T - 3.4, 6.6), (-T - 1, 6.6)], 22)))
    kq = [(-19, -9), (9, -13), (21, 7), (-6, 12)]
    P.part("key", lean(along([(T + 1.2, kq), (T + 3.4, kq), (T + 3.9, [(x * .96, y * .96) for x, y in kq])]))); P.part("key", lean(turn_z([(T + 3, 6.6), (T + 7.6, 6.6), (T + 8.2, 5.8)], 20) ), lean(box(T + 6, T + 10, -1.0, 1.0, -9, 9)))
    P.part("key", lean(turn_z([(T + 3, 4.0), (T + 6.4, 4.0), (T + 7.0, 3.2)], 16, -11.5, 1.5))); P.part("key", lean(turn_z([(T + 3, 2.8), (T + 5.0, 2.8), (T + 5.4, 2.2)], 14, 13, -3)))
    zt = CD[0] - math.tan(math.radians(-TILT)) * 76                                              # the mouth: neck with its lips, two rounds
    P.part("drum", along([(zt - 19.6, [(-11.4, AX - 34), (11.4, AX - 34), (11.4, AX - 11.8), (-11.4, AX - 11.8)]), (zt + 19.6, [(-11.4, AX - 34), (11.4, AX - 34), (11.4, AX - 11.8), (-11.4, AX - 11.8)])]), box(zt - 18.2, zt + 18.2, -9.8, 9.8, AX - 24, AX))
    for x_ in (-4.6, 4.9):
        P.part("round", turn_z([(zt - 17.6, 4.2), (zt - 17.2, 4.95), (zt - 16.0, 4.95), (zt - 15.7, 4.3), (zt - 15.0, 4.3), (zt - 14.4, 4.95), (zt + 1.0, 4.85), (zt + 4.0, 4.2), (zt + 7.0, 4.2)], 14, x_, AX - 19.6 + (1.6 if x_ > 0 else 0))); P.part("round", turn_z([(zt + 6.8, 3.9), (zt + 11.0, 3.7), (zt + 15.0, 2.4), (zt + 17.0, 1.0)], 14, x_, AX - 19.6 + (1.6 if x_ > 0 else 0)))
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("ppsh%s.glb" % ("" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- carried model, four levels

def script_world(k):
    P = Script()
    tol = (.8, 2.0, 4.5, 8.0)[k]
    Q = lambda q, t=1.0: SH.simp([G(u[:2]) for u in q], tol * t)
    b = lambda q, a, c, t=1.0: across([(a, Q(q, t)), (c, Q(q, t))])
    n = (9, 6, 5, 3)[k]
    port = vertical([(AX - 2, [(-12, Z(803)), (3, Z(803)), (3, Z(909)), (-12, Z(909))]), (AX + 30, [(-12, Z(803)), (3, Z(803)), (3, Z(909)), (-12, Z(909))])])
    ar = lambda w, yt, yb: arch(w, yt, yb, n)
    P.part("upper", along([(Z(626), ar(WU, AX + TOP, Y(262))), (Z(985), ar(WU, AX + TOP, Y(286, 1000)))]), *([port] if k == 0 else []))
    jr = lambda dy: track(WJ, AX + TOP, AX + LOW - dy, 7, n, (3, 2, 2, 2)[k])
    nose = [G(q) for q in ((1500, 150), (1500, 330), (1457, 330), (1459, 277), (1478, 222), (1470, 150))]
    cut = [across([(-40, capsule(Z(a), Z(c), AX, 18.6, 4)), (40, capsule(Z(a), Z(c), AX, 18.6, 4))]) for a, c in SLOTS + [(1409, 1459)]] if k == 0 else []
    inn = [along([(Z(1000), track(WJ - 2, AX + TOP - 2, AX + LOW + 2, 5, 6, 2)), (Z(1500), track(WJ - 2, AX + TOP - 2, AX + LOW + 2, 5, 6, 2))])] if k == 0 else []
    P.part("jacket", along([(Z(984.6), jr(6)), (Z(1085), jr(0)), (Z(1480), jr(0))] if k < 2 else [(Z(984.6), jr(3)), (Z(1470), jr(0))]), *([across([(-40, nose), (40, nose)])] if k < 3 else []), *inn, *cut)
    if k == 0:
        P.part("barrel", turn_z([(Z(985), 7.6), (Z(1400), 7.8)], 8, 0, AX))
        P.part("inner", along([(Z(1398), track(WJ - 1.5, AX + TOP - 1.5, AX + LOW + 1.5, 6, 6, 2)), (Z(1400), track(WJ - 1.5, AX + TOP - 1.5, AX + LOW + 1.5, 6, 2 + 4, 2))]))
        P.part("bolt", along([(Z(684) - TRAVEL, ar(13, AX + 13, AX - 11)), (Z(859) - TRAVEL, ar(13, AX + 13, AX - 11))]))
    cp = [CAPT[i] for i in ((0, 2, 4, 7), (0, 3, 7), (1, 7), (2, 7))[k]]
    P.part("cap", along([(Z(X), ar(w, Y(t), Y(259))) for X, t, w in cp]))
    if k < 2:
        P.part("cap", b([(568, 230), (570, 221), (640, 217.5), (641, 230)], -6.4, 6.4, .5))
        P.part("handle", box(HAND_Z - 5.6, HAND_Z + 5, 9, 36, Y(257), Y(232)))
    P.part("frame", b(FRAME, -WF, WF, .9)); 
    if k < 3:
        g = [G(u) for u in GUARD]; g = np.array(SH.simp(g, tol * .7))
        gg = np.gradient(g, axis=0); nn = np.stack([-gg[:, 1], gg[:, 0]], -1) / np.linalg.norm(gg, axis=1)[:, None]
        q = [tuple(v) for v in g + nn] + [tuple(v) for v in (g - nn)[::-1]]
        P.part("guard", across([(-6, q), (6, q)]))
    if k == 0:
        P.part("trigger", b(TRIG, -3, 3)); P.part("sel", b([(622, 339), (629, 351), (690, 352), (690, 339)], -5, 5, .5)); P.part("sel", box(Z(643), Z(649), -1.8, 1.8, Y(377), Y(350)))
        P.part("catch", b([(764, 341), (766, 357), (836, 356), (842, 341)], -5.4, 5.4, .6))
        for s in (-1, 1):
            z, y = G((960, 274)); P.part("pin", across(sorted([(s * (WF - 1), circ(z, y, 7.4, 9)), (s * (WF + 1.2), circ(z, y, 7.4, 9))], key=lambda t: t[0])))
        zs, ys = G((303, 386)); w = skin_x(zs, ys); P.part("sling", across([(-w - .7, capsule(zs - 21, zs + 21, ys, 21, 4)), (-w + 5, capsule(zs - 21, zs + 21, ys, 21, 4))]))
    bw = [G(q) for q in WOOD]
    XX = ((31, 60, 200, 330, 388, 412, 440, 475, 505, 528, 560, 784), (34, 330, 405, 450, 515, 560, 784), (36, 330, 405, 470, 530, 784), (40, 400, 530, 784))[k]
    P.part("wood", along([(Z(X), oval(*span(bw, Z(max(X, 44))), WX(Z(X)), (14, 10, 6, 4)[k], SQ(Z(X)), .03)) for X in XX]))
    if k == 0:
        P.part("bplate", along([(Z(25), oval(*span(bw, Z(44)), 18.6, 12, 3, .05)), (Z(31) + .6, oval(*[v + d for v, d in zip(span(bw, Z(44)), (.4, -.4))], 19.6, 12, 3, .05))]))
    if k < 3:
        z = Z(692)
        if k < 2:
            for s in (-1, 1): P.part("rsight", b([(650, 230), (650, 219), (678, 212), (692, 198), (706, 211), (736, 219), (737, 230)], *side(s, 8.8, 11), .5))
            P.part("rsight", box(z - 1.4, z + 1.4, -7.6, 7.6, Y(230), line(z))); P.part("rsight", box(Z(651), Z(736), -9, 9, Y(231), Y(225)))
        else:
            P.part("rsight", b([(650, 230), (652, 218), (692, 200), (735, 219), (737, 230)], -10.5, 10.5, .4))
        z0, z1, h = Z(1311), Z(1357), AX + 38.6
        P.part("fsight", box(z0 - 6, z1 + 8, -14, 14, AX + 9, AX + TOP + 2.0))
        P.part("fsight", along([(z0, [(-8.4, AX + 12), (8.4, AX + 12), (7, h), (-7, h)]), (z1, [(-8.4, AX + 12), (8.4, AX + 12), (7, h - 1.5), (-7, h - 1.5)])]), *([box(z0 - 3, z1 + 3, -6, 6, AX + 14, h - 2), across([(-20, [(z0 + 9, AX + 20), (z1 - 6, AX + 20), (z1 - 8, h - 5), (z0 + 11, h - 5)]), (20, [(z0 + 9, AX + 20), (z1 - 6, AX + 20), (z1 - 8, h - 5), (z0 + 11, h - 5)])])] if k == 0 else []))
        if k == 0: P.part("fsight", box((z0 + z1) / 2 - 1.2, (z0 + z1) / 2 + 1.2, -1.2, 1.2, AX + 14, line((z0 + z1) / 2)))
    m = (22, 15, 10, 7)[k]
    prof = [(-TD, 71), (-TD + 2, 74), (-3, 74.2), (-1.8, 72.8), (1.4, 72.8), (2.4, 74.4), (TD - 7, 74.6), (TD - 6.4, RD + .8), (TD - 1, RD + .6), (TD, RD - 2)] if k == 0 else [(-TD, 71.5), (-TD + 2.4, 74.4), (TD - 1.4, RD + .4), (TD, RD - 2)] if k == 1 else [(-TD, 73.5), (TD, 74)]
    P.part("w_mag", lean(turn_z(prof, m)))
    if k == 0:
        P.part("w_mag", lean(turn_z([(TD - 1, 36), (TD + 1.3, 35)], 16))); P.part("w_mag", lean(along([(TD + 1, [(-19, -9), (9, -13), (21, 7), (-6, 12)]), (TD + 4, [(-19, -9), (9, -13), (21, 7), (-6, 12)])]))); P.part("w_mag", lean(turn_z([(TD + 3, 6.4), (TD + 8, 6)], 8)))
        P.part("w_mag", lean(turn_z([(-TD - 4, 6), (-TD + 1, 6.6)], 8)))
        zt = CD[0] - 5.3; P.part("w_mag", box(zt - 19, zt + 19, -11, 11, AX - 34, AX - 17))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Dark blued sheet steel, worn grey on edges and where it is handled; bright handle; reddish varnished birch with years of use; the drum black-blue."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    px = XT + (z - ZT) / K
    py = np.interp(px, [0, 780, 1600], [bore(0), bore(780), bore(1600)]) - (y - AX) / K
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / "ppsh.glb"))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark = is_("wood"), is_("round"), is_("inner")
    metal = ~(wood | rnd | dark)
    d = np.full(len(p), 1.0)
    d[metal] = SF.edges(str(_HERE), mk(lambda q: q not in ("wood", "inner", "round")), p[metal], deg=24, reach=0.0014)
    if wood.any():
        d[wood] = SF.edges(str(_HERE), mk(lambda q: q == "wood"), p[wood], deg=30, reach=0.0014)
    d = np.where(is_("upper", "jacket") & (np.abs(z - Z(984.8)) < 3.2) & (np.hypot(x, y - AX) > 14.4), 1.0, d)      # receiver and jacket are one piece: no worn edge where our two parts meet
    drum = is_("drum", "lid", "key", "w_mag")
    AO = np.where(drum, np.maximum(AO, .62), AO)
    AO = np.where(~drum & (z > Z(778)) & (z < Z(935)) & (y < AX - 4) & (np.abs(x) < 13.5), np.maximum(AO, .74), AO)                # the drum fills this well in the bake: pitch black when it is out (seen in the game)
    AO = np.where(is_("bolt"), np.maximum(AO, .5), AO); AO = np.where(rnd, np.maximum(AO, .72), AO)
    base = np.array([47, 48, 50.5])
    c = np.zeros(p.shape) + base
    for q, k in dict(upper=1.0, jacket=.98, cap=1.02, frame=1.10, rail=1.2, catch=1.15, guard=1.12, sel=1.15, rsight=1.0, fsight=1.02, bplate=.95, tang=1.05, sling=1.15, barrel=.86).items():
        c[is_(q)] = base * k
    for q, v in {"pin": (76, 75, 73), "trigger": (66, 65, 63), "bolt": (118, 119, 119), "handle": (124, 122, 117), "drum": (41, 43, 46.5), "lid": (41, 43, 46.5), "key": (46, 47, 50), "w_mag": (41, 43, 46.5)}.items():
        c[is_(q)] = v
    eye = is_("cap", "rsight") & (z < Z(660)) & (n[:, 1] > .2)
    for k, nicks, wear in ((eye, .2, .85), (metal & ~eye & ~drum, .8, 1.05), (drum, .7, .9)):
        if k.any():
            blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.35, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .42, AO)
    # ---- blueing rubbed thin on the round parts, drawn out along the gun; the drum round its rim
    k = is_("upper", "jacket", "cap", "frame", "guard") & (AO > .5)
    if k.any():
        q = p[k]
        q = np.stack([q[:, 0] * .82 + q[:, 1] * .57, q[:, 1] * .82 - q[:, 0] * .57 + q[:, 2] * .05, q[:, 2] * .30 + q[:, 0] * .11], -1)
        f = noise(q, 70, 31) * .45 + noise(q * 1.07 + .013, 150, 32) * .33 + noise(q * .93 + .031, 310, 33) * .22
        t = ss(.52, .78, f) * .26 + is_("jacket")[k] * ss(Z(1405), Z(1470), z[k]) * (.18 + .3 * f)            # powder and handling at the muzzle
        c[k] = mix(c[k], np.array([116.0, 115.0, 111.0]) * (.42 + .58 * AO[k])[:, None], np.clip(t, 0, .6)); show.rubbed(k, np.clip(t, 0, .6), AO)
    if drum.any():
        q = p[drum]; rr = np.hypot(q[:, 0], q[:, 1] - CD[1] * 1e-3)
        f = noise(q, 60, 34) * .5 + noise(q * 1.1 + .02, 160, 35) * .5
        t = ss(.066, .0755, rr) * (.35 + .65 * ss(.30, .75, f)) * .20 + ss(.45, .8, f) * .05
        c[drum] = mix(c[drum], np.array([112.0, 112.0, 110.0]) * (.45 + .55 * AO[drum])[:, None], t); show.rubbed(drum, np.clip(t, 0, 1), AO)
    k = is_("bolt"); c[k] *= (.88 + .18 * noise(p[k] * (1, 1, .1), 900, 36))[:, None]
    if rnd.any():
        zt = CD[0] - math.tan(math.radians(-TILT)) * 76
        b = np.where((z[rnd] > zt + 6.9)[:, None], np.array([150.0, 96.0, 64.0]), np.array([168.0, 134.0, 70.0]))
        c[rnd] = b * (.8 + .3 * noise(p[rnd], 130, 3))[:, None] * (.45 + .55 * AO[rnd])[:, None] + (SF._studio_spec(n[rnd], np.full(int(rnd.sum()), .3)) * 58 * AO[rnd])[:, None]
        show.brass(rnd, b, p, AO, noise)
    # ---- wood
    if wood.any():
        P, Q, a, e = p[wood], n[wood], AO[wood], d[wood]
        B = P + np.stack([noise(P, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        W_ = SF.walnut(B, Q, a, e, noise, (0, .10, 1), (0, -.02), 17, .9) * (1.12, .78, .60)
        Zm = P[:, 2] * 1e3
        g = np.exp(-((Zm - Z(455)) / 34) ** 2) * .9 + np.exp(-((Zm - Z(690)) / 70) ** 2) * ss(.2, -.6, Q[:, 1]) * .5
        W_ = SF.used_wood(W_, P, Q, a, e, noise, 40, steel=p[metal & ~drum][::7], hands=np.clip(g, 0, 1), used=.8, keep=show.kept)
        c[wood] = np.clip(W_, 0, 235)
        show.wood(wood, AO)
        zs, ys = G((303, 386)); k = wood & (x < -8) & (np.abs(y - ys) < 7.4) & ((np.abs(z - zs - 5) < 3.4) | (np.abs(z - zs + 5) < 3.4)); show.hole(c, k, (14, 11, 9), .3)
    show.hole(c, dark, (10, 10, 11))
    # the farther levels have no slots: dark places instead (the nearest one has holes there)
    k = is_("jacket") & (np.hypot(x, y - AX) > 11) & (np.abs(n[:, 0]) > .3)
    if "w_mag" in names:
        for a_, b_ in SLOTS + [(1409, 1459)]:
            c0, r_ = (Z(a_) + Z(b_)) / 2, 9.3
            hz_ = np.maximum(np.abs(z - c0) - ((Z(b_) - Z(a_)) / 2 - r_), 0)
            show.hole(c, k & (np.hypot(hz_, y - AX) < r_), (15, 15, 17))
    # ---- stamps
    def mark(s, U, V, ratio, where, k_=.7, col=(150, 149, 144)):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            t = SF.stamp(s, U[i], V[i], ratio, None) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t)
            show.deeper(i, .12 * t)
    top = is_("upper") & (n[:, 1] > .75)
    mark("H 3922", (z - Z(764)) / (Z(797) - Z(764)), (4 - x) / 5.4, 19.2 / 5.4, top)
    mark("1943", (z - Z(960)) / 13, (4 - x) / 5.0, 13 / 5.0, top & (z > Z(955)))
    lf = is_("frame") & (n[:, 0] < -.8)
    mark("H 3922", 1 - (px - 806) / 34, (py - 296) / 9.5, 34 / 9.5, lf)
    q_ = lf & (np.abs(np.hypot((px - 822), (py - 316) * 1.0) - 6.2) < .9); c[q_] = c[q_] * .5 + np.array([140.0, 139.0, 134.0]) * .35; show.deeper(q_, .1)
    return np.clip(c, 0, 255)
