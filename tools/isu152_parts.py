"""The list of parts of the ISU-152 (tools/isu152_source.py has its measures and explains the axes; X right, Y up, Z ahead, mm)."""
import numpy as np

from panther_parts import block, bow as handle, loop, tube
from panzer3_parts import raised
from panzer3j_parts import cone, nut
from sdkfz222_kit import skin

a_ = np.array
DRUMS = {'nadrz': (-1, -339, -1384), 'nadrz01': (-1, -1392, -2440), 'nadrz02': (1, -339, -1384), 'nadrz03': (1, -1392, -2440)}      # side, Z from, to
DRUM = 1398.0, 1500.0, 178.0                             # X, Y of their axis, radius
ARMS = {1: (121, 122, 123, 124, 125, 126), -1: (85, 120, 110, 114, 119, 113)}      # the game's inner discs, now the swing arms: the right ones and the left ones from ahead
ROLLERS = {1: ('09', '10', '11'), -1: ('20', '17', '14')}
HATCHES = ((800.0, 1190.0, 285.0), (-470.0, 1500.0, 265.0))      # the round ones on the roof: X, Z, radius
VENT = (90.0, 800.0)
SCOPES = ((850.0, 1190.0, 1), (-470.0, 1560.0, 1), (-560.0, 420.0, -1), (330.0, 330.0, 0))      # the periscopes: X, Z; 1 on a hatch, -1 looks behind
STUBS = (1190.0, 1345.0, -2560.0)                        # the exhausts
GRILLES = ((470.0, 900.0, -1500.0, -640.0),)
HOOD = (820.0, -2440.0, -1720.0)                         # the raised housing before the rear edge: half its width, Z
ROUNDS = ((-325.0, 1130.0), (290.0, 1130.0))             # the round hatches in the rear plate: X, Y
# the gun's shield from the side, level: Z, Y
BRAKE = 96.0, 154.0                                     # radii of the muzzle brake
SHIELD = [(2700, 1450), (2745, 1428), (3200, 1420), (3345, 1424), (3425, 1452), (3462, 1505), (3484, 1640), (3474, 1735), (3405, 1840), (3300, 2010), (3228, 2130), (3110, 2272), (3035, 2338), (2950, 2368), (2760, 2330), (2700, 2304)]      # (its rear edge lower than the real one: with the gun down it would come through the sheet)


def strip(s, T, p, q, wide, w0, w1):
    """A flat bar on the plate T from the point p to the point q."""
    a, b = a_(T.uv(p)), a_(T.uv(q))
    d = (b - a) / np.linalg.norm(b - a)
    n = a_((-d[1], d[0])) * wide / 2
    return T.solid([a - n, b - n, b + n, a + n], w0, w1)


def disc(s, T, p, P, n):
    """A turned part standing on the plate T at the point p."""
    return s.turned(P, p, T.at(0, 0, 1) - T.at(0, 0, 0), 16, n)


def scope(s, L, x, y, z, tall):
    """A periscope that can be turned, under its armoured cap."""
    n = (12, 8, 6, 4)[L]
    h = 74 if tall else 46
    out = [s.turned([(0, -20), (74, -20), (74, 12), (58, 18), (58, h), (0, h)], (x, y, z), (0, 1, 0), 12, n)]
    out.append(block(s, (x, y + h - 4, z), (0, 0, 1), (-48, 48), (0, 46), (-40, 52)))
    return out


def shell(s, z0, z1, t0, t1, r0, r1, n, at):
    """A piece of a tube's wall about the gun's axis, between two angles (from above, to the right)."""
    x, y = at
    return skin(s, [[(x + r * np.sin(t), y + r * np.cos(t), z) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))] for t in np.linspace(t0, t1, n + 1)])


