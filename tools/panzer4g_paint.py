"""What is painted where on the Panzer IV Ausf. G (tools/build_panzer4g.py): its four paints, crosses and numbers, welds and bolts, gratings, the fenders' tread, dust, wear, soot.
It is panzer3j_paint.py with this tank's places.

Places are in metres in the game's axes (x right, y up, z ahead), in the tank or about a wheel's axle. Colours are 0 to 255.
The game has no light of its own for gloss or dirt, so all of it is in the texture; `keep` gets relief and highlights for OpenHD2's maps, as in tiger_paint.py. What a wheel needs (heads) and a weld (seam) is that of tiger_paint.py.
"""
import numpy as np

import panzer4g_parts as plan
import panzer4g_source as shape
from jeep_paint import Look, askew, mix, spots, writing
from sdkfz222_paint import cross
from surf import ss
from tiger_paint import heads, joint, seam, shining
from tiger_paint import BASE as TIGER

# 1942: dark grey all over, red numbers with a white edge
EUROPE = Look(paint=(86, 90, 94), camo=(), under=(92, 62, 52), light=(126, 131, 134), dark=(48, 50, 53), dust=(116.0, 104, 84), dusty=0.70, zimmerit=0.0, white=0.0,
              number='424', ink=(150, 38, 32), edge=(204, 204, 196), lens=(176, 178, 170))
# Libya and Egypt, 1942: sand from the works, black numbers with a white edge
DESERT = Look(paint=(166, 142, 100), camo=(), under=(92, 64, 50), light=(198, 176, 134), dark=(100, 82, 54), dust=(168.0, 145, 106), dusty=0.85, zimmerit=0.0, white=0.0,
              number='813', ink=(36, 34, 33), edge=(208, 204, 192), lens=(168, 168, 156))
# Russia, the winter of 1942: whitewash over the grey, which rain, boots and hands take off again
WINTER = Look(**{**EUROPE.__dict__, 'white': 1.0, 'number': '635', 'ink': (138, 32, 28), 'edge': None, 'dust': (100.0, 90, 74), 'dusty': 0.6})
# 1943 and 1944: dark yellow, green and red-brown sprayed over it
SKIRTS = Look(paint=(152, 133, 90), camo=((82, 90, 58), (106, 70, 48)), under=(98, 58, 44), light=(184, 166, 122), dark=(88, 74, 48), dust=(122.0, 106, 80), dusty=0.75, zimmerit=0.0, white=0.0,
              number='734', ink=(34, 32, 31), edge=(206, 202, 190), lens=(172, 172, 160))
# the F2, spring of 1942: the grey as it came from the works
F2 = Look(**{**EUROPE.__dict__, 'paint': (82, 87, 89), 'number': '521'})
BASE = dict(TIGER, Track=(68, 63, 59), Canvas=(92, 88, 68), Muffler=(96, 64, 46))
DOWN = shape.DOWN / 1e3                                 # the shape's heights are above the ground, those here the model's
AXIS, DECK = shape.AXIS / 1e3, shape.DECK / 1e3 - DOWN
TURRET = ('vez', 'Mesh01', 'Mesh04', 'Box04', 'Box19', 'poklop', 'Celo_veze01', 'BARREL02_00')
WHEELS = ('ROA', 'SPR', 'IDL')
ROLLERS = ('Cylinder46', 'Cylinder47', 'Cylinder48', 'Cylinder21', 'Cylinder22', 'Cylinder04')
GEAR = ('drives', 'arms', 'bumps', 'casts', 'caps')
CANS = {'': ((-1.242, 0.246),), 'desert': ((-1.242, 0.246), (-1.242, -0.118), (1.262, -1.960), (1.262, -2.330))}
CANS['winter'] = CANS['skirts'] = CANS['']
CANS['f2'] = ()


def turning(p, n, frame, piece, ao):
    """The turret's shadow on the deck as a round one: the turret turns, its outline must not stay behind in the paint."""
    deck = np.isin(piece, ('upper', 'deckhatches', 'lids', 'collar', 'grids', 'gridframes')) & (n[:, 1] > 0.6) & (p[:, 1] > DECK - 0.13)
    r = np.hypot(p[:, 0], p[:, 2] - AXIS)
    ao = np.where(deck & (r < 1.9), np.maximum(ao, 0.70), ao)
    return np.where(deck & (r < 1.16), 0.22 + 0.70 * ss(0.84, 1.14, r), ao)


