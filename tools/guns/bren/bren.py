"""bren.py : Bren Mk 1 (the game's, item 29) and Mk 3 (1944, short barrel), made new from photos 2026-12-28, at real size (1156 and 1090 mm; the game's is 1138). BREN_VARIANT = mk1 | mk3.
Mk 1: four photos of a Lithgow of 1943, joined and levelled into mk1_left_mm.png (4 pixels a mm, muzzle at z 800, bore at y 0): every G(z, y) below is read off that picture. Right side: *_right_*, widths: vm_mk1m_1, _9.
Mk 3: vm_mk3_0 to 8 (left side vm_mk3_8: 0.72 mm a pixel); what is not listed under M3 is the Mk 1's. Millimetres, x right, y up, z to the muzzle, bore at y = AX, trigger where the game's is.
As in the game the legs are down and the carrying handle is folded to the left. The legs lean forward so that the feet end at the game's height.
The sights stand on the line of the game's aiming eye (17 mm left of the bore, 1 degree down): the Mk 1's rear sight is therefore raised by its drum (8 mm), the front sight 6 mm lower than real."""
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
from cast import Script, across, along, at, circ, tube, turn_z, vertical
from outline import body, both, pts, soft
from solids import box, capsule, curve, dome, oval, side, strap

VAR = os.environ.get("BREN_VARIANT", "mk1")
M3 = VAR == "mk3"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 1.8, "drum": 1.4, "fsight": 1.2, "upper": 1.1, "lid": 1.3, "catch": 1.4, "cover": 1.0, "step": .9, "rail": .9, "lower": .6, "frame": .85, "guard": .8, "bblock": .9, "gfront": .6, "barrel": .55, "collar": .8, "harm": 1.0, "gblock": .6, "gas": .5, "bipod": .5,
         "leg": .35, "foot": .35, "cap": 1.0, "wood_butt": .4, "bplate": .3, "wood_grip": .8, "wood_handle": 1.1, "mag": .95, "round": .6, "handle": 1.2, "slide": .8, "trigger": .9, "pin": .9, "lever": 1.0, "latch": 1.0}
GAIN = (1.1, 1.35)
CREASE = {"wood_butt": 32, "wood_grip": 40, "wood_handle": 40}

AX, DZ = 57.0, 13.0
Z = lambda z: z + DZ
Y = lambda y, X=0: y + AX
G = lambda q: (q[0] + DZ, q[1] + AX)
O.setup(G, Z, Y)
line = lambda z: 108.6 - .0167 * z                                       # height of the line of sight at our z (6.4 mm above the game's: aimed, the gun is held that much lower)
OFF = lambda z: -17.25 - .0012 * z                                       # and its place beside the bore
TRAVEL = 66.0
MUZ, BUTT = (740.0, -346.0) if M3 else (800.0, -358.0)
FOLD = 100.0                                                             # the carrying handle: degrees to the left
RS, FS = (-45.0, 650.0) if M3 else (-94.5, 733.0)                         # rear aperture, front blade
WU, WS, WR, WL, WG = 17.0, 19.3, 21.0, 17.6, 14.0                        # half widths: magazine housing, ledge, rail, lower part, grip
PIN = G((37, -55))
TRIG = [(40, -62), (36, -66), (33.2, -74), (34.5, -82), (39, -87), (42.5, -88.5), (41, -90.5), (35, -87), (30.6, -81), (29.6, -73), (31.5, -65), (33, -57), (40, -57)]
GUARD = [(56, -58), (57.5, -70), (54.5, -82), (47, -89.5), (38, -92.5), (28, -92.8), (17, -90.5), (9.5, -84), (9.0, -76), (11, -67), (16, -59)]
GRIP = [(6, -62, 3), (-8, -53.5, 2), (-51, -53.5, 3), (-49, -62), (-43.4, -71), (-42, -82), (-45, -97), (-52, -124), (-58, -147, 8), (-58, -156, 5), (-50, -159, 5), (-12, -161, 6), (-6, -157, 4), (-1.5, -130), (1, -106), (4, -93, 6), (9, -85, 3)]
HANDLE = [(0, 9.5), (1, 11.5), (24, 12.2), (60, 13.0), (104, 13.6), (107, 13.0), (108, 11.4)] if M3 else [(0, 9.0), (1.4, 17.0), (4, 19.4), (8, 19.0), (12, 16), (19, 12.9), (28, 12.2), (45, 14.0), (62, 15.0), (78, 14.4), (90, 12.6), (97, 12.6), (103, 14.2), (108, 13.8), (111, 12.0)]
H0, TILT = ((321, 53), 14.0) if M3 else ((331, 58), 14.4)                # where the handle begins (upright), its slope


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["handle"], "gunlock01": ["slide"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (_to_fpv, {"w_bren": None, "mag2": ["w_mag"]})}


def folded(s, z=0.0, y=0.0, tilt=0.0):
    """A solid drawn round the origin: tilted, set at (z, y) above the bore, then turned with the carrying handle about the bore."""
    return s + (" | rot(0,%.3f,0)" % tilt if tilt else "") + at(0, y, z + DZ) + " | rot(%.3f,0,0)" % -FOLD + at(0, AX, 0)


def handle_axis(s):
    """Place on the folded handle's axis (our mm), s from its front end."""
    z, r = H0[0] - s * math.cos(math.radians(TILT)), H0[1] + s * math.sin(math.radians(TILT))
    a = math.radians(FOLD)
    return np.array([-r * math.sin(a), AX + r * math.cos(a), z + DZ])


# --------------------------------------------------------------------------- receiver

