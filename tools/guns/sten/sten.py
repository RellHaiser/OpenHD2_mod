"""sten.py : Sten Mk 2, Mk 2(S), Mk 5 and Mk 6(S), made new from a photos 2026-12-27, at real size (762 mm; the silenced ones about 910). ST_VARIANT = mk2 | mk2s | mk5 | mk6s.
Drawn in the pixels of mk2_parts.png (right side, level, 0.3237 mm a pixel): G(X, Y). Other photos turned into them: F() = mk2_right.png (whole gun), M5() = mk5_right.png.
Silencers: lengths from mk2s_mk6s_right and mk6s_awm_right, shape from mk2s_front. Millimetres, x right, y up, z to the muzzle, bore at y = 49.3; the game's gun points to -z and lies at x = -3.5.
The trigger lies where the game's finger is, the sights where its aiming eye is; so the magazine is 54 mm further back than the game's (its Sten is 1.3 times too long): sten_clips.py. The bolt is drawn at the rear (it fires from the open bolt).
Narrower than life for the game's hand: pistol grip 25 mm."""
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

VAR = os.environ.get("ST_VARIANT", "mk2")
assert VAR in ("mk2", "mk2s", "mk5", "mk6s")
W5, SIL = VAR in ("mk5", "mk6s"), VAR in ("mk2s", "mk6s")                 # wooden stock and grip; silencer
ROOTS = {"mk2": "w_sten", "mk2s": "w_stensil", "mk5": "w_stenmk5", "mk6s": "w_stenmk6s"}
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ("inner",)
FLATCOL = (12, 12, 13)
TEXEL = {"rsight": 2.6, "fsight": 2.0, "cap": 1.9, "casing": 1.15, "sleeve": 1.0, "hous": .9, "catch": 1.0, "box": .9, "cover": .9, "guard": .7, "stock": .35, "brack": .8, "wood_butt": .4, "bplate": .3, "wood_grip": .8, "socket": .6, "nut": .7, "barrel": .6,
         "mag": .6, "round": .8, "bolt": .7, "coil": .3, "coil2": .3, "handle": 1.3, "pin": 1.0, "wire": .8, "weld": 1.0, "swivel": .4, "sil": .55, "wrap": .8, "lace": .5, "seat": .9}
GAIN = (1.0, 1.0)
CREASE = {"wood_butt": 30, "wood_grip": 34, "wrap": 50, "coil": 85, "coil2": 85, "lace": 85, "wire": 80, "stock": 60}

K = .3237
XC = -.0035
H = 29.5                                                                # sight line above the bore
SIGHT = 78.8                                                            # height of the game's eye when it aims
AX = SIGHT - H
ZT = -103.0                                                             # where the trigger lies
XT = 300 if W5 else 200                                                 # its column
bore = lambda X: 183.8 + .0018 * X
Z = lambda X: ZT + (X - XT) * K
G = lambda q: (Z(q[0]), AX - (q[1] - bore(q[0])) * K)
Y = lambda Yy, X=400: G((X, Yy))[1]
O.setup(G, Z, Y)


def F(X, Yy):
    """mk2_right.png -> the drawing's pixels."""
    a = 45 + (X - 593) * 1.5596
    return a, bore(a) + (Yy - (145.5 - (X - 640) * .002)) * 1.5596


def M5(X, Yy):
    """mk5_right.png."""
    a = 781 + (X - 1005) * 1.5755
    return a, bore(a) + (Yy - (153.5 - (X - 640) * .0105)) * 1.5755


TRAVEL = 95.0                                                           # the bolt's way
HX = 662                                                                # handle's column when the bolt is forward
HAND_Z = Z(HX) - TRAVEL
RC, RS, RN, WH, WMAG, WB, GW = 19.0, 21.2, 18.2, 13.0, 10.8, 11.4, 12.5  # radii: casing, magazine housing's sleeve, barrel nut; half widths: magazine housing, magazine, mechanism's box, pistol grip
SLOT = 24.0                                                             # the cocking slot lies so many degrees above the right side
MZ0, MZ1 = Z(856), Z(967)                                               # magazine
MEND = -244.0                                                           # its outer end (x)
S0, S1, S2, N1 = Z(781), Z(1020), Z(1085), Z(1310)                      # sleeve, front end of the casing, barrel nut
WRAP = (S2 + 4, S2 + 168)
ZS = S2 + 306                                                           # silencer's end
MUZ = ZS if SIL else Z(M5(1545, 0)[0]) if W5 else Z(1550)
PIN = G((210, 338)) if not W5 else G(M5(707, 256))


def _to_fpv(p, n):
    p, n = np.array(p, float), np.array(n, float)
    return np.c_[XC - p[:, 0], p[:, 1], -p[:, 2]], np.c_[-n[:, 0], n[:, 1], -n[:, 2]]


FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None, "gunlock": ["bolt", "handle", "coil2"], "cock": ["trigger"], "magazine": ["mag", "round"]}),
          "world": (lambda p, n: (np.array(p, float), np.array(n, float)), {ROOTS[VAR]: None, "mag3": ["w_mag"]})}

if W5:
    BOX = [M5(*q) for q in ((587, 192), (850, 184), (850, 236), (838, 246), (802, 248), (776, 261), (740, 262), (587, 262))]
    COVER = [M5(*q) for q in ((834, 183), (1000, 176), (1001, 190), (996, 205), (984, 218), (960, 232), (920, 253), (888, 268), (862, 277), (836, 281), (812, 280), (790, 275), (766, 265), (752, 260), (764, 252), (790, 250), (798, 238), (828, 235), (838, 226), (838, 200))]
    GUARD = [M5(*q) for q in ((663, 258), (667, 272), (667, 300), (670, 315), (679, 326), (694, 332), (726, 333), (744, 328), (757, 316), (764, 300), (765, 284), (764, 260))]
    TRIG = [M5(*q) for q in ((690, 254), (713, 254), (712, 266), (707, 284), (706, 300), (709, 316), (705, 316), (699, 310), (696, 298), (697, 284), (694, 268))]
    GRIP = [M5(*q) for q in ((603, 252), (661, 252), (661, 275), (661, 300), (663, 316), (657, 330), (654, 344), (656, 354), (657, 366), (655, 376), (659, 386), (663, 397), (660, 407), (663, 418), (669, 431), (670, 446), (664, 459), (648, 467), (624, 471), (600, 468), (583, 460), (575, 447), (576, 420), (578, 385), (579, 352), (581, 328), (588, 309), (594, 294), (599, 276))]
    BUTT = [M5(*q) for q in ((544, 197), (546, 266), (529, 270), (490, 277), (450, 288), (400, 304), (350, 321), (300, 338), (250, 355), (200, 372), (150, 390), (112, 408), (94, 424), (86, 434), (80, 426), (75, 404), (70, 370), (65, 330), (60, 292), (54, 252), (47, 219), (60, 211), (78, 206), (110, 204), (200, 206), (300, 208), (380, 208), (440, 206), (490, 201), (514, 199))]
else:
    BOX = [(98, 232), (434, 228), (434, 316), (416, 326), (352, 326), (330, 344), (304, 351), (98, 351)]
    COVER = [(417, 228), (724, 226), (720, 238), (680, 262), (640, 284), (600, 306), (560, 328), (540, 340), (510, 356), (480, 370), (450, 379), (410, 383), (375, 381), (340, 373), (314, 361), (302, 352), (312, 340), (334, 322), (346, 315), (404, 315), (416, 306), (421, 292)]
    GUARD = [(131, 346), (139, 364), (141, 384), (141, 428), (147, 443), (161, 452), (180, 454), (264, 454), (283, 452), (296, 442), (301, 427), (301, 384), (299, 366), (289, 346)]
    TRIG = [(184, 345), (213, 345), (212, 370), (207, 400), (207, 424), (215, 439), (207, 442), (199, 437), (194, 426), (192, 404), (189, 376)]
STUD = M5(869, 0)[0] if W5 else 462                                     # the pin between casing and mechanism
KNOB = M5(800, 210) if W5 else (352, 272)                               # change lever


def rad(e, a, z=0.0):
    """Something built upwards round the axis x = 0, y = 0, turned a degrees up from the right side and laid on the bore."""
    return "(%s) | rot(%.3f,0,0)" % (e, 90 - a) + at(0, AX, z)


