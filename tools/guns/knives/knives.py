"""knives.py : the game's two knives, made new from photos 2026-12-28 at real size. KNIFE = fs (Fairbairn-Sykes, third pattern, item 57: 298 mm; the game's is 279) | ger (German close-combat knife of 1942, item 56: 273 mm; 277).
fs: fs_dagger_nobg.jpg, 0.265 mm a pixel, axis at row 188; colours and other sides fs_four, fs_blue. ger: DKTGD42_noBG.jpg, 0.2487 mm a pixel, axis at row 357: straight edge above (on the side of the fingers, as the hook of the grip), back below.
Millimetres, x right, y up (edges of the blade), z to the point; guard and grip lie where the game's do. In the pictures the point is on the left: G(X, Y)."""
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
from cast import Script, across, along, at, circ, turn_z
from outline import body, pts
from solids import curve, dome

VAR = os.environ.get("KNIFE", "fs")
FS = VAR == "fs"
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)
TEXEL = {"blade": 1.0, "guard": .9, "grip": 1.0, "wood_grip": .9, "knob": .9, "pin": 1.0}
GAIN = (1.1, 1.35)
CREASE = {"wood_grip": 40, "blade": 12}
K, ROW, COL, ZG = (.265, 188.0, 822.0, 63.0) if FS else (.2487, 357.0, 697.0, 62.0)
Z = lambda X: ZG + (COL - X) * K
G = lambda q: (Z(q[0]), (ROW - q[1]) * K)
O.setup(G, Z, lambda y, x=0: (ROW - y) * K)


def _to_fpv(p, n):
    return np.array(p, float), np.array(n, float)


ROOT = "w_cknife" if FS else "w_gerknife"
FRAMES = {"fpv": (_to_fpv, {"fpv_weapon": None}), "world": (_to_fpv, {ROOT: None})}

# Fairbairn-Sykes: half height of the blade, radius of the grip by picture column
FH = curve([(189, .4), (195, 3.4), (205, 7.6), (220, 12.6), (240, 17), (260, 20.2), (280, 23.2), (300, 25.8), (340, 29.6), (400, 33), (500, 37), (600, 40), (700, 41.2), (830, 42)])
FR = curve([(828, 30), (834, 31), (850, 32.6), (866, 34.2), (900, 37.6), (940, 40), (980, 41), (1010, 40.8), (1060, 38), (1110, 33.6), (1150, 29.4), (1172, 26.2), (1190, 24.8), (1212, 24.6), (1236, 26.8), (1254, 30.6), (1266, 33.4)])
# the German knife: edge (above) and back (below) of the blade, outline of the grip
GT = curve([(114, 352.4), (150, 341), (200, 333), (250, 327.4), (300, 324), (400, 321), (500, 320), (697, 319)])
GB = curve([(114, 353.6), (150, 362), (200, 375), (250, 383), (300, 388), (350, 391), (450, 393.4), (697, 396)])
WT = curve([(703, 310), (720, 313.4), (760, 317), (800, 316.4), (860, 312), (900, 307), (930, 305.6), (970, 308), (1010, 311), (1060, 313), (1095, 310), (1120, 303), (1145, 293.4), (1165, 289.4), (1184, 290.6), (1198, 298), (1206, 312), (1210, 326)])
WB = curve([(703, 397), (1190, 397), (1202, 396), (1208, 392), (1210, 386)])


def diamond(h, t, e=.16):
    """Section of the dagger's blade: h half its height, t half its thickness; the edges 0.3 mm flat."""
    e = min(e, h * .3)
    return [(e, -h), (t, -.25), (t, .25), (e, h), (-e, h), (-t, .25), (-t, -.25), (-e, -h)]


