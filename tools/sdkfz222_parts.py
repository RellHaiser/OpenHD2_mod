"""The list of parts of the Sd.Kfz. 222 (tools/sdkfz222_source.py has its planes and corners and explains the axes; X right, Y up, Z ahead, mm)."""
import numpy as np

a_ = np.array
CENTRE = a_((0.0, 1000, 0))
BOTH = ((1, 'R'), (-1, 'L'))
GUN = (0.0, 1870.0, -120.0)                              # the cannon's trunnion: its bore's height, and where it turns
MG = (-315.0, 1965.0, 70.0)                              # the machine gun's
MUZZLE = 1420.0
HINGE = 100                                              # the wire screens stand open so far (degrees)


def parts(s, c, L, part, desert):
    box, rod, turned, f, pt, pts, seg, corner, Plate, rect, half = c.box, c.rod, c.turned, c.f, c.pt, c.pts, c.seg, s.corner, s.Plate, s.rect, s.half
    lod = lambda *v: v[L]                                                   # noqa: E731

    def plate(names, side=1, both=False):
        P = [corner(n, side) for n in names]
        if both:
            P += [corner(n, -side) for n in names[::-1]]
        m = np.mean(P, 0)
        return Plate(P, m + (m - CENTRE) * 0.5)

    def tilted(P0, P1, wide, thick, up):
        """A flat bar from P0 to P1, `wide` across `up`'s direction."""
        return 'sweep(rect2d(%s,%s),%s,up=(%.4f,%.4f,%.4f))' % (f(thick), f(wide), pts([P0, P1]), up[2], -up[0], up[1])

    def bar(P, r):
        """A bent tube; far away with fewer sides."""
        return rod(P, r, 8)

    # ================= the hull: plates
    FORE = {q: plate(('P1', 'P2', 'P3', 'N', 'K1', 'D1'), k) for k, q in BOTH}
    SIDE = {q: plate(('D1', 'K1', 'K2', 'D2'), k) for k, q in BOTH}
    HIND = {q: plate(('D2', 'K2', 'T1', 'E1', 'D3'), k) for k, q in BOTH}
    LOWF = {q: plate(('K1', 'N', 'B', 'L1'), k) for k, q in BOTH}
    LOW = {q: plate(('K1', 'K2', 'L2', 'L1'), k) for k, q in BOTH}
    LOWH = {q: plate(('K2', 'T1', 'V', 'L2'), k) for k, q in BOTH}
    CHEEK = {q: plate(('N', 'P4', 'P5', 'B'), k) for k, q in BOTH}
    DRIVER = plate(('P1', 'P2'), 1, True)
    GLACIS = plate(('P2', 'P3'), 1, True)
    NOSE = plate(('P3', 'N', 'P4'), 1, True)
    ENGINE = plate(('D3', 'E1'), 1, True)
    BACK = plate(('E1', 'T1'), 1, True)
    DECK = plate(('P1', 'D1', 'D2', 'D3'), 1, True)
    T = 9.0

    # the openings of the visors: two ahead, one on each side; (plate, middle, wide, tall)
    front = [(DRIVER, DRIVER.on(x=-188, y=1522), 330, 118), (DRIVER, DRIVER.on(x=205, y=1522), 210, 104)]
    beside = {q: (FORE[q], FORE[q].on(y=1545, z=590), 200, 100) for _, q in BOTH}
    # the doors, in the lower plates ahead of the crease's rear corner: (Z, Y)
    DOOR = [(324, 560), (324, 1392), (360, 1384), (905, 1205), (985, 1120), (985, 800), (800, 560)]
    door = {q: [LOWF[q].uv(LOWF[q].on(z=z, y=y)) for z, y in DOOR] for _, q in BOTH}
    walls = [DRIVER.whole(T, [rect(*v, 14, 1) for v in front] if L < 2 else [])]
    for _, q in BOTH:
        walls += [FORE[q].whole(T, [rect(*beside[q], 12, 1)] if L < 2 else []), SIDE[q].whole(T), HIND[q].whole(T),
                  LOWF[q].whole(T, [door[q]] if L < 1 else []), LOW[q].whole(T), LOWH[q].whole(T), CHEEK[q].whole(T)]
    walls += [GLACIS.whole(T), NOSE.whole(T), ENGINE.whole(T), BACK.whole(T), plate(('P4', 'P5'), 1, True).whole(T), plate(('T1', 'V'), 1, True).whole(T),
              plate(('P5', 'B'), 1, True).whole(T)]
    ring = s.RING + [(-x, z) for x, z in s.RING[::-1]]
    circle = lambda r: [(r * np.sin(t), s.TURRET + r * np.cos(t)) for t in np.arange(lod(40, 24, 16, 12)) * 2 * np.pi / lod(40, 24, 16, 12)]     # noqa: E731
    hole = [DECK.uv((x, s.DECK, z)) for x, z in circle(s.OPENING)]
    walls.append(DECK.whole(T, [hole]))
    part('telo__plates', 'Paint', *walls)
    part('telo__floor', 'Inside', plate(('B', 'L1', 'L2', 'V'), 1, True).whole(T))

    # ---- doors: a panel over the hole's edge
    for k, q in BOTH:
        d = 'DOOR0%d' % (1 if k > 0 else 0)
        P = np.array(door[q])
        m = P.mean(0)
        big = m + (P - m) * (1 + 14 / np.linalg.norm(P - m, axis=1))[:, None]
        part(d + '__panel', 'Paint', LOWF[q].solid(c.rounded(big, 60, lod(3, 1, 1, 1)), -2, 7), last=2)
        at = [LOWF[q].on(z=316, y=y) for y in (1290, 700)]
        n = LOWF[q].at(*LOWF[q].uv(at[0]), 1) - at[0]
        part(d + '__fittings', 'Paint', *[turned([(15, -42), (15, 42)], p + n * 12, (0, 1, 0), 8) for p in at],
             rod([LOWF[q].on(z=880, y=1010) + n * w + a_((0, 0, z)) for w, z in ((6, 0), (34, -8), (36, -60), (32, -110))], 8, 6),
             turned([(17, 6), (17, 14), (0, 17)], LOWF[q].on(z=880, y=1010), n, 8), last=0)
    # a small box on the right hand door, two steps
    q = LOWF['R']
    u, v = q.uv(q.on(z=640, y=850))
    part('DOOR01__box', 'Paint', q.solid([(u - 105, v - 130), (u + 105, v - 130), (u + 105, v + 130), (u - 105, v + 130)], 5, 82),
         q.solid([(u - 112, v + 60), (u + 112, v + 60), (u + 112, v + 136), (u - 112, v + 136)], 5, 88), last=2)

    # ---- visors, open: the thick flaps stand up on their hinges, as crews drove
    def flap(p, mid, wide, tall, grow, up, out):
        u, v = p.uv(mid)
        w, h = wide / 2 + grow, tall + 2 * grow - 12
        top = v + tall / 2 + 12
        k = np.hypot(up, out)
        up, out = up / k, out / k
        A = [p.at(u + x, top + h * t * up, 14 + h * t * out) for x, t in ((-w, 0), (w, 0), (w, 1), (-w, 1))]
        return Plate(A, A[0] + p.at(0, 0, 100) - p.at(0, 0, 0)), A
    q, bolts = [], []
    for p, mid, w, h in front:
        F, A = flap(p, mid, w, h, 24, 0.80, 0.60)
        q.append(F.solid(c.rounded([F.uv(x) for x in A], 16, lod(2, 1, 0, 0)), -13, 0))
        u, v = p.uv(mid)
        bolts += [turned([(9, -w / 2 - 14), (9, w / 2 + 14)], p.at(u, v + h / 2 + 12, 10), (1, 0, 0), 6)]
    for _, k in BOTH:
        p, mid, w, h = beside[k]
        F, A = flap(p, mid, w, h, 22, 0.32, 0.95)
        q.append(F.solid(c.rounded([F.uv(x) for x in A], 16, lod(2, 1, 0, 0)), -13, 0))
    part('telo__visors', 'Paint', *q, last=2)
    part('telo__visorhinges', 'Paint', *bolts, last=0)

    def frame_of(p, mid, wide, tall):
        """A raised edge round an opening."""
        return p.solid(rect(p, mid, wide + 44, tall + 40, 16, 1), -2, 7, [rect(p, mid, wide, tall, 12, 1)])
    part('telo__visorframes', 'Paint', *[frame_of(*v) for v in front + list(beside.values())], last=1)
    if L >= 2:                                                              # far away the open visors are dark
        part('telo__visorholes', 'Dark', *[v[0].solid(rect(*v), 0, 3) for v in front + list(beside.values())])
    # the rain strip over the front visors
    part('telo__drip', 'Paint', *[tilted(DRIVER.on(x=-392, y=1640), DRIVER.on(x=392, y=1640), 26, 8, (0, 0.5, 0.8))], last=1)

    # ---- the engine's hatches, the filler, the air outlets
    for k, q in BOTH:
        p = HIND[q]
        P = [p.uv(p.on(z=z, y=y)) for z, y in ((-1215, 1545), (-1215, 1190), (-1720, 1085), (-1790, 1100), (-1790, 1440), (-1640, 1500))]
        part('telo__hatch' + q, 'Paint', p.solid(c.rounded(P, 60, lod(3, 1, 1, 1)), -2, 6), last=2)
        n = p.at(0, 0, 1) - p.at(0, 0, 0)
        part('telo__hatchhinges' + q, 'Paint', *[tilted(p.on(z=z, y=1512 - (-1215 - z) * 0.10) + n * 8 + (0, 28, 0), p.on(z=z, y=1512 - (-1215 - z) * 0.10) + n * 8 - (0, 28, 0), 74, 10, n) for z in (-1330, -1560)],
             turned([(26, 4), (26, 16), (18, 22), (0, 22)], p.on(z=-1500, y=1190), n, 10), last=0)
    p = HIND['L']
    n = p.at(0, 0, 1) - p.at(0, 0, 0)
    part('telo__filler', 'Paint', turned([(52, -4), (52, 14), (44, 22), (0, 22)], p.on(z=-1040, y=1400), n, 14), last=1)
    m = ENGINE.uv((0, 1500, -1690))
    P = [(m[0] + x, m[1] + y) for x, y in ((-262, -330), (262, -330), (330, 330), (-330, 330))]
    P = [ENGINE.uv(ENGINE.on(x=x, z=z)) for x, z in ((-250, -1990), (250, -1990), (430, -1230), (-430, -1230))]
    part('telo__cover', 'Paint', ENGINE.solid(c.rounded(P, 30, lod(2, 1, 1, 1)), -2, 7), last=2)
    part('telo__coverhinges', 'Paint', *[box(x - 45, x + 45, 1648, 1664, -1262, -1206) for x in (-250, 250)],
         *[rod([ENGINE.on(x=x + d, z=-1850) + (0, h, 0) for d, h in ((-55, 2), (-50, 34), (50, 34), (55, 2))], 7, 6) for x in (-120, 120)], last=0)

    # ---- the turret's bearing on the deck
    flat = lambda P, y0, y1, r: 'extrude2d([%s],%s,%s,holes=[[%s]])' % (                                            # noqa: E731
        ','.join('(%s,%s)' % (f(z), f(-x)) for x, z in P[::-1]), f(y0), f(y1), ','.join('(%s,%s)' % (f(z), f(-x)) for x, z in circle(r)[::-1]))
    part('telo__ring', 'Paint', flat(circle(s.OPENING + 45), s.DECK - 2, s.FOOT + 1, s.OPENING), last=2)
    # the turret's floor plate, which turns with it: from its walls to the round hole
    part('vez__base', 'Inside', flat([(x * 0.99, s.TURRET + (z - s.TURRET) * 0.99) for x, z in ring], s.FOOT + 1, s.FOOT + 8, s.OPENING + 4))

    # ================= the turret
    W, foot, top = s.turret()
    F = W['front']

    def slot(x, wide, deep):
        """A slit from the rim down, for a barrel."""
        a, b = F.uv(F.on(x=x - wide / 2, y=s.RIM - deep)), F.uv(F.on(x=x + wide / 2, y=s.RIM - deep))
        return [a, b, (b[0], b[1] + deep * 3), (a[0], a[1] + deep * 3)]
    if L < 3:
        P = sorted([(0, 118, 150), (MG[0], 120, 106)])
        lo, hi = [F.uv(p) for p in F.P[:2]], [F.uv(p) for p in F.P[2:]]
        rim = sorted([tuple(x) for x in hi])
        low = sorted([tuple(x) for x in lo])
        V = rim[0][1]
        line = [low[0], low[1], rim[1]]
        cuts = []
        for x, w, d in P:
            q = slot(x, w, d)
            cuts.append(sorted([(q[0][0], q[0][1]), (q[1][0], q[1][1])]))
        for q in sorted(cuts, reverse=True):
            line += [(q[1][0], V), q[1], q[0], (q[0][0], V)]
        line.append(rim[0])
        slit = [rect(F, F.on(x=292, y=1820), 34, 120)] if L < 2 else []
        walls = [F.solid(line, -8, 0, slit)]
    else:
        walls = [F.whole(8)]
    walls += [W[k].whole(8) for k in ('R1', 'R2', 'R3', 'R4', 'rear', 'L4', 'L3', 'L2', 'L1')]
    part('vez__walls', 'Paint', *walls)
    # ports with thick lids in the rear sides, a lip under the rim
    P = [rect(W[k], np.mean(W[k].P, 0), 185, 118, 16, lod(2, 1, 1, 1)) for k in ('R3', 'L3')]
    part('vez__ports', 'Paint', *[W[k].solid(q, -1, 13) for k, q in zip(('R3', 'L3'), P)], last=2)
    middle = lambda k: np.mean(W[k].P, 0)                                   # noqa: E731
    part('vez__porthinges', 'Paint', *[W[k].solid(rect(W[k], middle(k) + (0, 66, 0), 70, 22), 4, 24) for k in ('R3', 'L3')],
         *[turned([(9, 0), (9, 16), (5, 20), (0, 20)], W[k].at(*(W[k].uv(middle(k)) + a_((u, 0)))), W[k].at(0, 0, 1) - W[k].at(0, 0, 0), 6)
           for k in ('R1', 'L1', 'R4', 'L4') for u in (-70, 70)], last=0)
    lip = [p * a_((0.965, 1, 1)) + a_((0, -6, (s.TURRET - p[2]) * 0.035)) for p in top]
    part('vez__lip', 'Inside', *[tilted(lip[i], lip[(i + 1) % 10], 30, 10, (0, 1, 0)) for i in range(9)], last=1)

    # ---- the wire screens: half the roof each, turned up on the side walls
    for k, q in BOTH:
        t = [a_(p) for p in top[:5]]
        A, B = t[1], t[2]
        along = (B - A) / np.linalg.norm(B - A)
        into = a_((-1.0, 0, 0)) - along * (a_((-1.0, 0, 0)) @ along)
        into /= np.linalg.norm(into)
        th = np.radians(HINGE)
        turn = lambda x, z: (lambda w: (A + along * (w @ along) + (into * np.cos(th) + a_((0, 1.0, 0)) * np.sin(th)) * (w @ into) + (18, 16, 0)) * (k, 1, 1))(  # noqa: E731,B023
            a_((x, s.RIM, z)) - A)
        O = [(534, 167), (554, -254), (468, -625), (240, -800), (28, -800), (28, -300), (150, -120), (150, 318), (338, 318)]
        S = Plate([turn(*p) for p in O], turn(300, -200) + a_((k * 500, 0, 0)))
        flat = [S.uv(p) for p in S.P]
        edge = []
        for i in range(len(flat)):
            edge.append(tilted(S.P[i], S.P[(i + 1) % len(flat)], 24, 6, S.at(0, 0, 1) - S.at(0, 0, 0)))
        mid = [(S.at(*S.uv(turn(28, -300)), 0), S.at(*S.uv(turn(545, -100)), 0))]
        edge += [tilted(p, r, 18, 6, S.at(0, 0, 1) - S.at(0, 0, 0)) for p, r in mid]
        part('sito0%d__frame' % (1 if k > 0 else 0), 'Paint', *edge)
        wires, U = [], np.array(flat)
        step = lod(46, 92, 0, 0)
        for ax in (0, 1) if step else ():
            x = U[:, ax].min() + step * 0.6
            while x < U[:, ax].max() - 8:
                hits = []
                for i in range(len(U)):
                    p, r = U[i], U[(i + 1) % len(U)]
                    if (p[ax] - x) * (r[ax] - x) < 0:
                        hits.append(p[1 - ax] + (r[1 - ax] - p[1 - ax]) * (x - p[ax]) / (r[ax] - p[ax]))
                hits.sort()
                for y0, y1 in zip(hits[::2], hits[1::2]):
                    e = lod(1.9, 3.2, 0, 0)
                    q4 = [(x - e, y0), (x + e, y0), (x + e, y1), (x - e, y1)]
                    wires.append(S.solid([p if ax == 0 else p[::-1] for p in q4], -1.5 + ax, 0.5 + ax))
                x += step
        if wires:
            part('sito0%d__wire' % (1 if k > 0 else 0), 'Paint', *wires, last=1)

    # ---- what turns with the turret inside: the pillar with the guns' fork, two seats, hand wheels
    x, y, z = GUN
    part('lafeta__pillar', 'Mount', turned([(150, 0), (150, 14), (70, 40), (58, 700), (74, 720), (74, 800), (0, 800)], (0, 512, -200), (0, 1, 0), 14))
    part('lafeta__fork', 'Mount', box(-92, 92, 1300, 1338, -290, -110),
         *['side([(%s),(%s),(%s),(%s),(%s)],%s,%s)' % (
             '-270,1330', '-110,1330', '%s,%s' % (f(z + 55), f(y + 20)), '%s,%s' % (f(z), f(y + 48)), '%s,%s' % (f(z - 55), f(y + 20)), *(f(v) for v in sorted((-sx * 78, -sx * 92)))) for sx in (1, -1)], last=2)
    part('lafeta__arc', 'Mount', 'pipe(150,122,14) | cut(box(600,600,60,at=(260,0,0))) | rot(90,0,0) | move(%s,%s,%s)' % (f(z), f(-104), f(y)), last=1)
    # the elevating wheel for the right hand, the traversing one for the left; the footboard's firing pedals
    wheel = lambda at, to, r: [turned([(r - 8, -7), (r + 7, -7), (r + 7, 7), (r - 8, 7), (r - 8, -7)], at, to, 16), turned([(18, -14), (18, 14), (0, 14)], at, to, 8)]     # noqa: E731
    h1, h2 = a_((330.0, 1500, -80)), a_((195.0, 1455, -50))
    part('lafeta__wheels', 'Mount', *wheel(h1, (0.25, 0.35, -0.9), 82), *wheel(h2, (0, 0.3, -0.95), 74),
         *[tilted(h + a_((np.cos(t) * r, np.sin(t) * r * 0.94, np.sin(t) * r * 0.33)), h - a_((np.cos(t) * r, np.sin(t) * r * 0.94, np.sin(t) * r * 0.33)), 12, 6, (0, 0.3, -0.95))
           for h, r in ((h1, 78), (h2, 70)) for t in (0.5, 2.1)], last=1)
    part('lafeta__gearbox', 'Mount', box(60, 372, 1420, 1540, -48, 60), rod([(90, 1480, -20), (90, 1700, -80)], 16, 8), box(140, 380, 1000, 1016, 60, 330), last=1)
    for k, n in ((1, 'gunner'), (-1, 'loader')):
        X = 335 * k
        part('lafeta__%sseat' % n, 'Leather', turned([(0, 0), (150, 0), (172, 16), (170, 44), (120, 52), (0, 44)], (X, 1072, -545), (0, 1, 0), 14))
        P = c.rounded([(-170, 0), (170, 0), (150, 210), (-150, 210)], 50, lod(3, 1, 1, 0))
        part('lafeta__%sback' % n, 'Leather', 'extrude2d([%s],-22,22) | rot(90,0,-90) | rot(0,-12,0) | move(%s,%s,%s)' % (
            ','.join('(%s,%s)' % (f(u), f(v)) for u, v in P), f(-767), f(-X), f(1230)))
        part('lafeta__%sarm' % n, 'Mount', rod([(0, 900, -200), (X * 0.55, 900, -430), (X, 960, -545), (X, 1074, -545)], 21, 8), rod([(X, 1060, -585), (X, 1090, -725), (X, 1290, -763)], 12, 6), last=2)

    # ================= the cannon
    g = lambda *p: [(r, l) for r, l in p]                                  # noqa: E731
    AX = (0, 0, 1)
    part('BARREL02_00__barrel', 'Steel', turned(g((0, 190), (39, 190), (39, 262), (31, 300), (29, 640), (24, 700), (20.5, 1370), (24, 1376), (24, 1400), (27, 1420), (35, 1518), (35, 1540), (12, 1540), (10, 1500), (0, 1500)),
                                                (x, y, z), AX, 14), last=2)
    part('BARREL02_00__barrel', 'Steel', turned(g((0, 190), (30, 190), (24, 1540), (0, 1540)), (x, y, z), AX, 12), first=3)
    part('BARREL02_00__receiver', 'Steel', 'box(690,104,118,at=%s)' % pt((x, y - 6, z - 145)) + ' | bevel(outer_rim,14)' if L == 0 else box(x - 52, x + 52, y - 65, y + 53, z - 490, z + 200))
    part('BARREL02_00__cover', 'Steel', box(x - 44, x + 44, y + 50, y + 74, z - 380, z + 60), box(x - 60, x + 60, y - 40, y + 26, z - 90, z + 30),
         box(x + 50, x + 68, y - 14, y + 8, z - 330, z - 40), turned([(15, 0), (15, 46), (0, 52)], (x + 60, y - 4, z - 70), (1, 0, 0), 8), turned([(33, 0), (33, 34), (24, 50), (0, 50)], (x, y, z - 485), (0, 0, -1), 10), last=1)
    # the cradle under it with the buffer, the plate that closes the slit, the sight
    part('kolibka__cradle', 'Mount', box(-60, 60, y - 104, y - 66, z - 380, z + 330), turned([(23, 0), (23, 250), (15, 258), (15, 300)], (0, y - 88, z + 230), AX, 10),
         *[turned([(26, 0), (26, 34)], (sx * 58, y, z), (sx, 0, 0), 10) for sx in (1, -1)], *[box(*sorted((sx * 60, sx * 74)), y - 100, y + 24, z - 60, z + 60) for sx in (1, -1)], last=2)
    zs = 262.0
    P = [(-74, -150), (74, -150), (74, 96), (52, 124), (-52, 124), (-74, 96)]
    H = c.rounded([(-46, -46), (46, -46), (46, 46), (-46, 46)], 30, lod(3, 1, 1, 0))
    part('kolibka__shield', 'Paint', 'yz([%s],%s,%s) | cut(yz([%s],%s,%s))' % (
        ','.join('(%s,%s)' % (f(-u), f(y + v)) for u, v in P), f(z + zs), f(z + zs + 8), ','.join('(%s,%s)' % (f(-u), f(y + v)) for u, v in H), f(z + zs - 40), f(z + zs + 40)), last=2)
    part('kolibka__shieldarms', 'Mount', *[box(*sorted((sx * 62, sx * 70)), y - 96, y - 60, z + 50, z + zs + 2) for sx in (1, -1)], last=1)
    # the ammunition: a curved box of ten rounds from the left
    arc = [(-52, y + 6), (-105, y + 3), (-148, y - 5), (-184, y - 14)] if L < 2 else [(-52, y + 6), (-184, y - 14)]
    part('magazin__box', 'Steel', 'sweep(rect2d(%s,%s),%s,up=(1,0,0))' % (f(190), f(56), pts([(u, v, z - 80) for u, v in arc])))
    # the sight on its arm to the right: a telescope, and the ring for aircraft
    e = a_((168.0, y + 150, z - 60))
    part('kolibka__sight', 'Steel', turned([(0, -150), (27, -150), (27, -118), (17, -104), (17, 40), (24, 56), (24, 128), (20, 128), (0, 122)], e + (74, -92, 0), AX, 10),
         rod([(64, y + 10, z - 20), (150, y + 20, z - 30), (242, y + 48, z - 50)], 12, 6), last=1)
    part('kolibka__ring', 'Steel', *[turned([(r - 2, -1.5), (r + 2, -1.5), (r + 2, 1.5), (r - 2, 1.5), (r - 2, -1.5)], e + (0, 0, 190), AX, 18, exactly=18 if r > 40 else 12) for r in (64, 30)],
         *[tilted(e + (0, 0, 190) + a_((np.cos(t), np.sin(t), 0)) * 64, e + (0, 0, 190) - a_((np.cos(t), np.sin(t), 0)) * 64, 3, 3, AX) for t in (0, np.pi / 2)],
         rod([e + (74, -80, 100), e + (20, -78, 188), e + (0, -64, 190)], 5, 5), last=0)
    # the bag that catches the cases, the machine gun's cradle beside it
    part('kolibka__bag', 'Canvas', 'box(230,96,190,at=%s)' % pt((0, y - 200, z - 170)) + (' | bevel(all,18)' if L == 0 else ''), last=2)
    mx, my, mz = MG
    part('kozlik__cradle', 'Mount', box(mx - 30, mx + 30, my - 92, my - 72, mz - 210, mz + 140), box(mx - 34, mx - 26, my - 90, my - 20, mz - 30, mz + 50), box(mx + 26, mx + 34, my - 90, my - 20, mz - 30, mz + 50),
         box(mx - 12, mx + 12, my - 72, my - 40, mz + 90, mz + 128), last=2)
    # (near by it is our MG 34 of the Lafette: tools/build_sdkfz222.py)
    part('BARREL01_00__gun', 'Steel', turned([(0, -30), (22, -30), (22, 500), (14, 600), (0, 600)], MG, AX, 8), box(mx - 26, mx + 26, my - 32, my + 34, mz - 430, mz - 20),
         box(mx - 12, mx + 12, my - 130, my - 30, mz - 330, mz - 290), first=2)
    part('kozlik__belt', 'Mount', box(mx - 165, mx - 60, my - 150, my - 20, mz - 80, mz + 40), box(mx - 62, mx - 20, my - 20, my + 10, mz - 50, mz + 20), last=2)
    part('lafeta__mgpost', 'Mount', rod([(-84, 1600, -190), (mx, 1640, mz - 55), (mx, my - 92, mz - 20)], 20, 8), last=2)

    # ================= inside the hull
    bulk = -1040.0
    P = [(half(y_, bulk) - 14, y_) for y_ in (505, 700, 900, 1100, 1300, 1450, 1550, 1644)]
    P = P + [(-u, v) for u, v in P[::-1]]
    part('telo__bulkhead', 'Inside', 'yz([%s],%s,%s)' % (','.join('(%s,%s)' % (f(-u), f(v)) for u, v in P), f(bulk - 6), f(bulk)), last=2)
    part('telo__driverseat', 'Leather', 'box(420,410,90,at=%s)' % pt((-80, 712, 370)) + (' | bevel(all,26)' if L == 0 else ''))
    P = c.rounded([(-205, 0), (205, 0), (185, 420), (-185, 420)], 70, lod(3, 1, 1, 0))
    part('telo__driverback', 'Leather', 'extrude2d([%s],-32,32) | rot(90,0,-90) | rot(0,-12,0) | move(%s,80,%s)' % (','.join('(%s,%s)' % (f(u), f(v)) for u, v in P), f(128), f(730)))
    part('telo__seatframe', 'Dark', *[rod([(-80 + d, 512, 200), (-80 + d, 668, 200), (-80 + d, 668, 540), (-80 + d, 512, 540)], 12, 6) for d in (-160, 160)], last=1)
    part('telo__dash', 'Inside', box(-375, 95, 1215, 1365, 979, 991), last=2)
    part('telo__pedals', 'Dark', *[k for X in (-195, -105, 15) for k in (box(X - 32, X + 32, 640, 710, 1110, 1122), rod([(X, 675, 1122), (X, 560, 1230)], 8, 6))], last=1)
    part('telo__levers', 'Dark', *[k for X, z0, h in ((150, 500, 300), (205, 540, 270), (238, 500, 330)) for k in (rod([(X, 510, z0), (X, 510 + h * 0.6, z0 - 10), (X - 6, 510 + h, z0 - 70)], 8, 6),)],
         *[turned([(0, -20), (15, -14), (20, 0), (15, 14), (0, 20)], (X - 6, 520 + h, z0 - 72), (0, 1, 0), 8) for X, z0, h in ((150, 500, 300), (205, 540, 270))], box(110, 270, 505, 540, 420, 600), last=1)
    part('telo__radio', 'Dark', box(250, 520, 880, 1060, 560, 800), box(230, 540, 860, 880, 540, 820), last=1)
    part('telo__radioface', 'Steel', box(262, 508, 894, 1046, 548, 560), *[turned([(14, 0), (14, 14), (0, 16)], (X, Y, 549), (0, 0, -1), 8) for X, Y in ((300, 1010), (360, 1010), (420, 1010), (470, 930))], last=0)
    q = []
    for k, _ in BOTH:                                                       # ready ammunition along the walls
        for i in range(4):
            z0 = -930 + i * 165
            q.append(box(*sorted((k * (half(640, z0) - 160), k * (half(640, z0) - 22))), 640, 900, z0, z0 + 140))
        q.append(box(*sorted((k * 330, k * 505)), 622, 640, -950, -280))
    part('telo__ammo', 'Can', *q, last=1)
    part('telo__transmission', 'Dark', box(-120, 120, 508, 590, -1040, -420), last=1)
    # the steering wheel, about its own frame: the column along -y .. in the frame's z
    part('SWHEEL__rim', 'Dark', 'torus(190,12,segs=%d,rings=%d) | rot(0,90,0)' % (lod(26, 16, 10, 8), lod(8, 6, 4, 3)))
    part('SWHEEL__spokes', 'Dark', *[tilted((0, 0, 0), (190 * np.cos(t), 190 * np.sin(t), 0), 20, 8, (0, 0, 1)) for t in (np.pi / 2, np.pi * 7 / 6, np.pi * 11 / 6)], turned([(34, -16), (34, 10), (22, 18), (0, 18)], (0, 0, 0), (0, 0, -1), 10), last=2)
    part('SWHEEL__column', 'Dark', turned([(20, 10), (20, 420)], (0, 0, 0), (0, 0, 1), 8), last=2)

    # ================= outside: wings
    def wing(name, k, P, low):
        """A folded sheet over a wheel. P: (Z, Y, outer X); its inner edge follows the hull."""
        inner = [max(min(half(y_, z_), o - 60), 330) - 14 for z_, y_, o in P]
        rows = [[(k * i, y_, z_), (k * o, y_, z_)] for i, (z_, y_, o) in zip(inner, P)]
        e = [c.sheet(rows, 4)]
        if L < 2:                                                          # its edge turned down
            e.append(c.sheet([[(k * o, y_ + 1, z_), (k * (o - 2), y_ - low, z_)] for z_, y_, o in P], 4))
        part(name + '__wing', 'Paint', *e)
    for k, q in BOTH:
        wing('wingF' + q, k, [(1765, 1015, 950), (1673, 1077, 958), (1113, 1161, 1022), (868, 700, 1022)], 40)
        wing('wingR' + q, k, [(-715, 655, 985), (-1010, 1166, 900), (-1702, 1191, 976), (-1965, 735, 1000)], 40)
        # panels between wing and nose
        N, P4 = corner('N', k), corner('P4', k)
        P = [N + (0, -6, -30), a_((k * 930, 1068, 1650)), a_((k * 640, 880, 1640)), (N + P4) / 2 + (0, 60, -30)]
        if L < 3:
            part('wingF%s__apron' % q, 'Paint', Plate(P[:3], P[0] + (0, 0, 900)).whole(4))
            part('wingF%s__stay' % q, 'Paint', bar([(k * 1000, 690, 880), (k * 700, 640, 860), (k * 470, 590, 840)], 13), last=1)
            part('wingR%s__stay' % q, 'Paint', bar([(k * 975, 740, -1950), (k * 700, 720, -1950), (k * 500, 700, -1950)], 13), last=1)
    part('wingRR__step', 'Paint', box(780, 1010, 640, 652, -800, -600), rod([(820, 640, -690), (820, 520, -690), (985, 520, -690), (985, 640, -690)], 9, 6), last=1)
    # headlamps with blackout covers, the horn, the Notek lamp in its guard, width poles
    for k, q in BOTH:
        X = 573 * k
        part('lamp%s__case' % q, 'Paint', turned([(0, -86), (52, -74), (88, -40), (104, 0), (108, 12), (108, 30), (100, 36)], (X, 1096, 1745), AX, 16), last=2)
        part('lamp%s__cover' % q, 'Canvas' if not desert else 'Lens', turned([(103, 30), (86, 42), (40, 48), (0, 49)], (X, 1096, 1745), AX, 16))
        part('lamp%s__arm' % q, 'Paint', bar([(X, 1000, 1720), (X, 940, 1716), (X - 30 * k, 905, 1716), (k * 425, 890, 1722)], 14), last=1)
        part('wingF%s__pole' % q, 'Paint', rod([(k * 930, 1080, 1600), (k * 968, 1490, 1600)], 4, 5), last=1)
        part('wingF%s__ball' % q, 'White', turned([(0, -18), (13, -13), (18, 0), (13, 13), (0, 18)], (k * 969, 1500, 1600), (0, 1, 0), 8), last=1)
        part('wingF%s__post' % q, 'Paint', box(*sorted((k * 868, k * 912)), 1120, 1400, 1236, 1246), box(*sorted((k * 868, k * 878)), 1120, 1400, 1200, 1246), last=1)
    part('telo__horn', 'Dark', turned([(0, -34), (40, -28), (62, 0), (62, 18), (30, 24), (0, 20)], (-600, 800, 1800), AX, 12), last=1)
    part('wingFL__notek', 'Paint', turned([(0, 60), (48, 54), (72, 26), (76, 0), (40, -10), (0, -10)], (-800, 1240, 1440), (0, 1, 0), 12), rod([(-800, 1130, 1440), (-800, 1236, 1440)], 14, 6), last=1)
    G = [[(-800 + 125 * np.cos(t), 1140, 1440 + 125 * np.sin(t)), (-800 + 130 * np.cos(t), 1260, 1440 + 130 * np.sin(t)), (-800 + 60 * np.cos(t), 1350, 1440 + 60 * np.sin(t)), (-800, 1362, 1440)] for t in np.arange(6) * np.pi / 3 + 0.3]
    part('wingFL__guard', 'Paint', *[rod(P, 6, 5) for P in G], *[rod([(-800 + 128 * np.cos(t), 1225, 1440 + 128 * np.sin(t)) for t in np.linspace(0.3, 0.3 + 2 * np.pi * 0.98, 13)], 6, 5)], last=0)
    # ---- the bumper, the towing hooks, the plates
    part('bumper__tube', 'Paint', bar([(-850, 790, 2130), (-800, 752, 2195), (-620, 742, 2230), (620, 742, 2230), (800, 752, 2195), (850, 790, 2130)] if L < 2 else [(-850, 760, 2170), (850, 760, 2170)], 25))
    part('bumper__irons', 'Paint', *[tilted((k * 300, 650, 1880), (k * 300, 735, 2215), 60, 10, (0, 1, 0)) for k, _ in BOTH], last=1)
    part('telo__apron', 'Paint', Plate([(-430, 700, 1955), (430, 700, 1955), (405, 520, 1990), (-405, 520, 1990)], (0, 600, 3000)).whole(6), last=2)
    part('telo__hooks', 'Dark', *[rod([(k * 210, 640, 1980), (k * 210, 628, 2060), (k * 210, 580, 2090), (k * 210, 540, 2050), (k * 210, 560, 2010)], 13, 6) for k, _ in BOTH],
         *[rod([(k * 300, 770, -2500), (k * 300, 745, -2570), (k * 300, 700, -2590), (k * 300, 672, -2545), (k * 300, 700, -2520)], 13, 6) for k, _ in BOTH], last=1)
    n = NOSE.at(0, 0, 1) - NOSE.at(0, 0, 0)
    part('telo__plate', 'White', NOSE.solid(rect(NOSE, NOSE.on(x=0, y=835), 480, 100, 8, 1), 0, 5))
    # the rear plate, a tail lamp and the distance light, on the right and left rear wing
    P = [(610, 1010, -1828), (860, 1010, -1828), (860, 820, -1938), (610, 820, -1938)]
    part('wingRR__plate', 'White', Plate(P, (735, 1300, -2600)).solid(c.rounded([Plate(P, (735, 1300, -2600)).uv(p) for p in P], 10, 1), 5, 10))
    part('wingRR__lamp', 'Dark', turned([(32, -24), (34, 0), (34, 26), (28, 30), (0, 30)], (800, 1240, -1720), (0, 0, -1), 10), box(780, 820, 1190, 1236, -1730, -1712), last=1)
    part('wingRL__lamp', 'Dark', box(-880, -760, 1195, 1255, -1745, -1690), last=1)

    # ================= on the left: the long lockers
    prof = [(-840, 1372), (-912, 1330), (-1087, 632), (-1087, 610), (-1060, 505), (-700, 505)]
    prof = [(u, v) for u, v in prof] + [(-half(505, -200) - 60, 505)]
    e = 'yz([%s],%s,%s)' % (','.join('(%s,%s)' % (f(-u), f(v)) for u, v in prof), f(-517), f(118))
    part('box__case', 'Paint', e)
    n = a_((-0.970, 0.243, 0.0))
    face = lambda y_, z_, w=0: a_((-912 - (1330 - y_) * 175 / 698, y_, z_)) + n * w      # noqa: E731
    part('box__lids', 'Paint', *[Plate([face(y0, z0), face(y0, z1), face(y1, z1), face(y1, z0)], face(900, -200, 500)).solid(
        [Plate([face(y0, z0), face(y0, z1), face(y1, z1), face(y1, z0)], face(900, -200, 500)).uv(p) for p in (face(y0, z0), face(y0, z1), face(y1, z1), face(y1, z0))], -2, 6)
        for y0, y1, z0, z1 in ((1322, 1085, -508, 110), (1074, 650, -508, 110))], last=1)
    part('box__latches', 'Dark', *[q for z_ in (20, -200, -420) for q in (tilted(face(1130, z_, 10), face(1035, z_, 10), 24, 8, n), turned([(16, 0), (16, 14), (8, 18), (0, 18)], face(1040, z_, 6), n, 6))],
         *[box(-1100, -1084, 545, 600, z_ - 12, z_ + 12) for z_ in (-330, -60)], last=0)
    # the fire extinguisher on the rear wing's slope
    part('wingRL__bottle', 'Wood', turned([(0, 0), (46, 0), (50, 10), (50, 300), (30, 340), (18, 352), (18, 390), (0, 390)], (-930, 760, -735), (0.0, 0.855, -0.52), 12), last=2)

    # ================= on the right: the spare wheel's carrier, cans, the tool box; exhausts on both corners
    p = LOW['R']
    n = p.at(0, 0, 1) - p.at(0, 0, 0)
    m = p.on(y=1010, z=-237)
    part('telo__sparehub', 'Dark', turned([(95, 0), (95, 60), (40, 66), (40, 130), (0, 130)], m, n, 10), last=2)

    def can(name, at, turn, tall=465, wide=345, deep=160):
        """A 20 litre can: its middle, turned about y by `turn` degrees."""
        P = c.rounded([(-wide / 2, -tall / 2), (wide / 2, -tall / 2), (wide / 2, tall / 2 - 40), (wide / 2 - 70, tall / 2), (-wide / 2, tall / 2)], 34, lod(3, 1, 1, 0))
        o = ','.join('(%s,%s)' % (f(u), f(v)) for u, v in P)
        place = ' | rot(90,0,0) | rot(0,0,%s) | move%s' % (f(turn), pt(at))
        e = ['extrude2d([%s],%s,%s)%s' % (o, f(-deep / 2), f(deep / 2), (' | bevel(outer_rim,14)' if L == 0 else '') + place)]
        if L == 0:
            for v in (-1, 1):
                e += ['box(230,12,8) | rot(0,0,45) | move(-10,-20,%s)%s' % (f(v * (deep / 2 + 2)), place), 'box(230,12,8) | rot(0,0,-45) | move(-10,-20,%s)%s' % (f(v * (deep / 2 + 2)), place)]
        part(name + '__can', 'Can', *e)
        if L < 2:
            part(name + '__handles', 'Can', *['cyl(8,170,segs=6,axis="x",at=(-40,%s,%s))%s' % (f(tall / 2 + 26), f(w), place) for w in (-45, 0, 45)],
                 *['box(14,40,104,at=(%s,%s,0))%s' % (f(u), f(tall / 2 + 10), place) for u in (-125, 45)], 'cyl(26,26,segs=8,axis="y",at=(125,%s,0))%s' % (f(tall / 2 - 4), place))
    can('kanystr0', (820, 1440, -1010), 0)
    part('telo__canrack', 'Paint', box(560, 912, 1192, 1204, -1190, -830), tilted((905, 1380, -1190), (905, 1380, -830), 30, 6, (1, 0, 0)), tilted((740, 1380, -834), (910, 1380, -834), 30, 6, (0, 0, 1)),
         *[tilted((905, 1200, z_), (905, 1394, z_), 26, 6, (1, 0, 0)) for z_ in (-1180, -840)], last=1)
    part('wingRR__toolbox', 'Paint', 'box(360,190,150,at=%s)' % pt((880, 1262, -1440)), 'box(368,198,40,at=%s)' % pt((880, 1330, -1440)), last=2)
    if desert:
        can('kanystr1', (-790, 1420, -1010), 0)
        part('telo__canrackl', 'Paint', box(-900, -560, 1172, 1184, -1190, -830), tilted((-885, 1360, -1190), (-885, 1360, -830), 30, 6, (1, 0, 0)), *[tilted((-885, 1180, z_), (-885, 1374, z_), 26, 6, (1, 0, 0)) for z_ in (-1180, -840)], last=1)
        part('telo__roll', 'Canvas', turned([(0, -400), (62, -400), (78, -380), (80, 380), (64, 400), (0, 400)], (0, 1640, -1330), (1, 0, 0), 12), last=2)
        part('telo__rollstraps', 'Leather', *[turned([(79, -14), (83, -14), (83, 14), (79, 14), (79, -14)], (X, 1640, -1330), (1, 0, 0), 12) for X in (-230, 230)], last=0)
    for k, q in BOTH:
        p = HIND[q]
        nn = p.at(0, 0, 1) - p.at(0, 0, 0)
        u, v = p.uv(p.on(z=-1990, y=1225))
        part('exhaust%s__cowl' % q, 'Rust', p.solid(c.rounded([(u - 62, v - 80), (u + 62, v - 80), (u + 62, v + 80), (u - 62, v + 80)], 56, lod(4, 2, 1, 1)), -4, 78), last=2)
        down = [p.on(z=-1990 - i * 6, y=y_) + nn * 46 for i, y_ in enumerate((1215, 1080, 960))]
        part('exhaust%s__pipe' % q, 'Rust', rod(down + [down[-1] + (-k * 20, -95, 0), (k * 800, 770, -2070), (k * 800, 730, -2030)], 25, 8), last=2)
        part('exhaust%s__muffler' % q, 'Rust', turned([(0, -10), (30, -10), (78, 0), (82, 12), (82, 330), (70, 344), (24, 350), (0, 350)], (k * 800, 700, -2110), (0, 0, 1), 12), last=2)
    # tools: a spade on the left, an axe and a crowbar on the right; lifting eyes; the aerial
    p = FORE['L']
    n = p.at(0, 0, 1) - p.at(0, 0, 0)
    A, B = p.on(z=1070, y=1300) + n * 22, p.on(z=300, y=1560) + n * 22
    part('telo__spadehandle', 'Wood', rod([A, B], 16, 8), last=1)
    d = (A - B) / np.linalg.norm(A - B)
    w = np.cross(d, n)
    part('telo__spade', 'Steel', Plate([A - w * 62 - d * 20, A + w * 62 - d * 20, A + w * 66 + d * 170, A + d * 235, A - w * 66 + d * 170], A + n * 500).whole(5), turned([(0, -90), (20, -90), (20, 40), (12, 90), (0, 90)], A, d, 8), last=1)
    part('telo__clips', 'Dark', *[turned([(16, -14), (24, -14), (24, 14), (16, 14), (16, -14)], A + (B - A) * t, d, 8) for t in (0.18, 0.72)], last=0)
    p = FORE['R']
    n = p.at(0, 0, 1) - p.at(0, 0, 0)
    A, B = p.on(z=1070, y=1300) + n * 20, p.on(z=300, y=1560) + n * 20
    d = (A - B) / np.linalg.norm(A - B)
    w = np.cross(d, n)
    part('telo__axehandle', 'Wood', rod([A, B], 15, 8), last=1)
    part('telo__axe', 'Steel', Plate([A - w * 80 - d * 44, A + w * 36 - d * 26, A + w * 36 + d * 26, A - w * 88 + d * 48], A + n * 500).whole(20), last=1)
    part('telo__axeclips', 'Dark', *[turned([(15, -12), (22, -12), (22, 12), (15, 12), (15, -12)], A + (B - A) * t, d, 8) for t in (0.2, 0.85)], last=0)
    part('antena__base', 'Dark', turned([(0, 0), (46, 0), (46, 20), (30, 34), (24, 80), (13, 110), (0, 110)], (-430, 1652, -1040), (0, 1, 0), 10), last=1)
    part('antena__rod', 'Dark', rod([(-430, 1750, -1040), (-430, 3150, -1090)], lod(5, 6, 8, 11), 4))
    # under the car: springs and frame ends
    q = []
    for z_ in (s.WHEELS[2], -s.WHEELS[2]):
        for k, _ in BOTH:
            if L < 2:
                X = 470
                n_ = lod(6, 4, 0, 0) * lod(10, 6, 0, 0)
                q.append(rod([(k * (X + 58 * np.cos(t)), 560 + 300 * t / (2 * np.pi * 6), z_ - 90 * np.sign(z_) + 58 * np.sin(t)) for t in np.linspace(0, 12 * np.pi, n_ + 1)], 11, 5))
    part('telo__springs', 'Dark', *q, last=1)
    part('telo__beams', 'Dark', *[box(-330, 330, 420, 520, z_ - 130, z_ + 130) for z_ in (s.WHEELS[2], -s.WHEELS[2])], *[box(*sorted((k * 260, k * 330)), 440, 508, -1300, 1300) for k, _ in BOTH], last=2)

    # ================= about their own frames
    # the left wheel, its outside to -x
    R, H = 450.0, 105.0
    O = (-1, 0, 0)
    tyre = [(238, -78), (262, -96), (340, -H), (400, -98), (428, -82), (438, -50), (438, 50), (428, 82), (400, 98), (340, H), (262, 96), (238, 78)]
    if L == 0:
        lug = 'box(30,56,34) | rot(0,0,0) | move(0,%s,%s)'
        lugs = ['%s | rot(0,%s,0)' % (lug % (f(sx * 62), f(R - 17)), f(i * 360 / 26 + (0 if sx > 0 else 180 / 26))) for sx in (1, -1) for i in range(26)]
        part('WHEEL__tire', 'Rubber', turned(tyre + tyre[:1], (0, 0, 0), O, 30, exactly=30))
        part('WHEEL__lugs', 'Rubber', *lugs)
    else:
        q = [(238, -78), (340, -H), (425, -92), (R, -60), (R, 60), (425, 92), (340, H), (238, 78)] if L < 3 else [(238, -78), (R, -92), (R, 92), (238, 78)]
        part('WHEEL__tire', 'Rubber', turned(q + q[:1], (0, 0, 0), O, 16, exactly=lod(0, 20, 14, 10)))
    rim = [(0, 38), (66, 38), (70, 20), (112, 18), (150, 44), (196, 46), (214, 26), (226, 30), (236, 84), (252, 92), (256, 82), (240, 70), (236, 0), (226, -60), (252, -86), (238, -82)]
    if L < 2:
        part('WHEEL__rim', 'Wheel', turned(rim if L == 0 else rim[:1] + rim[2:6] + [(214, 28), (232, 84), (254, 88), (238, 40), (238, -78)], (0, 0, 0), O, 24, exactly=lod(24, 16, 0, 0)))
    else:
        part('WHEEL__rim', 'Wheel', turned([(0, 38), (200, 44), (238, 80)], (0, 0, 0), O, 14, exactly=lod(0, 0, 14, 10)))
    part('WHEEL__hub', 'Wheel', turned([(66, 30), (62, 66), (48, 76), (24, 78), (20, 90), (0, 92)], (0, 0, 0), O, 12), last=1)
    part('WHEEL__nuts', 'Wheel', *[turned([(13, 14), (13, 40), (0, 42)], (0, 95 * np.cos(t), 95 * np.sin(t)), O, 6) for t in np.arange(6) * np.pi / 3], last=0)
    part('WHEEL__drum', 'Dark', turned([(0, -96), (120, -96), (190, -80), (200, 10)], (0, 0, 0), O, 14), last=1)
    # a wishbone, 1 m long from the hull to the wheel along z
    part('ARM__arm', 'Dark', 'box(1000,46,34,at=(500,0,0))', last=2)

