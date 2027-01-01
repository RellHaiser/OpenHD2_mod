"""svt40.py : Tokarev SVT-40, Tula 1941, made from photos 2026-12-30 at real size, 1,226 mm (svt40, LINKS.md; the rifle: v-museum.org).
A(x, y) = millimetres from the butt and above the bore, read off `tula41_level.png` (the Tula rifle with its perspective taken out, 5 px/mm). Widths from vm_3 and vm_4 (above). The brake with six narrow slots a side,
the swivel under the butt and the plum-brown carrier are those of the rifle; the Tula one is a sniper rifle with two windows in the brake.
Millimetres, x right, y up, z to the muzzle, as in the clips of the game's M1 Carbine (its trigger at z = 93): bore at y = 58.
Parts: `gunlock` = the carrier with its knob at the right and the bolt, runs back under the cover; `cock` = the trigger; `magazine` with its upper rounds.
Sights: notch and post 31 above the bore."""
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
from cast import Script, across, along, circ, round_poly, smooth, tube, turn_x, turn_y, turn_z, vertical
from outline import body, soft
from solids import arch, box, curve, oval, side


TAG = "svt40"
ROOT = "w_svt40"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.2, "fsight": 1.7, "receiver": 1.3, "cover": 1.4, "carrier": 1.35, "knob": 1.3, "bolt": 1.0, "trigger": .8, "guard": .7, "shroud": .62, "gas": .7, "barrel": .6, "brake": .75, "wood_stock": .5, "wood_hguard": .75,
         "bplate": .22, "mag": .75, "case": .6, "bullet": .6, "screw": .9, "rod": .4}
GAIN = (1.1, 1.8)
CREASE = {"wood_stock": 32, "wood_hguard": 32}

AX = 58.0
SIGHT = AX + 31.0
B0 = -250.0
A = lambda q: (B0 + q[0], AX + q[1])
Z = lambda x: B0 + x
Y = lambda y, x=0: AX + y
O.setup(A, Z, Y)
L = lambda q: [A(u) for u in q]

MUZ = Z(1225.5)
TRAVEL = 100.0
SEAM = AX + 7.5                                                          # seam of the handguard
KNOB = np.array([27.0, AX + 12.5, Z(523)])
PIN = A((347, -45))
MAG_Z = (Z(434.5), Z(528))

ST_T = curve(L([(0, -38), (2, -33), (10, -28.5), (20, -26.7), (50, -25), (100, -23), (150, -22), (180, -21.5), (195, -21.8), (205, -24), (215, -28.5), (225, -31.5), (235, -30), (250, -24.5), (270, -17), (290, -10), (300, -6), (308, -1), (318, 3.2), (330, 3.4), (540, 3.4), (547, 7.2), (552, 7.5), (880, 7.5)]))
ST_B = curve(L([(4, -137.5), (8, -139.5), (20, -138), (60, -129), (120, -115), (150, -106), (170, -99), (185, -96), (195, -98), (207, -100), (217, -99), (230, -91), (250, -75), (258, -70), (270, -63), (280, -59), (290, -55.5), (300, -53), (310, -51), (330, -50.3), (400, -49.7), (430, -49), (530, -44.5), (550, -42),
                (570, -39), (590, -36.5), (620, -32.5), (700, -30), (800, -26), (880, -23)]))
ST_W = curve([(Z(x), w) for x, w in ((0, 19.0), (12, 20.4), (100, 20.6), (180, 20.0), (225, 18.6), (260, 19.4), (300, 21.6), (350, 22.6), (430, 23.4), (530, 23.2), (590, 21.6), (700, 19.6), (880, 16.8))])
HG_T = curve(L([(566, 20.6), (570, 21.8), (600, 25.6), (640, 26.6), (700, 26.6), (800, 25.9), (877, 25.0)]))
HG_W = curve([(Z(x), w) for x, w in ((566, 16.6), (640, 17.4), (760, 17.0), (880, 15.6))])
BUTT = L([(2.5, -30), (1.4, -60), (3.0, -110), (6.4, -145)])               # the butt's rear edge, slightly hollow


def _same(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_same, {"fpv_weapon": None, "gunlock": ["carrier", "knob", "bolt"], "cock": ["trigger"], "magazine": ["mag", "case", "bullet"]}),
          "world": (_same, {ROOT: None, "mag1": ["mag"]})}


# --------------------------------------------------------------------------- wood

def sec(z, n=44, k=0.0):
    """Section of the stock: egg-shaped at the butt and grip, flat on top with straight sides along the action, round below."""
    t = min(max((z - Z(292)) / 30, 0), 1)
    return oval(ST_T(z) + k, ST_B(z) - k, ST_W(z) + k, n, 2.35 + t * 4.2, .10 * (1 - t), 2.45 + .2 * t)


def over(yt, ys, w, n=24, e=2.7):
    """Handguard: flat below, arched on top."""
    return [(w * math.copysign(abs(math.cos(math.pi * j / n)) ** (2 / e), math.cos(math.pi * j / n)), ys + (yt - ys) * abs(math.sin(math.pi * j / n)) ** (2 / e)) for j in range(n + 1)]


def loop(P, name, zc, yt, a, h, r=1.7, lean=0.0):
    """Sling loop hanging from (zc, yt): a = half its width across the rifle, h its height; lean: its end this far back."""
    c = min(4.0, h / 2 - 1.0); g = lambda u, v: [(u * (a - c) + u * c * math.cos(t), yt - h / 2 + v * (h / 2 - c) + v * c * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)]
    q = [(0, yt)] + g(1, 1)[::-1] + g(1, -1) + g(-1, -1)[::-1] + g(-1, 1) + [(0, yt)]
    P.part(name, tube([(x, y, zc - lean * (yt - y) / h) for x, y in q], r, 10))


W0, W1 = Z(433), Z(530)                                                  # the well for the magazine
IN = 16.9                                                                # half width of the inlet for the action
BSEC = [.2, 1.5, 3, 5, 8, 12, 16]


def butt_cuts():
    s = smooth(BUTT, 4); f = [(z + 2.6, y) for z, y in s]; back = [(B0 - 40, AX - 200), (B0 - 40, AX + 20)]
    top, low = (s[0][0], AX + 20), (s[-1][0], AX - 200)
    q = [top] + s + [low] + back
    g = [(f[0][0], AX + 20)] + f + [(f[-1][0], AX - 200)]
    return across([(-60, q), (60, q)]), across([(-60, r := g + back), (60, r)]), across([(-60, r := g + [(B0 + 200, AX - 200), (B0 + 200, AX + 20)]), (60, r)])


