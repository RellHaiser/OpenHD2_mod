"""hafthohlladung.py : the German Hafthohlladung 3 kg (HHL 3), the magnetic anti-tank charge: a cone of explosive with a hollow in its base on a plywood plate, three pairs of magnets under it, the handle on top
with the igniter's yellow knob (seven seconds).
Shape after two real ones and relic parts photographed by dealers and the drawing in the US Army's Intelligence Bulletin. Sizes from the drawing and the photographs: 272 mm high without the igniter, the cone 146 mm wide.
Left out: the little chain with a hook at the plate that the drawing shows; the photographed ones have none.

It is one piece: the game takes the charge out of the hand in the moment it is placed, so nobody would see the igniter being pulled.
Millimetres in the script, metres in what `build` gives. The script's axes: y up from the magnets' poles (0) to the igniter, x right, z towards one of the magnets."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE.parents[1]) not in sys.path:
    sys.path.insert(0, str(HERE.parents[1]))

import cast as CA
from cast import Script, across, along, at, circ, round_poly, slab, turn_x, turn_y, vertical

# for tools/bake.py
WEIGHTED = True
UVANGLE = 66
UVMARGIN = 0.0016
GAIN = (1.0, 1.0)
UVPACK = "ADD"
WORLD_LODS = 4
FLAT = ()
FLATCOL = (12, 12, 13)
TAG = "hafthohlladung"

PLATE0, PLATE1, NECK, TOP = 70.0, 82.0, 173.0, 268.0       # the plate, where the cone ends in the handle, the handle's end
GRIP = 216.0                                              # the middle of the hand on the handle
SHORT, LONG = 87.6, 76.0                                  # how far the plate's short and long sides are from the middle
SINK = 1.5                                                # the poles go this far into the hull: no gap on a bent plate


def _fpv(p, n):
    """In the hand: the poles up (+y), the middle of the grip at 0."""
    s = np.array([-1.0, -1, 1]); return np.array(p, float) * s + (0, GRIP * 1e-3, 0), np.array(n, float) * s


def _world(p, n):
    """The game turns a charge's +z into the hull and puts its 0 on the surface."""
    f = lambda q: np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1); return f(np.array(p, float)) + (0, 0, SINK * 1e-3), f(np.array(n, float))


FRAMES = {"fpv": (_fpv, {"fpv_weapon": None}), "world": (_world, {"w_hafthohl": None})}


# --------------------------------------------------------------------------- shape

def outline(a=SHORT, b=LONG):
    """The plate: six sides, short and long in turn, the first short one at +z."""
    n = [(math.radians(60 * k), a if k % 2 == 0 else b) for k in range(6)]; o = []
    for (t0, d0), (t1, d1) in zip(n, n[1:] + n[:1]): o.append(tuple(np.linalg.solve([[math.sin(t0), math.cos(t0)], [math.sin(t1), math.cos(t1)]], [d0, d1])))
    return o


def spin(k): return " | rot(0,0,%d)" % (120 * k)


ARM = [(36.0, 70.0), (36.0, 33.0), (35.0, 24.0), (32.0, 15.4), (26.0, 7.2), (18.4, 0.0), (4.2, 0.0), (4.2, 5.6), (10.0, 10.6), (16.8, 18.0), (20.6, 26.0), (22.0, 35.0), (22.0, 70.0)]
R0, R1 = 62.4, 86.4                                        # a magnet from the inside to the outside
CONE = [(PLATE1 - .4, 70.6), (PLATE1 + .2, 72.2), (PLATE1 + 1.2, 73.0), (PLATE1 + 2.4, 72.8), (PLATE1 + 3.4, 71.6), (PLATE1 + 4.4, 69.6), (PLATE1 + 6.0, 68.4)] + CA.smooth([(150.0, 32.6), (164.0, 24.6), (169.5, 21.0), (NECK, 19.3), (174.4, 18.6)], 2)
HOLLOW = [(60.0, 50.0), (PLATE1 + 1, 50.0), (134.0, 19.0), (142.0, 13.2), (147.0, 7.2), (149.0, 1.4)]
HANDLE = [(NECK - 1, 18.9), (174.0, 19.3), (180.2, 19.3), (181.0, 18.6), (182.0, 18.2), (183.2, 18.6), (184.2, 19.2), (185.6, 19.2), (186.6, 18.5), (248.4, 18.5), (249.0, 19.3), (253.0, 19.4)] + \
         [q for k in range(4) for q in ((253.6 + 3.3 * k, 20.3), (254.6 + 3.3 * k, 20.7), (255.6 + 3.3 * k, 20.3), (256.6 + 3.3 * k, 19.2))][:-1] + [(266.4, 19.4), (267.4, 18.8), (TOP, 17.8)]