def polar(r, a):
    return r * math.cos(math.radians(a)), AX + r * math.sin(math.radians(a))


def sector(r0, r1, a0, a1, n=8):
    """Part of a ring round the bore, as a section (x, y)."""
    A = np.linspace(a0, a1, n)
    return [polar(r1, a) for a in A] + [polar(r0, a) for a in A[::-1]]


def box(z0, z1, x0, x1, y0, y1):
    q = [(z0, y0), (z1, y0), (z1, y1), (z0, y1)]
    return across([(x0, q), (x1, q)])


def stadium(z0, z1, w, n=6):
    """(x, z) with round ends."""
    return [(w * math.cos(t), z1 - w + w * math.sin(t)) for t in np.linspace(0, math.pi, n)] + [(w * math.cos(t), z0 + w + w * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, n)]


def span(P, z):
    y = []
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        if (a - z) * (c - z) <= 0 and a != c:
            y.append(b + (d - b) * (z - a) / (c - a))
    return max(y), min(y)


def oval(yt, yb, w, n=30, e=2.4, narrow=0.):
    c, h, o = (yt + yb) / 2, (yt - yb) / 2, []
    for j in range(n):
        a = (j + .5) * 2 * math.pi / n
        C_, S_ = math.cos(a), math.sin(a)
        s = math.copysign(abs(S_) ** (2 / e), S_)
        o.append((w * (1 - narrow * max(s, -.3)) * math.copysign(abs(C_) ** (2 / e), C_), c + h * s))
    return o


def dome(P, name, q, r, s, x0, x1, n=16):
    z, y = q
    P.part(name, across(sorted([(s * x0, circ(z, y, r, n)), (s * (x1 - r * .22), circ(z, y, r, n)), (s * (x1 - r * .06), circ(z, y, r * .84, n)), (s * x1, circ(z, y, r * .5, n))], key=lambda t: t[0])))


def smooth_path(q, k):
    import cast as CA
    return CA.smooth([G(u) for u in q], k)


def weld(P, z0, z1, a, w, h, seed, n=9):
    """A melted bead along the casing, at the angle a."""
    r = np.random.RandomState(seed)
    R = []
    for i, z in enumerate(np.linspace(z0, z1, n)):
        t = .55 if i in (0, n - 1) else 1.0
        ww, hh, da = w * t * (.86 + .3 * r.rand()), h * t * (.7 + .6 * r.rand()), 2.2 * (r.rand() - .5)
        c = [(RC - 1.6, -ww), (RC + hh * .55, -ww * .72), (RC + hh, -ww * .2), (RC + hh * .95, ww * .3), (RC + hh * .5, ww * .78), (RC - 1.6, ww)]
        R.append((z, [polar(q, a + da + math.degrees(v / RC)) for q, v in c]))
    P.part("weld", along(R))


def helix(z0, z1, r, turns, wire, n=11, segs=5, ph=0.):
    m = int(turns * n) + 1
    return tube([(r * math.cos(ph + 2 * math.pi * turns * i / (m - 1)), AX + r * math.sin(ph + 2 * math.pi * turns * i / (m - 1)), z0 + (z1 - z0) * i / (m - 1)) for i in range(m)], wire, segs)


# ---- the canvas round the silencer
A_SEAM = -32.0


def wrap_r(a, z):
    """Radius of the canvas at an angle: hems along the laced seam, folds, ends pulled in."""
    d = (a - A_SEAM + 180) % 360 - 180
    t = (z - WRAP[0]) / (WRAP[1] - WRAP[0])
    r = 22.2 + .35 * math.sin(math.radians(a * 3) + t * 9) + .3 * math.sin(math.radians(a * 5 + 40) - t * 17) + .25 * math.sin(math.radians(2 * a) + t * 31)
    hem = math.exp(-((abs(d) - 9.5) / 4.2) ** 4)
    r += 1.35 * hem * (1 + .35 * math.sin(t * 2 * math.pi * 7 + (0 if d > 0 else 2)))
    if abs(d) < 4.2:
        r -= 2.0 * (1 - (abs(d) / 4.2) ** 2)
    return r - .5 * max(0, 1 - min(t, 1 - t) / .012) - (.35 * math.exp(-((min(t, 1 - t) - .035) / .012) ** 2))


def wrap_mesh(P, fine):
    A = [A_SEAM + d for d in ((-180, -165, -150, -135, -120, -105, -90, -75, -60, -46, -34, -25, -18, -14, -9.5, -6, -4.2, -2, 0, 2, 4.2, 6, 9.5, 14, 18, 25, 34, 46, 60, 75, 90, 105, 120, 135, 150, 165) if fine else (-180, -135, -90, -50, -14, 14, 50, 90, 135))]
    T = (0, .012, .03, .05, .12, .19, .26, .33, .40, .47, .54, .61, .68, .75, .82, .88, .95, .97, .988, 1) if fine else (0, .5, 1)
    P.part("wrap", along([(WRAP[0] + (WRAP[1] - WRAP[0]) * t, [polar(wrap_r(a, WRAP[0] + (WRAP[1] - WRAP[0]) * t), a) for a in A]) for t in T]))


EYES = [WRAP[0] + 9 + (WRAP[1] - WRAP[0] - 18) * i / 7 for i in range(8)]


def lace(P):
    """One cord, up through an eyelet, across the seam and down on the other side, on to the next."""
    for i, z in enumerate(EYES):
        q = []
        for t in np.linspace(-1, 1, 7):
            a = A_SEAM + 11.5 * t
            q.append((*polar(24.0 - 1.9 * abs(t) ** 4 + .5 * (1 - t * t), a), z + 1.2 * t))
        P.part("lace", tube(q, .95, 6))
        if i < 7:
            q = []
            for t in np.linspace(-1, 1, 7):
                a = A_SEAM - 11.5 * t
                q.append((*polar(23.1 - 1.4 * abs(t) ** 4, a), z + (EYES[1] - EYES[0]) * (t + 1) / 2 + 1.0))
            P.part("lace", tube(q, .85, 6))
    e = [(*polar(24.2, A_SEAM + 11), EYES[7]), (*polar(27, A_SEAM + 4), EYES[7] + 5), (*polar(28, A_SEAM - 8), EYES[7] + 7), (*polar(29, A_SEAM - 16), EYES[7] + 3), (*polar(31, A_SEAM - 20), EYES[7] - 5)]
    P.part("lace", tube(e, .85, 6))


# ---- stocks and grip
LOOP = [(604, 193), (586, 193), (573, 193.5), (556, 199), (530, 214), (505, 230), (485, 244), (469, 253), (450, 257), (430, 252), (405, 243), (386, 237), (368, 235), (340, 236), (250, 243.5), (150, 254), (84, 261), (68, 266), (59, 277), (60, 297), (74, 360), (89, 428), (95, 450), (104, 464), (122, 467), (145, 459), (250, 411), (400, 344), (500, 299), (560, 275), (582, 267), (604, 257)]


def loop_stock(P):
    """Bent from a U-section: a groove runs along the inner side."""
    q = smooth_path([F(*u) for u in LOOP], 3)
    p = np.array(q)
    keep = [0]
    for i in range(1, len(p) - 1):
        d0, d1 = p[i] - p[keep[-1]], p[i + 1] - p[i]
        t = abs(math.degrees(math.atan2(d0[0] * d1[1] - d0[1] * d1[0], d0 @ d1)))
        if np.linalg.norm(d0) > 22 or (t > 4 and np.linalg.norm(d0) > 2.6):
            keep.append(i)
    p = p[keep + [len(p) - 1]]
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    c = p.mean(0)
    n *= np.sign(((c - p) * n).sum(1).sum())
    P.part("stock", tube([(0, y, z) for z, y in p], 5.6, 14), tube([(0, y, z) for z, y in (p + n * 4.7)[5:-3]], 3.1, 8))


