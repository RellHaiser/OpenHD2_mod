"""thompson.py : Thompson M1A1 and M1928A1, made new from a photos 2026-12-27, at real size (M1A1 811 mm). TH_VARIANT = m1a1 | m1928.
Drawn in the pixels of m1a1_c_right_action.png (right side, muzzle to the right, 0.374 mm a pixel, level): G(X, Y). Other photos turned into them: W() = m1a1_b_right.png (whole gun), L() = m1a1_c_left_action.png,
S() = the M1928A1 at ima-usa.com, ONAC23109 (looked at). Widths: from the views from above and below: frame 32 mm, receiver 30, rails 36, magazine 22, fore-end 33, butt 40.
Narrower than life for the game's hand: grip 24 mm, frame 28. Millimetres, x right, y up, z to the muzzle, bore at y = 91; the game's gun lies at x = -6.2. The bolt is drawn at the rear (it fires from the open bolt: so it lies in the game's resting pose, 89 mm behind).
Sight line at y = 116.1, where the aiming clip has the eye; the eye itself is 22 mm behind the peep of a gun of real size: thompson_clips.py moves the gun forward when aiming."""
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
from cast import Script, across, along, circ, tube, turn_z, vertical
from outline import body, disc, joined, pts, soft

VAR = os.environ.get("TH_VARIANT", "m1a1")
assert VAR in ("m1a1", "m1928")
M1 = VAR == "m1a1"
ROOTS = {"m1a1": "w_thom", "m1928": "w_thom28"}
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.6, "fsight": 1.7, "comp": .8, "upper": 1.2, "frame": .9, "plate": 1.0, "wood_butt": .4, "bplate": .25, "wood_fore": .75, "wood_grip": .8, "barrel": .65, "mag": .6, "round": .8, "bolt": .7, "handle": 1.2, "lever": 1.1, "pin": 1.0, "swivel": .3, "screw": .7, "block": .9}
GAIN = (1.0, 1.0)
CREASE = {"wood_fore": 28, "comp": 40}

K = .374
AX, SIGHT, XC = 91.0, 116.1, -.0062
top = lambda X: 162 + (X - 940) * .0075                                # upper edge of the receiver in the photo
Z = lambda X: 4 + (X - 632) * K
G = lambda q: (Z(q[0]), AX + 12.6 + (top(q[0]) - q[1]) * K)
Y = lambda Yy, X=620: G((X, Yy))[1]
O.setup(G, Z, Y)


def W(X, Yy):
    """m1a1_b_right.png -> the drawing's pixels."""
    a = 92 + (X - 475) * 1.436
    return a, top(a) + (Yy - (115.5 - .010 * (X - 475))) * 1.436


def L(X, Yy):
    """m1a1_c_left_action.png (muzzle to the left)."""
    a = 982 - (X - 126) * .882
    return a, top(a) + (Yy - (132 + (X - 130) * .0133)) * .882


def S(X, Yy):
    """The M1928A1 from the right (1,275 pixels wide on screen)."""
    a = 982 - (807 - X) * 1.866
    return a, top(a) + (Yy - (71 - (X - 330) * .0231)) * 1.866


TRAVEL = 89.0                                                           # the bolt's way in the game's clips
HAND_Z = Z(693) - TRAVEL if M1 else Z(717) - TRAVEL                      # cocking handle at rest (at the rear)
BOLT = (Z(905) - TRAVEL - 126, Z(905) - TRAVEL)


def _to_fpv(p, n):
    p = np.array(p, float)
    p[:, 0] += XC
    return p, np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["bolt", "handle"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (lambda p, n: (np.array(p, float), np.array(n, float)), {ROOTS[VAR]: None, "mag1": ["w_mag"]})}

WU, WR, WFR, WBL, WM, GW, WFO = 15.0, 17.6 if M1 else 15.7, 14.0, 13.4, 11.0, 12.0, 16.4      # half widths: receiver, its rails, trigger frame, front block, magazine, grip, fore-end
PIN = (3.2, 52.3)
FRAME = [(745, 250), (745, 400), (588, 400), (588, 352), (584, 334), (574, 322), (560, 316), (487, 314), (487, 325), (452, 325), (440, 316), (420, 299), (398, 283), (372, 271), (343, 263), (330, 262), (330, 250)]
GUARD_I = [(657, 315.5), (682, 317), (703, 325), (717, 340), (722, 357), (719, 375), (708, 389), (690, 396), (657, 397), (626, 396), (607, 389), (596, 375), (592, 357), (596, 340), (608, 325), (630, 317)]
GRIP = [(487, 316), (556, 316), (572, 323), (582, 336), (586, 352), (586, 398), (578, 408), (562, 423), (541, 443), (524, 463), (512, 482), (508, 500), (502, 514), (490, 524), (482, 536), (474, 560), (466, 584), (458, 595), (446, 595), (425, 589), (400, 577), (378, 562), (358, 541), (347, 515), (344, 492), (347, 468),
        (357, 448), (376, 427), (400, 402), (422, 376), (437, 352), (446, 332), (452, 327), (487, 327)]
TRIG = [(608, 312), (672, 312), (664, 322), (652, 331), (645, 346), (641, 362), (642, 377), (650, 392), (644, 392), (633, 383), (626, 369), (624, 352), (624, 337), (616, 331), (606, 326)]
PLATE = [(511, 270), (517, 265), (531, 264), (541, 268), (560, 264), (660, 263), (674, 266), (683, 277), (684, 292), (677, 305), (662, 312), (560, 312), (520, 310), (498, 304), (482, 294), (470, 284), (464, 288), (455, 287), (449, 280), (450, 271), (457, 265), (466, 267), (476, 277), (490, 288), (507, 295), (516, 290), (510, 282)]
if M1:
    BUTT = [(343, 262), (347, 278), (347, 300), (339, 322), (318, 344), (284, 364)] + [W(*q) for q in ((560, 271), (510, 293), (450, 322), (380, 362), (300, 410), (220, 455), (160, 480), (120, 491), (85, 494), (70, 489), (60, 470), (53, 420), (51, 340), (53, 285), (60, 268), (100, 257), (200, 235), (300, 213), (380, 199), (405, 195), (420, 197), (436, 206), (452, 216), (468, 219), (480, 215), (490, 206), (499, 194), (506, 189))]
    BUTT_STEP = 0
else:
    BUTT = [S(*q) for q in ((446, 126), (440, 150), (433, 168), (418, 178), (380, 186), (330, 200), (290, 215), (260, 230), (200, 264), (150, 294), (110, 314), (70, 332), (40, 345), (22, 349), (16, 335), (12, 290), (10, 240), (9, 200), (12, 187), (60, 174), (120, 159), (190, 142), (236, 130), (246, 130), (254, 136), (262, 140), (274, 137), (290, 130), (325, 126))]
