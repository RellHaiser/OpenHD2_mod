"""The list of parts of the Moto Guzzi Trialce (tools/trialce_source.py has the measures and explains the axes; the helpers are citroen_source.py's)."""
import numpy as np

both = (1, -1)
# Small and thin parts that build_trialce.py lays out itself: Sculta's own layout of them would take long and waste room
PLAIN = set('telo__bolts Loft08__bolts Loft09__bolts Loft01__bolts Box09__bolts Box09__fins Mesh01__springs COIL__coil Torus01__buttons'.split())


def parts(c, L, let, part):
    box, rod, sheet, f, pt, pts, seg = c.box, c.rod, c.sheet, c.f, c.pt, c.pts, c.seg
    FRONT, REAR, fork, around, lin, SIDE, PANEL, CHEEK, STERN = c.FRONT, c.REAR, c.fork, c.around, c.lin, c.SIDE, c.PANEL, c.CHEEK, c.STERN
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731
    X_, Y_, Z_ = a((1.0, 0, 0)), a((0, 1.0, 0)), a((0, 0, 1.0))

    def turned(P, *q, **k):
        """citroen_source's, with the profile closed: over the axis where it begins or ends there, else as a ring."""
        P = [tuple(p) for p in P]
        if P[0][0] and P[-1][0]:
            P = P + P[:1]
        elif P[0][0]:
            P = [(0, P[0][1])] + P
        elif P[-1][0]:
            P = P + [(0, P[-1][1])]
        return c.turned(P, *q, **k)

    def span(x0, x1, *rest):
        return box(*sorted((x0, x1)), *rest)

    def bend(P, n, bent=60):
        """A line through the points P (k x 3), smoothed, n points of it at the near level."""
        n = max(lod(n, round(n * 0.7), round(n * 0.45), min(round(n * 0.3), 7)), 3)
        return c.even(c.spline(a(P, float), 80), n, bent)

    def tube(P, r, n=8, k=0):
        """A bent tube through P; k points of it (0: straight pieces between P)."""
        return rod(bend(P, k) if k else P, r, n)

    def band(P, wide, thick, up, closed=False):
        """A flat strip lying across `up`."""
        return 'sweep(rect2d(%s,%s),%s,%sup=(%.3f,%.3f,%.3f))' % (f(wide), f(thick), pts(P), 'closed=true,' if closed else '', up[2], -up[0], up[1])

    def loop(P, r, n):
        return 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (f(r), seg(n), pts(P))

    def circle(at, r, u, v, n):
        n = lod(n, max(round(n * 0.6), 8), 8, 6)
        return [a(at) + r * (np.cos(t) * a(u) + np.sin(t) * a(v)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]

    def ball(at, r, n=10):
        return 'sphere(%s,segs=%d,rings=%d) | move%s' % (f(r), seg(n), lod(7, 4, 3, 3), pt(at))

    def bolt(at, to, r=7, h=5):
        return turned([(0, h), (r, h), (r, -2)], at, to, 6, exactly=6)

    def rivet(at, to, r=6, h=4):
        return turned([(0, h), (r * 0.7, h * 0.8), (r, -1)], at, to, 6, exactly=6)

    def closed(rows, t=1):
        return 'sheet([%s],t=%s,closed=true)' % (','.join(pts(r) for r in rows), f(t))

    def blob(S, along, around_, axis='z'):
        """A round body through the sections S: (place on the axis, middle x, half width, top, bottom, squareness)."""
        S = a(S, float)
        n, m = lod(along, max(round(along * 0.6), 4), max(round(along * 0.4), 4), max(round(along * 0.28), 4)), lod(around_, round(around_ * 0.65), max(round(around_ * 0.4), 6), max(round(around_ * 0.29), 6))
        s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(S[:, [0, 2, 3]], axis=0), axis=1) + 1e-6)))
        u = np.linspace(0, s[-1], n)
        q = [c.smooth(u, s, S[:, i]) if S[0, i] != S[-1, i] or np.ptp(S[:, i]) > 0 else np.full(n, S[0, i]) for i in range(6)]
        rows = []
        for z, x, w, hi, lo, e in zip(*q):
            t = np.linspace(0, 2 * np.pi, m, endpoint=False) + np.pi / m
            ct, st = np.cos(t), np.sin(t)
            y = (hi + lo) / 2 + (hi - lo) / 2 * np.sign(st) * np.abs(st) ** (2 / e)
            xs = x + w * np.sign(ct) * np.abs(ct) ** (2 / e)
            rows.append([(p, r, z) if axis == 'z' else (z, r, p) for p, r in zip(xs, y)])
        return closed(rows)

    def slab(o, S):
        """A solid whose outline o (z, y; closed) is the same all along x but for its size: S (x, factor)."""
        o = a(o, float)
        m = (o.max(0) + o.min(0)) / 2
        return closed([[(x, *(m + (q - m) * g)[::-1]) for q in o] for x, g in [(S[0][0], 0.05)] + list(S) + [(S[-1][0], 0.05)]])

    def arch(axle, r, profile, way, n):
        """A mudguard: `profile` (across, out) carried around the wheel over the angles `way`."""
        n = lod(n, round(n * 0.6), round(n * 0.4), max(round(n * 0.3), 4))
        P = profile if L < 2 else profile[::2]
        return [[around(axle, r + h, t, x) for x, h in P] for t in np.linspace(*way, n)]

    # ================= wheels, about their own middle: outside at -x (tread blocks and spokes come from build_bmw.py)
    tyre = [(214, -38), (216, -47), (232, -53), (262, -59), (292, -58), (312, -52), (321, -40), (323, -20), (323, 0)]
    tyre = tyre if L == 0 else [(r + (13 if r > 311 else 5), x) for r, x in ([(214, -44), (246, -58), (292, -58), (318, -40), (323, 0)] if L == 1 else [(214, -44), (292, -58), (321, -30)])]
    tyre = tyre + [(r, -x) for r, x in tyre[::-1] if x or L > 1]
    tyre = [q for i, q in enumerate(tyre) if q not in tyre[:i]]
    n = lod(44, 28, 18, 12)
    part('WHEEL__tyre', 'Rubber', turned(tyre + [(210, 38), (210, -38)], (0, 0, 0), X_, n, exactly=n))
    rim = [(219, -43), (216, -47), (212, -43), (209, -34), (197, -24), (195, -12), (195, 12), (197, 24), (209, 34), (212, 43), (216, 47), (219, 43)] if L == 0 else [(217, -46), (208, -36), (195, -18), (195, 18), (208, 36), (217, 46)]
    part('WHEEL__rim', 'Paint', turned(rim + [(221, 30), (221, -30)], (0, 0, 0), X_, n, exactly=n))
    # the hub: a cap and five nuts on its flange outside, the brake's drum towards the vehicle
    part('WHEEL__hub', 'Paint', turned([(0, -78), (16, -77), (24, -72), (27, -56), (54, -54), (57, -50), (57, -41), (47, -38), (34, -34), (30, -8), (60, -4), (60, 8)] if L < 2 else [(0, -78), (24, -72), (30, -56), (56, -52), (56, -40), (30, -30), (60, 0), (60, 8)], (0, 0, 0), X_, 20))
    part('WHEEL__drum', 'Paint', turned([(40, 2), (88, 4), (106, 9), (109, 14), (109, 26), (104, 27), (104, 33), (109, 34), (109, 48), (98, 54), (40, 54)] if L == 0 else
                                        [(40, 2), (98, 6), (108, 16), (108, 46), (96, 54), (40, 54)], (0, 0, 0), X_, 26))
    part('WHEEL__nuts', 'Steel', *[turned([(0, -66), (4, -66), (5, -62), (9, -61), (9, -52), (0, -52)], (0, 42 * np.sin(t), 42 * np.cos(t)), X_, 6, exactly=6) for t in np.linspace(0.3, 2 * np.pi + 0.3, 5, endpoint=False)], last=1)

    # ================= the tank (Line01) with its rubber pads and, behind them, the perforated covers of the two tool boxes in its flanks; its cap (Rectangle15)
    S = a(c.TANK, float)

    def flank(z):
        """Half the tank's width at z."""
        return float(c.smooth([z], S[:, 0], S[:, 2])[0])
    part('Line01__tank', 'Paint', blob(c.TANK, 22, 28))

    def on_tank(o, out, s):
        """An outline (z, y) lying on the tank's side, `out` off it. The flank is taken from the sections as the game's own superellipse."""
        q = []
        for z, y in o:
            w, hi, lo, e = (float(c.smooth([z], S[:, 0], S[:, i])[0]) for i in (2, 3, 4, 5))
            v = min(abs(y - (hi + lo) / 2) / ((hi - lo) / 2), 0.97)
            q.append((s * (w * (1 - v ** e) ** (1 / e) + out), y, z))
        return q
    pad = c.rounded([(262, 730), (300, 786), (452, 842), (488, 836), (494, 790), (440, 720), (330, 694), (274, 696)], [22, 30, 20, 20, 40, 60, 60, 20], lod(3, 2, 2, 1))
    for s in both:
        k = 'LxR'[s + 1]
        mid = pad.mean(0)
        rows = [[*on_tank(mid + (pad - mid) * g, h, s)] for g, h in lod(((1.0, -3), (1.0, 5), (0.95, 8), (0.5, 9), (0.04, 10)), ((1.0, -3), (0.98, 7), (0.04, 10)), ((1.0, -2), (0.9, 8), (0.05, 9)), ((1.0, -2), (0.05, 9)))]
        part('Line01__pad' + k, 'Rubber', closed(rows), last=2)
    part('Line01__taps', 'Steel', *[turned([(8, 0), (8, 20), (12, 22), (12, 46), (0, 48)], (s * 52, 664, 330), (0, -1, 0), 8) for s in both], tube([(52, 620, 330), (70, 590, 320), (104, 556, 300), (106, 536, 280)], 4, 5, 7), last=0)
    part('Line01__gate', 'Steel', rod([(142, 628, 450), (162, 700, 462), (166, 820, 472)], 6, 6), rod([(120, 470, 300), (142, 628, 450)], 5, 5), last=1)
    part('Line01__knob', 'Black', ball((166, 832, 473), 15), last=2)
    part('Rectangle15__cap', 'Chrome', turned([(0, 24), (26, 23), (38, 19), (43, 12), (43, 3), (48, 0), (48, -10)], (0, 906, 560), (0, 1, -0.06), 20))
    part('Rectangle15__oilcap', 'Chrome', turned([(0, 16), (20, 15), (27, 9), (27, 0), (31, -8)], (0, 868, 380), (0, 0.98, -0.3), 14), last=1)

    # ================= the frame (Loft04): steering head, two tubes down, one back under the tank, two girders under the floor; the footboards
    r = 15
    part('Loft04__head', 'Paint', turned([(0, 560), (33, 560), (35, 592), (28, 598), (28, 752), (35, 758), (34, 792), (0, 792)], fork(0, 0, c.AXIS), c.UP, 16))
    part('Loft04__down', 'Paint', *[tube([(s * 18, 838, 756), (s * 40, 740, 722), (s * 62, 520, 668), (s * 70, 300, 625), (s * 74, 240, 590), (s * 78, 222, 530)], r, lod(10, 8, 6, 5), 14) for s in both])
    part('Loft04__low', 'Paint', *[rod([(s * 78, 222, 530), (s * 80, 222, 60), (s * 96, 258, -120), (s * 110, 262, -300)], r, lod(10, 8, 6, 5)) for s in both])
    part('Loft04__top', 'Paint', tube([(0, 900, 728), (0, 850, 640), (0, 706, 300), (0, 660, 140), (0, 612, -60), (0, 590, -150)], 20, lod(10, 8, 6, 5), 14))
    part('Loft04__gusset', 'Paint', c.cutter([(700, 850), (640, 830), (600, 760), (676, 700)], -6, 6), last=1)
    part('Loft04__post', 'Paint', *[c.cutter([(-40, 636), (-96, 640), (-170, 560), (-190, 262), (-120, 250), (-70, 470)], *sorted((s * 62, s * 70))) for s in both], rod([(-70, 600, -96), (70, 600, -96)], 14, 8), rod([(-70, 470, -120), (70, 470, -120)], 12, 8), last=2)
    part('Loft04__girders', 'Paint', *[span(s * 90, s * 128, 232, 288, -850, -270) for s in both], *[box(-128, 128, 236, 284, z - 20, z + 20) for z in (-420, -830)])
    part('Loft04__board', 'Paint', *[c.cutter_top([(s * 96, 316), (s * 296, 316), (s * 296, 556), (s * 236, 610), (s * 150, 636), (s * 96, 640)][::s], 318, 325) for s in both], *[rod([(s * 72, 226, z), (s * 150, 232, z), (s * 262, 314, z)], 9, 6) for s in both for z in (360, 500)])
    part('Loft04__ribs', 'Black', *[span(s * 118, s * (284 if z < 545 else 234), 325, 332, z - 7, z + 7) for s in both for z in np.linspace(346, 590, 8)], last=1)
    part('Loft04__boardedge', 'Paint', *[span(s * 296, s * 302, 304, 338, 312, 556) for s in both], last=1)
    part('Loft04__brake', 'Steel', rod([(88, 262, 300), (138, 300, 330), (150, 352, 440), (152, 364, 500)], 8, 7), box(130, 176, 362, 372, 480, 536), last=1)
    part('Loft04__kick', 'Steel', rod([(-118, 420, 20), (-160, 424, 20), (-172, 510, -34), (-176, 566, -66)], 10, 8), rod([(-170, 562, -64), (-238, 568, -66)], 12, 8), last=1)
    part('Loft04__horn', 'Black', turned([(0, -44), (36, -42), (46, -30), (50, -6), (56, 0), (54, 10), (40, 14), (0, 6)], (-102, 560, 650), (-0.35, 0, 1), 16), last=1)
    part('Loft04__battery', 'Black', box(-176, -84, 340, 540, -230, -120) + (' | bevel(all,6)' if L == 0 else ''), last=2)
    part('Loft04__batterystrap', 'Paint', band([(-178, 338, -175), (-178, 543, -175), (-82, 543, -175)], 24, 4, (-0.7, 0.7, 0)), last=0)

    # ================= the engine (Box09): one cylinder lying ahead, its crankcase with the gearbox, the big flywheel outside on the left
    o = c.rounded([(330, 300), (330, 560), (240, 606), (60, 600), (-50, 560), (-96, 470), (-80, 330), (20, 268), (220, 262)], [30, 46, 60, 80, 60, 50, 60, 60, 60], lod(4, 2, 1, 1))
    part('Box09__case', 'Engine', slab(o, [(-92, 0.93), (-84, 0.985), (-70, 1.0), (-6, 1.0), (-5, 1.02), (5, 1.02), (6, 1.0), (72, 1.0), (86, 0.985), (94, 0.93)] if L == 0 else [(-90, 0.94), (-76, 1.0), (78, 1.0), (92, 0.94)]))
    fins = [(0, 322), (66, 322)] + [q for i in range(lod(9, 5, 0, 0)) for q in ((66, 336 + i * lod(14, 25, 0, 0)), (96, 337.5 + i * lod(14, 25, 0, 0)), (96, 342 + i * lod(14, 25, 0, 0)), (66, 344 + i * lod(14, 25, 0, 0)))] + [(66, 466), (0, 466)]
    fins = fins if L < 2 else [(0, 322), (92, 322), (92, 466), (0, 466)]
    part('Box09__cylinder', 'Engine', turned(fins, (0, 450, 0), Z_, 20))
    o = c.rounded([(-88, -104), (88, -104), (88, 104), (-88, 104)], 34, lod(2, 2, 1, 1))
    rows = lod([(462, 0.80)] + [q for i in range(6) for q in ((470 + i * 15, 0.84), (472 + i * 15, 1.0), (477 + i * 15, 1.0), (479 + i * 15, 0.84))] + [(562, 0.82), (574, 0.62)], [(462, 0.8), (474, 1.0), (548, 1.0), (572, 0.66)], [(462, 0.8), (474, 1.0), (560, 0.9)], [(462, 1.0), (560, 0.95)])
    part('Box09__head', 'Engine', closed([[(x * g, 456 + y * g, z) for x, y in o] for z, g in rows]))
    part('Box09__plug', 'Black', turned([(9, -10), (9, 14), (13, 16), (13, 40), (0, 44)], (-84, 520, 520), (-1, 0.35, 0), 8), tube([(-122, 534, 520), (-140, 560, 470), (-110, 610, 330), (-60, 616, 240)], 5, 5, 7), last=1)
    # the flywheel in its guard: a broad ring open behind, the wheel's bright face with its nut
    fy, fz = 428.0, 178.0
    part('Box09__guard', 'Paint', turned([(108, 132), (150, 132), (164, 124), (168, 112), (168, 30), (160, 26), (160, 110), (148, 120), (108, 120)] if L < 2 else [(108, 132), (160, 128), (168, 112), (168, 30), (108, 30)], (0, fy, fz), -X_, 30))
    part('Box09__flywheel', 'Steel', turned([(0, 126), (16, 126), (18, 118), (30, 116), (34, 104), (92, 100), (104, 112), (146, 112), (150, 104), (150, 62), (0, 62)] if L < 2 else [(0, 120), (30, 114), (104, 110), (146, 110), (150, 62), (0, 62)], (0, fy, fz), -X_, 30))
    part('Box09__brace', 'Paint', band([(-134, fy + 6, fz + 150), (-138, fy + 4, fz + 60), (-138, fy - 2, fz - 120), (-132, fy - 20, fz - 210)], 32, 6, (-1, 0, 0)).replace('rect2d(32,6)', 'rect2d(6,32)'), turned([(0, 148), (18, 147), (22, 140), (22, 130)], (0, fy, fz), -X_, 12), last=1)
    # ahead of it the dynamo with its ribbed cover, and the magneto behind
    hub = a((-96, 568, 356))
    part('Box09__dynamo', 'Black', turned([(0, -30), (56, -28), (60, -20), (60, 26), (52, 34), (0, 34)], hub, -X_, 18), last=2)
    part('Box09__dynamocover', 'Engine', turned([(0, 62), (20, 60), (50, 50), (60, 38), (62, 30)], hub, -X_, 20), last=2)
    part('Box09__fins', 'Engine', *[rod([hub + a((-62, 12 * np.cos(t), 12 * np.sin(t))), hub + a((-56, 44 * np.cos(t), 44 * np.sin(t))), hub + a((-40, 61 * np.cos(t), 61 * np.sin(t)))], 2.6, 4) for t in np.linspace(0, 2 * np.pi, 18, endpoint=False)], last=0)
    part('Box09__magneto', 'Black', turned([(0, 0), (40, 2), (44, 10), (44, 96), (34, 106), (0, 108)], (-20, 628, 40), X_, 14), turned([(0, 22), (36, 20), (40, 8), (40, 0)], (-20, 628, 40), -X_, 14), last=1)
    # on the right the gears' cover, the carburettor with its trumpet, the oil pump and its pipes
    o = c.rounded([(300, 330), (306, 520), (236, 578), (130, 520), (60, 420), (110, 320), (200, 296)], [30, 50, 50, 70, 60, 50, 50], lod(4, 2, 1, 1))
    part('Box09__cover', 'Engine', slab(o, [(88, 1.0), (104, 1.0), (110, 0.96), (112, 0.90)] if L < 2 else [(88, 1.0), (110, 0.96)]), turned([(0, 126), (30, 124), (38, 116), (40, 106)], (0, 420, 180), X_, 16), last=2)
    i = np.linspace(0, len(o), 10, endpoint=False).astype(int)
    m = a([190, 430])
    part('Box09__bolts', 'Steel', *[bolt((109, *(m + (o[k_] - m) * 0.90)[::-1]), X_, 7, 6) for k_ in i], *[bolt((np.cos(t) * 84, 450 + np.sin(t) * 84, 326), Z_, 8, 8) for t in np.linspace(0.78, 7.06, 4, endpoint=False)], last=0)
    part('Box09__carb', 'Engine', rod([(70, 560, 480), (96, 584, 452), (104, 588, 400)], 20, 10), turned([(24, -44), (30, -42), (30, 20), (22, 26), (22, 62), (12, 68), (12, 84), (0, 86)], (110, 590, 388), Y_, 14), turned([(0, 0), (30, 2), (30, 50), (22, 54), (0, 56)], (146, 556, 400), Y_, 12),
         turned([(18, 0), (20, 30), (32, 46), (34, 48), (28, 48), (0, 20)], (112, 592, 366), (0, 0.1, -1), 14), last=2)
    part('Box09__pipes', 'Steel', tube([(112, 330, 250), (128, 292, 262), (128, 300, 380), (96, 400, 480), (70, 440, 500)], 6, 5, 9), tube([(100, 430, 90), (126, 470, 70), (122, 600, 110), (100, 660, 180)], 5, 5, 8), tube([(112, 386, 280), (134, 380, 330), (130, 520, 470), (84, 540, 510)], 5, 5, 8), last=0)
    part('Box09__filler', 'Engine', turned([(20, -8), (20, 18), (27, 20), (27, 32), (0, 36)], (62, 596, 120), (0.3, 1, 0), 10), last=1)
    # ---- gearbox and chain case under the floor
    part('Mesh02__gearbox', 'Engine', blob([(-20, 0, 60, 520, 330, 2.6), (-60, 0, 96, 560, 300, 3.0), (-140, 0, 100, 552, 292, 3.2), (-220, 0, 92, 480, 296, 3.0), (-256, 0, 50, 420, 320, 2.4)], 9, 16), last=2)
    part('Mesh02__hanglever', 'Paint', rod([(104, 500, -60), (138, 504, -60), (150, 600, -150)], 9, 7), last=1)
    part('Cylinder13__chaincase', 'Chassis', box(-34, 34, 282, 298, -880, -220), last=2)

    # ================= exhaust (Loft10): from the head down and under the engine, the silencer behind the axle on the left
    part('Loft10__pipe', 'Rust', tube([(-30, 380, 530), (-44, 330, 540), (-60, 262, 520), (-96, 222, 450), (-118, 214, 340), (-130, 212, 0), (-160, 212, -500), (-250, 212, -820), (-300, 226, -960), (-300, 250, -1040)], 21, 10, 19), last=2)
    part('Loft10__silencer', 'Rust', turned([(20, 0), (26, 2), (50, 28), (54, 52), (54, 330), (46, 362), (24, 390), (19, 396), (19, 430), (15, 430), (15, 400), (0, 398)], (-300, 252, -1032), (0, 0.06, -1), 16))
    part('Loft10__straps', 'Steel', *[loop(circle((-300, 252 + 0.06 * q, -1032 - q), 56, X_, Y_, 14), 5, 4) for q in (80, 300)], *[rod([(-300, 306, -1032 - q), (-300, 420, -1032 - q)], 7, 6) for q in (80, 300)], last=1)

    # ================= the leg shields (Loft01), each one sheet bent back at its outer edge, with a riveted stiffener
    for s in both:
        k = 'LxR'[s + 1]
        P = c.even(a(c.SHIELD, float), lod(13, 8, 5, 4), 160)
        ys = lod((914, 880, 760, 640, 520, 420, 330, 272, 236), (914, 880, 640, 420, 272, 240), (914, 560, 330, 240), (914, 420, 240))

        def at(x, d, y):
            """The place on the shield: its upper outer corner is round, its foot bends back under the board."""
            u = (x - 72) / (320 - 72)
            top = 914 - 54 * max(u - 0.62, 0) ** 2 / 0.1444
            foot = 60 * max(1 - (y - 232) / 70, 0) ** 2
            return (s * x, 232 + (y - 232) * (top - 232) / 682, c.shield(y) + d - foot)
        part('Loft01__shield' + k, 'Paint', sheet([[at(x, d, y) for x, d in P] for y in ys], 5))
        part('Loft01__edge' + k, 'Paint', rod([at(x, d, 914) for x, d in P] + [at(*P[-1], y) for y in ys[2:]], 6, 6), last=1)
        part('Loft01__strip' + k, 'Paint', sheet([[a(at(x, d, y)) + a((0, 0, 5)) for x, d in P[:-1]] for y in (640, 656)], 5), last=1)
        part('Loft01__bolts' + ('' if s > 0 else 'L'), 'Steel', *[rivet(a(at(x, d, y)) + a((0, 0, h)), (s * -0.25, 0, 1), 6, 4) for x, d in P[1:-3:2] for y, h in ((648, 8),)], *[rivet(a(at(*P[2], y)) + a((0, 0, 3)), (0, 0, 1), 6, 4) for y in (300, 420, 530, 770, 860)], last=0)
        part('Loft01__stays' + k, 'Paint', rod([(s * 22, 790, 738), (s * 110, 800, c.shield(800) - 8)], 9, 6), rod([(s * 72, 420, 648), (s * 130, 430, c.shield(430) - 14)], 9, 6), last=1)

    # ================= saddle (Mesh01): a shell shaped like a pear, its rim turned down, on two coil springs
    def saddle(front, long_, y, wide):
        P = c.even(c.spline(a([(0, 0), (16, 0.012), (34, 0.05), (48, 0.13), (62, 0.26), (88, 0.42), (122, 0.58), (144, 0.72), (150, 0.84), (134, 0.95), (90, 0.99), (0, 1.0)], float), 60), lod(17, 11, 8, 6), 0.0)
        P = a([(x * wide / 150, front - u * long_) for x, u in P] + [(-x * wide / 150, front - u * long_) for x, u in P[-2:0:-1]])
        mid = a((0, front - long_ * 0.66))
        rows = []
        for g, h in lod(((0.015, -9), (0.40, -9), (0.72, -5), (0.90, 1), (0.975, 0), (1.0, -9), (1.0, -52), (0.975, -64)), ((0.03, -9), (0.6, -7), (0.92, 1), (1.0, -8), (0.985, -64)), ((0.03, -8), (0.92, 0), (0.99, -64)), ((0.03, -8), (0.92, 0), (0.99, -64))):
            row = []
            for x, z in P:
                u = np.clip((front - z) / long_, 0, 1)
                d = a((x, z)) - mid
                rise = 14 * (1 - u) ** 3 + 22 * np.clip((u - 0.45) / 0.55, 0, 1) ** 1.6 - 6
                row.append((x * g, y + h + rise * min(g * 1.1, 1), mid[1] + d[1] * g))
            rows.append(row)
        return closed(rows, 5), [r_ for r_ in rows[-2]]
    top, long_ = c.SEAT[2] + 182, 388.0
    e, rim = saddle(top, long_, c.SEAT[1] + 22, 158)
    part('Mesh01__saddle', 'Seat', e)
    rim = a(rim)
    part('Mesh01__rivets', 'Chrome', *[turned([(0, 3), (5, 2), (6, -1)], rim[k_] + a((0, 20, 0)), (np.sign(rim[k_][0]) * 0.9, 0, -0.4), 4, exactly=4) for k_, p in enumerate(rim) if p[2] < top - long_ * 0.3], last=0)
    part('Mesh01__pan', 'Steel', sheet([[(x, c.SEAT[1] - 8, z) for x in (-150 * g, 0, 150 * g)] for z, g in ((top - 70, 0.26), (top - 170, 0.44), (top - 270, 0.80), (top - long_ * 0.95, 0.72))], 4), last=1)

    def coil(at, r, h, turns, wire, n_=0):
        n_ = n_ or lod(8, 6, 5, 4)
        return rod([a(at) + a((r * np.cos(t), h * t / (2 * np.pi * turns), r * np.sin(t))) for t in np.linspace(0, 2 * np.pi * turns, turns * n_ + 1)], wire, 5)
    part('Mesh01__springs', 'Steel', *[coil((s * 84, 604, -166), 27, 112, 5, 6) for s in both], last=1)
    part('Mesh01__posts', 'Steel', *[turned([(28, 0), (30, 110), (24, 111)], (s * 84, 604, -166), Y_, 8) for s in both], first=2, last=2)
    part('Mesh01__mount', 'Steel', rod([(-108, 600, -166), (108, 600, -166)], 11, 7), rod([(0, 722, 124), (0, 706, 110)], 12, 7), last=1)

    # ================= the body (telo): the board behind the rider, the well for the passengers' feet, the seat's box with its high back and the chest behind it
    W, T, B_ = 512.0, 900.0, -290.0
    lip = 4.0
    # the board: upright, then slanting back under the saddle; a flange along its top, a stiffener across, short returns at the sides
    way = [(T, 0), (360, 0), (290, -8), (222, -60)]
    part('telo__board', 'Paint', sheet([[(x, y, PANEL + d) for x in (-W, 0, W)] for y, d in way], lip))
    part('telo__boardback', 'Inside', sheet([[(x, y, PANEL - 5 + d) for x in (W - 2, 0, 2 - W)] for y, d in way], 2), last=2)
    part('telo__boardtop', 'Paint', box(-W - 2, W + 2, T - 2, T + 6, PANEL - 46, PANEL + 8), box(-W - 2, W + 2, T - 28, T + 2, PANEL + 2, PANEL + 8), last=2)
    part('telo__boardstrips', 'Paint', *[box(-W, W, y - 15, y + 15, PANEL + 1, PANEL + 6) for y in (560, 440)], last=1)
    part('telo__boardsides', 'Paint', *[span(s * (W - 4), s * (W + 1), 300, T, PANEL - 46, PANEL + 3) for s in both], last=2)
    part('telo__boardmiddle', 'Paint', box(-70, 70, 452, T - 30, PANEL + 2, PANEL + 7), last=1)
    # the well: floor, side steps
    part('telo__floor', 'Chassis', box(-W + 4, W - 4, 288, 300, -640, PANEL - 20))
    part('telo__slats', 'Inside', *[box(x - 26, x + 26, 300, 308, -612, PANEL - 62) for x in np.linspace(-440, 440, 11)], last=0)
    part('telo__step', 'Paint', *[c.cutter([(PANEL - 2, 540), (CHEEK + 2, 540), (CHEEK + 2, 226), (-327, 222), (PANEL - 2, 300)], *sorted((s * (W - 6), s * (W - 1)))) for s in both])
    part('telo__stepedge', 'Paint', *[span(s * (W - 26), s * (W + 2), 536, 544, CHEEK, PANEL) for s in both], last=1)
    # the sides with their arms, the chest's walls
    o = c.rounded([(z, y) for z, y in c.WALL[0]], c.WALL[1], lod(6, 4, 2, 1))
    part('telo__wall', 'Paint', *[c.cutter(o, *sorted((s * (SIDE - 2), s * (SIDE + 4)))) for s in both])
    part('telo__wallback', 'Inside', *[c.cutter([(z, max(y, 500)) for z, y in o], *sorted((s * (SIDE - 5), s * (SIDE - 2)))) for s in both], last=2)
    top_ = [(z, y) for z, y in o if y > 860 and z > STERN + 20]
    part('telo__walledge', 'Paint', *[rod([(s * (SIDE + 1), 226, CHEEK), (s * (SIDE + 1), 700, CHEEK)] + [(s * (SIDE + 1), y, z) for z, y in top_] + [(s * (SIDE + 1), 1128, STERN + 10)], 7, 6) for s in both], last=1)
    part('telo__front', 'Paint', box(-SIDE, SIDE, 296, 600, -604, -598))
    part('telo__deck', 'Inside', box(-SIDE + 3, SIDE - 3, 596, 606, -1084, -600), last=2)
    part('telo__back', 'Paint', sheet([[(x, y, z) for x in (-SIDE + 2, SIDE - 2)] for y, z in ((600, -1086), (1126, -1142))], 5), last=2)
    part('telo__lid', 'Paint', box(-SIDE - 2, SIDE + 2, 1124, 1132, STERN - 6, -1126) + (' | bevel(all,2)' if L == 0 else ''))
    part('telo__stern', 'Paint', box(-SIDE, SIDE, 462, 1126, STERN - 4, STERN + 2))
    part('telo__under', 'Chassis', box(-SIDE, SIDE, 464, 471, STERN, -1100), last=2)
    part('telo__sternframe', 'Paint', *[box(-SIDE, SIDE, y - 14, y + 14, STERN - 10, STERN - 4) for y in (480, 1106)], *[span(s * (SIDE - 28), s * SIDE, 466, 1120, STERN - 10, STERN - 4) for s in both], last=1)
    part('telo__hinges', 'Steel', *[x for s in both for x in (rod([(s * 300 - 46, 1131, STERN + 20), (s * 300 + 46, 1131, STERN + 20)], 7, 7), span(s * 300 - 40, s * 300 + 40, 1131, 1135, STERN + 20, STERN + 90))],
         *[x for s in both for x in (box(s * 250 - 15, s * 250 + 15, 1040, 1124, STERN - 14, STERN - 8), rod([(s * 250 - 15, 1050, STERN - 18), (s * 250 + 15, 1050, STERN - 18)], 6, 6))], last=1)
    # two clips for rifles on the chest, with their wing nuts
    for s in both:
        x = s * 262
        part('telo__clip' + 'LxR'[s + 1], 'Paint', c.cutter([(-1210, 1130), (-1210, 1168), (-1182, 1178), (-1174, 1160), (-1160, 1154), (-1146, 1160), (-1138, 1178), (-1124, 1168), (-1124, 1130)], x - 20, x + 20), last=2)
        part('telo__wing' + 'LxR'[s + 1], 'Steel', rod([(x, 1160, -1122), (x, 1200, -1124)], 5, 6), rod([(x - 24, 1212, -1124), (x - 8, 1194, -1124), (x + 8, 1194, -1124), (x + 24, 1212, -1124)], 5, 5), last=0)
    # lamp and number plate behind
    part('telo__plate', 'Plate', box(-SIDE + 46, -SIDE + 296, 560, 700, STERN - 14, STERN - 9))
    part('telo__tail', 'Black', turned([(30, 0), (30, 26), (26, 30), (0, 30)], (-SIDE + 60, 760, STERN - 6), (0, 0, -1), 14), last=2)
    part('telo__taillens', 'Red', turned([(25, 28), (24, 34), (14, 40), (0, 42)], (-SIDE + 60, 760, STERN - 6), (0, 0, -1), 14), last=2)
    part('telo__grips', 'Paint', *[tube([(s * (SIDE + 2), 980, -1140), (s * (SIDE + 32), 980, -1150), (s * (SIDE + 34), 980, -1200), (s * (SIDE + 34), 980, -1320), (s * (SIDE + 32), 980, -1370), (s * (SIDE + 2), 980, -1380)], 9, 7, 11) for s in both], last=1)
    b = [rivet((x, y, PANEL + 7), Z_, 6, 4) for y in (560, 440) for x in np.linspace(-480, 480, 11)] + [rivet((x, 888, PANEL + 8), Z_, 6, 4) for x in np.linspace(-480, 480, 9)]
    b += [rivet((s * 482, y, PANEL + 3), Z_, 6, 4) for s in both for y in (640, 740, 830)] + [rivet((s * 58, y, PANEL + 7), Z_, 6, 4) for s in both for y in (500, 620, 740, 850)]
    b += [rivet((s * (SIDE + 4), y, z), (s, 0, 0), 6, 4) for s in both for z, y in ((-1100, 1090), (-1200, 1100), (-1310, 1100), (-1420, 1090), (-1425, 960), (-1425, 820), (-1425, 680), (-1425, 540), (-1092, 1000))]
    b += [rivet((s * (W - 1), y, z), (s, 0, 0), 6, 4) for s in both for z, y in ((-290, 510), (-400, 510), (-520, 510), (-520, 380), (-520, 260), (-370, 250), (-290, 380))]
    b += [rivet((s * 486, y, STERN - 10), -Z_, 6, 4) for s in both for y in (560, 680, 800, 920, 1040)] + [rivet((x, y, STERN - 10), -Z_, 6, 4) for x in np.linspace(-380, 380, 7) for y in (480, 1106)]
    part('telo__bolts', 'Paint', *b, last=0)

    # ---- cushion and back (Torus01)
    def pad_(o, u0, u1, n, crown=0.0, soft=26.0):
        """A cushion: the closed outline o (z, y) from x = u0 to u1, its ends rounded, its middle fuller."""
        if L > 1:
            return ['side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in o), f(-u1), f(-u0))]
        o = a(o, float)
        m_ = o.mean(0)
        rows, long_ = [], u1 - u0
        ends_ = lod(((0, 1.0), (3, 0.62), (11, 0.26), (26, 0)), ((0, 0.8), (14, 0.12)), (), ())
        at_ = [(e_, d_) for e_, d_ in ends_] + [(x_, 0) for x_ in np.linspace(44, long_ - 44, n)] + [(long_ - e_, d_) for e_, d_ in ends_[::-1]]
        for e_, d_ in at_:
            u = 2 * e_ / long_ - 1
            g = o - m_
            l_ = np.linalg.norm(g, axis=1)[:, None]
            q_ = m_ + g * (1 - np.minimum(d_ * soft / l_, 0.9))
            q_[:, 1] += crown * (1 - u * u) * (o[:, 1] > m_[1])
            rows.append([(u0 + e_, y, z) for z, y in q_])
        mids = [m_ + (a([(z, y) for _, y, z in r_]) - m_) * 0.03 for r_ in (rows[0], rows[-1])]
        return [closed([[(u0, y, z) for z, y in mids[0]]] + rows + [[(u1, y, z) for z, y in mids[1]]])]
    hi = c.BENCH[1] - 22
    o = [(-590, 608), (-586, hi - 26), (-598, hi - 6), (-625, hi + 2), (-760, hi), (-900, hi - 4), (-1060, hi - 4), (-1078, hi - 30), (-1076, 608), (-820, 604)]
    part('Torus01__cushion', 'Seat', *pad_(o if L < 2 else [(-588, 608), (-598, hi), (-1070, hi - 4), (-1076, 608)], -SIDE + 8, SIDE - 8, lod(9, 5, 2, 2), 8))
    o = [(-1038, 690), (-1030, 720), (-1058, 900), (-1080, 1070), (-1096, 1104), (-1116, 1116), (-1136, 1112), (-1140, 1080), (-1100, 720), (-1090, 690)]
    part('Torus01__back', 'Seat', *pad_(o if L < 2 else [(-1038, 690), (-1084, 1090), (-1114, 1116), (-1138, 1100), (-1090, 690)], -SIDE + 12, SIDE - 12, lod(9, 5, 2, 2), 0, 22))
    o = [(-610, 876), (-600, 890), (-622, 902), (-880, 912), (-950, 918), (-962, 904), (-900, 888)] if L < 2 else [(-608, 876), (-606, 900), (-950, 916), (-950, 890)]
    part('Torus01__arms', 'Seat', *[c.cutter(o, *sorted((s * (SIDE - 36), s * (SIDE + 9)))) for s in both], last=2)

    # ================= the rear mudguards (Loft08 left, Loft09 right): open at the side, a flat apron ahead of the wheel
    for s, k in ((-1, 'Loft08'), (1, 'Loft09')):
        G = c.even(c.spline(a(c.GUARD, float), 90), lod(26, 16, 9, 6), 90)
        d = np.gradient(G, axis=0)
        out = np.stack((d[:, 1], -d[:, 0]), 1) / np.linalg.norm(d, axis=1)[:, None]       # away from the wheel
        out *= np.sign((out * (G - a((0, 400)))).sum())
        prof = [(SIDE + 5, 14), (SIDE + 6, 0), (SIDE + 30, 0), (592, 3), (668, 1), (686, -5), (692, -14), (692, -34)] if L < 2 else [(SIDE + 5, 0), (668, 1), (692, -30)]
        part(k + '__wing', 'Paint', sheet([[(s * x, y + h * oy, REAR[2] + z + h * oz) for x, h in prof] for (z, y), (oz, oy) in zip(G, out)], 4))
        part(k + '__bead', 'Paint', rod([(s * 692, y - 34 * oy, REAR[2] + z - 34 * oz) for (z, y), (oz, oy) in zip(G, out)], 6, 6), last=1)
        i = [int(q) for q in np.linspace(1, len(G) - 2, 11)]
        part(k + '__bolts', 'Paint', *[rivet((s * (SIDE + 18), G[j][1] + out[j][1] * 3, REAR[2] + G[j][0] + out[j][0] * 3), (0, out[j][1], out[j][0]), 6, 4) for j in i], *[rivet((s * 655, G[j][1] + out[j][1] * 5, REAR[2] + G[j][0] + out[j][0] * 5), (0, out[j][1], out[j][0]), 6, 4) for j in i[::5]], last=0)
        part(k + '__stays', 'Paint', rod([(s * SIDE, 560, -1330), (s * 668, 640, -1342)], 9, 6), rod([(s * SIDE, 800, -900), (s * 668, 866, -900)], 9, 6), last=1)

    # ================= the rear axle (Box06) on two leaf springs, with brake plates and the differential's housing
    part('Box06__axle', 'Chassis', turned([(0, -520), (34, -520), (34, -130), (60, -110), (104, -60), (112, 0), (104, 60), (60, 110), (34, 130), (34, 520), (0, 520)] if L < 2 else [(0, -520), (34, -520), (40, -130), (108, -40), (108, 40), (40, 130), (34, 520), (0, 520)], (0, REAR[1], REAR[2]), X_, 18))
    part('Box06__plates', 'Chassis', *[turned([(0, 0), (92, 2), (100, 8), (100, 14), (60, 20), (40, 46), (0, 46)], (s * 556, REAR[1], REAR[2]), (-s, 0, 0), 22) for s in both], last=2)
    part('Box06__springs', 'Chassis', *[band([(s * 400, 404 + i_ * 0 - 9 * i_ + 26 * (1 - (q / h_) ** 2) * -1 + 26, REAR[2] + q) for q in np.linspace(-h_, h_, lod(7, 5, 3, 3))], 48, 8, Y_) for s in both for i_, h_ in lod(tuple(enumerate((400, 330, 255, 180, 110))), ((0, 400), (1, 300), (2, 180)), ((0, 400),), ((0, 400),))], last=2)
    part('Box06__clamps', 'Steel', *[box(s * 400 - 32, s * 400 + 32, 326, 416, REAR[2] - 38, REAR[2] + 38) for s in both], last=1)
    part('Box06__shackles', 'Chassis', *[x for s in both for z in (REAR[2] - 400, REAR[2] + 400) for x in (span(s * 400 - 30, s * 400 - 22, 384, 466, z - 18, z + 18), span(s * 400 + 22, s * 400 + 30, 384, 466, z - 18, z + 18), rod([(s * 400 - 34, 402, z), (s * 400 + 34, 402, z)], 10, 8))], last=1)
    part('Box06__bearers', 'Chassis', *[box(-SIDE + 4, SIDE - 4, 440, 468, z - 22, z + 22) for z in (REAR[2] - 400, REAR[2] + 400)], *[span(s * 380, s * 420, 440, 467, -1400, -560) for s in both], last=2)

    # ================= the fork: what turns with the handlebar (SWHEEL), the lamp (Svetlo00)
    for t, k in ((596, 'low'), (764, 'high')):
        e = [(-70, 30), (70, 30), (84, 10), (78, -12), (40, -24), (36, -104), (0, -116), (-36, -104), (-40, -24), (-78, -12), (-84, 10)]
        part('SWHEEL__yoke' + k, 'Paint', 'extrude2d([%s],-10,10) | rot(0,%s,0) | move%s' % (','.join('(%s,%s)' % (f(h), f(-x)) for x, h in e[::-1]), f(-25), pt(fork(t + 18))), last=2)
    stem = lambda t: fork(t, 0, c.AXIS)                                     # noqa: E731
    part('SWHEEL__lampbolts', 'Steel', *[bolt((s * 103, y, z), (s, 0, 0), 9, 8) for s in both for y, z in ((968, 932), (936, 928))], last=0)
    part('SWHEEL__stem', 'Paint', turned([(20, 568), (20, 836), (34, 838), (36, 862), (30, 874), (0, 878)], stem(0), c.UP, 14))
    part('SWHEEL__damper', 'Black', turned([(0, 876), (8, 876), (8, 890), (28, 894), (32, 902), (28, 910), (0, 914)], stem(0), c.UP, 14), last=0)
    part('SWHEEL__springcups', 'Steel', *[turned([(0, c.SPRING[1] - 4), (26, c.SPRING[1] - 2), (26, c.SPRING[1] + 8), (0, c.SPRING[1] + 10)], fork(0, s * c.SPRING[2], c.SPRING[3]), c.UP, 12) for s in both], last=1)
    lens = a((0, 950, 992))
    part('SWHEEL__lampstays', 'Paint', *[band([fork(774, s * 76, 10), (s * 84, 1000, 860), (s * 100, 966, 936)], 20, 6, (s, 0, 0)) for s in both], *[band([fork(610, s * 76, 10), (s * 92, 904, 880), (s * 100, 938, 932)], 20, 6, (s, 0, 0)) for s in both], last=2)
    G1, G2 = a((318, 1120, 560)), a((420, 1097, 482))                       # a grip's ends: the rider's hand is between them
    bar = lambda s: [(0, 1096, 664), (s * 46, 1096, 664), (s * 90, 1110, 672), (s * 150, 1138, 664), (s * 220, 1140, 624), (s * 290, 1126, 580), (s * 350, 1113, 536), (s * 418, 1098, 484)]      # noqa: E731
    P = [p for p in bar(-1)[::-1]] + bar(1)[1:]
    part('SWHEEL__bar', 'Paint', tube(P, 13, lod(12, 8, 6, 5), 34))
    part('SWHEEL__clamps', 'Steel', *[x for s in both for x in (box(s * 34 - 13, s * 34 + 13, 1064, 1116, 646, 684), bolt((s * 34, 1115, 655), Y_, 6, 8), bolt((s * 34, 1115, 675), Y_, 6, 8))], last=1)
    for s in both:
        k = 'LxR'[s + 1]
        g0, g1 = G1 * (s, 1, 1), G2 * (s, 1, 1)
        long_ = np.linalg.norm(g1 - g0)
        way_ = (g1 - g0) / long_
        part('SWHEEL__grip' + k, 'Grip', turned([(14, 0), (22, 1), (22, 9), (18, 11), (17.5, long_ * 0.5), (19, long_ - 4), (15, long_ + 2), (0, long_ + 3)], g0, way_, 12))
        part('SWHEEL__collar' + k, 'Steel', turned([(14, -44), (20, -42), (20, -8), (24, -7), (24, 0), (14, 1)], g0, way_, 10), last=1)
        q0 = g0 - way_ * 28
        part('SWHEEL__lever' + k, 'Steel', rod([q0 + a((0, 0, 8)), q0 + a((0, -6, 44)), g0 + a((0, -12, 66)), g0 + way_ * 60 + a((0, -16, 64)), g1 + a((0, -10, 62)), g1 + way_ * 20 + a((0, -4, 62))], 6.5, 6), last=1)
        part('SWHEEL__cable' + k, 'Black', tube([q0 + a((0, 0, 38)), (s * 230, 1160, 690), (s * 120, 1140, 760), (s * 74, 1040, 790), (s * 66, 900, 800)], 5, 5, 11),
             *([tube([q0 + a((0, 4, 30)), (s * 190, 1150, 640), (s * 90, 1070, 620), (s * 60, 940, 600)], 5, 5, 9)] if s > 0 else []), last=1)
    R = [(-176, 0), (-170, 26), (-150, 54), (-116, 76), (-70, 92), (-30, 100), (0, 103)]
    part('Svetlo00__case', 'Black', turned([(0, -176)] + [(r_, z) for z, r_ in (R[1:] if L < 2 else R[2::2])], lens, (0, 0, 1), 26))
    part('Svetlo00__ring', 'Chrome', turned([(101, -12), (109, -10), (111, 4), (105, 14), (94, 15), (94, 4)], lens, Z_, 26), last=2)
    part('Svetlo00__lens', 'Lens', turned([(0, 26), (36, 23), (66, 15), (95, 4)] if L < 3 else [(0, 22), (105, 0)], lens, Z_, 26))
    part('Svetlo00__switch', 'Black', turned([(16, -8), (16, 8), (10, 12), (0, 12)], lens + a((0, 92, -76)), (0, 1, -0.2), 10), last=0)

    # ================= what goes up and down with the front wheel: the girders (Tlumic), axle and brake plate (Box04), mudguard (Cylinder07); the springs stretch in between
    girder = lambda P, s: [fork(t, s * x, h) for t, x, h in P]              # noqa: E731
    part('Tlumic__blades', 'Paint', *[x for s in both for x in (tube(girder([(6, 94, 8), (200, 92, 20), (400, 87, 30), (600, 72, 30), (772, 62, 22)], s), 10, lod(8, 7, 6, 5), 9),
                                                            tube(girder([(6, 94, -8), (160, 92, -34), (360, 88, -48), (560, 76, -46), (700, 66, -14), (772, 62, 14)], s), 10, lod(8, 7, 6, 5), 11))])
    part('Tlumic__bridges', 'Paint', rod(girder([(770, -66, 20), (770, 66, 20)], 1), 13, 8), rod(girder([(596, -78, 30), (596, 78, 30)], 1), 13, 8), rod(girder([(430, -88, 30), (430, 88, 30)], 1), 9, 7), last=2)
    part('Tlumic__ends', 'Paint', *[turned([(0, -9), (26, -9), (28, -6), (28, 6), (26, 9), (0, 9)], fork(0, s * 98, 0), X_, 14) for s in both], last=1)
    part('Tlumic__cups', 'Steel', *[turned([(0, c.SPRING[0] - 12), (26, c.SPRING[0] - 10), (26, c.SPRING[0]), (0, c.SPRING[0] + 2)], fork(0, s * c.SPRING[2], c.SPRING[3]), c.UP, 12) for s in both], last=1)
    part('Tlumic__star', 'Steel', turned([(0, 26), (12, 25), (14, 16), (34, 14), (34, 6), (14, 4), (12, 0)], fork(596, -86, 30), -X_, 8), last=1)
    n_ = lod(6, 5, 4, 1)
    long_ = c.SPRING[1] - c.SPRING[0]
    part('COIL__coil', 'Steel', rod([(20 * np.cos(t), 20 * np.sin(t), long_ * t / (2 * np.pi * n_)) for t in np.linspace(0, 2 * np.pi * n_, n_ * lod(10, 7, 5, 4) + 1)], 5.5, 5) if L < 3 else turned([(0, 0), (21, 0), (21, long_), (0, long_)], (0, 0, 0), Z_, 6))
    part('Box04__axle', 'Steel', turned([(0, -128), (9, -128), (9, -118), (18, -118), (18, -106), (11, -104), (11, 104), (18, 106), (18, 118), (9, 118), (9, 128), (0, 128)], FRONT, X_, 8), last=2)
    part('Box04__plate', 'Paint', turned([(0, 57), (102, 57), (106, 61), (102, 66), (56, 70), (44, 80), (0, 84)], FRONT, X_, 24), last=2)
    part('Box04__arm', 'Steel', rod([FRONT + a((66, 62, 20)), FRONT + a((84, 62, 20)), FRONT + a((84, 100, 64))], 8, 6), rod([FRONT + a((84, 98, 62)), fork(300, 82, 44), fork(560, 64, 60)], 4.5, 5), box(70, 82, 320, 340, 980, 1060), last=0)
    guard = lambda w, d: [(-w, -d), (-w + 1, -d * 0.55), (-w * 0.90, -d * 0.20), (-w * 0.62, -4), (-w * 0.3, 3), (0, 5), (w * 0.3, 3), (w * 0.62, -4), (w * 0.90, -d * 0.20), (w - 1, -d * 0.55), (w, -d)]      # noqa: E731
    way = (40, 192)
    G = arch(FRONT, 378, guard(70, 40), way, 26)
    part('Cylinder07__wing', 'Paint', sheet(G, 4))
    part('Cylinder07__bead', 'Paint', *[rod([g[i] for g in G], 4.5, 5) for i in (0, -1)], last=0)
    part('Cylinder07__stays', 'Paint', *[x for s in both for x in (band([fork(0, s * 104, 0), around(FRONT, 230, 50, s * 96), around(FRONT, 348, 50, s * 74)], 20, 5, (s, 0, 0)), band([fork(0, s * 104, 0), around(FRONT, 230, 186, s * 94), around(FRONT, 350, 186, s * 74)], 20, 5, (s, 0, 0)))], last=2)
    n_ = lod(11, 8, 5, 4)
    part('Cylinder07__plate', 'Plate', sheet([[around(FRONT, r_, t) for r_ in (386, 482)] for t in np.linspace(54, 92, n_)], 4))
    part('Cylinder07__platerim', 'Paint', loop([around(FRONT, 387, t) for t in np.linspace(54, 92, 9)] + [around(FRONT, 483, t) for t in np.linspace(92, 54, 9)], 4, 5), last=0)