def upper(P):
    top = [(194, -14), (194, 30), (40, 30), (40, 20, 2), (22, 18, 2), (6, 9, 3), (-46, 9, 1), (-50, 13, 2), (-64, 10.5), (-86, 8, 4), (-98, 2, 3), (-103, -6), (-103, -14)] if M3 else [(194, -14), (194, 30), (40, 30), (40, 23, 2), (37, 17.5, 3), (-70, 18), (-80, 19.5, 3), (-90, 17.5, 5), (-97, 10, 5), (-101, 2), (-103, -14)]
    well = box(Z(71), Z(159), -13.6, 13.6, Y(6), 140)
    dents = [across([(side(s, WU - 4, 30)[0], q := capsule(Z(166), Z(191), Y(15), 11, 7)), (side(s, WU - 4, 30)[1], q)]) for s in (-1, 1)] if M3 else []
    P.part("upper", body(pts(top), -WU, WU, 1.3, 3), well, *dents)
    P.part("lid", body(pts([(197, 27), (197, 33.6, 1), (68, 43, 1), (68, 29.6)]), -18.8, 18.8, .8, 2), box(Z(70.4), Z(159.6), -13.8, 13.8, Y(0), 140))
    P.part("inner", box(Z(71.5), Z(158.5), -13.5, 13.5, Y(4), Y(8)))
    # magazine catch: block, lever with its ring
    P.part("catch", body(pts([(67.6, 38, 1), (67.6, 25), (39, 24), (39, 30, 1), (46, 30.4, 1), (48, 32.6, 1), (56, 33.4, 1), (61, 38.5, 1.5)]), -9.4, 9.4, .7, 2))
    a, b, c, e = np.array((62.0, 36.0)), np.array((57.0, 55.0)), 7.2, []
    for t in np.linspace(-.5 * math.pi + .75, 1.5 * math.pi - .75, 15):
        q = a + (b - a) * (.56 + .44 * math.sin(t)); e.append((c * math.cos(t), Y(q[1]), Z(q[0])))
    P.part("catch", tube([(e[0][0] * .8, Y(33), Z(62.6))] + e + [(e[-1][0] * .8, Y(33), Z(62.6))], 1.9, 10)); P.part("pin", across([(-10.6, circ(*G((61.5, 35)), 2.0, 14)), (10.6, circ(*G((61.5, 35)), 2.0, 14))]))
    # ledges, side rails with the slot of the cocking handle on the right
    slot = box(Z(-66), Z(142), 16.4, 40, Y(-27), Y(-14.6))
    P.part("step", body(pts([(358, -19.4, 1), (276, -19.4), (270, -13, 2), (-92, -13), (-92, -26), (358, -26)]), -WS, WS, .6, 2), slot)
    P.part("rail", body(pts([(361, -25.6, 1), (-92, -25.6), (-92, -36.6), (361, -36.6)]), -WR, WR, 1.0, 2), slot)
    P.part("slide", box(Z(76), Z(140), 16.0, 18.4, Y(-26), Y(-15.6)))
    # barrel seat, dust cover, latch of the barrel
    P.part("bblock", body(pts([(247, 19.4, 2), (195, 19.8), (195, -17.6), (267, -17.6), (261, -13.6), (254.5, -8), (249.6, 0), (247, 9)]), -WS, 20.6, .5), turn_z([(Z(240), 14.2), (Z(300), 14.2)], 34, 0, AX))
    P.part("bblock", body(pts([(231, 21, 1), (194, 21, 1), (194, 4.6, 1), (231, 4.6, 1)]), -21.4, -WS + 1, .6)); P.part("bblock", body(pts([(198, 9, 1), (241, 9, 3), (246, 3, 5), (250, -5, 5), (257, -11.4, 4), (268, -13.6), (268, -17), (198, -17)]), 19.4, 21.6, .5))
    P.part("latch", body(pts([(222, 18, 1), (205, 18, 1), (204.4, -5), (205, -58, 6), (209, -67.5, 5), (218, -67.5, 5), (223, -58, 6), (223, -4)]), -25.4, -20.8, .9, 2)); P.part("pin", turn_z([(Z(192.6), 2.8), (Z(193), 3.4), (Z(232), 3.4), (Z(232.4), 2.8)], 16, -21.4, Y(14)))
    P.part("cover", body(pts([(289, 21.4, .6), (289, 16.6), (285, 16.6), (283, 18.6), (197, 26.4), (197, 30.4, .6)]), -14.4, 14.4, .5, 2)); P.part("cover", body(pts([(225, 27), (219, 29.6, 3), (213, 36, 1.5), (208, 35, 1.5), (197, 30), (197, 27)]), -8, 8, .5))
    for i in range(7): z = 280 - i * 8.2; P.part("cover", box(Z(z) - 1.7, Z(z) + 1.7, -12, 12, Y(20.4 + i * .8), Y(23.3 + i * .82)))
    # front body with the gas holes, lower part
    holes = [across([(side(s, 14.4, 30)[0], q := circ(*G((437 - 6.6 * i, y)), 1.6, 12)), (side(s, 14.4, 30)[1], q)]) for s in (-1, 1) for i in range(5) for y in (-21.4, -26)]
    P.part("gfront", body(pts([(459, -17.5, 2), (459, -37), (356, -37), (356, -19, 1), (366, -17, 5), (374, -14.6, 5), (425, -15, 2)]), -WL, WL, 2.0, 3), *holes)
    P.part("lower", body(pts([(457, -36), (455, -42, 2), (438, -45, 3), (424, -51.4, 3), (62, -51.6, 5), (51.6, -54), (51.6, -36)]), -WL, WL, .8, 2)); P.part("lower", body(pts([(384, -50), (384, -58.6), (64, -59), (60, -50)]), -13.4, 13.4, .5), box(Z(68), Z(284), -9, 9, -40, Y(-55)))
    for s in (-1, 1): P.part("lower", across([(side(s, 7.4, 12.6)[0], q := circ(*G((415, -51.4)), 11.2, 30)), (side(s, 7.4, 12.6)[1], q)]), across([(-30, q := circ(*G((415, -51.4)), 3.6, 18)), (30, q)]))
    P.part("lower", body(pts([(440, -44), (430, -47, 3), (421, -60), (408, -62), (398, -55, 2), (396, -48), (402, -44)]), -7.6, 7.6, .4))


GF = curve([(-162, -9.0), (-160, -7), (-155, -5.4), (-130, -1.5), (-106, 1.0), (-96, 3.0), (-89, 7.0), (-84, 8.6), (-70, 8.0), (-62, 5.4), (-54, -4), (-49, -8)])
GR = curve([(-162, -52), (-159, -55), (-155, -58.4), (-147, -57.6), (-124, -52), (-97, -45), (-82, -42), (-71, -43.4), (-62, -48), (-54, -51), (-49, -52)])


def grip_at(y, n=40, k=0.0):
    """Section of the grip (x, z) at the height y above the bore."""
    a, b, w = GF(y) - k, GR(y) + k, (WG - k) * (1 if y > -156 else 1 - .05 * (-156 - y))
    c, h, e = (a + b) / 2, (a - b) / 2, 2.9
    s = lambda v: math.copysign(abs(v) ** (2 / e), v)
    return (Y(y), [(w * s(math.cos(t)), Z(c + h * s(math.sin(t)))) for t in (2 * math.pi * (j + .5) / n for j in range(n))])


def frame(P):
    """Trigger group, grip, cocking handle, end of the receiver."""
    P.part("frame", body(pts([(52.4, -35), (52.4, -58, 5), (14, -61, 4), (6, -62), (-8, -54), (-51, -54), (-56, -57.6, 2), (-104, -58, 2), (-111, -57, 2), (-112, -39, 2), (-101, -36, 1), (-90, -35)]), -16.4, 16.4, 1.6, 3))
    P.part("frame", body(pts([(68, -50), (61, -58, 3), (59.4, -67), (54, -64), (50, -57, 3), (50, -50)]), -7.0, 7.0, .8)); P.part("guard", strap(O.smooth(GUARD, 4), 3.4, 6.6)); P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.4, 3.4, .5, 2))
    for s in (-1, 1): P.part("frame", body(pts([(-62, -37), (-100, -37), (-101, -43, 3), (-90, -51, 5), (-66, -51, 5), (-58, -44, 3)] if False else [(-58, -36), (-104, -36), (-104, -42, 3), (-86, -48, 5), (-66, -48, 4)]), *side(s, 16.0, 18.6), 1.4, 2))
    P.part("frame", body(pts([(12, -40), (-20, -39), (-20, -46.4), (2, -46.4)]), -17.8, -16, .3)); P.part("lever", across([(-19.0, circ(*G((20, -42)), 4.4, 24)), (-18.6, circ(*G((20, -42)), 5.4, 24)), (-16, circ(*G((20, -42)), 5.4, 24))])); P.part("lever", body(pts([(20, -38.4, 1), (35, -49.4, 1.4), (33, -53.6, 1.4), (17, -45.6, 1)]), -20.6, -18.2, .6)); dome(P, "lever", G((34.4, -51.6)), 3.0, -1, 17, 22.4)
    P.part("frame", body(pts([(30, -40, 1), (-15, -40, 1), (-15, -48.6, 1), (30, -48.6, 1)]), 16, 18.0, .5))
    for q, r in (((21, -44.4), 3.4), ((-1, -43), 2.6), ((37, -54), 2.2)): dome(P, "pin", G(q), r, 1, 16.0, 18.9)
    dome(P, "pin", G((37, -54)), 2.2, -1, 16.0, 17.3); dome(P, "pin", G((57, -46)), 2.2, -1, WL - .4, WL + .7)
    P.part("wood_grip", vertical([grip_at(y) for y in (-160.6, -160, -158, -155, -150, -143, -132, -120, -112, -106, -101, -97, -93.5, -90, -87, -84, -80, -75, -70, -66, -62, -58, -54, -50)])); P.part("pin", vertical([(Y(-161.6), circ(0, Z(-32), 6.4, 22)), (Y(-158), circ(0, Z(-32), 6.4, 22))]), vertical([(Y(-164), circ(0, Z(-32), 4.6, 18)), (Y(-160.4), circ(0, Z(-32), 4.6, 18))]))
    # cocking handle, folded forward
    z = lambda q: Z(76 + q); X = 26.4
    P.part("handle", turn_z([(z(0), 5.4), (z(1), 6.4), (z(26), 6.4), (z(28), 5.4), (z(31), 5.0), (z(34), 6.4), (z(40), 8.0), (z(44), 8.3), (z(55), 7.6), (z(58), 6.6), (z(59), 5.0)], 26, X, Y(-20.6))); P.part("handle", box(z(3), z(22), 17.6, X, Y(-26), Y(-15.4)))
    for k in (44.6, 47.6, 50.6): P.part("handle", turn_z([(z(k) - .7, 8.0), (z(k) - .4, 8.7), (z(k) + .4, 8.6), (z(k) + .7, 7.8)], 26, X, Y(-20.6)))
    # block at the rear
    P.part("cap", body(pts([(-79, 8.6, 1), (-88, 8.6, 5), (-99, 3, 4), (-104, -7), (-105.4, -35, 1), (-88, -35.6, 1), (-85, -12), (-83, -4), (-79, -4)] if M3 else [(-78, 19.8, 1), (-87, 19.8, 6), (-96, 13.6, 5), (-101.6, 3), (-105.4, -35, 1), (-88, -35.6, 1), (-85, 0), (-83, 4.4), (-78, 4.4)]), -WS - .6, WS + .6, .9, 2))
    y = 2.0 if M3 else 9.0
    for s in (-1, 1): dome(P, "pin", G((-88, y)), 3.8, s, WS, WS + 2.6)