BW_ = [(55, 20.2), (200, 19.2), (400, 16.0), (470, 14.6), (560, 15.2), (640, 14.6), (655, 12.6)]                       # half width of the butt along the whole gun's photo


def ring(half_w, y0, y1, c=1.2, e=0.):
    """Rectangular section with broken corners; e: narrower all round."""
    w, a, b = half_w - e, y0 + e, y1 - e
    return [(w, a + c), (w, b - c), (w - c, b), (-w + c, b), (-w, b - c), (-w, a + c), (-w + c, a), (w - c, a)]


def oval(yt, yb, w, n=30, e=2.4, narrow=0.):
    """Closed section between two heights, half width w, squarish round (e); its upper part narrower."""
    c, h, o = (yt + yb) / 2, (yt - yb) / 2, []
    for j in range(n):
        a = (j + .5) * 2 * math.pi / n
        C_, S_ = math.cos(a), math.sin(a)
        s = math.copysign(abs(S_) ** (2 / e), S_)
        o.append((w * (1 - narrow * max(s, -.3)) * math.copysign(abs(C_) ** (2 / e), C_), c + h * s))
    return o


def span(P, z):
    """Upper and lower height of an outline [(z, y)] at z."""
    y = []
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        if (a - z) * (c - z) <= 0 and a != c:
            y.append(b + (d - b) * (z - a) / (c - a))
    return max(y), min(y)


def box(z0, z1, x0, x1, y0, y1):
    q = [(z0, y0), (z1, y0), (z1, y1), (z0, y1)]
    return across([(x0, q), (x1, q)])


def side(s, a, b):
    return tuple(sorted((s * a, s * b)))


def both(q, x0, x1, s):
    """Cutter or plate with one outline between |x| = x0 and x1 on side s."""
    return across([(v, q) for v in side(s, x0, x1)])


