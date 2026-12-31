"""mas38.py : French MAS-38 submachine gun (Pistolet mitrailleur MAS modele 1938), made new from photos 2026-12-29 at real size (630 mm). New to the game (item 442).
R(X, Y) = a pixel of si_0.jpg (right side, level, .759 mm a pixel); L(X, Y) = one of ct_1.jpg (left side, .652 mm). The barrel's 224 mm end at the port: scale checked. Port, cocking plate at the rear: reims_1; sights: si_2; muzzle: ct_7; butt and sling recess: ct_4.
Millimetres, x right, y up, z to the muzzle, bore at y = AX, in the axes of our PPS-43, whose clips move it (mas38_clips.py): trigger where its is; the game's gun points to -z.
The bolt runs 6 degrees down to the rear, into the butt: tilted() is that line. It fires from the open bolt. The cocking handle with the plate that closes the port (part `handle`, moved by the rig's spare part `safe`) stays at the rear once the gun is cocked and stands still while it fires.
Sights a little left of the bore, as on the real one; the leaf for 200 m is up. The peep is wider than life. No sling."""
import math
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
from cast import Script, across, along, at, circ, round_poly, tube, turn_x, turn_z, vertical
from outline import body, pts, soft
from solids import box, buttplate, capsule, curve, oval, side

ROOT, TAG = "w_mas38", "m38"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.4, "fsight": 1.8, "upper": 1.15, "neck": 1.1, "barrel": .7, "collar": .9, "frame": .8, "trigger": 1.0, "wood_butt": .6, "wood_grip": .8, "bplate": .35, "ring": .6, "mag": .7, "round": .8, "bolt": .8, "handle": 1.15, "pin": 1.0, "flap": .8}
GAIN = (1.0, 1.38)
CREASE = {"wood_butt": 34, "wood_grip": 34, "mag": 40}

S, SL = .759, .652
AX, ZT, XT = 20.3, -36.0, 437.0
R = lambda q: (ZT + (q[0] - XT) * S, AX + (156.3 - q[1]) * S)
Z = lambda X: ZT + (X - XT) * S
Y = lambda y, X=0: AX + (156.3 - y) * S
MUZ = Z(840)
L = lambda q: (MUZ - (q[0] - 12) * SL, AX + (74 - q[1]) * SL)
O.setup(R, Z, Y)
poly = lambda T, q, n=3: round_poly([T(u) for u in q], [u[2] if len(u) > 2 else 0 for u in q], n)

XC = -.0007                                                              # the PPS-43's aiming eye lies there
TAN = .0955                                                              # the bolt's line falls that much to the rear
DEG = math.degrees(math.atan(TAN))
BACK = np.array([0.0, -math.sin(math.radians(DEG)), -math.cos(math.radians(DEG))])       # the way to the rear
yb = lambda z: AX - (Z(545) - z) * TAN                                    # the bolt's axis
TRAVEL = 78.0
WR, WB, WM = 15.0, 12.6, 14.0                                             # half widths: housing of the bolt, box below it, magazine housing
RS, FS = 399.0, 828.0
_r, _f = (Z(RS), AX + 26.6), (Z(FS), AX + 26.0)
line = lambda z: _r[1] + (_f[1] - _r[1]) * (z - _r[0]) / (_f[0] - _r[0])
OFF = lambda z=0: -5.6
AHEAD = 75.0                                                              # how far the gun goes forward when aimed
PIN = R((436, 200))
TRIG = [(432, 202), (442, 202), (438.6, 211), (437.6, 222), (440, 231), (446, 239.4), (441.4, 238.4), (435.4, 231), (433, 222), (433, 211)]
HOLE = [(424, 224), (426, 215), (432, 209), (441, 205.6), (461, 204.8), (472, 209), (478, 217), (478.6, 224), (475, 232), (466, 237.6), (446, 239.8), (434, 238), (427, 232)]
KNOB = np.array([24.0, Y(160), Z(530)])                                   # middle of the cocking knob, forward
MW, MD0 = 10.0, .161                                                      # magazine: half width, how far it leans forward (columns a row)
GW = 12.4


def _to_fpv(p, n):
    p, n = np.array(p, float), np.array(n, float)
    return np.c_[XC - p[:, 0], p[:, 1], -p[:, 2]], np.c_[-n[:, 0], n[:, 1], -n[:, 2]]


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["bolt"], "safe": ["handle"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (lambda p, n: (np.array(p, float), np.array(n, float)), {ROOT: None, "mag1": ["w_mag"]})}

tilt = lambda s: s + " | rot(0,%.4f,0)" % -DEG                             # a body turned about z, laid on the bolt's line; then at(0, yb(z), z)
back_ = lambda q: (q[0] + TRAVEL * BACK[2], q[1] + TRAVEL * BACK[1])       # (z, y) of the cocking plate at the rear


def screw(P, z, y, r, x, s, deg=None, h=.9, n=20, name="pin"):
    P.part(name, turn_x(sorted([(s * (x - 2), r), (s * (x + h - .4), r), (s * (x + h), r - .4)]), n, z, y), *(["box(%.2f,2.2,.9) | rot(0,%.0f,0) | move(%.3f,%.3f,%.3f)" % (3 * r, deg, z, -s * (x + h + .5), y)] if deg is not None else []))


