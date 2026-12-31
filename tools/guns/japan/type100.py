"""type100.py : Japanese Type 100 submachine gun, the pattern of 1944, made new from photos 2026-12-28, at real size (900 mm). New to the game (item 425).
Drawn in the pixels of left.png (left side, level, .742 mm a pixel): G(X, Y). Looked at: poulin_3 / _4 (receiver from both sides, the real magazine), ima_* (muzzle, bolt, receiver end, magazine housing; its magazine is a Sterling's), julia_4 (rear sight).
The magazine's curve comes from the small picture from above left at modernfirearms.net (seen, not saved): the camera stood 50 degrees up, corrected for that its middle line is an arc of 263 mm that leaves the bore square and ends 59 degrees forward; the housing follows it.
Millimetres, x right, y up, z to the muzzle, bore at y = AX; the clips are the game's Sten's, whose gun points to -z and lies at x = -3.5 (_to_fpv). The trigger lies where the Sten's is, the sights where its aiming eye looks (level).
The bolt is drawn at the rear (it fires from the open bolt); its way is the game's 128 mm, the real slot leaves 143. Artistic licence: the peep is 6.4 mm wide instead of 2."""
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
from cast import Script, across, along, at, circ, round_poly, tube, turn_z, vertical
from outline import body, pts, soft
from solids import box, buttplate, capsule, curve, dome, oval, span, stadium, strap, track

WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.6, "fsight": 2.0, "cap": 1.7, "tube": 1.2, "sleeve": 1.1, "hous": .9, "catch": 1.0, "jacket": .8, "band": .9, "comp": .8, "barrel": .4, "guard": .6, "trigger": 1.0, "wood": .55, "bplate": .25, "nose": .7, "tang": 1.0, "plate": .9, "ring": .6,
         "mag": .7, "round": .8, "bolt": .7, "handle": 1.4, "pin": 1.0, "swivel": .4, "safety": .8, "spring": 1.0}
GAIN = (1.0, 1.1)
CREASE = {"wood": 34, "mag": 40}

K = 900 / 1213.0
XC = -.0035
H = 26.3                                                                 # line of sight above the bore
AX = 78.8 - H
ZT, XT = -103.0, 790                                                     # where the trigger lies, its column
Z = lambda X: ZT + (XT - X) * K
Y = lambda v, X=0: AX + (46 - v) * K
G = lambda q: (Z(q[0]), Y(q[1]))
O.setup(G, Z, Y)

TRAVEL = 128.0
FACE = Z(398)                                                            # breech: the bolt's nose when it is forward
HAND_Z = Z(443) - TRAVEL                                                 # cocking handle, bolt at the rear
UP = 49.0                                                                # degrees it leans to the right
RT, RS, RCAP, RJ, RB, RC1, RC2, RM = 16.0, 17.2, 18.4, 13.3, 15.2, 13.3, 11.2, 6.7      # radii: receiver, sleeve, cap, jacket, front band, its step, compensator, muzzle
WW, WR = 20.6, 15.0                                                      # half widths of the wood: receiver, wrist
MUZ = Z(9)
PIN = G((793, 101))
# magazine: an arc in the level plane, its centre at x = +14 and far ahead
RM_, XM, ZM0 = 263.0, 14.0, 165.9
MD, MH = 16.5, 10.5                                                      # half depth, half height
TH0, TH1 = math.degrees(math.asin(28 / RM_)), 59.0
arc = lambda r, a: (XM - r * math.sin(math.radians(a)), ZM0 + RM_ - r * math.cos(math.radians(a)))      # (x, z) at radius r, a degrees round
zmid = lambda x: ZM0 + RM_ - math.sqrt(RM_ ** 2 - (XM - x) ** 2)         # its middle at that x
LIP = -58.0                                                              # end of the housing


def _to_fpv(p, n):
    p, n = np.array(p, float), np.array(n, float)
    return np.c_[XC - p[:, 0], p[:, 1], -p[:, 2]], np.c_[-n[:, 0], n[:, 1], -n[:, 2]]


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (lambda p, n: (np.array(p, float), np.array(n, float)), {"w_type100": None, "mag3": ["w_mag"]})}

WOOD = [(354, 67), (400, 67), (449, 67), (454, 62.5), (460, 55), (466, 52.4), (480, 52), (600, 51.8), (720, 51.4), (840, 51), (844, 55), (849, 60.5), (857, 66.4), (870, 72.4), (888, 80), (905, 86.4), (918, 90.7), (930, 93), (942, 92.6), (955, 90), (968, 86.8), (980, 85.6), (995, 86.6), (1050, 89), (1100, 91.8), (1150, 95), (1180, 97.6), (1200, 99.6), (1207, 102.4), (1212, 108),
        (1214.5, 118), (1214.5, 160), (1212.5, 200), (1210.5, 225), (1207, 239), (1202, 246.5), (1195, 250), (1186, 248), (1150, 236), (1100, 217), (1050, 197.5), (1020, 186.8), (1000, 180), (985, 175), (970, 171.5), (950, 169.2), (932, 168.8), (922, 169.4), (917, 168), (905, 158), (890, 147.5), (870, 135.6), (855, 126.6), (840, 120), (820, 114.4), (800, 111.2), (770, 109), (740, 107.6),
        (700, 106), (600, 102.4), (500, 98.6), (400, 95), (354, 92.4)]
WX = curve([(Z(a), b) for a, b in ((1216, 19.6), (1190, 20.0), (1100, 19.2), (1000, 17.4), (950, 15.8), (915, 15.0), (885, 15.0), (866, 16.6), (850, 19.2), (838, 20.4), (780, WW), (460, WW), (354, 18.8))])
SQ = lambda z: float(np.interp(z, [Z(a) for a in (1200, 1000, 920, 880, 855, 835, 354)], [2.9, 2.6, 2.3, 2.3, 3.4, 7.0, 7.0]))       # how square: upper half
SL = lambda z: float(np.interp(z, [Z(a) for a in (1200, 1000, 920, 880, 855, 835, 354)], [2.9, 2.6, 2.3, 2.3, 2.8, 3.4, 3.4]))       # lower half
GUARD = [(742, 110.5), (747, 113), (748, 122), (748.5, 132), (752, 142.5), (761, 150.8), (773, 154), (798, 154.4), (810, 151.4), (818, 144), (822, 133), (823, 121), (826, 115.5), (834, 117.5)]
TRIG = [(785.5, 106), (797.4, 106), (797.8, 118), (797.4, 130), (795.8, 140), (793.6, 148.6), (791.8, 148.2), (792, 139), (791.2, 129), (788.8, 118)]
SEAM = lambda z: Y(139.6) + 0 * z                                         # the butt's lower board begins here
ROWS = [(-62, 165, 7), (62, 165, 7), (180, 165, 7), (0, 176.2, 6), (-122, 176.2, 6), (122, 176.2, 6)]      # the jacket's holes: degrees from the top to the right, first column, how many


