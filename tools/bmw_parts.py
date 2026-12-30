"""The list of parts of the BMW R 75 (tools/bmw_source.py has the measures and explains the axes; the helpers are citroen_source.py's)."""
import numpy as np

both = (1, -1)
# Small and thin parts that build_bmw.py lays out itself: Sculta's own layout of them would take long and waste room
PLAIN = set('Box09__finsL Box09__finsR telo__slats telo__rivets GAITER__gaiter Mesh01__springs Loft08__bolts Loft09__bolts Box09__bolts'.split())


def parts(c, L, let, part):
    box, rod, sheet, f, pt, pts, seg = c.box, c.rod, c.sheet, c.f, c.pt, c.pts, c.seg
    BX, CX, FRONT, REAR, SIDE, fork, around, half, lin = c.BX, c.CX, c.FRONT, c.REAR, c.SIDE, c.fork, c.around, c.half, c.lin
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731
    X_, Y_, Z_ = a((1.0, 0, 0)), a((0, 1.0, 0)), a((0, 0, 1.0))

    def turned(P, *q, **k):
        """citroen_source's, with the profile closed: over the axis where it begins or ends there, else as a ring."""
        P = [tuple(p) for p in P]
        if P[0][0] and P[-1][0]:
            P = P + P[:1]
        elif P[0][0]:
            P = [(0, P[0][1])] + P
        elif P[-1][0]:
            P = P + [(0, P[-1][1])]
        return c.turned(P, *q, **k)

    def b(x, y, z):
        """A place on the motorcycle, x from its middle."""
        return a((BX + x, y, z), float)

    def span(x0, x1, *rest):
        return box(*sorted((x0, x1)), *rest)

    def bend(P, n, bent=60):
        """A line through the points P (k x 3), smoothed, n points of it at the near level."""
        n = max(lod(n, round(n * 0.7), round(n * 0.45), min(round(n * 0.3), 7)), 3)
        return c.even(c.spline(a(P, float), 80), n, bent)

    def tube(P, r, n=8, k=0):
        """A bent tube through P; k points of it (0: straight pieces between P)."""
        return rod(bend(P, k) if k else P, r, n)

    def band(P, wide, thick, up, closed=False):
        """A flat strip lying across `up`."""
        return 'sweep(rect2d(%s,%s),%s,%sup=(%.3f,%.3f,%.3f))' % (f(wide), f(thick), pts(P), 'closed=true,' if closed else '', up[2], -up[0], up[1])

    def loop(P, r, n):
        return 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (f(r), seg(n), pts(P))

    def circle(at, r, u, v, n):
        n = lod(n, max(round(n * 0.6), 8), 8, 6)
        return [a(at) + r * (np.cos(t) * a(u) + np.sin(t) * a(v)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]

    def ball(at, r, n=10):
        return 'sphere(%s,segs=%d,rings=%d) | move%s' % (f(r), seg(n), lod(7, 4, 3, 3), pt(at))

    def bolt(at, to, r=7, h=5):
        return turned([(0, h), (r, h), (r, -2)], at, to, 6, exactly=6)

    def closed(rows, t=1):
        return 'sheet([%s],t=%s,closed=true)' % (','.join(pts(r) for r in rows), f(t))

    def blob(S, along, around_, axis='z', cut=1.0):
        """A round body through the sections S: (place on the axis, middle x, half width, top, bottom, squareness)."""
        S = a(S, float)
        n, m = lod(along, max(round(along * 0.6), 4), max(round(along * 0.4), 4), max(round(along * 0.28), 4)), lod(around_, round(around_ * 0.65), max(round(around_ * 0.4), 6), max(round(around_ * 0.29), 6))
        s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(S[:, [0, 2, 3]], axis=0), axis=1) + 1e-6)))
        u = np.linspace(0, s[-1], n)
        q = [c.smooth(u, s, S[:, i]) if S[0, i] != S[-1, i] or np.ptp(S[:, i]) > 0 else np.full(n, S[0, i]) for i in range(6)]
        rows = []
        for z, x, w, hi, lo, e in zip(*q):
            t = np.linspace(0, 2 * np.pi, m, endpoint=False) + np.pi / m
            ct, st = np.cos(t), np.sin(t)
            y = (hi + lo) / 2 + (hi - lo) / 2 * np.sign(st) * np.abs(st) ** (2 / e)
            xs = x + w * np.sign(ct) * np.abs(ct) ** (2 / e)
            rows.append([(p, r, z) if axis == 'z' else (z, r, p) for p, r in zip(xs, y)])
        return closed(rows)

    def arch(axle, r, profile, way, n):
        """A mudguard: `profile` (across, out) carried around the wheel over the angles `way`."""
        n = lod(n, round(n * 0.6), round(n * 0.4), max(round(n * 0.3), 4))
        P = profile if L < 2 else profile[::2]
        return [[around(axle, r + h, t, x) for x, h in P] for t in np.linspace(*way, n)]

    # ================= wheels, about their own middle: outside at -x (tread blocks and spokes come from build_bmw.py)
    tyre = [(214, -38), (216, -47), (232, -53), (262, -59), (292, -58), (312, -52), (321, -40), (323, -20), (323, 0)]
    tyre = tyre if L == 0 else [(r + (13 if r > 311 else 5), x) for r, x in ([(214, -44), (246, -58), (292, -58), (318, -40), (323, 0)] if L == 1 else [(214, -44), (292, -58), (321, -30)])]
    tyre = tyre + [(r, -x) for r, x in tyre[::-1] if x or L > 1]
    tyre = [q for i, q in enumerate(tyre) if q not in tyre[:i]]
    n = lod(44, 28, 18, 12)
    part('WHEEL__tyre', 'Rubber', turned(tyre + [(210, 38), (210, -38)], (0, 0, 0), X_, n, exactly=n))
    rim = [(219, -43), (216, -47), (212, -43), (209, -34), (197, -24), (195, -12), (195, 12), (197, 24), (209, 34), (212, 43), (216, 47), (219, 43)] if L == 0 else [(217, -46), (208, -36), (195, -18), (195, 18), (208, 36), (217, 46)]
    part('WHEEL__rim', 'Paint', turned(rim + [(221, 30), (221, -30)], (0, 0, 0), X_, n, exactly=n))
    part('WHEEL__hub', 'Paint', turned([(0, -74), (13, -74), (13, -62), (24, -60), (26, -48), (47, -46), (47, -40), (30, -36), (27, -8), (60, -4), (60, 8)] if L < 2 else [(0, -74), (14, -70), (46, -46), (30, -30), (60, 0), (60, 8)], (0, 0, 0), X_, 18))
    part('WHEEL__drum', 'Paint', turned([(40, 2), (88, 4), (101, 9), (104, 14), (104, 19), (109, 20), (109, 26), (104, 27), (104, 34), (109, 35), (109, 41), (104, 42), (104, 50), (92, 52), (40, 52)] if L == 0 else
                                        [(40, 2), (98, 6), (107, 16), (107, 44), (96, 52), (40, 52)], (0, 0, 0), X_, 28))
    part('WHEEL__nut', 'Steel', turned([(0, -88), (9, -88), (9, -76), (17, -76), (17, -73)], (0, 0, 0), X_, 6, exactly=6), last=1)

    # ================= the tank (Line01), its cap (Rectangle15), the air filter in its helmet
    S = [(490, 0, 34, 800, 716, 2.2), (484, 0, 92, 842, 668, 2.4), (464, 0, 134, 868, 634, 2.7), (420, 0, 162, 886, 606, 2.9), (340, 0, 176, 890, 588, 2.9), (240, 0, 174, 874, 578, 2.8), (140, 0, 156, 838, 574, 2.6),
         (40, 0, 124, 786, 575, 2.4), (-40, 0, 88, 730, 580, 2.3), (-96, 0, 54, 684, 590, 2.2), (-122, 0, 20, 652, 608, 2.0)]
    S = [(z, BX + x, *r) for z, x, *r in S]
    part('Line01__tank', 'Paint', blob(S, 22, 28))
    slope = a((0, 0.968, -0.25))
    part('Line01__filter', 'Paint', turned([(0, 108), (32, 105), (60, 95), (82, 76), (94, 50), (99, 26), (102, 14), (112, 2), (120, -7), (119, -11), (103, -4), (84, -30), (0, -30)] if L < 2 else
                                           [(0, 108), (60, 95), (94, 50), (102, 14), (119, -11), (84, -30)], b(0, 868, 168), slope, 26))
    part('Line01__filterclip', 'Steel', *[turned([(0, 10), (8, 10), (12, 3), (12, -4)], b(s * 98, 886, 160), (s, 0.35, 0), 8) for s in both], last=0)
    part('Line01__knee', 'Rubber', *[turned([(0, 9), (34, 9), (44, 5), (48, -4)], b(s * 156, 704, 96), (s, 0.10, -0.24), 16) for s in both], last=1)
    part('Line01__badge', 'Plate', *[turned([(0, 3.5), (29, 3), (31, 1.5), (31, -4)], b(s * 174.5, 752, 350), (s, 0, 0), 20) for s in both], last=2)
    part('Line01__gate', 'Paint', sheet([[b(182, y, z) for z in (232, 300, 372)] for y in (676, 700, 716)], 5), last=1)
    part('Line01__levers', 'Steel', rod([b(168, 560, 300), b(188, 690, 322), b(196, 784, 330)], 6, 6), rod([b(166, 556, 268), b(200, 660, 262), b(216, 742, 250)], 6, 6), last=1)
    part('Line01__knobs', 'Black', ball(b(196, 794, 331), 15), ball(b(217, 752, 249), 15), last=2)
    part('Line01__rods', 'Steel', rod([b(166, 560, 298), b(134, 420, -40)], 5, 5), rod([b(164, 556, 266), b(130, 440, -80)], 5, 5), last=0)
    part('Line01__tap', 'Steel', turned([(9, 0), (9, 26), (14, 28), (14, 60), (0, 62)], b(70, 582, 60), (0, -1, 0), 8), last=0)
    part('Rectangle15__cap', 'Paint', turned([(0, 22), (30, 21), (42, 17), (47, 11), (47, 2), (52, 0), (52, -8)], b(0, 889, 352), (0, 0.998, -0.05), 20))
    part('Rectangle15__ribs', 'Paint', *[box(BX - 34, BX + 34, 908, 916, z - 4, z + 4) for z in (346,)], last=0)

    # ================= the frame (Loft04)
    r = 16
    part('Loft04__down', 'Paint', *[tube([b(s * 26, 786, 540), b(s * 62, 700, 512), b(s * 118, 470, 466), b(s * 132, 250, 424), b(s * 128, 160, 392), b(s * 120, 134, 330)], r, lod(10, 8, 6, 5), 16) for s in both])
    part('Loft04__low', 'Paint', *[tube([b(s * 120, 134, 330), b(s * 120, 134, -120), b(s * 116, 170, -360), b(s * 104, 238, -640)], r, lod(10, 8, 6, 5), 11) for s in both])
    part('Loft04__top', 'Paint', *[tube([b(s * 26, 700, 560), b(s * 60, 612, 420), b(s * 74, 566, 120), b(s * 84, 560, -120), b(s * 92, 520, -230), b(s * 104, 268, -640)], 14, lod(10, 8, 6, 5), 15) for s in both])
    part('Loft04__struts', 'Paint', *[x for s in both for x in (rod([b(s * 90, 545, -170), b(s * 118, 148, -210)], 13, 8), rod([b(s * 86, 552, -140), b(s * 80, 440, 20)], 11, 7))], last=2)
    part('Loft04__joints', 'Paint', *[x for s in both for x in (turned([(0, 14), (24, 12), (26, 0), (26, -26)], b(s * 100, 542, -186), (s, 0, 0), 12), turned([(0, 12), (28, 10), (30, 0), (30, -30)], b(s * 116, 250, -654), (s, 0, 0), 12))], last=1)
    head = lambda t: fork(t, 0, c.HEAD)                                     # noqa: E731
    part('Loft04__head', 'Paint', turned([(0, 560), (36, 560), (38, 600), (31, 606), (31, 760), (38, 766), (36, 800), (0, 800)], head(0), c.UP, 16), last=2)
    part('Loft04__gusset', 'Paint', c.cutter([(540, 786), (470, 742), (430, 620), (500, 600), (580, 690)], BX - 8, BX + 8), last=1)
    part('Loft04__crossbars', 'Paint', rod([b(-120, 134, 300), b(120, 134, 300)], 13, 7), rod([b(-118, 146, -200), b(118, 146, -200)], 13, 7), last=1)
    part('Loft04__pegbars', 'Steel', rod([b(-196, 132, -150), b(-116, 132, -146)], 12, 8), rod([b(116, 132, -146), b(196, 132, -150)], 12, 8),
         *[rod([b(s * 108, 232, -424), b(s * 150, 262, -424)], 11, 8) for s in both], last=1)
    part('Loft04__pegs', 'Rubber', *[turned([(0, 104), (17, 102), (20, 96), (20, 6), (16, 0), (0, 0)], b(s * 172, 132, -150), (s, 0, 0), 10) for s in both],
         *[turned([(0, 98), (15, 96), (18, 90), (18, 6), (14, 0), (0, 0)], b(s * 148, 262, -424), (s, 0, 0), 10) for s in both], last=2)
    part('Loft04__brake', 'Paint', rod([b(134, 150, -140), b(164, 156, -90), b(172, 172, 60)], 8, 7), box(BX + 154, BX + 192, 172, 182, 40, 92), last=1)
    part('Loft04__kick', 'Steel', rod([b(-112, 330, -146), b(-150, 332, -146), b(-160, 420, -170), b(-162, 500, -186)], 10, 8), rod([b(-162, 494, -186), b(-222, 500, -190)], 12, 8), last=1)
    part('Loft04__stand', 'Paint', tube([b(-104, 118, 10), b(-150, 92, -190), b(-150, 86, -240)], 11, 7, 5), tube([b(104, 118, 10), b(150, 92, -190), b(150, 86, -240)], 11, 7, 5), rod([b(-126, 102, -120), b(126, 102, -120)], 10, 7), last=1)
    part('Loft04__horn', 'Black', turned([(0, -44), (36, -42), (46, -30), (50, -6), (56, 0), (54, 10), (40, 14), (0, 6)], b(-86, 536, 500), (-0.35, 0, 1), 16), last=2)
    part('Loft04__coil', 'Black', turned([(0, 0), (24, 0), (24, 96), (0, 96)], b(70, 560, 404), (0, 0, 1), 10), last=0)
    part('Loft04__box', 'Black', box(BX + 62, BX + 132, 440, 528, -150, -60), last=1)
    part('Loft04__battery', 'Black', box(BX - 146, BX - 70, 208, 412, -124, -16) + (' | bevel(all,6)' if L == 0 else ''), last=2)
    part('Loft04__batterytop', 'Paint', box(BX - 150, BX - 66, 412, 422, -128, -12), band([b(-149, 200, -70), b(-149, 424, -70)], 22, 4, (-1, 0, 0)), last=1)

    # ================= the engine (Box09)
    E = [(452, 0, 40, 470, 330, 2.4), (446, 0, 82, 500, 262, 2.8), (424, 0, 100, 516, 226, 3.2), (330, 0, 108, 520, 190, 3.6), (180, 0, 112, 500, 180, 3.8), (110, 0, 114, 486, 184, 3.6), (100, 0, 60, 440, 230, 3.0)]
    part('Box09__case', 'Engine', blob([(z, BX + x, *q) for z, x, *q in E], 14, 20))
    part('Box09__sump', 'Engine', 'loft([(0,rect2d(280,186,r=20,segs=1)),(50,rect2d(300,200,r=26,segs=1)),(76,rect2d(270,170,r=26,segs=1))]) | rot(180,0,0) | move%s' % pt(b(0, 206, 262)), last=2)
    part('Box09__fins', 'Engine', *[box(BX + x - 2.5, BX + x + 2.5, 124, 150, 130, 394) for x in np.linspace(-78, 78, 9)], last=0)
    part('Box09__cover', 'Engine', turned([(0, 34), (50, 32), (62, 22), (66, 8), (72, 0), (72, -12)], b(0, 402, 442), (0, 0, 1), 20), turned([(0, 24), (30, 22), (40, 12), (44, -8)], b(0, 296, 440), (0, 0, 1), 14), last=2)
    # where the case and the gearbox are bolted together: a raised rim with its screws; cast ribs along the case's upper sides
    part('Box09__flange', 'Engine', blob([(90, BX, 104, 476, 192, 3.6), (93, BX, 119, 491, 179, 3.6), (108, BX, 119, 491, 179, 3.6), (112, BX, 108, 480, 188, 3.6)], 4, 24), last=1)
    part('Box09__screws', 'Engine', *[turned([(0, 134), (6, 133), (6, 126), (11, 124), (11, 82), (0, 82)], b(x, y, 0), (0, 0, 1), 8) for x, y in ((-117, 236), (-117, 420), (-84, 482), (84, 482), (117, 420), (117, 236))], last=0)
    part('Box09__ribs', 'Engine', *[tube([b(s * (x + 1.5), y, z) for x, z in q], 4.5, 5) for s in both for y, q in ((384, ((84, 440), (103, 400), (109, 300), (111, 200), (110, 126))), (424, ((83, 440), (102.5, 400), (107.5, 300), (108.7, 200), (108, 126))), (462, ((74, 440), (97, 400), (102, 300), (99, 180), (95, 126))))], last=0)
    part('Box09__dynamo', 'Black', turned([(0, 0), (52, 2), (58, 10), (58, 176), (50, 186), (0, 186)], b(0, 548, 210), (0, 0, 1), 18), last=2)
    part('Box09__magneto', 'Black', turned([(0, 190), (22, 188), (46, 182), (50, 170), (50, 150)], b(0, 548, 232), (0, 0, 1), 16), turned([(0, 34), (18, 32), (24, 0)], b(0, 584, 168), (0, 0.7, -0.7), 10), last=1)
    part('Box09__filler', 'Engine', turned([(20, -8), (20, 20), (26, 22), (26, 34), (0, 38)], b(-72, 498, 380), (-0.5, 1, 0), 10), last=1)
    for s, z0 in ((-1, 262.0), (1, 214.0)):
        k = 'LxR'[s + 1]
        y0 = 262.0
        # the barrel with its fins, turned about the axis across
        fins = [(0, 100), (62, 100)] + [q for i in range(lod(8, 5, 0, 0)) for q in ((62, 112 + i * lod(13, 21, 0, 0)), (92, 113 + i * lod(13, 21, 0, 0)), (92, 118 + i * lod(13, 21, 0, 0)), (62, 119 + i * lod(13, 21, 0, 0)))] + [(62, 222), (0, 222)]
        fins = fins if L < 2 else [(0, 100), (86, 100), (89, 220), (0, 220)]
        part('Box09__fins' + k, 'Engine', turned(fins, b(0, y0, z0), (s, 0, 0), 16))
        foot = c.rounded([(-94, -94), (-94, 94), (94, 94), (94, -94)], 26, lod(3, 2, 1, 1))
        part('Box09__foot' + k, 'Engine', closed([[(BX + s * x, y0 + y * g, z0 + z * g) for z, y in foot] for x, g in ((96, 0.97), (114, 1.0), (117, 0.98))]), last=1)
        part('Box09__nuts' + k, 'Steel', *[bolt(b(s * 117, y0 + dy, z0 + dz), (s, 0, 0), 9, 9) for dy in (-76, 76) for dz in (-76, 76)], last=0)
        # the head: ribbed as well, then the two round rocker covers side by side with their clip
        rows = lod([(214, 0.80), (217, 0.98), (223, 1.0), (227, 0.86), (230, 1.0), (236, 1.0), (240, 0.86), (243, 1.0), (249, 1.0), (253, 0.86), (256, 0.99), (262, 0.96), (266, 0.70)],
                   [(214, 0.8), (222, 1.0), (258, 1.0), (266, 0.7)], [(214, 0.8), (222, 1.0), (262, 0.95)], [(214, 1.0), (264, 0.95)])
        o = c.rounded([(-112, -84), (-112, 84), (112, 84), (112, -84)], 56, lod(4, 2, 1, 1))
        part('Box09__head' + k, 'Engine', closed([[(BX + s * x, y0 + y * g, z0 + z * g) for z, y in o] for x, g in rows]))
        part('Box09__lids' + k, 'Engine', *[blob([(BX + s * x, z0 + d * 55, w * 1.28, y0 + h * 1.27, y0 - h * 1.27, 2.3) for x, w, h in ((256, 40, 58), (268, 43, 61), (288, 41, 58), (300, 33, 48), (307, 18, 28), (309, 2, 3))], 9, 16, 'x') for d in both])
        part('Box09__clip' + k, 'Steel', band([b(s * 262, y0 - 4, z0 - 122), b(s * 300, y0 - 4, z0 - 96), b(s * 311, y0 - 4, z0 - 40), b(s * 311, y0 - 4, z0 + 40), b(s * 300, y0 - 4, z0 + 96), b(s * 262, y0 - 4, z0 + 122)], 13, 5, (0, 1, 0)).replace('rect2d(13,5)', 'rect2d(5,13)'),
             bolt(b(s * 312, y0 - 4, z0), (s, 0, 0), 9, 10), last=1)
        part('Box09__plug' + k, 'Black', turned([(9, -10), (9, 14), (13, 16), (13, 40), (0, 44)], b(s * 236, y0 + 80, z0 + 10), (0, 1, 0), 8), tube([b(s * 236, y0 + 104, z0 + 10), b(s * 224, y0 + 160, z0 + 4), b(s * 150, 500, 240), b(s * 50, 560, 250)], 5, 5, 7), last=1)
        # carburettor and its air pipe up to the tank
        part('Box09__carb' + k, 'Engine', turned([(20, -40), (26, -38), (26, 0), (20, 4), (20, 52), (24, 54), (24, 70), (0, 74)], b(s * 172, 330, z0 - 158), (0, 1, 0), 12), rod([b(s * 196, 318, z0 - 84), b(s * 174, 334, z0 - 160)], 20, 10),
             turned([(0, 0), (24, 2), (24, 56), (18, 60), (18, 72), (0, 76)], b(s * 208, 292, z0 - 178), (0, 1, 0), 10), last=2)
        part('Box09__airL' if s < 0 else 'Box09__airR', 'Paint', tube([b(s * 172, 334, z0 - 160), b(s * 164, 340, z0 - 212), b(s * 146, 392, z0 - 238), b(s * 124, 470, 60), b(s * 104, 538, 108), b(s * 92, 590, 128)], 21, 10, 10), last=2)
        part('Box09__hose' + k, 'Black', *[turned([(24, -13), (26, -12), (26, 12), (24, 13)], b(*q), to, 12) for q, to in (((s * 118, 488, 70), (-s * 0.25, 0.86, 0.45)), ((s * 98, 562, 119), (-s * 0.2, 0.9, 0.3)))], last=0)
        # the exhaust pipe forward, down and under the engine
        part('Loft10__pipe' + k, 'Rust', tube([b(s * 230, y0 - 40, z0 + 90), b(s * 230, y0 - 66, z0 + 136), b(s * 214, y0 - 104, z0 + 152), b(s * 176, 118, z0 + 130), b(s * 150, 106, 250), b(s * 144, 106, 60)], 21, 10, 13), last=2)
        part('Loft10__ring' + k, 'Steel', turned([(27, -12), (30, -10), (30, 10), (27, 12)], b(s * 230, y0 - 44, z0 + 98), (0, -0.5, 0.85), 14), last=1)
    part('Box09__bolts', 'Steel', *[bolt(b(94 * np.cos(t), 360 + 118 * np.sin(t), 447 - 14), (0, 0, 1), 7, 6) for t in np.linspace(0.3, 2 * np.pi + 0.3, 10, endpoint=False)], last=0)
    # both pipes join under the gearbox, then up on the right to the silencer beside the rear wheel
    part('Loft10__join', 'Rust', tube([b(-144, 106, 62), b(-120, 104, -20), b(40, 100, -60), b(130, 104, -90)], 20, 8, 8), tube([b(144, 106, 64), b(146, 106, -140), b(168, 180, -300), b(166, 330, -380), b(156, 436, -432)], 22, 10, 11), last=2)
    part('Loft10__silencer', 'Rust', turned([(0, 0), (24, 2), (52, 34), (56, 60), (56, 380), (48, 420), (26, 462), (20, 480), (20, 520), (15, 520), (15, 490), (0, 488)], b(154, 446, -420), (0, 0, -1), 18))
    P = [(np.radians(t)) for t in np.linspace(-62, 150, lod(11, 7, 5, 4))]
    part('Loft10__shield', 'Paint', sheet([[b(154 + g * np.cos(t), 446 + g * np.sin(t), z) for t in P] for z, g in ((-440, 50), (-470, 68), (-800, 68), (-846, 52))], 3))
    part('Loft10__straps', 'Steel', *[loop(circle(b(154, 446, z), 59, X_, Y_, 14), 5, 4) for z in (-496, -776)], rod([b(100, 452, -780), b(84, 430, -760)], 8, 6), last=0)

    # ================= gearbox (Mesh02), final drive and shafts (Cylinder13)
    G = [(112, 0, 116, 470, 170, 3.2), (100, 0, 124, 476, 164, 3.4), (70, 0, 118, 462, 172, 3.6), (-60, 0, 104, 430, 186, 3.4), (-130, 0, 96, 408, 196, 3.0), (-152, 0, 60, 370, 226, 2.6), (-158, 0, 10, 310, 280, 2)]
    part('Mesh02__gearbox', 'Engine', blob([(z, BX + x, *q) for z, x, *q in G], 12, 18))
    part('Mesh02__cover', 'Engine', turned([(0, 22), (46, 20), (58, 10), (62, -12)], b(98, 318, -60), (1, 0, 0), 16), turned([(0, 18), (30, 16), (38, -10)], b(-98, 330, -146 + 60), (-1, 0, 0), 14), last=2)
    part('Mesh02__levers', 'Steel', rod([b(96, 420, -40), b(136, 424, -40)], 9, 7), rod([b(96, 436, -84), b(134, 442, -84)], 9, 7), rod([b(-60, 440, 10), b(-60, 486, 0)], 9, 7), last=0)
    part('Cylinder13__shaft', 'Paint', rod([b(92, 266, -140), b(96, 252, -580)], 25, 10), turned([(0, 0), (40, 4), (40, 34), (30, 44)], b(91, 270, -130), (0, 0, -1), 12), last=2)
    part('Cylinder13__drive', 'Engine', turned([(0, 60), (96, 60), (110, 68), (112, 84), (98, 96), (82, 118), (72, 136), (58, 142), (58, 170), (44, 176), (0, 176)] if L < 2 else [(0, 60), (110, 66), (108, 90), (64, 140), (50, 174), (0, 176)], b(0, REAR[1], REAR[2]), (1, 0, 0), 20))
    part('Cylinder13__bolts', 'Steel', *[bolt(b(94, REAR[1] + 102 * np.cos(t), REAR[2] + 102 * np.sin(t)), (1, 0, 0), 6, 8) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)], last=0)
    part('Cylinder13__axle', 'Steel', turned([(0, 40), (10, 40), (10, 20), (18, 20), (18, 0), (14, -40)], b(-116, REAR[1], REAR[2]), (-1, 0, 0), 8), last=1)

    # ================= rear mudguard with lamp, plate, handle and carrier (Loft08)
    guard = lambda w, d: [(-w, -d), (-w + 1, -d * 0.55), (-w * 0.90, -d * 0.20), (-w * 0.62, -4), (-w * 0.3, 3), (0, 5), (w * 0.3, 3), (w * 0.62, -4), (w * 0.90, -d * 0.20), (w - 1, -d * 0.55), (w, -d)]      # noqa: E731
    G = arch(REAR, 396, guard(84, 64), (14, 194), 28)
    part('Loft08__wing', 'Paint', sheet(G, 4))
    part('Loft08__bead', 'Paint', *[rod([g[i] for g in G], 5, 5) for i in (0, -1)], last=0)
    part('Loft08__hinge', 'Paint', rod([around(REAR, 398, 124, x) for x in (-62, 62)], 6, 6), last=0)
    part('Loft08__bolts', 'Steel', *[bolt(around(REAR, 398, t, x), around((0, 0, 0), 1, t), 6, 5) for t in (108, 112) for x in (-32, 32)], last=0)
    lamp = around(REAR, 400, 151)
    out = around((0, 0, 0), 1, 173)
    part('Loft08__lamp', 'Paint', turned([(48, -44), (46, -10), (40, 22), (36, 44), (0, 44)], lamp - out * 6, out, 16), last=2)
    part('Loft08__lamplens', 'Red', turned([(33, 36), (33, 46), (24, 51), (0, 53)], lamp - out * 6, out, 14), last=2)
    P = [(-92, 62), (-92, -20), (-56, -62), (56, -62), (92, -20), (92, 62)]
    tilt = a((0, 1, 0.10)) / np.hypot(1, 0.10)
    q = a((BX, 316.0, -1080))
    part('Loft08__plate', 'Plate', sheet([[q + tilt * y + X_ * x for x in ((-92, 92) if y > -21 else (-56, 56))] for y in (62, -20, -62)], 4))
    part('Loft08__platestay', 'Paint', band([q + a((0, 40, 30)), q + a((0, -30, 40))], 60, 6, (0, 0, -1)), last=1)
    part('Loft08__handle', 'Paint', tube([b(-98, 380, -790), b(-108, 470, -900), b(-112, 548, -1040), b(-96, 572, -1100), b(-50, 580, -1128), b(50, 580, -1128), b(96, 572, -1100), b(112, 548, -1040), b(108, 470, -900), b(98, 380, -790)], 10, 8, 22), last=2)
    part('Loft08__stays', 'Paint', *[rod([b(s * 104, 262, -668), b(s * 92, 420, -930)], 9, 6) for s in both], *[rod([b(s * 104, 280, -640), b(s * 98, 640, -600)], 10, 6) for s in both], last=1)
    part('Loft08__carrier', 'Paint', *[tube([b(s * 98, 640, -520), b(s * 104, 676, -540), b(s * 104, 690, -580), b(s * 104, 690, -860), b(s * 100, 676, -896), b(s * 60, 668, -916)], 11, 8, 9) for s in both], *[rod([b(-104, 690, z), b(104, 690, z)], 9, 7) for z in (-590, -720, -860)],
         rod([b(-62, 668, -915), b(62, 668, -915)], 11, 8), last=2)

    # ================= saddles: a shell shaped like a pear, its rim turned down
    def saddle(front, long_, y, wide):
        P = c.even(c.spline(a([(0, 0), (12, 0.012), (24, 0.05), (32, 0.13), (42, 0.26), (66, 0.42), (106, 0.58), (138, 0.72), (150, 0.84), (134, 0.95), (90, 0.99), (0, 1.0)], float), 60), lod(17, 11, 8, 6), 0.0)
        P = a([(x * wide / 150, front - u * long_) for x, u in P] + [(-x * wide / 150, front - u * long_) for x, u in P[-2:0:-1]])
        mid = a((0, front - long_ * 0.66))
        rows = []
        for g, h in lod(((0.03, -9), (0.40, -9), (0.72, -5), (0.90, 1), (0.975, 0), (1.0, -9), (1.0, -36), (0.975, -46)), ((0.03, -9), (0.6, -7), (0.92, 1), (1.0, -8), (0.985, -46)), ((0.03, -8), (0.92, 0), (0.99, -46)), ((0.03, -8), (0.92, 0), (0.99, -46))):
            row = []
            for x, z in P:
                u = np.clip((front - z) / long_, 0, 1)
                d = a((x, z)) - mid
                rise = 16 * (1 - u) ** 3 + 26 * np.clip((u - 0.45) / 0.55, 0, 1) ** 1.6 - 6
                row.append((BX + x * g, y + h + rise * min(g * 1.1, 1), mid[1] + d[1] * g))
            rows.append(row)
        return closed(rows, 5), [r_ for r_ in rows[-2]]
    for name, front, long_, y, w in (('Mesh01', -62.0, 392.0, 662.0, 156), ('Torus01', -508.0, 384.0, 780.0, 158)):
        e, rim = saddle(front, long_, y, w)
        part(name + '__saddle', 'Seat', e)
        rim = a(rim)
        i = [k_ for k_, p in enumerate(rim) if p[2] < front - long_ * 0.62]
        part(name + '__rivets', 'Steel', *[turned([(0, 3), (5, 2), (6, -1)], rim[k_], (np.sign(rim[k_][0] - BX) * 0.8, 0, -0.6), 4, exactly=4) for k_ in i[::1]], last=0)
        part(name + '__pan', 'Steel', sheet([[b(x, y - 24 + (6 if abs(x) < 50 else 0), z) for x in (-w * g, 0, w * g)] for z, g in ((front - 70, 0.16), (front - 170, 0.34), (front - 270, 0.80), (front - long_ * 0.95, 0.72))], 4), last=1)

    def coil(at, r, h, turns, wire):
        n_ = lod(8, 6, 5, 4)
        return rod([a(at) + a((r * np.cos(t), h * t / (2 * np.pi * turns), r * np.sin(t))) for t in np.linspace(0, 2 * np.pi * turns, turns * n_ + 1)], wire, 5)
    part('Mesh01__springs', 'Steel', *[coil(b(s * 74, 500, -352), 25, 132, 6, 5) for s in both], last=1)
    part('Mesh01__posts', 'Steel', *[turned([(26, 0), (28, 130), (24, 131)], b(s * 74, 500, -352), (0, 1, 0), 8) for s in both], first=2, last=2)
    part('Mesh01__mount', 'Steel', rod([b(-96, 498, -352), b(96, 498, -352)], 10, 7), rod([b(0, 640, -104), b(0, 604, -126), b(-40, 580, -140)], 9, 6), rod([b(0, 604, -126), b(40, 580, -140)], 9, 6), last=1)
    # the pillion's arm on the carrier, its spring lying flat, and the rider's loop to hold on to
    part('Torus01__arm', 'Paint', *[c.cutter([(-500, 690), (-470, 700), (-466, 820), (-486, 838), (-520, 800), (-560, 716)], BX + s * 26, BX + s * 34) if s > 0 else c.cutter([(-500, 690), (-470, 700), (-466, 820), (-486, 838), (-520, 800), (-560, 716)], BX - 34, BX - 26) for s in both],
         band([b(0, 700, -500), b(0, 716, -560), b(0, 736, -700), b(0, 750, -800)], 44, 10, (0, 1, 0)), last=2)
    part('Torus01__buffer', 'Rubber', turned([(0, -30), (30, -28), (34, -18), (34, 18), (30, 28), (0, 30)], b(0, 726, -484), (1, 0, 0), 14), last=1)
    part('Torus01__spring', 'Steel', turned([(0, 0), (12, 0)] + [q_ for k_ in range(9) for q_ in ((18, 6 + k_ * 14), (12, 13 + k_ * 14))] + [(12, 134), (0, 134)], b(0, 716, -586), (0, 0.10, -1), 8), last=0)
    ring = [b(74 * np.sin(t), 868 - 74 * np.cos(t), -484 - 0.10 * (868 - 74 * np.cos(t) - 800)) for t in np.linspace(0.42, 2 * np.pi - 0.42, lod(18, 12, 8, 6))]
    part('Torus01__loop', 'Black', rod(ring, 11, 8), last=2)

    # ================= the box on the left (Loft01)
    x0, x1, y0, y1, z0, z1 = BX - 248, BX - 124, 196, 606, -978, -582
    crate = lambda x0, x1, y0, y1, z0, z1, r_=7: box(x0, x1, y0, y1, z0, z1) + (' | bevel(all,%s)' % f(r_) if L == 0 else '')      # noqa: E731

    def case(name, x0, x1, y0, y1, z0, z1, out_, grip=True):
        """A steel box for ammunition or tools: body, lid with its rim, handle, two catches on the side `out_`."""
        part(name + 'body', 'Paint', crate(x0, x1, y0, y1 - 52, z0, z1))
        part(name + 'lid', 'Paint', crate(x0 - 4, x1 + 4, y1 - 54, y1, z0 - 4, z1 + 4))
        part(name + 'seam', 'Paint', box(x0 - 7, x1 + 7, y1 - 60, y1 - 50, z0 - 7, z1 + 7), last=0)
        xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
        part(name + 'grip', 'Paint', tube([(xm, y1 - 4, zm - 70), (xm, y1 + 24, zm - 62), (xm, y1 + 34, zm - 36), (xm, y1 + 34, zm + 36), (xm, y1 + 24, zm + 62), (xm, y1 - 4, zm + 70)], 8, 7, 9), last=1)
        X = x1 if out_ > 0 else x0
        part(name + 'catches', 'Steel', *[x for z in (zm - 0.30 * (z1 - z0), zm + 0.30 * (z1 - z0)) for x in (span(X + out_ * 2, X + out_ * 11, y1 - 92, y1 - 30, z - 13, z + 13), rod([(X + out_ * 12, y1 - 82, z - 12), (X + out_ * 12, y1 - 82, z + 12)], 5, 5))], last=0)
    case('Loft01__', x0, x1, y0, y1, z0, z1, -1)
    part('Loft01__rack', 'Paint', *[span(BX - 124, BX - 100, y - 11, y + 11, -930, -640) for y in (300, 520)], *[rod([b(-106, 700, z), b(-116, 640, z), b(-118, 300, z)], 8, 6) for z in (-650, -900)],
         rod([b(-104, 690, -650), b(-150, 700, -650), b(-150, 700, -900), b(-104, 690, -900)], 8, 6), last=1)

    # ================= the fork: what turns with the handlebar (SWHEEL), the lamp (Svetlo00)
    part('SWHEEL__covers', 'Paint', *[turned([(0, 838), (20, 836), (31, 828), (34, 816), (34, 600), (38, 566), (39, 470), (37, 456), (0, 456)] if L < 2 else [(0, 838), (32, 826), (34, 600), (39, 470), (0, 456)], fork(0, s * c.LEG), c.UP, 16) for s in both])
    part('SWHEEL__rings', 'Chrome', *[turned([(37, 440), (41, 442), (41, 454), (38, 456), (38, 460), (41, 462), (41, 472), (38, 474)], fork(0, s * c.LEG), c.UP, 16) for s in both], last=1)
    for t, n_ in ((548, 'low'), (786, 'high')):
        e = [(-c.LEG - 24, 16), (-c.LEG, 40), (-60, 8), (60, 8), (c.LEG, 40), (c.LEG + 24, 16), (c.LEG + 24, -20), (c.LEG - 6, -40), (46, -146), (0, -160), (-46, -146), (-c.LEG + 6, -40), (-c.LEG - 24, -20)]
        part('SWHEEL__yoke' + n_, 'Paint', 'extrude2d([%s],-11,11) | rot(0,-30,0) | move%s' % (','.join('(%s,%s)' % (f(h), f(-x)) for x, h in e[::-1]), pt(fork(t))), last=3)
    part('SWHEEL__stem', 'Steel', turned([(20, 536), (20, 830), (28, 832), (28, 846), (12, 852), (0, 854)], head(0), c.UP, 12), last=1)
    part('SWHEEL__damper', 'Black', turned([(0, 852), (8, 852), (8, 872), (30, 876), (34, 884), (30, 892), (0, 896)], head(0), c.UP, 14), last=0)
    # the ears that carry the lamp
    lens = a((BX, 884, 836))
    for s in both:
        ear = [[fork(t, s * (c.LEG - 4 + 8 * u), h + 0) for t, h, u in q_] for q_ in (((610, 20, 0), (700, 24, 0), (786, 20, 0)), ((640, 70, 1), (706, 74, 1), (772, 66, 1)), ((690, 118, 1), (716, 124, 1), (742, 118, 1)))]
        part('SWHEEL__ear' + 'LxR'[s + 1], 'Paint', sheet(ear, 7), last=2)
        part('SWHEEL__pivot' + 'LxR'[s + 1], 'Steel', turned([(0, 18), (13, 16), (15, 4), (15, -14)], fork(716, s * c.LEG, 96), (s, 0, 0), 10), last=1)
    bar = lambda s: [b(s * 0, 996, 470), b(s * 60, 996, 470), b(s * 104, 1004, 464), b(s * 150, 1028, 446), b(s * 210, 1044, 412), b(s * 290, 1040, 356), b(s * 350, 1030, 314), b(s * 412, 1018, 268)]      # noqa: E731
    P = [p for p in bar(-1)[::-1]] + bar(1)[1:]
    part('SWHEEL__bar', 'Paint', tube(P, 13, lod(12, 8, 6, 5), 34))
    A, Z = b(1 * 318, 1036, 336) - b(0, 0, 0) + b(0, 0, 0), b(414, 1018, 267)
    for s in both:
        flip = lambda p: a((2 * BX - p[0], p[1], p[2])) if s < 0 else a(p)      # noqa: E731
        g0, g1 = flip(A), flip(Z)
        way = (g1 - g0) / np.linalg.norm(g1 - g0)
        long_ = np.linalg.norm(g1 - g0)
        part('SWHEEL__grip' + 'LxR'[s + 1], 'Rubber', turned([(14, 0), (21, 1), (21, 8), (17.5, 10), (17, long_ * 0.5), (18, long_ - 4), (15, long_ + 2), (0, long_ + 3)], g0, way, 10))
        part('SWHEEL__collar' + 'LxR'[s + 1], 'Steel', turned([(14, -44), (20, -42), (20, -8), (24, -7), (24, 0), (14, 1)], g0, way, 10), last=1)
        q0 = g0 - way * 28
        part('SWHEEL__lever' + 'LxR'[s + 1], 'Steel', rod([q0 + a((0, 0, 8)), q0 + a((0, -8, 40)), g0 + a((0, -16, 62)), g0 + way * 60 + a((0, -20, 58)), g1 + a((0, -16, 52)), g1 + way * 14 + a((0, -12, 50))], 6.5, 6), last=1)
        part('SWHEEL__cable' + 'LxR'[s + 1], 'Black', tube([q0 + a((0, -6, 38)), b(s * 210, 1030, 452), b(s * 120, 985, 520), b(s * 70, 900, 560), b(s * 60, 800, 588)], 5, 5, 11),
             *([tube([q0 + a((0, 4, 30)), b(s * 190, 1058, 456), b(s * 100, 1046, 530), b(s * 62, 960, 630), b(s * 60, 900, 676)], 5, 5, 9)] if s > 0 else []), last=1)
    part('SWHEEL__clamps', 'Steel', *[x for s in both for x in (box(BX + s * 42 - 13, BX + s * 42 + 13, 968, 1014, 452, 488), bolt(b(s * 42, 1013, 459), (0, 1, 0), 6, 8), bolt(b(s * 42, 1013, 481), (0, 1, 0), 6, 8))], last=1)
    part('SWHEEL__risers', 'Paint', *[rod([b(s * 42, 976, 470), fork(790, s * 42, -118)], 13, 8) for s in both], last=3)
    B = [(-196, 6), (-190, 34), (-170, 62), (-136, 84), (-96, 95), (-40, 100), (-12, 101), (0, 101)]
    part('Svetlo00__case', 'Paint', turned([(0, -197)] + [(r_, z) for z, r_ in (B if L < 2 else B[1::2] + B[-1:])], lens, (0, 0, 1), 26))
    part('Svetlo00__ring', 'Paint', turned([(101, -12), (107, -10), (108, 4), (102, 13), (92, 14), (92, 4)], lens, (0, 0, 1), 26), last=2)
    part('Svetlo00__lens', 'Lens', turned([(0, 24), (36, 21), (66, 14), (93, 4)] if L < 3 else [(0, 20), (101, 0)], lens, (0, 0, 1), 26))
    dial = a((BX, 966.0, 716.0))
    part('Svetlo00__bezel', 'Paint', turned([(46, -30), (46, 10), (40, 14), (37, 10)], dial, (0, 0.96, -0.28), 18), last=1)
    part('Svetlo00__dial', 'Dial', turned([(0, 10), (39, 10)] + [(39, 2), (0, 2)], dial, (0, 0.96, -0.28), 18), last=1)
    part('Svetlo00__switch', 'Black', turned([(14, -8), (14, 8), (9, 12), (0, 12)], b(0, 984, 776), (0, 1, 0.08), 10), box(BX - 4, BX + 4, 990, 1004, 762, 792), last=0)

    # ================= what goes up and down with the front wheel: sliders (Tlumic), axle and guard rail (Box04), mudguard (Cylinder07); the gaiters stretch in between
    part('Tlumic__sliders', 'Paint', *[turned([(0, -40), (20, -38), (25, -26), (27, 0), (26, 30), (23, 50), (25, 150), (26, 200), (30, 202), (30, c.SLIDER), (0, c.SLIDER)] if L < 2 else [(0, -40), (25, -24), (24, 120), (29, c.SLIDER), (0, c.SLIDER)], fork(0, s * c.LEG), c.UP, 14) for s in both])
    part('Tlumic__rings', 'Chrome', *[turned([(30, 204), (33, 206), (33, 214), (30, 216)], fork(0, s * c.LEG), c.UP, 14) for s in both], last=1)
    part('Tlumic__stays', 'Paint', *[band([fork(170, s * (c.LEG - 14), 10), fork(200, s * 90, 40), around(FRONT, 372, 116, s * 82)], 30, 6, (s, 0, 0)) for s in both], *[band([fork(120, s * (c.LEG - 10), -16), around(FRONT, 366, 158, s * 80)], 22, 6, (s, 0, 0)) for s in both], last=2)
    n_ = lod(12, 7, 4, 1)
    ribs = [q_ for k_ in range(n_) for q_ in ((30, (k_ + 0.12) / n_ * 1000), (37, (k_ + 0.42) / n_ * 1000), (37, (k_ + 0.62) / n_ * 1000), (30, (k_ + 0.92) / n_ * 1000))] if L < 3 else [(34, 0), (34, 1000)]
    # (a gaiter is built as long as it is at rest, about its own upper end, along z)
    long_ = c.COVER - c.SLIDER
    part('GAITER__gaiter', 'Rubber', turned([(r_, z * long_ / 1000) for r_, z in [(0, -12), (33, -12)] + ribs + [(33, 1012), (0, 1012)]], (0, 0, 0), (0, 0, 1), 12))
    part('Box04__axle', 'Steel', turned([(0, -152), (9, -152), (9, -140), (17, -140), (17, -126), (11, -124), (11, 124), (17, 126), (17, 140), (9, 140), (9, 152), (0, 152)], FRONT, (1, 0, 0), 8), last=2)
    part('Box04__plate', 'Paint', turned([(0, 56), (100, 56), (104, 60), (100, 66), (52, 70), (40, 78), (0, 80)], FRONT, (1, 0, 0), 24), last=2)
    part('Box04__arm', 'Steel', rod([FRONT + a((80, 66, -30)), FRONT + a((92, 66, -30)), FRONT + a((92, 100, -76))], 7, 6), rod([FRONT + a((92, 98, -74)), FRONT + a((94, 260, -150)), b(76, 640, 700)], 4.5, 5), last=0)
    part('Box04__rail', 'Paint', tube([FRONT + a((124, 0, 4)), around(FRONT, 230, 40, 122), around(FRONT, 372, 45, 112), around(FRONT, 440, 50, 92), around(FRONT, 456, 53, 46), around(FRONT, 456, 53, -46), around(FRONT, 440, 50, -92), around(FRONT, 372, 45, -112), around(FRONT, 230, 40, -122), FRONT + a((-124, 0, 4))], 9, 7, 21),
         tube([FRONT + a((124, 0, -4)), around(FRONT, 250, 183, 120), around(FRONT, 396, 184, 104), around(FRONT, 408, 184, 60), around(FRONT, 408, 184, -60), around(FRONT, 396, 184, -104), around(FRONT, 250, 183, -120), FRONT + a((-124, 0, -4))], 9, 7, 15), last=2)
    G = arch(FRONT, 364, guard(80, 52), (50, 187), 24)
    part('Cylinder07__wing', 'Paint', sheet(G, 4))
    part('Cylinder07__bead', 'Paint', *[rod([g[i] for g in G], 4.5, 5) for i in (0, -1)], last=0)
    n_ = lod(11, 8, 5, 4)
    part('Cylinder07__plate', 'Plate', sheet([[around(FRONT, r_, t) for r_ in (370, 470)] for t in np.linspace(60, 104, n_)], 4))
    part('Cylinder07__platerim', 'Paint', loop([around(FRONT, 372, t) for t in np.linspace(60, 104, 9)] + [around(FRONT, 471, t) for t in np.linspace(104, 60, 9)], 5, 5), last=0)

    # ================= the sidecar (telo): two sides, a skin bent over nose and stern
    upper = {s: c.curve([(z, y) for z, y in c.STERN[:7]][::-1] + c.OPEN[s][1:] + c.NOSE[1:7]) for s in both}
    under = c.curve([(z, y) for z, y in c.STERN[7:]] + [(0, 244)] + c.NOSE[7:][::-1])
    for s in both:
        zs = sorted({-1186.0, -1183, -1176, -1160, -1130, -1060, -930, -700, -520} | {float(z) for z, _ in c.OPEN[s]} | {270.0, 400, 500, 590, 660, 710, 750, 778, 792, 800, 802} | (set() if L else {-1120.0, -800, -600, -440, -396, -348, -300, -230, 60, 116, 154, 188, 230, 330, 450, 548, 626, 688, 732, 766}))
        zs = lod(zs, zs, zs[::2] + [802.0], [-1186.0, -1110, -458, -324, -196, 92, 204, 470, 690, 802])
        zs = sorted(set(zs))
        rows = [[(CX + s * (float(half(z)) - 3), y, z) for y in (float(under(z)), float(upper[s](z)))] for z in zs]
        part('telo__side' + 'LxR'[s + 1], 'Paint', sheet(rows, 5))
        rows = [[(CX + s * (float(half(z)) - 9), y, z) for y in (250.0, float(upper[s](z)) - 3)] for z in zs if -470 < z < COWL_IN]
        part('telo__lining' + 'LxR'[s + 1], 'Inside', sheet(rows, 3), last=2)
    lip = [(-1, -16), (-0.992, -5), (-0.955, 1), (-0.5, 9), (0, 12), (0.5, 9), (0.955, 1), (0.992, -5), (1, -16)] if L == 0 else [(-1, -8), (-0.96, 1), (0, 11), (0.96, 1), (1, -8)] if L == 1 else [(-1, 0), (0, 9), (1, 0)]

    def skin(P, n, flat=1.0):
        """A sheet bent along the outline P (z, y), a little fuller in the middle."""
        P = c.even(c.spline(a(P, float), 90), lod(n, round(n * 0.6), round(n * 0.4), max(round(n * 0.3), 5)), 60)
        d = np.gradient(P, axis=0)
        out_ = np.stack((-d[:, 1], d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]
        if (out_ * (P - a((-200, 480)))).sum() < 0:
            out_ = -out_
        rows = []
        for (z, y), (oz, oy) in zip(P, out_):
            low = oy < -0.8                                # (flat underneath)
            rows.append([(CX + u * float(half(z)), y + oy * (h if not low else min(h, 1)), z + oz * (h if not low else min(h, 1))) for u, h in lip])
        return rows
    part('telo__nose', 'Paint', sheet(skin(c.NOSE, 22), 5))
    part('telo__stern', 'Paint', sheet(skin(c.STERN, 20), 5))
    part('telo__floor', 'Chassis', sheet([[(CX + u * 276, 245, z) for u in (-1, 1)] for z in (-458, c.COWL)], 5))
    part('telo__deck', 'Inside', sheet([[(CX + u * 262, y, z) for u in (-1, 1)] for z, y in ((-462, 262), (300, 262), (620, 300), (720, 420))], 4), last=2)
    part('telo__slats', 'Wood', *[box(CX - 246, CX + 246, 266, 276, z - 24, z + 24) for z in np.arange(-30, 330, 62)], *[c.cutter([(z, 278), (z + 44, 284 + (z - 340) * 0.02), (z + 44, 294), (z, 288)], CX - 240, CX + 240) for z in (350, 412)], last=0)
    part('telo__boards', 'Wood', box(CX - 246, CX + 246, 266, 276, -60, 340), first=1, last=2)
    # the edge of the opening, over the cowl and the seat's back
    top_ = lambda s: [(CX + s * (float(half(z)) - 2), y, z) for z, y in c.even(c.spline(a(c.OPEN[s], float), 80), lod(20, 12, 7, 5), 50)]      # noqa: E731
    R, Q = top_(1), top_(-1)
    part('telo__edge', 'Paint', rod(R, 11, 8), rod(Q, 11, 8), rod([Q[-1], (CX - 200, 724, c.COWL), (CX, 728, c.COWL), (CX + 200, 724, c.COWL), R[-1]], 9, 7), rod([Q[0], (CX - 200, 814, -458), (CX, 818, -458), (CX + 200, 814, -458), R[0]], 9, 7), last=2)
    part('telo__cowlback', 'Inside', sheet([[(CX + u * 268, y + h * (y > 700), c.COWL + 6 + (716 - y) * 0.16) for u, h in ((-1, -3), (-0.9, 1), (-0.5, 7), (0, 10), (0.5, 7), (0.9, 1), (1, -3))] for y in (714, 640)], 4), last=2)

    # ---- seat: cushion and back
    def pad(o, u0, u1, n, crown=0.0, soft=26.0):
        """A cushion: the closed outline o (z, y) from x = u0 to u1, its ends rounded, its middle fuller."""
        if L > 1:
            return ['side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in o), f(-u1), f(-u0))]
        o = a(o, float)
        m_ = o.mean(0)
        rows = []
        long_ = u1 - u0
        ends_ = lod(((0, 1.0), (3, 0.62), (11, 0.26), (26, 0)), ((0, 0.8), (14, 0.12)), (), ())
        at = [(e_, d_) for e_, d_ in ends_] + [(x_, 0) for x_ in np.linspace(44, long_ - 44, n)] + [(long_ - e_, d_) for e_, d_ in ends_[::-1]]
        for e_, d_ in at:
            u = 2 * e_ / long_ - 1
            g = o - m_
            l_ = np.linalg.norm(g, axis=1)[:, None]
            q_ = m_ + g * (1 - np.minimum(d_ * soft / l_, 0.9))
            q_[:, 1] += crown * (1 - u * u) * (o[:, 1] > m_[1])
            rows.append([(u0 + e_, y, z) for z, y in q_])
        mids = [m_ + (a([(z, y) for _, y, z in r_]) - m_) * 0.03 for r_ in (rows[0], rows[-1])]
        return [closed([[(u0, y, z) for z, y in mids[0]]] + rows + [[(u1, y, z) for z, y in mids[1]]])]
    o = [(-470, 372), (-474, 440), (-450, 470), (-330, 474), (-190, 482), (-96, 484), (-66, 468), (-62, 420), (-74, 372), (-260, 368)]
    part('telo__cushion', 'Seat', *pad(o if L < 2 else [(-470, 372), (-470, 472), (-70, 486), (-64, 372)], CX - 250, CX + 250, lod(8, 4, 2, 2), 8))
    o = [(-420, 480), (-440, 470), (-478, 474), (-508, 640), (-520, 780), (-512, 804), (-490, 806), (-470, 790), (-446, 660)]
    part('telo__back', 'Seat', *pad(o if L < 2 else [(-420, 480), (-480, 474), (-516, 800), (-478, 802)], CX - 256, CX + 256, lod(8, 4, 2, 2), 0, 22))
    part('telo__seatbox', 'Inside', box(CX - 256, CX + 256, 262, 372, -470, -80), last=2)
    part('telo__bulkhead', 'Inside', sheet([[(CX + u * 266, y, z) for u in (-1, 1)] for y, z in ((250, -486), (800, -540))], 4), last=2)
    # ---- the boot's lid with straps, hinges and catches; the stern lies a little proud of it
    zb = -1190.0
    part('telo__boot', 'Paint', sheet([[(CX + u * 236, y, z) for u in (-1, 0, 1)] for y, z in ((576, zb - 8), (540, zb - 13), (380, zb - 13), (340, zb - 8))], 6), last=1)
    part('telo__straps', 'Paint', *[band([(CX + s * 150, 640, -1160), (CX + s * 150, 598, zb - 2), (CX + s * 150, 540, zb - 18), (CX + s * 150, 376, zb - 18), (CX + s * 150, 318, zb - 2)], 34, 5, (0, 0, -1)) for s in both], last=1)
    part('telo__hinges', 'Steel', *[rod([(CX + s * 150 - 30, 600, zb - 8), (CX + s * 150 + 30, 600, zb - 8)], 8, 7) for s in both], *[turned([(0, 14), (10, 13), (12, 0)], (CX + s * 150, 352, zb - 16), (0, 0, -1), 8) for s in both], last=1)
    part('telo__rivets', 'Steel', *[bolt((CX + s * (float(half(z)) + 1), float(upper[s](z)) - 26, z), (s, 0, 0), 5, 3) for s in both for z in (290, 400, 520, 640, -520, -700, -880, -1060)],
         *[bolt((CX + s * (float(half(z)) + 1), float(under(z)) + 22, z), (s, 0, 0), 5, 3) for s in both for z in (-1080, -880, -680, -480, -280, -80, 120, 300, 460, 600)], last=0)
    # ---- the mount for a machine gun across the cowl
    part('telo__mountfeet', 'Paint', *[c.cutter([(236, 706), (262, 818), (286, 836), (312, 818), (356, 712)], *sorted((CX + s * 236, CX + s * 246))) for s in both], *[turned([(0, 10), (18, 8), (20, -4), (20, -16)], (CX + s * 246, 806, 286), (s, 0, 0), 10) for s in both], last=2)
    part('telo__mountbar', 'Paint', rod([(CX - 240, 806, 286), (CX + 240, 806, 286)], 24, 12), turned([(31, -40), (33, -36), (33, 36), (31, 40)], (CX, 806, 286), X_, 14), last=2)
    part('telo__post', 'Paint', turned([(0, -50), (22, -48), (22, 30), (30, 34), (30, 96), (22, 100), (19, 104), (19, 196), (24, 198), (24, 216), (0, 218)], (CX, 806, 286), (0, 1, 0.05), 12), last=2)
    part('telo__cradle', 'Steel', rod([(CX - 30, 1062, 300), (CX - 34, 1030, 298), (CX, 1016, 297), (CX + 34, 1030, 298), (CX + 30, 1062, 300)], 7, 7), last=1)
    # ---- handrail on the cowl
    part('telo__rail', 'Paint', tube([(CX + 236, 716, 262), (CX + 238, 790, 236), (CX + 236, 806, 176), (CX + 250, 790, 126), (CX + 266, 690, 124), (CX + 274, 560, 128)], 10, 8, 13), last=2)
    # ---- boxes left and right of the nose, on their racks
    case('telo__boxR', CX + 288, CX + 424, 300, 636, 322, 690, 1)
    case('telo__boxL', CX - 392, CX - 286, 396, 672, 316, 640, -1)
    for s, x_, z0, z1, y in ((1, CX + 288, 330, 682, 640), (-1, CX - 286, 324, 632, 676)):
        k = 'LxR'[s + 1]
        xi = CX + s * 226
        part('telo__rack' + k, 'Paint', span(xi, x_ - s * 2, y + 2, y + 10, z0 + 20, z0 + 60), span(xi, x_ - s * 2, y + 2, y + 10, z1 - 60, z1 - 20), span(x_ - s * 2, x_ - s * 12, y - 60, y + 26, z0, z1),
             span(CX + s * 262, x_, 420, 440, z0 + 40, z1 - 60), last=2)
        part('telo__clamp' + k, 'Paint', rod([(x_ - s * 24, y + 34, z0 + 10), (x_ - s * 24, y + 34, z1 - 10)], 13, 9), *[span(x_ - s * 6, x_ - s * 42, y + 8, y + 40, z - 9, z + 9) for z in (z0 + 40, (z0 + z1) / 2, z1 - 40)],
             rod([(x_ - s * 24, y + 46, (z0 + z1) / 2 - 46), (x_ - s * 24, y + 58, (z0 + z1) / 2), (x_ - s * 24, y + 46, (z0 + z1) / 2 + 46)], 8, 6), last=1)
    # ---- the bolt that holds the spare wheel
    lie = a((0, 0.974, -0.226))
    at = a((CX, 796.0, -872.0))
    part('telo__sparefoot', 'Paint', turned([(70, -90), (70, -56), (44, -40), (0, -40)], at, lie, 14), last=2)
    part('telo__sparebolt', 'Steel', turned([(10, 60), (10, 150), (0, 152)], at, lie, 8), rod([at + lie * 118 + a((-44, 0, 0)), at + lie * 118 + a((44, 0, 0))], 8, 7), last=1)

    # ================= the sidecar's frame (Box06) and mudguard (Loft09)
    part('Box06__tubes', 'Paint', tube([b(118, 150, 330), b(230, 190, 352), (CX - 250, 214, 372), (CX + 210, 216, 372), (CX + 300, 218, 330), (CX + 318, 224, 240), (CX + 318, 236, -300), (CX + 330, 244, -560)], 21, lod(12, 9, 7, 5), 22),
         rod([(CX - 218, 216, 366), (CX - 218, 226, -640)], 19, 8), last=2)
    part('Box06__axle', 'Paint', rod([b(170, REAR[1], -658), (CX + 370, SIDE[1], -658)], 34, 12), turned([(0, 0), (52, 0), (58, 6), (58, 30), (40, 40)], b(168, REAR[1], -658), (1, 0, 0), 14), turned([(0, 0), (96, 2), (100, 8), (96, 16), (50, 24), (40, 60)], (CX + 390, SIDE[1], -658), (-1, 0, 0), 18))
    part('Box06__struts', 'Paint', rod([b(110, 540, -186), (CX - 262, 352, -330), (CX - 262, 262, -400)], 17, 8), rod([b(112, 470, 466), (CX - 262, 268, 372)], 17, 8), last=2)
    part('Box06__joints', 'Paint', turned([(0, 24), (28, 20), (30, -20), (0, -24)], b(116, 536, -190), (1, 0, 0), 12), turned([(0, 24), (28, 20), (30, -20), (0, -24)], b(116, 466, 464), (1, 0, 0), 12), *[turned([(0, 26), (30, 24), (30, -24), (0, -26)], (CX - 262, y, z), (1, 0, 0), 12) for y, z in ((258, -404), (262, 372))], last=1)
    part('Box06__outer', 'Paint', tube([(CX + 318, 226, 130), (CX + 372, 222, 128), (CX + 440, 218, 96), (CX + 452, 216, 30), (CX + 452, 226, -170), (CX + 440, 232, -240)], 16, 8, 11), rod([(CX + 318, 228, -120), (CX + 446, 222, -40)], 14, 8), last=2)
    G = arch(SIDE, 398, guard(94, 72), (6, 192), 28)
    part('Loft09__wing', 'Paint', sheet(G, 4))
    part('Loft09__bead', 'Paint', *[rod([g[i] for g in G], 5, 5) for i in (0, -1)], last=0)
    part('Loft09__stays', 'Paint', rod([(CX + 268, 430, -660), (SIDE[0] - 60, 610, -650)], 12, 7), rod([(CX + 330, 244, -400), (SIDE[0] - 84, 400, -330)], 11, 7), rod([(CX + 268, 300, -900), (SIDE[0] - 84, 420, -960)], 11, 7), last=1)
    part('Loft09__bolts', 'Steel', *[bolt(around(SIDE, 400, t, x), around((0, 0, 0), 1, t), 6, 5) for t in (12, 186) for x in (-50, 0, 50)], last=0)
    p, to = around(SIDE, 402, 68), around((0, 0, 0), 1, 68 - 90)
    n_ = around((0, 0, 0), 1, 68)
    part('Loft09__lamp', 'Paint', turned([(30, 26), (31, 6), (29, -20), (21, -56), (8, -88), (0, -92)], p + n_ * 12, to + n_ * 0.12, 14), last=2)
    part('Loft09__glass', 'Lens', turned([(0, 33), (18, 31), (26, 25), (26, 14)], p + n_ * 12, to + n_ * 0.12, 12), last=1)
    p, to = around(SIDE, 402, 150), around((0, 0, 0), 1, 176)
    part('Loft09__tail', 'Paint', turned([(24, -30), (24, 10), (0, 10)], p, to, 12), last=2)
    part('Loft09__taillens', 'Red', turned([(20, 8), (20, 17), (0, 20)], p, to, 12), last=2)


COWL_IN = 262
