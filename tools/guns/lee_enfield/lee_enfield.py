"""lee_enfield.py : the Lee-Enfields, made again from photos (2026-12-27), at real size. LE_VARIANT = no4 | no4t | no5 | smle | delisle (the De Lisle carbine, 12-28: an SMLE action with a silenced .45 barrel and the Colt's magazine).

All four share the No.4's place of action, trigger and magazine, so each photo is turned into the No.4's pixels (c5, cS, cT) and the No.4's code draws them:
No.5 from "Lee-Enfield_no_5-IMG_6559-white.jpg" (left side, 0.550 mm to the pixel), SMLE Mk III from "...AM032056_noBG.png" (both sides, 0.627), the (T)'s scope and
cheek rest from "No4T_sniper_profile.png" (0.595), scope mount from "No4T_sniper_side.jpg". What follows is about the No.4 Mk I (1,129 mm).

Outline: Lee-Enfield_No_4_Mk_I_(1943)_-_AM.032027.jpg (both sides; 0.658 mm to the pixel). T(X, Y) turns a pixel of the
upper picture (right side) into (z, y) in mm, L() one of the lower picture (left side), Z1 / Z2 / N of the enlarged crops named there.
Widths: from a photo with a view from above.
The game's rig: bolt turns about y = 43.8, trigger at z = -15.9, and at real size the game's hands fit the photo. The aiming eye is at y = 64.4, 20.6 mm above
the bore; the real sight is 26 mm above it. So everything more than 10 mm above the bore is pressed together to 0.66 (hs), sights and receiver alike.
"""
import math, os, sys
from pathlib import Path
import numpy as np

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _p in (str(_ROOT),):
    if _p not in sys.path: sys.path.insert(0, _p)
import shapes as SH

VAR = os.environ.get("LE_VARIANT", "no4"); assert VAR in ("no4", "no4t", "no5", "smle", "delisle"); ROOTS = {"no4": "w_lee", "no4t": "w_lees", "no5": "w_no5", "smle": "w_smle", "delisle": "w_delisle"}
DL = VAR == "delisle"; SM = VAR == "smle" or DL                                                 # SMLE action, butt and bolt
WEIGHTED = True; UVANGLE = 66; UVMARGIN = 0.0016; WORLD_LODS = 4
FLAT = ("core",); FLATCOL = (12, 12, 13)
TEXEL = {"wood_butt": .3, "butt_plate": .25, "brass_plate": .25, "pad": .25, "cheek": .35, "swivel_b": .25, "wood_forend": .85, "wood_hguard": .9, "nose": .5, "barrel": .5, "flash_hider": .6, "bands": .6, "guard": .7, "mag_body": .75, "trigger": .7, "plates": .8,
         "sight_r": 3.2, "sight_f": 2.2, "receiver": 1.45, "safety": 1.7, "cock_piece": 1.7, "bolt_handle": 1.3, "scope": 1.25, "lens": .8, "suppressor": .75, "band": .7}   # share of the picture in first person: the rear sight fills the view when aiming, the butt is never seen
Y_CTR = 0.0108                                                                              # the game's model has its middle at y = 10 mm, its aiming eye 0.8 mm beside that
BORE, SIGHT = 43.8, 77. if DL else 64.4                                                      # the De Lisle's sights stand at their real height on the silencer: its own aiming clips lower it


def _to_fpv(p, n):
    p = np.array(p, float); n = np.array(n, float)
    return np.c_[-p[:, 2], -p[:, 0] + Y_CTR, p[:, 1]], np.c_[-n[:, 2], -n[:, 0], n[:, 1]]


BOLT = ["bolt_body", "bolt_handle", "bolt_head", "cock_piece"]
FRAMES = {
    "fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": BOLT[:3] if VAR == "no4t" else BOLT, **({"gunlock01": BOLT[3:]} if VAR == "no4t" else {}), "cock": ["trigger"], "magazine": ["mag_body", "mag_brass"], "nabojnice": ["shell_brass"]}),
    "world": (lambda p, n: (np.array(p, float), np.array(n, float)), {ROOTS[VAR]: None, "mag1": ["w_mag"]}),
}

# ------------------------------------------------------------------ photo to mm
MM = .658
hs = lambda h: h if h <= 10 else 10 + (h - 10) * .6625
by = lambda X: 155 + (X - 790) * .0075
T = lambda X, Y: ((X - 565) * MM - 15.9, BORE + hs((by(X) - Y) * MM))
L = lambda X, Y: (766.5 - (X - 34) * .6555, BORE + hs((586.4 - Y) * MM))
Z1 = lambda u, v: T(480 + u / 4, 60 + v / 4)
Z2 = lambda u, v: L(1340 - u / 4, 510 + v / 4)
N = lambda u, v: T(1500 + u / 3.133, 80 + v / 3.125)
zx = lambda X: (X - 565) * MM - 15.9


def curve(q):
    """Smooth line through the points without overshoot (monotone cubic)."""
    x, y = np.array(sorted(q), float).T; h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    m[0], m[-1] = d[0], d[-1]
    def f(v):
        v = min(max(v, x[0]), x[-1]); i = min(max(np.searchsorted(x, v) - 1, 0), len(h) - 1); t = (v - x[i]) / h[i]
        return float(y[i] * (1 + 2 * t) * (1 - t) ** 2 + h[i] * m[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + h[i] * m[i + 1] * t * t * (t - 1))
    return f


# outlines, in pixels of the upper picture
BUTT_T = curve([(52, 222), (150, 219), (249, 215), (340, 211), (395, 208), (432, 200.5), (459, 190), (480, 179), (512, 168), (545, 160)])
BUTT_B = curve([(52, 406), (60, 405), (130, 381), (190, 359), (249, 337), (300, 320), (340, 309), (380, 298.5), (394, 296), (398, 289), (403, 277), (418, 268), (455, 257), (490, 249.5), (526, 241), (545, 239)])
_z = lambda q: curve([((z + 15.9) / MM + 565, w) for z, w in q])                          # half widths (mm) by z: from the view from above, No4_MkI_three_sides_top_view.jpg (1.005 mm to the pixel)
BUTT_W = _z([(-364, 20.6), (-330, 20.4), (-300, 20), (-250, 19.2), (-200, 17.8), (-160, 16.6), (-130, 16.7), (-100, 17.1), (-80, 17.7), (-55, 19.4), (-28, 20.8)])
FORE_B = curve([(530, 236.4), (549, 235), (560, 234), (590, 229.5), (630, 225.5), (690, 224), (755, 223.8), (807, 222.5), (860, 220.5), (1000, 216.5), (1200, 212), (1400, 207), (1572, 203)])
FORE_W = _z([(-39, 20.6), (-26, 22.4), (-10, 23.8), (20, 24.4), (60, 25), (100, 25.2), (130, 24.9), (160, 24), (200, 22.3), (250, 21.3), (300, 20.3), (350, 19.3), (400, 18.3), (440, 17.3), (500, 16.3), (550, 15.8), (600, 15.3), (640, 15), (710, 14.6)])
SPLIT = curve([(780, 147.5), (1000, 148), (1224, 149.5), (1400, 150.5), (1572, 152), (1660, 152.5)])
HG_T = curve([(806, 123), (818, 122.2), (900, 123), (1000, 124.5), (1224, 128), (1228, 131), (1252, 133), (1400, 134.5), (1572, 136), (1660, 137)])
FORE_T = lambda X: 155.6 if X < 772 else (155.6 + (X - 772) / 15 * (SPLIT(787) - 155.6) if X < 787 else SPLIT(X))
yy = lambda f, X: T(X, f(X))[1]


# ------------------------------------------------------------------ the other rifles' photos, turned into the No.4's pixels
def _to4(z, h): X = (z + 15.9) / MM + 565; return X, by(X) - h / MM
_b5 = curve([(40, 68), (420, 67.3), (940, 71.5), (1270, 74.3), (1870, 77)])
c5 = lambda X, Y: _to4(657 - X * .5502, (_b5(X) - Y) * .5502)
cS = lambda X, Y: _to4((X - 633.5) * .627, (123 - Y) * .627)
cT = lambda X, Y: _to4((X - 648.7) * .5948, (163 - .007 * (X - 565) - Y) * .5948)
F5, FS, FT = (lambda X, Y: T(*c5(X, Y))), (lambda X, Y: T(*cS(X, Y))), (lambda X, Y: T(*cT(X, Y)))
SL = lambda X, Y: (765 - (X - 52) * .6239, BORE + hs((508 - (X - 95) * .0055 - Y) * .6239))         # SMLE, left side
via = lambda c, q: curve([c(*u) for u in q])
BX0, STEP = 52, 0.                                                                                      # butt's end, shift of its step
if VAR == "no5":
    BUTT_T = via(c5, [(1240, 78), (1290, 94), (1330, 107), (1380, 126), (1420, 137), (1480, 141), (1600, 145), (1700, 148), (1829, 157)])
    BUTT_B = via(c5, [(1225, 162), (1262, 172), (1300, 182), (1350, 193), (1392, 209), (1408, 222), (1414, 238), (1424, 244), (1450, 250), (1500, 262), (1580, 285), (1700, 325), (1790, 352), (1829, 358)])
    FORE_B = via(c5, [(1240, 163), (1222, 159), (1200, 157), (1152, 153), (1000, 149), (900, 141), (700, 129), (560, 119), (413, 109), (366, 107)]); SPLIT = via(c5, [(985, 61), (700, 60.5), (366, 60.5)])
    HG_T = via(c5, [(941, 39), (930, 37.5), (700, 37.8), (580, 38.8), (556, 39.6), (536, 40)]); _w = FORE_W; FORE_W = lambda X: _w(X + max(X - 860, 0) * .3); BX0 = c5(1829, 0)[0]; STEP = 5.
if SM:
    BUTT_T = via(cS, [(58, 192), (150, 188), (300, 182), (400, 179.5), (430, 176), (460, 169.5), (490, 160), (520, 148), (553, 134), (585, 122)])
    BUTT_B = via(cS, [(58, 379), (66, 378), (100, 366), (150, 349), (200, 327), (250, 308), (330, 285), (400, 274), (430, 270.5), (441, 266), (445, 252), (452, 243), (470, 236), (500, 229), (566, 212), (590, 208)])
    FORE_B = via(cS, [(570, 206), (598, 202), (640, 197.5), (668, 192.5), (800, 188.5), (850, 191.5), (950, 187), (1100, 183), (1240, 180.5), (1345, 174.5), (1500, 171), (1650, 168.5), (1850, 165)])
    SPLIT = via(cS, [(822, 116.5), (1345, 116.5), (1850, 116)]); HG_T = via(cS, [(856, 94.5), (870, 93), (1012, 93), (1050, 99), (1150, 100.5), (1180, 98.5), (1345, 97), (1370, 98), (1757, 98), (1850, 98)])
    _t = via(cS, [(560, 127), (590, 127), (640, 126.5), (700, 130), (785, 131), (800, 128.5), (820, 119.5), (832, 116.5)]); FORE_T = lambda X: _t(X) if X < cS(832, 0)[0] else SPLIT(X); BX0 = cS(58, 0)[0]; STEP = 11.

# ------------------------------------------------------------------ Sculta text
def rnd(q, n=3):
    p = [np.array((u[0], u[1]), float) for u in q]; o = []
    for i, u_ in enumerate(q):
        r = u_[2] if len(u_) > 2 else 0.0; c = p[i]
        if not r: o.append(tuple(c)); continue
        u, v = p[i - 1] - c, p[(i + 1) % len(p)] - c; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u /= max(lu, 1e-9); v /= max(lv, 1e-9)
        if np.linalg.norm(u + v) < 1e-4: o.append(tuple(c)); continue                      # straight on: nothing to round
        h = math.acos(np.clip(u @ v, -1, 1)) / 2; d = min(r / math.tan(h), lu * .46, lv * .46); r = d * math.tan(h); m = c + (u + v) / np.linalg.norm(u + v) * r / math.sin(h)
        a0, a1 = c + u * d - m, c + v * d - m; t0 = math.atan2(a0[1], a0[0]); dt = (math.atan2(a1[1], a1[0]) - t0 + math.pi) % (2 * math.pi) - math.pi
        o += [(m[0] + r * math.cos(t0 + dt * k / n), m[1] + r * math.sin(t0 + dt * k / n)) for k in range(n + 1)]
    return o


def ccw(p):
    p = [tuple(q) for q in p]; return p if sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) > 0 else p[::-1]


rg = lambda h, p: "(%.4f,[%s])" % (h, ",".join("(%.4f,%.4f)" % tuple(q) for q in ccw(p)))
across = lambda R: "loft([%s])" % ",".join(rg(h, p) for h, p in sorted(R, key=lambda r: r[0])) + " | rot(90,0,0)"
along = lambda R: "loft([%s])" % ",".join(rg(z, [(-x, y) for x, y in p]) for z, p in sorted(R, key=lambda r: r[0])) + " | rot(90,0,90)"
circ = lambda u, v, r, n=24, o=.5, rv=None: [(u + r * math.cos((j + o) * 2 * math.pi / n), v + (rv or r) * math.sin((j + o) * 2 * math.pi / n)) for j in range(n)]
turn = lambda y, prof, n=32, x=0.: along([(z, circ(x, y, r, n)) for z, r in prof])
pin = lambda z, y, prof, n=18: across([(x, circ(z, y, r, n)) for x, r in prof])


