"""The list of parts of the Tiger (tools/tiger_source.py has its measures and explains the axes; X right, Y up, Z ahead, mm).

Every function gets the kind of tank: `early` is that of Tunisia, `winter` the one with spare links across its nose. No two faces that look the same way may lie in one plane: what overlaps stands at
least 3 mm out, or it flickers in the game.
"""
import numpy as np

from panther_parts import block, bow, loop, ringed, tube
from panzer3j_parts import cone, nut
from panzer4g_source import hull_of

a_ = np.array
Y = (0, 1, 0)
LOADER = (600.0, -95.0)                                  # the loader's hatch: X, Z from the turret's axis
CUPOLA = (-516.0, -374.0)
DRIVER = -522.0
MUFFLER = 380.0
UP = a_((0.0, np.cos(np.radians(9)), -np.sin(np.radians(9))))       # up along the rear plate
SKIRTS = {1: (('blatnik02', 320, 1610), ('blatnik01', -1000, 312), ('blatnik08', -2310, -1008), ('blatnik03', -3610, -2318)),
          -1: (('blatnik07', 320, 1610), ('blatnik06', -1000, 312), ('blatnik05', -2310, -1008), ('blatnik04', -3610, -2318))}
GRIDS = ((-2740.0, -1950.0), (-3640.0, -3210.0))         # the engine deck's gratings, along
GRID_X = 548.0, 1478.0
TOP_EDGE = 1826.0                                        # the side plates' upper edge: the tow ropes lie on it
ROPE = 1527.0, TOP_EDGE + 25                             # X, Y of the tow ropes
CLAMPS = (1130.0, 430.0, -330.0, -1080.0, -1820.0, -2560.0, -3180.0)
# The thin rope for changing a track, on the left side: Z, Y
THIN = ((1330, 1610), (1420, 1668), (1330, 1716), (900, 1700), (200, 1716), (-600, 1702), (-1400, 1718), (-2200, 1700), (-2900, 1712), (-3080, 1672), (-2900, 1628), (-2200, 1642), (-1400, 1626), (-600, 1644),
        (200, 1628), (900, 1642), (1210, 1624))
THIN_HOOKS = (1000.0, 200.0, -600.0, -1400.0, -2200.0, -2850.0)


def on(s, T, key='y'):
    """For the plate T: the place at x and y (or z) so far over it; the same as outline of the plate; the way out."""
    out = T.at(0, 0, 1) - T.at(0, 0, 0)
    return (lambda x, q, w=0.0: T.on(**{'x': x, key: q}) + out * w), (lambda *P: [T.uv(T.on(**{'x': x, key: q})) for x, q in P]), out


def bevelled(P, w0, w1, slope, x0, x1, q0, q1):
    """A box on a plate (P is `on`'s first): its outer face is smaller by `slope` all round, or by four numbers: at x0, x1, q0, q1."""
    d = (slope,) * 4 if np.isscalar(slope) else slope
    return hull_of([P(x, q, w0) for x in (x0, x1) for q in (q0, q1)] + [P(x, q, w1) for x in (x0 + d[0], x1 - d[1]) for q in (q0 + d[2], q1 - d[3])])


def link(s, L, T, u, v, up=False, size=0.9):
    """One link of a spare track on the plate T, the side with its guide horns outwards. (u, v) is its middle; it is long along u, or along v when `up`."""
    turn = (lambda a, b: (u + a * size, v + b * size)) if not up else (lambda a, b: (u + b * size, v + a * size))
    lod = lambda *q: q[L]                                                   # noqa: E731
    H, w0, w1 = 362.0, 6, 40
    if L < 2:                                                               # the hinge: every second knuckle belongs to the next link
        edge = [-362, -302, -240, -176, -112, -36, 36, 112, 176, 240, 302, 362] if L == 0 else [-362, -176, 176, 362]
        q = []
        for i in range(len(edge) - 1):
            h = -70 if i % 2 == 0 else -46
            q += [(edge[i], h), (edge[i + 1], h)]
        for i in range(len(edge) - 2, -1, -1):
            h = 68 if i % 2 else 44
            q += [(edge[i + 1], h), (edge[i], h)]
        out = [T.solid([turn(*p) for p in q], w0, w1)]
    else:
        out = [T.solid([turn(a * H, b * 66) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], w0, w1)]
    for e in (-215, 10):                                                    # the horns, hollow on the side of the sprocket
        foot, tip = ((-19, 19, -40, 38), (-11, 11, -16, 26))
        out.append(hull_of([T.at(*turn(e + a, b), w) for (x0, x1, y0, y1), w in ((foot, 30), ((-17, 17, -34, 36), 84), (tip, 116))[::1 if L < 2 else 2] for a in (x0, x1) for b in (y0, y1)]))
    if L == 0:                                                              # ribs between its pockets, the pin's head
        out += [T.solid([turn(a, b) for a, b in ((x - 9, -40), (x + 9, -40), (x + 9, 40), (x - 9, 40))], 38, 51) for x in (-330, -118, 112, 212, 330)]
        out.append(T.solid([turn(a, b) for a, b in ((-352, -8), (352, -8), (352, 6), (-352, 6))], 38, 47))
        out.append(s.rod([T.at(*turn(x, -58), 22) for x in (354, 382)], 15, 6))
    return out


def clamp(s, T, u, v, r, lift, along='u'):
    """A clip of flat iron over a bar on the plate T, on a foot."""
    A, B = (T.at(0, 1) - T.at(0, 0), T.at(1, 0) - T.at(0, 0)) if along == 'u' else (T.at(1, 0) - T.at(0, 0), T.at(0, 1) - T.at(0, 0))
    out = T.at(0, 0, 1) - T.at(0, 0, 0)
    o = T.at(u, v)
    ring = s.rod([o + out * lift + A * (r + 5) * np.cos(t) + out * (r + 5) * np.sin(t) for t in np.linspace(-0.5, np.pi + 0.5, 8)], 6, 5)
    return [ring, hull_of([o + A * a * (r + 24) + B * b * 14 + out * h for a in (-1, 1) for b in (-1, 1) for h in (-3, max(5, lift - r - 2))])]


def hull(s, L, part, kind):
    """The armour, one closed cross-section: the roof and the floor over the tracks end inside the side plates, these inside the front and the rear plate."""
    box, rod, turned, solid = s.box, s.rod, s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    W, B, D = s.WIDE, s.TUB, s.ROOF
    fz, rz = s.front_z, s.rear_z
    E = TOP_EDGE

    core = solid([(fz(1347) - 50, 1347), (fz(D) - 50, D), (rz(D) + 40, D), (rz(1347) + 40, 1347)], -W + 60, W - 60, 'side')
    if L < 2:                                                               # what the engine breathes through lies in wells in the deck
        for z0, z1 in GRIDS:
            for k in (1, -1):
                core += ' | cut(%s)' % box(*sorted((k * (GRID_X[0] + 34), k * (GRID_X[1] - 34))), D - 84, D + 60, z0 + 34, z1 - 34)
    part('telo__upper', 'Paint', core)
    part('telo__sides', 'Paint', *[solid([(fz(1341) - 60, 1341), (fz(E) - 60, E), (rz(E) + 40, E), (rz(1341) + 40, 1341)], *sorted((k * (W - 80), k * (W - 3))), 'side') for k, _ in s.BOTH])
    # the front plate and its ends, which are let into the sides by a tooth
    mid = W - 62
    # (its back has a small step at the roof: what is below it goes where the driver looks out, what is above it can be seen)
    part('telo__frontplate', 'Paint', solid([(fz(1336), 1336), (fz(1855), 1855), (fz(1855) - 103, 1855), (fz(1797) - 103, 1797), (fz(1797) - 100, 1797), (fz(1336) - 100, 1336)], -mid, mid, 'side'),
         *[solid([(fz(1336), 1336), (fz(1855), 1855), (fz(1855) - 100, 1855), *([(fz(y) - d, y) for y, d in ((1690, 100), (1690, 158), (1515, 158), (1515, 100))] if L < 2 else []), (fz(1336) - 100, 1336)],
                 *sorted((k * mid, k * W)), 'side') for k, _ in s.BOTH])
    P, U, out = on(s, s.REAR)
    H = 1836.0
    part('telo__rearplate', 'Paint', s.REAR.solid(U((-mid, H), (mid, H), (mid, 1336), (B + 6, 1336), (B + 6, 1180), (B - 30, 664), (-B + 30, 664), (-B - 6, 1180), (-B - 6, 1336), (-mid, 1336)), -80, 0),
         *[solid([(rz(1336), 1336), (rz(H), H), (rz(H) + 80, H), *([(rz(y) + d, y) for y, d in ((1690, 80), (1690, 140), (1515, 140), (1515, 80))] if L < 2 else []), (rz(1336) + 80, 1336)],
                 *sorted((k * mid, k * W)), 'side') for k, _ in s.BOTH])
    part('telo__tub', 'Paint', solid([s.TIP, s.CHIN, s.BELLY, s.HEEL, (s.TAIL[0] + 30, s.TAIL[1]), (rz(1352) + 60, 1352), (1640, 1352), s.FOOT], -B, B, 'side'))
    # the side plates' ends beside the nose and behind, with an eye for a shackle
    ears = ([(1900, 1262), (2330, 1296), (2520, 1262), (2572, 1190), (2600, 1040), (2596, 940), (2560, 892), (2470, 850), (2330, 652), (2180, 604), (1900, 520)],
            [(-3470, 1180), (-3690, 1130), (-3738, 1066), (-3744, 960), (-3710, 890), (-3640, 730), (-3470, 632)])
    part('telo__cheeks', 'Paint', *[solid(q if L < 3 else q[::2], *sorted((k * (B - 62), k * (B + 8))), 'side') for k, _ in s.BOTH for q in ears])
    part('telo__drives', 'Paint', *[turned([(0, 940), (300, 940), (326, 975), (326, 1008), (306, 1022), (240, 1036), (200, 1040), (0, 1052)], (0, 854, 1962), (k, 0, 0), 26) for k, _ in s.BOTH], last=2)
    if L == 0:
        part('telo__drivebolts', 'Paint', *[nut(s, (k * 1018, 854 + 288 * np.cos(t), 1962 + 288 * np.sin(t)), (k, 0, 0), 15, 14) for k, _ in s.BOTH for t in np.arange(20) * np.pi / 10 + 0.1])

    # ---- the wheels' arms on their torsion bars, what they strike against
    arms, bumps = [], []
    for k, _ in s.BOTH:
        for i, z in enumerate((960, 391, -176, -745, -1313, -1881, -2451, -3021)):
            y = 452 if i < 7 else s.EIGHTH[0]
            zb = z + k * 330                                                # (they trail on the right side, on the left they point ahead)
            if L == 0:
                t = np.linspace(-np.pi / 2, np.pi / 2, 5)
                a = np.arctan2(620 - y, zb - z)
                arms.append(solid([(c_ + r * np.cos(q + h), yy + r * np.sin(q + h)) for c_, yy, r, h in ((zb, 620, 84, a), (z, y, 62, a + np.pi)) for q in t], *sorted((k * (B + 34), k * (B + 84))), 'side'))
                arms.append(turned([(0, 930), (112, 930), (112, B + 34), (92, B + 46), (0, B + 46)], (0, 620, zb), (k, 0, 0), 16))
            if i in (0, 1, 6, 7) and L < 2:
                w = z + (120 if i < 4 else -120)
                bumps.append(hull_of([(k * (B + x), yy, w + e * h) for x, yy, h in ((-4, 1130, 66), (84, 1090, 50), (100, 1010, 50), (-4, 970, 66)) for e in (-1, 1)]))
    part('telo__arms', 'Paint', *arms, last=0)
    part('telo__bumps', 'Paint', *bumps, last=1)
    y, z = s.EIGHTH                                                         # the eighth pair of wheels
    for k, _ in s.BOTH:
        at, to = (0, y, z), (k, 0, 0)
        part('telo__lasttyres', 'Rubber', tyre(s, L, 1452, 93, lod(30, 14, 8, 8), at, to), last=1)
        part('telo__lastwheel', 'Rubber', turned([(0, 1452), (s.WHEEL, 1452), (s.WHEEL, 1545), (0, 1545)], at, to, 16, 8), first=2)
        part('telo__lastdish', 'Wheel', *dish(s, L, 1545, lod(30, 14, 8, 8), kind, at, to), last=1)

    if L == 0:                                                              # welds
        w = []
        for k, _ in s.BOTH:
            x = k * (W - 1)
            w.append(rod([(x, y_, fz(y_) - d) for y_, d in ((1346, 101), (1514, 101), (1514, 159), (1691, 159), (1691, 101), (E - 4, 101))], 7, 5))
            w.append(rod([(x, y_, rz(y_) + d) for y_, d in ((1346, 81), (1514, 81), (1514, 141), (1691, 141), (1691, 81), (E - 4, 81))], 7, 5))
            w.append(rod([(k * (W - 81), D + 1, z_) for z_ in (fz(D) - 102, -900, rz(D) + 84)], 8, 5))
            w.append(rod([(k * (B + 5), 1300, 1720), (k * (B + 5), s.TIP[1] - 4, s.TIP[0] - 30)], 8, 5))
        w += [rod([(-W + 84, D + 1, fz(D) - 101), (W - 84, D + 1, fz(D) - 101)], 9, 5), rod([(-B, s.FOOT[1] + 2, s.FOOT[0] + 2), (B, s.FOOT[1] + 2, s.FOOT[0] + 2)], 10, 5),
              rod([(-B + 64, s.TIP[1] - 3, s.TIP[0] - 3), (B - 64, s.TIP[1] - 3, s.TIP[0] - 3)], 10, 5), rod([(-B + 64, s.CHIN[1] + 1, s.CHIN[0]), (B - 64, s.CHIN[1] + 1, s.CHIN[0])], 9, 5)]
        part('telo__welds', 'Paint', *w)

    # ---- the skirts: each a sheet screwed on under a strip, bent outwards, its lower edge folded in, ends stiffened
    for k, _ in s.BOTH:
        for i, (name, z0, z1) in enumerate(SKIRTS[k]):
            low = 1262 if i == 0 else 1220
            q = [(1571, 1412), (1571, 1372), (1846, low + 2), (1846, low - 24), (1838, low - 24), (1838, low - 32), (1857, low - 32), (1857, low + 6), (1580, 1379), (1580, 1412)] if L == 0 else \
                [(1571, 1410), (1571, 1370), (1849, low), (1849, low - 26), (1857, low - 26), (1857, low + 6), (1580, 1379), (1580, 1410)]
            part(name + '__skirt', 'Paint', solid([(k * x, y_) for x, y_ in q], z0, z1, 'end'))
            slope = lambda x: 1379 - (x - 1580) * (1379 - low - 6) / 277     # noqa: E731,B023
            if L < 2:
                part(name + '__skirtribs', 'Paint', *[hull_of([(k * x, slope(x) + h, z) for x in (1584, 1852) for h in (-3, 9) for z in (e, e + 26)]) for e in (z0 + 10, z1 - 36)])
            if L == 0:
                at = np.linspace(z0 + 90, z1 - 90, 5)
                part(name + '__skirtbolts', 'Paint', *[nut(s, (k * 1578, 1396, z), (k, 0, 0), 13, 13) for z in at],
                     *[nut(s, (k * x, slope(x) + 7, z0 + 23), (k * 0.44, 0.9, 0), 9, 7) for x in (1640, 1790)])
        x = k * (W - 5)
        if L < 2:                                                           # the strip the skirts hang on
            part('telo__skirtrail', 'Paint', solid([(fz(1420) - 180, 1366), (fz(1420) - 180, 1424), (rz(1420) + 120, 1424), (rz(1420) + 120, 1366)], *sorted((x, k * (W + 3))), 'side'))


