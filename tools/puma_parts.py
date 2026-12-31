"""The list of parts of the Sd.Kfz. 234/2 "Puma" (tools/puma_source.py has its measures and explains the axes; X right, Y up, Z ahead, mm; heights above the ground)."""
import numpy as np

from isu152_parts import disc, shell, strip
from panther_parts import block, loop, tube
from panzer3_parts import raised
from panzer3j_parts import cone, nut
from sdkfz222_kit import belt, can, grab, hinge, out_of, padlock, skin, slab, toggle

a_ = np.array
UP, AHEAD = (0, 1, 0), (0, 0, 1)
RIGHT = {1: 'R', -1: 'L'}
FENDER, BIN, SILENCER, LAMP, SMOKE = {1: 'Mesh21', -1: 'Mesh19'}, {1: 'Mesh20', -1: 'Mesh03'}, {1: 'Cylinder25', -1: 'Cylinder24'}, {1: 'Cylinder32', -1: 'Cylinder33'}, {1: 'dymak08', -1: 'dymak07'}
VISOR = -50.0, 1612.0                                    # the driver's, in the middle: X, Y
SIDEVISOR = 1605.0, 1575.0                               # Y, Z of those beside the driver
REARVISOR = 310.0, 1612.0                                # X, Y of the one in the superstructure's rear plate
AFTVISOR = 1590.0, 40.0                                  # Y, Z of those behind the turret's middle
# the stowage in the fenders: the doors' outlines (Z, Y) and where their locks are
DOORS = ([(1745, 1228), (974, 1388), (966, 1130), (1225, 897), (1475, 897)], [(894, 1395), (417, 1395), (417, 1199), (894, 1199)], [(356, 1395), (-405, 1322), (-405, 1196), (356, 1196)],
         [(-985, 1262), (-1745, 1184), (-1440, 838), (-1250, 838), (-985, 1085)])
LOCKS = ((1085, 1290), (655, 1322), (235, 1312), (-1120, 1180))
LAMPS = 872.0, 992.0, 2655.0                             # X, Y, Z
HATCHES = ((-305.0, 590.0), (305.0, 590.0)), 238.0       # on the turret: X, Z; radius
SCOPES = ((-300.0, 985.0, 1.0), (222.0, 905.0, 0.72))         # the periscopes: X, Z, height
FLAP = -80.0, 1262.0, 900.0, 330.0                       # in the rear plate: X, Y, width, height
PLATE = -100.0, 1262.0, 520.0, 104.0                     # the number on it
NOSE = 0.0, 1205.0                                       # the other number, painted on the lower glacis: X, Y
GRILLE = 370.0, -2600.0, -2085.0                         # on the deck: half its width, Z
BONNETS = ((-370.0, -8.0), (8.0, 370.0)), (-1975.0, -1010.0)      # the hatches over the engine: X; Z
CAPS = ((-455.0, -700.0), (455.0, -700.0))
TIP = a_((1060.0, 1242.0, -2868.0))                      # an exhaust's mouth
TUBES = ((1236.0, 2092.0), (1158.0, 2152.0), (1074.0, 2206.0))    # the smoke dischargers' middles: Z, Y
THROW = a_((0.42, 0.80, 0.42))
BRAKE = 3640.0, 31.0, 63.0                               # the muzzle brake: where it begins, radii
WINDOWS = (3702.0, 3768.0), (3798.0, 3900.0)             # the openings in it
WALL = 54.0                                              # half the angle that its cheeks above and below take


def tools(s, L):
    return s.box, s.rod, s.turned, s.solid, s.hull_of, (lambda *v: v[L]), (lambda how: [x for k in (1, -1) for x in how(k)])


def quad(T, z, y, x):
    """The outline of the points (Z, Y) on an upright plate at X, in the plate's own axes."""
    return [T.uv((x, b, a)) for a, b in zip(z, y)]


def body(s, L, part):
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    C = lambda *n: [s.corner(x, k) for x in n for k in (1, -1)]             # noqa: E731
    z = s.V[2]                                                              # (the driver's plate and the glacis meet in a hollow angle: a body behind it, one before it)
    below = [(k * float(s.side_x(s.CREASE, z)), s.CREASE, z) for k in (1, -1)]
    part('telo__body', 'Paint', hull_of(C('R', 'J', 'Q', 'V', 'J0', 'QB', 'B1') + below), hull_of(C('V', 'G', 'N') + below))
    part('telo__engine', 'Paint', hull_of(C('QB', 'U', 'E', 'B2')))
    part('telo__tub', 'Paint', hull_of([(k * x, y, z) for y, x, z0, z1 in s.TUB for z in (z0, z1) for k in (1, -1)]))
    # the sheets between bumper and fenders
    part('telo__floor', 'Paint', box(-1166, 1166, 826, 842, 2600, 2912), *([box(-1166, 1166, 806, 842, 2906, 2916)] if L < 2 else []))
    if L == 0:                                                              # welds at the plates' edges
        w = lambda *n: [rod([s.corner(a, k) + (k * 1, 0, 0) for a in n], 8, 5) for k in (1, -1)]      # noqa: E731
        x = lambda n: rod([s.corner(n, -1), s.corner(n)], 8, 5)             # noqa: E731
        part('telo__welds', 'Paint', w('R', 'V', 'G', 'N'), w('Q', 'QB', 'U', 'E'), x('V'), x('QB'), x('E'), w('J', 'J0'))


def front(s, L, part):
    """Nose, glacis, driver's plate with its visor; eyes for lifting, towing hooks."""
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    F, G, N = s.FRONTPLATE, s.GLACISPLATE, s.NOSEPLATE
    face = lambda x, y: F.on(x=x, y=y)                                      # noqa: E731
    g = lambda x, z: G.on(x=x, z=z)                                         # noqa: E731
    visor(s, L, part, 'Box04', F, face(*VISOR), 440, 146)
    if L < 3:
        u, v = N.uv(N.on(x=NOSE[0], y=NOSE[1]))
        part('telo__nosenumber', 'White', slab(s, N, u, v, PLATE[2], PLATE[3], -3, 1.5))
    # the hatch over the steering gear, on the right
    P = [(70, 2070), (470, 2070), (505, 2520), (70, 2520)]
    part('Mesh01__hatch', 'Paint', G.solid([G.uv(g(*p)) for p in P], -3, 13))
    if L < 2:
        bolts = []
        part('Mesh01__hinges', 'Paint', *[x for u in (170, 385) for x in hinge(s, 1, G, *(G.uv(g(u, 2062))), 92, 34, bolts, w=6)])
        part('Mesh01__fittings', 'Paint', grab(s, G, *G.uv(g(285, 2440)), 120, 52), *[disc(s, G, G.at(*G.uv(g(x, z)), 12), [(0, 0), (17, 0), (15, 11), (0, 12)], lod(8, 6, 4, 4)) for x, z in ((110, 2470), (455, 2470), (110, 2150), (440, 2150))])
        part('Mesh01__bolts', 'Paint', *bolts)
    # towing hooks on the lower plate, the plate itself is bolted on
    if L < 3:
        hooks = []
        for k in (1, -1):
            hooks.append(hull_of([(k * 372 + x, y, z) for x in (-17, 17) for y, z in ((965, 2790), (965, 2912), (930, 2952), (872, 2950), (858, 2790))]))
            if L == 0:
                hooks.append(loop(s, [(k * 372 + 46 * np.cos(t), 905 - 26 * np.sin(t) * 0, 2930 + 62 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 11)[:-1]], 11, 6))
        part('telo__hooks', 'Paint', *hooks)
    if L == 0:
        way = out_of(N)
        part('telo__nosebolts', 'Paint', *[cone(s, N.on(x=x, y=y), way, 11, 9) for x in np.linspace(-520, 520, 8) for y in (1108,)], *[cone(s, g(x, z), out_of(G), 11, 9) for x in (-530, -40, 535) for z in (2110, 2300, 2490)])
    # eyes to lift it by, at the four corners of the superstructure
    if L < 3:
        eyes = []
        for k in (1, -1):
            for T, y, z in ((s.SIDE[k], 1575, 1860), (s.REAR[k], 1600, 560), (s.BACK[k], 1395, -2560)):
                u, v = T.uv(T.on(y=y, z=z))
                if L == 0:
                    eyes.append(T.solid(s.c.rounded([(u - 38, v - 52), (u + 38, v - 52), (u + 38, v + 6), (u - 38, v + 6)], 9, 1), -3, 13))
                    eyes.append(s.rod([T.at(u + a, v + b, w) for a, b, w in ((-26, -8, 8), (-26, 30, 22), (-16, 48, 26), (16, 48, 26), (26, 30, 22), (26, -8, 8))], 10, 6))
                else:
                    eyes.append(slab(s, T, u, v, 74, 96, -3, 20))
        part('telo__eyes', 'Paint', *eyes, last=1)
    # the mirror on the left
    if L < 2:
        T = s.SIDE[-1]
        o = a_(T.on(y=1465, z=2290))
        part('telo__mirrorarm', 'Paint', rod([o + (8, 0, 0), o + (-60, 40, 10), o + (-150, 150, 20), o + (-160, 240, 14)], 7, lod(6, 4, 4, 4)))
        part('telo__mirror', 'Mirror', turned([(0, -8), (74, -8), (80, 0), (74, 8), (0, 12)], o + (-160, 250, 14), (0.18, 0.05, 1), 14, lod(16, 8, 6, 6)))


