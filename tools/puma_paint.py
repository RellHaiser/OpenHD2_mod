"""What is painted where on the Puma (tools/build_puma.py): grey olive over dark yellow, worn thin, as the game's own car has it, with yellow rims; crosses, the car's number, stencils; soot, dust, wear.

Places are in metres in the game's axes (x right, y up, z ahead), in the vehicle or about a wheel's axle. Colours are 0 to 255. The picture has all its light and dirt in it and is complete without the other
two maps. `keep` gets what those are made of, for every texel: relief in metres, the highlight's colour and its gloss.
"""
import numpy as np

import puma_parts as plan
import puma_source as shape
from jeep_paint import Look, askew, mix, writing
from opel_paint import softened
from sdkfz222_paint import cross
from surf import ss

PAINT, YELLOW, BROWN, UNDER, LIGHT, DARK = (84, 87, 63), (128, 112, 72), (84, 64, 47), (92, 58, 42), (140, 138, 108), (32, 32, 25)
DUST, INK, EDGE = np.array((116.0, 104, 80)), np.array((26.0, 26, 25)), np.array((188.0, 186, 170))
LOOK = Look(paint=PAINT, camo=(YELLOW, BROWN), under=UNDER, light=LIGHT, dark=DARK, dust=tuple(DUST), dusty=0.5, zimmerit=0.0, white=0.0, number='01', ink=INK, edge=EDGE, lens=(150, 150, 136))
BASE = {'Paint': PAINT, 'Wheel': (112, 96, 60), 'Rubber': (47, 46, 45), 'Steel': (66, 65, 62), 'Dark': (24, 24, 23), 'Muffler': (80, 60, 46), 'Mirror': PAINT, 'Lens': (166, 166, 150), 'Wood': (112, 86, 56), 'White': (186, 184, 168),
        'Lamp': (110, 24, 18), 'Canvas': (104, 94, 66)}
NUMBER, PLATE = '01', 'WH-1274309'
TURRET = ('Line01', 'dymak07', 'dymak08', 'Celo_veze01', 'BARREL02_00')
at, low = (lambda z: (z + shape.SHIFT) / 1e3), (lambda y: (y - shape.DOWN) / 1e3)      # noqa: E731