def stock(P):
    ro, front_, back_ = butt_cuts()
    S = [B0 + u for u in BSEC] + [Z(x) for x in (30, 55, 90, 130, 165, 182, 191, 199, 206, 213, 220, 227, 234, 242, 250, 259, 268, 278, 288, 296, 302, 307, 312, 317, 322, 330, 345, 400, 428, 460, 500, 538, 542, 545, 548, 552, 562, 575, 592, 610, 630, 670, 720, 780, 830, 879.6)]
    groove = lambda s: along([(Z(x), [(s * (ST_W(Z(x)) + 6), AX - 6 + h), (s * (ST_W(Z(x)) - d), AX - 6 + h * .55), (s * (ST_W(Z(x)) - d), AX - 6 - h * .55), (s * (ST_W(Z(x)) + 6), AX - 6 - h)]) for x, h, d in ((551, 1.0, -.6), (554, 4.6, .8), (559, 6.4, 1.8), (567, 6.9, 2.3), (600, 7.0, 2.5), (645, 7.0, 2.3), (658, 6.4, 1.6), (668, 4.0, .4), (673, 1.4, -.8))])
    cuts = [front_, box(Z(313.5), Z(566.4), -IN, IN, AX - 30, 160), box(W0, W1, -14.2, 14.2, AX - 90, AX - 20), box(Z(312), Z(372), -4.6, 4.6, AX - 90, AX - 40),
            turn_z([(Z(560), 13.6), (Z(700), 11.0), (Z(885), 10.4)], 24, 0, AX), box(Z(560), Z(885), -10.0, 10.0, AX + 1, AX + 60), groove(1), groove(-1),
            across([(11, q := round_poly([(Z(507), AX + 40), (Z(507), Y(-9)), (Z(513), Y(-20)), (Z(524), Y(-22)), (Z(533), Y(-14)), (Z(533), AX + 40)], [0, 6, 5, 5, 5, 0], 3)), (15.6, q)])]
    P.part("wood_stock", along([(z, sec(z)) for z in S]), *cuts[:-1])
    P.part("bplate", along([(z, sec(z, 44, .35)) for z in [B0 + u for u in BSEC]]), ro, back_)
    for x, y in ((5, -52), (5, -118)):
        z, y_ = A((x - 2.9 + (y + 60) * -.004, y)); P.part("screw", turn_z([(z - .25, 3.6), (z + .15, 4.4), (z + 3, 4.4)], 20, 0, y_), box(z - 1, z + .2, -5, 5, y_ - .45, y_ + .45))
    # handguard: groove for the leaf, slots
    h = lambda x, k=0.0: (Z(x), over(HG_T(Z(x)) - k, SEAM, HG_W(Z(x)) - k, 30))
    slots = [across([(-40, q := round_poly([(Z(x - 11.5), Y(14.3)), (Z(x + 11.5), Y(14.3)), (Z(x + 11.5), Y(20.3)), (Z(x - 11.5), Y(20.3))], 2.4, 4)), (40, q)]) for x in (737, 773, 809.5, 845)]
    P.part("wood_hguard", along([h(566.4, 1.6), h(567.2, .6), h(569, 0), h(575), h(585), h(600), h(620), h(645), h(700), h(790), h(879)]), turn_z([(Z(560), 13.0), (Z(700), 12.0), (Z(885), 11.6)], 28, 0, AX + 1), box(Z(560), Z(640), -7.4, 7.4, Y(20.2), Y(40)), *slots)
    P.part("inner", turn_z([(Z(700), 10.6), (Z(878), 10.6)], 20, 0, AX + 1))
    for x, y in ((651, 26.0), (870, 24.6)): P.part("screw", turn_y([(HG_T(Z(x)) - 2, 2.6), (HG_T(Z(x)) + .1, 2.6), (HG_T(Z(x)) + .5, 1.9)], 16, 0, Z(x)))
    # dark filling of the inlet, walls of the well
    P.part("inner", box(Z(313.9), W0 - 1, -IN + .2, IN - .2, AX - 29.8, AX - 4.6)); P.part("inner", box(W1 + 1, Z(566), -IN + .2, IN - .2, AX - 29.8, AX - 4.6))
    for s in (-1, 1): P.part("inner", box(W0 - 1, W1 + 1, *side(s, 13.5, 14.1), AX - 48.0, AX - 3.6))
    P.part("inner", box(W0 - .8, W0 - .1, -14, 14, AX - 47.6, AX - 6)); P.part("inner", box(W1 + .1, W1 + .8, -14, 14, AX - 43.6, AX - 6))
    # cross screw in its hollow
    z, y = A((528, -16)); w = ST_W(z)
    for s in (-1, 1): P.part("screw", turn_x([(s * (w - 3), 5.6), (s * (w - .1), 5.6), (s * (w + .4), 5.0)][::s], 26, z, y), "box(12,2.0,1.5) | rot(0,%d,0)" % (-78 if s > 0 else 20) + " | move(%.3f,%.3f,%.3f)" % (z, -s * (w + .6), y))
    # swivel under the butt
    z = Z(125); y = ST_B(z); P.part("screw", body(round_poly([(z - 17, y + 3.6 + 4), (z - 17, y + 3.4), (z + 17, y - 4.4), (z + 17, y + 4)], [0, 1.5, 1.5, 0], 3), -6.0, 6.0, .7)); P.part("screw", turn_x([(-4.4, 3.2), (4.4, 3.2)], 18, z, y - 2.8)); loop(P, "screw", z, y - 2.2, 17.0, 12.5, 1.7, 3.0)


# --------------------------------------------------------------------------- action

COVER = [(16.7, 4.0), (16.7, 13.0), (15.8, 15.2), (13.6, 16.4), (11.4, 17.0), (9.9, 18.2), (8.6, 20.0), (6.6, 21.8), (3.4, 22.7)]           # right half, from the bottom to the top
CARR = [(16.2, 3.8), (16.2, 8.0), (14.8, 9.4), (12.6, 10.4), (11.4, 12.4), (10.4, 15.4), (9.0, 18.0), (6.4, 20.2), (3.0, 21.1)]


def half(q, k=0.0, lo=None, dy=0.0):
    """Closed section from a right half, k smaller on all sides but below."""
    r = [(x - k, AX + y + dy - (k if y > 6 else 0)) for x, y in q]
    if lo is not None: r[0] = (r[0][0], AX + lo)
    return r + [(-x, y) for x, y in r[::-1]]