def bolt_places():
    """Rivets and screws that are only painted."""
    dy = lambda v: float(shape.deck_y(v * 1e3)) / 1e3 - DOWN                  # noqa: E731
    q = [(s * 1.115, dy(z), z) for s in (-1, 1) for z in np.arange(-2.30, -0.70, 0.20)]
    q += [(x, dy(-2.375), -2.375) for x in np.arange(-1.0, 1.05, 0.20)]
    q += [(s * x, dy(z), z) for s in (-1, 1) for x in (0.60, 0.02) for z in np.arange(-2.12, -1.20, 0.18)]
    for s in (-1, 1):                                       # the turret roof's screws, the stowage bin's rivets
        q += [(s * x, float(shape.roof_y(z * 1e3)) / 1e3 - DOWN, z) for x, z in ((0.52, 0.66), (0.60, 0.25), (0.62, -0.05), (0.40, 0.70), (0.55, -0.30))]
        q += [(s * 0.464, 1.830 - DOWN, z) for z in np.arange(-1.66, -1.18, 0.08)] + [(s * 0.597, 2.236 - DOWN, z) for z in np.arange(-1.66, -1.36, 0.08)]
    return np.array(q)


def palm(u, v, r):
    """The Afrikakorps' palm tree, without what stood across its trunk: 1 where it is painted; r half its height."""
    u, v = u / r, v / r
    on = (np.abs(u - 0.10 * np.sin(1.6 * v)) < 0.075 - 0.025 * v) & (v > -0.95) & (v < 0.42)
    for way, long_, sink in ((-0.15, 0.80, 0.55), (0.25, 0.86, 0.75), (0.80, 0.62, 0.65), (np.pi - 0.25, 0.86, 0.75), (np.pi + 0.15, 0.80, 0.55), (np.pi - 0.80, 0.62, 0.65), (1.57, 0.50, 0.0)):
        c, s = np.cos(way), np.sin(way)
        a, b = (u - 0.07) * c + (v - 0.42) * s, -(u - 0.07) * s + (v - 0.42) * c
        b = b * np.sign(c if abs(c) > 0.01 else 1) + sink * a ** 2                       # the leaves hang
        on |= (a > 0) & (a < long_) & (np.abs(b) < 0.105 * np.sin(np.pi * np.clip(a / long_, 0, 1)) ** 0.6 + 0.01) & ((np.abs(b) > 0.014) | (a < 0.1))
    return on


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None):
    noise = askew(noise)
    make = {id(EUROPE): '', id(DESERT): 'desert', id(WINTER): 'winter', id(SKIRTS): 'skirts', id(F2): 'f2'}[id(look)]
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    split = np.char.partition(part, '__')
    frame, piece = split[:, 0], split[:, 2]
    ao = turning(p, n, frame, piece, ao)
    wheel = np.isin(frame, WHEELS)
    turret = np.isin(frame, TURRET)
    level = np.array([v[2] for v in names])[ids]
    x, y, z = p.T
    mm = d * 1e3
    big, mid, fine, grit = noise(p, 3, 0), noise(p, 17, 1), noise(p, 90, 2), noise(p, 420, 3)
    run = noise(p * (1, 0.07, 1), 52, 4)                       # what rain leaves on standing plates
    base = dict(BASE, Paint=look.paint, Wheel=look.paint, Lens=look.lens)
    c = np.zeros((len(p), 3))
    relief, slot, worn_, metal, soot, there = (np.zeros(len(p)) for _ in range(6))      # metres; dark openings, rubbed and bare places, soot, whitewash: 0 to 1
    for k, v in base.items():
        c[kind == k] = v
    disc = (part == 'ROA__far') & (np.abs(n[:, 0]) > 0.7) & (np.hypot(y, z) < 0.170)          # one piece far off: its disc is paint
    row = [(k, v / 1e3) for k in (1, -1) for v in shape.ROLLERS[0]]
    high = shape.ROLLERS[1] / 1e3 - DOWN
    disc |= (piece == 'far') & np.isin(frame, ROLLERS) & (np.abs(n[:, 0]) > 0.7) & (np.min([np.where(x * k > 0, np.hypot(y - high, z - v), 9.0) for k, v in row], 0) < 0.085)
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
        there *= np.where(np.isin(piece, ('lid', 'lids', 'pads', 'deckpads', 'door', 'hatches', 'binlid')), 0.55, 1.0)
        q = np.array((190.0, 190, 183)) * (0.88 + 0.12 * mid + 0.10 * fine)[:, None]
        c = np.where(P[:, None], mix(c, q, 0.90 * there), c)

    sky = up ** 1.6 * (0.75 + 0.5 * big)
    c[P] = mix(c, look.light, 0.20 * sky)[P]
    steep = ss(0.60, 0.30, np.abs(n[:, 1])) * ~wheel * np.where(np.isin(piece, GEAR), 0.4, 1.0)
    c[P] = mix(c, look.dark, 0.36 * ss(0.56, 0.86, run) * steep)[P]
    c[P] = mix(c, look.light, 0.18 * ss(0.60, 0.85, noise(p * (1, 0.10, 1), 34, 5)) * steep)[P]

    # ---- the fenders' tread: lozenges pressed into the sheet
    k = (piece == 'fender') & (n[:, 1] > 0.4)
    a, e = (x + z) / 0.052, (x - z) / 0.052
    q = np.abs(a - np.floor(a) - 0.5) * 2, np.abs(e - np.floor(e) - 0.5) * 2
    turn = (np.floor(a) + np.floor(e)) % 2 == 0
    knob = np.where(turn, ss(0.62, 0.30, q[0]) * ss(0.95, 0.75, q[1]), ss(0.62, 0.30, q[1]) * ss(0.95, 0.75, q[0]))
    c[k] = (c * (0.90 + 0.22 * knob * (0.5 + 0.7 * mid))[:, None])[k]
    relief += k * 0.0015 * knob

    # ---- joints and bolts
    upper = part == 'telo__upper'
    k = upper & (np.abs(n[:, 0]) > 0.8)
    way = np.minimum.reduce([np.abs(z + 0.69), np.abs(z - 0.885), np.abs(z + 0.96) + 9 * (y > 1.407)])
    c[k] = seam(c, way, look, mid)[k]
    relief += k * joint(way)
    k = upper & (n[:, 1] > 0.6)
    way = np.minimum.reduce([np.abs(z - 0.885), np.abs(z + 0.93), np.abs(z + 2.13), np.where((z < -0.93) & (z > -2.13), np.abs(np.abs(x) - 0.600), 9)])
    c[k] = seam(c, way, look, mid)[k]
    relief += k * joint(way)
    k = (part == 'telo__tub') & (np.abs(n[:, 0]) > 0.8)
    way = np.minimum(np.abs(z + 1.10) + 9 * (y > 0.60), np.abs(y - 0.380))
    c[k] = seam(c, way, look, mid)[k]
    relief += k * joint(way)
    k = (part == 'telo__tub') & (n[:, 2] < -0.6)
    way = np.abs(np.abs(x) - 0.850)
    c[k] = seam(c, way, look, mid)[k]
    relief += k * joint(way)
    k = (part == 'vez__walls') & (n[:, 1] > 0.6)
    way = np.abs(np.abs(x) - (shape.wall_x(y * 1e3 + shape.DOWN, 0.0) - 0.055 * (z * 1e3 + 200) * (z > -0.2) + 0.23 * (z * 1e3 + 200) * (z < -0.2)) / 1e3 + 0.034)
    c[k] = seam(c, way, look, mid)[k]
    relief += k * joint(way)
    k = piece == 'cans'                                   # the cross pressed into a jerry can
    if k.any():
        u, v = np.min([np.where(x * a_ > 0, np.abs(z - b_), 9.0) for a_, b_ in CANS[make]], 0) / 0.135, np.abs(y - 1.395) / 0.165
        e = np.where(np.maximum(u, v) < 1.05, np.minimum(np.abs(u - v), np.abs(np.maximum(u, v) - 1)) * 0.13, 9)
        k &= np.abs(n[:, 0]) > 0.7
        c[k] = mix(c, np.array(look.dark, float) * 0.6, 0.55 * ss(0.011, 0.003, e))[k]
        relief -= k * 0.0024 * ss(0.011, 0.003, e)
    use = np.isin(part, ('telo__upper', 'vez__bin', 'vez__walls')) & (n[:, 1] > -0.3)
    s = np.flatnonzero(use)
    if len(s):
        e = spots(p[s], bolt_places(), 0.03)[0] * 1e3
        c[s] = mix(c[s], np.array(look.dark, float) * 0.45, 0.75 * ss(12, 9, e))
        c[s] = mix(c[s], look.light, 0.50 * ss(8, 6, e))
        relief[s] += 0.0016 * ss(9, 5, e) - 0.0008 * ss(12, 9, e)

    # ---- the engine's gratings: long holes in rows, each row half a step on from the last; slats on the deck
    k = piece == 'intakes'
    if k.any():
        row_ = np.floor(y * 1e3 / 13.0)
        a, e = np.abs((z * 1e3 + 14.0 * (row_ % 2)) % 28.0 - 14.0), np.abs(y * 1e3 / 13.0 - row_ - 0.5) * 13.0
        hole = ss(10.5, 8.5, a) * ss(4.6, 3.2, e) * (np.abs(n[:, 0]) > 0.3)
        c[k] = mix(c, (20, 19, 18), np.where(level == 0, 0.90 * hole, 0.42))[k]
        relief -= k * 0.0030 * hole
        slot = np.maximum(slot, k * hole)
    k = np.isin(piece, ('grids',)) & (n[:, 1] > 0.6)
    c[k] = mix(c, (22, 21, 20), np.where(level == 0, 0.62, 0.30 + 0.35 * (np.abs((z * 1e3) % 50 - 25) < 11)))[k]
    slot = np.maximum(slot, k * 0.6)
    k = (piece == 'grids') & (np.abs((z * 1e3) % 50 - 25) > 20)
    c[k] = (c * 0.8)[k]

    # ---- crosses and numbers
    worn = 0.92 - 0.55 * ss(0.52, 0.75, 0.6 * mid + 0.4 * fine)
    q = np.zeros(len(p), int)
    k = upper & (np.abs(n[:, 0]) > 0.8) & (x > 0)
    q[k] = cross(z - 1.010, y - 1.385, 0.110)[k]
    k = (piece == 'boxes') & (n[:, 0] < -0.8)
    q[k] = cross(z - 1.045, y - 1.428, 0.112)[k]
    if make == 'f2':                                     # on the box of the smoke candles
        k = (part == 'telo__smokebox') & (n[:, 2] < -0.6)
        q[k] = cross(x + 0.606, y - 1.405, 0.078)[k]
    else:
        k = (part == 'telo__overhang') & (n[:, 2] < -0.6)
        q[k] = cross(x + 0.560, y - 1.420, 0.112)[k]
    if make == 'skirts':
        k = np.isin(part, ('Loft04__skirts', 'Loft05__skirts')) & (np.abs(n[:, 0]) > 0.8)
        q[k] = cross(z - 0.860, y - 1.180, 0.160)[k]
    if make == 'desert':
        k = upper & (n[:, 2] > 0.8)
        c[k] = mix(c, (206, 202, 190), worn * palm(x - 0.215, y - 1.392, 0.098))[k]
    c = mix(c, (208, 204, 192), worn * (q == 1))
    c = mix(c, (26, 26, 27), worn * (q == 2))
    im = np.pad(letters(look.number), 9)
    wide_ = im.copy()                                    # its edge
    for _ in range(6):
        wide_ = np.maximum.reduce([wide_] + [np.roll(wide_, s_, ax) for ax in (0, 1) for s_ in (-1, 1)])
    ratio = im.shape[1] / im.shape[0]
    if make == 'skirts':                                 # on the plates round the turret
        plate = np.isin(part, ('vez__skirts', 'vez__skirtwrap'))
        where = ((plate & (n[:, 0] * np.sign(x) > 0.8) & (z > 0.04), (z - 0.420) * np.sign(x), y - 1.885, 0.30), (plate & (n[:, 2] < -0.6), x, y - 1.970, 0.30))
    else:
        wall = np.isin(piece, ('walls', 'visor', 'visorbolts')) & (np.abs(x) > 0.5) & (np.abs(n[:, 0]) > 0.6)
        at_ = (0.110, 1.800, 0.170) if make == 'winter' else (0.205, 1.930, 0.275)
        where = ((wall & (z > -0.19), (z - at_[0]) * np.sign(x), y - at_[1], at_[2]), ((piece == 'bin') & (n[:, 2] < -0.6), x, y - 1.945, 0.30))
    for k, u, v, tall in where:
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
    relief -= P * 0.0011 * np.clip(chip + spot, 0, 1)
    worn_ += P * np.clip(chip + spot, 0, 1)
    trod = P & flat & (piece == 'fender') & (np.abs(z) < 1.2) | np.isin(piece, ('lid', 'lids', 'deckhatches')) & flat
    c[trod] = mix(c, (92, 86, 76), 0.35 * ss(0.45, 0.7, 0.5 * mid + 0.5 * fine))[trod]
    k = kind == 'Steel'
    c[k] = (c * (0.86 + 0.16 * mid + 0.10 * fine)[:, None])[k]
    c[k] = mix(c, (112, 111, 108), 0.5 * ss(4.5, 0.4, mm) * ss(0.25, 0.6, mid))[k]
    metal += k * 0.6 * ss(4.5, 0.4, mm) * ss(0.25, 0.6, mid)
    c[k] = mix(c, (96, 66, 46), 0.35 * ss(0.55, 0.75, 0.5 * mid + 0.5 * fine))[k]
    k = piece == 'cable'                                  # twisted wire
    strand = np.sin(x * 2 * np.pi / 0.040 + (y - z) * 90)
    c[k] = (c * (0.78 + 0.34 * strand)[:, None])[k]
    relief += k * 0.0012 * strand
    k = kind == 'Track'
    c[k] = mix(mix(c, (84, 66, 54), 0.35 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (128, 122, 112), 0.45 * ss(5, 0.6, mm) * ss(0.3, 0.6, mid))[k]
    metal += k * 0.5 * ss(5, 0.6, mm) * ss(0.3, 0.6, mid)
    relief += np.isin(kind, ('Track', 'Muffler')) * 0.0010 * (fine - 0.5)
    k = kind == 'Wood'
    grain = noise(p * (0.12, 1, 1) + 3, 220, 8)
    c[k] = (c * (0.72 + 0.45 * grain)[:, None])[k]
    relief += k * 0.0005 * grain
    k = kind == 'Muffler'
    if k.any():
        c[k] = mix(mix(c, (116, 82, 60), 0.5 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (44, 40, 38), 0.60 * ss(0.46, 0.75, noise(p, 7, 9)) + 0.35 * ss(0.94, 0.84, y))[k]
    k = kind == 'Canvas'                                  # rolled tarpaulins: folds along them
    fold = noise(p * (1, 1, 0.10) + 5, 60, 8)
    c[k] = (c * (0.72 + 0.45 * fold + 0.10 * (fine - 0.5))[:, None])[k]
    relief += k * 0.0030 * fold
    k = kind == 'Lens'
    c[k] = (c * (0.75 + 0.18 * np.sin(x * 700))[:, None])[k]
    relief += k * 0.0005 * np.sin(x * 700)

    # ---- the wheels
    r = np.hypot(y, z)
    pit = np.array((20.0, 19, 18))
    W = kind == 'Wheel'
    out = np.abs(n[:, 0]) > 0.6
    if wheel.any():
        a = np.arctan2(z, y)
        k = W & out & (frame == 'SPR') & (level > 1)      # far off the sprocket is one piece: six openings between its spokes, painted
        c[k] = mix(c, pit, 0.90 * ss(0.012, 0.0, np.maximum(np.abs(r - 0.235) - 0.055, r * (np.abs((a + np.pi / 6) % (np.pi / 3) - np.pi / 6) - 0.30))))[k]
        k = W & out & (frame == 'IDL') & (level > 1)      # and the idler has seven spokes
        s_ = 2 * np.pi / 7
        c[k] = mix(c, pit, 0.90 * ss(0.200, 0.190, np.abs(r - 0.185) + 0.090) * ss(0.018, 0.026, r * np.abs((a - 0.2 + s_ / 2) % s_ - s_ / 2)))[k]
        for f_, rings in (('ROA', ((0.076, 6, 0.0125),)), ('SPR', ((0.138, 12, 0.0160), (0.338, 20, 0.0105))), ('IDL', ((0.050, 6, 0.0090),))):
            for i, (r_, many, size) in enumerate(rings):
                c = heads(c, y, z, r_, many, size, look, W & out & (frame == f_) & (level > 0), 0.13 * i)
        k = kind == 'Rubber'
        c[k] = mix(c, (92, 84, 72), 0.45 * ss(0.3, 0.7, 0.5 * mid + 0.5 * big))[k]
        c[k] = mix(c, (24, 23, 22), 0.6 * ss(0.0045, 0.0015, np.abs(r - 0.208)))[k]
        relief += k * (0.0010 * (fine - 0.5) - 0.0020 * ss(0.0045, 0.0015, np.abs(r - 0.208)))
        k = (frame == 'SPR') & (r > 0.352)                # the teeth: the links polish them
        c[k] = mix(c, (134, 128, 118), 0.75 * ss(0.2, 0.5, mid))[k]
        metal += k * ss(0.2, 0.5, mid)
        k = (frame == 'IDL') & ~out & (r > 0.31) & (level < 2)
        c[k] = mix(c, (120, 114, 104), 0.65 * ss(0.2, 0.55, mid))[k]
        metal += k * 0.8 * ss(0.2, 0.55, mid)
    for side_, v in row:
        k = W & out & np.isin(frame, ROLLERS) & (np.abs(z - v) < 0.2) & (x * side_ > 0)
        c = heads(c, y - high, z - v, 0.050, 6, 0.0080, look, k)

    # ---- soot, oil
    x_, y_, z_ = (v / 1e3 for v in plan.PIPE)
    foot = np.sqrt((x - x_) ** 2 + (y - y_ + DOWN) ** 2 + (z - z_) ** 2)
    k = ~turret & ~wheel
    c[k] = mix(c, (34, 31, 29), 0.62 * ss(0.45, 0.08, foot) * (0.5 + 0.7 * mid))[k]
    soot += k * ss(0.45, 0.08, foot)
    k = frame == 'BARREL02_00'
    if k.any():
        c[k] = mix(c, (26, 25, 24), 0.55 * ss(z[k].max() - 0.26, z[k].max() - 0.02, z) * (0.6 + 0.5 * mid))[k]
        soot += k * 0.8 * ss(z[k].max() - 0.26, z[k].max() - 0.02, z)
    oil = flat & ~turret & (z < -0.7) & ~wheel
    wet = oil * ss(0.50, 0.85, 0.6 * noise(p, 5, 12) + 0.4 * mid)
    c[oil] = mix(c, (44, 38, 30), 0.38 * wet)[oil]

    # ---- dust and mud: thrown up by the tracks, lying on what is flat
    dust = np.array(look.dust, float)
    low = np.where(wheel, 0.62, ss(1.25, 0.45, y))
    much = np.where(turret, 0.45, 1.0) * np.where(np.isin(kind, ('Lens', 'Dark')), 0.4, 1.0)
    amount = (0.05 + 0.52 * low * ss(0.10, 0.75, 0.5 * big + 0.5 * mid) + 0.20 * up * ss(0.30, 0.75, mid)) * much * look.dusty
    amount += 0.20 * look.dusty * np.char.startswith(frame, 'Loft') * ss(0.3, 0.7, mid)
    splash = ss(0.58, 0.72, 0.5 * noise(p, 36, 11) + 0.5 * fine) * low * much
    dusty = np.clip(amount + 0.30 * splash, 0, 0.88) * (0.5 + 0.5 * np.clip(ao, 0, 1))
    c = mix(c, dust * (0.86 + 0.25 * fine[:, None]), dusty)
    relief += np.where(wheel, 0.0004, 0.0012) * splash * fine
    under = ~turret & ~wheel & (n[:, 1] < -0.5)
    c = mix(c, (56, 48, 38), 0.55 * under)
    # ---- grime in the corners, light from above
    c = mix(c, np.array(look.dark, float) * 0.45, 0.50 * ss(0.55, 0.10, ao))
    c *= ((0.34 + 0.66 * ao ** 1.05) * (0.95 + 0.13 * n[:, 1]))[:, None]
    if keep is not None:
        cast = P & np.isin(part, ('poklop__drum', 'telo__drives', 'telo__casts', 'Box19__port', 'Box04__port'))
        shining(keep, p, kind, ao, noise, mid, fine, relief, cast, rub=rub, worn=worn_, metal=metal, soot=soot, there=there, slot=slot, wet=wet, dusty=dusty, under=under,
                skin=np.where(wheel, 0.35, 1.0))       # (wheels are pressed, and smooth)
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look, keep=None):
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
