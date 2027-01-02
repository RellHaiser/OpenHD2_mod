"""What is painted where on the Panzer III Ausf. J (tools/build_panzer3j.py) and, with the places in panzer3_paint.py, on the Ausf. E: crosses and numbers, welds and bolts, gratings,
the fenders' tread, dust, wear, soot. Here are the Ausf. J's three paints and its places too.

Places are in metres in the game's axes (x right, y up, z ahead), in the tank or about a wheel's axle. Colours are 0 to 255.
The game has no light of its own for gloss or dirt, so all of it is in the texture. What a wheel needs (heads) and a weld (seam) is that of tiger_paint.py.
OpenHD2 can take relief and highlights from maps as well: `keep` gets them, by the same lines that draw the colours.
"""
from types import SimpleNamespace

import numpy as np

import panzer3j_parts as plan
import panzer3j_source as shape
from jeep_paint import Look, askew, mix, spots, writing
from sdkfz222_paint import cross
from surf import ss
from tiger_paint import heads, joint, seam, shining
from tiger_paint import BASE as TIGER

# 1941: dark grey all over, red numbers with a white edge
EUROPE = Look(paint=(86, 90, 94), camo=(), under=(92, 62, 52), light=(126, 131, 134), dark=(48, 50, 53), dust=(116.0, 104, 84), dusty=0.70, zimmerit=0.0, white=0.0,
              number='512', ink=(150, 38, 32), edge=(204, 204, 196), lens=(176, 178, 170))
# Libya and Egypt, 1942: sand from the works
DESERT = Look(paint=(158, 131, 88), camo=(), under=(92, 64, 50), light=(192, 168, 124), dark=(98, 78, 50), dust=(164.0, 140, 100), dusty=0.90, zimmerit=0.0, white=0.0,
              number='831', ink=(206, 201, 186), edge=None, lens=(168, 168, 156))
# Russia, the winter of 1941: whitewash over the grey, which rain, boots and hands take off again
WINTER = Look(**{**EUROPE.__dict__, 'white': 1.0, 'number': '624', 'ink': (138, 32, 28), 'edge': None, 'dust': (100.0, 90, 74), 'dusty': 0.6})
BASE = dict(TIGER, Track=(68, 63, 59), Canvas=(92, 88, 68), Muffler=(96, 64, 46))
TURRET = ('vez', 'Mesh01', 'Mesh04', 'Box04', 'Box19', 'poklop', 'Celo_veze01', 'BARREL02_00')
WHEELS = ('ROA', 'SPR', 'IDL')
ROLLERS = ('Cylinder46', 'Cylinder47', 'Cylinder48', 'Cylinder21', 'Cylinder22', 'Cylinder04')
GEAR = ('drives', 'arms', 'bumps', 'dampers')
CAST = ('poklop__drum', 'telo__drives', 'Box19__port', 'Box04__port', 'telo__mgball', 'telo__mgframe', 'telo__shackles', 'telo__brackets', 'telo__rearhooks', 'telo__eyes', 'telo__scoops')


def turning(p, n, frame, piece, ao, tank):
    """The turret's shadow on the deck as a round one: the turret turns, its outline must not stay behind in the paint."""
    DECK, AXIS = tank.shape.DECK / 1e3, tank.shape.AXIS / 1e3
    deck = np.isin(piece, ('upper', 'deckhatches', 'airboxes')) & (n[:, 1] > 0.6) & (p[:, 1] > DECK - 0.12)
    r = np.hypot(p[:, 0], p[:, 2] - AXIS)
    ao = np.where(deck & (r < 1.5), np.maximum(ao, 0.72), ao)
    return np.where(deck & (r < 1.12), 0.22 + 0.70 * ss(0.80, 1.10, r), ao)


def bolt_places():
    """Rivets and screws that are only painted."""
    dy = lambda v: float(shape.deck_y(v * 1e3)) / 1e3                        # noqa: E731
    q = [(s * 0.90, dy(z), z) for s in (-1, 1) for z in np.arange(-2.40, -1.72, 0.17)]
    q += [(x, dy(-2.44), -2.44) for x in np.arange(-0.80, 0.85, 0.20)]
    q += [(s * x, 1.503, shape.front_z(1503) / 1e3) for s in (-1, 1) for x in (0.90,)]
    for s in (-1, 1):                                       # the stowage bin's rivets: along the edges of its sides
        q += [(s * (0.470 + 0.090 * f), 2.075 + 0.060 * f, -0.98 + 0.48 * f) for f in np.linspace(0.05, 0.95, 11)]
        q += [(s * (0.470 + 0.075 * f), 1.918, -0.99 + 0.42 * f) for f in np.linspace(0.05, 0.95, 9)]
    q += [(x, y, z) for y, z in ((2.040, -0.990), (1.925, -1.000)) for x in np.arange(-0.44, 0.45, 0.08)]
    return np.array(q)


