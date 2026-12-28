"""The list of parts of the Tiger (tools/tiger_source.py has its measures and explains the axes; X right, Y up, Z ahead, mm)."""
import numpy as np

a_ = np.array
LOADER = (600.0, -95.0)                                  # the loader's hatch: X, Z from the turret's axis
CUPOLA = (-516.0, -374.0)
DRIVER = -522.0
MUFFLER = 380.0
UP = a_((0.0, np.cos(np.radians(9)), -np.sin(np.radians(9))))       # up along the rear plate
SKIRTS = {1: (('blatnik02', 320, 1610), ('blatnik01', -1000, 312), ('blatnik08', -2310, -1008), ('blatnik03', -3610, -2318)),
          -1: (('blatnik07', 320, 1610), ('blatnik06', -1000, 312), ('blatnik05', -2310, -1008), ('blatnik04', -3610, -2318))}
GRIDS = ((-2740.0, -1950.0), (-3690.0, -3240.0))         # the engine deck's gratings, along
GRID_X = 548.0, 1490.0

# Tow cables on the hull's sides: the side, then Z, Y
CABLES = ((1, ((1480, 1668), (1330, 1742), (600, 1722), (-300, 1742), (-1200, 1716), (-2100, 1738), (-2900, 1712), (-3320, 1650))),
          (1, ((1400, 1628), (1180, 1650), (400, 1634), (-500, 1654), (-1400, 1632), (-2300, 1652), (-3120, 1624))),
          (-1, ((1500, 1690), (1300, 1744), (400, 1728), (-500, 1744), (-1400, 1722), (-2300, 1740), (-3240, 1700), (-3400, 1610))),
          (-1, ((1340, 1610), (1100, 1652), (200, 1640), (-700, 1656), (-1600, 1636), (-2500, 1652), (-3200, 1612))))


