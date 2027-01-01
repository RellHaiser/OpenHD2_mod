"""The list of parts of the Sturmgeschuetz III Ausf. G (tools/stug3g_source.py has its measures and explains the axes; X right, Y up, Z ahead, mm)."""
import numpy as np

import panzer3j_parts as j
from panzer3j_parts import cone, hinge, nut, small

a_ = np.array
NAMES = {'Loft04__lamps': 'Cylinder51__lamp', 'Loft04__lampglass': 'Cylinder51__lampglass'}      # the Ausf. J's small lamp on the frame of a headlamp, which this vehicle has not
PIPE = j.PIPE                                            # the exhausts' mouths
SKIRT = 1690.0                                           # X of the skirts' inner face
SHEETS = (2250.0, 1170.0, 240.0, -700.0, -1650.0)        # their joints, from the front
LOW, HIGH, FIRST, LAST = 555.0, 1805.0, 1290.0, 1460.0   # their lower edge, the upper one over the casemate, at the front end and at the rear
NOSE = [(x, 872) for x in (-800, -620, -330, -20, 330, 560, 800)] + [(x, 520) for x in (-760, -470, -160, 160, 470, 760)]                       # the bolts of the plates on the nose: X, Y
GLACIS = [(x, 2440) for x in (-760, -420, 420, 760)] + [(x, 2610) for x in (-840, -560, -280, 0, 280, 560, 840)]                            # and on the plate over it: X, Z
FACES = {1: (590, 690, 790, 890), -1: (-890, -760, -630, -500, -370, -240)}      # the bolts over the front plates: X
LOW_FACES = {1: (560, 670, 780, 890), -1: (-890, -235)}


def without(part, *names):
    """`part`, but for what this vehicle has not."""
    return lambda name, *e, **more: None if any(name.startswith(n) for n in names) else part(NAMES.get(name, name), *e, **more)


def hull(s, L, part, kind):
    solid, turned, rod, hull_of = s.solid, s.turned, s.rod, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, W, D = s.TUB, s.UPPER, s.DECK
    side = lambda P, x0, x1, *h: [solid(P, *sorted((k * x0, k * x1)), 'side', *h) for k, _ in s.BOTH]               # noqa: E731

    # ================= plates: what is under the casemate is the Ausf. J's
    part('telo__upper', 'Paint', solid([(-600, 1180), (-600, s.deck_y(-600)), *s.AFT[1:3], (-2470, 1180)], -W, W, 'side'))
    # the floor of the gun's room, and what shows below the front plates: plates of their own, as the hull's big face under the casemate counts as hidden
    z = s.FACE[0]
    part('telo__floor', 'Paint', s.box(s.BAY[0] - 70, s.BAY[1] + 30, 1180, s.FOOT[1] + 3, 980, 1380), s.box(s.BAY[0] - 70, s.BAY[1] + 30, 1180, s.FOOT[1] + 3, 1380, s.FOOT[0] + 4),
         *[s.box(x0, x1, 1180, s.FOOT[1] + 3, z0, z1) for x0, x1 in lod(((-900, -560), (-560, s.BAY[0] - 70)), *[((-900, s.BAY[0] - 70),)] * 3) + ((s.BAY[1] + 30, 900),)
           for z0, z1 in lod(((z - 60, z - 28), (z - 28, z + 2), (z + 2, s.FOOT[0] + 4)), *[((z - 60, s.FOOT[0] + 4),)] * 3)])
    part('telo__tub', 'Paint', solid([(1000, 1200), (1000, s.FOOT[1]), s.FOOT, s.BEND, s.KNEE, s.CHIN, *s.KEEL, (-2060, s.FLOOR), (-2330, 395), (-2330, 1200)], -B, B, 'side'))
    r0, r1 = s.REAR
    part('telo__overhang', 'Paint', solid([(-2466, 1200), (r0[0], r0[1]), r1, (r1[0] + 48, r1[1] - 4), (r0[0] + 52, r0[1] - 60), (-2330, 1070), (-2330, 1200)], -B + 25, B - 25, 'side'),
         *side([(-2320, 1190), (-2466, 1190), (r0[0] - 3, r0[1]), (r1[0] - 3, r1[1] - 6), (-2320, 838)], B - 30, B + 3))
    lip = [(-2440, 1246), (-2468, 1240), (-2578, 1116), (-2569, 1108), (-2462, 1228), (-2440, 1234)]
    part('Box01__strip', 'Paint', solid(lip, -W - 6, W + 6, 'side'))
    if L == 0:
        part('telo__welds', 'Paint', *[rod([(k * (W + 3), y, z) for z, y in ((-2462, 1236), (-2574, 1110))], 9, 5) for k, _ in s.BOTH])
    eye = [(2520, 1078), (2600, 1026), (2688, 958), (2752, 912), (2784, 862), (2776, 806), (2742, 778), (2676, 776), (2632, 800), (2570, 640), (2500, 640)]
    hole = s.circle(2716, 848, 34, lod(14, 8, 6, 5))
    part('telo__eyes', 'Paint', *side(eye, B - 28, B + 5, [hole] if L < 2 else ()), last=2)
    if L == 0:
        part('telo__eyerings', 'Paint', *[turned([(36, -6), (52, -6), (52, 6), (36, 6)], (k * x, 848, 2716), (1, 0, 0), 10) for k, _ in s.BOTH for x in (B + 7,)])
    loop = [(-2320, 860), (-2380, 850), (-2478, 800), (-2510, 742), (-2486, 690), (-2420, 670), (-2320, 690)]
    part('telo__rearhooks', 'Paint', *[solid(loop, *sorted((k * x, k * (x + 22))), 'side', [[(-2352, 812), (-2392, 806), (-2438, 780), (-2424, 756), (-2352, 740)]] if L == 0 else ()) for k, _ in s.BOTH for x in (B - 4, B - 96)], last=1)
    part('telo__rearpins', 'Paint', *[turned([(0, -112), (15, -112), (15, 30), (27, 34), (27, 46), (0, 48)], (k * B, 722, -2446), (k, 0, 0), 10) for k, _ in s.BOTH], last=0)

    j.fittings(s, L, part)
    j.suspension(s, L, part)
    j.fenders(s, L, without(part, 'Loft05__notek'), kind, stays=(-1700.0,))
    for k, name in ((1, 'Loft04'), (-1, 'Loft05')):                         # gussets hold the fender ahead of the casemate
        if L < 2:
            part(name + '__gussets', 'Paint', solid([(1368, 1246), (1610, 1246), (1596, 1256), (1380, 1352), (1368, 1352)], *sorted((k * 1262, k * 1270)), 'side'), solid([(1376, 1246), (1400, 1246), (1400, 1253), (1376, 1253)], *sorted((k * 960, k * 1262)), 'side'),
                 hull_of([(k * x, y, z) for x in (950, 957) for y, z in ((1248, 1760), (1248, 2060), (1330, 1780), (1246, 2060))]))
    j.deck(s, L, without(part, 'telo__lifts'), 'desert')
    if L == 0:
        t = np.linspace(-0.5, np.pi * 1.25, 7)
        for x, z in ((820, -690), (-820, -690)):
            y = s.deck_y(z)
            part('telo__lifts', 'Paint', rod([(x, y - 8, z - 30)] + [(x, y + 40 - 26 * np.cos(q), z + 26 * np.sin(q)) for q in t], 11, 6), s.box(x - 46, x + 46, y - 4, y + 9, z - 44, z + 26))