# lines of the receiver by column: upper and lower edge of the bolt's housing, underside
HT = lambda X: 165.6 - (X - 334) * .1105
HB = lambda X: 190.6 - (X - 337) * .0860
UB = lambda X: float(np.interp(X, (330, 352, 420, 491, 559), (216, 213.6, 207.6, 202.4, 202)))


def rsec(X, k=0.0):
    """Section of the receiver: narrow flat top, slanting shoulders, the bolt's housing, box below."""
    h = [(0, UB(X)), (WB - 1 - k, UB(X)), (WB - k, UB(X) - 1.4), (WB - k, HB(X) + 1.5), (WR - k, HB(X) + .3), (WR - k, HT(X) + 3.2), (WR - .8 - k, HT(X) + 1.2), (8.6 - k, 139.6 + .6), (7.6 - k, 139.0), (0, 139.0)]
    q = [(x, Y(y)) for x, y in h]
    return (Z(X), q + [(-x, y) for x, y in q[::-1] if x > 1e-6])


def slanted(z0, z1, r, n=32, c=0.0):
    """A cylinder on the bolt's line between two places along the gun."""
    k = (z1 - z0) * math.sqrt(1 + TAN ** 2)
    return tilt(turn_z([(0, r - c), (c, r), (k - c, r), (k, r - c)] if c else [(0, r), (k, r)], n, 0, 0)) + at(0, yb(z0), z0)


def receiver(P):
    step = across([(-40, q := pts([(300, 100), (349.4, 100), (349.4, 141, 0), (348, 147, 0), (344.6, 152, 0), (339, 155, 0), (330, 156.4), (300, 157)], 0)), (40, q)])
    port = across([(2.0, q := pts([(471, 149.6, 1), (531, 143.6, 1), (532.6, 162.6, 1), (472, 168.6, 1)])), (40, q)])
    well = across([(-MW - .5, q := [R((498.4, 218)), R((490.6, 170)), R((535.8, 166)), R((544.4, 216))]), (MW + .5, q)])
    wide = across([(-MW - .9, q := [R((497.8, 218)), R((490.0, 170)), R((536.4, 166)), R((545.0, 216))]), (MW + .9, q)])      # in the housing a little wider, or both walls lie in one plane
    tray = [box(Z(351), Z(420), -10.0, 4.2, Y(144.4), 80)]
    P.part("upper", along([rsec(X, .5 if X in (331, 559) else 0) for X in (331, 331.8, 350, 420, 470, 540, 558.2, 559)]), step, slanted(Z(442), Z(546), 10.8, 30), port, well, *tray)
    # front block at the right that the plate runs up against, housing of the magazine, front of it
    P.part("upper", body(pts([(543.4, 142, 1), (558.6, 140.4, 1), (558.6, 171, 1), (545, 172.4, 1)]), WR - 2, WR + 2.0, .7, 2))
    P.part("upper", body(pts([(496, 178), (560, 172), (560, 210, 1), (558.4, 214.6, 2), (550, 215, 2), (546, 212.6, 1), (497, 216.6, .6), (492, 203)]), -WM, WM, .5), wide)
    P.part("inner", box(Z(494), Z(542), -MW - .2, MW + .2, Y(172), Y(169.6)))
    P.part("upper", body([(Z(543) - 4, Y(190.4) - 3.0), (Z(549) + 4, Y(190) - 3.0), (Z(549) + 4, Y(190) + 3.0), (Z(543) - 4, Y(190.4) + 3.0)] and capsule(Z(539), Z(553.6), Y(189.8), 5.2, 6), WM - 1, WM + .8, .3))
    screw(P, *R((553.4, 209.4)), 2.2, WM, 1, h=.6, n=14); screw(P, *R((553.4, 209.4)), 2.2, WM, -1, h=.6, n=14); screw(P, *R((376, 142.8)), 1.6, 8.0, 1, h=.6, n=10)
    # button of the magazine catch on the left, knurled
    z, y = L((340, 98)); kn = lambda r: [((r - (.45 if j % 2 else 0)) * math.cos(math.pi * j / 18) + z, (r - (.45 if j % 2 else 0)) * math.sin(math.pi * j / 18) + y) for j in range(36)]
    P.part("pin", across([(-WM - 4.4, kn(3.6)), (-WM - 3.8, kn(4.4)), (-WM + 1, kn(4.4))]))
    # flap of the magazine opening, turned forward
    a, b = R((553.4, 209.0)), R((607, 203.2)); P.part("flap", body([(a[0] + 2, a[1] - .9), (b[0], b[1] - .7), (b[0] + .8, b[1]), (b[0], b[1] + .7), (a[0] + 2, a[1] + .9)], -9.6, 9.6, .25)); P.part("flap", tube([(-10.2, a[1], a[0]), (10.2, a[1], a[0])], 2.2, 14))
    P.part("flap", body([(b[0] - 5, b[1] - 1.0), (b[0] + .8, b[1] - .4), (b[0] + .6, b[1] - 3.4), (b[0] - .6, b[1] - 3.4)], -7.4, 7.4, .2))
    # neck between receiver and butt, on the bolt's slope
    nk = lambda z, w, t, b, g=0.0: (z, oval(t + g, b - g, w + g, 40, 4.4))
    P.part("neck", along([nk(Z(X), w, Y(t), Y(b)) for X, w, t, b in ((314, 14.4, 158.2, 222), (314.8, 15.2, 157.4, 222.8), (330, 15.2, 156.2, 221.6), (337.6, 15.2, 155.6, 220.8), (338.4, 14.4, 156.4, 220))])); P.part("neck", body(pts([(326, 214), (345, 212), (344, 218.6, 1), (336, 222, 1), (326, 222.6)]), -9.0, 9.0, .5))
    # collar of the barrel, nut with its flats, barrel
    P.part("collar", turn_z([(Z(558), 13.0), (Z(559.6), 14.2), (Z(565.6), 14.2), (Z(567.6), 13.4), (Z(570.4), 10.6), (Z(571), 9.0)], 40, 0, AX)); hx = [(9.6 * math.cos(math.radians(60 * i + 30)), AX + 9.6 * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    P.part("collar", along([(Z(569), round_poly(hx, 1.0, 2)), (Z(594.6), round_poly(hx, 1.0, 2)), (Z(596.6), round_poly([(x * .9, AX + (y - AX) * .9) for x, y in hx], 1.0, 2))]))
    P.part("barrel", turn_z([(Z(545.6), 9.8), (Z(552), 9.8), (Z(553), 7.7), (Z(839.4), 7.7), (MUZ + .4, 7.1)], 36, 0, AX), turn_z([(Z(545), 5.6), (Z(549), 4.6), (Z(556), 4.4)], 18, 0, AX), turn_z([(Z(826), 3.9), (Z(839), 3.9), (MUZ + 1, 5.0)], 22, 0, AX)); P.part("inner", turn_z([(Z(555), 4.6), (Z(556), 4.6)], 14, 0, AX)); P.part("inner", turn_z([(Z(826), 4.1), (Z(827.4), 4.1)], 14, 0, AX))
    # sling ring at the left
    z, y = L((413, 63)); P.part("ring", turn_x([(-WR - 3.6, 2.6), (-WR - 3.0, 3.2), (-9, 3.2)], 18, z, y)); c = (z, y - 10.0); P.part("ring", tube([(-WR - 1.8 - (.6 if abs(t) < 1 else 0), c[1] + 10.6 * math.cos(t), c[0] + 10.6 * math.sin(t)) for t in np.linspace(-math.pi + .05, math.pi - .05, 25)], 1.25, 7))


def lower(P):
    outer = pts([(408, 204), (491, 199), (496.4, 214, 2), (497, 217, .6), (488, 218.4, 6), (482, 224, 6), (478.6, 234, 6), (467.4, 240.6, 5), (446, 242.6, 6), (432, 243.6, 6), (421, 246, 3), (412, 240), (408, 226)])
    P.part("frame", body(outer, -7.4, 7.4, 1.0, 2), across([(-30, q := O.soft(HOLE, 0, 1, 2)), (30, q)])); P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.6, 3.6, .7, 2))
    P.part("frame", body(pts([(343, 212), (412, 206), (412, 214), (343, 221)]), -10.4, 10.4, .6))


