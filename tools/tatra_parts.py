"""The outside of the Tatra 57 A roadster (tools/tatra_source.py has the curves, and explains the axes and the tables)."""
import numpy as np

a = np.array
WINGS = {1: ('Loft06', 'Loft05'), -1: ('Loft01', 'Loft02')}                 # front and rear, by side
DOORS = {1: 'DOOR00', -1: 'DOOR01'}


def below_rim(c, P, by=6.0):
    """Of a closed outline (Z, Y) the run of points below the cockpit's rim, in order."""
    q = c.rim_side(300)
    P = np.asarray(P, float)
    under = P[:, 1] < np.interp(P[:, 0], q[::-1, 0], q[::-1, 1]) - by
    first = next(i for i in range(len(P)) if under[i] and not under[i - 1])
    P, under = np.roll(P, -first, 0), np.roll(under, -first)
    return P[:int(np.argmin(under)) if not under.all() else len(P)]


def lid(c, x, z, out=0.0):
    """A place of the rumble seat's lid, given where it is when closed (x, z and `out` above the deck), with the lid open."""
    y0, z0 = c.LID_AT
    p = c.on_top(x, z, out) - (0, y0, z0)
    t = np.radians(90 + c.LID_TILT - 11)
    return a((p[0], y0 + p[1] * np.cos(t) + p[2] * np.sin(t), z0 + p[2] * np.cos(t) - p[1] * np.sin(t)))