def joints(p, n, part, piece):
    """Welds and joints that are only painted: where each can be seen, and how far off it every point is."""
    x, y, z = p.T
    upper = part == 'telo__upper'
    fz = (shape.FOOT[0] - (y * 1e3 - shape.FOOT[1]) * shape.tan(9)) / 1e3
    yield upper & (np.abs(n[:, 0]) > 0.8), np.minimum(np.abs(z - fz + 0.030), np.abs(z + 1.60))
    yield upper & (n[:, 1] > 0.6), np.minimum.reduce([np.abs(z - 1.30), np.abs(z + 0.58), np.abs(z + 1.62), np.where((z < -0.58) & (z > -2.40), np.abs(np.abs(x) - 0.012), 9)])
    yield (part == 'telo__tub') & (n[:, 1] > 0.6), np.abs(np.abs(x) - 0.900)
    yield (part == 'telo__tub') & (np.abs(n[:, 0]) > 0.8), np.minimum(np.abs(z + 1.70), np.abs(y - 0.325) + 9 * (z > 2.3))
    yield (part == 'telo__tub') & (n[:, 2] > 0.4), np.minimum(np.abs(np.abs(x) - 0.900), np.abs(y - 0.956))
    yield (part == 'telo__overhang') & (n[:, 2] < -0.6), np.abs(np.abs(x) - 0.905)
    yield (part == 'vez__walls') & (n[:, 1] > 0.6), np.minimum(np.abs(z - 0.302), np.abs(np.abs(x) - np.interp(z, (-0.42, 0.30, 1.09), (0.494, 0.690, 0.712))))
    yield np.isin(piece, ('case', 'caselid')) & (np.abs(n[:, 1]) < 0.5), np.abs(y - 1.342)


def crosses(p, n, part):
    """Where the crosses are: on what, and the place on it about the cross's middle, with half its height."""
    x, y, z = p.T
    yield (part == 'telo__upper') & (np.abs(n[:, 0]) > 0.8), z - np.where(x > 0, 0.430, 0.215), y - 1.395, 0.105
    yield (part == 'telo__overhang') & (n[:, 2] < -0.6), x + 0.565, y - 0.985, 0.100


def numbers(p, n, piece):
    """The same for the tank's number, with its height."""
    x, y, z = p.T
    yield np.isin(piece, ('walls',)) & (np.abs(x) > 0.5) & (np.abs(n[:, 0]) > 0.6) & (z > 0.70), (z - 0.912) * np.sign(x), y - 1.788, 0.170
    yield (piece == 'bin') & (n[:, 2] < -0.6), x, y - 1.845, 0.30


# What is this tank's alone. rings: bolts on the wheels' discs (radius, how many, size), on the near level no shape; openings: what a far sprocket and idler have painted on them
TANK = SimpleNamespace(shape=shape, plan=plan, bolts=bolt_places, bolted=('telo__upper', 'vez__bin'), joints=joints, crosses=crosses, numbers=numbers, cans=(-1.80, 1.473), pipes=(0.68, 0.58),
                       rings=(('ROA', ((0.062, 8, 0.0085),)), ('SPR', ((0.366, 12, 0.0095),)), ('IDL', ((0.320, 16, 0.0070), (0.082, 6, 0.0110)))), openings=None)


