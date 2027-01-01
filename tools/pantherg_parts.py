"""The list of parts of the Panther Ausf. G (tools/pantherg_source.py has its measures; axes as in panther_source.py: X right, Y up, Z ahead, mm).

What the Ausf. A has too comes from panther_parts.py: each of its functions is called with a `part` that leaves out what is different here. It has to keep to 60,000 vertices, so the wheels, which are
there sixteen times, are plainer than the Ausf. A's, and no spare links hang on glacis and turret.
"""
import numpy as np

import panther_parts as old
from panther_parts import CABLE, FANS, block, link, loop      # noqa: F401
from panzer3j_parts import cone, nut

a_ = np.array
PIPES = ((365.0, 100.0), (-365.0, 100.0))                # the flame dampers: X, radius
AWAY, LONG = 170.0, 700.0                                # how far their axes stand from the rear plate, how long they are
MOUTH = 1926.0, -3448.0                                  # Y, Z of their upper ends
TOWER = 322.0, 212.0                                     # the heater's casing on the left fan: radius, height


def without(part, gone, left=()):
    """`part` without the pieces named in `gone`; of those in `left` only the first call counts: the right side's."""
    seen = set()

    def do(name, mat, *e, last=3, first=0):
        piece = name.split('__')[1]
        if name in gone or piece in gone:
            return
        if piece in left:
            if name in seen:
                return
            seen.add(name)
        part(name, mat, *e, last=last, first=first)
    return do