def capsule(z0, z1, y, h, n=7):
    r = h / 2
    return [(z1 - r + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, n)] + [(z0 + r - r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(math.pi / 2, -math.pi / 2, n)]


def dome(P, name, q, r, s, x0, x1, n=16):
    """Round pin head."""
    z, y = q
    P.part(name, across(sorted([(s * x0, circ(z, y, r, n)), (s * (x1 - r * .28), circ(z, y, r, n)), (s * (x1 - r * .1), circ(z, y, r * .78, n)), (s * x1, circ(z, y, r * .4, n))], key=lambda t: t[0])))


BW = lambda z: float(np.interp(z, [Z(W(a, 0)[0]) for a, _ in BW_], [b for _, b in BW_]))


def plate(n=15, m=6):
    """Steel butt plate: a sheet along the butt's rear edge, its top and bottom rounded."""
    b = O.soft(BUTT, 1.0, 1, 1)
    zr = min(q[0] for q in b)
    back = [q for q in b if q[0] < zr + 16]
    y0, y1 = min(q[1] for q in back) + 1.0, max(q[1] for q in back) - .6
    f = [(q[1], q[0]) for q in b]
    R = []
    for t in [0, .015, .05, .11] + list(np.linspace(.2, .8, n - 8)) + [.89, .95, .985, 1.0]:
        y = y0 + (y1 - y0) * t
        z = span(f, y)[1]
        w = 20.7 * (1 - abs(2 * t - 1) ** 5) ** .5 * (.97 - .10 * max(0, t - .5)) + 3.0 * abs(2 * t - 1) ** 5
        R.append((y, [(-w, z + 1.2), (-w, z - 1.0), (-w + 1.0, z - 2.0), (w - 1.0, z - 2.0), (w, z - 1.0), (w, z + 1.2)]))
    return vertical(R)


def swivel(P, z, y, back):
    P.part("swivel", vertical([(y - 3.4, circ(0, z, 3.0, 10)), (y + 2, circ(0, z, 3.4, 10))]))
    P.part("swivel", tube([(8.4 * math.sin(a), y - 9.5 + 8.6 * math.cos(a) * (1 if math.cos(a) > 0 else .8), z + back * (1 - math.cos(a))) for a in np.linspace(0, 2 * math.pi, 17)], 1.5, 6))


def butt(P, n=38, cuts=True):
    b = [G(q) for q in BUTT]
    zz = [q[0] for q in b]
    z0, z1 = min(zz), max(zz)
    s = [z0 + .4, z0 + 2.5] + [z0 + (z1 - z0) * t for t in (.03, .08, .16, .26, .36, .45, .52, .57, .61, .64, .67, .70, .73, .76, .79, .83, .88, .93, .965, .985)] + [z1 - .8]
    R = []
    for z in s:
        a, c = span(b, z)
        R.append((z, oval(a, c, BW(z) * (.96 if z > z1 - 2 else 1), n, 2.7 if z < z0 + 120 else 2.4, .12 if z < z0 + 160 else .02)))
    return along(R)


def grip(n=34, m=36):
    """Round slices along the height; the half width swells towards the palm."""
    g = O.soft(GRIP, 1.4, 2, 2)
    f = [(b, a) for a, b in g]
    y0, y1 = min(q[1] for q in g), max(q[1] for q in g)
    R = []
    for t in [.002, .008, .02, .04, .07] + list(np.linspace(.11, .97, m - 7)) + [.99, .998]:
        y = y0 + (y1 - y0) * t
        hi, lo = span(f, y)
        w = GW * float(np.interp(t, [0, .008, .03, .08, .18, .35, .55, .72, .85, 1], [.34, .52, .72, .86, .97, 1.0, .95, .88, .87, .88]))
        w = min(w, (hi - lo) * .62)
        R.append((y, [(x, z) for x, z in oval(hi, lo, w, n, 2.25)]))
    return vertical(R)


def script():
    P = Script()
    yt, yb, yr, yf = Y(158), Y(219), Y(232), Y(259.5)                                             # receiver: top, its sides end, line between receiver and frame, rails' lower edge
    # ---- receiver
    z0, z1, zb, zm0, zm1 = Z(92), Z(889), Z(891), Z(746.5), Z(840)
    cut = [box(Z(112), Z(906), -10.2, 10.2, Y(222), Y(166)), box(zm0, zm1, -30, 30, 20, Y(218)), box(zm0, zm1, -11.3, 11.3, 20, Y(200))]
    front = across([(-30, [G(q) for q in ((746.5, 300), (746.5, 218), (838, 218), (847, 222), (854, 230), (858, 251), (858, 300))]), (30, [G(q) for q in ((746.5, 300), (746.5, 218), (838, 218), (847, 222), (854, 230), (858, 251), (858, 300))])])
    port = [G(q) for q in ((748, 140), (752, 163), (761, 173), (773, 181), (788, 187), (887, 187), (897, 184), (904, 175), (907, 164), (908, 140))]
    up = lambda e, zz: (zz, ring(WU, Y(262) if zz > zm0 else yb - 1, yt, 1.0, e))
    P.part("upper", along([(z0, ring(9.5, yf + 1, yt, 1.0, .3)), (z0 + 5.4, ring(WU, yf + 1, yt, 1.0)), (z1 - .6, ring(WU, yf + 1, yt, 1.0)), (z1, ring(WU, yf + 1, yt, 1.0, .5))]), *cut, front, across([(-3.6, port), (34, port)]),
           *[both([(z0 - 5, yb), (zm0, yb), (zm0, 0), (z0 - 5, 0)], WR - 3.4, 40, s) for s in ((-1, 1) if not M1 else ())],
           *([across([(6, capsule(Z(417), Z(704), Y(192), 9.2)), (40, capsule(Z(417), Z(704), Y(192), 9.2))]), across([(6, pts([(518, 200), (568, 200), (558, 216), (550, 219), (536, 219), (528, 216)], .8, 2)), (40, pts([(518, 200), (568, 200), (558, 216), (550, 219), (536, 219), (528, 216)], .8, 2))])] if M1 else
             [vertical([(Y(170), [(-3.3, Z(462)), (3.3, Z(462)), (3.3, Z(738)), (-3.3, Z(738))]), (140, [(-3.3, Z(462)), (3.3, Z(462)), (3.3, Z(738)), (-3.3, Z(738))])]), vertical([(Y(170), circ(0, Z(470), 7.2, 20)), (140, circ(0, Z(470), 7.2, 20))])]), box(z0 - 5, zm0, -11, 11, 0, Y(232)))
    # rails: the receiver's narrow one, below it the frame's; at the front the receiver reaches down
    P.part("upper", body(pts([(118, 219.5), (741, 222), (741, 249), (641, 249), (641, 232), (118, 232)], .5, 2), -WR, WR, .8, 2), box(z0, Z(906), -10.6, 10.6, 0, 140))
    P.part("frame", body(pts([(116, 232.6), (640.4, 232.6), (640.4, 249.6), (745, 249.6), (745, 260), (116, 257)], .6, 2), -WR, WR, .9, 2), box(z0, Z(906), -10.6, 10.6, Y(249), 140))
    if M1:
        P.part("block", along([(zb - 2, ring(WU - .7, Y(250), yt, 1.0, .6)), (zb + 1.5, ring(WBL, Y(252), yt, 1.0)), (Z(981), ring(WBL, Y(252), yt, 1.0)), (Z(982.6), ring(WBL, Y(252), yt, 1.0, .5))]), turn_z([(zb - 5, 10.4), (Z(912), 10.4)], 24, 0.0, AX), turn_z([(Z(900), 6.2), (Z(990), 6.2)], 16, 0.0, AX), across([(-3.6, port), (34, port)]))
    else:
        P.part("block", along([(zb - 3, ring(WU - .7, Y(250), yt, 1.0, .6)), (zb + 7, ring(WBL - .6, Y(250), yt, 1.8)), (Z(981), ring(WBL - .6, Y(246), yt, 2.4)), (Z(982.6), ring(WBL - .6, Y(246), yt, 2.4, .5))]), turn_z([(zb - 5, 10.4), (Z(912), 10.4)], 24, 0.0, AX), turn_z([(Z(900), 6.2), (Z(990), 6.2)], 16, 0.0, AX), across([(-3.6, port), (34, port)]))
    P.part("inner", turn_z([(Z(913), 9.8), (Z(918), 9.8)], 20, 0.0, AX), turn_z([(Z(905), 6.0), (Z(930), 6.0)], 14, 0.0, AX))
    P.part("pin", turn_z([(z0 - 4.6, 3.4), (z0 - 4.0, 4.4), (z0 + 1, 4.4)], 16, 0.0, Y(192)))
    # ---- trigger frame, tang, mechanism's plate and pins at the right, levers and magazine catch at the left
    P.part("frame", body(soft(FRAME, .6, 2, 1), -WFR, WFR, .8), across([(-30, soft(GUARD_I, .5, 2, 2)), (30, soft(GUARD_I, .5, 2, 2))]), across([(-4.2, pts([(600, 300), (700, 300), (690, 330), (606, 330)], 0)), (4.2, pts([(600, 300), (700, 300), (690, 330), (606, 330)], 0))]))
    P.part("frame", body(pts([(112, 252), (430, 252), (412, 294), (400, 303), (330, 303), (160, 303), (126, 282)], .5, 2), -8.6, 8.6, .5))
    P.part("plate", body(soft(PLATE, .4, 2, 1), WFR - .6, WFR + 1.5, .4), across([(WFR + .4, capsule(Z(562), Z(636), Y(288.5), 3.8, 4)), (30, capsule(Z(562), Z(636), Y(288.5), 3.8, 4))]))
    for q, r in (((458, 276), 4.4), ((524, 277), 3.8), ((660, 277), 3.6), ((571, 290), 1.9), ((708, 303), 3.2)):
        dome(P, "pin", G(q), r, 1, WFR - 1, WFR + (3.4 if q[0] < 600 else 2.6))
    LP = lambda a, b: G(L(a, b))
    for q, r in (((480, 268), 3.8), ((631, 271), 4.4), ((422, 295), 4.2)):
        dome(P, "pin", LP(*q), r, -1, WFR - 1, WFR + 2.8)
    for (kx, ky), (ax, ay) in (((578, 284), (523, 283)), ((709, 270), (652, 271))):                      # selector and safety
        kz, y_ = LP(kx, ky); az, ay_ = LP(ax, ay)
        if M1:
            P.part("lever", across([(-WFR - 9.6, circ(kz, y_, 4.9, 20)), (-WFR - 9.0, circ(kz, y_, 5.4, 20)), (-WFR - 6.6, circ(kz, y_, 5.4, 20)), (-WFR - 6.2, circ(kz, y_, 3.6, 20)), (-WFR + 1, circ(kz, y_, 3.6, 20))])); P.part("lever", tube([(-WFR - 2.2, y_, kz), (-WFR - 2.2, ay_, az)], 1.8, 8))
        else:
            P.part("lever", across([(-WFR - 2.4, circ(kz, y_, 4.6, 18)), (-WFR + 1, circ(kz, y_, 4.6, 18))])); P.part("lever", body(O.round_poly([(kz + 1, y_ - 3.6), (kz + 1, y_ + 3.4), (az - 2, ay_ + 4.2), (az + 2, ay_ + 2.4), (az - 1, ay_ - .6)], [1, 1, 1.2, 1, 1], 2), -WFR - 5.6, -WFR - 1.4, .7))
    ca = [L(*q) for q in ((384, 340), (386, 322), (395, 303), (411, 287), (436, 279), (480, 280), (512, 286), (538, 297), (556, 314), (565, 332), (553, 340), (538, 322), (516, 312), (482, 306), (446, 308), (424, 319), (412, 334), (409, 344))]
    P.part("lever", body(soft(ca, .5, 2, 1), -WFR - 1.9, -WFR + .6, .4)); P.part("lever", body(pts([L(*q) for q in ((379, 342), (404, 342), (410, 356), (424, 362), (430, 384), (420, 380), (379, 379))], .5, 2), -WFR - 3.0, -WFR + .6, .5))
    oz, oy = LP(582, 343); c_, s_ = math.cos(.2), math.sin(.2); ell = lambda k, n=24: [(oz + 9.2 * k * math.cos(t) * c_ - 5.9 * k * math.sin(t) * s_, oy + 9.2 * k * math.cos(t) * s_ + 5.9 * k * math.sin(t) * c_) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    P.part("lever", across([(-WFR - 2.9, ell(.93)), (-WFR - 2.3, ell(1.)), (-WFR - .4, ell(1.))]), across([(-WFR - 4, circ(oz + .6, oy, 1.0, 8)), (-WFR - 1.6, circ(oz + .6, oy, 1.0, 8))]))
    P.part("plate", across([(-WU - 1.2, capsule(*sorted((LP(298, 0)[0], LP(386, 0)[0])), LP(342, 169)[1], 9.4)), (-WU + .4, capsule(*sorted((LP(298, 0)[0], LP(386, 0)[0])), LP(342, 169)[1], 9.4))])); ez, ey = LP(313, 168); P.part("pin", box(ez - 2.6, ez + 2.6, -WU - 2.1, -WU, ey - 2.6, ey + 2.6)); dome(P, "pin", LP(374, 170), 1.9, -1, WU, WU + 2.2, 10)
    P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.4, 3.4, .8, 2))
    # ---- grip: oval all along, finger grooves in its front edge
    P.part("wood_grip", grip())
    # ---- butt with plate, screw and swivel
    P.part("wood_butt", butt(P), box(Z(112), Z(420), -8.7, 8.7, Y(302), 100))
    P.part("bplate", plate())
    sw = G(W(192, 466)) if M1 else G(S(108, 312)); swivel(P, sw[0], sw[1] + 3, 7)
    if M1:
        for s in (-1, 1):
            disc(P, "screw", (206, 309), 9.9, s * 12.0, s * (BW(Z(206)) + .5), .2, 28); disc(P, "screw", (206, 309), 4.4 if s < 0 else 3.0, s * 13, s * (BW(Z(206)) + 1.0), .2, 16, 20 if s < 0 else None)
    else:
        P.part("bplate", body(pts([S(*q) for q in ((280, 131), (300, 122), (328, 120), (328, 128), (300, 130), (284, 136))], .8, 2), -7.5, 7.5, .8))
    # ---- fore-end: flat top with the barrel's bed, round below, a long groove for the fingers on each side
    f0, f1 = Z(984), Z(W(1486, 0)[0])
    fy = lambda z: (AX + 1.4, AX + float(np.interp(z, [f0, f1], [-34.4, -31.4])))
    def fs(z, e=0.):
        a, b = fy(z); w = WFO - e; b += e
        return [(w - .8, a - e), (w, a - .8 - e), (w, a - 17), (w - .5, b + 9), (w - 2.2, b + 4), (w - 5.6, b + .9), (w - 9, b), (-w + 9, b), (-w + 5.6, b + .9), (-w + 2.2, b + 4), (-w + .5, b + 9), (-w, a - 17), (-w, a - .8 - e), (-w + .8, a - e)]
    q0, q1 = Z(W(1180, 0)[0]), Z(W(1420, 0)[0])
    gro = lambda s: across(sorted([(s * (WFO - 2.6), capsule(q0 + 6, q1 - 6, AX - 11.5, 7.0)), (s * (WFO - 1.4), capsule(q0 + 2.4, q1 - 2.4, AX - 11.5, 11.0)), (s * (WFO + .3), capsule(q0, q1, AX - 11.5, 14.4)), (s * (WFO + 3), capsule(q0, q1, AX - 11.5, 14.4))], key=lambda t: t[0]))
    P.part("wood_fore", along([(f0, fs(f0, 1.0)), (f0 + 1, fs(f0)), (f1 - 3.4, fs(f1 - 3.4)), (f1 - 1, fs(f1, 1.0)), (f1, fs(f1, 3.0))]), gro(-1), gro(1), turn_z([(f0 - 5, 12.6), (f0 + 60, 12.6), (f1 + 5, 9.8)], 28, 0.0, AX))
    sw = G(W(1405, 197)); swivel(P, sw[0], fy(sw[0])[1] + 1.5, 6)
    # ---- barrel, front sight
    zm = Z(W(1565, 0)[0])
    if M1:
        P.part("barrel", turn_z([(Z(976), 11.6), (Z(1040), 11.6), (Z(1130), 11.0), (Z(1290), 9.2), (Z(1400), 8.8), (zm - 8, 8.7)], 48, 0.0, AX))
        r0 = zm - 13.2
        P.part("fsight", turn_z([(r0, 11.6), (r0 + .8, 12.2), (zm - 1, 12.2), (zm, 11.2)], 36, 0.0, AX), turn_z([(r0 - 1, 6.4), (zm - 2.4, 6.4), (zm + 1, 8.6)], 24, 0.0, AX))
        fb = [(r0 + .6, AX + 9), (zm - .9, AX + 9), (zm - 1.0, AX + 15), (zm - 2.4, AX + 19), (zm - 5.4, AX + 23.2), (zm - 8.0, SIGHT), (zm - 11.0, SIGHT), (zm - 11.6, AX + 23), (zm - 10.4, AX + 20), (zm - 10.2, AX + 17), (r0 + 1.4, AX + 14.4)]
        P.part("fsight", across([(-3.2, [(z, min(y, AX + 13)) if y < AX + 14 else (z, AX + 13 + (y - AX - 13) * .30) for z, y in fb]), (-1.0, fb), (1.0, fb), (3.2, [(z, min(y, AX + 13)) if y < AX + 14 else (z, AX + 13 + (y - AX - 13) * .30) for z, y in fb])]))
        P.part("pin", across([(-4.0, circ(zm - 5.4, AX + 14.4, 1.7, 10)), (4.0, circ(zm - 5.4, AX + 14.4, 1.7, 10))]))
    else:
        a0, a1 = Z(985), Z(S(1032, 0)[0]); n = 29; pit = (a1 - a0) / n; pr = [(Z(976), 10.0)]
        for i in range(n):
            z = a0 + i * pit; r = 12.4 - 1.5 * max(0, i - 6) / n; pr += [(z, 9.6), (z + .02, r), (z + pit * .52, r), (z + pit * .52 + .02, 9.6)]
        P.part("barrel", turn_z(pr + [(a1, 9.4), (a1 + 40, 8.9), (Z(S(1160, 0)[0]), 8.7)], 20, 0.0, AX))
        c0, c1, c2 = Z(S(1155, 0)[0]), Z(S(1184, 0)[0]), Z(S(1251, 0)[0])
        P.part("comp", turn_z([(c1 - 3, 12.6), (c1, 13.2), (c2 - 4, 13.2), (c2 - 1.4, 12.2), (c2, 10.4)], 30, 0.0, AX), turn_z([(c1 + 6, 9.4), (c2 - 6, 9.4)], 20, 0.0, AX), turn_z([(c1 - 4, 6.0), (c2 + 1, 6.4)], 18, 0.0, AX),
               *[box(c1 + 5.4 + 7.4 * i, c1 + 8.6 + 7.4 * i, -30, 30, AX + 3.6, 140) for i in range(4)])
        P.part("fsight", turn_z([(c0, 13.6), (c0 + .8, 14.4), (c1 - .8, 14.4), (c1, 13.6)], 28, 0.0, AX), turn_z([(c0 - 1, 9), (c1 - 4, 9), (c1 - 3.9, 12.4), (c1 + 1, 12.4)], 24, 0.0, AX))
        zs = (c0 + c1) / 2
        fb = [(c0 + 1.4, AX + 11), (c1 - 1.4, AX + 11), (c1 - 2.6, AX + 17), (c1 - 4, AX + 20.5), (zs + 1.6, SIGHT), (zs - 2.0, SIGHT), (zs - 3.0, AX + 22.6), (c0 + 5.4, AX + 19.5), (c0 + 4.6, AX + 16)]
        P.part("fsight", across([(-3.6, [(z, y if y < AX + 13 else AX + 13 + (y - AX - 13) * .32) for z, y in fb]), (-1.0, fb), (1.0, fb), (3.6, [(z, y if y < AX + 13 else AX + 13 + (y - AX - 13) * .32) for z, y in fb])])); P.part("pin", across([(-5.0, circ(zs + 1, AX + 15.0, 1.7, 10)), (5.0, circ(zs + 1, AX + 15.0, 1.7, 10))]))
    # ---- rear sight
    if M1:
        ear = pts([(157, 156), (157, 143, 2.0), (195, 93, 2.4), (203, 88, 2.2), (301, 135, 1.6), (309, 143, 2.2), (309, 156)], .3, 3)
        for s in (-1, 1):
            P.part("rsight", body(ear, *side(s, 11.0, 12.8), .5))
        zl = Z(206); P.part("rsight", body(pts([(157, 151), (309, 151), (309, 159), (157, 159)], .3, 2), -12.0, 12.0, .3), box(zl + 2.6, zl + 19, -5.6, 5.6, Y(154), 140)); leaf(P, zl)
        for x_, X_ in ((-6.5, 176), (6.5, 176), (-7, 292), (7, 292)): z_ = Z(X_); P.part("pin", vertical([(Y(152), circ(x_, z_, 2.0, 10)), (Y(149.6), circ(x_, z_, 1.7, 10))]))
    else:
        wall = [S(*q) for q in ((331, 68), (336, 45), (344, 39.5), (425, 38.5), (429, 41), (438, 66))]
        for s in (-1, 1):
            P.part("rsight", body(soft(wall, 1.6, 3, 2), *side(s, 11.2, 14.2), .6), both(pts([S(*q) for q in ((350, 58), (350, 46), (416, 45), (421, 57))], 1.2, 3), 13.3, 30, s))
        P.part("rsight", body(pts([S(*q) for q in ((332, 60), (437, 59), (438, 68), (331, 71))], .5, 2), -12.0, 12.0, .4)); zl = Z(S(412, 0)[0]); leaf(P, zl)
        y_ = G(S(380, 58))[1] - .6                                          # its slide just below the line from the eye to the notch
        lad = [(zl - 40, y_), (zl - 3, y_), (zl - 3, y_ + 1.5), (zl - 40, y_ + 1.5)]; P.part("rsight", body(lad, -8.4, 8.4, .4), box(zl - 34, zl - 9, -4.4, 4.4, 80, 140)); P.part("rsight", body([(zl - 22, y_ + 1), (zl - 14, y_ + 1), (zl - 14, y_ + 2.0), (zl - 22, y_ + 2.0)], -9.6, 9.6, .5)); P.part("pin", across([(-15.2, circ(zl - 1.5, y_ + 1, 2.2, 12)), (15.2, circ(zl - 1.5, y_ + 1, 2.2, 12))]))
    # ---- bolt and cocking handle (at the rear)
    b0, b1 = BOLT
    P.part("bolt", body([(b0, Y(212)), (b1, Y(212)), (b1, Y(171)), (b0, Y(171))], -9.6, 9.6, 1.2, 2), turn_z([(b1 - 3, 6.4), (b1 + 3, 6.4)], 18, 0.0, AX), box(b1 - 60, b1 + 5, -4.6, 4.6, 0, Y(203)))
    if M1:
        P.part("handle", across([(9, circ(HAND_Z, Y(192), 4.4, 20)), (18, circ(HAND_Z, Y(192), 4.4, 20))])); hy = Y(188); P.part("handle", across([(15.6, circ(HAND_Z, hy, 6.6, 28)), (16.4, circ(HAND_Z, hy, 7.6, 28)), (30.2, circ(HAND_Z, hy, 7.6, 28)), (30.8, circ(HAND_Z, hy, 7.0, 28))]), across([(19, circ(HAND_Z, hy, 5.7, 22)), (40, circ(HAND_Z, hy, 5.9, 22))]))
    else:
        P.part("handle", vertical([(Y(176), circ(0, HAND_Z, 2.9, 12)), (yt + 2, circ(0, HAND_Z, 2.9, 12))])); P.part("handle", vertical([(yt + .8, circ(0, HAND_Z, 5.0, 24)), (yt + 1.4, circ(0, HAND_Z, 6.0, 24)), (yt + 3.6, circ(0, HAND_Z, 6.2, 24)), (yt + 4.2, circ(0, HAND_Z, 5.0, 24)), (yt + 5.0, circ(0, HAND_Z, 5.4, 24)), (yt + 8.6, circ(0, HAND_Z, 6.6, 24)), (yt + 11.0, circ(0, HAND_Z, 5.8, 24)), (yt + 12.0, circ(0, HAND_Z, 3.6, 24))]), box(HAND_Z - 20, HAND_Z + 20, -1.3, 1.3, yt + 3.2, 150))
    # ---- magazine: 30 rounds, its guide rib behind
    my = G(W(960, 545))[1]; mz0, mz1 = Z(748), Z(838)
    P.part("mag", body(O.round_poly([(mz0, 66), (mz1, 66), (mz1, my + 1.4), (mz0, my + 1.4)], [1.2] * 4, 3), -WM, WM, 1.3, 3)); P.part("mag", body([(mz0 + 1, my), (mz1 - 1.4, my), (mz1 - 1.4, my + 2), (mz0 + 1, my + 2)], -WM + .5, WM - .5, .3))
    P.part("mag", vertical([(64, ring2(10.6, mz0 + .6, mz1 - .6)), (70, ring2(10.6, mz0 + .6, mz1 - .6)), (80.4, ring2(8.6, mz0 + .9, mz1 - .9))]), turn_z([(mz0 - 5, 6.3), (mz1 + 5, 6.3)], 20, 0.0, 78.6), box(mz1 - 12, mz1 + 5, -5.6, 5.6, 76, 100))
    P.part("mag", body([(Z(722), my + 1), (mz0 + 1, my + 1), (mz0 + 1, 62), (Z(722), 62)], -5.4, 5.4, .5), *[both([(Z(730), my - 5), (Z(739), my - 5), (Z(739), 70), (Z(730), 70)], 3.0, 20, s) for s in (-1, 1)])
    P.part("round", turn_z([(mz0 + .6, 5.4), (mz0 + 1.0, 6.05), (mz0 + 2.0, 6.05), (mz0 + 2.4, 5.2), (mz0 + 3.4, 5.2), (mz0 + 4.0, 6.0), (mz0 + 22.6, 6.0)], 16, 0.0, 78.6)); P.part("round", turn_z([(mz0 + 22.4, 5.7), (mz0 + 25, 5.5), (mz0 + 28, 4.6), (mz0 + 30.4, 2.9), (mz0 + 31.6, 1.0)], 16, 0.0, 78.6))
    t = P.text()
    for q in ("fsight",):
        t = joined(t, q)
    return t


