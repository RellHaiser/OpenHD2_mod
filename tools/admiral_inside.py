"""The cabin, the underside and the wheels of the Opel Admiral (tools/admiral_source.py has the curves and explains the axes)."""
import numpy as np

from citroen_inside import seat

a = np.array


def raised(P, up, on):
    """A seat's side view (Z, Y, swell) moved up and ahead."""
    return [(z + on, y + up, k) for z, y, k in P]


def inside(c, L, let, part, both):
    box, rod, strip, turned, sheet, cutter, cutter_end, pts, taper = c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.pts, c.taper
    lod = lambda *v: c.pick(L, *v)                                                   # noqa: E731
    openings = ''.join(' | cut(%s)' % x for x in ('_doorsR', '_doorsL', '_reardoorsR', '_reardoorsL', '_screen', '_back'))
    up, on, A = c.UP, c.AHEAD, c.AXLE
    FLOOR = 404.0

    # ================= the lining with the body's openings, the floor, the scuttle, the wall behind
    N = c.skin(A - 905, A - 3330, (12, 11, 10, 6)[L], (9, 8, 7, 5)[L])
    part('Mesh03__lining', 'Cloth', sheet(c.pushed(N, lod(-26, -26, -46, -46)), 12) + openings, last=2)
    if L == 0:                                                              # the roof's lining is sewn to bows
        rows = []
        for z in (150, -250, -650, -1000):
            q = c.section(z, 60)
            q = q[q[:, 1] > 1490]
            q = np.vstack((q, (q * (-1, 1, 1))[-2::-1]))[::10]
            rows.append(rod([(x * 0.955, y - 34, z) for x, y, z in q], 4, 4))
        part('Mesh03__bows', 'Cloth', *rows)
        # the dome lamp, the grab straps on the pillars, two visors folded up
        part('Mesh03__dome', 'Ivory', turned([(0, 0), (52, 0), (52, 5), (44, 14), (24, 22), (0, 24)], (0, 1601, -420), (0, -1, 0), 24))
        part('Mesh03__domering', 'Chrome', turned([(50, 0), (59, 0), (59, 5), (54, 9), (50, 7), (50, 0)], (0, 1601, -420), (0, -1, 0), 24))
        part('Mesh03__straps', 'Cloth', *[c.bead(c.spline([(s * (c.side_x(-277, y) - 32 - d), y, -277) for y, d in ((1450, 0), (1420, 16), (1350, 30), (1280, 24), (1236, 0))], 14), ((-13, -2), (13, -2), (13, 2), (-13, 2)), (s, 0, 0)) for s in both])
        part('Mesh03__strapends', 'Chrome', *[turned([(0, -2), (14, -2), (14, 3), (8, 6), (0, 6)], (s * (c.side_x(-277, y) - 32), y, -277), (-s, 0, 0), 12) for s in both for y in (1454, 1232)])
        for s in both:
            q = c.rounded([(62, 0), (455, 0), (455, 1), (62, 1)], 0, 0)
            part('Mesh03__visor%s' % 'LR'[s > 0], 'Cloth', c.solid_of([[a((s * x, 1500 + 46 * u - 0.94 * d, 420 - 150 * u - 0.3 * d)) for x, u in q] for d in (4, 11)]))
        part('Mesh03__visorrods', 'Chrome', *[rod([(s * 40, 1500, 424), (s * 470, 1500, 424)], 4, 6) for s in both])
    z0 = A - 680
    fore = a([c.section(q, lod(40, 20, 10, 6))[:lod(26, 13, 6, 4)] for q in np.linspace(z0, A - 905, lod(8, 5, 3, 3))])
    part('Mesh03__kick', 'Cloth', *[sheet(c.pushed(fore * a((s, 1, 1)), -34), 5) for s in both], last=2)
    way = [(z, y, float(c.side_x(z, y)) - 22) for z, y in ((905, 660), (830, 545), (745, 428), (690, FLOOR), (300, FLOOR), (-300, FLOOR), (-900, FLOOR))] + [(-1060, FLOOR, 520), (-1390, FLOOR, 520)]
    part('Plech01__floor', 'Black', sheet([[(x * w, y, z) for x in np.linspace(-1, 1, lod(9, 5, 4, 3))] for z, y, w in way], 5), last=2)
    part('Mesh03__scuttle', 'Black', sheet([[(x * w, y, 912) for x in (-1, -0.5, 0, 0.5, 1)] for y, w in ((610, float(c.side_x(912, 610)) - 26), (760, float(c.side_x(912, 760)) - 26), (900, float(c.side_x(912, 900)) - 26), (1120, 480), (1160, 330))], 5), last=1)
    part('Mesh03__rearwall', 'Cloth', sheet([[(x * (float(c.side_x(z, y)) - 34), y, z) for x in (-1, 0, 1)] for y, z in ((780, -1382), (1100, -1420), (1235, -1446), (1258, -1462))], 5),
         sheet([[(x * (float(c.side_x(z, y)) - 34), y, z) for x in (-1, 0, 1)] for y, z in ((1256, -1458), (1262, -1530), (1262, -1580))], 5), sheet([[(x, y, -1384) for x in (-525, 0, 525)] for y in (FLOOR, 790)], 5), last=2)
    if L == 0:                                                              # the tunnel for the propeller shaft, a foot rail behind the front seats
        part('Plech01__tunnel', 'Black', c.solid_of([[(x, y, z) for x, y in ((-120, FLOOR - 4), (-92, FLOOR + h * 0.7), (-50, FLOOR + h), (50, FLOOR + h), (92, FLOOR + h * 0.7), (120, FLOOR - 4))] for z, h in ((800, 96), (560, 88), (250, 52), (-700, 52))]))
        part('Mesh03__footrail', 'Chrome', rod([(-430, 470, -480), (430, 470, -480)], 13, 12), *[rod([(s * 400, FLOOR, -470), (s * 400, 470, -480)], 8, 8) for s in both])

    # ================= the dashboard: one pressed sheet in the body's colour, from the windscreen over a soft edge down to the knees
    X = np.linspace(-1, 1, lod(23, 11, 7, 5))
    face = 548.0
    foot = lambda x: float(min(c.screen(x, 1214 - 14 * abs(x) / 578)[2], 690)) + 6     # noqa: E731
    rows = []
    for y, z, u in ((1222, 0, 1), (1216, 0, 0.72), (1206, 0, 0.38), (1196, 24, 0), (1180, 8, 0), (1120, 0, 0), (1020, 2, 0), (972, 7, 0), (954, 16, 0), (946, 32, 0), (948, 62, 0)):
        rows.append([])
        for t in X:
            x = t * (640 if u < 0.99 else 585)
            rows[-1].append((x, y - 26 * t * t * (y > 1100), (face + z) + (foot(min(abs(x), 578)) - 12 - face - 24) * u))
    if L:
        rows = [rows[i] for i in lod((), (0, 2, 3, 5, 7, 9), (0, 3, 5, 8), (0, 3, 8))]
    part('Mesh03__dash', 'Paint', sheet(rows, 4), last=2)
    at = lambda x, y, d=0.0: (x, y, face - 2 - d)                           # noqa: E731   the panel's front; what is on it stands towards the driver (-z)
    if L < 2:
        # two round dials, the bright piece between them with its badge, a small gauge on the left, a clock on the right
        for n, x in (('speedo', -140), ('gauges', 140)):
            part('Mesh03__%s' % n, 'Ivory', turned([(0, -4), (61, -4), (61, 2), (58, 5), (0, 5)], at(x, 1078), (0, 0, -1), 36))
    if L == 0:
        for n, x in (('speedoring', -140), ('gaugesring', 140)):
            part('Mesh03__%s' % n, 'Chrome', turned([(59, -3), (67, -3), (67, 5), (63, 10), (59, 7), (59, -3)], at(x, 1078), (0, 0, -1), 36))
        q = c.rounded([(-50, 962), (50, 962), (50, 1176), (-50, 1176)], 6, 3)
        part('Mesh03__centre', 'Chrome', cutter_end(q, face - 9, face + 8), *[box(x - 3, x + 3, 972, 1166, face - 14, face - 6) for x in (-42, -28, 28, 42)])
        part('Mesh03__badge', 'Black', turned([(0, -2), (36, -2), (36, 4), (32, 7), (0, 7)], at(0, 1032, 6), (0, 0, -1), 30))
        part('Mesh03__badgering', 'Chrome', turned([(34, -2), (40, -2), (40, 6), (37, 9), (34, 7), (34, -2)], at(0, 1032, 6), (0, 0, -1), 30))
        part('Mesh03__ashtray', 'Chrome', cutter_end(c.rounded([(-24, 1086), (24, 1086), (20, 1160), (-20, 1160)], 8, 3), face - 17, face - 4))
        part('Mesh03__clock', 'Ivory', cutter_end(c.rounded([(374, 1020), (494, 1020), (494, 1140), (374, 1140)], 10, 3), face - 8, face + 6))
        part('Mesh03__fuel', 'Ivory', cutter_end(c.rounded([(-548, 1040), (-488, 1040), (-488, 1112), (-548, 1112)], 6, 3), face - 7, face + 6))
        ribs = []
        for x0, x1, lo, hi in ((362, 506, 1030, 1130), (-556, -480, 1046, 1106)):
            for x in (x0, x1):
                ribs.append(box(x - 7, x + 7, lo, hi, face - 11, face + 2))
        part('Mesh03__ribs', 'Chrome', *ribs)
        stem = [(0, 0), (5, 0), (5, 14), (13, 21), (11, 32), (0, 35)]
        part('Mesh03__knobs', 'Ivory', *[turned(stem, at(x, y), (0, 0, -1), exactly=6) for x, y in ((-236, 996), (-88, 984), (222, 992), (-20, 968))],
             *[turned([(0, -2), (15, -2), (14, 15), (0, 19)], at(x, y), (0, 0, -1), exactly=9) for x, y in ((-480, 1158), (430, 1166), (0, 1150))],
             turned([(0, 0), (6, 0), (6, 14), (11, 20), (12, 40), (8, 48), (0, 50)], (0, 1214, 628), (0, 1, 0), 14))
        part('Mesh03__tell', 'Red', turned([(0, -2), (7, -2), (7, 4), (4, 7), (0, 8)], at(86, 992), (0, 0, -1), 12))
        part('Mesh03__tellring', 'Chrome', turned([(6, -2), (10, -2), (10, 4), (6, 5), (6, -2)], at(86, 992), (0, 0, -1), 14))
        part('Mesh03__glovelid', 'Paint', cutter_end(c.rounded([(250, 966), (600, 966), (600, 1006), (250, 1006)], 10, 3), face - 2, face + 10))
        # the throttle's big knob below
        part('Mesh03__throttle', 'Ivory', turned([(0, 0), (10, 0), (10, 30), (22, 38), (26, 48), (22, 58), (0, 62)], (-20, 922, face + 30), (0, -0.25, -0.97), 18))
        part('Mesh03__moulding', 'Chrome', rod([(x, 1224 - 14 * abs(x) / 578, foot(x) - 9) for x in np.linspace(-560, 560, 9)], 4, 6))
        # the round mirror that hangs from the windscreen's bar
        part('Mesh03__mirror', 'Black', turned([(0, 0), (44, 2), (48, 8), (46, 14), (30, 22), (0, 26)], (-34, 1428, 500), (0, 0, 1), 26))
        part('Mesh03__mirrorglass', 'Steel', turned([(0, -3), (43, -3), (43, 3), (0, 3)], (-34, 1428, 500), (0, 0, 1), 26))
        part('Mesh03__mirrorarm', 'Chrome', rod([(-34, 1428, 522), (-20, 1470, 536), (0, 1482, 536)], 5, 8))
    # the column with its clamp, the lever for lamps and horn
    shift = a((0, up, on))
    low, top = a((-296, 716, 664), float) + shift, a((-296, 868, 338), float) + shift
    part('Mesh03__column', 'Black', rod([top, low], 23, 16), last=1)
    if L == 0:
        way = (low - top) / np.linalg.norm(low - top)
        part('Mesh03__collar', 'Black', turned([(0, 0), (28, 0), (31, 6), (31, 58), (26, 66), (0, 66)], top + way * 12, way, 20), box(-334, -258, 896, 950, face + 2, face + 46))
        k = top + way * 46
        part('Mesh03__stalk', 'Chrome', rod([k + (16, 0, 0), k + (70, 14, -14)], 4, 8), rod([k + (-16, 0, 0), k + (-62, -20, -12)], 4, 8))
        part('Mesh03__stalkknob', 'Ivory', turned([(0, 0), (6, 0), (10, 6), (10, 20), (6, 27), (0, 28)], k + (68, 14, -14), (0.96, 0.25, -0.1), 12), turned([(0, 0), (6, 0), (10, 6), (10, 20), (6, 27), (0, 28)], k + (-60, -20, -12), (-0.94, -0.3, -0.1), 12))
    # the gear lever: out of the floor, cranked back to a pale knob beside the driver's knee; the hand brake's grip hangs under the dashboard
    way = [(46, FLOOR + 30, 590), (44, 560, 578), (38, 634, 545), (24, 676, 470), (4, 704, 380), (-10, 726, 300)]
    part('sajtr__lever', 'Black', rod(c.spline(way, lod(18, 7, 4, 4)), 9, 10), last=1)
    part('sajtr__knob', 'Ivory', turned([(0, -25), (13, -22), (23, -11), (26, 1), (22, 14), (12, 22), (0, 25)], (-14, 732, 282), (-0.2, 0.28, -0.94), 20), last=1)
    if L == 0:
        part('sajtr__boot', 'Rubber', turned([(0, 0), (52, 0), (48, 10), (30, 18), (22, 34), (14, 40), (14, 58), (0, 60)], (46, FLOOR + 78, 590), (0, 1, 0), 20))
        part('sajtr__brake', 'Black', taper([(-186, 940, face + 40), (-186, 925, face + 8), (-186, 870, face - 14), (-186, 806, face - 20)], ((8, 8), (10, 9), (12, 11), (14, 12)), (0, 0.3, -1), 10))
    for name, x in (('pedals', -389), ('pedals05', -172), ('pedals06', -268)):
        o, u, n = a((x, 380.0 + up, 645 + on)), a((0, 0.88, 0.47)), a((0, 0.47, -0.88))
        part(name + '__arm', 'Black', rod(c.spline([(x, 470 + up, 800 + on), (x, 436 + up, 766 + on), (x, 398 + up, 715 + on), (x, 376 + up, 656 + on)], lod(9, 4, 3, 3)), 8, 8), last=1)
        tall = 62 if name == 'pedals05' else 31                             # the throttle is a long tread
        if L == 0:
            w = 31 if tall < 40 else 24
            q = c.rounded([(-w, -tall), (w, -tall), (w, tall), (-w, tall)], 9, 1)
            part(name + '__rubber', 'Rubber', c.solid_of([[o + u * v + n * d + a((w, 0, 0)) for w, v in q] for d in (0, 10)]))
        else:
            part(name + '__rubber', 'Rubber', c.solid_of([[o + u * v + n * d + a((w, 0, 0)) for w, v in ((-28, -tall), (28, -tall), (28, tall), (-28, tall))] for d in (0, 10)]), last=1)

    # ================= the seats
    front = raised([(-205, 330, 0), (190, 330, 0), (224, 380, 1), (218, 444, 1), (190, 472, 1), (140, 480, 1), (-20, 466, 1), (-180, 453, 0.7), (-207, 440, 0)], up, on)
    rest = raised([(-200, 448, 0), (-214, 520, 1), (-243, 650, 1), (-287, 850, 1), (-312, 958, 1), (-334, 987, 0.8), (-366, 989, 0.4), (-394, 966, 0), (-366, 740, 0), (-300, 452, 0)], up, on)
    seat(c, L, part, 'sed00', -614, -22, front, rest, 6, False)
    seat(c, L, part, 'sed03', 34, 626, front, rest, 6, False)
    low_ = raised([(-1085, 300, 0), (-705, 300, 0), (-666, 374, 1), (-671, 444, 1), (-698, 472, 1), (-745, 480, 1), (-905, 466, 1), (-1066, 453, 0.7), (-1090, 440, 0)], up, -80)
    high = raised([(-1080, 448, 0), (-1094, 520, 1), (-1121, 650, 1), (-1165, 850, 1), (-1192, 980, 1), (-1212, 1012, 0.8), (-1246, 1016, 0.5), (-1276, 1000, 0), (-1278, 920, 0), (-1262, 740, 0), (-1240, 590, 0), (-1210, 452, 0)], up, -80)
    seat(c, L, part, 'sed04', -520, 520, low_, high, 9, False)
    if L < 2:
        # what fills the corners beside the rear seat, over the wheels: arm rests
        part('sed04__sides', 'Cloth', *[c.solid_of([[(s * x, y, z) for x in (x0, x1)] + [(s * x1, FLOOR + 4, z), (s * x0, FLOOR + 4, z)] for z, y, x0, x1 in ((-800, 640, 560, 655), (-850, 690, 548, 675), (-1100, 730, 528, 690), (-1400, 790, 528, 690))]) for s in both])
        # an arm rest in the middle of the back, the low frames of the front seats
        if L == 0:
            part('sed04__arm', 'Seat', c.solid_of([[(x, v, z) for x, v in c.rounded([(-92, y - h), (92, y - h), (92, y + h), (-92, y + h)], 18, 3)] for z, y, h in ((-905, 700, 20), (-912, 700, 34), (-930, 701, 40), (-1230, 720, 44))]))
        for name, m in (('sed00', -318), ('sed03', 330)):
            part(name + '__frame', 'Black', *[box(m + s * 230 - 16, m + s * 230 + 16, FLOOR - 2, FLOOR + 50, -120, 250) for s in both])

    # ================= below
    rows = []
    for z in c.stations(lod(26, 12, 7, 4), A + 395, A - 4100):
        q = c.section(z)[0]
        w = abs(float(q[0])) - 4
        rows.append([(x * w, q[1] + 7 + (70 if z < -1150 and abs(x) < 0.99 else 0) * min(1, (-1150 - z) / 200), z) for x in np.linspace(-1, 1, lod(9, 5, 3, 3))])
    part('telo__floor', 'Chassis', sheet(rows, 5) + ' | cut(_arches)')
    R, r = c.REAR_AXLE, 424
    for s in both:
        t = np.radians(np.linspace(-6, 186, (9, 8, 6, 5)[L]))
        arc = [(365 + r * np.sin(u), R + r * np.cos(u)) for u in t]
        part('telo__well%s' % ('R' if s > 0 else 'L'), 'Chassis', sheet([[(s * x, y, z) for y, z in arc] for x in (527, 716)], 4) if L > 1 else sheet([[(s * 527, y, z) for y, z in arc], [(s * max(716, float(c.side_x(z, y)) - 4), y, z) for y, z in arc]], 4),
             cutter([(z, y) for y, z in arc], *sorted((s * 524, s * 530))), last=2)
    part('telo__cradle', 'Chassis', box(-150, 150, 236, 340, 1470, 1800) + (' | bevel(all,18)' if L == 0 else ''),
         *[rod([(s * 280, 330, 1150), (s * 292, 320, 1600), (s * 296, 330, 1985)], 34, 12) for s in both], last=2)
    part('telo__exhaust', 'Chassis', rod(c.spline([(190, 250, 1330), (196, 222, 1130), (196, 214, 980), (196, 212, 300), (196, 212, -500), (200, 222, -900), (236, 268, -1150), (262, 420, -1420), (268, 448, -1555), (268, 410, -1720), (266, 300, -2000), (264, 262, -2300), (264, 250, -2650)], (20, 14, 9, 8)[L]), 23, 12), last=1)
    if L < 2:
        part('telo__silencer', 'Chassis', turned([(0, -365), (28, -365), (44, -356), (66, -338), (66, 338), (44, 356), (28, 365), (0, 365)], (196, 222, 60), (0, 0, 1), 24))
        # the arms of the front suspension, each with its spring case; springs of the rear axle
        part('telo__arms', 'Chassis', *[rod([(s * 290, 300, 1700), (s * 420, 288, 1660), (s * 540, 280, 1612), (s * 420, 288, 1560), (s * 290, 300, 1500)], 16, 8) for s in both], *[rod([(s * 290, 470, 1602), (s * 530, 452, 1602)], 17, 8) for s in both],
             rod([(-540, 330, 1460), (540, 330, 1460)], 12, 8), *[strip([(s * 470, 372, -780), (s * 470, 318, -1100), (s * 470, 300, R), (s * 470, 330, -1980), (s * 470, 410, -2240)], 52, 26) for s in both])
    if L == 0:
        drum = [(0, -20), (148, -20), (148, 8), (0, 14)]
        part('telo__brakes', 'Black', *[turned(drum, (s * 592, 365, z), (s, 0, 0), exactly=14) for s in both for z in (A, R)])
        part('telo__under', 'Chassis', *[box(x0, x0 + 46, 292, 334, -1050, 1150) for x0 in (-500, -250, 60, 454)])
        part('telo__dampers', 'Black', *[rod([(s * 410, 330, R + 90), (s * 380, 560, R + 150)], 26, 14) for s in both], *[rod([(s * 340, 340, 1560), (s * 350, 560, 1530)], 24, 14) for s in both])
        part('telo__propshaft', 'Chassis', rod([(0, 336, 900), (0, 352, -1420)], 30, 14), turned([(0, 0), (52, 0), (70, 30), (70, 50), (40, 70), (0, 70)], (0, 338, 870), (0, 0, -1), 18))
        part('telo__tank', 'Chassis', box(-360, 190, 268, 400, -2230, -1900) + ' | bevel(all,28)')
        # what one sees of the engine through the wheels: the sump and the gearbox
        part('telo__engine', 'Black', box(-130, 130, 268, 760, 950, 1700) + ' | bevel(all,30)', turned([(0, 0), (150, 0), (150, 40), (110, 90), (88, 330), (0, 340)], (0, 390, 960), (0, 0, -1), 20))
    # these two frames the game itself puts between the wheels' middles
    part('AXIS00__shafts', 'Chassis', *[rod([(s * 300, 365, A), (s * 612, 365, A)], 26, 12) for s in both], last=2)
    part('AXIS01__beam', 'Chassis', rod([(-612, 365, R), (612, 365, R)], 38, 14), last=2)
    if L < 2:
        part('AXIS01__diff', 'Chassis', turned([(0, -150), (44, -150), (128, -60), (142, 0), (128, 60), (44, 150), (0, 150)], (0, 365, R), (1, 0, 0), 24), turned([(0, 0), (96, 0), (60, 150), (0, 150)], (0, 365, R + 60), (0, 0, 1), 18))