def receiver(P):
    # cover: tube of the recoil spring on top, box below, cap at the back, thicker lip in front
    hol = lambda a, b, k=1.5: along([(z, half(COVER, k, 1.0)) for z in (a, b)])
    P.part("cover", along([(Z(305), half(COVER)), (Z(421.6), half(COVER))]), hol(Z(330), Z(430)), across([(15, q := L([(410.6, 2), (410.6, 13.6), (424, 12.2), (424, 2)])), (30, q)]), across([(-30, q), (-15, q)]))
    P.part("cover", along([(z, [(x, max(y, AX + 10.4)) for x, y in half(COVER)]) for z in (Z(421.6), Z(451))]), hol(Z(420), Z(460)))
    lip = [(16.2, 11.0), (16.2, 14.6), (14.6, 18.0), (11.8, 21.4), (8.0, 24.4), (3.6, 25.7)]
    P.part("cover", along([(Z(448.6), [(x, max(y, AX + 10.4)) for x, y in half(COVER, -.05)]), (Z(456), half(lip, .3)), (Z(459), half(lip)), (Z(464.6), half(lip)), (Z(465.6), half(lip, .6))]), hol(Z(440), Z(470), 1.75), box(Z(456), Z(470), -7.0, 7.0, Y(23.6), Y(40)))
    P.part("cover", along([(Z(296.4), half(COVER, 1.0, 3.4)), (Z(297.2), half(COVER, .1, 2.8)), (Z(302.6), half(COVER, -.3, 2.8)), (Z(304.4), half(COVER, -.1, 3.2)), (Z(305.2), half(COVER, .05, 3.6))])); P.part("cover", turn_z([(Z(293.2), 4.2), (Z(294), 5.2), (Z(297.4), 5.2)], 26, 0, Y(17)), turn_z([(Z(290), 2.2), (Z(295), 2.2)], 14, 0, Y(17)))
    # the ledge at both sides, falling forward
    for s in (-1, 1): P.part("cover", body(round_poly(L([(304, 4.6), (410.4, 4.6), (410.4, 13.6), (398, 14.6), (384, 15.6), (365, 16.2), (304, 16.2)]), [.4, .6, .8, 0, 0, 0, 0], 2), *side(s, 14.8, 17.5), .6))
    # rails of the receiver under it, open in front of the cover; walls of the well, face of the chamber
    for s in (-1, 1): P.part("receiver", body(L([(314.5, -8), (548, -8), (548, 3.7), (314.5, 3.7)]), *side(s, 13.4, 16.8), .4))
    for s in (-1, 1): P.part("receiver", body(round_poly(L([(410, 3.5), (420.4, 3.5), (420.4, 8.6), (418.6, 10.2), (410, 10.2)]), [0, .5, 1, 1, 0], 2), *side(s, 13.0, 16.0), .4))
    P.part("inner", turn_z([(Z(546.4), 10.4), (Z(547.0), 10.4)], 28, 0, AX)); P.part("receiver", body(L([(526, -13), (534, -13), (534, -5.4), (529, -7)]), -13.4, 13.4, .3))
    # ring of the barrel: flat on top, a step on both sides, the sight's base behind the leaf
    ring = [(15.8, 2.0), (16.7, 6.6), (16.5, 9.4), (15.4, 12.4), (13.2, 15.0), (10.4, 16.8), (8.0, 17.4), (6.9, 18.6), (6.7, 21.7)]
    P.part("receiver", along([(Z(545.8), half(ring, .5)), (Z(546.4), half(ring)), (Z(566.2), half(ring))]), turn_z([(Z(540), 10.2), (Z(549), 10.2)], 28, 0, AX))
    P.part("receiver", body(round_poly(L([(561.2, 18.0), (561.2, 24.6), (562.2, 25.8), (569, 25.8), (570, 24.6), (570, 18.0)]), [0, .4, .5, .5, .4, 0], 2), -9.3, 9.3, .5))
    for s in (-1, 1): P.part("screw", turn_x([(s * 9.0, 1.7), (s * 9.5, 1.7), (s * 9.8, 1.2)][::s], 16, Z(564.4), Y(23.4)))


def carrier(P):
    """Ridge with the spring's channel, wider runners below; the knob on its arm at the right front."""
    hollow = along([(z, [(-12.6, AX - 3), (-12.6, AX + 8), (-8, AX + 13.4), (8, AX + 13.4), (12.6, AX + 8), (12.6, AX - 3)]) for z in (Z(400), Z(538))])
    fl = lambda x, r: (Z(x), [(8.2 + r, AX + 12.0 - r * .25), (8.2 + r, AX + 24), (30, AX + 24), (30, AX + 12.0 - r * .25)])
    P.part("carrier", along([(Z(400), half(CARR, .3)), (Z(541.6), half(CARR, .3)), (Z(544.6), half(CARR, .3)), (Z(545.4), half(CARR, .8))]), hollow)
    arm = lambda x, w0, w1, y0, y1: (x, round_poly(L([(w0, y0), (w1, y0), (w1, y1), (w0, y1)]), 1.2, 3))
    P.part("knob", across([arm(9.6, 526.5, 545.2, 5.4, 15.2), arm(14.0, 527.0, 545.2, 5.4, 14.6), arm(17.6, 526.6, 543.0, 5.6, 13.6), arm(21.4, 525.0, 537.0, 6.4, 13.4), arm(24.0, 523.5, 532.0, 7.2, 13.4)]))
    # a hollow ball: open to the front and back like a ring (vm_4)
    x0, y0, z0 = KNOB; k = " | rot(%d,0,0) | move(%.3f,%.3f,%.3f)" % (0, z0, -x0, y0)
    P.part("knob", turn_y([(-8.2, 6.6), (-7.2, 8.4), (-5, 9.9), (-2, 10.6), (1.6, 10.6), (4.6, 9.9), (7.0, 8.5), (8.2, 6.9)], 34) + k, turn_y([(-9.5, 5.6), (-6, 6.0), (6, 6.4), (9.5, 7.0)], 26) + k)
    # bolt: under the cover it only shows when it is back
    P.part("bolt", body(L([(438, -9), (545.0, -9), (545.0, 9), (438, 9)]), -10.6, 10.6, 1.2, 2), turn_z([(Z(542), 7.6), (Z(550), 7.6)], 26, 0, AX)); P.part("bolt", box(Z(524), Z(544.6), 7.4, 11.6, AX - 1.6, AX + 3.6))


TRIG = [(340.6, -44), (351.5, -44), (350.6, -50), (346, -56), (343.4, -62), (342.8, -67), (343.8, -72), (346.2, -76.6), (344.8, -78.6), (341.2, -77.4), (338.2, -73), (336.4, -68), (336.2, -62), (337.8, -55)]
GOUT = [(309, -47), (309.4, -51), (311.4, -56), (311.6, -62), (310.2, -68), (310.4, -72.5), (312.4, -76.6), (316, -79.6), (322, -81.6), (332, -83.0), (343, -83.5), (354, -82.6), (364, -80.6), (370.6, -76.6), (374.4, -70), (376.2, -62), (378.4, -55), (381.4, -50), (383, -47)]
GINN = [(328.0, -44), (326.4, -52), (325.0, -58), (322.6, -64), (321.6, -69), (323.0, -74), (326.6, -78.6), (333, -80.7), (342, -80.9), (350, -79), (357, -75.6), (363.2, -70.2), (366.0, -64), (366.4, -58), (364.6, -52), (361, -44)]


def under(P):
    P.part("guard", body(O.CA.smooth(L(GOUT), 2) , -7.0, 7.0, 1.0, 2), across([(-20, q := O.CA.smooth(L(GINN), 2)), (20, q)]), box(Z(300), Z(327), -4.2, 4.2, Y(-79.0), Y(-58)))
    P.part("trigger", body(soft(TRIG, .4, 2, 3), -4.0, 4.0, .9, 2))
    P.part("safety", body(round_poly(L([(326.8, -44), (333, -44), (331.2, -57), (336.6, -64.8), (336.4, -71), (333.4, -74), (329.0, -74.6), (326.2, -72), (325.8, -60)]), [0, 0, 2, 1, 2.6, 2, 2, 2, 1], 3), -2.4, 2.4, .5), across([(-9, q := circ(*A((331.2, -69.6)), 2.9, 18)), (9, q)]))
    # frame round the well, catch of the magazine
    P.part("catch", body(O.CA.smooth(L([(428.6, -44), (428.2, -53), (426.0, -62), (422, -70), (420.4, -74.6), (422.0, -77.0), (426.0, -76.2), (430.6, -71.4), (434.0, -64), (436.6, -56), (437.4, -46)]), 2), -5.4, 5.4, .9, 2))
    for s in (-1, 1): P.part("frame", body([(W0 - 7, ST_B(W0) + 3), (W0 - 7, ST_B(W0) - .5), (W1 + 5, ST_B(W1 + 5) - .5), (W1 + 5, ST_B(W1) + 3)], *side(s, 14.3, 15.4), .3))
    P.part("frame", body([(W1 + .2, ST_B(W1) + 4), (W1 + .2, ST_B(W1) - .6), (W1 + 5, ST_B(W1 + 5) - .6), (W1 + 5, ST_B(W1) + 4)], -15.2, 15.2, .3)); P.part("frame", box(Z(384), W0 - 7, -5.0, 5.0, ST_B(Z(400)) - .5, ST_B(Z(400)) + 3))


