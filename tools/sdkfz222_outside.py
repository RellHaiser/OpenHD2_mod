"""What is fixed to the Sd.Kfz. 222 outside: wings, lamps, bumper, lockers, cans, exhausts, tools, springs, wheels (sdkfz222_source.py explains the axes; X right, Y up, Z ahead, mm).

The three cars differ in what they carry: `europe` a rolled camouflage net and a blanket, `africa` two cans on the nose, one more on the left and a tarpaulin, `grey` covers on lamps and spare wheel and a rope round
the bumper.
"""
import numpy as np

from sdkfz222_kit import belt, can, cloth, cone, eye, grab, hinge, nut, out_of, padlock, skin, slab, toggle, unit

a_ = np.array
BOTH = ((1, 'R'), (-1, 'L'))
AX = (0, 0, 1)
FRONT = [(1765, 1015, 950), (1673, 1077, 958), (1113, 1161, 1022), (868, 700, 1022)]       # the wings: Z, Y, outer X
REAR = [(-715, 655, 985), (-1010, 1166, 900), (-1702, 1191, 976), (-1965, 735, 1000)]
LAMP = 573.0, 1096.0, 1745.0


def outside(s, c, L, part, kind, H):
    wings(s, c, L, part, kind, H)
    lamps(s, c, L, part, kind, H)
    nose(s, c, L, part, kind, H)
    lockers(s, c, L, part, kind, H)
    stowage(s, c, L, part, kind, H)
    under(s, c, L, part)
    wheels(s, c, L, part, kind)


def helpers(s, c, L):
    B = lambda x0, x1, y0, y1, z0, z1, r=0: c.box(*sorted((x0, x1)), y0, y1, z0, z1) + (' | bevel(outer_rim,%g)' % r if r and L == 0 else '')      # noqa: E731
    return c.box, c.rod, s.turned, c.f, c.pts, (lambda *v: v[L]), B


def top_of(s, P, i, k):
    """The wing's sheet between its bends i and i + 1 as a Plate, outside up."""
    (z0, y0, o0), (z1, y1, o1) = P[i], P[i + 1]
    q = [(k * 600, y0, z0), (k * o0, y0, z0), (k * o1, y1, z1), (k * 600, y1, z1)]
    m = np.mean(q, 0)
    return s.Plate(q, m + (0, 400, 0) + (0, 0, 300 * np.sign(m[2] * (1 if abs(m[2]) > 1400 else -1))))


