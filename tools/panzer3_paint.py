"""What is painted where on the Panzer III (tools/build_panzer3.py): its three paints, crosses and numbers, welds and bolts, gratings, the fenders' tread, dust, wear, soot.

Places are in metres in the game's axes (x right, y up, z ahead), in the tank or about a wheel's axle. Colours are 0 to 255.
The game has no light of its own for gloss or dirt, so all of it is in the texture. What a wheel needs (heads) and a weld (seam) is that of tiger_paint.py.
"""
import numpy as np

import panzer3_parts as plan
import panzer3_source as shape
from jeep_paint import Look, askew, mix, spots, writing
from sdkfz222_paint import cross
from surf import ss
from tiger_paint import heads, seam
from tiger_paint import BASE as TIGER

# 1939 to 1941: dark grey all over, white numbers
EUROPE = Look(paint=(86, 90, 94), camo=(), under=(92, 62, 52), light=(126, 131, 134), dark=(48, 50, 53), dust=(116.0, 104, 84), dusty=0.70, zimmerit=0.0, white=0.0,
              number='221', ink=(204, 204, 196), edge=None, lens=(176, 178, 170))
# Libya: sand, sprayed over the grey, which comes through again
DESERT = Look(paint=(152, 126, 84), camo=(), under=(84, 86, 88), light=(188, 164, 120), dark=(96, 76, 48), dust=(162.0, 138, 98), dusty=0.95, zimmerit=0.0, white=0.0,
              number='614', ink=(142, 34, 28), edge=(200, 194, 176), lens=(168, 168, 156))
# Russia: whitewash over the grey, which rain, boots and hands take off again
WINTER = Look(**{**EUROPE.__dict__, 'white': 1.0, 'number': '433', 'ink': (138, 32, 28), 'edge': None, 'dust': (100.0, 90, 74), 'dusty': 0.6})
BASE = dict(TIGER, Track=(68, 63, 59), Canvas=(92, 88, 68), Muffler=(96, 64, 46))
AXIS, ROOF, DECK = shape.AXIS / 1e3, shape.ROOF / 1e3, shape.DECK / 1e3
TURRET = ('vez', 'Mesh01', 'Mesh04', 'Box04', 'Box19', 'poklop', 'Celo_veze01', 'BARREL02_00')
WHEELS = ('ROA', 'SPR', 'IDL')
ROLLERS = ('Cylinder46', 'Cylinder47', 'Cylinder48', 'Cylinder21', 'Cylinder22', 'Cylinder04')
HATCHES = (0.225, 0.765), (-0.640, -0.005)               # the glacis' hatches, across


def turning(p, n, frame, piece, ao):
    """The turret's shadow on the deck as a round one: the turret turns, its outline must not stay behind in the paint."""
    deck = np.isin(piece, ('upper', 'deckhatches', 'airboxes')) & (n[:, 1] > 0.6) & (p[:, 1] > DECK - 0.12)
    r = np.hypot(p[:, 0], p[:, 2] - AXIS)
    ao = np.where(deck & (r < 1.5), np.maximum(ao, 0.72), ao)
    return np.where(deck & (r < 1.12), 0.22 + 0.70 * ss(0.80, 1.10, r), ao)


