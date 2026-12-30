"""The list of parts of the Sd.Kfz. 222: hull, turret, guns and what is inside (tools/sdkfz222_source.py has its planes and corners and explains the axes; X right, Y up, Z ahead, mm).

What is fixed to the outside, the wings and the wheels are in sdkfz222_outside.py. Near by, the car may have as many vertices as it needs (about 100,000); each level after it has a third.
"""
import numpy as np

from sdkfz222_kit import belt, cone, eye, grab, hinge, nut, out_of, skin, slab, toggle, unit

a_ = np.array
CENTRE = a_((0.0, 1000, 0))
BOTH = ((1, 'R'), (-1, 'L'))
GUN = (0.0, 1870.0, -120.0)                              # the cannon's trunnion: its bore's height, and where it turns
MG = (-315.0, 1965.0, 70.0)                              # the machine gun's
MUZZLE = 1420.0
HINGE = 97                                               # the wire screens stand open so far (degrees)
FOLD = 105.0, 42                                         # they are bent: so far from the hinge, by so many degrees
AX = (0, 0, 1)


def plate_of(s, names, side=1, both=False):
    P = [s.corner(n, side) for n in names]
    if both:
        P += [s.corner(n, -side) for n in names[::-1]]
    m = np.mean(P, 0)
    return s.Plate(P, m + (m - CENTRE) * 0.5)


def hull_planes(s):
    """The hull's plates by name; the sides as {'R':, 'L':}."""
    side = lambda *n: {q: plate_of(s, n, k) for k, q in BOTH}               # noqa: E731
    return dict(FORE=side('P1', 'P2', 'P3', 'N', 'K1', 'D1'), SIDE=side('D1', 'K1', 'K2', 'D2'), HIND=side('D2', 'K2', 'T1', 'E1', 'D3'), LOWF=side('K1', 'N', 'B', 'L1'),
                LOW=side('K1', 'K2', 'L2', 'L1'), LOWH=side('K2', 'T1', 'V', 'L2'), CHEEK=side('N', 'P4', 'P5', 'B'), DRIVER=plate_of(s, ('P1', 'P2'), 1, True),
                GLACIS=plate_of(s, ('P2', 'P3'), 1, True), NOSE=plate_of(s, ('P3', 'N', 'P4'), 1, True), ENGINE=plate_of(s, ('D3', 'E1'), 1, True), BACK=plate_of(s, ('E1', 'T1'), 1, True),
                DECK=plate_of(s, ('P1', 'D1', 'D2', 'D3'), 1, True))


def parts(s, c, L, part, kind):
    from sdkfz222_outside import outside
    H = hull_planes(s)
    hull(s, c, L, part, H)
    turret(s, c, L, part)
    guns(s, c, L, part)
    inside(s, c, L, part, H)
    outside(s, c, L, part, kind, H)


SEAMS = (('P1', 'P2'), ('P2', 'P3'), ('P3', 'N'), ('N', 'P4'), ('P4', 'P5'), ('N', 'K1'), ('K1', 'D1'), ('P1', 'D1'), ('D1', 'D2'), ('K1', 'K2'), ('D2', 'K2'), ('D2', 'D3'), ('D3', 'E1'), ('E1', 'T1'),
         ('K2', 'T1'), ('K1', 'L1'), ('K2', 'L2'), ('T1', 'V'), ('N', 'B'))


