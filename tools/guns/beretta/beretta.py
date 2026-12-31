"""beretta.py : Beretta M1938A (Moschetto automatico Mod. 38A), made new from photos 2026-12-28 at real size (946 mm). New to the game (item 436).
Drawn in the pixels of vm_3.jpg (left side, level, .6135 mm a pixel): G(X, Y); the bore falls by 3 pixels in 1000 there (_b). Right side: vm_4 (M4). From above: vm_6. Muzzle and jacket: vm_5. Which hand holds what: vm_7.
Millimetres, x right, y up, z to the muzzle, bore at y = AX, in the axes of the game's PPSh, whose clips move it: the trigger lies where its is, the sights on the line its aiming eye looks along (it looks 0.4 degrees down).
Two triggers: the front one fires single shots, the rear one (part `trigger`, it moves) bursts; the finger lies on the rear one, for the game fires bursts.
The bolt rests at the rear (it fires from the open bolt). The cocking handle with its dust cover (part `handle`) stands still when the gun fires: a moving part of its own, `gunlock01`, which the game's PPSh lacks (beretta_clips.donor)."""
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
from cast import Script, across, along, at, ccw, circ, round_poly, tube, turn_x, turn_z, vertical
from outline import body, pts, soft
from solids import box, buttplate, capsule, curve, dome, oval, side, span, strap

ROOT, TAG = "w_beretta38", "b38"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.6, "fsight": 2.0, "cap": 1.7, "tube": 1.25, "jacket": .8, "comp": .8, "barrel": .4, "guard": .6, "trigger": 1.0, "trigger1": 1.0, "wood": .55, "bplate": .25, "band": .8, "ring": .6, "plate": .7, "mag": .7, "round": .8, "bolt": .8, "handle": 1.4,
         "pin": 1.0, "safety": 1.2, "spring": .5}
GAIN = (1.0, 1.6)
CREASE = {"wood": 34, "mag": 40}

K = .6135
ZT, XT = 75.0, 973                                                       # where the rear trigger lies, its column
REAR, FRONT = 29.0, 26.0                                                 # notch and post above the bore; as steep as the game's eye looks
AHEAD = 100.0                                                            # how far the gun goes forward when aimed
Z = lambda X: ZT + (XT - X) * K
ZN, ZP = Z(797), Z(108)
AX = 66.8 - .0070 * (ZN - 25.3 + AHEAD) - REAR
_b = lambda X: 71.4 + .003 * (X - 60)
Y = lambda v, X=800: AX + (_b(X) - v) * K
G = lambda q: (Z(q[0]), Y(q[1], q[0]))
X4 = lambda x: 19 + (1560 - x) * 1.0151                                   # columns of vm_4 in those of vm_3
M4 = lambda q: (Z(X4(q[0])), AX + (98.5 + .0175 * (q[0] - 540) - q[1]) * .6228)
O.setup(G, Z, Y)

TRAVEL = 87.0
FACE = Z(597)                                                            # breech: the bolt's nose when it is forward
RT, RI, RJ, RC, RB = 17.7, 15.7, 14.0, 20.7, 15.3                        # radii: receiver, inside it, jacket, cap, bolt
RAIL = 19.6                                                              # outer face of the housing for the cocking slide
MUZ = Z(25)
PIN = G((966, 166))
KNOB = (28.0, AX + 3.6, Z(691))                                           # forward
WTOP = AX - 4.0
# magazine for 40 rounds
MD, MW = 16.8, 11.0                                                      # half depth, half width
MY0, MY1 = AX - 9.0, Y(455, 615)
_m0, _m1 = (Y(158, 630), Z(630.5)), (Y(455, 615), Z(615))
MZ = lambda y: _m0[1] + (y - _m0[0]) * (_m1[1] - _m0[1]) / (_m1[0] - _m0[0])                     # its middle at that height: the lower end leans forward


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["bolt"], "gunlock01": ["handle"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (_to_fpv, {ROOT: None, "mag1": ["w_mag"]})}

WOOD = [(407, 84), (411, 79), (418, 78), (590, 79), (1016, 80), (1021, 82.5), (1026, 88), (1031, 95), (1038, 101.5), (1047, 106), (1058, 109.6), (1072, 112), (1100, 117), (1140, 124.4), (1163, 127.6), (1174, 128), (1181, 126.6), (1190, 121), (1199, 113), (1206, 107), (1213, 104.6), (1240, 104.6),
        (1300, 105.2), (1400, 107), (1500, 108.6), (1532, 110.4), (1550, 113.6), (1559, 117.6), (1562.4, 124), (1561.6, 132), (1557, 148), (1550, 170), (1543, 195), (1537, 215), (1530, 240), (1525, 262), (1522, 285), (1521, 303.6),
        (1500, 303), (1450, 290.4), (1400, 278.6), (1350, 266), (1300, 253.6), (1250, 240.4), (1220, 233), (1200, 229.6), (1185, 229), (1165, 232), (1145, 235.8), (1130, 235.4), (1118, 231.4), (1105, 222.4), (1095, 213.6), (1080, 201), (1065, 191), (1050, 184.4), (1035, 180), (1015, 177.6),
        (990, 176), (895, 169.6), (800, 165), (740, 161), (690, 153.6), (512, 141.4), (445, 138.6), (428, 134.6), (415, 127), (409, 118), (407, 108)]