def wheel(c, L, let, part, both):
    """About their own frames: the wheel (its outside to the left) and the steering wheel."""
    rod, turned, sheet, taper, pts = c.rod, c.turned, c.sheet, c.taper, c.pts
    lod = lambda *v: c.pick(L, *v)                                                   # noqa: E731
    o, mid = (-1, 0, 0), (0, 0, 0)

    # the tyre, 6.50-16, its middle 22 mm inside the frame; the tread is relief
    tyre = [(208, 34), (221, 50), (240, 58), (272, 61.5), (304, 58), (336, 45), (353, 31), (362, 14), (365, -4), (365, -40), (362, -58), (353, -75), (336, -89), (304, -102), (262, -105), (222, -92), (208, -78)]
    tyre = [tyre[i] for i in lod((0, 2, 3, 5, 6, 7, 8, 9, 11, 13, 16), (0, 1, 3, 5, 7, 8, 9, 10, 12, 14, 16), (0, 2, 5, 8, 9, 12, 16), (0, 5, 8, 9, 12, 16))]
    part('WHEEL__tire', 'Rubber', turned(tyre + tyre[:1], mid, o, exactly=(30, 22, 18, 12)[L]))
    n = (26, 20, 16, 12)[L]
    rim = [(205, 14), (211, 40), (218, 48), (226, 42), (214, 30), (214, -70), (205, 14)]
    part('WHEEL__rim', 'Wheel', turned(rim if L == 0 else [(205, 12), (214, 47), (225, 45), (214, 20), (205, 12)], mid, o, exactly=n), last=1)
    # a deep dish with a raised ring that carries the cap; the slots at its edge are paint
    disc = {0: [(0, 30), (206, -6), (206, 4), (172, 12), (150, 42), (124, 50), (0, 50)], 1: [(0, 30), (206, -6), (206, 6), (168, 14), (150, 42), (124, 50), (0, 50)]}.get(
        L, [(0, 20), (214, 6), (214, 38), (150, 30), (130, 50), (0, 50)])
    e = turned(disc, mid, o, exactly=n)
    part('WHEEL__disc', 'Wheel', e)
    part('WHEEL__drum', 'Black', turned([(0, -12), (196, -12), (172, -64), (0, -64)], mid, o, exactly=(12, 12, 8, 8)[L]), last=0)
    cap = [(0, 44), (126, 44), (126, 56), (108, 66), (84, 90), (48, 102), (0, 105)]
    part('WHEEL__cap', 'Chrome', turned(cap if L == 0 else [(0, 44), (125, 46), (122, 58), (106, 72), (70, 96), (0, 105)], mid, o, exactly=(24, 20, 12, 8)[L]))
    # the steering wheel: rim with finger bumps behind, three bundles of wires that grow into the hub, the dial in its middle
    u = np.linspace(0, 2 * np.pi, lod(60, 26, 12, 8), endpoint=False)
    part('SWHEEL__rim', 'Black', 'sweep(circle2d(%d,segs=%d),%s,closed=true)' % (12, lod(10, 6, 4, 3), pts([(194 * np.sin(t), 194 * np.cos(t), -100) for t in u])))
    wires, clips = [], []
    for t in np.radians((0, 120, 240)):
        q = lambda r, w, z: (r * np.sin(t) + w * np.cos(t), r * np.cos(t) - w * np.sin(t), z)     # noqa: E731,B023
        if L == 0:
            wires += [rod([q(38, w * 0.8, -66), q(190, w, -100)], 2.8, 4) for w in (-10, 0, 10)]
            clips.append(c.bead([q(118, -16, -82), q(118, 16, -82)], ((-4, -4), (4, -4), (4, 4), (-4, 4)), (0, 0, -1)))
        else:
            wires.append(rod([q(30, 0, -66), q(190, 0, -100)], 7, 6))
    part('SWHEEL__spokes', 'Chrome', *wires, *clips, last=2)
    hub = [(0, 84), (40, 84), (47, 86), (52, 74), (48, 46), (26, 20), (0, 20)] if L == 0 else [(0, 86), (44, 86), (52, 74), (40, 30), (0, 20)]
    part('SWHEEL__hub', 'Chrome', turned(hub, mid, (0, 0, -1), exactly=(18, 12, 8, 6)[L]), last=2)
    if L == 0:
        part('SWHEEL__dial', 'Ivory', turned([(0, 80), (40, 80), (40, 86), (28, 90), (0, 91)], mid, (0, 0, -1), 28))