def front(s, L, part, kind):
    """The cover of the gears with its hatches, the nose with the plates bolted to it, lamp and travel lock."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    gy = s.glacis_y
    G = s.Plate([(-900, *s.FOOT[::-1]), (900, *s.FOOT[::-1]), (900, *s.BEND[::-1]), (-900, *s.BEND[::-1])], (0, 5000, 2000))
    N = s.Plate([(-900, *s.BEND[::-1]), (900, *s.BEND[::-1]), (900, *s.KNEE[::-1]), (-900, *s.KNEE[::-1])], (0, 2000, 4000))
    Q = s.Plate([(-900, *s.KNEE[::-1]), (900, *s.KNEE[::-1]), (900, *s.CHIN[::-1]), (-900, *s.CHIN[::-1])], (0, 700, 9000))
    n_, q_ = (P.at(0, 0, 1) - P.at(0, 0, 0) for P in (N, Q))
    late = kind == 'skirts'
    bolts = []
    for m in (-470, 470):                                                   # a hatch on each side, of two leaves
        for x0, x1 in ((m - 262, m - 4), (m + 4, m + 262)):
            q = [G.uv(G.on(x=X, z=z)) for X, z in ((x0, 1945), (x1, 1945), (x1, 2318), (x0, 2318))]
            part('telo__hatches', 'Paint', G.solid(s.c.rounded(q, 30, lod(2, 1, 0, 0)), -4, 7), last=1)
            if L == 0:
                part('telo__hatchlocks', 'Paint', turned([(0, 4), (17, 4), (17, 12), (0, 13)], G.on(x=(x0 + x1) / 2, z=1985), (0, 1, 0.12), 12))
        for X in (m - 200, m + 200):
            part('telo__pads', 'Paint', *hinge(s, L, G, G.on(x=X, z=2322), 110, 42, bolts), last=1)
    part('telo__padbolts', 'Paint', *bolts, last=0)
    # the strip that keeps splashes off the visor
    part('telo__splash', 'Paint', hull_of([(X + e * h, gy(z) + y, z) for X, h in ((-190, 16), (-870, -16)) for z, y, e in ((1846, -4, 0), (1920, -4, 0), (1872, 44, 1), (1882, 46, 1))]), last=2)

    # ---- 30 mm bolted to the nose's 50
    if L < 3:
        z0, z1 = s.BEND[0] + 22, s.KNEE[0] - 2
        q = [N.uv(N.on(x=x, z=z)) for x, z in ((-905, z0), (905, z0), (905, z1), (-905, z1))]
        part('telo__glacisplate', 'Paint', N.solid(q, -4, 30))
        q = [Q.uv(Q.on(x=x, y=y)) for x, y in ((-905, s.KNEE[1] - 4), (905, s.KNEE[1] - 4), (905, s.CHIN[1] + 6), (-905, s.CHIN[1] + 6))]
        part('telo__noseplate', 'Paint', Q.solid(q, -4, 30))
    if L < 2 and not late:                                                  # (later the nose is one plate of 80 mm)
        part('telo__nosebolts', 'Paint', *[cone(s, Q.on(x=x, y=y) + q_ * 30, q_, 22, 24) for x, y in NOSE], *[cone(s, N.on(x=x, z=z) + n_ * 30, n_, 22, 24) for x, z in GLACIS])
    # ---- the shaded driving light on its foot
    x, z = (-150 if late else -20), 2520
    o = N.on(x=x, z=z) + n_ * 30
    y = o[1]
    part('Cylinder06__foot', 'Paint', hull_of([(x + a * 44, y + h, z + d) for a in (-1, 1) for h, d in ((-20, 46), (20, -44), (36, 40), (36, -44))]), turned([(0, 20), (26, 20), (24, 60), (18, 66), (18, 96), (0, 96)], (x, y, z), (0, 1, 0), 12), last=1)
    if L < 3:
        ring = lambda h, a, b, d: [(x + a * np.sin(t), y + h, z + d + (b * np.cos(t) if np.cos(t) > 0 else 0.72 * a * np.cos(t))) for t in np.linspace(0, 2 * np.pi, (14, 8, 6, 0)[L], endpoint=False)]       # noqa: E731
        part('Cylinder06__lamp', 'Paint', hull_of(ring(88, 62, 100, 0) + ring(106, 70, 110, 0) + ring(134, 48, 58, -6) + ring(146, 22, 24, -8)))
    if L == 0:
        part('telo__cablelamp', 'Rubber', rod([(x + 30, y + 30, z - 40), (x + 50, gy(2400) + 30, 2400), (x + 60, gy(2340) + 8, 2340), (x + 62, gy(2200) + 6, 2200), (x + 20, gy(1960) + 6, 1960)], 7, 5))
    # ---- the barrel's travel lock, laid down between the hatches
    if late:
        X, Z = s.GUN[0], 2330
        Y = gy(Z)
        part('telo__lockfoot', 'Paint', box(X - 62, X + 62, Y - 4, Y + 10, Z - 44, Z + 62), *[solid([(Z - 30, Y), (Z + 44, Y), (Z + 22, Y + 74), (Z - 14, Y + 74)], X + a - 7, X + a + 7, 'side') for a in (-44, 44)], last=1)
        up = lambda z, h: (X, gy(z) + h, z)                                 # noqa: E731
        part('telo__lock', 'Paint', rod([up(Z + 6, 50), up(1976, 46)], 24, lod(10, 6, 5, 4)), rod([(X - 52, Y + 50, Z + 6), (X + 52, Y + 50, Z + 6)], 15, lod(8, 5, 4, 4)), last=2)
        t = np.linspace(0.06 * np.pi, 0.94 * np.pi, lod(9, 5, 3, 3))
        fork = [(X + r * np.cos(q), 1880 + r * np.sin(q)) for r, T in ((80, t), (106, t[::-1])) for q in T]
        part('telo__lock', 'Paint', solid(fork, gy(1950) + 26, gy(1950) + 64, 'flat'), last=1)


def casemate(s, L, part, kind):
    """The casemate: two bodies beside the gun's room, one behind it, a box over each fender."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    W = s.UPPER
    zf = s.face_z
    zb, yb = zf(s.PLATE) - 64, s.PLATE
    fall = (s.BROW[1] - yb) / (zb - s.BROW[0])                              # the sloping plates behind the front plates
    ry = s.roof_y

    def meet(x):
        """Where the sloping plate ends at the roof."""
        z = s.BROW[0]
        for _ in range(8):
            z = zb - (ry(x, z) - yb) / fall
        return z
    rear = lambda y: np.interp(y, (1250, 1860), (s.SIDE[1][0], s.SIDE[1][1]))        # noqa: E731
    end = lambda x: (x, ry(x, rear(ry(x, -550))), rear(ry(x, -550)))         # noqa: E731
    for xs in ((-W, -s.RIDGE, s.BAY[0]), (s.BAY[1], W)):
        P = [p for x in xs for p in ((x, 1236, zf(1236) - 64), (x, yb, zb), (x, ry(x, meet(x)), meet(x)), (x, 1236, rear(1236)), end(x))]
        part('vez__body', 'Paint', hull_of(P))
    part('vez__bay', 'Paint', hull_of([p for x in s.BAY for p in ((x, 1236, s.BROW[0]), (x, ry(x, s.BROW[0]), s.BROW[0]), (x, 1236, rear(1236)), end(x))] + [(s.RIDGE, ry(s.RIDGE, s.BROW[0]), s.BROW[0]), end(s.RIDGE)]))
    # the boxes over the fenders
    (z0, z1), (z2, z3) = s.SIDE
    ahead = lambda y: z0 - (y - s.SILL[1]) * (z0 - z1) / (s.EAVE[1] - s.SILL[1])         # noqa: E731

    def front_at(x):
        y = 1830.0
        for _ in range(8):
            y = ry(x, ahead(y))
        return (x, y, ahead(y))
    for k, _ in s.BOTH:
        P = [(k * x, y, z) for x, y, z in ((880, 1236, ahead(1236)), front_at(880), front_at(s.EAVE[0]), (s.SILL[0] + 3, 1236, ahead(1236)), (880, 1236, rear(1236)), end(880), end(s.EAVE[0]), (s.SILL[0] + 3, 1236, rear(1236)))]
        part('vez__box', 'Paint', hull_of(P))

    # ---- the front plates: 50 mm, and 30 mm bolted to them; in the left one the driver's visor
    F = s.Plate([(-W, 1250, zf(1250)), (W, 1250, zf(1250)), (W, yb, zf(yb)), (-W, yb, zf(yb))], (0, 1400, 6000))
    out = F.at(0, 0, 1) - F.at(0, 0, 0)
    x = s.DRIVER
    at = lambda X, y: F.uv(F.on(x=X, y=y))                                  # noqa: E731
    left, right = ((-W - 6, 1244), (s.BAY[0] + 40, 1244), (s.BAY[0], yb), (-W - 6, yb)), ((s.BAY[1] - 66, 1244), (W + 6, 1244), (W + 6, yb), (s.BAY[1], yb))
    opening = [at(x + a, y) for a, y in ((-274, 1252), (274, 1252), (274, 1452), (240, 1492), (-240, 1492), (-274, 1452))]
    for P, hole in ((left, [opening]), (right, [])):
        if L < 3:
            part('vez__face', 'Paint', F.solid([at(*p) for p in P], -70, -30))
            m = a_(P).mean(0)
            part('vez__facebolted', 'Paint', F.solid([at(*(m + (a_(p) - m) * (0.985, 0.97))) for p in P], -32, 0, hole if L < 2 else []))
        else:
            part('vez__face', 'Paint', F.solid([at(*p) for p in P], -70, 0))
    if L < 2:
        part('vez__facebolts', 'Paint', *[cone(s, F.on(x=X, y=1524), out, 21, 24) for k in (1, -1) for X in FACES[k]], *[cone(s, F.on(x=X, y=1284), out, 21, 24) for k in (1, -1) for X in LOW_FACES[k]])
    fz = lambda y: zf(y) - 30                                               # noqa: E731
    bar = [(-6, 1470), (22, 1466), (92, 1424), (98, 1412), (98, 1376), (84, 1356), (-6, 1356)]
    P = [(X, y, fz(y) + z) for z, y in bar for X in (x - 262, x + 262)]
    if L < 2:                                                               # (its ends are cut back)
        P = [(x + e * w, y, fz(y) + z) for z, y in bar for e in (-1, 1) for w in ((262,) if z < 30 else (238,))]
    part('vez__visorbar', 'Paint', hull_of(P))
    block = lambda x0, x1, y0, y1, d: hull_of([(X, y, fz(y) + z) for X in (x0, x1) for y in (y0, y1) for z in (-6, d if y == y1 else d - 14)])        # noqa: E731
    part('vez__visorblock', 'Paint', block(x - 212, x - 150, 1268, 1380, 74), block(x + 150, x + 212, 1268, 1380, 74), block(x - 212, x + 212, 1256, 1296, 74), last=1)
    part('vez__visorblock', 'Paint', block(x - 212, x + 212, 1256, 1358, 74), first=2, last=2)
    part('vez__visorslit', 'Dark', block(x - 151, x + 151, 1294, 1380, 34), last=1)
    part('vez__visorglass', 'Lens', block(x - 120, x + 120, 1306, 1380, 40), last=0)
    if L == 0:
        part('vez__visorbolts', 'Paint', *[cone(s, F.on(x=x + a, y=1310) - out * 30, out, 13, 12) for a in (-240, 240)])
        # welds: where the plates meet
        lines = [[(k * p[0], p[1], p[2]) for p in (front_at(s.EAVE[0]), (s.SILL[0], 1252, ahead(1252)))] for k in (1, -1)]
        lines += [[(k * (W + 1), y, z) for y, z in ((yb, zb + 2), (ry(W, meet(W)), meet(W)))] for k in (1, -1)]
        lines += [[(k * p[0], p[1], p[2]) for p in (front_at(W), front_at(s.EAVE[0]))] for k in (1, -1)]
        lines += [[(X, yb, zb), (X, ry(X, meet(X)), meet(X))] for X in s.BAY]
        lines += [[(k * W, 1252, ahead(1252) + 2), (k * s.SILL[0], 1252, ahead(1252) + 2)] for k in (1, -1)]
        part('vez__welds', 'Paint', *[rod(q, 8, 5) for q in lines])
    # ---- hooks to lift it by: on the front plates' sides, ahead and behind
    if L < 2:
        for k, _ in s.BOTH:
            hook = [(1612, 1452), (1560, 1470), (1520, 1452), (1512, 1412), (1536, 1380), (1566, 1392)]
            part('vez__hooks', 'Paint', rod([(k * (W + 22), y, z) for z, y in hook], 13, lod(7, 5, 4, 4)), box(*sorted((k * (W - 2), k * (W + 12))), 1430, 1500, 1560, 1626))
            y, z = 1690, rear(1690)
            part('vez__hooks', 'Paint', rod([(k * 1060, y + 60, z + 6), (k * 1070, y + 64, z - 46), (k * 1100, y + 20, z - 62), (k * 1110, y - 34, z - 48), (k * 1104, y - 50, z + 2)], 14, lod(7, 5, 4, 4)))
    if L == 0:                                                              # eyes on the roof's edge, a row of bolts that hold the boxes down
        part('vez__sillbolts', 'Paint', *[nut(s, (k * (s.SILL[0] + 2), 1266, z), (k, 0.18, 0), 11, 9) for k in (1, -1) for z in np.linspace(-590, 1290, 9)])
        part('vez__sill', 'Paint', *[box(*sorted((k * (s.SILL[0] - 6), k * (s.SILL[0] + 34))), 1249, 1257, z2 + 10, z0 - 30) for k in (1, -1)])