def hull(s, L, part):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, F = s.TUB, s.FENDER
    both = lambda how: [x for k, _ in s.BOTH for x in how(k)]               # noqa: E731
    drive = s.DRIVE[0]

    # ================= plates: the tub, narrower behind, where the housings of the final drives stand beside it
    part('telo__tub', 'Paint', solid([s.GLACIS_TOP, s.NOSE, s.CHIN, (drive, s.FLOOR), (drive, F)], -B, B, 'side'),
         solid([(drive + 5, F), (drive + 5, s.FLOOR), s.HEEL, s.TAIL, (s.stern_z(F), F)], -610, 610, 'side'),
         *both(lambda k: [solid([(drive + 5, F), (drive + 5, 820), (s.TAIL[0], s.TAIL[1]), (s.stern_z(F), F)], *sorted((k * 605, k * 768)), 'side')]))
    t = np.linspace(0, 2.25, lod(12, 8, 6, 4))
    house = [(drive + 300, 870), (drive + 300, 380), *[(drive + 40 - 570 * np.sin(q), 640 - 330 * np.cos(q)) for q in t]]
    part('telo__drives', 'Paint', *both(lambda k: [solid(house, *sorted((k * 606, k * 872)), 'side')]), last=2)
    if L == 0:
        part('telo__drivebolts', 'Paint', *both(lambda k: [nut(s, (k * 872, s.DRIVE[1] + 262 * np.cos(q), drive + 262 * np.sin(q)), (k, 0, 0), 13, 11) for q in np.arange(14) * np.pi / 7]))
    y0, y1 = s.DECK, F - 6
    part('telo__engine', 'Paint', hull_of([(k * s.deck_x(y), y, z) for k in (1, -1) for y in (y0, y1) for z in (-300, s.stern_z(y))]))

    # ================= the fenders
    up = [(z, y) for z, y in s.WING]
    if L > 1:
        up = [up[i] for i in (0, 1, 3, 5, 6)]
    e = 13
    low = [(z - (0 if i in (0, 1) else e * 0.6), y - e) for i, (z, y) in enumerate(up)]
    part('telo__wing', 'Paint', *both(lambda k: [solid([*up, *low[::-1]], *sorted((k * (B - 6), k * s.OUTER)), 'side')]))
    front = [(2590, F - 4), *[(z, y - 8) for z, y in s.WING[1:-1]], (3586, 926), s.NOSE]      # what closes the front guard towards the hull
    part('telo__gusset', 'Paint', *both(lambda k: [solid(front if L < 2 else [front[i] for i in (0, 2, 4, 6, 7)], *sorted((k * (B + 1), k * (B + 13))), 'side')]))
    if L < 3:                                                               # the edge that is bent down, and the strip that stiffens the front
        deep = [(z - (0 if i in (0, 1) else 40), y - 52) for i, (z, y) in enumerate(up)]
        part('telo__lips', 'Paint', *both(lambda k: [solid([*[(z, y - 3) for z, y in up], *deep[::-1]], *sorted((k * (s.OUTER - 9), k * (s.OUTER + 3))), 'side')]))
    P = s.STERNPLATE
    q = lambda k, *p: [P.uv((k * x, y, s.stern_z(y))) for x, y in p]        # noqa: E731
    part('telo__flap', 'Paint', *both(lambda k: [P.solid(q(k, (770, 1212), (770, 862), (1470, 855), (1500, 880), (1537, 1180), (1537, F)), -4, 9)]))
    if L < 2:                                                               # ribs under the fenders, the stays of the front guards
        part('telo__stays', 'Paint', *both(lambda k: [hull_of([(k * x, y, z + e) for x, y in ((B - 4, F - 12), (B - 4, F - 150), (B + 420, F - 12)) for e in (-6, 6)]) for z in (1500, 700, -120, -960, -1500, -2300)]))
    if L == 0:
        bolts = both(lambda k: [nut(s, (k * x, np.interp(z, *zip(*s.WING)), z), (0, 1, np.interp(z, (2800, 3500), (0, 1.1))), 11, 7) for x in (850, 1180, 1490) for z in (2210, 2740)])
        bolts += both(lambda k: [nut(s, (k * (s.OUTER + 3), F - 24, z), (k, 0, 0), 9, 6) for z in range(-2700, 2700, 450)])
        bolts += both(lambda k: [disc(s, P, (k * x, y, s.stern_z(y)), [(0, 8), (12, 8), (10, 16), (0, 16)], 6) for x, y in ((820, 1180), (1150, 1180), (1490, 1180), (800, 1000), (800, 900))])
        part('telo__wingbolts', 'Paint', *bolts)
    # the tool box on the left one
    x0, x1, y0, z0, z1 = -1430, -950, F - 8, 2790, 3030
    part('telo__box', 'Paint', box(x0, x1, y0, 1338, z0, z1))
    part('telo__lid', 'Paint', box(x0 - 7, x1 + 7, 1334, 1362, z0 - 7, z1 + 7), last=2)
    if L == 0:
        part('telo__latches', 'Paint', *[box(x - 16, x + 16, 1290, 1345, z1 - 2, z1 + 13) for x in (-1320, -1060)], *[loop(s, [(x - 14, 1290, z1 + 9), (x + 14, 1290, z1 + 9), (x + 14, 1262, z1 + 12), (x - 14, 1262, z1 + 12)], 4, 5) for x in (-1320, -1060)],
             rod([(-1235, 1296, z1 - 3), (-1235, 1300, z1 + 22), (-1145, 1300, z1 + 22), (-1145, 1296, z1 - 3)], 6, 5))

    # ================= between hull and track: rollers, arms, what they strike against
    n = lod(24, 14, 10, 6)
    y, R = s.ROLLERS[1], s.ROLLER
    for k, _ in s.BOTH:
        X = (k, 0, 0)
        for name, z in zip(ROLLERS[k], s.ROLLERS[0]):
            name, O = 'Cylinder' + name, (0, y, z)
            rim = [(0, 1352), (118, 1352), (126, 1340), (R, 1340), (R, 1448), (R - 8, 1455), (134, 1455), (126, 1428), (0, 1424)] if L == 0 else [(0, 1345), (R, 1345), (R, 1455), (132, 1455), (118, 1428), (0, 1428)] if L < 3 else [(0, 1345), (R, 1345), (R, 1452), (0, 1452)]
            part(name + '__rim', 'Wheel', turned(rim, O, X, 14, n))
            part(name + '__inner', 'Wheel', turned([(0, 970), (R, 970), (R, 1080), (0, 1080)], O, X, 14, lod(16, 10, 8, 6)), turned([(62, B - 6), (62, 1360), (0, 1360), (0, B - 6)][::-1], O, X, 10, lod(10, 6, 6, 6)), last=1)
            part(name + '__hub', 'Wheel', turned([(0, 1420), (72, 1420), (70, 1462), (56, 1480), (0, 1482)], O, X, 12, lod(14, 8, 6, 6)), last=2)
            if L == 0:
                part(name + '__ribs', 'Wheel', *[hull_of([(k * x, y + r * np.cos(q) + e * np.sin(q), z + r * np.sin(q) - e * np.cos(q)) for r, x in ((66, 1420), (66, 1452), (136, 1420), (136, 1450)) for e in (-7, 7)]) for q in np.arange(8) * np.pi / 4])
                part(name + '__bolts', 'Wheel', *[nut(s, (k * 1478, y + 38 * np.cos(q), z + 38 * np.sin(q)), X, 8, 8) for q in np.arange(5) * 2 * np.pi / 5])
        for number, z in zip(ARMS[k], s.ROAD):
            name = 'Rectangle%d' % number
            hub, bar = s.AXLE - s.GROUND + s.DOWN, 545.0
            zb = z + 292
            t = np.linspace(-np.pi / 2, np.pi / 2, lod(7, 4, 3, 3)) + np.arctan2(bar - hub, zb - z)
            arm = [(c_ + r * np.cos(p + h), y_ + r * np.sin(p + h)) for c_, y_, r, h in ((zb, bar, 88, 0), (z, hub, 66, np.pi)) for p in t]
            part(name + '__arm', 'Paint', solid(arm, *sorted((k * 868, k * 938)), 'side'), last=1)
            part(name + '__boss', 'Paint', turned([(0, B - 6), (112, B - 6), (112, 862), (96, 872), (96, 950), (80, 960), (0, 960)] if L == 0 else [(0, B - 6), (110, B - 6), (96, 955), (0, 955)], (0, bar, zb), X, 12, lod(16, 10, 6, 6)), last=1)
            if L == 0:
                part(name + '__bossbolts', 'Paint', *[nut(s, (k * 959, bar + 58 * np.cos(q), zb + 58 * np.sin(q)), X, 11, 10) for q in np.arange(6) * np.pi / 3])
    if L < 2:
        part('telo__bumps', 'Paint', *both(lambda k: [hull_of([(k * (B + x), y_, z + e * h) for x, y_, h in ((-4, 800, 74), (60, 800, 60), (112, 760, 46), (112, 700, 46), (-4, 640, 74)) for e in (-1, 1)]) for z in s.ROAD]))
        z, y = s.FRONT
        part('telo__idlerarms', 'Paint', *both(lambda k: [turned([(0, B - 6), (150, B - 6), (150, 850), (104, 880), (104, 1000), (0, 1000)], (0, y, z - 40), (k, 0, 0), 14, lod(18, 10, 8, 6)),
                                                          hull_of([(k * x, y + v, z + w) for x in (B - 6, B + 46) for v, w in ((150, -60), (110, -330), (-120, -330), (-150, -60), (0, 110))])]))