def tyre(s, L, x, w, sides, at=(0.0, 0.0, 0.0), to=(1, 0, 0)):
    R = s.WHEEL
    if L == 0:
        return s.turned([(371, x + 5), (R - 12, x), (R - 3, x + 4), (R, x + 13), (R, x + w - 13), (R - 3, x + w - 4), (R - 12, x + w), (371, x + w - 5)], at, to, 16, sides)
    return s.turned([(371, x), (R, x), (R, x + w), (371, x + w)], at, to, 16, sides)


def dish(s, L, x, sides, kind, at=(0.0, 0.0, 0.0), to=(1, 0, 0)):
    """The pressed disc of a wheel whose tyre ends at x: hollow outwards, with a hub on it: open on the early tank, with a cap on the later ones."""
    if L == 0:
        P = [(0, x - 112), (300, x - 98), (374, x - 82), (374, x - 6), (366, x - 1), (350, x - 1), (343, x - 9), (330, x - 15), (196, x - 63), (186, x - 66), (0, x - 66)]
    elif L == 1:
        P = [(0, x - 110), (374, x - 88), (374, x - 3), (348, x - 6), (186, x - 64), (0, x - 64)]
    else:
        return [s.turned([(0, x - 100), (374, x - 90), (374, x - 4), (0, x - 52)], at, to, 16, sides)]
    n = 24 if L == 0 else 12
    if kind == 'early':
        hub = [(56, x - 66), (178, x - 66), (178, x - 57), (170, x - 50), (92, x - 48), (86, x - 34), (66, x - 32), (56, x - 38)] if L == 0 else [(56, x - 66), (176, x - 66), (172, x - 50), (56, x - 36)]
        pit = [(0, x - 66), (58, x - 66), (58, x - (64 if L == 0 else 61)), (0, x - (64 if L == 0 else 61))]
        return [s.turned(P, at, to, 16, sides), s.turned(hub, at, to, 16, n), s.turned(pit, at, to, 16, n)]
    hub = [(0, x - 66), (180, x - 66), (180, x - 56), (172, x - 49), (104, x - 46), (98, x - 22), (86, x - 12), (40, x - 10), (34, x - 2), (0, x - 1)] if L == 0 else [(0, x - 66), (178, x - 66), (172, x - 49), (98, x - 42), (86, x - 12), (0, x - 8)]
    return [s.turned(P, at, to, 16, sides), s.turned(hub, at, to, 16, n)]


