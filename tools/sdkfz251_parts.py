"""The list of parts of the Sd.Kfz. 251 Ausf. C (tools/sdkfz251_source.py has the measures and explains the axes and the plates; the helpers are citroen_source.py's)."""
import numpy as np

both = (1, -1)
# Small and thin parts that build_sdkfz251.py lays out itself: Sculta's own layout of them would take long and waste room
PLAIN = set('telo__bolts telo__visorbolts telo__hooks telo__hinges telo__inbolts FWHEEL__nuts WHEELO__nuts WHEELI__rivets SPROCKET__bolts SPROCKET__rollers zaddver1__hinges zaddvere__hinges '
            'FLOOR__battens FLOOR__lockerhooks'.split())


def parts(c, L, part):
    box, rod, strip, turned, sheet, f, pt, pts, seg = c.box, c.rod, c.strip, c.turned, c.sheet, c.f, c.pt, c.pts, c.seg
    a, pl, hull, side_x = np.array, c.PLATES, c.hull_of, c.side_x
    lod = lambda *v: v[L]                                                   # noqa: E731
    up, right, ahead = (0, 1, 0), (1, 0, 0), (0, 0, 1)

    def span(x0, x1, *rest):
        return box(*sorted((x0, x1)), *rest)

    def loop(P, r, n):
        return 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (f(r), seg(n), pts(P))

    def ball(at, r, n=10):
        return 'sphere(%s,segs=%d,rings=%d) | move%s' % (f(r), seg(n), lod(7, 4, 3, 3), pt(at))

    def bolt(at, to, r=8, h=6):
        return turned([(0, h), (r * 0.8, h), (r, h * 0.55), (r, -2)], at, to, 6, exactly=6)

    def ring(at, r, thick, n=16, to=right, k=6):
        """A ring of round wire about `to`."""
        t = np.asarray(to, float)
        u = np.cross(t, up if abs(t[1]) < 0.9 else ahead)
        u /= np.linalg.norm(u)
        w = np.cross(t, u)
        return loop([a(at) + r * (np.cos(q) * u + np.sin(q) * w) for q in np.linspace(0, 2 * np.pi, seg(n), endpoint=False)], thick, k)

    def on(plate, **k):
        return pl[plate].at(**k)

    def grab(p, q, out, r=7, h=36):
        """A handle of round steel from p to q, standing out along `out`."""
        p, q, out = a(p, float), a(q, float), a(out, float)
        d = (q - p) / np.linalg.norm(q - p) * min(16, h)
        return rod([p - out * 2, p + out * (h - 12), p + d + out * h, q - d + out * h, q + out * (h - 12), q - out * 2], r, 6)

    # ================= the hull: one plate for each piece of armour
    groups = {'side': ('cab', 'side'), 'low': ('low',), 'corner': ('corner', 'cornerlow'), 'bonnetside': ('bonnetside', 'step', 'step2'), 'under': ('under', 'under2', 'under3', 'under4')}
    for k in 'RL':
        for name, which in groups.items():
            part('telo__%s%s' % (name, k), 'Paint', *[pl[w + k].solid() for w in which])
    part('telo__glacis', 'Paint', pl['glacis'].solid())
    part('telo__roof', 'Paint', pl['roof'].solid())
    part('telo__bonnet', 'Paint', pl['bonnet'].solid())
    part('telo__nose', 'Paint', pl['nose'].solid(), pl['noselow'].solid())
    # what is below: the frame's front, the tub between the tracks
    part('telo__chassis', 'Chassis', c.cutter([(2425, 372), (1700, 292), (700, 250), (700, 590), (2470, 556)], -440, 440))
    part('telo__tub', 'Chassis', c.cutter([(790, 250), (-2160, 250), (-2330, 385), (790, 385)], -550, 550), *[c.cutter([(790, 384), (-2329, 384), (-2370, 420), (-2378, 622), (790, 622)], *sorted((s * 538, s * 550))) for s in both],
         c.cutter([(-2329, 384), (-2370, 420), (-2378, 480), (-2364, 480), (-2357, 420), (-2316, 384)], -540, 540), box(-600, 600, 384, 800, 640, 868))
    # weld seams along the edges
    C = c.CORNER
    seams = [('roof front', 'glacis'), ('glacis', 'knee front'), ('knee front', 'knee rear'), ('roof rear', 'knee rear'), ('knee rear', 'tub rear'), ('knee rear', 'door knee'), ('fold', 'knee front'), ('nose wide', 'fold'),
             ('bonnet front', 'bonnet rear'), ('bonnet rear', 'glacis'), ('bonnet rear', 'fold'), ('bonnet front', 'nose wide'), ('nose wide', 'nose low')]
    part('telo__welds', 'Paint', *[rod([C[p] * (s, 1, 1), C[q] * (s, 1, 1)], 5.5, 5) for p, q in seams for s in both], *[rod([C[p] * (1, 1, 1), C[p] * (-1, 1, 1)], 5.5, 5) for p in ('roof front', 'glacis', 'bonnet rear', 'bonnet front', 'nose low')], last=0)
    # bolts: along the joint between the front and the rear half of the hull, below the knee, on the bonnet and the nose
    B = []
    for k in 'RL':
        B += [bolt(on('side' + k, y=y, z=z), pl['side' + k].n) for z in (-46, 6) for y in np.linspace(1240, 1610, 6)]
        B += [bolt(on('low' + k, y=y, z=z), pl['low' + k].n) for z in (-46, 6) for y in np.linspace(850, 1160, 5)]
        B += [bolt(on('low' + k, y=1172, z=z), pl['low' + k].n, 7, 5) for z in np.linspace(560, -2180, 19)]
        B += [bolt(on('corner' + k, x=x * (1 if k == 'R' else -1), y=y), pl['corner' + k].n) for x, y in ((560, 1590), (590, 1440), (620, 1280), (860, 1235), (740, 1235))]
        B += [bolt(on('bonnetside' + k, y=float(np.interp(z, (600, 2220), (1420, 1160))) - 26, z=z), pl['bonnetside' + k].n, 7, 5) for z in np.linspace(720, 2140, 9)]
    B += [bolt(on('nose', x=x, y=y), pl['nose'].n) for s in both for x, y in ((s * 500, 905), (s * 466, 720), (s * 424, 590), (s * 220, 585), (s * 372, 1120), (s * 130, 1132))]
    B += [bolt(on('glacis', x=x, y=1432), pl['glacis'].n) for x in np.linspace(-560, 560, 9)]
    B += [bolt((x, c.ROOF, z), up) for x in np.linspace(-540, 540, 7) for z in (424, -152)]
    part('telo__bolts', 'Paint', *B, last=0)

    # ---- the bonnet's two flaps with their hinges, handles and stops
    n = pl['bonnet'].n
    flap = lambda s, out, t: pl['bonnet'].cut([(s * 5, None, 900), (s * 372, None, 900), (s * 292, None, 1880), (s * 5, None, 1880)], t, out)      # noqa: E731
    part('telo__flaps', 'Paint', *[flap(s, 9, 14) for s in both], last=2)
    P = lambda x, z, h=0.0: on('bonnet', x=x, z=z, h=h)                       # noqa: E731
    part('telo__flapfit', 'Paint', *[q for s in both for z in (1030, 1740) for q in (
        rod([P(s * float(np.interp(z, (900, 1880), (380, 300))), z - 44, 12), P(s * float(np.interp(z, (900, 1880), (380, 300))), z + 44, 12)], 10, 6),
        pl['bonnet'].cut([(s * float(np.interp(z, (900, 1880), (380, 300))) + d, None, z + e) for d in (-64, 40) for e in (-30, 30)], 5, 13))], last=1)
    part('telo__flapgrips', 'Steel', *[grab(P(s * 60, 1800, 9), P(s * 190, 1800, 9), n, 6, 30) for s in both], last=1)
    part('telo__cap', 'Paint', turned([(0, 22), (30, 22), (40, 15), (40, -3)], P(0, 1985), n, 16), turned([(0, 27), (9, 27), (9, 20)], P(0, 1985), n, 6), last=2)
    part('telo__lifting', 'Paint', *[ring(P(s * 330, 2060, 18), 17, 6, 10, (0, 0, 1)) for s in both], last=1)

    # ---- visors: two in front, one on each side, all shut
    def visor(plate, at, u, v, wide, high, lid=26):
        """A frame on the plate, the thick lid on it that hangs from above, its slit and its hinges. u, v: across and up along the plate."""
        n_ = pl[plate].n
        at = on(plate, **at)
        q = lambda x, y, h: at + u * x + v * y + n_ * h                       # noqa: E731
        w, k = wide / 2, high / 2
        frame = [hull([q(x, y, h) for x in (x0, x1) for y in (y0, y1) for h in (-3, 12)]) for x0, x1, y0, y1 in ((-w - 20, w + 20, k, k + 20), (-w - 20, w + 20, -k - 20, -k), (-w - 20, -w, -k, k), (w, w + 20, -k, k))]
        lid_ = hull([q(x, y, h) for x, y in ((-w, -k), (w, -k), (w, k), (-w, k)) for h in (-2,)] + [q(x * 0.93, y, h) for x, y, h in ((-w, -k + 9, lid), (w, -k + 9, lid), (w, k - 12, lid - 6), (-w, k - 12, lid - 6))])
        slit = hull([q(x, y - 6, h) for x in (-w * 0.55, w * 0.55) for y in (-6, 6) for h in (lid - 9, lid + 1.5)])
        hinge = [rod([q(x - 24, k + 6, 16), q(x + 24, k + 6, 16)], 9, 6) for x in (-w * 0.6, w * 0.6)] + [hull([q(x + d, y, h) for d in (-14, 14) for y in (k - 34, k + 6) for h in (lid - 10, lid)]) for x in (-w * 0.6, w * 0.6)]
        grip = [grab(q(-w * 0.3, -k + 24, lid - 1), q(w * 0.3, -k + 24, lid - 1), n_, 5, 18)]
        screws = [bolt(q(x, y, 12), n_, 6, 4) for x in (-w - 10, -w / 3, w / 3, w + 10) for y in (-k - 10, k + 10)]
        return frame, [lid_], [slit], hinge + grip, screws
    V = [visor('glacis', dict(x=s * 322, y=1538), a((1.0, 0, 0)), np.cross((-1.0, 0, 0), pl['glacis'].n), 268, 112) for s in both]
    V += [visor('cab' + k, dict(y=1548, z=262), a((0, 0, 1.0)), a((-s * abs(pl['cab' + k].n[1]), abs(pl['cab' + k].n[0]), 0)), 214, 104) for k, s in (('R', 1), ('L', -1))]
    part('telo__visorframes', 'Paint', *[x for v in V for x in v[0]], last=1)
    part('telo__visors', 'Paint', *[x for v in V for x in v[1]])
    part('telo__slits', 'Black', *[x for v in V for x in v[2]], last=2)
    part('telo__visorfit', 'Paint', *[x for v in V for x in v[3]], last=1)
    part('telo__visorbolts', 'Paint', *[x for v in V for x in v[4]], last=0)

    # ---- on the roof: the edge of the open part, the shield's rail
    R = c.ROOF
    part('telo__rim', 'Paint', *[span(s * 566, s * 606, R - 12, R - 1, -2338, c.CAB) for s in both], box(-566, 566, R - 14, R + 7, c.CAB - 8, c.CAB + 34), last=2)
    part('telo__rearbeam', 'Paint', box(-520, 520, R - 52, R - 4, -2392, -2352), last=2)
    part('telo__hooks', 'Paint', *[x for s, k in ((1, 'R'), (-1, 'L')) for z in np.linspace(-300, -2220, 9) for x in (
        rod([on('side' + k, y=1622, z=z - 16), on('side' + k, y=1622, z=z - 16, h=12), on('side' + k, y=1608, z=z, h=17), on('side' + k, y=1622, z=z + 16, h=12), on('side' + k, y=1622, z=z + 16)], 4, 5),)], last=0)
    # the swinging arm for the second machine gun, on the beam at the rear
    part('telo__arm', 'Paint', turned([(26, -60), (26, 22), (20, 30), (20, 64), (0, 70)], (0, R, -2372), up, 12), rod([(0, R + 46, -2372), (0, R + 58, -2300), (0, R + 58, -1990)], 15, 8),
         rod([(0, R - 30, -2350), (0, R + 44, -2120)], 9, 6), turned([(20, -26), (20, 16), (12, 18), (12, 44), (0, 44)], (0, R + 58, -1990), up, 10), last=2)
    part('telo__armfork', 'Steel', strip([(-26, R + 138, -1990), (-26, R + 104, -1990), (0, R + 98, -1990), (26, R + 104, -1990), (26, R + 138, -1990)], 26, 6, up=ahead), last=1)
    part('telo__steps', 'Paint', *[grab(on('low' + k, y=1010, z=z0), on('low' + k, y=1010, z=z0 - 150), pl['low' + k].n, 8, 44) for k, z0 in (('R', 500), ('L', 500))],
         *[grab(on('cab' + k, y=1330, z=z0), on('cab' + k, y=1330, z=z0 - 150), pl['cab' + k].n, 8, 38) for k, z0 in (('R', 420), ('L', 420))], last=1)

    # ---- the nose: tow hooks, the crank's hole, the plate, the opening for the air below the bonnet
    n = pl['nose'].n
    N = lambda x, y, h=0.0: on('nose', x=x, y=y, h=h)                         # noqa: E731
    part('telo__port', 'Paint', turned([(0, 13), (44, 13), (56, 8), (56, -3)], N(0, 852), n, 18), *[bolt(N(42 * np.cos(q), 852 + 42 * np.sin(q), 12), n, 6, 5) for q in np.linspace(0.5, 0.5 + 2 * np.pi, 6, endpoint=False)], last=1)
    part('telo__crank', 'Black', turned([(24, 4), (24, -4), (0, -4)], N(0, 612, 1), n, 10), last=1)
    part('telo__crankring', 'Paint', turned([(25, -3), (25, 8), (34, 8), (37, -3), (25, -3)], N(0, 612), n, 14), last=1)
    part('telo__plate', 'Plate', pl['nose'].cut([(x, y, None) for x in (-196, 196) for y in (664, 744)], 5, 7), last=3)
    part('telo__towhooks', 'Paint', *[x for s in both for x in (
        c.cutter([(2466, 548), (2512, 540), (2546, 508), (2540, 470), (2512, 452), (2486, 462), (2494, 480), (2512, 480), (2516, 500), (2500, 514), (2440, 512), (2436, 424), (2410, 420), (2410, 548)], *sorted((s * 372, s * 394))),
        span(s * 356, s * 410, 420, 546, 2424, 2458 - 14))], last=2)
    part('telo__bumper', 'Chassis', rod([(-520, 470, 2400), (-470, 470, 2448), (470, 470, 2448), (520, 470, 2400)], 22, 8), last=2)
    # the shaded gap where the air leaves the engine room, over each step
    part('telo__vents', 'Black', *[pl['under4' + k].cut([(None, y, z) for y, z in ((900, 1080), (900, 860), (730, 1010), (730, 860))], 6, 4) for k in 'RL'], last=1)
    part('telo__ventribs', 'Paint', *[pl['under4' + k].cut([(None, y, z + d) for y in (735, 896) for d in (-7, 7)], 8, 16) for k in 'RL' for z in (900, 950, 1000)], last=0)

    # ---- the blackout lamp on the bonnet's left edge
    q = on('bonnetsideL', y=1130, z=2060)
    head = q + (-34, 92, 26)
    part('telo__notek', 'Paint', 'loft([(0,rect2d(16,70,r=6,segs=1)),(16,rect2d(34,122,r=14,segs=1)),(72,rect2d(50,140,r=20,segs=2)),(120,rect2d(40,150,r=16,segs=1)),(158,rect2d(12,136,r=5,segs=1))]) | rot(0,90,0) | move%s' % pt((head[0], head[1], head[2] - 80)) if L < 2 else span(head[0] - 70, head[0] + 70, head[1] - 20, head[1] + 20, head[2] - 80, head[2] + 70), last=2)
    part('telo__notekfoot', 'Paint', rod([q - (0, 6, 0), q + (-22, 14, 0), (head[0], head[1] - 14, head[2] - 16)], 10, 6), turned([(26, -3), (26, 7), (0, 9)], q, pl['bonnetsideL'].n, 10), last=1)

    # ================= the sheets over the wheels and the tracks
    def bent(P, t):
        """The outline P (Z, Y) moved t inwards (down), and for each point the way out."""
        P = a(P, float)
        d = np.diff(P, axis=0)
        n_ = np.stack((d[:, 1], -d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]        # (the path runs to the rear: up is out)
        m = np.concatenate((n_[:1], n_[:-1] + n_[1:], n_[-1:]))
        k = np.concatenate(([1], 1 + (n_[:-1] * n_[1:]).sum(1), [1]))
        return P - t * m / k[:, None]

    def cover(path, s, inner, lip=46, wide=c.WIDE):
        """The sheet along the path from the hull to its turned-down edge."""
        P, Q, S = bent(path, 3), bent(path, 12), bent(path, lip)
        rows = []
        for p, q_, r, o in zip(P, Q, S, path):
            x = inner(*o)
            rows.append([(s * x, p[1], p[0]), (s * (wide - 14), p[1], p[0]), (s * (wide - 3), q_[1], q_[0]), (s * (wide - 3), r[1], r[0])])
        if L > 1:
            rows = [[r[0], (s * (wide - 3), *r[1][1:]), r[3]] for r in rows]
        return sheet(rows, 5)

    def bead(path, s, lip=46, wide=c.WIDE):
        return rod([(s * (wide - 4), y, z) for z, y in bent(path, lip)], 6, 5)
    under = lambda z, y: 440.0 if y < 780 else max(440.0, side_x(y) - 60 if z < 1100 else 470.0)      # noqa: E731
    at_hull = lambda z, y: side_x(y) - 12                                    # noqa: E731
    for s, k, wing, tail in ((1, 'R', 'Mesh04', 'Mesh01'), (-1, 'L', 'Line01', 'Line03')):
        part(wing + '__wing', 'Paint', cover(c.WING, s, under))
        part(wing + '__bead', 'Paint', bead(c.WING, s), last=1)
        part(wing + '__stays', 'Paint', *[strip([(s * 470, 893 - 8, z), (s * 470, 893 - 60, z), (s * (c.WIDE - 40), 893 - 14, z)], 34, 5, up=ahead) for z in (2240, 1950)], last=1)
        part(wing + '__tread', 'Paint', *[box(*sorted((s * 520, s * 900)), 604, 611, z - 9, z + 9) for z in np.linspace(1310, 1570, 6)], last=0)
        # the marker that shows the driver how wide the car is
        part(wing + '__marker', 'Paint', rod([(s * 896, 880, 2330), (s * 896, 1080, 2330)], 6, 6), ball((s * 896, 1090, 2330), 16, 10), last=1)
        part('telo__cover' + k, 'Paint', cover(c.COVER, s, at_hull))
        part('telo__coverbead' + k, 'Paint', bead(c.COVER, s), last=1)
        part('telo__coverstays' + k, 'Paint', *[strip([(s * (side_x(700) - 6), 700, z), (s * (c.WIDE - 30), 790, z)], 30, 5, up=ahead) for z in (560, -900, -1700)], last=0)
        # the box over the track's rear end: top, outer cheek, edge
        T = c.TAIL
        inner = lambda z, y: float(np.interp(z, (-2400, -2300, -1980), (556, 640, 676))) - 8      # noqa: E731
        part(tail + '__flap', 'Paint', sheet([[(s * inner(*o), p[1], p[0]), (s * (c.WIDE - 3), p[1], p[0])] for o, p in zip(T, bent(T, 3))], 5))
        part(tail + '__cheek', 'Paint', sheet([[(s * (c.WIDE - 5), y, z) for z, y in q_] for q_ in (((-1980, 802), (-2130, 776), (-2398, 518)), ((-1980, 752), (-2140, 690), (-2330, 500)))], 5))
        part(tail + '__edge', 'Paint', rod([(s * (c.WIDE - 5), y, z) for z, y in ((-1980, 752), (-2140, 690), (-2330, 500), (-2398, 518))], 6, 5), last=1)
        q_ = a((s * 730.0, 0, 0))
        board = lambda x, u, h: a((s * x, 780 - 260 * u, -2130 - 270 * u)) + a((0, 0.72, -0.69)) * h      # noqa: E731
        if s < 0:
            part(tail + '__plate', 'Plate', hull([board(x, u, h) for x in (640, 880) for u in (0.24, 0.76) for h in (3, 9)]), last=2)
        # the rear lamps on their arms
        lamp = a((s * 0.827, 0.908, -2.296)) * 1000
        root = on('cornerlow' + k, y=930, z=-2292)
        part('telo__lamparm' + k, 'Paint', rod([root - a((s * 14, 0, 0)), (lamp[0] - s * 10, 912, -2284), (lamp[0], 908, -2288)], 11, 6), turned([(0, 4), (24, 4), (24, -4)], root, pl['cornerlow' + k].n, 10), last=2)
        part('telo__lamp' + k, 'Paint', turned([(0, -46), (30, -42), (42, -26), (44, 0), (40, 8)], lamp, (0, 0, -1), 16), last=2)
        part('telo__lens' + k, 'Red', turned([(0, 14), (24, 12), (39, 5), (39, 0)], lamp, (0, 0, -1), 14), last=2)

        # ---- the three boxes for the crew's things
        B, M, H = [], [], []
        for i, (z0, z1) in enumerate(c.BOXES):
            lean = 62 if i == 0 else 0
            x0, x1, y1 = side_x(812) + 2, side_x(1112), 1112
            low = [(s * x, 811, z) for x in (x0, 905) for z in (z0 + lean, z1)]
            B.append(hull(low + [(s * x, y1, z) for x in (x1 + 1, 908) for z in (z0, z1)]))
            M.append(hull([(s * x, y, z) for (x, y) in ((x1 - 2, y1), (914, y1), (914, y1 - 26), (908, y1 - 26), (x1 - 2, y1 + 6), (912, y1 + 6)) for z in (z0 + 2, z1 - 2)]))
            for z in (z0 - 90, z1 + 90):
                H.append(strip([(s * 915, y1 + 4, z), (s * 919, y1 - 34, z), (s * 911, y1 - 62, z)], 26, 5, up=ahead))
                H.append(rod([(s * 916, y1 - 44, z - 17), (s * 926, y1 - 44, z - 17), (s * 926, y1 - 44, z + 17), (s * 916, y1 - 44, z + 17)], 4, 5))
        part('telo__boxes' + k, 'Paint', *B)
        part('telo__boxlids' + k, 'Paint', *M, last=1)
        part('telo__catches' + k, 'Steel', *H, last=0)

        # ---- headlamps, on feet on the wings
        lamp = 'f_svetlo01' if s > 0 else 'f_svetlo02'
        at = a((718.0 if s > 0 else -694.0, 991, 2108))
        part(lamp + '__case', 'Paint', turned([(0, -112), (26, -106), (56, -86), (76, -54), (85, -16), (86, 0), (0, 0)], at, ahead, 20))
        part(lamp + '__ring', 'Paint', turned([(85, -10), (92, -8), (93, 6), (86, 14), (78, 14), (78, 3), (85, -10)], at, ahead, 20), last=1)
        part(lamp + '__cover', 'Paint', turned([(0, 23), (42, 18), (79, 6), (79, 0), (0, 0)], at, ahead, 20), last=2)
        part(lamp + '__lens', 'Lens', box(at[0] - 38, at[0] + 38, at[1] - 2, at[1] + 11, at[2] + 14, at[2] + 25), last=1)
        part(lamp + '__hood', 'Paint', sheet([[(at[0] + 46 * u, at[1] + 14 - 5 * u * u, at[2] + z) for u in (-1, 0, 1)] for z in (14, 44)], 4), last=1)
        part(lamp + '__foot', 'Paint', turned([(40, -4), (38, 6), (20, 14), (17, 40)], (at[0], 893, at[2] - 30), up, 12), last=2)

    # ================= tools and stores
    def shaft(A, B, r=15):
        A, B = a(A, float), a(B, float)
        return rod([A, (A + B) / 2, B], r, 10)
    Y = lambda z: float(np.interp(z, (-60, 1000), (806, 842)))               # noqa: E731
    # right: spade and crowbar; left: sledgehammer and axe
    part('telo__spadeshaft', 'Wood', shaft((838, Y(840) + 26, 840), (838, Y(120) + 26, 120), 15), last=2)
    part('telo__spade', 'Steel', sheet([[(838 + u * w, Y(z) + 22 - 12 * (1 - u * u) + (10 if z < -40 else 0), z) for u in lod((-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 1), (-1, 1))] for z, w in ((150, 26), (96, 78), (0, 88), (-86, 82), (-130, 30))], 4),
         turned([(17, -60), (17, 60)], (838, Y(130) + 26, 140), ahead, 8), last=2)
    part('telo__crowbar', 'Steel', rod([(760, Y(880) + 34, 896), (758, Y(860) + 17, 862), (756, Y(500) + 16, 500), (756, Y(-60) + 16, -110)], 11, 6), last=1)
    part('telo__hammershaft', 'Wood', shaft((-842, Y(880) + 26, 880), (-836, Y(36) + 30, 36), 15), last=2)
    part('telo__hammer', 'Steel', turned([(0, -62), (22, -62), (28, -54), (28, -26), (22, -18), (22, 18), (28, 26), (28, 54), (22, 62), (0, 62)], (-836, Y(60) + 30, 62), right, 10), last=2)
    part('telo__axehandle', 'Wood', shaft((-748, Y(800) + 24, 800), (-742, Y(240) + 24, 240), 14), last=1)
    part('telo__axe', 'Steel', hull([(x, Y(230) + y, z) for x, y, z in ((-722, 10, 262), (-722, 40, 262), (-722, 10, 214), (-722, 40, 214), (-846 + 24, 22, 288), (-846 + 24, 28, 288), (-846 + 24, 22, 178), (-846 + 24, 28, 178), (-700, 14, 258), (-700, 36, 258), (-700, 14, 218), (-700, 36, 218))]), last=1)
    clamps = [(838, 700), (838, 300), (757, 700), (757, 60), (-840, 760), (-838, 300), (-747, 700), (-744, 360)]
    part('telo__clamps', 'Paint', *[strip([(x - 34, Y(z) + 3, z), (x - 21, Y(z) + 6, z), (x - 18, Y(z) + 38, z), (x, Y(z) + 46, z), (x + 18, Y(z) + 38, z), (x + 21, Y(z) + 6, z), (x + 34, Y(z) + 3, z)], 24, 4, up=ahead) for x, z in clamps], last=1)

    # ---- on the bonnet: a road wheel, the rolled canvas and a pick, all tied to rings
    P = lambda x, z, h=0.0: on('bonnet', x=x, z=z, h=h)                       # noqa: E731
    n = pl['bonnet'].n
    zr, r = 1128.0, 62.0
    xs = lod(np.linspace(-1, 1, 21), np.linspace(-1, 1, 11), np.linspace(-1, 1, 5), (-1, 0, 1))
    ties = (-0.62, 0.0, 0.62)

    def fat(u):
        """How thick the roll is: tight at its ties, soft between them, thinner at its ends."""
        d = min(abs(u - t) for t in ties)
        return r * (0.80 + 0.22 * (1 - np.exp(-(d / 0.10) ** 2))) * (1 - 0.25 * max(0, abs(u) - 0.86) / 0.14)
    G = []
    for u in xs:
        mid = P(352 * u, zr + 7 * np.sin(3.1 * u), 9 + fat(u) * 0.86)
        ang = np.linspace(0, 2 * np.pi, max(seg(16), 6), endpoint=False)
        G.append([mid + fat(u) * (1 + 0.035 * np.sin(5 * q + 9 * u) + 0.02 * np.sin(23 * u + 2 * q)) * (np.cos(q) * n + np.sin(q) * a((0, n[2], -n[1]))) for q in ang])
    part('Object21__roll', 'Canvas', c.tube(G))
    T_ = []
    for t in ties:
        k = fat(t) + 7
        mid = P(352 * t, zr, 9 + fat(t) * 0.86)
        T_ += [loop([mid + k * (np.cos(q) * n + np.sin(q) * a((0, n[2], -n[1]))) + (6 * np.sin(q), 0, 0) for q in np.linspace(0, 2 * np.pi, seg(14), endpoint=False)], 6.5, 6)]
        T_ += [rod([mid + k * a((0, n[2], -n[1])) * s * 0.7 - n * k * 0.55, P(352 * t + 8 * s, zr - s * 96, 20)], 6, 5) for s in both]
        T_ += [ball(mid + n * (k + 5), 13, 7), rod([mid + n * (k + 6), mid + n * (k + 9) + (22, 0, 16), mid + n * (k - 14) + (36, 0, 40)], 5.5, 5), rod([mid + n * (k + 6), mid + n * (k + 8) + (-20, 0, 18), mid + n * (k - 12) + (-30, 0, 38)], 5.5, 5)]
    part('Object21__ropes', 'Rope', *T_, last=1)
    part('telo__eyes', 'Paint', *[ring(P(352 * t + 8 * s, zr - s * 98, 19), 12, 4, 8) for t in ties for s in both], last=0)
    part('Object21__shaft', 'Wood', rod([P(-300, 1010, 28), P(330, 1002, 28)], 16, 8), last=2)
    part('Object21__shaftclips', 'Paint', *[strip([P(x, 1036, 10), P(x, 1026, 42), P(x, 1006, 50), P(x, 986, 42), P(x, 976, 10)], 24, 4, up=right) for x in (-200, 220)], last=1)
    # the clamp that holds the wheel
    part('Object21__clamp', 'Paint', rod([P(0, 1447, 4), P(0, 1447, 118)], 13, 8), strip([P(-150, 1447, 104), P(-60, 1447, 112), P(60, 1447, 112), P(150, 1447, 104)], 34, 7, up=ahead), last=1)
    part('Object21__nut', 'Steel', turned([(0, 26), (15, 26), (18, 4), (18, 0)], P(0, 1447, 114), n, 6), rod([P(-46, 1447, 128), P(46, 1447, 128)], 7, 6), last=0)

    # ================= exhaust, tow hitch, axles
    E = a((-664.0, 0, 1440))
    part('Vyfuk01__drum', 'Chassis', turned([(0, 318), (100, 322), (112, 334), (112, 690), (100, 702), (0, 706)], E, up, 20))
    part('Vyfuk01__bands', 'Chassis', *[turned([(112, y - 13), (117, y - 13), (117, y + 13), (112, y + 13), (112, y - 13)], E, up, 20) for y in (380, 640)], last=1)
    part('Vyfuk01__outlet', 'Chassis', rod([E + (-52, 664, -70), E + (-60, 678, -112), E + (-66, 690, -170)], 26, 10), last=2)
    part('Vyfuk01__mouth', 'Black', turned([(0, 3), (19, 3), (19, -2)], E + (-66, 690, -170), (-0.1, 0.2, -0.97), 10), last=1)
    part('Vyfuk01__pipe', 'Chassis', rod([E + (40, 640, 0), E + (150, 690, 10), E + (240, 700, 10)], 28, 10), last=2)
    part('Line30__hitch', 'Chassis', turned([(44, -6), (44, 14), (24, 18), (24, 60)], (7, 403, -2362), (0, 0, -1), 12), turned([(30, -28), (30, 28), (0, 28)], (7, 403, -2440), up, 10),
         rod([(7, 432, -2440), (7, 440, -2486), (7, 418, -2520), (7, 384, -2516), (7, 370, -2482)], 13, 7), last=2)
    part('Line30__pin', 'Steel', turned([(0, 60), (12, 60), (12, -44), (0, -44)], (7, 403, -2482), up, 8), rod([(7, 455, -2482), (46, 470, -2482)], 5, 5), last=1)
    part('Line30__shackles', 'Chassis', *[x for s in both for x in (ring((s * 430, 440, -2412), 32, 10, 12), span(s * 410, s * 418, 410, 470, -2412, -2366), span(s * 442, s * 450, 410, 470, -2412, -2366))], last=1)
    part('AXIS00__beam', 'Chassis', rod([(-590, c.AXLE_Y, c.FRONT_AXLE), (-520, c.AXLE_Y - 14, c.FRONT_AXLE), (520, c.AXLE_Y - 14, c.FRONT_AXLE), (590, c.AXLE_Y, c.FRONT_AXLE)], 30, 8))
    part('AXIS00__spring', 'Chassis', *[strip([(-w, c.AXLE_Y + 34 + i * 11 + (w / 560) ** 2 * -26, c.FRONT_AXLE), (0, c.AXLE_Y + 34 + i * 11, c.FRONT_AXLE), (w, c.AXLE_Y + 34 + i * 11 + (w / 560) ** 2 * -26, c.FRONT_AXLE)], 56, 10) for i, w in enumerate((560, 440, 330, 230, 140))][:lod(5, 3, 1, 1)], last=2)
    part('AXIS00__steering', 'Chassis', rod([(-560, c.AXLE_Y - 8, c.FRONT_AXLE - 120), (560, c.AXLE_Y - 8, c.FRONT_AXLE - 120)], 13, 6), *[x for s in both for x in (
        rod([(s * 580, c.AXLE_Y, c.FRONT_AXLE), (s * 556, c.AXLE_Y - 6, c.FRONT_AXLE - 124)], 15, 6), turned([(34, -52), (34, 52), (0, 52)], (s * 590, c.AXLE_Y, c.FRONT_AXLE), up, 10))], last=2)
    part('telo__struts', 'Chassis', *[rod([(s * 200, 300, 1640), (s * 120, 330, 2010)], 16, 6) for s in both], last=1)
    # the road wheels' arms, turned down as the car stands, and the bars across the hull that spring them
    hub = 434 - 166
    part('kolecko__bars', 'Chassis', *[rod([(-600, 330, z + 118), (600, 330, z + 118)], 26, 8) for z in c.ROAD], last=2)
    part('kolecko__arms', 'Chassis', *[hull([(s * x, y + d, z + e) for x in (596, 628) for y, z, q in ((330, z0 + 118, 40), (hub, z0, 32)) for d, e in ((q, 0), (-q, 0), (0, q), (0, -q))]) for z0 in c.ROAD for s in both], last=1)
    part('kolecko__axles', 'Steel', *[rod([(s * 620, hub, z), (s * 720, hub, z)], 24, 8) for z in c.ROAD for s in both], last=1)
    part('telo__drives', 'Chassis', *[turned([(0, 96), (70, 96), (94, 82), (150, 20), (156, -20), (156, -60)], (s * 560, 481, 837), (s, 0, 0), 16) for s in both], last=2)
    part('telo__idlerarms', 'Chassis', *[x for s in both for x in (hull([(s * x, y + d, z + e) for x in (560, 600) for y, z, q in ((420, -1690, 48), (349, c.IDLER, 40)) for d, e in ((q, 0), (-q, 0), (0, q), (0, -q))]), rod([(s * 596, 349, c.IDLER), (s * 720, 349, c.IDLER)], 26, 8))], last=2)

    # ================= the shield (only the grey car has it)
    F = lambda s, u, v: a((s * (30 + 270 * u), 1662 + 372 * v, 160 - 165 * u - 128 * v))      # noqa: E731
    sn = {s: np.cross(F(s, 1, 0) - F(s, 0, 0), F(s, 0, 1) - F(s, 0, 0)) for s in both}
    sn = {s: v / np.linalg.norm(v) * np.sign(v[2]) for s, v in sn.items()}
    leaf = lambda s, Q: hull([F(s, *q) + sn[s] * h for q in Q for h in (0, 10)])              # noqa: E731
    part('Loft01__shield', 'Paint', *[x for s in both for x in (leaf(s, ((-0.111, 0), (1, 0), (1, 0.40), (-0.111, 0.40))), leaf(s, ((0.02, 0.38), (1, 0.38), (0.96, 0.86), (0.76, 1), (0.02, 1))))])
    part('Loft01__foot', 'Paint', turned([(74, -14), (74, 4), (50, 12), (34, 16), (34, 46), (0, 46)], (0, R, 40), up, 18), *[rod([(s * 24, R + 34, 40), F(s, 0.42, 0.3)], 11, 6) for s in both], last=2)
    part('Loft01__bolts', 'Paint', *[bolt(F(s, u, v) + sn[s] * 10, sn[s], 8, 5) for s in both for u, v in ((0.42, 0.3), (0.30, 0.3), (0.42, 0.18), (0.88, 0.1), (0.88, 0.5))], last=0)
    part('Loft01__cradle', 'Steel', strip([(-24, R + 150, 20), (-24, R + 104, 20), (0, R + 96, 20), (24, R + 104, 20), (24, R + 150, 20)], 30, 6, up=ahead), rod([(0, R + 40, 34), (0, R + 100, 20)], 12, 8), last=1)

    # ================= the doors at the rear
    for name, s, k in (('zaddvere', 1, 'R'), ('zaddver1', -1, 'L')):
        X = (3, 500)
        top_, knee, foot = R - 4, c.KNEE, 476
        part(name + '__leaf', 'Paint', *[pl[w + k].cut([(s * x, y, None) for x in X for y in ys], 12, 2) for w, ys in (('doorup', (top_, knee)), ('doorlow', (knee, foot)))])
        part(name + '__inner', 'Inside', *[pl[w + k].cut([(s * x, y, None) for x in (30, 480) for y in ys], 5, -10.5) for w, ys in (('doorup', (top_ - 24, knee + 4)), ('doorlow', (knee - 8, foot + 40)))], last=2)
        part(name + '__crease', 'Paint', rod([on('doorlow' + k, x=s * x, y=knee, h=2) for x in X], 6, 5), last=1)
        if s < 0:                                        # the strip over the joint of the two
            part(name + '__strip', 'Paint', *[pl[w + k].cut([(x, y, None) for x in (-8, 30) for y in ys], 6, 8) for w, ys in (('doorup', (top_ - 6, knee)), ('doorlow', (knee, foot + 6)))], last=1)
        part(name + '__hinges', 'Paint', *[q for w, y in (('doorup', 1540), ('doorlow', 900), ('doorlow', 610)) for q in (
            rod([on(w + k, x=s * 505, y=y - 44, h=13), on(w + k, x=s * 505, y=y + 44, h=13)], 12, 6), pl[w + k].cut([(s * x, y + d, None) for x in (400, 508) for d in (-24, 24)], 6, 9),
            bolt(on(w + k, x=s * 424, y=y, h=8), pl[w + k].n), bolt(on(w + k, x=s * 464, y=y, h=8), pl[w + k].n))], last=1)
        part(name + '__handle', 'Steel', grab(on('doorlow' + k, x=s * 78, y=1080), on('doorlow' + k, x=s * 190, y=1080), pl['doorlow' + k].n, 8, 34), rod([on('doorup' + k, x=s * 60, y=1290), on('doorup' + k, x=s * 60, y=1290, h=30), on('doorup' + k, x=s * 150, y=1262, h=30)], 9, 6), last=1)
        part(name + '__bar', 'Steel', rod([on('doorup' + k, x=s * 44, y=1600, h=-26), on('doorup' + k, x=s * 44, y=1215, h=-26)], 9, 6), rod([on('doorlow' + k, x=s * 44, y=1180, h=-26), on('doorlow' + k, x=s * 44, y=520, h=-26)], 9, 6),
             *[on_box for on_box in (pl['doorup' + k].cut([(s * x, y, None) for x in (24, 64) for y in (1380, 1420)], 26, -10), pl['doorlow' + k].cut([(s * x, y, None) for x in (24, 64) for y in (700, 740)], 26, -10))], last=1)

    # ================= the crew's room
    W = [(612 - 10, R - 13), (921, c.KNEE), (656, c.SHELF), (536, 600), (536, 400)]
    part('telo__wall', 'Inside', c.cutter_end(W + [(-x, y) for x, y in W[::-1]], c.CAB - 4, c.CAB + 6), last=2)
    part('telo__lining', 'Inside', *[x for s, k in ((1, 'R'), (-1, 'L')) for x in (
        pl['side' + k].cut([(None, y, z) for y in (R - 15, c.KNEE + 4) for z in (c.CAB - 2, -2330 if y > 1500 else -2256)], 4, -14.5), pl['side' + k].cut([(None, R - 15, c.CAB), (None, R - 15, -2330), (None, c.KNEE, -2256), (None, c.KNEE, c.CAB)], 4, -14.5),
        pl['low' + k].cut([(None, c.KNEE, c.CAB), (None, c.KNEE, -2256), (None, 610, -2380), (None, 610, c.CAB)], 4, -14.5), pl['corner' + k].cut([(s * 606, R - 16, None), (s * 512, R - 16, None), (s * 512, c.KNEE, None), (s * 925, c.KNEE, None)], 4, -14.5),
        pl['cornerlow' + k].cut([(s * 925, c.KNEE, None), (s * 512, c.KNEE, None), (s * 512, 480, None), (s * 545, 610, None)], 4, -14.5), span(s * 534, s * 538, 380, 614, -2376, c.CAB))], last=2)
    part('telo__frames', 'Inside', *[x for s, k in ((1, 'R'), (-1, 'L')) for z in (-700, -1190, -1690, -2190) for x in (
        pl['side' + k].cut([(None, y, z + d) for y in (R - 18, c.KNEE + 6) for d in (-15, 15)], 22, -14), pl['low' + k].cut([(None, y, z + d) for y in (c.KNEE - 6, 620) for d in (-15, 15)], 22, -14))], last=1)
    part('telo__inbolts', 'Inside', *[bolt(on('side' + k, y=y, z=z, h=-34), -pl['side' + k].n, 7, 5) for k in 'RL' for z in (-700, -1190, -1690, -2190) for y in (1270, 1400, 1540)], last=0)
    part('telo__posts', 'Inside', *[hull([(s * x, y, z) for x in (488, 540) for y, z in ((R - 54, -2388), (R - 54, -2360), (c.KNEE, -2566), (c.KNEE, -2536))]) for s in both], *[hull([(s * x, y, z) for x in (488, 540) for y, z in ((c.KNEE, -2566), (c.KNEE, -2536), (470, -2350), (470, -2320))]) for s in both], last=2)
    # the wall behind the driver: ribs, two closed flaps to the cab, the radio, stowage
    z = c.CAB - 4
    part('telo__wallribs', 'Inside', *[box(x - 14, x + 14, 470, R - 16, z - 16, z) for x in (-470, 0, 470)], box(-880, 880, c.KNEE - 14, c.KNEE + 14, z - 16, z), last=1)
    part('telo__wallflaps', 'Inside', *[span(s * 90, s * 390, 1262, 1580, z - 12, z) for s in both], last=1)
    part('telo__wallfit', 'Steel', *[x for s in both for x in (rod([(s * 392, 1330, z - 14), (s * 392, 1390, z - 14)], 9, 6), rod([(s * 392, 1460, z - 14), (s * 392, 1520, z - 14)], 9, 6), rod([(s * 110, 1450, z - 12), (s * 110, 1450, z - 34), (s * 150, 1410, z - 34)], 7, 6))], last=0)
    part('telo__radio', 'Can', box(150, 440, 900, 1120, z - 120, z - 6), last=2)
    part('telo__radiofront', 'Dial', box(162, 428, 912, 1108, z - 125, z - 119), last=1)
    part('telo__radiofit', 'Steel', *[turned([(0, 14), (17, 14), (20, 2), (20, 0)], (x, y, z - 125), (0, 0, -1), 10) for x, y in ((206, 960), (296, 960), (384, 960), (384, 1062))], *[grab((x, 1030, z - 124), (x, 1090, z - 124), (0, 0, -1), 5, 22) for x in (178, 412)], last=0)
    part('telo__shelf', 'Inside', box(130, 460, 888, 900, z - 128, z), *[hull([(x + d, y, q) for d in (0, 6) for y, q in ((888, z - 118), (888, z), (800, z))]) for x in (140, 444)], last=1)
    part('telo__extinguisher', 'Red', turned([(0, 0), (38, 4), (44, 16), (44, 250), (34, 276), (12, 288), (12, 316), (0, 318)], (-230, 850, z - 58), up, 14), last=2)
    part('telo__extfit', 'Steel', rod([(-230, 1160, z - 58), (-230, 1176, z - 84), (-230, 1150, z - 96)], 6, 6), *[strip([(-230 + 48 * np.cos(q), y, z - 58 + 48 * np.sin(q)) for q in np.linspace(0, -np.pi, 7)], 20, 3) for y in (920, 1080)], last=0)
    # gas mask cans, canteens and a helmet on hooks along the walls
    cans = [(1, -560, 1330), (1, -1330, 1330), (-1, -900, 1330), (-1, -1840, 1330)]
    part('telo__cans', 'Can', *[turned([(0, -118), (40, -116), (44, -108), (44, 86), (47, 88), (47, 112), (38, 120), (0, 122)], on('sideR' if s > 0 else 'sideL', y=y, z=q, h=-88), (0, 0.1, 1), 14) for s, q, y in cans], last=2)
    bottles = [(1, -860, 1390), (1, -2020, 1390), (-1, -480, 1390), (-1, -1430, 1390)]
    flask = lambda s, z, y, rows: c.tube([[on('sideR' if s > 0 else 'sideL', y=y, z=z, h=-70) * (1, 0, 1) + (s * b_ * np.cos(q), y - 60 + h_, a_ * np.sin(q)) for q in np.linspace(0, 2 * np.pi, seg(12), endpoint=False)] for h_, a_, b_ in rows])      # noqa: E731
    part('telo__canteens', 'Wool', *[flask(s, q, y, ((-84, 34, 20), (-76, 50, 30), (-40, 60, 36), (10, 60, 36), (44, 46, 30), (60, 20, 18))) for s, q, y in bottles], last=2)
    part('telo__cantops', 'Black', *[flask(s, q, y, ((38, 40, 30), (62, 38, 28), (84, 30, 24), (88, 22, 18))) for s, q, y in bottles], last=1)
    part('telo__straps', 'Leather', *[strip([on('sideR' if s > 0 else 'sideL', y=1580, z=q + e, h=-36), on('sideR' if s > 0 else 'sideL', y=1470, z=q + e * 1.6, h=-64), on('sideR' if s > 0 else 'sideL', y=y0, z=q + e * 2.2, h=-88)], 16, 3, up=ahead) for s, q, y0 in [(s, q, y + 26) for s, q, y in cans] + [(s, q, y - 10) for s, q, y in bottles] for e in (-22, 22)], last=0)
    # the floor, what is below the seats (all this stands higher in the desert car)
    y0 = c.FLOOR
    part('FLOOR__floor', 'Inside', c.cutter_end([(-534, y0 - 40), (534, y0 - 40), (534, y0), (-534, y0)], -2350, c.CAB - 4), last=2)
    part('FLOOR__battens', 'Wood', *[box(x - 34, x + 34, y0, y0 + 9, -2300, c.CAB - 40) for x in np.linspace(-150, 150, 4)], last=1)
    part('FLOOR__lockers', 'Inside', *[span(s * 226, s * 520, y0, y0 + 66, z1 + 24, z0 - 24) for s in both for z0, z1 in ((-208, -1098), (-1186, -2076))], last=2)
    part('FLOOR__lockerhooks', 'Steel', *[grab((s * 226, y0 + 36, z_ - 40), (s * 226, y0 + 36, z_ + 40), (-s, 0, 0), 4, 14) for s in both for z_ in (-430, -870, -1410, -1850)], last=0)
    # ---- the benches: a frame of tubes, the padded seat; the padded back on its bracket
    for name, s, z0, z1 in c.BENCHES:
        m, h = (z0 + z1) / 2, abs(z1 - z0) / 2 - 6
        top_ = c.BENCH
        us, vs = lod(np.linspace(-1, 1, 9), np.linspace(-1, 1, 5), (-1, 1), (-1, 1)), lod(np.linspace(-1, 1, 7), np.linspace(-1, 1, 4), (-1, 1), (-1, 1))
        skin = lambda b: [[(s * (337 + 142 * v), top_ - b * 30 - (1 - b) * 13 * (abs(u) ** 8 + abs(v) ** 6 - abs(u) ** 8 * abs(v) ** 6) - (1 - b) * 4 * (1 - u * u) * (1 - v * v), m + h * u) for v in vs] for u in us]      # noqa: E731
        part(name + '__pad', 'Seat', sheet([[(x, y - 2, z_) for x, y, z_ in r_] for r_ in skin(0)], 4), last=2)
        part(name + '__rim', 'Seat', c.strip([(s * x, top_ - 24, z_) for x, z_ in ((196, m - h), (478, m - h), (478, m + h), (196, m + h))], 4, 30, closed=True) if L < 2 else box(*sorted((s * 196, s * 478)), top_ - 40, top_ - 14, m - h, m + h), last=2)
        part(name + '__tubes', 'Inside', rod([(s * 200, top_ - 46, m - h), (s * 200, top_ - 46, m + h)], 10, 6), *[rod([(s * 200, top_ - 46, m + e * h), (s * 200, y0 + 2, m + e * h)], 10, 6) for e in (-0.95, 0, 0.95)], last=1)
    for name, s, z0, z1 in c.BACKS:
        m, h = (z0 + z1) / 2, abs(z1 - z0) / 2 - 8
        vs, us = lod(np.linspace(-1, 1, 7), np.linspace(-1, 1, 4), (-1, 1), (-1, 1)), lod(np.linspace(-1, 1, 9), np.linspace(-1, 1, 5), (-1, 1), (-1, 1))
        lean = lambda v, d: (s * (555 + 62 * v + d), 732 + 168 * v - 0.36 * d)      # noqa: E731
        part(name + '__pad', 'Seat', c.tube([[(*lean(v, d), m + h * u) for v, d in ((-1, 22), (1, 22), (1, -8 + 10 * abs(u) ** 10), (0.8, -24 + 18 * abs(u) ** 10), (0, -28 + 20 * abs(u) ** 10), (-0.8, -24 + 18 * abs(u) ** 10), (-1, -8 + 10 * abs(u) ** 10))] for u in lod((-1, -0.94, -0.5, 0, 0.5, 0.94, 1), (-1, -0.9, 0, 0.9, 1), (-1, 1), (-1, 1))]), last=2)
        part(name + '__brackets', 'Inside', *[hull([(*lean(v, d), m + e * h + q) for v, d in ((-0.95, 20), (0.95, 20), (0.95, 30), (-0.95, 30)) for q in (-14, 14)]) for e in (-0.72, 0.72)], last=1)
        for car, rise in (('TELOE', 0), ('TELOA', c.RISE)):       # (where it is held differs, as the desert car's seats are higher)
            part(car + '__stays' + name[-2:], 'Inside', *[rod([a((*lean(0.5, 28), m + e * h)) + (0, rise, 0), (s * (side_x(905 + rise) - 18), 905 + rise, m + e * h)], 9, 6) for e in (-0.72, 0.72)], last=1)
        part(name + '__straps', 'Leather', *[strip([(*lean(1.03, 24), m + e * h), (*lean(1.04, -6), m + e * h), (*lean(0.82, -31), m + e * h), (*lean(0.45, -34), m + e * h)], 26, 4, up=ahead) for e in (-0.4, 0.4)], last=0)

    # ================= wheels, each about its own middle; outside is at +x here
    def disc(r1, r0, x, t, holes=(), n=28):
        """A flat disc across x with round or oval holes: (radius of their middle, half along the radius, half across, number, turned)."""
        n = seg(n)
        O = [(r1 * np.cos(q), r1 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, n, endpoint=False)]
        H = []
        for rm, u, v, k, turn in holes:
            for i in range(k):
                w = turn + 2 * np.pi * i / k
                e, g = a((np.cos(w), np.sin(w))), a((-np.sin(w), np.cos(w)))
                H.append([e * (rm + u * np.cos(q)) + g * v * np.sin(q) for q in np.linspace(0, 2 * np.pi, lod(10, 5, 5, 4), endpoint=False)])
        if r0:
            H.append([(r0 * np.cos(q), r0 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, lod(12, 8, 6, 6), endpoint=False)])
        text = lambda Q: '[' + ','.join('(%s,%s)' % (f(q[0]), f(q[1])) for q in Q) + ']'      # noqa: E731
        return 'extrude2d(%s,%s,%s%s) | rot(90,0,0)' % (text(O), f(x - t / 2), f(x + t / 2), ',holes=[%s]' % ','.join(text(h_) for h_ in H) if H else '')
    turn = lambda Q, n=28, at=0: turned(Q, (at, 0, 0), right, n)            # noqa: E731
    r = c.WHEEL
    # the outer wheels: pairs of discs far apart
    faces = ((74, 1), (-76, -1)) if L < 3 else ((74, 1),)
    part('WHEELO__tires', 'Rubber', *[turn([(r - 21, -19), (r - 4, -19), (r, -13), (r, 13), (r - 4, 19), (r - 21, 19), (r - 21, -19)] if L < 1 else [(r - 21, -19), (r, -17), (r, 17), (r - 21, 19), (r - 21, -19)], 32, x) for x, _ in faces])
    part('WHEELO__rims', 'Wheel', *[turn([(r - 34, 0), (r - 32, 12), (r - 22, 20), (r - 20, 20), (r - 20, -20), (r - 22, -20), (r - 32, -10), (r - 34, 0)], 32, x) for x, _ in faces[:1]], last=0)
    part('WHEELO__discs', 'Wheel', *[disc(r - (33 if L < 1 and s > 0 else 20), 0, x + 3 * s, 8, [(166, 41, 31, 8, 0.2)] if L < 2 else ()) for x, s in faces])
    part('WHEELO__hub', 'Wheel', turn([(96, 74), (92, 86), (70, 90), (62, 98), (0, 98)], 20), *([turn([(38, -100), (38, 74), (0, 74)], 12)] if L < 3 else []), last=2)
    part('WHEELO__cap', 'Steel', turn([(40, 96), (40, 124), (34, 130), (24, 130), (22, 124), (0, 124)], 14), last=0)
    part('WHEELO__nuts', 'Steel', *[bolt((97, 52 * np.cos(q), 52 * np.sin(q)), right, 9, 9) for q in np.linspace(0, 2 * np.pi, 6, endpoint=False)], last=0)
    # the inner wheels and the idler: two dished discs with ribs, close together
    faces = ((27, 1), (-27, -1)) if L < 3 else ((27, 1),)
    part('WHEELI__tires', 'Rubber', *[turn([(r - 21, -16), (r - 4, -16), (r, -11), (r, 11), (r - 4, 16), (r - 21, 16), (r - 21, -16)] if L < 1 else [(r - 21, -16), (r, -14), (r, 14), (r - 21, 16), (r - 21, -16)], 32, x) for x, _ in faces])
    part('WHEELI__rims', 'Wheel', *[turn([(r - 34, 0), (r - 32, 10), (r - 22, 17), (r - 20, 17), (r - 20, -17), (r - 22, -17), (r - 32, -8), (r - 34, 0)], 32, x) for x, _ in faces[:1]], last=0)
    part('WHEELI__discs', 'Wheel', *[disc(r - (33 if L < 1 and s > 0 else 20), 0, x + 2 * s, 7, [(158, 32, 32, 6, 0)] if L < 2 else ()) for x, s in faces])
    part('WHEELI__ribs', 'Wheel', *[hull([(x0 + s * h_, u * np.cos(q) - w * np.sin(q), u * np.sin(q) + w * np.cos(q)) for u, w, h_ in ((40, 21, 2), (40, -21, 2), (40, 11, 21), (40, -11, 21), (r - 36, 13, 2), (r - 36, -13, 2), (r - 40, 6, 8), (r - 40, -6, 8))])
                                    for x0, s in faces[:1] for q in np.linspace(0, 2 * np.pi, 6, endpoint=False)], last=1)
    part('WHEELI__hub', 'Wheel', turn([(66, 30), (58, 44), (44, 54), (36, 60), (36, 92), (30, 97), (0, 97)], 18), *([turn([(60, -28), (50, -48), (0, -50)], 12)] if L < 1 else []), last=2)
    part('WHEELI__cap', 'Steel', turn([(24, 96), (24, 104), (0, 106)], 10), last=0)
    part('WHEELI__rivets', 'Wheel', *[turned([(0, 6), (8, 0)], (32.5, (r - 48) * np.cos(q), (r - 48) * np.sin(q)), right, 5, exactly=5) for q in np.linspace(0.26, 0.26 + 2 * np.pi, 12, endpoint=False)], last=0)
    # the spare one on the bonnet: a single disc, its outside at +x
    part('SPARE__tire', 'Rubber', turn([(r - 21, -19), (r - 4, -19), (r, -13), (r, 13), (r - 4, 19), (r - 21, 19), (r - 21, -19)], 32))
    part('SPARE__rim', 'Wheel', turn([(r - 34, 0), (r - 32, 12), (r - 22, 20), (r - 20, 20), (r - 20, -20), (r - 22, -20), (r - 32, -10), (r - 34, 0)], 32), last=1)
    part('SPARE__disc', 'Wheel', disc(r - (33 if L < 2 else 20), 26 if L < 2 else 0, 3, 8, [(166, 41, 31, 8, 0.2)] if L < 2 else ()))
    part('SPARE__hub', 'Wheel', turn([(30, 3), (30, 24), (66, 20), (92, 14), (96, 5), (90, 3), (30, 3)], 20), last=1)
    # the sprocket: ribbed discs with a rubber rim, between them the rollers that drive the track
    rs = c.SPROCKET - 3
    faces = ((52, 1), (-52, -1)) if L < 3 else ((52, 1),)
    part('SPROCKET__tires', 'Rubber', *[turn([(rs - 20, -17), (rs - 3, -17), (rs, -12), (rs, 12), (rs - 3, 17), (rs - 20, 17), (rs - 20, -17)] if L < 1 else [(rs - 20, -17), (rs, -15), (rs, 15), (rs - 20, 17), (rs - 20, -17)], 32, x) for x, _ in faces])
    part('SPROCKET__rims', 'Wheel', *[turn([(rs - 38, 4), (rs - 36, 12), (rs - 20, 18), (rs - 19, 18), (rs - 19, -18), (rs - 36, -8), (rs - 38, 4)], 32, x) for x, _ in faces[:1]], last=0)
    part('SPROCKET__discs', 'Wheel', *[disc(rs - (36 if L < 1 and s > 0 else 19), 0, x, 8, [(182, 11, 30, 12, np.pi / 12)] if L < 2 else ()) for x, s in faces])
    part('SPROCKET__ribs', 'Wheel', *[hull([(x0 + s * h_, u * np.cos(q) - w * np.sin(q), u * np.sin(q) + w * np.cos(q)) for u, w, h_ in ((74, 6, 0), (74, -6, 0), (74, 5, 34), (74, -5, 34), (rs - 34, 6, 0), (rs - 34, -6, 0), (rs - 34, 4, 14), (rs - 34, -4, 14))])
                                      for x0, s in faces[:1] for q in np.linspace(0, 2 * np.pi, 12, endpoint=False)], last=1)
    part('SPROCKET__hub', 'Wheel', turn([(98, 54), (92, 72), (84, 78), (60, 80), (60, 124), (52, 134), (0, 137)], 20), *([turn([(80, -120), (80, 50)], 12)] if L < 2 else []), last=2)
    part('SPROCKET__bolts', 'Steel', *[bolt((78, 76 * np.cos(q), 76 * np.sin(q)), right, 9, 9) for q in np.linspace(0.2, 0.2 + 2 * np.pi, 8, endpoint=False)], last=0)
    part('SPROCKET__rollers', 'Steel', *[turned([(0, -36), (17, -36), (17, 36), (0, 36)], (0, (rs - 6) * np.cos(q), (rs - 6) * np.sin(q)), right, 8) for q in np.linspace(0, 2 * np.pi, 12, endpoint=False)], last=1)
    # the front wheels
    rf = c.FWHEEL
    tyre = [(226, -58), (240, -72), (300, -86), (350, -84), (376, -72), (rf - 12, -50), (rf - 8, 0), (rf - 12, 50), (376, 72), (350, 84), (300, 86), (240, 72), (226, 58)]
    part('FWHEEL__tire', 'Rubber', turn((tyre if L < 1 else tyre[::2] if L < 2 else [(226, -58), (300, -86), (rf - 8, -50), (rf - 8, 50), (300, 86), (226, 58)]) + [(226, -58)], 36))
    part('FWHEEL__rim', 'Wheel', turn([(224, -66), (238, -70), (238, -62), (222, -52), (210, -30), (210, 30), (222, 52), (238, 62), (238, 70), (224, 68), (206, 44), (200, 0), (206, -44), (224, -66)] if L < 2 else [(234, 66), (206, 44), (200, 0), (234, 60), (234, 66)], 30), last=2)
    part('FWHEEL__disc', 'Wheel', turn([(208, 14), (190, 26), (166, 30), (110, 22), (96, 30), (84, 44), (54, 56), (0, 56), (0, 0), (208, 0)] if L < 2 else [(236, 40), (60, 56), (0, 56), (0, 0), (236, 0)], 30))
    part('FWHEEL__back', 'Chassis', turn([(204, 8), (150, 0), (150, -60), (60, -84), (0, -84)], 20), last=2)
    part('FWHEEL__cap', 'Wheel', turn([(42, 52), (42, 86), (36, 98), (22, 104), (0, 106)], 16), last=2)
    part('FWHEEL__nuts', 'Steel', *[bolt((28, 134 * np.cos(q), 134 * np.sin(q)), right, 13, 12) for q in np.linspace(0.3, 0.3 + 2 * np.pi, 8, endpoint=False)], last=0)
