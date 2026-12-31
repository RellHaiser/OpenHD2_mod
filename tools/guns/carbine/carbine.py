"""carbine.py : US Carbine M1, M1A1 (folding stock) and M2, made new from photos 2026-12-28, at real size (904 mm, as the game's is too). CB_VARIANT = m1 | m1a1 | m2.
A(X, Y) = pixels of M1_Armemuseum.jpg (right side, 0.4703 mm; it leans a little: things on the right stand 5 mm too high in it); B(X, Y) = M1A1_IMG_6561_white.jpg (left side, 0.1757 mm).
Details: receiver_IMG_2593.jpg, uscarbinecal30.com (uscc_*), rjmilitaria.com (rjm_*). Millimetres, x right, y up, z to the muzzle, bore at y = AX. The trigger lies where the game's does (z = 94); then the magazine does too.
M1 and M1A1 as of 1943/44: flip sight, push buttons, narrow band without bayonet lug, flat bolt. M2 as of 1945: sight with a slide, band with bayonet lug, round bolt, selector, 30 rounds.
The line of sight is 7.5 mm higher than the game's: carbine_clips.py lowers the gun when aiming. The peep is 6.8 mm wide instead of 2 (playable before real); at first the sights were drawn 4.5 mm too low and looked into the handguard."""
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
from solids import arch, box, buttplate, capsule, dome, oval, side, strap

VAR = os.environ.get("CB_VARIANT", "m1")
assert VAR in ("m1", "m1a1", "m2")
FOLD, LATE = VAR == "m1a1", VAR == "m2"
ROOT = {"m1": "w_m1carab", "m1a1": "w_m1a1", "m2": "w_m2car"}[VAR]
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.6, "fsight": 1.8, "receiver": 1.35, "slide": 1.2, "handle": 1.3, "bolt": 1.0, "rplate": 1.1, "housing": .8, "trigger": .9, "band": .7, "barrel": .55, "wood_stock": .62, "wood_hguard": .85, "wood_grip": .7, "bplate": .25, "oiler": .3,
         "mag": .6, "round": .8, "pin": .9, "tubes": .35, "plates": .35, "leather": .4, "fbutt": .3, "hinge": .5, "swivel": .4, "selector": 1.2}
GAIN = (1.1, 1.55)
CREASE = {"wood_stock": 32, "wood_hguard": 32, "wood_grip": 40}

AX, SIGHT = 47.1, 68.5                                                    # over the groove in the handguard, whose edges stand at 67; the front blade's tip lies just below the top of its ears
KA, KB = .4703, .1757
_ba = lambda X: 151 - (1986 - X) * .0057
_bb = lambda X: 1760 - (X - 258) * .0084
ZA = lambda X: 94 + (X - 777) * KA
ZB = lambda X: 94 + (3494 - X) * KB
A = lambda q: (ZA(q[0]), AX - (q[1] - _ba(q[0])) * KA)
B = lambda q: (ZB(q[0]), AX - (q[1] - _bb(q[0])) * KB)
YA = lambda X, Y: A((X, Y))[1]
YB = lambda X, Y: B((X, Y))[1]
XB = lambda X: 777 + (ZB(X) - 94) / KA                                   # column of B in A
O.setup(A, ZA, lambda y, x=777: YA(x, y))


def ptb(q, r=0.0, n=3):
    return round_poly([B(u) for u in q], [u[2] if len(u) > 2 else r for u in q], n)


def spaced(p, d):
    """The line without points nearer than d to the one before."""
    o = [p[0]]
    for q in p[1:]:
        if math.dist(q, o[-1]) >= d: o.append(q)
    return o