def visor(s, L, part, frame, T, m, w, h):
    """An armoured flap over a window: a frame, the flap with a slanting rim, its hinge above. The slit is painted."""
    lod = lambda *q: q[L]                                                   # noqa: E731
    u, v = T.uv(m)
    part(frame + '__visor', 'Paint', raised(s, T, m, w, h, 16, (-4, 30), 15, lod(2, 1, 0, 0)))
    if L < 2:
        part(frame + '__frame', 'Paint', slab(s, T, u, v, w + 46, h + 44, -4, 9, 20, lod(2, 1, 0, 0)))
        part(frame + '__hinge', 'Paint', s.rod([T.at(u - w * 0.44, v + h / 2 + 6, 17), T.at(u + w * 0.44, v + h / 2 + 6, 17)], 11, lod(8, 5, 4, 4)))
    if L == 0:
        part(frame + '__bolts', 'Paint', *[cone(s, T.at(u + a * (w / 2 + 12), v + b * h * 0.36, 8), out_of(T), 9, 9) for a in (-1, 1) for b in (-1, 1)], *[cone(s, T.at(u + a * w * 0.30, v - h * 0.27, 29), out_of(T), 9, 9) for a in (-1, 1)])


def windows(s, L, part):
    T = s.STEPPLATE
    visor(s, L, part, 'Box12', T, T.on(x=REARVISOR[0], y=REARVISOR[1]), 400, 132)
    for k, frame in ((1, 'Box13'), (-1, 'Box14')):
        T = s.SIDE[k]
        visor(s, L, part, frame, T, T.on(y=SIDEVISOR[0], z=SIDEVISOR[1]), 366, 146)
        T = s.REAR[k]
        visor(s, L, part, 'telo', T, T.on(y=AFTVISOR[0], z=AFTVISOR[1]), 400, 146)


def deck(s, L, part):
    """What is on the engine's deck."""
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    D = s.DECKPLATE
    way = out_of(D)
    p = lambda x, z: D.uv(D.on(x=x, z=z))                                   # noqa: E731
    rect = lambda x0, x1, z0, z1, w0, w1, r=0, h=(): D.solid(s.c.rounded([p(x0, z0), p(x1, z0), p(x1, z1), p(x0, z1)], r, lod(2, 1, 0, 0)) if r else [p(x0, z0), p(x1, z0), p(x1, z1), p(x0, z1)], w0, w1, h)      # noqa: E731
    X, z0, z1 = GRILLE
    # the fan's grating: a frame with slats over the dark
    if L < 2:
        e = 34
        part('telo__grilles', 'Paint', rect(-X, X, z0, z0 + e, -3, 42), rect(-X, X, z1 - e, z1, -3, 42), rect(-X, -X + e, z0 + e, z1 - e, -3, 42), rect(X - e, X, z0 + e, z1 - e, -3, 42), rect(-9, 9, z0 + e, z1 - e, 3, 38))
        part('telo__well', 'Dark', rect(-X + 6, X - 6, z0 + 6, z1 - 6, -2, 4))
        n = lod(13, 7, 0, 0)
        part('telo__slats', 'Paint', *[hull_of([D.at(*(a_(p(x, z + d)))[:2], w) for x in (a, b) for d, w in ((-13, 8), (-7, 8), (13, 33), (7, 33))]) for a, b in ((-X + e, -9), (9, X - e)) for z in np.linspace(z0 + e + 22, z1 - e - 22, n)])
    else:
        part('telo__grilles', 'Paint', rect(-X, X, z0, z1, -3, 40))
    # two long hatches over the engine, with a raised air intake on each
    (sides, (z0, z1)) = BONNETS
    bolts, hinges, small = [], [], []
    part('telo__hoods', 'Paint', *[rect(a, b, z0, z1, -3, 16, 22) for a, b in sides])
    part('telo__intakes', 'Paint', *[hull_of([D.at(*(a_(p(x, z)))[:2], w) for x, z, w in [((a + b) / 2 + i * 128, (z0 + z1) / 2 + d * 330, 14) for i in (-1, 1) for d in (-1, 1)] + [((a + b) / 2 + i * 96, (z0 + z1) / 2 + d * 298, 58) for i in (-1, 1) for d in (-1, 1)]]) for a, b in sides], last=2)
    if L < 2:
        for a, b in sides:
            o = b if b > 100 else a
            for z in (z0 + 170, (z0 + z1) / 2, z1 - 170):
                u, v = p(o, z)
                hinges += hinge(s, 1, D, u, v, 104, 34, bolts, along='v', w=4)
            i = a if b > 100 else b
            small += [grab(s, D, *p(i * 0.2 + (a + b) / 2 * 0.8 + (60 if i < 0 else -60) * 0, z), 120, 74, 7, 'u') for z in (z0 + 70, z1 - 70)]
        part('telo__hoodhinges', 'Paint', *hinges)
        part('telo__hoodhandles', 'Paint', *small)
        part('telo__deckbolts', 'Paint', *bolts, *([cone(s, D.on(x=k * x, z=z), way, 10, 8) for k in (1, -1) for x, z in ((420, -2020), (420, -2350), (410, -2650), (560, -950), (520, -1500))] if L == 0 else []))
        # filler caps of the tanks under their armoured covers
        part('telo__caps', 'Paint', *[disc(s, D, D.on(x=x, z=z), [(0, -3), (92, -3), (92, 9), (78, 24), (0, 28)] if L else [(0, -3), (98, -3), (98, 8), (88, 12), (84, 24), (70, 31), (0, 33)], lod(20, 10, 6, 6)) for x, z in CAPS],
             *([block(s, D.at(*p(x, z), 28), way, (-46, 46), (-9, 9), (0, 14), up=(0, 0, 1)) for x, z in CAPS] if L == 0 else []))
    # a rail along the edge that keeps the camouflage net on
    if L == 0:
        part('telo__rails', 'Paint', *both(lambda k: [rod([a_(D.on(x=k * (s.deck_x(z) - 34), z=z)) + way * w for z, w in ((-1010, -3), (-1010, 40), (-1040, 52), (-2220, 52), (-2250, 40), (-2250, -3))], 8, 5)]))
    # the short stand for the second aerial
    if L < 2:
        o = a_(D.on(x=-560, z=-760))
        part('telo__stand', 'Paint', turned([(0, -3), (44, -3), (44, 10), (26, 18), (26, 62), (18, 74), (0, 76)], o, way, 12, lod(12, 6, 4, 4)))


