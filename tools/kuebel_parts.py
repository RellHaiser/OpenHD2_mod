"""The list of parts of the Kuebelwagen (tools/kuebel_source.py has the measures and explains the axes; the helpers are citroen_source.py's)."""
import numpy as np

both = (1, -1)
# Small and thin parts that build_kuebel.py lays out itself: Sculta's own layout of them would take long and waste room
PLAIN = set('telo__ribs Mesh01__ribs DOOR00__ribs DOOR01__ribs DOOR02__ribs DOOR03__ribs WHEEL__nuts telo__hooks telo__slats telo__bolts'.split())


def parts(c, L, let, part):
    box, rod, strip, turned, sheet, outline, f, pt, pts, seg = c.box, c.rod, c.strip, c.turned, c.sheet, c.outline, c.f, c.pt, c.pts, c.seg
    hx, top, bottom, bonnet, rear, screen, W = c.hx, c.top, c.bottom, c.bonnet, c.rear, c.screen, c.WAIST
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731

    def lr(name, s):
        return name + 'LxR'[s + 1]

    def span(x0, x1, *rest):
        return box(*sorted((x0, x1)), *rest)

    def band(P, wide, thick, up, closed=False):
        """A flat strip lying across `up`."""
        return 'sweep(rect2d(%s,%s),%s,%sup=(%.3f,%.3f,%.3f))' % (f(wide), f(thick), pts(P), 'closed=true,' if closed else '', up[2], -up[0], up[1])

    def loop(P, r, n):
        return 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (f(r), seg(n), pts(P))

    def ball(at, r, n=10):
        return 'sphere(%s,segs=%d,rings=%d) | move%s' % (f(r), seg(n), lod(7, 4, 3, 3), pt(at))

    def bolt(at, to, r=7, h=5):
        return turned([(0, h), (r, h), (r, -2)], at, to, 6, exactly=6)

    def rib(place, u0, u1, up, wide=28, high=7):
        """A pressed rib from u0 to u1 along place(u, height), with sloping sides and ends."""
        way = 1 if u1 > u0 else -1
        P = [place(u0, -3), place(u0 + way * 15, 0), place(u1 - way * 15, 0), place(u1, -3)]
        return 'sweep([(%s,-4),(%s,-4),(%s,%s),(%s,%s)],%s,up=(%.3f,%.3f,%.3f))' % (
            f(-wide / 2), f(wide / 2), f(wide * 0.27), f(high), f(-wide * 0.27), f(high), pts(P), up[2], -up[0], up[1])

    def on_side(s, y, out=0.0):
        return lambda z, h: (s * (float(hx(z)) + out + h), y, z)

    def pressed(D, up, t=3):
        """A net with thickness, whose outside is D."""
        return sheet(a(D, float) - a(up, float) * t / 2, t)

    # ================= the body: flat sheets between the lines of its side
    for s in both:
        k = 'LxR'[s + 1]

        def wall(zs, low, high, out=0.0, n=2, t=4):
            return sheet([[(s * (float(hx(z)) + out - t / 2), low(z) + (high(z) - low(z)) * u, z) for u in np.linspace(0, 1, n)] for z in zs], t)
        n = lod(3, 2, 2, 2)
        part(lr('telo__cowl', s), 'Paint', wall((794, c.COWL, 1000, 1250, 1545, c.NOSE) if L < 2 else (794, c.COWL, 1250, c.NOSE), bottom, top, n=n))
        part(lr('telo__quarter', s), 'Paint', wall((-748, -1030, -1450, c.DECK, -1640, c.TAIL) if L < 2 else (-748, -1450, c.DECK, c.TAIL), bottom, top, n=n))
        part(lr('telo__sill', s), 'Paint', sheet([[(s * x, y, z) for y, x in lod(((224, 540), (226, 584), (234, 590), (404, 594), (410, 590), (410, 560)), *[((226, 540), (228, 590), (408, 592), (410, 560))] * 3)] for z in (-749, 795)], 4))
        # the doors' posts, seen when a door hangs open and in the gaps
        part(lr('telo__posts', s), 'Inside', *[span(s * 540, s * 562, 300, 994, z - w, z + w) for z, w in ((22, 26), (812, 20), (-770, 24))], last=2)
        # inside: the same sheets, seen from the seats
        part(lr('telo__lining', s), 'Inside', sheet([[(s * (float(hx(z)) - 9), y, z) for y in (296, 640, float(top(z)) - 6)] for z in (790, c.COWL, 1112)], 3),
             sheet([[(s * 581, y, z) for y in (296, 994)] for z in (-1040, -744)], 3), last=2)
        part(lr('telo__sillin', s), 'Inside', sheet([[(s * x, y, z) for x, y in ((579, 294), (579, 404), (556, 412))] for z in (-748, 794)], 3), last=2)
        # the wheels' side of the front, from the side down to the pan
        part(lr('telo__apron', s), 'Chassis', sheet([[(s * (float(hx(z)) - 6), float(bottom(z)) + 4, z), (s * x, y, z)] for z, x, y in ((800, 420, 232), (1200, 420, 238), (1640, 425, 288), (1836, 432, 500))], 4),
             sheet([[(s * (float(hx(z)) - 6), float(bottom(z)) + 4, z), (s * 380, y, z)] for z, y in ((-1400, 232), (-1600, 330), (-1700, 420), (-1870, 474))], 4), last=2)
        # ---- wings
        for name, N, nu, step in (('predniblatnik04' if s > 0 else 'predniblatnik05', c.FRONT, lod(18, 11, 7, 5), (650, 800)), ('Loft06' if s > 0 else 'Loft08', c.REAR, lod(17, 10, 7, 5), None)):
            G = c.net(N, nu, lod(9, 6, 5, 4)) * a((s, 1, 1))
            part(name + '__wing', 'Paint', sheet(c.pushed(G, -2), 4))
            part(name + '__bead', 'Paint', rod(c.net(N, lod(20, 12, 8, 6), 7)[:, 0] * a((s, 1, 1)), 5, 6), last=0)
            part(name + '__seam', 'Black', rod([(s * (p[0] + 5), p[1] + 3, p[2]) for p in c.net(N, lod(18, 10, 7, 5), 7)[:, -1]], 5, 5), last=1)
            rows = c.net(N, 9, 7)
            part(name + '__bolts', 'Paint', *[bolt((s * (p[-1][0] + 26), p[-1][1] + 2, p[-1][2]), (0, np.sin(t), np.cos(t))) for p, t in zip(rows[1:-1], np.linspace(0.35, 2.9, 7))], last=0)
        part(('predniblatnik04' if s > 0 else 'predniblatnik05') + '__step', 'Paint', sheet([[(s * 588, 240, 640), (s * 588, 240, 800)], [(s * 700, 240, 730), (s * 800, 240, 800)]], 5), last=2)
        # ---- headlamps on the front wings
        lamp, at = ('Cylinder61' if s > 0 else 'Cylinder57'), a((s * 712.0, 806, 1604))
        part(lamp + '__case', 'Paint', turned([(0, -118), (26, -112), (56, -92), (78, -58), (86, -18), (87, 0), (0, 0)], at, (0, 0, 1), 20))
        part(lamp + '__ring', 'Paint', turned([(86, -10), (93, -8), (94, 4), (88, 13), (79, 13), (79, 3), (86, -10)], at, (0, 0, 1), 20), last=1)
        part(lamp + '__lens', 'Lens', turned([(0, 20), (44, 15), (80, 4), (0, 4)], at, (0, 0, 1), 20), last=2)
        part(lamp + '__foot', 'Paint', turned([(44, -26), (42, -12), (24, -4), (20, 34)], at + a((0, -112, -40)), (0, 1, -0.25), 12), last=2)
        # ---- ribs along the side
        r = [on_side(s, y) for y in c.RIBS]
        R = [rib(r[0], 812, 1010, (s, 0, 0)), rib(r[1], 812, 1235, (s, 0, 0)), rib(r[2], 812, 1035, (s, 0, 0)), rib(r[3], 812, 950, (s, 0, 0)), rib(r[4], 812, 880, (s, 0, 0)),
             rib(r[0], -768, -1520, (s, 0, 0)), rib(r[1], -768, -1600, (s, 0, 0)), rib(r[2], -768, -955, (s, 0, 0)), rib(r[2], -1545, -1690, (s, 0, 0)), rib(r[3], -768, -860, (s, 0, 0)),
             rib(r[3], -1655, -1780, (s, 0, 0)), rib(r[4], -1735, -1850, (s, 0, 0)), rib(on_side(s, 372, 2), 772, -724, (s, 0, 0), 30), rib(on_side(s, 264, 0), 772, -724, (s, 0, 0), 30)]
        if s > 0:
            ribs = R
        else:
            part('telo__ribs', 'Paint', *ribs, *R, last=1)
        # the hole for the jack, the trafficator's and the mirror's places
        part(lr('telo__jack', s), 'Paint', turned([(10, 14), (17, 14), (18, -6)], (s * 592, 318, -60), (s, 0, 0), 12), last=1)
        part(lr('telo__jackhole', s), 'Black', turned([(0, 9), (11, 9), (11, 0)], (s * 592, 318, -60), (s, 0, 0), 8), last=0)

    # ---- bonnet, nose, what is under them
    zs = lod((c.COWL, 1030, 1240, 1480, 1700, 1830, c.NOSE), (c.COWL, 1200, 1600, c.NOSE), (c.COWL, 1350, c.NOSE), (c.COWL, c.NOSE))
    us = lod(np.linspace(-1, 1, 9), np.linspace(-1, 1, 5), (-1, 0, 1), (-1, 0, 1))
    part('telo__bonnet', 'Paint', sheet([[bonnet(u * float(hx(z)), z, -2) for u in us] for z in zs], 4))
    lid = lambda z: float(hx(z)) - 44                                       # noqa: E731
    part('telo__lid', 'Paint', sheet([[bonnet(u * lid(z), z, 1.5) for u in np.linspace(-1, 1, 9)] for z in np.linspace(1040, 1800, 5)], 5), last=0)
    part('telo__edges', 'Paint', *[rod([bonnet(s * (float(hx(z)) - 6), z, 3) for z in (c.COWL, 1350, c.NOSE - 4)], 8, 6) for s in both], last=1)
    part('telo__scuttle', 'Paint', sheet([[(u * 590, W - 2, z) for u in (-1, 0, 1)] for z in (792, c.COWL + 1)], 4))
    # the holders for the windscreen when it is folded down, rubber stops
    part('telo__clips', 'Paint', *[x for s in both for x in (strip([bonnet(s * 205, 1010, 2), bonnet(s * 205, 1010, 34), bonnet(s * 205, 992, 62), bonnet(s * 205, 1014, 88)], 26, 4, up=(1, 0, 0)),
                                                             strip([bonnet(s * 180, 1010, 5), bonnet(s * 230, 1010, 5)], 5, 40))], last=1)
    part('telo__stops', 'Rubber', *[turned([(17, 0), (13, 14), (11, 30), (0, 32)], bonnet(x, 1090), c.UP, 10) for x in (-330, 330)], last=0)
    N = [(692, c.NOSE), (600, 1841), (505, 1838)]
    part('telo__nose', 'Paint', sheet([[(u * 512, y if y < 690 else float(bonnet(u * 512, c.NOSE)[1]), z - 2) for u in lod((-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 0, 1), (-1, 0, 1))] for y, z in (N if L < 2 else N[::2])], 4))
    part('telo__lip', 'Paint', rod([(-508, 688, 1845), (508, 688, 1845)], 7, 6), rod([(-508, 507, 1842), (508, 507, 1842)], 6, 6), last=1)
    pan = [(500, 1836), (288, 1640), (238, 1200), (232, 800)]
    part('telo__pan', 'Paint', sheet([[(x, y, z) for x in (-432 + 6 * (z < 1800), 0, 432 - 6 * (z < 1800))] for y, z in pan], 5))
    nose = lambda x: (lambda u, h: a((x, 500 - 212 * u, 1836 - 196 * u)) + a((0, -0.679, 0.734)) * (h + 2))      # noqa: E731
    part('telo__panribs', 'Paint', *[band([nose(x)(0.05, 0), nose(x)(0.93, 0)], 26, 6, (0, -0.679, 0.734)) for x in (-210, 210)], last=0)
    # the tube bumper on its brackets, tow hook
    part('telo__bumper', 'Paint', rod([(-474, 582, 1898), (-470, 584, 1912), (470, 584, 1912), (474, 582, 1898)], 16, 12))
    part('telo__brackets', 'Paint', *[x for s in both for x in (
        'side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in ((1838, 676), (1872, 664), (1926, 604), (1932, 580), (1918, 558), (1890, 556), (1838, 520))), *map(f, sorted((-s * 468, -s * 480)))),
        span(s * 440, s * 478, 516, 680, 1838, 1846))], last=2)
    part('telo__eyes', 'Steel', *[loop([(s * 474, 612 + 20 * np.cos(t), 1886 + 20 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False)], 5, 5) for s in both], last=0)
    part('telo__horn', 'Paint', turned([(0, -52), (30, -50), (44, -22), (58, -14), (58, 0), (50, 7), (0, 9)], (-598, 566, 1838), (0, 0, 1), 16), rod([(-560, 566, 1800), (-505, 566, 1800)], 9, 6), last=2)
    part('telo__grille', 'Black', turned([(0, 11), (32, 10), (36, 7), (0, 7)], (-598, 566, 1838), (0, 0, 1), 12), last=1)
    part('telo__plate', 'Plate', c.cutter_end([(-205, 604), (205, 604), (205, 682), (-205, 682)], 1843, 1846), last=2)
    # the blackout lamp on its foot
    n = bonnet(-352, 1668, 0)
    part('telo__notek', 'Paint', 'loft([(0,rect2d(16,70,r=6,segs=1)),(16,rect2d(34,122,r=14,segs=1)),(72,rect2d(50,140,r=20,segs=2)),(120,rect2d(40,150,r=16,segs=1)),(158,rect2d(12,136,r=5,segs=1))]) | rot(0,90,0) | move%s' % pt((n[0], n[1] + 104, n[2] - 86)) if L < 2 else span(-424, -280, n[1] + 84, n[1] + 124, 1590, 1748), last=2)
    part('telo__notekfoot', 'Paint', turned([(30, -4), (28, 6), (15, 14), (12, 88)], n, (0, 1, 0), 10), last=1)
    # the shovel in its holders on the left
    A, B = a((-620.0, 826, 1130)), a((-566.0, 800, 1690))
    part('telo__shaft', 'Wood', rod([A + (B - A) * t for t in (-0.06, 0.5, 1)], 17, 10), last=2)
    part('telo__grip', 'Steel', turned([(20, -14), (20, 12), (12, 20), (0, 20)], B, B - A, 10), rod([A + (B - A) * t for t in (0.16, -0.07)], 20, 10), last=1)
    blade = [[(-622 - 14 * (1 - u * u), 826 + u * w * 104, z) for u in lod((-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 1), (-1, 1))] for z, w in ((1100, 0.80), (1060, 1.0), (930, 1.0), (880, 0.78), (850, 0.35))]
    part('telo__blade', 'Steel', sheet(blade, 3), last=2)
    part('telo__holders', 'Paint', *[strip([(-(float(hx(z)) + 0), y - 38, z), (-(float(hx(z)) + 24), y - 34, z), (x - 22, y - 22, z), (x - 25, y + 16, z)], 34, 4, up=(0, 0, 1)) for z, x, y in ((1190, -614, 823), (1560, -578, 806))], last=1)
    part('telo__buckles', 'Leather', *[loop([(x + 26 * np.cos(t), y + 27 * np.sin(t), z) for t in np.linspace(0, 2 * np.pi, 9, endpoint=False)], 5, 4) for z, x, y in ((1206, -613, 822), (1576, -577, 805))], last=0)

    # ---- the sloping rear, the engine's lid in it, the strip and the bumper below
    v1 = c.LONG
    part('telo__rear', 'Paint', sheet([[rear(u * float(hx(rear(0, v)[2])), v, -2) for u in (-1, 0, 1)] for v in (0, v1 / 2, v1)], 4))
    P = [(8, 2), (16, 20), (34, 33), (96, 34), (122, 24), (134, 3)]          # the hood over the air's way in
    part('telo__hood', 'Paint', sheet([[rear(u * w, v, h) for u, w in ((-1, 548), (-1, 530), (0, 530), (1, 530), (1, 548))] for v, h in (P if L < 2 else P[::2] + P[-1:])], 3))
    part('telo__hoodends', 'Paint', *[sheet([[rear(s * 538, v, 0) for v, _ in P], [rear(s * 533, v, h) for v, h in P]], 3) for s in both], last=1)
    part('telo__louvres', 'Black', *[band([rear(x, 60, 34), rear(x + 150, 60, 34)], 8, 4, c.BACK) for x in (-420, -210, 60, 270)], last=0)
    v0, v2 = 148.0, v1 - 12
    part('Mesh01__lid', 'Paint', pressed([[rear(u * 488, v, 9) for u in (-1, 0, 1)] for v in (v0, v2)], c.BACK, 9))
    down = lambda x: (lambda v, h: rear(x, v, 9 + h))                       # noqa: E731
    part('Mesh01__ribs', 'Paint', *[rib(down(x), *q, c.BACK, 30, 6.5) for x, q in ((-428, (182, 262)), (-312, (182, v2 - 200)), (-196, (182, v2 - 34)), (-80, (182, v2 - 34)), (80, (182, v2 - 34)), (196, (182, v2 - 34)), (312, (182, v2 - 34)), (428, (182, v2 - 34)))], last=1)
    part('Mesh01__handle', 'Paint', turned([(0, 1.5), (34, 1.5), (40, 7), (48, 6), (52, -1)], rear(0, v2 - 118, 9), c.BACK, 16), last=1)
    part('Mesh01__grip', 'Steel', turned([(9, 0), (9, 16), (0, 17)], rear(0, v2 - 118, 9), c.BACK, 8), rod([rear(-32, v2 - 118, 25), rear(32, v2 - 118, 25)], 6, 6), last=0)
    part('Mesh01__hinges', 'Paint', *[x for s in both for x in (rod([rear(s * 330 - 40, v0 - 5, 13), rear(s * 330 + 40, v0 - 5, 13)], 7, 6), pressed([[rear(s * 330 + d, v, 13) for d in (-34, 34)] for v in (v0 - 4, v0 + 34)], c.BACK, 4))], last=0)
    part('Mesh01__latches', 'Steel', *[rod([rear(s * 452, v2 - 24, 10), rear(s * 452, v2 - 20, 24), rear(s * 452, v2 + 14, 20), rear(s * 452, v2 + 22, 6)], 6, 5) for s in both], last=0)
    part('telo__skirt', 'Paint', sheet([[(u * 568, y, c.TAIL + 2) for u in (-1, 0, 1)] for y in (586, 470)], 4))
    part('telo__towplate', 'Paint', box(-62, 62, 486, 574, c.TAIL - 9, c.TAIL), last=1)
    part('telo__bolts', 'Steel', *[bolt((x, y, c.TAIL - 9), (0, 0, -1), 8, 6) for x in (-46, 46) for y in (502, 558)], *[bolt((x, 578, c.TAIL), (0, 0, -1), 6, 4) for x in (-420, -250, 250, 420)], last=0)
    part('telo__towhook', 'Steel', rod([(0, 548, c.TAIL - 8), (0, 548, c.TAIL - 36), (0, 530, c.TAIL - 52), (0, 508, c.TAIL - 42), (0, 506, c.TAIL - 22)], 9, 7), last=1)
    part('telo__rearbumper', 'Paint', rod([(-470, 500, c.TAIL - 66), (-466, 500, c.TAIL - 78), (466, 500, c.TAIL - 78), (470, 500, c.TAIL - 66)], 16, 12))
    part('telo__arms', 'Paint', *['side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(c.TAIL - z), f(y)) for z, y in ((0, 594), (14, 600), (52, 548), (92, 516), (96, 492), (78, 478), (52, 486), (0, 540))), *map(f, sorted((-s * 462, -s * 474)))) for s in both], last=2)
    part('telo__tray', 'Paint', sheet([[(x, y, z) for x in (-300, 0, 300)] for y, z in ((474, -1872), (268, -1600), (236, -1400))], 5), last=2)
    # the engine behind it, silencers with their pipes
    part('telo__bulkhead', 'Chassis', sheet([[(u * 560, y, z) for u in (-1, 1)] for y, z in ((232, -1398), (300, -1500), (590, -1500))], 4), last=2)
    part('telo__engine', 'Chassis', 'loft([(0,rect2d(250,300,r=50,segs=%d)),(230,rect2d(270,330,r=60,segs=%d)),(300,rect2d(150,200,r=60,segs=%d))]) | rot(0,-90,0) | move%s' % (*[lod(3, 1, 1, 1)] * 3, pt((0, 420, -1496))), last=2)
    part('telo__pulley', 'Black', turned([(0, 6), (60, 6), (72, 14), (84, 14), (84, -12), (0, -12)], (0, 520, -1812), (0, 0, -1), 16), last=1)
    part('telo__cylinders', 'Chassis', *[turned([(0, 0)] + [(r_, x_) for k_ in range(lod(3, 1, 1, 1)) for r_, x_ in ((62, 8 + k_ * 40), (62, 26 + k_ * 40), (48, 27 + k_ * 40), (48, 47 + k_ * 40))] + [(56, 126), (56, 160), (0, 164)], (s * 140, 432, z), (s, 0, 0), 10) for s in both for z in (-1570, -1700)], last=1)
    part('telo__heaters', 'Chassis', *[rod([(s * 300, 430, -1640), (s * 392, 400, -1610), (s * 440, 396, -1540), (s * 452, 420, -1500)], 26, 8) for s in both], last=1)
    part('telo__silencers', 'Chassis', *[turned([(0, 0), (52, 5), (60, 16), (60, 300), (52, 312), (0, 318)], (s * 452, 392, -1842), (0, 0.09, 1), 14) for s in both], last=2)
    part('telo__pipes', 'Chassis', *[rod([(s * 452, 388, -1836), (s * 470, 384, -1876), (s * 500, 380, -1906)], 17, 8) for s in both], last=1)
    # tail lamps, the number plate, the distance lamp on the right
    q = lambda x, v, h: rear(x, v, h)                                       # noqa: E731
    def crate(x0, x1, v0_, v1_, h0, h1):                                    # noqa: E306
        """A box on the sloping rear."""
        return 'loft([(0,rect2d(%s,%s)),(%s,rect2d(%s,%s))]) | rot(0,%.3f,0) | move%s' % (
            f(v1_ - v0_), f(x1 - x0), f(h1 - h0), f(v1_ - v0_), f(x1 - x0), -90 + np.degrees(np.arctan2(c.BACK[1], -c.BACK[2])), pt(rear((x0 + x1) / 2, (v0_ + v1_) / 2, h0)))
    part('telo__taillamp', 'Paint', crate(-508, -372, 176, 236, 12, 70), last=2)
    part('telo__tailslots', 'Red', *[crate(x - 24, x + 24, 194, 214, 70, 73) for x in (-476, -406)], last=1)
    part('telo__rearplate', 'Plate', pressed([[rear(x, v, 24) for x in (-546, -326)] for v in (262, 396)], c.BACK, 3), last=2)
    part('telo__plateback', 'Black', pressed([[rear(x, v, 20) for x in (-552, -320)] for v in (256, 402)], c.BACK, 3), *[crate(x - 8, x + 8, 320, 340, 0, 20) for x in (-500, -370)], last=1)
    part('telo__distance', 'Paint', turned([(0, -40), (28, -36), (40, -16), (42, 14), (36, 22), (0, 24)], (606, 846, -1610), (0.25, 0.1, -1), 14), rod([(606, 846, -1600), (574, 846, -1590)], 9, 6), last=2)
    part('telo__distlens', 'Lens', turned([(0, 27), (28, 25), (32, 22), (0, 21)], (606, 846, -1610), (0.25, 0.1, -1), 12), last=1)

    # ---- a can of petrol in its rack over the left rear wing
    x0, x1, y0, y1, z0, z1 = -756, -604, 800, 1140, -1420, -952
    m = ((x0 + x1) / 2, (y0 + y1) / 2)
    part('telo__can', 'Paint', 'loft([(0,rect2d(%s,150,r=20,segs=%d)),(12,rect2d(%s,162,r=26,segs=%d)),(400,rect2d(%s,162,r=26,segs=%d)),(446,rect2d(%s,146,r=22,segs=%d))]) | rot(0,90,0) | move%s' % (
        f(y1 - y0 - 14), lod(3, 2, 1, 1), f(y1 - y0), lod(3, 2, 1, 1), f(y1 - y0), lod(3, 2, 1, 1), f(y1 - y0 - 70), lod(3, 2, 1, 1), pt((m[0], m[1], z0))))
    part('telo__cancross', 'Paint', *[band([(x0 - 2, m[1] + s * 105, z0 + 80), (x0 - 2, m[1] - s * 105, z0 + 330)], 26, 6, (-1, 0, 0)) for s in both], last=0)
    part('telo__cangrips', 'Paint', *[rod([(m[0] + d, y1 - 70, z1 - 34), (m[0] + d, y1 - 78, z1 + 2), (m[0] + d, y1 - 200, z1 + 2), (m[0] + d, y1 - 208, z1 - 34)], 8, 6) for d in (-44, 0, 44)],
         turned([(25, -20), (25, 14), (33, 16), (33, 32), (0, 36)], (m[0], y0 + 78, z1 - 26), (0, -0.25, 1), 12), last=1)
    rack = [(-592, z0 - 12), (x0 - 14, z0 - 12), (x0 - 14, z1 + 8), (-592, z1 + 8)]
    part('telo__rack', 'Paint', *[band([(x, y, z) for x, z in rack], 28, 5, (0, 1, 0)).replace('rect2d(28,5)', 'rect2d(5,28)') for y in (840, 1000)],
         *[strip([(-592, 794, z), (x0 - 16, 794, z), (x0 - 16, 1016, z)], 28, 5, up=(0, 0, 1)) for z in (z0 + 90, z1 - 90)], last=2)
    part('telo__canstrap', 'Leather', band([(-596, 1000, -1190), (-600, 1146, -1190), (x0 - 4, 1146, -1190), (x0 - 20, 1010, -1190)], 30, 5, (0, 0.3, 1)).replace('rect2d(30,5)', 'rect2d(5,30)'), last=1)

    # ---- floor and underside
    part('telo__underside', 'Chassis', sheet([[(u * w, 230, z) for u in (-1, 0, 1)] for z, w in ((800, 560), (-1400, 560))], 5))
    part('telo__beams', 'Chassis', *[box(*sorted((s * 270, s * 330)), 206, 232, -1360, 1160) for s in both], box(-60, 60, 196, 232, -1330, 1180), last=1)
    # ================= inside
    part('telo__floor', 'Inside', sheet([[(u * 582, y, z) for u in (-1, 0, 1)] for z, y in ((-1045, 296), (870, 296), (1050, 398), (1112, 560), (1112, 922))], 5), last=2)
    part('telo__tunnel', 'Inside', 'loft([(0,rect2d(120,176,r=34,segs=%d)),(1150,rect2d(132,184,r=34,segs=%d)),(1380,rect2d(210,240,r=50,segs=%d))]) | rot(0,90,0) | move%s' % (*[lod(3, 2, 1, 1)] * 3, pt((0, 312, -340))), last=2)
    slats = [box(s * x - 19, s * x + 19, 304, 317, z0_, z1_) for s in both for x in (122, 178, 234, 290, 346, 402, 458, 514) for z0_, z1_ in ((70, 850), (-330, 10))]
    part('telo__slats', 'Wood', *slats, last=0)
    part('telo__battens', 'Wood', *[span(s * 102, s * 534, 298, 306, z - 18, z + 18) for s in both for z in (110, 460, 810, -300, -30)], last=0)
    part('telo__mats', 'Wood', *[sheet([[(s * x, 312, z) for x in (102, 534)] for z in (q0, q1)], 8) for s in both for q0, q1 in ((70, 850), (-330, 10))], first=1, last=2)
    part('telo__pedals', 'Black', *[x for q, w in ((-392, 30), (-282, 30), (-168, 20)) for x in (rod([(q, 330, 1010), (q, 420, 968), (q, 470, 962)], 8, 6), box(q - w, q + w, 446, 512, 950, 958))], last=1)
    # the beam under the windscreen, the dashboard with its instruments, the rail below it
    part('telo__beam', 'Inside', sheet([[(u * 580, y, z) for u in (-1, 1)] for y, z in ((W - 5, 866), (W - 5, 800), (948, 802), (948, 830))], 4), last=2)
    part('telo__gussets', 'Inside', *[sheet([[(s * 576, 960, 802), (s * 576, 800, 806)], [(s * 480, 960, 802), (s * 545, 800, 806)]], 4) for s in both], last=1)
    tilt = a((0, 0.283, -0.959))                                            # towards the driver
    dash = lambda x, y, h=0.0: a((x, y, 796 + (y - 785) * 0.295)) + tilt * h      # noqa: E731
    part('telo__dash', 'Inside', sheet([[dash(x, y) for x in (-372, 6)] for y in (782, 956)], 4), last=2)
    X, Y = -170, 872
    oval = [dash(X + 100 * np.sign(np.cos(t)) * abs(np.cos(t)) ** 0.62, Y + 66 * np.sign(np.sin(t)) * abs(np.sin(t)) ** 0.62, 0) for t in np.linspace(0, 2 * np.pi, 20, endpoint=False)]
    part('telo__bezel', 'Inside', 'sweep([(-8,-3),(8,-3),(5,13),(-5,13)],%s,closed=true,up=(%.3f,%.3f,%.3f))' % (pts(oval), tilt[2], -tilt[0], tilt[1]), last=0)
    part('telo__cluster', 'Dial', *[turned([(0, 5), (r - 4, 5), (r - 3, 9), (r, 9), (r, -3)], dash(x, y, 2), tilt, 18) for x, y, r in ((X, Y + 4, 46),)], last=1)
    part('telo__fuses', 'Black', *[x for q in (-308, -34) for x in (sheet([[dash(q + d, y, 8) for d in (-24, 24)] for y in (838, 922)], 14), turned([(6, 0), (6, 9), (0, 10)], dash(q, 880, 15), tilt, 8))], last=0)
    part('telo__switches', 'Black', *[turned([(5, -2), (5, 12), (11, 14), (10, 24), (0, 26)], dash(x, y, 2), tilt, 8) for x, y in ((-306, 806), (-34, 806), (-34, 944 - 6), (-262, 806))], last=0)
    part('telo__knobs', 'Chrome', *[turned([(4, -2), (4, 10), (9, 12), (8, 20), (0, 21)], dash(x, y, 2), tilt, 8) for x, y in ((-238, 832), (-104, 832), (-170, 812), (-76, 806))], last=0)
    part('telo__column', 'Black', rod([(-297, 868, 664), (-297, 770, 880), (-297, 662, 1110)], 23, 10), last=1)
    part('telo__clamp', 'Inside', box(-332, -262, 792, 806, 790, 840), last=0)
    part('nadrz01__tank', 'Paint', turned([(0, 0), (96, 3), (108, 14), (112, 26), (112, 440), (108, 452), (96, 463), (0, 466)], (20, 820, 906), (1, 0, 0), 22), last=2)
    part('nadrz01__straps', 'Steel', *[loop([(x, 820 + 115 * np.cos(t), 906 + 115 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False)], 5, 4) for x in (92, 416)], *[box(x - 12, x + 12, 928, 952, 800, 836) for x in (92, 416)], last=0)
    part('nadrz01__neck', 'Rubber', rod([(392, 920, 930), (392, 950, 985), (392, 968, 1016)], 26, 8), last=0)
    part('Mesh02__rail', 'Inside', rod([(-556, 752, 890), (-540, 758, 822), (-500, 762, 794), (0, 764, 790), (500, 762, 794), (540, 758, 822), (556, 752, 890)] if L == 0 else [(-556, 752, 890), (-480, 762, 792), (480, 762, 792), (556, 752, 890)], 14, 10), last=2)
    part('Mesh02__bar', 'Inside', rod([(-555, 300, 20), (-555, 900, 20), (-552, 938, 14), (-538, 950, -14), (-490, 952, -72), (-455, 952, -84), (0, 952, -86), (455, 952, -84), (490, 952, -72), (538, 950, -14), (552, 938, 14), (555, 900, 20), (555, 300, 20)] if L == 0 else
                                      [(-555, 300, 20), (-555, 940, 20), (-470, 952, -82), (470, 952, -82), (555, 940, 20), (555, 300, 20)], 16, 10), last=2)
    part('Box16__lever', 'Steel', rod([(0, 366, 566), (0, 430, 566), (0, 640, 566)], 6, 7), last=2)
    part('Box16__knob', 'Black', ball((0, 652, 566), 19), last=2)
    part('Box16__boot', 'Rubber', turned([(38, 0), (34, 10), (24, 14), (24, 24), (16, 30), (12, 46), (0, 47)], (0, 362, 566), (0, 1, 0), 12), last=1)
    part('Box17__lever', 'Steel', rod([(0, 366, 190), (0, 384, 300), (0, 398, 420)], 9, 7), last=1)
    part('Box17__grip', 'Black', rod([(0, 396, 412), (0, 408, 516)], 12, 8), turned([(6, 0), (6, 10), (0, 11)], (0, 408, 516), (0, 0.11, 1), 6), last=1)
    # the deck behind the rear seat, with its raised border
    part('Rectangle04__deck', 'Inside', sheet([[(u * 582, 988, z) for u in (-1, 0, 1)] for z in (-1030, c.DECK + 4)], 5), last=2)
    part('Rectangle04__ribs', 'Inside', *[box(x - 13, x + 13, 989, 996, -1450, -1080) for x in (-420, -210, 0, 210, 420)], last=0)
    part('Rectangle04__front', 'Inside', sheet([[(u * 582, y, -1031) for u in (-1, 1)] for y in (990, 560)], 4), last=2)

    def inset(P, d):
        """The outline P moved in by d."""
        e = np.roll(P, -1, 0) - P
        area = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
        n_ = np.stack((e[:, 1], -e[:, 0]), 1) / np.linalg.norm(e, axis=1)[:, None] * np.sign(area)
        b_ = np.roll(n_, 1, 0)
        return P - (n_ + b_) * (d / (1 + (n_ * b_).sum(1)))[:, None]

    # ---- seats
    def pad(o, u0, u1, n, crown=0.0, soft=30.0):
        """A cushion: the closed outline o (z, y) from x = u0 to u1, its ends rounded, its middle fuller; n rows (the outermost close it)."""
        if L > 1:
            return 'side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in o), f(-u1), f(-u0))
        o = a(o, float)
        m_ = o.mean(0)
        rows = []
        k = soft / 30
        ends_ = [(e_ * k, d_ * k) for e_, d_ in lod(((0, 30), (0.5, 20), (5, 10), (14, 3)), ((0, 26), (10, 6)), (), ())]
        long_ = u1 - u0
        at = [(e_, d_) for e_, d_ in ends_] + [(x_, 0) for x_ in np.linspace(30, long_ - 30, n)] + [(long_ - e_, d_) for e_, d_ in ends_[::-1]]
        for e_, d_ in at:
            u = 2 * e_ / long_ - 1
            q_ = inset(o, d_) if d_ else o.copy()
            q_[:, 1] += crown * (1 - u * u) * (o[:, 1] > m_[1])
            rows.append([(u0 + e_, y, z) for z, y in q_])
        return 'sheet([%s],t=1,closed=true)' % ','.join(pts(r_) for r_ in rows)

    def caps(o, u0, u1, k):
        if L > 1:
            return []
        q_ = inset(a(o, float), k * (28 if L == 0 else 24) / 30)
        return ['side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in q_), f(-x - 1), f(-x + 1)) for x in (u0, u1)]
    for s, name in ((-1, 'vec252'), (1, 'vec04')):
        X = s * 284
        o = [(78, 478), (76, 512), (96, 532), (190, 534), (340, 540), (460, 546), (500, 536), (512, 508), (500, 482), (300, 474)]
        o = (o if L < 2 else [(78, 478), (78, 532), (490, 546), (510, 482)])[::-1]
        part(name + '__cushion', 'Seat', pad(o, X - 186, X + 186, lod(9, 5, 2, 2), 12, 20), *caps(o, X - 185, X + 185, 20))
        o = [(66, 575), (28, 570), (-10, 770), (-58, 985), (-52, 1012), (-30, 1018), (-8, 1000), (40, 790)]
        o = (o if L < 2 else [(68, 575), (30, 572), (-56, 1010), (-22, 1012)])
        part(name + '__back', 'Seat', pad(o, X - 172, X + 172, lod(9, 5, 2, 2), 0, 14), *caps(o, X - 171, X + 171, 14))
        part(name + '__frame', 'Inside', *[rod([(X + d * 178, 262 + 40, 470), (X + d * 180, 440, 498), (X + d * 180, 474, 480), (X + d * 180, 470, 120), (X + d * 180, 452, 78), (X + d * 178, 302, 62)], 11, 8) for d in both],
             rod([(X - 180, 474, 480), (X - 150, 474, 508), (X + 150, 474, 508), (X + 180, 474, 480)], 11, 8),
             rod([(X - 180, 470, 96), (X - 180, 580, 62), (X - 179, 960, -52), (X - 150, 1004, -66), (X + 150, 1004, -66), (X + 179, 960, -52), (X + 180, 580, 62), (X + 180, 470, 96)], 11, 8), last=1)
        part(name + '__springs', 'Steel', *[rod([(X - 176, y, 16 - (y - 600) * 0.215), (X + 176, y, 16 - (y - 600) * 0.215)], 4.5, 4) for y in (640, 700, 760, 820, 880, 940)], last=0)
    o = [(-760, 470), (-764, 520), (-740, 540), (-600, 540), (-440, 552), (-372, 546), (-350, 518), (-352, 472), (-560, 462)]
    o = (o if L < 2 else [(-760, 470), (-760, 540), (-366, 550), (-352, 470)])[::-1]
    part('vec325__cushion', 'Seat', *[pad(o, *sorted((s * 3, s * 566)), lod(9, 5, 2, 2), 10, 26) for s in both], *[x for s in both for x in caps(o, *sorted((s * 4, s * 565)), 26)])
    o = [(-752, 560), (-790, 545), (-842, 552), (-900, 740), (-990, 975), (-986, 1008), (-950, 1016), (-916, 1004), (-850, 830)]
    o = (o if L < 2 else [(-752, 560), (-830, 552), (-990, 1008), (-930, 1010)])
    part('vec325__back', 'Seat', *[pad(o, *sorted((s * 3, s * 566)), lod(9, 5, 2, 2), 0, 26) for s in both], *[x for s in both for x in caps(o, *sorted((s * 4, s * 565)), 26)])
    part('vec325__box', 'Inside', box(-578, 578, 300, 474, -1030, -372), last=2)

    # ================= doors: (name, from, to, side)
    for name, z0_, z1_, s, front in (('DOOR00', 26, 790, -1, True), ('DOOR01', 26, 790, 1, True), ('DOOR02', -744, 19, -1, False), ('DOOR03', -744, 19, 1, False)):
        part(name + '__panel', 'Paint', span(s * 566, s * 590, 413, W, z0_, z1_) + (' | bevel(all,2)' if L == 0 else ''))
        part(name + '__card', 'Inside', sheet([[(s * 565, y, z) for y in (418, W - 5)] for z in (z0_ + 5, z1_ - 5)], 2), last=2)
        part(name + '__flange', 'Paint', span(s * 558, s * 592, W - 4, W + 4, z0_ + 2, z1_ - 2), last=1)
        part(name + '__ribs', 'Paint', *[rib(on_side(s, y), z0_ + 34, z1_ - 34, (s, 0, 0)) for y in c.RIBS], last=1)
        # the hinges are at the middle post, the handles at the other end
        zh, way = (z1_ - 54, -1) if front else (z0_ + 54, 1)
        e = 26 if front else 19
        part(name + '__hinges', 'Paint', *[span(s * 588, s * 595, y - 27, y + 27, *sorted((e, e + (62 if front else -62)))) for y in (478, 938)],
             *([rod([(s * 599, y - 30, 22), (s * 599, y + 30, 22)], 9, 8) for y in (478, 938)] if front else []), last=1)
        part(name + '__screws', 'Steel', *[bolt((s * 595, y + d, e + (q if front else -q)), (s, 0, 0), 5, 3) for y in (478, 938) for d in (-15, 15) for q in (24, 48)], last=0)
        part(name + '__handle', 'Paint', turned([(24, -2), (24, 5), (14, 10), (0, 10)], (s * 590, 778, zh), (s, 0, 0), 12), rod([(s * 594, 778, zh), (s * 622, 778, zh), (s * 632, 777, zh + way * 16), (s * 632, 772, zh + way * 62), (s * 626, 768, zh + way * 112)], 8.5, 8), last=1)
        part(name + '__latch', 'Inside', 'loft([(0,rect2d(74,128,r=30,segs=%d)),(10,rect2d(64,118,r=26,segs=%d))]) | rot(%d,0,0) | rot(0,%d,0) | move%s' % (lod(3, 1, 1, 1), lod(3, 1, 1, 1), 90 * s, 0, pt((s * 565, 778, zh + way * 22))) if L < 2 else None,
             rod([(s * 556, 778, zh), (s * 526, 778, zh + way * 8), (s * 520, 776, zh + way * 40), (s * 528, 772, zh + way * 74)], 7.5, 7), last=1)
        # with the top up: a side curtain in its frame
        P = a(c.CURTAIN['F' if front else 'R'], float)
        inner = inset(P, 25)
        part(name + 'W__frame', 'Canvas', band([(s * 585, y, z) for z, y in inner], 50, 9, (s, 0, 0), True))
        if front:                                                           # a flap over the gap between the two
            part(name + 'W__flap', 'Canvas', span(s * 590, s * 593, W + 6, 1412, 8, 44), last=2)
        inner = inset(P, 47)
        part(name + 'W__piping', 'Leather', loop([(s * 590, y, z) for z, y in inner], 4.5, 5), last=0)
        part(name + 'W__posts', 'Steel', *[rod([(s * 578, W - 60, z), (s * 578, W + 90, z)], 7, 6) for z in (z0_ + 90, z1_ - 110)], last=0)
        if L == 0:
            part({'DOOR00': 'PANE00', 'DOOR01': 'PANE01', 'DOOR02': 'PANE02', 'DOOR03': 'PANE03'}[name] + '__pane', 'Glass', 'side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in inner), *map(f, sorted((-s * 584, -s * 586)))))

    # ================= the windscreen: frame, pane, wipers with their motors, hinges, mirror, trafficators
    T = c.TALL
    o = c.rounded([(-583, 18), (-583, T - 16), (583, T - 16), (583, 18)], (46, 0, 0, 46), lod(4, 2, 1, 0))
    part('Box02__frame', 'Paint', band([screen(x, v, 0) for x, v in o], 32, 26, c.AHEAD, True))
    part('Box02__foot', 'Paint', sheet([[screen(u * 594, v, h) for u in (-1, 0, 1)] for v, h in ((-12, 15), (22, 14))], 4), sheet([[screen(u * 594, v, h) for u in (-1, 0, 1)] for v, h in ((6, -16), (22, -14))], 4), last=2)
    o = c.rounded([(-569, 34), (-569, T - 31), (569, T - 31), (569, 34)], (36, 0, 0, 36), lod(4, 2, 1, 0))
    part('Box02__rubber', 'Rubber', loop([screen(x, v, 7) for x, v in o], 5, 5), last=0)
    part('Box02__seal', 'Rubber', rod([screen(-592, -8, 18), screen(592, -8, 18)], 9, 6), last=1)
    if L == 0:
        part('SCREEN__pane', 'Glass', sheet([[screen(u * 572, v, 0) for u in (-1, 0, 1)] for v in (30, T - 28)], 3))
    for s in both:
        part(lr('Box02__hinge', s), 'Paint', strip([screen(s * 603, 70), screen(s * 603, 20), (s * 603, 960, 838), (s * 603, 912, 862)], 34, 7), turned([(20, 0), (20, 10), (12, 14), (0, 14)], (s * 606, 926, 856), (s, 0, 0), 10), last=2)
        part(lr('Box02__wing', s), 'Steel', rod([(s * 626, 950, 850), (s * 624, 926, 856), (s * 626, 902, 862)], 6, 6), last=0)
        x = s * 300
        part(lr('Box02__motor', s), 'Black', turned([(0, -20), (38, -18), (42, -6), (42, 40), (36, 52), (0, 54)], screen(x, 40, -20), -c.AHEAD, 14), last=1)
        p0, p1 = screen(x, 36, 14), screen(x - 200, 86, 12)
        part(lr('Box02__wiper', s), 'Black', turned([(11, -10), (11, 8), (0, 10)], p0, c.AHEAD, 8), rod([p0 + c.AHEAD * 6, p1 + c.AHEAD * 8], 4, 5), band([screen(x - 200 - 112, 62, 9), screen(x - 200 + 112, 110, 9)], 5, 12, c.AHEAD), last=0)
        # trafficators, folded in, beside the posts
        part(lr('Box02__signal', s), 'Paint', strip([(s * 628, 1070, 772), (s * 628, 1296, 628)], 34, 26, up=(1, 0, 0)), rod([(s * 598, 1110, 744), (s * 622, 1110, 744)], 9, 6), rod([(s * 598, 1250, 655), (s * 622, 1250, 655)], 9, 6), last=1)
        part(lr('Box02__catch', s), 'Paint', strip([screen(s * 560, T - 14, 14), screen(s * 560, T + 10, 18), screen(s * 560, T + 16, 0)], 24, 4, up=(1, 0, 0)), last=0)
    m = a((-748, 1150, 700))
    part('Box02__mirrorarm', 'Black', rod([(-612, 926, 856), (-650, 990, 830), m + a((26, -40, 26)), m + a((0, 0, 12))], 6.5, 7), last=1)
    part('Box02__mirror', 'Paint', turned([(0, 16), (38, 12), (62, 4), (64, -2), (60, -6), (0, -6)], m, (0.1, 0.05, 1), 18), last=2)
    part('Box02__glass', 'Lens', turned([(0, 9), (56, 8), (59, 5), (0, 5)], m, (-0.1, -0.05, -1), 18), last=1)
    # the tank's filler cap
    p = bonnet(392, 1040, 0)
    part('Rectangle03__ring', 'Paint', turned([(64, -6), (62, 5), (50, 9), (46, 26), (40, 28), (40, 0)], p, c.UP, 18), last=1)
    part('Cylinder04__cap', 'Paint', turned([(43, 26), (55, 30), (57, 40), (55, 56), (46, 62), (0, 66)], p, c.UP, 18), last=2)
    part('Cylinder04__ear', 'Steel', rod([p + c.UP * 34 + a((52, 0, 0)), p + c.UP * 40 + a((74, 0, 0)), p + c.UP * 22 + a((80, 0, 6))], 6, 6), last=0)

    # ================= the axles
    part('AXIS00__beam', 'Chassis', *[rod([(-596, y, 1420), (596, y, 1420)], 30, 10) for y in (344, 442)], *[x for s in both for x in (strip([(s * 610, y, 1428) if i == 0 else (s * 650, y - 6, 1322) for i in (0, 1)], 46, 22) for y in (344, 442))],
         *[rod([(s * 650, 300, 1330), (s * 650, 470, 1326)], 20, 8) for s in both], last=2)
    part('AXIS00__steering', 'Chassis', rod([(-640, 396, 1250), (-200, 404, 1300), (640, 396, 1250)], 11, 7), box(-250, -170, 380, 480, 1290, 1370), last=1)
    part('AXIS00__shocks', 'Chassis', *[rod([(s * 600, 320, 1386), (s * 580, 640, 1440)], 24, 8) for s in both], last=1)
    part('AXIS01__tubes', 'Chassis', *[rod([(s * 90, 416, -1300), (s * 600, 412, -1262)], 34, 10) for s in both], last=2)
    part('AXIS01__case', 'Chassis', turned([(0, -170), (70, -160), (120, -90), (132, 0), (120, 120), (96, 210), (0, 215)], (0, 416, -1330), (0, 0, 1), 16), last=2)
    part('AXIS01__gears', 'Chassis', *['loft([(0,rect2d(120,196,r=56,segs=%d)),(52,rect2d(130,206,r=60,segs=%d))]) | rot(90,0,0) | move%s' % (lod(4, 2, 1, 1), lod(4, 2, 1, 1), pt((s * 616 - 26, 392, -1258))) for s in both], last=2)
    part('AXIS01__arms', 'Chassis', *[strip([(s * 560, 404, -1240), (s * 470, 384, -760)], 84, 12) for s in both], last=1)

    # ================= the canvas top
    n = lod(17, 10, 7, 5)
    if L < 2:
        zs = [582, 562, 470, 350, 200, 60, -60, -150, -240, -380, -500, -540, -566, -592, -650, -705, -762, -800] if L == 0 else [582, 560, 300, 0, -150, -350, -540, -592, -680, -762, -800]
    else:
        zs = [575, -150, -540, -592, -762, -800] if L == 2 else [575, -150, -566, -762]
    rows = []
    for i, z in enumerate(zs):
        q = c.hoop(z, n)
        if i == 0 and L < 2:                                                # turned down over the windscreen's upper edge
            q = np.stack((q[:, 0] + 2, q[:, 1] - 34 * np.clip((q[:, 1] - 1380) / 60, 0, 1)), 1)
        rows.append(np.stack((q[:, 0], q[:, 1], np.full(len(q), float(z))), 1))
    for t in lod(np.linspace(0, 1, 9)[1:], (0.3, 0.6, 1), (0.5, 1), (1,)):
        zc = c.CORNER + t * (c.lean(1470) - c.CORNER)
        q = c.hoop(zc, n, low=984.0)
        rows.append(np.stack((q[:, 0], q[:, 1], c.CORNER + t * (a([c.lean(y) for y in q[:, 1]]) - c.CORNER)), 1))
    rows = a(rows)
    if L < 2:
        rows[1:, 1:, :] += (c.pushed(rows, 1.0) - rows)[1:, 1:] * c.folds(rows)[1:, 1:, None]
    G = np.concatenate((rows, (rows * (-1, 1, 1))[:, -2::-1]), 1)
    part('strecha__canvas', 'Canvas', sheet(c.pushed(G, -2), 4))
    # the back: from the last hoop's roof down to the hem
    ring = G[-1]
    k_ = min(int(np.argmax(ring[:, 1] > ring[:, 1].max() - 34)), n - 2)      # where the roof begins
    B = []
    for i in range(k_):                                                     # rows from the hem up: their ends lie on the hoop, the last one is its roof
        u = np.linspace(0, 1, len(ring) - 2 * k_)
        P = ring[i] + (ring[-1 - i] - ring[i]) * u[:, None]
        sag = np.sin(np.pi * u) * np.sin(np.pi * i / k_)
        P[:, 2] += sag * -10 + (6 * np.sin(9 * u + i) * sag if L == 0 else 0)
        B.append(P)
    B.append(ring[k_:len(ring) - k_])
    part('strecha__back', 'Canvas', sheet(B, 4))
    slope = lambda x, y, h=0.0: a((x, y, c.lean(y))) + a((0, 0.49, -0.872)) * h      # noqa: E731
    part('strecha__window', 'Window', *[sheet([[slope(x, y, 14) for x in (q0, q1)] for y in (1236, 1352)], 3) for q0, q1 in ((-196, -14), (14, 196))], last=2)
    part('strecha__edging', 'Leather', *[loop([slope(x, y, 16) for x, y in ((q0, 1236), (q1, 1236), (q1, 1352), (q0, 1352))], 5, 4) for q0, q1 in ((-196, -14), (14, 196))], last=0)
    part('plachetka__roll', 'Canvas', rod([slope(x, 1398 - 6 * (x / 230) ** 2, 30) for x in np.linspace(-232, 232, lod(7, 4, 2, 2))], 27, 10), last=2)
    part('plachetka__ties', 'Leather', *[loop([slope(x, 1397, 30) + a((0, 29 * np.cos(t), 29 * np.sin(t))) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)], 4, 4) for x in (-160, 160)], last=0)
    part('strecha__seams', 'Canvas', *[rod(rows[2:, k] * a((s, 1, 1)) + a((0, 3, 0)), 4, 4) for s in both for k in (n - 6,)], last=0)
    part('strecha__bows', 'Steel', *[rod(np.vstack(([[570, W + 4, max(z, -800) if z > -1000 else -1270]], [[q[0], q[1], z] for q in c.hoop(z, lod(8, 6, 5, 4), 13.0, low=1300.0)], [[-q[0], q[1], z] for q in c.hoop(z, lod(8, 6, 5, 4), 13.0, low=1300.0)[-2::-1]], [[-570, W + 4, max(z, -800) if z > -1000 else -1270]])) if z != -150 else
                                          np.vstack(([[570, W + 4, -790]], [[q[0], q[1], z] for q in c.hoop(z, lod(8, 6, 5, 4), 13.0, low=1440.0)], [[-q[0], q[1], z] for q in c.hoop(z, lod(8, 6, 5, 4), 13.0, low=1440.0)[-2::-1]], [[-570, W + 4, -790]])), 10, 5) for z in c.BOWS], last=1)
    part('strecha__header', 'Wood', box(-575, 575, 1412, 1434, 500, 556), last=1)
    # the hem's tabs, each over a hook of the body
    hooks = [((s * 592, 966, z), (s, 0, 0)) for s in both for z in (-850, -1030, -1210, -1390)] + [(rear(x, 6, 2), c.BACK) for x in (-440, -220, 0, 220, 440)]
    part('telo__hooks', 'Steel', *[turned([(10, -2), (9, 5), (0, 6)], p_, to, 6, exactly=6) for p_, to in hooks],
         *[rod([a(p_) + a(to) * 2 + a((0, 8, 0)), a(p_) + a(to) * 20 + a((0, 6, 0)), a(p_) + a(to) * 20 + a((0, -10, 0))], 3.6, 5) for p_, to in hooks], last=0)
    tabs = [[(s * 611, 1046, z), (s * 614, 1010, z), (s * 612, 976, z), (s * 614, 950, z)] for s in both for z in (-850, -1030, -1210, -1390)]
    tabs += [[slope(x, 1052, 8), slope(x, 1016, 8), rear(x, 2, 20), rear(x, 26, 24)] for x in (-440, -220, 0, 220, 440)]
    part('strecha__tabs', 'Leather', *[band(p_, 26, 4, (s_[0], 0.0, s_[2])) for p_, s_ in zip(tabs, [h_[1] for h_ in hooks])], last=0)

    # ================= the top folded down: the cloth in folds round the rear, the hoops and their irons lying on the body
    path = [(-556, 1046, -800), (-556, 1056, -1000), (-554, 1070, -1220), (-546, 1088, -1390), (-518, 1100, -1476), (-450, 1106, -1510), (-250, 1106, -1516), (0, 1104, -1518)]
    path = np.vstack((path, (a(path, float) * (-1, 1, 1))[-2::-1]))
    P = c.spline(path, lod(41, 19, 11, 7))
    size = np.interp(np.abs(np.linspace(-1, 1, len(P))), (0, 0.50, 0.58, 0.68, 0.80, 1), (1.0, 1.0, 0.92, 0.66, 0.50, 0.34))
    t = np.linspace(0, 2 * np.pi, lod(24, 14, 8, 6), endpoint=False)
    D = np.gradient(P, axis=0)
    D /= np.linalg.norm(D, axis=1)[:, None]
    rows = []
    for i, (p_, d_, k) in enumerate(zip(P, D, size)):
        out_ = np.cross(d_, (0, 1.0, 0))
        out_ /= np.linalg.norm(out_)
        far = np.abs(P[i] - P[len(P) // 2])[0] / 90
        w = 0.5 * np.sin(far * 0.9) + 0.3 * np.sin(far * 2.3 + (P[i][0] > 0))
        r_ = 1 + (0.12 * np.sin(5 * t + 0.8 + w) if L < 2 else 0 * t)
        rows.append([p_ + out_ * (66 * k * r_[j] * np.cos(t[j])) + a((0, 1, 0)) * (82 * k * r_[j] * np.sin(t[j]) + 14 * (1 - k)) for j in range(len(t))])
    cloth = a(rows)
    ends = [[m_ + (p_ - m_) * 0.1 for p_ in q] for q, m_ in ((rows[i], np.mean(rows[i], 0)) for i in (0, -1))]
    rows = ends[:1] + rows + ends[1:]
    part('Box33__bundle', 'Canvas', 'sheet([%s],t=1,closed=true)' % ','.join(pts(q) for q in rows))
    straps = []
    for x in (-430, -150, 150, 430):
        i = int(np.argmin(np.abs(P[:, 0] - x)))
        m_ = cloth[i].mean(0)
        r_ = a([np.linalg.norm(q - m_) for q in cloth[i]])
        hold = np.interp(t, t, r_) * 0.45 + 0.55 * r_.max()                 # pulled tight over the folds' tops
        turn_ = cloth[i] - m_
        straps.append(loop((m_ + turn_ / r_[:, None] * (hold[:, None] + 3))[::lod(2, 1, 1, 1)], 6, 4))
    part('Box33__straps', 'Leather', *straps, last=1)
    hoops = [[(s_ * 556, W + 16 + d, -790), (s_ * 556, y0_, -1050), (s_ * 552, y1_, -1330), (s_ * 520, y1_ + 4, zz)] for d, y0_, y1_, zz in ((0, 1080, 1130, -1372), (14, 1112, 1166, -1396), (28, 1144, 1196, -1424)) for s_ in (1,)]
    part('Box33__bows', 'Steel', *[rod(np.vstack((h_, (a(h_, float) * (-1, 1, 1))[::-1])), 10, 6) for h_ in hoops], last=1)
    part('Box33__irons', 'Steel', *[x for s in both for x in (strip([(s * 566, W + 20, -780), (s * 566, 1196, -1340)], 24, 6), strip([(s * 574, 1150, -1300), (s * 574, 1054, -720)], 24, 6), strip([(s * 566, 1054, -720), (s * 566, 1176, -1180)], 24, 6))],
         *[turned([(12, -5), (12, 8), (0, 11)], (s * 574, y, z), (s, 0, 0), 8) for s in both for y, z in ((1026, -796), (1125, -1096), (1057, -732), (1147, -1284), (1171, -1164))], last=1)

    # ================= about their own frames: the wheels (outside to the left), the brake drum, the steering wheel
    o_ = (-1, 0, 0)
    half_ = [(215, 50), (223, 57), (246, 65), (286, 70), (326, 68), (350, 61), (363, 52), (369, 43), (371, 22)]
    if L:
        half_ = lod(0, [(215, 50), (250, 66), (318, 69), (360, 55), (370, 40)], [(215, 50), (286, 70), (370, 44)], [(215, 58), (370, 50)])
    prof = half_ + [(r, -w) for r, w in half_[::-1]]
    sides = lod(32, 20, 13, 10)
    part('WHEEL__tire', 'Rubber', turned(prof + prof[:1], (0, 0, 0), o_, exactly=sides))
    part('WHEEL__rim', 'Paint', turned([(214, 52), (226, 58), (230, 53), (220, 45), (207, 38), (197, 16), (197, -16), (207, -38), (220, -45), (230, -53), (226, -58), (214, -52), (191, -14), (191, 14), (214, 52)], (0, 0, 0), o_, exactly=sides), last=1)
    face = lod([(196, 6), (188, 22), (172, 36), (152, 43), (134, 40), (123, 29), (112, 25), (40, 25)], [(196, 6), (180, 32), (152, 43), (124, 28), (40, 25)], [(216, 10), (152, 43), (120, 27), (0, 27)], [(216, 10), (150, 40), (0, 30)])
    disc = turned([(r, w - 7) for r, w in face[::-1]] + face, (0, 0, 0), o_, exactly=lod(30, 20, 13, 10))
    if L < 2:                                                               # an opening with five lobes between the bolts
        ts = np.linspace(0, 2 * np.pi, lod(40, 20, 0, 0), endpoint=False)
        star = [((75 - 17 * np.cos(5 * q)) * np.cos(q), (75 - 17 * np.cos(5 * q)) * np.sin(q)) for q in ts]
        disc += ' | cut(side([%s],-80,80))' % ','.join('(%s,%s)' % (f(p_), f(q)) for p_, q in star)
    part('WHEEL__disc', 'Paint', disc)
    ring = [(102 * np.cos(q), 102 * np.sin(q)) for q in np.radians(np.arange(5) * 72)]
    part('WHEEL__nuts', 'Steel', *[turned([(0, 15), (11, 14), (15, 4), (16, -2)], (-25, y, z), o_, 6, exactly=6) for z, y in ring], last=0)
    part('DRUM__drum', 'Chassis', turned([(0, 14), (92, 14), (112, 6), (116, -8), (116, -62), (124, -66), (124, -74), (0, -74)], (0, 0, 0), o_, 16), last=1)
    part('DRUM__hub', 'Paint', turned([(56, 10), (54, 26), (40, 34), (36, 58), (30, 66), (0, 68)], (0, 0, 0), o_, 14), last=1)
    part('DRUM__nut', 'Steel', turned([(17, 64), (17, 78), (10, 82), (0, 82)], (0, 0, 0), o_, 6, exactly=6), last=0)
    part('SPARE__clamp', 'Steel', turned([(30, 22), (30, 32), (12, 36), (12, 56), (0, 58)], (0, 0, 0), o_, 10), rod([(-46, -52, 0), (-46, 52, 0)], 8, 6), last=1)
    n = lod(34, 20, 12, 8)
    part('SWHEEL__rim', 'Black', 'sweep(circle2d(12,segs=%d),%s,closed=true)' % (lod(8, 5, 4, 3), pts([(207 * np.sin(t), 207 * np.cos(t), 0) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)])))
    part('SWHEEL__spokes', 'Black', *[rod([(r * np.sin(t), r * np.cos(t), z) for r, z in ((24, 30), (90, 24), (160, 8), (205, 0))], 8, 7) for t in np.radians((-60, 60, 180))], last=2)
    part('SWHEEL__hub', 'Black', turned([(0, -4), (24, -2), (36, 6), (40, 18), (38, 34), (26, 48), (26, 90), (0, 90)][::-1], (0, 0, 0), (0, 0, 1), 16), last=2)
