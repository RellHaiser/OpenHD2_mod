"""The list of parts of the Mercedes-Benz L 3000 S (tools/l3000_source.py has the curves and explains the axes; the helpers are citroen_source.py's).

At most 50,000 vertices for the nearest level (docs/Vehicle_Pipeline.md), so the grille's wire, rivets and joints are left to the texture and its normal map.
The cab's inside is the Opel's (opel_parts.py) where the two lorries are alike, moved to this cab: seat, pedals and steering wheel keep their places to each other, as the
game's men sit and climb by them. The radiator's star is made in build_l3000.py: its arms have ridges, which Sculta's outlines have not.
"""
import numpy as np

both = (1, -1)


def parts(c, L, let, part):
    box, rod, strip, turned, sheet, cutter, cutter_end, outline, on_side, f, pt, pts, seg = (
        c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.outline, c.on_side, c.f, c.pt, c.pts, c.seg)
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, U = c.BACK, c.UP

    def inside(e):
        """A part with the Opel's places, moved into this cab."""
        return '(%s) | move%s' % (e, pt((0, U, B)))

    def shell(G, t):
        """A skin t thick whose outside is the net G."""
        return sheet(c.pushed(G, -t / 2), t)

    def band(P, wide, thick, up, closed=False):
        """A flat strip lying across `up`."""
        return 'sweep(rect2d(%s,%s),%s,%sup=(%.3f,%.3f,%.3f))' % (f(wide), f(thick), pts(P), 'closed=true,' if closed else '', up[2], -up[0], up[1])

    def loop(P, r, n):
        return 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (f(r), seg(n), pts(P))

    def beam(p, q, wide, high, n=1):
        """A wooden or steel bar from p to q, upright; n lengths."""
        p, q = a(p, float), a(q, float)
        return strip([p + (q - p) * t for t in np.linspace(0, 1, n + 1)], high, wide)

    def sbox(s, x0, x1, *rest):
        """A box on the side s."""
        return box(*sorted((s * x0, s * x1)), *rest)

    def bolt(at, to, r=9, h=7):
        return turned([(0, h), (r, h), (r, -2)], at, to, 6, exactly=6)

    # ================= cab and bonnet: one skin, its openings and what fills them
    nq = lod(18, 11, 8, 6)
    G = c.skin(545, c.JOINT + 1, lod(23, 13, 10, 8), nq)
    H = c.skin(c.JOINT - 1, c.FRONT_Z + 4, lod(9, 5, 3, 3), nq)
    for s, n in ((1, 'R'), (-1, 'L')):
        let('_door' + n, cutter(outline(c.DOOR, 3), *sorted((s * 450, s * 1000))))
    let('_screen', cutter_end(outline(c.SCREEN), 1300, 1700))
    let('_back', cutter_end(outline(c.BACKLIGHT), 400, 660))
    doors = ' | cut(_doorR) | cut(_doorL)'
    part('telo__skin', 'Paint', shell(G, lod(12, 14, 18, 24)) + doors + ' | cut(_screen)')
    part('telo__bonnet', 'Paint', shell(H, 5))
    e = c.section(545, 60)
    end = [(x, y, 545) for x, y in np.vstack((e[:, :2], (e[:, :2] * (-1, 1))[::-1]))]
    part('telo__rearwall', 'Paint', 'yz([%s],545,551)' % ','.join('(%s,%s)' % (f(-p[0]), f(p[1])) for p in end[::lod(3, 4, 6, 10)]) + ' | cut(_back)')
    part('telo__sill', 'Chassis', *[sheet([[(s * x, y, z) for z in np.linspace(552, 1700, lod(5, 3, 2, 2))] for x, y in ((790, 776), (700, 770), (700, 620))], 5) for s in both], last=2)

    let('_thick', shell(G, lod(30, 28, 26, 24)))
    let('_lip', sheet(c.pushed(c.skin(545, c.JOINT + 1, 13, 9), -18), 8))
    let('_inner', sheet(c.pushed(c.skin(572, 1560, lod(12, 9, 8, 6), lod(11, 8, 7, 5)), -34), lod(8, 12, 16, 20)))
    let('_post', cutter_end([(-706, 1560), (-680, 2074), (680, 2074), (706, 1560)], 1300, 1700))
    let('_postlip', cutter_end([(-711, 1555), (-685, 2079), (685, 2079), (711, 1555)], 1295, 1705))      # (not in one plane with the lining's end)
    lips = []
    for s, name, pane in ((1, 'DOORR00', 'Sklo02'), (-1, 'DOORL00', 'Sklo03')):
        lo, hi = (450, 1000) if s > 0 else (-1000, -450)
        part(name + '__panel', 'Paint', '_thick | intersect(%s) | cut(%s)' % (cutter(outline(c.DOOR), lo, hi), cutter(outline(c.WINDOW), lo - 50, hi + 50)))
        card = {1: 'Mesh03', -1: 'Mesh04'}[s]
        part(card + '__card', 'Inside', '_inner | cut(_post) | intersect(%s) | cut(%s)' % (cutter(outline(c.DOOR, 6), lo, hi), cutter(outline(c.WINDOW, 2), lo - 50, hi + 50)), last=2)
        lips.append('_lip | cut(_postlip) | intersect(%s) | cut(%s)' % (cutter(outline(c.DOOR, 15), lo, hi), cutter(outline(c.DOOR, -9), lo - 50, hi + 50)))
        if L == 0:                                                          # the panes are the same at every distance
            part(pane + '__pane', 'Glass', sheet(c.pushed(c.skin(660, 1480, 9, 9), -20), 3) + ' | intersect(%s)' % cutter(outline(c.WINDOW, 6), lo, hi))
        part(name + '__frame', 'Paint', loop(on_side(outline(c.WINDOW, 7), 1, s), 7, 4), last=1)
        # outside: the handle, two hinges with their pins
        zh, yh = 668, 1462
        x = c.side_x(zh, yh)
        part(name + '__handle', 'Steel', rod([(s * (x - 6), yh, zh), (s * (x + 40), yh, zh)], 9, 8),
             rod([(s * (x + 38), yh, zh - 14), (s * (x + 42), yh + 2, zh + 30), (s * (x + 40), yh - 3, zh + 78), (s * (x + 32), yh - 12, zh + 112)], 8, 7), last=0)
        if L == 1:
            part(name + '__handle', 'Steel', strip([(s * (x - 6), yh, zh), (s * (x + 40), yh, zh + 6), (s * (x + 32), yh - 12, zh + 112)], 16, 14))
        part(name + '__boss', 'Steel', turned([(19, -4), (19, 4), (11, 9), (0, 9)], (s * x, yh, zh), (s, 0, 0), 10), last=0)
        part(name + '__hinges', 'Paint', *[rod([(s * (c.side_x(1548, y) + 14), y - 46, 1548), (s * (c.side_x(1548, y) + 14), y + 46, 1548)], 13, 7) for y in c.HINGE_Y], last=1)
        part(name + '__leaves', 'Paint', *[sbox(s, c.side_x(1516, y) - 4, c.side_x(1516, y) + 9, y - 36, y + 36, 1478, 1546) for y in c.HINGE_Y], last=0)
        # inside: handle, window crank, a map pocket
        zi, zc = 720, 1080
        xi, xc = c.side_x(zi, 1390) - 38, c.side_x(zc, 1390) - 38
        part(card + '__inside', 'Chrome', turned([(16, 0), (16, 8), (9, 20), (0, 20)], (s * xi, 1390, zi), (-s, 0, 0), 8),
             rod([(s * (xi - 16), 1390, zi), (s * (xi - 24), 1386, zi + 50), (s * (xi - 22), 1376, zi + 96)], 7, 6),
             turned([(22, 0), (22, 8), (0, 14)], (s * xc, 1390, zc), (-s, 0, 0), 10),
             rod([(s * (xc - 10), 1390, zc), (s * (xc - 16), 1315, zc + 34), (s * (xc - 48), 1313, zc + 34)], 7, 6), last=0)
        q = [(z, 1080) for z in (780, 1020, 1260)]
        part(card + '__pocket', 'Inside', sheet([[p + a((-s * d, y, 0)) for p in map(a, on_side(q, -40, s))] for d, y in ((0, -190), (26, -180), (30, 0), (22, 4))], 4), last=1)
    part('Object01__lip', 'Black', *lips, last=0)

    # ---- the gutter over the doors; the joint and the crease of the bonnet
    rail = [(572, 1700), (578, 2050), (640, 2126), (1000, 2136), (1230, 2130), (1340, 2086), (1416, 1990)]
    q = c.spline([(z, y, 0) for z, y in rail], lod(14, 9, 6, 4))[:, :2]
    part('telo__gutter', 'Paint', *[rod(on_side(q, 3, s), 8, 4) for s in both], last=1)
    waist = lambda z: float(np.interp(z, c._B[:, 0], c._B[:, 2]))           # noqa: E731
    edge = [(z, waist(z) - 20) for z in np.linspace(c.JOINT + 10, c.FRONT_Z - 6, lod(6, 4, 3, 2))]
    part('telo__crease', 'Paint', *[rod(on_side(edge, 1, s), 7, 5) for s in both], last=1)
    top = lambda z: a((0, float(c.section(z)[-1, 1]) + 1, float(c.section(z)[-1, 2])))      # noqa: E731
    part('telo__hinge', 'Steel', rod([top(z) for z in (c.JOINT + 12, 2000, 2280, c.FRONT_Z - 6)], 7, 6), last=1)
    ring = c.section(c.JOINT, lod(18, 11, 8, 6))
    ring = np.vstack((ring, (ring * (-1, 1, 1))[-2::-1]))
    part('telo__cowlbead', 'Paint', rod(ring[1:-1], 9, 5), last=1)
    part('telo__shelljoint', 'Black', rod(np.vstack((lambda r: (r, (r * (-1, 1, 1))[-2::-1]))(c.section(c.FRONT_Z, 12)))[1:-1] - a((0, 2, 0)), 5, 4), last=0)

    # ---- the slots in the bonnet's sides: upright, a pressed lip over each; grips and catches
    if L == 0:
        part('telo__louvres', 'Paint', *[band([a(on_side([(z, 1066 + 212 * t + (2488 - z) * 0.02)], d, s)[0]) for t, d in ((0.0, -3), (0.06, 7), (0.94, 7), (1.0, -3))], 15, 7, (s, 0, 0.35)) for s in both for z in c.LOUVRES])
    part('telo__catches', 'Steel', *[x for s in both for z in (1830, 2470) for x in (
        turned([(20, -4), (20, 8), (13, 20), (0, 22)], (s * c.side_x(z, waist(z) - 42), waist(z) - 46, z), (s, 0.2, 0), 9),)],
        *[x for s in both for z, y in ((1790, 1010), (2515, 1010)) for x in (
            rod([(s * (c.side_x(z, y) + d), y + v, z) for v, d in ((70, 2), (60, 18), (-50, 20), (-66, 4))], 7, 5), rod([(s * (c.side_x(z, y) + 20), y + 52, z - 30), (s * (c.side_x(z, y) + 20), y + 52, z + 30)], 7, 5))], last=0)

    # ---- the windscreen: rubber, pane, two wipers from above
    P = [c.on_screen(x, y, -6) for x, y in outline(c.SCREEN, 9)]
    tip = tuple(c.TIP)
    part('telo__screenframe', 'Black', band(P, 20, 26, tip, True), last=2)
    if L == 0:
        R = [[c.on_screen(x, y, -6.6) for x in np.linspace(-700, 700, 11)] for y in (1646, 1790, 1930, 2076)]
        part('sklo00__pane', 'Glass', sheet(R, 3) + ' | intersect(%s)' % cutter_end(outline(c.SCREEN, 5), 1300, 1700))
        part('sklo01__pane', 'Glass', box(-330, 330, 1800, 1996, 546, 549) + ' | intersect(%s)' % cutter_end(outline(c.BACKLIGHT, 5), 400, 660))
    wipers = []
    for x in (-330, 330):
        o, m, b0, b1 = c.on_screen(x, 2078, 6), c.on_screen(x - 60, 1970, 16), c.on_screen(x - 20, 2036, 9), c.on_screen(x - 190, 1800, 7)
        wipers += [turned([(13, -8), (13, 14), (0, 20)], o, tip, 8), rod([o + a(tip) * 10, m, (b0 + b1) / 2 + a(tip) * 9], 5, 6), band([b0, (b0 + b1) / 2, b1], 6, 13, tip)]
    part('telo__wipers', 'Black', *wipers, last=0)
    part('telo__backrim', 'Black', band([(x, y, 542) for x, y in outline(c.BACKLIGHT, 7)], 18, 9, (0, 0, -1), True), last=1)

    # ================= the radiator's shell, the grille, the crank's hole, the filler cap
    rows = [c.RINGS[i] for i in lod(range(7), (0, 1, 3, 4, 5, 6), (0, 1, 4, 5, 6), (0, 1, 4, 5, 6))]
    part('telo__shell', 'Paint', sheet(c.nose(lod(9, 6, 4, 3), rows), 4)[:-1] + ',closed=true)')
    x, y0, y1 = c.OPEN
    Z = c.SHELL_Z
    w = lod(1, 2, 12, 12)
    part('telo__grille', 'Mesh', 'yz([%s],%s,%s)' % (','.join('(%s,%s)' % q for q in ((-x - w, y0 - w), (x + w, y0 - w), (x + w, y1 + w), (-x - w, y1 + w))), f(Z - 34), f(Z - 29)))
    part('telo__grillerim', 'Paint', loop([(s * (x + 5), y, Z + 1) for s, y in ((1, y0 - 5), (1, y1 + 5), (-1, y1 + 5), (-1, y0 - 5))], 7, 6), last=1)
    O = c.ring(lod(9, 6, 4, 3), 0.22)
    part('telo__shellrim', 'Paint', loop([(x_, y_, Z - 1) for x_, y_ in O], 6, 5), last=0)
    part('telo__crank', 'Black', turned([(0, 4), (20, 4), (23, 12), (32, 12), (35, 5), (35, -8)], (0, 730, Z), (0, 0, 1), 14), last=0)
    if L:
        part('telo__crank', 'Black', turned([(0, 4), (30, 4), (30, -2)], (0, 730, Z), (0, 0, 1), 10), last=1)
    part('Cylinder02__cap', 'Steel', turned([(46, -14), (46, 12), (40, 20), (12, 24), (0, 24)], (0, 1484, 2668), (0, 1, 0), 16), last=2)

    # ================= wings, lamps, steps
    fine = c.wing(160, 60).reshape(-1, 3)
    on_wing = lambda x, z: float(fine[np.argmin((fine[:, 0] - x) ** 2 + (fine[:, 2] - z) ** 2 + 1e4 * (fine[:, 1] < 560)), 1])      # noqa: E731
    nu, nv = lod(20, 12, 8, 6), lod(11, 7, 5, 4)
    for s, fr, re, lamp, flap in ((1, 'Loft17', 'Loft18', 'light04', 'Box45'), (-1, 'Loft16', 'Loft07', 'light01', 'Box30')):
        k = 'LxR'[s + 1]
        t = a((s, 1, 1))
        W = c.wing(nu, nv)
        part(fr + '__wing', 'Paint', shell(W * t, 4))
        part(fr + '__bead', 'Paint', rod(c.wing(lod(18, 12, 8, 6), 9)[:, 0] * t, 7, 4), last=0)
        part(re + '__wing', 'Paint', shell(c.rear_wing(lod(17, 11, 7, 6), lod(8, 6, 4, 4)) * t, 4))
        part(re + '__bead', 'Paint', rod(c.rear_wing(lod(18, 12, 8, 6), 8)[:, 0] * t, 7, 4), last=0)
        # the sheet between wing, bonnet and frame; the apron in front, from the wing to the radiator's foot
        q = c.wing(nu, 9)[:, -1]
        foot = [(c.side_x(min(max(p[2], 1724), 2552), 880) - 6 if p[2] < 2560 else 322, max(min(c.low(min(p[2], 2556)) + 20, 900), 600) if p[1] > 640 else p[1] - 10, p[2]) for p in q]
        foot = [(min(x_, 628), min(y_, p[1] - 4) if p[1] < 900 else y_, z_) for (x_, y_, z_), p in zip(foot, q)]
        part(fr + '__apron', 'Paint', sheet([[(s * (p[0] + 7), p[1] - 1, p[2] - (0 if p[1] > 900 else 3)) for p in q], [(s * p[0], p[1], p[2]) for p in foot]], 4), last=3)
        hang = [p for p in foot if p[1] > 740 and 1740 < p[2] < 2700]
        part(fr + '__inner', 'Chassis', sheet([[(s * p[0], p[1], p[2]) for p in hang], [(s * 400, 600, p[2]) for p in hang]], 4), last=1)
        # the step under the door: chequered plate in a frame, on two brackets
        part(fr + '__step', 'Steel', box(*sorted((s * 742, s * 1030)), 436, 446, 640, 1560))
        part(fr + '__steprim', 'Chassis', *[box(*sorted((s * 1030, s * 1040)), 424, 452, 640, 1560), box(*sorted((s * 732, s * 742)), 424, 452, 640, 1560)], last=1)
        part(fr + '__brackets', 'Chassis', *[strip([(s * 410, 690, z), (s * 560, 680, z), (s * 700, 600, z), (s * 740, 428, z), (s * 1030, 428, z)], 44, 9, up=(0, 0, 1)) for z in (820, 1370)], last=1)
        part(re + '__stays', 'Chassis', *[rod([(s * 440, 700, z), (s * 560, 740, z), (s * 1060, y, z)], 13, 5) for z, y in ((-1160, 700), (-2048, 700))], last=1)
        # the headlamps under their blackout covers, on stalks that stand on the wing
        X, Y, Zl = s * c.LAMP[0], c.LAMP[1], c.LAMP[2]
        part(lamp + '__case', 'Paint', turned([(0, -176), (30, -168), (62, -140), (86, -94), (100, -42), (104, 0), (0, 0)], (X, Y, Zl), (0, 0, 1), 20))
        part(lamp + '__ring', 'Paint', turned([(104, -14), (111, -12), (112, 6), (106, 15), (96, 15), (96, 4), (104, -14)], (X, Y, Zl), (0, 0, 1), 20), last=1)
        part(lamp + '__mask', 'Paint', turned([(0, 30), (40, 28), (74, 21), (98, 9), (98, 2), (0, 2)], (X, Y, Zl), (0, 0, 1), 20), last=2)
        part(lamp + '__slit', 'Black', box(X - 52, X + 52, Y - 17, Y + 17, Zl + 20, Zl + 34), last=2)
        part(lamp + '__light', 'Lens', box(X - 44, X + 44, Y - 9, Y + 9, Zl + 33, Zl + 36), last=1)
        part(lamp + '__hood', 'Paint', sheet([[(X + x_, Y + y_, Zl + z_) for x_, y_ in ((-62, 2), (-60, 20), (-50, 27), (50, 27), (60, 20), (62, 2))] for z_ in (14, 64)], 3), last=0)
        yw = on_wing(c.LAMP[0], 2640)
        part(lamp + '__stalk', 'Paint', turned([(46, -14), (42, 6), (22, 16), (18, 40), (18, Y - 90 - yw)], (X, yw, 2640), (0, 1, 0.02), 10), last=2)
        # mirrors on their arms at the door's hinge
        arm = a((s * (c.side_x(1520, 1560) + 12), 1560, 1530))
        m = a((s * 1046, 1716, 1470))
        part('telo__mirror' + k, 'Black', rod([arm, arm + a((s * 40, 20, 2)), m + a((s * -44, -60, 26)), m + a((0, -4, 14))], 7, 6), turned([(0, 20), (34, 17), (72, 6), (74, 0), (70, -4), (0, -4)], m, (0, 0, 1), 14), last=1)
        part('telo__glass' + k, 'Lens', turned([(0, 7), (66, 7), (68, 3)], m, (0, 0, -1), 14), last=0)
        part('telo__semaphore' + k, 'Paint', strip([a((s * (c.side_x(560, 1700) + 6), y, 575)) for y in (1660, 1860)], 30, 26, up=(0, 0, 1)), last=1)
        # behind the rear wheel: a board with the lamps, on the left the number
        part(flap + '__board', 'Paint', sheet([[(s * x_, y, z) for x_ in lod((556, 820, 1092), (556, 1092), (556, 1092), (556, 1092))] for y, z in ((960, -2146), (760, -2160), (520, -2160))], 5))
        part(flap + '__lamp', 'Black', turned([(0, -36), (42, -34), (46, 0), (46, 12), (0, 12)], (s * 640, 905, -2168), (0, 0, -1), 12), last=2)
        part(flap + '__tail', 'Red', turned([(38, 9), (36, 18), (22, 24), (0, 26)], (s * 640, 905, -2168), (0, 0, -1), 12), last=2)
        part(re + '__flap', 'Rubber', sheet([[(s * x_, y, z) for x_ in (580, 830, 1070)] for y, z in ((540, -2156), (420, -2164), (300, -2158))], 7), last=1)
    part('SPZtka01__plate', 'Plate', cutter_end([(-900, 690), (-560, 690), (-560, 890), (-900, 890)], -3078, -3073), last=2)
    part('SPZtka01__back', 'Chassis', box(-906, -554, 684, 896, -3073, -3064), box(-556, -420, 748, 790, -3062, -3054), last=2)

    # ================= bumper, number plate, hooks
    y0, y1, Z, X = c.BLADE
    prof = ((y0, -58), (y0 + 1, -5), (y0 + 6, 0), (y1 - 6, 0), (y1 - 1, -5), (y1, -58)) if L < 2 else ((y0, -58), (y0, 0), (y1, 0), (y1, -58))
    ends = [(-X, -70), (-X, -24), (-X + 24, 0)] if L < 2 else [(-X, -50), (-X + 10, 0)]
    path = ends + [(0, 0)] + [(-x_, z_) for x_, z_ in ends[::-1]]
    part('Loft02__blade', 'Paint', sheet([[(x_ * (1 + d / 2400), y, Z + z_ + d) for x_, z_ in path] for y, d in prof], 5))
    part('telo__valance', 'Paint', sheet([[(x, y, z) for x in lod((-404, 0, 404), (-404, 404), (-404, 404), (-404, 404))] for y, z in ((668, 2600), (702, 2612), (702, 2936), (670, 2944))], 4))
    part('Loft02__bolts', 'Steel', *[turned([(0, 9), (15, 7), (17, 0)], (s * 384, (y0 + y1) / 2 + d, Z), (0, 0, 1), 10) for s in both for d in (-36, 36)], last=0)
    part('SPZtka00__plate', 'Plate', cutter_end([(c.PLATE[0] - 240, c.PLATE[1] - 52), (c.PLATE[0] + 240, c.PLATE[1] - 52), (c.PLATE[0] + 240, c.PLATE[1] + 52), (c.PLATE[0] - 240, c.PLATE[1] + 52)], Z + 3, Z + 7), last=2)
    part('Box29__hooks', 'Chassis', *[rod([(s * 384, 560, 2880), (s * 384, 552, 3030), (s * 384, 516, 3062), (s * 384, 476, 3040), (s * 384, 474, 3006)], 13, 7) for s in both], last=1)

    # ================= the frame and what hangs on it
    side_ = [(2950, 385, 612), (2480, 385, 620), (1760, 385, 656), (1240, 420, 700), (700, 430, 706), (-2800, 430, 706), (-3040, 430, 706)]
    for s in both:
        k = 'LxR'[s + 1]
        part('Box54__rail' + k, 'Chassis', strip([(s * x, y, z) for z, x, y in side_], 160, 9),
             *[strip([(s * (x - 28), y + d, z) for z, x, y in side_], 9, 64) for d in (76, -76)][:lod(2, 2, 0, 0)], last=2)
        if L > 2:
            part('Box54__rail' + k, 'Chassis', strip([(s * x, y, z) for z, x, y in side_[1::2] + side_[-1:]], 160, 9))
        for frame, X, z0, z1, y0, y1, ax, n in (('Box29', 385, 1690, 2760, 540, 420, 2196, 5), ('Box25', 500, -2270, -940, 636, 560, c.REAR_AXLE, 8)):
            leaves = []
            m = lod(n, 2, 1, 0)
            for i in range(m):
                q = 1 - i / m * 0.82
                zs = [ax + (z - ax) * q for z in (z0, (z0 + ax) / 2, ax, (z1 + ax) / 2, z1)]
                rise = [1, 0.27, 0, 0.27, 1]
                leaves.append(strip([(s * X, y1 + (y0 - y1) * u * q * q - i * 62 / m, z) for z, u in zip(zs, rise)], 62 / m - (1 if m > 2 else 0), 60))
            part(frame + '__spring' + k, 'Chassis', *leaves, last=2)
            part(frame + '__shackles' + k, 'Chassis', *[rod([(s * (X - 44), y, z), (s * (X + 44), y, z)], 19, 8) for z, y in ((z0, y0), (z1, y0))],
                 *[sbox(s, X - 30, X + 30, y0 - 10, 590 if frame == 'Box29' else 650, z - 16, z + 16) for z in (z0, z1)],
                 *[sbox(s, X - 40, X + 40, y1 - 84, y1 + 16, ax + d - 14, ax + d + 14) for d in (-58, 58)], last=0)
    part('Box54__cross', 'Chassis', *[box(-w, w, y - 56, y + 56, z - 36, z + 36) for z, w, y in ((2640, 380, 612), (900, 425, 700), (-60, 428, 706), (-960, 428, 706), (-2240, 428, 706), (-3010, 428, 706))], last=2)
    part('Box54__radiatorfoot', 'Chassis', box(-300, 300, 640, 692, 2560, 2700), last=1)
    part('Box54__bladearms', 'Chassis', *[box(*sorted((s * 372, s * 396)), 570, 688, 2900, 2990) for s in both], last=2)
    part('Box54__engine', 'Chassis', 'loft([(0,rect2d(250,150,r=30,segs=1)),(300,rect2d(280,210,r=30,segs=1)),(700,rect2d(280,190,r=30,segs=1)),(760,rect2d(330,330,r=120,segs=1)),(860,rect2d(330,330,r=120,segs=1)),(1000,rect2d(210,230,r=40,segs=1)),(1220,rect2d(180,200,r=40,segs=1)),(1260,rect2d(90,90,r=30,segs=1))]) | rot(0,-90,0) | move%s' % pt((0, 590, 2400)) if L < 2 else box(-140, 140, 500, 700, 1180, 2400), last=2)
    part('Box54__block', 'Chassis', box(-170, 170, 690, 1180, 1800, 2460), last=1)
    part('Box54__exhaust', 'Chassis', rod([(-200, 900, 2100), (-250, 560, 2010), (-270, 480, 1780), (-300, 460, 1400), (-560, 452, 1260), (-600, 450, 1120)], 24, 8),
         rod([(-600, 450, 560), (-650, 446, 440), (-776, 442, 330), (-830, 440, 270)], 22, 8), last=1)
    part('Box54__silencer', 'Chassis', turned([(0, 0), (70, 6), (78, 20), (78, 540), (70, 554), (0, 560)], (-600, 450, 560), (0, 0, 1), 14), last=2)
    part('Prism02__shaft', 'Chassis', rod([(0, 560, 1160), (0, 545, -60)], 42, 10), rod([(0, 545, -60), (0, 470, -1420)], 42, 10),
         *[turned([(0, -44), (62, -34), (62, 34), (0, 44)], p, (0, 0, 1), 8) for p in ((0, 560, 1140), (0, 545, -60), (0, 472, -1390))], last=2)
    part('Prism02__hanger', 'Chassis', box(-120, 120, 610, 653, -88, -32), box(-90, 90, 470, 620, -78, -42), last=0)
    part('AXIS00__beam', 'Chassis', strip([(x, y, 2196) for x, y in ((-840, 465), (-750, 465), (-690, 462), (-600, 392), (-352, 372), (352, 372), (600, 392), (690, 462), (750, 465), (840, 465))], 76, 58), last=2)
    part('AXIS00__steering', 'Chassis', rod([(-690, 420, 2040), (690, 420, 2040)], 17, 7), *[rod([(s * 690, 420, 2040), (s * 730, 440, 2180)], 20, 7) for s in both],
         rod([(-400, 560, 1880), (-470, 450, 1960), (-690, 440, 2090)], 16, 7), last=1)
    part('AXIS01__tube', 'Chassis', rod([(x, 465, c.REAR_AXLE) for x in (-825, -330, 330, 825)], 58, 10), last=2)
    part('AXIS01__case', 'Chassis', turned([(0, -178), (90, -170), (166, -96), (188, 0), (166, 84), (92, 150), (70, 230), (0, 230)], (0, 465, c.REAR_AXLE), (0, 0, 1), 18), last=2)
    part('Box54__hitch', 'Steel', box(-110, 110, 640, 770, -3056, -3040), rod([(0, 706, -3050), (0, 706, -3110)], 34, 10), rod([(0, 742, -3110), (0, 762, -3170), (0, 706, -3200), (0, 654, -3160), (0, 668, -3114)], 17, 7), last=1)

    # ================= the bed: floor, seven boards high, irons, light posts at its front corners. Steel feet carry it above the frame
    z0, z1 = c.BED
    X, FLOOR, TOP, n = c.WIDE, c.FLOOR, c.TOP, c.ROWS
    long_ = lod(2, 2, 1, 1)
    high = TOP - FLOOR - 4
    part('Box06__floor', 'Wood', sheet([[(x, FLOOR - 13, z) for x in np.linspace(-X + 30, X - 30, lod(8, 5, 3, 2))] for z in np.linspace(z0 + 30, z1 - 30, lod(10, 6, 4, 2))], 26))
    part('Box06__edge', 'Wood', *[beam((s * (X - 22), FLOOR - 44, z0 + 2), (s * (X - 22), FLOOR - 44, z1), 40, 82, long_) for s in both],
         *[beam((-X + 42, FLOOR - 44, z), (X - 42, FLOOR - 44, z), 36, 82) for z in (z1 - 18, z0 + 20)])
    m = lod(n, 1, 1, 1)

    def planks(p, q):
        """The boards above each other, from p to q (x, z)."""
        return [beam((p[0], FLOOR + 4 + high * (i + 0.5) / m, p[1]), (q[0], FLOOR + 4 + high * (i + 0.5) / m, q[1]), 30 if m > 1 else 28, high / m - (7 if m > 1 else 0), long_) for i in range(m)]

    def joints(p, q):
        """What keeps the daylight out between them."""
        u = (a(q, float) - p) / np.linalg.norm(a(q, float) - p) * 14
        return [beam((p[0] + u[0], FLOOR + 4 + high * i / n, p[1] + u[1]), (q[0] - u[0], FLOOR + 4 + high * i / n, q[1] - u[1]), 8, 11) for i in range(1, n)]
    sides_ = [((s * (X - 15), z0 + 4), (s * (X - 15), z1 - 62)) for s in both]
    front = ((-X + 62, z1 - 15), (X - 62, z1 - 15))
    back = ((-X + 32, z0 + 15), (X - 32, z0 + 15))
    part('Box06__sides', 'Wood', *[x for p, q in sides_ for x in planks(p, q)])
    part('Box06__front', 'Wood', *planks(*front))
    part('Mesh01__boards', 'Wood', *planks(*back))
    part('Box06__joints', 'Wood', *[x for p, q in sides_ for x in joints(p, q)], *joints(*front), last=0)
    part('Mesh01__joints', 'Wood', *joints(*back), last=0)
    part('Box06__posts', 'Post', *[sbox(s, X - 60, X + 6, FLOOR - 92, TOP + 26, z1 - 62, z1 + 4) for s in both])
    part('Box06__irons', 'Steel', *[strip([(s * (X + d), y, z) for y, d in ((FLOOR - 84, 5), (FLOOR - 40, 17), (FLOOR + 6, 15), (FLOOR + 34, 5), (FLOOR + 400, 5), (TOP - 8, 5))], 54, 9, up=(0, 0, 1)) for s in both for z in c.POSTS], last=2)
    part('Box06__barrels', 'Steel', *[rod([(s * (X + 16), FLOOR - 16, z - 46), (s * (X + 16), FLOOR - 16, z + 46)], 14, 8) for s in both for z in c.POSTS], last=0)
    part('Box06__ribs', 'Steel', *[strip([(s * (X - 34), y, z) for y in (FLOOR + 6, TOP - 6)], 48, 9, up=(0, 0, 1)) for s in both for z in c.POSTS], last=1)
    part('Box06__bolts', 'Steel', *[bolt((s * (X + 9), FLOOR + 4 + high * (i + 0.5) / n, z), (s, 0, 0)) for s in both for z in c.POSTS for i in range(n)], last=0)
    part('Box06__levers', 'Steel', *[x for s in both for y in (FLOOR + 320, TOP - 190) for x in (
        rod([(s * (X + 4), y, z0 + 44), (s * (X + 26), y + 3, z0 + 16), (s * (X + 30), y + 14, z0 + 40), (s * (X + 26), y + 44, z0 + 166)], 9, 6),
        turned([(24, 0), (24, 12), (10, 18), (0, 18)], (s * X, y, z0 + 58), (s, 0, 0), 8))], last=1)
    part('Box06__frontirons', 'Steel', *[box(x - 26, x + 26, FLOOR - 80, TOP - 8, z1, z1 + 8) for x in (-420, 420)], last=2)
    part('Mesh01__irons', 'Steel', *[box(x - 27, x + 27, FLOOR - 74, TOP - 10, z0 - 8, z0) for x in (-960, 0, 960)], *[rod([(x - 46, FLOOR - 16, z0 - 16), (x + 46, FLOOR - 16, z0 - 16)], 14, 8) for x in (-960, 0, 960)][:lod(3, 0, 0, 0)], last=2)
    part('Mesh01__ribs', 'Steel', *[box(x - 24, x + 24, FLOOR + 6, TOP - 6, z0 + 30, z0 + 38) for x in (-960, 0, 960)], last=1)
    part('Mesh01__step', 'Steel', rod([(-640, FLOOR - 50, z0 + 30), (-640, FLOOR - 190, z0 - 10), (-900, FLOOR - 190, z0 - 10), (-900, FLOOR - 50, z0 + 30)], 11, 6), last=1)
    part('Box24__bearers', 'Wood', *[beam((s * 430, 957, za), (s * 430, 957, zb), 70, 114, 1) for s, za, zb in ((1, z0 + 40, z1 - 20), (-1, z0 + 40, -800), (-1, 212, z1 - 20))], last=2)
    part('Box24__clamps', 'Chassis', *[sbox(s, 396, 470, 770, 902, z - 30, z + 30) for s in both for z in (330, -900, -2260, -2900)], *[sbox(s, 440, 474, 650, 800, z - 24, z + 24) for s in both for z in (330, -900, -2260, -2900)], last=0)
    part('Box25__cross', 'Wood', *[beam((-X + 30, 1060, z), (X - 30, 1060, z), 80, 92, 1) for z in (330, 20, -600, -900, -2310, -2660, -3020)], last=2)
    part('Box25__straps', 'Steel', *[rod([(s * 470, 800, z), (s * 1040, 1014, z)], 14, 6) for s in both for z in ((-900, -2310, -2660) if s < 0 else (20, -900, -2310, -2660))], last=0)

    # ---- a steel chest on the left, the fuel tank on the right, the spare wheel's carrier
    za, zb, y0, y1, xa, xb = -690, -190, 500, 764, -1040, -560
    part('Box07__box', 'Paint', 'box(%s,%s,%s,at=%s)' % (f(zb - za), f(xb - xa), f(y1 - y0), pt(((xa + xb) / 2, (y0 + y1) / 2, (za + zb) / 2))) + (' | bevel(all,10)' if L == 0 else ''))
    part('Box07__lid', 'Paint', box(xa - 6, xa, y0 + 20, y1 - 20, za + 20, zb - 20), last=1)
    part('Box07__latches', 'Steel', *[box(xa - 18, xa - 4, y1 - 74, y1 - 26, z - 18, z + 18) for z in (za + 120, zb - 120)], last=0)
    part('Box07__hangers', 'Chassis', *[strip([(xa + 30, y0 - 6, z), (-540, y0 - 6, z), (-446, 680, z)], 44, 8, up=(0, 0, 1)) for z in (za + 90, zb - 90)], last=1)
    tank = lambda w, h, r, z, deep: 'extrude2d(rect2d(%s,%s,r=%d,segs=%d),0,%d) | rot(90,0,90) | move%s' % (f(w), f(h), r, lod(4, 2, 1, 1), deep, pt((800, 660, z)))      # noqa: E731
    part('Box53__tank', 'Paint', tank(440, 400, 70, -420, 760))
    part('Box53__straps', 'Steel', *[tank(450, 410, 74, z, 40) for z in (-290, 170)], last=1)
    part('Box53__filler', 'Steel', turned([(40, -20), (40, 34), (50, 34), (50, 56), (40, 62), (0, 64)], (980, 800, 240), (0.66, 0.75, 0), 12), last=1)
    part('Box53__hangers', 'Chassis', *[strip([(1010, 452, z), (560, 452, z), (446, 680, z)], 46, 8, up=(0, 0, 1)) for z in (-270, 190)], last=1)
    x, y, z = c.SPARE
    part('Box54__carrier', 'Chassis', *[rod([(-300, 786, z + d), (-1060, 786, z + d)], 14, 6) for d in (-150, 150)], rod([(x, 780, z), (x, 1016, z)], 18, 8), last=1)

    # ================= inside the cab: lining with the same openings, floor, firewall, dashboard
    N = c.skin(572, 1552, lod(12, 9, 8, 6), lod(11, 8, 7, 5))
    part('Object01__lining', 'Inside', sheet(c.pushed(N, lod(-28, -30, -42, -42)), lod(8, 12, 16, 20)) + doors + ' | cut(%s)' % '_post', last=2)
    part('Object01__back', 'Inside', 'yz([%s],571,577)' % ','.join('(%s,%s)' % (f(-p[0] * 0.965), f(p[1] - 26 * (p[1] > 2000))) for p in end[::lod(3, 5, 7, 10)]) + ' | cut(%s)' % cutter_end(outline(c.BACKLIGHT, 2), 400, 660), last=2)
    part('Object01__kick', 'Inside', *[sheet([[(s * (c.side_x(z, y) - 34), y, z) for y in np.linspace(812, np.interp(z, (1534, 1620, 1800), (1560, 1430, 1390)), lod(4, 3, 2, 2))]
                                              for z in np.linspace(1534, 1800, lod(4, 3, 2, 2))], 5) for s in both], last=2)
    part('Object01__floor', 'Floor', sheet([[(x * w, y, z) for x in lod((-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 1), (-1, 1))] for z, y, w in ((572, 842, 806), (1240, 842, 804), (1540, 842, 736), (1640, 900, 660), (1796, 1052, 580))], 6))
    part('Object01__firewall', 'Black', sheet([[(x * w, y, 1796) for x in (-1, 0, 1)] for y, w in ((1030, 584), (1300, 570), (1400, 540), (1500, 250))], 6), last=2)
    part('Object01__fuses', 'Black', box(120, 330, 1330, 1430, 1750, 1794), last=0)
    part('Box08__tunnel', 'Inside', 'loft([(0,rect2d(250,330,r=60,segs=2)),(330,rect2d(270,430,r=70,segs=2)),(690,rect2d(330,620,r=80,segs=2))]) | rot(0,90,0) | move%s' % pt((0, U + 700, 1100)) if L < 1 else box(-140, 140, U + 700, U + 940, 1100, 1790), last=2)
    part('Box08__plate', 'Steel', inside(box(-86, 86, 862, 872, 1330, 1470)), last=0)

    def dash(x, y, z):
        return (x, y, z + 40 * (1 - (x / 690) ** 2) if z > 1450 else z)
    D = [[dash(x, y, z) for x in np.linspace(-w, w, lod(9, 5, 3, 3))] for y, z, w in lod(((1634, 1488, 690), (1624, 1424, 716), (1600, 1398, 720), (1430, 1398, 744), (1414, 1420, 740)), *[((1634, 1488, 690), (1622, 1420, 716), (1606, 1396, 720), (1430, 1404, 744))] * 2, ((1634, 1488, 690), (1430, 1404, 744)))]
    part('palubka__panel', 'Inside', sheet(D, 5), last=2)
    part('palubka__cluster', 'Dial', *[inside(turned([(0, 10), (r - 5, 10), (r - 4, 15), (r, 15), (r + 1, -4)], (x, y, 1584), (0, 0, -1), 16)) for x, y, r in ((-472, 1388, 54), (-300, 1388, 54), (-386, 1330, 26))], last=0)
    part('palubka__knobs', 'Black', *[inside(turned([(4, -4), (4, 20), (12, 22), (11, 32), (0, 34)], (x, y, 1584), (0, 0, -1), 6, exactly=6)) for x, y in ((-180, 1420), (-180, 1350), (-120, 1420), (-120, 1350), (-60, 1385), (60, 1385))], last=0)
    part('palubka__glovebox', 'Inside', inside(box(210, 560, 1316, 1448, 1570, 1582)), last=1)
    part('palubka__lock', 'Chrome', inside(turned([(14, 0), (14, 8), (0, 10)], (385, 1430, 1570), (0, 0, -1), 8)), last=0)
    part('palubka__grab', 'Black', inside(rod([(620, 1450, 1586), (620, 1450, 1540), (620, 1330, 1540), (620, 1330, 1588)], 9, 6)), last=0)
    part('palubka__column', 'Black', inside(rod([(-391, 1396, 1466), (-391, 1230, 1830), (-391, 1130, 1980)], 24, 10)), last=1)
    part('palubka__bracket', 'Black', inside(box(-450, -332, 1296, 1318, 1590, 1680)), last=0)
    part('sajtr__lever', 'Steel', inside(rod([(-10, 860, 1400), (-14, 1000, 1396), (-70, 1130, 1370), (-88, 1206, 1352)], 9, 7)), inside(rod([(66, 850, 1360), (70, 1000, 1330), (74, 1090, 1300)], 11, 7)), last=1)
    part('sajtr__knob', 'Black', inside('sphere(25,segs=%d,rings=%d) | move%s' % (seg(12), 7, pt((-89, 1218, 1349)))), inside(rod([(74, 1080, 1303), (77, 1160, 1277)], 15, 8)), last=1)
    part('sajtr__boot', 'Rubber', inside(turned([(62, -6), (56, 6), (44, 12), (42, 22), (28, 28), (14, 56), (0, 58)], (-8, 866, 1400), (0, 1, 0), 12)), last=0)
    for name, x in (('pedals', -507), ('pedals04', -326), ('pedals03', -230)):
        part(name + '__arm', 'Black', inside(rod([(x, 840, 1880), (x, 790, 1800), (x, 850, 1716)], 10, 6)), inside('box(16,72,84,at=(0,0,0)) | bevel(all,3) | rot(0,-38,0) | move%s' % pt((x, 862, 1706)) if L == 0 else box(x - 36, x + 36, 826, 896, 1692, 1716)), last=1)

    # ---- one seat across the cab: brown cushions with pipes, on a wooden box
    def pad(prof, x0, x1, pipes):
        """A cushion: the outline (z, y) drawn out from x0 to x1, with pipes sewn in at the near level."""
        if L > 1:
            return 'side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in prof), f(-x1), f(-x0))
        n = pipes * 4 + 1 if L == 0 else 5
        P = a(prof, float)
        mid = P.mean(0)
        rows = []
        for u in np.linspace(0, 1, n):
            r = 1 - 0.024 * abs(np.cos(u * pipes * np.pi)) ** 3 if L == 0 else 1.0
            q = mid + (P - mid) * r * (1 - 0.16 * abs(2 * u - 1) ** 14)
            rows.append([(x0 + (x1 - x0) * u, y, z) for z, y in q])
        return 'sheet([%s],t=1,closed=true)' % ','.join(pts(r) for r in rows)
    cushion = [(772, 940), (770, 1006), (800, 1026), (960, 1024), (1150, 1034), (1212, 1024), (1232, 990), (1228, 940), (1000, 934)]
    rest = [(792, 1000), (870, 1000), (886, 1040), (872, 1200), (852, 1400), (840, 1510), (815, 1526), (788, 1516), (780, 1300)]
    if L > 1:
        cushion, rest = cushion[::2], rest[::2]
    for name, prof in (('Mesh02__cushion', cushion), ('Line02__back', rest)):
        prof = prof[::-1]
        for i, (x0, x1) in enumerate(((-774, 0), (4, 774)) if L < 2 else ((-774, 774),)):
            part(name + 'ab'[i], 'Seat', inside(pad(prof, x0, x1, 4)), *[inside('side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in a(prof).mean(0) + (a(prof) - a(prof).mean(0)) * 0.77), f(-x - 1), f(-x + 1))) for x in ((x0 + 6, x1 - 6) if L < 2 else ())], last=2 if i or L > 1 else 3)
    part('Object02__box', 'Inside', inside(box(-760, 760, 714, 938, 780, 1196)), last=2)

    # ================= about their own frames: the wheels (outside to the left) and the steering wheel
    o_ = (-1, 0, 0)
    half = [(258, 68), (272, 79), (302, 92), (350, 99), (400, 97), (432, 90), (444, 78), (450, 62), (450, 26)]
    prof = half + [(r, -w) for r, w in half[::-1]]
    if L:
        small = lod(0, [(258, 70), (300, 92), (398, 96), (452, 82), (464, 60)], [(258, 70), (350, 98), (464, 66)], [(258, 80), (464, 70)])
        prof = small + [(r, -w) for r, w in small[::-1]]
    around = lod(30, 20, 13, 10)

    def tyre_at(off, prof=prof):
        return turned([(r, w + off) for r, w in prof + prof[:1]], (0, 0, 0), o_, exactly=around)

    def rim_at(off, out):
        """The pressed wheel: flange and well."""
        flange = [(262, 74), (280, 82), (283, 76), (272, 66), (256, 58), (250, 30), (250, -30), (256, -58), (272, -66), (283, -76), (280, -82), (262, -74), (244, -30), (244, 30), (262, 74)]
        if L or out:                                                        # (the inner one is hardly seen)
            flange = [(262, 74), (283, 78), (254, 40), (254, -40), (283, -78), (262, -74), (244, -36), (244, 36), (262, 74)]
        return turned([(r, w + off) for r, w in flange], (0, 0, 0), o_, exactly=around)

    def disc_at(off, dish, holes=True):
        """dish > 0: the disc bulges out (front), < 0: in (the outer wheel of the rear axle). Six openings for the hand, cut in its slope."""
        P = [(250, 0.0), (240, 0.06), (222, 0.30), (190, 0.78), (168, 0.95), (154, 1.0), (0, 1.0)]
        if L > 1 or not holes:
            P = [(250 if L < 2 else 266, 0.0), (190, 0.78), (154, 1.0), (0, 1.0)]      # far off there is no rim: the disc reaches into the tyre
        if L > 2:
            P = P[:1] + P[2:]
        base = 14 * np.sign(dish)
        face_ = [(r, off + base + dish * d) for r, d in P]
        e = turned(face_[::-1] + [(r, w - 8) for r, w in face_], (0, 0, 0), o_, exactly=lod(24, 16, 13, 10))
        if L == 0 and holes:
            hole = '[%s]' % ','.join('(%s,%s)' % (f(x * 46), f(206 + y * 22)) for x, y in ((-1, 0.2), (-0.72, -0.75), (0, -1), (0.72, -0.75), (1, 0.2), (0.7, 0.85), (0, 1), (-0.7, 0.85)))
            e += ' | cut(union([%s]))' % ','.join('side(%s,-260,260) | rot(0,%d,0)' % (hole, 60 * k + 30) for k in range(6))
        return e

    def nuts(w, r, n, h=26):
        return [turned([(0, h), (13, h - 3), (17, -2)], (-w, r * np.cos(t), r * np.sin(t)), o_, 6, exactly=6) for t in np.radians(np.arange(n) * 360 / n + 180 / n)]

    part('FWHEEL__tire', 'Rubber', tyre_at(0))
    part('FWHEEL__rim', 'Paint', rim_at(0, 0), last=1)
    part('FWHEEL__disc', 'Paint', disc_at(0, 74))
    part('FWHEEL__hub', 'Paint', turned([(92, 84), (88, 104), (70, 112), (62, 128), (58, 150), (40, 158), (0, 160)], (0, 0, 0), o_, 14), last=1)
    part('FWHEEL__nuts', 'Steel', *nuts(88, 124, 8), last=0)
    part('DRUM__drum', 'Chassis', turned([(0, -30), (205, -30), (212, -40), (212, -100), (224, -104), (224, -114), (0, -114)], (0, 0, 0), o_, 14), last=1)
    for i, off in ((0, 135), (1, -135)):
        part('RWHEEL__tire' + 'oi'[i], 'Rubber', tyre_at(off, prof if not i or L else half[::2] + [(r, -w) for r, w in half[::-2]]))
        part('RWHEEL__rim' + 'oi'[i], 'Paint', rim_at(off, i), last=1)
    part('RWHEEL__disco', 'Paint', disc_at(135, -100))
    part('RWHEEL__disci', 'Paint', disc_at(-135, 100, False), last=1)
    part('RWHEEL__hub', 'Paint', turned([(98, 18), (94, 56), (80, 66), (76, 122), (62, 134), (0, 136)], (0, 0, 0), o_, 14), last=2)
    part('RWHEEL__nuts', 'Steel', *nuts(20, 124, 8), *[bolt((-132, 50 * np.cos(t), 50 * np.sin(t)), o_, 8, 9) for t in np.radians(np.arange(8) * 45)], last=0)
    part('RWHEEL__drum', 'Chassis', turned([(0, -130), (208, -130), (214, -142), (214, -232), (226, -236), (226, -248), (0, -248)], (0, 0, 0), o_, 14), last=1)
    u = np.linspace(0, 2 * np.pi, lod(32, 20, 12, 8), endpoint=False)
    part('SWHEEL__rim', 'Black', 'sweep(circle2d(13,segs=%d),%s,closed=true)' % (lod(8, 5, 4, 3), pts([(200 * np.sin(t), 200 * np.cos(t), 0) for t in u])))
    part('SWHEEL__spokes', 'Black', *[rod([(r * np.sin(t), r * np.cos(t), z) for r, z in ((26, 34), (80, 28), (150, 8), (198, 0))], 10, 6) for t in np.radians((0, 120, 240))], last=2)
    part('SWHEEL__hub', 'Black', turned([(0, -18), (20, -17), (24, -12), (40, -8), (46, 6), (46, 44), (30, 62), (0, 62)][::-1], (0, 0, 0), (0, 0, 1), 16), last=2)