def painted(p, n, ids, names, ao, d, noise, letters, look, keep=None, tank=TANK):
    noise = askew(noise)
    shape, plan = tank.shape, tank.plan
    part = np.array([x[0] for x in names])[ids].astype(str)
    kind = np.array([x[1] for x in names])[ids]
    split = np.char.partition(part, '__')
    frame, piece = split[:, 0], split[:, 2]
    if getattr(tank, 'turns', True):
        ao = turning(p, n, frame, piece, ao, tank)
    tyre, teeth, rim = getattr(tank, 'reach', (0.198, 0.386, 0.32))      # radii: a far wheel's disc ends, a sprocket's teeth and an idler's bare rim begin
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
    disc = (part == 'ROA__far') & (np.abs(n[:, 0]) > 0.7) & (np.hypot(y, z) < tyre)          # one piece far off: its disc is paint
    row = [(k, v / 1e3) for k in (1, -1) for v in shape.ROLLERS[0][k]]
    disc |= (piece == 'far') & np.isin(frame, ROLLERS) & (np.abs(n[:, 0]) > 0.7) & (np.min([np.where(x * k > 0, np.hypot(y - shape.ROLLERS[1] / 1e3, z - v), 9.0) for k, v in row], 0) < 0.104)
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

    if getattr(tank, 'coat', None):                       # another vehicle's own: its camouflage, Zimmerit
        c, high_, off_ = tank.coat(c, p, n, part, frame, piece, kind, level, look, mm, noise)
        relief, worn_ = relief + high_, worn_ + off_

    # ---- whitewash
    if look.white:
        there = ss(0.70, 0.50, 0.5 * noise(p, 2.2, 62) + 0.3 * mid + 0.2 * fine + 0.10 * ss(14, 0, mm) + 0.10 * (run - 0.5) * side)
        there *= np.where(wheel, 0.55, np.where(flat, 0.80, 1.0)) * np.where(np.isin(frame, ('BARREL02_00',)), 0.85, 1.0)
        there *= np.where(np.isin(piece, ('lid', 'pads', 'deckpads', 'door', 'hatches', 'binlid')), 0.55, 1.0)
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
    for k, way in tank.joints(p, n, part, piece):
        c[k] = seam(c, way, look, mid)[k]
        relief += k * joint(way)
    k = piece == 'cans'                                   # the cross pressed into a jerry can
    if k.any():
        u, v = np.abs(z - tank.cans[0]) / 0.122, np.abs(y - tank.cans[1]) / 0.150
        e = np.where(np.maximum(u, v) < 1.05, np.minimum(np.abs(u - v), np.abs(np.maximum(u, v) - 1)) * 0.13, 9)
        k &= np.abs(n[:, 0]) > 0.7
        c[k] = mix(c, np.array(look.dark, float) * 0.6, 0.55 * ss(0.011, 0.003, e))[k]
        relief -= k * 0.0024 * ss(0.011, 0.003, e)
    use = np.isin(part, tank.bolted) & (n[:, 1] > -0.3)
    s = np.flatnonzero(use)
    if len(s):
        e = spots(p[s], tank.bolts(), 0.03)[0] * 1e3
        c[s] = mix(c[s], np.array(look.dark, float) * 0.45, 0.75 * ss(12, 9, e))
        c[s] = mix(c[s], look.light, 0.50 * ss(8, 6, e))
        relief[s] += 0.0016 * ss(9, 5, e) - 0.0008 * ss(12, 9, e)

    # ---- the engine's gratings: a mesh over the dark
    k = (piece == 'intakes') & (n[:, 1] > 0.6)
    if k.any():
        a, e = (np.abs(x) * 1e3 + z * 1e3) % 34 - 17, (np.abs(x) * 1e3 - z * 1e3) % 34 - 17
        wire = np.minimum(np.abs(a), np.abs(e)) + 12 * (level == 0)      # (the near level has wires of its own over it, and slats below)
        q = np.tile((20.0, 19, 18), (len(p), 1)) * (0.8 + 0.4 * fine)[:, None]
        q = mix(q, np.array(look.paint, float) * 0.92, 0.95 * ss(6.5, 3.0, wire))
        bar = np.abs((z * 1e3) % 170 - 85)
        q = mix(q, np.array(look.paint, float) * np.where(level == 0, 0.42, 0.95)[:, None], ss(14, 9, bar))
        c[k] = mix(q, look.dust, 0.20 * ss(0.4, 0.7, mid))[k]
        slot = np.maximum(slot, k * 0.9 * (1 - 0.9 * ss(6.5, 3.0, wire)) * (1 - 0.7 * ss(14, 9, bar)))
        relief += k * 0.0025 * np.maximum(ss(6.5, 3.0, wire), 0.8 * ss(14, 9, bar))

    # ---- crosses and numbers
    worn = 0.92 - 0.55 * ss(0.52, 0.75, 0.6 * mid + 0.4 * fine)
    q = np.zeros(len(p), int)
    for k, u, v, half in tank.crosses(p, n, part):
        q[k] = cross(u, v, half)[k]
    c = mix(c, (208, 204, 192), worn * (q == 1))
    c = mix(c, (26, 26, 27), worn * (q == 2))
    im = np.pad(letters(look.number), 9)
    wide_ = im.copy()                                    # its edge
    for _ in range(6):
        wide_ = np.maximum.reduce([wide_] + [np.roll(wide_, s_, ax) for ax in (0, 1) for s_ in (-1, 1)])
    ratio = im.shape[1] / im.shape[0]
    for k, u, v, tall in tank.numbers(p, n, piece):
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
    trod = P & flat & (piece == 'fender') & (np.abs(z) < 1.2) | np.isin(piece, ('lid', 'deckhatches', 'covers')) & flat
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
        c[k] = mix(mix(c, (134, 84, 52), 0.6 * ss(0.4, 0.7, 0.6 * mid + 0.4 * fine)), (44, 40, 38), 0.60 * ss(0.46, 0.75, noise(p, 7, 9)) + 0.35 * ss(*tank.pipes, y))[k]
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
        k = W & out & (frame == 'ROA') & getattr(tank, 'eight', True)      # eight holes round the hub
        a = (np.arctan2(y, z) + np.pi / 8) % (np.pi / 4) - np.pi / 8
        e = np.hypot(r * np.cos(a) - 0.134, r * np.sin(a))
        c[k] = mix(mix(c, look.light, 0.35 * ss(0.034, 0.028, e)), pit, 0.92 * ss(0.0265, 0.0235, e) * (level > 0))[k]
        a = np.arctan2(y, z) % (np.pi / 4) - np.pi / 8    # and eight small ones between them
        e = np.hypot(r * np.cos(a) - 0.158, r * np.sin(a))
        c[k] = mix(c, pit, 0.90 * ss(0.0105, 0.0085, e))[k]
        slot = np.maximum(slot, k * ss(0.0105, 0.0085, e))
        if tank.openings:                                 # far off sprocket and idler are one piece: their openings are painted
            k = W & out & np.isin(frame, ('SPR', 'IDL')) & (level > 1)
            c[k] = mix(c, pit, 0.90 * tank.openings(frame, y, z))[k]
        for f_, rings in tank.rings:
            for i, (r_, many, size) in enumerate(rings):
                c = heads(c, y, z, r_, many, size, look, W & out & (frame == f_) & ((level > 0) | (r_ == 0.320)), 0.13 * i)
        k = kind == 'Rubber'
        c[k] = mix(c, (92, 84, 72), 0.45 * ss(0.3, 0.7, 0.5 * mid + 0.5 * big))[k]
        c[k] = mix(c, (24, 23, 22), 0.6 * ss(0.0045, 0.0015, np.abs(r - 0.252)))[k]
        relief += k * (0.0010 * (fine - 0.5) - 0.0020 * ss(0.0045, 0.0015, np.abs(r - 0.252)))
        k = (frame == 'SPR') & (r > teeth)                # the teeth: the links polish them
        c[k] = mix(c, (134, 128, 118), 0.75 * ss(0.2, 0.5, mid))[k]
        metal += k * ss(0.2, 0.5, mid)
        k = (frame == 'IDL') & ~out & (r > rim) & (level < 2)
        c[k] = mix(c, (120, 114, 104), 0.65 * ss(0.2, 0.55, mid))[k]
        metal += k * 0.8 * ss(0.2, 0.55, mid)
    for side_, v in row:
        k = W & out & np.isin(frame, ROLLERS) & (np.abs(z - v) < 0.2) & (x * side_ > 0) & (level > 0)
        c = heads(c, y - shape.ROLLERS[1] / 1e3, z - v, 0.069, 6, 0.0075, look, k)

    # ---- soot, oil
    x_, y_, z_ = (v / 1e3 for v in plan.PIPE)
    foot = np.minimum.reduce([np.sqrt((x - s * x_) ** 2 + (y - y_) ** 2 + (z - z_) ** 2) for s in (-1, 1)])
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
        shining(keep, p, kind, ao, noise, mid, fine, relief, P & np.isin(part, CAST), rub=rub, worn=worn_, metal=metal, soot=soot, there=there, slot=slot, wet=wet, dusty=dusty, under=under,
                skin=np.where(wheel, 0.35, 1.0))       # (wheels are pressed, and smooth)
    return c


def burnt(p, n, ids, names, ao, d, noise, letters, look, keep=None, tank=TANK):
    """The same after the fire: soot, bare rust, ash on top."""
    c = painted(p, n, ids, names, ao, d, noise, letters, look, tank=tank)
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