def bow(s, L, part):
    """The hull's front: glacis, the lower plate with its hooks, spare links of the track."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    G, N = s.GLACIS, s.LOWER
    g = lambda x, z: G.uv((x, s.glacis_y(z), z))                            # noqa: E731
    ny = lambda y: np.interp(y, (s.CHIN[1], s.NOSE[1]), (s.CHIN[0], s.NOSE[0]))      # noqa: E731
    low = lambda x, y: (x, y, ny(y))                                        # noqa: E731
    part('telo__beam', 'Paint', G.solid([g(-796, 2560), g(796, 2560), g(796, 2962), g(-796, 2962)], -5, 34), *([G.solid([g(x0, 2790), g(x1, 2790), g(x1, 2985), g(x0, 2985)], 0, 52) for x0, x1 in ((-796, -640), (700, 796))] if L < 2 else []), last=2)
    if L < 2:
        part('telo__rib', 'Paint', G.solid([g(-381, 2920), g(423, 2920), g(423, 2932), g(-381, 2932)], 30, 76), *([rod([G.at(*g(21, 2926), w) for w in (30, 96)], 9, 6)] if L == 0 else []))
    # the tow hooks
    hooks = []
    for x in (477, -434):
        T, (u, v) = N, N.uv(low(x, 640))
        hooks.append(T.solid(s.c.rounded([(u - 74, v + 118), (u - 60, v - 40), (u + 60, v - 40), (u + 74, v + 118)], 34, lod(3, 1, 0, 0)), -3, 26))
        if L < 3:
            P = [T.at(u, v + b, w) for b, w in ((96, 10), (88, 66), (40, 92), (-40, 96), (-118, 92), (-158, 66), (-170, 30))]
            hooks.append('sweep(rect2d(%s,%s),%s,up=(0,1,0))' % (s.f(40), s.f(44), s.c.pts(P if L == 0 else P[::2])) if L < 2 else hull_of([T.at(u + a, v + b, w) for a in (-24, 24) for b, w in ((100, 0), (90, 90), (-120, 100), (-140, 20))]))
        if L == 0:
            hooks.append(rod([T.at(u - 46, v + 84, 52), T.at(u + 46, v + 84, 52)], 17, 8))
    part('telo__hooks', 'Paint', *hooks)
    if L < 3:
        lugs = [N.solid([(u - 28, v - 22), (u + 28, v - 22), (u + 28, v + 22), (u - 28, v + 22)], -3, lod(30, 24, 20, 0)) for u, v in (N.uv(low(x, y)) for y, X in ((822, (735, 274, 112, -51, -216, -680)), (452, (730, 289, 127, -33, -212, -675))) for x in X)]
        part('telo__lugs', 'Paint', *lugs, last=1)
        # halves of links: pins upright, their horns ahead; one of them hangs askew
        links, horns, pins = [], [], []
        for i, x in enumerate((712, 275, 112, -51, -214, -690)):
            u, v = N.uv(low(x, 637))
            tilt = np.radians((2, 0, 1, -1, 0, -3)[i])
            turn = lambda a, b: (u + a * np.cos(tilt) - b * np.sin(tilt), v + a * np.sin(tilt) + b * np.cos(tilt))      # noqa: E731,B023
            half = 172
            if L == 0:
                e = [-half, -100, -34, 34, 100, half]
                q = [p for j in range(5) for p in ((78 if j % 2 else 58, e[j]), (78 if j % 2 else 58, e[j + 1]))] + [p for j in range(4, -1, -1) for p in ((-58 if j % 2 else -78, e[j + 1]), (-58 if j % 2 else -78, e[j]))]
            else:
                q = [(76, -half), (76, half), (-76, half), (-76, -half)]
            links.append(N.solid([turn(*p) for p in q], 8, 40))
            links += [N.solid([turn(a, b) for a, b in ((-52, y - 9), (52, y - 9), (52, y + 9), (-52, y + 9))], 36, 56) for y in (-130, -78, 78, 130)] if L == 0 else []
            horns.append(hull_of([N.at(*turn(a, b), w) for a, b, w in ((-50, -34, 34), (50, -34, 34), (50, 34, 34), (-50, 34, 34), (-24, -17, 92), (24, -17, 92), (24, 17, 92), (-24, 17, 92), (-9, -8, 124), (9, -8, 124), (9, 8, 124), (-9, 8, 124))]))
            if L == 0:
                pins.append(rod([N.at(*turn(68, b), 24) for b in (-half - 16, half + 16)], 13, 6))
        part('telo__noselinks', 'Track', *links)
        part('telo__nosehorns', 'Track', *horns)
        part('telo__nosepins', 'Track', *pins)
    if L == 0:                                                              # welds
        w = lambda *P: rod(P, 9, 5)                                         # noqa: E731
        B = s.TUB
        part('telo__welds', 'Paint', w((-B, s.NOSE[1], s.NOSE[0] - 3), (B, s.NOSE[1], s.NOSE[0] - 3)), *[w((k * (B - 1), s.NOSE[1], s.NOSE[0] - 4), (k * (B - 1), s.CHIN[1], s.CHIN[0] - 4)) for k in (1, -1)],
             *[w((k * p[0], p[1] - 2, p[2]), (k * r[0], r[1] + 2, r[2])) for k in (1, -1) for p, r in ((s.A1, s.A0), (s.B1, s.B0), (s.C1, s.C0))], w((-1130, s.FENDER + 4, s.front_z(s.FENDER)), (1130, s.FENDER + 4, s.front_z(s.FENDER))),
             *[w((k * s.B0[0], s.FENDER + 4, s.B0[2]), (k * s.C0[0], s.FENDER + 4, s.C0[2])) for k in (1, -1)], *[w((k * s.B0[0], s.FENDER + 4, s.B0[2]), (k * s.A0[0], s.FENDER + 4, s.A0[2])) for k in (1, -1)])


def casemate(s, L, part):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    mirror = [p * (k, 1, 1) for k in (1, -1) for p in (s.A1, s.A0, s.B1, s.B0, s.C1, s.C0)]
    part('telo__casemate', 'Paint', hull_of(mirror))
    F, B = s.FACE, s.BACK
    z = s.front_z
    part('telo__foot', 'Paint', hull_of([(k * x, y, w) for k in (1, -1) for x, y, w in ((798, s.FENDER + 1, z(s.FENDER) + 1), (798, 1120, z(1120)), (798, 1120, 2380), (798, s.FENDER + 1, 2380))]))
    face = lambda x, y: F.on(x=x, y=y)                                      # noqa: E731
    # ================= the casting round the gun, fixed to the front plate
    gx = s.GUN[0]
    n = lod(5, 3, 2, 1)

    def ring(w, y0, y1, r, z_):
        out = []
        for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for q in np.linspace(0, np.pi / 2, n + 1):
                t = q + i * np.pi / 2
                x, y = gx + a * (w - r) + r * np.cos(t), (y1 - r if b > 0 else y0 + r) + r * np.sin(t)
                out.append((x, y, z_(y)))
        return out
    slope = lambda d, k: lambda y: (1 - k) * (z(y) - 25) + k * d            # noqa: E731
    rows = [ring(590, 1128, 2150, 190, slope(0, 0)), ring(586, 1140, 2160, 190, slope(2850, 0.12)), ring(560, 1180, 2200, 185, slope(2850, 0.36)), ring(505, 1290, 2275, 175, slope(2850, 0.66)), ring(446, 1400, 2325, 160, slope(2850, 0.86)), ring(405, 1452, 2338, 150, slope(2850, 1.0))]
    part('telo__collar', 'Paint', skin(s, rows if L < 2 else [rows[0], rows[2], rows[5]]))
    if L == 0:                                                              # the weld that keeps it is cut like teeth
        teeth = []
        for k in (1, -1):
            for y in np.arange(1330, 2010, 92):
                a = face(gx + k * 566, y)
                teeth.append(hull_of([a + (k * x, v, 0) + (F.at(0, 0, w) - F.at(0, 0, 0)) + (0, 0, -v * 0.485) for x, v, w in ((-26, 34, 0), (62, 26, 0), (62, 8, 0), (-26, -34, 0), (-26, 34, 46), (46, 20, 14), (46, 10, 14), (-26, -34, 46))]))
        part('telo__teeth', 'Paint', *teeth)
        eyes = [loop(s, [a_(face(gx + k * 520, 1720)) + (k * x, v, 118 + w) for x, v, w in ((0, 46, -8), (52, 34, 0), (66, 0, 6), (52, -34, 16), (0, -46, 24))], 15, 7) for k in (1, -1)]
        part('telo__collareyes', 'Paint', *eyes)
    # ================= the sheet over the joint
    e = 11
    top = [(2215, 2236), (2400, 2412), (2690, 2458), (3010, 2412)]
    x0, x1 = -225, 720
    bands = [[(x0, 0), (x1, 0), (x1, -e), (x0, -e)]]
    if L < 2:                                                               # its edges are bent down
        bands += [[(x, 0), (x + k * 28, -54), (x + k * 18, -58), (x - k * 6, -e + 1)] for k, x in ((1, x1), (-1, x0))]
    part('Line20__sheet', 'Paint', *[skin(s, [[(x, y + d, w) for x, d in q] for w, y in top]) for q in bands])
    if L == 0:
        part('Line20__bolts', 'Paint', *[nut(s, (x, 2412 + 2, 2404), (0, 1, 0), 12, 9) for x in (-150, 100, 390, 640)])
    # ================= the driver's flap: a block in the plate; slit and bolts are painted, as he would see their backs
    x, y = s.VISOR
    if L < 3:
        part('telo__visor', 'Paint', raised(s, F, face(x, y), 332, 184, 26, (-6, 84), 12, lod(3, 1, 0, 0)))
    if L < 2:
        part('telo__visorrain', 'Paint', strip(s, F, face(x - 178, y + 116), face(x + 178, y + 116), 14, -2, 44))
    plugs = [disc(s, F, face(*p), [(0, -3), (48, -3), (48, 10), (40, 17), (0, 19)], lod(16, 8, 6, 5)) for p in ((890, 1893), (-459, 1908))]
    part('telo__plugs', 'Paint', *plugs, *[disc(s, s.SIDE[k], s.SIDE[k].on(y=1837, z=1368), [(0, -3), (52, -3), (52, 16), (36, 34), (0, 40)], lod(14, 8, 6, 5)) for k in (1, -1)],
         disc(s, B, B.on(x=468, y=1888), [(0, -3), (78, -3), (78, 14), (56, 18), (52, 34), (0, 38)], lod(20, 10, 6, 5)), last=2)
    # ================= the lamp with its hood, the horn below; the wire
    if L < 3:
        way = a_((0, 0, 1.0))
        a, b = a_(face(-823, 1560)), a_(face(-826, 1420))
        lamp, horn = a + (0, 16, 128), b + (0, 0, 74)
        part('telo__lamp', 'Paint', turned([(0, -86), (42, -80), (72, -46), (80, 0), (80, 30), (72, 38), (72, 26), (0, 26)] if L == 0 else [(0, -80), (72, -46), (80, 34), (0, 30)], lamp, way, 12, lod(18, 10, 6, 6)))
        part('telo__horn', 'Paint', turned([(0, -50), (34, -50), (38, -10), (58, 6), (58, 22), (48, 26), (40, 12), (22, 14), (14, 24), (0, 26)] if L == 0 else [(0, -50), (36, -50), (56, 20), (0, 24)], horn, way, 10, lod(16, 8, 6, 6)))
        if L < 2:
            part('telo__glass', 'Lens', turned([(0, 24), (73, 24), (60, 33), (0, 40)], lamp, way, 12, lod(18, 10, 6, 6)))
            part('telo__lampfoot', 'Paint', block(s, a + (0, -8, -4), (0, 0, 1), (-26, 26), (-12, 14), (0, 74)), block(s, b, (0, 0, 1), (-18, 18), (-12, 12), (-6, 40)))
        if L == 0:                                                          # the hood that can be put over it stands above; its bow
            part('telo__lamphood', 'Paint', turned([(0, -34), (52, -30), (80, 0), (84, 34), (76, 34), (70, 4), (46, -20), (0, -22)], lamp + (0, 124, -30), (0, 0.5, 1), 14, 14), block(s, lamp + (0, 60, -40), (0, 1, 0), (-14, 14), (-7, 7), (0, 60), up=(0, 0, 1)))
            q = lambda t: lamp + (92 * np.cos(t), 92 * np.sin(t), 0)        # noqa: E731
            part('telo__lampguard', 'Paint', rod([q(0) + (0, 0, -100), q(0) + (0, 0, 40), lamp + (60, 0, 84), lamp + (-60, 0, 84), q(np.pi) + (0, 0, 40), q(np.pi) + (0, 0, -100)], 6, 5))
            part('telo__wires', 'Dark', rod([b + (26, 0, 20), a_(face(-770, 1390)) + (0, 0, 8), a_(face(-764, 1300)) + (0, 0, 8), a_(face(-764, 1240)) + (0, 0, 8)], 6, 5))
    # ================= rails, hooks, strips on the slanting plates
    rails, tubes, hooks, strips, stand = [], [], [], [], []
    for k in (1, -1):
        T, C = s.SIDE[k], s.CORNER[k]
        on, far = (lambda y, w, T=T: T.on(y=y, z=w)), (lambda y, w, C=C: C.on(y=y, z=w))
        for P, p, q in ((T, on(2122, 1141), on(2116, 624)), (T, on(2112, 437), on(2106, -78)), (C, far(2126, 1620), far(2126, 2060))):
            a, b = a_(P.uv(p)), a_(P.uv(q))
            d = (b - a) / np.linalg.norm(b - a) * 34
            rails.append(rod([P.at(*a, -4), P.at(*a, 42), P.at(*(a + d), 60), P.at(*(b - d), 60), P.at(*b, 42), P.at(*b, -4)] if L == 0 else [P.at(*a, -4), P.at(*a, 56), P.at(*b, 56), P.at(*b, -4)], 14, lod(7, 5, 4, 4)))
        a, b = a_(T.uv(on(2228, 1322))), a_(T.uv(on(1916, 1330)))
        tubes.append(rod([T.at(*a, -60), T.at(*a, 10), T.at(*(a + (b - a) * 0.12), 30), T.at(*b, 30), T.at(*(b + a_((0, -34))), 12), T.at(*(b + a_((0, -40))), -6)] if L == 0 else [T.at(*a, 0), T.at(*(a + (b - a) * 0.12), 28), T.at(*b, 28), T.at(*b, -6)], 21, lod(9, 6, 4, 4)))
        for y0, y1, w in ((2091, 1882, 1022), (1800, 1527, 996), (1908, 1695, -65)):
            strips.append(strip(s, T, on(y0, w), on(y1, w), 20, -3, 22))
        for y, w in ((1970, 222), (1820, 731), (1633, 216)):
            u, v = T.uv(on(y, w))
            hooks.append(T.solid([(u - 24, v - 32), (u + 24, v - 32), (u + 24, v + 32), (u - 24, v + 32)], -3, 10))
            hooks.append(rod([T.at(u, v - 14, 6), T.at(u, v - 18, 46), T.at(u, v + 16, 52)], 9, 6))
        lo = [far(1290, 1880), far(1290, 2150)]                             # what holds a box on the front corner
        for p in lo:
            u, v = C.uv(p)
            stand.append(C.solid([(u - 14, v - 10), (u + 14, v - 10), (u + 14, v + 215), (u - 14, v + 215)], -3, 12))
        (u0, v0), (u1, v1) = (C.uv(p) for p in lo)
        stand.append(C.solid([(u0 - 20, v0 - 12), (u1 + 20 * np.sign(u1 - u0), v1 - 12), (u1 + 20 * np.sign(u1 - u0), v1), (u0 - 20, v0)] if u1 > u0 else [(u1 - 20, v1 - 12), (u0 + 20, v0 - 12), (u0 + 20, v0), (u1 - 20, v1)], -3, 74))
    part('telo__rails', 'Paint', *rails, last=2)
    part('telo__tubes', 'Paint', *tubes, last=2)
    part('telo__strips', 'Paint', *strips, last=1)
    part('telo__stands', 'Paint', *stand, last=1)
    part('telo__sidehooks', 'Paint', *hooks, last=0)
    # ================= the box high on the right side
    T = s.SIDE[1]
    q = [T.at(*(a_(T.uv(T.on(y=y, z=w)))), -6) for y in (1745, 1990) for w in (10, 732)]
    d = a_((176, 0, 0))
    part('Box01__bin', 'Paint', hull_of([*q, *[p + d * (1.0 if p[1] < 1900 else 1.35) for p in q]]))
    if L < 3:
        hi = [a_((p[0], p[1], p[2])) for p in q[2:]]
        part('Box01__lid', 'Paint', hull_of([p + (x, h, w) for p, w in zip(hi, (-9, 9)) for x, h in ((-2, -26), (d[0] * 1.35 + 10, -26), (d[0] * 1.35 + 10, 10), (-2, 10))]))
    if L == 0:
        x = q[2][0] + d[0] * 1.33
        part('Box01__latches', 'Paint', *[block(s, (x + 1, 1950, w), (1, 0, 0), (-16, 16), (-34, 22), (0, 12)) for w in (160, 580)], rod([(x - 6, 1880, 300), (x + 24, 1884, 306), (x + 24, 1884, 434), (x - 6, 1880, 440)], 6, 5))
    # ================= the rear plate: the hatch's lower half, its hinges on a sprung bar
    b = lambda x, y: B.uv(B.on(x=x, y=y))                                   # noqa: E731
    part('telo__rearhatch', 'Paint', B.solid(s.c.rounded([b(-709, 2226), b(-709, 1935), b(-41, 1935), b(-41, 2226)], [0, 40, 40, 0], lod(3, 1, 0, 0)), -4, 22), last=2)
    if L < 3:
        arms = []
        for x in (-520, -310):
            u, v = b(x, 1883)
            arms.append(hull_of([B.at(u + a * w, v + c_, h) for a in (-1, 1) for w, c_, h in ((62, 60, 16), (70, 60, 40), (54, 176, 18), (40, 176, 32), (40, -46, 4), (40, -46, 66), (62, 20, 74))]))
            if L == 0:
                arms.append(B.solid([(u - 84, v - 104), (u + 84, v - 104), (u + 56, v - 26), (u - 56, v - 26)], -3, 30))
        part('telo__reararms', 'Paint', *arms)
        part('telo__rearbar', 'Paint', rod([B.at(*b(x, 1883), 42) for x in (-625, 268)], 21, lod(10, 6, 5, 4)), *[block(s, B.at(*b(x, 1883), -2), B.at(0, 0, 1) - B.at(0, 0, 0), (-20, 20), (-42, 42), (0, 60)) for x in (-600, 60, 235)])
    if L == 0:
        way = B.at(0, 0, 1) - B.at(0, 0, 0)
        part('telo__rearbolts', 'Paint', *[cone(s, B.at(*(b(x, 1883) + a_((c_, d_))), h), way, 13, 13) for x in (-520, -310) for c_, d_, h in ((-34, 120, 30), (34, 120, 30), (-60, -72, 28), (60, -72, 28))])


def roof(s, L, part):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    Y, up = s.ROOF, (0, 1, 0)
    # two round hatches; their halves, the hinges
    lids, seams, hinges = [], [], []
    for i, (x, z, r) in enumerate(HATCHES):
        lids.append(turned([(0, -4), (r + 52, -4), (r + 52, 12), (r + 38, 24), (r + 6, 24), (r, 40), (r - 14, 50), (0, 56)] if L == 0 else [(0, -4), (r + 50, -4), (r + 44, 22), (r, 34), (r - 12, 50), (0, 54)], (x, Y, z), up, 24, lod(32, 18, 12, 8)))
        if L < 2:
            seams.append(box(x - r + 14, x + r - 14, Y + 40, Y + 59, z - 5, z + 5))
            for e in (-1, 1):
                for d in (-130, 130):
                    hinges.append(box(x + d - 34, x + d + 34, Y + 8, Y + 58, z + e * (r + 4) - 26, z + e * (r + 4) + 26))
                    if L == 0:
                        hinges.append(rod([(x + d - 44, Y + 52, z + e * (r + 12)), (x + d + 44, Y + 52, z + e * (r + 12))], 13, 7))
    part('telo__hatches', 'Paint', *lids)
    part('telo__hatchseams', 'Dark', *seams)
    part('telo__hatchhinges', 'Paint', *hinges)
    if L == 0:
        part('telo__roofbolts', 'Paint', *[cone(s, (x + (r + 40) * np.cos(q), Y + 20, z + (r + 40) * np.sin(q)), up, 11, 12, 5) for x, z, r in HATCHES for q in np.arange(16) * np.pi / 8 + 0.2])
        part('telo__hatchhandles', 'Paint', *[rod([(x - 52, Y + 48, z + e), (x - 46, Y + 84, z + e), (x + 46, Y + 84, z + e), (x + 52, Y + 48, z + e)], 8, 6) for x, z, r in HATCHES[1:] for e in (-170,)])
    if L < 3:
        tops = [scope(s, L, x, Y + (54 if tall > 0 else 0), z, tall > 0) for x, z, tall in SCOPES]
        part('telo__scopes', 'Paint', *[x for q in tops for x in q])
        if L < 2:
            part('telo__scopeglass', 'Lens', *[block(s, (x, Y + (54 + 74 if tall > 0 else 46) + 4, z + (50 if tall >= 0 else -38)), (0, 0, 1 if tall >= 0 else -1), (-38, 38), (0, 28), (0, 5)) for x, z, tall in SCOPES])
    # the fan's dome; the lid over the panoramic sight, which slides
    x, z = VENT
    part('telo__vent', 'Paint', turned([(0, -3), (196, -3), (196, 14), (168, 20), (164, 66), (140, 104), (80, 128), (0, 136)] if L == 0 else [(0, -3), (190, -3), (164, 60), (90, 124), (0, 134)], (x, Y, z), up, 20, lod(22, 14, 8, 6)), last=2)
    if L == 0:
        part('telo__ventbolts', 'Paint', *[cone(s, (x + 181 * np.cos(q), Y + 12, z + 181 * np.sin(q)), up, 10, 11, 5) for q in np.arange(10) * np.pi / 5])
    if L < 2:
        part('telo__slide', 'Paint', box(-130, 330, Y - 3, Y + 16, 1290, 1330), box(-130, 330, Y - 3, Y + 16, 1640, 1680), box(-60, 240, Y - 3, Y + 26, 1330, 1640))
    # the oblong hatch above the one in the rear plate: hinges on its front edge
    q = [(-709, s.rear_z(Y) + 1), (-41, s.rear_z(Y) + 1), (-41, 205), (-709, 205)]
    part('telo__roofhatch', 'Paint', solid(s.c.rounded(q, [0, 0, 40, 40], lod(3, 1, 0, 0)), Y - 3, Y + 22, 'flat'), last=2)
    if L < 2:
        part('telo__roofhinges', 'Paint', *[x for p in (-560, -190) for x in ([box(p - 52, p + 52, Y - 2, Y + 32, 120, 290)] + ([rod([(p - 62, Y + 34, 212), (p + 62, Y + 34, 212)], 17, 8)] if L == 0 else []))])
        part('telo__rearrail', 'Paint', rod([(293, Y - 4, -250), (296, Y + 44, -250), (336, Y + 62, -250), (768, Y + 62, -250), (808, Y + 44, -250), (811, Y - 4, -250)] if L == 0 else [(293, Y - 4, -250), (293, Y + 60, -250), (811, Y + 60, -250), (811, Y - 4, -250)], 14, lod(7, 5, 4, 4)))
    if L == 0:
        part('telo__lifts', 'Paint', *[loop(s, [(x + a * 42, Y + h, z) for a, h in ((-1, -8), (-0.8, 48), (0, 66), (0.8, 48), (1, -8))], 12, 6) for x, z in ((880, 1880), (-880, 1880), (850, 10), (-850, 10))])
        part('telo__aerialfoot', 'Paint', turned([(0, -3), (56, -3), (56, 12), (34, 20), (30, 62), (18, 78), (0, 80)], (-900, Y, 1150), up, 12, 14))
    if L < 2:
        part('telo__aerial', 'Dark', turned([(0, 60), (9, 60), (5, 1500), (0, 1500)], (-900, Y, 1150), up, 6, lod(6, 4, 4, 4)))


def engine(s, L, part):
    """Behind the casemate: the deck, the sloping rear plate, the drums."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    D, up = s.DECK, (0, 1, 0)
    # the engine's lid with a raised middle
    part('telo__deckhatch', 'Paint', solid(s.c.rounded([(-405, -1560), (405, -1560), (405, -600), (-405, -600)], 50, lod(3, 1, 0, 0)), D - 3, D + 24, 'flat'), last=2)
    if L < 3:
        part('telo__deckdome', 'Paint', turned([(0, 20), (262, 20), (250, 46), (190, 66), (0, 72)], (0, D, -1080), up, 20, lod(28, 16, 10, 8)))
    # the gratings beside it: a frame, slats, wire above them is painted
    frames, slats = [], []
    for k in (1, -1):
        for x0, x1, z0, z1 in GRILLES:
            a, b = sorted((k * x0, k * x1))
            if L < 2:
                frames.append(solid([(a, z0), (b, z0), (b, z1), (a, z1)], D - 3, D + 34, 'flat', [[(a + 38, z0 + 38), (b - 38, z0 + 38), (b - 38, (z0 + z1) / 2 - 16), (a + 38, (z0 + z1) / 2 - 16)], [(a + 38, (z0 + z1) / 2 + 16), (b - 38, (z0 + z1) / 2 + 16), (b - 38, z1 - 38), (a + 38, z1 - 38)]]))
                m = lod(16, 8, 0, 0)
                for w in np.linspace(z0 + 60, z1 - 60, m):
                    if abs(w - (z0 + z1) / 2) > 30:
                        slats.append(hull_of([(x, y, w + e) for x in (a + 30, b - 30) for y, e in ((D - 4, -20), (D - 4, -8), (D + 24, 8), (D + 24, 20))]))
            else:
                frames.append(box(a, b, D - 3, D + 30, z0, z1))
    part('telo__frames', 'Paint', *frames, last=2)
    part('telo__slats', 'Dark', *slats, last=1)
    # the housing before the rear edge, like a low roof; the air leaves through its sides
    w, z0, z1 = HOOD
    zm = (z0 + z1) / 2
    e = [(z0, D - 3), (z0, D + 34), (zm - 60, D + 74), (zm + 60, D + 74), (z1, D + 34), (z1, D - 3)]
    part('telo__hood', 'Paint', solid(e, -w, w, 'side'))
    if L < 2:
        vanes = []
        for half in (-1, 1):
            a, b = a_((zm + half * 74, D + 70)), a_(((z1 if half > 0 else z0) - half * 24, D + 38))
            for t in np.linspace(0.06, 0.94, lod(7, 4, 0, 0)):
                p = a + (b - a) * t
                vanes += [box(x0, x1, p[1] - 6, p[1] + 14, p[0] - 9, p[0] + 9) for x0, x1 in ((-w + 40, -20), (20, w - 40))]
        part('telo__louvres', 'Paint', *vanes)
    if L < 3:
        caps = [turned([(0, -3), (r, -3), (r, 16), (r - 12, 26), (0, 30)], (x, D, z), up, 14, lod(16, 8, 6, 6)) for x, z, r in ((690, -500, 84), (-690, -500, 84), (0, -1650, 60), (980, -1620, 70), (-980, -1620, 70))]
        part('telo__caps', 'Paint', *caps, last=1)
    if L == 0:
        bolts = [cone(s, (x, D + 22, z), up, 13, 14, 5) for x in (-370, 370) for z in np.linspace(-1520, -640, 6)] + [cone(s, (x, D + 22, z), up, 13, 14, 5) for x in (-185, 0, 185) for z in (-1520, -640)]
        bolts += [cone(s, (k * x, D + 32, z), up, 10, 11, 5) for k in (1, -1) for x in (488, 882) for z in np.linspace(-1480, -660, 6)]
        part('telo__deckbolts', 'Paint', *bolts)
        part('telo__deckeyes', 'Paint', *[loop(s, [(x + a * 34, D + 14 + h, z) for a, h in ((-1, 0), (-0.8, 42), (0, 56), (0.8, 42), (1, 0))], 9, 6) for x, z in ((-300, -700), (300, -700), (-300, -1460), (300, -1460), (0, -2470))])

    # ================= the rear plate
    P = s.STERNPLATE
    on = lambda x, y: a_(P.uv((x, y, s.stern_z(y))))                        # noqa: E731
    way = P.at(0, 0, 1) - P.at(0, 0, 0)
    line = [(-736, 893), (-752, 1223), (-376, 1415), (15, 1455), (405, 1414), (752, 1212), (736, 893)]
    part('telo__sternplate', 'Paint', P.solid([on(k * x, y) for k, x, y in ((-1, 1108, 1580), (1, 1108, 1580), (1, 1232, 1242), (1, 770, 1232), (-1, 770, 1232), (-1, 1232, 1242))], -3, 12), last=2)
    part('telo__sterncover', 'Paint', P.solid([on(*p) for p in (line if L < 2 else line[::2])], -3, 20), last=2)
    if L < 3:
        rounds = [disc(s, P, P.at(*on(*p)), [(0, 16), (250, 16), (250, 26), (238, 32), (0, 32)], lod(36, 18, 10, 6)) for p in ROUNDS]
        part('telo__rounds', 'Paint', *rounds)
    if L < 2:
        hinges = []
        for x in (-305, 297):
            u, v = on(x, 1000)
            hinges.append(P.solid([(u - 122, v - 26), (u + 122, v - 26), (u + 122, v + 34), (u - 122, v + 34)], 18, 46))
            if L == 0:
                hinges.append(rod([P.at(u - 134, v, 50), P.at(u + 134, v, 50)], 17, 8))
        lo = [on(x, 922) for x in (-560, 505)]
        for u, v in lo:
            hinges.append(hull_of([P.at(u + a, v + b, h) for a in (-104, 104) for b, h in ((-48, -3), (-48, 40), (0, 62), (52, 40), (52, -3))]))
        hinges.append(rod([P.at(*(on(x, 905)), 52) for x in (-735, 735)], 19, lod(8, 5, 4, 4)))
        part('telo__sternhinges', 'Paint', *hinges)
        part('telo__sternhandle', 'Paint', rod([P.at(*on(x, 1348), h) for x, h in ((-156, 14), (-150, 62), (-112, 78), (100, 78), (138, 62), (143, 14))] if L == 0 else [P.at(*on(x, 1348), h) for x, h in ((-156, 14), (-150, 70), (138, 70), (143, 14))], 14, lod(7, 5, 4, 4)))
        hook = lambda x: [hull_of([(x + a, y, z_) for a in (-36, 36) for y, z_ in ((774, s.TAIL[0] + 6), (774, -3392), (720, -3406), (640, -3390), (600, -3320))]), turned([(0, -44), (30, -44), (30, 44), (0, 44)], (x, 742, -3372), (1, 0, 0), 8, 8)]      # noqa: E731
        curved = [rod([(x, 700, -3372), (x, 640, -3412), (x, 560, -3400), (x, 520, -3352)], 26, lod(8, 5, 4, 4)) for x in (-595, 595)]
        part('telo__rearhooks', 'Paint', *hook(-595), *hook(595), *curved)
    if L == 0:
        where = [(-1039, 1529), (-874, 1530), (892, 1533), (1050, 1534), (-1065, 1405), (-900, 1406), (900, 1409), (1074, 1412), (-1100, 1277), (-933, 1280), (931, 1282), (1103, 1285), (-620, 1500), (-300, 1535), (0, 1540), (300, 1535), (620, 1500)]
        inner = [(-690, 1200), (-560, 1285), (-200, 1405), (230, 1405), (590, 1285), (690, 1190), (-690, 1050), (690, 1050), (-20, 1000), (-20, 1240)]
        part('telo__sternbolts', 'Paint', *[disc(s, P, P.at(*on(*p)), [(0, h), (17, h), (14, h + 13), (0, h + 17)], 7) for q, h in ((where, 8), (inner, 17)) for p in q],
             *[disc(s, P, P.at(*(on(*p) + a_((205 * np.cos(t), 205 * np.sin(t))))), [(0, 28), (13, 28), (11, 39), (0, 41)], 6) for p in ROUNDS for t in np.arange(3) * 2 * np.pi / 3 + 0.5])
        eyes = [loop(s, [P.at(*(on(x, y) + a_((a, b))), h) for a, b, h in ((-30, 0, 24), (-24, 30, 48), (0, 42, 58), (24, 30, 48), (30, 0, 24), (0, -10, 20))], 9, 6) for x, y in ((-485, 1552), (485, 1552), (-325, 1290), (290, 1290), (-1010, 1470), (1010, 1470))]
        part('telo__sterneyes', 'Paint', *eyes)
        w_ = lambda *q: rod(q, 8, 5)                                        # noqa: E731
        part('telo__sternwelds', 'Paint', w_((-1112, D, s.STERN[0]), (1112, D, s.STERN[0])), w_((-608, s.TAIL[1] - 3, s.TAIL[0]), (608, s.TAIL[1] - 3, s.TAIL[0])))
    # the exhausts, one on each side
    x, y, z = STUBS
    ends = [tube(s, [(k * (x - 60), y, z + 90), (k * (x + 6), y + 4, z), (k * (x + 26), y + 6, z - 190)], 56, 44, lod(14, 8, 6, 5), 60) for k in (1, -1)]
    part('telo__pipes', 'Muffler', *[q for e in ends for q in e[:lod(2, 2, 1, 1)]], last=2)
    if L < 2:
        part('telo__bores', 'Dark', *[e[2] for e in ends])

    # ================= the drums
    x, y, r = DRUM
    for name, (k, z0, z1) in DRUMS.items():
        O, n = (k * x, y, 0), lod(28, 16, 12, 8)
        if L == 0:
            rib = [(c_, z) for z_ in np.linspace(z1 + 190, z0 - 190, 4) for c_, z in ((r - 5, z_ - 16), (r + 3, z_ - 7), (r + 3, z_ + 7), (r - 5, z_ + 16))]
            prof = [(0, z1 + 16), (r - 20, z1 + 16), (r - 16, z1), (r, z1), (r, z1 + 16), *[(max(a, r - 4), b) for a, b in rib], (r, z0 - 16), (r, z0), (r - 16, z0), (r - 20, z0 - 16), (0, z0 - 16)]
        else:
            prof = [(0, z1 + 10), (r - 14, z1 + 10), (r, z1), (r, z0), (r - 14, z0 - 10), (0, z0 - 10)] if L < 3 else [(0, z1), (r, z1), (r, z0), (0, z0)]
        part(name + '__drum', 'Paint', turned(prof, O, (0, 0, 1), 20, n))
        if L < 2:
            straps, feet, small = [], [], []
            for z in (z1 + 170, z0 - 187):
                t = np.radians(np.linspace(-42, 222, lod(13, 7, 5, 4)))
                ring = [[(k * x + k * q * np.cos(a), y + q * np.sin(a), z + e) for q, e in ((r - 3, -21), (r + 8, -21), (r + 8, 21), (r - 3, 21))] for a in t]
                straps.append(skin(s, ring))
                feet.append(hull_of([(k * v, h, z + e) for e in (-13, 13) for v, h in ((x - 190, s.FENDER - 3), (x + 128, s.FENDER - 3), (x + 128, s.FENDER + 16), (x + 40, y - r + 6), (x - 90, y - r + 30), (x - 190, y - 120))]))
                small += [rod([(k * x + k * (r + 4) * np.cos(a), y + (r + 4) * np.sin(a), z - 34), (k * x + k * (r + 4) * np.cos(a), y + (r + 4) * np.sin(a), z + 34)], 9, 6) for a in np.radians((-38, 218))]
            part(name + '__straps', 'Paint', *straps)
            part(name + '__feet', 'Paint', *feet)
            if L == 0:
                for z, d in ((z0, 1), (z1, -1)):
                    small.append(rod([(k * x - 70, y + 34, z - 18 * d), (k * x - 64, y + 34, z + 20 * d), (k * x + 64, y + 34, z + 20 * d), (k * x + 70, y + 34, z - 18 * d)], 9, 6))
                small.append(turned([(0, -6), (32, -6), (32, 16), (0, 20)], (k * x, y + r, z1 + 90), up, 10, 10))
                part(name + '__handles', 'Paint', *small)