KNOB = [(TOP + 7.6, 4.2), (TOP + 8.6, 5.4), (TOP + 10.0, 7.2), (TOP + 12.0, 8.4), (TOP + 13.6, 8.9), (TOP + 14.2, 9.7), (TOP + 15.0, 9.9), (TOP + 15.8, 9.6), (TOP + 16.4, 8.8), (TOP + 18.2, 7.8), (TOP + 20.0, 5.9), (TOP + 21.0, 3.8), (TOP + 21.5, 1.4)]


def dome(r, h, y, x, z, n=16, up=1): return turn_y(sorted([(y - 1.5 * up, r), (y + .3 * h * up, r), (y + .7 * h * up, r * .78), (y + .95 * h * up, r * .42), (y + h * up, r * .12)]), n, x, z)


def nut_x(x0, x1, y, z, r, turned): return across([(x, [(z + r * math.cos(math.radians(60 * i + turned)), y + r * math.sin(math.radians(60 * i + turned))) for i in range(6)]) for x in (x0, x1)])


def script():
    P = Script()
    P.part("plate", slab(vertical, round_poly(outline(), 1.2, 2), PLATE0, PLATE1, .5), turn_y([(PLATE0 - 2, 58.0), (PLATE1 + 2, 58.0)], 72))
    P.part("cone", turn_y(CONE, 72), turn_y(HOLLOW, 56))
    P.part("handle", turn_y(HANDLE, 48), turn_y([(TOP - 1.6, 14.6), (TOP + 2, 14.6)], 40))
    P.part("handle", turn_y([(TOP - 3, 13.0), (TOP - .3, 13.0), (TOP + .3, 12.4)], 36))
    P.part("hex", vertical([(y, circ(0, 0, r, 6)) for y, r in ((TOP - .5, 7.6), (TOP + 3.0, 7.6), (TOP + 3.5, 7.1))])); P.part("hex", turn_y([(TOP + 3, 4.4), (TOP + 9, 4.4)], 24))
    P.part("knob", turn_y(KNOB, 36))
    r = np.random.default_rng(4)
    for k in range(3):
        for s in (-1, 1): P.part("magnet", slab(along, round_poly([(s * x, y) for x, y in ARM], [.8] * 5 + [1.6, 1.0] + [1.4] * 5 + [.8], 2), R0, R1, .9) + spin(k))
        P.part("block", slab(along, [(-22.2, 33.0), (22.2, 33.0), (22.2, 67.6), (-22.2, 67.6)], R0 + 2.6, R1 - 1.8, .6) + spin(k))
        for y in (25.5, 57.5):                               # through both arms, a nut on either end
            for s in (-1, 1):
                x = lambda a: s * a; q = (lambda a, b: (min(x(a), x(b)), max(x(a), x(b)))); z = (R0 + R1) / 2
                if y > 40 or True: P.part("bolt", turn_x([(q(20.8, 41.6)[0], 2.4), (q(20.8, 41.6)[1], 2.4)], 14, z, y) + spin(k)); P.part("nut", nut_x(*q(34.6, 39.6), y, z, 5.0, r.uniform(0, 60)) + spin(k))
        for s in (-1, 1): P.part("bolt", dome(3.9, 3.0, PLATE1, s * 30.5, 79.4) + spin(k), "box(9.0,1.1,1.6)" + " | rot(0,0,%.0f)" % r.uniform(0, 180) + at(s * 30.5, PLATE1 + 3.0, 79.4) + spin(k))
        for a in (30, 90):                                  # these hold the cone from below
            u = math.radians(a); P.part("nut", vertical([(y, [(64.6 * math.sin(u) + 4.4 * math.cos(math.radians(60 * i + a)), 64.6 * math.cos(u) + 4.4 * math.sin(math.radians(60 * i + a))) for i in range(6)]) for y in (PLATE0 - 3.4, PLATE0 + .5)]) + spin(k))
            P.part("bolt", turn_y([(PLATE0 - 5.2, 2.2), (PLATE0, 2.2)], 12, 64.6 * math.sin(u), 64.6 * math.cos(u)) + spin(k))
    return P.text()