TILT = math.radians(5.0)
BACK_ = [(438.6, -8), (438.0, -46), (436.4, -60), (435.0, -80), (434.6, -100), (435.2, -120.4)]          # rear and front edge of the magazine
FRONT = [(524.6, -110.4), (524.0, -92), (524.6, -76), (526.6, -60), (528.4, -44), (529.2, -14)]


def magazine(P):
    f_ = [(x - 7.4, y) for x, y in FRONT]
    side_ = L(BACK_ + [(f_[0][0], -111.4)] + f_[1:]); rib = L([(500, -8), (500, -113.4)] + FRONT)
    mouth = across([(-11.0, m_ := L([(447, 10), (518, 10), (518, -34), (447, -34)])), (11.0, m_)])
    P.part("mag", body(side_, -13.0, 13.0, 1.6, 3), mouth)
    P.part("mag", body(rib, -9.6, 9.6, 1.2, 2), across([(-11.0, m2 := L([(446.6, 10), (518.4, 10), (518.4, -35), (446.6, -35)])), (11.0, m2)]), across([(-1.2, q := L([(x - 1.3, y) for x, y in FRONT] + [(560, 0), (560, -112)])), (1.2, q)]))
    P.part("mag", body(round_poly(L([(432.0, -118.6), (526.8, -108.4), (528.0, -110.2), (526.4, -111.8), (500, -115.8), (431.4, -124.2)]), [.6, .8, .6, .8, 0, .8], 3), -14.6, 14.6, .9, 2))
    # upper rounds, nose up, in two columns
    ca, sa = math.cos(TILT), math.sin(TILT); z0, y0 = Z(445.5), AX - 14.2
    for i in range(4):
        s = 1 if i % 2 == 0 else -1; x = s * 5.0; dy = -7.0 * i
        rot_ = " | rot(0,%.3f,0) | move(%.3f,0,%.3f)" % (-math.degrees(TILT), z0 - dy * sa, y0 + dy * ca); n = 18 if i < 2 else 14
        P.part("case", turn_z([(0, 6.6), (.35, 7.2), (1.4, 7.2), (1.7, 6.2), (37.6, 5.8), (43.6, 4.3), (53.7, 4.25)], n, x, 0) + rot_)
        P.part("bullet", turn_z([(51, 3.95), (57, 3.95), (63, 3.4), (69, 2.3), (73.5, 1.1), (75.4, .35)], 14, x, 0) + rot_)


# --------------------------------------------------------------------------- front

TOPH = [925.5, 942, 958.5, 975, 991.5, 1008.5, 1025]
MIDH = [925, 943, 961.5, 980, 998, 1016.5]
LOWH = [916, 934, 952.5, 970.5, 989, 1007, 1025.5]
HOOD = (28.4, 7.0)