def ring2(w, a, b):
    return [(-w, a), (w, a), (w, b), (-w, b)]


def leaf(P, z):
    """M1A1: upright peep at the eye's height, its hole 6.8 mm instead of about half of that: with the true one nobody could be seen through it. M1928A1: folded down, the Lyman sight has an open notch."""
    y0 = Y(156)
    if not M1:
        q = [(6.4, y0), (6.4, SIGHT - 1.6), (5.4, SIGHT), (2.9, SIGHT), (2.3, SIGHT - 2.2), (1.2, SIGHT - 3.5), (-1.2, SIGHT - 3.5), (-2.3, SIGHT - 2.2), (-2.9, SIGHT), (-5.4, SIGHT), (-6.4, SIGHT - 1.6), (-6.4, y0)]
        P.part("rsight", along([(z, q), (z + 2.2, q)]))
        return
    P.part("rsight", along([(z, SH.inset(leafq(y0), .3)), (z + .3, leafq(y0)), (z + 1.7, leafq(y0)), (z + 2.0, SH.inset(leafq(y0), .3))]), turn_z([(z - 2, 3.4), (z + 4, 3.4)], 24, 0.0, SIGHT))


def leafq(y0):
    t = SIGHT + 5.4
    return [(6.4, y0), (6.4, t - 2.0), (5.8, t - .6), (4.4, t), (-4.4, t), (-5.8, t - .6), (-6.4, t - 2.0), (-6.4, y0)]