def bolt_places():
    fz, gy, dy = (lambda v: shape.front_z(v * 1e3) / 1e3), (lambda v: float(shape.glacis_y(v * 1e3)) / 1e3), (lambda v: float(shape.deck_y(v * 1e3)) / 1e3)
    q = [(x, gy(z), z) for x in (-0.90, 0.90) for z in (1.86, 2.02, 2.18, 2.34, 2.48)] + [(x, gy(2.33), 2.33) for x in (-0.55, -0.2, 0.2, 0.55)]
    gx = shape.GUNNER / 1e3
    q += [(gx + a, 1.282 + v, fz(1.282 + v) + 0.044) for a in (-0.135, 0.135) for v in (-0.120, 0.120)]
    q += [(a, v, fz(v)) for a in (-0.90, 0.90) for v in (1.16, 1.27, 1.38)]
    q += [(s * 0.90, dy(z), z) for s in (-1, 1) for z in np.arange(-2.15, -1.6, 0.18)]
    q += [(x, dy(-2.40), -2.40) for x in np.arange(-0.85, 0.9, 0.17)]
    q += [(s * x, 1.130, -2.45) for s in (-1, 1) for x in np.arange(0.12, 0.92, 0.10)]
    q += [(s * x, 0.93, -2.62) for s in (-1, 1) for x in np.arange(0.16, 0.92, 0.19)]
    q += [(s * 0.94, 1.40, z) for s in (-1, 1) for z in np.arange(-0.45, 1.75, 0.22)]
    c = shape.CUPOLA[0] / 1e3, shape.CUPOLA[1] / 1e3
    q += [(c[0] + 0.330 * np.sin(a), ROOF + 0.268, c[1] + 0.330 * np.cos(a)) for a in np.arange(16) * np.pi / 8]
    return np.array(q)


def turret_joints(p, n, part):
    """Where the turret's roof and the drum in its front have a joint, and how far off it every point is."""
    x, _, z = p.T
    yield (part == 'vez__walls') & (n[:, 1] > 0.6), np.minimum(np.abs(z - 0.28), np.where(z > 0.28, np.abs(np.abs(x) - 0.05), 9))
    yield (part == 'vez__drum') & (np.abs(n[:, 0]) < 0.3), np.minimum(np.abs(np.abs(x) - 0.615), 9)


