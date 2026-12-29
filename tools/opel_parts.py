"""The list of parts of the Opel Blitz (tools/opel_source.py has the curves and explains the axes; the helpers are citroen_source.py's)."""
import numpy as np

both = (1, -1)
OUT = 28.0                                                                  # thickness of the bed's boards
BED = (-3070, 690)                                                          # from its tailgate to its front board


def parts(c, L, let, part):
    box, rod, strip, turned, sheet, cutter, cutter_end, outline, on_side, f, pt, pts, seg = (
        c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.outline, c.on_side, c.f, c.pt, c.pts, c.seg)
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731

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

    def bolt(at, to, r=9, h=7):
        return turned([(0, h), (r, h), (r, -2)], at, to, 6, exactly=6)

    # ================= cab and bonnet: one skin, its openings and what fills them
    nq = lod(18, 11, 8, 6)
    G = c.skin(745, 1770, lod(20, 13, 9, 7), nq)
    H = c.skin(1764, 2742, lod(13, 7, 4, 3), nq)
    for s, n in ((1, 'R'), (-1, 'L')):
        let('_door' + n, cutter(outline(c.DOOR, 3), *sorted((s * 450, s * 1000))))
    let('_screen', cutter_end(outline(c.SCREEN), 1440, 1900))
    let('_back', cutter_end(outline(c.BACKLIGHT), 600, 860))
    doors = ' | cut(_doorR) | cut(_doorL)'
    part('telo__skin', 'Paint', shell(G, lod(12, 8, 8, 8)) + doors + ' | cut(_screen)')
    part('telo__bonnet', 'Paint', shell(H, 5))
    # the cab's rear wall
    e = c.section(745, 60)
    end = [(x, y, 745) for x, y in np.vstack((e[:, :2], (e[:, :2] * (-1, 1))[::-1]))]
    wall = 'yz([%s],745,751)' % ','.join('(%s,%s)' % (f(-p[0]), f(p[1])) for p in end[::lod(3, 4, 6, 10)])
    part('telo__rearwall', 'Paint', wall + ' | cut(_back)')
    part('telo__sill', 'Chassis', *[sheet([[(s * x, y, z) for z in np.linspace(752, 1700, lod(6, 4, 3, 2))] for x, y in ((770, 700), (690, 690), (690, 480))], 5) for s in both])

    let('_thick', shell(G, lod(30, 28, 26, 24)))
    let('_lip', sheet(c.pushed(G, -18), 3))
    let('_inner', sheet(c.pushed(c.skin(772, 1660, lod(12, 9, 8, 6), lod(11, 8, 7, 5)), -34), 5))
    lips = []
    for s, name, pane in ((1, 'DOORR00', 'Sklo02'), (-1, 'DOORL00', 'Sklo03')):
        lo, hi = (450, 1000) if s > 0 else (-1000, -450)
        part(name + '__panel', 'Paint', '_thick | intersect(%s) | cut(%s)' % (cutter(outline(c.DOOR), lo, hi), cutter(outline(c.WINDOW), lo - 50, hi + 50)))
        part({1: 'Mesh03', -1: 'Mesh04'}[s] + '__card', 'Inside', '_inner | intersect(%s) | cut(%s)' % (cutter(outline(c.DOOR, 6), lo, hi), cutter(outline(c.WINDOW, 2), lo - 50, hi + 50)), last=2)
        lips.append('_lip | intersect(%s) | cut(%s)' % (cutter(outline(c.DOOR, 15), lo, hi), cutter(outline(c.DOOR, -9), lo - 50, hi + 50)))
        if L == 0:                                                          # the panes are the same at every distance
            part(pane + '__pane', 'Glass', sheet(c.pushed(c.skin(840, 1600, 10, 9), -20), 3) + ' | intersect(%s)' % cutter(outline(c.WINDOW, 6), lo, hi))
        # the frame round the window, the bead at the waist
        q = outline(c.WINDOW, 7)
        part(name + '__frame', 'Paint', loop(on_side(q, 1, s), 7, 4), last=1)
        part(name + '__bead', 'Paint', rod(on_side([(z, 1436) for z in np.linspace(800, 1602, lod(7, 5, 3, 2))], 2, s), 8, 5), last=1)
        # outside: the handle, two hinges with their pins
        zh, yh = 852, 1352
        x = c.side_x(zh, yh)
        part(name + '__handle', 'Steel', rod([(s * (x - 6), yh, zh), (s * (x + 40), yh, zh)], 9, 8),
             rod([(s * (x + 38), yh, zh - 14), (s * (x + 42), yh + 2, zh + 30), (s * (x + 40), yh - 3, zh + 78), (s * (x + 32), yh - 12, zh + 112)], 8, 7), last=1)
        part(name + '__boss', 'Steel', turned([(19, -4), (19, 4), (11, 9), (0, 9)], (s * x, yh, zh), (s, 0, 0), 10), last=0)
        part(name + '__hinges', 'Paint', *[rod([(s * (c.side_x(1618, y) + 14), y - 46, 1618), (s * (c.side_x(1618, y) + 14), y + 46, 1618)], 13, 8) for y in (860, 1395)], last=1)
        part(name + '__leaves', 'Paint', *[box(*sorted((s * (c.side_x(1590, y) - 2), s * (c.side_x(1590, y) + 9))), y - 36, y + 36, 1556, 1620) for y in (860, 1395)], last=0)
        # inside: handle, window crank, the pull, a map pocket
        zi, zc = 900, 1270
        xi, xc = c.side_x(zi, 1290) - 38, c.side_x(zc, 1290) - 38
        card = {1: 'Mesh03', -1: 'Mesh04'}[s]
        part(card + '__inside', 'Chrome', turned([(16, 0), (16, 8), (9, 20), (0, 20)], (s * xi, 1290, zi), (-s, 0, 0), 8),
             rod([(s * (xi - 16), 1290, zi), (s * (xi - 24), 1286, zi + 50), (s * (xi - 22), 1276, zi + 96)], 7, 6),
             turned([(22, 0), (22, 8), (0, 14)], (s * xc, 1290, zc), (-s, 0, 0), 10),
             rod([(s * (xc - 10), 1290, zc), (s * (xc - 16), 1215, zc + 34), (s * (xc - 48), 1213, zc + 34)], 7, 6), last=0)
        q = [(z, 1000) for z in (960, 1200, 1440)]
        part(card + '__pocket', 'Inside', sheet([[p + a((-s * d, y, 0)) for p in map(a, on_side(q, -40, s))] for d, y in ((0, -190), (26, -180), (30, 0), (22, 4))], 4), last=1)
    part('Object01__lip', 'Black', *lips, last=1)

    # ---- the gutter over the doors, down the pillar; the bead at the waist in front of the doors, the joint of the bonnet
    rail = [(770, 1978), (1100, 1982), (1360, 1980), (1452, 1945), (1516, 1866), (1580, 1660), (1628, 1480)]
    q = c.spline([(z, y, 0) for z, y in rail], lod(13, 9, 6, 4))[:, :2]
    part('telo__gutter', 'Paint', *[rod(on_side(q, 3, s), 8, 4) for s in both], last=1)
    part('telo__bead', 'Paint', *[rod(on_side([(z, 1436) for z in (1622, 1690, 1758)], 2, s), 8, 5) for s in both], last=1)
    edge = [(z, float(np.interp(z, c._B[:, 0], c._B[:, 2])) + 4) for z in np.linspace(1772, 2736, lod(7, 4, 3, 2))]
    part('telo__crease', 'Paint', *[rod(on_side(q, 1, s), 7, 5) for q in (edge, [(z, y - 26) for z, y in edge]) for s in both], last=1)
    mid = [a((0, np.interp(z, c._B[:, 0], c._B[:, 3]) + 1, z + 8 * (z < 1780))) for z in (1772, 2100, 2450, 2735)]
    part('telo__hinge', 'Steel', rod(mid, 7, 6), last=1)
    ring = c.section(1767, lod(18, 11, 8, 6))
    ring = np.vstack((ring, (ring * (-1, 1, 1))[-2::-1]))
    part('telo__cowlbead', 'Paint', rod(ring[2:-2] + a((0, 0, 0)), 6, 4), last=1)

    # ---- the louvres in the bonnet's sides
    louvres = []
    for s in both:
        for k in range(27):
            z = 1880 + k * 27.2
            y1 = float(np.interp(z, c._B[:, 0], c._B[:, 2])) - 52
            if L == 0:
                louvres.append(band([a(on_side([(z + 26 * t, y1 - 172 * t)], d, s)[0]) for t, d in ((0.0, -3), (0.06, 7), (0.94, 7), (1.0, -3))], 14, 7, (s, 0, 0.35)))
    part('telo__louvres', 'Paint', *louvres, last=0)
    part('telo__catches', 'Steel', *[x for s in both for z in (1930, 2560) for x in (
        rod([(s * (c.side_x(z, y) + d), y, z) for y, d in ((1120, 2), (1112, 18), (1050, 20), (1034, 6))], 7, 5),
        box(*sorted((s * (c.side_x(z, 1010) - 2), s * (c.side_x(z, 1010) + 14))), 985, 1036, z - 16, z + 16))], last=0)

    # ---- the windscreen: rubber, pane, two wipers from above
    P = [c.on_screen(x, y, -7) for x, y in outline(c.SCREEN, 9)]
    tip = (0, 0.27, 0.963)
    part('telo__screenframe', 'Paint', band(P, 22, 28, tip, True), last=1)
    if L == 0:
        R = [[c.on_screen(x, y, -10) for x in np.linspace(-640, 640, 11)] for y in (1505, 1640, 1770, 1896)]
        part('sklo00__pane', 'Glass', sheet(R, 3) + ' | intersect(%s)' % cutter_end(outline(c.SCREEN, 5), 1440, 1900))
        part('sklo01__pane', 'Glass', box(-330, 330, 1582, 1856, 746, 749) + ' | intersect(%s)' % cutter_end(outline(c.BACKLIGHT, 5), 600, 860))
    wipers = []
    for x in (-330, 330):
        o, m, b0, b1 = c.on_screen(x, 1898, 6), c.on_screen(x - 60, 1800, 16), c.on_screen(x - 20, 1862, 9), c.on_screen(x - 168, 1622, 7)
        wipers += [turned([(13, -8), (13, 14), (0, 20)], o, tip, 8), rod([o + a(tip) * 10, m, (b0 + b1) / 2 + a(tip) * 9], 5, 6), band([b0, (b0 + b1) / 2, b1], 6, 13, tip)]
    part('telo__wipers', 'Black', *wipers, last=0)
    part('telo__backrim', 'Black', band([(x, y, 742) for x, y in outline(c.BACKLIGHT, 7)], 18, 9, (0, 0, -1), True), last=1)

    # ================= the radiator's shell, grille, badge, filler cap
    part('telo__shell', 'Paint', sheet(c.nose(lod(18, 11, 8, 6), [c.RINGS[i] for i in lod(range(9), (0, 1, 3, 5, 7, 8), (0, 1, 4, 7), (0, 1, 7))]), 4))
    o = c.spline(np.array([(x, y, 0) for x, y in c.GRILLE], float), 200)
    wide = lambda y: float(np.interp(y, o[:, 1], o[:, 0]))                   # noqa: E731
    high = lambda x: float(np.interp(abs(x), o[::-1, 0], o[::-1, 1])) if abs(x) > 1 else 1414.0      # noqa: E731
    rim_ = c.even(o[:, :2], lod(15, 10, 7, 6), 90)
    back = lod(-44, -10, -10, -34)
    arch = [(s * x * 1.02, y + 3) for s, q in ((1, o[o[:, 1] > 1286][::12]), (-1, o[o[:, 1] > 1286][::-12])) for x, y, _ in q]      # closes the gap over it
    arch = sorted({(round(x, 1), round(y, 1)) for x, y in arch})
    part('telo__radiatortop', 'Black', sheet([[c.face(x, y, d) for x, y in arch] for d in (back - 6, 4)], 3), last=0)
    part('telo__radiator', 'Black', sheet([[c.face(x * (wide(y) + (16 if L < 2 else 34)), y, back) for x in (-1, -0.5, 0, 0.5, 1)] for y in lod(np.linspace(650, 1424, 8), (662, 1200, 1360, 1412), (662, 1300, 1356, 1390, 1424), (662, 1300, 1372, 1424))], 4))
    part('telo__grillerim', 'Paint', rod([c.face(x, y, 0) for x, y in np.vstack((rim_, (rim_ * (-1, 1))[-2::-1]))], 7, 5), last=1)
    if L < 2:
        n = lod(6, 4, 0, 0)
        gap = 246 / (n + 0.55)
        part('telo__bars', 'Paint', *[band([c.face(x, 660, -10), c.face(x, high(x) - 2, -10)], 18 if L == 0 else 26, 12, (0, 0.1, 0.995)) for k in range(1, n + 1) for x in (k * gap, -k * gap)],
             band([c.face(0, 660, -4), c.face(0, 1412, -4)], 36, 16, (0, 0.1, 0.995)))
    up = 0.245                                                             # the badge climbs to the right (seen from the front), as OPEL and BLITZ on two plates
    plate = lambda x0, x1, y: 'yz([%s],-3.5,3.5) | rot(0,-5.7,0) | move%s' % (','.join('(%s,%s)' % (f(-x), f(dy + (-x) * up)) for x, dy in ((x0, -24), (x1, -24), (x1, 24), (x0, 24))), pt(c.face(0, y, 12)))      # noqa: E731
    part('telo__badge', 'Badge', plate(152, -14, 1240), plate(26, -148, 1206), last=2)
    part('Cylinder02__cap', 'Steel', turned([(36, -6), (36, 10), (30, 22), (12, 27), (0, 28)], (0, 1441, 2752), (0, 1, 0.1), 14),
         'loft([(0,rect2d(14,10)),(26,rect2d(20,20)),(90,rect2d(17,18)),(118,rect2d(6,6))]) | rot(0,-86,0) | move%s' % pt((0, 1466, 2772)), last=2)
    part('telo__crank', 'Black', turned([(0, 2), (19, 2), (22, 14), (31, 14), (34, 4), (34, -10)], c.face(0, 700, 6), (0, 0.1, 0.995), 14), last=0)

    # ================= wings, lamps, boards
    nu, nv = lod(20, 12, 8, 6), lod(11, 7, 5, 4)
    for s, fr, re, lamp in ((1, 'Loft17', 'Loft18', 'light04'), (-1, 'Loft16', 'Loft07', 'light01')):
        t = a((s, 1, 1))
        part(fr + '__wing', 'Paint', shell(c.net(c.FRONT, nu, nv) * t, 4))
        part(re + '__wing', 'Paint', shell(c.net(c.REAR, lod(16, 11, 7, 6), lod(9, 6, 5, 4)) * t, 4))
        part(fr + '__bead', 'Paint', rod(c.net(c.FRONT, lod(18, 12, 8, 6), 9)[:, 0] * t, 7, 4), last=0)
        part(re + '__bead', 'Paint', rod(c.net(c.REAR, lod(18, 12, 8, 6), 9)[:, 0] * t, 7, 4), last=0)
        # the apron inside the wheel arch, between wing and frame
        q = c.net(c.FRONT, lod(10, 7, 5, 4), 9)[:, -1]
        part(fr + '__apron', 'Chassis', sheet([[(s * p[0], p[1] - 4, p[2]) for p in q], [(s * 372, 590, p[2]) for p in q]], 4), last=2)
        # the gravel apron to the bumper
        part(fr + '__valance', 'Paint', sheet([[(s * 1000, 652, 2760), (s * 800, 654, 2800), (s * 560, 655, 2792), (s * 330, 656, 2776), (0, 657, 2766)],
                                               [(s * 990, 636, 2862), (s * 800, 636, 2922), (s * 560, 636, 2986), (s * 330, 636, 3034), (0, 636, 3040)]], 4), last=2)
        # running board: wood in a steel frame on two brackets, with treads
        part(fr + '__board', 'Paint', box(*sorted((s * 716, s * 1062)), 434, 462, 705, 1452), box(*sorted((s * 716, s * 1060)), 459, 474, 1433, 1452))      # the wing stands on it
        part(fr + '__treads', 'Rubber', *[box(*sorted((s * (742 + 33 * k), s * (760 + 33 * k))), 461, 467, 725, 1440) for k in range(10)], last=0)
        part(fr + '__brackets', 'Chassis', *[strip([(s * 425, 580, z), (s * 600, 560, z), (s * 730, 428, z), (s * 1040, 428, z)], 44, 9, up=(0, 0, 1)) for z in (850, 1350)], last=1)
        # the wing's stays, a flap of rubber behind the wheel
        part(re + '__flap', 'Rubber', sheet([[(s * x, y, z) for x in (590, 830, 1060)] for y, z in ((372, -1908), (290, -1916), (205, -1908))], 7), last=1)
        part(re + '__stays', 'Chassis', *[rod([(s * 440, 640, z), (s * 560, 700, z), (s * 1040, y, z)], 13, 5) for z, y in ((-985, 728), (-1830, 728))], last=1)
        # headlamps on their stalks
        X = s * 700
        part(lamp + '__case', 'Paint', turned([(0, -188), (30, -180), (62, -148), (86, -98), (98, -44), (102, 0), (0, 0)], (X, 1070, 2700), (0, 0, 1), 20))
        part(lamp + '__ring', 'Paint', turned([(102, -14), (109, -12), (110, 5), (104, 13), (95, 13), (95, 3), (102, -14)], (X, 1070, 2700), (0, 0, 1), 20), last=1)
        part(lamp + '__lens', 'Lens', turned([(0, 20), (52, 15), (96, 4), (0, 4)], (X, 1070, 2700), (0, 0, 1), 20), last=2)
        part(lamp + '__stalk', 'Paint', turned([(40, -6), (38, 12), (20, 24), (18, 80)], (X, 912, 2640), (0, 1, 0.12), 10), last=2)
        # mirrors on their arms, the direction arm's case on the pillar
        top = a((s * (c.side_x(1625, 1436) + 14), 1470, 1628))
        m = a((s * 1010, 1660, 1500))
        part('telo__mirror' + 'LxR'[s + 1], 'Black', rod([top, top + a((s * 26, 20, 2)), m + a((s * -60, -86, 40)), m + a((0, -6, 14))], 7, 6),
             turned([(0, 22), (34, 18), (74, 6), (76, 0), (72, -4), (0, -4)], m, (0, 0, 1), 16), last=1)
        part('telo__glass' + 'LxR'[s + 1], 'Lens', turned([(0, 7), (68, 7), (70, 3)], m, (0, 0, -1), 16), last=0)
        part('telo__semaphore' + 'LxR'[s + 1], 'Paint', strip([a(on_side([(z, y)], 13, s)[0]) for z, y in ((1656, 1190), (1652, 1300), (1648, 1420))], 34, 24, up=(0, 0, 1)), last=1)
        # width rods on the bumper's ends
        part('Loft02__rod' + 'LxR'[s + 1], 'Black', rod([(s * 960, 610, 2862), (s * 965, 1010, 2866)], 5, 5), last=1)
        part('Loft02__ball' + 'LxR'[s + 1], 'Lens', 'sphere(17,segs=%d,rings=%d) | move%s' % (seg(10), lod(6, 4, 3, 3), pt((s * 965, 1016, 2866))), last=1)
    # the blackout driving lamp on the left
    n = (-478, 1010, 2768)
    part('Loft16__notek', 'Paint', 'loft([(0,rect2d(10,96,r=4,segs=1)),(20,rect2d(34,148,r=14,segs=1)),(84,rect2d(52,160,r=20,segs=1)),(150,rect2d(40,168,r=16,segs=1)),(196,rect2d(12,150,r=5,segs=1))]) | rot(0,90,0) | move%s' % pt((n[0], n[1] + 10, n[2] - 100)) if L < 2 else box(-558, -398, 990, 1032, 2670, 2860), last=2)
    part('Loft16__notekfoot', 'Black', rod([(n[0], 655, 2790), (n[0], 1000, 2770)], 13, 8), box(-520, -436, 984, 998, 2710, 2820), last=1)

    # ================= bumper and number plate
    nose = [(-1000, 2858), (-992, 2874), (-640, 2972), (-360, 3036), (-300, 3044), (0, 3046), (300, 3044), (360, 3036), (640, 2972), (992, 2874), (1000, 2858)]
    P = [(x, 574, z) for x, z in (nose if L < 2 else nose[1::2])]
    part('Loft02__blade', 'Paint', sheet([[(x, y, z + d) for x, _, z in P] for y, d in ((512, -52), (510, -8), (514, 0), (570, 4), (628, 0), (634, -8), (632, -52))] if L < 2 else
                                         [[(x, y, z) for x, _, z in P] for y in (510, 574, 634)], 5))
    part('Loft02__ends', 'Paint', *[box(*sorted((s * 994, s * 1001)), 512, 632, 2806, 2866) for s in both], last=1)
    part('Loft02__bolts', 'Steel', *[turned([(0, 9), (15, 7), (17, 0)], (s * x, 574, z), (s * 0.2, 0, 1), 10) for s in both for x, z in ((470, 3014), (900, 2902))], last=0)
    part('SPZtka00__plate', 'Plate', cutter_end([(-262, 504), (262, 504), (262, 622), (-262, 622)], 3054, 3058), last=2)
    part('SPZtka00__frame', 'Black', cutter_end([(-268, 498), (268, 498), (268, 628), (-268, 628)], 3048, 3054), last=1)
    hooks = []
    for s in both:
        hooks += [rod([(s * 372, 560, 2900), (s * 372, 556, 3084), (s * 372, 520, 3112), (s * 372, 486, 3090), (s * 372, 486, 3062)], 13, 7)]
    part('Box29__hooks', 'Chassis', *hooks, last=1)

    # ================= the frame and what hangs on it
    side_ = [(2930, 345, 560), (1700, 345, 560), (1150, 405, 604), (600, 430, 614), (-2620, 430, 614), (-3010, 430, 614)]
    for s in both:
        k = 'LxR'[s + 1]
        part('Box54__rail' + k, 'Chassis', strip([(s * x, y, z) for z, x, y in side_], 160, 9),
             *[strip([(s * (x - 28), y + d, z) for z, x, y in side_], 9, 64) for d in (76, -76)][:lod(2, 2, 0, 0)], last=2 if L > 1 else 3)
        if L > 2:
            part('Box54__rail' + k, 'Chassis', strip([(s * x, y, z) for z, x, y in side_[::2] + side_[-1:]], 160, 9))
        # leaf springs with their shackles, front and rear
        for frame, X, z0, z1, y0, y1, ax, n in (('Box29', 352, 1700, 2690, 470, 420, 2196, 5), ('Box25', 492, -2060, -760, 588, 556, -1409, 8)):
            leaves = []
            m = lod(n, 2, 1, 0)
            for i in range(m):
                q = 1 - i / m * 0.82
                zs = [ax + (z - ax) * q for z in (z0, (z0 + ax) / 2, ax, (z1 + ax) / 2, z1)]
                rise = [1, 0.27, 0, 0.27, 1]
                leaves.append(strip([(s * X, y1 + (y0 - y1) * u * q * q - i * 62 / m, z) for z, u in zip(zs, rise)], 62 / m - (1 if m > 2 else 0), 60))
            part(frame + '__spring' + k, 'Chassis', *leaves, last=2)
            part(frame + '__shackles' + k, 'Chassis', *[rod([(s * (X - 44), y, z), (s * (X + 44), y, z)], 19, 8) for z, y in ((z0, y0), (z1, y0))],
                 *[box(*sorted((s * (X - 40), s * (X + 40))), y1 - 84, y1 + 16, ax + d - 14, ax + d + 14) for d in (-58, 58)], last=0)
    part('Box54__cross', 'Chassis', *[box(-w, w, y - 56, y + 56, z - 36, z + 36) for z, w, y in ((2560, 340, 540), (1060, 405, 604), (100, 428, 604), (-760, 428, 604), (-2060, 428, 604), (-2985, 428, 604))], last=2)
    part('Box54__gussets', 'Chassis', *[sheet([[(s * 420, 688, z), (s * 420, 688, z + t * 150)], [(s * 260, 688, z), (s * 260, 688, z + t * 20)]], 5) for s in both for z, t in ((-2950, 1), (-800, -1), (140, 1))], last=0)
    # engine, gearbox and what is seen of them from below; the shafts, the silencer and its pipe to the game's place of the smoke
    part('Box54__engine', 'Chassis', 'loft([(0,rect2d(250,150,r=30,segs=1)),(300,rect2d(280,210,r=30,segs=1)),(700,rect2d(280,190,r=30,segs=1)),(760,rect2d(330,330,r=120,segs=1)),(860,rect2d(330,330,r=120,segs=1)),(1000,rect2d(210,230,r=40,segs=1)),(1220,rect2d(180,200,r=40,segs=1)),(1260,rect2d(90,90,r=30,segs=1))]) | rot(0,-90,0) | move%s' % pt((0, 470, 2560)), last=1)
    part('Box54__exhaust', 'Chassis', rod([(-190, 640, 2200), (-230, 460, 2050), (-250, 420, 1800), (-300, 410, 1500), (-620, 402, 1390), (-650, 400, 1180)], 24, 8),
         rod([(-650, 400, 700), (-690, 396, 560), (-776, 392, 470), (-812, 390, 420)], 22, 8), last=1)
    part('Box54__silencer', 'Chassis', turned([(0, 0), (70, 6), (78, 20), (78, 460), (70, 474), (0, 480)], (-650, 400, 700), (0, 0, 1), 14), last=2)
    part('Box54__battery', 'Chassis', box(470, 660, 500, 690, 740, 1010), box(452, 478, 480, 700, 740, 1010), last=1)
    part('Prism02__shaft', 'Chassis', rod([(0, 470, 1290), (0, 462, 40)], 42, 10), rod([(0, 462, 40), (0, 465, -1230)], 42, 10),
         *[turned([(0, -44), (62, -34), (62, 34), (0, 44)], p, (0, 0, 1), 8) for p in ((0, 470, 1270), (0, 462, 40), (0, 465, -1200))], last=2)
    part('Prism02__hanger', 'Chassis', box(-120, 120, 520, 560, 10, 70), box(-90, 90, 390, 530, 24, 56), last=0)
    # the axles, about the middle of the lorry
    part('AXIS00__beam', 'Chassis', strip([(x, y, 2196) for x, y in ((-770, 465), (-690, 462), (-600, 392), (-352, 372), (352, 372), (600, 392), (690, 462), (770, 465))], 76, 58), last=2)
    part('AXIS00__steering', 'Chassis', rod([(-700, 420, 2040), (700, 420, 2040)], 17, 7), *[rod([(s * 700, 420, 2040), (s * 740, 440, 2180)], 20, 7) for s in both],
         rod([(-352, 520, 1880), (-430, 450, 1960), (-700, 440, 2090)], 16, 7), last=1)
    part('AXIS01__tube', 'Chassis', rod([(-800, 465, -1409), (-330, 465, -1409), (330, 465, -1409), (800, 465, -1409)], 58, 10), last=2)
    part('AXIS01__case', 'Chassis', turned([(0, -178), (90, -170), (166, -96), (188, 0), (166, 84), (92, 150), (70, 230), (0, 230)], (0, 465, -1409), (0, 0, 1), 18), last=2)
    # the spare wheel's carrier
    part('Box54__carrier', 'Chassis', *[rod([(s * 380, 540, -2420), (s * 380, 520, -2420), (s * 200, 300, -2420), (0, 296, -2420)], 14, 6) for s in both], rod([(0, 296, -2420), (0, 560, -2420)], 20, 8), box(-428, 428, 540, 562, -2452, -2388), last=1)

    # ================= the bed: floor, boards, irons. Box06 has sides, Box06F is flat for the gun
    z0, z1 = BED
    X = 1128.0
    long_ = lod(2, 2, 1, 1)
    for bed in ('Box06', 'Box06F'):
        part(bed + '__floor', 'Wood', sheet([[(x, 1047, z) for x in np.linspace(-1098, 1098, lod(8, 5, 3, 2))] for z in np.linspace(z0 + 30, z1 - 30, lod(10, 6, 4, 2))], 26))
        part(bed + '__edge', 'Wood', *[beam((s * 1108, 1024, z0 + 2), (s * 1108, 1024, z1), 38, 72, long_) for s in both], beam((-1090, 1024, z1 - 18), (1090, 1024, z1 - 18), 36, 72), beam((-1090, 1024, z0 + 20), (1090, 1024, z0 + 20), 36, 72))
        planks = lambda p, q, n=5: [beam((p[0], 1062 + 598 * (i + 0.5) / n, p[1]), (q[0], 1062 + 598 * (i + 0.5) / n, q[1]), OUT if n > 1 else OUT - 2, 598 / n - (5 if n > 1 else 0), long_) for i in range(n)]      # noqa: E731
        n = lod(5, 1, 1, 1)
        joints = lambda p, q: [beam((p[0], 1062 + 598 * i / 5, p[1]), (q[0], 1062 + 598 * i / 5, q[1]), 8, 9) for i in range(1, 5)]      # noqa: E731  (no daylight between the boards)
        part(bed + '__joints', 'Wood', *joints((-X + 30, z1 - 14), (X - 30, z1 - 14)), *([x for s in both for x in joints((s * (X - 14), z0 + 6), (s * (X - 14), z1 - 4))] if bed == 'Box06' else []), last=0)
        if bed == 'Box06':
            part(bed + '__sides', 'Wood', *[x for s in both for x in planks((s * (X - 14), z0 + 6), (s * (X - 14), z1 - 4), n)])
            irons = [z1 - 60, z1 - 1255, (z0 + z1) / 2 - 620, z0 + 66]
            part(bed + '__irons', 'Steel', *[strip([(s * (X + d), y, z) for y, d in ((972, 6), (1010, 18), (1052, 16), (1080, 5), (1300, 5), (1640, 5))], 52, 9, up=(0, 0, 1)) for s in both for z in irons], last=2)
            part(bed + '__barrels', 'Steel', *[rod([(s * (X + 16), 1036, z - 44), (s * (X + 16), 1036, z + 44)], 14, 8) for s in both for z in irons], last=0)
            part(bed + '__ribs', 'Steel', *[strip([(s * (X - 32), y, z) for y in (1064, 1652)], 46, 9, up=(0, 0, 1)) for s in both for z in irons], last=1)
            part(bed + '__bolts', 'Steel', *[bolt((s * (X + 9), 1062 + 598 * (i + 0.5) / 5, z + d), (s, 0, 0)) for s in both for z in irons for i in range(5) for d in (0,)], last=0)
            hooks = c.HOOKS
            part(bed + '__hooks', 'Steel', *[rod([(s * (X - 4), 1262, z), (s * (X + 15), 1262, z), (s * (X + 21), 1259.5, z), (s * (X + 24), 1253, z), (s * (X + 22), 1227, z)], 5, 7) for s in both for z in hooks], last=0)
            # the levers that hold front board and tailgate to the sides
            part(bed + 'O__levers', 'Steel', *[x for s in both for z, t in ((z1 - 30, 1), (z0 + 30, -1)) for x in (
                rod([(s * (X + 8), 1545, z), (s * (X + 26), 1548, z + t * 30), (s * (X + 30), 1560, z + t * 6), (s * (X + 26), 1592, z - t * 120)], 9, 6),
                turned([(24, 0), (24, 12), (10, 18), (0, 18)], (s * X, 1545, z - t * 14), (s, 0, 0), 8))], last=1)
        part(bed + '__front', 'Wood', *planks((-X + 30, z1 - 14), (X - 30, z1 - 14), n))
        part(bed + '__frontirons', 'Steel', *[box(x - 25, x + 25, 985, 1652, z1, z1 + 8) for x in (-980, -340, 340, 980)], last=2)
    part('Mesh01__boards', 'Wood', *[beam((-X + 30, 1062 + 598 * (i + 0.5) / n, z0 + 14), (X - 30, 1062 + 598 * (i + 0.5) / n, z0 + 14), OUT, 598 / n - (5 if n > 1 else 0), 1) for i in range(n)])
    part('Mesh01__joints', 'Wood', *[beam((-X + 30, 1062 + 598 * i / 5, z0 + 14), (X - 30, 1062 + 598 * i / 5, z0 + 14), 8, 9) for i in range(1, 5)], last=0)
    part('Mesh01__irons', 'Steel', *[box(x - 26, x + 26, 985, 1648, z0 - 8, z0) for x in (-980, -330, 330, 980)], *[rod([(x - 44, 1036, z0 - 16), (x + 44, 1036, z0 - 16)], 14, 8) for x in (-980, -330, 330, 980)][:lod(4, 0, 0, 0)], last=2)
    part('Mesh01__ribs', 'Steel', *[box(x - 23, x + 23, 1064, 1652, z0 + 28, z0 + 36) for x in (-980, -330, 330, 980)], last=1)
    part('Mesh01__step', 'Steel', rod([(-560, 1086, z0 - 4), (-560, 1080, z0 - 90), (-860, 1080, z0 - 90), (-860, 1086, z0 - 4)], 10, 6), last=1)
    # what carries the bed
    part('Box24__bearers', 'Wood', *[beam((s * 430, 792, z0 + 200), (s * 430, 792, z1), 62, 196, 1) for s in both], last=2)
    part('Box24__clamps', 'Chassis', *[box(*sorted((s * 396, s * 466)), 520, 890, z - 24, z + 24) for s in both for z in (420, -560, -2240, -2800)], last=1)
    part('Box25__cross', 'Wood', *[beam((-1086, 940, z), (1086, 940, z), 76, 96, 1) for z in (640, 130, -390, -800, -2010, -2480, -2960)], last=2)
    part('Box25__straps', 'Steel', *[rod([(s * 466, 740, z), (s * 1060, 900, z)], 14, 6) for s in both for z in (130, -390, -2480)], last=1)

    # ---- boxes at the sides: lockers on the left, the fuel tank and a can on the right; tool boxes at the rear
    def chest(name, x0, x1, y0, y1, z0, z1, mat, doors, s):
        part(name + '__box', mat, 'box(%s,%s,%s,at=%s)' % (f(z1 - z0), f(x1 - x0), f(y1 - y0), pt(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))) + (' | bevel(all,12)' if L == 0 else ''))
        out = x1 if s > 0 else x0
        fit = []
        if doors:
            w = (z1 - z0) / doors
            for k in range(doors):
                za, zb = z0 + w * k + 22, z0 + w * (k + 1) - 22
                fit.append(box(*sorted((out, out + s * 9)), y0 + 26, y1 - 24, za, zb))
            part(name + '__doors', mat, *fit, last=1)
            fit = []
            for k in range(doors):
                za, zb = z0 + w * k + 22, z0 + w * (k + 1) - 22
                fit += [box(*sorted((out + s * 8, out + s * 20)), (y0 + y1) / 2 + 40, (y0 + y1) / 2 + 100, (za + zb) / 2 - 20, (za + zb) / 2 + 20), rod([(out + s * 14, y0 + 40, za + 60), (out + s * 14, y0 + 40, za + 130)], 9, 6), rod([(out + s * 14, y0 + 40, zb - 130), (out + s * 14, y0 + 40, zb - 60)], 9, 6)]
            part(name + '__latches', 'Steel', *fit, last=0)
    chest('Box07', -1050, -500, 500, 860, -310, 660, 'Paint', 2, -1)
    part('Box53__tank', 'Paint', 'extrude2d(rect2d(%s,%s,r=70,segs=%d),0,620) | rot(90,0,90) | move%s' % (f(350), f(520), lod(4, 2, 1, 1), pt((775, 690, 20))))
    part('Box53__straps', 'Steel', *['extrude2d(rect2d(%s,%s,r=74,segs=%d),0,40) | rot(90,0,90) | move%s' % (f(360), f(530), lod(4, 2, 1, 1), pt((775, 690, z))) for z in (120, 500)], last=1)
    part('Box53__filler', 'Steel', turned([(40, -20), (40, 34), (50, 34), (50, 56), (40, 62), (0, 64)], (935, 830, 560), (0.55, 0.835, 0), 12), last=1)
    can = 'loft([(0,rect2d(300,150,r=24)),(385,rect2d(300,150,r=24)),(430,rect2d(250,130,r=20))]) | move%s' % pt((925, 505, -160))
    part('Box53__can', 'Paint', can, last=2)
    part('Box53__cantop', 'Paint', *[rod([(925 + x, 930, -240), (925 + x, 962, -225), (925 + x, 962, -120), (925 + x, 930, -100)], 9, 6) for x in (-40, 0, 40)], turned([(24, 0), (24, 36), (30, 38), (30, 50), (0, 52)], (925, 925, -52), (0, 0.8, 0.6), 10), last=0)
    part('Box53__tray', 'Chassis', box(820, 1032, 488, 508, -330, 10), box(1024, 1032, 500, 640, -330, 10), *[box(820, 1032, 500, 640, z - 4, z + 4) for z in (-328, 8)], last=1)
    part('Box53__hangers', 'Chassis', *[strip([(1036, 520, z), (1036, 500, z), (520, 500, z), (450, 640, z)], 46, 8, up=(0, 0, 1)) for z in (100, 520, -160)], last=1)
    for name, s in (('Box30', -1), ('Box45', 1)):
        chest(name, *sorted((s * 500, s * 1050)), 700, 985, -3000, -2620, 'Wood', 0, s)
        part(name + '__lid', 'Steel', *[box(*sorted((s * x, s * (x + 40))), 716, 960, -3010, -3000) for x in (560, 950)], box(*sorted((s * 740, s * 820)), 880, 950, -3014, -3000), last=1)
    part('SPZtka01__plate', 'Plate', cutter_end([(-1014, 862), (-538, 862), (-538, 976), (-1014, 976)], -3020, -3015), last=2)
    part('Box45__lamp', 'Black', turned([(0, -40), (42, -36), (46, 0), (46, 14), (0, 14)], (640, 760, -3020), (0, 0, -1), 12), last=2)
    part('Box45__tail', 'Red', turned([(38, 10), (36, 20), (22, 26), (0, 28)], (640, 760, -3020), (0, 0, -1), 12), last=2)
    part('Box30__sign', 'Black', cutter_end([(-900, 740), (-700, 740), (-700, 850), (-900, 850)], -3016, -3010), last=1)
    part('Box54__hitch', 'Steel', rod([(0, 604, -2990), (0, 604, -3060)], 34, 10), rod([(0, 640, -3060), (0, 660, -3120), (0, 604, -3150), (0, 552, -3110), (0, 566, -3064)], 17, 7), last=1)

    # ================= bows and canvas
    zb = np.linspace(z0 + 55, z1 - 45, 5)

    def hoop(z, inset, low, n, sag=0.0, belly=0.0, drawn=0.0):
        """The canvas's outline at z from the right hem over the top."""
        t = np.linspace(0, 1, 30)
        wall = np.stack((np.full(30, 1164.0) - 40 * t ** 2 + belly * np.sin(np.pi * t), low + (2280 - low) * t), 1)
        u = np.linspace(0, np.pi / 2, 60)[1:]
        roof = np.stack((1124 * np.cos(u).clip(0) ** (2 / 3.3), 2280 + (505 - sag) * np.sin(u) ** (2 / 3.3)), 1)
        roof[:, 1] += 15 * (1 - (roof[:, 0] / 1124) ** 2)
        q = np.vstack((wall, roof))
        fine = [[np.interp(low + d, wall[:, 1], wall[:, 0]), low + d] for d in ((c.EYE, 85) if L == 0 else ())]      # the hem is drawn in at the eyelets
        q = c.even(q, n, 90)
        q = np.vstack((q[:1], *fine, q[1:]))
        q[:, 0] -= 8 * drawn * np.exp(-(q[:, 1] - low) / 60)
        q[:, 0] -= inset * np.clip(q[:, 0] / 300, 0, 1)
        q[:, 1] -= inset * np.clip((q[:, 1] - 2000) / 500, 0, 1)
        q = np.vstack((q, (q * (-1, 1))[-2::-1]))
        return np.stack((q[:, 0], q[:, 1], np.full(len(q), z)), 1)

    def bow(z, n):
        """The hoop under it, upright inside the boards."""
        u = np.linspace(0, np.pi / 2, 90)
        q = c.even(np.stack((1080 * np.cos(u).clip(0) ** (2 / 3.3), 2255 + 505 * np.sin(u) ** (2 / 3.3)), 1), n, 90)
        q = np.vstack((q, (q * (-1, 1))[-2::-1]))
        return np.stack((q[:, 0], q[:, 1], np.full(len(q), z)), 1)
    zs, phase = [], []
    m = lod(5, 3, 2, 1)
    for i in range(4):
        for k in range(m):
            zs.append(zb[i] + (zb[i + 1] - zb[i]) * k / m)
            phase.append(np.sin(np.pi * k / m) ** 0.8 if k else 0)
    zs = [z0 - 2] + zs + [zb[-1], z1 + 28]
    phase = [0] + phase + [0, 0]
    nh = lod(14, 10, 7, 5)
    if L == 0:                                                              # rows at the eyelets, between them, and at the bows
        k = np.interp(np.arange(0, len(c.EYES) - 0.9, 1 / 6), np.arange(len(c.EYES)), c.EYES)
        zs = np.array(sorted({z0 - 2.0, z1 + 28.0, *k, *[z for z in zb if abs(k - z).min() > 25]}))
        u = np.interp(zs, zb, np.arange(5)) % 1
        phase = np.sin(np.pi * u) ** 0.8
        rows = [hoop(z, 0, c.hem(z), nh, 48 * p, -5 * p, c.drawn(z)) for z, p in zip(zs, phase)]
    else:
        rows = [hoop(z, 0, c.HEM + 9, nh, 48 * p, -5 * p) for z, p in zip(zs, phase)]
    hem = rows[0] * (0.955, 1, 1) + a((0, -22, 0)) * (rows[0][:, 1:2] > 2300)            # turned in at the rear, where the flap is rolled up
    skin_ = c.pushed(a(rows), -3)
    part('Box15__canvas', 'Canvas', sheet(np.concatenate(([hem], skin_)) if L < 2 else skin_, 5))
    g = rows[-1]
    ins = [(p[0], p[1]) for p in g[::lod(1, 1, 1, 1)]]
    part('Box15__front', 'Canvas', 'yz([%s],%s,%s)' % (','.join('(%s,%s)' % (f(-x), f(y)) for x, y in ins), f(z1 + 24), f(z1 + 29)))
    # the rear flap rolled up under the last bow, its straps; the side strips drawn back
    q = [(x, 2700 - 60 * (abs(x) / 950) ** 4, z0 + 60) for x in np.linspace(-985, 985, lod(9, 6, 4, 2))]
    part('Box15__roll', 'Canvas', rod(q, 62, 9), last=2)
    part('Box15__rollstraps', 'Rope', *[band([(x + 0, 2700 + 68 * np.sin(t), z0 + 60 + 68 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)], 34, 5, (1, 0, 0), True) for x in (-700, -240, 240, 700)], last=0)
    # the hem's rope, from eyelet to hook
    if L < 2:
        def rope(P):
            """Three strands, laid round each other."""
            if L:
                return rod(P, 6, 4)
            far = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
            lobes = [(r * np.cos(t), r * np.sin(t)) for t, r in zip(np.radians(np.arange(6) * 60), (6.6, 4.5) * 3)]
            return 'sweep([%s],%s,twist=%.1f)' % (','.join('(%.2f,%.2f)' % q for q in lobes), pts(P), far / 40 * 360)
        ropes = [p * (s, 1, 1) for s in both for p in (c.lacing() if L == 0 else c.lacing(low=lambda z: c.HEM + 9, out=lambda z, y: 1163.5, step=22.0))]
        if L == 0:                                                          # it begins with a knot at the first eyelet, its end hangs down
            y, z = c.hem(c.EYES[0]) + c.EYE, c.EYES[0]
            x = c.cloth(z, y)
            for s in both:
                t = np.linspace(0, 1, 16)
                ropes.append(np.stack((s * (x + 14 - 5 * np.sin(np.pi * t * 0.5)), y - 4 - 118 * t, z + 5 + 14 * np.sin(2.4 * t)), 1))
            part('Box15__knots', 'Rope', *[q for s in both for q in (loop([(s * (x + 9 + 3 * np.sin(2 * u)), y + 9 * np.cos(u), z + 9 * np.sin(u)) for u in np.linspace(0, 2 * np.pi, 12, endpoint=False)], 6.2, 6),
                                                                     rod([(s * (x + 8), y - 13, z - 6), (s * (x + 18), y, z), (s * (x + 8), y + 13, z + 6)], 6.2, 6))], last=0)
            eyes = [((s * c.cloth(z, c.hem(z) + c.EYE), c.hem(z) + c.EYE, z), (s, 0, 0)) for s in both for z in c.EYES] + [((x, c.HEM + c.EYE, 719), (0, 0, 1)) for x in c.FRONT_EYES]
            part('Box15__eyes', 'Steel', *[turned([(9, 0.5), (9.5, 3.5), (13, 5), (17, 3.5), (18.5, -1)], p, to, 12, exactly=12) for p, to in eyes], last=0)
            part('Box15__holes', 'Black', *[turned([(0, 1.6), (10, 1.6), (10, -2), (0, -2)], p, to, 8, exactly=8) for p, to in eyes], last=0)
            part('Box15__fronthooks', 'Steel', *[rod([(x, 1262, z1 - 4), (x, 1260, z1 + 24), (x, 1228, z1 + 20)], 5, 4) for x in c.FRONT_HOOKS], last=0)
        part('Box15__rope', 'Rope', *[rope(p) for p in ropes], *[rod(p, 6, 4) for p in c.front_lacing(lod(16.0, 45.0, 0, 0))], last=1)      # (those between bed and cab are hardly seen)
    part('Loft12__bows', 'Steel', *[rod(np.vstack(([[1080, 1066, z]], bow(z, lod(6, 5, 4, 3)), [[-1080, 1066, z]])), 16, 5 if L == 0 else 4) for z in zb], last=2)
    part('Loft12__laths', 'Wood', *[strip([(x, 2735 - (36 if abs(x) > 300 else 0), z) for z in (zb[0], zb[2], zb[-1])], 14, 52) for x in (-560, 0, 560)], last=1)

    # ================= inside the cab: lining with the same openings, floor, firewall, dashboard
    N = c.skin(772, 1652, lod(13, 9, 8, 6), lod(11, 8, 7, 5))
    part('Object01__lining', 'Inside', sheet(c.pushed(N, lod(-28, -28, -40, -40)), 8) + doors + ' | cut(_screen)', last=2)
    part('Object01__back', 'Inside', 'yz([%s],771,777)' % ','.join('(%s,%s)' % (f(-p[0] * 0.965), f(p[1] - 26 * (p[1] > 1900))) for p in end[::lod(3, 5, 7, 10)]) + ' | cut(%s)' % cutter_end(outline(c.BACKLIGHT, 2), 600, 860), last=2)
    part('Object01__kick', 'Inside', *[sheet([[(s * (c.side_x(z, y) - 34), y, z) for y in lod((706, 950, 1200, 1452), (706, 1100, 1452), (706, 1452), (706, 1452))]
                                              for z in np.linspace(1600, 1990, lod(4, 3, 2, 2))], 5) for s in both], last=2)
    part('Object01__floor', 'Black', sheet([[(x * w, y, z) for x in lod((-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 1), (-1, 1))] for z, y, w in ((772, 712, 836), (1240, 712, 760), (1700, 712, 655), (1990, 930, 575))], 6))
    part('Object01__firewall', 'Black', sheet([[(x * w, y, 1986) for x in (-1, 0, 1)] for y, w in ((900, 580), (1200, 600), (1470, 420))], 6), last=2)
    part('Object01__fuses', 'Black', box(120, 330, 1240, 1340, 1940, 1984), last=0)
    part('Box08__tunnel', 'Inside', 'loft([(0,rect2d(250,330,r=60,segs=2)),(330,rect2d(270,430,r=70,segs=2)),(700,rect2d(330,620,r=80,segs=2))]) | rot(0,90,0) | rot(0,0,0) | move%s' % pt((0, 700, 1290)) if L < 1 else box(-140, 140, 700, 940, 1290, 1980), last=2)
    part('Box08__plate', 'Steel', box(-86, 86, 862, 872, 1330, 1470), last=0)
    # the dashboard: a pressed steel panel under the windscreen, the instruments in front of the driver, a glove box
    def dash(x, y, z):
        return (x, y, z + 46 * (1 - (x / 690) ** 2) if z > 1600 else z)
    D = [[dash(x, y, z) for x in np.linspace(-w, w, lod(9, 5, 3, 3))] for y, z, w in lod(((1506, 1690, 670), (1494, 1610, 676), (1476, 1586, 680), (1440, 1580, 684), (1300, 1594, 680), (1284, 1612, 672)), *[((1506, 1690, 670), (1494, 1610, 676), (1476, 1586, 680), (1300, 1594, 680))] * 2, ((1506, 1690, 670), (1300, 1594, 680)))]
    part('palubka__panel', 'Inside', sheet(D, 5), last=2)
    part('palubka__cluster', 'Dial', *[turned([(0, 10), (r - 5, 10), (r - 4, 15), (r, 15), (r + 1, -4)], (x, y, 1584), (0, 0, -1), 16) for x, y, r in ((-472, 1388, 54), (-300, 1388, 54), (-386, 1330, 26))], last=0)
    part('palubka__knobs', 'Black', *[turned([(4, -4), (4, 20), (12, 22), (11, 32), (0, 34)], (x, y, 1584), (0, 0, -1), 6, exactly=6) for x, y in ((-180, 1420), (-180, 1350), (-120, 1420), (-120, 1350), (-60, 1385), (60, 1385))], last=0)
    part('palubka__glovebox', 'Inside', box(210, 560, 1316, 1448, 1570, 1582), last=1)
    part('palubka__lock', 'Chrome', turned([(14, 0), (14, 8), (0, 10)], (385, 1430, 1570), (0, 0, -1), 8), last=0)
    part('palubka__grab', 'Black', rod([(600, 1450, 1586), (600, 1450, 1540), (600, 1330, 1540), (600, 1330, 1588)], 9, 6), last=0)
    part('palubka__header', 'Inside', *[box(s * 330 - 60, s * 330 + 60, 1912, 1962, 1470, 1520) for s in both], last=0)      # the wipers' motors
    # the column, from the wheel to the floor
    part('palubka__column', 'Black', rod([(-391, 1396, 1466), (-391, 1230, 1830), (-391, 1130, 2000)], 24, 10), last=1)
    part('palubka__bracket', 'Black', box(-450, -332, 1296, 1318, 1590, 1700), last=0)
    part('sajtr__lever', 'Steel', rod([(-10, 860, 1400), (-14, 1000, 1396), (-70, 1130, 1370), (-88, 1206, 1352)], 9, 7), rod([(66, 850, 1360), (70, 1000, 1330), (74, 1090, 1300)], 11, 7), last=1)
    part('sajtr__knob', 'Black', 'sphere(25,segs=%d,rings=%d) | move%s' % (seg(12), 7, pt((-89, 1218, 1349))), rod([(74, 1080, 1303), (77, 1160, 1277)], 15, 8), last=1)
    part('sajtr__boot', 'Rubber', turned([(62, -6), (56, 6), (44, 12), (42, 22), (28, 28), (14, 56), (0, 58)], (-8, 866, 1400), (0, 1, 0), 12), last=0)
    for name, x, y in (('pedals', -507, 0), ('pedals04', -326, 0), ('pedals03', -230, 0)):
        part(name + '__arm', 'Black', rod([(x, 820, 1900), (x, 790, 1800), (x, 850, 1716)], 10, 6), 'box(16,72,84,at=(0,0,0)) | bevel(all,3) | rot(0,-38,0) | move%s' % pt((x, 862, 1706)) if L == 0 else box(x - 36, x + 36, 826, 896, 1692, 1716), last=1)

    # ---- one seat across the cab: cushion with pipes, on a wooden box
    def pad(name, prof, x0, x1, pipes):
        """A cushion: the outline (z, y) drawn out from x0 to x1, with pipes sewn in at the near level."""
        if L > 1:
            return 'side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in prof), f(-x1), f(-x0))
        n = pipes * 4 + 1 if L == 0 else 5
        P = a(prof, float)
        mid = P.mean(0)
        rows = []
        for u in np.linspace(0, 1, n):
            r = 1.0
            if L == 0:
                r = 1 - 0.024 * abs(np.cos(u * pipes * np.pi)) ** 3
            k = 1 - 0.16 * (abs(2 * u - 1) ** 14) if L < 2 else 1
            q = mid + (P - mid) * r * k
            rows.append([(x0 + (x1 - x0) * u, y, z) for z, y in q])
        return 'sheet([%s],t=1,closed=true)' % ','.join(pts(r) for r in rows)
    cushion = [(772, 940), (770, 1006), (800, 1026), (960, 1024), (1150, 1034), (1212, 1024), (1232, 990), (1228, 940), (1000, 934)]
    back = [(792, 1000), (870, 1000), (886, 1040), (872, 1200), (852, 1400), (840, 1470), (815, 1486), (788, 1476), (780, 1300)]
    if L > 1:
        cushion, back = cushion[::2], back[::2]
    for name, prof in (('Mesh02__cushion', cushion), ('Line02__back', back)):
        prof = prof[::-1]
        for i, (x0, x1) in enumerate(((-770, 0), (4, 770)) if L < 2 else ((-770, 770),)):
            part(name + 'ab'[i], 'Seat', pad(name, prof, x0, x1, 4), *['side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in a(prof).mean(0) + (a(prof) - a(prof).mean(0)) * 0.77), f(-x - 1), f(-x + 1)) for x in ((x0 + 6, x1 - 6) if L < 2 else ())], last=2 if i or L > 1 else 3)
    part('Object02__box', 'Inside', box(-760, 760, 714, 938, 780, 1196), last=2)

    # ================= about their own frames: the wheels (outside to the left) and the steering wheel
    o_ = (-1, 0, 0)
    half = [(258, 70), (272, 81), (302, 92), (350, 98), (400, 96), (436, 89), (456, 79), (463, 66), (465, 30)]
    prof = half + [(r, -w) for r, w in half[::-1]]
    if L:
        small = lod(0, [(258, 70), (300, 92), (398, 96), (452, 82), (464, 60)], [(258, 70), (350, 98), (464, 66)], [(258, 80), (464, 70)])
        prof = small + [(r, -w) for r, w in small[::-1]]
    sides = lod(30, 20, 13, 10)

    def tyre_at(off, prof=prof):
        return turned([(r, w + off) for r, w in prof + prof[:1]], (0, 0, 0), o_, exactly=sides)

    def rim_at(off, out):
        """The pressed wheel: flange, well, and the disc bulging to `out`."""
        flange = [(262, 74), (280, 82), (283, 76), (272, 66), (256, 58), (250, 30), (250, -30), (256, -58), (272, -66), (283, -76), (280, -82), (262, -74), (244, -30), (244, 30), (262, 74)]
        if L or out:                                                        # (the inner one is hardly seen)
            flange = [(262, 74), (283, 78), (254, 40), (254, -40), (283, -78), (262, -74), (244, -36), (244, 36), (262, 74)]
        return turned([(r, w + off) for r, w in flange], (0, 0, 0), o_, exactly=sides)

    def disc_at(off, dish, holes=True):
        """dish > 0: the disc bulges out (front), < 0: in (the outer wheel of the rear axle)."""
        P = [(250, 0.0), (238, 0.10), (212, 0.42), (178, 0.80), (150, 0.97), (138, 1.0), (0, 1.0)]
        if L > 1 or not holes:
            P = [(250 if L < 2 else 266, 0.0), (178, 0.80), (138, 1.0), (0, 1.0)]      # far off there is no rim: the disc reaches into the tyre
        if L > 2:
            P = P[:1] + P[2:]
        base = 14 * np.sign(dish)
        face_ = [(r, off + base + dish * d) for r, d in P]
        q = face_[::-1] + [(r, w - 8) for r, w in face_]
        e = turned(q, (0, 0, 0), o_, exactly=lod(24, 16, 13, 10))
        if L == 0 and holes:                                                # six holes for the hand
            hole = '[%s]' % ','.join('(%s,%s)' % (f(40 * np.cos(t)), f(202 + 25 * np.sin(t))) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False))
            e += ' | cut(union([%s]))' % ','.join('side(%s,-260,260) | rot(0,%d,0)' % (hole, 60 * k) for k in range(6))
        return e

    def nuts(w, r=106, n=6, h=26):
        return [turned([(0, h), (13, h - 3), (17, -2)], (-w, r * np.cos(t), r * np.sin(t)), o_, 6, exactly=6) for t in np.radians(np.arange(n) * 360 / n + 30)]

    part('FWHEEL__tire', 'Rubber', tyre_at(0))
    part('FWHEEL__rim', 'Paint', rim_at(0, 0), last=1)
    part('FWHEEL__disc', 'Paint', disc_at(0, 78))
    part('FWHEEL__hub', 'Paint', turned([(84, 88), (80, 116), (66, 126), (44, 130), (40, 152), (0, 154)], (0, 0, 0), o_, 12), last=1)
    part('FWHEEL__nuts', 'Steel', *nuts(92), last=0)
    part('FWHEEL__drum', 'Chassis', turned([(0, -30), (205, -30), (212, -40), (212, -108), (224, -112), (224, -122), (0, -122)], (0, 0, 0), o_, 14), last=1)
    for i, off in ((0, 135), (1, -135)):
        part('RWHEEL__tire' + 'oi'[i], 'Rubber', tyre_at(off, prof if not i or L else half[::2] + [(r, -w) for r, w in half[::-2]]))
        part('RWHEEL__rim' + 'oi'[i], 'Paint', rim_at(off, i), last=1)
    part('RWHEEL__disco', 'Paint', disc_at(135, -100))
    part('RWHEEL__disci', 'Paint', disc_at(-135, 100, False), last=1)
    part('RWHEEL__hub', 'Paint', turned([(96, 18), (92, 52), (76, 60), (72, 116), (60, 126), (0, 128)], (0, 0, 0), o_, 12), last=2)
    part('RWHEEL__nuts', 'Steel', *nuts(20), *[bolt((-126, 50 * np.cos(t), 50 * np.sin(t)), o_, 8, 7) for t in np.radians(np.arange(8) * 45)], last=0)
    part('RWHEEL__drum', 'Chassis', turned([(0, -130), (208, -130), (214, -142), (214, -232), (226, -236), (226, -248), (0, -248)], (0, 0, 0), o_, 14), last=1)
    n = lod(32, 20, 12, 8)
    u = np.linspace(0, 2 * np.pi, n, endpoint=False)
    part('SWHEEL__rim', 'Black', 'sweep(circle2d(13,segs=%d),%s,closed=true)' % (lod(8, 5, 4, 3), pts([(200 * np.sin(t), 200 * np.cos(t), 0) for t in u])))
    part('SWHEEL__spokes', 'Black', *[rod([(r * np.sin(t), r * np.cos(t), z) for r, z in ((26, 34), (80, 28), (150, 8), (198, 0))], 10, 6) for t in np.radians((0, 120, 240))], last=2)
    part('SWHEEL__hub', 'Black', turned([(0, -18), (20, -17), (24, -12), (40, -8), (46, 6), (46, 44), (30, 62), (0, 62)][::-1], (0, 0, 0), (0, 0, 1), 16), last=2)
