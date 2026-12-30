"""The list of parts of the Panther Ausf. A (tools/panther_source.py has its measures and explains the axes; X right, Y up, Z ahead, mm)."""
import numpy as np

from panzer3_parts import raised
from panzer3j_parts import cone, nut

a_ = np.array
PIPES = ((365.0, 58.0), (-365.0, 58.0), (-168.0, 40.0), (-562.0, 40.0))      # the exhausts: X, radius; the two thin ones bring cool air to the left one
MOUTH = 1925.0, -3385.0                                  # Y, Z of their ends
CABLE = 1272.0, 1886.0                                   # X, Y of the tow ropes along the deck
FANS = (940.0, -2230.0, 345.0)                           # X, Z, radius
BIN = 755.0, 1070.0                                      # X of the bins' inner side and of their lids' outer edge


def _axes(way, up=(0, 1, 0)):
    w = a_(way, float) / np.linalg.norm(way)
    u = np.cross(up, w)
    u /= np.linalg.norm(u)
    return u, np.cross(w, u), w


def block(s, o, way, w, h, d, up=(0, 1, 0), slim=1.0):
    """A box standing on the point o: w across, h up, d along `way` (two numbers each: from, to); its far end may be smaller."""
    u, v, n = _axes(way, up)
    return s.hull_of([a_(o, float) + u * x * k + v * y * k + n * z for z, k in zip(d, (1.0, slim)) for x in w for y in h])


def tube(s, P, r, bore, n=12, end=26):
    """A pipe with an open mouth at its last point, and the dark inside it: two solids."""
    p, q = a_(P[-2], float), a_(P[-1], float)
    way = (q - p) / np.linalg.norm(q - p)
    return s.rod([*P[:-1], q - way * end], r, n), s.turned([(bore, -end - 2), (r, -end - 2), (r, 0), (bore, 0)], q, way, n), s.turned([(0, -end - 3), (bore + 2, -end - 3), (bore + 2, -end + 1), (0, -end + 1)], q, way, n)


def loop(s, P, r, n=6):
    """A closed ring of round bar through the points P."""
    return 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (s.f(r), n, s.c.pts(P))


def bow(s, T, u, v, wide, high, r=9, along='u', n=5):
    """A handle of round bar on the plate T."""
    q = [(-1, -4), (-1, high - 14), (-0.72, high), (0.72, high), (1, high - 14), (1, -4)]
    return s.rod([T.at(u + (a * wide / 2 if along == 'u' else 0), v + (a * wide / 2 if along == 'v' else 0), h) for a, h in q], r, n)