def hull(s, L, part):
    """The A's hull between the tracks; the sides are new."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    old.hull(s.base, L, without(part, ('upper', 'pannier', 'hangers', 'welds', 'drivebolts', 'arms')))       # (those bolts are behind the sprockets)
    D, W = s.ROOF, s.WIDE
    (z0, y0), (z1, y1) = s.SILL
    if L == 0:                                                              # the wheels' arms, plain ones: with the skirts hardly anything of them is to be seen
        part('telo__arms', 'Paint', *[hull_of([(k * x, y + e, z_) for x in (880, 996) for z_, y, r in ((z, s.HUB, 50), (z + 300, 660, 72)) for e in (-r, r)]) for k, _ in s.BOTH for i in range(8) for z in (s.STEP * (3.5 - i),)])
    upper = hull_of([(k * x, y, z) for k in (1, -1) for x, y, z in ((s.top_x(s.BROW), D, s.BROW), (s.top_x(s.STERN), D, s.STERN), (W, y0, z0), (W, y1, z1))])
    if L < 2:                                                               # what the engine breathes through lies in wells in the deck
        X, Z, R = FANS
        wells = [turned([(0, D - 90), (R - 22, D - 90), (R - 22, D + 50), (0, D + 50)], (X, 0, Z), (0, 1, 0), 28)]
        wells += [box(*sorted((k * x0, k * x1)), D - 80, D + 40, za, zb) for x0, x1, za, zb in old.GRILLES for k in (1, -1)]
        upper += ''.join(' | cut(%s)' % w for w in wells)
    part('telo__upper', 'Paint', upper)
    # the side plates stand out behind the rear plate; above they end in a horn with a notch for the towing eye
    for k, _ in s.BOTH:
        T = s.SIDE[k]
        rz = s.rear_z
        edge = [(4, y1), (-70, y1 + 10), (-86, 1420), (-88, 1760), (-118, 1772), (-132, 1790), (-136, 1830), (-122, 1864), (-92, D - 2), (4, D - 2)] if L < 2 else [(4, y1), (-76, y1 + 10), (-90, 1760), (-126, 1800), (-92, D - 2), (4, D - 2)]
        P = [T.uv(T.on(z=rz(y) + e, y=y)) for e, y in edge]
        part('telo__ends', 'Paint', T.solid(P, -52, 1.5))
    # ---- the shelf along the side, on its brackets; the skirts hang on it
    y, x1, (za, zb) = s.LEDGE
    thick = lod(8, 12, 16, 24)
    way = [(s.side_x(y, z) - 8, z) for z in (za, zb)]
    part('telo__ledge', 'Paint', *[solid([(k * way[0][0], za), (k * x1, za - 10), (k * x1, zb + 40), (k * way[1][0], zb)][::k], y - thick, y, 'flat') for k, _ in s.BOTH])
    wide, high, first = s.SKIRTS
    hooks, plates = [], []
    for k, _ in s.BOTH:
        for i in range(4):
            a, b = first - i * (wide + 8), first - i * (wide + 8) - wide
            lean = (0.006, -0.004, 0.009, -0.007)[i] * k                    # none hangs quite straight
            there = (k, i) not in s.LOST
            if L < 2:
                for z in (a - 190, b + 190):
                    x = s.side_x(y - 60, z)
                    hooks.append(hull_of([(k * x_, y_, z + e) for x_, y_ in ((x - 4, y - thick + 2), (x1 - 6, y - thick + 2), (x1 - 6, y - 34), (x - 4 + 20, y - 96), (x - 4, y - 96)) for e in (-14, 14)]))
                    if L == 0 and there:
                        hooks.append(hull_of([(k * x_, y_, z + e) for x_, y_ in ((x1 + 2, y + 2), (x1 + 30, y + 2), (x1 + 30, y - 46), (x1 + 2, y - 46)) for e in (-20, 20)]))
            if there:
                t = lod(9, 12, 16, 24)
                q = [(z, y + 10 + (z - a) * lean - h) for z, h in ((a, 0), (b, 0), (b, high), (a, high))]
                if i == 0 and k > 0 and L < 3:                              # its front corner has been bent and cut away
                    q = q[:-1] + [(a - 90, q[-1][1]), (a, q[-1][1] + 130)]
                plates.append(solid(q, *sorted((k * (x1 + 7), k * (x1 + 7 + t))), 'side'))
    part('telo__skirthooks', 'Paint', *hooks, last=1)
    part('telo__skirts', 'Paint', *plates)
    if L == 0:                                                              # welds
        gz = s.glacis_z
        B, N = s.TUB, s.NOSE
        part('telo__welds', 'Paint', *[rod([(k * (s.TOP - 1), D - 1, gz(D) - 6), (k * (W - 1), y0 + 2, gz(y0) - 2)], 9, 5) for k, _ in s.BOTH], *[rod([(k * (B + 1), q - 3, gz(q)) for q in (y0 - 20, N[1] + 6)], 8, 5) for k, _ in s.BOTH],
             rod([(-B, N[1], N[0] - 5), (B, N[1], N[0] - 5)], 9, 5), rod([(s.TOP, D, gz(D) - 4), (-s.TOP, D, gz(D) - 4)], 8, 5))


def front(s, L, part):
    """The glacis is bare but for the machine gun: the driver looks out through the roof."""
    old.front(s, L, without(part, ('visorwell', 'visor', 'visorhinges', 'visorslit', 'visorbolts', 'noselinks', 'linkbars', 'linkbolts', 'ribs', 'guardbolts')))
    if L > 1:
        return
    n = (12, 8)[L]
    C = s.c.spline(a_([(0.0, y, z) for z, y in s.GUARD]), n)[:, [2, 1]]
    d = np.gradient(C, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    out = np.stack((-d[:, 1], d[:, 0]), 1)
    j = int(n * 0.55)
    z, y = C[j]
    x0, x1 = s.TUB + 38, 1646
    part('Loft20__ribs', 'Paint', *[s.hull_of([(k * x, y + out[j][1] * h + d[j][1] * e, z + out[j][0] * h + d[j][0] * e) for x in (x0, x1) for h in (-3, 9) for e in (-30, 30)]) for k, _ in s.BOTH],
         *([s.rod([(k * x, y_, z_) for z_, y_ in (C + out * 1.5)[j + 1:]], 8, 4) for k, _ in s.BOTH for x in (1130, 1390)] if L == 0 else ()))


def deck(s, L, part):
    """The roof over the crew and the engine's: hinged hatches, the driver's periscope, the heater's casing on the left fan, the ropes along the edges."""
    box, rod, turned, solid, hull_of = s.box, s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    D, Y = s.ROOF, (0, 1, 0)
    flat = lambda P, y0, y1, *h: solid(P, y0, y1, 'flat', *h)               # noqa: E731
    old.deck(s, L, without(part, ('hatches', 'hatchrims', 'hatchhandles', 'hatchposts', 'cable', 'cableeyes', 'horns', 'ropeclips'), ('fanwells', 'fans', 'fanribs', 'fanbolts', 'fanhooks')))
    for k, _ in s.BOTH:                                                     # the hatches: plates with cut corners, hinged outside
        q = [(k * x, z) for x, z in ((350, 1290), (400, 1236), (800, 1236), (850, 1290), (850, 1590), (800, 1644), (400, 1644), (350, 1590))]
        part('telo__hatches', 'Paint', flat(q, D + 2, D + 24), last=2)
        if L == 0:
            part('telo__hatchhandles', 'Paint', rod([(k * 420, D + h, 1440 + e) for e, h in ((-62, 18), (-62, 46), (-46, 56), (46, 56), (62, 46), (62, 18))], 9, 6))
            part('telo__hatchposts', 'Paint', *[q_ for z in (1330, 1550) for q_ in (rod([(k * 872, D + 22, z + e) for e in (-44, 44)], 17, 8), box(*sorted((k * 770, k * 874)), D + 20, D + 36, z - 26, z + 26))])
    if L < 2:                                                               # the hood over the driver's periscope, against rain
        x, z, _ = s.GUARDS['Box09']
        part('telo__hood', 'Paint', hull_of([(x + a * w, D + h, z + e) for a in (-1, 1) for w, h, e in ((118, 82, -70), (118, 92, -70), (128, 82, 62), (128, 90, 62))]), last=1)
    # ---- the casing that leads the engine's warm air to the crew
    X, Z, R = FANS
    r, h = TOWER
    o = (-X, D, Z)
    wall = [(0, -4), (R + 30, -4), (R + 30, 12), (r, 14), (r, h - 16), (r + 9, h - 14), (r + 9, h), (r - 16, h), (r - 16, h - 58), (0, h - 58)] if L < 2 else [(0, -4), (r + 8, -4), (r + 8, h), (0, h)]
    part('telo__heater', 'Paint', turned(wall, o, Y, lod(32, 20, 12, 8)))
    if L < 2:
        part('telo__heaterwell', 'Dark', turned([(0, h - 60), (r - 18, h - 60), (r - 18, h - 54), (0, h - 54)], o, Y, lod(24, 16, 8, 8)))
        bars = [box(-X - r + 10, -X + r - 10, D + h - 50, D + h - 8, Z + e - 7, Z + e + 7) for e in ((-150, 0, 150) if L == 0 else (0,))]
        part('telo__heaterbars', 'Paint', *bars, flat([(-X + q * np.cos(t), Z + 20 + q * np.sin(t)) for q, t in [(r - 10, t) for t in np.linspace(0.07, np.pi - 0.07, lod(12, 7, 4, 4))]], D + h - 12, D + h - 2))
    # ---- the tow ropes along both edges: an eye in front, one over the horn behind
    for k, _ in s.BOTH:
        edge = lambda z, e=10, h=0: (k * (s.top_x(z) + e), D + h, z)        # noqa: E731,B023
        P = [edge(1960, -60, 22), edge(1840, -40, 20), edge(1600, 2, 8), edge(1100), edge(0), edge(-1400), edge(-2400), edge(-2860, 18, -12)]
        if L < 3:
            part('telo__cable', 'Steel', rod(s.c.spline(a_(P[1:]), lod(15, 9, 6, 6)), lod(15, 15, 17, 17), lod(7, 5, 4, 4)), last=2)
        if L < 2:
            S = s.SIDE[k]
            e0, e1 = a_(P[1], float), a_(P[0], float)
            n = lod(8, 6, 5, 5)
            ring = lambda o_, u, v, a, b, r_: loop(s, [a_(o_) + u * a * np.cos(t) + v * b * np.sin(t) for t in np.arange(n) * 2 * np.pi / n], r_, lod(6, 4, 4, 4))      # noqa: E731,B023
            front_ = a_((k * 0.1, 0, 1.0))
            out = S.at(0, 0, 1) - S.at(0, 0, 0)
            q0 = a_(P[-1], float)
            q1 = S.on(z=-3060, y=1832) + out * 26
            w = (q1 - q0) / np.linalg.norm(q1 - q0)
            part('telo__cableeyes', 'Steel', rod([e0 - front_ * 90, e0 + front_ * 60], 24, lod(8, 5, 4, 4)), ring(e1 + front_ * 10, front_, a_((1.0, 0, 0)), 88, 52, 18),
                 rod([q0 - w * 50, q1], 25, lod(8, 5, 4, 4)), ring(q1 + w * 88, w, np.cross(w, out), 94, 58, 18))
        if L == 0:
            part('telo__ropeclips', 'Paint', *[rod([edge(z, a, b) for a, b in ((-40, -2), (-26, 15), (22, 18), (36, -12), (40, -40))], 6, 5) for z in (1400, 100, -1500, -2500)])