def painted(p, n, ids, names, ao, d, noise, letters, look):
    noise = askew(noise)
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    split = np.char.partition(part, '__')
    frame, piece = split[:, 0], split[:, 2]
    ao = turning(p, n, frame, piece, ao)
    wheel = np.isin(frame, WHEELS)
    turret = np.isin(frame, TURRET)
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 17, 1), noise(p, 90, 2), noise(p, 420, 3)
    run = noise(p * (1, 0.07, 1), 52, 4)                       # what rain leaves on standing plates
    base = dict(BASE, Paint=look.paint, Wheel=look.paint, Lens=look.lens)
    c = np.zeros((len(p), 3))
    for k, v in base.items():
        c[kind == k] = v
    disc = (part == 'ROA__far') & (np.abs(n[:, 0]) > 0.7) & (np.hypot(y, z) < 0.198)          # one piece far off: its disc is paint
    disc |= (piece == 'far') & np.isin(frame, ROLLERS) & (np.abs(n[:, 0]) > 0.7) & (np.min([np.hypot(y - shape.ROLLERS[1] / 1e3, z - v / 1e3) for v in shape.ROLLERS[0]], 0) < 0.104)
    kind = np.where(disc, 'Wheel', kind)
    c[disc] = look.paint
    P = np.isin(kind, ('Paint', 'Wheel'))
    up = np.clip(n[:, 1], 0, 1)
    flat, side = n[:, 1] > 0.9, np.abs(n[:, 1]) < 0.45

    # ---- the paint: patches, camouflage with soft edges
    c[P] = (c * (0.90 + 0.12 * big + 0.10 * mid)[:, None])[P]
    shift = np.where(wheel, 7.0, 0.0)[:, None]
    for i, tone in enumerate(look.camo):
        f = noise(p * (0.8, 0.60, 1.25) + shift + 13.1 * i, 1.05, 40 + i) + 0.14 * (noise(p, 5, 44 + i) - 0.5) + 0.05 * (fine - 0.5)
        k = ss(0.545, 0.600, f) * np.where(kind == 'Wheel', 0.35, 1.0)
        c = np.where(P[:, None], mix(c, np.array(tone, float) * (0.92 + 0.16 * mid)[:, None], 0.92 * k), c)

    # ---- whitewash
    if look.white:
        there = ss(0.70, 0.50, 0.5 * noise(p, 2.2, 62) + 0.3 * mid + 0.2 * fine + 0.10 * ss(14, 0, mm) + 0.10 * (run - 0.5) * side)
        there *= np.where(wheel, 0.55, np.where(flat, 0.80, 1.0)) * np.where(np.isin(frame, ('BARREL02_00',)), 0.85, 1.0)
        there *= np.where(np.isin(piece, ('lid', 'pads', 'deckpads', 'door')), 0.55, 1.0)
        q = np.array((190.0, 190, 183)) * (0.88 + 0.12 * mid + 0.10 * fine)[:, None]
        c = np.where(P[:, None], mix(c, q, 0.90 * there), c)

    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[P] = mix(c, look.light, 0.20 * sky)[P]
    steep = ss(0.60, 0.30, np.abs(n[:, 1])) * ~wheel
    c[P] = mix(c, look.dark, 0.36 * ss(0.56, 0.86, run) * steep)[P]
    c[P] = mix(c, look.light, 0.18 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 34, 5)) * steep)[P]

    # ---- the fenders' tread: lozenges pressed into the sheet
    k = (piece == 'fender') & (n[:, 1] > 0.4)
    a, e = (x + z) / 0.052, (x - z) / 0.052
    q = np.abs(a - np.floor(a) - 0.5) * 2, np.abs(e - np.floor(e) - 0.5) * 2
    turn = (np.floor(a) + np.floor(e)) % 2 == 0
    knob = np.where(turn, ss(0.62, 0.30, q[0]) * ss(0.95, 0.75, q[1]), ss(0.62, 0.30, q[1]) * ss(0.95, 0.75, q[0]))
    c[k] = (c * (0.90 + 0.22 * knob * (0.5 + 0.7 * mid))[:, None])[k]

    # ---- joints and bolts
    upper = part == 'telo__upper'
    k = upper & (np.abs(n[:, 0]) > 0.8)
    fz = (shape.FOOT[0] - (y * 1e3 - shape.FOOT[1]) * shape.tan(9)) / 1e3
    c[k] = seam(c, np.minimum(np.abs(z - fz + 0.032), np.abs(z + 0.62)), look, mid)[k]
    k = upper & (n[:, 1] > 0.6)
    way = np.minimum.reduce([np.abs(z - 1.05), np.abs(z + 0.62), np.abs(z + 1.50), np.where((z < -0.62) & (z > -2.23), np.abs(x), 9), np.where(z > 1.05, np.abs(np.abs(x) - 0.90), 9)])
    c[k] = seam(c, way, look, mid)[k]
    k = (part == 'telo__tub') & (n[:, 1] > 0.6)          # the hatches in the glacis
    way = np.full(len(p), 9.0)
    for x0, x1 in HATCHES:
        e = np.maximum(np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(z - 1.985) - 0.135)
        way = np.minimum(way, np.abs(e))
    c[k] = seam(c, np.minimum(way, np.abs(np.abs(x) - 0.872)), look, mid)[k]
    k = (part == 'telo__tub') & (np.abs(n[:, 0]) > 0.8)
    c[k] = seam(c, np.minimum(np.abs(z - 1.86), np.abs(z + 1.82)), look, mid)[k]
    k = (part == 'telo__tub') & (n[:, 2] > 0.4)
    c[k] = seam(c, np.minimum(np.abs(np.abs(x) - 0.895), np.abs(y - 0.700)), look, mid)[k]
    for k, way in turret_joints(p, n, part):
        c[k] = seam(c, way, look, mid)[k]
    k = np.isin(frame, ('Krabice02', 'Krabice03')) & (kind == 'Paint') & (np.char.find(piece, 'can') < 0)
    c[k] = seam(c, np.where(np.abs(n[:, 1]) < 0.5, np.abs(y - 1.335), 9), look, mid)[k]
    k = piece == 'cans'                                   # the cross pressed into a jerry can
    if k.any():
        cz = np.where(z > -1.95, -1.80, -2.09)
        u, v = np.abs(z - cz) / 0.122, np.abs(y - 1.415) / 0.150
        e = np.where(np.maximum(u, v) < 1.05, np.minimum(np.abs(u - v), np.abs(np.maximum(u, v) - 1)) * 0.13, 9)
        c[k & (np.abs(n[:, 0]) > 0.7)] = mix(c, np.array(look.dark, float) * 0.6, 0.55 * ss(0.011, 0.003, e))[k & (np.abs(n[:, 0]) > 0.7)]
    use = np.isin(part, ('telo__upper', 'telo__tub', 'telo__mgframe', 'Box01__strip', 'telo__overhang', 'poklop__drum', 'poklop__lid')) & (n[:, 1] > -0.3)
    s = np.flatnonzero(use)
    if len(s):
        e = spots(p[s], bolt_places(), 0.03)[0] * 1e3
        c[s] = mix(c[s], np.array(look.dark, float) * 0.45, 0.75 * ss(17, 13, e))
        c[s] = mix(c[s], look.light, 0.50 * ss(11, 8, e))

    # ---- the engine's gratings: a mesh over the dark
    k = (piece == 'intakes') & (n[:, 1] > 0.6)
    if k.any():
        a, e = (np.abs(x) * 1e3 + z * 1e3) % 34 - 17, (np.abs(x) * 1e3 - z * 1e3) % 34 - 17
        wire = np.minimum(np.abs(a), np.abs(e))
        q = np.tile((20.0, 19, 18), (len(p), 1)) * (0.8 + 0.4 * fine)[:, None]
        q = mix(q, np.array(look.paint, float) * 0.92, 0.95 * ss(6.5, 3.0, wire))
        bar = np.abs((z * 1e3) % 170 - 85)
        q = mix(q, np.array(look.paint, float) * 0.95, ss(11, 7, bar))
        c[k] = mix(q, look.dust, 0.20 * ss(0.4, 0.7, mid))[k]

    # ---- crosses and numbers
    worn = 0.92 - 0.55 * ss(0.52, 0.75, 0.6 * mid + 0.4 * fine)
    q = np.zeros(len(p), int)
    k = upper & (np.abs(n[:, 0]) > 0.8)
    q[k] = cross(z + 0.38, y - 1.332, 0.092)[k]
    k = (part == 'telo__overhang') & (n[:, 2] < -0.4) & (n[:, 1] > 0.3)
    q[k] = cross(x + 0.62, np.hypot(y - 1.106, z + 2.452) - 0.135, 0.100)[k]
    c = mix(c, (208, 204, 192), worn * (q == 1))
    c = mix(c, (26, 26, 27), worn * (q == 2))
    im = np.pad(letters(look.number), 9)
    wide_ = im.copy()                                    # its edge
    for _ in range(6):
        wide_ = np.maximum.reduce([wide_] + [np.roll(wide_, s_, ax) for ax in (0, 1) for s_ in (-1, 1)])
    ratio = im.shape[1] / im.shape[0]
    wall = np.isin(piece, ('walls', 'visor'))
    for k, u, v, tall in ((wall & (np.abs(x) > 0.5) & (np.abs(n[:, 0]) > 0.6) & (z > 0.25), (z - 0.66) * np.sign(x), y - 1.735, 0.30), (wall & (n[:, 2] < -0.6), x, y - 1.640, 0.25)):
        s = np.flatnonzero(k)
        wide = tall * ratio
        for pic, tone in ((wide_, look.edge), (im, look.ink)):
            if tone is not None:
                c[s] = mix(c[s], tone, worn[s] * writing(pic, u[s] + wide / 2, v[s] + tall / 2, wide, tall))

    # ---- wear: edges rubbed light, then through to the primer, bare steel at the sharpest
    rub = ss(8.0, 1.0, mm) * ss(0.28, 0.7, 0.6 * mid + 0.4 * fine)
    c[P] = mix(c, look.light, (0.42 if not look.white else 0.15) * rub)[P]
    chip = ss(0.60, 0.68, 0.40 * mid + 0.35 * fine + 0.25 * grit + 0.13 * ss(6, 0.6, mm)) * ss(9, 1.5, mm) * (0.15 + 0.85 * ss(0.42, 0.62, big))
    c[P] = mix(c, look.under, 0.70 * chip)[P]
    spot = ss(0.70, 0.76, 0.5 * mid + 0.35 * fine + 0.15 * grit) * (0.35 + 0.65 * up)
    c[P] = mix(c, look.under, 0.50 * spot)[P]
    trod = P & flat & (piece == 'fender') & (np.abs(z) < 1.2) | np.isin(piece, ('lid',)) & flat
    c[trod] = mix(c, (92, 86, 76), 0.35 * ss(0.45, 0.7, 0.5 * mid + 0.5 * fine))[trod]
    k = kind == 'Steel'
    c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
    c[k] = mix(c, (112, 111, 108), 0.5 * ss(4.5, 0.4, mm) * ss(0.25, 0.6, mid))[k]
    c[k] = mix(c, (96, 66, 46), 0.35 * ss(0.55, 0.75, 0.5 * mid + 0.5 * fine))[k]
    k = piece == 'cable'                                  # twisted wire
    c[k] = (c * (0.78 + 0.34 * np.sin(x * 2 * np.pi / 0.040 + (y - z) * 90))[:, None])[k]
    k = kind == 'Track'
    c[k] = mix(mix(c, (84, 66, 54), 0.35 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (128, 122, 112), 0.45 * ss(5, 0.6, mm) * ss(0.3, 0.6, mid))[k]
    k = kind == 'Wood'
    c[k] = (c * (0.72 + 0.45 * noise(p * (0.12, 1, 1) + 3, 220, 8))[:, None])[k]
    k = kind == 'Muffler'
    if k.any():
        c[k] = mix(mix(c, (134, 84, 52), 0.6 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (44, 40, 38), 0.60 * ss(0.46, 0.75, noise(p, 7, 9)) + 0.35 * ss(0.62, 0.52, y))[k]
    k = kind == 'Canvas'                                  # rolled tarpaulins: folds along them
    c[k] = (c * (0.72 + 0.45 * noise(p * (1, 1, 0.10) + 5, 60, 8) + 0.10 * (fine - 0.5))[:, None])[k]
    k = kind == 'Lens'
    c[k] = (c * (0.75 + 0.18 * np.sin(x * 700))[:, None])[k]

    # ---- the wheels
    r = np.hypot(y, z)
    pit = np.array((20.0, 19, 18))
    W = kind == 'Wheel'
    out = np.abs(n[:, 0]) > 0.6
    if wheel.any():
        k = W & out & (frame == 'ROA')                    # eight holes round the hub
        a = (np.arctan2(y, z) + np.pi / 8) % (np.pi / 4) - np.pi / 8
        e = np.hypot(r * np.cos(a) - 0.134, r * np.sin(a))
        c[k] = mix(mix(c, look.light, 0.35 * ss(0.034, 0.028, e)), pit, 0.92 * ss(0.0265, 0.0235, e))[k]
        for f_, rings in (('ROA', ((0.186, 16, 0.0060), (0.062, 8, 0.0085))), ('SPR', ((0.360, 16, 0.0085), (0.171, 16, 0.0095), (0.098, 8, 0.0100))), ('IDL', ((0.308, 16, 0.0070), (0.120, 8, 0.0085)))):
            for i, (r_, many, size) in enumerate(rings):
                c = heads(c, y, z, r_, many, size, look, W & out & (frame == f_), 0.13 * i)
        k = kind == 'Rubber'
        c[k] = mix(c, (92, 84, 72), 0.45 * ss(0.3, 0.7, 0.5 * mid + 0.5 * big))[k]
        c[k] = mix(c, (24, 23, 22), 0.6 * ss(0.0045, 0.0015, np.abs(r - 0.252)))[k]
        k = (frame == 'SPR') & (r > 0.386)                # the teeth: the links polish them
        c[k] = mix(c, (134, 128, 118), 0.75 * ss(0.2, 0.5, mid))[k]
        k = (frame == 'IDL') & ~out & (r > 0.30) & (np.array([v[2] for v in names])[ids] < 2)
        c[k] = mix(c, (120, 114, 104), 0.65 * ss(0.2, 0.55, mid))[k]
    for v in shape.ROLLERS[0]:
        k = W & out & np.isin(frame, ROLLERS) & (np.abs(z - v / 1e3) < 0.2)
        c = heads(c, y - shape.ROLLERS[1] / 1e3, z - v / 1e3, 0.066, 6, 0.0075, look, k)

    # ---- soot, oil
    x_, y_, z_ = (v / 1e3 for v in plan.PIPE)
    foot = np.minimum.reduce([np.sqrt((x - s * x_) ** 2 + (y - y_) ** 2 + (z - z_) ** 2) for s in (-1, 1)])
    k = ~turret & ~wheel
    c[k] = mix(c, (34, 31, 29), 0.62 * ss(0.45, 0.08, foot) * (0.5 + 0.7 * mid))[k]
    k = frame == 'BARREL02_00'
    c[k] = mix(c, (26, 25, 24), 0.55 * ss(2.30, 2.55, z) * (0.6 + 0.5 * mid))[k]
    oil = flat & ~turret & (z < -0.7) & ~wheel
    c[oil] = mix(c, (44, 38, 30), 0.38 * ss(0.50, 0.85, 0.6 * noise(p, 5, 12) + 0.4 * mid))[oil]

    # ---- dust and mud: thrown up by the tracks, lying on what is flat
    dust = np.array(look.dust, float)
    low = np.where(wheel, 0.62, ss(1.25, 0.45, y))
    keep = np.where(turret, 0.45, 1.0) * np.where(np.isin(kind, ('Lens', 'Dark')), 0.4, 1.0)
    amount = (0.05 + 0.52 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.20 * up * ss(0.30, 0.75, mid)) * keep * look.dusty
    amount += 0.20 * look.dusty * np.char.startswith(frame, 'Loft') * ss(0.3, 0.7, mid)
    splash = ss(0.58, 0.72, 0.5 * noise(p, 36, 11) + 0.5 * fine) * low * keep
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), np.clip(amount + 0.30 * splash, 0, 0.88) * (0.5 + 0.5 * np.clip(ao, 0, 1)))
    under = ~turret & ~wheel & (n[:, 1] < -0.5)
    c = mix(c, (56, 48, 38), 0.55 * under)
    # ---- grime in the corners, light from above
    c = mix(c, np.array(look.dark, float) * 0.45, 0.50 * ss(0.55, 0.10, ao))
    c *= ((0.34 + 0.66 * ao ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters, look)
    noise = askew(noise)
    kind = np.array([x[1] for x in names])[ids]
    big, mid, fine = noise(p, 2.6, 20), noise(p, 13, 21), noise(p, 80, 22)
    soft = 0.5 * big + 0.3 * mid + 0.2 * fine
    c = c * 0.45
    rust = np.stack((92 + 30 * fine, 52 + 18 * fine, 30 + 8 * fine), 1) * (0.35 + 0.65 * ao)[:, None]
    metal = ~np.isin(kind, ('Canvas', 'Rubber', 'Wood'))
    c = mix(c, rust * 0.80, np.where(metal, 0.66 * ss(0.42, 0.64, soft), 0.10))
    c = mix(c, (15, 14, 13), 0.75 * ss(0.50, 0.68, 0.6 * noise(p, 4, 23) + 0.4 * mid))
    return mix(c, (96, 92, 86), 0.34 * np.clip(n[:, 1], 0, 1) * ss(0.52, 0.75, 0.5 * mid + 0.5 * fine) * ao)