def curve(q):
    """Smooth line through the points without overshoot (monotone cubic)."""
    x, y = np.array(sorted(q), float).T
    h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    m[0], m[-1] = d[0], d[-1]

    def f(v):
        v = min(max(v, x[0]), x[-1]); i = min(max(int(np.searchsorted(x, v)) - 1, 0), len(h) - 1); t = (v - x[i]) / h[i]
        return float(y[i] * (1 + 2 * t) * (1 - t) ** 2 + h[i] * m[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + h[i] * m[i + 1] * t * t * (t - 1))
    return f


TRAVEL = 63.7                                                            # the bolt's way in the game's clips
WOOD = 51.6                                                              # upper edge of the stock on the left; on the right it is cut down for the slide
ST_T = curve([(X, YA(X, y)) for X, y in ((74, 229), (150, 222), (250, 212), (350, 202), (450, 193), (478, 188.8), (492, 191.5), (505, 196), (520, 199), (540, 199.3), (556, 196), (575, 188), (600, 175), (640, 157), (680, 142), (700, 135))] + [(716, WOOD), (740, WOOD), (1500, WOOD - .4), (1545, 48.8), (1565, 48.4), (1580, 47.4), (1590, 45.0), (1595, 41.5), (1597, 37.5)])
ST_B = curve([(X, YA(X, y)) for X, y in ((74, 442), (130, 438), (200, 421), (300, 393), (400, 361), (450, 344), (480, 333), (495, 328.8), (512, 329), (540, 333), (560, 337.5), (567, 338.6), (571.5, 334), (580, 312), (595, 285), (615, 266), (640, 252), (680, 238), (710, 231.5), (740, 227.5), (800, 224.5), (900, 221.5), (1000, 220.5), (1200, 222), (1300, 222.5), (1390, 222), (1420, 219.5), (1450, 214), (1480, 207.5), (1505, 203.2), (1545, 202), (1565, 199.5), (1580, 195.5), (1590, 189), (1595, 181), (1597, 173))])
ST_W = curve([(74, 19), (150, 19), (300, 18.4), (450, 17.4), (500, 16.6), (540, 16.2), (600, 17), (660, 19.2), (720, 21), (800, 21.5), (1000, 21.8), (1200, 21.4), (1400, 20), (1500, 18.2), (1550, 17), (1575, 15.8), (1588, 13.6), (1595, 9.6), (1597, 6.5)])
END_F = XB(3808)                                                         # rear end of the M1A1's stock
HG_T = curve([(1061, 66.7), (1100, 67.1), (1250, 66.9), (1400, 65.9), (1460, 65.0), (1484, 64.2), (1491, 62.2)])
ZW0, ZW1 = ZA(716), ZA(1248)                                             # the slide's window in the wood


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["bolt", "slide", "handle"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (_to_fpv, {ROOT: None, "mag1": ["w_mag"]})}


# --------------------------------------------------------------------------- parts

def sec(X, n=40, grow=0.0, yt=None):
    """Section of the stock at a column of A: egg-shaped at the butt, flat on top and round below at the forestock."""
    t = min(max((X - 640) / 90, 0), 1)
    e = 2.35 + t * 5.5 - (max(0, X - 1545) / 52 * 4.5 if X > 1545 else 0)
    return oval((ST_T(X) if yt is None else yt) + grow, ST_B(X) - grow, ST_W(X) + grow, n, e, 0.10 * (1 - t), 2.5 + .3 * t)


def over(yt, ys, w, n=24, e=2.2):
    """Handguard: flat below, arched on top."""
    return [(w * math.copysign(abs(math.cos(math.pi * j / n)) ** (2 / e), math.cos(math.pi * j / n)), ys + (yt - ys) * abs(math.sin(math.pi * j / n)) ** (2 / e)) for j in range(n + 1)]


def bed():
    """What the action takes out of the wood."""
    w0 = 8 if FOLD else -3
    return [box(ZA(713), ZA(1400), -14.4, 14.4, 22, 90), box(ZA(1399), ZA(1500), -14.4, 14.4, 31, 90), turn_z([(ZA(1490), 8.4), (ZA(1620), 8.2)], 26, 0, AX), box(ZA(1489), ZA(1621), -8.03, 8.03, AX + .11, 90),
            across([(10.5, [(ZW0 + w0, 90), (ZW0 + max(4, w0 + 1), 45.3), (ZW1 - 12, 45.3), (ZW1, 53), (ZW1, 90)]), (40, [(ZW0 + w0, 90), (ZW0 + max(4, w0 + 1), 45.3), (ZW1 - 12, 45.3), (ZW1, 53), (ZW1, 90)])]),
            box(ZA(902), ZA(1005), -9.4, 9.4, -40, 40), box(ZA(734), ZA(903), -8.7, 8.7, -40, 40)]


SLOT = pts([(121, 247, 3), (128, 235, 4), (146, 235, 4), (152.5, 247, 4), (160, 366, 4), (153, 381, 4), (138, 381, 4), (130.5, 368, 4)], 3, 4)


def well(n=4):
    """The sling's recess on the left of the butt, open to the oiler's slot at its rear end (M1_Armemuseum.jpg, second gun)."""
    q = lambda X0, X1: round_poly([(ZA(X0), -19.8 + (X0 - 108) * .045), (ZA(X1), -19.8 + (X1 - 108) * .045), (ZA(X1), -49.0 + (X1 - 108) * .045), (ZA(X0), -49.0 + (X0 - 108) * .045)], 3.4, n)
    return [across([(-40, q(108, 274)), (-10.5, q(108, 274))]), across([(-20, q(108, 187)), (-5, q(108, 187))])]


def stock(P):
    S = [74, 90, 130, 170, 220, 270, 330, 390, 440, 466, 480, 492, 504, 516, 530, 545, 556, 563, 567, 570, 573, 578, 585, 595, 607, 622, 640, 660, 680, 698, 708, 716, 728, 760, 820, 900, 1000, 1100, 1200, 1290, 1360, 1400, 1430, 1460, 1485, 1505, 1525, 1545, 1556, 1566, 1575, 1582, 1587, 1591, 1594, 1596, 1597]
    slot = across([(-8, SLOT), (40, SLOT)])
    P.part("wood_stock", along([(ZA(X), sec(X)) for X in S]), *bed(), slot, *well())
    ax, ay = A((140, 240)), A((146, 376))
    P.part("oiler", tube([(-1.5, ax[1], ax[0]), (-1.5, ay[1], ay[0])], 5.6, 16))
    q = [(ZA(74), ST_T(74)), (ZA(200), ST_T(200)), (ZA(200), ST_B(200)), (ZA(74), ST_B(74))]
    buttplate(P, "bplate", q, lambda t: 18.8 * (1 - abs(2 * t - .92) ** 4.2 * .62) if 0 < t < 1 else 6.5, 30, 17, 2.6, 1.0)
    P.part("pin", along([(ZA(66.5), circ(0, YA(74, 252), 4.6, 18)), (ZA(74), circ(0, YA(74, 252), 4.6, 18))]), box(ZA(60), ZA(68), -6, 6, YA(74, 252) - .6, YA(74, 252) + .6))


def folding(P):
    """The M1A1's stock: short wood, pistol grip, hinges, two tubes, cheek plates with their leather, butt."""
    S = [END_F, END_F + 1.5, 620, 660, 700, 728, 760, 820, 900, 1000, 1100, 1200, 1290, 1360, 1400, 1430, 1460, 1485, 1505, 1525, 1545, 1556, 1566, 1575, 1582, 1587, 1591, 1594, 1596, 1597]
    XT_ = XB(3640)                                                       # the wood is low under the recoil plate up to here
    # dent on the left, where the folded stock lies: over the whole height, a hard step in front, a scooped slope at the rear (M1A1_IMG_6561, uscc M1A1stockleft)
    DENT = [(XB(b_), t) for b_, t in ((2808, 0), (2817, 1), (3424, 1), (3434, .72), (3444, .28), (3454, 0))]
    in_ = lambda X: float(np.interp(X, *zip(*sorted(DENT)))) * 1.9
    S = sorted({s for s in S if s >= END_F} | {X for X, _ in DENT})
    yb = curve([(END_F, YB(3808, 1974)), (XB(3780), YB(3780, 1958)), (XB(3650), YB(3650, 1951)), (XB(3500), YB(3500, 1949)), (800, ST_B(800)), (900, ST_B(900))])
    w = curve([(END_F, 19.6), (END_F + 14, 21), (720, 21.6), (800, 21.6)])
    s_ = lambda X: (ZA(X), oval(WOOD if X > XT_ else YB(3700, 1786), yb(X) if X < 890 else ST_B(X), w(X) if X < 790 else ST_W(X), 44, 7.8 - (max(0, X - 1545) / 52 * 4.5 if X > 1545 else 0), 0, 3.4 if X < 900 else 2.9))
    s2 = lambda X: (ZA(X), [(x * (1 - in_(X) / 21.6) if x < 0 else x, min(y, ST_T(X)) if X > 1505 else y) for x, y in s_(X)[1]])
    zb = ZB(2812) + 110.0; xb = ST_W(777 + (zb - 94) / KA)              # where the folded butt's edge strikes the wood
    cut = across([(-40, q := round_poly([(zb - 1.7, 13), (zb + 1.5, 13), (zb + 2.3, 40), (zb - .9, 40)], .8, 3)), (-xb + .9, q)])
    first = [s2(END_F)[0], SH.inset(s2(END_F)[1], 1.2)]
    P.part("wood_stock", along([(first[0], first[1])] + [s2(X) for X in S if X > END_F + 1] + ([(ZA(XT_ + .3), s_(XT_ + .3)[1]), (ZA(XT_), s_(XT_)[1])])), *bed(), cut)
    g = ptb([(3575, 1935), (3556, 1962, 2), (3543, 2000, 6), (3541, 2060, 6), (3546, 2112, 5), (3572, 2146, 6), (3592, 2205, 8), (3606, 2285, 8), (3614, 2335), (3640, 2352), (3780, 2367), (3872, 2366, 7), (3862, 2285, 9), (3830, 2190, 10), (3796, 2010, 10), (3788, 1935)], 0, 4)
    P.part("wood_grip", body(g, -14.6, 14.6, 5.5, 5))
    # lower hinge with its sling loop
    P.part("hinge", vertical([(YB(3700, 2438), SH.inset([(9.5 * math.cos(t), ZB(3702) + 11.5 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 29)[:-1]], 2)), (YB(3700, 2428), [(10.5 * math.cos(t), ZB(3700) + 12.5 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 29)[:-1]]), (YB(3700, 2352), [(13.2 * math.cos(t), ZB(3705) + 17.5 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 29)[:-1]])]))
    P.part("hinge", body([B(u) for u in ((3655, 2370), (3610, 2380), (3550, 2406), (3507, 2446), (3513, 2462), (3540, 2452), (3600, 2420), (3655, 2414))], -11, 11, .5), across([(-8, ptb([(3612, 2360), (3520, 2430), (3530, 2470), (3622, 2430)])), (8, ptb([(3612, 2360), (3520, 2430), (3530, 2470), (3622, 2430)]))]))
    P.part("hinge", vertical([(YB(3705, 2452), circ(0, ZB(3705), 4, 16)), (YB(3705, 2436), circ(0, ZB(3705), 4.6, 16))]))
    # recoil plate: hood over the hinge's eye, screw, ledge
    top = curve([(ZB(3800), YB(3800, 1764)), (ZB(3780), YB(3780, 1747)), (ZB(3700), YB(3700, 1722)), (ZB(3640), YB(3640, 1702))])
    hw = curve([(ZB(3800), 13.5), (ZB(3788), 17.5), (ZB(3760), 20.4), (ZB(3640), 21.2)])
    R = lambda z, k=0.0: (z, oval(top(z) - k, 20, hw(z) - k, 40, 3.0, 0, 6))
    P.part("rplate", along([R(ZB(3801), 1.4), R(ZB(3797)), R(ZB(3780)), R(ZB(3750)), R(ZB(3700)), R(ZB(3650)), R(ZB(3637)), R(ZB(3635), .8)]), box(0, 200, -40, 40, 0, YB(3700, 1784)), box(0, ZB(3692), -40, 40, 0, YB(3740, 1763)))
    P.part("rplate", along([(ZB(3806), oval(YB(3750, 1778), YB(3750, 1794), 16, 30, 4)), (ZB(3780), oval(YB(3750, 1778), YB(3750, 1794), 20.6, 30, 4)), (ZB(3650), oval(YB(3750, 1778), YB(3750, 1794), 20.8, 30, 4))]))
    P.part("inner", along([(ZB(3790), oval(YB(3740, 1757), YB(3740, 1788), 12.5, 24, 3)), (ZB(3765), oval(YB(3740, 1757), YB(3740, 1788), 17, 24, 3)), (ZB(3650), oval(YB(3740, 1757), YB(3740, 1788), 17.5, 24, 3))]))
    yk = top(ZB(3752))
    P.part("pin", vertical([(yk - 3, circ(0, ZB(3752), 5, 22)), (yk + .6, circ(0, ZB(3752), 5, 22)), (yk + 2.0, circ(0, ZB(3752), 3.4, 22)), (yk + 2.4, circ(0, ZB(3752), 1, 22))]), box(ZB(3752) - .6, ZB(3752) + .6, -8, 8, yk + 1.0, yk + 5))
    # tubes
    up = [(3760, 1775), (3805, 1802), (3835, 1811), (3880, 1814), (3925, 1826), (3965, 1853), (4005, 1883), (4045, 1902), (4085, 1911), (4600, 1976), (5110, 2033), (5160, 2042), (5190, 2060), (5215, 2084)]
    lo = [(3700, 2398), (3770, 2402), (3850, 2413), (3920, 2415), (3970, 2402), (4010, 2376), (4050, 2333), (4190, 2174), (4235, 2126), (4290, 2100), (4360, 2098), (4480, 2122), (4570, 2140), (4620, 2150), (4650, 2172), (4672, 2210), (4700, 2292), (4722, 2336), (4755, 2370), (4800, 2396), (4870, 2417), (5090, 2478), (5140, 2492), (5185, 2486), (5215, 2466)]
    from cast import smooth
    for q in (up, lo):
        P.part("tubes", tube([(0, y, z) for z, y in spaced(smooth([B(u) for u in q], 4), 4.2)], 3.15, 12))
    c = ptb([(4070, 1905), (4085, 1880, 1), (4612, 1947, 1), (4606, 2140), (4598, 2160, 1), (4560, 2163, 4), (4490, 2154, 6), (4385, 2130, 8), (4320, 2131, 8), (4270, 2158, 6), (4230, 2198, 1), (4185, 2160, 2), (4112, 2080, 8), (4080, 2030, 6), (4068, 1970, 6)], 1, 4)
    win = [ptb([(4175, 1958), (4304, 1975), (4298, 2036), (4168, 2019)], .8), ptb([(4356, 1981), (4508, 2001), (4502, 2063), (4344, 2042)], .8)]
    for s in (-1, 1):
        P.part("plates", across([(side(s, 2.6, 4.4)[0], c), (side(s, 2.6, 4.4)[1], c)]), *[across([(-20, w_), (20, w_)]) for w_ in win])
    for q, x0, x1 in ((up, 4092, 4600), (lo, 4200, 4592)):
        v = [B((x0, np.interp(x0, *zip(*q))))] + [B(u) for u in q if x0 + 8 < u[0] < x1 - 8] + [B((x1, np.interp(x1, *zip(*q))))]
        P.part("plates", tube([(0, y, z) for z, y in spaced(smooth(v, 4), 4.2)], 5.2, 14))
    P.part("leather", body(spaced(SH.inset(c, .5), 2.6), -8.0, -4.3, .7, 2, .1))
    for q in ((4112, 1980), (4178, 2090), (4574, 2040)):
        dome(P, "pin", B(q), 4.6, -1, 8.0, 9.6, 18); dome(P, "pin", B(q), 4.6, 1, 4.2, 5.8, 18)
    # butt
    y0, y1 = YB(5290, 2558), YB(5290, 2022)
    f = lambda k, u: [(x, y) for x, y in oval(y1 - k, y0 + k, u - k, 40, 2.4)]
    P.part("fbutt", along([(ZB(5313), f(3.4, 16)), (ZB(5308), f(1.0, 16)), (ZB(5298), f(0, 16)), (ZB(5275), f(.4, 16)), (ZB(5262), f(3, 15))]), *[box(ZB(5320), ZB(5307.6), -60, 60, -.65, .65) + " | rot(%d,0,0)" % w_ + at(0, y0 - 14 + 8.4 * i, 0) for i in range(15) for w_ in (45, -45)])
    P.part("fbutt", body(ptb([(5270, 2036), (5204, 2036, 2), (5204, 2110), (5188, 2126, 1), (5188, 2186, 1), (5262, 2192)]), -7.2, 7.2, .7)); P.part("fbutt", body(ptb([(5270, 2524), (5202, 2518, 2), (5202, 2420), (5187, 2410, 1), (5187, 2352, 1), (5262, 2346)]), -7.2, 7.2, .7))
    P.part("fbutt", body(ptb([(5270, 2180), (5236, 2180), (5232, 2360), (5270, 2360)]), -4.5, 4.5, .5))
    for a, b in ((2194, 2248), (2288, 2344)):
        for i in range(5):
            t = a + (b - a) * (i + .5) / 5; P.part("fbutt", vertical([(YB(5225, t) - .8, circ(0, ZB(5222), 3.2, 12)), (YB(5225, t) + .8, circ(0, ZB(5222), 3.2, 12))]))


def rear_sight(P):
    z0, z1 = ZB(3500) - (6 if LATE else 0), ZB(3318)
    P.part("receiver", body([(z0 - 2, 50), (z0 - 1, 55.3), (z0 + 5, 57.6, ), (z0 + 8, 60.6), (z0 + 9.5, 61.2), (z1 - 9, 61.2), (z1 - 6, 59.4), (z1 - 3, 57.0), (z1 + 2, 55.4), (z1 + 3, 50)], -9.6, 9.6, .8, 2))
    if not LATE:                                                          # flip sight: bed with two cheeks, one leaf up, the other lying forward
        zl = ZB(3434)
        P.part("rsight", body([(zl - 7.5, 60.6), (zl + 7.5, 60.6), (zl + 7.5, 62.2), (zl - 7.5, 62.2)], -8.8, 8.8, .4))
        for s in (-1, 1):
            P.part("rsight", body(round_poly([(zl - 6.4, 61.4), (zl + 6.4, 61.4), (zl + 6.4, 66.4), (zl - 6.4, 66.4)], [0, 0, 1.2, 1.2], 3), *side(s, 6.6, 8.8), .35))
        P.part("pin", across([(-9.3, circ(zl, 63.4, 1.2, 12)), (9.3, circ(zl, 63.4, 1.2, 12))]))
        leaf = lambda k: [(4.9 - k, 61.4), (5.1 - k, SIGHT)] + [((5.1 - k) * math.cos(t), SIGHT + (5.1 - k) * math.sin(t)) for t in np.linspace(.15, math.pi - .15, 17)] + [(-5.1 + k, SIGHT), (-4.9 + k, 61.4)]
        P.part("rsight", along([(zl - 1.1, leaf(.3)), (zl - .8, leaf(0)), (zl + .8, leaf(0)), (zl + 1.1, leaf(.3))]), turn_z([(zl - 2, 3.7), (zl - .6, 3.4), (zl + 2, 3.4)], 30, 0, SIGHT))
        P.part("rsight", body([(zl, 62.0), (zl + 11.5, 62.0), (zl + 11.8, 63.3), (zl, 63.5)], -4.4, 4.4, .3), vertical([(60, circ(0, zl + 8.2, 1.5, 14)), (66, circ(0, zl + 8.2, 1.5, 14))]))
    else:                                                                 # sight with a slide on a ramp, drum at the right
        a, b = ZA(744) + 4, ZA(804) + 4
        P.part("rsight", body(round_poly([(a, 60.6), (b, 60.6), (b, 65.6), (b - 3, 66.4), (a + 9, 68.8), (a, 69.4)], [0, 0, 1, 1, 2, 1], 3), -10.2, -6.6, .4)); P.part("rsight", body(round_poly([(a, 60.6), (b, 60.6), (b, 65.6), (b - 3, 66.4), (a + 9, 68.8), (a, 69.4)], [0, 0, 1, 1, 2, 1], 3), 6.6, 10.2, .4))
        P.part("rsight", body([(a + .4, 60.4), (b - .4, 60.4), (b - .4, 62.0), (a + .4, 62.0)], -9, 9, .3))
        leaf = lambda k: [(6.3 - k, 61.4), (6.0 - k, SIGHT - 1)] + [((5.3 - k) * math.cos(t), SIGHT + (5.3 - k) * math.sin(t)) for t in np.linspace(.1, math.pi - .1, 17)] + [(-6.0 + k, SIGHT - 1), (-6.3 + k, 61.4)]
        zl = a + 4.0
        P.part("rsight", along([(zl - 1.4, leaf(.35)), (zl - 1.0, leaf(0)), (zl + 1.0, leaf(0)), (zl + 1.4, leaf(.35))]), turn_z([(zl - 2, 3.8), (zl - .8, 3.4), (zl + 2, 3.4)], 30, 0, SIGHT))
        P.part("rsight", body([(zl, 61.6), (b - 2, 61.6), (b - 2, 63.0), (zl, 63.0)], -6.0, 6.0, .3))
        P.part("rsight", vertical([(62, circ(5.3, b - 5, 1.4, 14)), (67.0, circ(5.3, b - 5, 1.4, 14)), (67.5, circ(5.3, b - 5, 1.0, 14))]))
        z, y = a + 6.4, 65.4
        kn = lambda r: [((r - (.45 if j % 2 else 0)) * math.cos(math.pi * j / 18) + z, (r - (.45 if j % 2 else 0)) * math.sin(math.pi * j / 18) + y) for j in range(36)]
        P.part("rsight", across([(10, circ(z, y, 3.6, 36)), (11.6, circ(z, y, 3.6, 36)), (11.7, kn(5.2)), (15.6, kn(5.2)), (16.2, kn(4.4))])); P.part("pin", across([(-12.6, circ(z, y, 3.6, 20)), (-12.0, circ(z, y, 4.4, 20)), (-10, circ(z, y, 4.4, 20))]), box(z - .5, z + .5, -14, -12, y - 6, y + 6) if False else "box(10,2,1.1) | rot(0,25,0)" + at(-12.7, y, z))


def action(P):
    zr, zo, zf, ze = ZA(712), ZA(853), 203.5, 224.0                       # tail, front of the bridge, ring from there to its end
    R = 13.7
    bore = along([(zr + 13, circ(0, AX, 8.4, 28, .5, 6.5)), (210, circ(0, AX, 8.4, 28, .5, 6.5))])
    P.part("receiver", body([(zr + (6.4 if FOLD else -3), 30), (zr + 14, 30), (zr + 14, 51.2), (zr + (6.4 if FOLD else -3), 50.2)], -14.3, 14.3, .3))
    ztail = zr if not FOLD else ZB(3650)
    P.part("receiver", along([(ztail, arch(R - 1.4, 51.4 if not FOLD else 52.8, 26)), (ztail + 1.4, arch(R, 53.2, 26)), (ztail + 9, arch(R, 55.4, 26)), (zo - .8, arch(R, 55.4, 26)), (zo, arch(R - .8, 54.6, 26))]), bore, box(ztail + 14, 240, -8.4, 8.4, 0, AX), box(ztail + 12, zo + 5, 12.6, 20, 46.6, 50.6), *[across([(12.2, circ(ZA(X), 50.4, 2.6, 18)), (20, circ(ZA(X), 50.4, 2.6, 18))]) for X in (793, 842)])
    # low walls beside the open bolt way
    P.part("receiver", body([B(u) for u in ((3262, 1709), (3018, 1709), (2990, 1702), (2958, 1691), (2860, 1691), (2860, 1850), (3262, 1850))], -R, -9.3, .4)); P.part("receiver", body([(zo - 2, 26), (zf + 2, 26), (zf + 2, 47.8), (zo - 2, 47.8)], 9.3, 13.4, .4))
    P.part("receiver", along([(zf, circ(0, AX, 13.2, 44, .5, 12.2)), (zf + .8, circ(0, AX, 14.0, 44, .5, 13.0)), (ze - .8, circ(0, AX, 14.0, 44, .5, 13.0)), (ze, circ(0, AX, 13.2, 44, .5, 12.2))]), turn_z([(zf - 2, 8.5), (zf + 12, 8.5)], 26, 0, AX), box(zf - 1, zf + 9, -30, 30, 0, AX - 3))
    P.part("inner", turn_z([(zf + 6, 8.6), (zf + 7, 8.6)], 24, 0, AX), turn_z([(zf, 4.6), (zf + 12, 4.6)], 20, 0, AX))
    P.part("inner", box(ZA(1050), ZA(1492), -12, 12, 26, 50)); P.part("inner", box(ZA(720), ZA(903), -9, 9, 14, 33)); P.part("inner", box(ZA(1006), ZA(1050), -9, 9, 14, 33))
    # bolt with its lug, extractor and flat top (round on the M2)
    b0, b1 = zo - 1, zf + 5.5
    flat = [] if LATE else [across([(-20, [(b0 + 4, 60), (b0 + 7, 51.2), (b1 - 24, 51.2), (b1 - 21, 60)]), (20, [(b0 + 4, 60), (b0 + 7, 51.2), (b1 - 24, 51.2), (b1 - 21, 60)])])]
    P.part("bolt", along([(b0 - 7, circ(0, AX, 7.3, 32, .5, 5.4)), (b0 - 6.4, circ(0, AX, 7.9, 32, .5, 6.0)), (b1 - .6, circ(0, AX, 7.9, 32, .5, 6.0)), (b1, circ(0, AX, 7.2, 32, .5, 5.4))]), *flat, turn_z([(b1 - 1.6, 4.9), (b1 + 2, 4.9)], 20, 0, AX))
    P.part("bolt", body([(b1 - 17, 46.2), (b1 - 5.5, 46.2), (b1 - 5.5, 52.2), (b1 - 17, 52.2)], 5.5, 12.4, .7)); P.part("bolt", along([(b1 - 12, [(1.2, 51.4), (5.4, 50.0), (6.2, 51.6), (1.8, 54.0)]), (b1 - .4, [(1.2, 51.4), (5.4, 50.0), (6.2, 51.6), (1.8, 54.0)])]))
    # slide: arm along the right side, hump over the ring, rear end with its catch
    a0, a1 = ZA(966), ZW1 - 2.4
    P.part("slide", body([(a0, 45.0), (a1 - 10, 45.0), (a1, 52.4), (a1 - .6, 53.8), (a0, 53.8)], 13.9, 17.4, .5))
    arc = lambda r0, r1, t0, t1, n=15: [(r1 * math.cos(t), AX + (r1 - 2.9 * max(math.sin(t), 0)) * math.sin(t)) for t in np.linspace(t0, t1, n)] + [(r0 * math.cos(t), AX + (r0 - 1.0 * max(math.sin(t), 0)) * math.sin(t)) for t in np.linspace(t1, t0, n)]
    h0, h1 = ZA(978), 225.4
    s_line = [(h0 - 5, 53.8), (h0 + 7, 53.9)] + [(h0 + 7 + 11 * math.sin(u), 53.9 + 5.0 * (1 - math.cos(u))) for u in np.linspace(.25, 1.35, 6)] + [(h0 + 21.5 - 3.2 * math.cos(u), 58.7 + 4.4 * math.sin(u)) for u in np.linspace(.35, 1.5, 5)]
    hump = across([(x, s_line + [(h0 + 21.6, 90), (h0 - 5, 90)]) for x in (-5, 30)])
    P.part("slide", along([(h0, arc(14.35, 17.0, -.14, 1.42)), (h0 + .6, arc(14.35, 17.5, -.14, 1.45)), (h1 - .6, arc(14.35, 17.5, -.14, 1.45)), (h1, arc(14.35, 17.0, -.14, 1.42))]), hump)
    ec = lambda z, y, a, b, n=18: [(z + a * math.cos(t), y + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    P.part("handle", across([(13.0, ec(a0 + 2.0, 49.6, 6.6, 4.6)), (17.4, ec(a0 + 1.6, 49.8, 5.6, 5.0)), (21, ec(a0 + .2, 50.0, 3.8, 5.6)), (25, ec(a0 - 1.8, 49.8, 3.1, 6.0)), (29, ec(a0 - 4.4, 49.2, 2.7, 6.0)), (32.5, ec(a0 - 7.4, 48.6, 2.3, 5.4)), (34.4, ec(a0 - 9.3, 48.2, 1.5, 4.0)), (34.9, ec(a0 - 9.8, 48.1, .7, 2.2))]))
    P.part("handle", vertical([(52.6, circ(15.4, a0 + 10, 1.5, 14)), (56.0, circ(15.4, a0 + 10, 1.5, 14)), (56.2, circ(15.4, a0 + 10, 2.3, 14)), (57.6, circ(15.4, a0 + 10, 2.3, 14)), (58.0, circ(15.4, a0 + 10, 1.7, 14))]))
    if LATE:                                                              # selector on the left
        z, y = 212.0, 57.0
        P.part("selector", across([(-19.4, circ(z, y, 3.4, 24)), (-18.8, circ(z, y, 4.2, 24)), (-12, circ(z, y, 4.2, 24))])); P.part("selector", body(round_poly([(z - 3.4, y + 2.4), (z + 2.6, y - 3.4), (z - 7.4, y - 5.4), (z - 11.0, y - 3.4), (z - 10.2, y - 1.8)], [1.5, 1.5, 1, .8, .8], 3), -17.2, -14.0, .35))


def housing(P):
    P.part("housing", body(pts([(838, 233), (838, 220), (899, 217), (900.5, 255), (879, 253), (860, 251.4, 2), (851, 254, 4), (845.5, 260, 3), (839.6, 268.6), (835.4, 264.6), (839, 252)]), -7.9, 7.9, .4)); P.part("housing", body(pts([(731, 229.6), (731, 224), (842, 220), (842, 232)]), -7.9, 7.9, .4))
    P.part("housing", strap(O.smooth([(744, 229), (746.5, 240), (748, 251), (752, 264), (760, 276), (772, 284.5), (786, 288.4), (800, 288.6), (814, 285), (826, 277.4), (835, 267), (841, 254)], 4), 3.0, 6.6))
    P.part("housing", body(pts([(744, 228), (752.5, 228), (751.0, 238), (747.6, 252), (744.8, 246)]), -6.6, 6.6, .35))
    z, y = A((849, 238.5))
    P.part("pin", across([(-9.6, circ(z, y, 3.0, 20)), (-9.0, circ(z, y, 3.5, 20)), (9.0, circ(z, y, 3.5, 20)), (9.6, circ(z, y, 3.0, 20))]))
    z, y = A((890.5, 234.5))
    c = circ(z, y, 3.6, 24, .5, 4.3)
    P.part("pin", across([(7, c), (9.3, c)])); [P.part("pin", box(z + d - .5, z + d + .5, 9, 10.1, y - h, y + h)) for d, h in ((-2.1, 2.6), (-.1, 3.7), (1.9, 2.8))]; P.part("pin", across([(-9.2, circ(z, y, 2.4, 16)), (-7, circ(z, y, 2.4, 16))]))
    P.part("trigger", body(soft([(761, 222), (774, 222), (775.5, 236), (775, 247), (774, 257), (776, 268), (782, 278), (787.5, 283.6), (783, 286.4), (775, 281.5), (768.5, 271), (766, 258), (767, 246), (764, 236)], .3, 2, 3), -3.5, 3.5, .5, 2))


def front(P):
    R = lambda X, k: (ZA(X), SH.inset(sec(X, 44, 0, 50.0), -k))
    z0, z1 = ZA(1505), ZA(1538)
    P.part("band", along([(z0, SH.inset(sec(1521, 48, 0, 50.0), -.5)), (z0 + .8, SH.inset(sec(1521, 48, 0, 50.0), -1.5)), (z1 - .8, SH.inset(sec(1521, 48, 0, 50.0), -1.5)), (z1, SH.inset(sec(1521, 48, 0, 50.0), -.5))]), box(0, 900, -9, 9, AX, 90))
    P.part("band", turn_z([(z0, 9.4), (z0 + .8, 10.2), (z1 - .8, 10.2), (z1, 9.4)], 34, 0, AX), turn_z([(z0 - 1, 7.6), (z1 + 1, 7.6)], 26, 0, AX)); P.part("band", body([(z0 + .5, 44), (z1 - .5, 44), (z1 - .5, 50.6), (z0 + .5, 50.6)], -17.2, 17.2, .9))
    yb = ST_B(1521)
    P.part("band", body(round_poly([(z0 + 1.2, yb + 3), (z1 - 1.2, yb + 3), (z1 - 1.8, yb - 7.4), (z0 + 1.8, yb - 7.4)], [0, 0, 3.4, 3.4], 5), -5.4, 5.4, .7), box(z0 - 2, z1 + 2, -.6, .6, -30, yb - 1.2)); m = (z0 + z1) / 2
    P.part("pin", across([(5.0, circ(m, yb - 3.8, 4.1, 20)), (7.2, circ(m, yb - 3.8, 4.1, 20)), (7.9, circ(m, yb - 3.8, 3.4, 20))]), "box(12,3,1.1) | rot(0,100,0)" + at(8, yb - 3.8, m)); P.part("pin", across([(-7.2, circ(m, yb - 3.8, 3.2, 6)), (-5, circ(m, yb - 3.8, 3.2, 6))]))
    P.part("band", body(capsule(ZA(1436), z0 + 2, 40.8, 5.4, 7), 17.6, 19.3, .35)); P.part("band", across([(17, circ(ZA(1529), 40.6, 2.4, 16)), (19.4, circ(ZA(1529), 40.6, 2.4, 16)), (19.9, circ(ZA(1529), 40.6, 1.6, 16))]))
    # sling loop at the left
    xs = -20.6
    ring = round_poly([(ZB(1482), YB(1450, 1836)), (ZB(1412), YB(1450, 1836)), (ZB(1412), YB(1450, 1680)), (ZB(1482), YB(1450, 1680))], 4.2, 4); P.part("swivel", tube([(xs, y, z) for z, y in [(ZB(1482), YB(1450, 1770))] + ring + [(ZB(1482), YB(1450, 1746))]], 1.7, 8))
    P.part("band", vertical([(YB(1512, 1778), circ(xs + .2, ZB(1512), 2.7, 16)), (YB(1512, 1700), circ(xs + .2, ZB(1512), 2.7, 16))])); P.part("swivel", body([(ZB(1514), YB(1500, 1776)), (ZB(1481), YB(1500, 1776)), (ZB(1481), YB(1500, 1712)), (ZB(1514), YB(1500, 1712))], xs - 1.1, xs + 1.1, .4)); P.part("band", body([(ZB(1536), YB(1512, 1840)), (ZB(1492), YB(1512, 1840)), (ZB(1492), YB(1512, 1782)), (ZB(1536), YB(1512, 1782))], -21.0, -16, .6))
    if LATE:                                                              # bayonet lug: sleeve on the barrel, bar below
        P.part("band", turn_z([(z1 - 1, 9.0), (NOSE + 63, 9.0), (NOSE + 63.8, 8.4)], 32, 0, AX), turn_z([(z1 - 2, 7.2), (NOSE + 70, 7.2)], 24, 0, AX))
        P.part("band", body(round_poly([(NOSE + 20, AX - 7.6), (NOSE + 63, AX - 7.6), (NOSE + 63, AX - 13.6), (NOSE + 57, AX - 14.2), (NOSE + 56, AX - 19.6), (NOSE + 20, AX - 19.6)], [0, 0, .8, .8, 1.2, 1.2], 3), -4.6, 4.6, .6), *[box(NOSE + 10, NOSE + 80, *side(s, 3.0, 8), AX - 15.2, AX - 13.2) for s in (-1, 1)])
        for i in range(3):
            for s in (-1, 1): dome(P, "pin", (NOSE + 28 + 13 * i, AX - 10.6), 1.7, s, 4.4, 5.3, 12)
    # handguard and its ring, barrel
    f = lambda X, k=0.0: (ZA(X), over(HG_T(X) - k, WOOD - .6, 16.9 - k - max(0, X - 1300) * .006, 28))
    P.part("wood_hguard", along([f(1061, 1.4), f(1063.5, .3), f(1068), f(1110), f(1180), f(1250), f(1330), f(1400), f(1450), f(1476, .2), f(1486, 1.0), f(1491, 2.6)]), turn_z([(ZA(1040), 9.5), (ZA(1510), 9.5)], 40, 0, 74.4), across([(9, [(ZA(1050), 40), (ZW1 + 2, 40), (ZW1 + 2, 52.4), (ZW1 - 4, 54.8), (ZA(1050), 54.8)]), (40, [(ZA(1050), 40), (ZW1 + 2, 40), (ZW1 + 2, 52.4), (ZW1 - 4, 54.8), (ZA(1050), 54.8)])]))
    P.part("band", turn_z([(ZA(1488), 12.6), (ZA(1489.5), 13.4), (ZA(1501), 13.0), (ZA(1502), 12.2)], 36, 0, AX + .6))
    m0, m1 = ZA(1986), ZA(1984)
    P.part("barrel", turn_z([(ze_ := 224.0, 9.5), (ZA(1400), 8.6), (ZA(1600), 7.6), (ZA(1900), 7.1), (m1 - 1, 7.1), (m1 + .3, 6.5), (m0, 5.4)], 34, 0, AX), turn_z([(m0 - 40, 3.85), (m0 - 1, 3.85), (m0 + 1, 4.9)], 22, 0, AX))
    if not FOLD:
        zc = ZA(1420); xw = ST_W(1420)


def front_sight(P):
    a, b = ZB(445), ZB(318)
    P.part("fsight", turn_z([(a, 7.8), (a + .7, 8.5), (b - .7, 8.5), (b, 7.8)], 34, 0, AX)); P.part("fsight", body([(a + 3, 52), (b - .4, 52), (b - .4, 57.4), (a + 5.4, 57.4), (a + 3, 55)], -5.9, 5.9, .5))
    ear = ptb([(442, 1716), (408, 1652, 3), (394, 1621, 4), (340, 1620, 4), (318, 1634, 3), (318, 1716)], 0, 4)
    ho = [B((369 + 15.5 * math.cos(t), 1655 + 19 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]
    for s in (-1, 1):
        P.part("fsight", body(ear, *side(s, 5.2, 7.6), .4), across([(-20, ho), (20, ho)]))
    P.part("fsight", box(b - 2, b + .5, -1.8, 1.8, AX + 7.4, AX + 11.4))
    zf = ZB(368)
    P.part("fsight", body([(zf - 6.4, 56), (zf + 6.4, 56), (zf + 5, 58.6), (zf - 5, 58.6)], -1.9, 1.9, .3)); P.part("fsight", body([(zf - 5, 57), (zf + 5, 57), (zf + 4.2, SIGHT), (zf - 4.2, SIGHT)], -1.05, 1.05, .12))
    dome(P, "pin", (ZB(371), YB(371, 1698)), 1.7, 1, 7.2, 8.4, 12); dome(P, "pin", (ZB(371), YB(371, 1698)), 1.7, -1, 7.2, 8.4, 12)


NOSE = ZA(1597)                                                          # the stock ends here
MAG_Z = (ZA(905), ZA(1001.5))


def mag_sec(k=0.0, z0=None, z1=None, dz=0.0):
    """Section (x, z) of the magazine: raised panel in the middle, ribs at both sides."""
    z0, z1 = MAG_Z if z0 is None else (z0, z1)
    L = z1 - z0; q = [(0, 0), (4.6, 0), (6.6, .06), (6.6, .10), (7.4, .115), (7.4, .155), (6.7, .17), (6.7, .19), (7.5, .21), (7.5, .62), (6.7, .64), (6.7, .665), (7.4, .68), (7.4, .72), (6.6, .74), (6.6, .90), (5.4, .965), (3.6, 1.0)]
    h = [(max(x - k, 0), z0 + k + (L - 2 * k) * t + dz) for x, t in q]
    return h + [(-x, z) for x, z in h[::-1] if x > 0]


def magazine(P):
    top = 28.0
    if not LATE:
        yb = YA(950, 361)
        P.part("mag", vertical([(yb + 1.8, mag_sec()), (top, mag_sec())]), box(MAG_Z[0] + 3, MAG_Z[1] - 3, -5.6, 5.6, 14, 40))
        P.part("mag", vertical([(yb, [(x, z) for x, z in SH.inset([(7.8, MAG_Z[0] - .7), (7.8, MAG_Z[1] + .5), (-7.8, MAG_Z[1] + .5), (-7.8, MAG_Z[0] - .7)], .5)]), (yb + .5, [(7.8, MAG_Z[0] - .7), (7.8, MAG_Z[1] + .5), (-7.8, MAG_Z[1] + .5), (-7.8, MAG_Z[0] - .7)]), (yb + 1.9, [(7.8, MAG_Z[0] - .7), (7.8, MAG_Z[1] + .5), (-7.8, MAG_Z[1] + .5), (-7.8, MAG_Z[0] - .7)])]))
    else:                                                                 # 30 rounds: straight above, bent forward below
        n, H, y0, r = 15, 131.0, 11.0, 330.0
        R = []
        for i in range(n):
            s = H * i / (n - 1); u = max(0.0, s - 34) / r
            R.append((y0 - (min(s, 34) + r * math.sin(u)), u, r * (1 - math.cos(u))))
        w = MAG_Z[1] - MAG_Z[0]
        at_ = lambda p, k: (MAG_Z[0] + p[2] + w * k * math.cos(p[1]), p[0] + w * k * math.sin(p[1]))
        band = lambda k0, k1, m=n, up=top: [(at_(R[0], k0)[0], up)] + [at_(p, k0) for p in R[:m]] + [at_(p, k1) for p in R[:m][::-1]] + [(at_(R[0], k1)[0], up)]
        P.part("mag", body(band(0, 1), -6.6, 6.6, 1.5, 3), box(MAG_Z[0] + 3, MAG_Z[1] - 3, -5.4, 5.4, 14, 40))
        for k0, k1, x, m in ((.21, .62, 7.5, n), (.10, .165, 7.3, n), (.68, .73, 7.3, n)):
            P.part("mag", body(band(k0, k1, m, 20.0), -x, x, .45))
        q = [at_(R[-1], -.018), at_(R[-1], 1.012)]; c, s = math.cos(R[-1][1]) * 1.9, math.sin(R[-1][1]) * 1.9
        P.part("mag", body([q[0], (q[0][0] + s, q[0][1] - c), (q[1][0] + s, q[1][1] - c), q[1]], -7.9, 7.9, .4))
        dome(P, "mag", at_(R[-3], .80), 1.5, 1, 6.4, 7.2, 12)
    z = MAG_Z[0] + 5
    P.part("round", turn_z([(z, 4.2), (z + .5, 4.6), (z + 1.6, 4.6), (z + 1.9, 4.0), (z + 2.6, 4.0), (z + 3.2, 4.5), (z + 32.6, 4.3), (z + 33, 3.9), (z + 36, 3.7), (z + 39, 2.6), (z + 41, 1.0)], 18, 1.4, top - 1.5)); P.part("mag", box(MAG_Z[0] + 3.4, MAG_Z[1] - 3.4, -5.4, 5.4, 15, 20))


BEND = -1.0


def script():
    P = Script()
    (folding if FOLD else stock)(P)
    action(P); rear_sight(P); housing(P); front(P); front_sight(P); magazine(P)
    if not FOLD:                                                          # recoil plate behind the receiver
        a, b = ZA(700), ZA(716)
        P.part("rplate", along([(a, arch(8.5, ST_T(700) + .3, 36)), (a + 1.2, arch(10.4, ST_T(703) + .9, 36)), (b - 2, arch(12.6, 53.0, 36)), (b, arch(12.6, 53.2, 36))])); P.part("pin", vertical([(48, circ(0, a + 3.6, 3.4, 18)), (ST_T(708) + 1.2, circ(0, a + 3.6, 3.4, 18)), (ST_T(708) + 1.7, circ(0, a + 3.6, 2.7, 18))]))
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("cb_%s%s.glb" % (VAR, "" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- the carried model: closed simple solids

def script_world(k):
    """0: to 5 m and the equipment screen, 1: 12 m, 2: 25 m, 3: beyond."""
    P = Script(); n = (18, 10, 6, 4)[k]; b_ = .5 if k == 0 else 0
    if FOLD:
        S = ([END_F, 700, 723, 725, 900, 1200, 1390, 1505, 1565, 1588, 1597], [END_F, 723, 725, 900, 1390, 1505, 1575, 1597], [END_F, 723, 725, 1390, 1505, 1588], [END_F, 723, 725, 1390, 1585])[k]
        s = lambda X: (ZA(X), oval(min(WOOD, ST_T(X)) if X > 724 else YB(3700, 1786), max(ST_B(X), 8.8) if X < 800 else ST_B(X), 21 if X < 800 else ST_W(X), n, 5 if k < 2 else 2.4, 0, 2.9 if k < 2 else 2.4))
        P.part("wood_stock", along([s(X) for X in S]))
        g = [B(u) for u in ((3575, 1935), (3543, 2050), (3546, 2112), (3592, 2205), (3614, 2340), (3856, 2364), (3872, 2330), (3796, 2010), (3788, 1935))]
        P.part("wood_grip", body(g if k < 2 else [g[0], g[4], g[5], g[8]], -14.2, 14.2, 4 if k == 0 else 0, 2))
        up = [(3760, 1790), (3880, 1814), (4045, 1902), (4100, 1912), (5150, 2040), (5215, 2084)]; lo = [(3700, 2398), (3920, 2415), (4010, 2376), (4190, 2174), (4290, 2100), (4480, 2122), (4640, 2165), (4722, 2336), (4870, 2417), (5150, 2492), (5215, 2466)]
        if k == 2: up, lo = [up[0], up[3], up[5]], [lo[0], lo[1], lo[4], lo[6], lo[7], lo[10]]
        if k == 3: up, lo = [up[0], up[3], up[5]], [lo[0], lo[1], lo[7], lo[10]]
        if k < 4:
            for q in (up, lo): P.part("tubes", tube([(0, y, z) for z, y in [B(u) for u in q]], 3.15, (8, 5, 3, 3)[k]))
        c = [B(u) for u in ((4070, 1905), (4085, 1868), (4612, 1935), (4598, 2160), (4490, 2154), (4320, 2131), (4230, 2198), (4112, 2080))]
        P.part("leather", body(c if k < 2 else [c[0], c[2], c[3], c[6]], -7.6, 0.2, 1 if k == 0 else 0)); P.part("plates", body(c if k < 2 else [c[0], c[2], c[3], c[6]], 0.1, 4.4, 0))
        P.part("fbutt", body([B(u) for u in ((5312, 2030), (5255, 2030), (5255, 2550), (5312, 2550))], -13, 13, 4 if k == 0 else 0, 2)); 
        if k < 2: P.part("fbutt", body([B(u) for u in ((5262, 2036), (5204, 2036), (5190, 2190), (5262, 2190))], -7, 7, b_)); P.part("fbutt", body([B(u) for u in ((5262, 2520), (5204, 2518), (5190, 2350), (5262, 2350))], -7, 7, b_)); P.part("hinge", vertical([(YB(3700, 2438), circ(0, ZB(3702), 10, n)), (YB(3700, 2352), circ(0, ZB(3705), 14.5, n))]))
        P.part("rplate", along([(ZB(3801), arch(14, YB(3800, 1764), YB(3700, 1792), 7 if k < 2 else 3)), (ZB(3770), arch(19.5, YB(3770, 1744), YB(3700, 1792), 7 if k < 2 else 3)), (ZB(3637), arch(20.6, YB(3640, 1702), YB(3700, 1792), 7 if k < 2 else 3))]) if k < 3 else box(ZB(3800), ZB(3637), -17, 17, 36, 48))
        if k == 0: P.part("hinge", body([B(u) for u in ((3655, 2370), (3507, 2446), (3513, 2462), (3655, 2414))], -11, 11, 0))
    else:
        S = ([74, 150, 300, 450, 480, 504, 530, 560, 568, 574, 590, 615, 650, 700, 730, 800, 1000, 1200, 1390, 1505, 1565, 1588, 1597], [74, 300, 478, 520, 566, 585, 640, 716, 1000, 1390, 1505, 1580, 1597], [74, 470, 562, 640, 716, 1390, 1505, 1588], [74, 500, 716, 1390, 1585])[k]
        P.part("wood_stock", along([(ZA(X), sec(X, n)) for X in S]), *([across([(-8, q := pts([(121, 247), (128, 235), (146, 235), (152, 247), (160, 366), (153, 381), (138, 381), (130, 368)])), (40, q)]), *well(1)] if k == 0 else []))
        if k < 3: P.part("bplate", along([(ZA(69), SH.inset(sec(74, n), 1)), (ZA(75), SH.inset(sec(74, n), -.3))]))
        if k == 0: ax, ay = A((140, 240)), A((146, 376)); P.part("oiler", tube([(-1.5, ax[1], ax[0]), (-1.5, ay[1], ay[0])], 5.6, 8)); P.part("rplate", along([(ZA(700), arch(9, ST_T(700) + .3, 36, 7)), (ZA(716), arch(12.8, 53.2, 36, 7))]))
    m = (11, 6, 3, 3)[k]
    P.part("receiver", along([(ZA(712), arch(13.7, 53, 30, m)), (ZA(730), arch(13.7, 55.4, 30, m)), (ZA(853), arch(13.7, 55.4, 30, m))]) if k < 2 else box(ZA(716), 224, -13, 13, 44, 56))
    if k < 2:
        P.part("receiver", box(ZA(850), 206, -13.7, -9, 36, 52)); P.part("bolt", turn_z([(ZA(850), 7.9), (206, 7.9)], (14, 8)[k], 0, AX)); P.part("inner", box(ZA(850), 206, -9.5, 13, 30, 41))
        P.part("receiver", turn_z([(204, 13.2), (224, 13.2)], (18, 10)[k], 0, AX))
        P.part("receiver", body([(ZB(3500), 50), (ZB(3500) + 1, 55.4), (ZB(3500) + 9, 61.2), (ZB(3500) + 24, 61.2), (ZB(3318), 55.2), (ZB(3318), 50)], -9.6, 9.6, 0))
        P.part("slide", body([(185, 45.2), (ZW1 - 12, 45.2), (ZW1 - 2, 53.6), (185, 53.8)], 13, 17.4, b_)); P.part("slide", body([(192, 53), (225, 53), (225, 61.4), (207, 61.4), (201, 56)], 3, 16.4, 1.2 if k == 0 else 0))
        P.part("handle", across([(13, circ(185, 49.8, 5, (8, 5)[k])), (25, circ(181, 49.8, 3.6, (8, 5)[k], .5, 6)), (34, circ(174, 48.4, 1.8, (8, 5)[k], .5, 4))]))
        P.part("housing", body([A(u) for u in ((838, 233), (838, 220), (899, 217), (900.5, 255), (858, 250.6), (845, 262), (839.5, 262))], -7.9, 7.9, 0)); P.part("housing", body([A(u) for u in ((731, 229.6), (731, 222), (842, 218), (842, 232))], -7.9, 7.9, 0))
        q = [(744, 229), (747.6, 252), (760, 276), (786, 288.4), (814, 285), (835, 267), (842, 252)]; P.part("housing", strap([A(u) for u in (q if k == 0 else [q[0], q[2], q[4], q[6]])], 3.0, 5.5) if k == 0 else across([(x, [A(u) for u in (q[0], q[1], q[2], q[3], q[4], q[5], q[6], (836, 252), (828, 268), (808, 279), (786, 282), (767, 272), (754, 252), (753, 229))]) for x in (-5, 5)]))
        P.part("trigger", body([A(u) for u in ((764, 224), (775, 224), (774, 257), (787, 283.6), (781, 286), (767, 262))], -3.2, 3.2, 0))
        z0, z1 = ZA(1505), ZA(1538); P.part("band", along([(z0, SH.inset(sec(1521, n + 4, 0, 50.0), -1.5)), (z1, SH.inset(sec(1521, n + 4, 0, 50.0), -1.5))])); P.part("band", turn_z([(z0, 10.2), (z1, 10.2)], (16, 8)[k], 0, AX)); yb = ST_B(1521)
        P.part("band", body([(z0 + 1, yb + 3), (z1 - 1, yb + 3), (z1 - 3, yb - 7.4), (z0 + 3, yb - 7.4)], -6, 6, b_))
        if LATE: P.part("band", turn_z([(z1 - 1, 9.0), (NOSE + 63.8, 9.0)], (14, 8)[k], 0, AX)); P.part("band", box(NOSE + 20, NOSE + 62, -4.6, 4.6, AX - 19.6, AX - 6))
        if LATE: P.part("rsight", body([(ZA(752), 60.6), (ZA(812), 60.6), (ZA(812), 66), (ZA(752), 69.6)], -10, 10, b_)); P.part("rsight", across([(9, circ(ZA(766), 65.4, 5, (12, 6)[k])), (16, circ(ZA(766), 65.4, 5, (12, 6)[k]))]))
        else: zl = ZB(3434); P.part("rsight", box(zl - 7, zl + 7, -8.8, 8.8, 60.6, 65.4)); P.part("rsight", box(zl - 1, zl + 1, -5, 5, 61.4, 73.4))
        if k == 0: P.part("swivel", tube([(-20.6, YB(1450, 1828), ZB(1474)), (-20.6, YB(1450, 1828), ZB(1414)), (-20.6, YB(1450, 1684), ZB(1414)), (-20.6, YB(1450, 1684), ZB(1474))], 1.5, 5)); P.part("selector", across([(-19, circ(212, 57, 4.2, 10)), (-12, circ(212, 57, 4.2, 10))])) if LATE else None
    f = lambda X, j=0.0: (ZA(X), over(HG_T(X) - j, WOOD - 3, 16.9 - j, (12, 6, 3, 2)[k]))
    P.part("wood_hguard", along([f(1061, 1), f(1068), f(1250), f(1450), f(1491, 1.5)] if k == 0 else [f(1061), f(1491)]))
    P.part("barrel", turn_z([(224 if k > 1 else ZA(1488), 8.0), (ZA(1600), 7.6), (ZA(1986), 7.1)] if k < 2 else [(224, 8), (ZA(1986), 7.2)], (16, 8, 5, 3)[k], 0, AX), *([turn_z([(ZA(1986) - 25, 3.85), (ZA(1986) + 2, 4.2)], 10, 0, AX)] if k == 0 else []))
    a, b = ZB(445), ZB(318)
    if k < 2:
        P.part("fsight", turn_z([(a, 8.5), (b, 8.5)], (16, 8)[k], 0, AX)); ear = [B(u) for u in ((442, 1716), (408, 1652), (394, 1621), (340, 1620), (318, 1634), (318, 1716))]
        for s in ((-1, 1) if k == 0 else (0,)): P.part("fsight", body(ear, *(side(s, 5.2, 7.6) if s else (-7.4, 7.4)), 0))
        if k == 0: P.part("fsight", body([(ZB(368) - 5, 52), (ZB(368) + 5, 52), (ZB(368) + 4, SIGHT), (ZB(368) - 4, SIGHT)], -1.1, 1.1, 0))
    elif k == 2: P.part("fsight", box(a + 4, b, -6, 6, 50, 68))
    m0, m1 = MAG_Z
    if not LATE: yb = YA(950, 361); P.part("w_mag", vertical([(yb, mag_sec()), (14, mag_sec())]) if k == 0 else box(m0, m1, -7.4, 7.4, yb, 20)); (P.part("w_mag", box(m0 - .7, m1 + .5, -7.8, 7.8, yb - .6, yb + 1.4)) if k == 0 else None)
    else:
        r, H = 330.0, 131.0; q = []
        for i in range((9, 5, 3, 3)[k]): s = H * i / ((9, 5, 3, 3)[k] - 1); u = max(0.0, s - 34) / r; q.append((11.0 - (min(s, 34) + r * math.sin(u)), u, r * (1 - math.cos(u))))
        w = m1 - m0; P.part("w_mag", body([(m0, 20)] + [(m0 + d, y) for y, u, d in q] + [(m0 + d + w * math.cos(u), y + w * math.sin(u)) for y, u, d in q[::-1]] + [(m1, 20)], -7.4, 7.4, 1.2 if k == 0 else 0))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Parkerized steel worn to grey (the M1A1 darkest, the M2 a little green), blued bolt, reddish walnut with years of use, brown leather."""
    import sculta as SC
    import surf as SF
    import surface_maps
    import woods as WD
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    mix = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / ("cb_%s.glb" % VAR)))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark, lea = is_("wood_stock", "wood_hguard", "wood_grip"), is_("round"), is_("inner"), is_("leather")
    d = np.full(len(p), 1.0)
    d[~wood] = SF.edges(str(_HERE), mk(lambda q: not q.startswith("wood") and q != "inner"), p[~wood], deg=22, reach=0.0014)
    d[wood] = SF.edges(str(_HERE), mk(lambda q: q.startswith("wood")), p[wood], deg=26, reach=0.0014)
    d = np.where(wood & (((z < -170) & (np.abs(x) < 19) & (n[:, 1] < .6)) | ((z < -135) & (x > -17.6) & (x < 0) & (y < -12) & (y > -50))), np.maximum(d, .0009), d)            # the slot of the sling is not rubbed white
    mag = is_("mag", "w_mag")
    AO = np.where(mag, np.maximum(AO, .66), AO); AO = np.where(is_("bolt"), np.maximum(AO, .62), AO); AO = np.where(rnd, np.maximum(AO, .8), AO); AO = np.where(is_("slide"), np.maximum(AO, .5), AO)
    base = np.array({"m1": (57, 57.5, 56), "m1a1": (51, 51.5, 52), "m2": (56, 58.5, 55)}[VAR], float)
    c = np.zeros(p.shape) + base
    for q, k in dict(receiver=1.0, slide=1.06, housing=1.08, band=.92, barrel=.86, fsight=.86, rsight=.84, rplate=.98, bplate=.95, tubes=.9, plates=.9, fbutt=.92, hinge=1.0, swivel=.9, selector=1.0, oiler=.8).items():
        c[is_(q)] = base * k
    for q, v in {"pin": (72, 71, 69), "trigger": (66, 66, 65), "bolt": (74, 76, 80) if not LATE else (68, 70, 72), "handle": (76, 76, 75), "mag": (43, 45.5, 51), "w_mag": (43, 45.5, 51)}.items():
        c[is_(q)] = v
    rnd_ = is_("barrel") | (is_("fsight") & (y < 54.5))
    d = np.where(rnd_ & (np.abs(n[:, 2]) < .25) & (np.hypot(x, y - AX) > 6.0), np.maximum(d, .0011), d)       # the flat faces of a round barrel have no edges to wear
    tub = is_("tubes", "swivel") | (is_("band") & (x < -19.0) & (np.abs(z - ZB(1512)) < 3.2) & (y > YB(1512, 1777)) & (np.abs(n[:, 1]) < .5)); d = np.where(tub, np.maximum(d, .0011), d)
    metal = ~(wood | rnd | dark | lea)
    eye = is_("receiver", "rsight", "bolt") & (z < 200) & (n[:, 1] > .2)                                # before the eye when aiming
    for k, nicks, wear in ((eye, .15, .8), (metal & ~eye, .7, 1.0)):
        if k.any():
            blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.15, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, np.where(mag | is_("bolt"), .42, .54), AO)
    bore = (is_("barrel") & (np.hypot(x, y - AX) < 4.2) & (z > 640)); show.hole(c, bore, (11, 11, 12))
    if rnd.any():
        k = rnd; b = np.where((z[k] > MAG_Z[0] + 5 + 32.8)[:, None], np.array([150.0, 98.0, 68.0]), np.array([164.0, 130.0, 70.0]))
        c[k] = b * (.8 + .3 * noise(p[k], 130, 3))[:, None] * (.45 + .55 * AO[k])[:, None] + (SF._studio_spec(n[k], np.full(int(k.sum()), .3)) * 58 * AO[k])[:, None]; show.brass(k, b, p, AO, noise)
    if wood.any():
        P, Q, a, e = p[wood], n[wood], AO[wood], d[wood]
        gr, hg = is_("wood_grip")[wood], is_("wood_hguard")[wood]
        W3 = P + np.stack([noise(P, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        W_ = np.where(gr[:, None], SF.walnut(W3, Q, a, e, noise, (0, .95, -.3), (0, .03), 29, .9), SF.walnut(W3, Q, a, e, noise, (0, .03, 1), (.018, .05), 23, .9))
        W_ = W_ * {"m1": (1.02, .90, .80), "m1a1": (.90, .78, .69), "m2": (1.06, .98, .86)}[VAR]
        W_[hg] *= (.93, .90, .88)
        g = np.where(gr, .9, 0.) + np.where(~gr & ~hg & (not FOLD), np.exp(-((P[:, 2] - .02) / .05) ** 2) * .8, 0.) + np.where(~gr & ~hg, np.exp(-((P[:, 2] - .30) / .07) ** 2) * .7, 0.)
        W_ = WD.worn(W_, VAR, "w_mag" in names, GAIN["w_mag" in names], P, Q, a, e, noise, 40, steel=p[metal][::7], hands=np.clip(g, 0, 1), used=.7, keep=show.kept)
        c[wood] = np.clip(W_, 0, 235); show.wood(wood, AO)
    if lea.any():
        q = p[lea]; h = .70 + .42 * noise(q, 45, 81) + .16 * noise(q, 900, 82); r = SF.ss(1.2, .1, d[lea] * 1e3) * SF.ss(.3, .7, noise(q, 190, 83))
        c[lea] = np.array([74., 46, 30]) * h[:, None] * (.4 + .6 * AO[lea])[:, None] + np.array([52., 40, 30]) * r[:, None] + (SF._studio_spec(n[lea], np.full(len(q), .5)) * 16)[:, None]; show.tell(lea, .08 * (.7 + .5 * noise(q, 45, 81)) * AO[lea], .62)
    if FOLD:                                                              # rubbed by the folded stock: dark in the dents, scuffed beside the butt's mark
        lw, zb = is_("wood_stock") & (n[:, 0] < -.3), ZB(2812) + 110.0
        q = np.exp(-(((z - zb - (y - 26) * .03) / 1.5) ** 2)) * ((y > 12) & (y < 41)); q2 = np.exp(-(((z - zb + 5) / 7) ** 2)) * SF.ss(12, 20, y) * SF.ss(44, 36, y) * SF.ss(.35, .7, noise(p, 260, 97))
        q3 = np.exp(-(((z - ZB(2820)) / 1.6) ** 2)); k_ = np.clip(.55 * q + .28 * q2 + .35 * q3, 0, .7); c[lw] *= (1 - k_[lw])[:, None]; show.deeper(lw, (.25 * q + .15 * q3)[lw]); b_ = (np.exp(-(((z - ZB(3452)) / 1.3) ** 2)) * SF.ss(.25, .6, noise(p, 210, 98)) * .42)[lw]; d_ = (np.exp(-(((z - ZB(3431)) / 2.2) ** 2)) * .42)[lw]; c[lw] = mix(c[lw] * (1 - d_)[:, None], np.array([150., 112, 78]) * np.ones((int(lw.sum()), 1)), b_)
    show.hole(c, dark, (12, 12, 13))
    for z_ in (ZA(1061) + 9.5, ZA(1061) + 20.5):
        q = np.hypot(z - z_, np.abs(x) - 9.4); i = is_("wood_hguard") & (n[:, 1] > .1) & (y > WOOD + 1) & (q < 2.5); c[i] = np.where((q[i] < 1.8)[:, None], np.array([58., 57, 54]) * (.7 + .5 * AO[i])[:, None], c[i] * .35); show.deeper(i, .2 * (q[i] >= 1.8)); i &= q < 1.8; show.tell(i, .30 * AO[i] ** .8, .50)

    def mark(s, U, V, ratio, where, k_=.7, col=(150, 149, 145), font=None):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            t = SF.stamp(s, U[i], V[i], ratio, font) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t); show.deeper(i, .17 * t)
    tp = n[:, 1] > .25
    top_ = lambda w, z1, h: ((x + w) / (2 * w), (z1 - z) / h, 2 * w / h)                                # read from behind
    rc = is_("receiver") & tp
    zs = 91.0 if not LATE else 84.0
    mark("INLAND DIV.", *top_(8.0, zs - 1.0, 2.7), rc); mark({"m1": "5247196", "m1a1": "317333", "m2": "7360428"}[VAR][:7], *top_(7.4, zs - 5.0, 3.6), rc)
    ring = is_("receiver") & (n[:, 1] > .2) & (z > 204)
    mark("U.S. CARBINE", *top_(8.6, 220.5, 4.2), ring); mark("CAL. .30 " + ("M2" if LATE else "M1"), *top_(8.6, 214.0, 4.2), ring)
    if FOLD:                                                               # inspector's P in a circle at the rear of the grip
        k = is_("wood_grip") & (n[:, 2] < -.5); u, v = x / 5.0, (y + 28) / 5.0; r = np.hypot(u, v); i = k & (np.abs(r - 1) < .09); c[i] *= .5; show.deeper(i, .2)
        i = k & (np.abs(u) < .55) & (np.abs(v) < .62)
        if i.any(): t = SF.stamp("P", (u[i] + .55) / 1.1, (.62 - v[i]) / 1.24, 1.1 / 1.24, None); c[i] *= (1 - .5 * t)[:, None]; show.deeper(i, .2 * t)
    else:                                                                  # ordnance mark on the right of the butt
        k = is_("wood_stock") & (n[:, 0] > .6); zc, yc = A((276, 292)); u, v = (z - zc) / 7.5, (y - yc) / 7.5; r = np.hypot(u, v); i = k & ((np.abs(r - 1) < .05) | (np.abs(r - .80) < .035)); c[i] *= .62; show.deeper(i, .2)
        for s_ in (-1, 1): i = k & (r < .74) & (np.abs(u * .5 * s_ + v * .866) < .07); c[i] *= .62; show.deeper(i, .2)
    return np.clip(c, 0, 255)