WX = curve([(Z(a), b) for a, b in ((1562, 19.4), (1500, 20.0), (1350, 19.0), (1230, 17.2), (1190, 15.8), (1150, 15.0), (1110, 14.8), (1080, 16.0), (1055, 18.6), (1030, 21.4), (1000, 22.4), (900, 22.6), (590, 22.4), (445, 21.2), (407, 19.8))])
SQ = lambda z: float(np.interp(z, [Z(a) for a in (1560, 1300, 1190, 1110, 1060, 1030, 407)], [2.9, 2.6, 2.3, 2.3, 3.2, 7.0, 7.0]))       # how square: upper half
SL = lambda z: float(np.interp(z, [Z(a) for a in (1560, 1300, 1190, 1110, 1060, 1030, 407)], [2.9, 2.6, 2.3, 2.3, 2.6, 2.9, 2.9]))       # lower half
GUARD = [(885, 169.6), (893, 170.6), (896.6, 175), (893, 183), (889.4, 193), (889.2, 204), (893, 213), (901, 219.4), (914, 223.4), (938, 226.8), (960, 229.4), (975, 228), (986.6, 223), (994.6, 213), (997.6, 200), (995.4, 189), (991, 182), (990, 178.6), (995, 176.6), (1003, 177)]
TRIG1 = [(930, 166), (940, 166), (943.4, 183), (943.8, 198), (941.4, 209), (938, 214), (935.4, 213), (938, 205), (939.4, 196), (937.6, 184)]
TRIG = [(961, 170), (972.6, 170), (978, 184), (980, 198), (979, 209), (976.4, 214.4), (973.6, 212.6), (975.8, 204), (975.8, 195), (973, 184)]
ROWS = [(67, 143, 15), (-67, 143, 15), (0, 157, 14), (132, 132, 10), (-132, 132, 10)]             # the jacket's holes: degrees from the top to the right, first column, how many
PITCH = 27.75
SLOTS = [(36.4, 43), (49.8, 56.4), (63, 69.6), (76.4, 83)]
PORT = [(594, 45), (594, 60, 2), (613, 83, 3), (662, 83, 14), (683.5, 72, 12), (683.5, 45)]


def spin(e, a):
    """Something built round the bore at y = 0, turned a degrees from the top to the right, in its place."""
    return "(%s) | rot(%.3f,0,0)" % (e, a) + at(0, AX, 0)


def ring(z0, z1, r, n=36, c=.5):
    return turn_z([(z0, r - c), (z0 + c, r), (z1 - c, r), (z1, r - c)] if c else [(z0, r), (z1, r)], n, 0, AX)


B_ = [G(q) for q in WOOD]


def sec(X, n=32, k=0.0):
    z = Z(X)
    a, b = span(B_, z)
    return oval(a - k, b + k, WX(z) - k, n, SQ(z), 0, low=SL(z))


def skin_x(z, y):
    """Half width of the wood at that place."""
    return min(sec(XT + (ZT - z) / K, 160), key=lambda v: abs(v[1] - y) + (99 if v[0] < 0 else 0))[0]


def bandline(X, off, r, n=56):
    """The band: round the jacket above, round the wood below."""
    w = np.array(sec(X, 90, -off))
    c, o = np.array([0, AX - 12.0]), []
    A, B = w, np.roll(w, -1, 0)
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        u = np.array([math.cos(a), math.sin(a)])
        d, e = B - A, A - c                                              # where the ray leaves the wood ...
        k = u[0] * d[:, 1] - u[1] * d[:, 0]
        k = np.where(np.abs(k) < 1e-9, 1e-9, k)
        s, m = (e[:, 0] * d[:, 1] - e[:, 1] * d[:, 0]) / k, (e[:, 0] * u[1] - e[:, 1] * u[0]) / k
        q = [v for v, f in zip(s, m) if 0 <= f <= 1 and v > 0]
        b = u[1] * 12.0                                                  # ... and the circle round the jacket
        if r * r - 144.0 + b * b > 0:
            q.append(b + math.sqrt(r * r - 144.0 + b * b))
        o.append(tuple(c + u * max(q)))
    return o


def screw(P, z, y, r, x, s, deg):
    """Slotted head on a side face."""
    P.part("pin", across(sorted([(s * (x - 2.5), circ(z, y, r, 22)), (s * (x + .3), circ(z, y, r, 22)), (s * (x + .9), circ(z, y, r - .6, 22))])), "box(%.2f,2.0,1.0) | rot(0,%.0f,0) | move(%.3f,%.3f,%.3f)" % (3 * r, deg, z, -s * (x + 1.2), y))


def wood(P, n=30):
    XX = [407.4, 409, 412, 416, 424, 440, 520, 600, 700, 800, 900, 990, 1014, 1019, 1023, 1028, 1034, 1041, 1050, 1060, 1074, 1090, 1105, 1118, 1130, 1145, 1162, 1174, 1182, 1190, 1198, 1206, 1213, 1240, 1300, 1400, 1480, 1510, 1519.6, 1521.6, 1526, 1532, 1540, 1548, 1555, 1559.6, 1562]
    s = along([(Z(X), sec(X, n, {407.4: 1.4, 409: .5}.get(X, 0))) for X in XX])
    cuts = [ring(Z(1030), Z(556), RT + .05, 40, 0), ring(Z(1090), Z(1026), RC + .1, 40, 0), ring(Z(560), Z(390), RJ + .1, 36, 0), box(Z(990), Z(601), 12, RAIL + .15, AX - 6.4, 80),
            box(Z(560), Z(400), -RJ - .1, RJ + .1, AX, 80)]
    cuts.append(across([(-30, q := pts([(588, 60), (588, 92, 6), (598, 100.6, 9), (664, 100.6, 14), (686, 82, 5), (686, 60)], 0, 4)), (-14.5, q)]))      # room for the cases beside the port
    cuts.append(across([(-30, q := pts([(818, 60), (821, 84, 5), (834, 93.6, 9), (866, 93.6, 9), (879, 84, 5), (881, 60)], 0, 4)), (-16.0, q)]))       # and for the safety's lever
    for q in (-1, 1):
        c = lambda d: capsule(Z(581) + d, Z(448) - d, Y(104.6, 515), 17.8 - 2 * d, 9)
        w = skin_x(Z(515), Y(104.6, 515)); cuts.append(across(sorted([(q * (w - 4.0), c(4.0)), (q * (w - 3.4), c(2.2)), (q * (w - 1.8), c(.7)), (q * (w + 3), c(-.4))], key=lambda t: t[0])))
    cuts.append(across([(-30, q := pts([(1422, 188, 2), (1481, 189, 2), (1477, 234.4, 2), (1419, 233.6, 2)][::-1], 0, 2)), (-9.5, q)]))                     # opening for the sling
    P.part("wood", s, *cuts)