def roof(s, L, part, kind):
    """The commander's cupola, the loader's hatch with machine gun and shield, the sight's opening, the ventilator, the aerials."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    ry = s.roof_y
    late = kind == 'skirts'
    Y = (0, 1, 0)

    # ---- the cupola: a drum half sunk into the sloping roof, seven periscopes round the lid
    x0, z0 = s.CUPOLA
    at = (x0, 0, z0)
    top = 2042.0
    P = [(0, 1700), (372, 1700), (372, top - 16), (362, top - 4), (344, top), (338, top + 8), (0, top + 8)] if L < 2 else [(0, 1700), (372, 1700), (366, top), (0, top + 4)]
    part('poklop__drum', 'Paint', turned(P, at, Y, 16, lod(36, 24, 14, 10)))
    turns = [i * 2 * np.pi / 7 for i in range(7)]
    place = lambda q, r, e, y: (x0 + r * np.sin(q) + e * np.cos(q), y, z0 + r * np.cos(q) - e * np.sin(q))       # noqa: E731
    wedge = lambda q, r0, r1, w, y0, y1, dr=0: hull_of([place(q, r, e * w, y) for e in (-1, 1) for r, y in ((r0, y0), (r1, y0), (r0, y1), (r1 - dr, y1))])      # noqa: E731
    part('poklop__scopes', 'Paint', *[wedge(q, 262, 336, 66, top, top + 52, 16) for q in turns], last=2)
    part('poklop__scopeglass', 'Lens', *[wedge(q, 330, 335, 48, top + 12, top + 38) for q in turns], last=0)
    part('poklop__ring', 'Paint', turned([(244, top + 2), (262, top + 2), (262, top + 30), (244, top + 30)], at, Y, 16, lod(30, 18, 0, 0)), last=1)
    lid = [(0, top + 6), (240, top + 6), (240, top + 34), (226, top + 46), (0, top + 52)] if L < 2 else [(0, top), (240, top), (236, top + 44), (0, top + 48)]
    part('poklop__lid', 'Paint', turned(lid, at, Y, 16, lod(30, 18, 10, 8)))
    if L == 0:
        part('poklop__rail', 'Paint', turned([(343, top + 60), (352, top + 56), (361, top + 60), (361, top + 69), (352, top + 73), (343, top + 69)], at, Y, 16, 24), *[rod([place(t + np.pi / 7, 352, 0, y) for y in (top - 2, top + 66)], 8, 6) for t in turns])
        part('poklop__lidhinge', 'Paint', *[wedge(np.pi + e, 196, 300, 24, top + 40, top + 62, 10) for e in (-0.22, 0.22)], rod([place(np.pi, 262, e, top + 54) for e in (-92, 92)], 13, 8), rod([(x0 + 110, top + h, z0 + d) for d, h in ((-50, 46), (-44, 82), (44, 82), (50, 46))], 8, 6))
        part('poklop__bolts', 'Paint', *[nut(s, place(t + np.pi / 7, 356, 0, top - 2), Y, 9, 8) for t in turns for _ in (0,)])
    if late:                                                                # a cast wedge ahead of it turns shells away
        n = lod(9, 6, 4, 3)
        T = np.linspace(-1.18, 1.18, n)
        low = [(x, ry(x, z) - 8, z) for t in T for x, _, z in (place(t, 560 - 60 * abs(t), 0, 0),)]
        high = [place(t, 384, 0, top - 30) for t in T]
        part('vez__deflector', 'Paint', hull_of(low + high + [(x, 1830, z) for x, _, z in (place(t, 380, 0, 0) for t in T)]))

    # ---- the loader's hatch: two lids, one behind the other; the machine gun's shield ahead of them
    x1, z1 = s.LOADER
    R = s.Plate([(x, ry(x, z), z) for x, z in ((s.RIDGE + 2, 400), (1170, 400), (1170, -400))], (700, 5000, 0))
    up = R.at(0, 0, 1) - R.at(0, 0, 0)
    bolts = []
    xa, xb = s.RIDGE + 24, 900
    for za, zb in ((232, 26), (18, -236)):
        q = [R.uv(R.on(x=x, z=z)) for x, z in ((xa, za), (xb, za), (xb, zb), (xa, zb))]
        part('Box19__loader', 'Paint', R.solid(s.c.rounded(q, 26, lod(2, 1, 0, 0)), -6, 16), last=2)
        if L == 0:
            part('Box19__loaderhandles', 'Paint', rod([R.on(x=(xa + xb) / 2 + a, z=(za + zb) / 2) + up * h for a, h in ((-60, 12), (-54, 44), (54, 44), (60, 12))], 8, 6))
    for z in (246, -250):
        for x in (xa + 90, xb - 90):
            part('Box19__loaderpads', 'Paint', *hinge(s, L, R, R.on(x=x, z=z), 96, 36, bolts), last=1)
    part('Box19__loaderbolts', 'Paint', *bolts, last=0)
    X, Z = s.SHIELD
    foot = lambda x: ry(x, Z) + 10                                          # noqa: E731
    S = s.Plate([(X - 300, 1950, Z + 30), (X + 300, 1950, Z + 30), (X + 300, 2360, Z - 40)], (X, 2200, 5000))
    so = S.at(0, 0, 1) - S.at(0, 0, 0)
    q = [S.uv(S.on(x=X + a, y=y)) for a, y in ((-336, foot(X - 336)), (336, foot(X + 336)), (286, 2372), (262, 2392), (-262, 2392), (-286, 2372))]
    slot = [S.uv(S.on(x=X + a, y=y)) for a, y in ((-44, 2112), (44, 2112), (44, 2262), (22, 2282), (-22, 2282), (-44, 2262))]
    part('Box04__guard', 'Paint', S.solid(q, 0, lod(10, 10, 12, 16), [slot] if L < 2 else []))
    if L < 2:
        part('Box04__guardhinge', 'Paint', rod([(X + a, foot(X + a) + 2, Z + 40) for a in (-250, 250)], 14, lod(8, 5, 4, 4)))
    if L == 0:
        part('Box04__guardhinge', 'Paint', *[hull_of([S.on(x=X + a + e * w, y=y) + so * d for e in (-1, 1) for y, w, d in ((1960, 26, 8), (2040, 16, 8), (1960, 26, 18), (2040, 16, 16))]) for a in (-180, 180)],
             *[rod([S.on(x=X + a, y=2020) - so * 2, (X + a, foot(X + a), Z - 150)], 9, 6) for a in (-210, 210)])
        part('Box04__guardbolts', 'Paint', *[nut(s, S.on(x=X + a, y=y) + so * 10, so, 9, 7) for a, y in ((-76, 2130), (76, 2130), (-76, 2240), (76, 2240), (-180, 2062), (180, 2062))])

    # the machine gun (near by it is our MG 34: tools/build_stug3g.py)
    X, Y_, Z = s.MG
    part('BARREL01_00__sleeve', 'Steel', turned([(0, -60), (24, -60), (24, 420), (13, 430), (13, 480), (0, 480)], (X, Y_, Z), (0, 0, 1), 10), box(X - 24, X + 24, Y_ - 46, Y_ + 34, Z - 400, Z - 60), last=2)

    # ---- the gunner's sight: a curved slide over its slot, its head sticking out
    x2, z2_ = s.SIGHT
    y = ry(x2, z2_)
    part('Mesh04__sight', 'Paint', hull_of([(x2 + a, ry(x2, z) + h, z) for a in (-190, 190) for h, z in ((-6, z2_ + 150), (12, z2_ + 140), (12, z2_ - 170), (-6, z2_ - 180))]), last=2)
    part('Mesh04__sightslot', 'Dark', hull_of([(x2 + a, ry(x2, z) + h, z) for a in (-96, 96) for z in (z2_ - 60, z2_ + 74) for h in (8, 15)]), last=1)
    part('Mesh04__scope', 'Paint', hull_of([(x2 + a * w, y + h, z2_ + d) for a in (-1, 1) for w, h, d in ((48, -10, 44), (48, -10, -44), (48, 96, 52), (40, 124, 30), (40, 124, -30), (48, 96, -44))]), last=2)
    part('Mesh04__scopeglass', 'Lens', hull_of([(x2 + a * 32, y + h, z2_ + d) for a in (-1, 1) for h, d in ((40, 44), (88, 52), (40, 53), (88, 54))]), last=1)
    if L == 0:
        part('Mesh04__sightrails', 'Paint', *[hull_of([(x2 + a + e, ry(x2, z) + h, z) for e in (-14, 14) for h in (-4, 24) for z in (z2_ + 130, z2_ - 160)]) for a in (-180, 180)])

    # ---- the ventilator: early on the roof, later in the rear wall
    fan = [(0, -10), (150, -10), (150, 8), (118, 12), (118, 34), (168, 40), (168, 52), (150, 64), (0, 70)] if L == 0 else [(0, -10), (118, -10), (118, 34), (168, 40), (150, 64), (0, 68)]
    if late:
        y = 1700
        part('Mesh01__fan', 'Paint', turned(fan, (230, y, -650 + (y - 1250) * 90 / 610), (0, 0.14, -1), 26), last=2)
    else:
        part('Mesh01__fan', 'Paint', turned(fan, (60, ry(60, -330), -330), (0, 1, 0.03), 26), last=2)
    if L == 0:
        part('vez__roofplate', 'Paint', *[hull_of([(x + e, ry(x, z) + h, z) for e in (-9, 9) for h in (-4, 5) for z in (1000, -520)]) for x in (-s.RIDGE - 10, s.RIDGE + 10)])
        part('vez__roofbolts', 'Paint', *[nut(s, (x, ry(x, z) + 1, z), (0, 1, 0), 15, 7) for x in (-60, 330) for z in (940, 560, 120, -460)], *[nut(s, (k * 1120, ry(1120, z) + 1, z), (k * 0.14, 1, 0), 15, 7) for k in (1, -1) for z in (820, 420, 0, -470)])

    # ---- two aerials at the rear wall
    for k, _ in s.BOTH:
        x, y, z = k * 905, 1700, -650 + (1700 - 1250) * 90 / 610
        part('Krabice01__aerialfoot', 'Rubber', turned([(0, -60), (34, -60), (34, -10), (24, 0), (22, 44), (28, 50), (28, 74), (13, 84), (0, 84)], (x, y + 40, z - 52), Y, 12), last=1)
        part('Krabice01__aerialbase', 'Paint', box(x - 40, x + 40, y - 34, y - 18, z - 92, z + 4), box(x - 40, x + 40, y - 60, y + 30, z - 8, z + 4), last=2)
        part('Krabice01__aerial', 'Steel', rod([(x, y + 120, z - 52), (x + k * 6, y + 900, z - 64), (x + k * 14, y + 1700, z - 84)], 7, 5), last=1)


def brake(s, L, part, o, m):
    """The muzzle brake with two openings on either side, and the barrel behind it: the L/48 of the Panzer IV (panzer4g_parts.py)."""
    turned, hull_of = s.turned, s.hull_of
    B, ahead = 'BARREL02_00', (0, 0, 1)
    b = m - 430
    full = [(0, b), (67, b), (67, b + 96), (72, b + 104), (86, b + 170), (112, b + 188), (112, b + 224), (96, b + 236), (86, b + 246), (86, m - 128), (112, m - 112), (112, m - 62), (76, m), (44, m), (44, m - 30), (0, m - 30)]
    body = turned(full if L < 2 else [(0, b), (67, b), (70, b + 110), (112, b + 190), (90, b + 236), (90, m - 130), (112, m - 110), (110, m - 60), (74, m), (0, m)], o, ahead, 24)
    if L < 2:
        for za, zb, w in ((b + 122, b + 180, 46), (b + 240, m - 122, 56)):
            body += ' | cut(%s)' % hull_of([(o[0] + x, o[1] + a * y, z) for x in (-200, 200) for a in (-1, 1) for y, z in ((w - 12, za), (w, za + 12), (w, zb - 6), (w - 6, zb))])
    part(B + '__brake', 'Paint', body)
    part(B + '__bore', 'Dark', turned([(0, m - 36), (44, m - 36), (44, m - 28), (0, m - 28)], o, ahead, 14), last=1)
    part(B + '__brakebore', 'Dark', turned([(0, b + 60), (40, b + 60), (40, m - 34), (0, m - 34)], o, ahead, 14), last=1)       # (the way of the shell, seen through the openings)
    P = [(0, 1500), (76, 1500), (76, 2420), (70, 2432), (57, m - 700), (55, b - 44), (63, b - 40), (63, b + 4), (0, b + 4)]
    part(B + '__tube', 'Paint', turned(P if L < 2 else [(0, 1500), (74, 1500), (55, b + 4), (0, b + 4)], o, ahead, 24))


def gun(s, L, part, kind):
    """What moves with the gun: the mantlet, the sleeve of the recoil gear, the barrel."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    X, G, Z = s.GUN
    o, ahead = (X, G, 0), (0, 0, 1)
    S = 'Celo_veze01'
    brake(s, L, part, o, s.MUZZLE)
    if kind != 'skirts':
        # ---- a box welded of plates, the front one bolted on
        f = a_([(-277, 1924, 1606), (277, 1924, 1606), (182, 1428, 1690), (-182, 1428, 1690)], float)
        n = a_((0, 84, 496)) / np.hypot(84, 496)
        r = a_([(-277, 1924, 1070), (277, 1924, 1070), (262, 1470, 1080), (-262, 1470, 1080), (240, 1416, 1230), (-240, 1416, 1230)], float)
        move = lambda P: [p + (X, 0, 0) for p in P]                         # noqa: E731
        part(S + '__mantlet', 'Paint', hull_of(move([*f, *r])))
        if L < 3:
            m = f.mean(0)
            g = m + (f - m) * (1.018, 1.012, 1.012)
            part(S + '__plate', 'Paint', hull_of(move([*(g - n * 10), *(g + n * 34)])))
        if L < 2:
            part(S + '__platebolts', 'Paint', *[cone(s, a_((X + x, y, 1606 + (1924 - y) * 84 / 496)) + n * 34, n, 22, 24) for x, y in ((-220, 1872), (220, 1872), (-212, 1640), (212, 1640), (-172, 1470), (172, 1470))])
            sides = [(k, [a_((k * (277 - (1924 - y) * 95 / 496 * (z > 1400)), y, z)) for y, z in ((1872, 1180), (1872, 1500), (1500, 1180))]) for k in (1, -1)]
            part(S + '__sidebolts', 'Paint', *[cone(s, p + (X + k * 1, 0, 0), (k, -0.15, 0), 17, 16) for k, P in sides for p in P[:2]], last=0)
        e0 = 2250
        P = [(0, 1560), (168, 1560), (168, 1700), (160, 1716), (152, 2180), (160, 2186), (162, 2196), (162, 2232), (152, e0), (96, e0 + 4), (90, e0 - 12), (0, e0 - 12)]
        part(S + '__sleeve', 'Paint', turned(P if L == 0 else [(0, 1560), (168, 1560), (150, 2180), (160, 2200), (152, e0), (0, e0)], o, ahead, 30))
        if L == 0:
            part(S + '__sleevebolts', 'Paint', *[nut(s, (X + 124 * np.cos(t), G + 124 * np.sin(t), e0 + 1), ahead, 10, 8) for t in np.arange(8) * np.pi / 4 + 0.39], *[nut(s, (X + 160 * np.cos(t), G + 160 * np.sin(t), 2214), (np.cos(t), np.sin(t), 0), 9, 7) for t in np.arange(8) * np.pi / 4])
    else:
        # ---- the cast one ("Saukopf"): Z, half the width, the middle's Y, half the height, how square
        rows = [(1066, 262, 1690, 222, 3.2), (1110, 282, 1692, 244, 3.0), (1260, 292, 1692, 254, 2.8), (1420, 290, 1688, 250, 2.6), (1560, 276, 1674, 236, 2.4), (1690, 250, 1654, 216, 2.25), (1810, 218, 1630, 197, 2.1),
                (1930, 190, 1605, 181, 2.0), (2040, 173, 1586, 171, 2.0), (2140, 167, 1576, 166, 2.0), (2220, 160, 1571, 160, 2.0), (2276, 143, G, 143, 2.0), (2308, 116, G, 116, 2.0), (2318, 88, G, 88, 2.0)]
        if L:
            rows = [rows[i] for i in {1: (0, 2, 4, 6, 8, 10, 12, 13), 2: (0, 2, 5, 8, 11, 13), 3: (0, 2, 6, 11, 13)}[L]]
        many = lod(30, 18, 12, 8)
        T = np.arange(many) * 2 * np.pi / many + 0.1
        bow = lambda v, q: np.sign(v) * np.abs(v) ** (2 / q)                # noqa: E731
        part(S + '__mantlet', 'Paint', s.c.solid_of([[(X + w * bow(np.cos(t), q), y + h * bow(np.sin(t), q), z) for t in T] for z, w, y, h, q in rows]))
        part(S + '__sleeve', 'Paint', turned([(0, 2300), (92, 2300), (92, 2334), (84, 2342), (0, 2342)], o, ahead, 20), last=1)
        if L == 0:
            part(S + '__plugs', 'Paint', *[turned([(0, -12), (26, -12), (24, 5), (0, 6)], (X + k * 262, 1700, 1600), (k, 0, 0.45), 10) for k in (1, -1)])


