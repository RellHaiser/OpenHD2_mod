"""The list of parts of the Panzer III Ausf. E (tools/panzer3_source.py has its measures and explains the axes; X right, Y up, Z ahead, mm).

What it has in common with the Ausf. J (the sides of the turret, the running gear, the fenders, the tools) is drawn by panzer3j_parts.py with this tank's measures.
"""
import numpy as np

a_ = np.array
HATCHES = (118, 772), (-786, -22)                        # the hatches in the glacis, across
PADS = (561, 320, -205, -595)                            # their hinges: X; a row behind, a row ahead
INTAKE = (-553.0, -1570.0)                               # the boxes with the engine's air gratings, along
MUFFLER = (806.0, -2296.0)
PIPE = (742.0, 486.0, -2318.0)                           # the exhausts' mouths
STAYS = 1550.0, 680.0, -590.0, -1610.0                   # the tubes that hold the fenders
NOSEBOLTS = [(x, 1055) for x in (-843, -423, 0, 423, 843)] + [(x, 912) for x in (-480, -160, 160, 480)]                     # X, Y
LOWBOLTS = [(x, 365) for x in (-850, -510, -170, 170, 510, 850)] + [(x, 757) for x in (0,)]
REARBOLTS = [(x, 478) for x in (-880, -560, -240, 80, 400, 720)]
IRONS = (-905, -110), (110, 905)                         # the angle irons across the rear
COVERS = (-640, -235), (235, 640)                        # the covers over the brakes, in the lower nose plate


def raised(s, T, m, w, h, r, up, slope, n):
    """A cover on the wall T round the point m, w wide and h high, its rim sloping by `slope` between the two heights `up`."""
    q = [s.rect(T, m, w - 2 * d, h - 2 * d, *((r, n) if n else ())) for d in (0, slope)]
    return s.hull_of([T.at(*p, e) for p_, e in zip(q, up) for p in p_])


import panzer3j_parts as j              # noqa: E402  (here, because that file takes `raised` from this one)


def hull(s, L, part, kind):
    box, turned, solid = s.box, s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, W, D = s.TUB, s.UPPER, s.DECK
    fz = s.front_z
    side = lambda P, x0, x1, *h: [solid(P, *sorted((k * x0, k * x1)), 'side', *h) for k, _ in s.BOTH]               # noqa: E731

    # ================= plates
    upper = solid([(fz(1160), 1160), (fz(D), D), *s.AFT, (-2205, 1160)], -W, W, 'side')
    if L == 0:                                                              # the front plate's upper edge has four notches
        upper += ''.join(' | cut(%s)' % box(x0, x1, D - 17, D + 20, fz(D) - 34, fz(D) + 20) for x0, x1 in ((834, 925), (285, 345), (-130, -77), (-818, -765)))
    part('telo__upper', 'Paint', upper)
    r0, r1 = s.REAR
    tub = solid([s.FOOT, s.BEND, s.KNEE, s.CHIN, (-1870, s.FLOOR), r1, r0, (r0[0], 1185), (fz(1185), 1185)], -B, B, 'side')
    if L < 2:                                                               # the nose's corners stand back behind the towing shackles
        tub += ''.join(' | cut(%s)' % solid([(2430, 949), (2800, 949), (2800, 688), (2472, 688)], *sorted((k * 690, k * 960)), 'side') for k, _ in s.BOTH)
    part('telo__tub', 'Paint', tub)
    # the plate that hangs down behind: the cooling air goes out under it
    a, b = s.AFT[-1], s.OVER
    part('telo__overhang', 'Paint', solid([(a[0] + 40, 1192), (a[0] + 4, 1192), b, (b[0] + 24, b[1] - 2), (a[0] + 40, 1130)], -W + 8, W - 8, 'side'), *side([(r0[0] + 20, 1185), (a[0] + 2, 1185), (b[0] + 8, b[1] + 4), (r0[0] + 20, 866)], B - 34, B + 1))
    if L == 0:
        part('telo__welds', 'Paint', *[s.rod([(k * W, y, fz(y) - 2) for y in (1196, D - 2)], 8, 5) for k, _ in s.BOTH], *[s.rod([(k * (W - 1), 1299, -2172), (k * (W - 1), 1192, -2211)], 8, 5) for k, _ in s.BOTH],
             s.rod([(-W + 4, 1300, -2171), (W - 4, 1300, -2171)], 7, 5))
        # splash strips on the roof, ahead of the turret
        part('telo__roofstrips', 'Paint', *[s.hull_of([(k * x, y, z) for x, z in ((4, 1356), (640, 1356)) for y, d in ((D - 3, 26), (D + 40, 5)) for z in (z - d, z + d)]) for k, _ in s.BOTH],
             *[s.hull_of([(k * (x + e * 0.8), y, z + e * 0.6) for x, z in ((640, 1350), (890, 1010)) for y, d in ((D - 3, 26), (D + 40, 5)) for e in (-d, d)]) for k, _ in s.BOTH])

    # ================= the hull's sides
    j.fittings(s, L, part, s.ESCAPE)
    for k, _ in s.BOTH:                                                     # the vision ports beside the driver and the radio operator
        P = s.Plate([(k * W, 1200, 1052), (k * W, 1200, 1411), (k * W, 1368, 1411)], (k * 2000, 1280, 1200))
        out = P.at(0, 0, 1) - P.at(0, 0, 0)
        m = a_((k * W, 1284, 1232), float)
        part('telo__sidevisors', 'Paint', raised(s, P, m, 356, 168, 30, (16, 38), 12, lod(3, 1, 0, 0)), last=2)
        part('telo__sideslits', 'Dark', P.solid(s.rect(P, m + (0, -7, -22), 136, 11), 34, 41), last=1)
        if L == 0:
            part('telo__visorbolts', 'Paint', *[j.cone(s, a_((k * W, 1392, z), float), out, 15, 15) for z in (1210, 1345)])
            part('telo__sidevisors', 'Paint', P.solid(s.rect(P, m, 380, 190, 36, 2), -3, 5))
    # ================= running gear and fenders
    j.suspension(s, L, part)
    j.fenders(s, L, part, kind, stays=(), angle=(-2150, 1700), notek=1990, lamp=1960, tail=-2070)
    y = s.FENDER + 14
    for k, name in ((1, 'Loft04'), (-1, 'Loft05')):
        for z in STAYS:                                                     # tubes straight across, their inner end a little higher
            q = s.fender_y(z)
            a, b = a_((k * (W + 4), q + 48, z), float), a_((k * (s.OUTER - 44), q + 21, z), float)
            part(name + '__stays', 'Paint', s.rod([a, b], 21, lod(10, 6, 4, 4)), last=1)
            if L == 0:
                part(name + '__stays', 'Paint', s.hull_of([(b[0] + k * dx, q + h, z + dz) for dx in (-58, 20) for dz in (-30, 30) for h in (-2, 8)]),
                     s.hull_of([(k * (W + dx), a[1] + dy, z + dz) for dx, e in ((-3, 1.0), (13, 0.72)) for dy in (-34 * e, 34 * e) for dz in (-34 * e, 34 * e)]))
                part(name + '__staybolts', 'Paint', *[j.nut(s, a_((b[0] - k * 46, q + 8, z + e)), (0, 1, 0), 8, 7) for e in (-21, 21)])
    # the horn on the right
    q = s.fender_y(1960)
    p = (1130, q + 66, 1960)
    part('telo__horn', 'Paint', horn(s, L, p), box(p[0] - 11, p[0] + 11, q - 2, q + 30, p[2] - 50, p[2] - 20), last=1)