def spin(e, a):
    """Something built round the bore at y = 0, turned a degrees from the top to the right, in its place."""
    return "(%s) | rot(%.3f,0,0)" % (e, a) + at(0, AX, 0)


def ring(z0, z1, r, n=36, c=.5):
    return turn_z([(z0, r - c), (z0 + c, r), (z1 - c, r), (z1, r - c)] if c else [(z0, r), (z1, r)], n, 0, AX)


def vbody(p, y0, y1, b, m=2):
    """Outline p [(x, z)] between two heights, its edges rounded with b."""
    A = [i * math.pi / 2 / m for i in range(m + 1)]
    return vertical([(y0 + b * (1 - math.cos(t)), SH.inset(p, b * (1 - math.sin(t)))) for t in A] + [(y1 - b * (1 - math.cos(t)), SH.inset(p, b * (1 - math.sin(t)))) for t in A])


def sector(r0, r1, a0, a1, n=20):
    return [arc(r0, a) for a in np.linspace(a0, a1, n)] + [arc(r1, a) for a in np.linspace(a1, a0, n)]


def skin_x(z, y):
    """Half width of the wood at that place."""
    q = oval(*span([G(u) for u in WOOD], z), WX(z), 160, SQ(z), 0, low=SL(z))
    return min(q, key=lambda v: abs(v[1] - y) + (99 if v[0] < 0 else 0))[0]


def wood(P, n=32):
    b = [G(q) for q in WOOD]
    XX = [1213.8, 1211, 1207, 1202, 1194, 1180, 1140, 1080, 1020, 1000, 985, 968, 950, 935, 924, 918, 908, 896, 884, 870, 858, 850, 845, 841, 836, 820, 770, 640, 470, 465, 460, 455, 450, 446, 400, 356, 354.2]
    s = along([(Z(X), oval(*span(b, Z(X)), WX(Z(X)) - (.8 if X in (1213.8, 354.2) else 0), n, SQ(Z(X)), 0, low=SL(Z(X)))) for X in XX])
    cuts = [ring(Z(790), Z(440), RT + .05, 40, 0), ring(Z(862), Z(774.6), RCAP + .05, 40, 0), along([(Z(488.5), track(RS + .05, AX + 30, AX - 19.05, 3.2, 7, 3)), (Z(300), track(RS + .05, AX + 30, AX - 19.05, 3.2, 7, 3))])]
    for q in (-1, 1):
        c = lambda d: capsule(Z(660) + d, Z(457) - d, Y(81), 12.2 - 2 * d, 8)
        cuts.append(across(sorted([(q * 17.8, c(2.6)), (q * 18.4, c(1.0)), (q * 21.2, c(0))], key=lambda t: t[0])))
    cuts += [across([(12, r := capsule(Z(456), Z(385), AX - 9.6, 15.6, 6)), (30, r)])]                       # room for the cases beside the port
    P.part("wood", s, *cuts)