# --------------------------------------------------------------------------- barrel, gas system, legs

def front(P):
    m = MUZ
    if M3:
        prof = [(240, 11.4), (440, 11.2), (441, 12.8), (490, 12.8), (491, 11.0), (560, 11.0), (561, 10.2), (m - 78, 10.0), (m - 60, 10.4), (m - 30, 12.8), (m - 4, 15.6), (m - 1, 15.7), (m, 15.0)]
        deep = m - 58
    else:
        prof = [(240, 13.3), (300, 13.3), (520, 13.6), (558, 13.6), (559, 11.3), (705, 11.2), (705.6, 11.7), (m - 55, 11.7), (m - 4, 15.4), (m - 1, 15.5), (m, 14.8)]
        deep = m - 46
    P.part("barrel", turn_z([(Z(a), r) for a, r in prof], 40, 0, AX), turn_z([(Z(deep), 5.6), (Z(m - 2), 13.0), (Z(m + 2), 14.2)], 34, 0, AX), turn_z([(Z(deep - 40), 3.95), (Z(deep + 4), 3.95)], 20, 0, AX))
    # collar with its holes, arm and grip of the carrying handle
    c0, c1 = (338, 379) if M3 else (347, 385); rb = 11.3 if M3 else 13.4; rc = rb + 2.7
    cut = []
    for i in range(3):
        zc = c0 + (c1 - c0) * (i + .75) / 3.5 + 1
        for y in (-6.6, 6.6): cut.append(across([(-40, q := circ(Z(zc), AX + y, 3.8, 18)), (40, q)])); cut.append(vertical([(AX - 40, q := circ(y, Z(zc), 3.8, 18)), (AX + 40, q)]))
    P.part("collar", turn_z([(Z(c0), rb - 1), (Z(c0) + .1, rc - .8), (Z(c0 + 1), rc), (Z(c1 - 1), rc), (Z(c1) - .1, rc - .8), (Z(c1), rb - 1)], 40, 0, AX), *cut); P.part("inner", turn_z([(Z(c0 + 2), rb + .25), (Z(c1 - 2), rb + .25)], 40, 0, AX))
    if M3: A, B = [(c1 - 2, rc - 1), (374, 22, 3), (357, 38, 3), (344, 52, 3), (326, 63, 2), (320, 59, 2), (324, 48, 3), (336, 34, 3), (342, 24, 3), (c0 + 1, rc - 1)], [(346, 50, 5), (328, 64, 2), (319, 60, 2), (322, 46, 3), (336, 36, 5)]
    else: A, B = [(383, rc - 1), (376, 18.5, 3), (357, 44, 1), (346, 54), (338, 50), (343, 36, 4), (342, 26), (342.5, rc - 1)], [(357, 44, 2), (336, 66.6, 2), (331, 65, 2), (331, 55), (338, 45, 6), (346, 37, 6), (354, 39, 4)]
    q = lambda L, w, b: body([(u[0] - DZ, u[1] - AX) for u in pts(L)], -w, w, b, 2)
    P.part("harm", folded(q(A, 5.4, 1.0))); P.part("harm", folded(q(B, 8.2, .8)))
    e = (334, 52) if not M3 else (333, 50)
    for s in (-1, 1): P.part("pin", folded(across([(side(s, 7.8, 9.2)[0], u := circ(0, 0, 4.2, 20)), (side(s, 7.8, 9.2)[1], u)]), e[0] + 7, e[1] - 1))
    prof = [(-s, r) for s, r in HANDLE][::-1]; n = len(HANDLE)
    if M3:
        P.part("harm", folded(turn_z([(-24, 13.2), (-22, 13.4), (-3, 12.8), (0, 11.0)], 34), *H0, TILT)); P.part("wood_handle", folded(turn_z([p for p in prof if p[0] <= -23], 36), *H0, TILT))
    else:
        P.part("harm", folded(turn_z([(-3.4, 18.6), (-1.6, 18.2), (0, 9)], 38), *H0, TILT)); P.part("wood_handle", folded(turn_z([p for p in prof if p[0] <= -3] and [(-111, 12.0)] + [p for p in prof if -111 < p[0] <= -4], 38), *H0, TILT))
    P.part("pin", folded(turn_z([(-HANDLE[-1][0] - 1.4, 6.4), (-HANDLE[-1][0] + 2, 6.4)], 20), *H0, TILT))
    # gas block with the regulator, piston tube, flange
    g0, g1 = 535, 571; gr = 13.0 if M3 else 14.6
    P.part("gblock", turn_z([(Z(g0), gr - .8), (Z(g0 + .8), gr), (Z(g1 - .8), gr), (Z(g1), gr - .8)], 40, 0, AX)); P.part("gblock", body(pts([(568, -6), (537, -6), (536, -22), (538, -34, 6), (550, -41.6, 10), (563, -36, 8), (567, -24, 4)]), -12.4, 12.4, 1.0, 2))
    P.part("gblock", across([(-17.4, circ(*G((551, -25)), 13.8, 40)), (-16.6, circ(*G((551, -25)), 14.8, 40)), (-12, circ(*G((551, -25)), 14.8, 40))]), across([(-19, circ(*G((551, -25)), 12.2, 36)), (-14.2, circ(*G((551, -25)), 12.2, 36))]))
    for w, h in ((24.6, 6.4), (6.4, 24.6)): P.part("gblock", box(Z(551) - w / 2, Z(551) + w / 2, -16.6, -14, Y(-25) - h / 2, Y(-25) + h / 2))
    P.part("gblock", across([(-17.6, circ(*G((551, -25)), 4.6, 22)), (-14, circ(*G((551, -25)), 5.4, 22))])); P.part("gblock", across([(12, circ(*G((551, -25)), 12.6, 36)), (14.8, circ(*G((551, -25)), 12.6, 36)), (15.4, circ(*G((551, -25)), 11.8, 36))])); P.part("gblock", body(pts([(562, -14, 2), (558, -11, 2), (540, -36, 2), (544, -39, 2)]), 14.6, 20.4, 1.0, 2))
    P.part("gas", turn_z([(Z(455), 11.6), (Z(505), 11.6), (Z(506), 9.2), (Z(516), 9.2), (Z(540), 9.0)], 34, 0, Y(-27))); P.part("bipod", turn_z([(Z(503), 12.6), (Z(504), 13.4), (Z(507.6), 13.4), (Z(508.4), 12.2), (Z(509), 13.4), (Z(528), 13.4), (Z(529), 12.6)], 36, 0, Y(-27)))
    if not M3: P.part("bipod", turn_z([(Z(478), 11), (Z(479.6), 23), (Z(483), 26.0), (Z(488), 26.6), (Z(491), 25.4), (Z(492.4), 11)], 40, 0, Y(-29)), box(Z(470), Z(500), -40, 40, Y(-14.5), 90))
    P.part("bipod", body(pts([(486, -4, 1), (479, -4, 1), (479, -20), (486, -20)]), -7, 7, .8))
    # head of the legs, legs and feet
    P.part("bipod", body(pts([(528, -30), (509, -30), (508.4, -62, 4), (513, -70, 4), (532, -69, 5), (537, -57, 3), (535, -45, 3), (529, -42, 2)]), -13.6, 13.6, 1.2, 2)); z, y = G((521, -58))
    P.part("bipod", across([(-17.6, circ(z, y, 7.0, 26)), (-16.8, circ(z, y, 8.0, 26)), (16.8, circ(z, y, 8.0, 26)), (17.6, circ(z, y, 7.0, 26))]), box(z - 10, z + 10, -19, -16.4, y - .9, y + .9)); P.part("bipod", turn_z([(Z(507), 9), (Z(508), 10), (Z(536), 10), (Z(537), 9)], 28, 0, Y(-71)))
    d = np.array([.51, -1.0, .84]); d /= np.linalg.norm(d); L = 238.0
    for s in (-1, 1):
        D = d * [s, 1, 1]; o = np.array([s * 9.0, Y(-68), Z(523)]); T = lambda a, b, r, name="leg", n=20: P.part(name, tube([tuple(o + D * a), tuple(o + D * b)], r, n))
        T(4, 30, 10.4, "bipod", 24)
        if M3: T(8, L - 4, 7.6)
        else: T(8, 168, 8.6); T(150, L - 4, 6.4, "leg", 18); T(158, 176, 10.6, "bipod", 22); c = o + D * 172; P.part("lever", body([(c[2] - 7, c[1] + 6), (c[2] + 5, c[1] + 8), (c[2] + 30, c[1] + 2), (c[2] + 29, c[1] - 2), (c[2] + 4, c[1] - 3), (c[2] - 6, c[1] - 4)], c[0] + s * 8 - 3, c[0] + s * 8 + 3, .8))
        f = o + D * L; r = lambda q: [(f[2] + a, f[1] + b) for a, b in q]
        P.part("foot", body(r([(-25, 0), (22, -1), (32, 9), (30, 11.5), (21, 3), (-23, 4), (-31, 10), (-33, 8)]), f[0] - 14, f[0] + 14, .8, 2)); P.part("foot", tube([tuple(f - D * 16), tuple(f + [0, 2, 0])], 8.6, 18))