def front(P):
    P.part("barrel", turn_z([(Z(560), 13.0), (Z(640), 11.6), (Z(760), 9.4), (Z(1042), 8.2)], 30, 0, AX)); P.part("barrel", turn_z([(Z(1078), 7.4), (Z(1117), 7.2), (Z(1157), 7.2)], 34, 0, AX))
    P.part("gas", turn_z([(Z(690), 4.0), (Z(1050), 4.0)], 18, 0, Y(16.4)))
    # band, its lug with the sling's loop, end of the wood
    b = lambda x, k, w=17.4, yt=27.0, yb=-22.6: (Z(x), oval(Y(yt - k), Y(yb + k), w - k, 44, 2.9, .10, 2.6))
    P.part("band", along([b(879.8, .8), b(880.6, 0), b(889.4, 0), b(890.2, .8)])); P.part("band", along([b(889.6, 0, 15.0, 7.0, -22.4), b(896.6, 0, 14.6, 7.0, -22.0), b(897.4, .7, 14.6, 7.0, -22.0)]))
    loop(P, "band", Z(885), Y(-22.2), 16.0, 14.0, 1.7, -2.0)
    # perforated guards: above and below the seam, both hollow
    up = lambda x, k=0.0, yt=25.4, w=14.6: (Z(x), over(Y(yt) - k, SEAM + .1 - (3 if k > 1 else 0), w - k, 26, 2.6))
    drill = lambda x, y, r=4.1: turn_x([(-30, r), (30, r)], 18, Z(x), Y(y))
    P.part("shroud", along([up(890.4, 0, 24.0), up(900, 0, 24.0), up(908, 0, 25.2), up(915), up(1048, 0), up(1048.8, .6)]), along([up(885, 1.5, 24.0), up(900, 1.5, 24.0), up(908, 1.5, 25.2), up(1040, 1.5), up(1052, 1.5)]), *[drill(x, 15.2) for x in TOPH])
    lw = lambda x, k=0.0: (Z(x), [(-14.4 + k, SEAM - .1 + (3 if k > 1 else 0)), (14.4 - k, SEAM - .1 + (3 if k > 1 else 0))] + [((14.4 - k) * math.copysign(abs(math.cos(t)) ** .82, math.cos(t)), AX + 1.0 - (13.2 - k) * abs(math.sin(t)) ** .82) for t in np.linspace(0, -math.pi, 23)])
    tilt = lambda x, s: turn_y([(-30, 4.2), (-5, 4.2)], 18) + " | rot(%d,0,0) | move(%.3f,0,%.3f)" % (s * 42, Z(x), AX + 1.0)
    P.part("shroud", along([lw(897, 0), lw(1037.2, 0), lw(1038.2, .7)]), along([lw(890, 1.5), lw(1045, 1.5)]), *[drill(x, -.7, 4.2) for x in MIDH], *[tilt(x, s) for x in LOWH for s in (-1, 1)])
    # gas block: collar, head with the regulator, collar
    P.part("gas", turn_z([(Z(1040.4), 8.4), (Z(1041.4), 9.2), (Z(1050), 9.2), (Z(1051.6), 9.8), (Z(1064), 9.8), (Z(1068.6), 8.8), (Z(1080.4), 8.8), (Z(1082), 7.4)], 38, 0, AX))
    P.part("gas", body(round_poly(L([(1047.6, 0), (1047.6, 19.6), (1049.2, 21.2), (1061, 21.2), (1062.6, 19), (1064.4, 13), (1067.6, 9), (1071, 6), (1071, 0)]), [0, 1.0, 1.2, 1.4, 1, 3, 2, 0, 0], 3), -7.2, 7.2, 2.6, 3), box(Z(1052.4), Z(1062), -10, 10, Y(8.9), Y(11.9))); P.part("inner", box(Z(1052), Z(1062.6), -6.0, 6.0, Y(8.6), Y(12.2)))
    P.part("gas", turn_z([(Z(1060), 2.3), (Z(1066.6), 2.3), (Z(1067.4), 1.7)], 6, 0, Y(16.3))); P.part("gas", turn_z([(Z(1058), 5.2), (Z(1063), 5.2), (Z(1063.6), 4.6)], 24, 0, Y(16.3)))
    P.part("rod", turn_z([(Z(890), 2.1), (Z(1189), 2.1), (Z(1189.4), 3.5), (Z(1197.6), 3.5), (Z(1198.6), 3.0)], 18, 0, Y(-14)), turn_x([(-9, 1.7), (9, 1.7)], 14, Z(1194), Y(-14)))
    # base of the front sight and bayonet lug
    P.part("fsight", turn_z([(Z(1116.4), 7.2), (Z(1118), 8.3), (Z(1153.6), 8.3), (Z(1155.2), 7.2)], 38, 0, AX))
    P.part("fsight", body(round_poly(L([(1137.4, 4), (1138, 9), (1137.2, 21.4), (1153, 21.4), (1153.4, 11), (1155, 8), (1155, 4)]), [0, 3, .4, .4, 3, 0, 0], 3), -5.4, 5.4, .7, 2)); P.part("fsight", body(round_poly(L([(1141, 17.4), (1149, 17.4), (1149, 20.0), (1141, 20.0)]), .5, 2), -6.8, 6.8, .3))
    yh, rh = HOOD; a, b_ = Z(1136.6), Z(1153.4)
    P.part("fsight", turn_z([(a, rh - .3), (a + .5, rh), (b_ - .5, rh), (b_, rh - .3)], 40, 0, Y(yh)), turn_z([(a - 2, rh - 1.2), (b_ + 2, rh - 1.2)], 32, 0, Y(yh)), turn_y([(Y(yh + 3), 2.2), (Y(yh + 12), 2.2)], 16, 0, Z(1145)))
    P.part("fsight", turn_y([(Y(yh - rh + .7), 1.7), (SIGHT - 3.4, 1.15), (SIGHT - .1, .92), (SIGHT, .80)], 16, 0, ZF))
    P.part("lug", body(round_poly(L([(1117.4, -5), (1134.2, -5), (1134.2, -16), (1132.6, -17.6), (1119, -17.6), (1117.4, -16)]), [0, 0, 1, 1, 1, 1], 2), -6.4, 6.4, .6)); P.part("lug", body(round_poly(L([(1121, -17), (1131, -17), (1131, -20.4), (1121, -20.4)]), 0, 1), -4.0, 4.0, 0))
    P.part("lug", body(round_poly(L([(1118.6, -19.8), (1134.4, -19.8), (1134.4, -23.4), (1132.8, -24.9), (1120.2, -24.9), (1118.6, -23.4)]), [.6, .6, 1.4, 1.4, 1.4, 1.4], 2), -7.0, 7.0, .6))
    P.part("catch2", body(round_poly(L([(1123, -5.2), (1130.4, -3.8), (1133.0, -6), (1133.0, -12.4), (1130.4, -13), (1128.4, -9.4), (1123, -8.6)]), [1.4, 1, 1.2, 1.2, 1.2, 1, 1.4], 3), 6.0, 8.4, .4))
    # brake: six curved slots a side, chamber inside, end piece
    slots = [box(Z(x - 1.35), Z(x + 1.35), *side(s, 2.6, 22), Y(-3.6), Y(22)) for x in (1172, 1178.3, 1184.6, 1190.9, 1197.2, 1203.5) for s in (-1, 1)]
    P.part("brake", turn_z([(Z(1154.6), 7.4), (Z(1158), 7.9), (Z(1163.4), 8.4), (Z(1165), 9.7), (Z(1215.4), 9.7), (Z(1216.6), 8.9)], 44, 0, AX), turn_z([(Z(1167), 7.6), (Z(1211), 7.6)], 28, 0, AX), *slots)
    P.part("brake", turn_z([(Z(1215), 6.9), (Z(1224.4), 6.9), (MUZ, 6.2)], 34, 0, AX), turn_z([(Z(1205), 4.4), (MUZ - .8, 4.6), (MUZ + 1, 5.6)], 24, 0, AX)); P.part("inner", turn_z([(Z(1166), 4.3), (Z(1213), 4.3)], 16, 0, AX))


ZF = Z(1145)


def rear_sight(P):
    """Leaf in its bed, the slide with the ribbed button at the right, the plate with the notch at the rear end."""
    P.part("rsight", body(round_poly(L([(579, 19.6), (579, 23.6), (600, 26.0), (622, 27.0), (625, 30.4), (630.6, 30.6), (632, 28.4), (638.6, 28.4), (638.6, 25.4), (632, 25.0), (632, 19.6)]), [0, 1, 0, 1.4, 1.6, 1.4, 1, 1, .6, 0, 0], 3), -7.0, 7.0, .6), box(Z(575), Z(631.4), -4.9, 4.9, Y(24.4), Y(40)))
    P.part("rsight", body(round_poly(L([(570, 24.6), (627, 25.2), (629.4, 27.2), (627.4, 28.9), (600, 28.4), (570, 28.0)]), [.3, 1, 1.2, 1.2, 0, .3], 2), -4.6, 4.6, .4), *[across([(-9, q := L([(x, 27.6 + (x - 583) * .013), (x + .8, 27.6 + (x - 583) * .013), (x + .8, 33), (x, 33)])), (-3.0, q)]) for x in np.arange(584, 607, 2.3)])
    P.part("rsight", turn_x([(-7.6, 1.3), (7.6, 1.3)], 16, Z(627), Y(27.3)))
    P.part("rsight", body(round_poly(L([(572.6, 23.6), (582.6, 23.6), (582.6, 29.0), (581.2, 30.6), (572.6, 30.6)]), [.8, .8, 1.4, 1.2, .8], 3), -11.0, 10.6, .5), box(Z(568), Z(586), -3.4, 3.4, Y(28.5), Y(36)))
    P.part("button", body(round_poly(L([(573.8, 24.6), (580.8, 24.6), (580.8, 29.4), (573.8, 29.4)]), .7, 2), 10.0, 12.6, .3), *[box(Z(573), Z(582), 12.1, 14, Y(y), Y(y + .45)) for y in (25.3, 26.4, 27.5, 28.6)])
    n = [(-2.1, SIGHT + 4)] + [(-2.0 * math.cos(t), SIGHT - 1.6 - 1.7 * math.sin(t)) for t in np.linspace(0, math.pi, 9)] + [(2.1, SIGHT + 4)]
    P.part("rsight", body(round_poly(L([(570.4, 23.8), (572.7, 23.8), (572.7, 30.6), (570.0, 31.0), (569.0, 31.0), (569.4, 27.0)]), [.3, 0, 0, .2, .2, .6], 2), -9.6, 9.6, .5), along([(Z(x), n) for x in (565, 576)]))