def tail(s, L, part):
    """The rear plate with its flap and number, lamps, hooks."""
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    T = s.TAILPLATE
    way = out_of(T)
    x, y, w, h = FLAP
    u, v = T.uv(T.on(x=x, y=y))
    part('telo__flap', 'Paint', slab(s, T, u, v, w, h, -3, 15, 70, lod(3, 2, 1, 1)))
    a, b, w1, h1 = PLATE
    pu, pv = T.uv(T.on(x=a, y=b))
    if L < 3:
        part('telo__number', 'White', slab(s, T, pu, pv, w1, h1, 13, 21))
    if L < 2:
        bolts = []
        part('telo__flaphinges', 'Paint', *[x for d in (-260, 260) for x in hinge(s, L, T, u + d, v + h / 2 + 2, 110, 34, bolts, w=7)])
        part('telo__flapfit', 'Paint', *[toggle(s, 1, T, u + d, v - h / 2 + 2, 6) for d in (-300, 0, 300)], grab(s, T, u, v - 108, 130, 46))
        part('telo__flapbolts', 'Paint', *bolts, *([cone(s, T.at(u + i * 420, v + j * 125, 14), way, 11, 10) for i in (-1, 1) for j in (-1, 0, 1)] if L == 0 else []))
    # where the starting handle goes in, the towing hooks
    if L < 3:
        z = lambda y_: np.interp(y_, (690, 1067), (-2790, -2878))           # noqa: E731
        q = [turned([(0, -20), (62, -20), (62, 12), (44, 20), (44, 34), (0, 36)], (0, 930, z(930)), (0, 0, -1), 12, lod(16, 10, 6, 6))]
        for k in (1, -1):
            q.append(hull_of([(k * 400 + i, y_, w_) for i in (-20, 20) for y_, w_ in ((1000, -2820), (1000, -2905), (965, -2950), (900, -2948), (870, -2800))]))
            if L == 0:
                q.append(loop(s, [(k * 400 + 50 * np.cos(t), 930, -2945 - 66 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 11)[:-1]], 12, 6))
        part('telo__rearhooks', 'Paint', *q)
    if L < 2:                                                               # the lamp for driving in column on the left, a round one on the right, on brackets
        E = s.corner('E')
        for k in (1, -1):
            o = a_((k * (E[0] - 20), 1112, E[2] - 62))
            if k < 0:
                part('telo__rearlamp', 'Dark', hull_of([o + (i * 66, j * 34, l) for i in (-1, 1) for j in (-1, 1) for l in (-26, 26)]), *([hull_of([o + (i * 72, 40 + j * 4, l) for i in (-1, 1) for j in (-1, 1) for l in (-44, 28)])] if L == 0 else []))
            else:
                part('telo__rearlamp', 'Dark', turned([(0, -26), (34, -22), (40, 0), (40, 24), (34, 28), (0, 28)], o, (0, 0, -1), 12, lod(14, 8, 6, 6)))
            part('telo__lampglass', 'Lamp', *([hull_of([o + (i * 44 + a_ * 13, b_ * 11, l) for a_ in (-1, 1) for b_ in (-1, 1) for l in (-30, -20)]) for i in (-1, 0, 1)] if k < 0 else [turned([(0, 22), (30, 22), (22, 33), (0, 35)], o, (0, 0, -1), 12, lod(12, 8, 6, 6))]), last=0)
            part('telo__lampfoot', 'Paint', hull_of([o + (i * 15 - k * 10, j, l) for i in (-1, 1) for j, l in ((-14, 18), (14, 18), (-14, 110), (14, 110))]))


def section(z, L, whole):
    """The fender across the car at Z: (X, Y) on the right hand side."""
    import puma_source as s
    O, t, l, inner = s.OUTER, s.top_y(z), s.low_y(z), 600.0
    edge = [(O - 40, t), (O - 12, t - 12), (O, t - 40)] if L == 0 else [(O - 24, t), (O - 8, t - 12), (O, t - 26)] if L == 1 else [(O - 4, t), (O - 2, t - 2), (O, t - 6)]
    l = min(l, t - 44)
    if whole:
        return [(inner, t), *edge, (O, l), (O - 14, l), (inner + 20, l), (inner, l)]
    return [(inner, t), *edge, (O, l), (O - 14, l), (O - 14, t - 42), (inner, t - 16)]


def fenders(s, L, part):
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    Z = sorted({z for z, _ in s.TOP + s.LOW}, reverse=True)
    a, b = 2201.0, -2230.0
    for k in (1, -1):
        n = FENDER[k]
        ring = lambda z, w: [(k * x, y, z) for x, y in section(z, L, w)]    # noqa: E731,B023
        part(n + '__fender', 'Paint', skin(s, [ring(z, True) for z in Z if b <= z <= a]))
        part(n + '__guard', 'Paint', *[skin(s, [ring(z, False) for z in q], [(k * (s.OUTER - 7), s.top_y(z) - 30, z) for z in (q[0], q[-1])]) for q in ([z for z in Z if z >= a], [z for z in Z if z <= b])])
        T = s.Plate([(k * s.OUTER, 800, 0), (k * s.OUTER, 1400, 0), (k * s.OUTER, 1400, 1000)], (k * 5000, 1000, 0))
        at = lambda z, y: T.uv((k * s.OUTER, y, z))                         # noqa: E731,B023
        if L < 3:
            part(n + '__doors', 'Paint', *[T.solid([at(*p) for p in P], -3, 7) for P in DOORS])
        if L < 2:                                                           # square wells with the lock in them; the hinges are below
            part(n + '__locks', 'Paint', *[x for z, y in LOCKS for x in ([slab(s, T, *at(z, y), 104, 104, 4, 11, holes=[[tuple(a_(at(z, y)) + q) for q in ((-42, -42), (42, -42), (42, 42), (-42, 42))]])] if L == 0 else [slab(s, T, *at(z, y), 100, 100, 4, 11)])])
            part(n + '__hinges', 'Paint', *[rod([T.at(*at(z0, y), 9), T.at(*at(z1, y), 9)], 8, lod(6, 4, 4, 4)) for z0, z1, y in ((1465, 1235, 901), (884, 427, 1203), (346, -395, 1200), (-1260, -1430, 842))])
        if L == 0:
            part(n + '__wells', 'Dark', *[slab(s, T, *at(z, y), 90, 90, 3, 7.5) for z, y in LOCKS])
            part(n + '__padlocks', 'Steel', *[x for z, y in LOCKS for x in padlock(s, L, T, *(a_(at(z, y)) + (0, -14)), 8, 8)], *[slab(s, T, *(a_(at(z, y)) + (0, 22)), 16, 34, 6, 11) for z, y in LOCKS])
            part(n + '__lip', 'Paint', rod([(k * (s.OUTER + 1), y + 3, z) for z, y in s.LOW[1:-1]], 7.5, 6))
            part(n + '__bolts', 'Paint', *[cone(s, (k * s.OUTER, y, z), (k, 0, 0), 10, 7) for z, y in [(-440, q) for q in (1100, 1180, 1260, 1340)] + [(930, q) for q in (1100, 1180, 1260, 1340, 1420)] + [(z, float(s.low_y(z)) + 38) for z in (2100, 1900, 1750, 700, 300, -100, -700, -1900, -2100)]])
    # poles that show how wide it is
    if L < 2:
        for k in (1, -1):
            o = a_((k * 1135, 1010, 2475))
            part(FENDER[k] + '__pole', 'Paint', rod([o + (0, -40, 0), o + (0, 60, 6)], 13, lod(8, 5, 4, 4)), rod([o + (0, 50, 5), o + (k * 4, 300, 18), o + (k * 12, 470, 34)], 5.5, lod(6, 4, 4, 4)), turned([(0, -17), (12, -12), (17, 0), (12, 12), (0, 17)], o + (k * 12, 482, 35), UP, 20, lod(10, 6, 4, 4)))