def body(q, x0, x1, b=.45, n=3, m=1):
    """A side outline [(z, y, corner radius)] pushed from x0 to x1, edges broken by b (m steps: round)."""
    p = rnd(q, n); A = [i * math.pi / 2 / m for i in range(m + 1)]
    if not b: return across([(x0, p), (x1, p)])
    f = [(b * (1 - math.cos(t)), b * (1 - math.sin(t))) for t in A]
    return across([(x0 + d, SH.inset(p, i)) for d, i in f] + [(x1 - d, SH.inset(p, i)) for d, i in f])


def egg(yt, yb, w, n, e=2.4, top=0.):
    """Closed section, wider below: superellipse between yt and yb, half width w, its upper part narrower by top."""
    c, h, o = (yt + yb) / 2, (yt - yb) / 2, []
    for j in range(n):
        a = (j + .5) * 2 * math.pi / n; C, S = math.cos(a), math.sin(a); s = math.copysign(abs(S) ** (2 / e), S); o.append((w * (1 - top * max(s, -.3)) * math.copysign(abs(C) ** (2 / e), C), c + h * s))
    return o


def under(yt, yb, w, n, e=2.3):
    """Forestock: flat on top, straight sides, round below."""
    hh = min((yt - yb) * .72, w * 1.15); yc = yb + hh; o = [(w - .7, yt), (w, yt - .7)]
    for j in range(n + 1): a = math.pi * j / n; o.append((w * math.copysign(abs(math.cos(a)) ** (2 / e), math.cos(a)), yc - hh * abs(math.sin(a)) ** (2 / e)))
    return o + [(-w, yt - .7), (-w + .7, yt)]


def over(yt, ys, w, n, e=2.25):
    """Handguard: flat below, arched on top."""
    return [(w * math.copysign(abs(math.cos(math.pi * j / n)) ** (2 / e), math.cos(math.pi * j / n)), ys + (yt - ys) * abs(math.sin(math.pi * j / n)) ** (2 / e)) for j in range(n + 1)]


def whole(X, off, n):
    """Both woods as one outline, off mm outside it: bands and nose cap."""
    ys, w = yy(SPLIT, X), FORE_W(X); a = over(yy(HG_T, X), ys, w, n)[:]; b = under(ys, yy(FORE_B, X), w, n)[2:-2][::-1]
    return SH.inset(ccw(a + b[1:-1]), -off)


class Script:
    def __init__(s): s.T = ['units("mm")']; s.N = {}
    def tmp(s, e): s.N["_"] = s.N.get("_", 0) + 1; s.T.append("_t%d = %s" % (s.N["_"], e)); return "_t%d" % s.N["_"]
    def __call__(s, name, e, *cuts):
        s.N[name] = s.N.get(name, 0) + 1; b = s.tmp(e); s.T.append("%s_%d = %s" % (name, s.N[name], b) + "".join(" | cut(%s)" % s.tmp(c) for c in cuts))
    text = property(lambda s: "\n".join(s.T) + "\n")


MAG = lambda: [Z1(584, 610) + (1,), Z1(556, 985) + (10.5,), Z1(1101, 785) + (10.5,), Z1(1106, 610) + (1,)]            # straight edges, one wide curve at each corner
_front = lambda q: [((-20 + (u[0] + 20) * .69 if DL and u[0] > -20 else u[0]),) + tuple(u[1:]) for u in q]                  # the De Lisle's guard ends just behind its magazine, which stands where the rifles' guard has its front
GUARD_O = lambda: _front([Z1(196, 668), Z1(200, 790) + (12,), Z1(222, 868) + (16,), Z1(275, 928) + (22,), Z1(380, 956) + (30,), Z1(480, 940) + (22,), Z1(545, 885) + (16,), Z1(576, 800) + (10,), Z1(582, 634)])
GUARD_I = lambda: _front([Z1(232, 716) + (4,), Z1(222, 780) + (10,), Z1(242, 850) + (14,), Z1(290, 906) + (18,), Z1(380, 930) + (26,), Z1(465, 915) + (18,), Z1(522, 868) + (14,), Z1(552, 792) + (10,), Z1(556, 725) + (4,), Z1(500, 702) + (3,), Z1(290, 702) + (4,)])


def loop(P, name, z, y, back, down, w=17.):
    """Sling swivel: lug, two arms, cross bar."""
    P(name, pin(z, y, [(-w, 1.7), (w, 1.7)], 10)); P(name, pin(z - back, y - down, [(-w, 1.7), (w, 1.7)], 10))
    d = np.array([-back, -down]) / math.hypot(back, down); q = np.array([-d[1], d[0]]) * 1.6; a, b = np.array([z, y]) - d * 1.2, np.array([z - back, y - down]) + d * 1.2
    for s in (-1, 1): P(name, body([tuple(a + q), tuple(b + q), tuple(b - q), tuple(a - q)], *sorted((s * (w - 3.2), s * w)), .5))


def action(P, race, feed):
    # receiver: floor, left wall, low right wall, rear tower with the sight's ears, charger bridge
    r0, r1 = Z1(270, 380)[0], zx(806)
    P("receiver", body([(r0, 17), (r1 - 2, 17), (r1 - 2, 44.5), (r0, 44.5)], -17.4, 17.4, .5), race, feed)
    w = Z2(500, 206)[1]
    P("receiver", body([(r0 + .3, 38), (121, 38), (121, Z2(1266, 212)[1], 1.5), Z2(985, 208) + (6,), Z2(900, 222) + (8,), Z2(846, 206) + (5,), (Z2(842, 0)[0], w + .1), (r0 + .3, w)], -17.6, -8.7, .7))
    P("receiver", body([(r0 + .2, 40), (121.2, 40), (121.2, Z1(1172, 316)[1], 1.5), Z1(1056, 330) + (2,), Z1(700, 334), Z1(515, 344), Z1(388, 346) + (2,), (r0 + .2, Z1(388, 346)[1])], 8.8, 17.5, .7))
    P("receiver", body([(r0, 40), Z1(388, 380), Z1(388, 268) + (1.5,), (r0, Z1(275, 262)[1], 1.5)], -17.7, 17.7, .7), race)
    P("receiver", body([(-46, 31), (r0 + 2, 31), (r0 + 2, 47, 1), (-46, 45.5, 2)], -13.2, 13.2, .8), race)
    P("receiver", body([Z1(604, 380), Z1(688, 380), Z1(690, 300) + (3,), Z1(714, 240) + (2,), Z1(716, 226) + (1.5,), Z1(612, 226) + (2,)], 9.4, 18.2, .8))
    P("receiver", body([Z2(712, 300), Z2(840, 300), Z2(842, 168) + (3,), Z2(712, 166) + (1.2,)], -18.3, -9.4, .8))
    P("receiver", body([(Z1(612, 0)[0], 55), (Z2(840, 0)[0] - 2, 55), (Z2(840, 0)[0] - 2, 61.9, 1.2), (Z1(612, 0)[0], 61.9, 1.2)], -17.4, 17.4, .7), body([(0, 50), (60, 50), (60, 80), (0, 80)], -7.4, 7.4, 0), turn(BORE, [(0, 12.4), (70, 12.4)], 26))
    P("receiver", along([(zx(X), circ(0, BORE, r * 1.09, 38, .5, r * .9)) for X, r in ((774, 14.8), (775, 15.8), (806, 15.8), (807, 13.9), (811, 13.9), (812, 16.2), (815.5, 16.2), (816.5, 15.2), (824, 15))]))
    P("screws", pin(*Z2(765, 292), [(-18.6, 2.7), (-18.2, 3.5), (-14, 3.5)], 16), body([(Z2(765, 0)[0] - 5, Z2(765, 292)[1] - .5), (Z2(765, 0)[0] + 5, Z2(765, 292)[1] - .5), (Z2(765, 0)[0] + 5, Z2(765, 292)[1] + .5), (Z2(765, 0)[0] - 5, Z2(765, 292)[1] + .5)], -19.4, -18, 0))
    # --- safety on the left
    P("safety", body([Z2(268, 352) + (3,), Z2(288, 326) + (3,), Z2(462, 326) + (1,), Z2(462, 378) + (1,), Z2(372, 379) + (3,), Z2(332, 402) + (5,), Z2(288, 396) + (5,)], -20.8, -16.4, .5))
    P("safety", body([Z2(276, 344) + (3,), Z2(300, 322) + (2,), Z2(372, 214) + (3,), Z2(388, 172) + (4,), Z2(414, 168) + (3,), Z2(424, 200) + (3,), Z2(452, 236) + (3,), Z2(446, 262) + (3,), Z2(404, 284) + (4,), Z2(346, 344) + (3,), Z2(312, 378) + (5,)], -23.8, -20.7, .6), pin(*Z2(404, 245), [(-26, 2.0), (-22.2, 2.0)], 14))
    P("screws", pin(*Z2(305, 362), [(-25.4, 2.6), (-24.8, 3.6), (-19, 3.6)], 16)); P("screws", pin(*Z2(430, 352), [(-21.6, 2.4), (-21.2, 3.2), (-18, 3.2)], 14))
    # --- rear sight: ears, battle aperture upright at the eye's height, ladder lying forward with its slide
    for s in (-1, 1):
        P("sight_r", body([(r0 + .5, 56), Z1(384, 300), Z1(366, 262) + (1,), Z1(322, 226) + (3,), Z1(296, 222) + (3,), Z1(276, 250) + (2,)], *sorted((s * 13.4, s * 17.2)), .5))
        P("sight_r", body([(-13.5, 59.6), (46, 59.6), (46, 61.9, .5), (-13.5, 61.9, .5)], *sorted((s * 5.8, s * 8.6)), .3))
    P("sight_r", pin(-16.5, 60.6, [(-13, 2.2), (13, 2.2)], 12)); P("sight_r", body([(42.6, 59.5), (46.6, 59.5), (46.6, 61.9, .5), (42.6, 61.9, .5)], -8.6, 8.6, .3))
    P("sight_r", body([Z1(412, 300), Z1(515, 300), (Z1(515, 0)[0], 62.6, 1), (Z1(412, 0)[0], 62.6, 1)], -11.6, 11.6, .5), body([(-30, 61), (60, 61), (60, 70), (-30, 70)], -5, 5, 0), *[body([(z, 61.9), (z + 1, 61.9), (z + 1, 70), (z, 70)], -13, 13, 0) for z in (-1.5, .7, 2.9, 5.1, 7.3)])
    if VAR != "no4t": P("sight_r", along([(-18.6, rnd([(-7.6, 59.5), (7.6, 59.5), (7.6, 71.6, 7.5), (-7.6, 71.6, 7.5)], 9)), (-18.1, rnd([(-8.2, 59), (8.2, 59), (8.2, 72.2, 8.1), (-8.2, 72.2, 8.1)], 9)), (-16.1, rnd([(-8.2, 59), (8.2, 59), (8.2, 72.2, 8.1), (-8.2, 72.2, 8.1)], 9)), (-15.6, rnd([(-7.6, 59.5), (7.6, 59.5), (7.6, 71.6, 7.5), (-7.6, 71.6, 7.5)], 9))]), turn(SIGHT, [(-20, 4.4), (-17.6, 3.3), (-14, 3.3)], 26))


def mag(P, m, top):
    """Smooth pressed sheet: the outline is the magazine, its edges are rounded, two grooves lean with the rear edge."""
    q = [(m[0][0], top, 1)] + m[1:-1] + [(m[-1][0], top, 1)]
    def groove(u0, u1, v1, s):
        c = lambda w, e: [Z1(u0 - w, 560), Z1(u0 + w, 560), Z1(u1 + w, v1 - w * .7) + (e,), Z1(u1, v1 + w * .5) + (e,), Z1(u1 - w, v1 - w * .7) + (e,)]
        return across([(s * x, rnd(c(w, e), 4)) for x, w, e in ((9.4, 8, .8), (10.1, 13, 1.6), (12.2, 24, 3))])
    P("mag_body", body(q, -11.4, 11.4, 2.8, 12, 4), body([(m[0][0] + 3, 6), (m[-1][0] - 3, 6), (m[-1][0] - 3, 30), (m[0][0] + 3, 30)], -7.4, 7.4, 0), *[groove(u0, u1, v1, s) for u0, u1, v1 in ((680, 655, 922), (922, 902, 834)) for s in (-1, 1)])