def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (18, 10, 6, 4)[k]; m = (14, 9, 6, 4)[k]
    S = [Z(x) for x in ((.4, 3, 8, 20, 60, 130, 182, 199, 211, 223, 234, 248, 262, 280, 300, 318, 345, 430, 540, 552, 592, 640, 760, 879), (.4, 8, 60, 170, 199, 223, 250, 280, 318, 430, 545, 600, 879), (.4, 10, 180, 223, 285, 325, 540, 620, 879), (.6, 200, 235, 320, 540, 879))[k]]
    ro, _, back_ = butt_cuts()
    P.part("wood_stock", along([(z, oval(ST_T(z), ST_B(z), ST_W(z), n, 2.35 + min(max((z - Z(292)) / 30, 0), 1) * 3, 0, 2.45)) for z in S]), *([ro] if k < 2 else []))
    if k == 0: P.part("bplate", along([(z, oval(ST_T(z) + .8, ST_B(z) - .8, ST_W(z) + .8, 18, 2.35, 0, 2.45)) for z in (Z(.4), Z(3), Z(8), Z(14))]), ro, back_)
    h = lambda x: (Z(x), over(HG_T(Z(x)), SEAM - 1.5, HG_W(Z(x)), (12, 6, 4, 2)[k])); P.part("wood_hguard", along([h(x) for x in ((566.4, 585, 610, 700, 879), (566.4, 600, 879), (566.4, 600, 879), (566.4, 879))[k]]))
    # action
    c = COVER if k == 0 else [COVER[0], COVER[2], COVER[5], COVER[8]] if k == 1 else [COVER[0], COVER[2], COVER[7]]; q = CARR if k == 0 else [CARR[0], CARR[2], CARR[5], CARR[8]] if k == 1 else [CARR[0], CARR[2], CARR[7]]
    P.part("cover", along([(z, half(c, 0, 1.5)) for z in (Z(296.6), Z(421.6))])); P.part("cover", along([(z, half([(x, max(y, 10)) for x, y in c])) for z in (Z(421.6), Z(452))]))
    P.part("cover", along([(z, half([(16.2, 11), (15, 17.4), (8.0, 24.4), (3.6, 25.7)] if k < 2 else [(16.2, 11), (6, 25)])) for z in (Z(452), Z(465.4))]))
    P.part("carrier", along([(z, half(q, 0, 1.5)) for z in (Z(421.4), Z(546))]))
    P.part("receiver", along([(z, half([(16.6, 2), (16.4, 9.4), (13.2, 15.0), (7.0, 17.4), (6.8, 21.7)] if k < 2 else [(16.6, 2), (13, 15), (6.8, 21.7)])) for z in (Z(546), Z(567))]))
    if k < 3:
        x0, y0, z0 = KNOB; P.part("knob", turn_y([(y0 - 8, 7.4), (y0 - 3, 10.4), (y0 + 3, 10.4), (y0 + 8, 7.6)] if k == 0 else [(y0 - 7.5, 9), (y0 + 7.5, 9)], (14, 8, 5)[k], x0, z0), *([turn_y([(y0 - 9, 5.8), (y0 + 9, 6.4)], 10, x0, z0)] if k == 0 else [])); P.part("knob", box(Z(528), Z(544), 9, 22, Y(5.6), Y(14)))
    P.part("rsight", body(L([(569, 24), (569, 31), (582, 31), (584, 28.4), (622, 29), (628, 31), (638, 28.4), (638, 24)] if k < 2 else [(569, 24), (569, 31), (632, 30), (638, 25)]), -7, 7, 0))
    if k < 2: P.part("rsight", body(L([(569, 23.8), (582.6, 23.8), (582.6, 30.6), (569, 30.9)]), -11, 11.8, 0)); P.part("receiver", box(Z(561.2), Z(570), -9.3, 9.3, Y(17), Y(25.6)))
    # guard, trigger, magazine
    if k < 3:
        o, i = (GOUT, GINN) if k == 0 else (GOUT[::3] + GOUT[-1:], GINN[::3]) ; P.part("guard", body(L(o), -6.8, 6.8, 0), across([(-20, r := L(i)), (20, r)]))
    if k < 2: P.part("trigger", body(L(TRIG[::2]), -3.8, 3.8, 0)); P.part("catch", body(L([(428.6, -44), (428, -55), (420.6, -75), (427, -75.6), (437, -56), (437, -46)]), -5.2, 5.2, 0))
    if k == 0: P.part("safety", body(L([(326.8, -44), (333, -44), (331.2, -57), (336.6, -65), (336, -72), (329.0, -74.6), (325.8, -70)]), -2.4, 2.4, 0))
    f_ = [(x - 7.4, y) for x, y in FRONT]
    P.part("mag", body(L((BACK_[1:] if k == 0 else [BACK_[1], BACK_[3], BACK_[-1]]) + ([(f_[0][0], -111.4)] + f_[1:-1] if k == 0 else [(f_[0][0] + 6, -111), (f_[2][0] + 6, -76), (f_[4][0] + 6, -40)])), -13.0, 13.0, 1.2 if k == 0 else 0))
    if k == 0: P.part("mag", body(L([(505, -40), (505, -112)] + FRONT[:-1]), -9.6, 9.6, .8))
    if k < 2: P.part("mag", body(L([(431.6, -118.6), (527.6, -108.4), (527.6, -111.6), (431.4, -124.2)]), -14.6, 14.6, 0))
    # band and guards, all holes painted
    o = lambda x, yt, yb, w: (Z(x), oval(Y(yt), Y(yb), w, m, 2.8))
    if k < 3: P.part("band", along([o(880, 27, -22.6, 17.4), o(890, 27, -22.6, 17.4)]))
    if k < 2: P.part("band", along([o(889, 7, -22, 14.8), o(897, 7, -22, 14.6)]))
    P.part("shroud", along([(Z(x), over(Y(25.2 if x > 900 else 24), SEAM - 1, 14.6, (12, 6, 4, 2)[k])) for x in ((889, 900, 908, 1048.6) if k == 0 else (880, 1048.6))]))
    P.part("shroud", along([(Z(x), [(14.4, SEAM), (-14.4, SEAM)][::-1] + [(14.4 * math.cos(t), AX + 1 - 13.2 * abs(math.sin(t)) ** .82) for t in np.linspace(0, -math.pi, (11, 7, 5, 4)[k])]) for x in ((896, 1038) if k < 2 else (880, 1038))]))
    P.part("barrel", turn_z([(Z(1036), 9.4), (Z(1066), 9.6), (Z(1069), 8.7), (Z(1081), 8.7), (Z(1081.6), 7.3), (Z(1158), 7.4)] if k == 0 else [(Z(1036), 9.2), (Z(1081), 8.6), (Z(1158), 7.4)], m, 0, AX))
    P.part("gas", body(L([(1047, 2), (1047.6, 21.2), (1061.4, 21.2), (1065, 12), (1072, 6), (1072, 2)] if k < 2 else [(1047, 2), (1048, 21), (1061, 21), (1072, 4)]), -7.0, 7.0, 1.0 if k == 0 else 0))
    if k < 2: P.part("gas", turn_z([(Z(1060), 2.4), (Z(1067.4), 2.2)], 6, 0, Y(16.3)))
    if k < 3: P.part("rod", turn_z([(Z(890), 2.2), (Z(1189), 2.2), (Z(1189.4), 3.5), (Z(1198.6), 3.4)] if k == 0 else [(Z(890), 2.5), (Z(1198), 2.6)], (8, 5, 4)[k], 0, Y(-14)))
    # muzzle
    P.part("brake", turn_z([(Z(1157), 7.8), (Z(1163.6), 8.3), (Z(1165), 9.7), (Z(1216.4), 9.6), (Z(1216.6), 6.9), (MUZ, 6.7)] if k < 2 else [(Z(1157), 8.6), (Z(1216.4), 9.6), (MUZ, 6.6)], m, 0, AX), *([turn_z([(MUZ - 10, 4.4), (MUZ + 1, 4.8)], 10, 0, AX)] if k == 0 else []))
    if k < 3:
        P.part("fsight", body(L([(1137.4, 4), (1137.4, 22), (1153.2, 22), (1155, 4)]), -5.4, 5.4, 0)); yh, rh = HOOD
        P.part("fsight", turn_z([(Z(1136.6), rh), (Z(1153.4), rh)], (18, 10, 6)[k], 0, Y(yh)), *([turn_z([(Z(1130), rh - 1.3), (Z(1160), rh - 1.3)], (14, 8)[k], 0, Y(yh))] if k < 2 else []))
        P.part("lug", box(Z(1118), Z(1134), -6.6, 6.6, Y(-24.9), Y(-4)))
    else: P.part("fsight", body(L([(1137, 0), (1137, 35), (1153, 35), (1155, 0)]), -6, 6, 0))
    if k < 2: P.part("fsight", box(ZF - .9, ZF + .9, -.9, .9, Y(21.4), SIGHT))
    if k == 0:
        for s in (-1, 1): P.part("screw", turn_x([(s * (ST_W(Z(528)) - 2), 5.4), (s * (ST_W(Z(528)) + .5), 5.4)][::s], 12, *A((528, -16))))
        z = Z(125); y = ST_B(z); P.part("screw", body([(z - 16, y + 7), (z - 16, y + 3), (z + 16, y - 4.2), (z + 16, y + 3)], -6, 6, 0)); q = [(0, y - 2), (15, y - 3), (16.6, y - 13), (-16.6, y - 13), (-15, y - 3), (0, y - 2)]; P.part("screw", tube([(a, b, z) for a, b in q], 1.7, 5))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Black-blue steel polished by hands; carrier and knob plum brown, as the bluing of these went; birch under orange shellac with long dark streaks."""
    import sculta as SC_
    import surf as SF
    import surface_maps
    import woods as WD
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p.T
    X_, Y_, Z_ = x * 1e3, y * 1e3, z * 1e3
    wood, dark, case, bul = is_("wood_stock", "wood_hguard"), is_("inner"), is_("case"), is_("bullet")
    fpv = "case" in names
    A_ = AO.copy()
    for q, v in ((case | bul, .82), (is_("bolt", "carrier"), .74), (is_("trigger", "safety", "catch"), .6), (is_("mag"), .74), (is_("knob"), .7)): A_[q] = np.maximum(A_[q], v)
    c = np.zeros(p.shape)
    base = np.array((46., 48., 52.))
    c[:] = base
    for q, k in dict(receiver=.96, cover=.94, barrel=1.0, band=1.02, shroud=.96, gas=1.02, brake=1.0, lug=.96, rsight=.80, button=.95, fsight=.84, guard=1.0, frame=.92, safety=1.05, catch=.98, catch2=1.1, screw=1.05, bplate=1.2, rod=1.05, mag=.98).items(): c[is_(q)] = base * k
    plum = is_("carrier", "knob")
    c[plum] = (66, 49, 45)
    for q, v in ((("bolt",), (86, 86, 86)), (("trigger",), (56, 56, 57))): c[is_(*q)] = v
    c *= 1.06
    G_ = SC_.load(str(_HERE / "work" / (TAG + ".glb")))
    part = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in G_ if f(q)]
    d = SF.edges(str(_HERE), part(lambda q: not q.startswith("wood") and q != "inner"), p, deg=26, reach=.0014)
    d[wood] = SF.edges(str(_HERE), part(lambda q: q.startswith("wood")), p[wood], deg=30, reach=.0014)
    k = wood & (Z_ > Z(300)) & (Z_ < Z(572)) & (Y_ > AX - 24) & (np.abs(X_) < 18.5)
    k |= wood & (Z_ > W0 - 8) & (Z_ < W1 + 8) & (Y_ < AX - 40)
    d[k] = np.maximum(d[k], .0010)                                                          # no pale line round the inlets
    k = is_("barrel", "rod", "brake", "gas") & (np.abs(n[:, 2]) < .25) & (np.hypot(X_, Y_ - AX) > 6.0) & ~(is_("brake") & (Z_ > Z(1168)) & (Z_ < Z(1206)))
    d[k] = np.maximum(d[k], .0010)                                                           # the flat faces of a round part have no edges to wear
    steel = ~(wood | dark | case | bul)
    c0 = c.copy()
    c = SF.metal(c, p, n, A_, d, noise, steel, 1.0, nicks=.5, wear=.42, halo=.42, keep=show.kept); show.steel(steel, c0, .38, A_)
    for q, sheen, nicks, wear in ((is_("rsight", "fsight"), .75, .2, .35), (is_("cover", "receiver"), .95, .25, .32), (plum, .95, .3, .35)):      # close to the eye: calm
        if q.any(): c = np.where(q[:, None], SF.metal(c0, p, n, A_, d, noise, q, sheen, nicks=nicks, wear=wear, halo=wear, keep=show.kept), c); show.steel(q, c0, .40, A_)
    if plum.any():                                                                          # brown is stronger here and thinner there; the ridge a little lighter, rubbed copper on the knob
        t = noise(p[plum], 34, 71)[:, None]; c[plum] = c[plum] * (.90 + .20 * t) * np.array([1.0, .985, .98])
        k = is_("knob"); t = SF.ss(.5, .8, noise(p[k], 60, 75))[:, None] * .35; c[k] = c[k] * (1 - t) + np.array([112., 88, 76]) * t; show.rubbed(k, t[:, 0], A_)
    k = steel & is_("shroud", "band", "gas", "brake", "guard", "barrel")              # polished steel, thinly blued: grey in places
    t = SF.ss(.52, .74, .6 * noise(p[k] * (1, 1, .5), 38, 72) + .4 * noise(p[k], 150, 73))[:, None]; c[k] = c[k] * (1 - .16 * t) + np.array([92., 94, 98]) * .16 * t * A_[k][:, None]; show.rubbed(k, .4 * t[:, 0], A_)
    r = np.hypot(X_, Y_ - AX)
    k = is_("fsight") & (np.abs(X_) < 1.9) & (Y_ > AX + HOOD[0] - HOOD[1] + 1.4) & (Y_ < SIGHT + .4) & (np.abs(Z_ - ZF) < 2)
    c[k] = np.array([15., 15, 17]); show.dull(k, .4)                                                           # the post nearly black
    k = is_("fsight") & (np.hypot(X_, Y_ - AX - HOOD[0]) < HOOD[1] - 1.0) & ~k; c[k] *= .55; show.dull(k, .5)
    show.hole(c, is_("brake") & (r < 7.8) & (Z_ > Z(1166)) & (Z_ < Z(1212)), (17, 17, 18)); show.hole(c, is_("brake") & (r < 4.9) & (Z_ > Z(1200)), (11, 11, 12))
    if wood.any():
        P_, Q, a, e = p[wood], n[wood], A_[wood], d[wood]
        zz, yy = Z_[wood], Y_[wood]
        B_ = P_ + np.stack([noise(P_, 24, 60 + i) - .5 for i in range(3)], -1) * (.018, .018, .05)
        hg = is_("wood_hguard")[wood]
        W = np.where(hg[:, None], SF.walnut(B_, Q, a, e, noise, (0, .0, 1), (.030, .02), 43, .28), SF.walnut(B_, Q, a, e, noise, (0, .06, 1), (.020, .05), 47, .30))
        blot = SF.ss(.44, .68, .45 * noise(P_ * (1, 1, .30), 34, 93) + .55 * noise(P_ * (1, 1, .08), 120, 94))[:, None]
        W = W * (1.14, .90, .68) * (1 - blot * np.array([.38, .47, .50]))                    # shellac on birch: narrower streaks than on the Mosin
        g = lambda a_, b_, s: np.exp(-((zz - (a_ + b_) / 2) / ((b_ - a_) / 2)) ** 2) * s
        W = WD.settle(W, "svt40", not fpv, GAIN[not fpv])
        W = SF.used_wood(W, P_, Q, a, e, noise, 69, steel=p[steel][::7], hands=np.maximum(g(Z(215), Z(310), 1.), g(Z(560), Z(760), .6)), used=.85, keep=show.kept)
        W = WD.settle(W, "svt40", not fpv, GAIN[not fpv])                                    # orange shellac (woods.py)
        k = (np.abs(yy - AX + 6) < 7.4) & (zz > Z(551)) & (zz < Z(673)) & (np.abs(Q[:, 1]) < .8) & (yy < AX + 1.2); W[k] *= .90      # grime in the finger groove
        if not fpv: s_ = (zz < B0 + 9) & (Q[:, 2] < -.5); W[s_] = base * (.4 + .6 * a[s_])[:, None]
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

    def ringed(sel, u, v, w):
        """An inspector's mark: a small ring round a letter."""
        k = sel & (np.abs(np.hypot(u, v) - w) < .16); c[k] = c[k] * .4 + 28; show.deeper(k, .12)
    if not fpv:                                                                              # holes and slots are only painted on the carried model
        sh = is_("shroud") & (np.abs(n[:, 0]) > .3)
        for xs, y0, r_ in ((TOPH, 15.2, 4.1), (MIDH, -.7, 4.2)):
            for q in xs: show.hole(c, sh & (np.hypot(Z_ - Z(q), Y_ - Y(y0)) < r_), (13, 13, 14))
        an = np.degrees(np.arctan2(np.abs(X_), -(Y_ - AX - 1)))
        for q in LOWH: show.hole(c, is_("shroud") & (Y_ < SEAM) & (np.hypot(Z_ - Z(q), np.radians(an - 42) * 13.8) < 4.2), (13, 13, 14))
        h = is_("wood_hguard")
        for q in (737, 773, 809.5, 845): show.hole(c, h & (np.abs(Z_ - Z(q)) < 11.4) & (np.abs(Y_ - Y(17.3)) < 2.9), (14, 12, 11))
        b = is_("brake") & (r > 8.5) & (Y_ > Y(-3.6)) & (np.abs(X_) > 2.4)
        for q in (1172, 1178.3, 1184.6, 1190.9, 1197.2, 1203.5): show.hole(c, b & (np.abs(Z_ - Z(q)) < 1.4), (13, 13, 14))
    if fpv:
        # Tula's arrow in its oval and the year on the ring's flat, read from behind; inspectors' marks beside it; number on the sight's base and the arm
        flat = is_("receiver") & (n[:, 1] > .8) & (np.abs(X_) < 6.4) & (Z_ > Z(546.4)) & (Z_ < Z(561))
        mark(flat, "1941", (X_ + 3.6) / 7.2, (Z(550.6) - Z_) / 3.0, 2.3, .62, (112, 112, 112))
        u, v = X_, Z_ - Z(555.6); k = flat & (np.abs(np.hypot(u / 2.0, v / 4.0) - 1) < .075); c[k] = c[k] * .35 + 74; show.deeper(k, .12)
        k = flat & (((np.abs(u) < .17) & (np.abs(v) < 2.5)) | ((np.abs(np.abs(u) - (2.5 - v) * .62) < .20) & (v > .9) & (v < 2.6)) | ((np.abs(np.abs(u) - .85) < .15) & (v > -2.6) & (v < -1.0)) | ((np.abs(v + 2.5) < .15) & (np.abs(u) < .95))); c[k] = c[k] * .35 + 74; show.deeper(k, .12)
        base_ = is_("receiver") & (n[:, 1] > .8) & (Z_ > Z(561.4)) & (Z_ < Z(570)); mark(base_, "DE1204", (X_ + 6.4) / 10., (Z(567.4) - Z_) / 2.6, 3.8, .6, (118, 118, 116))
        sh = is_("receiver") & (X_ > 10) & (Z_ > Z(546.4)) & (Z_ < Z(566))
        for q, t in ((549.6, "K"), (555.0, "B"), (560.6, "O")): u, v = Y_ - Y(11.4), Z_ - Z(q); ringed(sh, u, v, 1.35); mark(sh, t, (1.0 - u) / 2.0, (v + .9) / 1.8, 1.0, .6)
        arm = is_("knob") & (n[:, 1] > .75) & (X_ < 24) & (X_ > 11); mark(arm, "3 1 7", (Z(542.4) - Z_) / 10., (22 - X_) / 4.0, 2.4, .5)
        cv = is_("cover") & (n[:, 1] > .5) & (np.abs(X_) < 6); mark(cv, "DE1204", (X_ + 5.0) / 10., (Z(449) - Z_) / 2.8, 3.6, .5)
        leaf = is_("rsight") & (n[:, 1] > .8) & (np.abs(X_) < 4.5) & (Z_ > Z(583.5)) & (Z_ < Z(624))      # range scale: hundreds of metres
        for i in range(14):
            z0 = Z(586) + i * 2.6; s_ = -1 if i % 2 else 1; k = leaf & (np.abs(Z_ - z0) < .17) & (X_ * s_ > (.6 if i % 2 == 0 else 2.2)); c[k] = c[k] * .5 + np.array([140., 141, 142]) * .5; show.deeper(k, .08)
            if i % 2 == 0: mark(leaf & (X_ < 0), str(1 + i), (X_ + 3.0) / 2.8, (z0 + 1.0 - Z_) / 2.0, 1.4, .6, (146, 147, 148))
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