def stowage(s, L, part):
    """What is carried on the fenders: cans, a jack, tools, the fire extinguisher, a box, long bins beside the engine."""
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    S = lambda k, z0, z1: s.Plate([(k * 700, s.top_y(z0), z0), (k * 1180, s.top_y(z0), z0), (k * 700, s.top_y(z1), z1)], (k * 900, 9000, (z0 + z1) / 2 + 2000))      # noqa: E731
    # three cans: two before the driver on the left, one on the right, with their straps
    for k, z in ((-1, 2100), (-1, 1640), (1, 2100)):
        T = S(k, 1800, 1500)
        n = FENDER[k]
        x = k * (978 if z > 2000 else 1000)
        u, v = T.uv((x, s.top_y(z), z))
        for piece, e in can(s, L, T, u, v, 0 if z > 2000 else 90).items():
            part(n + '__' + piece, 'Paint', *e)
        if L < 2:
            straps = []
            for d in (-120, 120):
                q = [(d, -240, -2), (d, -240, 60), (d, -232, 174), (d, 232, 174), (d, 240, 60), (d, 240, -2)]
                if z < 2000:
                    q = [(b_, a, c_) for a, b_, c_ in q]
                straps.append(belt(s, [T.at(u + a, v + b_, c_) for a, b_, c_ in q], 24, 5, AHEAD if z < 2000 else (1, 0, 0)))
            part(n + '__straps', 'Dark', *straps)
    # the fire extinguisher on the left, lying against the hull; the box behind it
    k, n = -1, FENDER[-1]
    T = S(k, 700, 100)
    if L < 3:
        o, e = [a_(T.at(*T.uv((k * x, s.top_y(z), z)), 78)) for x, z in ((988, 700), (988, 232))]
        d = (e - o) / np.linalg.norm(e - o)
        part(n + '__bottle', 'Paint', turned([(0, 0), (40, 4), (64, 18), (74, 40), (74, 400), (62, 432), (30, 446), (28, 470), (0, 472)] if L == 0 else [(0, 0), (70, 20), (74, 400), (30, 450), (0, 460)], o, d, 14, lod(18, 10, 6, 6)))
        if L < 2:
            part(n + '__bottlefit', 'Dark', *[turned([(73, z), (80, z), (80, z + 26), (73, z + 26), (73, z)], o, d, 14, lod(18, 10, 6, 6)) for z in (90, 330)], *[block(s, a_(T.at(*T.uv((k * 985, s.top_y(z), z)), -2)), out_of(T), (-60, 60), (-16, 16), (0, 40), up=AHEAD) for z in (594, 360)])
        if L == 0:
            part(n + '__bottlegrip', 'Steel', rod([o + d * 380 + (0, 60, 0), o + d * 380 + (0, 108, 0), o + d * 180 + (0, 108, 0), o + d * 180 + (0, 60, 0)], 7, 6))
    B = S(k, 1500, 800)
    u, v = B.uv((k * 1010, s.top_y(1050), 1050))
    part(n + '__box', 'Paint', slab(s, B, u, v, 180, 330, -3, 150))
    part(n + '__lid', 'Paint', slab(s, B, u, v, 192, 342, 146, 172), last=2)
    if L == 0:
        part(n + '__boxlocks', 'Paint', *[block(s, a_(B.at(u, v + d, 140)) + (k * 92, 0, 0), (k, 0, 0), (-14, 14), (-32, 20), (-3, 12)) for d in (-90, 90)], grab(s, B, u, v, 110, 212 - 0, 6, 'v'))
    # spade and axe on the left, on the right the jack with its crank and a crowbar
    if L < 3:
        B = S(k, 700, 100)
        a, b = [a_(B.at(*B.uv((k * x, s.top_y(z), z)), 34)) for x, z in ((1112, 330), (1050, -590))]
        d = (b - a) / np.linalg.norm(b - a)
        part(n + '__spadehandle', 'Wood', rod([a, b], 17, lod(8, 5, 4, 4)))
        q = [(-105, 0), (-105, 190), (0, 285), (105, 190), (105, 0)]
        across = np.cross(d, UP)
        across /= np.linalg.norm(across)
        part(n + '__spade', 'Steel', hull_of([b + across * i + d * j + a_(UP) * h for i, j in q for h in (-3, 4)]))
        if L == 0:
            part(n + '__spadefit', 'Steel', rod([b - d * 160, b + d * 60], 21, 8), rod([a - d * 4 + across * 55, a - d * 4 - across * 55], 14, 6), *[belt(s, [a + d * z + across * -34 + a_(UP) * -36, a + d * z + across * -24 + a_(UP) * 20, a + d * z + across * 24 + a_(UP) * 20, a + d * z + across * 34 + a_(UP) * -36], 28, 5, d) for z in (150, 560)])
    k, n = 1, FENDER[1]
    T = S(k, 1500, 800)
    if L < 3:
        o = a_(T.at(*T.uv((k * 985, s.top_y(1300), 1300)), 62))
        d = a_(T.at(*T.uv((k * 985, s.top_y(800), 800)), 62)) - o
        d /= np.linalg.norm(d)
        part(n + '__jack', 'Steel', turned([(0, 0), (74, 0), (74, 18), (52, 34), (52, 230), (40, 250), (40, 330), (62, 338), (62, 362), (0, 366)] if L == 0 else [(0, 0), (72, 0), (52, 40), (44, 330), (60, 360), (0, 364)], o, d, 12, lod(14, 8, 6, 6)))
        if L < 2:
            part(n + '__jackfit', 'Dark', *[block(s, o + d * z - out_of(T) * 64, out_of(T), (-70, 70), (-18, 18), (0, 44), up=AHEAD) for z in (90, 290)], *[belt(s, [o + d * z + a_((x, 0, 0)) + out_of(T) * h for x, h in ((-66, -40), (-50, 44), (0, 58), (50, 44), (66, -40))], 24, 5, d) for z in ((90, 290) if L == 0 else ())])
        P = S(k, 700, -500)
        a, b = [a_(P.at(*P.uv((k * x, s.top_y(z), z)), 30)) for x, z in ((1020, 640), (1080, -330))]
        part(n + '__axehandle', 'Wood', rod([a, b], 15, lod(8, 5, 4, 4)))
        d = (b - a) / np.linalg.norm(b - a)
        across = np.cross(d, UP)
        across /= np.linalg.norm(across)
        part(n + '__axe', 'Steel', hull_of([a + across * i + d * j + a_(UP) * h for i, j, h in ((-60, 14, 17), (-60, 74, 17), (-60, 14, -17), (-60, 74, -17), (28, 24, 13), (28, 64, 13), (28, 24, -13), (28, 64, -13), (118, -18, 0), (118, 104, 0))]))
        a, b = [a_(P.at(*P.uv((k * x, s.top_y(z), z)), 24)) for x, z in ((1130, 600), (1132, -380))]
        part(n + '__crowbar', 'Steel', rod([a, b, b + (0, 34, -60)], 13, lod(7, 4, 4, 4)))
        if L == 0:
            part(n + '__toolfit', 'Paint', *[box(985, 1150, s.top_y(z) - 6, s.top_y(z) + 10, z - 14, z + 14) for z in (420, -180)], *[belt(s, [(x0, s.top_y(z), z), (x0 + 8, s.top_y(z) + 52, z), (x1 - 8, s.top_y(z) + 52, z), (x1, s.top_y(z), z)], 26, 5, AHEAD) for z in (420, -180) for x0, x1 in ((1000, 1096),)])
    # the long bins beside the engine: they lie on the fender, against the hull
    for k in (1, -1):
        n = BIN[k]
        for i, (z0, z1) in enumerate(((-1000, -1640), (-1665, -2310))):
            P = []
            for z in (z0, z1):
                t, l = s.deck_y(z) - 14, s.top_y(z) - 10
                P += [(k * (s.side_x(t, z) - 6), t, z), (k * 1000, t - 4, z), (k * 1042, l, z), (k * (s.side_x(l, z) - 6), l, z)]
            part(n + '__case', 'Paint', hull_of(P))
            lid = []
            for z in (z0 + 4, z1 - 4):
                t = s.deck_y(z) - 14
                lid += [(k * (s.side_x(t, z) + 4), t + 14, z), (k * 1010, t + 10, z), (k * 1012, t - 24, z), (k * (s.side_x(t, z) + 4), t - 24, z)]
            part(n + '__lid', 'Paint', hull_of(lid), last=2)
            if L < 2:
                T = s.Plate([P[1], P[5], P[6]], (k * 5000, 1400, -1500))
                w = []
                for z in (z0 - 150, z1 + 150):
                    u, v = T.uv(T.on(y=s.deck_y(z) - 50, z=z))
                    w += toggle(s, L, T, u, v, 2, 1.25)
                if L == 0:
                    u, v = T.uv(T.on(y=s.deck_y(z0) - 130, z=(z0 + z1) / 2))
                    w.append(grab(s, T, u, v, 130, 42, 7))
                part(n + '__latches', 'Paint', *w)
                part(n + '__ribs', 'Paint', *[strip(s, T, T.on(y=s.deck_y(z) - 60, z=z), T.on(y=s.top_y(z) + 6, z=z), 24, -2, 9) for z in np.linspace(z0 - 40, z1 + 40, lod(4, 2, 0, 0))])


