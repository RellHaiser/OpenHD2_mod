"""The list of parts of the M3 half-track (tools/halftrack_source.py has the measures and explains the axes and the walls; the helpers are citroen_source.py's).

At most 50,000 vertices for the nearest level, tracks and all (docs/Vehicle_Pipeline.md). There are eight road wheels: a vertex in one counts eight times.
Bolts lie nearly flush in this armour, with slotted heads: halftrack_paint.py paints them, with a relief of their own.
"""
import numpy as np

both = (1, -1)
# Small and thin pieces that build_halftrack.py lays out itself: Sculta's own layout of them would take long and waste room
PLAIN = set('nuts hinges hooks clips teeth catches fit studs louvres ribs webs tilthooks bars pins seatlegs hoops vanes spokes brackets guard rungs lacing'.split())


def parts(c, L, part):
    box, rod, strip, turned, sheet, f, pt, pts, seg, hull, wall, on = c.box, c.rod, c.strip, c.turned, c.sheet, c.f, c.pt, c.pts, c.seg, c.hull_of, c.wall, c.on_wall
    cutter, cutter_end, leaning, lean_at = c.cutter, c.cutter_end, c.leaning, c.lean_at
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731
    up, right, ahead = (0, 1, 0), (1, 0, 0), (0, 0, 1)
    TOP, BELT, FLOOR, REAR, T = c.TOP, c.BELT, c.FLOOR, c.REAR, c.T

    def span(s, x0, x1, *rest):
        """A box on the side s."""
        return box(*sorted((s * x0, s * x1)), *rest)

    def loop(P, r, n):
        return 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (f(r), seg(n), pts(P))

    def ring(at, r, thick, n=16, to=right, k=6):
        """A ring of round wire about `to`."""
        t = np.asarray(to, float)
        u = np.cross(t, up if abs(t[1]) < 0.9 else ahead)
        u /= np.linalg.norm(u)
        w = np.cross(t, u)
        return loop([a(at) + r * (np.cos(q) * u + np.sin(q) * w) for q in np.linspace(0, 2 * np.pi, seg(n), endpoint=False)], thick, k)

    def bolt(at, to, r=9, h=7):
        return turned([(0, h), (r, h * 0.85), (r, -2)], at, to, 6, exactly=6)

    def nut(at, r, h):
        """A nut on a wheel, looking to +x: the wheels are there up to eight times, so these are as plain as can be."""
        x, y, z = at
        return hull([(x - 1, y + r * np.cos(q), z + r * np.sin(q)) for q in np.pi / 2 * np.arange(4)] + [(x + h, y + 0.8 * r * np.cos(q), z + 0.8 * r * np.sin(q)) for q in np.pi / 2 * np.arange(4)])

    def grab(p, q, out, r=7, h=36):
        """A handle of round steel from p to q, standing out along `out`."""
        p, q, out = a(p, float), a(q, float), a(out, float)
        d = (q - p) / np.linalg.norm(q - p) * min(16, h)
        return rod([p - out * 2, p + out * (h - 12), p + d + out * h, q - d + out * h, q + out * (h - 12), q - out * 2], r, lod(5, 5, 4, 3))

    def band(P, wide, thick, up_, closed=False):
        """A flat strip lying across `up_`."""
        return 'sweep(rect2d(%s,%s),%s,%sup=(%.3f,%.3f,%.3f))' % (f(wide), f(thick), pts(P), 'closed=true,' if closed else '', up_[2], -up_[0], up_[1])

    def tape(P, wide, thick, along):
        """A strap, its width along `along`."""
        return 'sweep(rect2d(%s,%s),%s,up=(%.3f,%.3f,%.3f))' % (f(thick), f(wide), pts(P), along[2], -along[0], along[1])

    def beam(p, q, wide, high):
        return strip([a(p, float), a(q, float)], high, wide)

    def ball(at, r, n=10):
        return 'sphere(%s,segs=%d,rings=%d) | move%s' % (f(r), seg(n), lod(7, 4, 3, 3), pt(at))

    def pad(at, u, v, n, hu, hv, t, puff=10, soft=34, sag=0.0):
        """A cushion: its underside's middle, the ways along it and out of it, its half sizes, how thick, how much it swells."""
        at, u, v, n = a(at, float), a(u, float), a(v, float), a(n, float)
        q = np.linspace(0, 2 * np.pi, lod(16, 12, 8, 4), endpoint=False) + (np.pi / 16 if L == 0 else 0) + (np.pi / 4 if L == 3 else 0)

        def lap(less, h):
            p = lod(5.0, 5.0, 4.0, 99.0)
            cq, sq = np.cos(q), np.sin(q)
            k = 1 / np.maximum((np.abs(cq) ** p + np.abs(sq) ** p) ** (1 / p), 1e-6)
            return [at + u * (hu - less) * k_ * c_ + v * (hv - less) * k_ * s_ + n * h for k_, c_, s_ in zip(k, cq, sq)]
        rings = [(8, 0), (0, t * 0.3), (0, t * 0.72), (soft * 0.5, t + 1), (0, 0), (min(hu, hv) * 0.50, t + puff - sag)]
        return c.tube([lap(*r) for r in (rings[:4] + rings[5:] if L == 0 else [rings[1], rings[3], rings[5]] if L < 3 else [rings[1], rings[3]])])

    # ================= the armour: one plate for each wall
    for s, k in ((1, 'R'), (-1, 'L')):
        part('telo__room' + k, 'Paint', wall('room', s, [(-180, TOP), (-180, 470), (-187, 700), (-400, BELT), (REAR, BELT), (REAR, TOP)]))
        part('telo__cab' + k, 'Paint', wall('cab', s, [(-180, 480), (-180, TOP), (-119, TOP), (-119, 919), (480, 919), (480, 1430), (570, 1430), (588, 1388), (615, 1365), (615, 480)]))
        z0, z1, y0, y1 = c.DOOR                          # what the door closes against
        part('telo__jamb' + k, 'Paint', wall('cab', s, [(z0 - 24, y0 - 24), (z1 + 24, y0 - 24), (z1 + 24, y1 - 9), (z0 - 24, y1 - 9)], 5, -T - 1, [[(z0 + 15, y0 + 12), (z1 - 15, y0 + 12), (z1 - 15, y1 - 14), (z0 + 15, y1 - 14)]]), last=1)
        part('telo__hood' + k, 'Paint', wall('hood', s, [(615, 480), (850, 480), (960, 500), (1090, 590), (1165, 640), (2440, 640), (2215, 1165), (615, 1365)]))
        # the plates that close the room towards the track
        E = [(-187, 474), (-194, 700), (-404, BELT - 5), (-2856, BELT - 5), (-3056, 436)]
        part('telo__house' + k, 'Paint', sheet([[(s * x, y, z) for x in lod((c.TUB, 860, 1090), (c.TUB, 1090), (c.TUB, 1090), (c.TUB, 1090))] for z, y in E], 8))
        part('telo__rail' + k, 'Paint', beam((s * 884, TOP - 18, 400), (s * 1076, TOP - 18, -178), 30, 34))
        # the angles along the walls' tops, inside
        part('telo__rim' + k, 'Paint', span(s, 1048, 1086, TOP - 10, TOP - 1, REAR + 12, -182), last=2)
    part('telo__bonnet', 'Paint', c.BONNET.solid(T))
    part('telo__belly', 'Paint', box(-c.TUB, c.TUB, 780, 788, -3062, c.ROOM), *[span(s, c.TUB - 9, c.TUB, 780, BELT + 6, -3062, c.ROOM) for s in both])
    part('telo__rear', 'Paint', *[span(s, c.DOORWAY[0], 1097, BELT, TOP, REAR, REAR + T) for s in both], box(-c.DOORWAY[0], c.DOORWAY[0], BELT, c.DOORWAY[1], REAR, REAR + T))
    part('telo__rearrim', 'Paint', *[span(s, c.DOORWAY[0], 1048, TOP - 10, TOP - 1, REAR + 12, REAR + 48) for s in both], *[span(s, c.DOORWAY[0] - 26, c.DOORWAY[0] + 34, c.DOORWAY[1] - 20, TOP - 2, REAR + 11.5, REAR + 21) for s in both], box(26 - c.DOORWAY[0], c.DOORWAY[0] - 26, c.DOORWAY[1] - 20, c.DOORWAY[1] + 16, REAR + 11.5, REAR + 21), last=1)
    part('telo__rearbeam', 'Paint', box(-c.TUB, c.TUB, 800, BELT - 2, REAR + 2, REAR + 12), box(-c.TUB, c.TUB, 796, 806, REAR + 2, REAR + 74), last=3)

    # ---- the bonnet's two leaves with their hinges; the ventilator in front of the windscreen
    H = lambda x, z, h=0.0: c.BONNET.at(x=x, z=z, h=h)                        # noqa: E731
    edge = lambda q, z: q * c.hood_x(z)                                      # noqa: E731
    n = c.BONNET.n
    part('telo__leaves', 'Paint', *[c.BONNET.cut([(s * edge(q, z), None, z) for q, z in ((0.335, 872), (0.985, 872), (0.985, 2192), (0.335, 2192))], 6, 4) for s in both], last=2)
    part('telo__hinges', 'Paint', *[q for s in both for z in (1030, 1530, 2050) for q in (
        rod([H(s * edge(0.330, z - 46), z - 46, 9), H(s * edge(0.330, z + 46), z + 46, 9)], 8, 6),
        c.BONNET.cut([(s * edge(0.330, z + e) + d, None, z + e) for d in (-46, 46) for e in (-34, 34)], 5, 8.5))], last=1)
    # ---- on the bonnet's sides: two catches and a handle each, the steam trap
    B = []
    for s in both:
        W = lambda z, y, h=0.0: on('hood', s, y, z=z, h=h)                   # noqa: B023, E731
        o = c.out_of('hood', s)
        for z in (1010, 1530):
            y = c.hood_y(z) - 330 + (z - 1010) * 0.10
            B += [turned([(0, 34), (16, 30), (9, 18), (9, -2)], W(z, y), o, 7), hull([W(z + d, y + e, h) for d, e in ((-9, 0), (9, 0), (6, -92), (-6, -92)) for h in (26, 36)]),
                  hull([W(z + d, y + e, h) for d in (-22, 22) for e in (-30, 30) for h in (0, 6)])]
        z = 1270
        B += [grab(W(z - 70, c.hood_y(z) - 300), W(z + 70, c.hood_y(z) - 316), o, 7, 38)]
    part('telo__catches', 'Paint', *B, last=0)

    # ================= the nose: a leaning frame, the louvres on it, the radiator behind
    foot, top_ = c.NOSE[1], c.NOSE[0]
    long = float(np.hypot(top_[0] - foot[0], top_[1] - foot[1]))
    N = lambda x, v, h=0.0: lean_at(foot, top_, x, v, h)                     # noqa: E731
    nn = N(0, 0, 1) - N(0, 0, 0)
    part('telo__nose', 'Paint', leaning([(-500, 0), (500, 0), (550, long), (-550, long)], foot, top_, -T, 0, [[(-404, 66), (404, 66), (404, 496), (-404, 496)]]))
    part('telo__radiator', 'Black', leaning([(-440, 40), (440, 40), (440, 520), (-440, 520)], foot, top_, -84, -72))
    if L < 3:
        part('telo__shroud', 'Black', *[leaning(P, foot, top_, -80, -T + 1) for P in ([(-420, 48), (-404, 48), (-404, 514), (-420, 514)], [(404, 48), (420, 48), (420, 514), (404, 514)], [(-404, 496), (404, 496), (404, 510), (-404, 510)], [(-404, 52), (404, 52), (404, 66), (-404, 66)])], last=1)
    V0 = (500, 392, 284, 176)
    slat = lambda v: hull([N(x, v_, h) for x, v_, h in ((-438, v, 1), (438, v, 1), (438, v - 14, 1), (-438, v - 14, 1), (-438, v, 9), (438, v, 9))]                 # noqa: E731
                          + [N(x, v - 88, h) for x in (-416, 416) for h in (42, 50)])
    part('Box09__slats', 'Paint', *[slat(v) for v in V0])
    part('Box09__ears', 'Paint', *[hull([N(s * x, v_, h) for x in (408, 414) for v_, h in ((v - 4, 0), (v - 84, 0), (v - 86, 42))]) for s in both for v in V0], last=1)

    # ================= the windscreen: the frame, the armour raised above it on its two props
    foot, top_, half = c.SCREEN
    high = float(np.hypot(top_[0] - foot[0], top_[1] - foot[1]))
    hole = lambda s, g=0: [(s * x, v) for x, v in ((26 + g, 54 + g), (836 - g, 54 + g), (828 - g, high - 40 - g), (26 + g, high - 40 - g))][::s]      # noqa: E731
    part('telo__screen', 'Paint', leaning([(-902, 0), (902, 0), (half, high), (-half, high)], foot, top_, -20, 16, [hole(1), hole(-1)]))
    if L < 2:                                             # the rubber in which the panes are held; the crews took them out
        part('telo__sash', 'Black', *[leaning(hole(s, -3), foot, top_, -8, 2, [hole(s, 12)]) for s in both])
    part('telo__sill', 'Paint', box(-900, 900, 1352, 1390, 566, 606), last=2)
    part('telo__header', 'Paint', box(-904, 904, 1838, TOP, 388, 436))
    part('telo__screenfit', 'Paint', *[q for s in both for x in (s * 420,) for q in (box(x - 60, x + 60, 1826, 1838, 368, 392), rod([(x - 46, 1822, 372), (x + 46, 1822, 372)], 8, 6))], last=0)
    A0, A1 = a((0, 1862.0, 440.0)), a((0, 1822.0, 900.0))
    d = (A1 - A0) / np.linalg.norm(A1 - A0)
    na = a((0, d[2], -d[1]))
    AW = lambda x, u, h=0.0: A0 + d * u + na * h + (x, 0, 0)                 # noqa: E731
    wide = float(np.linalg.norm(A1 - A0))
    slots = [(s * 400 - 130, s * 400 + 130) for s in both]
    if L < 2:                                             # two slots to look through once it is down
        X = [-880, slots[1][0], slots[1][1], slots[0][0], slots[0][1], 880]
        armour = [hull([AW(x, u, h) for x in (-880, 880) for u in q for h in (-6, 6)]) for q in ((0, 176), (212, wide))] + [
            hull([AW(x, u, h) for x in X[i:i + 2] for u in (174, 214) for h in (-6, 6)]) for i in (0, 2, 4)]
    else:
        armour = [hull([AW(x, u, h) for x in (-880, 880) for u in (0, wide) for h in (-6, 6)])]
    part('Mesh04__plate', 'Paint', *armour)
    part('Mesh04__covers', 'Paint', *[hull([AW(x, u, h) for x in (x0 - 34, x1 + 34) for u in (222, 300) for h in (5, 14)]) for x0, x1 in slots], *[
        hull([AW(x, u, h) for x in (x0 - 60, x1 + 60) for u in (e, e + 12) for h in (5, 19)]) for x0, x1 in slots for e in (212, 300)], last=1)
    part('Mesh04__hinges', 'Paint', *[q for x in (-660, -220, 220, 660) for q in (rod([AW(x - 50, -6, 8), AW(x + 50, -6, 8)], 9, 6), hull([AW(x + e, u, h) for e in (-44, 44) for u in (-4, 74) for h in (5, 11)]))], last=1)
    part('Mesh04__fit', 'Paint', *[grab(AW(x - 60, 268, 14), AW(x + 60, 268, 14), na, 5, 22) for x in (-400, 400)], last=0)
    for name, x in (('Prism01', -810), ('Prism02', 810)):
        base = a((x, c.hood_y(867), 867.0))
        part(name + '__prop', 'Paint', rod([base + (0, 2, 0), (x, 1818, 868)], 9, 6))
        part(name + '__feet', 'Paint', turned([(26, -2), (26, 8), (14, 14), (12, 34), (0, 34)], base, n, 9), turned([(0, -8), (16, -8), (16, 16), (0, 16)], (x - 0.0, 1806, 868), up, 8), last=1)

    # ================= the cab's doors. The right one's upper leaf is up, the left one's hangs down outside
    z0, z1, y0, y1 = c.DOOR
    slot = lambda y: [(70, y), (230, y), (230, y + 32), (70, y + 32)]        # noqa: E731
    for name, flap, s in (('DOOR01', 'Mesh05', 1), ('Mesh06', 'meshik', -1)):
        W = lambda z, y, h=0.0: on('cab', s, y, z=z, h=h)                    # noqa: B023, E731
        o = c.out_of('cab', s)
        al = W(100, 0) - W(0, 0)
        al = al / np.linalg.norm(al)
        g = lod(3, 3, -2, -2)
        P = [(z0 + g, y0 + g), (z1 - g, y0 + g), (z1 - g, y1 - 3), (z0 + g, y1 - 3)]
        part(name + '__leaf', 'Paint', wall('cab', s, P, 11, 4))
        part(name + '__stiff', 'Paint', *[wall('cab', s, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 12, -6) for u0, u1, v0, v1 in ((z0 + 20, z1 - 20, y0 + 16, y0 + 52), (z0 + 20, z1 - 20, y1 - 46, y1 - 10), (z0 + 20, z0 + 56, y0 + 52, y1 - 46), (z1 - 56, z1 - 20, y0 + 52, y1 - 46))], last=1)
        part(name + '__hinges', 'Paint', *[q for y in (y0 + 90, y1 - 90) for q in (rod([W(z1, y - 46, 9), W(z1, y + 46, 9)], 9, 6), wall('cab', s, [(z1 - 62, y - 38), (z1 + 58, y - 38), (z1 + 58, y + 38), (z1 - 62, y + 38)], 5, 9))], last=1)
        part(name + '__catches', 'Paint', turned([(0, 12), (22, 10), (24, 3), (24, 0)], W(z0 + 90, 1110, 4), o, 10), rod([W(z0 + 90, 1110, 14), W(z0 + 90, 1110, 34), W(z0 + 100, 1106, 40), W(z0 + 208, 1092, 42)], 8, 6),
             rod([W(z0 + 90, 1110, -8), W(z0 + 90, 1110, -34), W(z0 + 180, 1130, -38)], 8, 6), wall('cab', s, [(z0 + 24, 1085), (z0 + 130, 1085), (z0 + 130, 1135), (z0 + 24, 1135)], 14, -12), last=0)
        ends = lambda z: (z0 + 3, z1 - 3 - z)                                # noqa: B023, E731
        if s > 0:
            part(flap + '__leaf', 'Paint', wall('cab', s, [(z0 + 3, y1 + 4), (z1 - 3, y1 + 4), (318, 1840), (z0 + 3, 1840)], 10, 4, [slot(1630)] if L < 2 else ()))
            part(flap + '__slide', 'Paint', wall('cab', s, [(52, 1668), (248, 1668), (248, 1720), (52, 1720)], 7, 11), *[wall('cab', s, [(40, v), (260, v), (260, v + 9), (40, v + 9)], 12, 16) for v in (1616, 1722)], last=1)
            part(flap + '__hinges', 'Paint', *[rod([W(z - 60, y1 + 1, 9), W(z + 60, y1 + 1, 9)], 9, 6) for z in (30, 330)], last=1)
            part(flap + '__fit', 'Paint', rod([W(z0 + 60, 1500, -7), W(z0 + 60, 1500, -30), W(z0 + 60, 1590, -30), W(z0 + 60, 1590, -7)], 7, 6), last=0)
        else:
            y = 2 * y1
            part(flap + '__leaf', 'Paint', wall('cab', s, [(z0 + 3, y1 - 8), (z1 - 3, y1 - 8), (318, y - 1840), (z0 + 3, y - 1840)], 10, 26, [slot(y - 1662)] if L < 2 else ()))
            part(flap + '__slide', 'Paint', wall('cab', s, [(52, y - 1720), (248, y - 1720), (248, y - 1668), (52, y - 1668)], 7, 15), last=0)
            part(flap + '__hinges', 'Paint', *[q for z in (30, 330) for q in (rod([W(z - 60, y1 - 2, 16), W(z + 60, y1 - 2, 16)], 10, 6), wall('cab', s, [(z - 46, y1 - 70), (z + 46, y1 - 70), (z + 46, y1 - 4), (z - 46, y1 - 4)], 5, 31))], last=1)
            part(flap + '__fit', 'Paint', rod([W(z0 + 60, y - 1500, 26), W(z0 + 60, y - 1500, 48), W(z0 + 60, y - 1590, 48), W(z0 + 60, y - 1590, 26)], 7, 6), last=0)

    # ================= the cab inside: floor, firewall, dash, tunnel, levers, pedals
    plan = [(-c.TUB, c.ROOM), (c.TUB, c.ROOM), (c.TUB, -190), (1084, -190), (1084, -180), (c.side_x(615) - 14, 615), (c.side_x(850) - 14, 850), (-c.side_x(850) + 14, 850), (-c.side_x(615) + 14, 615), (-1084, -180), (-1084, -190), (-c.TUB, -190)]
    part('telo__cabfloor', 'Floor', c.cs.cutter_top(plan, c.CAB_FLOOR - 10, c.CAB_FLOOR))
    part('telo__riser', 'Inside', box(-c.TUB, c.TUB, c.CAB_FLOOR - 10, FLOOR, c.ROOM - 8, c.ROOM))
    x = c.side_x(850) - 14
    part('telo__firewall', 'Inside', box(-x, x, 486, 1322, 848, 856))
    part('telo__bulkhead', 'Chassis', box(-x, x, 486, 1322, 858, 864), last=2)
    part('telo__toeboard', 'Floor', *[sheet([[(x0, 702, 640), (x1, 702, 640)], [(x0, 880, 846), (x1, 880, 846)]], 6) for x0, x1 in ((-x, -232), (84, x))], last=1)
    x = c.side_x(c.DASH_Z) - 16
    part('telo__dash', 'Inside', *[box(-x, x, 1200, 1384, c.DASH_Z - 6, c.DASH_Z + 2), box(-x, x, 1376, 1386, c.DASH_Z - 6, 604), box(-x, x, 1190, 1200, c.DASH_Z - 6, c.DASH_Z + 60)][:lod(3, 3, 3, 2)])
    D = c.DASH_Z - 6
    part('telo__dials', 'Dial', *[turned([(0, 7), (r - 3, 7), (r - 3, 0)], (x, y, D), (0, 0, -1), 16) for x, y, r in c.DIALS], last=1)
    part('telo__bezels', 'Steel', *[turned([(r - 6, 6), (r - 1, 12), (r + 4, -1), (r - 6, 6)], (x, y, D), (0, 0, -1), 14) for x, y, r in c.DIALS], last=0)
    part('telo__knobs', 'Black', *[turned([(0, 34), (12, 30), (8, 20), (5, -1)], (x, y, D), (0, 0, -1), 6) for x, y in ((-690, 1226), (-640, 1226), (-470, 1222), (-360, 1222), (-230, 1330), (-230, 1280), (-230, 1230))], last=0)
    part('telo__data', 'Plate', box(-120, 60, 1222, 1330, D - 4, D), box(-868, -826, 1240, 1350, D - 4, D), last=0)
    part('telo__box', 'Inside', box(240, 700, 1226, 1360, D - 8, D), last=1)
    part('telo__boxfit', 'Steel', turned([(0, 14), (14, 13), (16, 0)], (470, 1330, D - 8), (0, 0, -1), 9), rod([(270, 1224, D - 9), (670, 1224, D - 9)], 5, 5), last=0)
    part('Rectangle16__tunnel', 'Inside', cutter([(-300, 699), (-300, 886), (-160, 900), (470, 872), (620, 900), (846, 1010), (846, 699)], -230, 80) + (' | bevel(all,14)' if L == 0 else ''), last=2)
    part('Rectangle16__boot', 'Black', turned([(74, -6), (68, 10), (44, 24), (26, 40), (22, 56), (0, 56)], (-134, 876, 440), (0, 0.98, -0.2), 12), last=0)
    part('Loft50__lever', 'Steel', rod([(-170, 870, 470), (-170, 940, 420), (-170, 1030, 300)], 9, 6), ball((-170, 1040, 288), 22, 9), last=1)
    part('Loft51__lever', 'Steel', rod([(-97, 868, 470), (-97, 990, 440), (-97, 1090, 378)], 9, 6), ball((-97, 1102, 370), 22, 9), last=1)
    part('telo__levers', 'Steel', *[q for x in (-10, 40) for q in (rod([(x, 866, 500), (x, 950, 490), (x, 1010, 450)], 7, 5), ball((x, 1016, 444), 14, 8))], rod([(-236, 720, 120), (-236, 880, 160), (-236, 1000, 260)], 9, 5), rod([(-236, 990, 250), (-236, 1040, 292)], 14, 6), last=0)
    part('telo__pedals', 'Black', *[q for x, w in ((-660, 44), (-420, 44), (-318, 26)) for q in (hull([(x + e, y, z) for e in (-w, w) for y, z in ((820, 740), (878, 772), (812, 748), (870, 780))]), rod([(x, 846, 762), (x, 800, 850)], 9, 5))], last=0)
    way = a((0, -0.415, 0.910))
    W0 = a((-486.0, 1285, 333))
    part('telo__column', 'Black', rod([W0 + way * 30, W0 + way * 566], 24, 9), last=1)
    part('telo__bracket', 'Inside', box(-530, -442, 1150, 1204, 530, 580), last=0)

    # ---- the three seats in front: a box, a cushion, a back
    for name, x, w in (('Rectangle26', -489, 218), ('Rectangle23', 212, 200), ('Rectangle24', 640, 206)):
        part(name + '__box', 'Inside', box(x - w + 14, x + w - 14, c.CAB_FLOOR, 846, -196, 196), last=2)
        part(name + '__tray', 'Inside', box(x - w, x + w, 838, 868, -214, 214), last=1)
        part(name + '__cushion', 'Seat', pad((x, 862, 4), right, ahead, up, w - 4, 212, 52, 16, 40, 5))
        part(name + '__back', 'Seat', pad((x, 1160, -252 - 14), right, a((0, 0.985, -0.17)), a((0, 0.17, 0.985)), w - 12, 226, 48, 12, 40, 4))
        part(name + '__stays', 'Inside', *[strip([(x + s * (w - 26), 850, -190), (x + s * (w - 26), 900, -222), (x + s * (w - 26), 1330, -298)], 34, 6, up=right) for s in both], last=1)
        part(name + '__rungs', 'Inside', rod([(x - w + 24, 1340, -304), (x + w - 24, 1340, -304)], 8, 6), rod([(x - w + 24, 1010, -248), (x + w - 24, 1010, -248)], 8, 6), last=0)

    # ================= the crew's room: tanks behind the cab, ribs, seats along both walls, lockers below them
    part('telo__floor', 'Floor', box(-1085, 1085, FLOOR - 12, FLOOR, REAR + 12, c.ROOM))
    for s, k in ((1, 'R'), (-1, 'L')):
        tank = [(-474, FLOOR), (-474, 1470), (-560, 1580), (-850, 1580), (-850, FLOOR)]
        part('telo__tank' + k, 'Inside', cutter(tank, *sorted((s * 648, s * 1080))) + (' | bevel(all,10)' if L == 0 else ''))
        part('telo__tankbands' + k, 'Inside', *[strip([(s * x, y + 3 * (y > FLOOR), z + (3 if z > -500 else -3 if z < -840 else 0)) for z, y in tank], 34, 5, up=right) for x in (756, 972)], last=1)
        part('telo__caps' + k, 'Inside', turned([(0, 34), (44, 30), (46, 6), (54, -2)], (s * 864, 1580, -760), up, 12), last=1)
        part('telo__ribs' + k, 'Paint', *[span(s, 1072, 1086, FLOOR, TOP - 10, z - 22, z + 22) for z in (-210, -900, -1318, -1732, -2148, -2562, -2990)], last=1)
        part('telo__shelf' + k, 'Inside', span(s, 806, 1080, FLOOR, 1130, -2990, -900), last=2)
        part('telo__shelffit' + k, 'Inside', *[span(s, 800, 807, 1010, 1122, z - 190, z + 190) for z in c.SEATS], *[hull([(s * x, y, z + e) for x, w_ in ((801, 40), (788, 34)) for y in (1094, 1101) for e in (-w_, w_)]) for z in c.SEATS], last=0)
        row = 'Rectangle08' if s > 0 else 'Rectangle01'
        lean = a((-s * 0.985, 0.17, 0))
        part(row + '__cushions', 'Seat', *[pad((s * 796, c.BENCH - 52, z), ahead, right, up, 188, 190, 42, 12, 34, 4) for z in c.SEATS])
        part(row + '__backs', 'Seat', *[pad((s * 1068, 1440, z), ahead, a((s * 0.17, 0.985, 0)), lean, 184, 146, 36, 10, 32, 3) for z in c.SEATS])
        part(row + '__frames', 'Inside', *[q for z in c.SEATS for q in (span(s, 606, 990, c.BENCH - 62, c.BENCH - 50, z - 186, z + 186),)], last=2)
        part(row + '__seatlegs', 'Inside', *[rod([(s * 622, c.BENCH - 60, z + e), (s * 622, FLOOR + 8, z + e), (s * 800, FLOOR + 8, z + e)], 10, 4) for z in c.SEATS for e in (-160, 160)], *[
            rod([(s * 622, FLOOR + 90, z - 160), (s * 622, FLOOR + 90, z + 160)], 8, 4) for z in c.SEATS], last=1)
    # what the squad has with it
    part('Rectangle12__crates', 'Wood', box(-170, 170, FLOOR, 1140, -700, -480), box(-150, 160, 1140, 1290, -690, -490), last=2)
    part('Rectangle12__hinges', 'Steel', *[q for y, x in ((1124, 0), (1276, 5)) for q in (hull([(x + e, y + d_, z) for e in (-18, 18) for d_ in (-26, 10) for z in (-704, -698)]), grab((x - 90, y - 60, -700), (x + 90, y - 60, -700), (0, 0, -1), 5, 18))], last=0)

    # ================= the rear: the door, its hinges, what hangs below it
    X, sill = c.DOORWAY
    z = REAR
    part('Mesh01__leaf', 'Paint', box(-X + lod(4, 4, 0, 0), X - lod(4, 4, 0, 0), sill + lod(3, 3, 0, 0), TOP - 1, z - 4, z + 8))
    part('Mesh01__stiff', 'Paint', *[box(x0, x1, y0_, y1_, z + 8, z + 20) for x0, x1, y0_, y1_ in ((-X + 40, X - 40, sill + 20, sill + 56), (-X + 40, X - 40, TOP - 46, TOP - 10), (-X + 40, X - 40, 1470, 1510), (-X + 40, -X + 76, sill + 56, TOP - 46), (X - 76, X - 40, sill + 56, TOP - 46))], last=1)
    part('Mesh02__hinges', 'Paint', *[q for y in (1170, 1480, 1790) for q in (rod([(X, y - 50, z - 10), (X, y + 50, z - 10)], 10, 6), box(X - 80, X + 70, y - 34, y + 34, z - 9, z - 3))],
         *[q for x in (-250, 100) for q in (rod([(x - 50, 1500, z - 9), (x + 50, 1500, z - 9)], 8, 6), box(x - 40, x + 40, 1460, 1540, z - 8, z - 3))], last=1)
    part('Mesh02__catches', 'Paint', turned([(0, 12), (24, 10), (26, 3), (26, 0)], (-X + 92, 1330, z - 4), (0, 0, -1), 10), rod([(-X + 92, 1330, z - 14), (-X + 92, 1330, z - 36), (-X + 102, 1326, z - 42), (-X + 210, 1306, z - 44)], 8, 6),
         *[box(-X - 40, -X + 60, y - 18, y + 18, z - 16, z - 3) for y in (1200, 1700)], grab((-X + 60, 1560, z - 4), (-X + 60, 1680, z - 4), (0, 0, -1), 7, 34), last=0)
    part('telo__pintle', 'Steel', box(-74, 74, 826, 958, z - 10, z + 3), turned([(46, -8), (46, 20), (34, 30), (30, 74), (0, 74)], (0, 892, z - 2), (0, 0, -1), 12),
         rod([(0, 906, z - 60), (0, 904, z - 112), (0, 876, z - 142), (0, 836, z - 136), (0, 818, z - 108)], 19, 8), hull([(e, y, z - q) for e in (-14, 14) for y, q in ((960, 64), (930, 60), (946, 140), (918, 136))]), last=2)
    part('telo__pintlefit', 'Steel', *[bolt((sx * 56, 892 + sy * 48, z - 10), (0, 0, -1), 12, 9) for sx in both for sy in both], rod([(-24, 940, z - 90), (40, 940, z - 90), (60, 880, z - 92)], 5, 5), last=0)
    part('telo__eyes', 'Paint', *[q for s in both for q in (box(s * 470 - 44, s * 470 + 44, 830, 920, z - 8, z + 3), ring((s * 470, 868, z - 34), 32, 11, 8, right, 4))], last=1)
    for name, s in (('LOD02', 1), ('Rectangle13', -1)):
        tri = [(-2866, BELT - 1), (-3062, 430), (REAR, 430), (REAR, BELT - 1)]
        part(name + '__cheek', 'Paint', wall('room', s, tri, T))
        part(name + '__plate', 'Paint', span(s, c.TUB - 2, 1086, 430, BELT - 1, z, z + 10))
        part(name + '__flap', 'Rubber', sheet([[(s * x, y, z_) for x in (706, 880, 1054)] for y, z_ in ((452, z + 14), (380, z + 16), (300, z + 26), (236, z + 44))], 9))
        part(name + '__strip', 'Paint', span(s, 700, 1060, 436, 470, z - 6, z + 1), last=1)
        at = a((s * 872.0, 872, z))
        part(name + '__lamp', 'Paint', turned([(0, 10), (50, 10), (54, 24), (54, 40), (46, 44), (44, 38), (0, 38)][::lod(1, 1, 2, 2)], at + (0, 0, 4), (0, 0, -1), 16), last=2)
        part(name + '__lens', 'Red', turned([(0, 46), (26, 45), (42, 40), (42, 34)], at + (0, 0, 4), (0, 0, -1), 14), last=2)
        part(name + '__guard', 'Paint', *[rod([at + (e, 70, 0), at + (e, 66, -58), at + (e, -66, -58), at + (e, -70, 0)], 5, 5) for e in (-28, 28)], last=0)
        part(name + '__reflector', 'Red', turned([(0, 8), (28, 7), (32, 0)], (s * 1010, 780, z), (0, 0, -1), 12), last=0)

    # ---- outside along the walls: hooks for the canvas; the hoops for it and their sockets; footmen's loops
    part('telo__tilthooks', 'Paint', *[rod([on('room', s, 1700, z=z_ + e, h=h) for e, h in ((-20, 0), (-16, 17), (16, 17), (20, 0))], 5.5, 3) for s in both for z_ in np.linspace(-420, -2960, 7)],
         *[rod([(x - 20, 1700, z), (x - 16, 1700, z - 17), (x + 16, 1700, z - 17), (x + 20, 1700, z)], 5.5, 3) for x in (-960, -620, 620, 960)], last=0)
    for z_ in c.HOOPS:
        pass
    bow = lambda z_: [(-1046, 1500, z_), (-1046, 2150, z_), (-1020, 2206, z_), (-960, 2232, z_), (-480, 2247, z_), (480, 2247, z_), (960, 2232, z_), (1020, 2206, z_), (1046, 2150, z_), (1046, 1500, z_)]      # noqa: E731
    part('Loft03__hoops', 'Paint', *[rod(bow(z_) if L < 2 else bow(z_)[::1][0:2] + bow(z_)[3:7:3] + bow(z_)[8:], 15, 8) for z_ in c.HOOPS])
    part('Loft03__sockets', 'Paint', *[turned([(24, -230), (24, 150), (17, 150)], (s * 1046, 1650, z_), up, 7) for s in both for z_ in c.HOOPS], last=1)

    # ================= the racks for mines along both sides
    x1, za, zb = c.RACK
    for s, k in ((1, 'R'), (-1, 'L')):
        cells = np.linspace(za, zb, 7)
        part('loft07__tray' + k, 'Paint', span(s, 1099, x1, BELT, BELT + 8, za, zb), span(s, x1 - 7, x1, BELT, BELT + 58, za, zb))
        part('loft07__rails' + k, 'Paint', span(s, x1 - 7, x1, 1128, 1164, za, zb), span(s, x1 - 7, x1, 1288, 1324, za, zb), *[span(s, 1099, x1, y, y + 34, z_, z_ + 7) for y in (BELT, 1128, 1290) for z_ in (za, zb - 7)])
        part('loft07__stays' + k, 'Paint', *[span(s, x1 - 13, x1 - 6, BELT + 4, 1324, z_ - 18, z_ + 18) for z_ in cells[1:-1]], *[span(s, 1099, x1 - 8, 1306, 1314, z_ - 18, z_ + 18) for z_ in cells[1:-1]], last=2)
        P = [(0, 97), (36, 95), (42, 89), (90, 79), (101, 62), (101, 32), (0, 26)]
        part('loft07__mines' + k, 'Mine', *[turned(P if L < 1 else [(0, 95), (90, 79), (101, 64), (101, 34), (0, 26)] if L < 2 else [(0, 92), (96, 80), (101, 26), (0, 26)], (s * 1094, BELT + 110, z_), (s, 0, 0), 14) for z_ in c.MINES[s]], last=2)
        part('loft07__pins' + k, 'Steel', *[ring((s * 1192, BELT + 110, z_), 20, 4, 5, (0, 0.5, 0.86), 3) for z_ in c.MINES[s]], last=0)
    # the canvas of the hoops, rolled up in the left rack
    zr = np.linspace(-1760, -2960, lod(17, 9, 5, 3))
    ties = (-1960, -2360, -2760)
    fat = lambda z_: 57 * (0.82 + 0.20 * (1 - np.exp(-(min(abs(z_ - t) for t in ties) / 70) ** 2))) * (1 - 0.25 * max(0, abs(z_ + 2360) - 560) / 40)      # noqa: E731
    q = np.linspace(0, 2 * np.pi, max(seg(14), 6), endpoint=False)
    part('loft07__roll', 'Canvas', c.tube([[(-1160 + 0.92 * fat(z_) * (1 + 0.04 * np.sin(5 * w + z_ / 90)) * np.cos(w), BELT + 64 + 5 * np.sin(z_ / 130) + 1.12 * fat(z_) * np.sin(w), z_) for w in q] for z_ in zr]))
    part('loft07__lacing', 'Rope', *[loop([(-1160 + 0.92 * (fat(t) + 6) * np.cos(w), BELT + 64 + 5 * np.sin(t / 130) + 1.12 * (fat(t) + 6) * np.sin(w), t + 5 * np.sin(w)) for w in np.linspace(0, 2 * np.pi, seg(12), endpoint=False)], 5.5, 4) for t in ties], last=1)

    # ================= front wings and steps
    for name, s, k in (('Mesh11', 1, 'R'), ('Loft08', -1, 'L')):
        m = a((s, 1, 1))
        G = c.wing(lod(20, 13, 8, 5), lod(9, 7, 5, 3)) * m
        part(name + '__wing', 'Paint', sheet(G, lod(7, 8, 12, 16)))
        part(name + '__bead', 'Paint', rod(c.cs.spaced(G[:, -1], 130, close=40), 7, 4), rod(c.cs.spaced(G[0], 130, close=40), 6, 3), last=0)
        part(name + '__step', 'Floor', c.cs.cutter_top([(s * 852, 884), (s * 1128, 884), (s * 1128, -140), (s * 1100, -168), (s * 1096, -168)], c.STEP - 12, c.STEP))
        part(name + '__edge', 'Paint', span(s, 1122, 1128, c.STEP - 46, c.STEP - 2, -140, 884), last=2)
        part(name + '__stay', 'Paint', *[hull([(s * x, y, z_ + e) for x, y in ((800, c.STEP - 14), (1118, c.STEP - 14), (800, c.STEP - 110)) for e in (-4, 4)]) for z_ in (700, 60)], last=1)
        part(name + '__apron', 'Black', c.sheet([[(s * (c.hood_x(z_) - 6), 640, z_), (s * 470, 610, z_)] for z_ in (960, 2420)], 6), last=2)

        # ---- headlamps with their guards, the small lamp above
        lamp = 'svetlo03' if s > 0 else 'svetlo'
        p = a(c.LAMP) * m
        part(lamp + '__bowl', 'Paint', turned([(0, -118), (32, -113), (62, -94), (82, -60), (89, -12), (95, -8), (94, 5), (80, 6)][::lod(1, 1, 2, 2)], p, ahead, 18, lod(0, 0, 9, 7)))
        part(lamp + '__lens', 'Lens', turned([(0, 13), (50, 9), (82, 0)][::lod(1, 1, 2, 2)], p, ahead, 18, lod(0, 0, 9, 7)))
        base = a((s * 706.0, 1000, 2160))
        part(lamp + '__foot', 'Paint', rod([base + (0, -30, 0), base + (0, 22, 0), p + (s * 16, -92, -38), p + (0, -70, -40)], 15, 8), turned([(34, -30), (34, 2), (24, 8), (20, 20)], base + (0, 16, 0), up, 10), last=2)
        hoop = [p + (112 * np.cos(w), 16 + (112 if np.sin(w) < 0 else 178) * np.sin(w), 34 + 16 * np.sin(w)) for w in np.linspace(0, 2 * np.pi, seg(17), endpoint=False)]
        part(lamp + '__guard', 'Paint', band(hoop, 7, 26, ahead, True), *[band([p + (e * 108, 0, 34), p + (e * 100, -46, -20), p + (e * 26, -92, -44)], 24, 7, right) for e in both], last=1)
        q_ = p + (0, 142, 6)
        part(lamp + '__small', 'Paint', turned([(0, -48), (22, -42), (34, -18), (36, 5), (0, 8)], q_, ahead, 11), rod([q_ - (0, 26, 14), p + (0, 84, -14)], 8, 6), last=1)
        part(lamp + '__slit', 'Lens', box(q_[0] - 20, q_[0] + 20, q_[1] - 5, q_[1] + 5, q_[2] + 6, q_[2] + 10), last=0)

        # ---- the rack for two cans before the door; tools below it
        o, W = c.out_of('hood', s), lambda z_, y, h=0.0: on('hood', s, y, z=z_, h=h)      # noqa: B023, E731
        part('telo__canrack' + k, 'Paint', *[hull([W(z_, y, h) for z_ in zz for y in yy for h in hh]) for zz, yy, hh in (((632, 830), (800, 806), (1, 196)), ((632, 830), (800, 872), (190, 196)), ((632, 638), (800, 872), (1, 196)), ((824, 830), (800, 872), (1, 196)))])
        for i in (0, 1)[:1 if L > 1 else 2]:
            lo, hi = (9, 97) if i == 0 else (99, 187)
            if L > 1:
                hi = 187
            body = [[W(z_, y, h) for z_, h in ((646 + g, lo + g), (816 - g, lo + g), (816 - g, hi - g), (646 + g, hi - g))] for y, g in ((808, 8), (818, 0), (1112, 0), (1150, 16))[lod(0, 0, 1, 1):]]
            can = 'can%s%d' % (k, i)
            part('telo__' + can, 'Mine' if False else 'Paint', c.tube(body))
            if L < 1:
                m_ = (lo + hi) / 2
                part('telo__cangrip%s%d' % (k, i), 'Paint', *[rod([W(676, 1146, m_ + e), W(676, 1182, m_ + e), W(746, 1184, m_ + e), W(746, 1146, m_ + e)], 6.5, 3) for e in (-26, 0, 26)], turned([(0, 30), (25, 28), (24, -6)], W(786, 1146, m_), up, 8))
        part('telo__canstrap' + k, 'Canvas', strip([W(z_, 1000, h) for z_, h in ((641, 1), (641, 192), (821, 192), (821, 1))], 34, 5), last=1)

        o, W = c.out_of('cab', s), lambda z_, y, h=0.0: on('cab', s, y, z=z_, h=h)        # noqa: B023, E731
        part('telo__helve' + k, 'Wood', rod([W(-130, 800, 34), W(200, 806, 34), W(560, 812, 34)], 17, 8), last=2)
        if s > 0:                                        # a pickaxe's head, or the shovel's blade and grip
            part('telo__pick', 'Steel', rod([W(20, 566, 26), W(120, 608, 28), W(300, 622, 28), W(480, 606, 28), W(580, 560, 26)], 14, 6), turned([(0, -30), (30, -28), (34, 0), (30, 28), (0, 30)], W(300, 624, 30), o, 8), last=1)
        else:
            part('telo__shaft', 'Wood', rod([W(-80, 640, 28), W(140, 634, 30), W(340, 622, 26)], 15, 8), last=2)
            part('telo__grip', 'Wood', rod([W(-80, 640, 28), W(-104, 672, 28), W(-150, 676, 28)], 9, 6), rod([W(-80, 640, 28), W(-104, 606, 28), W(-150, 604, 28)], 9, 6), rod([W(-150, 600, 28), W(-150, 680, 28)], 13, 7), last=1)
            blade = [[W(z_, 620 + u * w, 18 + 14 * (1 - u * u)) for u in lod((-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 1), (-1, 1))] for z_, w in ((330, 20), (366, 92), (460, 96), (540, 76), (584, 20))]
            part('telo__blade', 'Steel', sheet(blade, 5), last=2)
        part('telo__clips' + k, 'Canvas', *[tape([W(z_, y + e, h) for e, h in ((-34, 1), (-17, 52), (17, 52), (34, 1))], 26, 4, W(100, 0) - W(0, 0)) for z_, y in ((20, 803), (430, 810), (40 if s < 0 else 170, 634 if s < 0 else 612), (270 if s < 0 else 440, 626 if s < 0 else 610))], last=1)

    # ================= the bumper with its trays, the winch between them
    R = [(-745, 766, 2900), (-740, 766, 2962), (-690, 766, 2992), (-520, 766, 3046), (-420, 760, 3066), (-330, 736, 3076), (-230, 716, 3084), (0, 712, 3089)]
    R = a(R + [(-x, y, z_) for x, y, z_ in R[-2::-1]], float)
    if L > 1:
        R = R[[1, 3, 5, 7, 9, 11, 13]]
    d = np.gradient(R, axis=0)
    o = np.stack((d[:, 2], 0 * d[:, 0], -d[:, 0]), 1)
    o /= np.linalg.norm(o, axis=1)[:, None]
    o *= np.sign(o[len(R) // 2, 2])
    prof = lod([(-72, 78), (-14, 80), (-3, 76), (0, 62), (0, 0), (0, -62), (-3, -76), (-14, -80), (-72, -78)], [(-72, 80), (-6, 79), (0, 64), (0, -64), (-6, -79), (-72, -78)], [(-72, 80), (0, 76), (0, -76), (-72, -78)], [(-72, 80), (0, 76), (0, -76), (-72, -78)])
    part('Loft06__bumper', 'Paint', sheet([[p + n_ * q_ + (0, y, 0) for q_, y in prof] for p, n_ in zip(R, o)], lod(8, 8, 12, 16)))
    for s, k in ((1, 'R'), (-1, 'L')):
        Q = [(400, 2560), (742, 2560), (742, 2910), (700, 2986), (400, 3062)]
        hole_ = [(470, 2620), (690, 2620), (690, 2880), (470, 2940)]
        P = 'extrude2d(%s,836,843%s)' % (c.poly([(z_, -s * x) for x, z_ in Q]), ',holes=[%s]' % c.poly([(z_, -s * x) for x, z_ in hole_]) if L < 2 else '')
        part('Loft06__tray' + k, 'Paint', P)
        part('Loft06__arms' + k, 'Paint', span(s, 736, 744, 690, 843, 2560, 2912), span(s, 400, 742, 690, 843, 2560, 2568), last=2)
        part('Loft06__rails' + k, 'Paint', span(s, 392, 400, 640, 843, 2380, 3056))
        part('Loft06__hooks' + k, 'Paint', rod([(s * 452, 842, 2964), (s * 452, 880, 2972), (s * 452, 936, 2990), (s * 452, 948, 3030), (s * 452, 918, 3060), (s * 452, 884, 3052)], 15, 6),
             turned([(34, -2), (34, 9), (0, 16)], (s * 452, 842, 2964), up, 8), last=1)
        part('Loft06__studs' + k, 'Paint', *[bolt((s * x, 843, z_), up, 10, 7) for x, z_ in ((560, 2972), (640, 2946), (430, 2600), (430, 2780), (712, 2700))], last=0)
    y, z_ = 868.0, 2744.0
    end = lambda x0, r: turned([(0, 9), (r - 3, 9), (r, 0), (r - 3, -9), (0, -9)], (x0, y, z_), right, 20)      # noqa: E731
    part('navijak__flanges', 'Paint', end(-252, 142), end(196, 142))
    laps = np.linspace(-240, 186, lod(15, 7, 3, 2))
    prof = [(96 + (5 * (i % 2) if L < 2 else 3), x + 28) for i, x in enumerate(laps)]
    part('navijak__cable', 'Rope', turned([(0, prof[0][1])] + prof + [(0, prof[-1][1])], (-28, y, z_), right, 14))
    part('navijak__shaft', 'Steel', rod([(-380, y, z_), (400, y, z_)], 26, 9), last=2)
    part('navijak__gear', 'Paint', turned([(0, 214), (60, 214), (118, 240), (126, 300), (108, 328), (66, 348), (56, 372), (0, 372)], (0, y, z_), right, 14), box(230, 372, 700, 800, z_ - 110, z_ + 110), last=2)
    part('navijak__bearing', 'Paint', turned([(0, -378), (56, -374), (60, -300), (0, -300)], (0, y, z_), right, 10), cutter([(z_ - 100, 700), (z_ + 100, 700), (z_ + 52, y + 10), (z_ - 52, y + 10)], -362, -316), last=2)
    part('navijak__beds', 'Paint', *[box(-394, 394, 690, 702, z_ + e - 30, z_ + e + 30) for e in (-110, 110)], last=2)
    part('navijak__nuts', 'Steel', *[nut((345, y + 96 * np.cos(w), z_ + 96 * np.sin(w)), 9, 8) for w in np.linspace(0, 2 * np.pi, 8, endpoint=False)], *[bolt((-362 - 8, y + 40 * np.cos(w), z_ + 40 * np.sin(w)), (-1, 0, 0), 8, 14) for w in np.linspace(0, 2 * np.pi, 4, endpoint=False)], last=0)
    part('navijak__clutch', 'Steel', rod([(-300, y + 40, z_ + 20), (-310, y + 130, z_ + 60), (-312, y + 150, z_ + 110)], 9, 6), ball((-312, y + 152, z_ + 118), 18), last=0)
    # the cable's end, hooked to the bumper
    part('navijak__rope', 'Rope', rod(c.spline([(40, y + 96, z_ + 40), (90, y + 66, z_ + 130), (170, 872, z_ + 200), (250, 850, z_ + 232), (332, 848, 2990)], lod(12, 5, 3, 3)), 9, 6), last=1)
    part('navijak__hook', 'Steel', rod([(330, 850, 2990), (360, 852, 3010), (392, 854, 3002), (398, 856, 2976), (378, 858, 2962)], 11, 7), last=1)

    # ================= what is below: frame, engine, gearboxes, shafts, exhaust
    part('Box10__frame', 'Chassis', *[span(s, 372, 392, 590, 756, -3060, c.ROOM) for s in both], *[span(s, 372, 392, 560, 688, c.ROOM, 2440) for s in both], *[box(-372, 372, 610, 740, z0_, z0_ + 60) for z0_ in (-3070, -2100, -1200)], *[box(-372, 372, 580, 684, z0_, z0_ + 60) for z0_ in (-200, 1100, 2330)])
    part('Box10__engine', 'Chassis', cutter([(960, 420), (1700, 470), (2200, 560), (2200, 900), (960, 900)], -170, 170), last=2)
    part('Box10__gearbox', 'Chassis', cutter([(960, 420), (960, 700), (700, 700), (300, 640), (300, 470), (640, 420)], -140, 140), hull([(x, y_, z0_) for x in (-240, 150) for y_ in (400, 690) for z0_ in (-60, 220)]), last=2)
    part('Box10__shafts', 'Chassis', rod([(0, 560, -60), (0, 620, -420)], 30, 6), rod([(-170, 440, 200), (-170, 330, 1780)], 26, 6), rod([(100, 640, 2200), (100, 760, 2620)], 18, 6), last=2)
    part('Box10__springs', 'Chassis', *[band([(s * 480, 352 + 16 * i + 118 * (w / 470) ** 2, c.FRONT_AXLE + w) for w in np.linspace(-e, e, lod(5, 5, 3, 3) if i == 0 else 3)], lod(14, 15, 16, 16), 62, right) for s in both for i, e in enumerate((470, 350, 220)[:lod(3, 2, 1, 1)])], last=2)
    part('Box10__shackles', 'Chassis', *[q for s in both for q in (span(s, 392, 516, 470, 590, 2360, 2392), span(s, 392, 516, 470, 590, 1420, 1452))], last=2)
    part('Box10__exhaust', 'Rust', turned([(0, -330), (84, -330), (92, -320), (92, 320), (84, 330), (0, 330)], (500, 580, 330), ahead, 14), rod([(500, 580, 650), (470, 580, 900), (250, 600, 1100)], 26, 6),
         rod([(500, 580, 10), (510, 640, -260), (560, 730, -480), (570, 730, -1000), (640, 620, -1210), (860, 648, -1440)], 26, 6), last=2)
    part('Box10__mouth', 'Black', turned([(0, -4), (22, -4), (22, 1)], (860, 648, -1440), (0.74, 0.06, -0.67), 9), last=0)
    part('Box10__battery', 'Chassis', span(-1, 420, 760, 500, 690, -120, 300), span(1, 640, 800, 520, 690, -120, 120), last=1)
    # the axles: the sprockets', the idlers' with their springs
    y, z_ = c.HANG[1][1], c.HANG[1][0]
    part('Box25__axle', 'Chassis', rod([(-720, y, z_), (720, y, z_)], 62, 12), turned([(0, -190), (90, -180), (170, -90), (182, 0), (170, 90), (90, 180), (0, 190)], (0, y, z_), right, 16), turned([(0, 150), (52, 150), (100, 60)], (0, y, z_), ahead, 12), last=2)
    part('Box25__drums', 'Chassis', *[turned([(0, 560), (190, 560), (200, 572), (200, 640), (176, 652), (0, 652)][lod(0, 1, 1, 1):], (0, y, z_), (s, 0, 0), 16) for s in both], last=2)
    if L == 3:
        part('Box25__axle', 'Chassis', box(-720, 720, y - 40, y + 40, z_ - 40, z_ + 40))
    y, z_ = c.HANG[6][1], c.HANG[6][0]
    part('Box26__through', 'Chassis', rod([(-800, y, z_), (800, y, z_)], 34, 9))
    part('Box26__arms', 'Chassis', *[hull([(s * x, y_, zz) for x in (560, 610) for y_, zz in ((y + 60, z_), (y - 60, z_), (y, z_ - 60), (y + 40, z_ + 190), (y - 40, z_ + 190))]) for s in both], *[
        hull([(s * x, y_, zz) for x in (392, 640) for y_, zz in ((752, -2210), (752, -2040), (560, -2196), (530, -2170), (540, -2120))]) for s in both], last=2)
    turns = lod(25, 0, 0, 0)
    part('Box26__coils', 'Steel', *[rod([(s * 585 + 62 * np.cos(w), y + 6 + 62 * np.sin(w), zz) for w, zz in zip(np.linspace(0, 2 * np.pi * 4, turns), np.linspace(-2440, -2200, turns))], 14, 4) if turns else rod([(s * 585, y + 6, -2440), (s * 585, y + 6, -2200)], 58, 6) for s in both], last=2)
    # ---- the front axle, about its own middle in the model (build_halftrack.py puts it between the wheels)
    y, z_ = c.AXLE_Y, c.FRONT_AXLE
    part('AXIS00__beam', 'Chassis', rod([(-760, y, z_), (760, y, z_)], 46, 10), turned([(0, -150), (70, -144), (140, -80), (152, 0), (140, 80), (70, 144), (0, 150)], (-170, y, z_), right, 16), last=2)
    if L == 3:
        part('AXIS00__beam', 'Chassis', box(-760, 760, y - 36, y + 36, z_ - 36, z_ + 36))
    part('AXIS00__steering', 'Chassis', rod([(-730, y - 10, z_ - 190), (730, y - 10, z_ - 190)], 15, 6), *[q for s in both for q in (rod([(s * 730, y - 10, z_ - 190), (s * 770, y, z_)], 18, 6), turned([(0, -96), (62, -76), (62, 76), (0, 96)], (s * 790, y, z_), up, 9), box(s * 480 - 44, s * 480 + 44, y + 40, y + 62, z_ - 80, z_ + 80))], last=2)

    # ================= the bogies: the bracket with its springs, a roller on top, two arms with a pair of wheels each
    hub = np.mean([c.HANG[i][1] for i in (2, 3, 4, 5)])
    ROAD, mid = c.ROAD, sum(c.ROAD) / 4
    for name, s in (('Rectangle31', 1), ('Rectangle17', -1)):
        X = lambda x0, x1, P: cutter([(mid + u, v) for u, v in P], *sorted((s * x0, s * x1)))      # noqa: B023, E731
        casting = X(650, 1020, [(-112, 290), (112, 290), (116, 400), (106, 592), (-106, 592), (-116, 400)])
        part(name + '__casting', 'Paint', casting + (' | bevel(all,16)' if L == 0 else ''))
        part(name + '__hanger', 'Paint', span(s, 392, 660, 470, 560, mid - 180, mid + 180), X(560, 660, [(-300, 700), (300, 700), (130, 470), (-130, 470)]))
        part(name + '__webs', 'Paint', X(1020, 1034, [(-90, 316), (90, 316), (90, 344), (-90, 344)]), X(1020, 1032, [(-40, 440), (40, 440), (40, 490), (-40, 490)]), *[X(1018, 1036, [(e - 34, 226), (e + 34, 226), (e + 34, 330), (e - 34, 330)]) for e in (-58, 58)], last=1)
        part(name + '__springs', 'Steel', *[turned([(66, 300), (60, 266), (40, 232), (0, 232)], (s * x, 0, mid + e), up, 9) for e in (-56, 56) for x in (740, 930)], last=1)
        part(name + '__roller', 'Paint', *[turned([(0, x - 34), (95, x - 30), (95, x + 30), (74, x + 34), (64, x + 20), (30, x + 20), (0, x + 34)] if L < 1 else [(0, x - 34), (95, x - 30), (95, x + 30), (0, x + 34)], (0, 742, mid), (s, 0, 0), 14) for x in (806, 954)], last=2)
        part(name + '__fork', 'Paint', *[hull([(s * x, y_, mid + e) for x in (x0, x0 + 16) for y_, e in ((588, -60), (588, 60), (760, -30), (760, 30), (782, 0))]) for x0 in (750, 1000)], rod([(s * 740, 742, mid), (s * 1034, 742, mid)], 18, 6), last=2)
        A = []
        pads = []
        for g in both:                                   # the arm ahead, the arm behind
            pivot, axle = a((mid + g * 52, 252.0)), a((mid + g * (abs(ROAD[0] - mid) + abs(ROAD[1] - mid)) / 2, hub + 8))
            outer = a((ROAD[0] if g > 0 else ROAD[3], hub))
            inner = a((ROAD[1] if g > 0 else ROAD[2], hub))
            for x0 in (1034, 690)[:lod(2, 2, 1, 1)]:
                A.append(hull([(s * x, y_, z0_) for x in (x0, x0 + 26) for z0_, y_ in ((pivot[0], pivot[1] + 40), (pivot[0], pivot[1] - 40), (pivot[0] - g * 34, pivot[1]), (axle[0], axle[1] + 34), (axle[0], axle[1] - 30), (axle[0] + g * 34, axle[1]))]))
                if x0 < 1000:                          # (behind the wheels)
                    continue
                A.append(hull([(s * x, y_, z0_) for x in (x0 + 4, x0 + 22) for z0_, y_ in ((axle[0] - g * 20, axle[1] + 30), (axle[0] - g * 20, axle[1] - 26), (outer[0], outer[1] + 30), (outer[0], outer[1] - 30), (outer[0] + g * 30, outer[1]))]))
            A.append(rod([(s * 700, axle[1], axle[0]), (s * 1062, axle[1], axle[0])], 24, 6))
            m = pivot * 0.62 + axle * 0.38               # where the springs press on it
            pads.append(X(700, 1056, [(m[0] - mid + g * u, m[1] + v) for u, v in ((-44, 58), (52, 40), (52, 20), (-44, 30))]))
            A.append(turned([(44, 1026), (44, 1066), (0, 1074)], (0, pivot[1], pivot[0]), (s, 0, 0), 9))
            part(name + '__pins' + 'ab'[g > 0], 'Steel', *[turned([(17, 1056), (17, 1070), (0, 1072)], (0, q_[1], q_[0]), (s, 0, 0), 6, exactly=6) for q_ in (axle, outer)], last=0)
        part(name + '__arms', 'Paint', *A)
        part(name + '__pads', 'Paint', *pads, last=1)

    # ================= about their own frames: wheels, their outside at +x
    turn = lambda P, n_=28, at=0, exactly=0: turned(P, (at, 0, 0), right, n_, exactly)      # noqa: E731

    def disc(r1, r0, x, t, holes=(), n_=28):
        """A flat disc across x with round or oval holes: (radius of their middle, half along the radius, half across, number, turned)."""
        n_ = seg(n_)
        O = [(r1 * np.cos(q), r1 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, n_, endpoint=False)]
        Q = []
        for rm, u, v, k_, w0, *plain in holes:
            for i in range(k_):
                w = w0 + 2 * np.pi * i / k_
                e, g = a((np.cos(w), np.sin(w))), a((-np.sin(w), np.cos(w)))
                Q.append([e * (rm + u * p_[0]) + g * v * p_[1] * (1 + 0.16 * p_[0]) for p_ in (((-1, -0.55), (-0.55, -1), (1, -0.95), (1, 0.95), (-0.55, 1), (-1, 0.55)) if L == 0 and not plain else ((-1, -1), (1, -1), (1, 1), (-1, 1)))])
        if r0:
            Q.append([(r0 * np.cos(q), r0 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, lod(14, 8, 6, 6), endpoint=False)])
        return 'extrude2d(%s,%s,%s%s) | rot(90,0,0)' % (c.poly(O), f(x - t / 2), f(x + t / 2), ',holes=[%s]' % ','.join(c.poly(h_) for h_ in Q) if Q else '')
    # ---- the road wheel: two of them side by side, the track's horns run between
    r = c.WHEEL
    P = [(r - 36, 46), (r - 14, 50), (r, 44), (r, -48), (r - 36, -48), (r - 36, 46)] if L == 0 else [(r - 36, 44), (r - 2, 50), (r, -50), (r - 36, -44), (r - 36, 44)]
    S_ = lod(16, 13, 10, 8)
    part('ROADWHEEL__' + ('tires' if L < 2 else 'drums'), 'Rubber', *([turn(P, 0, x, S_) for x in (88, -88)] if L < 2 else [turn([(0, x + 50), (r, x + 50), (r, x - 50), (0, x - 50)], 0, x, S_) for x in (44, -44)]))
    part('ROADWHEEL__rims', 'Paint', turn([(r - 32, 124), (r - 38, 84), (62, 78), (54, 94), (0, 96)], 0, 0, S_), turn([(r - 32, -120), (0, -100)], 0, 0, S_) if L < 1 else None, last=1)
    part('ROADWHEEL__hub', 'Paint', turn([(34, 94), (32, 126), (0, 130)], 8), turn([(60, -100), (60, 100)][::-1], 0, 0, 6) if L < 2 else None, last=1)
    # ---- the sprocket: two cast rings with windows, the toothed ring between them
    r = c.SPROCKET
    lip = lambda x: turn([(r - 26, x - 18), (r, x - 14), (r, x + 14), (r - 5, x + 18), (r - 26, x + 18), (r - 26, x - 18)] if L < 1 else [(r - 26, x - 18), (r, x - 16), (r, x + 16), (r - 26, x + 18), (r - 26, x - 18)], 24)      # noqa: E731
    part('SPROCKET__rims', 'Paint', lip(134), *([lip(-134)] if L < 3 else []))
    part('SPROCKET__discs', 'Paint', disc(r - lod(24, 22, 12, 8), 0, 128, 12, [(208, 36, 34, 12, 0.0)] if L < 2 else (), 24), disc(r - lod(24, 22, 12, 8), 0, -128, 12, (), 24) if L < 3 else None)
    part('SPROCKET__ribs', 'Paint', *[hull([(x_, u * np.cos(q) - w * np.sin(q), u * np.sin(q) + w * np.cos(q)) for u, w, x_ in ((150, 10, 132), (150, -10, 132), (150, 0, 160), (r - 28, 9, 132), (r - 28, -9, 132), (r - 28, 0, 147))]) for q in np.pi / 12 + np.linspace(0, 2 * np.pi, 12, endpoint=False)], last=1)
    part('SPROCKET__hub', 'Paint', turn([(158, 130), (152, 144), (92, 148), (82, 218), (0, 228)], 18), turn([(120, -132), (120, 130)][::-1], 10) if L < 2 else None, last=2)
    part('SPROCKET__nuts', 'Steel', *[nut((145, 122 * np.cos(q), 122 * np.sin(q)), 11, 11) for q in np.linspace(0, 2 * np.pi, 8, endpoint=False)], last=0)
    n_ = 18
    ring_ = []
    for i in range(n_):
        for u, w in ((c.TEETH, 0.0), (c.TEETH - 38, 0.28), (c.TEETH - 38, 0.72)) if L < 2 else ((c.TEETH - 12, 0),):
            q = 2 * np.pi * (i + w) / n_ + np.pi / 2
            ring_.append((u * np.cos(q), u * np.sin(q)))
    part('SPROCKET__toothed', 'Steel', 'extrude2d(%s,-13,13) | rot(90,0,0)' % c.poly(ring_), last=2)
    # ---- the idler: two rims, each on a cast star with ten arms
    r = c.IDLER
    lip = lambda x: turn([(r - 24, x - 20), (r, x - 16), (r, x + 16), (r - 5, x + 20), (r - 24, x + 20), (r - 24, x - 20)] if L < 1 else [(r - 24, x - 20), (r, x - 18), (r, x + 18), (r - 24, x + 20), (r - 24, x - 20)], 24)      # noqa: E731
    part('IDLER__rims', 'Paint', lip(96), *([lip(-96)] if L < 3 else []))
    part('IDLER__discs', 'Paint', *[disc(r - lod(22, 20, 12, 8), 0, x, 14, ([(180, 44, 36, 10, 0.0)] if x > 0 else [(180, 44, 36, 10, 0.0, 1)]) if L < 2 else (), 24) for x in (92, -92)[:lod(2, 2, 2, 1)]])
    part('IDLER__spokes', 'Paint', *[hull([(x_, u * np.cos(q) - w * np.sin(q), u * np.sin(q) + w * np.cos(q)) for u, w, x_ in ((84, 14, 96), (84, -14, 96), (84, 0, 128), (r - 26, 10, 96), (r - 26, -10, 96), (r - 26, 0, 113))]) for q in np.pi / 10 + np.linspace(0, 2 * np.pi, 10, endpoint=False)], last=1)
    part('IDLER__hub', 'Paint', turn([(100, 96), (94, 120), (66, 128), (58, 156), (0, 160)], 16), turn([(64, -98), (64, 98)][::-1], 8) if L < 2 else None, last=2)
    part('IDLER__nuts', 'Steel', *[nut((122, 80 * np.cos(q), 80 * np.sin(q)), 8, 10) for q in np.linspace(0, 2 * np.pi, 5, endpoint=False)], last=0)
    # ---- the front wheel: a combat rim with its ring of bolts, a dished disc, the driven hub
    rf = c.FWHEEL
    half = lod([(246, 72), (262, 90), (325, 111), (385, 112), (438, 100), (460, 88), (465, 36)], [(246, 72), (314, 110), (456, 94), (rf, 54)], [(246, 78), (350, 112), (460, 90), (rf, 54)], [(246, 84), (410, 110), (rf, 70)])
    back = [half[0], half[2]] + half[4:6] + half[6:] if L == 0 else half
    prof = half + [(r_, -w) for r_, w in back[::-1]]
    sides = lod(26, 17, 12, 9)
    part('FWHEEL__tire', 'Rubber', turn(prof + prof[:1], exactly=sides))
    part('FWHEEL__rim', 'Paint', turn([(244, 74), (271, 85), (228, 56), (226, -62), (270, -88), (214, -66), (208, 48), (244, 74)] if L == 0 else [(246, 72), (270, 84), (228, 50), (228, -62), (268, -88), (214, -70), (214, 60), (246, 72)], exactly=sides), last=1)
    P = [(228, 60), (214, 58), (190, 38), (166, 34), (128, 36), (112, 44), (0, 44)] if L == 0 else [(228, 58), (190, 36), (120, 38), (0, 44)] if L == 1 else [(250, 66), (190, 36), (0, 42)]
    part('FWHEEL__disc', 'Paint', turn(P[::-1] + [(r_, w - 9) for r_, w in (P if L else ((228, 60), (190, 35), (0, 35)))], exactly=sides))
    part('FWHEEL__hub', 'Paint', turn([(108, 40), (104, 58), (84, 64), (80, 94), (68, 101), (62, 132), (0, 138)][::lod(1, 1, 2, 2)], 14), last=2)
    part('FWHEEL__drum', 'Chassis', turn([(0, 20), (198, 20), (212, -90), (0, -90)], 14), last=1)
    part('FWHEEL__nuts', 'Steel', *[bolt((36, 150 * np.cos(q), 150 * np.sin(q)), right, 14, 16) for q in np.linspace(0, 2 * np.pi, 6, endpoint=False)], last=0)
    # ---- the steering wheel, its column towards +z
    u = np.linspace(0, 2 * np.pi, lod(24, 15, 10, 8), endpoint=False)
    part('SWHEEL__rim', 'Black', 'sweep(circle2d(12,segs=%d),%s,closed=true)' % (lod(5, 4, 3, 3), pts([(207 * np.sin(t), 207 * np.cos(t), 0) for t in u])), last=2)
    part('SWHEEL__spokes', 'Black', *[rod([(r_ * np.sin(t), r_ * np.cos(t), z0_) for r_, z0_ in ((26, 46), (90, 36), (160, 12), (205, 0))][::lod(1, 3, 3, 3)], 8, 5) for t in np.radians((0, 120, 240))], last=1)
    part('SWHEEL__hub', 'Black', turned([(0, 80), (30, 80), (42, 60), (46, 30), (40, 14), (24, 8), (0, 6)], (0, 0, 0), ahead, 12), last=2)