GF = curve([(Y(210.6), Z(407)), (Y(213), Z(412.6)), (Y(218), Z(417.4)), (Y(226), Z(421)), (Y(233), Z(424.6)), (Y(238), Z(428)), (Y(240.6), Z(430)), (Y(243.4), Z(426)), (Y(247), Z(421.4)), (Y(253), Z(417.4)), (Y(265), Z(413)), (Y(280), Z(410.6)), (Y(305), Z(410.4)), (Y(314), Z(410.2)), (Y(323), Z(410))])
GR = curve([(Y(210.6), Z(376)), (Y(213), Z(360)), (Y(217), Z(352)), (Y(220), Z(354)), (Y(225), Z(360.6)), (Y(234), Z(365.6)), (Y(245), Z(366)), (Y(266), Z(361)), (Y(288), Z(355)), (Y(308), Z(349)), (Y(316), Z(347.6)), (Y(323), Z(347))])
GROWS = (323, 318, 311, 304, 290, 276, 264, 254, 248, 244, 241.4, 239, 235, 229, 222, 217.6, 214.6, 212, 210.6)


def gsec(v, n=28):
    """Section (x, z) of the grip at the photo's row v."""
    y = Y(v); f, r = GF(y), GR(y); c, h = (f + r) / 2, (f - r) / 2
    w = GW * float(np.interp(v, (210.6, 214, 222, 304, 323), (.86, .97, 1, 1, .97))); s = lambda a: math.copysign(abs(a) ** (2 / 3.0), a)
    return (y, [(w * s(math.cos(t)), c + h * s(math.sin(t))) for t in (2 * math.pi * (j + .5) / n for j in range(n))])


BT = curve([(Z(a), Y(b)) for a, b in ((10, 184), (20, 181.4), (50, 179), (90, 176.4), (130, 175), (180, 170.4), (220, 166), (250, 161.6), (290, 157.6), (320, 155.4))])
BB = curve([(Z(a), Y(b)) for a, b in ((10, 330), (24, 329.6), (36, 328.6), (45, 325.6), (60, 318.6), (100, 299), (130, 284), (160, 269), (190, 254.6), (220, 243.4), (250, 235), (280, 229), (300, 225), (320, 222.6))])
BW = curve([(Z(a), b) for a, b in ((10, 19.6), (80, 20.0), (180, 18.6), (260, 16.8), (320, 16.0))])