def sights(P):
    # front: ring, crooked arm, base, two ears, blade
    z = FS; t = line(Z(z)) - AX; r = 12.4 if M3 else 13.6; x = OFF(Z(z))
    P.part("fsight", turn_z([(Z(z - 10), r - .8), (Z(z - 9), r), (Z(z + 9), r), (Z(z + 10), r - .8)], 38, 0, AX))
    P.part("fsight", along([(Z(z - 8), q := [(3, Y(r - 2)), (-6, Y(r + 3)), (-11, Y(t - 16)), (x - 8, Y(t - 16)), (x - 8, Y(t - 20)), (-14, Y(r - 7))]), (Z(z + 8), q)]))
    P.part("fsight", body(pts([(z + 11, t - 17), (z + 11, t - 8, 1), (z - 9, t - 8, 1), (z - 9, t - 17)]), x - 8.0, x + 8.0, .6, 2))
    for s in (-1, 1): P.part("fsight", body(pts([(z + 8.6, t - 9), (z + 8.6, t + 6.4, 1.6), (z - 8, t + 6.4, 1.6), (z - 8, t - 9)]), *side(1, x + s * 6.7 - 1.25, x + s * 6.7 + 1.25), .4), across([(x + s * 6.7 - 4, q := circ(*G((z, t + 1)), 2.7, 18)), (x + s * 6.7 + 4, q)]) if not M3 else across([(x + s * 6.7 - 4, q := circ(*G((z, t + .6)), 2.3, 16)), (x + s * 6.7 + 4, q)])); dome(P, "pin", (Z(z), Y(t - 12.6)), 2.9, -1, -x + 7.4, -x + 9.2)
    P.part("fsight", body(pts([(z + 6, t - 9), (z + 2.4, t), (z - 1.6, t), (z - 4, t - 9)]), x - 1.05, x + 1.05, .12))
    # rear
    z = RS; t = line(Z(z)) - AX; x = OFF(Z(z)); hole = turn_z([(Z(z) - 20, 3.5), (Z(z) + 20, 3.5)], 26, x, Y(t))
    if not M3:
        k = lambda a, y: y + 8.0 * max(0.0, (24 - a) / 117)
        q = lambda L: pts([(u[0], k(u[0], u[1]), *u[2:]) for u in L])
        # the eyepiece: foot, leaf with a round top, a disc round the hole on its rear; all on the line of sight
        P.part("rsight", body(q([(-90, 29), (-90.8, 39), (-98, 39), (-98.6, 33), (-97, 29, 2), (-93, 27, 1)]), x - 6.0, x + 6.0, .8, 2))
        leaf = lambda g: [(x + sx * (3.0 + (3.0 - g) * math.cos(b)), Y(t + 2.8) + (3.0 - g) * math.sin(b)) for sx, bs in ((1, np.linspace(0, math.pi / 2, 7)), (-1, np.linspace(math.pi / 2, 0, 7))) for b in bs] + [(x - 6.0 + g, Y(t - 15)), (x + 6.0 - g, Y(t - 15))]
        P.part("rsight", along([(Z(z - 3.4), leaf(.7)), (Z(z - 2.8), leaf(0)), (Z(z + 3.0), leaf(0)), (Z(z + 3.6), leaf(.7))]), hole)
        P.part("rsight", turn_z([(Z(z - 4.9), 5.2), (Z(z - 4.5), 5.6), (Z(z - 2.8), 5.6)], 36, x, Y(t)), hole, turn_z([(Z(z - 5.3), 4.9), (Z(z - 3.2), 3.5)], 36, x, Y(t)))
        P.part("rsight", body(q([(22, 35.4, 1), (-92, 35.4), (-92, 38.4), (22, 38.4, 1)]), x - 4.4, x + 4.4, .4)); P.part("rsight", body(q([(22, 28, 1), (-92, 28), (-92, 31), (22, 31, 1)]), x - 4.4, x + 4.4, .4)); P.part("rsight", body(q([(20, 30), (-91, 30), (-91, 36), (20, 36)]), x - 2.6, x + 2.6, 0))
        P.part("rsight", body(q([(24, 24), (24, 37, 2), (12, 38.6, 2), (8, 24)]), x - 5, x + 5, .7)); P.part("rsight", body(q([(-85, 30), (-91.6, 30), (-91, 2), (-86, 2)]), x - 3.4, x + 3.4, .5))
        kn = lambda r: [((r - (.9 if j % 4 in (2, 3) else 0)) * math.cos(2 * math.pi * j / 96) + Z(-7), (r - (.9 if j % 4 in (2, 3) else 0)) * math.sin(2 * math.pi * j / 96) + Y(16.4)) for j in range(96)]
        c = lambda r, n=48: circ(Z(-7), Y(16.4), r, n)
        P.part("drum", across([(-34.4, kn(26.0)), (-33.6, kn(27.0)), (-24.6, kn(27.0)), (-23.8, kn(26.0))]), across([(-36, c(23.4)), (-29.6, c(21.4))])); P.part("drum", across([(-24.4, c(17)), (-21, c(17))]))
        for r in (18.4, 14.6, 11.0): P.part("drum", across([(-30.2, c(r)), (-29.4, c(r + .3))]), across([(-32, c(r - 1.2)), (-29, c(r - 1.2))]))
        P.part("drum", across([(-32.2, c(5.4, 24)), (-31.2, c(7.6, 24)), (-29, c(8.0, 24))])); P.part("pin", across([(-34.0, c(1.8, 14)), (-33.2, c(2.8, 14)), (-31, c(2.8, 14))]))
        P.part("upper", body(pts([(19, -13), (19, 12, 2), (-26, 12, 2), (-26, -13)]), -21.6, -16, .8)); P.part("upper", body(pts([(30, -17.4), (19, -11.6), (-26, -11.6), (-37, -17.4)]), -20.8, -16, .5))
    else:
        # ladder sight, upright: base with springs' screw, two posts, slide with the aperture, knob on top
        P.part("rsight", body(pts([(z + 8, 7), (z + 8, 14, 2), (z - 7, 15.6, 4), (z - 7, 7)]), x - 7.6, x + 8.0, .8, 2)); P.part("pin", across([(x - 9.4, circ(*G((z, 11)), 2.6, 18)), (x - 7, circ(*G((z, 11)), 2.6, 18))]))
        for s in (-1, 1): P.part("rsight", body(pts([(z + 2.0, 12), (z + 2.0, t + 24), (z - 2.0, t + 24), (z - 2.0, 12)]), x + s * 6.1 - 1.3, x + s * 6.1 + 1.3, .35))
        P.part("rsight", box(Z(z) - 2, Z(z) + 2, x - 7.4, x + 7.4, Y(t + 22.6), Y(t + 26))); P.part("rsight", box(Z(z) - 1.6, Z(z) + 1.6, x - 5, x + 5, Y(13), Y(16)))
        P.part("rsight", body(pts([(z + 3.4, t - 5.4, .8), (z + 3.4, t + 5.4, .8), (z - 3.4, t + 5.4, .8), (z - 3.4, t - 5.4, .8)]), x - 8.6, x + 8.6, .7, 2), hole, turn_z([(Z(z) - 6, 5.0), (Z(z) - 2.2, 4.5)], 26, x, Y(t))); P.part("pin", across([(x - 12.4, circ(*G((z, t)), 3.2, 20)), (x - 11.8, circ(*G((z, t)), 3.7, 20)), (x - 8.4, circ(*G((z, t)), 3.7, 20))]))
        P.part("rsight", vertical([(Y(t + 26), circ(x, Z(z), 2.0, 14)), (Y(t + 27.4), circ(x, Z(z), 2.0, 14)), (Y(t + 27.5), circ(x, Z(z), 4.2, 24)), (Y(t + 32), circ(x, Z(z), 4.2, 24)), (Y(t + 32.6), circ(x, Z(z), 3.6, 24))]))
        P.part("upper", body(pts([(30, 17), (20, 19.6, 2), (12, 19.6, 2), (6, 9), (30, 9)]), -21, -12, .8)); P.part("upper", box(Z(-52), Z(8), -20.6, -16, Y(-10), Y(9.6)))