def wings(s, c, L, part, kind, H):
    box, rod, turned, f, pts, lod, B = helpers(s, c, L)

    def wing(name, k, P, low):
        """A folded sheet over a wheel; its inner edge follows the hull, its outer one is turned down and rolled."""
        inner = [max(min(s.half(y_, z_), o - 60), 330) - 14 for z_, y_, o in P]
        e = [c.sheet([[(k * i, y_, z_), (k * o, y_, z_)] for i, (z_, y_, o) in zip(inner, P)], 4)]
        if L < 2:
            # the turned edge is as wide everywhere: it follows the bends inwards
            Q = [(z_, y_) for z_, y_, _ in P]
            way = [unit(a_(Q[i + 1]) - Q[i]) for i in range(3)]
            mid = a_((np.mean([q[0] for q in Q]), 700.0))
            down = []
            for i, q in enumerate(Q):
                ns = []
                for w in way[max(i - 1, 0):i + 1]:
                    n = a_((-w[1], w[0]))
                    ns.append(n if n @ (mid - q) > 0 else -n)
                n = np.sum(ns, 0)
                n = n / np.linalg.norm(n) / (unit(n) @ ns[0])
                down.append(a_(q) + n * low)
            e.append(c.sheet([[(k * (o + 0.5), y_, z_), (k * (o - 1.5), d[1], d[0])] for (z_, y_, o), d in zip(P, down)], 4))
            if L == 0:
                e.append(rod([(k * (o - 3), d[1], d[0]) for (_, _, o), d in zip(P, down)], 5.5, 6))
                e.append(rod([(k * (P[-1][2] - 6), *P[-1][1::-1]), (k * (inner[-1] + 40), *P[-1][1::-1])], 5.5, 6))
                e.append(rod([(k * (P[0][2] - 6), *P[0][1::-1]), (k * (inner[0] + 40), *P[0][1::-1])], 5.5, 6))
        part(name + '__wing', 'Paint', *e)
    bolts = {}
    for k, q in BOTH:
        wing('wingF' + q, k, FRONT, 58)
        wing('wingR' + q, k, REAR, 58)
        # panels between wing and nose
        N, P4 = s.corner('N', k), s.corner('P4', k)
        P = [N + (0, -6, -30), a_((k * 930, 1068, 1650)), a_((k * 640, 880, 1640)), (N + P4) / 2 + (0, 60, -30)]
        if L < 3:
            part('wingF%s__apron' % q, 'Paint', s.Plate(P[:3], P[0] + (0, 0, 900)).whole(4))
            part('wingF%s__stay' % q, 'Paint', c.rod([(k * 1000, 690, 880), (k * 700, 640, 860), (k * 470, 590, 840)], 13, 8), last=1)
            part('wingR%s__stay' % q, 'Paint', c.rod([(k * 975, 740, -1950), (k * 700, 720, -1950), (k * 500, 700, -1950)], 13, 8), last=1)
        if L == 0:
            for name, P in (('wingF' + q, FRONT), ('wingR' + q, REAR)):
                own = bolts.setdefault(name, [])
                ribs = []
                for i in range(3):
                    T = top_of(s, P, i, k)
                    n = out_of(T)
                    (z0, y0, o0), (z1, y1, o1) = P[i], P[i + 1]
                    for t in np.linspace(0.12, 0.88, 5 if i == 1 else 3):   # along the hull and along the outer edge
                        z_, y_, o = z0 + (z1 - z0) * t, y0 + (y1 - y0) * t, o0 + (o1 - o0) * t
                        inner = max(min(s.half(y_, z_), o - 60), 330)
                        own += [cone(s, a_((k * (inner + 24), y_, z_)) + n * 2, n, 6, 5, 5)] + ([cone(s, a_((k * (o - 20), y_, z_)) + n * 2, n, 6, 5, 5)] if i == 1 else [])
                    # the strengthening strip at each bend, below
                    if i < 2:
                        zb, yb, ob = P[i + 1]
                        inner = max(min(s.half(yb, zb), ob - 60), 330)
                        ribs.append(rod([(k * (inner - 6), yb - 7, zb), (k * (ob - 6), yb - 7, zb)], 7, 5))
                    # arms that hold the sheet from the hull
                m = a_(P[1]) * 0.45 + a_(P[2]) * 0.55
                inner = max(min(s.half(m[1] - 190, m[0]), 800), 330)
                ribs += [belt(s, [(k * inner, m[1] - 190, m[0]), (k * (inner + 30), m[1] - 170, m[0]), (k * (m[2] - 60), m[1] - 12, m[0]), (k * (m[2] - 14), m[1] - 8, m[0])], 34, 7, (0, 0, 1))]
                part(name + '__ribs', 'Paint', *ribs)
        # flaps of rubber behind the wheels
        part('wingF%s__flap' % q, 'Rubber', s.hull_of([(k * x, y, z) for x in (700, 1012) for y, z in ((716, 874), (560, 822)) for z in (z, z - 7)]), last=1)
        part('wingR%s__flap' % q, 'Rubber', s.hull_of([(k * x, y, z) for x in (700, 990) for y, z in ((750, -1972), (590, -2030)) for z in (z, z - 7)]), last=1)
        if L == 0:
            bolts['wingF' + q] += [cone(s, (k * x, 700, 872), (0, 0.1, 1), 7, 6, 5) for x in (740, 820, 900, 980)]
            bolts['wingR' + q] += [cone(s, (k * x, 742, -1976), (0, 0.1, -1), 7, 6, 5) for x in (740, 820, 900, 970)]
    # the step on the right: tread plate with holes, on two arms, and a stirrup below
    n = lod(1, 1, 0, 0)
    if n:
        P = s.Plate([(780, 652, -705), (1010, 652, -705), (1010, 652, -505), (780, 652, -505)], (900, 2000, -600))
        u, v = P.uv((895, 652, -605))
        holes = [c.rounded([(u + a * 44 + x, v + b * 62 + y) for x, y in ((-13, -13), (13, -13), (13, 13), (-13, 13))], 10, 1) for a in (-1.5, -0.5, 0.5, 1.5) for b in (-1, 0, 1)] if L == 0 else []
        w = (abs(P.uv((1010, 652, -605))[0] - u), abs(P.uv((895, 652, -505))[1] - v))
        w = w if w[0] > 5 else (abs(P.uv((895, 652, -505))[0] - u), abs(P.uv((1010, 652, -605))[1] - v))
        part('wingRR__step', 'Paint', slab(s, P, u, v, 2 * w[0], 2 * w[1], -5, 0, 0, 0, '', holes), rod([(820, 646, -600), (820, 520, -600), (985, 520, -600), (985, 646, -600)], 9, 8),
             None if L else [box(780, 1010, 622, 648, -711, -705), box(780, 1010, 622, 648, -505, -499), box(1008, 1014, 622, 652, -711, -499)],
             *[belt(s, [(x, 640, -520), (x, 640, -740), (x, 700, -752)], 24, 6, (1, 0, 0)) for x in (800, 975)], last=1)
    # width poles, posts of angle iron with a foot, a mirror on the left one
    for k, q in BOTH:
        part('wingF%s__pole' % q, 'Paint', rod([(k * 930, 1080, 1600), (k * 944, 1240, 1600), (k * 968, 1490, 1600)], 4, 6), None if L else turned([(0, 0), (16, 0), (16, 12), (10, 30), (0, 34)], (k * 930, 1088, 1600), (0.06 * k, 1, 0), 10), last=1)
        part('wingF%s__ball' % q, 'White', turned([(0, -18), (9, -16), (16, -8), (18, 0), (16, 8), (9, 16), (0, 18)], (k * 969, 1500, 1600), (0, 1, 0), 12), last=1)
        part('wingF%s__post' % q, 'Paint', B(k * 868, k * 912, 1144, 1400, 1236, 1246), B(k * 868, k * 878, 1144, 1398, 1200, 1238), *([
            s.hull_of([(k * x, y, z) for x in (876, 884) for y, z in ((1154, 1160), (1154, 1290), (1230, 1204), (1230, 1240))]), B(k * 852, k * 930, 1146, 1156, 1170, 1286)] if L == 0 else []), last=1)
    o = a_((-968.0, 1352, 1190))
    part('wingFL__mirror', 'Dark', rod([(-876, 1290, 1206), (-900, 1310, 1200), (-960, 1350, 1200)], 6, 6), turned([(0, 14), (40, 12), (60, 4), (64, -2), (60, -6), (0, -6)], o, (0.18, 0, 1), 16), last=1)
    part('wingFL__mirrorglass', 'Lens', turned([(0, 9), (56, 9), (56, 3)], o, (-0.18, 0, -1), 16), last=1)
    # ---- the exhausts, one on each side
    for k, q in BOTH:
        p = H['HIND'][q]
        nn = out_of(p)
        u, v = p.uv(p.on(z=-1990, y=1225))
        cowl = c.rounded([(u - 62, v - 80), (u + 62, v - 80), (u + 62, v + 80), (u - 62, v + 80)], 56, lod(6, 2, 1, 1))
        if L == 0:                                                          # rounded on top, on a flange with bolts
            m = np.mean(cowl, 0)
            small = lambda t: [tuple(m + (a_(x) - m) * t) for x in cowl]    # noqa: E731,B023
            part('exhaust%s__cowl' % q, 'Rust', p.solid(cowl, -4, 58), p.solid(small(0.94), 56, 70), p.solid(small(0.82), 68, 79), p.solid(small(1.22), -3, 6))
            bolts.setdefault('exhaust' + q, []).extend(cone(s, p.at(u + 69 * np.cos(t), v + 90 * np.sin(t), 5), nn, 7, 7) for t in np.arange(6) * np.pi / 3 + 0.5)
        else:
            part('exhaust%s__cowl' % q, 'Rust', p.solid(cowl, -4, 78), last=2)
        down = [p.on(z=-1990 - i * 6, y=y_) + nn * 46 for i, y_ in enumerate((1215, 1080, 960))]
        line = down + [down[-1] + (-k * 20, -95, 0), a_((k * 800, 770, -2070)), a_((k * 800, 730, -2030))]
        if L == 0:                                                          # its bends are round
            for _ in range(2):
                line = [line[0]] + [x for A, C in zip(line, line[1:]) for x in (A * 0.75 + C * 0.25, A * 0.25 + C * 0.75)] + [line[-1]]
        part('exhaust%s__pipe' % q, 'Rust', rod(line, 25, 12), last=2)
        prof = [(0, -10), (30, -10), (74, -2), (80, 4), (80, 10), (84, 12), (84, 20), (80, 22), (80, 318), (84, 320), (84, 328), (80, 330), (70, 344), (27, 350), (27, 392), (22, 392), (22, 346), (0, 346)] if L == 0 else [(0, -10), (30, -10), (78, 0), (82, 12), (82, 330), (70, 344), (24, 350), (0, 350)]
        part('exhaust%s__muffler' % q, 'Rust', turned(prof, (k * 800, 700, -2110), AX, 18), last=2)
        if L == 0:
            band = lambda z_: [turned([(80, -14), (87, -14), (87, 14), (80, 14), (80, -14)], (k * 800, 700, z_), AX, 18), belt(s, [(k * 800, 782, z_), (k * 800, 830, z_ + 20), (k * 800, 880, z_ + 60)], 28, 6, AX)]      # noqa: E731,B023
            part('exhaust%s__bands' % q, 'Paint', band(-2050), band(-1850), turned([(26, -9), (32, -9), (32, 9), (26, 9), (26, -9)], (down[1] + down[2]) / 2, down[2] - down[1], 14),
                 belt(s, [(down[1] + down[2]) / 2 + nn * 0, (down[1] + down[2]) / 2 - nn * 44], 26, 6, (0, 1, 0)))
    for name, own in bolts.items():
        part(name + '__bolts', 'Paint', *own, last=0)