def front(P):
    """Middle band and its swivel, nose cap, front sight, barrel."""
    R = lambda X, o: (zx(X), whole(X, o, 22))
    P("bands", along([R(1227.5, .5), R(1228.6, 1.3), R(1249.4, 1.3), R(1250.5, .5)]))
    k = yy(FORE_B, 1240); P("bands", body([(zx(1229), k + 1), (zx(1250), k + 1), (zx(1249), k - 6, 2.4), (zx(1231), k - 6, 2.4)], -4.6, 4.6, .6)); P("screws", pin(zx(1240), k - 3, [(-6, 2), (-5.4, 2.6), (5.4, 2.6), (6, 2)], 12)); loop(P, "bands", zx(1236), k - 4.5, 19, 5)
    P("nose", along([R(1569, .1), R(1570, .6), R(1640, .6), R(1650, .2), R(1654, -1.4), R(1656, -4)])); P("nose", along([R(1590.5, .5), R(1591.5, 1.6), R(1631.5, 1.6), R(1632.5, .5)]))
    for u in (278, 414): z, y = N(u, 288); w = FORE_W(1600) + (1.2 if 285 < u < 415 else .4); P("screws", pin(z, y, [(-w - .8, 1.7), (-w - .4, 2.3), (w + .4, 2.3), (w + .8, 1.7)], 14))
    P("nose", body([N(286, 350), N(362, 350), N(358, 396) + (2.5,), N(342, 416) + (3,), N(302, 416) + (3,), N(288, 392) + (2.5,)], -4.2, 4.2, .7), pin(*N(326, 390), [(-6, 1.7), (6, 1.7)], 12))
    P("sight_f", along([(z, rnd([(-10.4 + k_, 34 + k_, 5), (10.4 - k_, 34 + k_, 5), (10.4 - k_, 55 - k_, 2.5), (-10.4 + k_, 55 - k_, 2.5)], 4)) for z, k_ in ((N(482, 0)[0], .8), (N(482, 0)[0] + .8, 0), (N(596, 0)[0] - .8, 0), (N(596, 0)[0], .8))]))
    for s in (-1, 1): P("sight_f", body([N(482, 240), N(598, 240), N(586, 176), N(581, 112) + (3.4,), N(562, 91) + (3.4,), N(502, 93) + (3.4,), N(484, 116) + (3.4,), N(481, 170)], *sorted((s * 7.6, s * 10.6)), .5, 4), pin(*N(530, 138), [(-14, 5.2), (14, 5.2)], 24))
    zf = N(536, 0)[0]; P("sight_f", body([(zf - 8, 53), (zf + 8, 53), (zf + 6.4, 58, 1), (zf - 6.4, 58, 1)], -4.4, 4.4, .5)); P("sight_f", body([(zf - 4.6, 56), (zf + 4.6, 56), (zf + 3.6, SIGHT), (zf - 3.0, SIGHT)], -.85, .85, .12))
    P("barrel", turn(BORE, [(zx(1640), 7.4), (N(604, 0)[0], 7.4), (N(606, 0)[0], 7.1), (764.4, 7.1), (766, 6.6), (766.5, 5.6)], 34), turn(BORE, [(730, 3.85), (765.6, 3.85), (768, 5)], 24))
    for s in (-1, 1): P("barrel", body([(N(617, 0)[0], 40.8), (N(650, 0)[0], 40.8), (N(648, 0)[0], 46.8, .8), (N(619, 0)[0], 46.8, .8)], *sorted((s * 5, s * 9.4)), .5))


def front_no5(P):
    """No.5: steel tip of the short forestock, bare barrel, front sight in one with the flash hider, bayonet lug."""
    R = lambda X, o: (zx(c5(X, 0)[0]), whole(c5(X, 0)[0], o, 22)); g = lambda X: c5(X, 0)[0]
    P("bands", along([R(580.5, .5), R(579.4, 1.4), R(558.6, 1.4), R(557.5, .5)])); X = g(569); k = yy(FORE_B, X); P("bands", body([(zx(X) - 6, k + 1), (zx(X) + 6, k + 1), (zx(X) + 5, k - 6, 2.4), (zx(X) - 5, k - 6, 2.4)], -4.6, 4.6, .6)); P("screws", pin(zx(X), k - 3, [(-6, 2), (-5.4, 2.6), (5.4, 2.6), (6, 2)], 12)); loop(P, "bands", zx(X) - 2, k - 4.5, 19, 5)
    q = lambda X, o: (zx(g(X)), SH.inset(ccw(under(yy(SPLIT, g(X)), yy(FORE_B, g(X)), FORE_W(g(X)), 26)), -o)); ch = [turn(BORE, [(zx(1000), 7.9), (zx(1400), 7.9)], 22), body([(zx(1000), BORE), (zx(1400), BORE), (zx(1400), 80), (zx(1000), 80)], -7.9, 7.9, 0)]
    P("nose", along([q(414, .1), q(413, .7), q(379, .7), q(372, .2), q(368.5, -1.2), q(366.8, -3.2)]), *ch)
    P("barrel", turn(BORE, [(zx(g(700)), 7.8), (zx(g(420)), 7.6), (zx(g(230)), 6.7), (zx(g(208)), 6.7)], 34))
    z = lambda X: 657 - X * .5502; P("sight_f", turn(BORE, [(z(216), 7.6), (z(215), 8.6), (z(178), 8.8), (z(176), 9.4), (z(134), 9.4), (z(129), 7.6), (z(127), 7.0)], 34))
    P("flash_hider", turn(BORE, [(z(129), 6.9), (z(116), 6.8), (z(100), 7.4), (z(80), 8.6), (z(60), 9.9), (z(50), 10.5), (z(48.4), 10.4), (z(48), 9.9)], 36), turn(BORE, [(z(112), 4.2), (z(100), 4.6), (z(80), 6.6), (z(58), 8.6), (z(46), 9.4)], 30))
    P("sight_f", body([F5(215, 64), F5(172, 64), F5(176, 50) + (3,), F5(178, 46), F5(216, 46)], -7.6, 7.6, .8))
    for s in (-1, 1): P("sight_f", body([F5(214, 60), F5(178, 60), F5(179, 20) + (4,), F5(186, 7) + (4,), F5(204, 6) + (4,), F5(212, 21) + (4,)], *sorted((s * 7.4, s * 10.2)), .5, 4), pin(F5(196, 25)[0], 63, [(-14, 4.3), (14, 4.3)], 24))
    zf = z(196); P("sight_f", body([(zf - 7, 52), (zf + 7, 52), (zf + 5.4, 58, 1), (zf - 5.4, 58, 1)], -4.4, 4.4, .5)); P("sight_f", body([(zf - 4.2, 56), (zf + 4.2, 56), (zf + 3.2, SIGHT), (zf - 2.8, SIGHT)], -.8, .8, .12))
    P("sight_f", body([F5(208, 78), F5(189, 78), F5(189, 96) + (1.5,), F5(186, 100) + (2,), F5(186, 112) + (2.5,), F5(211, 112) + (2.5,), F5(211, 100) + (2,), F5(208, 96) + (1.5,)], -5.2, 5.2, .7), *[body([F5(212, 101), F5(185, 101), F5(185, 97), F5(212, 97)], *sorted((s * 3.6, s * 8)), 0) for s in (-1, 1)])


def grooves(X0=930, X1=1262):
    """Four long cooling grooves at each side of the rear handguard (Savage and Long Branch made it so; the (T) of the photo has them)."""
    C = []
    for Y in (131, 138, 145, 152):
        for s in (-1, 1):
            R = []
            for u in np.linspace(X0 + (152 - Y) * .4, X1, 7):
                X = cT(u, 0)[0]; y = FT(u, Y + (u - X0) * .006)[1]; ys, yt, w = yy(SPLIT, X) + .2, yy(HG_T, X), FORE_W(X) - .15; f = min(max((y - ys) / (yt - ys), 0), .97); x = w * (1 - f ** 2.25) ** (1 / 2.25); R.append((zx(X), [(s * (x - 1.5), y - .5), (s * 40, y - .75), (s * 40, y + .75), (s * (x - 1.5), y + .5)]))
            C.append(along(R))
    return C


def sniper(P):
    """No.4 (T): No.32 telescope on its bracket at the left, cheek rest. The rear end stands 23 mm further forward than on the photo: the game's eye comes to z = -61."""
    A, x = 81.5, -3.0; Zt = lambda X: (X - 648.7) * .5948; z = lambda X: Zt(X) if X > 735 else 51.3 - (51.3 - Zt(X)) * .79; mm = lambda a, b: (b - a) * .5948 / 2
    t = lambda q, n=36, name="scope", *cut: P(name, along([(z(X), circ(x, A, r, n)) for X, r in q]), *cut); c = lambda X0, X1, r0, r1: along([(z(X0), circ(x, A, r0, 30)), (z(X1), circ(x, A, r1, 30))])
    t([(541, 16.6), (543, 17.8), (546, 18.1), (606, 18.1), (612, 17.6), (613, 17.0), (640, 14.8), (668, 13.1), (720, 12.9), (948, 12.9), (949, 13.7), (1030, 13.7), (1033, 13.2)], 40, "scope", c(538, 556, 15.2, 14.6), c(1012, 1036, 11.6, 12.2))
    t([(553, 15.4), (554.5, 15.4)], 30, "lens"); t([(1013, 12), (1014.5, 12)], 26, "lens")
    for k in range(5): t([(556 + k * 9, 18.05), (557 + k * 9, 18.5), (561 + k * 9, 18.5), (562 + k * 9, 18.05)])
    # turrets: elevation on top, windage at the left
    a, b = z(846), z(895); P("scope", body([(a, A - 14.4, 3), (b, A - 14.4, 3), (b, A + 17, 1.5), (a, A + 17, 1.5)], x - 15.6, x + 14.4, .9)); m = (a + b) / 2
    up = lambda q, n: "loft([%s])" % ",".join(rg(y, circ(m, x, r, n)) for y, r in q)                                      # upright drum: rings lie in (z, x)
    P("scope", up([(A + 16, 10.6), (A + 18.4, 10.6), (A + 18.8, 9.4), (A + 25.2, 9.4), (A + 25.6, 11.8), (A + 28.4, 11.8), (A + 29, 11.2)], 28)); P("scope", pin(m, A, [(x - 27.6, 11.2), (x - 27, 11.8), (x - 24.2, 11.8), (x - 23.8, 9.4), (x - 18, 9.4), (x - 17.6, 10.6), (x - 15, 10.6)], 28))
    P("scope", pin(m, A + 2, [(x + 14, 3.4), (x + 18.4, 3.4), (x + 19, 2.8)], 14))
    # rings, bracket, thumb screws
    for u0, u1 in ((676, 708), (788, 836)):
        t([(u0, 14.6), (u0 + 1.4, 15.6), (u1 - 1.4, 15.6), (u1, 14.6)], 34, "scope_mount"); w = (z(u0) + z(u1)) / 2; P("scope_mount", body([(w - 6, A - 2.2, .8), (w + 6, A - 2.2, .8), (w + 6, A + 2.2, .8), (w - 6, A + 2.2, .8)], x - 19.4, x + 19.4, .5))
        for s in (-1, 1): P("screws", pin(w, A, [(x + s * 19, 2.2), (x + s * 20, 2.2), (x + s * 20.4, 1.7)][::s], 12))
    ga, gb = 14., 104.
    P("scope_mount", body([(ga - 11, 41, 4), (ga + 11, 41, 4), (ga + 14, 56, 5), (ga + 26, 62.5, 5), (gb - 26, 62.5, 5), (gb - 14, 56, 5), (gb - 11, 41, 4), (gb + 11, 41, 4), (gb + 12, 58, 4), (gb + 6, A - 8, 3), (gb - 16, A - 8, 3), (gb - 24, 69, 3), (ga + 34, 69, 3), (ga + 26, A - 8, 3), (ga + 6, A - 8, 3), (ga - 8, 60, 6)], -22.6, -15.4, .9))
    for w in (ga, gb): P("scope_mount", pin(w, 48.5, [(-34, 8.6), (-33.4, 9.4), (-28.4, 9.4), (-27.8, 8.4), (-26, 6.2), (-21, 6.2)], 26), body([(w - 6, 48), (w + 6, 48), (w + 6, 49), (w - 6, 49)], -35, -33, 0)); P("scope_mount", body([(w - 12, 40.5, 3), (w + 12, 40.5, 3), (w + 12, 56, 3), (w - 12, 56, 3)], -18, -16.2, .4))
    # cheek rest: a block of its own on the comb
    ct = via(cT, [(156, 246), (160, 232), (175, 214), (200, 206), (300, 201), (400, 197), (425, 199), (440, 206), (453, 217)]); hw = curve([(cT(X, 0)[0], w) for X, w in ((156, 12), (165, 15), (200, 17), (330, 17.2), (410, 15.6), (440, 12.6), (453, 9))])
    P("cheek", along([(zx(cT(X, 0)[0]), egg(yy(ct, cT(X, 0)[0]), yy(BUTT_T, cT(X, 0)[0]) - 9, hw(cT(X, 0)[0]), 30, 2.7)) for X in (156.5, 158, 161, 166, 175, 188, 205, 250, 300, 350, 395, 415, 430, 441, 448, 452)]))
    for X in (205, 330): X = cT(X, 0)[0]; P("screws", "loft([%s])" % ",".join(rg(y, circ(zx(X), 0, r, 14)) for y, r in ((yy(ct, X) - 3, 3.4), (yy(ct, X) + .1, 3.4), (yy(ct, X) + .25, 2.8))))