def exhausts(s, L, part):
    """A silencer across each rear fender, bent pipe and stub."""
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    (z0, y0), (z1, y1) = s.TOP[3], s.TOP[4]
    d = a_((z1 - z0, y1 - y0)) / np.hypot(z1 - z0, y1 - y0)
    n = a_((d[1], -d[0]))
    o = a_(((z0 + z1) / 2, (y0 + y1) / 2))
    P = lambda a, b: tuple(o + d * a + n * b)                               # noqa: E731
    shape = lambda g: [P(*p) for p in s.c.rounded([(-225 - g, 34 - g), (215 + g, 34 - g), (215 + g, 190 + g), (90, 296 + g), (-110, 296 + g), (-225 - g, 180 + g)], 105, lod(4, 2, 1, 0))]      # noqa: E731
    for k in (1, -1):
        name = SILENCER[k]
        part(name + '__drum', 'Muffler', solid(shape(0), *sorted((k * 800, k * 1160)), 'side') + (' | bevel(outer_rim,16)' if L == 0 else ''))
        if L < 2:
            part(name + '__bands', 'Muffler', *[solid(shape(6), *sorted((k * x, k * (x + 22))), 'side') for x in (868, 1070)])
            part(name + '__feet', 'Paint', *[solid([P(-235, -4), P(225, -4), P(205, 60), P(-215, 60)], *sorted((k * x, k * (x + 14))), 'side') for x in (872, 1074)])
        z, y = P(-120, 262)
        x = s.side_x(1370, -2400)
        part(name + '__elbow', 'Muffler', rod([(k * (x - 40), 1350, -2390), (k * (x + 40), 1372, -2400), (k * (x + 92), 1366, -2424), (k * (x + 112), 1330, z - 6), (k * (x + 114), y - 20, z)] if L == 0 else [(k * (x - 30), 1360, -2390), (k * (x + 80), 1366, -2424), (k * (x + 114), y - 20, z)], 41, lod(12, 8, 5, 4)), last=2)
        if L == 0:
            T = s.BACK[k]
            part(name + '__cowl', 'Paint', disc(s, T, T.on(y=1356, z=-2392), [(58, -4), (96, -4), (96, 12), (74, 26), (58, 26), (58, -4)], 16))
            part(name + '__bolts', 'Muffler', *[nut(s, (k * x_, *P(a, 299)[::-1]), (0, n[1], n[0]), 11, 9) for x_ in (879, 1081) for a in (-80, 60)])
        z, y = P(60, 250)
        tip = TIP * (k, 1, 1)
        q = tube(s, [(k * 1060, y, z), (k * 1060, y + 60, z - 60), tip], 30, 25, lod(12, 8, 0, 0)) if L < 2 else ()
        if q:
            part(name + '__stub', 'Muffler', q[0], q[1])
            part(name + '__bore', 'Dark', q[2])


def bow(s, L, part):
    """Bumper and headlamps."""
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    half = [(0, 866, 2966), (840, 866, 2964), (985, 866, 2944), (1062, 866, 2890), (1090, 866, 2800), (1094, 866, 2690)]
    if L > 1:
        half = [half[i] for i in (0, 2, 5)]
    P = [(-x, y, z) for x, y, z in half[::-1]] + half[1:]
    part('Box25__tube', 'Paint', rod(P, 48, lod(14, 9, 6, 4)))
    if L < 2:
        part('Box25__straps', 'Paint', *both(lambda k: [belt(s, [(k * 1146, 866, 2700), (k * 1162, 870, 2640), (k * 1188, 890, 2520), (k * 1190, 912, 2400)], 62, 9, UP)]), *both(lambda k: [hull_of([(k * x, y, z) for x in (520, 545) for y, z in ((890, 2800), (842, 2800), (890, 2950), (846, 2950))])]))
    if L == 0:
        part('Box25__bolts', 'Paint', *both(lambda k: [nut(s, (k * 1150, 866, 2690), (k, 0, 0), 16, 12), nut(s, (k * 1192, 898, 2470), (k, 0, 0), 12, 9), nut(s, (k * 1193, 908, 2420), (k, 0, 0), 12, 9)]))
    x, y, z = LAMPS
    for k in (1, -1):
        n, o = LAMP[k], a_((k * x, y, z))
        case = [(0, -98), (30, -96), (62, -82), (84, -56), (92, -22), (93, 24), (100, 28), (100, 46), (92, 52), (92, 40)] if L == 0 else [(0, -96), (62, -82), (92, -24), (98, 46), (90, 48)]
        part(n + '__lamp', 'Paint', turned([*case, (0, 44)], o, AHEAD, 14, lod(24, 12, 8, 6)))
        # the cover for driving in the dark: a slit under a small hood
        if L < 3:
            part(n + '__cover', 'Paint', turned([(0, 40), (92, 40), (90, 54), (64, 66), (0, 72)], o, AHEAD, 14, lod(24, 12, 8, 6)))
        if L < 2:
            part(n + '__glass', 'Lens', hull_of([o + (i * 42, 6 + j * 8, w) for i in (-1, 1) for j in (-1, 1) for w in (60, 78)]))
        if L == 0:
            part(n + '__hood', 'Paint', hull_of([o + (i * 50, 20 + j * 4, w) for i in (-1, 1) for j, w in ((-1, 60), (1, 60), (-1, 98), (1, 94))]), hull_of([o + (i * 50, -8 + j * 3, w) for i in (-1, 1) for j in (-1, 1) for w in (60, 82)]), *[hull_of([o + (i * 47 + j * 3, h, w) for j in (-1, 1) for h in (-8, 20) for w in (60, 84)]) for i in (-1, 1)])
        if L < 3:
            part(n + '__foot', 'Paint', turned([(0, 0), (64, 0), (64, 8), (34, 18), (26, 62), (0, 62)] if L < 2 else [(0, 0), (46, 0), (26, 62), (0, 62)], (k * x, 840, z - 6), UP, 14, lod(14, 8, 5, 4)))
        if L == 0:
            part(n + '__fit', 'Paint', *[nut(s, (k * x + 50 * np.cos(t), 847, z - 6 + 50 * np.sin(t)), UP, 8, 7) for t in np.arange(4) * np.pi / 2 + 0.7], rod([o + (0, -30, -88), o + (k * -20, -90, -120), (k * (x - 60), 860, z - 150), (k * (x - 130), 852, z - 170)], 7, 5))