if M3:
    BT = curve([(-346, 4.6), (-343, 5.8), (-335, 6.4), (-280, 3.6), (-232, 0.6), (-218, -2.6), (-206, -7), (-190, -11.4), (-176, -14), (-158, -14.6), (-130, -11), (-106, -7)])
    BB = curve([(-346, -108), (-333, -106.5), (-273, -87), (-243, -74), (-207, -62), (-160, -55), (-106, -52)])
else:
    BT = curve([(-346, -5.4), (-331, -4), (-300, -.6), (-284, .8), (-272, 5), (-262, 8.6), (-250, 9.8), (-240, 9.8), (-230, 8.2), (-220, 3), (-208, -2.4), (-195, -5), (-180, -5), (-140, -2.6), (-106, -1)])
    BB = curve([(-346, -124), (-330, -117.6), (-300, -105), (-280, -97), (-250, -86.4), (-230, -80), (-215, -76), (-200, -71), (-170, -64), (-140, -59.4), (-106, -57)])
BW = curve([(-350, 21.4), (-300, 21.4), (-250, 20.6), (-200, 18.6), (-150, 17.2), (-106, 17.4)])


def butt(P):
    end = -340.0 if M3 else -333.0
    f = lambda z, g=0.0, n=44: (Z(z), oval(Y(BT(z)) - g, Y(BB(z)) + g, BW(z) - g, n, 2.8, .05))
    C = [end, -320, -300, -288, -280, -272, -266, -258, -248, -238, -232, -226, -220, -214, -206, -196, -184, -170, -150, -130, -112, -104.6]
    mm = lambda L: [(800 - (u[0] - 45) / 4, (918 - u[1]) / 4, *u[2:]) for u in L]                # pixels of mk1_left_mm.png
    notch = [] if M3 else [across([(-40, q := pts(mm([(4150, 1262), (4160, 1211), (4200, 1187, 1), (4228, 1165, 2), (4257, 1162, 2), (4312, 1183, 2), (4327, 1194, 2), (4343, 1222, 2), (4364, 1287), (4372, 1340), (4150, 1340)]))), (40, q)])]
    P.part("wood_butt", along([f(z) for z in C]), *notch)
    P.part("cap", body(pts([(-104, 2 if not M3 else -5, 1), (-110, 0 if not M3 else -7, 1), (-110, -10), (-104, -10)]), -9, 9, .6))
    if M3:
        e = lambda z, k: (Z(z), oval(Y(BT(-338)) + .4 - k, Y(BB(-338)) - .4 + k, 21.8 - k * .5, 44, 3.0, .05)); P.part("bplate", along([e(-346.0, 6.4), e(-345.4, 3.4), e(-344.2, 1.4), e(-342.6, .4), e(-340, 0)]))
        for y in (-18, -84): P.part("pin", along([(Z(-346.2), circ(0, Y(y), 4.4, 20)), (Z(-344), circ(0, Y(y), 4.4, 20))]))
        P.part("bplate", box(Z(-344), Z(-322), -8, 8, Y(BT(-330)) - 1.5, Y(BT(-330)) + .9))
        P.part("lever", body(pts([(-222, -66), (-226, -76, 2), (-232, -88, 5), (-240, -94, 6), (-249, -89, 5), (-252, -80, 2), (-254, -76)]), -8.4, 8.4, .8, 2), across([(-20, q := circ(*G((-240, -85)), 3.8, 18)), (20, q)]))
        P.part("lever", box(Z(-156), Z(-105), 15.6, 18.4, Y(-36), Y(-23)))
    else:
        P.part("bplate", body(pts([(-330.6, -2.2, 1), (-347, -4.6, 7), (-353, -22), (-357, -60), (-358, -110), (-355.6, -122, 6), (-344, -125, 4), (-330.6, -121, 1), (-334.6, -112), (-336.4, -90), (-337.4, -72, 2), (-334, -64, 2), (-334, -57, 2), (-337.6, -50, 2), (-337.4, -36), (-334, -18)]), -22.6, 22.6, 3.2, 4), *[box(Z(-370), Z(-352.6 - 4.4 * min(1.0, i / 7)), -40, 40, Y(-18 - 7.6 * i) - 1.1, Y(-18 - 7.6 * i) + 1.1) for i in range(13)])
        a, b = np.array((-267.6, -42.6)), np.array((-298, -56.4)); u = (b - a) / np.linalg.norm(b - a); w = np.array([-u[1], u[0]]); ov = [tuple(a + 7.4 * (math.cos(t) * -u + math.sin(t) * w)) for t in np.linspace(-.5 * math.pi, .5 * math.pi, 10)] + [tuple(b + 7.4 * (math.cos(t) * u - math.sin(t) * w)) for t in np.linspace(-.5 * math.pi, .5 * math.pi, 10)]
        for s in (-1, 1): P.part("lever", body(pts(ov), *side(s, 19.0, 21.9), .5)); dome(P, "pin", G(a), 2.0, s, 21.4, 22.5, 12); dome(P, "pin", G(b), 2.0, s, 21.4, 22.5, 12)
        P.part("bplate", across([(21, circ(*G((-280, -48)), 4.0, 20)), (26, circ(*G((-280, -48)), 3.0, 20)), (26.4, circ(*G((-280, -48)), 6.0, 20)), (30, circ(*G((-280, -48)), 5.6, 20))]))
        P.part("lever", body(pts(mm([(4152, 1242, 2), (4160, 1213, 1), (4200, 1195, 2), (4228, 1178, 2), (4248, 1174, 2), (4282, 1189, 2), (4314, 1199, 3), (4324, 1220, 2), (4338, 1248, 2), (4364, 1288), (4364, 1318, 1), (4338, 1306, 2), (4306, 1272, 3), (4226, 1262, 3), (4200, 1238, 2)])), -14.6, 14.6, .5))
        P.part("lever", body(pts(mm([(4166, 1230), (4166, 1206), (4200, 1184), (4228, 1161), (4257, 1158), (4314, 1180), (4330, 1191), (4347, 1220), (4366, 1284), (4362, 1300), (4310, 1262), (4200, 1230)])), -8, 8, 0))
        c = G(mm([(4262, 1232)])[0]); P.part("lever", across([(-15.4, circ(*c, 12.0, 34)), (15.4, circ(*c, 12.0, 34))]), across([(-20, q := circ(*c, 3.6, 20)), (20, q)])); P.part("lever", across([(-9, q := circ(*G(mm([(4256, 1236)])[0]), 16.4, 34)), (9, q)]), across([(-20, q := circ(*c, 3.6, 20)), (20, q)]))
        for s in (-1, 1): P.part("pin", across([(side(s, 14.8, 16.4)[0], q := circ(*c, 6.2, 26)), (side(s, 14.8, 16.4)[1], q)]), across([(-20, q := circ(*c, 3.6, 20)), (20, q)]))
        P.part("lever", body(pts(mm([(4352, 1284), (4400, 1310), (4440, 1330), (4556, 1384), (4556, 1400, 1), (4440, 1347), (4400, 1333), (4345, 1314)])), -9, 9, .5)); P.part("lever", body(pts(mm([(4088, 1212), (4166, 1224), (4166, 1238), (4130, 1238), (4088, 1228, 1)])), -9, 9, .5))
        P.part("lever", box(Z(-172), Z(-105), 15.6, 18.6, Y(-30), Y(-15))); P.part("pin", tube([(20.4, Y(-20), Z(-282)), (24, Y(-20), Z(-282))], 2, 10) if False else across([(17, circ(*G((-164, -22.5)), 3.0, 16)), (19.0, circ(*G((-164, -22.5)), 3.0, 16))]))


