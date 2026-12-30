"""The list of parts of the Bedford OYD (tools/bedford_source.py has the curves and explains the axes; the helpers are citroen_source.py's).

At most 50,000 vertices for the nearest level (docs/Vehicle_Pipeline.md), so small things that repeat are cheap: bolts of six sides with round shading, a rope whose strands
are painted, and pressed ribs, rivets and joints that are left to the texture and its normal map.
"""
import numpy as np

both = (1, -1)


def parts(c, L, let, part):
    box, rod, strip, turned, sheet, cutter, cutter_end, outline, on_side, f, pt, pts, seg = (
        c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.outline, c.on_side, c.f, c.pt, c.pts, c.seg)
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731
    z0, z1 = c.BED
    X, FLOOR, TOP = c.WIDE, c.FLOOR, c.TOP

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

    def side(P, x0, x1):
        """An outline (z, y) drawn out across the lorry."""
        return 'side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in P), f(-x1), f(-x0))

    # ================= cab and bonnet: one skin, its openings and what fills them
    nq = lod(19, 10, 8, 6)
    G = c.skin(862, c.JOINT + 1, lod(25, 12, 10, 8), nq)
    H = c.skin(c.JOINT - 1, c.FRONT_Z, lod(11, 5, 3, 3), nq)
    for s, n in ((1, 'R'), (-1, 'L')):
        let('_door' + n, cutter(outline(c.DOOR, 3), *sorted((s * 450, s * 1000))))
        q = outline(c.SCREEN)
        let('_screen' + n, cutter_end([(s * x, y) for x, y in q][::s], 1600, 2020))
    let('_back', cutter_end(outline(c.BACKLIGHT), 800, 960))
    doors, screens = ' | cut(_doorR) | cut(_doorL)', ' | cut(_screenR) | cut(_screenL)'
    part('Mesh01__skin', 'Paint', shell(G, lod(10, 8, 8, 28)) + doors + screens)
    part('Mesh01__bonnet', 'Paint', shell(H, 5))
    e = c.section(862, 60)
    end = [(x, y, 862) for x, y in np.vstack((e[:, :2], (e[:, :2] * (-1, 1))[::-1]))]
    part('Mesh01__rearwall', 'Paint', 'yz([%s],862,868)' % ','.join('(%s,%s)' % (f(-p[0]), f(p[1])) for p in end[::lod(4, 5, 7, 10)]) + ' | cut(_back)')
    part('Mesh01__sill', 'Chassis', *[sheet([[(s * x, y, z) for z in np.linspace(868, 1800, lod(5, 3, 2, 2))] for x, y in ((770, 634), (690, 628), (690, 560))], 5) for s in both], last=2)

    let('_thick', shell(G, lod(30, 28, 26, 24)))
    let('_lip', sheet(c.pushed(c.skin(862, c.JOINT + 1, 13, 9), -18), 3))
    let('_inner', sheet(c.pushed(c.skin(886, 1838, lod(13, 8, 5, 4), lod(11, 7, 5, 4)), -34), 5))
    lips = []
    for s, name, pane in ((1, 'DOOR01', 'SKLOR00'), (-1, 'DOOR00', 'SKLOR01')):
        lo, hi = (450, 1000) if s > 0 else (-1000, -450)
        part(name + '__panel', 'Paint', '_thick | intersect(%s) | cut(%s)' % (cutter(outline(c.DOOR), lo, hi), cutter(outline(c.WINDOW), lo - 50, hi + 50)))
        part(name + '__card', 'Inside', '_inner | intersect(%s) | cut(%s)' % (cutter(outline(c.DOOR, 6), lo, hi), cutter(outline(c.WINDOW, 2), lo - 50, hi + 50)), last=2)
        lips.append('_lip | intersect(%s) | cut(%s)' % (cutter(outline(c.DOOR, 15), lo, hi), cutter(outline(c.DOOR, -9), lo - 50, hi + 50)))
        if L == 0:                                                          # the panes are the same at every distance
            part(pane + '__pane', 'Glass', sheet(c.pushed(c.skin(1040, 1760, 9, 8), -20), 3) + ' | intersect(%s)' % cutter(outline(c.WINDOW, 6), lo, hi))
        part(name + '__frame', 'Paint', loop(on_side(outline(c.WINDOW, 7), 1, s), 7, 4), last=1)
        # the bead at the waist; the post between the quarter light and the window that goes down
        part(name + '__bead', 'Paint', rod(on_side([(z, 1404) for z in np.linspace(1012, 1818, lod(6, 4, 3, 2))], 1, s), 9, 5), last=1)
        part(name + '__post', 'Paint', strip([a(on_side([(1566, y)], -16, s)[0]) for y in (1486, 1700, 1906)], 22, 24, up=(0, 0, 1)), last=2)
        # outside: the handle, two hinges with their pins
        zh, yh = 1078, 1366
        x = c.side_x(zh, yh)
        part(name + '__handle', 'Steel', rod([(s * (x - 6), yh, zh), (s * (x + 38), yh, zh)], 9, 7),
             rod([(s * (x + 36), yh, zh - 14), (s * (x + 40), yh + 2, zh + 28), (s * (x + 38), yh - 3, zh + 76), (s * (x + 30), yh - 12, zh + 108)], 8, 7), last=0)
        if L == 1:
            part(name + '__handle', 'Steel', strip([(s * (x - 6), yh, zh), (s * (x + 38), yh, zh + 6), (s * (x + 30), yh - 12, zh + 108)], 16, 14))
        part(name + '__boss', 'Steel', turned([(19, -4), (19, 4), (11, 9), (0, 9)], (s * x, yh, zh), (s, 0, 0), 8), last=0)
        part(name + '__hinges', 'Paint', *[rod([(s * (c.side_x(1838, y) + 13), y - 44, 1838), (s * (c.side_x(1838, y) + 13), y + 44, 1838)], 13, 7) for y in (1090, 1340)], last=1)
        part(name + '__leaves', 'Paint', *[sbox(s, c.side_x(1800, y) - 2, c.side_x(1800, y) + 9, y - 34, y + 34, 1762, 1836) for y in (1090, 1340)], last=0)
        # inside: handle, window crank
        zi, zc = 1110, 1420
        xi, xc = c.side_x(zi, 1300) - 38, c.side_x(zc, 1280) - 38
        part(name + '__inside', 'Chrome', turned([(16, 0), (16, 8), (9, 20), (0, 20)], (s * xi, 1300, zi), (-s, 0, 0), 7),
             rod([(s * (xi - 16), 1300, zi), (s * (xi - 24), 1296, zi + 50), (s * (xi - 22), 1286, zi + 96)], 7, 5),
             turned([(22, 0), (22, 8), (0, 14)], (s * xc, 1280, zc), (-s, 0, 0), 8),
             rod([(s * (xc - 10), 1280, zc), (s * (xc - 16), 1205, zc + 34), (s * (xc - 48), 1203, zc + 34)], 7, 5), last=0)
    part('Mesh02__lip', 'Black', *lips, last=0)

    # ---- the gutter round the doors' tops, the bead at the waist, the bonnet's hinge, the strip along the roof
    rail = [(972, 1640), (974, 1960), (1010, 2024), (1120, 2042), (1480, 2042), (1590, 2006), (1700, 1896), (1796, 1610)]
    q = c.spline([(z, y, 0) for z, y in rail], lod(16, 10, 6, 4))[:, :2]
    part('Mesh01__gutter', 'Paint', *[rod(on_side(q, 3, s), 8, 4) for s in both], last=1)
    part('Mesh01__bead', 'Paint', *[rod(on_side([(z, 1404) for z in (872, 930, 988)], 1, s), 9, 5) for s in both], last=1)
    top = lambda z: float(c.section(z)[-1, 1])                              # noqa: E731
    ahead = lambda z: float(c.section(z)[-1, 2])                            # noqa: E731
    part('Mesh01__hinge', 'Steel', rod([(0, top(z) + 1, ahead(z)) for z in (1955, 2160, 2420, 2668)], 8, 6), last=1)
    ribs = [z for z in np.linspace(872, 1712, lod(12, 7, 4, 3))]
    part('Mesh01__roofstrip', 'Paint', band([(0, top(z) + 5, ahead(z)) for z in ribs], 34, 12, (0, 1, 0)), last=1)
    ring = c.section(c.JOINT, lod(18, 11, 8, 6))
    ring = np.vstack((ring, (ring * (-1, 1, 1))[-2::-1]))
    part('Mesh01__cowlbead', 'Paint', rod(ring[2:-2], 6, 4), last=0)

    # ---- three groups of slots in the bonnet's sides, a pressed lip over each; the catches with their springs
    if L == 0:
        lips = []
        for s in both:
            for za, zb, y in c.SLOTS:
                lips.append(band([a(on_side([(z, y + 10 + (za - z) * 0.17)], d, s)[0]) for z, d in ((za, -4), (za + 14, 6), (zb - 14, 6), (zb, -4))], 11, 8, (s, 0.35, 0)))
        part('Mesh01__louvres', 'Paint', *lips)
        for s in both:
            for z, y in ((2676, 1090), (1986, 1226)):
                part('Mesh01__catch%s%d' % ('LxR'[s + 1], z), 'Steel', rod([(s * (c.side_x(z, y) + d), y + v, z) for v, d in ((62, 2), (54, 15), (-50, 15), (-64, 3))], 8, 6),
                     turned([(16, 0), (16, 9), (0, 12)], (s * c.side_x(z, y + 62), y + 62, z), (s, 0, 0), 6))

    # ---- the windscreen: rubber, panes, two wipers from above
    for s, k, pane in ((1, 'R', 'Line01'), (-1, 'L', 'Mesh06')):
        n = c.tip(s)
        P = [c.on_screen(s * x, y, -5) for x, y in outline(c.SCREEN, 9)]
        part('Mesh01__screenframe' + k, 'Black', band(P, 17, 22, n, True), last=2)
        if L == 0:
            R = [[c.on_screen(s * x, y, -10) for x in np.linspace(10, 730, 5)] for y in (1545, 1700, 1970)]
            part(pane + '__pane', 'Glass', sheet(R, 3) + ' | intersect(%s)' % cutter_end([(s * x, y) for x, y in outline(c.SCREEN, 5)][::s], 1600, 2020))
        o, m, b0, b1 = c.on_screen(s * 330, 1968, 4), c.on_screen(s * 290, 1880, 16), c.on_screen(s * 400, 1905, 9), c.on_screen(s * 170, 1700, 7)
        part('Mesh01__wiper' + k, 'Black', turned([(13, -8), (13, 14), (0, 20)], o, n, 7), rod([o + n * 10, m, (b0 + b1) / 2 + n * 9], 5, 5), band([b0, (b0 + b1) / 2, b1], 6, 13, n), last=0)
    if L == 0:
        part('Mesh05__pane', 'Glass', box(-330, 330, 1640, 1880, 863, 866) + ' | intersect(%s)' % cutter_end(outline(c.BACKLIGHT, 5), 800, 960))
    part('Mesh01__backrim', 'Black', band([(x, y, 859) for x, y in outline(c.BACKLIGHT, 7)], 18, 9, (0, 0, -1), True), last=1)

    # ================= the front plate: sheet with a folded edge, the grille's mesh, two lamps, plates, filler cap
    F = c.FRONT_Z
    e = c.section(F, lod(17, 11, 8, 6))
    face = np.vstack((e[:, :2], (e[:, :2] * (-1, 1))[-2::-1]))
    let('_grille', cutter_end(outline(c.GRILLE), F - 60, F + 60))
    part('Rectangle06__plate', 'Paint', cutter_end([(x, y) for x, y in face], F - 2, F + 4) + ' | cut(_grille)')
    part('Rectangle06__edge', 'Paint', rod([(x * 0.995, y - 1, F + 1) for x, y in face], 10, 5), last=0)
    part('Rectangle06__mesh', 'Black', 'yz([(-384,794),(384,794),(384,1284),(-384,1284)],%s,%s)' % (f(F - 22), f(F - 16)), last=2)
    if L > 2:
        part('Rectangle06__mesh', 'Black', 'yz([(-376,804),(376,804),(376,1262),(-376,1262)],%s,%s)' % (f(F - 1), f(F + 1)))
    part('Rectangle06__rim', 'Paint', band([(x, y, F + 5) for x, y in outline(c.GRILLE, 6)], 20, 8, (0, 0, 1), True), last=1)
    part('Rectangle06__bolts', 'Steel', *[bolt((x, y, F + 4), (0, 0, 1), 8, 6) for x, y in c.FRONT_BOLTS], last=0)
    for s, k in ((1, 'R'), (-1, 'L')):
        at = (s * c.LAMP[0], c.LAMP[1], F)
        part('Rectangle06__ring' + k, 'Paint', turned([(134, 0), (134, 7), (118, 9), (108, 5), (104, 0), (134, 0)], at, (0, 0, 1), 18), last=1)
        part('Rectangle06__case' + k, 'Paint', turned([(103, -6), (103, 34), (108, 42), (108, 56), (100, 62), (94, 58), (94, 46), (0, 46)], at, (0, 0, 1), 18), last=2)
        part('Rectangle06__mask' + k, 'Black', turned([(93, 46), (90, 60), (72, 70), (0, 75)], at, (0, 0, 1), 16), last=2)
        # the mask's slit under a small hood
        part('Rectangle06__slit' + k, 'Lens', box(at[0] - 44, at[0] + 44, at[1] - 7, at[1] + 7, F + 70, F + 77), last=1)
        part('Rectangle06__hood' + k, 'Black', sheet([[(at[0] - x, at[1] + 11, F + 64), (at[0] - x, at[1] + 13 - abs(x) * 0.05, F + 112)] for x in (-54, -30, 0, 30, 54)], 4), last=0)
    part('Mesh01__cap', 'Black', turned([(30, -8), (30, 12), (44, 14), (47, 24), (42, 34), (18, 38), (0, 38)], (0, top(2690) - 2, 2690), (0, 1, 0.1), 14), last=2)

    # ================= bumper: a channel; the guard's tube on two arms; bridge plate, tow hooks
    y0, y1, zf = 642, 749, 2806
    part('Box07__blade', 'Paint', sheet([[(x, y, z) for x in (-962, 0, 962)] for y, z in ((y0 + 2, zf - 56), (y0, zf - 6), (y0 + 5, zf), (y1 - 5, zf), (y1, zf - 6), (y1 - 2, zf - 56))[::lod(1, 1, 5, 5)]], 6)
         if L < 2 else box(-962, 962, y0, y1, zf - 44, zf))
    part('Box07__bolts', 'Steel', *[bolt((s * x, y, zf), (0, 0, 1), 13, 10) for s in both for x, y in ((430, 672), (430, 718), (860, 696))], last=0)
    guard = [(-478, 1135, 2964), (478, 1135, 2964)]
    part('Box07__tube', 'Paint', rod(guard, 25, 12))
    for s, k in ((1, 'R'), (-1, 'L')):
        part('Box07__bore' + k, 'Black', turned([(0, 0.8), (19, 0.8), (19, -3), (0, -3)], (s * 478, 1135, 2964), (s, 0, 0), 10), last=0)
        part('Box07__arm' + k, 'Paint', 'extrude2d([%s],%s,%s) | rot(90,0,0)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in ((2728, 1010), (2742, 1016), (2938, 1124), (2968, 1116), (2972, 1088), (2832, 770), (2800, 752), (2742, 752), (2728, 760))[::lod(1, 1, 2, 2)]),
             f(-s * 446 - 5), f(-s * 446 + 5)) if L < 3 else beam((s * 446, 770, 2790), (s * 446, 1110, 2950), 12, 90))
        part('Box07__flange' + k, 'Paint', sbox(s, 440, 520, 756, 1012, F + 4, F + 14), last=1)
        part('Box07__studs' + k, 'Steel', *[bolt((s * 486, y, F + 14), (0, 0, 1), 11, 10) for y in (790, 880, 975)], last=0)
        part('Box07__hook' + k, 'Chassis', rod([(s * 520, 664, 2800), (s * 520, 662, 2862), (s * 520, 634, 2888), (s * 520, 602, 2872), (s * 520, 598, 2842)], 13, 7), last=1)
    part('Box07__bridge', 'Plate', turned([(0, 7), (112, 7), (114, 3), (114, 0)], (c.DISC[0], c.DISC[1], F + 20), (0, 0, 1), 20), last=2)
    part('Box07__starter', 'Black', turned([(0, 2), (24, 2), (28, 12), (38, 12), (40, 0)], (0, 696, zf), (0, 0, 1), 10), last=0)

    # ================= wings: skin, bead, the apron inside, a small lamp on top
    nu, nv = lod(20, 12, 8, 6), lod(9, 6, 5, 4)
    for s, k, fr, lamp in ((1, 'R', 'Mesh10', 'Mesh07'), (-1, 'L', 'Mesh03', 'Mesh08')):
        t = a((s, 1, 1))
        W = c.wing(nu, nv)
        part(fr + '__wing', 'Paint', shell(W * t, 4))
        part(fr + '__bead', 'Paint', rod(W[:, 0] * t, 7, 4), last=1)
        q = c.wing(lod(14, 10, 8, 6), 5)[:, -1]
        q = q[q[:, 1] > 800]
        part(fr + '__apron', 'Chassis', sheet([[(s * p[0], p[1] - 3, p[2]) for p in q], [(s * 640, min(p[1] - 60, 900), p[2]) for p in q], [(s * 440, 700, p[2]) for p in q]], 4), last=2)
        # a flat stay from the wing's front end to the bumper
        part(fr + '__stay', 'Chassis', strip([(s * 700, 700, 2752), (s * 900, 712, 2740)], 40, 8), last=1)
        at = a((s * 868, 1130, 2236))
        part(lamp + '__foot', 'Paint', turned([(26, -6), (22, 10), (14, 18), (13, 40)], at, (0, 1, 0), 8), last=1)
        part(lamp + '__case', 'Paint', turned([(0, -52), (20, -48), (34, -32), (38, -6), (40, 12), (36, 18), (30, 16)], at + a((0, 58, 0)), (0, 0, 1), 12), last=1)
        part(lamp + '__glass', 'Lens', turned([(0, 21), (22, 18), (33, 13), (33, 5)], at + a((0, 58, 0)), (0, 0, 1), 12), last=1)
        if L > 1:
            part(lamp + '__case', 'Paint', box(at[0] - 34, at[0] + 34, 1130, 1224, 2200, 2252))
        # the step: three slats on two irons
        part('Mesh01__step' + k, 'Wood', *[sbox(s, x, x + 48, 528, 552, 1120, 1630) for x in ((806, 864, 922) if L < 2 else ())], last=1)
        part('Mesh01__stepirons' + k, 'Chassis', *[strip([(s * 440, 640, z), (s * 560, 618, z), (s * 790, 523, z), (s * 972, 523, z)], 40, 9, up=(0, 0, 1)) for z in (1210, 1540)], last=1)
        if L > 1:
            part('Mesh01__step' + k, 'Wood', sbox(s, 806, 970, 520, 552, 1120, 1630))
        # mirrors on their arms
        q = a((s * (c.side_x(1716, 1880) + 6), 1880, 1722))
        m = a((s * 1030, 1770, 1560))
        part('Mesh01__mirror' + k, 'Black', rod([q, q + a((s * 60, 4, -20)), m + a((s * -6, 108, 14)), m + a((0, 88, 12))], 6, 6),
             'extrude2d(rect2d(118,196,r=30,segs=%d),0,16) | rot(90,0,90) | move%s' % (lod(3, 1, 1, 1), pt(m)), last=1)
        part('Mesh01__glass' + k, 'Lens', 'extrude2d(rect2d(104,182,r=26,segs=2),0,2) | rot(90,0,90) | move%s' % pt(m + a((0, 0, -2.5))), last=0)

    # ================= frame, engine from below, exhaust on the left
    rails = [(2735, 372, 700), (1750, 380, 700), (1100, 430, 700), (-2960, 430, 700)]
    for s, k in ((1, 'R'), (-1, 'L')):
        part('Box05__rail' + k, 'Chassis', strip([(s * x, y, z) for z, x, y in rails], 184, 9) if L else sheet([[(s * (x + d), y + v, z) for z, x, y in rails] for d, v in ((-66, 90), (0, 92), (0, -92), (-66, -90))], 8))
        for frame, X_, za, zb, ya, yb, ax, n in (('Box25', 372, 1623, 2759, 470, 420, 2193, 5), ('Box28', 500, -2209, -1073, 560, 520, -1640, 7)):
            leaves, m = [], lod(n, 1, 1, 0)
            for i in range(m):
                q = 1 - i / m * 0.80
                zs = [ax + (z - ax) * q for z in (za, (za + ax) / 2, ax, (zb + ax) / 2, zb)]
                leaves.append(strip([(s * X_, yb + (ya - yb) * u * q * q - i * 66 / m, z) for z, u in zip(zs, (1, 0.27, 0, 0.27, 1))], 66 / m - (1 if m > 2 else 0), 62))
            part(frame + '__spring' + k, 'Chassis', *leaves, last=2)
            part(frame + '__shackles' + k, 'Chassis', *[turned([(0, 46), (19, 46), (19, -46), (0, -46)], (s * X_, ya, z), (1, 0, 0), 7, exactly=7) for z in (za, zb)],
                 *[box(*sorted((s * (X_ - 42), s * (X_ + 42))), yb - 96, yb + 16, ax + d - 14, ax + d + 14) for d in (-58, 58)],
                 *[sbox(s, X_ - 12, X_ + 12, ya - 10, 640, z - 30, z + 30) for z in (za, zb)], last=0)
    part('Box05__cross', 'Chassis', *[box(-w, w, 640, 768, z - 34, z + 34) for z, w in ((2660, 368), (1080, 428), (-300, 428), (-1200, 428), (-2100, 428), (-2935, 428))], last=2)
    part('Box05__engine', 'Chassis', 'loft([(0,rect2d(250,170,r=30,segs=1)),(320,rect2d(290,230,r=30,segs=1)),(760,rect2d(290,210,r=30,segs=1)),(820,rect2d(350,350,r=120,segs=1)),(930,rect2d(350,350,r=120,segs=1)),(1060,rect2d(220,240,r=40,segs=1)),(1300,rect2d(180,200,r=40,segs=1)),(1340,rect2d(90,90,r=30,segs=1))]) | rot(0,-90,0) | move%s' % pt((0, 560, 2600)), last=1)
    if L < 3:
        part('Box05__radiator', 'Black', box(-360, 360, 720, 1270, F - 110, F - 60))
    part('Box05__exhaust', 'Chassis', rod([(-190, 700, 2200), (-230, 560, 2050), (-300, 500, 1500), (-560, 470, 1240), (-640, 470, 1100)], 24, 7),
         rod([(-640, 470, 560), (-650, 470, 440), (-690, 468, 330), (-800, 440, 262), (-836, 428, 246)], 22, 8), last=1)
    part('Box05__silencer', 'Rust', turned([(0, 0), (66, 6), (76, 20), (76, 530), (66, 544), (0, 550)], (-640, 470, 560), (0, 0, 1), 14), last=2)
    part('Box05__hangers', 'Chassis', *[strip([(-440, 660, z), (-560, 640, z), (-640, 548, z)], 34, 6, up=(0, 0, 1)) for z in (640, 1030)], last=0)
    part('Box05__battery', 'Chassis', box(470, 690, 560, 790, 860, 1080), box(452, 478, 560, 790, 860, 1080), last=1)
    part('Box12__shaft', 'Chassis', rod([(0, 560, 1250), (0, 520, 30)], 40, 9), rod([(0, 521, 34), (0, 476, -1450)], 38, 9),
         *[turned([(0, -44), (62, -34), (62, 34), (0, 44)], p, (0, 0, 1), 8) for p in ((0, 558, 1230), (0, 520, 30), (0, 478, -1420))][:lod(3, 0, 0, 0)], last=2)
    part('Box12__hanger', 'Chassis', box(-110, 110, 560, 610, 0, 60), box(-420, 420, 600, 640, 6, 54), last=0)
    # the axles, about the middle of the lorry
    part('AXIS00__beam', 'Chassis', strip([(x, y, 2193) for x, y in ((-800, 469), (-700, 466), (-610, 396), (-372, 372), (372, 372), (610, 396), (700, 466), (800, 469))], 78, 60), last=2)
    part('AXIS00__steering', 'Chassis', rod([(-700, 430, 2030), (700, 430, 2030)], 17, 7), *[rod([(s * 700, 430, 2030), (s * 742, 446, 2176)], 20, 7) for s in both], last=1)
    part('AXIS01__tube', 'Chassis', rod([(-790, 469, -1640), (-300, 469, -1640), (300, 469, -1640), (790, 469, -1640)], 60, 10), last=2)
    part('AXIS01__case', 'Chassis', turned([(0, -178), (90, -170), (170, -96), (194, 0), (170, 84), (92, 150), (66, 236), (0, 236)], (0, 469, -1640), (0, 0, 1), 16), last=2)

    # ================= behind the cab: a shelf on two arms with the locker (left) and the spare wheel's cradle (right)
    part('Box08__shelf', 'Paint', box(-862, 560, 868, 886, 500, 806), box(-862, 560, 826, 868, 800, 808), box(-862, 560, 826, 868, 498, 506), last=2)
    part('Box08__arms', 'Chassis', *[box(x - 30, x + 30, 780, 868, 520, 786) for x in (-430, 430)], last=1)
    part('Box08__locker', 'Paint', box(-850, -300, 886, 1330, 504, 806) + (' | bevel(all,8)' if L == 0 else ''))
    part('Box08__lid', 'Paint', box(-860, -290, 1326, 1352, 496, 814), last=1)
    part('Box08__door', 'Paint', box(-859, -850, 930, 1290, 540, 770), last=1)
    part('Box08__latch', 'Steel', box(-872, -858, 1280, 1352, 630, 670), *[rod([(-862, y, 548), (-862, y + 70, 548)], 8, 5) for y in (960, 1190)], last=0)
    part('Box08__cradle', 'Paint', *[strip([(255 + x, y, 650) for x, y in ((s * 330, 886), (s * 338, 960), (s * 372, 1040))], 60, 8, up=(0, 0, 1)) for s in both], last=1)
    part('Box08__clamp', 'Steel', rod([(255, 1338, 520), (255, 1338, 800)], 14, 7), box(135, 375, 1310, 1366, 762, 772), turned([(30, 0), (30, 16), (0, 20)], (255, 1338, 772), (0, 0, 1), 6, exactly=6), last=0)
    part('Box08__post', 'Chassis', box(230, 280, 700, 1366, 500, 520), last=1)

    # ================= fuel tanks on both sides, tool boxes and mudguards at the rear
    for s, k, tank, tools, g0, g1 in ((1, 'R', 'ChamferBox04', 'Box15', 'Object03', 'Box11'), (-1, 'L', 'ChamferBox01', 'Box10', 'Object02', 'Object04')):
        mid = (s * 765, 782, -500)
        part(tank + '__tank', 'Paint', 'extrude2d(rect2d(%s,%s,r=48,segs=%d),0,880) | rot(90,0,90) | move%s' % (f(450), f(288), lod(3, 2, 1, 1), pt(mid)))
        part(tank + '__straps', 'Steel', *['extrude2d(rect2d(%s,%s,r=51,segs=%d),0,44) | rot(90,0,90) | move%s' % (f(458), f(296), lod(3, 2, 1, 1), pt((s * 765, 782, z))) for z in (-330, 180)], last=0)
        part(tank + '__hangers', 'Chassis', *[strip([(s * 440, 790, z), (s * 540, 634, z), (s * 940, 628, z)], 44, 9, up=(0, 0, 1)) for z in (-308, 202)], last=1)
        nz, up = -64.0, a((s * 0.88, 0.475, 0))
        o = a((s * 958, 868, nz))
        part(tank + '__neck', 'Paint', turned([(40, -40), (40, 44), (46, 46), (46, 58)], o, up, 10), last=1)
        part(tank + '__cap', 'Red', turned([(52, 50), (54, 58), (54, 78), (46, 86), (0, 88)], o, up, 12), last=1)
        part(tank + '__chain', 'Steel', rod([o + up * 70 + a((0, 0, 54)), o + up * 20 + a((s * 14, 0, 84)), o + up * -4 + a((s * 6, 0, 52))], 3, 4), last=0)
        part(tools + '__box', 'Paint', sbox(s, 560, 1020, 736, 1082, -2590, -2240) + (' | bevel(all,8)' if L == 0 else ''))
        part(tools + '__lid', 'Paint', sbox(s, 1018, 1028, 760, 1060, -2566, -2264), last=1)
        part(tools + '__latch', 'Steel', sbox(s, 1026, 1042, 1000, 1064, -2434, -2396), *[rod([(s * 1030, 766, z), (s * 1030, 766, z + 76)], 9, 5) for z in (-2540, -2366)], last=0)
        part(tools + '__hangers', 'Chassis', *[sbox(s, 600, 640, 1080, 1120, z, z + 40) for z in (-2560, -2310)], *[sbox(s, 940, 980, 1080, 1120, z, z + 40) for z in (-2560, -2310)], last=0)
        # mudguards: sheet in a frame of bent rod, one upright behind the wheel, one leaning before it
        for name, P in ((g0, ((-2176, 936), (-2178, 700), (-2180, 480))), (g1, ((-1250, 1100), (-1140, 820), (-1040, 545)))):
            part(name + '__sheet', 'Paint', sheet([[(s * x, y, z) for x in (612, 984)] for z, y in P], 5))
            z_, y_ = P[-1]
            part(name + '__rod', 'Chassis', rod([(s * 616, P[0][1], P[0][0]), (s * 612, y_ + 20, z_), (s * 640, y_ - 6, z_), (s * 956, y_ - 6, z_), (s * 984, y_ + 20, z_), (s * 980, P[0][1], P[0][0])], 11, 5), last=1)

    # ================= the bed: runners, cross bearers, floor; steel uprights that hold the boards; the rail along the floor's edge
    long_ = lod(2, 1, 1, 1)
    part('Box09__runners', 'Wood', *[beam((s * 430, 866, z0 + 40), (s * 430, 866, z1), 70, 146, 1) for s in both], last=2)
    part('Box09__clamps', 'Chassis', *[sbox(s, 392, 470, 680, 940, z - 22, z + 22) for s in both for z in (200, -900, -2000, -2800)], last=0)
    part('Box09__hitch', 'Steel', rod([(0, 700, -2960), (0, 700, -3040)], 34, 9), rod([(0, 736, -3040), (0, 756, -3100), (0, 700, -3130), (0, 648, -3090), (0, 662, -3044)], 17, 7), last=0)
    part('Rectangle04__bearers', 'Wood', *[beam((-1040, 1030, z), (1040, 1030, z), 70, 178, 1) for z in list(c.POSTS[1:4]) + [float(p) for p in (c.POSTS[:-1] + c.POSTS[1:])[::3] / 2] + [z1 - 40]], last=2)
    part('Rectangle04__rail', 'Steel', *[beam((s * (X + 4), 1128, z0), (s * (X + 4), 1128, z1), 44, 48, long_) for s in both])
    part('Rectangle04__sill', 'Paint', box(-X, X, 928, 1126, z0 + 2, z0 + 56))
    part('Rectangle04__sillends', 'Steel', *[sbox(s, X - 110, X + 4, 924, 1108, z0 - 4, z0 + 4) for s in both], last=1)
    for s, k in ((1, 'R'), (-1, 'L')):
        part('Rectangle04__lamp' + k, 'Black', turned([(0, -4), (52, -4), (56, 2), (56, 22), (48, 24), (0, 24)], (s * 775, 1012, z0 + 4), (0, 0, -1), 12), last=1)
        part('Rectangle04__tail' + k, 'Red', turned([(44, 23), (42, 32), (26, 40), (0, 42)], (s * 775, 1012, z0 + 4), (0, 0, -1), 12), last=2)
    part('Box02__floor', 'Wood', sheet([[(x, FLOOR - 7, z) for x in np.linspace(-X + 14, X - 14, lod(5, 3, 2, 2))] for z in np.linspace(z0 + 6, z1 - 10, lod(5, 3, 2, 2))], 26))
    n = lod(5, 1, 1, 1)
    high = TOP - FLOOR - 4

    def planks(p, q, wide=28.0, k=long_):
        return [beam((p[0], FLOOR + 4 + high * (i + 0.5) / n, p[1]), (q[0], FLOOR + 4 + high * (i + 0.5) / n, q[1]), wide if n > 1 else wide - 2, high / n - (5 if n > 1 else 0), k) for i in range(n)]

    def joints(p, q):                                                       # no daylight between the boards
        return [beam((p[0], FLOOR + 4 + high * i / 5, p[1]), (q[0], FLOOR + 4 + high * i / 5, q[1]), 8, 9) for i in range(1, 5)]
    part('Box02__sides', 'Wood', *[x for s in both for x in planks((s * (X - 14), z0 + 4), (s * (X - 14), z1 - 2))])
    part('Box02__joints', 'Wood', *[x for s in both for x in joints((s * (X - 14), z0 + 6), (s * (X - 14), z1 - 4))], *joints((-X + 30, z1 - 14), (X - 30, z1 - 14)), last=0)
    part('Box02__front', 'Wood', *planks((-X + 30, z1 - 14), (X - 30, z1 - 14), k=1))
    part('Box02__caps', 'Steel', *[beam((s * (X - 14), TOP + 3, z0 + 2), (s * (X - 14), TOP + 3, z1 - 2), 40, 8, 1) for s in both], beam((-X + 30, TOP + 3, z1 - 14), (X - 30, TOP + 3, z1 - 14), 40, 8), last=1)
    post = [(-30, 0), (-30, 22), (30, 22), (30, 0), (22, 0), (22, 14), (-22, 14), (-22, 0)] if L == 0 else [(-30, 0), (-30, 22), (30, 22), (30, 0)]
    part('Box02__posts', 'Steel', *['extrude2d([%s],%s,%s) | move(%s,%s,0)' % (','.join('(%s,%s)' % (f(p), f(-s * q)) for p, q in post[::s]), f(944), f(TOP + 2), f(z), f(-s * X)) for s in both for z in c.POSTS], last=2)
    part('Box02__inner', 'Steel', *[sbox(s, X - 34, X - 28, FLOOR + 2, TOP - 2, z - 24, z + 24) for s in both for z in c.POSTS[1:-1]], last=0)
    part('Box02__frontposts', 'Steel', *[box(x - 28, x + 28, 944, TOP, z1, z1 + 20) for x in (-1030, -520, 0, 520, 1030)], last=2)
    part('Box02__rivets', 'Steel', *[bolt((s * (X + 22), FLOOR + 4 + high * (i + 0.5) / 5, z), (s, 0, 0), 8, 6) for s in both for z in c.POSTS for i in range(5)],
         *[bolt((s * (X + 22), 1000, z), (s, 0, 0), 8, 6) for s in both for z in c.POSTS], last=0)
    part('Box02__hooks', 'Steel', *[rod([(s * (X - 3), c.HOOK_Y, z), (s * (X + 15), c.HOOK_Y, z), (s * (X + 23), c.HOOK_Y - 7, z), (s * (X + 22), c.HOOK_Y - 36, z)], 5.5, 6) for s in both for z in c.HOOKS], last=0)

    # ---- the tailboard: planks, three hinged irons, two braces, step holes, its cotters
    P0, P1 = (-X + 6, z0 - 12), (X - 6, z0 - 12)
    part('Box03__boards', 'Wood', *planks(P0, P1, k=1))
    part('Box03__joints', 'Wood', *joints(P0, P1), last=0)
    zt = z0 - 26
    irons = (-900, 0, 900)
    part('Box03__irons', 'Steel', *[box(x - 30, x + 30, 1060, TOP - 8, zt - 9, zt) for x in irons], last=2)
    part('Box03__braces', 'Steel', *[band([(s * 850, TOP - 36, zt - 4), (s * 60, FLOOR + 40, zt - 4)], 46, 8, (0, 0, -1)) for s in both], last=2)
    part('Box03__hinges', 'Steel', *[rod([(x - 46, 1086, zt - 14), (x + 46, 1086, zt - 14)], 15, 7) for x in irons][:lod(3, 0, 0, 0)], *[box(x - 44, x + 44, 1010, 1080, zt - 6, z0 + 4) for x in irons], last=1)
    part('Box03__rivets', 'Steel', *[bolt((x, FLOOR + 4 + high * (i + 0.5) / 5, zt - 9), (0, 0, -1), 8, 6) for x in irons for i in range(5)],
         *[bolt((s * (60 + 790 * t), FLOOR + 40 + (TOP - 76 - FLOOR) * t, zt - 8), (0, 0, -1), 8, 6) for s in both for t in (0.2, 0.4, 0.6, 0.8)], last=0)
    part('Box03__steps', 'Black', *['extrude2d([(-52,34),(52,34),(52,-10),(34,-34),(-34,-34),(-52,-10)],0,3) | rot(90,0,90) | move%s' % pt((s * 700, 1330, zt - 2.5)) for s in both], last=1)
    part('Box03__cotters', 'Steel', *[rod([(s * (X + 2), TOP - 70, z0 + 40), (s * (X + 20), TOP - 70, z0 + 34), (s * (X + 22), TOP - 74, zt - 20), (s * (X - 30), TOP - 80, zt - 34), (s * (X - 60), TOP - 80, zt - 12)], 9, 6) for s in both], last=0)

    # ================= hoops and tilt
    zb = (z0 + 40, float(c.POSTS[2]), z1 - 40)
    EXP, WALL, ROOF = 2 / 4.4, 2770.0, 285.0

    def hoop(z, low, n, sag=0.0, belly=0.0):
        """The canvas's outline at z from the right hem over the top."""
        t = np.linspace(0, 1, 40)
        wall = np.stack((c.CLOTH - 34 * t ** 1.5 + belly * np.sin(np.pi * t), low + (WALL - low) * t), 1)
        u = np.linspace(0, np.pi / 2, 90)[1:]
        roof = np.stack(((c.CLOTH - 34) * np.cos(u).clip(0) ** EXP, WALL + (ROOF - sag) * np.sin(u) ** EXP), 1)
        roof[:, 1] += 26 * (1 - (roof[:, 0] / c.CLOTH) ** 2)
        q = np.vstack((wall, roof))
        fine = [[np.interp(low + d, wall[:, 1], wall[:, 0]), low + d] for d in ((c.EYE, 90) if L == 0 else ())]      # the hem is drawn in at the eyelets
        q = c.even(q, n, 110)
        q = np.vstack((q[:1], *fine, q[1:]))
        if L == 0:
            q[:, 0] -= 9 * c.drawn(z) * np.exp(-(q[:, 1] - low) / 60)
        q = np.vstack((q, (q * (-1, 1))[-2::-1]))
        return np.stack((q[:, 0], q[:, 1], np.full(len(q), z)), 1)
    if L == 0:                                                              # rows at the eyelets, half way between them, and at the hoops
        k = np.interp(np.arange(0, len(c.EYES) - 0.9, 1 / 3), np.arange(len(c.EYES)), c.EYES)
        zs = np.array(sorted({z0 - 2.0, z1 + 28.0, *k, *[z for z in zb if abs(k - z).min() > 25]}))
    else:
        zs = np.concatenate(([z0 - 2.0], np.linspace(zb[0], zb[2], lod(0, 9, 5, 3)), [z1 + 28.0]))
    phase = np.sin(np.pi * (np.interp(zs, zb, (0, 1, 2)) % 1)).clip(0) ** 0.8
    nh = lod(15, 10, 7, 5)
    rows = [hoop(z, c.hem(z) if L == 0 else c.HEM + 9, nh, 42 * p + 8 * np.sin(z / 170), -6 * p + 5 * np.sin(z / 210)) for z, p in zip(zs, phase)]
    hem = rows[0] * (0.955, 1, 1) + a((0, -22, 0)) * (rows[0][:, 1:2] > 2600)            # turned in at the rear, where the flap is rolled up
    skin_ = c.pushed(a(rows), -3)
    part('Box04__canvas', 'Canvas', sheet(np.concatenate(([hem], skin_)) if L < 2 else skin_, 5))
    part('Box04__front', 'Canvas', 'yz([%s],%s,%s)' % (','.join('(%s,%s)' % (f(-p[0]), f(p[1])) for p in rows[-1]), f(z1 + 24), f(z1 + 29)))
    q = [(x, 3002 - 70 * (abs(x) / 950) ** 6, z0 + 48) for x in np.linspace(-960, 960, 8)] if L == 0 else \
        [(x, lod(0, 2990, 2972, 0) - 70 * (abs(x) / 950) ** 6, z0 + 56) for x in np.linspace(-lod(0, 930, 880, 1), lod(0, 930, 880, 1), lod(8, 5, 3, 2))]     # (the coarser cloth cuts the corner)
    part('Box04__roll', 'Canvas', rod(q, 60, 9), last=2)
    def under(x):                                                           # how high a strap may go: the cloth's underside there
        return min(np.interp(x, r[nh // 2:-(nh // 2)][::-1, 0], r[nh // 2:-(nh // 2)][::-1, 1]) if r[nh // 2, 0] > r[-(nh // 2) - 1, 0]
                   else np.interp(x, r[nh // 2:-(nh // 2)][:, 0], r[nh // 2:-(nh // 2)][:, 1]) for r in rows[:4]) - 16
    part('Box04__rollstraps', 'Rope', *[band([(x, min(2999 + 66 * np.sin(t), under(x)), z0 + 48 + 66 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 9, endpoint=False)], 34, 5, (1, 0, 0), True) for x in (-560, 0, 560)], last=0)
    if L < 2:
        ropes = [p * (s, 1, 1) for s in both for p in c.lacing(lod(100.0, 300.0, 0, 0), L == 0)]
        if L == 0:                                                          # it begins with a knot at the first eyelet, its end hangs down
            y, z = c.hem(c.EYES[0]) + c.EYE, c.EYES[0]
            x = c.cloth(z, y)
            t = np.linspace(0, 1, 6)
            ropes += [np.stack((s * (x + 14 - 5 * np.sin(np.pi * t * 0.5)), y - 4 - 118 * t, z + 5 + 14 * np.sin(2.4 * t)), 1) for s in both]
            part('Box04__knots', 'Rope', *[q for s in both for q in (loop([(s * (x + 9 + 3 * np.sin(2 * u)), y + 9 * np.cos(u), z + 9 * np.sin(u)) for u in np.linspace(0, 2 * np.pi, 9, endpoint=False)], 6.2, 6),
                                                                     rod([(s * (x + 8), y - 13, z - 6), (s * (x + 18), y, z), (s * (x + 8), y + 13, z + 6)], 6.2, 6))], last=0)
            eyes = [((s * c.cloth(z, c.hem(z) + c.EYE), c.hem(z) + c.EYE, z), (s, 0, 0)) for s in both for z in c.EYES] + [((x, c.HEM + c.EYE, z1 + 29), (0, 0, 1)) for x in c.FRONT_EYES]
            part('Box04__eyes', 'Steel', *[turned([(9, -1), (10.5, 5), (18.5, -1), (9, -1)], p, to, 9, exactly=9) for p, to in eyes if to[0]], last=0)
            part('Box04__fronteyes', 'Steel', *[turned([(9, -1), (10.5, 5), (18.5, -1), (9, -1)], p, to, 9, exactly=9) for p, to in eyes if to[2]], last=0)
        part('Box04__rope', 'Rope', *[rod(p, 6.5, 6 if L == 0 else 4) for p in ropes], *([rod(p, 6.5, 4) for p in c.front_lacing(z1 + 29)] if L == 0 else []), last=1)

    def bow(z, n):
        """The hoop under it, upright inside the boards."""
        u = np.linspace(0, np.pi / 2, 120)
        q = c.even(np.stack((1012 * np.cos(u).clip(0) ** EXP, WALL - 30 + 280 * np.sin(u) ** EXP + 20 * np.sin(u)), 1), n, 110)
        q = np.vstack((q, (q * (-1, 1))[-2::-1]))
        return np.stack((q[:, 0], q[:, 1], np.full(len(q), z)), 1)
    part('Loft03__bows', 'Steel', *[rod(np.vstack(([[1012, FLOOR + 4, z]], bow(z, lod(7, 5, 4, 3)), [[-1012, FLOOR + 4, z]])), 17, 6 if L == 0 else 4) for z in zb], last=2)
    part('Loft03__laths', 'Steel', *[strip([(x, y, z) for z in zb], 14, 44) for x, y in ((0, 3024), (-1000, 2790), (1000, 2790))], last=1)

    # ================= inside the cab: lining with the same openings, floor, firewall, dashboard, engine cover
    N = c.skin(886, 1838, lod(13, 8, 5, 4), lod(11, 7, 5, 4))
    part('Mesh02__lining', 'Inside', sheet(c.pushed(N, lod(-28, -28, -40, -40)), 8) + doors + screens, last=2)
    part('Mesh02__back', 'Inside', 'yz([%s],888,894)' % ','.join('(%s,%s)' % (f(-p[0] * 0.96), f(p[1] - 20 * (p[1] > 1800))) for p in end[::lod(4, 5, 7, 10)]) + ' | cut(%s)' % cutter_end(outline(c.BACKLIGHT, 2), 800, 960), last=2)
    part('Mesh02__kick', 'Inside', *[sheet([[(s * x, y, z) for y in lod((780, 1000, 1240, 1400), (780, 1240, 1400), (780, 1400), (780, 1400))] for z, x in ((1800, 722), (1900, 690), (2130, 640))[::lod(1, 1, 2, 2)]], 5) for s in both], last=2)
    part('Mesh02__floor', 'Floor', sheet([[(x * w, y, z) for x in lod((-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 1), (-1, 1))] for z, y, w in ((880, 786, 800), (1300, 786, 800), (1780, 786, 730), (1940, 786, 690), (2132, 960, 646))], 6))
    part('Mesh02__firewall', 'Inside', sheet([[(x * w, y, 2130) for x in (-1, 0, 1)] for y, w in ((930, 646), (1200, 650), (1425, 610))], 6), last=2)
    cover = [(1452, 786), (1470, 960), (1530, 1110), (1620, 1220), (1720, 1290), (1800, 1322), (2134, 1336), (2134, 786)][::-1]
    part('Mesh02__cover', 'Inside', side(cover if L == 0 else cover[::2], -196, 196) + (' | bevel(all,16)' if L == 0 else ''), last=2)
    # its ribbed plates, two rows up the cover
    ribs = []
    ways = c.even(a([(z, y, 0) for z, y in cover[::-1][1:7]], float), 200)[:, :2]
    for i in range(7):
        q = ways[int(12 + i * 21)]
        d = ways[int(12 + i * 21) + 4] - q
        n_ = a((-abs(d[1]), abs(d[0]))) / np.hypot(*d)
        for x in (-92, 92):
            ribs.append(band([(x - 58, q[1] + n_[1] * 2, q[0] + n_[0] * 2), (x + 58, q[1] + n_[1] * 2, q[0] + n_[0] * 2)], 34, 8, (0, n_[1], n_[0])))
    part('Mesh02__plates', 'Inside', *ribs, last=0)
    part('Mesh02__hatch', 'Inside', *[box(*sorted((s * 194, s * 202)), 860, 1040, 1600, 1800) for s in both], last=0)

    def dash(x, y, z):
        return (x, y, z + 78 * (1 - (abs(x) / 720) ** 1.3))
    D = [[dash(x, y, z) for x in np.linspace(-w, w, lod(9, 5, 3, 3))] for y, z, w in lod(((1546, 1806, 726), (1540, 1722, 728), (1522, 1700, 730), (1490, 1694, 731), (1392, 1700, 733), (1366, 1716, 733), (1360, 1750, 733)),
                                                                                        *[((1546, 1806, 726), (1530, 1704, 728), (1370, 1712, 733))] * 3)]
    part('Mesh02__dash', 'Inside', sheet(D, 5), last=2)
    dials = [(x, 1450, dash(x, 0, 1697)[2]) for x in c.DIALS]
    part('Mesh02__dials', 'Dial', *[turned([(0, 8), (43, 8), (45, 15), (53, 13), (53, -6)], p, (0, 0, -1), 16) for p in dials], last=0)
    part('Mesh02__knobs', 'Black', *[turned([(4, -4), (4, 18), (12, 20), (11, 30), (0, 32)], (x, y, dash(x, 0, 1696)[2]), (0, 0, -1), 6, exactly=6) for x, y in ((-160, 1440), (-220, 1440), (250, 1420), (250, 1480))], last=0)
    part('Mesh02__grab', 'Black', rod([(-600, 1470, 1716), (-600, 1470, 1676), (-420, 1470, 1692), (-420, 1470, 1732)], 9, 6), last=0)
    # the column, along the wheel's axis
    W0, way = a(c.WHEEL_AT), a((0, -np.sin(c.WHEEL_TILT), np.cos(c.WHEEL_TILT)))
    part('Mesh02__column', 'Black', rod([W0 + way * 40, W0 + way * (2126 - W0[2]) / way[2]], 24, 9), last=1)
    part('Mesh02__bracket', 'Black', box(W0[0] - 46, W0[0] + 46, 1390, 1430, 1704, 1760), last=0)
    part('Object01__lever', 'Steel', rod([(20, 1000, 1490), (22, 1130, 1400), (40, 1240, 1352), (44, 1300, 1330)], 9, 6), rod([(-70, 960, 1476), (-72, 1100, 1390), (-74, 1200, 1330)], 11, 6), last=1)
    part('Object01__knob', 'Black', 'sphere(25,segs=%d,rings=%d) | move%s' % (seg(10), 6, pt((45, 1312, 1326))), rod([(-74, 1190, 1336), (-76, 1280, 1282)], 15, 7), last=1)
    part('Object01__boot', 'Rubber', turned([(60, -10), (54, 6), (42, 14), (28, 28), (14, 52), (0, 54)], (20, 985, 1498), (0, 0.6, -0.8), 10), last=0)
    part('pedals02__pedals', 'Black', *[e for x in (200, 336, 440) for e in (rod([(x, 1010, 2100), (x, 950, 2010), (x, 930, 1950)], 10, 5), 'box(16,70,82,at=(0,0,0)) | rot(0,-42,0) | move%s' % pt((x, 936, 1938)))], last=0)

    # ---- two seats of canvas on steel frames
    cushion = [(950, 985), (944, 1060), (966, 1092), (1100, 1086), (1320, 1104), (1386, 1096), (1410, 1062), (1404, 1000), (1180, 978)]
    back = [(938, 1080), (1010, 1086), (1030, 1110), (1012, 1280), (976, 1520), (958, 1592), (934, 1606), (912, 1592), (908, 1400)]
    if L > 0:
        cushion, back = cushion[::2], back[::2]

    def pad(prof, x0, x1):
        """A cushion: the outline (z, y) drawn out from x0 to x1, rounded off at its ends."""
        if L > 0:
            return side(prof, x0, x1)
        P = a(prof, float)
        mid = P.mean(0)
        rows = []
        for u, k in ((0, 0.60), (0.025, 0.87), (0.09, 0.98), (0.5, 1.02), (0.91, 0.98), (0.975, 0.87), (1, 0.60)):
            q = mid + (P - mid) * k
            rows.append([(x0 + (x1 - x0) * u, y, z) for z, y in q])
        caps = [side(mid + (P - mid) * 0.62, x - 1, x + 1) for x in (x0 + 1.4, x1 - 1.4)]
        return ['sheet([%s],t=1,closed=true)' % ','.join(pts(r) for r in rows)] + caps
    for name, prof in (('Mesh0222__cushion', cushion[::-1]), ('Mesh04__back', back[::-1])):
        e = [pad(prof, *sorted((s * 116, s * 572))) for s in both]
        part(name, 'Seat', *(e if L > 0 else e[0] + e[1]))
    part('Mesh0222__frame', 'Inside', *[box(*sorted((s * 120, s * 568)), 952, 984, 930, 1396) for s in both], *[box(*sorted((s * 130, s * 558)), 790, 952, 900, 1130) for s in both], last=2)
    part('Mesh0222__struts', 'Inside', *[strip([(s * x, 958, 1360), (s * x, 792, 1220)], 30, 6) for s in both for x in (150, 540)], last=0)
    part('Mesh04__frame', 'Inside', *[strip([(s * x, 960, 936), (s * x, 1200, 914), (s * x, 1560, 898)], 34, 6) for s in both for x in (122, 566)], last=0)

    # ================= about their own frames: the wheels (outside to the left) and the steering wheel
    o_ = (-1, 0, 0)
    half = [(216, 76), (232, 92), (276, 118), (330, 126), (386, 118), (424, 108), (446, 102), (457, 88), (459, 40)]
    rear = half if L else [half[0], half[2]] + half[4:]                       # (the side that only the axle sees)
    if L:
        half = lod(0, [(216, 78), (290, 122), (452, 100), (469.5, 60)], [(216, 80), (330, 124), (456, 96), (469.5, 60)], [(216, 90), (400, 120), (469.5, 76)])
    prof = half + [(r, -w) for r, w in rear[::-1]]
    sides = lod(28, 16, 12, 9)
    part('WHEEL__tire', 'Rubber', turned([(r, w) for r, w in prof + prof[:1]], (0, 0, 0), o_, exactly=sides))
    flange = [(218, 82), (240, 98), (244, 92), (230, 78), (210, 66), (204, 40), (204, -66), (230, -78), (244, -92), (240, -98), (218, -82), (194, -72), (194, 72), (218, 82)]
    if L:
        flange = [(218, 82), (244, 94), (206, 50), (206, -70), (240, -94), (194, -76), (194, 70), (218, 82)]
    part('WHEEL__rim', 'Paint', turned(flange, (0, 0, 0), o_, exactly=sides), last=1)
    P = [(202, 40), (192, 30), (172, 24), (160, 32), (108, 34), (96, 44), (0, 44)] if L == 0 else [(202, 40), (172, 24), (100, 38), (0, 44)] if L == 1 else [(220, 60), (170, 24), (0, 40)]
    part('WHEEL__disc', 'Paint', turned(P[::-1] + [(r, w - 9) for r, w in P], (0, 0, 0), o_, exactly=sides))
    part('WHEEL__hub', 'Paint', turned([(82, 42), (78, 74), (66, 86), (54, 90), (50, 112), (38, 122), (0, 124)][::lod(1, 2, 2, 2)], (0, 0, 0), o_, 14), last=1)
    if L == 2:
        part('WHEEL__hub', 'Paint', turned([(76, 40), (60, 90), (0, 116)], (0, 0, 0), o_, exactly=7))
    part('WHEEL__studs', 'Steel', *[turned([(0, 30), (12, 28), (16, 10), (16, -2)], (-34, 134 * np.cos(t), 134 * np.sin(t)), o_, 6, exactly=6) for t in np.radians(np.arange(10) * 36)],
         *[bolt((-86, 60 * np.cos(t), 60 * np.sin(t)), o_, 7, 6) for t in np.radians(np.arange(8) * 45)], last=0)
    part('DRUM__drum', 'Chassis', turned([(0, 24), (178, 24), (188, 14), (188, -60), (200, -66), (200, -78), (0, -78)], (0, 0, 0), o_, 14), last=0)
    u = np.linspace(0, 2 * np.pi, lod(26, 15, 10, 8), endpoint=False)
    part('SWHEEL__rim', 'Black', 'sweep(circle2d(12,segs=%d),%s,closed=true)' % (lod(7, 4, 3, 3), pts([(212 * np.sin(t), 212 * np.cos(t), 0) for t in u])), last=2)
    part('SWHEEL__spokes', 'Black', *[rod([(r * np.sin(t), r * np.cos(t), z) for r, z in ((26, 38), (90, 30), (160, 9), (210, 0))][::lod(1, 3, 3, 3)], 8, 5) for t in np.radians((60, 180, 300))], last=1)
    part('SWHEEL__hub', 'Black', turned([(0, -6), (24, -4), (36, 6), (42, 20), (40, 56), (28, 70), (0, 70)][::-1], (0, 0, 0), (0, 0, 1), 12), last=2)