def link(s, L, T, u, v, up=False):
    """One link of a spare track on the plate T, its horns outwards. (u, v) is its middle; it is 660 wide along u, or along v when `up`."""
    turn = (lambda a, b: (u + a, v + b)) if not up else (lambda a, b: (u - b, v + a))
    lod = lambda *q: q[L]                                                   # noqa: E731
    if L < 2:
        edge = [-330, -282, -196, -112, -44, 44, 112, 196, 282, 330] if L == 0 else [-330, -196, 196, 330]
        q = []
        for i in range(len(edge) - 1):                                      # the hinge: every second knuckle belongs to the next link
            h = -76 if i % 2 == 0 else -52
            q += [(edge[i], h), (edge[i + 1], h)]
        for i in range(len(edge) - 2, -1, -1):
            h = 72 if i % 2 else 50
            q += [(edge[i + 1], h), (edge[i], h)]
        out = [T.solid([turn(*p) for p in q], 6, 34)]
    else:
        out = [T.solid([turn(a * 330, b * 72) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 4, 34)]
    if L < 3:
        for e in (-156, 156):                                               # the horns: bows of flat iron, seen through from the side
            q = [(-50, 30), (-40, 74), (-20, 104), (8, 108), (28, 92), (46, 30)] if L == 0 else [(-50, 30), (-28, 104), (16, 104), (46, 30)]
            hole = [(-26, 44), (-20, 72), (-8, 84), (6, 84), (16, 72), (24, 44)]
            both = []
            for x in (e - 13, e + 13):
                both.append([T.at(*turn(x, b), w) for b, w in q])
            if L == 0:
                inner = [[T.at(*turn(x, b), w) for b, w in hole] for x in (e - 13, e + 13)]
                out.append(ringed(s, both, inner))
            else:
                out.append(s.hull_of(both[0] + both[1]))
    if L == 0:                                                              # the plate's ribs, the pin's head
        out += [T.solid([turn(a, b) for a, b in ((x - 7, -44), (x + 7, -44), (x + 7, 42), (x - 7, 42))], 32, 46) for x in (-318, -88, 88, 318)]
        out.append(s.rod([T.at(*turn(x, -64), 20) for x in (322, 346)], 15, 6))
    return out


def ringed(s, outer, inner):
    """A bow from two outlines each (the near and the far one), open at the foot: outer and inner have as many points."""
    n = len(inner[0])
    A, B = outer
    P = [*A, *inner[0], *B, *inner[1]]
    m = len(A)
    if m != n:
        raise ValueError('a bow needs outlines of one length')
    a, i, b, j = range(m), range(m, 2 * m), range(2 * m, 3 * m), range(3 * m, 4 * m)
    F = []
    for k in range(m - 1):
        F += [(a[k], a[k + 1], i[k + 1], i[k]), (b[k + 1], b[k], j[k], j[k + 1]), (a[k + 1], a[k], b[k], b[k + 1]), (i[k], i[k + 1], j[k + 1], j[k])]
    F += [(a[0], i[0], j[0], b[0]), (i[m - 1], a[m - 1], b[m - 1], j[m - 1])]
    P = a_(P, float)
    x = P[list(F[0])]                                                       # (all the same way round: the first face tells which)
    way = np.cross(x[1] - x[0], x[2] - x[0]) @ (P[a[0]] - P[b[0]])
    if way < 0:
        F = [q[::-1] for q in F]
    T = [t for q in F for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
    return 'facets([%s],[%s])' % (','.join(s.pt(p) for p in P), ','.join('[%s]' % ','.join(str(v) for v in t[::1]) for t in T))


def hull(s, L, part):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, D, S = s.TUB, s.ROOF, s.SPONSON
    rz, gz = s.rear_z, s.glacis_z
    side = lambda P, x0, x1, *h: [solid(P, *sorted((k * x0, k * x1)), 'side', *h) for k, _ in s.BOTH]               # noqa: E731

    # ================= plates
    upper = hull_of([(k * x, y, z) for k in (1, -1) for x, y in ((s.TOP, D), (s.WIDE, S)) for z in (gz(y), rz(y))])
    if L < 2:                                                               # what the engine breathes through lies in wells in the deck
        X, Z, R = FANS
        wells = [turned([(0, D - 90), (R - 22, D - 90), (R - 22, D + 50), (0, D + 50)], (k * X, 0, Z), (0, 1, 0), 28) for k in (1, -1)]
        wells += [box(*sorted((k * x0, k * x1)), D - 80, D + 40, z0, z1) for x0, x1, z0, z1 in GRILLES for k in (1, -1)]
        upper += ''.join(' | cut(%s)' % w for w in wells)
    part('telo__upper', 'Paint', upper)
    part('telo__tub', 'Paint', solid([(gz(S + 8) - 12, S + 8), (s.NOSE[0], s.NOSE[1]), s.CHIN, (rz(s.FLOOR), s.FLOOR), (rz(S + 8), S + 8)], -B, B, 'side'))
    (z0, y0), (z1, y1), (z2, y2) = s.PANNIER
    part('telo__pannier', 'Paint', *[hull_of([(k * x, y, z) for x in (B - 20, s.WIDE) for y, z in ((y0, z0), (y0, rz(y0)))] + [(k * x, y, z) for x in (B - 20, s.WIDE - 14) for y, z in ((y1, z1), (y2, z2))]) for k, _ in s.BOTH])
    # the side plates' ends beside the nose
    flange = [(2440, 1494), (2560, 1492), (2750, 1450), (2926, 1386), (3040, 1300), (3098, 1210), (3124, 1130), (3130, 1050), (3104, 984), (3050, 956), (2960, 950), (2560, 760), (2430, 1400)]
    part('telo__flanges', 'Paint', *side(flange if L < 2 else flange[::2], B - 6, B + 34, [s.circle(3062, 1030, 30, lod(12, 8, 6, 5))] if L == 0 else ()))

    # ================= under the sponsons
    z, y = s.DRIVE
    drive = [(0, 880), (352, 880), (352, 950), (336, 966), (250, 984), (226, 1040), (0, 1040)]
    part('telo__drives', 'Paint', *[turned(drive if L == 0 else [(0, 880), (352, 880), (352, 960), (226, 1040), (0, 1040)], (0, y, z), (k, 0, 0), 24) for k, _ in s.BOTH], last=2)
    if L == 0:
        part('telo__drivebolts', 'Paint', *[nut(s, (k * 960, y + 318 * np.cos(t), z + 318 * np.sin(t)), (k, 0, 0), 15, 12) for k, _ in s.BOTH for t in np.arange(16) * np.pi / 8 + 0.1])
    part('telo__rollers', 'Wheel', *[turned([(0, 900), (30, 900), (30, 1160), (62, 1160), (62, 1240), (46, 1248), (0, 1248)], (0, 1006, 2226), (k, 0, 0), 14) for k, _ in s.BOTH], last=1)
    z, y = s.IDLE
    part('telo__idlerarms', 'Paint', *[turned([(0, 880), (150, 880), (150, 960), (96, 990), (96, 1150), (0, 1150)], (0, y, z), (k, 0, 0), 14) for k, _ in s.BOTH],
         *side([(z + 170, y + 90), (z + 60, y + 150), (z - 60, y + 130), (z - 60, y - 120), (z + 190, y - 90)], B - 5, B + 46), last=1)
    arms, bumps = [], []
    for k, _ in s.BOTH:
        for i in range(8):
            z = s.STEP * (3.5 - i)
            d = -1 if i in (0, 1, 2, 3, 4, 5, 6) else 1                     # every wheel's arm trails; the last one's points ahead of its bar
            zb = z - d * 300 if i < 7 else z + 300
            if L == 0:
                arms.append(turned([(0, 890), (92, 890), (92, 938), (70, 952), (70, 990), (0, 990)], (0, 660, zb), (k, 0, 0), 12))
                t = np.linspace(-np.pi / 2, np.pi / 2, 5) + np.arctan2(660 - s.HUB, zb - z)
                arms.append(solid([(c_ + r * np.cos(q + h), y + r * np.sin(q + h)) for c_, y, r, h in ((zb, 660, 66, 0), (z, s.HUB, 56, np.pi)) for q in t], *sorted((k * 948, k * 1000)), 'side'))
            if i in (0, 1, 6, 7) and L < 2:                                 # what they strike against
                w = z + (90 if i < 4 else -90)
                bumps.append(hull_of([(k * (B + x), y, w + e * h) for x, y, h in ((-4, 1190, 60), (70, 1160, 46), (96, 1090, 46), (96, 1070, 46), (-4, 1040, 60)) for e in (-1, 1)]))
    part('telo__arms', 'Paint', *arms, last=0)
    part('telo__bumps', 'Paint', *bumps, last=1)
    # small hooks under the sponsons' edge, for the skirts that this tank has lost
    if L < 2:
        hooks = []
        for k, _ in s.BOTH:
            for z in (2240, 1560, 880, 200, -480, -1120, -1800, -2460):
                y = S if z > -1030 else np.interp(-z, (1290, -s.PANNIER[2][0]), (1318, 1228)) + 6
                hooks += [box(*sorted((k * 1540, k * (s.WIDE - 4))), y - 16, y + 3, z - 22, z + 22)]
                if L == 0:
                    hooks += [rod([(k * (s.WIDE - 20), y - 10, z), (k * (s.WIDE + 14), y - 12, z), (k * (s.WIDE + 18), y + 22, z)], 6, 5)]
        part('telo__hangers', 'Paint', *hooks)
    if L == 0:                                                              # welds
        w = [(k * s.TOP, D, gz(D) - 4) for k in (1, -1)]
        part('telo__welds', 'Paint', *[rod([(k * (s.TOP - 1), D - 1, gz(D) - 6), (k * (s.WIDE - 1), S + 2, gz(S) - 2)], 9, 5) for k, _ in s.BOTH], *[rod([(k * (B + 1), y - 3, gz(y)) for y in (S - 20, s.NOSE[1] + 6)], 8, 5) for k, _ in s.BOTH],
             rod([(-B, s.NOSE[1], s.NOSE[0] - 5), (B, s.NOSE[1], s.NOSE[0] - 5)], 9, 5), rod([w[0], w[1]], 8, 5))


GRILLES = ((700.0, 1225.0, -3170.0, -2890.0), (700.0, 1225.0, -1600.0, -1250.0))      # the engine's air: X from, to, Z from, to


def front(s, L, part):
    """The front guards, what is on the glacis."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    G = s.GLACIS
    up = G.at(0, 0, 1) - G.at(0, 0, 0)
    n = lod(12, 8, 6, 5)
    P = np.array([(0.0, y, z) for z, y in s.GUARD])
    C = s.c.spline(P, n)[:, [2, 1]]
    d = np.gradient(C, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    out = np.stack((-d[:, 1], d[:, 0]), 1)                                  # (Z, Y: along the way ahead and down, out is to the left of it)
    x0, x1 = s.TUB + 34, 1650
    part('Loft20__guard', 'Paint', *[solid([*C, *(C - out * 14)[::-1]], *sorted((k * x0, k * x1)), 'side') for k, _ in s.BOTH])
    if L < 2:
        j = int(n * 0.55)
        ribs = []
        for k, _ in s.BOTH:
            for x in np.linspace(1010, 1600, lod(7, 4, 0, 0)):              # ribs along the front half, a joint with its bolts behind them
                ribs.append(rod([(k * x, y, z) for z, y in (C + out * 1.5)[j + 1:]], 8, 4))
            z, y = C[j]
            ribs.append(hull_of([(k * x, y + out[j][1] * h + d[j][1] * e, z + out[j][0] * h + d[j][0] * e) for x in (x0 + 4, x1 - 4) for h in (-3, 9) for e in (-34, 34)]))
        part('Loft20__ribs', 'Paint', *ribs)
        if L == 0:
            way = lambda k: (0, out[j][1], out[j][0])                       # noqa: E731
            part('Loft20__guardbolts', 'Paint', *[nut(s, (k * x, C[j][1] + out[j][1] * 8 + d[j][1] * e, C[j][0] + out[j][0] * 8 + d[j][0] * e), way(k), 12, 9) for k, _ in s.BOTH for x in np.linspace(985, 1610, 6) for e in (-18, 18)])
    # the headlamp on the left guard, with the cover for the black-out
    x, z = -1170.0, 2520.0
    y = float(np.interp(z, C[:, 0], C[:, 1]))
    part('Loft20__lampfoot', 'Paint', turned([(0, -6), (52, -6), (52, 10), (20, 22), (17, 96), (0, 96)], (x, y, z), (0, 1, 0), 10), last=2)
    o = (x, y + 158, z)
    part('Loft20__lamp', 'Paint', turned([(0, -96), (34, -92), (62, -66), (80, -14), (86, 0), (88, 34), (80, 44), (0, 44)] if L < 2 else [(0, -90), (84, 0), (84, 44), (0, 44)], o, (0, 0, 1), 16), last=2)
    if L == 0:
        part('Loft20__lampcap', 'Paint', turned([(0, 40), (76, 40), (70, 56), (0, 60)], o, (0, 0, 1), 16), hull_of([(x + a * 40, o[1] + 14 + b, z + c) for a, b, c in ((-1, 0, 54), (1, 0, 54), (-1, 22, 54), (1, 22, 54), (-0.9, 20, 86), (0.9, 20, 86), (-0.9, 12, 86), (0.9, 12, 86))]))
        part('Loft20__lampslit', 'Lens', box(x - 34, x + 34, o[1] - 6, o[1] + 10, z + 54, z + 61))
        part('Loft20__lampwire', 'Dark', rod([(x, o[1] - 30, z - 82), (x + 8, o[1] - 96, z - 118), (x + 30, y + 40, z - 150), (x + 40, s.glacis_y(z - 190) + 4, z - 190)], 7, 5))

    # ---- the bow gun: a cast hood with a mouth, the ball in it
    x, y, z = s.MG
    o = G.on(x=x, y=y)
    hood = [(0, -20), (268, -20), (262, 14), (236, 66), (188, 112), (122, 142), (56, 154), (0, 156)] if L == 0 else [(0, -20), (262, -20), (240, 60), (150, 134), (0, 156)]
    q = turned(hood, o, up, lod(30, 18, 10, 8))
    if L < 2:                                                               # the mouth widens outwards
        zz = z - 40
        q += ' | cut(%s)' % hull_of([(x + a * w, y + dy, zz_) for a in (-1, 1) for zz_, w, lo, hi in ((zz, 74, -56, 62), (zz + 420, 150, -96, 92)) for dy in (lo, hi)])
    part('telo__mghood', 'Paint', q)
    part('telo__mgwell', 'Dark', G.solid(s.circle(*G.uv(o), 100, lod(14, 10, 8, 8)), -10, 3), last=1)
    B = 'BARREL01_00'
    part(B + '__ball', 'Paint', 'sphere(76,segs=%d) | move%s' % (lod(20, 14, 8, 8), s.pt((x, y, z - 26))), last=1)
    part(B + '__barrel', 'Steel', turned([(0, 10), (22, 10), (22, 60), (18, 66), (18, 236), (14, 242), (14, 266), (21, 272), (21, 306), (10, 306), (10, 292), (0, 292)] if L < 2 else [(0, 10), (18, 10), (18, 306), (0, 306)], (x, y, z - 26), (0, 0, 1), 12), last=2)
    if L == 0:
        part(B + '__aim', 'Dark', turned([(0, 60), (8, 60), (8, 79), (0, 79)], (x, y, z - 26), (-0.42, 0.18, 1), 8))

    # ---- the driver's flap: thick, in a well with a rim; hinges above it
    m = G.on(x=s.VISOR, y=1690)
    u, v = G.uv(m)
    r = s.c.rounded
    part('telo__visorwell', 'Dark', G.solid(s.rect(G, m, 512, 262, 30, lod(3, 1, 0, 0)), -6, 2), last=1)
    if L < 3:
        P = [G.at(u + a * w, v + b * h, e) for a in (-1, 1) for b in (-1, 1) for w, h, e in ((242, 116, -4), (242, 116, 30), (226, 100, 46))]
        part('telo__visor', 'Paint', hull_of(P), last=2)
    if L == 0:
        part('telo__visorhinges', 'Paint', *[rod([G.at(u + a * 150 + e, v + 134, 26) for e in (-46, 46)], 19, 8) for a in (-1, 1)], *[G.solid(r([(u + a * 150 + p * 30, v + q) for p, q in ((-1, 96), (1, 96), (1, 178), (-1, 178))], 12, 1), -4, 22) for a in (-1, 1)])
        part('telo__visorslit', 'Dark', G.solid(s.rect(G, G.at(u, v - 34, 0), 190, 16), 45, 48))
        part('telo__visorbolts', 'Paint', *[cone(s, G.at(u + a * 196, v + b * 72, 44), up, 14, 12, 6) for a in (-1, 1) for b in (-1, 1)])
    # ---- spare links across the glacis' foot, held by two bars
    links = []
    vv = G.uv(G.on(x=0, y=1118))[1]
    for a in (-1, 1):
        for i in range(3):
            links += link(s, L, G, a * 352, vv + i * 150 + 20)
    part('telo__noselinks', 'Track', *links)
    if L < 2:
        bars = []
        for e in (-46, 420):
            bars.append(G.solid([(-740, vv + e - 15), (740, vv + e - 15), (740, vv + e + 15), (-740, vv + e + 15)], 30 if e < 0 else 30, 40))
            bars += [G.solid([(x - 24, vv + e - 22), (x + 24, vv + e - 22), (x + 24, vv + e + 22), (x - 24, vv + e + 22)], -4, 32) for x in (-716, 0, 716)]
        part('telo__linkbars', 'Paint', *bars)
        if L == 0:
            part('telo__linkbolts', 'Paint', *[nut(s, G.at(x, vv + e, 40), up, 16, 14) for x in (-716, 0, 716) for e in (-46, 420)])


def deck(s, L, part):
    """The roof over the crew and the engine's."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    D, Y = s.ROOF, (0, 1, 0)
    r = s.c.rounded
    flat = lambda P, y0, y1, *h: solid(P, y0, y1, 'flat', *h)               # noqa: E731
    rect = lambda x, z, w, h: [(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)]      # noqa: E731

    # ---- the plate over the two men in front: a big lid with their hatches in it
    part('telo__frontlid', 'Paint', flat(r(rect(0, 1480, 1900, 640), 40, lod(3, 1, 0, 0)), D - 4, D + 7), last=1)
    if L == 0:
        part('telo__roofbolts', 'Paint', *[nut(s, (x, D + 6, z), Y, 13, 8) for x in (-880, -440, 0, 440, 880) for z in (1186, 1774)], *[nut(s, (x, D + 6, 1480), Y, 13, 8) for x in (-915, 915)])
    for k, _ in s.BOTH:
        q = r(rect(k * 600, 1420, 560, 460), 150, lod(6, 3, 1, 1))
        part('telo__hatches', 'Paint', flat(q, D + 2, D + 22), last=2)
        if L == 0:
            part('telo__hatchrims', 'Paint', flat(r(rect(k * 600, 1420, 600, 500), 168, 6), D + 2, D + 12))
            part('telo__hatchhandles', 'Paint', rod([(k * (600 + a * 60), D + h, 1420) for a, h in ((-1, 18), (-1, 46), (-0.7, 58), (0.7, 58), (1, 46), (1, 18))], 9, 6))
            part('telo__hatchposts', 'Paint', turned([(0, 0), (46, 0), (46, 18), (30, 26), (30, 44), (18, 50), (0, 50)], (k * 856, D, 1236), Y, 12), hull_of([(k * x, D + y, z) for x, z in ((840, 1262), (872, 1236), (800, 1330), (836, 1340)) for y in (20, 34)]))
    # their periscopes, each under a guard of bent plate
    for frame, (x, z, turn) in s.GUARDS.items():
        t = np.radians(turn)
        way = a_((np.sin(t), 0, np.cos(t)))
        if L < 2:
            if L == 0:
                q = [(-106, -4), (-106, 62), (-88, 82), (88, 82), (106, 62), (106, -4), (92, -4), (92, 58), (82, 68), (-82, 68), (-92, 58), (-92, -4)]
                u = np.cross(Y, way)
                A, B = ([a_((x, D, z)) + u * a + a_(Y) * b + way * e for a, b in q] for e in (-40, 40))
                part(frame + '__guard', 'Paint', ringed(s, (A[:6], B[:6]), (A[6:][::-1], B[6:][::-1])))
            else:
                part(frame + '__guard', 'Paint', block(s, (x, D, z), way, (-106, 106), (-4, 80), (-40, 40)))
            part(frame + '__block', 'Dark' if L else 'Paint', block(s, (x, D, z), way, (-78, 78), (-4, 56), (-34, 26 if L == 0 else 44)))
            if L == 0:
                part(frame + '__glass', 'Lens', block(s, (x, D, z), way, (-66, 66), (22, 48), (24, 30)))
        else:
            part(frame + '__guard', 'Paint', block(s, (x, D, z), way, (-100, 100), (-4, 78), (-40, 40)), last=2)
    # the gun's travel lock, folded
    lock = [(1640, D - 2), (1640, D + 70), (1600, D + 96), (1330, D + 120), (1290, D + 96), (1300, D + 60), (1560, D + 30), (1570, D - 2)]
    part('telo__lock', 'Paint', *[solid(lock, *sorted((k * 74, k * 92)), 'side') for k, _ in s.BOTH], box(-104, 104, D - 2, D + 14, 1560, 1700), last=1)
    if L == 0:
        part('telo__lockpins', 'Paint', rod([(-112, D + 48, 1614), (112, D + 48, 1614)], 15, 8), rod([(-96, D + 96, 1318), (96, D + 96, 1318)], 13, 8), turned([(74, 12), (92, 12), (92, 30), (74, 30)], (0, D + 40, 1420), Y, 14))

    # ---- the engine's deck: three plates, their bolts
    part('telo__enginelid', 'Paint', flat(r(rect(0, -2130, 690, 1050), 90, lod(4, 2, 1, 0)), D - 4, D + 14), last=2)
    for x, z, w, h in ((922, -2230, 664, 1180), (-922, -2230, 664, 1180)):
        part('telo__deckplates', 'Paint', flat(rect(x, z, w, h), D - 4, D + 5, [s.circle(np.sign(x) * FANS[0], FANS[1], FANS[2] - 37, lod(28, 16, 8, 8))]), last=1)
    X, Z, R = FANS
    for k, _ in s.BOTH:                                                     # the fans: a cast ring, two rounds of curved ribs, a plain middle; dark below
        o = (k * X, D, Z)
        if L < 2:
            part('telo__fanwells', 'Dark', turned([(0, -96), (R - 16, -96), (R - 16, -84), (0, -84)], o, Y, 24))
            part('telo__fans', 'Paint', turned([(R - 40, -40), (R + 34, -4), (R + 34, 12), (R + 6, 44), (R - 26, 48), (R - 40, 40)], o, Y, 32), turned([(0, 6), (112, 6), (122, 14), (122, 36), (104, 46), (0, 46)], o, Y, 22), turned([(214, 8), (228, 8), (228, 42), (214, 42)], o, Y, 28))
            vanes = []
            n = lod(16, 12, 0, 0)
            for i in range(n):
                t = 2 * np.pi * i / n
                for r0, r1, e in ((118, 218, 0.0), (224, R - 34, 0.10)):
                    q = [(r0 + (r1 - r0) * b, t + e + 0.30 * b * k) for b in ((0, 0.5, 1) if L == 0 else (0, 1))]
                    path = a_([(o[0] + c_ * np.sin(g), o[2] + c_ * np.cos(g)) for c_, g in q])
                    d = np.gradient(path, axis=0)
                    w = np.stack((-d[:, 1], d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None] * 5
                    vanes.append(flat([*(path + w), *(path - w)[::-1]], D + 4, D + 42))
            part('telo__fanribs', 'Paint', *vanes)
        else:
            part('telo__fans', 'Paint', turned([(0, -4), (R + 34, -4), (R + 34, 12), (R - 10, 46), (0, 40)], o, Y, 24), last=2)
        if L == 0:
            part('telo__fanbolts', 'Paint', *[nut(s, (o[0] + (R + 20) * np.sin(t), D + 20, Z + (R + 20) * np.cos(t)), Y, 14, 14) for t in np.arange(8) * np.pi / 4 + 0.39])
            part('telo__fanhooks', 'Paint', rod([(k * (X - 262), D - 2, Z + 270), (k * (X - 262), D + 36, Z + 270), (k * (X - 250), D + 46, Z + 292), (k * (X - 232), D + 36, Z + 304)], 9, 6))
    # the grilles: cast frames with three rows of curved vanes
    for x0, x1, z0, z1 in GRILLES:
        for k, _ in s.BOTH:
            m = (k * (x0 + x1) / 2, (z0 + z1) / 2)
            w, h = x1 - x0, z1 - z0
            if L == 3:
                continue
            if L == 2:
                part('telo__grilles', 'Paint', flat(rect(*m, w + 60, h + 60), D - 4, D + 10))
                continue
            part('telo__grillewells', 'Dark', flat(rect(*m, w + 4, h + 4), D - 86, D - 74))
            part('telo__frames', 'Paint', flat(r(rect(*m, w + 70, h + 70), 34, lod(3, 1, 0, 0)), D - 4, D + 13, [rect(*m, w - 8, h - 8)]))
            vanes = [flat(rect(m[0], m[1] + e * h / 6, w + 2, 15), D - 46, D + 10) for e in (-1, 1)]
            n = lod(7, 5, 0, 0)
            for e in (-1, 0, 1):
                for i in range(1, n):
                    x = m[0] - w / 2 + w * i / n
                    zz = np.linspace(m[1] + e * h / 3 - h / 6, m[1] + e * h / 3 + h / 6, lod(4, 2, 2, 2))
                    q = a_([(x + (16 * np.sin(np.pi * (b - zz[0]) / (zz[-1] - zz[0])) - 8) * k, b) for b in zz])
                    vanes.append(flat([*(q - (6, 0)), *(q + (6, 0))[::-1]], D - 46, D + 8))
            part('telo__vanes', 'Paint', *vanes)
            if L == 0:
                part('telo__framebolts', 'Paint', *[nut(s, (m[0] + a * (w / 2 + 14), D + 12, m[1] + b * (h / 2 + 14)), Y, 13, 9) for a in (-1, 1) for b in (-1, 1)])
    # the two vents on the lid, handles, hooks
    for k in (1, -1):
        o = (k * 168, D, -2220)
        part('telo__vents', 'Paint', turned([(0, 10), (150, 10), (150, 18), (96, 26), (96, 34), (128, 40), (122, 56), (70, 76), (0, 82)] if L == 0 else [(0, 10), (128, 10), (128, 44), (0, 80)], o, Y, 22), last=2)
        if L == 0:
            part('telo__venthandles', 'Paint', turned([(0, 70), (13, 70), (13, 132), (18, 136), (18, 152), (0, 156)], o, Y, 8))
    if L == 0:
        part('telo__lidhandles', 'Paint', *[rod([(k * x, D + 17, z) for x, z in ((300, -1950), (256, -1950), (246, -1962), (246, -2098), (256, -2110), (300, -2110))], 8, 6) for k in (1, -1)],
             *[rod([(k * 60, D + y, z) for y, z in ((8, -2560), (52, -2560), (62, -2548), (62, -2500), (50, -2486))], 11, 6) for k in (1, -1)])
        part('telo__lidhinges', 'Paint', *[q for k in (1, -1) for q in (rod([(k * 210 + e, D + 7, -1604) for e in (-52, 52)], 15, 8), box(k * 210 - 34, k * 210 + 34, D - 2, D + 20, -1690, -1610))])
        part('telo__lidbolts', 'Paint', *[nut(s, (x, D + 12, z), Y, 14, 10) for x in (-318, 318) for z in (-1760, -2300, -2560)])
    # behind the lid: the caps of water and fuel, a flanged hole between them
    caps = ((-330, -2985, 96), (290, -3000, 96), (0, -2830, 70))
    for x, z, q in caps:
        part('telo__caps', 'Paint', turned([(0, -4), (q + 34, -4), (q + 34, 6), (q + 8, 24), (q, 24), (q - 6, 34), (q * 0.4, 44), (0, 44)] if L == 0 else [(0, -4), (q + 24, -4), (q, 30), (0, 40)], (x, D, z), Y, 20), last=1)
        if L == 0:
            part('telo__capbars', 'Paint', box(x - q * 0.7, x + q * 0.7, D + 38, D + 56, z - 9, z + 9))
    if L == 0:
        part('telo__deckbolts', 'Paint', *[nut(s, (k * x, D + 4, z), Y, 14, 9) for k in (1, -1) for x, z in ((700, -1690), (1215, -1690), (700, -2790), (1215, -2790), (700, -2000), (700, -2460), (1220, -1850), (1220, -2640))],
             *[nut(s, (x, D - 1, z), Y, 14, 10) for z in (-2700, -3180) for x in (-600, -420, -200, 0, 200, 420, 600)])
        part('telo__deckseams', 'Dark', *[box(x - 660, x + 660, D - 2, D + 1.5, z - 3, z + 3) for x, z in ((0, -1605), (0, -2745))])
    # the aerial on its rubber foot, left of the turret
    x, z = -1185.0, -1840.0
    part('telo__aerialfoot', 'Paint', turned([(0, -2), (62, -2), (62, 26), (44, 34), (0, 34)], (x, D, z), Y, 16), last=2)
    part('telo__aerialrubber', 'Rubber', turned([(0, 30), (34, 30), (28, 70), (34, 78), (20, 130), (0, 134)], (x, D, z), Y, 12), last=1)
    part('telo__aerial', 'Steel', rod([(x, D + 120, z), (x, D + 1000, z - 6), (x, D + 2050, z - 40)], lod(6, 6, 7, 7), 5), last=2)
    # ---- the tow ropes along both edges: an eye in front, one over the horn behind
    x, y = CABLE
    for k, _ in s.BOTH:
        P = [(k * 1216, D + 24, 1960), (k * 1236, D + 22, 1840), (k * (x - 14), y + 12, 1600), (k * x, y, 1200), (k * (x + 3), y - 3, 0), (k * x, y, -1400), (k * (x + 4), y - 4, -2400), (k * (x + 26), y - 20, -2820)]
        if L < 3:
            part('telo__cable', 'Steel', rod(s.c.spline(a_(P[1:]), lod(26, 14, 6, 6)), lod(15, 15, 17, 17), lod(8, 6, 4, 4)), last=2)
        if L < 2:                                                           # the thick ends with their eyes
            S = s.SIDE[k]
            e0, e1 = a_(P[1], float), a_(P[0], float)
            n = lod(9, 6, 5, 5)
            ring = lambda o, u, v, a, b, r_: loop(s, [a_(o) + u * a * np.cos(t) + v * b * np.sin(t) for t in np.arange(n) * 2 * np.pi / n], r_)      # noqa: E731,B023
            front_ = a_((k * 0.1, 0, 1.0))
            part('telo__cableeyes', 'Steel', rod([e0 - front_ * 90, e0 + front_ * 60], 25, 8), ring(e1 + front_ * 10, front_, a_((1.0, 0, 0)), 88, 52, 19))
            q0, q1 = a_(P[-1], float), S.on(z=-3010, y=1812) + (S.at(0, 0, 1) - S.at(0, 0, 0)) * 30
            w = (q1 - q0) / np.linalg.norm(q1 - q0)
            out = S.at(0, 0, 1) - S.at(0, 0, 0)
            part('telo__cableeyes', 'Steel', rod([q0 - w * 50, q1], 27, 8), ring(q1 + w * 88, w, np.cross(w, out), 96, 60, 20))
            part('telo__horns', 'Paint', turned([(0, -20), (44, -20), (44, 88), (0, 88)], q1 + w * 96 - out * 26, out, 12), hull_of([q1 + w * a + np.cross(w, out) * b + out * h for a, b in ((30, -20), (30, 20), (160, -34), (160, 34)) for h in (-34, -14)]))
    if L == 0:
        part('telo__ropeclips', 'Paint', *[q for k in (1, -1) for z in (1460, 700, -200, -1000, -1700, -2560) for q in (rod([(k * a, b, z) for a, b in ((1206, D - 2), (1216, D + 16), (1264, D + 20), (1300, D - 14), (1306, D - 44))], 6, 5), s.box(*sorted((k * 1186, k * 1216)), D - 2, D + 8, z - 18, z + 18))])


def rear(s, L, part):
    """The rear plate and all that hangs on it."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    r = s.c.rounded
    T = s.REAR
    out = T.at(0, 0, 1) - T.at(0, 0, 0)
    P = lambda x, y, w=0.0: T.on(x=x, y=y) + out * w                        # noqa: E731
    U = lambda *q: [T.uv(T.on(x=x, y=y)) for x, y in q]                     # noqa: E731
    e = T.uv(T.on(x=0, y=1000))[1] - T.uv(T.on(x=0, y=900))[1]
    tall = e / 100                                                          # a height on the plate
    ring = lambda x, y, r_, n: [T.uv(T.on(x=x, y=y)) + (r_ * np.cos(t), r_ * np.sin(t)) for t in np.arange(n) * 2 * np.pi / n]       # noqa: E731

    half = [(1262, 1884), (1580, 1496), (1572, 1236), (1010, 1230), (1008, 960), (985, 840), (930, 700), (850, 604), (800, 578)]
    plate = half + [(-x, y) for x, y in half[::-1]]
    part('telo__rearplate', 'Paint', T.solid(U(*(plate if L < 3 else half[::2] + [(-x, y) for x, y in half[::2]][::-1])), -8, 14))
    # ---- the mufflers in their armoured housings
    for k in (1, -1):
        x = k * 365
        if L < 3:
            q = [(-116, 0), (-108, 0.45), (-84, 0.85), (-44, 1.0), (44, 1.0), (84, 0.85), (108, 0.45), (116, 0)] if L < 2 else [(-116, 0), (-70, 0.95), (70, 0.95), (116, 0)]
            shape_ = [T.at(*(T.uv(T.on(x=x, y=y)) + (a * g, 0)), 10 + 176 * b * g_) for y, g, g_ in ((1446, 0.86, 0.74), (1400, 1.0, 1.0), (1200, 1.0, 1.0), (1130, 0.88, 0.82), (1086, 0.6, 0.45), (1070, 0.34, 0.1)) for a, b in q]
            part('Loft14__housing', 'Paint', hull_of(shape_), last=2)
        else:
            part('Loft14__housing', 'Paint', hull_of([P(x + a * 110, y, w) for a in (-1, 1) for y in (1100, 1440) for w in (0, 150)]))
        if L < 2:
            m = T.uv(T.on(x=x, y=1262))
            f_ = r([m + (a * 158, b * 224) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [130, 130, 60, 60], lod(5, 3, 1, 1))
            part('Loft14__flange', 'Paint', T.solid(f_, 10, 30))
            if L == 0:
                part('Loft14__flangebolts', 'Paint', *[nut(s, T.at(*(m + (a * 138, b)), 28), out, 15, 13) for a in (-1, 1) for b in (-90, 20, 130)], *[nut(s, T.at(*(m + (a, b)), 28), out, 15, 13) for a, b in ((-62, -196), (62, -196), (-60, 206), (60, 206))])
            part('Loft14__collar', 'Muffler', turned([(0, -10), (84, -10), (84, 34), (66, 46), (0, 46)], P(x, 1440, 92), (P(x, 1500, 92) - P(x, 1440, 92)), 16))
    # ---- the pipes: up along the plate, then bent away behind the deck's edge
    for x, q in PIPES:
        if L == 3 and q < 50:
            continue
        thin = q < 50
        w = 92 if not thin else 78
        low = P(x, 1436 if not thin else 1330, w)
        path = [low, P(x, 1700, w), P(x, 1800, w + 4)]
        end = a_((x, MOUTH[0], MOUTH[1] - (18 if not thin else 0)))
        p3 = path[-1]
        bend = [p3 + (end - p3) * g + a_((0, 34 * np.sin(np.pi * g), 0)) for g in lod((0.25, 0.5, 0.75), (0.5,), (), ())]
        if L < 2:
            a, b, c_ = tube(s, [*path, *bend, end], q, q - 9, lod(14, 9, 6, 5))
            part('Loft18__pipes', 'Muffler', a, b)
            part('Loft18__bores', 'Dark', c_)
        else:
            part('Loft18__pipes', 'Muffler', rod([low, p3, end], q, 6))
        if L == 0:
            part('Loft18__rings', 'Muffler', *[turned([(q - 4, -14), (q + 7, -14), (q + 7, 14), (q - 4, 14)], P(x, y, w), P(x, 1900) - P(x, 1500), 14) for y in ((1560,) if not thin else (1480, 1650))])
        if thin and L < 2:                                                  # their lower ends curve into the housing
            k = 1 if x > -365 else -1
            part('Loft18__pipes', 'Muffler', rod([low, P(x, 1280, w), P(x - k * 34, 1236, w), P(-365 + k * 90, 1216, w)], q, lod(12, 8, 6, 6)))
    if L < 2:                                                               # flat iron across, with a clip for each pipe
        part('Loft14__stays', 'Paint', *[T.solid(U((x0, 1768), (x1, 1768), (x1, 1804), (x0, 1804)), 10, 24) for x0, x1 in ((-650, -84), (250, 480))],
             *[hull_of([P(x + a * (q + 12), 1786 + b * 16, w) for a in (-1, 1) for b in (-1, 1) for w in (14, (92 if q > 50 else 78) + 4)]) for x, q in PIPES], last=1)
    # ---- the jack, upright between them
    if L < 2:
        J = [T.solid(U((-52, 1364), (52, 1364), (52, 1392), (-52, 1392)), 18, 150), T.solid(U((-64, 1690), (64, 1690), (64, 1716), (-64, 1716)), 12, 60)]
        J += [rod([P(0, 1392, 88), P(0, 1500, 88)], 46, lod(14, 8, 6, 6)), rod([P(0, 1500, 88), P(0, 1660, 88)], 58, lod(14, 8, 6, 6)), rod([P(0, 1660, 88), P(0, 1800, 88)], 36, lod(12, 8, 6, 6)), rod([P(0, 1800, 88), P(0, 1822, 88)], 52, lod(12, 8, 6, 6))]
        part('telo__jack', 'Paint', *J)
        if L == 0:
            part('telo__jackgear', 'Paint', rod([P(-20, 1600, 120), P(-20, 1600, 176)], 40, 10), rod([P(-20, 1600, 176), P(-20, 1600, 196)], 16, 6), rod([P(40, 1540, 110), P(96, 1540, 110)], 26, 8),
                 *[T.solid(U((a, 1470), (a + 14, 1470), (a + 14, 1494), (a, 1494)), 12, 120) for a in (-84, 70)], T.solid(U((-84, 1470), (84, 1470), (84, 1494), (-84, 1494)), 146, 156))
    # ---- the round plate with the coupling
    o = P(0, 985)
    part('telo__coupling', 'Paint', turned([(0, 8), (250, 8), (250, 34), (238, 40), (0, 40)] if L < 2 else [(0, 8), (250, 8), (250, 40), (0, 40)], o, out, 28), last=2)
    if L < 2:
        ear = [(0, 30), (0, 118), (22, 146), (54, 150), (86, 130), (96, 90), (96, 30)]
        q = []
        for x in (-86, 58):
            q.append(hull_of([P(x + a, 985 - 48 + b * 0.98, h) for a in (0, 28) for b, h in ear]))
        part('telo__couplingjaw', 'Paint', *q, T.solid(U((-108, 925), (108, 925), (108, 1045), (-108, 1045)), 34, 52))
        part('telo__couplingpin', 'Steel', rod([P(-112, 985, 108), P(112, 985, 108)], 21, lod(10, 6, 6, 6)), last=1)
    if L == 0:
        part('telo__couplingbolts', 'Paint', *[nut(s, P(0, 985, 38) + (P(1, 985) - P(0, 985)) * 206 * np.sin(t) + (P(0, 985 + 86.6) - P(0, 985)) / 100 * 206 * np.cos(t), out, 19, 16) for t in np.arange(10) * np.pi / 5 + 0.31])
        part('telo__couplingchain', 'Steel', rod([P(x, y, w) for x, y, w in ((112, 985, 112), (128, 960, 96), (136, 920, 70), (130, 880, 52), (96, 852, 46))], 6, 5))
    # covers with their bolts, towing shackles, the lamp under the left bin
    for x, y, w, h, n in ((700, 915, 220, 122, 5), (-700, 915, 220, 122, 5), (395, 925, 150, 122, 4), (-395, 925, 150, 122, 4), (-486, 1000, 84, 100, 3)):
        m = T.uv(T.on(x=x, y=y))
        if L < 2:
            t = np.arange(lod(16, 10, 6, 6)) * 2 * np.pi / lod(16, 10, 6, 6)
            q = [m + (w / 2 * np.sign(np.cos(a)) * abs(np.cos(a)) ** 0.85, h / 2 * np.sign(np.sin(a)) * abs(np.sin(a)) ** 0.85) for a in t]
            part('telo__covers', 'Paint', T.solid(q, 10, 24))
        if L == 0:
            part('telo__coverbolts', 'Paint', *[nut(s, T.at(*(m + (a * (w / 2 - 24), b)), 22), out, 16, 13) for a, b in ((-1, 0), (1, 0))])
    for k in (1, -1):
        x = k * 972
        if L < 3:
            lug = [(1010, 8), (1010, 70), (985, 104), (945, 112), (905, 96), (880, 60), (872, 8)]
            part('telo__lugs', 'Paint', hull_of([P(x + a, y, w) for a in (-19, 19) for y, w in lug]), last=2)
        if L < 2:                                                           # the shackle hangs down on its bolt
            c_ = P(x, 948, 70)
            U_ = [c_ + a_((a, b, z)) for a, b, z in ((-46, 6, 0), (-50, -60, 4), (-46, -128, 8), (-24, -160, 10), (24, -160, 10), (46, -128, 8), (50, -60, 4), (46, 6, 0))]
            part('telo__shackles', 'Paint', rod(U_, 17, lod(8, 6, 5, 5)), rod([c_ + a_((a, 0, 0)) for a in (-74, 74)], 20, lod(8, 6, 5, 5)))
    # ---- the bins either side, following the hull's slope
    x0, x1 = BIN
    for k in (1, -1):
        y0, y1 = 1192, 1812
        near = lambda y: s.rear_z(y) + 6                                    # noqa: E731
        far = lambda y: np.interp(y, (y0, y1), (-3275, -3560))              # noqa: E731
        edge = ((x0, y0), (x0, y1), (x1, y1), (1600, 1292), (1600, y0))
        part('Line02__bins', 'Paint', hull_of([(k * x, y, z) for x, y in edge for z in (near(y), far(y))]))
        if L < 2:                                                           # the lid, hinged on the hull's side
            q = [(k * x, y1 + h - (0 if z > -3400 else 12), z) for x in (x0 - 12, x1 + 10) for z in (near(y1) - 20, far(y1) - 14) for h in (0, 16)]
            part('Line02__lids', 'Paint', hull_of(q), hull_of([(k * x, y1 + h - 12, far(y1) + e) for x in (x0 - 12, x1 + 10) for h, e in ((0, -14), (-46, 8), (0, -4), (-46, 16))]))
        if L == 0:
            zb = far(y1)
            part('Line02__latches', 'Paint', *[hull_of([(k * (x + a), y, zb + e + (y1 - y) * 0.448) for a in (-15, 15) for y, e in ((y1 - 6, -24), (y1 - 6, -12), (y1 - 104, -16), (y1 - 104, 2))]) for x in (x0 + 74, x1 - 70)],
                 *[rod([(k * (x + a), y1 - 58, far(y1 - 58) - 14) for a in (-24, 24)], 9, 6) for x in (x0 + 74, x1 - 70)])
            part('Line02__straps', 'Paint', *[hull_of([(k * (x0 - 4 + a), y, z) for a in (-5, 5) for y, z in ((h + e, s.rear_z(h) - g) for e in (-18, 18) for g in (4, 110))]) for h in (1330, 1650)])
    if L < 2:
        o = (-880, 1150, s.rear_z(1150) - 70)
        part('telo__taillamp', 'Paint', box(o[0] - 62, o[0] + 62, o[1] - 34, o[1] + 40, o[2] - 34, o[2] + 40), last=1)
        if L == 0:
            part('telo__tailglass', 'Lens', *[box(o[0] + e - 14, o[0] + e + 14, o[1] - 14, o[1] + 14, o[2] - 38, o[2] - 32) for e in (-40, -8, 24)])


def stowage(s, L, part):
    """What the crew carries on the hull's sloping sides."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    for k, side in s.BOTH:
        T = s.SIDE[k]
        out = T.at(0, 0, 1) - T.at(0, 0, 0)
        P = lambda z, y, w=0.0: T.on(z=z, y=y) + out * w                    # noqa: E731,B023
        U = lambda *q: [T.uv(T.on(z=z, y=y)) for z, y in q]                 # noqa: E731,B023
        # spare links behind: two stacks of three, with a rail over their ends
        links = []
        m = 1.0 / np.cos(np.arctan((s.WIDE - s.TOP) / (s.ROOF - s.SPONSON)))
        for z in (-1640, -2330):
            for i in range(3):
                links += link(s, L, T, *T.uv(T.on(z=z, y=1690 + (i - 1) * 150 / m)))
        part('telo__sidelinks', 'Track', *links)
        if L == 0:
            part('telo__linkrails', 'Paint', *[T.solid(U((z - 14, 1548), (z + 14, 1548), (z + 14, 1836), (z - 14, 1836)), 32, 42) for a in (-1640, -2330) for z in (a - 235, a + 235)],
                 *[T.solid(U((z - 20, y - 14), (z + 20, y - 14), (z + 20, y + 14), (z - 20, y + 14)), -4, 34) for a in (-1640, -2330) for z in (a - 235, a + 235) for y in (1548, 1838)])
            part('telo__linknuts', 'Paint', *[nut(s, P(z, y, 34), out, 13, 14) for a in (-1640, -2330) for z in (a - 235, a + 235) for y in (1548, 1838)])
        # the rails for the tools: flat iron, two along and three up
        if L < 2:
            up_ = (1985, 1585, 1185) if k < 0 else (1985, 1500, 1015)
            part('telo__rails', 'Paint', *[T.solid(U((up_[2] - 40, y - 13), (up_[0] + 20, y - 13), (up_[0] + 20, y + 13), (up_[2] - 40, y + 13)), 6, 14) for y in (1602, 1724)],
                 *[T.solid(U((z - 17, 1500), (z + 17, 1500), (z + 17, 1842), (z - 17, 1842)), -4, 9) for z in up_])
        stubs, loops = [], []
        if L == 0:
            for z, y in ((1985, 1800), (1840, 1764), (1585, 1822)):         # three short tubes for the gun's cleaning gear
                w = a_((0, 0.55, 0.12)) + out
                q = tube(s, [P(z, y, 2), P(z, y, 2) + w * 98], 30, 24, 12)
                stubs += q[:2]
                part('telo__stubholes', 'Dark', q[2])
            part('telo__stubs', 'Paint', *stubs)
        clamp = lambda z, y, r_, lift: [rod([P(z, y, lift) + (T.at(0, 1) - T.at(0, 0)) * (r_ + 7) * np.cos(t) + out * (r_ + 7) * np.sin(t) for t in np.linspace(-0.4, np.pi + 0.4, 7)], 6, 5),      # noqa: E731,B023
                                        T.solid(U((z - 13, y - r_ - 22), (z + 13, y - r_ - 22), (z + 13, y + r_ + 22), (z - 13, y + r_ + 22)), 8, 18)]
        if k < 0:
            # ---- left: spade and axe
            if L < 3:
                part('telo__shafts', 'Wood', rod([P(1690, 1578, 44), P(870, 1590, 44)], 17, lod(8, 6, 4, 4)), rod([P(1478, 1684, 48), P(772, 1690, 48)], 17, lod(8, 6, 4, 4)), last=2)
                blade = [(1880, 1512), (1892, 1580), (1876, 1652), (1680, 1656), (1640, 1602), (1640, 1564), (1680, 1514)]
                part('telo__blades', 'Steel', T.solid(U(*blade), 26, 34), hull_of([P(z, y, w) for z, y, w in ((1660, 1606, 28), (1660, 1560, 28), (1660, 1583, 58), (1540, 1592, 40), (1540, 1566, 40), (1540, 1580, 60))]), last=2)
                head = [(1520, 1650, 12), (1520, 1720, 12), (1446, 1662, 22), (1446, 1706, 22)]
                part('telo__blades', 'Steel', hull_of([P(z, y, 48 + e * w) for z, y, w in head for e in (-1, 1)] + [P(1500, 1600, 48 + e * 3) for e in (-1, 1)] + [P(1430, 1606, 48 + e * 3) for e in (-1, 1)]), last=2)
            if L == 0:
                loops = [q for a in ((1470, 1580, 19, 44), (980, 1588, 19, 44), (1330, 1685, 19, 48), (860, 1689, 19, 48)) for q in clamp(*a)]
        else:
            # ---- right: a wooden block for the jack, the wire cutters, a crowbar
            if L < 3:
                part('telo__log', 'Wood', T.solid(s.c.rounded(U((1010, 1566), (1290, 1566), (1290, 1790), (1010, 1790)), 10, lod(1, 0, 0, 0)), 14, 124), last=2)
                part('telo__bars', 'Steel', rod([P(1960, 1548, 32), P(860, 1548, 32)], 13, lod(8, 6, 4, 4)), last=1)
            if L < 2:
                part('telo__cutters', 'Steel', *[rod([P(1900, 1664 + e * 13, 36), P(1700, 1664 + e * 13, 36), P(1560, 1664 + e * 34, 36), P(1370, 1664 + e * 40, 36)], 11, lod(8, 5, 5, 5)) for e in (-1, 1)],
                     hull_of([P(z, 1664 + y, w) for z, y in ((1880, -30), (1880, 30), (1960, -34), (1960, 34), (1996, -14), (1996, 14)) for w in (24, 48)]))
            if L == 0:
                part('telo__logbands', 'Paint', *[q for z in (1070, 1230) for q in (T.solid(U((z - 14, 1552), (z + 14, 1552), (z + 14, 1804), (z - 14, 1804)), 124, 130), T.solid(U((z - 14, 1792), (z + 14, 1792), (z + 14, 1798), (z - 14, 1798)), 8, 130), T.solid(U((z - 14, 1558), (z + 14, 1558), (z + 14, 1564), (z - 14, 1564)), 8, 130))])
                loops = [q for a in ((1780, 1548, 15, 32), (960, 1548, 15, 32), (1760, 1664, 26, 36), (1440, 1664, 46, 36)) for q in clamp(*a)]
        if L == 0:
            part('telo__clamps', 'Paint', *loops)
    # ---- the tube with the gun's cleaning rods, on the left side
    x, y, z0, z1 = -1352.0, 1786.0, -1180.0, 770.0
    way = (0, 0, 1)
    n = lod(20, 12, 7, 5)
    part('Cylinder07__tube', 'Paint', turned([(0, z0), (74, z0), (82, z0 + 8), (82, z1 - 8), (74, z1), (0, z1)] if L < 2 else [(0, z0), (82, z0), (82, z1), (0, z1)], (x, y, 0), way, 16, n))
    if L < 2:
        part('Cylinder07__caps', 'Paint', turned([(80, z1 - 96), (90, z1 - 96), (90, z1 + 4), (80, z1 + 8), (0, z1 + 8), (0, z1 - 20), (80, z1 - 20)], (x, y, 0), way, 16, n), turned([(80, z0 + 96), (90, z0 + 96), (90, z0 - 4), (80, z0 - 8), (0, z0 - 8), (0, z0 + 20), (80, z0 + 20)][::-1], (x, y, 0), way, 16, n))
        T = s.SIDE[-1]
        out = T.at(0, 0, 1) - T.at(0, 0, 0)
        for z in (560, -170, -960):                                         # bands of flat iron round it, screwed to the hull
            t = np.linspace(-0.55, np.pi + 0.1, lod(9, 6, 4, 4))
            v = T.at(0, 1) - T.at(0, 0)
            q = [a_((x, y, z)) + (v * np.cos(g) + out * np.sin(g)) * 87 for g in t]
            foot = [T.on(z=z, y=T.on(z=z, x=x)[1] - e) + out * 4 for e in (128,)]
            part('Loft11__bands', 'Paint', s.c.strip([*q, foot[0]], 34, 7, up=(0, 0, 1)))
            part('Loft11__cradles', 'Paint', hull_of([a_((x, y, z)) + v * a + out * b for a, b in ((-78, -34), (62, -58), (-96, -84), (74, -84)) for z in (0,)] + [a_((x, y, z + 34)) + v * a + out * b for a, b in ((-78, -34), (62, -58), (-96, -84), (74, -84))] + [a_((x, y, z - 34)) + v * a + out * b for a, b in ((-78, -34), (62, -58), (-96, -84), (74, -84))]))
            if L == 0:
                part('Loft11__bandbolts', 'Paint', nut(s, foot[0] + v * 14 + out * 2, out, 13, 14))
        if L == 0:
            part('Cylinder07__hasps', 'Paint', *[q for z, e in ((z1 - 46, 1), (z0 + 46, -1)) for q in (box(x - 26, x + 26, y + 84, y + 98, z - 60, z + 30), rod([(x - 18, y + 98, z), (x - 14, y + 114, z), (x + 14, y + 114, z), (x + 18, y + 98, z)], 5, 5))],
                 rod([(x - 40, y - 76, z1 + 10), (x - 66, y - 100, z1 - 30), (x - 84, y - 84, z1 - 110), (x - 88, y - 40, z1 - 160)], 5, 5))


def turret(s, L, part):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    r = s.c.rounded
    Y = (0, 1, 0)
    n = len(s.PLAN)
    seen = range(n) if L < 2 else (0, 2, 4, n - 1)
    q = [w for i in seen for w in (s.corner(i, s.LOW if L < 2 else s.ROOF - 2), s.crown(i))]
    q[1] = s.crown(0)
    part('vez__walls', 'Paint', hull_of([p * (k, 1, 1) for p in q for k in (1, -1)] + [(k * 0.0 + p[0] * k, p[1], p[2]) for p in (s.crown(2),) for k in (1, -1)]))
    part('vez__ring', 'Paint', turned([(0, -10), (848, -10), (848, 36), (0, 36)], (0, s.ROOF, s.AXIS), Y, 40), last=1)
    F, B = s.FACE, s.BACK
    roof = s.roof_y
    # the plates are let into one another: their ends stand out at the corners as strips
    if L < 2:
        joints = []
        for k, _ in s.BOTH:
            for i, d in ((n - 1, 1), (0, -1)):
                low, top = s.corner(i, s.LOW + 1) * (k, 1, 1), s.crown(i) * (k, 1, 1)
                T = s.flank(k, n - 2 if i else 0)
                o = T.at(0, 0, 1) - T.at(0, 0, 0)
                along = (s.corner(n - 2, 2200) - s.corner(n - 1, 2200) if i else s.corner(1, 2200) - s.corner(0, 2200)) * (k, 1, 1)
                along /= np.linalg.norm(along)
                level = o * (1, 0, 1) / np.linalg.norm(o * (1, 0, 1))         # (straight inwards: nothing may hang down on the deck)
                face = B if i else F
                w = face.at(0, 0, 1) - face.at(0, 0, 0)
                joints.append(hull_of([p + along * a + level * b + w * c_ for p in (low, top) for a, b, c_ in ((58, 4, 0), (0, 4, 13), (58, -20, 0), (0, -52, 13), (0, -52, -20))]))
        part('vez__joints', 'Paint', *joints)
        if L == 0:
            part('vez__welds', 'Paint', *[rod([s.crown(i) * (k, 1, 1) - (0, 1, 0), s.crown(i + 1) * (k, 1, 1) - (0, 1, 0)], 8, 5) for k, _ in s.BOTH for i in range(n - 1)])

    # ---- the round hatch behind, its hinge, its handle in a bow
    x, y, R = s.HATCH
    m = B.on(x=x, y=y)
    out = B.at(0, 0, 1) - B.at(0, 0, 0)
    up_ = B.at(0, 1) - B.at(0, 0)
    right = a_((1.0, 0, 0))
    rim = [(0, -6), (R + 34, -6), (R + 34, 5), (R + 12, 9), (R + 12, 2), (R, 2), (R, 28), (R - 14, 36), (0, 36)] if L == 0 else [(0, -6), (R, -6), (R, 34), (0, 34)]
    part('vez__hatch', 'Paint', turned(rim, m, out, 36))
    if L < 2:
        q = m - right * (R + 30)
        part('vez__hatchhinge', 'Paint', hull_of([m - right * a + up_ * b + out * h for a, b in ((R - 70, 44), (R - 70, -44), (R + 40, 62), (R + 40, -62)) for h in (-4, 50)]), rod([q + up_ * a + out * 40 for a in (-92, 92)], 27, lod(10, 6, 6, 6)))
    if L == 0:
        part('vez__hatchhandles', 'Paint', rod([m + right * a + up_ * b + out * h for a, b, h in ((120, -150, 32), (120, -150, 74), (138, -112, 84), (138, -46, 84), (120, -10, 74), (120, -10, 32))], 10, 6),
             rod([(x + a, 2652 - 16 * abs(a / 300) ** 2, s.back_z(2652) - b) for a, b in ((-300, -4), (-292, 46), (-200, 62), (0, 66), (200, 62), (292, 46), (300, -4))], 10, 6))
    # a plug for a pistol, on its chain
    if L < 2:
        q = B.on(x=-430, y=2180)
        part('vez__plug', 'Paint', turned([(0, -4), (62, -4), (62, 10), (44, 18), (40, 44), (24, 54), (0, 54)], q, out, 14))
        if L == 0:
            part('vez__plugchain', 'Steel', rod([q + right * a + up_ * b + out * h for a, b, h in ((0, 0, 58), (26, -40, 46), (60, -64, 14), (96, -50, 8), (112, -10, 8))], 5, 5))

    # ---- the mantlet: a piece of a cylinder, that turns up and down with the gun between the turret's cheeks
    _, gy, gz = s.GUN
    X, Q = s.SHIELD, s.ROUND
    k_ = lod(16, 10, 6, 4)
    arc = [(gz + Q * np.cos(t), gy + Q * np.sin(t)) for t in np.linspace(np.pi / 2, -np.pi / 2, k_ + 1)]
    C = 'Celo_tankud'
    if L < 2:                                                               # its ends are rounded off
        small = [(gz + (Q - 26) * np.cos(t), gy + (Q - 26) * np.sin(t)) for t in np.linspace(np.pi / 2, -np.pi / 2, k_ + 1)]
        body = hull_of([(a * x, y, z) for a in (-1, 1) for x, ring in ((X - 22, arc + [(gz - 120, gy + Q), (gz - 120, gy - Q)]), (X, small + [(gz - 120, gy + Q - 26), (gz - 120, gy - Q + 26)])) for z, y in ring])
    else:
        body = solid(arc + [(gz - 260, gy - Q), (gz - 260, gy + Q)], -X, X, 'side')
    part(C + '__shield', 'Paint', body)
    way = (0, 0, 1)
    # the collar the gun comes out of
    part(C + '__collar', 'Paint', turned([(0, 200), (212, 200), (204, 262), (184, 306), (160, 356), (142, 420), (130, 508), (124, 520), (0, 520)] if L < 2 else [(0, 200), (226, 200), (212, 300), (124, 520), (0, 520)], (0, gy, gz), way, 28), last=2)
    # the holes of telescope and machine gun, each under a small lip
    front_ = lambda y: gz + np.sqrt(Q ** 2 - (y - gy) ** 2)                 # noqa: E731
    for (x, y), a, b in ((s.SIGHT, 34, 20), (s.COAX, 40, 26)):
        o = (x, y, front_(y))
        part(C + '__holerims', 'Paint', turned([(b, -30), (a, -30), (a, 3), (b, 6)], o, way, 16), last=1)
        part(C + '__holes', 'Dark', turned([(0, -20), (b + 2, -20), (b + 2, -2), (0, -2)], o, way, 14), last=1)
    if L < 2:
        part(C + '__coaxgun', 'Steel', turned([(0, -30), (14, -30), (14, 26), (6, 26), (6, 18), (0, 18)], (*s.COAX, front_(s.COAX[1])), way, 10))
    if L == 0:
        part(C + '__lugs', 'Paint', *[rod([(a * 610 + b, gy + Q - 6 + h, gz + 10) for b, h in ((-44, -6), (-40, 38), (-16, 58), (16, 58), (40, 38), (44, -6))], 13, 6) for a in (-1, 1)])
    # behind it the turret's face goes on inwards: a dark box, and the cheeks the mantlet moves between
    if L < 2:
        cheek = [(gz + (Q - 4) * np.cos(t), gy + (Q - 4) * np.sin(t)) for t in np.linspace(np.pi / 2, -np.pi / 2, k_ + 1)]
        inner = [(s.face_z(gy - Q + 4) - 30, gy - Q + 4), (s.face_z(gy + Q - 4) - 30, gy + Q - 4)]
        part('vez__cheeks', 'Paint', *[solid([*[(min(z, gz + 60), y) for z, y in cheek], *inner], *sorted((k * (X + 6), k * (X + 30))), 'side') for k, _ in s.BOTH])
        # the sheet over the gap, against rain
        y = roof(s.face_z(2590))
        part('vez__rainflap', 'Paint', hull_of([(k * 800, y + h + e * 0.11, s.face_z(2590) - 40 + d) for k in (1, -1) for h, d, e in ((0, 0, 0), (10, 0, 0), (0, 250, -110), (10, 250, -110))]))

    # ---- the gun
    B_ = 'BARREL02_00'
    M, o = s.MUZZLE, (0, gy, 0)
    b = M - 440
    P = [(0, 1300), (92, 1300), (92, 1500), (79, 1520), (78, 1720), (74, 1760), (62, b - 60), (62, b - 40), (72, b - 36), (72, b + 4), (0, b + 4)]
    part(B_ + '__tube', 'Paint', turned(P if L < 2 else [(0, 1000), (80, 1000), (62, b + 4), (0, b + 4)], o, way, 24))
    brake = [(0, b), (74, b), (76, b + 56), (84, b + 92), (104, b + 116), (108, b + 132), (105, b + 154), (90, b + 174), (84, b + 214), (85, M - 150), (101, M - 128), (107, M - 108), (105, M - 40), (96, M - 12), (80, M), (44, M), (44, M - 34), (0, M - 34)]
    body = turned(brake if L < 2 else [(0, b), (74, b), (107, b + 130), (85, b + 200), (106, M - 110), (98, M), (0, M)], o, way, 26)
    if L < 2:                                                               # two openings on either side
        for za, zb, w in ((b + 22, b + 110, 40), (b + 180, M - 134, 52)):
            body += ' | cut(%s)' % hull_of([(x, gy + a * y, z) for x in (-200, 200) for a in (-1, 1) for y, z in ((w - 14, za), (w, za + 14), (w, zb - 6), (w - 6, zb))])
        part(B_ + '__brakebore', 'Dark', turned([(0, b + 14), (38, b + 14), (38, M - 36), (0, M - 36)], o, way, 14))
        part(B_ + '__bore', 'Dark', turned([(0, M - 40), (44, M - 40), (44, M - 32), (0, M - 32)], o, way, 14))
    part(B_ + '__brake', 'Paint', body)
    if L == 0:
        part(B_ + '__brakescrews', 'Paint', *[nut(s, (80 * np.sin(t), gy + 80 * np.cos(t), b + 14), (np.sin(t), np.cos(t), 0), 8, 6) for t in (0.8, 2.4, 3.9, 5.5)])

    # ---- the cupola: a cast dome with seven periscopes under hoods
    x, z, top = s.CUPOLA
    o = (x, 0, z)
    dome = [(0, 2560), (434, 2560), (442, 2600), (444, 2700), (436, 2760), (412, 2836), (374, 2898), (340, 2936), (320, 2950), (262, 2954), (0, 2954)] if L < 2 else [(0, 2600), (434, 2600), (430, 2760), (330, 2950), (0, 2950)]
    part('vez__cupola', 'Paint', turned(dome, o, Y, 40))
    hoods, glass = [], []
    for i in range(7):
        t = 2 * np.pi * (i + 0.0) / 7
        way_ = a_((np.sin(t), 0, np.cos(t)))
        p = a_((x, 2858, z)) + way_ * 250
        if L == 0:
            q = [(-92, 0), (-92, 76), (-74, 98), (74, 98), (92, 76), (92, 0), (66, 0), (66, 58), (58, 70), (-58, 70), (-66, 58), (-66, 0)]
            u = np.cross(Y, way_)
            A, E = ([p + u * a + a_(Y) * h + way_ * e for a, h in q] for e in (0, 158))
            hoods.append(ringed(s, (A[:6], E[:6]), (A[6:][::-1], E[6:][::-1])))
            glass.append(block(s, p, way_, (-68, 68), (-10, 72), (0, 118)))
        elif L == 1:
            hoods.append(block(s, p, way_, (-92, 92), (-10, 96), (0, 156)))
            glass.append(block(s, p, way_, (-62, 62), (10, 70), (150, 159)))
        elif L == 2:
            hoods.append(block(s, p, way_, (-92, 92), (-10, 96), (0, 150)))
    if L < 3:
        part('vez__hoods', 'Paint', *hoods)
    if L < 2:
        part('vez__hoodglass', 'Dark', *glass)
    # the rail for a machine gun against aircraft: a ring on the hoods
    if L < 3:
        part('vez__rail', 'Paint', turned([(352, 2954), (398, 2954), (398, 2978), (352, 2978)], o, Y, 36), last=2)
    if L == 0:
        part('vez__railstops', 'Paint', *[block(s, (x + 376 * np.sin(t), 2948, z + 376 * np.cos(t)), (np.sin(t), 0, np.cos(t)), (-34, 34), (0, 40), (-34, 34)) for t in (2.6, 3.7)])
    # its lid
    K = 'Cylinder04'
    part(K + '__lid', 'Paint', turned([(0, 2950), (276, 2950), (280, 2956), (280, 2978), (262, 2990), (180, 3006), (80, 3016), (0, 3018)] if L < 2 else [(0, 2946), (280, 2946), (270, 2986), (0, 3016)], o, Y, 32))
    if L == 0:
        part(K + '__lidhandle', 'Paint', rod([(x + a, 3012 + h, z + 40) for a, h in ((-46, -6), (-42, 30), (-20, 48), (20, 48), (42, 30), (46, -6))], 10, 6), turned([(0, 3000), (60, 3000), (60, 3022), (30, 3030), (0, 3030)], (x, 0, z - 110), Y, 14))
        part(K + '__lidarm', 'Paint', turned([(0, 2930), (44, 2930), (44, 2992), (0, 2992)], (x - 300, 0, z - 150), Y, 12), hull_of([(x + a, y, z + c_) for a, c_ in ((-330, -160), (-280, -190), (-210, -60), (-180, -110)) for y in (2968, 2994)]))

    # ---- on the roof: the ventilator, two periscopes' guards, three eyes to lift the turret by
    x, z = 60.0, 200.0
    y = roof(z)
    part('vez__vent', 'Paint', turned([(0, -12), (150, -12), (150, 16), (140, 22), (140, 36), (156, 42), (150, 58), (90, 78), (0, 84)] if L == 0 else [(0, -12), (150, -12), (150, 50), (0, 82)], (x, y, z), (0, 1, 0.11), 24), last=2)
    for frame, x, z, turn in (('Box12', 430.0, 250.0, 8.0), ('Box13', 470.0, -430.0, 0.0)):
        t = np.radians(turn)
        w = a_((np.sin(t), 0, np.cos(t)))
        o = (x, roof(z), z)
        if frame == 'Box12':                                                # the loader's
            if L == 0:
                q = [(-106, -14), (-106, 62), (-88, 82), (88, 82), (106, 62), (106, -14), (92, -14), (92, 58), (82, 68), (-82, 68), (-92, 58), (-92, -14)]
                u = np.cross(Y, w)
                A, E = ([a_(o) + u * a + a_(Y) * h + w * e for a, h in q] for e in (-40, 40))
                part(frame + '__guard', 'Paint', ringed(s, (A[:6], E[:6]), (A[6:][::-1], E[6:][::-1])))
                part(frame + '__block', 'Paint', block(s, o, w, (-78, 78), (-12, 56), (-34, 26)))
                part(frame + '__glass', 'Lens', block(s, o, w, (-66, 66), (22, 48), (24, 30)))
            else:
                part(frame + '__guard', 'Paint', block(s, o, w, (-104, 104), (-12, 80), (-40, 40)), last=2)
        else:                                                               # the plug where smoke charges are thrown from
            part(frame + '__guard', 'Paint', turned([(0, -6), (96, -6), (96, 14), (78, 22), (0, 22)], (300, roof(-900), -900), Y, 20), last=2)
            if L == 0:
                part(frame + '__block', 'Paint', *[nut(s, (300 + 84 * np.sin(a), roof(-900) + 12, -900 + 84 * np.cos(a)), Y, 9, 8) for a in np.arange(6) * np.pi / 3])
    if L < 2:
        eyes = []
        for x, z, turn in ((-620, 330, 0.5), (620, 330, -0.5), (120, -1130, 0.0)):
            u = a_((np.cos(turn), 0, np.sin(turn)))
            p = a_((x, roof(z), z))
            eyes.append(rod([p + u * a + a_(Y) * h for a, h in ((-48, -8), (-48, 44), (-34, 78), (0, 92), (34, 78), (48, 44), (48, -8))], 14, lod(7, 5, 4, 4)))
        part('vez__lifts', 'Paint', *eyes)

    # ---- spare links behind the number, on both sides: hung by their ends from two rails
    for k, _ in s.BOTH:
        links, rails, hooks = [], [], []
        for i in range(5):
            z = -240 - 152 * i
            T = s.flank(k, z=z)
            m = T.on(z=z, y=2292)
            links += link(s, L, T, *T.uv(m), up=True)
            if L == 0:
                o = T.at(0, 0, 1) - T.at(0, 0, 0)
                hooks += [rod([T.on(z=z, y=2574) + o * h + (T.at(0, 1) - T.at(0, 0)) * v for v, h in ((26, 4), (26, 44), (-8, 48), (-24, 40))], 8, 5)]
        part('vez__links', 'Track', *links)
        if L == 0:
            part('vez__linkhooks', 'Paint', *hooks)


def gear(s, L, part):
    """The wheels, each about its axle; X from the tank's middle, for the right hand side."""
    turned, solid = s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    W, M = s.WHEEL, s.MIDDLE
    n0, few = lod(32, 18, 12, 8), lod(20, 12, 8, 6)
    ring = lambda x, r_, m, size, n=6, turn=0.0: [nut(s, (x, r_ * np.cos(t), r_ * np.sin(t)), X, *size) for t in np.arange(m) * 2 * np.pi / m + turn]       # noqa: E731

    def tyre(x0, x1, sides):
        if L == 0:
            return turned([(370, x0 + 6), (W - 10, x0), (W, x0 + 9), (W, x1 - 9), (W - 10, x1), (370, x1 - 6)], O, X, 16, sides)
        return turned([(370, x0), (W, x0), (W, x1), (370, x1)], O, X, 16, sides)
    disc = lambda x0, x1, sides: turned([(0, x0 + 34), (300, x0 + 24), (378, x0 + 4), (378, x1 - 4), (300, x1 - 24), (0, x1 - 34)], O, X, 16, sides)      # noqa: E731
    # ---- the outer ones (axles 2, 4, 6 and 8): a dish hollow outwards; another wheel inside the horns
    a, b = 1491.0, 1591.0
    part('WHO__tyres', 'Rubber', tyre(a, b, n0))
    dish = [(0, a + 8), (300, a + 14), (378, a + 34), (378, b - 3), (366, b), (330, b), (322, b - 8), (300, b - 22), (180, b - 62), (150, b - 66), (0, b - 66)] if L == 0 else [(0, a + 8), (378, a + 30), (378, b - 3), (325, b - 4), (170, b - 62), (0, b - 62)]
    part('WHO__dish', 'Wheel', turned(dish if L < 3 else [(0, a + 10), (378, a + 10), (378, b - 4), (0, b - 50)], O, X, 16, n0))
    hub = [(0, b - 70), (132, b - 70), (132, b - 54), (120, b - 48), (74, b - 44), (66, b - 14), (54, b + 14), (44, b + 22), (0, b + 24)]
    part('WHO__hub', 'Wheel', turned(hub if L == 0 else [(0, b - 66), (126, b - 66), (120, b - 44), (68, b - 40), (50, b + 22), (0, b + 24)], O, X, 18, lod(18, 10, 8, 6)), last=2)
    if L == 0:
        part('WHO__bolts', 'Wheel', *ring(b - 2, 348, 24, (13, 10)), *ring(b - 50, 97, 8, (17, 16)))
    part('WHO__middle', 'Rubber', tyre(1019, 1119, few), last=1)
    part('WHO__inner', 'Wheel', disc(1019, 1119, few), turned([(0, 1100), (70, 1100), (70, a + 14), (0, a + 14)], O, X, 12, 10), last=1)
    # ---- the inner ones (1, 3, 5 and 7): two tyres side by side between the horns, the dish bulging outwards
    a, b = M + 8, M + 112
    part('WHI__tyres', 'Rubber', tyre(a, b, n0), *([tyre(M - 112, M - 8, few)] if L < 2 else []))
    bulge = [(0, a), (378, a + 4), (378, b - 3), (366, b), (330, b), (322, b - 4), (300, b + 4), (190, b + 30), (150, b + 34), (0, b + 34)] if L == 0 else [(0, a), (378, a + 4), (378, b - 3), (325, b - 2), (180, b + 32), (0, b + 32)]
    part('WHI__dish', 'Wheel', turned(bulge if L < 3 else [(0, a), (378, a), (378, b - 4), (0, b + 26)], O, X, 16, n0))
    hub = [(0, b + 26), (128, b + 26), (128, b + 42), (116, b + 48), (72, b + 50), (64, b + 74), (50, b + 88), (0, b + 92)]
    part('WHI__hub', 'Wheel', turned(hub if L == 0 else [(0, b + 26), (124, b + 28), (118, b + 46), (66, b + 52), (50, b + 88), (0, b + 92)], O, X, 18, lod(18, 10, 8, 6)), last=2)
    if L == 0:
        part('WHI__bolts', 'Wheel', *ring(b - 2, 348, 24, (13, 10)), *ring(b + 46, 95, 8, (17, 16)))
    part('WHI__inner', 'Wheel', disc(M - 112, M - 8, few), turned([(0, 960), (60, 960), (60, M - 60), (0, M - 60)], O, X, 12, 10), last=1)

    # ---- the sprocket: two rings of 17 teeth, eight spokes with holes like pears between them, a big round cap
    r0, r1 = 372.0, s.SPROCKET
    m = 17
    teeth = lambda *q: [(r_ * np.sin(2 * np.pi * i / m + np.radians(d)), r_ * np.cos(2 * np.pi * i / m + np.radians(d))) for i in range(m) for r_, d in q]       # noqa: E731
    tooth = teeth((r0, -7.2), (r0 + 18, -4.6), (r1, -2.4), (r1, 2.4), (r0 + 18, 4.6), (r0, 7.2)) if L == 0 else teeth((r0, -8), (r1, -2.4), (r1, 2.4), (r0, 8)) if L == 1 else s.circle(0, 0, 404, lod(0, 0, 16, 10))
    xo, xi = M + 225, M - 225
    inner = s.circle(0, 0, 306, lod(32, 18, 0, 0)) if L < 2 else None
    part('SPR__rings', 'Wheel', solid(tooth, xo - 13, xo + 13, 'side', *([[inner]] if L < 2 else [])), *([solid(tooth, xi - 13, xi + 13, 'side')] if L < 2 else []))
    if L < 2:
        holes = []
        for i in range(8):
            t = np.radians(45 * i + 22.5)
            q = [(168, -8.0), (208, -13.0), (256, -15.5), (284, -11.0), (290, 0.0), (284, 11.0), (256, 15.5), (208, 13.0), (168, 8.0), (158, 0.0)] if L == 0 else [(164, -9), (250, -15), (288, 0), (250, 15), (164, 9)]
            holes.append([(r_ * np.sin(t + np.radians(d)), r_ * np.cos(t + np.radians(d))) for r_, d in q])
        part('SPR__spokes', 'Wheel', solid(s.circle(0, 0, 336, lod(34, 18, 0, 0)), xo + 6, xo + 24, 'side', holes))
    part('SPR__drum', 'Dark' if L > 1 else 'Wheel', turned([(0, xi - 8), (330, xi - 8), (330, xi + 30), (212, xi + 52), (212, xo - 60), (0, xo - 60)] if L < 2 else [(0, xi), (320, xi), (320, xo - 4), (0, xo - 4)], O, X, 16, few))
    cap = [(0, xo + 18), (150, xo + 18), (152, xo + 34), (146, xo + 62), (128, xo + 82), (92, xo + 90), (84, xo + 86), (0, xo + 88)]
    part('SPR__hub', 'Wheel', turned(cap if L == 0 else [(0, xo + 10), (150, xo + 10), (146, xo + 62), (110, xo + 88), (0, xo + 88)], O, X, 24))
    if L == 0:
        part('SPR__bolts', 'Wheel', *ring(xo + 23, 322, 34, (10, 9)), *ring(xo + 23, 190, 8, (17, 18)), *[nut(s, (xo + 86, e * 36, e * 14), X, 13, 14) for e in (-1, 1)])
    # ---- the idler: two rims between the horns, ribs to the hub
    R = s.IDLER
    a, b = M + 52, M + 136
    part('IDL__rims', 'Wheel', turned([(236, a), (R, a), (R, b - 6), (R - 6, b), (254, b), (236, b - 24)] if L == 0 else [(0, a), (R, a), (R, b), (236, b), (220, b - 30), (0, b - 30)], O, X, 16, lod(28, 16, 12, 8)),
         *([turned([(0, M - 136), (R, M - 136), (R, M - 52), (0, M - 52)], O, X, 16, few)] if L < 2 else []))
    if L == 0:
        part('IDL__disc', 'Wheel', turned([(0, a + 14), (244, a + 14), (244, a + 28), (150, b - 20), (0, b - 20)], O, X, 24))
        part('IDL__ribs', 'Wheel', *[s.hull_of([(x, r_ * np.cos(t) + e * np.sin(t), r_ * np.sin(t) - e * np.cos(t)) for r_, x in ((120, a + 10), (120, b + 6), (244, a + 10), (244, b - 16)) for e in (-7, 7)]) for t in np.arange(8) * np.pi / 4])
    part('IDL__hub', 'Wheel', turned([(0, b - 24), (136, b - 24), (136, b + 26), (128, b + 38), (60, b + 40), (56, b + 46), (0, b + 46)] if L == 0 else [(0, b - 32), (132, b - 32), (132, b + 38), (0, b + 44)], O, X, 20), last=2)
    if L == 0:
        part('IDL__bolts', 'Wheel', *ring(b + 36, 104, 6, (15, 13)))