def action_smle(P, race, feed):
    """SMLE Mk III: round-backed receiver, charger bridge as an arch, low right wall, long safety at the left, tangent sight on the barrel."""
    r0 = -26.6; w = 57.4
    P("receiver", body([(r0, 17), (138, 17), (138, 38.4), (r0, 38.4)], -16.2, 16.2, .5), race, feed)
    P("receiver", along([(r0, over(56, 36, 15.6, 22)), (r0 + 1.2, over(57.6, 36, 16.6, 22)), (12.4, over(57.6, 36, 16.6, 22)), (14.2, over(55.6, 36, 15.4, 22))]), race)
    P("receiver", body([(-46, 31), (r0 + 2, 31), (r0 + 2, 47, 1), (-46, 45.5, 2)], -13.2, 13.2, .8), race)
    P("receiver", body([(r0 + .4, 36), (121, 36), (121, w, 1.5), SL(1160, 481) + (4,), SL(1172, 488) + (6,), SL(1184, 490.5) + (6,), SL(1197, 488) + (6,), SL(1206, 480) + (4,), (r0 + .4, w)], -16.5, -8.7, 1.4, 3, 2))
    P("receiver", body([(12, 36), (121, 36), (121, 46.4, 1.2), (12, 46.4, 1.2)], 8.8, 16.4, .7)); P("receiver", body([(24, 31.5, 2), (52, 31.5, 2), (52, 41, 1), (24, 41, 1)], 14, 25.4, .7)); P("receiver", body([(94, 40), (108, 40), (108, 57.4, 1.4), (103, 59, 1.4), (94, 58.4, 1.6)], 8.4, 16.8, .8))
    P("receiver", along([(26.6, SH.inset(ccw(over(62.2, 34, 18.2, 26, 2.6)), .8)), (27.4, over(62.2, 34, 18.2, 26, 2.6)), (42.2, over(62.2, 34, 18.2, 26, 2.6)), (43, SH.inset(ccw(over(62.2, 34, 18.2, 26, 2.6)), .8))]), turn(BORE, [(0, 12.6), (70, 12.6)], 28), body([(20, 30), (50, 30), (50, 43), (20, 43)], -12.6, 12.6, 0), body([(20, 54), (50, 54), (50, 70), (20, 70)], -6.6, 6.6, 0))
    P("receiver", body([SL(1206, 489) + (1,), SL(1243, 489) + (1,), SL(1244, 480) + (2,), SL(1233, 466) + (2,), SL(1211, 466) + (2,), SL(1205, 480) + (2,)], -19.4, -16, .7)); P("screws", pin(*SL(1225, 497), [(-17.4, 2.2), (-17, 2.9), (-14, 2.9)], 14))
    P("receiver", along([(118, circ(0, BORE, 15.6, 34, .5, 14.4)), (119, circ(0, BORE, 16.6, 34, .5, 15.4)), (136.6, circ(0, BORE, 16.6, 34, .5, 15.4)), (137.6, circ(0, BORE, 15.6, 34, .5, 14.4))])); P("receiver", turn(BORE, [(137, 13), (150, 13)], 30))
    # safety and its spring
    P("safety", body([SL(1306, 498) + (2.4,), SL(1318, 483) + (2.4,), SL(1326, 482) + (2,), SL(1329, 494) + (3,), SL(1337, 505) + (2,), SL(1326, 508) + (2,), SL(1316, 503) + (2,)], -23, -18.4, .7)); P("safety", body([SL(1264, 504.5) + (1,), SL(1342, 505.5), SL(1342, 515), SL(1264, 514) + (1,)], -19.2, -15.6, .5))
    P("safety", pin(*SL(1342, 511), [(-22.6, 4.4), (-21.8, 5.4), (-16, 5.4)], 20)); P("safety", body([SL(1336, 512), SL(1348, 512), SL(1345, 548) + (4,), SL(1332, 548) + (4,)], -23, -18.8, .6)); P("screws", pin(*SL(1336, 543), [(-24.6, 3.4), (-24, 4.4), (-19, 4.4)], 18), body([(SL(1336, 0)[0] - 5, SL(1336, 543)[1] - .5), (SL(1336, 0)[0] + 5, SL(1336, 543)[1] - .5), (SL(1336, 0)[0] + 5, SL(1336, 543)[1] + .5), (SL(1336, 0)[0] - 5, SL(1336, 543)[1] + .5)], -26, -24, 0))
    if DL: return
    # tangent sight: protector straddling the handguard, bed, leaf, notch
    g = lambda X: cS(X, 0)[0]; X = g(1032); w_ = FORE_W(X); z0, z1 = FS(1014, 0)[0], FS(1051, 0)[0]
    R = lambda z, o: (z, SH.inset(ccw(over(yy(HG_T, g(1020)), FS(0, 121.5)[1], w_, 24)), -o)); P("sight_r", along([R(z0, .3), R(z0 + .8, 1.1), R(z1 - .8, 1.1), R(z1, .3)]))
    for s in (-1, 1): P("sight_r", body([(z0 + .6, 50), (z1 - 1.4, 50), FS(1046, 95), FS(1041, 77) + (6,), FS(1034, 68) + (5,), FS(1021, 68) + (5,), FS(1014.6, 77) + (5,)], *sorted((s * 12, s * 15.4)), .7, 4, 2), pin(*FS(1027.5, 80), [(s * 14.7, 5.6), (s * 17, 5.6)][::s], 24))
    P("sight_r", body([FS(1050, 112), FS(1176, 112), FS(1172, 96) + (2,), FS(1150, 93.5) + (8,), FS(1125, 90.5) + (20,), FS(1085, 96.5) + (20,), FS(1056, 102)], -9.4, 9.4, .7, 5))
    P("sight_r", body([(262, 57.6), (331, 57.2), (331, 59.4, 1), (262, 60.6, .6)], -6.6, 6.6, .4), body([(272, 50), (322, 50), (322, 70), (272, 70)], -2.4, 2.4, 0)); P("sight_r", body([(290, 57.2, 1), (303, 57.2, 1), (303, 60.6, 1), (290, 60.6, 1)], -9.8, 9.8, .6), *[body([(290 + k, 40), (291 + k, 40), (291 + k, 80), (290 + k, 80)], *sorted((s * 9, s * 12)), 0) for k in (2, 4.4, 6.8, 9.2) for s in (-1, 1)])
    P("sight_r", body([(257, 57.4), (262.4, 57.4), (262.4, SIGHT, .7), (257, SIGHT, .7)], -8.8, 8.8, .5), turn(SIGHT - 1.5, [(250, 1.7), (270, 1.7)], 16), body([(250, SIGHT - 1.5), (270, SIGHT - 1.5), (270, 70), (250, 70)], -1.7, 1.7, 0))
    for s in (-1, 1): P("sight_r", body([FS(1147, 101), FS(1174, 101), FS(1167, 87) + (3,), FS(1161, 82.5) + (4,), FS(1155, 86) + (3,)], *sorted((s * 9.2, s * 12)), .5)); P("screws", pin(*FS(1160, 92), [(s * 11.6, 3), (s * 13, 3), (s * 13.4, 2.4)][::s], 14))


def cock_smle(P):
    b, t = FS(0, 137)[1], FS(0, 112.5)[1]; P("cock_piece", body([(-62.6, b, 1), (-48.8, b, 1.6), (-48.8, t, 1.2), (-62.6, t, 1.2)], -7.2, 7.2, .8, 3, 2)); P("cock_piece", turn(BORE - .4, [(-67.6, 5), (-67.2, 7.6), (-66, 9.2), (-63.4, 9.2), (-62.6, 8), (-62, 7)], 28))


def mag_smle(P, m, top):
    q = [(m[0][0], top, 1), FS(668, 196), FS(657, 276) + (9.5,), FS(800, 234) + (10,), (FS(802.4, 0)[0], top, 1)]
    P("mag_body", body(q, -11.6, 11.6, 1.6, 10, 2), body([(m[0][0] + 3, 6), (m[-1][0] - 8, 6), (m[-1][0] - 8, 30), (m[0][0] + 3, 30)], -7.4, 7.4, 0))
    P("mag_body", body([FS(660.4, 243) + (.6,), FS(655.8, 278.2) + (10,), FS(801.4, 235.5) + (10.6,), FS(802, 217) + (.6,), FS(797.6, 217), FS(796.6, 231.6) + (8.4,), FS(661.6, 271.2) + (7.6,), FS(665, 243)], -12.4, 12.4, .5, 8))
    for a, b, y in ((694, 684.5, 262.5), (752, 747.5, 243.5)):
        for d in (0, 6.4): P("mag_body", body([FS(a + d - 1.3, 180), FS(a + d + 1.3, 180), FS(b + d + 1.3, y - d * .3), FS(b + d - 1.3, y - d * .3)], -12.3, 12.3, .5))


def front_smle(P):
    """SMLE: middle band, volley sight, and the nose cap that closes the stock at the muzzle, with ears, bayonet lug and boss."""
    g = lambda X: cS(X, 0)[0]; R = lambda X, o: (zx(g(X)), whole(g(X), o, 22)); X = g(1356)
    P("bands", along([R(1346, .4), R(1347, 1.4), R(1366, 1.4), R(1367.5, .4)])); k = yy(FORE_B, X); P("bands", body([(zx(X) - 6, k + 1), (zx(X) + 6, k + 1), (zx(X) + 5, k - 6, 2.4), (zx(X) - 5, k - 6, 2.4)], -4.6, 4.6, .6)); loop(P, "bands", zx(X) - 1, k - 4.5, 12, 13)
    # volley sight dial at the left, stud at the right
    z, y = SL(681, 524); w = FORE_W(X) + .1; P("plates", body([(z - 15, y - 9, 6), (z + 15, y - 9, 6), (z + 15, y + 9, 6), (z - 15, y + 9, 6)], -w - 1.4, -w + 4, .4)); P("plates", pin(z, y, [(-w - 3, 8.4), (-w - 2.4, 9), (-w, 9)], 28)); P("plates", body([(z + 3, y - 2, 1), (z + 3, y + 2, 1), (z - 32, y + 4.6, 1.6), (z - 32, y + .8, 1.6)], -w - 4.2, -w - 2.6, .4)); P("screws", pin(z, y, [(-w - 5.4, 2.4), (-w - 5, 3.2), (-w - 2, 3.2)], 14)); P("screws", pin(*FS(1234, 140), [(14, 3.6), (w + .5, 3.6), (w + .9, 3)], 16))
    # nose cap
    lo = lambda X, o, t=143.: (zx(g(X)), SH.inset(ccw(under(FS(0, t)[1], yy(FORE_B, g(X)) + (0 if X < 1700 else 1.2), FORE_W(g(X)), 26)), -o))
    P("nose", along([lo(1649, -.6), lo(1650.5, .7), lo(1700, .7), lo(1789, .7)]))
    full = lambda X, o, t=104.: (zx(g(X)), SH.inset(ccw(egg(FS(0, t)[1], FS(0, 164.5)[1], 16.2, 40, 2.9)), -o)); win = body([FS(1803, 142) + (6,), FS(1803, 107.5) + (5,), FS(1826, 107.5) + (5,), FS(1826, 142) + (6,)], -30, 30, 0, 5)
    P("nose", along([full(1785, .3), full(1786, .9), full(1829, .9), full(1830, -.1), full(1840, -.5, 107), full(1844, -2.4, 109), full(1846, -5.5, 111)]), win, turn(BORE, [(zx(g(1780)), 8.2), (zx(g(1850)), 8.2)], 26))
    P("nose", body([FS(1761, 119), FS(1788, 119), FS(1788, 104.5), FS(1764, 104.5) + (1,)], -9, 9, .6)); P("nose", turn(FS(0, 153)[1], [(zx(g(1838)), 6.9), (zx(g(1857.6)), 6.9), (zx(g(1859)), 6.4), (zx(g(1859.6)), 5.4)], 28), turn(FS(0, 153)[1], [(zx(g(1856)), 2.6), (zx(g(1862)), 2.6)], 14))
    P("barrel", turn(BORE, [(zx(g(1755)), 7.6), (zx(g(1845.4)), 7.6), (zx(g(1847)), 6.6)], 32), turn(BORE, [(735, 3.85), (762, 3.85), (765, 5)], 22)); z, y = FS(1795, 137); P("screws", pin(z, y, [(-17.8, 2), (-17.2, 2.8), (17.2, 2.8), (17.8, 2)], 16))
    for s in (-1, 1): P("sight_f", body([FS(1790, 108), FS(1828, 108), FS(1827, 86) + (5,), FS(1821, 74.5) + (5,), FS(1803, 74.5) + (5,), FS(1796.5, 83) + (4,), FS(1795, 100) + (3,)], *sorted((s * 7.6, s * 11)), 1.1, 4, 2))
    zf = FS(1812, 0)[0]; P("sight_f", body([(zf - 9, 53), (zf + 9, 53), (zf + 7, 57.6, 1), (zf - 7, 57.6, 1)], -7.4, 7.4, .5)); P("sight_f", body([(zf - 4.6, 56), (zf + 4.6, 56), (zf + 3.6, SIGHT), (zf - 3, SIGHT)], -1.1, 1.1, .12))
    P("nose", body([FS(1690, 158), FS(1714, 158), FS(1713, 167) + (2,), FS(1692, 167) + (2,)], -9.6, 9.6, .8)); P("nose", body([FS(1689, 166), FS(1711, 166), FS(1711, 184) + (1.6,), FS(1687, 185) + (1.6,), FS(1687, 175) + (1,)], -7, 7, .7), *[body([FS(1680, 173), FS(1720, 173), FS(1720, 169), FS(1680, 169)], *sorted((s * 5, s * 10)), 0) for s in (-1, 1)])
    P("nose", body([FS(1650, 160), FS(1668, 160), FS(1667, 172) + (3,), FS(1661, 177) + (3,), FS(1654, 176) + (3,)], -5, 5, .7)); P("nose", pin(*FS(1676, 165), [(-7, 2.4), (-6.4, 3), (6.4, 3), (7, 2.4)], 14)); loop(P, "nose", *FS(1659, 172), 8, 17, 11.)