def fs(P, seg=36, rings=True, cols=None):
    X = cols or [189, 192, 196, 202, 210, 220, 232, 246, 262, 280, 300, 330, 370, 420, 480, 550, 630, 720, 823]
    T = curve([(189, .25), (205, .8), (240, 1.35), (300, 1.8), (420, 2.2), (600, 2.55), (823, 2.8)])
    P.part("blade", along([(Z(x), diamond(FH(x) * K, T(x))) for x in X[::-1]]))
    o = lambda k: [((9.6 - k) * math.cos(t), (26.8 - k) * math.sin(t)) for t in (2 * math.pi * (j + .5) / seg for j in range(seg))]
    P.part("guard", along([(Z(829), o(.6)), (Z(828), o(0)), (Z(819.6), o(0)), (Z(818.6), o(.6))]))
    prof = [(827, FR(828) - 1), (829, FR(829))] + ([(x, FR(x)) for x in (842, 856)] if rings else [(866, FR(866)), (920, FR(920)), (980, FR(980)), (1060, FR(1060)), (1120, FR(1120))])
    if rings:
        n = 27; d = (1166 - 860) / n
        for i in range(n):
            x = 860 + i * d
            for u, v in ((0, -2.4), (.30, 1.2), (.50, 2.8), (.72, 1.2)): prof.append((x + u * d, FR(x + u * d) + v))
        prof.append((1166, FR(1166) - 2.4)); prof.append((1169, FR(1169) + 1)); prof += [(x, FR(x)) for x in (1180, 1196, 1214, 1230, 1244, 1256)]
    else: prof += [(1172, FR(1172)), (1212, FR(1212))]
    prof += [(1264, 33), (1268, 33.4), (1271, 31.6)] if rings else [(1266, 33)]
    P.part("grip", turn_z([(Z(x), r * K) for x, r in prof][::-1], seg))
    hexa = lambda r: [(r * K * math.cos(math.pi * (j + .5) / 6), r * K * math.sin(math.pi * (j + .5) / 6)) for j in range(12)]
    P.part("knob", along([(Z(1313), hexa(13)), (Z(1310), hexa(18)), (Z(1301), hexa(23.6)), (Z(1284), hexa(24.6)), (Z(1277), hexa(21)), (Z(1270), hexa(19))]))


def wedge(x, k=1.0):
    """Section of the German blade: thin edge above, back 4.2 mm thick, both ground thinner towards the point."""
    a, b = (ROW - GT(x)) * K, (ROW - GB(x)) * K
    t = 2.1 * min(1.0, ((x - 108) / 130) ** .7); g = min(1.0, max(0.0, (330 - x) / 180)); m = b + (a - b) * .52
    s = t * (1 - .86 * g) if g else t                                    # the back is ground to an edge near the point
    return [(s, b), (t, b + (m - b) * (.12 + .6 * g)), (t, m), (.14, a), (-.14, a), (-t, m), (-t, b + (m - b) * (.12 + .6 * g)), (-s, b)]


def wood(x, n, w=10.6, k=0.0):
    a, b = (ROW - WT(x)) * K - k, (ROW - WB(x)) * K + k; c, h = (a + b) / 2, (a - b) / 2
    s = lambda v: math.copysign(abs(v) ** (2 / 2.7), v)
    return [((w - k) * s(math.cos(t)), c + h * s(math.sin(t))) for t in (2 * math.pi * (j + .5) / n for j in range(n))]


def ger(P, seg=44, level=0):
    X = ([115.5, 120, 128, 140, 155, 172, 190, 210, 232, 256, 284, 315, 350, 400, 470, 560, 697], [116, 140, 185, 240, 320, 450, 697], [117, 170, 260, 697], [118, 240, 697])[level]
    P.part("blade", along([(Z(x), wedge(x)) for x in X[::-1]]))
    o = lambda k: [((8.6 - k) * math.copysign(abs(math.cos(t)) ** .8, math.cos(t)), (-1.0 + (24.6 - k) * math.copysign(abs(math.sin(t)) ** .86, math.sin(t)))) for t in (2 * math.pi * (j + .5) / seg for j in range(seg))]
    P.part("guard", along([(Z(704.6), o(.7)), (Z(703.6), o(0)), (Z(694.4), o(0)), (Z(693.4), o(.7))]))
    C = ([703, 712, 724, 745, 775, 810, 850, 890, 920, 950, 985, 1025, 1060, 1090, 1112, 1132, 1150, 1166, 1182, 1194, 1203], [703, 760, 850, 930, 1060, 1120, 1165, 1200], [703, 800, 930, 1070, 1165, 1204], [703, 930, 1070, 1206])[level]
    P.part("wood_grip", along([(Z(x), wood(x, seg)) for x in C][::-1]) if level else along([(Z(1211.4), wood(1210, seg, 9.4, 1.6)), (Z(1208.6), wood(1208, seg, 10.6, .3))] + [(Z(x), wood(x, seg)) for x in C[::-1]]))
    if level == 0 and seg > 20:                                          # both slabs lie on the tang, which shows between them
        P.part("guard", body(pts([(706, 311.4), (760, 316.6), (800, 316), (860, 311.6), (900, 306.6), (930, 305.2), (970, 307.6), (1010, 310.6), (1060, 312.6), (1095, 309.6), (1120, 302.6), (1145, 293), (1165, 289), (1184, 290.2), (1196, 297.4), (1203, 312), (1207, 330), (1207, 384), (1204, 392), (1196, 397.4), (706, 397.6)]), -1.7, 1.7, .25))
        for q in ((755, 346), (1132, 348)):
            for s in (-1, 1): dome(P, "pin", G(q), 2.5, s, 9.0, 10.9 if q[0] < 800 else 11.0, 18)