def turret(s, L, part):
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    take = range(len(s.WALLFOOT)) if L < 2 else (0, 2, 5, 8, 10)
    part('Line01__walls', 'Paint', hull_of([p[i] * (k, 1, 1) for p in (s.WALLFOOT, s.WALLRIM) for i in take for k in (1, -1)]))
    R = s.RIM
    part('Line01__ring', 'Dark', turned([(0, s.ROOF - 6), (735, s.ROOF - 6), (735, s.FOOT + 4), (0, s.FOOT + 4)], (0, 0, s.AXIS), UP, 14, lod(40, 20, 12, 8)))
    F, B = s.turret_plate('front'), s.turret_plate('rear')
    # the bolted frame round the gun's opening
    yc, W, H = 2028, 352, 250
    if L < 2:
        n = lod(28, 14, 0, 0)
        u, v = F.uv(F.on(x=0, y=yc))
        t = np.arange(n) * 2 * np.pi / n
        P = lambda a, b: [(u + a * np.sign(np.cos(q)) * abs(np.cos(q)) ** 0.8, v + b * np.sign(np.sin(q)) * abs(np.sin(q)) ** 0.8) for q in t]      # noqa: E731
        part('Line01__collar', 'Paint', F.solid(P(W + 34, H + 4), -4, 22, [P(W - 60, H - 60)]))
        if L == 0:
            part('Line01__collarbolts', 'Paint', *[cone(s, F.at(u + (W + 18) * np.sign(np.cos(q)) * abs(np.cos(q)) ** 0.8, v + (H - 14) * np.sign(np.sin(q)) * abs(np.sin(q)) ** 0.8, 21), out_of(F), 13, 13) for q in np.arange(14) * np.pi / 7 + 0.1 if abs(np.cos(q)) > 0.35])
    # the roof: two round hatches, periscopes, the ventilator, the aerial
    spots, r = HATCHES
    part('Line01__hatches', 'Paint', *[turned([(0, -5), (r + 34, -5), (r + 34, 14), (r + 6, 20), (r, 40), (r - 26, 50), (0, 56)] if L < 2 else [(0, -5), (r + 26, -5), (r, 42), (0, 52)], (x, R, z), UP, 20, lod(32, 18, 10, 7)) for x, z in spots])
    if L < 2:
        q, small = [], []
        for x, z in spots:
            for d in (-84, 84):
                q.append(hull_of([(x + d + i * 26, h, w) for i in (-1, 1) for h, w in ((R - 4, z - r - 70), (R + 24, z - r - 66), (R + 62, z - r + 60), (R + 40, z - r + 90), (R - 4, z - r + 10))]))
            q.append(rod([(x - 122, R + 34, z - r - 30), (x + 122, R + 34, z - r - 30)], 13, lod(8, 5, 4, 4)))
            if L == 0:
                small += [rod([(x - 60, R + 46, z + 150), (x - 54, R + 88, z + 150), (x + 54, R + 88, z + 150), (x + 60, R + 46, z + 150)], 8, 6), *[cone(s, (x + (r + 21) * np.cos(t), R + 13, z + (r + 21) * np.sin(t)), UP, 9, 9) for t in np.arange(12) * np.pi / 6 + 0.26 if np.sin(t) > -0.8]]
        part('Line01__hinges', 'Paint', *q)
        part('Line01__roofbolts', 'Paint', *small)
    for x, z, t in SCOPES:
        part('Line01__scopes', 'Paint', turned([(0, -4), (92, -4), (92, 14), (70, 22), (70, 44), (0, 44)], (x, R, z), UP, 14, lod(16, 10, 6, 5)), hull_of([(x + i * a, R + 40 + (h - 40) * t, z + w) for i in (-1, 1) for a, h, w in ((62, 40, -58), (62, 40, 62), (62, 138, -46), (56, 150, -30), (56, 150, 66), (62, 138, 70))]), last=2)
        if L < 2:
            part('Line01__scopeglass', 'Dark', hull_of([(x + i * 48, R + 40 + (h - 40) * t, z + w) for i in (-1, 1) for h, w in ((78, 60), (128, 66), (78, 68), (128, 74))]))
    if L < 3:
        part('Line01__vent', 'Paint', turned([(0, -4), (112, -4), (112, 10), (84, 16), (84, 30), (100, 34), (92, 54), (50, 66), (0, 70)] if L == 0 else [(0, -4), (110, -4), (96, 48), (0, 68)], (0, R, 1090), UP, 14, lod(22, 12, 8, 6)))
    if L < 2:
        o = a_((0, R, 28))
        part('Line01__aerialfoot', 'Dark', turned([(0, -4), (52, -4), (52, 8), (34, 14), (34, 40), (24, 48), (24, 76), (13, 84), (13, 110), (0, 112)] if L == 0 else [(0, -4), (48, -4), (26, 70), (0, 108)], o, UP, 14, lod(14, 8, 6, 6)))
        part('Line01__aerial', 'Steel', rod([o + (0, 104, 0), o + (0, 700, -14), o + (0, 1330, -60)], 5.5, lod(5, 3, 3, 3)))
    # behind: a round port for the pistol; hooks to lift it by, seams of the plates
    if L < 3:
        p = B.on(x=215, y=2030)
        part('Line01__port', 'Paint', disc(s, B, p, [(0, -4), (88, -4), (88, 8), (70, 16), (66, 30), (40, 40), (0, 42)] if L == 0 else [(0, -4), (86, -4), (66, 32), (0, 40)], lod(20, 12, 6, 6)))
    if L < 2:
        hooks = []
        for k in (1, -1):
            for T, m in ((B, B.on(x=k * 330, y=2218)), (s.turret_plate(1290, k), None)):
                m = m if m is not None else T.on(y=2205, z=1230)
                u, v = T.uv(m)
                hooks.append(slab(s, T, u, v - 8, 40, 60, -3, 9))
                hooks.append(rod([T.at(u, v - 24, 6), T.at(u, v - 30, 34), T.at(u, v - 8, 50), T.at(u, v + 28, 52)], 10, lod(6, 4, 4, 4)))
        part('Line01__hooks', 'Paint', *hooks)
    if L == 0:
        w = lambda i, k: rod([s.WALLFOOT[i] * (k, 1, 1), s.WALLRIM[i] * (k, 1, 1)], 7, 5)      # noqa: E731
        part('Line01__welds', 'Paint', *[w(i, k) for i in (0, -1) for k in (1, -1)], *[rod([p * (k, 1, 1) + (0, 0, 0) for p in s.WALLRIM], 6, 5) for k in (1, -1)], rod([s.WALLRIM[-1] * (-1, 1, 1), s.WALLRIM[-1]], 6, 5), rod([s.WALLRIM[0] * (-1, 1, 1), s.WALLRIM[0]], 6, 5))