def lamps(s, c, L, part, kind, H):
    box, rod, turned, f, pts, lod, B = helpers(s, c, L)
    for k, q in BOTH:
        X, Y, Z = LAMP[0] * k, LAMP[1], LAMP[2]
        o = (X, Y, Z)
        case = [(0, -90), (22, -89), (52, -78), (76, -58), (92, -32), (101, -4), (103, 4), (109, 6), (111, 12), (111, 28), (107, 35), (101, 37), (100, 32)] if L == 0 else [(0, -86), (52, -74), (88, -40), (104, 0), (108, 12), (108, 30), (100, 36)]
        part('lamp%s__case' % q, 'Paint', turned(case, o, AX, 24), last=2)
        covered = kind != 'africa'
        if covered:                                                         # a cover of canvas, drawn together behind the rim
            cover = [(112, 2), (117, 6), (118, 16), (115, 32), (104, 44), (74, 53), (36, 57), (0, 58)] if L == 0 else [(112, 6), (112, 30), (104, 40), (86, 49), (40, 55), (0, 56)]
            part('lamp%s__cover' % q, 'Canvas', turned(cover, o, AX, 24))
            if L == 0:
                part('lamp%s__string' % q, 'Rope', 'sweep(circle2d(3.5,segs=5),%s,closed=true)' % pts([a_(o) + ((114 + 2.5 * np.sin(9 * t)) * np.cos(t), (114 + 2.5 * np.sin(9 * t)) * np.sin(t), 1) for t in np.arange(27) * 2 * np.pi / 27]),
                     rod([a_(o) + p for p in ((8, -114, 0), (20, -142, 8), (14, -170, 4))], 3, 4), rod([a_(o) + p for p in ((-4, -114, 0), (-16, -136, 10), (-22, -158, 2))], 3, 4))
                part('lamp%s__slit' % q, 'Paint', *[s.hull_of([a_(o) + (a * 38, d * 14 + b * 3, w) for a in (-1, 1) for b in (-1, 1) for w in (46, 62)]) for d in (-1, 1)],
                     *[s.hull_of([a_(o) + (d * 38 + b * 3, a * 17, w) for a in (-1, 1) for b in (-1, 1) for w in (46, 62)]) for d in (-1, 1)])
        else:
            part('lamp%s__cover' % q, 'Lens', turned([(103, 30), (86, 42), (62, 47), (34, 50), (0, 51)] if L == 0 else [(103, 30), (86, 42), (40, 48), (0, 49)], o, AX, 24))
        # its fork and foot, the clip on the rim, the cable
        part('lamp%s__arm' % q, 'Paint', rod([(X, 990, 1720), (X, 950, 1717), (X - 6 * k, 926, 1716), (X - 26 * k, 908, 1716), (X - 60 * k, 898, 1718), (k * 420, 890, 1722)] if L == 0 else [(X, 1000, 1720), (X, 940, 1716), (X - 30 * k, 905, 1716), (k * 425, 890, 1722)], 15, 10), last=1)
        if L == 0:
            part('lamp%s__fit' % q, 'Paint', turned([(20, -12), (26, -8), (26, 14), (18, 24), (0, 26)], (X, 984, 1721), (0, 1, 0.1), 12), turned([(0, -4), (34, -4), (34, 6), (22, 14), (0, 14)], (k * 424, 890, 1722), (k, 0.1, 0.35), 12),
                 rod([a_(o) + ((106 * np.cos(t), 106 * np.sin(t) - 0, -16)) for t in np.linspace(np.pi * 1.22, np.pi * 1.78, 7)], 9, 6), B(X - 9, X + 9, Y + 104, Y + 121, Z + 4, Z + 34, 3), rod([(X, Y + 118, Z + 8), (X, Y + 118, Z + 44)], 5, 6))
            part('lamp%s__cable' % q, 'Dark', rod([(X - 14 * k, Y - 40, Z - 74), (X - 34 * k, Y - 90, Z - 76), (X - 40 * k, Y - 150, Z - 50), (X - 70 * k, Y - 180, Z - 40), (k * 432, Y - 176, Z - 30)], 6, 6))
    # the horn, with its ribs
    o = (-600, 800, 1800)
    if L == 0:
        part('telo__horn', 'Dark', turned([(0, -40), (36, -36), (46, -22), (66, -14), (70, -6), (70, 6), (66, 14), (60, 16), (56, 10), (48, 10), (44, 17), (36, 17), (32, 10), (26, 10), (22, 19), (8, 21), (0, 21)], o, AX, 20),
             *[turned([(0, -2), (6, -2), (5, 5), (0, 6)], (o[0] + 61 * np.cos(t), o[1] + 61 * np.sin(t), o[2] + 15), AX, 6, 6) for t in np.arange(6) * np.pi / 3], belt(s, [(-600, 850, 1764), (-560, 886, 1740), (-440, 890, 1726)], 26, 6, AX))
    else:
        part('telo__horn', 'Dark', turned([(0, -34), (40, -28), (62, 0), (62, 18), (30, 24), (0, 20)], o, AX, 12), last=1)
    # the Notek lamp under its hood, in a guard of round bar
    n = [(0, 60), (30, 58), (52, 50), (70, 34), (78, 14), (79, 2), (72, -2), (70, -14), (40, -16), (0, -16)] if L == 0 else [(0, 60), (48, 54), (72, 26), (76, 0), (40, -10), (0, -10)]
    part('wingFL__notek', 'Paint', turned(n, (-800, 1246, 1440), (0, 1, 0), 18), rod([(-800, 1120, 1440), (-800, 1236, 1440)], 14, 8), None if L else [B(-846, -754, 1208, 1232, 1466, 1524, 4), turned([(0, 0), (34, 0), (34, 8), (18, 14), (0, 14)], (-800, 1112, 1440), (0, 1, 0), 12)], last=1)
    if L < 2:
        G = [[(-800 + 125 * np.cos(t), 1112, 1440 + 125 * np.sin(t)), (-800 + 134 * np.cos(t), 1200, 1440 + 134 * np.sin(t)), (-800 + 128 * np.cos(t), 1276, 1440 + 128 * np.sin(t)), (-800 + 96 * np.cos(t), 1330, 1440 + 96 * np.sin(t)), (-800 + 44 * np.cos(t), 1358, 1440 + 44 * np.sin(t))] for t in np.arange(lod(5, 4, 0, 0)) * 2 * np.pi / lod(5, 4, 1, 1) + 0.3]
        hoop = lambda r, y: 'sweep(circle2d(7,segs=%d),%s,closed=true)' % (lod(6, 4, 0, 0), pts([(-800 + r * np.cos(t), y, 1440 + r * np.sin(t)) for t in np.arange(lod(24, 10, 0, 0)) * 2 * np.pi / lod(24, 10, 1, 1)]))      # noqa: E731
        part('wingFL__guard', 'Paint', *[rod(P, 7, 6) for P in G], hoop(134, 1214), hoop(44, 1358))
    # behind: the round lamp and the number plate on the right, the distance light on the left
    P = [(729, 1100, -1776), (979, 1100, -1776), (979, 910, -1886), (729, 910, -1886)]          # (beside the exhaust's pipe, which would hide it)
    T = s.Plate(P, (854, 1390, -2600))
    part('wingRR__plate', 'White', T.solid(c.rounded([T.uv(p) for p in P], 12, lod(3, 1, 1, 1)), 5, 10))
    if L == 0:
        u, v = T.uv(np.mean(P, 0))
        part('wingRR__platefit', 'Paint', T.solid(c.rounded([T.uv(p) for p in P], 0, 0), -2, 6, more=''), *[cone(s, T.at(u + a * 100, v + b * 82, 9), out_of(T), 6, 5) for a in (-1, 1) for b in (-1, 1)], *[slab(s, T, u + a * 70, v + 128, 24, 60, -3, 7) for a in (-1, 1)])
    part('wingRR__lamp', 'Dark', turned([(32, -24), (36, -20), (38, 0), (38, 20), (35, 26), (31, 27)], (800, 1240, -1720), (0, 0, -1), 14), box(780, 820, 1190, 1236, -1730, -1712), last=1)
    part('wingRR__lampglass', 'Lamp', turned([(33, 22), (24, 30), (0, 33)], (800, 1240, -1720), (0, 0, -1), 14), last=1)
    part('wingRL__lamp', 'Dark', B(-880, -760, 1195, 1255, -1745, -1690, 5), None if L else [box(-890, -750, 1250, 1262, -1772, -1684), box(-836, -804, 1186, 1200, -1734, -1700), *[turned([(6, 0), (6, 8), (0, 10)], (x, 1225, -1690), AX, 8) for x in (-870, -770)]], last=1)
    if L == 0:
        part('wingRL__lampglass', 'Lamp', *[box(x - 9, x + 9, y - 10, y + 10, -1750, -1740) for x in (-866, -840, -800, -774) for y in (1212, 1238)])