def rear(s, L, part, kind):
    j.rear(s, L, without(part, 'Line04'), kind)
    # a shelf of bent sheet under the overhang leads the cooling air down
    part('Line04__guard', 'Paint', s.solid([(-2570, 846), (-2644, 700), (-2636, 696), (-2561, 842)], -560, 560, 'side'), last=2)
    if L == 0:
        part('Line04__bolts', 'Paint', *[nut(s, (x, 772, -2609), (0, 0.5, -0.87), 9, 8) for x in (-500, -250, 250, 500)])


def stowage(s, L, part, kind):
    """What lies on the fenders behind and beside the casemate."""
    clamps = []
    rod, turned, solid = s.rod, s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    y = s.FENDER + 14
    j.jack(s, L, part, (1395, y + 60, -1230))
    j.spares(s, L, part, 'Krabice03', -1200, -1950, 2)
    j.spares(s, L, part, 'Krabice02', 1200, -1950, 2 if kind != 'skirts' else 1)
    j.crowbar(s, L, part, clamps, 20)
    j.bottle(s, L, part, (-1385, y + 74, -1310))
    # spade on the left, axe on the right, beside the casemate
    x = -1392
    part('telo__spadehandle', 'Wood', rod([(x, y + 26, 660), (x, y + 26, 90)], 17, lod(10, 6, 4, 4)), last=1)
    part('telo__spade', 'Steel', solid(s.c.rounded([(x + a, z) for a, z in ((-76, 1040), (-80, 760), (-28, 712), (28, 712), (80, 760), (76, 1040), (0, 1090))], 24, lod(2, 0, 0, 0)), y + 16, y + 23, 'flat'), last=1)
    part('telo__spade', 'Steel', turned([(0, -90), (24, -90), (20, 90), (0, 90)], (x, y + 26, 720), (0, 0, 1), 10), last=0)
    part('telo__axehandle', 'Wood', rod([(1384, y + 26, 560), (1392, y + 26, 240), (1384, y + 26, -60)], 17, lod(8, 5, 4, 4)), last=1)
    part('telo__axe', 'Steel', solid([(1310 + a, z) for a, z in ((6, 596), (66, 600), (152, 628), (160, 572), (152, 514), (66, 540), (6, 540))], y + 14, y + 42, 'flat'), last=1)
    for x_, z in ((x, 560), (x, 180), (1388, 380), (1386, 40)):
        j.clamp(s, clamps, x_, z, 44)
    # a block of wood for the jack, in its tray
    part('Krabice02__block', 'Wood', s.box(1330, 1462, y + 8, y + 150, 930, 1180), last=2)
    if L == 0:
        part('Krabice02__blockbands', 'Paint', *[t for z in (980, 1130) for t in (s.box(1325, 1467, y + 148, y + 154, z - 13, z + 13), s.box(1324, 1331, y, y + 154, z - 13, z + 13), s.box(1461, 1468, y, y + 154, z - 13, z + 13))])
    part('telo__clamps', 'Paint', *clamps, last=0)