def smoke(s, L, part):
    """Three tubes for smoke candles on each side of the turret."""
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    for k in (1, -1):
        way = THROW * (k, 1, 1) / np.linalg.norm(THROW)
        tubes, dark, arms = [], [], []
        for z, y in TUBES:
            T = s.turret_plate(z, k)
            foot = a_(T.on(y=y - 20, z=z))
            m = foot + (k * 92, 34, 0)
            r, h = 46, 108
            tubes.append(turned([(0, -h), (r - 6, -h), (r, -h + 6), (r, h), (r - 5, h), (r - 5, -h + 30), (0, -h + 30)] if L < 2 else [(0, -h), (r, -h), (r, h), (0, h - 6)], m, way, 14, lod(16, 9, 6, 5)))
            if L < 2:
                dark.append(turned([(0, -h + 28), (r - 4, -h + 28), (r - 4, -h + 40), (0, -h + 40)], m, way, 14, lod(16, 9, 6, 5)))
                arms.append(hull_of([foot + (k * a, b, c_) for a, b, c_ in ((-14, -50, -16), (-14, -50, 16), (-14, 44, -16), (-14, 44, 16), (66, -36, -16), (66, -36, 16), (74, 44, -16), (74, 44, 16))]))
        part(SMOKE[k] + '__tubes', 'Paint', *tubes)
        part(SMOKE[k] + '__bores', 'Dark', *dark)
        part(SMOKE[k] + '__arms', 'Paint', *arms)
        if L == 0:                                                          # the wires that fire them
            q = [a_(s.turret_plate(z, k).on(y=y - 90, z=z)) + (k * 10, 0, 0) for z, y in TUBES]
            part(SMOKE[k] + '__wire', 'Dark', rod([q[0], q[1], q[2], q[2] + (0, 60, -60), q[2] + (0, 96, -130)], 5, 5), *[rod([p, p + (k * 34, 4, -6), p + (k * 62, 14, -8)], 4, 4) for p in q])


def gun(s, L, part):
    """The mantlet, a casting like a pig's head; the barrel of the KwK 39/1 with its brake."""
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    gx, gy, gz = s.GUN
    # rings: Z of their middle, Y, half the width, half the height, how far the ring leans back
    rows = [(1345, 2032, 322, 236, .340), (1492, 2034, 330, 240, .30), (1528, 2032, 324, 236, .28), (1566, 2025, 298, 220, .25), (1610, 2008, 246, 190, .20), (1680, 1994, 196, 158, .11), (1752, 1982, 156, 134, .05), (1830, 1973, 128, 118, .02),
            (1920, 1967, 112, 108, 0), (2058, 1965, 103, 103, 0), (2084, 1965, 98, 98, 0), (2090, 1965, 88, 88, 0)]
    if L:
        rows = [rows[i] for i in lod((), (0, 1, 3, 4, 5, 7, 9, 11), (0, 1, 4, 6, 11), (0, 1, 5, 11))]
    n = lod(28, 16, 10, 7)
    ring = lambda z, y, a, b, k: [(gx + a * np.sin(t), y + b * np.cos(t), z - k * b * np.cos(t)) for t in np.arange(n) * 2 * np.pi / n]      # noqa: E731
    part('Celo_veze01__mask', 'Paint', skin(s, [ring(*q) for q in rows]))
    if L < 2:                                                               # the hole of the telescope beside the gun, the one of the machine gun
        for x, y, r in ((-168, 2016, 24), (172, 2010, 27)):
            part('Celo_veze01__bosses', 'Paint', turned([(r - 6, -60), (r + 10, -60), (r + 10, 0), (r + 4, 8), (r - 6, 8), (r - 6, -60)], (x, y, 1712), AHEAD, 12, lod(14, 8, 6, 6)))
            part('Celo_veze01__holes', 'Dark', turned([(0, -20), (r - 5, -20), (r - 5, -8), (0, -8)], (x, y, 1712), AHEAD, 12, lod(14, 8, 6, 6)))
        part('Celo_veze01__mg', 'Steel', turned([(9, -40), (13, -40), (13, 62), (9, 62), (9, -40)], (172, 2010, 1712), AHEAD, 12, lod(10, 6, 6, 6)))
    if L == 0:
        part('Celo_veze01__hooks', 'Paint', *[rod([(k * 130, 2238, 1490), (k * 130, 2286, 1480), (k * 70, 2292, 1478), (k * 70, 2254, 1486)], 9, 6) for k in (1, -1)])
    # the barrel
    b0, r0, r1 = BRAKE
    O, m = (gx, gy, 0), s.MUZZLE
    n = lod(18, 12, 7, 5)
    part('BARREL02_00__tube', 'Paint', turned([(0, 2030), (60, 2030), (57, 2110), (54, 2500), (47, 3100), (42, 3585), (42, 3592), (52, 3598), (54, 3640), (0, 3640)] if L < 2 else [(0, 2030), (59, 2030), (43, 3640), (0, 3640)], O, AHEAD, 14, n))
    if L > 1:
        part('BARREL02_00__brake', 'Paint', turned([(0, b0), (r1, b0 + 20), (r1, m), (0, m)], O, AHEAD, 14, n))
        return
    (a0, a1), (c0, c1) = WINDOWS
    part('BARREL02_00__brake', 'Paint', turned([(r0 - 4, b0 - 4), (50, b0 - 4), (r1 - 3, a0 - 14), (r1, a0), (r0 - 4, a0), (r0 - 4, b0 - 4)], O, AHEAD, 14, n), turned([(r0, a1), (r1, a1), (r1, c0), (r0, c0), (r0, a1)], O, AHEAD, 14, n),
         turned([(r0, c1), (r1, c1), (r1, m - 10), (r1 - 6, m), (r0 + 4, m), (r0, m - 5), (r0, c1)], O, AHEAD, 14, n))
    q = np.radians(WALL)
    part('BARREL02_00__cheeks', 'Paint', *[shell(s, z0 - 2, z1 + 2, t - q, t + q, r1 - 15, r1 - 0.5, lod(8, 5, 0, 0), (gx, gy)) for z0, z1 in WINDOWS for t in (0, np.pi)])
    part('BARREL02_00__bore', 'Dark', turned([(0, b0 - 2), (r0 - 3, b0 - 2), (r0 - 3, a0 - 6), (0, a0 - 6)], O, AHEAD, 14, n))