def nose(s, c, L, part, kind, H):
    box, rod, turned, f, pts, lod, B = helpers(s, c, L)
    N = H['NOSE']
    n = out_of(N)
    line = [(-850, 790, 2130), (-838, 772, 2160), (-812, 758, 2186), (-770, 748, 2205), (-620, 742, 2230), (620, 742, 2230), (770, 748, 2205), (812, 758, 2186), (838, 772, 2160), (850, 790, 2130)]
    part('bumper__tube', 'Paint', rod(line if L == 0 else line[::3] if L == 1 else [(-850, 760, 2170), (850, 760, 2170)], 25, 12), None if L else [turned([(0, 0), (25, 0), (18, 9), (0, 12)], p, d, 12) for p, d in ((line[0], unit(a_(line[0]) - line[1])), (line[-1], unit(a_(line[-1]) - line[-2])))])
    part('bumper__irons', 'Paint', *[belt(s, [(k * 300, 650, 1880), (k * 300, 735, 2215)], 60, 10, (0, 1, 0)) for k, _ in BOTH], last=1)
    if L == 0:
        part('bumper__clamps', 'Paint', *[turned([(24, -26), (30, -26), (30, 26), (24, 26), (24, -26)], (k * 300, 742, 2230), (1, 0, 0), 14) for k, _ in BOTH], *[turned([(0, 0), (9, 0), (8, 10), (0, 10)], (k * 300 + d, 770, 2230), (0, 1, 0), 6, 6) for k, _ in BOTH for d in (-14, 14)],
             *[s.hull_of([(k * 300 + d, y, z) for d in (-4, 4) for y, z in ((640, 1950), (560, 1950), (708, 2130))]) for k, _ in BOTH])
    T = s.Plate([(-430, 700, 1955), (430, 700, 1955), (405, 520, 1990), (-405, 520, 1990)], (0, 600, 3000))
    part('telo__apron', 'Paint', T.whole(6), None if L else [nut(s, (x, y, 1955 + (700 - y) * 35 / 180), out_of(T), 7, 6) for x in np.linspace(-370, 370, 7) for y in (678, 545)], last=2)
    # hooks on plates, with shackles
    hooks, chains = [], []
    for k, _ in BOTH:
        hooks.append(rod([(k * 210, 640, 1972), (k * 210, 634, 2040), (k * 210, 606, 2082), (k * 210, 566, 2084), (k * 210, 542, 2050), (k * 210, 552, 2016)], 14, 8))
        hooks.append(rod([(k * 300, 770, -2490), (k * 300, 752, -2556), (k * 300, 712, -2590), (k * 300, 676, -2566), (k * 300, 676, -2526)], 14, 8))
        if L == 0:
            hooks += [box(k * 210 - 34, k * 210 + 34, 600, 676, 1962, 1990), turned([(0, 0), (22, 0), (22, 12), (0, 12)], (k * 300, 772, -2492), (0, 0.1, -1), 10)]
            hooks += [turned([(0, -2), (8, -2), (7, 6), (0, 6)], (k * 210 + a, y, 1989), AX, 6, 6) for a in (-24, 24) for y in (612, 664)]
            o = a_((k * 210, 548, 2050))
            chains.append(rod([o + p for p in ((-20, 8, 0), (-24, -24, 2), (-22, -56, 6), (0, -74, 8), (22, -56, 6), (24, -24, 2), (20, 8, 0))], 8, 8))
            chains.append(rod([o + (-32, 6, 0), o + (32, 6, 0)], 9, 8))
            o = a_((k * 300, 670, -2546))
            chains.append(rod([o + p for p in ((-20, 6, 0), (-24, -26, -2), (0, -72, -4), (24, -26, -2), (20, 6, 0))], 8, 8))
            chains.append(rod([o + (-32, 6, 0), o + (32, 6, 0)], 9, 8))
    part('telo__hooks', 'Dark', *hooks, last=1)
    part('telo__shackles', 'Steel', *chains, last=0)
    part('telo__plate', 'White', N.solid(s.rect(N, N.on(x=0, y=835), 480, 100, 10, lod(3, 1, 1, 1)), 0, 5))
    if L == 0:
        u, v = N.uv(N.on(x=0, y=835))
        part('telo__platefit', 'Paint', slab(s, N, u, v, 492, 112, -2, 3, 12, 3), *[cone(s, N.at(u + a * 226, v + b * 38, 4), n, 5, 4) for a in (-1, 1) for b in (-1, 1)])
    if kind == 'africa':                                                    # two cans upright on the nose, in a tray, with straps
        u, v = N.uv(N.on(x=0, y=1000))
        for i in (0, 1):
            for piece, q in can(s, L, N, u + (i - 0.5) * 226 * 0 + (i - 0.5) * 2 * 0, v, 0).items() if i == 0 else ():
                part('kanystr2__' + piece, 'Can', *q)
        tray = [slab(s, N, u, v - 236, 372, 12, 0, 172), slab(s, N, u, v - 208, 372, 60, 170, 176)] + [slab(s, N, u + a * 184, v - 208, 6, 60, 0, 172) for a in (-1, 1)]
        part('telo__nosetray', 'Paint', *tray, last=1)
        if L < 2:
            straps = []
            for b in (-96, 104):
                straps.append(belt(s, [N.at(u - 214, v + b, 4), N.at(u - 186, v + b, 26), N.at(u - 180, v + b, 160), N.at(u - 164, v + b, 172), N.at(u + 164, v + b, 172), N.at(u + 180, v + b, 160), N.at(u + 186, v + b, 26), N.at(u + 214, v + b, 4)], 30, 4, N.at(0, 1) - N.at(0, 0)))
                if L == 0:
                    straps += [N.solid(c.rounded([(u + 60 + x, v + b + y) for x, y in ((-24, -21), (24, -21), (24, 21), (-24, 21))], 5, 1), 171, 178, [[(u + 60 + x, v + b + y) for x, y in ((-16, -13), (16, -13), (16, 13), (-16, 13))]]), rod([N.at(u + 60, v + b - 18, 178), N.at(u + 60, v + b + 18, 178)], 3, 5)]
            part('telo__nosestraps', 'Leather', *straps)
    if kind == 'grey':                                                      # a rope wound round the bumper
        r = np.random.default_rng(11)
        ropes = []
        for i in range(lod(5, 4, 2, 0)):
            t0 = i * 2 * np.pi / 5 + 0.4
            y0, z0 = 742 + 43 * np.sin(t0), 2230 + 43 * np.cos(t0)
            j_ = (i + 1) % 5 * 2 * np.pi / 5 + 0.4
            y1, z1 = 742 + 43 * np.sin(j_), 2230 + 43 * np.cos(j_)
            e = 250 + 26 * (i % 3)
            P = [(-e, y0, z0)] + [(x, y0 + r.uniform(-5, 5) - 8 * (1 - (x / 270) ** 2) * (np.sin(t0) < 0), z0 + r.uniform(-4, 4)) for x in np.linspace(-e + 60, e - 60, lod(11, 3, 2, 2))] + [(e, y0, z0)]
            P += [(e + 34, (y0 + y1) / 2 - 12, (z0 + z1) / 2), (e, y1, z1)] if i < 4 and L < 2 else []
            ropes.append(rod(P, 13.5, 10))
        for x0 in (-170, 150) if L < 2 else ():                             # bound together
            m = lod(64, 40, 0, 0)
            ropes.append(rod([(x0 + 26 * t / (2 * np.pi) - 40 + 3 * np.sin(5 * t), 740 + 66 * np.sin(t), 2230 + 66 * np.cos(t)) for t in np.linspace(0, 6 * np.pi, m)], 11.5, 9))
        ropes += [rod([(204, 690, 2262), (222, 640, 2272), (216, 590, 2258), (226, 566, 2262)], 11.5, 7)] if L == 0 else []
        part('bumper__rope', 'Rope', *ropes, last=2)