def bracket(P):
    """Plate that slides on behind the mechanism."""
    if W5:
        q = [M5(*u) for u in ((577, 190), (587, 188), (588, 286), (583, 285), (577, 280))]
        P.part("brack", body(pts(q, .8, 2), -12.4, 12.4, .5))
        P.part("brack", body(pts([M5(*u) for u in ((548, 194), (579, 196), (579, 268), (571, 264), (556, 262))], .8, 2), -6.0, 6.0, .7))
        so = [M5(*u) for u in ((512, 197.5), (553, 192), (570, 263), (528, 272.5))]
        P.part("socket", body(pts(so, .8, 2), -14.6, 14.6, 2.2, 3))
    else:
        P.part("brack", body(pts([F(*u) for u in ((600, 183), (628, 181), (628, 268), (606, 268), (600, 262))], .8, 2), -9.0, 9.0, .8))
        P.part("brack", body(pts([F(*u) for u in ((612, 254), (641, 254), (640, 262), (633, 268), (612, 268))], .8, 2), -5.0, 5.0, .6))
        for (u, v), h in (((602, 193), 7.4), ((603, 258), 7.8)):
            z, y = G(F(u, v))
            P.part("weld", along([(z - 5.5, circ(0, y, 5.7, 14)), (z - 3, circ(.5, y + .4, h * .93, 14)), (z - .4, circ(-.4, y - .3, h * 1.04, 14)), (z + 1.6, circ(.3, y, h * .8, 14))]))


BW_ = [(47, 19.6), (150, 19.4), (300, 17.6), (420, 15.4), (530, 13.6)]
BW = lambda z: float(np.interp(z, [Z(M5(a, 0)[0]) for a, _ in BW_], [b for _, b in BW_]))


def butt(P, n=36):
    b = [G(q) for q in BUTT]
    zz = [q[0] for q in b]
    z0, z1 = min(zz), max(zz)
    s = [z0 + 2.2, z0 + 4] + [z0 + (z1 - z0) * t for t in (.035, .06, .085, .11, .16, .26, .40, .55, .70, .84, .95)] + [z1 - 5]
    R = [(z, oval(*span(b, z), BW(z), n, 2.8, .06)) for z in s]
    P.part("wood_butt", along(R))
    # brass plate along the rear edge
    f = [(q[1], q[0]) for q in b]
    back = [q for q in b if q[0] < z0 + 22]
    y0, y1 = min(q[1] for q in back) + .4, max(q[1] for q in back) - .4
    R = []
    for t in [0, .012, .04, .09] + list(np.linspace(.17, .83, 7)) + [.92, .97, .992, 1.0]:
        y = y0 + (y1 - y0) * t
        z = span(f, y)[1]
        w = 19.8 * (1 - abs(2 * t - 1) ** 7) ** .5 + 5.0 * abs(2 * t - 1) ** 7
        R.append((y, [(-w, z + 3.2), (-w, z + .4), (-w + 1.0, z - .7), (w - 1.0, z - .7), (w, z + .4), (w, z + 3.2)]))
    P.part("bplate", vertical(R))
    for y in (y0 + 17, y1 - 21):
        z = span(f, y)[1] - .7
        P.part("pin", along([(z - .5, circ(0, y, 3.6, 16)), (z + 1, circ(0, y, 4.2, 16))]))
    z, y = G(M5(177, 200))
    P.part("swivel", vertical([(y - 6, circ(0, z, 2.6, 10)), (y - 1, circ(0, z, 2.6, 10))]))
    P.part("swivel", tube([(5.6 * math.sin(a), y + 2.4, z + 6.2 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 15)], 1.4, 6))


def grip(P, n=32, m=34):
    g = O.soft(GRIP, 1.4, 2, 2)
    f = [(b, a) for a, b in g]
    y0, y1 = min(q[1] for q in g), max(q[1] for q in g)
    R = []
    for t in [.002, .008, .02, .04, .07] + list(np.linspace(.11, .97, m - 7)) + [.99, .998]:
        y = y0 + (y1 - y0) * t
        hi, lo = span(f, y)
        w = GW * float(np.interp(t, [0, .008, .03, .08, .10, .18, .35, .55, .72, .85, 1], [.40, .58, .78, .92, .93, 1.0, .98, .95, .93, .86, .86]))
        R.append((y, [(x, z) for x, z in oval(hi, lo, w, n, 2.35)]))
    P.part("wood_grip", vertical(R))


def strap(q, t, h):
    """The guard: a strip t thick and 2 h wide, its edges rounded."""
    p = np.array(O.smooth(q, 2))
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], -1) / np.linalg.norm(g, axis=1)[:, None]
    s = lambda w: [tuple(v) for v in p + n * w / 2] + [tuple(v) for v in (p - n * w / 2)[::-1]]
    return across([(-h, s(t * .5)), (-h + .7, s(t)), (h - .7, s(t)), (h, s(t * .5))])