# ------------------------------------------------------------------ De Lisle: lengths from De_Lisle_Rifle.jpg (right side, 0.521 mm to the pixel, taken from a little above), heights from Evers_De_Lisle_carbine.PNG (1.064)
TC, TR = 39.8, 25.4                                                                      # the silencer: two inches thick, the barrel lies a little above its middle
DB = curve([(-45, -9.6), (-10, -8.4), (20, -5), (50, -1.6), (90, 2), (112, 2.6), (145, 2.8)]); DW = curve([(-45, 22.2), (-10, 23.8), (40, 24.4), (90, 25.4), (112, 26.2), (145, 26.4)]); DT = curve([(-45, 41.2), (84, 41.4), (92, 43), (102, 48), (107, 49.6), (145, 49.6)])
KB = curve([(137, 3), (165, 1.2), (190, .2), (230, -.1), (290, 2.5), (335, 6.4), (348, 9), (354, 12.4), (357.5, 17.4)]); KT = curve([(137, 22.5), (165, 27.4), (195, 31.6), (230, 29.6), (290, 23.8), (340, 20.8), (357.5, 19.6)]); KW = curve([(137, 26.8), (165, 28.6), (190, 29.2), (230, 29), (290, 28), (335, 26.6), (347, 23.6), (354, 18), (357.5, 9)])


def wood_delisle(P, back):
    """The block along the action, its steel band, the fore-end that holds the silencer."""
    P("wood_forend", along([(z, under(DT(z), DB(z), DW(z), 28)) for z in (-39.5, -30, -10, 10, 30, 50, 70, 84, 90, 96, 102, 107, 120, 137)]), body([(-41, 16), (140, 16), (140, 80), (-41, 80)], -17.9, 17.9, 0), body([(11, -30), (61, -30), (61, 30), (11, 30)], -8.4, 8.4, 0), back)
    P("wood_hguard", along([(z, under(KT(z), KB(z), KW(z), 30, 2.15)) for z in (137.6, 139, 150, 165, 180, 195, 212, 230, 250, 270, 290, 312, 330, 340, 347, 351, 354, 356, 357.2)]))
    b = lambda z, o: (z, SH.inset(ccw(under(38., DB(z), DW(z), 28)), -o))
    P("band", along([b(112, .4), b(112.8, 1.4), b(136.6, 1.4), b(137.6, .5)]), across([(k_, [(109, 45), (109, 30), (114, 36.6), (119, 40.2), (124, 40.2), (141, 24), (141, 45)]) for k_ in (-40, 40)]), body([(108, 14), (141, 14), (141, 60), (108, 60)], -20, 20, 0))
    P("screws", pin(121.6, 28, [(-29, 2.6), (-28.4, 3.4), (28.4, 3.4), (29, 2.6)], 18), *[body([(116, 27.5), (127, 27.5), (127, 28.5), (116, 28.5)], *sorted((s * 28.3, s * 31)), 0) for s in (-1, 1)])
    P("plates", body([(8.6, 6), (112, 6), (112, -.6, 1), (66, -5.4, 2), (62, -8.6, 1.5), (8.6, -10.4, 1.5)], -12.6, 12.6, 1.2)); P("plates", body([(106, 4), (114, 4), (113.4, -8, 3.6), (106.6, -8, 3.6)], -3.2, 3.2, .6), pin(110, -4.6, [(-6, 1.8), (6, 1.8)], 12)); P("core", body([(60, 20), (140, 20), (140, 36), (60, 36)], -12, 12, 0))


def mag_delisle(P, m, top):
    """The Colt's magazine for eleven rounds, as in the photo and on the game's own."""
    P("mag_body", body([(5.6, -62), (44.6, -63.2), (57.4, 9), (18, 9)], -6.9, 6.9, 2.4, 3, 3), *[pin(20.6 + i * 2.2, -48 + i * 12.6, sorted([(s * 6.4, 1.3), (s * 9, 1.3)]), 10) for i in range(4) for s in (-1, 1)])
    P("mag_body", body([(3.6, -61.2, 1), (47, -62.6, 1), (49.8, -64.4, 1.2), (47, -66.8, 1), (5.4, -66, 1)], -7.7, 7.7, .6))


def front_delisle(P):
    """Silencer, tangent sight on it, front sight, swivel."""
    P("receiver", turn(BORE, [(104, 17.2), (105, 17.9), (128, 17.9), (131, 17)], 44))
    P("suppressor", turn(TC, [(128.6, 22), (129.8, 24.6), (131.4, TR), (503, TR), (503.6, TR - .5), (504.6, TR - .5), (505.2, TR), (541, TR), (546, TR - .9), (549.6, TR - 2.8), (552.4, TR - 6), (554, TR - 10)], 64), turn(BORE, [(545, 6.4), (560, 7.2)], 28)); P("core", turn(BORE, [(547, 6.6), (548, 6.6)], 24))
    # tangent sight
    P("sight_r", body([(204.6, 62), (290.6, 62), (290.6, 65.8, 1), (284, 67.4, 1.5), (279, 70, 3), (267, 70, 3), (262, 68.6), (214, 68.2), (211, 66.8), (206, 66.6, 1)], -7.2, 7.2, .6), body([(214, 67.0), (262, 67.0), (262, 90), (214, 90)], -5.4, 5.4, 0))
    for s in (-1, 1): P("sight_r", body([(264, 64), (285, 64), (281, 70.4, 2), (278, 73.6, 3), (271, 73.6, 3), (267.4, 70, 2)], *sorted((s * 5.6, s * 8.2)), .5, 4)); P("screws", pin(274.4, 69.4, sorted([(s * 8, 2.4), (s * 9.1, 2.4), (s * 9.5, 1.8)]), 14))
    P("sight_r", body([(205.4, 68.6), (272, 69.0), (277, 67.6), (277, 70.6, 1), (272, 71.4), (205.4, 71.2)], -5.1, 5.1, .35))
    P("sight_r", body([(202.6, 68), (206.4, 68), (206.0, 71), (204.6, SIGHT, .5), (201.4, SIGHT, .5), (202.0, 72)], -7.8, 7.8, .3), turn(SIGHT - 1.9, [(195, 1.7), (212, 1.7)], 20), body([(195, SIGHT - 1.9), (212, SIGHT - 1.9), (212, 90), (195, 90)], -1.7, 1.7, 0))
    P("sight_r", body([(225.6, 67.2, 1), (236.6, 67.2, 1), (236.6, 73.0, 1), (225.6, 73.0, 1)], -8.4, 8.4, .5))
    for s in (-1, 1): P("sight_r", pin(231, 70.4, sorted([(s * 8, 5.0), (s * 8.6, 5.4), (s * 11.4, 5.4), (s * 12, 4.8)]), 24))
    # front sight: ramp, blade
    P("sight_f", body([(499.6, 60), (546, 60), (545, 66.6, 1), (502, 66.6, 1)], -5.6, 5.6, .7)); P("sight_f", body([(502, 65.6), (545, 65.6), (543.6, 71.6, 1.5), (518, 71.6, 2)], -2.6, 2.6, .5)); P("sight_f", body([(519, 70), (542.6, 70), (541.4, SIGHT, .8), (524, SIGHT, .4)], -1.05, 1.05, .15))
    # swivel below the front end
    z, y = 456., TC - TR; P("band", body([(z - 7, y + 2), (z + 7, y + 2), (z + 5, y - 5, 2), (z - 5, y - 5, 2)], -3.4, 3.4, .6)); loop(P, "band", z, y - 3.4, 8, 12, 15.)


def world_delisle(P, level, n):
    k = (12, 7, 4, 3)[level]; m = (22, 12, 7, 5)[level]
    P("wood_forend", along([(z, under(DT(z), DB(z), DW(z), k)) for z in ((-39.5, 20, 84, 106, 138) if level < 2 else (-39.5, 138))])); P("wood_hguard", along([(z, under(KT(z), KB(z), KW(z), k, 2.15)) for z in ((137, 165, 195, 240, 300, 340, 354) if level == 0 else (137, 195, 300, 352) if level == 1 else (137, 210, 350))]))
    P("suppressor", turn(TC, [(129, 24), (131, TR), (541, TR), (549, TR - 2.6), (554, TR - 9)] if level == 0 else [(129, TR), (545, TR), (554, TR - 8)] if level == 1 else [(129, TR), (553, TR)], m), *([turn(BORE, [(545, 6.6), (560, 6.6)], 10)] if level == 0 else []))
    if level < 2:
        b = lambda z: (z, SH.inset(ccw(under(37., DB(z), DW(z), k)), -1.3)); P("band", along([b(112.4), b(137.2)])); P("receiver", turn(BORE, [(104, 17.6), (131, 17.6)], (18, 9)[level])); P("plates", body([(8.6, 6), (112, 6), (112, -.6), (62, -8), (8.6, -10.4)], -12.4, 12.4, 0))
        P("sight_r", body([(204.6, 62), (290.6, 62), (290.6, 66), (278, 73), (268, 73), (262, 71), (210, 71), (206, 67)], -6.8, 6.8, 0)); P("sight_r", body([(202, 68), (206, 68), (205, SIGHT), (201.6, SIGHT)], -7.6, 7.6, 0)); P("sight_f", body([(500, 60), (546, 60), (542, SIGHT), (524, SIGHT), (502, 66.6)], -2.4, 2.4, 0))
    elif level == 2: P("sight_r", body([(203, 62), (290, 62), (276, 74), (203, 76)], -6.6, 6.6, 0)); P("sight_f", body([(500, 60), (546, 60), (542, 76), (522, 76)], -2.4, 2.4, 0))
    if level == 0: P("sight_r", pin(231, 70.4, [(-12, 5.2), (12, 5.2)], 10)); loop(P, "band", 456., TC - TR - 3.4, 8, 12, 15.)