# --------------------------------------------------------------------------- carried model, four levels

def script_world(k):
    P = Script()
    n = (14, 9, 6, 4)[k]
    tol = (.8, 2.2, 4.5, 8.0)[k]
    Q = lambda q, t=1.0: SH.simp([G(u[:2]) for u in q], tol * t)
    b = lambda q, a, c, t=1.0: across([(a, Q(q, t)), (c, Q(q, t))])
    yt, yb, yf = Y(158), Y(219), Y(259.5)
    z0, z1, zm = Z(92), Z(889), Z(W(1565, 0)[0])
    port = [G(q) for q in ((748, 140), (752, 163), (788, 187), (897, 184), (908, 140))]
    sq = lambda w, a, c: [(w, a), (w, c), (-w, c), (-w, a)]
    if k < 2:
        P.part("upper", along([(z0, sq(9.5, yf, yt)), (z0 + 5.4, sq(WU, yf, yt)), (z1, sq(WU, yf, yt))]), across([(-3.6, port), (34, port)]), *([across([(WU - 3, [G(q) for q in ((420, 181), (690, 181), (690, 204), (420, 204))]), (30, [G(q) for q in ((420, 181), (690, 181), (690, 204), (420, 204))])])] if M1 and k == 0 else []))
        P.part("upper", b([(118, 219.5), (744, 222), (744, 260), (116, 258)], -WR, WR, .3))
        P.part("block", along([(z1 - 1, sq(WBL, Y(252), yt)), (Z(982), sq(WBL, Y(252), yt))]), *([across([(-3.6, port), (34, port)])] if k == 0 else []))
    else:
        P.part("upper", along([(z0, sq(WR - 1, yf, yt)), (z1, sq(WU, yf, yt)), (Z(982), sq(WBL, Y(252), yt))]))
    P.part("frame", b(FRAME, -WFR, WFR, .8), *([across([(-30, Q(GUARD_I, .8)), (30, Q(GUARD_I, .8))])] if k < 3 else []))
    if k == 0:
        P.part("frame", b([(330, 252), (430, 252), (400, 303), (330, 303)], -8.6, 8.6)); P.part("plate", b(PLATE, WFR - .6, WFR + 1.5, 1.2)); P.part("trigger", b(TRIG, -3.2, 3.2))
        for kx, ky in ((578, 284), (709, 270)): z, y = G(L(kx, ky)); P.part("lever", across([(-WFR - 8, circ(z, y, 5.2, 8)), (-WFR, circ(z, y, 4.2, 8))]))
    gq = Q(GRIP, .9)
    P.part("wood_grip", across([(-GW, SH.inset(gq, 4.2)), (-GW * .55, gq), (GW * .55, gq), (GW, SH.inset(gq, 4.2))] if k == 0 else [(-GW * .85, gq), (GW * .85, gq)]))
    bq = [G(q) for q in BUTT]; zz = [q[0] for q in bq]; a, c = min(zz), max(zz)
    S_ = [a + .5] + [a + (c - a) * t for t in ((.05, .3, .52, .62, .67, .72, .78, .88, .96), (.05, .6, .68, .78, .93), (.05, .62, .72, .9), (.05, .66))[k]] + [c - 1.5]
    P.part("wood_butt", along([(z, oval(*span(bq, max(z, a + 15)), BW(z), (14, 8, 6, 4)[k], 2.5, .06)) for z in S_]))      # its end cut straight: the outline closes there
    if k == 0:
        u, v = span(bq, a + 15); P.part("bplate", along([(a - 1.8, oval(u + .2, v - .2, 20.4, 12, 2.6, .1)), (a + .8, oval(u + .5, v - .5, 20.9, 12, 2.6, .1))]))
        if M1:
            for s in (-1, 1): z, y = G((206, 309)); P.part("screw", across(sorted([(s * 10, circ(z, y, 9.6, 10)), (s * (BW(z) + .6), circ(z, y, 9.6, 10))], key=lambda t: t[0])))
    f0, f1 = Z(984), Z(W(1486, 0)[0])
    fs = lambda b_, w=WFO: [(w, AX + 1.4), (w, AX - b_ + 8), (w - 6, AX - b_), (-w + 6, AX - b_), (-w, AX - b_ + 8), (-w, AX + 1.4)] if k < 2 else [(w, AX + 1.4), (w - 3, AX - b_), (-w + 3, AX - b_), (-w, AX + 1.4)]
    cap = [(q0, capsule(Z(W(1180, 0)[0]), Z(W(1420, 0)[0]), AX - 11.5, 13, 3)) for q0 in (0,)]
    P.part("wood_fore", along([(f0, fs(34.4)), (f1 - 3, fs(31.6)), (f1, fs(29.6, WFO - 2))] if k < 2 else [(f0, fs(34.4)), (f1, fs(31))]), *([across(sorted([(s * (WFO - 2), cap[0][1]), (s * 30, cap[0][1])], key=lambda t: t[0])) for s in (-1, 1)] if k == 0 else []))
    if M1:
        P.part("barrel", turn_z([(Z(976), 11.6), (Z(1130), 11.0), (Z(1290), 9.0), (zm - 6, 8.7)] if k == 0 else [(Z(976), 11.4), (zm - 1, 8.8)], n, 0.0, AX))
        if k < 3: P.part("fsight", turn_z([(zm - 13, 12.2), (zm, 12.0)], n, 0.0, AX), *([turn_z([(zm - 6, 6.2), (zm + 1, 7)], 10, 0.0, AX)] if k == 0 else []))
        P.part("fsight", across([(-1.6, [(zm - 12.6, AX + 8), (zm - 1, AX + 8), (zm - 1.5, AX + 17), (zm - 8, SIGHT), (zm - 11, SIGHT)]), (1.6, [(zm - 12.6, AX + 8), (zm - 1, AX + 8), (zm - 1.5, AX + 17), (zm - 8, SIGHT), (zm - 11, SIGHT)])]))
        if k < 3:
            ear = [(157, 156), (157, 143), (199, 88), (305, 137), (309, 156)]
            if k == 2: P.part("rsight", b(ear, -12, 12, .3))
            else:
                for s in (-1, 1): P.part("rsight", b(ear, *side(s, 10.8, 12.8), .2))
                P.part("rsight", box(Z(157), Z(309), -11, 11, Y(159), Y(151))); P.part("rsight", box(Z(206), Z(212), -6.4, 6.4, Y(156), SIGHT + 5))
    else:
        c0, c1, c2 = Z(S(1155, 0)[0]), Z(S(1184, 0)[0]), Z(S(1251, 0)[0]); a1 = Z(S(1032, 0)[0])
        P.part("barrel", turn_z([(Z(976), 12.0), (a1, 10.6), (a1 + .5, 9.2), (c1, 8.8)] if k < 2 else [(Z(976), 11.6), (c1, 9.4)], n, 0.0, AX))
        P.part("comp", turn_z([(c1 - 3, 13), (c2 - 3, 13.2), (c2, 10.8)] if k < 2 else [(c0, 13.4), (c2, 12.6)], n, 0.0, AX), *([turn_z([(c2 - 8, 6.2), (c2 + 1, 6.4)], 10, 0.0, AX)] if k == 0 else []))
        if k < 2: P.part("fsight", turn_z([(c0, 14.4), (c1, 14.4)], n, 0.0, AX))
        zs = (c0 + c1) / 2; fb = [(c0 + 1, AX + 10), (c1 - 1, AX + 10), (c1 - 3, AX + 19), (zs + 1.6, SIGHT), (zs - 2.4, SIGHT)]; P.part("fsight", across([(-1.6, fb), (1.6, fb)]))
        wall = [S(*q) for q in ((331, 68), (337, 41), (427, 39), (438, 66))]
        if k < 3:
            if k == 2: P.part("rsight", b(wall, -13, 13, .3))
            else:
                for s in (-1, 1): P.part("rsight", b(wall, *side(s, 11.0, 14.2), .2))
                P.part("rsight", b([S(*q) for q in ((332, 58), (437, 57), (438, 68), (331, 71))], -11.5, 11.5, .2)); z = Z(S(412, 0)[0]); P.part("rsight", box(z, z + 2.4, -6.4, 6.4, Y(156), SIGHT))
    if k < 2:
        if M1: P.part("handle", across([(12, circ(HAND_Z, Y(188), 7.4, (10, 6)[k])), (30.6, circ(HAND_Z, Y(188), 7.4, (10, 6)[k]))]))
        else: P.part("handle", vertical([(yt - 2, circ(0, HAND_Z, 5.6, (10, 6)[k])), (yt + 11.4, circ(0, HAND_Z, 6.0, (10, 6)[k]))]))
    my = G(W(960, 545))[1]; mz0, mz1 = Z(748), Z(838)
    P.part("w_mag", body([(mz0, 82), (mz1, 82), (mz1, my), (mz0, my)], -WM, WM, .9 if k == 0 else 0)); P.part("w_mag", box(Z(722), mz0 + 1, -5.4, 5.4, my + 1, 62)) if k < 2 else None
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("th_%s%s.glb" % (VAR, "" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """M1A1: parkerized, worn to grey brown. M1928A1: dark blued. Reddish walnut with years of use."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    import woods as WD
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    px = 632 + (z - 4) / K
    py = top(px) - (y - AX - 12.6) / K
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / ("th_%s.glb" % VAR)))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark = is_("wood_butt", "wood_grip", "wood_fore"), is_("round"), is_("inner")
    d = np.full(len(p), 1.0)
    d[~wood] = SF.edges(str(_HERE), mk(lambda q: not q.startswith("wood") and q != "inner"), p[~wood], deg=22, reach=0.0014)
    d[wood] = SF.edges(str(_HERE), mk(lambda q: q.startswith("wood")), p[wood], deg=26, reach=0.0014)
    mag = is_("mag", "w_mag")
    AO = np.where(mag, np.maximum(AO, .66), AO)
    AO = np.where(is_("bolt"), np.maximum(AO, .58), AO); AO = np.where(rnd, np.maximum(AO, .8), AO)
    base = (56, 55.5, 53.5) if M1 else (44, 45, 47.5)
    c = np.zeros(p.shape) + np.array(base, float)
    T = dict(frame=1.06, plate=1.12, block=1.0, barrel=.84, fsight=.92, comp=.96, rsight=.98, bplate=.9, swivel=1.1, screw=1.3) if M1 else dict(frame=1.02, plate=1.1, block=1.0, barrel=.95, fsight=1.05, comp=1.02, rsight=1.0, bplate=1.0, swivel=1.2, screw=1.4)
    round_ = is_("barrel", "comp")
    d = np.where(round_ & (np.abs(n[:, 2]) < .25) & (np.hypot(x, y - AX) > 6.5), np.maximum(d, .0011), d)                       # the flat faces of a round barrel have no edges to wear
    for q, k in T.items():
        c[is_(q)] = np.array(base) * k
    for q, v in {"pin": (92, 90, 86) if M1 else (70, 69, 68), "lever": (74, 73, 70) if M1 else (58, 58, 58), "trigger": (66, 65, 63), "bolt": (104, 105, 106), "handle": (76, 75, 73) if M1 else (52, 52, 54), "mag": (45, 47, 52), "w_mag": (45, 47, 52)}.items():
        c[is_(q)] = v
    metal = ~(wood | rnd | dark)
    eye = is_("upper", "rsight") & (z < -110) & (n[:, 1] > .2)                                          # before the eye when aiming
    for k, nicks, wear in ((eye, .15, .8), (metal & ~eye, .8, 1.0)):
        if k.any():
            blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.15 if M1 else 1.3, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .54 if M1 else .40, AO)
    # ---- checkered catch, holes that count the rounds, cartridge
    k = is_("lever") & (n[:, 0] < -.7) & (x < -WFR - 2.2)
    oz, oy = G(L(582, 343)); k &= np.hypot((z - oz) / 9.2, (y - oy) / 6.4) < .92
    cut = (((z[k] + y[k]) / 1.15) % 1 < .32) | (((z[k] - y[k]) / 1.15) % 1 < .32)
    c[k] *= np.where(cut, .56, 1.12)[:, None]; show.deeper(k, .15 * cut)
    hz = 126 + (982 - px) / .882
    hy = 132 + (hz - 130) * .0133 + (py - top(px)) / .882
    for i in range(5):
        k = mag & (n[:, 0] < -.8) & (np.hypot(hz - (365 - 2.5 * i), hy - (275 + 91 * i)) * .33 < 1.7); show.hole(c, k, (9, 9, 10), .25)
    k = rnd
    if k.any():
        b = np.where((z[k] > Z(748) + 22.5)[:, None], np.array([150.0, 98.0, 68.0]), np.array([164.0, 130.0, 70.0]))
        c[k] = b * (.8 + .3 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 58 * AO[k])[:, None]
        show.brass(k, b, p, AO, noise)
    # ---- wood
    if wood.any():
        P, Q, a, e = p[wood], n[wood], AO[wood], d[wood]
        bt, gr = is_("wood_butt")[wood], is_("wood_grip")[wood]
        B = P + np.stack([noise(P, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        W_ = np.where(bt[:, None], SF.walnut(B, Q, a, e, noise, (0, .27, .96), (0, .10), 17, .9), np.where(gr[:, None], SF.walnut(B, Q, a, e, noise, (0, .86, .5), (0, -.03), 29, .9), SF.walnut(B, Q, a, e, noise, (0, .015, 1), (.018, .07), 23, .9)))
        W_ = W_ * ((.86, .70, .62) if M1 else (1.02, .72, .60))
        g = np.where(gr, .9, 0.) + np.where(bt, np.exp(-((P[:, 2] + .16) / .05) ** 2) * .7, 0.) + np.where(~bt & ~gr, np.exp(-((P[:, 2] - .22) / .07) ** 2) * .7, 0.)
        W_ = WD.worn(W_, "th_" + VAR, "w_mag" in names, GAIN["w_mag" in names], P, Q, a, e, noise, 40, steel=p[metal][::7], hands=np.clip(g, 0, 1), used=.7, keep=show.kept)
        c[wood] = np.clip(W_, 0, 235)
        show.wood(wood, AO)
    show.hole(c, dark, (12, 12, 13))
    # ---- stamps
    def mark(s, U, V, ratio, where, k_=.72, col=(148, 147, 142), font=None):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            t = SF.stamp(s, U[i], V[i], ratio, font) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t)
            show.deeper(i, .12 * t)
    lf, rt, tp = n[:, 0] < -.6, n[:, 0] > .6, n[:, 1] > .7
    lb = lambda a, b, t, u: ((hz - a) / (b - a), (hy - t) / (u - t), (b - a) / (u - t))
    rb = lambda a, b, t, u: ((px - a) / (b - a), (py - t) / (u - t), (b - a) / (u - t))
    up, fr = is_("upper"), is_("frame", "upper")
    if M1:
        mark("THOMPSON SUBMACHINE GUN", *lb(805, 990, 153, 166), up & lf); mark("CALIBER .45 M1A1", *lb(830, 962, 168, 179), up & lf); mark("NO. 624176", *lb(862, 950, 185, 198), up & lf)
        mark("AUTO-ORDNANCE CORPORATION", *rb(184, 362, 176, 187), up & rt); mark("BRIDGEPORT, CONNECTICUT, U.S.A.", *rb(178, 366, 189, 199), up & rt)
    else:
        mark("U.S. MODEL OF 1928 A1", *lb(440, 590, 152, 165), up & lf); mark("NO. S-324275", *lb(462, 560, 170, 183), up & lf); mark("THOMPSON SUBMACHINE GUN", *lb(800, 985, 160, 171), up & lf); mark("CALIBRE .45 AUTOMATIC CARTRIDGE", *lb(800, 985, 174, 183), up & lf)
        mark("AUTO-ORDNANCE CORPORATION", *rb(420, 610, 180, 191), up & rt); mark("BRIDGEPORT, CONNECTICUT, U.S.A.", *rb(416, 614, 194, 204), up & rt)
        mark("U.S. PATENTS", *rb(196, 262, 168, 174), up & rt)
        for i, s_ in enumerate(("1,131,319  1,352,414", "1,338,866  1,357,208", "1,340,331  1,363,809", "1,340,943  1,403,623", "1,347,754  1,406,546", "1,349,345  1,408,276")):
            mark(s_, *rb(178, 280, 176 + 6.4 * i, 181 + 6.4 * i), up & rt)
    mark("FIRE", *lb(640, 670, 229, 241), fr & lf); mark("SAFE", *lb(748, 784, 229, 241), fr & lf); mark("<-", *lb(676, 700, 230, 240), fr & lf); mark("->", *lb(716, 740, 230, 240), fr & lf)
    mark("FULL AUTO", *lb(500, 562, 263, 273), is_("frame") & lf); mark("SINGLE", *lb(596, 640, 291, 301), is_("frame") & lf)
    zt = (x + 8) / 16
    mark("U.S. PROPERTY", zt, (Z(142) - z) / 3.2 if M1 else (Z(98) - z) / 3.2, 16 / 3.2, up & tp)
    f_ = next((q for q in ("C:/Windows/Fonts/segoescb.ttf", "C:/Windows/Fonts/BRUSHSCI.TTF") if os.path.exists(q)), None)
    mark("Thompson", (z - Z(330 if M1 else 330)) / 20.0, (6 - x) / 8.0, 20 / 8.0, up & tp & (np.abs(x) < 7), .6, font=f_)
    return np.clip(c, 0, 255)
