"""The list of parts of the Carro Armato M13/40 (tools/m1340_source.py has its measures and explains the axes; X right, Y above the ground, Z ahead, mm)."""
import numpy as np

from panzer3j_parts import cone, hinge, nut

a_ = np.array
X_, Y_, O_ = (1, 0, 0), (0, 1, 0), (0.0, 0.0, 0.0)
PIPE = (900.0, 1172.0, -1452.0)                          # the exhausts' mouths
UNITS = (822.5, -822.5)                                  # the spring units' middles, along
DOOR = (-258.0, 342.0, 1146.0, 1584.0)                   # in the left side: Z, Y
VISOR = (512.0, 244.0)
LIDS = ((-608.0, -1168.0), (285.0, 715.0))               # the engine's hatches: Z, X
GRID = ((-1508.0, -1938.0), (296.0, 730.0))              # the air gratings: Z, X
BOX = (-995.0, -415.0)                                   # the tool boxes: Z
CONES = ((470.0, -160.0), (-470.0, 90.0))                # the periscopes' caps on the turret's roof: X, Z
ROLLS = {1: ('Cylinder46', 'Cylinder47', 'Cylinder48'), -1: ('Cylinder22', 'Cylinder04', 'Cylinder21')}      # the return rollers' frames, from the front


def rivets(s, L, part, name, P, r=13.0, h=13.0):
    """Pointed heads at the places P [(place, way out)], near by only."""
    if L == 0:
        part(name, 'Paint', *[cone(s, p, n, r, h) for p, n in P])


def along(a, b, n):
    return [a_(a, float) + (a_(b, float) - a_(a, float)) * t for t in (np.arange(n) / (n - 1) if n > 1 else (0.5,))]


def front_plate(s):
    return s.Plate([(-900, s.SILL, s.FOOT), (900, s.SILL, s.FOOT), (900, s.DECK, s.BROW), (-900, s.DECK, s.BROW)], (0, 1300, 6000))


def side_plate(s, k):
    return s.Plate([(k * s.LOW, s.SILL, -300), (k * s.LOW, s.SILL, 900), (k * s.HIGH, s.DECK, 900), (k * s.HIGH, s.DECK, -300)], (k * 6000, 1300, 300))


def slope(s, k):
    """The engine's sloping hatches' plane."""
    return s.Plate([(k * s.RIDGE, s.CREST, -600), (k * s.TUB, s.EAVE, -600), (k * s.TUB, s.EAVE, -1200), (k * s.RIDGE, s.CREST, -1200)], (k * 500, 5000, -900))


def low_deck(s, k):
    return s.Plate([(k * x, float(s.deck_y(x, z)), z) for x, z in ((s.RIDGE, s.WALL[1]), (s.TUB, s.WALL[1]), (s.TUB, s.TAIL))], (k * 500, 5000, -1700))


def normal(P):
    return P.at(0, 0, 1) - P.at(0, 0, 0)


def hull(s, L, part):
    """The hull, the crew's room, the nose, the glacis, the fenders."""
    solid, hull_of, turned, box, rod = s.solid, s.hull_of, s.turned, s.box, s.rod
    lod = lambda *v: v[L]                                                   # noqa: E731
    g = s.glacis_y
    # ---- the crew's room: its right front corner is round
    P, C_, R = [], [], 255.0
    for y in (s.SILL, s.DECK):
        x, zf, zb = s.side_x(y), s.front_z(y), s.back_z(y)
        P += [(-x, y, zf), (-x, y, zb), (x, y, zb), (-s.TAPER, y, zb + s.STERN - s.BACK), (s.TAPER, y, zb + s.STERN - s.BACK)]
        round_ = [(x - R + R * np.sin(q), y, zf - R + R * np.cos(q)) for q in np.linspace(0, np.pi / 2, lod(8, 5, 3, 2))]
        P += round_[::len(round_) - 1]
        C_ += round_
    part('telo__crew', 'Paint', hull_of(P))
    C_.append(tuple(np.mean(C_, 0) - (40, 0, 40)))       # (inside, so that its top is not in the roof's plane twice)
    part('telo__corner', 'Paint', hull_of(C_), last=2)
    # ---- the hull below, the nose, the stern
    part('telo__tub', 'Paint', solid([(1900, s.FLOOR), (1900, g(1900) - 9), (s.FOOT + 20, g(s.FOOT + 20) - 9), (s.FOOT + 20, s.SILL - 12), (-520, s.SILL - 12), (-520, s.RAIL), (s.WALL[1], s.TAILS[0]),
                                          (s.TAIL + 6, s.TAILS[1]), (s.TAIL + 6, 880), (-1975, 880), (-1975, 520), (-1880, s.FLOOR)], -s.TUB, s.TUB, 'side'))
    q = np.radians(np.linspace(s.EDGE, -90, lod(9, 7, 5, 4)))
    part('telo__nose', 'Paint', solid([(1900, g(1900) - 9), *[(s.NOSE[0] + s.ROUND * np.cos(t), s.NOSE[1] + s.ROUND * np.sin(t)) for t in q], (1900, s.FLOOR)], -s.CHEEK, s.CHEEK, 'side'))
    t = 14.0
    part('telo__glacis', 'Paint', solid([(s.FOOT - 10, g(s.FOOT - 10)), s.TIP, (s.TIP[0] + 2, s.TIP[1] - t), (s.FOOT - 10, g(s.FOOT - 10) - t)], -s.CHEEK + 4, s.CHEEK - 4, 'side'))
    part('telo__wings', 'Paint', *[hull_of([(k * x, g(z) - d, z) for x, z in ((s.CHEEK, s.FOOT - 10), (s.LOW - 6, s.FOOT - 10), (s.CHEEK, 1650)) for d in (0, t)]) for k, _ in s.BOTH])
    # ---- the fenders: a domed sheet with a lip round its outer edge, and the wall that closes it towards the glacis
    thick = lod(10.0, 12.0, 16.0, 20.0)
    F = [p for i, p in enumerate(s.FENDER) if L < 2 or i not in (1, 3)]
    for k, name in ((1, 'Loft04'), (-1, 'Loft05')):
        G = []
        for z, y in F:
            drop = np.interp(z, (985, 1100, 2200, 2285, 2325), (70, 98, 98, 76, 13))
            row = [(s.CHEEK + 2, y), (1000, y + 5), (1108, y - 2), (1138, y - 0.18 * drop), (s.OUTER - 5, y - 0.45 * drop), (s.OUTER - 5, y - drop)]
            G.append([(k * x, h, z) for x, h in (row if L < 2 else (row[0], row[2], row[4], row[5]))])
        part(name + '__guard', 'Paint', s.c.sheet(G if k > 0 else [r[::-1] for r in G], thick))
        up = [(z, y - 5) for z, y in F if z > s.FOOT + 30]
        wall = [*up, (s.FOOT + 4, s.fender_y(s.FOOT) - 5), (s.FOOT + 4, g(s.FOOT) - 8), (1900, g(1900) - 8), (2290, g(2290) - 8)]
        slot = [s.c.rounded([(2040, 1040), (2120, 1034), (2120, 1076), (2040, 1082)], 16, 2)] if L == 0 else []
        part(name + '__apron', 'Paint', solid(wall, *sorted((k * (s.CHEEK - 12), k * (s.CHEEK + 2))), 'side', slot))
    # ---- what drives the sprockets, the idlers' arms
    z, y = s.DRIVE
    part('telo__drives', 'Paint', *[turned([(0, s.CHEEK - 30), (236, s.CHEEK - 30), (236, 890), (205, 912), (150, 930), (0, 930)], (0, y, z), (k, 0, 0), 20) for k, _ in s.BOTH], last=2)
    z, y = s.IDLE
    for k, _ in s.BOTH:
        part('telo__idlerarms', 'Paint', box(*sorted((k * (s.TUB - 4), k * (s.TUB + 20))), 486, 700, -1970, -1812), rod([(k * 800, 606, -1905), (k * 872, 590, -1960), (k * 900, y, z)], 52, lod(10, 7, 5, 4)), rod([(k * 880, y, z), (k * 1000, y, z)], 40, lod(10, 7, 5, 4)), last=2)
        part('telo__buffers', 'Paint', turned([(0, s.TUB - 4), (92, s.TUB - 4), (92, s.TUB + 16), (64, s.TUB + 30), (64, 950), (82, 956), (82, 1046), (70, 1056), (0, 1058)], (0, 545, -1690), (k, 0, 0), 16), last=2)
        if L == 0:
            part('telo__armbolts', 'Paint', *[nut(s, (k * (s.TUB + 20), a, b), (k, 0, 0), 15, 12) for a in (512, 674) for b in (-1838, -1944)], nut(s, (k * 1056, 545, -1690), (k, 0, 0), 20, 16))
    # ---- rivets
    F_ = front_plate(s)
    n = normal(F_)
    P = [(F_.on(x=x, y=y), n) for y in (s.SILL + 24, s.DECK - 28) for x in np.linspace(-1010, 240, 8)]
    P += [(F_.on(x=x, y=y), n) for x in (s.STEP - 26, s.STEP + 30) for y in (1210, 1300, 1390, 1480, 1560)] + [(F_.on(x=-s.side_x(y) + 34, y=y), n) for y in (1225, 1330, 1435, 1535)]
    up = a_((0, 1.0, 0.144)) / np.hypot(1, 0.144)
    for z, xs in ((s.FOOT + 30, np.linspace(-1000, 340, 8)), (1462, np.linspace(-905, 800, 10)), (1508, np.linspace(-850, 850, 9)), (1700, (-780, -450, -400, 0, 52, 400, 450, 780)), (1760, (-450, -400, 0, 52, 400, 450))):
        P += [((x, g(z), z), up) for x in xs]
    P += [((k * 838, g(z), z), up) for k, _ in s.BOTH for z in (1900, 2030, 2160)]
    a = np.radians(17)
    P += [((x, s.NOSE[1] + s.ROUND * np.sin(a), s.NOSE[0] + s.ROUND * np.cos(a)), (0, np.sin(a), np.cos(a))) for x in np.linspace(-820, 820, 10)]
    a = np.radians(5)
    P += [((x, s.NOSE[1] + s.ROUND * np.sin(a), s.NOSE[0] + s.ROUND * np.cos(a)), (0, np.sin(a), np.cos(a))) for x in (-838, -782, 782, 838)]
    for k, _ in s.BOTH:
        S = side_plate(s, k)
        n = normal(S)
        P += [(S.on(y=y, z=z), n) for y, zs in ((s.SILL + 22, np.linspace(-310, 1230, 10)), (s.DECK - 26, np.linspace(-300, 1130, 8))) for z in zs]
        P += [(S.on(y=y, z=z), n) for z in (-322, -276) for y in (1190, 1270, 1350, 1430, 1510)]
        P += [(S.on(y=y, z=z), n) for z in ((1130,) if k > 0 else (1170,)) for y in (1200, 1300, 1400, 1500)]
        # the plates that run in behind
        A, B, C_ = [(k * s.side_x(y), y, s.back_z(y)) for y in (s.SILL, s.DECK)], (k * s.TAPER, s.SILL, s.back_z(s.SILL) + s.STERN - s.BACK), (k * s.TAPER, s.DECK, s.back_z(s.DECK) + s.STERN - s.BACK)
        T = s.Plate([*A, C_, B], (k * 3000, 1300, -5000))
        n = normal(T)
        for u in (0.10, 0.90):
            for v in (0.12, 0.31, 0.5, 0.69, 0.88):
                if u < 0.5 or v > 0.3:
                    P.append(((a_(A[0]) * (1 - u) + a_(B) * u) * (1 - v) + (a_(A[1]) * (1 - u) + a_(C_) * u) * v, n))
        # the hull's side: upright strips where its plates meet
        P += [((k * s.TUB, y, z), (k, 0, 0)) for z in (-1395, -1335) for y in (1085, 1160, 1235)] + [((k * s.TUB, s.RAIL - 26, z), (k, 0, 0)) for z in (-1560, -1700, -1840)]
        P += [((k * s.TUB, s.FLOOR + 34, z), (k, 0, 0)) for z in np.linspace(-1800, 1500, 11)]
    rivets(s, L, part, 'telo__rivets', P)