def script():
    P = Script()
    # --- butt and its plate
    S = [BX0, BX0 + 4] + [q for q in (90, 130, 170, 210, 249, 290, 325, 355)] + [q + STEP for q in (378, 390, 395, 398.5, 402, 406, 412, 420)] + [q for q in (432, 445, 459, 472, 486, 500, 514, 530, 545) if q > 422 + STEP]
    P("wood_butt", along([(zx(X), egg(yy(BUTT_T, X), yy(BUTT_B, X), BUTT_W(X), 40, 2.5 if X < 380 else 2.2, .16 if X < 380 else .06)) for X in S]))
    if VAR in ("no4", "no4t"):
        e = lambda X, k: (zx(X), egg(yy(BUTT_T, 52) - k, yy(BUTT_B, 52) + k, BUTT_W(52) - k, 40, 2.5, .16))
        P("butt_plate", along([e(40.5, 4), e(41.2, 1.6), e(42.6, .2), e(46, -.25), e(52.6, -.25)]))
        for v in (243, 385): P("butt_plate", turn(T(52, v)[1], [(zx(39.6), 3.2), (zx(41), 4.2), (zx(43), 4.2)], 14))
    else:
        e = lambda z, k, dy=0.: (z, egg(yy(BUTT_T, BX0) - k, yy(BUTT_B, BX0) + k, BUTT_W(BX0) - k, 40, 2.5, .16)); z0 = zx(BX0)
        if VAR == "no5": P("pad", along([e(z0 - 23.5, 6), e(z0 - 22.6, 2.2), e(z0 - 20, .1), e(z0 - 15.5, -.9), e(z0 - 14.6, -.3), e(z0 - 13.8, -1.4), e(z0 - 8, -1.6), e(z0 - 7.2, -.8), e(z0 - 6.4, -1.9), e(z0 + 1.2, -1.9), e(z0 + 1.8, -.9)]))
        else: P("butt_plate" if DL else "brass_plate", along([e(z0 - 4.6, 3), e(z0 - 4, .8), e(z0 - 2.6, -.1), e(z0 + .6, -.3)])); DL or P("brass_plate", pin(*FS(145, 281), [(18, 12.4), (22.4, 12.4), (22.9, 11.8)], 30))
    if VAR != "no5": loop(P, "swivel_b", zx(187), yy(BUTT_B, 180) - 3, 27, 7.5); q = [(X, yy(BUTT_B, X)) for X in (140, 192)]; P("swivel_b", body([T(140, 372), T(192, 352), T(193, 360), T(141, 382)] if VAR in ("no4", "no4t") else [(zx(140), q[0][1] + 3), (zx(192), q[1][1] + 3), (zx(192), q[1][1] - 3), (zx(140), q[0][1] - 3)], -7, 7, .6))
    # --- wrist socket: an oval sleeve cut off aslant
    st = curve([(500, 171), (512, 167.6), (549, 158.6), (565, 155)]); sb = curve([(500, 237.5), (527, 235.6), (559, 235), (575, 234.5)])
    a, b, c, d = T(512, 160), T(530, 245), T(549, 150), T(560.5, 245)
    P("wrist_band", along([(zx(X), egg(yy(st, X) + .9, yy(sb, X) - 1.2, 22.3, 40, 2.35)) for X in (500, 515, 530, 545, 560, 575)]),
      across([(-30, [a, b, (b[0] - 60, b[1]), (a[0] - 60, a[1] + 1)]), (30, [a, b, (b[0] - 60, b[1]), (a[0] - 60, a[1] + 1)])]), across([(-30, [c, d, (d[0] + 60, d[1]), (c[0] + 60, c[1] + 1)]), (30, [c, d, (d[0] + 60, d[1]), (c[0] + 60, c[1] + 1)])]))
    # --- forestock with the bed for the action, two handguards, the dark between them
    if DL: wood_delisle(P, across([(k_, [(c[0] - .8, c[1] + 12), (d[0] - .8, d[1] - 6), (d[0] - 40, d[1] - 6), (c[0] - 40, c[1] + 12)]) for k_ in (-30, 30)]))
    S = {"no5": [536, 546, 556, 575, 600, 630, 680, 730, 771.5, 787, 806, 840, 900, 970, 1040, 1120, 1190, c5(413, 0)[0] + 1],
         "smle": [536, 546, 556, 575, 600, 630, 680, 720, 737, 748, 759, 768, 778, 800, 840, 900, 970, 1040, 1120, 1200, 1250, 1300, 1400, 1500, 1600, cS(1789, 0)[0]]}.get(VAR, [536, 546, 556, 575, 600, 630, 680, 730, 771.5, 787, 806, 840, 900, 970, 1040, 1120, 1200, 1300, 1400, 1500, 1572])
    more = [turn(BORE, [(zx(1000), 8), (zx(1400), 8)], 22), body([(zx(1000), BORE), (zx(1400), BORE), (zx(1400), 80), (zx(1000), 80)], -8, 8, 0)] if VAR == "no5" else []
    if not DL: P("wood_forend", along([(zx(X), under(yy(FORE_T, X) - .2, yy(FORE_B, X), FORE_W(X), 26)) for X in S]),
      body([(-40, 16), (zx(812), 16), (zx(812), 80), (-40, 80)], -17.9, 17.9, 0), body([(MAG()[0][0] - .6, -30), (MAG()[-1][0] + .8, -30), (MAG()[-1][0] + .8, 30), (MAG()[0][0] - .6, 30)], -12.6, 12.6, 0),
      across([(k_, [(c[0] - .8, c[1] + 12), (d[0] - .8, d[1] - 6), (d[0] - 40, d[1] - 6), (c[0] - 40, c[1] + 12)]) for k_ in (-30, 30)]), *more)
    f = lambda X, k=0.: (zx(X), over(yy(HG_T, X) - k, yy(SPLIT, X) + .2, FORE_W(X) - .15 - k, 24))
    if DL: pass
    elif VAR in ("no4", "no4t"):
        P("wood_hguard", along([f(816.5, 2.6), f(818, 1.0), f(821, 0), f(860), f(930), f(1000), f(1080), f(1150), f(1210), f(1222, .3), f(1226, 1.6)]), *(grooves() if VAR == "no4t" else ()))
        P("wood_hguard", along([f(1251), f(1330), f(1410), f(1490), f(1572)]))
        P("core", body([(zx(812), 34), (zx(1600), 34), (zx(1600), 53), (zx(812), 53)], -11, 11, 0))
    elif VAR == "no5":
        g = lambda X: c5(X, 0)[0]; P("wood_hguard", along([f(816.5, 2.6), f(818, 1.0), f(821, 0), f(860), f(930), f(1000), f(1070), f(g(560)), f(g(550), 1), f(g(543), 3.5), f(g(539), 7)])); P("core", body([(zx(812), 34), (zx(1080), 34), (zx(1080), 53), (zx(812), 53)], -11, 11, 0))
    else:
        g = lambda X: cS(X, 0)[0]
        P("wood_hguard", along([f(g(856), 2.6), f(g(858), 1), f(g(863)), f(g(940)), f(g(1010)), f(g(1048)), f(g(1090)), f(g(1140)), f(g(1180)), f(g(1260)), f(g(1340)), f(g(1345), 1)])); P("wood_hguard", along([f(g(1369)), f(g(1500)), f(g(1640)), f(g(1750)), f(g(1757), 1.4), f(g(1763), 4.5)]))
        P("core", body([(zx(812), 34), (zx(1640), 34), (zx(1640), 51), (zx(812), 51)], -11, 11, 0))
    for s in ((-1, 1) if not SM else ()): P("plates", body([Z1(296, 486), Z1(352, 486) + (4,), Z1(384, 512) + (4,), Z1(384, 534) + (4,), Z1(352, 560) + (4,), Z1(300, 560)], *sorted((s * 14, s * 24.5)), .35)); P("plates", pin(*Z1(340, 524), [(s * 14, 3.1), (s * 24.8, 3.1), (s * 25.1, 2.6)][::s], 14))
    if not SM: P("hg_clip", body([(zx(856), 58), (zx(900), 58), (zx(898), 62.4, .6), (zx(858), 62.4, .6)], -8, 8, .4), *[body([(zx(X), 61.7), (zx(X + 2.6), 61.7), (zx(X + 2.6), 70), (zx(X), 70)], -9, 9, 0) for X in (864, 871, 878, 885)])
    race = turn(BORE, [(-60, 8.7), (138, 8.7)], 26); feed = body([(24, 8), (106, 8), (106, 44), (24, 44)], -9.6, 9.6, 0)
    (action_smle if SM else action)(P, race, feed)
    # --- bolt
    P("bolt_body", turn(BORE, [(-46, 8.3), (-45.4, 8.9), (-36, 8.9), (-35, 8), (111, 8), (111.6, 7.4)], 30))
    A = math.radians(38); u, v = np.array([math.cos(A), math.sin(A)]), np.array([-math.sin(A), math.cos(A)]); q = lambda k: [tuple(np.array([0, BORE]) + u * a_ + v * b_) for a_, b_ in ((6, -3 + k), (11.2 - k, -3 + k), (11.2 - k, 3 - k), (6, 3 - k))]
    P("bolt_body", along([(-12, q(.8)), (-11.2, q(0)), (104, q(0)), (104.8, q(.8))]))
    P("bolt_head", turn(BORE, [(111.4, 7), (112, 7.9), (130, 7.9), (131, 7.2)], 30), turn(BORE, [(128.6, 5.8), (134, 5.8)], 24)); P("bolt_head", body([(108, 41.5, 1), (131.5, 41.5, 1), (131.5, 47.5, 1), (108, 47.5, 1)], 5, 10.6, .5))
    H = [(4, -40.6, 42.6, 4.6, 5.4), (10, -40.7, 42, 4.4, 5.3), (16, -41, 40.3, 4.1, 5.0), (21, -41.3, 37.8, 3.9, 4.7), (25.5, -41.6, 34.6, 3.8, 4.4), (29.5, -41.9, 30.8, 3.9, 4.2), (33, -42, 26.8, 4.4, 4.4)]
    P("bolt_handle", across([(x, circ(z, y, rz, 18, .5, ry)) for x, z, y, ry, rz in H]))
    P("bolt_handle", across([(37.5 + 9.4 * math.sin(t), circ(-42, 22.5, max(9.4 * math.cos(t), 1.6), 24)) for t in [math.radians(-80 + 160 * k / 14) for k in range(15)]]), across([(43.5, circ(-42, 22.5, 1.5, 14)), (47.5, circ(-42, 22.5, 3.6, 14))]))
    if SM: cock_smle(P)
    c0, c1 = Z1(62, 382), Z1(168, 382); t, b = Z1(110, 325)[1], Z1(110, 440)[1]
    if not SM: P("cock_piece", body([(c0[0], b, 2.5), (c1[0], b, 1.5), (c1[0], t, 1.5), (c0[0], t, 2.5)], -5.4, 5.4, .9, 3, 2),
      *[body([(c0[0] + k, b - 2), (c0[0] + k + 1.5, b - 2), (c0[0] + k + 1.5, t + 2), (c0[0] + k, t + 2)], *sorted((s * 4.6, s * 7)), 0) for k in (3, 6.2, 9.4, 12.6) for s in (-1, 1)])
    P("cock_piece", turn(BORE, [(c1[0] - 1, 4.6), (-45, 4.6)], 24))
    # --- cartridge case thrown out, magazine, guard, trigger
    if DL: P("shell_brass", turn(40.5, [(128.5, 5.3), (128.8, 6.0), (130, 6.0), (130.4, 5.1), (131.4, 5.1), (132, 5.95), (151.2, 5.9), (151.4, 5.6)], 18), turn(40.5, [(136, 5.1), (156, 5.25)], 16))
    else: P("shell_brass", turn(40.5, [(128.5, 6.6), (130, 6.6), (130.6, 5.5), (131.6, 5.5), (132.4, 5.8), (170, 5.2), (174, 4.3), (184.5, 4.2)], 18), turn(40.5, [(172, 3.7), (190, 3.7)], 14))                                           # an empty case comes out after a shot (until 12-28 it was a whole cartridge)
    m = MAG(); top = 19.
    (mag_delisle if DL else mag_smle if SM else mag)(P, m, top)
    if DL: P("mag_brass", turn(12.5, [(20, 5.6), (20.4, 6.0), (21.4, 6.0), (21.8, 5.2), (22.8, 5.2), (23.4, 5.9), (42.6, 5.9), (43, 5.7), (47, 5.3), (50.5, 3.6), (52, 1.2)], 16))
    else: P("mag_brass", turn(13.5, [(m[0][0] + 6, 6), (m[0][0] + 8, 6), (m[0][0] + 9, 5.4), (75, 4.8), (80, 3.9), (88, 3.8), (95, 2.2), (98.5, .5)], 16))
    P("guard", body(GUARD_O(), -7.2, 7.2, .8, 4), body(GUARD_I(), -12, 12, 0, 4))
    P("guard", body([Z1(196, 700), Z1(330, 706), Z1(330, 684), Z1(196, 674)], -7.4, 7.4, .5)); P("screws", pin(*Z1(216, 714), [(-8.2, 1.8), (-7.8, 2.4), (7.8, 2.4), (8.2, 1.8)], 12))
    P("guard", body(_front([Z1(430, 690), Z1(590, 660), Z1(590, 684), Z1(545, 716) + (1.5,), Z1(440, 728) + (2,)]), -4.2, 4.2, .6))
    if VAR in ("no4", "no4t"):
        P("guard", body([Z1(1112, 646), Z1(1310, 646), Z1(1312, 656) + (.8,), Z1(1290, 668) + (.8,), Z1(1110, 668) + (.8,)], -7.5, 7.5, .5)); P("guard", pin(*Z1(1175, 694), [(-1.8, 4.6), (-1.4, 5), (1.4, 5), (1.8, 4.6)], 18), pin(*Z1(1175, 694), [(-4, 2.8), (4, 2.8)], 16))
    elif not DL:                                                                                                       # plate and sling loop before the magazine, under this rifle's own wood
        a_, b_ = zx(758), zx(807); ya, yb = yy(FORE_B, 758), yy(FORE_B, 807); P("guard", body([(a_, ya + 3), (b_, yb + 3), (b_, yb - 1.4, .8), (b_ - 3, yb - 2.6, .8), (a_, ya - 2.8, .8)], -7.5, 7.5, .5)); P("guard", pin(a_ + 11, ya - 6, [(-1.8, 4.6), (-1.4, 5), (1.4, 5), (1.8, 4.6)], 18), pin(a_ + 11, ya - 6, [(-4, 2.8), (4, 2.8)], 16))
    P("trigger", body([Z1(405, 690), Z1(402, 716), Z1(350, 766) + (5,), Z1(312, 806) + (5,), Z1(296, 846) + (5,), Z1(310, 890) + (1,), Z1(300, 893) + (1,), Z1(280, 852) + (5,), Z1(284, 806) + (6,), Z1(312, 758) + (6,), Z1(352, 712), Z1(352, 690)], -3.2, 3.2, .7, 4, 2))
    {"no5": front_no5, "smle": front_smle, "delisle": front_delisle}.get(VAR, front)(P)
    if VAR == "no4t": sniper(P)
    return P.text