def hull(s, c, L, part, H):
    box, rod, turned, f, pts, corner, Plate, rect = c.box, c.rod, s.turned, c.f, c.pts, s.corner, s.Plate, s.rect
    lod = lambda *v: v[L]                                                   # noqa: E731
    plate = lambda n, both=False: plate_of(s, n, 1, both)                   # noqa: E731
    FORE, SIDE, HIND, LOWF, LOW, LOWH, CHEEK = (H[k] for k in 'FORE SIDE HIND LOWF LOW LOWH CHEEK'.split())
    DRIVER, GLACIS, NOSE, ENGINE, BACK, DECK = (H[k] for k in 'DRIVER GLACIS NOSE ENGINE BACK DECK'.split())
    T = 9.0

    # the openings of the visors: two ahead, one on each side; (plate, middle, wide, tall)
    front = [(DRIVER, DRIVER.on(x=-188, y=1522), 330, 118), (DRIVER, DRIVER.on(x=205, y=1522), 210, 104)]
    beside = {q: (FORE[q], FORE[q].on(y=1545, z=590), 200, 100) for _, q in BOTH}
    # the doors, in the lower plates ahead of the crease's rear corner: (Z, Y)
    DOOR = [(324, 560), (324, 1392), (360, 1384), (905, 1205), (985, 1120), (985, 800), (800, 560)]
    door = {q: [LOWF[q].uv(LOWF[q].on(z=z, y=y)) for z, y in DOOR] for _, q in BOTH}
    walls = [DRIVER.whole(T, [rect(*v, 14, 1) for v in front] if L < 2 else [])]
    for _, q in BOTH:
        walls += [FORE[q].whole(T, [rect(*beside[q], 12, 1)] if L < 2 else []), SIDE[q].whole(T), HIND[q].whole(T),
                  LOWF[q].whole(T, [door[q]] if L < 1 else []), LOW[q].whole(T), LOWH[q].whole(T), CHEEK[q].whole(T)]
    walls += [GLACIS.whole(T), NOSE.whole(T), ENGINE.whole(T), BACK.whole(T), plate(('P4', 'P5'), True).whole(T), plate(('T1', 'V'), True).whole(T), plate(('P5', 'B'), True).whole(T)]
    ring = s.RING + [(-x, z) for x, z in s.RING[::-1]]
    circle = lambda r, n=lod(56, 28, 16, 12): [(r * np.sin(t), s.TURRET + r * np.cos(t)) for t in np.arange(n) * 2 * np.pi / n]     # noqa: E731
    hole = [DECK.uv((x, s.DECK, z)) for x, z in circle(s.OPENING)]
    walls.append(DECK.whole(T, [hole]))
    part('telo__plates', 'Paint', *walls)
    part('telo__floor', 'Inside', plate(('B', 'L1', 'L2', 'V'), True).whole(T))
    # where the plates are welded: a low bead along each edge
    beads = []
    for a, b in SEAMS:
        for k, _ in BOTH:
            A, B = corner(a, k), corner(b, k)
            pull = lambda p: p - unit(p - (0, 1000, np.clip(p[2], -1500, 1300))) * 3.4      # noqa: E731
            beads.append(rod([pull(A), pull(B)], 5.6, 6))
    for a in ('P1', 'P2', 'P3', 'D3', 'E1', 'T1', 'P4'):
        beads.append(rod([corner(a) - (0, 3, 0), corner(a, -1) - (0, 3, 0)], 5.6, 6))
    part('telo__welds', 'Paint', *beads, last=0)

    bolts, dark = [], []
    # ---- doors: a panel over the hole's edge with a lip, two hinges behind, the lock ahead
    for k, q in BOTH:
        d = 'DOOR0%d' % (1 if k > 0 else 0)
        P = np.array(door[q])
        m = P.mean(0)
        grown = lambda g: c.rounded(m + (P - m) * (1 + g / np.linalg.norm(P - m, axis=1))[:, None], 60, lod(5, 2, 1, 1))     # noqa: E731,B023
        T_ = LOWF[q]
        part(d + '__panel', 'Paint', T_.solid(grown(14), -2, 7), last=2)
        part(d + '__inner', 'Paint', T_.solid(grown(-22), -20, -5), T_.solid(grown(-60), -24, -17), last=0)
        n = out_of(T_)
        own, fit = [], []
        for y in (1290, 720):
            u, v = T_.uv(T_.on(z=318, y=y))
            fit += hinge(s, L, T_, u, v, 118, 44, own, 'v', 7, 11)
        u, v = T_.uv(T_.on(z=880, y=1010))
        fit += [slab(s, T_, u, v, 62, 92, 5, 13, 14), turned([(19, 0), (19, 14), (12, 20), (0, 20)], T_.at(u, v + 12, 12), n, 10),
                rod([T_.at(u, v + 12, 26), T_.at(u + 10, v + 6, 40), T_.at(u + 62, v - 8, 42), T_.at(u + 118, v - 22, 40)], 8, 8), eye(s, T_, u - 6, v - 62, 15, 5)]
        u, v = T_.uv(T_.on(z=905, y=880))
        fit += [grab(s, T_, u, v, 120, 36, 7, 'v')]
        part(d + '__fittings', 'Paint', *fit, last=1)
        part(d + '__bolts', 'Paint', *own, last=0)
        # inside: the lock's rods, a pocket of canvas
        u, v = T_.uv(T_.on(z=640, y=1010))
        part(d + '__lock', 'Dark', rod([T_.at(u - 6, v - 330, -34), T_.at(u - 6, v + 190, -34)], 8, 6), slab(s, T_, u, v, 70, 100, -48, -22, 8, 1), last=0)
        part(d + '__pocket', 'Canvas', slab(s, T_, u - 6, v - 200, 260, 190, -50, -25, 24, 2, ' | bevel(outer_rim,9)'), slab(s, T_, u - 6, v - 128, 268, 70, -58, -46, 14, 1), last=0)
    # a wedge-shaped tool box on the right hand door, wider above (its lid opens upwards)
    q = LOWF['R']
    u, v = q.uv(q.on(z=640, y=850))
    wedge = lambda g, v0, v1, w1, w2: s.hull_of([q.at(u + a * (108 + g), v0 + v, w) for a in (-1, 1) for w in (4, w1)] + [q.at(u + a * (108 + g), v1 + v, w) for a in (-1, 1) for w in (4, w2)])     # noqa: E731
    part('DOOR01__box', 'Paint', wedge(0, -140, 118, 66, 112), wedge(7, 112, 126, 118, 118), last=2)
    F = Plate([q.at(u - 108, v - 140, 66), q.at(u + 108, v - 140, 66), q.at(u + 108, v + 118, 112), q.at(u - 108, v + 118, 112)], q.at(u, v, 400))
    fu, fv = F.uv(q.at(u, v, 90))
    part('DOOR01__boxbolts', 'Paint', *[nut(s, F.at(fu + a * 98, fv + b), out_of(F), 5, 3) for a in (-1, 1) for b in range(-125, 95, 42)], last=0)
    part('DOOR01__boxlatches', 'Paint', *[toggle(s, L, F, fu + a * 62, fv + 104, 0, 0.8) for a in (-1, 1)], last=1)

    # ---- visors, open: the thick flaps stand up on their hinges, as crews drove
    def flap(p, mid, wide, tall, grow, up, out):
        u, v = p.uv(mid)
        w, h = wide / 2 + grow, tall + 2 * grow - 12
        top = v + tall / 2 + 14
        k = np.hypot(up, out)
        up, out = up / k, out / k
        A = [p.at(u + x, top + h * t * up, 16 + h * t * out) for x, t in ((-w, 0), (w, 0), (w, 1), (-w, 1))]
        return Plate(A, A[0] + p.at(0, 0, 100) - p.at(0, 0, 0)), A, h
    lids, hinges, arms, blocks = [], [], [], []
    for p, mid, w, h, grow, up, out in [(*v, 24, 0.80, 0.60) for v in front] + [(*beside[k], 22, 0.32, 0.95) for _, k in BOTH]:
        F, A, tall = flap(p, mid, w, h, grow, up, out)
        at = lambda a, b, z=0.0: F.uv(A[0] + (A[1] - A[0]) * a + (A[3] - A[0]) * b)      # noqa: E731,B023
        U = [F.uv(x) for x in A]
        lids.append(F.solid(c.rounded(U, 18, lod(3, 1, 0, 0)), -13, 0))
        (u0, v0), (ux, _), (_, vy) = at(0.5, 0.5), at(1, 0.5), at(0.5, 1)
        wide = abs(ux - u0) * 2
        if L < 2:                                                           # a raised field on both sides, the slit in it
            lids += [slab(s, F, u0, v0, wide - 54, tall - 54, -20, -10, 16, lod(3, 1, 0, 0)), slab(s, F, u0, v0, wide - 70, tall - 64, -3, 6, 14, lod(3, 1, 0, 0))]
            blocks.append(slab(s, F, u0, v0, min(wide - 120, 150), 13, 3, 9.5))
        if L == 0:
            dark.append(slab(s, F, u0, v0, min(wide - 120, 150) + 34, 48, 4, 8, 8, 2))
            blocks.append(slab(s, F, u0, v0, min(wide - 120, 150), 11, -23, -17))
            bolts += [cone(s, F.at(u0 + a * (wide / 2 - 15), v0 + b * (tall / 2 - 15), 0), out_of(F), 6, 5) for a in (-1, 1) for b in (-1, 1)]
            bolts += [cone(s, F.at(u0 + a * (wide / 2 - 14), v0 + b * (tall / 2 - 14), -13), -out_of(F), 7, 6) for a in (-1, 1) for b in (-1, 1)]
        for a in ((0.24, 0.76) if L == 0 else (0.5,)):                      # knuckles on the edge, a leaf on the plate and one on the flap
            m = A[0] + (A[1] - A[0]) * a
            e, g = unit(A[1] - A[0]), (24 if L == 0 else wide * 0.36)
            hinges.append(rod([m - e * g, m + e * g], 10, 8))
            if L == 0:
                hinges.append(p.solid([p.uv(m - e * g), p.uv(m + e * g), p.uv(m + e * g) + (0, 30), p.uv(m - e * g) + (0, 30)], -2, 15))
                fu, fv = F.uv(m)
                hinges.append(slab(s, F, fu, fv + (18 if vy > v0 else -18), 2 * g - 6, 34, -19, -8))
        if L == 0:                                                          # the stays: a curved flat bar on each side, with the wing nut that holds it
            pu, pv = p.uv(mid)
            for a in (-1, 1):
                foot = p.at(pu + a * (w / 2 - 7), pv + h * 0.10, -6)
                tip = F.at(u0 + a * (wide / 2 - 34), v0 + (vy - v0) * 0.15, 4)
                m = (foot + tip) / 2 + (p.at(0, -1) - p.at(0, 0)) * 26 + out_of(p) * 22
                q = [(1 - t) ** 2 * foot + 2 * t * (1 - t) * m + t * t * tip for t in np.linspace(0, 1, 8)]
                arms.append(belt(s, q, 15, 5, p.at(1, 0) - p.at(0, 0)))
                bolts.append(nut(s, tip, unit(p.at(1, 0) - p.at(0, 0)) * -a, 9, 12))
    part('telo__visors', 'Paint', *lids, last=2)
    part('telo__visorslits', 'Dark', *blocks, last=1)
    part('telo__visorglass', 'Steel', *dark, last=0)
    part('telo__visorhinges', 'Paint', *hinges, last=1)
    part('telo__visorarms', 'Paint', *arms, last=0)

    def frame_of(p, mid, wide, tall):
        """A raised edge round an opening."""
        return p.solid(rect(p, mid, wide + 44, tall + 40, 18, lod(3, 1, 1, 1)), -2, 7, [rect(p, mid, wide, tall, 12, lod(3, 1, 1, 1))])
    part('telo__visorframes', 'Paint', *[frame_of(*v) for v in front + list(beside.values())], last=1)
    if L >= 2:                                                              # far away the open visors are dark
        part('telo__visorholes', 'Dark', *[v[0].solid(rect(*v), 0, 3) for v in front + list(beside.values())])
    # the rain strips: over the front visors, and round those at the side
    strips = [belt(s, [DRIVER.on(x=-392, y=1646) + out_of(DRIVER) * 9, DRIVER.on(x=392, y=1646) + out_of(DRIVER) * 9], 26, 7, (0, 0.8, 0.5))]
    for _, q in BOTH:
        p = FORE[q]
        n = out_of(p) * 10
        P = [p.on(z=300, y=1632) + n, p.on(z=690, y=1628) + n, p.on(z=752, y=1600) + n, p.on(z=790, y=1520) + n]
        strips += [belt(s, P[i:i + 2], 24, 6, unit(np.cross(P[i + 1] - P[i], n))) for i in range(3)]
    part('telo__drip', 'Paint', *strips, last=1)
    # a joint across the glacis, with the bolts of the plate that can be taken off over the gearbox
    if L == 0:
        g = GLACIS
        n = out_of(g)
        half = lambda z: np.interp(z, (1004, 1604), (493, 261))             # noqa: E731
        bolts += [cone(s, g.on(x=x, z=z), n, 8, 6) for z in (1052, 1560) for x in np.linspace(-half(z) + 60, half(z) - 60, 6)]
        bolts += [cone(s, g.on(x=k * (half(z) - 34), z=z), n, 8, 6) for k in (-1, 1) for z in np.linspace(1140, 1480, 4)]
    # lifting lugs and eyes for straps
    lugs = []
    for k, q in BOTH:
        p = SIDE[q]
        lugs += [eye(s, p, *p.uv(p.on(z=z, y=1590)), 20, 6) for z in (150, -560)]
        p = HIND[q]
        lugs += [eye(s, p, *p.uv(p.on(z=-920, y=1560)), 20, 6), eye(s, p, *p.uv(p.on(z=-1880, y=1330)), 20, 6)]
        p = LOW[q]
        lugs += [eye(s, p, *p.uv(p.on(z=z, y=1390)), 16, 5) for z in (190, -640)]
    part('telo__lugs', 'Paint', *lugs, last=0)

    # ---- the engine's hatches, the filler, the cover behind
    hs = []
    for k, q in BOTH:
        p = HIND[q]
        P = [p.uv(p.on(z=z, y=y)) for z, y in ((-1215, 1545), (-1215, 1190), (-1720, 1085), (-1790, 1100), (-1790, 1440), (-1640, 1500))]
        m = np.mean(P, 0)
        part('telo__hatch' + q, 'Paint', p.solid(c.rounded(P, 60, lod(5, 2, 1, 1)), -2, 6), None if L else p.solid(c.rounded(m + (a_(P) - m) * 0.88, 52, 4), 4, 9), last=2)
        n = out_of(p)
        for z in (-1330, -1560):
            o = p.on(z=z, y=1512 + (z + 1215) * 0.10)
            u, v = p.uv(o)
            hs += hinge(s, L, p, u, v, 96, 40, bolts, 'u', 5, 9)
        for z, y in ((-1262, 1262), (-1700, 1226)):                         # the locks at its lower edge
            u, v = p.uv(p.on(z=z, y=y))
            hs += [turned([(25, 4), (25, 15), (17, 21), (0, 21)], p.at(u, v), n, 12)] + ([] if L else [slab(s, p, u, v, 58, 13, 17, 30, 5, 1)])
        hs.append(grab(s, p, *p.uv(p.on(z=-1500, y=1300)), 130, 36, 8))
    part('telo__hatchfittings', 'Paint', *hs, last=0)
    p = HIND['L']
    n = out_of(p)
    o = p.on(z=-1040, y=1400)
    part('telo__filler', 'Paint', turned([(60, -4), (60, 9), (52, 9), (52, 20), (44, 27), (0, 27)], o, n, 18), None if L else slab(s, p, *p.uv(o), 74, 12, 24, 36, 5, 1), last=1)
    P = [ENGINE.uv(ENGINE.on(x=x, z=z)) for x, z in ((-250, -1990), (250, -1990), (430, -1230), (-430, -1230))]
    m = np.mean(P, 0)
    part('telo__cover', 'Paint', ENGINE.solid(c.rounded(P, 34, lod(4, 1, 1, 1)), -2, 8), last=2)
    part('telo__coverrim', 'Paint', ENGINE.solid(c.rounded(m + (a_(P) - m) * 0.90, 30, 4), 6, 12, [c.rounded(m + (a_(P) - m) * 0.86, 26, 4)]), last=0)
    fit = []
    n = out_of(ENGINE)
    for x in (-270, 270):
        u, v = ENGINE.uv(ENGINE.on(x=x, z=-1226))
        fit += hinge(s, L, ENGINE, u, v, 110, 42, bolts, 'u', 6, 10)
    for x in (-150, 150):
        fit.append(grab(s, ENGINE, *ENGINE.uv(ENGINE.on(x=x, z=-1860)), 130, 38, 8))
    if L == 0:
        for x in (-215, 215):
            u, v = ENGINE.uv(ENGINE.on(x=x, z=-1985))
            fit += [slab(s, ENGINE, u, v, 40, 64, 5, 15, 8, 2), turned([(14, 0), (14, 13), (0, 17)], ENGINE.at(u, v, 14), n, 8)]
        bolts += [cone(s, ENGINE.on(x=k * np.interp(z, (-1990, -1230), (278, 458)), z=z), n, 8, 6) for k in (-1, 1) for z in np.linspace(-1930, -1300, 6)]
    part('telo__coverfittings', 'Paint', *fit, last=1)
    # the rear plate's bolted panel (for the starting handle and the drain), and a row of bolts along each side
    if L == 0:
        n = out_of(BACK)
        bolts += [cone(s, BACK.on(x=k * np.interp(y, (770, 1391), (425, 250)), y=y), n, 8, 6) for k in (-1, 1) for y in np.linspace(815, 1345, 9)]
    u, v = BACK.uv(BACK.on(x=0, y=858))
    part('telo__flap', 'Paint', slab(s, BACK, u, v, 190, 90, -2, 7, 16, lod(3, 1, 1, 1)), last=1)
    if L == 0:
        bolts += [nut(s, BACK.at(u + a * 80, v + b * 30, 6), out_of(BACK), 9, 7) for a in (-1, 1) for b in (-1, 1)]
    part('telo__bolts', 'Paint', *bolts, last=0)

    # ---- the turret's bearing on the deck
    flat = lambda P, y0, y1, r: 'extrude2d([%s],%s,%s,holes=[[%s]])' % (                                            # noqa: E731
        ','.join('(%s,%s)' % (f(z), f(-x)) for x, z in P[::-1]), f(y0), f(y1), ','.join('(%s,%s)' % (f(z), f(-x)) for x, z in circle(r)[::-1]))
    part('telo__ring', 'Paint', flat(circle(s.OPENING + 45), s.DECK - 2, s.FOOT + 1, s.OPENING), last=2)
    # the turret's floor plate, which turns with it: from its walls to the round hole; under it the teeth of the bearing's inner ring
    part('vez__base', 'Inside', flat([(x * 0.99, s.TURRET + (z - s.TURRET) * 0.99) for x, z in ring], s.FOOT + 1, s.FOOT + 8, s.OPENING + 4))
    if L == 0:
        part('vez__racebolts', 'Steel', *[turned([(0, -2), (9, -2), (9, 5), (0, 6)], (x, s.FOOT + 8, z), (0, 1, 0), 6, 6) for x, z in circle(s.OPENING + 26, 30)])


