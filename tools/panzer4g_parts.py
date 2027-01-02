"""The list of parts of the Panzer IV Ausf. G (tools/panzer4g_source.py has its measures and explains the axes; X right, Y up from the ground, Z ahead, mm)."""
import numpy as np

from panzer3_parts import raised
from panzer3j_parts import cone, hinge, links, nut, pyramid

a_ = np.array
CONES = [(k * x, y) for k in (1, -1) for x, y in ((1088, 1601), (936, 1599), (1090, 1488), (924, 1478), (1033, 1394), (922, 1394), (968, 1306))]       # the rear plate's bolts: X, Y
PIPE = (-120.0, 1350.0, -2640.0)                         # the exhaust's mouth
HATCHES = (40, 560), (-560, -40)                         # over the engine, across
SOCKET = (1206.0, 1590.0, 250.0)                         # of the aerial


def stud(s, p, out, r=10, h=8):
    """A small bolt of four corners, where many stand."""
    return s.turned([(0, -2), (r, -2), (r * 0.78, h), (0, h)], p, out, 16, 4)


def hull(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, N, W, D = s.TUB, s.NARROW, s.UPPER, s.DECK
    dy = s.deck_y
    side = lambda P, x0, x1, *h: [solid(P, *sorted((k * x0, k * x1)), 'side', *h) for k, _ in s.BOTH]               # noqa: E731

    # ================= plates: the crew's room, wider from the driver's plate to the turret; the engine's
    (z0, y0), (z1, y1) = s.FOOT, s.BROW
    (xa, ya), (xb, yb) = s.INTAKE
    part('telo__upper', 'Paint', hull_of([(k * x, y, z) for k, _ in s.BOTH for x, y, z in ((N, y0, z0), (N, y1, z1), (W, y0, s.BEND), (W, D, s.BEND))]),
         solid([(s.BEND, y0), (s.BEND, D), s.AFT[1], (s.ENGINE, dy(s.ENGINE)), (s.ENGINE, y0)], -W, W, 'side'),
         hull_of([(k * x, y, z) for k, _ in s.BOTH for z in (s.ENGINE, s.TAIL) for x, y in ((W, dy(z)), (xa, ya), (xb, yb))]))
    part('telo__tub', 'Paint', solid([s.FOOT, s.KNEE, s.CHIN, (2500, 432), (2420, s.FLOOR), (-2290, s.FLOOR), (-2395, 520), (s.REAR, 640), (s.REAR, 1242)], -B, B, 'side'))
    # over the air intakes the engine's sides stand out a finger's breadth further than the crew's room; the end of that edge, or one sees into the tank there
    z = s.ENGINE
    part('telo__ends', 'Paint', *[solid([(k * (W - 5), dy(z) - 2), (k * W, dy(z) - 2), (k * xa, ya), (k * (W - 5), ya - 17)], z - 4, z + 2, 'end') for k, _ in s.BOTH])
    # the rear plate, an angle under it
    R = s.TAIL
    part('telo__overhang', 'Paint', solid([(W, dy(R)), (xa + 6, ya), (xb, yb - 4), (-xb, yb - 4), (-xa - 6, ya), (-W, dy(R))], R - 24, R + 4, 'end'))
    part('Box01__strip', 'Paint', solid([(R - 22, 1264), (R - 36, 1262), (R - 36, 1248), (R - 66, 1244), (R - 66, 1234), (R - 22, 1234)], -826, 826, 'side'))
    if L == 0:
        part('telo__welds', 'Paint', *[rod([(k * (s.side_x(z) + 1), y, z) for z, y in ((z0, y0 + 4), (z1, y1))], 9, 5) for k, _ in s.BOTH],
             *[rod([(k * B, y, z) for z, y in (s.KNEE, s.CHIN)], 9, 5) for k, _ in s.BOTH], rod([(k * B, s.KNEE[1], s.KNEE[0]) for k in (-1, 1)], 8, 5),
             *[rod([(k * (W + 1), 1262, z), (k * (W + 1), D - 4, z)], 6, 5) for k, _ in s.BOTH for z in (-690,)])
        part('telo__stripbolts', 'Paint', *[nut(s, (x, 1244, R - 50), (0, 1, 0), 11, 9) for x in (-740, -480, -200, 200, 480, 740)])
    # the side's lower half over the engine is a perforated plate
    for k, _ in s.BOTH:
        q = [(k * x, y, z) for z in (s.ENGINE - 26, R + 34) for x, y in ((xa, ya), (xb, yb))]
        P = s.Plate([q[0], q[1], q[3], q[2]], (k * 3000, 200, -1700))
        poly = [P.uv(p) for p in P.P]
        mid = sum(poly) / 4
        big = mid + (a_(poly) - mid) * (0.985, 0.90)
        part('telo__intakes', 'Paint', P.solid(big, -3, 7), last=2)
        if L == 0:
            ribs = [P.uv(P.on(x=k * x, z=z)) for z in (-1310, -1660, -2010) for x in (xb + 18, xa - 14)]
            part('telo__intakeribs', 'Paint', *[P.solid([a + (-7, 0), a + (7, 0), b + (7, 0), b + (-7, 0)], 4, 15) for a, b in zip(ribs[::2], ribs[1::2])],
                 *[P.solid([a_(big[i]) + (0, e), a_(big[(i + 1) % 4]) + (0, e), a_(big[(i + 1) % 4]) + (0, e - g), a_(big[i]) + (0, e - g)], 5, 13) for i, e, g in ((1, 14, 22), (3, 8, 22))])

    # ================= the hull's sides
    z, y = s.DRIVE                                                          # the final drive's housing with its ring of bolts
    drive = [(0, 870), (340, 870), (338, 904), (322, 916), (266, 916), (250, 940), (160, 976), (118, 1060), (0, 1060)] if L == 0 else [(0, 870), (338, 870), (338, 906), (250, 940), (130, 1010), (0, 1060)]
    part('telo__drives', 'Paint', *[turned(drive, (0, y, z), (k, 0, 0), 24) for k, _ in s.BOTH], last=1)
    if L == 0:
        part('telo__drivebolts', 'Paint', *[stud(s, (k * 916, y + 296 * np.cos(t), z + 296 * np.sin(t)), (k, 0, 0), 14, 13) for k, _ in s.BOTH for t in np.arange(12) * np.pi / 6 + 0.2])
    z, y = s.IDLE                                                           # the idler's axle in its tube across the hull's end, with the ring that turns it to tighten the track
    tube = [(0, 632), (38, 632), (40, 676), (62, 682), (62, 740), (92, 750), (90, 796), (74, 804), (74, 866), (96, 876), (94, 904), (70, 1090), (0, 1090)] if L == 0 else [(0, 632), (58, 660), (90, 760), (74, 910), (70, 1090), (0, 1090)]
    part('telo__idlerarms', 'Paint', *[turned(tube, (0, y, z), (k, 0, 0), 11) for k, _ in s.BOTH], last=1)
    part('telo__idlerarms', 'Paint', *side([(-2230, 760), (z - 20, 706), (z - 96, 640), (z - 96, 570), (z - 20, 508), (-2230, 470)], B - 44, B + 14), last=2)
    if L == 0:
        part('telo__idlerbolts', 'Paint', *[stud(s, (k * 902, y + 82 * np.cos(t), z + 82 * np.sin(t)), (k, 0, 0), 11, 10) for k, _ in s.BOTH for t in np.arange(6) * np.pi / 3])
    # two caps on each side, over the ends of the shafts inside
    for k, _ in s.BOTH:
        for z in (262, -770):
            part('telo__caps', 'Paint', turned([(0, 876), (72, 876), (70, 894), (48, 902), (44, 918), (0, 920)], (0, 926, z), (k, 0, 0), 12), solid([(z + 64, 868), (z + 128, 880), (z + 128, 972), (z + 64, 984)], *sorted((k * 876, k * 892)), 'side'), last=1)
            if L == 0:
                part('telo__capbolts', 'Paint', nut(s, (k * 920, 926, z), (k, 0, 0), 17, 14), *[stud(s, (k * 892, 926 + e, z + 102), (k, 0, 0), 12, 10) for e in (-28, 28)])

    suspension(s, L, part)
    fenders(s, L, part, kind)
    deck(s, L, part, kind)


def suspension(s, L, part):
    """Four carriers of two wheels on each side, what the arms strike against, the return rollers."""
    box, turned, solid, hull_of = s.box, s.turned, s.solid, s.hull_of
    B = s.TUB
    arms, stops, buffers, bolts, casts = [], [], [], [], []
    for k, _ in s.BOTH:
        X = lambda *v: sorted(k * x for x in v)                             # noqa: E731,B023
        for i in range(4):
            z = s.FIRST - s.STEP * (2 * i + 0.5)
            casts.append(solid([(z - 152, 440), (z + 152, 440), (z + 152, 584), (z + 108, 642), (z - 108, 642), (z - 152, 584)], *X(B - 5, B + 24), 'side'))
            belly = [(x, y, e * w) for x, y, w in ((B + 18, 622, 74), (B + 18, 450, 96), (B + 62, 604, 74), (B + 128, 520, 90), (B + 128, 420, 90), (B + 18, 420, 90)) for e in (-1, 1)]
            casts.append(hull_of([(k * x, y, z + d) for x, y, d in belly]))
            way = a_((k, 0.22, 0.0)) / np.hypot(1, 0.22)
            o = a_((k * (B + 126), 470.0, z))
            casts.append(turned([(0, -20), (94, -20), (92, 12), (44, 20), (0, 32)] if L == 0 else [(0, -20), (94, -20), (88, 16), (0, 30)], o, way, 12))
            if L == 0:
                bolts += [stud(s, (k * (B + 24), y, z + d), (k, 0, 0), 14, 13) for y, d in ((620, -92), (620, -31), (620, 31), (620, 92), (568, -130), (568, 130))]
                u = a_((0.0, 0, 1))
                v = np.cross(way, u)
                bolts += [stud(s, o + way * 18 + 66 * (u * np.cos(t) + v * np.sin(t)), way, 12, 12) for t in np.arange(6) * np.pi / 3 + 0.3]
                for e in (-1, 1):                                           # an arm to each wheel, a leaf spring under them
                    arms.append(hull_of([(k * x, 430 + d * 46, z + e * 20) for x in (1030, 1078) for d in (-1, 1)] + [(k * x, s.AXLE + d * 40, z + e * s.STEP / 2) for x in (1030, 1078) for d in (-1, 1)]))
                arms.append(solid([(z - 236, 372), (z + 236, 372), (z + 120, 340), (z - 120, 340)], *X(966, 1026), 'side'))              # (the leaf springs under them)
            for e in ((1, -1) if i == 3 else (1,)):                         # a cup of rubber on a bracket, before each carrier and behind the last
                w = z + e * 286
                gusset = [(k * x, y) for x, y in ((B - 4, 500), (B + 112, 500), (B + 112, 524), (B + 18, 652), (B - 4, 652))]
                if L == 0:
                    stops.append(solid(gusset, w - 40, w + 40, 'end'))
                    bolts.append(cone(s, (k * B, 610, w), (k, 0, 0), 15, 14))
                else:
                    stops.append(solid(gusset, w - 46, w + 46, 'end'))
                stops.append(turned([(0, 506), (60, 510), (60, 526), (0, 526)], (k * (B + 62), 0, w), (0, 1, 0), 10))
                buffers.append(turned([(0, 456), (34, 456), (48, 476), (46, 510), (0, 510)], (k * (B + 62), 0, w), (0, 1, 0), 9))
    part('telo__arms', 'Paint', *arms, last=0)
    part('telo__bumps', 'Paint', *stops, last=1)
    part('telo__casts', 'Paint', *casts, last=1)
    part('telo__buffers', 'Rubber', *buffers, last=1)
    part('telo__gearbolts', 'Paint', *bolts, last=0)
    zs, y = s.ROLLERS
    R = s.ROLLER
    names = {1: ('Cylinder46', 'Cylinder47', 'Cylinder47', 'Cylinder48'), -1: ('Cylinder22', 'Cylinder04', 'Cylinder04', 'Cylinder21')}
    for k, _ in s.BOTH:
        for z, name in zip(zs, names[k]):
            at, to = (0, y, z), (k, 0, 0)
            ring = lambda x, w=64: [(0, x), (R - 5, x), (R, x + 6), (R, x + w - 6), (R - 5, x + w), (0, x + w)] if L == 0 else [(0, x), (R, x), (R, x + w), (0, x + w)]       # noqa: E731,B023
            outer = ring(1254)[:-1] + [(84, 1318), (84, 1270), (0, 1270)]
            part(name + '__tyres', 'Rubber', turned(outer, at, to, 16), turned([(0, 1142), (R, 1142), (R, 1206), (0, 1206)], at, to, 11), last=1)
            part(name + '__far', 'Rubber', turned([(0, 1142), (R, 1142), (R, 1318), (0, 1318)], at, to, 24), first=2)
            part(name + '__dish', 'Wheel', turned([(0, 1264), (86, 1264), (86, 1316), (76, 1314), (70, 1298), (20, 1302), (0, 1314)] if L == 0 else [(0, 1264), (85, 1264), (85, 1314), (0, 1300)], at, to, 16), last=1)
            part(name + '__drum', 'Wheel', turned([(0, 1200), (56, 1200), (56, 1262), (0, 1262)], at, to, 8), last=1)
            part(name + '__arm', 'Paint', turned([(0, 872), (92, 872), (92, 892), (52, 912), (46, 1146), (0, 1146)], at, to, 10), last=1)


def fenders(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    B, O, y = s.TUB, s.OUTER, s.FENDER
    up = lambda P, h: [(z, q + h) for z, q in P]                            # noqa: E731
    run = list(s.RUN) if L < 2 else [s.RUN[0], s.RUN[2], s.RUN[4]]
    HINGE, HEEL = s.RUN[0], s.RUN[-1]
    for k, name in ((1, 'Loft04'), (-1, 'Loft05')):
        X = lambda *v: sorted(k * x for x in v)                             # noqa: E731,B023
        part(name + '__fender', 'Paint', solid(up(run, 14) + run[::-1], *X(B - 6, O), 'side'))
        flap = lambda a, b: up([a, b], 12) + [(b[0], b[1]), (a[0], a[1])]   # noqa: E731
        part(name + '__flaps', 'Paint', solid(flap(HINGE, s.TIP), *X(954, O - 2), 'side'), solid(flap(HEEL, s.TOE), *X(956, O - 2), 'side'))
        # between glacis and fender the front one has a wall of its own
        part(name + '__guards', 'Paint', solid([(1800, y), *[p for p in s.RUN[:3]][::-1], (2690, 1060), (2700, s.KNEE[1] - 6), (1800, s.glacis_y(1800) - 8)], *X(B + 2, B + 12), 'side'), last=2)
        if L < 3:                                                           # the edge bent down, in three lengths; the flaps' own
            seams = [(*s.RUN[:4], (1650, y)), ((1638, y), (-700, y)), ((-712, y), HEEL)] if L < 2 else [run]
            part(name + '__lip', 'Paint', *[solid(up(P, 13) + up(P, -46)[::-1], *X(O - 8, O + 4), 'side') for P in seams],
                 *[solid(up([a, b], 11) + [(b[0], b[1] - 4), (b[0] - d * 30, b[1] - 30), (a[0] - d * 22, a[1] - 42)], *X(O - 8, O + 3), 'side') for a, b, d in ((HINGE, s.TIP, 1), (HEEL, s.TOE, -1))])
            part(name + '__lip', 'Paint', rod([(k * 956, s.TIP[1] + 3, s.TIP[0]), (k * (O - 2), s.TIP[1] + 3, s.TIP[0])], 11, 6), last=1)
        if L < 2:                                                           # the front flap: a long pin in two hinges, bent at its outer end
            q, z = HINGE[1] + 22, HINGE[0]
            pin = [(k * 948, q, z), (k * (O - 14), q, z)] + ([(k * (O + 6), q - 4, z + 4), (k * (O + 10), q - 44, z + 24), (k * (O - 4), q - 58, z + 32)] if L == 0 else [])
            part(name + '__hinge', 'Paint', rod(pin, 9, 8), rod([(k * 962, HEEL[1] + 14, HEEL[0]), (k * (O - 6), HEEL[1] + 14, HEEL[0])], 9, 6))
        if L == 0:
            down = a_((0.0, s.TIP[1] - HINGE[1], s.TIP[0] - HINGE[0]))
            down /= np.linalg.norm(down)
            out = a_((0.0, -down[2], down[1])) * -1
            o = a_((0.0, HINGE[1] + 12, HINGE[0]))
            for x in (1062, 1336):
                for a, b, way, off in ((14, 62, down, out), (-62, -14, a_((0.0, 0.06, 1.0)), a_((0.0, 1, -0.06)))):
                    c = a_((k * x, 0.0, 0.0)) + o + off * 3
                    part(name + '__hingeleaves', 'Paint', hull_of([c + way * t + off * h + (e * 48, 0, 0) for t in (a, b) for h in (0, 6) for e in (-1, 1)]))
                    part(name + '__hingescrews', 'Paint', *[stud(s, c + way * (a + b) * 0.55 + off * 6 + (e * 28, 0, 0), off, 9, 7) for e in (-1, 1)])
                part(name + '__hinge', 'Paint', rod([(k * (x - 46), HINGE[1] + 22, HINGE[0]), (k * (x + 46), HINGE[1] + 22, HINGE[0])], 14, 10))
            # the rear flap is screwed together all round
            down = a_((0.0, s.TOE[1] - HEEL[1], s.TOE[0] - HEEL[0]))
            far = np.linalg.norm(down)
            down /= far
            out = a_((0.0, -down[2], down[1]))
            q = [(x, t) for t in (30, far - 26) for x in np.linspace(984, O - 28, 4)] + [(x, t) for x in (978, O - 24) for t in np.linspace(30, far - 26, 5)[1:-1]]
            part(name + '__flapscrews', 'Paint', *[stud(s, (k * x, HEEL[1] + 12, HEEL[0]) + down * t + out * 1, out, 11, 7) for x, t in q])
            # an angle along the hull carries the fender, with its bolts; screws on top along the edge
            part(name + '__angle', 'Paint', box(*X(B - 4, B + 58), y - 12, y, -2300, 1700), box(*X(B - 4, B + 8), y - 58, y, -2300, 1700))
            part(name + '__anglebolts', 'Paint', *[stud(s, (k * (B + 8), y - 34, z), (k, 0, 0), 11, 9) for z in np.arange(-2200, 1700, 480)])
            part(name + '__anglebolts', 'Paint', *[stud(s, (k * x, s.fender_y(z) - 1, z), (0, 1, 0), 10, 5) for x, zs in ((O - 24, (2560, 2300, 1950, 1560, 640, -780, -1250, -1700, -2150, -2560)), (900, (2560, 2300))) for z in zs])
            # what holds it from below
            part(name + '__stays', 'Paint', *[solid([(k * a, b) for a, b in ((B, y - 4), (O - 40, y - 4), (O - 40, y - 22), (B + 40, y - 58), (B, y - 58))], z - 5, z + 5, 'end') for z in (1960, -2080)])
    # the shaded driving light on the left, a horn beside it; a small lamp on the right; behind, the light to keep the distance by
    q = s.fender_y(2210)
    p = (-1250, q, 2210)
    part('Cylinder06__lamp', 'Paint', turned([(0, -2), (44, -2), (44, 8), (22, 14), (18, 48), (28, 54), (28, 70), (0, 72)], p, (0, 1, 0), 14), last=1)
    if kind == 'f2' and L == 2:                                             # (without its foot the lamp hangs in the air)
        part('Cylinder06__lamp', 'Paint', box(p[0] - 20, p[0] + 20, p[1] - 30, p[1] + 74, p[2] - 20, p[2] + 20))
    if L < 3:
        ring = lambda h, a, b, d: [(p[0] + a * np.sin(t), q + h, p[2] + d + (b * np.cos(t) if np.cos(t) > 0 else 0.72 * a * np.cos(t))) for t in np.linspace(0, 2 * np.pi, (14, 9, 6)[L], endpoint=False)]       # noqa: E731
        part('Cylinder06__notekhead', 'Paint', hull_of(ring(64, 66, 104, 0) + ring(84, 74, 112, 0) + ring(112, 50, 58, -6) + ring(122, 22, 24, -8)))
    q = s.fender_y(2390)
    p = (-1100, q + 66, 2390)
    part('Loft05__horn', 'Paint', turned([(0, -44), (26, -42), (34, -18), (34, 0), (62, 6), (64, 18), (54, 22), (20, 16), (0, 18)] if L == 0 else [(0, -44), (34, -18), (62, 8), (0, 20)], p, (-0.25, 0.1, 1), 14), solid([(p[0] - 14, q - 1), (p[0] + 14, q - 1), (p[0] + 10, q + 40), (p[0] - 10, q + 40)], p[2] - 24, p[2] - 14, 'end'), last=1)
    if L == 0:
        part('Loft05__lampcable', 'Rubber', rod([(-1250, s.fender_y(2150) + 16, 2168), (-1200, s.fender_y(2060) + 6, 2060), (-1080, s.fender_y(1900) + 6, 1900), (-980, y + 20, 1806)], 7, 5), rod([(-1100, q + 52, 2346), (-1070, q + 8, 2290), (-1060, s.fender_y(2060) + 5, 2060), (-1080, s.fender_y(1910) + 5, 1910)], 7, 5))
    q = s.fender_y(2420)
    p = (1330, q + 66, 2420)
    part('Cylinder51__lamp', 'Paint', turned([(0, -36), (32, -34), (48, -20), (50, 14), (42, 16), (40, 8), (0, 8)], p, (0, 0, 1), 18), solid([(1296, q - 1), (1364, q - 1), (1342, q + 24), (1318, q + 24)], 2404, 2418, 'end'), last=2)
    part('Cylinder51__glass', 'Lens', turned([(0, 7), (41, 7), (36, 13), (0, 15)], p, (0, 0, 1), 16), last=1)
    p = (-1310, y + 84, -2560)
    part('Loft05__rearlamp', 'Paint', box(p[0] - 66, p[0] + 66, p[1] - 30, p[1] + 34, p[2] - 26, p[2] + 26), box(p[0] - 9, p[0] + 9, y + 12, p[1], p[2] - 10, p[2] + 10), box(p[0] - 70, p[0] + 70, p[1] + 30, p[1] + 38, p[2] - 48, p[2] + 28), last=1)
    part('Loft05__rearlampglass', 'Lens', *[box(p[0] + a - 19, p[0] + a + 19, p[1] - 14, p[1] + 6, p[2] - 28, p[2] - 25) for a in (-30, 30)], last=0)
    if kind == 'skirts':
        skirts(s, L, part)


def skirts(s, L, part):
    """5 mm plates against anti-tank rifles, hung on a rail beside the tracks."""
    rod, solid, hull_of = s.rod, s.solid, s.hull_of
    low, high, x = 706.0, 1664.0, 1622.0
    ends = np.linspace(2330.0, -2590.0, 6)
    for k, name in ((1, 'Loft04'), (-1, 'Loft05')):
        X = lambda *v: sorted(k * e for e in v)                             # noqa: E731,B023
        for i, (a, b) in enumerate(zip(ends, ends[1:])):
            a, b = a - 5, b + 5
            P = [(a, low), (a, high), (b, high), (b, low)]
            if i == 0:                                                      # the first and the last are cut back below
                P = [(a - 330, low), (a, low + 390), (a, high - 120), (a - 150, high), (b, high), (b, low)]
            if i == 4:
                P = [(a, low), (a, high), (b + 90, high), (b, high - 90), (b, low + 330), (b + 300, low)]
            d = 7 * (i % 2)
            part(name + '__skirts', 'Paint', solid(P, *X(x + d, x + d + (6 if L < 2 else 9)), 'side'))
            if L == 0:                                                      # each hangs on two hooks and has two holes to lift it
                part(name + '__skirthooks', 'Paint', *[hull_of([(k * e, y, z + w * q) for w in (-1, 1) for e, y, q in ((x - 34, high - 40, 15), (x + d + 12, high - 40, 15), (x + d + 12, high - 112, 11), (x + d + 5, high - 112, 11), (x - 34, high - 52, 15))]) for z in (a - 210, b + 210)])
        part(name + '__rail', 'Paint', rod([(k * (x - 22), high - 58, 2190), (k * (x - 22), high - 58, -2480)], 16, (8, 5, 4, 4)[L]), last=1)
        for z in (1500, 480, -640, -1500, -2300) if L < 2 else ():
            w = s.side_x(z) if z > s.BEND else s.UPPER
            part(name + '__skirtarms', 'Paint', rod([(k * (w - 4), high - 58, z), (k * (x - 22), high - 58, z)], 14, 6))
            if L == 0 and z in (1500, -640, -2300):
                part(name + '__skirtarms', 'Paint', solid([(k * (w - 2), high - 58), (k * (w + 190), high - 58), (k * (w + 12), high - 250), (k * (w - 2), high - 250)], z - 5, z + 5, 'end'))
        if L == 0:                                                          # below, brackets on the fender hold them off the tracks
            for z in (1950, 960, -30, -1010, -2000):
                q = s.fender_y(z) - 6
                part(name + '__skirtarms', 'Paint', hull_of([(k * e, q + h, z + w * 22) for e in (s.OUTER - 60, x - 2) for h in (-8, 0) for w in (-1, 1)]))


def front(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    rnd = s.c.rounded
    N = s.NARROW
    fz, gy = s.front_z, s.glacis_y
    F = s.Plate([(-N, *s.FOOT[::-1]), (N, *s.FOOT[::-1]), (N, *s.BROW[::-1]), (-N, *s.BROW[::-1])], (0, 1400, 6000))
    out = F.at(0, 0, 1) - F.at(0, 0, 0)

    # ---- the driver's visor: a thick bar that comes down over a block with the glass
    x = s.DRIVER
    bar = [(-6, 1472), (18, 1468), (96, 1424), (102, 1412), (102, 1378), (88, 1358), (-6, 1358)]
    P = [(X, y, fz(y) + z) for z, y in bar for X in (x - 286, x + 286)]
    if L < 2:                                                               # (its ends are cut back)
        P = [(x + e * w, y, fz(y) + z) for z, y in bar for e in (-1, 1) for w in ((288,) if z < 30 else (258,))]
    part('telo__visor', 'Paint', hull_of(P))
    # (what stands behind the bar ends above the driver's eye, or he would see it as a line across his slit)
    block = lambda x0, x1, y0, y1, d: hull_of([(X, y, fz(y) + z) for X in (x0, x1) for y in (y0, y1) for z in (-6, d if y == y1 else d - 14)])        # noqa: E731
    part('telo__visorblock', 'Paint', block(x - 218, x - 150, 1264, 1382, 78), block(x + 150, x + 218, 1264, 1382, 78), block(x - 218, x + 218, 1252, 1298, 78), last=1)
    part('telo__visorblock', 'Paint', block(x - 218, x + 218, 1252, 1360, 78), first=2, last=2)
    part('telo__visorslit', 'Dark', block(x - 151, x + 151, 1296, 1382, 34), last=1)
    part('telo__visorglass', 'Lens', block(x - 118, x + 118, 1308, 1382, 40), last=0)
    if L == 0:
        part('telo__visorholes', 'Dark', *[turned([(0, -2), (11, -2), (11, 1.5), (0, 1.5)], F.on(x=x + a, y=1505), out, 10) for a in (-62, 62)])
        part('telo__visorbolts', 'Paint', *[cone(s, F.on(x=x + a, y=y), out, 13, 12) for a, y in ((-252, 1316), (252, 1316))])
    # ---- the ball mount
    g = F.on(x=s.GUNNER, y=1399)
    ball = 'sphere(164,segs=%d) | move%s' % (lod(28, 16, 10, 8), s.pt(g - out * 70))
    if L < 2:
        ball += ' | cut(%s)' % box(s.GUNNER - 86, s.GUNNER + 58, 1356, 1456, g[2] + 28, g[2] + 300)
    part('telo__mgball', 'Paint', ball)
    part('telo__mgframe', 'Paint', turned([(148, -4), (172, -4), (172, 9), (158, 16), (148, 16)] if L == 0 else [(0, -4), (168, -4), (156, 14), (0, 14)], g, out, 26), last=1)
    part('telo__mgport', 'Dark', box(s.GUNNER - 85, s.GUNNER + 57, 1357, 1455, g[2] + 24, g[2] + 30), last=1)
    part('telo__mginner', 'Paint', 'sphere(50,segs=%d) | move%s' % (lod(16, 10, 6, 6), s.pt((s.MG[0], s.MG[1], g[2] + 22))), last=1)
    # ---- a plate on the right fender that catches what comes in under the machine gun
    y = s.FENDER + 13
    part('Loft04__splash', 'Paint', hull_of([(X, h, Z + e) for X, h, Z in ((968, y - 2, 1842), (968, y + 88, 1836), (1400, y - 2, 1700), (1400, y + 30, 1698)) for e in (0, 9)]), last=2)

    # ---- the slanting walls beside the two men: a cover with a slit, four bolts, a hook to lift the roof
    for k, _ in s.BOTH:
        S = s.Plate([(k * N, *s.FOOT[::-1]), (k * s.UPPER, s.FOOT[1], s.BEND), (k * s.UPPER, s.DECK, s.BEND), (k * N, *s.BROW[::-1])], (k * 5000, 1400, 1300))
        way = S.at(0, 0, 1) - S.at(0, 0, 0)
        m = S.on(z=1370, y=1402)
        part('telo__sideport', 'Paint', raised(s, S, m, 392, 196, 30, (10, 32), 11, lod(3, 1, 0, 0)), last=2)
        part('telo__sideslit', 'Dark', S.solid(s.rect(S, m - (0, 8, 0), 130, 10), 29, 34), last=0)
        if L == 0:
            part('telo__sidebolts', 'Paint', *[cone(s, S.on(z=z, y=y), way, 20, 13, 8) for z in (1300, 1440) for y in (1278, 1526)])
        if L < 2:
            m = S.on(z=1620, y=1512)
            part('telo__liftplates', 'Paint', S.solid(rnd([S.uv(m) + d for d in ((-70, -26), (70, -26), (30, 40), (-30, 40))], 24, lod(3, 1, 0, 0)), -3, 15))
        if L == 0:
            part('telo__sidebolts', 'Paint', *[nut(s, S.at(*(S.uv(m) + (d, -8)), 14), way, 17, 13) for d in (-42, 42)])
            q = S.uv(m)
            part('telo__lifts', 'Paint', rod([S.at(*(q + d), w) for d, w in (((0, 10), 6), ((0, 22), 38), ((0, 48), 50), ((0, 74), 40), ((0, 82), 18))], 12, 8))

    # ---- the roof: a hatch over each man, its raised frame, hinge, handle and the little flap for signals
    R = s.Plate([(-N, *s.BROW[::-1]), (N, *s.BROW[::-1]), (s.UPPER, s.DECK, s.BEND), (-s.UPPER, s.DECK, s.BEND)], (0, 6000, 1300))
    up = R.at(0, 0, 1) - R.at(0, 0, 0)
    at = lambda x, z, w=0: R.on(x=x, z=z) + up * w                          # noqa: E731
    for k, _ in s.BOTH:
        q = [R.uv(R.on(x=k * a, z=b)) for a, b in ((350, 1700), (902, 1700), (928, 1330), (846, 1240), (432, 1240), (350, 1330))]
        mid = sum(q) / 6
        part('telo__collar', 'Paint', R.solid(rnd(mid + (a_(q) - mid) * 1.045, 24, lod(2, 0, 0, 0)), -4, 15), last=1)
        part('telo__lids', 'Paint', R.solid(rnd(q, 24, lod(2, 0, 0, 0)), -4, 27), last=2)
        if L == 0:
            part('telo__lidrims', 'Paint', R.solid(rnd(mid + (a_(q) - mid) * 0.985, 24, 2), 20, 36, [mid + (a_(q) - mid) * 0.93]))
            part('telo__lidflaps', 'Paint', turned([(0, 20), (72, 20), (72, 40), (62, 46), (0, 48)], at(k * 640, 1560), up, 18), rod([at(k * 640 + d, 1476, 38) for d in (-44, 44)], 13, 8))
            part('telo__lidhinges', 'Paint', *[t for x in (470, 800) for t in (R.solid([R.uv(at(k * x + a, z)) for a, z in ((-44, 1694), (44, 1694), (44, 1748), (-44, 1748))] if False else [R.uv(at(k * x + a, z)) for a, z in ((-46, 1650), (46, 1650), (46, 1716), (-46, 1716))], 24, 40), rod([at(k * x + a, 1712, 26) for a in (-50, 50)], 15, 8))])
            part('telo__lidhandles', 'Paint', rod([at(k * 640 + a, z, h) for a, z, h in ((-80, 1330, 20), (-74, 1334, 62), (74, 1334, 62), (80, 1330, 20))], 10, 6), turned([(0, 20), (30, 20), (30, 34), (12, 40), (0, 40)], at(k * 440, 1420), up, 10))

    # ---- the glacis: two hatches to the steering brakes, each with its cowl and hinges, a plate between them that is screwed down
    G = s.Plate([(-880, *s.FOOT[::-1]), (880, *s.FOOT[::-1]), (880, *s.KNEE[::-1]), (-880, *s.KNEE[::-1])], (0, 8000, 2600))
    way = G.at(0, 0, 1) - G.at(0, 0, 0)
    bolts = []
    for k, _ in s.BOTH:
        q = [G.uv(G.on(x=k * X, z=z)) for X, z in ((512, 1870), (850, 1870), (850, 2560), (512, 2560))]
        part('telo__hatches', 'Paint', G.solid(rnd(q, 70, lod(4, 2, 0, 0)), -4, 8), last=1)
        c = G.uv(G.on(x=k * 676, z=2040))
        rings = []
        for h, a, b, d in ((-4, 86, 158, 0), (34, 82, 150, 4), (70, 62, 116, 22), (92, 30, 62, 38)) if L < 2 else ((-4, 84, 150, 0), (84, 44, 76, 30)):
            n = lod(12, 8, 5, 4)
            rings += [G.at(c[0] + a * np.sin(t), c[1] + d + b * np.cos(t), h) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
        part('telo__cowls', 'Paint', hull_of(rings))
        m = G.on(x=k * 676, z=2572)
        part('telo__pads', 'Paint', raised(s, G, m, 214, 116, 18, (6, 34), 12, lod(2, 1, 0, 0)), last=1)
        if L == 0:
            u, v = G.uv(m)
            bolts += [cone(s, G.at(u + a * 74, v + b_ * 32, 34), way, 13, 13) for a in (-1, 1) for b_ in (-1, 1)]
            part('telo__padpits', 'Dark', *[G.solid(s.rect(G, G.at(u + a * 24, v - 4), 30, 34, 5, 1), 33, 35.5) for a in (-1, 1)])
            part('telo__pads', 'Paint', rod([G.at(u - 98, v + 62, 14), G.at(u + 98, v + 62, 14)], 14, 8))
        if L == 0:
            part('telo__hatchlocks', 'Paint', turned([(0, 4), (18, 4), (18, 13), (0, 14)], G.on(x=k * 560, z=2300), way, 12))
    q = [G.uv(G.on(x=X, z=z)) for X, z in ((-300, 2010), (300, 2010), (300, 2540), (-300, 2540))]
    part('telo__hatches', 'Paint', G.solid(rnd(q, 60, lod(4, 2, 0, 0)), -4, 7), last=1)
    if L == 0:
        part('telo__hatchlocks', 'Paint', *[turned([(0, 4), (15, 4), (15, 12), (0, 13)], G.on(x=X, z=2500), way, 10) for X in (-240, 0, 240)])
    part('telo__padbolts', 'Paint', *bolts, last=0)

    # ---- the nose: the towing brackets, spare links
    Q = s.Plate([(-880, *s.KNEE[::-1]), (880, *s.KNEE[::-1]), (880, *s.CHIN[::-1]), (-880, *s.CHIN[::-1])], (0, 700, 9000))
    way = Q.at(0, 0, 1) - Q.at(0, 0, 0)
    for k, _ in s.BOTH:
        c = Q.uv(Q.on(x=k * 742, y=832))
        e = a_([(-122, -58), (-84, -92), (84, -92), (122, -58), (122, 74), (96, 92), (-96, 92), (-122, 74)])
        part('telo__towplates', 'Paint', Q.solid(c + e, -4, 22), last=2)
        cheek = lambda u: hull_of([Q.at(c[0] + u + d, c[1] + v, w) for d in (-11, 11) for v, w in ((58, 18), (-62, 18), (34, 108), (-26, 116), (-44, 92))])      # noqa: E731,B023
        part('telo__towlugs', 'Paint', *[cheek(u) for u in (-46, 46)], last=1)
        part('telo__towlugs', 'Paint', hull_of([Q.at(c[0] + u, c[1] + v, w) for u in (-56, 56) for v, w in ((58, 18), (-62, 18), (34, 108), (-40, 110))]), first=2, last=2)
        if L < 2:
            part('telo__towpins', 'Steel', rod([Q.at(c[0] - 78, c[1] + 2, 82), Q.at(c[0] + 78, c[1] + 2, 82)], 17, 10))
        if L == 0:
            part('telo__towbolts', 'Paint', *[cone(s, Q.at(c[0] + u, c[1] + v, 22), way, 16, 15) for u in (-94, 94) for v in (-52, 8, 64)], *[rod([Q.at(c[0] + e_ * 66, c[1] + v, w) for v, w in ((4, 82), (22, 100), (-10, 112), (-26, 92))], 5, 5) for e_ in (1,)])
    if kind in ('', 'skirts'):
        part('telo__linkrack', 'Paint', *[G.solid([G.uv(G.on(x=x_ + a, z=z)) for a, z in ((-7, 1990), (7, 1990), (7, 2330), (-7, 2330))], -3, 46) for x_ in (-506, 416)], last=1)
        links(s, L, part, G, -45, None, 7, 'glacis')
    if kind in ('desert', 'winter'):
        links(s, L, part, Q, 0, 760, 9, 'nose')
        shelf = [(X, y, s.nose_z(y) + z) for X in (-600, 600) for y, z in ((588, -4), (560, -4), (574, 86), (562, 86))]
        part('telo__noserack', 'Paint', hull_of(shelf), hull_of([(X, y, s.nose_z(562) + z) for X in (-600, 600) for y in (566, 604) for z in (80, 89)]), last=2)


def deck(s, L, part, kind):
    """The roof behind the turret, over the engine."""
    rod, turned, hull_of = s.rod, s.turned, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    W, dy = s.UPPER, s.deck_y
    rnd = s.c.rounded
    P = s.Plate([(-W, dy(-720), -720), (W, dy(-720), -720), (W, dy(s.TAIL), s.TAIL), (-W, dy(s.TAIL), s.TAIL)], (0, 6000, -1500))
    up = P.at(0, 0, 1) - P.at(0, 0, 0)
    on = lambda x, z, w=0: P.on(x=x, z=z) + up * w                          # noqa: E731
    bolts = []
    for x0, x1 in HATCHES:
        q = [P.uv(on(x, z)) for x, z in ((x0, -1310), (x1, -1310), (x1, -2060), (x0, -2060))]
        part('telo__deckhatches', 'Paint', P.solid(rnd(q, 40, lod(3, 1, 0, 0)), -4, 10), last=1)
        for x in (x0 + 110, x1 - 110):
            part('telo__deckpads', 'Paint', *hinge(s, L, P, on(x, -1312), 124, 40, bolts), last=0)
        # two hoods over the slits the engine breathes through
        for z in (-1530, -1800):
            part('telo__hoods', 'Paint', hull_of([on(X + e * i, z + dz, w) for X, e in ((x0 + 60, 1), (x1 - 60, -1)) for dz, w, i in ((78, 8, 0), (66, 34, 6), (24, 58, 14), (-58, 62, 16), (-76, 54, 16), (-76, 42, 16), (-20, 36, 12), (40, 8, 0))]), last=2)
            part('telo__hoodslits', 'Dark', hull_of([on(X, z + dz, w) for X in (x0 + 84, x1 - 84) for dz, w in ((44, 9), (-62, 9), (-62, 43), (0, 38))]), last=1)
        if L == 0:
            part('telo__deckhandles', 'Paint', *[rod([on((x0 + x1) / 2 + d, z, w) for d, w in ((-66, 4), (-60, 42), (60, 42), (66, 4))], 9, 5) for z in (-1960,)])
            part('telo__decklocks', 'Paint', *[turned([(0, 6), (30, 6), (24, 18), (0, 22)], on(x, -2020), up, 8) for x in (x0 + 60, x1 - 60)])
    # the fan's two gratings beside them, the fillers for fuel and water
    for k, _ in s.BOTH:
        q = [P.uv(on(k * x, z)) for x, z in ((640, -1340), (1040, -1340), (1040, -2020), (640, -2020))]
        mid = sum(q) / 4
        part('telo__gridframes', 'Paint', P.solid(mid + (a_(q) - mid) * (1.07, 1.045), -4, 16, [q]), last=1)
        part('telo__grids', 'Paint', P.solid(q, -3, 5), last=2)
        if L == 0:
            part('telo__slats', 'Paint', *[hull_of([on(k * x, z + d, w) for x in (642, 1038) for d, w in ((-26, 1), (-20, 1), (14, 15), (20, 15))]) for z in np.linspace(-1376, -1984, 13)])
            part('telo__gridbolts', 'Paint', *[stud(s, on(k * x, z, 15), up, 10, 6) for x in (626, 1054) for z in (-1360, -1680, -2000)])
    part('telo__fillers', 'Paint', turned([(0, -4), (92, -4), (92, 16), (78, 26), (0, 30)], on(-300, -2230), up, 20), turned([(0, -4), (70, -4), (70, 14), (58, 24), (0, 27)], on(330, -2230), up, 18), last=1)
    if L == 0:
        part('telo__fillerbars', 'Paint', hull_of([on(-300 + a * 56, -2230 + b * 11, w) for a in (-1, 1) for b in (-1, 1) for w in (26, 44)]), hull_of([on(330 + a * 42, -2230 + b * 9, w) for a in (-1, 1) for b in (-1, 1) for w in (22, 38)]))
        part('telo__padbolts', 'Paint', *bolts)
        # handles at the edge of the deck, eyes to lift it
        part('telo__deckhandles', 'Paint', *[rod([on(k * 1112, z + d, w) for d, w in ((-84, -4), (-78, 48), (78, 48), (84, -4))], 10, 5) for k, _ in s.BOTH for z in (-1080, -2270)])
        part('telo__deckeyes', 'Paint', *[rod([on(k * 700, z + d, w) for d, w in ((-30, -4), (-28, 26), (0, 42), (28, 26), (30, -4))], 9, 5) for k, _ in s.BOTH for z in (-1190, -2300)])
    # a low box behind the turret, under its bin
    part('telo__humps', 'Paint', hull_of([on(110 + a * w, -1210 + b * d, h) for a in (-1, 1) for b in (-1, 1) for w, d, h in ((292, 84, -4), (240, 58, 46))]), last=2)


def rear(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    R, T = s.REAR, s.TAIL - 24
    back = (0, 0, -1)
    if L < 2:
        part('telo__rearbolts', 'Paint', *[nut(s, (x, y, T), back, 21, 17) for x, y in CONES])
    # ---- the lower plate: a shelf across it, two ribs, the coupling between them
    part('telo__shelf', 'Paint', box(-860, 860, 838, 850, R - 96, R + 6), last=2)
    part('telo__shelf', 'Paint', box(-860, 860, 484, 496, R - 60, R + 80), *[solid([(R + 60, 500), (R - 30, 500), (R - 92, 560), (R - 92, 838), (R + 6, 838)], x - 6, x + 6, 'side') for x in (-410, 410)], last=1)
    y = 612
    part('Cylinder05__hitch', 'Paint', *[solid([(-404, R + 4), (404, R + 4), (404, R - 62), (120, R - 140), (74, R - 184), (-74, R - 184), (-120, R - 140), (-404, R - 62)], y + e * 46 - 9, y + e * 46 + 9, 'flat') for e in (-1, 1)], *[box(a * 236 - 7, a * 236 + 7, y - 38, y + 38, R - 78, R + 4) for a in (-1, 1)], last=2)
    if L < 2:
        part('Cylinder05__hitchpin', 'Steel', rod([(0, y - 72, R - 140), (0, y + 82, R - 140)], 19, 12), rod([(0, y + 78, R - 140), (0, y + 96, R - 128), (30, y + 98, R - 104), (56, y + 88, R - 100)], 8, 6))
    if L == 0:
        part('Cylinder05__hitchbolts', 'Paint', *[nut(s, (a * x_, y + 55, R - z_), (0, 1, 0), 14, 12) for a in (-1, 1) for x_, z_ in ((340, 34), (150, 70))])
        part('Cylinder05__chain', 'Steel', rod([(56, y + 88, R - 100), (96, y + 30, R - 60), (120, y + 20, R - 34), (140, y + 60, R - 18)], 5, 5))
        part('telo__lowbolts', 'Paint', *[stud(s, (k * x, y_, R), back, 14, 11) for k, _ in s.BOTH for x, y_ in ((480, 580), (480, 780), (660, 780), (820, 780), (300, 780), (300, 560))])
    # ---- the F2: smoke candles in an armoured box beside the rope, open below (soon afterwards launchers on the turret took their place)
    if kind == 'f2':
        x0, x1, y0, y1 = -886, -326, 1388, 1598
        part('telo__smokebox', 'Paint', hull_of([(x, y_, z) for x in (x0, x1) for y_ in (y0, y1) for z in (T + 2, T - 24)]
                                                + [(x, y_, T - 150) for x in (x0 + 26, x1 - 26) for y_ in (y0, y1 - 30)]))
        part('telo__smokedark', 'Dark', box(x0 + 40, x1 - 40, y0 - 2, y0 + 4, T - 136, T - 10), last=0)
        if L == 0:
            part('telo__smokes', 'Steel', *[turned([(0, y0 - 16), (44, y0 - 16), (44, y0 + 6), (0, y0 + 6)], (x, 0, T - 74), (0, 1, 0), 10) for x in np.linspace(x0 + 92, x1 - 92, 5)])
            part('telo__smokebolts', 'Paint', *[nut(s, (x, y_, T - 24), back, 13, 10) for x in (x0 + 12, x1 - 12) for y_ in (y0 + 40, y1 - 40)])
            part('telo__smokehinges', 'Paint', *[rod([(x - 34, y1 + 4, T - 20), (x + 34, y1 + 4, T - 20)], 11, 7) for x in (x0 + 130, x1 - 130)])
    # ---- the engine's silencer, on two brackets with straps
    c = (0, 1062, -2640)
    r = 172
    part('Mesh03__muffler', 'Muffler', turned([(0, -432), (70, -428), (120, -414), (156, -390), (r + 4, -364), (r, -350), (r, 810), (r + 4, 824), (156, 850), (120, 874), (70, 888), (0, 892)] if L < 2 else [(0, -414), (r, -372), (r, 832), (0, 876)], c, (1, 0, 0), 22))
    x, y, z = PIPE
    pipe = [(0, 1140), (54, 1140), (54, y - 6), (48, y - 6), (48, y - 60), (0, y - 60)]
    part('Mesh03__pipes', 'Muffler', turned(pipe if L == 0 else [(0, 1140), (54, 1140), (54, y - 6), (0, y - 6)], (x, 0, z), (0, 1, 0), 14), last=2)
    if L == 0:
        part('Mesh03__piperings', 'Muffler', turned([(54, 1226), (66, 1226), (66, 1240), (54, 1240)], (x, 0, z), (0, 1, 0), 14))
        part('Mesh03__pipemouths', 'Dark', turned([(0, y - 62), (48, y - 62), (48, y - 57), (0, y - 57)], (x, 0, z), (0, 1, 0), 12))
    part('Mesh03__straps', 'Paint', *[turned([(0, x_ - 20), (r + 5, x_ - 20), (r + 5, x_ + 20), (0, x_ + 20)], c, (1, 0, 0), 22) for x_ in (-250, 640)], last=1)
    part('Mesh03__brackets', 'Paint', *[hull_of([(x_ + a * 30, y_, z_) for a in (-1, 1) for y_, z_ in ((850, R - 4), (850, R - 300), (900, R - 330), (1000, R - 40), (1000, R - 4))]) for x_ in (-250, 640)], last=1)
    # the smaller one of the motor that turns the turret
    y0, y1, z0, z1 = 910, 1172, R - 252, R - 22
    q = lambda e: rnd([(z0 - e, y0 - e), (z1 + e, y0 - e), (z1 + e, y1 + e), (z0 - e, y1 + e)], 72, lod(4, 2, 1, 0))       # noqa: E731
    rnd = s.c.rounded
    part('Line04__tank', 'Paint', solid(q(0), -782, -444, 'side'))
    part('Line04__tankends', 'Paint', solid(q(6), -790, -778, 'side'), solid(q(6), -448, -436, 'side'), last=1)
    part('Line04__tankpipe', 'Paint', turned([(0, -872), (62, -872), (62, -806), (34, -800), (34, -780), (0, -780)], (0, 1010, (z0 + z1) / 2), (1, 0, 0), 14), rod([(-520, 930, z0 + 60), (-500, 880, z0 + 40), (-492, 846, z0 + 24)], 21, 8), last=1)
    if L < 2:
        part('Line04__straps', 'Paint', *[solid(q(5), x_ - 17, x_ + 17, 'side') for x_ in (-690, -540)], *[hull_of([(x_ + a * 17, y_, z_) for a in (-1, 1) for y_, z_ in ((1170, z1 - 4), (1170, z1 + 12), (1236, z1 + 16), (1236, z1))]) for x_ in (-690, -540)])
    # ---- the towing rope, hung up in loops on four hooks
    if kind != 'skirts':
        n = lod(24, 12, 6, 5)
        loop = lambda dx, dy_, dz, w, h: [(600 + dx + w * np.cos(t), 1448 + dy_ + h * np.sin(t) - 40 * np.cos(t) ** 2, T + dz - 6 * np.sin(2 * t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]       # noqa: E731
        ring = lambda P, r, m: 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (s.f(r), m, s.c.pts(P))                         # noqa: E731
        part('telo__cable', 'Steel', *[ring(loop(*v), 13, lod(6, 4, 4, 4)) for v in ((0, 0, -26, 470, 128), (14, -16, -46, 440, 104), (-20, -34, -62, 476, 92))[:lod(3, 2, 1, 1)]], last=2)
        if L == 0:
            part('telo__cable', 'Steel', rod([(130, 1452, T - 34), (250, 1500, T - 60), (520, 1420, T - 76), (780, 1380, T - 76), (1010, 1452, T - 62)], 13, 7))
            part('telo__cableeyes', 'Steel', *[turned([(24, 0), (36, -13), (48, 0), (36, 13)], (x_, 1452, T - z_), (0, 0, 1), 12) for x_, z_ in ((112, 32), (1034, 60))])
            part('telo__cablehooks', 'Paint', *[t for x_, y_ in ((250, 1560), (950, 1560), (110, 1500), (1080, 1490)) for t in (box(x_ - 20, x_ + 20, y_ - 66, y_ + 30, T - 8, T + 2), rod([(x_, y_ - 26, T - 4), (x_, y_ - 30, T - 74), (x_, y_ - 12, T - 88), (x_, y_ + 14, T - 88)], 11, 6))])
    else:
        part('telo__cablehooks', 'Paint', *[t for x_, y_ in ((250, 1500), (950, 1500)) for t in (box(x_ - 20, x_ + 20, y_ - 66, y_ + 30, T - 8, T + 2), rod([(x_, y_ - 26, T - 4), (x_, y_ - 30, T - 74), (x_, y_ - 12, T - 88), (x_, y_ + 14, T - 88)], 11, 6))], last=0)


def stowage(s, L, part, kind):
    """What lies on the fenders; some of it differs from tank to tank."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    rnd = s.c.rounded
    y, U = s.FENDER + 14, s.UPPER
    clamps = []
    clamp = lambda x, z, h=46: clamps.extend([box(x - 26, x + 26, y - 3, y + 6, z - 14, z + 14), box(x - 26, x + 26, y, y + h, z - 11, z + 11)])      # noqa: E731
    can = lambda x, z, b=y: solid(rnd([(x - 82, b + 4), (x + 82, b + 4), (x + 82, b + 440), (x + 40, b + 468), (x - 82, b + 468)], 34, lod(3, 1, 0, 0)), z - 172, z + 172, 'end')      # noqa: E731

    def cans(name, places):
        part(name + '__cans', 'Paint', *[can(x, z) for x, z in places], last=2)
        part(name + '__cancaps', 'Paint', *[box(x + d - 9, x + d + 9, y + 460, y + 502, z - 95, z + 60) for x, z in places for d in (-46, 0, 46)], *[box(x - 26, x + 26, y + 455, y + 496, z + 92, z + 146) for x, z in places], last=1)
    wheel = [(152, 4), (s.WHEEL - 8, 4), (s.WHEEL, 12), (s.WHEEL, 68), (s.WHEEL - 8, 76), (152, 76)] if L == 0 else [(152, 4), (s.WHEEL, 4), (s.WHEEL, 76), (152, 76)]
    disc = [(0, 10), (156, 10), (156, 74), (144, 74), (134, 48), (84, 40), (78, 66), (0, 70)] if L == 0 else [(0, 10), (156, 10), (150, 72), (134, 46), (80, 60), (0, 68)]

    # ================= right: the aerial's foot on the wall, the rod folded down into its wooden trough
    p = SOCKET
    part('telo__aerialbase', 'Paint', box(U - 4, U + 13, p[1] - 86, p[1] + 60, p[2] - 66, p[2] + 66), hull_of([(x, y_, p[2] + z) for x, y_, z in ((U, p[1] - 60, -40), (U, p[1] - 60, 40), (U, p[1] - 12, -48), (U, p[1] - 12, 48), (p[0] + 40, p[1] - 12, -40), (p[0] + 40, p[1] - 12, 40), (p[0] + 40, p[1] - 28, -40), (p[0] + 40, p[1] - 28, 40))]), last=1)
    foot = [(0, -14), (44, -14), (44, 4), (34, 10), (42, 18), (42, 26), (31, 34), (39, 42), (39, 50), (28, 58), (34, 66), (32, 80), (15, 96), (0, 98)] if L == 0 else [(0, -14), (44, -14), (32, 82), (0, 98)]
    part('Krabice01__aerialfoot', 'Rubber', turned(foot, p, (0.10, 0.42, -0.90), 10), last=1)
    if L == 0:
        part('telo__aerialbolts', 'Paint', *[cone(s, (U + 13, p[1] + a, p[2] + b), (1, 0, 0), 12, 12) for a in (-66, 42) for b in (-48, 48)])
    z0, z1 = 90, -1960
    X, H = 1212.0, (lambda z: p[1] + 2 - 26 * (z0 - z) / (z0 - z1))
    board = lambda a, b, h0, h1: hull_of([(X + x, H(z) + h, z) for z in (z0, z1) for x in (a, b) for h in (h0, h1)])        # noqa: E731
    part('Krabice01__aerial', 'Steel', rod([(p[0] + 8, p[1] + 38, p[2] - 84), (X, H(z0) + 32, z0 - 20), (X, H(-800) + 26, -800), (X, H(z1 + 40) + 26, z1 + 40)], 8, 6), last=1)
    part('Krabice01__trough', 'Wood', board(-32, -20, 8, 60), board(20, 32, 8, 60), board(-32, 32, 0, 11), last=1)
    part('Krabice01__troughfar', 'Wood', board(-32, 32, 0, 60), first=2)
    legs = lod((-60, -700, -1290, -1880), (-60, -1880), (), ())
    part('Krabice01__legs', 'Paint', *[hull_of([(x, y_, z + e * 17) for e in (-1, 1) for x, y_ in ((U - 4, H(z) - 70), (U - 4, H(z) - 3), (X + 34, H(z) - 3), (X + 34, H(z) - 14), (U + 8, H(z) - 70))]) for z in legs])
    if L == 0:
        part('Krabice01__legs', 'Paint', *[box(X + 32, X + 37, H(z) - 12, H(z) + 48, z - 17, z + 17) for z in legs], *[box(X - 36, X + 37, H(z) + 58, H(z) + 63, z - 17, z + 17) for z in legs])
        part('Krabice01__legbolts', 'Steel', *[nut(s, (X + 37, H(z) + 26, z), (1, 0, 0), 9, 8) for z in legs])
    # ---- on the fender: a block of wood and the jack, spade, axe, the extinguisher
    part('Krabice02__block', 'Wood', box(1184, 1398, y + 4, y + 112, 1110, 1330), last=2)
    if L == 0:
        part('Krabice02__jackfeet', 'Paint', *[box(1176, 1406, y + a, y + b, z - 13, z + 13) for z in (1160, 1280) for a, b in ((-2, 5), (112, 117))], *[box(x, x + 6, y, y + 116, z - 13, z + 13) for z in (1160, 1280) for x in (1176, 1400)])
    p = (1370, y + 62, 720)
    part('Krabice02__jack', 'Steel', turned([(0, -300), (42, -300), (42, -262), (30, -258), (30, -236), (58, -230), (58, 100), (62, 120), (34, 130), (34, 238), (46, 242), (46, 262), (0, 264)] if L == 0 else [(0, -300), (38, -300), (58, -230), (60, 120), (34, 130), (34, 262), (0, 262)], p, (0, 0, 1), 14))
    if L == 0:
        part('Krabice02__jack', 'Steel', hull_of([(p[0] + a, p[1] + b, p[2] + c_) for a, b in ((-70, -44), (-30, -44), (-70, 6), (-30, 6)) for c_ in (-292, -246)]), turned([(0, 52), (15, 52), (15, 78), (0, 78)], (p[0], p[1], p[2] + 60), (0, 1, 0), 8))
    part('Krabice02__jackfeet', 'Paint', *[t for z in (p[2] - 150, p[2] + 60) for t in (box(p[0] - 68, p[0] + 68, y - 2, y + 7, z - 18, z + 18), hull_of([(p[0] + a, q, z + e) for a, q in ((-66, y), (66, y), (-60, y + 44), (60, y + 44)) for e in (-14, 14)]))], last=1)
    if L == 0:
        t = np.linspace(-0.35, np.pi + 0.35, 9)
        part('Krabice02__jackstraps', 'Paint', *[s.c.strip([(p[0] + 63 * np.cos(q), p[1] + 63 * np.sin(q), z) for q in t], 26, 4, up=(0, 0, 1)) for z in (p[2] - 150, p[2] + 60)])
    x = 1330
    part('telo__spadehandle', 'Wood', rod([(x, y + 28, -60), (x, y + 28, -800)], 17, 10), last=1)
    part('telo__spadehandle', 'Wood', rod([(x - 48, y + 28, -800), (x + 48, y + 28, -800)], 15, 8), last=0)
    part('telo__spade', 'Steel', solid(rnd([(x - 84, 290), (x - 90, 20), (x - 30, -26), (x + 30, -26), (x + 90, 20), (x + 84, 290), (x, 338)], 26, lod(2, 0, 0, 0)), y + 18, y + 25, 'flat'), last=1)
    part('telo__spade', 'Steel', turned([(0, -90), (24, -90), (20, 90), (0, 90)], (x, y + 28, 10), (0, 0, 1), 10), last=0)
    part('telo__axehandle', 'Wood', rod([(1200, y + 26, 330), (1212, y + 26, 0), (1200, y + 26, -300)], 17, 8), last=1)
    part('telo__axe', 'Steel', solid([(1168, 366), (1222, 370), (1296, 398), (1304, 342), (1296, 284), (1222, 310), (1168, 310)], y + 14, y + 42, 'flat'), last=1)
    for a, z in ((x, -240), (x, -640), (1206, 160), (1204, -200)):
        clamp(a, z)
    big = kind == 'desert'                                                  # (in Africa one large extinguisher, against the heat)
    p, r, h = ((1290, y + 118, -1370), 108, 1.0) if big else ((1240, y + 74, 960), 66, 0.62)
    bottle = [(0, -330), (80, -330), (r, -300), (r, 236), (r * 0.86, 280), (r * 0.5, 300), (30, 306), (30, 346), (0, 346)]
    part('telo__bottle', 'Paint', turned([(a, b * h) for a, b in (bottle if L == 0 else [(0, -330), (r, -300), (r, 240), (30, 310), (0, 346)])], p, (0, 0, -1), 20), last=1)
    if L == 0:
        e = -300 * h
        part('telo__bottletap', 'Steel', turned([(0, 0), (26, 0), (26, 16), (0, 16)], (p[0], p[1] + 26, p[2] + e - 20), (0, 1, 0), 10), rod([(p[0], p[1], p[2] + e - 40), (p[0] + 34, p[1] - 6, p[2] + e - 56), (p[0] + 64, p[1] - 20, p[2] + e - 30)], 9, 6))
        part('telo__bottlestraps', 'Paint', *[t for z in (p[2] - 150 * h, p[2] + 190 * h) for t in (s.c.strip([(p[0] + (r + 4) * np.cos(q), p[1] + (r + 4) * np.sin(q), z) for q in np.linspace(-0.4, np.pi + 0.4, 9)], 30, 4, up=(0, 0, 1)), box(p[0] - r - 8, p[0] + r + 8, y - 2, y + 16, z - 18, z + 18))])
    def case(name, k, b0, b1):
        part(name + '__case', 'Paint', solid([(k * 1172, y + 8), (k * 1400, y + 8), (k * 1400, y + 196), (k * 1172, y + 196)], b0, b1, 'end'), last=2)
        part(name + '__caselid', 'Paint', solid([(k * 1166, y + 194), (k * 1406, y + 194), (k * 1406, y + 214), (k * 1392, y + 228), (k * 1166, y + 228)], b0 - 7, b1 + 7, 'end'), last=1)
        if L == 0:
            part(name + '__caselocks', 'Steel', *[t for z in (b0 + 70, b1 - 70) for t in (box(*sorted((k * 1412, k * 1404)), y + 164, y + 218, z - 17, z + 17),
                                                                                         rod([(k * 1412, y + 180, z - 12), (k * 1418, y + 168, z - 12), (k * 1418, y + 168, z + 12), (k * 1412, y + 180, z + 12)], 4, 5))])
            part(name + '__casehandle', 'Steel', rod([(k * 1290 + a, y + h, (b0 + b1) / 2) for a, h in ((-60, 228), (-56, 250), (56, 250), (60, 228))], 7, 6))

    # ---- behind on the right: two spare wheels in a rack; in Africa cans; in Russia the tarpaulin
    if kind in ('', 'skirts'):
        part('Krabice01__trays', 'Paint', box(1176, 1402, y, y + 9, -2256, -1724), *[solid([(a, y), (a + e * 9, y), (a + e * 9, y + 120), (a, y + 120)], 1176, 1402, 'side') for a, e in ((-1724, 1), (-2256, -1))], box(1394, 1402, y + 4, y + 120, -2256, -1724), last=2)
        for x in (1192, 1296):                           # (the inner one's disc is not seen)
            p = (x, y + 12 + s.WHEEL, -1990)
            part('Krabice01__spare', 'Rubber', turned(wheel, p, (1, 0, 0), 16, lod(18, 15, 10, 8)), last=1)
            part('Krabice01__sparedisc', 'Wheel', turned(disc if x > 1200 else [(0, 6), (156, 6), (156, 20), (0, 20)], p, (1, 0, 0), 16, lod(18, 15, 10, 8)), last=1)
            part('Krabice01__sparefar', 'Rubber', turned([(0, 4), (s.WHEEL, 4), (s.WHEEL, 76), (0, 76)], p, (1, 0, 0), 16, lod(18, 15, 10, 8)), first=2)
        if L == 0:
            part('Krabice01__sparenut', 'Paint', rod([(1180, y + 12 + s.WHEEL, -1990), (1398, y + 12 + s.WHEEL, -1990)], 18, 10), turned([(0, 1366), (74, 1366), (74, 1376), (22, 1380), (22, 1396), (0, 1397)], (0, y + 12 + s.WHEEL, -1990), (1, 0, 0), 12))
    elif kind == 'f2':                                                     # (here the wheels are on the left: this one has its tool case behind)
        case('Krabice01', 1, -2330, -1790)
    elif kind == 'desert':
        cans('Krabice01', [(1262, -1960), (1262, -2330)])
        part('Krabice01__straps', 'Steel', *[t for z in (-1960, -2330) for t in (box(1172, 1352, y + 236, y + 252, z - 178, z + 178),)], last=1)
    else:
        part('Krabice01__log', 'Canvas', rod([(1236, y + 78, -1720), (1236, y + 78, -2400)], 76, lod(16, 9, 5, 4)), rod([(1370, y + 58, -1790), (1370, y + 58, -2360)], 56, lod(14, 8, 5, 4)), last=2)
        part('Krabice01__straps', 'Dark', *[s.c.strip([(1154, y + 2, z), (1156, y + 100, z), (1190, y + 150, z), (1262, y + 157, z), (1320, y + 128, z), (1392, y + 114, z), (1430, y + 70, z), (1430, y + 2, z)], 26, 5, up=(0, 0, 1)) for z in (-1860, -2230)], last=0)

    # ================= left: a small box on the slanting wall, the cover beside it, then the tray with cans and tools
    q = [(-1048, 1660), (-1048, 1348), (-1274, 1348), (-1274, 1660)]
    part('telo__boxes', 'Paint', solid(q, 890, 1200, 'end'), last=2)
    part('telo__boxes', 'Paint', solid([(-1040, 1348), (-1284, 1348), (-1284, 1334), (-1040, 1334)], 882, 1208, 'end'), solid([(-1040, 1658), (-1284, 1658), (-1284, 1640), (-1290, 1640), (-1290, 1674), (-1040, 1674)], 882, 1208, 'end'), last=1)
    if L == 0:
        part('telo__boxstraps', 'Dark', s.c.strip([(-1100, 1678, 1045), (-1284, 1680, 1045), (-1296, 1670, 1045), (-1280, 1600, 1045), (-1279, 1360, 1045)], 30, 5, up=(0, 0, 1)))
        part('telo__boxstraps', 'Steel', box(-1290, -1278, 1470, 1512, 1022, 1068))
    part('telo__collarbox', 'Paint', turned([(0, 1462), (116, 1462), (116, 1636), (104, 1650), (0, 1654)], (-U + 4, 0, 752), (0, 1, 0), 20), last=1)
    ta, tb = 440, -650
    wall = [(-U + 6, y), (-1428, y), (-1428, y + 162), (-U + 6, y + 440)]
    part('Krabice03__trays', 'Paint', *[solid(wall, z - 5, z + 5, 'end') for z in (ta, tb)], box(-1428, -1418, y, y + 162, tb, ta), box(-1428, -U, y - 1, y + 7, tb, ta), last=2)
    if L == 0:
        part('Krabice03__traybolts', 'Paint', *[stud(s, (-1428, y + h, z), (-1, 0, 0), 10, 7) for h in (24, 140) for z in (ta - 26, tb + 26)], *[nut(s, (-U - 20, y + 404, z + e * 5), (0, 0, e), 14, 11) for z, e in ((ta, 1), (tb, 1))],
             *[solid([(-U + 4, y + 420), (-U - 40, y + 420), (-U - 40, y + 392), (-U + 4, y + 330)], z - e - 6, z - e + 6, 'end') for z, e in ((ta, 0), (tb, 0))])
    if kind == 'f2':                                                        # two spare wheels side by side in it
        for z in (132, -356):
            p = (-1330, y + 12 + s.WHEEL, z)
            part('Krabice03__spare', 'Rubber', turned(wheel, p, (-1, 0, 0), 16, lod(18, 15, 10, 8)), last=1)
            part('Krabice03__sparedisc', 'Wheel', turned(disc, p, (-1, 0, 0), 16, lod(18, 15, 10, 8)), last=1)
            part('Krabice03__sparefar', 'Rubber', turned([(0, 4), (s.WHEEL, 4), (s.WHEEL, 76), (0, 76)], p, (-1, 0, 0), 16, lod(18, 15, 10, 8)), first=2)
            if L == 0:
                part('Krabice03__sparenut', 'Paint', rod([(-U + 4, p[1], z), (-1400, p[1], z)], 18, 8), turned([(0, 1398), (52, 1398), (52, 1406), (22, 1410), (22, 1424), (0, 1425)], (0, p[1], z), (-1, 0, 0), 10))
    else:
        cans('Krabice03', [(-1242, 246), (-1242, -118)] if big else [(-1242, 246)])
        part('Krabice03__straps', 'Dark', *[s.c.strip([(-1152, y + 330, z), (-1158, y + 474, z), (-1240, y + 480, z), (-1332, y + 440, z), (-1336, y + 100, z)], 28, 4, up=(0, 0, 1)) for z in ((210, -154) if big else (210,))], last=0)
        b0, b1 = -626, (-320 if big else -20)
        case('Krabice03', -1, b0, b1)
    # hammer and shackles ahead of it, the wire cutters; behind, the crowbar at the edge, the rods that clean the gun
    part('telo__hammer', 'Wood', rod([(-1392, y + 30, 1120), (-1392, y + 30, 640)], 16, 8), last=1)
    part('telo__hammerhead', 'Steel', box(-1444 + 14, -1330, y + 6, y + 58, 560, 620), last=1)
    for z in (1060, 720):
        clamp(-1392, z)
    p = (-1130, y + 30, 1740)
    if L < 2:
        part('telo__shackles', 'Dark', *[turned([(48, h - 13), (74, h - 13), (74, h + 13), (48, h + 13)], p, (0, 1, 0), 11) for h in (0, 34)], *[rod([(p[0] + 62, p[1] + h, p[2] - 6), (p[0] + 190, p[1] + h, p[2] - 20)], 13, 6) for h in (0, 34)])
        part('telo__shackles', 'Paint', turned([(0, -34), (20, -34), (20, 70), (0, 72)], p, (0, 1, 0), 8))
    part('telo__cutters', 'Wood', rod([(-1230, y + 24, 1500), (-1262, y + 24, 1180), (-1300, y + 24, 900)], 15, lod(8, 5, 4, 4)), rod([(-1322, y + 24, 1500), (-1306, y + 24, 1180), (-1340, y + 24, 900)], 15, lod(8, 5, 4, 4)), last=1)
    part('telo__cutterhead', 'Steel', solid([(-1246, 1500), (-1306, 1500), (-1300, 1580), (-1318, 1670), (-1290, 1700), (-1276, 1620), (-1262, 1700), (-1234, 1670), (-1252, 1580)], y + 12, y + 36, 'flat'), last=1)
    if L == 0:
        part('telo__cutterhead', 'Steel', turned([(0, 34), (22, 34), (20, 44), (0, 46)], (-1276, y, 1550), (0, 1, 0), 10))
    part('telo__crowbar', 'Steel', rod([(-1404, y + 24, -900), (-1404, y + 24, -2100), (-1404, y + 30, -2170), (-1404, y + 52, -2226)], 14, lod(8, 5, 4, 4)), last=1)
    for z in (-1040, -1960):
        clamp(-1404, z, 42)
    tubes = [(1186 + 40 * (i % 2) + 6 * (i // 2), 1638 - 38 * (i // 2)) for i in range(6)]
    if L < 2:
        part('telo__rods', 'Wood', *[turned([(0, -1120), (14, -1120), (17, -1146), (21, -1150), (21, -2380), (0, -2380)] if L == 0 else [(0, -1120), (20, -1130), (20, -2380), (0, -2380)], (-x, h, 0), (0, 0, 1), lod(6, 5, 4, 4)) for x, h in tubes])
        part('telo__rodstraps', 'Paint', *[solid([(-U + 4, 1676), (-1262, 1676), (-1272, 1660), (-1272, 1536), (-1262, 1530), (-U + 4, 1530)], z - 12, z + 12, 'end') for z in (-1380, -2280)] if L else
             [s.c.strip([(-U, 1672, z), (-1240, 1672, z), (-1262, 1650, z), (-1272, 1546, z), (-1240, 1532, z), (-U - 6, 1532, z)], 26, 5, up=(0, 0, 1)) for z in (-1380, -2280)])
    else:
        part('telo__rods', 'Wood', box(-1262, -1160, 1540, 1660, -2380, -1130), last=2)
    part('telo__clamps', 'Paint', *clamps, last=0)


def turret(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    rnd = s.c.rounded
    G, C = s.GUN, s.CORNER
    top, low = s.ROOF, s.LOW
    late = kind == 'skirts'
    part('vez__walls', 'Paint', hull_of([q for p in C.values() for q in (p, s.mirrored(p))]))
    part('vez__ring', 'Paint', turned([(0, -10), (846, -10), (846, 20), (0, 20)], (0, s.DECK, s.AXIS), (0, 1, 0), 40), last=1)
    if L == 0:                                                              # the seams, as thick as they are on the real one
        for k, _ in s.BOTH:
            q = [a_(C[n]) * (k, 1, 1) for n in ('front low', 'front mid', 'front top', 'side low', 'back low', 'back top')]
            part('vez__welds', 'Paint', rod([q[0], q[1], q[2]], 9, 5), rod([q[1], q[3]], 9, 5), rod([q[4], q[5]], 9, 5))
    x0, z0 = s.CUPOLA
    part('vez__bulge', 'Paint', turned([(0, -330), (340, -330), (362, -290), (362, 0), (0, 0)], (x0, top, z0), (0, 1, 0), 34))

    # ---- between wall and mantlet: the housings of the trunnions
    V, U_ = G[1] - 1820, G[2] - 1099                                        # (this mantlet is the Panzer III's, narrower: its measures are given from that one's trunnions)
    n = lod(12, 8, 6, 5)
    bend = [(np.cos(t), np.sin(t)) for t in np.linspace(-np.pi / 2, np.pi / 2, n)]
    for k, _ in s.BOTH:
        rings = ((360, 1.0), (468, 1.0), (482, 0.97), (562, 0.50), (570, 0.42)) if L < 2 else ((360, 1.0), (475, 1.0), (568, 0.46))
        part('vez__cheeks', 'Paint', hull_of([(k * x, G[1] - 6 + 200 * q * b, 1082 + U_ + 156 * q * a) for x, q in rings for a, b in bend] + [(k * 360, G[1] - 6 + e * 200, 980 + U_) for e in (-1, 1)]))
    # ---- the mantlet: a bent plate with what is bolted to it
    S = 'Celo_veze01'
    inner = a_([(1166, 2047), (1219, 1980), (1262, 1830), (1246, 1722), (1230, 1614)], float) + (U_, V)
    outer = a_([(1216, 2053), (1274, 1978), (1315, 1832), (1299, 1716), (1282, 1610)], float) + (U_, V)
    n = lod(12, 8, 5, 3)
    I, O = s.c.spline(inner, n), s.c.spline(outer, n)
    X = s.SHIELD
    part(S + '__shield', 'Paint', solid([*I, *O[::-1]], -X, X, 'side'))
    # the inner mantlet behind it: it fills the room between the trunnions' housings, from inside the turret to the shield, and turns with the gun, so nothing opens at any elevation
    iz = lambda y: np.interp(y, I[::-1, 1], I[::-1, 0])                     # noqa: E731
    oz = lambda y: np.interp(y, O[::-1, 1], O[::-1, 0])                     # noqa: E731
    ys = np.linspace(1650, 1994, lod(5, 4, 3, 3)) + V
    part(S + '__inner', 'Paint', solid([(iz(y) + 20, y) for y in ys] + [(z + U_, y + V) for z, y in ((1070, 1994), (1040, 1960), (1040, 1680), (1070, 1650))], 60 - X, X - 60, 'side'))
    # the housing round the recoil gear: wide below, its lower edges cut; a plate before it with four bolts
    six = lambda w, h, g, e: [(-w + e, h), (w - e, h), (w, h - e), (w, -40), (w - g, -h), (-w + g, -h), (-w, -40), (-w, h - e)]        # noqa: E731
    part(S + '__housing', 'Paint', hull_of([(x, G[1] + 4 + y, z) for w, h, g, z in ((290, 132, 118, 880), (290, 132, 118, 1318)) for x, y in six(w, h, g, 26)]))
    part(S + '__plate', 'Paint', solid([(x, G[1] + 4 + y) for x, y in six(300, 140, 122, 34)], 1312, 1350, 'end'), last=2)
    if L == 0:
        part(S + '__platebolts', 'Paint', *[cone(s, (a * x, G[1] + 4 + y, 1350), (0, 0, 1), 21, 24) for a in (-1, 1) for x, y in ((246, 92), (238, -58))])
        part(S + '__welds', 'Paint', *[rod([(k * 292, G[1] + 4 + y, oz(G[1] + y) + 3) for y in (108, 30, -40)], 8, 5) for k, _ in s.BOTH])
    x, y = 366, 2044
    part(S + '__mgboss', 'Paint', turned([(0, 880), (62, 880), (60, 960), (50, 982), (36, 990), (24, 990), (22, 974), (0, 974)], (x, y, 0), (0, 0, 1), 18), last=1)
    part(S + '__mgs', 'Steel', turned([(0, 960), (19, 960), (19, 1176), (14, 1182), (14, 1214), (20, 1220), (20, 1246), (9, 1246), (9, 1232), (0, 1232)], (x, y, 0), (0, 0, 1), 14), last=1)
    part(S + '__sight', 'Dark', turned([(0, -4), (17, -4), (17, 2), (0, 2)], (-372, 2040, oz(2040) + 1), (0, 0.05, 1), 12), last=1)
    if L == 0:
        part(S + '__sightrim', 'Paint', turned([(17, -4), (30, -4), (28, 9), (17, 9)], (-372, 2040, oz(2040) + 1), (0, 0.05, 1), 14))
    # ---- the gun: the sleeve of the recoil gear, the barrel, the muzzle brake
    r, e0 = 113, 1842
    sleeve = [(0, 1346), (r + 12, 1346), (r + 11, 1358), (r + 3, 1366), (r, 1380), (r, e0 - 10), (r - 9, e0), (86, e0), (82, e0 - 30), (0, e0 - 30)]
    part(S + '__sleeve', 'Paint', turned(sleeve if L == 0 else [(0, lod(0, 1346, 1346, 1310)), (r + 10, lod(0, 1346, 1346, 1310)), (r, 1390), (r + 3, e0), (0, e0)], (0, G[1], 0), (0, 0, 1), 28))
    B = 'BARREL02_00'
    m = s.LONG[kind]
    o = (G[0], G[1], 0)
    ahead = (0, 0, 1)
    if kind in ('desert', 'f2'):                                            # the first ones had a brake like a ball, with one opening on either side
        b = m - 268
        bulb = [(0, b), (66, b), (68, b + 26), (74, b + 32), (92, b + 78), (106, b + 134), (107, b + 176), (98, b + 222), (78, b + 252), (62, m), (41, m), (41, m - 40), (0, m - 40)]
        body = turned(bulb if L < 2 else [(0, b), (66, b), (104, b + 134), (104, b + 180), (60, m), (0, m)], o, ahead, 26)
        if L < 2:
            body += ' | cut(%s)' % hull_of([(x, G[1] + a * y, z) for x in (-200, 200) for a in (-1, 1) for y, z in ((44, b + 92), (58, b + 112), (58, b + 170), (44, b + 196))])
        part(B + '__brake', 'Paint', body, last=2)
        part(B + '__bore', 'Dark', turned([(0, m - 46), (41, m - 46), (41, m - 38), (0, m - 38)], o, ahead, 14), last=1)
        collar = b
    else:                                                                   # then one with two openings, between them a disc
        b = m - 430
        full = [(0, b), (67, b), (67, b + 96), (72, b + 104), (86, b + 170), (112, b + 188), (112, b + 224), (96, b + 236), (86, b + 246), (86, m - 128), (112, m - 112), (112, m - 62), (76, m), (44, m), (44, m - 30), (0, m - 30)]
        body = turned(full if L < 2 else [(0, b), (67, b), (70, b + 110), (112, b + 190), (90, b + 236), (90, m - 130), (112, m - 110), (110, m - 60), (74, m), (0, m)], o, ahead, 24)
        if L < 2:
            for za, zb, w in ((b + 122, b + 180, 46), (b + 240, m - 122, 56)):
                body += ' | cut(%s)' % hull_of([(x, G[1] + a * y, z) for x in (-200, 200) for a in (-1, 1) for y, z in ((w - 12, za), (w, za + 12), (w, zb - 6), (w - 6, zb))])
        part(B + '__brake', 'Paint', body)
        part(B + '__bore', 'Dark', turned([(0, m - 36), (44, m - 36), (44, m - 28), (0, m - 28)], o, ahead, 14), last=1)
        collar = b
    part(B + '__brakebore', 'Dark', turned([(0, collar + 60), (40, collar + 60), (40, m - 34), (0, m - 34)], o, ahead, 14), last=1)        # (the way of the shell, seen through the openings)
    P = [(0, 1340), (74, 1340), (74, e0 + 60), (68, e0 + 72), (57, m - 700), (55, collar - 44), (63, collar - 40), (63, collar + 4), (0, collar + 4)]
    part(B + '__tube', 'Paint', turned(P if L < 2 else [(0, 1340), (73, 1340), (55, collar + 4), (0, collar + 4)], o, ahead, 24))

    # ---- the two visors in the front, each under a thick cap that swings up
    A = s.turret_plate('brow')
    way = A.at(0, 0, 1) - A.at(0, 0, 0)
    for k, _ in s.BOTH:
        m_ = A.on(x=k * 620, y=2058)
        c = A.uv(m_)
        part('vez__gunport', 'Paint', A.solid(rnd([c + d for d in ((-56, -74), (56, -74), (56, 74), (-56, 74))], 18, lod(2, 1, 0, 0)), -4, 9), last=1)
        cap = [(a * w, b_ * h + dh, d) for a in (-1, 1) for b_ in (-1, 1) for w, h, dh, d in ((58, 78, 0, 9), (58, 78, 0, 30), (26, 34, 6, 66))]
        part('vez__browcaps', 'Paint', hull_of([A.at(c[0] + u, c[1] + v, w) for u, v, w in cap]), last=2)
        if L == 0:
            part('vez__caparms', 'Paint', rod([A.at(c[0] - k * 78 * np.sign((A.at(1, 0) - A.at(0, 0))[0]), c[1] + v, w) for v, w in ((40, 4), (66, 24), (84, 30))], 11, 6), turned([(0, -4), (17, -4), (17, 12), (0, 15)], A.on(x=k * 540, y=2100), way, 10))

    # ---- the walls
    for k, _ in s.BOTH:
        T = s.turret_plate('door', k)
        out = T.at(0, 0, 1) - T.at(0, 0, 0)
        za, zb = (lambda y: -240 + (y - 1860) * 0.150), (lambda y: -780 + (y - 1860) * 0.075)          # the hinges' axes; the leaves meet in the middle
        zm = lambda y: (za(y) + zb(y)) / 2                                  # noqa: E731
        y0, y1 = 1862, 2262
        corner = lambda z, y: T.uv(T.on(z=z, y=y))                          # noqa: E731,B023
        leaves = []
        for a, b in ((za, lambda y: zm(y) + 4), (lambda y: zm(y) - 4, zb)):
            q = [corner(f(y), y) for f, y in ((a, y0), (b, y0), (b, y1), (a, y1))]
            r_ = (55, 5, 5, 55) if a is za else (5, 55, 55, 5)
            leaves.append(T.solid(rnd(q, r_, lod(4, 2, 0, 0)), -4, 15))
        F = ('vez', 'vez') if k > 0 else ('Mesh01', 'Mesh04')
        part(F[0] + '__door', 'Paint', leaves[0], last=2)
        part(F[1] + '__door', 'Paint', leaves[1], last=2)
        n = lod(3, 1, 0, 0)
        m_ = T.on(z=za(2062) - 132, y=2062)
        part(F[0] + '__flap', 'Paint', raised(s, T, m_, 178, 132, 24, (11, 58), 12, n), last=1)
        part(F[0] + '__slit', 'Dark', T.solid(s.rect(T, m_ - (0, 8, 0), 116, 11), 56, 60), last=0)
        p = T.on(z=zb(2070) + 122, y=2070)
        part(F[1] + '__port', 'Paint', raised(s, T, p, 98, 146, 26, (11, 40), 11, n), last=1)
        if L == 0:
            part(F[1] + '__portpin', 'Paint', rod([T.on(z=p[2] + e, y=2136) + out * 26 for e in (-44, 44)], 12, 8))
            part(F[0] + '__flapball', 'Paint', 'sphere(27,segs=14) | move%s' % s.pt(m_ + (T.on(z=m_[2] - 96, y=2062) - T.on(z=m_[2], y=2062)) + out * 16))
            part(F[0] + '__cones', 'Paint', *[cone(s, T.on(z=z, y=y) + out * 15, out, 15, 15) for z, y in ((za(2204) - 116, 2204), (za(1920) - 126, 1920))])
            part(F[1] + '__cones', 'Paint', cone(s, T.on(z=zb(1920) + 126, y=1920) + out * 15, out, 15, 15))
            part(F[1] + '__seam', 'Paint', T.solid([corner(zm(y) + d, y) for d, y in ((-9, y0 + 6), (9, y0 + 6), (9, y1 - 6), (-9, y1 - 6))], 12, 22))
            part(F[1] + '__catch', 'Paint', T.solid(s.rect(T, T.on(z=zm(1886), y=1886), 52, 40, 8, 1), 12, 30), rod([T.on(z=zm(1886), y=y) + out * 33 for y in (1856, 1918)], 9, 8))
        # the hinges: a tube along each edge, its knuckles by turns the wall's and the door's, the door's three with a strap to it
        ends = 1870, 1900, 1962, 2030, 2094, 2162, 2224, 2250
        for edge, e, frame in ((za, -1, F[0]), (zb, 1, F[1])):
            at = lambda y, d=17: T.on(z=edge(y), y=y) + out * d             # noqa: E731,B023
            if L == 0:
                part('vez__hinges', 'Paint', *[rod([at(ends[i] + 1.5), at(ends[i + 1] - 1.5)], 21, 8) for i in (0, 2, 4, 6)])
                part(frame + '__knuckles', 'Paint', *[rod([at(ends[i], 18), at(ends[i + 1], 18)], 24, 8) for i in (1, 3, 5)])
                part(frame + '__straps', 'Paint', *[hull_of([T.on(z=edge(y) + e * d, y=y + g * w) + out * h for y in ((ends[i] + ends[i + 1]) / 2,) for d, w, h in ((0, 32, 13), (0, 32, 40), (52, 32, 13), (56, 32, 28), (72, 23, 13), (72, 23, 22)) for g in (-1, 1)]) for i in (1, 3, 5)])
            else:
                part('vez__hinges', 'Paint', rod([at(ends[0]), at(ends[-1])], 20, 8), last=1)
        if L < 2:                                                           # the rain channel over the door, the stop that holds the open leaf
            part('vez__gutter', 'Paint', hull_of([T.on(z=z, y=y) + out * w for z, y in ((za(2290) + 34, 2282), (zb(2290) - 30, 2282)) for y, w in ((y, -3), (y + 14, -3), (y, 24), (y + 26, 28), (y + 26, 22))]))
        if L == 0:
            dz = za(1840) - 204
            f = lambda z, y, w: T.on(z=min(z + dz, s.WIDE - 4), y=y + 196) + out * w          # noqa: E731,B023
            part('vez__doorstop', 'Paint', hull_of([f(z, y, w) for z, y, w in ((205, 1652, -3), (292, 1652, -3), (205, 1604, -3), (292, 1604, -3), (232, 1642, 60), (276, 1642, 60), (232, 1614, 60), (276, 1614, 60))]), rod([f(238, 1572, 60), f(240, 1668, 60)], 17, 10))
        A = s.turret_plate('front', k)                                      # ahead of the door: on the earlier ones a vision port, then three launchers for smoke; a hook to lift the turret
        way = A.at(0, 0, 1) - A.at(0, 0, 0)
        if kind in ('', 'desert', 'f2'):
            m_ = A.on(z=262, y=2030)
            part('vez__visor', 'Paint', raised(s, A, m_, 348, 176, 34, (11, 38), 12, lod(3, 1, 0, 0)), last=2)
            part('vez__visorslit', 'Dark', A.solid(s.rect(A, m_, 136, 10), 36, 40), last=0)
            if L == 0:
                part('vez__visorbolts', 'Paint', *[cone(s, A.on(z=z, y=y), way, 18, 16) for z in (202, 322) for y in (2146, 1914)])
        if kind == 'winter':
            c = A.on(z=300, y=2110)
            part('vez__smokebar', 'Paint', hull_of([A.on(z=c[2] + e * 150, y=c[1] + d) + way * w for e in (-1, 1) for d, w in ((-16, -3), (16, -3), (-16, 52), (16, 52))]), last=1)
            for i in range(3):
                o_ = A.on(z=c[2] + (i - 1) * 118, y=c[1]) + way * 98
                to = a_((k * (0.30 + 0.16 * i), 0.64, 0.72))
                part('vez__smoke', 'Paint', turned([(0, -112), (50, -112), (50, 78), (43, 78), (43, 40), (0, 40)] if L == 0 else [(0, -112), (50, -112), (50, 78), (0, 78)], o_, to, 14), last=2)
                if L == 0:
                    part('vez__smokecaps', 'Dark', turned([(0, 36), (43, 36), (43, 44), (0, 44)], o_, to, 12))
                    part('vez__smokebands', 'Paint', turned([(50, -30), (57, -30), (57, 2), (50, 2)], o_, to, 14), hull_of([o_ + way * w + a_((0, d, e * 17)) for w in (-60, -40) for d in (-14, 14) for e in (-1, 1)]))
        if L < 2:
            m_ = A.on(z=560, y=2196)
            q = A.uv(m_)
            part('vez__lugs', 'Paint', A.solid(rnd([q + d for d in ((-66, -24), (66, -24), (28, 34), (-28, 34))], 24, lod(3, 1, 0, 0)), -3, 15))
        if L == 0:
            part('vez__visorbolts', 'Paint', *[nut(s, A.at(*(q + (d, -8)), 14), way, 16, 13) for d in (-40, 40)])
            part('vez__lughooks', 'Paint', rod([A.at(*(q + d), w) for d, w in (((0, 8), 6), ((0, 20), 38), ((0, 46), 50), ((0, 72), 40), ((0, 80), 18))], 12, 8))
        Q = s.turret_plate('back', k)                                       # a pistol port in the rear wall
        way = Q.at(0, 0, 1) - Q.at(0, 0, 0)
        o_ = Q.on(x=k * 592, y=2018)
        part('vez__pistol', 'Paint', turned([(0, -6), (84, -6), (84, 6), (72, 20), (24, 50), (20, 62), (0, 74)], o_, way, 18), last=2)
        if L == 0:
            part('vez__pistolnut', 'Paint', cone(s, Q.on(x=k * 610, y=1912), way, 15, 18))
        part('vez__rails', 'Paint', rod([a_((k * x, y, z)) for x, y, z in ((640, top - 6, -600), (640, top + 46, -594), (646, top + 56, -574), (672, top + 56, -330), (676, top + 46, -312), (676, top - 6, -306))], 12, lod(8, 5, 4, 4)), last=1)

    # ---- the roof: the ventilator under its cover, a port for signals, the vane to sight along
    x, z = 300, 180
    y, tilt = s.roof_y(z), (0, 1, 0.1453)
    P = [(0, -14), (134, -14), (134, 9), (104, 14), (104, 36), (152, 40), (140, 60), (0, 63)] if L == 0 else [(0, -14), (106, -14), (106, 34), (152, 38), (142, 60), (0, 62)]
    part('Box19__port', 'Paint', turned(P, (x, y, z), tilt, 22), last=2)
    if L == 0:
        part('Box19__portbolts', 'Paint', *[nut(s, (x + 120 * np.sin(t), y + 6 - 120 * np.cos(t) * 0.1453, z + 120 * np.cos(t)), tilt, 9, 7) for t in np.arange(8) * np.pi / 4])
    x, z = -350, 230
    y = s.roof_y(z)
    part('Box04__port', 'Paint', turned([(0, -14), (104, -14), (104, 14), (92, 24), (30, 26), (26, 34), (0, 35)] if L == 0 else [(0, -14), (104, -14), (96, 24), (0, 26)], (x, y, z), tilt, 24), last=2)
    if L == 0:
        part('Box04__porthinge', 'Paint', hull_of([(x + a * w, y + h - d * 0.1453, z + d) for a in (-1, 1) for d, w, h in ((60, 26, 14), (60, 26, 32), (134, 34, -4), (134, 34, 14))]), rod([(x - 40, y + 2, z + 112), (x + 40, y + 2, z + 112)], 13, 8))
        part('vez__vane', 'Paint', hull_of([(-60 + a, q, z_) for a in (-4, 4) for q, z_ in ((top - 6, -170), (top - 6, -124), (top + 92, -152), (top + 92, -142))]))
        part('vez__roofseam', 'Paint', box(-560, 560, top - 3, top + 5, s.RIDGE - 13, s.RIDGE + 9))

    # ---- the stowage bin at the rear: its upper half is wider
    bow = (lambda x: float(np.interp(x, *zip(*s.BOW)))) if late else (lambda x: -1772 + 62 * (x / 597) ** 2)     # noqa: E731  (its rear wall is one bent sheet from top to bottom)
    lid = lambda x, z: 2262 + (z + 1000) * -0.022                           # noqa: E731
    xs = lod((0, 164, 337, 420, 500), (0, 164, 337, 500), (0, 337), (0, 337)) if late else lod((0, 150, 300, 420), (0, 240, 420), (0, 300), (0,))
    both = lambda P: [(k * x, y, z) for k in (1, -1) for x, y, z in P]      # noqa: E731
    part('vez__bin', 'Paint', hull_of(both([(x, y, bow(x)) for x in (*xs, 560, 597) for y in (2146, lid(x, bow(x)))] + [(597, 2146, -1000), (597, lid(0, -945), -945)])),
         hull_of(both([(x, y, bow(x)) for x in (*xs, 464) for y in (1806, 2150)] + [(464, 1806, -1176), (464, 2150, -960)])))
    if L < 2:                                                               # the bend under the step
        arc = [(462 + 74 * (1 - np.cos(q)), 2148 - 74 * (1 - np.sin(q))) for q in np.linspace(0, np.pi / 2, lod(5, 3))]
        part('vez__bin', 'Paint', *[solid([(k * x, y) for x, y in [(455, 2150), (455, 2074), *arc]], -1555 if late else -1716, -1010, 'end') for k, _ in s.BOTH])
    part('vez__binlid', 'Paint', hull_of(both([(x * 1.008, lid(x, z) + h, z - (5 if z < -1100 else -4)) for x, z in (*[(x, bow(x)) for x in (*xs, 560, 597)], (597, -945)) for h in (-10, 8)])), last=2)
    for k, _ in s.BOTH:
        part('vez__binarms', 'Paint', hull_of([(k * (x + d), 2222 + h, z) for x, z in ((603, -1330), (606, -890)) for d in (-8, 5) for h in (-17, 17)]), last=1)
        if L == 0:
            part('vez__binscrews', 'Paint', *[nut(s, (k * 610, 2222, z), (k, 0, 0), 11, 7) for z in (-1280, -1170, -1060)])
            part('vez__binfeet', 'Paint', *[nut(s, (k * 300, 1806, z), (0, -1, 0), 14, 16) for z in (-1240, -1500, -1650)])
    if L == 0:
        part('vez__binlatches', 'Steel', box(-15, 15, 2196, 2298, -1791, -1776), box(-15, 15, 2284, 2298, -1788, -1700), box(-24, 24, 2150, 2196, -1798, -1770), rod([(a, h, -1802) for a, h in ((-13, 2160), (-13, 2196), (13, 2196), (13, 2160))], 5, 6))
        part('vez__binhinges', 'Paint', *[t for x in (-330, 330) for t in (rod([(x - 50, 2276, -1006), (x + 50, 2276, -1006)], 12, 8),)])

    # ---- the commander's cupola: a drum with five blocks, before each a sliding visor of two parts; a lid in two halves, on the later ones in one
    q_ = 0.955
    at = (x0, top, z0)
    P = [(0, -12), (378, -12), (378, 40), (404, 44), (410, 60), (410, 104), (394, 126), (392, 132), (392, 224), (384, 242), (350, 254), (347, 262), (347, 316), (338, 326), (0, 326)] if L < 2 else [(0, -12), (400, 20), (408, 100), (392, 130), (390, 240), (347, 256), (345, 324), (0, 326)]
    part('poklop__drum', 'Paint', turned([(r_ * q_, h) for r_, h in P], at, (0, 1, 0), 16, lod(30, 21, 14, 10)))
    turns = [i * 72 for i in range(5)]
    n = lod(7, 4, 2, 2)

    def sheet(q, r0, r1, y0, y1, wide=20.5):
        """A piece of a ring: from r0 to r1, `wide` degrees to either side of q."""
        ts = np.radians(q + np.linspace(-wide, wide, n))
        P = lambda r: [(x0 + r * q_ * np.sin(t), z0 + r * q_ * np.cos(t)) for t in ts]              # noqa: E731
        return [solid([*P(r1), *P(r0)[::-1]], top + y0, top + y1, 'flat')]
    part('poklop__visors', 'Paint', *[x for q in turns for x in sheet(q, 370, 404, 156, 243) + sheet(q, 380, 415, 40, 112)], last=1)
    part('poklop__slits', 'Dark', *[x for q in turns for x in sheet(q, 370, 396, 108, 160, 15.0)], last=1)
    if L == 0:
        part('poklop__bolts', 'Paint', *[nut(s, (x0 + 346 * q_ * np.sin(t), top + 292, z0 + 346 * q_ * np.cos(t)), (np.sin(t), 0, np.cos(t)), 8, 5) for t in np.arange(10) * np.pi / 5 + 0.3])
    r = 280
    if late:
        part('poklop__lid', 'Paint', turned([(0, 318), (r, 318), (r + 8, 326), (r + 8, 338), (r - 10, 348), (0, 352)], at, (0, 1, 0), 16, lod(32, 20, 12, 8)), last=2)
        if L == 0:
            part('poklop__lidhinges', 'Paint', hull_of([(x0 + 60 * a, top + h, z0 + z) for a in (-1, 1) for h, z in ((330, -r - 44), (356, -r - 44), (346, -110), (360, -130), (360, -r - 20))]), rod([(x0 - 84, top + 338, z0 - r - 34), (x0 + 84, top + 338, z0 - r - 34)], 18, 10), rod([(x0 + d, top + h, z0 + 46) for d, h in ((-54, 346), (-48, 384), (48, 384), (54, 346))], 9, 8))
            part('poklop__lidlock', 'Paint', turned([(0, 346), (34, 346), (34, 358), (14, 364), (0, 364)], at, (0, 1, 0), 12))
    else:
        half = lambda k: [(x0 + k * 4, z0 - r)] + [(x0 + k * r * np.sin(t), z0 - r * np.cos(t)) for t in np.linspace(0.02, np.pi - 0.02, lod(19, 11, 6, 5))] + [(x0 + k * 4, z0 + r)]       # noqa: E731
        part('poklop__lid', 'Paint', *[solid(half(k), top + 320, top + 340, 'flat') for k, _ in s.BOTH], last=2)
        if L == 0:
            for k, _ in s.BOTH:
                part('poklop__lidhinges', 'Paint', *[t for d in (-105, 105) for t in (hull_of([(x0 + k * x, top + h, z0 + d + e * w) for e in (-1, 1) for x, h, w in ((180, 338, 18), (180, 346, 18), (274, 338, 30), (274, 354, 30))]), rod([(x0 + k * 290, top + 338, z0 + d - 34), (x0 + k * 290, top + 338, z0 + d + 34)], 15, 10))],
                     rod([(x0 + k * 62, top + h, z0 + d) for d, h in ((-54, 338), (-50, 372), (50, 372), (54, 338))], 8, 8))
            part('poklop__lidlock', 'Paint', turned([(0, 338), (30, 338), (30, 348), (12, 354), (0, 354)], (x0 + 110, top, z0 + 150), (0, 1, 0), 12))
    if late:
        skirting(s, L, part)

    # the machine gun beside the driver
    tube = [(0, 40), (24, 40), (24, 340), (18, 348), (18, 544), (23, 550), (23, 584), (9, 584), (9, 568), (0, 568)]
    part('BARREL01_00__sleeve', 'Steel', turned(tube, s.MG, (0, 0, 1), 14))


def skirting(s, L, part):
    """The plates round the turret, 8 mm thick, on arms: a wing and a wall ahead, a door in two leaves before each of the turret's own, one bent sheet round the bin."""
    solid, hull_of, rod = s.solid, s.hull_of, s.rod
    y0, y1, t = 1772.0, 2318.0, 8.0 if L < 2 else 11.0
    fold, tip = 2146.0, 1800.0                                              # their top slopes down ahead of the doors: how high it is at the front corner and at the wing's end
    P = np.array(s.APRON)
    curve = s.behind((13, 7, 4, 3)[L])

    def out(q):
        """What looks away from the turret, along a line from its front to its rear."""
        d = np.gradient(q, axis=0) if len(q) > 2 else np.repeat([q[1] - q[0]], 2, 0)
        return np.stack((-d[:, 1], d[:, 0]), 1) / np.hypot(*d.T)[:, None]

    def at(z):
        """X of the plates' inside there."""
        line = np.array([*P[1:], *curve[1:]])[::-1]
        return float(np.interp(z, line[:, 1], line[:, 0])) - t

    n = out(curve)
    n[-1] = 0, -1
    inner = curve - n * t
    ring = lambda q: [*q, *[(-x, z) for x, z in q[-2::-1]]]                 # noqa: E731
    part('vez__skirtwrap', 'Paint', solid([*ring(curve), *ring(inner)[::-1]], y0, y1, 'flat'))
    for k, _ in s.BOTH:
        def sheet(a, b, high, o=0.0):
            """A flat sheet from a to b; `high`: its top there; o: how far it stands out."""
            m = out(np.array((a, b)))[0]
            return hull_of([(k * x, y, z) for u, y in ((0, y0), (1, y0), (0, high[0]), (1, high[1])) for w in (o - t, o) for x, z in (a + (b - a) * u + m * w,)])        # noqa: B023
        part('vez__skirts', 'Paint', sheet(P[2], P[1], (y1, fold), o=t), sheet(P[1], P[0], (fold, tip), o=t))
        a, b = P[2][1], P[3][1]
        mid, W = (a + b) / 2, P[2][0]
        X = lambda *v: sorted(k * x for x in v)                             # noqa: E731,B023
        part('vez__skirts', 'Paint', *[solid([(p, y0), (p, y1), (q, y1), (q, y0)], *X(W - t + 5, W + 5), 'side') for p, q in ((b - 6, mid + 3), (mid - 3, a + 6))])
        if L == 0:
            part('vez__skirthinges', 'Paint', *[t_ for z in (a, b) for y in (y0 + 110, y1 - 110) for t_ in (rod([(k * (W + 8), y - 40, z), (k * (W + 8), y + 40, z)], 11, 6), s.box(*X(W + 2, W + 10), y - 28, y + 28, *sorted((z, z + (mid - z) * 0.2))))],
                 s.box(*X(W + 4, W + 13), 2020, 2052, mid - 60, mid + 60), rod([(k * (W + 12), 2036, mid + 40), (k * (W + 34), 2036, mid + 36), (k * (W + 34), 2036, mid - 60)], 8, 6))
        # flat arms from the roof's edge, each with a foot at the turret; below them two rods
        for z, z1 in ((440, 545), (-20, 105), (-775, -985)):
            y = float(s.roof_y(z)) - 22
            top_ = float(np.interp(z1, (P[2][1], P[1][1]), (y1, fold)))
            p, q = np.array((s.wall_x(y, z) - 8, y, z)), np.array((at(z1) + 1, top_ - 30, z1))
            w = np.array((q[2] - p[2], 0, p[0] - q[0]))
            w = w / np.linalg.norm(w) * 19
            part('vez__skirtarms', 'Paint', hull_of([(k * v[0], v[1] + h, v[2]) for e in (p, q) for f in (-1, 1) for h in (-5, 5) for v in (e + f * w,)]), last=2)
            if L == 0:
                part('vez__skirtarms', 'Paint', hull_of([(k * v[0], v[1] + h, v[2]) for e in (q, q - (q - p) * 0.02) for f in (-1, 1) for h in (-46, 0) for v in (e + f * w,)]))
                m = np.array((at(z1 - 1) - at(z1 + 1), 2.0))                # (along the plate, to square with it)
                part('vez__skirtbolts', 'Paint', stud(s, (k * (q[0] + t - 1), top_ - 58, z1), a_((k * m[1], 0, m[0])) / np.hypot(*m), 13, 8))
        if L < 2:
            part('vez__skirtarms', 'Paint', *[rod([(k * (s.wall_x(1850, z) - 6), 1850, z), (k * (at(z1) + 1), 1850, z1)], 13, 6) for z, z1 in ((330, 380), (-850, -1000))],
                 rod([(k * 850, 1850, 818), (k * 860, 1850, 899)], 13, 6))


def gear(s, L, part, kind):
    """The wheels; the F2's wreck has simpler ones, for its 8,000 vertices (`lighter` in build_panzer3.py)."""
    if not (L == 1 and getattr(s, 'FEW', False)):
        return wheels(s, L, part, kind)
    O, X, r, W = (0.0, 0.0, 0.0), (1, 0, 0), s.IDLER, s.WHEEL
    wedge = lambda q, r0, r1, a, b: [(r_ * np.sin(q + d), r_ * np.cos(q + d)) for r_, d in ((r0, -a), (r1, -b), (r1, b), (r0, a))]              # noqa: E731
    part('ROA__tyres', 'Rubber', s.turned([(0, 1264), (W, 1264), (W, 1340), (168, 1340), (150, 1306), (0, 1306)], O, X, 16, 10))
    part('ROA__inner', 'Rubber', s.turned([(0, 1119), (W, 1119), (W, 1196), (0, 1196)], O, X, 16, 7))
    part('ROA__dish', 'Wheel', s.turned([(0, 1300), (94, 1300), (84, 1342), (0, 1350)], O, X, 16, 7))
    part('SPR__disc', 'Wheel', s.solid(s.circle(0, 0, 366, 14), 1304, 1338, 'side', [wedge(i * np.pi / 3, 190, 295, 0.22, 0.32) for i in range(6)]),
         s.turned([(0, 1122), (366, 1122), (366, 1152), (0, 1152)], O, X, 16, 12))
    part('SPR__hub', 'Wheel', s.turned([(0, 1330), (166, 1330), (160, 1370), (0, 1380)], O, X, 16, 9))
    part('IDL__rings', 'Wheel', *[s.turned([(r - 40, x), (r, x), (r, x + 40), (r - 40, x + 40)], O, X, 16, 12) for x in (1144, 1276)])
    part('IDL__spokes', 'Wheel', *[s.rod([(1230 + 30, 50 * np.cos(q), 50 * np.sin(q)), (1296, (r - 30) * np.cos(q), (r - 30) * np.sin(q))], 17, 3) for q in np.arange(7) * 2 * np.pi / 7 + 0.2])
    part('IDL__hub', 'Wheel', s.turned([(0, 1120), (70, 1120), (70, 1330), (0, 1345)], O, X, 16, 7))


def wheels(s, L, part, kind):
    """The wheels, each about its axle; X from the tank's middle, for the right hand side."""
    turned, solid, hull_of, rod = s.turned, s.solid, s.hull_of, s.rod
    lod = lambda *v: v[L]                                                   # noqa: E731
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    W, RIM = s.WHEEL, 172.0
    n0, n1 = lod(20, 16, 11, 8), lod(13, 11, 9, 8)

    # ---- the road wheels: two discs with a tyre each, six shallow ribs, a cap with six bolts sunk into its edge
    if L == 0:
        part('ROA__tyres', 'Rubber', turned([(0, 1264), (W, 1264), (W, 1331), (W - 10, 1341), (RIM - 2, 1341), (RIM - 2, 1300), (0, 1300)], O, X, 16, n0))
        part('ROA__inner', 'Rubber', turned([(0, 1119), (W, 1119), (W, 1196), (0, 1196)], O, X, 16, n1))
        part('ROA__dish', 'Wheel', turned([(0, 1296), (90, 1296), (132, 1298), (RIM - 16, 1318), (RIM - 11, 1340), (RIM, 1340), (RIM, 1290), (0, 1290)], O, X, 16, n0))
        part('ROA__ribs', 'Wheel', *[hull_of([(x, r * np.cos(q) - e * w * np.sin(q), r * np.sin(q) + e * w * np.cos(q)) for e in (-1, 1) for r, x, w in ((84, 1326, 15), (142, 1300, 12), (84, 1290, 20), (142, 1292, 16))]) for q in np.arange(6) * np.pi / 3 + 0.2])
        part('ROA__cap', 'Wheel', turned([(0, 1296), (93, 1296), (91, 1330), (80, 1343), (0, 1353)], O, X, 16, 14))
        part('ROA__bolts', 'Wheel', *[stud(s, (1334, 76 * np.cos(q), 76 * np.sin(q)), X, 13, 14) for q in np.arange(6) * np.pi / 3 + 0.2])
    else:
        part('ROA__tyres', 'Rubber', turned([(0, 1264), (W, 1264), (W, 1340), (RIM - 2, 1340), (RIM - 2, 1290), (0, 1290)], O, X, 16, n0), last=1)
        part('ROA__inner', 'Rubber', turned([(0, 1119), (W, 1119), (W, 1196), (0, 1196)], O, X, 16, n1), last=1)
        part('ROA__dish', 'Wheel', turned([(0, 1280), (RIM, 1280), (RIM, 1338), (156, 1318), (132, 1298), (94, 1298), (92, 1328), (82, 1342), (0, 1350)], O, X, 16, n0), last=1)
    part('ROA__far', 'Rubber', turned([(0, 1119), (W, 1119), (W, 1341), (0, 1341)], O, X, 16, n0), first=2)

    # ---- the sprocket: two toothed rings, the outer one on six spokes, a wide round cap with twelve nuts
    r0, r1 = 348.0, s.SPROCKET
    many = 20
    turn = lambda i, d: np.radians(i * 360 / many + d)                      # noqa: E731
    teeth = lambda *q: [(r * np.sin(turn(i, d)), r * np.cos(turn(i, d))) for i in range(many) for r, d in q]          # noqa: E731
    plain = teeth((r0, -5.4), (r1 - 2, -2.6), (r1 - 2, 2.6), (r0, 5.4)) if L == 0 else teeth((r0, -6.2), (r1, -1.2))

    def opening(q, r_in, r_out, a_in, a_out, n):
        P = [(r_in * np.sin(q - a_in), r_in * np.cos(q - a_in)), (r_out * np.sin(q - a_out), r_out * np.cos(q - a_out)), (1.08 * r_out * np.sin(q), 1.08 * r_out * np.cos(q)), (r_out * np.sin(q + a_out), r_out * np.cos(q + a_out)), (r_in * np.sin(q + a_in), r_in * np.cos(q + a_in))]
        return s.c.rounded(P, (20, 44, 70, 44, 20), n)
    holes = [opening(i * np.pi / 3, 176, 290, 0.24, 0.38, 1 if L < 2 else 0) for i in range(6)]
    if L < 2:
        part('SPR__disc', 'Wheel', solid(plain, 1304, 1338, 'side', holes))
        part('SPR__ring', 'Wheel', solid(teeth((r0, -5.4), (r1 - 2, 0), (r0, 5.4)) if L == 0 else plain, 1122, 1152, 'side', [s.circle(0, 0, 268, lod(16, 12, 0, 0))]))
        part('SPR__drum', 'Wheel', turned([(0, 1064), (170, 1064), (276, 1118), (276, 1156), (188, 1166), (150, 1200), (150, 1306), (0, 1306)], O, X, 16, lod(16, 12, 10, 8)))
    else:
        part('SPR__disc', 'Wheel', solid(s.circle(0, 0, 366, lod(0, 0, 16, 11)), 1122, 1338, 'side'))
    if L == 0:                                                              # the rim stands out, the spokes are round
        part('SPR__rims', 'Wheel', turned([(312, 1334), (344, 1334), (342, 1350), (316, 1350)], O, X, 16, 24))
        part('SPR__spokes', 'Wheel', *[hull_of([(x, r * np.cos(q) - e * w * np.sin(q), r * np.sin(q) + e * w * np.cos(q)) for e in (-1, 1) for r, x, w in ((150, 1336, 36), (150, 1360, 24), (322, 1336, 28), (322, 1350, 17))]) for q in (np.arange(6) + 0.5) * np.pi / 3])
    cap = [(0, 1330), (166, 1330), (166, 1362), (158, 1372), (40, 1380), (0, 1381)]
    part('SPR__hub', 'Wheel', turned(cap if L == 0 else [(0, 1330), (166, 1330), (160, 1370), (0, 1380)], O, X, 16, lod(28, 18, 10, 8)))
    if L == 0:
        part('SPR__bolts', 'Wheel', *[t for q in np.arange(12) * np.pi / 6 + 0.12 for t in (stud(s, (1370, 138 * np.cos(q), 138 * np.sin(q)), X, 16, 15), turned([(0, 0), (8, 0), (0, 27)], (1370, 138 * np.cos(q), 138 * np.sin(q)), X, 6))])
        part('SPR__ringbolts', 'Wheel', *[stud(s, (1338, 338 * np.cos(q), 338 * np.sin(q)), X, 12, 9) for q in np.arange(20) * np.pi / 10 + np.pi / 20])

    # ---- the idler, welded of tube: two hoops, seven spokes to each
    r = s.IDLER
    hoop = lambda x, m: turned([(r - 24 + 24 * np.cos(q), x + 24 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, m, endpoint=False)], O, X, 16, lod(26, 20, 12, 10))      # noqa: E731
    q7 = np.arange(7) * 2 * np.pi / 7 + 0.2
    if L < 2:
        part('IDL__rings', 'Wheel', hoop(1296, lod(6, 5, 0, 0)), hoop(1164, lod(4, 4, 0, 0)))
        spoke = lambda q, a, b, w: rod([(a, 60 * np.cos(q), 60 * np.sin(q)), (b, (r - 24) * np.cos(q), (r - 24) * np.sin(q))], w, lod(6, 4, 0, 0))      # noqa: E731
        part('IDL__spokes', 'Wheel', *[spoke(q, 1312, 1296, 21) for q in q7])
        part('IDL__innerspokes', 'Wheel', *[spoke(q + 0.22, 1150, 1164, 19) for q in q7], last=1)
    else:
        part('IDL__rings', 'Wheel', turned([(0, 1160), (r, 1140), (r, 1320), (0, 1300)], O, X, 16, lod(0, 0, 13, 10)))
    part('IDL__hub', 'Wheel', turned([(0, 1092), (76, 1092), (76, 1330), (68, 1344), (24, 1352), (20, 1362), (0, 1364)] if L == 0 else [(0, 1092), (76, 1092), (74, 1336), (0, 1360)], O, X, 16, lod(20, 12, 8, 8)), last=1)
    if L == 0:
        part('IDL__bolts', 'Wheel', *[stud(s, (1346, 50 * np.cos(q), 50 * np.sin(q)), X, 10, 9) for q in np.arange(6) * np.pi / 3 + 0.3])