def parts(c, L, let, part, both):
    box, rod, strip, turned, sheet, cutter, cutter_end, cutter_top, outline, on_side, f, pts = (
        c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.cutter_top, c.outline, c.on_side, c.f, c.pts)
    loop, bead, spaced, taper, A = c.loop, c.bead, c.spaced, c.taper, c.AXLE
    lod = lambda *v: c.pick(L, *v)                                                   # noqa: E731

    def shell(G, t):
        """A skin t thick whose outside is the net G."""
        return sheet(c.pushed(G, -t / 2), t)

    # ================= the body: one skin and its openings
    G = c.skin(c.NOSE, c.TAIL, lod(58, 40, 22, 14), lod(22, 15, 10, 8))
    top = [tuple(q) for q in c.rim_side(lod(40, 24, 14, 9))]
    let('_cockpit', cutter([*top, (top[-1][0], 1500), (top[0][0], 1500)], -800, 800))
    gap = lod(3, 3, -2, -3)                                                 # far away the doors close without a gap: it would be a line of daylight
    let('_doorsR', cutter(outline(c.DOOR, gap), 400, 800))
    let('_doorsL', cutter(outline(c.DOOR, gap), -800, -400))
    let('_arches', 'cyl(404,1600,segs=%d,axis="y",at=(%s,0,335)) | cut(box(900,1032,900,at=(%s,0,335)))' % (lod(48, 24, 14, 8), f(c.REAR_AXLE), f(c.REAR_AXLE)))
    let('_hatch', cutter_top(outline(c.HATCH), 600, 1200))
    let('_hollow', turned([(0, -96), (356, -96), (356, 300), (0, 300)], c.SPARE_AT, c.SPARE_OUT, exactly=(36, 24, 14, 10)[L]))
    openings = ' | cut(_cockpit) | cut(_doorsR) | cut(_doorsL)'
    part('Mesh07__skin', 'Paint', shell(G, lod(7, 7, 6, 6)) + openings + ' | cut(_hatch) | cut(_arches) | cut(_hollow)')
    # the volume below the skin: what stands in the hatch and the hollow ends at it
    let('_under', c.solid_of([np.vstack((q, [(q[-1][0], 200, q[-1][2]), (q[0][0], 200, q[0][2])])) for q in c.skin(A - 1950, c.TAIL, (16, 12, 8, 6)[L], (14, 10, 7, 5)[L], 5.0)]))
    part('Mesh07__hollow', 'Paint', turned([(0, -92), (352, -92), (352, 120), (346, 120), (346, -86), (0, -86)], c.SPARE_AT, c.SPARE_OUT, exactly=(36, 24, 14, 10)[L]) + ' | intersect(_under)')
    let('_thick', shell(c.skin(A - 830, A - 1690, (14, 11, 8, 5)[L], (20, 14, 10, 8)[L]), lod(21, 21, 22, 20)))
    let('_inner', sheet(c.skin(A - 830, A - 1690, (9, 8, 6, 5)[L], (14, 11, 9, 7)[L], 27.0), 6))
    if L == 0:
        let('_pocket', sheet(c.skin(A - 830, A - 1690, 8, 14, 41.0), 4))

    # ---- the cockpit's rim: a piped edge; its run over each door goes with the door
    R, back, _, scuttle = c.rim(90, lod(17, 9, 5, 4))
    o = a(c.outline(c.DOOR))
    cross = np.array([sum(((p[1] > r[1]) != (q[1] > r[1])) and r[2] < (q[0] - p[0]) * (r[1] - p[1]) / (q[1] - p[1]) + p[0] for p, q in zip(o, np.roll(o, -1, 0))) % 2 for r in R]) == 1
    i0, i1 = np.flatnonzero(cross)[[0, -1]]
    thin = lambda P, n: c.even(P, max(2, n), 40)                            # noqa: E731
    sink = lambda P, s=1: P * (s, 1, 1) + a((-s * 11, 1, 0))                 # noqa: E731
    fore, aft = thin(R[:i0 + 1], lod(9, 5, 3, 2)), thin(R[i1:], lod(12, 7, 4, 3))
    ring = np.vstack((sink(aft), back[1:-1], sink(aft, -1)[::-1]))
    front = np.vstack((sink(fore, -1)[::-1], scuttle[1:-1], sink(fore)))
    part('Mesh07__rim', 'Cloth', *[rod(c.eased(P, 9), 9, lod(6, 5, 4, 3)) for P in (ring, front)], last=2)

    # ================= the doors: hinged behind, the handle in front
    for s, side in ((1, 'R'), (-1, 'L')):
        name = DOORS[s]
        lo, hi = (400, 800) if s > 0 else (-800, -400)
        part(name + '__panel', 'Paint', '_thick | intersect(%s) | cut(_cockpit)' % cutter(outline(c.DOOR), lo, hi))
        part(name + '__card', 'Cloth', '_inner | intersect(%s) | cut(_cockpit)' % cutter(outline(c.DOOR, -5), lo, hi))
        part(name + '__rim', 'Cloth', rod(c.eased(sink(thin(R[i0:i1 + 1], lod(16, 9, 5, 3)), s), 9), 9, lod(7, 5, 4, 3)), last=2)
        # a lip behind the door's edge, so that no daylight comes through the gap
        ring = spaced(below_rim(c, outline(c.DOOR)), (170, 190, 300, 400)[L], close=40)
        edge = np.gradient(ring, axis=0)
        edge /= np.linalg.norm(edge, axis=1)[:, None]
        edge = np.stack((edge[:, 1], -edge[:, 0]), 1) * np.sign(np.cross(ring[1] - ring[0], ring.mean(0) - ring[0]))
        part('Mesh06__lip' + side, 'Black', sheet([[(s * (c.side_x(z, y) - 13), y, z) for z, y in q] for q in (ring + edge * 24, ring - edge * 26)], 3) + ' | cut(_cockpit)', last=1)
        # outside: the handle, the lock, two hinges
        zh, yh = A - 950, 822
        x = c.side_x(zh, yh)
        part(name + '__handle', 'Chrome', rod([(s * (x - 6), yh, zh), (s * (x + 34), yh, zh)], 8, 10),
             taper([(s * (x + 31), yh, zh + 12), (s * (x + 34), yh, zh - 6), (s * (x + 37), yh - 1, zh - 34), (s * (x + 37), yh - 2, zh - 66), (s * (x + 31), yh - 3, zh - 92)], ((9, 8), (11, 8), (9, 6), (7, 5), (4, 3)), n=8), last=1)
        if L == 0:
            part(name + '__boss', 'Chrome', turned([(0, -3), (18, -3), (18, 2), (14, 6), (11, 10), (0, 10)], (s * x, yh, zh), (s, 0, 0), 14),
                 turned([(0, -3), (11, -3), (11, 2), (8, 4), (0, 4)], (s * c.side_x(zh + 8, yh + 62), yh + 62, zh + 8), (s, 0, 0), 10))
        part(name + '__hinges', 'Paint', *[turned([(0, 0), (8, 0), (8, 46), (0, 46)], (s * (c.side_x(z, y) + 4), y - 23, z), (0, 1, 0), exactly=6) for z, y in ((A - 1634, 738), (A - 1624, 560))], last=0)
        if L == 0:
            # inside: the lock's case with its lever, a strap to pull the door shut, a gathered pocket
            zi, yi = A - 1000, 800
            xi = c.side_x(zi, yi) - 31
            part(name + '__lock', 'Black', c.solid_of([[(s * u, y, z) for y, z in c.rounded([(yi - 52, zi - 44), (yi - 52, zi + 44), (yi + 48, zi + 44), (yi + 48, zi - 44)], 8, 2)] for u in (xi + 3, xi - 11)]))
            part(name + '__inside', 'Chrome', turned([(0, -2), (11, -2), (10, 14), (0, 16)], (s * (xi - 10), yi + 22, zi + 14), (-s, 0, 0), 12),
                 taper([(s * (xi - 21), yi + 22, zi + 18), (s * (xi - 23), yi + 24, zi - 14), (s * (xi - 24), yi + 30, zi - 62)], ((8, 4), (6, 4), (7, 5)), (0, 1, 0), 8),
                 *[box(*sorted((s * (c.side_x(z, 776) - 32), s * (c.side_x(z, 776) - 42))), 764, 788, z - 16, z + 16) for z in (A - 1160, A - 1280)])
            part(name + '__strap', 'Cloth', bead(c.spline([(s * (c.side_x(z, 776) - 40 - d), 776 - d * 0.5, z) for z, d in ((A - 1160, 0), (A - 1186, 20), (A - 1220, 27), (A - 1254, 20), (A - 1280, 0))], 9), ((-11, -3), (11, -3), (11, 3), (-11, 3)), (s, 0.01, 0)))
            bag = ([(A - 1560, 520), (A - 1575, 722), (A - 1130, 722), (A - 1110, 520)], (60, 10, 10, 60))
            part(name + '__pocket', 'Cloth', '_pocket | intersect(%s)' % cutter(outline(bag), lo, hi))
            hem = spaced([(A - 1572, 722), (A - 1133, 722)], 22)
            part(name + '__hem', 'Cloth', rod([(s * (c.side_x(z, y) - 43 - 4 * (i % 2)), y + 2, z) for i, (z, y) in enumerate(hem)], 6, 4))

    # ================= the bonnet: three pressed ribs on each side, the bright fin on its front
    ribs = ((-682, 874, -186, 876, 11), (-666, 807, -300, 810, 10), (-650, 743, -402, 747, 9))
    rows = []
    for s in both:
        for z0, y0, z1, y1, w in ribs:
            u = np.linspace(0, 1, lod(12, 7, 4, 2))
            P = on_side([(A + z0 + (z1 - z0) * t, y0 + (y1 - y0) * t) for t in u], 0, s)
            rows.append(bead(P, ((-w, -2), (w, -2), (w * 0.45, 7), (-w * 0.45, 7)) if L == 0 else ((-w, -2), (w, -2), (0, 8)), (s, 0.05, 0)))
    part('Mesh07__ribs', 'Paint', *rows, last=2)
    on = lambda x, y, d=0.0: a((x, y, float(c.grille(x, y)))) + a((0, 0.347, 0.938)) * d        # noqa: E731
    fin = [(136, 3, 5), (124, 12, 8), (96, 18, 8), (40, 17, 7), (-40, 14, 6), (-130, 9, 5), (-190, 2, 3)]
    fin = fin if L == 0 else fin[::2]
    part('Mesh07__fin', 'Chrome', taper([a((0, c.top_y(A + z, 0) + h * 0.5, A + z)) for z, h, w in fin], [(h * 0.5 + 3, w) for z, h, w in fin], n=8), last=2)

    # ================= the nose: its face round the grille, the bright frame that ends in a point, the bars in the body's colour
    e = c.section(c.NOSE)
    hi = e[:, 1].max()
    at = np.sin(np.linspace(0, np.pi / 2, lod(11, 8, 6, 5)))
    ys = np.concatenate(([384, 420, 470, 540, 640, 760] if L == 0 else [384, 424, 500, 700] if L == 1 else [384, 640], 860 + (hi - 1.5 - 860) * at))
    wide = lambda y: float(np.interp(y, e[:, 1], e[:, 0]))                  # noqa: E731
    lines = np.linspace(-1, 1, lod(13, 11, 7, 5))
    let('_mouth', cutter_end(outline(c.GRILLE_FRAME), A - 100, A + 600))
    part('Mesh07__face', 'Paint', sheet([[on(t * wide(y), y, -2) for t in lines] for y in ys], 4) + ' | cut(_mouth)')
    o = a(outline(c.GRILLE_FRAME))

    def reach(y):                                                          # half width of the grille at y
        xs = [p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]) for p, q in zip(o, np.roll(o, -1, 0)) if (p[1] > y) != (q[1] > y)]
        return max(xs, default=0.0)
    ys = ((420, 500, 590, 690, 800, 890, 940, 968, 986), (420, 500, 600, 710, 830, 920, 965, 986), (430, 510, 620, 760, 900, 966), (430, 560, 780, 966))[L]
    part('Mesh07__grilleback', 'Black', sheet([[on(t * min(reach(min(y, lod(950, 950, 966, 966))) + lod(34, 30, 28, 28), wide(y) - 10), y, lod(-34, -28, -5, -5)) for t in np.linspace(-1, 1, lod(9, 7, 7, 5))] for y in ys], 3))
    bars = []
    if L < 2:
        m = 29 if L == 0 else 13
        for k in range(m):
            y = 447 + (972 - 447) * (k + 0.5) / m
            w = reach(y) - 2
            blade = ((-7, 2), (-4.5, 4), (8, -13)) if L == 0 else ((-11, -4), (-6, 5), (11, -10))
            bars += [bead([on(s * 5, y, -7), on(s * w, y, -7)], blade, (0, 0.347, 0.938)) for s in both if w > 16]
    part('Mesh07__bars', 'Paint', *bars, last=1)
    way = a([on(x, y, 1) for x, y in spaced(o, lod(95, 110, 220, 400), True)])
    frame = ((-8, -6), (8, -6), (8, 3), (3, 8), (-3, 8), (-8, 3)) if L == 0 else ((-8, -5), (8, -5), (0, 8))
    part('Mesh07__frame', 'Chrome', bead(way, frame, (0, 0.347, 0.938), True), last=2)
    part('Mesh07__middle', 'Chrome', bead([on(0, y, 1) for y in np.linspace(428, 962, lod(7, 4, 2, 2))], ((-6, -12), (6, -12), (6, 3), (0, 9), (-6, 3)) if L == 0 else ((-7, -8), (7, -8), (0, 8)), (0, 0.347, 0.938)), last=2)
    out = (0, 0.347, 0.938)
    part('Mesh07__badge', 'Red', turned([(0, 0), (27, 0), (27, 9), (22, 13), (0, 15)], on(0, 972, 2), out, 26), last=2)
    part('Mesh07__badgering', 'Chrome', turned([(26, -2), (33, -2), (33, 9), (29, 13), (26, 9), (26, -2)], on(0, 972, 2), out, 26), taper([on(0, 995, 2), on(0, 1012, -8), a((0, c.top_y(A + 120, 0) + 2, A + 120))], ((6, 12), (6, 7), (5, 5)), (0, 0.8, 0.6), 8), last=1)
    if L == 0:                                                              # its point below
        part('Mesh07__point', 'Chrome', taper([on(0, 410, 1), on(0, 424, 4), on(0, 446, 4), on(0, 472, 2)], ((3, 3), (7, 11), (7, 9), (5, 5)), out, 8))

    # ================= wings with the running boards, what is on them
    edge = lambda P: np.array([[q[1], q[2], q[0]] for q in P])              # noqa: E731
    for s in both:
        t = a((s, 1, 1))
        fr, re = WINGS[s]
        F = c.net(c.front(), lod(45, 30, 14, 9), lod(15, 11, 7, 5))
        for q in F[:, -1]:
            q[0] = min(q[0], c.side_x(q[2], q[1]) - 20)
        part(fr + '__wing', 'Paint', shell(F * t, 4))
        part(re + '__wing', 'Paint', shell(c.wing(c.rear(), lod(33, 24, 11, 8), lod(14, 11, 7, 5)) * t, 4))
        if L < 2:                                                           # the rolled edge of the openings
            part(fr + '__roll', 'Paint', rod(c.eased(c.even(edge([r[0] for r in c.front()[1:-3]]) * t, lod(26, 14, 8, 6), 60), 6), 5, 5))
            part(re + '__roll', 'Paint', rod(c.eased(c.even(edge([r[0] for r in c.rear()]) * t, lod(24, 13, 8, 6), 60), 6), 5, 5))
        # the rubber on the board, in front it rises with the wing and ends in a curve; its bright edge
        bend = [(A - 2142, 259), (A - 960, 259), (A - 905, 282), (A - 862, 318), (A - 836, 360), (A - 812, 420), (A - 812, 700), (A - 2142, 700)]
        part(fr + '__board', 'Rubber', sheet((c.pushed(F, lod(2, 2, 4, 6)) * t)[F[:, 4, 2] < A - 600], 5) + ' | intersect(%s)' % cutter(bend, -800, 800))
        M = c.pushed(F, lod(5, 5, 7, 9))                                        # where the line meets the rubber
        line = [(-2140, 259), (-1500, 259), (-960, 259), (-905, 282), (-862, 320), (-836, 360), (-812, 418)]
        P = []
        for z, y in c.spline([(z + A, y, 0) for z, y in line], lod(22, 12, 6, 4))[:, :2]:
            row = a([[np.interp(z, q[::-1, 2], q[::-1, k]) for k in (0, 1)] for q in M.transpose(1, 0, 2)])
            j = next(j for j in range(len(row) - 1) if row[j, 1] <= y < row[j + 1, 1])
            P.append((s * float(np.interp(y, row[j:j + 2, 1], row[j:j + 2, 0])), y, z))
        part(fr + '__trim', 'Chrome', rod(c.eased(P, 5), lod(5, 5, 6, 6), 5), last=2)
        # the piping between the wings and the body
        seam = [(q[4], q[5]) for q in c.FRONT_LINES[1:]]
        seams = [c.spline([(z + A, y, 0) for z, y in P], n)[:, :2] for P, n in ((seam, lod(36, 24, 10, 6)), ([(q[2], q[3]) for q in c.REAR_LINES] + [(c.REAR_EDGE[-1][0], c.REAR_EDGE[-1][2] + 5)], lod(28, 20, 10, 6)))]
        part('Mesh07__piping' + 'LR'[s > 0], 'Rubber', *[rod(c.eased([(s * (c.side_x(z, y) + 1), y + 2, z) for z, y in q], 5), 4.5, 4) for q in seams], last=1)
        # the headlamp: a bright drop on a stalk
        lamp = {1: 'Cylinder02', -1: 'Cylinder03'}[s]
        o_, ahead = a((s * 400, 884, A + 176)), (0, 0, 1)
        drop = [(0, -236), (16, -230), (40, -205), (70, -158), (93, -100), (107, -45), (112, 0), (0, 0)]
        drop = [drop[i] for i in lod(tuple(range(8)), (0, 2, 3, 4, 6, 7), (0, 3, 5, 6, 7), (0, 3, 6, 7))]
        part(lamp + '__case', 'Chrome', turned(drop, o_, ahead, 40))
        part(lamp + '__ring', 'Chrome', turned([(108, -12), (118, -5), (116, 11), (104, 17), (101, 4), (108, -12)], o_, ahead, 40), last=1)
        part(lamp + '__lens', 'Lens', turned([(0, 32), (48, 28), (84, 18), (103, 7), (0, 7)] if L < 2 else [(0, 28), (60, 20), (112, 3), (0, 3)], o_, ahead, 36))
        x = c.side_x(A + 62, 862)
        part(lamp + '__stalk', 'Chrome', rod([(s * (x - 8), 862, A + 62), (s * 330, 866, A + 74), (s * 352, 872, A + 92)], 17, 12), last=2)
        if L == 0:
            part(lamp + '__fit', 'Chrome', turned([(0, -6), (32, -6), (32, 3), (24, 9), (0, 9)], (s * x, 862, A + 62), (s, 0.05, 0.25), 18), box(*sorted((o_[0] - 10, o_[0] + 10)), o_[1] + 106, o_[1] + 126, A + 168, A + 188) + ' | bevel(all,4)')
        # the lamps that show where it turns, on the wings' fronts, and the rear lamps
        for name, P, x, y, way, mat in (({1: 'Object14', -1: 'Object13'}[s], c.front(), 640, 655, 1, 'Amber'), ({1: 'Object07', -1: 'Object12'}[s], c.rear(), 655, 560, -1, 'Red')):
            p, n = c.on_wing(P, x, y, way)
            n = n * (0.5, 0.45, 1)                                          # it looks more along the car than the sheet does
            n /= np.linalg.norm(n)
            p, n = p * t, n * t
            part(name + '__case', 'Chrome', turned([(0, -30), (34, -30), (36, 6), (44, 9), (46, 15), (42, 21), (35, 23), (34, 14), (0, 14)], p, n, 20), last=2)
            part(name + '__lens', mat, turned([(0, 10), (36, 10), (35, 26), (26, 36), (12, 41), (0, 42)], p, n, 24))

    # ================= the windscreen: bright posts on brackets, the pane, the rubber on which it stands
    X = 556.0
    foot = [(x, c.screen_foot(x) + 9) for x in np.linspace(-X + 10, X - 10, lod(13, 9, 5, 3))]
    pane = [*foot, (X, foot[-1][1] + 6), (X, 1308), (-X, 1308), (-X, foot[0][1] + 6)]
    tip = (0, 0.339, 0.941)
    if L == 0:
        part('Object05__pane', 'Glass', sheet([[c.screen(x, y) for x in (-X - 20, 0, X + 20)] for y in (860, 1330)], 6) + ' | intersect(%s)' % cutter_end(pane, A - 1200, A - 700))
    posts = []
    for s in both:
        posts.append(taper([c.screen(s * (X + 6), y, 0) for y in (868, 884, 960, 1120, 1314, 1320)], ((6, 6), (12, 8), (11, 8), (9, 8), (8, 8), (5, 5)) if L < 2 else ((10, 8),) * 6, tip, 8))
    part('ram__posts', 'Chrome', *posts)
    part('ram__top', 'Chrome', rod([c.screen(x, 1311, 0) for x in (-X, 0, X)], lod(7, 7, 8, 9), 6))
    part('ram__foot', 'Rubber', bead([c.screen(x, y - 6, 0) for x, y in foot], ((-9, -9), (9, -9), (5, 9), (-5, 9)) if L == 0 else ((-9, -8), (9, -8), (0, 9)), tip), last=2)
    if L < 2:
        plates, knobs, mirrors, glasses = [], [], [], []
        for s in both:
            # the bracket's foot on the scuttle's side, the clamp's wing nut
            P = [(s * (c.side_x(z, y) + 3), y, z) for z, y in ((A - 872, 850), (A - 878, 880), (A - 892, 920), (A - 908, 960))]
            plates.append(taper(P, ((11, 5), (16, 7), (14, 7), (8, 4)), (0, 0.1, 1), 8))
            k = c.screen(s * (X + 12), 1058, 0)
            knobs += [turned([(0, 0), (16, 0), (16, 8), (10, 14), (10, 24), (0, 26)], k, (s, 0, 0), 10), taper([k + (s * 20, 0, -24), k + (s * 22, 0, 0), k + (s * 20, 0, 24)], ((9, 3), (4, 4), (9, 3)), (0, 1, 0), 8) if L == 0 else '']
            # a round mirror on an arm from the post
            m = a((s * 668, 1216, A - 1030))
            mirrors += [rod([c.screen(s * (X + 8), 1196, 0), a((s * 622, 1204, A - 1012)), m + (0, -4, 10)], 5, 8), turned([(0, 20), (22, 17), (44, 8), (50, 0), (50, -4), (0, -4)], m, (s * 0.12, 0, 1), 24), turned([(0, -12), (13, -12), (13, 12), (0, 12)], c.screen(s * (X + 6), 1196, 0), tip, 12)]
            glasses.append(turned([(0, -3), (46, -3), (46, -6), (0, -6)], m, (s * 0.12, 0, 1), 24))
        part('ram__brackets', 'Chrome', *plates, *knobs)
        part('ram__mirrors', 'Chrome', *mirrors)
        part('ram__glasses', 'Lens', *glasses, last=0)
    if L == 0:
        arms, blades = [], []
        for s in both:                                                      # two wipers that hang from the upper edge
            o_, e1 = c.screen(s * 300, 1300, 6), c.screen(s * 214, 1160, 12)
            arms += [turned([(0, -20), (11, -20), (11, 4), (6, 12), (0, 13)], o_, tip, 12), taper([o_ + a((0, 2, 8)), (o_ + e1) / 2 + a((0, 3, 10)), e1], ((3, 5), (3, 4), (2.5, 3)), tip, 6)]
            u = (e1 - o_) / np.linalg.norm(e1 - o_)
            blades.append(bead([c.screen(*(e1 + u * d)[:2], 8) for d in (-95, 0, 95)], ((-2, -5), (2, -5), (4, 4), (-4, 4)), tip))
        part('ram__wiperarms', 'Chrome', *arms)
        part('ram__wipers', 'Black', *blades)

    # ================= behind the seats: the folded hood with its straps, the rumble seat's open lid, the spare wheel
    u = np.linspace(-1, 1, lod(21, 13, 8, 5))
    side = np.abs(u) ** 3.2
    P = np.stack((575 * np.sin(u * np.pi / 2) ** 1 * 1.0, 1076 - 34 * u * u - 205 * side, A - 2000 + 40 * u * u + 225 * side), 1)
    P[:, 0] = np.sign(u) * np.minimum(np.abs(u) ** 0.9 * 618, 618 - 0.0 * u)
    thick, deep = 64 - 30 * side, 138 - 84 * side
    part('Mesh07__hood', 'Hood', taper(P, list(zip(thick, deep)), (0, 0.90, 0.44), 14))
    if L < 2:
        belts, irons = [], []
        for x in (-330, 330):
            q = [np.interp(x, P[:, 0], v) for v in (P[:, 1], P[:, 2], thick, deep)]
            way = a([np.interp(x + d, P[:, 0], P[:, k]) for d in (-60, 60) for k in (0, 1, 2)]).reshape(2, 3)
            side_ = np.cross(way[1] - way[0], (0, 0.90, 0.44))
            side_ /= np.linalg.norm(side_)
            up = np.cross(side_, way[1] - way[0]) / np.linalg.norm(way[1] - way[0])
            ring = [a((x, q[0], q[1])) + up * (q[2] + 4) * np.cos(t) + side_ * (q[3] + 4) * np.sin(t) for t in np.linspace(0, 2 * np.pi, (12, 10)[L], endpoint=False)]
            belts.append(bead(ring, ((-13, -2), (13, -2), (13, 3), (-13, 3)), (1, 0, 0), True) if L else 'sweep(rect2d(4,26),%s,closed=true,up=(0,1,0))' % pts(ring))
        for s in both:                                                      # the irons it turns on, before and behind
            j = a((s * (c.side_x(A - 1790, 690) + 9), 690, A - 1790))
            irons += [strip(c.eased([j, a((s * 617, 800, A - 1835)), a((s * 606, 880, A - 1880))], 9), 17, 6, up=(0, 0, 1)), strip(c.eased([j + (s * 3, 0, 0), a((s * 622, 790, A - 1772)), a((s * 612, 872, A - 1780))], 9), 14, 6, up=(0, 0, 1)), turned([(0, -12), (15, -12), (15, 6), (10, 11), (0, 12)], j, (s, 0, 0), 14)]
        part('Mesh07__straps', 'Seat', *belts)
        part('Mesh07__irons', 'Chrome', *irons)
    nu, nv = lod(8, 6, 4, 3), lod(9, 7, 5, 3)
    half = lambda z: 430 + 32 * (A - 2128 - z) / 572                        # noqa: E731
    zs = np.linspace(A - 2686, A - 2134, nu)
    lid_ = [[lid(c, t * (half(z) - 4), z) for t in np.linspace(-1, 1, nv)] for z in zs]
    o = c.rounded([(-426, A - 2133), (426, A - 2133), (458, A - 2687), (-458, A - 2687)], (44, 44, 70, 70), lod(5, 3, 1, 0))
    n = a(lid(c, 0, A - 2400, 1)) - lid(c, 0, A - 2400)
    corners = c.solid_of([[lid(c, x, z) + n * d for x, z in o] for d in (-90, 60)])
    part('Mesh05__lid', 'Paint', sheet(c.pushed(a(lid_), 0) - n * 11, 22) + ' | intersect(%s)' % corners)
    # the back rest on its inside
    k = lod(3, 2, 1, 1)
    u = np.linspace(0, 1, nu * k - (k - 1))
    rows = []
    for v in u:
        z = A - 2668 + 508 * v
        fat = 26 + 30 * (4 * v * (1 - v)) ** 0.35
        rows.append([lid(c, t * (half(z) - 30), z) - n * (22 + fat * (1 - abs(t) ** 6 * 0.55)) for t in np.linspace(-1, 1, nv + 2)])
    rows = a(rows)
    part('Mesh05__rest', 'Seat', sheet(rows + n * 15, 30))
    if L == 0:
        part('Mesh05__welt', 'Cloth', loop(c.spaced([*rows[0], *rows[1:-1, -1], *rows[-1][::-1], *rows[1:-1, 0][::-1]], 85, True), 5.5, 4))
        part('Mesh05__grip', 'Chrome', taper([lid(c, x, A - 2180, d) for x, d in ((-60, 2), (-44, 16), (0, 20), (44, 16), (60, 2))], ((5, 6), (6, 7), (7, 9), (6, 7), (5, 6)), n, 8))
        part('Mesh05__arms', 'Steel', *[strip([a((s * 452, 850, A - 2560)), lid(c, s * 440, A - 2560, -24)], 18, 5, up=(0, 0, 1)) for s in both])
    from tatra_inside import wheel_at
    wheel_at(c, L, part, 'Mesh07__spare', c.SPARE_AT, c.SPARE_OUT, spare=True)

    # ================= bumpers and plates
    def blade(mid, drop, y, turn, n, half_):
        q = [(0, 0), (0.25, 0.04), (0.5, 0.16), (0.75, 0.42), (0.92, 0.72), (1.0, 1.0)]
        q = [(-x, d) for x, d in q[:0:-1]] + q
        return [tuple(p) for p in c.spline([(turn * x * half_, y, mid - turn * d * drop) for x, d in q], n)]
    prof = [(-3, -43), (4, -42), (11, -24), (7, -8), (7, 8), (11, 24), (4, 42), (-3, 43)] if L == 0 else [(-3, -42), (9, -26), (9, 26), (-3, 42)]
    sect = ','.join('(%s,%s)' % (f(-u), f(v)) for u, v in prof[::-1])
    for name, mid, drop, y, turn, half_, hold in (('Object01', 522, 118, 318, 1, 752, 250), ('Object03', -3548, 150, 322, -1, 752, 290)):
        P = blade(A + mid, drop, y, turn, lod(19, 13, 9, 7), half_)
        part(name + '__blade', 'Chrome', 'sweep([%s],%s,up=(0,0,1))' % (sect, pts(P)))
        line = a(sorted((p[0], p[2]) for p in P))
        z_at = lambda x: float(np.interp(x, line[:, 0], line[:, 1]))          # noqa: E731,B023
        part(name + '__irons', 'Chassis', *[strip(c.spline([(s * 290, y, z_at(290) - turn * 5), (s * 280, y, z_at(290) - turn * 60), (s * hold, y - 10 * (turn < 0), z_at(290) - turn * 150), (s * hold, y - 26 * (turn < 0), z_at(290) - turn * 330)], lod(8, 4, 3, 3)), 44, 9) for s in both], last=1)
        if L == 0:
            part(name + '__bolts', 'Chrome', *[turned([(0, -2), (15, -2), (15, 4), (9, 9), (0, 10)], (s * 290, y, z_at(290) + turn * 7), (0, 0, turn), 14) for s in both])
    flat = c.rounded([(-236, -47), (236, -47), (236, 47), (-236, 47)], 10, lod(3, 1, 0, 0))
    for name, mid, tilt, back_ in (('Rectangle03', a((0, 318, A + 548)), a((0, 1, 0.0)), a((0, 0, -1))), ('Rectangle04', a((0, 425, A - 3462)), a((0, 0.90, 0.436)), a((0, 0.436, -0.90)))):
        d_ = back_ * (1 if name == 'Rectangle04' else -1)                     # outwards
        part(name + '__plate', 'Plate', c.solid_of([[mid + a((x, 0, 0)) + tilt * y + d_ * d for x, y in flat] for d in (0, 4)]))
        if L == 0:
            part(name + '__rim', 'Black', loop([mid + a((x, 0, 0)) + tilt * y + d_ * 2 for x, y in spaced(flat, 90, True)], 4, 5))
            part(name + '__stays', 'Chassis', *[rod([mid + a((x, 0, 0)) + tilt * y + d_ * 1, mid + a((x, 0, 0)) + tilt * y - d_ * (16 if name == 'Rectangle03' else 58)], 7, 8) for x in (-150, 150) for y in ((0,) if name == 'Rectangle03' else (-25, 25))])