def front(s, L, part):
    """The driver's visor, the twin machine guns, the hatches over the brakes, the hooks, the door."""
    solid, hull_of, turned, box, rod = s.solid, s.hull_of, s.turned, s.box, s.rod
    lod = lambda *v: v[L]                                                   # noqa: E731
    F = front_plate(s)
    n = normal(F)
    # ---- the driver's visor: a plate with round corners, a smaller one on it round the slit; a bent sheet over it against rain
    x, y = s.DRIVER, 1402.0
    part('telo__visor', 'Paint', F.solid(s.rect(F, F.on(x=x, y=y), *VISOR, *((46, lod(3, 2, 0, 0)) if L < 2 else ())), -4, 26), last=2)
    part('telo__visorplate', 'Paint', F.solid(s.rect(F, F.on(x=x, y=s.SLIT + 2), 226, 104), 24, 38), last=1)
    part('telo__visorslit', 'Dark', F.solid(s.rect(F, F.on(x=x, y=s.SLIT), 150, 13), 37, 40), last=1)
    if L < 2:
        t = lod(8, 12)
        out = lambda a, h, d: F.at(*F.uv(F.on(x=x + a, y=h)), d)            # noqa: E731
        for a, b, ha, hb in ((-214, 214, 1572, 1572), (214, 306, 1572, 1510), (-306, -214, 1510, 1572)):
            part('telo__visorhood', 'Paint', hull_of([out(e, h - d * 0.16 + c_, d) for e, h in ((a, ha), (b, hb)) for d in (-3, 104 if h > 1540 else 76) for c_ in (0, t)]))
    rivets(s, L, part, 'telo__visorbolts', [(F.at(*F.uv(F.on(x=x + a, y=s.SLIT + 2 + b)), 38), n) for a, b in ((-92, 32), (92, 32), (-92, -32), (92, -32), (-20, 38), (20, -38))]
           + [(F.at(*F.uv(F.on(x=x + a, y=y + b)), 26), n) for a, b in ((-212, 62), (212, 62), (-212, -46), (212, -46))], 11, 10)
    # ---- the machine guns' mounting: an upright oval flange, a hood, a shelf; the ball with two guns and a sight turns in it
    x, y, z = s.MG
    part('telo__flange', 'Paint', F.solid(s.c.rounded([F.uv(F.on(x=x + a, y=y + b)) for a, b in ((-176, -236), (176, -236), (176, 232), (-176, 232))], 96, lod(4, 3, 1, 0)), -4, 24), last=2)
    at = (x, 0.0, s.front_z(y) + 6)
    part('telo__mghood', 'Paint', turned([(0, y + 118), (152, y + 118), (150, y + 150), (112, y + 186), (0, y + 196)], at, Y_, 20), turned([(0, y - 152), (132, y - 146), (146, y - 118), (0, y - 118)], at, Y_, 20), last=2)
    rivets(s, L, part, 'telo__flangebolts', [(F.at(*F.uv(F.on(x=x + a, y=y + b)), 24), n) for a, b in ((-152, 100), (152, 100), (-154, 0), (154, 0), (-152, -110), (152, -110), (-92, -204), (92, -204), (0, 214))], 14, 13)
    q = np.radians(np.linspace(-72, 72, lod(9, 6, 4, 3)))
    part('BARREL01_00__ball', 'Paint', turned([(0, -124), *[(128 * np.cos(t) ** 0.55, 124 * np.sin(t) / np.sin(q[-1])) for t in q], (0, 124)], s.MG, Y_, lod(20, 18, 16, 14)))
    for a in (-68, 68):
        gun = [(0, 60), (27, 60), (27, 330), (21, 336), (21, 350), (24, 356), (24, 520), (17, 528), (0, 528)]
        part('BARREL01_00__guns', 'Steel', turned(gun if L == 0 else [(0, 60), (26, 60), (23, 526), (0, 528)], (x + a, y - 6, z), (0, 0, 1), 12))
        part('BARREL01_00__muzzles', 'Dark', turned([(0, 520), (9, 520), (9, 529.5), (0, 529.5)], (x + a, y - 6, z), (0, 0, 1), 8), last=0)
    part('BARREL01_00__aim', 'Steel', turned([(0, 60), (20, 60), (20, 236), (15, 240), (0, 240)], (x, y + 22, z), (0, 0, 1), 10), last=1)
    # ---- the two hatches over the brakes, each with a knob to turn
    G = s.Plate([(-800, s.glacis_y(1400), 1400), (800, s.glacis_y(1400), 1400), (800, s.glacis_y(2200), 2200), (-800, s.glacis_y(2200), 2200)], (0, 6000, 2400))
    for X in ((156, 712), (-702, -178)):
        q = [G.uv(G.on(x=a, z=b)) for a, b in ((X[0] - 48, 1958), (X[1] - 48, 1958), (X[1], 2268), (X[0], 2268))]
        part('telo__hatches', 'Paint', G.solid(s.c.rounded(q, 22, lod(2, 1, 0, 0)), -3, lod(7, 9, 9, 9)), last=2)
        if L < 2:
            m = G.on(x=(X[0] + X[1]) / 2, z=2212)
            part('telo__knobs', 'Paint', turned([(0, 2), (30, 2), (30, 12), (13, 17), (12, 30), (22, 40), (25, 50), (20, 62), (0, 68)] if L == 0 else [(0, 2), (22, 2), (22, 62), (0, 66)], m, (0, 1, 0.14), 12))
    # ---- hooks on the nose: the outer ones stand upright, the middle one lies
    N = s.Plate([(-800, s.NOSE[1] + 70, s.NOSE[0] + 362), (800, s.NOSE[1] + 70, s.NOSE[0] + 362), (0, s.NOSE[1] - 90, s.NOSE[0] + 357)], (0, 770, 6000))
    for x in (-648, 0, 648):
        m = N.on(x=x, y=772)
        part('telo__hookplates', 'Paint', N.solid(s.rect(N, m, 138, 142, *((20, 2) if L == 0 else ())), -20, 20), last=2)
        t = np.linspace(-0.5, np.pi + 0.35, lod(8, 5, 4, 4))
        loop = [(x + (0 if x else 44 * np.cos(q)), 772 + (44 * np.cos(q) if x else 0), m[2] + 24 + 52 * np.sin(q)) for q in t]
        part('telo__hooks', 'Paint', rod(loop, 15, lod(8, 6, 4, 4)), last=1)
        rivets(s, L, part, 'telo__hookbolts', [(N.at(*(N.uv(m) + (a, b)), 20), normal(N)) for a in (-48, 48) for b in (-50, 50)], 15, 15)
    # ---- the door in the left side, hinged in front
    S = side_plate(s, -1)
    n = normal(S)
    z0, z1, y0, y1 = DOOR
    q = lambda g_: [S.uv(S.on(y=b, z=a)) for a, b in ((z0 - g_, y0 - g_), (z1 + g_, y0 - g_), (z1 + g_, y1 + g_), (z0 - g_, y1 + g_))]                   # noqa: E731
    part('telo__doorframe', 'Paint', S.solid(s.c.rounded(q(20), 52, lod(3, 2, 0, 0)), -3, lod(6, 8, 0, 0)), last=1)
    part('telo__door', 'Paint', S.solid(s.c.rounded(q(0), 40, lod(3, 2, 0, 0)), -3, lod(17, 18, 16, 0)), last=2)
    if L < 2:
        for h in (y0 + 78, y1 - 78):                                        # its hinges
            part('telo__doorhinges', 'Paint', S.solid(s.rect(S, S.on(y=h, z=z1 + 62), 66, 92, *((16, 2) if L == 0 else ())), -3, 20), rod([S.at(*S.uv(S.on(y=h + d, z=z1 + 12)), 26) for d in (-46, 46)], 15, lod(10, 6, 4, 4)),
                 S.solid(s.rect(S, S.on(y=h, z=z1 - 55), 104, 44), 14, 28))
        m = S.on(y=(y0 + y1) / 2 - 6, z=z0 + 76)
        part('telo__doorhandle', 'Paint', rod([S.at(*(S.uv(m) + (0, b)), d) for b, d in ((-72, 12), (-66, 50), (66, 50), (72, 12))], 9, lod(7, 5, 4, 4)))
        part('telo__ports', 'Dark', S.solid(s.circle(*S.uv(S.on(y=1400, z=96)), 21, lod(12, 8, 6, 4)), 16, 18.5))
        part('telo__ports', 'Dark', side_plate(s, 1).solid(s.circle(*side_plate(s, 1).uv(side_plate(s, 1).on(y=1410, z=250)), 21, lod(12, 8, 6, 4)), -1, 2.5))
    rivets(s, L, part, 'telo__doorbolts', [(S.at(*S.uv(S.on(y=h + a, z=z1 + 62)), 20), n) for h in (y0 + 78, y1 - 78) for a in (-28, 28)] + [(S.at(*S.uv(S.on(y=h, z=z)), 17), n) for h in (1290, 1486) for z in (40, 152)], 12, 11)