def magazine(P):
    a = lambda y, d=0.0, r=2.2, w=MW: (y, round_poly([(-w + d, MZ(y) - MD + d), (w - d, MZ(y) - MD + d), (w - d, MZ(y) + MD - d), (-w + d, MZ(y) + MD - d)], r, 3))
    P.part("mag", vertical([a(MY1), a(MY0 - 12), a(MY0, 1.0)]), vertical([a(MY0 - 26, 1.3), a(MY0 + 1, 1.3)]))
    P.part("mag", vertical([a(MY1 - .6, .4, 2.4, MW + 1.3), a(MY1, -1.2, 2.4, MW + .1), a(MY1 + 2.4, -1.2, 2.4, MW + .1), a(MY1 + 3.0, -.4, 2.4, MW)]))
    for s in (-1, 1): P.part("mag", across(sorted([(s * (MW - .6), q := capsule(MZ(AX - 60) - 5, MZ(AX - 60) + 5, AX - 40, 4.4, 5)), (s * (MW + .9), q)])))
    for i, (x, y) in enumerate(((2.6, MY0 - 2.6), (-3.4, MY0 - 10.4))):
        z = MZ(y) + 1.4; t = lambda q: turn_z([(z + u, r) for u, r in q], 16, x, y)
        P.part("round", t([(-15.4, 4.6), (-15.0, 4.95), (-14.0, 4.95), (-13.8, 4.3), (-12.8, 4.3), (-12.4, 4.95), (4.0, 4.8)])); P.part("round", t([(3.8, 4.5), (6.6, 4.45), (10.4, 3.4), (13.2, 1.9), (14.2, .6)]))