def front(s, L, part, kind):
    box, rod, turned, solid = s.box, s.rod, s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    early = kind == 'early'
    W, B, D, gy = s.WIDE, s.TUB, s.ROOF, s.glacis_y
    F, UF, ahead = on(s, s.FRONT)
    G, UG, up = on(s, s.GLACIS, 'z')
    side = lambda P, x0, x1: [solid(P, *sorted((k * x0, k * x1)), 'side') for k, _ in s.BOTH]      # noqa: E731

    # ---- the guards over the tracks' front: a fixed sheet, and one on hinges beside it that folds up
    over = [(1696, gy(1696) + 5), (2452, gy(2452) + 5), (2482, gy(2482) + 1), (2486, gy(2482) - 30), (2478, gy(2482) - 30), (2472, gy(2472) - 5), (1696, gy(1696) - 5)]
    part('telo__guards', 'Paint', *side(over, B + 10, 1566), *side([(1730, gy(1730) + 4), (2440, gy(2440) + 4), (2464, gy(2464)), (2464, gy(2464) - 24), (2457, gy(2457) - 24), (2452, gy(2452) - 5), (1730, gy(1730) - 5)], 1569, 1724))
    if L < 2:
        part('telo__guardribs', 'Paint', *[G_ for k, _ in s.BOTH for G_ in (hull_of([G(k * x, z, h) for x in (1000, 1540) for z in (1716, 1750) for h in (3, 13)]), hull_of([G(k * x, z, h) for x in (1574, 1716) for z in (1744, 1772) for h in (2, 11)]))])
    if L == 0:                                                              # their hinges, screws, handles
        hinges, screws = [], []
        for k, _ in s.BOTH:
            for z in (1830, 2060, 2290):
                hinges.append(rod([G(k * 1568, z - 46, 9), G(k * 1568, z + 46, 9)], 12, 8))
                for a in (-1, 1):
                    hinges.append(hull_of([G(k * (1568 + a * x), z + e, h) for x in (6, 58) for e in (-30, 30) for h in (2, 11)]))
                    screws += [nut(s, G(k * (1568 + a * 40), z + e, 10), up, 8, 6) for e in (-16, 16)]
            screws += [nut(s, G(k * x, 1733, 11), up, 11, 9) for x in np.linspace(1030, 1510, 5)] + [nut(s, G(k * (B + 34), z, 5), up, 11, 8) for z in (1830, 1990, 2150, 2310)]
        part('telo__hinges', 'Paint', *hinges)
        part('telo__guardscrews', 'Paint', *screws)

    # ---- the driver's visor: a block under it, two guides, the thick slide between them
    x = DRIVER
    b = lambda x0, x1, y0, y1, h, slope: bevelled(F, -6, h, slope, x + x0, x + x1, y0, y1)      # noqa: E731
    part('Box01__block', 'Paint', b(-300, 300, 1424, 1512, 96, (34, 34, 4, 26)), b(-214, 214, 1546, 1652, 74, (10, 10, 12, 30)), b(-300, -236, 1494, 1664, 62, (30, 6, 0, 26)), b(236, 300, 1494, 1664, 62, (6, 30, 0, 26)))
    part('Box01__slit', 'Dark', box(x - 238, x + 238, 1500, 1562, 1690, 1742))     # (its top is above the driver's eye: from below he does not see it)
    if L == 0:
        part('Box01__screws', 'Paint', *[cone(s, F(x + a * q, y, h), ahead, 15, 12, 8) for a in (-1, 1) for q, y, h in ((262, 1630, 58), (262, 1560, 60), (150, 1606, 74))],
             *[nut(s, F(x + a, 1712, 0), ahead, 17, 9) for a in (-32, 32)])
        part('Box01__rail', 'Paint', rod([F(x - 232, 1666, 14), F(x + 232, 1666, 14)], 10, 6))

    # ---- the ball with the machine gun: a hood with a mouth, lugs for its cover
    at = F(s.MG[0], s.MG[1])
    n = lod(32, 20, 12, 8)
    dome = [(0, -30), (206, -30), (206, 12), (198, 20), (182, 22), (178, 46), (164, 74), (138, 100), (100, 120), (54, 130), (0, 132)] if L == 0 else [(0, -30), (200, -30), (178, 40), (126, 106), (0, 132)]
    hood = turned(dome, at, ahead, n)
    if L < 2:                                                               # its mouth widens outwards
        z = at[2]
        hood += ' | cut(%s)' % hull_of([(at[0] + a * w, at[1] + e * h, zz) for a in (-1, 1) for e in (-1, 1) for zz, w, h in ((z + 24, 60, 42), (z + 260, 106, 86))])
    part('telo__ball', 'Paint', hood)
    part('telo__ballport', 'Dark', turned([(0, 30), (96, 30), (96, 43), (0, 43)] if L < 2 else [(0, 120), (60, 120), (60, 136), (0, 136)], at, ahead, 14))
    if L == 0:
        part('telo__balllugs', 'Paint', *[hull_of([F(at[0] + a * (190 + d), at[1] + e, h) for d in (0, 34) for e in (-14 + y, 14 + y) for h in (-3, 26)]) for a in (-1, 1) for y in (-70, 70)],
             *[rod([F(at[0] + a * 214, at[1] + y + e, 14) for e in (-22, 22)], 6, 6) for a in (-1, 1) for y in (-70, 70)])
    K = 'BARREL01_00'
    g = a_(s.MG, float)
    part(K + '__ball', 'Steel', 'sphere(60,segs=%d) | move%s' % (lod(18, 10, 8, 8), s.pt(g + (0, 0, 44))), last=1)
    part(K + '__sleeve', 'Steel', turned([(0, 70), (25, 70), (25, 176), (21, 182), (21, 205), (17, 210), (17, 372), (13, 378), (13, 396), (22, 404), (22, 432), (10, 432), (10, 414), (0, 414)] if L == 0 else [(0, 70), (24, 70), (18, 210), (18, 430), (0, 430)],
                                         g, (0, 0, 1), 14))
    if L == 0:                                                              # the holes in the barrel's jacket
        part(K + '__jacket', 'Dark', *[turned([(0, 15), (5.5, 15), (5.5, 18.2), (0, 18.2)], g + (0, 0, 236 + 30 * i), (np.sin(t + 0.4 * (i % 2)), np.cos(t + 0.4 * (i % 2)), 0), 6) for i in range(5) for t in np.arange(4) * np.pi / 2 + 0.4])

    # ---- headlamps: two on the roof's corners in Tunisia, one in the middle later
    lamp = [(0, -96), (30, -92), (58, -72), (74, -40), (82, -4), (90, 0), (90, 22), (84, 27), (76, 27), (72, 12), (0, 12)] if L == 0 else [(0, -92), (66, -60), (88, 0), (88, 26), (76, 26), (72, 12), (0, 12)]
    lamps = [(k * 1290, D + 128, s.front_z(1855) - 46) for k, _ in s.BOTH] if early else [(20, 1752, s.front_z(1752) + 104)]
    part('telo__lamps', 'Paint', *[turned(lamp, p, (0, 0, 1), 20) for p in lamps], last=2)
    part('telo__lampglass', 'Lens', *[turned([(0, 10), (74, 10), (68, 20), (0, 26)], p, (0, 0, 1), 18) for p in lamps], last=1)
    for p in lamps:
        x, y, z = p
        if early:
            part('telo__lampfeet', 'Paint', turned([(0, -8), (54, -8), (54, 8), (22, 14), (18, y - D - 84), (30, y - D - 78), (30, y - D - 60), (0, y - D - 60)], (x, D + 3, z - 24), Y, 14), last=1)
            if L == 0:
                k = np.sign(x)
                part('telo__lampwires', 'Dark', rod([(x, y - 20, z - 88), (x - k * 6, y - 74, z - 120), (x - k * 40, D + 9, z - 150), (x - k * 190, D + 8, z - 190)], 7, 5))
                part('telo__lampbolts', 'Paint', *[nut(s, (x + 38 * np.sin(t), D + 10, z - 24 + 38 * np.cos(t)), Y, 8, 7) for t in np.arange(4) * np.pi / 2 + 0.7])
        else:
            part('telo__lampfeet', 'Paint', bevelled(F, -4, 14, 2, x - 46, x + 46, 1622, 1700), hull_of([F(x + a, q, w) for a in (-11, 11) for q, w in ((1632, 8), (1690, 8), (1672, 104), (1650, 104))]), last=1)
            if L == 0:
                part('telo__lampwires', 'Dark', rod([(x + 6, y - 24, z - 90), (x + 26, y - 60, z - 84), F(x + 60, 1650, 14), F(x + 104, 1620, -2)], 7, 5))
                part('telo__lampbolts', 'Paint', *[nut(s, F(x + a * 34, q, 13), ahead, 8, 7) for a in (-1, 1) for q in (1634, 1688)])

    # ---- the shovel on the glacis
    if L < 3:
        part('telo__shovelhandle', 'Wood', rod([G(-470, 1846, 34), G(420, 1822, 34)], 18, lod(10, 6, 4, 4)), last=2)
        blade = [(560, 1716), (640, 1706), (800, 1722), (862, 1768), (872, 1806), (850, 1850), (790, 1900), (640, 1920), (560, 1908)]
        part('telo__shovelblade', 'Steel', s.GLACIS.solid(UG(*blade), 12, 19), hull_of([G(q, z, w) for q, z, w in ((410, 1800, 20), (410, 1846, 20), (410, 1823, 58), (600, 1782, 16), (600, 1846, 16), (610, 1814, 40), (720, 1812, 20))]), last=2)
    if L == 0:
        T = s.GLACIS
        u = [T.uv(T.on(x=x, z=np.interp(x, (-470, 420), (1846, 1822)))) for x in (-400, 40, 330)]
        part('telo__toolclamps', 'Paint', *[q for w in u for q in clamp(s, T, *w, 18, 34)])
        part('telo__glacishandles', 'Paint', *[bow(s, T, *T.uv(T.on(x=x, z=2250)), 150, 44) for x in (-620, 620)])
        part('telo__plugs2', 'Paint', *[turned([(0, -2), (46, -2), (46, 6), (38, 10), (0, 10)], G(x, 2120), up, 16) for x in (-250, 250)])

    # ---- spare links across the nose, held by two bars
    N, UN, o = on(s, s.NOSE)
    if kind:
        mid = s.NOSE.uv(s.NOSE.on(x=0, y=968))
        links = []
        for i in range(11 if L < 2 else 4):
            links += link(s, L, s.NOSE, mid[0] + ((i - 5) * 122 if L < 2 else (i - 1.5) * 340), mid[1] - 14, up=True) if L < 2 else []
        if L >= 2:
            links = [s.NOSE.solid([(mid[0] + a * 680, mid[1] + b * 320) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 6, 40), *[s.NOSE.solid([(mid[0] + a * 670, mid[1] + e + b * 16) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 38, 110) for e in (-208, -5)]]
        part('telo__noselinks', 'Track', *links)
        if L < 3:
            part('telo__nosebar', 'Paint', *[s.NOSE.solid([(mid[0] + a * 770, mid[1] + e + b * 21) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 50, 62) for e in (-104, 236)], last=2)
        if L < 2:
            part('telo__nosebrackets', 'Paint', *[hull_of([s.NOSE.at(mid[0] + a * 752 + x, mid[1] + e + y, w) for x in (-20, 20) for y in (-32, 32) for w in (-4, 52)]) for a in (-1, 1) for e in (-104, 236)])
        if L == 0:
            part('telo__nosebolts', 'Paint', *[nut(s, s.NOSE.at(mid[0] + a * 752, mid[1] + e, 62), o, 17, 14) for a in (-1, 1) for e in (-104, 236)])
            q = [(-640, 660, 20), (-640, 560, 60), (-628, 540, 66), (-512, 540, 66), (-500, 560, 60), (-500, 660, 20)]
            part('telo__step', 'Paint', rod([N(x, max(y, 664), w) - (0, max(0, 664 - y), 0) for x, y, w in q], 12, 6))
    # ---- shackles through the ears, ahead and behind
    for k, _ in s.BOTH:
        for y, z, d in ((985, 2538, 12), (1000, -3690, -14)):
            x = k * (B - 27)
            if L < 2:
                q = [(-62, 0, 0), (-64, -50, 0.4), (-58, -112, 0.9), (-34, -152, 1.2), (0, -164, 1.3), (34, -152, 1.2), (58, -112, 0.9), (64, -50, 0.4), (62, 0, 0)]
                part('telo__shackles', 'Paint', rod([(x + a, y + b, z + d * e) for a, b, e in q[::lod(1, 2, 1, 1)]], 19, lod(10, 6, 5, 5)))
                part('telo__pins', 'Paint', *([turned([(0, -98), (30, -98), (30, -78), (24, -76), (24, 76), (36, 78), (36, 98), (0, 98)], (x, y, z), (k, 0, 0), 10)] if L == 0 else [turned([(0, -90), (28, -90), (28, 90), (0, 90)], (x, y, z), (1, 0, 0), 8)]))
            if L == 0:
                part('telo__shackleeyes', 'Paint', *[turned([(24, -14), (36, -14), (36, 14), (24, 14)], (x + e * 62, y, z), (1, 0, 0), 12) for e in (-1, 1)])


def deck(s, L, part, kind):
    """The roof over the crew and the engine's, the ropes and tools along its edges."""
    box, rod, turned, solid = s.box, s.rod, s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    early = kind == 'early'
    W, D = s.WIDE, s.ROOF
    r = s.c.rounded
    plate = lambda P, y0, y1, *h: solid(P, y0, y1, 'flat', *h)              # noqa: E731
    rect = lambda x, z, w, h: [(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)]      # noqa: E731

    # ---- the two men's hatches in front: a ring, the lid on its arm, a periscope under a hood that looks out slantwise
    for k, name in ((-1, 'Box04'), (1, 'Box06')):
        x, z = k * 870.0, 1100.0
        part('telo__hatches', 'Paint', turned([(0, -6), (296, -6), (296, 6), (290, 10), (277, 10), (277, 18), (270, 26), (250, 30), (0, 32)] if L == 0 else [(0, -6), (292, -6), (292, 10), (270, 28), (0, 31)], (x, D, z), Y, 36), last=2)
        t = np.radians(35 * k)
        way, u = a_((np.sin(t), 0, np.cos(t))), a_((np.cos(t), 0, -np.sin(t)))
        o = a_((x - k * 60, D + 28, z + 92))
        if L == 0:
            q = [(-104, -4), (-104, 44), (-86, 62), (86, 62), (104, 44), (104, -4), (92, -4), (92, 40), (82, 50), (-82, 50), (-92, 40), (-92, -4)]
            A, B_ = ([o + u * a + a_(Y) * b + way * e for a, b in q] for e in (-58, 70))
            part(name + '__scope', 'Paint', ringed(s, (A[:6], B_[:6]), (A[6:][::-1], B_[6:][::-1])))
            part(name + '__scopeblock', 'Paint', block(s, o, way, (-84, 84), (-4, 44), (-54, 44)))
            part(name + '__glass', 'Lens', block(s, o, way, (-68, 68), (12, 36), (42, 48)))
            part('telo__hatchhinges', 'Paint', turned([(0, -4), (40, -4), (40, 22), (26, 30), (26, 52), (0, 54)], (x + k * 316, D, z - 70), Y, 14),
                 hull_of([(x + k * a, D + h, z + c) for a, c in ((336, -90), (336, -50), (120, -66), (120, -18)) for h in (28, 46)]),
                 rod([(x + k * a, D + 47, z + c) for a, c in ((322, -70), (250, -62))], 13, 8))
            part('telo__hatchhandles', 'Paint', rod([(x + d, D + h, z - 160) for d, h in ((-66, 28), (-66, 58), (-52, 70), (52, 70), (66, 58), (66, 28))], 9, 6), turned([(0, 26), (24, 26), (24, 42), (0, 46)], (x - k * 176, D, z - 60), Y, 10))
            part('telo__hatchbolts', 'Paint', *[nut(s, (x + 262 * np.sin(q_), D + 26, z + 262 * np.cos(q_)), Y, 9, 8) for q_ in np.arange(4) * np.pi / 2 + 0.75])
        elif L < 3:
            part(name + '__scope', 'Paint', block(s, o, way, (-102, 102), (-4, 60), (-56, 68)))
            if L == 1:
                part(name + '__glass', 'Dark', block(s, o, way, (-74, 74), (10, 44), (60, 72)))
    # the ventilator between them, under a cap on feet
    part('telo__fan', 'Paint', turned([(0, 0), (176, 0), (176, 14), (150, 20), (150, 30), (168, 34), (164, 48), (120, 66), (50, 74), (0, 75)] if L == 0 else [(0, 0), (172, 0), (160, 46), (0, 74)], (0, D, 1300), Y, 28), last=2)
    if L == 0:
        part('telo__fanbolts', 'Paint', *[nut(s, (164 * np.sin(t), D + 13, 1300 + 164 * np.cos(t)), Y, 9, 8) for t in np.arange(8) * np.pi / 4 + 0.39])
        # flat strips that screw the roof's plates down
        part('telo__roofstrips', 'Paint', *[plate(rect(0, z, 2920, 60), D - 3, D + 5) for z in (500.0,)])
        part('telo__roofbolts', 'Paint', *[nut(s, (x, D + 4, 500), Y, 13, 7) for x in np.linspace(-1400, 1400, 15)], *[nut(s, (k * 1452, D - 1, z), Y, 13, 7) for k in (1, -1) for z in np.linspace(640, 1500, 6)],
             *[nut(s, (x, D - 1, 1520), Y, 13, 7) for x in (-1150, -780, -390, 390, 780, 1150)])
    if L < 3 and early:                                                     # a box with spare glass, strapped down
        part('telo__roofbox', 'Paint', plate(rect(330, 1420, 330, 150), D - 3, D + 62), plate(r(rect(330, 1420, 344, 164), 8, lod(1, 0, 0, 0)), D + 46, D + 66), last=1)
        if L == 0:
            part('telo__boxstraps', 'Canvas', *[s.c.strip([(x, D - 2, 1330), (x, D + 1, 1336), (x, D + 60, 1336), (x, D + 69, 1342), (x, D + 69, 1498), (x, D + 60, 1504), (x, D + 1, 1504), (x, D - 2, 1510)], 24, 4, up=(1, 0, 0)) for x in (240, 420)])
            part('telo__boxlocks', 'Steel', *[box(x - 15, x + 15, D + 34, D + 60, 1500, 1510) for x in (240, 420)])

    # ---- the engine's hatch: a plate on two hinges, the ventilator's dome on it
    part('telo__enginehatch', 'Paint', plate(r(rect(0, -2535, 1030, 1050), 70, lod(4, 2, 1, 0)), D - 4, D + 15), last=2)
    part('telo__dome', 'Paint', turned([(0, 10), (268, 10), (268, 30), (256, 36), (252, 52), (228, 68), (170, 78), (70, 82), (0, 82)] if L == 0 else [(0, 10), (264, 10), (264, 36), (200, 72), (0, 81)], (0, D, -2790), Y, 36), last=2)
    if L == 0:
        star = [(rr * np.sin(t), -2790 + rr * np.cos(t)) for t, rr in zip(np.arange(12) * np.pi / 6, (54, 30) * 6)]
        part('telo__domestar', 'Paint', plate(star, D + 78, D + 96))
        part('telo__domebolts', 'Paint', *[nut(s, (252 * np.sin(t), D + 32, -2790 + 252 * np.cos(t)), Y, 10, 9) for t in np.arange(10) * np.pi / 5])
        part('telo__enginehinges', 'Paint', *[q for x in (-330, 330) for q in (rod([(x + e, D + 20, -2006) for e in (-64, 64)], 18, 10), hull_of([(x + a, D + h, z) for a in (-44, 44) for h in (12, 26) for z in (-2130, -2010)]), plate(rect(x, -1972, 88, 76), D - 3, D + 20))])
        part('telo__deckhandles', 'Paint', *[rod([(x + a, D + h, z) for a, h in ((-66, 10), (-66, 42), (-52, 54), (52, 54), (66, 42), (66, 10))], 9, 6) for x in (-390, 390) for z in (-2300, -2960)],
             *[rod([(k * 100, D + h, z) for h, z in ((10, -2240), (50, -2240), (62, -2228), (62, -2170), (48, -2156))], 12, 6) for k in (1, -1)])
        part('telo__hatchscrews', 'Paint', *[nut(s, (0.478e3 * np.sign(np.sin(a)) * abs(np.sin(a)) ** 0.35, D + 13, -2535 + 490 * np.sign(np.cos(a)) * abs(np.cos(a)) ** 0.35), Y, 13, 9) for a in np.arange(14) * np.pi / 7 + 0.12])

    # ---- the gratings: in front rows of curved vanes, behind bars laid like bricks; the dark below
    x0, x1 = GRID_X
    for k, _ in s.BOTH:
        X = lambda x: k * x                                                 # noqa: E731,B023
        for i, (z0, z1) in enumerate(GRIDS):
            outer = [(X(x), z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
            inner = [(X(x), z) for x, z in ((x0 + 46, z0 + 44), (x1 - 46, z0 + 44), (x1 - 46, z1 - 44), (x0 + 46, z1 - 44))]
            if L >= 2:
                part('telo__intakes' if i == 0 else 'telo__outlets', 'Paint', plate(outer, D - 4, D + 12))
                continue
            part('telo__gridframes', 'Paint', plate(outer, D - 4, D + 14, [inner]))
            part('telo__gridwells', 'Dark', plate([(X(x), z) for x, z in ((x0 + 30, z0 + 30), (x1 - 30, z0 + 30), (x1 - 30, z1 - 30), (x0 + 30, z1 - 30))], D - 92, D - 80))
            a, b, c_, d = x0 + 46, x1 - 46, z0 + 44, z1 - 44
            vanes = []
            if i == 0:
                rows = 4
                for j in range(1, rows):
                    x = a + (b - a) * j / rows
                    vanes.append(plate([(X(x + e), z) for e, z in ((-9, c_ - 2), (9, c_ - 2), (9, d + 2), (-9, d + 2))], D - 52, D + 9))
                m = lod(16, 9, 0, 0)
                for j in range(rows):
                    p = a + (b - a) * (j + a_((0, 0.25, 0.5, 0.75, 1) if L == 0 else (0, 0.5, 1))) / rows
                    for q in range(1, m):
                        z = c_ + (d - c_) * q / m + 15 * np.sin(np.pi * np.linspace(0, 1, len(p))) - 8
                        w = lod(4.5, 6.5, 0, 0)
                        vanes.append(plate([*[(X(e), f_ - w) for e, f_ in zip(p, z)], *[(X(e), f_ + w) for e, f_ in zip(p[::-1], z[::-1])]], D - 48, D + 6))
            else:
                rows = 5
                for j in range(1, rows):
                    z = c_ + (d - c_) * j / rows
                    vanes.append(plate([(X(e), z + f_) for e, f_ in ((a - 2, -8), (b + 2, -8), (b + 2, 8), (a - 2, 8))], D - 50, D + 8))
                if L == 0:
                    for j in range(rows):
                        lo, hi = c_ + (d - c_) * j / rows, c_ + (d - c_) * (j + 1) / rows
                        for q in range(6):
                            x = a + (b - a) * (q + (0.5 if j % 2 else 1.0)) / 6
                            if x < b - 20:
                                vanes.append(plate([(X(x + e), z) for e, z in ((-10, lo + 7), (10, lo + 7), (10, hi - 7), (-10, hi - 7))], D - 50, D + 6))
            part('telo__vanes', 'Paint', *vanes)
            if L == 0:
                part('telo__gridbolts', 'Paint', *[nut(s, (X(x), D + 13, z), Y, 12, 9) for x in np.linspace(x0 + 22, x1 - 22, 5) for z in (z0 + 20, z1 - 20)], *[nut(s, (X(x), D + 13, (z0 + z1) / 2), Y, 12, 9) for x in (x0 + 22, x1 - 22)])
                part('telo__gridhinges', 'Paint', *[q for x in (x0 + 210, x1 - 210) for q in (rod([(X(x + e), D + 16, z1 + 4) for e in (-50, 50)], 14, 8), plate(rect(X(x), z1 + 38, 72, 70), D - 3, D + 16))])
        # caps to screw off: on the front grating's edge, on a plate between the two
        for x, z, q, h in ((1012, -2045, 74, 14), (1010, -2975, 104, 12)):
            if L < 3:
                if q > 80:
                    part('telo__cappads', 'Paint', plate(rect(k * x, z, 330, 260), D - 3, D + 11), last=1)
                else:
                    part('telo__cappads', 'Paint', plate([(k * x + 98 * np.sin(t), z + 98 * np.cos(t)) for t in np.arange(lod(20, 10, 6, 6)) * 2 * np.pi / lod(20, 10, 6, 6)], D + 2, D + 21), last=1)
                    h = 20
                part('telo__caps', 'Paint', turned([(0, 0), (q, 0), (q, h + 12), (q - 8, h + 20), (0, h + 22)], (k * x, D, z), Y, 20), last=2)
            if L == 0:
                part('telo__caphandles', 'Paint', *[plate([(k * x + a * np.cos(t) - b_ * np.sin(t), z + a * np.sin(t) + b_ * np.cos(t)) for a, b_ in ((-q * 0.72, -9), (q * 0.72, -9), (q * 0.72, 9), (-q * 0.72, 9))], D + h + 20 - 3 * j, D + h + 38 - 3 * j) for j, t in enumerate((0.785, 2.356))])
    # behind the hatch: the fuel's cover on a hinge, the water's cap, an eye
    part('telo__reardome', 'Paint', turned([(0, 0), (184, 0), (184, 12), (160, 18), (158, 40), (146, 54), (90, 64), (0, 66)] if L == 0 else [(0, 0), (180, 0), (156, 48), (0, 65)], (-190, D, -3420), Y, 26), last=2)
    part('telo__rearcap', 'Paint', turned([(0, 0), (118, 0), (118, 10), (94, 14), (94, 40), (86, 48), (0, 50)] if L == 0 else [(0, 0), (96, 0), (92, 48), (0, 50)], (250, D, -3480), Y, 20), last=1)
    if L == 0:
        part('telo__caphandles', 'Paint', *[plate([(250 + a * np.cos(t) - b_ * np.sin(t), -3480 + a * np.sin(t) + b_ * np.cos(t)) for a, b_ in ((-68, -9), (68, -9), (68, 9), (-68, 9))], D + 46 - 3 * j, D + 64 - 3 * j) for j, t in enumerate((0.785, 2.356))],
             rod([(-190 + a, D + h, -3420) for a, h in ((-60, 60), (-60, 86), (-46, 98), (46, 98), (60, 86), (60, 60))], 9, 6))
        part('telo__reardomehinge', 'Paint', rod([(-190 + e, D + 22, -3224) for e in (-60, 60)], 15, 8), plate(rect(-190, -3252, 84, 80), D + 4, D + 26), *[nut(s, (-190 + 170 * np.sin(t), D + 11, -3420 + 170 * np.cos(t)), Y, 10, 8) for t in np.arange(8) * np.pi / 4 + 0.39])
        part('telo__decklifts', 'Paint', *[rod([(x + a, D + h, z) for a, h in ((-40, -4), (-40, 34), (-24, 58), (0, 66), (24, 58), (40, 34), (40, -4))], 12, 6) for x, z in ((0, -3300), (-1010, -3085), (1010, -3085))])

    # ---- the tow ropes, on the side plates' edge, their eyes at the ends
    x, y = ROPE
    for k, _ in s.BOTH:
        q = [(k * (x - 118), TOP_EDGE + 10, 1500), (k * (x - 60), TOP_EDGE + 16, 1410), (k * (x - 10), y, 1240)]
        for i, z in enumerate(CLAMPS):
            q += [(k * x, y, z)] + ([(k * (x + 5 * (-1) ** i), y - 3, (z + CLAMPS[i + 1]) / 2)] if i + 1 < len(CLAMPS) else [])
        q += [(k * (x - 6), y - 2, -3380), (k * (x - 40), y - 6, -3500)]
        if L < 3:
            part('telo__rope', 'Steel', rod(s.c.spline(a_(q), lod(56, 22, 9, 9)) if L < 2 else a_(q)[::3], 17, lod(10, 6, 4, 4)), last=2)
        if L < 2:
            for e, f_ in ((q[0], q[1]), (q[-1], q[-2])):                    # a thick sleeve, and the eye after it
                e, f_ = a_(e, float), a_(f_, float)
                w = (e - f_) / np.linalg.norm(e - f_)
                v = np.cross(w, Y)
                v /= np.linalg.norm(v)
                part('telo__ropeeyes', 'Steel', turned([(0, -60), (22, -60), (28, -46), (28, 34), (20, 50), (0, 50)], e, w, 12),
                     loop(s, [e + w * (104 + 66 * np.cos(t)) + v * 46 * np.sin(t) for t in np.arange(lod(14, 8, 6, 6)) * 2 * np.pi / lod(14, 8, 6, 6)], 15, lod(8, 5, 5, 5)))
            part('telo__ropeclamps', 'Paint', *[s.c.strip([(k * (W - 74), TOP_EDGE + 2, z), (k * (x - 22), TOP_EDGE + 5, z), (k * (x - 21), y + 8, z), (k * (x - 12), y + 20, z), (k * (x + 12), y + 20, z), (k * (x + 21), y + 8, z), (k * (x + 22), TOP_EDGE + 5, z),
                                                                                              (k * (W + 1), TOP_EDGE + 3, z), (k * (W + 3), TOP_EDGE - 8, z), (k * (W + 3), TOP_EDGE - 60, z)], 40, 7, up=(0, 0, 1)) for z in CLAMPS])
        if L == 0:
            part('telo__ropebolts', 'Paint', *[nut(s, (k * (W + 5), TOP_EDGE - 40, z), (k, 0, 0), 12, 11) for z in CLAMPS], *[nut(s, (k * (W - 66), TOP_EDGE + 4, z), Y, 9, 8) for z in CLAMPS])
    # ---- the thin rope for a new track, in two loops on hooks: on the left side
    if L < 2:
        P = a_([(-(W + 9), y_, z) for z, y_ in THIN])
        part('telo__thinrope', 'Steel', rod(s.c.spline(P, lod(64, 26, 0, 0)), 8, lod(6, 4, 4, 4)))
        part('telo__thinhooks', 'Paint', *[q for z in THIN_HOOKS for q in ([hull_of([(-(W + e), y_, z + a) for e in (-5, 5) for y_ in (1598, 1744) for a in (-15, 15)])]
                                                                          + ([rod([(-(W + e), y_ + h, z) for e, h in ((4, -12), (20, -12), (25, 2), (22, 16))], 6, 5) for y_ in (1628, 1702)] if L == 0 else []))])
    # ---- on the roof's edges: five rods to clean the gun on the right, hammer, axe and cutters on the left. All of it lower than the turret's foot
    if L < 3:
        rods = [(1190.0 + 50 * i, -1700.0 + 60 * (i % 2), 420.0 - 90 * (i % 3)) for i in range(5)]
        part('telo__rods', 'Wood', *[rod([(x, D + 30, z0), (x, D + 30, z1)], 17, lod(8, 5, 4, 4)) for x, z0, z1 in rods][::lod(1, 1, 2, 2)], last=2)
        if L < 2:
            part('telo__rodends', 'Steel', *[turned([(0, -4), (20, -4), (20, 60), (13, 64), (13, 86), (0, 86)], (x, D + 30, z), (0, 0, w), 8) for x, z0, z1 in rods for z, w in ((z0, -1), (z1, 1))])
            part('telo__rodclamps', 'Paint', *[q for z in (-1480, -620, 60) for q in (box(1160, 1420, D - 2, D + 13, z - 20, z + 20), box(1160, 1420, D + 48, D + 56, z - 16, z + 16))])
        if L == 0:
            part('telo__rodbolts', 'Paint', *[nut(s, (x, D + 55, z), Y, 13, 12) for x in (1166, 1414) for z in (-1480, -620, 60)], *[rod([(x, D, z), (x, D + 54, z)], 7, 6) for x in (1166, 1414) for z in (-1480, -620, 60)])
        part('telo__shafts', 'Wood', rod([(-1190, D + 34, -260), (-1190, D + 34, 430)], 17, lod(8, 6, 4, 4)), rod([(-1320, D + 32, -1300), (-1312, D + 32, -520)], 16, lod(8, 6, 4, 4)), last=2)
        part('telo__heads', 'Steel', box(-1258, -1122, D + 4, D + 64, 426, 486), hull_of([(-1310 + a, D + 32 + e * h, z) for a, z, h in ((-50, -560, 20), (-50, -500, 20), (34, -590, 5), (34, -470, 5), (96, -620, 2), (96, -440, 2)) for e in (-1, 1)]), last=2)
    if L < 2:
        part('telo__cutters', 'Steel', *[rod([(-1400 + e * a, D + 26, z) for a, z in ((13, 380), (13, 160), (34, 40), (38, -190))], 11, lod(8, 5, 5, 5)) for e in (-1, 1)],
             hull_of([(-1400 + a, D + h, z) for z, a in ((360, 30), (360, -30), (440, 34), (440, -34), (478, 12), (478, -12)) for h in (14, 38)]))
    if L == 0:
        T = s.Plate([(0, D, 0), (100, D, 0), (0, D, 100)], (0, D + 900, 0))
        part('telo__roofclamps', 'Paint', *[q for x, z, rr, h in ((-1190, -120, 17, 34), (-1190, 280, 17, 34), (-1318, -1150, 16, 32), (-1313, -720, 16, 32), (-1387, 220, 11, 26), (-1413, 220, 11, 26), (-1363, -120, 11, 26), (-1437, -120, 11, 26)) for q in clamp(s, T, *T.uv((x, D, z)), rr, h, 'v')])
    # the aerial's foot
    x, z = -1330.0, -1720.0
    part('telo__aerialfoot', 'Paint', turned([(0, -4), (66, -4), (66, 12), (44, 20), (40, 52), (0, 54)], (x, D, z), Y, 18), last=1)
    part('telo__aerialrubber', 'Rubber', turned([(0, 50), (32, 50), (28, 62), (33, 67), (20, 88), (0, 91)], (x, D, z), Y, 12), last=1)
    if L == 0:
        part('telo__aerialbolts', 'Paint', *[nut(s, (x + 55 * np.sin(t), D + 11, z + 55 * np.cos(t)), Y, 8, 7) for t in np.arange(6) * np.pi / 3])


def rear(s, L, part, kind):
    """The rear plate and all that hangs on it."""
    box, rod, turned, solid = s.box, s.rod, s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    early = kind == 'early'
    W, B, D, rz = s.WIDE, s.TUB, s.ROOF, s.rear_z
    T = s.REAR
    P, U, out = on(s, T)
    r = s.c.rounded
    way = lambda x, y, w, h: [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]      # noqa: E731

    # ---- the starter's cover, the two bosses beside it, the hitch
    part('telo__starter', 'Paint', T.solid(r(U((-196, 905), (0, 778), (196, 905), (0, 1032)), 48, lod(4, 1, 0, 0)), -3, 28), last=2)
    part('telo__plugs', 'Paint', *[turned([(0, -4), (118, -4), (118, 14), (108, 20), (74, 26), (60, 58), (46, 74), (22, 80), (0, 80)] if L == 0 else [(0, -4), (112, -4), (112, 20), (56, 62), (0, 78)], P(x, 905), out, 22) for x in (-690, 690)], last=2)
    if L < 2:
        part('telo__starterport', 'Dark', *[turned([(0, 20), (q, 20), (q, 31), (0, 31)], P(x, y), out, 14) for x, y, q in ((0, 938, 34), (-34, 868, 22), (40, 872, 16))])
        jaw = [(-20, 0), (-20, 92), (-36, 118), (-60, 118), (-80, 96), (-80, 0)]
        part('telo__hitch', 'Paint', *[hull_of([P(x + a, 798 + b, w) for a in (-9, 9) for b, w in jaw]) for x in (-34, 34)], bevelled(P, -4, 18, 4, -70, 70, 678, 790), turned([(0, -62), (18, -62), (18, 62), (0, 62)], P(0, 748, 80), (1, 0, 0), 10))
    if L == 0:
        part('telo__rearbolts', 'Paint', *[nut(s, P(x, 905, 27), out, 19, 16) for x in (-148, 148)], *[nut(s, P(x + a * 88, 905 + b * 40, 14), out, 14, 13) for x in (-690, 690) for a in (-1, 1) for b in (-1, 1)],
             *[nut(s, P(x, y), out, 18, 12) for x, y in ((-900, 740), (900, 740), (-1250, 1640), (1250, 1640), (-820, 1700), (820, 1700), (0, 1740), (-120, 1560), (120, 1470))])
        part('telo__rearholes', 'Dark', *[turned([(0, -3), (17, -3), (17, 2.6), (0, 2.6)], P(x, y), out, 12) for x, y in ((-60, 1690), (90, 1600), (-820, 1560), (560, 1700))])
        w = [rod([P(k * (B + 7), y, 1) for y in (1332, 1180)] + [P(k * (B - 28), 668, 1)], 7, 5) for k in (1, -1)]
        part('telo__rearwelds', 'Paint', *w)
    # the lamp for driving in a column, on its bracket; a hook for the rope
    if L < 2:
        x, y = -1366.0, 1600.0
        o = P(x, y)
        part('telo__convoy', 'Paint', bevelled(P, -3, 30, 2, x - 26, x + 26, y - 40, y + 40), box(x - 62, x + 62, o[1] - 42, o[1] + 46, o[2] - 104, o[2] - 26), hull_of([(x + a, o[1] + h, o[2] + z) for a in (-66, 66) for h, z in ((46, -26), (52, -26), (40, -124), (46, -124))]))
        if L == 0:
            part('telo__convoyglass', 'Lens', *[box(x + e - 11, x + e + 11, o[1] - 20, o[1] + 14, o[2] - 107, o[2] - 102) for e in (-42, -14, 14, 42)])
            part('telo__convoywire', 'Dark', rod([(x + 30, o[1] - 40, o[2] - 50), (x + 44, o[1] - 84, o[2] - 30), P(x + 70, y - 110, 8), P(x + 120, y - 116, -2)], 6, 5))
    # ---- the guards behind the tracks, on hinges
    for k, name in ((1, 'Object03'), (-1, 'Mesh01')):
        z = rz(1350)
        line = [(z + 8, 1356), (z - 70, 1338), (z - 150, 1296), (z - 196, 1246), (z - 218, 1180), (z - 226, 1112)] if L < 2 else [(z + 8, 1354), (z - 170, 1280), (z - 226, 1112)]
        q = a_(line)
        d = np.gradient(q, axis=0)
        n = np.stack((d[:, 1], -d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]
        x0, x1 = 990, 1600
        part(name + '__flap', 'Paint', solid([*q, *(q - n * 9 * np.sign(n[0, 1]))[::-1]], *sorted((k * x0, k * x1)), 'side'))
        if L < 2:
            up_ = n * np.sign(n[0, 1])
            part(name + '__flapribs', 'Paint', *[solid([*(q[1:] - up_[1:] * 1), *(q[1:] + up_[1:] * 10)[::-1]], *sorted((k * x, k * (x + 24))), 'side') for x in (1010, 1290, 1560)])
        if L == 0:
            part(name + '__flaphinges', 'Paint', *[u for x in (1100, 1480) for u in (rod([(k * x + e, 1366, z - 12) for e in (-56, 56)], 15, 8), hull_of([P(k * x + a, y, w) for a in (-42, 42) for y in (1366, 1412) for w in (-3, 9)]),
                                                                                       hull_of([(k * x + a, y + h, zz) for a in (-42, 42) for y, zz in ((1350, z - 22), (1337, z - 78)) for h in (-4, 14)]))])
            part(name + '__flapbolts', 'Paint', *[nut(s, P(k * x + a, 1396, 8), out, 10, 8) for x in (1100, 1480) for a in (-22, 22)])

    # ---- the mufflers
    for k, _ in s.BOTH:
        x = k * MUFFLER
        foot = a_((x, 1130.0, rz(1130) - 172))
        can = [(0, 0), (92, 0), (120, 14), (136, 44), (138, 60), (134, 66), (134, 600), (138, 606), (138, 622), (132, 652), (112, 676), (76, 684), (76, 706), (0, 706)] if L == 0 else [(0, 0), (92, 0), (136, 44), (136, 624), (112, 676), (0, 684)]
        part('Mesh02__mufflers', 'Muffler', turned(can, foot, UP, 26))
        if early:                                                           # a screen of sheet iron round each, open above; the pipe ends in a lid with holes
            R_, t = 214.0, 7.0
            arc = np.linspace(-90, 90, lod(21, 9, 5, 4))
            outer = [(-R_, 160)] + [(R_ * np.sin(np.radians(q)), -R_ * np.cos(np.radians(q))) for q in arc] + [(R_, 160)]
            inner = [(R_ - t, 160)] + [((R_ - t) * np.sin(np.radians(q)), -(R_ - t) * np.cos(np.radians(q))) for q in arc[::-1]] + [(-R_ + t, 160)]
            part('Mesh02__shields', 'Paint', solid(outer + inner, -70, 720, 'flat') + ' | rot(0,-9,0) | move%s' % s.pt(foot))
            if L < 2:
                rim = lambda h: solid([(q[0] * 1.03, q[1] * (1.03 if q[1] < 0 else 1)) for q in outer] + [(q[0], q[1]) for q in outer[::-1]], h, h + 16, 'flat') + ' | rot(0,-9,0) | move%s' % s.pt(foot)      # noqa: E731,B023
                part('Mesh02__shieldrims', 'Paint', rim(-68), rim(702))
                part('Mesh02__shieldfeet', 'Paint', *[bevelled(P, -3, 14, 2, x + a * 236 - 30, x + a * 236 + 30, y - 34, y + 34) for a in (-1, 1) for y in (1130, 1440, 1740)])
                part('Mesh02__outlets', 'Dark', turned([(0, 700), (52, 700), (52, 709), (0, 709)], foot, UP, 16))
            if L == 0:
                part('Mesh02__shieldbolts', 'Paint', *[nut(s, P(x + a * 246, y, 13), out, 15, 13) for a in (-1, 1) for y in (1130, 1440, 1740)])
                part('Mesh02__lidbolts', 'Muffler', *[nut(s, foot + UP * 676 + a_((np.cos(q) * 98, 0, 0)) + np.cross(UP, (1, 0, 0)) * np.sin(q) * 98, UP, 11, 12) for q in np.arange(6) * np.pi / 3])
        else:                                                               # a cast guard round its foot, a bent pipe on top
            top = foot + UP * 690
            c_ = a_([(-164, 0), (-160, 0.52), (-126, 0.86), (-64, 1.0), (64, 1.0), (126, 0.86), (160, 0.52), (164, 0)])
            if L < 2:
                guard = [P(x + a * g, y, 6 + b * h) for y, g, h in ((1450, 0.95, 308), (1420, 1.0, 328), (1240, 1.0, 328), (1100, 0.94, 274), (1000, 0.74, 150), (968, 0.55, 60)) for a, b in c_]
                body = hull_of(guard) + ' | cut(%s)' % turned([(0, 190), (150, 190), (150, 700), (0, 700)], foot, UP, 26)
            else:
                body = hull_of([P(x + a, y, h) for a in (-158, 158) for y, h in ((1440, 4), (980, 4))] + [P(x + a, y, h) for a in (-100, 100) for y, h in ((1430, 312), (1220, 312), (1010, 120))])
            part('Mesh02__covers', 'Paint', body)
            if L < 2:
                part('Mesh02__coverflange', 'Paint', T.solid(r(U(*way(x, 1210, 206, 236)), 40, lod(3, 1, 0, 0)), -3, 18))
                pipe = tube(s, [top - UP * 10, top + UP * 60, top + (0, 104, -34), top + (0, 134, -76), top + (0, 150, -150)], 58, 49, lod(20, 12, 8, 8))
                w = a_((0, 16, -74)) / np.hypot(16, 74)
                part('Mesh02__pipes', 'Muffler', *pipe[:2])
                part('Mesh02__pipemouths', 'Dark', turned([(0, -29), (51, -29), (51, -21), (0, -21)], top + (0, 150, -150), w, lod(20, 12, 8, 8)))
            else:
                part('Mesh02__pipes', 'Muffler', rod([top - UP * 10, top + (0, 110, -30), top + (0, 150, -150)], 58, 6))
            if L == 0:
                part('Mesh02__coverbolts', 'Paint', *[nut(s, P(x + a * 186, y, 17), out, 17, 15) for a in (-1, 1) for y in (1030, 1150, 1290, 1410)])
                part('Mesh02__piperings', 'Muffler', turned([(56, 8), (74, 8), (74, 24), (56, 24)], top, UP, 20))
    if not early:
        return
    # ---- Tunisia: cleaners for the engine's air, two in each corner, hoses from them over the deck; the jack
    n = lod(22, 12, 8, 8)
    for k, _ in s.BOTH:
        for x in (1408, 1098):
            o = (k * x, 1420, rz(1600) - 184)
            can = [(0, -20), (58, -20), (64, -8), (140, 66), (148, 72), (148, 84), (143, 90), (143, 330), (148, 336), (148, 350), (142, 368), (112, 396), (72, 404), (72, 420), (0, 420)] if L == 0 else [(0, -20), (62, -14), (146, 70), (146, 352), (110, 398), (0, 414)]
            part('telo__filters', 'Paint', turned(can, o, Y, n))
            if L == 0:
                part('telo__filterbolts', 'Paint', *[nut(s, (o[0] + 104 * np.sin(t), 1420 + 396, o[2] + 104 * np.cos(t)), Y, 9, 9) for t in np.arange(8) * np.pi / 4], turned([(0, -46), (22, -46), (22, -18), (0, -18)], o, Y, 8))
        if L < 2:
            part('telo__filterplates', 'Paint', *[hull_of([(k * (1253 + a * g), y + h, z) for a in (-1, 1) for g, z in ((326, rz(y) + 6), (326, rz(y) - 120), (240, rz(y) - 262)) for h in (0, 10)]) for y in (1496, 1744)])
            part('telo__filterbands', 'Paint', *[turned([(142, 0), (150, 0), (150, 26), (142, 26)], (k * x, y, rz(1600) - 184), Y, n) for x in (1408, 1098) for y in (1560, 1690)])
        path = {}
        for x, xe, ze in ((1098, 330, -2512), (1408, 452, -2562)):
            o = a_((k * x, 1830.0, rz(1600) - 184))
            e = a_((k * xe, D + 92, ze))
            q = [o, o + (0, 62, 4), o + (-k * 26, 112, 44), o + (-k * 96, 126, 130), o + (e - o) * 0.42 + (0, 86, 0), o + (e - o) * 0.74 + (0, 44, 0), e]
            path[x] = s.c.spline(a_(q), lod(30, 12, 6, 6))
            part('telo__hoses', 'Canvas', rod(path[x], 62, lod(16, 9, 6, 6)), last=2)
            if L < 2:
                part('telo__hosebands', 'Steel', *[turned([(60, -14), (67, -14), (67, 14), (60, 14)], path[x][i], path[x][i + 1] - path[x][i - 1], lod(16, 9, 6, 6)) for i in lod((1, 27), (1,), (), ())])
        if L < 2:                                                           # a strap over both, from the deck
            i = lod(19, 7, 0, 0)
            a = path[1098][i]
            w = np.cross(path[1098][i + 1] - path[1098][i - 1], Y)              # square across the one hose, to where the other passes
            w *= k * np.sign(w[0]) / np.linalg.norm(w)
            q = path[1408]
            d = (q - a) @ np.cross(Y, w)
            n_ = np.flatnonzero((d[:-1] * d[1:] <= 0) & ((q[:-1] - a) @ w > 0))[-1]
            b = q[n_] + (q[n_ + 1] - q[n_]) * d[n_] / (d[n_] - d[n_ + 1])
            b = a + w * ((b - a) @ w) + (0, b[1] - a[1], 0)
            top = a_((0, 68, 0))
            part('telo__hosestraps', 'Paint', s.c.strip([(*(a - w * 96)[[0]], D + 1, (a - w * 96)[2]), a - w * 70, a - w * 44 + top * 0.86, a + top, b + top, b + w * 44 + top * 0.86, b + w * 70, (*(b + w * 96)[[0]], D + 1, (b + w * 96)[2])], 40, 6, up=tuple(100 * np.cross(w, Y))))
        part('telo__nozzles', 'Paint', hull_of([(k * x, y, z) for x, z in ((232, -2494), (560, -2552)) for y in (D + 14, D + 160)] + [(k * x, y, z) for x, z in ((280, -2325), (500, -2365)) for y in (D + 14, D + 60)]), last=2)
    y = 742
    c_ = P(0, y, 104)
    part('telo__jack', 'Paint', turned([(0, -330), (74, -330), (74, -306), (50, -300), (50, -190), (66, -180), (66, 120), (74, 126), (74, 168), (46, 176), (46, 290), (60, 296), (60, 330), (0, 330)] if L == 0 else [(0, -330), (60, -330), (66, 168), (46, 176), (56, 330), (0, 330)], c_ + (40, 0, 0), (1, 0, 0), 16), last=2)
    if L < 2:
        part('telo__jackfeet', 'Paint', *[hull_of([P(x + a, y + b, w) for a in (-17, 17) for b, w in ((-86, -3), (86, -3), (-80, 60), (80, 60), (-40, 180), (40, 180))]) for x in (-196, 214)])
    if L == 0:
        part('telo__jackgear', 'Paint', turned([(0, 40), (42, 40), (42, 96), (18, 100), (18, 122), (0, 122)], c_ + (84, 0, 0), out, 12), *[nut(s, c_ + (x, 0, 0) + out * 84, out, 15, 16) for x in (-196, 214)])


def turret(s, L, part, kind):
    box, rod, turned, solid = s.box, s.rod, s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    early = kind == 'early'
    A, LOW, TOP = s.AXIS, s.LOW, s.TOP
    g = s.GUN
    r = s.c.rounded
    roof = lambda z: TOP - max(0.0, z - A - 390) * (TOP - 2478) / 935       # noqa: E731  (it falls ahead of the crew)
    lean = (0, 1, (TOP - 2478) / 935)
    outline = [(x, z + A) for x, z in s.plan(n=lod(56, 28, 14, 9))]
    sideways = [(A - 1200, LOW), (A + 1376, LOW), (A + 1420, 2100), (A + 1420, 2230), (A + 1328, 2478), (A + 390, TOP), (A - 1200, TOP)]
    part('vez__walls', 'Paint', solid(outline, LOW, TOP + 40, 'flat') + ' | intersect(%s)' % solid(sideways, -1300, 1300, 'side'))
    part('vez__ring', 'Paint', turned([(0, -4), (985, -4), (985, 90), (0, 90)], (0, s.ROOF, A), Y, 40), last=2)
    if L == 0:                                                              # the roof is welded in between the walls; strips over the gap in front
        q = [(x, roof(z + A) + 1, z + A) for x, z in s.plan(s.R - 78, -78, 56)]
        q = [p for p in q if p[2] < A + 1290]
        part('vez__welds', 'Paint', rod(q, 8, 5), rod([(q[-1][0], roof(A + 1284) + 1, A + 1284), (q[0][0], roof(A + 1284) + 1, A + 1284)], 8, 5), rod([(-860, TOP + 1, A + 390), (860, TOP + 1, A + 390)], 7, 5))
        part('vez__roofstrips', 'Paint', *[hull_of([(x + a, roof(z + b) + h, z + b) for a in (-w, w) for b in (-22, 22) for h in (-3, 12)]) for x, z, w in ((-330, A + 1236, 300), (330, A + 1236, 300))])
        part('vez__roofbolts', 'Paint', *[cone(s, (x, roof(A + 1236) + 11, A + 1236), lean, 12, 9, 6) for x in (-580, -400, -260, -80, 80, 260, 400, 580)])

    # ---- the bin behind it: a sheet box round the wall, two lids with a rim, hinges, hasps
    n = lod(17, 9, 5, 3)
    back = [(1468 * np.sin(np.radians(q)), A + 1468 * np.cos(np.radians(q))) for q in np.linspace(154, 206, n)]
    part('vez__bin', 'Paint', solid([(560, A - 880)] + back + [(-560, A - 880)], LOW + 14, 2508, 'flat'))
    arc = lambda k, R_, q0, q1, m: [(k * -R_ * np.sin(np.radians(q)), A + R_ * np.cos(np.radians(q))) for q in np.linspace(q0, q1, m)]      # noqa: E731
    for k in (1, -1):
        lid = [(k * 7, A - 1098), (k * 556, A - 944), *arc(k, 1478, 206, 180.3, lod(9, 5, 3, 2))]
        part('vez__binlids', 'Paint', solid(lid, 2503, 2520, 'flat'), last=2)
        if L == 0:
            rib = arc(k, 1418, 203, 184, 6) + arc(k, 1186, 184, 201, 6)
            part('vez__binribs', 'Paint', solid(rib, 2516, 2526, 'flat'))
            hinge = []
            for q in (186, 199):
                a, w = np.radians(q), a_((-k * np.sin(np.radians(q)), 0, np.cos(np.radians(q))))
                t = np.cross(w, Y)
                o = a_((0, 0, A)) + w * 1128
                hinge += [rod([o + (0, 2526, 0) - t * 46, o + (0, 2526, 0) + t * 46], 11, 8), hull_of([o + t * a_ + w * b + (0, h, 0) for a_ in (-32, 32) for b in (0, 60) for h in (2516, 2527)])]
                o = a_((0, 0, A)) + w * 1478                                # the hasp over the edge, with a padlock
                hinge += [hull_of([o + t * a_ + w * b + (0, h, 0) for a_ in (-20, 20) for b, h in ((-60, 2518), (-60, 2528), (2, 2528), (2, 2430), (-8, 2430))])]
                hinge += [hull_of([o + t * a_ + w * b + (0, h, 0) for a_ in (-17, 17) for b in (2, 18) for h in (2432, 2470)]), loop(s, [o + w * 10 + t * 13 * np.cos(c_) + (0, 2474 + 16 * np.sin(c_), 0) for c_ in np.arange(8) * np.pi / 4], 4, 5)]
            part('vez__binfittings', 'Paint', *hinge)
            part('vez__binstraps', 'Paint', *[solid([*arc(k, 1470, 205.6, 180, 9), *arc(k, 1476, 180, 205.6, 9)], y, y + 34, 'flat') for y in (1930, 2300)])
            part('vez__binbrackets', 'Paint', *[hull_of([(k * x, y + h, z) for x, z in ((556, A - 900), (600, A - 880), (556, A - 1160), (574, A - 1160)) for h in (-22, 22)]) for y in (2060, 2380)])

    # ---- the roof: the loader's hatch, a fan, hoods, eyes to lift it by
    x, z = LOADER[0], A + LOADER[1]
    m = lod(6, 3, 1, 1)
    oblong = lambda a, b, rr: r([(x - a, z - b), (x + a, z - b), (x + a, z + b), (x - a, z + b)], rr, m)      # noqa: E731
    part('vez__coaming', 'Paint', solid(oblong(314, 240, 96), TOP - 4, TOP + 14, 'flat'), last=2)
    part('vez__lid', 'Paint', solid(oblong(284, 208, 78), TOP + 10, TOP + 26, 'flat'), *([solid(oblong(256, 180, 62), TOP + 22, TOP + 36, 'flat')] if L < 2 else []), last=2)
    if L == 0:
        part('vez__lidfittings', 'Paint', *[q for d in (-112, 112) for q in (rod([(x + d + e, TOP + 32, z + 232) for e in (-44, 44)], 20, 10), hull_of([(x + d + a, TOP + h, zz) for a, zz in ((-30, 232), (30, 232), (-30, 60), (30, 60), (-16, 34), (16, 34)) for h in (30, 47)]),
                                                                        hull_of([(x + d + a, TOP + h, z + b) for a in (-38, 38) for b, h in ((226, 0), (226, 30), (276, 0), (268, 12))]))],
             rod([(x + a, TOP + h, z - 70) for a, h in ((-94, 32), (-94, 62), (-78, 76), (78, 76), (94, 62), (94, 32))], 11, 6))
        part('vez__lidbolts', 'Paint', *[nut(s, (x + d + e, TOP + 46, zz), Y, 10, 8) for d in (-112, 112) for e, zz in ((0, z + 170), (0, z + 90))], turned([(0, 30), (30, 30), (30, 44), (14, 50), (0, 50)], (x + 160, TOP, z - 130), Y, 12))
    if early:                                                               # the fan: a lid with six clips
        o = (523, TOP, A - 680)
        part('vez__fan', 'Paint', turned([(0, -4), (186, -4), (186, 10), (172, 14), (172, 30), (160, 40), (90, 46), (0, 47)] if L == 0 else [(0, -4), (180, -4), (168, 34), (0, 46)], o, Y, 28), last=2)
        if L == 0:
            part('vez__fanclips', 'Paint', *[hull_of([a_(o) + a_((np.sin(t), 0, np.cos(t))) * a + a_((np.cos(t), 0, -np.sin(t))) * b + (0, h, 0) for a, b, h in ((206, -13, -3), (206, 13, -3), (206, -13, 30), (206, 13, 30), (146, -9, 34), (146, 9, 34), (146, -9, 48), (146, 9, 48), (196, -13, 48), (196, 13, 48))]) for t in np.arange(6) * np.pi / 3 + 0.3],
                 rod([(o[0] + a, TOP + h, o[2]) for a, h in ((-52, 42), (-52, 70), (-38, 84), (38, 84), (52, 70), (52, 42))], 9, 6))
    else:
        o = (40, TOP, A + 120)
        part('vez__fan', 'Paint', turned([(0, -4), (172, -4), (172, 12), (150, 18), (146, 38), (170, 42), (178, 52), (170, 66), (110, 82), (0, 86)] if L == 0 else [(0, -4), (170, -4), (174, 54), (0, 84)], o, Y, 28), last=2)
        if L == 0:
            part('vez__fanclips', 'Paint', *[nut(s, (o[0] + 162 * np.sin(t), TOP + 11, o[2] + 162 * np.cos(t)), Y, 9, 8) for t in np.arange(8) * np.pi / 4])
        o = a_((525, roof(A + 420), A + 420))                               # the loader's periscope
        if L == 0:
            q = [(-106, -8), (-106, 58), (-88, 76), (88, 76), (106, 58), (106, -8), (93, -8), (93, 53), (82, 63), (-82, 63), (-93, 53), (-93, -8)]
            E, F_ = ([o + (a, b, e) for a, b in q] for e in (-64, 74))
            part('vez__scope', 'Paint', ringed(s, (E[:6], F_[:6]), (E[6:][::-1], F_[6:][::-1])))
            part('vez__scopeblock', 'Paint', block(s, o, (0, 0, 1), (-86, 86), (-10, 56), (-60, 48)))
            part('vez__scopeglass', 'Lens', block(s, o, (0, 0, 1), (-68, 68), (16, 46), (46, 52)))
        else:
            part('vez__scope', 'Paint', block(s, o, (0, 0, 1), (-104, 104), (-8, 74), (-62, 72)), last=2)
            if L == 1:
                part('vez__scopeglass', 'Dark', block(s, o, (0, 0, 1), (-74, 74), (14, 54), (64, 76)))
        # the tube for smoke charges
        part('vez__charger', 'Paint', turned([(0, -4), (84, -4), (84, 12), (66, 18), (60, 34), (0, 36)], (430, TOP, A - 640), Y, 18), last=1)
    if L < 2:
        q = s.side_wall(940) + (0, 2438, 0)
        eyes = ((q, s.SIDEWAY), (q * (-1, 1, 1), s.SIDEWAY * (-1, 1, 1)), ((0.0, 2538, A - s.R), a_((0, 0, -1.0))))
        part('vez__eyes', 'Paint', *[turned([(0, -4), (42, -4), (42, 8), (29, 14), (27, 56), (32, 62), (46, 66), (46, 86), (38, 92), (0, 94)] if L == 0 else [(0, -4), (32, -4), (32, 62), (46, 66), (44, 90), (0, 92)], q, n_, 14) for q, n_ in eyes])

    # ---- the walls: trunnions, vision slits behind thick glass, the escape hatch, a pistol port
    for k, _ in s.BOTH:
        n = s.SIDEWAY * (k, 1, 1)
        at = lambda ahead, y: (s.side_wall(ahead) + (0, y, 0)) * (k, 1, 1)                    # noqa: E731,B023
        part('vez__trunnions', 'Paint', turned([(0, -20), (112, -20), (112, 6), (100, 14), (78, 18), (66, 48), (56, 66), (40, 76), (0, 78)] if L == 0 else [(0, -20), (106, -20), (66, 46), (0, 78)], at(1266, g[1]), n, 24), last=2)
        part('vez__ports', 'Paint', turned([(0, -10), (92, -10), (92, 14), (84, 24), (70, 34), (0, 36)] if L == 0 else [(0, -10), (88, -10), (76, 32), (0, 36)], at(850, 2205), n, 24), last=2)
        if L == 0:
            T = s.flat(at(850, 2205), n)
            part('vez__portslits', 'Dark', T.solid([(-34, -6), (34, -6), (34, 6), (-34, 6)], 30, 38.5))
            part('vez__portbolts', 'Paint', *[nut(s, T.at(a, b, 30), n, 9, 9) for a, b in ((-46, 30), (46, 30), (-46, -30), (46, -30))])
        if early:                                                           # smoke dischargers: three tubes in a fan on a bracket
            o = at(760, 2420)
            fore = a_((-n[2], 0, n[0])) * k                                 # ahead along the wall
            fore *= np.sign(fore[2])
            if L < 2:
                part('vez__smokearms', 'Paint', *[hull_of([o + fore * a + n * b + (0, h, 0) for a, b in ((-92, -6), (92, -6), (70, 128), (-70, 128)) for h in (y, y + 9)]) for y in (-70, 10)],
                     hull_of([o + fore * a + n * b + (0, h, 0) for a in (-96, 96) for b in (-6, 9) for h in (-86, 34)]), hull_of([o + fore * a + n * b + (0, h, 0) for a in (-150, 150) for b in (112, 124) for h in (-60, 0)]))
                if L == 0:
                    part('vez__smokebolts', 'Paint', *[nut(s, o + fore * a + n * 8 + (0, h, 0), n, 12, 11) for a in (-78, 78) for h in (-52, 24)])
                    part('vez__smokewires', 'Dark', *[rod([o + fore * (-112 + 112 * i) + n * 130 + (0, -92, 0), o + fore * (-80 + 80 * i) + n * 86 + (0, -120, 0), o + fore * (-40 + 30 * i) + n * 30 + (0, -104, 0), o + n * 4 + fore * -20 + (0, -92, 0)], 5, 5) for i in range(3)])
                tubes, mouths = [], []
                for i in range(3):
                    p = o + n * (150 + 16 * i) + fore * (-112 + 112 * i) + (0, -44, 0)
                    to = n * 0.60 + a_((0, 0.80, 0)) + fore * (-0.42 + 0.42 * i)
                    tubes.append(turned([(0, -44), (20, -44), (24, -30), (40, -24), (50, -6), (50, 8), (47, 12), (47, 150), (51, 153), (51, 166), (43, 166), (43, 40), (0, 40)] if L == 0 else [(0, -40), (36, -28), (49, 0), (49, 166), (42, 166), (42, 80), (0, 80)], p, to, lod(18, 10, 8, 8)))
                    mouths.append(turned([(0, 60), (43, 60), (43, 82), (0, 86)], p, to, lod(16, 10, 8, 8)))
                part('vez__smoketubes', 'Paint', *tubes)
                part('vez__smokemouths', 'Dark', *mouths)
    x, z, n = s.wall(133)
    T = s.flat((x, 2200, z), n)
    t = np.cross(Y, n)
    part('vez__escape', 'Paint', turned([(0, -34), (276, -34), (276, 2), (262, 8), (256, 0), (252, 0), (252, 16), (240, 26), (0, 26)] if L == 0 else [(0, -30), (260, -30), (246, 22), (0, 24)], T.at(0, 0), n, 40), last=2)
    if L < 2:
        part('vez__escapehinge', 'Paint', hull_of([T.at(a, b, w) for a, b, w in ((-56, -170, 24), (56, -170, 24), (-44, -178, 58), (44, -178, 58), (-72, -262, 40), (72, -262, 40), (-72, -262, 78), (72, -262, 78))]),
             hull_of([T.at(a, b, w) for a in (-82, 82) for b, w in ((-268, -20), (-268, 60), (-304, 60), (-304, -20))]), rod([T.at(a, -272, 58) for a in (-104, 104)], 26, lod(12, 7, 6, 6)))
    if L == 0:
        part('vez__escapebolts', 'Paint', *[nut(s, T.at(a, b, 56), n, 16, 13) for a, b in ((-52, -292), (52, -292))], *[cone(s, T.at(230 * np.sin(q), 230 * np.cos(q), 24), n, 10, 6, 6) for q in np.arange(4) * np.pi / 2 + 0.785])
        part('vez__escapehandle', 'Paint', bow(s, T, 96, 80, 130, 62, 10, 'v'))
    if early:                                                               # the port for a machine pistol
        x, z, n = s.wall(-133)
        T = s.flat((x, 2200, z), n)
        part('vez__pistol', 'Paint', turned([(0, -24), (146, -24), (146, 16), (134, 24), (118, 26), (112, 34), (74, 38), (0, 38)] if L == 0 else [(0, -24), (140, -24), (128, 28), (0, 38)], T.at(0, 0), n, 28), last=2)
        if L == 0:
            part('vez__pistolbolts', 'Paint', *[nut(s, T.at(126 * np.sin(q), 126 * np.cos(q), 22), n, 13, 12) for q in np.arange(6) * np.pi / 3 + 0.5])
            part('vez__pistolslot', 'Dark', T.solid(r([(-19, -44), (19, -44), (19, 44), (-19, 44)], 18, 3), 34, 40.5))
    else:                                                                   # spare links on the walls, each on two hooks
        links, hooks = [], []
        for k, _ in s.BOTH:
            for q in (74, 82.2, 90.4, 98.6, 106.8) if k < 0 else (76, 84.2, 92.4, 100.6):
                x, z, n = s.wall(k * q)
                T = s.flat((x, 2212, z), n)
                if L < 3:
                    links += link(s, L, T, 0, 0, up=True, size=0.88)
                if L == 0:
                    hooks += [hull_of([T.at(a, y + b, w) for a in (-34, 34) for b in (-11, 11) for w in (-14, 14)]) for y in (-334, 334)]
                    hooks += [rod([T.at(e, y * 334, 8), T.at(e, y * 334, 56), T.at(e, y * 316, 62), T.at(e, y * 296, 56)], 8, 5) for e in (-22, 22) for y in (-1, 1)]
        part('vez__links', 'Track', *links, last=2)
        part('vez__linkhooks', 'Paint', *hooks, last=0)

    # ---- the commander's cupola
    at = a_((CUPOLA[0], TOP, A + CUPOLA[1]))
    C = 'Cylinder05'
    if early:                                                               # a drum with five slits
        drum = [(0, -10), (446, -10), (446, 4), (438, 10), (438, 150), (430, 158), (430, 172), (438, 178), (438, 256), (428, 270), (418, 280), (388, 282), (380, 272), (380, 256), (0, 256)] if L == 0 else [(0, -10), (436, -10), (436, 256), (418, 280), (384, 280), (378, 256), (0, 256)]
        body = turned(drum, at, Y, 48)
        if L < 2:
            for q in range(5):
                body += ' | cut(box(120,204,%s) | move(420,0,%s) | rot(0,0,%d) | move%s)' % (s.f(24), s.f(TOP + 100), 72 * q, s.pt((at[0], 0, at[2])))
            part(C + '__inside', 'Dark', turned([(376, 60), (384, 60), (384, 130), (376, 130)], at, Y, 32))
        part(C + '__drum', 'Paint', body)
        part(C + '__lid', 'Paint', turned([(0, 250), (312, 250), (312, 264), (300, 272), (292, 272), (286, 282), (0, 286)] if L == 0 else [(0, 250), (308, 250), (290, 280), (0, 286)], at, Y, 40), last=2)
        if L == 0:
            E = lambda a, h, b: at + (a, h, b)                              # noqa: E731
            part(C + '__arm', 'Paint', hull_of([E(a, h, b) for a, b in ((36, 330), (96, 330), (48, 60), (84, 60), (54, 10), (78, 10)) for h in (282, 306)]), rod([E(66 + d, 312, 340) for d in (-74, 74)], 22, 12),
                 *[hull_of([E(66 + a * 78 + b, h, c_) for b in (-13, 13) for h, c_ in ((258, 316), (258, 392), (328, 324), (328, 358))]) for a in (-1, 1)],
                 rod([E(-6, 322, 330), E(-20, 318, 120)], 17, 10), rod([E(-22, 318, 110), E(-26, 314, -30)], 10, 8))
            part(C + '__lidhandle', 'Paint', rod([E(a, h, -170) for a, h in ((-150, 282), (-150, 312), (-134, 326), (-26, 326), (-10, 312), (-10, 282))], 10, 6), turned([(0, 282), (24, 282), (24, 300), (0, 304)], at + (150, 0, -90), Y, 12))
            part(C + '__drumbolts', 'Paint', *[nut(s, E(404 * np.sin(q), 280, 404 * np.cos(q)), Y, 9, 5) for q in np.arange(12) * np.pi / 6 + 0.26], *[nut(s, E(240 * np.sin(q), 283, 240 * np.cos(q)), Y, 10, 7) for q in (2.2, 2.7, 3.6, 4.1)])
            part(C + '__drumweld', 'Paint', loop(s, [E(446 * np.sin(q), 1, 446 * np.cos(q)) for q in np.arange(40) * np.pi / 20], 9, 5))
    else:                                                                   # a cast dome with seven periscopes under hoods
        part(C + '__drum', 'Paint', turned([(0, -10), (446, -10), (450, 10), (446, 44), (430, 78), (398, 110), (352, 140), (340, 150), (338, 176), (326, 190), (300, 194), (0, 194)] if L < 2 else [(0, -10), (446, -10), (430, 80), (330, 190), (0, 194)], at, Y, 44))
        part(C + '__lid', 'Paint', turned([(0, 186), (268, 186), (270, 200), (252, 212), (160, 222), (0, 226)], at, Y, 32), last=2)
        hoods, glass = [], []
        for i in range(7):
            q = 2 * np.pi * i / 7
            w = a_((np.sin(q), 0, np.cos(q)))
            p = at + w * 270 + (0, 70, 0)
            if L == 0:
                E = [(-92, 0), (-92, 72), (-74, 92), (74, 92), (92, 72), (92, 0), (68, 0), (68, 58), (58, 70), (-58, 70), (-68, 58), (-68, 0)]
                u = np.cross(Y, w)
                a, b = ([p + u * c_ + a_(Y) * h + w * e for c_, h in E] for e in (0, 170))
                hoods.append(ringed(s, (a[:6], b[:6]), (a[6:][::-1], b[6:][::-1])))
                glass.append(block(s, p, w, (-70, 70), (-10, 72), (0, 128)))
            elif L == 1:
                hoods.append(block(s, p, w, (-92, 92), (-10, 90), (0, 168)))
                glass.append(block(s, p, w, (-62, 62), (10, 66), (160, 171)))
            elif L == 2:
                hoods.append(block(s, p, w, (-92, 92), (-10, 94), (0, 165)))
        part(C + '__hoods', 'Paint', *hoods, last=2)
        part(C + '__glasses', 'Dark', *glass, last=1)
        if L < 2:                                                           # the rail for a machine gun against aircraft
            part(C + '__rail', 'Paint', turned([(356, 176), (396, 176), (396, 198), (356, 198)], at, Y, 40))
        if L == 0:
            E = lambda a, h, b: at + (a, h, b)                              # noqa: E731
            part(C + '__lidhandle', 'Paint', rod([E(a, h, 60) for a, h in ((-60, 218), (-60, 246), (-44, 260), (44, 260), (60, 246), (60, 218))], 10, 6), turned([(0, 216), (52, 216), (52, 232), (0, 238)], at + (0, 0, -110), Y, 14))
            part(C + '__lidarm', 'Paint', turned([(0, 170), (46, 170), (46, 226), (30, 236), (0, 236)], at + (-296, 0, -150), Y, 14), hull_of([E(a, h, b) for a, b in ((-326, -160), (-276, -190), (-190, -60), (-160, -110)) for h in (214, 236)]))

    # ================= the gun
    to = (0, 0, 1)
    K = 'Barr01'
    q = [(x, y, z) for x, a, b in ((705, 236, 0), (690, 262, 14), (0, 262, 14)) for y in (-a, a) for z in (95, 180 + b)] + [(x, y, 222) for x in (668, 0) for y in (-222, 222)]
    part(K + '__plate', 'Paint', hull_of([(k * x, g[1] + y, g[2] + z) for x, y, z in q for k in (1, -1)]))
    m = lod(44, 24, 12, 8)
    ring = lambda a, b, e: ['(%s,%s)' % (s.f(a * np.sign(np.cos(t)) * abs(np.cos(t)) ** e), s.f(b * np.sign(np.sin(t)) * abs(np.sin(t)) ** e)) for t in np.arange(m) * 2 * np.pi / m]      # noqa: E731
    steps = ((214, 452, 214, 0.40), (226, 446, 212, 0.42), (246, 420, 210, 0.50), (272, 344, 208, 0.66), (296, 276, 206, 0.84), (316, 238, 204, 0.96), (330, 222, 202, 1.0), (346, 214, 196, 1.0))
    loft = ','.join('(%s,[%s])' % (s.f(h), ','.join(ring(a, b, e))) for h, a, b, e in (steps if L == 0 else steps[::2] + steps[-1:]))
    part(K + '__boss', 'Paint', 'loft([%s]) | rot(90,0,90) | move%s' % (loft, s.pt(g)))
    part(K + '__collars', 'Paint', turned([(0, 326), (220, 326), (220, 350), (212, 359), (198, 362), (190, 396), (184, 402), (182, 440), (166, 446), (160, 480), (152, 486), (0, 486)] if L == 0 else [(0, 326), (220, 326), (218, 354), (190, 400), (160, 486), (0, 486)], g, to, 36))
    if L == 0:
        part(K + '__collarbolts', 'Paint', *[cone(s, a_(g) + (238 * np.sin(q), 190 * np.cos(q), 300), (0.35 * np.sin(q), 0.35 * np.cos(q), 1), 22, 34, 8) for q in (0.75, 1.57, 2.39, 3.89, 4.71, 5.53)],
             *[nut(s, a_(g) + (a * 620, b * 170, 221), to, 16, 12) for a in (-1, 1) for b in (-1, 1)])
    eyes = ((-438, 34), (-372, 30), (440, 34)) if early else ((-405, 34), (440, 34))
    if L < 2:                                                               # a cast step round the telescope's openings
        P = lambda x, y, w: a_(g) + (x, y, 222 + w)                         # noqa: E731
        part(K + '__eyepad', 'Paint', bevelled(P, -4, 14, 12, -512, -300, -78, 90), bevelled(P, -4, 10, 9, 376, 504, -58, 70))
        part(K + '__eyes', 'Paint', *[turned([(q_, 0), (q_ + 15, 0), (q_ + 15, 12), (q_ + 8, 20), (q_, 20)], (x, g[1] + 6, g[2] + 224), to, 18) for x, q_ in eyes])
        part(K + '__coax', 'Steel', turned([(0, 10), (15, 10), (15, 78), (7, 78), (7, 64), (0, 64)], (440, g[1] + 6, g[2] + 226), to, 10))
    part(K + '__holes', 'Dark', *[turned([(0, 0), (q_ + 2, 0), (q_ + 2, lod(13, 13, 20, 20)), (0, lod(13, 13, 20, 20))], (x, g[1] + 6, g[2] + 226), to, 14) for x, q_ in eyes], last=2)
    K = 'BARREL02_00'
    sleeve = [(0, 300), (144, 300), (144, 1150), (149, 1156), (149, 1192), (140, 1206), (126, 1216), (110, 1222), (107, 1240), (104, 1978), (98, 1990), (86, 2004), (83, 2020), (72, 3540), (72, 3556), (80, 3560), (80, 3592), (0, 3592)] if L == 0 else \
        [(0, 300), (144, 300), (144, 1196), (107, 1226), (104, 1986), (83, 2012), (72, 3590), (0, 3590)]
    part(K + '__tube', 'Paint', turned(sleeve, g, to, 36))
    F0, F1 = 3588.0, 4120.0
    brake = [(0, F0), (76, F0), (78, 3640), (84, 3672), (102, 3718), (126, 3768), (143, 3806), (149, 3834), (149, 3852), (141, 3872), (130, 3884), (127, 3910), (128, 4010), (133, 4046), (133, 4070), (126, 4096), (110, 4114), (96, F1), (62, F1), (62, 4052), (0, 4052)] if L == 0 else \
        [(0, F0), (76, F0), (84, 3672), (149, 3830), (128, 3884), (132, 4070), (100, F1), (62, F1), (62, 4052), (0, 4052)]
    body = turned(brake, g, to, 36)
    if L < 2:
        X = lambda P_: hull_of([(e, g[1] + y, g[2] + z) for e in (-300, 300) for z, y in P_])         # noqa: E731
        body += ' | cut(%s)' % X([(3896, -44), (3910, -60), (4022, -60), (4036, -44), (4036, 44), (4022, 60), (3910, 60), (3896, 44)])
        body += ' | cut(%s)' % X([(3694, -26), (3706, -40), (3800, -66), (3814, -54), (3814, 54), (3800, 66), (3706, 40), (3694, 26)])
        part(K + '__brakebore', 'Dark', turned([(0, 3640), (52, 3640), (52, 4058), (0, 4058)], g, to, 18))
        part(K + '__bore', 'Dark', turned([(0, 4048), (62, 4048), (62, 4056), (0, 4056)], g, to, 18))
    part(K + '__brake', 'Paint', body)
    if L == 2:
        part(K + '__brakeholes', 'Dark', box(-134, 134, g[1] - 48, g[1] + 48, g[2] + 3900, g[2] + 4030))
    if L == 0:
        part(K + '__brakescrews', 'Paint', *[nut(s, a_(g) + (82 * np.sin(q), 82 * np.cos(q), 3576), (np.sin(q), np.cos(q), 0), 9, 6) for q in (0.8, 2.4, 3.9, 5.5)])


def gear(s, L, part, kind):
    """The wheels, each about its axle; X from the tank's middle, for the right hand side."""
    turned, solid = s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    early = kind == 'early'
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    W = s.WHEEL
    n0, n1, few = lod(48, 20, 12, 10), lod(40, 16, 10, 8), lod(26, 12, 8, 8)      # sides of the outer wheels, of those half hidden, of what is behind them
    ring = lambda x, r_, m, size, turn=0.0: [nut(s, (x, r_ * np.cos(t), r_ * np.sin(t)), X, *size) for t in np.arange(m) * 2 * np.pi / m + turn]       # noqa: E731
    plain = lambda x, w: turned([(0, x + 26), (300, x + 18), (374, x + 6), (374, x + w - 6), (300, x + w - 18), (0, x + w - 26)] if L == 0 else [(0, x + 20), (374, x + 8), (374, x + w - 8), (0, x + w - 20)], O, X, 16, few)       # noqa: E731
    # ---- the outer ones (axles 1, 3, 5, 7)
    part('WHO__tyres', 'Rubber', tyre(s, L, 1661, 84, n0))
    part('WHO__dish', 'Wheel', *dish(s, L, 1745, n0, kind))
    part('WHO__middle', 'Rubber', *([tyre(s, L, 1225, 91, few), tyre(s, L, 1322, 94, few)] if L == 0 else [turned([(0, 1229), (W, 1229), (W, 1412), (0, 1412)], O, X, 16, few)]))
    part('WHO__inner', 'Wheel', plain(1225, 91), plain(1322, 94), turned([(0, 1390), (92, 1390), (92, 1560), (104, 1566), (104, 1650), (0, 1650)], O, X, 16, 16), last=0)
    # ---- the inner ones (2, 4, 6)
    part('WHI__tyres', 'Rubber', tyre(s, L, 1452, 93, n1))
    part('WHI__dish', 'Wheel', *dish(s, L, 1545, n1, kind))
    part('WHI__middle', 'Rubber', tyre(s, L, 1096, 91, few), last=1)
    part('WHI__inner', 'Wheel', plain(1096, 91), turned([(0, 1180), (92, 1180), (92, 1440), (0, 1440)], O, X, 14, 14), last=1)
    if L == 0:
        for f_, x in (('WHO', 1745), ('WHI', 1545)):
            if early:
                part(f_ + '__bolts', 'Wheel', *[turned([(0, -3), (21, -3), (21, 4), (0, 4)], (x - 50, 132 * np.cos(t), 132 * np.sin(t)), X, 12) for t in np.arange(6) * np.pi / 3 + 0.3], *ring(x - 46, 132, 6, (14, 13), 0.3), *ring(x - 2, 359, 6, (9, 5), 0.1))
            else:
                part(f_ + '__bolts', 'Wheel', *ring(x - 2, 358, 24, (10, 8)), *ring(x - 47, 139, 12, (13, 12), 0.13), *ring(x - 12, 62, 6, (8, 7)))

    # ---- the sprocket: two rings of 20 teeth screwed on a wheel of ten spokes
    r1 = s.SPROCKET
    teeth = lambda *q: [(r_ * np.sin(np.radians(i * 18 + d)), r_ * np.cos(np.radians(i * 18 + d))) for i in range(20) for r_, d in q]       # noqa: E731
    tooth = teeth((376, -7.4), (392, -5.2), (420, -3.4), (r1 - 4, -2.0), (r1, -1.0), (r1, 1.0), (r1 - 4, 2.0), (420, 3.4), (392, 5.2), (376, 7.4)) if L == 0 else teeth((378, -8), (r1, -1.6), (r1, 1.6), (378, 8))
    if L < 2:
        hole = s.circle(0, 0, 312, lod(40, 20, 0, 0))
        part('SPR__rings', 'Wheel', solid(tooth, 1502, 1530, 'side', [hole]), solid(tooth if L == 0 else teeth((378, -8), (r1, 0)), 1135, 1163, 'side'))
        holes = []
        for i in range(10):
            q = [(196, -8.5), (212, -11), (284, -13.4), (298, -12.0), (302, 0), (298, 12.0), (284, 13.4), (212, 11), (196, 8.5), (190, 0)] if L == 0 else [(194, -10), (300, -12), (300, 12), (194, 10)]
            holes.append([(r_ * np.sin(np.radians(i * 36 + d)), r_ * np.cos(np.radians(i * 36 + d))) for r_, d in q])
        part('SPR__spokes', 'Wheel', solid(s.circle(0, 0, 334, lod(40, 20, 0, 0)), 1478, 1500, 'side', holes))
    else:
        part('SPR__rings', 'Wheel', solid(s.circle(0, 0, 428, lod(0, 0, 14, 10)), 1500, 1530, 'side'))
    if L == 0:                                                              # each spoke has a rib along its middle, the wheel a rim
        part('SPR__ribs', 'Wheel', *[hull_of([(x, r_ * np.cos(t) + e * w * np.sin(t), r_ * np.sin(t) - e * w * np.cos(t)) for r_, x, w in ((170, 1470, 16), (170, 1524, 13), (314, 1470, 11), (314, 1506, 9)) for e in (-1, 1)]) for t in (np.arange(10) + 0.5) * np.pi / 5],
             turned([(300, 1480), (326, 1480), (326, 1536), (318, 1541), (308, 1541), (300, 1534)], O, X, 40))
        part('SPR__bolts', 'Wheel', *ring(1529, 350, 20, (13, 12), np.pi / 20), *ring(1569, 118, 5, (21, 20), 0.2), *ring(1523, 176, 10, (11, 11)))
    part('SPR__hub', 'Wheel', turned([(0, 1470), (192, 1470), (192, 1518), (186, 1525), (164, 1527), (158, 1540), (152, 1562), (144, 1570), (62, 1574), (56, 1584), (0, 1586)] if L == 0 else [(0, 1470), (188, 1470), (188, 1524), (156, 1530), (146, 1570), (0, 1584)], O, X, 32))
    part('SPR__drum', 'Wheel', turned([(0, 1160), (318, 1160), (318, 1182), (230, 1204), (212, 1224), (212, 1440), (240, 1470), (0, 1470)] if L == 0 else [(0, 1160), (318, 1160), (212, 1210), (212, 1480), (0, 1480)], O, X, 16, few), last=1)
    # ---- the idler
    r = s.IDLER
    part('IDL__disc', 'Wheel', turned([(0, 1540), (r, 1540), (r, 1618), (r - 8, 1628), (r - 26, 1628), (r - 34, 1620), (214, 1594), (148, 1584), (0, 1584)] if L == 0 else [(0, 1556), (r, 1556), (r, 1626), (180, 1588), (0, 1588)], O, X, 16, lod(40, 18, 10, 8)))
    part('IDL__hub', 'Wheel', turned([(0, 1584), (134, 1584), (134, 1604), (126, 1614), (84, 1618), (76, 1636), (62, 1642), (0, 1644)] if L == 0 else [(0, 1586), (130, 1586), (126, 1612), (70, 1640), (0, 1642)], O, X, 24), last=2)
    if L == 0:
        part('IDL__ribs', 'Wheel', *[hull_of([(x, r_ * np.cos(t) + e * np.sin(t), r_ * np.sin(t) - e * np.cos(t)) for r_, x in ((126, 1580), (126, 1604), (262, 1580), (262, 1618)) for e in (-7, 7)]) for t in np.arange(10) * np.pi / 5])
        part('IDL__bolts', 'Wheel', *ring(1615, 106, 8, (12, 12)))
    part('IDL__drum', 'Wheel', turned([(0, 1240), (r - 6, 1240), (r, 1248), (r, 1384), (r - 6, 1392), (0, 1392)], O, X, 16, few), turned([(0, 1390), (120, 1390), (120, 1544), (0, 1544)], O, X, 16, 14), last=1)