def script_world(k):
    P = Script(); n = (32, 22, 12, 7)[k]; o = outline()
    if k == 0:
        P.part("plate", vertical([(PLATE0, o), (PLATE1, o)]), turn_y([(PLATE0 - 2, 58.0), (PLATE1 + 2, 58.0)], 28))
        P.part("cone", turn_y([(PLATE1 - .4, 71.0), (PLATE1 + 1.4, 73.0), (PLATE1 + 5, 69.4), (164.0, 24.6), (NECK, 19.3)], n), turn_y([(60.0, 50.0), (PLATE1 + 1, 50.0), (140.0, 15.0), (149.0, 3.0)], 20))
        P.part("handle", turn_y([(NECK - 1, 19.2), (185.6, 19.2), (186.6, 18.5), (248.6, 18.5), (254.0, 20.6), (265.0, 20.4), (TOP, 18.0)], 20)); P.part("hex", vertical([(TOP - .5, circ(0, 0, 7.6, 6)), (TOP + 3.5, circ(0, 0, 7.4, 6))]))
        P.part("knob", turn_y([(TOP + 3, 4.4), (TOP + 8.0, 4.4), (TOP + 13.6, 8.9), (TOP + 15.0, 9.9), (TOP + 18.2, 7.8), (TOP + 21.4, 2.4)], 14))
    elif k == 1:
        P.part("plate", vertical([(PLATE0, o), (PLATE1, o)])); P.part("cone", turn_y([(PLATE1 - .4, 72.6), (PLATE1 + 5, 69.6), (166.0, 23.6), (NECK, 19.3)], n))
        P.part("handle", turn_y([(NECK - 1, 18.8), (249.0, 18.6), (254.0, 20.6), (TOP, 19.6)], 14)); P.part("knob", turn_y([(TOP - .5, 5.4), (TOP + 8.0, 5.4), (TOP + 14.6, 9.8), (TOP + 21.4, 3.6)], 8))
    else:
        P.part("plate", vertical([(PLATE0, o), (PLATE1, o)])); P.part("cone", turn_y([(PLATE1 - .4, 72.6), (NECK, 19.3)], n)); P.part("handle", turn_y([(NECK - 1, 18.9), (TOP, 19.6)], max(n - 4, 5)))
        if k == 2: P.part("knob", turn_y([(TOP - .5, 5.4), (TOP + 14.6, 9.4), (TOP + 21.4, 4.4)], 6))
    arm = {0: ARM, 1: [ARM[i] for i in (0, 1, 3, 5, 6, 8, 10, 12)], 2: [ARM[i] for i in (0, 1, 5, 6, 10, 12)], 3: None}[k]
    for j in range(3):
        if k == 3: P.part("magnet", along([(R0, [(-36.0, 71.0), (-36.0, 30.0), (-18.0, 0.0), (18.0, 0.0), (36.0, 30.0), (36.0, 71.0)]), (R1, [(-36.0, 71.0), (-36.0, 30.0), (-18.0, 0.0), (18.0, 0.0), (36.0, 30.0), (36.0, 71.0)])]) + spin(j)); continue
        for s in (-1, 1): P.part("magnet", along([(z, [(s * x, y) for x, y in arm]) for z in (R0, R1)]) + spin(j))
        P.part("block", along([(z, [(-22.2, 33.0), (22.2, 33.0), (22.2, 70.5), (-22.2, 70.5)]) for z in (R0 + 2.6, R1 - 1.8)]) + spin(j))
        if k == 0:
            for s in (-1, 1):
                P.part("bolt", turn_y([(PLATE1 - 1, 3.9), (PLATE1 + 2.6, 2.6)], 6, s * 30.5, 79.4) + spin(j))
                for y in (25.5, 57.5): P.part("nut", nut_x(*sorted((s * 34.6, s * 39.8)), y, (R0 + R1) / 2, 4.8, 10) + spin(j))
    return P.text()


def pieces(level=-1):
    """Every closed piece: (name, points in metres, triangles)."""
    import sculta as SC
    return SC.load(str(HERE / "work" / (TAG + (".glb" if level < 0 else "_lod%d.glb" % level))))


def build(level): return [Part(n, v, f) for n, v, f in pieces(level)]                                    # noqa: F821 (tools/bake.py gives Part)


# --------------------------------------------------------------------------- paint