def deck(s, L, part):
    """The engine's room: a ridge with sloping hatches, behind it the lower deck with the cooler and its gratings."""
    hull_of, turned, box, rod = s.hull_of, s.turned, s.box, s.rod
    lod = lambda *v: v[L]                                                   # noqa: E731
    fall = (s.WALL[0] - s.WALL[1]) / (s.CREST - s.SPINE[0])
    rw = lambda y: s.WALL[0] - (s.CREST - y) * fall                         # noqa: E731  (the rear wall)
    part('telo__engine', 'Paint', hull_of([(k * x, y, z) for k, _ in s.BOTH for x, y in ((s.RIDGE, s.CREST), (s.TUB, s.EAVE), (s.TUB, s.RAIL)) for z in (-500, rw(y))]))
    part('telo__rear', 'Paint', hull_of([(k * x, y, z) for k, _ in s.BOTH for z, i in ((s.WALL[1] + 20, 0), (s.TAIL, 1)) for x, y in ((s.RIDGE, s.SPINE[i]), (s.TUB, s.TAILS[i]), (s.TUB - 60, s.TAILS[1] - 40))]))
    for k, _ in s.BOTH:
        P, D = slope(s, k), low_deck(s, k)
        (z0, z1), (x0, x1) = LIDS
        q = [P.uv(P.on(x=k * x, z=z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        part('telo__lids', 'Paint', P.solid(s.c.rounded(q, 40, lod(3, 2, 0, 0)), -3, lod(14, 14, 14, 14)), last=2)
        bolts = []
        if L < 2:
            for z in (z0 - 120, z1 + 120):
                part('telo__lidhinges', 'Paint', *hinge(s, L, P, P.on(x=k * (x0 - 8), z=z), 92, 40, bolts))
                # a toggle holds each lid at its outer edge
                at = lambda x, h, z=z: P.at(*P.uv(P.on(x=k * x, z=z)), h)         # noqa: E731
                part('telo__toggles', 'Paint', hull_of([at(x, h, z + d) for d in (-20, 20) for x, h in ((x1 - 58, 12), (x1 - 58, 26), (x1 + 24, 24), (x1 + 24, 40))]), rod([at(x1 + 34, -2), at(x1 + 34, 44)], 12, lod(8, 5, 4, 4)),
                     hull_of([at(x1 + 34 + a, h, z + d) for d in (-46, 46) for a in (-7, 7) for h in (38, 52)]))
            m = P.on(x=k * (x0 + x1) / 2, z=(z0 + z1) / 2)
            part('telo__lidhandles', 'Paint', rod([P.at(*(P.uv(m) + (a, 0)), h) for a, h in ((-76, 8), (-68, 48), (68, 48), (76, 8))], 9, lod(7, 5, 4, 4)))
        part('telo__lidbolts', 'Paint', *bolts, last=0)
        # ---- the gratings: a frame, slats along the tank
        (z0, z1), (x0, x1) = GRID
        on = lambda x, z: D.uv(D.on(x=k * x, z=z))                          # noqa: E731
        quad = lambda a, b, c_, d: [on(a, c_), on(b, c_), on(b, d), on(a, d)]            # noqa: E731
        part('telo__gridfloor', 'Dark', D.solid(quad(x0 + 4, x1 - 4, z0 - 4, z1 + 4), -2, 4), last=1)
        if L < 2:
            part('telo__gridframes', 'Paint', *[D.solid(quad(*e), -2, 26) for e in ((x0 - 22, x0, z0 + 22, z1 - 22), (x1, x1 + 12, z0 + 22, z1 - 22), (x0, x1, z0 + 22, z0), (x0, x1, z1, z1 - 22))])
            m = lod(15, 9)
            w = (x1 - x0) / m
            part('telo__slats', 'Paint', *[D.solid(quad(x0 + w * (i + 0.22), x0 + w * (i + 0.78), z0, z1), 2, 20) for i in range(m)])
        else:
            part('telo__gridflat', 'Paint', D.solid(quad(x0 - 22, x1 + 12, z0 + 22, z1 - 22), -3, 22), last=2)
    # ---- the cooler's cover with the water's cap, a round plate on the ridge
    part('telo__cooler', 'Paint', hull_of([(a * w, y, m + b * d) for a in (-1, 1) for b in (-1, 1) for m in (-1612,) for w, y, d in (((262, 1290, 146), (262, 1420, 146), (238, 1452, 122), (190, 1462, 84)) if L < 2 else ((262, 1290, 146), (230, 1460, 110)))]), last=2)
    part('telo__cap', 'Paint', turned([(0, 1455), (42, 1455), (42, 1478), (72, 1482), (76, 1492), (58, 1508), (28, 1514), (0, 1516)], (84, 0, -1612), Y_, 18), last=1)
    part('telo__ridgelid', 'Paint', turned([(0, s.CREST - 6), (118, s.CREST - 6), (118, s.CREST + 16), (106, s.CREST + 22), (0, s.CREST + 24)], (0, 0, -1232), Y_, 20), last=1)
    up = (0, 1, 0)
    P = [((k * 226, s.CREST, z), up) for k, _ in s.BOTH for z in np.linspace(-640, -1130, 5)] + [((k * 90, s.CREST, z), up) for k, _ in s.BOTH for z in (-600, -1080)]
    back = a_((0, fall, -1.0)) / np.hypot(1, fall)
    P += [((x, y, rw(y)), back) for x, y in ((-210, 1500), (-70, 1500), (70, 1500), (210, 1500), (-400, 1432), (400, 1432), (-590, 1368), (590, 1368), (-724, 1322), (724, 1322), (-420, 1364), (420, 1364))]
    for k, _ in s.BOTH:
        D = low_deck(s, k)
        P += [(D.on(x=k * x, z=z), normal(D)) for x, z in ((755, -1500), (755, -1640), (755, -1780), (755, -1920), (600, -1975), (420, -1975))]
    rivets(s, L, part, 'telo__deckbolts', P, 11, 9)


def rear(s, L, part):
    """The stern: an upright plate under the deck, a slanting one with two flaps, the rear plate with the starter's boss and the towing hook."""
    solid, hull_of, turned, box, rod = s.solid, s.hull_of, s.turned, s.box, s.rod
    lod = lambda *v: v[L]                                                   # noqa: E731
    W = s.STERNPOST
    part('telo__sternplate', 'Paint', solid([(-1860, s.FLOOR), s.HEM, s.SKIRT, s.LEDGE, (-1860, s.LEDGE[1])], -W, W, 'side'))
    part('telo__sternsides', 'Paint', *[solid([(-1990, 1186), (s.TAIL - 1, 1186), (-2078, 906), (-1990, 872)], *sorted((k * (W - 4), k * (s.TUB + 2))), 'side') for k, _ in s.BOTH])
    edge = [(x, y) for x, y in ((-s.TUB - 4, s.TAILS[1]), (-s.RIDGE, s.SPINE[1]), (s.RIDGE, s.SPINE[1]), (s.TUB + 4, s.TAILS[1]))]
    part('Box01__strip', 'Paint', *[hull_of([(x, y + h, z) for x, y in e for h in (-7, 9) for z in (s.TAIL + 30, s.TAIL - 26)]) for e in zip(edge, edge[1:])], last=2)
    K = s.Plate([(-W, s.LEDGE[1], s.LEDGE[0]), (W, s.LEDGE[1], s.LEDGE[0]), (W, s.SKIRT[1], s.SKIRT[0]), (-W, s.SKIRT[1], s.SKIRT[0])], (0, 5000, -6000))
    bolts = []
    for k, _ in s.BOTH:
        q = [K.uv(K.on(x=k * x, y=y)) for x, y in ((12, s.LEDGE[1] - 12), (W - 24, s.LEDGE[1] - 12), (W - 24, s.SKIRT[1] + 14), (12, s.SKIRT[1] + 14))]
        part('Box01__flaps', 'Paint', K.solid(q, -3, 12), last=1)
        if L < 2:
            for x in (110, 430):
                m = K.on(x=k * x, y=s.SKIRT[1] + 8)
                part('Box01__flaphinges', 'Paint', *hinge(s, L, K, m, 84, 40, bolts))
            m = K.uv(K.on(x=k * 300, y=(s.LEDGE[1] + s.SKIRT[1]) / 2))
            part('Box01__toggles', 'Paint', rod([K.at(*(m + (0, a)), h) for a, h in ((-52, 20), (62, 34))], 11, lod(7, 5, 4, 4)), rod([K.at(*(m + (a, 62)), 34) for a in (-34, 34)], 9, lod(7, 5, 4, 4)), K.solid(s.rect(K, K.at(*(m + (0, -44))), 46, 40), 8, 26))
    part('Box01__bolts', 'Paint', *bolts, last=0)
    z = lambda y: float(s.rear_z(y))                                        # noqa: E731
    B = s.Plate([(-W, *s.HEM[::-1]), (W, *s.HEM[::-1]), (W, *s.SKIRT[::-1]), (-W, *s.SKIRT[::-1])], (0, 700, -9000))
    n = normal(B)
    m = B.on(x=0, y=815)
    part('telo__starter', 'Paint', turned([(0, -4), (104, -4), (104, 16), (92, 22), (0, 22)], m, n, 20), turned([(0, 20), (58, 20), (58, 62), (50, 68), (0, 68)], m + (0, 22, 0), n, 16), last=1)
    part('telo__starterhole', 'Dark', turned([(0, 66), (20, 66), (20, 70), (0, 70)], m + (0, 22, 0), n, 10), last=0)
    rivets(s, L, part, 'telo__rearbolts', [(m + n * 22 + 82 * a_((np.cos(q), np.sin(q), 0)), n) for q in np.arange(6) * np.pi / 3 + 0.5]
           + [(B.on(x=k * 572, y=y), n) for k, _ in s.BOTH for y in np.linspace(508, 950, 6)] + [(B.on(x=x, y=500), n) for x in (-460, -330, 330, 460)], 13, 12)
    # ---- the towing hook: two brackets, a pin, a shackle
    y = 566.0
    for k, _ in s.BOTH:
        part('Cylinder05__bracket', 'Paint', B.solid(s.c.rounded([B.uv(B.on(x=k * (122 + a), y=y + b)) for a, b in ((-62, -66), (62, -66), (62, 66), (-62, 66))], 26, lod(2, 1, 0, 0)), -4, 20),
             solid([(z(y) - 14, y - 40), (z(y) - 92, y - 34), (z(y) - 100, y), (z(y) - 92, y + 34), (z(y) - 14, y + 40)], *sorted((k * 74, k * 96)), 'side'), last=2)
        rivets(s, L, part, 'Cylinder05__hitchbolts', [(B.at(*B.uv(B.on(x=k * (122 + a), y=y + b)), 20), n) for a, b in ((38, 42), (38, -42), (-38, 44))], 15, 15)
    part('Cylinder05__pin', 'Steel', rod([(-112, y, z(y) - 72), (112, y, z(y) - 72)], 15, lod(10, 6, 5, 4)), last=1)
    t = np.linspace(0, np.pi, lod(8, 5, 4, 4))
    part('Cylinder05__shackle', 'Steel', rod([(-48, y, z(y) - 72), *[(-48 * np.cos(q), y - 62 - 46 * np.sin(q), z(y) - 80) for q in t], (48, y, z(y) - 72)], 15, lod(8, 5, 4, 4)), last=1)


def stowage(s, L, part):
    """Tool boxes, exhausts, the spare wheel, the jack, the number plate, lamps, tools, the step."""
    solid, hull_of, turned, box, rod = s.solid, s.hull_of, s.turned, s.box, s.rod
    lod = lambda *v: v[L]                                                   # noqa: E731
    z0, z1 = BOX
    for k, name in ((1, 'Krabice01'), (-1, 'Krabice03')):
        x0, x1 = s.TUB + 2, 1012.0
        top = lambda x: np.interp(x, (x0, x1), (1282, 1250))                # noqa: B023,E731
        part(name + '__boxes', 'Paint', hull_of([(k * x, y, z) for x in (x0, x1) for y in (1090, top(x) - 8) for z in (z0, z1)]))
        part(name + '__boxlids', 'Paint', hull_of([(k * x, top(x) + h, z) for x in (x0, x1 + 12) for h in (-30 if x > x0 else -8, 6) for z in (z0 - 12, z1 + 12)]), last=2)
        if L < 2:
            for z in (z0 + 130, z1 - 130):
                part(name + '__caselocks', 'Paint', box(*sorted((k * (x1 - 2), k * (x1 + 22))), 1168, 1244, z - 18, z + 18), rod([(k * (x1 + 22), 1180, z - 30), (k * (x1 + 22), 1180, z + 30)], 8, lod(6, 5, 4, 4)))
        # the exhaust: out of the box's rear end, a short drum, a bent pipe
        x, y, z = k * PIPE[0], PIPE[1], PIPE[2]
        part('Mesh03__muffler', 'Muffler', turned([(0, 0), (62, 0), (78, 16), (78, 318), (62, 334), (0, 334)], (x, y, z0 - 356), (0, 0, 1), 18), last=2)
        part('Mesh03__tail', 'Muffler', rod([(x, y, z0 - 340), (x, y, z)], 34, lod(12, 8, 5, 4)), last=2)
        part('Mesh03__mouth', 'Dark', turned([(0, 0), (28, 0), (28, 2), (0, 2)], (x, y, z - 2), (0, 0, 1), 10), last=1)
        part('Mesh03__straps', 'Paint', *[turned([(77, -12), (84, -12), (84, 12), (77, 12)], (x, y, z0 - 190 + a), (0, 0, 1), 18) for a in (-92, 92)], *[box(*sorted((k * (s.TUB - 2), k * (s.TUB + 62))), y - 14, y + 14, z0 - 190 + a - 9, z0 - 190 + a + 9) for a in (-92, 92)], last=1)
    # ---- a spare road wheel leans against the stern, on the right
    way = a_((0.0, 0.42, -0.91))
    way /= np.linalg.norm(way)
    m = a_((408.0, 1196.0, -2080.0))
    wheel(s, L, lambda n, *e, **more: part('Krabice02__' + {'tyres': 'sparetyres', 'inner': 'spareinner', 'dish': 'sparedish'}[n], *e, **more), m - way * s.MIDDLE, way, 20)
    part('Krabice02__sparefar', 'Rubber', turned([(0, 933 - s.MIDDLE), (s.WHEEL, 933 - s.MIDDLE), (s.WHEEL, 76), (0, 76)], m, way, 12), first=2)
    part('Krabice02__spareface', 'Wheel', turned([(0, 70), (120, 70), (116, 82), (0, 86)], m, way, 10), first=2)
    part('Krabice02__sparehub', 'Paint', rod([m - way * 190, m + way * 74], 24, lod(8, 6, 4, 4)), turned([(0, 76), (44, 76), (44, 108), (36, 116), (0, 116)], m, way, 6, 6 if L == 0 else 0), last=1)
    # ---- the jack, upright on the rear plate, on the left
    x, y = -420.0, 590.0
    z = float(s.rear_z(y)) - 62
    part('Line04__jack', 'Paint', turned([(0, 0), (74, 0), (74, 12), (52, 20), (46, 150), (30, 158), (30, 205), (22, 210), (22, 240), (40, 246), (40, 262), (0, 264)], (x, y - 74, z), Y_, 14), last=2)
    if L == 0:
        part('Line04__jackstraps', 'Steel', turned([(47, -11), (52, -11), (52, 11), (47, 11)], (x, y + 20, z), Y_, 12), box(x - 62, x - 46, y + 10, y + 30, z - 6, z + 66), box(x + 46, x + 62, y + 10, y + 30, z - 6, z + 66))
    part('Line04__jackfoot', 'Paint', box(x - 84, x + 84, y - 90, y - 76, z - 72, z + 70), last=1)
    # ---- the number plate
    B = s.Plate([(-600, 470, s.rear_z(470)), (600, 470, s.rear_z(470)), (0, 1000, s.rear_z(1000))], (0, 700, -9000))
    part('Line04__plate', 'Plate', B.solid(s.rect(B, B.on(x=-372, y=884), 236, 168), 8, 16), last=2)
    part('Line04__plateposts', 'Paint', *[turned([(0, -2), (9, -2), (9, 10), (0, 10)], B.on(x=-372 + a, y=884), normal(B), 6) for a in (-80, 80)], last=0)
    # ---- the two lamps at the roof's front corners
    for k, name in ((1, 'Cylinder51'), (-1, 'Cylinder06')):
        x, y, z = k * 1092.0, 1512.0, (1228.0 if k < 0 else 1010.0)
        part(name + '__foot', 'Paint', rod([(k * (s.side_x(y) - 8), y - 20, z - 70), (x, y - 20, z - 62), (x, y, z - 30)], 16, lod(8, 6, 4, 4)), last=1)
        q = np.linspace(0, np.pi / 2, lod(6, 4, 3, 2))
        part(name + '__lamp', 'Paint', turned([(0, -74), *[(78 * np.sin(t), -74 * np.cos(t)) for t in q[1:]], (82, 2), (82, 14), (70, 14), (70, 8), (0, 8)] if L < 2 else [(0, -74), (70, -30), (80, 10), (0, 10)], (x, y, z), (0, 0, 1), 18), last=2)
        part(name + '__lampglass', 'Lens', turned([(0, 4), (70, 4), (66, 14), (0, 22)], (x, y, z), (0, 0, 1), 18), last=1)
    # ---- the step under the door, the aerial's foot
    for z in (-20, 236):
        part('telo__step', 'Paint', rod([(-1070, 1112, z), (-1168, 1104, z), (-1174, 1060, z), (-1174, 812, z)], 11, lod(8, 5, 4, 4)), last=1)
    part('telo__step', 'Paint', rod([(-1174, 812, -20), (-1174, 812, 236)], 13, lod(8, 5, 4, 4)), last=1)
    part('telo__stepsheet', 'Paint', box(-1172, -1160, 968, 1084, -12, 228), last=1)
    part('telo__aerialfoot', 'Paint', turned([(0, s.DECK - 3), (52, s.DECK - 3), (52, s.DECK + 14), (36, s.DECK + 22), (36, s.DECK + 84), (26, s.DECK + 92), (0, s.DECK + 92)], (905, 0, 210), Y_, 14), last=1)
    # ---- shovel and pick on the hull's left side, behind the exhaust
    x = -(s.TUB + 30)
    part('telo__toolhandles', 'Wood', rod([(x, 1078, -1490), (x, 1070, -1945)], 17, lod(8, 6, 4, 4)), rod([(x, 1000, -1420), (x, 992, -1900)], 18, lod(8, 6, 4, 4)), last=2)
    blade = [(-1490, 1072), (-1480, 1168), (-1300, 1172), (-1215, 1086), (-1300, 1002), (-1480, 992)]
    part('telo__shovel', 'Steel', solid([(z, y * 0.62 + 410) for z, y in blade], x - 7, x + 6, 'side'), last=2)
    pick = [(1210, -1392), (1130, -1404), (996, -1388), (870, -1404), (800, -1392)]
    part('telo__pick', 'Steel', *[hull_of([(x + a * 12, y, z + d) for y, z in e for a in (-1, 1) for d in ((-18, 16) if 850 < y < 1180 else (-7, 5))]) for e in zip(pick, pick[1:])], last=1)
    if L == 0:
        part('telo__toolclamps', 'Steel', *[box(-(s.TUB + 52), -(s.TUB - 2), y - 24, y + 24, z - 12, z + 12) for y, z in ((1076, -1610), (1071, -1880), (998, -1540), (994, -1810))])


def turret(s, L, part):
    """The turret: a round rear, flat walls that run in to the front, a round mantlet with three slots; what rises with the gun turns inside it."""
    solid, hull_of, turned, box, rod = s.solid, s.hull_of, s.turned, s.box, s.rod
    lod = lambda *v: v[L]                                                   # noqa: E731
    q = np.linspace(-np.pi / 2, np.pi / 2, lod(25, 15, 9, 7))
    P = [(s.bowl(y) * np.sin(t), y, -s.bowl(y) * np.cos(t)) for y in (s.CHIN, s.ROOF) for t in q]
    P += [(k * s.bowl(y), y, s.SEAM) for k, _ in s.BOTH for y in (s.CHIN, s.ROOF)]
    part('vez__bowl', 'Paint', hull_of(P))               # (by itself: it is shaded round, the walls are flat)
    part('vez__walls', 'Paint', hull_of(s.SHELL))
    part('telo__ring', 'Paint', turned([(0, 1596), (690, 1596), (800, 1640), (800, 1688), (0, 1688)], (0, 0, 0), Y_, 30))
    part('vez__ring', 'Dark', turned([(0, 1664), (772, 1664), (772, 1706), (0, 1706)], (0, 0, 0), Y_, 24), last=1)
    # ---- the mantlet: a part of a cylinder that grows out of the front plate, with a slot for the gun, one for the machine gun, one for the sight
    _, gy, gz = s.GUN
    R, W = s.DRUM, s.SHIELD
    t = np.radians(np.linspace(np.degrees(np.arcsin((s.ROOF + 3 - gy) / R)), -50, lod(13, 9, 6, 4)))
    arc = [(gz + R * np.cos(a), gy + R * np.sin(a)) for a in t]
    drum = solid([(gz - 40, arc[0][1]), *arc, (gz + 60, arc[-1][1])], -W, W, 'side')
    slots = ((0, 58, gy - 124, gy + 130), (-236, 15, gy - 122, gy + 122), (236, 15, gy - 122, gy + 122))
    if L < 2:
        cuts = ''.join(' | cut(%s)' % x for x in [solid(s.c.rounded([(x - w, a), (x + w, a), (x + w, b), (x - w, b)], w - 1, lod(4, 2)), gz + 30, gz + 400, 'end') for x, w, a, b in slots] + [turned([(0, -W + 34), (R - 32, -W + 34), (R - 32, W - 34), (0, W - 34)], (0, gy, gz), X_, lod(28, 20))])
        part('vez__mantlet', 'Paint', drum + cuts)
    else:
        part('vez__mantlet', 'Paint', drum)
    # behind the slots: the drum that carries gun, machine gun and sight
    part('Celo_veze01__drum', 'Paint', turned([(0, -W + 40), (R - 40, -W + 40), (R - 40, W - 40), (0, W - 40)], (0, gy, gz), X_, lod(28, 22, 0, 0)), last=1)
    part('Celo_veze01__sleeve', 'Paint', turned([(0, 180), (76, 180), (76, 240), (66, 247), (0, 247)], (0, gy, gz), (0, 0, 1), 16), last=1)
    part('Celo_veze01__mg', 'Steel', turned([(0, 200), (11, 200), (11, 330), (0, 332)], (-236, gy, gz), (0, 0, 1), 10), last=1)
    part('Celo_veze01__sight', 'Lens', turned([(0, 200), (12, 200), (12, 254), (0, 255)], (236, gy, gz), (0, 0, 1), 10), last=0)
    end = s.MUZZLE - gz
    tube = [(0, 60), (54, 60), (54, 420), (50, 440), (43, end - 30), (43, end), (23.5, end), (23.5, end - 90), (0, end - 90)]
    part('BARREL02_00__tube', 'Paint', turned(tube if L < 2 else [(0, 60), (54, 60), (54, 420), (43, end), (0, end)], (0, gy, gz), (0, 0, 1), lod(18, 24, 24, 24)))
    # ---- the roof: two leaves of a hatch, a raised cover before them, the periscopes' caps, a hook
    r = s.ROOF
    for name, x0, x1 in (('Mesh01', 6, 352), ('Mesh04', -360, -6)):
        o = x0 if abs(x0) > 10 else x1
        P = [(x0 if o == x1 else x1, -136), (o * 0.94, -136), (o, -190), (o * 0.97, -360), (o * 0.66, -492), (x0 if o == x1 else x1, -512)]
        part(name + '__leaves', 'Paint', solid(P, r - 4, r + lod(14, 14, 14, 14), 'flat'), last=2)
        if L < 2:
            x = o * 0.55
            part(name + '__handles', 'Paint', rod([(x, r + 10, -300), (x, r + 44, -292), (x, r + 44, -208), (x, r + 10, -200)], 8, lod(7, 5, 4, 4)))
            part(name + '__knuckles', 'Paint', *[rod([(o * 1.0 + np.sign(o) * 14, r + 16, z - 40), (o * 1.0 + np.sign(o) * 14, r + 16, z + 40)], 14, lod(9, 6, 4, 4)) for z in (-205, -345)],
                 *[box(*sorted((o * 0.86, o + np.sign(o) * 12)), r + 10, r + 24, z - 24, z + 24) for z in (-205, -345)], *[box(*sorted((o + np.sign(o) * 14, o + np.sign(o) * 74)), r - 3, r + 12, z - 30, z + 30) for z in (-205, -345)])
    e = ((8, 0, r - 5), (0, 0, r + 44), (-26, -26, r + 62)) if L < 2 else ((8, 0, r - 5), (-10, -10, r + 58))
    part('poklop__bulge', 'Paint', hull_of([(-140 + a * (196 + w), y, 104 + b * (226 + d)) for a in (-1, 1) for b in (-1, 1) for w, d, y in e]), last=2)
    for name, (x, z) in zip(('Box19', 'Box04'), CONES):
        part(name + '__cones', 'Paint', turned([(0, r + 6), (76, r + 6), (62, r + 88), (50, r + 106), (34, r + 108), (28, r + 96), (0, r + 96)], (x, 0, z), Y_, 18), last=2)
        part(name + '__bases', 'Paint', hull_of([(x + a * w, h, z + b * w) for a in (-1, 1) for b in (-1, 1) for w, h in ((94, r - 4), (94, r + 10), (86, r + 15))]), last=1)
        rivets(s, L, part, name + '__bolts', [((x + a * 76, r + 14, z + b * 76), Y_) for a in (-1, 1) for b in (-1, 1)], 11, 9)
    t = np.linspace(0, np.pi, lod(8, 5, 4, 4))
    part('vez__lift', 'Paint', rod([(196, r + 4 + 112 * np.sin(a), 30 - 92 * np.cos(a)) for a in t], 16, lod(8, 6, 4, 4)), *[box(160, 232, r - 4, r + 12, 30 + b - 34, 30 + b + 34) for b in (-96, 96)], last=1)
    # ---- rivets: along both edges, on both sides of the seams, round the front plate and the pistol ports
    P = []
    for k, _ in s.BOTH:
        A, C_ = s.turret_plate('wall', k), s.turret_plate('corner', k)
        n = normal(A)
        edge = lambda y, d: s.CORNER['seam top'][2] + d                     # noqa: E731
        P += [(A.on(y=y, z=edge(y, 32)), n) for y in (1762, 1900, 2040, 2180)] + [(A.on(y=s.ROOF - 30, z=z), n) for z in (240, 360, 480, 600, 706)] + [(A.on(y=s.CHIN + 32, z=z), n) for z in (240, 360)]
        P += [(A.on(y=y, z=s.brow_z(y) - 34), n) for y in (2150, 2050)] + [(A.on(y=s.CHIN + d + 34, z=480 + z), n) for d, z in ((62, 74), (124, 147), (186, 221))]
        P += [(A.on(y=1972 + a, z=330 + b), n) for a, b in ((74, 0), (34, -82), (34, 82), (-46, -78), (-58, 62), (-92, 0))]
        n = normal(C_)
        P += [(C_.on(y=s.CHIN + d, z=z), n) for d, z in ((26, 620), (26, 740), (26, 860), (110, 850), (200, 846))]
        P += [s.on_bowl(k * q, y) for q in (84,) for y in (1762, 1900, 2040, 2180)]
        part('vez__ports', 'Dark', A.solid(s.c.rounded([A.uv(A.on(y=1972 + a, z=330 + b)) for a, b in ((-15, -36), (-15, 36), (15, 36), (15, -36))], 13, 2), -1, 3), last=0)
    for y, qs in ((s.CHIN + 30, np.linspace(-66, 66, 9)), (s.ROOF - 28, np.linspace(-66, 66, 8))):
        P += [s.on_bowl(q, y) for q in qs]
    F = s.turret_plate('brow')
    n = normal(F)
    P += [(F.on(x=k * (x + e), y=y), n) for k, _ in s.BOTH for x, y, e in ((376, 2216, 0), (396, 2130, 0), (422, 2040, -12), (424, 1950, 6), (420, 1860, 0), (412, 1772, 0))] + [(F.on(x=x, y=1738), n) for x in (-300, -100, 100, 300)]
    rivets(s, L, part, 'vez__rivets', P, 14, 14)


def hulled(C, n):
    """The convex outline round the circles C [(z, y, r)], n points to each: a plate's with round ends."""
    Q = a_([(z + r * np.cos(q), y + r * np.sin(q)) for z, y, r in C for q in np.arange(n) * 2 * np.pi / n])
    Q = Q[np.lexsort(Q.T[::-1])]
    half = []
    for R in (Q, Q[::-1]):
        h = []
        for p in R:
            while len(h) > 1 and np.cross(h[-1] - h[-2], p - h[-2]) <= 1e-6:
                h.pop()
            h.append(p)
        half += h[:-1]
    return [tuple(p) for p in half]


def bogies(s, L, part):
    """On each side two spring units; each carries two pairs of wheels on a rocker with two bowed arms, and a stack of leaves presses their outer ends down."""
    solid, hull_of, turned, box, rod = s.solid, s.hull_of, s.turned, s.box, s.rod
    lod = lambda *v: v[L]                                                   # noqa: E731
    M, A = s.MIDDLE, s.AXLE
    for k, _ in s.BOTH:
        side = lambda P, x0, x1, *h: solid(P, *sorted((k * x0, k * x1)), 'side', *h)           # noqa: B023,E731
        bolts = []
        for zc in UNITS:
            # ---- what is bolted to the hull: a bracket, before it the plate that holds the rocker's pins
            part('telo__brackets', 'Paint', hull_of([(k * x, y, zc + b * d) for b in (-1, 1) for x, y, d in ((s.TUB - 4, 380, 150), (s.TUB - 4, 620, 150), (s.TUB + 26, 400, 130), (s.TUB + 26, 600, 130), (1058, 408, 66), (1058, 520, 66))]), last=2)
            part('telo__rockers', 'Paint', side(hulled([(zc - 107, 440, 62), (zc + 107, 440, 62), (zc, 470, 78)], lod(12, 8, 6, 4)), 1056, 1076), last=2)
            if L < 2:
                part('telo__pivots', 'Paint', *[turned([(0, 1074), (54, 1074), (54, 1092), (42, 1098), (26, 1098), (26, 1092), (0, 1092)] if L == 0 else [(0, 1074), (52, 1074), (50, 1096), (0, 1096)], (0, 440, zc + d), (k, 0, 0), 14) for d in (-107, 107)],
                     turned([(0, 1074), (60, 1074), (58, 1086), (0, 1088)], (0, 470, zc), (k, 0, 0), 16))
            bolts += [nut(s, (k * 1087, 470 + 40 * np.sin(q), zc + 40 * np.cos(q)), (k, 0, 0), 9, 8) for q in np.arange(6) * np.pi / 3]
            # ---- the bowed arms, between the two halves of the wheels
            arm = [(74, 470), (112, 506), (170, 524), (238, 512), (300, 466), (348, 398), (452, 392), (456, 340), (440, 272), (372, 272), (350, 330), (300, 404), (234, 446), (170, 450), (120, 400), (80, 398)]
            arm = arm if L < 2 else [(74, 470), (170, 524), (300, 466), (348, 398), (452, 392), (440, 272), (372, 272), (300, 404), (170, 450), (80, 398)]
            part('telo__arms', 'Paint', *[side([(zc + e * z, y) for z, y in arm], M - 20, M + 20) for e in (-1, 1)], last=1)
            # ---- the leaves with their bolts and plates
            n = lod(7, 1, 1, 1)
            bow = lambda d, y: y - 104 * (d / 440) ** 2                     # noqa: E731
            for i in range(n):
                half, top = (150 + 47 * i, 694 - 15.5 * i) if L == 0 else (432, 694)
                deep = 13.5 if L == 0 else 104.0
                t = np.linspace(-half, half, lod(7, 7, 5, 3))
                low = [(zc + d, bow(d, top) - (deep if L == 0 else 16 + (deep - 16) * max(0, 1 - abs(d) / half) ** 0.7)) for d in t[::-1]]
                part('telo__leaves', 'Paint', side([(zc + d, bow(d, top)) for d in t] + low, M - 46, M + 46), last=2)
            part('telo__stirrups', 'Paint', *[rod([(k * (M + x), 512, zc + d), (k * (M + x), 722, zc + d)], 13, lod(8, 5, 4, 4)) for x in (-62, 62) for d in (-52, 52)], box(*sorted((k * (M - 84), k * (M + 84))), 696, 712, zc - 84, zc + 84), box(*sorted((k * (M - 84), k * (M + 84))), 506, 530, zc - 84, zc + 84), last=1)
            bolts += [nut(s, (k * (M + x), 712, zc + d), Y_, 22, 26) for x in (-62, 62) for d in (-52, 52)]
            for e in (-1, 1):
                z = zc + e * 440
                part('telo__pots', 'Paint', turned([(0, 396), (50, 396), (50, 470), (40, 480), (0, 480)], (k * M, 0, z), Y_, 14), rod([(k * (M - 63), 520, z), (k * (M + 62), 520, z)], 30, lod(10, 7, 5, 4)),
                     *[side([(z - 30, 462), (z + 30, 462), (z + 26, 530), (z - 26, 530)], M + x - 8, M + x + 8) for x in (-52, 52)], last=1)
                bolts += [nut(s, (k * (M + 62), 520, z), (k, 0, 0), 20, 14)] + [nut(s, (k * (M + x), 392, zc + e * 392), Y_, 13, 16) for x in (-10, 10)]
                # ---- a pair of wheels hangs on two plates of three corners, outside and inside
                z = zc + e * 407.5
                half = 200.0 if e * zc > 0 else 200.0
                C = [(z - half, A, 46), (z + half, A, 46), (z, A + 92, 46)]
                out = hulled(C, lod(12, 8, 6, 0)) if L < 3 else []
                if L == 0:
                    part('telo__carriers', 'Paint', side(out, 1092, 1100), side(out, 1100, 1114, [[((p[0] - z) * 0.80 + z, (p[1] - A - 26) * 0.60 + A + 26) for p in hulled(C, 6)]]))
                elif L < 3:
                    part('telo__carriers', 'Paint', side(out, 1092, 1112))
                part('telo__innercarriers', 'Paint', side(hulled(C, 6), 908, 924), last=1)
                part('telo__carrierpins', 'Paint', rod([(k * 916, A + 92, z), (k * 1120, A + 92, z)], 26, lod(8, 6, 4, 4)), last=1)
                bolts += [nut(s, (k * x, y, w), (k, 0, 0), 26, 20) for x, y, w in ((1119, A + 92, z), (1112, A, z - half), (1112, A, z + half))]
        part('telo__bogiebolts', 'Paint', *bolts, last=0)
        # ---- the return rollers, each of two rubber discs
        for name, (z, y) in zip(ROLLS[k], s.ROLLERS):
            R, at, way = s.ROLLER, (0, y, z), (k, 0, 0)
            part(name + '__tyres', 'Rubber', *[turned([(0, x0), (R, x0), (R, x1 - 6), (R - 8, x1), (0, x1)] if L < 2 else [(0, x0), (R, x0), (R, x1), (0, x1)], at, way, 20) for x0, x1 in ((936, 986), (1034, 1086))], last=2)
            part(name + '__arm', 'Paint', turned([(0, s.TUB - 4), (88, s.TUB - 4), (88, s.TUB + 14), (40, s.TUB + 28), (38, 1040), (0, 1040)], at, way, 12), last=1)
            part(name + '__dish', 'Wheel', turned([(0, 1084), (60, 1084), (60, 1094), (30, 1094), (28, 1112), (0, 1114)], at, way, 14), last=1)


def wheel(s, L, part, at, way, n, few=False):
    """A road wheel: two rubber tyres on a cast hub, its outer face a shallow dish with holes (they are painted)."""
    turned = s.turned
    R, r = s.WHEEL, 122.0
    n = (n, 13, 10, 8)[L] if not few else 8
    if L == 0:
        part('tyres', 'Rubber', turned([(0, 1038), (R - 4, 1038), (R, 1044), (R, 1080), (R - 7, 1087), (r, 1087), (r, 1066), (0, 1066)], at, way, 16, n))
        part('dish', 'Wheel', turned([(0, 1060), (r + 2, 1060), (r + 2, 1083), (r - 8, 1083), (r - 16, 1068), (58, 1064), (52, 1090), (0, 1091)], at, way, 16, n))
        part('inner', 'Rubber', turned([(0, 933), (R, 933), (R, 982), (0, 982)], at, way, 16, max(n - 4, 8)))
    elif L == 1:
        part('tyres', 'Rubber', turned([(0, 1038), (R, 1038), (R, 1086), (r, 1086), (r, 1062), (0, 1062)], at, way, 16, n))
        part('dish', 'Wheel', turned([(0, 1060), (r, 1062), (58, 1064), (52, 1090), (0, 1091)] if not few else [(0, 1060), (r, 1062), (50, 1088), (0, 1090)], at, way, 16, n))
        part('inner', 'Rubber', turned([(0, 933), (R, 933), (R, 982), (0, 982)], at, way, 16, 9 if not few else 6))


def wheels(s, L, part):
    """The wheels, each about its axle; X from the tank's middle, for the right hand side."""
    turned, solid, hull_of, rod = s.turned, s.solid, s.hull_of, s.rod
    lod = lambda *v: v[L]                                                   # noqa: E731
    few = L == 1 and getattr(s, 'FEW', False)                               # (the burnt-out tank's: `lighter` in build_panzer3.py)
    if L < 2:
        wheel(s, L, lambda n, *e, **more: part('ROA__' + n, *e, **more), O_, X_, 20, few)
    part('ROA__far', 'Rubber', turned([(0, 933), (s.WHEEL, 933), (s.WHEEL, 1086), (0, 1086)], O_, X_, 16, lod(0, 0, 10, 8)), first=2)

    # ---- the sprocket: two toothed rings, a wide plain disc with a raised rim, rivets, a round cap with a big nut
    r0, r1, many = 338.0, s.SPROCKET, 18
    turn = lambda i, d: np.radians(i * 360 / many + d)                      # noqa: E731
    teeth = lambda *q: [(r * np.sin(turn(i, d)), r * np.cos(turn(i, d))) for i in range(many) for r, d in q]          # noqa: E731
    shape = teeth((r0, -6.0), (r1, -2.0), (r1, 2.0), (r0, 6.0)) if L == 0 else teeth((r0, -6.4), (r1, 0))
    if few:
        part('SPR__disc', 'Wheel', turned([(0, 936), (350, 936), (350, 956), (150, 960), (150, 1060), (350, 1062), (350, 1084), (0, 1084)], O_, X_, 16, 12))
    elif L < 2:
        part('SPR__disc', 'Wheel', solid(shape, 1062, 1082, 'side'))
        part('SPR__ring', 'Wheel', solid(shape, 938, 958, 'side', [s.circle(0, 0, 262, lod(16, 12, 0, 0))]))
        part('SPR__drum', 'Wheel', turned([(0, 928), (160, 928), (268, 936), (268, 962), (190, 972), (160, 990), (160, 1064), (0, 1064)], O_, X_, 16, lod(18, 12, 0, 0)))
    else:
        part('SPR__disc', 'Wheel', turned([(0, 938), (362, 938), (362, 1084), (0, 1084)], O_, X_, 16, lod(0, 0, 16, 11)))
    if L == 0:
        part('SPR__rims', 'Wheel', turned([(292, 1078), (334, 1078), (328, 1104), (302, 1104)], O_, X_, 16, 30))
        part('SPR__ringbolts', 'Wheel', *[cone(s, (1082, 222 * np.cos(q), 222 * np.sin(q)), X_, 17, 10) for q in np.arange(8) * np.pi / 4 + 0.2])
    part('SPR__hub', 'Wheel', turned([(0, 1078), (104, 1078), (104, 1104), (96, 1110), (52, 1116), (0, 1116)], O_, X_, 16, lod(22, 14, 0, 0) if not few else 8), last=1)
    if L == 0:
        part('SPR__nut', 'Wheel', turned([(0, 1112), (44, 1112), (44, 1136), (38, 1142), (0, 1142)], O_, X_, 6, 6))

    # ---- the idler: two discs with six openings, their rims turned over
    R = s.IDLER - 2

    def opening(q, r_in, r_out, a_in, a_out, n):
        P = [(r_in * np.sin(q - a_in), r_in * np.cos(q - a_in)), (r_out * np.sin(q - a_out), r_out * np.cos(q - a_out)), (1.05 * r_out * np.sin(q), 1.05 * r_out * np.cos(q)), (r_out * np.sin(q + a_out), r_out * np.cos(q + a_out)), (r_in * np.sin(q + a_in), r_in * np.cos(q + a_in))]
        return s.c.rounded(P, (14, 26, 60, 26, 14), n) if not few else [P[0], P[1], P[3], P[4]]
    holes = [opening(i * np.pi / 3, 104, 196, 0.24, 0.36, lod(2, 1, 0, 0)) for i in range(6)]
    if L < 2:
        m = 12 if few else lod(30, 20)
        part('IDL__disc', 'Wheel', solid(s.circle(0, 0, R - 6, m), 1054, 1074, 'side', holes), *([solid(s.circle(0, 0, R - 6, m), 946, 964, 'side', holes)] if not few else []))
        part('IDL__rings', 'Wheel', *[turned([(R - 30, x0), (R, x0), (R, x1), (R - 30, x1)], O_, X_, 16, m) for x0, x1 in (((1044, 1086), (936, 976)) if not few else ((936, 1086),))])
    else:
        part('IDL__disc', 'Wheel', turned([(0, 936), (R, 936), (R, 1086), (0, 1086)], O_, X_, 16, lod(0, 0, 14, 10)))
    part('IDL__hub', 'Wheel', turned([(0, 930), (74, 930), (74, 1086), (64, 1096), (44, 1100), (40, 1122), (0, 1124)] if L == 0 else [(0, 930), (72, 930), (70, 1094), (0, 1110)], O_, X_, 16, lod(18, 10, 0, 0) if not few else 7), last=1)
    if L == 0:
        part('IDL__bolts', 'Wheel', *[nut(s, (1096, 56 * np.cos(q), 56 * np.sin(q)), X_, 9, 8) for q in np.arange(6) * np.pi / 3])
