"""The 20 mm Breda 20/65 Mod. 35 on its turntable, as it stands on the SPA 38R's bed: the list of its parts for Sculta (tools/spa38_source.py explains the axes).

Measured from photographs of five museum guns, scaled by the barrel (1.30 m) and the length over all. The frames below are the game's Opel's with the Flak 38
(tools/opel_flak.py): Box02 stands still, Cylinder03 and Tube01 turn, Loft23 and BARREL02_00 tilt about the trunnions, VIEW02 is the sight as the player sees it.

The real gunner sits behind the gun. At rest its grips would then be in his chest, so he sits a little to the right here, beside them, as the sight's arm stands.
That arm is moved by a rod in reality. The game has nothing that would do so: it stays level for others, and the player, whose eye tilts with the gun, does not see it.
"""
import numpy as np

AXIS = (0.0, 1240.0, -1400.0)                            # about this it turns (the turntable's foot)
PIN = (0.0, 1900.0, -1283.0)                             # about this it tilts
BORE = 2015.0                                            # the barrel's height when level
MUZZLE = PIN[2] + 1317.0
EYE = (330.0, 2216.0, -1450.0)                           # the player's eye
SEAT = (360.0, 1500.0, -2020.0)                          # where the game puts the gunner; the seat's pan is 7 cm lower
GRIPS = {'LWS': (176.0, 1690.0, -1772.0), 'RWS': (452.0, 1800.0, -1730.0)}
CASES = (120.0, 1985.0, PIN[2] - 300.0)                  # where the empty cases leave it, on the right
ROUNDS = 12


