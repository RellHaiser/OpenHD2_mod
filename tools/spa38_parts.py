"""The list of parts of the FIAT-SPA 38R (tools/spa38_source.py has the curves and explains the axes; the helpers are citroen_source.py's).

At most 50,000 vertices for the nearest level without the gun (docs/Vehicle_Pipeline.md), so rivets, joints and the small slots are left to the texture and its normal map.
Seat, pedals and levers keep the game's Opel's places to each other, as the game's men sit and climb by them; what belongs to the driver stands on the right here.
"""
import numpy as np

both = (1, -1)


def parts(c, L, let, part):
    box, rod, strip, turned, sheet, cutter, cutter_end, outline, on_side, f, pt, pts, seg = (
        c.box, c.rod, c.strip, c.turned, c.sheet, c.cutter, c.cutter_end, c.outline, c.on_side, c.f, c.pt, c.pts, c.seg)
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731
    B, U = c.BACK, c.UP

    def inside(e):
        """A part with the Opel's places, moved into this cab."""
        return '(%s) | move%s' % (e, pt((0, U, B)))

    def dashed(e):
        return '(%s) | move%s' % (e, pt((0, U, -104)))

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

    flip = lambda G, s: [[(s * x, y, z) for x, y, z in r] for r in G]       # noqa: E731

    # ================= the cab: walls with the openings cut, back, roof
    t = lod(7, 9, 12, 16)
    for s, n in ((1, 'R'), (-1, 'L')):
        let('_door' + n, cutter(outline(c.DOOR, 3), *sorted((s * 600, s * 900))))
        let('_window' + n, cutter(outline(c.WINDOW), *sorted((s * 600, s * 900))))
        G = c.wall(lod(19, 13, 9, 7), 2)
        part('telo__wall' + n, 'Paint', shell(a(flip(G, s)), t) + ' | cut(_window%s)' % n + ' | cut(_door%s)' % n)
    R = c.roof(lod(15, 10, 7, 5), lod(16, 8, 6, 5))
    part('telo__roof', 'Paint', shell(R, lod(6, 8, 10, 10)))
    part('telo__rooflip', 'Paint', *[sheet([r[1:-1] + a((0, d, e)) for d in (0, -26)], 5) for r, e in ((R[0], 1), (R[-1], -1))], last=1)
    q = R[1 if L < 3 else 0]
    arch = [(x, min(y, 2400) - lod(8, 10, 14, 18)) for x, y, _ in q if abs(x) <= 702]
    arch = [(702, float(np.interp(702, [p[0] for p in arch[::-1]], [p[1] for p in arch[::-1]])))] + arch       # (as far as the corners' rounding, and under it)
    arch += [(-arch[0][0], arch[0][1])]
    end = [(702, c.LOW)] + arch + [(-702, c.LOW)]
    let('_back', cutter_end(outline(c.BACKLIGHT), 400, 660))
    part('telo__rearwall', 'Paint', 'yz([%s],%s,%s) | cut(_back)' % (','.join('(%s,%s)' % (f(-x), f(y)) for x, y in end), f(c.REAR_Z), f(c.REAR_Z + t)))
    part('telo__rearframe', 'Paint', *[band([(x, y, c.REAR_Z - 4) for x, y in outline(c.BACKLIGHT, 15)], 24, 10, (0, 0, -1), True)], last=1)
    part('telo__rearribs', 'Paint', *[box(x - 16, x + 16, 790, 2150, c.REAR_Z - 9, c.REAR_Z) for x in (-430, 430)], last=1)
    part('telo__rearbar', 'Paint', box(-5, 5, 1786, 2006, c.REAR_Z - 3, c.REAR_Z + 8), last=1)
    part('telo__gutter', 'Paint', *[rod([(s * (c.side_x(z) + 20), c.eave(z) - 22, z) for z in lod((520, 800, 1100, 1350, 1540), (520, 1000, 1540), (), ())], 8, 5) for s in both if L < 2], last=1)
    part('telo__sillbead', 'Paint', *[rod([(s * (c.side_x(z) + 2), c.SILL + 2, z) for z in (690, 846)], 10, 6) for s in both], last=1)
    for s, k in ((1, 'R'), (-1, 'L')):                                      # the post behind the opening and the rail over it, as the driver sees them
        part('telo__posts' + k, 'Inside', *[strip([(s * (c.side_x(z) - 24), y, z) for y in (842, 2140)], 46, 30, up=(0, 0, 1)) for z in (632, 1524)],
             strip([(s * (c.side_x(z) - 26), c.eave(z) - 30, z) for z in (640, 1000, 1300, 1520)], 44, 30), last=2)

    for s, name in ((1, 'DOORR00'), (-1, 'DOORL00')):
        lo, hi = (600, 900) if s > 0 else (-900, -600)
        D = a(flip(c.wall(lod(9, 6, 4, 3), 2, 800, 1510, c.SILL, 800), s))
        part(name + '__panel', 'Paint', shell(D, lod(20, 20, 20, 20)) + ' | intersect(%s)' % cutter(outline(([(850, 806), (850, 1600), (1460, 1600), (1460, 806)], (24, 4, 4, 24))), lo, hi))
        part(name + '__rail', 'Paint', rod([(s * (c.side_x(z) - 9), c.SILL + 4, z) for z in (854, 1060, 1260, 1456)], 15, 7), last=2)
        zh, yh = 920, 1392
        x = c.side_x(zh)
        part(name + '__handle', 'Steel', rod([(s * (x - 6), yh, zh), (s * (x + 38), yh, zh)], 9, 8), rod([(s * (x + 36), yh, zh - 12), (s * (x + 40), yh + 2, zh + 34), (s * (x + 32), yh - 6, zh + 108)], 8, 7), last=1)
        part(name + '__boss', 'Steel', turned([(20, -4), (20, 4), (11, 9), (0, 9)], (s * x, yh, zh), (s, 0, 0), 10), last=0)
        part(name + '__hinges', 'Paint', *[rod([(s * (c.side_x(1462) + 9), y - 46, 1462), (s * (c.side_x(1462) + 9), y + 46, 1462)], 12, 7) for y in c.HINGE_Y], last=1)
        part(name + '__leaves', 'Paint', *[sbox(s, c.side_x(1420) - 4, c.side_x(1420) + 7, y - 30, y + 30, 1380, 1456) for y in c.HINGE_Y], last=0)
        part(name + '__card', 'Inside', a_card(c, flip, s, sheet, lod), last=1)
        xi = c.side_x(930) - 30
        part(name + '__latch', 'Steel', sbox(s, xi - 12, xi + 6, 1340, 1420, 870, 990), rod([(s * (xi - 12), 1380, 930), (s * (xi - 34), 1380, 930), (s * (xi - 34), 1372, 1010)], 8, 6), last=0)

    # ================= cowl and bonnet
    at = lod((1540, 1556, 1572, 1592, 1612, 1631, 1650, 1671), (1540, 1572, 1612, 1650, 1671), (1540, 1612, 1671), (1540, 1612, 1671))
    nq = lod(11, 7, 5, 4)
    part('telo__cowl', 'Paint', shell(c.skin(0, 0, 0, nq, at), t))
    part('telo__bonnet', 'Paint', shell(c.skin(c.JOINT + 3, c.FRONT_Z, lod(5, 3, 2, 2), nq), 5))
    top = lambda z: a((0, float(c.section(z)[-1, 1]) + 1, z))               # noqa: E731
    part('telo__hinge', 'Steel', rod([top(z) for z in (c.JOINT + 12, c.FRONT_Z - 6)], 7, 6), last=1)
    ring = c.section(c.JOINT, lod(12, 8, 6, 5))
    ring = np.vstack((ring, (ring * (-1, 1, 1))[-2::-1]))
    part('telo__cowlbead', 'Paint', rod(ring, 8, 6), last=1)
    flank = [(z, 1304 + (2600 - z) * 0.03) for z in (c.JOINT + 10, 2100, c.FRONT_Z - 6)]
    part('telo__crease', 'Paint', *[rod(on_side(flank, 1, s), 6, 5) for s in both], last=1)
    y0, y1 = c.SLOT_Y
    if L == 0:
        part('telo__louvres', 'Paint', *[band([a(on_side([(z, y0 + (y1 - y0) * u + (2470 - z) * 0.03)], d, s)[0]) for u, d in ((0.0, 2), (1.0, 2))], 17, 9, (s, 0, 0.35)) for s in both for z in c.LOUVRES])
    part('telo__catches', 'Steel', *[x for s in both for z in (1830, 2400) for y in (930,) for x in (
        rod([(s * (c.side_x(z, y) + d), y + v, z) for v, d in ((70, 2), (60, 18), (-50, 20), (-66, 4))], 7, 5), rod([(s * (c.side_x(z, y) + 20), y + 52, z - 30), (s * (c.side_x(z, y) + 20), y + 52, z + 30)], 7, 5))], last=0)

    # ---- the windscreen: two halves in a flat frame, a bar across, wipers
    X, Y0, Y1 = c.SCREEN
    S = c.on_screen
    part('telo__screenframe', 'Paint', *[strip([S(x0, y0_, 0), S(x1, y1_, 0)], 44, 30, up=u) for x0, y0_, x1, y1_, u in
                                         ((-X, Y0 + 14, X, Y0 + 14, (0, 0, 1)), (-X, Y1, X, Y1, (0, 0, 1)), (-X + 14, Y0, -X + 14, Y1, (0, 0, 1)), (X - 14, Y0, X - 14, Y1, (0, 0, 1)))], last=3)
    part('telo__screensill', 'Paint', box(-724, 724, 1452, Y0 + 2, 1545, 1557))
    part('telo__screenbars', 'Paint', strip([S(0, Y0, 2), S(0, Y1, 2)], 26, 24, up=(0, 0, 1)), strip([S(-X + 10, c.BAR_Y, 2), S(X - 10, c.BAR_Y, 2)], 22, 20, up=(0, 0, 1)), last=2)
    if L == 0:
        part('sklo00__pane', 'Glass', sheet([[S(x, y, -2) for x in (-X + 12, X - 12)] for y in (Y0 + 8, Y1 - 8)], 3))
        part('sklo01__pane', 'Glass', box(-168, 168, 1790, 2002, c.REAR_Z + 1, c.REAR_Z + 4))
    wipers = []
    for x in (-360, 360):
        o, b0, b1 = S(x, Y1 - 6, 20), S(x - 40, 1990, 18), S(x - 120, 1750, 16)
        wipers += [turned([(13, -8), (13, 14), (0, 20)], o, (0, 0, 1), 8), rod([o + a((0, 0, 8)), (b0 + b1) / 2 + a((0, 0, 7))], 5, 6), band([b0, b1], 6, 13, (0, 0, 1))]
    part('telo__wipers', 'Black', *wipers, last=0)

    # ---- at the windscreen's sides: lamps for the side of the road, discs on arms
    for s, k in ((1, 'R'), (-1, 'L')):
        m = a((s * 838, 1690, 1596))
        part('telo__spotarm' + k, 'Black', rod([(s * 738, 1690, 1540), m + a((0, 0, -30))], 10, 6), rod([(s * 744, 1500, 1552), (s * 760, 1600, 1560), (s * 770, 1690, 1552)], 8, 5), last=1)
        part('telo__spot' + k, 'Paint', turned([(0, -96), (34, -88), (58, -60), (72, -16), (76, 0), (76, 14), (66, 14), (66, 4), (0, 4)], m, (0, 0, 1), 16), last=2)
        part('telo__spotglass' + k, 'Lens', turned([(0, 10), (40, 9), (66, 5)], m, (0, 0, 1), 14), last=0)
        d = a((s * 905, 2030, 1560))
        part('telo__discarm' + k, 'Black', rod([(s * 726, 2030, 1548), d], 7, 6), last=1)
        part('telo__disc' + k, 'Paint', turned([(0, 5), (54, 5), (57, 0), (54, -5), (0, -5)], d + a((s * 50, 0, 0)), (0, 0, 1), 14), last=1)

    # ================= the radiator's shell, the grille, the cap
    rows = [c.RINGS[i] for i in lod(range(6), (0, 1, 3, 4, 5), (0, 1, 4, 5), (0, 1, 4, 5))]
    part('telo__shell', 'Paint', sheet(c.nose(lod(5, 3, 2, 2), rows), 4)[:-1] + ',closed=true)')
    x, y0, y1 = c.OPEN
    Z = c.SHELL_Z
    w = lod(1, 2, 12, 12)
    part('telo__grille', 'Mesh', 'yz([%s],%s,%s)' % (','.join('(%s,%s)' % q for q in ((-x - w, y0 - w), (x + w, y0 - w), (x + w, y1 + w), (-x - w, y1 + w))), f(Z - 34), f(Z - 29)))
    part('telo__grillebars', 'Paint', *[box(-x, x, y - 5, y + 5, Z - 27, Z - 8) for y in np.linspace(y0, y1, 17)[1:-1]], last=0)
    part('telo__badge', 'Steel', turned([(0, 9), (30, 8), (38, 5), (40, -2)], (0, 1398, Z), (0, 0, 1), 18), last=1)
    part('telo__crank', 'Black', turned([(0, 4), (20, 4), (23, 12), (32, 12), (35, 5), (35, -8)], (0, 650, Z), (0, 0, 1), 14), last=0)
    part('Cylinder02__cap', 'Steel', turned([(40, -20), (40, 10), (48, 12), (48, 24), (38, 34), (0, 36)], (0, 1504, 2618), (0, 1, 0), 14), last=2)

    # ================= wings, lamps on their arms, steps
    for s, fr, re, lamp, board in ((1, 'Loft17', 'Loft18', 'light04', 'Box45'), (-1, 'Loft16', 'Loft07', 'light01', 'Box30')):
        k = 'LxR'[s + 1]
        m = a((s, 1, 1))
        W = c.wing(lod(26, 13, 8, 6), lod(13, 7, 5, 4))
        part(fr + '__wing', 'Paint', shell(W * m, 4))
        part(fr + '__bead', 'Paint', rod(c.wing(lod(26, 13, 8, 6), 9)[:, 0] * m, 7, 4), last=0)
        part(re + '__wing', 'Paint', shell(c.rear_wing(lod(25, 12, 7, 6), lod(9, 6, 4, 4)) * m, 4))
        part(re + '__bead', 'Paint', rod(c.rear_wing(lod(25, 12, 8, 6), 8)[:, 0] * m, 7, 4), last=0)
        # the sheet between wing, bonnet and frame
        q = c.wing(lod(20, 12, 8, 6), 9)[:, -1]
        foot = []
        for p in q:
            z = float(np.clip(p[2], 1560, 2596))
            foot.append((min(c.side_x(z, 1000) - 13, 516), min(float(np.interp(z, c.BODY[:, 0], c.BODY[:, 5])) + 14, p[1] - 8), z))
        part(fr + '__apron', 'Paint', sheet([[(s * (p[0] + 7), p[1] - 1, p[2]) for p in q], [(s * p[0], p[1], p[2]) for p in foot]], 4), last=3)
        hang = [p for p in foot if p[1] > 780 and 1640 < p[2] < 2590]
        if len(hang) > 1:
            part(fr + '__inner', 'Chassis', sheet([[(s * p[0], p[1], p[2]) for p in hang], [(s * 396, 610, p[2]) for p in hang]], 4), last=2)
        # the step under the door: tread plate in front, a tool chest on its rear half
        part(fr + '__step', 'Steel', box(*sorted((s * 640, s * 990)), 424, 434, 420, 1562))
        part(fr + '__steprim', 'Paint', *[sbox(s, x0, x0 + 10, 408, 440, 420, 1562) for x0 in (990, 630)], last=2)
        back = c.wing(60, 9)[30:, 7][::-1]                                  # it goes on into the wing's rear end: no daylight between the two
        part(fr + '__stepriser', 'Paint', sheet([[(s * x_, y, z) for z in (424, float(np.interp(y, back[:, 1], back[:, 2])) + 14)]
                                                 for x_, y in ((638, 436), (640, 560), (669, 666), (700, 774))], 5), last=3)
        z_ = np.array((1528, 1600, 1660, 1735))                             # and from its upper edge to the foot of the cowl, where one looks down beside the wing
        part(fr + '__filler', 'Paint', sheet([[(s * x_(z), y_(z), z) for z in z_] for x_, y_ in
                                              ((lambda z: 704, lambda z: 770), (lambda z: min(c.side_x(z, 1000) - 14, 660), lambda z: float(np.interp(z, c.BODY[:, 0], c.BODY[:, 5])) + 16))], 5), last=3)
        part(fr + '__brackets', 'Chassis', *[strip([(s * 410, 690, z), (s * 560, 680, z), (s * 640, 560, z), (s * 650, 418, z), (s * 980, 418, z)], 44, 9, up=(0, 0, 1)) for z in (560, 1370)], last=1)
        part(fr + '__chest', 'Paint', 'box(604,340,272,at=%s)' % pt((s * 816, 572, 736)) + (' | bevel(all,8)' if L == 0 else ''))
        part(fr + '__chestlid', 'Paint', box(*sorted((s * 640, s * 996)), 696, 712, 426, 1046), last=1)
        part(fr + '__chestlatch', 'Steel', *[sbox(s, 984, 1000, 640, 704, z - 14, z + 14) for z in (560, 912)], last=0)
        # the chest under the bed
        part('Box07__box' + k if s < 0 else 'Box53__boxR', 'Paint', 'box(744,410,270,at=%s)' % pt((s * 812, 860, 30)) + (' | bevel(all,8)' if L == 0 else ''))
        fb = 'Box07' if s < 0 else 'Box53'
        part(fb + '__lid', 'Paint', sbox(s, 1017, 1025, 740, 978, -326, 386), last=1)
        part(fb + '__latches', 'Steel', *[sbox(s, 1020, 1034, 930, 1000, z - 14, z + 14) for z in (-200, 260)], last=0)
        part(fb + '__hangers', 'Chassis', *[strip([(s * 980, 720, z), (s * 560, 720, z), (s * 440, 760, z)], 40, 8, up=(0, 0, 1)) for z in (-250, 310)], last=0)
        # the frame that holds a spare wheel below it
        part(fb + '__cradle', 'Chassis', *[rod([(s * 440, 660, z), (s * 470, 424, z), (s * 1000, 424, z), (s * 1012, 440, z), (s * 1012, 724, z)], 13, 6) for z in (-640, -196, 250)],
             rod([(s * 1012, 430, -640), (s * 1012, 430, 250)], 11, 6), last=2)
        part(re + '__stays', 'Chassis', *[rod([(s * 440, 700, z), (s * 560, y, z), (s * 1020, y, z)], 13, 5) for z, y in ((-950, 760), (-1856, 780))], last=1)
        # the headlamps, each on a bent arm that rises from the frame's end
        X_, Y_, Zl = s * c.LAMP[0], c.LAMP[1], c.LAMP[2]
        part(lamp + '__case', 'Paint', turned([(0, -150), (32, -144), (66, -118), (90, -72), (100, -24), (103, 0), (0, 0)], (X_, Y_, Zl), (0, 0, 1), 20))
        part(lamp + '__ring', 'Paint', turned([(103, -12), (110, -10), (111, 8), (104, 16), (95, 16), (95, 4), (103, -12)], (X_, Y_, Zl), (0, 0, 1), 20), last=1)
        part(lamp + '__glass', 'Lens', turned([(0, 20), (50, 17), (96, 8), (96, 1), (0, 1)], (X_, Y_, Zl), (0, 0, 1), 20), last=3)
        part(lamp + '__stalk', 'Paint', rod([(s * 388, 640, 2640), (s * 470, 652, 2690), (s * 560, 700, 2730), (s * 594, 790, 2732), (s * 597, 935, 2690)], 21, 8), last=2)
        # behind the rear wheel: a short board with the lamp, on the left the number
        part(board + '__board', 'Paint', sheet([[(s * x_, y, -2936) for x_ in (596, 900)] for y in (960, 800)], 5), last=3)
        part(board + '__lamp', 'Black', turned([(0, -30), (40, -28), (44, 0), (44, 12), (0, 12)], (s * 660, 884, -2950), (0, 0, -1), 12), last=2)
        part(board + '__tail', 'Red', turned([(36, 9), (34, 18), (20, 24), (0, 26)], (s * 660, 884, -2950), (0, 0, -1), 12), last=2)
    part('SPZtka01__plate', 'Plate', cutter_end([(-900, 810), (-716, 810), (-716, 952), (-900, 952)], -2948, -2943), last=2)
    part('SPZtka00__plate', 'Plate', cutter_end([(-215, c.PLATE[1] - 50), (215, c.PLATE[1] - 50), (215, c.PLATE[1] + 50), (-215, c.PLATE[1] + 50)], c.GUARD[0] + 15, c.GUARD[0] + 19), last=2)
    part('SPZtka00__back', 'Chassis', *[box(x - 12, x + 12, c.PLATE[1] - 96, c.PLATE[1] + 100, c.GUARD[0] + 8, c.GUARD[0] + 14) for x in (-150, 150)], last=1)

    # ================= the bars before the radiator: two uprights, three tubes, arms down to the frame; the tow hooks
    Z, X, Y = c.GUARD
    part('Loft02__uprights', 'Paint', *[rod([(s * X, 596, Z - 40), (s * X, 690, Z - 4), (s * X, 1196, Z - 4), (s * X, 1210, Z - 14)], 20, 8) for s in both])
    part('Loft02__bars', 'Paint', *[rod([(-X - 96, y, Z - 74), (-X - 60, y, Z - 18), (-X, y, Z - 2), (X, y, Z - 2), (X + 60, y, Z - 18), (X + 96, y, Z - 74)] if L < 2 else [(-X - 80, y, Z - 30), (X + 80, y, Z - 30)], 15, 7) for y in Y])
    part('Loft02__sides', 'Paint', *[rod([(s * (X + 96), 1160, Z - 74), (s * (X + 96), 700, Z - 74), (s * (X + 80), 620, Z - 90)], 15, 7) for s in both], last=2)
    part('Box44__hooks', 'Chassis', *[rod([(s * 384, 590, 2660), (s * 384, 582, 2790), (s * 384, 546, 2822), (s * 384, 506, 2800), (s * 384, 504, 2766)], 15, 7) for s in both], last=1)
    part('Box44__crank', 'Chassis', rod([(0, 650, 2640), (0, 650, 2716), (-30, 560, 2730), (-30, 470, 2740), (-120, 470, 2746)], 11, 6), last=1)
    part('Box04__head', 'Chassis', box(-340, 340, 560, 586, 2560, 2690), box(-392, 392, 480, 590, 2676, 2690), last=3)

    # ================= the frame and what hangs on it
    F = c.FRONT_AXLE
    side_ = [(2680, 385, 600), (2380, 385, 604), (1740, 385, 640), (1240, 420, 700), (700, 430, 760), (-2800, 430, 760), (-2940, 430, 760)]
    for s in both:
        k = 'LxR'[s + 1]
        part('Box04__rail' + k, 'Chassis', strip([(s * x, y, z) for z, x, y in side_], 160, 9),
             *[strip([(s * (x - 28), y + d, z) for z, x, y in side_], 9, 64) for d in (76, -76)][:lod(2, 2, 0, 0)], last=2)
        if L > 2:
            part('Box04__rail' + k, 'Chassis', strip([(s * x, y, z) for z, x, y in side_[1::2] + side_[-1:]], 160, 9))
        for frame, X, z0, z1, y0, y1, ax, n in (('Box44', 385, F - 480, F + 500, 530, 420, F, 4), ('Box25', 500, -2060, -740, 660, 560, c.REAR_AXLE, 5)):
            leaves = []
            m = lod(n, 2, 1, 0)
            for i in range(m):
                q = 1 - i / m * 0.82
                zs = [ax + (z - ax) * q for z in (z0, (z0 + ax) / 2, ax, (z1 + ax) / 2, z1)]
                rise = [1, 0.27, 0, 0.27, 1]
                leaves.append(strip([(s * X, y1 + (y0 - y1) * u * q * q - i * 62 / m, z) for z, u in zip(zs, rise)], 62 / m - (1 if m > 2 else 0), 60))
            part(frame + '__spring' + k, 'Chassis', *leaves, last=2)
            part(frame + '__shackles' + k, 'Chassis', *[rod([(s * (X - 44), y, z), (s * (X + 44), y, z)], 19, 8) for z, y in ((z0, y0), (z1, y0))],
                 *[sbox(s, X - 30, X + 30, y0 - 10, 590 if frame == 'Box44' else 690, z - 16, z + 16) for z in (z0, z1)],
                 *[sbox(s, X - 40, X + 40, y1 - 84, y1 + 16, ax + d - 14, ax + d + 14) for d in (-58, 58)], last=0)
    part('Box04__cross', 'Chassis', *[box(-w, w, y - 56, y + 56, z - 36, z + 36) for z, w, y in ((2440, 380, 600), (900, 425, 735), (-60, 428, 760), (-900, 428, 760), (-2120, 428, 760), (-2900, 428, 760))], last=2)
    part('Box04__engine', 'Chassis', 'loft([(0,rect2d(250,150,r=30,segs=1)),(300,rect2d(280,210,r=30,segs=1)),(700,rect2d(280,190,r=30,segs=1)),(760,rect2d(330,330,r=120,segs=1)),(860,rect2d(330,330,r=120,segs=1)),(1000,rect2d(210,230,r=40,segs=1)),(1220,rect2d(180,200,r=40,segs=1)),(1260,rect2d(90,90,r=30,segs=1))]) | rot(0,-90,0) | move%s' % pt((0, 590, 2300)) if L < 2 else box(-140, 140, 500, 700, 1080, 2300), last=2)
    part('Box04__block', 'Chassis', box(-170, 170, 690, 1180, 1740, 2380), last=1)
    # the exhaust: along under the left step
    part('Box04__exhaust', 'Chassis', rod([(-200, 900, 2000), (-250, 560, 1900), (-300, 430, 1700), (-520, 384, 1560), (-700, 374, 1480)], 24, 8),
         rod([(-700, 374, 850), (-700, 372, 400), (-700, 380, -560), (-740, 440, -700)], 20, 7), last=1)
    part('Box04__silencer', 'Chassis', turned([(0, 0), (56, 6), (62, 20), (62, 620), (56, 634), (0, 640)], (-700, 374, 850), (0, 0, 1), 12), last=2)
    # the petrol tank, between the frame's rails behind the cab
    part('Box04__tank', 'Paint', 'extrude2d(rect2d(430,330,r=60,segs=%d),0,620) | rot(90,0,90) | move%s' % (lod(4, 2, 1, 1), pt((-640, 556, -560))), last=3)
    part('Box04__tankstraps', 'Steel', *['extrude2d(rect2d(440,340,r=64,segs=%d),0,36) | rot(90,0,90) | move%s' % (lod(4, 2, 1, 1), pt((-640, 556, z))) for z in (-440, -76)], last=1)
    part('Prism02__shaft', 'Chassis', rod([(0, 560, 1060), (0, 545, -60)], 42, 10), rod([(0, 545, -60), (0, 470, c.REAR_AXLE + 200)], 42, 10),
         *[turned([(0, -44), (62, -34), (62, 34), (0, 44)], p, (0, 0, 1), 8) for p in ((0, 560, 1040), (0, 545, -60), (0, 472, c.REAR_AXLE + 230))], last=2)
    part('Prism02__hanger', 'Chassis', box(-120, 120, 610, 704, -88, -32), box(-90, 90, 470, 620, -78, -42), last=0)
    part('AXIS00__beam', 'Chassis', strip([(x, y, F) for x, y in ((-800, 465), (-740, 465), (-680, 462), (-600, 392), (-352, 372), (352, 372), (600, 392), (680, 462), (740, 465), (800, 465))], 76, 58), last=2)
    part('AXIS00__steering', 'Chassis', rod([(-680, 420, F - 156), (680, 420, F - 156)], 17, 7), *[rod([(s * 680, 420, F - 156), (s * 715, 440, F - 16)], 20, 7) for s in both],
         rod([(400, 560, F - 316), (470, 450, F - 236), (680, 440, F - 106)], 16, 7), last=1)
    part('AXIS01__tube', 'Chassis', rod([(x, 465, c.REAR_AXLE) for x in (-800, -330, 330, 800)], 58, 10), last=2)
    part('AXIS01__case', 'Chassis', turned([(0, -178), (90, -170), (166, -96), (188, 0), (166, 84), (92, 150), (70, 230), (0, 230)], (0, 465, c.REAR_AXLE), (0, 0, 1), 18), last=2)
    part('Box04__hitch', 'Steel', box(-110, 110, 690, 830, -2956, -2940), rod([(0, 760, -2950), (0, 760, -3000)], 34, 10), rod([(0, 796, -3000), (0, 812, -3050), (0, 760, -3076), (0, 708, -3046), (0, 722, -3004)], 17, 7), last=1)

    # ================= the bed: floor, seven boards high, irons, the tailboard with its three panels
    z0, z1 = c.BED
    X, FLOOR, TOP, n = c.WIDE, c.FLOOR, c.TOP, c.ROWS
    high = TOP - FLOOR - 4
    part('Box06__floor', 'Wood', sheet([[(x, FLOOR - 13, z) for x in np.linspace(-X + 30, X - 30, lod(8, 5, 3, 2))] for z in np.linspace(z0 + 30, z1 - 30, lod(10, 6, 4, 2))], 26))
    part('Box06__edge', 'Wood', *[beam((s * (X - 22), FLOOR - 42, z0 + 2), (s * (X - 22), FLOOR - 42, z1), 40, 78, lod(2, 2, 1, 1)) for s in both],
         *[beam((-X + 42, FLOOR - 42, z), (X - 42, FLOOR - 42, z), 36, 78) for z in (z1 - 18, z0 + 20)])
    m = lod(n, 1, 1, 1)
    long_ = lod(2, 2, 1, 1)

    def planks(p, q):
        """The boards above each other, from p to q (x, z)."""
        return [beam((p[0], FLOOR + 4 + high * (i + 0.5) / m, p[1]), (q[0], FLOOR + 4 + high * (i + 0.5) / m, q[1]), 30 if m > 1 else 28, high / m - (5 if m > 1 else 0), long_) for i in range(m)]

    def joints(p, q):
        """What keeps the daylight out between them."""
        u = (a(q, float) - p) / np.linalg.norm(a(q, float) - p) * 14
        return [beam((p[0] + u[0], FLOOR + 4 + high * i / n, p[1] + u[1]), (q[0] - u[0], FLOOR + 4 + high * i / n, q[1] - u[1]), 8, 9) for i in range(1, n)]
    sides_ = [((s * (X - 15), z0 + 40), (s * (X - 15), z1 - 4)) for s in both]
    front = ((-X + 32, z1 - 15), (X - 32, z1 - 15))
    back = ((-X + 6, z0 + 15), (X - 6, z0 + 15))
    part('Box06__sides', 'Wood', *[x for p, q in sides_ for x in planks(p, q)])
    part('Box06__front', 'Wood', *planks(*front))
    part('Box06__boards', 'Wood', *planks(*back))
    part('Box06__joints', 'Wood', *[x for p, q in sides_ + [front, back] for x in joints(p, q)], last=0)
    # irons: each goes round the floor's edge and up the boards; on top an angle iron; sockets for the hoops
    part('Box06__irons', 'Steel', *[strip([(s * (X + d), y, z) for y, d in ((FLOOR - 120, 6), (FLOOR - 40, 6), (FLOOR + 300, 6), (TOP - 4, 6))], 44, 12, up=(0, 0, 1)) for s in both for z in c.POSTS], last=2)
    part('Box06__sockets', 'Steel', *[turned([(0, 0), (17, 0), (17, 40), (0, 40)], (s * (X + 24), y, z), (0, 1, 0), 8) for s in both for z in c.POSTS[1:4] for y in (FLOOR + 330, TOP - 60)], last=0)
    part('Box06__ribs', 'Steel', *[strip([(s * (X - 34), y, z) for y in (FLOOR + 6, TOP - 6)], 44, 9, up=(0, 0, 1)) for s in both for z in c.POSTS[1:4]], last=1)
    part('Box06__rail', 'Steel', *[beam((s * (X - 15), TOP + 3, z0 + 6), (s * (X - 15), TOP + 3, z1), 40, 7, 1) for s in both], beam((-X + 36, TOP + 3, z1 - 15), (X - 36, TOP + 3, z1 - 15), 40, 7, 1), last=2)
    part('Box06__hooks', 'Steel', *[rod([(s * (X + 2), y, z), (s * (X + 26), y - 4, z), (s * (X + 30), y + 18, z)], 6, 5) for s in both for y in (TOP - 50,) for z in np.linspace(z0 + 420, z1 - 420, 4)], last=0)
    # the tailboard's frame: a border and two uprights that stand out, each with its hinge and a latch; two reflectors
    zb = z0 - 11
    bars = [(-X + 4, X - 4, TOP - 52, TOP), (-X + 4, X - 4, FLOOR - 56, FLOOR + 8)] + [(x - 34, x + 34, FLOOR + 8, TOP - 52) for x in (-X + 44, -344, 344, X - 44)]
    part('Box06__tailframe', 'Wood', *[box(x0, x1, y0_, y1_, zb, z0 + 2) for x0, x1, y0_, y1_ in bars], last=3)
    hinge_x = (-X + 84, -344, 344, X - 84)
    part('Box06__tailirons', 'Steel', *[box(x - 20, x + 20, FLOOR - 50, FLOOR + 190, zb - 8, zb) for x in hinge_x], *[rod([(x - 62, FLOOR - 30, zb - 14), (x + 62, FLOOR - 30, zb - 14)], 13, 6) for x in hinge_x][:lod(4, 0, 0, 0)], last=2)
    part('Box06__taillatches', 'Steel', *[x for s in both for x in (rod([(s * (X + 2), TOP - 190, z0 + 30), (s * (X + 18), TOP - 190, z0 - 22), (s * (X + 10), TOP - 60, z0 - 30)], 10, 6),
                                                                 turned([(22, 0), (22, 12), (0, 16)], (s * (X + 1), TOP - 190, z0 + 30), (s, 0, 0), 8))], last=0)
    part('Box06__reflectors', 'Red', *[turned([(0, 10), (34, 8), (40, 0)], (s * 790, FLOOR + 150, z0), (0, 0, -1), 14) for s in both], last=1)
    part('Box46__bearers', 'Wood', *[beam((s * 430, 905, z0 + 40), (s * 430, 905, z1 - 20), 70, 126, 1) for s in both], last=2)
    part('Box46__clamps', 'Chassis', *[sbox(s, 440, 474, 700, 900, z - 24, z + 24) for s in both for z in (250, -900, -2060, -2760)], last=0)
    part('Box25__cross', 'Wood', *[beam((-X + 30, 996, z), (X - 30, 996, z), 80, 56, 1) for z in (330, -428, -900, -1900, -2480, -2860)], last=2)
    part('Box25__straps', 'Steel', *[rod([(s * 470, 820, z), (s * 990, 972, z)], 14, 6) for s in both for z in (-900, -1900, -2480)], last=0)
    # a hoop for the canvas stands in the first sockets; the others lie on the bed
    u = np.radians(np.linspace(0, 90, lod(9, 6, 4, 3)))
    half = [(X + 24, TOP - 320), (X + 24, 2160)] + [(X + 24 - 330 + 330 * np.cos(v), 2160 + 260 * np.sin(v)) for v in u[1:]]
    hoop = [(x, y, c.POSTS[0]) for x, y in half] + [(0, 2470, c.POSTS[0])] + [(-x, y, c.POSTS[0]) for x, y in half[::-1]]
    part('Box06__hoop', 'Steel', rod(hoop, 15, 7), last=2)
    part('Box06__clips', 'Steel', *[turned([(0, 0), (16, 0), (20, 14), (20, 26), (0, 26)], (x, y + 12, c.POSTS[0]), (0, 1, 0), 6) for x, y in ((-640, 2420), (-420, 2444), (-210, 2461), (0, 2470), (210, 2461), (420, 2444), (640, 2420))], last=0)

    # ---- on the bed: crates with the gun's strips, one with its lid off, petrol cans
    crates = [(-790, 250, 0), (-330, 262, 0), (-780, 240, 1)]
    for i, (x, z, up) in enumerate(crates):
        y = FLOOR + up * 236
        w, d, t_ = 205, 150, 226
        part('Box06__crate%s' % 'abc'[i], 'Crate', box(x - w, x + w, y + 2, y + t_, z - d, z + d) + (' | bevel(all,4)' if L == 0 else ''), last=3)
        part('Box06__crateiron%s' % 'abc'[i], 'Steel', *[box(x + s * (w - 60) - 14, x + s * (w - 60) + 14, y + 4, y + t_ + 4, z - d - 4, z + d + 4) for s in both], last=1)
        part('Box06__cratehandle%s' % 'abc'[i], 'Steel', *[rod([(x + s * w, y + 130, z - 60), (x + s * (w + 22), y + 112, z - 50), (x + s * (w + 22), y + 112, z + 50), (x + s * w, y + 130, z + 60)], 7, 5) for s in both], last=0)
    for i, x in enumerate((20, 190)):
        part('Box06__can%s' % 'ab'[i], 'Mount', box(x - 72, x + 72, FLOOR + 2, FLOOR + 400, 90, 400) + (' | bevel(all,18)' if L == 0 else ''), last=2)
        part('Box06__canneck%s' % 'ab'[i], 'Steel', turned([(30, -6), (30, 22), (36, 22), (36, 38), (0, 40)], (x, FLOOR + 400, 150), (0, 1, 0), 10), rod([(x, FLOOR + 398, 200), (x, FLOOR + 436, 215), (x, FLOOR + 436, 330), (x, FLOOR + 398, 345)], 9, 6), last=1)

    # ================= inside the cab: floor, firewall, dashboard
    part('telo__floor', 'Floor', sheet([[(x * w, y, z) for x in lod((-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 1), (-1, 1))] for z, y, w in ((504, 842, 690), (580, 842, 766), (1400, 842, 750), (1500, 900, 735), (1652, 1040, 616))], 6))
    part('telo__firewall', 'Black', sheet([[(x * w, y, 1654) for x in (-1, 0, 1)] for y, w in ((1030, 616), (1440, 616), (1490, 200))], 6), last=3)
    part('Box08__tunnel', 'Inside', 'loft([(0,rect2d(250,330,r=60,segs=2)),(280,rect2d(270,430,r=70,segs=2)),(590,rect2d(330,620,r=80,segs=2))]) | rot(0,90,0) | move%s' % pt((0, U + 700, 1060)) if L < 1 else box(-140, 140, U + 700, U + 920, 1060, 1640), last=2)
    part('Box08__plate', 'Steel', inside(box(-86, 86, 862, 872, 1330, 1470)), last=0)
    part('palubka__panel', 'Inside', sheet([[(x * w, y, z) for x in lod((-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 1), (-1, 1))] for y, z, w in lod(
        ((1500, 1538, 716), (1496, 1486, 722), (1480, 1470, 724), (1318, 1478, 728), (1306, 1500, 726)), *[((1500, 1538, 716), (1484, 1472, 722), (1312, 1482, 726))] * 2, ((1500, 1538, 716), (1312, 1478, 726)))], lod(9, 11, 15, 19)), last=3)
    part('palubka__cluster', 'Dial', *[dashed(turned([(0, 10), (r - 5, 10), (r - 4, 15), (r, 15), (r + 1, -4)], (x, y, 1579), (0, 0, -1), 16)) for x, y, r in ((300, 1270, 52), (440, 1270, 52), (190, 1270, 30))], last=0)
    part('palubka__knobs', 'Black', *[dashed(turned([(4, -4), (4, 20), (12, 22), (11, 32), (0, 34)], (x, y, 1584), (0, 0, -1), 6, exactly=6)) for x, y in ((100, 1300), (100, 1235), (40, 1300), (40, 1235))], last=0)
    part('palubka__grab', 'Black', dashed(rod([(-560, 1296, 1584), (-560, 1296, 1544), (-300, 1296, 1544), (-300, 1296, 1584)], 9, 6)), last=0)
    part('palubka__column', 'Black', inside(rod([(375, 1396, 1466), (375, 1230, 1830), (375, 1206, 1882)], 24, 10)), last=1)
    part('palubka__bracket', 'Black', box(316, 434, 1436, 1456, 1430, 1480), last=0)
    part('sajtr__lever', 'Steel', inside(rod([(-10, 860, 1400), (-14, 1000, 1396), (30, 1130, 1370), (44, 1206, 1352)], 9, 7)), inside(rod([(86, 850, 1360), (90, 1000, 1330), (94, 1090, 1300)], 11, 7)), last=1)
    part('sajtr__knob', 'Black', inside('sphere(25,segs=%d,rings=%d) | move%s' % (seg(12), 7, pt((45, 1218, 1349)))), inside(rod([(94, 1080, 1303), (97, 1160, 1277)], 15, 8)), last=1)
    part('sajtr__boot', 'Rubber', inside(turned([(62, -6), (56, 6), (44, 12), (42, 22), (28, 28), (14, 56), (0, 58)], (-8, 866, 1400), (0, 1, 0), 12)), last=0)
    for name, x in (('pedals', 240), ('pedals04', 420), ('pedals03', 530)):
        part(name + '__arm', 'Black', inside(rod([(x, 840, 1880), (x, 790, 1800), (x, 850, 1716)], 10, 6)), inside('box(16,72,84,at=(0,0,0)) | bevel(all,3) | rot(0,-38,0) | move%s' % pt((x, 862, 1706)) if L == 0 else box(x - 36, x + 36, 826, 896, 1692, 1716)), last=1)

    # ---- two seats: leather cushions with pipes, on a wooden box
    def pad(prof, x0, x1, pipes):
        """A cushion: the outline (z, y) drawn out from x0 to x1, with pipes sewn in at the near level."""
        if L > 1:
            return 'side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in prof), f(-x1), f(-x0))
        n = pipes * 3 + 1 if L == 0 else 5
        P = a(prof, float)
        mid = P.mean(0)
        rows = []
        for u in np.linspace(0, 1, n):
            r = 1 - 0.024 * abs(np.cos(u * pipes * np.pi)) ** 3 if L == 0 else 1.0
            q = mid + (P - mid) * r * (1 - 0.16 * abs(2 * u - 1) ** 14)
            rows.append([(x0 + (x1 - x0) * u, y, z) for z, y in q])
        return 'sheet([%s],t=1,closed=true)' % ','.join(pts(r) for r in rows)
    cushion = [(772, 940), (770, 1006), (800, 1026), (960, 1024), (1150, 1034), (1212, 1024), (1232, 990), (1228, 940), (1000, 934)]
    rest = [(792, 1000), (870, 1000), (886, 1040), (872, 1200), (852, 1380), (840, 1440), (815, 1456), (788, 1446), (780, 1300)]
    if L > 1:
        cushion, rest = cushion[::2], rest[::2]
    for name, prof in (('Line03__cushion', cushion), ('Line02__back', rest)):
        prof = prof[::-1]
        for i, (x0, x1) in enumerate(((-690, -40), (40, 690)) if L < 2 else ((-690, 690),)):
            part(name + 'ab'[i], 'Seat', inside(pad(prof, x0, x1, 3)), *[inside('side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in a(prof).mean(0) + (a(prof) - a(prof).mean(0)) * 0.77), f(-x - 1), f(-x + 1))) for x in ((x0 + 6, x1 - 6) if L < 2 else ())], last=2 if i or L > 1 else 3)
    part('Line03__box', 'Inside', inside(box(-690, 690, 714, 938, 780, 1196)), last=2)

    # ================= about their own frames: the wheels (outside to the left) and the steering wheel
    o_ = (-1, 0, 0)
    half = [(260, 70), (286, 88), (326, 98), (386, 99), (432, 88), (448, 66), (450, 22)]
    prof = half + [(r, -w) for r, w in half[::-1]]
    if L:
        small = lod(0, [(258, 70), (300, 92), (398, 96), (452, 82), (464, 60)], [(258, 70), (350, 98), (464, 66)], [(258, 80), (464, 70)])
        prof = small + [(r, -w) for r, w in small[::-1]]
    around = lod(36, 20, 13, 10)

    def tyre_at(off, prof=prof):
        return turned([(r, w + off) for r, w in prof + prof[:1]], (0, 0, 0), o_, exactly=around)

    def rim_at(off, out):
        """The pressed wheel: flange and well."""
        flange = [(262, 74), (280, 82), (283, 76), (258, 58), (250, 30), (250, -40), (283, -76), (262, -74), (244, -36), (244, 30), (262, 74)]
        if L or out:                                                        # (the inner one is hardly seen)
            flange = [(262, 74), (283, 78), (254, 40), (254, -40), (283, -78), (262, -74), (244, -36), (244, 36), (262, 74)]
        return turned([(r, w + off) for r, w in flange], (0, 0, 0), o_, exactly=around)

    def disc_at(off, dish, holes=5, r_=27):
        """dish > 0: the disc bulges out (front), < 0: in (the outer wheel of the rear axle). Round openings in its slope."""
        P = [(247, 0.0), (238, 0.16), (212, 0.62), (176, 0.94), (158, 1.0), (0, 1.0)]
        if L > 1 or not holes:
            P = [(250 if L < 2 else 266, 0.0), (190, 0.82), (160, 1.0), (0, 1.0)]      # far off there is no rim: the disc reaches into the tyre
        if L > 2:
            P = P[:1] + P[2:]
        base = 14 * np.sign(dish)
        face_ = [(r, off + base + dish * d) for r, d in P]
        e = turned(face_[::-1] + [(r, w - 8) for r, w in face_], (0, 0, 0), o_, exactly=lod(30, 16, 13, 10))
        if L == 0 and holes:
            hole = '[%s]' % ','.join('(%s,%s)' % (f(r_ * np.cos(v)), f(202 + r_ * np.sin(v))) for v in np.linspace(0, 2 * np.pi, 12, endpoint=False))
            e += ' | cut(union([%s]))' % ','.join('side(%s,-260,260) | rot(0,%.1f,0)' % (hole, 360 / holes * k + 20) for k in range(holes))
        return e

    def nuts(w, r, n, h=26):
        return [turned([(0, h), (16, h - 5), (17, -2)], (-w, r * np.cos(t), r * np.sin(t)), o_, 6, exactly=6) for t in np.radians(np.arange(n) * 360 / n + 180 / n)]

    part('FWHEEL__tire', 'Rubber', tyre_at(0))
    part('FWHEEL__rim', 'Paint', rim_at(0, 0), last=1)
    part('FWHEEL__disc', 'Paint', disc_at(0, 58, 5, 20))
    part('FWHEEL__hub', 'Paint', turned([(108, 66), (104, 84), (78, 92), (66, 104), (60, 132), (44, 142), (0, 144)], (0, 0, 0), o_, 14), last=1)
    part('FWHEEL__nuts', 'Steel', *nuts(72, 130, 8), last=0)
    part('DRUM__drum', 'Chassis', turned([(0, -30), (205, -30), (212, -40), (212, -100), (224, -104), (224, -114), (0, -114)], (0, 0, 0), o_, 14), last=1)
    for i, off in ((0, 135), (1, -135)):
        part('RWHEEL__tire' + 'oi'[i], 'Rubber', tyre_at(off, prof if not i or L else half[::2] + [(r, -w) for r, w in half[::-2]]))
        part('RWHEEL__rim' + 'oi'[i], 'Paint', rim_at(off, i), last=1)
    part('RWHEEL__disco', 'Paint', disc_at(135, -100, 5, 30))
    part('RWHEEL__disci', 'Paint', disc_at(-135, 100, 0), last=1)
    part('RWHEEL__hub', 'Paint', turned([(98, 18), (94, 56), (80, 66), (74, 116), (60, 128), (0, 130)], (0, 0, 0), o_, 14), last=2)
    part('RWHEEL__nuts', 'Steel', *nuts(20, 130, 8), last=0)
    part('RWHEEL__drum', 'Chassis', turned([(0, -130), (208, -130), (214, -142), (214, -232), (226, -236), (226, -248), (0, -248)], (0, 0, 0), o_, 14), last=1)
    u = np.linspace(0, 2 * np.pi, lod(32, 20, 12, 8), endpoint=False)
    part('SWHEEL__rim', 'Black', 'sweep(circle2d(13,segs=%d),%s,closed=true)' % (lod(8, 5, 4, 3), pts([(200 * np.sin(t), 200 * np.cos(t), 0) for t in u])))
    part('SWHEEL__spokes', 'Black', *[rod([(r * np.sin(t), r * np.cos(t), z) for r, z in ((26, 34), (80, 28), (150, 8), (198, 0))], 10, 6) for t in np.radians((0, 90, 180, 270))], last=2)
    part('SWHEEL__hub', 'Black', turned([(0, -18), (20, -17), (24, -12), (40, -8), (46, 6), (46, 44), (30, 62), (0, 62)][::-1], (0, 0, 0), (0, 0, 1), 16), last=2)


def a_card(c, flip, s, sheet, lod):
    """The door's inner sheet, a hand's breadth within the outer one."""
    G = np.array([[(c.side_x(z) - 32, y, z) for y in (840, 1462)] for z in np.linspace(872, 1438, lod(5, 3, 2, 2))])
    return sheet(flip(G, s), lod(9, 11, 15, 19))       # (thicker than what build_opel's opened() welds together)