def script():
    P = Script()
    # ---- receiver tube, sleeve with its two openings on the right, cap
    slot = lambda z0, z1, w: spin(vertical([(8, stadium(z0, z1, w, 7)), (30, stadium(z0, z1, w, 7))]), UP)
    P.part("tube", ring(Z(782), Z(486), RT, 40, .2), ring(Z(790), Z(480), 13.5, 24, 0), slot(HAND_Z - 5.6, Z(400), 4.5))
    well = across([(-40, w_ := [(zmid(-25) - 17.2, AX - 11.2), (zmid(-25) + 17.2, AX - 11.2), (zmid(-25) + 17.2, AX + 11.2), (zmid(-25) - 17.2, AX + 11.2)]), (-6, w_)])
    port = across([(4, r := capsule(Z(455), Z(386), AX - 9.6, 13.6, 7)), (40, r)])
    P.part("sleeve", along([(Z(487), track(RS - .5, AX + RS - .5, AX - 18.5, 3, 25, 4)), (Z(486.3), track(RS, AX + RS, AX - 19, 3, 25, 4)), (Z(349), track(RS, AX + RS, AX - 19, 3, 25, 4)), (Z(348.4), track(RS - .5, AX + RS - .5, AX - 18.5, 3, 25, 4))]),
           ring(Z(500), Z(396), 13.5, 36, 0), ring(Z(500), Z(484), RT + .02, 48, 0), slot(HAND_Z - 5.6, Z(470), 4.5), slot(Z(474), Z(413), 6.0), well, port)
    P.part("collar", ring(Z(348.6), Z(330), RS + .2, 40, .7), ring(Z(350), Z(329), RJ - 1, 24, 0))
    fl = lambda d: [(17.0 - d, AX + 3), (18.4 - d, AX + 6.5), (16.4 - d, AX + 12.2 - d * .4), (9.6 - d * .5, AX + 18.9 - d), (-9.6 + d * .5, AX + 18.9 - d), (-16.4 + d, AX + 12.2 - d * .4), (-18.4 + d, AX + 6.5), (-17.0 + d, AX + 3)]
    P.part("sleeve", along([(Z(350.4), fl(.5)), (Z(351), fl(0)), (Z(371), fl(0)), (Z(378), fl(1.7))]), ring(Z(400), Z(340), 14, 30, 0))              # block with flat faces, welded on
    P.part("cap", ring(Z(845.4), Z(776), RCAP, 44, .8), ring(Z(850), Z(770), 15.9, 24, 0))
    P.part("cap", turn_z([(Z(847.4), 16.0), (Z(846.6), 16.8), (Z(840), 16.8)], 36, 0, AX), turn_z([(Z(847.8), 11.2), (Z(846.4), 10.5), (Z(839), 10.5)], 28, 0, AX))
    P.part("inner", turn_z([(Z(822), 15.95), (Z(821), 15.95)], 24, 0, AX))
    # cross pin of the cap: button at the left, at the right the flat spring that holds it
    z, y = G((816.5, 45.4))
    P.part("pin", across([(-22.6, circ(z, y, 5.4, 26)), (-22.0, circ(z, y, 6.1, 26)), (-17, circ(z, y, 6.1, 26))]))
    z, y = G((819.6, 48.4))
    P.part("pin", across([(16, circ(z, y, 5.7, 26)), (22.2, circ(z, y, 5.7, 26)), (22.9, circ(z, y, 4.9, 26)), (23.2, circ(z, y, 3.0, 26))]))
    s0, s1 = y - 3.9, y + 3.9
    q = [(20.9, Z(817)), (20.9, Z(777.6)), (18.4, Z(774.4)), (18.4, Z(752)), (21.9, Z(751.2)), (21.9, Z(735.5)), (20.6, Z(735.5)), (20.6, Z(748.6)), (16.4, Z(749.6)), (15.0, Z(774)), (18.0, Z(778.6)), (18.0, Z(817))]
    P.part("spring", vertical([(s0, q), (s1, q)]))
    P.part("spring", box(Z(751), Z(734), 14.6, 20.8, s0 - .1, s1 + .1))
    # ---- magazine housing, curved as the magazine; lip round its mouth; catch behind it
    hz = lambda x, d, h, r=1.6: round_poly([(zmid(x) - d, AX - h), (zmid(x) + d, AX - h), (zmid(x) + d, AX + h), (zmid(x) - d, AX + h)], r, 2)
    xs = (-15, -26, -37, -48, LIP + .5)
    P.part("hous", across([(LIP, hz(LIP, 19.0, 13.2))] + [(x, hz(x, 19.4, 13.6)) for x in xs]), across([(x, hz(x, 17.2, 11.2, .6)) for x in (LIP - 3, *xs[::-1], -10)]))
    P.part("hous", across([(LIP - .4, hz(LIP, 20.6, 15.6, 2.4)), (LIP + .1, hz(LIP, 21.1, 16.1, 2.6)), (LIP + 3.0, hz(LIP, 21.1, 16.1, 2.6)), (LIP + 3.6, hz(LIP, 20.6, 15.6, 2.4))]), across([(LIP - 3, hz(LIP, 17.2, 11.2, .6)), (LIP + 6, hz(LIP + 4, 17.2, 11.2, .6))]))
    zr = zmid(-44) - 19
    P.part("catch", box(zr - 7.4, zr + .6, -52, -20, AX - 5.4, AX + 5.4)); P.part("catch", body(round_poly([(zr - 12.4, AX - 7.2), (zr - 5.4, AX - 7.2), (zr - 5.4, AX + 7.2), (zr - 12.4, AX + 7.2)], 1.4, 2), -47, -22, .7, 2), *[box(zr - 14, zr - 11.6, -45 + 3 * i, -43.6 + 3 * i, AX - 9, AX + 9) for i in range(5)])
    P.part("pin", across([(-54.6, circ(zr - 3.4, AX, 2.4, 14)), (-50, circ(zr - 3.4, AX, 2.6, 14))]))
    # ---- barrel, jacket with its holes, front band, compensator, muzzle
    P.part("barrel", turn_z([(FACE, 12.6), (FACE + 12, 12.6), (FACE + 14, 8.6), (Z(335), 8.6), (Z(330), 7.4), (Z(74), 7.0), (Z(72), 6.4)], 18, 0, AX), turn_z([(FACE - 1, 5.9), (FACE + 3, 4.4), (FACE + 20, 4.3)], 18, 0, AX))
    P.part("inner", turn_z([(FACE + 17, 4.6), (FACE + 18, 4.6)], 14, 0, AX))
    holes = [spin(vertical([(6, circ(0, Z(X0 + 20.55 * i), 4.9, 11)), (20, circ(0, Z(X0 + 20.55 * i), 4.9, 11))]), a) for a, X0, m in ROWS for i in range(m)]
    P.part("jacket", ring(Z(334), Z(150), RJ, 36, 0), ring(Z(340), Z(140), RJ - 1.9, 24, 0), *holes)
    P.part("band", turn_z([(Z(153.6), RB - .5), (Z(153), RB), (Z(102), RB), (Z(99), RC1 + .3), (Z(98.6), RC1), (Z(82), RC1), (Z(80.6), RC1 - .7), (Z(80), RC2)], 36, 0, AX), ring(Z(160), Z(70), RJ - 1.9, 20, 0))
    P.part("comp", ring(Z(81), Z(28.6), RC2, 32, .6), ring(Z(90), Z(33.6), RC2 - 2, 24, 0), spin(vertical([(4, stadium(Z(77), Z(37.4), 4.8, 8)), (20, stadium(Z(77), Z(37.4), 4.8, 8))]), 60), spin(vertical([(4, circ(0, Z(44.6), 4.8, 20)), (20, circ(0, Z(44.6), 4.8, 20))]), -44))
    P.part("comp", turn_z([(Z(33), RM), (MUZ - .7, RM), (MUZ, RM - .7)], 26, 0, AX), turn_z([(Z(36), 4.3), (MUZ - 1.2, 4.3), (MUZ + .1, 5.0)], 22, 0, AX))
    # bayonet bar under the band, sling eye on its right
    P.part("band", body(pts([(124, 63), (128, 68, 3), (130.6, 75, 2), (131.4, 82), (157.6, 82), (157.6, 63)], .5, 2), -6.2, 6.2, .8, 2))
    P.part("band", body(pts([(132.6, 80), (132.6, 91.6), (157.6, 91.6), (157.6, 80)], .7, 2), -7.6, 7.6, .7, 2), box(Z(170), Z(120), 5.2, 12, Y(84.6), Y(81.6)), box(Z(170), Z(120), -12, -5.2, Y(84.6), Y(81.6)))
    P.part("plate", across([(12.5, c := capsule(Z(145), Z(101.4), AX, 15.6, 9)), (16.9, c), (17.5, capsule(Z(145) + .6, Z(101.4) - .6, AX, 14.4, 9))]))
    zs = Z(122.4)
    P.part("ring", across([(16, circ(zs, AX, 4.6, 16)), (18.8, circ(zs, AX, 4.0, 16)), (20.6, circ(zs, AX, 4.6, 16)), (23, circ(zs, AX, 4.6, 16)), (24.8, circ(zs, AX, 3.2, 16)), (25.4, circ(zs, AX, 1.6, 16))]), vertical([(AX - 9, circ(21.4, zs, 1.9, 12)), (AX + 9, circ(21.4, zs, 1.9, 12))]))
    # ---- front sight: welded base, crosswise dovetail, sharp blade that rises to the rear
    P.part("fsight", body(pts([(101, 30), (102.4, 24), (104, 22.8), (126, 22.8), (128.6, 28), (129.4, 31)], .4, 2), -8.2, 8.2, 1.2, 2))
    P.part("fsight", body(pts([(102.8, 24), (103.2, 19.4), (126.8, 19.4), (127.2, 24)], .3, 1), -6.8, 6.8, .5), box(Z(120.6), Z(118.6), -9, 9, Y(20.6), Y(18)), box(Z(110.6), Z(108.6), -9, 9, Y(20.6), Y(18)))
    top = AX + H
    f = [(Z(119.6), Y(20)), (Z(119.4), top), (Z(118.4), top), (Z(111), Y(17)), (Z(110.4), Y(20))]
    P.part("fsight", across([(-.75, f), (.75, f)])); P.part("fsight", body([(Z(119.8), Y(21)), (Z(119.8), Y(18.0)), (Z(109.4), Y(18.0)), (Z(109.4), Y(21))], -3.2, 3.2, .3))
    # ---- rear sight: two strips bent back to back, riveted down; a peep, wider than life
    zl, w = Z(733.4), 6.6
    for s in (-1, 1):
        a = lambda d, v: (zl + s * d, AX + v)
        P.part("rsight", body([a(0, 14.6), a(0, 21.8), a(1.75, 21.8), a(2.0, 19.8), a(3.2, 18.3), a(5.6, 17.6), a(15.4, 17.4), a(16.0, 16.8), a(16.0, 14.4), a(5, 14.4)][::s], -w, w, .35))
        zz = zl + s * 10.6; P.part("pin", vertical([(AX + 17, circ(0, zz, 2.2, 14)), (AX + 17.9, circ(0, zz, 2.0, 14)), (AX + 18.3, circ(0, zz, 1.2, 14))]))
    up = round_poly([(-w, AX + 20.6), (w, AX + 20.6), (w, AX + 32.4), (-w, AX + 32.4)], [0, 0, 3.6, 3.6], 5)
    ui = SH.inset(up, .35)
    hole = turn_z([(zl - 2.4, 3.8), (zl - 1.3, 3.2), (zl + 1.3, 3.2), (zl + 2.4, 3.8)], 28, 0, AX + H)
    P.part("rsight", along([(zl - 1.75, ui), (zl - 1.4, up), (zl + 1.4, up), (zl + 1.75, ui)]), hole)
    # ---- wood, steel cap at its front, tang and screw behind the receiver, side plates
    wood(P)
    no = pts([(353.8, 62), (331, 62), (330.6, 78, 2), (333, 86.6, 5), (341, 91.8, 4), (353.8, 92.2)], .3, 4)
    P.part("nose", body(no, -17.4, 17.4, 3.0, 3), ring(Z(360), Z(320), RS + .25, 48, 0), box(Z(342), Z(320), -2.4, 2.4, 0, AX))
    for s in (-1, 1): dome(P, "pin", G((343, 81)), 4.2, s, 16.6, 17.9, 18)
    b = [G(q) for q in WOOD]
    t = lambda X: span(b, Z(X))[0]
    P.part("tang", along([(Z(X), [(-w_, t(X) - 5), (w_, t(X) - 5), (w_, t(X) + .1), (w_ - 1, t(X) + .7), (-w_ + 1, t(X) + .7), (-w_, t(X) + .1)]) for X, w_ in ((886, 2.4), (884.6, 5.0), (882, 7.0), (878, 8.2), (870, 8.8), (860, 9.4), (853, 10.2), (849.2, 10.6))]))
    zs = Z(874.6); P.part("pin", "(" + vertical([(-3, circ(0, 0, 4.1, 20)), (.7, circ(0, 0, 4.1, 20)), (1.0, circ(0, 0, 3.7, 20))]) + ") | cut(box(8.4,1.2,1.4) | rot(0,0,28) | move(0,0,1)) | rot(0,%.2f,0)" % -math.degrees(math.atan2(t(866) - t(883), Z(866) - Z(883))) + at(0, t(874.6) + .5, zs))
    z, y = G((811, 84.6)); w = skin_x(z, y)
    P.part("pin", across([(w - 4, circ(z, y, 9.2, 32)), (w + .15, circ(z, y, 9.2, 32)), (w + .5, circ(z, y, 8.8, 32))]), across([(w - 2, circ(z, y, 7.9, 32)), (w + 2, circ(z, y, 7.9, 32))]))
    P.part("pin", across([(w - 4, circ(z, y, 7.4, 30)), (w + .5, circ(z, y, 7.4, 30)), (w + 1.0, circ(z, y, 6.8, 30))]))
    z, y = G((810.6, 81.4)); w = skin_x(z, y)
    P.part("plate", across([(-w - .7, capsule(z - 19.9, z + 19.9, y, 17.6, 10)), (-w - .2, capsule(z - 20.4, z + 20.4, y, 18.6, 10)), (-w + 4, capsule(z - 20.4, z + 20.4, y, 18.6, 10))]))
    P.part("plate", body(round_poly([(z - 8.6, y - 10.4), (z + 8.6, y - 10.4), (z + 8.6, y + 9.8), (z - 8.6, y + 9.8)], 1, 2), -w - 2.0, -w, .4))
    P.part("plate", across([(-w - 6.0, circ(z, y, 5.2, 24)), (-w - 5.4, circ(z, y, 5.8, 24)), (-w - 1, circ(z, y, 5.8, 24))])); P.part("pin", across([(-w - 6.5, circ(z, y, 2.0, 12)), (-w - 5, circ(z, y, 2.4, 12))]))
    P.part("ring", tube([(-w - 3.2 - .8 * math.sin(a), y - 4.4 - 14.6 * math.sin(a) + (3.6 if a in (0, math.pi) else 0), z + 10.8 * math.cos(a) * (1.0 + .10 * math.sin(a))) for a in np.linspace(0, math.pi, 15)], 1.35, 8))
    for s in (-1, 1): P.part("ring", across([(-w - 4.6, circ(z + s * 10.8, y - .8, 2.3, 12)), (-w - .5, circ(z + s * 10.8, y - .8, 2.3, 12))]))
    P.part("pin", vertical([(Y(110.0), circ(0, Z(696), 3.2, 16)), (Y(108.8), circ(0, Z(696), 4.4, 16)), (Y(103), circ(0, Z(696), 4.4, 16))]))
    # ---- guard, safety in front of it, trigger
    P.part("guard", strap(O.smooth(GUARD, 2), 2.2, 6.8)); P.part("guard", body(pts([(737, 106), (737, 110, .8), (742, 111.6), (771, 112, 1), (773, 106)], .3, 2), -6.8, 6.8, .7)); P.part("guard", body(pts([(823, 112), (823, 117), (839, 122.6, 1), (842, 118)], .3, 2), -6.8, 6.8, .7))
    P.part("safety", body(pts([(744.6, 110), (744.6, 122.4), (755, 122.4), (755, 110)], .8, 2), -5.4, 5.4, .8, 2), *[box(Z(757), Z(754), -8, 8, Y(121.4 - 2.2 * i), Y(120.4 - 2.2 * i)) for i in range(4)])
    P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.4, 3.4, .9, 2))
    # ---- butt plate, swivel
    ol = O.soft(WOOD, 1.0, 1, 1)
    buttplate(P, "bplate", ol, lambda u: 19.4 * (1 - abs(2 * u - 1) ** 5) ** .5 * (.98 - .05 * max(0, u - .5)) + 3.0 * abs(2 * u - 1) ** 5, back=5.0, front=1.4)
    lo = lambda X: span(b, Z(X))[1]
    P.part("swivel", along([(Z(X), [(-w, lo(X) + 3), (w, lo(X) + 3), (w, lo(X) - 1.2), (w - .9, lo(X) - 1.9), (-w + .9, lo(X) - 1.9), (-w, lo(X) - 1.2)]) for X, w in ((1003, 3), (1005, 5.4), (1010, 6.4), (1040, 6.4), (1046, 5.4), (1048, 3))]))
    zh, yh = Z(1028), lo(1028) - 4.2; P.part("swivel", box(zh - 3, zh + 3, -3.4, 3.4, yh, yh + 5)); P.part("swivel", across([(-10.4, circ(zh, yh, 2.8, 14)), (10.4, circ(zh, yh, 2.8, 14))]))
    P.part("swivel", tube([(-9.4, yh, zh), (-9.8, yh - 4.4, zh - 12), (-8, yh - 7.4, zh - 20.4), (-4, yh - 8.4, zh - 23.4), (4, yh - 8.4, zh - 23.4), (8, yh - 7.4, zh - 20.4), (9.8, yh - 4.4, zh - 12), (9.4, yh, zh)], 1.7, 8))
    # ---- bolt with its handle, at the rear
    b1 = FACE - TRAVEL; b0 = b1 - 168
    P.part("bolt", turn_z([(b0, 12.4), (b0 + .7, 13.1), (b1 - 9.4, 13.1), (b1 - 9, 12.6), (b1 - 8.9, 11.0), (b1 - .9, 11.0), (b1, 10.2)], 26, 0, AX), box(b1 - 30, b1 + 2, -20, -4, AX - 3.4, AX + 3.4), turn_z([(b1 - 1.8, 5.4), (b1 + 1, 5.4)], 18, 0, AX), box(b1 - 34, b1 + 2, 8.6, 20, AX - 7, AX - 1))
    P.part("handle", spin(vertical([(10, circ(0, HAND_Z, 3.9, 20)), (17.6, circ(0, HAND_Z, 3.9, 20)), (18.4, circ(0, HAND_Z, 4.8, 20))]), UP))
    P.part("handle", spin(vertical([(17.9, circ(0, HAND_Z, 4.6, 26)), (20.4, circ(0, HAND_Z, 6.8, 26)), (34.8, circ(0, HAND_Z, 6.8, 26)), (36.6, circ(0, HAND_Z, 5.2, 26)), (37.2, circ(0, HAND_Z, 4.4, 26))]), UP))
    # ---- magazine with two rounds under its lips
    dg = lambda mm: math.degrees(mm / RM_)
    P.part("mag", vbody(sector(RM_ - MD, RM_ + MD, TH0, TH1, 26), AX - MH, AX + MH, 1.8, 3), vertical([(AX - 9.3, c := sector(RM_ - MD + 1.2, RM_ + MD - 1.2, TH0 + dg(1.6), TH0 + dg(22), 5)), (AX + 9.3, c)]), vertical([(AX - 5.6, c := sector(RM_ - MD - 3, RM_ + MD - 1.2, TH0 - 3, TH0 + dg(4), 4)), (AX + 5.6, c)]))
    fp = lambda d: sector(RM_ - MD - 1.3 + d, RM_ + MD + 1.3 - d, TH1 - dg(1.6 - d), TH1 + dg(1.8 - d), 3)
    P.part("mag", vbody(fp(0), AX - MH - 1.2, AX + MH + 1.2, .7, 2))
    x_, z_ = arc(RM_, TH1 + dg(1.6)); t = math.radians(TH1)
    P.part("mag", "(%s) | rot(0,0,%.3f)" % (across([(-1.3, circ(0, 0, 2.6, 16)), (-.8, circ(0, 0, 3.1, 16)), (1, circ(0, 0, 3.1, 16))]), -TH1) + at(x_, AX, z_))
    for i, yy in enumerate((AX + 3.9, AX - 4.4)):
        x_, z_ = arc(RM_, TH0 + dg(6.8 + 4.6 * i))
        P.part("round", turn_z([(z_ - 15.4, 4.6), (z_ - 15.0, 5.2), (z_ - 14.0, 5.2), (z_ - 13.8, 4.5), (z_ - 12.8, 4.5), (z_ - 12.4, 5.1), (z_ + .6, 4.9), (z_ + 3.0, 4.3), (z_ + 6.4, 4.3)], 16, x_, yy)); P.part("round", turn_z([(z_ + 6.2, 4.05), (z_ + 10.6, 3.9), (z_ + 13.6, 2.8), (z_ + 15.0, 1.3)], 16, x_, yy))
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("t100%s.glb" % ("" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- carried model, four levels

def script_world(k):
    P = Script()
    tol = (.8, 2.0, 4.5, 8.0)[k]
    Q = lambda q, t=1.0: SH.simp([G(u[:2]) for u in q], tol * t)
    b = lambda q, a, c, t=1.0: across([(a, Q(q, t)), (c, Q(q, t))])
    n = (18, 12, 8, 5)[k]
    cy = lambda X0, X1, r, m=n: turn_z([(Z(X0), r), (Z(X1), r)], m, 0, AX)
    slot = lambda z0, z1, w: spin(vertical([(6, stadium(z0, z1, w, 4)), (30, stadium(z0, z1, w, 4))]), UP)
    if k < 3:
        P.part("tube", cy(782, 486, RT), *([cy(790, 480, 13.2, 12), slot(HAND_Z - 5, Z(400), 4.5)] if k == 0 else []))
        P.part("sleeve", along([(Z(487), track(RS, AX + RS, AX - 19, 3, (11, 7, 5)[k], 2)), (Z(330), track(RS, AX + RS, AX - 19, 3, (11, 7, 5)[k], 2))]), *([cy(490, 396, 13.2, 12), slot(HAND_Z - 5, Z(413), 5.4), across([(4, r := capsule(Z(455), Z(386), AX - 9.6, 13.6, 4)), (40, r)])] if k == 0 else []))
        P.part("cap", cy(846, 776, RCAP))
        P.part("jacket", cy(332, 152, RJ, (24, 14, 8)[k]))
        P.part("band", cy(153, 100, RB)); P.part("band", cy(101, 80, RC1)); P.part("comp", cy(81, 29, RC2)); P.part("comp", cy(30, 9, RM, (12, 8, 6)[k]))
        P.part("band", b([(126, 63), (131, 75), (132, 91), (157, 91), (157, 63)], -6.6, 6.6, .5))
    else:
        P.part("tube", cy(846, 330, RS)); P.part("jacket", cy(332, 80, RJ)); P.part("comp", cy(82, 9, 9.4))
    if k == 0:
        P.part("bolt", turn_z([(FACE - TRAVEL - 160, 13), (FACE - TRAVEL, 13)], 12, 0, AX)); P.part("inner", cy(400, 396, 13.1, 12)); P.part("cap", cy(848.6, 840, 16.6, 16), turn_z([(Z(849), 10.8), (Z(844), 10.6)], 12, 0, AX))
        P.part("inner", turn_z([(MUZ - .1, 4.4), (MUZ + .15, 4.4)], 8, 0, AX))
        P.part("plate", across([(12, c := capsule(Z(145), Z(101.4), AX, 15.6, 4)), (17.4, c)])); P.part("ring", across([(16, circ(Z(122.4), AX, 4.4, 6)), (25, circ(Z(122.4), AX, 3.6, 6))]))
        z, y = G((810.6, 81.4)); w = skin_x(z, y); P.part("plate", across([(-w - .8, c := capsule(z - 20.4, z + 20.4, y, 18.6, 5)), (-w + 4, c)])); P.part("plate", across([(-w - 6, circ(z, y, 5.6, 9)), (-w, circ(z, y, 5.6, 9))])); P.part("ring", tube([(-w - 3.2, y - 14.8 * math.sin(a), z + 11 * math.cos(a)) for a in np.linspace(0, math.pi, 6)], 1.5, 3))
        z, y = G((811, 84.6)); w = skin_x(z, y); P.part("pin", across([(w - 4, circ(z, y, 8.6, 12)), (w + .8, circ(z, y, 8.6, 12))]))
        z, y = G((816.5, 45.4)); P.part("pin", across([(-22.4, circ(z, y, 6, 9)), (-17, circ(z, y, 6, 9))])); z, y = G((819.6, 48.4)); P.part("pin", across([(16, circ(z, y, 5.7, 9)), (23, circ(z, y, 5.4, 9))])); P.part("spring", box(Z(818), Z(735), 14, 20.6, y - 3.9, y + 3.9))
        P.part("swivel", b([(1003, 178), (1008, 188), (1024, 196), (1056, 210), (1058, 206), (1040, 192)], -6, 6, .5)); P.part("safety", box(Z(755), Z(744.6), -5.4, 5.4, Y(122.4), Y(108)))
    if k < 2:
        P.part("handle", spin(vertical([(10, circ(0, HAND_Z, 4, 6)), (18, circ(0, HAND_Z, 4, 6)), (20, circ(0, HAND_Z, 6.8, (12, 6)[k])), (36.6, circ(0, HAND_Z, 6.4, (12, 6)[k]))]), UP))
        P.part("sleeve", b([(350, 40), (351, 22.4), (371, 22.4), (379, 26), (379, 40)], -13, 13, .4))
    if k < 3:
        hz = lambda x, d, h: [(zmid(x) - d, AX - h), (zmid(x) + d, AX - h), (zmid(x) + d, AX + h), (zmid(x) - d, AX + h)]
        P.part("hous", across([(LIP + 3, hz(LIP + 3, 19.4, 13.6)), (-10, hz(-10, 19.4, 13.6))]), *([across([(LIP - 3, hz(LIP, 17.2, 11.2)), (-24, hz(-24, 17.2, 11.2))])] if k == 0 else []))
        P.part("hous", across([(LIP, hz(LIP, 21.1, 16.1)), (LIP + 3.2, hz(LIP, 21.1, 16.1))]), *([across([(LIP - 3, hz(LIP, 17.2, 11.2)), (LIP + 5, hz(LIP, 17.2, 11.2))])] if k == 0 else []))
        if k < 2: zr = zmid(-44) - 19; P.part("catch", box(zr - 11, zr + 1, -48, -21, AX - 6.6, AX + 6.6))
        g = np.array(SH.simp([G(u) for u in GUARD], tol * .6)); gg = np.gradient(g, axis=0); nn = np.stack([-gg[:, 1], gg[:, 0]], -1) / np.linalg.norm(gg, axis=1)[:, None] * 1.2
        P.part("guard", across([(-6.6, q := [tuple(v) for v in g + nn] + [tuple(v) for v in (g - nn)[::-1]]), (6.6, q)]))
    if k < 2: P.part("trigger", b(TRIG, -3, 3))
    XX = ((1213, 1206, 1190, 1100, 1010, 950, 918, 895, 868, 850, 838, 467, 452, 446, 355), (1210, 1185, 1000, 920, 880, 850, 836, 466, 450, 355), (1205, 1000, 919, 875, 836, 460, 450, 355), (1205, 919, 836, 355))[k]
    bw = [G(q) for q in WOOD]
    P.part("wood", along([(Z(X), oval(*span(bw, Z(X)), WX(Z(X)), (16, 11, 7, 4)[k], SQ(Z(X)), 0, low=SL(Z(X)))) for X in XX]), *([cy(790, 440, RT - .1, 14), cy(862, 774.6, RCAP - .1, 14), along([(Z(488.5), track(RS - .1, AX + 30, AX - 18.9, 3, 5, 2)), (Z(300), track(RS - .1, AX + 30, AX - 18.9, 3, 5, 2))])] if k == 0 else []))
    if k < 2: P.part("nose", b([(354, 64), (331, 64), (331, 82), (340, 91.6), (354, 92.2)], -17.2, 17.2, .6), *([cy(360, 320, RS - .1, 16)] if k == 0 else []))
    P.part("bplate", along([(Z(1221), oval(Y(112), Y(240), 17.6, (14, 9, 6, 4)[k], 3, 0)), (Z(1218), oval(Y(105), Y(247), 19.4, (14, 9, 6, 4)[k], 3, 0)), (Z(1212), oval(Y(103.4), Y(248), 19.7, (14, 9, 6, 4)[k], 3, 0))]))
    if k < 3:
        zl = Z(733.4)
        P.part("rsight", box(zl - 1.8, zl + 1.8, -6.4, 6.4, AX + 14, AX + 32.2), *([turn_z([(zl - 4, 3.2), (zl + 4, 3.2)], 9, 0, AX + H)] if k == 0 else []))
        if k < 2: P.part("rsight", b([(712, 27), (713, 22.4), (728, 20), (738, 20), (754, 22.4), (755, 27)], -6.4, 6.4, .4))
        P.part("fsight", b([(103, 32), (104.8, 19.4), (124.4, 19.4), (128, 32)], -7.4, 7.4, .3)); P.part("fsight", across([(-.9, f := [(Z(119.6), Y(21)), (Z(119.4), AX + H), (Z(118), AX + H), (Z(110), Y(21))]), (.9, f)]))
    m = (12, 7, 4, 3)[k]
    P.part("w_mag", vbody(sector(RM_ - MD, RM_ + MD, TH0, TH1 + .3, m), AX - MH, AX + MH, 1.4, 1) if k == 0 else vertical([(AX - MH, c := sector(RM_ - MD, RM_ + MD, TH0, TH1 + .3, m)), (AX + MH, c)]))
    if k < 2: P.part("w_mag", vertical([(AX - MH - 1.2, c := sector(RM_ - MD - 1.3, RM_ + MD + 1.3, TH1 - .3, TH1 + .4, 2)), (AX + MH + 1.2, c)]))
    return P.text()


# --------------------------------------------------------------------------- paint
KANJI = r"C:\Windows\Fonts\msgothic.ttc"


def paint(p, n, ids, names, AO, edge, noise):
    """Thin black-blue worn to grey on the edges, muzzle and housing rubbed; bright bolt; the stock a warm orange brown gone black round the steel, the butt's lower board lighter and of another grain."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    import woods as WD
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    px = XT - (z - ZT) / K
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / "t100.glb"))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark, carried = is_("wood"), is_("round"), is_("inner"), "w_mag" in names
    metal = ~(wood | rnd | dark)
    d = np.full(len(p), 1.0)
    d[metal] = SF.edges(str(_HERE), mk(lambda q: q not in ("wood", "inner", "round")), p[metal], deg=24, reach=0.0014)
    if wood.any(): d[wood] = SF.edges(str(_HERE), mk(lambda q: q == "wood"), p[wood], deg=30, reach=0.0014)
    k = wood & (y > Y(60)) & (z > Z(850)) & (np.abs(x) < 18.5); d[k] = np.maximum(d[k], .0006)               # no pale line along the receiver
    mag, r = is_("mag", "w_mag"), np.hypot(x, y - AX)
    AO = np.where(mag, np.maximum(AO, .62), AO)                                                     # it leaves the gun
    AO = np.where(is_("hous", "sleeve") & (x < -9) & (np.abs(y - AX) < 11.6) & (np.abs(z - (ZM0 + 4)) < 26), np.maximum(AO, .70), AO)      # its well, black in the bake
    AO = np.where(is_("bolt", "handle"), np.maximum(AO, .55), AO); AO = np.where(rnd, np.maximum(AO, .78), AO)
    base = np.array([44, 45, 48.5])
    c = np.zeros(p.shape) + base
    for q, k in dict(tube=1.0, sleeve=1.06, collar=1.0, cap=.96, hous=1.10, catch=1.18, jacket=.96, band=1.08, comp=1.04, barrel=.9, guard=1.08, rsight=.86, fsight=.92, bplate=.98, nose=1.05, tang=1.04, plate=1.12, ring=1.1, swivel=1.1, safety=1.2, spring=1.2).items():
        c[is_(q)] = base * k
    for q, v in {"pin": (72, 71, 69), "trigger": (62, 61, 60), "bolt": (120, 121, 120), "handle": (92, 90, 86), "mag": (42, 44, 48), "w_mag": (42, 44, 48)}.items(): c[is_(q)] = v
    near = is_("cap", "rsight", "tang") | (is_("tube") & (z < Z(690)) & (n[:, 1] > .2))              # close to the eye: calm
    for k, nicks, wear in ((near, .22, .75), (metal & ~near & ~mag, .75, 1.05), (mag, .6, .95)):
        if k.any(): blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.3, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .42, AO)
    # ---- blueing rubbed thin in long streaks; browned and bare round the muzzle, where housing and sleeve are gripped
    k = is_("tube", "sleeve", "collar", "jacket", "band", "comp", "hous", "guard", "nose", "mag", "w_mag") & (AO > .45)
    if k.any():
        q = np.stack([p[k, 0] * .82 + p[k, 1] * .57, p[k, 1] * .82 - p[k, 0] * .57 + p[k, 2] * .05, p[k, 2] * .28 + p[k, 0] * .11], -1)
        f = noise(q, 70, 31) * .45 + noise(q * 1.07 + .013, 150, 32) * .33 + noise(q * .93 + .031, 310, 33) * .22
        t = ss(.53, .80, f) * .24 + is_("comp", "band")[k] * (.10 + .34 * ss(.42, .75, f)) + is_("hous")[k] * ss(.45, .75, f) * .22 + (mag[k] * ss(.5, .8, f) * .10)
        c[k] = mix(c[k], np.array([112.0, 108.0, 100.0]) * (.42 + .58 * AO[k])[:, None], np.clip(t, 0, .55)); show.rubbed(k, np.clip(t, 0, .55), AO)
    k = is_("sleeve", "hous", "fsight", "band") & ((np.abs(z - Z(376)) < 7) & (y > AX + 4) | (is_("hous") & (x > -21)) | (is_("fsight") & (y < Y(23))) | (is_("band") & (y > AX + 12) & (np.abs(z - Z(115)) < 14)))      # rough welds
    if k.any():
        f = noise(p[k], 420, 41) * .6 + noise(p[k], 900, 42) * .4
        c[k] = mix(c[k], np.array([104.0, 101.0, 96.0]) * (.4 + .6 * AO[k])[:, None], ss(.50, .72, f) * .55) * (.86 + .26 * f)[:, None]; show.deeper(k, .15 * (1 - f))
    k = is_("bolt"); c[k] *= (.86 + .20 * noise(p[k] * (1, 1, .1), 900, 36))[:, None]
    k = is_("barrel") & (r < 6.2) & (z < FACE + 6); c[k] = np.minimum(c[k], 40); show.dull(k, .3)
    show.hole(c, is_("comp") & (r < 4.6) & (z > Z(30)), (15, 15, 16))
    show.hole(c, is_("fsight") & (np.abs(x) < 1.0) & (y > AX + 20.5), (15, 15, 17))                             # the post nearly black: a grey one is lost before grey walls
    k = is_("rsight") & (np.hypot(x, y - AX - H) < 3.75); c[k] = np.minimum(c[k], 34); show.dull(k, .4)
    if rnd.any():
        q = p[rnd]; far = np.hypot(x[rnd] - XM, z[rnd] - ZM0 - RM_)
        bullet = far < RM_ - 6.6
        b = np.where(bullet[:, None], np.array([162.0, 118.0, 84.0]), np.array([168.0, 134.0, 70.0]))
        c[rnd] = b * (.8 + .3 * noise(q, 130, 3))[:, None] * (.45 + .55 * AO[rnd])[:, None] + (SF._studio_spec(n[rnd], np.full(int(rnd.sum()), .3)) * 55 * AO[rnd])[:, None]
        show.brass(rnd, b, p, AO, noise)
    # ---- wood
    if wood.any():
        P, Q, a, e = p[wood], n[wood], AO[wood], d[wood]
        zz, yy = z[wood], y[wood]
        B = P + np.stack([noise(P, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        W = SF.walnut(B, Q, a, e, noise, (0, .05, 1), (.012, -.03), 23, .85)
        seam = SEAM(zz)
        low = (zz < Z(897)) & (yy < seam)                                                    # the butt's lower piece is another board
        if low.any(): W[low] = SF.walnut(B[low] + (.05, .03, .1), Q[low], a[low], e[low], noise, (0, .30, 1), (-.010, .05), 41, .8) * (1.12, 1.13, 1.05)
        W = W * (1.10, .86, .66)
        W = WD.pale_grain(W, B, noise, 71, .22)
        g = lambda X, w, s: np.exp(-((zz - Z(X)) / w) ** 2) * s
        steel = p[metal & ~mag][::7]
        W = WD.worn(W, "type100", carried, GAIN[carried], P, Q, a, e, noise, 40, steel=steel, hands=np.clip(g(885, 42, .9) + g(560, 60, .55), 0, 1), used=.9, keep=show.kept)
        soot = SF.ss(.0070, .0008, SF.close_to(P, steel, .009, .0015)) * ss(.30, .62, noise(P, 95, 77)) + ss(.62, .80, noise(B * (1, 1, .45), 34, 78)) * .55        # oil and dirt burnt in black, round the steel and in patches
        W = W * (1 - np.clip(soot, 0, 1)[:, None] * (.44, .48, .50))
        if not carried: k = (zz < Z(897)) & (np.abs(yy - seam) < .24); W[k] *= .42
        c[wood] = np.clip(W, 0, 235)
        show.wood(wood, AO); show.dull(wood, 1 - .4 * np.clip(soot, 0, 1))
        if not carried: i = wood.copy(); i[wood] = k; show.deeper(i, .25)
    show.hole(c, dark, (10, 10, 11))
    # ---- the farther levels have no holes: painted on (the nearest one has them)
    if carried:
        k = is_("jacket") & (r > 11.5); ang = np.degrees(np.arctan2(x, y - AX))
        for a_, X0, m in ROWS:
            s = np.radians((ang - a_ + 180) % 360 - 180) * RJ
            for i in range(m): show.hole(c, k & (np.hypot(s, z - Z(X0 + 20.55 * i)) < 4.8), (13, 13, 14))
        s = np.radians((ang - 60 + 180) % 360 - 180) * RC2; show.hole(c, is_("comp") & (r > 9) & (np.abs(s) < 4.6) & (z > Z(77)) & (z < Z(37.4)), (13, 13, 14))

    # ---- stamps
    def mark(s, U, V, ratio, where, k_=.7, col=(148, 147, 142), font=None):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            t = SF.stamp(s, U[i], V[i], ratio, font) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t)
            show.deeper(i, .12 * t)
    side = is_("tube") & (x < -8)
    h_ = np.degrees(np.arctan2(y - AX, -x)) * math.pi / 180 * RT                                  # height along the round side
    for i, s in enumerate("3184"): mark(s, (px - 717 - 8.4 * i) / 3.0, (5.6 - h_) / 3.4, .66, side, .85)
    q = np.hypot((px - 751) * K, h_ - 3.9); k = side & (np.abs(q - 2.6) < .22) | side & (np.abs(np.hypot((px - 751) * K, h_ - 4.6) - 1.6) < .2); c[k] = c[k] * .4 + np.array([148.0, 147.0, 142.0]) * .5; show.deeper(k, .1)
    top, w_ = is_("cap") & (y > AX + 8), np.arctan2(x, y - AX) * RCAP
    for i, s in enumerate("一〇〇式"): mark(s, (px - 790 - 9.4 * i) / 6.6, (2.6 - w_) / 5.2, 1.0, top, .8, font=KANJI)
    k = np.zeros(len(p), bool)
    for X in (784, 806, 832):                                                                     # staked rivets
        for s in (-1, 1): k |= is_("cap") & (np.abs(np.hypot((px - X) * K, np.arctan2(s * x, y - AX) * RCAP - 16.5) - 2.1) < .2)
    c[k] *= .5; show.deeper(k, .1)
    mark("184", (z - ZM0 - 52) / 15.0, (AX + 2.6 - y) / 5.2, 2.9, mag & (np.hypot(x - XM, z - ZM0 - RM_) > RM_ + MD - 1.0), .6)
    return np.clip(c, 0, 255)