def gun(c, L, let, part):
    box, rod, strip, turned, sheet, f, pt, pts, seg = c.box, c.rod, c.strip, c.turned, c.sheet, c.f, c.pt, c.pts, c.seg
    a = np.array
    lod = lambda *v: v[L]                                                   # noqa: E731
    Az, (_, Ty, Tz), By = AXIS[2], PIN, BORE
    both = (1, -1)
    up, ahead, right = (0, 1, 0), (0, 0, 1), (1, 0, 0)

    def sbox(s, x0, x1, *rest):
        return box(*sorted((s * x0, s * x1)), *rest)

    def plate(P, x0, x1):
        """An outline from the side, (Z, Y), as a sheet from X = x0 to x1."""
        return 'side([%s],%s,%s)' % (','.join('(%s,%s)' % (f(z), f(y)) for z, y in P), f(-x1), f(-x0))

    def hole(z, y, r, x0=-600, x1=600):
        return plate([(z + r * np.cos(t), y + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, lod(14, 9, 6, 5), endpoint=False)], x0, x1)

    def holed(e, holes, last=1):
        return e + (' | cut(union([%s]))' % ','.join(hole(*h) for h in holes) if L <= last else '')

    def rim(P, x0, x1, t=6):
        return sheet([[(x, y, z) for z, y in P] for x in (x0, x1)], t)

    def bolt(at, to, r=9, h=7):
        return turned([(0, h), (r, h), (r, -2)], at, to, 6, exactly=6)

    # ================= what stands still: a wooden frame bolted to the bed, three feet, the ring
    F = c.FLOOR
    part('Box02__beams', 'Plank', *[box(s * 300 - 60, s * 300 + 60, F + 1, F + 84, Az - 620, Az + 620) for s in both], *[box(-560, 560, F + 1, F + 76, z - 60, z + 60) for z in (Az - 470, Az + 470)])
    part('Box02__frame_bolts', 'Steel', *[bolt((s * 300, F + 84, Az + z), up, 15, 12) for s in both for z in (-580, -470, 470, 580)], *[bolt((s * 520, F + 76, Az + z), up, 15, 12) for s in both for z in (-470, 470)], last=0)
    ring = [(0, F + 84), (300, F + 84), (318, F + 92), (322, F + 120), (296, F + 128), (286, F + 168), (300, F + 176), (300, F + 188), (0, F + 188)]
    part('Box02__ring', 'Mount', turned([(r, y - F) for r, y in (ring if L < 2 else [ring[0], ring[1], ring[3], ring[7], ring[8]])], (0, F, Az), up, 36))
    for i, t in enumerate(np.radians((0, 120, 240))):                       # the stumps of the legs
        d, q = a((np.sin(t), 0, np.cos(t))), a((np.cos(t), 0, -np.sin(t)))
        foot = lambda r, y, w: [a((0, y, Az)) + d * r + q * w * s for s in (1, -1)]      # noqa: E731
        part('Box02__foot%s' % 'abc'[i], 'Mount', sheet([foot(280, F + 164, 78), foot(380, F + 150, 60), foot(430, F + 112, 52), foot(436, F + 90, 52)], 14),
             strip([a((0, F + 126, Az)) + d * 290, a((0, F + 112, Az)) + d * 424], 62, 14), last=2)
        part('Box02__footpin%s' % 'abc'[i], 'Steel', rod([a((0, F + 128, Az)) + d * 400 + q * s for s in (-74, 74)], 17, 8), last=0)

    # ================= what turns: the table, two side plates, the curved sheets that join them in front
    y0 = F + 190
    table = [(0, y0 - 40), (290, y0 - 40), (290, y0 - 4), (332, y0 - 2), (336, y0 + 6), (336, y0 + 32), (328, y0 + 38), (210, y0 + 44), (200, y0 + 40), (0, y0 + 40)]
    part('Cylinder03__table', 'Mount', turned([(r, y - F) for r, y in (table[3:] if L < 2 else [table[3], table[5], (0, y0 + 40)])] if L else [(r, y - F) for r, y in [(0, y0 - 2)] + table[3:]], (0, F, Az), up, 40))
    Y = y0 + 38
    P = [(-310, Y), (-312, 1352), (-200, 1432), (-96, 1500), (-34, 1590), (0, 1720), (14, 1850), (26, 1930), (62, 1984), (117, 2004), (184, 1990), (262, 1934), (330, 1846), (372, 1740), (388, 1620), (376, 1500), (338, 1390), (272, Y)]
    if L > 1:
        P = [P[i] for i in (0, 1, 3, 5, 7, 9, 11, 13, 15, 17)]
    P = [(Az + z, y) for z, y in P]
    holes = [(Az + 232, 1766, 46), (Az + 318, 1680, 30), (Az + 234, 1600, 56), (Az + 316, 1478, 36), (Az - 20, 1400, 56), (Az - 130, 1386, 42), (Az - 226, 1348, 30), (Az + 62, 1700, 30)]
    X = 168
    for s, k in ((1, 'R'), (-1, 'L')):
        part('Cylinder03__plate' + k, 'Mount', holed(plate(P, *sorted((s * X, s * (X + lod(7, 8, 12, 16))))), holes))
        rear = P[:lod(8, 8, 4, 4)]
        part('Cylinder03__rear' + k, 'Mount', rim(rear, *sorted((s * (X - 2), s * (X + 34)))), last=1)
        web = [(Az + 64, Y), (Az + 84, 1560), (Az + 64, 1700), (Az + 96, 1830)]
        part('Cylinder03__web' + k, 'Mount', rim(web, *sorted((s * (X + 5), s * (X + 40)))), last=1)
        # the front edge turned in, then the whole sheet across below it
        front = P[lod(10, 10, 5, 5):]
        part('Cylinder03__front' + k, 'Mount', rim(front, *sorted((s * 76, s * (X + 4))), t=lod(6, 8, 12, 16)))
        # the trunnion's cover with its catch, a smaller boss beside it
        q = (s * (X + 6), Ty, Tz)
        part('Cylinder03__cover' + k, 'Mount', turned([(96, 0), (96, 10), (86, 14), (84, 34), (74, 40), (0, 40)], q, (s, 0, 0), 24), last=2)
        part('Cylinder03__catch' + k, 'Steel', rod([(s * (X + 52), Ty + 8, Tz - 6), (s * (X + 52), Ty - 52, Tz + 12)], 9, 6), turned([(20, 38), (20, 56), (0, 58)], q, (s, 0, 0), 8), last=0)
        part('Cylinder03__bolts' + k, 'Steel', *[bolt((s * (X + 7), y, Az + z), (s, 0, 0)) for z, y in ((196, 1470), (150, 1440), (196, 1420), (236, 1500), (120, 1540), (300, 1570))], last=0)
        part('Cylinder03__clamp' + k, 'Steel', box(*sorted((s * 200, s * 290)), Y, Y + 22, Az - 120, Az - 70), rod([(s * 246, Y + 22, Az - 94), (s * 246, Y + 62, Az - 94), (s * 246, Y + 66, Az - 150)], 11, 6), last=0)
        part('Cylinder03__handle' + k, 'Mount', rod([(s * 268, Y - 4, Az + 60), (s * 276, Y + 48, Az + 52), (s * 276, Y + 48, Az - 30), (s * 268, Y - 4, Az - 38)], 8, 6), last=0)
    low = [(z, y) for z, y in P if y < 1510 and z > Az + 200]
    part('Cylinder03__bow', 'Mount', rim(low, -78, 78, lod(6, 8, 12, 16)), last=3)
    part('Cylinder03__pinion', 'Mount', turned([(0, -44), (46, -44), (50, -30), (50, 30), (46, 44), (0, 44)], (0, 1470, Tz + 142), right, 14), box(-60, 60, 1400, 1462, Tz + 100, Tz + 190), last=2)
    # the seat on its two tubes, behind and to the right
    sx, sy, sz = SEAT[0], SEAT[1] - 72, SEAT[2]
    part('Cylinder03__seatarm', 'Mount', rod([(150, 1306, Az - 250), (200, 1306, Az - 400), (sx, 1352, sz + 60), (sx, 1362, sz - 130)], 23, 8), rod([(226, 1306, Az - 200), (300, 1320, Az - 400), (sx + 20, 1352, sz + 60)], 18, 7), last=2)
    part('Cylinder03__seatpost', 'Steel', turned([(30, 0), (30, 40), (22, 46), (22, sy - 1362)], (sx, 1352, sz), up, 10), last=1)
    nu, nv = lod(9, 5, 3, 2), lod(8, 5, 3, 2)
    pan = []
    for v in np.linspace(-1, 1, nv):
        half = 172 * (1 - 0.10 * max(v, 0) ** 2 - 0.16 * max(-v, 0) ** 3)
        pan.append([(sx + half * u, sy + 30 * abs(u) ** 2.4 + 22 * max(-v, 0) ** 3 - 16 * max(v, 0) ** 4, sz + 150 * v) for u in np.linspace(-1, 1, nu)])
    part('Cylinder03__seat', 'Mount', sheet(pan, 7))
    rest = []
    for v in np.linspace(0, 1, lod(5, 3, 2, 2)):
        half = 158 * (1 - 0.16 * v ** 4)
        rest.append([(sx + half * u, sy + 120 + 190 * v - 26 * abs(u) ** 3 * v ** 2, sz - 186 - 26 * v + 34 * u * u) for u in np.linspace(-1, 1, nu)])
    part('Cylinder03__rest', 'Mount', sheet(rest, 7))
    part('Cylinder03__reststays', 'Mount', *[strip([(sx + s * 70, sy - 4, sz + 40), (sx + s * 70, sy - 6, sz - 150), (sx + s * 72, sy + 40, sz - 184), (sx + s * 74, sy + 240, sz - 206)], 26, 9, up=(1, 0, 0)) for s in both], last=2)
    part('Cylinder03__treads', 'Mount', rod([(216, Y - 20, Az - 210), (250, 1178, Az - 330), (470, 1178, Az - 330)], 13, 7), last=1)

    # ================= what the gunner has around him: the arm with the sight, two handwheels
    foot = (262.0, Y, Az - 26)
    head = a((330.0, 2250.0, Az - 334))                                      # the sight's middle
    part('Tube01__post', 'Mount', rod([(foot[0], Y, foot[2]), (foot[0] + 4, Y + 250, foot[2] - 6), (foot[0] + 12, Y + 330, foot[2] - 40), (322, 1950, Az - 250), (330, 2030, Az - 300), (330, 2070, Az - 334)], 30, 12), last=3)
    part('Tube01__postfoot', 'Mount', turned([(66, 0), (66, 16), (44, 26), (36, 60), (30, 64)], foot, up, 16), last=1)
    part('Tube01__crank', 'Mount', strip([(214, 1880, Tz + 6), (214, 2010, Tz + 2), (214, 2110, Tz - 4)], 62, 24, up=(0, 0, 1)), turned([(36, -26), (36, 26), (18, 30), (18, -30), (36, -26)], (214, 2120, Tz - 4), right, 14), last=3)
    beam = [(214, 2120, Tz - 4), (232, 2250, Tz - 90), (262, 2354, Tz - 210), (300, 2418, Tz - 330), (322, 2434, Tz - 400), (330, 2414, Tz - 452)]
    part('Tube01__beam', 'Mount', strip(beam if L < 2 else beam[::2] + beam[-1:], 44, 24, up=(0, 0, 1)) if L > 1 else strip(list(c.spline(a(beam, float), lod(12, 7, 4, 4))), 44, 24, up=(0, 0, 1)), last=3)
    part('Tube01__link', 'Steel', rod([(330, 2414, Tz - 452), head + (0, 70, 0)], 15, 7), turned([(26, -24), (26, 24), (0, 26)], (318, 2414, Tz - 452), right, 10), turned([(34, 0), (34, 46), (24, 54), (0, 54)], (330, 2062, Az - 334), up, 12), rod([(330, 2110, Az - 334), head + (0, -66, 0)], 20, 8), last=3)
    hx, hy, hz = head
    part('Tube01__sight', 'Mount', box(hx - 62, hx + 62, hy - 70, hy + 74, hz - 40, hz + 44) + (' | bevel(all,8)' if L == 0 else ''), last=3)
    part('Tube01__telescope', 'Gun', rod([(hx - 30, hy + 22, hz + 120), (hx - 30, hy + 22, hz - 110)], 22, 10), turned([(0, -3), (30, -3), (30, 26), (20, 28), (0, 20)], (hx - 30, hy + 22, hz - 108), (0, 0, -1), 12), last=1)
    part('Tube01__dials', 'Gun', turned([(40, 0), (40, 18), (34, 22), (0, 22)], (hx + 62, hy + 20, hz), right, 16), turned([(30, 0), (30, 22), (0, 24)], (hx - 62, hy - 30, hz), (-1, 0, 0), 14), turned([(26, 0), (26, 30), (0, 32)], (hx + 20, hy + 74, hz), up, 12),
         turned([(18, 0), (18, 34), (0, 36)], (hx + 24, hy - 30, hz - 40), (0, 0, -1), 10), last=0)
    part('Tube01__dialrings', 'Brass', turned([(31, 22), (31, 25), (0, 25)], (hx + 62, hy + 20, hz), right, 14), last=0)
    part('Tube01__bead', 'Gun', rod([(hx + 46, hy + 74, hz + 20), (hx + 46, hy + 150, hz + 20)], 5, 5), c_ring(c, (hx + 46, hy + 190, hz + 20), 40, 4, lod(16, 9, 6, 5)), rod([(hx + 46, hy + 152, hz + 20), (hx + 46, hy + 228, hz + 20)], 2.5, 4), last=1)
    # the traverse: a flat wheel with an upright grip; the elevation: an upright wheel on a shaft to the right wall
    for n, g in GRIPS.items():
        g = a(g)
        if n == 'LWS':
            w = g + (76, -64, 0)
            to, grip, arm = up, [g + (0, -60, 0), g + (0, 58, 0)], rod([w, w + (0, -60, 0), (w[0] + 40, 1420, Az - 300), (236, 1310, Az - 220)], 19, 8)
        else:
            w = g + (-66, 0, 76)
            to, grip, arm = right, [g + (-56, 0, 0), g + (58, 0, 0)], rod([w, (210, w[1], w[2]), (200, w[1] - 90, Az - 120), (190, 1600, Az + 40)], 19, 8)
        R = 96
        part('Tube01__wheel' + n[0], 'Mount', c_ring(c, w, R, 9, lod(24, 14, 8, 6), to), last=3)
        axes = (a((1, 0, 0)), a((0, 0, 1))) if to == up else (a((0, 1, 0)), a((0, 0, 1)))
        part('Tube01__spokes' + n[0], 'Mount', *[rod([w - a(to) * 10 + (axes[0] * np.cos(t) + axes[1] * np.sin(t)) * 16, w + (axes[0] * np.cos(t) + axes[1] * np.sin(t)) * R], 7, 5) for t in np.radians((20, 140, 260))],
             turned([(0, -22), (24, -22), (24, 8), (14, 14), (0, 14)], w, to, 10), last=1)
        part('Tube01__grip' + n[0], 'Black', turned([(0, 0), (13, 0), (16, 24), (14, 70), (17, 108), (0, 114)], grip[0], grip[1] - grip[0], 10), last=1)
        part('Tube01__shaft' + n[0], 'Mount', arm, last=2)

    # ================= what tilts: the cradle below the gun, the toothed arc, the block about the barrel's root
    part('Loft23__rails', 'Mount', *[strip([(s * 92, y, z) for y, z in ((1898, Tz - 640), (1898, Tz + 120))], 44, 30) for s in both], last=3)
    part('Loft23__trough', 'Mount', sheet([[(x, y, z) for x, y in ((-92, 1880), (-70, 1846), (70, 1846), (92, 1880))] for z in (Tz - 560, Tz - 200, Tz + 120)], 8), last=2)
    part('Loft23__cross', 'Mount', *[box(-104, 104, 1866, 1890, z - 18, z + 18) for z in (Tz - 630, Tz - 380)], last=1)
    part('Loft23__pins', 'Steel', rod([(-X - 2, Ty, Tz), (X + 2, Ty, Tz)], 50, 14), last=1)
    part('Loft23__block', 'Mount', 'loft([(0,rect2d(208,190,r=16,segs=1)),(90,rect2d(196,190,r=16,segs=1)),(170,rect2d(124,170,r=20,segs=1))]) | rot(0,90,0) | move%s' % pt((0, 1958, Tz + 30)) if L < 2 else box(-90, 90, 1864, 2052, Tz + 30, Tz + 190), last=3)
    r0, r1 = 392.0, 330.0
    t = np.radians(np.linspace(-4, -100, lod(15, 9, 6, 5)))
    arc = [(Tz + r0 * np.cos(v), Ty + r0 * np.sin(v)) for v in t] + [(Tz + r1 * np.cos(v), Ty + r1 * np.sin(v)) for v in t[::-1]]
    part('Loft23__sector', 'Mount', plate(arc, -13, 13))
    stay = [(Tz + 60, Ty - 30), (Tz + 120, Ty + 6), (Tz + 340, Ty - 22), (Tz + 340, Ty - 60), (Tz + 150, Ty - 62), (Tz + 20, Ty - 150), (Tz - 40, Ty - 340), (Tz - 76, Ty - 330), (Tz - 60, Ty - 180), (Tz - 40, Ty - 30)]
    part('Loft23__sectorarm', 'Mount', plate(stay, -11, 11))
    if L == 0:
        V = np.radians(np.linspace(-5, -99, 46))
        part('Loft23__teeth', 'Steel', *[strip([(0, Ty + (r0 - 2) * np.sin(v), Tz + (r0 - 2) * np.cos(v)), (0, Ty + (r0 + 9) * np.sin(v), Tz + (r0 + 9) * np.cos(v))], 25, 8, up=(1, 0, 0)) for v in V], last=0)
    part('Loft23__tray', 'Mount', sheet([[(x, y, z) for x, y in ((-92, 1960), (-150, 1976), (-250, 1976))] for z in (Tz - 424, Tz - 186)], 6), last=2)

    # ================= the gun itself: it runs back with every shot
    z0, z1 = Tz - 770, Tz + 40
    body = [(-56, 1912), (56, 1912), (64, 1924), (64, 2050), (48, 2084), (22, 2094), (-22, 2094), (-48, 2084), (-64, 2050), (-64, 1924)]
    if L > 1:
        body = [body[i] for i in (0, 1, 3, 5, 6, 8)]
    part('BARREL02_00__body', 'Gun', 'yz([%s],%s,%s)' % (','.join('(%s,%s)' % (f(-x), f(y)) for x, y in body), f(z0), f(z1)))
    part('BARREL02_00__lid', 'Gun', *[strip([(x, 2092, z0 + 30), (x, 2096, z0 + 300), (x, 2092, z1 - 60)], 10, 12) for x in (-26, 26)], box(-34, 34, 2090, 2112, Tz - 430, Tz - 190), box(-20, 20, 2090, 2106, Tz - 110, Tz - 20), last=1)
    part('BARREL02_00__sides', 'Gun', *[sbox(s, 62, 78, 1936, 1958, z0 + 20, z1 - 30) for s in both], *[sbox(s, 62, 72, 2000, 2044, Tz - 720, Tz - 480) for s in both], last=1)
    part('BARREL02_00__feed', 'Gun', box(-128, -60, 1970, 2056, Tz - 430, Tz - 180) + (' | bevel(all,6)' if L == 0 else ''), box(60, 108, 1970, 2040, Tz - 424, Tz - 190) + (' | bevel(all,6)' if L == 0 else ''), last=2)
    part('BARREL02_00__mouth', 'Black', box(-130, -126, 1986, 2040, Tz - 420, Tz - 190), box(106, 110, 1984, 2028, Tz - 414, Tz - 200), last=1)
    part('BARREL02_00__studs', 'Gun', *[turned([(0, 9), (12, 8), (15, 0)], (s * 64, y, z), (s, 0, 0), 8) for s in both for y, z in ((1976, Tz - 100), (2030, Tz - 60), (1980, Tz - 560), (1976, Tz - 740))], last=0)
    part('BARREL02_00__plate', 'Gun', box(-73, 73, 1904, 2090, z0 - 16, z0 + 4), last=2)
    part('BARREL02_00__gripyoke', 'Gun', *[strip([(s * 62, y, z0 - 10), (s * 62, y, z0 - 92)], 20, 16) for s in both for y in (1916, 2064)], last=3)
    part('BARREL02_00__grips', 'Black', *[turned([(0, 0), (22, 0), (24, 8), (19, 26), (21, 74), (19, 122), (24, 140), (22, 148), (0, 148)], (s * 62, 1916, z0 - 92), up, 12) for s in both], last=3)
    part('BARREL02_00__trigger', 'Gun', box(-10, 10, 1950, 2040, z0 - 54, z0 - 14), box(-36, 36, 1986, 2002, z0 - 64, z0 - 50), last=1)
    # the barrel: jacket, the collar that taps the gas, a cone that hides the flash
    tube = [(46, 0), (46, 60), (40, 66), (38, 300), (36, 300), (36, 400), (44, 404), (44, 470), (36, 474), (33, 700), (30, 1100), (30, 1174)]
    if L > 1:
        tube = [(46, 0), (40, 66), (38, 400), (30, 1174)]
    part('BARREL02_00__barrel', 'Gun', turned([(0, 0)] + tube + [(0, 1174)], (0, By, Tz + 30), ahead, lod(18, 18, 18, 20)))
    part('BARREL02_00__cone', 'Gun', turned([(0, 1100), (36, 1100), (37, 1146), (34, 1150), (34, 1160), (30, 1166), (44, 1286), (40, 1287), (20, 1180), (0, 1180)] if L < 2 else [(0, 1120), (34, 1120), (44, 1287), (0, 1270)], (0, By, Tz + 30), ahead, 18))
    part('BARREL02_00__bore', 'Black', turned([(0, 1184), (19, 1184), (0, 1186)], (0, By, Tz + 30), ahead, 12), last=1)
    part('BARREL02_00__collar', 'Gun', box(-26, 26, 1900, 2000, Tz + 436, Tz + 498), box(-18, 18, 1940, 1984, Tz + 380, Tz + 440), last=2)
    part('BARREL02_00__gastube', 'Gun', turned([(0, 0), (34, 0), (34, 40), (29, 46), (29, 400), (33, 404), (33, 470), (20, 478), (20, 560), (24, 562), (24, 590), (0, 594)] if L < 2 else [(0, 0), (30, 0), (28, 480), (0, 594)], (0, 1904, Tz + 30), ahead, 16), last=3)
    part('BARREL02_00__cocking', 'Gun', strip([(-44, 1884, Tz - 60), (-44, 1884, Tz + 400)], 14, 20), rod([(-44, 1884, Tz + 400), (-44, 1820, Tz + 424)], 12, 7), last=1)
    part('BARREL02_00__frontsight', 'Gun', box(-5, 5, By + 30, By + 92, Tz + 1146, Tz + 1174), box(-22, 22, By + 30, By + 44, Tz + 1140, Tz + 1180), *[box(x - 3, x + 3, By + 40, By + 84, Tz + 1150, Tz + 1170) for x in (-19, 19)], last=1)
    part('BARREL02_00__rearsight', 'Gun', plate([(Tz + 10, 2070), (Tz + 30, 2160), (Tz + 90, 2186), (Tz + 130, 2150), (Tz + 140, 2056)], -6, 6), box(-24, 24, 2050, 2076, Tz + 10, Tz + 150), last=2)
    # a strip with its twelve rounds goes in on the left
    y = 2010.0
    x = np.linspace(-96, -96 - 32 * (ROUNDS - 1), ROUNDS)
    part('BARREL02_00__strip', 'Steel', box(-96 - 32 * ROUNDS + 10, -90, y - 16, y - 12, Tz - 400, Tz - 210), *[box(v - 15, v - 13, y - 14, y - 2, Tz - 396, Tz - 250) for v in x[::1]][:lod(12, 0, 0, 0)], last=2)
    if L < 2:
        part('BARREL02_00__cases', 'Brass', *[turned([(0, -2), (12.5, -2), (12.5, 2), (11, 4), (13, 6), (12.6, 116), (10.4, 126), (10.4, 138)] if L == 0 else [(0, 0), (12.6, 0), (11, 138)], (v, y, Tz - 404), ahead, 9, exactly=lod(8, 5, 4, 4)) for v in x[1:]], last=1)
        part('BARREL02_00__shells', 'Mesh', *[turned([(10.2, 138), (10, 160), (7, 186), (3, 204), (0, 205)] if L == 0 else [(10.4, 138), (0, 205)], (v, y, Tz - 404), ahead, 8, exactly=lod(8, 5, 4, 4)) for v in x[1:]], last=1)
    else:
        part('BARREL02_00__cases', 'Brass', box(x[-1] - 14, x[1] + 14, y - 11, y + 11, Tz - 404, Tz - 220), last=2)

    # ================= the player's own sight: a hood with the glass in it, on a stalk from below. Nobody else sees it
    if L == 0:
        ex, ey, ez = EYE
        d = ez + 300
        tube = lambda r0, r1, w, z: turned([(r0, -w), (r1, -w), (r1, w), (r0, w), (r0, -w)], (ex, ey, z), ahead, exactly=32)      # noqa: E731
        part('VIEW02__hood', 'Gun', tube(47, 50, 27, d), tube(47.5, 53, 4, d - 24), tube(47.5, 53, 4, d + 24), last=0)
        part('VIEW02__stalk', 'Mount', box(ex - 15, ex + 15, ey - 120, ey - 50, d - 14, d + 14), box(ex - 46, ex + 46, ey - 250, ey - 112, d - 30, d + 34) + ' | bevel(all,7)',
             turned([(0, 20), (22, 20), (24, 0)], (ex + 46, ey - 170, d), right, 14), turned([(0, 20), (22, 20), (24, 0)], (ex - 46, ey - 150, d), (-1, 0, 0), 14), last=0)
        part('VIEW02__clampscrew', 'Steel', turned([(0, 14), (9, 14), (9, 0)], (ex + 15, ey - 84, d), right, 8), last=0)


def c_ring(c, at, r, thick, n, to=(0, 0, 1)):
    """A round bar bent to a ring of n sides."""
    to = np.array(to, float)
    u = np.array((1.0, 0, 0)) if abs(to[0]) < 0.5 else np.array((0, 1.0, 0))
    v = np.cross(to, u)
    return 'sweep(circle2d(%s,segs=%d),%s,closed=true)' % (c.f(thick), c.seg(8), c.pts([np.array(at) + r * (u * np.cos(t) + v * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]))
