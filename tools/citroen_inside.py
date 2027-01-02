"""The cabin, the underside and the wheels of the Citroen 11 (tools/citroen_source.py has the curves and the helpers, and explains the axes)."""
import numpy as np

a = np.array


def seat(c, L, part, name, x0, x1, cushion, back, pleats, piped=True):
    """A cushion and a back with sewn pleats. Each is a closed solid: its side view (Z, Y, how much the pleats swell there), from one side to the other."""
    lod = (lambda *v: v[L])                                                 # noqa: E731
    for what, P in (('cushion', cushion), ('back', back)):
        P = a(P, float)
        if L > 1:                                                           # far away a plain block
            P = P[::3] if L == 2 else P[::4]
        d = np.roll(P[:, :2], -1, 0) - np.roll(P[:, :2], 1, 0)
        out = np.stack((d[:, 1], -d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]
        mid = P[:, :2].mean(0)
        if ((P[:, :2] - mid) * out).sum() < 0:
            out = -out
        rows = []
        n = lod(pleats * 3, pleats, 2, 1)
        us = np.linspace(0, 1, n + 1)
        for u in us:
            puff = 7.0 * abs(np.sin(np.pi * u * pleats)) ** 0.6 if L == 0 else 4.0
            edge = min(u, 1 - u) * (x1 - x0)
            pull = 11 * max(0, 1 - edge / 24) ** 2 if L < 2 else 0           # the corners are round
            q = P[:, :2] + out * (puff * P[:, 2:3] - pull)
            rows.append([(x0 + (x1 - x0) * u, y, z) for z, y in q])
        part('%s__%s' % (name, what), 'Seat', c.solid_of(rows))
        if L == 0 and piped:                                                # piping round both ends
            q = P[:, :2] - out * 5
            part('%s__%spiping' % (name, what), 'Cloth', *[c.loop([(x, y, z) for z, y in q], 5, 5) for x in (x0 + 5, x1 - 5)])


def inside(c, L, let, part, both):
    box, rod, strip, turned, sheet, cutter, cutter_end, outline, f, pt, pts, taper = (
        c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.outline, c.f, c.pt, c.pts, c.taper)
    lod = lambda *v: v[L]                                                   # noqa: E731
    openings = ''.join(' | cut(%s)' % x for x in ('_doorsR', '_doorsL', '_reardoorsR', '_reardoorsL', '_screen', '_back'))

    # ================= the lining with the body's openings, the floor, the scuttle, the wall behind
    N = c.skin(505, -1660, lod(29, 16, 9, 6), lod(16, 11, 7, 5))
    part('Mesh03__lining', 'Cloth', sheet(c.pushed(N, lod(-26, -26, -46, -46)), 12) + openings, last=2)
    if L == 0:                                                              # the roof's lining is sewn to bows
        rows = []
        for z in (40, -330, -700, -1060):
            q = c.section(z, 60)
            q = q[q[:, 1] > 1330]
            q = np.vstack((q, (q * (-1, 1, 1))[-2::-1]))[::4]
            rows.append(rod([(x * 0.955, y - 34, z) for x, y, z in q], 4, 5))
        part('Mesh03__bows', 'Cloth', *rows)
        # the dome lamp, the grab straps on the pillars, two visors folded up
        part('Mesh03__dome', 'Ivory', turned([(0, 0), (52, 0), (52, 5), (44, 14), (24, 22), (0, 24)], (0, 1397, -520), (0, -1, 0), 24))
        part('Mesh03__domering', 'Chrome', turned([(50, 0), (59, 0), (59, 5), (54, 9), (50, 7), (50, 0)], (0, 1397, -520), (0, -1, 0), 24))
        part('Mesh03__straps', 'Cloth', *[c.bead(c.spline([(s * (c.side_x(-368, y) - 32 - d), y, -368) for y, d in ((1218, 0), (1190, 16), (1130, 30), (1070, 24), (1030, 0))], 14), ((-13, -2), (13, -2), (13, 2), (-13, 2)), (s, 0, 0)) for s in both])
        part('Mesh03__strapends', 'Chrome', *[turned([(0, -2), (14, -2), (14, 3), (8, 6), (0, 6)], (s * (c.side_x(-368, y) - 32), y, -368), (-s, 0, 0), 12) for s in both for y in (1222, 1026)])
        board = lambda x, u, d: (x, 1284 + 64 * u, 322 - 146 * u + d)         # noqa: E731
        for s in both:
            q = c.rounded([(62, 0), (455, 0), (455, 1), (62, 1)], 0, 0)
            part('Mesh03__visor%s' % 'LR'[s > 0], 'Cloth', c.solid_of([[a(board(s * x, u, 0)) + a((0, 0.92, 0.40)) * d for x, u in q] for d in (-8, -14)]))
        part('Mesh03__visorrods', 'Chrome', *[rod([(s * 40, 1284, 326), (s * 470, 1284, 326)], 4, 6) for s in both])
    fore = np.array([c.section(q, lod(40, 20, 10, 6))[:lod(24, 12, 6, 4)] for q in np.linspace(825, 405, lod(10, 5, 3, 3))])
    part('Mesh03__kick', 'Cloth', *[sheet(c.pushed(fore * a((s, 1, 1)), -37), 5) for s in both], last=2)
    part('Plech01__floor', 'Black', sheet([[(x * w, y, z) for x in np.linspace(-1, 1, lod(9, 5, 4, 3))] for z, y, w in
                                           ((800, 520, 520), (720, 400, 545), (640, 300, 570), (300, 284, 600), (-300, 284, 610), (-660, 284, 612), (-1290, 284, 540))], 5), last=2)
    part('Mesh03__scuttle', 'Black', sheet([[(x * w, y, 806) for x in (-1, -0.5, 0, 0.5, 1)] for y, w in ((500, 500), (700, 535), (985, 420))], 5), last=1)
    part('Mesh03__rearwall', 'Cloth', sheet([[(x, y, z) for x in (-575, 0, 575)] for y, z in ((284, -1296), (700, -1330), (950, -1420), (968, -1440))], 5),
         sheet([[(x, y, z) for x in (-500, 0, 500)] for y, z in ((966, -1436), (966, -1600))], 5), last=2)

    # ================= the dashboard
    q = c.pushed(np.array([c.section(530, lod(30, 14, 8, 6)), c.section(505, lod(30, 14, 8, 6)), c.section(480, lod(30, 14, 8, 6))]), -24)[1]
    q = q[q[:, 1] > 835]
    keep = [0]
    for i in range(1, len(q)):                                              # (up the steep side the points would stand over each other)
        if q[keep[-1], 0] - q[i, 0] > 14 or i == len(q) - 1:
            keep.append(i)
    q = q[keep]
    x, y = q[:, 0], q[:, 1]
    x, y = np.concatenate((x, -x[-2::-1])), np.concatenate((y, y[-2::-1]))
    low = np.minimum(y - 40, 725)
    dash = [np.stack((x, y, 0 * y + 512), 1), np.stack((x * 0.998, y - 8, 0 * y + 480), 1), np.stack((x * 0.995, y - 22, 0 * y + 460), 1), np.stack((x * 0.99, y - 40, 0 * y + 451), 1), np.stack((x * 0.988, y - 62, 0 * y + 450), 1),
            np.stack((x * 0.985, low + 8, 0 * y + 454), 1), np.stack((x * 0.985, low - 8, 0 * y + 461), 1), np.stack((x * 0.985, low - 16, 0 * y + 478), 1)]
    if L:
        dash = [dash[i] for i in (2, 3, 6)]
    part('Mesh03__dash', 'Black', sheet(dash, 5), last=2)
    if L == 0:
        part('Mesh03__ledge', 'Cloth', rod([(X, Y + 2, 500) for X, Y in zip(x, y)], 9, 8))
        face = 449.0                                                        # the panel's front; what is on it stands towards the driver (-z)
        frame = c.rounded([(-79, -75), (79, -75), (79, 75), (-79, 75)], 34, 5)
        part('Mesh03__speedo', 'Black', cutter_end([(-405 + u, 830 + v) for u, v in frame], face - 5, face + 8))
        part('Mesh03__bezel', 'Chrome', c.bead([(-405 + u, 830 + v, face - 4) for u, v in c.spaced(frame, 60, True)], ((-6, 5), (-6, -1), (-2, -7), (3, -7), (6, -2), (6, 5)), (0, 0, 1), True))
        knobs = [(-268, 872), (-268, 800), (-215, 868), (-215, 800), (-160, 870), (62, 872), (62, 806), (-520, 872), (-520, 800), (-545, 836)]
        part('Mesh03__knobs', 'Chrome', *[turned([(0, -2), (9, -2), (9, 2), (4.5, 4), (4.5, 15), (10, 17), (11.5, 21), (9.5, 26), (0, 28)], (X, Y, face), (0, 0, -1), 10) for X, Y in knobs])
        # the lid of the glove box with its lock, an ashtray, the switch for the lamps' key, the crank that opens the windscreen
        lid = c.rounded([(182, 752), (500, 752), (490, 868), (182, 872)], (12, 14, 18, 14), 3)
        part('Mesh03__glovebox', 'Black', cutter_end(lid, face - 4, face + 6))
        part('Mesh03__ashtray', 'Chrome', cutter_end(c.rounded([(84, 822), (160, 822), (160, 862), (84, 862)], 8, 2), face - 7, face + 6), box(108, 136, 855, 861, face - 15, face - 5),
             turned([(0, -2), (13, -2), (13, 4), (8, 7), (0, 7)], (212, 812, face - 4), (0, 0, -1), 14), cutter_end(c.rounded([(-24, 758), (-84, 758), (-84, 846), (-24, 846)], 14, 3), face - 4, face + 5))
        part('Mesh03__gate', 'Black', box(-59, -49, 772, 834, face - 6, face + 2), box(-72, -36, 798, 808, face - 6.5, face + 2))
        part('Mesh03__opener', 'Chrome', box(-26, 26, 897, 919, 440, 470), turned([(0, 0), (12, 0), (12, 10), (0, 12)], (0, 908, 440), (0, 0, -1), 12), taper([(-4, 908, 426), (30, 902, 424), (56, 892, 424)], ((6, 4), (4, 3), (6, 5)), (0, 1, 0.01), 8))
        part('Mesh03__trim', 'Chrome', rod([(X, Y, 455) for X, Y in zip(x * 0.985, low - 2)], 4, 6))
        # a shelf below for maps, open to the front
        part('Mesh03__shelf', 'Black', sheet([[(X, Y, Z) for X in (-20, 160, 340, 520)] for Y, Z in ((672, 474), (650, 474), (646, 482), (640, 640))], 4))
    # the column with its housing and the lever for lamps and horn
    foot, top = a((-296, 716, 664), float), a((-296, 868, 338), float)
    part('Mesh03__column', 'Black', rod([top, foot], 21, 14), last=1)
    if L == 0:
        way = (foot - top) / np.linalg.norm(foot - top)
        part('Mesh03__collar', 'Black', turned([(0, 0), (30, 0), (34, 8), (34, 84), (28, 96), (0, 96)], top + way * 12, way, 20), box(-330, -262, 772, 800, 440, 470))
        k = top + way * 56
        part('Mesh03__stalk', 'Chrome', rod([k + (18, 8, 0), k + (72, 34, -6)], 4.5, 8), rod([k + (-18, -6, 0), k + (-58, -26, -4)], 4, 8))
        part('Mesh03__stalkknob', 'Black', turned([(0, 0), (7, 0), (12, 8), (12, 26), (8, 34), (0, 36)], k + (68, 32, -5.5), (0.9, 0.42, -0.1), 12), turned([(0, 0), (6, 0), (9, 6), (9, 18), (0, 22)], k + (-55, -25, -4), (-0.9, -0.4, -0.06), 10))
        part('Mesh03__mirror', 'Black', cutter_end([(X, 1240 + Y) for X, Y in c.rounded([(-92, -26), (92, -26), (92, 26), (-92, 26)], 16, 4)], 331, 341), rod([(0, 1256, 342), (0, 1290, 346), (0, 1322, 318)], 5, 8))
        part('Mesh03__mirrorglass', 'Steel', cutter_end([(X, 1240 + Y) for X, Y in c.rounded([(-87, -22), (87, -22), (87, 22), (-87, 22)], 13, 4)], 329, 333))
    part('sajtr__lever', 'Chrome', rod(c.spline([(-54, 802, 456), (-55, 804, 410), (-57, 812, 362), (-58, 826, 326)], lod(8, 4, 3, 3)), 6, 10), last=1)
    part('sajtr__knob', 'Black', turned([(0, -17), (8, -15), (15, -7), (17, 1), (14, 10), (7, 16), (0, 17)], (-58, 836, 318), (0, 0.8, -0.6), 14), last=1)
    if L == 0:
        part('sajtr__brake', 'Chrome', rod([(-140, 700, 470), (-140, 700, 420)], 6, 8))      # the hand brake is a stick under the dashboard
        part('sajtr__brakegrip', 'Black', rod([(-172, 700, 416), (-108, 700, 416)], 10, 10))
    for name, X in (('pedals', -389), ('pedals05', -172), ('pedals06', -268)):
        part(name + '__arm', 'Black', rod(c.spline([(X, 500, 780), (X, 440, 762), (X, 398, 715), (X, 376, 656)], lod(9, 4, 3, 3)), 8, 8), last=1)
        if L == 0:                                                          # a rubber with ribs
            u, n = a((0, 0.88, 0.47)), a((0, 0.47, -0.88))
            o = a((X, 380.0, 645))
            q = c.rounded([(-31, -29), (31, -29), (31, 29), (-31, 29)], 9, 3)
            part(name + '__rubber', 'Rubber', c.solid_of([[o + u * v + n * d + a((w, 0, 0)) for w, v in q] for d in (0, 9)]),
                 *[c.solid_of([[o + u * (v + dv) + n * d + a((w, 0, 0)) for w, dv in ((-26, -2.5), (26, -2.5), (26, 2.5), (-26, 2.5))] for d in (7, 12.5)]) for v in (-20, -10, 0, 10, 20)])
        else:
            part(name + '__rubber', 'Rubber', 'box(12,62,58,at=(0,0,0)) | rot(0,-28,0) | move%s' % pt((X, 378, 645)), last=1)

    # ================= the seats
    front = [(-205, 345, 0), (180, 345, 0), (203, 362, 0.3), (211, 398, 1), (206, 438, 1), (186, 463, 1), (150, 473, 1), (60, 470, 1), (-60, 462, 1), (-140, 457, 1), (-190, 452, 0.6), (-207, 440, 0)]
    rest = [(-200, 448, 0), (-214, 520, 1), (-232, 600, 1), (-254, 700, 1), (-274, 800, 1), (-294, 885, 1), (-306, 922, 1), (-324, 943, 0.8), (-350, 946, 0.5), (-374, 932, 0), (-378, 890, 0), (-352, 740, 0), (-322, 590, 0), (-292, 452, 0)]
    seat(c, L, part, 'sed00', -536, -66, front, rest, 10)
    seat(c, L, part, 'sed03', 76, 546, front, rest, 10)
    low_ = [(-1085, 330, 0), (-705, 330, 0), (-680, 346, 0.3), (-670, 388, 1), (-674, 436, 1), (-694, 462, 1), (-730, 473, 1), (-830, 469, 1), (-940, 462, 1), (-1030, 456, 1), (-1078, 452, 0.6), (-1090, 440, 0)]
    high = [(-1080, 448, 0), (-1094, 520, 1), (-1110, 600, 1), (-1130, 700, 1), (-1150, 800, 1), (-1168, 890, 1), (-1178, 930, 1), (-1196, 952, 0.8), (-1226, 956, 0.5), (-1254, 942, 0), (-1258, 900, 0), (-1232, 740, 0), (-1202, 590, 0), (-1172, 452, 0)]
    seat(c, L, part, 'sed04', -530, 530, low_, high, 22)
    if L < 2:
        for name, m in (('sed00', -301), ('sed03', 311)):
            t = []
            for s in both:
                X = m + s * 246
                t.append(rod(c.spline([(X, 296, 130), (X, 330, 168), (X, 372, 130), (X, 380, 0), (X, 384, -160), (X, 440, -262), (X, 640, -318), (X, 860, -366), (X - s * 14, 930, -384), (X - s * 60, 962, -392), (m, 966, -394)], lod(40, 12, 5, 5)), 10, 8))
                t.append(rod([(X, 292, -170), (X, 382, -170)], 10, 8))
                if L == 0:
                    t.append(strip([(X, 292, 200), (X, 292, -220)], 34, 7))          # the runners on the floor
            part(name + '__tubes', 'Chrome', *t)

    # ================= below
    rows = []
    for z in c.stations(lod(26, 12, 7, 4), 1700, -2110):
        q = c.section(z)[0]
        rows.append([(x * q[0], q[1] + 6, z) for x in np.linspace(-1, 1, lod(7, 3, 3, 3))])
    part('telo__floor', 'Chassis', sheet(rows, 5))
    for s in both:
        t = np.radians(np.linspace(4, 176, lod(20, 10, 6, 5)))
        arc = [(318 + 396 * np.sin(u), -1600 + 396 * np.cos(u)) for u in t]
        part('telo__well%s' % ('R' if s > 0 else 'L'), 'Chassis', sheet([[(s * x, y, z) for y, z in arc] for x in (546, 720)], 4),
             cutter([(z, y) for y, z in arc], *sorted((s * 543, s * 549))), last=2)
    part('telo__cradle', 'Chassis', box(-120, 120, 232, 330, 1500, 1890) + (' | bevel(all,18)' if L == 0 else ''), box(-400, 400, 262, 312, 1880, 1925),
         *[rod([(s * 290, 300, 1240), (s * 300, 290, 1660), (s * 300, 292, 1960)], 34, 12) for s in both], last=2)
    part('telo__exhaust', 'Chassis', rod(c.spline([(150, 192, 1300), (168, 170, 1130), (170, 166, 980), (170, 166, 300), (170, 166, -500), (176, 167, -900), (232, 174, -1130), (262, 226, -1420), (264, 240, -1560), (262, 222, -1780), (263, 214, -2000), (264, 212, -2325)], lod(44, 16, 8, 8)), 21, 12), last=1)
    if L < 2:
        part('telo__silencer', 'Chassis', turned([(0, -345), (26, -345), (40, -338), (58, -322), (58, 322), (40, 338), (26, 345), (0, 345)], (170, 158, 80), (0, 0, 1), 24))
        # the wishbones and rods in front, the bars of the suspension under the floor
        part('telo__arms', 'Chassis', *[rod([(s * 290, 236, 1720), (s * 420, 226, 1690), (s * 570, 216, 1650), (s * 420, 226, 1604), (s * 290, 236, 1560)], 15, 8) for s in both], *[rod([(s * 290, 420, 1642), (s * 545, 404, 1642)], 17, 8) for s in both],
             rod([(-540, 300, 1500), (540, 300, 1500)], 12, 8), *[rod([(s * 300, 236, 1560), (s * 300, 206, 900), (s * 300, 206, 380)], 17, 8) for s in both])
    if L == 0:
        part('telo__brakes', 'Black', *[turned([(0, -20), (128, -20), (132, -12), (132, 6), (120, 14), (0, 14)], (s * 552, 318, 1642), (s, 0, 0), 30) for s in both], *[turned([(0, -20), (128, -20), (132, -12), (132, 6), (120, 14), (0, 14)], (s * 606, 318, -1600), (s, 0, 0), 30) for s in both])
        part('telo__under', 'Chassis', *[box(x0, x0 + 40, 172, 192, -1150, 1150) for x0 in (-470, -250, 60, 430)], *[box(-560, 560, 170, 192, z - 22, z + 22) for z in (860, 420, -60, -560, -1040)],
             *[turned([(57, -13), (63, -13), (63, 13), (57, 13), (57, -13)], (170, 158, z), (0, 0, 1), 24) for z in (340, -180)])
        part('telo__dampers', 'Black', *[rod([(s * 380, 300, -1560), (s * 440, 560, -1500)], 26, 14) for s in both], *[rod([(s * 330, 300, 1600), (s * 350, 520, 1560)], 24, 14) for s in both])
        part('telo__trailing', 'Chassis', *[rod([(s * 500, 236, -900), (s * 540, 290, -1240), (s * 560, 318, -1600)], 20, 10) for s in both], rod([(-520, 236, -900), (520, 236, -900)], 32, 14), rod([(-500, 330, -1680), (440, 420, -1690)], 11, 8))
        part('telo__tank', 'Chassis', box(-330, 220, 262, 400, -2060, -1800) + ' | bevel(all,28)')
        # what one sees of the engine through the wheels: sump, gearbox, the gaiters of the shafts
        part('telo__engine', 'Black', box(-150, 130, 205, 620, 820, 1420) + ' | bevel(all,30)', turned([(0, 0), (112, 0), (128, 40), (120, 180), (84, 330), (0, 340)], (0, 318, 1430), (0, 0, 1), 20))
        part('AXIS00__gaiters', 'Rubber', *[turned([(0, 0)] + [(r_, x_) for i in range(5) for r_, x_ in ((46 - 3 * i, 5 + 17 * i), (56 - 4 * i, 13 + 17 * i))] + [(26, 92), (0, 92)], (s * 520, 318, 1642), (-s, 0, 0), 18) for s in both])
    # these two frames the game itself puts between the wheels' middles
    part('AXIS00__shafts', 'Chassis', rod([(-600, 318, 1642), (600, 318, 1642)], 20, 12), *[rod([(s * 440, 318, 1642), (s * 540, 318, 1642)], 42, 14) for s in both], last=2)
    part('AXIS01__beam', 'Chassis', rod([(-630, 318, -1600), (630, 318, -1600)], 34, 14), last=2)


def wheel(c, L, let, part, both):
    """About their own frames: the wheel (its outside to the left) and the steering wheel."""
    rod, turned, sheet, loop, taper, pts = c.rod, c.turned, c.sheet, c.loop, c.taper, c.pts
    lod = lambda *v: v[L]                                                   # noqa: E731
    o, mid = (-1, 0, 0), (0, 0, 0)

    def around(P, n, bend=None):
        """A turned skin through the profile P (radius, along), n steps round; `bend`(step, point) moves its points along the axis."""
        rows = []
        for i, (r, h) in enumerate(P):
            row = []
            for k in range(n):
                t = 2 * np.pi * k / n
                row.append((-(h + (bend(k, i) if bend else 0)), r * np.cos(t), r * np.sin(t)))
            rows.append(row)
        return sheet(rows, 1.0)[:-1] + ',closed=true)'
    side = [(203, 28), (208, 40), (216, 46), (222, 47), (228, 47), (236, 53), (252, 58), (268, 58.5), (271, 57), (274, 58.5), (292, 56), (308, 51), (311, 48.5), (314, 49), (326, 41), (336, 32), (342, 27)]
    mirror = [(r, -44 - h) for r, h in side[::-1]]
    if L == 0:
        n = 52
        part('WHEEL__tire', 'Rubber', around(side, n), around(mirror[:1] + mirror[2:10:2] + mirror[10:], n // 2))
        # the tread: four ribs, the grooves between them run in zigzag, the shoulders are notched
        tread, wave = [(330, 26), (341, 26.5), (348, 23)], [0, 0, 0]
        for h in (3.5, -22, -47.5):
            tread += [(350.5, h + 4.2), (344, h + 1.8), (344, h - 1.8), (350.5, h - 4.2)]
            wave += [1, 1, 1, 1]
        tread += [(348, -67), (341, -70.5), (330, -70)]
        wave += [0, 0, 0]
        ends = {1: -1, 2: -1, len(tread) - 2: 1, len(tread) - 3: 1}
        zig = lambda k, i: (2.6 if k % 2 else -2.6) * wave[i] + (1.6 * ends.get(i, 0) if k % 4 < 2 else 0)      # noqa: E731
        part('WHEEL__tread', 'Rubber', around(tread, 96, zig))
    else:
        tyre = [(204, 34), (222, 47), (255, 58), (292, 55), (325, 42), (343, 26), (350, 8), (351, -22), (350, -52), (343, -70), (325, -86), (292, -99), (255, -102), (222, -91), (204, -78)]
        tyre = [tyre[i] for i in lod(0, (0, 1, 2, 4, 5, 7, 9, 10, 12, 14), (0, 2, 5, 9, 12, 14), (0, 4, 10, 14))]
        part('WHEEL__tire', 'Rubber', turned(tyre + tyre[:1], mid, o, exactly=lod(0, 32, 18, 12)))
    n = lod(48, 28, 16, 12)
    rim = [(203, 18), (204, 30), (209, 37), (214, 44), (219, 46), (222, 42), (221, 36), (214, 30), (212, 18), (212, -70), (203, -70), (203, 18)]
    part('WHEEL__rim', 'Wheel', turned(rim if L == 0 else [(203, 16), (212, 44), (222, 42), (212, 20), (203, 16)], mid, o, exactly=n), last=1)
    if L == 0:
        disc = [(0, 62), (150, 24), (204, 14), (204, 21), (198, 23), (154, 32), (151, 36), (150, 50), (145, 57), (132, 63), (112, 71), (92, 77), (74, 80), (0, 80), (0, 62)]
        e = turned(disc, mid, o, exactly=n)
        hole = '[%s]' % ','.join('(%s,%s)' % (c.f(u), c.f(v)) for u, v in c.rounded([(-25, 153.5), (25, 153.5), (29, 197), (-29, 197)], (3, 3, 9, 9), 3))
        e += ' | cut(union([%s]))' % ','.join('side(%s,-20,49) | rot(0,%d,0)' % (hole, 30 * k) for k in range(12))
    else:
        disc = [(204, 20), (152, 32), (148, 52), (112, 71), (74, 80), (0, 80), (0, 60), (190, 6)] if L == 1 else [(212, 40), (150, 40), (76, 78), (0, 80), (0, 60), (212, 6)]
        k = [i for i, q in enumerate(disc) if q[0] == 0][1]
        e = turned(disc[k:] + disc[:k], mid, o, exactly=n)
    part('WHEEL__disc', 'Wheel', e)
    part('WHEEL__drum', 'Black', turned([(0, -8), (192, -8), (178, -40), (160, -64), (0, -64)], mid, o, exactly=lod(36, 14, 8, 8)), last=1)
    if L == 0:
        part('WHEEL__valve', 'Black', rod([(-2, 176, 0), (-30, 172, 0), (-46, 169, 0)], 5, 8), rod([(-44, 169.5, 0), (-54, 167.5, 0)], 6.5, 8))
    part('WHEEL__cap', 'Chrome', turned([(0, 74), (69, 74), (70, 80), (67, 86), (58, 93), (42, 98), (24, 100), (15, 100), (15, 104), (12, 107), (0, 107)] if L == 0 else [(0, 74), (69, 76), (60, 92), (24, 101), (0, 102)], mid, o, 34), last=2)
    if L == 0:
        part('WHEEL__nut', 'Chrome', turned([(0, 100), (12, 100), (11, 111), (0, 112)], mid, o, exactly=6))
    # the steering wheel: rim, three spokes that grow into the hub, rings round the horn's button
    u = np.linspace(0, 2 * np.pi, lod(60, 26, 12, 8), endpoint=False)
    part('SWHEEL__rim', 'Black', 'sweep(circle2d(%d,segs=%d),%s,closed=true)' % (13 if L == 0 else 12, lod(10, 6, 4, 3), pts([(190 * np.sin(t), 190 * np.cos(t), -100) for t in u])))
    spokes = []
    for t in np.radians((0, 120, 240)):
        q = lambda r, z: (r * np.sin(t), r * np.cos(t), z)                    # noqa: E731,B023
        if L < 2:
            spokes.append(taper([q(26, -62), q(60, -70), (q(100, -80)), q(145, -91), q(184, -100)], ((13, 22), (9, 13), (7, 10), (6.5, 9.5), (8, 12)), (0, 0.001, -1), 10, ends=False))
        else:
            spokes.append(rod([q(30, -78), q(186, -100)], 9, 6))
    part('SWHEEL__spokes', 'Black', *spokes, last=2)
    hub = [(0, 98), (15, 99), (17, 101), (20, 101), (22, 98), (26, 98), (28, 101), (32, 101), (36, 97), (42, 90), (46, 72), (45, 50), (36, 20), (0, 20)] if L == 0 else [(0, 104), (28, 99), (42, 88), (44, 60), (34, 20), (0, 20)]
    part('SWHEEL__hub', 'Black', turned(hub, mid, (0, 0, -1), 32), last=2)