def below(s, L, part):
    """Springs, the arms' bearings, what drives the wheels."""
    box, rod, turned, solid, hull_of, lod, both = tools(s, L)
    if L < 2:
        leaves = []
        for k in (1, -1):
            for m in (1350, -1350):
                for i in range(lod(4, 3, 0, 0)):
                    h = lod(22, 30, 0, 0)
                    w = 610 - i * lod(130, 160, 0, 0)
                    y = lambda z: 742 + 60 * (z / 610) ** 2 - 0             # noqa: E731
                    leaves.append(skin(s, [[(k * x, y(z) - i * h + d, m + z) for x, d in ((580, 0), (660, 0), (660, -h + 3), (580, -h + 3))] for z in np.linspace(-w, w, lod(4, 3, 0, 0))]))
        part('telo__springs', 'Dark', *leaves)
        part('telo__pivots', 'Paint', *both(lambda k: [turned([(0, 470), (70, 470), (70, 660), (58, 672), (0, 674)], (0, 648, m), (k, 0, 0), 14, lod(12, 6, 6, 6)) for m in (1350, -1350)]))
    if L < 3:                                                               # the bearings of the arms, and the cases of the half axles
        part('telo__bearings', 'Paint', *both(lambda k: [turned([(0, -150), (60, -150), (60, 150), (0, 150)], (k * 322, 452, z), AHEAD, 14, lod(12, 8, 6, 6)) for z in s.AXLES]))
    if L == 0:
        part('telo__shafts', 'Dark', *both(lambda k: [turned([(74, 300), (74, 420), (52, 440), (52, 480), (40, 500), (0, 503)], (0, 520, z), (k, 0, 0), 14, 8) for z in s.AXLES]))
        part('telo__rods', 'Dark', *[rod([(-760, 560, z), (760, 560, z)], 15, 6) for z in (2270, 970, -970, -2270)])


def wheels(s, L, part):
    """About their own frames: the left wheel with its outside to -x, and an arm of the suspension."""
    rod, turned, hull_of = s.rod, s.turned, s.hull_of
    lod = lambda *v: v[L]                                                   # noqa: E731
    R, W, O = s.WHEEL, s.WIDE, (-1, 0, 0)
    if L == 0:
        half = [(264, 96), (280, 117), (330, 131), (398, W), (444, 126), (468, 98)]
        part('WHEEL__tire', 'Rubber', turned([(r, -w) for r, w in half] + [(474, 0)] + half[::-1] + [(264, -96)], (0, 0, 0), O, 40, 32))
        n = 30

        def lug(P0, P1, a):
            q = []
            for P in (P0, P1):
                for x, t, h in P:
                    b = a + t / R
                    q.append((x, h * np.cos(b), h * np.sin(b)))
            return hull_of(q)
        bars, middle = [], []
        for sx in (1, -1):
            for i in range(n):
                a = (i + (0.5 if sx > 0 else 0)) * 2 * np.pi / n
                e, w = (40, 24) if i % 2 == 0 else (62, 20)
                bars.append(lug([(sx * e, -w, 468), (sx * e, w, 468), (sx * (W - 4), w + 2, 430), (sx * (W - 4), -w - 2, 430)], [(sx * (e + 2), -w + 3, R), (sx * (e + 2), w - 3, R), (sx * (W - 14), w, R - 13), (sx * (W - 14), -w, R - 13)], a))
        for i in range(n):
            a = (i + 0.25) * 2 * np.pi / n
            middle.append(lug([(-34, -22, 468), (-34, 12, 468), (34, 24, 468), (34, -12, 468)], [(-32, -19, R), (-32, 10, R), (32, 21, R), (32, -10, R)], a))
        part('WHEEL__lugs', 'Rubber', *bars, *middle)
        rim = [(0, 57), (130, 54), (192, 51), (214, 30), (236, 27), (248, 60), (252, 100), (262, 113), (280, 113), (280, 98), (266, 90), (256, 60), (254, -84), (278, -106), (276, -114), (246, -88), (242, 10), (0, 14)]
        part('WHEEL__rim', 'Wheel', turned(rim, (0, 0, 0), O, 44, 32))
        part('WHEEL__hub', 'Wheel', turned([(112, 54), (112, 79), (103, 88), (66, 92), (58, 103), (32, 105), (27, 118), (0, 122)], (0, 0, 0), O, 20, 20))
        nuts = []
        for t in np.arange(8) * np.pi / 4 + 0.2:
            nuts.append(turned([(19, 50), (19, 56), (15, 58), (14, 76), (0, 79)], (0, 160 * np.cos(t), 160 * np.sin(t)), O, 8, 6))
        nuts += [turned([(9, 87), (7, 97), (0, 98)], (0, 86 * np.cos(t), 86 * np.sin(t)), O, 6, 5) for t in np.arange(10) * np.pi / 5]
        nuts.append(rod([(-40, 0, 226), (-62, 0, 232), (-80, 4, 238)], 5, 5))
        part('WHEEL__nuts', 'Wheel', *nuts)
    else:
        q = [(264, -96), (392, -W), (462, -110), (R, -72), (R, 72), (462, 110), (392, W), (264, 96)] if L < 3 else [(264, -96), (R, -110), (R, 110), (264, 96)]
        part('WHEEL__tire', 'Rubber', turned(q + q[:1], (0, 0, 0), O, 16, lod(0, 24, 14, 10)))
        if L == 1:
            part('WHEEL__bars', 'Rubber', *[hull_of([(sx * x, h * np.cos(a + t), h * np.sin(a + t)) for x, h in ((44, 480), (44, R + 4), (110, R - 6), (128, 452), (118, 440)) for t in (-0.05, 0.05)]) for sx in (1, -1) for a in (np.arange(15) + (0.5 if sx > 0 else 0)) * 2 * np.pi / 15])
            part('WHEEL__rim', 'Wheel', turned([(0, 56), (186, 52), (214, 30), (238, 27), (250, 96), (276, 116), (260, 60), (258, -70), (270, -96)], (0, 0, 0), O, 24, 20))
            part('WHEEL__nuts', 'Wheel', *[turned([(17, 48), (15, 74), (0, 78)], (0, 160 * np.cos(t), 160 * np.sin(t)), O, 6, 5) for t in np.arange(8) * np.pi / 4 + 0.2])
        else:
            part('WHEEL__rim', 'Wheel', turned([(0, 54), (210, 42), (262, 60), (270, 96), (264, 98)], (0, 0, 0), O, 14, lod(0, 0, 14, 10)))
        part('WHEEL__hub', 'Wheel', turned([(110, 44), (106, 84), (62, 98), (30, 112), (0, 118)], (0, 0, 0), O, 16, lod(0, 14, 8, 6)), last=2)
    part('WHEEL__drum', 'Dark', turned([(0, -128), (86, -128), (96, -112), (190, -104), (212, -92), (212, 20)] if L == 0 else [(0, -118), (120, -112), (206, -90), (240, 20)], (0, 0, 0), O, 24, lod(18, 12, 8, 6)))
    # an arm, 1 m long from the hull to the wheel along z (the game makes it as long as it has to be)
    if L < 2:
        leg = lambda d: hull_of([(d + i * w, h * j, z) for z, w, h in ((0, 24, 17), (965, 17, 14)) for i in (-1, 1) for j in (-1, 1)])      # noqa: E731
        part('ARM__arm', 'Paint', leg(-88), leg(88), rod([(-116, 0, 0), (116, 0, 0)], 27, lod(10, 6, 4, 4)), rod([(-116, 0, 962), (116, 0, 962)], 24, lod(10, 6, 4, 4)))
    else:
        part('ARM__arm', 'Paint', 'box(1000,150,30,at=(500,0,0))', last=2)


PARTS = (body, front, windows, deck, tail, fenders, stowage, exhausts, bow, turret, smoke, gun, below, wheels)