def paint(p, n, ids, names, AO, edge, noise):
    import surf as SF
    import surface_maps as SM
    tell = SM.teller(globals().get("SHOWN"))                                                             # for the normal and the specular map (tools/hand_maps.py)
    noise = SF.par(noise); has = lambda *q: np.isin(ids, [names.index(s) for s in q if s in names]); x, y, z = (p[..., i] * 1e3 for i in range(3)); c = np.zeros(p.shape); r = np.hypot(x, z); ss = SF.ss
    P = [type("P", (), {"v": v, "f": f})() for _, v, f in pieces()]; d = SF.edges(str(HERE), P, p, deg=24, reach=.0016)

    def rusty(q, f): t = ss(.35, .75, noise(q, 210, 61))[:, None]; return (np.array([80., 53, 37]) * (1 - t) + np.array([58., 42, 33]) * t) * (.74 + .5 * f)[:, None]

    m = has("cone", "handle", "hex")
    if m.any():
        q, a, yy, rr, dd, nn = p[m], AO[m], y[m], r[m], d[m] * 1e3, n[m]; big, mid, fine = noise(q, 30, 1), noise(q, 120, 2), noise(q, 560, 3)
        under = (nn[:, 1] < -.1) & (yy < 150) & (rr < 57) | ((rr < 50.3) & (yy < 150.2) & (yy > 81) & (nn[:, 1] < .05) & (rr < 70.5 - (yy - 82) * .60 - 6))                             # the hollow, bare pressed steel
        e = np.array([84., 92, 78]) * (.87 + .22 * big + .12 * (mid - .5) + .07 * (fine - .5))[:, None]                      # field grey
        e = e * (1 - .16 * ss(.52, .85, noise(q, 62, 4)))[:, None]; e += np.array([22., 22, 18]) * (ss(.55, .9, .6 * noise(q, 46, 5) + .4 * mid) * .45)[:, None]                             # faded and stained
        run = noise(q * (1, .12, 1), 330, 6); e *= (1 - .10 * ss(.55, .85, run))[:, None]                                    # rain and dirt that ran down
        held = np.exp(-((yy - GRIP) / 24) ** 2) * ss(17.6, 18.2, rr); e *= (1 - .10 * held)[:, None]                          # dark and smooth from hands
        n1, n2, n3 = noise(q, 88, 7), noise(q, 300, 8), noise(q, 820, 9); lost = .42 * n1 + .34 * n2 + .24 * n3
        near = np.exp(-dd / 1.3); rim = (yy < PLATE1 + 4.6) & (rr > 69); thread = (yy > 252) & (yy < TOP) & (rr > 19.9)
        chip = np.maximum(ss(.672, .694, lost + .05 * held), ss(.50, .58, near * (.30 + .75 * n2) + .22 * n3)); chip = np.maximum(chip, ss(.46, .60, .55 * n2 + .45 * n3) * (rim * .62 + thread * .80))
        steel = np.array([104., 101, 96]) * (.72 + .30 * mid + .22 * fine)[:, None]; k = ss(.44, .62, .6 * noise(q, 150, 10) + .4 * n3)[:, None]; bare = steel * (1 - k) + rusty(q, fine) * k
        halo = ss(.632, .672, lost) * (1 - chip); e = e * (1 - .30 * halo[:, None]) + np.array([88., 60, 40]) * .30 * halo[:, None]
        hexa = has("hex")[m]; chip = np.where(hexa, 1, chip); bare = np.where(hexa[:, None], np.array([88., 84, 78]) * (.7 + .4 * mid + .15 * fine)[:, None], bare)
        e = e * (1 - chip[:, None]) + bare * chip[:, None]
        for ys in (174.0, 182.0, 249.2): e *= (1 - .32 * np.exp(-((yy - ys) / .55) ** 2) * (rr > 17))[:, None]              # dirt in the joints
        spec = SF._studio_spec(nn, .30 + .22 * mid - .10 * held) * (26 + 34 * chip + 22 * held) * np.clip(a, 0, 1); dirt = ss(.66, .30, a); e = (e + spec[:, None]) * (.36 + .64 * a)[:, None]; e = e * (1 - .3 * dirt[:, None]) + np.array([48., 42, 34]) * .3 * dirt[:, None]
        u = under; t = ss(.40, .66, .6 * mid + .4 * fine[...])[:, None]; inner = (np.array([74., 68, 60]) * (1 - .6 * t) + rusty(q, fine) * .6 * t) * (.90 + .10 * np.cos(yy * 2 * math.pi / 1.3))[:, None] * (.42 + .58 * a)[:, None]; e[u] = inner[u]
        c[m] = e; f = k[:, 0]; joint = np.maximum.reduce([np.exp(-((yy - ys) / .40) ** 2) for ys in (174.0, 182.0, 249.2)]) * (rr > 17)
        lit = (.13 + .05 * held) * (1 - .4 * halo) * (1 - chip) + np.where(hexa, .36, .44 * (1 - .75 * f)) * chip; rough = (.52 - .12 * held + .10 * (mid - .5)) * (1 - chip) + (.44 + np.where(hexa, 0, .30 * f)) * chip
        tell(m, np.where(u, .34 * (1 - .7 * t[:, 0]), lit * (1 - .5 * dirt)) * a ** .8, np.where(u, .48 + .28 * t[:, 0], rough + .15 * dirt), np.where(u, .012 * (1 - np.cos(yy * 2 * math.pi / 1.3)), (.06 * chip + .02 * chip * f * n3) * ~hexa + .20 * joint))

    m = has("plate")
    if m.any():
        q, a, yy, dd, nn = p[m], AO[m], y[m], d[m] * 1e3, n[m]; side = np.abs(nn[:, 1]) < .5; mid, fine = noise(q, 110, 21), noise(q, 480, 22)
        g = noise(q * (.10, 1, 1), 420, 23); g2 = noise(q * (.05, 1, 1), 150, 24); wave = .5 + .5 * np.cos((z[m] + 5 * noise(q * (.5, 1, 1), 26, 25)) * 2 * math.pi / 7.5)                                    # grain along x on the faces
        w = np.array([80., 59, 42]) * (.74 + .30 * g + .16 * g2 + .10 * wave)[:, None]
        ply = (np.floor((yy - PLATE0) / 2.4 + .15 * (mid - .5)) % 2)[:, None]; end = noise(q, 640, 26); lay = np.array([88., 66, 47]) * (.80 + .28 * g)[:, None] * (1 - ply) + np.array([62., 46, 33]) * (.72 + .45 * end)[:, None] * ply      # five veneers at the edge
        glue = np.abs((yy - PLATE0) / 2.4 - np.round((yy - PLATE0) / 2.4)) < .07; lay = lay * np.where(glue, .62, 1)[:, None]; w = np.where(side[:, None], lay, w)
        oil = ss(.35, .85, .75 * noise(q, 40, 27) + .25 * mid); w *= (1 - .26 * oil)[:, None]
        rub = np.exp(-dd / 1.1) * ss(.35, .7, noise(q, 180, 28)); w += np.array([40., 32, 22]) * rub[:, None] * .7
        green = (nn[:, 1] > .5) * np.exp(-np.clip(r[m] - 73.2, 0, 9) / (.8 + 2.2 * noise(q, 160, 29))) * ss(.3, .5, mid); w = w * (1 - .55 * green[:, None]) + np.array([84., 92, 78]) * .55 * green[:, None]                                # the cone's paint was sprayed over its edge
        dent = ss(.70, .86, noise(q, 260, 30)); w *= (1 - .10 * dent)[:, None]; spec = SF._studio_spec(nn, .42) * 12 * a
        hole = np.minimum.reduce([np.hypot(x[m] - b, z[m] - e_) for b, e_ in _screws()]); w *= (1 - .38 * np.exp(-np.clip(hole - 3.9, 0, 9) / 1.3) * (nn[:, 1] > .5))[:, None]
        c[m] = (w + spec[:, None]) * (.36 + .64 * a)[:, None]
        tell(m, (.07 + .05 * oil * ~side + .04 * green) * a ** .8, .74 - .16 * oil * ~side - .10 * green, np.where(side, .10 * glue + .06 * ply[:, 0] * end, (.05 * (1 - g) + .03 * (1 - g2)) * (1 - .6 * green)) + .14 * dent)

    m = has("magnet")
    if m.any():
        q, a, yy, dd, nn = p[m], AO[m], y[m], d[m] * 1e3, n[m]; mid, fine, pit = noise(q, 100, 41), noise(q, 430, 42), noise(q, 900, 43)
        g = np.array([82., 81, 75]) * (.82 + .22 * mid + .10 * fine)[:, None]                                                 # cast magnet steel, hard and brittle, never machined but at the poles
        paint_ = ss(.30, .75, .75 * noise(q, 40, 44) + .25 * mid) * ss(4, 34, yy) * .75; g = g * (1 - paint_[:, None]) + np.array([76., 83, 71]) * (.84 + .26 * mid)[:, None] * paint_[:, None]                               # overspray
        k = ss(.50, .80, .6 * noise(q, 70, 45) + .28 * noise(q, 330, 46) + .12 * pit) * .70; g = g * (1 - k[:, None]) + rusty(q, fine) * k[:, None]
        g *= (1 - .20 * ss(.60, .85, pit) - .08 * ss(.60, .80, fine))[:, None]; wear = np.exp(-dd / .9) * ss(.32, .62, noise(q, 210, 47)); g += np.array([62., 60, 56]) * (wear * .75)[:, None]
        pole = (yy < 1.2) & (nn[:, 1] < -.6); line = noise(q * (1, 1, .06), 900, 48); g[pole] = (np.array([128., 126, 122]) * (.66 + .30 * line + .22 * mid)[:, None])[pole]                                                                # ground flat
        spec = SF._studio_spec(nn, .34 + .2 * mid) * (24 + 34 * wear) * a; c[m] = (g + spec[:, None]) * (.34 + .66 * a)[:, None]
        tell(m, np.where(pole, .50 * (.8 + .35 * line), .34 * (1 - .55 * paint_) * (1 - .65 * k) + .16 * wear) * a ** .8, np.where(pole, .36 + .10 * mid, .52 + .10 * paint_ + .22 * k - .10 * wear), np.where(pole, .008 * (1 - line), .10 * ss(.60, .85, pit) + .05 * ss(.60, .80, fine) + .05 * k * fine))
    m = has("block")
    if m.any():
        q, a, nn = p[m], AO[m], n[m]; mid, fine = noise(q, 110, 51), noise(q, 520, 52); g = np.array([56., 57, 58]) * (.78 + .30 * mid + .16 * fine)[:, None]; g += np.array([34., 32, 28]) * (np.exp(-d[m] * 1e3 / .8) * noise(q, 230, 53))[:, None]
        k = ss(.60, .78, .6 * noise(q, 90, 54) + .4 * fine)[:, None] * .6; g = g * (1 - k) + rusty(q, fine) * .8 * k; c[m] = (g + (SF._studio_spec(nn, .4) * 16 * a)[:, None]) * (.36 + .64 * a)[:, None]; tell(m, .30 * (1 - 1.1 * k[:, 0]) * a ** .8, .46 + .40 * k[:, 0], .05 * k[:, 0] * fine)
    m = has("bolt", "nut")
    if m.any():
        q, a, nn = p[m], AO[m], n[m]; mid, fine = noise(q, 260, 55), noise(q, 700, 56); g = np.array([104., 98, 88]) * (.70 + .36 * mid + .16 * fine)[:, None]; k = ss(.42, .66, noise(q, 170, 57))[:, None] * .75; g = g * (1 - k) + rusty(q, fine) * k
        g += (np.exp(-d[m] * 1e3 / .5) * 34 * mid)[:, None]; c[m] = (g + (SF._studio_spec(nn, .28) * 40 * a)[:, None]) * (.38 + .62 * a)[:, None]; tell(m, .42 * (1 - .85 * k[:, 0]) * a ** .8, .40 + .42 * k[:, 0], .05 * k[:, 0] * fine)
    m = has("knob")
    if m.any():
        q, a, nn, dd = p[m], AO[m], n[m], d[m] * 1e3; mid, fine = noise(q, 210, 58), noise(q, 700, 59); g = np.array([186., 146, 38]) * (.84 + .20 * mid + .08 * fine)[:, None]                                                    # yellow: seven seconds
        chip = np.maximum(ss(.62, .67, .5 * noise(q, 260, 60) + .5 * fine), ss(.52, .60, np.exp(-dd / .8) * (.35 + .7 * mid))); g = g * (1 - chip[:, None]) + np.array([92., 88, 80]) * (.7 + .5 * fine)[:, None] * chip[:, None]
        c[m] = (g + (SF._studio_spec(nn, .20) * 46 * a)[:, None]) * (.40 + .60 * a)[:, None]; tell(m, (.16 * (1 - chip) + .42 * chip) * a ** .8, .34 + .12 * chip + .08 * (mid - .5), .05 * chip)
    return np.clip(c, 0, 255)


def _screws():
    """x and z of the six screw heads on the plate."""
    o = []
    for k in range(3):
        t = math.radians(120 * k)
        for s in (-1, 1): o.append((s * 30.5 * math.cos(t) + 79.4 * math.sin(t), -s * 30.5 * math.sin(t) + 79.4 * math.cos(t)))
    return o