def wood(P):
    P.part("wood_grip", vertical([gsec(v) for v in GROWS]), across([(-40, q := pts([(330, 318.6), (346, 318.6), (350, 321.6, 2), (405, 317.4, 2), (409.4, 313), (430, 312), (430, 345), (330, 345)])), (40, q)]))
    for q in ((391, 243), (376, 305.4)):
        for s in (-1, 1): z, y = R(q); P.part("pin", turn_x(sorted([(s * (GW - 2), 4.6), (s * (GW + .1), 4.6), (s * (GW + .5), 4.1)]), 24, z, y), turn_x(sorted([(s * (GW - .6), 2.0), (s * (GW + 4), 2.0)]), 14, z, y)); P.part("pin", turn_x(sorted([(s * (GW - 1.6), 1.2), (s * (GW - .2), 1.2)]), 12, z, y))
    f = lambda z, n=36: (z, oval(float(BT(z)), float(BB(z)), float(BW(z)), n, 2.8))
    rear = pts([(-20, 150), (15, 150), (15, 182), (13.6, 200, 8), (17.6, 225, 8), (20.8, 250, 8), (23, 275, 8), (25, 300, 6), (25.6, 320, 3), (28, 345), (-20, 345)]); cut = across([(-60, rear), (60, rear)])
    a, b = L((916, 147)), L((962, 197)); rec = across([(-60, q := round_poly([(b[0], b[1]), (a[0], b[1] + 3), (a[0], a[1] - 2), (b[0], a[1])], 1.2, 2)), (-8.6, q)])
    P.part("wood_butt", along([f(Z(X)) for X in (12, 30, 45, 60, 80, 110, 140, 170, 200, 230, 260, 290, 306, 314.6)]), cut, rec, slanted(Z(290), Z(330), 9.0, 20))
    ol = O.soft([(18, 181.6), (14, 182.4), (11.6, 186), (10.4, 200), (14.6, 225), (17.8, 250), (20, 275), (22, 300), (22.6, 320), (25, 329), (30, 330.6), (40, 330)] + [(60, 326), (60, 178)], .6, 2, 2)
    buttplate(P, "bplate", ol, lambda u: float(np.interp(u, (0, .04, .12, .3, .7, .9, .97, 1), (6, 13, 17, 19.2, 19.4, 17, 13, 6))) , back=2.4, front=1.0, over=20)
    # bar for the sling in its recess, two screws; catch under the butt's front end
    s0, s1 = L((928, 135.6)), L((925, 203)); w = -float(BW(s0[0]))
    P.part("ring", tube([(w + 1.6, s0[1], s0[0]), (w + 2.4, (s0[1] * .8 + s1[1] * .2), s0[0]), (w + 2.4, (s0[1] * .2 + s1[1] * .8), s1[0]), (w + 1.6, s1[1], s1[0])], 2.3, 10)); [screw(P, *q, 5.0, -w - .5, -1, d, h=1.0, n=24) for q, d in ((s0, -50), (s1, 60))]
    P.part("ring", body(pts([(284, 226), (306, 221), (322, 218), (322, 223.4, 1), (306, 226.4, 2), (298, 230, 3), (290, 230, 3)]), -5.4, 5.4, .6, 2))


def sights(P):
    x = OFF(); t = _f[1]; q0 = [(818.6, 145)]
    # front: ring, post that rises from its left side, a fine line down its rear face
    P.part("fsight", turn_z([(Z(818), 7.9), (Z(818.6), 8.5), (Z(839), 8.5), (Z(839.8), 7.9)], 36, 0, AX), turn_z([(Z(815), 7.6), (MUZ + 1, 7.6)], 24, 0, AX))
    s = lambda y_: [(x - 2.4, AX + 2.0), (x + 9.0, AX + 5.4), (x + 5.4, AX + 8.6), (x + 3.0, AX + 12.0), (x + 1.9, AX + 17.0), (x + 1.55, t), (x - 1.55, t), (x - 1.9, AX + 17.0), (x - 2.2, AX + 9.0)]
    P.part("fsight", along([(Z(818.8), s(0)), (Z(834), s(0))]), across([(-40, u := [R((790, 148)), R((818.6, 146)), R((821, 134)), (Z(823.4), t - .4), (Z(823.4), 90), (Z(790), 90)]), (40, u)]), across([(-40, v := [(Z(833), 90), (Z(833), t - .2), R((834.4, 134)), R((836.6, 146)), (Z(850), Y(146)), (Z(850), 90)]), (40, v)]))
    # rear: bed in the receiver's top, leaf for 200 m up, leaf for 100 m folded behind it
    P.part("rsight", box(Z(351.4), Z(420), -9.8, 4.0, Y(150), Y(144.2))); z = Z(RS); h = turn_z([(z - 9, 4.4), (z - 1.2, 2.9), (z + 1.0, 2.9), (z + 9, 4.0)], 28, x, _r[1])
    lf = round_poly([(-10.0, Y(145)), (3.4, Y(145)), (3.4, _r[1] + .5), (1.4, _r[1] + 4.6), (-10.0, _r[1] + 4.6)], [0, 0, 1.6, 2.2, 1.2], 3); P.part("rsight", along([(z - 1.4, SH.inset(lf, .25)), (z - 1.15, lf), (z + 1.15, lf), (z + 1.4, SH.inset(lf, .25))]), h)
    P.part("rsight", body([(Z(403), Y(145)), (Z(417), Y(145)), (Z(417), Y(139.6)), (Z(403), Y(139.6))], -9.4, 3.6, .5)); P.part("rsight", body(round_poly([(Z(356), Y(145)), (Z(391), Y(145)), (Z(391), Y(138.6)), (Z(373), Y(138.6)), (Z(372), Y(137.4)), (Z(356), Y(137.4))], .4, 2), -9.4, 3.6, .5), vertical([(Y(140), q := circ(x, Z(379.6), 2.6, 18)), (80, q)]))


