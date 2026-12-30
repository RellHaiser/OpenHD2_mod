"""The list of parts of the Krupp Protze (tools/krupp_source.py has the curves and explains the axes; the helpers are citroen_source.py's).

At most 50,000 vertices for the nearest level (docs/Vehicle_Pipeline.md). The lorry has eight wheels, two of them the spares that turn along at its sides: a vertex in the wheel
counts eight times.
"""
import numpy as np

import citroen_source as cs

both = (1, -1)


def grown(P, out):
    """The closed outline P (2D, any way round) moved out by `out`."""
    P = np.asarray(P, float)
    e = np.roll(P, -1, 0) - P
    area = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    n = np.stack((e[:, 1], -e[:, 0]), 1) / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None] * np.sign(area)
    a = np.roll(n, 1, 0)
    return P + (n + a) * (out / np.maximum(1 + (n * a).sum(1), 0.5))[:, None]


def across(P, y):
    """Where the closed outline P (x, y) has its left and right end at the height y."""
    P = np.asarray(P, float)
    x = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(P, np.roll(P, -1, 0)) if (a[1] > y) != (b[1] > y)]
    return min(x), max(x)


def parts(c, L, let, part):
    box, rod, strip, turned, sheet, cutter, cutter_end, outline, on_side, f, pt, pts, seg = (
        c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.outline, c.on_side, c.f, c.pt, c.pts, c.seg)
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731
    z0, z1 = c.BED
    X, TOP, SEAM, DECK = c.X, c.TOP, c.SEAM, c.DECK

    def shell(G, t):
        """A skin t thick whose outside is the net G."""
        return sheet(c.pushed(G, -t / 2), t)

    def band(P, wide, thick, up, closed=False):
        """A flat strip lying across `up`."""
        return 'sweep(rect2d(%s,%s),%s,%sup=(%.3f,%.3f,%.3f))' % (f(wide), f(thick), pts(P), 'closed=true,' if closed else '', up[2], -up[0], up[1])

    def beam(p, q, wide, high, n=1):
        """A wooden or steel bar from p to q, upright; n lengths."""
        p, q = a(p, float), a(q, float)
        return strip([p + (q - p) * t for t in np.linspace(0, 1, n + 1)], high, wide)

    def sbox(s, x0, x1, *rest):
        """A box on the side s."""
        return box(*sorted((s * x0, s * x1)), *rest)

    def flat(s, P, x0, x1):
        """An outline (z, y) as a plate on the side s."""
        return cutter(P, *sorted((s * x0, s * x1)))

    def bolt(at, to, r=9, h=7):
        return turned([(0, h), (r, h), (r, -2)], at, to, 6, exactly=6)

    def rings(R):
        """Closed outlines one behind the other as a thin skin."""
        return 'sheet([%s],t=3,closed=true)' % ','.join(pts(r) for r in R)

    # ================= cowl and bonnet: one skin; its inside in the cab; firewall, floor, tunnel
    nq = lod(17, 10, 7, 5)
    part('telo__skin', 'Paint', shell(c.skin(c.BACK, c.JOINT + 1, lod(12, 7, 5, 3), nq), lod(8, 12, 16, 20)))      # (thicker than what the farther levels weld together)
    part('telo__bonnet', 'Paint', shell(c.skin(c.JOINT - 1, c.FRONT_Z, lod(12, 6, 4, 3), nq), 5))
    ring = c.section(c.JOINT, lod(16, 10, 8, 6))
    ring = np.vstack((ring, (ring * (-1, 1, 1))[-2::-1]))
    part('telo__cowlbead', 'Paint', rod(ring[2:-2], 6, 4), last=0)
    part('telo__lining', 'Inside', sheet(c.pushed(c.skin(1112, 1392, lod(6, 4, 3, 3), lod(12, 7, 5, 4)), lod(-20, -22, -30, -30)), 5), last=2)
    q = c.section(1390, lod(14, 8, 6, 5))[:, :2]
    q = np.vstack((q, (q * (-1, 1))[-2::-1]))
    part('telo__firewall', 'Inside', cutter_end(grown(q, -16), 1386, 1392), last=2)
    part('telo__floor', 'Floor', sheet([[(x * w, y, z) for x in lod((-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 1), (-1, 1))] for z, y, w in ((160, c.FLOOR, 760), (1110, c.FLOOR, 750), (1240, c.FLOOR + 6, 688), (1384, c.FLOOR + 130, 606))], 6))
    hump = [(168, 640), (168, 768), (960, 772), (1070, 850), (1170, 990), (1250, 1040), (1392, 1052), (1392, 640)]
    part('telo__tunnel', 'Inside', cutter(hump, -146, 146) + (' | bevel(all,18)' if L == 0 else ''), last=2)
    part('telo__hatch', 'Inside', box(-96, 96, 764, 778, 640, 900), last=0)

    # ---- the cab's sides: sill, the guard round the front of the spare wheel, the high piece beside the seats; the back
    way = c.guard(lod(15, 9, 6, 4), -8, 90, c.GUARD_R - 2)[::-1]
    edge = [(30, 1470), (246, 1470), (282, 1456), (304, 1424), (346, way[0][1] + 4)] + [tuple(p) for p in way] + [(way[-1][0] + 4, 646), (1096, 646)]
    if L > 1:
        edge = [(30, 1470), (270, 1470), (346, way[0][1] + 4)] + edge[5:]
    for s, k in ((1, 'R'), (-1, 'L')):
        part('telo__side' + k, 'Paint', flat(s, [(30, 560)] + edge + [(1096, 560)], 762, 770))
        part('telo__edge' + k, 'Paint', rod(cs.eased([(s * 766, y, z) for z, y in edge], 8), 8, 5), last=1)
        q = c.guard(lod(17, 10, 7, 4))
        mid = a((c.SPARE[2], c.SPARE[1]))
        rows = []
        for p in q:
            to = (mid - p) / np.linalg.norm(mid - p)
            rows.append([(s * x, *(p + to * d)[::-1]) for x, d in ((768, 0), (1052, 0), (1076, 8), (1082, 34))[::lod(1, 1, 2, 2)]])
        part('Line05__guard' + k, 'Paint', sheet(rows, 4))
        part('Line05__guardbead' + k, 'Paint', rod([r[-1] for r in rows], 5.5, 4), last=0)
        # the step: a chequered plate on two irons
        part('Line05__step' + k, 'Steel', sbox(s, 786, 1064, 424, 434, 866, 1196))
        part('Line05__steprim' + k, 'Steel', *[sbox(s, x, x + 6, 408, 434, 866, 1196) for x in (786, 1058)], *[sbox(s, 786, 1064, 408, 434, z, z + 6) for z in (866, 1190)], last=0)
        part('Line05__irons' + k, 'Chassis', *[strip([(s * 336, 572, z), (s * 520, 560, z), (s * 760, 420, z), (s * 1050, 418, z)], 40, 9, up=(0, 0, 1)) for z in (930, 1140)], last=1)
        part('telo__stub' + k, 'Chassis', turned([(0, 98), (34, 98), (44, 60), (60, 0), (96, -2), (96, -12), (0, -12)], (s * 780, c.SPARE[1], c.SPARE[2]), (s, 0, 0), 12), last=1)
    part('telo__rearwall', 'Paint', box(-764, 764, 560, 1470, 26, 34))
    part('telo__cabback', 'Inside', box(-762, 762, c.FLOOR, 1440, 146, 154), box(-764, 764, 1440, 1470, 30, 154), last=2)
    part('telo__seatbox', 'Inside', *[sbox(s, 146, 760, c.FLOOR, 792, 640, 648) for s in both], *[sbox(s, 146, 760, 786, 794, 154, 648) for s in both], last=2)

    # ================= the grille: a pressed shell whose face leans back, two fields of slots, a boss in the middle
    g = c.section(c.FRONT_Z, lod(13, 8, 6, 4))[:, :2]
    g = np.vstack(([(366, 500), (396, 512), (405, 548)][lod(0, 0, 2, 2):], g[g[:, 1] > 580]))
    O = np.vstack((g, (g * (-1, 1))[(-2 if abs(g[-1, 0]) < 1 else -1)::-1]))
    at = lambda P, d: [(x, y, c.face_z(y) + d) for x, y in P]               # noqa: E731
    R = [[(x, y, 2272.0) for x, y in grown(O, 3)], at(grown(O, 5), -44), at(grown(O, 4), -22), at(grown(O, -3), -6), at(grown(O, -16), 0)]
    part('Object01__shell', 'Paint', rings(R if L == 0 else [R[0], R[2], R[4]]))
    tilt = -np.degrees(np.arctan(0.135))
    k = 1 / np.cos(np.radians(tilt))
    fields = [[(s * x, y) for x, y in outline(c.SLOTS)][::s] for s in both]
    low_ = lambda P: [(x, (y - 500) * k) for x, y in P]                     # noqa: E731
    lay = ' | rot(0,%.3f,0) | move%s' % (tilt, pt((0, 500, 2386)))
    part('Object01__face', 'Paint', '(%s%s)%s' % (cutter_end(low_(grown(O, -17)), -4, 0), ''.join(' | cut(%s)' % cutter_end(low_(p), -20, 20) for p in fields) if L < 2 else '', lay))
    part('Object01__dark', 'Black', '(%s)%s' % (cutter_end(low_(grown(O, -26)), -30, -26), lay), last=1)
    if L < 2:
        slats = []
        for p in fields:
            for y in c.SLOT_YS:
                x0, x1 = across(p, y - 2)
                e = lambda x, y, d: (x, y, c.face_z(y) + d)                 # noqa: E731
                slats.append(sheet([[e(x0 - 2, y + 15, -19), e(x1 + 2, y + 15, -19)], [e(x0 - 2, y - 11, 1), e(x1 + 2, y - 11, 1)]], 3))
        part('Object01__slats', 'Paint', *slats)
    n_ = a((0, 0.134, 0.991))
    at_ = a((0, c.BOSS_Y, c.face_z(c.BOSS_Y)))
    part('Object01__boss', 'Paint', turned([(66, -4), (66, 6), (58, 10), (52, 10), (52, 20), (48, 38), (38, 54), (22, 64), (0, 68)][::lod(1, 1, 2, 2)], at_, n_, 16), last=2)
    part('Object01__screws', 'Steel', *[bolt((s * x, y, c.face_z(y)), n_, 7, 5) for s in both for x, y in ((374, 540), (374, 880), (200, 520))], last=0)
    # ---- headlamps on bent pipes from the frame's ends
    for s, k_ in ((1, 'R'), (-1, 'L')):
        p = a((s * c.LAMP[0], c.LAMP[1], c.LAMP[2]))
        part('Object01__bowl' + k_, 'Paint', turned([(0, -158), (36, -154), (74, -134), (102, -98), (116, -50), (119, -18), (125, -16), (125, 2), (117, 8), (107, 4)][::lod(1, 1, 1, 3)], p, (0, 0, 1), 22))
        part('Object01__lens' + k_, 'Lens', turned([(0, 13), (40, 11), (76, 7), (110, 0)][::lod(1, 1, 3, 3)], p, (0, 0, 1), 22))
        part('Object01__pipe' + k_, 'Paint', rod(c.spline([(s * 607, 776, 2350), (s * 606, 738, 2346), (s * 580, 712, 2338), (s * 516, 704, 2322), (s * 474, 688, 2314), (s * 462, 648, 2310), (s * 460, 572, 2308)], lod(13, 6, 0, 0)), 14, 8) if L < 2 else
             beam((s * 607, 776, 2350), (s * 400, 590, 2310), 26, 26), last=2)
        part('Object01__clamp' + k_, 'Chassis', turned([(0, 26), (24, 26), (24, -26), (0, -26)], (s * 607, 768, 2350), (0, 1, 0), 9), sbox(s, 336, 484, 552, 606, 2292, 2326), last=1)
        part('Object01__latch' + k_, 'Steel', box(p[0] - 9, p[0] + 9, p[1] + 118, p[1] + 134, p[2] - 26, p[2] + 6), last=0)

    # ================= bumper with the number plate, the tow hooks under it
    y0, y1, zf = 496, 594, 2478
    bend = [(-930, -40), (-880, -18), (-760, 0), (0, 4), (760, 0), (880, -18), (930, -40)][::lod(1, 1, 3, 3)]
    part('Box02__blade', 'Paint', sheet([[(x, y, zf + d + z) for x, d in bend] for y, z in ((y0 + 3, -34), (y0, -5), (y0 + 5, 0), (y1 - 5, 0), (y1, -5), (y1 - 3, -34))[::lod(1, 1, 5, 5)]], 5) if L < 2 else sheet([[(x, y, zf + d) for x, d in bend] for y in (y0, y1)], 8))
    part('Box02__arms', 'Chassis', *[beam((s * 336, 590, 2290), (s * 336, 552, zf - 8), 14, 74) for s in both], last=1)
    part('Box02__bolts', 'Steel', *[bolt((s * 336, y, zf + 2), (0, 0, 1), 12, 9) for s in both for y in (522, 568)], last=0)
    part('Box02__hooks', 'Chassis', *[rod([(s * 336, 500, 2320), (s * 336, 482, 2384), (s * 336, 470, 2424), (s * 336, 440, 2440), (s * 336, 416, 2420), (s * 336, 418, 2388)], 13, 7) for s in both], last=1)
    part('Mesh03__plate', 'Plate', box(-262, 262, 560, 676, zf + 8, zf + 12))
    part('Mesh03__rim', 'Paint', box(-268, 268, 554, 682, zf + 4, zf + 8), last=1)

    # ================= front wings: skin, bead, the sheet that joins them to the bonnet, inner apron; lamp, width rods
    nu, nv = lod(26, 13, 8, 6), lod(10, 7, 5, 4)
    for s, k_, fr in ((1, 'R', 'Blatnik01'), (-1, 'L', 'Blatnik02')):
        t = a((s, 1, 1))
        W = c.wing(nu, nv)
        part(fr + '__wing', 'Paint', shell(W * t, 4))
        part(fr + '__bead', 'Paint', rod(W[:, 0] * t, 7, 4), last=1)
        q = c.wing(lod(18, 12, 8, 6), 5)[:, -1]
        q = q[(q[:, 2] < 2150) | (q[:, 1] > 950)]
        inner = [(s * (c.side_x(max(min(p[2], 2290), 1096), max(p[1] - 60, 640)) - 6), max(p[1] - 60, 560), p[2]) for p in q]
        part(fr + '__apron', 'Paint', sheet([[(s * p[0], p[1] - 1, p[2]) for p in q], inner], 4))
        # rounds of flat iron that hold it to the frame
        part(fr + '__stay', 'Chassis', *[strip([(s * 400, 600, z), (s * 560, 660, z + 10), (s * 740, y, z + 16)], 34, 7, up=(0, 0, 1)) for z, y in ((2170, 930), (1330, 830))], last=1)
        p = c.wing(60, 9)[13]
        o = p[4] * t
        part(fr + '__rod', 'Black', rod([o + a((0, -4, 0)), o + a((s * 8, 250, 16))], 5, 5), 'sphere(13,segs=7,rings=5) | move' + pt(o + a((s * 8, 256, 16))), last=1)
    # the Notek lamp on the left wing: a foot, a flat hood, the slit under it
    y = 1062.0
    o = a((-907.0, y, 2012.0))
    part('Line11__foot', 'Paint', box(-942, -872, y - 14, y + 26, 1976, 2030), turned([(26, 0), (22, 12), (14, 24), (14, 52), (30, 58), (30, 62), (0, 62)], o + a((0, 20, -6)), (0, 1, 0), 9), last=1)
    dome = []
    for t, h, w in ((-1.0, 0.22, 0.36), (-0.86, 0.66, 0.72), (-0.5, 0.94, 0.98), (0.0, 1.0, 1.0), (0.55, 0.92, 0.96), (0.92, 0.66, 0.74), (1.06, 0.36, 0.46))[::lod(1, 1, 3, 3)]:
        u = np.linspace(0, np.pi, lod(9, 7, 5, 4))
        dome.append([o + a((-84 * w * np.cos(v), 84 + 46 * h * np.sin(v) ** 0.8, 96 * t)) for v in u])
    part('Line11__hood', 'Paint', sheet(dome, 5) if L < 3 else box(-985, -829, y + 80, y + 126, 1920, 2110))
    part('Line11__under', 'Black', box(-975, -839, y + 82, y + 90, 1930, 2092), last=1)
    part('Line11__slit', 'Lens', box(-956, -858, y + 92, y + 108, 2084, 2090), last=1)

    # ---- bonnet: two catches a side, a handle, the hinge along the middle
    if L == 0:
        for s in both:
            for z in (1500, 2080):
                y = float(np.interp(z, (1400, 2300), (1006, 776)))
                P = [(s * (c.side_x(z + d, y + v) + e), y + v, z + d) for v, d, e in ((56, -8, 2), (44, -6, 14), (-34, 4, 14), (-50, 6, 3))]
                part('telo__catch%s%d' % ('LxR'[s + 1], z), 'Steel', rod(P, 8, 6), turned([(17, -2), (17, 7), (0, 11)], P[0], (s, 0, 0), 7))
            z, y = 1600, 906
            P = [(s * (c.side_x(z + d, y) + e), y, z + d) for d, e in ((-46, -2), (-42, 18), (42, 18), (46, -2))]
            part('telo__grip' + 'LxR'[s + 1], 'Paint', rod(P, 8, 6))
        # the bonnet's lower edge, along which the catches and grips sit
        for s in both:
            part('telo__edgeline' + 'LxR'[s + 1], 'Paint', rod([(s * (c.side_x(z, y) + 1), y, z) for z, y in zip(np.linspace(1406, 2290, 6), np.linspace(1000, 772, 6))], 5, 4))
        zs = np.linspace(1410, 2262, 7)
        part('telo__hinge', 'Paint', rod([(0, c.top_y(z) + 1, z) for z in zs], 7, 6))

    # ================= the windscreen: a frame that folds, two panes, wipers from above, mirrors, winkers
    (ya, za), (yb, zb), W_ = c.SCREEN
    xs = np.linspace(-762, 762, lod(15, 9, 5, 5))                           # a rubber lip under it, down to the cowl
    part('telo__seal', 'Black', sheet([[(x, c.top_y(1110, x) - 8, 1109) for x in xs], [(x, ya + 18, za - 2) for x in xs]], 8))
    n = c.on_screen(0, ya, 1) - c.on_screen(0, ya)
    P = [c.on_screen(x, y) for x, y in ((W_ - 14, ya + 16), (W_ - 14, yb - 14), (-W_ + 14, yb - 14), (-W_ + 14, ya + 16))]
    part('Box07__frame', 'Paint', strip([P[0], P[1]], 28, 24, up=(0, 0, 1)), strip([P[3], P[2]], 28, 24, up=(0, 0, 1)), strip([P[1] + a((14, 0, 0)), P[2] - a((14, 0, 0))], 28, 24), strip([P[0] + a((14, 0, 0)), P[3] - a((14, 0, 0))], 34, 26),
         strip([c.on_screen(0, ya + 20), c.on_screen(0, yb - 20)], 24 if L < 2 else 22, 44, up=(1, 0, 0)))
    for s, k_, pane in ((-1, 'L', 'SKLO1'), (1, 'R', 'SKLO02')):
        x0, x1, ylo, yhi = 28, W_ - 30, ya + 40, yb - 32
        q = outline(([(x0, ylo), (x0, yhi), (x1, yhi), (x1, ylo)], (12, 12, 12, 12)))
        part('Box07__sash' + k_, 'Black', band([c.on_screen(s * x, y, 1) for x, y in q], 13, 20, n, True), last=1)
        if L == 0:
            part(pane + '__pane', 'Glass', sheet([[c.on_screen(s * x, y, -1) for x in np.linspace(x0 - 2, x1 + 2, 2)] for y in (ylo - 2, yhi + 2)], 3))
        o, m, b0, b1 = c.on_screen(s * 330, yb - 26, 12), c.on_screen(s * 310, yb - 120, 18), c.on_screen(s * 400, yb - 60, 7), c.on_screen(s * 200, ya + 130, 7)
        part('Box07__wiper' + k_, 'Black', turned([(15, -26), (15, 12), (0, 18)], o, n, 7), rod([o + n * 8, m, (b0 + b1) / 2 + n * 8], 5, 5), band([b0, (b0 + b1) / 2, b1], 6, 13, n), last=0)
        # the frame turns about two knobs on brackets at the cowl's ends
        part('Box07__bracket' + k_, 'Paint', sbox(s, 768, 776, 1380, 1530, 1086, 1124), last=2)
        part('Box07__knob' + k_, 'Steel', turned([(0, 20), (16, 18), (20, 10), (20, 0), (30, 0), (30, -8), (0, -8)], (s * 780, ya + 24, 1104), (s, 0, 0), 8), last=0)
        # the winker's case on the post, the mirror on its arm
        part('Box07__winker' + k_, 'Black', sbox(s, 770, 792, 1590, 1800, 1050, 1084), last=1)
        o, m = a((s * 782, 1512, 1092)), a((s * 912, 1560, 1076))
        part('Box07__mirror' + k_, 'Black', rod([o, o + a((s * 50, 6, 0)), m + a((s * -10, -56, 4)), m + a((0, -44, 8))], 7, 6), turned([(0, 18), (40, 16), (64, 6), (66, -6), (60, -8), (0, -8)], m, (0, 0, 1), 16), last=1)
        part('Box07__glass' + k_, 'Lens', turned([(0, 2), (59, 2), (59, 0), (0, 0)], m + a((0, 0, -9)), (0, 0, -1), 16), last=0)

    # ================= frame, engine from below, exhaust on the left, tank and tool box between the axles
    rails = [(2322, 552), (2200, 590), (1500, 600), (1000, 600), (-2740, 600)]
    for s, k_ in ((1, 'R'), (-1, 'L')):
        part('telo__rail' + k_, 'Chassis', strip([(s * 330, y, z) for z, y in rails], 108, 9) if L else sheet([[(s * (330 + d), y + v, z) for z, y in rails] for d, v in ((-56, 53), (0, 55), (0, -55), (-56, -53))], 7))
        leaves, m = [], lod(5, 1, 1, 0)
        for i in range(m):
            q = 1 - i / m * 0.80
            zs = [1775 + d * q for d in (-520, -260, 0, 260, 520)]
            leaves.append(strip([(s * 420, 468 + 62 * u * q * q - i * 58 / m, z) for z, u in zip(zs, (1, 0.27, 0, 0.27, 1))], 58 / m - (1 if m > 2 else 0), 58))
        part('telo__spring' + k_, 'Chassis', *leaves, last=2)
        part('telo__shackles' + k_, 'Chassis', *[turned([(0, 44), (19, 44), (19, -44), (0, -44)], (s * 420, 532, z), (1, 0, 0), 7, exactly=7) for z in (1255, 2295)],
             *[sbox(s, 380, 460, 392, 500, 1775 + d - 12, 1775 + d + 12) for d in (-52, 52)], *[sbox(s, 330, 432, 524, 590, z - 26, z + 26) for z in (1255, 2286)], last=0)
    part('telo__cross', 'Chassis', *[box(-332, 332, 552, 648, z - 30, z + 30) for z in (2240, 1000, 60, -420, -1390, -2300)], box(-420, 420, 540, 660, -2752, -2738), last=2)
    part('telo__engine', 'Chassis', 'loft([(0,rect2d(420,150,r=30,segs=1)),(120,rect2d(560,170,r=30,segs=1)),(640,rect2d(560,190,r=30,segs=1)),(700,rect2d(330,300,r=100,segs=1)),(840,rect2d(330,300,r=100,segs=1)),(980,rect2d(210,230,r=40,segs=1)),(1330,rect2d(180,200,r=40,segs=1)),(1370,rect2d(80,80,r=26,segs=1))]) | rot(0,-90,0) | move%s' % pt((0, 520, 2210)), last=1)
    part('telo__exhaust', 'Chassis', rod([(-240, 520, 1900), (-256, 470, 1760), (-250, 440, 1400), (-300, 440, 700), (-470, 470, 420), (-500, 480, 330)], 23, 7),
         rod([(-500, 480, -330), (-496, 490, -470), (-430, 610, -640), (-430, 616, -2160), (-452, 560, -2330), (-476, 478, -2470), (-476, 474, -2574)], 21, 8), last=1)
    part('telo__silencer', 'Rust', turned([(0, 0), (60, 6), (70, 20), (70, 630), (60, 644), (0, 650)], (-500, 480, -325), (0, 0, 1), 14), last=2)
    part('telo__tank', 'Paint', sbox(1, 352, 748, 470, 700, -340, 120) + (' | bevel(all,22)' if L == 0 else ''), last=2)
    part('telo__straps', 'Steel', *[box(348, 752, 466, 704, z, z + 36) for z in (-250, 30)], last=0)
    part('telo__toolbox', 'Paint', sbox(-1, 590, 756, 560, 700, -340, 120), last=1)
    # the hitch: a jaw with an upright pin, on a shaft that turns; two hooks beside it
    part('telo__hitch', 'Chassis', turned([(0, 40), (52, 40), (64, 22), (64, 0), (0, 0)], (0, 600, -2752), (0, 0, -1), 14), box(-34, 34, 566, 640, -2872, -2786), box(-34, 34, 524, 566, -2990, -2800),
         turned([(0, 104), (15, 100), (22, 84), (26, 30), (36, 22), (36, -44), (0, -44)], (0, 566, -2950), (0, 1, 0), 10), turned([(0, 60), (17, 56), (17, -56), (0, -60)], (0, 604, -2838), (1, 0, 0), 8), last=1)
    part('telo__hooks', 'Chassis', *[rod([(s * 250, 604, -2744), (s * 250, 590, -2806), (s * 250, 560, -2834), (s * 250, 556, -2868), (s * 250, 586, -2890), (s * 250, 616, -2884)], 14, 7) for s in both], last=1)

    # ================= axles. The front one goes from wheel to wheel; behind, half axles that swing, two long coil springs a side lying between them
    part('AXIS00__beam', 'Chassis', strip([(x, y, 1775) for x, y in ((-800, 508), (-700, 504), (-600, 424), (-420, 404), (420, 404), (600, 424), (700, 504), (800, 508))], 74, 56), last=2)
    part('AXIS00__steering', 'Chassis', rod([(-690, 470, 1610), (690, 470, 1610)], 15, 7), *[rod([(s * 690, 470, 1610), (s * 744, 488, 1760)], 18, 7) for s in both], last=1)
    for fr, s, z in (('Osy01', 1, -904), ('Osy02', 1, -1873), ('Osy03', -1, -904), ('Osy04', -1, -1873)):
        part(fr + '__tube', 'Chassis', turned([(0, 80), (60, 80), (96, 150), (62, 170), (46, 230), (42, 640), (66, 660), (66, 800), (0, 800)], (0, 508, z), (s, 0, 0), 10), last=2)
        part(fr + '__arm', 'Chassis', beam((s * 520, 500, z), (s * 520, 770, z + (-46 if z > -1000 else 46)), 60, 26) if L > 0 else 'extrude2d([%s],%s,%s) | rot(90,0,0)' % (
            ','.join('(%s,%s)' % (f(z + d), f(y)) for d, y in ((-58, 470), (58, 470), (40, 780), (22, 800), (-22, 800), (-40, 780))), f(-s * 520 - 12), f(-s * 520 + 12)), last=2)
        if s > 0:
            part(fr + '__case', 'Chassis', turned([(0, -136), (74, -128), (128, -78), (142, 0), (120, 70), (70, 122), (52, 176), (0, 176)], (0, 508, z), (0, 0, 1), 14), last=2)
    coil = [(0, 20), (18, 20), (18, 60), (50, 60)]
    for i in range(lod(9, 0, 0, 0)):
        coil += [(42, 72 + i * 88), (57, 102 + i * 88), (57, 118 + i * 88)]
    coil += [(50, 878), (18, 878), (18, 950), (0, 950)]
    part('Line09__springs', 'Steel', *[turned(coil, (s * 520, 772, -1873), (0, 0, 1), 9) for s in both], last=1)
    part('Line09__brackets', 'Chassis', *[sbox(s, 330, 560, 640, 712, z - 30, z + 30) for s in both for z in (-1388,)], *[turned([(0, -34), (58, -34), (58, 34), (0, 34)], (s * 520, 772, -1388), (0, 0, 1), 10) for s in both], last=0)
    part('Prism02__shaft', 'Chassis', rod([(0, 520, 860), (0, 510, -760)], 34, 9), rod([(0, 508, -1070), (0, 508, -1740)], 34, 9), *[turned([(0, -40), (56, -30), (56, 30), (0, 40)], (0, y, z), (0, 0, 1), 8) for y, z in ((520, 840), (510, -740), (508, -1090))][:lod(3, 0, 0, 0)], last=2)

    # ================= the bed: runners and bearers, floor, the sides' boards, wheel arches, benches over them
    long_ = lod(2, 1, 1, 1)
    part('Box01__runners', 'Wood', *[beam((s * 330, 728, z0 + 30), (s * 330, 728, z1 - 30), 64, 142) for s in both], last=1)
    part('Box01__bearers', 'Wood', *[box(-650, 650, 800, 884, z - 34, z + 34) for z in (-90, -500, -960, -1420, -1880, -2340, -2740)], last=1)
    part('Box01__floor', 'Wood', sheet([[(x, DECK - 14, z) for x in np.linspace(-654, 654, lod(4, 3, 2, 2))] for z in np.linspace(z0 + 6, z1 - 6, lod(5, 3, 2, 2))], 28))
    part('Box01__floorends', 'Wood', *[sbox(s, 640, X - 26, DECK - 28, DECK, p, q) for s in both for p, q in ((z0 + 24, -2316), (-428, -84))], last=2)
    part('Box01__sill', 'Paint', box(-X + 2, X - 2, 724, 822, z0, z0 + 44))
    part('Box01__frontsill', 'Paint', box(-772, 772, 724, 800, z1 - 44, z1 - 4), last=2)
    nb = lod(c.BOARDS, 1, 1, 1)
    high = TOP - 6 - SEAM

    def planks(p, q, wide=27.0, k=long_):
        return [beam((p[0], SEAM + high * (i + 0.5) / nb, p[1]), (q[0], SEAM + high * (i + 0.5) / nb, q[1]), wide if nb > 1 else wide - 2, high / nb - (5 if nb > 1 else 0), k) for i in range(nb)]

    def joints(p, q):                                                       # no daylight between the boards
        return [beam((p[0], SEAM + high * i / nb, p[1]), (q[0], SEAM + high * i / nb, q[1]), 8, 9) for i in range(0, nb)]
    part('Box01__sides', 'Wood', *[x for s in both for x in planks((s * (X - 14), z0 + 4), (s * (X - 14), z1 - 2))])
    part('Box01__front', 'Wood', *planks((-X + 28, z1 - 14), (X - 28, z1 - 14), k=1), box(-772, 772, 800, SEAM - 4, z1 - 27, z1 - 2))
    part('Box01__joints', 'Black', *[x for s in both for x in joints((s * (X - 14), z0 + 6), (s * (X - 14), z1 - 4))], *joints((-X + 30, z1 - 14), (X - 30, z1 - 14)), last=0)
    ahead = [(-4, SEAM - 4), (-22, 1002), (-104, 832), (-118, 722)]         # room for the spare wheel
    fore = ahead + [(-372, 722), (-452, 1002), (-480, 1062), (-530, 1094), (-538, SEAM - 4)]
    aft = [(z0 + 2, 722), (z0 + 2, SEAM - 4), (-2224, SEAM - 4), (-2234, 1094), (-2284, 1062), (-2312, 1002), (-2366, 732), (-2368, 722)]
    if L > 1:
        fore, aft = [ahead[0], ahead[3], (-372, 722), (-480, 1062), (-538, SEAM - 4)], [aft[0], aft[1], aft[2], aft[4], aft[7]]
    part('Box01__lower', 'Wood', *[flat(s, P, X - 27, X - 2) for s in both for P in (fore, aft)])
    part('Box01__nook', 'Paint', *[sheet([[(s * x, y, z) for x in (770, X - 4)] for z, y in ahead[::lod(1, 1, 3, 3)]], 5) for s in both], *[flat(s, [(-26, 722), (-26, SEAM), (-440, SEAM), (-440, 722)], 764, 770) for s in both], last=2)
    arch = c.ARCH if L < 2 else [c.ARCH[i] for i in (0, 1, 3, 4, 5, 6, 8, 9)]
    for s, k_ in ((1, 'R'), (-1, 'L')):
        rows = []
        way_ = np.gradient(a(arch, float), axis=0)
        for (z, y), d in zip(arch, way_):
            inw = a((d[1], -d[0])) / np.hypot(*d)
            if (a((-1388, 700)) - (z, y)) @ inw < 0:
                inw = -inw
            rows.append([(s * x, y + inw[1] * e, z + inw[0] * e) for x, e in ((656, 0), (1088, 0), (1098, 5), (1100, 34))[::lod(1, 1, 3, 3)]])
        part('Box01__arch' + k_, 'Paint', sheet(rows, 4))
        part('Box01__well' + k_, 'Paint', flat(s, [(z, y) for z, y in arch[1:-1]], 650, 656))
    x0, x1, yb_ = c.BENCH

    def bolster(prof, s, p, q, n):
        """A long cushion on the side s from z = p to q: the outline (x, y), in n lengths (long thin triangles shade badly)."""
        zs = np.linspace(p, q, (n if L == 0 else 1) + 1)
        return [cutter_end([(s * x, y) for x, y in prof][::s], u, v) for u, v in zip(zs, zs[1:])]
    part('Box01__locker', 'Wood', *[sbox(s, x0 + 6, x0 + 22, DECK, 1094, z0 + 30, z1 - 28) for s in both])
    part('Box01__doors', 'Steel', *[sbox(s, x0 + 2, x0 + 6, 1016, 1064, z - 16, z + 16) for s in both for z in np.linspace(-300, -2500, 6)], last=0)
    seat = [(x0 - 4, 1092), (x0 - 10, 1120), (x0 + 4, 1142), (x0 + 40, 1150), (x1 - 40, 1144), (x1 + 38, 1120), (x1 + 38, 1092)] if L < 2 else [(x0 - 6, 1092), (x0, 1146), (x1 + 38, 1128), (x1 + 38, 1092)]
    halves = ((z0 + 30, -1420), (-1410, z1 - 28)) if L == 0 else ((z0 + 30, z1 - 28),)
    part('Box01__benches', 'Seat', *[e for s in both for p, q in halves for e in bolster(seat, s, p, q, 5)])
    back = [(X - 28, 1424), (1006, 1434), (988, 1470), (986, 1546), (1006, 1584), (X - 28, 1594)] if L < 2 else [(X - 28, 1424), (988, 1450), (988, 1566), (X - 28, 1594)]
    part('Box01__backs', 'Seat', *[e for s in both for e in bolster(back, s, z0 + 34, z1 - 36, 9)], last=2)
    # ---- irons: along the top, upright at the posts, round the corners; bolts, hooks for the tilt, handles
    part('Box01__caps', 'Steel', *[beam((s * (X - 14), TOP - 4, z0 + 2), (s * (X - 14), TOP - 4, z1 - 2), 38, 15) for s in both], beam((-X + 30, TOP - 4, z1 - 14), (X - 30, TOP - 4, z1 - 14), 38, 15), last=1)
    part('Box01__posts', 'Steel', *[sbox(s, X - 1, X + 7, SEAM - 6 if z > -2700 else 730, TOP + 3, z - 26, z + 26) for s in both for z in c.POSTS], *[sbox(s, X - 60, X - 1, 1110 if z > -100 else 730, TOP + 3, z, z + 7) for s in both for z in (z0 - 5, z1 - 2)],
         *[box(x - 24, x + 24, 802, TOP + 2, z1 - 2, z1 + 6) for x in (-520, 0, 520)], last=2)
    part('Box01__inner', 'Steel', *[sbox(s, X - 34, X - 27, 1150, TOP - 2, z - 22, z + 22) for s in both for z in c.POSTS[1:-1]], last=0)
    rows_ = [SEAM + high * (i + 0.5) / 5 for i in range(5)]
    part('Box01__rivets', 'Steel', *[bolt((s * (X + 7), y, z), (s, 0, 0), 8, 6) for s in both for z in c.POSTS for y in rows_ + ([800, 1010] if z in (c.POSTS[-1],) else [])],
         last=-1)     # (the normal map has them)
    part('Box01__hooks', 'Steel', *[rod([(s * (X - 3), 1600, z), (s * (X + 19), 1598, z), (s * (X + 21), 1566, z)], 6, 4) for s in both for z in c.HOOKS], last=0)
    part('Box01__grips', 'Steel', *[rod([(s * (X - 3), 1200, z), (s * (X + 34), 1200, z + 6), (s * (X + 34), 1200, z + 104), (s * (X - 3), 1200, z + 110)], 8, 6) for s in both for z in (-190, -2690)], last=0)
    # ---- the rear corners: boards with an iron along their inner edge, cut off above
    rim = [(c.GATE_X, 826), (c.GATE_X, 1516), (726, TOP - 4)]
    ys = [826, 968, SEAM - 2] + [SEAM + high * i / 5 for i in range(1, 6)] if L == 0 else [826, TOP - 4]
    inn = lambda y: float(np.interp(y, (826, 1516, TOP - 4), (c.GATE_X, c.GATE_X, 726)))      # noqa: E731
    for s, k_ in ((1, 'R'), (-1, 'L')):
        e = []
        for lo, hi in zip(ys, ys[1:]):
            P = [(inn(lo), lo + 2)] + ([(c.GATE_X, 1516)] if lo < 1510 and hi > 1520 else []) + [(inn(hi), hi - 2), (X - 28, hi - 2), (X - 28, lo + 2)]
            e.append(cutter_end([(s * x, y) for x, y in P][::s], z0 + 2, z0 + 28))
        part('Box01__corner' + k_, 'Wood', *e)
        part('Box01__cornerjoints' + k_, 'Black', *[sbox(s, inn(y) + 6, X - 34, y - 5, y + 5, z0 + 10, z0 + 20) for y in ys[1:-1]], last=0)
        part('Box01__rim' + k_, 'Steel', strip([(s * (x - 3), y, z0 + 15) for x, y in rim], 34, 8, up=(0, 0, 1)), last=1)
        part('Box01__rimrivets' + k_, 'Steel', *[bolt((s * (c.GATE_X + 40), y, z0 + 2), (0, 0, -1), 8, 6) for y in (900, 1040, 1180, 1320, 1460)], last=0)
    # ---- rear lamp and number plate on the left, a reflector on the right
    px, py = c.PLATE
    part('Box01__plate', 'Plate', box(px - 160, px + 160, py - 104, py + 104, z0 - 8, z0 - 3))
    part('Box01__lamp', 'Black', turned([(0, -4), (46, -4), (48, 40), (44, 46), (0, 46)], (px, py + 160, z0), (0, 0, -1), 14), box(px - 40, px + 40, py + 100, py + 118, z0 - 30, z0 - 4), last=1)
    part('Box01__tail', 'Red', turned([(38, 45), (36, 52), (20, 58), (0, 60)], (px, py + 160, z0), (0, 0, -1), 14), last=2)
    part('Box01__reflector', 'Red', turned([(34, -2), (34, 8), (28, 12), (0, 13)], (-px, py - 60, z0), (0, 0, -1), 12), last=1)

    # ---- the tailgate's two leaves
    for fr, s in (('Mesh01', 1), ('Box03', -1)):
        ylo, yhi = c.GATE_Y
        nn = lod(3, 1, 1, 1)
        h = (yhi - ylo - 10) / nn
        part(fr + '__boards', 'Wood', *[sbox(s, 4, c.GATE_X - 6, ylo + 6 + h * i + (2 if nn > 1 else 0), ylo + 4 + h * (i + 1) - (2 if nn > 1 else 0), z0 + 2, z0 + 27) for i in range(nn)])
        part(fr + '__joints', 'Black', *[sbox(s, 8, c.GATE_X - 10, ylo + 5 + h * i - 5, ylo + 5 + h * i + 5, z0 + 10, z0 + 20) for i in range(1, nn)], last=0)
        part(fr + '__irons', 'Steel', sbox(s, 2, c.GATE_X - 4, yhi - 4, yhi + 5, z0 - 2, z0 + 31), *[sbox(s, 70, c.GATE_X - 2, y - 22, y + 22, z0 - 5, z0 + 2) for y in (900, 1160)], sbox(s, 2, 34, ylo + 6, yhi, z0 - 5, z0 + 2), last=1)
        part(fr + '__hinges', 'Steel', *[turned([(0, 30), (13, 30), (13, -30), (0, -30)], (s * (c.GATE_X - 2), y, z0 - 8), (0, 1, 0), 7) for y in (900, 1160)], last=0)
        part(fr + '__rivets', 'Steel', *[bolt((s * x, y, z0 - 5), (0, 0, -1), 8, 6) for x in (120, 330, 520) for y in (900, 1160)], last=0)
        if s > 0:
            part(fr + '__latch', 'Steel', box(-60, 70, 1080, 1104, z0 - 16, z0 - 5), turned([(0, 14), (15, 12), (15, 0)], (40, 1092, z0 - 16), (0, 0, -1), 7), rod([(40, 1092, z0 - 26), (40, 1040, z0 - 34), (40, 1000, z0 - 28)], 7, 6), last=0)

    # ---- on the sides: a spade (left) and an axe (right) in their clips; the folded tilt in front, its straps
    if L < 2:
        q = -X - 30
        part('Box01__helve', 'Wood', rod([(q, 1396, -962), (q, 1392, -1400), (q, 1386, -1800)], 17, 7), box(q - 12, q + 12, 1330, 1460, -960, -930), rod([(-q, 1390, -940), (-q, 1398, -1300), (-q, 1392, -1690)], 17, 7))
        blade = [[(q + b_, 1386 + h, z) for h, b_ in ((-w, 6), (-w * 0.5, -3), (0, -8), (w * 0.5, -3), (w, 6))] for z, w in ((-1770, 26), (-1800, 96), (-1960, 100), (-2060, 78), (-2100, 26))]
        part('Box01__spade', 'Steel', sheet(blade, 4))
        part('Box01__axe', 'Steel', 'extrude2d([(-1600,1360),(-1608,1240),(-1640,1212),(-1720,1212),(-1748,1240),(-1712,1360),(-1700,1430),(-1612,1430)],%s,%s) | rot(90,0,0)' % (f(q - 9), f(q + 9)))
        part('Box01__clips', 'Leather', *[strip([(s * (X - 2), 1426, z), (s * (X + 40), 1420, z), (s * (X + 51), 1392, z), (s * (X + 40), 1364, z), (s * (X - 2), 1356, z)], 36, 5, up=(0, 0, 1)) for s, z in ((-1, -1080), (-1, -1660), (1, -1060), (1, -1500))], last=0)
    part('Box01__roll', 'Canvas', *[rod([(x, 1640 - 10 * np.cos(x / 330), z1 - 92) for x in np.linspace(-1010, 1010, lod(9, 5, 3, 2))], 58, 10)], last=2)
    part('Box01__rollstraps', 'Leather', *[strip([(x, 1637 + 62 * np.sin(t), z1 - 92 + 62 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)], 32, 5, True, (1, 0, 0)) for x in (-620, 0, 620)], last=0)
    part('telo__hood', 'Canvas', rod([(x, 1524 - 8 * np.cos(x / 260), 88) for x in np.linspace(-752, 752, lod(9, 5, 3, 2))], 56, 10), last=2)
    part('telo__hoodstraps', 'Leather', *[strip([(x, 1520 + 60 * np.sin(t), 88 + 60 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)], 30, 5, True, (1, 0, 0)) for x in (-460, 0, 460)], last=0)
    part('telo__bows', 'Steel', *[rod([(s * 752, 1500, 88), (s * 780, 1500, 96), (s * 784, 1420, 120), (s * 772, 1360, 130)], 10, 6) for s in both], last=0)

    # ================= in the cab: seats, dashboard, column, levers, pedals
    cushion = [(170, 796), (164, 872), (196, 884), (420, 890), (610, 914), (676, 906), (700, 872), (694, 796)]
    rest = [(166, 884), (236, 880), (258, 906), (246, 1060), (222, 1290), (206, 1420), (186, 1452), (166, 1444), (158, 1390)]
    if L > 0:
        cushion, rest = cushion[::2], rest[::2]

    def pad(prof, x0, x1):
        """A cushion: the outline (z, y) drawn out from x0 to x1, rounded off at its ends."""
        if L > 0:
            return [cutter(prof, x0, x1)]
        P = a(prof, float)
        mid = P.mean(0)
        rows = []
        for u, k in ((0, 0.66), (0.02, 0.89), (0.07, 0.98), (0.5, 1.01), (0.93, 0.98), (0.98, 0.89), (1, 0.66)):
            rows.append([(x0 + (x1 - x0) * u, y, z) for z, y in mid + (P - mid) * k])
        return ['sheet([%s],t=1,closed=true)' % ','.join(pts(r) for r in rows)] + [cutter(mid + (P - mid) * 0.67, x - 1, x + 1) for x in (x0 + 1.4, x1 - 1.4)]
    part('telo__cushions', 'Seat', *[e for s in both for e in pad(cushion[::-1], *sorted((s * 154, s * 752)))])
    part('telo__rests', 'Seat', *[e for s in both for e in pad(rest[::-1], *sorted((s * 60, s * 752)))])
    # (its upper edge goes up to the cowl's inside: otherwise daylight shows over it)
    dash = [[(x, min(y, c.top_y(1104, x) - v), z) for x in np.sin(np.linspace(-1, 1, lod(13, 7, 3, 3)) * np.pi / 2) * 748]
            for y, v, z in lod(((9999, 5, 1108), (1446, 16, 1078), (1410, 40, c.DASH_Z), (1180, 0, c.DASH_Z), (1154, 0, 1068), (1146, 0, 1086)), *[((9999, 5, 1106), (1410, 40, c.DASH_Z), (1150, 0, c.DASH_Z))] * 3)]
    part('Line13__dash', 'Inside', sheet(dash, 5), last=2)
    part('Line13__dials', 'Dial', *[turned([(0, 7), (r - 9, 7), (r - 7, 13), (r, 11), (r, -4)], (x, y, c.DASH_Z - 2), (0, 0, -1), 18) for x, y, r in c.DIALS], last=0)
    part('Line13__knobs', 'Black', *[turned([(4, -4), (4, 18), (12, 20), (11, 30), (0, 32)], (x, y, c.DASH_Z - 2), (0, 0, -1), 6, exactly=6) for x, y in ((-60, 1218), (0, 1218), (60, 1218), (250, 1340), (250, 1280))],
         turned([(0, 34), (22, 34), (34, 24), (36, 0)], (-262, 1348, c.DASH_Z - 2), (0, 0, -1), 10), last=0)
    part('Line13__grab', 'Black', rod([(330, 1350, 1060), (330, 1350, 1016), (640, 1350, 1016), (640, 1350, 1060)], 10, 7), last=0)
    part('Line13__data', 'Plate', box(310, 420, 1220, 1300, c.DASH_Z - 5, c.DASH_Z - 2), box(450, 600, 1220, 1300, c.DASH_Z - 5, c.DASH_Z - 2), last=0)
    W0, way = a(c.WHEEL_AT), a((0, -np.sin(c.WHEEL_TILT), np.cos(c.WHEEL_TILT)))
    part('Line13__column', 'Black', rod([W0 + way * 40, W0 + way * (1384 - W0[2]) / way[2]], 22, 9), last=1)
    part('Line13__bracket', 'Black', box(W0[0] - 44, W0[0] + 44, 1130, 1210, 1056, 1086), last=0)
    part('Loft02__lever', 'Steel', rod([(21, 768, 990), (21, 860, 920), (23, 960, 850), (25, 1010, 800)], 10, 6), last=1)
    part('Loft02__knob', 'Black', 'sphere(25,segs=%d,rings=%d) | move%s' % (seg(10), 6, pt((25, 1024, 788))), turned([(58, -10), (52, 6), (40, 14), (26, 28), (14, 48), (0, 50)], (21, 780, 984), (0, 0.8, -0.6), 10), last=1)
    part('Loft03__lever', 'Steel', rod([(-78, 768, 960), (-78, 880, 890), (-78, 980, 800)], 11, 6), rod([(-78, 900, 868), (-78, 1000, 776)], 5, 5), last=1)
    part('Loft03__grip', 'Black', rod([(-78, 966, 812), (-78, 1040, 742)], 16, 7), last=1)
    for fr, x, y, z in (('pedals', -522, 770, 1286), ('pedals1', -350, 776, 1282), ('pedals2', -236, 760, 1300)):
        part(fr + '__pedal', 'Black', rod([(x, y + 60, z + 96), (x, y + 10, z + 30), (x, y - 6, z + 6)], 10, 5), 'box(16,%d,%d,at=(0,0,0)) | rot(0,-38,0) | move%s' % (76 if fr != 'pedals2' else 54, 84 if fr != 'pedals2' else 170, pt((x, y, z))), last=0)

    # ================= about their own frames: the wheels (outside to the left) and the steering wheel
    o_ = (-1, 0, 0)
    half = [(236, 76), (252, 92), (300, 112), (350, 118), (396, 112), (426, 104), (443, 98), (451, 84), (453, 40)]
    rear = [half[0], half[2]] + half[4:]                                    # (the side that only the axle sees)
    if L:
        half = lod(0, [(236, 78), (304, 114), (447, 98), (464, 58)], [(236, 80), (340, 116), (450, 94), (464, 58)], [(236, 88), (400, 114), (464, 74)])
        rear = half
    prof = half + [(r, -w) for r, w in rear[::-1]]
    sides = lod(32, 18, 12, 9)
    part('WHEEL__tire', 'Rubber', turned([(r, w) for r, w in prof + prof[:1]], (0, 0, 0), o_, exactly=sides))
    flange = [(236, 82), (258, 96), (262, 90), (248, 76), (226, 64), (218, 40), (218, -64), (262, -90), (258, -96), (236, -82), (208, -70), (208, 70), (236, 82)]
    if L:
        flange = [(236, 82), (262, 92), (220, 50), (220, -70), (258, -92), (208, -74), (208, 68), (236, 82)]
    part('WHEEL__rim', 'Paint', turned(flange, (0, 0, 0), o_, exactly=sides), last=1)
    P = [(216, 40), (206, 26), (188, 18), (170, 20), (160, 34), (144, 40), (0, 40)] if L == 0 else [(216, 40), (184, 18), (150, 38), (0, 40)] if L == 1 else [(238, 62), (184, 18), (0, 38)]
    part('WHEEL__disc', 'Paint', turned(P[::-1] + [(r, w - 9) for r, w in P], (0, 0, 0), o_, exactly=sides))
    part('WHEEL__hub', 'Paint', turned([(98, 38), (98, 50), (84, 54), (78, 84), (62, 108), (44, 118), (40, 128), (22, 134), (0, 134)][::lod(1, 2, 2, 2)], (0, 0, 0), o_, 14), last=1)
    if L == 2:
        part('WHEEL__hub', 'Paint', turned([(90, 36), (66, 100), (0, 130)], (0, 0, 0), o_, exactly=7))
    part('WHEEL__nuts', 'Steel', *[turned([(0, 30), (12, 28), (17, 12), (17, -2)], (-40, 124 * np.cos(t), 124 * np.sin(t)), o_, 6, exactly=6) for t in np.radians(np.arange(6) * 60 + 15)],
         turned([(0, 26), (7, 25), (9, 0)], (-52, 222 * np.sin(0.4), 222 * np.cos(0.4)), o_, 6, exactly=6), last=0)
    part('DRUM__drum', 'Chassis', turned([(0, 20), (190, 20), (200, 10), (200, -62), (212, -68), (212, -80), (0, -80)], (0, 0, 0), o_, 14), last=0)
    u = np.linspace(0, 2 * np.pi, lod(26, 15, 10, 8), endpoint=False)
    part('SWHEEL__rim', 'Black', 'sweep(circle2d(12,segs=%d),%s,closed=true)' % (lod(7, 4, 3, 3), pts([(215 * np.sin(t), 215 * np.cos(t), 0) for t in u])), last=2)
    part('SWHEEL__spokes', 'Black', *[rod([(r * np.sin(t), r * np.cos(t), z) for r, z in ((26, 38), (90, 30), (160, 9), (213, 0))][::lod(1, 3, 3, 3)], 8, 5) for t in np.radians((60, 180, 300))], last=1)
    part('SWHEEL__hub', 'Black', turned([(0, -6), (24, -4), (36, 6), (42, 20), (40, 56), (28, 70), (0, 70)][::-1], (0, 0, 0), (0, 0, 1), 12), last=2)