def turret(s, c, L, part):
    rod, turned, Plate, rect = c.rod, s.turned, s.Plate, s.rect
    lod = lambda *v: v[L]                                                   # noqa: E731
    W, foot, top = s.turret()
    F = W['front']
    bolts, fit = [], []
    names = ('R1', 'R2', 'R3', 'R4', 'rear', 'L4', 'L3', 'L2', 'L1')

    def slot(x, wide, deep):
        """A slit from the rim down, for a barrel."""
        a, b = F.uv(F.on(x=x - wide / 2, y=s.RIM - deep)), F.uv(F.on(x=x + wide / 2, y=s.RIM - deep))
        return [a, b, (b[0], b[1] + deep * 3), (a[0], a[1] + deep * 3)]
    SLOTS = sorted([(0, 118, 150), (MG[0], 120, 106)])
    if L < 3:
        lo, hi = [F.uv(p) for p in F.P[:2]], [F.uv(p) for p in F.P[2:]]
        rim, low = sorted([tuple(x) for x in hi]), sorted([tuple(x) for x in lo])
        V = rim[0][1]
        line = [low[0], low[1], rim[1]]
        cuts = [sorted([(q[0][0], q[0][1]), (q[1][0], q[1][1])]) for q in (slot(*k) for k in SLOTS)]
        for q in sorted(cuts, reverse=True):
            r = lod(26, 20, 0, 0)
            bow = [(q[1][0], q[1][1] + r), (q[1][0] - r * 0.3, q[1][1] + r * 0.3), (q[1][0] - r, q[1][1]), (q[0][0] + r, q[0][1]), (q[0][0] + r * 0.3, q[0][1] + r * 0.3), (q[0][0], q[0][1] + r)] if r else [q[1], q[0]]
            line += [(q[1][0], V)] + bow + [(q[0][0], V)]
        line.append(rim[0])
        slit = [rect(F, F.on(x=292, y=1820), 34, 120, 14, lod(3, 1, 0, 0))] if L < 2 else []
        walls = [F.solid(line, -8, 0, slit)]
        if L == 0:                                                          # flat iron round the slits' edges
            for q in cuts:
                u0, u1, v0 = q[0][0], q[1][0], q[0][1]
                fit += [F.solid([(u0 - 15, v0 + 8), (u0 - 1, v0 + 8), (u0 - 1, V - 6), (u0 - 15, V - 6)], -2, 6), F.solid([(u1 + 1, v0 + 8), (u1 + 15, v0 + 8), (u1 + 15, V - 6), (u1 + 1, V - 6)], -2, 6),
                        F.solid([(u0 + 10, v0 - 16), (u1 - 10, v0 - 16), (u1 - 10, v0 - 2), (u0 + 10, v0 - 2)], -2, 6)]
                bolts += [nut(s, F.at(u, v, 5), out_of(F), 5, 4) for u in (u0 - 8, u1 + 8) for v in np.linspace(v0 + 24, V - 22, 3)]
            u, v = F.uv(F.on(x=292, y=1820))                                # the sight's slit, with its sliding cover pushed aside
            fit += [F.solid(rect(F, F.on(x=292, y=1820), 58, 146, 20, 3), -2, 5, [rect(F, F.on(x=292, y=1820), 34, 120, 14, 3)])]
    else:
        walls = [F.whole(8)]
    walls += [W[k].whole(8) for k in names]
    part('vez__walls', 'Paint', *walls)
    n = len(top)
    mid = a_((0, 1800, s.TURRET))
    if L == 0:                                                              # the seams, and a flat edge all round above
        part('vez__welds', 'Paint', *[rod([foot[i] - unit(foot[i] - mid) * 3.2, top[i] - unit(top[i] - mid) * 3.2], 5.4, 6) for i in range(n)])
    lip = [p * a_((0.965, 1, 1)) + a_((0, -6, (s.TURRET - p[2]) * 0.035)) for p in top]
    part('vez__lip', 'Inside', *[belt(s, [lip[i], lip[(i + 1) % n]], 30, 10, (0, 1, 0)) for i in range(n - 1)], last=1)
    # ports with thick lids in the rear sides
    lids, dark = [], []
    for k in ('R3', 'L3'):
        T = W[k]
        u, v = T.uv(np.mean(T.P, 0))
        lids.append(slab(s, T, u, v, 185, 118, -1, 13, 18, lod(4, 1, 1, 1)))
        if L == 0:
            lids += [slab(s, T, u, v, 150, 86, 11, 18, 14, 3)]
            dark.append(slab(s, T, u, v - 6, 62, 10, 14, 20.5))
            bolts += [cone(s, T.at(u + a * 80, v + b * 46, 12), out_of(T), 6, 5) for a in (-1, 1) for b in (-1, 1)]
        if L < 2:
            for a in (-52, 52):
                fit += hinge(s, L, T, u + a, v + 64, 52, 24, bolts, 'u', 10, 8)
    part('vez__ports', 'Paint', *lids, last=2)
    # lifting hooks, bolts of the seats and of the ammunition's racks
    if L == 0:
        for k in ('R1', 'L1', 'R4', 'L4'):
            u, v = W[k].uv(np.mean(W[k].P, 0))
            bolts += [cone(s, W[k].at(u + a, v), out_of(W[k]), 10, 9) for a in (-70, 70)]
            fit.append(eye(s, W[k], u, v + 58, 19, 6))
        for k in ('R2', 'L2'):
            u, v = W[k].uv(np.mean(W[k].P, 0))
            bolts += [cone(s, W[k].at(u + a, v + b), out_of(W[k]), 8, 6) for a in (-190, -20, 150) for b in (-62, 62)]
    part('vez__fittings', 'Paint', *fit, last=1)
    part('vez__slits', 'Dark', *dark, last=0)
    # inside: racks with the cannon's magazines on both walls
    mags, rack = [], []
    if L < 2:
        for k in ('R2', 'L2'):
            T = W[k]
            side = 1 if k == 'R2' else -1
            zs = (-245, -178, -111) if L == 0 else (-178,)
            for z in zs:
                u, v = T.uv(T.on(z=z, y=1790))
                w = 52 if L == 0 else 186
                mags += [slab(s, T, u, v, w, 176, -60, -13, 7 if L == 0 else 0, 1)]
                if L == 0:
                    mags += [slab(s, T, u + d, v, 7, 168, -64, -56) for d in (-15, 0, 15)] + [slab(s, T, u, v + 92, w - 6, 12, -56, -18)]
            for y in (1720, 1840):
                A, B = (T.uv(T.on(z=z, y=y)) for z in (-292, -64))
                rack.append(belt(s, [T.at(*A, -8), T.at(*A, -70), T.at(*B, -70), T.at(*B, -8)], 20, 4, T.at(0, 1) - T.at(0, 0)))
    part('vez__magazines', 'Steel', *mags, last=1)
    part('vez__racks', 'Inside', *rack, last=1)
    part('vez__bolts', 'Paint', *bolts, last=0)

    # ---- the wire screens: half the roof each, turned up on the side walls. They are bent near the hinge, so that closed they make a low roof
    th, (near, bend) = np.radians(HINGE), FOLD
    for k, q in BOTH:
        A, B = top[1], top[2]
        along = unit(B - A)
        into = a_((-1.0, 0, 0)) - along * (a_((-1.0, 0, 0)) @ along)
        into /= np.linalg.norm(into)
        t1, t2 = th + np.radians(bend), th
        d1, d2 = (into * np.cos(t) + a_((0, 1.0, 0)) * np.sin(t) for t in (t1, t2))

        def place(a, w):
            """`a` along the hinge from its front end, `w` away from it."""
            p = A + along * a + d1 * min(w, near) + d2 * max(w - near, 0) + (14, 14, 0)      # noqa: B023
            return p * (k, 1, 1)                                                              # noqa: B023
        O = [(534, 167), (554, -254), (468, -625), (240, -800), (28, -800), (28, -300), (150, -120), (150, 318), (338, 318)]
        E_ = [((a_((x, s.RIM, z)) - A) @ along, (a_((x, s.RIM, z)) - A) @ into) for x, z in O]
        E_ = [(a, max(w, 0.0)) for a, w in E_]
        crossed = lambda g: sorted(a0 + (a1 - a0) * (g - w0) / (w1 - w0) for (a0, w0), (a1, w1) in zip(E_, E_[1:] + E_[:1]) if (w0 - g) * (w1 - g) < 0)      # noqa: E731,B023
        A0, A1 = crossed(near)[0], crossed(near)[-1]
        low = [(a, w) for a, w in E_ if w < near]
        up_ = [(a, w) for a, w in E_ if w > near]
        lowest = sorted(low)
        faces = ([(A1, near), (A0, near)] + lowest, [*up_])
        # the upper field's outline in its order, closed by the bend
        i = next(i for i in range(len(E_)) if E_[i][1] < near and E_[(i + 1) % len(E_)][1] > near)
        ring = []
        for j in range(1, len(E_) + 1):
            if E_[(i + j) % len(E_)][1] > near:
                ring.append(E_[(i + j) % len(E_)])
        ends = (A0, A1) if abs(ring[0][0] - A0) < abs(ring[0][0] - A1) else (A1, A0)
        faces = (faces[0], [(ends[0], near)] + ring + [(ends[1], near)])
        name = 'sito0%d__' % (1 if k > 0 else 0)
        edge, wires, small, handles = [], [], [], []
        for which, P in enumerate(faces):
            Q = [place(*p) for p in P]
            S = Plate(Q, np.mean(Q, 0) + a_((k * 500.0, 0 if which else -300, 0)))
            n_ = out_of(S)
            for j in range(len(Q)):
                if which and j == len(Q) - 1:
                    continue                                                # the bend has its bar already
                lift = n_ * (3.0 if j == len(Q) - 1 else 1.5 * (j % 2))             # (one lies on the next at the corners)
                edge.append(belt(s, [Q[j] + lift, Q[(j + 1) % len(Q)] + lift], 25, 7, n_))
                if L == 0:                                                  # angle iron: its other flange
                    m = unit(np.cross(Q[(j + 1) % len(Q)] - Q[j], n_))
                    m = m if m @ (np.mean(Q, 0) - Q[j]) < 0 else -m
                    edge.append(belt(s, [Q[j] + m * 11 - n_ * 10, Q[(j + 1) % len(Q)] + m * 11 - n_ * 10], 20, 5, m))
            U = np.array([S.uv(p) for p in Q])
            if which:                                                       # the bar across, a handle, the catch
                a, b = S.uv(place((A0 + A1) / 2 + 40, near)), S.uv(place((A0 + A1) / 2 + 40, max(w for _, w in E_) - (0 if L else 4)))
                hit = max(w for a_1, w in E_)
                edge.append(belt(s, [S.at(*a), S.at(*b)], 20, 6, n_))
                if L == 0:
                    handles.append(grab(s, S, *(a + (b - a) * 0.80 + (60, 0)), 120, 34, 6))
                    small += [nut(s, S.at(*(a + (b - a) * t), 3), n_, 5, 4) for t in np.linspace(0.06, 0.94, 7)]
            if L == 0:
                small += [nut(s, S.at(*(U[j] + (U[(j + 1) % len(U)] - U[j]) * t), 3), n_, 5, 4) for j in range(len(U) - which) for t in (0.2, 0.5, 0.8) if np.linalg.norm(U[(j + 1) % len(U)] - U[j]) > 120]
            step, e = lod(31, 62, 0, 0), lod(1.7, 2.6, 0, 0)
            for ax in (0, 1) if step else ():
                x = U[:, ax].min() + step * 0.6
                while x < U[:, ax].max() - 6:
                    hits = []
                    for j in range(len(U)):
                        p, r = U[j], U[(j + 1) % len(U)]
                        if (p[ax] - x) * (r[ax] - x) < 0:
                            hits.append(p[1 - ax] + (r[1 - ax] - p[1 - ax]) * (x - p[ax]) / (r[ax] - p[ax]))
                    hits.sort()
                    for y0, y1 in zip(hits[::2], hits[1::2]):
                        if y1 - y0 < 8:
                            continue
                        q4 = [(x - e, y0), (x + e, y0), (x + e, y1), (x - e, y1)]
                        wires.append(S.solid([p if ax == 0 else p[::-1] for p in q4], -1.5 + ax * 2.2, 0.5 + ax * 2.2))
                    x += step
        for t in (0.16, 0.84):                                              # hinges on the turret's edge
            o = (A + (B - A) * t + (10, 8, 0)) * (k, 1, 1)
            e = along * (k, 1, 1)
            if L < 2:
                small.append(rod([o - e * 40, o + e * 40], 11, 8))
        part(name + 'frame', 'Paint', *edge)
        part(name + 'small', 'Paint', *small, last=1)
        part(name + 'handle', 'Dark', *handles, last=0)
        if wires:
            part(name + 'wire', 'Paint', *wires, last=1)