def rear(s, L, part):
    """The A's rear plate, with flame dampers over the exhausts."""
    rod, turned, solid, hull_of = s.rod, s.turned, s.solid, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    old.rear(s, L, without(part, ('rearplate', 'housing', 'flange', 'flangebolts', 'collar', 'pipes', 'bores', 'rings', 'stays')))
    T = s.REAR
    out = T.at(0, 0, 1) - T.at(0, 0, 0)
    up = T.at(0, 1) - T.at(0, 0)
    right = a_((1.0, 0, 0))
    P = lambda x, y, w=0.0: T.on(x=x, y=y) + out * w                        # noqa: E731
    half = [(s.top_x(s.STERN) - 4, 1884), (s.WIDE - 6, 1294), (1010, 1290), (1008, 960), (985, 840), (930, 700), (850, 604), (800, 578)]
    half = half if L < 3 else half[:4] + half[-1:]
    part('telo__rearplate', 'Paint', T.solid([T.uv(T.on(x=x, y=y)) for x, y in half + [(-x, y) for x, y in half[::-1]]], -8, 14))
    for x, r in PIPES:
        o = P(x, 1405, AWAY)
        # below: the armoured housing, welded from plates
        q = [(-112, 1448, 12), (112, 1448, 12), (-112, 1448, 200), (112, 1448, 200), (-112, 1236, 200), (112, 1236, 200), (-94, 1092, 12), (94, 1092, 12), (-94, 1100, 60), (94, 1100, 60)]
        part('Loft14__housing', 'Paint', hull_of([P(x + a, y, w) for a, y, w in q]))
        if L < 2:
            part('Loft14__collar', 'Muffler', turned([(0, 20), (80, 20), (80, 92), (0, 92)], o, up, lod(14, 9, 6, 6)))
        wall = [(0, 70), (r - 22, 70), (r - 6, 112), (r, 130), (r + 7, LONG - 14), (r + 7, LONG), (r - 2, LONG), (r - 8, LONG - 60), (0, LONG - 60)] if L < 2 else [(0, 80), (r, 130), (r + 6, LONG), (0, LONG)]
        part('Loft18__pipes', 'Muffler', turned(wall, o, up, lod(22, 14, 9, 6)))
        if L < 2:                                                           # open above: a dark hole with the plates that break the flame
            part('Loft18__bores', 'Dark', turned([(0, LONG - 62), (r - 9, LONG - 62), (r - 9, LONG - 52), (0, LONG - 52)], o, up, lod(18, 12, 8, 6)))
            part('Loft18__fins', 'Muffler', *[hull_of([o + up * h + (right * np.cos(t) + out * np.sin(t)) * a + (out * np.cos(t) - right * np.sin(t)) * e for h, g in ((LONG - 60, 30), (LONG - 12, 92)) for a in (-g, g) for e in (-3, 3)])
                                              for t in ((0.5, 1.55, 2.6) if L == 0 else (0.5,))])
            part('Loft14__stays', 'Paint', *[T.solid([T.uv(T.on(x=x + a, y=y)) for a, y in ((-26, 1712), (26, 1712), (26, 1752), (-26, 1752))], 10, AWAY - r + 8)], last=1)
        if L == 0:
            part('Loft14__flangebolts', 'Paint', *[nut(s, P(x + a * 92, y, 199), out, 13, 11) for a in (-1, 1) for y in (1262, 1420)])