def line(p, a, b):
    """How far the points p are from the line between two corners of the shape; |x| counts."""
    a, b = [np.array((abs(q[0]) / 1e3, low(q[1]), at(q[2]))) for q in (a, b)]
    q = np.stack((np.abs(p[:, 0]), p[:, 1], p[:, 2]), 1)
    t = np.clip(((q - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(q - a - t[:, None] * (b - a), axis=1)


def outline(z, y, P):
    """How far (z, y) is from an outline of the shape, below 0 within it."""
    Q = np.array([(at(a), low(b)) for a, b in P])
    d, inside = np.full(len(z), 9.0), np.zeros(len(z), bool)
    for (z0, y0), (z1, y1) in zip(Q, np.roll(Q, -1, 0)):
        e = np.array((z1 - z0, y1 - y0))
        t = np.clip(((z - z0) * e[0] + (y - y0) * e[1]) / (e @ e), 0, 1)
        d = np.minimum(d, np.hypot(z - z0 - t * e[0], y - y0 - t * e[1]))
        with np.errstate(divide='ignore', invalid='ignore'):
            inside ^= ((y0 > y) != (y1 > y)) & (z < (z1 - z0) * (y - y0) / (y1 - y0) + z0)
    return np.where(inside, -d, d)


def painted(p, n, ids, names, ao, d, noise, letters, look=LOOK, keep=None):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    level = np.array([x[2] for x in names])[ids]
    split = np.char.partition(part, '__')
    frame, piece = split[:, 0], split[:, 2]
    fixed = ~np.isin(frame, shape.WHEELS)
    turret = np.isin(frame, TURRET)
    x, y, z = p.T
    ax, mm = np.abs(x), d * 1e3
    ny = n[:, 1]
    # the turret turns: its shadow on the roof is a round one
    r = np.hypot(x, z - at(shape.AXIS))
    k = (part == 'telo__body') & (ny > 0.9)
    ao = np.where(k, 0.24 + 0.70 * ss(0.74, 1.08, r), ao)
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 18, 1), noise(p, 100, 2), noise(p, 500, 3)
    run = noise(p * (1, 0.08, 1), 55, 4)                       # what rain leaves on standing plates
    c = np.zeros((len(p), 3))
    for k_, v in BASE.items():
        c[kind == k_] = v
    up = np.clip(ny, 0, 1)
    P = np.isin(kind, ('Paint', 'Wheel')) | (kind == 'Mirror') & (n[:, 2] > -0.7)
    G = kind == 'Paint'
    relief, slot = np.zeros(len(p)), np.zeros(len(p))
    cast = np.isin(piece, ('mask', 'bosses', 'hooks', 'rearhooks', 'pivots', 'bearings')) & P

    def groove(on, dist, wide, deep, much=0.85, tone=0.35):
        """A joint, `dist` metres away: dark, and a groove in the relief."""
        k = on * ss(wide, wide * 0.45, dist) * np.where(level > 0, 0.85, 1.0)
        c[:] = mix(c, np.array(DARK) * tone, much * k)
        relief[:] -= deep * k
        slot[:] = np.maximum(slot, k)

    def bead(on, dist, wide=0.010):
        """A weld: rough, a little lighter, a dark line on both sides."""
        k = on * ss(wide, wide * 0.55, dist)
        q = noise(p, 150, 31)
        c[:] = mix(c, LIGHT, 0.25 * k * ss(0.3, 0.7, q))
        c[:] = mix(c, DARK, 0.55 * on * ss(wide * 1.5, wide * 1.05, dist) * (dist > wide * 0.9))
        relief[:] += k * (0.0026 + 0.0030 * (q - 0.5))

    def dots(on, q, size=0.0095, high=0.0022):
        """Heads of screws, `q` metres from the nearest one's middle."""
        c[:] = mix(c, DARK, 0.60 * on * ss(size * 1.75, size * 1.25, q) * (q > size * 0.95))
        c[:] = mix(c, LIGHT, 0.25 * on * ss(size, size * 0.6, q))
        relief[:] += on * high * np.sqrt(np.clip(1 - (q / size) ** 2, 0, 1))

    # ---- the paint: grey olive, brown sprayed over it, the yellow below it coming through
    c[P] = (c * (0.86 + 0.16 * big + 0.14 * mid)[:, None])[P]
    f = noise(p * (0.9, 0.7, 1.1) + 5, 1.6, 40) + 0.10 * (noise(p, 6, 41) - 0.5)
    c = np.where(G[:, None], mix(c, np.array(BROWN, float) * (0.92 + 0.16 * mid)[:, None], 0.50 * ss(0.53, 0.63, f)), c)
    f = noise(p * (1.1, 0.8, 0.9) + 31, 1.9, 42) + 0.12 * (noise(p, 7, 43) - 0.5)
    c = np.where(G[:, None], mix(c, np.array(YELLOW, float) * (0.86 + 0.2 * mid)[:, None], 0.42 * ss(0.55, 0.66, f)), c)
    # rolled armour has shallow waves, castings are rough
    relief += cast * (0.0014 * noise(p, 38, 61) + 0.0010 * noise(p, 120, 62)) + (P & ~cast) * 0.0004 * noise(p, 9, 63)
    c[cast] = mix(c, DARK, 0.13 * ss(0.50, 0.26, noise(p, 90, 62)) + 0.14 * ss(0.52, 0.30, noise(p, 30, 66)))[cast]

    # ---- joints, welds and screws that are not modelled
    C = shape.CORNERS
    k = (part == 'telo__body') & (level > 0)
    if k.any():
        for a_, b_ in (('R', 'V'), ('V', 'G'), ('G', 'N'), ('Q', 'QB'), ('J', 'J0')):
            c[:] = mix(c, DARK, 0.45 * k * ss(0.022, 0.008, line(p, C[a_], C[b_])))
    k = (part == 'telo__body') & (n[:, 2] > 0.2) & (ny > 0.3)
    if k.any():                                                 # the glacis is of three plates, screwed on
        g = k & (z > at(shape.V[2]))
        groove(g & (z < at(shape.G[2])), np.abs(x + 0.055), 0.0045, 0.003)
        groove(g & (z < at(shape.G[2])), np.abs(x - 0.565), 0.0045, 0.003)
        groove(g, np.abs(z - at(shape.G[2] - 38)), 0.0045, 0.003)
        dots(g & (z < at(shape.G[2] - 38)), np.hypot(np.minimum(np.abs(x + 0.090), np.abs(x + 0.020)), (z - at(2050)) % 0.13 - 0.065))
        dots(g & (z > at(shape.G[2] - 38)), np.hypot((x + 0.075) % 0.15 - 0.075, z - at(shape.G[2] - 10)))
    k = (part == 'telo__body') & (ny > 0.9)
    groove(k, np.minimum(np.abs(z - at(1690)), np.abs(z - at(-190))), 0.0045, 0.003)
    dots(k, np.hypot((x + 0.07) % 0.14 - 0.07, np.minimum(np.abs(z - at(1655)), np.abs(z - at(-155)))))
    k = (part == 'telo__engine') & (ny > 0.9)
    if k.any():
        groove(k, np.min([np.abs(z - at(q)) for q in (-830, -2030, -2640)], 0), 0.0045, 0.003)
        groove(k & (z < at(-830)) & (z > at(-2640)), np.abs(ax - 0.440), 0.0045, 0.003)
        dots(k & (z < at(-830)) & (z > at(-2640)), np.hypot(ax - 0.470, (z + 0.08) % 0.16 - 0.08))
    k = (part == 'telo__engine') & (np.abs(n[:, 0]) > 0.6)
    groove(k, np.abs(z - at(-1960)), 0.0045, 0.002)
    k = (part == 'telo__tub') & (np.abs(n[:, 0]) > 0.5)
    groove(k, np.min([np.abs(z - at(q)) for q in (1980, 0, -1980)], 0), 0.0045, 0.002)
    k = (part == 'Line01__walls') & (ny < 0.7)
    if k.any():
        far = k & (level > 0)
        for i in (0, -1):
            c[:] = mix(c, DARK, 0.45 * far * ss(0.020, 0.008, line(p, shape.WALLFOOT[i], shape.WALLRIM[i])))
        dots(k, np.hypot(y - low(shape.FOOT + 34), (z + 0.10) % 0.20 - 0.10) + 9 * (np.abs(n[:, 0]) < 0.6))
    k = (part == 'Line01__walls') & (ny > 0.9)
    groove(k, np.minimum(np.abs(z - at(1175)), np.abs(z - at(180))), 0.0045, 0.003)
    dots(k, np.hypot((x + 0.08) % 0.16 - 0.08, np.minimum(np.abs(z - at(1205)), np.abs(z - at(150)))))
    # the fender: doors far off, screws along the wheel arches, a pressed bead along the top
    k = np.isin(piece, ('fender', 'guard')) & (np.abs(n[:, 0]) > 0.8) & (x * n[:, 0] > 0)
    if k.any():
        s = np.flatnonzero(k)
        q = np.min([np.abs(outline(z[s], y[s], P_)) for P_ in plan.DOORS], 0)
        e = np.full(len(p), 9.0)
        e[s] = q
        groove(k, e - 0.002, 0.0060, 0.003, 0.9)
        groove(k, np.abs(z - at(-430)), 0.0045, 0.002)
        groove(k, np.minimum(np.abs(z - at(2215)), np.abs(z - at(-2245))), 0.0045, 0.002)
    k = np.isin(piece, ('fender', 'guard')) & (ny > 0.5)
    if k.any():
        groove(k, np.abs(z - at(-430)), 0.0045, 0.002)
        dots(k, np.hypot(ax - 1.115, (z + 0.17) % 0.34 - 0.17))
    k = (part == 'telo__floor') & (ny > 0.7)                    # tread plate
    if k.any():
        a_, b_ = (x + z) / 0.034, (x - z) / 0.034
        q = np.maximum(np.abs(a_ % 1 - 0.5) * 3.2, np.abs(b_ % 2 - 1.0) * 1.1)
        q = np.where(np.floor(a_) % 2 > 0, q, np.maximum(np.abs(b_ % 1 - 0.5) * 3.2, np.abs(a_ % 2 - 1.0) * 1.1))
        t = k * ss(0.95, 0.55, q)
        relief += 0.0022 * t
        c = mix(c, LIGHT, 0.20 * t)
        c = mix(c, DARK, 0.25 * k * (1 - t))
    # flaps over the windows: their slits
    k = piece == 'visor'
    if k.any():
        for fr, (cx, cy, cz), w in (('Box04', (plan.VISOR[0], plan.VISOR[1], None), 0.080), ('Box12', (plan.REARVISOR[0], plan.REARVISOR[1], None), 0.080), ('Box13', (None, *plan.SIDEVISOR), 0.080), ('Box14', (None, *plan.SIDEVISOR), 0.080), ('telo', (None, *plan.AFTVISOR), 0.085)):
            s = k & (frame == fr)
            along = (x - cx / 1e3) if cx is not None else (z - at(cz))
            lift = (y - low(cy)) * 1.10
            q = np.maximum(np.abs(along) - w, np.abs(lift) - 0.0085)
            c[s & (q < 0)] = (16, 16, 15)
            relief[s & (q < 0)] -= 0.006
            c[:] = mix(c, LIGHT, 0.35 * s * ss(0.012, 0.004, q) * (q > 0))
            relief += s * 0.003 * ss(0.014, 0.004, q) * (q > 0)
    # gratings and slats where they are only painted
    k = (piece == 'grilles') & (level > 1) & (ny > 0.7)
    c[k] = np.where(((z % 0.034 < 0.019) & (np.abs(x) > 0.012) & (np.abs(x) < plan.GRILLE[0] / 1e3 - 0.034))[:, None], c * 0.22, c)[k]
    k = (piece == 'intakes') & (ny < 0.75)
    if k.any():
        q = np.abs(((z if True else x) / 0.030) % 1 - 0.5) < 0.27
        q &= (np.abs(n[:, 0]) > 0.4) & (y > low(shape.deck_y(-1490)) + 0.022) & (y < low(shape.deck_y(-1490)) + 0.050)
        c[k & q] = (20, 20, 18)
        relief[k & q] -= 0.004
    # a muzzle brake far off
    bx, by = shape.GUN[0] / 1e3, low(shape.GUN[1])
    k = (part == 'BARREL02_00__brake') & (level > 1)
    if k.any():
        t = np.abs(np.arctan2(y - by, np.abs(x - bx)))
        for a_, b_ in plan.WINDOWS:
            c[k & (t < np.radians(90 - plan.WALL)) & (z > at(a_)) & (z < at(b_))] = (18, 18, 17)

    # ---- light and rain on the paint
    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[P] = mix(c, LIGHT, 0.17 * sky)[P]
    steep = ss(0.80, 0.45, np.abs(ny)) * fixed
    c[P] = mix(c, DARK, 0.26 * ss(0.56, 0.88, run) * steep)[P]
    c[P] = mix(c, LIGHT, 0.12 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 40, 5)) * steep)[P]

    # ---- crosses, numbers, stencils
    worn = np.clip(0.94 - 0.62 * ss(0.54, 0.76, 0.6 * mid + 0.4 * fine) - 0.25 * ss(0.5, 0.75, run), 0, 1)
    q = np.zeros(len(p), int)
    k = (part == 'Line01__walls') & (np.abs(n[:, 0]) > 0.6)
    q[k] = cross(z - at(455), (y - low(2030)) * 1.07, 0.150)[k]
    k = (part == 'telo__flap') & (n[:, 2] < -0.6)
    q[k] = cross(x - 0.245, (y - low(1330)) * 1.07, 0.075)[k]
    c = mix(c, EDGE, worn * (q == 1))
    c = mix(c, INK, worn * (q == 2))

    def words(s, what, u, v, tall, tone=EDGE, squeeze=1.0, much=1.0):
        im = softened(letters(what), tall, 0.0012 if tall < 0.05 else 0.0022)
        wide = tall * im.shape[1] / im.shape[0] * squeeze
        c[s] = mix(c[s], tone, much * worn[s] * writing(im, u + wide / 2, v + tall / 2, wide, tall))
    s = np.flatnonzero((part == 'Line01__walls') & (np.abs(n[:, 0]) > 0.6))
    if len(s):
        words(s, NUMBER, np.sign(-x[s]) * -(z[s] - at(120)), (y[s] - low(2035)) * 1.07, 0.200)
        for i, t in enumerate(('ACHTUNG! KEINE BRENNSTOFFE', 'NICHT AUFSTEIGEN')):
            words(s, t, np.sign(x[s]) * (z[s] - at(390)), y[s] - low(1852 - 34 * i), 0.022, much=0.85)
    outer = (np.abs(n[:, 0]) > 0.8) & (x * n[:, 0] > 0)
    s = np.flatnonzero((piece == 'fender') & outer)
    if len(s):
        for z0 in shape.AXLES:
            words(s, '4 atü', np.sign(x[s]) * (z[s] - at(z0)), y[s] - low(1148), 0.062, much=0.85)
    s = np.flatnonzero((piece == 'doors') & outer)
    if len(s):
        words(s, NUMBER, np.sign(x[s]) * (z[s] - at(1300)), y[s] - low(1080), 0.125)
    for name, x0, way, v in (('telo__nosenumber', plan.NOSE[0], -1, (y - low(plan.NOSE[1])) * 1.45), ('telo__number', plan.PLATE[0], 1, (y - low(plan.PLATE[1])) * 1.08)):
        s = np.flatnonzero((part == name) & (n[:, 2] * way < -0.5))
        if len(s):                                              # white, a black edge, black figures
            u = way * (x[s] - x0 / 1e3)
            im = letters(PLATE)
            words(s, PLATE, u, v[s], 0.066, INK, 0.440 / (0.066 * im.shape[1] / im.shape[0]))
            c[s] = mix(c[s], INK, 0.85 * worn[s] * ((np.abs(u) > plan.PLATE[2] / 2e3 - 0.008) | (np.abs(v[s]) > plan.PLATE[3] / 2e3 - 0.007)))
    k = (kind == 'White') & (ss(0.60, 0.72, 0.5 * mid + 0.3 * fine + 0.2 * run) > 0)
    c[k] = mix(c, (112, 106, 88), 0.20 * ss(0.56, 0.72, 0.5 * mid + 0.3 * fine + 0.2 * run))[k]
    k = (piece == 'mirror') & (n[:, 2] < -0.7)
    c[k] = (112, 122, 128)
    s = np.flatnonzero((piece == 'case') & outer & (part != 'none'))
    if len(s):
        words(s, NUMBER, np.sign(x[s]) * (z[s] - at(-2010)), y[s] - low(1355), 0.095)

    # ---- wear: edges rubbed light, chips to the primer and to steel, rust that runs
    behind = ss(at(-400), at(-1400), z) * fixed * ~turret
    rub = ss(6.0, 0.8, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[P] = mix(c, LIGHT, 0.38 * rub)[P]
    chip = ss(0.60, 0.68, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(4, 0.4, mm)) * ss(6, 1, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[P] = mix(c, UNDER, 0.66 * chip)[P]
    spot = ss(0.70, 0.77, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[P] = mix(c, UNDER, 0.48 * spot)[P]
    rust = ss(0.62, 0.76, 0.5 * mid + 0.5 * fine) * (ss(5, 0.5, mm) * ss(0.45, 0.65, big) + 0.30 * ss(0.9, 0.4, y) * fixed)
    rust = np.maximum(rust, behind * 0.30 * ss(0.44, 0.72, 0.35 * mid + 0.40 * fine + 0.25 * noise(p, 50, 13)))
    rust = np.maximum(rust, 0.42 * ss(0.66, 0.84, noise(p * (1, 0.10, 1), 34, 12)) * ss(0.50, 0.68, big) * steep)
    c[P] = mix(c, (104, 72, 48), 0.48 * rust)[P]
    relief -= P * 0.00030 * np.clip(chip + spot, 0, 1)
    metal = P * ss(0.74, 0.84, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.22 * ss(2.5, 0.3, mm)) * ss(3.0, 0.4, mm)
    # boots and hands: on the fenders where the crew climbs up, round the hatches
    near = np.min([np.hypot(x - a_ / 1e3, z - at(b_)) for a_, b_ in plan.HATCHES[0]], 0) - plan.HATCHES[1] / 1e3
    worn_ = up * (turret * ss(0.16, 0.02, near) + ~turret * fixed * np.isin(piece, ('fender', 'guard')) * ss(0.9, 0.2, np.minimum(np.abs(z - at(900)), np.abs(z - at(-700)))) * 0.8) * ss(0.42, 0.66, 0.5 * mid + 0.5 * fine)
    metal = np.maximum(metal, 0.35 * worn_ * P)
    c = mix(c, (132, 128, 116), 0.60 * metal)
    k = np.isin(kind, ('Muffler', 'Steel', 'Wood', 'Canvas'))
    c[k] = (c * (0.74 + 0.32 * mid + 0.22 * fine)[:, None])[k]
    k = np.isin(kind, ('Muffler', 'Steel'))
    c[k] = mix(c, (112, 72, 46), 0.36 * ss(0.45, 0.72, 0.6 * mid + 0.4 * fine) * np.where(kind == 'Steel', 0.6, 1.0))[k]
    c[k] = mix(c, (126, 122, 112), 0.45 * ss(4.0, 0.5, mm) * ss(0.3, 0.65, mid) * (kind == 'Steel'))[k]
    k = kind == 'Wood'
    if k.any():
        c[k] = (c * (0.80 + 0.36 * noise(p * (60, 60, 3.0), 3, 17))[:, None])[k]
    relief += np.isin(kind, ('Muffler', 'Steel')) * 0.0009 * (fine - 0.5)
    # oil under the caps, soot round the exhausts and at the muzzle
    cap = np.min([np.hypot(x - a_ / 1e3, z - at(b_)) for a_, b_ in plan.CAPS], 0)
    oil = fixed * ~turret * (y > low(1400)) * np.maximum(ss(0.30, 0.08, cap + 0.10 * (mid - 0.5)) * 0.55, ss(0.55, 0.75, 0.6 * noise(p * (1, 0.3, 1), 24, 14) + 0.4 * mid) * behind * up * 0.30)
    c = mix(c, (36, 32, 25), oil * P)
    t = plan.TIP
    soot = fixed * ~turret * ss(0.55, 0.05, np.hypot(np.hypot(ax - t[0] / 1e3, (y - low(t[1])) * 0.8), np.maximum(z - at(t[2]), 0) * 1.6 + np.maximum(at(t[2]) - z, 0) * 0.55))
    c = mix(c, (26, 25, 23), 0.72 * soot * (0.6 + 0.6 * mid).clip(0, 1))
    k = np.isin(part, ('BARREL02_00__brake', 'BARREL02_00__cheeks'))
    c[k] = mix(c, (36, 34, 31), 0.58 * ss(0.25, 0.65, 0.5 * mid + 0.5 * fine))[k]
    k &= (np.hypot(x - bx, y - by) < 0.047) & (z < at(shape.MUZZLE - 8))
    c = mix(c, (17, 16, 15), 0.88 * k)

    # ---- wheels: the two holes in the disc, its nuts far off, the tyre's writing
    rr, a = np.hypot(y, z), np.arctan2(y, z)
    k = (frame == 'WHEEL') & (piece == 'rim') & (n[:, 0] < -0.2)
    if k.any():
        t = np.minimum(np.abs(a - np.pi / 4), np.abs(a + np.pi * 3 / 4))
        q = np.maximum(np.abs(rr - 0.197) - 0.012, t * 0.197 - 0.036)
        c[k] = mix(c, (15, 15, 14), 0.95 * ss(0.002, -0.002, q))[k]
        c[k] = mix(c, LIGHT, 0.25 * ss(0.008, 0.002, q) * (q > 0.001))[k]
        relief -= k * 0.006 * ss(0.002, -0.004, q)
    k = (frame == 'WHEEL') & (piece == 'rim') & (level > 1) & (n[:, 0] < -0.2)
    if k.any():
        q = np.hypot(rr - 0.160, (np.abs(((a - 0.2) / (np.pi / 4)) % 1 - 0.5) - 0.5) * np.pi / 4 * 0.160)
        c[k] = mix(c, DARK, 0.6 * ss(0.030, 0.020, q))[k]
    k = (frame == 'WHEEL') & (kind == 'Wheel')                 # grease and dust on the hubs, rubbed rims
    c[k] = mix(c, (40, 36, 28), 0.45 * ss(0.125, 0.08, rr) * ss(0.35, 0.65, mid) + 0.35 * ss(0.235, 0.255, rr) * ss(0.4, 0.7, fine))[k]
    k = piece == 'tire'
    c[k] = mix(c, (78, 74, 66), 0.25 * ss(0.3, 0.7, mid))[k]
    relief += k * 0.0016 * (ss(0.0035, 0.0015, np.abs(rr - 0.330)) + ss(0.0035, 0.0015, np.abs(rr - 0.415)))
    k = np.isin(piece, ('lugs', 'bars'))
    c[k] = mix(c, (86, 80, 70), 0.45 * ss(0.476, 0.489, rr) * ss(0.25, 0.6, mid))[k]
    k = kind == 'Lens'
    c[k] = mix(c * (0.80 + 0.25 * mid)[:, None], (66, 62, 52), 0.5 * ss(0.5, 0.8, 0.5 * mid + 0.5 * fine))[k]

    # ---- dust and mud: thrown up by the wheels, lying on what is flat
    lowly = np.where(fixed, ss(1.05, 0.30, y), np.where(frame == 'ARM', 0.8, 0.42))
    much = np.where(np.isin(kind, ('Lens', 'Dark')), 0.4, 1.0) * np.where(frame == 'BARREL02_00', 0.4, 1.0)
    amount = (0.04 + 0.48 * lowly * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.16 * up * ss(0.30, 0.75, mid)) * much
    arch = np.min([np.hypot(z - at(q), y - low(shape.WHEEL)) for q in shape.AXLES], 0)
    amount += 0.30 * np.isin(piece, ('fender', 'guard', 'doors', 'lip')) * ss(0.86, 0.58, arch + 0.12 * (mid - 0.5)) * ss(0.2, 0.7, 0.5 * big + 0.5 * fine)
    splash = ss(0.60, 0.74, 0.5 * noise(p, 45, 11) + 0.5 * fine) * lowly * much
    dust = np.clip(amount + 0.28 * splash, 0, 0.85) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, DUST * (0.84 + 0.25 * fine[:, None]), dust)
    relief += 0.0012 * splash * fine
    c = mix(c, (46, 41, 33), 0.50 * (fixed & (ny < -0.5) & (y < 1.1)))

    # ---- grime in the corners, light from above
    c = mix(c, np.array(DARK, float) * 0.45, 0.50 * ss(0.55, 0.10, ao))
    c *= ((0.34 + 0.66 * ao ** 1.05) * (0.95 + 0.13 * ny))[:, None]
    shine = np.clip(n @ np.array((-0.3, 0.85, 0.42)), 0, 1) ** 9 * ao
    c += (shine * np.where(P, 7, 2))[:, None] * np.array((1.0, 0.99, 0.94))

    if keep is not None:
        light, rough = np.full(len(p), 0.10), np.full(len(p), 0.75)
        for k_, l, r_ in (('Paint', 0.12, 0.68), ('Wheel', 0.12, 0.66), ('Muffler', 0.07, 0.85), ('Steel', 0.32, 0.46), ('Dark', 0.05, 0.80), ('Rubber', 0.07, 0.72), ('Lens', 0.60, 0.20), ('Wood', 0.10, 0.60), ('White', 0.16, 0.55), ('Lamp', 0.45, 0.25)):
            light[kind == k_], rough[kind == k_] = l, r_
        light = np.where(P, light * (0.75 + 0.5 * mid) + 0.10 * rub, light * (0.80 + 0.4 * mid))
        light = light * (1 - 0.65 * np.clip(chip + spot + rust, 0, 1) * P) * (1 - 0.8 * soot)
        light += (0.55 - light) * 0.85 * metal + (0.30 - light) * 0.7 * oil * P
        rough = rough - 0.12 * rub * P + 0.18 * np.clip(rust + chip, 0, 1) * P - 0.18 * metal - 0.25 * oil * P + 0.14 * (fine - 0.5)
        light *= (1 - 0.85 * np.clip(dust * 1.3, 0, 1)) * (1 - 0.95 * slot) * np.clip(ao, 0, 1) ** 0.8
        rough += 0.25 * dust
        keep['light'] = np.repeat(light[:, None], 3, 1)
        keep['gloss'] = np.clip(-0.4 * np.log2(np.clip(rough, 0.16, 1)), 0, 1)      # docs/Weapon_Pipeline.md: the gloss for a roughness
        keep['relief'] = relief + P * 0.00012 * (grit - 0.5)
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look=LOOK, keep=None):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters)
    noise = askew(noise)
    big, mid, fine = noise(p, 4, 20), noise(p, 17, 21), noise(p, 95, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.42
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    c = mix(c, rust * 0.80, 0.72 * ss(0.42, 0.64, soft))
    c = mix(c, (15, 14, 13), 0.70 * ss(0.50, 0.68, 0.6 * noise(p, 6, 23) + 0.4 * mid))
    return mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
