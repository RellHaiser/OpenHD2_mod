"""The cabin, the underside and the wheels of the Tatra 57 A roadster (tools/tatra_source.py has the curves and explains the axes)."""
from types import SimpleNamespace

import numpy as np

from citroen_inside import seat

a = np.array
FLOOR = 318.0
WHEEL_AT = a((300.0, 985.0, 180.0))                                       # the steering wheel's middle; the driver sits on the right
COLUMN = a((0, -0.32, 0.947))                                             # ... and where its column goes


def wheel_at(c, L, part, name, mid, o, spare=False):
    """A wheel about `mid`, its outside towards o: tyre 4.75-16, rim, the disc with its ring of slots, drum and cap; a spare one shows its bolts."""
    turned = c.turned
    lod = lambda *v: c.pick(L, *v)                                                   # noqa: E731
    mid, o = a(mid, float), a(o, float) / np.linalg.norm(o)
    half = [(206, 40), (216, 52), (236, 60), (262, 63), (292, 59), (316, 47), (329, 32), (334, 14)]
    tyre = half + [(335, 0)] + [(r, -h) for r, h in half[::-1]]
    tyre = [tyre[i] for i in lod((0, 2, 3, 5, 6, 7, 8, 9, 10, 11, 13, 14, 16), (0, 2, 3, 5, 7, 9, 11, 13, 14, 16), (0, 3, 6, 10, 13, 16), (0, 3, 6, 10, 16))]
    part(name + 'tire' if spare else name + '__tire', 'Rubber', turned(tyre + tyre[:1], mid, o, exactly=(30, 24, 16, 12)[L]))
    dash = '' if spare else '__'
    n = (26, 20, 16, 12)[L]
    rim = [(198, 22), (203, 42), (212, 52), (219, 47), (209, 34), (209, -46), (198, -46), (198, 22)]
    part(name + dash + 'rim', 'Wheel', turned(rim if L == 0 else [(200, 12), (209, 50), (219, 47), (210, 20), (200, 12)], mid, o, exactly=n), last=1)
    disc = {0: [(0, 20), (200, -8), (200, 6), (182, 10), (132, 32), (112, 34), (0, 34)], 1: [(0, 10), (202, -8), (202, 8), (130, 32), (0, 34)]}.get(L, [(0, 10), (210, 4), (212, 34), (130, 30), (0, 34)])
    e = turned(disc, mid, o, exactly=n)
    if L == 0:                                                              # the slots, open near the rim
        u = np.cross(o, (0, 1, 0) if abs(o[1]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(o, u)
        for k in range(14):
            t = 2 * np.pi * (k + 0.5) / 14
            e += ' | cut(%s)' % turned([(0, -70), (23, -70), (23, 90), (0, 90)], mid + (u * np.cos(t) + v * np.sin(t)) * 164, o, exactly=8)
    part(name + dash + 'disc', 'Wheel', e)
    if spare:                                                               # four bolts round the hole for the hub, the nut that holds it
        part(name + 'hub', 'Black', turned([(0, 30), (36, 30), (36, 36), (0, 36)], mid, o, 20), last=1)
        if L == 0:
            part(name + 'nut', 'Chrome', turned([(0, 30), (17, 30), (17, 46), (10, 58), (0, 60)], mid, o, 14), c.taper([mid + o * 50 + u * d for d in (-46, -20, 20, 46)], ((9, 4), (7, 6), (7, 6), (9, 4)), v, 8),
                 *[turned([(0, 30), (9, 30), (9, 42), (0, 44)], mid + (u * np.cos(t) + v * np.sin(t)) * 72, o, exactly=6) for t in np.arange(4) * np.pi / 2 + 0.8])
        return
    part(name + '__drum', 'Black', turned([(0, 2), (138, 2), (146, -6), (146, -58), (0, -58)], mid, o, exactly=(12, 12, 8, 8)[L]), last=0)
    cap = [(0, 28), (98, 28), (98, 38), (92, 46), (66, 52), (60, 62), (44, 72), (20, 77), (0, 78)]
    part(name + '__cap', 'Chrome', turned(cap if L == 0 else [(0, 28), (98, 30), (92, 46), (62, 56), (40, 74), (0, 78)], mid, o, exactly=(24, 18, 12, 8)[L]))


def inside(c, L, let, part, both):
    box, rod, strip, turned, sheet, cutter, cutter_end, taper, outline = c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.taper, c.outline
    lod = lambda *v: c.pick(L, *v)                                                   # noqa: E731
    A = c.AXLE
    openings = ' | cut(_cockpit) | cut(_doorsR) | cut(_doorsL)'

    # ================= the lining, the floor, the scuttle, the wall behind the seats
    N = c.skin(A - 770, A - 1905, lod(13, 11, 8, 5), lod(14, 11, 9, 7), (23.0, 23.0, 26.0, 26.0)[L])
    part('Mesh06__lining', 'Cloth', sheet(N, 8) + openings)
    x_at = lambda z, y, d: float(c.side_x(z, y)) - d                          # noqa: E731
    way = [(A - 560, 560), (A - 590, 470), (A - 640, 380), (A - 700, FLOOR), (A - 1000, FLOOR), (A - 1400, FLOOR), (A - 1800, FLOOR)]
    part('Mesh06__floor', 'Black', sheet([[(t * x_at(z, max(y, 330), 20), y, z) for t in np.linspace(-1, 1, lod(7, 5, 4, 3))] for z, y in way], 5))
    t_ = np.linspace(-1, 1, lod(11, 9, 5, 5))
    part('Mesh06__scuttle', 'Black', sheet([[(t * x_at(A - 556, y, 20), y, A - 556) for t in t_] for y in (540, 700, 860)] + [[(t * 470, c.top_y(A - 556, 470 * abs(t)) - 10, A - 556) for t in t_]], 5))
    # the underside of the cowl, above the dashboard: no daylight comes in under it
    part('Mesh06__cowl', 'Black', sheet(c.skin(A - 545, A - 800, lod(4, 3, 3, 3), lod(13, 11, 9, 7), 14.0), 5) + ' | cut(_cockpit)')
    fore = a([c.section(q, lod(22, 18, 12, 9))[:lod(15, 12, 8, 6)] for q in np.linspace(A - 545, A - 790, lod(6, 4, 3, 3))])
    part('Mesh06__kick', 'Cloth', *[sheet(c.pushed(fore * a((s, 1, 1)), -21), 5) for s in both])
    wall = [(FLOOR, A - 1770), (600, A - 1800), (900, A - 1835), (1020, A - 1862)]
    part('Mesh06__wall', 'Cloth', sheet([[(t * x_at(z, y, 26), y, z) for t in np.linspace(-1, 1, 5)] for y, z in wall[:3]] + [[(t * 440, 1020, A - 1862) for t in np.linspace(-1, 1, 5)]], 6))
    # the tunnel between the seats with the gear lever's leather boot
    sec = lambda h: ((-92, FLOOR - 4), (-76, FLOOR + h * 0.72), (-42, FLOOR + h), (42, FLOOR + h), (76, FLOOR + h * 0.72), (92, FLOOR - 4))       # noqa: E731
    part('Mesh09__tunnel', 'Black', c.solid_of([[(x, y, z) for x, y in sec(h)] for z, h in ((A - 600, 168), (A - 760, 140), (A - 940, 96), (A - 1760, 92))]), last=1)

    # ================= the dashboard: a board of wood that follows the scuttle, a padded roll above it
    face = A - 1000.0
    X = np.linspace(-1, 1, lod(21, 13, 7, 5))
    roof = lambda x: c.top_y(A - 975, min(abs(x), 560)) - 30                  # noqa: E731
    wide = x_at(A - 985, 900, 30)
    low = lambda t: 842 + 26 * t * t                                         # noqa: E731
    tops = [max(roof(t * wide), low(t) + 24) for t in X]
    tops = [min(v, 1062) for v in tops]
    board = [(t * wide, v) for t, v in zip(X, tops)] + [(t * wide, low(t)) for t in X[::-1]]
    part('Mesh06__dash', 'Wood', c.solid_of([[(x, y, face + d) for x, y in board] for d in (0, 16)]))
    part('Mesh06__ledge', 'Cloth', sheet([[(t * wide, v - 1, face + d) for t, v in zip(X, tops)] for d in (-4, 12, 34)], 8), last=1)
    at = lambda x, y, d=0.0: (x, y, face - d)                               # noqa: E731
    if L < 2:                                                               # the one big dial, left of the wheel, with the clock in it
        part('Mesh06__dial', 'Ivory', turned([(0, -4), (76, -4), (76, 5), (0, 5)], at(66, 952), (0, 0, -1), 40))
        part('Mesh06__dialring', 'Chrome', turned([(74, -4), (85, -4), (85, 7), (80, 12), (74, 8), (74, -4)], at(66, 952), (0, 0, -1), 40), last=0)
    if L == 0:
        glove = c.rounded([(-474, 888), (-196, 880), (-196, 978), (-474, 986)], 18, 3)
        part('Mesh06__glove', 'Black', cutter_end(glove, face - 1.5, face + 6))
        part('Mesh06__gloverim', 'Wood', c.loop([(x, y, face - 2) for x, y in c.spaced(glove, 90, True)], 5, 5))
        lid = c.rounded([(390, 886), (506, 890), (506, 956), (390, 952)], 9, 3)
        part('Mesh06__box', 'Seat', cutter_end(lid, face - 9, face + 4))
        part('Mesh06__boxrim', 'Chrome', c.loop([(x, y, face - 5) for x, y in c.spaced(lid, 90, True)], 3, 4), turned([(0, 0), (6, 0), (6, 7), (0, 9)], at(492, 921, 9), (0, 0, -1), 10))
        knob = [(0, -2), (6, -2), (6, 10), (13, 14), (14, 24), (9, 30), (0, 31)]
        part('Mesh06__knobs', 'Black', *[turned(knob, at(x, y), (0, 0, -1), exactly=8) for x, y in ((-48, 978), (-48, 918), (176, 905), (160, 1000), (196, 1004))])
        part('Mesh06__switches', 'Chrome', *[turned([(0, -2), (r, -2), (r, 5), (r * 0.6, 9), (0, 10)], at(x, y), (0, 0, -1), exactly=10) for x, y, r in ((-88, 1000, 12), (-88, 950, 15), (4, 866, 9), (126, 868, 9), (-140, 940, 11))],
             *[turned([(0, -2), (7, -2), (6, 4), (0, 5)], at(s * x, y), (0, 0, -1), exactly=8) for s in both for x, y in ((532, 900), (528, 960))])
        part('Mesh06__tell', 'Red', turned([(0, 0), (8, 0), (7, 7), (0, 9)], at(-88, 1000, 7), (0, 0, -1), 10), turned([(0, -2), (9, -2), (8, 6), (0, 8)], at(160, 958), (0, 0, -1), 10))
        part('Mesh06__clamp', 'Chrome', cutter_end(c.rounded([(262, 858), (338, 858), (338, 926), (262, 926)], 8, 2), face - 10, face + 4))
        # the pockets in the side panels ahead of the doors
        part('Mesh06__pockets', 'Cloth', *[c.solid_of([[(s * (x_at(z, y, 27) - d * k), y, z) for z, y, k in ((A - 690, 560, 1), (A - 800, 560, 1), (A - 804, 742, 0.3), (A - 686, 742, 0.3))] for d in (0, 24)]) for s in both])
        # where the door's lock and the seats' rails are
        part('Mesh08__rails', 'Black', *[box(m + s * 190 - 14, m + s * 190 + 14, FLOOR, FLOOR + 62, A - 1540, A - 1160) for m in (-290, 290) for s in both])

    # ================= the steering column, the levers, the pedals
    top, low_ = WHEEL_AT + COLUMN * 30, WHEEL_AT + COLUMN * 520
    part('Mesh06__column', 'Black', rod([top, low_], 19, 14), last=1)
    if L == 0:
        part('Mesh06__collar', 'Chrome', turned([(0, 0), (27, 0), (30, 6), (30, 40), (24, 48), (0, 48)], WHEEL_AT + COLUMN * 42, COLUMN, 18))
    way = [(8, FLOOR + 130, A - 800), (8, 520, A - 812), (8, 600, A - 850), (8, 660, A - 900)]
    part('Prism01__lever', 'Black', rod(c.spline(way, lod(12, 7, 4, 3)), 8, 8), last=1)
    part('Prism01__knob', 'Black', turned([(0, -22), (12, -19), (21, -9), (23, 1), (19, 12), (10, 20), (0, 22)], (8, 674, A - 912), (0, 0.76, -0.65), 20), last=1)
    if L == 0:
        part('Prism01__boot', 'Seat', turned([(0, 0), (64, 0), (60, 14), (40, 50), (26, 100), (16, 134), (13, 142), (0, 142)], (8, FLOOR + 112, A - 800), (0, 0.97, -0.10), 18))
        part('Prism01__brake', 'Black', taper([(112, FLOOR, A - 1060), (112, 420, A - 1040), (112, 530, A - 1002), (112, 600, A - 972)], ((16, 5), (13, 5), (11, 9), (12, 11)), (0, 0.3, 1), 8))
    for k, x in (('a', 408), ('b', 302), ('c', 214)):
        u, n = a((0, 0.86, 0.51)), a((0, 0.51, -0.86))
        o = a((x, 452.0, A - 690))
        part('pedal00__arm' + k, 'Black', rod(c.spline([(x, 560, A - 575), (x, 520, A - 606), (x, 480, A - 650), (x, 454, A - 682)], lod(7, 4, 3, 3)), 7, 6), last=1)
        if k == 'a':
            q = c.rounded([(-22, -52), (22, -52), (22, 52), (-22, 52)], 9, 1)
        else:
            q = [(30 * np.sin(t), 34 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, (14, 8, 6, 4)[L], endpoint=False)]
        part('pedal00__tread' + k, 'Rubber', c.solid_of([[o + u * v + n * d + a((w, 0, 0)) for w, v in q] for d in (0, 10)]), last=1)

    thin = SimpleNamespace(loop=lambda P, r, n: c.loop(P, 5.5 if P[0][1] > 450 else 4.5, 4), solid_of=c.solid_of)
    # ================= the seats: two cushions, the back in two halves, pale leather; the rumble seat's cushion and back in their well
    cushion = [(A - 1630, 360, 0), (A - 1210, 360, 0), (A - 1172, 400, 1), (A - 1168, 476, 1), (A - 1190, 528, 1), (A - 1240, 546, 1), (A - 1420, 536, 1), (A - 1590, 522, 0.7), (A - 1634, 508, 0)]
    rest = [(A - 1596, 510, 0), (A - 1604, 580, 1), (A - 1622, 720, 1), (A - 1652, 880, 1), (A - 1686, 1000, 1), (A - 1716, 1062, 1), (A - 1752, 1084, 0.8), (A - 1792, 1076, 0.5), (A - 1822, 1040, 0), (A - 1808, 900, 0), (A - 1776, 700, 0), (A - 1752, 510, 0)]
    for name, x0, x1 in (('Mesh08__r', 6, 556), ('Mesh08__l', -556, -6)):
        seat(thin, L, _renamed(part, name), 'X', x0, x1, cushion, rest, 4, True)
    well = [(A - 1835, 334), (A - 2050, 334), (A - 2440, 334), (A - 2462, 400), (A - 2540, 640), (A - 2640, 862), (A - 2700, 900)]
    part('Object04__well', 'Steel', sheet([[(t * (498 if y < 800 else 462), y, z) for t in np.linspace(-1, 1, lod(5, 3, 3, 3))] for z, y in well], 5) + ' | intersect(_under)', *[sheet([[(s * 498, lo, z), (s * 498, 1030, z)] for z, lo in ((A - 1835, 334), (A - 2050, 334), (A - 2440, 334), (A - 2540, 640), (A - 2700, 890))], 5) + ' | intersect(_under)' for s in both])
    low_c = [(A - 2460, 396, 0), (A - 2120, 396, 0), (A - 2086, 430, 1), (A - 2084, 500, 1), (A - 2104, 538, 1), (A - 2150, 552, 1), (A - 2300, 546, 1), (A - 2440, 532, 0.7), (A - 2470, 516, 0)]
    low_b = [(A - 2454, 520, 0), (A - 2470, 600, 1), (A - 2510, 740, 1), (A - 2548, 840, 1), (A - 2572, 872, 0.6), (A - 2606, 862, 0), (A - 2596, 800, 0), (A - 2548, 640, 0), (A - 2500, 520, 0)]
    if L < 3:
        seat(thin, L, _renamed(part, 'Object04__'), 'X', -430, 430, low_c, low_b, 6, True)
    if L < 2:                                                               # the hatch's frame below the deck
        o = a(c.spaced(outline(c.HATCH, 5), lod(130, 170, 300, 400), True))
        part('Object04__frame', 'Steel', c.bead([c.on_top(x, z, -14) for x, z in o], ((-14, -3), (14, -3), (14, 3), (-14, 3)), (0, 1, 0.1), True))

    # ================= below
    rows = []
    for z in c.stations(lod(22, 12, 7, 4), A + 250, A - 3405):
        q = c.section(z)[0]
        w = abs(float(q[0])) - 4
        rows.append([(t * w, q[1] + 8, z) for t in np.linspace(-1, 1, lod(7, 5, 3, 3))])
    part('Mesh07__pan', 'Chassis', sheet(rows, 5) + ' | cut(_arches)')
    R, r = c.REAR_AXLE, 403
    for s in both:
        t = np.radians(np.linspace(-6, 186, (11, 9, 6, 5)[L]))
        arc = [(335 + r * np.sin(u), R + r * np.cos(u)) for u in t]
        out = lambda z, y: max(540.0, float(c.side_x(z, y)) - 4)              # noqa: E731
        part('Mesh07__well%s' % 'LR'[s > 0], 'Chassis', sheet([[(s * 514, y, z) for y, z in arc], [(s * out(z, max(y, 300)), y, z) for y, z in arc]], 4), cutter([(z, y) for y, z in arc], *sorted((s * 511, s * 517))), last=2)
    part('Mesh07__splash', 'Chassis', *[sheet([[(s * x, y, z) for y in (300, 470)] for x, z in ((float(c.side_x(A - 560, 440)) - 30, A - 560), (715, A - 560))], 4) for s in both], last=1)
    part('Mesh07__tube', 'Chassis', rod([(0, 268, A + 180), (0, 268, R + 120)], 58, 14), last=2)
    part('Mesh07__exhaust', 'Chassis', rod(c.spline([(-180, 262, A - 120), (-196, 246, A - 300), (-200, 240, A - 700), (-200, 240, A - 1700), (-220, 236, A - 2000), (-330, 200, A - 2320), (-352, 196, A - 2600), (-340, 236, A - 3000), (-336, 246, A - 3420)], lod(18, 12, 8, 6)), 20, 10), last=1)
    if L < 2:
        part('Mesh07__silencer', 'Chassis', turned([(0, -280), (28, -280), (56, -262), (56, 262), (28, 280), (0, 280)], (-200, 240, A - 1250), (0, 0, 1), 20))
        # the transverse springs, the flat engine with its fan's housing as one sees them through the wheels
        spring = lambda z, y, w: [a((x, y + 46 * (1 - (abs(x) / w) ** 2), z)) for x in np.linspace(-w, w, lod(9, 5, 3, 3))]        # noqa: E731
        part('Mesh07__springs', 'Chassis', *[strip(spring(z, y, w), wide, t, up=(0, 0, 1)) for z, y, w, wide, t in ((A, 420, 520, 58, 34), (A + 62, 250, 520, 52, 22), (R, 440, 500, 62, 42))])
        part('Mesh07__engine', 'Black', box(-150, 150, 300, 560, A - 330, A + 180) + (' | bevel(all,24)' if L == 0 else ''), *[rod([(s * 140, 430, A + z), (s * 262, 430, A + z)], 62, 12) for s in both for z in (-60, -210)], turned([(0, 0), (170, 0), (170, 60), (120, 90), (0, 90)], (0, 600, A - 40), (0, 0, 1), 22))
    if L == 0:
        part('Mesh07__brakes', 'Black', *[turned([(0, -24), (136, -24), (136, 2), (0, 8)], (s * 536, 335, z), (s, 0, 0), exactly=14) for s in both for z in (A, R)])
        part('Mesh07__sills', 'Chassis', *[box(*sorted((s * 300, s * 346)), 258, 306, A - 2100, A - 560) for s in both])
        part('Mesh07__tank', 'Chassis', box(-300, 300, 262, 292, A - 3160, A - 2900))
    part('AXIS00__beam', 'Chassis', *[rod([(s * 120, 330, A), (s * 540, 335, A)], 24, 12) for s in both], last=2)
    part('AXIS01__beam', 'Chassis', *[rod([(s * 60, 338, R), (s * 540, 335, R)], 30, 12) for s in both], last=2)
    if L < 2:
        part('AXIS01__diff', 'Chassis', turned([(0, -104), (40, -104), (96, -50), (112, 0), (96, 50), (40, 104), (0, 104)], (0, 335, R), (1, 0, 0), 20))


def _renamed(part, name):
    """seat() names its parts X__cushion and so on: here they get a name that says which seat."""
    return lambda n, *v, **k: part(name + n.split('__')[1], *v, **k)


def wheel(c, L, let, part, both):
    """About their own frames: the wheel (its outside to the left) and the steering wheel."""
    rod, turned, pts = c.rod, c.turned, c.pts
    lod = lambda *v: c.pick(L, *v)                                                   # noqa: E731
    wheel_at(c, L, part, 'WHEEL', (0, 0, 0), (-1, 0, 0))
    # the steering wheel, black: a rim ribbed behind, three spokes that widen into the hub, the horn's button
    mid, R = (0, 0, 0), 196
    u = np.linspace(0, 2 * np.pi, lod(44, 26, 12, 8), endpoint=False)
    part('SWHEEL__rim', 'Black', 'sweep(circle2d(%d,segs=%d),%s,closed=true)' % (12, lod(9, 6, 4, 3), pts([(R * np.sin(t), R * np.cos(t), 0) for t in u])))
    spokes = []
    for t in np.radians((30, 180, 270)):
        q = lambda r, z: (r * np.sin(t), r * np.cos(t), z)                     # noqa: E731,B023
        side = (np.sin(t), np.cos(t), 0)
        spokes.append(c.taper([q(24, 20), q(70, 18), q(130, 9), q(R - 4, 0)], ((8, 21), (7, 13), (6, 11), (6, 13)), (0.001, 0.001, 1), 8) if L < 2 else rod([q(20, 18), q(R - 4, 0)], 9, 4))
        del side
    part('SWHEEL__spokes', 'Black', *spokes, last=2)
    part('SWHEEL__hub', 'Black', turned([(0, -42), (22, -42), (34, -34), (42, -16), (40, 2), (30, 10), (27, 16), (0, 18)] if L == 0 else [(0, -42), (40, -16), (30, 12), (0, 18)], mid, (0, 0, -1), 24), last=2)
    if L == 0:
        part('SWHEEL__button', 'Chrome', turned([(26, 12), (31, 12), (31, 17), (28, 20), (25, 17), (26, 12)], mid, (0, 0, -1), 24))