def stowage(s, L, part):
    """What the crew carries on the hull's sides, above the shelf."""
    rod, turned, hull_of = s.rod, s.turned, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    for k, _ in s.BOTH:
        T = s.SIDE[k]
        out = T.at(0, 0, 1) - T.at(0, 0, 0)
        rise = T.at(0, 1) - T.at(0, 0)
        P = lambda z, y, w=0.0: T.on(z=z, y=y) + out * w                    # noqa: E731,B023
        U = lambda *q: [T.uv(T.on(z=z, y=y)) for z, y in q]                 # noqa: E731,B023
        # ---- spare links in two rows, hung on a bar by their horns
        groups = ((-1560, (1808,)), (-2280, (1808, 1676))) if k < 0 else ((-1180, (1808, 1676)), (-1900, (1808, 1676)))
        links = []
        for z, ys in groups:
            for y in ys:
                links += link(s, L, T, *T.uv(T.on(z=z, y=y)))
        part('telo__sidelinks', 'Track', *links)
        if L == 0:
            part('telo__linkrails', 'Paint', *[q for z, ys in groups for q in (rod([P(z + e, 1856, 46) for e in (-300, 300)], 9, 6), *[hull_of([P(z + e + a, y, w) for a in (-11, 11) for y, w in ((1872, -3), (1846, -3), (1872, 56), (1848, 56))]) for e in (-250, 250)])])
        # ---- the rails for the tools
        if L < 2:
            up_ = (1985, 1585, 1185) if k < 0 else (1985, 1500, 1015)
            part('telo__rails', 'Paint', *[T.solid(U((z - 17, 1562), (z + 17, 1562), (z + 17, 1852), (z - 17, 1852)), -4, 9) for z in up_], T.solid(U((up_[2] - 40, 1745), (up_[0] + 20, 1745), (up_[0] + 20, 1771), (up_[2] - 40, 1771)), 6, 14))
        loops = []
        if L == 0:
            stubs = []
            for z, y in ((1985, 1826), (1840, 1800), (1690, 1840)):         # three short tubes for the gun's cleaning gear
                w = a_((0, 0.55, 0.12)) + out
                q = old.tube(s, [P(z, y, 2), P(z, y, 2) + w * 98], 30, 24, 10)
                stubs += q[:2]
                part('telo__stubholes', 'Dark', q[2])
            part('telo__stubs', 'Paint', *stubs)
        clamp = lambda z, y, r_, lift: [rod([P(z, y, lift) + rise * (r_ + 7) * np.cos(t) + out * (r_ + 7) * np.sin(t) for t in np.linspace(-0.4, np.pi + 0.4, 6)], 6, 5),      # noqa: E731,B023
                                        T.solid(U((z - 13, y - r_ - 22), (z + 13, y - r_ - 22), (z + 13, y + r_ + 22), (z - 13, y + r_ + 22)), 8, 18)]
        if k < 0:
            # ---- left: spade and axe
            part('telo__shafts', 'Wood', rod([P(1690, 1612, 44), P(900, 1618, 44)], 17, lod(8, 5, 4, 4)), rod([P(1478, 1706, 48), P(900, 1712, 48)], 17, lod(8, 5, 4, 4)), last=2)
            blade = [(1880, 1566), (1892, 1622), (1876, 1684), (1680, 1688), (1640, 1642), (1640, 1604), (1680, 1564)]
            head = [(1520, 1674, 12), (1520, 1738, 12), (1446, 1684, 22), (1446, 1724, 22)]
            part('telo__blades', 'Steel', T.solid(U(*blade), 26, 36), hull_of([P(z, y, w) for z, y, w in ((1660, 1644, 28), (1660, 1598, 28), (1660, 1621, 58), (1540, 1628, 40), (1540, 1602, 40), (1540, 1616, 60))]),
                 hull_of([P(z, y, 48 + e * w) for z, y, w in head for e in (-1, 1)] + [P(1500, 1640, 48 + e * 4) for e in (-1, 1)] + [P(1430, 1644, 48 + e * 4) for e in (-1, 1)]), last=2)
            if L == 0:
                loops = [q for a in ((1470, 1613, 19, 44), (980, 1617, 19, 44), (1330, 1708, 19, 48), (960, 1711, 19, 48)) for q in clamp(*a)]
        else:
            # ---- right: a wooden block for the jack, the wire cutters, a crowbar
            part('telo__log', 'Wood', T.solid(s.c.rounded(U((600, 1610), (860, 1610), (860, 1812), (600, 1812)), 10, lod(1, 0, 0, 0)), 14, 124), last=2)
            part('telo__bars', 'Steel', rod([P(1960, 1592, 32), P(960, 1592, 32)], 13, lod(7, 5, 4, 4)), last=1)
            if L < 2:
                part('telo__cutters', 'Steel', *[rod([P(1900, 1694 + e * 11, 36), P(1700, 1694 + e * 11, 36), P(1560, 1694 + e * 30, 36), P(1370, 1694 + e * 35, 36)], 11, lod(7, 5, 5, 5)) for e in (-1, 1)],
                     hull_of([P(z, 1694 + y, w) for z, y in ((1880, -26), (1880, 26), (1960, -30), (1960, 30), (1996, -12), (1996, 12)) for w in (24, 48)]))
            if L == 0:
                part('telo__logbands', 'Paint', *[q for z in (650, 810) for q in (T.solid(U((z - 14, 1598), (z + 14, 1598), (z + 14, 1824), (z - 14, 1824)), 124, 132), T.solid(U((z - 14, 1814), (z + 14, 1814), (z + 14, 1821), (z - 14, 1821)), 8, 124.5), T.solid(U((z - 14, 1601), (z + 14, 1601), (z + 14, 1608), (z - 14, 1608)), 8, 124.5))])
                loops = [q for a in ((1780, 1592, 15, 32), (1060, 1592, 15, 32), (1760, 1694, 24, 36), (1440, 1694, 42, 36)) for q in clamp(*a)]
        if L == 0:
            part('telo__clamps', 'Paint', *loops)
    # ---- the tube with the gun's cleaning rods, on the left side
    T = s.SIDE[-1]
    out = T.at(0, 0, 1) - T.at(0, 0, 0)
    rise = T.at(0, 1) - T.at(0, 0)
    z0, z1, high = -1180.0, 770.0, 1776.0
    p0, p1 = (T.on(z=z, y=high) + out * 92 for z in (z0, z1))
    n = lod(16, 10, 7, 5)
    long = float(np.linalg.norm(p1 - p0))
    way = (p1 - p0) / long
    part('Cylinder07__tube', 'Paint', turned([(0, 0), (74, 0), (82, 8), (82, long - 8), (74, long), (0, long)] if L == 0 else [(0, 0), (82, 0), (82, long), (0, long)], p0, way, 16, n))
    if L < 2:
        part('Cylinder07__caps', 'Paint', turned([(78, long - 96), (90, long - 96), (90, long + 8), (0, long + 8), (0, long - 20), (78, long - 20)], p0, way, 16, n), turned([(0, 20), (0, -8), (90, -8), (90, 96), (78, 96), (78, 20)], p0, way, 16, n))
        for z in (560, -170, -960):                                         # bands of flat iron round it, screwed to the hull
            m = T.on(z=z, y=high) + out * 92
            t = np.linspace(-0.5, np.pi + 0.5, lod(9, 6, 4, 4))
            q = [m + (rise * np.cos(g) + out * np.sin(g)) * 87 for g in t]
            part('Loft11__bands', 'Paint', s.c.strip([T.on(z=z, y=high + 104) + out * 4, *q, T.on(z=z, y=high - 104) + out * 4], 34, 8, up=(0, 0, 1)))
            part('Loft11__cradles', 'Paint', hull_of([m + rise * a + out * b + way * e for a, b in ((-60, -48), (60, -48), (-70, -96), (70, -96)) for e in (-34, 34)]))

    elif L == 2:                                                            # (the frame must have a mesh in the wreck too: what the wreck does not have keeps its unburnt look)
        m = T.on(z=560, y=high) + out * 92
        part('Loft11__cradles', 'Paint', hull_of([m + rise * a + out * b + way * e for a, b in ((-60, -48), (60, -48), (-70, -96), (70, -96)) for e in (-34, 34)]))