def wfront(P, level, n):
    R = lambda X, o: (zx(X), whole(X, o, (8, 5, 3, 2)[level])); P("nose", along([R(1570, .8), R(1648, .8), R(1656, -2.5)] if level < 2 else [R(1570, .8), R(1654, .4)]))
    P("barrel", turn(BORE, [(zx(1640), 7.2), (766.5, 7.2)], (14, 8, 5, 4)[level]), *([turn(BORE, [(750, 3.9), (770, 3.9)], 10)] if level == 0 else []))
    P("sight_f", body([N(484, 300), N(596, 300), N(582, 100), N(486, 100)], -10.4, 10.4, 0) if level else body([N(482, 300), N(598, 300), N(596, 200), N(482, 200)], -10.4, 10.4, .8))
    if not level:
        for s in (-1, 1): P("sight_f", body([N(482, 210), N(597, 210), N(581, 108) + (2,), N(556, 91), N(506, 91), N(484, 110) + (2,)], *sorted((s * 7.4, s * 10.4)), 0, 1), pin(*N(530, 138), [(-14, 5), (14, 5)], 10))
        P("sight_f", body([(N(536, 0)[0] - 4, 52), (N(536, 0)[0] + 4, 52), (N(536, 0)[0] + 3, SIGHT), (N(536, 0)[0] - 3, SIGHT)], -1, 1, 0))


def wfront_no5(P, level, n):
    z = lambda X: 657 - X * .5502; g = lambda X: c5(X, 0)[0]; m = (12, 8, 5, 4)[level]; k = (10, 6, 4, 3)[level]
    P("nose", along([(zx(X), SH.inset(ccw(under(yy(SPLIT, X), yy(FORE_B, X), FORE_W(X), k)), -o)) for X, o in ((g(413), .8), (g(376), .6), (g(367), -2.5))] if level < 2 else [(zx(X), SH.inset(ccw(under(yy(SPLIT, X), yy(FORE_B, X), FORE_W(X), k)), -.4)) for X in (g(413), g(368))]))
    P("barrel", turn(BORE, [(zx(g(600)), 7.6), (z(210), 6.8)], m)); P("sight_f", turn(BORE, [(z(215), 9.2), (z(131), 9.2)], m)); P("flash_hider", turn(BORE, [(z(132), 6.9), (z(100), 7.4), (z(48), 10.5)] if level < 2 else [(z(132), 7), (z(48), 10)], m), *([turn(BORE, [(z(90), 5), (z(46), 9.3)], 12)] if level == 0 else []))
    if level: P("sight_f", body([F5(214, 60), F5(178, 60), F5(181, 9), F5(210, 9)], -8.5, 8.5, 0))
    else:
        for s in (-1, 1): P("sight_f", body([F5(214, 60), F5(178, 60), F5(179, 18), F5(187, 7), F5(204, 6), F5(212, 19)], *sorted((s * 7.2, s * 10)), 0), pin(F5(196, 25)[0], 63, [(-14, 4.2), (14, 4.2)], 10))
        zf = z(196); P("sight_f", body([(zf - 4, 50), (zf + 4, 50), (zf + 3, SIGHT), (zf - 3, SIGHT)], -1, 1, 0))
    if level < 2: P("sight_f", body([F5(209, 76), F5(188, 76), F5(186, 112), F5(211, 112)], -5, 5, .6 if level == 0 else 0))


def wfront_smle(P, level, n):
    g = lambda X: cS(X, 0)[0]; k = (10, 6, 4, 3)[level]; m = (24, 12, 8, 6)[level]
    if level < 3: P("nose", along([(zx(g(X)), SH.inset(ccw(under(FS(0, 143)[1], yy(FORE_B, g(X)), FORE_W(g(X)), k)), -1)) for X in (1650, 1789)]))
    c = lambda X, o: (zx(g(X)), SH.inset(ccw(egg(FS(0, 104)[1], FS(0, 164.5)[1], 16.2, m, 2.9)), -o)); P("nose", along([c(1786, 1.), c(1832, .8), c(1845, -3)] if level < 2 else [c(1786, 1.), c(1844, -.5)]), *([body([FS(1803, 141), FS(1803, 108), FS(1826, 108), FS(1826, 141)], -30, 30, 0), turn(BORE, [(zx(g(1780)), 8.2), (zx(g(1850)), 8.2)], 14)] if level == 0 else []))
    P("nose", turn(FS(0, 153)[1], [(zx(g(1838)), 6.8), (zx(g(1859)), 6.8)], (12, 8, 5, 4)[level]))
    if level == 0: P("barrel", turn(BORE, [(zx(g(1755)), 7.6), (zx(g(1846.5)), 7.6)], 14), turn(BORE, [(750, 3.9), (768, 3.9)], 10)); P("nose", body([FS(1761, 119), FS(1788, 119), FS(1788, 104.5), FS(1764, 104.5)], -9, 9, 0))
    if level: P("sight_f", body([FS(1792, 112), FS(1828, 112), FS(1825, 75), FS(1799, 75)], -10, 10, 0))
    else:
        for s in (-1, 1): P("sight_f", body([FS(1790, 108), FS(1828, 108), FS(1827, 84), FS(1820, 74.5), FS(1804, 74.5), FS(1796, 84)], *sorted((s * 7.4, s * 10.8)), 0))
        zf = FS(1812, 0)[0]; P("sight_f", body([(zf - 5, 53), (zf + 5, 53), (zf + 3.6, SIGHT), (zf - 3, SIGHT)], -1, 1, 0)); loop(P, "nose", *FS(1659, 172), 8, 17, 11.)
    if level < 2:
        P("nose", body([FS(1689, 160), FS(1712, 160), FS(1711, 184), FS(1687, 184)], -7, 7, .6 if level == 0 else 0)); X = g(1032); R = lambda z: (z, SH.inset(ccw(over(yy(HG_T, g(1020)), FS(0, 121.5)[1], FORE_W(X), (10, 5)[level])), -1.2)); z0, z1 = FS(1014, 0)[0], FS(1051, 0)[0]; P("sight_r", along([R(z0), R(z1)]))
        for s in (-1, 1): P("sight_r", body([(z0 + .6, 52), (z1 - 1.4, 52), FS(1043, 80), FS(1035, 68), FS(1020, 68), FS(1014.6, 78)], *sorted((s * 12, s * 15.4)), 0))
        P("sight_r", body([FS(1050, 108), FS(1174, 108), FS(1165, 86), FS(1156, 86), FS(1100, 91), FS(1052, 92)], -8, 8, .5 if level == 0 else 0))


def waction_smle(P, level, n):
    r0 = -26.6; b = 0; k = (10, 5)[level]
    P("receiver", along([(r0, over(57.6, 38, 16.6, k)), (13.6, over(57.6, 38, 16.6, k))])); P("receiver", body([(r0 + .4, 38), (121, 38), (121, 57.4), (r0 + .4, 57.4)], -16.5, -8.7, b)); P("receiver", body([(12, 38), (121, 38), (121, 46.4), (12, 46.4)], 8.8, 16.4, b)); P("receiver", body([(94, 40), (108, 40), (108, 58.6), (94, 58.6)], 8.4, 16.8, 0))
    P("receiver", along([(27, over(62.2, 40, 18.2, k + 2, 2.6)), (42.6, over(62.2, 40, 18.2, k + 2, 2.6))])); P("receiver", along([(118, circ(0, BORE, 16.6, n, .5, 15.4)), (139, circ(0, BORE, 16.6, n, .5, 15.4))])); P("bolt_body", turn(BORE, [(-46, 8), (132, 8)], (12, 7)[level]))


def wsniper(P, level, n):
    A, x = 81.5, -3.; m = (13, 9, 6, 5)[level]; t = lambda q: P("scope", along([(z, circ(x, A, r, m)) for z, r in q]))
    t([(-38, 18), (0, 18), (34, 13), (178, 13), (179, 13.8), (229, 13.8)] if level < 2 else [(-38, 18), (0, 18), (34, 13), (229, 13.6)] if level == 2 else [(-38, 17), (229, 13.4)]); a, b = 117., 147.
    if level < 3: P("scope", body([(a, A - 14), (b, A - 14), (b, A + 17), (a, A + 17)], x - 15.6, x + 14.4, 0)); P("scope_mount", body([(3, 41), (115, 41), (113, A - 10), (8, A - 10)] if level else [(3, 41), (25, 41), (28, 56), (40, 62.5), (78, 62.5), (90, 56), (93, 41), (115, 41), (116, 58), (110, A - 8), (88, A - 8), (80, 69), (48, 69), (40, A - 8), (20, A - 8), (6, 60)], -22, -15.4, 0))
    if level < 2:
        P("scope", "loft([%s])" % ",".join(rg(y, circ((a + b) / 2, x, 11, (10, 7)[level])) for y in (A + 16, A + 29))); P("scope", pin((a + b) / 2, A, [(x - 27.6, 11), (x - 15, 11)], (10, 7)[level]))
        for z0, z1 in ((36, 53), (83, 111)): P("scope_mount", along([(z0, circ(x, A, 15.4, m)), (z1, circ(x, A, 15.4, m))]))
        for w in (14., 104.): P("scope_mount", pin(w, 48.5, [(-34, 9), (-21, 9)], (8, 6)[level]))
    if level == 0: P("lens", along([(-38.4, circ(x, A, 15, m)), (-37, circ(x, A, 15, m))]))
    if level < 3:
        ct = via(cT, [(156, 240), (175, 214), (200, 206), (300, 201), (400, 197), (425, 199), (453, 217)]); P("cheek", along([(zx(cT(X, 0)[0]), egg(yy(ct, cT(X, 0)[0]), yy(BUTT_T, cT(X, 0)[0]) - 9, h, (8, 6, 4)[level], 2.6)) for X, h in (((157, 11), (176, 16), (205, 17), (330, 17), (420, 14.6), (451, 9)) if level == 0 else ((157, 14), (200, 16.5), (420, 15), (451, 9)))]))