def magazine(P):
    r = lambda v: 500.4 + (v - 216) * MD0; f = lambda v: 543.4 + (v - 213) * MD0 * 1.02
    P.part("mag", body(poly(R, [(r(176) + 1, 176, 1), (r(405), 407.6, 2), (f(401), 401.6, 2), (f(172), 172, 1)]), -MW, MW, .8), across([(-MW + 1.2, q := [R((r(168) + 2, 168)), R((r(186) + 2, 186)), R((f(184) - 2, 184)), R((f(166) - 2, 166))]), (MW - 1.2, q)]))
    P.part("mag", body(poly(R, [(r(212) - .4, 212), (r(227) - .5, 227, .6), (f(223) + .4, 223.6, .6), (f(208) + .3, 208)]), -MW - .9, MW + .9, .5)); P.part("mag", body(poly(R, [(r(403) - 1.4, 403.4, .6), (r(408) - 1.4, 409, .8), (f(403) + 1.2, 403, .8), (f(398) + 1.2, 397.6, .6)]), -MW - .8, MW + .8, .5))
    for i, (x, v) in enumerate(((2.6, 173.6), (-3.0, 182.6))):
        z = Z(r(v)) + 3.0; T = lambda q: turn_z([(z + u, w) for u, w in q], 16, 0, 0) + " | rot(0,%.3f,0)" % -5 + at(x, Y(v), 0) if False else turn_z([(z + u, w) for u, w in q], 16, x, Y(v))
        P.part("round", T([(0, 3.8), (.3, 4.2), (1.2, 4.2), (1.5, 3.6), (2.5, 3.6), (2.9, 4.2), (19.6, 4.1)])); P.part("round", T([(19.4, 3.85), (22, 3.75), (25.6, 2.8), (27.8, 1.5), (28.6, .5)]))


def moving(P):
    # bolt at the rear, its face behind the port
    z1 = Z(545.4) + TRAVEL * BACK[2]; z0 = z1 - 74
    P.part("bolt", slanted(z0, z1, 10.3, 34, .6), tilt(turn_z([(-1.6, 5.0), (2, 5.0)], 18, 0, 0)) + at(0, yb(z1), z1), box(z1 - 22, z1 + 2, 8.6, 14, yb(z1) - 2.2, yb(z1) + 2.2)); P.part("bolt", box(z1 - 20, z1 + .3, 7.6, 9.8, yb(z1) - 1.8, yb(z1) + 1.8))
    # cocking plate with its knob, at the rear: its lower end follows the housing, its upper edge the shoulder
    e = [back_(R(q)) for q in ((431, 153.4), (541, 141.4), (542.6, 170.6), (433.4, 180.8), (433, 176), (429.6, 174.6), (427.4, 171), (427.8, 167), (431, 164.4), (431.2, 161))]
    P.part("handle", body(round_poly(e, [.6, .6, .8, .8, .4, .8, 1.4, 1.2, .6, .4], 2), WR + .15, WR + 2.0, .4))
    u = [back_(R(q)) for q in ((431.4, 153), (541, 141), (541, 144.6), (431.4, 156.6))]; P.part("handle", across([(13.0, [(a, b + 1.3) for a, b in u]), (WR + 1.4, u)]))
    (z, y), x = back_((KNOB[2], KNOB[1])), WR + 2.0; kn = lambda r: [((r - (.4 if j % 2 else 0)) * math.cos(math.pi * j / 30) + z, (r - (.4 if j % 2 else 0)) * math.sin(math.pi * j / 30) + y) for j in range(60)]; c = lambda r, n=30: circ(z, y, r, n)
    P.part("handle", across([(x - 1, c(5.2)), (x + 3.4, c(4.8)), (x + 4.4, c(6.4))])); P.part("handle", across([(x + 3.8, kn(7.0)), (x + 4.6, kn(8.1)), (x + 13.0, kn(8.1)), (x + 13.8, kn(7.2))]), across([(x + 12.6, c(5.0)), (x + 16, c(5.4))]))
    P.part("handle", across([(x + 11.6, c(2.2, 14)), (x + 13.4, c(2.2, 14)), (x + 13.8, c(1.7, 14))]))