def script():
    P = Script()
    # ---- casing with the cocking slot, the safety notch above it, ejection port, magazine opening
    slot = rad(vertical([(9, stadium(Z(199), Z(691), 4.3)), (30, stadium(Z(199), Z(691), 4.3))]), SLOT)
    notch = [along([(Z(303), sector(12, 30, SLOT, 78)), (Z(356), sector(12, 30, SLOT, 78))]), along([(Z(282), sector(12, 30, SLOT, 39, 4)), (Z(304), sector(12, 30, SLOT, 62, 4))])]
    p0, p1 = S0 + 6.4, S0 + 66.6
    port = round_poly([(p0, AX - 13.6), (p1, AX - 13.6), (p1, AX + 11.6), (p0, AX + 11.6)], [4.5, 1.2, 1.2, 4.5], 3)
    pcut, well = across([(5, port), (40, port)]), box(Z(853), Z(970), -60, -9, AX - 11.4, AX + 11.4)
    P.part("casing", turn_z([(Z(97), RC), (S2 - .6, RC)], 52, 0, AX), turn_z([(Z(90), 17.0), (S2 + 3, 17.0)], 40, 0, AX), slot, *notch, pcut, well)
    P.part("casing", turn_z([(Z(99), 19.9), (Z(101), 20.6), (Z(126), 20.6), (Z(128), 20.0), (Z(149), 20.0), (Z(151), 19.2)], 48, 0, AX), turn_z([(Z(90), 17.6), (Z(160), 17.6)], 40, 0, AX))
    P.part("sleeve", turn_z([(S0, RS - .5), (S0 + .6, RS), (S1 - .6, RS), (S1, RS - .5)], 52, 0, AX), turn_z([(S0 - 2, 18.4), (S1 + 2, 18.4)], 40, 0, AX), pcut, well)
    # ---- end cap: drum with a boss, the casing's lug over its upper half
    P.part("cap", turn_z([(Z(76), 15.6), (Z(79), 17.4), (Z(99), 17.4)], 40, 0, AX)); P.part("cap", turn_z([(Z(66), 4.6), (Z(68), 5.6), (Z(77), 5.6)], 20, 0, AX))
    a = lambda z, r: (z, sector(17.7, r, -8, 188, 20))
    P.part("cap", along([a(Z(47), 20.6), a(Z(52), 22.2), a(Z(62), 23.0), a(Z(98), 23.0), a(Z(103), 21.6)]))
    P.part("cap", along([(Z(77), sector(17.2, 20.6, 190, 350, 14)), (Z(100), sector(17.2, 20.6, 190, 350, 14))]))
    # ---- rear sight: an ear with a small hole
    e0, e1 = Z(105), Z(120)
    ear = [(6.6, AX + 17), (6.2, AX + 21.5), (5.0, AX + 25)] + [(4.9 * math.cos(t), SIGHT + 4.9 * math.sin(t)) for t in np.linspace(0, math.pi, 11)] + [(-5.0, AX + 25), (-6.2, AX + 21.5), (-6.6, AX + 17)]
    P.part("rsight", along([(e0, SH.inset(ear, .5)), (e0 + .5, ear), (e1 - .5, ear), (e1, SH.inset(ear, .5))]), turn_z([(e0 - 1, 1.75), (e1 + 1, 1.75)], 18, 0, SIGHT))
    # ---- mechanism: rear box, front cover standing a little proud, pins, change lever, sear spring's wire
    P.part("box", body(pts(BOX, .7, 2), -WB, WB, .7))
    P.part("cover", body(soft(COVER, .7, 2, 2), -WB - .9, WB + .9, 1.0, 2))
    z, y = G(KNOB)
    P.part("pin", across([(-WB - 5.4, circ(z, y, 5.6, 24)), (-WB - 4.9, circ(z, y, 6.1, 24)), (WB + 5.6, circ(z, y, 6.1, 24)), (WB + 6.1, circ(z, y, 5.6, 24))]))
    zs = Z(STUD)
    for s in (-1, 1):
        q = [(zs - 4.6, AX - 16), (zs + 4.6, AX - 16), (zs + 4.6, AX - 25.6), (zs + 3.2, AX - 28.2), (zs, AX - 29.2), (zs - 3.2, AX - 28.2), (zs - 4.6, AX - 25.6)]
        P.part("pin", across(sorted([(s * (WB + .2), q), (s * (WB + 2.6), q), (s * (WB + 3.8), SH.inset(q, 1.1))], key=lambda t: t[0])))
        weld(P, zs - 14, zs + 14, -50 if s > 0 else 230, 5.2, 2.0, 3 + s, 10)
    if W5:
        for s in (-1, 1):
            weld(P, Z(M5(615, 0)[0]), Z(M5(674, 0)[0]), -52 if s > 0 else 232, 4.6, 1.7, 11 + s, 8)
    w0, w1, w2 = (M5(698, 232), M5(766, 244), M5(790, 248)) if W5 else ((190, 304), (318, 331), (340, 338))
    (a0, b0), (a1, b1), (a2, b2) = G(w0), G(w1), G(w2)
    P.part("wire", tube([(WB - 1, b0 + .4, a0 - .6), (WB + 1.6, b0 + .2, a0 - .2), (WB + 2.2, b0 - .3, a0 + 2.0), (WB + 2.0, b1, a1)], 1.2, 7))
    P.part("wire", tube([(WB + 1.9, b1, a1 - 1), (WB + 1.9, b2, a2)], 2.0, 8))
    if W5:
        (a0, b0), (a1, b1) = G(M5(914, 201)), G(M5(938, 186)); P.part("wire", tube([(WB, b0, a0), (WB + 1.8, b0, a0 + .4), (WB + 2.0, b1, a1)], 1.0, 6))
    else:
        for s in (-1, 1): dome(P, "pin", G((543, 258)), 1.9, s, WB, WB + 1.3, 10)
    dome(P, "pin", (Z(628), AX - 9.5), 2.6, -1, 14, 17.8, 12)
    P.part("guard", strap(GUARD, 1.9, 7.4))
    P.part("trigger", body(soft(TRIG, .5, 2, 2), -3.4, 3.4, .8, 2))
    # ---- magazine housing on the left: box, catch with thumb piece and spring, turning lock at the front
    h0, h1, he = Z(846), Z(976), -67.7
    hq = round_poly([(h0, AX - WH), (h1, AX - WH), (h1, AX + WH), (h0, AX + WH)], 1.6, 2)
    P.part("hous", body(hq, he, -16, .5, 1, .5), box(Z(853), Z(970), he - 5, 5, AX - 11.4, AX + 11.4), box(Z(840), Z(869), -46, -28, AX - 20, AX - 11))
    r0 = h0 - 5.6
    P.part("catch", across([(he - 1.6, round_poly([(r0 + 1.6, AX - 11.5), (h0 + 3.0, AX - 11.5), (h0 + 3.0, AX + 11.5), (r0 + 1.6, AX + 11.5)], .6, 1)), (he - .4, round_poly([(r0, AX - 12.2), (h0 + 3.6, AX - 12.2), (h0 + 3.6, AX + 12.2), (r0, AX + 12.2)], .6, 1)), (he + 1.4, round_poly([(r0, AX - 12.2), (h0 + 3.6, AX - 12.2), (h0 + 3.6, AX + 12.2), (r0, AX + 12.2)], .6, 1))]))
    P.part("catch", across([(he + 1.2, round_poly([(r0, AX - 12.2), (r0 + 2.4, AX - 12.2), (r0 + 2.4, AX + 12.2), (r0, AX + 12.2)], .6, 1)), (-34, round_poly([(r0, AX - 12.2), (r0 + 2.4, AX - 12.2), (r0 + 2.4, AX + 12.2), (r0, AX + 12.2)], .6, 1)), (-31, round_poly([(r0, AX - 9), (r0 + 2.4, AX - 9), (r0 + 2.4, AX + 9), (r0, AX + 9)], .6, 1))]))
    tab = round_poly([(r0, AX + 11), (r0 + 2.2, AX + 11), (r0 + 2.2, AX + 20.6), (r0 + 15, AX + 20.6), (r0 + 15, AX + 22.8), (r0, AX + 22.8)], [.2, .4, 1.2, .4, .6, 2.6], 3)
    P.part("catch", body(tab, -56, -40, .5))
    P.part("coil", tube([(-48 + 3.6 * math.cos(t), AX + WH + .4 + 7.2 * t / (2 * math.pi * 4), r0 + 9.6 + 3.6 * math.sin(t)) for t in np.linspace(0, 2 * math.pi * 4, 42)], .7, 5))
    P.part("pin", along([(r0 - 3.4, circ(-45, AX, 2.0, 14)), (r0 - 2.6, circ(-45, AX, 3.6, 14)), (r0 + .4, circ(-45, AX, 4.0, 14))]))
    P.part("catch", across([(-45, circ(Z(858), AX - 12.4, 3.0, 14)), (-29, circ(Z(858), AX - 12.4, 3.0, 14))]))
    zl = Z(997)
    P.part("pin", across([(-58, circ(zl, AX, 2.7, 14)), (-20, circ(zl, AX, 2.7, 14)), (-15, circ(zl, AX, 2.0, 14))]))
    P.part("pin", across([(-61.6, circ(zl, AX, 9.0, 28)), (-61.0, circ(zl, AX, 9.8, 28)), (-59.4, circ(zl, AX, 9.8, 28)), (-58.8, circ(zl, AX, 9.0, 28))]))
    P.part("coil", tube([(-31 - 15.6 * t / (2 * math.pi * 8), AX + 4.2 * math.sin(t), zl + 4.2 * math.cos(t)) for t in np.linspace(0, 2 * math.pi * 8, 74)], .85, 5))
    P.part("catch", body(round_poly([(h1 - 1, AX - 7), (Z(1016), AX - 7), (Z(1016), AX + 7), (h1 - 1, AX + 7)], [.2, 2.4, 2.4, .2], 3), -52.6, -47.2, .5))
    P.part("catch", tube([(-29, AX, h1 - 1), (-29, AX, zl + 6), (-27, AX, Z(1036)), (-23.4, AX, Z(1044)), (-17.6, AX, Z(1045))], 1.7, 8))
    # ---- front sight
    z0, z1, zm = Z(1016), Z(1043), Z(1031)
    bl = lambda x: [(z0 + .6, AX + 17), (z1 - .6, AX + 17), (z1 - 1.4, AX + 21.6), (zm + 1.9 * x + .6, SIGHT - (1 - x) * 0), (zm - 1.9 * x - .6, SIGHT)]
    if not W5 or SIL:
        P.part("fsight", body(pts([(1016, 137), (1016, 126), (1020, 124), (1040, 124), (1043, 128), (1043, 137)], .5, 2), -4.6, 4.6, .6))
        side_ = [(z0 + .8, AX + 18), (z1 - 1.2, AX + 18), (z1 - 2.0, AX + 21), (zm + 3.0, SIGHT), (zm - 2.4, SIGHT), (zm - 3.2, AX + 24)]
        P.part("fsight", across([(-3.6, [(z, min(y, AX + 18) + max(0, y - AX - 18) * .22) for z, y in side_]), (-.75, side_), (.75, side_), (3.6, [(z, min(y, AX + 18) + max(0, y - AX - 18) * .22) for z, y in side_])]))
    # ---- barrel, nut with its holes or silencer
    if not SIL:
        ang = (22, 82, 142, 202, 262, 322) if W5 else (-8, 112, 232)
        zz = [Z(M5(1242, 0)[0]), Z(M5(1342, 0)[0])] if W5 else [Z(X) for X in (1134, 1208, 1283)]
        n1 = Z(M5(1360, 0)[0]) if W5 else N1
        P.part("nut", turn_z([(S2, RN - .5), (S2 + .5, RN), (n1 - .8, RN), (n1, RN - .6)], 54, 0, AX), turn_z([(S2 - 3, 16.6), (n1 + 3, 16.6)], 40, 0, AX), *[rad(vertical([(12, circ(0, z, 3.9, 16)), (24, circ(0, z, 3.9, 16))]), a) for a in ang for z in zz])
        P.part("seat", turn_z([(S2 - 2, 16.8), (S2 + 7, 16.8)], 36, 0, AX), turn_z([(S2 - 4, 7), (S2 + 9, 7)], 20, 0, AX))
    P.part("barrel", turn_z([(Z(969), 11.0), (Z(1000), 11.0), (Z(1002), 16.8), (Z(1040), 16.8)], 30, 0, AX), turn_z([(Z(960), 5.2), (Z(1060), 5.2)], 14, 0, AX))
    if W5 and not SIL:
        c = [Z(M5(X, 0)[0]) for X in (1386, 1395, 1454, 1468, 1487, 1545)]
        P.part("barrel", turn_z([(S2, 9.4), (c[0], 9.4), (c[0] + .8, 8.4), (c[1], 8.4), (c[1] + .5, 7.6), (c[5] - .8, 7.4), (c[5], 6.6)], 36, 0, AX), turn_z([(c[5] - 30, 4.4), (c[5] + 1, 4.5)], 18, 0, AX))
        for s in (-1, 1): P.part("barrel", body(round_poly([(c[3], AX - 3.4), (c[4], AX - 3.4), (c[4], AX + 3.8), (c[3], AX + 3.8)], .6, 1), *sorted((s * 5, s * 8.9)), .4))
        # front sight as on the No.4: a U of sheet with two ears round the blade
        s0, s1 = Z(M5(1411, 0)[0]), Z(M5(1452, 0)[0]); r_ = 9.4
        P.part("fsight", along([(s0, circ(0, AX, r_, 30)), (s1, circ(0, AX, r_, 30))]), turn_z([(s0 - 1, 7), (s1 + 1, 7)], 24, 0, AX))
        er = round_poly([(s0, AX), (s1, AX), (s1, AX + 36.4), (s0, AX + 36.4)], [0, 0, 5.0, 5.0], 5)
        for s in (-1, 1): P.part("fsight", body(er, *sorted((s * 7.2, s * r_)), .45), across([(-20, circ((s0 + s1) / 2 - .8, AX + 26.4, 7.3, 26)), (20, circ((s0 + s1) / 2 - .8, AX + 26.4, 7.3, 26))])); dome(P, "pin", (s1 - 6.4, AX + 13.2), 1.4 if s > 0 else 2.6, s, 9, 10.0, 12)
        P.part("fsight", body(round_poly([(s0 - 5, AX + 6), (s1, AX + 6), (s1, AX + 14.6), (s0 - 1, AX + 14.6), (s0 - 5, AX + 10)], .5, 1), -7.4, 7.4, .3))
        zb = (s0 + s1) / 2; P.part("fsight", body([(zb - 6, AX + 14), (zb + 6, AX + 14), (zb + 5, AX + 19), (zb - 5, AX + 19)], -5.2, 5.2, .4)); P.part("fsight", body([(zb - 4, AX + 18), (zb + 4, AX + 18), (zb + 2.4, SIGHT), (zb - 3.6, SIGHT)], -.75, .75, .15))
    elif not SIL:
        c1, c2 = Z(1475), Z(1550)
        P.part("barrel", turn_z([(S2, 8.6), (c1 - .6, 8.6), (c1, 8.0), (c1 + .1, 6.9), (c2 - .8, 6.9), (c2, 6.1)], 36, 0, AX), turn_z([(c2 - 30, 4.4), (c2 + 1, 4.5)], 18, 0, AX))
    else:
        P.part("sil", turn_z([(S2 + .2, 18.9), (S2 + .8, 19.7), (ZS - 5.4, 19.7), (ZS - 5.3, 19.0), (ZS - 4.5, 19.0), (ZS - 4.4, 19.7), (ZS - 1.0, 19.7), (ZS, 18.7)], 48, 0, AX), turn_z([(ZS - 16, 6.4), (ZS - 2.6, 6.4), (ZS + .5, 8.4)], 24, 0, AX), box(ZS - 2.2, ZS + 2, -30, 30, AX - 1.1, AX + 1.1))
        wrap_mesh(P, True); lace(P)
    P.part("inner", turn_z([((ZS if SIL else MUZ) - 14, 4.0), ((ZS if SIL else MUZ) - 13, 4.0)], 12, 0, AX)) if not SIL else P.part("inner", turn_z([(ZS - 15.5, 6.3), (ZS - 14.6, 6.3)], 14, 0, AX))
    # ---- bolt, handle, spring: one coil stays with the gun, a second goes with the bolt, so it opens out when the bolt runs forward
    zh = HAND_Z
    P.part("bolt", turn_z([(zh - 7, 14.6), (zh - 6, 16.2), (zh + 9, 16.2), (zh + 9.6, 14.8), (zh + 92, 14.8), (zh + 93, 16.2), (zh + 97, 16.2), (zh + 98, 15.4)], 36, 0, AX), turn_z([(zh + 96.4, 5.6), (zh + 100, 5.6)], 18, 0, AX), box(zh + 40, zh + 102, -30, -4, AX - 3.2, AX + 3.2))
    P.part("handle", rad(vertical([(12, circ(0, zh, 4.1, 20)), (21.4, circ(0, zh, 4.1, 20)), (23.0, circ(0, zh, 5.2, 20)), (25.4, circ(0, zh, 6.0, 20)), (28.4, circ(0, zh, 5.8, 20)), (31.0, circ(0, zh, 4.4, 20)), (33.4, circ(0, zh, 3.7, 20)), (36.4, circ(0, zh, 4.4, 20)), (38.6, circ(0, zh, 6.2, 20)), (39.4, circ(0, zh, 6.4, 20)), (40.6, circ(0, zh, 6.3, 20)), (41.4, circ(0, zh, 5.4, 20))]), SLOT))
    P.part("coil", helix(Z(103), zh - 6, 13.4, 9, 1.25)); P.part("coil2", helix(zh - 6 - 76, zh - 6, 12.9, 8, 1.25, ph=2.2))
    # ---- magazine: 32 rounds, on its side; a plate over its mouth end, ribs along the rear edge, floor plate
    mq = round_poly([(MZ0, AX - WMAG), (MZ1, AX - WMAG), (MZ1, AX + WMAG), (MZ0, AX + WMAG)], [1.0, 2.2, 2.2, 1.0], 3)
    lip = round_poly([(MZ0 + .4, AX - 7.6), (MZ1 - .4, AX - 7.6), (MZ1 - .4, AX + 7.6), (MZ0 + .4, AX + 7.6)], [1.0, 2.2, 2.2, 1.0], 3)
    rib = lambda s: box(MZ0 - 1, MZ0 + 1.1, MEND + 3, -40, AX + s * 5.4 - 1.5, AX + s * 5.4 + 1.5)
    P.part("mag", across([(MEND + 2.4, mq), (-28, mq), (-13.4, lip)]), rib(-1), rib(1), turn_z([(MZ0 - 5, 5.6), (MZ1 + 5, 5.6)], 18, -10.5, AX))
    fq = lambda d: round_poly([(MZ0 - 1.4 + d, AX - WMAG - .9 + d), (MZ1 + 1.4 - d, AX - WMAG - .9 + d), (MZ1 + 1.4 - d, AX + WMAG + .9 - d), (MZ0 - 1.4 + d, AX + WMAG + .9 - d)], [1.0, 2.2, 2.2, 1.0], 3)
    P.part("mag", across([(MEND, fq(.7)), (MEND + .7, fq(0)), (MEND + 3.2, fq(0)), (MEND + 3.6, fq(.5))])); P.part("pin_m" if False else "mag", across([(MEND - 1.5, circ((MZ0 + MZ1) / 2, AX, 2.2, 14)), (MEND - .8, circ((MZ0 + MZ1) / 2, AX, 3.1, 14)), (MEND + 1, circ((MZ0 + MZ1) / 2, AX, 3.2, 14))]))
    for s in (-1, 1): P.part("mag", body(round_poly([(MZ0 + 3.0, 0), (MZ1 - .2, 0), (MZ1 - .2, 1), (MZ0 + 3.0, 1)], 0) if False else round_poly([(MZ0 + 2.6, AX + s * (WMAG - .5) - .1), (MZ1 - 2.4, AX + s * (WMAG - .5) - .1), (MZ1 - 2.4, AX + s * (WMAG + .15) + .1 * 0 + (.55 if s > 0 else -.55)), (MZ0 + 2.6, AX + s * (WMAG + .15) + (.55 if s > 0 else -.55))][:: s], .2, 1), -88, -29, .3))
    P.part("round", turn_z([(MZ0 + 2.6, 4.3), (MZ0 + 3.0, 4.95), (MZ0 + 4.0, 4.95), (MZ0 + 4.3, 4.3), (MZ0 + 5.0, 4.3), (MZ0 + 5.5, 4.95), (MZ0 + 21.4, 4.85)], 16, -10.0, AX)); P.part("round", turn_z([(MZ0 + 21.2, 4.5), (MZ0 + 24.6, 4.3), (MZ0 + 28.4, 3.0), (MZ0 + 30.4, 1.6), (MZ0 + 31, .6)], 16, -10.0, AX))
    # ---- stock and grip
    bracket(P)
    if W5:
        butt(P); grip(P)
    else:
        loop_stock(P)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("st_%s%s.glb" % (VAR, "" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- carried model, four levels

def script_world(k):
    P = Script()
    n = (16, 10, 7, 5)[k]
    tol = (.8, 2.0, 4.5, 8.0)[k]
    Q = lambda q, t=1.0: SH.simp([G(u[:2]) for u in q], tol * t)
    b = lambda q, a, c, t=1.0: across([(a, Q(q, t)), (c, Q(q, t))])
    hz = [MZ0, MZ1]
    p0, p1 = S0 + 6.4, S0 + 66.6
    port = across([(8, [(p0, AX - 13), (p1, AX - 13), (p1, AX + 11), (p0, AX + 11)]), (40, [(p0, AX - 13), (p1, AX - 13), (p1, AX + 11), (p0, AX + 11)])])
    if k < 2:
        P.part("casing", turn_z([(Z(97), 20.2), (Z(149), 20.0), (Z(151), RC), (S0 + 1, RC)], n, 0, AX), *([rad(box(Z(200), Z(690), -4.2, 4.2, 14.5, 30), SLOT)] if k == 0 else []))
        P.part("sleeve", turn_z([(S0, RS), (S1, RS), (S1 + .3, RC), (S2, RC)], n, 0, AX), *([port] if k == 0 else []))
        P.part("cap", turn_z([(Z(47), 20.6), (Z(56), 22.4), (Z(101), 22.4)], n, 0, AX), *([box(Z(40), Z(76), -40, 40, 0, AX - 3)] if k == 0 else []))
    else:
        P.part("casing", turn_z([(Z(55), 20.8), (S0, 19.8), (S1, 20.6), (S2, RC)], n, 0, AX))
    sg = lambda w, y0, y1, z0, z1, m="rsight": P.part(m, across([(-w, [(z0, y0), (z1, y0), ((z0 + z1) / 2 + 1, y1), ((z0 + z1) / 2 - 1, y1)]), (w, [(z0, y0), (z1, y0), ((z0 + z1) / 2 + 1, y1), ((z0 + z1) / 2 - 1, y1)])]))
    if k < 3:
        P.part("rsight", box(Z(105), Z(120), -5.2, 5.2, AX + 17, SIGHT + 4.6))
    P.part("box", b(BOX, -WB, WB, .8) if k < 3 else across([(-WB, Q(BOX + [], 1.2)), (WB, Q(BOX, 1.2))]))
    P.part("cover", b(COVER, -WB - .8, WB + .8, .9))
    if k < 2:
        z, y = G(KNOB); P.part("pin", across([(-WB - 5, circ(z, y, 5.8, (8, 5)[k])), (WB + 5.6, circ(z, y, 5.8, (8, 5)[k]))]))
    if k == 0:
        zs = Z(STUD); P.part("weld", box(zs - 13, zs + 13, -14, 14, AX - 18, AX - 12)); P.part("trigger", b(TRIG, -3, 3))
        w0, w1 = (M5(698, 232), M5(790, 248)) if W5 else ((190, 304), (340, 338)); (a0, b0), (a1, b1) = G(w0), G(w1); P.part("wire", tube([(WB + 1.4, b0, a0), (WB + 1.4, b1, a1)], 1.4, 4))
    if k < 3:
        g = [G(u) for u in GUARD]; g = np.array(SH.simp(g, tol * .7))
        gg = np.gradient(g, axis=0); nn = np.stack([-gg[:, 1], gg[:, 0]], -1) / np.linalg.norm(gg, axis=1)[:, None]
        q = [tuple(v) for v in g + nn] + [tuple(v) for v in (g - nn)[::-1]]
        P.part("guard", across([(-7, q), (7, q)]))
    P.part("hous", box(Z(846) - (4 if k else 0), Z(976), -67.7, -14, AX - WH, AX + WH))
    if k == 0:
        r0 = Z(846) - 5.6
        P.part("catch", box(r0, Z(846) + 2, -69, -32, AX - 12, AX + 12)); P.part("catch", box(r0, r0 + 14, -56, -40, AX + 12, AX + 22))
        P.part("pin", across([(-61, circ(Z(997), AX, 9.6, 10)), (-58, circ(Z(997), AX, 9.6, 10))])); P.part("coil", across([(-58, circ(Z(997), AX, 4.4, 7)), (-15, circ(Z(997), AX, 4.4, 7))]))
        P.part("catch", box(Z(975), Z(1014), -52, -47, AX - 7, AX + 7))
    elif k == 1:
        P.part("catch", box(Z(840), Z(1008), -60, -44, AX - 7, AX + 17))
    if not W5 or SIL:
        if k < 3: P.part("fsight", across([(-1.4, [(Z(1018), AX + 17), (Z(1041), AX + 17), (Z(1036), SIGHT), (Z(1027), SIGHT)]), (1.4, [(Z(1018), AX + 17), (Z(1041), AX + 17), (Z(1036), SIGHT), (Z(1027), SIGHT)])]))
    if not SIL:
        n1 = Z(M5(1360, 0)[0]) if W5 else N1
        ang = (22, 82, 142, 202, 262, 322) if W5 else (-8, 112, 232)
        zz = [Z(M5(1242, 0)[0]), Z(M5(1342, 0)[0])] if W5 else [Z(X) for X in (1134, 1208, 1283)]
        P.part("nut", turn_z([(S2, RN), (n1, RN)], n, 0, AX), *([turn_z([(n1 - 6, 15.8), (n1 + 1, 16.4)], 12, 0, AX)] if k == 0 else []))
        r1, r2 = (8.4, 7.4) if W5 else (8.6, 6.9)
        c1 = Z(M5(1395, 0)[0]) if W5 else Z(1475)
        P.part("barrel", turn_z([(n1 - 7, r1), (c1, r1), (c1 + .2, r2), (MUZ, r2)] if k < 2 else [(n1 - 7, r1), (MUZ, r2)], max(5, n - 6), 0, AX))
        if W5 and k < 3:
            s0, s1 = Z(M5(1411, 0)[0]), Z(M5(1452, 0)[0])
            if k < 2:
                for s in (-1, 1): P.part("fsight", box(s0, s1, *sorted((s * 7.0, s * 9.4)), AX - 7, AX + 36), *([across([(-20, circ((s0 + s1) / 2, AX + 26.4, 7.2, 8)), (20, circ((s0 + s1) / 2, AX + 26.4, 7.2, 8))])] if k == 0 else []))
                P.part("fsight", box(s0, s1, -8, 8, AX - 9, AX + 14)); P.part("fsight", box((s0 + s1) / 2 - 3, (s0 + s1) / 2 + 3, -1, 1, AX + 13, SIGHT))
            else:
                P.part("fsight", box(s0, s1, -9, 9, AX - 8, AX + 35))
    else:
        P.part("sil", turn_z([(S2, 19.7), (ZS - 1, 19.7), (ZS, 18.8)] if k < 2 else [(S2, 19.7), (ZS, 19.4)], n, 0, AX), *([turn_z([(ZS - 8, 6.2), (ZS + 1, 7.4)], 10, 0, AX)] if k == 0 else []))
        if k == 0:
            wrap_mesh(P, False)
            P.part("lace", along([(z, [polar(21, A_SEAM - 9), polar(24.4, A_SEAM - 8), polar(24.8, A_SEAM + 8), polar(21, A_SEAM + 9)]) for z in (EYES[0] - 4, EYES[-1] + 4)]))
        else:
            P.part("wrap", turn_z([(WRAP[0], 22.6), (WRAP[1], 22.8)], n, 0, AX))
    if k == 0:
        P.part("bolt", turn_z([(HAND_Z - 6, 15.4), (HAND_Z + 97, 15.4)], 10, 0, AX))
    if k < 2:
        P.part("handle", rad(vertical([(14, circ(0, HAND_Z, 4.4, (7, 5)[k])), (41, circ(0, HAND_Z, 5.8, (7, 5)[k]))]), SLOT))
    # ---- stock and grip
    if W5:
        P.part("brack", b([M5(*u) for u in ((512, 197), (588, 190), (588, 286), (570, 266), (528, 272))], -12.4, 12.4, .6))
        gq = Q(GRIP, .9)
        P.part("wood_grip", across([(-GW, SH.inset(gq, 4.4)), (-GW * .55, gq), (GW * .55, gq), (GW, SH.inset(gq, 4.4))] if k == 0 else [(-GW * .85, gq), (GW * .85, gq)]))
        bq = [G(q) for q in BUTT]; zz = [q[0] for q in bq]; a, c = min(zz), max(zz)
        S_ = [a + .5] + [a + (c - a) * t for t in ((.09, .3, .55, .78), (.1, .5, .75), (.1, .6), (.1,))[k]] + [c - 6]
        P.part("wood_butt", along([(z, oval(*span(bq, max(z, a + 21)), BW(z), (14, 9, 6, 4)[k], 2.7, .06)) for z in S_]))
        if k == 0:
            u, v = span(bq, a + 21); P.part("bplate", along([(a - 1.0, oval(u + .2, v - .2, 19.4, 12, 2.8, .06)), (a + 2.4, oval(u + .5, v - .5, 20.0, 12, 2.8, .06))]))
    else:
        P.part("brack", b([F(*u) for u in ((600, 182), (630, 181), (630, 268), (600, 268))], -9, 9, .3))
        p = np.array(SH.simp([G(F(*u)) for u in LOOP], (1.6, 3.0, 5.0, 9.0)[k]))
        P.part("stock", tube([(0, y, z) for z, y in p], (5.6, 5.6, 5.8, 6.2)[k], (7, 5, 4, 3)[k]))
    # ---- magazine
    P.part("w_mag", body([(MZ0, AX - WMAG), (MZ1, AX - WMAG), (MZ1, AX + WMAG), (MZ0, AX + WMAG)], MEND, -24, .9 if k == 0 else 0))
    return P.text()


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """Black paint over phosphate, rubbed through on the edges (Mk 2 and the silenced ones); the Mk 5 worn to bare grey steel, as in the photos. Canvas, reddish wood, brass."""
    import sculta as SC
    import surf as SF
    import surface_maps as SM
    import woods as WD
    noise = SF.par(noise)
    show = SM.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    px = XT + (z - ZT) / K
    py = bore(px) - (y - AX) / K
    rr, an = np.hypot(x, y - AX), np.degrees(np.arctan2(y - AX, x))
    ss, mix = SF.ss, lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
    P_ = SC.load(str(_HERE / "work" / ("st_%s.glb" % VAR)))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    wood, rnd, dark, cloth, cord, brass = is_("wood_butt", "wood_grip"), is_("round"), is_("inner"), is_("wrap"), is_("lace"), is_("bplate")
    soft_ = wood | cloth | cord
    metal = ~(soft_ | rnd | dark)
    d = np.full(len(p), 1.0)
    d[metal] = SF.edges(str(_HERE), mk(lambda q: not q.startswith("wood") and q not in ("inner", "wrap", "lace", "coil", "coil2", "round")), p[metal], deg=24, reach=0.0014)
    if wood.any():
        d[wood] = SF.edges(str(_HERE), mk(lambda q: q.startswith("wood")), p[wood], deg=28, reach=0.0014)
    d = np.where(is_("coil", "coil2", "wire", "stock"), 1.0, d)
    mag = is_("mag", "w_mag")
    AO = np.where(mag, np.maximum(AO, .62), AO)                                                     # it leaves the gun
    AO = np.where(is_("bolt", "coil2", "handle"), np.maximum(AO, .5), AO); AO = np.where(rnd, np.maximum(AO, .8), AO)
    grey = VAR == "mk5"
    base = np.array((55, 55.5, 55) if grey else (43, 44, 46.5), float)
    c = np.zeros(p.shape) + base
    T = dict(sleeve=1.14, seat=1.0, nut=1.02, barrel=1.1, box=.80, cover=.80, hous=.92, catch=1.0, cap=.98, casing=.98, brack=.90, socket=.95, stock=1.0, weld=1.3, fsight=1.02, guard=1.05) if grey else \
        dict(sleeve=1.0, nut=1.03, barrel=1.02, box=.93, cover=.94, hous=.97, catch=1.1, stock=1.02, weld=1.12, guard=1.0, socket=1.05, sil=1.02, brack=1.0)
    for q, k in T.items():
        c[is_(q)] = base * k
    for q, v in {"pin": (92, 90, 86) if grey else (64, 64, 64), "trigger": (84, 82, 78) if grey else (60, 59, 57), "bolt": (112, 113, 113), "handle": (112, 110, 106) if grey else (92, 91, 89), "mag": (50, 53, 52), "w_mag": (50, 53, 52),
                 "coil": (98, 96, 92), "coil2": (98, 96, 92), "wire": (126, 124, 119) if grey else (90, 89, 86), "swivel": (88, 86, 82)}.items():
        c[is_(q)] = v
    if grey:                                                                                        # olive paint left on the mechanism's box and the magazine
        k = is_("box", "cover", "mag", "w_mag"); c[k] = mix(c[k], np.array([56.0, 57.0, 50.0]), .75 * ss(.35, .55, noise(p[k], 34, 11)))
    eye = is_("cap", "rsight") & (z < Z(125)) & (n[:, 1] > .2)
    run = is_("casing", "sleeve", "nut", "barrel", "sil", "seat")
    flat = run & (np.abs(n[:, 2]) < .25) & (np.abs(rr - np.round(rr)) >= 0) & (d > .0006)
    d = np.where(flat, np.maximum(d, .0011), d)
    m2 = metal & ~brass
    for k, nicks, wear in ((eye & m2, .15, .8), (m2 & ~eye, .85, 1.05)):
        if k.any():
            blank = c[k]; c[k] = SF.metal(blank, p[k], n[k], AO[k], d[k], noise, np.ones(int(k.sum()), bool), sheen=1.2 if grey else 1.35, nicks=nicks, wear=wear, halo=wear, keep=show.kept); show.steel(k, blank, .46, AO)
    # ---- hands and slings rub the high round parts: long worn stretches on casing, sleeve and stock
    k = is_("casing", "sleeve", "nut", "guard", "sil", "socket", "stock") & (AO > .5)
    if k.any():
        q = p[k]
        q = np.stack([q[:, 0] * .82 + q[:, 1] * .57, q[:, 1] * .82 - q[:, 0] * .57 + q[:, 2] * .05, q[:, 2] * .30 + q[:, 0] * .11], -1)      # turned and drawn out along the gun: no grid to be seen
        f = noise(q, 70, 31) * .45 + noise(q * 1.07 + .013, 150, 32) * .33 + noise(q * .93 + .031, 310, 33) * .22
        st_ = is_("stock")[k]
        up_ = np.clip(n[k][:, 1] * .5 + .5, 0, 1)                                                     # the upper sides rubbed brighter
        t = np.where(st_, .20 + ss(.30, .74, f) * .26 + ss(.45, .9, up_) * .16, ss(.53, .78, f) * (.30 if grey else .24))
        c[k] = mix(c[k], np.where(st_[:, None], np.array([128.0, 127.0, 124.0]), np.array([112.0, 111.0, 107.0])) * (.42 + .58 * AO[k])[:, None], t); show.rubbed(k, t, AO)
    k = is_("weld")
    if k.any():
        f = noise(p[k], 520, 34); c[k] *= (.78 + .5 * f)[:, None]; show.deeper(k, .15 * (1 - f))
    # ---- bolt: turned steel, oiled
    k = is_("bolt"); c[k] *= (.86 + .2 * noise(p[k] * (1, 1, .1), 900, 35))[:, None]
    if brass.any():
        q = p[brass]
        b = np.array([130.0, 101.0, 58.0]) * (.62 + .62 * noise(q, 60, 41))[:, None] * (.45 + .55 * AO[brass])[:, None]
        b = mix(b, np.array([186.0, 156.0, 92.0]), .55 * ss(.0011, .0003, d[brass]))
        c[brass] = b + (SF._studio_spec(n[brass], np.full(int(brass.sum()), .35)) * 34 * AO[brass])[:, None]
        show.tell(brass, np.array([1.0, .82, .50]) * (.36 * (.7 + .5 * noise(q, 60, 41)) * AO[brass] ** .8)[:, None], .46)
    if rnd.any():
        b = np.where((z[rnd] > MZ0 + 21.3)[:, None], np.array([156.0, 100.0, 66.0]), np.array([168.0, 134.0, 70.0]))
        c[rnd] = b * (.8 + .3 * noise(p[rnd], 130, 3))[:, None] * (.45 + .55 * AO[rnd])[:, None] + (SF._studio_spec(n[rnd], np.full(int(rnd.sum()), .3)) * 58 * AO[rnd])[:, None]
        show.brass(rnd, b, p, AO, noise)
    # ---- magazine: counting holes along the rear edge
    for i in range(6):
        k = mag & (n[:, 1] > .8) & (np.hypot(z - (MZ0 + 5.0), x - (-92 - 24.0 * i)) < 1.5); show.hole(c, k, (9, 9, 10), .25)
    # ---- canvas: weave, folds rubbed light, oil from the hand, hems with a double seam, brass eyelets
    if cloth.any():
        q, a, zz = p[cloth], an[cloth], z[cloth]
        u, v = np.radians(a) * 22.4e-3, zz * 1e-3
        dd = (a - A_SEAM + 180) % 360 - 180
        weave = 1 + .10 * np.sin(u * 2 * math.pi / .0013) * np.sign(np.sin(v * 2 * math.pi / .0026)) + .07 * np.sin(v * 2 * math.pi / .0013)
        tone = .55 * noise(q, 26, 51) + .3 * noise(q, 90, 52) + .15 * noise(q, 420, 53)
        col = np.array([140.0, 114.0, 80.0]) if VAR == "mk2s" else np.array([110.0, 100.0, 76.0])
        w = col * ((.62 + .72 * tone) * weave * (.42 + .58 * AO[cloth]))[:, None]
        grip_ = np.exp(-((zz - (WRAP[0] + WRAP[1]) / 2) / 42) ** 2) * ss(.38, .7, noise(q, 30, 54))
        w = mix(w, w * np.array([.56, .54, .54]), .75 * grip_)
        burnt = np.exp(-(WRAP[1] - zz) / 14) * .35 + np.exp(-(zz - WRAP[0]) / 10) * .25                 # dirt at both ends
        w = mix(w, w * .5, np.clip(burnt * (.5 + noise(q, 160, 55)), 0, .7))
        end = np.minimum(zz - WRAP[0], WRAP[1] - zz); arc_ = np.abs(np.radians(dd)) * 22.4
        for g, lim in ((np.abs(end - 5.2), arc_ > 3), (np.abs(arc_ - 6.6), end > 2)):                    # stitches
            t = lim & (g < .42) & ((np.where(g is None, 0, (zz + arc_)) / 2.6) % 1 < .66); w[t] = w[t] * .35 + np.array([170.0, 150.0, 108.0]) * .65
        w[(np.abs(arc_) < 1.7)] *= .35
        ey = np.array(EYES); i = np.abs(zz[:, None] - ey).argmin(1)
        for s in (-1, 1):
            g = np.hypot(np.radians(dd - s * 11.5) * 22.4, zz - ey[i] - 1.2 * s)
            t = (g > 1.4) & (g < 2.7); w[t] = np.array([142.0, 88.0, 52.0]) * (.6 + .6 * noise(q[t], 700, 56))[:, None]; w[g <= 1.4] = (20, 17, 14)
        c[cloth] = w
        g = np.hypot(np.radians(np.abs(dd) - 11.5) * 22.4, zz - ey[i] - 1.2 * np.sign(dd))              # the eyelets: small rings of brass
        ring = (g > 1.4) & (g < 2.7)
        show.tell(cloth, np.where(ring[:, None], np.array([.26, .17, .10]), .035) * AO[cloth, None], np.where(ring, .5, .85),
                  np.where(ring, 0, np.where(g <= 1.4, .5, .12 + .35 * (1.17 - weave) + .30 * (np.abs(arc_) < 1.7))))
    if cord.any():
        q = p[cord]; tw = .80 + .20 * np.sin((q[:, 2] * 1.0 + q[:, 0] * .8 - q[:, 1] * .6) * 2 * math.pi / .0011)
        c[cord] = np.array([148.0, 130.0, 94.0]) * (tw * (.7 + .5 * noise(q, 150, 57)) * (.5 + .5 * AO[cord]))[:, None]
        show.tell(cord, .04 * AO[cord], .82, .30 * (1 - tw))
    # ---- wood
    if wood.any():
        P, Q, a, e = p[wood], n[wood], AO[wood], d[wood]
        bt, gr = is_("wood_butt")[wood], is_("wood_grip")[wood]
        B = P + np.stack([noise(P, 24, 60 + i) - .5 for i in range(3)], -1) * (.016, .016, .05)
        W_ = np.where(bt[:, None], SF.walnut(B, Q, a, e, noise, (0, .22, .97), (0, .02), 17, .9), SF.walnut(B, Q, a, e, noise, (0, .97, .1), (0, -.05), 29, .9))
        W_ = W_ * ((.62, .53, .52) if grey else (.98, .68, .58))
        g = np.where(gr, .9, 0.) + np.where(bt, np.exp(-((P[:, 2] + .20) / .06) ** 2) * .6, 0.)
        W_ = WD.worn(W_, "sten5" if grey else "sten6", "w_mag" in names, GAIN["w_mag" in names], P, Q, a, e, noise, 40, steel=p[metal][::7], hands=np.clip(g, 0, 1), used=.8, keep=show.kept)
        c[wood] = np.clip(W_, 0, 235)
        show.wood(wood, AO)
    show.hole(c, dark, (10, 10, 11))
    # ---- stamps
    def mark(s, U, V, ratio, where, k_=.7, col=(150, 149, 144), font=None):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            t = SF.stamp(s, U[i], V[i], ratio, font) * k_ * np.clip(.5 + .8 * noise(p[i], 300, 60), 0, 1)
            c[i] = mix(c[i], np.array(col, float) * np.ones((int(i.sum()), 1)) * (.45 + .55 * AO[i])[:, None], t)
            show.deeper(i, .12 * t)
    h = is_("hous") & (n[:, 1] > .8)                                                                   # top of the magazine housing, read from the left
    zc = lambda a, b: (z - a) / (b - a)
    xl = lambda a, b: (x - a) / (b - a)
    mark({"mk2": "STEN MK II", "mk2s": "STEN MK II S", "mk5": "STEN M.C. MK V", "mk6s": "STEN MK VI S"}[VAR], 1 - zc(MZ0 + 14, MZ1 - 1), xl(-46.5, -52), 23 / 5.5, h)
    mark({"mk2": "TB 74386", "mk2s": "S 20417", "mk5": "M 85716", "mk6s": "F 5519"}[VAR], 1 - zc(MZ0 + 14, MZ1 - 1), xl(-39, -43.6), 23 / 4.6, h)
    lf = n[:, 0] < -.8
    b_ = is_("box") & lf
    mark({"mk2": "TR 4", "mk2s": "S 38", "mk5": "M 39", "mk6s": "M 39"}[VAR], 1 - (px - XT + 75) / 34, (py - 262) / 11, 34 / 11, b_)
    kz, ky = G(KNOB)
    k = is_("pin") & (x > WB + 5)
    mark("A" if W5 else "R", (z - kz + 2.6) / 5.2, (ky - y + 2.8) / 5.6, .93, k & (np.hypot(z - kz, y - ky) < 6), .9, (30, 30, 30))
    k = mag & (n[:, 0] < -.8)
    mark("OFF ->", 1 - (z - MZ0 - .8) / 12.6, (AX + 2.6 - y) / 4.8, 2.6, k, .8)
    return np.clip(c, 0, 255)