def lockers(s, c, L, part, kind, H):
    """On the left: the long lockers with their lids."""
    box, rod, turned, f, pts, lod, B = helpers(s, c, L)
    half = s.half
    prof = [(-857, 1362), (-912, 1330), (-1087, 632), (-1087, 610), (-1060, 505), (-700, 505), (4 - half(505, -200), 505)]      # (its back ends in the hull's plate)
    part('box__case', 'Paint', 'yz([%s],%s,%s)' % (','.join('(%s,%s)' % (f(-u), f(v)) for u, v in prof), f(-517), f(118)))
    face = lambda y_, z_: a_((-912 - (1330 - y_) * 175 / 698, y_, z_))      # noqa: E731
    T = s.Plate([face(700, -500), face(700, 100), face(1300, 100), face(1300, -500)], (-3000, 1000, -200))
    F = s.Plate([(-1087, 612, -500), (-1087, 612, 100), (-1060, 507, 100), (-1060, 507, -500)], (-3000, 560, -200))
    lids, fit, bolts, latch, lock = [], [], [], [], []

    def lid(P, z0, z1, y0, y1, on, lip):
        a, b = P.uv(on(y0, z0)), P.uv(on(y1, z1))
        u, v, w, h = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, abs(a[0] - b[0]), abs(a[1] - b[1])
        lids.append(slab(s, P, u, v, w, h, -2, 7, 9, lod(2, 0, 0, 0)))
        if lip and L == 0:                                                  # a pressed border
            hole = c.rounded([(u + a_ * (w / 2 - 30), v + b_ * (h / 2 - 30)) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 16, 2)
            lids.append(P.solid(c.rounded([(u + a_ * (w / 2 - 21), v + b_ * (h / 2 - 21)) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 22, 2), 5, 10.5, [hole]))
    under_ = lambda y_, z_: a_((-1087 + (612 - y_) * 27 / 105, y_, z_))     # noqa: E731
    lid(T, -508, 110, 1322, 1086, face, True)
    lid(T, -508, 110, 1074, 650, face, True)
    if L < 2:
        lid(F, -508, -206, 604, 514, under_, False)
        lid(F, -194, 110, 604, 514, under_, False)
    for z in (-420, 20):
        fit += hinge(s, L, T, *T.uv(face(1326, z)), 88, 30, bolts, 'u', 6, 8) + hinge(s, L, T, *T.uv(face(648, z)), 88, 28, bolts, 'u', 6, 8)
        latch += [toggle(s, L, T, *T.uv(face(1080, z)), 8)]
    for z in (-430, -285, -115, 30):
        latch += [toggle(s, L, F, *F.uv(under_(600, z)), 6, 0.62)] if L == 0 or z in (-430, 30) else []
    u, v = T.uv(face(1080, -200))
    fit += [slab(s, T, u, v + 8, 30, 118, 5, 13, 6, lod(2, 0, 0, 0)), turned([(0, 0), (9, 0), (9, 14), (0, 14)], T.at(u, v - 26, 11), out_of(T), 8)]
    if L < 2:
        lock += padlock(s, L, T, u, v - 56, 14)
        fit.append(slab(s, T, u, v - 60, 34, 60, 2, 9))
    if L == 0:
        for z in (-512, 113):                                               # rivets along both ends
            sgn = np.sign(z)
            for y in np.linspace(660, 1310, 9):
                o = face(y, z)
                bolts.append(cone(s, (o[0] + 24, y, -517 if z < 0 else 118), (0, 0, sgn), 6, 4, 5))
        P = s.Plate([(-857, 1362, -517), (-857, 1362, 118), (-912, 1330, 118), (-912, 1330, -517)], (-1000, 2000, -200))
        bolts += [cone(s, P.at(*P.uv((-880, 1349, z))), out_of(P), 6, 4, 5) for z in np.linspace(-480, 80, 8)]
    part('box__lids', 'Paint', *lids, last=1)
    part('box__fittings', 'Paint', *fit, last=1)
    part('box__latches', 'Paint', *latch, last=1)
    part('box__lock', 'Steel', *lock, last=1)
    part('box__bolts', 'Paint', *bolts, last=0)


def stowage(s, c, L, part, kind, H):
    box, rod, turned, f, pts, lod, B = helpers(s, c, L)
    FORE, SIDE, HIND, LOW, ENGINE = (H[k] for k in ('FORE', 'SIDE', 'HIND', 'LOW', 'ENGINE'))
    # ---- on the slope of the left rear wing: the fire extinguisher in its bracket, the jack
    W = top_of(s, REAR, 0, -1)
    if W.at(0, 0, 1)[1] < W.at(0, 0, 0)[1]:
        raise ValueError('the wing is upside down')
    n = out_of(W)
    q0 = lambda x, t, w=0.0: a_((x, 655 + 511 * t, -715 - 295 * t)) + n * w                          # noqa: E731
    d = unit(q0(0, 1) - q0(0, 0))
    o = q0(-905, 0.10, 58)
    part('wingRL__bottle', 'Wood', turned([(0, 0), (42, 0), (48, 6), (50, 12), (50, 300), (46, 318), (30, 340), (18, 350), (18, 362), (0, 362)] if L == 0 else [(0, 0), (46, 0), (50, 10), (50, 300), (30, 340), (0, 352)], o, d, 18), last=2)
    if L < 2:
        q = [turned([(18, 356), (22, 358), (22, 378), (12, 384), (12, 402), (0, 402)], o, d, 12), rod([o + d * 380, o + d * 384 + (30, 0, 0), o + d * 360 + (56, 0, 0) + n * 4, o + d * 200 + (58, 0, 0)], 7, 6)]
        for h in (70, 250):
            q += [turned([(49, h - 13), (53.5, h - 13), (53.5, h + 13), (49, h + 13), (49, h - 13)], o, d, 18), s.hull_of([o + d * (h + a) + (b, 0, 0) - n * w for a in (-12, 12) for b in (-30, 30) for w in (30, 61)])]
        part('wingRL__bottlefit', 'Dark', *(q if L == 0 else q[2:]))
    J = lambda x, h, w: q0(-770, 0.06, 0) + (x, 0, 0) + d * h + n * w                                # noqa: E731
    P = lambda x0, x1, h0, h1, w0, w1: s.hull_of([J(x, h, w) for x in (x0, x1) for h in (h0, h1) for w in (w0, w1)])      # noqa: E731
    jack = [P(-20, 20, 0, 560, 22, 58), P(-52, 52, -8, 14, 6, 86)]
    if L < 2:
        jack += [P(-34, 34, 150, 290, 14, 76), P(-28, 28, 540, 596, 16, 74), s.hull_of([J(x, h, w) for x in (-24, 24) for h, w in ((14, 60), (48, 60), (30, 112), (14, 112), (20, 60))])]
    if L == 0:
        jack += [P(-17, 17, h, h + 9, 56, 65) for h in range(300, 530, 22)] + [rod([J(36, 220, 45), J(66, 220, 45)], 13, 8), rod([J(62, 220, 45), J(66, 330, 45), J(66, 338, 45)], 8, 6), turned([(0, 0), (13, 0), (15, 10), (15, 70), (10, 80), (0, 80)], J(66, 336, 45), unit((1, 0, 0)), 10),
                 s.hull_of([J(x, h, w) for x in (-40, 40) for h, w in ((596, 20), (596, 70), (620, 30), (620, 60))])] + [cone(s, J(x, h, 75), n, 6, 5) for x in (-24, 24) for h in (164, 276)]
    part('wingRL__jack', 'Steel', *jack, last=2)
    if L == 0:
        part('wingRL__jackstraps', 'Leather', *[belt(s, [J(x, h, w) for x, w in ((-62, 3), (-40, 40), (-30, 78 if h < 300 else 68), (30, 78 if h < 300 else 68), (40, 40), (62, 3))], 26, 4, d) for h in (110, 470)])

    # ================= on the right: the spare wheel's carrier, cans, the tool box
    p = LOW['R']
    n = out_of(p)
    m = p.on(y=1010, z=-237)
    part('telo__sparehub', 'Dark', turned([(150, 0), (150, 12), (100, 16), (92, 60), (40, 66), (40, 130), (0, 130)] if L == 0 else [(95, 0), (95, 60), (40, 66), (40, 130), (0, 130)], m, n, 16), None if L else [cone(s, m + n * 11 + p.at(130 * np.cos(t), 130 * np.sin(t)) - p.at(0, 0), n, 9, 8) for t in np.arange(8) * np.pi / 4], last=2)

    def rack(name, k, at):
        """A can upright on a shelf beside the engine, in a frame of flat iron, held by a strap."""
        x, y, z = at
        T = s.Plate([(x - 100, y, z + 81), (x + 100, y, z + 81), (x, y + 200, z + 81)], (x, y, z + 900))
        for piece, q in can(s, L, T, *(T.uv((x, y, z + 81)))).items():
            part(name + '__' + piece, 'Can', *[e for e in q])
        low = y - 224
        a, b = sorted((k * (s.half(low, z) - 40), x + k * 196))
        out = b if k > 0 else a
        fit = [box(a, b, low - 12, low, z - 14, z + 262)]
        for h in (low + 46, low + 190):
            fit.append(belt(s, [(x - k * 150, h, z + 252), (out, h, z + 252), (out, h, z - 12), (x - k * 150, h, z - 12)], 30, 6, (0, 1, 0)))
        fit += [belt(s, [(out + k * 1, low - 6, z_), (out + k * 1, low + 206, z_)], 26, 6, (k, 0, 0)) for z_ in (z + 2, z + 238)]
        part('telo__canrack' + ('' if k > 0 else 'l'), 'Paint', *fit, last=1)
        if L == 0:
            fr = [cone(s, (out + k * 4, h, z_), (k, 0, 0), 6, 5) for h in (low + 46, low + 190) for z_ in (z + 2, z + 238)]
            fr += [s.hull_of([(x_, y_, z_ + dz) for dz in (-4, 4) for x_, y_ in ((k * (s.half(low - 130, z_) - 6), low - 130), (k * (s.half(low - 12, z_) - 10), low - 10), (out - k * 30, low - 10))]) for z_ in (z + 20, z + 220)]
            part('telo__rackfit' + ('' if k > 0 else 'l'), 'Paint', *fr)
            # the strap over its top
            top = y + 236
            part(name + '__canstrap', 'Leather', belt(s, [(out, low + 190, z + 120), (out - k * 6, y + 150, z + 122), (x + k * 178, top - 30, z + 122), (x + k * 150, top + 20, z + 122), (x - k * 40, top + 38, z + 122), (x - k * 176, top + 6, z + 122), (x - k * 182, y + 60, z + 122)], 30, 4, AX))
    rack('kanystr0', 1, (820, 1440, -1090))
    if kind == 'africa':
        rack('kanystr1', -1, (-790, 1420, -1090))
    # the tool box on the right rear wing
    x0, x1, z0, z1 = 700, 1060 - 100, -1615, -1265
    top = lambda z_: 1166 + (1191 - 1166) * (z_ + 1010) / (-1702 + 1010)    # noqa: E731
    base = top(-1440) + 6
    part('wingRR__toolbox', 'Paint', B(x0, x1, base, base + 150, z0, z1, 5), B(x0 - 6, x1 + 6, base + 148, base + 178, z0 - 6, z1 + 6, 6), last=2)
    if L == 0:
        S = s.Plate([(x1, base, z0), (x1, base, z1), (x1, base + 150, z1), (x1, base + 150, z0)], (3000, base, -1440))
        E = s.Plate([(x0, base + 178, z0), (x1, base + 178, z0), (x1, base + 178, z1)], (800, 4000, -1440))
        fit = [toggle(s, L, S, *S.uv((x1, base + 146, z_)), 0, 0.9) for z_ in (-1540, -1340)]
        fit += [grab(s, E, *E.uv((830, base + 178, -1440)), 130, 34, 7, 'u' if abs(E.uv((830, 0, -1340))[0] - E.uv((830, 0, -1440))[0]) > 50 else 'v')]
        fit += [slab(s, S, *S.uv((x1, base + 72, -1440)), 190, 80, -1, 4, 10, 2)] + [cone(s, S.at(*S.uv((x1, base + h, z_))), out_of(S), 5, 4, 5) for h in (14, 132) for z_ in np.linspace(z0 + 16, z1 - 16, 6)]
        part('wingRR__toolfit', 'Paint', *fit)
        part('wingRR__toolstraps', 'Leather', *[belt(s, [(x0 - 20, base - 2, z_), (x0 - 8, base + 170, z_), (x0 + 2, base + 182, z_), (x1 - 2, base + 182, z_), (x1 + 9, base + 168, z_), (x1 + 11, base - 2, z_)], 26, 4, AX) for z_ in (-1580, -1300)])
    # ---- behind the turret and on the front wing: what each car carries
    if kind == 'europe':                                                    # a camouflage net, rolled and tied, and a folded blanket
        r = np.random.default_rng(4)
        m, k_ = lod(22, 12, 8, 6), lod(17, 9, 3, 2)
        rows = [[(-430 + 860 * i / (k_ - 1), 1643 + 78 * (0.35 if i in (0, k_ - 1) else 1) * (1 + 0.10 * np.sin(4 * t + i) * (L < 2) + 0.05 * np.cos(9 * t - 2 * i) * (L == 0) + r.uniform(-0.05, 0.05) * (L == 0)) * np.sin(t) + 10 * np.sin(i * 0.9),
                  -1335 + 82 * (0.35 if i in (0, k_ - 1) else 1) * (1 + 0.10 * np.sin(4 * t + i) * (L < 2)) * np.cos(t)) for t in np.arange(m) * 2 * np.pi / m] for i in range(k_)]
        part('telo__roll', 'Canvas', skin(s, rows), last=2)
        T = top_of(s, FRONT, 1, 1)
        u, v = T.uv((800, 1120, 1400))
        for i in range(lod(3, 1, 1, 0)):
            part('wingFR__blanket%d' % i, 'Blanket', cloth(s, L, T, (u - 128 + 5 * i, u + 128 - 7 * i, v - 170 + 6 * i, v + 176 - 9 * i), 20 if L == 0 else 58, 5, 5 + i, 2 + 19 * i), last=2)
    elif kind == 'africa':                                                  # a tarpaulin
        e = [(0, -412), (50, -410), (66, -402), (72, -384), (70, -300), (76, -250), (68, -226), (66, -214), (74, -190), (79, -90), (76, 10), (80, 100), (75, 190), (66, 214), (68, 228), (77, 250), (72, 330), (74, 384), (66, 402), (50, 410), (0, 412)] if L == 0 else [(0, -400), (62, -400), (78, -380), (80, 380), (64, 400), (0, 400)]
        part('telo__roll', 'Canvas', turned(e, (0, 1640, -1330), (1, 0, 0), 20), last=2)
    else:                                                                   # a tarpaulin folded flat
        u, v = ENGINE.uv(ENGINE.on(x=0, z=-1400))
        for i in range(lod(3, 1, 1, 0)):
            part('telo__fold%d' % i, 'Canvas', cloth(s, L, ENGINE, (u - 300 + 8 * i, u + 300 - 10 * i, v - 110 + 6 * i, v + 116 - 8 * i), 24 if L == 0 else 70, 6, 9 + i, 9 + 23 * i), last=2)
    if L == 0 and kind != 'grey':
        part('telo__rollstraps', 'Leather', *['sweep(rect2d(4.5,28),%s,closed=true,up=(0,1,0))' % pts([(X, 1641 + (72 if kind == 'africa' else 88) * np.sin(t), -1331 + (72 if kind == 'africa' else 91) * np.cos(t)) for t in np.arange(20) * 2 * np.pi / 20]) for X in (-220, 220)])
    if L == 0 and kind == 'grey':
        w = lambda a, h: ENGINE.at(u + a, v + h[0], h[1])                   # noqa: E731
        part('telo__rollstraps', 'Leather', *[belt(s, [w(a, h) for h in ((-150, 2), (-122, 30), (-114, 84), (-90, 95), (96, 95), (120, 84), (128, 30), (156, 2))], 30, 4, ENGINE.at(1, 0) - ENGINE.at(0, 0)) for a in (-180, 180)])
    # ---- tools: a spade on the left, an axe and a crowbar on the right, in clips; the aerial
    p = FORE['L']
    n = out_of(p)
    A, E = p.on(z=1070, y=1300) + n * 26, p.on(z=300, y=1560) + n * 26
    d = unit(A - E)
    w = np.cross(d, n)
    part('telo__spadehandle', 'Wood', rod([A, E], 16, 10), None if L else turned([(0, -14), (12, -14), (20, -6), (20, 8), (16, 20), (0, 20)], E, d, 10), last=1)
    if L == 0:                                                              # a blade with its pressed middle and its rolled shoulders
        g = [(-20, 62), (-14, 66), (60, 68), (170, 66), (206, 48), (236, 0)]
        rows = [[A + w * h * t + d * a + n * (9 * (t * t - 0.5) - 5) for t in np.linspace(-1, 1, 7)] for a, h in [(a, max(h, 3)) for a, h in g]]
        part('telo__spade', 'Steel', c.sheet(rows, 4), turned([(0, -96), (19, -96), (21, -90), (21, 20), (14, 90), (0, 96)], A, d, 12))
    else:
        part('telo__spade', 'Steel', s.Plate([A - w * 62 - d * 20, A + w * 62 - d * 20, A + w * 66 + d * 170, A + d * 235, A - w * 66 + d * 170], A + n * 500).whole(5), turned([(0, -90), (20, -90), (20, 40), (12, 90), (0, 90)], A, d, 8), last=1)

    def clip(o, d_, n_, r):
        """A clamp on a foot, with a wing nut."""
        w_ = np.cross(d_, n_)
        return [turned([(r, -13), (r + 5, -13), (r + 5, 13), (r, 13), (r, -13)], o, d_, 12), s.hull_of([o + d_ * a - n_ * b + w_ * e for a in (-12, 12) for b, e in ((r + 2, 9), (r + 2, -9), (30, 22), (30, -22))]),
                rod([o + w_ * (r + 3), o + w_ * (r + 26)], 5, 6), s.hull_of([o + w_ * (r + a) + d_ * b + n_ * e for a in (18, 30) for b in (-15, 15) for e in (-2, 2)])]
    clips = [clip(A + (E - A) * t, d, n, 17) for t in (0.18, 0.72)]
    p = FORE['R']
    n = out_of(p)
    A, E = p.on(z=1070, y=1300) + n * 24, p.on(z=300, y=1560) + n * 24
    d = unit(A - E)
    w = np.cross(d, n)
    part('telo__axehandle', 'Wood', rod([A + d * 10, (A + E) / 2 + w * 6, E * 0.9 + A * 0.1, E - w * 10], 15, 10), last=1)
    part('telo__axe', 'Steel', s.hull_of([A + w * a + d * b + n * e for a, b, e in [(40, y_, z_) for y_ in (-27, 27) for z_ in (-15, 15)] + [(-30, y_, z_) for y_ in (-24, 24) for z_ in (-15, 15)] + [(-96, y_, z_) for y_ in (-46, 50) for z_ in (-1.5, 1.5)]]), last=1)
    clips += [clip(A + (E - A) * t + w * (4 if t > 0.5 else 2), d, n, 17) for t in (0.2, 0.85)]
    if L == 0:                                                              # the crowbar below it
        o = w * (-1 if (A + w)[1] > A[1] else 1) * 84 - n * 6
        part('telo__crowbar', 'Steel', rod([A + o - d * 20, E + o + d * 90], 11, 8), rod([E + o + d * 92, E + o + d * 60 + n * 6, E + o + d * 40 + n * 26], 10, 8))
        clips += [clip(A + (E - A) * t + o, d, n, 12) for t in (0.2, 0.7)]
    part('telo__clips', 'Dark', *clips, last=0)
    # a hook on each side for the net, as pistol-shaped irons at the turret
    base = (-430, 1652, -1040)
    if L == 0:
        part('antena__base', 'Dark', turned([(0, 0), (52, 0), (52, 8), (44, 12), (44, 20), (34, 26), (34, 34), (40, 38), (40, 46), (30, 52), (30, 60), (35, 64), (35, 72), (24, 80), (22, 100), (13, 118), (0, 118)], base, (0, 1, 0), 16),
             *[cone(s, (base[0] + 48 * np.cos(t), 1659, base[2] + 48 * np.sin(t)), (0, 1, 0), 5, 5, 5) for t in np.arange(6) * np.pi / 3])
    else:
        part('antena__base', 'Dark', turned([(0, 0), (46, 0), (46, 20), (30, 34), (24, 80), (13, 110), (0, 110)], base, (0, 1, 0), 10), last=1)
    part('antena__rod', 'Dark', rod([(-430, 1750, -1040), (-432, 2200, -1046), (-434, 2700, -1064), (-436, 3150, -1090)] if L == 0 else [(-430, 1750 if L == 1 else 1650, -1040), (-430, 3150, -1090)], lod(5, 6, 8, 11), 6))      # (far away it has no foot)


def under(s, c, L, part):
    """Below: springs in pairs, the axles' cases, shafts, the frame's ends, pipes."""
    box, rod, turned, f, pts, lod, B = helpers(s, c, L)
    q, cups, shafts = [], [], []
    for z_ in (s.WHEELS[2], -s.WHEELS[2]):
        for k, _ in BOTH:
            if L > 1:
                continue
            for off in (-118, 118) if L == 0 else (-90 * np.sign(z_),):
                X, Z = k * 500, z_ + off
                turns, m = 7, lod(10, 6, 0, 0)
                q.append(rod([(X + 50 * np.cos(t), 560 + 300 * t / (2 * np.pi * turns), Z + 50 * np.sin(t)) for t in np.linspace(0, turns * 2 * np.pi, turns * m + 1)], 10, 5))
                if L == 0:
                    cups += [turned([(0, -14), (64, -14), (64, 6), (58, 6), (58, 0), (0, 0)], (X, 556, Z), (0, 1, 0), 14), turned([(0, 40), (52, 40), (66, 12), (66, 0), (0, 0)], (X, 860, Z), (0, 1, 0), 14), rod([(X, 560, Z), (X, 700, Z)], 22, 10), rod([(X, 690, Z), (X, 880, Z)], 13, 8)]
            if L == 0:
                shafts += [rod([(k * 200, 462, z_), (k * 640, 455, z_)], 21, 10), turned([(0, -60), (48, -60), (58, -30), (44, -6), (54, 18), (40, 40), (24, 60), (0, 60)], (k * 330, 460, z_), (k, 0, 0), 12)]
                shafts += [rod([(k * 330, 600, z_ - 150 * np.sign(z_)), (k * 330, 480, z_ - 150 * np.sign(z_)), (k * 330, 380, z_ - 150 * np.sign(z_))], 24, 8)]
    part('telo__springs', 'Dark', *q, last=1)
    part('telo__cups', 'Dark', *cups, last=0)
    part('telo__shafts', 'Dark', *shafts, last=0)
    part('telo__beams', 'Dark', *[box(-330, 330, 420, 508, z_ - 130, z_ + 130) for z_ in (s.WHEELS[2], -s.WHEELS[2])], *[box(*sorted((k * 260, k * 330)), 440, 496, -1300, 1300) for k, _ in BOTH], last=2)
    if L == 0:
        e = [turned([(0, -150), (90, -150), (128, -110), (140, -40), (140, 40), (128, 110), (90, 150), (0, 150)], (0, 440, z_), (1, 0, 0), 16) for z_ in (s.WHEELS[2], -s.WHEELS[2])] + [rod([(0, 430, -1290), (0, 430, 1290)], 32, 12)]
        e += [turned([(32, -20), (62, -20), (62, 20), (32, 20), (32, -20)], (0, 430, z_), AX, 12) for z_ in (-1180, -420, 420, 1180)]
        e += [rod([(-700, 520, 1585), (700, 520, 1585)], 15, 8), rod([(-180, 640, 1500), (-190, 540, 1580)], 18, 8)]                     # the track rod and its arm
        part('telo__drive', 'Dark', *e)


def wheels(s, c, L, part, kind):
    """About their own frames: the left wheel with its outside to -x, the spare one's cover, a wishbone."""
    box, rod, turned, f, pts, lod, B = helpers(s, c, L)
    R, W = 450.0, 105.0
    O = (-1, 0, 0)
    if L == 0:
        half = [(238, 70), (246, 82), (258, 92), (272, 97), (280, 97), (284, 100), (292, 100), (296, 98), (322, 103), (345, W), (372, 104), (376, 106), (384, 106), (388, 102), (408, 95), (424, 86), (432, 74)]
        part('WHEEL__tire', 'Rubber', turned([(r, -w) for r, w in half] + [(434, 0)] + half[::-1] + [(238, -70)], (0, 0, 0), O, 40, 40))
        # its tread: bars on the shoulders, long and short in turn, two rows of blocks between them
        n = 32
        place = lambda x, w: ' | rot(0,%s,0)' % f(np.degrees(w))            # noqa: E731
        shoulder, middle = [], []

        def lug(P0, P1, a):
            """A block between two outlines (across, along) at two radii, turned by `a` round the axle."""
            q = []
            for P, r in ((P0, 0), (P1, 1)):
                for x, t, h in P:
                    b = a + t / R
                    q.append((x, h * np.cos(b), h * np.sin(b)))
            return s.hull_of(q)
        for sx in (1, -1):
            for i in range(n):
                a = (i + (0.5 if sx > 0 else 0)) * 2 * np.pi / n
                long_ = i % 2 == 0
                e, w = (32 if long_ else 46), (17.5 if long_ else 15)
                shoulder.append(lug([(sx * e, -w, 428), (sx * e, w, 428), (sx * 92, w + 2, 420), (sx * 92, -w - 2, 420)] + ([(sx * 101, w - 2, 402), (sx * 101, -w + 2, 402)] if long_ else []),
                                    [(sx * (e + 1.5), -w + 2, R), (sx * (e + 1.5), w - 2, R), (sx * 84, w, R - 4), (sx * 84, -w, R - 4)] + ([(sx * 100, w - 3, 424), (sx * 100, -w + 3, 424)] if long_ else [(sx * 95, w - 2, 433), (sx * 95, -w + 2, 433)]), a))
                middle.append(lug([(sx * 3, -20, 430), (sx * 3, 6, 430), (sx * 27, 20, 430), (sx * 27, -8, 430)], [(sx * 4, -18.5, R), (sx * 4, 4.5, R), (sx * 26, 18, R), (sx * 26, -6.5, R)], a + np.pi / n))
        part('WHEEL__lugs', 'Rubber', *shoulder, *middle)
    else:
        q = [(238, -78), (340, -W), (425, -92), (R, -60), (R, 60), (425, 92), (340, W), (238, 78)] if L < 3 else [(238, -78), (R, -92), (R, 92), (238, 78)]
        part('WHEEL__tire', 'Rubber', turned(q + q[:1], (0, 0, 0), O, 16, lod(0, 28, 16, 10)))
        if L == 1:                                                          # half the bars: they still break up the outline
            bars = [s.hull_of([(sx * x, h * np.cos(a + t), h * np.sin(a + t)) for x, h in ((34, 446), (34, R + 5), (88, R - 2), (98, 420), (92, 410)) for t in (-0.045, 0.045)]) for sx in (1, -1) for a in (np.arange(16) + (0.5 if sx > 0 else 0)) * 2 * np.pi / 16]
            part('WHEEL__bars', 'Rubber', *bars)
    if L == 0:
        rim = [(0, 38), (118, 38), (122, 30), (128, 22), (140, 22), (152, 32), (166, 42), (184, 46), (200, 43), (210, 32), (218, 27), (226, 34), (231, 60), (234, 80), (240, 90), (250, 94), (257, 91), (258, 84), (252, 80), (244, 74), (240, 60), (236, 0), (226, -60), (246, -82), (256, -88), (252, -93), (238, -86),
               (224, -62), (222, 20), (206, 22), (120, 12), (0, 12)]
        part('WHEEL__rim', 'Wheel', turned(rim, (0, 0, 0), O, 44, 44))
        part('WHEEL__ring', 'Wheel', turned([(243, 88), (247, 97), (255, 99), (260, 95), (259, 88), (243, 88)], (0, 0, 0), O, 36, 36))      # the ring that holds the tyre
    elif L == 1:
        part('WHEEL__rim', 'Wheel', turned([(0, 38), (112, 38), (130, 22), (184, 46), (214, 28), (232, 84), (254, 88), (238, 40), (238, -70), (247, -74)], (0, 0, 0), O, 24, 20))
    else:
        part('WHEEL__rim', 'Wheel', turned([(0, 38), (200, 44), (247, 58), (247, 75), (238, 80)], (0, 0, 0), O, 14, lod(0, 0, 16, 10)))
    part('WHEEL__hub', 'Wheel', turned([(72, 36), (72, 48), (66, 52), (64, 66), (58, 72), (40, 76), (28, 78), (27, 90), (22, 96), (0, 97)] if L == 0 else [(66, 30), (62, 66), (48, 76), (24, 78), (20, 90), (0, 92)], (0, 0, 0), O, 20), last=1)
    if L == 0:
        nuts = []
        for t in np.arange(6) * np.pi / 3:
            y, z = 97 * np.cos(t), 97 * np.sin(t)
            nuts += [turned([(19, 34), (19, 41), (0, 42)], (0, y, z), O, 10, 10), turned([(14, 40), (14, 55), (11, 58), (7, 58), (7, 66), (0, 67)], (0, y, z), O, 6, 6)]
            nuts.append(turned([(6, 70), (6, 76), (0, 77)], (0, 48 * np.cos(t + 0.5), 48 * np.sin(t + 0.5)), O, 6, 6))
        nuts.append(rod([(-26, 0, 205), (-48, 0, 212), (-66, 4, 222)], 5, 6))                                                       # the valve
        part('WHEEL__nuts', 'Wheel', *nuts)
    elif L == 1:
        part('WHEEL__nuts', 'Wheel', *[turned([(15, 30), (15, 56), (0, 58)], (0, 97 * np.cos(t), 97 * np.sin(t)), O, 6) for t in np.arange(6) * np.pi / 3])
    part('WHEEL__drum', 'Dark', turned([(0, -110), (60, -110), (66, -100), (130, -96), (190, -86), (196, -80), (202, -78), (202, -70), (196, -66), (200, 8)] if L == 0 else [(0, -96), (120, -96), (190, -80), (200, 10)], (0, 0, 0), O, 24), None if L else [turned([(0, -2), (9, -2), (8, 8), (0, 8)], (97, 90 * np.cos(t), 90 * np.sin(t)), (1, 0, 0), 6, 6) for t in np.arange(8) * np.pi / 4], last=1)
    # the spare wheel under a cover of canvas, drawn together behind (its outside to -x too)
    m = lod(48, 24, 14, 10) if kind == 'grey' else 0
    prof = lod([(96, 0), (100, 150), (104, 250), (112, 360), (110, 420), (96, 456), (60, 470), (0, 473), (-60, 470), (-92, 452), (-104, 418), (-100, 370), (-96, 340)], [(98, 0), (112, 360), (100, 450), (0, 472), (-92, 452), (-100, 350)], [(98, 0), (110, 380), (60, 470), (-60, 470), (-100, 350)], [(98, 0), (100, 450), (-90, 455), (-98, 340)])
    rows = []
    for i, (x, r) in enumerate(prof):
        row = []
        for t in np.arange(m) * 2 * np.pi / m:
            wave = (0.004 * np.sin(8 * t + 1.7 * i) + 0.003 * np.sin(13 * t - i)) * (L < 2) * (r > 200)
            row.append((-(x + 260 * wave * (x > 0)), max(r, 0.5) * (1 + wave) * np.cos(t), max(r, 0.5) * (1 + wave) * np.sin(t)))
        rows.append(row)
    if m:
        part('SPARE__cover', 'Canvas', skin(s, rows[1:]))
        part('SPARE__wheel', 'Rubber', turned([(238, -80), (340, -92), (340, -40), (238, -40), (238, -80)], (0, 0, 0), O, 24), turned([(0, -20), (236, -20), (236, -40), (0, -40)], (0, 0, 0), O, 24), last=1)
    if L == 0 and m:
        part('SPARE__string', 'Rope', 'sweep(circle2d(4,segs=5),%s,closed=true)' % pts([(101 + 3 * np.sin(5 * t), 346 * np.cos(t), 346 * np.sin(t)) for t in np.arange(40) * 2 * np.pi / 40]))
    # a wishbone, 1 m long from the hull to the wheel along z (the game makes it as long as it has to be)
    if L < 2:
        leg = lambda sx: s.hull_of([(sx * x + dx, y, z) for x, z, w in ((105, 0, 24), (26, 960, 18)) for dx in (-w, w) for y in (-13, 13)])      # noqa: E731
        part('ARM__arm', 'Dark', leg(1), leg(-1), rod([(-150, 0, 0), (150, 0, 0)], 26, 10), None if L else [rod([(0, -34, 965), (0, 34, 965)], 30, 10), *[turned([(0, -4), (20, -4), (20, 14), (0, 14)], (sx * 150, 0, 0), (sx, 0, 0), 6, 6) for sx in (1, -1)], s.hull_of([(x, y, z) for x, z in ((-80, 380), (80, 380), (-66, 520), (66, 520)) for y in (-7, 7)])])
    else:
        part('ARM__arm', 'Dark', 'box(1000,46,34,at=(500,0,0))', last=2)