def script():
    P = Script()
    receiver(P); lower(P); wood(P); sights(P); magazine(P); moving(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- carried model, four levels

def script_world(k):
    P = Script(); n = (16, 10, 6, 4)[k]; q_ = lambda L_: [R(u) for u in L_]
    cy = lambda X0, X1, r: turn_z([(Z(X0), r), (Z(X1), r)], n, 0, AX)
    step = across([(-40, u := q_([(300, 100), (349.4, 100), (349.4, 141), (344.6, 152), (330, 156.4), (300, 157)])), (40, u)])
    if k == 0:
        P.part("upper", along([rsec(X) for X in (331, 420, 559)]), step, across([(4, u := q_([(471, 149.6), (531, 143.6), (532.6, 162.6), (472, 168.6)])), (40, u)]))
        P.part("bolt", box(Z(476), Z(530), 0, 8, Y(166), Y(152))) if 0 else P.part("inner", box(Z(472), Z(531), 3.4, 4.2, Y(168), Y(144)))
    elif k < 3: P.part("upper", along([(Z(X), [(-WB, Y(UB(X))), (WB, Y(UB(X))), (WR, Y(HB(X))), (WR, Y(HT(X))), (8, Y(139)), (-8, Y(139)), (-WR, Y(HT(X))), (-WR, Y(HB(X)))]) for X in (331, 559)]), *([step] if k == 1 else []))
    else: P.part("upper", body(q_([(335, 216), (335, 150), (559, 139), (559, 212), (497, 214)]), -WB, WB, 0))
    if k < 3: P.part("upper", body(q_([(496, 178), (560, 172), (560, 214), (497, 216.6), (492, 203)]), -WM, WM, .6 if k == 0 else 0)); P.part("neck", along([(Z(X), oval(Y(t), Y(b), 15.2, (16, 8, 6)[k], 4.4)) for X, t, b in ((314, 157.4, 222.8), (338, 155.6, 220.8))]))
    if k < 2:
        P.part("collar", turn_z([(Z(558), 14.0), (Z(566), 14.2), (Z(570.4), 10.4), (Z(571), 9.6), (Z(596), 9.6)], n, 0, AX)); P.part("flap", box(Z(553), Z(607), -9.6, 9.6, Y(207.4), Y(204.6)))
        e = [back_(R(q)) for q in ((431, 153.4), (541, 141.4), (542.6, 170.6), (433.4, 180.8))]; P.part("handle", body(e, WR - 1, WR + 2, 0)); (z, y) = back_((KNOB[2], KNOB[1])); P.part("handle", turn_x([(WR + 1, 5), (WR + 6, 5), (WR + 6.4, 8), (WR + 15.6, 7.6)] if k == 0 else [(WR + 1, 6), (WR + 15.6, 7.6)], (14, 7)[k], z, y))
    if k == 0:
        P.part("upper", body(q_([(543.4, 142), (558.6, 140.4), (558.6, 171), (545, 172.4)]), WR - 2, WR + 2, 0)); z, y = L((340, 98)); P.part("pin", turn_x([(-WM - 4.4, 4.2), (-WM + 1, 4.4)], 10, z, y)); z, y = L((413, 63)); P.part("ring", turn_x([(-WR - 3.4, 3), (-9, 3)], 8, z, y))
        P.part("ring", tube([(-WR - 1.8, y - 10 + 10.6 * math.cos(t), z + 10.6 * math.sin(t)) for t in np.linspace(-3.0, 3.0, 11)], 1.4, 4)); P.part("ring", body(q_([(284, 226), (322, 218), (322, 223.4), (298, 230)]), -5.4, 5.4, 0))
        s0, s1 = L((928, 135.6)), L((925, 203)); w = -float(BW(s0[0])); P.part("ring", tube([(w, *s0[::-1]), (w - .6, *s1[::-1])], 2.4, 5)); [P.part("pin", turn_x([(w - .8, 5), (w + 2, 5)], 10, *q)) for q in (s0, s1)]
    P.part("barrel", cy(556, 840, 7.8)); P.part("inner", turn_z([(MUZ + .02, 4.6), (MUZ + .25, 4.6)], 8, 0, AX)) if k == 0 else None
    # trigger group, grip, butt
    P.part("frame", body(q_([(408, 204), (491, 200), (497, 217), (482, 224), (478.6, 234), (466, 241), (446, 243), (421, 246), (410, 240)] if k < 2 else [(408, 204), (491, 200), (497, 217), (480, 230), (446, 243), (410, 243)]), -7.2, 7.2, 0), *([across([(-30, u := q_([(424, 224), (430, 210), (441, 205.6), (461, 204.8), (475, 212), (478, 224), (466, 237.4), (434, 238)])), (30, u)])] if k < 2 else []))
    if k < 2: P.part("trigger", body(q_([(432, 202), (442, 202), (437.6, 222), (445, 239), (435, 230), (433, 212)]), -3.4, 3.4, 0))
    P.part("wood_grip", vertical([gsec(v, (16, 10, 6, 4)[k]) for v in ((321, 300, 264, 250, 243, 240, 233, 220, 213, 210.6), (321, 270, 246, 240, 222, 211), (320, 250, 222, 211), (320, 215))[k]]))
    if k == 0: [P.part("pin", turn_x(sorted([(s * (GW - 2), 4.6), (s * (GW + .5), 4.4)]), 10, *R(q))) for q in ((391, 243), (376, 305.4)) for s in (-1, 1)]
    P.part("wood_butt", along([(Z(X), oval(float(BT(Z(X))), float(BB(Z(X))), float(BW(Z(X))), (18, 10, 6, 4)[k], 2.8)) for X in ((15, 45, 80, 130, 180, 230, 290, 315), (15, 60, 130, 200, 260, 315), (15, 130, 220, 330), (15, 180, 335))[k]]), across([(-60, u := q_([(-20, 150), (15, 150), (13.6, 200), (17.6, 225), (23, 275), (25.6, 320), (28, 345), (-20, 345)])), (60, u)]))
    P.part("bplate", body(q_([(15, 182), (11, 186), (10.4, 200), (17.8, 250), (22.6, 322), (26, 330), (30, 330), (26, 300), (20.8, 250), (13.6, 200)] if k < 2 else [(18, 182), (10.4, 190), (22.6, 326), (30, 330), (22, 250)]), -17, 17, 0))
    # sights, magazine
    x = OFF()
    if k < 3: P.part("fsight", cy(818, 840, 8.5)); P.part("fsight", body([(Z(819), AX + 5), (Z(823.4), _f[1]), (Z(833), _f[1]), (Z(836.6), AX + 5)], x - 2, x + 2, 0))
    if k < 2: z = Z(RS); P.part("rsight", box(z - 1.3, z + 1.3, -10, 3.4, Y(145), _r[1] + 4.6), *([turn_z([(z - 4, 2.9), (z + 4, 2.9)], 10, x, _r[1])] if k == 0 else [])); P.part("rsight", box(Z(356), Z(391), -9.4, 3.6, Y(145), Y(138)))
    r = lambda v: 500.4 + (v - 216) * MD0; f = lambda v: 543.4 + (v - 213) * MD0 * 1.02
    P.part("w_mag", body(q_([(r(205), 205), (r(408) - 1, 408.6), (f(402) + 1, 402.6), (f(202), 202)]), -MW, MW, .8 if k == 0 else 0)); P.part("w_mag", body(q_([(r(208), 208), (r(227), 227), (f(223.6), 223.6), (f(205), 205)]), -MW - .9, MW + .9, 0)) if k == 0 else None
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Grey-green black finish on the receiver, brushed along; barrel polished by the hand; magazine blotched; golden brown walnut with dark figure, the grip redder."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    import woods as WD
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    PX, PY = XT + (z - ZT) / S, 156.3 - (y - AX) / S
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / (TAG + ".glb"))); carried = "w_mag" in names
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark, mag = is_("wood_butt", "wood_grip"), is_("round"), is_("inner"), is_("mag", "w_mag")
    metal = ~(wood | rnd | dark)
    d = np.full(len(p), 1.0); d[metal] = SF.edges(str(_HERE), mk(lambda q: not q.startswith("wood") and q not in ("inner", "round")), p[metal], deg=22, reach=0.0014); d[wood] = SF.edges(str(_HERE), mk(lambda q: q.startswith("wood")), p[wood], deg=28, reach=0.0014)
    for q, v in ((mag, .62), (is_("handle"), .6), (is_("bolt"), .6), (rnd, .8), (is_("rsight"), .55)): AO = np.where(q, np.maximum(AO, v), AO)
    inside = is_("upper") & (np.abs(x) < 11.2) & (PX > 440) & (PX < 548) & (PY > 142) & (PY < 190); AO = np.where(inside, np.maximum(AO, .42), AO)      # channel of the bolt and the magazine's well, seen through the port
    under = is_("upper", "neck") & (x > WR - 1) & (PX > 326) & (PX < 445) & (PY > 150) & (PY < 194); AO = np.where(under, np.maximum(AO, .66), AO)        # what the cocking plate covers while it rests, bare once it goes forward
    base = np.array((47, 48.5, 47.5), float); c = np.zeros(p.shape) + base
    for q, k in dict(upper=1.0, neck=.94, collar=1.06, barrel=1.16, frame=1.02, flap=1.08, rsight=1.0, fsight=1.10, bplate=.72, ring=.95).items(): c[is_(q)] = base * k
    for q, v in {"pin": (66, 66, 65), "trigger": (70, 71, 70), "handle": (57, 58, 57), "bolt": (120, 120, 116), "mag": (57, 55, 56), "w_mag": (57, 55, 56)}.items(): c[is_(q)] = v
    rd = is_("barrel"); d = np.where(rd & (np.abs(n[:, 2]) < .25), np.maximum(d, .0011), d)
    near = is_("rsight") | (is_("upper", "neck") & (n[:, 1] > .25) & (z < Z(470)))
    for k, nicks, wear in ((near, .18, .5), (metal & ~near & ~mag, .45, .8), (mag, .5, .85)):
        if k.any(): blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.2, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .46, AO)
    k = is_("upper", "frame", "handle", "neck", "flap") & (AO > .35); c[k] *= (.90 + .20 * noise(p[k] * (1, 1, .06), 1300, 34))[:, None]                      # brushed lengthwise
    k = is_("upper", "frame", "handle", "neck", "mag", "w_mag", "barrel", "collar") & (AO > .4)
    q = p[k] @ np.array([[.36, .48, -.80], [-.80, .60, 0], [.48, .64, .60]]).T
    f = noise(q, 60, 31) * .45 + noise(q * 1.07 + .013, 140, 32) * .33 + noise(q * .93 + .031, 420, 33) * .22
    c[k] = mix(c[k], np.array([102.0, 95.0, 86.0]) * (.40 + .60 * AO[k])[:, None], np.clip(ss(.50, .74, f) * (.18 + .20 * mag[k]), 0, .5)); c[k] *= (1 - ss(.50, .30, f) * (.14 + .18 * mag[k]))[:, None]
    show.rubbed(k, ss(.50, .74, f) * (.18 + .20 * mag[k]), AO); show.dull(k, 1 - ss(.50, .30, f) * (.14 + .18 * mag[k]))
    k = is_("barrel", "fsight"); c[k] = mix(c[k], np.array([138.0, 137, 132]) * (.4 + .6 * AO[k])[:, None], ss(.36, .70, noise(p[k] * (1, 1, .18), 120, 35)) * .26); show.rubbed(k, .35, AO)
    k = is_("bolt"); c[k] *= (.84 + .24 * noise(p[k] * (1, 1, .1), 900, 36))[:, None]
    show.hole(c, is_("barrel") & (np.hypot(x, y - AX) < 6.0) & (PX < 556), (24, 24, 24)); show.hole(c, is_("barrel", "fsight") & (np.hypot(x, y - AX) < 4.9) & (PX > 824), (13, 13, 14))
    if not carried:
        k = is_("fsight") & (y > AX + 15) & (n[:, 2] < -.3); c[k] = np.minimum(c[k], 20); show.dull(k, .3); c[k & (np.abs(x - OFF()) < .22)] = (120, 118, 110)                    # the post nearly black, with its fine line
        k = is_("rsight") & (np.abs(z - Z(RS)) < 1.8) & (n[:, 2] < -.5); c[k] = np.minimum(c[k], 40); show.dull(k, .4)
        lf = is_("rsight") & (x < -9.6); up = (((y + z) / 1.3) % 1 < .5) ^ (((y - z) / 1.3) % 1 < .5); c[lf] *= np.where(up, 1.25, .7)[lf][:, None]; show.deeper(lf, .15 * ~up[lf])                      # checkering on the leaves' left edge
    elif rd.any(): show.hole(c, is_("inner") & (z > MUZ - 2), (10, 10, 11))

    def mark(s, U_, V, ratio, where, k_=.8, col=(140, 138, 130)):
        i = where & (U_ > 0) & (U_ < 1) & (V > 0) & (V < 1)
        if i.any(): t = SF.stamp(s, U_[i], V[i], ratio) * k_ * np.clip(.5 + .7 * noise(p[i], 300, 60), 0, 1); c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t); show.deeper(i, .12 * t)
    lt = is_("upper") & (n[:, 0] < -.4); LX = 12 + (MUZ - z) / SL; hv = (y - Y(HB(PX))) / (Y(HT(PX)) - Y(HB(PX)))                # along the housing's left side, muzzle at the left
    for s, a, b, q in (("CAL. 7,65 L", 345, 389, 5.8), ("MAS", 436, 458, 3.0), ("Mle 1938", 466, 503, 4.7), ("F 27119", 532, 566, 4.4)): mark(s, (LX - a) / (b - a), (.72 - hv) / .36, q, lt)
    if rnd.any():
        k = rnd; b = np.where((PX[k] > 500.4 - 6.4 + 28.4 + 3.6)[:, None], np.array([158.0, 114.0, 80.0]), np.array([164.0, 132.0, 70.0])); c[k] = b * (.8 + .3 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 56 * AO[k])[:, None]; show.brass(k, b, p, AO, noise)
        k = is_("rsight") & (n[:, 2] < -.8) & (np.abs(z - Z(RS)) < 1.8); mark("200", (x + 9.0) / 9.4, (_r[1] - 5.2 - y) / 4.4, 2.1, k, .9)
    st = p[metal & ~mag][::9]
    for w_, kind, up, sc in ((is_("wood_butt"), "mas38", 0, 37), (is_("wood_grip"), "mas38g", 1, 43)):
        if w_.any():
            P, Q, a, e = p[w_], n[w_], AO[w_], d[w_]; P2, Q2 = (P[:, [0, 2, 1]], Q[:, [0, 2, 1]]) if up else (P, Q)
            B_ = P2 + np.stack([noise(P2, 20, 60 + i) - .5 for i in range(3)], -1) * (.006, .006, .03)
            W = SF.walnut(B_, Q2, a, e, noise, (0, .17 if not up else .06, .98), (.01, .11), sc, .9); W = WD.streaks(W, B_, noise, 83, .50, 48, 210)
            W = WD.worn(W, kind, carried, GAIN[carried], P, Q, a, e, noise, 40, steel=st, hands=np.zeros(len(P)) + (.2 if not up else .5), used=.75, keep=show.kept)
            soot = ss(.0065, .0008, SF.close_to(P, st, .008, .0015)) * ss(.3, .62, noise(P, 95, 77)) * .38
            c[w_] = np.clip(W * (1 - soot)[:, None], 0, 235); show.wood(w_, AO); show.dull(w_, 1 - soot)
    show.hole(c, dark, (12, 12, 13))
    return np.clip(c, 0, 255)
