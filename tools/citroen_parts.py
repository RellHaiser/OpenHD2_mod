"""The outside of the Citroen 11 (tools/citroen_source.py has the curves and the helpers, and explains the axes)."""
import numpy as np


def parts(c, L, let, part, both):
    box, rod, strip, turned, sheet, cutter, cutter_end, outline, on_side, on_end, f, pt, pts = (
        c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.outline, c.on_side, c.on_end, c.f, c.pt, c.pts)
    loop, bead, spaced, taper = c.loop, c.bead, c.spaced, c.taper
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731

    def shell(G, t):
        """A skin t thick whose outside is the net G."""
        return sheet(c.pushed(G, -t / 2), t)

    def band(P, wide, thick, up, closed=False):
        """A flat strip lying across `up`."""
        return 'sweep(rect2d(%s,%s),%s,%sup=(%.3f,%.3f,%.3f))' % (f(wide), f(thick), pts(P), 'closed=true,' if closed else '', up[2], -up[0], up[1])

    # ================= the body: one skin, its openings, the gaps between its panels and what fills them
    G = c.skin(1815, -2130, lod(76, 40, 20, 14), lod(23, 14, 10, 8))
    gap = lod(3, 3, -2, -3)                                                 # far away the doors close without a gap: it would be a line of daylight
    let('_doorsR', cutter(outline(c.FRONT_DOOR, gap), 450, 900))
    let('_doorsL', cutter(outline(c.FRONT_DOOR, gap), -900, -450))
    let('_reardoorsR', cutter(outline(c.REAR_DOOR, gap), 450, 900))
    let('_reardoorsL', cutter(outline(c.REAR_DOOR, gap), -900, -450))
    let('_screen', cutter_end(outline(c.SCREEN), 200, 760))
    let('_back', cutter_end(outline(c.BACKLIGHT), -1900, -1200))
    let('_arches', 'cyl(390,1800,segs=%d,axis="y",at=(-1600,0,318)) | cut(box(900,1000,900,at=(-1600,0,318)))' % lod(48, 24, 14, 8))
    openings = ''.join(' | cut(%s)' % x for x in ('_doorsR', '_doorsL', '_reardoorsR', '_reardoorsL', '_screen', '_back'))
    gaps = ''
    if L == 0:                                                              # near by the gaps are real, 4 mm wide, with something dark behind; from the next level on they are paint
        path = c.spline([(z, y, 0) for z, y in c.BONNET], 46)[:, :2]
        lid = c.spline([(x, y, 0) for x, y in [(-x, y) for x, y in c.LID[:0:-1]] + c.LID], 70)[:, :2]
        q = c.spaced(outline(c.VENT), 40, True)
        let('_gapbonnet', cutter(c.stroke(path, 4), -900, 900))
        let('_backbonnet', cutter(c.stroke(path, 26), -900, 900))
        let('_gaplid', cutter_end(c.stroke(lid, 4), -2200, -1560))
        let('_backlid', cutter_end(c.stroke(lid, 26), -2200, -1560))
        let('_gapvent', '%s | cut(%s)' % (c.cutter_top(outline(c.VENT, 2), 950, 1100), c.cutter_top(outline(c.VENT, -2), 940, 1110)))
        let('_backvent', '%s | cut(%s)' % (c.cutter_top(outline(c.VENT, 13), 950, 1100), c.cutter_top(outline(c.VENT, -13), 940, 1110)))
        names = ['bonnet', 'lid', 'vent']
        for i, o in enumerate(c.FLAPS):
            let('_gapflap%d' % i, '%s | cut(%s)' % (cutter(outline(o, 2), -900, 900), cutter(outline(o, -2), -910, 910)))
            let('_backflap%d' % i, '%s | cut(%s)' % (cutter(outline(o, 13), -900, 900), cutter(outline(o, -13), -910, 910)))
            names.append('flap%d' % i)
        gaps = ''.join(' | cut(_gap%s)' % n for n in names)
        let('_liner', sheet(c.pushed(c.skin(1790, -2110, 44, 16), -14), 3))
        part('telo__seams', 'Black', *['_liner | intersect(_back%s)' % n for n in names])
    part('telo__skin', 'Paint', shell(G, lod(12, 6, 6, 6)) + openings + gaps + ' | cut(_arches)')

    mid = G[:, G.shape[1] // 2, 2]
    near = np.flatnonzero((mid > -1500) & (mid < 760))
    D = G[max(near[0] - 1, 0):near[-1] + 2]
    let('_thick', shell(D, lod(26, 26, 24, 20)))
    let('_lip', sheet(c.pushed(c.skin(760, -1500, lod(26, 18, 10, 6), lod(16, 11, 7, 5)), -16), 3))
    E = c.skin(700, -1330, lod(28, 16, 9, 6), lod(16, 11, 7, 5))
    let('_inner', sheet(c.pushed(E, -29), 6))
    if L == 0:
        let('_pocket', sheet(c.pushed(E, -42), 4))
    lips = []
    for s, side in ((1, 'R'), (-1, 'L')):
        for (o, w, name) in ((c.FRONT_DOOR, c.FRONT_WINDOW, {1: 'DOOR01', -1: 'DOOR00'}[s]), (c.REAR_DOOR, c.REAR_WINDOW, {1: 'DOOR02', -1: 'DOOR03'}[s])):
            lo, hi = (450, 900) if s > 0 else (-900, -450)
            front = o is c.FRONT_DOOR
            part(name + '__panel', 'Paint', '_thick | intersect(%s) | cut(%s)' % (cutter(outline(o), lo, hi), cutter(outline(w), lo - 50, hi + 50)))
            part(name + '__card', 'Cloth', '_inner | intersect(%s) | cut(%s)' % (cutter(outline(o, -6), lo, hi), cutter(outline(w, 1.5), lo - 50, hi + 50)), last=2)
            # a lip behind the door's edge, so that no daylight comes through the gap
            lips.append('_lip | intersect(%s) | cut(%s)' % (cutter(outline(o, 14), lo, hi), cutter(outline(o, -8), lo - 50, hi + 50)))
            pane = {'DOOR00': 'Object06', 'DOOR01': 'Object020', 'DOOR02': 'Object04', 'DOOR03': 'Object05'}[name]
            if L == 0:                                                     # the panes are the same at every distance
                P = sheet(c.pushed(c.skin(640, -1300, 20, 12), -20), 3)
                part(pane + '__pane', 'Glass', P + ' | intersect(%s)' % cutter(outline(w, 5), lo, hi))
            # the window's frame: a moulding outside, the rubber against the pane, a wooden one inside
            n = a((s, 0.10, 0))
            ring = spaced(outline(w, 7), lod(70, 110, 200, 200), True)
            part(name + '__frame', 'Paint', bead(on_side(ring, 0, s), ((-6, -3), (6, -3), (6, 2), (3, 5), (-3, 5), (-6, 2)) if L == 0 else ((-6, -3), (6, -3), (0, 5)), n, True), last=1)
            ring = spaced(outline(w, 1), 80, True)
            part(name + '__rubber', 'Black', loop([(s * (c.side_x(z, y) - 13), y, z) for z, y in ring], 5, 5), last=0)
            ring = spaced(outline(w, 9), 70, True)
            part(name + '__wood', 'Wood', bead([(s * (c.side_x(z, y) - 32), y, z) for z, y in ring], ((-10, -3), (10, -3), (9, 3), (4, 6), (-6, 6), (-10, 3)), -n, True), last=0)
            # outside: the handle on its rosette
            zh, yh, to = (402, 893, -1) if front else (-1112, 888, 1)
            x = c.side_x(zh, yh)
            part(name + '__handle', 'Chrome', rod([(s * (x - 6), yh, zh), (s * (x + 42), yh, zh)], 9.5, 12),
                 taper([(s * (x + 36), yh + 2, zh - to * 11), (s * (x + 38), yh + 3, zh + to * 10), (s * (x + 42), yh + 1, zh + to * 42), (s * (x + 45), yh - 5, zh + to * 74), (s * (x + 42), yh - 13, zh + to * 100)],
                       ((11, 9), (11, 9), (8, 6), (6.5, 5), (5, 4)), n=10), last=1)
            part(name + '__boss', 'Chrome', turned([(0, -4), (21, -4), (21, 3), (17, 7), (15, 13), (12, 16), (0, 16)], (s * x, yh, zh), (s, 0, 0), 20), last=0)
            if L == 0:
                # inside: rosettes, the curved lever, the window's crank with its wooden knob, a pocket with a drawn edge
                zi, yi, zc = (330, 820, 110) if front else (-1010, 820, -800)
                xi, xc = c.side_x(zi, yi) - 32, c.side_x(zc, 800) - 32
                plate = [(0, -2), (21, -2), (21, 3), (15, 8), (11, 20), (0, 20)]
                part(name + '__inside', 'Chrome', turned(plate, (s * xi, yi, zi), (-s, 0, 0), 14), turned(plate, (s * xc, 800, zc), (-s, 0, 0), 14),
                     taper([(s * (xi - 18), yi + 8, zi - to * 6), (s * (xi - 21), yi - 2, zi + to * 14), (s * (xi - 24), yi - 24, zi + to * 38), (s * (xi - 24), yi - 52, zi + to * 58), (s * (xi - 20), yi - 74, zi + to * 66)],
                           ((9, 7), (8, 6), (6.5, 5), (5.5, 4.5), (4, 4)), (s, 0.01, 0), 8),
                     taper([(s * (xc - 17), 792, zc - 1), (s * (xc - 18), 826, zc + 4), (s * (xc - 19), 872, zc + 9)], ((8, 4), (5.5, 3.5), (7, 4)), (0, 0.1, 1), 8),
                     rod([(s * (xc - 16), 868, zc + 9), (s * (xc - 30), 868, zc + 9)], 4, 6))
                part(name + '__knob', 'Wood', turned([(0, 0), (8, 0), (10, 5), (10, 14), (7, 20), (0, 22)], (s * (xc - 26), 868, zc + 9), (-s, 0, 0), 12))
                bag = ([(-250, 400), (-250, 585), (300, 585), (400, 400)], (30, 14, 14, 60)) if front else ([(-440, 400), (-440, 585), (-990, 585), (-1010, 480), (-930, 400)], (30, 14, 14, 40, 60))
                part(name + '__pocket', 'Cloth', '_pocket | intersect(%s)' % cutter(outline(bag), lo, hi))
                top = spaced([(bag[0][1][0], 585), (bag[0][2][0], 585)], 60)
                part(name + '__piping', 'Cloth', rod([(s * (c.side_x(z, y) - 43), y, z) for z, y in top], 5, 6),
                     loop([(s * (c.side_x(z, y) - 35), y, z) for z, y in spaced(outline(o, -16), 70, True, 14)], 5, 5))
    part('Mesh03__lip', 'Black', *lips, last=1)
    # the hinges: three knuckles on a pin, a leaf on each side
    pins, leaves = [], []
    for s in both:
        for y in (1075, 545):
            x = c.side_x(-368, y)
            if L == 0:
                pins += [turned([(0, 0), (9, 0), (9, 20), (0, 20)], (s * (x + 7), y - 33 + 22.7 * k, -368.5), (0, 1, 0), 12) for k in range(3)]
                pins.append(turned([(0, 0), (5.5, 0), (5.5, 74), (0, 76)], (s * (x + 7), y - 37, -368.5), (0, 1, 0), 8))
                leaves += [box(*sorted((s * (x - 6), s * (x + 2.6))), y - 33, y + 33, *z) for z in ((-404, -378), (-358, -332))]
            else:
                pins.append(box(*sorted((s * (x - 12), s * (x + 14))), y - 33, y + 33, -378, -359))
    part('telo__hinges', 'Black', *pins, last=1)
    if leaves:
        part('telo__leaves', 'Paint', *leaves)

    # ---- the gutter over the doors, running down in front to the scuttle
    rail = [(462, 950), (430, 1038), (394, 1126), (352, 1202), (298, 1258), (222, 1297), (120, 1316), (0, 1323), (-350, 1327), (-790, 1320), (-975, 1287), (-1098, 1172), (-1184, 1003), (-1210, 870)]
    q = c.spline([(z, y, 0) for z, y in rail], lod(52, 20, 9, 6))[:, :2]
    if L == 0:
        part('telo__gutter', 'Paint', *[bead(on_side(q, 1, s), ((-7, -4), (7, -4), (7, 7), (4, 9), (2, 4), (-3, 3), (-7, 0)), (s, 0.2, 0)) for s in both])
    else:
        part('telo__gutter', 'Paint', *[rod(on_side(q, 2, s), 7, 4) for s in both], last=1)

    # ---- the windscreen's frame, the wipers hanging from above, the rear window's rim
    face = lambda x, y, d: on_end(x, y, 540, 285, d)                         # noqa: E731
    P = [face(x, y, 0) for x, y in spaced(outline(c.SCREEN, 11), lod(40, 150, 300, 300), True)]
    tip = (0, 0.42, 0.91)
    part('telo__screenframe', 'Chrome', bead(P, ((-12, -4), (12, -4), (12, 2), (8, 6.5), (0, 8.5), (-8, 6.5), (-12, 2)) if L == 0 else ((-12, -4), (12, -4), (7, 8), (-7, 8)), tip, True), last=1)
    if L == 0:
        P = [face(x, y, -6) for x, y in spaced(outline(c.SCREEN, -2.6), 45, True)]
        part('telo__screenrubber', 'Black', loop(P, 6, 6))
        R = [[on_end(x, y, 540, 290, -14) for x in np.linspace(-496, 496, 13)] for y in (1064, 1140, 1216, 1292)]
        part('Object03__pane', 'Glass', sheet(R, 3) + ' | intersect(%s)' % cutter_end(outline(c.SCREEN, 6), 200, 760))
        R = [[on_end(x, y, -1720, -1330, -14) for x in np.linspace(-402, 402, 11)] for y in (1002, 1076, 1150, 1222)]
        part('Object11__pane', 'Glass', sheet(R, 3) + ' | intersect(%s)' % cutter_end(outline(c.BACKLIGHT, 6), -1900, -1200))
        arms, blades = [], []
        for x in (196, -180):
            o = face(x, 1310, 0)
            e0, e1 = face(x + 52, 1277, 24), face(x + 158, 1211, 21)
            arms += [turned([(0, -4), (13, -4), (13, 6), (10, 12), (7, 14), (7, 24), (0, 26)], o, tip, 12), taper([o + a((0, 7, 17)), e0, e1], ((3, 7), (3, 6), (2.5, 4)), tip, 8)]
            B = [face(x + 158 + 124 * u, 1211 - 80 * u, 9) for u in (-0.98, -0.5, 0, 0.5, 0.98)]
            blades.append(bead(B, ((-2, -5), (2, -5), (4.5, 4), (4.5, 9), (-4.5, 9), (-4.5, 4)), tip))
        part('telo__wiperarms', 'Chrome', *arms)
        part('telo__wipers', 'Black', *blades)
    P = [on_end(x, y, -1720, -1330, 0) for x, y in spaced(outline(c.BACKLIGHT, 6), lod(45, 200, 300, 300), True)]
    part('telo__backrim', 'Black', bead(P, ((-9, -4), (9, -4), (8, 3), (0, 6), (-8, 3)), (0, 0.6, -0.8), True), last=1)

    # ================= the grille: the shell's lip, a chrome bead, the bars, the double chevron
    e = c.section(1815, lod(27, 14, 10, 8))
    ring = np.vstack((e, (e * (-1, 1, 1))[-2:0:-1]))
    plane = lambda x, y, d=0.0: a((x, y, 1815 + (968 - y) * 0.27 - 0.16 * abs(x) + d))      # noqa: E731
    out = (0, 0.26, 0.966)

    def inside(d):                                                         # the ring d further in
        y = ring[:, 1] - 720
        return np.stack((ring[:, 0] * (1 - d / 226), 720 + y * (1 - d * np.where(y > 0, 1 / 248, 1.5 / 385))), 1)
    lip = [[plane(x, y, d) for x, y in inside(i)] for i, d in (((1, -3), (5, 3), (11, 6), (18, 6), (24, 3), (27, -4), (28, -24)) if L == 0 else ((1, -3), (10, 6), (22, 5), (27, -22)))]
    part('telo__nose', 'Paint', sheet(lip, 4)[:-1] + ',closed=true)')
    if L < 2:
        part('telo__nosebead', 'Chrome', loop([plane(x, y, 5) for x, y in inside(23.5)], 5, 6))
    hole = inside(27)
    half = hole[:len(e)]
    order = np.argsort(half[:, 1])
    low, high = half[order[0], 1], half[order[-1], 1]
    width = lambda y: float(np.interp(y, half[order, 1], half[order, 0]))                    # noqa: E731
    wide = inside(lod(14, 14, 8, 8))                                                         # (the plate behind reaches under the lip)
    back = lod(-21, -19, -5, -5)
    part('telo__grilleback', 'Black', c.solid_of([[plane(x, y, back + d) for x, y in wide] for d in (0, -6)]))
    bars = []
    for k in range(-17, 18):
        x = k * 11.4
        ok = [y for y in np.linspace(low, high, 400) if width(y) > abs(x) + 1]
        if k and ok:                                                        # their ends run in under the lip
            bars.append(band([plane(x, ok[0] - 6, -14), plane(x, ok[-1] + 6, -14)], 4.6, 11, out))
    part('telo__bars', 'Black', *bars, last=0)
    part('telo__rib', 'Paint', bead([plane(0, low, -2), plane(0, high, -2)], ((-7, -8), (7, -8), (7, 3), (4, 7), (-4, 7), (-7, 3)) if L == 0 else ((-7, -8), (7, -8), (7, 6), (-7, 6)), out), last=1)
    chev = []
    for top, drop in ((864, 210), (768, 216)):
        for s in both:
            yy = top - drop
            chev.append(bead([plane(s * 8, top - 6, 2), plane(s * (width(yy) + 2), yy, 2)], ((-11, -5), (11, -5), (11, 1), (5, 7), (-5, 7), (-11, 1)) if L == 0 else ((-11, -5), (11, -5), (0, 8)), out))
    part('telo__chevrons', 'Chrome', *chev, last=1)
    part('telo__crankhole', 'Black', turned([(0, -8), (19, -8), (21, 16), (31, 20), (38, 15), (41, 4), (41, -12), (0, -12)], plane(0, 450, 4), out, 28), last=0)
    # the strip along the bonnet, the badge on its nose
    ridge = [a((0, np.interp(z, c._B[::-1, 0], c._B[::-1, 3]) + 1, z)) for z in (1806, 1740, 1650, 1500, 1350, 1200, 1050, 900, 780, 660, 618)]
    part('telo__ridge', 'Chrome', bead(ridge if L == 0 else ridge[::2], ((-7, -4), (7, -4), (7, 2), (3, 5.5), (-3, 5.5), (-7, 2)) if L == 0 else ((-6.5, -4), (6.5, -4), (0, 5)), (0, 1, 0)), last=1)
    part('telo__badge', 'Chrome', taper([(0, 930, 1838), (0, 957, 1836), (0, 976, 1826), (0, 985, 1804), (0, 986, 1770), (0, 985, 1735)], ((7, 5), (11, 13), (14, 19), (14, 17), (9, 11), (4, 6)), (0, 0.6, 0.8), 10), last=1)

    # ---- the flaps' handles, the bonnet's catches
    if L == 0:
        hold = []
        for s in both:
            for z, y, to in ((1598, 812, -1), (868, 716, 1)):
                x = c.side_x(z, y)
                hold += [turned([(0, -3), (9, -3), (9, 3), (5, 6), (5, 13), (0, 14)], (s * x, y, z), (s, 0, 0), 10),
                         taper([(s * (x + 12), y, z - to * 8), (s * (x + 13), y, z + to * 8), (s * (c.side_x(z + to * 52, y + 3) + 11), y + 3, z + to * 52)], ((6, 4), (5, 4), (3, 3)), n=8)]
            P = [(1022, 566), (985, 571), (945, 566), (905, 552)]
            hold += [taper([(s * (c.side_x(z, y) + d), y, z) for (z, y), d in zip(P, (3, 16, 16, 9))], ((4, 3), (5.5, 4), (6.5, 4.5), (8, 6)), n=8), turned([(0, -3), (13, -3), (13, 3), (8, 6), (0, 6)], (s * c.side_x(905, 552), 552, 905), (s, 0, 0), 12)]
        part('telo__catches', 'Chrome', *hold)

    # ================= the tail: the spare wheel under its cover, the lid's handles, the tank's cap
    out = (0, 0.612, -0.791)
    at = on_end(*c.SPARE_AT, -2100, -1640)
    cover = c.SPARE
    if L:
        cover = [cover[i] for i in lod(0, (0, 2, 4, 5, 7, 9, 11, 13, 15, 17, 18, 19), (0, 4, 5, 8, 10, 13, 18, 19), (0, 8, 11, 18, 19))]
    part('telo__spare', 'Paint', turned(cover, at, out, 64))
    part('telo__sparecap', 'Chrome', turned([(0, 104), (55, 104), (55, 119), (50, 124), (34, 130), (13, 133), (13, 138), (10, 140), (0, 140)], at, out, 30), last=1)
    grips = []
    n, d = a(out), a((0, 0.791, 0.612))
    for s in both:
        h = on_end(s * 408, 822, -1900, -1620)
        if L == 0:
            grips += [turned([(0, -6), (21, -6), (21, 5), (17, 8), (11, 10), (10, 34), (12, 36), (12, 44), (0, 45)], h, out, 20), taper([h + n * 40 + d * 12, h + n * 41 - d * 8, h + n * 40 - d * 50, h + n * 36 - d * 96], ((4, 11), (4, 11), (3.5, 8), (3, 9)), out, 10)]
        else:
            grips += [turned([(21, -6), (15, 14), (0, 16)], h, out, 8), rod([h + n * 10, h + n * 34 - d * 10, h + n * 34 - d * 96], 8, 4)]
    part('telo__lidgrips', 'Chrome', *grips, last=1)
    h = on_end(492, 610, -2060, -1620)
    part('telo__fillercap', 'Steel', turned([(0, -25), (27, -25), (27, 22), (36, 24), (38, 28), (38, 44), (34, 50), (20, 54), (0, 55)], h, (0.42, 0.62, -0.66), 26), last=1)
    part('telo__fillerbase', 'Black', turned([(0, -28), (44, -28), (44, 6), (30, 12), (0, 12)], h, (0.42, 0.62, -0.66), 22), last=0)

    # ================= wings
    nu, nv = lod(48, 26, 11, 7), lod(18, 11, 7, 4)
    for s, fr, re, lamp in ((1, 'Mesh02', 'Mesh06', 'Object01'), (-1, 'Mesh05', 'Mesh01', 'Object02')):
        t = a((s, 1, 1))
        part(fr + '__wing', 'Paint', shell(c.net(c.FRONT, nu, nv) * t, 3))
        part(re + '__wing', 'Paint', shell(c.net(c.REAR, nu, nv) * t, 3))
        # rolled edges along the openings
        for m, N in ((fr, c.FRONT), (re, c.REAR)):
            g = c.net(N, lod(50, 24, 8, 6), 13) * t
            q = np.vstack((g[0, :0:-1], g[:, 0]) if m == fr else (g[:, 0], g[-1, 1:]))
            part(m + '__bead', 'Paint', rod(c.eased(q, 6), 6, 6), last=1)
        g = c.net(c.FRONT, 14, lod(15, 7, 5, 5), (0.90, 1.0)) * t             # a bright strip round the front one's end
        part(fr + '__trim', 'Steel', rod(c.eased(np.vstack((g[::lod(1, 3, 3, 3), 0], g[-1, 1:])) + a((s * 1.8, 1.5, -3.6)), 6), 6, 7), last=1)
        # the stone guard at the rear wing's foot with its screws, the rubber flap at the front one's end
        N = c.pushed(c.net(c.REAR, 30, lod(19, 9, 9, 9), (0.0, 0.10), (0.02, 0.97)) * t, 4)
        g = np.array([[[np.interp(u * (0.62 + 0.38 * np.sin(np.pi * k / (N.shape[1] - 1)) ** 0.7) * 29, np.arange(30), N[:, k, i]) for i in range(3)] for k in range(N.shape[1])] for u in np.linspace(0, 1, lod(15, 6, 4, 3))])
        if L == 0:                                                          # its lower edge is turned in
            mid_ = N[0].mean(0)
            g = np.concatenate(([g[0] * 0.90 + mid_ * 0.10 - a((0, 11, 0))], g))
        part(re + '__guard', 'Steel', shell(g, 4), last=1)
        if L == 0:
            for i, k in ((5, 3), (5, -3)):
                q = g[i, k]
                m = np.cross(g[i + 1, k] - g[i - 1, k], g[i, k + (1 if k > 0 else -1)] - g[i, k - (1 if k > 0 else -1)])
                m = m / np.linalg.norm(m)
                m = m if m @ (q - g.mean((0, 1)) + a((s * 90, 0, 60))) > 0 else -m
                part(re + '__screw%d%s' % (i, 'ab'[k < 0]), 'Steel', turned([(0, -3), (7, -3), (7, 2), (4, 4), (0, 4)], q, m, 8))
        flap = [(x, y) for x, y in c.rounded([(632, 236), (700, 236), (752, 210), (742, 132), (704, 62), (672, 62), (642, 132)], (6, 12, 10, 60, 20, 20, 60), lod(5, 2, 1, 0))]
        lean = lambda y: 548 - (240 - y) * 0.16                               # noqa: E731
        part(fr + '__flap', 'Rubber', c.solid_of([[(s * x, y, lean(y) + d) for x, y in flap] for d in (0, -6)]), last=1)
        # headlamps: the case, a chrome ring, the glass; the foot on the wing, the bar to the grille's shell, a cable
        X = s * (400 if s > 0 else 397)
        o, z = (X, 818, 1915), (0, 0, 1)
        part(lamp + '__case', 'Paint', turned([(0, -214), (14, -211), (32, -196), (52, -170), (70, -136), (86, -98), (97, -60), (103, -26), (105, 0), (0, 0)] if L < 2 else [(0, -212), (52, -170), (86, -98), (105, 0), (0, 0)], o, z, 40))
        part(lamp + '__ring', 'Chrome', turned([(104, -12), (111, -10), (113, -2), (112, 6), (107, 13), (100, 14), (97, 9), (97, 2), (104, -12)], o, z, 40), last=1)
        part(lamp + '__lens', 'Lens', turned([(0, 22), (34, 20), (64, 15), (86, 8), (99, 3), (0, 3)] if L < 2 else [(0, 20), (60, 14), (104, 3), (0, 3)], o, z, 36))
        part(lamp + '__stalk', 'Paint', taper([(X + s * 16, 636, 1846), (X + s * 14, 664, 1846), (X + s * 8, 694, 1848), (X, 726, 1850)], ((50, 34), (32, 22), (22, 16), (24, 20)), (0, 0.05, 1), 14),
             rod([(X, 772, 1836), (s * 325, 756, 1800), (s * 215, 752, 1786)], 12, 10), last=2)
        if L == 0:
            part(lamp + '__fit', 'Black', turned([(0, -4), (30, -4), (30, 4), (22, 14), (14, 18), (0, 18)], (X, 700, 1850), (0, 1, 0), 16),
                 rod(c.spline([(X + s * 6, 742, 1800), (X + s * 26, 712, 1776), (X + s * 34, 676, 1780), (X + s * 20, 650, 1796)], 12), 4, 6))
        # rear lamps on the wings' ends
        name, q = ('Blinkr02' if s > 0 else 'Blinkr03'), (s * 640, 440, -2232)
        part(name + '__case', 'Paint', turned([(0, 120), (30, 120), (38, 60), (40, 8), (40, 0), (0, -4)], q, z, 24), last=2)
        part(name + '__ring', 'Chrome', turned([(40, 6), (44, 4), (44, -4), (39, -8), (33, -8), (33, -2), (40, 6)], q, z, 24), last=0)
        part(name + '__lens', 'Red', turned([(0, -20), (16, -19), (27, -14), (34, -6), (34, 0), (0, 0)], q, z, 22), last=2)

    # ================= bumpers and plates
    def blade(y0, z0, bend, n):
        P = [(-764, 6, 116), (-742, 4, 66), (-600, 6, 32), (-400, 3, 12), (-200, -8, 2), (0, -12, 0), (200, -8, 2), (400, 3, 12), (600, 6, 32), (742, 4, 66), (764, 6, 116)]
        return [tuple(p) for p in c.spline([(x, y0 + y, z0 + bend * b) for x, y, b in P], n)]

    def half_round(P):
        q = ((-5, -41), (1, -42), (6, -36), (10, -22), (12, 0), (10, 22), (6, 36), (1, 42), (-5, 41)) if L == 0 else ((-4, -41), (3, -41), (11, 0), (3, 41), (-4, 41)) if L == 1 else ((-4, -41), (10, 0), (-4, 41))
        return 'sweep([%s],%s,up=(0,0,1))' % (','.join('(%s,%s)' % (f(u), f(v)) for u, v in q), pts(P))
    n = lod(45, 19, 11, 9)
    part('Loft06__blade', 'Chrome', half_round(blade(300, 2196, -1, n)))
    part('Loft05__blade', 'Chrome', half_round([(-x, y, z) for x, y, z in blade(306, -2352, 1, n)]))
    for name, y0, z0, d in (('Loft06', 300, 2196, -1), ('Loft05', 306, -2352, 1)):
        irons, loops, heads = [], [], []
        for s in both:
            # a bent flat iron to the frame; the blade's end curls back to it
            irons.append(strip(c.spline([(s * x, y0 + y, z0 + d * z) for x, y, z in ((300, -4, 300), (322, 0, 140), (352, 2, 62), (430, 3, 34), (560, 4, 40))], lod(16, 7, 5, 5)), 44, 9))
            loops.append(strip(c.spline([(s * x, y0 + y, z0 + d * z) for x, y, z in ((756, 5, 104), (768, 5, 134), (752, 5, 164), (712, 5, 174), (620, 5, 150), (520, 4, 100), (440, 3, 50))], lod(26, 10, 5, 5)), 52, 7))
            for x in (410, 540):
                bz = z0 + d * float(np.interp(x, (400, 600), (12, 32)))
                heads += [turned([(0, -2), (17, -2), (17, 2), (12, 8), (0, 11)], (s * x, y0 + 4, bz - d * 9), (0, 0, -d), 14), turned([(0, 0), (13, 0), (13, 11), (0, 11)], (s * x, y0 + 4, bz + d * 24), (0, 0, d), 6, exactly=6)]
        part(name + '__irons', 'Chassis', *irons, last=1)
        part(name + '__loops', 'Steel', *loops, last=1)
        part(name + '__bolts', 'Chrome', *heads, last=0)
    round_ = lambda x, y, w, h, r: [(x + u, y + v) for u, v in c.rounded([(-w, -h), (w, -h), (w, h), (-w, h)], r, lod(5, 2, 0, 0))]      # noqa: E731
    bent = lambda x: 2216 - 14 * (x / 232) ** 2                              # noqa: E731
    slab = sheet([[(x, 294 + y, bent(x)) for x in np.linspace(-240, 240, lod(13, 7, 3, 2))] for y in (-64, 64)], 4)
    part('Rectangle01__plate', 'Plate', slab + ' | intersect(%s)' % cutter_end(round_(0, 294, 232, 58, 16), 2100, 2300), last=2)
    if L == 0:
        part('Rectangle01__rim', 'Plate', loop([(x, y, bent(x) + 2) for x, y in spaced(round_(0, 294, 229, 55, 14), 45, True)], 3, 5))
        part('Rectangle01__screws', 'Chrome', *[turned([(0, -1), (7, -1), (6, 3), (0, 5)], (s * 212, 294 + y, bent(212) + 2), (0, 0, 1), 8) for s in both for y in (-38, 38)])
    # the rear one stands on the left wing: the number over the letters, narrower below
    X = -632
    shield = c.rounded([(X - 146, 748), (X + 146, 748), (X + 146, 602), (X + 104, 506), (X - 104, 506), (X - 146, 602)], (14, 14, 40, 26, 26, 40), lod(5, 2, 0, 0))
    part('Rectangle02__plate', 'Plate', cutter_end(shield, -2158, -2153), last=2)
    if L == 0:
        part('Rectangle02__rim', 'Plate', loop([(x, y, -2159) for x, y in spaced([(X + (x - X) * 0.98, 627 + (y - 627) * 0.976) for x, y in shield], 60, True)], 3, 5))
        part('Rectangle02__screws', 'Chrome', *[turned([(0, -1), (7, -1), (6, 3), (0, 5)], (X + x, y, -2158), (0, 0, -1), 8) for x, y in ((-126, 728), (126, 728), (-90, 524), (90, 524))])
        part('Rectangle02__stays', 'Chassis', *[rod([(X + x, y, -2153), (X + x, y, z)], 8, 8) for x, y, z in ((-66, 640, -1990), (66, 640, -1990), (0, 540, -2080))], *[turned([(0, 0), (18, 0), (18, 5), (0, 5)], (X + x, y, -2153), (0, 0, 1), 10) for x, y in ((-66, 640), (66, 640), (0, 540))])

    # ---- the driver's mirror
    m = (-712, 1090, 440)
    part('Cylinder13__glass', 'Lens', turned([(0, -1), (47, -1), (47, -3), (0, -3)], m, (0.12, 0, -1), 26), last=0)
    part('Cylinder13__mirror', 'Chrome', turned([(0, 0), (47, -4), (51, -3), (51, 4), (45, 13), (34, 20), (18, 25), (0, 26)], m, (-0.12, 0, 1), 28), last=1)
    x = c.side_x(452, 990)
    part('Cylinder13__arm', 'Chrome', rod([(-(x - 4), 990, 452), (-(x + 24), 1004, 452), (-690, 1050, 453), (-708, 1088, 456)], 5.5, 8), turned([(0, -3), (16, -3), (16, 3), (9, 7), (0, 8)], (-x, 990, 452), (-1, 0.1, 0), 14), last=1)