def gun(s, L, part):
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    gx, gy, gz = s.GUN
    O, Z = (gx, gy, 0), (0, 0, 1)
    # ================= the shield, which turns with the gun: a casting, all its edges round
    W, R = s.MASK, 92.0
    Q = a_(SHIELD if L < 2 else SHIELD[::2] + SHIELD[-1:], float)
    mid = a_((3040.0, 1880.0))

    def inset(d):
        """The outline drawn in by d, its rear edge staying where it is."""
        out = []
        for i, p in enumerate(Q):
            a, b = Q[i - 1] - p, Q[(i + 1) % len(Q)] - p
            m = sum(a_((v[1], -v[0])) / np.linalg.norm(v) * (1 if a_((v[1], -v[0])) @ (mid - p) > 0 else -1) for v in (a, b))
            m = m / max(m @ m, 0.6) * 2 * d
            out.append((max(p[0], 2700) if p[0] <= 2701 else p[0] + m[0], p[1] + m[1]))
        return out
    pts = []
    for t in np.linspace(0, np.pi / 2, lod(5, 3, 2, 2)):
        pts += [(gx + k * (W - R * (1 - np.cos(t))), y, z) for k in (1, -1) for z, y in inset(R * (1 - np.sin(t)))]
    part('Mesh01__shield', 'Paint', hull_of(pts))
    face = s.Plate([(-200, 1505, 3462), (700, 1505, 3462), (250, 1640, 3484)], (250, 1500, 9000))
    fz = lambda y: 3462 + (y - 1505) * 22 / 135                             # noqa: E731
    p = lambda x, y: (gx + x, y, fz(y))                                     # noqa: E731
    if L < 3:                                                               # the thick rim round the opening of the recoil gear, the plate over it
        part('Mesh01__rim', 'Paint', face.solid(s.c.rounded([face.uv(p(x, y)) for x, y in ((-338, 1462), (338, 1462), (338, 1716), (190, 1748), (-190, 1748), (-338, 1716))], 46, lod(3, 1, 0, 0)), -60, 16))
        a = [face.uv(p(x, y)) for x, y in ((-226, 1516), (226, 1516), (226, 1668), (-226, 1668))]
        b = [face.uv(p(x, y)) for x, y in ((-170, 1548), (170, 1548), (140, 1636), (-140, 1636))]
        part('Mesh01__cover', 'Paint', hull_of([face.at(*q, h) for w, e in ((a, (10, 34)), (b, (62,))) for q in w for h in e]))
    if L < 2:
        way = face.at(0, 0, 1) - face.at(0, 0, 0)
        big = [(face.at(*face.uv(p(k * 283, y)), 14), way) for k in (1, -1) for y in (1512, 1690)] + [((gx + k * 236, 1838, 3392), (0, 0.45, 1)) for k in (1, -1)]
        head = [(0, -8), (31, -8), (31, 10), (22, 24), (0, 30)] if L == 0 else [(0, -4), (30, -4), (20, 24), (0, 28)]
        part('Mesh01__bolts', 'Paint', *[turned(head, q, w, 10, lod(12, 6, 6, 6)) for q, w in big], *([turned([(0, 30), (19, 30), (19, 40), (10, 48), (0, 50)], p(k * 200, y), way, 10, 8) for k in (1, -1) for y in (1538, 1644)] if L == 0 else []))
        part('Mesh01__hooks', 'Paint', *[rod([(gx + k * 396, 2010, 3200), (gx + k * 400, 2040, 3278), (gx + k * 402, 2092, 3300), (gx + k * 402, 2128, 3270)], 21, lod(8, 5, 4, 4)) for k in (1, -1)])
    x, y = s.SIGHT
    if L < 3:
        part('Mesh01__sight', 'Dark', turned([(0, 3160), (36, 3160), (36, 3338), (0, 3338)], (x, y, 0), Z, 12, lod(14, 8, 6, 6)))
        part('Mesh01__sightrim', 'Paint', turned([(38, 3180), (56, 3180), (56, 3330), (50, 3344), (38, 3344)], (x, y, 0), Z, 12, lod(14, 8, 6, 6)), last=1)
        t = np.arange(lod(24, 14, 10, 8)) * 2 * np.pi / lod(24, 14, 10, 8)      # the dark gap round the barrel, flush with the casting
        out = sorted((y, z) for z, y in SHIELD if z > 3250 and y > 1600)
        part('Mesh01__mouth', 'Dark', skin(s, [[(gx + 187 * np.sin(q), gy + 187 * np.cos(q), 3150 if back else np.interp(gy + 187 * np.cos(q), *zip(*out)) + 3) for q in t] for back in (1, 0)]), last=1)
    if L == 0:
        part('Mesh01__handle', 'Paint', rod([(gx - W + 4, 1745, 3330), (gx - W - 46, 1742, 3336), (gx - W - 46, 1620, 3336), (gx - W + 4, 1617, 3330)], 9, 6))
    # ================= the barrel; its brake is open on both sides
    E = s.MUZZLE
    b0 = E - 800                                                            # where the brake begins
    n = lod(28, 18, 12, 8)
    prof = [(0, 3160), (172, 3160), (172, 3905), (163, 3925), (128, b0 - 30), (131, b0 - 12), (0, b0 - 12)] if L < 2 else [(0, 3160), (170, 3160), (167, 3915), (128, b0), (0, b0)]
    part('BARREL01_00__tube', 'Paint', turned(prof, O, Z, 20, n))
    if L < 2:
        part('BARREL01_00__ring', 'Paint', turned([(120, 3560), (177, 3560), (177, 3586), (120, 3586)], O, Z, 20, n), last=0)
        r0, r1 = BRAKE
        slot0, slot1, m = b0 + 135, E - 100, lod(12, 12, 0, 0)
        part('BARREL01_00__brakefoot', 'Paint', turned([(r0, b0 - 14), (132, b0 - 14), (146, b0 + 26), (r1, b0 + 70), (r1, slot0), (r0, slot0)], O, Z, 20, n))
        part('BARREL01_00__brakehead', 'Paint', turned([(r0, slot1), (r1, slot1), (r1, E - 20), (r1 - 14, E), (r0 + 2, E), (r0, E - 6)], O, Z, 20, n))
        half = np.radians(52)                                               # a slot is this wide to both sides of level
        part('BARREL01_00__brakebars', 'Paint', *[shell(s, slot0 - 4, slot1 + 4, h + half - np.pi / 2, h + np.pi / 2 - half, r0, r1, lod(6, 4, 3, 2), (gx, gy)) for h in (0.0, np.pi)])
        gap = (slot1 - slot0) / m
        part('BARREL01_00__brakeribs', 'Paint', *[shell(s, slot0 + gap * i - gap * 0.22, slot0 + gap * i + gap * 0.22, c_ - half - 0.03, c_ + half + 0.03, r0, r1 - 1, lod(5, 3, 0, 0), (gx, gy)) for i in range(1, m) for c_ in (np.pi / 2, -np.pi / 2)])
        part('BARREL01_00__bore', 'Dark', turned([(0, b0 - 10), (r0 - 1, b0 - 10), (r0 - 1, b0 + 60), (0, b0 + 60)], O, Z, 20, n))
    else:
        part('BARREL01_00__brake', 'Paint', turned([(0, b0 - 20), (130, b0 - 20), (154, b0 + 70), (154, E - 14), (142, E), (0, E)], O, Z, 20, n))
        part('BARREL01_00__bore', 'Dark', turned([(0, E - 10), (92, E - 10), (92, E + 4), (0, E + 4)], O, Z, 14, lod(0, 0, 10, 6)), last=2)