def script_world(level):
    """Carried model: closed simple solids. 0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); fine = level == 0 and VAR in ("no4", "no5"); n = (16, 10, 6, 4)[level]
    a, b = BX0, STEP; S = ([a, 130, 249, 340, 392 + b, 404 + b, 432 + b / 2, 470, 512, 545], [a, 249, 392 + b, 412 + b, 459, 512, 545], [a, 390 + b, 450, 545], [a, 420, 545])[level]
    P("wood_butt", along([(zx(X), egg(yy(BUTT_T, X), yy(BUTT_B, X), BUTT_W(X), n, 2.4, .1)) for X in S]))
    if DL: world_delisle(P, level, n)
    E1 = {"no5": c5(390, 0)[0], "smle": cS(1788, 0)[0]}.get(VAR, 1572); H0, H1 = {"no5": (816, c5(545, 0)[0]), "smle": (cS(857, 0)[0], cS(1758, 0)[0])}.get(VAR, (816, 1572)); S = [q for q in ([549, 600, 680, 771.5, 787, 860, 1000, 1200, 1400], [549, 640, 771.5, 787, 1000], [549, 787], [549, 787])[level] if q < E1 - 60] + [E1]; k = (10, 6, 4, 3)[level]
    if not DL: P("wood_forend", along([(zx(X), under(yy(FORE_T, X), yy(FORE_B, X), FORE_W(X), k)) for X in S]))
    k = (8, 5, 3, 2)[level]; f = lambda X, q=0.: (zx(X), over(yy(HG_T, X) - q, yy(SPLIT, X) - 1, FORE_W(X) - .2 - q, k))
    if not DL: P("wood_hguard", along([f(H0)] + [f(q) for q in ((1000, 1224, 1252) if level == 0 else ()) if q < H1 - 40] + [f(H1)]))
    a, b, c, d = T(512, 164), T(528, 238), T(549, 155), T(560, 238); P("wrist_band", body([a, b, d, c], -21.6, 21.6, 0) if level > 1 else body([a, b, d, c], -21.8, 21.8, 5, 1))
    if not DL: {"no5": wfront_no5, "smle": wfront_smle}.get(VAR, wfront)(P, level, n)
    if VAR == "no4t": wsniper(P, level, n)
    r0, r1 = Z1(270, 380)[0], zx(816); w = Z2(500, 206)[1]
    if SM and level < 2: waction_smle(P, level, n)
    elif level < 2:
        P("receiver", body([(r0, 40), (r1, 40), (r1, w), (r0, w)], -17.6, -8.7, .6 if fine else 0)); P("receiver", body([(r0, 40), (r1, 40), (r1, 49.6), (r0, 49.6)], 8.8, 17.5, .6 if fine else 0))
        P("receiver", body([(r0, 40), Z1(388, 380), (Z1(388, 0)[0], 59.5), (r0, 59.5)], -17.7, 17.7, .7 if fine else 0)); P("receiver", body([(27, 46), (45, 46), (45, 61.9), (28, 61.9)], -18, 18, .8 if fine else 0))
        P("receiver", along([(zx(794), circ(0, BORE, 17, n, .5, 14)), (r1 + 2, circ(0, BORE, 17, n, .5, 14))])); P("bolt_body", turn(BORE, [(-46, 8), (132, 8)], (12, 7)[level]))
        if VAR != "no4t": P("sight_r", body([(-18.5, 58), (-15.6, 58), (-15.6, 71.5), (-18.5, 71.5)], -7.6, 7.6, 0)); P("sight_r", body([(-14, 59), (46, 59), (46, 62), (-14, 62)], -8.6, 8.6, 0))
    else: P("receiver", body([(r0, 38), (r1, 38), (r1, 58), (r0, 60)], -16, 16, 0))
    if level < 3:
        P("bolt_handle", across([(4, circ(-40.6, 42.6, 4.8, (8, 5, 4)[level])), (21, circ(-41.3, 37.8, 4.3, (8, 5, 4)[level])), (34, circ(-42, 26, 4.2, (8, 5, 4)[level]))]))
        P("bolt_handle", across([(37.5 + 9.4 * math.sin(t), circ(-42, 22.5, max(9.4 * math.cos(t), 2), (12, 7, 5)[level])) for t in np.radians(np.linspace(-75, 75, (7, 4, 3)[level]))]))
        c0, c1 = Z1(62, 382), Z1(180, 382); P("cock_piece", body([(c0[0], 33), (c1[0], 33), (c1[0], 51), (c0[0], 51)], -5.4, 5.4, 1 if level == 0 else 0))
    if level < 2:
        P("guard", body([q[:2] for q in GUARD_O()], -7.2, 7.2, 0), body([q[:2] for q in (GUARD_I() if level == 0 else GUARD_I()[1:-2:2])], -12, 12, 0)); P("trigger", body([Z1(405, 690), Z1(312, 806), Z1(308, 890), Z1(280, 852), Z1(300, 770), Z1(352, 690)], -3, 3, 0))
        if not DL:
            R = lambda X, o: (zx(X), whole(X, o, (8, 5, 3, 2)[level])); u, v = {"no5": (c5(579, 0)[0], c5(558, 0)[0]), "smle": (cS(1347, 0)[0], cS(1366, 0)[0])}.get(VAR, (1228, 1250)); u, v = min(u, v), max(u, v); P("bands", along([R(u, (1.4, 2.6)[level]), R(v, (1.4, 2.6)[level])]))
    elif level == 2: P("guard", body([Z1(196, 690), Z1(240, 880), Z1(380, 956), Z1(545, 885), Z1(582, 690)], -5, 5, 0), body([Z1(228, 700), Z1(268, 866), Z1(380, 926), Z1(520, 862), Z1(552, 700)], -9, 9, 0))
    if level == 0:
        if VAR != "no5": loop(P, "swivel_b", zx(187), yy(BUTT_B, 180) - 3, 27, 7.5)
        k = 16.5 if VAR == "no5" else 1.; P({"no5": "pad", "smle": "brass_plate"}.get(VAR, "butt_plate"), along([(zx(BX0) - 7.5 - k, egg(yy(BUTT_T, BX0) - 1, yy(BUTT_B, BX0) + 1, 20.6, n, 2.4, .1)), (zx(BX0) + .4, egg(yy(BUTT_T, BX0) + (1.6 if VAR == "no5" else .3), yy(BUTT_B, BX0) - (1.6 if VAR == "no5" else .3), 23 if VAR == "no5" else 21.8, n, 2.4, .1))]))
        P("safety", body([Z2(276, 344), Z2(372, 214), Z2(400, 170), Z2(450, 240), Z2(330, 390)], -21.5, -16.4, 0))
    if DL: P("w_mag", body([(3.6, -66), (48.6, -66), (57.4, 6), (18, 6)], -7, 7, 1.6 if level == 0 else 0, 1)); return P.text
    m = [q[:2] for q in MAG()]; P("w_mag", body([(m[0][0], 10)] + [q[:2] + ((12,) if level < 2 else ()) for q in MAG()[1:-1]] + [(m[-1][0], 10)], -11.6, 11.6, 1.8 if fine else 0, (4, 2, 1, 1)[level]))
    return P.text


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / (VAR + (".glb" if level < 0 else "_lod%d.glb" % level))))]


def paint(p, n, ids, names, AO, edge, noise):
    """Dark blacked steel with a little more wear on bolt and guard, oiled beech."""
    import surf as SF, sculta as SC, woods as WD, surface_maps
    TAG = VAR
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    noise = SF.par(noise); is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names]); x, y, z = p.T
    plate, pad, lens = is_("brass_plate"), is_("pad"), is_("lens")
    wood, dark, brass, bolt, mag = is_("wood_butt", "wood_forend", "wood_hguard", "cheek"), is_("core"), is_("mag_brass", "shell_brass"), is_(*BOLT), is_("mag_body", "w_mag")
    A = AO.copy(); A[mag] = np.maximum(A[mag], .72); A[brass] = np.maximum(A[brass], .82); A[bolt] = np.maximum(A[bolt], .74)
    c = np.zeros(p.shape); c[:] = (42, 44, 48); c[is_("receiver", "wrist_band")] = (47, 49, 53); c[is_("nose", "bands")] = (38, 40, 45); c[is_("sight_f", "sight_r")] = (34, 36, 40)
    c[is_("bolt_body", "bolt_head")] = (112, 115, 119); c[is_("bolt_handle", "cock_piece")] = (54, 56, 60); c[mag] = (40, 43, 48); c[is_("screws", "plates")] = (58, 59, 61); c[is_("butt_plate")] = (86, 82, 70); c[is_("guard", "trigger")] = (52, 54, 57); c[is_("scope", "scope_mount")] = (30, 31, 34); c[is_("flash_hider")] = (38, 40, 44); c[is_("suppressor")] = (40, 42, 46); c[is_("band")] = (74, 76, 78)
    if VAR == "smle": c *= (.86, .845, .81); c[is_("bolt_body", "bolt_head")] = (70, 70, 70); c[is_("butt_plate")] *= .9                    # as our newer rifles (12-28): its bolt shone almost white in the game
    c *= 1.2                                                                                # the guide: 0.12 to 0.20 bright in first person
    G_ = SC.load(str(_HERE / "work" / (TAG + ".glb"))); part = lambda w: [type("P", (), {"v": v, "f": f})() for q, v, f in G_ if (q.startswith("wood") or q == "cheek") == w]
    d = SF.edges(str(_HERE), part(False), p, deg=26, reach=.0014); d[wood] = SF.edges(str(_HERE), part(True), p[wood], deg=26, reach=.0014)   # apart: a screw's edge under the wood does not wear the wood
    if VAR == "smle": k = wood & (z > -.05) & (z < .15) & (y > .012); d[k] = np.maximum(d[k], .0010)             # no pale line round the inlet for the action
    steel = ~(wood | dark | brass | plate | pad | lens); c0 = c.copy(); c = SF.metal(c, p, n, A, d, noise, steel, .98 if VAR == "smle" else 1.1, keep=show.kept, **(dict(wear=.75, halo=.75, nicks=.6) if VAR == "smle" else {})); show.steel(steel, c0, .46 if VAR in ("no4", "no4t") else .42, A)                                      # edge wear as in the guide
    show.dull(is_("bolt_body", "bolt_head"), .5)                                                                                             # painted bright already: with the full highlight it is white
    if VAR == "no4t": k = is_("scope"); c = np.where(k[:, None], SF.metal(c0, p, n, A, d, noise, k, .9, nicks=.4, wear=.35, halo=.35, keep=show.kept), c); show.steel(k, c0, .40, A)      # the telescope is cared for, and its ribs are all edges
    show.hole(c, is_("barrel") & (np.hypot(x, y - BORE * 1e-3) < .0043) & (z > .7), (11, 11, 12))
    k = is_("bolt_head") & (np.hypot(x, y - BORE * 1e-3) < .0056) & (z > .127); c[k] = (26, 26, 28); show.dull(k, .4)
    if wood.any():
        P, Q, a, e = p[wood], n[wood], A[wood], d[wood]; bt = is_("wood_butt", "cheek")[wood]
        B = P + np.stack([noise(P, 24, 60 + k) - .5 for k in range(3)], -1) * (.016, .016, .06)                      # bent, or the grain shows the squares of its noise
        W = np.where(bt[:, None], SF.walnut(B, Q, a, e, noise, (0, .24, .97), (0, -.05), 17, .8), SF.walnut(B, Q, a, e, noise, (0, .015, 1), (.018, -.055), 23, .8)); W *= {"no4": (1.24, 1.32, 1.24), "no4t": (1.12, 1.26, 1.10), "no5": (1.38, 1.26, 1.10), "smle": (1.12, .90, .72), "delisle": (1.24, .98, .80)}[VAR]
        hg = is_("wood_hguard")[wood]; W[hg] *= (.86, .83, .80); W[is_("cheek")[wood]] *= (.70, .68, .66)
        g = lambda a, b, s: np.exp(-((P[:, 2] - (a + b) / 2) / ((b - a) / 2)) ** 2) * s                     # held: wrist, and the forestock before the magazine
        W = W if VAR in ("no4", "no4t") else WD.settle(W, VAR, "w_mag" in names)
        W = SF.used_wood(W, P, Q, a, e, noise, 40, steel=p[steel][::7], hands=np.maximum(g(-.135, -.045, 1.), g(.12, .27, .7)), keep=show.kept, **(dict(used=.85) if VAR == "smle" else {})); W = W if VAR in ("no4", "no4t") else WD.settle(W, VAR, "w_mag" in names); c[wood] = np.clip(W, 0, 235); show.wood(wood, A)      # one chocolate family (woods.py)
    if plate.any():                                                                                     # brass gone dull: brown patina, bright on the edges
        q = p[plate]; k = SF.ss(1.3, .1, d[plate] * 1e3)[:, None] * SF.ss(.35, .7, noise(q, 180, 71))[:, None]; h = (.62 + .5 * noise(q, 40, 70) + .12 * noise(q, 900, 72))[:, None]
        c[plate] = (np.array([142., 112, 62]) * h * (1 - .6 * k) + np.array([206., 172, 104]) * .6 * k) * (.35 + .65 * A[plate] ** 1.2)[:, None] + (SF._studio_spec(n[plate], np.full(len(q), .5)) * 22)[:, None]; show.tell(plate, np.array([1., .82, .50]) * ((.20 + .24 * k[:, 0]) * (.7 + .4 * h[:, 0]) * A[plate] ** .8)[:, None], .50 - .10 * k[:, 0])
    if pad.any(): q = p[pad]; c[pad] = np.array([36., 34, 33]) * (.75 + .45 * noise(q, 60, 73) + .15 * noise(q, 1500, 74))[:, None] * (.35 + .65 * A[pad])[:, None] + (22 * SF.ss(1.2, .1, d[pad] * 1e3) * SF.ss(.3, .7, noise(q, 200, 75)))[:, None]; show.tell(pad, .05 * A[pad], .75)
    if lens.any(): q = p[lens]; r = np.hypot(q[:, 0] + .003, q[:, 1] - .0815) / .015; g = np.clip(1 - np.hypot((q[:, 0] + .008) / .008, (q[:, 1] - .0865) / .006), 0, 1); c[lens] = np.array([16., 24, 34]) * (1.25 - .7 * r)[:, None] + np.array([70., 92, 108]) * (g ** 1.4)[:, None]; show.tell(lens, .45, .16)
    if brass.any(): q = np.where((is_("shell_brass") & (z > .3))[brass][:, None], (150, 98, 66), (184, 146, 78)); show.brass(brass, q, p, A, noise); c[brass] = q * ((.84 + .2 * noise(p[brass], 260, 3)) * (.45 + .55 * A[brass]))[:, None]
    s = is_("receiver") & (n[:, 0] < -.85); (z0, y0), (z1, y1) = Z2(842, 268), Z2(968, 302); k = s & (z > z0 * 1e-3) & (z < z1 * 1e-3) & (y < y0 * 1e-3) & (y > y1 * 1e-3)
    if k.any() and not SM: t = SF.stamp({"no5": "No5 MK I", "no4t": "No4 MK I(T)"}.get(VAR, "No4 MK I"), (z1 - z[k] * 1e3) / (z1 - z0), (y0 - y[k] * 1e3) / (y0 - y1), (z1 - z0) / (y0 - y1)); c[k] = c[k] * (1 - .55 * t[:, None]) + np.array([120., 121, 121]) * (.55 * t[:, None]); show.deeper(k, .12 * t)
    show.hole(c, dark, (12, 12, 13)); return c
