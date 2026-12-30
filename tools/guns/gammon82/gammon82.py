"""gammon82.py : the British No. 82 grenade, the Gammon bomb: a stockinette bag of plastic explosive under a steel cup, with the No. 247 "Allways" fuze of the No. 69 and its screw cap.
Shape after the drawing in OP 1665 and photographs of three real ones (Imperial War Museums and collectors). Sizes from the drawing, measured by the fuze's cap: 131 mm high, the full bag 94 mm wide.

First person: fpv_weapon (bag, cup, fuze with its linen tape) and safety (the cap, which our own clips unscrew: gammon82_clips.py).
Millimetres in the script, metres in what `build` gives. x right, y up (to the cap), z forward."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for _p in (HERE.parents[1], HERE.parent / "no69"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cast as CA
from no69 import circ, ribbed_ring, turn_y, vertical

# for tools/bake.py
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
GAIN = (1.0, 1.0)
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)
TAG = "gammon82"
CAP0, CAP1 = 34.3, 65.0                                   # the cap's lower and upper end: its top where the No. 69's is
_id = lambda p, n: (np.array(p, float), np.array(n, float))
FRAMES = {"fpv": (_id, {"fpv_weapon": None, "safety": ["cap"]}), "world": (_id, {"w_gammon82": None})}


# --------------------------------------------------------------------------- the bag

BOTTOM = -66.0
# the filled bag's outline from under the cup to the hem, and inside the hem up to the explosive
OUTLINE = CA.smooth([(14.0, 29.6), (9.5, 31.0), (5.0, 34.6), (-2.0, 39.8), (-11.0, 44.2), (-21.0, 46.6), (-31.0, 47.0), (-41.0, 44.9), (-49.0, 40.2), (-55.0, 33.8), (-59.0, 28.4), (-61.2, 26.2)], 3)
HEM = [(-62.8, 27.0), (-64.8, 28.3), (-66.6, 28.9), (-67.0, 28.2), (-66.2, 27.2), (-64.2, 25.6), (-62.0, 23.2), (-60.0, 20.6), (-58.6, 16.0), (-57.8, 8.0)]


def _pleats(t, n, seed):
    """n folds of uneven width round the bag: 0 in the furrow, 1 on the fold; and which fold a point lies in."""
    r = np.random.default_rng(seed); w = r.uniform(.65, 1.35, n); e = np.r_[0, np.cumsum(w)] / w.sum() * 2 * math.pi
    t = np.mod(t, 2 * math.pi); k = np.clip(np.searchsorted(e, t, "right") - 1, 0, n - 1); u = (t - e[k]) / (e[k + 1] - e[k]); return np.sin(math.pi * u) ** .62, k, e


def bag(n=154, step=1, folds=1.0):
    """(points in mm, triangles), closed."""
    top, bot = 15, 22
    e1, e2 = _pleats(np.zeros(1), top, 5)[2], _pleats(np.zeros(1), bot, 9)[2]
    if n >= 120:                                             # rows of points right in the furrows below, so that every one is sharp
        t = np.concatenate([np.linspace(a, b, n // bot, endpoint=False) for a, b in zip(e2[:-1], e2[1:])])
    else: t = (np.arange(n) + .5) * 2 * math.pi / n                                    # the corners of the cup, from `circ`
    n = len(t); r1, r2 = np.random.default_rng(3), np.random.default_rng(4); s1, k1, _ = _pleats(t, top, 5); s2, k2, _ = _pleats(t, bot, 9)
    len1, len2, deep1, deep2 = r1.uniform(14, 46, top)[k1], r2.uniform(14, 44, bot)[k2], r1.uniform(.55, 1.6, top)[k1], r2.uniform(.55, 1.45, bot)[k2]
    far, low = r2.uniform(-2.6, 2.6, bot)[k2], r2.uniform(-1.5, 1.7, bot)[k2]                     # each fold of the hem goes its own way
    prof = OUTLINE[::step] if (len(OUTLINE) - 1) % step == 0 else OUTLINE[::step] + OUTLINE[-1:]
    if step > 1: prof = [(14.0, 27.4), (8.8, 30.6)] + [q for q in prof if q[0] < 3]      # few corners: well inside the cup until below its edge
    prof = prof + (HEM if step == 1 else HEM[2:3] + HEM[-2:]); hem = len(prof) - (len(HEM) if step == 1 else 3); rings = []
    for i, (y, r) in enumerate(prof):
        mid = max(0.0, 1 - ((y + 24) / 34) ** 2)
        lump = mid * (1.5 * np.sin(2 * t + .7 + y * .02) + 1.1 * np.sin(3 * t + 2.1 - y * .03) + .8 * np.sin(5 * t + 4.0 + y * .05))      # putty pressed in by hand
        up = np.clip(1 - (9.5 - y) / len1, 0, 1) ** 1.3 * np.clip((16 - y) / 6.5, 0, 1); down = np.clip(1 - (y + 61.2) / len2, 0, 1) ** 1.25
        R = r + folds * (lump - 2.5 * deep1 * up * (1 - s1) - (6.2 if y > -62 else 4.6) * deep2 * down * (1 - s2) * (1.0 if i < len(prof) - 2 else .3)); Y = np.full(n, float(y))
        if i >= hem and step == 1:                           # the hem: a frill below the elastic
            w = np.clip((-61.6 - y) / 4.6, 0, 1); R = R + folds * w * (far * s2 + 1.2 * np.sin(13 * t + 1) * s2); Y = Y + folds * w * low * s2
        rings.append(np.stack([R * np.cos(t), Y, R * np.sin(t)], 1))
    v = np.concatenate(rings + [[[0, -57.2, 0]]]); m = len(rings); f = []
    for i in range(m - 1):
        for j in range(n):
            a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; f += [(a, b, c), (a, c, d)]
    f += [(0, j + 1, j) for j in range(1, n - 1)]        # upper end, inside the cup
    f += [((m - 1) * n + j, (m - 1) * n + (j + 1) % n, m * n) for j in range(n)]
    f = np.array(f); q = v[f]; vol = np.einsum("ij,ij->", q[:, 0], np.cross(q[:, 1], q[:, 2])) / 6
    return v, f if vol > 0 else f[:, ::-1]


# --------------------------------------------------------------------------- steel cup, fuze and cap (Sculta)

CUP = [(9.3, 31.0), (9.5, 32.0), (9.9, 32.9), (10.9, 33.3), (11.9, 33.0), (12.5, 32.2), (12.9, 31.5)] + [(27.0, 24.6)] + CA.smooth([(28.4, 23.9), (29.3, 22.9), (29.8, 21.4), (29.9, 19.6)], 2)


class Text:
    def __init__(s): s.t, s.n, s.k = ['units("mm")'], {}, 0

    def tmp(s, e): s.k += 1; s.t.append("_t%d = %s" % (s.k, e)); return "_t%d" % s.k

    def part(s, name, e, *cuts):
        b = s.tmp(e); c = "".join(" | cut(%s)" % s.tmp(q) for q in cuts); s.n[name] = s.n.get(name, 0) + 1; s.t.append("%s_%d = %s%s" % (name, s.n[name], b, c))


def around(r0, r1, y0, y1, a0, a1, n=8):
    """A bent plate round the axis, angles in degrees (0 = right, 90 = forward)."""
    A = np.radians(np.linspace(a0, a1, n)); p = [(r1 * math.cos(a), r1 * math.sin(a)) for a in A] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in A[::-1]]; return vertical([(y0, p), (y1, p)])


def script():
    T = Text()
    T.part("cup", turn_y(CUP, 72))
    for k in range(4):                                       # the rivets that hold the fuze's housing
        a = math.radians(45 + 90 * k); x, z = 20.2 * math.cos(a), 20.2 * math.sin(a)
        T.part("rivet", vertical([(29.3, [(x + p, z + q) for p, q in circ(2.3, 14)]), (30.5, [(x + p, z + q) for p, q in circ(2.1, 14)]), (31.2, [(x + p, z + q) for p, q in circ(1.4, 14)]), (31.5, [(x + p, z + q) for p, q in circ(.5, 14)])]))
    # fuze No. 247: collar, body, screw thread under the closing plug with its six spokes
    T.part("fuze", turn_y([(29.4, 18.0), (31.4, 18.0), (32.0, 17.4), (33.2, 17.4), (33.6, 15.2), (37.4, 15.2), (37.9, 13.4), (51.6, 13.4), (52.2, 14.6), (52.8, 15.8), (53.6, 15.9), (54.2, 14.8), (55.0, 15.8), (55.8, 15.9), (56.4, 14.8), (57.2, 15.8), (58.0, 15.9), (58.8, 14.9), (60.4, 14.6), (61.0, 13.9)], 48),
           *[vertical([(59.3, p), (62.0, p)]) for p in ([(r * math.cos(math.radians(60 * k + a)), r * math.sin(math.radians(60 * k + a))) for r, a in ((4.6, 14), (11.4, 6), (12.0, 18), (12.2, 30), (12.0, 42), (11.4, 54), (4.6, 46))] for k in range(6))])
    T.part("tape", turn_y([(38.7, 14.0), (39.0, 14.9), (50.0, 14.9), (50.4, 14.0)], 48))
    T.part("tape", around(14.4, 15.5, 38.9, 50.1, -118, 40, 16))  # its outer end, over the turn below
    T.part("lead", around(14.8, 16.4, 39.6, 49.4, 38, 84, 9))     # the lead weight that pulls the tape off in flight
    # the cap: sixty flutes, a plain skirt with a bead, rounded shoulder; hollow
    tooth = lambda r, d: ribbed_ring(r, r - d, 60, mode="tooth")
    T.part("cap", vertical([(CAP0, tooth(19.9, 0)), (CAP0 + .5, tooth(20.4, 0)), (CAP0 + 1.4, tooth(20.4, 0)), (CAP0 + 1.9, tooth(19.6, 0)), (CAP0 + 2.4, tooth(19.4, 0)), (CAP0 + 3.4, tooth(19.4, .7)), (CAP1 - 3.2, tooth(19.4, .7)), (CAP1 - 2.3, tooth(18.9, 0)),
                            (CAP1 - 1.2, tooth(18.2, 0)), (CAP1 - .35, tooth(16.9, 0)), (CAP1, tooth(15.0, 0))]), turn_y([(CAP0 - 2, 17.3), (62.4, 17.3)], 48))
    return "\n".join(T.t) + "\n"


def script_world(k):
    T = Text(); n = (32, 26, 14, 9)[k]
    if k == 0:
        T.part("cup", turn_y([(9.4, 31.6), (10.4, 33.2), (12.2, 32.6), (13.0, 31.4), (27.4, 24.4), (29.4, 22.6), (29.9, 19.0)], n)); T.part("fuze", turn_y([(29.0, 17.6), (35.0, 17.6)], 20))
        T.part("cap", turn_y([(CAP0, 19.8), (CAP0 + .7, 20.3), (CAP0 + 1.9, 19.3), (CAP1 - 2.8, 19.3), (CAP1 - 1.0, 18.0), (CAP1, 15.4)], n))
    elif k == 1: T.part("cup", turn_y([(9.4, 32.8), (12.0, 32.0), (29.0, 23.0)], n)); T.part("cap", turn_y([(28.0, 18.6), (CAP0, 19.6), (CAP1 - 2, 19.3), (CAP1, 16.4)], n))
    else: T.part("cup", turn_y([(9.4, 32.8), (29.4, 23.0)], n)); T.part("cap", turn_y([(28.0, 19.0), (CAP1, 18.6)], n))
    return "\n".join(T.t) + "\n"


def bag_of(level): return bag() if level < 0 else bag(*[(44, 3), (26, 6), (14, 11), (9, 11)][level], folds=(.8, .5, 0, 0)[level])


def pieces(level=-1):
    """Every closed piece: (name, points in metres, triangles)."""
    import sculta as SC
    v, f = bag_of(level); return [("bag", v * 1e-3, f)] + [(n, v, f) for n, v, f in SC.load(str(HERE / "work" / (TAG + (".glb" if level < 0 else "_lod%d.glb" % level))))]


def build(level): return [Part(n, v, f) for n, v, f in pieces(level)]                                    # noqa: F821 (tools/bake.py gives Part)


# --------------------------------------------------------------------------- paint

FACE = -48.0                                              # degrees: where the marking stands on the cup, 0 = towards the thrower (-z), to the right


def paint(p, n, ids, names, AO, edge, noise):
    import surf as SF
    import surface_maps as SM
    tell = SM.teller(globals().get("SHOWN"))                                                             # for the normal and the specular map (tools/hand_maps.py)
    noise = SF.par(noise); has = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names]); x, y, z = (p[..., i] * 1e3 for i in range(3)); c = np.zeros(p.shape); r = np.hypot(x, z); ang = np.arctan2(x, -z)
    P = [type("P", (), {"v": v, "f": f})() for _, v, f in pieces()]; AO = np.where(has("fuze", "tape", "lead") & (y > 32), np.maximum(AO, .80 + .20 * AO), AO)          # the shade was baked with the cap on: without it these lie in the light
    d = SF.edges(str(HERE), P, p, deg=24, reach=.0014); ss = SF.ss

    m = has("bag")
    if m.any():
        q, a, yy, rr, t = p[m], AO[m], y[m], r[m], ang[m]; inside = (rr < 21.5) & (yy < -56) & (yy > -61.5) & (np.abs(n[m][:, 1]) > .25)
        big, mid, fine = noise(q, 34, 4), noise(q, 130, 5), noise(q, 520, 6)
        base = np.array([80., 61, 46]) * (.90 + .16 * big + .10 * (mid - .5))[:, None]                    # dark brown stockinette, washed out here and there
        base += np.array([22., 20, 16]) * ss(.45, .9, .7 * big + .3 * mid)[:, None] * .45
        u, w = t * 45 / 1.15, yy / .95                                                                   # knitted: rows of small loops, slanting to the left and right in turn
        knit = np.cos(2 * math.pi * (u + .33 * np.abs(2 * (w % 1) - 1))) ; row = np.cos(2 * math.pi * w)
        base *= (1 + .13 * knit + .06 * row + .10 * (fine - .5))[:, None]
        fold = ss(.35, .95, a); base *= (.42 + .62 * fold)[:, None]
        base += np.array([30., 25, 19]) * (ss(.80, 1.0, a) * ss(.45, .9, .3 * mid + .7 * fine))[:, None] * .45      # rubbed on the folds
        stain = ss(.60, .78, .6 * noise(q, 52, 8) + .4 * mid) * ss(8, -20, yy); base *= (1 - .16 * stain)[:, None]  # grease of the explosive that comes through
        dust = ss(.60, .9, noise(q, 75, 11)) * ss(-20, -60, yy); base = base * (1 - .13 * dust[:, None]) + np.array([112., 98, 76]) * (.13 * dust[:, None])
        sew = (yy < -64.6); loop = .5 + .5 * np.cos(t * 150 + 2.2 * np.sin(yy * 2.4)); s = sew * ss(.25, .6, loop); base = base * (1 - .85 * s[:, None]) + np.array([150., 124, 66]) * ((.55 + .45 * a) * .85 * s)[:, None]        # the yellow overlock seam round the hem
        elastic = np.exp(-((yy + 60.6) / .5) ** 2) * (np.cos(t * 95) > -.2); base *= (1 - .35 * elastic)[:, None]
        put = np.array([124., 104, 66]) * (.72 + .5 * noise(q, 210, 9))[:, None] * (.40 + .60 * a)[:, None]; base[inside] = put[inside]                                           # the plastic explosive shows in the opening
        tell(m, np.where(inside, .13, .07 * (1 + .5 * stain)) * a ** .8, np.where(inside, .50, .84 - .12 * stain), np.where(inside, .25 * noise(q, 210, 9), (1 - s) * (.05 * (1 - knit) + .025 * (1 - row) + .12 * elastic) - .22 * s))
        c[m] = base

    m = has("cup", "rivet")
    if m.any():
        q, a, yy, t, dd, nn = p[m], AO[m], y[m], ang[m], d[m], n[m]; big, mid, fine = noise(q, 42, 14), noise(q, 170, 15), noise(q, 640, 16)
        e = np.array([116., 97, 58]) * (.86 + .20 * big + .10 * (mid - .5) + .05 * (fine - .5))[:, None]
        rub = noise(q * (1, 1, 1), 95, 17); e = e * (1 - .20 * ss(.55, .8, rub))[:, None]
        text = np.zeros(len(q)); at = t - math.radians(FACE); arc = at * 28.0
        for s, x0, x1, y0, y1 in (("No 82-I", -14.0, 14.0, 21.4, 27.4), ("6 M B", -6.4, 6.4, 17.7, 20.7), ("5/43", -5.2, 5.2, 13.4, 16.5)):
            uu, vv = (arc - x0) / (x1 - x0), (y1 - yy) / (y1 - y0); k = (uu > 0) & (uu < 1) & (vv > 0) & (vv < 1) & (np.abs(nn[:, 1]) < .9)
            if k.any(): text[k] = np.maximum(text[k], SF.stamp(s, uu[k], vv[k], (x1 - x0) / (y1 - y0)))
        text = np.maximum(text, ((np.abs(arc) < 7.4) & (np.abs(yy - 17.1) < .22)).astype(float)); text *= ss(.18, .42, .6 * mid + .4 * fine)
        chip = ss(.55 + .5 * noise(q, 300, 18), .1, dd * 1e3) * ss(.46, .60, .45 * noise(q, 120, 19) + .55 * noise(q, 900, 27))                                         # paint off at the bead and the shoulder
        chip = ss(.35, .55, chip); lost = ss(.745, .765, .5 * noise(q, 260, 21) + .5 * noise(q, 760, 22)); chip = np.maximum(chip, lost); chip *= 1 - (np.abs(arc) < 15.5) * (yy > 13) * (yy < 28) * .92
        steel = np.array([100., 88, 72]) * (.75 + .4 * fine)[:, None]; rust = ss(.45, .8, noise(q, 260, 23))[:, None]; steel = steel * (1 - .55 * rust) + np.array([92., 58, 36]) * .55 * rust
        e = e * (1 - .88 * text[:, None]) + np.array([22., 20, 18]) * .88 * text[:, None]; e = e * (1 - chip[:, None]) + steel * chip[:, None]
        # what is left of the adhesive tape that kept the cap from turning
        ta = t - math.radians(FACE + 62); ink = ((np.abs(ta * 28 + (yy - 20) * .35) < 4.6 + 1.2 * (noise(q, 300, 24) - .5)) & (yy > 14.2 + 3 * noise(q, 200, 25)) & (yy < 29.0)); k = ink * ss(.34, .40, noise(q, 230, 26)); e = e * (1 - .85 * k[:, None]) + np.array([176., 160, 122]) * (.80 + .3 * fine)[:, None] * .85 * k[:, None]
        bare = chip * (1 - .7 * rust[:, 0]); lit = .15 * (1 - .35 * ss(.55, .8, rub)) * (1 - chip) + .42 * bare; tell(m, (lit * (1 - .5 * k) + .02 * k) * a ** .8, (.46 + .14 * (mid - .5) + .10 * chip + .25 * chip * rust[:, 0]) * (1 - k) + .78 * k, .05 * chip - .14 * k)
        spec = SF._studio_spec(nn, .30 + .25 * mid) * 34 * np.clip(a, 0, 1); dirt = ss(.62, .30, a); e = (e + spec[:, None]) * (.38 + .62 * a)[:, None]; c[m] = e * (1 - .3 * dirt[:, None]) + np.array([52., 44, 34]) * .3 * dirt[:, None]

    m = has("cap", "fuze")
    if m.any():
        q, a, yy, nn, dd, rr = p[m], AO[m], y[m], n[m], d[m], r[m]; cap = has("cap")[m]; mid, fine = noise(q, 110, 31), noise(q, 430, 32)
        b = np.array([31., 27, 25]) * (.82 + .30 * mid + .10 * fine)[:, None]; wear = np.exp(-dd / .0011) * (.45 + .7 * noise(q, 240, 33)); b += np.array([46., 40, 34]) * wear[:, None]
        spec = SF._studio_spec(nn, .12 + .22 * noise(q, 60, 34)) * 105 * np.clip(a, 0, 1); b = (b + spec[:, None]) * (.40 + .60 * a)[:, None]
        top = cap & (yy > CAP1 - 1.6) & (nn[:, 1] > .45)                                                 # red: a fuze whose tape was cut short, so that it arms sooner
        paint_ = top * ss(.36, .44, .50 * noise(q, 120, 35) + .32 * noise(q, 330, 36) + .18 * fine) * ss(17.8 + 1.0 * mid, 16.2, rr)
        red = np.array([116., 33, 24]) * (.80 + .36 * mid)[:, None] * (.45 + .55 * a)[:, None] + spec[:, None] * .45; ring = ((np.abs(rr - 6.4) < .32) | (np.abs(rr - 14.6) < .30)) & top; b = b * (1 - paint_[:, None]) + red * paint_[:, None]; b *= np.where(ring, .74, 1)[:, None]
        dirt = ss(.60, .28, a); b = b * (1 - .32 * dirt[:, None]) + np.array([46., 40, 31]) * .32 * dirt[:, None]
        white = cap & (np.abs(ang[m] - math.radians(FACE + 24)) < .055 + .02 * fine) & (yy > 50 + 2 * mid) & (yy < 59.5); b[white] = b[white] * .3 + np.array([170., 162, 140]) * .7 * (.5 + .5 * a[white])[:, None]          # the painted stroke that stands over the cup's when it is screwed home
        cut = np.maximum(np.exp(-((rr - 6.4) / .30) ** 2), np.exp(-((rr - 14.6) / .30) ** 2)) * top; tell(m, .17 * (1 - .35 * paint_) * (1 - .35 * np.clip(wear, 0, 1)) * (1 - .5 * dirt) * a ** .8, .30 + .20 * noise(q, 60, 34) + .12 * paint_ + .15 * np.clip(wear, 0, 1) + .2 * dirt, .16 * cut - .04 * paint_ - .04 * white)
        c[m] = b

    m = has("tape")
    if m.any():
        q, a, yy = p[m], AO[m], y[m]; w = .90 + .07 * np.cos(ang[m] * 14.9 * 2 * math.pi / .75) + .06 * np.cos(yy * 2 * math.pi / .75) + .16 * (noise(q, 260, 41) - .5); c[m] = np.array([214., 194, 150]) * w[:, None] * (.42 + .58 * a)[:, None]
        tell(m, .06 * a ** .8, .85, .03 * (2 - np.cos(ang[m] * 14.9 * 2 * math.pi / .75) - np.cos(yy * 2 * math.pi / .75)))
    m = has("lead")
    if m.any(): q = p[m]; tell(m, (.34 + .14 * np.exp(-d[m] / .0006)) * (.75 + .45 * noise(q, 260, 42)) * AO[m] ** .8, .46, .05 * noise(q, 260, 42)); c[m] = np.array([104., 104, 108]) * (.75 + .45 * noise(q, 260, 42))[:, None] * (.42 + .58 * AO[m])[:, None] + np.exp(-d[m] / .0006)[:, None] * 34
    return np.clip(c, 0, 255)