def turret(s, L, part):
    """The A's turret without spare links and pistol plug, its mantlet with a chin: below its middle it goes straight down, so that no shot glances off into the roof."""
    lod = lambda *v: v[L]                                                   # noqa: E731
    old.turret(s, L, without(part, ('links', 'linkhooks', 'plug', 'plugchain', 'shield')))
    _, gy, gz = s.GUN
    X, Q = s.SHIELD, s.ROUND
    arc = lambda q: [(gz + q * np.cos(t), gy + q * np.sin(t)) for t in np.linspace(np.pi / 2, -0.30, lod(12, 8, 5, 3))]      # noqa: E731
    chin = lambda d: [(gz + Q - 4 - d, gy - 190), (gz + Q - 6 - d, gy - Q + 26), (gz + Q - 32 - d, gy - Q - 6 + d), (gz - 120, gy - Q - 6 + d)]      # noqa: E731
    if L < 2:
        body = s.hull_of([(a * x, y, z) for a in (-1, 1) for x, ring in ((X - 22, arc(Q) + chin(0) + [(gz - 120, gy + Q)]), (X, arc(Q - 26) + chin(26) + [(gz - 120, gy + Q - 26)])) for z, y in ring])
    else:
        body = s.solid(arc(Q) + chin(0)[1:2] + [(gz - 260, gy - Q - 6), (gz - 260, gy + Q)], -X, X, 'side')
    part('Celo_tankud__shield', 'Paint', body)


