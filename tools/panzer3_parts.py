"""The list of parts of the Panzer III Ausf. E (tools/panzer3_source.py has its measures and explains the axes; X right, Y up, Z ahead, mm)."""
import numpy as np

a_ = np.array
HATCH = ((800, 959), (330, 959), (330, 839), (475, 692), (800, 692))      # the escape hatch in the hull's side: Z, Y
HINGES = (620, 370, -130, -500)                          # of the hatches in the glacis: X
INTAKE = (-725.0, -1560.0)                               # the boxes with the engine's air gratings, along
MUFFLER = (800.0, -2475.0)
PIPE = (700.0, 520.0, -2560.0)                           # the exhausts' mouths


def raised(s, T, m, w, h, r, up, slope, n):
    """A cover on the wall T round the point m, w wide and h high, its rim sloping by `slope` between the two heights `up`."""
    q = [s.rect(T, m, w - 2 * d, h - 2 * d, *((r, n) if n else ())) for d in (0, slope)]
    return s.hull_of([T.at(*p, e) for p_, e in zip(q, up) for p in p_])


def hull(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, W, D = s.TUB, s.UPPER, s.DECK
    fz, gy, dy = s.front_z, s.glacis_y, s.deck_y
    side = lambda P, x0, x1: [solid(P, *sorted((k * x0, k * x1)), 'side') for k, _ in s.BOTH]                       # noqa: E731
    boxes = lambda x0, x1, *r: [box(*sorted((k * x0, k * x1)), *r) for k, _ in s.BOTH]                              # noqa: E731
    pad = lambda x, z, y, w=66, d=30, h=16: hull_of([(x + p * w * q, y + e, z + r * d * q) for p in (-1, 1) for r in (-1, 1) for e, q in ((-6, 1.0), (h, 0.78))])     # noqa: E731

    # ================= plates
    part('telo__upper', 'Paint', solid([(fz(1040), 1040), (fz(D), D), *s.AFT, (-2440, 1040)], -W, W, 'side'))
    part('telo__tub', 'Paint', solid([s.FOOT, s.BEND, s.KNEE, s.CHIN, (-2060, s.FLOOR), (-2330, 395), (-2330, 1060), (fz(1060), 1060)], -B, B, 'side'))
    part('telo__overhang', 'Paint', solid([(-2325, 1112), (-2452, 1106), (-2640, 912), (-2622, 896), (-2420, 1010), (-2325, 1010)], -B, B, 'side'))
    part('Box01__strip', 'Paint', solid([(-2424, 1136), (-2470, 1124), (-2470, 1106), (-2424, 1106)], -925, -70, 'side'),
         solid([(-2424, 1136), (-2470, 1124), (-2470, 1106), (-2424, 1106)], 70, 925, 'side'), last=2)
    part('telo__drives', 'Paint', *[turned([(0, 900), (235, 900), (235, 985), (205, 1010), (150, 1090), (0, 1090)], (0, 646, 2320), (k, 0, 0), 12) for k, _ in s.BOTH], last=1)
    part('telo__idlerarms', 'Paint', *[turned([(0, 900), (120, 900), (120, 1000), (70, 1020), (70, 1090), (0, 1090)], (0, 656, -2094), (k, 0, 0), 9) for k, _ in s.BOTH],
         *side([(-1900, 640), (-2060, 730), (-2170, 730), (-2170, 600), (-2060, 560)], B - 5, B + 60), last=1)

    # ================= the front
    F = s.Plate([(-W, 1100, fz(1100)), (W, 1100, fz(1100)), (W, D, fz(D)), (-W, D, fz(D))], (0, 1250, 4000))
    x = s.DRIVER
    part('telo__visor', 'Paint', solid([(fz(1160) - 5, 1158), (fz(1160) + 40, 1158), (fz(1238) + 66, 1236), (fz(1238) - 5, 1238)], x - 285, x + 285, 'side'),
         solid([(fz(1268) - 5, 1268), (fz(1268) + 66, 1270), (fz(1345) + 30, 1344), (fz(1345) - 5, 1346)], x - 285, x + 285, 'side'))
    part('telo__visorslit', 'Dark', box(x - 255, x + 255, 1236, 1272, 1700, fz(1250) + 16), last=2)
    part('telo__raingutter', 'Paint', solid([(fz(1428) - 5, 1428), (fz(1428) + 42, 1424), (fz(1428) + 42, 1434), (fz(1428) - 5, 1440)], x - 350, x + 350, 'side'), last=2)
    m = F.on(x=s.GUNNER, y=1282)
    ring = [s.rect(F, m, 200, 165, 40, lod(3, 1, 1, 0))]
    part('telo__mgframe', 'Paint', F.solid(s.rect(F, m, 330, 300, 62, lod(3, 2, 1, 0)), -4, 44, ring if L < 2 else ()))
    part('telo__mgport', 'Dark', F.solid(s.rect(F, m, 204, 169), -3, 5), last=1)
    part('telo__mgball', 'Paint', 'sphere(76,segs=%d) | move%s' % (lod(14, 10, 6, 6), s.pt((s.MG[0], s.MG[1], s.MG[2] + 72))), last=1)
    part('telo__sidevisors', 'Paint', *boxes(W - 4, W + 26, 1205, 1335, 1340, 1585), last=2)
    part('telo__sideslits', 'Dark', *boxes(W + 20, W + 28, 1262, 1272, 1400, 1525), last=0)
    part('telo__pads', 'Paint', *[pad(x, z, gy(z)) for x in HINGES for z in (1872, 2100)], last=0)
    part('telo__glacisbars', 'Paint', *[box(x - 60, x + 60, gy(1985) - 4, gy(1985) + 16, 1970, 1996) for x in (495, -315)], last=0)
    # towing brackets with their pins
    part('telo__brackets', 'Paint', *[solid([(2430, 930), (2500, 905), (2610, 790), (2628, 720), (2580, 676), (2500, 690), (2420, 640)], *sorted((k * x, k * (x + 24))), 'side') for k, _ in s.BOTH for x in (792, 868)], last=1)
    part('telo__pins', 'Paint', *[turned([(0, -70), (24, -70), (24, 70), (0, 70)], (k * 842, 726, 2578), (1, 0, 0), 8) for k, _ in s.BOTH], last=0)
    for k, name in ((-1, 'Cylinder06'), (1, 'Cylinder51')):
        p = (k * 850, 1068, 2490)
        part(name + '__lamp', 'Paint', turned([(0, -92), (40, -84), (68, -40), (80, 28), (70, 28), (68, 16), (0, 16)], p, (0, 0, 1), 14), last=2)
        part(name + '__glass', 'Lens', turned([(0, 14), (69, 14), (62, 25), (0, 30)], p, (0, 0, 1), 16), last=2)
        part(name + '__foot', 'Paint', rod([(k * 850, 1000, 2476), (k * 850, 935, 2440), (k * 850, 880, 2430)], 15, 6), last=0)

    # ================= the hull's sides
    part('telo__escape', 'Paint', *side(HATCH, B - 5, B + 13), last=2)
    for k, _ in s.BOTH:                                                     # its hinge: a leaf on the hatch, one on the hull, five knuckles, bolts
        X = lambda *v: sorted(k * (B + e) for e in v)                       # noqa: E731,B023
        if L == 0:
            part('telo__escapehinges', 'Paint', solid([(790, 936), (706, 936), (694, 924), (694, 727), (706, 715), (790, 715)], *X(8, 21), 'side'),
                 solid([(884, 924), (872, 936), (818, 936), (818, 715), (872, 715), (884, 727)], *X(-4, 12), 'side'),
                 *[rod([(k * (B + 15), 715 + 44.2 * i + 1, 804), (k * (B + 15), 715 + 44.2 * (i + 1) - 1, 804)], 17 if i % 2 else 14.5, 10) for i in range(5)])
            part('telo__escapebolts', 'Paint', *[turned([(0, e - 1), (11, e - 1), (9, e + 7), (0, e + 9)], (0, y, z), (k, 0, 0), 6)
                                                 for z, e, ys in ((760, B + 21, (749, 825, 902)), (718, B + 21, (749, 825, 902)), (850, B + 12, (749, 825, 902))) for y in ys])
        else:
            part('telo__escapehinges', 'Paint', solid([(790, 936), (694, 936), (694, 715), (790, 715)], *X(8, 21), 'side'), solid([(884, 936), (818, 936), (818, 715), (884, 715)], *X(-4, 12), 'side'),
                 rod([(k * (B + 15), y, 804) for y in (715, 936)], 17, 6), last=1)

    # what the wheels' arms strike against, the arms and the dampers. Every arm hangs on its bar 40 cm ahead of its wheel, behind the wheel before it
    bumps, buffers, arms, damp = [], [], [], []
    for k, q in s.BOTH:
        for i in range(6):
            z = s.FIRST + (s.SHIFT if k > 0 else 0) - i * s.STEP
            span = lambda x0, x1: sorted((k * (B + x0), k * (B + x1)))      # noqa: E731,B023
            if L == 0:
                arms.append(turned([(0, 920), (94, 920), (94, 936), (76, 942), (76, 1000), (0, 1000)], (0, 470, z + 400), (k, 0, 0), 12))
                turn = np.arctan2(170, 400) + np.linspace(-np.pi / 2, np.pi / 2, 5)
                arms.append(solid([(at + r * np.cos(t + h), y + r * np.sin(t + h)) for at, y, r, h in ((z + 400, 470, 56, 0), (z, 300, 48, np.pi)) for t in turn], *sorted((k * 985, k * 1040)), 'side'))
            if 0 < i < 5:                                                   # a bracket: two side plates on a bottom with a lip, a rubber block below
                w = z + 150
                wall = [(k * (B + x), y) for x, y in ((-4, 560), (98, 560), (98, 608), (16, 688), (-4, 688))]
                if L == 0:
                    bumps += [solid(wall, w + a, w + a + 9, 'end') for a in (-54, 45)]
                    bumps += [box(*span(-4, 98), 554, 566, w - 46, w + 46), box(*span(88, 99), 562, 606, w - 46, w + 46)]
                    bumps += [turned([(0, B + 98), (10, B + 98), (8, B + 106), (0, B + 107)], (0, 586, w + a), (k, 0, 0), 6) for a in (-24, 24)]
                    buffers.append(hull_of([(k * (B + x), y, w + e * d) for x, y, d in ((14, 556, 38), (88, 556, 38), (14, 530, 38), (88, 530, 38), (24, 508, 27), (78, 508, 27)) for e in (-1, 1)]))
                else:
                    bumps += [solid(wall, w + a, w + a + 9, 'end') for a in (-54, 45)] + [box(*span(-4, 98), 554, 566, w - 46, w + 46), box(*span(88, 99), 562, 606, w - 46, w + 46)]
                    buffers.append(box(*span(16, 86), 512, 556, w - 36, w + 36))
            else:                                                           # the first and the last wheel have a round one on a strut, and a damper before it
                if L < 2:
                    bumps.append(hull_of([(k * (B + x), y, z + e * d) for x, y, d in ((-4, 735, 13), (-4, 640, 26), (6, 735, 13), (30, 606, 40), (92, 606, 32), (92, 594, 32), (30, 594, 40), (-4, 594, 26)) for e in (-1, 1)]))
                    bumps.append(turned([(0, 582), (50, 582), (50, 596), (0, 596)], (k * (B + 60), 0, z), (0, 1, 0), 14 if L == 0 else 8))
                    buffers.append(turned([(0, 526), (28, 526), (40, 538), (45, 583), (0, 583)], (k * (B + 60), 0, z), (0, 1, 0), 14 if L == 0 else 8))
                tube = [(0, 520), (45, 520), (45, 600), (49, 602), (49, 616), (45, 618), (45, 664), (54, 670), (54, 796), (46, 808), (0, 808)] if L == 0 else [(0, 480), (45, 480), (54, 808), (0, 808)]
                damp.append(turned(tube, (k * 992, 0, z + 180), (0, 1, 0), lod(14, 8, 8, 8)))
                if L == 0:
                    damp += [box(*sorted((k * 972, k * 1012)), 440, 524, z + 160, z + 200), box(*span(-4, 40), 740, 792, z + 154, z + 206)]
                    damp += [turned([(0, 1036), (26, 1036), (26, 1050), (14, 1052), (14, 1062), (0, 1064)], (0, 766, z + 180), (k, 0, 0), 10)]
    part('telo__arms', 'Paint', *arms, last=0)
    part('telo__bumps', 'Paint', *bumps, last=1)
    part('telo__buffers', 'Rubber', *buffers, last=1)
    part('telo__dampers', 'Paint', *damp, last=1)
    n = lod(14, 10, 8, 7)                                                   # the return rollers
    y = s.ROLLERS[1]
    R = s.ROLLER
    for z, names in zip(s.ROLLERS[0], (('Cylinder46', 'Cylinder22'), ('Cylinder47', 'Cylinder04'), ('Cylinder48', 'Cylinder21'))):
        for (k, _), name in zip(s.BOTH, names):
            at, to = (0, y, z), (k, 0, 0)
            part(name + '__tyres', 'Rubber', turned([(0, 1286), (R, 1286), (R, 1352), (104, 1352), (104, 1300), (0, 1300)], at, to, 16, n), turned([(0, 1118), (R, 1118), (R, 1184), (0, 1184)], at, to, 16, n - 6), last=1)
            part(name + '__far', 'Rubber', turned([(0, 1118), (R, 1118), (R, 1352), (0, 1352)], at, to, 16, n), first=2)
            part(name + '__dish', 'Wheel', turned([(0, 1290), (106, 1290), (106, 1348), (88, 1322), (44, 1322), (36, 1354), (0, 1354)] if L == 0 else [(0, 1290), (106, 1290), (106, 1346), (0, 1330)], at, to, 16, n), last=1)
            part(name + '__drum', 'Wheel', turned([(0, 1181), (60, 1181), (60, 1290), (0, 1290)], at, to, 8), last=1)
            part(name + '__arm', 'Paint', turned([(0, 910), (84, 910), (55, 965), (55, 1122), (0, 1122)], at, to, 8), last=1)

    # ================= fenders
    y, O = s.FENDER, s.OUTER
    top, low = [(2400, y), (2795, 962)], [(-2200, y), (-2610, 990)]
    up = lambda P, h: [(z, q + h) for z, q in P]                            # noqa: E731
    for k, name in ((1, 'Loft04'), (-1, 'Loft05')):
        part(name + '__fender', 'Paint', solid(up(top, 14) + top[::-1] + low + up(low, 14)[::-1], *sorted((k * (B - 6), k * O)), 'side'))
        part(name + '__lip', 'Paint', solid(up(top, 10) + up(top, -34)[::-1] + up(low, -34) + up(low, 10)[::-1], *sorted((k * (O - 10), k * (O + 4))), 'side'), last=2)
        part(name + '__lamps', 'Paint', turned([(0, -56), (24, -50), (44, -14), (44, 8), (36, 8), (34, 2), (0, 2)], (k * 1385, 1262, 2310), (0, 0, 1), 12), box(*sorted((k * 1378, k * 1392)), y + 8, 1226, 2282, 2300), last=1)
        part(name + '__lampglass', 'Lens', turned([(0, 0), (35, 0), (30, 7), (0, 9)], (k * 1385, 1262, 2310), (0, 0, 1), 12), last=1)
        part(name + '__stays', 'Paint', *[rod([(k * (W - 5), y + 72, z), (k * 1130, y + 68, z), (k * 1395, y + 18, z)], 15, 4) for z in (1660, 700)], last=0)
        part(name + '__hinge', 'Paint', rod([(k * 950, y + 14, 2398), (k * 1440, y + 14, 2398)], 11, 6), rod([(k * 950, y + 14, -2198), (k * 1440, y + 14, -2198)], 11, 6), last=0)
    part('telo__horn', 'Paint', turned([(0, -70), (40, -66), (60, -20), (64, 14), (0, 22)], (1190, 1262, 2250), (0, 0, 1), 14), box(1180, 1200, y + 8, 1215, 2200, 2230), last=1)

    # ---- the boxes over the fenders with the engine's air gratings
    z0, z1 = INTAKE
    for k, _ in s.BOTH:
        h = lambda z: dy(z) + 4                                              # noqa: E731
        part('telo__airboxes', 'Paint', hull_of([(k * x, q, z) for z in (z0, z1) for x, q in ((900, 1180), (1186, 1180), (1196, 1240), (1150, h(z) - 26), (900, h(z)))]))
        g = [(k * 962, h(z0 - 60) + 2, z0 - 60), (k * 1128, h(z0 - 60) - 18, z0 - 60), (k * 1128, h(z1 + 60) - 18, z1 + 60), (k * 962, h(z1 + 60) + 2, z1 + 60)]
        P = s.Plate(g, (k * 1050, 3000, -1100))
        poly = [P.uv(p) for p in g]
        inner = s.c.rounded(poly, 1, 0)
        mid = sum(inner) / 4
        part('telo__gridframes', 'Paint', P.solid(mid + (inner - mid) * (1.10, 1.04), -4, 13, [inner]), last=1)
        part('telo__intakes', 'Paint', P.solid(inner, -3, 6), last=2)

    # ================= the engine deck
    P1 = s.Plate([(-W, dy(-600), -600), (W, dy(-600), -600), (W, dy(-1480), -1480), (-W, dy(-1480), -1480)], (0, 4000, -1000))
    P2 = s.Plate([(-W, dy(-1480), -1480), (W, dy(-1480), -1480), (W, dy(-2230), -2230), (-W, dy(-2230), -2230)], (0, 4000, -1900))
    for P, z0, z1, x0, x1, hinges in ((P1, -800, -1400, 40, 640, (180, 480)), (P2, -1590, -2110, 90, 720, (240, 560))):
        for k, _ in s.BOTH:
            q = [P.uv(P.on(x=k * x, z=z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
            part('telo__deckhatches', 'Paint', P.solid(s.c.rounded(q, 55, lod(2, 1, 1, 0)), -3, 9), last=1)
            part('telo__deckpads', 'Paint', *[pad(k * x, z, P.on(x=0, z=z)[1] + 4) for x in hinges for z in (z0,)], last=0)
            part('telo__deckhandles', 'Paint', rod([P.on(x=k * (x0 + x1) / 2 + d, z=z1 + 70) + (0, h, 0) for d, h in ((-62, 0), (-56, 38), (56, 38), (62, 0))], 8, 4), last=0)
    part('telo__lifts', 'Paint', *[rod([(k * 800 + d, dy(z) + h, z) for d, h in ((-36, -4), (-30, 44), (30, 44), (36, -4))], 13, 4) for k, _ in s.BOTH for z in (-2150,)], last=0)

    # ================= the rear
    part('Cylinder05__hitch', 'Paint', hull_of([(x, q, z) for x in (-78, 78) for q, z in ((1090, -2430), (1110, -2470), (880, -2700), (840, -2690), (880, -2560))]), last=2)
    part('Cylinder05__hitchhole', 'Dark', hull_of([(x, q, z) for x in (-46, 46) for q, z in ((1058, -2528), (922, -2664), (912, -2654), (1048, -2518))]), last=1)
    my, mz = MUFFLER
    part('Mesh03__muffler', 'Muffler', turned([(0, -560), (90, -560), (130, -520), (130, 520), (90, 560), (0, 560)], (0, my, mz), (1, 0, 0), 16))
    part('Mesh03__straps', 'Paint', *[turned([(0, -16), (137, -16), (137, 16), (0, 16)], (x, my, mz), (1, 0, 0), 16) for x in (-330, 330)], last=1)
    x, y, z = PIPE
    part('Mesh03__pipes', 'Muffler', *[rod([(k * 540, my, mz), (k * 640, my - 4, mz), (k * 690, my - 50, mz - 8), (k * 700, my - 130, mz - 30), (k * x, y, z)][::1 if L < 2 else 2], 47, lod(12, 8, 5, 5)) for k, _ in s.BOTH], last=2)
    part('Mesh03__pipemouths', 'Dark', *[turned([(0, -6), (38, -6), (38, 3), (0, 3)], (k * x, y, z), (0, -0.92, -0.39), 10) for k, _ in s.BOTH], last=1)
    part('telo__rearhooks', 'Paint', *[solid([(-2320, 760), (-2420, 740), (-2500, 660), (-2500, 590), (-2430, 560), (-2320, 600)], *sorted((k * x, k * (x + 24))), 'side') for k, _ in s.BOTH for x in (800, 872)], last=1)
    part('telo__rearpins', 'Paint', *[turned([(0, -66), (22, -66), (22, 66), (0, 66)], (k * 848, 628, -2450), (1, 0, 0), 8) for k, _ in s.BOTH], last=0)
    # five smoke candles in their rack
    part('Line04__rack', 'Paint', box(120, 560, 1000, 1012, -2720, -2560), box(120, 560, 1096, 1106, -2720, -2560), box(120, 132, 1000, 1106, -2720, -2560), box(548, 560, 1000, 1106, -2720, -2560), last=1)
    part('Line04__candles', 'Paint', *[turned([(0, 0), (38, 0), (38, 160), (30, 168), (0, 168)], (170 + i * 85, 958, -2650), (0, 1, 0), 8) for i in range(5)], last=1)
    part('Line04__far', 'Paint', box(120, 560, 960, 1120, -2715, -2570), first=2)

    stowage(s, L, part, kind, F)


def stowage(s, L, part, kind, F):
    """What lies on the fenders; some of it differs from tank to tank."""
    box, rod, turned, solid = s.box, s.rod, s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    y = s.FENDER + 14
    # right: a spare wheel, the aerial and its trough, a tool box or cans
    n = lod(18, 12, 8, 7)
    W = s.WHEEL
    at = (1195, y, 1120)
    part('Krabice01__spare', 'Rubber', turned([(198, 4), (W, 4), (W, 88), (W - 7, 95), (198, 95)] if L == 0 else [(198, 4), (W, 4), (W, 95), (198, 95)], at, (0, 1, 0), n), last=1)
    part('Krabice01__sparedisc', 'Wheel', turned([(0, 10), (200, 10), (200, 92), (188, 92), (176, 58), (74, 46), (66, 90), (0, 96)], at, (0, 1, 0), n), last=1)
    part('Krabice01__sparefar', 'Rubber', turned([(0, 4), (W, 4), (W, 95), (0, 95)], at, (0, 1, 0), 8), first=2)
    z0, z1 = 640, -560
    part('Krabice01__trough', 'Wood', box(962, 972, y + 10, y + 78, z1, z0), box(1034, 1044, y + 10, y + 78, z1, z0), box(962, 1044, y + 6, y + 20, z1, z0), last=1)
    part('Krabice01__troughfar', 'Wood', box(962, 1044, y, y + 78, z1, z0), first=2)
    part('Krabice01__aerial', 'Steel', rod([(1003, y + 62, 720), (1003, y + 58, z1 + 20)], 8, 5), last=1)
    part('Krabice01__aerialfoot', 'Rubber', turned([(0, -10), (34, -10), (34, 30), (20, 60), (20, 95), (0, 95)], (1003, y, 725), (0, 1, 0), 10), last=1)
    can = lambda x, z: solid(s.c.rounded([(x - 82, y + 4), (x + 82, y + 4), (x + 82, y + 440), (x + 40, y + 468), (x - 82, y + 468)], 34, lod(3, 1, 0, 0)), z - 172, z + 172, 'end')      # noqa: E731
    if kind == 'desert':
        for name, k, zs in (('Krabice02', 1, (-1800, -2090)), ('Krabice03', -1, (-1800, -2090))):
            part(name + '__cans', 'Paint', *[can(k * x, z) for z in zs[:1] for x in (1050, 1225)], *[can(k * 1050, z) for z in zs[1:]] if k > 0 else [], last=2)
            part(name + '__cancaps', 'Paint', *[box(k * x + d - 9, k * x + d + 9, y + 460, y + 502, z - 95, z + 60) for z, xs in ((zs[0], (1050, 1225)), (zs[1], (1050,) if k > 0 else ())) for x in xs for d in (-46, 0, 46)],
                 *[box(k * x - 26, k * x + 26, y + 455, y + 496, z + 92, z + 146) for z, xs in ((zs[0], (1050, 1225)), (zs[1], (1050,) if k > 0 else ())) for x in xs], last=1)
            part(name + '__straps', 'Steel', box(*sorted((k * 955, k * 1318)), y + 236, y + 252, -1978, -1622), last=1)
    else:
        part('Krabice02__box', 'Paint', solid([(960, y), (1290, y), (1290, y + 150), (1276, y + 162), (960, y + 176)], -2130, -1640, 'end'))
        part('Krabice02__lid', 'Paint', solid([(952, y + 148), (1298, y + 142), (1298, y + 152), (1280, y + 168), (952, y + 184)], -2138, -1632, 'end'), last=1)
        part('Krabice02__locks', 'Steel', *[box(1286, 1302, y + 96, y + 156, z - 18, z + 18) for z in (-1760, -2010)], last=0)
        part('Krabice03__log', 'Canvas', rod([(-1060, y + 78, -1600), (-1060, y + 78, -2120)], 74, lod(9, 6, 5, 4)), rod([(-1212, y + 72, -1620), (-1212, y + 72, -2140)], 68, lod(9, 6, 5, 4)), last=2)
        part('Krabice03__straps', 'Dark', *[box(-1295, -975, y + 60, y + 158, z - 12, z + 12) for z in (-1740, -1990)], last=0)
    part('Krabice03__case', 'Paint', solid([(-965, y), (-1235, y), (-1235, y + 128), (-1222, y + 138), (-965, y + 138)], -120, 470, 'end'))
    part('Krabice03__caselocks', 'Steel', *[box(-1246, -1230, y + 80, y + 134, z - 16, z + 16) for z in (30, 320)], last=0)
    # left: jack, extinguisher, crowbar; right: spade and axe
    part('telo__jack', 'Steel', turned([(0, -250), (46, -250), (46, -180), (62, -176), (62, 90), (38, 96), (38, 220), (66, 226), (66, 250), (0, 250)], (-1130, y + 66, 1010), (0, 0, 1), 12), last=1)
    part('telo__jackfeet', 'Paint', *[box(-1200, -1060, y, y + 40, z - 14, z + 14) for z in (830, 1170)], last=0)
    part('telo__bottle', 'Paint', turned([(0, -210), (50, -210), (66, -190), (66, 150), (46, 180), (24, 190), (24, 225), (0, 225)], (-1340, y + 70, 620), (0, 0, 1), 12), last=1)
    part('telo__crowbar', 'Steel', rod([(-1395, y + 20, 1650), (-1395, y + 20, 160), (-1395, y + 32, 80)], 13, 5), last=1)
    part('telo__spadehandle', 'Wood', rod([(1372, y + 26, 540), (1372, y + 26, -520)], 18, 6), last=1)
    part('telo__spade', 'Steel', solid([(1372 - 18, 800), (1372 - 95, 780), (1372 - 100, 560), (1372 - 40, 530), (1372 + 40, 530), (1372 + 74, 560), (1372 + 74, 780), (1372 + 18, 800)], y + 16, y + 28, 'flat'), last=1)
    part('telo__axehandle', 'Wood', rod([(1262, y + 24, -80), (1290, y + 24, -760)], 17, 6), last=1)
    part('telo__axe', 'Steel', solid([(1236, -40), (1300, -34), (1376, -62), (1376, -168), (1300, -122), (1236, -118)], y + 10, y + 40, 'flat'), last=1)
    part('telo__clamps', 'Paint', *[box(x - 30, x + 30, y - 4, y + 50, z - 12, z + 12) for x, z in ((1372, 200), (1372, -300), (1284, -560), (-1395, 1300), (-1395, 500), (-1340, 540), (-1340, 740))], last=0)
    cable = [(z, 1040 + 0 * z) for z in ()]                                 # (none: it hung at the rear)
    del cable
    part('telo__cable', 'Steel', rod([(760, 1168, -2420), (620, 1196, -2370), (300, 1210, -2352), (-300, 1210, -2352), (-620, 1196, -2370), (-760, 1168, -2420)], 16, lod(6, 4, 4, 4)), last=1)
    part('telo__cableeyes', 'Steel', *[turned([(24, 0), (46, -13), (46, 13)], (k * 796, 1150, -2438), (0, 0.8, -0.6), 7) for k, _ in s.BOTH], last=0)
    if kind != 'desert':                                                    # spare track across the nose
        N = s.Plate([(-900, s.BEND[1], s.BEND[0]), (900, s.BEND[1], s.BEND[0]), (900, s.KNEE[1], s.KNEE[0]), (-900, s.KNEE[1], s.KNEE[0])], (0, 2000, 4000))
        many, wide = (9, 122) if kind == 'winter' else (11, 122)
        links = []
        for i in range(many):
            u, v = N.uv(N.on(x=(i - (many - 1) / 2) * wide, y=944))
            if L < 2:
                links += [N.solid([(u - 55, v - 168), (u + 55, v - 168), (u + 55, v + 168), (u - 55, v + 168)], 2, 40), N.solid([(u - 14, v - 178), (u + 14, v - 178), (u + 14, v + 178), (u - 14, v + 178)], 36, 74)][:lod(2, 2, 1, 1)]
        if L >= 2:
            links = [N.solid(s.rect(N, N.on(x=0, y=944), many * wide, 330), 0, 52)]
        part('telo__noselinks', 'Track', *links)
        part('telo__nosebar', 'Paint', N.solid(s.rect(N, N.on(x=0, y=944), many * wide + 90, 34), 74, 86), last=1)


def turret(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    G, C = s.GUN, s.CORNER
    part('vez__walls', 'Paint', hull_of([q for p in C.values() for q in (p, s.mirrored(p))]))
    part('vez__ring', 'Paint', turned([(0, -10), (800, -10), (800, 14), (0, 14)], (0, s.DECK, s.AXIS), (0, 1, 0), 32), last=1)
    x0, z0 = s.CUPOLA
    part('vez__bulge', 'Paint', turned([(0, -400), (374, -400), (374, 0), (0, 0)], (x0, s.ROOF, z0), (0, 1, 0), lod(28, 18, 12, 9)))

    # ---- the front: a drum with three windows, in which the gun's own shield turns
    n = lod(32, 20, 14, 12)
    drum = turned([(0, -668), (s.DRUM - 6, -668), (s.DRUM, -660), (s.DRUM, 660), (s.DRUM - 6, 668), (0, 668)] if L == 0 else [(0, -668), (s.DRUM, -668), (s.DRUM, 668), (0, 668)], G, (1, 0, 0), 16, n)
    low, high = G[1] - 116, G[1] + 108
    if L < 2:
        drum += ''.join(' | cut(%s)' % box(x0, x1, low, high, G[2] + 60, G[2] + 400) for x0, x1 in s.WINDOWS)
    part('vez__drum', 'Paint', drum)
    part('vez__windows', 'Dark', *[box(x0 + 1, x1 - 1, low + 1, high - 1, G[2] + 58, G[2] + 64) for x0, x1 in s.WINDOWS], last=1)
    if L == 0:                                                              # raised frames round them
        frames = []
        for x0, x1 in s.WINDOWS:
            P = lambda d: [(x0 - d, low - d), (x1 + d, low - d), (x1 + d, high + d), (x0 - d, high + d)]                # noqa: E731,B023
            frames.append(solid(P(20), G[2] + 100, G[2] + 300, 'end', [P(0)]) + ' | intersect(%s)' % turned([(0, -664), (s.DRUM + 9, -664), (s.DRUM + 9, 664), (0, 664)], G, (1, 0, 0), 16, n))
        part('vez__frames', 'Paint', *frames)
    S = 'Celo_veze01'
    for x0, x1 in s.WINDOWS:
        part(S + '__shield', 'Paint', turned([(0, x0 + 4), (218, x0 + 4), (218, x1 - 4), (0, x1 - 4)], G, (1, 0, 0), 16, lod(32, 20, 12, 12)) + ' | intersect(%s)' % box(-700, 700, G[1] - 196, G[1] + 196, G[2] + 90, G[2] + 300), last=1)
    part(S + '__plate', 'Paint', hull_of([(x, G[1] + q, G[2] + z) for x, q in ((-158, -54), (-130, -76), (130, -76), (158, -54), (158, 54), (130, 76), (-130, 76), (-158, 54)) for z in (190, 238)]), last=1)
    guns = [(x, G[1] - 42) for x in (338, 520)]
    part(S + '__mgs', 'Steel', *[turned([(0, 180), (15, 180), (15, 300), (13, 306), (13, 372), (17, 378), (17, 404), (8, 404), (8, 392), (0, 392)], (x, y, G[2]), (0, 0, 1), 10) for x, y in guns], last=1)
    part(S + '__mgholes', 'Dark', *[turned([(0, 214), (30, 214), (30, 221), (0, 221)], (x, y, G[2]), (0, 0, 1), 10) for x, y in guns], last=0)
    part(S + '__sight', 'Dark', box(-398, -338, G[1] - 30, G[1] + 14, G[2] + 205, G[2] + 221), last=1)
    B = 'BARREL02_00'
    P = [(0, 190), (62, 190), (62, 268), (50, 276), (50, 420), (42, 430), (29, 1390), (36, 1396), (36, 1441), (20, 1441), (20, 1400), (0, 1400)]
    part(B + '__tube', 'Paint', turned(P if L < 2 else [(0, 190), (52, 190), (44, 640), (30, 1441), (0, 1441)], G, (0, 0, 1), 16, lod(20, 14, 8, 6)))
    part(B + '__bore', 'Dark', turned([(0, 1398), (20, 1398), (20, 1404), (0, 1404)], G, (0, 0, 1), 10), last=0)

    # ---- the walls
    for k, _ in s.BOTH:
        T = s.turret_plate('door', k)
        z0, z1, y0, y1 = 235, -385, 1545, 1962
        leaves = []
        corner = lambda z, y: T.uv(T.on(z=z, y=y))                          # noqa: E731,B023
        mid = (z0 + z1) / 2
        for za, zb in ((z0, mid + 4), (mid - 4, z1)):
            q = [corner(z, y) for z, y in ((za, y0), (zb, y0), (zb, y1), (za, y1))]
            r = (46, 6, 6, 46) if za == z0 else (6, 46, 46, 6)
            leaves.append(T.solid(s.c.rounded(q, r, lod(3, 1, 0, 0)), -4, 16))
        frames = ('vez', 'vez') if k > 0 else ('Mesh01', 'Mesh04')
        part(frames[0] + '__door', 'Paint', leaves[0], last=2)
        part(frames[1] + '__door', 'Paint', leaves[1], last=2)
        F = frames[0], frames[1]
        up = T.at(0, 0, 1) - T.at(0, 0, 0)                                  # out of the wall
        m = T.on(z=122, y=1772)
        part(F[0] + '__flap', 'Paint', raised(s, T, m, 190, 122, 14, (12, 44), 17, lod(2, 1, 0, 0)), last=1)
        part(F[0] + '__slit', 'Dark', T.solid(s.rect(T, m - (0, 14, 0), 116, 11), 42, 46), last=0)
        part(F[1] + '__port', 'Paint', raised(s, T, T.on(z=-196, y=1785), 100, 150, 30, (12, 38), 13, lod(3, 1, 0, 0)), last=1)
        if L == 0:
            part(F[1] + '__portpin', 'Paint', rod([T.on(z=z, y=1862) + up * 28 for z in (-152, -240)], 12, 8))
            cone = [(0, 12), (17, 12), (16, 20), (6, 31), (0, 32)]
            part(F[0] + '__cones', 'Paint', *[turned(cone, T.on(z=z, y=y), up, 8) for z, y in ((8, 1905), (8, 1603), (-20, 1772))])
            part(F[1] + '__cones', 'Paint', turned(cone, T.on(z=-146, y=1603), up, 8))
            part(F[1] + '__seam', 'Paint', T.solid(s.rect(T, T.on(z=mid, y=(y0 + y1) / 2), 17, y1 - y0 - 12), 12, 23))
            part(F[1] + '__catch', 'Paint', T.solid(s.rect(T, T.on(z=mid - 2, y=1585), 50, 34), 12, 32), rod([T.on(z=mid - 2, y=y) + up * 34 for y in (1552, 1612)], 8, 6))
        # the hinges: a tube along each door's edge, its knuckles by turns the wall's and the door's, and the door's three with a strap to it
        ends = 1552, 1580, 1642, 1723, 1785, 1866, 1928, 1956
        for edge, e, frame in ((z0 + 9, -1, F[0]), (z1 - 9, 1, F[1])):
            at = lambda y, d=15: T.on(z=edge, y=y) + up * d                 # noqa: E731,B023
            if L == 0:
                part('vez__hinges', 'Paint', *[rod([at(ends[i] + 1.5), at(ends[i + 1] - 1.5)], 17, 10) for i in (0, 2, 4, 6)])
                part(frame + '__knuckles', 'Paint', *[rod([at(ends[i], 16), at(ends[i + 1], 16)], 20, 10) for i in (1, 3, 5)])
                part(frame + '__straps', 'Paint', *[hull_of([T.on(z=edge + e * d, y=(ends[i] + ends[i + 1]) / 2 + g * w) + up * h for d, w, h in ((0, 30, 14), (0, 30, 34), (62, 30, 14), (62, 30, 27), (76, 20, 14), (76, 20, 23)) for g in (-1, 1)])
                                                     for i in (1, 3, 5)])
            else:
                part('vez__hinges', 'Paint', rod([at(ends[0]), at(ends[-1])], 18, 6), last=1)
        part('vez__gutter', 'Paint', rod([T.on(z=z, y=y) + (k * 6, 0, 0) for z, y in ((z0 + 10, 1985), (z0 - 60, 2012), (z1 + 60, 2012), (z1 - 10, 1985))], 9, 4), last=0)
        A = s.turret_plate('front', k)                                      # the vision port ahead of the door
        m = A.on(z=640, y=1775)
        part('vez__visor', 'Paint', raised(s, A, m, 250, 135, 14, (-3, 36), 17, lod(2, 1, 0, 0)), last=2)
        part('vez__visorslit', 'Dark', A.solid(s.rect(A, m - (0, 12, 0), 130, 11), 34, 38), last=0)
        if L == 0:
            part('vez__visorbolts', 'Paint', *[turned([(0, -2), (15, -2), (14, 8), (6, 18), (0, 19)], A.on(z=z, y=1680), A.at(0, 0, 1) - A.at(0, 0, 0), 8) for z in (590, 690)])
        part('vez__lugs', 'Paint', turned([(0, -8), (30, -8), (30, 24), (44, 30), (44, 46), (0, 50)], A.on(z=960, y=1938), A.at(0, 0, 1) - A.at(0, 0, 0), 10), last=1)
        Q = s.turret_plate('back', k)                                       # a pistol port in the slanting rear wall
        o = Q.at(*(sum(Q.uv(p) for p in Q.P) / 4))
        part('vez__pistol', 'Paint', turned([(0, -6), (74, -6), (74, 12), (52, 40), (26, 56), (18, 74), (0, 76)], o + (0, -10, 0), Q.at(0, 0, 1) - Q.at(0, 0, 0), lod(12, 9, 6, 6)), last=2)

    # ---- the roof: two ports for signal flags, a hood over the sight
    for k, name in ((1, 'Box19'), (-1, 'Box04')):
        y = s.roof_y(700)
        part(name + '__port', 'Paint', turned([(0, -8), (112, -8), (112, 12), (96, 22), (0, 22)], (k * 330, y, 700), (0, 1, 0.055), lod(20, 12, 8, 6)), last=2)
        part(name + '__porthinge', 'Paint', box(k * 330 - 36, k * 330 + 36, y - 4, y + 34, 790, 850), last=0)
    part('vez__roofbar', 'Paint', rod([(x, s.roof_y(300) + h, 180) for x, h in ((-230, -4), (-222, 46), (222, 46), (230, -4))], 9, 6), last=0)

    # ---- the commander's cupola with its five visors
    at = (x0 := s.CUPOLA[0], s.ROOF, z0 := s.CUPOLA[1])
    n = lod(26, 18, 14, 10)
    P = [(0, -12), (384, -12), (384, 14), (364, 22), (364, 122), (384, 128), (384, 162), (356, 176), (350, 262), (338, 268), (0, 268)] if L < 2 else [(0, -12), (376, -12), (376, 160), (350, 180), (344, 268), (0, 268)]
    part('poklop__drum', 'Paint', turned(P, at, (0, 1, 0), 16, n))
    turns = [i * 72 for i in range(5)]
    block = lambda q, d, w, h, r, y: 'box(%s,%s,%s) | move(%s,0,%s) | rot(0,0,%.1f) | move%s' % (*(s.f(v) for v in (d, w, h, r, s.ROOF + y)), q, s.pt((x0, 0, z0)))       # noqa: E731
    part('poklop__visors', 'Paint', *[block(q + d, 46, 118, 92, 376, 68) for q in turns for d in (-22, 22)], last=1)
    part('poklop__slits', 'Dark', *[block(q, 8, 150, 40, 362, 74) for q in turns], last=1)
    half = lambda k: [(x0 + k * 5, z0 - 300)] + [(x0 + k * 300 * np.sin(t), z0 - 300 * np.cos(t)) for t in np.linspace(0.02, np.pi - 0.02, lod(15, 9, 6, 5))] + [(x0 + k * 5, z0 + 300)]       # noqa: E731
    part('poklop__lid', 'Paint', *[solid(half(k), s.ROOF + 262, s.ROOF + 284, 'flat') for k, _ in s.BOTH], last=2)
    part('poklop__lidhinges', 'Paint', *[box(*sorted((k * 285, k * 345)), s.ROOF + 262, s.ROOF + 294, z0 + d - 28, z0 + d + 28) for k, _ in s.BOTH for d in (-90, 90)],
         *[rod([(k * 60, s.ROOF + 282, z0 + d) if h == 0 else (k * 60, s.ROOF + 282 + h, z0 + d) for d, h in ((-46, 0), (-42, 30), (42, 30), (46, 0))], 7, 5) for k, _ in s.BOTH], last=0)

    # the machine gun beside the driver
    part('BARREL01_00__sleeve', 'Steel', turned([(0, 40), (24, 40), (24, 236), (17, 244), (17, 392), (22, 398), (22, 430), (9, 430), (9, 414), (0, 414)], s.MG, (0, 0, 1), lod(12, 8, 6, 5)))


def gear(s, L, part, kind):
    """The wheels, each about its axle; X from the tank's middle, for the right hand side."""
    turned, solid = s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    W, RIM = s.WHEEL, 199.0
    n0, n1 = lod(20, 14, 10, 8), lod(14, 10, 10, 8)

    # ---- the road wheels: two discs with a tyre each
    part('ROA__tyres', 'Rubber', turned([(0, 1280), (W, 1280), (W, 1375), (RIM - 2, 1375), (RIM - 2, 1300), (0, 1300)], O, X, 16, n0), last=1)
    part('ROA__inner', 'Rubber', turned([(0, 1095), (W, 1095), (W, 1190), (0, 1190)], O, X, 16, n1), last=1)
    part('ROA__far', 'Rubber', turned([(0, 1095), (W, 1095), (W, 1375), (0, 1375)], O, X, 16, n0), first=2)
    if L == 0:
        P = [(0, 1290), (RIM, 1290), (RIM, 1372), (188, 1372), (176, 1330), (90, 1322), (76, 1364), (0, 1388)]
    else:
        P = [(0, 1290), (RIM, 1290), (RIM, 1370), (176, 1328), (80, 1324), (66, 1376), (0, 1388)]
    part('ROA__dish', 'Wheel', turned(P, O, X, 16, n0), last=1)
    part('ROA__drum', 'Wheel', turned([(0, 1186), (90, 1186), (90, 1284), (0, 1284)], O, X, 8), last=0)

    # ---- the sprocket: two rings of 21 teeth, a disc with eight round holes
    r0, r1 = 386.0, s.SPROCKET
    teeth = lambda *q: [(r * np.sin(np.radians(i * 360 / 21 + d)), r * np.cos(np.radians(i * 360 / 21 + d))) for i in range(21) for r, d in q]       # noqa: E731
    plain = teeth((r0, -6.2), (r1, -1.2))
    holes = [s.circle(268 * np.sin(q), 268 * np.cos(q), 60, 8) for q in np.arange(8) * np.pi / 4 + np.pi / 8]
    if L < 2:
        part('SPR__disc', 'Wheel', solid(plain, 1318, 1342, 'side', holes if L == 0 else ()))
        part('SPR__ring', 'Wheel', solid(plain, 1128, 1150, 'side'))
    else:
        part('SPR__disc', 'Wheel', solid(s.circle(0, 0, 408, lod(0, 0, 14, 10)), 1130, 1340, 'side'))
    part('SPR__hub', 'Wheel', turned([(0, 1330), (182, 1330), (182, 1362), (160, 1374), (146, 1394), (40, 1408), (36, 1420), (0, 1420)] if L < 2 else [(0, 1330), (178, 1330), (150, 1392), (0, 1410)],
                                     O, X, 16, lod(22, 14, 10, 8)))
    part('SPR__drum', 'Wheel', turned([(0, 1090), (322, 1128), (322, 1150), (196, 1160), (196, 1322), (0, 1322)], O, X, 16, lod(18, 12, 10, 8)), last=1)

    # ---- the idler: eight spokes
    r = s.IDLER
    ring = lambda a, b: turned([(r - 44, a), (r, a), (r, b), (r - 44, b)], O, X, 16, lod(24, 14, 12, 10))      # noqa: E731
    wedge = lambda q: [(rr * np.sin(t), rr * np.cos(t)) for rr, t in ((290, q - 0.27), (295, q), (290, q + 0.27), (126, q + 0.11), (126, q - 0.11))]       # noqa: E731
    if L < 2:
        part('IDL__rings', 'Wheel', ring(1282, 1346), ring(1124, 1188))
        part('IDL__spokes', 'Wheel', solid(s.circle(0, 0, r - 20, lod(24, 14, 0, 0)), 1304, 1322, 'side', [wedge(q) for q in np.arange(8) * np.pi / 4]))
    else:
        part('IDL__rings', 'Wheel', turned([(0, 1140), (r, 1124), (r, 1346), (0, 1310)], O, X, 16, lod(0, 0, 12, 10)))
    part('IDL__hub', 'Wheel', turned([(0, 1124), (290, 1140), (290, 1156), (110, 1166), (110, 1316), (134, 1318), (134, 1334), (104, 1364), (0, 1388)], O, X, 16, lod(16, 12, 10, 8)), last=1)