def skirt_edge(z):
    """The skirts' upper edge."""
    return np.interp(z, (SHEETS[4], SHEETS[3], SHEETS[1] + 22, SHEETS[0]), (LAST, HIGH, HIGH, FIRST))


def skirts(s, L, part, kind):
    """5 mm plates against anti-tank rifles, hung on a rail beside the tracks."""
    if kind != 'skirts':
        return
    rod, solid, hull_of = s.rod, s.solid, s.hull_of
    x = SKIRT
    for k, name in ((1, 'Loft04'), (-1, 'Loft05')):
        X = lambda *v: sorted(k * e for e in v)                             # noqa: E731,B023
        for i, (a, b) in enumerate(zip(SHEETS, SHEETS[1:])):
            a, b = a - 3, b + 3
            P = [(a, LOW), (a, skirt_edge(a)), (b, skirt_edge(b)), (b, LOW)]
            if i == 0:                                                      # the first one is cut back below
                P = [(a - 190, LOW), (a, LOW + 270), (a, FIRST), (b + 25, HIGH), (b, HIGH), (b, LOW)]
            part(name + '__skirts', 'Paint', solid(P, *X(x, x + (6 if L < 2 else 9)), 'side'))
            if L == 0:
                zs = (a - 160, (a + b) / 2, b + 160)
                part(name + '__skirtbolts', 'Paint', *[nut(s, (k * (x + 6), h, z), (k, 0, 0), 11, 7) for z in zs for h in (LOW + 46, min(skirt_edge(z), skirt_edge(z + 40)) - 62) if i or z < a - 200 or h > LOW + 270])
                part(name + '__skirthooks', 'Paint', *[hull_of([(k * (x + e), skirt_edge(z) + h, z + w * 20) for w in (-1, 1) for e, h in ((-44, -96), (-44, -108), (-2, -108), (-2, -60), (-8, -60))]) for z in (zs[0], zs[2])])
            if i < 3 and L < 2:                                             # a strap covers the joint
                part(name + '__skirtstraps', 'Paint', solid([(b - 30, LOW + 10), (b + 24, LOW + 10), (b + 24, HIGH - 14), (b - 30, HIGH - 14)], *X(x - 7, x), 'side'))
        h = lambda z: skirt_edge(z) - 102                                   # noqa: E731
        part(name + '__rail', 'Paint', rod([(k * (x - 44), h(z), z) for z in (2180, SHEETS[1] + 22, SHEETS[3], -1600)], 15, lod_(L, 8, 5, 4, 4)), last=1)
        for z in (1180, 240, -560) if L < 2 else ():                        # arms from the casemate, legs from the fender
            w = s.side_x(h(z))
            part(name + '__skirtarms', 'Paint', rod([(k * (w - 6), h(z), z), (k * (x - 44), h(z), z)], 14, 6))
        for z in (1960, -1150, -1640) if L < 2 else ():
            part(name + '__skirtarms', 'Paint', rod([(k * (s.OUTER - 40), s.fender_y(z) - 4, z), (k * (s.OUTER - 30), h(z), z), (k * (x - 44), h(z), z)], 13, 6))
        if L == 0:
            for z in (1900, 1000, 100, -840, -1560):
                q = s.fender_y(z) - 30
                part(name + '__skirtarms', 'Paint', hull_of([(k * e, q + d, z + w * 20) for e in (s.OUTER - 4, x) for d in (-8, 0) for w in (-1, 1)]))