def gear(s, L, part):
    """The A's wheels, plainer; the idler is the later one that throws out mud and snow: two rims on open spokes."""
    turned, solid = s.turned, s.solid
    lod = lambda *v: v[L]                                                   # noqa: E731
    O, X = (0.0, 0.0, 0.0), (1, 0, 0)
    few_ = L == 1 and getattr(s, 'FEW', False)                              # (the wreck's near level)
    W, M = s.WHEEL, s.MIDDLE
    old.gear(s, L, without(part, ('WHO__tyres', 'WHO__dish', 'WHO__hub', 'WHO__bolts', 'WHO__middle', 'WHO__inner', 'WHI__tyres', 'WHI__dish', 'WHI__hub', 'WHI__bolts', 'WHI__inner', 'IDL__rims', 'IDL__disc', 'IDL__ribs', 'IDL__hub', 'IDL__bolts', 'SPR__bolts', *(('SPR__rings', 'SPR__hub') if few_ else ()))))
    n0, few = lod(28, 16, 11, 8), lod(14, 10, 8, 6)
    ring = lambda x, r_, m, size, turn=0.0: [cone(s, (x, r_ * np.cos(t), r_ * np.sin(t)), X, *size, 5) for t in np.arange(m) * 2 * np.pi / m + turn]       # noqa: E731

    def tyre(x0, x1, sides, fine=True):
        if L == 0 and fine:
            return turned([(370, x0), (W, x0), (W, x1 - 9), (W - 10, x1), (370, x1 - 6)], O, X, 16, sides)
        return turned([(370, x0), (W, x0), (W, x1), (370, x1)], O, X, 16, sides)
    disc = lambda x0, x1, sides: turned([(0, x0 + 30), (378, x0 + 4), (378, x1 - 4), (0, x1 - 30)], O, X, 16, sides)      # noqa: E731
    a, b = 1491.0, 1591.0
    part('WHO__tyres', 'Rubber', tyre(a, b, n0))
    dish = {0: [(0, a + 8), (378, a + 30), (378, b - 3), (366, b), (330, b), (318, b - 11), (170, b - 64), (0, b - 66)], 1: [(0, a + 8), (378, a + 30), (378, b - 3), (325, b - 4), (170, b - 62), (0, b - 62)]}
    part('WHO__dish', 'Wheel', turned(dish[min(L, 1)] if L < 3 else [(0, a + 10), (378, a + 10), (378, b - 4), (0, b - 50)], O, X, 16, n0))
    part('WHO__hub', 'Wheel', turned([(0, b - 70), (132, b - 70), (130, b - 52), (76, b - 44), (66, b - 14), (52, b + 16), (0, b + 24)] if L == 0 else [(0, b - 66), (126, b - 66), (68, b - 40), (50, b + 22), (0, b + 24)], O, X, 18, lod(12, 9, 7, 6)), last=2)
    if L == 0:
        part('WHO__bolts', 'Wheel', *ring(b - 50, 99, 8, (17, 20)))
    part('WHO__middle', 'Rubber', tyre(1019, 1119, few, False), last=1)
    part('WHO__inner', 'Wheel', disc(1019, 1119, few), turned([(0, 1100), (70, 1100), (70, a + 14), (0, a + 14)], O, X, 12, 8), last=1)
    a, b = M + 8, M + 112
    part('WHI__tyres', 'Rubber', tyre(a, b, n0), *([tyre(M - 112, M - 8, few, False)] if L < 2 else []))
    bulge = {0: [(0, a), (378, a + 4), (378, b - 3), (366, b), (330, b), (318, b - 3), (190, b + 30), (0, b + 34)], 1: [(0, a), (378, a + 4), (378, b - 3), (325, b - 2), (180, b + 32), (0, b + 32)]}
    part('WHI__dish', 'Wheel', turned(bulge[min(L, 1)] if L < 3 else [(0, a), (378, a), (378, b - 4), (0, b + 26)], O, X, 16, n0))
    part('WHI__hub', 'Wheel', turned([(0, b + 26), (128, b + 26), (126, b + 44), (72, b + 50), (62, b + 76), (50, b + 88), (0, b + 92)] if L == 0 else [(0, b + 26), (124, b + 28), (66, b + 52), (50, b + 88), (0, b + 92)], O, X, 18, lod(12, 9, 7, 6)), last=2)
    if L == 0:
        part('WHI__bolts', 'Wheel', *ring(b + 44, 99, 8, (17, 20)))
    part('WHI__inner', 'Wheel', disc(M - 112, M - 8, few), turned([(0, 960), (60, 960), (60, M - 60), (0, M - 60)], O, X, 12, 8), last=1)
    if L == 0:                                                              # the sprocket's rim has 34 more, which are painted
        xo = M + 225
        part('SPR__bolts', 'Wheel', *ring(xo + 23, 190, 8, (17, 18)), *[nut(s, (xo + 86, e * 36, e * 14), X, 13, 14) for e in (-1, 1)])
    if few_:                                                                # one toothed disc, the openings painted on it
        r0, r1 = 372.0, s.SPROCKET
        tooth = [(r_ * np.sin(2 * np.pi * i / 17 + np.radians(d)), r_ * np.cos(2 * np.pi * i / 17 + np.radians(d))) for i in range(17) for r_, d in ((r0, -7), (r1, -2.4), (r1, 2.4), (r0, 7))]
        part('SPR__rings', 'Wheel', solid(tooth, M + 205, M + 238, 'side'), turned([(0, M - 225), (300, M - 225), (300, M + 206)], O, X, 16, 10))
        part('SPR__hub', 'Wheel', turned([(0, M + 235), (150, M + 235), (110, M + 313), (0, M + 313)], O, X, 24, 10))
    # ---- the idler
    R = s.IDLER
    a, b = M + 58, M + 130
    if L < 2:
        part('IDL__rims', 'Wheel', *[turned([(R - 46, x0), (R, x0), (R, x1), (R - 46, x1)], O, X, 16, lod(28, 16, 8, 8)) for x0, x1 in ((a, b), (M - 130, M - 58))])
        spokes = []
        m = 10
        for t in np.arange(m) * 2 * np.pi / m:
            spokes.append(s.hull_of([(x, r_ * np.cos(t) + e * np.sin(t), r_ * np.sin(t) - e * np.cos(t)) for r_, x in ((110, M - 40), (110, M + 60), (R - 30, M + 64), (R - 30, M + 120)) for e in (-11, 11)]))
            if L == 0:
                spokes.append(s.hull_of([(x, r_ * np.cos(t) + e * np.sin(t), r_ * np.sin(t) - e * np.cos(t)) for r_, x in ((110, M - 60), (110, M + 40), (R - 30, M - 64), (R - 30, M - 120)) for e in (-11, 11)]))
        part('IDL__ribs', 'Wheel', *spokes)
        part('IDL__hub', 'Wheel', turned([(0, M - 110), (122, M - 110), (122, b + 10), (116, b + 24), (60, b + 30), (0, b + 32)], O, X, 20, lod(18, 10, 8, 8)))
        if L == 0:
            part('IDL__bolts', 'Wheel', *ring(b + 22, 92, 8, (13, 16)))
    else:
        part('IDL__rims', 'Wheel', turned([(0, M - 130), (R, M - 130), (R, b), (0, b + 30)], O, X, 16, lod(0, 0, 12, 8)))
