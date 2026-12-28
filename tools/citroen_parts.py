"""The list of parts of the Citroen 11 (tools/citroen_source.py has the curves and the helpers, and explains the axes)."""
import numpy as np


def parts(c, L, let, part, both):
    box, rod, strip, turned, sheet, cutter, cutter_end, outline, on_side, on_end, f, pt, pts, seg = (
        c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.outline, c.on_side, c.on_end, c.f, c.pt, c.pts, c.seg)
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731

    def shell(G, t):
        """A skin t thick whose outside is the net G."""
        return sheet(c.pushed(G, -t / 2), t)

    def band(P, wide, thick, up, closed=False):
        """A flat strip lying across `up`."""
        return 'sweep(rect2d(%s,%s),%s,%sup=(%.3f,%.3f,%.3f))' % (f(wide), f(thick), pts(P), 'closed=true,' if closed else '', up[2], -up[0], up[1])

    # ================= the body: one skin, its openings and what fills them
    G = c.skin(1815, -2130, lod(42, 24, 16, 10), lod(16, 10, 7, 5))
    let('_doorsR', cutter(outline(c.FRONT_DOOR, 3), 450, 900))
    let('_doorsL', cutter(outline(c.FRONT_DOOR, 3), -900, -450))
    let('_reardoorsR', cutter(outline(c.REAR_DOOR, 3), 450, 900))
    let('_reardoorsL', cutter(outline(c.REAR_DOOR, 3), -900, -450))
    let('_screen', cutter_end(outline(c.SCREEN), 200, 760))
    let('_back', cutter_end(outline(c.BACKLIGHT), -1900, -1200))
    let('_arches', 'cyl(390,1800,segs=%d,axis="y",at=(-1600,0,318)) | cut(box(900,1000,900,at=(-1600,0,318)))' % lod(28, 18, 12, 8))
    openings = ''.join(' | cut(%s)' % x for x in ('_doorsR', '_doorsL', '_reardoorsR', '_reardoorsL', '_screen', '_back'))
    part('telo__skin', 'Paint', shell(G, lod(12, 6, 6, 6)) + openings + ' | cut(_arches)')

    mid = G[:, G.shape[1] // 2, 2]
    near = np.flatnonzero((mid > -1500) & (mid < 760))
    D = G[max(near[0] - 1, 0):near[-1] + 2]
    let('_thick', shell(D, lod(26, 26, 24, 20)))
    let('_lip', sheet(c.pushed(D, -16), 3))
    let('_inner', sheet(c.pushed(c.skin(700, -1330, lod(18, 10, 8, 6), lod(12, 7, 6, 5)), -29), 6))
    lips = []
    for s, side in ((1, 'R'), (-1, 'L')):
        for (o, w, name) in ((c.FRONT_DOOR, c.FRONT_WINDOW, {1: 'DOOR01', -1: 'DOOR00'}[s]), (c.REAR_DOOR, c.REAR_WINDOW, {1: 'DOOR02', -1: 'DOOR03'}[s])):
            lo, hi = (450, 900) if s > 0 else (-900, -450)
            part(name + '__panel', 'Paint', '_thick | intersect(%s) | cut(%s)' % (cutter(outline(o), lo, hi), cutter(outline(w), lo - 50, hi + 50)))
            part(name + '__card', 'Cloth', '_inner | intersect(%s) | cut(%s)' % (cutter(outline(o, -6), lo, hi), cutter(outline(w, 1.5), lo - 50, hi + 50)), last=2)
            # a lip behind the door's edge, so that no daylight comes through the gap
            lips.append('_lip | intersect(%s) | cut(%s)' % (cutter(outline(o, 14), lo, hi), cutter(outline(o, -8), lo - 50, hi + 50)))
            pane = {'DOOR00': 'Object06', 'DOOR01': 'Object020', 'DOOR02': 'Object04', 'DOOR03': 'Object05'}[name]
            if L == 0:                                                     # the panes are the same at every distance
                P = sheet(c.pushed(c.skin(640, -1300, 14, 9), -20), 3)
                part(pane + '__pane', 'Glass', P + ' | intersect(%s)' % cutter(outline(w, 5), lo, hi))
            front = o is c.FRONT_DOOR
            # outside: the handle, two hinges; inside: the handle and the window's crank
            zh, yh, to = (402, 893, -1) if front else (-1112, 888, 1)
            x = c.side_x(zh, yh)
            part(name + '__handle', 'Chrome', rod([(s * (x - 6), yh, zh), (s * (x + 34), yh, zh)], 9, 8),
                 rod([(s * (x + 32), yh, zh - to * 8), (s * (x + 36), yh + 3, zh + to * 26), (s * (x + 40), yh - 2, zh + to * 62), (s * (x + 37), yh - 16, zh + to * 94)], 7, 7), last=1)
            part(name + '__boss', 'Chrome', turned([(17, -4), (17, 4), (10, 9), (0, 9)], (s * x, yh, zh), (s, 0, 0), 10), last=0)
            zi, yi, zc = (330, 820, 110) if front else (-1010, 820, -800)
            xi, xc = c.side_x(zi, yi) - 32, c.side_x(zc, 800) - 32
            part(name + '__inside', 'Chrome', turned([(14, 0), (14, 10), (8, 20), (0, 20)], (s * xi, yi, zi), (-s, 0, 0), 8),
                 rod([(s * (xi - 16), yi, zi), (s * (xi - 22), yi - 14, zi + to * 34), (s * (xi - 22), yi - 38, zi + to * 58)], 6, 6),
                 turned([(16, 0), (16, 8), (0, 12)], (s * xc, 800, zc), (-s, 0, 0), 8),
                 rod([(s * (xc - 8), 800, zc), (s * (xc - 14), 868, zc + 8), (s * (xc - 40), 870, zc + 8)], 6, 6), last=0)
    part('Mesh03__lip', 'Black', *lips, last=1)
    part('telo__hinges', 'Black', *[box(*sorted((s * (c.side_x(-368, y) - 5), s * (c.side_x(-368, y) + 11))), y - 32, y + 32, -379, -357)
                                    for s in both for y in (1075, 545)], last=1)

    # ---- the gutter over the doors
    rail = [(462, 950), (411, 1085), (364, 1213), (318, 1262), (236, 1306), (0, 1322), (-350, 1327), (-790, 1320), (-975, 1287), (-1098, 1172), (-1184, 1003), (-1210, 870)]
    q = c.spline([(z, y, 0) for z, y in rail], lod(14, 10, 8, 6))[:, :2]
    part('telo__gutter', 'Paint', *[rod(on_side(q, 2, s), 7, 4) for s in both], last=1)

    # ---- the windscreen's frame and wipers, the rear window's rim
    p = outline(c.SCREEN, 9)
    P = [on_end(x, y, 540, 290, 3) for x, y in p]
    tip = (0, 0.42, 0.91)
    part('telo__screenframe', 'Chrome', band(P, 20, 8, tip, True), last=1)
    if L == 0:
        R = [[on_end(x, y, 540, 290, -14) for x in np.linspace(-496, 496, 9)] for y in (1064, 1180, 1292)]
        part('Object03__pane', 'Glass', sheet(R, 3) + ' | intersect(%s)' % cutter_end(outline(c.SCREEN, 6), 200, 760))
        R = [[on_end(x, y, -1720, -1330, -14) for x in np.linspace(-402, 402, 7)] for y in (1002, 1112, 1222)]
        part('Object11__pane', 'Glass', sheet(R, 3) + ' | intersect(%s)' % cutter_end(outline(c.BACKLIGHT, 6), -1900, -1200))
    wipers = []
    for x in (-175, 175):
        o, b0, b1 = on_end(x, 1306, 540, 285, 0), on_end(x - 62, 1216, 540, 290, 18), on_end(x - 118, 1120, 540, 290, 9)
        m = on_end(x - 34, 1264, 540, 290, 12)
        wipers += [rod([o, o + a((0, 14, 18)), b0], 5, 6), band([m, (m + b1) / 2, b1], 5, 12, tip)]
    part('telo__wipers', 'Black', *wipers, last=0)
    P = [on_end(x, y, -1720, -1330, 1) for x, y in outline(c.BACKLIGHT, 6)]
    part('telo__backrim', 'Black', band(P, 14, 6, (0, 0.6, -0.8), True), last=0)

    # ================= the grille: the shell's lip, the bars, the double chevron
    e = c.section(1815, lod(16, 10, 7, 5))
    ring = np.vstack((e, (e * (-1, 1, 1))[-2:0:-1]))
    plane = lambda x, y, d=0.0: a((x, y, 1815 + (968 - y) * 0.27 - 0.16 * abs(x) + d))      # noqa: E731

    def inside(d):                                                         # the ring d further in
        y = ring[:, 1] - 720
        return np.stack((ring[:, 0] * (1 - d / 226), 720 + y * (1 - d * np.where(y > 0, 1 / 248, 1.5 / 385))), 1)
    lip = [[plane(x, y, d) for x, y in inside(i)] for i, d in ((1, -3), (10, 6), (22, 5), (27, -22))]
    part('telo__nose', 'Paint', sheet(lip, 4)[:-1] + ',closed=true)', last=2)
    hole = inside(27)
    half = hole[:len(e)]
    wide = inside(15 if L == 0 else 8)[:len(e)]                                             # (the plate behind reaches under the lip)
    behind = np.argsort(wide[:, 1])
    order = np.argsort(half[:, 1])
    low, high = half[order[0], 1], half[order[-1], 1]
    width = lambda y: float(np.interp(y, half[order, 1], half[order, 0]))                    # noqa: E731
    ys = np.linspace(wide[behind[0], 1], wide[behind[-1], 1], 12) if L == 0 else wide[behind, 1]
    back = -20 if L == 0 else -5
    part('telo__grilleback', 'Black', sheet([[plane(x * max(float(np.interp(y, wide[behind, 1], wide[behind, 0])), 3), y, back) for x in (-1, -0.5, 0, 0.5, 1)] for y in ys], 4))
    bars = []
    for k in range(-13, 14):
        x = k * 14.6
        ok = [y for y in np.linspace(low, high, 200) if width(y) > abs(x) + 1]
        if k and ok:
            bars.append(band([plane(x, ok[0], -7), plane(x, ok[-1], -7)], 6, 9, (0, 0.26, 0.966)))
    part('telo__bars', 'Black', *bars, last=0)
    part('telo__rib', 'Paint', band([plane(0, low, 0), plane(0, high, 0)], 13, 14, (0, 0.26, 0.966)), last=1)
    chev = []
    for top, drop in ((872, 206), (776, 219)):
        for s in both:
            yy = top - drop
            chev.append(band([plane(s * 5, top, 5), plane(s * (width(yy) + 1), yy, 5)], 21, 9, (0, 0.26, 0.966)))
    part('telo__chevrons', 'Chrome', *chev, last=1)
    part('telo__crankhole', 'Black', turned([(0, -4), (17, -4), (19, 12), (30, 14), (36, 8), (36, -8)], plane(0, 462, 4), (0, 0.26, 0.966), 16), last=0)
    # the strip along the bonnet with the badge on its nose
    ridge = [a((0, np.interp(z, c._B[::-1, 0], c._B[::-1, 3]) + 2, z)) for z in (1800, 1500, 1100, 800, 545)]
    part('telo__ridge', 'Chrome', band(ridge, 13, 9, (0, 1, 0)), last=1)
    part('telo__badge', 'Chrome', 'loft([(0,rect2d(16,12)),(22,rect2d(40,22)),(58,rect2d(30,16)),(84,rect2d(8,6))]) | rot(0,-78,0) | move%s' % pt((0, 977, 1832)), last=0)

    # ---- the flaps' little handles, the bonnet's catches
    hold = []
    for s in both:
        for z, y, to in ((1598, 812, -1), (868, 716, 1)):
            x = c.side_x(z, y) + 9
            hold.append(rod([(s * (x - 11), y, z), (s * x, y, z), (s * (c.side_x(z + to * 40, y + 2) + 9), y + 2, z + to * 44)], 4.5, 6))
        P = [(1018, 560), (985, 566), (920, 556), (892, 540)]
        hold.append(rod([(s * (c.side_x(z, y) + d), y, z) for (z, y), d in zip(P, (0, 15, 15, 2))], 6, 5))
    part('telo__catches', 'Chrome', *hold, last=0)

    # ================= the tail: the spare wheel under its cover, the lid's handles, the tank's cap
    out = (0, 0.612, -0.791)
    at = on_end(0, 668, -2100, -1640)
    part('telo__spare', 'Paint', turned([(0, 112), (58, 112), (66, 119), (92, 124), (218, 118), (232, 125), (280, 121), (316, 102), (334, 66), (338, 22), (330, -30), (0, -30)], at, out, 24))
    part('telo__sparecap', 'Chrome', turned([(52, 108), (50, 122), (34, 132), (0, 136)], at, out, 14), last=1)
    grips = []
    for s in both:
        h = on_end(s * 408, 822, -1900, -1620)
        n = a(out)
        d = a((0, 0.791, 0.612))
        grips += [turned([(13, -6), (13, 12), (0, 16)], h, out, 6), rod([h + n * 10, h + n * 22 - d * 20, h + n * 18 - d * 88], 7, 4)]
    part('telo__lidgrips', 'Chrome', *grips, last=0)
    h = on_end(492, 610, -2060, -1620)
    part('telo__fillercap', 'Chrome', turned([(26, -25), (26, 26), (33, 26), (33, 44), (26, 50), (0, 52)], h, (0.42, 0.62, -0.66), 12), last=1)

    # ================= wings
    nu, nv = lod(25, 14, 9, 6), lod(12, 8, 6, 4)
    for s, fr, re, lamp in ((1, 'Mesh02', 'Mesh06', 'Object01'), (-1, 'Mesh05', 'Mesh01', 'Object02')):
        t = a((s, 1, 1))
        part(fr + '__wing', 'Paint', shell(c.net(c.FRONT, nu, nv) * t, 3))
        part(re + '__wing', 'Paint', shell(c.net(c.REAR, nu, nv) * t, 3))
        # beads along the openings
        q = c.net(c.FRONT, lod(18, 12, 8, 6), 9)[:, 0]
        part(fr + '__bead', 'Paint', rod(q * t, 6, 4), last=0)
        q = c.net(c.REAR, lod(18, 12, 8, 6), 9)[:, 0]
        part(re + '__bead', 'Paint', rod(q * t, 6, 4), last=0)
        # the stone guard at the rear wing's foot, the rubber flap at the front one's end
        part(re + '__guard', 'Steel', shell(c.pushed(c.net(c.REAR, lod(8, 5, 4, 3), 9, (0.0, 0.15), (0.12, 0.66)) * t, 4), 4), last=1)
        part(fr + '__flap', 'Rubber', sheet([[(s * x, y, z) for x in (610, 690, 765)] for y, z in ((230, 566), (140, 556), (70, 540))], 6), last=1)
        # headlamps on their stalks, tied to the bonnet
        X = s * (400 if s > 0 else 397)
        part(lamp + '__case', 'Paint', turned([(0, -212), (26, -198), (60, -156), (87, -98), (101, -42), (105, 0), (0, 0)], (X, 818, 1915), (0, 0, 1), 20))
        part(lamp + '__ring', 'Paint', turned([(105, -10), (111, -8), (112, 6), (106, 13), (98, 13), (98, 4), (105, -10)], (X, 818, 1915), (0, 0, 1), 20), last=1)
        part(lamp + '__lens', 'Lens', turned([(0, 17), (52, 14), (100, 5), (0, 5)], (X, 818, 1915), (0, 0, 1), 20), last=2)
        part(lamp + '__stalk', 'Paint', rod([(X, 740, 1850), (X + s * 14, 640, 1846)], 18, 8), rod([(X, 760, 1836), (s * 325, 752, 1800), (s * 215, 756, 1786)], 13, 7), last=2)
        # rear lamps on the wings' ends
        name = 'Blinkr02' if s > 0 else 'Blinkr03'
        part(name + '__case', 'Paint', turned([(34, 70), (34, 6), (38, 2), (38, -3), (30, -4), (0, -4)], (s * 640, 452, -2202), (0, 0, 1), 12), last=2)
        part(name + '__lens', 'Red', turned([(31, 0), (30, -9), (18, -15), (0, -17)], (s * 640, 452, -2202), (0, 0, 1), 12), last=2)

    # ================= bumpers and plates
    def blade(y0, z0, bend, w=1.0):
        P = [(-764, 6, 116), (-742, 4, 66), (-600, 6, 32), (-400, 3, 12), (-200, -8, 2), (0, -12, 0), (200, -8, 2), (400, 3, 12), (600, 6, 32), (742, 4, 66), (764, 6, 116)]
        return [(x * w, y0 + y, z0 + bend * b) for x, y, b in P]

    def half_round(P):
        q = ((-4, -41), (3, -41), (9, -26), (11, 0), (9, 26), (3, 41), (-4, 41)) if L < 2 else ((-4, -41), (10, 0), (-4, 41))
        return 'sweep([%s],%s,up=(0,0,1))' % (','.join('(%s,%s)' % (f(u), f(v)) for u, v in q), pts(P[::lod(1, 1, 2, 5)]))
    part('Loft06__blade', 'Chrome', half_round(blade(300, 2196, -1)))
    part('Loft05__blade', 'Chrome', half_round([(-x, y, z) for x, y, z in blade(306, -2352, 1)]))
    part('Loft06__irons', 'Chassis', *[strip([(s * 300, 296, 1900), (s * 330, 300, 2080), (s * 420, 302, 2154), (s * 560, 304, 2146)], 38, 9) for s in both], last=1)
    part('Loft05__irons', 'Chassis', *[strip([(s * 330, 306, -2050), (s * 360, 306, -2250), (s * 430, 308, -2308), (s * 560, 310, -2300)], 38, 9) for s in both], last=1)
    part('Rectangle01__plate', 'Plate', sheet([[(x, 294 + y, 2214 - 14 * (x / 232) ** 2) for x in (-232, -116, 0, 116, 232)] for y in (-58, 58)], 4), last=2)
    # the rear one stands on the left wing, on a shield that carries the lamp too
    part('Rectangle02__plate', 'Plate', cutter_end([(-805, 556), (-805, 672), (-445, 672), (-445, 556)], -2158, -2153), last=2)
    part('Rectangle02__shield', 'Paint', cutter_end([(-790, 560), (-460, 560), (-560, 430), (-600, 405), (-680, 405), (-712, 430)], -2154, -2150), last=1)
    part('Rectangle02__lamp', 'Paint', box(-650, -600, 676, 694, -2182, -2146), last=0)

    # ================= below
    rows = []
    for z in c.stations(lod(12, 8, 6, 4), 1700, -2110):
        q = c.section(z)[0]
        rows.append([(x * q[0], q[1] + 6, z) for x in (-1, 0, 1)])
    part('telo__floor', 'Chassis', sheet(rows, 5))
    for s in both:
        t = np.radians(np.linspace(4, 176, lod(10, 7, 5, 5)))
        arc = [(318 + 396 * np.sin(u), -1600 + 396 * np.cos(u)) for u in t]
        part('telo__well%s' % ('R' if s > 0 else 'L'), 'Chassis', sheet([[(s * x, y, z) for y, z in arc] for x in (546, 720)], 4),
             cutter([(z, y) for y, z in arc], *sorted((s * 543, s * 549))), last=2)
    part('telo__cradle', 'Chassis', box(-120, 120, 232, 330, 1500, 1890), box(-400, 400, 262, 312, 1880, 1925),
         *[rod([(s * 290, 300, 1240), (s * 300, 290, 1660), (s * 300, 292, 1960)], 34, 6) for s in both], last=2)
    part('telo__arms', 'Chassis', *[rod([(s * 290, 236, 1700), (s * 575, 216, 1650), (s * 290, 236, 1560)], 17, 5) for s in both],
         *[rod([(s * 290, 420, 1642), (s * 560, 404, 1642)], 17, 5) for s in both], last=1)
    part('telo__exhaust', 'Chassis', rod([(150, 192, 1300), (170, 166, 1000), (170, 166, -900), (250, 170, -1150), (262, 236, -1500), (262, 214, -1950), (264, 212, -2325)], 21, 6), last=1)
    part('telo__silencer', 'Chassis', rod([(170, 158, 420), (170, 158, -260)], 58, 12), last=1)
    part('AXIS00__shafts', 'Chassis', rod([(-560, 318, 1642), (560, 318, 1642)], 20, 8), *[rod([(s * 440, 318, 1642), (s * 570, 318, 1642)], 46, 10) for s in both], last=2)
    part('AXIS01__beam', 'Chassis', rod([(-610, 318, -1600), (610, 318, -1600)], 30, 8), last=2)

    # ================= inside: the lining with the same openings, floor, scuttle, dashboard
    N = c.skin(440, -1660, lod(18, 12, 9, 6), lod(11, 8, 7, 5))
    part('Mesh03__lining', 'Cloth', sheet(c.pushed(N, lod(-26, -26, -46, -46)), 12) + openings, last=2)
    fore = np.array([c.section(q, lod(20, 12, 8, 6))[:lod(12, 7, 5, 4)] for q in np.linspace(825, 405, lod(5, 4, 3, 3))])
    part('Mesh03__kick', 'Cloth', *[sheet(c.pushed(fore * a((s, 1, 1)), -26), 5) for s in both], last=2)
    part('Plech01__floor', 'Black', sheet([[(x * w, y, z) for x in (-1, -0.33, 0.33, 1)] for z, y, w in
                                           ((800, 520, 520), (640, 300, 570), (300, 284, 600), (-300, 284, 610), (-660, 284, 612), (-1290, 284, 540))], 5), last=2)
    part('Mesh03__scuttle', 'Black', sheet([[(x * w, y, 806) for x in (-1, 0, 1)] for y, w in ((500, 500), (700, 535), (985, 420))], 5), last=1)
    part('Mesh03__rearwall', 'Cloth', sheet([[(x, y, z) for x in (-575, 0, 575)] for y, z in ((284, -1296), (700, -1330), (950, -1420), (968, -1440))], 5), sheet([[(x, y, z) for x in (-500, 0, 500)] for y, z in ((966, -1436), (966, -1600))], 5), last=2)
    q = c.pushed(np.array([c.section(530, lod(14, 9, 7, 6)), c.section(505, lod(14, 9, 7, 6)), c.section(480, lod(14, 9, 7, 6))]), -24)[1]
    q = q[q[:, 1] > 835]
    x, y = q[:, 0], q[:, 1]
    x, y = np.concatenate((x, -x[-2::-1])), np.concatenate((y, y[-2::-1]))
    low_ = np.minimum(y - 40, 725)
    dash = [np.stack((x, y, 0 * y + 512), 1), np.stack((x * 0.995, y - 22, 0 * y + 462), 1), np.stack((x * 0.99, y - 40, 0 * y + 450), 1),
            np.stack((x * 0.985, low_, 0 * y + 456), 1), np.stack((x * 0.985, low_ - 18, 0 * y + 480), 1)]
    if L:
        dash = dash[1:4]
    part('Mesh03__dash', 'Black', sheet(dash, 5), last=2)
    part('Mesh03__speedo', 'Black', 'extrude2d(rect2d(158,150,r=34,segs=3),0,12) | bevel(top_rim,4) | rot(90,0,-90) | move%s' % pt((-405, 830, 452)), last=0)
    part('Mesh03__knobs', 'Chrome', *[turned([(4, 0), (4, 16), (11, 18), (10, 27), (0, 28)], (x, y, 452), (0, 0, -1), 6)
                                      for x, y in ((-215, 868), (-215, 800), (-130, 870), (60, 870), (60, 800), (-500, 760))], last=0)
    part('Mesh03__ashtray', 'Chrome', box(120, 210, 878, 886, 440, 452), box(330, 342, 800, 812, 436, 452), last=0)
    part('Mesh03__column', 'Black', rod([(-296, 868, 338), (-296, 716, 664)], 24, 10), last=1)
    part('Mesh03__mirror', 'Black', 'box(16,170,48,at=(338,0,1238)) | bevel(vertical,5)', rod([(0, 1262, 340), (0, 1318, 300)], 5, 6), last=0)
    part('sajtr__lever', 'Chrome', rod([(-52, 800, 456), (-54, 806, 400), (-58, 822, 330)], 6, 6), last=1)
    part('sajtr__knob', 'Black', 'sphere(17,segs=%d,rings=%d) | move%s' % (seg(10), 6, pt((-58, 824, 326))), last=1)
    for name, x in (('pedals', -389), ('pedals05', -172), ('pedals06', -268)):
        part(name + '__arm', 'Black', rod([(x, 470, 770), (x, 400, 720), (x, 372, 655)], 8, 6), 'box(14,62,58,at=(0,0,0)) | rot(0,-28,0) | move%s' % pt((x, 378, 645)), last=1)

    # ---- seats: ribbed cushions in a frame of tubes
    def seat(name, x0, x1, y0, y1, z0, z1, back0, back1, top, tubes):
        w, m = x1 - x0, (x0 + x1) / 2
        n = lod(5, 4, 3, 2)
        ends = lod((0.0, 0.10, 0.5, 0.90, 1.0), (0.0, 0.10, 0.90, 1.0), (0.0, 0.5, 1.0), (0.0, 1.0))
        puff = lambda u, t: 0 if L > 1 else -t * (abs(2 * u - 1) ** 6)                  # noqa: E731
        zs = lod((z0, z0 + 40, (z0 + z1) / 2, z1 - 45, z1), (z0, z0 + 50, z1 - 50, z1), (z0, z1), (z0, z1))
        tops = [[(x0 + w * u, y1 + puff(u, 26) + (-34 if z == z1 else 0) + (14 if z1 - 60 < z < z1 else 0), z) for u in ends] for z in zs]
        body = 'sheet([%s],t=1)' % ','.join(pts(r) for r in [[(p[0], y0, p[2]) for p in tops[0]]] + tops + [[(p[0], y0, p[2]) for p in tops[-1]]])
        ys = lod((0.0, 0.12, 0.5, 0.88, 1.0), (0.0, 0.12, 0.88, 1.0), (0.0, 1.0), (0.0, 1.0))
        fr = [[(x0 + w * u, y1 - 30 + (top - y1 + 30) * v, back0 + (back1 - back0) * v + (14 if 0 < v < 1 and 0 < u < 1 else 0) - (26 if v == 1 else 0)) for u in ends] for v in ys]
        thick = 78
        bk = [[(p[0], p[1], p[2] - thick + (18 if v == 1 else 0)) for p in r] for r, v in zip(fr, ys)][::-1]
        back = 'sheet([%s],t=1)' % ','.join(pts(r) for r in fr + bk)
        part(name + '__cushion', 'Seat', body)
        if L > 1:                                                          # far away a plain leaning box
            back = 'side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in ((back0, y1 - 30), (back1, top), (back1 - thick, top), (back0 - thick, y1 - 30))), f(-x1), f(-x0))
        part(name + '__back', 'Seat', back)
        ends_ = []
        for s in (0, 1):                                                   # the cushion's and the back's sides
            x = x0 + w * s
            ends_.append('sheet([%s],t=1)' % ','.join(pts(r) for r in ([(x, y0, z) for z in zs], [(x, t[0][1], t[0][2]) for t in tops])))
            if L < 2:
                ends_.append('sheet([%s],t=1)' % ','.join(pts(r) for r in ([r[0 if s == 0 else -1] for r in fr], [r[0 if s == 0 else -1] for r in bk[::-1]])))
        part(name + '__sides', 'Seat', *ends_, last=2)
        if tubes:
            t = []
            for s in both:
                X = m + s * (w / 2 + 9)
                t.append(rod([(X, 292, z1 - 60), (X, y0 + 30, z1 - 40), (X, y0 + 34, z0 + 10), (X, y1 + 60, back0 - 46), (X, top - 40, back1 - 52), (X - s * 30, top - 2, back1 - 56), (m, top + 4, back1 - 58)], 10, 6))
                t.append(rod([(X, 292, z0 + 30), (X, y0 + 34, z0 + 30)], 10, 6))
            part(name + '__tubes', 'Chrome', *t, last=1)
    seat('sed00', -536, -66, 335, 470, -205, 205, -205, -318, 942, True)
    seat('sed03', 76, 546, 335, 470, -205, 205, -205, -318, 942, True)
    seat('sed04', -530, 530, 330, 470, -1085, -672, -1085, -1185, 952, False)

    # ---- the driver's mirror
    part('Cylinder13__glass', 'Lens', turned([(0, -1), (46, -1), (46, -3)], (-712, 1090, 440), (0.12, 0, -1), 14), last=0)
    part('Cylinder13__mirror', 'Chrome', turned([(48, 0), (48, 6), (34, 18), (0, 24)], (-712, 1090, 440), (-0.12, 0, 1), 14),
         rod([(-(c.side_x(452, 990) - 4), 990, 452), (-690, 1040, 452), (-708, 1086, 454)], 6, 6), last=1)

    # ================= about their own frames: the wheel (its outside to the left) and the steering wheel
    o = (-1, 0, 0)
    tyre = [(204, 34), (222, 47), (255, 55), (292, 54), (325, 44), (343, 28), (350, 8), (351, -22), (350, -52), (343, -72), (325, -88), (292, -98), (255, -99), (222, -91), (204, -78)]
    if L:
        tyre = [tyre[i] for i in lod(0, (0, 2, 4, 6, 8, 10, 12, 14), (0, 3, 6, 8, 11, 14), (0, 4, 10, 14))]
    part('WHEEL__tire', 'Rubber', turned(tyre + tyre[:1], (0, 0, 0), o, exactly=lod(28, 18, 13, 10)))
    part('WHEEL__rim', 'Wheel', turned([(213, 34), (208, 44), (199, 40), (193, 20), (193, -20), (213, 34)], (0, 0, 0), o, exactly=lod(28, 18, 13, 10)), last=1)
    disc = [(195, 14), (186, 21), (150, 25), (141, 31), (128, 53), (104, 69), (76, 76), (0, 77), (0, 70), (76, 69), (120, 46), (142, 17), (195, 8)]
    if L:
        disc = [(200, 34), (190, 20), (142, 28), (124, 56), (76, 76), (0, 77), (0, 60), (190, 6)] if L == 1 else [(212, 36), (145, 28), (76, 76), (0, 78), (0, 60), (212, 6)]
    k = [i for i, q in enumerate(disc) if q[0] == 0][1]
    disc = disc[k:] + disc[:k]                                             # from the axis round to the axis
    e = turned(disc, (0, 0, 0), o, exactly=lod(24, 18, 13, 10))
    if L == 0:
        hole = '[(-19,151),(19,151),(23,184),(-23,184)]'
        e += ' | cut(union([%s]))' % ','.join('side(%s,-20,60) | rot(0,%d,0)' % (hole, 30 * k) for k in range(12))
    part('WHEEL__disc', 'Wheel', e)
    part('WHEEL__drum', 'Black', turned([(192, -8), (0, -8), (0, -64), (160, -64), (178, -40), (192, -8)], (0, 0, 0), o, exactly=lod(16, 10, 8, 8)), last=1)
    part('WHEEL__cap', 'Chrome', turned([(62, 72), (60, 84), (48, 95), (24, 101), (0, 102)], (0, 0, 0), o, 18), last=2)
    u = np.linspace(0, 2 * np.pi, lod(30, 18, 12, 8), endpoint=False)
    part('SWHEEL__rim', 'Black', 'sweep(circle2d(12,segs=%d),%s,closed=true)' % (lod(7, 5, 4, 3), pts([(190 * np.sin(t), 190 * np.cos(t), -100) for t in u])))
    spokes = []
    for t in np.radians((0, 120, 240)):
        spokes.append(rod([(r * np.sin(t), r * np.cos(t), z) for r, z in ((30, -78), (80, -76), (140, -88), (186, -100))], 9, 6))
    part('SWHEEL__spokes', 'Black', *spokes, last=2)
    part('SWHEEL__hub', 'Black', turned([(0, 104), (26, 103), (28, 99), (34, 98), (42, 88), (44, 60), (34, 20), (0, 20)], (0, 0, 0), (0, 0, -1), 16), last=2)