def lod_(L, *v):
    return v[L]


def gear(s, L, part, kind):
    """The Panzer III Ausf. J's wheels; the wreck's sprocket and idler are simpler, for its 8,000 vertices (wreck() in build_panzer3.py)."""
    if not j.few(s, L):
        return j.gear(s, L, part, kind)
    j.gear(s, L, without(part, 'SPR__', 'IDL__spokes', 'IDL__rings', 'IDL__hub'), kind)
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    wedge = lambda q, r0, r1, a, b: [(r * np.sin(q + d), r * np.cos(q + d)) for r, d in ((r0, -a), (r1, -b), (r1, b), (r0, a))]                # noqa: E731
    part('SPR__disc', 'Wheel', s.solid(s.circle(0, 0, 408, 14), 1306, 1346, 'side', [wedge(i * np.pi / 3, 212, 335, 0.22, 0.30) for i in range(6)]),
         s.turned([(0, 1140), (408, 1140), (408, 1166), (0, 1166)], O, X, 12), s.turned([(0, 1340), (200, 1340), (142, 1414), (0, 1400)], O, X, 8))
    r = s.IDLER
    part('IDL__rings', 'Wheel', *[s.turned([(r - 26, x), (r, x), (r, x + 66), (r - 26, x + 66)], O, X, 12) for x in (1134, 1290)])
    part('IDL__spokes', 'Wheel', *[s.hull_of([(x, q * r_ * np.cos(a) - e * w * np.sin(a), q * r_ * np.sin(a) + e * w * np.cos(a)) for q in (-1, 1) for r_, w in ((r - 20, 34),) for e in (-1, 1) for x in (1300, 1318)]) for a in np.arange(4) * np.pi / 4])
    part('IDL__hub', 'Wheel', s.turned([(0, 1130), (114, 1130), (114, 1380), (0, 1426)], O, X, 8))