MF = [(159, 20), (159, 37), (162.6, 55), (170, 73), (180, 92), (190, 106.5), (200, 118), (210, 128), (219.4, 139.0)]
MR = [(69, 20), (69.4, 43), (71.6, 57), (77.4, 77), (86.4, 97), (100, 121), (115, 141), (130, 159), (145, 175), (168.4, 195.4)]


def magazine(P):
    def res(L, n=25):
        q = np.array(O.CA.smooth(L, 6)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, q[:, i]) for i in (0, 1)], -1)
    F_, R_ = res(MF), res(MR); at_ = lambda t, k: tuple((1 - k) * np.array([np.interp(t * 24, range(25), F_[:, i]) for i in (0, 1)]) + k * np.array([np.interp(t * 24, range(25), R_[:, i]) for i in (0, 1)]))
    def band(k0, k1, t0=0.0, t1=1.0, n=17): T = np.linspace(t0, t1, n); return pts([at_(t, k0) for t in T] + [at_(t, k1) for t in T[::-1]])
    P.part("mag", body(band(0, 1), -12.2, 12.2, 2.4, 3), box(Z(74), Z(155), -9.6, 9.6, 0, Y(29)))
    P.part("mag", body(band(.03, .31, .12, .985), -13.2, 13.2, .9, 2)); P.part("mag", body(band(.39, .83, .12, .985), -13.2, 13.2, .7, 2)); P.part("mag", body(band(.885, .99, .12, .985), -13.0, 13.0, .8, 2))
    a, b = np.array((221.2, 137.6)), np.array((165.8, 196.6)); u = (b - a) / np.linalg.norm(b - a); n = np.array([u[1], -u[0]]); n = n if n[1] > 0 else -n
    P.part("mag", body(pts([tuple(a - n * .8), tuple(b - n * .8), tuple(b + n * 2.0), tuple(a + n * 2.0)]), -13.7, 13.7, .6)); P.part("mag", body(pts([(219.4, 131), (222, 139), (218, 142), (215, 133)]), -7, 7, .4)); P.part("mag", box(Z(76), Z(150), -9.4, 9.4, Y(26), Y(30)))
    z = Z(73.6); P.part("round", turn_z([(z, 6.0), (z + .4, 6.7), (z + 1.6, 6.7), (z + 2, 5.6), (z + 3.4, 5.7), (z + 45, 5.2), (z + 50, 4.2), (z + 56, 4.1), (z + 57, 3.9), (z + 68, 3.2), (z + 76, 1.2), (z + 77, .3)], 20, 2.0, Y(21.4)))