def gear(s, L, part):
    """The wheels, each about its axle; X from the vehicle's middle, for the right hand side."""
    turned, solid, hull_of = s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    ring = lambda x, r_, m, size, turn=0.0: [nut(s, (x, r_ * np.cos(t), r_ * np.sin(t)), X, *size) for t in np.arange(m) * 2 * np.pi / m + turn]       # noqa: E731
    n0, few = lod(32, 18, 12, 8), lod(20, 12, 8, 6)

    def wheel(name, R, ribs):
        """Two steel discs, the horns of the track between them; the outer one ribbed like a cogwheel."""
        a, b = 1345.0, 1470.0
        if L == 0:
            rim = [(0, a + 40), (R - 62, a + 40), (R - 40, a), (R - 8, a), (R, a + 8), (R, b - 9), (R - 8, b), (R - 28, b), (R - 36, b - 9), (R - 40, b - 42), (118, b - 50), (0, b - 50)]
        else:
            rim = [(0, a + 20), (R - 40, a), (R, a), (R, b), (R - 32, b), (R - 40, b - 40), (0, b - 48)] if L < 3 else [(0, a), (R, a), (R, b), (0, b - 10)]
        part(name + '__rim', 'Wheel', turned(rim, O, X, 16, n0))
        if L < 3:
            part(name + '__inner', 'Wheel', turned([(0, 990), (R - 40, 975), (R - 6, 956), (R, 962), (R, 1075), (R - 6, 1081), (0, 1060)] if L == 0 else [(0, 980), (R, 956), (R, 1081), (0, 1060)], O, X, 14, few), *([turned([(0, 930), (74, 930), (74, a + 45), (0, a + 45)], O, X, 10, lod(12, 8, 6, 6))] if L < 2 else []))
        if L == 0:
            out = []
            for t in np.arange(ribs) * 2 * np.pi / ribs:
                out.append(hull_of([(x, r_ * np.cos(t) + e * np.sin(t), r_ * np.sin(t) - e * np.cos(t)) for r_, x in ((116, b - 53), (116, b - 14), (R - 36, b - 44), (R - 36, b - 8)) for e in (-5.5, 5.5)]))
            part(name + '__ribs', 'Wheel', *out)
        hub = [(0, b - 52), (132, b - 52), (132, b - 16), (124, b - 6), (92, b - 4), (86, b + 12), (72, b + 34), (44, b + 46), (0, b + 50)] if L == 0 else [(0, b - 50), (130, b - 50), (126, b - 6), (86, b), (60, b + 40), (0, b + 48)]
        part(name + '__hub', 'Wheel', turned(hub, O, X, 18, lod(20, 12, 8, 6)), last=2)
        if L == 0:
            part(name + '__bolts', 'Wheel', *ring(b - 7, 107, 10, (11, 11)))
    wheel('ROA', s.WHEEL, 24)
    wheel('IDL', s.IDLER, 12)

    # ---- the sprocket: two rings of 14 teeth, the big round cap of the drive between them
    r0, r1, m = 306.0, s.SPROCKET, 14
    teeth = lambda *q: [(r_ * np.sin(2 * np.pi * i / m + np.radians(d)), r_ * np.cos(2 * np.pi * i / m + np.radians(d))) for i in range(m) for r_, d in q]       # noqa: E731
    tooth = teeth((r0, -8.6), (r0 + 26, -5.6), (r1, -2.6), (r1, 2.6), (r0 + 26, 5.6), (r0, 8.6)) if L == 0 else teeth((r0, -9), (r1, -2.8), (r1, 2.8), (r0, 9)) if L == 1 else s.circle(0, 0, 340, lod(0, 0, 16, 10))
    xo, xi = s.MIDDLE + 208, s.MIDDLE - 208
    part('SPR__rings', 'Wheel', solid(tooth, xo - 22, xo + 22, 'side'), *([solid(tooth, xi - 22, xi + 22, 'side')] if L < 2 else []))
    part('SPR__drum', 'Wheel', turned([(0, xi - 40), (240, xi - 40), (240, xo - 10), (0, xo - 10)], O, X, 16, few))
    cap = [(0, xo + 18), (232, xo + 18), (232, xo + 34), (214, xo + 44), (176, xo + 46), (170, xo + 62), (150, xo + 96), (112, xo + 124), (62, xo + 138), (0, xo + 142)] if L == 0 else [(0, xo + 18), (230, xo + 18), (222, xo + 42), (174, xo + 46), (140, xo + 104), (70, xo + 136), (0, xo + 142)]
    part('SPR__hub', 'Wheel', turned(cap if L < 3 else [(0, xo + 18), (200, xo + 18), (100, xo + 125), (0, xo + 140)], O, X, 20, lod(26, 16, 10, 8)))
    if L == 0:
        part('SPR__bolts', 'Wheel', *ring(xo + 20, 270, 14, (15, 14), 0.22), *ring(xo + 43, 197, 12, (11, 11)), nut(s, (xo + 138, 0, 0), X, 26, 14))
