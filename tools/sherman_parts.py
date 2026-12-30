"""The list of parts of the Sherman M4A1 (tools/sherman_source.py has its measures and explains the axes; X right, Y up from the ground, Z ahead, mm)."""
import numpy as np

from panzer3j_parts import cone, nut
from panzer4g_parts import stud

a_ = np.array
APPLIQUE = {(1, 0): (1086.0, 272.0), (1, 1): (-150.0, -880.0), (-1, 0): (1086.0, 272.0)}      # the plates welded on beside the ammunition: side and number: Z from, to
PIPES = (118.0, 1300.0, -2925.0)                         # the exhausts' mouths, on both sides
AERIAL = (-470.0, -1010.0)                               # X, Z
CRATES = {'': ((-300, -1800, 420, 250, 215), (190, -1812, 470, 230, 265)), 'winter': ((-60, -1806, 560, 240, 235),), 'africa': ()}      # X, Z, width, depth, height
CANS, CAN_Z = (-420, 25, 470), -1810.0           # (on their sides: the gun turns over them)


def arch(s, a, b, high, r, n, out=(0, 1, 0), m=7):
    """A handle from a to b, `high` over them; round, of radius r."""
    a, b, out = a_(a, float), a_(b, float), a_(out, float)
    mid, half = (a + b) / 2, (a - b) / 2
    return s.rod([a - out * 14] + [mid + half * np.cos(t) + out * high * np.sin(t) ** 0.75 for t in np.linspace(0, np.pi, m)] + [b - out * 14], r, n)


def loop(s, P, r, n):
    """A closed ring of round iron through P, in two halves (Sculta's rods have two ends)."""
    P = [a_(p, float) for p in P]
    k = len(P) // 2
    return [s.rod(P[:k + 1], r, n), s.rod(P[k:] + P[:1], r, n)]


def ribbon(s, P, wide, thick, up, n=0):
    """Flat iron through P; bent round, not at corners, with n places."""
    if n:
        P = s.c.spline(P, n)
    return s.c.strip([a_(p, float) for p in P], wide, thick, up=up)


