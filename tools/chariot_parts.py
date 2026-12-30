"""The list of parts of the Chariot Mk I (tools/chariot_source.py has the curves and explains the axes)."""
import numpy as np

both = (1, -1)


def parts(c, L, let, part):
    box, rod, strip, turned, sheet, cutter, cutter_top, cutter_end, solid_of, rounded, f, pts, seg = (
        c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_top, c.cutter_end, c.solid_of, c.rounded, c.f, c.pts, c.seg)
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731
    CY, R = c.CY, c.R
    n_hull = lod(64, 30, 16, 9)                                             # sides of hull, warhead and tail: the same, so that no gaps show between them

    def hull(P):
        return turned([(r, z) for z, r in P], (0, CY, 0), (0, 0, 1), exactly=n_hull)

    def bolt(at, to, r=8, h=7):
        return turned([(0, h), (r * 0.8, h), (r, h * 0.6), (r, -2)], at, to, 6, exactly=6)

    def outline(o):
        return rounded(o[0], [max(r, 3) for r in o[1]], lod(5, 3, 1, 0))

    def slab(P, at, U, V, t):
        """A plate over the outline P in the plane of U and V."""
        U, V = a(U, float), a(V, float)
        N = np.cross(U, V)
        N /= np.linalg.norm(N)
        return solid_of([[a(at, float) + U * u + V * v + N * h for u, v in P] for h in (-t / 2, t / 2)])

    def loop(P, r, n=6):
        return 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (f(r), seg(n), pts(P))

    def circle(at, U, V, r, n):
        return [a(at, float) + (a(U, float) * np.cos(t) + a(V, float) * np.sin(t)) * r for t in np.arange(n) * 2 * np.pi / n]

    # ================= the hull: battery, motor, tail; the warhead
    z0 = c.CONE[0][0]
    part('telo__hull', 'Paint', hull([(z0, 0), (z0, R), (c.JOINT - 8, R), (c.JOINT - 8, 0)]))
    part('telo__tail', 'Paint', hull([(-1672, 0)] + [(z, r) for z, r in c.CONE[::-1][::lod(1, 1, 2, 3)]] + [(z0, 0)]))
    e = np.linspace(0, np.pi / 2, lod(15, 8, 4, 3))
    q = [(c.NOSE - c.ROUND + c.ROUND * np.sin(t) ** 0.92, c.HEAD_R * np.cos(t) ** 0.92) for t in e[:-1]] + [(c.NOSE, 0)]
    part('telo__warhead', 'Head', hull([(c.JOINT + 5, 0), (c.JOINT + 5, c.HEAD_R)] + q))
    ring = lambda z, wide, out, base=R: hull([(z - wide / 2, base - 6), (z - wide / 2, base + out), (z + wide / 2, base + out), (z + wide / 2, base - 6), (z - wide / 2, base - 6)])      # noqa: E731
    part('telo__straps', 'Paint', *[ring(z, 46, 4) for z in c.STRAPS], last=1)
    part('telo__flange', 'Paint', ring(c.FLANGE + 11, 18, 21), ring(c.FLANGE - 11, 18, 21), last=2)
    part('telo__collar', 'Paint', ring(c.JOINT - 26, 34, 9), ring(c.JOINT + 22, 30, 9, c.HEAD_R), last=2)
    if L == 0:
        ts = np.arange(28) * 2 * np.pi / 28 + 0.11
        part('telo__flangebolts', 'Bolts', *[bolt((np.sin(t) * (R + 9), CY + np.cos(t) * (R + 9), c.FLANGE + s * 19), (0, 0, s), 7, 7) for t in ts for s in both])
    part('telo__skids', 'Paint', *[box(-26, 26, CY - R - 13, CY - R + 14, z - 60, z + 60) for z in (2560, 1700, 880, -260)], last=1)
    part('telo__drains', 'Brass', *[turned([(20, -3), (20, 5), (12, 9), (0, 9)], (0, CY - R + 1, z), (0, -1, 0), 8) for z in (2960, 2100, 1300, 260)], last=0)

    # ---- on the warhead: the rail that it hangs from under a ship, the time fuse, the pipe to the release gear
    za, zb = c.RAIL
    y = CY + c.HEAD_R
    part('telo__rail', 'Paint', rod([(0, y - 8, za + 24), (0, y + 34, za + 10), (0, y + 58, za - 20), (0, y + 60, (za + zb) / 2), (0, y + 58, zb + 22), (0, y + 34, zb - 8), (0, y - 8, zb - 22)], 11, 8), last=2)
    part('telo__railposts', 'Paint', *[rod([(0, y - 6, z), (0, y + 58, z)], 8, 6) for z in (za - 225, zb + 225)],
         *[box(-24, 24, y - 6, y + 5, z - 30, z + 30) for z in (za - 225, zb + 225, za + 20, zb - 18)], last=1)
    part('telo__pipe', 'Copper', rod([(26, y - 1, zb - 60), (30, y + 14, zb - 95), (34, y + 26, zb - 130), (40, y + 16, zb - 165), (46, y + 14, zb - 205), (52, y + 24, zb - 240), (58, y + 20, zb - 285), (62, y + 6, zb - 330)], 7, 6), last=1)
    n = a((c.FUSE[0], c.FUSE[1], 0))
    n /= np.linalg.norm(n)
    at = a((0, CY, c.FUSE[2])) + n * (c.HEAD_R - 6)
    part('telo__fuse', 'Steel', turned([(92, -14), (92, 12), (84, 18), (66, 18), (64, 12), (0, 12)], at, n, lod(28, 14, 8, 6)), last=2)
    part('telo__fuseknob', 'Brass', turned([(40, 10), (40, 20), (30, 34), (14, 38), (0, 38)], at, n, 14), last=1)
    if L == 0:
        up = np.cross(n, (0, 0, 1))
        part('telo__fusebolts', 'Bolts', *[bolt(at + (a((0, 0, 1)) * np.cos(t) + up * np.sin(t)) * 76 + n * 18, n, 7, 6) for t in np.arange(8) * np.pi / 4])

    # ---- the release gear: a hook on each side, the bracket on top with its lever
    g = []
    for s in both:
        g.append(box(*sorted((s * (R - 2), s * (R + 19))), CY + 40, CY + 96, c.JOINT - 92, c.JOINT - 34))
        g.append(box(*sorted((s * (R - 6), s * (R + 15))), CY + 48, CY + 88, c.JOINT + 14, c.JOINT + 64))
    part('telo__clamps', 'Paint', *g, last=1)
    part('telo__hooks', 'Steel', *[cutter([(c.JOINT + z, CY + yy) for z, yy in ((-74, 82), (-80, 66), (-70, 54), (26, 58), (34, 50), (48, 54), (52, 72), (40, 84), (22, 80))], *sorted((s * (R + 17), s * (R + 31)))) for s in both],
         *[bolt((s * (R + 30), CY + 68, c.JOINT + z), (s, 0, 0), 11, 9) for s in both for z in (-62, 38)], last=1)
    part('telo__bracket', 'Paint', box(118, 176, CY + 288, CY + 318, c.JOINT - 74, c.JOINT + 2), box(-176, -118, CY + 288, CY + 318, c.JOINT - 74, c.JOINT + 2), last=1)
    part('telo__lever', 'Steel', rod([(-148, CY + 312, c.JOINT - 40), (-150, CY + 346, c.JOINT - 36), (-176, CY + 358, c.JOINT - 8)], 8, 6), turned([(0, -12), (12, -8), (14, 0), (12, 8), (0, 12)], (-180, CY + 360, c.JOINT - 2), (-0.6, 0.3, 0.7), 8), last=0)

    # ================= the breakwater
    H = c.hood(lod(18, 9, 5, 4), lod(11, 6, 4, 3), lod(12, 6, 3, 3))
    part('telo__hood', 'Paint', sheet(H, lod(9, 9, 12, 16)))
    edge = [tuple(p) for p in H[:, 0]]
    edge = edge + [(-x, y_, z) for x, y_, z in edge[::-1]]
    part('telo__hoodrim', 'Paint', 'sweep(rect2d(15,20),%s,up=(-1,0,0))' % pts([p for i, p in enumerate(edge) if i != len(edge) // 2]), last=1)
    g, h = [], []
    for s in both:
        for z in (2868, 2990, 3112):
            y_ = 640.0
            w, front, rear = c.hood_at(y_)
            u = (z - rear) / (front - rear)
            x = w * (1 - u ** 2.5) ** (1 / 2.5)
            nx = a((s * 1.0, 0.0, 0.0 if z < 3100 else 0.25))
            g.append(solid_of([[(s * (x + d), y_ + 11 * np.sin(t), z + 21 * np.cos(t)) for t in np.arange(10) * np.pi / 5] for d in (-2, 7)]))
            h.append(bolt((s * (x + 6), y_, z), nx, 8, 7))
    part('telo__hoodwashers', 'Steel', *g, last=0)
    part('telo__hoodbolts', 'Bolts', *h, last=0)
    # its foot in front: a strip bent along the hull
    P = [(x, float(c.top_of_hull(x)) + 3, 3352 - 45 * (abs(x) / 230) ** 2) for x in np.linspace(-215, 215, lod(11, 7, 5, 4))]
    part('telo__hoodfoot', 'Paint', strip(P, 34, 8), last=1)

    # ---- the deck in front of the first man, the instruments, the controls
    part('telo__deck', 'Inside', box(-172, 172, 792, 868, 2240, 3190),
         box(-150, 150, 802, 866, 1024, 1424), last=2)
    O, V, N = c.PANEL_AT, c.PANEL_V, c.PANEL_N
    part('telo__panel', 'Black', slab(rounded([(-236, -96), (236, -96), (232, 40), (150, 104), (-150, 104), (-232, 40)], [22, 22, 60, 70, 70, 60], lod(5, 3, 1, 0)), O, (1, 0, 0), V, 12), last=2)
    part('telo__panellegs', 'Inside', *[rod([(s * 150, 862, 3010), (s * 150, 1080, 2996), c.on_panel(s * 150, 0, -6)], 11, 6) for s in both], last=1)
    for name, (u, v, r) in c.GAUGES.items():
        part('telo__' + name, 'Dial', turned([(0, 15), (r * 0.86, 15), (r * 0.86, 0)], c.on_panel(u, v), N, lod(26, 12, 6, 6)), last=1)
        part('telo__%sring' % name, 'Brass', turned([(r * 0.86, 0), (r * 0.86, 14), (r * 0.90, 20), (r, 18), (r, 0), (r * 0.86, 0)], c.on_panel(u, v), N, lod(26, 12, 6, 6)), last=0)
    u, v, r, high = c.COMPASS
    part('telo__compass', 'Brass', turned([(r * 0.93, 0), (r * 0.93, high * 0.66), (r, high * 0.70), (r, high), (r * 0.84, high + 4), (r * 0.80, high - 3)], c.on_panel(u, v), N, lod(30, 14, 8, 6)), last=1)
    part('telo__card', 'Dial', turned([(0, high), (r * 0.82, high - 2), (r * 0.82, high - 12)], c.on_panel(u, v), N, lod(30, 14, 8, 6)), last=1)
    part('telo__gimbal', 'Steel', rod([c.on_panel(u + s * (r + 24), v - 10, 0) for s in (-1,)] + [c.on_panel(u - r - 18, v - 4, 40), c.on_panel(u - r + 6, v, 62)], 8, 5),
         rod([c.on_panel(u + r + 24, v - 10, 0), c.on_panel(u + r + 18, v - 4, 40), c.on_panel(u + r - 6, v, 62)], 8, 5), last=0)
    part('telo__studs', 'Brass', *[turned([(12, 0), (12, 6), (7, 14), (0, 16)], c.on_panel(u_, v_, 5), N, 8) for u_, v_ in c.STUDS], last=0)
    # pipes from the board to the valves, the pressure pipe up to the hood's roof
    part('telo__pipes', 'Copper', rod([c.on_panel(-172, -8, -4), (-186, 1080, 2985), (-196, 930, 2930), (-140, 878, 2860)], 7, 6), rod([c.on_panel(172, -8, -4), (190, 1070, 2985), (200, 940, 2910), (128, 878, 2830)], 7, 6),
         rod([c.on_panel(-120, 70, 2), (-122, 1330, 3010), (-128, 1372, 2992), (-208, 1376, 2976), (-222, 1398, 2966)], 6, 6), last=0)
    part('telo__ventvalve', 'Steel', turned([(17, 0), (17, 26), (11, 32), (11, 44), (0, 46)], (-222, 1392, 2966), (0, -1, 0), 8), last=0)
    # the stick: its handle is like an eight lying down
    part('telo__stick', 'Steel', rod([(0, 860, 2812), (0, 960, 2806), (0, 1052, 2786)], 15, 8), turned([(40, 0), (38, 14), (26, 34), (15, 44)], (0, 862, 2812), (0, 1, 0), 12), last=1)
    U, W = (1, 0, 0), (0, 0.80, 0.60)
    part('telo__handles', 'Black', *[loop(circle((s * 96, 1086, 2778), U, W, 72, lod(24, 12, 6, 6)), 12, 9) for s in both], box(-24, 24, 1058, 1112, 2760, 2796), last=1)
    # motor and pump: two boxes of switches with yellow levers
    part('telo__switches', 'Black', box(128, 236, 852, 960, 2880, 3000), box(-236, -128, 852, 960, 2880, 3000), last=1)
    part('telo__levers', 'Yellow', *[rod([(s * 182, 940, 2900), (s * 184, 990, 2872), (s * 188, 1022, 2848)], 8, 6) for s in both], *[box(*sorted((s * 176, s * 200)), 1012, 1034, 2822, 2858) for s in both], last=0)

    # ---- the valves on the deck: handwheels on short spindles
    for name, (x, z, r) in c.WHEELS.items():
        y_ = 892.0
        n = lod(20, 10, 6, 4)
        spokes = [rod([(x, y_ - 2, z), (x + (r - 2) * np.sin(t), y_, z + (r - 2) * np.cos(t))], 4.5, 4) for t in np.arange(4) * np.pi / 2 + x * 0.01]
        part(name + '__wheel', 'Steel' if r > 40 else 'Brass', loop(circle((x, y_, z), (1, 0, 0), (0, 0, 1), r, n), 6.5, 6), *(spokes if L < 2 else []), last=2)
        part(name + '__spindle', 'Brass', turned([(17, -34), (17, -14), (10, -10), (10, 6), (0, 9)], (x, y_, z), (0, 1, 0), 8), last=2)

    # ================= the ballast tank
    n = lod(5, 3, 1, 0)

    def tank_ring(z_of, grow):
        q = rounded([(-c.tank_x(800) - grow, 800), (c.tank_x(800) + grow, 800), (c.tank_x(c.TANK_TOP) + grow, c.TANK_TOP + grow), (-c.tank_x(c.TANK_TOP) - grow, c.TANK_TOP + grow)], [0, 0, 26, 26], n)
        return [(x, y_, z_of(y_)) for x, y_ in q]
    F = lambda d: (lambda y_: c.TANK_FRONT - d)                             # noqa: E731
    B = lambda d: (lambda y_: float(c.tank_rear(y_)) + d)                   # noqa: E731
    part('telo__tank', 'Paint', solid_of([tank_ring(F(0), -7), tank_ring(F(7), 0), tank_ring(B(7), 0), tank_ring(B(0), -7)] if L < 2 else [tank_ring(F(0), 0), tank_ring(B(0), 0)]))
    straps = []
    for z in (1946, 1772):
        for s in both:
            k = float(c.tank_x(c.TANK_TOP))
            P = [(s * (float(c.tank_x(1262)) + 1), 1262, z), (s * (float(c.tank_x(1303)) + 1), 1303, z), (s * (k - 7), 1325, z), (s * (k - 28), 1332, z), (s * (k - 92), 1332, z)]
            straps.append(solid_of([[(x + s * d, y_ + (d if abs(y_ - 1332) < 8 else d * 0.3), z + e_) for e_, d in ((-17, -2), (17, -2), (17, 4), (-17, 4))] for x, y_, z in P]))
    part('telo__lidstraps', 'Steel', *straps, last=1)
    part('telo__vent', 'Paint', turned([(52, -4), (52, 12), (44, 18), (24, 20), (22, 34), (0, 36)], (0, c.TANK_TOP, 1870), (0, 1, 0), 14), last=2)
    part('telo__ventcock', 'Brass', rod([(0, 1362, 1870), (58, 1366, 1882)], 7, 6), turned([(12, 0), (12, 14), (0, 16)], (0, 1358, 1870), (0, 1, 0), 8), last=0)
    # on its front: the pad with two holes, the flood valve
    ring8 = []
    for t in np.linspace(0, 2 * np.pi, lod(26, 14, 8, 6), endpoint=False):
        yy = 118 * np.sin(t)
        k = abs(yy) - 74
        w = 32 + 12 * np.exp(-(k / 34) ** 2) if abs(yy) < 74 else 44 * np.sqrt(max(1 - (k / 44.5) ** 2, 0))
        ring8.append((-196 + np.sign(np.cos(t) + 1e-9) * w, 1180 + yy))
    q = cutter_end(ring8, 2042, 2056)
    if L == 0:
        for dy in (-74, 74):
            q += ' | cut(%s)' % turned([(0, -30), (17, -30), (17, 30), (0, 30)], (-196, 1180 + dy, 2050), (0, 0, 1), exactly=12)
    part('telo__pad', 'Paint', q, last=2)
    part('telo__padfeet', 'Steel', *[turned([(10, 0), (10, 16)], (-196, 1180 + dy, 2028), (0, 0, 1), 6) for dy in (-30, 30)], last=0)
    part('telo__flood', 'Brass', turned([(26, -4), (26, 10), (18, 14), (18, 26), (0, 28)], (-268, 930, c.TANK_FRONT), (0, 0, 1), 10), rod([(-268, 930, 2054), (-262, 976, 2060)], 6, 5), last=0)
    # on its rear: the bar the second man holds on to
    yb = 1092.0
    zb_ = float(c.tank_rear(yb))
    part('telo__grab', 'Steel', rod([(-226, yb, zb_ + 6), (-226, yb, zb_ - 48), (-206, yb, zb_ - 62), (0, yb, zb_ - 62), (206, yb, zb_ - 62), (226, yb, zb_ - 48), (226, yb, zb_ + 6)], 12, 8), last=2)
    part('telo__grabfeet', 'Steel', *[turned([(26, -6), (26, 5), (14, 9)], (s * 226, yb, zb_), (0, 0.478, -0.878), 10) for s in both], last=0)

    # ================= the plates on both sides, with their holes, and the seats between them
    for s, k in ((1, 'R'), (-1, 'L')):
        x0, x1 = sorted((s * (c.PLATE_X - 8), s * c.PLATE_X))
        for name, o, holes in (('tankplate', c.TANK_PLATE, c.TANK_HOLES), ('lockerplate', c.LOCKER_PLATE, c.LOCKER_HOLES)):
            q = cutter(outline(o), x0, x1)
            if L == 0:
                for z, y_, r in holes:
                    q += ' | cut(%s)' % turned([(0, -40), (r, -40), (r, 40), (0, 40)], (s * c.PLATE_X, y_, z), (1, 0, 0), exactly=12)
            part('telo__%s%s' % (name, k), 'Paint', q)
    X = c.PLATE_X
    part('telo__seat', 'Paint', box(-X, X, c.DECK - 8, c.DECK, 1990, 2250), box(-X, X, c.DECK - 8, c.DECK, 790, 1032))
    part('telo__cleats', 'Steel', *[box(*sorted((s * 262, s * 318)), c.DECK - 1, c.DECK + 12, z - 34, z + 34) for s in both for z in (2140, 930)], last=0)
    part('telo__stays', 'Paint', *[box(*sorted((s * 300, s * (X - 6))), y_, y_ + 26, z - 5, z + 5) for s in both for z, y_ in ((2060, 640), (1450, 640), (700, 640), (840, 700), (200, 660))], last=1)

    # ================= the locker
    zs = lod((800, 680, 560, 480, 410, 345, 285, 230, 180, 130, 85, 45, 10, -22, -52, -80, -106, -130, -152, -172, -190, -205, -216), (800, 560, 300, 100, 0, -80, -140, -180, -216), (800, 300, 0, -110, -180, -216), (800, 150, -90, -216))
    rows = [c.locker_ring(z, n) for z in zs]
    if L < 2:
        first = c.locker_ring(800, n, -8)
        rows = [first] + [[(x, y_, 792) for x, y_, _ in rows[0]]] + rows[1:]
    part('telo__locker', 'Paint', solid_of(rows))
    if L < 2:
        # doors with their frames, slots with a ring in each, ribs; the hinge on top
        doors, frames, ribs, dark, rings = [], [], [], [], []
        for s in both:
            on = lambda z, y_, d: (s * (c.locker_x(z, y_) + d), y_, z)       # noqa: E731,B023
            for z1, z2 in c.DOORS:
                zz = np.linspace(z1, z2, lod(6, 3, 2, 2))
                G = [[on(z, 868 + (c.door_top(z) - 868) * t, 3) for z in zz] for t in (0, 0.5, 1)]
                doors.append(sheet(G, 8))
                up = [on(z, c.door_top(z), 8) for z in zz]
                low = [on(z, 868, 8) for z in zz]
                frames.append('sweep(rect2d(10,16),%s,closed=true,up=(0,%d,0))' % (pts(up + low[::-1]), -s))
            for z in c.RIBS:
                ribs.append('sweep(rect2d(9,15),%s,up=(0,%d,0))' % (pts([on(z, y_, 8) for y_ in (872, (872 + c.door_top(z)) / 2, c.door_top(z) - 2)]), -s))
            for z1, z2 in c.SLOTS:
                dark.append(sheet([[on(z, y_, 9) for z in (z1, z2)] for y_ in (884, 930)], 3))
                m = (z1 + z2) / 2
                rings.append(rod([on(m - 17, 924, 11)] + [on(m - 17 * np.cos(t), 911 - 17 * np.sin(t), 17) for t in np.linspace(0, np.pi, 7)] + [on(m + 17, 924, 11)], 4, 6))
        part('telo__doors', 'Paint', *doors)
        part('telo__doorframes', 'Paint', *frames)
        part('telo__ribs', 'Paint', *ribs, last=0)
        part('telo__slots', 'Black', *dark)
        part('telo__rings', 'Steel', *rings, last=0)
        part('telo__hinges', 'Steel', *[rod([(s * (c.locker_at(z)[1] - 26), c.locker_at(z)[2] - 1, z + 30), (s * (c.locker_at(z - 60)[1] - 26), c.locker_at(z - 60)[2] - 1, z - 34)], 8, 6) for s in both for z in (690, 400, 180)], last=0)
        part('telo__lockercatch', 'Steel', box(-34, 34, 1150, 1190, 797, 812), turned([(14, 0), (14, 12), (0, 16)], (0, 1170, 810), (0, 0, 1), 8), last=0)

    # ================= the tail: four fins, the guard, the propeller, rudder and hydroplanes, their rods
    zc = -960.0
    def fin(t):                                                             # noqa: E306
        """The fin's outline as (Z, distance from the axis)."""
        return [(zc, c.cone_r(zc) - 14), (-1420, c.FIN - 8), (-1450, c.FIN), (-1985, c.FIN), (-1985, c.GUARD[0] + 1), (-1700, c.GUARD[0] + 1), (-1652, c.GUARD[0] - 30), (-1640, 52), (-1500, c.cone_r(-1500) - 30)]
    o = rounded(fin(0), [2, 60, 40, 8, 2, 40, 40, 4, 4], lod(4, 2, 1, 0))
    T = 5.0
    part('Line01__fins', 'Paint', cutter([(z, CY + r) for z, r in o], -T, T), cutter([(z, CY - r) for z, r in o], -T, T),
         cutter_top([(r, z) for z, r in o], CY - T, CY + T), cutter_top([(-r, z) for z, r in o], CY - T, CY + T))
    # the bars that stiffen their edges and carry the guard, bolted on
    e0, e1 = c.FIN - 33, c.FIN - 3
    bars = []
    for s in both:
        for d in both:
            bars.append(box(*sorted((d * T, d * (T + 9))), *sorted((CY + s * e0, CY + s * e1)), -1995, -1450))
            bars.append(box(*sorted((s * e0, s * e1)), *sorted((CY + d * T, CY + d * (T + 9))), -1995, -1450))
    part('Line01__bars', 'Paint', *bars, last=1)
    if L == 0:
        b = []
        for z in (-1480, -1530, -1580, -1640, -1700, -1770, -1850, -1930):
            for s in both:
                for d in both:
                    m = (e0 + e1) / 2
                    b.append(bolt((d * (T + 8), CY + s * m, z), (d, 0, 0), 7, 5))
                    b.append(bolt((s * m, CY + d * (T + 8), z), (0, d, 0), 7, 5))
        part('Line01__bolts', 'Bolts', *b)
    r, g0, g1 = c.GUARD
    n = lod(56, 26, 14, 9)
    part('Tube01__guard', 'Paint', turned([(r - 5, g1), (r - 5, (g0 + g1) / 2), (r - 5, g0), (r, g0 + 5), (r + 5, g0), (r + 5, (g0 + g1) / 2), (r + 5, g1), (r - 5, g1)], (0, CY, 0), (0, 0, 1), exactly=n))
    # the cross behind the propeller, with the bearing and the hinges
    z = c.POST
    part('Line30__cross', 'Paint', box(-7, 7, CY - c.FIN, CY + c.FIN, z - 7, z + 13), box(-c.FIN, c.FIN, CY - 7, CY + 7, z - 7, z + 13), last=2)
    part('Line30__bearing', 'Brass', turned([(0, -22), (24, -22), (34, -14), (38, 0), (38, 22), (30, 28), (0, 28)], (0, CY, z), (0, 0, 1), 14), last=2)
    # propeller: three broad blades
    hub, zp = 58.0, c.PROP[1]
    part('sroub__hub', 'Bronze', turned([(0, -112), (24, -108), (40, -92), (50, -60), (hub, 0), (hub + 2, 60), (hub, 118), (0, 118)], (0, CY, zp), (0, 0, 1), lod(24, 12, 8, 6)), last=2)
    blades = []
    for k in range(3):
        t0 = k * 2 * np.pi / 3 + 0.35
        G = []
        for r_, wide, pitch in lod(((44, 62, 58), (90, 78, 50), (140, 97, 41), (190, 105, 34), (228, 97, 30), (254, 77, 27), (270, 55, 26), (279, 32, 25), (283, 10, 25)),
                                   ((44, 62, 58), (110, 86, 48), (190, 105, 34), (250, 80, 28), (283, 14, 25)), ((44, 62, 58), (170, 105, 36), (283, 30, 25)), ((44, 62, 58), (170, 105, 36), (283, 30, 25))):
            row = []
            for w in np.linspace(-1, 1, lod(9, 5, 3, 2)):
                p = np.radians(pitch)
                t = t0 + w * wide * np.cos(p) / r_ * (1 if r_ > 60 else 0.8) + 0.10 * (r_ / 283) ** 2
                row.append((r_ * np.sin(t), CY + r_ * np.cos(t), zp + w * wide * np.sin(p) + 9 * (1 - w * w) * (1 - r_ / 300)))
            G.append(row)
        blades.append(sheet(G, 7))
    part('sroub__blades', 'Bronze', *blades)

    q = lambda s: rounded([(z - 12, s * 70), (z - 12, s * c.BLADE), (z - 196, s * (c.BLADE - 14)), (z - 214, s * 150), (z - 120, s * 70)], [6, 40, 70, 60, 20], lod(5, 2, 1, 0))      # noqa: E731
    part('sop__rudder', 'Paint', *[cutter([(z_, CY + y_) for z_, y_ in q(s)], -6, 6) for s in both])
    part('vop__planes', 'Paint', *[cutter_top([(y_, z_) for z_, y_ in q(s)], CY - 6, CY + 6) for s in both])
    part('sop__hinges', 'Steel', *[rod([(0, CY + s * (r_ - 22), z - 13), (0, CY + s * (r_ + 22), z - 13)], 12, 8) for s in both for r_ in (110, 230, 325)], last=1)
    part('vop__hinges', 'Steel', *[rod([(s * (r_ - 22), CY, z - 13), (s * (r_ + 22), CY, z - 13)], 12, 8) for s in both for r_ in (110, 230, 325)], last=1)
    # horns and rods: to the rudder over the top fin, to the hydroplanes along the sides
    hy = 402.0
    part('sop__horns', 'Steel', box(-84, 84, CY + hy - 7, CY + hy + 7, z - 62, z - 22), last=1)
    part('vop__horns', 'Steel', *[box(s * hy - 7, s * hy + 7, CY - 84, CY + 84, z - 62, z - 22) for s in both], last=1)
    tubes, wires, screws = [], [], []
    for s in both:
        A, Z = a((s * 74, CY + hy + 18, -120)), a((s * 74, CY + hy, z - 42))
        at = lambda t: A + (Z - A) * t                                       # noqa: E731,B023
        tubes.append(rod([at(0), at(0.45)], 10, 6))
        wires.append(rod([at(0.43), at(1)], 5, 5))
        screws.append(rod([at(0.80), at(0.88)], 11, 7))
        P = [a(p, float) for p in ((s * 296, 812, -60), (s * 322, 770, -420), (s * 330, 730, -760), (s * 362, 652, -1300))]
        tubes.append(rod(P, 10, 6))
        end = a((s * hy, CY + 72, z - 42))
        wires.append(rod([P[-1] + (P[-2] - P[-1]) * 0.05, end], 5, 5))
        screws.append(rod([P[-1] + (end - P[-1]) * t for t in (0.62, 0.76)], 11, 7))
    part('Line30__tubes', 'Black', *tubes, last=2)
    part('Line30__wires', 'Steel', *wires, last=2)
    part('Line30__screws', 'Brass', *screws, last=0)
    part('Line30__guides', 'Paint', *[box(-90, 90, CY + 300, CY + hy + 22, zz - 5, zz + 5) + ' | cut(%s)' % box(-58, 58, CY + 290, CY + hy - 4, zz - 20, zz + 20) for zz in (-560,)],
         *[box(*sorted((s * 292, s * 336)), 742, 758, -640, -622) for s in both], last=0)
