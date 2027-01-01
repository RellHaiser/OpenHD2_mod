"""The outside of the Opel Admiral (tools/admiral_source.py has the curves, and explains the axes and the tables)."""
import numpy as np


def parts(c, L, let, part, both):
    box, rod, strip, turned, sheet, cutter, cutter_end, outline, on_side, f, pt, pts = (
        c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.outline, c.on_side, c.f, c.pt, c.pts)
    loop, bead, spaced, taper, A = c.loop, c.bead, c.spaced, c.taper, c.AXLE
    a = np.array
    lod = lambda *v: c.pick(L, *v)                                                   # noqa: E731

    def shell(G, t):
        """A skin t thick whose outside is the net G."""
        return sheet(c.pushed(G, -t / 2), t)

    # ================= the body: one skin, its openings, the gaps between its panels and what fills them
    G = c.skin(c.NOSE, c.TAIL, lod(68, 38, 21, 14), lod(23, 14, 10, 8))
    gap = lod(3, 3, -2, -3)                                                 # far away the doors close without a gap: it would be a line of daylight
    for name, o in (('doors', c.FRONT_DOOR), ('reardoors', c.REAR_DOOR)):
        let('_%sR' % name, cutter(outline(o, gap), 450, 1000))
        let('_%sL' % name, cutter(outline(o, gap), -1000, -450))
    let('_screen', cutter_end(outline(c.SCREEN), A - 1300, A - 800))
    let('_back', cutter_end(outline(c.BACKLIGHT), A - 3500, A - 2750))
    let('_arches', 'cyl(425,1900,segs=%d,axis="y",at=(%s,0,365)) | cut(box(900,1060,900,at=(%s,0,365)))' % (lod(48, 24, 14, 8), f(c.REAR_AXLE), f(c.REAR_AXLE)))
    openings = ''.join(' | cut(%s)' % x for x in ('_doorsR', '_doorsL', '_reardoorsR', '_reardoorsL', '_screen', '_back'))
    # the gaps round bonnet, lid and flap are paint and relief; those round the doors are real
    part('telo__skin', 'Paint', shell(G, lod(12, 6, 6, 6)) + openings + ' | cut(_arches)')

    near = np.flatnonzero((G[:, 0, 2] > A - 3000) & (G[:, 0, 2] < A - 700))
    D = G[max(near[0] - 1, 0):near[-1] + 2]
    let('_thick', shell(D, lod(26, 26, 24, 20)))
    E = c.skin(A - 840, A - 2800, (10, 9, 8, 6)[L], (8, 8, 7, 5)[L])
    let('_inner', sheet(c.pushed(E, -29), 6))
    if L == 0:
        let('_pocket', sheet(c.pushed(E, -42), 4))
    for s, side in ((1, 'R'), (-1, 'L')):
        for (o, w, name, post) in ((c.FRONT_DOOR, c.FRONT_WINDOW, {1: 'DOOR01', -1: 'DOOR00'}[s], c.QUARTER[0]), (c.REAR_DOOR, c.REAR_WINDOW, {1: 'DOOR02', -1: 'DOOR03'}[s], c.QUARTER[1])):
            lo, hi = (450, 1000) if s > 0 else (-1000, -450)
            front = o is c.FRONT_DOOR
            part(name + '__panel', 'Paint', '_thick | intersect(%s) | cut(%s)' % (cutter(outline(o), lo, hi), cutter(outline(w), lo - 50, hi + 50)))
            part(name + '__card', 'Cloth', '_inner | intersect(%s) | cut(%s)' % (cutter(outline(o, -6), lo, hi), cutter(outline(w, 1.5), lo - 50, hi + 50)), last=2)
            # a lip behind the door's edge, so that no daylight comes through the gap
            ring = spaced([p for p in outline(o) if p[1] > 387], (260, 300, 300, 400)[L], close=70)
            edge = np.gradient(ring, axis=0)
            edge /= np.linalg.norm(edge, axis=1)[:, None]
            edge = np.stack((edge[:, 1], -edge[:, 0]), 1) * np.sign(np.cross(ring[1] - ring[0], ring.mean(0) - ring[0]))
            # ... so wide that a slanting look from the seats does not pass it either, but not into the window; the windscreen's outline cuts it
            hole = a(spaced(outline(w), 20, True))
            within = [float(np.clip(np.hypot(*(hole - q).T).min() - 11, 11, 26)) for q in ring]
            beyond = [46 if q[0] < A - 2560 else 26 for q in ring]
            wide = [ring + edge * a(within)[:, None], ring - edge * a(beyond)[:, None]]
            part('Mesh03__lip' + name[-1], 'Black', sheet([[(s * (c.side_x(z, y) - 12), y, z) for z, y in q] for q in wide], 3) + (' | cut(_screen)' if front else ''), last=1)
            pane = {'DOOR00': 'Object06', 'DOOR01': 'Object020', 'DOOR02': 'Object04', 'DOOR03': 'Object05'}[name]
            if L == 0:                                                     # the panes are the same at every distance
                P = sheet(c.pushed(c.skin(A - 860, A - 2860, 10, 9), -20), 3)
                part(pane + '__pane', 'Glass', P + ' | intersect(%s)' % cutter(outline(w, 5), lo, hi))
            # the window's bright moulding, the rubber against the pane, the painted frame inside; the upright bar of the quarter light
            n = a((s, 0.10, 0))
            ring = spaced(outline(w, 6), lod(150, 170, 200, 200), True, 22)
            part(name + '__frame', 'Chrome', bead(on_side(ring, 0, s), ((-6, -3), (6, -3), (0, 5)), n, True), last=1)
            top, low = max(p[1] for p in outline(w) if abs(p[0] - post) < 90) + 2, w[0][0][1] - 3
            bar = [(s * (c.side_x(post, y) - 11), y, post) for y in np.linspace(low, top, lod(5, 3, 2, 2))]
            part(name + '__quarter', 'Chrome', bead(bar, ((-9, -10), (9, -10), (9, 5), (5, 9), (-5, 9), (-9, 5)) if L == 0 else ((-9, -10), (9, -10), (9, 8), (-9, 8)), (s, 0.1, 0)), last=2)
            ring = spaced(outline(w, 9), 190, True, 24)
            part(name + '__wood', 'Paint', bead([(s * (c.side_x(z, y) - 33), y, z) for z, y in ring], ((-10, -3), (10, -3), (6, 6), (-6, 6)), -n, True), last=0)
            # outside: the handles meet at the pillar between the doors
            zh, yh, to = (A - 1838, 962, 1) if front else (A - 1915, 962, -1)
            x = c.side_x(zh, yh)
            part(name + '__handle', 'Chrome', rod([(s * (x - 6), yh, zh), (s * (x + 40), yh, zh)], 9.5, 12),
                 taper([(s * (x + 34), yh, zh - to * 13), (s * (x + 37), yh, zh + to * 8), (s * (x + 41), yh, zh + to * 40), (s * (x + 43), yh - 1, zh + to * 78), (s * (x + 38), yh - 2, zh + to * 116)],
                       ((11, 9), (12, 9), (9, 6.5), (8, 6), (5, 4)), n=8), last=1)
            part(name + '__boss', 'Chrome', turned([(0, -4), (21, -4), (21, 3), (17, 7), (15, 13), (12, 16), (0, 16)], (s * x, yh, zh), (s, 0, 0), 20), last=0)
            if L == 0:
                # inside: rosettes, the lever, the window's crank with its pale knob, a pocket with a drawn edge, an arm rest
                zi, yi, zc = (A - 1735, 940, A - 1500) if front else (A - 2030, 940, A - 2260)
                xi, xc = c.side_x(zi, yi) - 32, c.side_x(zc, 920) - 32
                plate = [(0, -2), (21, -2), (20, 5), (11, 20), (0, 20)]
                part(name + '__inside', 'Chrome', turned(plate, (s * xi, yi, zi), (-s, 0, 0), exactly=8), turned(plate, (s * xc, 920, zc), (-s, 0, 0), exactly=8),
                     taper([(s * (xi - 18), yi + 6, zi - to * 8), (s * (xi - 21), yi - 1, zi + to * 14), (s * (xi - 24), yi - 10, zi + to * 44), (s * (xi - 20), yi - 14, zi + to * 78)], ((9, 7), (8, 6), (6.5, 5), (4, 4)), (s, 0.01, 0), 8),
                     taper([(s * (xc - 17), 912, zc - 1), (s * (xc - 18), 946, zc + 4), (s * (xc - 19), 992, zc + 9)], ((8, 4), (5.5, 3.5), (7, 4)), (0, 0.1, 1), 8), rod([(s * (xc - 16), 988, zc + 9), (s * (xc - 30), 988, zc + 9)], 4, 6))
                part(name + '__knob', 'Ivory', turned([(0, 0), (8, 0), (11, 5), (11, 14), (8, 20), (0, 22)], (s * (xc - 26), 988, zc + 9), (-s, 0, 0), 12))
                bag = ([(A - 1830, 500), (A - 1830, 700), (A - 1120, 700), (A - 1120, 500)] if front else [(A - 1930, 500), (A - 1930, 700), (A - 2470, 700), (A - 2440, 500)], (30, 14, 14, 30))
                part(name + '__pocket', 'Cloth', '_pocket | intersect(%s)' % cutter(outline(bag), lo, hi))
                top = spaced([(bag[0][1][0], 700), (bag[0][2][0], 700)], 200)
                part(name + '__piping', 'Cloth', rod([(s * (c.side_x(z, y) - 45), y + 2, z) for z, y in top], 5, 4))
                rest = [(A - 1790, 860), (A - 1560, 872)] if front else [(A - 2100, 862), (A - 2480, 862)]
                part(name + '__armrest', 'Cloth', taper([(s * (c.side_x(z, y) - 62), y, z) for z, y in c.spaced(rest, 140)], [(20 + 10 * np.sin(np.pi * u), 32) for u in np.linspace(0.1, 0.9, len(c.spaced(rest, 140)))], n=8))
    # hinges: two knuckles each, at the cowl for the front doors, behind for the rear ones
    knuckles = []
    for s in both:
        for z, heights in ((A - 972, (1005, 610)), (A - 2728, (1085, 930))):
            for y in heights:
                x = c.side_x(z, y)
                knuckles += [turned([(0, 0), (8.5, 0), (8.5, 60), (0, 60)], (s * (x + 4), y - 32, z), (0, 1, 0), exactly=6)]
    part('telo__hinges', 'Paint', *knuckles, last=0)

    # ---- the gutter over the doors
    rail = [(-1040, 1262), (-1068, 1330), (-1118, 1404), (-1215, 1474), (-1400, 1520), (-1876, 1534), (-2380, 1514), (-2580, 1446), (-2710, 1310), (-2752, 1170)]
    q = c.spline([(A + z, y, 0) for z, y in rail], lod(36, 18, 9, 6))[:, :2]
    if L == 0:
        part('telo__gutter', 'Paint', *[bead(on_side(q, 1, s), ((-6, -4), (6, -4), (5, 8), (-6, 1)), (s, 0.3, 0)) for s in both])
    else:
        part('telo__gutter', 'Paint', *[rod(on_side(q, 2, s), 6, 4) for s in both], last=1)
    # ---- the bright line: along the belt, and on the bonnet the strip with the openings that let the engine's heat out
    line = lod(((-7, -3), (7, -3), (0, 6)), ((-7, -3), (7, -3), (0, 6)), ((-8, -3), (8, -3), (0, 7)), ((-9, -3), (9, -3), (0, 8)))
    z0, z1, zr = c.LOUVRE[0][0], c.LOUVRE[-1][0], A + 36
    low = lambda z: float(np.interp(z, [q[0] for q in c.LOUVRE[::-1]], [q[1] for q in c.LOUVRE[::-1]]))      # noqa: E731
    high = lambda z: float(np.interp(z, [q[0] for q in c.LOUVRE[::-1]], [q[2] for q in c.LOUVRE[::-1]]))     # noqa: E731
    beads, slats, black, red = [], [], [], []
    for s in both:
        beads.append(bead(on_side(spaced(c.BELT, lod(150, 300, 900, 1500)), 0, s), line, (s, 0.05, 0)))
        # close together in front, where the body bends in: it came through a strip with even steps
        zs = A + a(((302, 288, 272, 252, 226, 190, 130, 36, -100, -270, -440, -620, -800), (302, 280, 252, 210, 130, 36, -240, -520, -800), (302, 268, 215, 36, -380, -800), (302, 240, -280, -800))[L], float)
        d2, d5 = (3, 4, 8, 9)[L], (5, 7, 11, 12)[L]
        out = lambda P, d: on_side(P, d, s)                                 # noqa: E731,B023
        black.append(sheet([out([(z, low(z) + 3) for z in zs], d2), out([(z, high(z) - 3) for z in zs], d2)], 2))
        zs_ = [z for z in zs if z > zr - 1] + ([] if L == 0 else [zr])
        red.append(sheet([out([(z, low(z) + 4) for z in sorted(set([*zs_, zr]))], d5), out([(z, high(z) - 4) for z in sorted(set([*zs_, zr]))], d5)], 4))
        if L < 2:
            edge = [(z, high(z)) for z in zs[::-1]] + [(z0 + 9, (high(z0) + low(z0)) / 2 + 6)] + [(z, low(z)) for z in zs]
            beads.append(bead(out(edge, 0), ((-4, -2), (4, -2), (4, 7), (-4, 7)), (s, 0.05, 0), True))
            for k in range(1, 11) if L == 0 else ():
                z = zr + (z1 - zr) * (k - 1) / 10
                slats.append(bead(out([(z, low(z) + 2), (z, high(z) - 2)], 0), ((-3, 0), (3, 0), (0, 7)), (s, 0.05, 0)))
            for u in (1 / 3, 2 / 3):
                slats.append(bead(out([(z, low(z) + (high(z) - low(z)) * u) for z in np.linspace(zr, z1, 4)], 0), ((-2.5, 0), (2.5, 0), (0, 5)), (s, 0.05, 0)))
    part('telo__belt', 'Chrome', *beads)
    part('telo__louvres', 'Chrome', *slats, last=0)
    part('telo__louvreback', 'Black', *black)
    part('telo__name', 'Red', *red, last=2)
    if L == 0:                                                              # the bonnet's catches, the handle of the flap that lets air in
        hold = []
        for s in both:
            for z in (A + 285, A - 330):
                y = low(z) - 26
                x = c.side_x(z, y)
                hold += [taper([(s * (x + 4), y, z - 20), (s * (x + 11), y, z - 12), (s * (x + 11), y, z + 12), (s * (x + 4), y, z + 20)], ((9, 4), (10, 5), (10, 5), (9, 4)), n=4, ends=False)]
            x = c.side_x(A - 560, 905)
            hold += [turned([(0, -3), (8, -3), (8, 3), (5, 6), (5, 12), (0, 13)], (s * x, 905, A - 548), (s, 0, 0), 10), taper([(s * (c.side_x(A - 545 - 24 * k, 905) + 14), 905, A - 545 - 24 * k) for k in range(4)], ((6, 4), (7, 5), (7, 5), (4, 3)), n=6)]
        part('telo__catches', 'Chrome', *hold)

    # ---- the windscreen: a bright frame, the bar between the two panes, the wipers; the rear window in the same way
    tip, rear = (0, 0.46, 0.89), (0, 0.62, -0.78)
    flat = ((-9, -4), (9, -4), (0, 7))
    for name, o, face, up, grow in (('screen', c.SCREEN, c.screen, tip, 8), ('back', c.BACKLIGHT, c.tail, rear, 8)):
        P = [face(x, y, 0) for x, y in spaced(outline(o, grow), lod(95, 150, 300, 300), True)]
        part('telo__%sframe' % name, 'Chrome', bead(P, flat, up, True), last=1)
        ends = (1222, 1488) if name == 'screen' else (1282, 1480)
        bar = [face(0, y, 0) for y in np.linspace(*ends, lod(5, 3, 2, 2))]
        part('telo__%sbar' % name, 'Chrome', bead(bar, ((-15, -16), (15, -16), (15, 3), (9, 9), (-9, 9), (-15, 3)) if L == 0 else ((-15, -12), (15, -12), (0, 11)), up), last=2)
    if L == 0:
        for name, face, xs, ys, cut in (('Object03', c.screen, (-596, -300, -20, 0, 20, 300, 596), (1180, 1340, 1500), cutter_end(outline(c.SCREEN, 6), A - 1300, A - 800)),
                                        ('Object11', c.tail, np.linspace(-452, 452, 7), (1274, 1380, 1486), cutter_end(outline(c.BACKLIGHT, 6), A - 3500, A - 2750))):
            part(name + '__pane', 'Glass', sheet([[face(x, y, -14) for x in xs] for y in ys], 3) + ' | intersect(%s)' % cut)
        arms, blades = [], []
        for s in both:
            o = c.screen(s * 285, 1200, 4)
            e0, e1 = c.screen(s * 232, 1240, 26), c.screen(s * 150, 1300, 20)
            arms += [turned([(0, -12), (13, -12), (13, 6), (10, 12), (7, 14), (7, 22), (0, 24)], o, tip, exactly=7), taper([o + a((0, 8, 15)), e0, e1], ((3, 7), (3, 6), (2.5, 4)), tip, 8)]
            B = [c.screen(s * (150 + 118 * u), 1300 - 62 * u, 9) for u in (-0.98, -0.5, 0, 0.5, 0.98)]
            blades.append(bead(B, ((-2, -5), (2, -5), (4.5, 4), (4.5, 9), (-4.5, 9), (-4.5, 4)), tip))
        part('telo__wiperarms', 'Chrome', *arms)
        part('telo__wipers', 'Black', *blades)

    # ================= the grille: the shell's lip, the sides' bright frames, the bars that bend back over the edge, the rib that runs on along the bonnet
    e = c.section(c.NOSE, lod(30, 18, 10, 8))
    out = (0, 0.18, 0.98)

    def shape(d):                                                          # the front edge d further in
        x, y = e[:, 0], e[:, 1]
        return np.stack((x * (1 - d / 228), np.where(y > 700, 700 + (y - 700) * (1 - d / 372), y)), 1)

    def on(x, y, d=0.0):
        return a((x, y, float(c.grille(x, y)) + d))
    lip = [[on(x, y, d) for x, y in np.vstack((q, (q * (-1, 1))[-2::-1]))] for q, d in ((shape(i), d) for i, d in (((1, -3), (4, 2), (12, 3), (16, -6), (17, -34)) if L == 0 else ((1, -3), (9, 3), (17, -8))))]
    part('telo__nose', 'Paint', sheet(lip, 3))

    def top(x, d=17.0):                                                     # how high the opening is at x
        q = shape(d)
        q = q[int(q[:, 0].argmax()):][::-1]
        return float(np.interp(abs(x), q[:, 0], q[:, 1]))
    ys = np.linspace(0, 1, lod(13, 8, 5, 4))
    part('telo__grilleback', 'Black', sheet([[on(x, 398 + (top(x, 8) - 400) * u, lod(-30, -28, -6, -6)) for x in np.linspace(-218, 218, lod(15, 9, 7, 5))] for u in ys], 3))
    bars = []
    if L < 2:
        m = 20 if L == 0 else 12
        for k in range(m):
            x = (k - (m - 1) / 2) * 344 / m + (8 if k >= m / 2 else -8)
            hi_ = top(x, 20)
            ups = [400, 680, 900, hi_ - 12] if L == 0 else [400, 640, 860, hi_ - 12]
            P = [on(x, y, -3) for y in ups]
            if L == 0:                                                     # its end bends back over the shell's edge
                P.append(on(x, hi_ + 9, 1) + a((0, 0, -6)))
            bars.append(bead(P, ((-3.2, -11), (3.2, -11), (0, 5)), out))
    part('telo__bars', 'Chrome', *bars, last=1)
    part('telo__grillesides', 'Chrome', *[bead([on(s * 203, y, 0) for y in np.linspace(400, 985, lod(10, 6, 3, 3))], ((-8, -14), (8, -14), (8, 4), (4, 9), (-4, 9), (-8, 4)) if L == 0 else ((-8, -12), (8, -12), (0, 9)), out) for s in both], last=2)
    mid = lambda z: float(np.interp(z, c._Z, c._AT[2]))                       # noqa: E731
    rib = [on(0, y, 4) for y in np.linspace(400, 1040, lod(11, 6, 4, 3))] + [a((0, 1071, A + 530))]
    along = [a((0, mid(z) + 2, z)) for z in A + a(lod((508, 488, 460, 420, 330, 200, 0, -200, -400, -600, -815), (500, 440, 200, -200, -815), (490, 200, -815), (480, -815)), float)]
    face = ((-17, -14), (17, -14), (17, 3), (8, 11), (-8, 11), (-17, 3)) if L == 0 else ((-17, -12), (17, -12), (0, 12))
    part('telo__rib', 'Chrome', bead(rib, face, out), bead(along, ((-12, -4), (12, -4), (11, 3), (4, 7), (-4, 7), (-11, 3)) if L == 0 else ((-12, -4), (12, -4), (0, 7)), (0, 1, 0)),
         taper([(0, 1068, A + 531), (0, 1092, A + 514), (0, 1108, A + 486)], ((11, 17), (12, 16), (10, 13)), (0, 0.6, 0.8), 10) if L == 0 else '',
         bead([a((0, mid(z) + 2, z)) for z in (A - 832, A - 880)], face, (0, 1, 0)) if L == 0 else '')
    # the airship on the bonnet
    ship = [(498, 2, 1), (488, 8, 1), (460, 14, 1), (415, 17, 1), (350, 15, 1), (290, 10, 1), (245, 5, 1)]
    part('telo__ornament', 'Chrome', taper([(0, 1150 - 0.01 * (z - 350), A + z) for z, r, _ in ship], [(r, r) for z, r, _ in ship], n=12),
         taper([(0, 1118, A + 405), (0, 1138, A + 385)], ((26, 7), (20, 6)), (0, 0, 1), 8), *([taper([(0, 1146, A + 300), (s * 26, 1146, A + 272)], ((10, 3), (5, 2)), (0, 0, 1), 8) for s in both] if L == 0 else []), last=1)

    # ================= the tail: the lid's two long hinges, the maker's ring, the handle under its lamp, the plate, the tank's cap
    out_at = lambda x, y: (lambda n: n / np.linalg.norm(n))(c.tail(x, y, 10) - c.tail(x, y))            # noqa: E731
    hinges = []
    for s in both:
        P = [(s * (334 + 20 * u), 1088 + 62 * u) for u in (-1, -0.72, -0.35, 0, 0.35, 0.72, 1)]
        P = P[::2] if L == 0 else P[::3]
        w = (3, 13, 13, 3) if L == 0 else (4, 15, 4)
        hinges.append(taper([c.tail(x, y, 9) for x, y in P], [(7, q) for q in w], out_at(s * 334, 1088), 8))
        if L == 0:
            n = out_at(s * 336, 1092)
            hinges += [turned([(0, -4), (26, -4), (26, 5), (20, 12), (0, 14)], c.tail(s * 336, 1092), n, exactly=10), rod([c.tail(s * 336 - 38, 1092, 10), c.tail(s * 336 + 38, 1092, 10)], 7, 5)]
    part('telo__lidhinges', 'Chrome', *hinges, last=1)
    n = out_at(0, 905)
    along_ = np.cross((1, 0, 0), n)
    along_ *= np.sign(along_[1])
    at = c.tail(0, 905, 6)
    t = np.linspace(0, 2 * np.pi, (16, 10, 8, 8)[L], endpoint=False)
    ring = [at + a((1, 0, 0)) * 46 * np.sin(u) + along_ * 46 * np.cos(u) for u in t]
    part('telo__ring', 'Chrome', loop(ring, 6.5, 5), taper([at + a((x, 0, 0)) + n * 3 for x in (-74, -50, 0, 46, 76)], ((3, 2), (4, 9), (5, 13), (4, 9), (3, 2)), n, 8), last=1)
    h = c.tail(0, 690)
    n = out_at(0, 690)
    part('telo__lidhandle', 'Chrome', taper([h + a((x, 0, 0)) + n * d for x, d in ((-88, 6), (-60, 22), (0, 26), (60, 22), (88, 6))], ((8, 9), (9, 12), (11, 17), (9, 12), (8, 9)), n, 10), turned([(0, -4), (24, -4), (22, 12), (14, 18), (0, 18)], h, n, 16), last=1)
    yb, yt, tilt = 486, 606, 0.52                                            # the number plate, held on the lid's slope by its rim
    zp = lambda y: A - 4150 + (y - yb) * tilt                                # noqa: E731
    plate = c.rounded([(-236, yb), (236, yb), (236, yt), (-236, yt)], 16, lod(4, 2, 0, 0))
    part('Rectangle02__plate', 'Plate', c.solid_of([[(x, y, zp(y) + d) for x, y in plate] for d in (0, 4)]))
    if L == 0:
        part('Rectangle02__rim', 'Chrome', loop([(x, y, zp(y) - 2) for x, y in spaced(plate, 90, True)], 4.5, 6))
        part('Rectangle02__stays', 'Chassis', *[rod([(x, y, zp(y) + 2), (x, y, zp(y) + 60)], 9, 8) for x in (-150, 150) for y in (510, 585)])
        q = (c.side_x(A - 3000, 880) - 2, 880, A - 2992)                      # the tank's flap on the right, its edge and its catch
        part('telo__filler', 'Paint', turned([(0, -3), (58, -3), (58, 2), (54, 4), (0, 5)], q, (1, 0.10, -0.06), 28))

    # ================= wings
    nu, nv = lod(45, 26, 12, 8), lod(16, 11, 7, 5)
    for s, fr, re, lamp, park, back in ((1, 'Mesh02', 'Mesh06', 'Object01', 'blinkr01', 'Blinkr02'), (-1, 'Mesh05', 'Mesh01', 'Object02', 'blinkr00', 'Blinkr03')):
        t = a((s, 1, 1))
        part(fr + '__wing', 'Paint', shell(c.wing(c.FRONT, nu, nv) * t, 3))
        part(re + '__wing', 'Paint', shell(c.wing(c.REAR, nu, nv) * t, 3))
        g = c.net(c.FRONT, 120, 9, (0.28, 0.97), (0.55, 1.0)) * t             # the bright line along the front wing's crown, where it is bolted on
        part(fr + '__trim', 'Chrome', rod(c.eased(c.even(g[:, 3], (22, 11, 6, 6)[L]) + a((0, 4, 0)), 4), 4, 4), last=1)
        # headlamps: a long pod that grows out of the body, a bright ring with its catch, the ribbed glass
        o, z = a((s * 378, 890, A + 418)), (0, 0.0, 1)
        pod = [(0, -300), (26, -288), (56, -245), (82, -170), (98, -95), (106, -40), (108, 0), (0, 0)]       # short: a longer one would come out through the name's strip
        pod = [pod[i] for i in lod(tuple(range(8)), (0, 2, 3, 5, 6, 7), (0, 3, 6, 7), (0, 3, 6, 7))]
        part(lamp + '__case', 'Paint', turned(pod, o, z, 40))
        part(lamp + '__ring', 'Chrome', turned([(106, -10), (116, -2), (112, 13), (100, 18), (97, 3), (106, -10)], o, z, 40), last=1)
        part(lamp + '__lens', 'Lens', turned([(0, 32), (48, 28), (82, 18), (99, 8), (0, 8)] if L < 2 else [(0, 28), (60, 20), (108, 3), (0, 3)], o, z, 36))
        if L == 0:
            part(lamp + '__fit', 'Chrome', *[box(*sorted((o[0] - 11, o[0] + 11)), *sorted((o[1] + d * 106, o[1] + d * 126)), A + 414, A + 436) + ' | bevel(all,4)' for d in both])
        # the parking lamps on the wings' fronts
        q = [a((s * 624, y, 0)) for y in (628, 640, 660, 687, 714, 734, 746)]
        front = lambda y: float(np.interp(y, (470, 590, 704, 830, 935), (558, 545, 502, 388, 185))) + A                  # noqa: E731
        q = [p + a((0, 0, front(p[1]) + 2)) for p in q]
        w = (8, 22, 29, 32, 29, 22, 8)
        sizes = [(12, v) for v in w] if L == 0 else None
        part(park + '__case', 'Chrome', taper(q, sizes, (0, 0.3, 0.95), 10) if L == 0 else taper(q[::3], ((12, 9), (14, 31), (12, 9)), (0, 0.3, 0.95), 8), last=2)
        part(park + '__lens', 'Ivory', taper([p + a((0, 0.3, 0.95)) * 9 for p in (q[1:-1] if L == 0 else q[1:6:2])], [(10, v * 0.62) for v in (w[1:-1] if L == 0 else (20, 32, 20))], (0, 0.3, 0.95), 12), last=1)
        # rear lamps: the ribbed drop for stop and direction, and the round one below
        q = [(614, 832, -3590), (616, 818, -3618), (612, 792, -3658), (606, 760, -3694), (600, 728, -3722), (594, 702, -3738), (590, 686, -3742)]
        w = (4, 17, 30, 37, 34, 22, 8)
        P = [a((s * x, y + 10, A + z_ - 8)) for x, y, z_ in q]
        up = (s * 0.1, 0.55, -0.83)
        part(back + '__case', 'Red', taper(P, [(6 + 0.62 * v, v) for v in w], up, 10) if L == 0 else taper(P[::3], ((6, 8), (26, 37), (9, 12)), up, 8), last=2)
        if L == 0:
            part(back + '__ring', 'Chrome', *[bead([P[i] + a(up) * (6 + 0.62 * w[i]) * np.cos(u) * 1.04 + np.array((1, 0, 0)) * w[i] * np.sin(u) * 1.04 for u in np.linspace(-1.5, 1.5, 6)], ((-2.5, -2), (2.5, -2), (2.5, 2), (-2.5, 2)), up) for i in (2, 3, 4)])
        q, up = (s * 560, 648, A - 3796), (s * 0.12, 0.35, -0.93)
        part(back + '__lens', 'Red', turned([(0, -20), (30, -20), (30, 18), (24, 27), (12, 32), (0, 33)], q, up, 20), last=1)
        part(back + '__base', 'Chrome', turned([(0, -24), (40, -24), (43, 2), (41, 13), (35, 19), (29, 20), (29, 10), (0, 10)], q, up, 22), last=1)
        # a flag on each front wing, as on the cars of staffs
        foot = a((s * 776, 912, A + 6))
        part(fr + '__staff', 'Chrome', rod([foot, foot + (0, 372, 0)], lod(5, 5, 6, 7), 6), *([turned([(0, 0), (15, 0), (15, 8), (9, 16), (8, 44), (0, 44)], foot, (0, 1, 0), 14), turned([(0, 0), (6, 2), (9, 8), (9, 15), (5, 24), (0, 27)], foot + (0, 370, 0), (0, 1, 0), 10)] if L == 0 else []), last=2)
        g = [[foot + a((s * (9 * np.sin(5.2 * u + 0.6) * u + 4 * u * v), 150 + 205 * v - 16 * u * u, -7 - 300 * u)) for u in np.linspace(0, 1, lod(13, 7, 4, 2))] for v in np.linspace(0, 1, lod(4, 3, 2, 2))]
        part(fr + '__flag', 'Flag', sheet(g, 2))

    # ================= running boards, mirrors, the arms that show where the car turns
    zf, zb = A - 955, A - 2515
    treads, rails = [], []
    for s in both:
        rings = []                                                          # its inner edge follows the body, 20 mm inside
        for z in (zf, A - 1120, A - 1330, zb):
            x = min(690, c.side_x(z, 330) - 20)
            # ... and its rear end the wing, which runs back as it goes outwards
            rings.append([(s * u, y, z - (38 + 0.34 * (u - 690) if z == zb else 0)) for u, y in c.rounded([(x, 352), (806, 350), (806, 304), (x, 312)], (2, 12, 10, 2), lod(3, 1, 0, 0))])
        treads.append(c.solid_of(rings))
        rails += [rod([(s * 803, y, zf - 2), (s * 803, y, zb - 75)], 7, 6) for y in (342, 312)] if L < 2 else [box(*sorted((s * 800, s * 810)), 306, 348, zb - 75, zf)]
        if L == 0:                                                          # two shorter ones beside the wing's end
            rails += [rod(c.spline([(s * x, 357, zf - 2), (s * x, 357, zf - l + 30), (s * x, 352, zf - l)], 6), 6, 6) for x, l in ((782, 330), (760, 190))]
            pass
    part('telo__boards', 'Black', *treads)
    # behind the doors' lower edges, where the lips end
    part('telo__sill', 'Black', *[sheet([[(s * (c.side_x(z, y) - 15), y, z) for z in (A - 940, A - 1350, A - 2530)] for y in (334, 408)], 3) for s in both], last=1)
    part('telo__rails', 'Chrome', *rails, last=2)
    for s, name in ((1, 'Cylinder10'), (-1, 'Cylinder13')):
        m = a((s * 800, 1262, A - 942))
        part(name + '__glass', 'Lens', turned([(0, -1), (53, -1), (53, -3), (0, -3)], m, (-s * 0.12, 0, -1), 24), last=0)
        part(name + '__mirror', 'Chrome', turned([(0, 0), (56, -4), (57, 4), (45, 17), (22, 25), (0, 26)], m, (s * 0.12, 0, 1), 24), last=1)
        z, y = A - 962, 1196
        x = c.side_x(z, y)
        part(name + '__arm', 'Chrome', rod(c.spline([(s * (x - 4), y, z), (s * (x + 34), y + 20, z + 3), (s * (x + 74), y + 42, z + 8), (s * 790, 1258, A - 936)], lod(7, 3, 3, 3)), 6, 8), turned([(0, -3), (17, -3), (17, 3), (10, 8), (0, 9)], (s * x, y, z), (s, 0.1, 0), 14), last=1)
        P = [(s * (c.side_x(A - 958, y) + d), y, A - 958) for y, d in ((990, 4), (1004, 13), (1090, 13), (1176, 11), (1188, 2))]
        part('telo__semaphore%s' % 'LR'[s > 0], 'Black', taper(P, ((15, 11), (17, 13), (17, 13), (17, 13), (15, 11)), (0, 0, 1), 10), last=1)

    # ================= bumpers and plates
    def path(mid_, drop, y, turn, n):
        P = [(-806, drop + 46), (-800, drop + 12), (-775, drop - 20), (-700, drop * 0.72), (-560, drop * 0.42), (-400, drop * 0.20), (-200, drop * 0.05), (0, 0)]
        P = P + [(-x, d) for x, d in P[-2::-1]]
        return [tuple(p) for p in c.spline([(turn * x, y, mid_ - turn * d) for x, d in P], n)]
    prof = [(-8, -47), (8, -46), (18, -26), (7, 0), (18, 26), (8, 46), (-8, 47)] if L == 0 else [(-8, -47), (12, -42), (17, -24), (8, 0), (17, 24), (12, 42), (-8, 47)] if L == 1 else [(-8, -47), (16, -26), (16, 26), (-8, 47)]
    n = (19, 13, 11, 9)[L]
    sect = lambda grow=0, k=1: ','.join('(%s,%s)' % (f(-u - (grow if u > 0 else 0)), f(v * k)) for u, v in prof[::-1])      # noqa: E731   outwards is -u on both bumpers
    for name, mid_, drop, y, turn in (('Loft06', 724, 172, 414, 1), ('Loft05', -4378, 150, 430, -1)):
        P = path(A + mid_, drop, y, turn, n)
        part(name + '__blade', 'Chrome', 'sweep([%s],%s,up=(0,0,1))' % (sect(), pts(P)))
        line_ = a(sorted((p[0], p[2]) for p in P))
        z_at = lambda x: float(np.interp(x, line_[:, 0], line_[:, 1]))        # noqa: E731,B023
        horns, clasps, irons = [], [], []
        for s in both:
            x, z = s * 478, z_at(478)
            H = [(-2, 132, 8, 12), (12, 124, 11, 17), (34, 92, 13, 21), (50, 40, 13, 22), (52, -20, 13, 22), (42, -78, 12, 20), (24, -122, 10, 17), (8, -142, 6, 11)]
            H = [H[i] for i in (0, 1, 2, 4, 5, 6, 7)] if L == 0 else H[::3] + [H[-1]]
            horns.append(taper([(x, y + h, z + turn * d) for d, h, _, _ in H], [(u, v) for _, _, u, v in H], (0, 0.05, turn), 10))
            if L == 0:
                for dx, grow in ((-34, 5), (34, 5)):
                    Q = [(x + dx + e_, y, z_at(x + dx + e_)) for e_ in (-7 * turn, 7 * turn)]
                    clasps.append('sweep([%s],%s,up=(0,0,1))' % (sect(grow, 1.09), pts(Q)))
            irons.append(strip(c.spline([(s * 478, y, z - turn * 6), (s * 450, y + 2, z - turn * 60), (s * 400, y + 8, z - turn * 130), (s * 380, y + 14, z - turn * 300)], lod(9, 5, 3, 3)), 46, 10))
        if name == 'Loft05' and L == 0:                                     # behind, the three ribs in the middle
            for dx in (-22, 0, 22):
                Q = [(dx + e_, y, z_at(dx + e_)) for e_ in (7, -7)]
                clasps.append('sweep([%s],%s,up=(0,0,1))' % (sect(7, 1.16), pts(Q)))
        part(name + '__horns', 'Chrome', *horns, last=2)
        part(name + '__clasps', 'Chrome', *clasps, last=0)
        part(name + '__irons', 'Chassis', *irons, last=1)
    bent = lambda x: A + (750, 750, 756, 766)[L] - 16 * (x / 236) ** 2                           # noqa: E731
    plate = c.rounded([(-236, 358), (236, 358), (236, 474), (-236, 474)], 14, lod(4, 2, 0, 0))
    slab = sheet([[(x, y, bent(x)) for x in np.linspace(-244, 244, lod(13, 7, 3, 2))] for y in (350, 482)], 4)
    part('Rectangle01__plate', 'Plate', slab + ' | intersect(%s)' % cutter_end(plate, A + 600, A + 800))
    if L == 0:
        part('Rectangle01__rim', 'Plate', loop([(x, y, bent(x) + 2) for x, y in spaced([(x * 0.985, 416 + (y - 416) * 0.95) for x, y in plate], 60, True)], 3, 5))
        part('Rectangle01__screws', 'Chrome', *[turned([(0, -1), (7, -1), (6, 3), (0, 5)], (s * 216, 416 + y, bent(216) + 2), (0, 0, 1), 8) for s in both for y in (-38, 38)])
