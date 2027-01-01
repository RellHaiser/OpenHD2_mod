"""The list of parts of the Panzer III Ausf. J (tools/panzer3j_source.py has its measures and explains the axes; X right, Y up, Z ahead, mm)."""
import numpy as np

from panzer3_parts import raised

a_ = np.array
ESCAPE = ((817, 962), (384, 977), (381, 785), (560, 690), (825, 676))      # the escape hatch in the hull's side: Z, Y
HINGES = (640, 386, -136, -543)                          # of the hatches in the glacis: X
HATCHES = (258, 768), (-671, -8)                         # these hatches, across
INTAKE = (-725.0, -1575.0)                               # the boxes with the engine's air gratings, along
PIPE = (780.0, 600.0, -2430.0)                           # the exhausts' mouths
STAYS = 1560.0, 629.0, -560.0, -1700.0                   # the fenders' stays
CONES = [(k * (x + e), y) for k in (1, -1) for x in (424, 716) for y, e in ((1076, 6), (996, 0), (911, -6))]       # the rear plate's bolts: X, Y


def cone(s, p, out, r=15, h=18, n=6):
    """A bolt with a pointed head."""
    return s.turned([(0, -2), (r, -2), (r * 0.80, h * 0.45), (0, h)], p, out, 16, n)


def nut(s, p, out, r=12, h=10):
    return s.turned([(0, -2), (r, -2), (r * 0.86, h), (0, h)], p, out, 16, 6)


def small(s, p, out, r, h, n):
    """One of the smallest bolts; a tank with PLAIN has simple cones."""
    return s.turned([(0, -2), (r, -2), (0, h)], p, out, 16, n) if getattr(s, 'PLAIN', False) else None


def few(s, L):
    """The burnt-out tank's wheels: the first far level's with fewer sides (wreck() in build_panzer3.py)."""
    return L == 1 and getattr(s, 'FEW', False)