def script():
    P = Script()
    (fs if FS else ger)(P)
    return P.text()


def script_world(k):
    P = Script(); n = (18, 10, 6, 4)[k]
    if FS:
        fs(P, n, False, [[189, 200, 225, 262, 320, 420, 600, 823], [189, 215, 290, 480, 823], [189, 250, 823], [189, 300, 823]][k])
    else: ger(P, n, k)
    return P.text()


def build(level):
    import sculta as SC
    return [Part(n, v, f) for n, v, f in SC.load(str(_HERE / "work" / ("kn_%s%s.glb" % (VAR, "" if level < 0 else "_lod%d" % level))))]


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    """fs: browned blade, bright where it is ground; blackened grip, copper showing on the rings. ger: polished steel with stains, oiled walnut, dark grain across."""
    import sculta as SC
    import surf as SF
    import surface_maps
    noise = SF.par(noise)
    show = surface_maps.Shown(globals().get("SHOWN"))                                                            # for the normal and the specular map (tools/hand_maps.py)
    is_ = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names])
    x, y, z = p[:, 0] * 1e3, p[:, 1] * 1e3, p[:, 2] * 1e3
    P_ = SC.load(str(_HERE / "work" / ("kn_%s.glb" % VAR)))
    mk = lambda f: [type("P", (), {"v": np.array(v, float), "f": t})() for q, v, t in P_ if f(q)]
    blade, wood_, grip = is_("blade"), is_("wood_grip"), is_("grip")
    metal = ~(blade | wood_ | grip)
    d, c = np.full(len(p), 1.0), np.zeros(p.shape)
    d[~wood_] = SF.edges(str(_HERE), mk(lambda q: q != "wood_grip"), p[~wood_], deg=16, reach=0.0014)
    if wood_.any(): d[wood_] = SF.edges(str(_HERE), mk(lambda q: q == "wood_grip"), p[wood_], deg=26, reach=0.0014)
    if metal.any():
        c[metal] = np.array((58, 58, 58) if FS else (88, 87, 82), float); c[is_("pin")] = (66, 66, 63)
        tang = is_("guard") & (z < Z(706) - .5) & (not FS); d = np.where(is_("knob"), np.maximum(d, .0010), np.where(tang, np.maximum(d, .0009), d)); c[tang] = (70, 69, 66)
        blank = c[metal]; c[metal] = SF.metal(blank, p[metal], n[metal], AO[metal], d[metal], noise, np.ones(int(metal.sum()), bool), sheen=1.2, nicks=.6, wear=1.1, halo=1.1, keep=show.kept); show.steel(metal, blank, .40, AO)
    # blade: grinding marks run across, stains, a bright line along the edges
    q, N, a, e = p[blade], n[blade], np.maximum(AO[blade], .6), d[blade]
    base = np.array((90, 86, 80) if FS else (128, 128, 125), float)
    g = q * np.array((1, 1, 14.0)); streak = noise(g, 500, 11) * .5 + noise(q * np.array((1, 9.0, 1)), 160, 12) * .5
    stain = SF.ss(.56, .80, noise(q, 95, 13) * .65 + noise(q, 420, 14) * .35)
    col = base * (.80 + .36 * streak)[:, None] * (1 + .12 * np.tanh((q[:, 1] * 1e3 + (0 if FS else 1.5)) / .4))[:, None]               # the two ground faces take the light differently
    col = col * (1 - stain[:, None] * .42) + np.array((58., 46, 36)) * (stain * .42)[:, None]
    spec = SF._studio_spec(N, np.full(len(q), .26 if FS else .16)); col = col * (.5 + .5 * a)[:, None] + (spec * (46 if FS else 84) * a)[:, None]
    if FS: thin = SF.ss(1.6, .25, FH_at(z[blade]) - np.abs(y[blade]))
    else: thin = SF.ss(1.4, .2, GT_at(z[blade]) - y[blade])
    col = col + thin[:, None] * (np.array((150., 149, 144)) - col) * .75; ridge = SF.ss(.5, .05, e * 1e3) * .35; col = col + ridge[:, None] * (np.array((150., 148, 142)) - col)
    c[blade] = col
    show.tell(blade, ((.28 if FS else .44) * (.82 + .36 * streak) * (1 - .55 * stain) + .14 * thin) * a ** .8, (.38 if FS else .30) + .20 * stain + .10 * (streak - .5), .012 * (1 - streak) + .03 * stain)
    if grip.any():
        q, N, a = p[grip], n[grip], AO[grip]; X = COL - (z[grip] - ZG) / K; r = np.hypot(x[grip], y[grip]) / K
        top = SF.ss(.2, 2.4, r - FR_at(X)) * ((X > 860) & (X < 1168)); rub = np.clip(top * SF.ss(.30, .62, noise(q, 70, 21) * .6 + noise(q, 500, 22) * .4), 0, 1)
        col = np.array((38., 39, 41)) * (.75 + .5 * noise(q, 260, 23))[:, None] * (.30 + .70 * a)[:, None] + (SF._studio_spec(N, np.full(len(q), .34)) * 30 * a)[:, None]
        flat = ((X < 860) | (X > 1170)); wear = SF.ss(.60, .84, noise(q, 120, 24) * .6 + noise(q, 700, 25) * .4) * flat; rim = SF.ss(29, 33, r) * (X > 1240)
        k = np.clip(rub * .62 + wear * .35 + rim * .6 * noise(q, 300, 26), 0, .85)[:, None]
        c[grip] = col * (1 - k) + np.array((122., 86, 66)) * (.55 + .45 * a)[:, None] * k
        show.tell(grip, (.17 * (1 - k[:, 0]) + .38 * k[:, 0]) * a ** .8, .40)
    if wood_.any():
        P, Q, a, e = p[wood_], n[wood_], AO[wood_], d[wood_]
        B = P + np.stack([noise(P, 24, 60 + i) - .5 for i in range(3)], -1) * (.012, .012, .04)
        W_ = SF.walnut(B, Q, a, e, noise, (0, .22, .97), (0, .10), 22, .9) * (.92, .88, .82)
        W_ = SF.used_wood(W_, P, Q, a, e, noise, 40, steel=p[metal][::7], hands=np.zeros(len(P)) + .3, used=.45, keep=show.kept)
        spot = SF.ss(.66, .80, noise(P, 210, 71)); c[wood_] = np.clip(W_ * (1 - .35 * spot[:, None]), 0, 235); show.wood(wood_, AO, .05 * spot)

    def mark(s, U, V, ratio, where, k_=.7, col=(60, 58, 56)):
        i = where & (U > 0) & (U < 1) & (V > 0) & (V < 1)
        if i.any():
            t = SF.stamp(s, U[i], V[i], ratio, None) * k_; c[i] = c[i] * (1 - t[:, None]) + np.array(col, float) * t[:, None]; show.deeper(i, .15 * t)
    if not FS: mark("7", (z - Z(664)) / 2.4, (y - (ROW - 372) * K) / 3.4, .7, blade & (n[:, 0] < -.6), .7)
    return np.clip(c, 0, 255)


FR_at = lambda X: np.interp(X, _X := np.linspace(828, 1270, 300), [FR(min(v, 1266)) for v in _X])
FH_at = lambda z_: np.interp(COL - (z_ - ZG) / K, _X := np.linspace(189, 830, 300), [FH(v) * K for v in _X])
GT_at = lambda z_: np.interp(COL - (z_ - ZG) / K, _X := np.linspace(115, 697, 300), [(ROW - GT(v)) * K for v in _X])