def hull(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, W = s.TUB, s.WIDE
    # ================= the casting; over the engine's doors it is cut out
    if L not in s.CASTS:
        s.CASTS[L] = s.hull_net(L)
    arched = [(-640, 1100), (640, 1100), (632, 1345), (606, 1372), (-606, 1372), (-632, 1345)]
    part('telo__cast', 'Paint', '%s | cut(%s)' % (s.CASTS[L], solid(arched, -3100, -2540, 'end')) if L < 3 else s.CASTS[L])
    part('telo__tub', 'Paint', solid([(2140, 1128), (2140, 440), (2060, s.FLOOR), (-2230, s.FLOOR), (-2400, 500), (s.STERN, 640), (s.STERN, 1372), (-2300, 1372), (-2300, 1140)], -B, B, 'side'))
    # the strip that sand shields are screwed to, all along; behind it bends round the corner
    for k, _ in s.BOTH:
        X = lambda *v: sorted(k * x for x in v)                             # noqa: E731,B023
        for z0, z1 in lod(((-2960, -1586), (-1580, 190), (196, 1560)), ((-2960, 1560),), ((-2960, 1560),), ((-2960, 1560),)):
            part('telo__strip', 'Paint', box(*X(W - 8, W + 5), 1118, 1200, z0, z1))
        part('telo__strip', 'Paint', solid([(k * 640, -2990), (k * (W + 4), -2990), (k * (W + 4), -2960), (k * 1290, -2900), (k * 640, -2900)], 1176, 1190, 'flat'), last=2)
        if L == 0:
            part('telo__stripbolts', 'Paint', *[stud(s, (k * (W + 5), 1158, z), (k, 0, 0), 9, 4) for z in np.arange(-2880, 1500, 219)])
    # ================= the plates over the ammunition, 25 mm thick, with a weld as thick as a finger round them
    for (k, i), (za, zb) in APPLIQUE.items():
        low, high, step = (1206, 1668, 1590) if i == 0 else (1212, 1602, 1540)
        cut = 215.0 if i == 0 else 60.0                                     # (the front upper corner is cut)
        P = [(za, low), (za, step), (za - cut, high), (zb + 24, high), (zb, high - 24), (zb, low)]
        ring = []
        for z, y in P:
            q = s.flank(y, z, k)[0]
            ring += [q + (k * e, 0, 0) for e in (-30, 26)]
        lean = [s.flank(y, z, k)[0] + (k * 26, 0, 0) for z in (za, (za + zb) / 2, zb) for y in (low, 1440)]
        part('telo__applique', 'Paint', hull_of(ring + lean))
        if L < 2:
            line = [s.flank(y, z, k)[0] + (k * 8, 0, 0) for z, y in P + P[:1]]
            part('telo__weldbead', 'Paint', *[rod([p, q], 19, lod(6, 4, 4, 4)) for p, q in zip(line, line[1:])])
    # ================= the lower hull's sides: the final drives, the idler's axle
    z, y = s.DRIVE
    drive = [(0, 760), (300, 760), (300, 800), (286, 812), (210, 822), (170, 850), (160, 880), (0, 880)] if L == 0 else [(0, 760), (300, 760), (290, 812), (165, 850), (0, 880)]
    part('telo__drives', 'Paint', *[turned(drive, (0, y, z), (k, 0, 0), 26) for k, _ in s.BOTH], last=1)
    if L == 0:
        part('telo__drivebolts', 'Paint', *[nut(s, (k * 811, y + 262 * np.cos(t), z + 262 * np.sin(t)), (k, 0, 0), 15, 12) for k, _ in s.BOTH for t in np.arange(12) * np.pi / 6 + 0.2])
    z, y = s.IDLE
    tube = [(0, 560), (34, 560), (34, 604), (74, 606), (74, 690), (88, 694), (88, 726), (76, 730), (76, 860), (92, 866), (92, 912), (60, 920), (60, 950), (0, 950)] if L == 0 else [(0, 560), (40, 562), (76, 620), (80, 730), (90, 912), (0, 940)]
    part('telo__idlerarms', 'Paint', *[turned(tube, (0, y, z), (k, 0, 0), 14) for k, _ in s.BOTH], last=2)
    if L < 2:
        for k, _ in s.BOTH:
            plate = [(k * x, h) for x, h in ((612, 760), (640, 838), (700, 866), (782, 866), (782, 560), (680, 560), (626, 640))]
            part('telo__idlerarms', 'Paint', solid(plate, s.STERN - 26, s.STERN + 6, 'end'))
            part('telo__idlerbolts', 'Paint', *[nut(s, (k * x, h, s.STERN - 26), (0, 0, -1), 17, 15) for x, h in ((660, 820), (740, 838), (752, 588), (690, 588))],
                 turned([(0, 540), (38, 540), (42, 546), (42, 580), (0, 580)], (0, y, z), (k, 0, 0), 6, 6))
    # a seam and its rivets on the lower side plates
    if L == 0:
        part('telo__sidebolts', 'Paint', *[stud(s, (k * B, h, z), (k, 0, 0), 11, 7) for k, _ in s.BOTH for h in (1080,) for z in np.arange(-2300, 1900, 262)], *[stud(s, (k * B, h, z), (k, 0, 0), 11, 7) for k, _ in s.BOTH for z in (1985, 2055) for h in np.arange(520, 1080, 110)])


def suspension(s, L, part, kind):
    """Three brackets on each side, each with two volute springs inside, two pairs of arms to its two wheels, an arm with a return roller behind it."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, D, hub = s.TUB, s.SPREAD, s.HUB
    names = {1: 'Box07 Box05 Box06'.split(), -1: 'Box09 Box08 Box10'.split()}
    above = {1: 'Rectangle88 Rectangle95 Rectangle96'.split(), -1: 'Rectangle98 Rectangle97 Rectangle99'.split()}
    for k, _ in s.BOTH:
        X = lambda *v: sorted(k * x for x in v)                             # noqa: E731,B023
        for i, zc in enumerate(s.BOGIES):
            n = names[k][i]
            # the bracket's face: broad above, narrowing downwards; four ribs run down it
            face = [(zc - 232, 838), (zc + 232, 838), (zc + 232, 716), (zc + 190, 690), (zc + 118, 330), (zc - 118, 330), (zc - 190, 690), (zc - 232, 716)]
            part(n + '__brackets', 'Paint', hull_of([(k * x, y, z) for x, e in ((1196, 0), (1236, 6)) for z, y in ((zc + (z_ - zc) * (1 - e / 200), y_ - e * (y_ > 800)) for z_, y_ in face)]))
            part(n + '__brackets', 'Paint', box(*X(B - 6, 1200), 706, 834, zc - 214, zc + 214), last=2)
            part(n + '__brackets', 'Paint', box(*X(B - 6, 1200), 330, 420, zc - 92, zc + 92), solid([(zc - 214, 834), (zc + 214, 834), (zc + 100, 330), (zc - 100, 330)], *X(860, 900), 'side'), last=1)
            if L < 2:
                for e, wide in ((-3, 0.84), (-1, 0.30), (1, 0.30), (3, 0.84)):
                    top, low = zc + e / 3 * 168, zc + e / 3 * 92
                    part(n + '__ribs', 'Paint', hull_of([(k * x, y, z + d * w) for d in (-1, 1) for x, w in ((1232, 13), (1256, 8)) for y, z in ((830 if x < 1240 else 812, top), (708, top), (352 if x < 1240 else 372, low))]))
            if L == 0:
                part(n + '__gearbolts', 'Paint', *[nut(s, (k * 1236, 362, zc + e * 62), (k, 0, 0), 17, 14) for e in (-1, 1)], *[stud(s, (k * 1236, 812, zc + e * 208), (k, 0, 0), 10, 6) for e in (-1, 1)],
                     *[nut(s, (k * (B + 14), y, zc + e * 262), (k, 0, 0), 17, 14) for e in (-1, 1) for y in (742, 806)])
                part(n + '__brackets', 'Paint', box(*X(B - 4, B + 14), 700, 846, zc - 300, zc + 300))
            if L < 2:                                                       # the springs, wound like a watch's, stand on the levers
                cone_ = [(0, 546), (58, 546), (58, 560), (70, 566), (70, 590), (80, 596), (80, 626), (90, 632), (90, 672), (100, 678), (100, 712), (0, 712)] if L == 0 else [(0, 546), (60, 546), (100, 700), (0, 712)]
                part(n + '__springs', 'Paint', *[turned(cone_, (k * 1048, 0, zc + e * 112), (0, 1, 0), 14) for e in (-1, 1)])
            for e in (-1, 1):
                at = lambda t: zc + e * t                                   # noqa: E731,B023
                # the long arm: from the bracket's foot to the wheel, outside and inside of it
                for x0, x1, near in ((1182, 1228, 1), (884, 926, 0)):
                    arm = [(at(66), 348), (at(66), 418), (at(130), 452), (at(330), 402), (at(D - 22), hub + 46), (at(D + 34), hub + 34), (at(D + 46), hub), (at(D + 30), hub - 38), (at(D - 26), hub - 44), (at(180), 332), (at(100), 322)]
                    if near or L == 0:
                        part(n + '__arms', 'Paint', solid(arm if L < 2 else [arm[j] for j in (0, 2, 5, 8, 10)], *X(x0, x1), 'side'), last=2)
                    if near and L == 0:                                     # a flange round the arm, the slot of its spring plate
                        part(n + '__arms', 'Paint', hull_of([(k * x, y, z) for x in (1222, 1238) for z, y in ((at(118), 452), (at(118), 430), (at(330), 380), (at(330), 402))]),
                             hull_of([(k * x, y, z) for x in (1222, 1238) for z, y in ((at(118), 344), (at(118), 324), (at(D - 60), hub - 40), (at(D - 60), hub - 20))]))
                        part(n + '__slots', 'Dark', hull_of([(k * x, y, z) for x in (1226, 1229.5) for z, y in ((at(196), 408), (at(196), 384), (at(262), 366), (at(262), 390))]))
                # the lever over it, which presses on the spring
                lever = [(at(84), 468), (at(84), 548), (at(150), 552), (at(352), 470), (at(366), 436), (at(300), 430)]
                part(n + '__levers', 'Paint', solid(lever, *X(1172, 1218), 'side'), last=1)
                if L == 0:
                    part(n + '__levers', 'Paint', solid(lever, *X(892, 930), 'side'), hull_of([(k * x, y, z) for x in (1160, 1240) for z, y in ((at(206), 470), (at(206), 498), (at(356), 412), (at(356), 440))]), box(*X(930, 1172), 520, 548, *sorted((at(64), at(160)))))
                hubs = [(0, 1160), (54, 1160), (54, 1232), (44, 1240), (30, 1242), (30, 1262), (0, 1264)] if L == 0 else [(0, 1160), (52, 1160), (48, 1240), (0, 1262)]
                part(n + '__hubs', 'Paint', turned(hubs, (0, hub, at(D)), (k, 0, 0), 12), last=1)
                if L == 0:
                    part(n + '__hubs', 'Paint', turned([(0, 868), (50, 868), (50, 946), (0, 946)], (0, hub, at(D)), (k, 0, 0), 8))
            # the return roller on its arm, behind and above
            z, y = s.ROLLERS[0][i], s.ROLLERS[1]
            n = above[k][i]
            wheel = [(0, 940), (s.ROLLER - 6, 940), (s.ROLLER, 948), (s.ROLLER, 1160), (s.ROLLER - 6, 1168), (40, 1168), (36, 1156), (0, 1156)] if L == 0 else [(0, 940), (s.ROLLER, 940), (s.ROLLER, 1166), (0, 1166)]
            part(n + '__rollers', 'Wheel', turned(wheel, (0, y, z), (k, 0, 0), 14), last=2)
            part(n + '__rollerarms', 'Paint', solid([(zc - 200, 838), (zc - 200, 740), (zc - 290, 756), (z - 34, y - 36), (z - 44, y), (z - 34, y + 34), (z + 24, y + 40), (zc - 320, 842)], *X(1172, 1212), 'side'), last=1)
            if L == 0:
                part(n + '__rollerarms', 'Paint', solid([(zc - 200, 838), (zc - 200, 760), (z - 34, y - 30), (z - 40, y + 30), (z + 24, y + 36)], *X(896, 930), 'side'), turned([(0, 1160), (30, 1160), (30, 1222), (18, 1230), (0, 1230)], (0, y, z), (k, 0, 0), 10),
                     hull_of([(k * x, y_, z_) for x in (1168, 1224) for z_, y_ in ((z - 44, y + 30), (z + 40, y + 34), (z - 44, y + 44), (z + 40, y + 48))]))
                part(n + '__gearbolts', 'Paint', nut(s, (k * 1224, y + 6, z + 60), (k, 0, 0), 14, 14))
                # the hose that brings it grease
                part(n + '__hoses', 'Rubber', rod([(k * 1100, 834, zc - 60), (k * 1100, 884, zc - 100), (k * 1130, 916, zc - 210), (k * 1160, 900, zc - 330), (k * 1190, 872, z + 60)], 8, 5))


def front(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    rnd = s.c.rounded
    way = a_((0, 0.828, 0.561))
    # ================= the nose, screwed together of three castings
    P = a_(s.NOSE)
    n = lod(26, 16, 10, 7)
    curve = a_([s.c.spline(P[1:-1], n)[i] for i in range(len(s.c.spline(P[1:-1], n)))]) if L < 3 else P[1:-1]
    shape = [tuple(P[0]), *[tuple(q) for q in curve], tuple(P[-1])]
    part('telo__nose', 'Paint', solid(shape, -545, 545, 'side'))
    d = np.gradient(a_(shape), axis=0)
    out = np.stack((-d[:, 1], d[:, 0]), 1) / np.hypot(*d.T)[:, None]
    out *= np.sign(out[0, 1])
    grown = lambda w: [tuple(p) for p in a_(shape) + out * w]               # noqa: E731
    part('telo__rings', 'Paint', *[solid(grown(38), k * 300 - w, k * 300 + w, 'side') for k in (-1, 1) for w in lod((21,), (21,), (24,), ())], last=2)
    if L == 0:
        q = s.c.even(a_(grown(20)), 60)[4:-4:4]
        part('telo__ringbolts', 'Paint', *[nut(s, (k * 300 + e * 21, y, z), (e, 0, 0), 17, 15) for k in (-1, 1) for e in (-1, 1) for z, y in q])
    # the final drives' round housings on both sides of it
    z, y = s.DRIVE
    for k, _ in s.BOTH:
        house = [(0, 520), (300, 540), (318, 562), (324, 600), (324, 752), (316, 782), (294, 798), (0, 798)] if L == 0 else [(0, 520), (318, 556), (322, 776), (0, 798)]
        part('telo__housings', 'Paint', turned(house, (0, y, z), (k, 0, 0), 34))
        part('telo__housings', 'Paint', solid([(1960, 1160), (2140, 1236), (2200, 1226), (2352, 1090), (2462, 990), (2344, 700), (2140, 700), (1960, 1100)], *sorted((k * 540, k * 768)), 'side'))
        # a bracket with a shackle
        x = k * 450
        part('telo__towlugs', 'Paint', *[solid([(2520, 640), (2616, 636), (2652, 600), (2660, 556), (2636, 520), (2596, 522), (2500, 566)], x + e - 11, x + e + 11, 'side') for e in lod((-28, 28), (-28, 28), (0,), ())], last=2)
        if L < 2:
            part('telo__shackles', 'Paint', rod([(x + a * 40, 562, 2618) for a in (-1.45, 1.45)], 19, 10),
                 rod([(x + a, 562 + b, 2618 + abs(b) * 0.10) for a, b in ((-44, 18), (-50, -40), (-62, -92), (-46, -140), (0, -160), (46, -140), (62, -92), (50, -40), (44, 18))], 17, lod(8, 5, 4, 4)))
        if L == 0:
            part('telo__nosebolts', 'Paint', nut(s, (x + k * 60, 562, 2618), (k, 0, 0), 24, 18))
    # the flange on the glacis' lower edge with its row of screws
    a, b = s.FLANGE
    bar = [(-770, a_((b, a))), (770, a_((b, a)))]
    part('telo__flange', 'Paint', solid([(a - 60, b - 8), (a - 40, b + 22), (a + 10, b + 14), (a + 46, b - 4), (a + 46, b - 26), (a, b - 40)], -bar[1][0], bar[1][0], 'side'), last=2)
    if L < 2:
        part('telo__flangebolts', 'Paint', *[nut(s, (x, b + 10, a + 12), (0, 0.96, 0.28), 19, 12) for x in np.linspace(-722, 722, 19)])

    # ================= the fenders: sheet metal over the sprockets, a wall towards the nose
    run = [(1420, 1190), (1800, 1190), (2120, 1188), (2290, 1176), (2430, 1138), (2545, 1072)]
    if L == 0:
        run = [tuple(q) for q in s.c.spline(a_(run, float), 12)]
    for k, _ in s.BOTH:
        inner = lambda z: np.interp(z, (1420, 1700, 2140, 2540), (1300, 1090, 770, 770))         # noqa: E731
        outer = lambda z: np.interp(z, (1420, 2200, 2540), (1316, 1316, 1262))                   # noqa: E731
        for (z0, y0), (z1, y1) in zip(run, run[1:]):
            part('Line02__fender', 'Paint', hull_of([(k * x(z), y + h, z) for z, y in ((z0, y0), (z1, y1)) for x in (inner, outer) for h in (0, 9)]))
        if L < 2:
            part('Line02__fenderlip', 'Paint', *[hull_of([(k * (outer(z) + e), y + h, z) for z, y in (p, q) for e in (-3, 5) for h in (-34, 9)]) for p, q in zip(run[1:], run[2:])])
        part('Line02__guards', 'Paint', solid([(2146, 1190), (2290, 1178), (2430, 1140), (2545, 1074), (2512, 1010), (2370, 1076), (2146, 1120)], *sorted((k * 764, k * 774)), 'side'), last=1)
        if L == 0:
            part('Line02__fenderbolts', 'Paint', *[stud(s, (k * (inner(z) + 26), np.interp(z, *zip(*run)) + 8, z), (0, 1, 0), 11, 6) for z in (2180, 2300, 2400, 2490)], *[stud(s, (k * x, 1198, 1700 + (1200 - x) * 1.1), (0, 1, 0), 11, 6) for x in (1040, 920)])

    # ================= on the glacis: the machine gun's ball in its raised rim
    g = s.Seat(s.glacis(s.MG[0], 1432))
    c0 = a_(s.MG, float)
    n = lod(26, 16, 10, 7)
    oval = lambda a, b: [(a * np.cos(t), b * np.sin(t) * (1.0 if np.sin(t) > 0 else 0.92) - 14) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]        # noqa: E731
    part('telo__mgframe', 'Paint', g.block(oval(196, 214), -70, 20, 10), last=2)
    if L == 0:
        part('telo__mgframe', 'Paint', *loop(s, [g.at(*q, 22) for q in oval(178, 196)], 13, 6))
    part('telo__mgcast', 'Paint', hull_of([g.at(120 * np.cos(t), 170 * np.sin(t) + 6, 14) for t in np.linspace(0, 2 * np.pi, lod(16, 10, 7, 5), endpoint=False)] + [g.at(92 * np.cos(t), 92 * np.sin(t) - 34, 92) for t in np.linspace(0, 2 * np.pi, lod(14, 9, 6, 5), endpoint=False)]))
    part('telo__mgball', 'Paint', 'sphere(94,segs=%d) | move%s' % (lod(24, 14, 9, 7), s.pt(c0 + (0, 0, 10))))
    part('telo__mgcollar', 'Paint', turned([(0, 80), (52, 80), (46, 104), (36, 116), (30, 118), (0, 118)], c0, (0, 0, 1), 16), last=1)
    # ---- lamps, each in a guard of two hoops; the horn beside the left one, a strap before it
    for k, _ in s.BOTH:
        p, m = s.glacis(k * 812, 1418)
        lamp = p + (0, 26, 92)
        prof = [(0, -78), (30, -74), (58, -46), (76, -14), (82, 6), (82, 20), (76, 24), (72, 17), (0, 17)] if L == 0 else [(0, -76), (60, -46), (81, 0), (78, 22), (0, 20)]
        part('Line02__lamps', 'Paint', turned(prof, lamp, (0, 0, 1), 20), turned([(0, -46), (17, -46), (17, 0), (0, 0)], lamp - (0, 82, 8), (0, 1, 0), 8), last=2)
        part('Line02__lampglass', 'Lens', turned([(0, 15), (73, 15), (56, 26), (0, 31)], lamp, (0, 0, 1), 18), last=1)
        if L < 2:                                                           # the small one with its slit, on top
            part('Line02__lamps', 'Paint', turned([(0, -34), (30, -32), (36, -10), (36, 16), (0, 18)], lamp + (0, 124, -6), (0, 0, 1), 14), turned([(0, 70), (15, 70), (15, 96), (0, 96)], lamp - (0, 0, 10), (0, 1, 0), 8))
            part('Line02__lampslit', 'Dark', box(lamp[0] - 20, lamp[0] + 20, lamp[1] + 116, lamp[1] + 130, lamp[2] + 10, lamp[2] + 14))
        foot = lambda x, y: s.glacis(x, y)[0]                               # noqa: E731
        if L < 3:
            for e in (-1, 1):                                               # flat hoops from the glacis over the lamp
                a, b = foot(lamp[0] + e * 118, 1290), foot(lamp[0] + e * 112, 1580)
                top = a_((lamp[0] + e * 118, 1520, lamp[2] + 66))
                part('Line02__guard', 'Paint', ribbon(s, [a - way * 8, a + (0, 60, 74), a_((lamp[0] + e * 118, 1440, lamp[2] + 88)), top, a_((lamp[0] + e * 114, 1586, lamp[2] + 6)), b - way * 4] if L < 2 else [a, top, b], 34, 8, (1, 0, 0), lod(13, 8, 0, 0)))
            part('Line02__guard', 'Paint', ribbon(s, [(lamp[0] - 122, 1476, lamp[2] + 84), (lamp[0] + 122, 1476, lamp[2] + 84)], 32, 8, (0, 1, 0)), last=1)
        if L == 0:                                                          # the plug that closes the lamp's socket hangs beside it on a chain
            q = foot(lamp[0] + k * 62, 1392) + (0, 12, 70)
            part('Line02__plug', 'Paint', turned([(0, -44), (24, -44), (24, 36), (17, 42), (0, 44)], q + (k * 24, 40, 6), (0, 1, 0), 10))
            part('Line02__chain', 'Steel', rod([q + (k * 24, 84, 6), q + (k * 32, 40, 32), q + (k * 26, -60, 30), q + (k * 20, -84, 6)], 5, 5))
    p, m = s.glacis(-440, 1396)                                             # (low: the driver looks out over it)
    part('Line02__horn', 'Paint', turned([(0, -70), (50, -66), (70, -30), (74, 0), (74, 40), (66, 52), (0, 56)] if L == 0 else [(0, -68), (66, -36), (72, 46), (0, 54)], p + (0, 60, 84), (0, 0, 1), 16), hull_of([p + (a, b, d) for a in (-16, 16) for b, d in ((-30, -20), (-10, 60), (20, 80), (60, -40))]), last=2)
    if L == 0:
        part('Line02__hornslits', 'Dark', *[box(-440 - w, -440 + w, p[1] + 60 + h - 4, p[1] + 60 + h + 4, p[2] + 139, p[2] + 142) for h, w in ((-42, 34), (-24, 46), (-6, 52), (12, 50), (30, 42))])
    if L < 2:
        part('Line02__guard', 'Paint', ribbon(s, [s.glacis(-440, 1262)[0] - way * 6, s.glacis(-440, 1262)[0] + (0, 80, 160), p + (0, 118, 166), p + (0, 150, 104), s.glacis(-440, 1562)[0] - way * 4], 46, 8, (1, 0, 0), lod(12, 7, 0, 0)))
    if L == 0:                                                              # their cables, clipped to the armour
        for P_ in ([(-440, 1440), (-470, 1350), (-600, 1310), (-700, 1330), (-790, 1360)], [(-812, 1340), (-880, 1300), (-960, 1290)], [(812, 1340), (880, 1300), (960, 1290)]):
            part('Line02__cables', 'Rubber', rod([s.glacis(*q)[0] + s.glacis(*q)[1] * 7 for q in P_], 9, 6))
    # ---- lifting eyes, cast with a thick foot
    for k, _ in s.BOTH:
        two = [s.hit(s.hull_at, (k * 1500, 2100, z_), (k * -0.70, -0.71, 0)) for z_ in (1745, 1625)]
        up_ = two[0][1] + two[1][1]
        part('telo__lifts', 'Paint', arch(s, two[0][0], two[1][0], 96, 21, lod(10, 6, 4, 4), up_ / np.linalg.norm(up_), lod(9, 6, 4, 4)), last=2)
        if L == 0:
            part('telo__liftfeet', 'Paint', *[turned([(0, -20), (44, -20), (36, 6), (23, 24), (0, 26)], v, m_, 12) for v, m_ in two])
    # ---- the fork that holds the gun on the march, laid up against the glacis; between its feet a short rail
    for k, _ in s.BOTH:
        g = s.Seat(s.glacis(k * 212, 1492))
        part('telo__lockfeet', 'Paint', g.block([(-46, -40), (46, -40), (46, 40), (-46, 40)], -8, 14, 4), last=1)
        if L < 2:
            part('telo__lockfeet', 'Paint', *[g.block([(e - 8, -30), (e + 8, -30), (e + 8, 30), (e - 8, 30)], 10, 54, 12) for e in (-30, 30)])
            part('telo__lockpins', 'Steel', rod([g.at(-46, 0, 36), g.at(46, 0, 36)], 10, 7))
    knee = s.Seat(s.glacis(0, 1688))
    foot = [s.Seat(s.glacis(k * 212, 1492)).at(0, 0, 36) for k in (1, -1)]
    crown_ = knee.at(0, 0, 74)
    part('telo__lock', 'Paint', *[hull_of([v + a_(d) * r for v, r in ((q, 17), (crown_ + a_((np.sign(q[0]) * 34, 0, 0)), 24)) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]) for q in foot], last=2)
    if L < 2:
        part('telo__lock', 'Paint', *[knee.block([(e * 60, -30), (e * 60 + e * 24, 0), (e * 92, 78), (e * 74, 96), (e * 44, 24), (e * 10, -10)], 52, 92) for e in (-1, 1)], knee.block([(-34, -34), (34, -34), (34, 8), (-34, 8)], 48, 96))
        g = s.Seat(s.glacis(0, 1560))
        part('telo__lockrail', 'Paint', g.block([(-150, -9), (150, -9), (150, 9), (-150, 9)], -6, 20))
        g = s.Seat(s.glacis(0, 1388))                                       # the foundry's shield, cast on
        part('telo__castmark', 'Paint', g.block([(-54, 40), (-54, 0), (-34, -38), (0, -58), (34, -38), (54, 0), (54, 40)], -5, 5))

    # ================= over the two men: hatches in two hoods, their periscopes, hinges with springs
    for k, _ in s.BOTH:
        zc = 960.0
        g = s.Seat(s.deck(k * 495, zc))
        n = lod(26, 16, 10, 7)
        oval = lambda a, b: [(a * np.sign(np.cos(t)) * abs(np.cos(t)) ** 0.85, b * np.sign(np.sin(t)) * abs(np.sin(t)) ** 0.85) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]       # noqa: E731,B023
        flip = 1 if g.v[2] > 0 else -1
        part('telo__hatchrims', 'Paint', g.block(oval(272, 214), -30, 12, 10), last=2)
        lid = hull_of([g.at(*q, w) for r, w in ((1.0, 8), (0.985, 22), (0.72, 40), (0.3, 47)) for q in a_(oval(246, 188)) * r])
        part('telo__lids', 'Paint', lid, last=2)
        if L < 2:
            box_ = lambda u0, u1, v0, v1, w0, w1, less=0.0: g.block([(u0, v0 * flip), (u1, v0 * flip), (u1, v1 * flip), (u0, v1 * flip)], w0, w1, less)        # noqa: E731,B023
            part('telo__periscopes', 'Paint', box_(-78, 78, 20, 122, 24, 82, 8))
            part('telo__periscopeglass', 'Lens', g.block([(-62, 122.5 * flip), (62, 122.5 * flip), (62, 124 * flip), (-62, 124 * flip)], 46, 76))
        if L == 0:
            part('telo__lidhandles', 'Paint', arch(s, g.at(-90, -96 * flip, 34), g.at(90, -96 * flip, 34), 42, 9, 6, g.n, 6), rod([g.at(-108, 14 * flip, 62), g.at(-108, 134 * flip, 62), g.at(108, 134 * flip, 62), g.at(108, 14 * flip, 62)], 7, 6))
            e = k * np.sign(g.u[0])
            part('telo__hinges', 'Paint', *[rod([g.at(e * 262, d - 34, 30), g.at(e * 262, d + 34, 30)], 19, 10) for d in (-84, 84)], *[g.block([(e * 180, d - 26), (e * 262, d - 26), (e * 262, d + 26), (e * 180, d + 26)], 16, 44, 6) for d in (-84, 84)],
                 rod([g.at(e * 266, d, 30) for d in (-46, 46)], 26, 12))
        # a ventilator's cover before the hatch on the right, on the left behind it
        p, m = s.deck(*((905, 1330) if k > 0 else (-985, -640)))
        dome = [(0, 24), (120, 24), (128, 34), (126, 52), (104, 70), (52, 78), (0, 80)] if L == 0 else [(0, 24), (126, 30), (110, 68), (0, 80)]
        part('telo__vents', 'Paint', turned(dome, p, m, 24), last=2)
        part('telo__ventfeet', 'Dark', turned([(0, -20), (98, -20), (98, 26), (0, 26)], p, m, 14), last=1)
        if L == 0:
            v = s.Seat((p, m))
            part('telo__ventfeet', 'Paint', *[v.block([(98 * np.cos(t) + 14 * np.cos(q), 98 * np.sin(t) + 14 * np.sin(q)) for q in np.arange(4) * np.pi / 2 + t], -14, 30) for t in np.arange(4) * np.pi / 2 + 0.6])


def deckwork(s, L, part, kind):
    """Behind the turret: the air intake's armoured cover, the engine's doors, fillers, eyes, lamps."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    top = lambda x, z, w=0.0: (lambda q: q[0] + q[1] * w)(s.deck(x, z))     # noqa: E731
    plane = lambda z: float(s.deck(0.0, z)[0][1])                           # noqa: E731
    # ---- the cover: a low box under the turret's bustle, its corners cut
    zs, xs = (-985.0, -1105.0, -1560.0), (470.0, 700.0, 700.0)
    P = [(x, z) for x, z in zip(xs, zs)] + [(600.0, -1640.0)]
    ring = P + [(-x, z) for x, z in P[::-1]]
    part('telo__cover', 'Paint', hull_of([(x, plane(z) - 50, z) for x, z in ring] + [(x * 0.985, 1858 + (z + 985) * 0.045, z) for x, z in ring]))
    if L == 0:
        part('telo__coverbolts', 'Paint', *[stud(s, (x, 1858 + (z + 985) * 0.045, z), (0, 1, 0), 13, 7) for x, z in ((-640, -1160), (640, -1160), (-640, -1540), (640, -1540), (-220, -1590), (220, -1590), (0, -1590))])
    # ---- two doors of grating over the engine in one frame, hinges at their outer edges
    z0, z1, w = -1700.0, -2560.0, 545.0
    frame = s.Plate([(-w, plane(z0), z0), (w, plane(z0), z0), (w, plane(z1), z1), (-w, plane(z1), z1)], (0, 6000, -2000))
    uv = lambda x, z: frame.uv(frame.on(x=x, z=z))                          # noqa: E731
    corner = lambda x0, x1, za, zb: [uv(x0, za), uv(x1, za), uv(x1, zb), uv(x0, zb)]           # noqa: E731
    up = frame.at(0, 0, 1) - frame.at(0, 0, 0)
    part('telo__deckdoors', 'Paint', frame.solid(corner(-w - 45, w + 45, z0 + 40, z1 - 40), -34, 10, [corner(-w, w, z0, z1)] if L < 2 else ()), last=2)
    if L < 3:
        part('telo__grille', 'Paint', frame.solid(corner(-w, w, z0, z1), -30, 5), last=2)
    if L < 2:
        part('telo__deckdoors', 'Paint', *[frame.solid(corner(x - 22, x + 22, z0, z1), 0, 18) for x in (-w + 22, -24, 24, w - 22)], *[frame.solid(corner(-w, w, z - 20, z + 20), 0, 17) for z in (z0 - 20, (z0 + z1) / 2, z1 + 20)])
    if L == 0:
        bars = [x for x in np.linspace(-w + 74, w - 74, 19) if abs(x) > 60]
        part('telo__slats', 'Paint', *[frame.solid(corner(x - 7, x + 7, a, b), 2, 14) for x in bars for a, b in ((z0 - 40, (z0 + z1) / 2 + 20), ((z0 + z1) / 2 - 20, z1 + 40))])
        part('telo__deckhinges', 'Paint', *[t for k, _ in s.BOTH for z in (z0 - 170, z1 + 170) for t in (rod([frame.on(x=k * (w + 8), z=z + e) + up * 22 for e in (-60, 60)], 15, 10), frame.solid(corner(k * (w - 90), k * (w + 60), z - 26, z + 26) if k > 0 else corner(k * (w + 60), k * (w - 90), z - 26, z + 26), 8, 24))])
        part('telo__deckhandles', 'Paint', *[arch(s, frame.on(x=k * 92, z=z + 60) + up * 16, frame.on(x=k * 92, z=z - 60) + up * 16, 40, 9, 6, up, 6) for k, _ in s.BOTH for z in (-1960, -2330)])
        part('telo__deckbolts', 'Paint', *[stud(s, frame.on(x=k * (w + 24), z=z) + up * 10, up, 11, 6) for k, _ in s.BOTH for z in np.linspace(z0, z1, 7)], *[stud(s, frame.on(x=x, z=z1 - 22) + up * 10, up, 11, 6) for x in np.linspace(-430, 430, 5)])
    # ---- on both edges: a filler under a cast hood, another under a cap with a splash plate, a lifting eye, the lamps with their guards
    for k, _ in s.BOTH:
        g = s.Seat(s.deck(k * 800, -2640))
        n = lod(20, 12, 8, 6)
        ringed = lambda r, w, d=0.0: [g.at(r * np.cos(t), r * np.sin(t) * 0.94 + d, w) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]       # noqa: E731,B023
        part('telo__fillers', 'Paint', hull_of(ringed(128, -26) + ringed(122, 26) + ringed(104, 74) + ringed(62, 96)) if L < 2 else hull_of(ringed(126, -26) + ringed(92, 88)), last=2)
        g = s.Seat(s.deck(k * 890, -1960))
        part('telo__caps', 'Paint', turned([(0, -20), (104, -20), (104, 14), (92, 26), (30, 32), (26, 52), (0, 54)] if L == 0 else [(0, -20), (104, -20), (96, 26), (0, 40)], g.o, g.n, 20), last=2)
        if L == 0:
            part('telo__capbars', 'Paint', g.block([(-70, -11), (70, -11), (70, 11), (-70, 11)], 28, 48))
            e = np.linspace(-0.2, np.pi + 0.2, 9)
            part('telo__splash', 'Paint', s.c.strip([g.at(142 * np.cos(t), -142 * np.sin(t) * np.sign(g.v[2]) * -1, 20) for t in e], 70, 7, up=(0, 1, 0)))
        p, q = (s.deck(k * 1040, z)[0] for z in (-2300, -2440))
        part('telo__lifts', 'Paint', arch(s, p, q, 92, 20, lod(10, 6, 4, 4), (0, 1, 0), lod(9, 6, 4, 4)), last=2)
        if L == 0:
            part('telo__liftfeet', 'Paint', *[turned([(0, -20), (42, -20), (34, 6), (22, 24), (0, 26)], v, m, 12) for v, m in (s.deck(k * 1040, z) for z in (-2300, -2440))])
        lamp = a_((k * 1105.0, 1602.0, -2908.0))
        part('telo__rearlamps', 'Paint', turned([(0, -66), (62, -66), (66, -60), (66, 30), (56, 46), (0, 50)] if L == 0 else [(0, -66), (66, -62), (62, 44), (0, 50)], lamp, (0, 0, 1), 18), box(lamp[0] - 24, lamp[0] + 24, lamp[1] - 130, lamp[1] - 40, lamp[2] - 30, lamp[2] + 40), last=2)
        if L < 2:
            part('telo__rearglass', 'Red' if k < 0 else 'Lens', turned([(0, -70), (30, -70), (32, -64), (0, -64)], lamp + (0, 22, 0), (0, 0, 1), 12))
            part('telo__rearslit', 'Lens', box(lamp[0] - 34, lamp[0] + 34, lamp[1] - 34, lamp[1] - 18, lamp[2] - 69, lamp[2] - 64))
        if L < 3:
            for e in (-1, 1):                                               # flat iron bent over it, twice
                a = s.stern(lamp[0] + e * 86, 1440)[0]
                b = s.deck(lamp[0] + e * 86, -2690)[0]
                P = [a + (0, 0, 6), a_((lamp[0] + e * 86, 1560, a[2] - 26)), a_((lamp[0] + e * 86, 1656, -2978)), a_((lamp[0] + e * 86, 1706, -2920)), a_((lamp[0] + e * 86, 1704, -2850)), b - (0, 6, 0)]
                part('telo__rearguard', 'Paint', ribbon(s, P if L < 2 else [P[0], P[2], P[4], P[5]], 32, 8, (1, 0, 0), lod(13, 8, 0, 0)))
            part('telo__rearguard', 'Paint', ribbon(s, [(lamp[0] - 90, 1712, -2886), (lamp[0] + 90, 1712, -2886)], 30, 8, (0, 0, 1)), last=1)


def rear(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    R = s.STERN
    back = (0, 0, -1)
    # ---- the engine's doors, a strap over their joint, hinges with thick eyes
    part('telo__doors', 'Paint', *[box(*sorted((k * 3, k * 414)), 650, 1206, R - 14, R + 4) for k, _ in s.BOTH], last=2)
    part('telo__doorstrap', 'Paint', box(-26, 26, 662, 1258, R - 24, R - 10), last=1)
    if L < 2:
        part('telo__doorhinges', 'Paint', *[t for k, _ in s.BOTH for y in (752, 1118) for t in (box(*sorted((k * 372, k * 492)), y - 46, y + 46, R - 28, R - 2), rod([(k * 444, y - 62, R - 30), (k * 444, y + 62, R - 30)], 20, lod(10, 6, 4, 4)))])
    if L == 0:
        part('telo__doorbolts', 'Paint', *[nut(s, (0, y, R - 24), back, 17, 15) for y in (690, 800, 1080, 1226)], *[nut(s, (k * x, y + e, R - 28), back, 11, 8) for k, _ in s.BOTH for y in (752, 1118) for x, e in ((394, -24), (394, 24), (478, -24), (478, 24))])
        part('telo__doorhandle', 'Paint', rod([(18, 880, R - 20), (18, 886, R - 62), (18, 986, R - 62), (18, 992, R - 20)], 9, 7))
    # ---- shackles, the air cleaners that hang under the overhang, plates that keep the mud from them
    for k, _ in s.BOTH:
        x = k * 542
        if L < 3:
            part('telo__towlugs', 'Paint', *[solid([(R + 4, 690), (R - 70, 676), (R - 92, 640), (R - 84, 604), (R - 40, 590), (R + 40, 590)], x + e - 11, x + e + 11, 'side') for e in lod((-28, 28), (-28, 28), (0,), ())])
        if L < 2:
            part('telo__shackles', 'Paint', rod([(x - 58, 636, R - 54), (x + 58, 636, R - 54)], 19, 10), rod([(x + a, 636 + b, R - 54 - abs(b) * 0.12) for a, b in ((-44, 18), (-50, -40), (-62, -92), (-46, -140), (0, -160), (46, -140), (62, -92), (50, -40), (44, 18))], 17, lod(8, 5, 4, 4)))
        p = (k * 560, 0, -2740)
        can = [(0, 1052), (60, 1052), (112, 1066), (126, 1082), (126, 1160), (134, 1164), (134, 1180), (126, 1184), (126, 1390), (0, 1390)] if L == 0 else [(0, 1052), (112, 1062), (128, 1090), (128, 1390), (0, 1390)]
        part('telo__cleaners', 'Paint', turned(can, p, (0, 1, 0), 22), last=2)
        if L == 0:
            part('telo__cleanerclips', 'Steel', *[t for q in (0.3, 2.4, 4.5) for t in (rod([(p[0] + r * np.sin(q), h, p[2] + r * np.cos(q)) for r, h in ((138, 1230), (142, 1172), (134, 1090), (104, 1052))], 6, 5),)])
        part('telo__sideflaps', 'Paint', solid([(-2965, 1190), (-2965, 1010), (-2930, 960), (-2800, 960), (R + 10, 1010), (R + 10, 1190)], *sorted((k * 768, k * 778)), 'side'), last=2)
        # ---- the exhausts: flat mouths under the edge
        x = k * PIPES[0]
        part('telo__pipes', 'Muffler', hull_of([(x + a * w, y, z) for a in (-1, 1) for w, y, z in ((56, 1366, -2560), (56, 1318, -2560), (86, 1348, -2948), (86, 1306, -2948))]), last=2)
        part('telo__pipemouths', 'Dark', hull_of([(x + a * w, y, z) for a in (-1, 1) for w, y, z in ((78, 1342, -2944), (78, 1312, -2944), (78, 1342, -2950), (78, 1312, -2950))]), last=1)
    # ---- on the rear face: the wrench for the tracks, a sledge hammer, the crank of the engine
    plate = lambda x, y, w=0.0: (lambda q: q[0] + q[1] * w)(s.stern(x, y))  # noqa: E731
    if L < 3:
        a, b = plate(-190, 1496, 24), plate(560, 1456, 24)
        way = (b - a) / np.linalg.norm(b - a)
        n = lod(18, 10, 6, 4)
        part('telo__wrench', 'Steel', turned([(44, -16), (76, -16), (76, 16), (44, 16)] if L < 2 else [(0, -16), (76, -16), (76, 16), (0, 16)], a, back, n), hull_of([p + (0, e * w, d) for p, w in ((a + way * 70, 27), (b, 18)) for e in (-1, 1) for d in (-9, 9)]))
        h0, h1 = plate(-1010, 1452, 30), plate(-560, 1512, 30)
        part('telo__hammer', 'Wood', rod([h0, h1], 17, lod(8, 5, 4, 4)), last=1)
        part('telo__hammerhead', 'Steel', turned([(0, -78), (34, -78), (38, -60), (38, 60), (34, 78), (0, 78)], h0 - (6, 0, 0), (0.15, 1, 0), 8, 8), last=1)
    if L < 2:
        q = [plate(-520, 1408, 26), plate(-370, 1408, 26), plate(-370, 1602, 26), plate(80, 1606, 26)]
        part('telo__crank', 'Steel', rod(q, 13, lod(8, 5, 4, 4)))
    if L == 0:
        part('telo__clamps', 'Paint', *[s.Seat(s.stern(x, y)).block([(-19, -w), (19, -w), (19, w), (-19, w)], -8, h) for x, y, w, h in ((480, 1460, 40, 46), (120, 1480, 40, 44), (-700, 1494, 30, 58), (-900, 1467, 30, 58), (-370, 1500, 24, 48), (-120, 1604, 24, 48))])
        part('telo__wrenchpin', 'Paint', rod([plate(-190, 1496, 0), plate(-190, 1496, 62)], 16, 10))


def stowage(s, L, part, kind):
    """Tools on the right edge of the deck, the rope on the left one, what each crew has tied on."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    top = lambda x, z, w=0.0: (lambda q: q[0] + q[1] * w)(s.deck(x, z))     # noqa: E731
    # ---- right: shovel, axe, pick with its handle, crowbar
    handle = lambda x0, z0, x1, z1, r=17: rod([top(x0, z0, 34), top(x1, z1, 34)], r, lod(8, 5, 4, 4))            # noqa: E731
    part('telo__handles', 'Wood', handle(800, -1290, 830, -1800), handle(1075, -1240, 1100, -1990), handle(985, -1080, 1000, -1730), last=1)
    if L < 2:
        g = s.Seat(s.deck(840, -1840), (0, 0, 1))                           # (the shovel lies on the filler's near side)
        blade = [(-150, -88), (80, -92), (150, -40), (150, 40), (80, 92), (-150, 88)]
        g = s.Seat(s.deck(790, -1180), (0, 0, 1))
        part('telo__blades', 'Steel', hull_of([g.at(*q, w + (10 if abs(q[1]) > 60 else 0)) for q in blade for w in (22, 28)]))
        g = s.Seat(s.deck(985, -1040), (0, 0, 1))
        part('telo__blades', 'Steel', hull_of([g.at(u, v, w) for u, v in ((-34, -40), (34, -40), (34, 40), (-34, 40)) for w in (18, 52)]), hull_of([g.at(u, v, 35 + w) for u, v, h in ((-34, 36, 15), (34, 36, 15), (-74, 150, 3), (66, 150, 3)) for w in (-h, h)]))
        q = [top(1040 + d, z, 34 + h) for d, z, h in ((-120, -2090, -6), (-60, -2068, 14), (10, -2050, 22), (90, -2030, 10), (140, -2004, -14))]
        part('telo__blades', 'Steel', *[hull_of([p + a_((0, e, 0)) * r + a_((0, 0, d)) * r for p, r in ((q[i], w0), (q[i + 1], w1)) for e in (-1, 1) for d in (-1, 1)]) for i, w0, w1 in ((0, 5, 17), (1, 17, 24), (2, 24, 17), (3, 17, 5))])
        part('telo__crowbar', 'Steel', rod([top(1165, z, 30) for z in (-1120, -1700, -2200)], 13, lod(7, 5, 4, 4)))
    if L == 0:
        part('telo__clamps', 'Paint', *[s.Seat(s.deck(x, z)).block([(-24, -15), (24, -15), (24, 15), (-24, 15)], -8, 56) for x, z in ((806, -1420), (826, -1720), (1080, -1400), (1096, -1880), (989, -1260), (998, -1640), (1165, -1300), (1165, -2080))])
    # ---- left: the towing rope along the edge of roof and deck, from the glacis to the tail
    n = lod(22, 11, 6, 5)
    z = np.linspace(1560, -2360, n)
    x = -np.interp(z, (-2360, -1500, -700, 300, 900, 1300, 1560), (1010, 1010, 1060, 1090, 1000, 900, 780))
    line = [top(a, b, 20) for a, b in zip(x, z)]
    low = [s.glacis(-700, 1500)[0] + s.glacis(-700, 1500)[1] * 20, s.glacis(-640, 1330)[0] + s.glacis(-640, 1330)[1] * 20]
    part('telo__cable', 'Steel', rod(low[::-1] + line, 19, lod(8, 6, 4, 4)), last=2)
    if L < 2:
        eye = lambda p, q: loop(s, [p + a_(d) for d in q], 15, lod(7, 5, 4, 4))     # noqa: E731
        e0, e1 = low[1], line[-1]
        part('telo__cableeyes', 'Steel', *eye(e0, [(0, 0, 0), (38, -40, 24), (34, -104, 66), (0, -128, 84), (-34, -104, 66), (-38, -40, 24)]), *eye(e1, [(0, 0, 0), (40, -8, -60), (34, -18, -130), (0, -22, -156), (-34, -18, -130), (-40, -8, -60)]))
    if L == 0:
        part('telo__clamps', 'Paint', *[s.Seat(s.deck(-float(np.interp(-z_, (-900, -300, 700, 1500, 2360), (1000, 1090, 1060, 1010, 1010))), z_)).block([(-34, -13), (34, -13), (34, 13), (-34, 13)], -8, 44) for z_ in (820, 100, -600, -1250, -1850)])
    # ---- spare links for the tracks: on the doors of the engine, as the game's tank has them
    links(s, L, part)
    strap = lambda P, w=30: s.c.strip([a_(p, float) for p in P], w, 5, up=(1, 0, 0))             # noqa: E731
    deck_ = lambda z_: float(s.deck(0, z_)[0][1])                           # noqa: E731
    if kind == 'africa':                                                    # water and fuel for the desert
        y0 = deck_(CAN_Z) + 6
        shape_ = [(-216, -84), (184, -84), (216, -40), (216, 84), (-216, 84)]                    # (its bottom to the left, its handles to the right)
        part('telo__cans', 'Paint', *[solid(s.c.rounded([(x_ + u, CAN_Z - v) for u, v in shape_], 34, lod(3, 1, 0, 0)), y0, y0 + 344, 'flat') for x_ in CANS], last=2)
        part('telo__cancaps', 'Paint', *[box(x_ + 208, x_ + 250, y0 + 82, y0 + 232, CAN_Z + d - 9, CAN_Z + d + 9) for x_ in CANS for d in (-46, 0, 46)],
             *[box(x_ + 204, x_ + 242, y0 + 264, y0 + 318, CAN_Z - 26, CAN_Z + 26) for x_ in CANS], last=1)
        part('telo__canstraps', 'Dark', *[strap([(x_ + e, deck_(CAN_Z + 130) + 10, CAN_Z + 104), (x_ + e, y0 + 351, CAN_Z + 90), (x_ + e, y0 + 351, CAN_Z - 90), (x_ + e, deck_(CAN_Z - 130) + 10, CAN_Z - 104)]) for x_ in CANS for e in (-110, 100)], last=0)
    else:                                                                   # crates of rations and shells, a rolled sheet
        for x_, z_, w, d, h in CRATES[kind]:
            y0 = deck_(z_) + 4
            c0 = lambda e, u, v: (x_ + e[0] * (w / 2 + u), y0 + (h if e[1] else 0) + (v if e[1] else 0), z_ + e[2] * (d / 2 + u))       # noqa: E731,B023
            P = [c0((a, b, e), 0, 0) for a in (-1, 1) for b in (0, 1) for e in (-1, 1)]
            part('telo__crates', 'Wood', hull_of([(p[0], p[1] - (22 if b % 2 == 0 else 22), p[2]) for b, p in enumerate(P)]), last=2)
            if L == 0:
                part('telo__crateboards', 'Wood', *[box(x_ + e * (w / 2 - 34) - 22, x_ + e * (w / 2 - 34) + 22, y0 - 20, y0 + h - 14, z_ - d / 2 - 14, z_ + d / 2 + 14) for e in (-1, 1)])
            if L < 2:                                                       # a rope over it, down to the grating on both sides
                for e in (-1, 1):
                    q_ = x_ + e * w * 0.24
                    a, b, t = z_ + d / 2, z_ - d / 2, y0 + h - 15
                    part('telo__ropes', 'Rope', rod([(q_, deck_(a + 74) + 6, a + 74), (q_, y0 + h * 0.52, a + 12), (q_, t - 8, a + 9), (q_, t, a - 8), (q_, t, b + 8), (q_, t - 8, b - 9), (q_, y0 + h * 0.52, b - 12), (q_, deck_(b - 74) + 6, b - 74)], 8, lod(6, 4, 4, 4)))
                    if L == 0:
                        part('telo__knots', 'Rope', hull_of([a_((q_, t + 4, z_ + 30 * e)) + a_(v) * 17 for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (.6, .6, .6), (-.6, .6, -.6))]))
    # ---- the crew's bags and a roll of canvas on ropes behind the turret (the game's tank has one there too)
    y, z = 2330.0, -1348.0
    n = lod(16, 9, 6, 4)
    ends = 530.0
    q = [(-ends, 0), (-ends + 40, 1), (-250, 1.05), (0, 0.97), (250, 1.04), (ends - 40, 1), (ends, 0)]
    roll = [(0, -ends)] + [(96 * r_, x_) for x_, r_ in ((-ends, 0.72), (-ends + 20, 0.95), (-430, 1.0), (-330, 0.90), (-215, 1.03), (0, 0.98), (215, 1.03), (330, 0.90), (430, 1.0), (ends - 20, 0.95), (ends, 0.72))] + [(0, ends)]
    if L > 1:
        roll = [(0, -ends), (92, -ends), (94, ends), (0, ends)]
    part('vez__roll', 'Canvas', turned(roll, (0, y, z), (1, 0, 0), 16), last=2)
    if L < 2:                                                               # two ropes round it, tied to hooks on the bustle
        for x_ in (-330, 330):
            wall = lambda h: s.hit(s.turret_at, (x_, h, -1700), (0, 0, 1))[0]                     # noqa: E731,B023
            P = [wall(2486) - (0, 0, 8)] + [a_((x_, y + 96 * np.sin(t), z - 96 * np.cos(t))) for t in np.linspace(1.35, -1.9, lod(10, 6, 4, 4))] + [wall(2186) - (0, 0, 8)]
            part('vez__ropes', 'Rope', rod(P, 9, lod(6, 4, 4, 4)))
            if L == 0:
                part('vez__knots', 'Rope', hull_of([a_((x_, y + 44, z - 104)) + a_((a, b, d)) * 19 for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (.6, .6, .6), (-.6, -.6, -.6))]), rod([a_((x_, y + 40, z - 108)), a_((x_ + 16, y - 10, z - 122)), a_((x_ + 22, y - 70, z - 108))], 8, 5))
                part('vez__hooks', 'Paint', *[arch(s, wall(h) + (-24, 0, 0), wall(h) + (24, 0, 0), 26, 7, 6, (0, 0, -1), 5) for h in (2486, 2186)])


def links(s, L, part):
    """Three links of the track, laid flat on the engine's doors."""
    box, turned, hull_of = s.box, s.turned, s.hull_of
    y = lambda z: float(s.deck(0, z)[0][1]) + 22                            # noqa: E731
    X = -250.0
    for i in range(3):
        z = -2085.0 - 154 * i
        slope = (y(z + 70) - y(z - 70)) / 140
        at = lambda x, h, d: (X + x, y(z) + h + d * slope, z + d)           # noqa: E731,B023
        part('telo__links', 'Track', hull_of([at(e * x, h, d) for e in (-1, 1) for x, h, d in ((168, 0, 62), (168, 0, -62), (168, 46, 58), (168, 46, -58))]), last=2)
        if L < 2:                                                           # the chevron on it, the connectors with their horns
            part('telo__links', 'Track', *[hull_of([at(e * x, h, d) for x, d in ((0, 34), (0, -8), (158, -14), (158, -52)) for h in (44, 74)]) for e in (-1, 1)])
            part('telo__links', 'Track', *[hull_of([at(e * x, h, d) for x in (172, 212) for h, d in ((2, 76), (2, 0), (40, 76), (40, 0))]) for e in (-1, 1)])
        if L < 2 and i == 1:                                                # tied down with a rope as well
            part('telo__ropes', 'Rope', *[s.rod([(X + e * 90, y(z_) + h, z_) for z_, h in ((-1960, -12), (-2000, 62), (-2160, 84), (-2320, 84), (-2464, 62), (-2500, -12))], 8, (6, 4)[L]) for e in (-1, 1)])
        if L == 0:
            part('telo__linkpins', 'Steel', *[turned([(0, 0), (13, 0), (13, 5), (0, 6)], at(e * 212, 21, d), (e, 0, 0), 8) for e in (-1, 1) for d in (18, 58)])


def turret(s, L, part, kind):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    gx, gy, gz = s.GUN
    ahead = (0, 0, 1)
    if ('t', L) not in s.CASTS:
        s.CASTS['t', L] = s.turret_net(L)
    part('vez__cast', 'Paint', s.CASTS['t', L])
    part('vez__ring', 'Paint', turned([(0, -40), (884, -40), (884, 24), (0, 24)], (0, s.RING, s.AXIS), (0, 1, 0), 40), last=1)
    # ---- the plate round the gun's opening, with its row of screws
    lean = a_((0, 0.436, 0.900))
    F = s.Plate([(-490, s.RING, 888), (490, s.RING, 888), (0, 2300, 888 - 416 * 0.4844)], (0, 2100, 5000))
    u0, v0 = F.uv((0, s.RING, 888))
    out = lambda w, a, b: [(u0 + x, v0 + v) for x, v in ((-w, a), (w, a), (w, b), (w - 60, b + 44), (-w + 60, b + 44), (-w, b))]                       # noqa: E731
    part('vez__frontplate', 'Paint', F.solid(out(474, 46, 420), -60, 9), last=2)
    if L == 0:
        part('vez__frontbolts', 'Paint', *[turned([(0, -2), (19, -2), (17, 7), (0, 8)], F.at(u0 + x, v, 9), lean, 10) for x, v in [(x, v0 + 72) for x in np.linspace(-430, 430, 8)] + [(k * 452, v0 + v) for k in (-1, 1) for v in (120, 210, 300, 390)]])
    # ---- the shield: a bent plate with round ends that turns with the gun
    R, W = s.SHIELD
    n = lod(16, 10, 6, 4)
    arc = lambda r, a, b: [(gz + r * np.cos(t), gy + r * np.sin(t)) for t in np.linspace(np.radians(a), np.radians(b), n)]        # noqa: E731
    body = [(k * x, y, z) for k in (1, -1) for x, r, a, b in ((W - 62, R, -52, 57), (W - 22, R - 14, -50, 55), (W, R - 48, -46, 52)) for z, y in arc(r, a, b)]
    body += [(k * W, gy + h, gz + 90) for k in (1, -1) for h in (-236, 258)] + [(k * (W - 60), gy + h, gz + 60) for k in (1, -1) for h in (-262, 280)]
    part('predek__shield', 'Paint', hull_of(body))
    # what is between it and the turret turns too and closes the opening
    part('predek__inner', 'Paint', turned([(0, -W + 40), (262, -W + 40), (262, W - 40), (0, W - 40)], (0, gy, gz), (1, 0, 0), 30), last=2)
    if L < 2:                                                               # the ears at its ends, thick as the casting
        part('predek__ears', 'Paint', *[solid([*arc(R + 6, -46, 50), *arc(R - 46, 50, -46)], *sorted((k * (W - 26), k * (W + 14))), 'side') for k in (1, -1)])
    # the collar round the gun: square, its lower corners cut
    six = lambda w, up_, dn, e: [(-w + e, up_), (w - e, up_), (w, up_ - e), (w, -dn * 0.4), (w - e * 1.6, -dn), (-w + e * 1.6, -dn), (-w, -dn * 0.4), (-w, up_ - e)]                      # noqa: E731
    part('predek__collar', 'Paint', hull_of([(x, gy + y, z) for w, u, d, e, z in ((176, 168, 190, 40, gz + 270), (128, 122, 126, 26, gz + 430)) for x, y in six(w, u, d, e)]))
    part('predek__collar', 'Paint', hull_of([(x, gy + y, z) for z in (gz + 400, gz + 520) for x, y in six(116, 112, 112, 26)]))
    if L == 0:
        part('predek__collarbolts', 'Paint', *[turned([(0, -2), (20, -2), (17, 9), (0, 10)], (k * 82, gy + 113, gz + 478), (0, 1, 0), 10) for k in (-1, 1)], *[cone(s, (k * 150, gy + 58, gz + 352), (k * 0.9, 0.1, 0.4), 15, 14) for k in (-1, 1)])
        part('predek__shieldscrews', 'Paint', *[turned([(0, -3), (24, -3), (22, 5), (0, 6)], (x, gy + (R - 3) * np.sin(t), gz + (R - 3) * np.cos(t)), (0, np.sin(t), np.cos(t)), 12) for x, q in ((-330, 34), (330, 34), (-160, 40), (190, 40), (-380, -22), (390, -14)) for t in (np.radians(q),)])
    # the telescope's hole on the right, the machine gun beside the gun on the left
    q = np.radians(np.degrees(np.arcsin((s.SCOPE[1] - gy) / R)))
    d = a_((0, np.sin(q), np.cos(q)))
    p = a_((s.SCOPE[0], gy, gz)) + d * (R - 2)
    part('predek__scope', 'Dark', turned([(0, -3), (25, -3), (25, 3), (0, 3)], p, d, 14), last=1)
    if L == 0:
        part('predek__scoperim', 'Paint', turned([(25, -4), (40, -4), (36, 10), (25, 10)], p, d, 16))
    part('predek__coax', 'Paint', turned([(0, R - 30), (40, R - 30), (34, R + 26), (22, R + 34), (0, R + 34)], (-268, gy + 10, gz), ahead, 14), last=1)
    part('predek__coaxgun', 'Steel', turned([(0, R + 20), (15, R + 20), (15, R + 74), (10, R + 76), (10, R + 92), (5, R + 92), (0, R + 80)], (-268, gy + 10, gz), ahead, 10), last=1)
    if L < 2:                                                               # an eye to lift the shield by
        part('predek__eye', 'Paint', arch(s, (-36, gy + R - 34, gz + 40), (36, gy + R - 34, gz + 40), 74, 14, lod(8, 5, 4, 4), (0, 1, 0), lod(8, 5, 4, 4)))
    # ---- the gun, 75 mm M3
    m = s.LONG
    o = (gx, gy, 0)
    tube = [(0, gz + 470), (88, gz + 470), (88, gz + 540), (80, gz + 548), (78, gz + 700), (70, gz + 1150), (62, m - 400), (57, m - 8), (52, m), (38, m), (38, m - 150), (0, m - 150)] if L == 0 else [(0, gz + 470), (86, gz + 470), (78, gz + 700), (57, m), (38, m), (38, m - 60), (0, m - 60)] if L == 1 else [(0, gz + 470), (84, gz + 470), (57, m), (0, m)]
    part('BARREL02_00__tube', 'Paint', turned(tube, o, ahead, 26))
    part('Mesh01__bore', 'Dark', turned([(0, m - 156), (38.5, m - 156), (38.5, m - 146), (0, m - 146)] if L == 0 else [(0, m - 66), (38, m - 66), (38, m - 56), (0, m - 56)], o, ahead, 16), last=1)

    # ================= the roof: the commander's hatch, a ring that turns, two leaves in it
    x0, z0, top = s.HATCH
    at = (x0, 0, z0)
    P = [(270, top - 50), (404, top - 50), (404, top - 8), (396, top + 2), (322, top + 14), (300, top + 30), (270, top + 30)] if L < 2 else [(0, top - 50), (404, top - 50), (396, top), (300, top + 28), (0, top + 28)]
    part('vez__hatchring', 'Paint', turned(P, at, (0, 1, 0), 40), last=2)
    if L < 2:
        part('vez__hatchfloor', 'Dark', turned([(0, top - 40), (274, top - 40), (274, top - 20), (0, top - 20)], at, (0, 1, 0), 24))
    r = 278.0
    half = lambda k: [(x0 - r * np.sin(t), z0 + k * (4 + (r - 4) * np.cos(t))) for t in np.linspace(-np.pi / 2, np.pi / 2, lod(17, 10, 6, 5))]        # noqa: E731
    # (one leaf to the right, one to the left, hinged on the ring)
    leaf = lambda k: [(x0 + k * (3 + (r - 3) * np.cos(t)), z0 + r * np.sin(t)) for t in np.linspace(-np.pi / 2, np.pi / 2, lod(17, 10, 6, 5))]        # noqa: E731
    dome = lambda P, y: top + 34 - 12 * (np.hypot(P[0] - x0, P[1] - z0) / r) ** 2 + y                                                             # noqa: E731
    for k in (-1, 1):
        q = leaf(k)
        inner_ = [(x0 + (x - x0) * 0.62, z0 + (z - z0) * 0.62) for x, z in q]
        part('Cylinder04__lid', 'Paint', hull_of([(x, top + 6, z) for x, z in q] + [(x, dome((x, z), 0), z) for x, z in q] + [(x, dome((x, z), 2), z) for x, z in inner_]), last=2)
        if L == 0:
            part('Cylinder04__lidhinges', 'Paint', *[t for d in (-92, 92) for t in (rod([(x0 + k * 300, top + 38, z0 + d - 32), (x0 + k * 300, top + 38, z0 + d + 32)], 17, 10), hull_of([(x0 + k * x, y, z0 + d + e * w) for e in (-1, 1) for x, y, w in ((190, top + 28, 17), (190, top + 40, 17), (300, top + 26, 26), (300, top + 50, 26))]))])
            part('Cylinder04__lidhandles', 'Paint', arch(s, (x0 + k * 70, top + 32, z0 - 60), (x0 + k * 70, top + 32, z0 + 60), 40, 8, 7, (0, 1, 0), 6))
    if L < 2:                                                               # the commander's periscope turns in one leaf; the pintle for a machine gun stands on the ring, empty
        part('Cylinder04__periscope', 'Paint', hull_of([(x0 + 120 + a * 62, y, z0 + d) for a in (-1, 1) for y, d in ((top + 24, 96), (top + 24, 190), (top + 92, 104), (top + 92, 182))]))
        part('Cylinder04__periscopeglass', 'Lens', box(x0 + 72, x0 + 168, top + 50, top + 86, z0 + 184, z0 + 189))
        t = 2.5
        p = a_((x0 + 366 * np.sin(t), top - 6, z0 + 366 * np.cos(t)))
        part('vez__pintle', 'Paint', turned([(0, 0), (52, 0), (48, 16), (34, 24), (30, 108), (36, 114), (36, 128), (19, 128), (19, 100), (0, 100)] if L == 0 else [(0, 0), (50, 0), (32, 30), (34, 126), (0, 126)], p, (0, 1, 0), 14))
    if L == 0:
        part('vez__hatchbolts', 'Paint', *[cone(s, (x0 + 366 * np.sin(t), top - 1, z0 + 366 * np.cos(t)), (0, 1, 0), 13, 10) for t in np.arange(9) * 2 * np.pi / 9 + 0.35])
        t = 5.4
        p = a_((x0 + 372 * np.sin(t), top, z0 + 372 * np.cos(t)))
        part('vez__hatchcatch', 'Paint', hull_of([p + (a * 24, h, b * 14) for a in (-1, 1) for b in (-1, 1) for h in (-10, 46)]))

    def scope(x, z, turn=0.0):
        """A periscope under its little hood."""
        g = s.Seat(s.crown(x, z))
        ca, sa = np.cos(turn), np.sin(turn)
        fwd = 1 if g.v[2] > 0 else -1
        q = lambda P: [(u * ca - v * fwd * sa, (u * sa + v * fwd * ca)) for u, v in P]            # noqa: E731
        part('vez__scopebases', 'Paint', turned([(0, -14), (128, -14), (128, 8), (114, 18), (0, 20)] if L == 0 else [(0, -14), (126, -14), (114, 18), (0, 20)], g.o, g.n, 22), last=1)
        if L < 2:
            part('vez__scopes', 'Paint', hull_of([g.at(*p_, w) for P_, w in ((q([(-80, -40), (80, -40), (80, 58), (-80, 58)]), 14), (q([(-74, -30), (74, -30), (74, 50), (-74, 50)]), 74)) for p_ in P_]))
            part('vez__scopeglass', 'Lens', hull_of([g.at(*p_, w) for P_, w in ((q([(-60, 50), (60, 50), (60, 60), (-60, 60)]), 34), (q([(-60, 46), (60, 46), (60, 56), (-60, 56)]), 66)) for p_ in P_]))
        if L == 0:
            part('vez__scopebolts', 'Paint', *[stud(s, g.at(112 * np.cos(t), 112 * np.sin(t), 14), g.n, 9, 6) for t in np.arange(8) * np.pi / 4])
    scope(430, 330)
    scope(-420, 180)
    # the ventilator's cover, the lamp the commander can turn, the vane he sights along
    p, m = s.crown(30, 40)
    part('vez__vent', 'Paint', turned([(0, 10), (150, 10), (164, 20), (164, 34), (140, 56), (70, 66), (0, 68)] if L == 0 else [(0, 10), (160, 14), (144, 54), (0, 66)], p, m, 26), last=2)
    part('vez__ventfoot', 'Dark', turned([(0, -14), (126, -14), (126, 14), (0, 14)], p, m, 16), last=1)
    if L < 2:
        p, m = s.crown(-150, 400)
        o_ = p + (0, 134, 0)
        part('vez__spotlight', 'Paint', turned([(0, -14), (46, -14), (42, 12), (16, 20), (14, 76), (0, 76)], p, m, 12), turned([(0, -74), (26, -72), (52, -44), (72, -6), (78, 24), (72, 28), (66, 20), (0, 20)] if L == 0 else [(0, -72), (54, -42), (76, 22), (0, 22)], o_, (-0.15, 0.10, 1), 18))
        part('vez__spotglass', 'Lens', turned([(0, 18), (68, 18), (50, 28), (0, 32)], o_, (-0.15, 0.10, 1), 16))
        g = s.crown(610, 430)[0]
        part('vez__vane', 'Paint', hull_of([(g[0] + a * 4, y, g[2] + d) for a in (-1, 1) for y, d in ((g[1] - 26, -44), (g[1] - 26, 26), (g[1] + 128, -26), (g[1] + 134, -10))]))
    if L == 0:
        part('vez__spotguard', 'Paint', rod([o_ + (-52, 30, -46), o_ + (-62, -20, -40), o_ + (-26, -64, -10)], 7, 5), rod([o_ + (52, 30, -46), o_ + (62, -20, -40), o_ + (26, -64, -10)], 7, 5))
    # the aerial's foot on the bustle, the rod in it
    p, m = s.crown(*AERIAL)
    foot = [(0, -14), (74, -14), (74, 10), (58, 20), (36, 24), (36, 40), (44, 46), (44, 60), (30, 68), (42, 76), (42, 88), (28, 96), (39, 104), (39, 116), (26, 124), (30, 132), (26, 156), (10, 168), (0, 168)] if L == 0 else [(0, -14), (70, -14), (40, 30), (38, 120), (12, 166), (0, 168)]
    part('vez__aerialfoot', 'Rubber', turned(foot, p, (0, 1, 0), 14), last=2)
    part('vez__aerial', 'Steel', turned([(0, 150), (7, 150), (5, 900), (2.5, 1900), (0, 1900)] if L < 2 else [(0, 150), (8, 150), (3, 1900), (0, 1900)], p, (0, 1, -0.05), 5), last=2)
    # ---- eyes to lift the turret: two on its corners behind, one ahead of the hatch
    for k in (-1, 1):
        q, m = s.hit(s.turret_at, (k * 1500, 2190, -860), (-k, 0, 0))
        up_ = a_((0, 1.0, 0))
        part('vez__lifts', 'Paint', arch(s, q + up_ * 62, q - up_ * 62, 74, 21, lod(10, 6, 4, 4), m * (1, 0, 1), lod(9, 6, 4, 4)), last=2)
        if L == 0:
            part('vez__liftfeet', 'Paint', *[turned([(0, -20), (40, -20), (30, 8), (0, 18)], q + up_ * e * 62, m, 12) for e in (-1, 1)])
        q, m = s.crown(k * 300, 452)
        part('vez__lifts', 'Paint', arch(s, s.crown(k * 300, 500)[0], s.crown(k * 300, 390)[0], 62, 17, lod(8, 5, 4, 4), (0, 1, 0), lod(8, 5, 4, 4)), last=1)
    # ---- the pistol port in the left wall
    q, m = s.cheek(2250, -38, -1)
    g = s.Seat((q, m), (0, 0, 1))
    part('vez__port', 'Paint', g.block(s.c.rounded([(-94, -72), (94, -72), (94, 72), (-94, 72)], 40, lod(4, 2, 0, 0)), -30, 34, 10), last=2)
    if L == 0:
        part('vez__porthinge', 'Paint', rod([g.at(-60, -86, 22), g.at(60, -86, 22)], 17, 10), *[g.block([(e * 44 - 16, -88), (e * 44 + 16, -88), (e * 44 + 16, -30), (e * 44 - 16, -30)], 26, 44, 5) for e in (-1, 1)])
    # hooks and foundry seams along the bustle
    if L == 0:
        for k in (-1, 1):
            part('vez__loops', 'Paint', *[arch(s, p_ - m_ * 0 + a_((0, 0, 24)), p_ + a_((0, 0, -24)), 26, 7, 5, m_ * (1, 0, 1), 5) for p_, m_ in (s.hit(s.turret_at, (k * 1500, 2480, z_), (-k, 0, 0)) for z_ in (-640, -400, -160))])

    # the machine gun beside the driver
    tube = [(0, 60), (22, 60), (22, 96), (18, 100), (18, 372), (24, 378), (24, 402), (10, 402), (10, 390), (0, 390)] if L == 0 else [(0, 60), (20, 60), (20, 402), (0, 402)]
    part('BARREL01_00__sleeve', 'Steel', turned(tube, s.MG, ahead, 14))


def gear(s, L, part, kind):
    """The wheels, each about its axle; X from the tank's middle, for the right hand side."""
    turned, solid, hull_of, rod = s.turned, s.solid, s.hull_of, s.rod
    lod = lambda *v: v[L]                                                   # noqa: E731
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    W, RIM = s.WHEEL, 203.0
    n0 = lod(36, 22, 13, 9)
    a, b = s.MIDDLE - 114, s.MIDDLE + 114
    turn = np.arange(5) * 2 * np.pi / 5
    # ---- the road wheels: cast with five spokes, one sees through between them
    if L < 2:
        part('ROA__tyres', 'Rubber', turned([(RIM, a + 4), (W - 12, a), (W, a + 12), (W, b - 12), (W - 12, b), (RIM, b - 4)] if L == 0 else [(RIM, a), (W, a), (W, b), (RIM, b)], O, X, 16, n0))
        part('ROA__rim', 'Wheel', turned([(178, a + 16), (RIM + 1, a + 16), (RIM + 1, b - 14), (190, b - 14), (178, b - 24)], O, X, 16, n0))
        part('ROA__spokes', 'Wheel', *[hull_of([(x, r * np.cos(q) - e * w * np.sin(q), r * np.sin(q) + e * w * np.cos(q)) for e in (-1, 1) for r, x, w in ((46, b - 34, 27), (46, a + 60, 27), (184, b - 40, 40), (184, a + 70, 40), (120, b - 52, 24), (120, a + 64, 24))]) for q in turn + 0.2])
        part('ROA__hub', 'Wheel', turned([(0, a + 30), (62, a + 30), (66, b - 44), (62, b - 16), (54, b - 8), (0, b - 8)], O, X, 16, lod(18, 12, 0, 0)))
        if L == 0:
            part('ROA__ribs', 'Wheel', *[hull_of([(x, r * np.cos(q) - e * w * np.sin(q), r * np.sin(q) + e * w * np.cos(q)) for e in (-1, 1) for r, x, w in ((60, b - 14, 5), (180, b - 30, 5), (60, b - 40, 8), (180, b - 44, 8))]) for q in turn + 0.2])
    part('ROA__far', 'Rubber', turned([(0, a), (W, a), (W, b), (0, b)], O, X, 16, n0), first=2)

    # ---- the sprocket: two toothed plates on a drum
    many = 13
    r0, r1 = 286.0, s.SPROCKET
    at = lambda i, d: np.radians(i * 360 / many + d)                        # noqa: E731
    teeth = lambda *q: [(r * np.sin(at(i, d)), r * np.cos(at(i, d))) for i in range(many) for r, d in q]             # noqa: E731
    gap = ((r0 - 2, -11.0), (r0 + 14, -8.0), (r1 - 14, -3.9), (r1 - 1, -1.9), (r1 - 1, 1.9), (r1 - 14, 3.9), (r0 + 14, 8.0), (r0 - 2, 11.0)) if L == 0 else ((r0, -9.6), (r1, -3.4), (r1, 3.4), (r0, 9.6))
    x0, x1 = s.MIDDLE - 172, s.MIDDLE + 172
    if L < 2:
        part('SPR__disc', 'Wheel', solid(teeth(*gap), x1 - 13, x1 + 13, 'side'))
        part('SPR__ring', 'Wheel', solid(teeth(*gap) if L == 0 else teeth((r0, -9.6), (r1, 0), (r0, 9.6)), x0 - 13, x0 + 13, 'side'))
        part('SPR__drum', 'Wheel', turned([(0, x0), (214, x0), (214, x0 + 40), (184, x0 + 70), (184, x1 - 60), (208, x1 - 30), (208, x1), (0, x1)], O, X, 16, lod(28, 16, 10, 8)))
    else:
        part('SPR__disc', 'Wheel', solid(s.circle(0, 0, 330, lod(0, 0, 16, 11)), x0, x1 + 13, 'side'))
    hub = [(0, x1 + 8), (196, x1 + 8), (192, x1 + 18), (176, x1 + 22), (110, x1 + 22), (104, x1 + 30), (64, x1 + 34), (0, x1 + 35)]
    part('SPR__hub', 'Wheel', turned(hub if L == 0 else [(0, x1 + 8), (194, x1 + 8), (178, x1 + 22), (0, x1 + 34)], O, X, 16, lod(30, 18, 10, 8)))
    if L == 0:
        part('SPR__bolts', 'Wheel', *[t for q in np.arange(9) * 2 * np.pi / 9 + 0.12 for t in (nut(s, (x1 + 22, 146 * np.cos(q), 146 * np.sin(q)), X, 21, 14), turned([(0, 0), (10, 0), (8, 26), (0, 28)], (x1 + 22, 146 * np.cos(q), 146 * np.sin(q)), X, 6))])
        part('SPR__ringbolts', 'Wheel', *[nut(s, (x1 + 13, 240 * np.cos(q), 240 * np.sin(q)), X, 15, 11) for q in np.arange(many) * 2 * np.pi / many])

    # ---- the idler: a pressed disc with shallow ribs, a round cap
    r = s.IDLER
    face = [(0, a + 10), (r - 20, a + 10), (r - 8, a), (r, a + 8), (r, b - 8), (r - 8, b), (r - 22, b), (r - 30, b - 24), (r - 60, b - 34), (110, b - 16), (0, b - 16)] if L == 0 else [(0, a), (r, a), (r, b), (r - 24, b), (r - 40, b - 32), (110, b - 16), (0, b - 16)]
    part('IDL__disc', 'Wheel', turned(face if L < 2 else [(0, a), (r, a), (r, b), (0, b)], O, X, 16, lod(38, 22, 13, 10)))
    if L < 2:
        part('IDL__hub', 'Wheel', turned([(0, b - 20), (86, b - 20), (80, b + 6), (66, b + 20), (60, b + 44), (46, b + 52), (0, b + 54)] if L == 0 else [(0, b - 20), (84, b - 20), (62, b + 40), (0, b + 54)], O, X, 16, lod(24, 14, 8, 8)))
    if L == 0:
        part('IDL__ribs', 'Wheel', *[hull_of([(x, q_ * np.cos(q) - e * w * np.sin(q), q_ * np.sin(q) + e * w * np.cos(q)) for e in (-1, 1) for q_, x, w in ((92, b - 6, 11), (226, b - 26, 11), (92, b - 22, 17), (226, b - 40, 17))]) for q in np.arange(6) * np.pi / 3 + 0.2])
        part('IDL__bolts', 'Wheel', *[nut(s, (b + 8, 72 * np.cos(q), 72 * np.sin(q)), X, 10, 9) for q in np.arange(6) * np.pi / 3 + 0.3])