def hinge(s, L, P, p, wide, deep, bolts):
    """A hatch's hinge on the plate P: two leaves, the knuckle between them; four bolts, which go to the list `bolts`."""
    u, v = P.uv(p)
    leaf = lambda d: P.solid(s.c.rounded([(u + a * wide / 2, v + d * 26 + b * deep / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 9, 0), -3, 9)      # noqa: E731
    out = [leaf(-1), leaf(1), s.rod([P.at(u - wide * 0.42, v, 11), P.at(u + wide * 0.42, v, 11)], 10, 6)]
    if L == 0:
        way = P.at(0, 0, 1) - P.at(0, 0, 0)
        bolts += [small(s, P.at(u + a * wide * 0.31, v + b * 29, 9), way, 13, 13, 6) or cone(s, P.at(u + a * wide * 0.31, v + b * 29, 9), way, 11, 17, 5) for a in (-1, 1) for b in (-1, 1)]
    return out


def pyramid(s, T, m, w, h, r, n, top=44, flat=(0.16, 0.10)):
    """A vision port: an upright rim, from there four faces up to a small flat."""
    P = [T.at(*p, e) for q, e in ((s.rect(T, m, w, h, *((r, n) if n else ())), -3), (s.rect(T, m, w, h, *((r, n) if n else ())), 13), (s.rect(T, m, w * flat[0], h * flat[1]), top)) for p in q]
    return s.hull_of(P)


def hull(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, W, D = s.TUB, s.UPPER, s.DECK
    fz = s.front_z
    side = lambda P, x0, x1, *h: [solid(P, *sorted((k * x0, k * x1)), 'side', *h) for k, _ in s.BOTH]               # noqa: E731

    # ================= plates
    part('telo__upper', 'Paint', solid([(fz(1180), 1180), (fz(D), D), *s.AFT[:3], (-2470, 1180)], -W, W, 'side'))
    part('telo__tub', 'Paint', solid([s.FOOT, s.BEND, s.KNEE, s.CHIN, *s.KEEL, (-2060, s.FLOOR), (-2330, 395), (-2330, 1200), (fz(1200), 1200)], -B, B, 'side'))
    # the rear plate, its cheeks, the lip of the deck bent down over it
    r0, r1 = s.REAR
    part('telo__overhang', 'Paint', solid([(-2466, 1200), (r0[0], r0[1]), r1, (r1[0] + 48, r1[1] - 4), (r0[0] + 52, r0[1] - 60), (-2330, 1070), (-2330, 1200)], -B + 25, B - 25, 'side'),
         *side([(-2320, 1190), (-2466, 1190), (r0[0] - 3, r0[1]), (r1[0] - 3, r1[1] - 6), (-2320, 838)], B - 30, B + 3))
    lip = [(-2440, 1246), (-2468, 1240), (-2578, 1116), (-2569, 1108), (-2462, 1228), (-2440, 1234)]
    part('Box01__strip', 'Paint', solid(lip, -W - 6, W + 6, 'side'))
    if L == 0:
        part('telo__welds', 'Paint', *[rod([(k * (W + 3), y, z) for z, y in ((-2462, 1236), (-2574, 1110))], 9, 5) for k, _ in s.BOTH],
             *[rod([(k * W, y, fz(y) - 2) for y in (1256, D - 2)], 8, 5) for k, _ in s.BOTH])
    # towing eyes: the side plates' ends, ahead
    eye = [(2520, 1078), (2600, 1026), (2688, 958), (2752, 912), (2784, 862), (2776, 806), (2742, 778), (2676, 776), (2632, 800), (2570, 640), (2500, 640)]
    hole = s.circle(2716, 848, 34, lod(14, 8, 6, 5))
    part('telo__eyes', 'Paint', *side(eye, B - 28, B + 5, [hole] if L < 2 else ()), last=2)
    if L == 0:
        part('telo__eyerings', 'Paint', *[turned([(36, -6), (52, -6), (52, 6), (36, 6)], (k * x, 848, 2716), (1, 0, 0), 10) for k, _ in s.BOTH for x in (B + 7,)])
    # behind: a loop of plate with a pin through it
    loop = [(-2320, 860), (-2380, 850), (-2478, 800), (-2510, 742), (-2486, 690), (-2420, 670), (-2320, 690)]
    part('telo__rearhooks', 'Paint', *[solid(loop, *sorted((k * x, k * (x + 22))), 'side', [[(-2352, 812), (-2392, 806), (-2438, 780), (-2424, 756), (-2352, 740)]] if L == 0 else ()) for k, _ in s.BOTH for x in (B - 4, B - 96)], last=1)
    part('telo__rearpins', 'Paint', *[turned([(0, -112), (15, -112), (15, 30), (27, 34), (27, 46), (0, 48)], (k * (B - 0), 722, -2446), (k, 0, 0), 10) for k, _ in s.BOTH], last=0)

    fittings(s, L, part)
    suspension(s, L, part)
    fenders(s, L, part, kind)
    deck(s, L, part, kind)


def fittings(s, L, part, escape=ESCAPE):
    """On the hull's sides: the final drives, the idlers' cranks, the escape hatches."""
    rod, turned, solid, hull_of = s.rod, s.turned, s.solid, s.hull_of
    B = s.TUB
    side = lambda P, x0, x1, *h: [solid(P, *sorted((k * x0, k * x1)), 'side', *h) for k, _ in s.BOTH]               # noqa: E731
    # the final drive's housing: a cover with ribs, a ring of bolts
    dy, dz = s.DRIVE
    at = lambda k: (0, dy, dz)                                              # noqa: E731
    drive = [(0, 900), (285, 900), (285, 944), (268, 956), (226, 956), (210, 972), (150, 985), (118, 1012), (112, 1075), (0, 1075)] if L == 0 else [(0, 900), (285, 900), (285, 950), (130, 985), (112, 1075), (0, 1075)]
    PLAIN = getattr(s, 'PLAIN', False)
    part('telo__drives', 'Paint', *[turned(drive, at(k), (k, 0, 0), 24) for k, _ in s.BOTH], last=1)
    if L == 0:
        ribs, bolts = [], []
        for k, _ in s.BOTH:
            for i in range(9):
                t = np.radians(40 * i + 15)
                e, n = a_((np.sin(t), np.cos(t))), a_((np.cos(t), -np.sin(t)))
                P = [(x, dy + (e * r + n * q)[1], dz + (e * r + n * q)[0]) for r, x in ((112, 1016), (222, 978), (112, 950), (222, 950)) for q in (-5, 5)]
                ribs.append(hull_of([(k * x, y, z) for x, y, z in P]))
            bolts += [nut(s, (k * 956, dy + 248 * np.cos(t), dz + 248 * np.sin(t)), (k, 0, 0), 10, 9) for t in np.arange(12) * np.pi / 6]
        part('telo__driveribs', 'Paint', *ribs)
        if not PLAIN:
            part('telo__drivebolts', 'Paint', *bolts)
    # the idler's crank and the track's adjuster
    part('telo__idlerarms', 'Paint', *[turned([(0, 900), (118, 900), (118, 985), (76, 1000), (70, 1070), (0, 1070)], (0, 646, s.IDLE), (k, 0, 0), 14) for k, _ in s.BOTH],
         *side([(s.IDLE + 60, 700), (s.IDLE - 40, 745), (-2310, 800), (-2330, 770), (-2330, 640), (s.IDLE - 40, 560), (s.IDLE + 60, 590)], B - 5, B + 46), last=1)
    part('telo__escape', 'Paint', *side(escape, B - 5, B + 14), last=2)
    for k, _ in s.BOTH:                                                     # its hinge: a leaf on the hatch, one on the hull, five knuckles, bolts
        X = lambda *v: sorted(k * (B + e) for e in v)                       # noqa: E731,B023
        if L == 0:
            part('telo__escapehinges', 'Paint', solid([(812, 944), (742, 944), (730, 932), (730, 718), (742, 706), (812, 706)], *X(8, 24), 'side'),
                 solid([(968, 930), (956, 942), (838, 942), (838, 708), (956, 708), (968, 720)], *X(-4, 14), 'side'),
                 *[rod([(k * (B + 17), 706 + 47.6 * i + 1, 825), (k * (B + 17), 706 + 47.6 * (i + 1) - 1, 825)], 19 if i % 2 else 16, 8) for i in range(5)])
            part('telo__escapebolts', 'Paint', *[small(s, (k * (B + e), y, z), (k, 0, 0), 14, 12, 6) or cone(s, (k * (B + e), y, z), (k, 0, 0), 13, 13) for z, e in ((770, 24), (888, 14), (936, 14)) for y in (748, 825, 902)])
            part('telo__escapelock', 'Paint', turned([(0, 12), (26, 12), (26, 20), (12, 24), (0, 24)], (k * B, 860, 470), (k, 0, 0), 14))
        else:
            part('telo__escapehinges', 'Paint', solid([(812, 944), (730, 944), (730, 706), (812, 706)], *X(8, 24), 'side'), solid([(968, 942), (838, 942), (838, 708), (968, 708)], *X(-4, 14), 'side'),
                 rod([(k * (B + 17), y, 825) for y in (706, 944)], 19, 6), last=1)


def suspension(s, L, part):
    """Arms, dampers, what the arms strike against, return rollers."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    B = s.TUB
    bumps, buffers, arms, damp, bolts = [], [], [], [], []
    for k, q in s.BOTH:
        for i in range(6):
            z = s.FIRST + (s.SHIFT if k > 0 else 0) - i * s.STEP
            span = lambda x0, x1: sorted((k * (B + x0), k * (B + x1)))      # noqa: E731,B023
            if L == 0:                                                      # every arm hangs on its bar 40 cm ahead of its wheel
                arms.append(turned([(0, 920), (98, 920), (98, 934), (78, 944), (72, 1010), (0, 1012)], (0, 470, z + 400), (k, 0, 0), 8))
                turn = np.arctan2(170, 400) + np.linspace(-np.pi / 2, np.pi / 2, 4)
                arms.append(solid([(at + r * np.cos(t + h), y + r * np.sin(t + h)) for at, y, r, h in ((z + 400, 470, 58, 0), (z, 300, 50, np.pi)) for t in turn], *sorted((k * 985, k * 1035)), 'side'))
            if 0 < i < 5:                                                   # an open bracket: two side plates on a bottom with a lip, rubber below
                w = z + 150
                wall = [(k * (B + x), y) for x, y in ((-4, 556), (96, 556), (96, 604), (20, 692), (-4, 692))]
                bumps += [solid(wall, w + a, w + a + 10, 'end') for a in (-56, 46)] + [box(*span(-4, 96), 550, 562, w - 47, w + 47)]
                if L == 0:
                    bumps += [box(*span(86, 97), 560, 604, w - 47, w + 47)]
                    bolts += [small(s, (k * (B + 97), 584, w + a), (k, 0, 0), 11, 9, 6) or nut(s, (k * (B + 97), 584, w + a), (k, 0, 0), 9, 8) for a in (-26, 26)]
                    buffers.append(hull_of([(k * (B + x), y, w + e * d) for x, y, d in ((12, 552, 40), (88, 552, 40), (24, 504, 30), (76, 504, 30)) for e in (-1, 1)]))
                else:
                    buffers.append(box(*span(16, 86), 510, 552, w - 36, w + 36))
            else:                                                           # the first and the last wheel have a strut with a round one, and a damper
                y = 690
                if L < 2:
                    bumps.append(hull_of([(k * (B + x), y + h, z + e * d) for x, h, d in ((-4, 82, 26), (14, 82, 22), (22, 40, 22), (90, -84, 34), (90, -96, 34), (-4, -96, 40)) for e in (-1, 1)]))
                    bumps.append(turned([(0, 582), (56, 582), (56, 598), (0, 598)], (k * (B + 58), 0, z), (0, 1, 0), 12))
                    buffers.append(turned([(0, 520), (28, 520), (46, 583), (0, 583)], (k * (B + 58), 0, z), (0, 1, 0), 12))
                if L == 0:
                    bolts += [cone(s, (k * (B + 15), 752, z), (k, 0, 0), 15, 14), cone(s, (k * (B + 34), 618, z + 26), (k, 0, 0), 10, 9), cone(s, (k * (B + 34), 618, z - 26), (k, 0, 0), 10, 9)]
                tube = [(0, 480), (38, 480), (43, 496), (43, 664), (52, 676), (52, 852), (32, 872), (0, 872)] if L == 0 else [(0, 470), (43, 480), (52, 860), (0, 872)]
                damp.append(turned(tube, (k * 984, 0, z + 180), (0, 1, 0), 10))
                if L == 0:                                                  # its two eyes: below on the arm, above on a console
                    damp += [turned([(0, -34), (34, -34), (34, 34), (0, 34)], (k * 984, 456, z + 180), (1, 0, 0), 8), turned([(0, -30), (34, -30), (34, 30), (0, 30)], (k * 984, 892, z + 180), (1, 0, 0), 8)]
                    damp.append(hull_of([(k * (B + x), y_, z + 180 + e * d) for x, y_, d in ((-4, 1010, 34), (-4, 860, 62), (30, 1010, 30), (24, 850, 40)) for e in (-1, 1)]))
                    bolts += [cone(s, (k * 1014, 892, z + 180), (k, 0, 0), 20, 12), cone(s, (k * 1018, 456, z + 180), (k, 0, 0), 20, 12)]
                    bolts += [small(s, (k * (B + 26), 868, z + 180 + e * 48), (k, 0, 0), 11, 9, 6) or nut(s, (k * (B + 26), 868 + 0 * e, z + 180 + e * 48), (k, 0, 0), 9, 8) for e in (-1, 1)]
    part('telo__arms', 'Paint', *arms, last=0)
    part('telo__bumps', 'Paint', *bumps, last=1)
    part('telo__buffers', 'Rubber', *buffers, last=1)
    part('telo__dampers', 'Paint', *damp, last=1)
    part('telo__gearbolts', 'Paint', *bolts, last=0)
    zs, y = s.ROLLERS
    R = s.ROLLER
    names = {1: ('Cylinder46', 'Cylinder47', 'Cylinder48'), -1: ('Cylinder22', 'Cylinder04', 'Cylinder21')}
    for k, _ in s.BOTH:
        for z, name in zip(zs[k], names[k]):
            at, to = (0, y, z), (k, 0, 0)
            ring = lambda x: [(0, x), (R, x), (R, x + 60), (R - 6, x + 66), (0, x + 66)] if L == 0 else [(0, x), (R, x), (R, x + 66), (0, x + 66)]       # noqa: E731
            outer = ring(1296)[:-1] + [(104, 1362), (104, 1310), (0, 1310)]
            part(name + '__tyres', 'Rubber', turned(outer, at, to, 18), turned([(0, 1128), (R, 1128), (R, 1194), (0, 1194)], at, to, 14), last=1)
            part(name + '__far', 'Rubber', turned([(0, 1128), (R, 1128), (R, 1362), (0, 1362)], at, to, 24), first=2)
            part(name + '__dish', 'Wheel', turned([(0, 1300), (107, 1300), (107, 1358), (97, 1358), (89, 1330), (51, 1327), (44, 1364), (0, 1372)] if L == 0 else [(0, 1300), (106, 1300), (106, 1356), (0, 1340)], at, to, 16), last=1)
            if L == 0:
                part(name + '__bolts', 'Wheel', *[nut(s, (k * 1328, y + 69 * np.cos(t), z + 69 * np.sin(t)), to, 8, 10) for t in np.arange(6) * np.pi / 3])
            part(name + '__drum', 'Wheel', turned([(0, 1191), (62, 1191), (62, 1300), (0, 1300)], at, to, 12), last=1)
            part(name + '__arm', 'Paint', turned([(0, 920), (92, 920), (92, 936), (60, 975), (56, 1132), (0, 1132)], at, to, 12), last=1)


def fenders(s, L, part, kind, stays=STAYS, angle=(-2300, 1640), notek=2130, lamp=2096, tail=-2230):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    B, W, y, O = s.TUB, s.UPPER, s.FENDER, s.OUTER
    top = [s.LEVEL, s.HINGE]
    up = lambda P, h: [(z, q + h) for z, q in P]                            # noqa: E731
    line = lambda a, b: [a, s.HEEL] if b else [s.HEEL]                      # noqa: E731,F841
    for k, name in ((1, 'Loft04'), (-1, 'Loft05')):
        X = lambda *v: sorted(k * x for x in v)                             # noqa: E731,B023
        run = [s.HINGE, s.LEVEL, s.HEEL]
        part(name + '__fender', 'Paint', solid(up(run, 14) + run[::-1], *X(B - 6, O), 'side'))
        flap = lambda a, b: up([a, b], 14) + [(b[0], b[1]), (a[0], a[1])]   # noqa: E731
        part(name + '__flaps', 'Paint', solid(flap(s.HINGE, s.TIP), *X(B + 32, O), 'side'), solid(flap(s.HEEL, s.TAIL), *X(B + 75, O), 'side'))
        # the edge bent down, in three lengths; the flaps' own
        if L < 3:
            seams = [(s.HINGE, s.LEVEL, (741, y)), ((729, y), (-900, y)), ((-912, y), s.HEEL)] if L < 2 else [run]
            part(name + '__lip', 'Paint', *[solid(up(P, 13) + up(P, -44)[::-1], *X(O - 9, O + 4), 'side') for P in seams],
                 *[solid(up([a, b], 13) + [(b[0], b[1] - 6), (b[0] - d * 34, b[1] - 34), (a[0] - d * 26, a[1] - 40)], *X(O - 9, O + 4), 'side') for a, b, d in ((s.HINGE, s.TIP, 1), (s.HEEL, s.TAIL, -1))])
        # piano hinges at the flaps, with their screws
        for (z, q), (zt, qt), x0 in ((s.HINGE, s.TIP, B + 36), (s.HEEL, s.TAIL, B + 78)):
            if L < 2:
                part(name + '__hinge', 'Paint', rod([(k * x0, q + 17, z), (k * (O - 4), q + 17, z)], 10, 8))
            if L == 0:
                away = a_((0.0, abs(zt - z), (q - qt) * np.sign(zt - z)))
                away /= np.linalg.norm(away)
                for i in range(6):
                    x = x0 + 40 + i * (O - x0 - 80) / 5
                    part(name + '__hingeleaves', 'Paint', hull_of([(k * (x + a * 26), q + 14 + (qt - q) * b * t / 370 + h, z + (zt - z) * b * t / 370) for a in (-1, 1) for t in (6, 40) for b in (1,) for h in (0, 7)]))
                    part(name + '__hingescrews', 'Paint', *[small(s, e, away, 9, 7, 6) or nut(s, e, away, 7, 5) for e in (a_((k * x, q + 21 + (qt - q) * 26 / 370, z + (zt - z) * 26 / 370)),)])
        if L == 0:
            # tubes from the hull down to the edge, a foot at each end
            for z in stays:
                q = s.fender_y(z)
                a, b = a_((k * (W + 6), q + 92, z + 285)), a_((k * (O - 62), q + 20, z))
                part(name + '__stays', 'Paint', rod([a, b], 19, 8), hull_of([(b[0] + k * dx, q + h, z + dz) for dx in (-34, 34) for dz in (-34, 34) for h in (-2, 8)]),
                     hull_of([(k * (W + dx), a[1] + dy, a[2] + dz) for dx, dy, dz in ((-3, 40, 34), (-3, -40, 34), (-3, 40, -34), (-3, -40, -34), (14, 26, 20), (14, -26, 20), (14, 26, -20), (14, -26, -20))]))
                part(name + '__stays', 'Paint', solid([(b[2] - 30, q), (b[2] + 26, q), (b[2] + 14, q + 58), (b[2], q + 66), (b[2] - 14, q + 58)], *X(O - 58, O - 48), 'side'))
            # an angle along the hull carries the fender
            part(name + '__angle', 'Paint', box(*X(B - 4, B + 62), y - 12, y, *angle), box(*X(B - 4, B + 8), y - 60, y, *angle))
            part(name + '__anglebolts', 'Paint', *[small(s, (k * (B + 8), y - 34, z), (k, 0, 0), 11, 9, 6) or nut(s, (k * (B + 8), y - 34, z), (k, 0, 0), 10, 9) for z in np.arange(angle[0] + 100, angle[1], 320)])
    # lamps: on the left the shaded driving light, on the right a small one; behind, the light to keep the distance by
    q = s.fender_y(notek)
    p = (-1140, q, notek)
    part('Loft05__notek', 'Paint', turned([(0, -2), (36, -2), (36, 6), (17, 12), (15, 44), (24, 48), (24, 60), (0, 62)], p, (0, 1, 0), 14), last=1)
    if L < 2:
        ring = lambda h, a, b, d: [(p[0] + a * np.sin(t), q + h, p[2] + d + (b * np.cos(t) if np.cos(t) > 0 else 0.72 * a * np.cos(t))) for t in np.linspace(0, 2 * np.pi, (12, 8)[L], endpoint=False)]       # noqa: E731
        part('Loft05__notekhead', 'Paint', hull_of(ring(54, 58, 92, 0) + ring(72, 64, 100, 0) + ring(98, 44, 52, -6) + ring(108, 20, 22, -8)))
    q = s.fender_y(lamp)
    p = (1420, q + 62, lamp)
    part('Loft04__lamps', 'Paint', turned([(0, -34), (30, -32), (44, -20), (46, 12), (38, 14), (36, 6), (0, 6)], p, (0, 0, 1), 18), solid([(1388, q - 1), (1452, q - 1), (1432, q + 24), (1408, q + 24)], lamp - 12, lamp, 'end'), last=1)
    part('Loft04__lampglass', 'Lens', turned([(0, 5), (37, 5), (32, 11), (0, 13)], p, (0, 0, 1), 16), last=1)
    p = (-1390, y + 78, tail)
    part('Loft05__rearlamp', 'Paint', box(p[0] - 52, p[0] + 52, p[1] - 26, p[1] + 30, p[2] - 26, p[2] + 26), box(p[0] - 8, p[0] + 8, y + 12, p[1], p[2] - 10, p[2] + 10), box(p[0] - 56, p[0] + 56, p[1] + 26, p[1] + 34, p[2] - 48, p[2] + 28), last=1)
    part('Loft05__rearlampglass', 'Lens', *[box(p[0] + a - 9, p[0] + a + 9, p[1] - 14, p[1] + 14, p[2] - 28, p[2] - 25) for a in (-34, -12, 12, 34)], last=0)


def front(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    W, D = s.UPPER, s.DECK
    fz, gy = s.front_z, s.glacis_y
    F = s.Plate([(-W, 1250, fz(1250)), (W, 1250, fz(1250)), (W, D, fz(D)), (-W, D, fz(D))], (0, 1400, 4000))
    out = F.at(0, 0, 1) - F.at(0, 0, 0)

    # ---- the driver's visor: a thick bar that comes down over a block with the glass
    x = s.DRIVER
    bar = [(-6, 1470), (16, 1466), (92, 1424), (98, 1412), (98, 1376), (84, 1356), (-6, 1356)]
    P = [(X, y, fz(y) + z) for z, y in bar for X in (x - 262, x + 262)]
    if L < 2:                                                               # (its ends are cut back)
        P = [(x + e * w, y, fz(y) + z) for z, y in bar for e in (-1, 1) for w in ((262,) if z < 30 else (238,))]
    part('telo__visor', 'Paint', hull_of(P))
    # (what stands behind the bar ends above the driver's eye, or he would see it as a line across his slit)
    block = lambda x0, x1, y0, y1, d: hull_of([(X, y, fz(y) + z) for X in (x0, x1) for y in (y0, y1) for z in (-6, d if y == y1 else d - 14)])        # noqa: E731
    part('telo__visorblock', 'Paint', block(x - 212, x - 150, 1262, 1380, 74), block(x + 150, x + 212, 1262, 1380, 74), block(x - 212, x + 212, 1246, 1296, 74), last=1)
    part('telo__visorblock', 'Paint', block(x - 212, x + 212, 1246, 1358, 74), first=2, last=2)
    part('telo__visorslit', 'Dark', block(x - 151, x + 151, 1294, 1380, 34), last=1)
    part('telo__visorglass', 'Lens', block(x - 120, x + 120, 1306, 1380, 40), last=0)
    if L == 0:
        part('telo__visorholes', 'Dark', *[turned([(0, -2), (10, -2), (10, 1.5), (0, 1.5)], F.on(x=x + a, y=1502), out, 10) for a in (-34, 34)])
        part('telo__visorbolts', 'Paint', *[cone(s, F.on(x=x + a, y=y), out, 13, 12) for a, y in ((-240, 1310), (240, 1310))])
    # ---- the ball mount
    g = F.on(x=s.GUNNER, y=1380)
    ball = 'sphere(168,segs=%d) | move%s' % (lod(28, 16, 10, 8), s.pt(g - out * 78))
    if L < 2:
        ball += ' | cut(%s)' % box(s.GUNNER - 92, s.GUNNER + 52, 1338, 1440, g[2] + 28, g[2] + 300)
    part('telo__mgball', 'Paint', ball)
    part('telo__mgframe', 'Paint', turned([(150, -4), (174, -4), (174, 9), (160, 16), (150, 16)] if L == 0 else [(0, -4), (170, -4), (158, 14), (0, 14)], g, out, 26), last=1)
    part('telo__mgport', 'Dark', box(s.GUNNER - 91, s.GUNNER + 51, 1339, 1439, g[2] + 24, g[2] + 30), last=1)
    part('telo__mginner', 'Paint', 'sphere(50,segs=%d) | move%s' % (lod(16, 10, 6, 6), s.pt((s.MG[0], s.MG[1], g[2] + 22))), last=1)
    # ---- the strip that keeps splashes off the visor
    a, b = -58, -815
    part('telo__splash', 'Paint', hull_of([(X + e * h, gy(z) + y, z) for X, h in ((a, 16), (b, -16)) for z, y, e in ((1846, -4, 0), (1920, -4, 0), (1872, 44, 1), (1882, 46, 1))]), last=2)

    # ---- the hatches in the glacis
    G = s.Plate([(-900, *s.FOOT[::-1]), (900, *s.FOOT[::-1]), (900, *s.BEND[::-1]), (-900, *s.BEND[::-1])], (0, 5000, 2000))
    for x0, x1 in HATCHES:
        q = [G.uv(G.on(x=X, z=z)) for X, z in ((x0, 1945), (x1, 1945), (x1, 2318), (x0, 2318))]
        part('telo__hatches', 'Paint', G.solid(s.c.rounded(q, 40, lod(3, 1, 0, 0)), -4, 7), last=1)
        if L == 0:
            part('telo__hatchlocks', 'Paint', turned([(0, 4), (17, 4), (17, 12), (0, 13)], G.on(x=(x0 + x1) / 2, z=1985), (0, 1, 0.12), 12))
    bolts = []
    for X in HINGES:
        part('telo__pads', 'Paint', *hinge(s, L, G, G.on(x=X, z=2322), 128, 42, bolts), last=1)
    part('telo__padbolts', 'Paint', *bolts, last=0)
    # ---- the air scoops of the brakes
    N = s.Plate([(-900, *s.BEND[::-1]), (900, *s.BEND[::-1]), (900, *s.KNEE[::-1]), (-900, *s.KNEE[::-1])], (0, 2000, 4000))
    way = N.at(0, 0, 1) - N.at(0, 0, 0)
    for k, _ in s.BOTH:
        x, z, r = k * 612, 2436, 84
        half = lambda r, n: [(x + r * np.cos(t), z + r * np.sin(t)) for t in np.linspace(0, np.pi, n)]      # noqa: E731,B023
        n = lod(13, 7, 4, 3)
        part('telo__scoops', 'Paint', solid(half(r, n) + (half(r - 17, n)[::-1] if L == 0 else []), 1050, 1186, 'flat'), last=2)
        part('telo__scooptops', 'Paint', solid([(x + (r - 6) * np.cos(t), z + 1 + (r - 6) * np.sin(t)) for t in np.linspace(0, np.pi, n)], 1160, 1172, 'flat'), last=0)
        if L == 0:                                                          # their flange: a band round them on the slope, with an ear at each end
            rim = [(x + (r + e) * np.cos(t), z + (r + e) * np.sin(t)) for e, T in ((-4, np.linspace(-0.12, np.pi + 0.12, 9)), (22, np.linspace(np.pi + 0.12, -0.12, 9))) for t in T]
            part('telo__scoopflanges', 'Paint', N.solid([N.uv(N.on(x=X, z=Z)) for X, Z in rim], -3, 13))
            for e in (-1, 1):
                p = N.on(x=x + e * (r + 22), z=z + 6)
                part('telo__scoopflanges', 'Paint', N.solid(s.c.rounded([N.uv(p) + d for d in ((-26, -24), (26, -24), (26, 24), (-26, 24))], 14, 2), -3, 15))
                part('telo__scoopbolts', 'Paint', cone(s, p + way * 15, way, 13, 13))
    # ---- headlamps on their posts
    for k, name in ((-1, 'Cylinder06'), (1, 'Cylinder51')):
        p = (k * 815, 1306, 2392)
        P = [(0, -104), (24, -100), (54, -72), (72, -22), (74, 24), (82, 26), (82, 44), (72, 44), (70, 30), (0, 30)] if L == 0 else [(0, -104), (54, -72), (80, 26), (80, 44), (70, 30), (0, 30)]
        part(name + '__lamp', 'Paint', turned(P, p, (0, 0, 1), 16), last=2)
        part(name + '__glass', 'Lens', turned([(0, 28), (71, 28), (66, 42), (38, 52), (0, 55)], p, (0, 0, 1), 16), last=2)
        part(name + '__foot', 'Paint', turned([(0, 0), (40, 0), (40, 9), (18, 16), (14, 70), (22, 74), (22, 92), (0, 92)], (p[0], gy(2380) - 3, 2380), (0, 1, 0), 14), last=1)
        if L == 0:
            part(name + '__cable', 'Rubber', rod([(p[0] - k * 20, p[1] - 40, 2320), (p[0] - k * 34, p[1] - 80, 2300), (p[0] - k * 50, gy(2280) + 12, 2280), (p[0] - k * 60, gy(2230) + 6, 2230)], 7, 5))
    # ---- the rack for spare links on the nose
    if kind in ('desert', 'winter'):
        Q = s.Plate([(-900, *s.KNEE[::-1]), (900, *s.KNEE[::-1]), (900, *s.CHIN[::-1]), (-900, *s.CHIN[::-1])], (0, 700, 9000))
        links(s, L, part, Q, 0, 720, 9, 'nose')
        shelf = [(X, y, s.nose_z(y) + z) for X in (-770, 770) for y, z in ((548, -4), (524, -4), (536, 86), (524, 86))]
        part('telo__noserack', 'Paint', hull_of(shelf), hull_of([(X, y, s.nose_z(524) + z) for X in (-770, 770) for y in (528, 566) for z in (80, 89)]), last=2)
    if kind == 'winter':
        links(s, L, part, N, 0, None, 7, 'glacis')


def links(s, L, part, P, x, y, many, name):
    """A row of spare links across a plate, upright side by side: the plate with its windows, the bar in two halves, the horn."""
    wide = 126.0
    mid = P.uv(P.on(x=x, y=y) if y else sum(P.P) / 4)
    if L >= 2:
        part('telo__%slinks' % name, 'Track', P.solid([mid + (a * many * wide / 2, b * 192) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0, 56))
        return
    e = np.sign((P.at(1, 0) - P.at(0, 0))[0])
    out = []
    for i in range(many):
        m = mid + (e * (i - (many - 1) / 2) * wide, 0)
        R = lambda u0, u1, v0, v1: [m + (e * u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]       # noqa: E731,B023
        if L == 0:
            out += [P.solid(R(-42, 46, -196, 196), 2, 28, [R(-24, 30, a - 26, a + 26) for a in (-112, 112)]), P.solid(R(-44, -16, -200, 200), 26, 76)]
            horn = [P.at(*(m + (e * u, v)), w) for u, v, w in ((-26, -13, 20), (38, -13, 20), (-26, 13, 20), (38, 13, 20), (-4, -5, 92), (22, -5, 92), (-4, 5, 92), (22, 5, 92))]
            out.append(s.hull_of(horn))
            out += [s.rod([P.at(*(m + (e * 56, a)), 16), P.at(*(m + (e * 56, b)), 16)], 15, 6) for a, b in ((-196, 196),)]
        else:
            out += [P.solid(R(-46, 50, -196, 196), 2, 30), P.solid(R(-44, -16, -200, 200), 28, 74)]
    part('telo__%slinks' % name, 'Track', *out)
    ends = many * wide / 2 + 34
    part('telo__%sbar' % name, 'Steel', P.solid([mid + (a * ends, b * 11) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 76, 86),
         *[P.solid([mid + (a * (ends - 6) + g * 9, b * 11) for g, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], -3, 80) for a in (-1, 1)], last=1 if name == 'nose' else 0)


def deck(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    W, D, dy = s.UPPER, s.DECK, s.deck_y
    rnd = s.c.rounded
    # ---- the boxes over the fenders with the engine's air gratings
    z0, z1 = INTAKE
    h = lambda z: dy(z) + 3                                                 # noqa: E731
    for k, _ in s.BOTH:
        part('telo__airboxes', 'Paint', hull_of([(k * x, q, z) for z in (z0, z1) for x, q in ((900, 1240), (1196, 1240), (1206, 1290), (1206, h(z) - 30), (1190, h(z) - 16), (900, h(z) - 2))]))
        g = [(k * 956, h(z0 - 50) - 4, z0 - 50), (k * 1172, h(z0 - 50) - 16, z0 - 50), (k * 1172, h(z1 + 50) - 16, z1 + 50), (k * 956, h(z1 + 50) - 4, z1 + 50)]
        P = s.Plate(g, (k * 1050, 3000, -1100))
        poly = [P.uv(p) for p in g]
        mid = sum(poly) / 4
        big = mid + (a_(poly) - mid) * (1.07, 1.03)
        part('telo__gridframes', 'Paint', P.solid(big, -4, 12, [poly]), last=1)
        part('telo__intakes', 'Paint', P.solid(poly, -3, 5), last=2)
        if L == 0:                                                          # the wires over it, a rod all round
            up = P.at(0, 0, 1) - P.at(0, 0, 0)
            at = lambda x, z: P.on(x=k * x, z=z) + up * 20                  # noqa: E731,B023
            a, b = z0 - 34, z1 + 34
            n = 13
            part('telo__wires', 'Steel', *[rod([at(944, z), at(1184, z)], 5, 3) for z in np.linspace(a, b, n)[1:-1]], *[rod([at(x, a), at(x, b)], 5, 3) for x in (1022, 1106)],
                 *[rod([at(*p), at(*q)], 7, 4) for p, q in (((940, a), (1188, a)), ((940, b), (1188, b)), ((944, a), (944, b)), ((1184, a), (1184, b)))])
    # ---- the hatches: two rows ahead of the bend, two hatches behind it
    P1 = s.Plate([(-W, dy(-600), -600), (W, dy(-600), -600), (W, dy(-1600), -1600), (-W, dy(-1600), -1600)], (0, 4000, -1000))
    P2 = s.Plate([(-W, dy(-1620), -1620), (W, dy(-1620), -1620), (W, dy(-2460), -2460), (-W, dy(-2460), -2460)], (0, 4000, -1900))
    u1, u2 = (P.at(0, 0, 1) - P.at(0, 0, 0) for P in (P1, P2))
    bolts = []
    for k, _ in s.BOTH:
        for P, za, zb, x0, x1, hs in ((P1, -640, -1040, 40, 700, (190, 550)), (P1, -1090, -1572, 40, 700, (190, 550)), (P2, -1690, -2300, 130, 850, (270, 710))):
            q = [P.uv(P.on(x=k * x, z=z)) for x, z in ((x0, za), (x1, za), (x1, zb), (x0, zb))]
            part('telo__deckhatches', 'Paint', P.solid(rnd(q, 45, lod(2, 1, 0, 0)), -3, 8), last=1)
            for x in hs:
                part('telo__deckpads', 'Paint', *hinge(s, L, P, P.on(x=k * x, z=za + 6), 112, 38, bolts), last=0)
        if kind == 'desert':                                                # raised covers for the tropics: the air goes out under them
            x0, x1, za, zb = 80, 690, -1096, -1566
            if L < 3:
                lid = [(X, z, e, w) for e, w in ((0, 58), (0, 90), (34, 112), (70, 118)) for X, z in ((x0 + e, za - e), (x1 - e, za - e), (x1 - e, zb + e), (x0 + e, zb + e))]
                part('telo__covers', 'Paint', hull_of([P1.on(x=k * X, z=z) + u1 * w for X, z, e, w in lid]), last=2)
                part('telo__coverskirts', 'Paint', hull_of([P1.on(x=k * X, z=z) + u1 * w for X in (x0 + 56, x1 - 56) for z in (za - 56, zb + 56) for w in (0, 60)]), last=1)
            if L == 0:
                part('telo__covercatches', 'Paint', *[hull_of([P1.on(x=k * (X + a * t), z=z + b * t) + u1 * w for a in (-1, 1) for b in (-1, 1) for t, w in ((26, 0), (12, 64))]) for X in (x0 + 34, (x0 + x1) / 2, x1 - 34) for z in (za - 38, zb + 38)])
        else:
            part('telo__deckhandles', 'Paint', *[rod([P1.on(x=k * 370 + d, z=z) + u1 * w for d, w in ((-66, 0), (-60, 40), (60, 40), (66, 0))], 9, 6) for z in (-960, -1490)], last=0)
            if L == 0:
                part('telo__decklocks', 'Paint', *[t for z in (-985, -1520) for x in (110, 630) for t in (turned([(0, 4), (30, 4), (24, 16), (0, 20)], P1.on(x=k * x, z=z), u1, 8),)])
        # the two hatches at the rear: a hood of bent armour over the opening, feet, a screw to turn
        x0, x1, z = 210, 770, -2020
        part('telo__hoods', 'Paint', hull_of([P2.on(x=k * (X + e * i), z=z + dz) + u2 * w for X, e in ((x0, 1), (x1, -1)) for dz, w, i in ((70, 6, 0), (62, 30, 4), (22, 66, 12), (-66, 74, 16), (-88, 66, 16), (-88, 52, 16), (-20, 44, 12), (40, 6, 0))]), last=2)
        part('telo__hoodslits', 'Dark', hull_of([P2.on(x=k * X, z=z + dz) + u2 * w for X in (x0 + 22, x1 - 22) for dz, w in ((44, 4), (-72, 4), (-72, 53), (0, 46))]), last=1)
        if L == 0:
            part('telo__hoodfeet', 'Paint', *[hull_of([P2.on(x=k * (X + a), z=z + dz) + u2 * w for a in (-17, 17) for dz, w in ((-10, 2), (-116, 2), (-116, 12), (-84, 60), (-20, 60))]) for X in (x0 + 12, x1 - 12)])
            m = P2.on(x=k * (x0 + x1) / 2, z=z - 150)
            part('telo__hoodlocks', 'Paint', turned([(0, 4), (26, 4), (26, 12), (12, 16), (12, 34), (0, 36)], m, u2, 10), rod([m + u2 * 26 + (a, 0, b) for a, b in ((-30, -12), (30, 12))], 8, 6))
    if L == 0:
        part('telo__padbolts', 'Paint', *bolts)
        # hooks: at the deck's corners to lift it, clips for the cable
        for x, z in ((-150, 1560), (820, -585), (-820, -585)):
            y = dy(z) if z < 0 else D
            t = np.linspace(-0.5, np.pi * 1.25, 7)
            part('telo__lifts', 'Paint', rod([(x, y - 8, z - 30)] + [(x, y + 40 - 26 * np.cos(q), z + 26 * np.sin(q)) for q in t], 11, 6), box(x - 46, x + 46, y - 4, y + 9, z - 44, z + 26))
    # ---- the towing cable round the rear hatches, in its clips
    way = [(905, -1750), (905, -2240), (885, -2330), (820, -2385), (700, -2408), (0, -2412), (-700, -2408), (-820, -2385), (-885, -2330), (-905, -2240), (-905, -1750)]
    part('telo__cable', 'Steel', rod([(x, dy(z) + 17, z) for x, z in (s.c.spline(a_(way, float), 25) if L == 0 else way)], 13, lod(8, 5, 4, 4)), last=1)
    part('telo__cableeyes', 'Steel', *[turned([(20, 0), (40, -12), (40, 12)], (k * 905, dy(-1705) + 17, -1705), (0, 1, 0.12), 12) for k, _ in s.BOTH], last=0)
    if L == 0:
        for x, z, turn in ((905, -1880, 0), (905, -2160, 0), (-905, -1880, 0), (-905, -2160, 0), (420, -2411, 1), (-420, -2411, 1)):
            y = dy(z)
            t = np.linspace(-0.7, np.pi + 0.3, 4)
            a = lambda q, e: (x + (e if turn else -18 * np.cos(q)), y + 17 + 18 * np.sin(q), z + (18 * np.cos(q) if turn else e))          # noqa: E731,B023
            part('telo__clips', 'Paint', s.c.strip([a(q, 0) for q in t], 26, 4, up=(1, 0, 0) if turn else (0, 0, 1)), box(x - 26, x + 26, y - 3, y + 7, z - 24, z + 24))


def rear(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    rz = s.rear_z
    out = a_((0, 0.12, -0.993))
    if L < 2:
        part('telo__rearbolts', 'Paint', *[cone(s, (x, y, rz(y)), out, 19, 22) for x, y in CONES])
    # the hitch: a cast block with a jaw, a pin through it
    m = 985
    part('Cylinder05__hitch', 'Paint', hull_of([(x, y, rz(y) + z) for x, y, z in ((-105, m - 92, 4), (105, m - 92, 4), (-105, m + 92, 4), (105, m + 92, 4), (-95, m - 82, -18), (95, m - 82, -18), (-95, m + 82, -18), (95, m + 82, -18))]),
         *[hull_of([(x + a, y + b, z) for x in (-48, 48) for a in (0,) for z, y, b in ((rz(m) - 6, m + e * 58, 14), (rz(m) - 6, m + e * 58, -14), (rz(m) - 118, m + e * 46, 11), (rz(m) - 118, m + e * 46, -11))]) for e in (-1, 1)], last=2)
    if L < 2:
        part('Cylinder05__hitchpin', 'Steel', rod([(0, m - 86, rz(m) - 82), (0, m + 92, rz(m) - 82)], 17, 10), rod([(0, m + 88, rz(m) - 82), (0, m + 104, rz(m) - 60), (0, m + 96, rz(m) - 36)], 7, 6))
    if L == 0:
        part('Cylinder05__hitchbolts', 'Paint', *[nut(s, (a * 80, m + b * 66, rz(m + b * 66) - 18), out, 13, 11) for a in (-1, 1) for b in (-1, 1)])
    # five smoke candles in an armoured box
    P = [(rz(1066), 1066), (rz(1066) - 118, 1058), (rz(1066) - 126, 1046), (rz(880) - 126, 884), (rz(880), 872)]
    part('Line04__rack', 'Paint', solid(P, -368, -140, 'side'), last=2)
    part('Line04__far', 'Paint', solid(P, -368, -140, 'side'), first=3)
    if L < 2:
        part('Line04__racklid', 'Paint', solid([(rz(1066) + 2, 1074), (rz(1066) - 126, 1066), (rz(1066) - 134, 1050), (rz(1066) - 126, 1050), (rz(1066) - 118, 1058), (rz(1066) + 2, 1066)], -376, -132, 'side'),
             *[hull_of([(x + a * 30, y, rz(y) + z) for a in (-1, 1) for y, z in ((872, 2), (838, 2), (872, -10), (838, -10))]) for x in (-330, -178)])
        part('Line04__candles', 'Dark', *[turned([(0, 0), (17, 0), (17, 8), (0, 8)], (-342 + i * 44, 874, rz(880) - 66), (0, -1, 0), 8) for i in range(5)])
    if L == 0:
        part('Line04__bolts', 'Paint', *[nut(s, (x, 855, rz(855) - 10), out, 11, 9) for x in (-346, -314, -194, -162)], *[nut(s, (x, y, rz(980) - 126), (0, 0, -1), 9, 7) for x in (-352, -156) for y in (906, 1030)],
             rod([(-254, 1040, rz(1066) - 126), (-254, 1034, rz(1066) - 150), (-254, 990, rz(1066) - 152)], 7, 6))
    # the silencer under the overhang, its two pipes
    part('Mesh03__muffler', 'Muffler', turned([(0, -640), (70, -640), (98, -612), (98, -604), (94, -600), (94, 600), (98, 604), (98, 612), (70, 640), (0, 640)] if L < 2 else [(0, -640), (96, -600), (96, 600), (0, 640)], (0, 705, -2452), (1, 0, 0), 20))
    part('Mesh03__straps', 'Paint', *[turned([(0, -17), (101, -17), (101, 17), (0, 17)], (x, 705, -2452), (1, 0, 0), 20) for x in (-380, 380)], *[box(x - 17, x + 17, 700, 880, -2356, -2330) for x in (-380, 380)], last=1)
    x, y, z = PIPE
    part('Mesh03__pipes', 'Muffler', *[rod([a_((k * X, Y, Z)) for X, Y, Z in ((600, 705, -2452), (690, 700, -2430), (748, 676, -2404), (x, 640, -2400), (x + 4, 606, -2424), (x + 6, y - 16, z - 62))][::1 if L < 2 else 2], 52, lod(16, 10, 5, 5)) for k, _ in s.BOTH], last=2)
    d = a_((0, -0.42, -0.91))
    part('Mesh03__pipemouths', 'Dark', *[turned([(0, -4), (46, -4), (46, 1.5), (0, 1.5)], a_((k * (x + 6), y - 16, z - 62)), d, 12) for k, _ in s.BOTH], last=1)
    if L == 0:
        part('Mesh03__piperings', 'Muffler', *[turned([(47, -14), (57, -14), (57, 3), (47, 3)], a_((k * (x + 6), y - 16, z - 62)), d, 12) for k, _ in s.BOTH])


def stowage(s, L, part, kind):
    """What lies on the fenders; some of it differs from tank to tank."""
    clamps = []
    aerial(s, L, part)
    jack(s, L, part, (1395, s.FENDER + 74, -900))
    digging(s, L, part, clamps)
    spares(s, L, part, 'Krabice03', -1190, 640, 2 if kind != 'winter' else 1)
    toolbox(s, L, part, -470, 60)
    crowbar(s, L, part, clamps, 330)
    bottle(s, L, part, (-1120, s.FENDER + 88, 1260))
    cutters(s, L, part)
    part('telo__clamps', 'Paint', *clamps, last=0)
    loads(s, L, part, kind)


def clamp(s, clamps, x, z, h=46):
    """A holder for a tool on the fender."""
    y = s.FENDER + 14
    clamps.extend([s.box(x - 26, x + 26, y - 3, y + 6, z - 14, z + 14), s.box(x - 26, x + 26, y, y + h, z - 11, z + 11), s.box(x + 26, x + 34, y + h - 10, y + h + 12, z - 4, z + 4)])


def aerial(s, L, part):
    """Right: the aerial on its armoured base, folded down into its wooden trough."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    y, U = s.FENDER + 14, s.UPPER
    d = s.DECK - 1535
    p = (1008, 1402 + d, -90)
    part('telo__aerialbase', 'Paint', turned([(0, -128), (30, -128), (44, -112), (48, -20), (48, 92), (40, 104), (0, 104)] if L == 0 else [(0, -128), (46, -110), (46, 104), (0, 104)], p, (0, 0, 1), 18), box(U - 4, U + 14, 1330 + d, 1474 + d, -120, 66), last=1)
    if L == 0:
        part('telo__aerialbase', 'Paint', hull_of([(x, y_ + d, z) for x, y_ in ((U, 1356), (1008, 1360), (1008, 1444), (U, 1448)) for z in (-60, 40)]))
        part('telo__aerialbolts', 'Paint', *[cone(s, (U + 14, q + d, z), (1, 0, 0), 13, 13) for q in (1348, 1456) for z in (-102, 48)])
    part('Krabice01__aerialfoot', 'Rubber', turned([(0, 0), (30, 0), (30, 26), (22, 34), (20, 70), (26, 74), (26, 92), (12, 100), (0, 100)], (1008, 1402 + d, -210), (0.72, 0, -0.70), 12), last=1)
    z0, z1 = -330, -2000
    X, H = (lambda z: 1240 + 12 * (z0 - z) / (z0 - z1)), (lambda z: 1382 + d - 62 * (z0 - z) / (z0 - z1))      # (it hangs lower behind)
    board = lambda a, b, h0, h1: hull_of([(X(z) + x, H(z) + h, z) for z in (z0, z1) for x in (a, b) for h in (h0, h1)])        # noqa: E731
    part('Krabice01__aerial', 'Steel', rod([(1076, 1402 + d, -276), (1160, 1410 + d, -372), (X(-520), H(-520) + 30, -520), (X(-800), H(-800) + 26, -800), (X(z1 + 40), H(z1 + 40) + 26, z1 + 40)], 8, 6), last=1)
    part('Krabice01__trough', 'Wood', board(-32, -20, 8, 60), board(20, 32, 8, 60), board(-32, 32, 0, 11), last=1)
    part('Krabice01__troughfar', 'Wood', board(-32, 32, 0, 60), first=2)
    legs = lod((-420, -1180, -1950), (-420, -1950), (), ())
    part('Krabice01__legs', 'Paint', *[t for z in legs for t in (hull_of([(X(z) + a * w, q, z + b * w) for a in (-1, 1) for b in (-1, 1) for q, w in ((y, 16), (H(z) - 9, 27))]), box(X(z) - 36, X(z) + 36, H(z) - 9, H(z) + 1, z - 24, z + 24))])
    if L == 0:
        part('Krabice01__legs', 'Paint', *[box(X(z) + e * 34 - 2, X(z) + e * 34 + 2, H(z) - 9, H(z) + 42, z - 24, z + 24) for z in legs for e in (-1, 1)], *[box(X(z) - 46, X(z) + 46, y - 1, y + 6, z - 34, z + 34) for z in legs])
        part('Krabice01__legbolts', 'Steel', *[nut(s, (X(z) + 36, H(z) + 26, z + e), (1, 0, 0), 7, 6) for z in legs for e in (-13, 13)])


def jack(s, L, part, p):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    y = s.FENDER + 14
    part('Krabice02__jack', 'Steel', turned([(0, -300), (42, -300), (42, -262), (30, -258), (30, -236), (58, -230), (58, 96), (64, 98), (64, 120), (44, 126), (34, 130), (34, 236), (48, 240), (48, 262), (0, 264)] if L == 0 else [(0, -300), (38, -300), (58, -230), (60, 120), (34, 130), (34, 262), (0, 262)], p, (0, 0, 1), 14))
    if L == 0:
        part('Krabice02__jack', 'Steel', hull_of([(p[0] + a, p[1] + b, p[2] + c_) for a, b in ((-70, -44), (-30, -44), (-70, 6), (-30, 6)) for c_ in (-292, -246)]), turned([(0, 52), (15, 52), (15, 78), (0, 78)], (p[0], p[1], p[2] + 60), (0, 1, 0), 8))
    part('Krabice02__jackfeet', 'Paint', *[t for z in (p[2] - 150, p[2] + 60) for t in (box(p[0] - 74, p[0] + 74, y - 2, y + 7, z - 18, z + 18), hull_of([(p[0] + a, q, z + e) for a, q in ((-70, y), (70, y), (-62, y + 44), (62, y + 44)) for e in (-14, 14)]))], last=1)
    if L == 0:
        t = np.linspace(-0.35, np.pi + 0.35, 9)
        part('Krabice02__jackstraps', 'Paint', *[s.c.strip([(p[0] + 63 * np.cos(q), p[1] + 63 * np.sin(q), z) for q in t], 26, 4, up=(0, 0, 1)) for z in (p[2] - 150, p[2] + 60)])


def digging(s, L, part, clamps, dz=0):
    """Spade and axe, `dz` further ahead."""
    rod, turned, solid = s.rod, s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    y = s.FENDER + 14
    part('telo__spadehandle', 'Wood', rod([(1180, y + 28, dz + 380), (1180, y + 28, dz - 430)], 17, 10), last=1)
    part('telo__spadehandle', 'Wood', rod([(1132, y + 28, dz - 430), (1228, y + 28, dz - 430)], 15, 8), last=0)
    part('telo__spade', 'Steel', solid(s.c.rounded([(1180 + x, dz + z) for x, z in ((-92, 690), (-98, 420), (-30, 372), (30, 372), (98, 420), (92, 690), (0, 742))], 26, lod(2, 0, 0, 0)), y + 18, y + 25, 'flat'), last=1)
    part('telo__spade', 'Steel', turned([(0, -90), (24, -90), (20, 90), (0, 90)], (1180, y + 28, dz + 420), (0, 0, 1), 10), last=0)
    part('telo__axehandle', 'Wood', rod([(1080, y + 26, dz + 60), (1090, y + 26, dz - 260), (1078, y + 26, dz - 560)], 17, 8), last=1)
    part('telo__axe', 'Steel', solid([(x, dz + z) for x, z in ((1040, 96), (1100, 100), (1186, 128), (1194, 72), (1186, 14), (1100, 40), (1040, 40))], y + 14, y + 42, 'flat'), last=1)
    for x, z in ((1180, 240), (1180, -330), (1082, -120), (1080, -480)):
        clamp(s, clamps, x, dz + z)


def spares(s, L, part, frame, x, z, many):
    """Spare wheels, one on the other."""
    rod, turned, hull_of = s.rod, s.turned, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    y, W = s.FENDER + 14, s.WHEEL
    at = lambda h: (x, y + h, z)                                            # noqa: E731
    n = lod(22, 16, 10, 8)
    stack = (0, 150)[:many]
    for h in stack:
        T = [(197, 4), (W - 8, 4), (W, 12), (W, 91), (W - 8, 99), (197, 99)] if L == 0 else [(198, 4), (W, 4), (W, 99), (198, 99)]
        part(frame + '__spare', 'Rubber', turned(T, at(h), (0, 1, 0), 16, n), last=1)
        disc = [(0, 10), (200, 10), (200, 94), (188, 94), (178, 60), (92, 48), (80, 84), (62, 98), (0, 104)] if L == 0 else [(0, 10), (200, 10), (200, 92), (178, 58), (76, 48), (66, 90), (0, 96)]
        part(frame + '__sparedisc', 'Wheel', turned(disc, at(h), (0, 1, 0), 16, n), last=1)
        part(frame + '__sparefar', 'Rubber', turned([(0, 4), (W, 4), (W, 99), (0, 99)], at(h), (0, 1, 0), 16, n), first=2)
    if L == 0:
        top = stack[-1]
        part(frame + '__sparenut', 'Paint', hull_of([(x + a * 96, y + top + q, z + b * 20) for a in (-1, 1) for b in (-1, 1) for q in (100, 112)]), turned([(0, 110), (20, 110), (20, 134), (0, 136)], at(top), (0, 1, 0), 8),
             rod([(x + a, y + top + 126, z) for a in (-52, 52)], 8, 6))
        if len(stack) > 1:
            part(frame + '__sparenut', 'Paint', turned([(0, 96), (70, 96), (70, 156), (0, 156)], at(0), (0, 1, 0), 14))


def toolbox(s, L, part, b0, b1):
    box, rod, solid = s.box, s.rod, s.solid
    y = s.FENDER + 14
    part('Krabice03__case', 'Paint', solid([(-972, y), (-1290, y), (-1290, y + 92), (-972, y + 92)], b0, b1, 'end'))
    part('Krabice03__caselid', 'Paint', solid([(-964, y + 90), (-1298, y + 90), (-1298, y + 108), (-1284, y + 122), (-964, y + 122)], b0 - 8, b1 + 8, 'end'), last=1)
    if L == 0:
        part('Krabice03__caselocks', 'Paint', *[t for z in (b0 + 90, b1 - 90) for t in (box(-1304, -1296, y + 40, y + 112, z - 17, z + 17), rod([(-1306, y + 60, z - 12), (-1312, y + 48, z - 12), (-1312, y + 48, z + 12), (-1306, y + 60, z + 12)], 4, 5))], *[rod([(-966, y + 112, z - 40), (-966, y + 112, z + 40)], 8, 6) for z in (b0 + 90, b1 - 90)])
        part('Krabice03__casehandle', 'Steel', rod([(-1294, y + 66, b0 + 225), (-1318, y + 58, b0 + 230), (-1318, y + 58, b0 + 300), (-1294, y + 66, b0 + 305)], 6, 6))


def crowbar(s, L, part, clamps, z):
    """A crowbar at the left fender's edge, from Z `z` back."""
    lod = lambda *v: v[L]                                                   # noqa: E731
    y = s.FENDER + 14
    part('telo__crowbar', 'Steel', s.rod([(-1420, y + 24, z), (-1420, y + 24, z - 890), (-1420, y + 30, z - 950), (-1420, y + 52, z - 998)], 14, lod(8, 5, 4, 4)), last=1)
    for d in (130, 750):
        clamp(s, clamps, -1420, z - d, 42)


def bottle(s, L, part, p):
    """The fire extinguisher."""
    box, rod, turned = s.box, s.rod, s.turned
    y = s.FENDER + 14
    part('telo__bottle', 'Paint', turned([(0, -226), (52, -226), (70, -204), (70, 150), (62, 178), (40, 196), (22, 202), (22, 226), (0, 226)], p, (0, 0, 1), 18), last=1)
    if L == 0:
        part('telo__bottletap', 'Steel', turned([(0, 0), (26, 0), (26, 16), (0, 16)], (p[0], p[1] + 26, p[2] + 214), (0, 1, 0), 10), rod([(p[0], p[1], p[2] + 226), (p[0] + 34, p[1] - 6, p[2] + 236), (p[0] + 64, p[1] - 20, p[2] + 214)], 9, 6), rod([(p[0], p[1] + 6, p[2] + 214), (p[0], p[1] + 32, p[2] + 214)], 8, 6))
        part('telo__bottlestraps', 'Paint', *[t for z in (p[2] - 130, p[2] + 90) for t in (s.c.strip([(p[0] + 75 * np.cos(q), p[1] + 75 * np.sin(q), z) for q in np.linspace(-0.5, np.pi + 0.5, 10)], 28, 4, up=(0, 0, 1)), box(p[0] - 80, p[0] + 80, y - 2, y + 14, z - 18, z + 18))])


def cutters(s, L, part, dz=0):
    """The wire cutters."""
    rod, turned, solid = s.rod, s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    y = s.FENDER + 14
    part('telo__cutters', 'Wood', rod([(-1230, y + 24, dz - 640), (-1262, y + 24, dz - 900), (-1300, y + 24, dz - 1240)], 15, lod(8, 5, 4, 4)), rod([(-1322, y + 24, dz - 640), (-1306, y + 24, dz - 900), (-1330, y + 24, dz - 1240)], 15, lod(8, 5, 4, 4)), last=1)
    part('telo__cutterhead', 'Steel', solid([(x, dz + z) for x, z in ((-1246, -640), (-1306, -640), (-1300, -560), (-1318, -470), (-1290, -440), (-1276, -520), (-1262, -440), (-1234, -470), (-1252, -560))], y + 12, y + 36, 'flat'), last=1)
    if L == 0:
        part('telo__cutterhead', 'Steel', turned([(0, 34), (22, 34), (20, 44), (0, 46)], (-1276, y, dz - 590), (0, 1, 0), 10))


def loads(s, L, part, kind, z=-1800, log=(-1610, -2170)):
    """Behind on the left, what each front had: cans for water and fuel, or tarpaulins."""
    box, rod, solid = s.box, s.rod, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    y = s.FENDER + 14
    can = lambda x, z: solid(s.c.rounded([(x - 82, y + 4), (x + 82, y + 4), (x + 82, y + 440), (x + 40, y + 468), (x - 82, y + 468)], 34, lod(3, 1, 0, 0)), z - 172, z + 172, 'end')      # noqa: E731
    if kind == 'desert':
        for name, xs in (('Krabice03', (-1070, -1245)),):
            part(name + '__cans', 'Paint', *[can(x, z) for x in xs], last=2)
            part(name + '__cancaps', 'Paint', *[box(x + d - 9, x + d + 9, y + 460, y + 502, z - 95, z + 60) for x in xs for d in (-46, 0, 46)], *[box(x - 26, x + 26, y + 455, y + 496, z + 92, z + 146) for x in xs], last=1)
            part(name + '__straps', 'Steel', box(-1336, -962, y + 236, y + 252, z - 178, z + 178), last=1)
    else:
        part('Krabice03__log', 'Canvas', rod([(-1075, y + 80, z_) for z_ in log], 76, lod(14, 8, 5, 4)), rod([(-1236, y + 74, z_ - 20) for z_ in log], 70, lod(14, 8, 5, 4)), last=2)
        part('Krabice03__straps', 'Dark', *[s.c.strip([(-990, y + 2, z), (-994, y + 110, z), (-1040, y + 159, z), (-1110, y + 160, z), (-1160, y + 126, z), (-1210, y + 148, z), (-1270, y + 142, z), (-1310, y + 96, z), (-1314, y + 2, z)], 26, 5, up=(0, 0, 1)) for z in (log[0] - 130, log[1] + 130)], last=0)


def turret(s, L, part, kind):
    for how in (body, mantlet, sides, roof, stowbin, cupola):
        how(s, L, part, kind)


def body(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    part('vez__walls', 'Paint', hull_of([q for p in s.CORNER.values() for q in (p, s.mirrored(p))]))
    part('vez__ring', 'Paint', turned([(0, -10), (812, -10), (812, 16), (0, 16)], (0, s.DECK, s.AXIS), (0, 1, 0), 40), last=1)
    x0, z0 = s.CUPOLA
    part('vez__bulge', 'Paint', turned([(0, -330), (352, -330), (376, -290), (376, 0), (0, 0)], (x0, s.ROOF, z0), (0, 1, 0), 34))


def mantlet(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    G = s.GUN
    # ---- between wall and mantlet: the housings of the trunnions
    n = lod(12, 8, 6, 5)
    bend = [(np.cos(t), np.sin(t)) for t in np.linspace(-np.pi / 2, np.pi / 2, n)]
    for k, _ in s.BOTH:
        rings = ((560, 1.0), (735, 1.0), (780, 0.88), (806, 0.58)) if L < 2 else ((560, 1.0), (770, 0.92), (800, 0.5))
        part('vez__cheeks', 'Paint', hull_of([(k * x, 1820 + 204 * q * b, 1082 + 150 * q * a) for x, q in rings for a, b in bend] + [(k * 560, 1820 + e * 204, 1000) for e in (-1, 1)]))
    # ---- the mantlet: a bent plate, wide as the turret, with what is bolted to it
    S = 'Celo_veze01'
    inner = a_([(1166, 2047), (1219, 1980), (1266, 1830), (1244, 1722), (1234, 1614)], float)
    outer = a_([(1216, 2053), (1274, 1978), (1319, 1832), (1297, 1716), (1286, 1610)], float)
    n = lod(12, 8, 5, 3)
    I, O = s.c.spline(inner, n), s.c.spline(outer, n)
    oz = lambda y: np.interp(y, O[::-1, 1], O[::-1, 0])                     # noqa: E731
    X = s.SHIELD
    part(S + '__shield', 'Paint', solid([*I, *O[::-1]], -X, X, 'side'))
    # the inner mantlet behind it: it fills the room between the trunnions' housings, from inside the turret to the shield, and turns with the gun, so nothing opens at any elevation
    iz = lambda y: np.interp(y, I[::-1, 1], I[::-1, 0])                     # noqa: E731
    ys = np.linspace(1650, 1994, lod(5, 4, 3, 3))
    part(S + '__inner', 'Paint', solid([(iz(y) + 20, y) for y in ys] + [(1070, 1994), (1040, 1960), (1040, 1680), (1070, 1650)], 60 - X, X - 60, 'side'))
    for k, _ in s.BOTH:                                                     # its two sights' flaps
        x = k * 512
        ys = np.linspace(1955, 1702, lod(8, 5, 3, 2))
        part(S + '__flaps', 'Paint', solid([(oz(y) - 4, y) for y in ys] + [(oz(y) + 18, y) for y in ys[::-1]], x - 88, x + 88, 'side'), last=2)
        if L < 2:
            part(S + '__flaphinges', 'Paint', rod([(x - 84, 1962, oz(1962) + 9), (x + 84, 1962, oz(1962) + 9)], 13, 8))
        if L == 0:
            part(S + '__flaphinges', 'Paint', *[rod([(x + a, 1962, oz(1962) + 9), (x + b, 1962, oz(1962) + 9)], 17, 10) for a, b in ((-58, -26), (26, 58))])
            part(S + '__flapslits', 'Dark', box(x - 26, x + 26, 1840, 1848, oz(1844) + 12, oz(1844) + 21))
    plate = lambda w, h, c_: [(-w + c_, -h), (w - c_, -h), (w, -h + c_), (w, h - c_), (w - c_, h), (-w + c_, h), (-w, h - c_), (-w, -h + c_)]       # noqa: E731
    part(S + '__housing', 'Paint', hull_of([(x, G[1] + y, z) for w, h, c_, z in ((272, 154, 50, 1262), (272, 154, 50, 1300), (252, 138, 44, 1496)) for x, y in plate(w, h, c_)]))
    part(S + '__plate', 'Paint', solid([(x, G[1] + y) for x, y in plate(262, 142, 52)], 1500, 1532, 'end'), last=2)
    if L == 0:
        part(S + '__platebolts', 'Paint', *[cone(s, (a * 210, G[1] + b * 92, 1532), (0, 0, 1), 19, 20) for a in (-1, 1) for b in (-1, 1)])
    x, y = 342, 1890
    part(S + '__mgboss', 'Paint', turned([(0, 1270), (62, 1270), (60, 1336), (50, 1358), (36, 1366), (24, 1366), (22, 1350), (0, 1350)], (x, y, 0), (0, 0, 1), 18), last=1)
    part(S + '__mgs', 'Steel', turned([(0, 1340), (15, 1340), (15, 1452), (12, 1456), (12, 1486), (16, 1490), (16, 1512), (7, 1512), (7, 1500), (0, 1500)], (x, y, 0), (0, 0, 1), 12), last=1)
    part(S + '__sight', 'Dark', turned([(0, -4), (15, -4), (15, 2), (0, 2)], (-368, 1842, oz(1842) + 1), (0, 0.05, 1), 12), last=1)
    far = kind == 'desert'                                                  # the long gun, from the winter of 1941 on
    e0 = 1830 if far else 1716
    r = 102 if far else 90
    sleeve = [(0, 1528), (128, 1528), (128, 1546), (r + 8, 1558), (r, 1572), (r, e0 - 26), (r + 13, e0 - 22), (r + 13, e0 + 14), (r + 4, e0 + 22), (74, e0 + 22), (70, e0 + 8), (0, e0 + 8)]
    part(S + '__sleeve', 'Paint', turned(sleeve if L == 0 else [(0, lod(0, 1528, 1528, 1490)), (124, lod(0, 1528, 1528, 1490)), (r, 1566), (r + 6, e0 + 20), (0, e0 + 20)], (0, G[1], 0), (0, 0, 1), 26))
    if L == 0:
        part(S + '__sleevebolts', 'Paint', *[nut(s, (112 * np.cos(t), G[1] + 112 * np.sin(t), 1544), (0, 0, 1), 9, 9) for t in np.arange(8) * np.pi / 4 + 0.39])
    B = 'BARREL02_00'
    m = s.LONG[0 if far else 1]
    P = [(0, 1500), (63, 1500), (63, e0 + 60), (57, e0 + 70), (43 if far else 45, m - 40), (43 if far else 45, m - 4), (39, m), (25, m), (25, m - 50), (0, m - 50)]
    part(B + '__tube', 'Paint', turned(P if L < 2 else [(0, 1500), (62, 1500), (44, m), (0, m)], (G[0], G[1], 0), (0, 0, 1), 20))
    part(B + '__bore', 'Dark', turned([(0, m - 54), (25, m - 54), (25, m - 46), (0, m - 46)], (G[0], G[1], 0), (0, 0, 1), 14), last=0)


def sides(s, L, part, kind):
    """What is on the turret's walls: the doors and their hinges, vision ports, pistol ports, rails, the rain channel."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    top = s.ROOF
    for k, _ in s.BOTH:
        T = s.turret_plate('door', k)
        out = T.at(0, 0, 1) - T.at(0, 0, 0)
        za, zb = (lambda y: 238 + (y - 1870) * 0.155), (lambda y: -311 + (y - 1870) * 0.09)            # the hinges' axes; the leaves meet in the middle
        zm = lambda y: (za(y) + zb(y)) / 2                                  # noqa: E731
        y0, y1 = 1668, 2046
        corner = lambda z, y: T.uv(T.on(z=z, y=y))                          # noqa: E731,B023
        leaves = []
        for a, b in ((za, lambda y: zm(y) + 4), (lambda y: zm(y) - 4, zb)):
            q = [corner(f(y), y) for f, y in ((a, y0), (b, y0), (b, y1), (a, y1))]
            r = (55, 5, 5, 55) if a is za else (5, 55, 55, 5)
            leaves.append(T.solid(s.c.rounded(q, r, lod(4, 2, 0, 0)), -4, 15))
        frames = ('vez', 'vez') if k > 0 else ('Mesh01', 'Mesh04')
        part(frames[0] + '__door', 'Paint', leaves[0], last=2)
        part(frames[1] + '__door', 'Paint', leaves[1], last=2)
        F = frames
        m = T.on(z=za(1850) - 128, y=1850)
        n = lod(3, 1, 0, 0)
        part(F[0] + '__flap', 'Paint', raised(s, T, m, 172, 128, 22, (11, 50), 12, n), last=1)
        part(F[0] + '__slit', 'Dark', T.solid(s.rect(T, m - (0, 8, 0), 112, 11), 48, 52), last=0)
        p = T.on(z=zb(1866) + 118, y=1862)
        part(F[1] + '__port', 'Paint', raised(s, T, p, 98, 146, 26, (11, 40), 11, n), last=1)
        if L == 0:
            part(F[1] + '__portpin', 'Paint', rod([T.on(z=p[2] + e, y=1926) + out * 26 for e in (-44, 44)], 12, 8))
            part(F[0] + '__flapball', 'Paint', 'sphere(27,segs=14) | move%s' % s.pt(m + (T.on(z=m[2] - 92, y=1850) - T.on(z=m[2], y=1850)) + out * 16))
            part(F[0] + '__cones', 'Paint', *[cone(s, T.on(z=z, y=y) + out * 15, out, 15, 15) for z, y in ((40, 1990), (30, 1728))])
            part(F[1] + '__cones', 'Paint', cone(s, T.on(z=-120, y=1728) + out * 15, out, 15, 15))
            part(F[1] + '__seam', 'Paint', T.solid([corner(zm(y) + d, y) for d, y in ((-9, y0 + 6), (9, y0 + 6), (9, y1 - 6), (-9, y1 - 6))], 12, 22))
            part(F[1] + '__catch', 'Paint', T.solid(s.rect(T, T.on(z=zm(1690), y=1690), 52, 40, 8, 1), 12, 30), rod([T.on(z=zm(1690), y=y) + out * 33 for y in (1660, 1722)], 9, 8))
        # the hinges: a tube along each edge, its knuckles by turns the wall's and the door's, the door's three with a strap to it
        ends = 1676, 1704, 1764, 1830, 1890, 1956, 2016, 2040
        for edge, e, frame in ((za, -1, F[0]), (zb, 1, F[1])):
            at = lambda y, d=17: T.on(z=edge(y), y=y) + out * d             # noqa: E731,B023
            if L == 0:
                part('vez__hinges', 'Paint', *[rod([at(ends[i] + 1.5), at(ends[i + 1] - 1.5)], 20, 10) for i in (0, 2, 4, 6)])
                part(frame + '__knuckles', 'Paint', *[rod([at(ends[i], 18), at(ends[i + 1], 18)], 23, 10) for i in (1, 3, 5)])
                part(frame + '__straps', 'Paint', *[hull_of([T.on(z=edge(y) + e * d, y=y + g * w) + out * h for y in ((ends[i] + ends[i + 1]) / 2,) for d, w, h in ((0, 30, 13), (0, 30, 39), (48, 30, 13), (52, 30, 28), (66, 22, 13), (66, 22, 22)) for g in (-1, 1)]) for i in (1, 3, 5)])
            else:
                part('vez__hinges', 'Paint', rod([at(ends[0]), at(ends[-1])], 20, 8), last=1)
        if L < 2:                                                           # the rain channel over the door, the stop that holds the open leaf
            part('vez__gutter', 'Paint', rod([T.on(z=z, y=y) + out * 5 for z, y in ((za(2030) + 26, 2030), (za(2064) + 14, 2064), (za(2072) - 26, 2073), (zb(2072) + 26, 2073), (zb(2064) - 14, 2064), (zb(2030) - 26, 2030))], 12, lod(8, 5, 4, 4)))
        if L == 0:
            f = lambda z, y, w: T.on(z=z, y=y) + out * w                    # noqa: E731,B023
            part('vez__doorstop', 'Paint', hull_of([f(z, y, w) for z, y, w in ((205, 1652, -3), (292, 1652, -3), (205, 1604, -3), (292, 1604, -3), (232, 1642, 60), (276, 1642, 60), (232, 1614, 60), (276, 1614, 60))]), rod([f(252, 1572, 58), f(258, 1668, 58)], 16, 10),
                 hull_of([f(z, y, w) for z, y, w in ((150, 1640, 46), (150, 1622, 46), (240, 1642, 40), (240, 1614, 40), (150, 1640, 58), (150, 1622, 58), (240, 1642, 62), (240, 1614, 62))]))
        A = s.turret_plate('front', k)                                      # the vision port ahead of the door
        way = A.at(0, 0, 1) - A.at(0, 0, 0)
        m = A.on(z=562, y=1862)
        part('vez__visor', 'Paint', pyramid(s, A, m, 336, 182, 30, n, 52, (0.44, 0.09)), last=2)
        part('vez__visorslit', 'Dark', A.solid(s.rect(A, m, 132, 10), 49, 54), last=0)
        if L == 0:
            part('vez__visorbolts', 'Paint', *[cone(s, A.on(z=z, y=y), way, 17, 17) for z in (502, 622) for y in (1968, 1757)])
            m = A.on(z=979, y=1994)                                         # the lifting eye: three holes
            part('vez__lugs', 'Paint', *[turned([(17, -3), (34, -3), (34, 18), (17, 18)], A.at(*(A.uv(m) + d)), way, 10) for d in ((-30, -14), (30, -14), (0, 34))], hull_of([A.at(*(A.uv(m) + d), w) for d in ((-24, -8), (24, -8), (0, 28)) for w in (-3, 26)]))
        elif L == 1:
            part('vez__lugs', 'Paint', turned([(0, -8), (56, -8), (44, 22), (0, 22)], A.on(z=979, y=1994), way, 10))
        Q = s.turret_plate('back', k)                                       # a pistol port in the rear wall
        way = Q.at(0, 0, 1) - Q.at(0, 0, 0)
        o = Q.on(x=k * 453, y=1763)
        part('vez__pistol', 'Paint', turned([(0, -6), (76, -6), (76, 8), (66, 20), (30, 42), (27, 58), (14, 64), (0, 65)], o, way, 16), last=2)
        if L == 0:
            part('vez__pistolnut', 'Paint', cone(s, Q.on(x=k * 496, y=1674), way, 17, 20))
        part('vez__rails', 'Paint', rod([a_((k * x, y, z)) for x, y, z in ((582, top - 6, -112), (586, top + 44, -106), (594, top + 54, -88), (650, top + 54, 206), (656, top + 44, 224), (656, top - 6, 230))], 11, lod(8, 5, 4, 4)), last=1)


def roof(s, L, part, kind):
    """The ventilator under its cover, a port for signals, the plates' joint, the vane to sight along."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    top = s.ROOF
    x, z = 264, 465
    y, tilt = s.roof_y(z), (0, 1, 0.069)
    P = [(0, -10), (112, -10), (112, 6), (84, 12), (84, 34), (128, 38), (128, 50), (116, 58), (0, 60)] if L == 0 else [(0, -10), (86, -10), (86, 34), (128, 38), (120, 58), (0, 60)]
    part('Box19__port', 'Paint', turned(P, (x, y, z), tilt, 26), last=2)
    if L == 0:
        part('Box19__portbolts', 'Paint', *[nut(s, (x + 98 * np.sin(t), y + 5 - 98 * np.cos(t) * 0.069, z + 98 * np.cos(t)), tilt, 8, 7) for t in np.arange(8) * np.pi / 4])
    x, z = -330, 520
    y = s.roof_y(z)
    part('Box04__port', 'Paint', turned([(0, -10), (104, -10), (104, 14), (92, 24), (30, 26), (26, 34), (0, 35)] if L == 0 else [(0, -10), (104, -10), (96, 24), (0, 26)], (x, y, z), tilt, 24), last=2)
    if L == 0:
        part('Box04__porthinge', 'Paint', hull_of([(x + a * w, y + h, z + d) for a in (-1, 1) for d, w, h in ((60, 26, 14), (60, 26, 32), (134, 34, -8), (134, 34, 12))]), rod([(x - 40, y + 14, z + 112), (x + 40, y + 14, z + 112)], 13, 8))
        part('vez__roofplate', 'Paint', *[box(-430, 430, top - 3, top + 5, z_ - 12, z_ + 12) for z_ in (s.WIDE + 2,)])
        part('vez__vane', 'Paint', hull_of([(a, q, z_) for a in (-4, 4) for q, z_ in ((top - 2, 182), (top - 2, 226), (top + 92, 196), (top + 92, 204))]))


def stowbin(s, L, part, kind):
    """The stowage bin at the rear."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    f0, f1 = (560, 2166, -500), (578, 1972, -440)
    body = [(470, 2094, -986), (470, 1900, -1002), f0, f1, (548, 1894, -560)]
    part('vez__bin', 'Paint', hull_of([(k * x, y, z) for k, _ in s.BOTH for x, y, z in body]), hull_of([(k * x, y, z) for k, _ in s.BOTH for y in (1655, 1912) for x, z in ((378, -1012), (362, -470))]))
    lid = lambda e: [(476, 2096 + e, -996), (566, 2168 + e, -494)]          # noqa: E731
    part('vez__binlid', 'Paint', hull_of([(k * x, y, z) for k, _ in s.BOTH for e in (0, 11) for x, y, z in lid(e)]), hull_of([(k * 478, y, z) for k, _ in s.BOTH for y, z in ((2104, -998), (2070, -1002), (2104, -990), (2070, -992))]), last=2)
    if L == 0:
        part('vez__binrim', 'Paint', hull_of([(k * x, y, z) for k, _ in s.BOTH for y in (1646, 1658) for x, z in ((392, -1026), (376, -480))]))
        for k, _ in s.BOTH:
            p = a_((k * 215, 2050, -998))
            part('vez__binlatches', 'Steel', box(p[0] - 14, p[0] + 14, 2060, 2098, -1010, -1000), box(p[0] - 20, p[0] + 20, 2006, 2030, -1007, -996), rod([p + (a, h, -12) for a, h in ((-11, 36), (-11, -34), (11, -34), (11, 36))], 4.5, 6))
            q = [a_((k * x, 1996, z)) for x, z in ((505, -860), (548, -640))]
            part('vez__binbars', 'Paint', hull_of([p + (k * d, h, 0) for p in q for d in (-6, 14) for h in (-14, 12)]))
            part('vez__binfeet', 'Paint', *[hull_of([(k * (x + a * 26), y, z) for a in (-1, 1) for y, z in ((1658, -540), (1575, -540), (1575, -500), (1658, -480))]) for x in (300,)], *[nut(s, (k * (300 + a), 1604, -540), (0, 0, -1), 11, 10) for a in (-14, 14)])


def cupola(s, L, part, kind):
    """A drum with five blocks, before each a sliding visor of two parts; a lid in two halves. And the machine gun beside the driver."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    x0, z0 = s.CUPOLA
    top = s.ROOF
    at = (x0, top, z0)
    P = [(0, -12), (378, -12), (378, 40), (404, 44), (410, 60), (410, 104), (394, 126), (392, 132), (392, 224), (384, 242), (350, 254), (347, 262), (347, 312), (338, 322), (0, 322)] if L < 2 else [(0, -12), (400, 20), (408, 100), (392, 130), (390, 240), (347, 256), (345, 320), (0, 322)]
    part('poklop__drum', 'Paint', turned(P, at, (0, 1, 0), 16, lod(36, 24, 14, 10)))
    turns = [i * 72 for i in range(5)]
    block = lambda q, d, w, h, r, y: 'box(%s,%s,%s) | move(%s,0,%s) | rot(0,0,%.1f) | move%s' % (*(s.f(v) for v in (d, w, h, r, top + y)), q, s.pt((x0, 0, z0)))       # noqa: E731
    part('poklop__visors', 'Paint', *[block(q, 44, 146, 92, 380, 196) for q in turns], *[block(q, 44, 146, 72, 392, 78) for q in turns], last=1)
    part('poklop__slits', 'Dark', *[block(q, 12, 138, 34, 390, 133) for q in turns], last=1)
    if L == 0:
        part('poklop__visorseams', 'Dark', *[block(q + e, 6, 4, 92, 392, 196) for q in turns for e in (-11.1, 11.1)])
        part('poklop__bolts', 'Paint', *[nut(s, (x0 + 346 * np.sin(t), top + 290, z0 + 346 * np.cos(t)), (np.sin(t), 0, np.cos(t)), 8, 5) for t in np.arange(10) * np.pi / 5 + 0.3])
    half = lambda k: [(x0 + k * 4, z0 - 292)] + [(x0 + k * 292 * np.sin(t), z0 - 292 * np.cos(t)) for t in np.linspace(0.02, np.pi - 0.02, lod(19, 11, 6, 5))] + [(x0 + k * 4, z0 + 292)]       # noqa: E731
    part('poklop__lid', 'Paint', *[solid(half(k), top + 316, top + 336, 'flat') for k, _ in s.BOTH], last=2)
    if L == 0:
        for k, _ in s.BOTH:
            part('poklop__lidhinges', 'Paint', *[t for d in (-105, 105) for t in (hull_of([(x0 + k * x, top + h, z0 + d + e * w) for e in (-1, 1) for x, h, w in ((190, 334, 18), (190, 342, 18), (286, 334, 30), (286, 350, 30))]), rod([(x0 + k * 302, top + 334, z0 + d - 34), (x0 + k * 302, top + 334, z0 + d + 34)], 15, 10))],
                 rod([(x0 + k * 62, top + h, z0 + d) for d, h in ((-54, 334), (-50, 368), (50, 368), (54, 334))], 8, 8))
        part('poklop__lidlock', 'Paint', turned([(0, 334), (30, 334), (30, 344), (12, 350), (0, 350)], (x0 + 110, top, z0 + 150), (0, 1, 0), 12))

    # the machine gun beside the driver
    tube = [(0, 40), (24, 40), (24, 262), (18, 270), (18, 418), (23, 424), (23, 456), (9, 456), (9, 440), (0, 440)]
    part('BARREL01_00__sleeve', 'Steel', turned(tube, s.MG, (0, 0, 1), 14))


def gear(s, L, part, kind):
    """The wheels, each about its axle; X from the tank's middle, for the right hand side."""
    for how in (roadwheel, sprocket, idler):
        how(s, L, part)


def roadwheel(s, L, part, eight=7, cap=12):
    turned, solid = s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    W, RIM = s.WHEEL, 199.0
    n0, n1 = lod(20, 16, 11, 8), lod(12, 12, 10, 8)
    if few(s, L):
        n0, n1 = 12, 8

    # ---- the road wheels: two discs with a tyre each, eight holes and eight small ones, a cap with eight bolts
    if L == 0:
        part('ROA__tyres', 'Rubber', turned([(RIM - 2, 1290), (W, 1290), (W, 1376), (W - 8, 1385), (RIM - 2, 1381)], O, X, 16, n0))
        part('ROA__inner', 'Rubber', turned([(0, 1105), (W, 1105), (W, 1200), (0, 1200)], O, X, 16, n1))
        hole = lambda r, q, d, n: s.circle(r * np.sin(q), r * np.cos(q), d, n)          # noqa: E731
        part('ROA__dish', 'Wheel', solid(s.circle(0, 0, 182, n0), 1312, 1328, 'side', [hole(134, i * np.pi / 4, 26, eight) for i in range(8)]),
             turned([(178, 1312.2), (RIM, 1312.2), (RIM, 1380), (190, 1380), (178, 1328)], O, X, 16, n0))
        part('ROA__blind', 'Dark', turned([(0, 1296), (RIM - 1, 1296), (RIM - 1, 1312.4), (0, 1312.4)], O, X, 16))
        part('ROA__cap', 'Wheel', turned([(0, 1320), (98, 1320), (94, 1336), (57, 1352), (52, 1388), (42, 1398), (0, 1399)], O, X, 16, cap))
    else:
        part('ROA__tyres', 'Rubber', turned([(0, 1290), (W, 1290), (W, 1385), (RIM - 2, 1385), (RIM - 2, 1310), (0, 1310)], O, X, 16, n0), last=1)
        part('ROA__inner', 'Rubber', turned([(0, 1105), (W, 1105), (W, 1200), (0, 1200)], O, X, 16, n1), last=1)
        part('ROA__dish', 'Wheel', turned([(0, 1300), (RIM, 1300), (RIM, 1380), (178, 1328), (96, 1328), (70, 1340), (50, 1386), (0, 1402)], O, X, 16, n0), last=1)
    part('ROA__far', 'Rubber', turned([(0, 1105), (W, 1105), (W, 1385), (0, 1385)], O, X, 16, n0), first=2)
    part('ROA__drum', 'Wheel', turned([(0, 1196), (100, 1196), (100, 1314), (0, 1314)], O, X, 8), last=0)


def sprocket(s, L, part):
    turned, solid = s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    # ---- the sprocket: two rings of 21 teeth, the outer disc with six openings, a wide round cap
    r0, r1 = 386.0, s.SPROCKET
    turn = lambda i, d: np.radians(i * 360 / 21 + d)                        # noqa: E731
    teeth = lambda *q: [(r * np.sin(turn(i, d)), r * np.cos(turn(i, d))) for i in range(21) for r, d in q]          # noqa: E731
    plain = teeth((r0, -5.2), (r1 - 2, -2.0), (r1 - 2, 2.0), (r0, 5.2)) if L == 0 else teeth((r0, -6.2), (r1, -1.2))

    def opening(q, r_in, r_out, a_in, a_out, n):
        P = [(r_in * np.sin(q - a_in), r_in * np.cos(q - a_in)), (r_out * np.sin(q - a_out), r_out * np.cos(q - a_out)), (1.07 * r_out * np.sin(q), 1.07 * r_out * np.cos(q)), (r_out * np.sin(q + a_out), r_out * np.cos(q + a_out)), (r_in * np.sin(q + a_in), r_in * np.cos(q + a_in))]
        return s.c.rounded(P, (22, 46, 60, 46, 22), n)
    holes = [opening(i * np.pi / 3, 212, 326, 0.20, 0.36, lod(2, 1, 0, 0)) for i in range(6)]
    if L < 2:
        part('SPR__disc', 'Wheel', solid(plain, 1306, 1346, 'side', holes))
        part('SPR__ring', 'Wheel', solid(plain, 1140, 1166, 'side'))
    else:
        part('SPR__disc', 'Wheel', solid(s.circle(0, 0, 408, lod(0, 0, 14, 10)), 1140, 1344, 'side'))
    cap = [(0, 1340), (206, 1340), (202, 1352), (190, 1362), (184, 1392), (164, 1410), (142, 1416), (118, 1410), (104, 1400), (34, 1398), (32, 1410), (0, 1411)]
    part('SPR__hub', 'Wheel', turned(cap if L == 0 else [(0, 1340), (204, 1340), (182, 1396), (142, 1414), (104, 1398), (0, 1400)], O, X, 16, lod(24, 18, 10, 8)))
    part('SPR__drum', 'Wheel', turned([(0, 1090), (322, 1138), (322, 1166), (196, 1176), (196, 1322), (0, 1322)], O, X, 16, lod(14, 14, 10, 8)), last=1)


def idler(s, L, part):
    turned, solid, hull_of = s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    # ---- the idler: eight spokes, wide at the rim, each with a rib
    r = s.IDLER
    many = (lod(26, 18, 12, 10), lod(26, 16, 0, 0), lod(24, 14, 10, 8)) if not few(s, L) else (12, 12, 8)
    ring = lambda a, b, d: turned([(r - 40, a), (r - 6, a), (r, a + 6), (r, b - 6), (r - 6, b), (r - 40, b)] if L == 0 and d > 0 else [(r - 40, a), (r, a), (r, b), (r - 40, b)], O, X, 16, many[0])      # noqa: E731
    q8 = np.arange(8) * np.pi / 4 + 0.2
    if L < 2:
        part('IDL__rings', 'Wheel', ring(1290, 1356, 1), ring(1134, 1200, -1))
        wedge = lambda q: [(rr * np.sin(t), rr * np.cos(t)) for rr, t in ((r - 46, q - 0.19), (r - 38, q), (r - 46, q + 0.19), (186, q + 0.09), (158, q), (186, q - 0.09))]       # noqa: E731
        part('IDL__spokes', 'Wheel', solid(s.circle(0, 0, r - 20, many[1]), 1306, 1320, 'side', [s.c.rounded(wedge(q + np.pi / 8), 30, lod(1, 0, 0, 0)) for q in q8]))
        if L == 0:
            part('IDL__ribs', 'Wheel', *[hull_of([(x, rr * np.cos(q) - e * 6 * np.sin(q), rr * np.sin(q) + e * 6 * np.cos(q)) for e in (-1, 1) for rr, x in ((116, 1376), (r - 34, 1344), (116, 1250), (r - 34, 1296))]) for q in np.pi / 2 - q8 + np.pi / 2])
            part('IDL__innerspokes', 'Wheel', *[hull_of([(x, rr * np.cos(q) - e * w * np.sin(q), rr * np.sin(q) + e * w * np.cos(q)) for e in (-1, 1) for rr, w in ((110, 22), (r - 34, 44)) for x in (1164, 1176)]) for q in q8])
    else:
        part('IDL__rings', 'Wheel', turned([(0, 1150), (r, 1134), (r, 1356), (0, 1320)], O, X, 16, lod(0, 0, 12, 10)))
    hub = [(0, 1130), (116, 1130), (116, 1376), (108, 1392), (84, 1410), (52, 1422), (0, 1427)]
    part('IDL__hub', 'Wheel', turned(hub if L == 0 else [(0, 1130), (114, 1130), (114, 1380), (70, 1418), (0, 1426)], O, X, 16, many[2]), last=1)
    if L == 0:
        part('IDL__bolts', 'Wheel', *[s.turned([(0, 0), (12, 0), (11, 12), (0, 13)], (1398, 82 * np.cos(t), 82 * np.sin(t)), (1, 0.42 * np.cos(t), 0.42 * np.sin(t)), 6) for t in np.arange(6) * np.pi / 3 + 0.3])