def script():
    P = Script()
    upper(P); frame(P); front(P); sights(P); butt(P); magazine(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("br_%s%s.glb" % (VAR, "" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- the carried model: closed simple solids

def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (16, 10, 6, 4)[k]; b_ = .8 if k == 0 else 0; m = MUZ; ex = [u[:2] for u in GRIP]
    P.part("upper", body(pts([(194, -14), (194, 30), (40, 30), (40, 20), (6, 9), (-86, 8), (-103, -6), (-103, -14)] if M3 else [(194, -14), (194, 30), (40, 30), (37, 17.5), (-86, 19), (-97, 10), (-103, -14)]), -WU, WU, b_, 2 if k == 0 else 1))
    P.part("lid", body(pts([(197, 27), (197, 33.6), (68, 43), (68, 27)]), -18.8, 18.8, .6 if k == 0 else 0))
    if k < 3: P.part("rail", body(pts([(360, -14), (-92, -14), (-92, -36.6), (360, -36.6)]), -WR + (1.0 if k else 0), WR - (1.0 if k else 0), b_)); P.part("lower", body(pts([(459, -16), (459, -40), (424, -51), (390, -58), (64, -59), (52, -36), (52, -30), (372, -16)]), -WL, WL, b_))
    else: P.part("rail", body(pts([(459, -14), (459, -40), (390, -58), (60, -58), (-92, -36), (-92, -14)]), -WR + 2, WR - 2, 0))
    if k == 0: P.part("step", body(pts([(276, -13), (-90, -13), (-90, -15), (276, -15)]), -WS, WS, 0))
    if k < 3: P.part("bblock", body(pts([(247, 19), (195, 19), (195, -17), (268, -17)]), -WS, WS, b_)); P.part("latch", body(pts([(222, 18), (205, 18), (205, -62), (209, -67), (218, -67), (223, -62)]), -25.0, -20.8, 0)); P.part("cover", body(pts([(289, 21), (289, 17), (197, 27), (197, 31), (213, 36), (221, 28)]), -14.4, 14.4, 0))
    if k < 2: P.part("catch", body(pts([(67, 38), (67, 25), (39, 24), (39, 30), (56, 33), (61, 38)]), -9.4, 9.4, 0)); P.part("catch", body(pts([(62, 36), (59, 36), (55, 54), (58, 54)]), -7, 7, 0))
    P.part("frame", body(pts([(53, -35), (53, -58), (6, -62), (-8, -54), (-51, -54), (-56, -58), (-111, -57), (-112, -38), (-90, -35)] if k < 2 else [(53, -34), (53, -59), (-111, -57), (-112, -34)]), -16.4, 16.4, b_))
    if k < 2:
        P.part("guard", strap([G(u) for u in ((57, -58), (57, -71), (53, -84), (38, -92.5), (24, -92.5), (9, -84), (12, -62))], 3.6, 6.4) if k == 0 else across([(x, [G(u) for u in ((61, -56), (59, -74), (48, -92), (18, -94), (5, -84), (10, -80), (22, -90), (45, -88), (54, -72), (55, -56))]) for x in (-5, 5)])); P.part("trigger", body([G(u) for u in ((40, -60), (34, -74), (42, -88), (38, -90), (30, -76), (33, -60))], -3.2, 3.2, 0))
        P.part("handle", turn_z([(Z(76), 6.2), (Z(108), 6.0), (Z(119), 8.4), (Z(134), 7.0)], (12, 6)[k], 26.4, Y(-20.6))); P.part("handle", box(Z(80), Z(98), 18, 26, Y(-25), Y(-16)))
    if k == 0: P.part("lever", body(pts([(24, -38), (36, -50), (32, -54), (16, -46)]), -20.4, -15, 0)); [P.part("lower", across([(side(s, 7.4, 12.6)[0], q := circ(*G((415, -52)), 11.2, 12)), (side(s, 7.4, 12.6)[1], q)])) for s in (-1, 1)]
    P.part("wood_grip", vertical([grip_at(y, (16, 10, 6, 4)[k]) for y in ((-160.5, -156, -145, -110, -96, -86, -70, -62, -50), (-160, -150, -100, -85, -50), (-160, -90, -50), (-160, -50))[k]]))
    P.part("cap", body(pts([(-79, 8), (-90, 8), (-104, -7), (-105.4, -35), (-88, -35.6), (-85, -12)] if M3 else [(-78, 19.8), (-90, 19), (-101, 5), (-105.4, -35), (-88, -35.6), (-85, 0)]), -WS - .6, WS + .6, 0)) if k < 3 else None
    prof = ([(240, 11.3), (440, 11.2), (442, 12.8), (489, 12.8), (491, 11), (560, 11), (562, 10.2), (m - 74, 10.0), (m - 3, 15.6), (m, 15.2)] if M3 else [(240, 13.4), (558, 13.6), (560, 11.3), (m - 55, 11.6), (m - 3, 15.4), (m, 15.0)]) if k < 2 else [(240, 12), (560, 12), (562, 10.6), (m - 60, 10.6), (m, 15.2)] if k == 2 else [(240, 12), (m - 60, 10.6), (m, 15.2)]
    P.part("barrel", turn_z([(Z(a), r) for a, r in prof], (18, 10, 6, 4)[k], 0, AX), *([turn_z([(Z(m - 44), 4.0), (Z(m - 2), 12.6), (Z(m + 1), 13.4)], 16, 0, AX)] if k == 0 else []))
    c0, c1 = (338, 379) if M3 else (347, 385); rc = 14.0 if M3 else 16.1
    if k < 3:
        P.part("collar", turn_z([(Z(c0), rc), (Z(c1), rc)], (16, 8, 6)[k], 0, AX)); q = lambda L, w: body([(u[0], u[1]) for u in L], -w, w, 0)
        P.part("harm", folded(q([(c1 - 2, 10), (356, 44), (336, 64), (322, 60), (338, 34), (c0 + 1, 10)], 6.0)))
        H = [(1.4, 13.2), (108, 13.4)] if M3 else [(1.4, 18), (9, 18.4), (20, 12.8), (58, 14.8), (92, 12.6), (111, 13.6)] if k < 2 else [(1.4, 16), (20, 13), (111, 13.4)]
        P.part("wood_handle", folded(turn_z([(-s, r) for s, r in H][::-1], (14, 8, 5)[k]), *H0, TILT))
        P.part("gblock", turn_z([(Z(535), 13.2 if M3 else 14.6), (Z(571), 13.2 if M3 else 14.6)], (16, 8, 6)[k], 0, AX)); P.part("gblock", body(pts([(566, -8), (537, -8), (537, -34), (550, -41), (564, -34)]), -15, 14, 0))
        P.part("gas", turn_z([(Z(455), 11.8), (Z(503), 11.8), (Z(504), 13.4), (Z(528), 13.4), (Z(529), 9), (Z(540), 9)] if k < 2 else [(Z(455), 12.4), (Z(540), 12.4)], (14, 8, 5)[k], 0, Y(-27)))
        if not M3 and k < 2: P.part("bipod", turn_z([(Z(480), 23), (Z(484), 26), (Z(491), 25)], (16, 8)[k], 0, Y(-32)))
        P.part("bipod", body(pts([(535, -30), (510, -30), (508, -64), (514, -80), (530, -80), (536, -64)]), -14, 14, b_))
    d = np.array([.51, -1.0, .84]); d /= np.linalg.norm(d); L = 238.0
    for s in (-1, 1):
        D = d * [s, 1, 1]; o = np.array([s * 9.0, Y(-68), Z(523)]); T = lambda a, b, r, name="leg", n_=(12, 6, 4, 3)[k]: P.part(name, tube([tuple(o + D * a), tuple(o + D * b)], r, n_))
        if k < 2 and not M3: T(4, 172, 8.8); T(160, L - 3, 6.6)
        else: T(4, L - 3, 7.8)
        f = o + D * L; P.part("foot", body([(f[2] + a, f[1] + b) for a, b in ([(-25, 0), (22, 0), (32, 9), (30, 11.5), (21, 4), (-23, 4), (-31, 10), (-33, 8)] if k == 0 else [(-32, 0), (31, 0), (31, 6), (-32, 6)])], f[0] - 14, f[0] + 14, 0)) if k < 3 else None
    z = FS; t = line(Z(z)) - AX; r = 12.4 if M3 else 13.6; x = OFF(Z(z))
    if k < 2:
        P.part("fsight", turn_z([(Z(z - 10), r), (Z(z + 10), r)], (16, 8)[k], 0, AX)); P.part("fsight", along([(Z(z - 8), q := [(3, Y(r - 4)), (-6, Y(r + 3)), (-11, Y(t - 8)), (x - 8, Y(t - 8)), (x - 8, Y(t - 20)), (-10, Y(r - 7))]), (Z(z + 8), q)]))
        for s in (-1, 1): P.part("fsight", box(Z(z - 8), Z(z + 8), x + s * 6.7 - 1.25, x + s * 6.7 + 1.25, Y(t - 9), Y(t + 6.4)))
        P.part("fsight", box(Z(z - 2), Z(z + 3), x - 1, x + 1, Y(t - 9), Y(t)))
    else: P.part("fsight", box(Z(z - 9), Z(z + 9), x - 6, x + 8, Y(4), Y(t + 6)))
    z = RS; t = line(Z(z)) - AX; x = OFF(Z(z))
    if M3:
        if k < 2: P.part("rsight", box(Z(z) - 2, Z(z) + 2, x - 7.2, x + 7.2, Y(8), Y(t + 26)), *([box(Z(z) - 9, Z(z) + 9, x - 4.8, x + 4.8, Y(16), Y(t - 6)), box(Z(z) - 9, Z(z) + 9, x - 4.8, x + 4.8, Y(t + 6), Y(t + 23))] if k == 0 else [])); P.part("rsight", box(Z(z) - 3.6, Z(z) + 3.6, x - 8.6, x + 8.6, Y(t - 5), Y(t + 5)))
        else: P.part("rsight", box(Z(z) - 3, Z(z) + 3, x - 7, x + 7, Y(6), Y(t + 24)))
    else:
        c = circ(Z(-7), Y(16.4), 27, n * 2 if k == 0 else n)
        P.part("drum", across([(-34, c), (-23.8, c)]), *([across([(-36, circ(Z(-7), Y(16.4), 22, 24)), (-29.6, circ(Z(-7), Y(16.4), 21, 24))])] if k == 0 else [])); P.part("drum", box(Z(-26), Z(18), -24.4, -15, Y(-12), Y(12)))
        P.part("rsight", body(pts([(24, 24), (24, 37), (-92, 46), (-92, 37), (8, 28)]), x - 4.4, x + 4.4, 0)); P.part("rsight", body(pts([(-90, 36), (-91, 58), (-97, 60), (-99.4, 48), (-93, 34)]), x - 6.6, x + 6.6, 0)); P.part("rsight", box(Z(-91), Z(-86), x - 3.4, x + 3.4, Y(2), Y(38))) if k < 2 else None
    end = -344.0 if M3 else -333.0
    C = ((end, -290, -276, -262, -240, -228, -216, -200, -170, -130, -104), (end, -285, -262, -236, -212, -170, -104), (end, -262, -230, -200, -104), (end, -220, -104))[k]
    P.part("wood_butt", along([(Z(z), oval(Y(BT(z)), Y(BB(z)), BW(z), n, 2.7, .05)) for z in C]))
    if M3: P.part("lever", body(pts([(-222, -66), (-234, -92), (-246, -92), (-254, -76)]), -8, 8, 0)) if k < 2 else None
    else:
        P.part("bplate", body(pts([(-331, -2), (-347, -4.6), (-354, -30), (-358, -112), (-352, -124), (-331, -121)] if k < 2 else [(-331, -2), (-350, -5), (-358, -118), (-331, -121)]), -22.4, 22.4, 2.0 if k == 0 else 0, 2 if k == 0 else 1))
        if k < 2: P.part("lever", body(pts([(-230, -70), (-252, -64), (-271, -70), (-296, -106), (-266, -91), (-246, -90)]), -11, 11, 0))
    q = lambda L: [L[i] for i in ((0, 1, 2, 3, 4, 5, 6, 7, 8), (0, 2, 4, 6, 8), (0, 3, 8), (0, 4, 8))[k]]
    P.part("w_mag", body(pts(q(MF) + (MR + [])[::-1][:1] + q(MR[:9] if len(MR) > 8 else MR)[::-1][1:]), -13, 13, 1.4 if k == 0 else 0))
    if k == 0: P.part("w_mag", body(pts([(221.2, 137.6), (165.8, 196.6), (167.6, 198.4), (223, 139.4)]), -13.7, 13.7, 0))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Mk 1: blue-black steel, worn on the edges, bright gas block. Mk 3: grey phosphate, more worn. Dark reddish wood."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    import woods as WD
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3 - AX, p[:, 2] * 1e3 - DZ
    mix = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / ("br_%s.glb" % VAR)))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    butt_, wood, rnd, dark = is_("wood_butt"), is_("wood_butt", "wood_grip", "wood_handle"), is_("round"), is_("inner")
    d = np.full(len(p), 1.0)
    d[~wood] = SF.edges(str(_HERE), mk(lambda q: not q.startswith("wood") and q != "inner"), p[~wood], deg=22, reach=0.0014)
    d[wood] = SF.edges(str(_HERE), mk(lambda q: q.startswith("wood")), p[wood], deg=26, reach=0.0014)
    mag = is_("mag", "w_mag")
    AO = np.where(mag, np.maximum(AO, .62), AO); AO = np.where(is_("slide"), np.maximum(AO, .5), AO); AO = np.where(rnd, np.maximum(AO, .8), AO); AO = np.where(is_("rsight", "drum"), np.maximum(AO, .5), AO)
    base = np.array((60, 61.5, 60) if M3 else (52, 54.5, 58), float)
    c = np.zeros(p.shape) + base
    for q, k in dict(upper=1.0, lid=1.04, step=1.0, rail=1.02, lower=.96, frame=1.02, bblock=.98, latch=1.08, cover=1.05, catch=1.1, gfront=.96, barrel=.86, collar=.95, harm=1.0, gas=.86, bipod=.96, leg=.95, foot=.95, fsight=.9, rsight=.9, drum=.95, cap=1.04, guard=1.0, lever=1.12).items(): c[is_(q)] = base * k
    for q, v in {"pin": (80, 80, 78), "trigger": (70, 71, 72), "handle": (68, 70, 72), "slide": (84, 85, 86), "gblock": (118, 117, 112), "mag": (62, 65, 65) if M3 else (56, 59, 62), "w_mag": (62, 65, 65) if M3 else (56, 59, 62), "bplate": (62, 62, 60) if M3 else (40, 40, 41)}.items(): c[is_(q)] = v
    if M3: c[is_("barrel") & (z > 500)] = (54, 55, 54)
    rd = is_("barrel", "gas", "leg"); d = np.where(rd & (np.abs(n[:, 2]) < .25), np.maximum(d, .0011), d)
    rubber = is_("bplate") & (not M3)
    metal = ~(wood | rnd | dark | rubber)
    eye = (is_("upper", "cap", "rsight", "drum") & (z < 30) & (n[:, 1] > .2)) | is_("drum")
    d = np.where(is_("drum") & (np.hypot(z + 7, y - 16.4) < 23.0), np.maximum(d, .0007), d)                   # the drum's rings are hardly worn
    for k, nicks, wear in ((eye, .15, .85), (metal & ~eye, .8 if M3 else .6, 1.1 if M3 else .95)):
        if k.any(): blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.15, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .54 if M3 else .42, AO)
    if rubber.any(): c[rubber] = np.array([40., 40, 41]) * ((.8 + .35 * noise(p[rubber], 90, 5)) * (.35 + .65 * AO[rubber]))[:, None] + (SF._studio_spec(n[rubber], np.full(int(rubber.sum()), .5)) * 9)[:, None]; show.tell(rubber, .05 * AO[rubber], .75)
    show.hole(c, is_("barrel") & (np.hypot(x, y) < 5.0) & (z > 600), (11, 11, 12))
    q = is_("barrel") & (z > MUZ - 58) & ((x * n[:, 0] + y * n[:, 1]) < 0) & (np.hypot(x, y) >= 5.0); c[q] = c[q] * .55; show.dull(q, .4)
    for i in range(5):
        for yy in (-21.4, -26): show.hole(c, is_("gfront") & (np.hypot(z - (437 - 6.6 * i), y - yy) < 1.7) & (np.abs(x) < WL - .4), (11, 11, 12))
    if rnd.any():
        k = rnd; b = np.where((z[k] > 122)[:, None], np.array([128.0, 96.0, 74.0]), np.array([132.0, 112.0, 70.0]))
        c[k] = b * (.8 + .3 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 58 * AO[k])[:, None]; show.brass(k, b, p, AO, noise)
    for w_, tone, grain, sc in ((butt_, (.84, .66, .56) if not M3 else (.64, .52, .46), (.016, .016, .05), 17), (is_("wood_grip"), (.78, .60, .51) if not M3 else (.60, .48, .43), (.016, .05, .016), 17), (is_("wood_handle"), (.70, .53, .46) if not M3 else (.58, .46, .41), (.016, .016, .05), 15)):
        if w_.any():
            P, Q, a, e = p[w_], n[w_], AO[w_], d[w_]
            if grain[1] == .05: P2, Q2 = P[:, [0, 2, 1]], Q[:, [0, 2, 1]]
            else: P2, Q2 = P, Q
            B = P2 + np.stack([noise(P2, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
            W_ = SF.walnut(B, Q2, a, e, noise, (0, .22, .97), (0, .10), sc, .9) * tone
            c[w_] = np.clip(WD.worn(W_, "bren3" if M3 else "bren1", "w_mag" in names, GAIN["w_mag" in names], P, Q, a, e, noise, 40, steel=p[metal][::9], hands=np.zeros(len(P)) + .25, used=.7, keep=show.kept), 0, 235); show.wood(w_, AO)
    if M3:                                                                # round trap in the butt plate
        q = np.hypot(x, y + 46); i = is_("bplate") & (n[:, 2] < -.6) & (q < 10.4); c[i] *= np.where(q[i] < 8.6, .38, np.where(q[i] < 9.6, 1.5, .55))[:, None]; show.deeper(i, .4 * (q[i] < 8.6)); show.dull(i, np.where(q[i] < 8.6, .5, 1))
    show.hole(c, dark, (12, 12, 13))

    def mark(s, U, V, ratio, where, k_=.7, col=(150, 150, 146), font=None):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            t = SF.stamp(s, U[i], V[i], ratio, font) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t); show.deeper(i, .12 * t)
    lf, rt = n[:, 0] < -.6, n[:, 0] > .6
    L = lambda z1, z0, y0, y1: ((z1 - z) / (z1 - z0), (y1 - y) / (y1 - y0), (z1 - z0) / (y1 - y0))            # left side: from z1 (front) back to z0
    R = lambda z0, z1, y0, y1: ((z - z0) / (z1 - z0), (y1 - y) / (y1 - y0), (z1 - z0) / (y1 - y0))
    mark("A.S.R.", *L(36, 8, -35, -27.6), is_("rail") & lf, .55)
    if M3: mark("D 1948".replace("1948", "1944"), *L(120, 86, 2, 11), is_("upper") & lf, .6); mark("BREN Mk3", *L(58, 18, -4, 3.6), is_("upper") & lf, .75); mark("BREN Mk3", *R(-30, 12, -2, 5), is_("upper") & rt, .6)
    else:
        mark("A7877", *[(y + 62) / 24, (217 - z) / 7.4, 24 / 7.4], is_("latch") & lf, .95, (190, 190, 185)); mark("BREN Mk I", *R(-37, 16, -4, 4), is_("upper") & rt, .7); mark("LITHGOW", *R(62, 88, 15, 20), is_("upper") & rt, .6); mark("M.A.", *R(69, 80, 9.4, 14), is_("upper") & rt, .6); mark("1943", *R(68, 81, 4, 8.8), is_("upper") & rt, .6); mark("A7877", *L(314, 292, 7, 11.5), is_("barrel") & (n[:, 0] < -.3), .6)
    return np.clip(c, 0, 255)