def hull(s, L, part, early):
    box, rod, turned, solid, tan = s.box, s.rod, s.turned, s.solid, s.tan
    lod = lambda *v: v[L]                                                   # noqa: E731
    W, B = s.WIDE, s.TUB
    fz, rz, gy = s.front_z, s.rear_z, s.glacis_y

    # ================= plates
    part('telo__upper', 'Paint', solid([(fz(1340), 1340), (fz(1855), 1855), (fz(1855) - 58, 1855), (fz(1855) - 74, s.ROOF), (rz(s.ROOF) + 84, s.ROOF), (rz(1825) + 78, 1825),
                                        (rz(1825), 1825), (rz(1340), 1340)], -W, W, 'side'))
    part('telo__tub', 'Paint', solid([s.TIP, s.CHIN, s.BELLY, s.HEEL, s.TAIL, (rz(1345), 1345), (1690, 1345), s.FOOT], -B, B, 'side'))
    part('telo__lips', 'Paint', *[box(*sorted((k * (W - 80), k * W)), 1790, 1826, rz(1826) + 40, fz(1826) - 40) for k, _ in s.BOTH], last=2)
    part('telo__cheeks', 'Paint', *[solid(P, *sorted((k * (B - 62), k * (B + 2))), 'side') for k, _ in s.BOTH for P in (
        [(2300, 1306), (2542, 1280), (2592, 1020), (2580, 930), (2330, 650), (2160, 600), (1900, 520), (1900, 1250)],
        [(-3500, 1180), (-3712, 1120), (-3728, 900), (-3650, 730), (-3500, 640)])])
    part('telo__drives', 'Paint', *[turned([(0, 940), (300, 940), (325, 985), (325, 1008), (240, 1038), (0, 1050)], (0, 854, 1962), (k, 0, 0), 16) for k, _ in s.BOTH], last=1)
    # the guards over the tracks' front, on hinges
    part('telo__guards', 'Paint', *[solid([(1692, gy(1692) + 3), (2466, gy(2466) + 3), (2470, gy(2470) - 26), (2462, gy(2462) - 26), (2458, gy(2458) - 6), (1692, gy(1692) - 6)],
                                          *sorted((k * (B - 4), k * 1572)), 'side') for k, _ in s.BOTH],
         *[solid([(1730, gy(1730) + 1), (2440, gy(2440) + 1), (2440, gy(2440) - 6), (1730, gy(1730) - 6)], *sorted((k * 1572, k * 1722)), 'side') for k, _ in s.BOTH])
    part('telo__hinges', 'Paint', *[solid([(z, gy(z) + 2), (z + 70, gy(z + 70) + 2), (z + 70, gy(z + 70) + 18), (z, gy(z) + 18)], *sorted((k * x, k * (x + 34))), 'side')
                                    for k, _ in s.BOTH for x in (950, 1555) for z in (1840, 2060, 2280)], last=0)

    # ================= the front
    part('Box01__block', 'Paint', solid([(1690, 1428), (1792, 1431), (1786, 1494), (1684, 1506)], DRIVER - 292, DRIVER + 292, 'side'),
         solid([(1680, 1520), (1768, 1521), (1756, 1614), (1662, 1630)], DRIVER - 236, DRIVER + 236, 'side'),
         *[solid([(1680, 1490), (1750, 1490), (1722, 1646), (1650, 1652)], DRIVER + x, DRIVER + x + 54, 'side') for x in (-292, 238)])
    part('Box01__slit', 'Dark', box(DRIVER - 170, DRIVER + 170, 1498, 1560, 1690, 1750))     # (its top is above the driver's eye: from below he does not see it)
    at = (s.MG[0], s.MG[1], fz(s.MG[1]))
    ball = turned([(0, -40), (174, -40), (174, 22), (160, 62), (126, 100), (72, 122), (0, 124)], at, (0, 0.156, 0.988), 24)
    if L < 2:
        ball += ' | cut(%s)' % box(at[0] - 66, at[0] + 66, at[1] - 50, at[1] + 50, 1736, 1900)
    part('telo__ball', 'Paint', ball)
    part('telo__ballport', 'Dark', box(at[0] - 65, at[0] + 65, at[1] - 49, at[1] + 49, 1700, lod(1739, 1739, 1801, 1801)))
    part('telo__ballinside', 'Steel', 'sphere(56,segs=%d) | move%s' % (lod(12, 8, 6, 6), s.pt((at[0], at[1], 1735))), last=1)
    lamps = [(k * 1290, 1892, fz(1855) - 40) for k, _ in s.BOTH] if early else [(20, 1748, fz(1748) + 92)]
    part('telo__lamps', 'Paint', *[turned([(0, -78), (34, -70), (58, -30), (66, 18), (66, 27), (58, 27), (56, 16), (0, 16)], p, (0, 0, 1), 14) for p in lamps], last=1)
    part('telo__lampglass', 'Lens', *[turned([(0, 14), (57, 14), (52, 22), (0, 25)], p, (0, 0, 1), 14) for p in lamps], last=1)
    part('telo__lampfeet', 'Paint', *([box(p[0] - 16, p[0] + 16, 1796, p[1] - 40, p[2] - 40, p[2] - 8) for p in lamps] if early else [box(-10, 50, 1660, 1690, 1650, 1740), box(4, 36, 1670, 1700, 1700, 1760)]),
         last=1)
    # a shovel and a crowbar on the glacis
    on = lambda x, z, h=0: (x, gy(z) + h, z)                               # noqa: E731
    part('telo__shovelhandle', 'Wood', rod([on(-330, 1862, 26), on(560, 1846, 26)], 17, 6), last=1)
    part('telo__shovelblade', 'Steel', solid([(545, 1790), (560, 1900), (700, 1915), (800, 1850), (700, 1775)], 0, 10, 'flat') + ' | rot(0,10,0) | move(0,0,%s)' % s.f(gy(0) + 22), last=1)
    part('telo__toolclamps', 'Paint', *[box(x - 14, x + 14, gy(1855) + 1, gy(1855) + 46, 1826, 1882) for x in (-230, 130, 430)], last=0)
    if early:                                                               # spare links across the nose, behind a bar
        N = s.Plate([(-900, 1283, 2482), (900, 1283, 2482), (900, 664, 2193), (-900, 664, 2193)], (0, 900, 3000))
        mid = N.uv(N.on(x=0, y=968))
        if L == 0:
            links = []
            for i in range(11):
                u = mid[0] + (i - 5) * 140
                for w, h0, h1, z0, z1 in ((61, -318, 318, 2, 44), (17, -324, 324, 40, 84)):
                    links.append(N.solid([(u - w, mid[1] + h0), (u + w, mid[1] + h0), (u + w, mid[1] + h1), (u - w, mid[1] + h1)], z0, z1))
        else:
            links = [N.solid(s.rect(N, N.on(x=0, y=968), 1530, 640), 0, 58)]
        part('telo__noselinks', 'Track', *links)
        part('telo__nosebar', 'Paint', N.solid(s.rect(N, N.on(x=0, y=930), 1640, 46), 86, 100), *[N.solid(s.rect(N, N.on(x=x, y=930), 40, 60), 0, 98) for x in (-800, 800)], last=1)
    # shackles, ahead and behind
    U = lambda x, y, z, d: rod([(x - 44, y, z), (x - 48, y - 95, z + d), (x, y - 150, z + d * 1.4), (x + 48, y - 95, z + d), (x + 44, y, z)], 18, 6)      # noqa: E731
    part('telo__shackles', 'Paint', *[U(k * (B - 32), y, z, d) for k, _ in s.BOTH for y, z, d in ((985, 2545, 12), (1010, -3690, -14))], last=0)
    part('telo__pins', 'Paint', *[turned([(0, -78), (27, -78), (27, 78), (0, 78)], (k * (B - 32), y, z), (1, 0, 0), 8) for k, _ in s.BOTH for y, z in ((985, 2545), (1010, -3690))], last=0)

    # ================= the sides: tow cables, a trough for the aerial
    part('telo__cables', 'Steel', *[rod([(k * (W + 17), y, z) for z, y in P], 15, lod(6, 4, 4, 4)) for k, P in CABLES], last=1)
    part('telo__cableeyes', 'Steel', *[turned([(24, 0), (46, -14), (46, 14)], (k * (W + 18), y, z), (1, 0, 0), 7) for k, P in CABLES for z, y in (P[0], P[-1])], last=0)
    part('telo__clamps', 'Paint', *[box(*sorted((k * W, k * (W + 40))), y - 24, y + 24, z - 11, z + 11) for k, P in CABLES for z, y in P[1:-1]], last=0)
    for k, _ in s.BOTH:
        for i, (name, z0, z1) in enumerate(SKIRTS[k]):
            low = 1262 if i == 0 else 1220
            P = [(1571, 1398), (1571, 1370), (1849, low), (1849, low - 22), (1857, low - 22), (1857, low + 5), (1579, 1377), (1579, 1398)]
            part(name + '__skirt', 'Paint', solid([(k * x, y) for x, y in P], z0, z1, 'end'))
        flap = [(rz(1350) + 6, 1352), (-3856, 1262), (-3890, 1120), (-3882, 1118), (-3850, 1254), (rz(1350) + 6, 1342)]
        part(('Object03' if k > 0 else 'Mesh01') + '__flap', 'Paint', solid(flap, *sorted((k * 975, k * 1592)), 'side'))

    # ================= the roof
    for k, name in ((-1, 'Box04'), (1, 'Box06')):
        x = k * 870
        part('telo__hatches', 'Paint', turned([(0, -6), (292, -6), (292, 8), (274, 8), (274, 22), (262, 29), (0, 29)], (x, s.ROOF, 1100), (0, 1, 0), 28), last=2)
        part('telo__hatchhinges', 'Paint', box(x + k * 215 - 60, x + k * 215 + 60, s.ROOF, s.ROOF + 44, 1050, 1150), rod([(x - k * 140 + d, s.ROOF + h, 1010) for d, h in ((-60, 26), (-56, 58), (56, 58), (60, 26))], 8, 6),
             last=0)
        part(name + '__scope', 'Paint', solid([(1180, s.ROOF + 27), (1320, s.ROOF + 27), (1320, s.ROOF + 62), (1296, s.ROOF + 90), (1180, s.ROOF + 90)], x - k * 40 - 82, x - k * 40 + 82, 'side'), last=2)
        part(name + '__glass', 'Dark', box(x - k * 40 - 58, x - k * 40 + 58, s.ROOF + 38, s.ROOF + 60, 1300, 1323), last=1)
    part('telo__fan', 'Paint', turned([(0, 0), (165, 0), (165, 26), (150, 26), (150, 44), (128, 62), (0, 66)], (0, s.ROOF, 1300), (0, 1, 0), 18), last=2)

    # ---- the engine deck
    D = s.ROOF
    part('telo__enginehatch', 'Paint', solid(s.c.rounded([(-520, -3060), (520, -3060), (520, -2010), (-520, -2010)], 60, lod(3, 1, 1, 0)), D - 4, D + 14, 'flat'), last=2)
    part('telo__dome', 'Paint', turned([(0, 10), (262, 10), (262, 36), (232, 62), (150, 70), (0, 72)], (0, D, -2800), (0, 1, 0), 24), last=2)
    part('telo__deckhandles', 'Paint', *[rod([(x - 60, D + 10, z), (x - 55, D + 46, z), (x + 55, D + 46, z), (x + 60, D + 10, z)], 9, 6) for x in (-330, 330) for z in (-2120, -2980)],
         *[box(x - 50, x + 50, D, D + 34, -2032, -1990) for x in (-300, 300)], last=0)
    x0, x1 = GRID_X
    for k, _ in s.BOTH:
        for i, (z0, z1) in enumerate(GRIDS):
            outer = [(k * x, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
            inner = [(k * x, z) for x, z in ((x0 + 46, z0 + 40), (x1 - 46, z0 + 40), (x1 - 46, z1 - 40), (x0 + 46, z1 - 40))]
            part('telo__gridframes', 'Paint', solid(outer, D - 4, D + 24, 'flat', [inner]), last=2)
            part('telo__%s' % ('intakes' if i == 0 else 'outlets'), 'Paint', solid(inner, D - 2, D + 9, 'flat'))
        part('telo__caps', 'Paint', turned([(0, 0), (128, 0), (128, 14), (92, 16), (92, 50), (80, 60), (0, 62)], (k * 1010, D, -2985), (0, 1, 0), 16), last=1)
        part('telo__caphandles', 'Paint', box(k * 1010 - 74, k * 1010 + 74, D + 60, D + 78, -2997, -2973), box(k * 1010 - 12, k * 1010 + 12, D + 60, D + 78, -3059, -2911), last=0)
    part('telo__reardome', 'Paint', turned([(0, 0), (180, 0), (180, 40), (160, 72), (0, 80)], (-190, D, -3440), (0, 1, 0), 18), last=2)
    part('telo__rearcap', 'Paint', turned([(0, 0), (92, 0), (92, 40), (0, 46)], (250, D, -3500), (0, 1, 0), 14), last=1)

    # ================= the rear
    P = s.Plate([(-W, 1825, rz(1825)), (W, 1825, rz(1825)), (W, 669, rz(669)), (-W, 669, rz(669))], (0, 1200, -6000))
    at = lambda x, y: P.uv(P.on(x=x, y=y))                                 # noqa: E731
    n = P.at(0, 0, 1) - P.at(0, 0, 0)
    m = at(0, 930)
    part('telo__starter', 'Paint', P.solid(s.c.rounded([m + a_(q) for q in ((-190, 0), (0, -128), (190, 0), (0, 128))], 46, lod(3, 1, 0, 0)), -2, 26), last=2)
    part('telo__starterport', 'Dark', turned([(0, 20), (40, 20), (40, 30), (0, 30)], P.on(x=0, y=930), n, 10), last=1)
    part('telo__plugs', 'Paint', *[turned([(0, -4), (100, -4), (100, 18), (58, 26), (52, 58), (0, 62)], P.on(x=x, y=905), n, 14) for x in (-660, 660)], last=1)
    part('telo__hitch', 'Paint', box(-34, 34, 700, 800, rz(750) - 96, rz(750) + 20), turned([(0, -70), (20, -70), (20, 80), (0, 80)], (0, 750, rz(750) - 66), (0, 1, 0), 8), last=1)
    z = rz(1010) - 82
    part('telo__jack', 'Steel', turned([(0, -330), (52, -330), (52, -250), (68, -240), (68, 130), (44, 140), (44, 300), (74, 310), (74, 330), (0, 330)], (40, 740, rz(740) - 92), (1, 0, 0), 12), last=1) if early else None
    part('telo__jackfeet', 'Paint', *[box(x - 16, x + 16, 660, 820, rz(740) - 172, rz(740) + 20) for x in (-200, 200)], last=0) if early else None
    part('telo__convoy', 'Paint', box(-1420, -1310, 1540, 1640, rz(1590) - 70, rz(1590) + 20), last=1)
    # mufflers
    for k, _ in s.BOTH:
        x = k * MUFFLER
        foot = a_((x, 1130.0, rz(1130) - 172))
        part('Mesh02__mufflers', 'Muffler', turned([(0, 0), (96, 0), (142, 44), (142, 640), (128, 668), (70, 680), (70, 712), (56, 712), (56, 690), (0, 690)], foot, UP, 18))
        part('Mesh02__covers', 'Paint', turned([(0, -96), (120, -96), (186, -30), (192, 150), (178, 212), (150, 218), (0, 218)], foot, UP, 18), last=2)
        if early:
            r, t = 212.0, 7.0
            arc = np.linspace(-90, 90, lod(13, 7, 5, 4))
            out = [(-r, 160)] + [(r * np.sin(np.radians(q)), -r * np.cos(np.radians(q))) for q in arc] + [(r, 160)]
            inn = [(r - t, 160)] + [((r - t) * np.sin(np.radians(q)), -(r - t) * np.cos(np.radians(q))) for q in arc[::-1]] + [(-r + t, 160)]
            part('Mesh02__shields', 'Paint', solid(out + inn, -70, 730, 'flat') + ' | rot(0,-9,0) | move%s' % s.pt(foot))
        else:
            top = foot + UP * 690
            part('Mesh02__pipes', 'Muffler', rod([top, top + (0, 70, -10), top + (0, 125, -48), top + (0, 160, -120)], 58, 10), last=2)
            part('Mesh02__pipemouths', 'Dark', turned([(0, -4), (46, -4), (46, 3), (0, 3)], top + (0, 160, -120), (0, 0.41, -0.91), 10), last=1)
    if early:                                                               # air filters and their hoses, for the dust of Africa
        for k, _ in s.BOTH:
            for x, d in ((1408, 0), (1098, 0)):
                part('telo__filters', 'Paint', turned([(0, -10), (70, -10), (146, 60), (146, 372), (120, 408), (0, 414)], (k * x, 1420, rz(1600) - 178), (0, 1, 0), 16))
            part('telo__filterplates', 'Paint', box(*sorted((k * 930, k * 1560)), 1480, 1500, rz(1490) - 150, rz(1490) + 20), box(*sorted((k * 930, k * 1560)), 1720, 1740, rz(1730) - 110, rz(1730) + 20), last=1)
            for A, B_, C_ in ((1098, 520, 300), (1408, 640, 440)):
                part('telo__hoses', 'Canvas', rod([(k * A, 1826, rz(1600) - 178), (k * A, 1915, rz(1600) - 150), (k * (A - 50), 1945, -3680), (k * (A * 0.6 + B_ * 0.4), 1945, -3330), (k * B_, 1925, -2900), (k * C_, 1862, -2560)][::1 if L < 2 else 5],
                                                  62, 10), last=2)
            part('telo__nozzles', 'Paint', solid([(k * 230, -2620), (k * 520, -2620), (k * 440, -2420), (k * 270, -2420)], D + 8, D + 100, 'flat'), last=2)


def turret(s, L, part, early):
    box, rod, turned, solid = s.box, s.rod, s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    A, LOW, TOP = s.AXIS, s.LOW, s.TOP
    G = s.GUN
    outline = [(x, z + A) for x, z in s.plan(n=lod(28, 16, 10, 8))]
    sideways = [(A - 1200, LOW), (A + 1376, LOW), (A + 1420, 2100), (A + 1325, 2478), (A + 390, TOP), (A - 1200, TOP)]
    part('vez__walls', 'Paint', solid(outline, LOW, TOP + 40, 'flat') + ' | intersect(%s)' % solid(sideways, -1300, 1300, 'side'))
    part('vez__ring', 'Paint', turned([(0, -4), (985, -4), (985, 90), (0, 90)], (0, s.ROOF, A), (0, 1, 0), 32), last=2)
    # ---- the bin behind it
    back = [(1468 * np.sin(np.radians(q)), A + 1468 * np.cos(np.radians(q))) for q in np.linspace(154, 206, lod(9, 5, 3, 2))]
    P = [(560, A - 880)] + back + [(-560, A - 880)]
    part('vez__bin', 'Paint', solid(P, LOW + 14, 2516, 'flat'))
    lid = lambda k: [(k * 24, A - 1090), (k * 556, A - 930), (k * 640, A - 1320), (k * 330, A - 1430), (k * 24, A - 1474)]      # noqa: E731
    part('vez__binlids', 'Paint', *[solid(lid(k), 2512, 2526, 'flat') for k, _ in s.BOTH], last=2)
    part('vez__binfittings', 'Paint', *[box(k * x - 30, k * x + 30, 2440, 2532, A - z - 14, A - z + 6) for k, _ in s.BOTH for x, z in ((180, 1462), (470, 1396))], last=0)

    # ---- the roof: the loader's hatch, a fan, hoods, eyes to lift it by
    x, z = LOADER[0], A + LOADER[1]
    r = lod(3, 2, 1, 1)
    oblong = lambda a, b, rr: s.c.rounded([(x - a, z - b), (x + a, z - b), (x + a, z + b), (x - a, z + b)], rr, r)      # noqa: E731
    part('vez__coaming', 'Paint', solid(oblong(312, 236, 90), TOP - 4, TOP + 16, 'flat'), last=2)
    part('vez__lid', 'Paint', solid(oblong(272, 196, 70), TOP + 10, TOP + 34, 'flat'), last=2)
    part('vez__lidfittings', 'Paint', *[box(x + d - 26, x + d + 26, TOP + 20, TOP + 56, z + 120, z + 256) for d in (-110, 110)],
         rod([(x - 80, TOP + 30, z - 90), (x - 74, TOP + 66, z - 90), (x + 74, TOP + 66, z - 90), (x + 80, TOP + 30, z - 90)], 10, 6), last=0)
    fan = (523, A - 680) if early else (40, A + 120)
    part('vez__fan', 'Paint', turned([(0, -4), (165, -4), (165, 24), (140, 30), (140, 44), (178, 48), (178, 68), (0, 74)], (fan[0], TOP, fan[1]), (0, 1, 0), 18), last=2)
    if not early:
        part('vez__scope', 'Paint', solid([(A + 330, TOP - 6), (A + 500, TOP - 14), (A + 500, TOP + 42), (A + 470, TOP + 62), (A + 330, TOP + 62)], 440, 610, 'side'), last=2)
        part('vez__scopeglass', 'Dark', box(470, 580, TOP + 10, TOP + 38, A + 480, A + 503), last=1)
    part('vez__eyes', 'Paint', *[turned([(0, 0), (30, 0), (30, 66), (42, 72), (42, 92), (0, 96)], (q[0], q[1], q[2]), (n_[0], 0, n_[2]), 8) for q, n_ in (
        (s.side_wall(940) + (0, 2440, 0), s.SIDEWAY), ((s.side_wall(940) + (0, 2440, 0)) * (-1, 1, 1), s.SIDEWAY * (-1, 1, 1)), ((0, 2440, A - s.R), a_((0, 0, -1.0))))] if L == 0 else [], last=0)

    # ---- the walls: trunnions, vision ports, the escape hatch, a pistol port
    for k, _ in s.BOTH:
        n = s.SIDEWAY * (k, 1, 1)
        at = lambda ahead, y: (s.side_wall(ahead) + (0, y, 0)) * (k, 1, 1)                    # noqa: E731,B023
        part('vez__trunnions', 'Paint', turned([(0, -14), (98, -14), (98, 10), (62, 46), (52, 74), (0, 78)], at(1268, G[1]), n, 16), last=2)
        part('vez__ports', 'Paint', turned([(0, -10), (78, -10), (78, 26), (66, 38), (0, 38)], at(850, 2205), n, 14), last=2)
        part('vez__portslits', 'Dark', turned([(0, 36), (14, 36), (14, 41), (0, 41)], at(850, 2205), n, 6), last=0)
        if early:                                                           # smoke dischargers: three tubes on a bracket
            o = at(760, 2420)
            side = a_((n[2], 0, -n[0])) * k                                 # ahead along the wall
            part('vez__smokearms', 'Paint', solid([(o[0], o[2] - 70), (o[0] + n[0] * 190, o[2] + n[2] * 190 - 30), (o[0] + n[0] * 190, o[2] + n[2] * 190 + 30), (o[0], o[2] + 70)], 2412, 2424, 'flat'), last=1)
            tubes, mouths = [], []
            for i, lean in enumerate((-0.42, 0.0, 0.42)):
                p = o + n * (150 + 26 * i) + side * (-104 + 104 * i) + (0, -24, 0)
                to = n * (0.62 + 0.1 * i) + a_((0, 0.74, 0)) + side * lean
                tubes.append(turned([(0, -20), (38, -20), (46, 0), (46, 150), (39, 150), (39, 60), (0, 60)], p, to, 10))
                mouths.append(turned([(0, 90), (39, 90), (39, 94), (0, 94)], p, to, 10))
            part('vez__smoketubes', 'Paint', *tubes, last=1)
            part('vez__smokemouths', 'Dark', *mouths, last=1)
    x, z, n = s.wall(133)
    part('vez__escape', 'Paint', turned([(0, -30), (252, -30), (252, 14), (242, 22), (0, 22)], (x, 2200, z), n, 28), last=2)
    part('vez__escapehinge', 'Paint', 'box(70,150,130) | rot(0,0,%.2f) | move%s' % (np.degrees(np.arctan2(-n[0], n[2])), s.pt((x + n[0] * 14, 1956, z + n[2] * 14))), last=1)
    if early:
        x, z, n = s.wall(-133)
        part('vez__pistol', 'Paint', turned([(0, -20), (132, -20), (132, 24), (120, 32), (62, 34), (56, 52), (0, 52)], (x, 2200, z), n, 20), last=2)
    else:                                                                   # spare links on the walls
        links, hooks = [], []
        for k, _ in s.BOTH:
            for q in (76, 84, 92, 100, 108) if k < 0 else (78, 86, 94, 102):
                x, z, n = s.wall(k * q)
                turn = ' | rot(0,0,%.2f) | move' % np.degrees(np.arctan2(-n[0], n[2]))
                put = lambda d, w, h, off, y, a=0.0: 'box(%s,%s,%s) | move(0,%s,0)%s%s' % (s.f(d), s.f(w), s.f(h), s.f(a), turn, s.pt((x + n[0] * off, y, z + n[2] * off)))      # noqa: E731,B023
                links += [put(44, 116, 636, 32, 2205), put(40, 32, 650, 66, 2205, -30)]
                if L == 0:
                    hooks += [put(66, 60, 26, 38, y) for y in (1884, 2536)]
        part('vez__links', 'Track', *links, last=2)
        part('vez__linkhooks', 'Paint', *hooks, last=0)

    # ---- the commander's cupola
    at = (CUPOLA[0], TOP, A + CUPOLA[1])
    if early:
        part('Cylinder05__drum', 'Paint', turned([(0, -10), (436, -10), (436, 148), (424, 156), (424, 262), (412, 282), (384, 282), (374, 262), (0, 262)], at, (0, 1, 0), 32))
        part('Cylinder05__lid', 'Paint', turned([(0, 250), (300, 250), (300, 276), (286, 286), (0, 286)], at, (0, 1, 0), 24), last=2)
        part('Cylinder05__arm', 'Paint', box(at[0] + 40, at[0] + 90, TOP + 280, TOP + 322, at[2] - 60, at[2] + 350), box(at[0] + 14, at[0] + 116, TOP + 262, TOP + 330, at[2] + 330, at[2] + 392), last=1)
        part('Cylinder05__slits', 'Dark', *['box(8,190,20) | move(433,0,%s) | rot(0,0,%d) | move%s' % (s.f(TOP + 96), q, s.pt((at[0], 0, at[2]))) for q in (0, 72, 144, 216, 288)], last=1)
    else:
        part('Cylinder05__drum', 'Paint', turned([(0, -10), (446, -10), (446, 34), (410, 96), (352, 132), (338, 176), (300, 192), (0, 192)], at, (0, 1, 0), 32))
        part('Cylinder05__lid', 'Paint', turned([(0, 186), (262, 186), (262, 204), (246, 214), (0, 216)], at, (0, 1, 0), 24), last=2)
        hood = lambda q, d, w, h, r_, y: 'box(%s,%s,%s) | move(%s,0,%s) | rot(0,0,%.1f) | move%s' % (*(s.f(v) for v in (d, w, h, r_, TOP + y)), q, s.pt((at[0], 0, at[2])))      # noqa: E731
        turns = [i * 360 / 7 for i in range(7)]
        part('Cylinder05__hoods', 'Paint', *[hood(q, 116, 176, 78, 376, 116) for q in turns], last=1)
        part('Cylinder05__glasses', 'Dark', *[hood(q, 6, 126, 36, 433, 120) for q in turns], last=1)
        part('Cylinder05__rail', 'Steel', 'torus(330,9,segs=%d,rings=6) | move%s' % (lod(28, 14, 8, 8), s.pt((at[0], TOP + 232, at[2]))), last=0)

    # ================= the gun
    to = (0, 0, 1)
    part('Barr01__plate', 'Paint', solid([(G[2] + p, G[1] + q) for p, q in ((95, -262), (192, -262), (230, -222), (230, 222), (192, 262), (95, 262))], -705, 705, 'side'))
    n = lod(24, 16, 10, 8)
    ring = lambda a, b, e: ['(%s,%s)' % (s.f(a * np.sign(np.cos(t)) * abs(np.cos(t)) ** e), s.f(b * np.sign(np.sin(t)) * abs(np.sin(t)) ** e)) for t in np.arange(n) * 2 * np.pi / n]      # noqa: E731
    loft = ','.join('(%s,[%s])' % (s.f(h), ','.join(ring(a, b, e))) for h, a, b, e in ((222, 430, 236, 0.45), (250, 418, 232, 0.5), (300, 285, 226, 0.8), (332, 222, 222, 1.0)))
    part('Barr01__boss', 'Paint', 'loft([%s]) | rot(90,0,90) | move%s' % (loft, s.pt(G)))
    part('Barr01__collars', 'Paint', turned([(0, 320), (222, 320), (210, 338), (206, 392), (182, 398), (180, 440), (160, 446), (158, 492), (0, 492)], G, to, 24))
    eyes = ((-438, 34), (-372, 30), (440, 34)) if early else ((-405, 34), (440, 34))
    part('Barr01__eyes', 'Paint', *[turned([(0, 0), (r_ + 14, 0), (r_ + 14, 12), (r_ + 4, 18), (0, 18)], (x, G[1] + 6, G[2] + 226), to, 12) for x, r_ in eyes], last=1)
    part('Barr01__holes', 'Dark', *[turned([(0, 14), (r_ - 8, 14), (r_ - 8, 20), (0, 20)], (x, G[1] + 6, G[2] + 226), to, 10) for x, r_ in eyes], last=2)
    part('Barr01__coax', 'Steel', turned([(0, 10), (13, 10), (13, 80), (0, 80)], (440, G[1] + 6, G[2] + 226), to, 8), last=1)
    B = 'BARREL02_00'
    part(B + '__tube', 'Paint', turned([(0, 300), (142, 300), (142, 1196), (130, 1222), (107, 1228), (105, 1986), (82, 2016), (71, 3604), (0, 3604)], G, to, 24))
    brake = [(0, 3590), (77, 3590), (77, 3640), (86, 3692), (148, 3812), (150, 3852), (128, 3876), (132, 4084), (114, 4120), (52, 4120), (52, 3990), (0, 3990)]
    windows = ' | cut(%s)' % box(-300, 300, G[1] - 58, G[1] + 58, G[2] + 3892, G[2] + 4046)
    windows += ' | cut(%s)' % solid([(G[2] + p, G[1] + q) for p, q in ((3724, -40), (3806, -66), (3806, 66), (3724, 40))], -300, 300, 'side')
    part(B + '__brake', 'Paint', turned(brake, G, to, 24) + (windows if L < 2 else ''))
    if L >= 2:
        part(B + '__brakeholes', 'Dark', *[box(-lod(0, 0, 124, 124), lod(0, 0, 124, 124), G[1] - 50, G[1] + 50, G[2] + a, G[2] + b) for a, b in ((3892, 4046),)], last=2)
    if L == 0:
        part(B + '__rings', 'Paint', turned([(0, 3560), (80, 3560), (80, 3588), (0, 3588)], G, to, 24), last=0)
    # the machine gun beside the driver
    G = s.MG
    part('BARREL01_00__sleeve', 'Steel', turned([(0, 70), (25, 70), (25, 205), (18, 214), (18, 396), (24, 402), (24, 432), (9, 432), (9, 415), (0, 415)], G, to, 12))


def gear(s, L, part, early):
    """The wheels, each about its axle; X from the tank's middle, for the right hand side."""
    turned, solid = s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    W = s.WHEEL
    few = lod(16, 10, 8, 8)
    n0, n1 = lod(24, 14, 12, 10), lod(18, 12, 10, 8)      # sides of the outer wheels, of those half hidden

    def tyre(x, w, sides, at=O, to=X):
        edge = [(W - 7, x + w)] if L == 0 else []
        return turned([(372, x), (W, x), (W, x + w - 7 * len(edge))] + edge + [(372, x + w)], at, to, 16, sides)

    def dish(x, sides, at=O, to=X, fine=False):
        """The pressed disc of a wheel whose tyre ends at x: hollow outwards, with a hub."""
        if fine:
            P = [(0, x - 116), (300, x - 100), (375, x - 80), (375, x - 3), (362, x - 3), (348, x - 16), (188, x - 66), (176, x - 58), (84, x - 58), (78, x - 104), (0, x - 104)]
        elif L < 2:
            P = [(0, x - 110), (375, x - 90), (375, x - 3), (350, x - 14), (182, x - 62), (0, x - 60)]
        else:
            P = [(0, x - 100), (375, x - 90), (375, x - 4), (0, x - 52)]
        return turned(P, at, to, 16, sides)
    plain = lambda x, w, at=O, to=X: turned([(0, x + 20), (374, x + 8), (374, x + w - 8), (0, x + w - 20)], at, to, 16, few)       # noqa: E731
    part('WHO__tyres', 'Rubber', tyre(1661, 84, n0))
    part('WHO__dish', 'Wheel', dish(1745, n0, fine=L == 0))
    part('WHO__middle', 'Rubber', turned([(372, 1225), (W, 1229), (W, 1412), (372, 1416)] if L == 0 else [(0, 1229), (W, 1229), (W, 1412), (0, 1412)], O, X, 16, few))
    part('WHO__inner', 'Wheel', plain(1225, 191), turned([(0, 1390), (86, 1390), (86, 1650), (0, 1650)], O, X, 12, 10), last=0)
    part('WHI__tyres', 'Rubber', tyre(1452, 93, n1))
    part('WHI__dish', 'Wheel', dish(1545, n1))
    part('WHI__middle', 'Rubber', turned([(372, 1096), (W, 1100), (W, 1187), (372, 1191)], O, X, 16, few), last=0)
    part('WHI__inner', 'Wheel', plain(1096, 95), last=0)
    y, z = s.LAST
    for k, _ in s.BOTH:                                                     # the eighth pair
        at, to = (0, y, z), (k, 0, 0)
        part('telo__lasttyres', 'Rubber', tyre(1452, 93, lod(16, 10, 8, 8), at, to), last=1)
        part('telo__lastwheel', 'Rubber', turned([(0, 1452), (W, 1452), (W, 1545), (0, 1545)], at, to, 16, 8), first=2)
        part('telo__lastdish', 'Wheel', dish(1545, lod(16, 10, 8, 8), at, to), last=1)

    # ---- the sprocket: two rings of 20 teeth; ten spokes
    r0, r1 = 378.0, s.SPROCKET
    teeth = lambda *q: [(r * np.sin(np.radians(i * 18 + d)), r * np.cos(np.radians(i * 18 + d))) for i in range(20) for r, d in q]       # noqa: E731
    tooth, plain_ = teeth((r0, -6.6), (r1, -2.2), (r1, 2.2), (r0, 6.6)), teeth((r0, -8), (r1, 0))
    if L == 0:
        part('SPR__rings', 'Wheel', solid(tooth, 1500, 1530, 'side', [s.circle(0, 0, 326, 30)]), solid(plain_, 1135, 1165, 'side'))
    else:
        part('SPR__rings', 'Wheel', solid(plain_ if L == 1 else s.circle(0, 0, 428, lod(0, 0, 14, 10)), 1500, 1530, 'side'))
    wheel = s.circle(0, 0, 330, lod(30, 20, 10, 10))
    if L == 0:
        holes = []
        for i in range(10):
            t = [np.radians(i * 36 + d) for d in (-13.0, 13.0, 9.0, -9.0)]
            holes.append([(r * np.sin(q), r * np.cos(q)) for r, q in zip((300, 300, 196, 196), t)])
        part('SPR__spokes', 'Wheel', solid(wheel, 1506, 1524, 'side', holes))
    else:
        part('SPR__spokes', 'Wheel', solid(wheel, 1506, 1524, 'side'))
    part('SPR__hub', 'Wheel', turned([(0, 1490), (176, 1490), (176, 1538), (150, 1546), (128, 1590), (66, 1606), (0, 1608)], O, X, 18))
    part('SPR__drum', 'Wheel', turned([(0, 1160), (318, 1160), (318, 1180), (210, 1200), (210, 1480), (0, 1480)], O, X, 16, few), last=1)
    # ---- the idler
    r = s.IDLER
    part('IDL__disc', 'Wheel', turned([(0, 1556), (r, 1556), (r, 1622), (r - 9, 1630), (r - 22, 1626), (216, 1598), (140, 1590), (128, 1616), (70, 1630), (0, 1632)] if L == 0 else
                                      [(0, 1556), (r, 1556), (r, 1626), (180, 1594), (0, 1632)], O, X, 16, lod(24, 14, 10, 8)))
    part('IDL__drum', 'Wheel', turned([(0, 1240), (r, 1240), (r, 1392), (0, 1392)], O, X, 16, few), last=1)