def horn(s, L, p):
    return s.turned([(0, -66), (24, -64), (38, -52), (44, -18), (60, 6), (62, 16), (52, 18), (40, 6), (0, 4)] if L == 0 else [(0, -66), (38, -52), (62, 12), (0, 6)], p, (0, 0, 1), 13)


def front(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    W, D = s.UPPER, s.DECK
    fz = s.front_z
    F = s.Plate([(-W, 1130, fz(1130)), (W, 1130, fz(1130)), (W, D, fz(D)), (-W, D, fz(D))], (0, 1300, 4000))
    out = F.at(0, 0, 1) - F.at(0, 0, 0)
    n = lod(3, 1, 0, 0)

    # ---- the driver's visor: two thick slides between two cheeks, the upper one raised
    x = s.DRIVER
    bar = lambda P, w, c_=0: hull_of([(x + e * (w - (c_ if z > 40 else 0)), y, fz(y) + z) for z, y in P for e in (-1, 1)])            # noqa: E731
    part('telo__visor', 'Paint', bar([(-6, 1264), (64, 1266), (74, 1276), (74, 1304), (54, 1346), (20, 1362), (-6, 1362)], 276, 10))
    part('telo__visor', 'Paint', bar([(-6, 1150), (30, 1150), (62, 1178), (62, 1228), (52, 1236), (-6, 1236)], 276, 10))
    part('telo__visorslit', 'Dark', hull_of([(x + e * 268, y, fz(y) + z) for e in (-1, 1) for y in (1230, 1270) for z in (-5, 26)]), last=2)
    if L < 2:
        part('telo__visorcheeks', 'Paint', *[hull_of([(x + k * (276 + a), y, fz(y) + z) for a, y0, y1, z in ((0, 1140, 1372, -4), (46, 1140, 1372, -4), (0, 1146, 1366, 42), (34, 1152, 1360, 42)) for y in (y0, y1)]) for k, _ in s.BOTH])
    if L == 0:
        part('telo__visorglass', 'Lens', hull_of([(x + e * 118, y, fz(y) + z) for e in (-1, 1) for y in (1238, 1262) for z in (20, 31)]))
        part('telo__visorbolts', 'Paint', *[j.cone(s, F.on(x=x + k * 297, y=y) + out * 40, out, 14, 15) for k, _ in s.BOTH for y in (1180, 1332)])
    # above it the cover with the two holes for his periscope; a rain channel
    m = F.on(x=-478, y=1408)
    part('telo__scopeplate', 'Paint', raised(s, F, m, 226, 76, 26, (4, 14), 7, lod(3, 1, 0, 0)), last=1)
    part('telo__scopeholes', 'Dark', *[turned([(0, 8), (11, 8), (11, 14.5), (0, 14.5)], F.on(x=-478 + a, y=1408), out, 12) for a in (-33, 33)], last=0)
    if L == 0:
        part('telo__raingutter', 'Paint', rod([F.on(x=x + a, y=y) + out * 5 for a, y in ((-330, 1374), (-312, 1390), (-262, 1393)) ], 7, 5), rod([F.on(x=x + a, y=y) + out * 5 for a, y in ((126, 1393), (292, 1393), (330, 1374))], 7, 5))

    # ---- the ball mount with the machine gun
    g = F.on(x=s.GUNNER, y=s.MG[1])
    cut = lambda w, h, a, b: F.solid(s.rect(F, g, w, h, *((26, n) if n else ())), a, b)              # noqa: E731
    frame = raised(s, F, g, 322, 268, 62, (10, 58), 30, lod(4, 2, 1, 0))
    part('telo__mgframe', 'Paint', frame + (' | cut(%s)' % cut(178, 140, 22, 90) if L < 2 else ''))
    if L == 0:
        part('telo__mgframe', 'Paint', F.solid(s.rect(F, g, 348, 294, 70, 4), -4, 9))
        part('telo__mgbolts', 'Paint', *[j.cone(s, F.on(x=s.GUNNER + a * 128, y=s.MG[1] + b * 100) + out * 30, out + (a * 0.5, b * 0.5, 0), 12, 15) for a in (-1, 1) for b in (-1, 1)])
    part('telo__mgport', 'Dark', cut(177, 139, 20, 25), last=1)
    part('telo__mgball', 'Paint', 'sphere(66,segs=%d) | move%s' % (lod(14, 10, 6, 6), s.pt(g + out * 20)), last=1)

    # ---- the glacis: two hatches, each in two leaves that open ahead and back
    G = s.Plate([(-900, *s.FOOT[::-1]), (900, *s.FOOT[::-1]), (900, *s.BEND[::-1]), (-900, *s.BEND[::-1])], (0, 5000, 2000))
    up = G.at(0, 0, 1) - G.at(0, 0, 0)
    for x0, x1 in HATCHES:
        for z0, z1, r in ((1842, 2050, (30, 30, 4, 4)), (2054, 2252, (4, 4, 44, 44))):
            q = [G.uv(G.on(x=X, z=z)) for X, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
            part('telo__hatches', 'Paint', G.solid(s.c.rounded(q, r, lod(3, 1, 0, 0)), -4, 8), last=1)
    for X in PADS:
        part('telo__pads', 'Paint', *[t for z in (1838, 2254) for t in j.hinge(s, 1, G, G.on(x=X, z=z), 140, 46, [])], last=1)
        if L == 0:
            part('telo__padbolts', 'Paint', *[j.cone(s, G.on(x=X + a * 42, z=z + b * 30) + up * 8, up, 14, 9, 7) for z in (1838, 2254) for a in (-1, 1) for b in (-1, 1)])
    if L < 2:
        part('telo__pads', 'Paint', *[hull_of([G.on(x=X + a * 62 * e, z=1792 + b * 34 * e) + up * h for a in (-1, 1) for b in (-1, 1) for e, h in ((1.0, -3), (1.0, 5), (0.68, 26))]) for X in (822, 50, -850)])
    if L == 0:
        p = G.on(x=450, z=2100)
        part('telo__glacisbars', 'Paint', hull_of([p + (a * (54 + e), 0, b * (11 + e)) + up * h for a in (-1, 1) for b in (-1, 1) for e, h in ((0, -3), (0, 22), (6, 6))]),
             rod([G.on(x=-418 + d, z=2100) + up * h for d, h in ((-62, 0), (-58, 44), (58, 44), (62, 0))], 8, 6))
        part('telo__hatchlocks', 'Paint', *[turned([(0, 5), (16, 5), (16, 14), (0, 15)], G.on(x=X, z=2014), up, 10) for X in (190, 690, -110, -700)])

    # ---- the nose: bolts, the covers over the brakes, the shackles in their corners
    N = s.Plate([(-900, *s.BEND[::-1]), (900, *s.BEND[::-1]), (900, *s.KNEE[::-1]), (-900, *s.KNEE[::-1])], (0, 2000, 4000))
    Q = s.Plate([(-900, *s.KNEE[::-1]), (900, *s.KNEE[::-1]), (900, *s.CHIN[::-1]), (-900, *s.CHIN[::-1])], (0, 300, 9000))
    no, qo = (P.at(0, 0, 1) - P.at(0, 0, 0) for P in (N, Q))
    many = {'': 9, 'winter': 7}.get(kind, 0)                                # spare links across the nose
    hidden = lambda q: abs(q) < many * 63 + 40                              # noqa: E731
    for a, b in COVERS:
        q = [Q.uv(Q.on(x=X, y=y)) for X, y in ((a, 520), (b, 520), (b, 812), (a, 812))]
        part('telo__nosecovers', 'Paint', Q.solid(s.c.rounded(q, 46, lod(3, 1, 0, 0)), -4, 9), last=1)
    if L < 2:
        m = lod(6, 5, 5, 5)
        part('telo__nosebolts', 'Paint', *[j.cone(s, N.on(x=X, y=y), no, 20, 22, m) for X, y in NOSEBOLTS if not hidden(X)], *[j.cone(s, Q.on(x=X, y=y), qo, 19, 20, m) for X, y in LOWBOLTS])
    if L == 0:
        part('telo__nosebolts', 'Paint', *[j.nut(s, Q.on(x=X, y=y) + qo * 9, qo, 12, 10) for a, b in COVERS for X in (a + 34, (a + b) / 2, b - 34) for y in (548, 784)])
    for k, _ in s.BOTH:
        X = lambda *v: sorted(k * x for x in v)                             # noqa: E731,B023
        # the casting in the corner: a curved back, two strong ribs with the pin between them
        part('telo__shackles', 'Paint', solid([(2425, 938), (2500, 926), (2560, 868), (2596, 800), (2604, 716), (2590, 690), (2460, 690)], *X(706, 918), 'side'), last=2)
        rib = [(2490, 906), (2540, 902), (2610, 838), (2680, 790), (2724, 748), (2732, 712), (2712, 680), (2672, 668), (2590, 684), (2480, 690)]
        part('telo__brackets', 'Paint', *[solid(rib, *X(x0, x1), 'side') for x0, x1 in ((744, 770), (856, 882))], last=1)
        if L == 0:
            part('telo__pins', 'Paint', turned([(0, 708), (30, 708), (30, 722), (21, 724), (21, 904), (0, 906)], (0, 721, 2690), (k, 0, 0), 12), rod([(k * 900, 738, 2690), (k * 914, 704, 2692)], 6, 6),
                 rod([(k * 712, 721, 2706), (k * 702, 690, 2718), (k * 704, 652, 2706), (k * 714, 628, 2690)], 7, 6))
            # the bolts of the casting: two with round heads, a tall one between them; the gussets beside the ribs
            part('telo__shacklebolts', 'Paint', *[turned([(0, -6), (27, -6), (24, 10), (13, 20), (0, 23)], (k * x, 892, 2536), (0, 0.72, 0.69), 10) for x in (766, 860)],
                 turned([(0, -8), (20, -8), (20, 14), (15, 16), (15, 34), (18, 36), (18, 52), (0, 54)], (k * 813, 904, 2526), (0, 0.80, 0.60), 8))
            part('telo__brackets', 'Paint', *[hull_of([(k * (x + e * q), y, z) for q, y, z in ((0, 800, 2610), (0, 690, 2640), (0, 690, 2590), (34, 696, 2596), (20, 760, 2596))]) for x, e in ((745, -1), (881, 1))])

    # ---- headlamps on their posts, on the nose
    for k, name in ((-1, 'Cylinder06'), (1, 'Cylinder51')):
        p = (k * 800, 1156, 2486)
        P = [(0, -98), (30, -93), (58, -70), (74, -26), (77, 20), (85, 22), (85, 42), (76, 42), (73, 28), (0, 28)] if L == 0 else [(0, -98), (58, -70), (83, 22), (83, 42), (73, 28), (0, 28)]
        part(name + '__lamp', 'Paint', turned(P, p, (0, 0, 1), 16), last=2)
        part(name + '__glass', 'Lens', turned([(0, 26), (74, 26), (69, 42), (40, 52), (0, 55)], p, (0, 0, 1), 16), last=2)
        part(name + '__foot', 'Paint', rod([(p[0], 1080, 2482), (p[0], 1020, 2476), (p[0], 974, 2482)], 15, lod(8, 5, 4, 4)), last=1)
        if L == 0:
            m = N.on(x=p[0], z=2476)
            part(name + '__foot', 'Paint', N.solid(s.rect(N, m, 84, 62, 12, 1), -3, 9), turned([(0, -8), (23, -8), (23, 10), (0, 12)], (p[0], 1074, 2482), (0, 1, 0), 10))
            part(name + '__cable', 'Rubber', rod([(p[0] - k * 18, 1112, 2402), (p[0] - k * 30, 1070, 2384), (p[0] - k * 44, 1080, 2340), (p[0] - k * 46, 1088, 2300)], 7, 5))
            part('telo__padbolts', 'Paint', *[j.nut(s, N.on(x=p[0] + a * 32, z=2476) + no * 9, no, 9, 8) for a in (-1, 1)])
    if many:
        j.links(s, L, part, N, 0, 938, many, 'nose')


def deck(s, L, part, kind):
    rod, turned, hull_of = s.rod, s.turned, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    W, D, dy = s.UPPER, s.DECK, s.deck_y
    rnd = s.c.rounded
    # ---- the boxes over the fenders with the engine's air gratings: three panels of wire mesh between frames
    z0, z1 = INTAKE
    h = lambda z: dy(z) + 3                                                 # noqa: E731
    for k, _ in s.BOTH:
        part('telo__airboxes', 'Paint', hull_of([(k * x, q, z) for z in (z0, z1) for x, q in ((900, 1180), (1190, 1180), (1196, 1240), (1190, h(z) - 32), (1178, h(z) - 22), (900, h(z) - 2))]))
        top = lambda x, z: h(z) - 3 - 19 * (x - 900) / 278                  # noqa: E731
        g = [(k * x, top(x, z), z) for x, z in ((956, z0 - 42), (1162, z0 - 42), (1162, z1 + 42), (956, z1 + 42))]
        P = s.Plate(g, (k * 1050, 3000, -1100))
        up = P.at(0, 0, 1) - P.at(0, 0, 0)
        at = lambda x, z, e=0.0: P.on(x=k * x, z=z) + up * e                # noqa: E731,B023
        quad = lambda x0, x1, za, zb: [P.uv(at(x, z)) for x, z in ((x0, za), (x1, za), (x1, zb), (x0, zb))]                # noqa: E731,B023
        ends = np.linspace(z0 - 42, z1 + 42, 4)
        panels = [quad(956, 1162, a - 12, b + 12) for a, b in zip(ends, ends[1:])]
        part('telo__gridframes', 'Paint', P.solid(quad(932, 1184, z0 - 12, z1 + 12), -4, 12, panels if L == 0 else [quad(956, 1162, z0 - 42, z1 + 42)]), last=1)
        part('telo__intakes', 'Paint', P.solid(quad(956, 1162, z0 - 42, z1 + 42), -3, 5), last=2)
        if L == 0:
            wires = [rod([at(950, z, 9), at(1168, z, 9)], 4.5, 3) for z in np.linspace(z0 - 42, z1 + 42, 16)[1:-1]]
            part('telo__wires', 'Steel', *wires, *[rod([at(x, z0 - 36, 9), at(x, z1 + 36, 9)], 4.5, 3) for x in (1008, 1059, 1110)])
            part('telo__gridbolts', 'Paint', *[j.small(s, at(x, z, 12), up, 9, 7, 6) for x in (944, 1173) for z in np.linspace(z0 - 30, z1 + 30, 4)])

    # ---- the hatches: on each side two that open ahead and back, behind the bend one more
    P1 = s.Plate([(-W, dy(-600), -600), (W, dy(-600), -600), (W, dy(-1590), -1590), (-W, dy(-1590), -1590)], (0, 4000, -1000))
    P2 = s.Plate([(-W, dy(-1610), -1610), (W, dy(-1610), -1610), (W, dy(-2160), -2160), (-W, dy(-2160), -2160)], (0, 4000, -1900))
    u1, u2 = (P.at(0, 0, 1) - P.at(0, 0, 0) for P in (P1, P2))
    bolts, r = [], 70
    for k, _ in s.BOTH:
        for P, za, zb, x0, x1, hs, zh, rr in ((P1, -745, -1058, 90, 806, (456, 717), -745, (r, r, 5, 5)), (P1, -1062, -1356, 90, 806, (262, 640), -1356, (5, 5, r, r)), (P2, -1826, -2100, 264, 846, (372, 690), -1826, (r, r, r, r))):
            q = [P.uv(P.on(x=k * x, z=z)) for x, z in ((x0, za), (x1, za), (x1, zb), (x0, zb))]
            part('telo__deckhatches', 'Paint', P.solid(rnd(q, rr, lod(3, 2, 0, 0)), -3, 9), last=1)
            for x in hs:
                part('telo__deckpads', 'Paint', *j.hinge(s, L, P, P.on(x=k * x, z=zh), 132, 42, bolts), last=0 if L else 1)
        if L == 0:
            m = P2.on(x=k * 555, z=-2062) + u2 * 9                          # the rear hatch's latch
            part('telo__decklocks', 'Paint', turned([(0, -2), (24, -2), (24, 7), (10, 11), (10, 24), (0, 26)], m, u2, 10), hull_of([m + (a * 44, 0, b * 11) + u2 * e for a in (-1, 1) for b in (-1, 1) for e in (11, 20)]))
            part('telo__decklocks', 'Paint', *[turned([(0, 7), (22, 7), (19, 15), (0, 18)], P1.on(x=k * x, z=z), u1, 8) for x, z in ((160, -1020), (740, -1020), (160, -1100), (740, -1100))])
            part('telo__deckholes', 'Dark', *[turned([(0, -2), (8, -2), (8, 1.2), (0, 1.2)], P2.on(x=k * x + d, z=z), u2, 6) for x, z in ((180, -1700), (500, -1700), (150, -2120)) for d in (-17, 17)])
    if L == 0:
        part('telo__padbolts', 'Paint', *bolts)
        # a cast eye to lift the plate; hooks for the cable beside the turret's foot
        m = P2.on(x=0, z=-2062)
        t = np.linspace(-0.2, np.pi + 0.2, 7)
        part('telo__lifts', 'Paint', rod([m + (0, 34 * np.sin(q) + 4, 38 * np.cos(q)) for q in t], 12, 8), P2.solid(s.rect(P2, m, 62, 108, 20, 2), -3, 9))
        for k, _ in s.BOTH:
            for x, z in ((900, -505), (770, -505)):
                part('telo__lifts', 'Paint', hull_of([(k * x + a, D + e, z + b) for a in (-30, 30) for b in (-22, 22) for e in (-3, 8)]),
                     hull_of([(k * x + a, D + y, z + b) for a in (-7, 7) for y, b in ((4, 20), (4, -20), (54, -18), (64, -2), (52, 12))]))


def rear(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, W = s.TUB, s.UPPER
    rz = s.rear_z
    a, b = s.AFT[-1], s.OVER
    S = s.Plate([(-W, a[1], a[0]), (W, a[1], a[0]), (W, b[1], b[0]), (-W, b[1], b[0])], (0, 1100, -9000))             # the plate that hangs down
    so = S.at(0, 0, 1) - S.at(0, 0, 0)
    up = s.Plate([(-W, 1300, -2172), (W, 1300, -2172), (W, a[1], a[0]), (-W, a[1], a[0])], (0, 1300, -9000))          # the deck's edge above it
    uo = up.at(0, 0, 1) - up.at(0, 0, 0)
    # ---- two angle irons, one on the other, along the joint
    ez = lambda y: float(np.interp(y, (a[1], 1300), (a[0], -2172)))         # noqa: E731
    for x0, x1 in IRONS:
        legs = [[(ez(1212) + 4, 1212), (ez(1212) - 12, 1212), (ez(1150) - 13, 1152), (-2302, 1146), (-2302, 1133), (ez(1150) + 4, 1139)], [(-2240, 1131), (-2302, 1131), (-2302, 1119), (-2262, 1121), (-2276, 1086), (-2262, 1080)]]
        part('Box01__strip', 'Paint', *[solid(P, x0, x1, 'side') for P in legs[:lod(2, 2, 1, 1)]], last=2)
        if L == 0:
            xs = [x0 + 45, (x0 + x1) / 2, x1 - 45] if x0 < 0 else [x1 - 45, (x0 + x1) / 2, x0 + 45]
            part('Box01__bolts', 'Paint', *[j.cone(s, (x, 1184, ez(1184) - 11), uo, 16, 18) for x in xs], *[j.nut(s, (x + d, 1146, -2286), (0, 1, 0), 14, 11) for x in xs for d in (28,)],
                 *[j.cone(s, S.on(x=x - 30, y=1102) + so * 12, so, 15, 17) for x in xs])
    # ---- the hitch: a frame in the plate, the jaw in it, a pin on a hinge below it
    m = S.on(x=0, y=1052)
    frame = S.solid(s.rect(S, m, 196, 212, 34, lod(3, 1, 0, 0)), -6, 22, [s.rect(S, m + (0, 8, 0), 112, 140, 34, lod(4, 2, 0, 0))] if L < 2 else ())
    part('Cylinder05__hitch', 'Paint', frame, last=2)
    part('Cylinder05__hitchhole', 'Dark', S.solid(s.rect(S, m + (0, 8, 0), 114, 142), 1, 4), last=1)
    if L == 0:
        part('Cylinder05__hitchpin', 'Steel', turned([(0, -2), (36, -2), (36, 10), (28, 16), (18, 16), (16, 8), (0, 8)], m + (0, 4, 0), so, 14), turned([(0, 2), (12, 2), (12, 24), (0, 26)], m + (0, 4, 0), so, 8))
        q = S.on(x=0, y=950) + so * 12
        part('Cylinder05__hitchpin', 'Paint', rod([q + (d, 0, 0) for d in (-62, 62)], 17, 10), *[j.nut(s, q + (d, 0, 0), (np.sign(d), 0, 0), 10, 10) for d in (-62, 62)])
        part('Cylinder05__hitchbox', 'Paint', up.solid(s.c.rounded([up.uv(up.on(x=x, y=y)) for x, y in ((-46, 1196), (46, 1196), (46, 1236), (-46, 1236))], (4, 4, 16, 16), 3), -3, 16))

    # ---- the rear plate's bolts, the towing loops: two cast plates on each side
    way = a_((0, -0.34, -0.94))
    if L < 2:
        part('telo__rearbolts', 'Paint', *[j.cone(s, (x, y, rz(y)), way, 19, 21) for x, y in REARBOLTS])
    loop = [(-2060, 884), (-2170, 896), (-2266, 872), (-2346, 812), (-2372, 764), (-2362, 706), (-2316, 652), (-2230, 604), (-2130, 590), (-2040, 600)]
    for k, _ in s.BOTH:
        for x in (B - 2, B - 108):
            part('telo__rearhooks', 'Paint', solid(loop, *sorted((k * x, k * (x + 30))), 'side', [s.circle(-2316, 758, 24, lod(8, 6, 4, 4))] if L < 2 else ()), last=1)
            if L == 0:
                part('telo__rearhooks', 'Paint', turned([(25, -4), (40, -4), (37, 7), (25, 7)], (k * (x + 30), 758, -2316), (k, 0, 0), 8), *[j.nut(s, (k * (x - 1), y, -2190), (-k, 0, 0), 15, 13) for y in (846, 660)])
        part('telo__far', 'Paint', solid(loop, *sorted((k * (B - 108), k * (B + 28))), 'side'), first=2, last=2)

    # ---- two silencers under it, a pipe from each that turns down
    my, mz = MUFFLER
    for k, _ in s.BOTH:
        drum = [(0, 96), (70, 96), (118, 116), (122, 128), (122, 640), (118, 652), (70, 672), (0, 672)] if L == 0 else [(0, 96), (118, 112), (118, 656), (0, 672)]
        part('Mesh03__muffler', 'Muffler', turned(drum, (0, my, mz), (k, 0, 0), lod(20, 14, 10, 8)))
        part('Mesh03__straps', 'Paint', *[turned([(0, x - 17), (127, x - 17), (127, x + 17), (0, x + 17)], (0, my, mz), (k, 0, 0), lod(20, 14, 10, 8)) for x in (210, 540)], last=1)
        if L == 0:
            part('Mesh03__straps', 'Paint', *[box(*sorted((k * (x - 17), k * (x + 17))), my + 40, my + 116, mz + 96, mz + 150) for x in (210, 540)])
            part('Mesh03__strapbolts', 'Paint', *[j.nut(s, (k * x, my - 62, mz - 112), (0, -0.48, -0.88), 11, 12) for x in (210, 540)])
        x, y, z = PIPE
        way = [a_((k * X, Y, Z)) for X, Y, Z in ((640, my - 20, mz), (700, my - 30, mz), (738, my - 74, mz - 2), (746, my - 150, mz - 4), (744, my - 240, mz - 8), (x, y, z))]
        part('Mesh03__pipes', 'Muffler', rod(way[::1 if L < 2 else 2] if L < 3 else [way[0], way[2], way[5]], 47, lod(13, 10, 5, 4)))
        d = a_((0, -0.96, -0.28))
        part('Mesh03__pipemouths', 'Dark', turned([(0, -4), (42, -4), (42, 1.5), (0, 1.5)], way[-1], d, 12), last=1)
        if L == 0:
            part('Mesh03__piperings', 'Muffler', turned([(42, -14), (52, -14), (52, 3), (42, 3)], way[-1], d, 14))

    # ---- five smoke candles in their rack, on the right
    R = lambda x0, x1, y0, y1, d0, d1: box(x0, x1, y0, y1, -2318 - d1, -2318 - d0)                     # noqa: E731
    if L < 2:
        part('Line04__rack', 'Paint', R(250, 690, 988, 996, 0, 112), R(250, 690, 1066, 1074, 0, 112), R(250, 259, 988, 1074, 0, 112), R(681, 690, 988, 1074, 0, 112), R(250, 690, 960, 1074, -18, 0))
        part('Line04__candles', 'Paint', *[turned([(0, 0), (35, 0), (35, 146), (30, 152), (30, 158), (0, 158)] if L == 0 else [(0, 0), (35, 0), (35, 156), (0, 156)], (302 + i * 84, 946, -2374), (0, 1, 0), 10) for i in range(5)])
        if L == 0:
            part('Line04__rack', 'Paint', *[R(x - 15, x + 15, 1074, 1130, -18, -8) for x in (330, 610)])
            part('Line04__bolts', 'Paint', *[j.nut(s, (x, 975, -2318), (0, 0, -1), 10, 9) for x in (290, 470, 650)], *[turned([(0, 158), (13, 158), (13, 168), (0, 170)], (302 + i * 84, 946, -2374), (0, 1, 0), 8) for i in range(5)])
    part('Line04__far', 'Paint', box(250, 690, 950, 1094, -2424, -2318), first=2)


def stowage(s, L, part, kind):
    """What lies on the fenders; some of it differs from tank to tank."""
    box, rod, solid = s.box, s.rod, s.solid
    clamps = []
    y = s.FENDER + 14
    # right: spare wheels, spade and axe, the aerial over them, the jack at the edge
    j.spares(s, L, part, 'Krabice01', 1196, 1046, 2 if kind == 'desert' else 1)
    j.digging(s, L, part, clamps, -40)
    j.aerial(s, L, part)
    j.jack(s, L, part, (1380, y + 60, -900))
    # left: the extinguisher, the jack's wooden block, a tool box, the crowbar, the wire cutters, what each front had
    j.bottle(s, L, part, (-1346, y + 74, 1120))
    part('Krabice03__block', 'Wood', box(-1180, -990, y + 2, y + 92, 800, 990), last=2)
    if L == 0:
        part('Krabice03__blockbands', 'Paint', *[t for z in (835, 955) for t in (box(-1184, -986, y + 90, y + 96, z - 13, z + 13), box(-1186, -1180, y, y + 96, z - 13, z + 13), box(-990, -984, y, y + 96, z - 13, z + 13))])
    j.toolbox(s, L, part, -450, 420 if kind == 'winter' else 130)
    j.crowbar(s, L, part, clamps, 620)
    j.cutters(s, L, part, -40)
    part('telo__clamps', 'Paint', *clamps, last=0)
    j.loads(s, L, part, kind, -1830, (-1670, -2130))


def turret(s, L, part, kind):
    """The body and what is on its sides are the Ausf. J's, 60 mm lower; the front, the roof and the cupola are its own."""
    import panzer3j_source as later
    low = s.pt((0, s.ROOF - later.ROOF, 0))
    lower = lambda name, mat, *e, **k: part(name, mat, *['(%s) | move%s' % (x, low) for x in e], **k)         # noqa: E731
    j.body(later, L, lower, kind)
    drum(s, L, part)
    j.sides(later, L, lower, kind)
    roof(s, L, part)
    cupola(s, L, part)


def drum(s, L, part):
    """The turret's front: a drum with three framed windows, in which the gun's own shield turns."""
    box, turned, solid, hull_of = s.box, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    G, D = s.GUN, s.DRUM
    n = lod(32, 24, 14, 12)
    P = [(0, -664), (150, -664), (D - 34, -656), (D - 10, -648), (D, -630), (D, 630), (D - 10, 648), (D - 34, 656), (150, 664), (0, 664)] if L < 2 else [(0, -660), (D - 20, -656), (D, -630), (D, 630), (D - 20, 656), (0, 660)]
    shell = turned(P, G, (1, 0, 0), 16, n)
    low, high = G[1] - 118, G[1] + 110
    if L < 2:
        shell += ''.join(' | cut(%s)' % box(x0, x1, low, high, G[2] + 60, G[2] + 400) for x0, x1 in s.WINDOWS)
    part('vez__drum', 'Paint', shell)
    part('vez__windows', 'Dark', *[box(x0 + 1, x1 - 1, low + 1, high - 1, G[2] + 58, G[2] + 64) for x0, x1 in s.WINDOWS], last=1)
    if L == 0:                                                              # raised frames round them, a strip over the drum and under it, screws
        frames = []
        for x0, x1 in s.WINDOWS:
            Q = lambda d: [(x0 - d, low - d), (x1 + d, low - d), (x1 + d, high + d), (x0 - d, high + d)]                # noqa: E731,B023
            frames.append(solid(s.c.rounded(Q(24), 16, 1), G[2] + 100, G[2] + 300, 'end', [Q(0)]) + ' | intersect(%s)' % turned([(0, -664), (D + 11, -664), (D + 11, 664), (0, 664)], G, (1, 0, 0), 16, n))
        part('vez__frames', 'Paint', *frames)
        on = lambda t, r: a_((0.0, np.sin(t), np.cos(t))) * r               # noqa: E731
        part('vez__drumbolts', 'Paint', *[j.nut(s, a_((x, G[1], G[2])) + on(t, D + 9), on(t, 1), 9, 8) for x0, x1 in s.WINDOWS for x in (x0 + 24, x1 - 24) for t in (np.arcsin(122 / D), -np.arcsin(130 / D))])
        part('vez__cheekbolts', 'Paint', *[j.cone(s, (k * 664, G[1] + 92 * np.sin(t), G[2] + 92 * np.cos(t)), (k, 0, 0), 15, 15) for k, _ in s.BOTH for t in (0.4, 2.0, -1.2)])
    # the plate under the drum
    part('vez__apron', 'Paint', hull_of([(k * x, y, z) for k, _ in s.BOTH for x, y, z in ((690, 1492, 1150), (690, 1492, 1196), (690, 1560, 1214), (690, 1560, 1150))]), last=1)
    if L == 0:
        part('vez__cheekbolts', 'Paint', *[j.cone(s, (x, 1524, 1203), (0, 0.24, 0.97), 15, 15) for x in (-600, -300, 0, 300, 600)])
    S = 'Celo_veze01'
    for x0, x1 in s.WINDOWS:
        part(S + '__shield', 'Paint', turned([(0, x0 + 4), (219, x0 + 4), (219, x1 - 4), (0, x1 - 4)], G, (1, 0, 0), 16, lod(26, 20, 12, 12)) + ' | intersect(%s)' % box(-700, 700, G[1] - 196, G[1] + 196, G[2] + 90, G[2] + 300), last=1)
    # the gun's collar: a plate with cut corners, a cone from it
    plate = lambda w, h, c_, z: [(x, G[1] + y, G[2] + z) for x, y in ((-w + c_, -h), (w - c_, -h), (w, -h + c_), (w, h - c_), (w - c_, h), (-w + c_, h), (-w, h - c_), (-w, -h + c_))]          # noqa: E731
    part(S + '__plate', 'Paint', hull_of(plate(160, 82, 26, 186) + plate(160, 82, 26, 236) + plate(148, 72, 24, 246)), last=1)
    part(S + '__collar', 'Paint', turned([(0, 240), (76, 240), (74, 262), (62, 330), (58, 372), (46, 376), (0, 376)], G, (0, 0, 1), 20), last=1)
    if L == 0:
        part(S + '__platebolts', 'Paint', *[j.cone(s, (a * 122, G[1] + b * 48, G[2] + 246), (0, 0, 1), 13, 14) for a in (-1, 1) for b in (-1, 1)])
    # the two machine guns, each in a slot with a cheek on both sides
    guns = [(x, G[1] - 20) for x in (352, 510)]
    tube = [(0, 190), (19, 190), (19, 262), (16, 268), (16, 372), (13, 378), (13, 396), (18, 402), (18, 426), (8, 426), (8, 412), (0, 412)] if L == 0 else [(0, 190), (17, 190), (16, 426), (0, 426)]
    part(S + '__mgs', 'Steel', *[turned(tube, (x, y, G[2]), (0, 0, 1), 9) for x, y in guns], last=1)
    part(S + '__mgholes', 'Dark', *[turned([(0, 212), (34, 212), (34, 221.5), (0, 221.5)], (x, y, G[2]), (0, 0, 1), 14) for x, y in guns], last=1)
    if L == 0:
        part(S + '__mgcheeks', 'Paint', *[turned([(33, 208), (46, 208), (43, 234), (33, 234)], (x, y, G[2]), (0, 0, 1), 16) for x, y in guns])
    # the sight's port: a block with a slot, its flap folded up
    x, y = -384, G[1] + 2
    block = hull_of([(x + a * w, y + b * h, G[2] + z) for a in (-1, 1) for b in (-1, 1) for w, h, z in ((74, 62, 190), (74, 62, 226), (62, 50, 240))])
    part(S + '__sight', 'Paint', block + (' | cut(%s)' % box(x - 30, x + 30, y - 26, y + 20, G[2] + 222, G[2] + 300) if L < 2 else ''), last=1)
    part(S + '__sighthole', 'Dark', box(x - 29, x + 29, y - 25, y + 19, G[2] + 220, G[2] + 223), last=1)
    if L == 0:
        part(S + '__mgcheeks', 'Paint', hull_of([(x + a * 40, y + q, G[2] + z) for a in (-1, 1) for q, z in ((36, 236), (36, 250), (74, 226), (74, 240))]), s.rod([(x - 46, y + 34, G[2] + 244), (x + 46, y + 34, G[2] + 244)], 9, 8))
    B = 'BARREL02_00'
    P = [(0, 340), (50, 340), (50, 436), (45, 446), (30, 1388), (37, 1394), (37, 1441), (33, 1446), (20, 1446), (20, 1400), (0, 1400)]
    part(B + '__tube', 'Paint', turned(P if L < 2 else [(0, lod(0, 0, 230, 200)), (52, lod(0, 0, 230, 200)), (44, 640), (30, 1444), (0, 1444)], G, (0, 0, 1), 16, lod(16, 12, 8, 6)))
    part(B + '__bore', 'Dark', turned([(0, 1398), (20, 1398), (20, 1404), (0, 1404)], G, (0, 0, 1), 12), last=0)


def roof(s, L, part):
    """Two ports for signals, the plates' joint, the vane to sight along."""
    turned, hull_of = s.turned, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    top, tilt = s.ROOF, (0, 1, 0.069)
    for k, name in ((1, 'Box19'), (-1, 'Box04')):
        x, z = k * 322, 560
        y = s.roof_y(z)
        part(name + '__port', 'Paint', turned([(0, -10), (112, -10), (112, 12), (100, 23), (34, 25), (30, 34), (0, 35)] if L == 0 else [(0, -10), (112, -10), (102, 23), (0, 25)], (x, y, z), tilt, lod(26, 16, 8, 6)), last=2)
        if L == 0:
            part(name + '__porthinge', 'Paint', hull_of([(x + a * w, y + h, z + d) for a in (-1, 1) for d, w, h in ((66, 26, 13), (66, 26, 31), (142, 34, -9), (142, 34, 11))]), s.rod([(x - 40, y + 13, z + 120), (x + 40, y + 13, z + 120)], 13, 8))
            part(name + '__portbolts', 'Paint', *[j.nut(s, (x + a, y + 4 - 0.069 * 150, z + 148), tilt, 9, 8) for a in (-22, 22)])
    if L == 0:
        part('vez__roofplate', 'Paint', s.box(-420, 420, top - 3, top + 5, s.WIDE - 10, s.WIDE + 14), *[hull_of([(k * x + a * 9, s.roof_y(z) + e, z) for x, z in ((430, 318), (430, 1000)) for a in (-1, 1) for e in (-3, 5)]) for k, _ in s.BOTH])
        part('vez__vane', 'Paint', hull_of([(a, q, z_) for a in (-4, 4) for q, z_ in ((top - 2, 182), (top - 2, 226), (top + 88, 196), (top + 88, 204))]))
        part('vez__roofbolts', 'Paint', *[j.nut(s, (x, s.roof_y(z) - 1, z), tilt, 12, 9) for x in (-380, -130, 130, 380) for z in (352, 1010)])


def cupola(s, L, part):
    """A drum with five slits, each between two shoulders with their bolts; a lid in two halves. And the machine gun beside the driver."""
    rod, turned, solid, hull_of = s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    x0, z0 = s.CUPOLA
    top = s.ROOF
    at = (x0, top, z0)
    P = [(0, -12), (368, -12), (368, 10), (384, 16), (384, 104), (372, 108), (398, 112), (402, 120), (402, 150), (394, 158), (362, 176), (359, 182), (359, 246), (350, 256), (0, 256)] if L < 2 else [(0, -12), (384, 0), (396, 112), (396, 154), (361, 178), (359, 250), (0, 256)]
    part('poklop__drum', 'Paint', turned(P, at, (0, 1, 0), 16, 14 if j.few(s, L) else lod(32, 24, 14, 10)))
    turns = [i * 72 for i in range(5)]
    block = lambda q, d, w, h, r, y: 'box(%s,%s,%s) | move(%s,0,%s) | rot(0,0,%.1f) | move%s' % (*(s.f(v) for v in (d, w, h, r, top + y)), q, s.pt((x0, 0, z0)))       # noqa: E731
    part('poklop__visors', 'Paint', *[block(q + d, 50, 104, 96, 384, 12) for q in turns for d in (-20.5, 20.5)], *[block(q, 46, 180, 46, 384, 12) for q in turns], last=1)
    part('poklop__slits', 'Dark', *[block(q, 8, 172, 46, 383, 58) for q in turns], last=1)
    if L == 0:
        part('poklop__bolts', 'Paint', *[j.cone(s, (x0 + 408 * np.sin(t), top + 50, z0 + 408 * np.cos(t)), (np.sin(t), 0, np.cos(t)), 17, 20, 7) for q in turns for d in (-20.5, 20.5) for t in (np.radians(90 - q + d),)],
             *[j.nut(s, (x0 + 358 * np.sin(t), top + 216, z0 + 358 * np.cos(t)), (np.sin(t), 0, np.cos(t)), 8, 5) for t in np.arange(10) * np.pi / 5 + 0.3])
    half = lambda k: [(x0 + k * 4, z0 - 300)] + [(x0 + k * 300 * np.sin(t), z0 - 300 * np.cos(t)) for t in np.linspace(0.02, np.pi - 0.02, lod(20, 12, 6, 5))] + [(x0 + k * 4, z0 + 300)]       # noqa: E731
    part('poklop__lid', 'Paint', *[solid(half(k), top + 250, top + 271, 'flat') for k, _ in s.BOTH], last=2)
    if L == 0:
        for k, _ in s.BOTH:
            part('poklop__lidhinges', 'Paint', *[t for d in (-105, 105) for t in (hull_of([(x0 + k * x, top + h, z0 + d + e * w) for e in (-1, 1) for x, h, w in ((196, 269, 18), (196, 277, 18), (294, 269, 30), (294, 285, 30))]), rod([(x0 + k * 312, top + 269, z0 + d - 34), (x0 + k * 312, top + 269, z0 + d + 34)], 15, 10))],
                 rod([(x0 + k * 62, top + h, z0 + d) for d, h in ((-54, 269), (-50, 303), (50, 303), (54, 269))], 8, 8))
        part('poklop__lidlock', 'Paint', turned([(0, 269), (30, 269), (30, 279), (12, 285), (0, 285)], (x0 + 110, top, z0 + 150), (0, 1, 0), 12))

    # the machine gun beside the driver
    tube = [(0, 30), (30, 30), (30, 70), (24, 76), (24, 262), (18, 270), (18, 418), (23, 424), (23, 456), (9, 456), (9, 440), (0, 440)] if L == 0 else [(0, 30), (24, 40), (18, 418), (22, 456), (0, 440)]
    part('BARREL01_00__sleeve', 'Steel', turned(tube, s.MG, (0, 0, 1), 11))


def gear(s, L, part, kind):
    """The wheels, each about its axle; X from the tank's middle, for the right hand side. Road wheels and idler are the Ausf. J's, 10 mm further in."""
    turned, solid = s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    inward = s.pt((-10, 0, 0))
    within = lambda name, mat, *e, **k: part(name, mat, *['(%s) | move%s' % (x, inward) for x in e], **k)         # noqa: E731
    j.roadwheel(s, L, within, 7, 10)
    # ---- the sprocket: two rings of 21 teeth, a disc with eight round holes, a deep round cap hollowed in the middle
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    r0, r1 = 386.0, s.SPROCKET
    turn = lambda i, d: np.radians(i * 360 / 21 + d)                        # noqa: E731
    teeth = lambda *q: [(r * np.sin(turn(i, d)), r * np.cos(turn(i, d))) for i in range(21) for r, d in q]       # noqa: E731
    plain = teeth((r0, -5.2), (r1 - 2, -2.0), (r1 - 2, 2.0), (r0, 5.2)) if L == 0 else teeth((r0, -6.2), (r1, -1.2))
    q8 = np.arange(8) * np.pi / 4 + np.pi / 8
    holes = [s.circle(272 * np.sin(q), 272 * np.cos(q), 52, 5 if j.few(s, L) else lod(10, 7, 0, 0)) for q in q8] if L < 2 else ()
    if L < 2:
        part('SPR__disc', 'Wheel', solid(plain, 1302, 1336, 'side', holes))
        part('SPR__ring', 'Wheel', solid(teeth((r0, -6.2), (r1, -1.2)), 1130, 1156, 'side'))
    else:
        part('SPR__disc', 'Wheel', solid(s.circle(0, 0, 408, lod(0, 0, 14, 10)), 1130, 1334, 'side'))
    cap = [(0, 1330), (196, 1330), (193, 1344), (186, 1350), (186, 1392), (178, 1404), (166, 1408), (156, 1404), (146, 1392), (44, 1386), (26, 1392), (24, 1408), (0, 1409)]
    part('SPR__hub', 'Wheel', turned(cap if L == 0 else [(0, 1330), (192, 1330), (184, 1400), (160, 1406), (144, 1390), (0, 1390)], O, X, 16, 11 if j.few(s, L) else lod(24, 18, 10, 8)))
    if L == 0:
        part('SPR__bolts', 'Wheel', *[j.nut(s, (1334, 350 * np.cos(t), 350 * np.sin(t)), (1, 0, 0), 11, 9) for t in np.arange(8) * np.pi / 4])
        part('SPR__rims', 'Wheel', *[turned([(62, 1334), (60, 1341), (52, 1341)], (0, 272 * np.cos(q), 272 * np.sin(q)), X, 10) for q in q8])
    part('SPR__drum', 'Wheel', turned([(0, 1090), (322, 1128), (322, 1156), (196, 1166), (196, 1318), (0, 1318)], O, X, 16, lod(14, 14, 10, 8)), last=1)
    j.idler(s, L, within)