def script():
    P = Script()
    # ---- receiver tube with the port, the housing for the cocking slide at the right, cap
    slot = box(Z(985), Z(700), 8, 30, AX - 3.0, AX + 7.0)
    well = box(MZ(AX) - MD - .6, MZ(AX) + MD + .6, -MW - .5, MW + .5, 0, AX - 5)
    port = across([(-40, q := pts(PORT, 0, 4)), (-6.4, q)])
    P.part("tube", ring(Z(1032), Z(558), RT, 44, .3), ring(Z(1040), Z(572), RI, 24, 0), ring(Z(580), Z(550), 9, 20, 0), slot, well, port)
    P.part("tube", body(round_poly([(Z(988), AX - 6.2), (Z(603), AX - 6.2), (Z(603), AX + 10.0), (Z(988), AX + 10.0)], .8, 2), 11.5, RAIL, .5), ring(Z(1040), Z(560), RT - .4, 48, 0), box(Z(985), Z(605.6), 17.9, 30, AX - 4.6, AX + 8.4), slot)
    P.part("tube", ring(Z(567), Z(556.4), RT + .05, 48, .5), ring(Z(580), Z(540), 9, 20, 0))
    P.part("cap", turn_z([(Z(1081), 13.0), (Z(1080), 16.4), (Z(1078), 18.8), (Z(1074.5), RC - .3), (Z(1068), RC), (Z(1031), RC), (Z(1029.6), RC - .5), (Z(1026.6), RC - 1.6)], 40, 0, AX), turn_z([(Z(1027), RT - .3), (Z(1020), RT - .3)], 32, 0, AX))
    kn = lambda r, d: [(q[0], q[1]) for j in range(60) for q in [((r - (d if j % 2 else 0)) * math.cos(math.pi * j / 30), AX + (r - (d if j % 2 else 0)) * math.sin(math.pi * j / 30))]]
    P.part("cap", along([(Z(1077.4), kn(RC - .5, .3)), (Z(1076.4), kn(RC + .35, .4)), (Z(1066.4), kn(RC + .35, .4)), (Z(1065.6), kn(RC - .2, .2))]))
    P.part("cap", turn_z([(Z(1086.4), 5.0), (Z(1086), 6.6), (Z(1084), 7.8), (Z(1078), 8.4)], 30, 0, AX))
    P.part("spring", turn_z([(Z(1034), 7.4), (FACE - 170, 7.4)], 16, 0, AX))
    # ---- jacket, barrel, muzzle with four slots on top
    holes = [spin(vertical([(5, circ(0, Z(X0 + PITCH * i), 6.1, 10)), (22, circ(0, Z(X0 + PITCH * i), 6.1, 10))]), a) for a, X0, m in ROWS for i in range(m)]
    P.part("jacket", ring(Z(566), Z(120), RJ, 32, 0), ring(Z(570), Z(110), RJ - 1.8, 18, 0), *holes)
    P.part("comp", turn_z([(Z(122), RJ + .05), (Z(34), RJ + .15), (Z(28), RJ - .9), (Z(25.6), RJ - 2.8), (MUZ, RJ - 4.4)], 40, 0, AX), ring(Z(130), Z(31), RJ - 1.8, 26, 0), turn_z([(Z(36), 6.2), (MUZ + 1, 6.6)], 22, 0, AX),
           *[box(Z(b), Z(a), -30, 30, AX - 1.6, 80) for a, b in SLOTS])
    P.part("barrel", turn_z([(FACE, 14.6), (FACE + 14, 14.6), (FACE + 16, 9.4), (Z(420), 8.2), (Z(90), 7.6), (Z(88), 6.8)], 20, 0, AX), turn_z([(FACE - 1, 6.0), (FACE + 3, 4.6), (FACE + 20, 4.5)], 18, 0, AX), turn_z([(Z(104), 4.6), (Z(86), 4.6)], 14, 0, AX))
    P.part("inner", turn_z([(FACE + 17, 4.8), (FACE + 18, 4.8)], 14, 0, AX)); P.part("inner", turn_z([(Z(101), 4.7), (Z(100), 4.7)], 14, 0, AX))
    # ---- front sight: base with a broad foot, blade
    P.part("fsight", body(pts([(96, 50), (97, 42.6, 1), (118, 42.6, 1), (122, 47.6), (122, 50)], .2, 2), -5.4, 5.4, .8, 2)); top = AX + FRONT
    P.part("fsight", body([(Z(118.6), Y(44, 118)), (Z(115.6), top - 1.2), (Z(114.4), top), (Z(98), top), (Z(97.2), top - .8), (Z(97.2), Y(44, 97))], -1.4, 1.4, .3))
    # ---- rear sight: base, leaf with its slider, a blade with a notch at its rear end
    P.part("rsight", body(pts([(697.6, 46), (702, 33.4, 2), (706, 31.4, 1), (793, 38.6, 1), (793.4, 46)], .3, 2), -7.6, 7.6, .7, 2))
    P.part("rsight", body(pts([(707, 40), (712, 33, 2), (717, 28, 2), (725, 27.6, 1.4), (728, 30, 1), (728.4, 40)], .2, 2), -9.2, 9.2, .5, 2), box(Z(735), Z(716), -5.4, 5.4, Y(33.4), 90))
    P.part("pin", across([(-9.7, circ(*G((720.4, 34)), 2.0, 14)), (9.7, circ(*G((720.4, 34)), 2.0, 14))]))
    P.part("rsight", body(pts([(717, 34.6), (719, 31.4, 1), (790, 30.4), (792, 32), (792, 37), (716, 38)], .3, 2), -5.6, 5.6, .4), *[box(Z(738 + 7 * i), Z(735.4 + 7 * i), 3.6, 9, 0, 90) for i in range(5)])
    kx = [(-9.6, 1.0), (-9.1, 0), (9.1, 0), (9.6, 1.0)]; sl = pts([(771, 39.4), (771, 27.6, 1.4), (791, 27.6, 1.4), (791, 39.4)], .3, 3)
    P.part("rsight", across([(x, SH.inset(ccw(sl), d)) for x, d in kx]), *[box(Z(773.4 + 3.6 * i + 1.0), Z(773.4 + 3.6 * i), s - .8, s + .8, 0, 90) for i in range(5) for s in (-9.6, 9.6)])
    notch = along([(ZN - 6, q := [(-.7, AX + REAR - 2.7), (.7, AX + REAR - 2.7), (2.3, AX + REAR + .6), (-2.3, AX + REAR + .6)]), (ZN + 9, q)])      # the post stands in it, level with its top
    P.part("rsight", body([(Z(791), Y(37)), (Z(795), Y(36.4)), (ZN - 1.6, AX + REAR), (ZN - .3, AX + REAR + .2), (Z(791.6), Y(31))][::-1], -7.4, 7.4, .25), notch, *[body([(ZN - 5, AX + REAR - 1.0), (ZN + 6, AX + REAR - 1.0), (ZN + 6, 120), (ZN - 5, 120)], *side(s, 5.8, 14), 0) for s in (-1, 1)])
    # ---- wood, band with the sling's loop, plate round the magazine, screws, butt plate
    wood(P)
    P.part("band", along([(Z(X), bandline(X, o, RJ + p)) for X, o, p in ((441.6, .6, .9), (440.8, 1.3, 1.6), (423.2, 1.3, 1.6), (422.4, .6, .9))]), ring(Z(460), Z(400), RJ - .2, 36, 0))
    z, y = M4((1151, 138)); w = skin_x(z, y) + 1.2
    P.part("pin", across([(w - 2, circ(z, y, 5.2, 24)), (w + 2.0, circ(z, y, 5.2, 24)), (w + 2.6, circ(z, y, 4.6, 24))]), across([(w + 1.2, circ(z, y, 2.9, 18)), (w + 5, circ(z, y, 2.9, 18))]), box(z - .8, z + .8, w + 1.4, w + 5, y - 9, y + 9)); P.part("pin", across([(w - 1, circ(z, y, 2.4, 16)), (w + 1.7, circ(z, y, 2.4, 16)), (w + 2.1, circ(z, y, 1.8, 16))]))
    z, y = G((424, 103)); w = skin_x(Z(432), y) + 1.2
    P.part("ring", body(round_poly([(z - 5.4, y - 5.8), (z + 4.6, y - 5.0), (z + 4.6, y + 5.0), (z - 5.4, y + 5.8)], 1.6, 3), -w - 4.4, -w + 1.5, .8, 2))
    lo = [(412, 76), (420, 81), (424.6, 90), (425.6, 102), (424, 114), (418, 125), (412.6, 128), (407, 124), (402.6, 114), (401.8, 102), (403, 90), (406.6, 80), (412, 76)]
    q = O.smooth(lo, 2); P.part("ring", tube([(-w - 3.2, b, a) for a, b in q], 1.5, 8))
    P.part("plate", body(pts([(491, 146.6, 1), (507, 146, 2), (513.6, 140.6, 2), (683, 151, 6), (701, 158.4, 4), (731.6, 163.8, .6), (732, 160), (701, 153), (683, 146), (512, 136), (505, 140), (491, 142)], 0, 3), -12.4, 12.4, .5), well_ := vertical([(-60, c := [(-MW - .4, Z(630.5) - MD - 1.4), (MW + .4, Z(630.5) - MD - 1.4), (MW + .4, Z(630.5) + MD + .9), (-MW - .4, Z(630.5) + MD + .9)]), (AX, c)]))
    P.part("plate", body(pts([(513, 142), (513, 150, 1.4), (671, 159.6, 1.4), (671, 150)], .3, 2), -14.6, 14.6, 1.0, 2), well_)
    P.part("pin", body(pts([(586.6, 153), (587, 158.6, 1), (596, 159.6, 1), (596, 153)], .3, 2), -4.6, 4.6, .7, 2), *[box(Z(589 + 2.6 * i) - .3, Z(589 + 2.6 * i) + .3, -6, 6, 0, Y(158.4, 591)) for i in range(3)])
    z, y = G((1063, 156)); w = skin_x(z, y); screw(P, z, y, 5.4, w, -1, 45)
    z, y = M4((531, 168)); P.part("pin", across([(w - 2, circ(z, y, 5.6, 24)), (w + .3, circ(z, y, 5.6, 24)), (w + .9, circ(z, y, 5.0, 24))]), across([(w + .1, circ(z, y, 3.4, 18)), (w + 4, circ(z, y, 3.4, 18))])); P.part("pin", across([(w - 1.5, circ(z, y, 3.0, 16)), (w + .5, circ(z, y, 3.0, 16)), (w + .8, circ(z, y, 2.4, 16))]))
    ol = O.soft(WOOD, 1.0, 1, 1)
    buttplate(P, "bplate", ol, lambda u: 19.6 * (1 - abs(2 * u - 1) ** 5) ** .5 * (.98 - .05 * max(0, u - .5)) + 3.0 * abs(2 * u - 1) ** 5, back=3.4, front=1.2, over=34)
    w = skin_x(Z(1450), Y(210, 1450)); a, b = G((1453, 178)), G((1448.6, 239))
    P.part("ring", tube([(-w + 1.4, a[1] - 2, a[0]), (-w + 1.0, (a[1] + b[1]) / 2, (a[0] + b[0]) / 2), (-w + 1.4, b[1] + 2, b[0])], 2.3, 10))
    for (z, y), d in ((a, 100), (b, -40)): screw(P, z, y, 5.4, skin_x(z, y) + .1, -1, d)
    # ---- guard and the two triggers, safety lever
    P.part("guard", strap(O.smooth(GUARD, 2), 2.0, 6.6))
    P.part("trigger1", body(soft(TRIG1, .5, 2, 2), -3.3, 3.3, .8, 2)); P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.3, 3.3, .8, 2))
    z, y = G((841, 74)); P.part("safety", across([(-21.0, circ(z, y, 3.0, 20)), (-20.4, circ(z, y, 3.8, 20)), (-15, circ(z, y, 4.6, 20))]))
    P.part("safety", body(round_poly([G((835, 80)), G((835, 71)), G((846, 69.6)), G((870, 71.6)), G((874, 76)), G((862, 83)), G((848, 85))], [3, 3, 2, 2, 1.6, 3, 3], 3), -19.6, -16.6, .7, 2))
    # ---- bolt, at the rear
    b1 = FACE - TRAVEL; b0 = b1 - 168
    P.part("bolt", turn_z([(b0, RB - .8), (b0 + .7, RB), (b1 - .8, RB), (b1, RB - .8)], 34, 0, AX), box(b0 - 1, b1 + 2, -6.2, 6.2, 0, AX - 4.4), turn_z([(b1 - 1.8, 5.6), (b1 + 1, 5.6)], 18, 0, AX), "box(34.0,40.0,2.2) | rot(0,0,0) | move(%.3f,%.3f,%.3f)" % (b1 - 16, 24.0, AX + 9.4), box(b1 - 24.6, b1 - 21.4, -30, -13, AX - 4.6, AX - 1.4))
    # ---- cocking slide with its knob, forward
    P.part("handle", body(round_poly([(Z(846), AX - 4.3), (Z(607), AX - 4.3), (Z(607), AX + 8.1), (Z(846), AX + 8.1)], .5, 1), 17.95, RAIL - .1, .25), box(Z(668), Z(612), RAIL - .5, 30, AX - 2.4, AX + 6.2))
    x, y, z = KNOB; c = lambda r, n=30: circ(z, y, r, n)
    P.part("handle", across([(RAIL - .4, c(6.0)), (21.6, c(5.6)), (22.8, c(7.4)), (23.4, c(8.1))] + [(23.4 + 1.9 * i + d, c(r)) for i in range(5) for d, r in ((.35, 8.8), (1.35, 8.8), (1.7, 8.2))] + [(33.4, c(8.4)), (34.6, c(7.2)), (35.1, c(5.6))]), box(z - .7, z + .7, 34.2, 40, y - 7.4, y + 7.4))
    magazine(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("%s%s.glb" % (TAG, "" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- carried model, four levels

def script_world(k):
    P = Script()
    tol = (.8, 2.0, 4.5, 8.0)[k]; n = (18, 12, 8, 5)[k]
    Q = lambda q, t=1.0: SH.simp([G(u[:2]) for u in q], tol * t)
    b = lambda q, a, c, t=1.0: across([(a, Q(q, t)), (c, Q(q, t))])
    cy = lambda X0, X1, r, m=n: turn_z([(Z(X0), r), (Z(X1), r)], m, 0, AX)
    if k < 3:
        P.part("tube", cy(1030, 558, RT), *([cy(1040, 572, RI, 14), across([(-40, q := pts([(594, 44), (594, 60), (613, 83), (664, 83), (683, 70), (683, 44)])), (-6.4, q)])] if k == 0 else []))
        P.part("cap", turn_z([(Z(1086), 7), (Z(1080.6), 8), (Z(1080), 17), (Z(1074), RC), (Z(1029), RC)] if k == 0 else [(Z(1083), 16), (Z(1070), RC), (Z(1029), RC)], n, 0, AX))
        P.part("tube", box(Z(988), Z(603), 10, RAIL, AX - 6.2, AX + 10))
        P.part("jacket", cy(560, 120, RJ, (22, 14, 8)[k]))
        P.part("comp", turn_z([(Z(121), RJ + .1), (Z(33), RJ + .1), (MUZ, RJ - 4)], (22, 14, 8)[k], 0, AX))
        P.part("fsight", b([(96, 50), (97, 43), (118, 43), (122, 50)], -5, 5, .4)); P.part("fsight", across([(-1.2, q := [(Z(118.6), Y(46, 118)), (Z(115), AX + FRONT), (Z(97.4), AX + FRONT), (Z(97.4), Y(46, 97))]), (1.2, q)]))
        P.part("rsight", b([(698, 46), (703, 32), (717, 27.6), (727, 28), (729, 31), (771, 31), (771, 27.6), (791, 27.6), (793, 46)], -7.6, 7.6, .5)); P.part("rsight", box(ZN - 1.2, ZN + 4, -7.2, 7.2, Y(38), AX + REAR))
    else:
        P.part("tube", cy(1083, 558, RT + 1)); P.part("jacket", cy(560, 27, RJ))
    if k == 0:
        P.part("bolt", turn_z([(FACE - TRAVEL - 60, RB), (FACE - TRAVEL, RB)], 12, 0, AX)); P.part("inner", cy(597, 590, RI - .1, 12)); P.part("inner", turn_z([(MUZ - .1, 6.4), (MUZ + .15, 6.4)], 10, 0, AX))
        P.part("rsight", box(Z(791), Z(771), -9.6, 9.6, Y(38), Y(28))); P.part("handle", box(Z(846), Z(607), 17, RAIL + .5, AX - 4.3, AX + 8.1))
        z, y = G((424, 103)); w = skin_x(Z(432), y); P.part("ring", tube([(-w - 4, y_, z_) for z_, y_ in (G(q) for q in ((412, 76), (424, 88), (425, 114), (412, 128), (403, 114), (403, 88), (412, 76)))], 1.6, 5)); P.part("ring", box(z - 5, z + 5, -w - 5, -w + 2, y - 5, y + 5))
        w = skin_x(Z(1450), Y(210, 1450)); P.part("ring", tube([(-w - .4, Y(182, 1452), Z(1452)), (-w - .4, Y(236, 1449), Z(1449))], 2.2, 6))
        for q in ((1453, 178), (1448.6, 239), (1063, 156)): z, y = G(q); w = skin_x(z, y); P.part("pin", across([(-w - 1.0, circ(z, y, 5.2, 9)), (-w + 3, circ(z, y, 5.2, 9))]))
        z, y = M4((531, 168)); w = skin_x(z, y); P.part("pin", across([(w - 3, circ(z, y, 5.4, 9)), (w + 1.0, circ(z, y, 5.4, 9))])); z, y = M4((1151, 138)); w = skin_x(z, y); P.part("pin", across([(w - 2, circ(z, y, 5.0, 9)), (w + 3.4, circ(z, y, 5.0, 9))]))
        P.part("safety", b([(835, 80), (836, 70), (870, 71), (874, 76), (850, 85)], -20, -15, .4))
    if k < 2:
        x, y, z = KNOB; m = (12, 7)[k]; P.part("handle", across([(RAIL - 1, circ(z, y, 5.6, m)), (22, circ(z, y, 5.6, m)), (23.6, circ(z, y, 8.6, m)), (33.4, circ(z, y, 8.6, m)), (35, circ(z, y, 6.6, m))]))
        P.part("band", along([(Z(441), bandline(436, 1.4, RJ + 1.6, (26, 14)[k])), (Z(422.6), bandline(428, 1.4, RJ + 1.6, (26, 14)[k]))]))
        P.part("plate", b([(492, 146), (508, 146), (513, 150), (671, 159.6), (690, 157), (731, 163), (700, 150), (512, 136)], -13.6, 13.6, .6))
        P.part("trigger", b(TRIG, -3, 3)); P.part("trigger", b(TRIG1, -3, 3))
    if k < 3:
        g = np.array(SH.simp([G(u) for u in GUARD], tol * .6)); gg = np.gradient(g, axis=0); nn = np.stack([-gg[:, 1], gg[:, 0]], -1) / np.linalg.norm(gg, axis=1)[:, None] * 1.1
        P.part("guard", across([(-3.4, q := [tuple(v) for v in g + nn] + [tuple(v) for v in (g - nn)[::-1]]), (3.4, q)]))
    XX = ((407.4, 412, 424, 600, 1014, 1024, 1036, 1055, 1090, 1118, 1140, 1172, 1190, 1204, 1214, 1300, 1450, 1519.6, 1522, 1540, 1557, 1562), (408, 420, 1014, 1030, 1060, 1118, 1150, 1185, 1210, 1450, 1520, 1545, 1561), (408, 1014, 1050, 1120, 1185, 1212, 1520, 1560), (408, 1014, 1130, 1212, 1520, 1560))[k]
    P.part("wood", along([(Z(X), sec(X, (18, 12, 7, 4)[k], 1.2 if X < 409 else 0)) for X in XX]), *([cy(1030, 556, RT - .1, 14), cy(1090, 1026, RC - .1, 14), cy(560, 390, RJ - .1, 14), across([(-30, q := pts([(588, 60), (590, 96), (600, 100.6), (664, 100.6), (684, 86), (686, 60)])), (-15, q)])] if k == 0 else []))
    P.part("bplate", b([(1553, 112), (1561, 114.6), (1567, 121), (1567, 130), (1552, 172), (1534, 240), (1528, 285), (1527, 307), (1516, 306), (1530, 240), (1548, 172)], -18.4, 18.4, .8) if k < 2 else b([(1558, 112), (1567, 124), (1534, 240), (1527, 307), (1518, 306)], -17, 17, .5))
    m = lambda y, w=MW, d=MD: (y, [(-w, MZ(y) - d), (w, MZ(y) - d), (w, MZ(y) + d), (-w, MZ(y) + d)])
    P.part("w_mag", vertical([m(MY1), m(MY0)])); (P.part("w_mag", vertical([m(MY1 - .6, MW + 1.2, MD + 1.2), m(MY1 + 2.6, MW + 1.2, MD + 1.2)])) if k < 2 else None)
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Blue-black receiver and jacket worn to grey, brown on muzzle and plate; bright bolt; warm red-brown beech with short pale flecks across the grain."""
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
    P_ = SC.load(str(_HERE / "work" / (TAG + ".glb")))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark, carried = is_("wood"), is_("round"), is_("inner"), "w_mag" in names
    metal = ~(wood | rnd | dark)
    d = np.full(len(p), 1.0)
    d[metal] = SF.edges(str(_HERE), mk(lambda q: q not in ("wood", "inner", "round")), p[metal], deg=24, reach=0.0014)
    if wood.any(): d[wood] = SF.edges(str(_HERE), mk(lambda q: q == "wood"), p[wood], deg=30, reach=0.0014)
    k = wood & ((y > WTOP - 9) & (z > Z(1090)) & (np.abs(x) < 24) & (n[:, 1] > -.2) | (np.abs(y - Y(104.6, 515)) < 11) & (z > Z(590)) & (z < Z(440))); d[k] = np.maximum(d[k], .00075)      # no pale line along receiver and grooves
    mag, r = is_("mag", "w_mag"), np.hypot(x, y - AX)
    AO = np.where(mag, np.maximum(AO, .62), AO)                                                     # it leaves the gun
    AO = np.where(is_("bolt", "handle"), np.maximum(AO, .55), AO); AO = np.where(rnd, np.maximum(AO, .78), AO)
    base = np.array([43, 45, 50.0])
    c = np.zeros(p.shape) + base
    for q, k in dict(tube=1.0, cap=.94, jacket=.98, comp=1.06, barrel=.9, guard=1.2, rsight=.90, fsight=1.15, bplate=1.05, band=1.18, ring=1.25, plate=1.25, safety=1.2).items(): c[is_(q)] = base * k
    for q, v in {"pin": (74, 73, 71), "trigger": (92, 92, 92), "trigger1": (66, 66, 68), "bolt": (124, 125, 124), "handle": (50, 52, 56), "mag": (43, 42, 46), "w_mag": (43, 42, 46), "spring": (112, 112, 108)}.items(): c[is_(q)] = v
    near = is_("cap", "rsight") | (is_("tube") & (z < Z(800)) & (n[:, 1] > .2))                     # close to the eye: calm
    for k, nicks, wear in ((near, .15, .38), (is_("guard", "ring", "pin", "trigger", "trigger1"), .3, .4), (metal & ~near & ~mag & ~is_("guard", "ring", "pin", "trigger", "trigger1"), .6, .75), (mag, .5, .75)):
        if k.any(): blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.3, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .40, AO)
    k = is_("tube", "jacket", "comp", "band", "guard", "plate", "mag", "w_mag", "fsight", "ring") & ~near & (AO > .45)      # blueing rubbed thin in long streaks
    if k.any():
        q = np.stack([p[k, 0] * .82 + p[k, 1] * .57, p[k, 1] * .82 - p[k, 0] * .57 + p[k, 2] * .05, p[k, 2] * .28 + p[k, 0] * .11], -1)
        f = noise(q, 70, 31) * .45 + noise(q * 1.07 + .013, 150, 32) * .33 + noise(q * .93 + .031, 310, 33) * .22
        t = ss(.53, .80, f) * .22 + is_("comp", "band", "plate", "fsight")[k] * (.08 + .30 * ss(.42, .75, f)) + mag[k] * ss(.5, .8, f) * .12
        c[k] = mix(c[k], np.array([110.0, 105.0, 98.0]) * (.42 + .58 * AO[k])[:, None], np.clip(t, 0, .5)); show.rubbed(k, np.clip(t, 0, .5), AO)
    k = is_("bolt"); c[k] *= (.86 + .20 * noise(p[k] * (1, 1, .1), 900, 36))[:, None]
    show.hole(c, is_("barrel") & (r < 6.2) & (z < FACE + 6), (22, 22, 23)); show.hole(c, is_("comp") & (r < 6.7) & (z > Z(40)), (14, 14, 15))
    show.hole(c, is_("fsight") & (np.abs(x) < 1.3) & (y > AX + 20), (15, 15, 17))                            # the blade nearly black
    k = is_("rsight") & (z < ZN + 2.5) & (n[:, 2] < -.2); c[k] = np.minimum(c[k], 30); show.dull(k, .4)               # and the notch's face
    k = is_("handle") & (np.abs(x - RAIL + .5) < .25) & (z > Z(668)) & (z < Z(612)) & (np.abs(y - AX - 1.9) < 4.2); c[k] = c[k] * .35 + np.array([92.0, 82, 74]) * .65 * (.8 + .4 * noise(p[k], 260, 37))[:, None]; show.dull(k, .5)      # the little plate on the slide, browned
    if rnd.any():
        zc = np.array([MZ(v) for v in y[rnd]]); bullet = z[rnd] > zc + 5.3
        b = np.where(bullet[:, None], np.array([160.0, 116.0, 82.0]), np.array([168.0, 134.0, 70.0]))
        c[rnd] = b * (.8 + .3 * noise(p[rnd], 130, 3))[:, None] * (.45 + .55 * AO[rnd])[:, None] + (SF._studio_spec(n[rnd], np.full(int(rnd.sum()), .3)) * 55 * AO[rnd])[:, None]
        show.brass(rnd, b, p, AO, noise)
    if wood.any():
        P, Q, a, e = p[wood], n[wood], AO[wood], d[wood]
        zz, yy, xx = z[wood], y[wood], x[wood]
        W = SF.walnut(P, Q, a, e, noise, (0, .04, 1), (.02, -.05), 53, .55)
        side_ = np.clip(np.abs(Q[:, 0]) * 1.5 - .35, 0, 1)
        f1 = noise(P * (.4, .17, 1.0), 760, 81); f2 = noise(P * (.5, .3, 1.0), 1250, 82); area = ss(.40, .62, noise(P * (1, 1, .5), 42, 83))
        fl = (ss(.66, .76, f1) * .75 + ss(.68, .78, f2) * .45) * (.35 + .65 * area) * (.35 + .65 * side_)      # beech: pale flecks, across the grain on the sides
        W = W * (1 + fl[:, None] * np.array([.62, .58, .42]))
        W *= (1 - .16 * ss(.58, .74, noise(P * (1, 1, .14), 900, 84)))[:, None]
        g = lambda X, w, s: np.exp(-((zz - Z(X)) / w) ** 2) * s
        steel = p[metal & ~mag][::7]
        W = WD.worn(W, "beretta", carried, GAIN[carried], P, Q, a, e, noise, 40, steel=steel, hands=np.clip(g(1110, 42, .9) + g(515, 50, .7), 0, 1), used=.9, keep=show.kept)
        soot = SF.ss(.0060, .0008, SF.close_to(P, steel, .008, .0015)) * ss(.36, .66, noise(P, 95, 77)) * .8
        W = W * (1 - np.clip(soot, 0, 1)[:, None] * (.44, .48, .50))
        if carried:                                                                              # grooves and sling opening, only painted there
            X_ = XT + (ZT - zz) / K; Y_ = _b(X_) + (AX - yy) / K
            W[(X_ > 1421) & (X_ < 1480) & (Y_ > 189) & (Y_ < 234) & (Q[:, 0] < -.5)] *= .30
            W[(X_ > 448) & (X_ < 581) & (np.abs(Y_ - 104.6) < 14.5) & (np.abs(Q[:, 0]) > .5)] *= .74
        c[wood] = np.clip(W, 0, 235)
        c[wood] = WD.settle(c[wood], "beretta", carried, GAIN[carried]).clip(0, 235)
        show.wood(wood, AO); show.dull(wood, 1 - .4 * np.clip(soot, 0, 1))
    show.hole(c, dark, (10, 10, 11))
    if carried:                                                                                  # the holes and slots are only painted on
        k = is_("jacket") & (r > 12); ang = np.degrees(np.arctan2(x, y - AX))
        for a_, X0, m in ROWS:
            s = np.radians((ang - a_ + 180) % 360 - 180) * RJ
            for i in range(m): show.hole(c, k & (np.hypot(s, z - Z(X0 + PITCH * i)) < 6.0), (13, 13, 14))
        for a_, b_ in SLOTS: show.hole(c, is_("comp") & (r > 11) & (z < Z(a_)) & (z > Z(b_)) & (y > AX - 1.6), (13, 13, 14))

    def mark(s, U, V, ratio, where, k_=.7, col=(148, 147, 142)):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            t = SF.stamp(s, U[i], V[i], ratio) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t)
            show.deeper(i, .12 * t)
    top, w_ = is_("tube") & (r > RT - .6) & (y > AX + 4), np.arctan2(x, y - AX) * RT                 # on top, read from the left with the muzzle at the left
    mark("MOSCHETTO AUT-MOD. 38A-CAL. 9-BREVET. N 828-428", (px - 806) / 158.0, (-6.6 - w_) / 3.0, 32.0, top, .8)
    mark("P. BERETTA-GARDONE V.T.-ITALIA-1942-XX", (px - 818) / 128.0, (-10.8 - w_) / 3.0, 26.0, top, .8)
    mark("R 4417", (px - 994) / 20.0, (-4.6 - w_) / 3.4, 3.6, top, .8)
    if not carried and wood.any():
        k = np.zeros(len(p), bool); k[wood] = n[wood][:, 0] < -.5
        for i, s in enumerate("4417"):
            i_ = k & (np.abs(px - 1503) < 9) & (np.abs(y - Y(252 - 25 * i, 1503)) < 5)
            if i_.any():
                t = SF.stamp(s, np.clip((Y(252 - 25 * i, 1503) + 4 - y[i_]) / 8.0, 0, 1) if False else np.clip((y[i_] - Y(252 - 25 * i, 1503) + 4) / 8.0, 0, 1), np.clip((px[i_] - 1494) / 18.0, 0, 1), .72)
                c[i_] *= (1 - .5 * t)[:, None]; show.deeper(i_, .2 * t)
    return np.clip(c, 0, 255)