def guns(s, c, L, part):
    box, rod, turned, f, pt, pts = c.box, c.rod, s.turned, c.f, c.pt, c.pts
    lod = lambda *v: v[L]                                                   # noqa: E731
    x, y, z = GUN
    B = lambda x0, x1, y0, y1, z0, z1, r=0: box(x0, x1, y0, y1, z0, z1) + (' | bevel(outer_rim,%g)' % r if r and L == 0 else '')      # noqa: E731
    small, bolts = [], []

    # ---- what turns with the turret: the pillar with the guns' fork, hand wheels, seats
    part('lafeta__pillar', 'Mount', turned([(170, 0), (170, 16), (120, 22), (76, 46), (62, 110), (58, 700), (80, 712), (80, 730), (74, 734), (74, 800), (0, 800)] if L < 2 else [(150, 0), (60, 60), (58, 700), (74, 720), (74, 800), (0, 800)], (0, 512, -200), (0, 1, 0), 20))
    if L == 0:
        bolts += [turned([(0, -2), (14, -2), (12, 12), (0, 12)], (145 * np.cos(t), 528, -200 + 145 * np.sin(t)), (0, 1, 0), 6, 6) for t in np.arange(8) * np.pi / 4]
        bolts += [turned([(0, -2), (9, -2), (8, 9), (0, 9)], (78 * np.cos(t), 1229, -200 + 78 * np.sin(t)), (np.cos(t), 0, np.sin(t)), 6, 6) for t in np.arange(8) * np.pi / 4 + 0.3]
        small += [s.hull_of([(70 * np.cos(t) + d * -np.sin(t), h, -200 + 70 * np.sin(t) + d * np.cos(t)) for d in (-6, 6) for h in (560, 700)] + [(150 * np.cos(t) + d * -np.sin(t), 530, -200 + 150 * np.sin(t) + d * np.cos(t)) for d in (-6, 6)])
                  for t in np.arange(4) * np.pi / 2 + 0.75]
    cheek = [(-290, 1318), (-270, 1330), (-110, 1330), (z + 58, y + 14), (z + 46, y + 36), (z + 22, y + 50), (z - 22, y + 50), (z - 46, y + 36), (z - 60, y + 10)] if L < 2 else [(-270, 1330), (-110, 1330), (z + 55, y + 20), (z, y + 48), (z - 55, y + 20)]
    part('lafeta__fork', 'Mount', B(-96, 96, 1296, 1338, -300, -104, 8),
         *['side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(a), f(b)) for a, b in cheek), *(f(v) for v in sorted((-sx * 78, -sx * 92)))) for sx in (1, -1)], last=2)
    if L < 2:                                                               # its stiffening webs, the bearings' caps
        small += [s.hull_of([(sx * d, h, q) for d in (91, 108) for h, q in ((1340, -262), (1340, -150), (1690, z - 20), (1690, z + 8))]) for sx in (1, -1)]
        small += [turned([(44, 0), (44, 14), (36, 22), (0, 22)], (sx * 92, y, z), (sx, 0, 0), 14) for sx in (1, -1)]
        bolts += [turned([(0, -2), (7, -2), (6, 8), (0, 8)], (sx * 105, y + 38 * np.cos(t), z + 38 * np.sin(t)), (sx, 0, 0), 6, 6) for sx in (1, -1) for t in np.arange(6) * np.pi / 3] if L == 0 else []
    # the toothed arc and its pinion
    n = lod(46, 12, 6, 0)
    if n:
        arc = [(150 * np.cos(t), 150 * np.sin(t)) for t in np.linspace(np.pi * 0.62, np.pi * 1.52, n)]
        if L == 0:
            arc = [q for i, (a, b) in enumerate(arc) for q in ((a, b), (a * 1.05, b * 1.05))[::-1 if i % 2 else 1]]
        P = arc + [(118 * np.cos(t), 118 * np.sin(t)) for t in np.linspace(np.pi * 1.52, np.pi * 0.62, lod(14, 7, 4, 0))]
        part('kolibka__arc', 'Steel', 'side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z + a), f(y + b)) for a, b in P), f(98), f(112)), last=1)
        part('lafeta__pinion', 'Steel', turned([(0, -13), (26, -13), (26, 13), (0, 13)], (-105, y - 128, z - 122), (1, 0, 0), 10), rod([(-125, y - 128, z - 122), (-84, y - 128, z - 122)], 12, 8), last=0)
    # the elevating wheel for the right hand, the traversing one for the left
    h1, h2 = a_((330.0, 1500, -80)), a_((195.0, 1455, -50))
    wheels, grips = [], []
    for h, to, r in ((h1, (0.25, 0.35, -0.9), 82), (h2, (0, 0.3, -0.95), 74)):
        w = unit(to)
        u = unit(np.cross((0, 1, 0), w))
        v = np.cross(w, u)
        m = lod(24, 12, 8, 6)
        wheels.append('sweep(circle2d(8,segs=%d),%s,closed=true)' % (lod(7, 5, 4, 3), pts([h + (u * np.cos(t) + v * np.sin(t)) * r for t in np.arange(m) * 2 * np.pi / m])))
        wheels += [rod([h + w * -8, h + (u * np.cos(t) + v * np.sin(t)) * r], 6, 6) for t in np.arange(3) * 2 * np.pi / 3 + 0.5]
        wheels.append(turned([(20, -16), (20, 12), (12, 18), (0, 18)], h, w, 10))
        grips.append(turned([(0, 4), (9, 4), (12, 20), (12, 52), (8, 62), (0, 62)], h + (u * np.cos(0.5) + v * np.sin(0.5)) * r, w, 8))
    part('lafeta__wheels', 'Mount', *wheels, last=1)
    part('lafeta__grips', 'Wood', *grips, last=0)
    part('lafeta__gearbox', 'Mount', B(60, 250, 1420, 1500, -48, 40, 12), B(228, 372, 1440, 1540, -48, 60, 12), rod([(90, 1480, -20), (90, 1700, -80)], 16, 8), rod([(330, 1500, -80), (330, 1500, 0)], 13, 8), last=1)
    if L == 0:
        bolts += [turned([(0, -2), (8, -2), (7, 8), (0, 8)], (X, Y, -48), (0, 0, -1), 6, 6) for X in (246, 356) for Y in (1454, 1526)] + [turned([(0, -2), (8, -2), (7, 8), (0, 8)], (X, 1500, Z), (0, 1, 0), 6, 6) for X in (76, 200) for Z in (-34, 26)]
        small += [turned([(20, 0), (24, 10), (24, 40), (20, 50), (16, 50), (16, 0), (20, 0)], (90, q, -20 - (q - 1480) * 0.27), (0, 1, -0.27), 10) for q in (1540, 1640)]
    # the footboard with the firing pedal, held by two arms from the pillar
    part('lafeta__footboard', 'Mount', B(140, 400, 1000, 1010, 60, 330, 3), belt(s, [(60, 930, -170), (170, 970, 60), (170, 994, 90)], 34, 8, (0, 1, 0)), belt(s, [(60, 900, -170), (360, 960, 60), (360, 994, 90)], 34, 8, (0, 1, 0)), last=1)
    if L == 0:
        P = s.Plate([(300, 1016, 130), (384, 1016, 130), (384, 1052, 290), (300, 1052, 290)], (340, 2000, 0))
        u, v = P.uv((342, 1034, 210))
        small += [slab(s, P, u, v, 84, 164, -5, 4, 14, 2)] + [slab(s, P, u, v + d, 72, 7, 3, 8) for d in range(-60, 61, 24)] + [rod([(290, 1012, 126), (394, 1012, 126)], 7, 6)]
    for k, n_ in ((1, 'gunner'), (-1, 'loader')):                           # seats on arms, sprung, with a back
        X = 335 * k
        part('lafeta__%sseat' % n_, 'Leather', turned([(0, 0), (150, 0), (170, 12), (174, 28), (164, 46), (128, 54), (60, 48), (0, 46)] if L < 2 else [(0, 0), (150, 0), (172, 20), (120, 52), (0, 44)], (X, 1072, -545), (0, 1, 0), 22))
        P = c.rounded([(-170, 0), (170, 0), (150, 210), (-150, 210)], 50, lod(5, 1, 1, 0))
        part('lafeta__%sback' % n_, 'Leather', 'extrude2d([%s],-22,22)%s | rot(90,0,-90) | rot(0,-12,0) | move(%s,%s,%s)' % (
            ','.join('(%s,%s)' % (f(u), f(v)) for u, v in P), ' | bevel(sharp,8)' if L == 0 else '', f(-767), f(-X), f(1230)))
        part('lafeta__%sarm' % n_, 'Mount', rod([(0, 900, -200), (X * 0.55, 900, -430), (X, 960, -545), (X, 1074, -545)], 21, 10), rod([(X, 1060, -585), (X, 1090, -725), (X, 1290, -763)], 12, 8), last=2)
        if L == 0:
            t = np.linspace(0, 8 * np.pi, 49)
            small += [rod([(X + 34 * np.cos(q), 972 + 88 * q / (8 * np.pi), -545 + 34 * np.sin(q)) for q in t], 5, 5), turned([(0, 0), (120, 0), (128, 8), (0, 8)], (X, 1062, -545), (0, 1, 0), 18), turned([(28, -20), (28, 20)], (0, 900, -200), (0, 1, 0), 12)]
    part('lafeta__small', 'Mount', *small, last=1)
    part('lafeta__bolts', 'Steel', *bolts, last=0)

    # ================= the cannon: the 2 cm KwK 38
    if L == 0:
        P = [(0, 190), (42, 190), (42, 262), (38, 268), (38, 300)]
        for q in range(310, 600, 36):                                       # the barrel's thick end is ribbed
            P += [(33, q), (33, q + 14), (30, q + 17), (30, q + 33)]
        P += [(28.5, 640), (24, 700), (20.5, 1366), (23.5, 1370), (25, 1376), (25, 1396), (22.5, 1402), (24, 1414), (34, 1512), (36, 1518), (36, 1540), (31, 1540), (13, 1440), (10.5, 1420), (0, 1420)]
    else:
        P = [(0, 190), (40, 190), (40, 262), (31, 300), (29, 640), (24, 700), (20.5, 1370), (24, 1376), (24, 1400), (35, 1518), (35, 1540), (13, 1540), (10, 1480), (0, 1480)] if L < 3 else [(0, 190), (30, 190), (24, 1540), (0, 1540)]
    e = turned(P, GUN, AX, 18)
    part('BARREL02_00__barrel', 'Steel', e)
    part('BARREL02_00__receiver', 'Steel', B(x - 52, x + 52, y - 65, y + 53, z - 490, z + 200, 12))
    fit, small, bolts = [], [], []
    fit += [B(x - 44, x + 44, y + 50, y + 74, z - 380, z + 60, 8), B(x - 62, x + 60, y - 40, y + 26, z - 90, z + 30, 6), B(x + 50, x + 68, y - 14, y + 8, z - 330, z - 40, 3), turned([(33, 0), (33, 26), (36, 28), (36, 40), (26, 54), (0, 54)], (x, y, z - 488), (0, 0, -1), 14),
            rod([(x + 60, y - 4, z - 70), (x + 108, y - 4, z - 70)], 13, 10)]
    if L == 0:
        fit += [turned([(0, -2), (17, -2), (20, 6), (20, 44), (15, 50), (0, 50)], (x + 98, y - 4, z - 70), (1, 0, 0), 12), B(x - 30, x + 30, y + 70, y + 86, z - 150, z - 60, 5), B(x - 14, x + 14, y + 72, y + 92, z + 6, z + 50, 4)]
        fit += [B(x - 57, x - 50, y - 48, y + 34, z - 470, z - 330, 2), B(x + 50, x + 57, y - 52, y - 24, z - 460, z - 60, 2), B(x - 57, x - 49, y - 44, y + 30, z + 60, z + 180, 2), B(x + 49, x + 57, y - 40, y + 30, z + 60, z + 180, 2)]
        fit += [turned([(24, 0), (24, 190), (30, 194), (30, 214), (0, 218)], (x, y + 62, z + 150), AX, 12)]
        # the recoil spring round the barrel, in front of the receiver
        small += [rod([(x + 45 * np.cos(t), y + 45 * np.sin(t), z + 200 + 62 * t / (10 * np.pi)) for t in np.linspace(0, 10 * np.pi, 60)], 4, 4)]
        for sx in (1, -1):
            bolts += [turned([(0, -2), (7, -2), (6, 4), (0, 5)], (x + sx * 52, y + a, z + b), (sx, 0, 0), 6, 6) for a in (-54, 42) for b in (-440, -300, -180, 90, 170)]
    part('BARREL02_00__cover', 'Steel', *fit, last=1)
    part('BARREL02_00__spring', 'Steel', *small, last=0)
    part('BARREL02_00__bolts', 'Steel', *bolts, last=0)
    # ---- the cradle under it with the buffer, the plate that closes the slit, the sight
    small, bolts = [], []
    part('kolibka__cradle', 'Mount', B(-60, 60, y - 104, y - 66, z - 380, z + 330, 7), turned([(23, 0), (23, 250), (15, 258), (15, 300)], (0, y - 88, z + 230), AX, 12),
         *[turned([(26, 0), (26, 31)], (sx * 58, y, z), (sx, 0, 0), 14) for sx in (1, -1)], *[B(*sorted((sx * 60, sx * 74)), y - 100, y + 24, z - 60, z + 60, 5) for sx in (1, -1)], last=2)
    zs = 262.0
    P = [(-74, -150), (74, -150), (74, 96), (52, 124), (-52, 124), (-74, 96)]
    Hh = c.rounded([(-46, -46), (46, -46), (46, 46), (-46, 46)], 30, lod(4, 1, 1, 0))
    part('kolibka__shield', 'Paint', 'yz([%s],%s,%s) | cut(yz([%s],%s,%s))' % (
        ','.join('(%s,%s)' % (f(-u), f(y + v)) for u, v in c.rounded(P, 12, lod(2, 0, 0, 0))), f(z + zs), f(z + zs + 8), ','.join('(%s,%s)' % (f(-u), f(y + v)) for u, v in Hh), f(z + zs - 40), f(z + zs + 40)), last=2)
    small += [box(*sorted((sx * 62, sx * 70)), y - 96, y - 60, z + 50, z + zs + 2) for sx in (1, -1)]
    if L == 0:
        bolts += [turned([(0, -2), (7, -2), (5, 5), (0, 6)], (u, y + v, z + zs + 8), AX, 6, 6) for u, v in ((-62, -138), (62, -138), (-62, -60), (62, -60), (-62, 84), (62, 84), (0, 112), (0, -138))]
        small += [s.hull_of([(sx * (61 + d), y + a, z + b) for d in (0, 6) for a, b in ((-70, 60), (-70, 180), (-20, 60))]) for sx in (1, -1)] + [B(-46, 46, y - 124, y - 102, z - 300, z - 120, 5), turned([(30, 0), (34, 6), (34, 24), (30, 30), (0, 30)], (0, y - 88, z - 380), (0, 0, -1), 12)]
        bolts += [turned([(0, -2), (6, -2), (5, 5), (0, 5)], (sx * 74, y + a, z + b), (sx, 0, 0), 6, 6) for sx in (1, -1) for a in (-86, 10) for b in (-48, 48)]
    # the ammunition: a curved box of ten rounds from the left, with pressed ribs
    arc = [(-52, y + 6), (-105, y + 3), (-148, y - 5), (-184, y - 14)] if L < 2 else [(-52, y + 6), (-184, y - 14)]
    part('magazin__box', 'Steel', 'sweep(rect2d(%s,%s),%s,up=(1,0,0))' % (f(190), f(56), pts([(u, v, z - 80) for u, v in arc])))
    if L == 0:
        rib = lambda b, h: 'sweep(rect2d(%s,%s),%s,up=(1,0,0))' % (f(b), f(h), pts([(u * 1.0 - 4, v, z - 80 + o) for u, v in arc[:-1] + [(-178, y - 12.5)]]))      # noqa: E731,B023
        q = []
        for o in (-64, -32, 0, 32, 64):
            q.append(rib(9, 63))
        q.append('sweep(rect2d(197,67),%s,up=(1,0,0))' % pts([(-172, y - 11.5, z - 80), (-188, y - 15.0, z - 80)]))
        part('magazin__ribs', 'Steel', *q)
    # the sight on its arm to the right: a telescope, and the ring for aircraft
    e = a_((168.0, y + 150, z - 60))
    scope = [(0, -134), (17, -134), (21, -148), (27, -157), (31, -157), (32, -150), (28, -128), (24, -118), (17, -104), (17, -30), (21, -28), (21, 6), (17, 8), (17, 40), (24, 56), (24, 128), (20, 128), (18, 118), (0, 118)] if L == 0 else [(0, -150), (27, -150), (27, -118), (17, -104), (17, 40), (24, 56), (24, 128), (0, 122)]
    part('kolibka__glass', 'Lens', turned([(17.5, -137), (10, -139), (0, -140)][::-1], e + (74, -92, 0), AX, 20), last=0)
    part('kolibka__sight', 'Steel', turned(scope, e + (74, -92, 0), AX, 24 if L == 0 else 12), rod([(64, y + 10, z - 20), (150, y + 20, z - 30), (242, y + 48, z - 50)], 12, 8), last=1)
    if L == 0:
        o = e + (74, -92, 0)
        small += [B(o[0] - 13, o[0] + 13, o[1] + 14, o[1] + 34, o[2] - 24, o[2] + 2, 3), turned([(0, 0), (11, 0), (11, 16), (0, 16)], o + (20, 0, -12), (1, 0, 0), 10), turned([(0, 0), (11, 0), (11, 16), (0, 16)], o + (0, 34, -12), (0, 1, 0), 10), B(o[0] - 26, o[0] + 26, o[1] - 32, o[1] - 14, o[2] - 30, o[2] + 8, 4)]
    part('kolibka__ring', 'Steel', *[loop_at(s, e + (0, 0, 190), r, 2.4, lod(26, 12, 0, 0), lod(5, 3, 0, 0)) for r in (64, 30) if L < 2],
         *[rod([e + (0, 0, 190) + a_((np.cos(t), np.sin(t), 0)) * 64, e + (0, 0, 190) - a_((np.cos(t), np.sin(t), 0)) * 64], 1.8, 4) for t in (0, np.pi / 2)],
         rod([e + (74, -80, 100), e + (20, -78, 188), e + (0, -64, 190)], 5, 6), last=0)
    # the bag that catches the cases, on a frame of round bar
    bag = []
    if L < 2:
        r = np.random.default_rng(3)
        rows = []
        m = lod(20, 10, 0, 0)
        for i, (yy, w, d) in enumerate(((y - 112, 44, 88), (y - 150, 50, 96), (y - 205, 53, 101), (y - 250, 50, 98), (y - 264, 36, 76))):
            row = []
            for t in np.arange(m) * 2 * np.pi / m:
                sq = lambda q: np.sign(q) * abs(q) ** 0.55                  # noqa: E731
                k_ = 1 + (0.035 * np.sin(5 * t + i * 1.3) + r.uniform(-0.02, 0.02)) * (0 < i < 4)
                row.append((w * sq(np.cos(t)) * k_, yy + 3 * np.sin(3 * t + i), z - 170 + d * sq(np.sin(t)) * k_))
            rows.append(row)
        bag = [skin(s, rows)]
        if L == 0:
            small.append('sweep(circle2d(5,segs=5),%s,closed=true)' % pts([(sx * 50, y - 114, z - 170 + sz * 94) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
    else:
        bag = [box(-48, 48, y - 260, y - 110, z - 265, z - 75)]
    part('kolibka__bag', 'Canvas', *bag, last=2)
    part('kolibka__small', 'Mount', *small, last=1)
    part('kolibka__bolts', 'Steel', *bolts, last=0)

    # ================= the machine gun's cradle beside it
    mx, my, mz = MG
    part('kozlik__cradle', 'Mount', B(mx - 30, mx + 30, my - 92, my - 72, mz - 210, mz + 140, 4), B(mx - 34, mx - 26, my - 90, my - 20, mz - 30, mz + 50), B(mx + 26, mx + 34, my - 90, my - 20, mz - 30, mz + 50),
         B(mx - 12, mx + 12, my - 72, my - 40, mz + 90, mz + 128, 3), last=2)
    # (near by it is our MG 34 of the Lafette: tools/build_sdkfz222.py)
    part('BARREL01_00__gun', 'Steel', turned([(0, -30), (22, -30), (22, 500), (14, 600), (0, 600)], MG, AX, 8), box(mx - 26, mx + 26, my - 32, my + 34, mz - 430, mz - 20),
         box(mx - 12, mx + 12, my - 130, my - 30, mz - 330, mz - 290), first=2)
    part('kozlik__belt', 'Mount', B(mx - 165, mx - 60, my - 150, my - 20, mz - 80, mz + 40, 6), B(mx - 62, mx - 20, my - 20, my + 10, mz - 50, mz + 20, 3), last=2)
    if L == 0:
        q = [rod([(mx - 150, my - 22, mz - 20), (mx - 146, my + 2, mz - 20), (mx - 80, my + 2, mz - 20), (mx - 76, my - 22, mz - 20)], 4, 5), box(mx - 168, mx - 57, my - 34, my - 26, mz - 83, mz + 43), box(mx - 125, mx - 100, my - 60, my - 18, mz + 38, mz + 46)]
        q += [turned([(0, -2), (7, -2), (6, 5), (0, 5)], (mx + sx * 34, my + a, mz + b), (sx, 0, 0), 6, 6) for sx in (1, -1) for a in (-78, -34) for b in (-16, 36)]
        part('kozlik__small', 'Steel', *q)
    part('lafeta__mgpost', 'Mount', rod([(-84, 1600, -190), (mx, 1640, mz - 55), (mx, my - 92, mz - 20)], 20, 10), None if L else turned([(20, -30), (32, -26), (32, 0), (26, 8), (20, 8)], (mx, my - 100, mz - 20), (0, 1, 0), 12), last=2)


def loop_at(s, o, r, bar, n, m):
    return 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (s.f(bar), m, s.pts([o + a_((np.cos(t), np.sin(t), 0)) * r for t in np.arange(n) * 2 * np.pi / n]))


def inside(s, c, L, part, H):
    box, rod, turned, f, pt = c.box, c.rod, s.turned, c.f, c.pt
    lod = lambda *v: v[L]                                                   # noqa: E731
    half = s.half
    B = lambda x0, x1, y0, y1, z0, z1, r=0: box(x0, x1, y0, y1, z0, z1) + (' | bevel(outer_rim,%g)' % r if r and L == 0 else '')      # noqa: E731
    bulk = -1040.0
    P = [(half(y_, bulk) - 14, y_) for y_ in (505, 700, 900, 1100, 1300, 1450, 1550, 1644)]
    P = P + [(-u, v) for u, v in P[::-1]]
    part('telo__bulkhead', 'Inside', 'yz([%s],%s,%s)' % (','.join('(%s,%s)' % (f(-u), f(v)) for u, v in P), f(bulk - 6), f(bulk)), last=2)
    if L == 0:
        q = [B(-210, 210, 700, 1200, bulk - 1, bulk + 8, 4), rod([(-60, 1120, bulk + 6), (-60, 1120, bulk + 34), (60, 1120, bulk + 34), (60, 1120, bulk + 6)], 7, 6)]
        q += [turned([(0, -2), (8, -2), (7, 6), (0, 6)], (X, Y, bulk + 7), AX, 6, 6) for X in (-190, 190) for Y in (720, 860, 1000, 1180)]
        part('telo__bulkfit', 'Inside', *q)
    # the driver's seat: a frame of tube, cushion and back with pipes
    part('telo__driverseat', 'Leather', 'box(420,410,90,at=%s)' % pt((-80, 712, 370)) + (' | bevel(all,26)' if L == 0 else ''))
    P = c.rounded([(-205, 0), (205, 0), (185, 420), (-185, 420)], 70, lod(5, 1, 1, 0))
    back = ' | rot(90,0,-90) | rot(0,-12,0) | move(%s,80,%s)' % (f(128), f(730))
    part('telo__driverback', 'Leather', 'extrude2d([%s],-32,32)%s%s' % (','.join('(%s,%s)' % (f(u), f(v)) for u, v in P), ' | bevel(sharp,12)' if L == 0 else '', back))
    part('telo__seatframe', 'Dark', *[rod([(-80 + d, 512, 200), (-80 + d, 668, 200), (-80 + d, 668, 540), (-80 + d, 512, 540)], 12, 8) for d in (-160, 160)], rod([(-240, 520, 250), (80, 520, 250)], 10, 6), last=1)
    # the board with the dials: rims, a switch box, a lamp, cables
    part('telo__dash', 'Inside', box(-375, 95, 1215, 1365, 979, 991), last=2)
    if L == 0:
        rims = [turned([(r - 1, 0), (r + 6, 0), (r + 6, 6), (r + 2, 9), (r - 1, 6), (r - 1, 0)], (X, 1293, 979), (0, 0, -1), 20, 20) for X, r in ((-300, 50), (-170, 50), (-60, 34), (30, 34))]
        rims += [turned([(0, 0), (9, 0), (9, 12), (0, 16)], (X, 1236, 979), (0, 0, -1), 8) for X in (-340, -300, -240, -200, -130, -90, -30, 60)]
        part('telo__dials', 'Dark', *rims, B(-360, -250, 1150, 1210, 960, 992, 5))
        part('telo__cables', 'Dark', *[rod([(X, 1220, 985), (X + 6, 1120, 1000), (X * 0.8 - 30, 960, 1050), (X * 0.6 - 60, 700, 1130)], 5, 5) for X in (-330, -290, -40, 40)])
    q = []
    for X in (-195, -105, 15):
        q += [B(X - 32, X + 32, 640, 710, 1110, 1122, 4), rod([(X, 675, 1122), (X, 560, 1230)], 8, 8)]
        q += [box(X - 27, X + 27, 648 + 13 * i, 653 + 13 * i, 1105, 1111) for i in range(5)] if L == 0 else []
    part('telo__pedals', 'Dark', *q, last=1)
    part('telo__levers', 'Dark', *[rod([(X, 510, z0), (X, 510 + h * 0.6, z0 - 10), (X - 6, 510 + h, z0 - 70)], 8, 8) for X, z0, h in ((150, 500, 300), (205, 540, 270), (238, 500, 330))],
         *[turned([(0, -20), (15, -14), (20, 0), (15, 14), (0, 20)], (X - 6, 520 + h, z0 - 72), (0, 1, 0), 12) for X, z0, h in ((150, 500, 300), (205, 540, 270))], B(110, 270, 505, 540, 420, 600, 6),
         *([turned([(34, 0), (22, 26), (12, 34)], (X, 540, z0), (0, 1, 0), 10) for X, z0 in ((150, 500), (205, 540), (238, 500))] if L == 0 else []), last=1)
    # the wireless with its rack, knobs, handles, plugs; headphones on a hook
    part('telo__radio', 'Dark', B(250, 520, 880, 1060, 560, 800, 5), B(230, 540, 860, 880, 540, 820, 3), last=1)
    q = [box(262, 508, 894, 1046, 548, 562), *[turned([(17, 0), (17, 9), (13, 12), (13, 20), (0, 21)], (X, Y, 549), (0, 0, -1), 12) for X, Y in ((300, 1010), (360, 1010), (420, 1010), (470, 930))]]
    if L == 0:
        q += [rod([(X, 900, 549), (X, 904, 528), (X, 1036, 528), (X, 1040, 549)], 6, 6) for X in (256, 514)] + [turned([(8, 0), (8, 7), (5, 12), (0, 12)], (X, 912, 549), (0, 0, -1), 8) for X in (290, 318, 346, 374)]
        q += [turned([(24, 0), (28, 0), (28, 6), (24, 6), (24, 0)], (X, 960, 548), (0, 0, -1), 14) for X in (310, 390)]
    part('telo__radioface', 'Steel', *q, last=0)
    if L == 0:
        part('telo__headset', 'Dark', rod([(382 + 66 * np.cos(t), 1066 + 26 * np.sin(t), 690 + 14 * np.cos(t)) for t in np.linspace(0.1, 3.0, 9)], 6, 5), *[turned([(0, -12), (30, -10), (34, 0), (30, 12), (0, 14)], (382 + k * 68, 1074, 690), (k, 0.4, 0), 12) for k in (-1, 1)],
             rod([(450, 1070, 690), (500, 1064, 640), (470, 1064, 590), (380, 1062, 600), (346, 920, 536)], 4, 5))
    # ready ammunition along the walls: boxes with lids, clasps and carrying handles in a rack; the crew's gas masks
    q, fit, tins = [], [], []
    for k, _ in BOTH:
        for i in range(4):
            z0 = -930 + i * 165
            a, b = sorted((k * (half(640, z0) - 160), k * (half(640, z0) - 22)))
            q.append(B(a, b, 640, 876, z0, z0 + 140, 6))
            q.append(B(a - 4, b + 4, 872, 900, z0 - 4, z0 + 144, 5))
            if L == 0:
                face = a if k > 0 else b
                n = -k
                fit += [box(*sorted((face + n * 2, face + n * 12)), 846, 892, z0 + 60, z0 + 80), rod([((a + b) / 2, 898, z0 + 30), ((a + b) / 2, 918, z0 + 36), ((a + b) / 2, 918, z0 + 104), ((a + b) / 2, 898, z0 + 110)], 5, 5)]
        q.append(box(*sorted((k * 330, k * 505)), 622, 640, -950, -280))
        if L == 0:
            fit += [belt(s, [(k * 330, 640, z_), (k * 322, 760, z_)], 18, 5, (1, 0, 0)) for z_ in (-945, -610, -285)]
            tins += [turned([(0, 0), (56, 0), (56, 200), (59, 202), (59, 240), (52, 248), (0, 248)] + [], (k * 396, 520, z_), (0, 1, 0), 16) for z_ in (-140, -10)]
    part('telo__ammo', 'Can', *q, last=1)
    part('telo__ammofit', 'Dark', *fit, last=0)
    part('telo__tins', 'Can', *tins, last=0)
    part('telo__transmission', 'Dark', B(-120, 120, 508, 590, -1040, -420, 16), None if L else turned([(0, 0), (56, 0), (56, 60), (40, 70), (40, 150), (0, 150)], (0, 550, -420), AX, 12), last=1)
    # the steering wheel, about its own frame: the column along -y .. in the frame's z
    part('SWHEEL__rim', 'Dark', 'torus(190,12,segs=%d,rings=%d) | rot(0,90,0)' % (lod(36, 16, 10, 8), lod(8, 6, 4, 3)))
    part('SWHEEL__spokes', 'Dark', *[belt(s, [(0, 0, 0), (190 * np.cos(t), 190 * np.sin(t), 0)], 20, 8, (0, 0, 1)) for t in (np.pi / 2, np.pi * 7 / 6, np.pi * 11 / 6)], turned([(34, -16), (34, 10), (22, 18), (0, 18)], (0, 0, 0), (0, 0, -1), 14), last=2)
    part('SWHEEL__column', 'Dark', turned([(20, 10), (26, 12), (26, 60), (20, 64), (20, 420)], (0, 0, 0), (0, 0, 1), 10), last=2)
